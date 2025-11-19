#!/bin/bash

# Stock Analysis Dashboard Launcher
# This script sets up and runs the Streamlit application

echo "📈 Stock Analysis Dashboard"
echo "============================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed. Please install pip."
    exit 1
fi

echo "✅ Python found: $(python3 --version)"
echo ""

# Install dependencies
echo "📦 Installing dependencies..."
pip3 install -q -r requirements.txt

if [ $? -ne 0 ]; then
    echo "❌ Failed to install dependencies"
    exit 1
fi

echo "✅ Dependencies installed"
echo ""

# Run the Streamlit app
echo "🚀 Starting Stock Analysis Dashboard..."
echo "📌 The app will open in your browser at http://localhost:8501"
echo ""
echo "⚠️  DISCLAIMER: This is an educational tool only - NOT financial advice!"
echo ""

streamlit run app.py
