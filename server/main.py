"""
AI Location Recommender API
FastAPI application with Swagger documentation
"""
import time
from datetime import datetime
from typing import Dict, Any
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response

from config import get_settings, Settings, validate_google_maps_key
from models import (
    LocationRequest, 
    LocationResponse, 
    ErrorResponse, 
    HealthResponse,
    OllamaStatusResponse
)
from services.ollama_service import OllamaService
from services.maps_service import GoogleMapsService
from services.location_service import LocationRecommendationService


# Global service instances
ollama_service = None
maps_service = None
location_service = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    global ollama_service, maps_service, location_service
    
    # Startup
    settings = get_settings()
    
    # Initialize services
    ollama_service = OllamaService(settings)
    maps_service = GoogleMapsService(settings)
    location_service = LocationRecommendationService(ollama_service, maps_service)
    
    print(f"🚀 {settings.APP_NAME} v{settings.APP_VERSION} starting up...")
    print(f"📍 Ollama: {settings.OLLAMA_HOST}")
    print(f"🗺️  Google Maps: {'✓ Configured' if settings.GOOGLE_MAPS_API_KEY else '✗ Not configured'}")
    
    yield
    
    # Shutdown
    print("🛑 Shutting down...")


def create_app() -> FastAPI:
    """Create FastAPI application"""
    settings = get_settings()
    
    app = FastAPI(
        title=settings.APP_NAME,
        description=settings.APP_DESCRIPTION,
        version=settings.APP_VERSION,
        docs_url="/docs",  # Swagger UI
        redoc_url="/redoc",  # ReDoc
        lifespan=lifespan
    )
    
    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    return app


# Create app instance
app = create_app()


@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint"""
    settings = get_settings()
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    settings = get_settings()
    
    # Check service statuses
    ollama_status = await ollama_service.check_health() if ollama_service else False
    maps_status = maps_service.check_health() if maps_service else False
    
    return HealthResponse(
        status="healthy" if ollama_status else "degraded",
        timestamp=datetime.utcnow().isoformat(),
        services={
            "ollama": ollama_status,
            "google_maps": maps_status
        },
        version=settings.APP_VERSION
    )


@app.get("/ollama/status", response_model=OllamaStatusResponse)
async def ollama_status():
    """Get Ollama service status"""
    if not ollama_service:
        raise HTTPException(status_code=503, detail="Ollama service not initialized")
    
    try:
        models = await ollama_service.list_models()
        current_model = ollama_service.model_name
        
        return OllamaStatusResponse(
            available=True,
            models=models,
            current_model=current_model
        )
    except Exception as e:
        return OllamaStatusResponse(
            available=False,
            models=[],
            current_model=""
        )


@app.get("/debug/google-apis")
async def debug_google_apis():
    """Debug endpoint to check Google APIs configuration and permissions"""
    if not maps_service:
        return {"error": "Maps service not initialized"}
    
    try:
        # Basic API checks
        result = {
            "api_key_configured": bool(maps_service.api_key),
            "client_initialized": bool(maps_service.client),
            "health_check": maps_service.check_health()
        }
        
        # Test photo API specifically
        if maps_service.client:
            result["photo_api_test"] = maps_service.test_photo_api()
        
        return result
        
    except Exception as e:
        return {"error": f"Debug failed: {str(e)}"}


@app.get("/debug/test-photo/{photo_reference}")
async def test_single_photo(photo_reference: str):
    """Test a single photo reference to see if it works"""
    if not maps_service or not maps_service.api_key:
        return {"error": "Maps service or API key not configured"}
    
    direct_url = f"https://maps.googleapis.com/maps/api/place/photo?maxwidth=400&photo_reference={photo_reference}&key={maps_service.api_key}"
    proxy_url = f"http://localhost:8000/proxy/photo/{photo_reference}?maxwidth=400"
    
    return {
        "photo_reference": photo_reference,
        "direct_google_url": direct_url,
        "proxy_url": proxy_url,
        "test_instructions": "Try both URLs to see which one works"
    }


@app.get("/proxy/photo/{photo_reference}")
async def proxy_photo(photo_reference: str, maxwidth: int = 800):
    """Proxy Google Photos to avoid CORS issues"""
    import httpx
    
    if not maps_service or not maps_service.api_key:
        raise HTTPException(status_code=503, detail="Maps service not configured")
    
    try:
        photo_url = f"https://maps.googleapis.com/maps/api/place/photo?maxwidth={maxwidth}&photo_reference={photo_reference}&key={maps_service.api_key}"
        
        async with httpx.AsyncClient(follow_redirects=True) as client:
            response = await client.get(photo_url, timeout=10.0)
            
            if response.status_code == 200:
                content_type = response.headers.get('content-type', 'image/jpeg')
                
                return Response(
                    content=response.content,
                    media_type=content_type,
                    headers={
                        "Cache-Control": "public, max-age=3600",
                        "Access-Control-Allow-Origin": "*",
                        "Access-Control-Allow-Methods": "GET",
                        "Access-Control-Allow-Headers": "*"
                    }
                )
            else:
                raise HTTPException(status_code=response.status_code, detail="Photo not found")
                
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching photo: {str(e)}")


@app.post("/recommend", response_model=LocationResponse)
async def get_location_recommendations(
    request: LocationRequest,
    settings: Settings = Depends(get_settings)
):
    """
    Get AI-powered location recommendations based on user prompt
    
    This endpoint processes natural language prompts and returns personalized
    location recommendations using real data from Google Maps.
    """
    start_time = time.time()
    
    # Validate Google Maps API key
    if not validate_google_maps_key():
        raise HTTPException(
            status_code=503,
            detail="Google Maps API key is required but not properly configured. Please check your .env file."
        )
    
    try:
        if not location_service:
            raise HTTPException(status_code=503, detail="Location service not initialized")
        
        # Generate recommendations
        recommendations = await location_service.generate_recommendations(
            prompt=request.prompt,
            max_results=request.max_results
        )
        
        processing_time = time.time() - start_time
        
        return LocationResponse(
            success=True,
            recommendations=recommendations,
            prompt=request.prompt,
            processing_time=round(processing_time, 2)
        )
        
    except Exception as e:
        processing_time = time.time() - start_time
        
        # Log error (in production, use proper logging)
        print(f"Error generating recommendations: {str(e)}")
        
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate recommendations: {str(e)}"
        )


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error=str(exc),
            error_code="INTERNAL_ERROR"
        ).dict()
    )


if __name__ == "__main__":
    import uvicorn
    settings = get_settings()
    
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.API_DEBUG,
        log_level="info"
    )
