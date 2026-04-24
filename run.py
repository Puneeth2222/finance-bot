#!/usr/bin/env python3
"""
Quick start script for the Financial Chatbot
"""

import subprocess
import sys
import os
import time
from pathlib import Path

def check_requirements():
    """Check if required packages are installed"""
    try:
        import fastapi
        import streamlit
        import psycopg2
        import langchain
        import chromadb
        import google.generativeai
        print("✅ All required packages are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing package: {e}")
        print("Please run: pip install -r requirements.txt")
        return False

def check_env_file():
    """Check if .env file exists"""
    if not Path(".env").exists():
        print("❌ .env file not found")
        print("Please copy .env.example to .env and configure your settings")
        return False
    print("✅ .env file found")
    return True

def start_api_server():
    """Start the FastAPI server"""
    print("🚀 Starting API server...")
    return subprocess.Popen([
        sys.executable, "-m", "uvicorn", 
        "api.main:app", 
        "--host", "0.0.0.0", 
        "--port", "8000",
        "--reload"
    ])

def start_streamlit_app():
    """Start the Streamlit app"""
    print("🌐 Starting Streamlit app...")
    return subprocess.Popen([
        sys.executable, "-m", "streamlit", 
        "run", "streamlit_app.py",
        "--server.port", "8501"
    ])

def main():
    print("🏦 Financial Chatbot Startup Script")
    print("=" * 40)
    
    # Check requirements
    if not check_requirements():
        sys.exit(1)
    
    if not check_env_file():
        sys.exit(1)
    
    try:
        # Start API server
        api_process = start_api_server()
        
        # Wait a bit for API to start
        print("⏳ Waiting for API server to start...")
        time.sleep(5)
        
        # Start Streamlit app
        streamlit_process = start_streamlit_app()
        
        print("\n🎉 Applications started successfully!")
        print("📊 API Server: http://localhost:8000")
        print("🌐 Streamlit App: http://localhost:8501")
        print("\nPress Ctrl+C to stop both applications")
        
        # Wait for user to stop
        try:
            api_process.wait()
        except KeyboardInterrupt:
            print("\n🛑 Stopping applications...")
            api_process.terminate()
            streamlit_process.terminate()
            
            # Wait for processes to terminate
            api_process.wait()
            streamlit_process.wait()
            
            print("✅ Applications stopped successfully")
    
    except Exception as e:
        print(f"❌ Error starting applications: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()