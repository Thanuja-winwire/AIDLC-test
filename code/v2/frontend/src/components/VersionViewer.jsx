import React from "react";

export default function VersionViewer({ version }) {
  const s = version.snapshot;
  const final = s.options.find((o) => o.key === s.final_option_key);
  return (
    <div data-testid="version-viewer">
      <div className="card">
        <h2>{s.title}</h2>
        {s.description && <p>{s.description}</p>}
        <small className="muted">Status: {s.status}</small>
        {final && (
          <p className="final-line"><span className="chip chip-final">✓ Final decision</span> <strong>{final.name}</strong>{s.rationale ? ` — ${s.rationale}` : ""}</p>
        )}
      </div>
      <div className="options-grid">
        {s.options.map((o) => (
          <div className="card" key={o.key}>
            <h3>{o.name}</h3>
            {o.notes && <p className="muted">{o.notes}</p>}
            <ul className="plain-list">
              {o.pros_cons.map((i, idx) => (
                <li key={idx}>{i.type === "pro" ? "＋" : "－"} {i.text} <small className="muted">(weight {i.weight})</small></li>
              ))}
              {o.pros_cons.length === 0 && <li className="muted">No pros or cons.</li>}
            </ul>
          </div>
        ))}
        {s.options.length === 0 && <p className="muted">This version has no options.</p>}
      </div>
      {s.outcome && (
        <div className="card">
          <h3>Outcome</h3>
          <p>Rating: {s.outcome.rating}/5</p>
          {s.outcome.note && <p>{s.outcome.note}</p>}
        </div>
      )}
    </div>
  );
}
