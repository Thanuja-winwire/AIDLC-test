import React, { useCallback, useEffect, useState } from "react";
import { api } from "../api.js";
import VersionHistoryList from "../components/VersionHistoryList.jsx";
import RestoreDialog from "../components/RestoreDialog.jsx";

export default function VersionHistoryPage({ id }) {
  const [versions, setVersions] = useState(null);
  const [error, setError] = useState(null);
  const [selected, setSelected] = useState([]);
  const [restoring, setRestoring] = useState(null);
  const [busy, setBusy] = useState(false);
  const [restoreErr, setRestoreErr] = useState(null);

  const load = useCallback(() => {
    setError(null);
    api.listVersions(id).then(setVersions).catch((e) => setError(e));
  }, [id]);
  useEffect(load, [load]);

  const toggle = (n) => setSelected((s) => (s.includes(n) ? s.filter((x) => x !== n) : s.length >= 2 ? s : [...s, n]));

  const confirmRestore = async () => {
    setBusy(true);
    setRestoreErr(null);
    try {
      await api.restoreVersion(id, restoring.version_number);
      setRestoring(null);
      setSelected([]);
      load();
    } catch (e) {
      setRestoreErr(e.message);
    } finally {
      setBusy(false);
    }
  };

  const compare = () => {
    const [a, b] = [...selected].sort((x, y) => x - y);
    window.location.hash = `#/decisions/${id}/compare?from=${a}&to=${b}`;
  };

  return (
    <div>
      <a href={`#/decisions/${id}`} className="back-link">← Back to decision</a>
      <div className="page-head">
        <div>
          <h1>Version history</h1>
          <p className="muted">Every significant change is saved as a version. History is never overwritten.</p>
        </div>
        <div className="head-actions">
          <button type="button" className="btn btn-primary" disabled={selected.length !== 2} onClick={compare}
                  title={selected.length === 2 ? "Compare the two selected versions" : "Select exactly two versions to compare"}
                  data-testid="compare-btn">Compare selected ({selected.length}/2)</button>
        </div>
      </div>

      {error && (
        <div className="state-box state-error" data-testid="history-error">
          <h3>{error.status === 404 ? "Decision not found" : "We couldn’t load the history"}</h3>
          <p className="muted">{error.message}</p>
          {error.status !== 404 && <button type="button" className="btn btn-secondary" onClick={load}>Try again</button>}
        </div>
      )}
      {!error && !versions && <div className="list" data-testid="history-loading"><div className="card skeleton" /><div className="card skeleton" /></div>}
      {versions && versions.length === 0 && (
        <div className="state-box" data-testid="history-empty"><div className="empty-icon">🕘</div><h3>No versions yet</h3></div>
      )}
      {versions && versions.length > 0 && (
        <VersionHistoryList decisionId={id} versions={versions} selected={selected} onToggle={toggle}
                            onRestore={(v) => { setRestoreErr(null); setRestoring(v); }} />
      )}
      {restoring && (
        <RestoreDialog version={restoring} busy={busy} error={restoreErr} onConfirm={confirmRestore} onCancel={() => setRestoring(null)} />
      )}
    </div>
  );
}
