# AI-Powered Location Recommender

A FastAPI-based location recommendation system that combines the power of local LLM (Ollama) with real Google Maps data to provide accurate, personalized travel recommendations.

## 🎯 Project Philosophy

This application follows a **simple yet robust architecture** that prioritizes **geographical accuracy** over complex prompt engineering. Unlike traditional LLM-only approaches that can hallucinate non-existent locations, our system uses AI for **keyword extraction** and lets **Google Maps provide the authoritative location data**.

## ✨ Key Features

### Core Features
- **🔍 Intelligent Location Search**: LLM-powered keyword extraction from natural language prompts
- **🗺️ Real Google Maps Integration**: Authoritative location data with no hallucination
- **🎯 Personalized Recommendations**: AI-enhanced descriptions tailored to user intent
- **📊 Confidence Scoring**: AI provides confidence scores for recommendation quality

### 🆕 Photo Carousel Feature (Bonus)
- **📸 Auto-Rotating Gallery**: Displays real Google Places photos with 4-second intervals
- **🖱️ Manual Navigation**: Click controls to browse photos manually (disables auto-rotation)
- **🔄 Smart Resume**: Auto-rotation resumes after 3 seconds of user inactivity
- **🚫 Graceful Fallback**: Empty state when no photos are available
- **📱 Mobile Responsive**: Optimized for all screen sizes
- **🔧 CORS-Free**: Server-side photo proxy eliminates browser restrictions

## 🏗️ Architecture Overview

### Core Components

1. **FastAPI Server** - RESTful API with automatic documentation
2. **Ollama LLM Integration** - Local AI for keyword extraction and recommendation enhancement  
3. **Google Maps Places API (New)** - Real location data source
4. **3-Step Recommendation Pipeline**:
   - 🔍 **Keyword Extraction**: LLM extracts destination type + location from user prompt
   - 🗺️ **Google Search**: Real places found using extracted keywords  
   - ✨ **Enhancement**: LLM adds personalized context and recommendations

### Key Strengths

- **❌ No LLM Hallucination**: Google Maps ensures all locations are real and accurate
- **🎯 Geographically Reliable**: No suggesting "romantic islands in Java" when they don't exist
- **🚀 Simple Architecture**: Clear separation of concerns - AI for understanding, Google for facts
- **🔧 Environment-Based Config**: Easy deployment with `.env` file configuration
- **📊 Anti-Hallucination Design**: LLM never generates location data, only processes user intent

## 🛠️ Technical Stack

- **Python 3.8+**
- **FastAPI** - Modern web framework with automatic API documentation
- **Ollama** - Local LLM server (`qwen2.5:latest` recommended for geographical accuracy)
- **Google Maps Places API (New)** - Authoritative location data
- **Google Places Photo API** - Real location photos for enhanced visual experience
- **Pydantic Settings** - Robust environment variable management
- **HTTPX** - Async HTTP client for API calls and photo proxying

## Running the Server

## 📋 Prerequisites

### 1. Ollama Installation & Setup

Install Ollama on your system:
- **Windows**: Download from [https://ollama.ai](https://ollama.ai)
- **macOS**: `brew install ollama`
- **Linux**: `curl -fsSL https://ollama.ai/install.sh | sh`

Pull the recommended model:
```bash
ollama pull qwen2.5:latest
```

Start Ollama server:
```bash
ollama serve
```

### 2. Google Maps API Key

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable the following APIs:
   - **Places API (New)** - For location search and data
   - **Places API** (legacy) - For enhanced photo access
   - **Maps JavaScript API** - For interactive maps (frontend)
4. Create credentials (API Key)
5. Restrict the key to these APIs for security

## 🚀 Installation & Setup

### 1. Clone Repository
```bash
git clone <repository-url>
cd AI-Powered-Location/server
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Environment Configuration
```bash
cp .env.example .env
```

Edit `.env` file:
```env
# Required: Google Maps API Key
GOOGLE_MAPS_API_KEY=your_actual_api_key_here

# Optional: Ollama Configuration (defaults shown)
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:latest
```

### 4. Run the Server
```bash
python run.py
```

The server will start on `http://localhost:8000`

## 📖 API Documentation

### Interactive Documentation
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### Key Endpoints

#### Health Check
```
GET /health
```

#### Get Recommendations
```
POST /recommend
{
    "prompt": "swimming pool in java island"
}
```

**Response Example**:
```json
{
    "recommendations": [
        {
            "name": "Atlantis Water Adventure",
            "address": "Jl. Pantai Indah Kapuk, Jakarta",
            "rating": 4.2,
            "location": {
                "lat": -6.1234,
                "lng": 106.7890
            },
            "vibe": "family • water park • adventure",
            "description": "Large water park with multiple pools and slides, perfect for family fun in Jakarta.",
            "cost_estimate": "$$",
            "recommended_duration": "Half day"
        }
    ]
}
```

## 🔍 How It Works

### Step 1: Keyword Extraction
```python
# User input: "romantic restaurant in bali"
# LLM extracts:
{
    "destination_object": "restaurant",
    "primary_location": "bali"
}
```

### Step 2: Google Maps Search
```python
# Search Google Places API:
# Query: "restaurant in bali"
# Returns: Real restaurants with ratings, addresses, coordinates
```

### Step 3: AI Enhancement
```python
# LLM adds personalized context:
# - Romantic vibe assessment
# - Cost estimates  
# - Duration recommendations
# - Why this place fits the request
```

## � Photo Feature Implementation

### Photo Pipeline
1. **Search**: Both New and Legacy Places APIs used for optimal photo coverage
2. **Reference Extraction**: Handles both old and new API photo reference formats  
3. **Proxy Service**: Server-side photo proxy eliminates CORS restrictions
4. **Redirect Handling**: Automatic following of Google's 302 redirects to actual image URLs

### Photo API Endpoints

#### Get Location Photos
```http
GET /proxy/photo/{photo_reference}?maxwidth=800
```
- **Purpose**: Proxies Google Places photos to avoid CORS issues
- **Parameters**: 
  - `photo_reference`: Google Places photo reference ID
  - `maxwidth`: Maximum image width (default: 800px)
- **Returns**: Image data with proper CORS headers

#### Debug Photo Access
```http
GET /debug/google-apis
```
- **Purpose**: Test Google APIs configuration and photo availability
- **Returns**: API status, sample photo URLs, and configuration details

## �🔧 Configuration Options

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `GOOGLE_MAPS_API_KEY` | ✅ Yes | - | Google Maps Places API key |
| `OLLAMA_BASE_URL` | ❌ No | `http://localhost:11434` | Ollama server URL |
| `OLLAMA_MODEL` | ❌ No | `qwen2.5:latest` | LLM model name |

### Model Recommendations

- **qwen2.5:latest** - Best geographical accuracy and keyword extraction
- **llama3.2:latest** - Alternative with good general performance  
- **mistral:latest** - Lightweight option for resource-constrained environments

## 🚨 Troubleshooting

### Common Issues

**1. "Ollama server not reachable"**
```bash
# Check if Ollama is running
ollama serve

# Verify model is available
ollama list
```

**2. "Google Maps API key invalid"**
- Verify API key in Google Cloud Console
- Ensure Places API (New) is enabled
- Check API key restrictions

**3. "No recommendations found"**
- Try more specific location terms
- Verify Google Maps API has quota available
- Check server logs for detailed error messages

### Debug Mode
```bash
# Run with debug logging
python run.py --debug
```

## 🎯 Example Use Cases

### Perfect For:
- ✅ "Find swimming pools in Jakarta"
- ✅ "Romantic restaurants in Bali"  
- ✅ "Hotels near Yogyakarta"
- ✅ "Tourist attractions in Java Island"

### Architectural Advantage:
- ❌ **Old Approach**: LLM generates "Sunset Paradise Resort" (fake location)
- ✅ **Our Approach**: LLM extracts "hotel" + "bali" → Google finds real hotels in Bali

## 📄 License

[License details here]

---

**Built with ❤️ for accurate, reliable location recommendations**
