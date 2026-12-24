import React, { useEffect } from "react";

export default function RestoreDialog({ version, busy, error, onConfirm, onCancel }) {
  useEffect(() => {
    const on = (e) => e.key === "Escape" && onCancel();
    window.addEventListener("keydown", on);
    return () => window.removeEventListener("keydown", on);
  }, [onCancel]);

  return (
    <div className="modal-backdrop" role="presentation" onClick={onCancel}>
      <div className="modal card" role="dialog" aria-modal="true" onClick={(e) => e.stopPropagation()} data-testid="restore-dialog">
        <h3>Restore version {version}?</h3>
        <p className="muted">
          The decision will be set back to the content of version {version}, including its options and outcome. This is saved as a
          new version, so no history is lost and you can undo it by restoring another version.
        </p>
        {error && <div className="banner banner-error" role="alert">{error}</div>}
        <div className="modal-actions">
          <button type="button" className="btn btn-secondary" onClick={onCancel} data-testid="restore-cancel">Cancel</button>
          <button type="button" className="btn btn-primary" onClick={onConfirm} disabled={busy} data-testid="restore-ok">
            {busy ? "Restoring…" : "Restore this version"}
          </button>
        </div>
      </div>
    </div>
  );
}
