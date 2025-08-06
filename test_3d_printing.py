#!/usr/bin/env python3
"""
Test script for 3D Printing functionality
Tests that all imports and functions work correctly
"""

def test_3d_printing_imports():
    """Test that all 3D printing related imports work"""
    print("🧪 Testing 3D Printing Imports")
    print("=" * 40)
    
    try:
        # Test basic imports
        import streamlit as st
        print("✅ Streamlit imported successfully")
        
        import pandas as pd
        print("✅ Pandas imported successfully")
        
        import numpy as np
        print("✅ NumPy imported successfully")
        
        # Test STP processor imports
        from stp_processor import (
            process_stp_file, display_stp_info, calculate_weight_from_stp,
            get_3d_printing_material_density, estimate_print_time
        )
        print("✅ STP processor functions imported successfully")
        
        # Test app imports
        from app import printing_3d_form, calculate_3d_printing_cost_enhanced
        print("✅ 3D printing functions imported successfully")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_3d_printing_calculations():
    """Test 3D printing cost calculations"""
    print("\n🧪 Testing 3D Printing Calculations")
    print("=" * 40)
    
    try:
        from stp_processor import get_3d_printing_material_density, estimate_print_time
        
        # Test material density
        materials = ["PLA", "ABS", "PETG", "TPU", "Resin", "Metal Powder", "Carbon Fiber"]
        for material in materials:
            density = get_3d_printing_material_density(material)
            print(f"✅ {material} density: {density} kg/m³")
        
        # Test print time estimation
        volume_cm3 = 100.0
        layer_height = 0.2
        print_speed = 60
        infill_percentage = 100
        
        estimated_time = estimate_print_time(volume_cm3, layer_height, print_speed, infill_percentage)
        print(f"✅ Estimated print time: {estimated_time} hours")
        
        return True
        
    except Exception as e:
        print(f"❌ Calculation error: {e}")
        return False

def test_3d_printing_cost_functions():
    """Test 3D printing cost calculation functions"""
    print("\n🧪 Testing 3D Printing Cost Functions")
    print("=" * 40)
    
    try:
        # Import the cost calculation functions
        from app import calculate_3d_printing_cost_enhanced
        
        # Test parameters
        material_type = "PLA"
        volume_cm3 = 100.0
        quantity = 1
        printer_type = "FDM"
        layer_height = "0.2mm (Standard)"
        infill_percentage = 100
        print_speed = 60
        include_support = False
        include_post_processing = False
        
        # Calculate cost
        cost = calculate_3d_printing_cost_enhanced(
            material_type, volume_cm3, quantity,
            printer_type, layer_height, infill_percentage, print_speed,
            include_support, include_post_processing
        )
        
        print(f"✅ 3D printing cost calculation successful")
        print(f"   Material: {material_type}")
        print(f"   Volume: {volume_cm3} cm³")
        print(f"   Total Cost: ₹{cost['total_cost']:.2f}")
        print(f"   Cost per Unit: ₹{cost['cost_per_unit']:.2f}")
        
        return True
        
    except Exception as e:
        print(f"❌ Cost calculation error: {e}")
        return False

def test_no_cascadio_imports():
    """Test that there are no cascadio imports anywhere"""
    print("\n🧪 Testing for Cascadio Imports")
    print("=" * 35)
    
    try:
        import os
        import glob
        
        # Search for any Python files that might contain cascadio
        python_files = glob.glob("*.py") + glob.glob("**/*.py", recursive=True)
        
        cascadio_found = False
        for file_path in python_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    if 'cascadio' in content.lower():
                        print(f"❌ Found 'cascadio' in {file_path}")
                        cascadio_found = True
            except Exception:
                continue
        
        if not cascadio_found:
            print("✅ No 'cascadio' references found in any Python files")
            return True
        else:
            return False
            
    except Exception as e:
        print(f"❌ Error searching for cascadio: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Testing 3D Printing Functionality")
    print("=" * 50)
    
    # Run all tests
    tests = [
        test_3d_printing_imports,
        test_3d_printing_calculations,
        test_3d_printing_cost_functions,
        test_no_cascadio_imports
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All 3D printing tests passed!")
        print("\n🚀 3D Printing Features:")
        print("   ✅ All imports work correctly")
        print("   ✅ Material density calculations")
        print("   ✅ Print time estimation")
        print("   ✅ Cost calculation functions")
        print("   ✅ No cascadio import issues")
        print("\n💡 If you're still seeing 'cascadio' errors:")
        print("   - Try restarting your Python environment")
        print("   - Clear browser cache if using Streamlit")
        print("   - Check for any cached .pyc files")
    else:
        print("⚠️ Some tests failed. Please check the errors above.") 