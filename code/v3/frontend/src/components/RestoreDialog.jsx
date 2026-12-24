import React, { useEffect } from "react";

// `version` is the version object being restored ({ version_number, ... }) or a bare number.
// `warnings` is an optional list of plain-language effects (see restoreWarnings in diff.js).
export default function RestoreDialog({ version, warnings = [], loading = false, conflict = false, busy, error, onConfirm, onCancel, onReload }) {
  const number = version && typeof version === "object" ? version.version_number : version;

  useEffect(() => {
    const on = (e) => e.key === "Escape" && onCancel();
    window.addEventListener("keydown", on);
    return () => window.removeEventListener("keydown", on);
  }, [onCancel]);

  return (
    <div className="modal-backdrop" role="presentation" onClick={onCancel}>
      <div className="modal card" role="dialog" aria-modal="true" onClick={(e) => e.stopPropagation()} data-testid="restore-dialog">
        <h3>Restore version {number}?</h3>
        <p className="muted">
          The decision will be set back to the content of version {number}, including its options and outcome. This is saved as a
          new version, so no history is lost and you can undo it by restoring another version.
        </p>
        {loading && <p className="muted small" data-testid="restore-loading">Checking what will change…</p>}
        {!loading && warnings.length > 0 && (
          <div className="banner banner-warn" data-testid="restore-warnings">
            <strong>This restore will:</strong>
            <ul className="warn-list">
              {warnings.map((w) => <li key={w}>{w}</li>)}
            </ul>
          </div>
        )}
        {!loading && warnings.length === 0 && !error && !conflict && (
          <p className="muted small" data-testid="restore-nochange">No visible differences from the current content were found.</p>
        )}
        {conflict && (
          <div className="banner banner-warn" role="alert" data-testid="restore-conflict">
            This decision was changed by someone else while you were looking at it. Reload to see the latest history before restoring.
          </div>
        )}
        {error && !conflict && <div className="banner banner-error" role="alert">{error}</div>}
        <div className="modal-actions">
          <button type="button" className="btn btn-secondary" onClick={onCancel} data-testid="restore-cancel">Cancel</button>
          {conflict ? (
            <button type="button" className="btn btn-primary" onClick={onReload} data-testid="restore-reload">Reload</button>
          ) : (
            <button type="button" className="btn btn-primary" onClick={onConfirm} disabled={busy || loading} data-testid="restore-ok">
              {busy ? "Restoring…" : "Restore this version"}
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
