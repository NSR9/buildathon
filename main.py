#!/usr/bin/env python3
"""
Replit deployment script for Buildathon Team Manager
Runs FastAPI backend with integrated frontend
"""

import os
import sys
import subprocess
from pathlib import Path

def setup_environment():
    """Setup environment variables for Replit"""
    os.environ.setdefault("DATABASE_URL", "sqlite:///./buildathon.db")
    os.environ.setdefault("SECRET_KEY", os.environ.get("SECRET_KEY", "change-this-in-production"))
    
    # Dynamic Replit URL configuration
    repl_slug = os.environ.get('REPL_SLUG', '')
    repl_owner = os.environ.get('REPL_OWNER', '')
    if repl_slug and repl_owner:
        base_url = f"https://{repl_slug}.{repl_owner}.repl.co"
        os.environ.setdefault("FRONTEND_URL", base_url)
        os.environ.setdefault("DISCORD_REDIRECT_URI", f"{base_url}/auth/discord/callback")

def install_dependencies():
    """Install Python dependencies"""
    print("📦 Installing dependencies...")
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r", "requirements.txt"], check=True)
    print("✅ Dependencies installed!")

def initialize_database():
    """Initialize SQLite database"""
    print("🗄️ Initializing database...")
    from app.database import engine
    from app.models import Base
    Base.metadata.create_all(bind=engine)
    print("✅ Database ready!")

def run_server():
    """Run FastAPI server with integrated frontend"""
    print("🚀 Starting Buildathon Team Manager...")
    print("=" * 50)
    
    # Get Replit URL
    repl_slug = os.environ.get('REPL_SLUG', '')
    repl_owner = os.environ.get('REPL_OWNER', '')
    if repl_slug and repl_owner:
        print(f"🌐 Your app will be available at:")
        print(f"   https://{repl_slug}.{repl_owner}.repl.co")
    else:
        print(f"🌐 Running locally at:")
        print(f"   http://localhost:8000")
    
    print("=" * 50)
    print("📝 API Documentation: /docs")
    print("🔐 Login: Click 'Login with Discord'")
    print("=" * 50)
    
    import uvicorn
    from app.main import app
    uvicorn.run(app, host="0.0.0.0", port=8000)

def main():
    """Main entry point for Replit deployment"""
    print("🎯 Buildathon Team Manager - Starting up...")
    
    # Setup environment
    setup_environment()
    
    # Install dependencies
    install_dependencies()
    
    # Initialize database
    initialize_database()
    
    # Run the server
    run_server()

if __name__ == "__main__":
    main()