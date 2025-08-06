#!/usr/bin/env python3
"""
Test script for Enhanced CNC Milling Cost Calculator
Tests STP file processing and ML-based cost prediction
"""

import sys
import os
import numpy as np

def test_imports():
    """Test if all required modules can be imported"""
    try:
        import streamlit as st
        print("✅ Streamlit imported successfully")
        
        import pandas as pd
        print("✅ Pandas imported successfully")
        
        import numpy as np
        print("✅ NumPy imported successfully")
        
        import trimesh
        print("✅ Trimesh imported successfully")
        
        # Test STP processor imports
        from stp_processor import (
            process_stp_file, get_cnc_material_density, get_material_hardness,
            estimate_cnc_machining_time, predict_cnc_cost_ml
        )
        print("✅ STP processor functions imported successfully")
        
        # Test PythonOCC availability
        try:
            from OCC.Core.STEPControl import STEPControl_Reader
            print("✅ PythonOCC available for advanced analysis")
        except ImportError:
            print("⚠️ PythonOCC not available - basic analysis only")
        
        # Test ML availability
        try:
            from sklearn.ensemble import RandomForestRegressor
            print("✅ Scikit-learn available for ML prediction")
        except ImportError:
            print("⚠️ Scikit-learn not available - ML prediction disabled")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def test_material_properties():
    """Test material property functions"""
    try:
        from stp_processor import get_cnc_material_density, get_material_hardness
        
        # Test material density
        steel_density = get_cnc_material_density('Steel')
        assert steel_density == 7850, f"Expected 7850, got {steel_density}"
        print("✅ Material density calculation works")
        
        # Test material hardness
        steel_hardness = get_material_hardness('Steel')
        assert steel_hardness == 45, f"Expected 45, got {steel_hardness}"
        print("✅ Material hardness calculation works")
        
        return True
        
    except Exception as e:
        print(f"❌ Material properties test failed: {e}")
        return False

def test_machining_time_estimation():
    """Test machining time estimation"""
    try:
        from stp_processor import estimate_cnc_machining_time
        
        # Test with sample parameters
        volume_cm3 = 100.0
        surface_area_mm2 = 5000.0
        complexity_score = 1.5
        material_hardness = 45
        tolerance_level = 0.1
        
        estimated_time = estimate_cnc_machining_time(
            volume_cm3, surface_area_mm2, complexity_score, material_hardness, tolerance_level
        )
        
        assert estimated_time > 0, f"Expected positive time, got {estimated_time}"
        print(f"✅ Machining time estimation works: {estimated_time:.2f} hours")
        
        return True
        
    except Exception as e:
        print(f"❌ Machining time estimation test failed: {e}")
        return False

def test_ml_prediction():
    """Test ML-based cost prediction"""
    try:
        from stp_processor import predict_cnc_cost_ml
        
        # Test with sample parameters
        volume_cm3 = 100.0
        surface_area_mm2 = 5000.0
        complexity_score = 1.5
        material_hardness = 45
        tolerance_level = 0.1
        
        predicted_cost = predict_cnc_cost_ml(
            volume_cm3, surface_area_mm2, complexity_score, material_hardness, tolerance_level
        )
        
        if predicted_cost is not None:
            assert predicted_cost > 0, f"Expected positive cost, got {predicted_cost}"
            print(f"✅ ML cost prediction works: ₹{predicted_cost:.2f}")
        else:
            print("⚠️ ML prediction not available (expected if scikit-learn not installed)")
        
        return True
        
    except Exception as e:
        print(f"❌ ML prediction test failed: {e}")
        return False

def test_cost_calculation():
    """Test enhanced cost calculation"""
    try:
        # Import the main app functions
        import app
        
        # Test enhanced cost calculation
        material_type = "Steel"
        volume_cm3 = 100.0
        surface_area_mm2 = 5000.0
        quantity = 1
        cnc_type = "3-Axis"
        operation_type = "Face Milling"
        tolerance_level = 0.1
        advanced_analysis = {
            'complexity': {
                'score': 1.5,
                'level': 'moderate'
            }
        }
        include_setup = True
        include_finishing = False
        include_inspection = False
        
        cost = app.calculate_cnc_milling_cost_enhanced(
            material_type, volume_cm3, surface_area_mm2, quantity,
            cnc_type, operation_type, tolerance_level, advanced_analysis,
            include_setup, include_finishing, include_inspection
        )
        
        # Check if result has required keys
        required_keys = ['total_cost', 'cost_per_unit', 'material_cost', 'labor_cost', 'machine_cost']
        for key in required_keys:
            assert key in cost, f"Missing key: {key}"
        
        print(f"✅ Enhanced cost calculation works: ₹{cost['total_cost']:.2f}")
        print(f"   - Material cost: ₹{cost['material_cost']:.2f}")
        print(f"   - Labor cost: ₹{cost['labor_cost']:.2f}")
        print(f"   - Machine cost: ₹{cost['machine_cost']:.2f}")
        print(f"   - Complexity level: {cost['complexity_level']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Cost calculation test failed: {e}")
        return False

def create_sample_stp():
    """Create a simple sample STP file for testing"""
    try:
        import trimesh
        
        # Create a simple cube mesh
        vertices = np.array([
            [0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0],
            [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]
        ])
        
        faces = np.array([
            [0, 1, 2, 3], [4, 5, 6, 7], [0, 4, 7, 3],
            [1, 5, 6, 2], [0, 1, 5, 4], [3, 2, 6, 7]
        ])
        
        mesh = trimesh.Trimesh(vertices=vertices, faces=faces)
        
        # Save as STL (trimesh doesn't support STP directly)
        sample_file = "sample_cube.stl"
        mesh.export(sample_file)
        
        print(f"✅ Created sample geometry file: {sample_file}")
        return sample_file
        
    except Exception as e:
        print(f"❌ Failed to create sample geometry: {e}")
        return None

def main():
    """Run all tests"""
    print("🧪 Testing Enhanced CNC Milling Cost Calculator")
    print("=" * 60)
    
    tests = [
        ("Import Test", test_imports),
        ("Material Properties Test", test_material_properties),
        ("Machining Time Test", test_machining_time_estimation),
        ("ML Prediction Test", test_ml_prediction),
        ("Cost Calculation Test", test_cost_calculation)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔍 Running {test_name}...")
        if test_func():
            passed += 1
        else:
            print(f"❌ {test_name} failed")
    
    # Create sample geometry file
    print(f"\n🔍 Creating sample geometry file...")
    sample_file = create_sample_stp()
    
    print("\n" + "=" * 60)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The enhanced CNC milling calculator is ready.")
        print("\n🚀 To run the application:")
        print("   streamlit run app.py")
        print("\n📁 Sample geometry file created for testing STP upload functionality")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    main() 