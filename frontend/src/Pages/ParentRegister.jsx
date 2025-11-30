// src/pages/ParentRegister.jsx
import React, { useState } from "react";
import axios from "axios";
import { useNavigate } from "react-router-dom";

export default function ParentRegister() {
  const [form, setForm] = useState({
    first_name: "", last_name: "", email: "", password: "", password2: "",
    child_name: "", child_age: "", child_grade: "", child_school: ""
  });
  const [error, setError] = useState(null);
  const nav = useNavigate();

  function handleChange(e){
    setForm(prev => ({...prev, [e.target.name]: e.target.value}));
  }

  async function handleSubmit(e){
    e.preventDefault();
    setError(null);
    if (form.password !== form.password2) {
      setError("Passwords do not match");
      return;
    }
    try{
      const payload = {
        first_name: form.first_name,
        last_name: form.last_name,
        email: form.email,
        password: form.password,
        role: "parent",
        child: {
          name: form.child_name,
          age: form.child_age,
          grade: form.child_grade,
          school: form.child_school
        }
      };
      const res = await axios.post("/api/core/register/", payload);
      // on success the backend can return tokens + user data
      // if it returns tokens:
      if (res.data?.access) {
        localStorage.setItem("access", res.data.access);
        localStorage.setItem("refresh", res.data.refresh);
      }
      nav("/dashboard/parent");
    }catch(err){
      setError(err.response?.data || err.message);
    }
  }

  return (
    <div className="max-w-2xl mx-auto p-6">
      <h2 className="text-2xl mb-4">Parent Registration</h2>
      <form onSubmit={handleSubmit} className="space-y-4">
        <div className="grid grid-cols-2 gap-4">
          <input name="first_name" placeholder="First name" value={form.first_name} onChange={handleChange} className="..." />
          <input name="last_name" placeholder="Last name" value={form.last_name} onChange={handleChange} className="..." />
        </div>
        <input name="email" placeholder="Email" value={form.email} onChange={handleChange} className="..." />
        <div className="grid grid-cols-2 gap-4">
          <input type="password" name="password" placeholder="Password" value={form.password} onChange={handleChange} className="..." />
          <input type="password" name="password2" placeholder="Confirm password" value={form.password2} onChange={handleChange} className="..." />
        </div>

        <hr className="my-2" />
        <h3>Child details (optional)</h3>
        <input name="child_name" placeholder="Child name" value={form.child_name} onChange={handleChange} />
        <div className="grid grid-cols-3 gap-4">
          <input name="child_age" placeholder="Age" value={form.child_age} onChange={handleChange} />
          <input name="child_grade" placeholder="Grade (e.g. 5)" value={form.child_grade} onChange={handleChange} />
          <input name="child_school" placeholder="School" value={form.child_school} onChange={handleChange} />
        </div>

        {error && <div className="text-red-600">{JSON.stringify(error)}</div>}

        <button type="submit" className="px-4 py-2 bg-emerald-500 text-white rounded">Register</button>
      </form>
    </div>
  );
}
