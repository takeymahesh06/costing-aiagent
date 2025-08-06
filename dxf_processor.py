"""
DXF File Processing Module for Manufacturing Cost Calculator
Extracts dimensions and parameters from DXF files
"""

import ezdxf
import math
import numpy as np
import streamlit as st
from ezdxf import recover
from ezdxf import bbox
import tempfile
import os

def process_dxf_file(uploaded_file, thickness=None, material_grade=None):
    """
    Process uploaded DXF file and extract parameters
    Returns: dict with extracted parameters
    """
    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix='.dxf') as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            tmp_file_path = tmp_file.name
        
        # Extract parameters
        dimensions = extract_dimensions(tmp_file_path)
        perimeter_info = extract_perimeter(tmp_file_path)
        
        # Calculate weight if thickness and material are provided
        weight_info = None
        if thickness and material_grade:
            weight_info = calculate_net_weight_from_dxf(tmp_file_path, thickness, material_grade)
        
        # Clean up temporary file
        os.unlink(tmp_file_path)
        
        return {
            'success': True,
            'dimensions': dimensions,
            'perimeter': perimeter_info,
            'weight': weight_info,
            'filename': uploaded_file.name
        }
        
    except Exception as e:
        st.error(f"Error processing DXF file: {str(e)}")
        return {
            'success': False,
            'error': str(e)
        }

def extract_dimensions(filepath):
    """
    Extract bounding box dimensions from DXF file
    Returns: dict with width, height, area
    """
    try:
        dwg = ezdxf.readfile(filepath)
        msp = dwg.modelspace()
        box = bbox.extents(msp)
        
        if box.has_data:
            p1 = box.extmin
            p2 = box.extmax
            width = abs(p2[0] - p1[0])
            height = abs(p2[1] - p1[1])
            area = width * height
            
            return {
                'width': round(width, 2),
                'height': round(height, 2),
                'area': round(area, 2),
                'min_x': round(p1[0], 2),
                'min_y': round(p1[1], 2),
                'max_x': round(p2[0], 2),
                'max_y': round(p2[1], 2)
            }
        else:
            return None
            
    except Exception as e:
        st.error(f"Error extracting dimensions: {str(e)}")
        return None

def extract_perimeter(filepath):
    """
    Extract perimeter and count entities from DXF file
    Returns: dict with perimeter length and entity counts
    """
    try:
        dwg = ezdxf.readfile(filepath)
        msp = dwg.modelspace()
        
        total_perimeter = 0
        entity_counts = {
            'lines': 0,
            'circles': 0,
            'arcs': 0,
            'splines': 0,
            'total': 0
        }
        
        for entity in msp:
            entity_counts['total'] += 1
            
            if entity.dxftype() == 'LINE':
                entity_counts['lines'] += 1
                start = entity.dxf.start
                end = entity.dxf.end
                length = math.sqrt((end[0] - start[0])**2 + (end[1] - start[1])**2)
                total_perimeter += length
                
            elif entity.dxftype() == 'CIRCLE':
                entity_counts['circles'] += 1
                circumference = 2 * math.pi * entity.dxf.radius
                total_perimeter += circumference
                
            elif entity.dxftype() == 'ARC':
                entity_counts['arcs'] += 1
                radius = entity.dxf.radius
                start_angle = math.radians(entity.dxf.start_angle)
                end_angle = math.radians(entity.dxf.end_angle)
                
                # Calculate arc length
                angle_diff = abs(end_angle - start_angle)
                if angle_diff > 2 * math.pi:
                    angle_diff = 2 * math.pi - angle_diff
                arc_length = radius * angle_diff
                total_perimeter += arc_length
                
            elif entity.dxftype() == 'SPLINE':
                entity_counts['splines'] += 1
                # Approximate spline length using control points
                points = entity.control_points
                if len(points) > 1:
                    for i in range(len(points) - 1):
                        p1 = points[i]
                        p2 = points[i + 1]
                        length = math.sqrt((p2[0] - p1[0])**2 + (p2[1] - p1[1])**2)
                        total_perimeter += length
        
        return {
            'perimeter': round(total_perimeter, 2),
            'entity_counts': entity_counts
        }
        
    except Exception as e:
        st.error(f"Error extracting perimeter: {str(e)}")
        return None

def calculate_weight_from_dxf(dimensions, thickness, material_density):
    """
    Calculate weight from DXF dimensions
    Args:
        dimensions: dict with width, height, area
        thickness: thickness in mm
        material_density: density in kg/m³
    Returns: weight in kg
    """
    if not dimensions:
        return 0
    
    # Convert mm² to m²
    area_m2 = dimensions['area'] / 1000000
    
    # Convert thickness from mm to m
    thickness_m = thickness / 1000
    
    # Calculate volume in m³
    volume_m3 = area_m2 * thickness_m
    
    # Calculate weight in kg
    weight_kg = volume_m3 * material_density
    
    return round(weight_kg, 4)

def calculate_net_weight_from_dxf(filepath, thickness, material_grade):
    """
    Calculate net weight directly from DXF file with more accurate methods
    Args:
        filepath: path to DXF file
        thickness: thickness in mm
        material_grade: material type (MS, SS, etc.)
    Returns: dict with weight calculations
    """
    try:
        dwg = ezdxf.readfile(filepath)
        msp = dwg.modelspace()
        
        # Get material density
        material_density = get_material_density(material_grade)
        
        # Method 1: Bounding box area (simple but less accurate)
        box = bbox.extents(msp)
        if box.has_data:
            p1 = box.extmin
            p2 = box.extmax
            width = abs(p2[0] - p1[0])
            height = abs(p2[1] - p1[1])
            bounding_area = width * height
            bounding_weight = (bounding_area / 1000000) * (thickness / 1000) * material_density
        else:
            bounding_weight = 0
            bounding_area = 0
        
        # Method 2: Calculate actual area from entities (more accurate)
        actual_area = 0
        entity_areas = []
        
        for entity in msp:
            if entity.dxftype() == 'CIRCLE':
                # Circle area
                radius = entity.dxf.radius
                circle_area = math.pi * radius * radius
                actual_area += circle_area
                entity_areas.append(('CIRCLE', circle_area))
                
            elif entity.dxftype() == 'ARC':
                # Arc area (partial circle)
                radius = entity.dxf.radius
                start_angle = math.radians(entity.dxf.start_angle)
                end_angle = math.radians(entity.dxf.end_angle)
                
                # Calculate arc angle
                angle_diff = abs(end_angle - start_angle)
                if angle_diff > 2 * math.pi:
                    angle_diff = 2 * math.pi - angle_diff
                
                # Arc area = (angle/360) * π * r²
                arc_area = (angle_diff / (2 * math.pi)) * math.pi * radius * radius
                actual_area += arc_area
                entity_areas.append(('ARC', arc_area))
                
            elif entity.dxftype() == 'POLYLINE' or entity.dxftype() == 'LWPOLYLINE':
                # Polyline area (approximate)
                try:
                    points = list(entity.get_points())
                    if len(points) > 2:
                        # Calculate area using shoelace formula
                        area = 0
                        for i in range(len(points)):
                            j = (i + 1) % len(points)
                            area += points[i][0] * points[j][1]
                            area -= points[j][0] * points[i][1]
                        area = abs(area) / 2
                        actual_area += area
                        entity_areas.append(('POLYLINE', area))
                except:
                    pass
        
        # Calculate weights
        actual_weight = (actual_area / 1000000) * (thickness / 1000) * material_density
        
        # Use actual weight if available, otherwise use bounding box weight
        net_weight = actual_weight if actual_weight > 0 else bounding_weight
        
        return {
            'net_weight_kg': round(net_weight, 4),
            'actual_weight_kg': round(actual_weight, 4),
            'bounding_weight_kg': round(bounding_weight, 4),
            'actual_area_mm2': round(actual_area, 2),
            'bounding_area_mm2': round(bounding_area, 2),
            'material_density_kg_m3': material_density,
            'thickness_mm': thickness,
            'volume_m3': round((actual_area / 1000000) * (thickness / 1000), 6),
            'entity_areas': entity_areas
        }
        
    except Exception as e:
        print(f"Error calculating weight from DXF: {str(e)}")
        return None

def get_material_density(material_grade):
    """
    Get material density in kg/m³
    """
    densities = {
        'MS': 7850,      # Mild Steel
        'SS': 8000,      # Stainless Steel
        'Aluminum': 2700,
        'Copper': 8960,
        'Brass': 8500,
        'Plastic': 1200,
        'Wood': 700,
        'Other': 5000
    }
    
    return densities.get(material_grade, 5000)

def estimate_piercing_points(entity_counts):
    """
    Estimate number of piercing points based on entity counts
    """
    piercing_points = 0
    
    # Each line segment typically needs 1 piercing point
    piercing_points += entity_counts.get('lines', 0)
    
    # Circles need 1 piercing point
    piercing_points += entity_counts.get('circles', 0)
    
    # Arcs need 1 piercing point
    piercing_points += entity_counts.get('arcs', 0)
    
    # Splines need multiple piercing points (estimate)
    piercing_points += entity_counts.get('splines', 0) * 2
    
    return max(1, piercing_points)  # Minimum 1 piercing point

def display_dxf_info(dxf_data):
    """
    Display DXF file information in Streamlit
    """
    if not dxf_data['success']:
        st.error("Failed to process DXF file")
        return
    
    st.success(f"✅ Successfully processed: {dxf_data['filename']}")
    
    # Display dimensions
    if dxf_data['dimensions']:
        dims = dxf_data['dimensions']
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Width (mm)", f"{dims['width']:.2f}")
        with col2:
            st.metric("Height (mm)", f"{dims['height']:.2f}")
        with col3:
            st.metric("Area (mm²)", f"{dims['area']:.2f}")
    
    # Display perimeter info
    if dxf_data['perimeter']:
        peri = dxf_data['perimeter']
        st.metric("Total Perimeter (mm)", f"{peri['perimeter']:.2f}")
        
        # Display entity counts
        counts = peri['entity_counts']
        st.write("**Entity Counts:**")
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            st.metric("Lines", counts['lines'])
        with col2:
            st.metric("Circles", counts['circles'])
        with col3:
            st.metric("Arcs", counts['arcs'])
        with col4:
            st.metric("Splines", counts['splines'])
        with col5:
            st.metric("Total", counts['total'])
    
    # Display weight information
    if dxf_data['weight']:
        weight = dxf_data['weight']
        st.write("**📊 Weight Calculations:**")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Net Weight (kg)", f"{weight['net_weight_kg']:.4f}")
        with col2:
            st.metric("Actual Weight (kg)", f"{weight['actual_weight_kg']:.4f}")
        with col3:
            st.metric("Bounding Weight (kg)", f"{weight['bounding_weight_kg']:.4f}")
        
        # Show detailed weight info
        with st.expander("🔍 Detailed Weight Information"):
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**Material Density:** {weight['material_density_kg_m3']} kg/m³")
                st.write(f"**Thickness:** {weight['thickness_mm']} mm")
                st.write(f"**Volume:** {weight['volume_m3']:.6f} m³")
            with col2:
                st.write(f"**Actual Area:** {weight['actual_area_mm2']:.2f} mm²")
                st.write(f"**Bounding Area:** {weight['bounding_area_mm2']:.2f} mm²")
            
            if weight['entity_areas']:
                st.write("**Entity Areas:**")
                for entity_type, area in weight['entity_areas']:
                    st.write(f"- {entity_type}: {area:.2f} mm²") 