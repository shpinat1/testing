#!/bin/bash

echo "🚀 Starting SmartBot Application..."
echo "=================================="

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Check if .env file exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp env.example .env
fi

echo "🐳 Starting Docker services..."
docker-compose -f deploy/docker-compose.yml up --build -d

echo "⏳ Waiting for services to start..."
sleep 10

echo "📊 Checking service status..."
docker-compose -f deploy/docker-compose.yml ps

echo ""
echo "✅ SmartBot is now running!"
echo "🌐 Frontend: http://localhost:5173"
echo "🔧 Backend API: http://localhost:8000"
echo "📚 API Docs: http://localhost:8000/docs"
echo ""
echo "To stop the application, run:"
echo "docker-compose -f deploy/docker-compose.yml down"
