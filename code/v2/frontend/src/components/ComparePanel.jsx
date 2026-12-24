import React from "react";

export default function ComparePanel({ options }) {
  if (options.length < 2) {
    return (
      <div className="state-box" data-testid="compare-empty">
        <h3>Add at least two options to compare</h3>
        <p className="muted">Side-by-side comparison appears once you have two or more options.</p>
      </div>
    );
  }
  const sorted = [...options].sort((a, b) => a.rank - b.rank || a.position - b.position);
  return (
    <div className="compare-grid" data-testid="compare-panel">
      {sorted.map((o) => (
        <div key={o.id} className={`card compare-col ${o.rank === 1 ? "top" : ""} ${o.is_final ? "is-final" : ""}`} data-testid="compare-col">
          <div className="compare-head">
            <span className="rank-badge">Rank #{o.rank}</span>
            <h4>{o.name}</h4>
            <div className={`score big ${o.score > 0 ? "pos" : o.score < 0 ? "neg" : "zero"}`}>{o.score > 0 ? `+${o.score}` : o.score}</div>
          </div>
          <div className="compare-sec">
            <strong className="sec-title pro">Pros</strong>
            {o.items.filter((i) => i.type === "pro").map((i) => (
              <div key={i.id} className="compare-item">{i.text} <span className="weight-pill">{i.weight}</span></div>
            ))}
            {!o.items.some((i) => i.type === "pro") && <div className="muted small">None</div>}
          </div>
          <div className="compare-sec">
            <strong className="sec-title con">Cons</strong>
            {o.items.filter((i) => i.type === "con").map((i) => (
              <div key={i.id} className="compare-item">{i.text} <span className="weight-pill">{i.weight}</span></div>
            ))}
            {!o.items.some((i) => i.type === "con") && <div className="muted small">None</div>}
          </div>
        </div>
      ))}
    </div>
  );
}
