#!/bin/bash

echo "🚀 Starting Smart Document Processor..."
echo ""

# Step 1: Activate virtual environment
echo "📦 Activating virtual environment..."
source env/bin/activate

# Step 2: Start Docker services
echo "🐳 Starting Docker services..."
docker compose up -d

# Step 3: Wait for services to be ready
echo "⏳ Waiting for databases to initialize (30 seconds)..."
sleep 30

# Step 4: Check if services are running
echo "🔍 Checking services..."

# Check Weaviate
if curl -s http://localhost:8080/v1/meta > /dev/null 2>&1; then
    echo "✅ Weaviate is ready"
else
    echo "❌ Weaviate is not responding"
    exit 1
fi

# Check NebulaGraph
if curl -s http://localhost:19669/status > /dev/null 2>&1; then
    echo "✅ NebulaGraph is ready"
else
    echo "❌ NebulaGraph is not responding"
    exit 1
fi

# Step 5: Start Streamlit
echo ""
echo "🎉 All services ready! Starting Streamlit..."
echo "📱 Application will open at: http://localhost:8501"
echo ""
streamlit run app.py