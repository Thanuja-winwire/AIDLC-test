// UI building blocks. All user text is set via textContent, never innerHTML.
export function h(tag, attrs = {}, ...children) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === null || v === undefined || v === false) continue;
    if (k === "class") el.className = v;
    else if (k === "text") el.textContent = v;
    else if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else el.setAttribute(k, v === true ? "" : v);
  }
  for (const c of children.flat()) {
    if (c === null || c === undefined || c === false) continue;
    el.append(c.nodeType ? c : document.createTextNode(String(c)));
  }
  return el;
}

const ICONS = {
  star: "M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9z",
  edit: "M4 20h4l10-10-4-4L4 16v4zM14 6l4 4",
  trash: "M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13",
  folder: "M3 6a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z",
  inbox: "M3 13l3-8h12l3 8v6H3zM3 13h5l1 3h6l1-3h5",
  list: "M4 6h16M4 12h16M4 18h16",
  alert: "M12 8v5M12 17h.01M10.3 3.9L2.4 18a2 2 0 0 0 1.7 3h15.8a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z",
  search: "M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14zM20 20l-3.5-3.5",
  bookmark: "M6 3h12v18l-6-4-6 4z",
};

export function icon(name, size = 18) {
  const ns = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(ns, "svg");
  svg.setAttribute("viewBox", "0 0 24 24");
  svg.setAttribute("width", size);
  svg.setAttribute("height", size);
  svg.setAttribute("fill", "none");
  svg.setAttribute("stroke", "currentColor");
  svg.setAttribute("stroke-width", "2");
  svg.setAttribute("stroke-linecap", "round");
  svg.setAttribute("stroke-linejoin", "round");
  svg.setAttribute("aria-hidden", "true");
  const p = document.createElementNS(ns, "path");
  p.setAttribute("d", ICONS[name]);
  svg.appendChild(p);
  return svg;
}

export function domainOf(url) {
  try { return new URL(url).hostname.replace(/^www\./, ""); } catch (e) { return url; }
}

export function toast(message, kind = "success") {
  const root = document.getElementById("toasts");
  const el = h("div", { class: `toast ${kind}`, role: "status", "data-testid": "toast", text: message });
  root.appendChild(el);
  setTimeout(() => el.remove(), 3500);
}

export function bookmarkCard(b, handlers) {
  const title = h("a", { class: "card-title", href: b.url, target: "_blank", rel: "noopener noreferrer",
    "data-testid": "bookmark-title", text: b.title });
  const meta = h("div", { class: "card-meta" });
  if (b.folder_name) meta.append(h("span", { class: "badge", "data-testid": "bookmark-folder" }, icon("folder", 12), b.folder_name));
  b.tags.forEach((t) => meta.append(h("button", { class: "pill", type: "button", title: `Filter by ${t}`,
    "data-testid": "bookmark-tag", onclick: () => handlers.onTag(t), text: t })));
  const star = h("button", { class: "icon-btn star", type: "button", "aria-pressed": String(b.is_favorite),
    "aria-label": b.is_favorite ? "Remove from favorites" : "Add to favorites", "data-testid": "favorite-toggle",
    onclick: () => handlers.onFavorite(b) }, icon("star", 20));
  return h("article", { class: "card", "data-testid": "bookmark-card" },
    h("div", { class: "card-body" },
      title,
      h("div", { class: "card-domain", text: domainOf(b.url) }),
      b.description ? h("p", { class: "card-desc", text: b.description }) : null,
      meta),
    h("div", { class: "card-actions" },
      star,
      h("button", { class: "icon-btn", type: "button", "aria-label": "Edit bookmark", "data-testid": "edit-bookmark",
        onclick: () => handlers.onEdit(b) }, icon("edit")),
      h("button", { class: "icon-btn danger", type: "button", "aria-label": "Delete bookmark", "data-testid": "delete-bookmark",
        onclick: () => handlers.onDelete(b) }, icon("trash"))));
}

export function emptyState({ filtered, onAdd, onClear }) {
  if (filtered) {
    return h("div", { class: "state", "data-testid": "empty-filtered" },
      h("div", { class: "state-icon" }, icon("search", 26)),
      h("h3", { text: "No matching bookmarks" }),
      h("p", { text: "Nothing matches your current search and filters." }),
      h("button", { class: "btn btn-secondary", type: "button", onclick: onClear, "data-testid": "clear-filters", text: "Clear filters" }));
  }
  return h("div", { class: "state", "data-testid": "empty-state" },
    h("div", { class: "state-icon" }, icon("bookmark", 26)),
    h("h3", { text: "No bookmarks yet" }),
    h("p", { text: "Save your first link to start building your collection." }),
    h("button", { class: "btn btn-primary", type: "button", onclick: onAdd, "data-testid": "empty-add", text: "Add your first bookmark" }));
}

export function loadingState() {
  return h("div", { class: "cards", "data-testid": "loading" },
    h("div", { class: "skeleton" }), h("div", { class: "skeleton" }), h("div", { class: "skeleton" }));
}

export function errorState(message, onRetry) {
  return h("div", { class: "state error", role: "alert", "data-testid": "error-state" },
    h("div", { class: "state-icon" }, icon("alert", 26)),
    h("h3", { text: "Could not load bookmarks" }),
    h("p", { text: message }),
    h("button", { class: "btn btn-secondary", type: "button", onclick: onRetry, "data-testid": "retry", text: "Try again" }));
}

function openModal(content) {
  const root = document.getElementById("modal-root");
  const previous = document.activeElement;
  const overlay = h("div", { class: "overlay", role: "dialog", "aria-modal": "true" }, content);
  const close = () => { overlay.remove(); document.removeEventListener("keydown", onKey); if (previous && previous.focus) previous.focus(); };
  const onKey = (e) => {
    if (e.key === "Escape") close();
    if (e.key === "Tab") {
      const f = [...overlay.querySelectorAll("button, input, select, textarea, a[href]")].filter((x) => !x.disabled);
      if (!f.length) return;
      const first = f[0], last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }
  };
  document.addEventListener("keydown", onKey);
  overlay.addEventListener("mousedown", (e) => { if (e.target === overlay) close(); });
  root.appendChild(overlay);
  const first = overlay.querySelector("input, select, textarea, button");
  if (first) first.focus();
  return close;
}

export function confirmDialog({ title, message, confirmLabel, onConfirm }) {
  let close;
  const ok = h("button", { class: "btn btn-danger", type: "button", "data-testid": "confirm-ok", text: confirmLabel || "Delete",
    onclick: async () => { ok.disabled = true; try { await onConfirm(); } finally { close(); } } });
  close = openModal(h("div", { class: "modal", "data-testid": "confirm-dialog" },
    h("div", { class: "modal-head", text: title }),
    h("div", { class: "modal-body" }, h("p", { text: message, style: "margin:0" })),
    h("div", { class: "modal-foot" },
      h("button", { class: "btn btn-secondary", type: "button", "data-testid": "confirm-cancel", text: "Cancel", onclick: () => close() }),
      ok)));
}

export function bookmarkForm({ bookmark, folders, onSave }) {
  const editing = Boolean(bookmark);
  const tags = editing ? [...bookmark.tags] : [];
  let close;
  const err = (name) => h("div", { class: "field-error", "data-field": name, "data-testid": `error-${name}` });
  const url = h("input", { id: "f-url", type: "text", value: editing ? bookmark.url : "", placeholder: "https://example.com", "data-testid": "form-url", autocomplete: "off" });
  const title = h("input", { id: "f-title", type: "text", value: editing ? bookmark.title : "", placeholder: "Defaults to the URL", "data-testid": "form-title", maxlength: "200" });
  const desc = h("textarea", { id: "f-desc", rows: "3", "data-testid": "form-description" });
  desc.value = editing ? bookmark.description : "";
  const folder = h("select", { id: "f-folder", "data-testid": "form-folder" }, h("option", { value: "", text: "No folder" }),
    folders.map((f) => h("option", { value: String(f.id), text: f.name })));
  folder.value = editing && bookmark.folder_id ? String(bookmark.folder_id) : "";
  const tagBox = h("div", { class: "tag-input", "data-testid": "form-tags" });
  const tagInput = h("input", { id: "f-tags", type: "text", placeholder: tags.length ? "" : "Type a tag, press Enter", "data-testid": "form-tag-input" });
  const banner = h("div", { class: "notice form-error", role: "alert", hidden: true, "data-testid": "form-error" });
  banner.hidden = true;

  function renderTags() {
    tagBox.replaceChildren(
      ...tags.map((t, i) => h("span", { class: "pill" }, t,
        h("button", { type: "button", "aria-label": `Remove tag ${t}`, onclick: () => { tags.splice(i, 1); renderTags(); }, text: "×" }))),
      tagInput);
  }
  function addTag() {
    const v = tagInput.value.trim().toLowerCase();
    if (v && !tags.includes(v)) tags.push(v);
    tagInput.value = "";
    renderTags();
    tagInput.focus();
  }
  tagInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" || e.key === ",") { e.preventDefault(); addTag(); }
    else if (e.key === "Backspace" && !tagInput.value && tags.length) { tags.pop(); renderTags(); tagInput.focus(); }
  });
  renderTags();

  const field = (label, input, name, hint) => h("div", { class: "field", "data-field-wrap": name },
    h("label", { for: input.id, text: label }), input, hint ? h("div", { class: "hint", text: hint }) : null, err(name));
  const form = h("form", { novalidate: true });
  const save = h("button", { class: "btn btn-primary", type: "submit", "data-testid": "form-save", text: editing ? "Save changes" : "Save bookmark" });

  function showErrors(e) {
    form.querySelectorAll(".field-error").forEach((n) => (n.textContent = ""));
    form.querySelectorAll(".field").forEach((n) => n.classList.remove("invalid"));
    banner.hidden = true;
    const target = e.field && form.querySelector(`[data-field="${e.field}"]`);
    if (target) { target.textContent = e.message; target.parentElement.classList.add("invalid"); }
    else { banner.textContent = e.message; banner.hidden = false; }
  }

  form.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    if (tagInput.value.trim()) addTag();
    save.disabled = true;
    try {
      await onSave({
        url: url.value, title: title.value, description: desc.value,
        folder_id: folder.value ? Number(folder.value) : null, tags: [...tags],
        is_favorite: editing ? bookmark.is_favorite : false,
      });
      close();
    } catch (e) { showErrors(e); } finally { save.disabled = false; }
  });

  form.append(
    h("div", { class: "modal-head", text: editing ? "Edit bookmark" : "Add bookmark" }),
    h("div", { class: "modal-body" }, banner,
      field("URL", url, "url"), field("Title", title, "title"), field("Description", desc, "description"),
      field("Folder", folder, "folder_id"),
      h("div", { class: "field" }, h("label", { for: "f-tags", text: "Tags" }), tagBox,
        h("div", { class: "hint", text: "Up to 10 tags. Letters, digits, spaces, - and _." }), err("tags"))),
    h("div", { class: "modal-foot" },
      h("button", { class: "btn btn-secondary", type: "button", "data-testid": "form-cancel", text: "Cancel", onclick: () => close() }),
      save));
  close = openModal(h("div", { class: "modal", "data-testid": "bookmark-form" }, form));
}
