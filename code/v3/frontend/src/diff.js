// Pure snapshot diff (runs in the browser). Status: "same" | "added" | "removed" | "changed".
// Shape matches VersionDiffView: { identical, fields, finalChoice, outcome, options }.
// Options are matched by stable identity (`stable_id`). Legacy (v2) snapshots have no stable_id, or
// a placeholder `legacy-{key}`; those fall back to matching by `key` (the option id at snapshot time).

const FIELDS = [
  ["title", "Title"],
  ["description", "Description"],
  ["status", "Status"],
  ["rationale", "Rationale"],
];

const norm = (v) => (v === null || v === undefined ? "" : String(v));
const isLegacy = (o) => !o.stable_id || String(o.stable_id).startsWith("legacy-");
const sid = (o) => (o.stable_id ? String(o.stable_id) : `legacy-${o.key}`);

function diffItems(a = [], b = []) {
  const key = (i) => `${i.type}\u0000${i.text}`;
  const bMap = new Map(b.map((i) => [key(i), i]));
  const aMap = new Map(a.map((i) => [key(i), i]));
  const rows = [];
  for (const i of a) {
    const o = bMap.get(key(i));
    if (!o) rows.push({ status: "removed", type: i.type, text: i.text, from: i.weight, to: null });
    else if (o.weight !== i.weight) rows.push({ status: "changed", type: i.type, text: i.text, from: i.weight, to: o.weight });
  }
  for (const i of b) {
    if (!aMap.has(key(i))) rows.push({ status: "added", type: i.type, text: i.text, from: null, to: i.weight });
  }
  return rows;
}

// Pairs options of a and b. Returns [{ a, b }] with a or b null when unmatched.
function pairOptions(aOpts = [], bOpts = []) {
  const used = new Set();
  const pairs = [];
  const byId = new Map(bOpts.map((o) => [sid(o), o]));
  const unmatchedA = [];
  for (const o of aOpts) {
    const m = byId.get(sid(o));
    if (m && !used.has(m)) {
      used.add(m);
      pairs.push({ a: o, b: m });
    } else unmatchedA.push(o);
  }
  // Legacy fallback: same key, and at least one side has no real stable id.
  for (const o of unmatchedA) {
    const m = bOpts.find((x) => !used.has(x) && x.key === o.key && (isLegacy(o) || isLegacy(x)));
    if (m) {
      used.add(m);
      pairs.push({ a: o, b: m });
    } else pairs.push({ a: o, b: null });
  }
  for (const o of bOpts) if (!used.has(o)) pairs.push({ a: null, b: o });
  return pairs;
}

const finalOf = (s) => {
  const opts = s.options || [];
  if (s.final_option_stable_id) {
    const m = opts.find((o) => o.stable_id === s.final_option_stable_id);
    if (m) return m;
  }
  return opts.find((o) => o.key === s.final_option_key) || null;
};

export function diffSnapshots(a, b) {
  a = { options: [], ...a };
  b = { options: [], ...b };
  const fields = FIELDS.map(([k, label]) => ({
    label,
    from: norm(a[k]),
    to: norm(b[k]),
    status: norm(a[k]) === norm(b[k]) ? "same" : "changed",
  }));

  const options = [];
  for (const { a: o, b: n } of pairOptions(a.options, b.options)) {
    if (o && !n) {
      options.push({ key: sid(o), status: "removed", name: o.name, items: diffItems(o.pros_cons, []) });
    } else if (!o && n) {
      options.push({ key: sid(n), status: "added", name: n.name, items: diffItems([], n.pros_cons) });
    } else {
      const items = diffItems(o.pros_cons, n.pros_cons);
      const renamed = o.name !== n.name;
      const notesChanged = norm(o.notes) !== norm(n.notes);
      options.push({
        key: sid(n),
        status: renamed || notesChanged || items.length ? "changed" : "same",
        name: n.name,
        oldName: renamed ? o.name : null,
        oldNotes: notesChanged ? norm(o.notes) : null,
        items,
      });
    }
  }

  // Compare the final choice by option identity (so a restore that re-ids rows is not a false change),
  // but show the names.
  const fa = finalOf(a), fb = finalOf(b);
  const pairedSame = fa && fb && pairOptions([fa], [fb]).some((p) => p.a && p.b);
  const finalChoice = {
    label: "Final choice",
    from: fa ? fa.name : "",
    to: fb ? fb.name : "",
    status: (!fa && !fb) || pairedSame ? (fa && fb && fa.name !== fb.name ? "changed" : "same") : "changed",
  };

  const oa = a.outcome, ob = b.outcome;
  let oStatus = "same";
  if (!oa && ob) oStatus = "added";
  else if (oa && !ob) oStatus = "removed";
  else if (oa && ob && (oa.rating !== ob.rating || norm(oa.note) !== norm(ob.note))) oStatus = "changed";
  const outcome = { status: oStatus, from: oa || null, to: ob || null };

  const identical =
    fields.every((f) => f.status === "same") &&
    finalChoice.status === "same" &&
    outcome.status === "same" &&
    options.every((o) => o.status === "same");
  return { identical, fields, finalChoice, outcome, options };
}

// Plain-language warnings about what restoring `target` over `current` will do.
export function restoreWarnings(current, target) {
  if (!current || !target) return [];
  const d = diffSnapshots(current, target);
  const out = [];
  const removed = d.options.filter((o) => o.status === "removed").map((o) => o.name);
  const added = d.options.filter((o) => o.status === "added").map((o) => o.name);
  const edited = d.options.filter((o) => o.status === "changed").length;
  if (removed.length) out.push(`${removed.length} option${removed.length > 1 ? "s" : ""} will be removed: ${removed.join(", ")}.`);
  if (added.length) out.push(`${added.length} option${added.length > 1 ? "s" : ""} will be brought back: ${added.join(", ")}.`);
  if (edited) out.push(`${edited} option${edited > 1 ? "s" : ""} will have their name, notes, pros or cons changed.`);
  const status = d.fields.find((f) => f.label === "Status");
  if (status && status.status === "changed") out.push(`Status will change from ${status.from || "none"} to ${status.to || "none"}.`);
  if (d.finalChoice.status === "changed") {
    out.push(
      d.finalChoice.to
        ? `The final choice will change to "${d.finalChoice.to}".`
        : "The final choice will be cleared."
    );
  }
  if (d.outcome.status === "removed") out.push("The saved outcome will be removed from the current decision.");
  if (d.outcome.status === "added") out.push("An outcome will be added to the decision.");
  if (d.outcome.status === "changed") out.push("The outcome note or rating will change.");
  const other = d.fields.filter((f) => f.status === "changed" && f.label !== "Status").map((f) => f.label.toLowerCase());
  if (other.length) out.push(`The ${other.join(", ")} will change.`);
  return out;
}
