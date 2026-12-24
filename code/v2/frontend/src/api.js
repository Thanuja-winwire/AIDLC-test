const TOKEN_KEY = "dj_token";

export const getToken = () => localStorage.getItem(TOKEN_KEY);
export const setToken = (t) => (t ? localStorage.setItem(TOKEN_KEY, t) : localStorage.removeItem(TOKEN_KEY));

export class ApiError extends Error {
  constructor(status, message, fields = {}) {
    super(message);
    this.status = status;
    this.fields = fields;
  }
}

let onUnauthorized = () => {};
export const setUnauthorizedHandler = (fn) => (onUnauthorized = fn);

// Only same-origin API paths made of safe segments (optionally with a query string) are allowed.
const SAFE_PATH = /^\/[\w\-/]*(\?[\w\-=&%.+]*)?$/;
const seg = (v) => encodeURIComponent(String(v));

async function request(method, path, body) {
  if (!SAFE_PATH.test(path) || path.includes("//") || path.includes("..")) {
    throw new ApiError(0, "Invalid request path.");
  }
  const headers = { "Content-Type": "application/json" };
  const token = getToken();
  if (token) headers.Authorization = `Bearer ${token}`;
  let res;
  try {
    res = await fetch(`/api${path}`, { method, headers, body: body ? JSON.stringify(body) : undefined });
  } catch {
    throw new ApiError(0, "Cannot reach the server. Check your connection and try again.");
  }
  if (res.status === 204) return null;
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    if (res.status === 401 && token) onUnauthorized();
    throw new ApiError(res.status, data.detail || "Something went wrong", data.fields || {});
  }
  return data;
}

export const api = {
  register: (email, password) => request("POST", "/auth/register", { email, password }),
  login: (email, password) => request("POST", "/auth/login", { email, password }),
  me: () => request("GET", "/auth/me"),
  listDecisions: (status, q) => {
    const p = new URLSearchParams();
    if (status && status !== "All") p.set("status", status);
    if (q) p.set("q", q);
    const qs = p.toString();
    return request("GET", `/decisions${qs ? `?${qs}` : ""}`);
  },
  createDecision: (title, description) => request("POST", "/decisions", { title, description }),
  getDecision: (id) => request("GET", `/decisions/${seg(id)}`),
  updateDecision: (id, data) => request("PATCH", `/decisions/${seg(id)}`, data),
  deleteDecision: (id) => request("DELETE", `/decisions/${seg(id)}`),
  finalize: (id, option_id, rationale) => request("POST", `/decisions/${seg(id)}/finalize`, { option_id, rationale }),
  addOption: (id, name, notes = "") => request("POST", `/decisions/${seg(id)}/options`, { name, notes }),
  updateOption: (oid, data) => request("PATCH", `/options/${seg(oid)}`, data),
  deleteOption: (oid) => request("DELETE", `/options/${seg(oid)}`),
  addItem: (oid, data) => request("POST", `/options/${seg(oid)}/items`, data),
  updateItem: (iid, data) => request("PATCH", `/items/${seg(iid)}`, data),
  deleteItem: (iid) => request("DELETE", `/items/${seg(iid)}`),
  saveOutcome: (id, note, rating) => request("PUT", `/decisions/${seg(id)}/outcome`, { note, rating }),
  listVersions: (id) => request("GET", `/decisions/${seg(id)}/versions`),
  getVersion: (id, n) => request("GET", `/decisions/${seg(id)}/versions/${seg(n)}`),
  restoreVersion: (id, n) => request("POST", `/decisions/${seg(id)}/versions/${seg(n)}/restore`),
};
