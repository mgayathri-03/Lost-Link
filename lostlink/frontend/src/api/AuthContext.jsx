import React, { createContext, useContext, useEffect, useState } from "react";
import client from "./client";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  const loadUser = async () => {
    const token = localStorage.getItem("lostlink_token");
    if (!token) {
      setLoading(false);
      return;
    }
    try {
      const res = await client.get("/api/auth/me");
      setUser(res.data);
    } catch {
      localStorage.removeItem("lostlink_token");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadUser();
  }, []);

  const login = async (email, password) => {
    const res = await client.post("/api/auth/login", { email, password });
    localStorage.setItem("lostlink_token", res.data.access_token);
    await loadUser();
  };

  const register = async (name, email, password) => {
    await client.post("/api/auth/register", { name, email, password });
    await login(email, password);
  };

  const logout = () => {
    localStorage.removeItem("lostlink_token");
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => useContext(AuthContext);
