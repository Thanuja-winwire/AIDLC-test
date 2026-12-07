import { render, screen, waitFor, fireEvent } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { vi, beforeEach, test, expect } from "vitest";
import AssignmentSubmit from "../src/pages/student/AssignmentSubmit.jsx";
import * as api from "../src/api/assignmentsApi.js";

vi.mock("../src/api/assignmentsApi.js", () => ({
  fetchAssignment: vi.fn(),
  fetchMySubmissions: vi.fn(),
  submitAssignment: vi.fn(),
}));

const future = new Date(Date.now() + 86400000).toISOString().replace("Z", "");

function renderPage() {
  return render(
    <MemoryRouter initialEntries={["/assignments/5"]}>
      <Routes>
        <Route path="/assignments/:assignmentId" element={<AssignmentSubmit />} />
      </Routes>
    </MemoryRouter>
  );
}

beforeEach(() => {
  Object.values(api).forEach((f) => f.mockReset());
  api.fetchAssignment.mockResolvedValue({ id: 5, title: "HW1", description: "Do it", due_date: future });
  api.fetchMySubmissions.mockResolvedValue([]);
});

test("US8 renders the assignment with its form", async () => {
  renderPage();
  expect(await screen.findByText("HW1")).toBeInTheDocument();
  expect(screen.getByLabelText("Answer text")).toBeInTheDocument();
});

test("US8 submitting text calls the API and shows the submission", async () => {
  api.submitAssignment.mockResolvedValue({ id: 1, text_content: "done", submitted_at: "2024-01-01T00:00:00" });
  renderPage();
  await screen.findByText("HW1");
  fireEvent.change(screen.getByLabelText("Answer text"), { target: { value: "done" } });
  fireEvent.click(screen.getByRole("button", { name: "Submit" }));
  await waitFor(() => expect(api.submitAssignment).toHaveBeenCalledWith("5", { text: "done", file: null }));
  expect(await screen.findByText("Your submission")).toBeInTheDocument();
});

test("US8 empty submit shows a validation error without calling the API", async () => {
  renderPage();
  await screen.findByText("HW1");
  fireEvent.click(screen.getByRole("button", { name: "Submit" }));
  expect(await screen.findByRole("alert")).toBeInTheDocument();
  expect(api.submitAssignment).not.toHaveBeenCalled();
});

test("US8 shows server error such as Due date passed", async () => {
  api.submitAssignment.mockRejectedValue({ response: { data: { detail: "Due date passed" } } });
  renderPage();
  await screen.findByText("HW1");
  fireEvent.change(screen.getByLabelText("Answer text"), { target: { value: "late" } });
  fireEvent.click(screen.getByRole("button", { name: "Submit" }));
  expect(await screen.findByText("Due date passed")).toBeInTheDocument();
});
