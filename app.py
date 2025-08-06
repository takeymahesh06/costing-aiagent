import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import json
import os
from dxf_processor import process_dxf_file, display_dxf_info, calculate_weight_from_dxf, get_material_density, estimate_piercing_points
from stp_processor import (
    process_stp_file, display_stp_info, calculate_weight_from_stp, 
    get_3d_printing_material_density, estimate_print_time, get_cnc_material_density,
    get_material_hardness, get_material_density, estimate_cnc_machining_time, predict_cnc_cost_ml,
    CNCGeometryAnalyzer
)
from dfm_analyzer import dfm_analysis_form

# Page configuration
st.set_page_config(
    page_title="Manufacturing Cost Calculator AI Agent",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .process-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
        border-left: 4px solid #1f77b4;
    }
    .cost-display {
        background-color: #e8f4fd;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 2px solid #1f77b4;
    }
</style>
""", unsafe_allow_html=True)

def load_sample_laser_data():
    """Load sample data from the Mukund CSV file"""
    try:
        import pandas as pd
        df = pd.read_csv('data/lasercut_mukund_v1.csv', skiprows=3)  # Skip header rows
        # Clean the data and get valid rows
        df = df.dropna(subset=['Material Grade', 'size- X', 'size- Y', 'Net weight in kg'])
        return df.head(10)  # Return first 10 valid rows
    except Exception as e:
        st.error(f"Error loading sample data: {e}")
        return None

def main():
    # Header
    st.markdown('<h1 class="main-header">🏭 Manufacturing Cost Calculator AI Agent</h1>', unsafe_allow_html=True)
    
    # Sidebar for navigation
    with st.sidebar:
        st.header("📋 Manufacturing Processes")
        
        # Process selection
        process_options = [
            "Laser Cutting",
            "Water Jet Cutting", 
            "CNC Milling",
            "CNC Turning",
            "3D Printing",
            "Sheet Metal Fabrication",
            "Welding",
            "Powder Coating",
            "Anodizing",
            "Material Cost Calculator",
            "DFM Analysis"
        ]
        
        selected_process = st.selectbox(
            "Select Manufacturing Process:",
            process_options,
            index=0
        )
        
        st.markdown("---")
        st.markdown("### 📊 Cost Factors")
        st.markdown("Each process considers:")
        st.markdown("- Material type and properties")
        st.markdown("- Dimensions and thickness")
        st.markdown("- Quantity and batch size")
        st.markdown("- Process-specific parameters")
        
        st.markdown("---")
        st.markdown("### 🔧 Laser Cutting (Mukund Format)")
        st.markdown("Based on CSV data structure:")
        st.markdown("- Material Grade (MS, SS, etc.)")
        st.markdown("- Thickness (mm)")
        st.markdown("- Size X & Y dimensions")
        st.markdown("- Net weight in kg")
        st.markdown("- Cutting length in mm")
        st.markdown("- Start point count")
        st.markdown("- **All costs in Rupees (₹)**")
        st.markdown("- **DXF file upload support**")
        
        st.markdown("---")
        st.markdown("### 🖨️ 3D Printing (Enhanced)")
        st.markdown("Volume-based cost calculation:")
        st.markdown("- Material cost per cm³")
        st.markdown("- Infill percentage (10-100%)")
        st.markdown("- Print speed and layer height")
        st.markdown("- Support material calculation")
        st.markdown("- **STP file upload support**")
        st.markdown("- **Print time estimation**")
        
        st.markdown("---")
        st.markdown("### ℹ️ About")
        st.markdown("AI-powered cost estimation for various manufacturing processes.")
    
    # Main content area
    st.markdown(f"## 🔧 {selected_process} Cost Calculator")
    
    # Process-specific input forms
    if selected_process == "Laser Cutting":
        laser_cutting_form()
    elif selected_process == "Water Jet Cutting":
        water_jet_cutting_form()
    elif selected_process == "CNC Milling":
        cnc_milling_form()
    elif selected_process == "CNC Turning":
        cnc_turning_form()
    elif selected_process == "3D Printing":
        printing_3d_form()
    elif selected_process == "Sheet Metal Fabrication":
        sheet_metal_form()
    elif selected_process == "Welding":
        welding_form()
    elif selected_process == "Powder Coating":
        powder_coating_form()
    elif selected_process == "Anodizing":
        anodizing_form()
    elif selected_process == "Material Cost Calculator":
        material_cost_calculator_form()
    elif selected_process == "DFM Analysis":
        dfm_analysis_form()

def laser_cutting_form():
    """Laser cutting cost calculation form based on Mukund data structure"""
    st.markdown('<div class="process-card">', unsafe_allow_html=True)
    
    # DXF File Upload Section
    st.subheader("📁 DXF File Upload (Optional)")
    uploaded_file = st.file_uploader(
        "Upload DXF file to auto-extract dimensions and parameters",
        type=['dxf'],
        help="Upload a DXF file to automatically extract dimensions, perimeter, and estimate parameters"
    )
    
    # Process DXF file if uploaded
    dxf_data = None
    if uploaded_file is not None:
        # Get initial material and thickness for weight calculation
        initial_material = "MS"  # Default material
        initial_thickness = 2.0  # Default thickness
        
        with st.spinner("Processing DXF file..."):
            dxf_data = process_dxf_file(uploaded_file, initial_thickness, initial_material)
        
        if dxf_data and dxf_data['success']:
            display_dxf_info(dxf_data)
            
            # Show auto-calculated values
            st.info("💡 **Auto-calculated values from DXF file will be used as defaults in the form below**")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📋 Material & Dimensions")
        
        # Material Grade (as per CSV structure)
        material_grade = st.selectbox(
            "Material Grade:",
            ["MS", "SS", "Aluminum", "Copper", "Brass", "Plastic", "Wood", "Other"]
        )
        
        # Size X and Y (as per CSV structure)
        default_size_x = dxf_data['dimensions']['width'] if dxf_data and dxf_data['success'] and dxf_data['dimensions'] else 100.0
        default_size_y = dxf_data['dimensions']['height'] if dxf_data and dxf_data['success'] and dxf_data['dimensions'] else 100.0
        
        size_x = st.number_input("Size X (mm):", min_value=1.0, value=default_size_x, step=0.1)
        size_y = st.number_input("Size Y (mm):", min_value=1.0, value=default_size_y, step=0.1)
        
        # Thickness (as per CSV structure)
        thickness = st.number_input("Thickness (mm):", min_value=0.1, max_value=50.0, value=2.0, step=0.1)
        
        # Net weight in kg (as per CSV structure) - Auto-calculate if DXF data available
        if dxf_data and dxf_data['success'] and dxf_data['weight']:
            # Use the more accurate weight calculation from DXF
            default_weight = dxf_data['weight']['net_weight_kg']
        elif dxf_data and dxf_data['success'] and dxf_data['dimensions']:
            # Fallback to simple calculation
            material_density = get_material_density(material_grade)
            calculated_weight = calculate_weight_from_dxf(dxf_data['dimensions'], thickness, material_density)
            default_weight = calculated_weight if calculated_weight > 0 else 1.0
        else:
            default_weight = 1.0
            
        net_weight_kg = st.number_input("Net Weight (kg):", min_value=0.001, value=default_weight, step=0.001)
        
        # Show weight calculation info if DXF is uploaded
        if dxf_data and dxf_data['success'] and dxf_data['weight']:
            weight_info = dxf_data['weight']
            st.info(f"📊 **Weight calculated from DXF:** {weight_info['net_weight_kg']:.4f} kg (Material: {material_grade}, Thickness: {thickness}mm)")
            
            # Show recalculation option
            if st.button("🔄 Recalculate Weight with Current Parameters"):
                with st.spinner("Recalculating weight..."):
                    # Recalculate weight with current material and thickness
                    new_weight_info = calculate_net_weight_from_dxf(
                        uploaded_file.name, thickness, material_grade
                    )
                    if new_weight_info:
                        st.success(f"✅ New weight: {new_weight_info['net_weight_kg']:.4f} kg")
                        # Update the weight input (this would need session state for full implementation)
        
        # Quantity
        quantity = st.number_input("Quantity:", min_value=1, value=1, step=1)
    
    with col2:
        st.subheader("⚙️ Process Parameters")
        
        # Cutting length in mm (as per CSV structure) - Auto-calculate from DXF perimeter
        default_cutting_length = dxf_data['perimeter']['perimeter'] if dxf_data and dxf_data['success'] and dxf_data['perimeter'] else 500.0
        cutting_length_mm = st.number_input("Cutting Length (mm):", min_value=1.0, value=float(default_cutting_length), step=1.0)
        
        # Start Point (as per CSV structure) - Auto-estimate from DXF entities
        if dxf_data and dxf_data['success'] and dxf_data['perimeter']:
            estimated_piercing = estimate_piercing_points(dxf_data['perimeter']['entity_counts'])
            default_start_pt = estimated_piercing
        else:
            default_start_pt = 1
            
        start_pt = st.number_input("Start Point:", min_value=1, value=default_start_pt, step=1)
        
        # Laser type
        laser_type = st.selectbox(
            "Laser Type:",
            ["CO2 Laser", "Fiber Laser", "Nd:YAG Laser"]
        )
        
        # Cutting speed (mm/min)
        cutting_speed = st.number_input("Cutting Speed (mm/min):", min_value=100, value=1500, step=100)
        
        # Additional options
        st.subheader("🔧 Additional Options")
        include_setup = st.checkbox("Include Setup Time", value=True)
        include_finishing = st.checkbox("Include Finishing", value=False)
        include_bending = st.checkbox("Include Bending", value=False)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Sample data section
    with st.expander("📊 Sample Data from Mukund CSV"):
        sample_data = load_sample_laser_data()
        if sample_data is not None:
            st.write("Sample laser cutting data from Mukund CSV file:")
            # Display relevant columns
            display_cols = ['Material Grade', 'Thk', 'size- X', 'size- Y', 'Net weight in kg', 'Cutting length in mm', 'Start Pt']
            st.dataframe(sample_data[display_cols].head(5), use_container_width=True)
            st.info("💡 Use these sample values as reference for your calculations")
    
    # Calculate button
    if st.button("💰 Calculate Cost", type="primary"):
        cost = calculate_laser_cutting_cost_mukund(
            material_grade, size_x, size_y, thickness, net_weight_kg, cutting_length_mm, start_pt, quantity,
            laser_type, cutting_speed, include_setup, include_finishing, include_bending
        )
        
        display_cost_result(cost, "Laser Cutting")

def water_jet_cutting_form():
    """Water jet cutting cost calculation form"""
    st.markdown('<div class="process-card">', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📋 Material & Dimensions")
        
        material_type = st.selectbox(
            "Material Type:",
            ["Steel", "Aluminum", "Stainless Steel", "Copper", "Brass", "Plastic", "Wood", "Stone", "Glass", "Other"]
        )
        
        thickness = st.number_input(
            "Thickness (mm):",
            min_value=0.1,
            max_value=200.0,
            value=5.0,
            step=0.1
        )
        
        length = st.number_input("Length (mm):", min_value=1.0, value=100.0, step=1.0)
        width = st.number_input("Width (mm):", min_value=1.0, value=100.0, step=1.0)
        quantity = st.number_input("Quantity:", min_value=1, value=1, step=1)
    
    with col2:
        st.subheader("⚙️ Process Parameters")
        
        water_jet_type = st.selectbox(
            "Water Jet Type:",
            ["Pure Water", "Abrasive Water Jet"]
        )
        
        cutting_type = st.selectbox(
            "Cutting Type:",
            ["Straight Cut", "Contour Cut", "Complex Geometry"]
        )
        
        material_grade = st.selectbox(
            "Material Grade:",
            ["Standard", "Premium", "High-Performance"]
        )
        
        st.subheader("🔧 Additional Options")
        include_setup = st.checkbox("Include Setup Time", value=True)
        include_finishing = st.checkbox("Include Finishing", value=False)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    if st.button("💰 Calculate Cost", type="primary"):
        cost = calculate_water_jet_cost(
            material_type, thickness, length, width, quantity,
            water_jet_type, cutting_type, material_grade,
            include_setup, include_finishing
        )
        
        display_cost_result(cost, "Water Jet Cutting")

def cnc_milling_form():
    """Enhanced CNC milling cost calculation form with STP file support and ML prediction"""
    st.markdown('<div class="process-card">', unsafe_allow_html=True)
    
    # STP File Upload Section
    st.subheader("📁 STP File Upload (Optional)")
    uploaded_stp = st.file_uploader(
        "Upload STP file to auto-extract geometry and enable advanced cost analysis",
        type=['stp', 'step'],
        help="Upload a STP file to automatically extract volume, dimensions, complexity, and enable ML-based cost prediction"
    )
    
    # Process STP file if uploaded
    stp_data = None
    if uploaded_stp is not None:
        with st.spinner("Processing STP file with advanced geometry analysis..."):
            stp_data = process_stp_file(uploaded_stp)
        
        if stp_data and stp_data['success']:
            display_stp_info(stp_data)
            st.info("💡 **Auto-calculated values from STP file will be used for enhanced cost analysis**")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📋 Material & Dimensions")
        
        material_type = st.selectbox(
            "Material Type:",
            ["Steel", "Aluminum", "Stainless Steel", "Copper", "Brass", "Plastic", "Wood", "Composite", "Titanium", "Other"]
        )
        
        # Auto-populate dimensions from STP if available
        if stp_data and stp_data['success'] and stp_data['dimensions']:
            default_length = stp_data['dimensions']['width_mm']
            default_width = stp_data['dimensions']['depth_mm']
            default_height = stp_data['dimensions']['height_mm']
        else:
            default_length = 100.0
            default_width = 100.0
            default_height = 50.0
        
        length = st.number_input("Length (mm):", min_value=1.0, value=default_length, step=1.0)
        width = st.number_input("Width (mm):", min_value=1.0, value=default_width, step=1.0)
        height = st.number_input("Height (mm):", min_value=1.0, value=default_height, step=1.0)
        
        # Volume calculation
        volume_cm3 = (length * width * height) / 1000  # Convert mm³ to cm³
        if stp_data and stp_data['success'] and stp_data['volume']:
            volume_cm3 = stp_data['volume']['volume_cm3']
        
        st.metric("Volume (cm³)", f"{volume_cm3:.2f}")
        
        quantity = st.number_input("Quantity:", min_value=1, value=1, step=1)
    
    with col2:
        st.subheader("⚙️ Process Parameters")
        
        cnc_type = st.selectbox(
            "CNC Type:",
            ["3-Axis", "4-Axis", "5-Axis"]
        )
        
        operation_type = st.selectbox(
            "Operation Type:",
            ["Face Milling", "End Milling", "Drilling", "Tapping", "Complex 3D", "Multi-Surface"]
        )
        
        # Tolerance level (important for cost calculation)
        tolerance_level = st.selectbox(
            "Tolerance Level:",
            ["0.1mm (Standard)", "0.05mm (Precision)", "0.02mm (High Precision)", "0.01mm (Ultra Precision)"],
            help="Tighter tolerances increase machining time and cost"
        )
        
        # Extract tolerance value
        tolerance_value = float(tolerance_level.split('mm')[0])
        
        st.subheader("🔧 Additional Options")
        include_setup = st.checkbox("Include Setup Time", value=True)
        include_finishing = st.checkbox("Include Finishing", value=False)
        include_inspection = st.checkbox("Include Inspection", value=False)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Show advanced analysis if STP data is available
    if stp_data and stp_data['success'] and stp_data.get('advanced_analysis'):
        advanced = stp_data['advanced_analysis']
        
        with st.expander("🔬 Advanced Machining Analysis"):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if 'complexity' in advanced:
                    complexity = advanced['complexity']
                    st.metric("Complexity Score", f"{complexity['score']:.3f}")
                    st.metric("Complexity Level", complexity['level'].title())
            
            with col2:
                if 'faces' in advanced:
                    faces = advanced['faces']
                    st.metric("Total Faces", faces['total_faces'])
                    st.metric("Non-planar Faces", faces['cylindrical_faces'] + faces['conical_faces'] + faces['spherical_faces'] + faces['other_faces'])
            
            with col3:
                if 'edges' in advanced:
                    edges = advanced['edges']
                    st.metric("Total Edges", edges['total_edges'])
                    st.metric("Curved Edges", edges['curved_edges'])
            
            # Show estimated machining time
            if 'complexity' in advanced and stp_data['volume']:
                complexity_score = advanced['complexity']['score']
                surface_area = stp_data['dimensions']['surface_area_mm2']
                material_hardness = get_material_hardness(material_type)
                
                estimated_time = estimate_cnc_machining_time(
                    volume_cm3, surface_area, complexity_score, material_hardness, tolerance_value
                )
                
                st.info(f"⏱️ **Estimated Machining Time:** {estimated_time} hours")
    
    if st.button("💰 Calculate Cost", type="primary"):
        # Use enhanced cost calculation with STP data if available
        if stp_data and stp_data['success'] and stp_data.get('advanced_analysis'):
            cost = calculate_cnc_milling_cost_enhanced(
                material_type, volume_cm3, stp_data['dimensions']['surface_area_mm2'], quantity,
                cnc_type, operation_type, tolerance_value, stp_data['advanced_analysis'],
                include_setup, include_finishing, include_inspection
            )
        else:
            # Fallback to basic calculation
            cost = calculate_cnc_milling_cost(
                material_type, length, width, height, quantity,
                cnc_type, operation_type, "Standard",
                include_setup, include_finishing
            )
        
        display_cost_result(cost, "CNC Milling")

def cnc_turning_form():
    """CNC turning cost calculation form"""
    st.markdown('<div class="process-card">', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📋 Material & Dimensions")
        
        material_type = st.selectbox(
            "Material Type:",
            ["Steel", "Aluminum", "Stainless Steel", "Copper", "Brass", "Plastic", "Other"]
        )
        
        diameter = st.number_input("Diameter (mm):", min_value=1.0, value=50.0, step=1.0)
        length = st.number_input("Length (mm):", min_value=1.0, value=100.0, step=1.0)
        quantity = st.number_input("Quantity:", min_value=1, value=1, step=1)
    
    with col2:
        st.subheader("⚙️ Process Parameters")
        
        lathe_type = st.selectbox(
            "Lathe Type:",
            ["2-Axis", "3-Axis", "Multi-Axis"]
        )
        
        operation_type = st.selectbox(
            "Operation Type:",
            ["Facing", "Turning", "Boring", "Threading", "Grooving"]
        )
        
        material_grade = st.selectbox(
            "Material Grade:",
            ["Standard", "Premium", "High-Performance"]
        )
        
        st.subheader("🔧 Additional Options")
        include_setup = st.checkbox("Include Setup Time", value=True)
        include_finishing = st.checkbox("Include Finishing", value=False)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    if st.button("💰 Calculate Cost", type="primary"):
        cost = calculate_cnc_turning_cost(
            material_type, diameter, length, quantity,
            lathe_type, operation_type, material_grade,
            include_setup, include_finishing
        )
        
        display_cost_result(cost, "CNC Turning")

def printing_3d_form():
    """3D printing cost calculation form with STP file support"""
    st.markdown('<div class="process-card">', unsafe_allow_html=True)
    
    # STP File Upload Section
    st.subheader("📁 STP File Upload (Optional)")
    uploaded_stp = st.file_uploader(
        "Upload STP file to auto-extract volume and dimensions",
        type=['stp', 'step'],
        help="Upload a STP file to automatically extract volume, dimensions, and estimate parameters"
    )
    
    # Process STP file if uploaded
    stp_data = None
    if uploaded_stp is not None:
        with st.spinner("Processing STP file..."):
            stp_data = process_stp_file(uploaded_stp)
        
        if stp_data and stp_data['success']:
            display_stp_info(stp_data)
            st.info("💡 **Auto-calculated values from STP file will be used as defaults in the form below**")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📋 Material & Dimensions")
        
        material_type = st.selectbox(
            "Material Type:",
            ["PLA", "ABS", "PETG", "TPU", "Resin", "Metal Powder", "Carbon Fiber", "Other"]
        )
        
        # Auto-populate dimensions from STP if available
        if stp_data and stp_data['success'] and stp_data['dimensions']:
            default_length = stp_data['dimensions']['width_mm']
            default_width = stp_data['dimensions']['depth_mm']
            default_height = stp_data['dimensions']['height_mm']
        else:
            default_length = 100.0
            default_width = 100.0
            default_height = 100.0
        
        length = st.number_input("Length (mm):", min_value=1.0, value=default_length, step=1.0)
        width = st.number_input("Width (mm):", min_value=1.0, value=default_width, step=1.0)
        height = st.number_input("Height (mm):", min_value=1.0, value=default_height, step=1.0)
        
        # Volume calculation
        volume_cm3 = (length * width * height) / 1000  # Convert mm³ to cm³
        if stp_data and stp_data['success'] and stp_data['volume']:
            volume_cm3 = stp_data['volume']['volume_cm3']
        
        st.metric("Volume (cm³)", f"{volume_cm3:.2f}")
        
        quantity = st.number_input("Quantity:", min_value=1, value=1, step=1)
    
    with col2:
        st.subheader("⚙️ Process Parameters")
        
        printer_type = st.selectbox(
            "3D Printer Type:",
            ["FDM", "SLA", "SLS", "DLP", "Metal 3D Printing"]
        )
        
        layer_height = st.selectbox(
            "Layer Height:",
            ["0.1mm (High Quality)", "0.2mm (Standard)", "0.3mm (Fast)"]
        )
        
        # Infill percentage with default 100%
        infill_percentage = st.slider(
            "Infill Percentage:",
            min_value=10,
            max_value=100,
            value=100,
            step=5,
            help="Percentage of infill density (100% = solid)"
        )
        
        # Print speed
        print_speed = st.number_input(
            "Print Speed (mm/s):",
            min_value=10,
            max_value=200,
            value=60,
            step=10,
            help="Print speed in millimeters per second"
        )
        
        st.subheader("🔧 Additional Options")
        include_support = st.checkbox("Include Support Material", value=False)
        include_post_processing = st.checkbox("Include Post-Processing", value=False)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Show estimated print time if STP data is available
    if stp_data and stp_data['success'] and stp_data['volume']:
        # Extract layer height value
        layer_height_value = float(layer_height.split('mm')[0])
        
        estimated_time = estimate_print_time(
            stp_data['volume']['volume_cm3'],
            layer_height_value,
            print_speed,
            infill_percentage
        )
        
        st.info(f"⏱️ **Estimated Print Time:** {estimated_time} hours")
    
    if st.button("💰 Calculate Cost", type="primary"):
        cost = calculate_3d_printing_cost_enhanced(
            material_type, volume_cm3, quantity,
            printer_type, layer_height, infill_percentage, print_speed,
            include_support, include_post_processing
        )
        
        display_cost_result(cost, "3D Printing")

def sheet_metal_form():
    """Sheet metal fabrication cost calculation form"""
    st.markdown('<div class="process-card">', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📋 Material & Dimensions")
        
        material_type = st.selectbox(
            "Material Type:",
            ["Steel", "Aluminum", "Stainless Steel", "Copper", "Brass", "Galvanized Steel", "Other"]
        )
        
        thickness = st.number_input(
            "Thickness (mm):",
            min_value=0.1,
            max_value=20.0,
            value=2.0,
            step=0.1
        )
        
        length = st.number_input("Length (mm):", min_value=1.0, value=100.0, step=1.0)
        width = st.number_input("Width (mm):", min_value=1.0, value=100.0, step=1.0)
        quantity = st.number_input("Quantity:", min_value=1, value=1, step=1)
    
    with col2:
        st.subheader("⚙️ Process Parameters")
        
        fabrication_type = st.selectbox(
            "Fabrication Type:",
            ["Bending", "Cutting", "Punching", "Welding", "Assembly"]
        )
        
        complexity = st.selectbox(
            "Complexity:",
            ["Simple", "Moderate", "Complex", "Very Complex"]
        )
        
        material_grade = st.selectbox(
            "Material Grade:",
            ["Standard", "Premium", "High-Performance"]
        )
        
        st.subheader("🔧 Additional Options")
        include_setup = st.checkbox("Include Setup Time", value=True)
        include_finishing = st.checkbox("Include Finishing", value=False)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    if st.button("💰 Calculate Cost", type="primary"):
        cost = calculate_sheet_metal_cost(
            material_type, thickness, length, width, quantity,
            fabrication_type, complexity, material_grade,
            include_setup, include_finishing
        )
        
        display_cost_result(cost, "Sheet Metal Fabrication")

def welding_form():
    """Welding cost calculation form"""
    st.markdown('<div class="process-card">', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📋 Material & Dimensions")
        
        material_type = st.selectbox(
            "Material Type:",
            ["Steel", "Aluminum", "Stainless Steel", "Copper", "Brass", "Other"]
        )
        
        weld_length = st.number_input("Weld Length (mm):", min_value=1.0, value=100.0, step=1.0)
        thickness = st.number_input("Material Thickness (mm):", min_value=0.5, value=3.0, step=0.1)
        quantity = st.number_input("Quantity:", min_value=1, value=1, step=1)
    
    with col2:
        st.subheader("⚙️ Process Parameters")
        
        welding_type = st.selectbox(
            "Welding Type:",
            ["MIG", "TIG", "Stick", "Flux Core", "Laser Welding"]
        )
        
        joint_type = st.selectbox(
            "Joint Type:",
            ["Butt Joint", "Lap Joint", "T-Joint", "Corner Joint", "Edge Joint"]
        )
        
        position = st.selectbox(
            "Welding Position:",
            ["Flat", "Horizontal", "Vertical", "Overhead"]
        )
        
        st.subheader("🔧 Additional Options")
        include_prep = st.checkbox("Include Preparation", value=True)
        include_inspection = st.checkbox("Include Inspection", value=False)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    if st.button("💰 Calculate Cost", type="primary"):
        cost = calculate_welding_cost(
            material_type, weld_length, thickness, quantity,
            welding_type, joint_type, position,
            include_prep, include_inspection
        )
        
        display_cost_result(cost, "Welding")

def powder_coating_form():
    """Powder coating cost calculation form"""
    st.markdown('<div class="process-card">', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📋 Material & Dimensions")
        
        material_type = st.selectbox(
            "Material Type:",
            ["Steel", "Aluminum", "Stainless Steel", "Other"]
        )
        
        surface_area = st.number_input("Surface Area (sq cm):", min_value=1.0, value=1000.0, step=10.0)
        quantity = st.number_input("Quantity:", min_value=1, value=1, step=1)
    
    with col2:
        st.subheader("⚙️ Process Parameters")
        
        coating_type = st.selectbox(
            "Coating Type:",
            ["Standard", "Textured", "Metallic", "Clear", "Anti-Corrosive"]
        )
        
        color_type = st.selectbox(
            "Color Type:",
            ["Standard Color", "Custom Color", "RAL Color"]
        )
        
        thickness = st.selectbox(
            "Coating Thickness:",
            ["Thin (40-60 μm)", "Standard (60-80 μm)", "Thick (80-120 μm)"]
        )
        
        st.subheader("🔧 Additional Options")
        include_prep = st.checkbox("Include Surface Preparation", value=True)
        include_curing = st.checkbox("Include Curing", value=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    if st.button("💰 Calculate Cost", type="primary"):
        cost = calculate_powder_coating_cost(
            material_type, surface_area, quantity,
            coating_type, color_type, thickness,
            include_prep, include_curing
        )
        
        display_cost_result(cost, "Powder Coating")

def anodizing_form():
    """Anodizing cost calculation form"""
    st.markdown('<div class="process-card">', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📋 Material & Dimensions")
        
        material_type = st.selectbox(
            "Material Type:",
            ["Aluminum", "Titanium", "Magnesium", "Other"]
        )
        
        surface_area = st.number_input("Surface Area (sq cm):", min_value=1.0, value=1000.0, step=10.0)
        quantity = st.number_input("Quantity:", min_value=1, value=1, step=1)
    
    with col2:
        st.subheader("⚙️ Process Parameters")
        
        anodizing_type = st.selectbox(
            "Anodizing Type:",
            ["Type I (Chromic)", "Type II (Sulfuric)", "Type III (Hardcoat)", "Color Anodizing"]
        )
        
        thickness = st.selectbox(
            "Anodizing Thickness:",
            ["Thin (5-10 μm)", "Standard (10-25 μm)", "Thick (25-50 μm)", "Hardcoat (50+ μm)"]
        )
        
        color = st.selectbox(
            "Color:",
            ["Clear", "Black", "Gold", "Blue", "Red", "Custom"]
        )
        
        st.subheader("🔧 Additional Options")
        include_prep = st.checkbox("Include Surface Preparation", value=True)
        include_sealing = st.checkbox("Include Sealing", value=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    if st.button("💰 Calculate Cost", type="primary"):
        cost = calculate_anodizing_cost(
            material_type, surface_area, quantity,
            anodizing_type, thickness, color,
            include_prep, include_sealing
        )
        
        display_cost_result(cost, "Anodizing")

def material_cost_calculator_form():
    """Enhanced form for calculating material costs based on dimensions and material type."""
    st.markdown('<div class="process-card">', unsafe_allow_html=True)
    
    # STP File Upload Section (Optional)
    st.subheader("📁 STP File Upload (Optional)")
    uploaded_stp = st.file_uploader(
        "Upload STP file to auto-extract dimensions",
        type=['stp', 'step'],
        help="Upload a STP file to automatically extract volume and dimensions"
    )
    
    # Process STP file if uploaded
    stp_data = None
    if uploaded_stp is not None:
        with st.spinner("Processing STP file..."):
            stp_data = process_stp_file(uploaded_stp)
        
        if stp_data and stp_data['success']:
            display_stp_info(stp_data)
            st.info("💡 **Auto-calculated values from STP file will be used as defaults**")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📋 Material & Dimensions")
        
        material_type = st.selectbox(
            "Material Type:",
            ["Steel", "Aluminum", "Stainless Steel", "Copper", "Brass", "Plastic", "Wood", "Stone", "Glass", "Composite", "Titanium", "Other"]
        )
        
        # Auto-populate dimensions from STP if available
        if stp_data and stp_data['success'] and stp_data['dimensions']:
            default_length = max(stp_data['dimensions']['width_mm'], 1.0)
            default_width = max(stp_data['dimensions']['depth_mm'], 1.0)
            default_height = max(stp_data['dimensions']['height_mm'], 1.0)
        else:
            default_length = 100.0
            default_width = 100.0
            default_height = 100.0
        
        length = st.number_input("Length (mm):", min_value=1.0, value=default_length, step=1.0)
        width = st.number_input("Width (mm):", min_value=1.0, value=default_width, step=1.0)
        height = st.number_input("Height (mm):", min_value=1.0, value=default_height, step=1.0)
        
        # Volume calculation
        volume_cm3 = (length * width * height) / 1000  # Convert mm³ to cm³
        if stp_data and stp_data['success'] and stp_data['volume']:
            volume_cm3 = stp_data['volume']['volume_cm3']
        
        # Ensure minimum volume to prevent very small values
        volume_cm3 = max(volume_cm3, 0.001)  # Minimum 0.001 cm³
        
        st.metric("Volume (cm³)", f"{volume_cm3:.2f}")
        
        quantity = st.number_input("Quantity:", min_value=1, value=1, step=1)
        
        # Custom material cost input
        st.subheader("💰 Custom Material Cost")
        use_custom_cost = st.checkbox("Use Custom Material Cost per kg", value=False)
        
        if use_custom_cost:
            custom_cost_per_kg = st.number_input(
                "Custom Cost per kg (₹):",
                min_value=1.0,
                value=100.0,
                step=1.0
            )
        else:
            custom_cost_per_kg = None
    
    with col2:
        st.subheader("⚙️ Material Properties")
        
        # Material density (for weight calculation)
        material_density = get_material_density(material_type)
        st.info(f"📊 **Material Density:** {material_density:.2f} kg/cm³")
        
        # Weight calculation
        weight_kg = volume_cm3 * material_density * quantity
        # Ensure minimum weight to prevent very small values
        weight_kg = max(weight_kg, 0.001)  # Minimum 0.001 kg
        st.metric("Weight (kg):", f"{weight_kg:.4f}")
        
        # Material cost calculation
        if use_custom_cost and custom_cost_per_kg:
            material_cost_rate = custom_cost_per_kg
        else:
            material_cost_per_kg = {
                "Steel": 80, "Aluminum": 250, "Stainless Steel": 320, "Copper": 850, "Brass": 420,
                "Plastic": 50, "Wood": 200, "Stone": 2500, "Glass": 2500, "Composite": 300,
                "Titanium": 1500, "Other": 100
            }
            material_cost_rate = material_cost_per_kg.get(material_type, 100)
        
        material_cost = weight_kg * material_cost_rate
        st.metric("Material Cost (₹):", f"{material_cost:.2f}")
        
        st.subheader("💰 Material Cost Summary")
        st.metric("Material Cost (₹):", f"{material_cost:.2f}")
        st.metric("Cost per Unit (₹):", f"{material_cost/quantity:.2f}")
        
        # Total cost calculation (material cost only)
        total_cost = material_cost
        cost_per_unit = material_cost / quantity
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Calculate button
    if st.button("💰 Calculate Material Cost", type="primary"):
        cost_breakdown = {
            "total_cost": total_cost,
            "cost_per_unit": cost_per_unit,
            "material_cost": material_cost,
            "labor_cost": 0,  # No labor cost for raw material
            "machine_cost": 0,  # No machine cost for raw material
            "setup_cost": 0,  # No setup cost for raw material
            "additional_costs": 0,  # No additional costs for raw material
            "quantity": quantity,
            "weight_kg": weight_kg,
            "volume_cm3": volume_cm3,
            "material_density": material_density,
            "estimated_time": 0,  # No processing time for raw material
            "notes": f"Raw material cost calculation for {material_type} with {length}x{width}x{height}mm dimensions"
        }
        
        display_cost_result(cost_breakdown, "Material Cost Calculator")

def display_cost_result(cost, process_name):
    """Display the calculated cost result"""
    st.markdown('<div class="cost-display">', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            label="💰 Total Cost",
            value=f"₹{cost['total_cost']:.2f}",
            delta=f"₹{cost['cost_per_unit']:.2f} per unit"
        )
    
    with col2:
        st.metric(
            label="⏱️ Estimated Time",
            value=f"{cost['estimated_time']:.1f} hours"
        )
    
    with col3:
        st.metric(
            label="📦 Quantity",
            value=f"{cost['quantity']} units"
        )
    
    # Cost breakdown - show different breakdowns based on process
    st.subheader("📊 Cost Breakdown")
    
    if process_name == "Material Cost Calculator":
        # For material cost calculator, only show material cost
        breakdown_data = {
            "Component": ["Material Cost"],
            "Amount (₹)": [cost['material_cost']]
        }
    else:
        # For other processes, show full breakdown
        breakdown_data = {
            "Component": ["Material Cost", "Labor Cost", "Machine Cost", "Setup Cost", "Additional Costs"],
            "Amount (₹)": [
                cost['material_cost'],
                cost['labor_cost'], 
                cost['machine_cost'],
                cost['setup_cost'],
                cost['additional_costs']
            ]
        }
    
    breakdown_df = pd.DataFrame(breakdown_data)
    st.dataframe(breakdown_df, use_container_width=True)
    
    # Additional information
    if 'notes' in cost:
        st.subheader("📝 Notes")
        st.info(cost['notes'])
    
    st.markdown('</div>', unsafe_allow_html=True)

# Placeholder cost calculation functions
def calculate_laser_cutting_cost_mukund(material_grade, size_x, size_y, thickness, net_weight_kg, cutting_length_mm, start_pt, quantity,
                                       laser_type, cutting_speed, include_setup, include_finishing, include_bending):
    """Calculate laser cutting cost based on Mukund CSV data structure in Rupees"""
    
    # Material cost rates in Rupees per kg (based on CSV analysis)
    material_cost_rates = {
        "MS": 80,  # Mild Steel - Rs 80 per kg
        "SS": 320,  # Stainless Steel - Rs 320 per kg
        "Aluminum": 250,  # Rs 250 per kg
        "Copper": 850,  # Rs 850 per kg
        "Brass": 420,  # Rs 420 per kg
        "Plastic": 50,  # Rs 50 per kg
        "Wood": 200,  # Rs 200 per kg
        "Other": 100  # Rs 100 per kg
    }
    
    # Calculate material cost based on net weight in Rupees
    material_cost_per_kg = material_cost_rates.get(material_grade, 100)
    material_cost = net_weight_kg * material_cost_per_kg * quantity
    
    # Calculate cutting time based on cutting length and speed
    cutting_time_minutes = cutting_length_mm / cutting_speed if cutting_speed > 0 else 0
    
    # Piercing time (based on start points) - Rs 10 per piercing point
    piercing_time_minutes = start_pt * 0.1  # 0.1 minutes per piercing point
    piercing_cost = start_pt * 10  # Rs 10 per piercing point
    
    # Handling time
    handling_time_minutes = 0.1  # Base handling time
    
    # Total time calculation
    total_time_minutes = cutting_time_minutes + piercing_time_minutes + handling_time_minutes
    efficiency_factor = 0.85  # 85% efficiency as per CSV
    actual_time_minutes = total_time_minutes / efficiency_factor
    
    # Labor cost calculation in Rupees (based on CSV analysis)
    labor_rate_per_minute = 50  # Rs 50 per minute
    labor_cost = actual_time_minutes * labor_rate_per_minute * quantity
    
    # Machine cost calculation in Rupees
    machine_rate_per_minute = 30  # Rs 30 per minute
    machine_cost = actual_time_minutes * machine_rate_per_minute * quantity
    
    # Setup cost in Rupees
    setup_cost = 500 if include_setup else 0  # Rs 500 setup cost
    
    # Additional costs in Rupees
    additional_costs = piercing_cost
    if include_finishing:
        additional_costs += net_weight_kg * 200  # Finishing cost Rs 200 per kg
    if include_bending:
        additional_costs += 2000  # Bending cost Rs 2000 per piece
    
    # Total cost calculation in Rupees
    total_cost = material_cost + labor_cost + machine_cost + setup_cost + additional_costs
    cost_per_unit = total_cost / quantity
    
    # Convert to hours for display
    estimated_time_hours = actual_time_minutes / 60
    
    return {
        "total_cost": total_cost,
        "cost_per_unit": cost_per_unit,
        "material_cost": material_cost,
        "labor_cost": labor_cost,
        "machine_cost": machine_cost,
        "setup_cost": setup_cost,
        "additional_costs": additional_costs,
        "quantity": quantity,
        "estimated_time": estimated_time_hours,
        "notes": f"Laser cutting cost for {material_grade} with {size_x}x{size_y}x{thickness}mm, {net_weight_kg}kg weight, {cutting_length_mm}mm cutting length"
    }

def calculate_laser_cutting_cost(material_type, thickness, length, width, quantity, 
                               laser_type, cutting_type, material_grade, 
                               include_setup, include_finishing):
    """Calculate laser cutting cost - placeholder implementation"""
    # Base material costs per mm²
    material_costs = {
        "Steel": 0.001, "Aluminum": 0.002, "Stainless Steel": 0.003,
        "Copper": 0.004, "Brass": 0.003, "Plastic": 0.0005, "Wood": 0.0003
    }
    
    # Calculate area and volume
    area = length * width
    volume = area * thickness
    
    # Base calculations
    material_cost = material_costs.get(material_type, 0.001) * volume * quantity
    labor_cost = area * 0.05 * quantity  # $0.05 per mm²
    machine_cost = area * 0.03 * quantity  # $0.03 per mm²
    setup_cost = 50 if include_setup else 0
    additional_costs = 20 if include_finishing else 0
    
    total_cost = material_cost + labor_cost + machine_cost + setup_cost + additional_costs
    cost_per_unit = total_cost / quantity
    estimated_time = (area * quantity) / 1000  # Rough estimate in hours
    
    return {
        "total_cost": total_cost,
        "cost_per_unit": cost_per_unit,
        "material_cost": material_cost,
        "labor_cost": labor_cost,
        "machine_cost": machine_cost,
        "setup_cost": setup_cost,
        "additional_costs": additional_costs,
        "quantity": quantity,
        "estimated_time": estimated_time,
        "notes": f"Laser cutting cost for {material_type} with {thickness}mm thickness"
    }

def calculate_water_jet_cost(material_type, thickness, length, width, quantity,
                           water_jet_type, cutting_type, material_grade,
                           include_setup, include_finishing):
    """Calculate water jet cutting cost - placeholder implementation"""
    area = length * width
    material_cost = area * thickness * 0.002 * quantity
    labor_cost = area * 0.08 * quantity
    machine_cost = area * 0.06 * quantity
    setup_cost = 75 if include_setup else 0
    additional_costs = 25 if include_finishing else 0
    
    total_cost = material_cost + labor_cost + machine_cost + setup_cost + additional_costs
    cost_per_unit = total_cost / quantity
    estimated_time = (area * quantity) / 800
    
    return {
        "total_cost": total_cost,
        "cost_per_unit": cost_per_unit,
        "material_cost": material_cost,
        "labor_cost": labor_cost,
        "machine_cost": machine_cost,
        "setup_cost": setup_cost,
        "additional_costs": additional_costs,
        "quantity": quantity,
        "estimated_time": estimated_time,
        "notes": f"Water jet cutting cost for {material_type}"
    }

def calculate_cnc_milling_cost(material_type, length, width, height, quantity,
                             cnc_type, operation_type, material_grade,
                             include_setup, include_finishing):
    """Calculate CNC milling cost - basic implementation"""
    volume = length * width * height
    material_cost = volume * 0.003 * quantity
    labor_cost = volume * 0.1 * quantity
    machine_cost = volume * 0.08 * quantity
    setup_cost = 100 if include_setup else 0
    additional_costs = 30 if include_finishing else 0
    
    total_cost = material_cost + labor_cost + machine_cost + setup_cost + additional_costs
    cost_per_unit = total_cost / quantity
    estimated_time = (volume * quantity) / 500
    
    return {
        "total_cost": total_cost,
        "cost_per_unit": cost_per_unit,
        "material_cost": material_cost,
        "labor_cost": labor_cost,
        "machine_cost": machine_cost,
        "setup_cost": setup_cost,
        "additional_costs": additional_costs,
        "quantity": quantity,
        "estimated_time": estimated_time,
        "notes": f"CNC milling cost for {material_type}"
    }

def calculate_cnc_milling_cost_enhanced(material_type, volume_cm3, surface_area_mm2, quantity,
                                       cnc_type, operation_type, tolerance_level, advanced_analysis,
                                       include_setup, include_finishing, include_inspection):
    """Enhanced CNC milling cost calculation using STP analysis and ML prediction"""
    
    # Get material properties
    material_density = get_cnc_material_density(material_type)
    material_hardness = get_material_hardness(material_type)
    
    # Calculate weight in kg
    volume_m3 = volume_cm3 / 1000000  # Convert cm³ to m³
    weight_kg = volume_m3 * material_density
    
    # Material cost calculation in Rupees
    material_cost_per_kg = {
        'Steel': 80,              # Rs 80 per kg
        'Aluminum': 250,          # Rs 250 per kg
        'Stainless Steel': 320,   # Rs 320 per kg
        'Copper': 850,            # Rs 850 per kg
        'Brass': 420,             # Rs 420 per kg
        'Plastic': 50,            # Rs 50 per kg
        'Wood': 200,              # Rs 200 per kg
        'Composite': 300,         # Rs 300 per kg
        'Titanium': 1500,         # Rs 1500 per kg
        'Other': 100              # Rs 100 per kg
    }
    
    material_cost = weight_kg * material_cost_per_kg.get(material_type, 100) * quantity
    
    # Get complexity information
    complexity_score = 1.0  # Default
    complexity_level = 'moderate'
    
    if advanced_analysis and 'complexity' in advanced_analysis:
        complexity_score = advanced_analysis['complexity']['score']
        complexity_level = advanced_analysis['complexity']['level']
    
    # Calculate machining time
    estimated_time = estimate_cnc_machining_time(
        volume_cm3, surface_area_mm2, complexity_score, material_hardness, tolerance_level
    )
    
    # Labor cost calculation in Rupees
    labor_rate_per_hour = 150  # Rs 150 per hour
    labor_cost = estimated_time * labor_rate_per_hour * quantity
    
    # Machine cost calculation in Rupees
    machine_rate_per_hour = 200  # Rs 200 per hour
    machine_cost = estimated_time * machine_rate_per_hour * quantity
    
    # Setup cost in Rupees
    setup_cost = 0
    if include_setup:
        setup_cost = 1000  # Rs 1000 base setup cost
        # Additional setup cost based on complexity
        complexity_factors = {'simple': 1.0, 'moderate': 1.5, 'complex': 2.5, 'very_complex': 4.0}
        setup_cost *= complexity_factors.get(complexity_level, 1.5)
    
    # Additional costs
    additional_costs = 0
    
    if include_finishing:
        # Finishing cost based on surface area
        finishing_cost_per_mm2 = 0.001  # Rs 0.001 per mm²
        additional_costs += surface_area_mm2 * finishing_cost_per_mm2 * quantity
    
    if include_inspection:
        # Inspection cost based on tolerance and complexity
        inspection_base_cost = 500  # Rs 500 base inspection cost
        tolerance_factor = 1 / tolerance_level  # Tighter tolerance = higher cost
        complexity_factor = complexity_score
        additional_costs += inspection_base_cost * tolerance_factor * complexity_factor * quantity
    
    # CNC type multiplier
    cnc_multipliers = {
        '3-Axis': 1.0,
        '4-Axis': 1.3,
        '5-Axis': 1.8
    }
    cnc_multiplier = cnc_multipliers.get(cnc_type, 1.0)
    
    # Operation type multiplier
    operation_multipliers = {
        'Face Milling': 1.0,
        'End Milling': 1.2,
        'Drilling': 0.8,
        'Tapping': 1.1,
        'Complex 3D': 2.0,
        'Multi-Surface': 1.8
    }
    operation_multiplier = operation_multipliers.get(operation_type, 1.0)
    
    # Apply multipliers to labor and machine costs
    labor_cost *= cnc_multiplier * operation_multiplier
    machine_cost *= cnc_multiplier * operation_multiplier
    
    # Calculate total cost
    total_cost = material_cost + labor_cost + machine_cost + setup_cost + additional_costs
    cost_per_unit = total_cost / quantity
    
    # Try ML-based cost prediction if available
    ml_predicted_cost = None
    try:
        ml_predicted_cost = predict_cnc_cost_ml(
            volume_cm3, surface_area_mm2, complexity_score, material_hardness, tolerance_level
        )
    except:
        pass
    
    # If ML prediction is available and significantly different, show both
    if ml_predicted_cost and abs(ml_predicted_cost - cost_per_unit) > cost_per_unit * 0.2:
        st.info(f"🤖 **ML Prediction:** ₹{ml_predicted_cost:.2f} per unit (vs calculated ₹{cost_per_unit:.2f})")
    
    return {
        "total_cost": total_cost,
        "cost_per_unit": cost_per_unit,
        "material_cost": material_cost,
        "labor_cost": labor_cost,
        "machine_cost": machine_cost,
        "setup_cost": setup_cost,
        "additional_costs": additional_costs,
        "quantity": quantity,
        "estimated_time": estimated_time,
        "weight_kg": weight_kg,
        "complexity_score": complexity_score,
        "complexity_level": complexity_level,
        "ml_predicted_cost": ml_predicted_cost,
        "notes": f"Enhanced CNC milling cost for {material_type} with {complexity_level} complexity, {tolerance_level}mm tolerance"
    }

def calculate_cnc_turning_cost(material_type, diameter, length, quantity,
                             lathe_type, operation_type, material_grade,
                             include_setup, include_finishing):
    """Calculate CNC turning cost - placeholder implementation"""
    volume = 3.14159 * (diameter/2)**2 * length
    material_cost = volume * 0.002 * quantity
    labor_cost = volume * 0.06 * quantity
    machine_cost = volume * 0.05 * quantity
    setup_cost = 80 if include_setup else 0
    additional_costs = 20 if include_finishing else 0
    
    total_cost = material_cost + labor_cost + machine_cost + setup_cost + additional_costs
    cost_per_unit = total_cost / quantity
    estimated_time = (volume * quantity) / 600
    
    return {
        "total_cost": total_cost,
        "cost_per_unit": cost_per_unit,
        "material_cost": material_cost,
        "labor_cost": labor_cost,
        "machine_cost": machine_cost,
        "setup_cost": setup_cost,
        "additional_costs": additional_costs,
        "quantity": quantity,
        "estimated_time": estimated_time,
        "notes": f"CNC turning cost for {material_type}"
    }

def calculate_3d_printing_cost_enhanced(material_type, volume_cm3, quantity,
                                       printer_type, layer_height, infill_percentage, print_speed,
                                       include_support, include_post_processing):
    """Calculate 3D printing cost based on volume and infill percentage"""
    
    # Material costs per cm³ in Rupees
    material_costs_per_cm3 = {
        'PLA': 2.5,        # Rs 2.5 per cm³
        'ABS': 3.0,        # Rs 3.0 per cm³
        'PETG': 3.5,       # Rs 3.5 per cm³
        'TPU': 8.0,        # Rs 8.0 per cm³
        'Resin': 15.0,     # Rs 15.0 per cm³
        'Metal Powder': 50.0,  # Rs 50.0 per cm³
        'Carbon Fiber': 25.0,  # Rs 25.0 per cm³
        'Other': 5.0       # Rs 5.0 per cm³
    }
    
    # Get material cost per cm³
    material_cost_per_cm3 = material_costs_per_cm3.get(material_type, 5.0)
    
    # Calculate effective volume based on infill percentage
    effective_volume = volume_cm3 * (infill_percentage / 100)
    
    # Material cost calculation
    material_cost = effective_volume * material_cost_per_cm3 * quantity
    
    # Extract layer height value
    layer_height_mm = float(layer_height.split('mm')[0])
    
    # Calculate print time
    estimated_time = estimate_print_time(volume_cm3, layer_height_mm, print_speed, infill_percentage)
    
    # Labor cost (Rs 100 per hour)
    labor_rate_per_hour = 100
    labor_cost = estimated_time * labor_rate_per_hour * quantity
    
    # Machine cost (Rs 50 per hour)
    machine_rate_per_hour = 50
    machine_cost = estimated_time * machine_rate_per_hour * quantity
    
    # Setup cost
    setup_cost = 200 if include_support else 0  # Rs 200 for support material
    
    # Additional costs
    additional_costs = 0
    if include_post_processing:
        additional_costs += 300  # Rs 300 for post-processing
    
    # Support material cost (if needed)
    if include_support:
        support_cost = volume_cm3 * 1.0 * quantity  # Rs 1 per cm³ for support
        additional_costs += support_cost
    
    # Total cost calculation
    total_cost = material_cost + labor_cost + machine_cost + setup_cost + additional_costs
    cost_per_unit = total_cost / quantity
    
    return {
        "total_cost": total_cost,
        "cost_per_unit": cost_per_unit,
        "material_cost": material_cost,
        "labor_cost": labor_cost,
        "machine_cost": machine_cost,
        "setup_cost": setup_cost,
        "additional_costs": additional_costs,
        "quantity": quantity,
        "estimated_time": estimated_time,
        "volume_cm3": volume_cm3,
        "effective_volume_cm3": effective_volume,
        "infill_percentage": infill_percentage,
        "notes": f"3D printing cost for {material_type} with {infill_percentage}% infill"
    }

def calculate_3d_printing_cost(material_type, length, width, height, quantity,
                             printer_type, layer_height, infill_density,
                             include_support, include_post_processing):
    """Calculate 3D printing cost - placeholder implementation"""
    volume = length * width * height
    material_cost = volume * 0.001 * quantity
    labor_cost = volume * 0.02 * quantity
    machine_cost = volume * 0.015 * quantity
    setup_cost = 20 if include_support else 0
    additional_costs = 15 if include_post_processing else 0
    
    total_cost = material_cost + labor_cost + machine_cost + setup_cost + additional_costs
    cost_per_unit = total_cost / quantity
    estimated_time = (volume * quantity) / 200
    
    return {
        "total_cost": total_cost,
        "cost_per_unit": cost_per_unit,
        "material_cost": material_cost,
        "labor_cost": labor_cost,
        "machine_cost": machine_cost,
        "setup_cost": setup_cost,
        "additional_costs": additional_costs,
        "quantity": quantity,
        "estimated_time": estimated_time,
        "notes": f"3D printing cost for {material_type}"
    }

def calculate_sheet_metal_cost(material_type, thickness, length, width, quantity,
                             fabrication_type, complexity, material_grade,
                             include_setup, include_finishing):
    """Calculate sheet metal fabrication cost - placeholder implementation"""
    area = length * width
    material_cost = area * thickness * 0.001 * quantity
    labor_cost = area * 0.04 * quantity
    machine_cost = area * 0.03 * quantity
    setup_cost = 60 if include_setup else 0
    additional_costs = 25 if include_finishing else 0
    
    total_cost = material_cost + labor_cost + machine_cost + setup_cost + additional_costs
    cost_per_unit = total_cost / quantity
    estimated_time = (area * quantity) / 1200
    
    return {
        "total_cost": total_cost,
        "cost_per_unit": cost_per_unit,
        "material_cost": material_cost,
        "labor_cost": labor_cost,
        "machine_cost": machine_cost,
        "setup_cost": setup_cost,
        "additional_costs": additional_costs,
        "quantity": quantity,
        "estimated_time": estimated_time,
        "notes": f"Sheet metal fabrication cost for {material_type}"
    }

def calculate_welding_cost(material_type, weld_length, thickness, quantity,
                         welding_type, joint_type, position,
                         include_prep, include_inspection):
    """Calculate welding cost - placeholder implementation"""
    material_cost = weld_length * thickness * 0.001 * quantity
    labor_cost = weld_length * 0.1 * quantity
    machine_cost = weld_length * 0.05 * quantity
    setup_cost = 40 if include_prep else 0
    additional_costs = 30 if include_inspection else 0
    
    total_cost = material_cost + labor_cost + machine_cost + setup_cost + additional_costs
    cost_per_unit = total_cost / quantity
    estimated_time = (weld_length * quantity) / 100
    
    return {
        "total_cost": total_cost,
        "cost_per_unit": cost_per_unit,
        "material_cost": material_cost,
        "labor_cost": labor_cost,
        "machine_cost": machine_cost,
        "setup_cost": setup_cost,
        "additional_costs": additional_costs,
        "quantity": quantity,
        "estimated_time": estimated_time,
        "notes": f"Welding cost for {material_type}"
    }

def calculate_powder_coating_cost(material_type, surface_area, quantity,
                                coating_type, color_type, thickness,
                                include_prep, include_curing):
    """Calculate powder coating cost - placeholder implementation"""
    material_cost = surface_area * 0.01 * quantity
    labor_cost = surface_area * 0.02 * quantity
    machine_cost = surface_area * 0.015 * quantity
    setup_cost = 30 if include_prep else 0
    additional_costs = 20 if include_curing else 0
    
    total_cost = material_cost + labor_cost + machine_cost + setup_cost + additional_costs
    cost_per_unit = total_cost / quantity
    estimated_time = (surface_area * quantity) / 5000
    
    return {
        "total_cost": total_cost,
        "cost_per_unit": cost_per_unit,
        "material_cost": material_cost,
        "labor_cost": labor_cost,
        "machine_cost": machine_cost,
        "setup_cost": setup_cost,
        "additional_costs": additional_costs,
        "quantity": quantity,
        "estimated_time": estimated_time,
        "notes": f"Powder coating cost for {material_type}"
    }

def calculate_anodizing_cost(material_type, surface_area, quantity,
                           anodizing_type, thickness, color,
                           include_prep, include_sealing):
    """Calculate anodizing cost - placeholder implementation"""
    material_cost = surface_area * 0.008 * quantity
    labor_cost = surface_area * 0.015 * quantity
    machine_cost = surface_area * 0.012 * quantity
    setup_cost = 25 if include_prep else 0
    additional_costs = 15 if include_sealing else 0
    
    total_cost = material_cost + labor_cost + machine_cost + setup_cost + additional_costs
    cost_per_unit = total_cost / quantity
    estimated_time = (surface_area * quantity) / 4000
    
    return {
        "total_cost": total_cost,
        "cost_per_unit": cost_per_unit,
        "material_cost": material_cost,
        "labor_cost": labor_cost,
        "machine_cost": machine_cost,
        "setup_cost": setup_cost,
        "additional_costs": additional_costs,
        "quantity": quantity,
        "estimated_time": estimated_time,
        "notes": f"Anodizing cost for {material_type}"
    }

if __name__ == "__main__":
    main() 