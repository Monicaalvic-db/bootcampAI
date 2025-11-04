#!/bin/bash

# Excuse Email Draft Tool - Quick Start Script
# This script helps you set up and run the application locally

echo "=========================================="
echo "Excuse Email Draft Tool - Quick Start"
echo "=========================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python 3 is not installed"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

echo "✓ Python found: $(python3 --version)"

# Check if .env file exists
if [ ! -f .env ]; then
    echo ""
    echo "⚠️  No .env file found!"
    echo ""
    echo "Creating .env from .env.example..."
    cp .env.example .env
    echo ""
    echo "📝 Please edit .env file and add your Databricks credentials:"
    echo "   - DATABRICKS_API_TOKEN=your_token_here"
    echo "   - DATABRICKS_ENDPOINT_URL=your_endpoint_url"
    echo ""
    echo "Then run this script again."
    exit 1
fi

echo "✓ .env file found"

# Check if dependencies are installed
echo ""
echo "Checking Python dependencies..."

if ! python3 -c "import fastapi" 2>/dev/null; then
    echo "Installing dependencies from requirements.txt..."
    pip3 install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "❌ Error installing dependencies"
        exit 1
    fi
else
    echo "✓ Dependencies already installed"
fi

echo ""
echo "=========================================="
echo "Starting Excuse Email Draft Tool..."
echo "=========================================="
echo ""
echo "🚀 Server will start on: http://localhost:8000"
echo "📱 Open this URL in your browser"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    echo "✓ Activating virtual environment..."
    source venv/bin/activate
fi

# Start the server
python3 -m uvicorn src.app:app --host 0.0.0.0 --port 8000 --reload

