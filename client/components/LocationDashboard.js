import { useState, useEffect, useCallback } from 'react'

export default function LocationDashboard({ data, prompt }) {
  const [mapLoaded, setMapLoaded] = useState(false)

  console.log('🎨 LocationDashboard received data:', data)
  console.log('🎨 LocationDashboard received prompt:', prompt)

  const loadGoogleMaps = useCallback(() => {
    const apiKey = process.env.NEXT_PUBLIC_GOOGLE_MAPS_API_KEY
    if (!apiKey || apiKey === 'your_google_maps_api_key_here') {
      console.warn('Google Maps API key not configured')
      return
    }

    // Check if Google Maps is already loaded
    if (window.google && window.google.maps) {
      console.log('📍 Google Maps already loaded')
      setMapLoaded(true)
      return
    }

    // Check if script already exists
    if (document.querySelector('script[src*="maps.googleapis.com"]')) {
      console.log('📍 Google Maps script already exists, waiting for load...')
      // Wait for it to load
      const checkGoogleMaps = setInterval(() => {
        if (window.google && window.google.maps) {
          console.log('📍 Google Maps loaded successfully')
          setMapLoaded(true)
          clearInterval(checkGoogleMaps)
        }
      }, 100)
      return
    }

    console.log('📍 Loading Google Maps script...')
    const script = document.createElement('script')
    script.src = `https://maps.googleapis.com/maps/api/js?key=${apiKey}&libraries=places`
    script.async = true
    script.defer = true
    script.onload = () => {
      console.log('📍 Google Maps script loaded successfully')
      setMapLoaded(true)
    }
    script.onerror = () => {
      console.error('❌ Failed to load Google Maps script')
    }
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
    if (!window.google || !window.google.maps || !element) {
      console.warn('⚠️ Google Maps not ready or element not available')
      return
    }
    
    console.log('🗺️ Initializing map with coordinates:', coords)
    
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

      console.log('✅ Map initialized successfully')
    } catch (error) {
      console.error('❌ Error initializing map:', error)
    }
  }, [data?.place_name])

  const renderMap = (coords) => {
    console.log('🎯 renderMap called with:', { coords, mapLoaded, hasGoogle: !!window.google })
    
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
          display: 'block', /* Ensure proper display */
          background: 'transparent' /* Remove fallback background when map loads */
        }}
        ref={(element) => {
          if (element && !element.dataset.mapInitialized) {
            console.log('🗺️ Setting up map initialization...')
            element.dataset.mapInitialized = 'true'
            // Small delay to ensure element is fully rendered
            setTimeout(() => {
              initializeMap(element, coords)
            }, 100)
          }
        }}
      />
    )
  }

  const googleMapsUrl = (coords) => {
    return `https://www.google.com/maps/search/?api=1&query=${coords.lat},${coords.lng}`
  }

  const formatCurrency = (amount) => {
    if (typeof amount === 'number') {
      return `$${amount}`
    }
    return amount || 'N/A'
  }

  if (!data) {
    console.log('⚠️ LocationDashboard: No data provided')
    return null
  }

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
    price_range = 'Unknown'
  } = data

  console.log('📍 Extracted coordinates:', coordinates)
  console.log('🏢 Place details:', { place_name, city, description })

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
      </div>
    </div>
  )
}
