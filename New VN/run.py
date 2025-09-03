#!/usr/bin/env python3
"""
MediNova Healthcare API Startup Script
"""

import uvicorn
import os
from pathlib import Path

def main():
    """Main startup function"""
    
    # Create necessary directories
    Path("uploads").mkdir(exist_ok=True)
    Path("uploads/health_records").mkdir(exist_ok=True)
    Path("logs").mkdir(exist_ok=True)
    
    # Get configuration from environment or use defaults
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    reload = os.getenv("RELOAD", "true").lower() == "true"
    log_level = os.getenv("LOG_LEVEL", "info")
    
    print(f"🚀 Starting MediNova Healthcare API...")
    print(f"📍 Host: {host}")
    print(f"🔌 Port: {port}")
    print(f"🔄 Reload: {reload}")
    print(f"📝 Log Level: {log_level}")
    print(f"🌐 API Documentation: http://{host}:{port}/docs")
    print(f"🔍 Interactive API: http://{host}:{port}/redoc")
    
    # Start the server
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=reload,
        log_level=log_level,
        access_log=True
    )

if __name__ == "__main__":
    main()
