import React from "react";

const LABELS = { Draft: "Draft", Decided: "Decided", Reviewed: "Reviewed" };

export default function StatusBadge({ status }) {
  return (
    <span className={`badge badge-${status.toLowerCase()}`} data-testid="status-badge">
      <span className="dot" /> {LABELS[status] || status}
    </span>
  );
}
