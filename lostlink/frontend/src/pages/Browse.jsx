import React, { useEffect, useState } from "react";
import client, { API_BASE } from "../api/client";

export default function Browse() {
  const [items, setItems] = useState([]);
  const [filters, setFilters] = useState({ item_type: "", category: "", location: "", q: "" });
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
    const params = Object.fromEntries(Object.entries(filters).filter(([, v]) => v));
    const res = await client.get("/api/items", { params });
    setItems(res.data);
    setLoading(false);
  };

  useEffect(() => { load(); }, []); // eslint-disable-line

  const submitFilters = (e) => { e.preventDefault(); load(); };

  return (
    <div className="max-w-5xl mx-auto mt-8 px-4">
      <h1 className="text-2xl font-bold mb-4">Browse lost & found reports</h1>
      <form onSubmit={submitFilters} className="grid grid-cols-2 md:grid-cols-5 gap-2 mb-6">
        <select className="border rounded-md p-2" value={filters.item_type}
          onChange={(e) => setFilters({ ...filters, item_type: e.target.value })}>
          <option value="">All types</option>
          <option value="lost">Lost</option>
          <option value="found">Found</option>
        </select>
        <input className="border rounded-md p-2" placeholder="Category"
          value={filters.category} onChange={(e) => setFilters({ ...filters, category: e.target.value })} />
        <input className="border rounded-md p-2" placeholder="Location"
          value={filters.location} onChange={(e) => setFilters({ ...filters, location: e.target.value })} />
        <input className="border rounded-md p-2 col-span-2" placeholder="Keyword search"
          value={filters.q} onChange={(e) => setFilters({ ...filters, q: e.target.value })} />
        <button className="bg-emerald-500 hover:bg-emerald-600 text-white rounded-md p-2 col-span-2 md:col-span-1">
          Search
        </button>
      </form>

      {loading ? (
        <p className="text-slate-500">Loading…</p>
      ) : items.length === 0 ? (
        <p className="text-slate-500">No reports match your filters.</p>
      ) : (
        <div className="grid md:grid-cols-3 gap-4">
          {items.map((item) => (
            <div key={item.id} className="bg-white rounded-xl shadow p-4">
              {item.photo_url && (
                <img src={`${API_BASE}${item.photo_url}`} alt={item.title}
                  className="w-full h-40 object-cover rounded-md mb-3" />
              )}
              <div className="flex justify-between items-start">
                <h3 className="font-semibold">{item.title}</h3>
                <span className={`text-xs px-2 py-0.5 rounded-full ${
                  item.item_type === "lost" ? "bg-red-100 text-red-700" : "bg-emerald-100 text-emerald-700"
                }`}>
                  {item.item_type}
                </span>
              </div>
              <p className="text-sm text-slate-500">{item.category} · {item.location}</p>
              <p className="text-sm mt-1">{item.description}</p>
              <p className="text-xs text-slate-400 mt-2">
                {new Date(item.event_datetime).toLocaleString()}
              </p>
              <p className="text-xs mt-1 font-medium text-slate-600">Status: {item.status}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
