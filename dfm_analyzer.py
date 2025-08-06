"""
Design for Manufacturing (DFM) Analysis Module
Analyzes design choices and provides cost optimization recommendations
"""

import streamlit as st
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
import json

class DFMAnalyzer:
    """Design for Manufacturing Analysis class"""
    
    def __init__(self):
        self.dfm_factors = {
            'complexity': {
                'simple': {'score': 1.0, 'cost_multiplier': 1.0, 'description': 'Simple geometry, easy to manufacture'},
                'moderate': {'score': 1.5, 'cost_multiplier': 1.3, 'description': 'Moderate complexity, standard manufacturing'},
                'complex': {'score': 2.5, 'cost_multiplier': 2.0, 'description': 'Complex geometry, requires specialized tools'},
                'very_complex': {'score': 4.0, 'cost_multiplier': 3.5, 'description': 'Very complex, high precision required'}
            },
            'tolerance': {
                'standard': {'score': 1.0, 'cost_multiplier': 1.0, 'description': 'Standard tolerances (±0.1mm)'},
                'tight': {'score': 1.8, 'cost_multiplier': 1.5, 'description': 'Tight tolerances (±0.05mm)'},
                'precision': {'score': 3.0, 'cost_multiplier': 2.5, 'description': 'Precision tolerances (±0.01mm)'},
                'ultra_precision': {'score': 5.0, 'cost_multiplier': 4.0, 'description': 'Ultra-precision tolerances (±0.001mm)'}
            },
            'surface_finish': {
                'as_machined': {'score': 1.0, 'cost_multiplier': 1.0, 'description': 'As-machined surface finish'},
                'smooth': {'score': 1.3, 'cost_multiplier': 1.2, 'description': 'Smooth finish (Ra 3.2)'},
                'fine': {'score': 1.8, 'cost_multiplier': 1.5, 'description': 'Fine finish (Ra 1.6)'},
                'mirror': {'score': 3.0, 'cost_multiplier': 2.5, 'description': 'Mirror finish (Ra 0.4)'}
            },
            'material_difficulty': {
                'easy': {'score': 1.0, 'cost_multiplier': 1.0, 'description': 'Easy to machine materials (Aluminum, Plastic)'},
                'moderate': {'score': 1.4, 'cost_multiplier': 1.3, 'description': 'Moderate difficulty (Steel, Brass)'},
                'hard': {'score': 2.0, 'cost_multiplier': 1.8, 'description': 'Hard materials (Stainless Steel, Titanium)'},
                'exotic': {'score': 3.5, 'cost_multiplier': 3.0, 'description': 'Exotic materials (Inconel, Ceramics)'}
            }
        }
        
        self.manufacturing_processes = {
            'cnc_milling': {
                'name': 'CNC Milling',
                'complexity_weights': {'complexity': 0.3, 'tolerance': 0.3, 'surface_finish': 0.2, 'material_difficulty': 0.2},
                'cost_base': 100,
                'recommendations': [
                    'Use standard tolerances where possible',
                    'Avoid deep pockets and thin walls',
                    'Use standard materials for cost efficiency',
                    'Design with standard tool sizes in mind'
                ]
            },
            'cnc_turning': {
                'name': 'CNC Turning',
                'complexity_weights': {'complexity': 0.2, 'tolerance': 0.4, 'surface_finish': 0.2, 'material_difficulty': 0.2},
                'cost_base': 80,
                'recommendations': [
                    'Design for rotational symmetry',
                    'Use standard diameters and lengths',
                    'Avoid complex internal features',
                    'Consider standard thread sizes'
                ]
            },
            '3d_printing': {
                'name': '3D Printing',
                'complexity_weights': {'complexity': 0.1, 'tolerance': 0.2, 'surface_finish': 0.3, 'material_difficulty': 0.4},
                'cost_base': 50,
                'recommendations': [
                    'Design with overhangs in mind',
                    'Use support structures efficiently',
                    'Consider layer height for surface finish',
                    'Choose appropriate infill density'
                ]
            },
            'laser_cutting': {
                'name': 'Laser Cutting',
                'complexity_weights': {'complexity': 0.4, 'tolerance': 0.2, 'surface_finish': 0.1, 'material_difficulty': 0.3},
                'cost_base': 60,
                'recommendations': [
                    'Minimize cutting path length',
                    'Use standard material thicknesses',
                    'Avoid very small features',
                    'Design for efficient nesting'
                ]
            },
            'water_jet': {
                'name': 'Water Jet Cutting',
                'complexity_weights': {'complexity': 0.3, 'tolerance': 0.3, 'surface_finish': 0.1, 'material_difficulty': 0.3},
                'cost_base': 70,
                'recommendations': [
                    'Minimize cutting time',
                    'Use standard material thicknesses',
                    'Avoid very small holes',
                    'Consider kerf width in design'
                ]
            }
        }
    
    def analyze_design(self, process_type: str, design_params: Dict) -> Dict:
        """
        Analyze design for manufacturing cost optimization
        
        Args:
            process_type: Manufacturing process type
            design_params: Dictionary containing design parameters
            
        Returns:
            Dictionary with DFM analysis results
        """
        if process_type not in self.manufacturing_processes:
            raise ValueError(f"Unsupported process type: {process_type}")
        
        process = self.manufacturing_processes[process_type]
        
        # Calculate complexity scores
        complexity_scores = {}
        total_score = 0
        
        for factor, weight in process['complexity_weights'].items():
            if factor in design_params:
                factor_value = design_params[factor]
                if factor_value in self.dfm_factors[factor]:
                    score = self.dfm_factors[factor][factor_value]['score']
                    complexity_scores[factor] = {
                        'value': factor_value,
                        'score': score,
                        'weight': weight,
                        'weighted_score': score * weight,
                        'description': self.dfm_factors[factor][factor_value]['description']
                    }
                    total_score += score * weight
        
        # Calculate cost multiplier
        cost_multiplier = 1.0
        for factor, data in complexity_scores.items():
            factor_value = data['value']
            cost_multiplier *= self.dfm_factors[factor][factor_value]['cost_multiplier']
        
        # Calculate estimated cost
        base_cost = process['cost_base']
        estimated_cost = base_cost * cost_multiplier
        
        # Generate recommendations
        recommendations = self._generate_recommendations(process_type, complexity_scores)
        
        # Calculate cost savings potential
        cost_savings = self._calculate_cost_savings(process_type, complexity_scores)
        
        return {
            'process_type': process_type,
            'process_name': process['name'],
            'complexity_scores': complexity_scores,
            'total_score': total_score,
            'cost_multiplier': cost_multiplier,
            'base_cost': base_cost,
            'estimated_cost': estimated_cost,
            'recommendations': recommendations,
            'cost_savings': cost_savings,
            'dfm_grade': self._calculate_dfm_grade(total_score)
        }
    
    def _generate_recommendations(self, process_type: str, complexity_scores: Dict) -> List[str]:
        """Generate specific recommendations based on complexity scores"""
        recommendations = []
        process = self.manufacturing_processes[process_type]
        
        # Add process-specific recommendations
        recommendations.extend(process['recommendations'])
        
        # Add factor-specific recommendations
        for factor, data in complexity_scores.items():
            if data['score'] > 2.0:  # High complexity
                if factor == 'complexity':
                    recommendations.append("Consider simplifying geometry to reduce manufacturing complexity")
                elif factor == 'tolerance':
                    recommendations.append("Review if tight tolerances are necessary - standard tolerances can reduce cost by 30-50%")
                elif factor == 'surface_finish':
                    recommendations.append("Consider if high surface finish is required - as-machined finish can reduce cost significantly")
                elif factor == 'material_difficulty':
                    recommendations.append("Consider alternative materials that are easier to machine")
        
        return recommendations
    
    def _calculate_cost_savings(self, process_type: str, complexity_scores: Dict) -> Dict:
        """Calculate potential cost savings from design improvements"""
        current_cost_multiplier = 1.0
        optimized_cost_multiplier = 1.0
        
        for factor, data in complexity_scores.items():
            factor_value = data['value']
            current_cost_multiplier *= self.dfm_factors[factor][factor_value]['cost_multiplier']
            
            # Find the best (lowest cost) option for this factor
            best_option = min(self.dfm_factors[factor].items(), key=lambda x: x[1]['cost_multiplier'])
            optimized_cost_multiplier *= best_option[1]['cost_multiplier']
        
        base_cost = self.manufacturing_processes[process_type]['cost_base']
        current_cost = base_cost * current_cost_multiplier
        optimized_cost = base_cost * optimized_cost_multiplier
        potential_savings = current_cost - optimized_cost
        savings_percentage = (potential_savings / current_cost) * 100 if current_cost > 0 else 0
        
        return {
            'current_cost': current_cost,
            'optimized_cost': optimized_cost,
            'potential_savings': potential_savings,
            'savings_percentage': savings_percentage
        }
    
    def _calculate_dfm_grade(self, total_score: float) -> str:
        """Calculate DFM grade based on total complexity score"""
        if total_score <= 1.5:
            return "A+ (Excellent)"
        elif total_score <= 2.0:
            return "A (Very Good)"
        elif total_score <= 2.5:
            return "B (Good)"
        elif total_score <= 3.0:
            return "C (Fair)"
        elif total_score <= 3.5:
            return "D (Poor)"
        else:
            return "F (Very Poor)"
    
    def compare_processes(self, design_params: Dict) -> Dict:
        """Compare different manufacturing processes for the same design"""
        results = {}
        
        for process_type in self.manufacturing_processes.keys():
            try:
                results[process_type] = self.analyze_design(process_type, design_params)
            except Exception as e:
                results[process_type] = {'error': str(e)}
        
        return results
    
    def get_design_guidelines(self, process_type: str) -> Dict:
        """Get design guidelines for a specific manufacturing process"""
        if process_type not in self.manufacturing_processes:
            raise ValueError(f"Unsupported process type: {process_type}")
        
        process = self.manufacturing_processes[process_type]
        
        guidelines = {
            'process_name': process['name'],
            'general_guidelines': process['recommendations'],
            'factor_guidelines': {}
        }
        
        for factor, factor_data in self.dfm_factors.items():
            guidelines['factor_guidelines'][factor] = {
                'description': f'Guidelines for {factor.replace("_", " ").title()}',
                'options': factor_data
            }
        
        return guidelines

def analyze_cnc_milling_features(stp_data: Dict) -> Dict:
    """Analyze STP data for CNC milling specific features"""
    analysis = {
        'internal_corners': 0,
        'thin_walls': 0,
        'deep_pockets': 0,
        'undercuts': 0,
        'holes': 0,
        'threads': 0,
        'counterbores': 0,
        'chamfers': 0
    }
    
    if stp_data.get('geometry_analysis'):
        geo = stp_data['geometry_analysis']
        complexity_score = geo.get('complexity_score', 1.5)
        surface_area = geo.get('surface_area_mm2', 0)
        volume = stp_data.get('volume', {}).get('volume_cm3', 0)
        
        # Estimate features based on geometry analysis
        if geo.get('face_analysis'):
            faces = geo['face_analysis']
            total_faces = faces.get('total_faces', 0)
            cylindrical_faces = faces.get('cylindrical_faces', 0)
            
            # Estimate holes and threads from cylindrical faces
            analysis['holes'] = max(0, cylindrical_faces // 2)  # Rough estimate
            analysis['threads'] = max(0, cylindrical_faces // 4)  # Rough estimate
            
            # Estimate internal corners from face complexity
            if total_faces > 10:
                analysis['internal_corners'] = max(0, (total_faces - 6) // 2)
        
        # Estimate thin walls from surface area to volume ratio
        if surface_area > 0 and volume > 0:
            sa_vol_ratio = surface_area / (volume * 1000)  # Convert cm³ to mm³
            if sa_vol_ratio > 15:
                analysis['thin_walls'] = 3
            elif sa_vol_ratio > 10:
                analysis['thin_walls'] = 2
            elif sa_vol_ratio > 5:
                analysis['thin_walls'] = 1
        
        # Estimate deep pockets from complexity
        if complexity_score > 2.5:
            analysis['deep_pockets'] = 2
        elif complexity_score > 1.8:
            analysis['deep_pockets'] = 1
        
        # Estimate undercuts from high complexity
        if complexity_score > 3.0:
            analysis['undercuts'] = 1
        
        # Estimate counterbores and chamfers
        analysis['counterbores'] = max(0, analysis['holes'] // 3)
        analysis['chamfers'] = max(0, total_faces // 4)
    
    return analysis

def auto_determine_cnc_parameters(stp_data: Dict) -> Dict:
    """Auto-determine design parameters for CNC milling from STP data"""
    if stp_data.get('geometry_analysis'):
        geo = stp_data['geometry_analysis']
        complexity_score = geo.get('complexity_score', 1.5)
        
        # Determine complexity
        if complexity_score <= 1.2:
            complexity = "simple"
        elif complexity_score <= 1.8:
            complexity = "moderate"
        elif complexity_score <= 2.5:
            complexity = "complex"
        else:
            complexity = "very_complex"
        
        # Determine tolerance based on complexity
        if complexity_score <= 1.5:
            tolerance = "standard"
        elif complexity_score <= 2.2:
            tolerance = "tight"
        elif complexity_score <= 3.0:
            tolerance = "precision"
        else:
            tolerance = "ultra_precision"
        
        # Determine surface finish
        if geo.get('face_analysis'):
            faces = geo['face_analysis']
            planar_faces = faces.get('planar_faces', 0)
            total_faces = faces.get('total_faces', 1)
            planar_ratio = planar_faces / total_faces if total_faces > 0 else 0.5
            
            if planar_ratio >= 0.8:
                surface_finish = "as_machined"
            elif planar_ratio >= 0.6:
                surface_finish = "smooth"
            elif planar_ratio >= 0.4:
                surface_finish = "fine"
            else:
                surface_finish = "mirror"
        else:
            surface_finish = "smooth"
        
        # Default material difficulty
        material_difficulty = "moderate"
        
        return {
            'complexity': complexity,
            'tolerance': tolerance,
            'surface_finish': surface_finish,
            'material_difficulty': material_difficulty
        }
    else:
        # Default parameters if no geometry analysis
        return {
            'complexity': 'moderate',
            'tolerance': 'standard',
            'surface_finish': 'smooth',
            'material_difficulty': 'moderate'
        }

def enhance_cnc_milling_analysis(dfm_result: Dict, stp_data: Dict, cnc_analysis: Dict) -> Dict:
    """Enhance DFM analysis with CNC milling specific insights"""
    enhanced_result = dfm_result.copy()
    
    # Add CNC milling specific recommendations
    cnc_recommendations = []
    
    # Internal corners analysis
    if cnc_analysis['internal_corners'] > 5:
        cnc_recommendations.append("❌ **High number of internal corners** - Consider adding fillets to reduce tool wear and improve manufacturability")
    elif cnc_analysis['internal_corners'] > 2:
        cnc_recommendations.append("⚠️ **Multiple internal corners** - Ensure adequate corner radius for tool access")
    
    # Thin walls analysis
    if cnc_analysis['thin_walls'] > 2:
        cnc_recommendations.append("❌ **Multiple thin walls detected** - Thin walls may cause vibration and poor surface finish")
    elif cnc_analysis['thin_walls'] > 0:
        cnc_recommendations.append("⚠️ **Thin walls present** - Consider increasing wall thickness for better rigidity")
    
    # Deep pockets analysis
    if cnc_analysis['deep_pockets'] > 1:
        cnc_recommendations.append("❌ **Deep pockets detected** - Deep pockets require special tooling and may increase machining time")
    elif cnc_analysis['deep_pockets'] > 0:
        cnc_recommendations.append("⚠️ **Deep pockets present** - Consider pocket depth optimization")
    
    # Undercuts analysis
    if cnc_analysis['undercuts'] > 0:
        cnc_recommendations.append("❌ **Undercuts detected** - Undercuts require special tooling or multi-axis machining")
    
    # Holes and threads analysis
    if cnc_analysis['holes'] > 10:
        cnc_recommendations.append("⚠️ **High number of holes** - Consider using drilling templates or jigs for efficiency")
    elif cnc_analysis['holes'] > 5:
        cnc_recommendations.append("ℹ️ **Multiple holes** - Ensure consistent hole sizes for tool efficiency")
    
    if cnc_analysis['threads'] > 5:
        cnc_recommendations.append("⚠️ **High number of threads** - Consider using standard thread sizes for cost efficiency")
    
    # Add CNC recommendations to the result
    if cnc_recommendations:
        enhanced_result['cnc_recommendations'] = cnc_recommendations
        enhanced_result['recommendations'].extend(cnc_recommendations)
    
    return enhanced_result

def display_cnc_milling_dfm_analysis(dfm_result: Dict, cnc_analysis: Dict):
    """Display CNC milling specific DFM analysis results"""
    st.subheader(f"🔍 CNC Milling DFM Analysis Results")
    
    # Overall grade and cost
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("DFM Grade", dfm_result['dfm_grade'])
    
    with col2:
        st.metric("Cost Multiplier", f"{dfm_result['cost_multiplier']:.2f}x")
    
    with col3:
        st.metric("Estimated Cost", f"₹{dfm_result['estimated_cost']:.2f}")
    
    # CNC Milling Feature Analysis
    st.subheader("🔧 CNC Milling Feature Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**📊 Geometric Features:**")
        
        # Internal corners with visual indicator
        if cnc_analysis['internal_corners'] > 5:
            st.error(f"❌ Internal Corners: {cnc_analysis['internal_corners']} (Too many)")
        elif cnc_analysis['internal_corners'] > 2:
            st.warning(f"⚠️ Internal Corners: {cnc_analysis['internal_corners']} (Moderate)")
        else:
            st.success(f"✅ Internal Corners: {cnc_analysis['internal_corners']} (Good)")
        
        # Thin walls with visual indicator
        if cnc_analysis['thin_walls'] > 2:
            st.error(f"❌ Thin Walls: {cnc_analysis['thin_walls']} (Too many)")
        elif cnc_analysis['thin_walls'] > 0:
            st.warning(f"⚠️ Thin Walls: {cnc_analysis['thin_walls']} (Present)")
        else:
            st.success(f"✅ Thin Walls: {cnc_analysis['thin_walls']} (None)")
        
        # Deep pockets with visual indicator
        if cnc_analysis['deep_pockets'] > 1:
            st.error(f"❌ Deep Pockets: {cnc_analysis['deep_pockets']} (Too deep)")
        elif cnc_analysis['deep_pockets'] > 0:
            st.warning(f"⚠️ Deep Pockets: {cnc_analysis['deep_pockets']} (Present)")
        else:
            st.success(f"✅ Deep Pockets: {cnc_analysis['deep_pockets']} (None)")
        
        # Undercuts with visual indicator
        if cnc_analysis['undercuts'] > 0:
            st.error(f"❌ Undercuts: {cnc_analysis['undercuts']} (Requires special tooling)")
        else:
            st.success(f"✅ Undercuts: {cnc_analysis['undercuts']} (None)")
    
    with col2:
        st.markdown("**🔩 Fastening Features:**")
        
        # Holes
        if cnc_analysis['holes'] > 10:
            st.warning(f"⚠️ Holes: {cnc_analysis['holes']} (Many)")
        elif cnc_analysis['holes'] > 5:
            st.info(f"ℹ️ Holes: {cnc_analysis['holes']} (Moderate)")
        else:
            st.success(f"✅ Holes: {cnc_analysis['holes']} (Few)")
        
        # Threads
        if cnc_analysis['threads'] > 5:
            st.warning(f"⚠️ Threads: {cnc_analysis['threads']} (Many)")
        elif cnc_analysis['threads'] > 2:
            st.info(f"ℹ️ Threads: {cnc_analysis['threads']} (Moderate)")
        else:
            st.success(f"✅ Threads: {cnc_analysis['threads']} (Few)")
        
        # Counterbores
        st.info(f"ℹ️ Counterbores: {cnc_analysis['counterbores']}")
        
        # Chamfers
        st.info(f"ℹ️ Chamfers: {cnc_analysis['chamfers']}")
    
    # Cost savings potential
    if 'cost_savings' in dfm_result:
        st.subheader("💰 Cost Optimization Potential")
        
        savings = dfm_result['cost_savings']
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Current Cost", f"₹{savings['current_cost']:.2f}")
        
        with col2:
            st.metric("Optimized Cost", f"₹{savings['optimized_cost']:.2f}")
        
        with col3:
            st.metric("Potential Savings", f"₹{savings['potential_savings']:.2f}")
        
        with col4:
            st.metric("Savings %", f"{savings['savings_percentage']:.1f}%")
    
    # CNC Milling Specific Recommendations
    st.subheader("💡 CNC Milling Recommendations")
    
    if 'cnc_recommendations' in dfm_result:
        for i, recommendation in enumerate(dfm_result['cnc_recommendations'], 1):
            st.markdown(f"{i}. {recommendation}")
    
    # General DFM recommendations
    general_recommendations = [rec for rec in dfm_result['recommendations'] 
                             if rec not in dfm_result.get('cnc_recommendations', [])]
    
    if general_recommendations:
        st.subheader("📋 General DFM Recommendations")
        for i, recommendation in enumerate(general_recommendations, 1):
            st.markdown(f"{i}. {recommendation}")
    
    # Visual indicators
    st.subheader("📈 DFM Score Visualization")
    
    total_score = dfm_result['total_score']
    max_score = 5.0
    
    # Create a progress bar for the overall score
    score_percentage = (total_score / max_score) * 100
    st.progress(score_percentage / 100)
    st.caption(f"Overall DFM Score: {total_score:.2f}/5.0 ({score_percentage:.1f}%)")
    
    # Color-coded score interpretation
    if total_score <= 1.5:
        st.success("🎉 Excellent design for CNC milling! This design is very cost-effective to produce.")
    elif total_score <= 2.0:
        st.info("✅ Good design for CNC milling. Minor optimizations could reduce costs further.")
    elif total_score <= 2.5:
        st.warning("⚠️ Fair design for CNC milling. Consider the recommendations above to reduce costs.")
    elif total_score <= 3.0:
        st.error("❌ Poor design for CNC milling. Significant cost savings possible with redesign.")
    else:
        st.error("🚨 Very poor design for CNC milling. Major redesign recommended for cost optimization.")

def enhance_dfm_with_stp_data(dfm_result: Dict, stp_data: Dict, process_type: str) -> Dict:
    """Enhance DFM analysis with STP file data"""
    enhanced_result = dfm_result.copy()
    
    # Add STP-specific recommendations
    stp_recommendations = []
    
    if stp_data.get('geometry_analysis'):
        geo = stp_data['geometry_analysis']
        complexity_score = geo.get('complexity_score', 1.5)
        surface_area = geo.get('surface_area_mm2', 0)
        volume = stp_data.get('volume', {}).get('volume_cm3', 0)
        
        # Volume-based recommendations
        if volume > 1000:  # Large parts
            stp_recommendations.append("Large volume detected - consider material optimization and efficient machining strategies")
        elif volume < 10:  # Small parts
            stp_recommendations.append("Small volume detected - consider batch processing for cost efficiency")
        
        # Surface area to volume ratio
        if surface_area > 0 and volume > 0:
            sa_vol_ratio = surface_area / (volume * 1000)  # Convert cm³ to mm³
            if sa_vol_ratio > 10:
                stp_recommendations.append("High surface area to volume ratio - surface finish costs may be significant")
        
        # Complexity-based recommendations
        if complexity_score > 3.0:
            stp_recommendations.append("High geometric complexity detected - consider design simplification for cost reduction")
        elif complexity_score < 1.2:
            stp_recommendations.append("Low complexity geometry - standard manufacturing processes should be cost-effective")
        
        # Process-specific STP recommendations
        if process_type == 'cnc_milling':
            if geo.get('face_analysis'):
                faces = geo['face_analysis']
                total_faces = faces.get('total_faces', 0)
                if total_faces > 20:
                    stp_recommendations.append("High face count detected - consider tool path optimization and setup time")
        
        elif process_type == '3d_printing':
            if volume > 500:
                stp_recommendations.append("Large volume for 3D printing - consider infill optimization and support structure placement")
        
        elif process_type in ['laser_cutting', 'water_jet']:
            if stp_data.get('dimensions'):
                dims = stp_data['dimensions']
                width = dims.get('width_mm', 0)
                height = dims.get('height_mm', 0)
                if width > 1000 or height > 1000:
                    stp_recommendations.append("Large dimensions detected - consider material sheet optimization and nesting")
    
    # Add STP recommendations to the result
    if stp_recommendations:
        enhanced_result['stp_recommendations'] = stp_recommendations
        enhanced_result['recommendations'].extend(stp_recommendations)
    
    return enhanced_result

def display_dfm_analysis(dfm_result: Dict):
    """Display DFM analysis results in Streamlit"""
    st.subheader(f"🔍 DFM Analysis: {dfm_result['process_name']}")
    
    # Overall grade and cost
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("DFM Grade", dfm_result['dfm_grade'])
    
    with col2:
        st.metric("Cost Multiplier", f"{dfm_result['cost_multiplier']:.2f}x")
    
    with col3:
        st.metric("Estimated Cost", f"₹{dfm_result['estimated_cost']:.2f}")
    
    # Complexity breakdown
    st.subheader("📊 Complexity Analysis")
    
    complexity_data = []
    for factor, data in dfm_result['complexity_scores'].items():
        complexity_data.append({
            'Factor': factor.replace('_', ' ').title(),
            'Value': data['value'].replace('_', ' ').title(),
            'Score': f"{data['score']:.1f}",
            'Weight': f"{data['weight']:.1f}",
            'Weighted Score': f"{data['weighted_score']:.2f}",
            'Description': data['description']
        })
    
    complexity_df = pd.DataFrame(complexity_data)
    st.dataframe(complexity_df, use_container_width=True)
    
    # Cost savings potential
    if 'cost_savings' in dfm_result:
        st.subheader("💰 Cost Optimization Potential")
        
        savings = dfm_result['cost_savings']
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Current Cost", f"₹{savings['current_cost']:.2f}")
        
        with col2:
            st.metric("Optimized Cost", f"₹{savings['optimized_cost']:.2f}")
        
        with col3:
            st.metric("Potential Savings", f"₹{savings['potential_savings']:.2f}")
        
        with col4:
            st.metric("Savings %", f"{savings['savings_percentage']:.1f}%")
    
    # Recommendations
    st.subheader("💡 Design Recommendations")
    
    # Show STP-specific recommendations first if available
    if 'stp_recommendations' in dfm_result:
        st.markdown("**🔍 STP File Analysis Recommendations:**")
        for i, recommendation in enumerate(dfm_result['stp_recommendations'], 1):
            st.markdown(f"{i}. {recommendation}")
        
        st.markdown("**📋 General DFM Recommendations:**")
        general_recommendations = [rec for rec in dfm_result['recommendations'] if rec not in dfm_result['stp_recommendations']]
        for i, recommendation in enumerate(general_recommendations, 1):
            st.markdown(f"{i}. {recommendation}")
    else:
        for i, recommendation in enumerate(dfm_result['recommendations'], 1):
            st.markdown(f"{i}. {recommendation}")
    
    # Visual indicators
    st.subheader("📈 DFM Score Visualization")
    
    total_score = dfm_result['total_score']
    max_score = 5.0
    
    # Create a progress bar for the overall score
    score_percentage = (total_score / max_score) * 100
    st.progress(score_percentage / 100)
    st.caption(f"Overall DFM Score: {total_score:.2f}/5.0 ({score_percentage:.1f}%)")
    
    # Color-coded score interpretation
    if total_score <= 1.5:
        st.success("🎉 Excellent design for manufacturing! This design is very cost-effective to produce.")
    elif total_score <= 2.0:
        st.info("✅ Good design for manufacturing. Minor optimizations could reduce costs further.")
    elif total_score <= 2.5:
        st.warning("⚠️ Fair design for manufacturing. Consider the recommendations above to reduce costs.")
    elif total_score <= 3.0:
        st.error("❌ Poor design for manufacturing. Significant cost savings possible with redesign.")
    else:
        st.error("🚨 Very poor design for manufacturing. Major redesign recommended for cost optimization.")

def dfm_analysis_form():
    """Streamlit form for CNC Milling DFM analysis with STP file support"""
    st.markdown('<div class="process-card">', unsafe_allow_html=True)
    
    st.subheader("🔍 CNC Milling Design for Manufacturing (DFM) Analysis")
    st.markdown("Analyze your design for CNC milling manufacturability and get optimization recommendations")
    
    # STP File Upload Section
    st.subheader("📁 STP File Upload (Required)")
    uploaded_stp = st.file_uploader(
        "Upload STP file for CNC milling analysis",
        type=['stp', 'step'],
        help="Upload a STP file to analyze CNC milling manufacturability"
    )
    
    # Process STP file if uploaded
    stp_data = None
    if uploaded_stp is not None:
        with st.spinner("Processing STP file for CNC milling analysis..."):
            try:
                from stp_processor import process_stp_file
                stp_data = process_stp_file(uploaded_stp)
            except Exception as e:
                st.error(f"Error processing STP file: {str(e)}")
                stp_data = None
        
        if stp_data and stp_data['success']:
            st.success(f"✅ Successfully processed: {uploaded_stp.name}")
            st.info("💡 **CNC milling analysis will be performed automatically**")
    
    # Fixed process type for CNC milling
    process_type = "cnc_milling"
    
    # CNC Milling Specific Analysis Section
    if stp_data and stp_data['success']:
        st.subheader("🔧 CNC Milling Manufacturability Analysis")
        
        # Analyze CNC milling specific features
        cnc_analysis = analyze_cnc_milling_features(stp_data)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**📊 Geometric Features:**")
            st.metric("Internal Corners", cnc_analysis['internal_corners'])
            st.metric("Thin Walls", cnc_analysis['thin_walls'])
            st.metric("Deep Pockets", cnc_analysis['deep_pockets'])
            st.metric("Undercuts", cnc_analysis['undercuts'])
        
        with col2:
            st.markdown("**🔩 Fastening Features:**")
            st.metric("Holes", cnc_analysis['holes'])
            st.metric("Threads", cnc_analysis['threads'])
            st.metric("Counterbores", cnc_analysis['counterbores'])
            st.metric("Chamfers", cnc_analysis['chamfers'])
    else:
        st.warning("⚠️ Please upload an STP file to perform CNC milling analysis")
        return
    
    # Display STP analysis results if available
    if stp_data and stp_data['success']:
        st.subheader("📊 STP File Analysis Results")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if stp_data.get('dimensions'):
                dims = stp_data['dimensions']
                st.metric("Width", f"{dims.get('width_mm', 0):.2f} mm")
                st.metric("Height", f"{dims.get('height_mm', 0):.2f} mm")
                st.metric("Depth", f"{dims.get('depth_mm', 0):.2f} mm")
            
            if stp_data.get('volume'):
                vol = stp_data['volume']
                st.metric("Volume", f"{vol.get('volume_cm3', 0):.2f} cm³")
        
        with col2:
            if stp_data.get('geometry_analysis'):
                geo = stp_data['geometry_analysis']
                st.metric("Complexity Score", f"{geo.get('complexity_score', 0):.2f}")
                st.metric("Surface Area", f"{geo.get('surface_area_mm2', 0):.0f} mm²")
                
                if geo.get('face_analysis'):
                    faces = geo['face_analysis']
                    st.metric("Total Faces", faces.get('total_faces', 0))
                    st.metric("Planar Faces", faces.get('planar_faces', 0))
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    if st.button("🔍 Analyze CNC Milling Design", type="primary"):
        # Perform CNC milling specific analysis
        try:
            # Create DFM analyzer
            analyzer = DFMAnalyzer()
            
            # Auto-determine design parameters from STP analysis
            design_params = auto_determine_cnc_parameters(stp_data)
            
            # Perform analysis
            dfm_result = analyzer.analyze_design(process_type, design_params)
            
            # Add CNC milling specific analysis
            dfm_result = enhance_cnc_milling_analysis(dfm_result, stp_data, cnc_analysis)
            
            display_cnc_milling_dfm_analysis(dfm_result, cnc_analysis)
            
        except Exception as e:
            st.error(f"Error performing CNC milling analysis: {str(e)}")

# Example usage and testing
if __name__ == "__main__":
    # Test the DFM analyzer
    analyzer = DFMAnalyzer()
    
    # Test design parameters
    test_params = {
        'complexity': 'moderate',
        'tolerance': 'standard',
        'surface_finish': 'smooth',
        'material_difficulty': 'easy'
    }
    
    # Test analysis
    result = analyzer.analyze_design('cnc_milling', test_params)
    print("DFM Analysis Result:")
    print(json.dumps(result, indent=2)) 