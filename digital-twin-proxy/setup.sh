#!/bin/bash

# Setup script for Digital Twin Professional Proxy

echo "🚀 Setting up Digital Twin Professional Proxy..."

# Create .env from template
if [ ! -f .env ]; then
    echo "📋 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env and add your API keys"
else
    echo "✓ .env file exists"
fi

# Create logs directory
mkdir -p logs
echo "✓ Created logs directory"

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

# Create user config if it doesn't exist
if [ ! -f config/user_config.yaml ]; then
    echo "📋 User config not found. Using template..."
    echo "⚠️  Please edit config/user_config.yaml with your information"
else
    echo "✓ User config exists"
fi

echo ""
echo "✓ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env with your API keys"
echo "2. Edit config/user_config.yaml with your information"
echo "3. Run the migration SQL in your Supabase database"
echo "4. Run: python -m app.main"
echo ""
echo "Or with Docker:"
echo "docker-compose up -d"
