"""
Pydantic models for API request/response schemas
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class LocationRequest(BaseModel):
    """Request model for location recommendations"""
    prompt: str = Field(..., min_length=1, max_length=500, description="User prompt describing their travel desires")
    max_results: Optional[int] = Field(default=1, ge=1, le=5, description="Maximum number of location recommendations")
    

class Coordinates(BaseModel):
    """Geographic coordinates"""
    lat: float = Field(..., ge=-90, le=90, description="Latitude")
    lng: float = Field(..., ge=-180, le=180, description="Longitude")


class LocationRecommendation(BaseModel):
    """A single location recommendation"""
    place: str = Field(..., description="Name of the recommended place")
    city: str = Field(..., description="City or area name")
    coords: Coordinates = Field(..., description="Geographic coordinates")
    vibe: str = Field(..., description="Short description of the place's vibe/atmosphere")
    duration: str = Field(..., description="Recommended duration for the visit")
    cost: str = Field(..., description="Estimated cost range")
    score: int = Field(..., ge=0, le=100, description="AI confidence score (0-100)")
    highlights: List[str] = Field(..., description="Key highlights or activities")
    description: Optional[str] = Field(default=None, description="Detailed description")
    best_time: Optional[str] = Field(default=None, description="Best time to visit")
    group_size: Optional[str] = Field(default=None, description="Recommended group size")
    transit: Optional[str] = Field(default=None, description="Transportation recommendations")
    photo_urls: Optional[List[str]] = Field(default=[], description="URLs of photos from Google Places")


class LocationResponse(BaseModel):
    """Response model for location recommendations"""
    success: bool = Field(..., description="Whether the request was successful")
    recommendations: List[LocationRecommendation] = Field(..., description="List of location recommendations")
    prompt: str = Field(..., description="Original user prompt")
    processing_time: Optional[float] = Field(default=None, description="Time taken to process the request in seconds")


class ErrorResponse(BaseModel):
    """Error response model"""
    success: bool = Field(default=False, description="Always false for error responses")
    error: str = Field(..., description="Error message")
    error_code: Optional[str] = Field(default=None, description="Error code")


class HealthResponse(BaseModel):
    """Health check response"""
    status: str = Field(..., description="Service status")
    timestamp: str = Field(..., description="Current timestamp")
    services: Dict[str, bool] = Field(..., description="Status of external services")
    version: str = Field(..., description="API version")


class OllamaStatusResponse(BaseModel):
    """Ollama service status"""
    available: bool = Field(..., description="Whether Ollama is available")
    models: List[str] = Field(..., description="Available models")
    current_model: str = Field(..., description="Currently selected model")


# Example data for testing
EXAMPLE_LOCATION_REQUEST = {
    "prompt": "romantic weekend near mountains",
    "max_results": 1
}

EXAMPLE_LOCATION_RESPONSE = {
    "success": True,
    "recommendations": [
        {
            "place": "Lakeview Retreat",
            "city": "Cascade Hills",
            "coords": {"lat": 47.6062, "lng": -122.3321},
            "vibe": "quiet • nature • lakeside",
            "duration": "2 days",
            "cost": "$220",
            "score": 89,
            "highlights": ["Sunset pier", "Hiking loop", "Local brewery"],
            "description": "A peaceful lakeside retreat perfect for couples seeking nature and tranquility",
            "best_time": "Mar - Sep",
            "group_size": "Couple",
            "transit": "Car recommended",
            "photo_urls": [
                "https://maps.googleapis.com/maps/api/place/photo?maxwidth=800&photo_reference=example123&key=API_KEY",
                "https://maps.googleapis.com/maps/api/place/photo?maxwidth=800&photo_reference=example456&key=API_KEY"
            ]
        }
    ],
    "prompt": "romantic weekend near mountains",
    "processing_time": 2.34
}
