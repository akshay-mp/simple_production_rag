#!/bin/bash

# Redis RAG Chat System Startup Script

echo "🚀 Starting Redis RAG Chat System..."

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "❌ Virtual environment not found. Please run: python -m venv .venv"
    exit 1
fi

# Activate virtual environment
echo "📦 Activating virtual environment..."
source .venv/bin/activate

# Check if requirements are installed
echo "🔍 Checking dependencies..."
pip install -r requirements.txt --quiet

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found. Please copy .env.example to .env and configure."
    echo "📋 Required: GOOGLE_API_KEY"
    exit 1
fi

# Check if Redis is running
echo "🔧 Checking Redis connection..."
python -c "
import redis
try:
    r = redis.Redis(host='localhost', port=6379, db=0)
    r.ping()
    print('✅ Redis connection successful')
except:
    print('❌ Redis not accessible. Please start Redis server.')
    exit(1)
"

if [ $? -ne 0 ]; then
    exit 1
fi

# Start the Streamlit app
echo "🌟 Starting Streamlit application..."
echo "📱 Open your browser to: http://localhost:8501"
echo "🛑 Press Ctrl+C to stop"

streamlit run src/ui/chat_app.py
