# AI Location Recommender - Frontend

A Next.js frontend application for the AI-powered location recommendation system.

## Features

- 🎨 Modern dark UI with responsive design
- 🤖 Real-time AI-powered location recommendations
- 🗺️ Google Maps integration for location visualization
- 📱 Mobile-friendly responsive layout
- ⚡ Fast and lightweight Next.js framework

## Setup

### Prerequisites

- Node.js 18+ 
- npm or yarn
- Access to the Python backend server

### Installation

1. Install dependencies:
```bash
npm install
```

2. Configure environment variables:
```bash
cp .env.example .env.local
```

Edit `.env.local` with your configuration:
```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
NEXT_PUBLIC_GOOGLE_MAPS_API_KEY=your_google_maps_api_key_here
```

### Development

Start the development server:
```bash
npm run dev
```

The application will be available at `http://localhost:3000`

### Production

Build for production:
```bash
npm run build
npm start
```

## Configuration

### Environment Variables

- `NEXT_PUBLIC_API_BASE_URL`: Backend server URL (default: http://localhost:8000)
- `NEXT_PUBLIC_GOOGLE_MAPS_API_KEY`: Google Maps API key for map visualization

### Google Maps Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Enable the Maps JavaScript API
3. Create an API key
4. Add the key to your `.env.local` file

## Architecture

```
client/
├── components/           # React components
│   └── LocationDashboard.js
├── pages/               # Next.js pages
│   ├── _app.js         # App wrapper
│   ├── _document.js    # HTML document
│   └── index.js        # Main page
├── services/           # API services
│   └── api.js         # Backend API integration
├── styles/            # CSS styles
│   └── globals.css    # Global styles
└── package.json       # Dependencies
```

## API Integration

The frontend communicates with the Python backend through:

- `POST /search` - Get location recommendations
- `GET /location/:id` - Get specific location details

## Development Notes

- Uses vanilla JavaScript (no TypeScript) as requested
- Responsive design works on mobile and desktop
- Error handling for network issues and API errors
- Loading states and user feedback
- Follows the reference UI design closely

## Troubleshooting

### Common Issues

1. **Backend Connection Issues**
   - Ensure the Python backend is running on the configured port
   - Check CORS settings on the backend
   - Verify the API_BASE_URL in environment variables

2. **Google Maps Not Loading**
   - Verify the Google Maps API key is correct
   - Check that the Maps JavaScript API is enabled in Google Cloud Console
   - Ensure the API key has proper restrictions/permissions

3. **Build Issues**
   - Clear `.next` folder and `node_modules`
   - Reinstall dependencies with `npm install`
   - Check Node.js version compatibility
