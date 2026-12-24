import React, { useCallback, useEffect, useRef, useState } from "react";
import { api } from "../api.js";
import StatusBadge from "../components/StatusBadge.jsx";

const TABS = ["All", "Draft", "Decided", "Reviewed"];
const RATING_ICON = { good: "👍 Good", neutral: "😐 Neutral", bad: "👎 Bad" };

const fmt = (iso) => (iso ? new Date(iso).toLocaleDateString(undefined, { year: "numeric", month: "short", day: "numeric" }) : "");

export default function DecisionListPage() {
  const [tab, setTab] = useState("All");
  const [search, setSearch] = useState("");
  const [q, setQ] = useState("");
  const [rows, setRows] = useState(null);
  const [error, setError] = useState(null);
  const [showNew, setShowNew] = useState(false);
  const [title, setTitle] = useState("");
  const [formErr, setFormErr] = useState(null);
  const [busy, setBusy] = useState(false);
  const titleRef = useRef(null);

  useEffect(() => {
    if (showNew && titleRef.current) titleRef.current.focus();
  }, [showNew]);

  useEffect(() => {
    const t = setTimeout(() => setQ(search.trim()), 250);
    return () => clearTimeout(t);
  }, [search]);

  const load = useCallback(() => {
    setRows(null);
    setError(null);
    api.listDecisions(tab, q).then(setRows).catch((e) => setError(e.message));
  }, [tab, q]);

  useEffect(load, [load]);

  const create = async (e) => {
    e.preventDefault();
    setFormErr(null);
    setBusy(true);
    try {
      const d = await api.createDecision(title, "");
      window.location.hash = `#/decisions/${d.id}`;
    } catch (err) {
      setFormErr(err.fields?.title || err.message);
    } finally {
      setBusy(false);
    }
  };

  const filtered = tab !== "All" || q;

  return (
    <div>
      <div className="page-head">
        <div>
          <h1>Your decisions</h1>
          <p className="muted">Record, compare, decide, and review.</p>
        </div>
        <button type="button" className="btn btn-primary" onClick={() => setShowNew(true)} data-testid="new-decision-btn">
          + New decision
        </button>
      </div>

      {showNew && (
        <form className="card new-card" onSubmit={create} data-testid="new-decision-form">
          <label className="field">
            <span>What are you deciding?</span>
            <input ref={titleRef} value={title} onChange={(e) => setTitle(e.target.value)} placeholder="e.g. Which job offer should I take?"
                   data-testid="new-decision-title" className={formErr ? "invalid" : ""} />
            {formErr && <small className="field-error">{formErr}</small>}
          </label>
          <div className="row-end">
            <button type="button" className="btn btn-secondary" onClick={() => { setShowNew(false); setFormErr(null); setTitle(""); }}>Cancel</button>
            <button type="submit" className="btn btn-primary" disabled={busy} data-testid="new-decision-submit">{busy ? "Creating…" : "Create"}</button>
          </div>
        </form>
      )}

      <div className="toolbar">
        <div className="tabs" role="tablist">
          {TABS.map((t) => (
            <button type="button" key={t} role="tab" aria-selected={tab === t} className={`tab ${tab === t ? "active" : ""}`}
                    onClick={() => setTab(t)} data-testid={`tab-${t.toLowerCase()}`}>{t}</button>
          ))}
        </div>
        <input className="search" type="search" placeholder="Search titles…" value={search}
               onChange={(e) => setSearch(e.target.value)} data-testid="search-input" />
      </div>

      {error && (
        <div className="state-box state-error" data-testid="list-error">
          <h3>We couldn’t load your decisions</h3>
          <p className="muted">{error}</p>
          <button type="button" className="btn btn-secondary" onClick={load}>Try again</button>
        </div>
      )}

      {!error && rows === null && (
        <div className="list" data-testid="list-loading">
          {[0, 1, 2].map((i) => <div key={i} className="card skeleton" />)}
        </div>
      )}

      {!error && rows && rows.length === 0 && (
        <div className="state-box" data-testid="list-empty">
          <div className="empty-icon">📓</div>
          <h3>{filtered ? "No decisions match" : "Record your first decision"}</h3>
          <p className="muted">
            {filtered ? "Try a different filter or search term." : "Capture the options, weigh the pros and cons, and come back later to see how it went."}
          </p>
          {!filtered && <button type="button" className="btn btn-primary" onClick={() => setShowNew(true)}>Record your first decision</button>}
        </div>
      )}

      {!error && rows && rows.length > 0 && (
        <div className="list">
          {rows.map((d) => (
            <a key={d.id} className="card decision-row" href={`#/decisions/${d.id}`} data-testid="decision-row">
              <div className="row-main">
                <h3>{d.title}</h3>
                <p className="muted">
                  {d.option_count} option{d.option_count === 1 ? "" : "s"}
                  {d.final_option_name && <> · Chose <strong>{d.final_option_name}</strong></>}
                  {d.outcome_rating && <> · {RATING_ICON[d.outcome_rating]}</>}
                </p>
              </div>
              <div className="row-side">
                <StatusBadge status={d.status} />
                <small className="muted">{fmt(d.created_at)}</small>
              </div>
            </a>
          ))}
        </div>
      )}
    </div>
  );
}
