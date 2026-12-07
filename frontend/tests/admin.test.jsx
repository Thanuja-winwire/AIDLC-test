import { render, screen, waitFor, fireEvent } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { vi, beforeEach, test, expect } from "vitest";
import App from "../src/App.jsx";
import * as api from "../src/api/adminApi.js";

vi.mock("../src/api/adminApi.js", () => ({
  fetchStats: vi.fn(),
  fetchUsers: vi.fn(),
  updateUser: vi.fn(),
  fetchAdminCourses: vi.fn(),
  removeCourse: vi.fn(),
}));

function renderAt(path) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <App />
    </MemoryRouter>
  );
}

const users = [
  { id: 1, name: "Ann", email: "ann@x.com", role: "student", is_active: true },
  { id: 2, name: "Bob", email: "bob@x.com", role: "instructor", is_active: true },
];

beforeEach(() => {
  Object.values(api).forEach((fn) => fn.mockReset());
});

test("US12-AC1 dashboard renders platform counts", async () => {
  api.fetchStats.mockResolvedValue({ users: 5, courses: 3, enrollments: 8, certificates: 2 });
  renderAt("/admin");
  expect(await screen.findByText("Admin dashboard")).toBeInTheDocument();
  await waitFor(() => expect(screen.getByTestId("stat-enrollments")).toHaveTextContent("8"));
  expect(screen.getByTestId("stat-users")).toHaveTextContent("5");
  expect(screen.getByTestId("stat-certificates")).toHaveTextContent("2");
});

test("US12 dashboard shows an error banner when stats fail", async () => {
  api.fetchStats.mockRejectedValue(new Error("boom"));
  renderAt("/admin");
  expect(await screen.findByRole("alert")).toBeInTheDocument();
});

test("US12-AC2 deactivating a user calls the API and updates the row", async () => {
  api.fetchUsers.mockResolvedValue(users);
  api.updateUser.mockResolvedValue({ ...users[0], is_active: false });
  renderAt("/admin/users");
  await screen.findByText("Ann");
  fireEvent.click(screen.getAllByRole("button", { name: "Deactivate" })[0]);
  await waitFor(() => expect(api.updateUser).toHaveBeenCalledWith(1, { is_active: false }));
  expect(await screen.findByText("Deactivated")).toBeInTheDocument();
});

test("US12-AC3 changing a role calls the API", async () => {
  api.fetchUsers.mockResolvedValue(users);
  api.updateUser.mockResolvedValue({ ...users[0], role: "instructor" });
  renderAt("/admin/users");
  await screen.findByText("Ann");
  fireEvent.change(screen.getByLabelText("Role for Ann"), { target: { value: "instructor" } });
  await waitFor(() => expect(api.updateUser).toHaveBeenCalledWith(1, { role: "instructor" }));
});

test("US12 users page shows empty state", async () => {
  api.fetchUsers.mockResolvedValue([]);
  renderAt("/admin/users");
  expect(await screen.findByText("No users yet")).toBeInTheDocument();
});

test("US12-AC4 removing a course asks for confirmation then deletes", async () => {
  api.fetchAdminCourses.mockResolvedValue([
    { id: 7, title: "Old course", status: "draft", instructor_name: "Ida" },
  ]);
  api.removeCourse.mockResolvedValue();
  renderAt("/admin/courses");
  await screen.findByText("Old course");
  fireEvent.click(screen.getByRole("button", { name: "Remove" }));
  expect(api.removeCourse).not.toHaveBeenCalled();
  fireEvent.click(screen.getByRole("button", { name: "Confirm remove" }));
  await waitFor(() => expect(api.removeCourse).toHaveBeenCalledWith(7));
  expect(await screen.findByText("No courses yet")).toBeInTheDocument();
});
