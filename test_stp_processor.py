#!/usr/bin/env python3
"""
Test script for STP Processor functions
Tests the specific functions that are failing with cascadio error
"""

import tempfile
import os
import numpy as np

def test_stp_processor_imports():
    """Test that all STP processor imports work"""
    print("🧪 Testing STP Processor Imports")
    print("=" * 40)
    
    try:
        # Test basic imports
        import trimesh
        print("✅ Trimesh imported successfully")
        
        import numpy as np
        print("✅ NumPy imported successfully")
        
        import streamlit as st
        print("✅ Streamlit imported successfully")
        
        # Test STP processor functions
        from stp_processor import (
            extract_volume, extract_dimensions, process_stp_file,
            get_3d_printing_material_density, estimate_print_time
        )
        print("✅ STP processor functions imported successfully")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def create_test_stl_file():
    """Create a simple test STL file for testing"""
    try:
        # Create a simple mesh using trimesh
        import trimesh
        
        # Create a simple cube
        vertices = np.array([
            [0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0],
            [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]
        ])
        
        faces = np.array([
            [0, 1, 2, 3], [4, 5, 6, 7], [0, 4, 7, 3],
            [1, 5, 6, 2], [0, 1, 5, 4], [3, 2, 6, 7]
        ])
        
        mesh = trimesh.Trimesh(vertices=vertices, faces=faces)
        
        # Create temporary file
        temp_file = tempfile.NamedTemporaryFile(suffix='.stl', delete=False)
        temp_path = temp_file.name
        temp_file.close()
        
        # Export as STL
        mesh.export(temp_path)
        
        return temp_path
        
    except Exception as e:
        print(f"❌ Error creating test file: {e}")
        return None

def test_extract_volume():
    """Test the extract_volume function"""
    print("\n🧪 Testing extract_volume function")
    print("=" * 35)
    
    try:
        from stp_processor import extract_volume
        
        # Create test file
        test_file = create_test_stl_file()
        if not test_file:
            return False
        
        # Test volume extraction
        volume_info = extract_volume(test_file)
        
        if volume_info:
            print("✅ Volume extraction successful")
            print(f"   Volume (cm³): {volume_info['volume_cm3']}")
            print(f"   Detected unit: {volume_info['detected_unit']}")
            print(f"   Unit scale: {volume_info['unit_scale']}")
        else:
            print("❌ Volume extraction failed")
            return False
        
        # Clean up
        os.unlink(test_file)
        return True
        
    except Exception as e:
        print(f"❌ Volume extraction error: {e}")
        print(f"   Error type: {type(e).__name__}")
        print(f"   Error details: {str(e)}")
        return False

def test_extract_dimensions():
    """Test the extract_dimensions function"""
    print("\n🧪 Testing extract_dimensions function")
    print("=" * 40)
    
    try:
        from stp_processor import extract_dimensions
        
        # Create test file
        test_file = create_test_stl_file()
        if not test_file:
            return False
        
        # Test dimension extraction
        dim_info = extract_dimensions(test_file)
        
        if dim_info:
            print("✅ Dimension extraction successful")
            print(f"   Width (mm): {dim_info['width_mm']}")
            print(f"   Height (mm): {dim_info['height_mm']}")
            print(f"   Depth (mm): {dim_info['depth_mm']}")
            print(f"   Detected unit: {dim_info['detected_unit']}")
        else:
            print("❌ Dimension extraction failed")
            return False
        
        # Clean up
        os.unlink(test_file)
        return True
        
    except Exception as e:
        print(f"❌ Dimension extraction error: {e}")
        print(f"   Error type: {type(e).__name__}")
        print(f"   Error details: {str(e)}")
        return False

def test_trimesh_directly():
    """Test trimesh functionality directly"""
    print("\n🧪 Testing Trimesh Directly")
    print("=" * 30)
    
    try:
        import trimesh
        
        # Create a simple mesh
        vertices = np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0]])
        faces = np.array([[0, 1, 2, 3]])
        mesh = trimesh.Trimesh(vertices=vertices, faces=faces)
        
        print("✅ Trimesh mesh creation successful")
        print(f"   Volume: {mesh.volume}")
        print(f"   Area: {mesh.area}")
        print(f"   Bounds: {mesh.bounds}")
        
        return True
        
    except Exception as e:
        print(f"❌ Trimesh error: {e}")
        return False

def test_no_cascadio_in_stp_processor():
    """Test that there are no cascadio references in stp_processor.py"""
    print("\n🧪 Testing for Cascadio in STP Processor")
    print("=" * 45)
    
    try:
        with open('stp_processor.py', 'r', encoding='utf-8') as f:
            content = f.read()
            
        if 'cascadio' in content.lower():
            print("❌ Found 'cascadio' in stp_processor.py")
            return False
        else:
            print("✅ No 'cascadio' references found in stp_processor.py")
            return True
            
    except Exception as e:
        print(f"❌ Error reading stp_processor.py: {e}")
        return False

def test_all_imports_in_project():
    """Test all imports in the project for cascadio references"""
    print("\n🧪 Testing All Project Files for Cascadio")
    print("=" * 45)
    
    try:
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
    print("🧪 Testing STP Processor Functions")
    print("=" * 50)
    
    # Run all tests
    tests = [
        test_stp_processor_imports,
        test_trimesh_directly,
        test_extract_volume,
        test_extract_dimensions,
        test_no_cascadio_in_stp_processor,
        test_all_imports_in_project
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All STP processor tests passed!")
        print("\n🚀 STP Processor Features:")
        print("   ✅ All imports work correctly")
        print("   ✅ Trimesh functionality works")
        print("   ✅ Volume extraction works")
        print("   ✅ Dimension extraction works")
        print("   ✅ No cascadio import issues")
        print("\n💡 If you're still seeing 'cascadio' errors:")
        print("   - The error might be from a cached import")
        print("   - Try restarting the Python environment")
        print("   - Clear any cached .pyc files")
        print("   - Check if there are any environment-specific issues")
    else:
        print("⚠️ Some tests failed. Please check the errors above.") 