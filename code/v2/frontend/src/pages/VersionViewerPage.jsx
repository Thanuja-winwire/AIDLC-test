import React, { useCallback, useEffect, useState } from "react";
import { api } from "../api.js";
import VersionViewer from "../components/VersionViewer.jsx";
import RestoreDialog from "../components/RestoreDialog.jsx";

export default function VersionViewerPage({ id, number }) {
  const [v, setV] = useState(null);
  const [error, setError] = useState(null);
  const [restoring, setRestoring] = useState(false);
  const [busy, setBusy] = useState(false);
  const [restoreErr, setRestoreErr] = useState(null);

  const load = useCallback(() => {
    setError(null);
    setV(null);
    api.getVersion(id, number).then(setV).catch((e) => setError(e));
  }, [id, number]);
  useEffect(load, [load]);

  const confirmRestore = async () => {
    setBusy(true);
    setRestoreErr(null);
    try {
      await api.restoreVersion(id, number);
      window.location.hash = `#/decisions/${id}/history`;
    } catch (e) {
      setRestoreErr(e.message);
      setBusy(false);
    }
  };

  if (error) {
    return (
      <div className="state-box state-error" data-testid="version-error">
        <h3>{error.status === 404 ? "Version not found" : "We couldn’t load this version"}</h3>
        <p className="muted">{error.message}</p>
        <a className="btn btn-secondary" href={`#/decisions/${id}/history`}>Back to history</a>
        {error.status !== 404 && <button type="button" className="btn btn-secondary" onClick={load}>Try again</button>}
      </div>
    );
  }
  if (!v) return <div className="list" data-testid="version-loading"><div className="card skeleton tall" /><div className="card skeleton" /></div>;

  return (
    <div>
      <a href={`#/decisions/${id}/history`} className="back-link">← Back to history</a>
      <div className="banner banner-info" data-testid="version-banner">
        Viewing version {v.version_number}{v.is_current ? " (current)" : ""}, saved {new Date(v.created_at).toLocaleString()} by {v.author_email || "unknown"}. Read-only.
      </div>
      <div className="head-actions snap-actions">
        <button type="button" className="btn btn-primary" disabled={v.is_current}
                title={v.is_current ? "This is already the current version" : "Restore this version"}
                onClick={() => { setRestoreErr(null); setRestoring(true); }} data-testid="viewer-restore">Restore this version</button>
        <a className="btn btn-secondary" href={`#/decisions/${id}/history`}>Compare with… (choose in history)</a>
      </div>
      <VersionViewer snapshot={v.snapshot} />
      {restoring && <RestoreDialog version={v} busy={busy} error={restoreErr} onConfirm={confirmRestore} onCancel={() => setRestoring(false)} />}
    </div>
  );
}
