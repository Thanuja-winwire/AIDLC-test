import React, { useState } from "react";

export default function FinalizeDialog({ options, onSubmit, onCancel }) {
  const [optionId, setOptionId] = useState("");
  const [rationale, setRationale] = useState("");
  const [err, setErr] = useState(null);
  const [busy, setBusy] = useState(false);

  const tooFew = options.length < 2;
  const chosen = options.find((o) => o.id === Number(optionId));
  const notTop = chosen && chosen.rank !== 1;

  const submit = async (e) => {
    e.preventDefault();
    if (!optionId) return setErr("Choose an option to finalize.");
    setBusy(true);
    setErr(null);
    try {
      await onSubmit(Number(optionId), rationale);
    } catch (ex) {
      setErr(ex.fields?.rationale || ex.message);
      setBusy(false);
    }
  };

  return (
    <div className="modal-backdrop" role="presentation" onClick={onCancel}>
      <form className="modal card" role="dialog" aria-modal="true" onClick={(e) => e.stopPropagation()} onSubmit={submit} data-testid="finalize-dialog">
        <h3>Save final decision</h3>
        {tooFew ? (
          <div className="banner banner-warn">Add at least 2 options before saving a final decision.</div>
        ) : (
          <>
            <p className="muted">Choosing locks your options and pros/cons. You can still record the outcome later.</p>
            <div className="radio-list">
              {options.map((o) => (
                <label key={o.id} className={`radio ${Number(optionId) === o.id ? "selected" : ""}`}>
                  <input type="radio" name="opt" value={o.id} checked={Number(optionId) === o.id}
                         onChange={() => setOptionId(String(o.id))} data-testid="finalize-option" />
                  <span>{o.name}</span>
                  <span className="muted small">Rank #{o.rank} · score {o.score}</span>
                </label>
              ))}
            </div>
            {notTop && <div className="banner banner-info" data-testid="not-top-notice">Heads up: this option is not top-ranked. You can still choose it.</div>}
            <label className="field">
              <span>Why this choice? (optional)</span>
              <textarea rows={3} value={rationale} onChange={(e) => setRationale(e.target.value)} data-testid="rationale-input" />
            </label>
          </>
        )}
        {err && <div className="banner banner-error">{err}</div>}
        <div className="modal-actions">
          <button type="button" className="btn btn-secondary" onClick={onCancel}>Cancel</button>
          <button type="submit" className="btn btn-primary" disabled={tooFew || busy} data-testid="finalize-submit">{busy ? "Saving…" : "Save decision"}</button>
        </div>
      </form>
    </div>
  );
}
