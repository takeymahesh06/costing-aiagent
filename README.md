# Manufacturing Cost Calculator AI Agent

An intelligent AI-powered cost estimation system for various manufacturing processes, with enhanced CNC milling cost calculation using STP file analysis and machine learning.

## 🚀 Features

### Core Manufacturing Processes
- **Laser Cutting** - Based on Mukund CSV data structure with DXF file support
- **Water Jet Cutting** - Precision cutting cost estimation
- **CNC Milling** - **Enhanced with STP file analysis and ML prediction**
- **CNC Turning** - Lathe operations cost calculation
- **3D Printing** - Volume-based cost calculation with STP file support
- **Sheet Metal Fabrication** - Bending, cutting, and assembly costs
- **Welding** - Various welding processes cost estimation
- **Powder Coating** - Surface finishing cost calculation
- **Anodizing** - Aluminum surface treatment cost estimation
- **Material Cost Calculator** - **Comprehensive material cost calculation with custom inputs**

### 🔬 Enhanced CNC Milling Features

#### STP File Analysis
- **Automatic Geometry Extraction** - Upload STP files to auto-extract:
  - Volume and surface area
  - Bounding box dimensions
  - Face analysis (planar, cylindrical, conical, spherical)
  - Edge analysis (straight vs curved edges)
  - Geometric complexity assessment

#### Machine Learning Cost Prediction
- **ML-based Cost Estimation** - Uses Random Forest regression to predict costs based on:
  - Volume (cm³)
  - Surface area (mm²)
  - Geometric complexity score
  - Material hardness (HRC)
  - Tolerance level (mm)

#### Advanced Cost Factors
- **Material Properties** - Density and hardness-based calculations
- **Geometric Complexity** - Automatic complexity scoring (simple to very complex)
- **Tolerance Levels** - Precision-based cost adjustments
- **CNC Machine Types** - 3-axis, 4-axis, 5-axis multipliers
- **Operation Types** - Face milling, end milling, drilling, tapping, complex 3D
- **Additional Services** - Setup, finishing, inspection costs

### 💰 Material Cost Calculator Features

#### Raw Material Cost Analysis
- **Material Type Selection** - Steel, Aluminum, Stainless Steel, Copper, Brass, Plastic, Wood, Stone, Glass, Composite, Titanium
- **Automatic Density Calculation** - Material-specific density values for accurate weight calculation
- **Volume and Weight Calculation** - Automatic calculation from dimensions
- **STP File Support** - Upload STP files to auto-extract dimensions and volume

#### Material Cost Inputs
- **Custom Material Cost** - Override default material costs with custom rates
- **Real-time Cost Updates** - Live cost calculation as parameters change
- **Pure Material Cost** - Focused on raw material costs only (no processing costs)
- **Simplified Cost Breakdown** - Shows only material cost (no labor, machine, setup, or additional costs)
- **Minimum Value Protection** - Prevents Streamlit errors from very small dimensions

### 🔍 Design for Manufacturing (DFM) Analysis Features

#### Comprehensive Design Analysis
- **Geometric Complexity Assessment** - Simple, Moderate, Complex, Very Complex
- **Tolerance Requirements Analysis** - Standard, Tight, Precision, Ultra-Precision
- **Surface Finish Evaluation** - As-machined, Smooth, Fine, Mirror finish
- **Material Difficulty Assessment** - Easy, Moderate, Hard, Exotic materials

#### Manufacturing Process Support
- **CNC Milling** - Optimized for milling operations and tool considerations
- **CNC Turning** - Focused on rotational symmetry and standard diameters
- **3D Printing** - Considers overhangs, support structures, and layer height
- **Laser Cutting** - Optimized for cutting path length and material nesting
- **Water Jet Cutting** - Considers cutting time and kerf width

#### Cost Optimization Features
- **DFM Grade System** - A+ to F grading with detailed explanations
- **Cost Savings Calculation** - Potential savings from design optimization
- **Process Comparison** - Compare different manufacturing methods for the same design
- **Design Recommendations** - Specific suggestions for cost reduction
- **Visual Score Indicators** - Progress bars and color-coded feedback

#### STP File Integration
- **Automatic Parameter Extraction** - Upload STP files to auto-extract design parameters
- **Geometric Complexity Assessment** - Automatic complexity scoring from 3D geometry
- **Surface Finish Estimation** - Face analysis to determine surface finish requirements
- **STP-Specific Recommendations** - Geometry-based optimization suggestions
- **Enhanced Cost Analysis** - Volume and surface area considerations
- **Process-Specific Insights** - Tailored recommendations for each manufacturing method

## 🛠️ Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Key Dependencies
- **Streamlit** - Web application framework
- **PythonOCC** - Advanced 3D geometry analysis (optional)
- **Trimesh** - Basic 3D mesh processing
- **Scikit-learn** - Machine learning for cost prediction
- **Pandas & NumPy** - Data processing
- **Plotly** - Interactive visualizations

## 🚀 Usage

### Start the Application
```bash
streamlit run app.py
```

### Enhanced CNC Milling Workflow

1. **Select CNC Milling** from the process dropdown
2. **Upload STP File** (optional but recommended for best results)
3. **Review Auto-extracted Data**:
   - Volume and dimensions
   - Geometric complexity analysis
   - Face and edge analysis
4. **Configure Parameters**:
   - Material type and properties
   - CNC machine type (3/4/5-axis)
   - Operation type
   - Tolerance level
   - Additional services
5. **Calculate Cost** - Get detailed breakdown with ML prediction

### Material Cost Calculator Workflow

1. **Select Material Cost Calculator** from the process dropdown
2. **Upload STP File** (optional) to auto-extract dimensions
3. **Configure Material Parameters**:
   - Material type selection
   - Dimensions (length, width, height)
   - Quantity
   - Custom material cost (optional)
4. **Get Raw Material Cost Calculation** with real-time updates
5. **View Material Cost Breakdown** (material cost only)

### DFM Analysis Workflow

1. **Select DFM Analysis** from the process dropdown
2. **Upload STP File** (optional but recommended) to auto-extract design parameters
3. **Choose Manufacturing Process** - CNC Milling, CNC Turning, 3D Printing, Laser Cutting, Water Jet
4. **Review Auto-Extracted Parameters**:
   - Geometric complexity (auto-determined from STP analysis)
   - Tolerance requirements (estimated from complexity)
   - Surface finish (calculated from face analysis)
   - Material difficulty (user input)
5. **Analyze Design** - Get comprehensive DFM assessment with STP insights
6. **Review Enhanced Results**:
   - DFM grade (A+ to F) with detailed breakdown
   - STP-specific recommendations based on geometry
   - Cost optimization potential and savings
   - Process comparison across different manufacturing methods
   - Geometry-based design recommendations

### STP File Requirements
- **Format**: STEP (.stp, .step) files
- **Geometry**: Solid models (not surfaces)
- **Size**: Reasonable file size (< 50MB recommended)
- **Complexity**: Supports complex geometries with automatic analysis
- **Units**: Automatic detection and conversion supported
  - **Meters (m)** → Converted to millimeters
  - **Centimeters (cm)** → Converted to millimeters  
  - **Inches (in)** → Converted to millimeters
  - **Millimeters (mm)** → No conversion needed

## 📊 Cost Calculation Methodology

### Enhanced CNC Milling Cost Formula
```
Total Cost = Material Cost + Labor Cost + Machine Cost + Setup Cost + Additional Costs

Where:
- Material Cost = Weight × Material Price per kg
- Labor Cost = Machining Time × Labor Rate × Complexity Factor
- Machine Cost = Machining Time × Machine Rate × CNC Type Factor
- Setup Cost = Base Setup × Complexity Multiplier
- Additional Costs = Finishing + Inspection + Other Services
```

### ML Prediction Features
- **Input Features**: Volume, surface area, complexity, hardness, tolerance
- **Model**: Random Forest Regressor (100 trees)
- **Training Data**: Synthetic data based on industry standards
- **Output**: Cost prediction in Rupees (₹)

### Complexity Assessment
- **Simple**: Basic geometric shapes, planar faces
- **Moderate**: Some curved surfaces, moderate feature count
- **Complex**: Multiple curved surfaces, high feature count
- **Very Complex**: Organic shapes, intricate details

## 🧪 Testing

### Run Basic Tests
```bash
python test_app.py
```

### Run Enhanced CNC Tests
```bash
python test_cnc_milling.py
```

### Test Coverage
- ✅ Import validation
- ✅ Material property calculations
- ✅ Machining time estimation
- ✅ ML cost prediction
- ✅ Enhanced cost calculation
- ✅ STP file processing (when PythonOCC available)
- ✅ Material cost calculation
- ✅ Custom material cost functionality
- ✅ Complete cost breakdown

## 📁 Project Structure

```
costing-ai-agent/
├── app.py                 # Main Streamlit application
├── stp_processor.py       # Enhanced STP file processing
├── dxf_processor.py       # DXF file processing
├── config.py             # Configuration settings
├── requirements.txt      # Python dependencies
├── test_app.py          # Basic application tests
├── test_cnc_milling.py  # Enhanced CNC milling tests
├── test_material_calculator.py  # Material cost calculator tests
├── data/                # Data files and ML models
│   ├── materials.json   # Material properties
│   ├── cnc_cost_model.pkl    # Trained ML model
│   └── cnc_cost_scaler.pkl   # Feature scaler
└── docs/                # Documentation
```

## 🔧 Configuration

### Material Properties
Edit `data/materials.json` to customize:
- Material densities
- Hardness values
- Cost per kg
- Processing parameters

### ML Model Training
The system automatically trains a new ML model if none exists:
- **Training Data**: 1000 synthetic samples
- **Features**: Volume, surface area, complexity, hardness, tolerance
- **Model**: Random Forest with 100 estimators
- **Validation**: 20% test split

## 🌟 Advanced Features

### PythonOCC Integration
When PythonOCC is available, the system provides:
- **Advanced Geometry Analysis**: Face type detection, edge analysis
- **Bounding Box Calculation**: Precise dimension extraction
- **Complexity Scoring**: Automated geometric complexity assessment
- **Feature Detection**: Hole, pocket, slot detection (basic)

### Fallback Mode
If PythonOCC is not available:
- **Basic Analysis**: Uses Trimesh for volume and dimension extraction
- **Simplified Complexity**: Basic complexity estimation
- **Standard Cost Calculation**: Traditional formula-based costing

## 💡 Best Practices

### For Accurate Cost Estimation
1. **Use STP Files**: Upload actual CAD files for precise analysis
2. **Select Correct Material**: Choose appropriate material type and grade
3. **Specify Tolerances**: Accurate tolerance levels affect cost significantly
4. **Include All Services**: Setup, finishing, and inspection costs
5. **Review ML Predictions**: Compare ML predictions with calculated costs

### For STP File Preparation
1. **Export as STEP**: Use STEP format (.stp, .step)
2. **Solid Models**: Ensure geometry is solid, not surface
3. **Clean Geometry**: Remove unnecessary features
4. **Reasonable Size**: Keep file size manageable
5. **Proper Units**: Ensure correct unit system (mm recommended)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For issues and questions:
1. Check the test scripts for common problems
2. Verify all dependencies are installed
3. Ensure STP files are in correct format
4. Review the configuration settings

## 🔮 Future Enhancements

- **Real-time Cost Updates**: Live cost calculation as parameters change
- **Advanced Feature Detection**: More sophisticated machining feature recognition
- **Multi-material Support**: Composite material cost calculation
- **Batch Processing**: Multiple file upload and processing
- **Cost History**: Track and compare cost estimates over time
- **Export Functionality**: PDF reports and cost breakdowns
