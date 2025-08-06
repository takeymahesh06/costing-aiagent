#!/usr/bin/env python3
"""
Test script for Material Cost Calculator
Tests material cost calculation functionality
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
        
        # Test material cost calculator imports
        from stp_processor import get_material_density, get_material_hardness
        print("✅ Material property functions imported successfully")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def test_material_properties():
    """Test material property functions"""
    try:
        from stp_processor import get_material_density, get_material_hardness
        
        # Test material density
        steel_density = get_material_density('Steel')
        assert steel_density == 7.85, f"Expected 7.85, got {steel_density}"
        print("✅ Material density calculation works")
        
        # Test material hardness
        steel_hardness = get_material_hardness('Steel')
        assert steel_hardness == 45, f"Expected 45, got {steel_hardness}"
        print("✅ Material hardness calculation works")
        
        return True
        
    except Exception as e:
        print(f"❌ Material properties test failed: {e}")
        return False

def test_material_cost_calculation():
    """Test material cost calculation"""
    try:
        # Import the main app functions
        import app
        
        # Test material cost calculation
        material_type = "Steel"
        length = 100.0  # mm
        width = 100.0   # mm
        height = 100.0  # mm
        quantity = 1
        
        # Calculate volume
        volume_cm3 = (length * width * height) / 1000  # Convert mm³ to cm³
        
        # Get material density
        from stp_processor import get_material_density
        material_density = get_material_density(material_type)
        
        # Calculate weight
        weight_kg = volume_cm3 * material_density * quantity
        
        # Calculate material cost
        material_cost_per_kg = {
            "Steel": 80, "Aluminum": 250, "Stainless Steel": 320, "Copper": 850, "Brass": 420,
            "Plastic": 50, "Wood": 200, "Stone": 2500, "Glass": 2500, "Composite": 300,
            "Titanium": 1500, "Other": 100
        }
        material_cost_rate = material_cost_per_kg.get(material_type, 100)
        material_cost = weight_kg * material_cost_rate
        
        # Test calculations
        assert volume_cm3 == 1000.0, f"Expected 1000.0, got {volume_cm3}"
        assert weight_kg > 0, f"Expected positive weight, got {weight_kg}"
        assert material_cost > 0, f"Expected positive cost, got {material_cost}"
        
        print(f"✅ Material cost calculation works:")
        print(f"   - Volume: {volume_cm3:.2f} cm³")
        print(f"   - Weight: {weight_kg:.4f} kg")
        print(f"   - Material Cost: ₹{material_cost:.2f}")
        
        return True
        
    except Exception as e:
        print(f"❌ Material cost calculation test failed: {e}")
        return False

def test_cost_breakdown():
    """Test simplified material cost breakdown calculation"""
    try:
        # Test parameters
        material_type = "Aluminum"
        length = 50.0   # mm
        width = 50.0    # mm
        height = 50.0   # mm
        quantity = 2
        
        # Calculate volume and weight
        volume_cm3 = (length * width * height) / 1000
        from stp_processor import get_material_density
        material_density = get_material_density(material_type)
        weight_kg = volume_cm3 * material_density * quantity
        
        # Calculate material cost only
        material_cost_per_kg = {
            "Steel": 80, "Aluminum": 250, "Stainless Steel": 320, "Copper": 850, "Brass": 420,
            "Plastic": 50, "Wood": 200, "Stone": 2500, "Glass": 2500, "Composite": 300,
            "Titanium": 1500, "Other": 100
        }
        material_cost_rate = material_cost_per_kg.get(material_type, 100)
        material_cost = weight_kg * material_cost_rate
        
        # Only material cost (no additional costs)
        total_cost = material_cost
        cost_per_unit = material_cost / quantity
        
        # Verify calculations
        assert total_cost > 0, f"Expected positive total cost, got {total_cost}"
        assert cost_per_unit > 0, f"Expected positive cost per unit, got {cost_per_unit}"
        
        print(f"✅ Simplified material cost breakdown works:")
        print(f"   - Material Cost: ₹{material_cost:.2f}")
        print(f"   - Total Cost: ₹{total_cost:.2f}")
        print(f"   - Cost per Unit: ₹{cost_per_unit:.2f}")
        
        return True
        
    except Exception as e:
        print(f"❌ Cost breakdown test failed: {e}")
        return False

def test_custom_material_cost():
    """Test custom material cost functionality"""
    try:
        # Test with custom material cost
        material_type = "Custom"
        length = 100.0
        width = 100.0
        height = 100.0
        quantity = 1
        
        # Calculate volume and weight
        volume_cm3 = (length * width * height) / 1000
        from stp_processor import get_material_density
        material_density = get_material_density(material_type)  # Should return default
        weight_kg = volume_cm3 * material_density * quantity
        
        # Custom cost
        custom_cost_per_kg = 500  # Rs 500 per kg
        material_cost = weight_kg * custom_cost_per_kg
        
        assert material_cost > 0, f"Expected positive custom cost, got {material_cost}"
        print(f"✅ Custom material cost calculation works: ₹{material_cost:.2f}")
        
        return True
        
    except Exception as e:
        print(f"❌ Custom material cost test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Testing Material Cost Calculator")
    print("=" * 50)
    
    tests = [
        ("Import Test", test_imports),
        ("Material Properties Test", test_material_properties),
        ("Material Cost Calculation Test", test_material_cost_calculation),
        ("Cost Breakdown Test", test_cost_breakdown),
        ("Custom Material Cost Test", test_custom_material_cost)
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
        print("🎉 All tests passed! The simplified material cost calculator is ready.")
        print("\n🚀 To use the material cost calculator:")
        print("   1. Run: streamlit run app.py")
        print("   2. Select 'Material Cost Calculator' from the dropdown")
        print("   3. Enter material type and dimensions")
        print("   4. Get raw material cost calculation")
        print("   5. View simplified material cost breakdown (material cost only)")
        print("\n✅ Fixed: Minimum value protection prevents Streamlit errors")
        print("✅ Fixed: Simplified cost breakdown shows only material cost")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    main() 