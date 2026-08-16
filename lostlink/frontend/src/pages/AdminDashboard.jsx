import React, { useEffect, useState } from "react";
import client from "../api/client";

export default function AdminDashboard() {
  const [stats, setStats] = useState(null);
  const [items, setItems] = useState([]);
  const [reports, setReports] = useState([]);

  const load = async () => {
    const [statsRes, itemsRes, reportsRes] = await Promise.all([
      client.get("/api/admin/dashboard"),
      client.get("/api/admin/items"),
      client.get("/api/admin/reports"),
    ]);
    setStats(statsRes.data);
    setItems(itemsRes.data);
    setReports(reportsRes.data);
  };

  useEffect(() => { load(); }, []);

  const removeItem = async (id) => {
    await client.post(`/api/admin/items/${id}/remove`);
    load();
  };

  const resolveReport = async (id, dismiss) => {
    await client.post(`/api/admin/reports/${id}/resolve`, null, { params: { dismiss } });
    load();
  };

  if (!stats) return <div className="p-8 text-center text-slate-500">Loading…</div>;

  const statCards = [
    ["Total Lost", stats.total_lost],
    ["Total Found", stats.total_found],
    ["Total Matches", stats.total_matches],
    ["Recovered", stats.total_recovered],
    ["Pending", stats.total_pending],
    ["Users", stats.total_users],
    ["Open Reports", stats.open_suspicious_reports],
  ];

  return (
    <div className="max-w-5xl mx-auto mt-8 px-4 space-y-8">
      <h1 className="text-2xl font-bold">Admin dashboard</h1>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        {statCards.map(([label, value]) => (
          <div key={label} className="bg-white rounded-xl shadow p-4 text-center">
            <p className="text-2xl font-bold">{value}</p>
            <p className="text-xs text-slate-500">{label}</p>
          </div>
        ))}
      </div>

      <div>
        <h2 className="text-xl font-bold mb-3">Suspicious reports</h2>
        {reports.length === 0 && <p className="text-slate-500">None open.</p>}
        <div className="space-y-2">
          {reports.map((r) => (
            <div key={r.id} className="bg-white rounded-lg shadow p-3 flex justify-between items-center">
              <div>
                <p className="text-sm">Item #{r.item_id}: {r.reason}</p>
                <p className="text-xs text-slate-400">status: {r.status}</p>
              </div>
              {r.status === "open" && (
                <div className="flex gap-2">
                  <button onClick={() => resolveReport(r.id, false)} className="text-xs bg-amber-500 text-white px-2 py-1 rounded">
                    Mark reviewed
                  </button>
                  <button onClick={() => resolveReport(r.id, true)} className="text-xs bg-slate-400 text-white px-2 py-1 rounded">
                    Dismiss
                  </button>
                </div>
              )}
            </div>
          ))}
        </div>
      </div>

      <div>
        <h2 className="text-xl font-bold mb-3">All reports</h2>
        <div className="space-y-2 max-h-96 overflow-y-auto">
          {items.map((item) => (
            <div key={item.id} className="bg-white rounded-lg shadow p-3 flex justify-between items-center">
              <div>
                <p className="text-sm font-medium">{item.title} ({item.item_type})</p>
                <p className="text-xs text-slate-500">{item.category} · {item.location} · {item.status}</p>
              </div>
              {item.status !== "removed" && (
                <button onClick={() => removeItem(item.id)} className="text-xs bg-red-500 text-white px-2 py-1 rounded">
                  Remove
                </button>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
