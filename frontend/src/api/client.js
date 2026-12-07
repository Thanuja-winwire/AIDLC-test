import axios from "axios";

export const TOKEN_KEY = "lms_token";

// Relative base URL: in dev, Vite proxies /api to the backend on port 8000.
const client = axios.create({ baseURL: "/api" });

client.interceptors.request.use((config) => {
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

export async function fetchCourses({ q = "", category = "" } = {}) {
  const params = {};
  if (q.trim()) params.q = q.trim();
  if (category.trim()) params.category = category.trim();
  const { data } = await client.get("/courses", { params });
  return data;
}

export default client;
