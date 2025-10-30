#!/bin/bash

# Startup script for Question Bank Generator

echo "Starting Question Bank Generator..."
echo ""

# Check if virtual environment exists
if [ ! -d "backend/venv" ]; then
    echo "Virtual environment not found. Creating one..."
    cd backend
    python3 -m venv venv
    source venv/bin/activate
    echo "Installing dependencies..."
    pip install -r requirements.txt
    cd ..
else
    echo "Activating virtual environment..."
    source backend/venv/bin/activate
fi

# Check if .env file exists
if [ ! -f "backend/.env" ]; then
    echo "WARNING: .env file not found!"
    echo "Please create backend/.env with your ANTHROPIC_API_KEY"
    echo "Example: ANTHROPIC_API_KEY=your_key_here"
    echo ""
    read -p "Do you want to continue anyway? (y/n) " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Start the server
echo ""
echo "Starting server at http://localhost:8000"
echo "Press Ctrl+C to stop"
echo ""

cd backend
python main.py
