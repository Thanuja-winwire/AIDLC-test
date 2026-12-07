import axios from "axios";

// Relative base URL: in dev, Vite proxies /api to the backend on port 8000.
const http = axios.create({ baseURL: "/api" });

function authHeaders() {
  const token = localStorage.getItem("token");
  return token ? { Authorization: `Bearer ${token}` } : {};
}

export async function fetchMyProgress(courseId) {
  const { data } = await http.get(`/courses/${courseId}/progress`, { headers: authHeaders() });
  return data;
}

export async function fetchStudentsProgress(courseId) {
  const { data } = await http.get(`/courses/${courseId}/progress/students`, { headers: authHeaders() });
  return data;
}
