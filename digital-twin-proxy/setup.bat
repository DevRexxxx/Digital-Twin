@echo off
REM Setup script for Digital Twin Professional Proxy (Windows)

echo 🚀 Setting up Digital Twin Professional Proxy...

REM Create .env from template
if not exist .env (
    echo 📋 Creating .env file from template...
    copy .env.example .env
    echo ⚠️  Please edit .env and add your API keys
) else (
    echo ✓ .env file exists
)

REM Create logs directory
if not exist logs (
    mkdir logs
)
echo ✓ Created logs directory

REM Install Python dependencies
echo 📦 Installing Python dependencies...
pip install -r requirements.txt

REM Create user config if it doesn't exist
if not exist config\user_config.yaml (
    echo 📋 User config not found. Using template...
    echo ⚠️  Please edit config\user_config.yaml with your information
) else (
    echo ✓ User config exists
)

echo.
echo ✓ Setup complete!
echo.
echo Next steps:
echo 1. Edit .env with your API keys
echo 2. Edit config\user_config.yaml with your information
echo 3. Run the migration SQL in your Supabase database
echo 4. Run: python -m app.main
echo.
echo Or with Docker:
echo docker-compose up -d
