import { useState, useCallback } from 'react'
import Head from 'next/head'
import LocationDashboard from '../components/LocationDashboard'
import { searchLocation } from '../services/api'

// Helper functions to derive enhanced insights
const deriveCategory = (placeName, highlights) => {
  const name = placeName.toLowerCase()
  const highlightText = highlights.join(' ').toLowerCase()
  
  if (name.includes('coffee') || name.includes('cafe')) return '☕ Café & Coffee'
  if (name.includes('restaurant') || highlightText.includes('cuisine')) return '🍽️ Restaurant'
  if (name.includes('hotel') || name.includes('resort')) return '🏨 Accommodation'
  if (name.includes('park') || name.includes('beach')) return '🌿 Nature & Outdoors'
  if (name.includes('museum') || name.includes('gallery')) return '🎨 Culture & Arts'
  if (highlightText.includes('shop') || highlightText.includes('market')) return '🛍️ Shopping'
  return '📍 Local Experience'
}

const deriveMood = (vibe) => {
  const v = vibe.toLowerCase()
  if (v.includes('romantic')) return '💕 Romantic'
  if (v.includes('cozy') || v.includes('comfortable')) return '🏠 Cozy & Welcoming'
  if (v.includes('adventure') || v.includes('exciting')) return '⚡ Adventurous'
  if (v.includes('peaceful') || v.includes('quiet')) return '🧘 Peaceful'
  if (v.includes('traditional')) return '🏛️ Traditional & Authentic'
  if (v.includes('modern')) return '🌟 Modern & Trendy'
  return '✨ Unique Experience'
}

const deriveAccessibility = (transit) => {
  if (!transit) return 'Info not available'
  const t = transit.toLowerCase()
  if (t.includes('public transportation') || t.includes('metro') || t.includes('bus')) return '🚌 Excellent Public Transport'
  if (t.includes('ride-sharing') || t.includes('taxi')) return '🚗 Easy Ride Access'
  if (t.includes('walking') || t.includes('walk')) return '🚶 Walking Friendly'
  if (t.includes('car') || t.includes('drive')) return '🚙 Car Recommended'
  return '🗺️ Multiple Options'
}

const derivePriceRange = (cost) => {
  if (!cost) return 'Unknown'
  const c = cost.toLowerCase()
  if (c.includes('$$$') || c.includes('expensive') || c.includes('luxury')) return '💎 Premium Experience'
  if (c.includes('$$') || c.includes('moderate')) return '💰 Great Value'
  if (c.includes('$') || c.includes('budget') || c.includes('cheap')) return '💵 Budget Friendly'
  return cost
}

export default function Home() {
  const [prompt, setPrompt] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)

  const handleSearch = useCallback(async () => {
    if (!prompt.trim()) {
      return
    }

    setIsLoading(true)
    setError(null)
    setResult(null)

    try {
      const response = await searchLocation(prompt)
      console.log('🎯 API Response:', response)
      
      // Handle the server response structure
      if (response.success && response.recommendations && response.recommendations.length > 0) {
        // Take the first recommendation and use ALL the rich data from server
        const recommendation = response.recommendations[0]
        const transformedData = {
          // Core location info
          place_name: recommendation.place,
          city: recommendation.city,
          coordinates: recommendation.coords,
          
          // Rich descriptive content
          description: recommendation.description, // Full AI-generated description
          vibe: recommendation.vibe,
          
          // Practical details
          cost_estimate: recommendation.cost,
          duration: recommendation.duration,
          best_time: recommendation.best_time || 'All year',
          group_size: recommendation.group_size || 'Any',
          transit: recommendation.transit,
          
          // AI insights
          highlights: recommendation.highlights || [],
          ai_score: recommendation.score,
          
          // Meta info for enhanced display
          prompt: response.prompt,
          processing_time: response.processing_time,
          
          // Enhanced data we can derive
          category: deriveCategory(recommendation.place, recommendation.highlights),
          mood: deriveMood(recommendation.vibe),
          accessibility: deriveAccessibility(recommendation.transit),
          price_range: derivePriceRange(recommendation.cost)
        }
        console.log('🔄 Transformed data:', transformedData)
        setResult(transformedData)
      } else {
        setError('No recommendations found for your request')
      }
    } catch (err) {
      console.error('Search error:', err)
      setError(err.message || 'Failed to get location recommendations')
    } finally {
      setIsLoading(false)
    }
  }, [prompt])

  const handleKeyPress = useCallback((e) => {
    if (e.key === 'Enter') {
      handleSearch()
    }
  }, [handleSearch])

  return (
    <>
      <Head>
        <title>AI Location Recommender</title>
        <meta name="description" content="AI-powered location recommendations" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
      </Head>

      <div className="app">
        <header className="topbar">
          <div className="brand">ai•locate</div>
          <div className="subtitle">AI-powered location recommender</div>
        </header>

        <main className="main">
          <section className="input-panel">
            <label htmlFor="prompt" className="label">
              Tell me what you want (e.g. "eat satay in east java")
            </label>
            <div className="input-row">
              <input
                id="prompt"
                className="prompt-input"
                placeholder="Type a trip idea or vibe..."
                value={prompt}
                onChange={(e) => setPrompt(e.target.value)}
                onKeyPress={handleKeyPress}
                disabled={isLoading}
              />
              <button
                className="btn-primary"
                onClick={handleSearch}
                disabled={isLoading || !prompt.trim()}
              >
                {isLoading ? 'Finding...' : 'Find places'}
              </button>
            </div>
            <div className="hint">
              Powered by AI and Google Maps integration
            </div>
          </section>

          <section className={`answer-area ${!result && !error && !isLoading ? 'empty' : ''}`}>
            {!result && !error && !isLoading && (
              <div className="empty-state">
                <div className="empty-title">Your recommendations will appear here</div>
                <div className="empty-sub">Enter a prompt and click "Find places"</div>
              </div>
            )}

            {isLoading && (
              <div className="loading-state">
                <div style={{ fontWeight: 600 }}>Thinking...</div>
                <div className="loader"></div>
              </div>
            )}

            {error && (
              <div className="error-state">
                <div className="error-title">Oops! Something went wrong</div>
                <div className="error-message">{error}</div>
              </div>
            )}

            {result && (
              <LocationDashboard data={result} prompt={prompt} />
            )}
          </section>
        </main>

        <footer className="footer">
          <small>Powered by AI • Real-time location recommendations</small>
        </footer>
      </div>
    </>
  )
}
