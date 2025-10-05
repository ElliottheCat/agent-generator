#!/bin/bash

echo "🎛️ Starting Agent Factory..."

# Start backend
echo "📡 Starting backend server..."
cd backend
python3 run.py &
BACKEND_PID=$!

echo "✅ Agent Factory is running!"
echo "📡 Backend: http://localhost:8000"
echo "📚 API Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop all services"

# Wait for interrupt
trap "echo 'Stopping services...'; kill $BACKEND_PID; exit" INT
wait