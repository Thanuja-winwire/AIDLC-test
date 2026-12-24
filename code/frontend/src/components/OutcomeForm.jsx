import React, { useState } from "react";

const RATINGS = [
  { v: "good", label: "👍 Good" },
  { v: "neutral", label: "😐 Neutral" },
  { v: "bad", label: "👎 Bad" },
];

export default function OutcomeForm({ outcome, onSave }) {
  const [editing, setEditing] = useState(!outcome);
  const [note, setNote] = useState(outcome?.note || "");
  const [rating, setRating] = useState(outcome?.rating || "");
  const [err, setErr] = useState(null);
  const [busy, setBusy] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    if (!rating) return setErr("Pick a rating.");
    setBusy(true);
    setErr(null);
    try {
      await onSave(note, rating);
      setEditing(false);
    } catch (ex) {
      setErr(ex.fields?.note || ex.message);
    } finally {
      setBusy(false);
    }
  };

  if (!editing && outcome) {
    return (
      <div className="card outcome" data-testid="outcome-view">
        <div className="section-head">
          <h3>Outcome</h3>
          <button type="button" className="btn btn-secondary btn-sm" onClick={() => setEditing(true)} data-testid="outcome-edit">Edit</button>
        </div>
        <p><span className={`chip chip-${outcome.rating}`}>{RATINGS.find((r) => r.v === outcome.rating)?.label}</span></p>
        <p>{outcome.note}</p>
        <small className="muted">Reviewed {new Date(outcome.reviewed_at).toLocaleDateString()}</small>
      </div>
    );
  }

  return (
    <form className="card outcome" onSubmit={submit} data-testid="outcome-form">
      <h3>{outcome ? "Edit outcome" : "How did it turn out?"}</h3>
      <p className="muted">Record what happened so future-you can learn from it.</p>
      <div className="rating-row">
        {RATINGS.map((r) => (
          <button type="button" key={r.v} className={`rating ${rating === r.v ? "active " + r.v : ""}`}
                  onClick={() => setRating(r.v)} data-testid={`rating-${r.v}`}>{r.label}</button>
        ))}
      </div>
      <label className="field">
        <span>Outcome note</span>
        <textarea rows={4} value={note} onChange={(e) => setNote(e.target.value)} data-testid="outcome-note" />
      </label>
      {err && <small className="field-error">{err}</small>}
      <div className="row-end">
        {outcome && <button type="button" className="btn btn-secondary" onClick={() => setEditing(false)}>Cancel</button>}
        <button type="submit" className="btn btn-primary" disabled={busy} data-testid="outcome-save">{busy ? "Saving…" : "Save outcome"}</button>
      </div>
    </form>
  );
}
