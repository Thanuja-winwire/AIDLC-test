import { api } from "./api.js";
import {
  state, subscribe, loadBookmarks, refreshAll, setFilters, setView, clearFilters, hasFilters,
} from "./store.js";
import {
  h, icon, toast, bookmarkCard, bookmarkForm, confirmDialog, emptyState, loadingState, errorState,
} from "./components.js";

const $ = (id) => document.getElementById(id);
let editingFolderId = null;
let addingFolder = false;

function activeView() {
  const f = state.filters;
  if (f.folder === "unfiled") return "unfiled";
  if (f.favorites) return "favorites";
  if (!f.folder && !f.tag) return "all";
  return null;
}

function closeSidebar() { $("sidebar").classList.remove("open"); }

function renderViews() {
  const current = activeView();
  const views = [["all", "All bookmarks", "list"], ["favorites", "Favorites", "star"], ["unfiled", "Unfiled", "inbox"]];
  $("views").replaceChildren(...views.map(([key, label, ic]) =>
    h("li", {}, h("button", { class: "nav-item" + (current === key ? " active" : ""), type: "button",
      "data-testid": `view-${key}`, "aria-current": current === key ? "page" : null,
      onclick: () => { void setView(key); closeSidebar(); } }, icon(ic, 16), h("span", { class: "label", text: label })))));
}

function folderForm(initial, onSubmit, onCancel) {
  const input = h("input", { type: "text", value: initial, maxlength: "50", "aria-label": "Folder name", "data-testid": "folder-name-input" });
  const error = h("div", { class: "field-error", style: "padding:0 8px 8px", "data-testid": "folder-error" });
  const form = h("form", { class: "inline-form", novalidate: true,
    onsubmit: async (e) => { e.preventDefault(); try { await onSubmit(input.value); } catch (err) { error.textContent = err.message; } } },
    input, h("button", { class: "btn btn-primary", type: "submit", "data-testid": "folder-save", text: "Save" }),
    h("button", { class: "btn btn-secondary", type: "button", onclick: onCancel, text: "Cancel" }));
  setTimeout(() => input.focus(), 0);
  return h("li", {}, form, error);
}

function renderFolders() {
  const items = [];
  if (addingFolder) {
    items.push(folderForm("", async (name) => {
      await api.createFolder(name); addingFolder = false; toast("Folder created"); await refreshAll();
    }, () => { addingFolder = false; renderFolders(); }));
  }
  if (!state.folders.length && !addingFolder) {
    items.push(h("li", { class: "muted-note", text: "No folders yet. Use + to create one." }));
  }
  state.folders.forEach((f) => {
    if (editingFolderId === f.id) {
      items.push(folderForm(f.name, async (name) => {
        await api.renameFolder(f.id, name); editingFolderId = null; toast("Folder renamed"); await refreshAll();
      }, () => { editingFolderId = null; renderFolders(); }));
      return;
    }
    const active = String(state.filters.folder) === String(f.id);
    items.push(h("li", { class: "folder-row", "data-testid": "folder-item" },
      h("button", { class: "nav-item" + (active ? " active" : ""), type: "button", "data-testid": "folder-select",
        onclick: () => { void setFilters({ folder: String(f.id), favorites: false }); closeSidebar(); } },
        icon("folder", 16), h("span", { class: "label", text: f.name }), h("span", { class: "count", text: f.bookmark_count })),
      h("div", { class: "folder-actions" },
        h("button", { class: "icon-btn", type: "button", "aria-label": `Rename folder ${f.name}`, "data-testid": "folder-rename",
          onclick: () => { editingFolderId = f.id; renderFolders(); } }, icon("edit", 14)),
        h("button", { class: "icon-btn danger", type: "button", "aria-label": `Delete folder ${f.name}`, "data-testid": "folder-delete",
          onclick: () => confirmDialog({
            title: "Delete folder?",
            message: `"${f.name}" will be deleted. Its ${f.bookmark_count} bookmark(s) are kept and become unfiled.`,
            confirmLabel: "Delete folder",
            onConfirm: async () => {
              await api.deleteFolder(f.id);
              if (String(state.filters.folder) === String(f.id)) state.filters.folder = null;
              toast("Folder deleted"); await refreshAll();
            },
          }) }, icon("trash", 14)))));
  });
  $("folders").replaceChildren(...items);
}

function renderTags() {
  if (!state.tags.length) {
    $("tags").replaceChildren(h("span", { class: "muted-note", text: "Tags you add will appear here." }));
    return;
  }
  $("tags").replaceChildren(...state.tags.map((t) =>
    h("button", { class: "tag-btn" + (state.filters.tag === t.name ? " active" : ""), type: "button", "data-testid": "tag-select",
      onclick: () => { void setFilters({ tag: state.filters.tag === t.name ? null : t.name }); closeSidebar(); } },
      t.name, h("small", { text: t.usage_count }))));
}

function renderChips() {
  const f = state.filters, chips = [];
  const chip = (label, onRemove) => h("span", { class: "chip", "data-testid": "filter-chip" }, label,
    h("button", { type: "button", "aria-label": `Remove filter ${label}`, onclick: onRemove, text: "×" }));
  if (f.q) chips.push(chip(`Search: ${f.q}`, () => { $("search").value = ""; void setFilters({ q: "" }); }));
  if (f.folder === "unfiled") chips.push(chip("Unfiled", () => { void setFilters({ folder: null }); }));
  else if (f.folder) {
    const folder = state.folders.find((x) => String(x.id) === String(f.folder));
    chips.push(chip(`Folder: ${folder ? folder.name : f.folder}`, () => { void setFilters({ folder: null }); }));
  }
  if (f.tag) chips.push(chip(`Tag: ${f.tag}`, () => { void setFilters({ tag: null }); }));
  if (f.favorites) chips.push(chip("Favorites", () => { void setFilters({ favorites: false }); }));
  $("chips").replaceChildren(...chips);
}

const handlers = {
  onTag: (t) => { void setFilters({ tag: t }); },
  onFavorite: async (b) => {
    try { await api.setFavorite(b.id, !b.is_favorite); await refreshAll(); }
    catch (e) { toast(e.message, "error"); }
  },
  onEdit: (b) => openForm(b),
  onDelete: (b) => confirmDialog({
    title: "Delete bookmark?", message: `"${b.title}" will be permanently deleted.`,
    onConfirm: async () => {
      try { await api.deleteBookmark(b.id); toast("Bookmark deleted"); await refreshAll(); }
      catch (e) { toast(e.message, "error"); }
    },
  }),
};

function openForm(bookmark) {
  bookmarkForm({
    bookmark, folders: state.folders,
    onSave: async (data) => {
      const saved = bookmark ? await api.updateBookmark(bookmark.id, data) : await api.createBookmark(data);
      toast(bookmark ? "Bookmark updated" : "Bookmark saved");
      if (saved.duplicate) toast("Heads up: this URL was already saved", "warning");
      await refreshAll();
    },
  });
}

function renderContent() {
  const c = $("content");
  if (state.status === "loading" && !state.bookmarks.length) return c.replaceChildren(loadingState());
  if (state.status === "error") return c.replaceChildren(errorState(state.error, loadBookmarks));
  if (!state.bookmarks.length) {
    return c.replaceChildren(emptyState({ filtered: hasFilters(), onAdd: () => openForm(null),
      onClear: () => { $("search").value = ""; void clearFilters(); } }));
  }
  c.replaceChildren(
    h("div", { class: "result-count", "data-testid": "result-count",
      text: `${state.bookmarks.length} bookmark${state.bookmarks.length === 1 ? "" : "s"}` }),
    h("div", { class: "cards", "data-testid": "bookmark-list" }, state.bookmarks.map((b) => bookmarkCard(b, handlers))));
}

function render() {
  renderViews(); renderFolders(); renderTags(); renderChips(); renderContent();
}

subscribe(render);

let timer;
$("search").addEventListener("input", (e) => {
  clearTimeout(timer);
  timer = setTimeout(() => { void setFilters({ q: e.target.value.trim() }); }, 250);
});
$("add-bookmark").addEventListener("click", () => openForm(null));
$("add-folder").addEventListener("click", () => { addingFolder = true; renderFolders(); });
$("menu-toggle").addEventListener("click", () => $("sidebar").classList.toggle("open"));

void refreshAll();
