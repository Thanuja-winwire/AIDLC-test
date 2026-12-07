import axios from "axios";

export const TOKEN_KEY = "lms_token";

const client = axios.create({ baseURL: "/api" });

// Optional chaining keeps the client usable when axios is mocked without interceptors.
client.interceptors?.request?.use((config) => {
  const token = localStorage.getItem(TOKEN_KEY);
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export function errorMessage(err, fallback = "Something went wrong. Please try again.") {
  const detail = err?.response?.data?.detail;
  if (typeof detail === "string") return detail;
  return fallback;
}

export async function fetchCourses({ q, category } = {}) {
  const params = {};
  const keyword = (q || "").trim();
  const cat = (category || "").trim();
  if (keyword) params.q = keyword;
  if (cat) params.category = cat;
  const { data } = await client.get("/courses", { params });
  return data;
}

export default client;

// ---- fetch-based helpers (lessons and attachments, US-4) ----
// All calls go to /api (proxied to the backend in dev).
// The login token is read from localStorage under "token".
const BASE = "/api";

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

function headers(extra = {}) {
  const token = localStorage.getItem("token");
  return token ? { ...extra, Authorization: `Bearer ${token}` } : extra;
}

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, options);
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const data = await res.json();
      if (typeof data.detail === "string") detail = data.detail;
      else if (Array.isArray(data.detail) && data.detail[0]?.msg) detail = data.detail[0].msg;
    } catch {
      /* non-JSON error body */
    }
    throw new ApiError(detail, res.status);
  }
  return res.status === 204 ? null : res.json();
}

const json = (method, body) => ({
  method,
  headers: headers({ "Content-Type": "application/json" }),
  body: JSON.stringify(body),
});

export const api = {
  get: (path) => request(path, { headers: headers() }),
  post: (path, body) => request(path, json("POST", body)),
  put: (path, body) => request(path, json("PUT", body)),
  del: (path) => request(path, { method: "DELETE", headers: headers() }),
  upload: (path, file) => {
    const form = new FormData();
    form.append("file", file);
    return request(path, { method: "POST", headers: headers(), body: form });
  },
};

// Downloads need the auth header, so fetch as a blob and save it.
export async function downloadAttachment(attachment) {
  const res = await fetch(`${BASE}/attachments/${attachment.id}/download`, { headers: headers() });
  if (!res.ok) throw new ApiError("Download failed", res.status);
  const url = URL.createObjectURL(await res.blob());
  const a = document.createElement("a");
  a.href = url;
  a.download = attachment.filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}
