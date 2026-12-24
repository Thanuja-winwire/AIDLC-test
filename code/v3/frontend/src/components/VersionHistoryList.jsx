import React from "react";

const fmt = (iso) => new Date(iso).toLocaleString();

export default function VersionHistoryList({ decisionId, versions, selected, onToggle, onRestore }) {
  if (versions.length === 0) {
    return (
      <div className="state-box" data-testid="versions-empty">
        <div className="empty-icon">🕘</div>
        <h3>No versions yet</h3>
        <p className="muted">Versions appear here as you make significant changes.</p>
      </div>
    );
  }
  return (
    <ul className="version-list" data-testid="version-list">
      {versions.map((v) => (
        <li key={v.version_number} className={`card version-row ${v.is_current ? "current" : ""}`} data-testid={`version-row-${v.version_number}`}>
          <label className="version-pick">
            <input
              type="checkbox"
              checked={selected.includes(v.version_number)}
              onChange={() => onToggle(v.version_number)}
              aria-label={`Select version ${v.version_number} to compare`}
              data-testid={`version-select-${v.version_number}`}
            />
          </label>
          <div className="grow">
            <div className="version-title">
              <strong>Version {v.version_number}</strong>
              {v.is_current && <span className="chip chip-final">Current</span>}
              {v.restored_from && <span className="chip">Restored from v{v.restored_from}</span>}
            </div>
            <div>{v.change_summary}</div>
            <small className="muted">{v.author_email || "Unknown author"} · {fmt(v.created_at)}</small>
          </div>
          <div className="version-actions">
            <a className="btn btn-secondary" href={`#/decisions/${decisionId}/versions/${v.version_number}`}>View</a>
            <button
              type="button"
              className="btn btn-secondary"
              disabled={v.is_current}
              title={v.is_current ? "This is already the current version" : undefined}
              onClick={() => onRestore(v.version_number)}
              data-testid={`version-restore-${v.version_number}`}
            >
              Restore
            </button>
          </div>
        </li>
      ))}
    </ul>
  );
}
