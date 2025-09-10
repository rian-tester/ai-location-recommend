import { useState, useEffect, useCallback } from 'react'

// Photo Carousel Component
function PhotoCarousel({ photos = [], placeName = 'Location' }) {
  const [currentIndex, setCurrentIndex] = useState(0)
  const [isAutoPlaying, setIsAutoPlaying] = useState(true)
  const [isHovered, setIsHovered] = useState(false)

  // Auto-rotate functionality
  useEffect(() => {
    if (!isAutoPlaying || isHovered || photos.length <= 1) return

    const interval = setInterval(() => {
      setCurrentIndex((prevIndex) => 
        prevIndex === photos.length - 1 ? 0 : prevIndex + 1
      )
    }, 4000) // Rotate every 4 seconds

    return () => clearInterval(interval)
  }, [isAutoPlaying, isHovered, photos.length])

  // Manual navigation
  const goToSlide = (index) => {
    setCurrentIndex(index)
    setIsAutoPlaying(false) // Turn off auto-play when user interacts
  }

  const goToNext = () => {
    setCurrentIndex((prevIndex) => 
      prevIndex === photos.length - 1 ? 0 : prevIndex + 1
    )
    setIsAutoPlaying(false)
  }

  const goToPrev = () => {
    setCurrentIndex((prevIndex) => 
      prevIndex === 0 ? photos.length - 1 : prevIndex - 1
    )
    setIsAutoPlaying(false)
  }

  // Resume auto-play after user stops interacting
  const handleMouseLeave = () => {
    setIsHovered(false)
    setTimeout(() => {
      if (!isHovered) setIsAutoPlaying(true)
    }, 3000) // Resume auto-play after 3 seconds of no interaction
  }

  if (!photos || photos.length === 0) {
    return (
      <div className="photo-carousel empty-carousel">
        <div className="empty-carousel-content">
          <div className="empty-icon">📷</div>
          <div className="empty-text">No photos available for this location</div>
          <div className="empty-subtext">Photos will appear here when available from Google Places</div>
        </div>
      </div>
    )
  }

  return (
    <div 
      className="photo-carousel"
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={handleMouseLeave}
    >
      <div className="carousel-header">
        <h3>📸 Location Photos</h3>
        <div className="carousel-controls">
          <span className="photo-counter">{currentIndex + 1} / {photos.length}</span>
          <button 
            className={`auto-play-btn ${isAutoPlaying ? 'active' : ''}`}
            onClick={() => setIsAutoPlaying(!isAutoPlaying)}
            title={isAutoPlaying ? 'Pause auto-play' : 'Resume auto-play'}
          >
            {isAutoPlaying ? '⏸️' : '▶️'}
          </button>
        </div>
      </div>

      <div className="carousel-container">
        <div className="carousel-track" style={{ transform: `translateX(-${currentIndex * 100}%)` }}>
          {photos.map((photo, index) => (
            <div key={index} className="carousel-slide">
              <img 
                src={photo} 
                alt={`${placeName} - Photo ${index + 1}`}
                loading={index === 0 ? 'eager' : 'lazy'}
                onError={(e) => {
                  e.target.style.display = 'none'
                  e.target.nextElementSibling.style.display = 'flex'
                }}
              />
              <div className="photo-error" style={{ display: 'none' }}>
                <span>❌ Failed to load image</span>
              </div>
            </div>
          ))}
        </div>

        {/* Navigation arrows */}
        {photos.length > 1 && (
          <>
            <button className="carousel-nav prev" onClick={goToPrev}>
              ‹
            </button>
            <button className="carousel-nav next" onClick={goToNext}>
              ›
            </button>
          </>
        )}

        {/* Dots indicator */}
        {photos.length > 1 && (
          <div className="carousel-dots">
            {photos.map((_, index) => (
              <button
                key={index}
                className={`carousel-dot ${index === currentIndex ? 'active' : ''}`}
                onClick={() => goToSlide(index)}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

export default function LocationDashboard({ data, prompt }) {
  const [mapLoaded, setMapLoaded] = useState(false)

  const loadGoogleMaps = useCallback(() => {
    const apiKey = process.env.NEXT_PUBLIC_GOOGLE_MAPS_API_KEY
    if (!apiKey || apiKey === 'your_google_maps_api_key_here') {
      console.warn('Google Maps API key not configured')
      return
    }

    // Check if Google Maps is already loaded
    if (window.google && window.google.maps) {
      setMapLoaded(true)
      return
    }

    // Check if script already exists
    if (document.querySelector('script[src*="maps.googleapis.com"]')) {
      // Wait for it to load
      const checkGoogleMaps = setInterval(() => {
        if (window.google && window.google.maps) {
          setMapLoaded(true)
          clearInterval(checkGoogleMaps)
        }
      }, 100)
      return
    }

    const script = document.createElement('script')
    script.src = `https://maps.googleapis.com/maps/api/js?key=${apiKey}&libraries=places`
    script.async = true
    script.defer = true
    script.onload = () => setMapLoaded(true)
    script.onerror = () => console.error('❌ Failed to load Google Maps script')
    document.head.appendChild(script)
  }, [])

  useEffect(() => {
    // Load Google Maps if not already loaded
    if (typeof window !== 'undefined' && !window.google) {
      loadGoogleMaps()
    } else if (window.google) {
      setMapLoaded(true)
    }
  }, [loadGoogleMaps])

  const initializeMap = useCallback((element, coords) => {
    if (!window.google || !window.google.maps || !element) return
    
    try {
      const mapOptions = {
        center: coords,
        zoom: 17, // Higher zoom for more detail
        mapTypeControl: true, // Enable map type control
        streetViewControl: true, // Enable street view
        fullscreenControl: true, // Enable fullscreen
        zoomControl: true, // Enable zoom controls
        gestureHandling: 'cooperative', // Better mobile interaction
        controlSize: 32, // Larger controls for better visibility
        styles: [
          // Dark theme for map
          { elementType: 'geometry', stylers: [{ color: '#212121' }] },
          { elementType: 'labels.icon', stylers: [{ visibility: 'off' }] },
          { elementType: 'labels.text.fill', stylers: [{ color: '#757575' }] },
          { elementType: 'labels.text.stroke', stylers: [{ color: '#212121' }] },
          {
            featureType: 'administrative',
            elementType: 'geometry',
            stylers: [{ color: '#757575' }]
          },
          {
            featureType: 'administrative.country',
            elementType: 'labels.text.fill',
            stylers: [{ color: '#9e9e9e' }]
          },
          {
            featureType: 'water',
            elementType: 'geometry',
            stylers: [{ color: '#000000' }]
          },
          {
            featureType: 'water',
            elementType: 'labels.text.fill',
            stylers: [{ color: '#3d3d3d' }]
          }
        ]
      }

      const map = new window.google.maps.Map(element, mapOptions)

      const marker = new window.google.maps.Marker({
        position: coords,
        map: map,
        title: data?.place_name || 'Recommended Location',
        animation: window.google.maps.Animation.DROP
      })

    } catch (error) {
      console.error('❌ Error initializing map:', error)
    }
  }, [data?.place_name])

  const renderMap = (coords) => {
    if (!mapLoaded || !window.google) {
      return (
        <div className="map-preview">
          <div style={{ textAlign: 'center' }}>
            <div style={{ marginBottom: '8px' }}>
              {!mapLoaded ? '🔄 Loading Maps...' : '📍 Map Preview'}
            </div>
            <div style={{ fontSize: '11px', opacity: 0.7 }}>
              {coords.lat.toFixed(4)}, {coords.lng.toFixed(4)}
            </div>
          </div>
        </div>
      )
    }

    return (
      <div 
        className="map-preview" 
        style={{ 
          display: 'block',
          background: 'transparent'
        }}
        ref={(element) => {
          if (element && !element.dataset.mapInitialized) {
            element.dataset.mapInitialized = 'true'
            setTimeout(() => initializeMap(element, coords), 100)
          }
        }}
      />
    )
  }

  const googleMapsUrl = (coords) => {
    return `https://www.google.com/maps/search/?api=1&query=${coords.lat},${coords.lng}`
  }

  if (!data) return null

  const {
    place_name = 'Unknown Location',
    city = 'Unknown City', 
    coordinates = { lat: 0, lng: 0 },
    description = '',
    vibe = '',
    cost_estimate = 'N/A',
    duration = 'N/A',
    best_time = 'All year',
    group_size = 'Any',
    transit = '',
    highlights = [],
    ai_score = 0,
    prompt: originalPrompt = '',
    processing_time = 0,
    category = '📍 Local Experience',
    mood = '✨ Unique Experience',
    accessibility = 'Info not available',
    price_range = 'Unknown',
    photo_urls = []
  } = data

  return (
    <div className="revolutionary-dashboard">
      {/* AI Insights Header */}
      <div className="ai-insights-header">
        <div className="ai-badge">
          <span className="ai-icon">🤖</span>
          <span>AI Confidence: {ai_score}%</span>
          <span className="processing-time">• Generated in {processing_time}s</span>
        </div>
        <div className="category-mood">
          <span className="category">{category}</span>
          <span className="mood">{mood}</span>
        </div>
      </div>

      {/* Revolutionary Grid Layout */}
      <div className="revolutionary-grid">
        {/* Main Hero Experience Card */}
        <div className="hero-experience-card">
          <div className="experience-header">
            <div className="place-info">
              <h1 className="place-title">{place_name}</h1>
              <p className="place-location">{city}</p>
              <div className="vibe-tags">
                {vibe.split('•').map((tag, index) => (
                  <span key={index} className="vibe-tag">{tag.trim()}</span>
                ))}
              </div>
            </div>
            <div className="quick-stats">
              <div className="stat-item">
                <span className="stat-label">Duration</span>
                <span className="stat-value">{duration}</span>
              </div>
              <div className="stat-item">
                <span className="stat-label">Cost</span>
                <span className="stat-value">{price_range}</span>
              </div>
            </div>
          </div>

          {/* Enhanced Map */}
          <div className="enhanced-map-container">
            {renderMap(coordinates)}
            <div className="map-overlay">
              <div className="coordinates">
                📍 {coordinates.lat.toFixed(4)}, {coordinates.lng.toFixed(4)}
              </div>
            </div>
          </div>

          {/* Map Actions - Outside the map */}
          <div className="map-actions">
            <div className="map-info">
              Interactive map • Zoom and pan to explore
            </div>
            <a 
              className="external-directions-btn"
              target="_blank" 
              rel="noopener noreferrer" 
              href={googleMapsUrl(coordinates)}
            >
              🧭 Get Directions
            </a>
          </div>

          {/* AI-Generated Description */}
          <div className="ai-description">
            <h3>🎯 Why This Place is Perfect</h3>
            <p>{description}</p>
          </div>
        </div>

        {/* Experience Highlights */}
        <div className="highlights-card">
          <h3>✨ Experience Highlights</h3>
          <div className="highlights-grid">
            {highlights.map((highlight, index) => (
              <div key={index} className="highlight-item">
                <span className="highlight-icon">⭐</span>
                <span>{highlight}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Smart Planning Assistant */}
        <div className="planning-assistant">
          <h3>🧠 Smart Planning</h3>
          <div className="planning-grid">
            <div className="planning-item">
              <span className="planning-icon">👥</span>
              <div>
                <div className="planning-label">Perfect For</div>
                <div className="planning-value">{group_size}</div>
              </div>
            </div>
            <div className="planning-item">
              <span className="planning-icon">📅</span>
              <div>
                <div className="planning-label">Best Time</div>
                <div className="planning-value">{best_time}</div>
              </div>
            </div>
            <div className="planning-item">
              <span className="planning-icon">🚀</span>
              <div>
                <div className="planning-label">Access</div>
                <div className="planning-value">{accessibility}</div>
              </div>
            </div>
          </div>
        </div>

        {/* Transportation Insights */}
        <div className="transport-insights">
          <h3>🚗 Getting There</h3>
          <p className="transport-details">{transit}</p>
          <div className="transport-actions">
            <a 
              className="transport-btn primary"
              target="_blank" 
              rel="noopener noreferrer" 
              href={googleMapsUrl(coordinates)}
            >
              📍 Open in Maps
            </a>
            <button 
              className="transport-btn secondary"
              onClick={() => navigator.clipboard.writeText(`${place_name}, ${city}`)}
            >
              📋 Copy Address
            </button>
          </div>
        </div>

        {/* AI Journey Reconstruction */}
        <div className="ai-journey-card">
          <h3>🔮 Your AI Journey</h3>
          <div className="journey-steps">
            <div className="journey-step">
              <span className="step-number">1</span>
              <div className="step-content">
                <div className="step-title">You Asked</div>
                <div className="step-description">"{prompt}"</div>
              </div>
            </div>
            <div className="journey-step">
              <span className="step-number">2</span>
              <div className="step-content">
                <div className="step-title">AI Analyzed</div>
                <div className="step-description">Searched real places + analyzed context</div>
              </div>
            </div>
            <div className="journey-step">
              <span className="step-number">3</span>
              <div className="step-content">
                <div className="step-title">Perfect Match</div>
                <div className="step-description">{ai_score}% confidence this fits your vibe</div>
              </div>
            </div>
          </div>
        </div>

        {/* Action Center */}
        <div className="action-center">
          <h3>🎯 Take Action</h3>
          <div className="action-buttons">
            <button 
              className="action-btn primary-action"
              onClick={() => window.open(googleMapsUrl(coordinates), '_blank')}
            >
              🗺️ Navigate Now
            </button>
            <button 
              className="action-btn secondary-action"
              onClick={() => alert('Booking integration coming soon!')}
            >
              📞 Contact/Book
            </button>
            <button 
              className="action-btn tertiary-action"
              onClick={() => {
                const shareText = `Check out ${place_name} in ${city} - ${description}`
                navigator.clipboard.writeText(shareText)
                alert('Recommendation copied to clipboard!')
              }}
            >
              📤 Share This
            </button>
          </div>
        </div>

        {/* Photo Carousel */}
        <div className="photo-carousel-container">
          <PhotoCarousel photos={photo_urls} placeName={place_name} />
        </div>
      </div>
    </div>
  )
}
