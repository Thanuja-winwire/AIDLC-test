import React, { useCallback, useEffect, useState } from "react";
import { api } from "../api.js";
import { restoreWarnings } from "../diff.js";
import VersionHistoryList from "../components/VersionHistoryList.jsx";
import RestoreDialog from "../components/RestoreDialog.jsx";

const PAGE = 20;

export default function VersionHistoryPage({ id }) {
  const [versions, setVersions] = useState(null);
  const [total, setTotal] = useState(0);
  const [error, setError] = useState(null);
  const [moreBusy, setMoreBusy] = useState(false);
  const [moreErr, setMoreErr] = useState(null);
  const [selected, setSelected] = useState([]);
  const [restoring, setRestoring] = useState(null);
  const [warnings, setWarnings] = useState([]);
  const [planLoading, setPlanLoading] = useState(false);
  const [busy, setBusy] = useState(false);
  const [restoreErr, setRestoreErr] = useState(null);
  const [conflict, setConflict] = useState(false);

  const load = useCallback(() => {
    setError(null);
    setConflict(false);
    api.listVersionsPage(id, { limit: PAGE, offset: 0 })
      .then(({ items, total: t }) => { setVersions(items); setTotal(t); })
      .catch((e) => setError(e));
  }, [id]);
  useEffect(load, [load]);

  const loadMore = async () => {
    setMoreBusy(true);
    setMoreErr(null);
    try {
      const { items, total: t } = await api.listVersionsPage(id, { limit: PAGE, offset: versions.length });
      setVersions((cur) => {
        const seen = new Set(cur.map((v) => v.version_number));
        return [...cur, ...items.filter((v) => !seen.has(v.version_number))];
      });
      setTotal(t);
    } catch (e) {
      setMoreErr(e.message);
    } finally {
      setMoreBusy(false);
    }
  };

  const toggle = (n) => setSelected((s) => (s.includes(n) ? s.filter((x) => x !== n) : s.length >= 2 ? s : [...s, n]));

  const currentNumber = () => {
    const cur = (versions || []).find((v) => v.is_current);
    return cur ? cur.version_number : null;
  };

  const startRestore = async (v) => {
    setRestoreErr(null);
    setConflict(false);
    setWarnings([]);
    setRestoring(v);
    setPlanLoading(true);
    try {
      const cn = currentNumber();
      const [target, current] = await Promise.all([api.getVersion(id, v.version_number), cn ? api.getVersion(id, cn) : null]);
      setWarnings(restoreWarnings(current && current.snapshot, target.snapshot));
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
      await api.restoreVersion(id, restoring.version_number, currentNumber());
      setRestoring(null);
      setSelected([]);
      load();
    } catch (e) {
      if (e.isConflict) setConflict(true);
      else setRestoreErr(e.message);
    } finally {
      setBusy(false);
    }
  };

  const closeDialog = () => { setRestoring(null); setConflict(false); };
  const reload = () => { setRestoring(null); setSelected([]); load(); };

  const compare = () => {
    const [a, b] = [...selected].sort((x, y) => x - y);
    window.location.hash = `#/decisions/${id}/compare?from=${a}&to=${b}`;
  };

  const hasMore = versions && versions.length < total;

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
        <>
          <VersionHistoryList decisionId={id} versions={versions} selected={selected} onToggle={toggle} onRestore={startRestore} />
          <div className="pager" data-testid="history-pager">
            <span className="muted small">Showing {versions.length} of {total} versions</span>
            {hasMore && (
              <button type="button" className="btn btn-secondary" onClick={loadMore} disabled={moreBusy} data-testid="load-more">
                {moreBusy ? "Loading…" : "Load more"}
              </button>
            )}
          </div>
          {moreErr && <div className="banner banner-error" role="alert">{moreErr}</div>}
        </>
      )}
      {restoring && (
        <RestoreDialog version={restoring} warnings={warnings} loading={planLoading} conflict={conflict} busy={busy}
                       error={restoreErr} onConfirm={confirmRestore} onCancel={closeDialog} onReload={reload} />
      )}
    </div>
  );
}
