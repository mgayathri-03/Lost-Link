import React from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../api/AuthContext";

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  return (
    <nav className="bg-slate-900 text-white px-6 py-3 flex items-center justify-between">
      <Link to="/" className="text-xl font-bold tracking-tight">
        Lost<span className="text-emerald-400">Link</span>
      </Link>
      <div className="flex items-center gap-5 text-sm">
        <Link to="/browse" className="hover:text-emerald-400">Browse</Link>
        {user && (
          <>
            <Link to="/report/lost" className="hover:text-emerald-400">Report Lost</Link>
            <Link to="/report/found" className="hover:text-emerald-400">Report Found</Link>
            <Link to="/dashboard" className="hover:text-emerald-400">Dashboard</Link>
            <Link to="/notifications" className="hover:text-emerald-400">Notifications</Link>
            {user.role === "admin" && (
              <Link to="/admin" className="hover:text-emerald-400">Admin</Link>
            )}
            <button
              onClick={() => { logout(); navigate("/"); }}
              className="bg-emerald-500 hover:bg-emerald-600 px-3 py-1.5 rounded-md"
            >
              Log out
            </button>
          </>
        )}
        {!user && (
          <>
            <Link to="/login" className="hover:text-emerald-400">Log in</Link>
            <Link to="/register" className="bg-emerald-500 hover:bg-emerald-600 px-3 py-1.5 rounded-md">
              Sign up
            </Link>
          </>
        )}
      </div>
    </nav>
  );
}
