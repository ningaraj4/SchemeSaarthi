import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { GoogleOAuthProvider } from '@react-oauth/google'
import './index.css'
import App from './App.jsx'
import { registerServiceWorker } from './utils/notifications.js'

// Register SW once on boot (notifications + future offline support)
registerServiceWorker()

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <GoogleOAuthProvider clientId={import.meta.env.VITE_GOOGLE_CLIENT_ID || "mock-client-id-for-testing"}>
      <App />
    </GoogleOAuthProvider>
  </StrictMode>,
)
