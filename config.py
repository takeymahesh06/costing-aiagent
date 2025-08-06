"""
Configuration file for Manufacturing Cost Calculator AI Agent
"""

# Application Settings
APP_NAME = "Manufacturing Cost Calculator AI Agent"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "AI-powered cost estimation for manufacturing processes"

# Page Configuration
PAGE_CONFIG = {
    "page_title": APP_NAME,
    "page_icon": "🏭",
    "layout": "wide",
    "initial_sidebar_state": "expanded"
}

# Supported Manufacturing Processes
MANUFACTURING_PROCESSES = [
    "Laser Cutting",
    "Water Jet Cutting", 
    "CNC Milling",
    "CNC Turning",
    "3D Printing",
    "Sheet Metal Fabrication",
    "Welding",
    "Powder Coating",
    "Anodizing"
]

# Material Types by Process
MATERIALS_BY_PROCESS = {
    "Laser Cutting": ["Steel", "Aluminum", "Stainless Steel", "Copper", "Brass", "Plastic", "Wood", "Other"],
    "Water Jet Cutting": ["Steel", "Aluminum", "Stainless Steel", "Copper", "Brass", "Plastic", "Wood", "Stone", "Glass", "Other"],
    "CNC Milling": ["Steel", "Aluminum", "Stainless Steel", "Copper", "Brass", "Plastic", "Wood", "Composite", "Other"],
    "CNC Turning": ["Steel", "Aluminum", "Stainless Steel", "Copper", "Brass", "Plastic", "Other"],
    "3D Printing": ["PLA", "ABS", "PETG", "TPU", "Resin", "Metal Powder", "Carbon Fiber", "Other"],
    "Sheet Metal Fabrication": ["Steel", "Aluminum", "Stainless Steel", "Copper", "Brass", "Galvanized Steel", "Other"],
    "Welding": ["Steel", "Aluminum", "Stainless Steel", "Copper", "Brass", "Other"],
    "Powder Coating": ["Steel", "Aluminum", "Stainless Steel", "Other"],
    "Anodizing": ["Aluminum", "Titanium", "Magnesium", "Other"]
}

# Material Grade Options
MATERIAL_GRADES = ["Standard", "Premium", "High-Performance"]

# Cost Calculation Constants
BASE_MATERIAL_COSTS = {
    "Steel": 0.001,
    "Aluminum": 0.002,
    "Stainless Steel": 0.003,
    "Copper": 0.004,
    "Brass": 0.003,
    "Plastic": 0.0005,
    "Wood": 0.0003,
    "Stone": 0.006,
    "Glass": 0.005,
    "Composite": 0.004,
    "PLA": 0.0008,
    "ABS": 0.001,
    "PETG": 0.0012,
    "TPU": 0.0015,
    "Resin": 0.002,
    "Metal Powder": 0.008,
    "Carbon Fiber": 0.012,
    "Galvanized Steel": 0.0015,
    "Titanium": 0.015,
    "Magnesium": 0.008
}

# Labor Cost Multipliers (per mm² or mm³)
LABOR_COST_MULTIPLIERS = {
    "Laser Cutting": 0.05,
    "Water Jet Cutting": 0.08,
    "CNC Milling": 0.1,
    "CNC Turning": 0.06,
    "3D Printing": 0.02,
    "Sheet Metal Fabrication": 0.04,
    "Welding": 0.1,
    "Powder Coating": 0.02,
    "Anodizing": 0.015
}

# Machine Cost Multipliers (per mm² or mm³)
MACHINE_COST_MULTIPLIERS = {
    "Laser Cutting": 0.03,
    "Water Jet Cutting": 0.06,
    "CNC Milling": 0.08,
    "CNC Turning": 0.05,
    "3D Printing": 0.015,
    "Sheet Metal Fabrication": 0.03,
    "Welding": 0.05,
    "Powder Coating": 0.015,
    "Anodizing": 0.012
}

# Setup Costs by Process
SETUP_COSTS = {
    "Laser Cutting": 50,
    "Water Jet Cutting": 75,
    "CNC Milling": 100,
    "CNC Turning": 80,
    "3D Printing": 20,
    "Sheet Metal Fabrication": 60,
    "Welding": 40,
    "Powder Coating": 30,
    "Anodizing": 25
}

# Additional Costs by Process
ADDITIONAL_COSTS = {
    "Laser Cutting": 20,
    "Water Jet Cutting": 25,
    "CNC Milling": 30,
    "CNC Turning": 20,
    "3D Printing": 15,
    "Sheet Metal Fabrication": 25,
    "Welding": 30,
    "Powder Coating": 20,
    "Anodizing": 15
}

# Time Estimation Multipliers (hours per mm² or mm³)
TIME_MULTIPLIERS = {
    "Laser Cutting": 1/1000,
    "Water Jet Cutting": 1/800,
    "CNC Milling": 1/500,
    "CNC Turning": 1/600,
    "3D Printing": 1/200,
    "Sheet Metal Fabrication": 1/1200,
    "Welding": 1/100,
    "Powder Coating": 1/5000,
    "Anodizing": 1/4000
}

# Process-Specific Options
LASER_TYPES = ["CO2 Laser", "Fiber Laser", "Nd:YAG Laser"]
WATER_JET_TYPES = ["Pure Water", "Abrasive Water Jet"]
CNC_TYPES = ["3-Axis", "4-Axis", "5-Axis"]
LATHE_TYPES = ["2-Axis", "3-Axis", "Multi-Axis"]
PRINTER_TYPES = ["FDM", "SLA", "SLS", "DLP", "Metal 3D Printing"]
WELDING_TYPES = ["MIG", "TIG", "Stick", "Flux Core", "Laser Welding"]
COATING_TYPES = ["Standard", "Textured", "Metallic", "Clear", "Anti-Corrosive"]
ANODIZING_TYPES = ["Type I (Chromic)", "Type II (Sulfuric)", "Type III (Hardcoat)", "Color Anodizing"]

# UI Configuration
UI_CONFIG = {
    "main_header_color": "#1f77b4",
    "process_card_bg": "#f0f2f6",
    "cost_display_bg": "#e8f4fd",
    "border_color": "#1f77b4"
}

# Validation Limits
VALIDATION_LIMITS = {
    "min_thickness": 0.1,
    "max_thickness": 200.0,
    "min_dimension": 1.0,
    "max_dimension": 5000.0,
    "min_quantity": 1,
    "max_quantity": 10000
}

# Currency and Units
CURRENCY = "USD"
DISTANCE_UNIT = "mm"
AREA_UNIT = "mm²"
VOLUME_UNIT = "mm³"
TIME_UNIT = "hours" 