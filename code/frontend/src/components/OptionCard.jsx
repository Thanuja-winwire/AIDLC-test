import React, { useState } from "react";

export default function OptionCard({ option, locked, onRename, onDelete, onAddItem, onUpdateItem, onDeleteItem }) {
  const [type, setType] = useState("pro");
  const [text, setText] = useState("");
  const [weight, setWeight] = useState(3);
  const [err, setErr] = useState(null);
  const [busy, setBusy] = useState(false);
  const [editing, setEditing] = useState(false);
  const [name, setName] = useState(option.name);

  const add = async (e) => {
    e.preventDefault();
    setErr(null);
    setBusy(true);
    try {
      await onAddItem(option.id, { type, text, weight: Number(weight) });
      setText("");
    } catch (ex) {
      setErr(ex.fields?.text || ex.fields?.weight || ex.message);
    } finally {
      setBusy(false);
    }
  };

  const saveName = async () => {
    try {
      await onRename(option.id, name);
      setEditing(false);
    } catch (ex) {
      setErr(ex.fields?.name || ex.message);
    }
  };

  const scoreClass = option.score > 0 ? "pos" : option.score < 0 ? "neg" : "zero";

  return (
    <div className={`card option-card ${option.is_final ? "is-final" : ""}`} data-testid="option-card">
      <div className="option-head">
        <div className="option-title">
          {editing ? (
            <span className="inline-edit">
              <input value={name} onChange={(e) => setName(e.target.value)} data-testid="option-name-input" />
              <button type="button" className="btn btn-primary btn-sm" onClick={saveName}>Save</button>
              <button type="button" className="btn btn-secondary btn-sm" onClick={() => { setEditing(false); setName(option.name); }}>Cancel</button>
            </span>
          ) : (
            <h3 data-testid="option-name">{option.name}</h3>
          )}
          {option.is_final && <span className="chip chip-final">✓ Chosen</span>}
        </div>
        <div className="score-wrap">
          <span className="rank-badge" data-testid="option-rank">Rank #{option.rank}</span>
          <span className={`score ${scoreClass}`} data-testid="option-score">{option.score > 0 ? `+${option.score}` : option.score}</span>
        </div>
      </div>

      {option.items.length === 0 ? (
        <p className="muted small empty-inline">No pros or cons yet. Add one below to start scoring.</p>
      ) : (
        <ul className="items">
          {option.items.map((it) => (
            <li key={it.id} className={`item item-${it.type}`} data-testid="item-row">
              <span className="item-icon">{it.type === "pro" ? "＋" : "−"}</span>
              <span className="item-text">{it.text}</span>
              {locked ? (
                <span className="weight-pill">{it.weight}</span>
              ) : (
                <>
                  <select value={it.weight} aria-label="Weight" className="weight-select"
                          onChange={(e) => onUpdateItem(it.id, { weight: Number(e.target.value) }).catch(() => {})}>
                    {[1, 2, 3, 4, 5].map((w) => <option key={w} value={w}>{w}</option>)}
                  </select>
                  <button type="button" className="icon-btn" aria-label="Remove" data-testid="item-delete"
                          onClick={() => onDeleteItem(it.id)}>✕</button>
                </>
              )}
            </li>
          ))}
        </ul>
      )}

      {locked ? (
        <p className="locked-note small">🔒 Locked — this decision has been decided.</p>
      ) : (
        <>
          <form className="item-form" onSubmit={add}>
            <select value={type} onChange={(e) => setType(e.target.value)} data-testid="item-type" aria-label="Type">
              <option value="pro">Pro</option>
              <option value="con">Con</option>
            </select>
            <input placeholder="Add a pro or con…" value={text} onChange={(e) => setText(e.target.value)} data-testid="item-text" />
            <select value={weight} onChange={(e) => setWeight(e.target.value)} data-testid="item-weight" aria-label="Weight">
              {[1, 2, 3, 4, 5].map((w) => <option key={w} value={w}>Weight {w}</option>)}
            </select>
            <button type="submit" className="btn btn-secondary" disabled={busy} data-testid="item-add">Add</button>
          </form>
          {err && <small className="field-error">{err}</small>}
          <div className="option-foot">
            <button type="button" className="btn btn-link" onClick={() => setEditing(true)}>Rename</button>
            <button type="button" className="btn btn-link danger" data-testid="option-delete" onClick={() => onDelete(option.id)}>Remove option</button>
          </div>
        </>
      )}
    </div>
  );
}
