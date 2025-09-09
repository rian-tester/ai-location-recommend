const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000'

class ApiError extends Error {
  constructor(message, status) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

async function fetchApi(endpoint, options = {}) {
  const url = `${API_BASE_URL}${endpoint}`
  
  const config = {
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
    ...options,
  }

  try {
    const response = await fetch(url, config)
    
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}))
      throw new ApiError(
        errorData.error || errorData.message || `HTTP ${response.status}`,
        response.status
      )
    }

    return await response.json()
  } catch (error) {
    if (error instanceof ApiError) {
      throw error
    }
    
    // Network or other errors
    throw new ApiError(
      'Unable to connect to the server. Please check your connection.',
      0
    )
  }
}

export async function searchLocation(prompt) {
  if (!prompt || typeof prompt !== 'string') {
    throw new ApiError('Please provide a valid search prompt', 400)
  }

  console.log('🔍 Making API call to:', `${API_BASE_URL}/recommend`)
  console.log('📝 Request payload:', { prompt: prompt.trim(), include_maps_data: true })

  const result = await fetchApi('/recommend', {
    method: 'POST',
    body: JSON.stringify({ 
      prompt: prompt.trim(),
      include_maps_data: true 
    }),
  })

  console.log('📦 Server response:', result)
  return result
}

export async function getLocationDetails(locationId) {
  return await fetchApi(`/location/${locationId}`)
}

export { ApiError }
