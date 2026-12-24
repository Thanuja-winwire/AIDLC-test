const TOKEN_KEY = "dj_token";

export const getToken = () => localStorage.getItem(TOKEN_KEY);
export const setToken = (t) => (t ? localStorage.setItem(TOKEN_KEY, t) : localStorage.removeItem(TOKEN_KEY));

export class ApiError extends Error {
  constructor(status, message, fields = {}) {
    super(message);
    this.status = status;
    this.fields = fields;
  }
  get isConflict() {
    return this.status === 409;
  }
}

let onUnauthorized = () => {};
export const setUnauthorizedHandler = (fn) => (onUnauthorized = fn);

// Only same-origin API paths made of safe segments (optionally with a query string) are allowed.
const SAFE_PATH = /^\/[\w\-/]*(\?[\w\-=&%.+]*)?$/;
const seg = (v) => encodeURIComponent(String(v));

// Returns { data, headers }. `request` below keeps the original "data only" contract.
async function requestFull(method, path, body) {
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
  if (res.status === 204) return { data: null, headers: res.headers };
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    if (res.status === 401 && token) onUnauthorized();
    throw new ApiError(res.status, data.detail || "Something went wrong", data.fields || {});
  }
  return { data, headers: res.headers };
}

const request = async (method, path, body) => (await requestFull(method, path, body)).data;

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
  // Paged list: { items, total } (total comes from the X-Total-Count header).
  listVersionsPage: async (id, { limit = 20, offset = 0 } = {}) => {
    const qs = `?limit=${Number(limit)}&offset=${Number(offset)}`;
    const { data, headers } = await requestFull("GET", `/decisions/${seg(id)}/versions${qs}`);
    const header = headers && headers.get ? headers.get("X-Total-Count") : null;
    const total = header !== null && header !== "" && !Number.isNaN(Number(header)) ? Number(header) : data.length + offset;
    return { items: data, total };
  },
  getVersion: (id, n) => request("GET", `/decisions/${seg(id)}/versions/${seg(n)}`),
  // expectedVersion (optional) makes the server reject the restore with 409 if the decision moved on.
  restoreVersion: (id, n, expectedVersion) =>
    request(
      "POST",
      `/decisions/${seg(id)}/versions/${seg(n)}/restore`,
      expectedVersion === undefined || expectedVersion === null ? undefined : { expected_version: expectedVersion }
    ),
};
