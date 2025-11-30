import React from "react";
import { Link } from "react-router-dom";

export default function Footer(){
  return (
    <footer className="mt-16 bg-slate-50 text-slate-700">
      <div className="max-w-6xl mx-auto px-6 py-8 grid grid-cols-1 md:grid-cols-3 gap-6">
        <div>
          <h4 className="font-semibold text-lg">Dyscover</h4>
          <p className="text-sm text-slate-600 mt-2">AI-assisted screening and personalised support for dyslexic learners.</p>
        </div>

        <div>
          <h5 className="font-medium">Resources</h5>
          <ul className="mt-3 space-y-2 text-sm">
            <li><a href="#about" className="hover:underline">What is dyslexia?</a></li>
            <li><a href="#how" className="hover:underline">How Dyscover works</a></li>
            <li><a href="#contact" className="hover:underline">Contact</a></li>
          </ul>
        </div>

        <div>
          <h5 className="font-medium">Contact</h5>
          <p className="text-sm mt-3">hello@dyscover.example</p>
          <p className="text-sm mt-1">© {new Date().getFullYear()} Dyscover</p>
        </div>
      </div>
    </footer>
  );
}
