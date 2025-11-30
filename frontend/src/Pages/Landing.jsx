import React from "react";
import { Link } from "react-router-dom";

export default function Landing() {
  return (
    <div className="min-h-screen bg-white">
      {/* Hero Section */}
      <section className="max-w-6xl mx-auto px-6 pt-24 pb-16 flex flex-col md:flex-row items-center gap-16">
        
        {/* Left side */}
        <div className="flex-1">
          <h1 className="text-4xl md:text-5xl font-bold text-slate-900 leading-tight">
            Every child deserves to<br />
            <span className="text-green-600">love reading.</span>
          </h1>

          <p className="mt-6 text-lg text-slate-600 max-w-md">
            Dyscover helps parents and educators spot early signs of reading
            difficulty and get tailored support — fast, friendly, and
            research-backed.
          </p>

          <div className="mt-8 flex items-center gap-4">
            <Link
              to="/parent"
              className="px-6 py-3 bg-green-600 text-white rounded-lg shadow hover:bg-green-700 transition"
            >
              Get Started
            </Link>

            <a
              href="#how"
              className="px-6 py-3 border border-slate-300 rounded-lg hover:bg-slate-50 transition"
            >
              How it works
            </a>
          </div>

          <p className="mt-10 text-sm text-slate-500 font-medium">
            Trusted by: Schools • Clinicians • Parents
          </p>
        </div>

        {/* Right side visual */}
        <div className="flex-1">
          <div className="bg-green-100 rounded-3xl p-12 min-h-[260px] flex items-center justify-center shadow-inner">
            <div className="text-center text-green-700 font-medium">
              Illustration placeholder
            </div>
          </div>
        </div>
      </section>

      {/* Stats Section */}
      <section className="bg-slate-50 py-16">
        <div className="max-w-5xl mx-auto px-6 grid md:grid-cols-3 gap-10 text-center">
          <div>
            <p className="text-3xl font-bold text-slate-900">1 in 5</p>
            <p className="mt-2 text-slate-600">
              Children show early signs of reading difficulty
            </p>
          </div>

          <div>
            <p className="text-3xl font-bold text-slate-900">30%</p>
            <p className="mt-2 text-slate-600">
              Of struggling readers are undiagnosed
            </p>
          </div>

          <div>
            <p className="text-3xl font-bold text-slate-900">AI</p>
            <p className="mt-2 text-slate-600">
              AI-assisted screening + personalised guidance
            </p>
          </div>
        </div>
      </section>

      {/* How it works */}
      <section id="how" className="max-w-5xl mx-auto px-6 py-20">
        <h2 className="text-3xl md:text-4xl font-bold text-slate-900 mb-12">
          How Dyscover works
        </h2>

        <div className="space-y-10">
          <div>
            <p className="text-xl font-semibold text-slate-800">1. Parents complete an assessment</p>
            <p className="text-slate-600 mt-2">
              Quick and research-backed questionnaires help identify areas of concern.
            </p>
          </div>

          <div>
            <p className="text-xl font-semibold text-slate-800">2. AI analyzes early signs</p>
            <p className="text-slate-600 mt-2">
              Our machine learning models process questionnaire data and parent concerns.
            </p>
          </div>

          <div>
            <p className="text-xl font-semibold text-slate-800">3. Personalised support</p>
            <p className="text-slate-600 mt-2">
              You receive risk insights, recommendations, and expert connections.
            </p>
          </div>
        </div>
      </section>
    </div>
  );
}
