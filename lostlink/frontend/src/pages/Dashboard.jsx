import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import client from "../api/client";

export default function Dashboard() {
  const [items, setItems] = useState([]);
  const [matches, setMatches] = useState([]);

  const load = async () => {
    const [itemsRes, matchesRes] = await Promise.all([
      client.get("/api/items/mine"),
      client.get("/api/matches/mine"),
    ]);
    setItems(itemsRes.data);
    setMatches(matchesRes.data);
  };

  useEffect(() => { load(); }, []);

  const markRecovered = async (id) => {
    await client.post(`/api/items/${id}/mark-recovered`);
    load();
  };

  const deleteItem = async (id) => {
    if (!confirm("Delete this report?")) return;
    await client.delete(`/api/items/${id}`);
    load();
  };

  return (
    <div className="max-w-4xl mx-auto mt-8 px-4 space-y-8">
      <div>
        <h2 className="text-xl font-bold mb-3">Your reports</h2>
        {items.length === 0 && <p className="text-slate-500">You haven't reported anything yet.</p>}
        <div className="space-y-2">
          {items.map((item) => (
            <div key={item.id} className="bg-white rounded-lg shadow p-3 flex justify-between items-center">
              <div>
                <p className="font-medium">{item.title} <span className="text-xs text-slate-400">({item.item_type})</span></p>
                <p className="text-xs text-slate-500">{item.category} · {item.location} · status: {item.status}</p>
              </div>
              <div className="flex gap-2">
                {item.status !== "recovered" && (
                  <button onClick={() => markRecovered(item.id)} className="text-xs bg-emerald-500 text-white px-2 py-1 rounded">
                    Mark recovered
                  </button>
                )}
                <button onClick={() => deleteItem(item.id)} className="text-xs bg-red-500 text-white px-2 py-1 rounded">
                  Delete
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>

      <div>
        <h2 className="text-xl font-bold mb-3">Potential matches</h2>
        {matches.length === 0 && <p className="text-slate-500">No matches yet.</p>}
        <div className="space-y-2">
          {matches.map((m) => (
            <Link key={m.id} to={`/matches/${m.id}`}
              className="block bg-white rounded-lg shadow p-3 hover:ring-2 hover:ring-emerald-400">
              <p className="font-medium">Match #{m.id} — confidence {m.score}%</p>
              <p className="text-xs text-slate-500">{m.reasons} · status: {m.status}</p>
            </Link>
          ))}
        </div>
      </div>
    </div>
  );
}
