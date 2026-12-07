import { render, screen, waitFor, fireEvent } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { vi, beforeEach, test, expect } from "vitest";
import App from "../src/App.jsx";
import * as api from "../src/api/catalogApi.js";

vi.mock("../src/api/catalogApi.js", () => ({ fetchCourses: vi.fn() }));

const sample = [
  {
    id: 1,
    title: "Python Basics",
    description: "Learn Python",
    category: "Programming",
    status: "published",
    instructor_id: 2,
    instructor_name: "Ada",
    created_at: "2024-01-01T00:00:00",
  },
];

function renderApp() {
  return render(
    <MemoryRouter initialEntries={["/"]}>
      <App />
    </MemoryRouter>
  );
}

beforeEach(() => {
  api.fetchCourses.mockReset();
});

test("US2-AC1 lists returned published courses with instructor", async () => {
  api.fetchCourses.mockResolvedValue(sample);
  renderApp();
  expect(await screen.findByText("Python Basics")).toBeInTheDocument();
  expect(screen.getByText(/By Ada/)).toBeInTheDocument();
});

test("US2-AC2 search sends q to the catalog request", async () => {
  api.fetchCourses.mockResolvedValue(sample);
  renderApp();
  await screen.findByText("Python Basics");
  fireEvent.change(screen.getByLabelText("Search courses"), { target: { value: "python" } });
  await waitFor(() => expect(api.fetchCourses).toHaveBeenCalledWith({ q: "python", category: "" }));
});

test("US2-AC3 category filter sends category to the catalog request", async () => {
  api.fetchCourses.mockResolvedValue(sample);
  renderApp();
  await screen.findByText("Python Basics");
  fireEvent.change(screen.getByLabelText("Filter by category"), { target: { value: "Data" } });
  await waitFor(() => expect(api.fetchCourses).toHaveBeenCalledWith({ q: "", category: "Data" }));
});

test("US2-AC4 shows No courses found when nothing matches", async () => {
  api.fetchCourses.mockResolvedValue([]);
  renderApp();
  expect(await screen.findByText("No courses found")).toBeInTheDocument();
});

test("US2 shows a loading state while the request is pending", () => {
  api.fetchCourses.mockReturnValue(new Promise(() => {}));
  renderApp();
  expect(screen.getByRole("status")).toBeInTheDocument();
});

test("US2 shows an error banner when the request fails", async () => {
  api.fetchCourses.mockRejectedValue(new Error("boom"));
  renderApp();
  expect(await screen.findByRole("alert")).toBeInTheDocument();
});
