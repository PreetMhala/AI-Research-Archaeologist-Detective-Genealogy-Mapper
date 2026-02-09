import React from 'react'
import ReactDOM from 'react-dom/client'
import { ClerkProvider, SignedIn, SignedOut } from '@clerk/clerk-react'
import App from './App.jsx'
import LandingPage from './components/LandingPage.jsx'
import './index.css'

// Clerk publishable key from environment
const PUBLISHABLE_KEY = import.meta.env.VITE_CLERK_PUBLISHABLE_KEY

if (!PUBLISHABLE_KEY) {
    throw new Error("Missing Clerk Publishable Key")
}

ReactDOM.createRoot(document.getElementById('root')).render(
    <React.StrictMode>
        <ClerkProvider publishableKey={PUBLISHABLE_KEY}>
            {/* Show landing page when signed out */}
            <SignedOut>
                <LandingPage />
            </SignedOut>

            {/* Show main app when signed in */}
            <SignedIn>
                <App />
            </SignedIn>
        </ClerkProvider>
    </React.StrictMode>,
)
