#!/usr/bin/env python3
"""
Test script for Manufacturing Cost Calculator AI Agent
"""

import sys
import os

def test_imports():
    """Test if all required modules can be imported"""
    try:
        import streamlit as st
        print("✅ Streamlit imported successfully")
        
        import pandas as pd
        print("✅ Pandas imported successfully")
        
        import numpy as np
        print("✅ NumPy imported successfully")
        
        import json
        print("✅ JSON imported successfully")
        
        # Test config import
        import config
        print("✅ Config imported successfully")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def test_config():
    """Test configuration values"""
    try:
        import config
        
        # Test basic config values
        assert hasattr(config, 'APP_NAME'), "APP_NAME not found in config"
        assert hasattr(config, 'MANUFACTURING_PROCESSES'), "MANUFACTURING_PROCESSES not found in config"
        assert hasattr(config, 'BASE_MATERIAL_COSTS'), "BASE_MATERIAL_COSTS not found in config"
        
        print("✅ Configuration values are properly defined")
        return True
        
    except Exception as e:
        print(f"❌ Config test failed: {e}")
        return False

def test_data_files():
    """Test if data files exist and are readable"""
    try:
        import json
        
        # Test materials.json
        materials_file = "data/materials.json"
        if os.path.exists(materials_file):
            with open(materials_file, 'r') as f:
                data = json.load(f)
                assert 'materials' in data, "materials key not found in JSON"
                assert 'material_grades' in data, "material_grades key not found in JSON"
            print("✅ materials.json is valid")
        else:
            print("❌ materials.json not found")
            return False
            
        return True
        
    except Exception as e:
        print(f"❌ Data files test failed: {e}")
        return False

def test_cost_calculations():
    """Test basic cost calculation functions"""
    try:
        # Import the main app to test functions
        import app
        
        # Test laser cutting calculation
        result = app.calculate_laser_cutting_cost(
            material_type="Steel",
            thickness=2.0,
            length=100.0,
            width=100.0,
            quantity=1,
            laser_type="CO2 Laser",
            cutting_type="Straight Cut",
            material_grade="Standard",
            include_setup=True,
            include_finishing=False
        )
        
        # Check if result has required keys
        required_keys = ['total_cost', 'cost_per_unit', 'material_cost', 'labor_cost', 'machine_cost']
        for key in required_keys:
            assert key in result, f"Missing key: {key}"
        
        print("✅ Cost calculation functions work correctly")
        return True
        
    except Exception as e:
        print(f"❌ Cost calculation test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Testing Manufacturing Cost Calculator AI Agent")
    print("=" * 50)
    
    tests = [
        ("Import Test", test_imports),
        ("Config Test", test_config),
        ("Data Files Test", test_data_files),
        ("Cost Calculations Test", test_cost_calculations)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔍 Running {test_name}...")
        if test_func():
            passed += 1
        else:
            print(f"❌ {test_name} failed")
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The application is ready to run.")
        print("\n🚀 To run the application:")
        print("   streamlit run app.py")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    main() 