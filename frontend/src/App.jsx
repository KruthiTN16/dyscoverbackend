// src/App.jsx
import React from "react";
import { BrowserRouter, Routes, Route, Link } from "react-router-dom";
import Landing from "./pages/Landing.jsx";
import ParentDashboard from "./pages/ParentDashboard";

// simple header so you can navigate
function Header() {
  return (
    <header className="border-b py-4 px-6 bg-white">
      <nav className="max-w-6xl mx-auto flex items-center gap-6">
        <Link to="/" className="text-xl font-semibold">Home</Link>
        <Link to="/parent" className="text-lg">Parent</Link>
        <div className="ml-auto text-sm text-slate-600">Dyscover demo</div>
      </nav>
    </header>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <Header />
      <main>
        <Routes>
          <Route path="/" element={<Landing />} />
          <Route path="/parent" element={<ParentDashboard />} />
          {/* fallback route */}
          <Route path="*" element={<div style={{padding:40}}>Page not found — try <Link to="/">home</Link></div>} />
        </Routes>
      </main>
    </BrowserRouter>
  );
}
