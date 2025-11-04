#!/bin/bash

# Excuse Email Draft Tool - Start on Port 8001 (Alternative Port)
cd "$(dirname "$0")"

echo "=========================================="
echo "Excuse Email Draft Tool - Port 8001"
echo "=========================================="
echo ""

# Activate virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate
    echo "✓ Virtual environment activated"
else
    echo "⚠️  Virtual environment not found!"
    echo "Run: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found!"
    echo "Creating from .env.example..."
    cp .env.example .env
    echo ""
    echo "📝 Please edit .env and add your Databricks credentials, then run this script again."
    exit 1
fi

echo ""
echo "=========================================="
echo "🚀 Server starting on: http://localhost:8001"
echo "=========================================="
echo ""
echo "📱 Open this URL in your browser"
echo "Press Ctrl+C to stop"
echo ""

# Start the server on port 8001
python3 -m uvicorn src.app:app --host 0.0.0.0 --port 8001 --reload

