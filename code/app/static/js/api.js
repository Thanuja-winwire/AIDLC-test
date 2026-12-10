// Fetch wrappers. Paths match the backend routers literally.
export class ApiError extends Error {
  constructor(message, field, status) {
    super(message);
    this.field = field || null;
    this.status = status;
  }
}

async function request(method, path, body) {
  let res;
  try {
    res = await fetch(path, {
      method,
      headers: body !== undefined ? { "Content-Type": "application/json" } : {},
      body: body !== undefined ? JSON.stringify(body) : undefined,
    });
  } catch (e) {
    throw new ApiError("Cannot reach the server. Check that it is running.", null, 0);
  }
  if (res.status === 204) return null;
  let data = null;
  try { data = await res.json(); } catch (e) { /* no body */ }
  if (!res.ok) throw new ApiError((data && data.detail) || "Something went wrong", data && data.field, res.status);
  return data;
}

export const api = {
  listBookmarks(f) {
    const p = new URLSearchParams();
    if (f.q) p.set("q", f.q);
    if (f.folder === "unfiled") p.set("unfiled", "true");
    else if (f.folder) p.set("folder_id", f.folder);
    if (f.tag) p.set("tag", f.tag);
    if (f.favorites) p.set("favorite", "true");
    const qs = p.toString();
    return request("GET", "/api/bookmarks" + (qs ? "?" + qs : ""));
  },
  createBookmark: (d) => request("POST", "/api/bookmarks", d),
  updateBookmark: (id, d) => request("PUT", `/api/bookmarks/${id}`, d),
  deleteBookmark: (id) => request("DELETE", `/api/bookmarks/${id}`),
  setFavorite: (id, favorite) => request("PUT", `/api/bookmarks/${id}/favorite`, { favorite }),
  listFolders: () => request("GET", "/api/folders"),
  createFolder: (name) => request("POST", "/api/folders", { name }),
  renameFolder: (id, name) => request("PUT", `/api/folders/${id}`, { name }),
  deleteFolder: (id) => request("DELETE", `/api/folders/${id}`),
  listTags: () => request("GET", "/api/tags"),
};
