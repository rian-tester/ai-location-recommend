#!/usr/bin/env python3
"""
Development server startup script
"""
import uvicorn
from config import get_settings

if __name__ == "__main__":
    settings = get_settings()
    
    print(f"🚀 Starting {settings.APP_NAME}")
    print(f"📍 Server: http://{settings.API_HOST}:{settings.API_PORT}")
    print(f"📖 Docs: http://{settings.API_HOST}:{settings.API_PORT}/docs")
    print(f"🔄 Auto-reload: {settings.API_DEBUG}")
    print()
    
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.API_DEBUG,
        log_level="info"
    )
