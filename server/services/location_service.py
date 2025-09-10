"""
Location Recommendation Service
Orchestrates LLM and Maps services to generate comprehensive location recommendations
"""
from typing import List, Dict, Any
from models import LocationRecommendation, Coordinates
from services.ollama_service import OllamaService
from services.maps_service import GoogleMapsService


class LocationRecommendationService:
    """Main service for generating location recommendations"""
    
    def __init__(self, ollama_service: OllamaService, maps_service: GoogleMapsService):
        self.ollama_service = ollama_service
        self.maps_service = maps_service
    
    async def generate_recommendations(self, prompt: str, max_results: int = 1) -> List[LocationRecommendation]:
        """Generate location recommendations using simple keyword extraction approach"""
        
        try:
            # Step 1: Use Ollama to extract simple keywords from prompt
            print(f"🧠 Step 1: Extracting keywords from prompt")
            keywords = await self.ollama_service.extract_search_keywords(prompt)
            
            destination_object = keywords["destination_object"]
            primary_location = keywords["primary_location"]
            
            print(f"✅ Extracted keywords:")
            print(f"  - Looking for: {destination_object}")
            print(f"  - In location: {primary_location}")
            
            # Step 2: Search Google Maps using these simple keywords
            print(f"🗺️  Step 2: Searching Google Maps")
            
            if not self.maps_service.client:
                raise Exception("Google Maps API is required but not configured properly")
            
            # Get multiple results to give users options
            google_results = self.maps_service.search_by_keywords(
                destination_object=destination_object,
                primary_location=primary_location,
                max_results=max_results * 3  # Get more results to choose from
            )
            
            if not google_results:
                raise Exception(f"No real places found for '{destination_object}' in '{primary_location}'")
            
            print(f"✅ Found {len(google_results)} real places from Google Maps")
            
            # Step 3: Use Ollama to select and enhance the best recommendation(s)
            print(f"🤖 Step 3: Selecting and enhancing best recommendations")
            
            recommendations = []
            available_results = google_results[:max_results * 2]  # Give LLM good options
            
            for i in range(min(max_results, len(available_results))):
                try:
                    # Select best recommendation from remaining results
                    enhanced_data = await self.ollama_service.select_best_recommendation(
                        available_results, prompt
                    )
                    
                    # Convert to model
                    recommendation = self._convert_to_model(enhanced_data)
                    recommendations.append(recommendation)
                    
                    # Remove the selected place from future selections
                    selected_place_id = enhanced_data.get("place_id")
                    if selected_place_id:
                        available_results = [
                            place for place in available_results 
                            if place.get("place_id") != selected_place_id
                        ]
                    
                except Exception as e:
                    print(f"Error enhancing recommendation {i+1}: {e}")
                    continue
            
            if not recommendations:
                raise Exception("Failed to generate any enhanced recommendations")
                
            print(f"✅ Generated {len(recommendations)} final recommendations")
            return recommendations
            
        except Exception as e:
            print(f"❌ Error in recommendation generation: {e}")
            
            # Only fallback if Google Maps is completely unavailable
            if "Google Maps API" in str(e) or "not configured" in str(e):
                print("🚨 Google Maps API required but not available")
                raise Exception("Google Maps API is required for this service. Please configure your API key.")
            else:
                raise Exception(f"Failed to generate recommendations: {str(e)}")
    
    def _convert_to_model(self, data: Dict[str, Any]) -> LocationRecommendation:
        """Convert raw data to LocationRecommendation model"""
        try:
            coords_data = data.get("coords", {})
            coordinates = Coordinates(
                lat=float(coords_data.get("lat", 0)),
                lng=float(coords_data.get("lng", 0))
            )
            
            return LocationRecommendation(
                place=data.get("place", "Unknown Place"),
                city=data.get("city", "Unknown City"),
                coords=coordinates,
                vibe=data.get("vibe", ""),
                duration=data.get("duration", ""),
                cost=data.get("cost", ""),
                score=int(data.get("score", 75)),
                highlights=data.get("highlights", []),
                description=data.get("description"),
                best_time=data.get("best_time"),
                group_size=data.get("group_size"),
                transit=data.get("transit"),
                photo_urls=data.get("photo_urls", [])
            )
        except Exception as e:
            print(f"Error converting to model: {e}")
            return self._create_fallback_recommendation("fallback")
    
    def _create_fallback_recommendation(self, prompt: str) -> LocationRecommendation:
        """Create a fallback recommendation if all else fails"""
        return LocationRecommendation(
            place="Local Discovery",
            city="Your Area",
            coords=Coordinates(lat=40.7128, lng=-74.0060),
            vibe="local • accessible • convenient",
            duration="1-2 days",
            cost="$100-200",
            score=75,
            highlights=["Easy access", "Local culture", "Budget friendly"],
            description=f"A local recommendation based on your request: {prompt}",
            best_time="Year-round",
            group_size="Flexible",
            transit="Local transport",
            photo_urls=[]
        )
    
    def _extract_city_from_address(self, address: str) -> str:
        """Extract city name from Google Maps address"""
        if not address:
            return "Unknown City"
        
        # Split address and try to extract city
        parts = address.split(", ")
        if len(parts) >= 2:
            # Usually the second-to-last part is the city
            return parts[-2] if len(parts) > 2 else parts[0]
        
        return parts[0] if parts else "Unknown City"
    
    def _extract_location_keywords(self, prompt: str) -> List[str]:
        """Extract location-related keywords from prompt for better recommendations"""
        location_keywords = [
            "beach", "mountain", "city", "rural", "forest", "lake", "ocean", 
            "desert", "urban", "nature", "historic", "modern", "tropical",
            "romantic", "adventure", "relaxing", "family", "solo", "group"
        ]
        
        found_keywords = []
        prompt_lower = prompt.lower()
        
        for keyword in location_keywords:
            if keyword in prompt_lower:
                found_keywords.append(keyword)
        
        return found_keywords
