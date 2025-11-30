import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App'
// Temporary: import the compiled Tailwind output so styles are applied immediately
import './tailwind-output.css'

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
)
