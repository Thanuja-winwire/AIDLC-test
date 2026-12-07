import client from "./client.js";

function authHeaders() {
  const token = localStorage.getItem("token");
  return token ? { Authorization: `Bearer ${token}` } : {};
}

export async function fetchAssignment(id) {
  const { data } = await client.get(`/assignments/${id}`, { headers: authHeaders() });
  return data;
}

export async function fetchMySubmissions(id) {
  const { data } = await client.get(`/assignments/${id}/submissions`, { headers: authHeaders() });
  return data;
}

export async function submitAssignment(id, { text, file }) {
  const form = new FormData();
  if (text && text.trim()) form.append("text_content", text);
  if (file) form.append("file", file);
  const { data } = await client.post(`/assignments/${id}/submissions`, form, { headers: authHeaders() });
  return data;
}
