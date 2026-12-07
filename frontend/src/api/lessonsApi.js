// Lessons/attachments API calls (US-4). Uses the shared login token, stored under "token".
const TOKEN_KEY = "token";
const BASE = "/api";

function authHeaders(extra = {}) {
  const token = localStorage.getItem(TOKEN_KEY);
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
    throw new Error(detail);
  }
  return res.status === 204 ? null : res.json();
}

const withBody = (method, body) => ({
  method,
  headers: authHeaders({ "Content-Type": "application/json" }),
  body: JSON.stringify(body),
});

export const lessonsApi = {
  list: (courseId) => request(`/courses/${courseId}/lessons`, { headers: authHeaders() }),
  create: (courseId, data) => request(`/courses/${courseId}/lessons`, withBody("POST", data)),
  update: (id, data) => request(`/lessons/${id}`, withBody("PUT", data)),
  remove: (id) => request(`/lessons/${id}`, { method: "DELETE", headers: authHeaders() }),
  upload: (lessonId, file) => {
    const form = new FormData();
    form.append("file", file);
    return request(`/lessons/${lessonId}/attachments`, { method: "POST", headers: authHeaders(), body: form });
  },
  removeAttachment: (id) => request(`/attachments/${id}`, { method: "DELETE", headers: authHeaders() }),
};

// Downloads need the auth header, so fetch as a blob and save it.
export async function downloadAttachment(attachment) {
  const res = await fetch(`${BASE}/attachments/${attachment.id}/download`, { headers: authHeaders() });
  if (!res.ok) throw new Error("Download failed");
  const url = URL.createObjectURL(await res.blob());
  const a = document.createElement("a");
  a.href = url;
  a.download = attachment.filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}
