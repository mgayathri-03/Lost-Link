import React, { useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import client from "../api/client";

export default function ReportItem() {
  const { type } = useParams(); // "lost" | "found"
  const navigate = useNavigate();
  const [form, setForm] = useState({
    title: "", category: "", description: "", private_details: "",
    location: "", event_datetime: "", contact_preference: "in_app",
  });
  const [photo, setPhoto] = useState(null);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      let photo_url = null;
      if (photo) {
        const fd = new FormData();
        fd.append("file", photo);
        const upRes = await client.post("/api/uploads/photo", fd, {
          headers: { "Content-Type": "multipart/form-data" },
        });
        photo_url = upRes.data.photo_url;
      }

      const res = await client.post("/api/items", {
        ...form,
        item_type: type,
        event_datetime: new Date(form.event_datetime).toISOString(),
        photo_url,
      });
      navigate(`/browse?highlight=${res.data.id}`);
    } catch (err) {
      setError(err.response?.data?.detail || "Something went wrong");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="max-w-xl mx-auto mt-10 p-6 bg-white rounded-xl shadow">
      <h1 className="text-2xl font-bold mb-1 capitalize">Report a {type} item</h1>
      <p className="text-sm text-slate-500 mb-4">
        Keep the public description generic. Put any serial numbers or unique marks in
        "Private identifying details" — that's only used for the verification/claim process.
      </p>
      <form onSubmit={submit} className="space-y-3">
        <input className="w-full border rounded-md p-2" placeholder="Item title (e.g. Black water bottle)"
          value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} required />
        <input className="w-full border rounded-md p-2" placeholder="Category (e.g. bottle, electronics, keys)"
          value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })} required />
        <textarea className="w-full border rounded-md p-2" placeholder="Public description"
          value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} required />
        <textarea className="w-full border rounded-md p-2" placeholder="Private identifying details (not shown publicly)"
          value={form.private_details} onChange={(e) => setForm({ ...form, private_details: e.target.value })} />
        <input className="w-full border rounded-md p-2" placeholder="Location"
          value={form.location} onChange={(e) => setForm({ ...form, location: e.target.value })} required />
        <input className="w-full border rounded-md p-2" type="datetime-local"
          value={form.event_datetime} onChange={(e) => setForm({ ...form, event_datetime: e.target.value })} required />
        <select className="w-full border rounded-md p-2" value={form.contact_preference}
          onChange={(e) => setForm({ ...form, contact_preference: e.target.value })}>
          <option value="in_app">Contact via in-app messages</option>
          <option value="email">Contact via email (revealed after claim approval)</option>
        </select>
        <input className="w-full" type="file" accept="image/*" onChange={(e) => setPhoto(e.target.files[0])} />
        {error && <p className="text-red-600 text-sm">{error}</p>}
        <button disabled={submitting} className="w-full bg-emerald-500 hover:bg-emerald-600 text-white rounded-md py-2">
          {submitting ? "Submitting…" : "Submit report"}
        </button>
      </form>
    </div>
  );
}
