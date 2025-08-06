#!/usr/bin/env python3
"""
Test script for DFM Analyzer module
Tests the Design for Manufacturing analysis functionality
"""

def test_dfm_analyzer_imports():
    """Test that all DFM analyzer imports work"""
    print("🧪 Testing DFM Analyzer Imports")
    print("=" * 40)
    
    try:
        # Test basic imports
        import streamlit as st
        print("✅ Streamlit imported successfully")
        
        import pandas as pd
        print("✅ Pandas imported successfully")
        
        import numpy as np
        print("✅ NumPy imported successfully")
        
        # Test DFM analyzer imports
        from dfm_analyzer import DFMAnalyzer, display_dfm_analysis, dfm_analysis_form
        print("✅ DFM analyzer functions imported successfully")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_dfm_analyzer_creation():
    """Test DFM analyzer class creation"""
    print("\n🧪 Testing DFM Analyzer Creation")
    print("=" * 35)
    
    try:
        from dfm_analyzer import DFMAnalyzer
        
        analyzer = DFMAnalyzer()
        print("✅ DFM Analyzer created successfully")
        
        # Test that factors are loaded
        print(f"   - DFM Factors: {len(analyzer.dfm_factors)} categories")
        print(f"   - Manufacturing Processes: {len(analyzer.manufacturing_processes)} processes")
        
        return True
        
    except Exception as e:
        print(f"❌ DFM Analyzer creation error: {e}")
        return False

def test_design_analysis():
    """Test design analysis functionality"""
    print("\n🧪 Testing Design Analysis")
    print("=" * 30)
    
    try:
        from dfm_analyzer import DFMAnalyzer
        
        analyzer = DFMAnalyzer()
        
        # Test design parameters
        design_params = {
            'complexity': 'moderate',
            'tolerance': 'standard',
            'surface_finish': 'smooth',
            'material_difficulty': 'easy'
        }
        
        # Test analysis for different processes
        processes = ['cnc_milling', 'cnc_turning', '3d_printing']
        
        for process in processes:
            result = analyzer.analyze_design(process, design_params)
            print(f"✅ {result['process_name']} analysis successful")
            print(f"   - DFM Grade: {result['dfm_grade']}")
            print(f"   - Total Score: {result['total_score']:.2f}")
            print(f"   - Estimated Cost: ₹{result['estimated_cost']:.2f}")
        
        return True
        
    except Exception as e:
        print(f"❌ Design analysis error: {e}")
        return False

def test_cost_savings_calculation():
    """Test cost savings calculation"""
    print("\n🧪 Testing Cost Savings Calculation")
    print("=" * 40)
    
    try:
        from dfm_analyzer import DFMAnalyzer
        
        analyzer = DFMAnalyzer()
        
        # Test with high complexity design
        high_complexity_params = {
            'complexity': 'very_complex',
            'tolerance': 'ultra_precision',
            'surface_finish': 'mirror',
            'material_difficulty': 'exotic'
        }
        
        result = analyzer.analyze_design('cnc_milling', high_complexity_params)
        savings = result['cost_savings']
        
        print("✅ Cost savings calculation successful")
        print(f"   - Current Cost: ₹{savings['current_cost']:.2f}")
        print(f"   - Optimized Cost: ₹{savings['optimized_cost']:.2f}")
        print(f"   - Potential Savings: ₹{savings['potential_savings']:.2f}")
        print(f"   - Savings Percentage: {savings['savings_percentage']:.1f}%")
        
        return True
        
    except Exception as e:
        print(f"❌ Cost savings calculation error: {e}")
        return False

def test_process_comparison():
    """Test process comparison functionality"""
    print("\n🧪 Testing Process Comparison")
    print("=" * 35)
    
    try:
        from dfm_analyzer import DFMAnalyzer
        
        analyzer = DFMAnalyzer()
        
        # Test design parameters
        design_params = {
            'complexity': 'simple',
            'tolerance': 'standard',
            'surface_finish': 'as_machined',
            'material_difficulty': 'easy'
        }
        
        # Compare all processes
        comparison_results = analyzer.compare_processes(design_params)
        
        print("✅ Process comparison successful")
        for process_type, result in comparison_results.items():
            if 'error' not in result:
                print(f"   - {result['process_name']}: {result['dfm_grade']} (₹{result['estimated_cost']:.2f})")
        
        return True
        
    except Exception as e:
        print(f"❌ Process comparison error: {e}")
        return False

def test_design_guidelines():
    """Test design guidelines functionality"""
    print("\n🧪 Testing Design Guidelines")
    print("=" * 35)
    
    try:
        from dfm_analyzer import DFMAnalyzer
        
        analyzer = DFMAnalyzer()
        
        # Test guidelines for CNC milling
        guidelines = analyzer.get_design_guidelines('cnc_milling')
        
        print("✅ Design guidelines retrieved successfully")
        print(f"   - Process: {guidelines['process_name']}")
        print(f"   - General Guidelines: {len(guidelines['general_guidelines'])} items")
        print(f"   - Factor Guidelines: {len(guidelines['factor_guidelines'])} categories")
        
        return True
        
    except Exception as e:
        print(f"❌ Design guidelines error: {e}")
        return False

def test_dfm_grade_calculation():
    """Test DFM grade calculation"""
    print("\n🧪 Testing DFM Grade Calculation")
    print("=" * 40)
    
    try:
        from dfm_analyzer import DFMAnalyzer
        
        analyzer = DFMAnalyzer()
        
        # Test different score scenarios
        test_scores = [1.0, 1.8, 2.3, 2.8, 3.5, 4.2]
        expected_grades = ['A+ (Excellent)', 'A (Very Good)', 'B (Good)', 'C (Fair)', 'D (Poor)', 'F (Very Poor)']
        
        for score, expected_grade in zip(test_scores, expected_grades):
            grade = analyzer._calculate_dfm_grade(score)
            print(f"✅ Score {score:.1f} → Grade: {grade}")
            assert grade == expected_grade, f"Expected {expected_grade}, got {grade}"
        
        return True
        
    except Exception as e:
        print(f"❌ DFM grade calculation error: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Testing DFM Analyzer Module")
    print("=" * 50)
    
    # Run all tests
    tests = [
        test_dfm_analyzer_imports,
        test_dfm_analyzer_creation,
        test_design_analysis,
        test_cost_savings_calculation,
        test_process_comparison,
        test_design_guidelines,
        test_dfm_grade_calculation
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All DFM analyzer tests passed!")
        print("\n🚀 DFM Analysis Features:")
        print("   ✅ DFM Analyzer class works correctly")
        print("   ✅ Design analysis for multiple processes")
        print("   ✅ Cost savings calculation")
        print("   ✅ Process comparison functionality")
        print("   ✅ Design guidelines generation")
        print("   ✅ DFM grade calculation")
        print("\n💡 DFM Analysis Capabilities:")
        print("   🔍 Analyzes geometric complexity, tolerances, surface finish, and material difficulty")
        print("   💰 Calculates potential cost savings from design optimization")
        print("   📊 Provides DFM grades (A+ to F) with detailed recommendations")
        print("   🔄 Compares different manufacturing processes for the same design")
        print("   💡 Generates specific design recommendations for cost optimization")
    else:
        print("⚠️ Some tests failed. Please check the errors above.") 