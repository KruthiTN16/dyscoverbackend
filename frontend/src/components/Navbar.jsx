import React, { useEffect, useRef } from "react";
import logoSvgRaw from "../assets/logo.svg?raw";

/**
 * Navbar that inlines the exact logo.svg markup.
 * - Uses the raw file contents and injects into DOM.
 * - Removes width/height attributes so viewBox controls scaling.
 * - Sets the visible height to 72px (change if you want larger).
 */
export default function Navbar() {
  const logoRef = useRef(null);

  useEffect(() => {
    if (!logoRef.current) return;
    // Insert raw SVG markup
    logoRef.current.innerHTML = logoSvgRaw;

    // Sanitize/adjust the inlined SVG so it scales from viewBox
    const svg = logoRef.current.querySelector("svg");
    if (svg) {
      svg.removeAttribute("width");
      svg.removeAttribute("height");
      svg.setAttribute("preserveAspectRatio", "xMidYMid meet");
      // explicitly set CSS sizing so it is visible and consistent
      svg.style.height = "72px";
      svg.style.width = "auto";
      svg.style.display = "block";
      svg.style.verticalAlign = "middle";
    }
    // if you'd like to debug, uncomment:
    // console.log("Inlined logo.svg markup injected");
  }, []);

  return (
    <header className="w-full sticky top-0 z-50 bg-white/95 backdrop-blur-sm" style={{ boxShadow: "0 2px 8px rgba(15,23,42,0.06)" }}>
      <div className="max-w-6xl mx-auto px-6 py-3 flex items-center gap-4">
        {/* LEFT: exact inlined logo.svg markup */}
        <a href="/" className="flex items-center flex-shrink-0" aria-label="Home" style={{ display: "flex", alignItems: "center" }}>
          <span ref={logoRef} aria-hidden="true" style={{ display: "inline-block", lineHeight: 0 }} />
        </a>

        {/* CENTER: navigation */}
        <nav className="flex-1 flex items-center justify-center md:justify-start">
          <ul className="flex gap-6 text-slate-700 text-sm font-medium">
            <li><a href="#how" className="hover:text-slate-900">How it works</a></li>
            <li><a href="#stats" className="hover:text-slate-900">Stats</a></li>
            <li><a href="#contact" className="hover:text-slate-900">Contact</a></li>
          </ul>
        </nav>

        {/* RIGHT: CTA */}
        <div className="flex items-center justify-end flex-shrink-0">
          <a
            href="/roles"
            id="cta-get-started"
            className="inline-flex items-center justify-center px-5 py-2 min-w-[140px] flex-shrink-0 rounded-lg text-sm font-semibold text-white shadow-md"
            style={{
              background: "linear-gradient(90deg,#34D399,#06B6D4)",
              boxShadow: "0 8px 20px rgba(6,95,70,0.12)",
              zIndex: 9999,
              position: "relative"
            }}
            aria-label="Get Started"
          >
            Get Started
          </a>
        </div>
      </div>
    </header>
  );
}
