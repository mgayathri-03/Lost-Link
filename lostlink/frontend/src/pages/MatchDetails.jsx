import React, { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import client from "../api/client";
import { useAuth } from "../api/AuthContext";

export default function MatchDetails() {
  const { id } = useParams();
  const { user } = useAuth();
  const [match, setMatch] = useState(null);
  const [answer, setAnswer] = useState("");
  const [msg, setMsg] = useState("");

  const load = async () => {
    const res = await client.get(`/api/matches/${id}`);
    setMatch(res.data);
  };

  useEffect(() => { load(); }, [id]);

  if (!match) return <div className="p-8 text-center text-slate-500">Loading…</div>;

  const submitClaim = async (e) => {
    e.preventDefault();
    setMsg("");
    try {
      await client.post("/api/matches/claims", { match_id: match.id, verification_answer: answer });
      setMsg("Claim submitted. The finder will review and approve/reject it.");
    } catch (err) {
      setMsg(err.response?.data?.detail || "Failed to submit claim");
    }
  };

  return (
    <div className="max-w-xl mx-auto mt-10 p-6 bg-white rounded-xl shadow">
      <h1 className="text-2xl font-bold mb-2">Match #{match.id}</h1>
      <p className="text-slate-600 mb-1">Confidence score: <b>{match.score}%</b></p>
      <p className="text-slate-500 text-sm mb-4">Matched on: {match.reasons}</p>
      <p className="text-sm mb-4">Status: <span className="font-medium">{match.status}</span></p>

      {match.status === "confirmed" ? (
        <p className="text-emerald-600 font-medium">
          Claim approved! Coordinate the handover via in-app messages or the contact
          preference the reporter chose.
        </p>
      ) : (
        <>
          <p className="text-sm text-slate-600 mb-2">
            To protect the finder's item from false claims, describe an identifying detail
            only the true owner would know (serial number, unique mark, contents, etc.).
          </p>
          <form onSubmit={submitClaim} className="space-y-2">
            <textarea className="w-full border rounded-md p-2" placeholder="Describe the identifying detail…"
              value={answer} onChange={(e) => setAnswer(e.target.value)} required />
            <button className="bg-emerald-500 hover:bg-emerald-600 text-white rounded-md px-4 py-2">
              Submit claim
            </button>
          </form>
          {msg && <p className="text-sm mt-2 text-slate-600">{msg}</p>}
        </>
      )}
    </div>
  );
}
