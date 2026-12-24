import React from "react";
import { diffSnapshots } from "../diff.js";

const LABEL = { added: "Added", removed: "Removed", changed: "Changed" };

function Tag({ status }) {
  return status === "same" ? null : <span className={`diff-tag diff-${status}`}>{LABEL[status]}</span>;
}

function Row({ label, status, from, to }) {
  return (
    <div className={`diff-row diff-bg-${status}`} data-testid={`diff-field-${label.toLowerCase().replace(/\s+/g, "-")}`}>
      <div className="diff-label">{label} <Tag status={status} /></div>
      <div className="diff-cols">
        <div className={status === "changed" || status === "removed" ? "diff-old" : ""}>{from || <span className="muted">—</span>}</div>
        <div className={status === "changed" || status === "added" ? "diff-new" : ""}>{to || <span className="muted">—</span>}</div>
      </div>
    </div>
  );
}

function outcomeText(o) {
  return o ? `${o.rating}${o.note ? ` — ${o.note}` : ""}` : null;
}

export default function VersionDiffView({ from, to }) {
  const d = diffSnapshots(from.snapshot, to.snapshot);
  if (d.identical) {
    return (
      <div className="state-box" data-testid="diff-identical">
        <div className="empty-icon">✓</div>
        <h3>No differences</h3>
        <p className="muted">Version {from.version_number} and version {to.version_number} have the same content.</p>
      </div>
    );
  }
  return (
    <div data-testid="diff-view">
      <div className="diff-cols diff-head">
        <div><strong>Version {from.version_number}</strong><div className="muted small">{new Date(from.created_at).toLocaleString()} · {from.author_email}</div></div>
        <div><strong>Version {to.version_number}</strong><div className="muted small">{new Date(to.created_at).toLocaleString()} · {to.author_email}</div></div>
      </div>
      <div className="card diff-card">
        {d.fields.filter((f) => f.status !== "same").map((f) => <Row key={f.label} {...f} />)}
        {d.finalChoice.status !== "same" && <Row {...d.finalChoice} />}
        {d.outcome.status !== "same" && (
          <Row label="Outcome" status={d.outcome.status} from={outcomeText(d.outcome.from)} to={outcomeText(d.outcome.to)} />
        )}
      </div>

      {d.options.some((o) => o.status !== "same") && <h3 className="snap-heading">Options</h3>}
      {d.options.filter((o) => o.status !== "same").map((o) => (
        <div key={o.key} className={`card diff-card diff-bg-${o.status}`} data-testid={`diff-option-${o.key}`}>
          <div className="diff-label">
            <strong>{o.oldName ? `${o.oldName} → ${o.name}` : o.name}</strong> <Tag status={o.status} />
          </div>
          {o.oldNotes != null && <div className="small muted">Notes changed</div>}
          <ul className="items">
            {o.items.filter((i) => i.status !== "same").map((i, idx) => (
              <li key={idx} className={`item item-${i.type} diff-item-${i.status}`}>
                <span className="item-icon" aria-hidden="true">{i.type === "pro" ? "+" : "−"}</span>
                <span className="item-text">{i.text}</span>
                {i.status === "changed"
                  ? <span className="weight-pill">{i.from} → {i.to}</span>
                  : <span className="weight-pill">{i.to ?? i.from}</span>}
                <Tag status={i.status} />
              </li>
            ))}
          </ul>
        </div>
      ))}
    </div>
  );
}
