#!/bin/bash
set -e

PORT=5000

# Check if port is already in use
if lsof -Pi :$PORT -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo "Error: Port $PORT is already in use" >&2
    echo "Please stop the process using port $PORT or change PORT in server/config.py" >&2
    exit 1
fi

# Check Python dependencies
echo "Checking Python dependencies..."
if ! python3 -c "import flask" 2>/dev/null; then
    echo "Error: Flask is not installed" >&2
    echo "Please run: pip install -r requirements.txt" >&2
    exit 1
fi

# Start the server
echo "Starting PyTorch Tutorial Dashboard..."
echo "Server will be available at http://localhost:$PORT"
python3 -m server.app
