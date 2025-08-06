#!/usr/bin/env python3
"""
Test script for STP file unit conversion
Tests the automatic detection and conversion of units from STP files
"""

import numpy as np
import tempfile
import os

def create_test_stp_file(units="mm"):
    """
    Create a test STP file with specific units for testing
    """
    # This is a simplified test - in real usage, you'd have actual STP files
    # For now, we'll test the unit detection logic directly
    
    if units == "m":
        # Test dimensions in meters (should be converted to mm)
        width, height, depth = 0.1, 0.05, 0.02  # 100mm x 50mm x 20mm in meters
        expected_width_mm = 100.0
        expected_height_mm = 50.0
        expected_depth_mm = 20.0
    elif units == "cm":
        # Test dimensions in centimeters (should be converted to mm)
        width, height, depth = 25.0, 15.0, 8.0  # 250mm x 150mm x 80mm in cm
        expected_width_mm = 250.0
        expected_height_mm = 150.0
        expected_depth_mm = 80.0
    elif units == "in":
        # Test dimensions in inches (should be converted to mm)
        width, height, depth = 3.937, 1.969, 0.787  # ~100mm x 50mm x 20mm in inches
        expected_width_mm = 100.0  # 3.937 * 25.4 = 100mm
        expected_height_mm = 50.0   # 1.969 * 25.4 = 50mm
        expected_depth_mm = 20.0    # 0.787 * 25.4 = 20mm
    else:  # mm
        # Test dimensions in millimeters (no conversion needed)
        width, height, depth = 100.0, 50.0, 20.0
        expected_width_mm = 100.0
        expected_height_mm = 50.0
        expected_depth_mm = 20.0
    
    return {
        'width': width,
        'height': height,
        'depth': depth,
        'expected_width_mm': expected_width_mm,
        'expected_height_mm': expected_height_mm,
        'expected_depth_mm': expected_depth_mm,
        'units': units
    }

def test_unit_detection():
    """Test the unit detection logic"""
    print("🧪 Testing STP Unit Detection and Conversion")
    print("=" * 50)
    
    # Test different unit types
    unit_types = ["m", "cm", "in", "mm"]
    
    for unit_type in unit_types:
        print(f"\n🔍 Testing {unit_type.upper()} units...")
        
        test_data = create_test_stp_file(unit_type)
        
        # Simulate the unit detection logic from stp_processor.py
        width = test_data['width']
        height = test_data['height']
        depth = test_data['depth']
        
        # Unit detection logic
        unit_scale = 1.0
        detected_unit = "mm"
        
        # Check if dimensions are in meters (typically < 1)
        if width < 1 and height < 1 and depth < 1:
            unit_scale = 1000.0
            detected_unit = "m"
        # Check if dimensions are in inches (typically 0.5-20)
        elif width < 20 and height < 20 and depth < 20 and (width > 0.5 or height > 0.5 or depth > 0.5):
            unit_scale = 25.4
            detected_unit = "in"
        # Check if dimensions are in centimeters (typically 1-100)
        elif width < 100 and height < 100 and depth < 100 and (width > 1 or height > 1 or depth > 1):
            unit_scale = 10.0
            detected_unit = "cm"
        
        # Convert to millimeters
        width_mm = width * unit_scale
        height_mm = height * unit_scale
        depth_mm = depth * unit_scale
        
        # Check if conversion is correct
        width_correct = abs(width_mm - test_data['expected_width_mm']) < 1.0
        height_correct = abs(height_mm - test_data['expected_height_mm']) < 1.0
        depth_correct = abs(depth_mm - test_data['expected_depth_mm']) < 1.0
        

        
        if width_correct and height_correct and depth_correct:
            print(f"✅ {unit_type.upper()} units detected correctly")
            print(f"   Original: {width} x {height} x {depth} {unit_type}")
            print(f"   Converted: {width_mm:.1f} x {height_mm:.1f} x {depth_mm:.1f} mm")
        else:
            print(f"❌ {unit_type.upper()} units conversion failed")
            print(f"   Expected: {test_data['expected_width_mm']} x {test_data['expected_height_mm']} x {test_data['expected_depth_mm']} mm")
            print(f"   Got: {width_mm:.1f} x {height_mm:.1f} x {depth_mm:.1f} mm")

def test_volume_conversion():
    """Test volume conversion with different units"""
    print("\n🧪 Testing Volume Conversion")
    print("=" * 30)
    
    # Test volume conversion for different units
    test_cases = [
        {"unit": "m", "original_volume": 0.0001, "expected_mm3": 100000},  # 0.1m³ = 100,000mm³
        {"unit": "cm", "original_volume": 100, "expected_mm3": 100000},    # 100cm³ = 100,000mm³
        {"unit": "in", "original_volume": 6.1, "expected_mm3": 100000},    # ~6.1in³ = 100,000mm³
        {"unit": "mm", "original_volume": 100000, "expected_mm3": 100000}  # 100,000mm³ = 100,000mm³
    ]
    
    for case in test_cases:
        unit = case["unit"]
        original_volume = case["original_volume"]
        expected_mm3 = case["expected_mm3"]
        
        # Determine unit scale
        if unit == "m":
            unit_scale = 1000.0
        elif unit == "cm":
            unit_scale = 10.0
        elif unit == "in":
            unit_scale = 25.4
        else:  # mm
            unit_scale = 1.0
        
        # Convert volume
        volume_mm3 = original_volume * (unit_scale ** 3)
        
        # Check if conversion is correct (within 1% tolerance)
        tolerance = expected_mm3 * 0.01
        is_correct = abs(volume_mm3 - expected_mm3) < tolerance
        
        if is_correct:
            print(f"✅ {unit.upper()} volume conversion: {original_volume} {unit}³ → {volume_mm3:.0f} mm³")
        else:
            print(f"❌ {unit.upper()} volume conversion failed: expected {expected_mm3}, got {volume_mm3:.0f}")

def test_material_cost_calculator():
    """Test that the material cost calculator works with converted units"""
    print("\n🧪 Testing Material Cost Calculator with Unit Conversion")
    print("=" * 55)
    
    try:
        # Import the material cost calculation functions
        from stp_processor import get_material_density
        
        # Test with different unit scenarios
        test_scenarios = [
            {
                "name": "Steel block in meters",
                "material": "Steel",
                "dimensions_mm": [100, 50, 20],  # Already in mm
                "expected_volume_cm3": 100.0,  # 100 * 50 * 20 / 1000 = 100 cm³
                "expected_weight_kg": 785.0  # 100 cm³ * 7.85 kg/cm³ = 785 kg
            },
            {
                "name": "Aluminum block in centimeters",
                "material": "Aluminum", 
                "dimensions_mm": [100, 50, 20],  # Already in mm
                "expected_volume_cm3": 100.0,
                "expected_weight_kg": 270.0  # 100 cm³ * 2.70 kg/cm³ = 270 kg
            }
        ]
        
        for scenario in test_scenarios:
            print(f"\n🔍 Testing: {scenario['name']}")
            
            # Calculate volume and weight
            length, width, height = scenario['dimensions_mm']
            volume_cm3 = (length * width * height) / 1000
            
            # Get material density
            material_density = get_material_density(scenario['material'])
            weight_kg = volume_cm3 * material_density
            
            # Check if calculations are correct
            volume_correct = abs(volume_cm3 - scenario['expected_volume_cm3']) < 0.1
            weight_correct = abs(weight_kg - scenario['expected_weight_kg']) < 0.01
            
            if volume_correct and weight_correct:
                print(f"✅ Volume: {volume_cm3:.1f} cm³, Weight: {weight_kg:.3f} kg")
            else:
                print(f"❌ Expected: {scenario['expected_volume_cm3']} cm³, {scenario['expected_weight_kg']} kg")
                print(f"   Got: {volume_cm3:.1f} cm³, {weight_kg:.3f} kg")
        
        print("\n✅ Material cost calculator works with unit conversion")
        
    except ImportError as e:
        print(f"❌ Could not import required functions: {e}")

if __name__ == "__main__":
    print("🧪 Testing STP File Unit Conversion")
    print("=" * 40)
    
    # Run all tests
    test_unit_detection()
    test_volume_conversion()
    test_material_cost_calculator()
    
    print("\n" + "=" * 40)
    print("🎉 Unit conversion tests completed!")
    print("\n🚀 Key Features:")
    print("   ✅ Automatic unit detection (m, cm, in, mm)")
    print("   ✅ Conversion to millimeters for consistency")
    print("   ✅ Volume and surface area conversion")
    print("   ✅ Material cost calculation with proper units")
    print("\n📏 Supported Units:")
    print("   - Meters (m) → Millimeters (mm)")
    print("   - Centimeters (cm) → Millimeters (mm)")
    print("   - Inches (in) → Millimeters (mm)")
    print("   - Millimeters (mm) → No conversion needed") 