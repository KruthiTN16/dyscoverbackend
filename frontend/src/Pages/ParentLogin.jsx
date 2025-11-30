// src/pages/ParentLogin.jsx
import React, { useState } from "react";
import axios from "axios";
import { useNavigate } from "react-router-dom";

export default function ParentLogin(){
  const [form, setForm] = useState({email:"", password:""});
  const [err, setErr] = useState(null);
  const nav = useNavigate();

  function change(e){ setForm(f=>({...f,[e.target.name]: e.target.value})); }

  async function submit(e){
    e.preventDefault();
    setErr(null);
    try{
      const res = await axios.post("/api/core/token/", {email: form.email, password: form.password});
      // REST simplejwt usually expects username/password; adapt to your backend
      if (res.data.access) {
        localStorage.setItem("access", res.data.access);
        localStorage.setItem("refresh", res.data.refresh);
      }
      // set default axios header for future requests:
      axios.defaults.headers.common["Authorization"] = `Bearer ${res.data.access}`;
      nav("/dashboard/parent");
    }catch(e){
      setErr(e.response?.data || e.message);
    }
  }

  return (
    <div className="max-w-md mx-auto p-6">
      <h2>Parent Login</h2>
      <form onSubmit={submit} className="space-y-4">
        <input name="email" placeholder="Email" value={form.email} onChange={change} />
        <input type="password" name="password" placeholder="Password" value={form.password} onChange={change} />
        {err && <div className="text-red-600">{JSON.stringify(err)}</div>}
        <button type="submit" className="px-4 py-2 bg-sky-500 text-white rounded">Login</button>
      </form>
    </div>
  );
}
