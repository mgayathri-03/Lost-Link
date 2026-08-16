import React, { useEffect, useState } from "react";
import client from "../api/client";

export default function Notifications() {
  const [notifs, setNotifs] = useState([]);

  const load = async () => {
    const res = await client.get("/api/notifications");
    setNotifs(res.data);
  };

  useEffect(() => { load(); }, []);

  const markRead = async (id) => {
    await client.post(`/api/notifications/${id}/read`);
    load();
  };

  return (
    <div className="max-w-2xl mx-auto mt-8 px-4">
      <div className="flex justify-between items-center mb-4">
        <h1 className="text-2xl font-bold">Notifications</h1>
        <button
          onClick={async () => { await client.post("/api/notifications/read-all"); load(); }}
          className="text-sm text-emerald-600 underline"
        >
          Mark all read
        </button>
      </div>
      {notifs.length === 0 && <p className="text-slate-500">No notifications yet.</p>}
      <div className="space-y-2">
        {notifs.map((n) => (
          <div key={n.id}
            className={`rounded-lg p-3 shadow ${n.is_read ? "bg-white" : "bg-emerald-50 border border-emerald-200"}`}
            onClick={() => !n.is_read && markRead(n.id)}
          >
            <p className="text-sm">{n.message}</p>
            <p className="text-xs text-slate-400 mt-1">{new Date(n.created_at).toLocaleString()}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
