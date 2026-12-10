import { api } from "./api.js";

// Single store. Any filter change refetches the list; mutations refresh everything.
export const state = {
  filters: { q: "", folder: null, tag: null, favorites: false },
  bookmarks: [],
  folders: [],
  tags: [],
  status: "loading", // loading | ready | error
  error: "",
};

const listeners = [];
export function subscribe(fn) { listeners.push(fn); }
function emit() { listeners.forEach((fn) => fn(state)); }

export async function loadBookmarks() {
  state.status = "loading";
  emit();
  try {
    state.bookmarks = await api.listBookmarks(state.filters);
    state.status = "ready";
  } catch (e) {
    state.status = "error";
    state.error = e.message;
  }
  emit();
}

export async function loadSidebar() {
  try {
    [state.folders, state.tags] = await Promise.all([api.listFolders(), api.listTags()]);
  } catch (e) { /* the list error state reports connectivity problems */ }
  emit();
}

export async function refreshAll() {
  await Promise.all([loadBookmarks(), loadSidebar()]);
}

export function setFilters(patch) {
  Object.assign(state.filters, patch);
  return loadBookmarks();
}

export function setView(view) {
  // Views are mutually exclusive: all, favorites, unfiled. Search text is kept.
  state.filters.folder = view === "unfiled" ? "unfiled" : null;
  state.filters.favorites = view === "favorites";
  state.filters.tag = null;
  return loadBookmarks();
}

export function clearFilters() {
  state.filters = { q: "", folder: null, tag: null, favorites: false };
  return loadBookmarks();
}

export function hasFilters() {
  const f = state.filters;
  return Boolean(f.q || f.folder || f.tag || f.favorites);
}
