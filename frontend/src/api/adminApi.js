import client from "./client.js";

function authHeaders() {
  const token = localStorage.getItem("token");
  return token ? { Authorization: `Bearer ${token}` } : {};
}

export async function fetchStats() {
  const { data } = await client.get("/admin/stats", { headers: authHeaders() });
  return data;
}

export async function fetchUsers() {
  const { data } = await client.get("/users", { headers: authHeaders() });
  return data;
}

export async function updateUser(id, changes) {
  const { data } = await client.patch(`/users/${id}`, changes, { headers: authHeaders() });
  return data;
}

export async function fetchAdminCourses() {
  const { data } = await client.get("/admin/courses", { headers: authHeaders() });
  return data;
}

export async function removeCourse(id) {
  await client.delete(`/admin/courses/${id}`, { headers: authHeaders() });
}
