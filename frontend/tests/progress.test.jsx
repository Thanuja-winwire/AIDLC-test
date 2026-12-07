import { render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { vi, beforeEach, test, expect } from "vitest";
import CourseProgress from "../src/components/CourseProgress.jsx";
import Roster from "../src/pages/instructor/Roster.jsx";
import * as api from "../src/api/progressApi.js";

vi.mock("../src/api/progressApi.js", () => ({
  fetchMyProgress: vi.fn(),
  fetchStudentsProgress: vi.fn(),
}));

beforeEach(() => {
  Object.values(api).forEach((f) => f.mockReset());
});

test("US10-AC1 course page shows progress percentage and bar", async () => {
  api.fetchMyProgress.mockResolvedValue({ completed_items: 4, total_items: 8, percent: 50, completed_lesson_ids: [] });
  render(<CourseProgress courseId={3} />);
  expect(await screen.findByText("50%")).toBeInTheDocument();
  expect(screen.getByRole("progressbar")).toHaveAttribute("aria-valuenow", "50");
  expect(screen.getByText("4 of 8 items completed")).toBeInTheDocument();
});

test("US10-AC3 course with no items shows empty state", async () => {
  api.fetchMyProgress.mockResolvedValue({ completed_items: 0, total_items: 0, percent: 0, completed_lesson_ids: [] });
  render(<CourseProgress courseId={3} />);
  expect(await screen.findByText("No progress yet")).toBeInTheDocument();
});

test("US10 progress shows an error when loading fails", async () => {
  api.fetchMyProgress.mockRejectedValue(new Error("boom"));
  render(<CourseProgress courseId={3} />);
  expect(await screen.findByRole("alert")).toHaveTextContent("boom");
});

test("US10-AC2 roster lists each student's percentage", async () => {
  api.fetchStudentsProgress.mockResolvedValue([
    { student_id: 1, name: "Sam Student", percent: 50 },
    { student_id: 2, name: "Olive Other", percent: 0 },
  ]);
  render(
    <MemoryRouter initialEntries={["/instructor/courses/3/roster"]}>
      <Routes>
        <Route path="/instructor/courses/:courseId/roster" element={<Roster />} />
      </Routes>
    </MemoryRouter>
  );
  expect(await screen.findByText("Sam Student")).toBeInTheDocument();
  expect(screen.getByText("50%")).toBeInTheDocument();
  expect(screen.getByText("Olive Other")).toBeInTheDocument();
  expect(screen.getByText("0%")).toBeInTheDocument();
});

test("US10-AC2 roster shows empty state with no students", async () => {
  api.fetchStudentsProgress.mockResolvedValue([]);
  render(
    <MemoryRouter initialEntries={["/instructor/courses/3/roster"]}>
      <Routes>
        <Route path="/instructor/courses/:courseId/roster" element={<Roster />} />
      </Routes>
    </MemoryRouter>
  );
  expect(await screen.findByText("No students yet")).toBeInTheDocument();
});
