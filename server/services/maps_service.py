"""
Google Maps Service
Handles Google Maps API integration for location data
"""
from typing import Dict, Any, Optional, List
import googlemaps
import pycountry
from config import Settings


def get_country_code(country_name: str) -> Optional[str]:
    """Convert country name to two-letter country code"""
    try:
        country = pycountry.countries.get(name=country_name)
        if not country:
            country = pycountry.countries.search_fuzzy(country_name)[0]
        
        return country.alpha_2 if country else None
    except Exception:
        return None


class GoogleMapsService:
    """Service for Google Maps API integration"""
    
    def __init__(self, settings: Settings):
        self.api_key = settings.GOOGLE_MAPS_API_KEY
        self.timeout = settings.GMAPS_TIMEOUT
        self.client = None
        
        if self.api_key:
            try:
                self.client = googlemaps.Client(key=self.api_key)
            except Exception as e:
                print(f"Error initializing Google Maps client: {e}")
    
    def check_health(self) -> bool:
        """Check if Google Maps API is configured and accessible"""
        if not self.api_key or not self.client:
            return False
        
        try:
            # Simple test request using Places API instead of Geocoding
            result = self.client.places_nearby(
                location=(40.7128, -74.0060),  # NYC coordinates
                radius=1000,
                type='point_of_interest'
            )
            return bool(result.get("results"))
        except Exception as e:
            print(f"Health check failed: {e}")
            return False
    
    def get_place_details(self, lat: float, lng: float) -> Optional[Dict[str, Any]]:
        """Get place details from coordinates"""
        if not self.client:
            return None
        
        try:
            # Reverse geocoding to get place info
            result = self.client.reverse_geocode((lat, lng))
            
            if result:
                place = result[0]
                return {
                    "formatted_address": place.get("formatted_address", ""),
                    "place_id": place.get("place_id", ""),
                    "types": place.get("types", []),
                    "components": place.get("address_components", [])
                }
        except Exception as e:
            print(f"Error getting place details: {e}")
        
        return None
    
    def search_by_keywords(self, destination_object: str, primary_location: str, max_results: int = 10) -> List[Dict[str, Any]]:
        """Search Google Maps using simple keywords - much more reliable"""
        if not self.client:
            raise Exception("Google Maps API not configured")
        
        # First try the new Places API
        new_api_results = self._search_with_new_api(destination_object, primary_location, max_results)
        
        # If no results or no photos found, try the old API as fallback
        has_photos = any(len(result.get("photo_urls", [])) > 0 for result in new_api_results)
        
        if not new_api_results or not has_photos:
            print(f"🔄 Falling back to legacy Places API for better photo coverage")
            legacy_results = self._search_with_legacy_api(destination_object, primary_location, max_results)
            
            # Combine results, preferring those with photos
            all_results = new_api_results + legacy_results
            
            # Remove duplicates and sort by photo availability
            seen_names = set()
            unique_results = []
            
            for result in all_results:
                name = result.get("name", "").lower()
                if name and name not in seen_names:
                    seen_names.add(name)
                    unique_results.append(result)
            
            # Sort by photo availability and rating
            unique_results.sort(key=lambda x: (
                len(x.get("photo_urls", [])) > 0,
                x.get("rating") or 0
            ), reverse=True)
            
            return unique_results[:max_results]
        
        return new_api_results
    
    def _search_with_new_api(self, destination_object: str, primary_location: str, max_results: int) -> List[Dict[str, Any]]:
        """Search Google Maps using simple keywords - much more reliable"""
        if not self.client:
            raise Exception("Google Maps API not configured")
        
        try:
            # Build simple, effective search query
            search_query = f"{destination_object} in {primary_location}"
            
            print(f"🔍 Searching Google Maps: '{search_query}'")
            
            # Use the newer places API with direct HTTP request
            import requests
            
            url = "https://places.googleapis.com/v1/places:searchText"
            headers = {
                "Content-Type": "application/json",
                "X-Goog-Api-Key": self.api_key,
                "X-Goog-FieldMask": "places.displayName,places.formattedAddress,places.location,places.rating,places.priceLevel,places.types,places.id,places.photos"
            }
            
            data = {
                "textQuery": search_query,
                "maxResultCount": max_results,
                "languageCode": "en"
            }
            
            response = requests.post(url, headers=headers, json=data, timeout=self.timeout)
            response.raise_for_status()
            
            result = response.json()
            places = result.get("places", [])
            
            results = []
            for place in places:
                location_data = place.get("location", {})
                
                if location_data.get("latitude") and location_data.get("longitude"):
                    photos = place.get("photos", [])
                    
                    place_info = {
                        "name": place.get("displayName", {}).get("text", ""),
                        "place_id": place.get("id", ""),
                        "address": place.get("formattedAddress", ""),
                        "coords": {
                            "lat": location_data.get("latitude"),
                            "lng": location_data.get("longitude")
                        },
                        "rating": place.get("rating"),
                        "types": place.get("types", []),
                        "price_level": place.get("priceLevel"),
                        "photos": photos,
                        "photo_urls": self.get_photo_urls(photos),
                        "search_query": search_query,
                        "destination_object": destination_object,
                        "primary_location": primary_location
                    }
                    results.append(place_info)
            
            print(f"✅ Found {len(results)} places for '{search_query}' (New API)")
            return results
                        
        except Exception as e:
            print(f"❌ Error searching for '{search_query}' with New API: {e}")
            return []
    
    def _search_with_legacy_api(self, destination_object: str, primary_location: str, max_results: int) -> List[Dict[str, Any]]:
        """Search using the legacy Places API which has better photo support"""
        try:
            search_query = f"{destination_object} in {primary_location}"
            print(f"🔍 Searching with Legacy API: '{search_query}'")
            
            # Use text search from legacy API
            places_result = self.client.places(
                query=search_query,
                language='en'
            )
            
            results = []
            for place in places_result.get("results", [])[:max_results]:
                geometry = place.get("geometry", {})
                location_data = geometry.get("location", {})
                
                if location_data.get("lat") and location_data.get("lng"):
                    photos = place.get("photos", [])
                    
                    place_info = {
                        "name": place.get("name", ""),
                        "place_id": place.get("place_id", ""),
                        "address": place.get("formatted_address", ""),
                        "coords": {
                            "lat": location_data.get("lat"),
                            "lng": location_data.get("lng")
                        },
                        "rating": place.get("rating"),
                        "types": place.get("types", []),
                        "price_level": place.get("price_level"),
                        "photos": photos,
                        "photo_urls": self.get_photo_urls(photos),
                        "search_query": search_query,
                        "destination_object": destination_object,
                        "primary_location": primary_location
                    }
                    results.append(place_info)
            
            print(f"✅ Found {len(results)} places for '{search_query}' (Legacy API)")
            return results
            
        except Exception as e:
            print(f"❌ Error searching for '{search_query}' with Legacy API: {e}")
            return []
        """Search for specific places in a specific location using Places API (New)"""
        if not self.client:
            raise Exception("Google Maps API not configured")
        
        try:
            # Build specific search query - avoid duplication
            if location.lower() in search_query.lower():
                full_query = search_query
            else:
                full_query = f"{search_query} in {location}"
            
            print(f"🔍 Searching Google Maps: '{full_query}'")
            
            # Use the newer places_nearby or text search method
            # For text search, we'll use a direct HTTP request to the new API
            import requests
            
            url = "https://places.googleapis.com/v1/places:searchText"
            headers = {
                "Content-Type": "application/json",
                "X-Goog-Api-Key": self.api_key,
                "X-Goog-FieldMask": "places.displayName,places.formattedAddress,places.location,places.rating,places.priceLevel,places.types,places.id"
            }
            
            data = {
                "textQuery": full_query,
                "maxResultCount": 10,
                "languageCode": "en"
            }
            
            response = requests.post(url, headers=headers, json=data, timeout=self.timeout)
            response.raise_for_status()
            
            result = response.json()
            places = result.get("places", [])
            
            results = []
            for place in places:
                location_data = place.get("location", {})
                
                if location_data.get("latitude") and location_data.get("longitude"):
                    place_info = {
                        "name": place.get("displayName", {}).get("text", ""),
                        "place_id": place.get("id", ""),
                        "address": place.get("formattedAddress", ""),
                        "coords": {
                            "lat": location_data.get("latitude"),
                            "lng": location_data.get("longitude")
                        },
                        "rating": place.get("rating"),
                        "types": place.get("types", []),
                        "price_level": place.get("priceLevel"),
                        "search_location": location,
                        "search_query": search_query
                    }
                    results.append(place_info)
            
            print(f"✅ Found {len(results)} places for '{full_query}'")
            return results
                        
        except Exception as e:
            print(f"❌ Error searching for '{full_query}': {e}")
            return []
        """Search for real places based on extracted intent"""
        if not self.client:
            raise Exception("Google Maps API not configured")
        
        all_results = []
        
        # Convert location hint to country code for better search results
        country_code = None
        if location_hint:
            country_code = get_country_code(location_hint)
        
        for search_term in search_terms[:3]:  # Limit to top 3 search terms
            try:
                # Build search query
                query = search_term
                if location_hint and not country_code: # If country code not found, use hint in query
                    query = f"{search_term} in {location_hint}"
                
                # Use Places API text search
                places_result = self.client.places(
                    query=query,
                    type='lodging|restaurant|tourist_attraction',
                    language='en',
                    region=country_code if country_code else None # Use country code for region bias
                )
                
                for place in places_result.get("results", [])[:5]:  # Top 5 per search term
                    geometry = place.get("geometry", {})
                    location_data = geometry.get("location", {})
                    
                    if location_data.get("lat") and location_data.get("lng"):
                        photos = place.get("photos", [])
                        print(f"📍 Found place: {place.get('name')} - Photos: {len(photos)}")
                        
                        place_info = {
                            "name": place.get("name", ""),
                            "place_id": place.get("place_id", ""),
                            "address": place.get("formatted_address", ""),
                            "coords": {
                                "lat": location_data.get("lat"),
                                "lng": location_data.get("lng")
                            },
                            "rating": place.get("rating"),
                            "types": place.get("types", []),
                            "price_level": place.get("price_level"),
                            "photos": photos,
                            "photo_urls": self.get_photo_urls(photos),
                            "vicinity": place.get("vicinity", ""),
                            "search_term": search_term
                        }
                        all_results.append(place_info)
                        
            except Exception as e:
                print(f"Error searching for '{search_term}': {e}")
                continue
        
        # Remove duplicates and sort by rating
        seen_place_ids = set()
        unique_results = []
        
        for place in all_results:
            place_id = place.get("place_id")
            if place_id and place_id not in seen_place_ids:
                seen_place_ids.add(place_id)
                
                # Try to get detailed place info for better photo data
                detailed_info = self.get_detailed_place_info(place_id)
                if detailed_info and detailed_info.get("photo_urls"):
                    print(f"🎯 Enhanced {place.get('name')} with {len(detailed_info.get('photo_urls', []))} photos from detailed search")
                    # Merge detailed info with existing place info
                    place.update({
                        "photos": detailed_info.get("photos", place.get("photos", [])),
                        "photo_urls": detailed_info.get("photo_urls", place.get("photo_urls", []))
                    })
                
                unique_results.append(place)
        
        # Sort by rating (highest first), handle None ratings, prefer places with photos
        unique_results.sort(key=lambda x: (
            len(x.get("photo_urls", [])) > 0,  # Places with photos first
            x.get("rating") or 0
        ), reverse=True)
        
        return unique_results

    def get_detailed_place_info(self, place_id: str) -> Optional[Dict[str, Any]]:
        """Get detailed information about a specific place"""
        if not self.client:
            return None
        
        try:
            place_details = self.client.place(
                place_id=place_id,
                fields=[
                    'name', 'formatted_address', 'geometry', 'rating', 
                    'price_level', 'types', 'photos', 'reviews', 
                    'opening_hours', 'website', 'formatted_phone_number'
                ]
            )
            
            result = place_details.get("result", {})
            geometry = result.get("geometry", {})
            location_data = geometry.get("location", {})
            
            return {
                "name": result.get("name", ""),
                "place_id": place_id,
                "address": result.get("formatted_address", ""),
                "coords": {
                    "lat": location_data.get("lat"),
                    "lng": location_data.get("lng")
                },
                "rating": result.get("rating"),
                "types": result.get("types", []),
                "price_level": result.get("price_level"),
                "photos": result.get("photos", []),
                "photo_urls": self.get_photo_urls(result.get("photos", [])),
                "reviews": result.get("reviews", []),
                "website": result.get("website"),
                "phone": result.get("formatted_phone_number"),
                "opening_hours": result.get("opening_hours", {})
            }
            
        except Exception as e:
            print(f"Error getting place details for {place_id}: {e}")
            return None

    def find_nearby_places(self, lat: float, lng: float, place_type: str = None, radius: int = 5000) -> List[Dict[str, Any]]:
        """Find places near given coordinates"""
        if not self.client:
            return []
        
        try:
            nearby_search = self.client.places_nearby(
                location=(lat, lng),
                radius=radius,
                type=place_type or 'lodging',
                language='en'
            )
            
            results = []
            for place in nearby_search.get("results", []):
                geometry = place.get("geometry", {})
                location_data = geometry.get("location", {})
                
                if location_data.get("lat") and location_data.get("lng"):
                    results.append({
                        "name": place.get("name", ""),
                        "place_id": place.get("place_id", ""),
                        "address": place.get("vicinity", ""),
                        "coords": {
                            "lat": location_data.get("lat"),
                            "lng": location_data.get("lng")
                        },
                        "rating": place.get("rating"),
                        "types": place.get("types", []),
                        "price_level": place.get("price_level")
                    })
            
            return results
            
        except Exception as e:
            print(f"Error finding nearby places: {e}")
            return []
    
    def get_directions_url(self, lat: float, lng: float) -> str:
        """Generate Google Maps directions URL"""
        return f"https://www.google.com/maps/dir/?api=1&destination={lat},{lng}"
    
    def get_place_url(self, lat: float, lng: float, place_name: str = None) -> str:
        """Generate Google Maps place URL"""
        if place_name:
            return f"https://www.google.com/maps/search/{place_name}/@{lat},{lng},15z"
        else:
            return f"https://www.google.com/maps/search/?api=1&query={lat},{lng}"
    
    def test_photo_api(self) -> Dict[str, Any]:
        """Test if Google Places Photo API is working"""
        if not self.client:
            return {"error": "No Google Maps client"}
        
        try:
            # Search for a famous place that definitely has photos
            places_result = self.client.places_nearby(
                location=(48.8584, 2.2945),  # Eiffel Tower coordinates
                radius=100,
                type='tourist_attraction',
                language='en'
            )
            
            results = places_result.get("results", [])
            if not results:
                return {"error": "No places found in test search"}
            
            place = results[0]
            photos = place.get("photos", [])
            
            test_result = {
                "place_name": place.get("name"),
                "photos_available": len(photos),
                "api_key_configured": bool(self.api_key)
            }
            
            if photos:
                # Try to generate a photo URL
                photo_ref = photos[0].get("photo_reference")
                if photo_ref:
                    test_url = f"https://maps.googleapis.com/maps/api/place/photo?maxwidth=400&photo_reference={photo_ref}&key={self.api_key}"
                    test_result["sample_photo_url"] = test_url
                    test_result["photo_reference"] = photo_ref[:20] + "..."
            
            return test_result
            
        except Exception as e:
            return {"error": f"Test failed: {str(e)}"}

    def get_photo_urls(self, photos: List[Dict[str, Any]], max_width: int = 800, use_proxy: bool = True) -> List[str]:
        """Convert Google Places photo references to usable URLs"""
        if not self.client or not photos:
            return []
        
        photo_urls = []
        for i, photo in enumerate(photos[:10]):  # Limit to 10 photos max
            try:
                # Handle both old and new API photo formats
                photo_reference = None
                
                if "photo_reference" in photo:
                    # Old API format
                    photo_reference = photo.get("photo_reference")
                elif "name" in photo:
                    # New API format - extract reference from name
                    photo_name = photo.get("name", "")
                    if photo_name.startswith("places/") and "/photos/" in photo_name:
                        photo_reference = photo_name.split("/photos/")[-1]
                    else:
                        photo_reference = photo_name.split("/")[-1] if "/" in photo_name else photo_name
                
                if photo_reference:
                    if use_proxy:
                        # Use dynamic API base URL for proxy
                        from config import get_settings
                        settings = get_settings()
                        api_base = f"http://{settings.API_HOST}:{settings.API_PORT}"
                        photo_url = f"{api_base}/proxy/photo/{photo_reference}?maxwidth={max_width}"
                    else:
                        # Direct Google URL
                        photo_url = f"https://maps.googleapis.com/maps/api/place/photo?maxwidth={max_width}&photo_reference={photo_reference}&key={self.api_key}"
                    
                    photo_urls.append(photo_url)
            except Exception as e:
                print(f"Error generating photo URL: {e}")
                continue
        
        return photo_urls
    
    def validate_coordinates(self, lat: float, lng: float) -> bool:
        """Validate if coordinates are within valid ranges"""
        return -90 <= lat <= 90 and -180 <= lng <= 180
    
    def enrich_location_data(self, location_data: Dict[str, Any]) -> Dict[str, Any]:
        """Enrich location data with Google Maps information"""
        if not self.client:
            return location_data
        
        try:
            coords = location_data.get("coords", {})
            lat = coords.get("lat")
            lng = coords.get("lng")
            
            if not lat or not lng:
                return location_data
            
            # Get place details
            place_details = self.get_place_details(lat, lng)
            
            if place_details:
                # Add Google Maps specific data
                location_data["google_maps"] = {
                    "place_id": place_details.get("place_id"),
                    "formatted_address": place_details.get("formatted_address"),
                    "directions_url": self.get_directions_url(lat, lng),
                    "place_url": self.get_place_url(lat, lng, location_data.get("place"))
                }
            
            return location_data
            
        except Exception as e:
            print(f"Error enriching location data: {e}")
            return location_data
