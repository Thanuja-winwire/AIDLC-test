import React, { useCallback, useEffect, useState } from "react";
import { api } from "../api.js";
import StatusBadge from "../components/StatusBadge.jsx";
import OptionCard from "../components/OptionCard.jsx";
import ComparePanel from "../components/ComparePanel.jsx";
import FinalizeDialog from "../components/FinalizeDialog.jsx";
import OutcomeForm from "../components/OutcomeForm.jsx";
import ConfirmDialog from "../components/ConfirmDialog.jsx";

export default function DecisionEditorPage({ id }) {
  const [d, setD] = useState(null);
  const [error, setError] = useState(null);
  const [banner, setBanner] = useState(null);
  const [optName, setOptName] = useState("");
  const [optErr, setOptErr] = useState(null);
  const [view, setView] = useState("options");
  const [showFinalize, setShowFinalize] = useState(false);
  const [showDelete, setShowDelete] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");

  const load = useCallback(() => {
    setError(null);
    api.getDecision(id).then((x) => { setD(x); setTitle(x.title); setDescription(x.description); }).catch((e) => setError(e));
  }, [id]);
  useEffect(load, [load]);

  // run a mutation that returns the fresh decision; conflicts show as a banner
  const mutate = async (fn) => {
    setBanner(null);
    try {
      const x = await fn();
      if (x) setD(x);
      return x;
    } catch (e) {
      if (e.status === 409) setBanner(e.message);
      throw e;
    }
  };

  if (error) {
    return (
      <div className="state-box state-error" data-testid="editor-error">
        <h3>{error.status === 404 ? "Decision not found" : "We couldn’t load this decision"}</h3>
        <p className="muted">{error.message}</p>
        <a className="btn btn-secondary" href="#/">Back to list</a>
        {error.status !== 404 && <button type="button" className="btn btn-secondary" onClick={load}>Try again</button>}
      </div>
    );
  }
  if (!d) {
    return <div className="list" data-testid="editor-loading"><div className="card skeleton tall" /><div className="card skeleton" /></div>;
  }

  const locked = d.locked;

  const saveMeta = async () => {
    if (title === d.title && description === d.description) return;
    try {
      await mutate(() => api.updateDecision(d.id, { title, description }));
    } catch (e) {
      setBanner(e.fields?.title || e.message);
      setTitle(d.title);
    }
  };

  const addOption = async (e) => {
    e.preventDefault();
    setOptErr(null);
    try {
      await mutate(() => api.addOption(d.id, optName));
      setOptName("");
    } catch (ex) {
      setOptErr(ex.fields?.name || ex.message);
    }
  };

  const doDelete = async () => {
    setDeleting(true);
    try {
      await api.deleteDecision(d.id);
      window.location.hash = "#/";
    } catch (e) {
      setBanner(e.message);
      setDeleting(false);
      setShowDelete(false);
    }
  };

  const final = d.options.find((o) => o.is_final);

  return (
    <div>
      <a href="#/" className="back-link">← All decisions</a>
      <div className="page-head editor-head">
        <div className="grow">
          <input className="title-input" value={title} onChange={(e) => setTitle(e.target.value)} onBlur={saveMeta}
                 data-testid="decision-title" aria-label="Decision title" />
          <textarea className="desc-input" rows={2} placeholder="Add context or a description (optional)…" value={description}
                    onChange={(e) => setDescription(e.target.value)} onBlur={saveMeta} data-testid="decision-description" />
        </div>
        <div className="head-actions">
          <StatusBadge status={d.status} />
          <a className="btn btn-secondary" href={`#/decisions/${d.id}/history`} data-testid="history-btn">Version history</a>
          {!locked && (
            <button type="button" className="btn btn-primary" onClick={() => setShowFinalize(true)} data-testid="finalize-btn">Save final decision</button>
          )}
          <button type="button" className="btn btn-ghost danger" onClick={() => setShowDelete(true)} data-testid="delete-decision-btn">Delete</button>
        </div>
      </div>

      {banner && <div className="banner banner-error" role="alert" data-testid="conflict-banner">{banner}</div>}

      {locked && final && (
        <div className="card final-card" data-testid="final-card">
          <div className="chip chip-final">✓ Final decision</div>
          <h2>{final.name}</h2>
          {d.rationale && <p>{d.rationale}</p>}
          <small className="muted">Decided {new Date(d.decided_at).toLocaleDateString()} · 🔒 Options are locked</small>
        </div>
      )}

      {locked && <OutcomeForm key={d.outcome ? "has" : "none"} outcome={d.outcome} onSave={(note, rating) => mutate(() => api.saveOutcome(d.id, note, rating))} />}

      <div className="tabs section-tabs">
        <button type="button" className={`tab ${view === "options" ? "active" : ""}`} onClick={() => setView("options")} data-testid="view-options">Options</button>
        <button type="button" className={`tab ${view === "compare" ? "active" : ""}`} onClick={() => setView("compare")} data-testid="view-compare">Compare</button>
      </div>

      {view === "compare" ? (
        <ComparePanel options={d.options} />
      ) : (
        <>
          {d.options.length === 0 && (
            <div className="state-box" data-testid="options-empty">
              <div className="empty-icon">⚖️</div>
              <h3>No options yet</h3>
              <p className="muted">Add at least two options, then weigh their pros and cons.</p>
            </div>
          )}
          <div className="options-grid">
            {d.options.map((o) => (
              <OptionCard key={o.id} option={o} locked={locked}
                onRename={(oid, name) => mutate(() => api.updateOption(oid, { name }))}
                onDelete={(oid) => mutate(() => api.deleteOption(oid)).catch(() => {})}
                onAddItem={(oid, data) => mutate(() => api.addItem(oid, data))}
                onUpdateItem={(iid, data) => mutate(() => api.updateItem(iid, data))}
                onDeleteItem={(iid) => mutate(() => api.deleteItem(iid)).catch(() => {})} />
            ))}
          </div>
          {!locked && (
            <form className="card add-option" onSubmit={addOption}>
              <input placeholder="New option name (e.g. Option A)" value={optName} onChange={(e) => setOptName(e.target.value)} data-testid="option-name-new" />
              <button type="submit" className="btn btn-primary" data-testid="option-add">Add option</button>
              {optErr && <small className="field-error">{optErr}</small>}
            </form>
          )}
        </>
      )}

      {showFinalize && (
        <FinalizeDialog options={d.options} onCancel={() => setShowFinalize(false)}
          onSubmit={async (optionId, rationale) => {
            await mutate(() => api.finalize(d.id, optionId, rationale));
            setShowFinalize(false);
          }} />
      )}
      {showDelete && (
        <ConfirmDialog title="Delete this decision?" busy={deleting} onCancel={() => setShowDelete(false)} onConfirm={doDelete}
          message="This permanently deletes the decision and its entire version history, including its options, pros/cons and any outcome. This can’t be undone." />
      )}
    </div>
  );
}
