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
