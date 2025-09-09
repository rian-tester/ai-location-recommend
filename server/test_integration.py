"""
Test script to verify Google Maps integration
"""
import asyncio
import sys
import os

# Add parent directory to path to import our modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import get_settings, validate_google_maps_key
from services.maps_service import GoogleMapsService
from services.ollama_service import OllamaService

async def test_google_maps_integration():
    """Test the Google Maps API integration"""
    print("🧪 Testing Google Maps Integration")
    print("=" * 50)
    
    # Check configuration
    settings = get_settings()
    print(f"Google Maps API Key configured: {validate_google_maps_key()}")
    
    if not validate_google_maps_key():
        print("❌ Google Maps API key is not properly configured!")
        print("Please update your .env file with a valid Google Maps API key.")
        return False
    
    # Test Maps service
    maps_service = GoogleMapsService(settings)
    
    if not maps_service.check_health():
        print("❌ Google Maps API is not accessible!")
        return False
    
    print("✅ Google Maps API is working!")
    
    # Test search functionality
    print("\n🔍 Testing place search...")
    search_terms = ["romantic restaurant", "mountain resort", "beach hotel"]
    
    try:
        results = maps_service.search_places_by_intent(search_terms, "California")
        print(f"✅ Found {len(results)} real places")
        
        if results:
            print(f"📍 Example place: {results[0].get('name')} in {results[0].get('address')}")
            print(f"⭐ Rating: {results[0].get('rating', 'N/A')}")
            print(f"🗺️  Coordinates: {results[0].get('coords')}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing search: {e}")
        return False

async def test_ollama_integration():
    """Test Ollama integration"""
    print("\n🧠 Testing Ollama Integration")
    print("=" * 30)
    
    settings = get_settings()
    ollama_service = OllamaService(settings)
    
    if not await ollama_service.check_health():
        print("❌ Ollama is not running!")
        print("Please start Ollama: ollama serve")
        return False
    
    print("✅ Ollama is running!")
    
    # Test intent analysis
    test_prompt = "romantic weekend near mountains"
    
    try:
        intent = await ollama_service.analyze_travel_intent(test_prompt)
        print(f"✅ Intent analysis working!")
        print(f"🔍 Search terms: {intent.get('search_terms', [])}")
        print(f"📍 Location type: {intent.get('location_type', 'unknown')}")
        return True
        
    except Exception as e:
        print(f"❌ Error testing Ollama: {e}")
        return False

async def main():
    """Run all tests"""
    print("🧪 AI Location Recommender - Integration Test")
    print("=" * 60)
    
    maps_ok = await test_google_maps_integration()
    ollama_ok = await test_ollama_integration()
    
    print("\n" + "=" * 60)
    if maps_ok and ollama_ok:
        print("🎉 All systems ready! You can now start the server.")
        print("Run: python run.py")
    else:
        print("❌ Some services need configuration:")
        if not maps_ok:
            print("  - Configure Google Maps API key in .env")
        if not ollama_ok:
            print("  - Start Ollama: ollama serve")

if __name__ == "__main__":
    asyncio.run(main())
