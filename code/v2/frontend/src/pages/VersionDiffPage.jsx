import React, { useCallback, useEffect, useState } from "react";
import { api } from "../api.js";
import VersionDiffView from "../components/VersionDiffView.jsx";

export default function VersionDiffPage({ id, a, b }) {
  const [pair, setPair] = useState(null);
  const [error, setError] = useState(null);

  const load = useCallback(() => {
    setError(null);
    setPair(null);
    Promise.all([api.getVersion(id, a), api.getVersion(id, b)]).then(setPair).catch(setError);
  }, [id, a, b]);
  useEffect(load, [load]);

  return (
    <div>
      <a href={`#/decisions/${id}/versions`} className="back-link">← Version history</a>
      <div className="page-head">
        <div className="grow">
          <h1>Compare versions {a} and {b}</h1>
          <p className="muted">Changes from version {a} to version {b}.</p>
        </div>
      </div>
      {error && (
        <div className="state-box state-error" data-testid="diff-error">
          <h3>{error.status === 404 ? "Version not found" : "We couldn’t load the comparison"}</h3>
          <p className="muted">{error.message}</p>
          {error.status !== 404 && <button type="button" className="btn btn-secondary" onClick={load}>Try again</button>}
        </div>
      )}
      {!error && !pair && <div className="list" data-testid="diff-loading"><div className="card skeleton tall" /></div>}
      {pair && <VersionDiffView from={pair[0]} to={pair[1]} />}
    </div>
  );
}
