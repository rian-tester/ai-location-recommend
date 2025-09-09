"""
Ollama LLM Service
Handles communication with local Ollama instance
"""
import json
import asyncio
from typing import List, Dict, Any, Optional
import httpx

from config import Settings


class OllamaService:
    """Service for interacting with Ollama LLM"""
    
    def __init__(self, settings: Settings):
        self.base_url = settings.OLLAMA_HOST
        self.model_name = settings.OLLAMA_MODEL
        self.timeout = settings.OLLAMA_TIMEOUT
    
    async def check_health(self) -> bool:
        """Check if Ollama is running and accessible"""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                return response.status_code == 200
        except Exception:
            return False
    
    async def list_models(self) -> List[str]:
        """Get list of available models"""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                response.raise_for_status()
                
                data = response.json()
                return [model["name"] for model in data.get("models", [])]
        except Exception as e:
            print(f"Error listing models: {e}")
            return []
    
    async def generate_text(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Generate text using Ollama"""
        try:
            messages = []
            
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            
            messages.append({"role": "user", "content": prompt})
            
            payload = {
                "model": self.model_name,
                "messages": messages,
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "top_p": 0.9,
                }
            }
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/api/chat",
                    json=payload
                )
                response.raise_for_status()
                
                result = response.json()
                return result["message"]["content"]
                
        except Exception as e:
            print(f"Error generating text: {e}")
            raise Exception(f"Failed to generate text: {str(e)}")
    
    async def extract_search_keywords(self, user_prompt: str) -> Dict[str, str]:
        """Extract destination object and location keywords from user prompt"""
        
        system_prompt = """You are a keyword extractor. Extract exactly 2 keywords from the user's travel request:

        1. DESTINATION OBJECT: What they're looking for (like "restaurant", "hotel", "swimming pool", "tourist attraction", etc.)
        2. PRIMARY LOCATION: The geographical area they mentioned (like "java island", "indonesia", "bali", "new york", etc.)

        Return a JSON object with exactly these 2 fields:
        {
            "destination_object": "what they want to find",
            "primary_location": "where they want to find it"
        }

        Examples:
        - "swimming pool in java island" → {"destination_object": "swimming pool", "primary_location": "java island"}
        - "restaurant in indonesia" → {"destination_object": "restaurant", "primary_location": "indonesia"}
        - "hotels in bali" → {"destination_object": "hotel", "primary_location": "bali"}
        - "romantic restaurant in paris" → {"destination_object": "restaurant", "primary_location": "paris"}

        Keep it simple. Only respond with the JSON object, no additional text."""
        
        user_formatted_prompt = f"""
        User request: "{user_prompt}"
        
        Extract the destination object and primary location keywords.
        """
        
        response = await self.generate_text(user_formatted_prompt, system_prompt)
        
        try:
            # Clean the response to extract JSON
            response = response.strip()
            if response.startswith("```json"):
                response = response[7:]
            if response.endswith("```"):
                response = response[:-3]
            response = response.strip()
            
            # Parse JSON
            keywords = json.loads(response)
            
            # Validate required fields
            if not isinstance(keywords, dict) or "destination_object" not in keywords or "primary_location" not in keywords:
                raise ValueError("Invalid keywords format")
            
            return keywords
            
        except (json.JSONDecodeError, ValueError) as e:
            print(f"Error parsing keywords: {e}")
            print(f"Raw response: {response}")
            
            # Fallback keyword extraction
            return self._extract_fallback_keywords(user_prompt)

    def _extract_fallback_keywords(self, user_prompt: str) -> Dict[str, str]:
        """Simple keyword extraction fallback using basic text analysis"""
        prompt_lower = user_prompt.lower()
        
        # Common destination objects
        destination_objects = [
            "swimming pool", "pool", "restaurant", "hotel", "resort", "cafe", "bar", 
            "tourist attraction", "museum", "park", "beach", "spa", "shopping mall",
            "hospital", "airport", "train station", "university", "school"
        ]
        
        # Common location keywords  
        location_keywords = [
            "java island", "java", "bali", "lombok", "sulawesi", "sumatra", "kalimantan",
            "indonesia", "jakarta", "bandung", "surabaya", "yogyakarta", "medan", "makassar",
            "new york", "london", "paris", "tokyo", "singapore", "malaysia", "thailand"
        ]
        
        # Find destination object
        destination_object = "restaurant"  # default
        for obj in destination_objects:
            if obj in prompt_lower:
                destination_object = obj
                break
        
        # Find location
        primary_location = "indonesia"  # default
        for loc in location_keywords:
            if loc in prompt_lower:
                primary_location = loc
                break
        
        return {
            "destination_object": destination_object,
            "primary_location": primary_location
        }

    async def select_best_recommendation(self, google_results: List[Dict[str, Any]], user_prompt: str) -> Dict[str, Any]:
        """Select and enhance the best recommendation from Google results based on user prompt"""
        
        if not google_results:
            raise Exception("No Google results to process")
        
        # If only one result, use it
        if len(google_results) == 1:
            selected_place = google_results[0]
        else:
            # Use LLM to select the best match
            system_prompt = """You are a travel advisor selecting the best recommendation from real Google Maps results.
            
            Given a list of real places from Google Maps and a user request, select the place that best matches the user's needs.
            
            Respond with just the index number (0, 1, 2, etc.) of the best match.
            Only respond with the number, no additional text."""
            
            places_summary = []
            for i, place in enumerate(google_results):
                summary = f"{i}: {place.get('name', 'Unknown')} in {place.get('address', 'Unknown location')} (Rating: {place.get('rating', 'N/A')})"
                places_summary.append(summary)
            
            user_formatted_prompt = f"""
            User request: "{user_prompt}"
            
            Available places:
            {chr(10).join(places_summary)}
            
            Which place best matches the user's request? Respond with just the index number.
            """
            
            try:
                response = await self.generate_text(user_formatted_prompt, system_prompt)
                selected_index = int(response.strip())
                
                if 0 <= selected_index < len(google_results):
                    selected_place = google_results[selected_index]
                else:
                    selected_place = google_results[0]  # Fallback to first
                    
            except Exception as e:
                print(f"Error selecting best place: {e}")
                selected_place = google_results[0]  # Fallback to first
        
        # Now enhance the selected place with personalized recommendation
        enhancement = await self.enhance_place_recommendation(selected_place, user_prompt)
        
        # Combine real place data with AI enhancement
        return {
            **selected_place,
            **enhancement,
            "place": selected_place.get("name"),
            "city": self._extract_city_from_address(selected_place.get("address", "")),
            "coords": selected_place.get("coords", {"lat": 0, "lng": 0})
        }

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

    async def enhance_place_recommendation(self, place_data: Dict[str, Any], user_prompt: str) -> Dict[str, Any]:
        
        system_prompt = """You are a travel advisor creating personalized recommendations based on real place data.
        
        You will receive real place information from Google Maps and a user request. 
        Your job is to create a personalized recommendation explaining why this place fits their needs.
        
        Return a JSON object with these enhancements:
        {
            "vibe": "Short atmospheric description (e.g., 'romantic • lakeside • peaceful')",
            "duration": "Recommended stay duration",
            "cost": "Estimated cost range",
            "score": integer_between_70_and_95,
            "highlights": ["highlight1", "highlight2", "highlight3"],
            "description": "Personalized description of why this place fits their request",
            "best_time": "Best time to visit",
            "group_size": "Recommended group size",
            "transit": "Transportation recommendation"
        }
        
        Base your recommendations on the real place data provided, but personalize for the user's request.
        Only respond with the JSON object."""
        
        place_info = f"""
        Place: {place_data.get('name', 'Unknown')}
        Address: {place_data.get('address', 'Unknown')}
        Rating: {place_data.get('rating', 'N/A')}
        Types: {', '.join(place_data.get('types', []))}
        Price Level: {place_data.get('price_level', 'N/A')}
        """
        
        user_formatted_prompt = f"""
        Real place data: {place_info}
        
        User request: "{user_prompt}"
        
        Create a personalized recommendation for why this real place fits their request.
        """
        
        response = await self.generate_text(user_formatted_prompt, system_prompt)
        
        try:
            # Clean and parse response
            response = response.strip()
            if response.startswith("```json"):
                response = response[7:]
            if response.endswith("```"):
                response = response[:-3]
            response = response.strip()
            
            enhancement = json.loads(response)
            return enhancement
            
        except (json.JSONDecodeError, ValueError) as e:
            print(f"Error parsing enhancement: {e}")
            return self._create_fallback_enhancement()


        """Create fallback enhancement data"""
        return {
            "vibe": "local • authentic • accessible",
            "duration": "1-2 days",
            "cost": "$100-200",
            "score": 75,
            "highlights": ["Local experience", "Good ratings", "Easy access"],
            "description": "A well-rated local recommendation based on real place data.",
            "best_time": "Year-round",
            "group_size": "Flexible",
            "transit": "Local transport"
        }

