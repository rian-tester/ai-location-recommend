# 🌍 AI-Powered Location Recommender

> **A revolutionary travel discovery platform that combines AI intelligence with real-world geographical data**

An innovative full-stack application that transforms how people discover places by combining natural language processing, Google Maps integration, and beautiful visual design. Unlike traditional location apps, this system understands human intent and provides personalized, geographically accurate recommendations.

## 🎯 What Makes This Special

This app solves the **LLM hallucination problem** in location discovery. Instead of letting AI generate potentially fake places, we use AI for **understanding** what you want, then let **Google Maps provide the authoritative facts**. The result? Accurate, real places with AI-enhanced personalized descriptions.

**Example**: Ask for "romantic restaurant in Java Island" → AI extracts keywords → Google finds real restaurants → AI explains why each place fits your romantic evening needs.

## 📁 Project Structure

### 🖥️ `/client` - Next.js Frontend
- **Modern React/Next.js** interface with responsive design
- **Interactive dashboard** showing AI reasoning process
- **Real-time map integration** with Google Maps JavaScript API
- **Photo carousel feature** with auto-rotation and manual controls
- **Natural language input** - ask in plain English
- **Visual storytelling** - see how AI arrives at recommendations

### 🚀 `/server` - FastAPI Backend  
- **Python FastAPI** server with automatic API documentation
- **3-step recommendation pipeline**: Extract → Search → Enhance
- **Google Places API integration** for real location data
- **Ollama LLM integration** for keyword extraction and personalization
- **Photo proxy service** to handle CORS and optimize images
- **Confidence scoring** and fallback mechanisms

## ✨ Core Features

### 🔍 **Intelligent Search**
- Natural language location requests
- AI-powered keyword extraction
- Real Google Maps data integration
- Zero hallucination guarantee

### 📊 **Enhanced Information Display**
- Personalized place descriptions
- Confidence scoring (70-95%)
- Travel recommendations (duration, cost, best time)
- Activity highlights and vibe analysis

### 🎨 **Frontend Visual Style**
- **Clean, modern interface** with intuitive navigation
- **Multi-panel dashboard** showing complete location story
- **Interactive maps** with custom markers and info windows
- **Responsive design** optimized for mobile and desktop
- **Real-time feedback** showing AI processing status

### 📸 **Bonus: Photo Carousel**
- **Auto-rotating gallery** of real Google Places photos (4-second intervals)
- **Manual navigation** with click controls and pagination dots
- **Smart pause/resume** - auto-rotation pauses during user interaction
- **Graceful fallback** with professional empty states
- **CORS-free viewing** via server-side photo proxy

## 🔧 External Dependencies

### **Ollama + Qwen Model** (Required)
- **Local LLM server** for private, fast AI processing
- **Recommended model**: `qwen2.5:latest` for geographical accuracy
- **Setup instructions**: See `/server/README.md` for complete Ollama installation guide
- **Why local**: Privacy, speed, and offline capability

### **Google Maps APIs** (Required)
- **Places API (New)** - Location search and data
- **Places API (Legacy)** - Enhanced photo access
- **Maps JavaScript API** - Frontend interactive maps

## 🚀 Quick Start

1. **Setup Ollama** (see `/server/README.md` for details):
   ```bash
   ollama pull qwen2.5:latest
   ollama serve
   ```

2. **Configure APIs**: Get Google Maps API keys and set up environment files

3. **Start Backend**:
   ```bash
   cd server
   pip install -r requirements.txt
   python run.py
   ```

4. **Start Frontend**:
   ```bash
   cd client
   npm install
   npm run dev
   ```

5. **Visit**: `http://localhost:3000` and start discovering!

## 🎪 Interesting Technical Highlights

### **Anti-Hallucination Architecture**
- AI never generates location data - only processes user intent
- Google Maps provides ground truth for all geographical information
- Robust fallback systems ensure reliability even when AI fails

### **Real-Time Processing Pipeline**
- Watch AI extract keywords from your request
- See Google Maps search in action
- Observe AI enhancement adding personalized context
- Complete transparency in recommendation generation

### **Smart Photo Management**
- Server-side photo proxy eliminates CORS issues
- Intelligent caching and optimization
- Auto-rotation with user interaction detection
- Responsive image loading with proper fallbacks

### **Confidence-Based Recommendations**
- AI provides 70-95% confidence scores
- Multiple recommendation options when confidence varies
- Clear indication of recommendation quality
- Fallback suggestions for edge cases

## 📖 Detailed Documentation

- **Server Setup & API**: `/server/README.md`
- **Frontend Features**: `/client/README.md`
- **API Documentation**: Visit `http://localhost:8000/docs` when server is running

---

*Experience the future of location discovery - where AI meets real-world accuracy.*
