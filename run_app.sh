#!/bin/bash

# Manufacturing Cost Calculator AI Agent - Startup Script

echo "🏭 Manufacturing Cost Calculator AI Agent"
echo "=========================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Run tests
echo "🧪 Running tests..."
python test_app.py

# Start the application
echo "🚀 Starting Manufacturing Cost Calculator AI Agent..."
echo "🌐 The application will open in your default browser at http://localhost:8501"
echo "📱 You can also access it on your mobile device using the network URL shown below"
echo ""
echo "Press Ctrl+C to stop the application"
echo ""

streamlit run app.py 