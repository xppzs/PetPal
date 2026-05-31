#!/bin/bash
echo "========================================"
echo "  PetPal Development Server"
echo "========================================"
echo ""

echo "Starting Python backend..."
cd backend
python -m uvicorn main:app --host 127.0.0.1 --port 8765 --reload &
BACKEND_PID=$!
cd ..

echo "Waiting for backend to start..."
sleep 3

echo "Starting Electron frontend..."
npm run dev:electron

echo ""
echo "Shutting down..."
kill $BACKEND_PID 2>/dev/null
