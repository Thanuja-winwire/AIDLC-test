import React, { useCallback, useEffect, useState } from "react";
import { api } from "../api.js";
import { restoreWarnings } from "../diff.js";
import VersionViewer from "../components/VersionViewer.jsx";
import RestoreDialog from "../components/RestoreDialog.jsx";

export default function VersionViewerPage({ id, number }) {
  const [v, setV] = useState(null);
  const [error, setError] = useState(null);
  const [restoring, setRestoring] = useState(false);
  const [warnings, setWarnings] = useState([]);
  const [planLoading, setPlanLoading] = useState(false);
  const [currentNumber, setCurrentNumber] = useState(null);
  const [busy, setBusy] = useState(false);
  const [restoreErr, setRestoreErr] = useState(null);
  const [conflict, setConflict] = useState(false);

  const load = useCallback(() => {
    setError(null);
    setV(null);
    setConflict(false);
    api.getVersion(id, number).then(setV).catch((e) => setError(e));
  }, [id, number]);
  useEffect(load, [load]);

  const startRestore = async () => {
    setRestoreErr(null);
    setConflict(false);
    setWarnings([]);
    setRestoring(true);
    setPlanLoading(true);
    try {
      // The newest version is the current one; fetch just that entry.
      const { items } = await api.listVersionsPage(id, { limit: 1, offset: 0 });
      const cn = items.length ? items[0].version_number : null;
      setCurrentNumber(cn);
      const current = cn ? await api.getVersion(id, cn) : null;
      setWarnings(restoreWarnings(current && current.snapshot, v.snapshot));
    } catch (e) {
      if (e.isConflict) setConflict(true);
      else setRestoreErr(e.message);
    } finally {
      setPlanLoading(false);
    }
  };

  const confirmRestore = async () => {
    setBusy(true);
    setRestoreErr(null);
    try {
      await api.restoreVersion(id, number, currentNumber);
      window.location.hash = `#/decisions/${id}/history`;
    } catch (e) {
      if (e.isConflict) setConflict(true);
      else setRestoreErr(e.message);
      setBusy(false);
    }
  };

  const closeDialog = () => { setRestoring(false); setConflict(false); };
  const reload = () => { setRestoring(false); load(); };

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
                onClick={startRestore} data-testid="viewer-restore">Restore this version</button>
        <a className="btn btn-secondary" href={`#/decisions/${id}/history`}>Compare with… (choose in history)</a>
      </div>
      <VersionViewer snapshot={v.snapshot} />
      {restoring && (
        <RestoreDialog version={v} warnings={warnings} loading={planLoading} conflict={conflict} busy={busy}
                       error={restoreErr} onConfirm={confirmRestore} onCancel={closeDialog} onReload={reload} />
      )}
    </div>
  );
}
