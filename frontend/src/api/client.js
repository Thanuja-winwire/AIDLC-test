import axios from "axios";

// Relative base URL: in dev, Vite proxies /api to the backend on port 8000.
const client = axios.create({ baseURL: "/api" });

export async function fetchCourses({ q = "", category = "" } = {}) {
  const params = {};
  if (q.trim()) params.q = q.trim();
  if (category.trim()) params.category = category.trim();
  const { data } = await client.get("/courses", { params });
  return data;
}

export default client;
