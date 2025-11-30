import React from "react";
import { Link } from "react-router-dom";
import Navbar from "../components/Navbar";
import Footer from "../components/Footer";

export default function RoleSelection(){
  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />
      <main className="flex-1 max-w-4xl mx-auto px-6 py-12">
        <h2 className="text-2xl font-semibold">Who are you?</h2>
        <div className="mt-8 grid grid-cols-1 md:grid-cols-3 gap-6">
          <Link to="/register/parent" className="p-6 border rounded-lg text-center hover:shadow">
            <div className="text-3xl mb-2">👩‍👧</div>
            <div className="font-medium">Parent</div>
            <div className="text-sm text-slate-600 mt-2">Start an assessment for your child</div>
          </Link>

          <Link to="/register/student" className="p-6 border rounded-lg text-center hover:shadow">
            <div className="text-3xl mb-2">🎓</div>
            <div className="font-medium">Student</div>
            <div className="text-sm text-slate-600 mt-2">Access the AI tutor (coming soon)</div>
          </Link>

          <Link to="/register/educator" className="p-6 border rounded-lg text-center hover:shadow">
            <div className="text-3xl mb-2">🧑‍🏫</div>
            <div className="font-medium">Educator</div>
            <div className="text-sm text-slate-600 mt-2">View students and support</div>
          </Link>
        </div>
      </main>
      <Footer />
    </div>
  );
}
