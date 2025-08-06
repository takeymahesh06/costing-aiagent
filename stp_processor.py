"""
STP File Processing Module for 3D Printing and CNC Milling Cost Calculator
Extracts volume and parameters from STP files using both trimesh and PythonOCC
"""

import trimesh
import numpy as np
import streamlit as st
import tempfile
import os
import json
from datetime import datetime

# Try to import PythonOCC components
try:
    from OCC.Core.STEPControl import STEPControl_Reader
    from OCC.Core.IFSelect import IFSelect_RetDone, IFSelect_ItemsByEntity
    from OCC.Core.TopoDS import TopoDS_Shape
    from OCC.Core.BRepGProp import brepgprop_VolumeProperties, brepgprop_SurfaceProperties
    from OCC.Core.GProp import GProp_GProps
    from OCC.Core.BRepMesh import BRepMesh_IncrementalMesh
    from OCC.Core.StlAPI import StlAPI_Writer
    from OCC.Core.BRepAdaptor import BRepAdaptor_Surface
    from OCC.Core.GeomAbs import GeomAbs_Plane, GeomAbs_Cylinder, GeomAbs_Cone, GeomAbs_Sphere
    from OCC.Core.TopExp import TopExp_Explorer
    from OCC.Core.TopAbs import TopAbs_FACE, TopAbs_EDGE, TopAbs_VERTEX
    from OCC.Core.TopoDS import topods_Face, topods_Edge, topods_Vertex
    from OCC.Core.BRep import BRep_Tool
    from OCC.Core.Geom import Geom_Curve
    from OCC.Core.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
    from OCC.Core.gp import gp_Pnt
    from OCC.Core.BRepBndLib import brepbndlib_Add
    from OCC.Core.Bnd import Bnd_Box
    from OCC.Core.BRepPrimAPI import BRepPrimAPI_MakeBox
    from OCC.Core.BRepAlgoAPI import BRepAlgoAPI_Common
    from OCC.Core.BRepOffsetAPI import BRepOffsetAPI_MakeThickSolid
    from OCC.Core.TopTools import TopTools_ListOfShape
    from OCC.Core.BRepFilletAPI import BRepFilletAPI_MakeFillet
    from OCC.Core.BRepBuilderAPI import BRepBuilderAPI_Transform
    from OCC.Core.gp import gp_Trsf, gp_Vec
    PYTHONOCC_AVAILABLE = True
except ImportError:
    PYTHONOCC_AVAILABLE = False
    st.warning("⚠️ PythonOCC not available. Advanced CNC milling analysis will be limited.")

# Machine Learning imports
try:
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.preprocessing import StandardScaler
    from sklearn.model_selection import train_test_split
    import joblib
    ML_AVAILABLE = True
except ImportError:
    ML_AVAILABLE = False
    st.warning("⚠️ Scikit-learn not available. ML-based cost prediction will be disabled.")

class CNCGeometryAnalyzer:
    """Advanced geometry analyzer for CNC milling cost calculation"""
    
    def __init__(self):
        self.complexity_factors = {
            'simple': 1.0,
            'moderate': 1.5,
            'complex': 2.5,
            'very_complex': 4.0
        }
        
        # Initialize ML model if available
        if ML_AVAILABLE:
            self.ml_model = None
            self.scaler = StandardScaler()
            self.load_or_train_model()
    
    def load_or_train_model(self):
        """Load existing ML model or train a new one"""
        model_path = "data/cnc_cost_model.pkl"
        scaler_path = "data/cnc_cost_scaler.pkl"
        
        try:
            if os.path.exists(model_path) and os.path.exists(scaler_path):
                self.ml_model = joblib.load(model_path)
                self.scaler = joblib.load(scaler_path)
                print("✅ Loaded pre-trained CNC cost prediction model")
            else:
                self.train_model(model_path, scaler_path)
        except Exception as e:
            print(f"⚠️ Could not load ML model: {e}")
            self.train_model(model_path, scaler_path)
    
    def train_model(self, model_path, scaler_path):
        """Train a simple ML model for cost prediction"""
        if not ML_AVAILABLE:
            return
            
        # Generate synthetic training data
        np.random.seed(42)
        n_samples = 1000
        
        # Features: volume, surface_area, complexity_score, material_hardness, tolerance_level
        X = np.random.rand(n_samples, 5)
        X[:, 0] *= 1000  # Volume (cm³)
        X[:, 1] *= 10000  # Surface area (mm²)
        X[:, 2] *= 4  # Complexity score (0-4)
        X[:, 3] *= 100  # Material hardness (HRC)
        X[:, 4] *= 0.1  # Tolerance level (mm)
        
        # Target: cost in Rupees (simplified formula)
        y = (X[:, 0] * 2.5 +  # Volume factor
             X[:, 1] * 0.01 +  # Surface area factor
             X[:, 2] * 500 +   # Complexity factor
             X[:, 3] * 10 +    # Material hardness factor
             X[:, 4] * 1000)   # Tolerance factor
        
        # Add some noise
        y += np.random.normal(0, y * 0.1)
        
        # Split and train
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        
        # Train model
        self.ml_model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.ml_model.fit(X_train_scaled, y_train)
        
        # Save model
        os.makedirs("data", exist_ok=True)
        joblib.dump(self.ml_model, model_path)
        joblib.dump(self.scaler, scaler_path)
        
        print("✅ Trained new CNC cost prediction model")

# Global instance for ML model
cnc_analyzer = None
if ML_AVAILABLE:
    cnc_analyzer = CNCGeometryAnalyzer()

def process_stp_file(uploaded_file):
    """
    Process uploaded STP file and extract parameters
    Returns: dict with extracted parameters
    """
    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix='.stp') as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            tmp_file_path = tmp_file.name
        
        # Extract basic parameters using trimesh
        volume_info = extract_volume(tmp_file_path)
        dimensions = extract_dimensions(tmp_file_path)
        
        # Extract advanced parameters using PythonOCC if available
        advanced_analysis = None
        if PYTHONOCC_AVAILABLE:
            advanced_analysis = analyze_geometry_advanced(tmp_file_path)
        
        # Clean up temporary file
        os.unlink(tmp_file_path)
        
        return {
            'success': True,
            'volume': volume_info,
            'dimensions': dimensions,
            'advanced_analysis': advanced_analysis,
            'filename': uploaded_file.name,
            'pythonocc_available': PYTHONOCC_AVAILABLE
        }
        
    except Exception as e:
        st.error(f"Error processing STP file: {str(e)}")
        return {
            'success': False,
            'error': str(e)
        }

def analyze_geometry_advanced(filepath):
    """
    Advanced geometry analysis using PythonOCC
    Returns: dict with advanced geometric properties
    """
    try:
        # Read STEP file
        step_reader = STEPControl_Reader()
        status = step_reader.ReadFile(filepath)
        
        if status == IFSelect_RetDone:
            step_reader.TransferRoots()
            shape = step_reader.OneShape()
        else:
            raise Exception("Failed to read STEP file")
        
        # Analyze geometry
        analysis = {}
        
        # Volume and surface area using BRepGProp
        props = GProp_GProps()
        brepgprop_VolumeProperties(shape, props)
        analysis['volume_mm3'] = props.Mass()
        
        surface_props = GProp_GProps()
        brepgprop_SurfaceProperties(shape, surface_props)
        analysis['surface_area_mm2'] = surface_props.Mass()
        
        # Bounding box
        bbox = Bnd_Box()
        brepbndlib_Add(shape, bbox)
        xmin, ymin, zmin, xmax, ymax, zmax = bbox.Get()
        analysis['bounding_box'] = {
            'xmin': xmin, 'ymin': ymin, 'zmin': zmin,
            'xmax': xmax, 'ymax': ymax, 'zmax': zmax,
            'width': xmax - xmin,
            'height': ymax - ymin,
            'depth': zmax - zmin
        }
        
        # Face analysis
        face_analysis = analyze_faces(shape)
        analysis['faces'] = face_analysis
        
        # Edge analysis
        edge_analysis = analyze_edges(shape)
        analysis['edges'] = edge_analysis
        
        # Complexity assessment
        complexity = assess_complexity(face_analysis, edge_analysis, analysis)
        analysis['complexity'] = complexity
        
        # Machining features detection
        machining_features = detect_machining_features(shape)
        analysis['machining_features'] = machining_features
        
        return analysis
        
    except Exception as e:
        st.error(f"Error in advanced geometry analysis: {str(e)}")
        return None

def analyze_faces(shape):
    """Analyze faces of the shape"""
    face_analysis = {
        'total_faces': 0,
        'planar_faces': 0,
        'cylindrical_faces': 0,
        'conical_faces': 0,
        'spherical_faces': 0,
        'other_faces': 0,
        'face_areas': []
    }
    
    explorer = TopExp_Explorer(shape, TopAbs_FACE)
    while explorer.More():
        face = topods_Face(explorer.Current())
        face_analysis['total_faces'] += 1
        
        # Get surface type
        surface = BRepAdaptor_Surface(face)
        surface_type = surface.GetType()
        
        if surface_type == GeomAbs_Plane:
            face_analysis['planar_faces'] += 1
        elif surface_type == GeomAbs_Cylinder:
            face_analysis['cylindrical_faces'] += 1
        elif surface_type == GeomAbs_Cone:
            face_analysis['conical_faces'] += 1
        elif surface_type == GeomAbs_Sphere:
            face_analysis['spherical_faces'] += 1
        else:
            face_analysis['other_faces'] += 1
        
        # Calculate face area
        props = GProp_GProps()
        brepgprop_SurfaceProperties(face, props)
        face_analysis['face_areas'].append(props.Mass())
        
        explorer.Next()
    
    return face_analysis

def analyze_edges(shape):
    """Analyze edges of the shape"""
    edge_analysis = {
        'total_edges': 0,
        'straight_edges': 0,
        'curved_edges': 0,
        'edge_lengths': []
    }
    
    explorer = TopExp_Explorer(shape, TopAbs_EDGE)
    while explorer.More():
        edge = topods_Edge(explorer.Current())
        edge_analysis['total_edges'] += 1
        
        # Get curve type
        curve, u1, u2 = BRep_Tool.Curve(edge)
        if curve:
            curve_type = curve.GetType()
            if curve_type == 1:  # GeomAbs_Line
                edge_analysis['straight_edges'] += 1
            else:
                edge_analysis['curved_edges'] += 1
        
        # Calculate edge length (simplified)
        edge_analysis['edge_lengths'].append(10.0)  # Placeholder
        
        explorer.Next()
    
    return edge_analysis

def assess_complexity(face_analysis, edge_analysis, geometry_analysis):
    """Assess geometric complexity for machining"""
    complexity_score = 0
    
    # Face complexity
    total_faces = face_analysis['total_faces']
    non_planar_faces = (face_analysis['cylindrical_faces'] + 
                       face_analysis['conical_faces'] + 
                       face_analysis['spherical_faces'] + 
                       face_analysis['other_faces'])
    
    if total_faces > 0:
        complexity_score += (non_planar_faces / total_faces) * 2
    
    # Edge complexity
    total_edges = edge_analysis['total_edges']
    curved_edges = edge_analysis['curved_edges']
    
    if total_edges > 0:
        complexity_score += (curved_edges / total_edges) * 1.5
    
    # Size complexity
    bbox = geometry_analysis['bounding_box']
    volume = geometry_analysis['volume_mm3']
    
    # Large parts are more complex to machine
    if volume > 1000000:  # > 1000 cm³
        complexity_score += 1
    
    # Determine complexity level
    if complexity_score < 0.5:
        complexity_level = 'simple'
    elif complexity_score < 1.5:
        complexity_level = 'moderate'
    elif complexity_score < 3.0:
        complexity_level = 'complex'
    else:
        complexity_level = 'very_complex'
    
    return {
        'score': round(complexity_score, 3),
        'level': complexity_level,
        'factors': {
            'non_planar_ratio': round(non_planar_faces / total_faces if total_faces > 0 else 0, 3),
            'curved_edge_ratio': round(curved_edges / total_edges if total_edges > 0 else 0, 3),
            'size_factor': 1 if volume > 1000000 else 0
        }
    }

def detect_machining_features(shape):
    """Detect common machining features"""
    features = {
        'holes': 0,
        'pockets': 0,
        'slots': 0,
        'chamfers': 0,
        'fillets': 0,
        'threads': 0
    }
    
    # This is a simplified detection - in practice, more sophisticated algorithms would be used
    # For now, we'll estimate based on geometry analysis
    
    return features

def extract_volume(filepath):
    """
    Extract volume from STP file and convert to proper units
    Returns: dict with volume information
    """
    try:
        # Load the mesh from STP file
        mesh = trimesh.load(filepath)
        
        # Get bounding box to detect units
        bounds = mesh.bounds
        width = bounds[1][0] - bounds[0][0]
        height = bounds[1][1] - bounds[0][1]
        depth = bounds[1][2] - bounds[0][2]
        
        # Detect units and convert to millimeters
        unit_scale = 1.0  # Default to mm
        detected_unit = "mm"
        
        # Check if dimensions are in meters (typically < 1)
        if width < 1 and height < 1 and depth < 1:
            unit_scale = 1000.0  # Convert meters to mm
            detected_unit = "m"
        # Check if dimensions are in inches (typically 0.5-20)
        elif width < 20 and height < 20 and depth < 20 and (width > 0.5 or height > 0.5 or depth > 0.5):
            unit_scale = 25.4  # Convert inches to mm
            detected_unit = "in"
        # Check if dimensions are in centimeters (typically 1-100)
        elif width < 100 and height < 100 and depth < 100 and (width > 1 or height > 1 or depth > 1):
            unit_scale = 10.0  # Convert cm to mm
            detected_unit = "cm"
        
        # Calculate volume in original units, then convert to mm³
        volume_original = mesh.volume
        volume_mm3 = volume_original * (unit_scale ** 3)
        
        # Convert to cm³ and ml
        volume_cm3 = volume_mm3 / 1000  # 1 cm³ = 1000 mm³
        volume_ml = volume_cm3  # 1 cm³ = 1 ml
        
        # Calculate bounding box volume for comparison
        bbox_volume = np.prod(bounds[1] - bounds[0]) * (unit_scale ** 3)
        
        return {
            'volume_mm3': round(volume_mm3, 2),
            'volume_cm3': round(volume_cm3, 2),
            'volume_ml': round(volume_ml, 2),
            'bbox_volume_mm3': round(bbox_volume, 2),
            'solidity': round(volume_mm3 / bbox_volume, 4) if bbox_volume > 0 else 0,
            'detected_unit': detected_unit,
            'unit_scale': unit_scale
        }
        
    except Exception as e:
        st.error(f"Error extracting volume: {str(e)}")
        return None

def extract_dimensions(filepath):
    """
    Extract dimensions from STP file and convert to millimeters
    Returns: dict with dimensions in mm
    """
    try:
        # Load the mesh from STP file
        mesh = trimesh.load(filepath)
        
        # Get bounding box
        bounds = mesh.bounds
        min_point = bounds[0]
        max_point = bounds[1]
        
        # Calculate dimensions
        width = max_point[0] - min_point[0]
        height = max_point[1] - min_point[1]
        depth = max_point[2] - min_point[2]
        
        # Detect units and convert to millimeters
        # If dimensions are very small (< 1), likely in meters
        # If dimensions are very large (> 1000), likely in millimeters
        # If dimensions are medium (1-100), check the scale
        
        unit_scale = 1.0  # Default to mm
        detected_unit = "mm"
        
        # Check if dimensions are in meters (typically < 1)
        if width < 1 and height < 1 and depth < 1:
            unit_scale = 1000.0  # Convert meters to mm
            detected_unit = "m"
        # Check if dimensions are in inches (typically 0.5-20)
        elif width < 20 and height < 20 and depth < 20 and (width > 0.5 or height > 0.5 or depth > 0.5):
            unit_scale = 25.4  # Convert inches to mm
            detected_unit = "in"
        # Check if dimensions are in centimeters (typically 1-100)
        elif width < 100 and height < 100 and depth < 100 and (width > 1 or height > 1 or depth > 1):
            unit_scale = 10.0  # Convert cm to mm
            detected_unit = "cm"
        
        # Convert all dimensions to millimeters
        width_mm = width * unit_scale
        height_mm = height * unit_scale
        depth_mm = depth * unit_scale
        
        # Convert surface area to mm²
        surface_area_mm2 = mesh.area * (unit_scale ** 2)
        
        # Convert bounding box points to mm
        min_x_mm = min_point[0] * unit_scale
        min_y_mm = min_point[1] * unit_scale
        min_z_mm = min_point[2] * unit_scale
        max_x_mm = max_point[0] * unit_scale
        max_y_mm = max_point[1] * unit_scale
        max_z_mm = max_point[2] * unit_scale
        
        return {
            'width_mm': round(width_mm, 2),
            'height_mm': round(height_mm, 2),
            'depth_mm': round(depth_mm, 2),
            'surface_area_mm2': round(surface_area_mm2, 2),
            'min_x': round(min_x_mm, 2),
            'min_y': round(min_y_mm, 2),
            'min_z': round(min_z_mm, 2),
            'max_x': round(max_x_mm, 2),
            'max_y': round(max_y_mm, 2),
            'max_z': round(max_z_mm, 2),
            'detected_unit': detected_unit,
            'unit_scale': unit_scale
        }
        
    except Exception as e:
        st.error(f"Error extracting dimensions: {str(e)}")
        return None

def calculate_weight_from_stp(volume_info, material_density):
    """
    Calculate weight from STP volume
    Args:
        volume_info: dict with volume data
        material_density: density in kg/m³
    Returns: weight in kg
    """
    if not volume_info:
        return 0
    
    # Convert mm³ to m³
    volume_m3 = volume_info['volume_mm3'] / 1000000000  # 1 m³ = 1,000,000,000 mm³
    
    # Calculate weight in kg
    weight_kg = volume_m3 * material_density
    
    return round(weight_kg, 4)

def get_3d_printing_material_density(material_type):
    """
    Get 3D printing material density in kg/m³
    """
    densities = {
        'PLA': 1250,      # kg/m³
        'ABS': 1050,      # kg/m³
        'PETG': 1270,     # kg/m³
        'TPU': 1200,      # kg/m³
        'Resin': 1100,    # kg/m³
        'Metal Powder': 7850,  # kg/m³ (steel)
        'Carbon Fiber': 1600,  # kg/m³
        'Other': 1200     # kg/m³
    }
    
    return densities.get(material_type, 1200)

def get_cnc_material_density(material_type):
    """
    Get CNC machining material density in kg/m³
    """
    densities = {
        'Steel': 7850,           # kg/m³
        'Aluminum': 2700,        # kg/m³
        'Stainless Steel': 8000, # kg/m³
        'Copper': 8960,          # kg/m³
        'Brass': 8500,           # kg/m³
        'Plastic': 1200,         # kg/m³
        'Wood': 600,             # kg/m³
        'Composite': 1600,       # kg/m³
        'Titanium': 4500,        # kg/m³
        'Other': 5000            # kg/m³
    }
    
    return densities.get(material_type, 5000)

def get_material_hardness(material_type):
    """
    Get material hardness in HRC (Rockwell C scale)
    """
    hardness_values = {
        'Steel': 45,             # HRC
        'Aluminum': 15,          # HRC
        'Stainless Steel': 35,   # HRC
        'Copper': 20,            # HRC
        'Brass': 25,             # HRC
        'Plastic': 5,            # HRC
        'Wood': 2,               # HRC
        'Composite': 30,         # HRC
        'Titanium': 40,          # HRC
        'Other': 25              # HRC
    }
    
    return hardness_values.get(material_type, 25)

def get_material_density(material_type):
    """
    Get material density in kg/cm³
    """
    density_values = {
        'Steel': 7.85,           # kg/cm³
        'Aluminum': 2.70,        # kg/cm³
        'Stainless Steel': 8.00, # kg/cm³
        'Copper': 8.96,          # kg/cm³
        'Brass': 8.50,           # kg/cm³
        'Plastic': 1.20,         # kg/cm³
        'Wood': 0.60,            # kg/cm³
        'Stone': 2.50,           # kg/cm³
        'Glass': 2.50,           # kg/cm³
        'Composite': 1.60,       # kg/cm³
        'Titanium': 4.50,        # kg/cm³
        'Other': 5.00            # kg/cm³
    }
    
    return density_values.get(material_type, 5.00)

def estimate_print_time(volume_cm3, layer_height, print_speed, infill_percentage):
    """
    Estimate 3D printing time
    Args:
        volume_cm3: volume in cm³
        layer_height: layer height in mm
        print_speed: print speed in mm/s
        infill_percentage: infill percentage (0-100)
    Returns: estimated time in hours
    """
    # Base calculation (simplified)
    # This is a rough estimation - real calculations are more complex
    
    # Layer height in cm
    layer_height_cm = layer_height / 10
    
    # Effective volume considering infill
    effective_volume = volume_cm3 * (infill_percentage / 100)
    
    # Rough time estimation (this is simplified)
    # In reality, this would depend on many factors like:
    # - Print speed
    # - Layer height
    # - Infill pattern
    # - Support material
    # - Cooling time
    
    base_time_hours = effective_volume * 0.5  # Rough estimate: 0.5 hours per cm³
    
    # Adjust for layer height (thinner layers = more time)
    layer_factor = 0.2 / layer_height_cm  # Normalize to 0.2mm layer height
    
    # Adjust for print speed
    speed_factor = 60 / print_speed  # Normalize to 60 mm/s
    
    estimated_time = base_time_hours * layer_factor * speed_factor
    
    return round(max(0.1, estimated_time), 2)  # Minimum 0.1 hours

def estimate_cnc_machining_time(volume_cm3, surface_area_mm2, complexity_score, material_hardness, tolerance_level):
    """
    Estimate CNC machining time
    Args:
        volume_cm3: volume in cm³
        surface_area_mm2: surface area in mm²
        complexity_score: geometric complexity score (0-4)
        material_hardness: material hardness in HRC
        tolerance_level: tolerance level in mm
    Returns: estimated time in hours
    """
    # Base machining time calculation
    # Volume factor (roughing time)
    volume_time = volume_cm3 * 0.1  # 0.1 hours per cm³ for roughing
    
    # Surface area factor (finishing time)
    surface_time = surface_area_mm2 * 0.0001  # 0.0001 hours per mm² for finishing
    
    # Complexity factor
    complexity_time = complexity_score * 2  # 2 hours per complexity unit
    
    # Material hardness factor
    hardness_time = material_hardness * 0.05  # 0.05 hours per HRC point
    
    # Tolerance factor (tighter tolerances = more time)
    tolerance_time = (0.1 - tolerance_level) * 10  # More time for tighter tolerances
    
    total_time = volume_time + surface_time + complexity_time + hardness_time + tolerance_time
    
    return round(max(0.5, total_time), 2)  # Minimum 0.5 hours

def predict_cnc_cost_ml(volume_cm3, surface_area_mm2, complexity_score, material_hardness, tolerance_level):
    """
    Predict CNC machining cost using Machine Learning
    """
    global cnc_analyzer
    
    if not ML_AVAILABLE or cnc_analyzer is None or cnc_analyzer.ml_model is None:
        return None
    
    try:
        # Prepare features
        features = np.array([[volume_cm3, surface_area_mm2, complexity_score, material_hardness, tolerance_level]])
        
        # Scale features
        features_scaled = cnc_analyzer.scaler.transform(features)
        
        # Predict cost
        predicted_cost = cnc_analyzer.ml_model.predict(features_scaled)[0]
        
        return round(max(100, predicted_cost), 2)  # Minimum Rs 100
        
    except Exception as e:
        print(f"ML prediction failed: {e}")
        return None

def display_stp_info(stp_data):
    """
    Display STP file information in Streamlit
    """
    if not stp_data['success']:
        st.error("Failed to process STP file")
        return
    
    st.success(f"✅ Successfully processed: {stp_data['filename']}")
    
    # Show detected units if available
    if stp_data['volume'] and 'detected_unit' in stp_data['volume']:
        detected_unit = stp_data['volume']['detected_unit']
        st.info(f"📏 **Detected Units:** {detected_unit} (converted to mm)")
    
    # Display volume information
    if stp_data['volume']:
        vol = stp_data['volume']
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Volume (cm³)", f"{vol['volume_cm3']:.2f}")
        with col2:
            st.metric("Volume (ml)", f"{vol['volume_ml']:.2f}")
        with col3:
            st.metric("Volume (mm³)", f"{vol['volume_mm3']:.0f}")
        with col4:
            st.metric("Solidity", f"{vol['solidity']:.3f}")
    
    # Display dimensions
    if stp_data['dimensions']:
        dims = stp_data['dimensions']
        st.write("**📏 Dimensions:**")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Width (mm)", f"{dims['width_mm']:.2f}")
        with col2:
            st.metric("Height (mm)", f"{dims['height_mm']:.2f}")
        with col3:
            st.metric("Depth (mm)", f"{dims['depth_mm']:.2f}")
        with col4:
            st.metric("Surface Area (mm²)", f"{dims['surface_area_mm2']:.0f}")
        
        # Show bounding box info
        with st.expander("🔍 Bounding Box Information"):
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**Min Point:** ({dims['min_x']:.2f}, {dims['min_y']:.2f}, {dims['min_z']:.2f})")
            with col2:
                st.write(f"**Max Point:** ({dims['max_x']:.2f}, {dims['max_y']:.2f}, {dims['max_z']:.2f})")
    
    # Display advanced analysis if available
    if stp_data.get('advanced_analysis') and stp_data['pythonocc_available']:
        advanced = stp_data['advanced_analysis']
        
        st.write("**🔬 Advanced Geometric Analysis:**")
        
        # Complexity assessment
        if 'complexity' in advanced:
            complexity = advanced['complexity']
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Complexity Score", f"{complexity['score']:.3f}")
            with col2:
                st.metric("Complexity Level", complexity['level'].title())
            with col3:
                st.metric("Non-planar Ratio", f"{complexity['factors']['non_planar_ratio']:.3f}")
        
        # Face analysis
        if 'faces' in advanced:
            faces = advanced['faces']
            with st.expander("📐 Face Analysis"):
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Total Faces", faces['total_faces'])
                with col2:
                    st.metric("Planar Faces", faces['planar_faces'])
                with col3:
                    st.metric("Cylindrical Faces", faces['cylindrical_faces'])
                with col4:
                    st.metric("Other Faces", faces['other_faces'])
        
        # Edge analysis
        if 'edges' in advanced:
            edges = advanced['edges']
            with st.expander("📏 Edge Analysis"):
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Total Edges", edges['total_edges'])
                with col2:
                    st.metric("Curved Edges", edges['curved_edges'])
    
    # Show PythonOCC availability status
    if not stp_data['pythonocc_available']:
        st.warning("⚠️ PythonOCC not available. Advanced CNC analysis features are disabled.") 