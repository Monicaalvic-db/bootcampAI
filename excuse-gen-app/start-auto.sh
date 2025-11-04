#!/bin/bash

# Excuse Email Draft Tool - Auto-detect available port
cd "$(dirname "$0")"

echo "=========================================="
echo "Excuse Email Draft Tool - Auto Port"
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

# Try to find an available port
PORT=8000
for p in 8000 8001 8002 8003 8080 8081; do
    if ! lsof -ti:$p > /dev/null 2>&1; then
        PORT=$p
        break
    fi
done

echo ""
echo "=========================================="
echo "🚀 Server starting on: http://localhost:$PORT"
echo "=========================================="
echo ""
echo "📱 Open this URL in your browser"
echo "Press Ctrl+C to stop"
echo ""

# Start the server on available port
python3 -m uvicorn src.app:app --host 0.0.0.0 --port $PORT --reload

