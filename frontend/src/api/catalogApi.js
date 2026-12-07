import axios from "axios";

// Public catalog endpoint. In dev, Vite proxies /api to the backend on port 8000.
export async function fetchCourses({ q = "", category = "" } = {}) {
  const params = {};
  if (q.trim()) params.q = q.trim();
  if (category.trim()) params.category = category.trim();
  const { data } = await axios.get("/api/courses", { params });
  return data;
}
