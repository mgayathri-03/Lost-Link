import React from "react";
import { Link } from "react-router-dom";

export default function Home() {
  return (
    <div className="max-w-3xl mx-auto mt-20 text-center px-4">
      <h1 className="text-4xl font-extrabold text-slate-900">
        Lost something on campus? <span className="text-emerald-500">LostLink</span> can help.
      </h1>
      <p className="mt-4 text-slate-600">
        Report lost or found items and let our rule-based matching engine connect you —
        no AI, just smart database logic comparing category, keywords, location, and timing.
      </p>
      <div className="mt-8 flex justify-center gap-4">
        <Link to="/report/lost" className="bg-emerald-500 hover:bg-emerald-600 text-white px-5 py-2.5 rounded-md">
          Report a Lost Item
        </Link>
        <Link to="/report/found" className="bg-slate-800 hover:bg-slate-900 text-white px-5 py-2.5 rounded-md">
          Report a Found Item
        </Link>
      </div>
      <div className="mt-4">
        <Link to="/browse" className="text-emerald-600 underline">Browse all reports →</Link>
      </div>
    </div>
  );
}
