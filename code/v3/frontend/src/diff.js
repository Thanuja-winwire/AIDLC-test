// Pure snapshot diff (runs in the browser). Status: "same" | "added" | "removed" | "changed".
// Shape matches VersionDiffView: { identical, fields, finalChoice, outcome, options }.

const FIELDS = [
  ["title", "Title"],
  ["description", "Description"],
  ["status", "Status"],
  ["rationale", "Rationale"],
];

const norm = (v) => (v === null || v === undefined ? "" : String(v));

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

export function diffSnapshots(a, b) {
  const fields = FIELDS.map(([k, label]) => ({
    label,
    from: norm(a[k]),
    to: norm(b[k]),
    status: norm(a[k]) === norm(b[k]) ? "same" : "changed",
  }));

  const aOpts = new Map(a.options.map((o) => [o.key, o]));
  const bOpts = new Map(b.options.map((o) => [o.key, o]));
  const options = [];
  for (const o of a.options) {
    const n = bOpts.get(o.key);
    if (!n) {
      options.push({ key: o.key, status: "removed", name: o.name, items: diffItems(o.pros_cons, []) });
      continue;
    }
    const items = diffItems(o.pros_cons, n.pros_cons);
    const renamed = o.name !== n.name;
    const notesChanged = norm(o.notes) !== norm(n.notes);
    options.push({
      key: o.key,
      status: renamed || notesChanged || items.length ? "changed" : "same",
      name: n.name,
      oldName: renamed ? o.name : null,
      oldNotes: notesChanged ? norm(o.notes) : null,
      items,
    });
  }
  for (const o of b.options) {
    if (!aOpts.has(o.key)) options.push({ key: o.key, status: "added", name: o.name, items: diffItems([], o.pros_cons) });
  }

  const finalName = (s) => s.options.find((o) => o.key === s.final_option_key)?.name || "";
  const finalChoice = {
    label: "Final choice",
    from: finalName(a),
    to: finalName(b),
    status: finalName(a) === finalName(b) ? "same" : "changed",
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
