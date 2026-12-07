// @vitest-environment jsdom
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";

vi.mock("../src/api/client", () => ({
  default: { get: vi.fn(), post: vi.fn() },
  errorMessage: (err, fallback) => err?.response?.data?.detail || fallback,
}));

import client from "../src/api/client";
import LessonViewer from "../src/pages/student/LessonViewer";

const lessons = [
  { id: 1, course_id: 7, title: "Intro", position: 1 },
  { id: 2, course_id: 7, title: "Loops", position: 2 },
];
const details = {
  1: { id: 1, title: "Intro", content: "Welcome text", video_url: "https://v.example/1", position: 1,
       attachments: [{ id: 9, filename: "slides.pdf", size_bytes: 2048 }], completed: false },
  2: { id: 2, title: "Loops", content: "Loop text", video_url: null, position: 2,
       attachments: [], completed: true },
};

function renderViewer() {
  return render(
    <MemoryRouter initialEntries={["/courses/7/learn"]}>
      <Routes>
        <Route path="/courses/:courseId/learn" element={<LessonViewer />} />
      </Routes>
    </MemoryRouter>,
  );
}

function mockApi() {
  client.get.mockImplementation((url) => {
    if (url === "/courses/7/lessons") return Promise.resolve({ data: lessons });
    const m = url.match(/^\/lessons\/(\d+)$/);
    if (m) return Promise.resolve({ data: details[m[1]] });
    return Promise.reject(new Error("unexpected " + url));
  });
}

beforeEach(() => {
  vi.resetAllMocks();
});
afterEach(cleanup);

describe("LessonViewer", () => {
  it("US6-AC1: lists lessons in order with their materials", async () => {
    mockApi();
    renderViewer();
    expect(screen.getByTestId("lessonviewer-loading")).toBeTruthy();
    await screen.findByText("Welcome text");
    const items = screen.getAllByRole("listitem");
    expect(items[0].textContent).toContain("1. Intro");
    expect(items[1].textContent).toContain("2. Loops");
    expect(screen.getByText("slides.pdf")).toBeTruthy();
    expect(screen.getByText("2.0 KB")).toBeTruthy();
    expect(screen.getByText("Watch the video")).toBeTruthy();
  });

  it("US6-AC1: switching lesson shows its content and completed state", async () => {
    mockApi();
    renderViewer();
    await screen.findByText("Welcome text");
    fireEvent.click(screen.getByTestId("lessonviewer-lesson-2"));
    await screen.findByText("Loop text");
    expect(screen.getByText("No materials for this lesson.")).toBeTruthy();
    expect(screen.getByTestId("lessonviewer-complete-button").disabled).toBe(true);
    expect(screen.getByTestId("lessonviewer-progress-text").textContent).toBe("1/2 lessons");
  });

  it("US6-AC2: mark complete shows the lesson as completed", async () => {
    mockApi();
    client.post.mockResolvedValue({
      data: { progress: { completed_items: 1, total_items: 2, percent: 50 }, certificate_code: null },
    });
    renderViewer();
    await screen.findByText("Welcome text");
    fireEvent.click(screen.getByTestId("lessonviewer-complete-button"));
    await waitFor(() => expect(client.post).toHaveBeenCalledWith("/lessons/1/complete"));
    await waitFor(() => expect(screen.getByTestId("lessonviewer-complete-button").disabled).toBe(true));
    expect(screen.getByTestId("lessonviewer-progress-text").textContent).toBe("50%");
    expect(screen.getAllByText("Completed").length).toBeGreaterThan(0);
  });

  it("US6-AC2: a failed save shows an error and keeps the lesson incomplete", async () => {
    mockApi();
    client.post.mockRejectedValue({ response: { data: { detail: "Not enrolled in this course" } } });
    renderViewer();
    await screen.findByText("Welcome text");
    fireEvent.click(screen.getByTestId("lessonviewer-complete-button"));
    await screen.findByText("Not enrolled in this course");
    expect(screen.getByTestId("lessonviewer-complete-button").disabled).toBe(false);
  });

  it("US6: shows an error with retry when lessons fail to load", async () => {
    client.get.mockRejectedValueOnce({ response: { data: { detail: "Not enrolled in this course" } } });
    renderViewer();
    await screen.findByText("Not enrolled in this course");
    mockApi();
    fireEvent.click(screen.getByRole("button", { name: /try again|retry/i }));
    await screen.findByText("Welcome text");
  });

  it("US6: shows an empty state when the course has no lessons", async () => {
    client.get.mockResolvedValue({ data: [] });
    renderViewer();
    await screen.findByText("No lessons yet");
  });

  it("US6: shows an error when a single lesson fails to load", async () => {
    client.get.mockImplementation((url) =>
      url === "/courses/7/lessons" ? Promise.resolve({ data: lessons }) : Promise.reject(new Error("x")),
    );
    renderViewer();
    await screen.findByText("We could not load this lesson.");
  });

  it("US6: downloads a material through the API", async () => {
    mockApi();
    client.get.mockImplementationOnce(() => Promise.resolve({ data: lessons }));
    URL.createObjectURL = vi.fn(() => "blob:x");
    URL.revokeObjectURL = vi.fn();
    renderViewer();
    await screen.findByText("Welcome text");
    client.get.mockResolvedValueOnce({ data: new Blob(["x"]) });
    fireEvent.click(screen.getByTestId("lessonviewer-download-9"));
    await waitFor(() => expect(client.get).toHaveBeenCalledWith("/attachments/9/download", { responseType: "blob" }));
    await waitFor(() => expect(URL.revokeObjectURL).toHaveBeenCalled());
  });

  it("US6: reports a failed download", async () => {
    mockApi();
    renderViewer();
    await screen.findByText("Welcome text");
    client.get.mockRejectedValueOnce({});
    fireEvent.click(screen.getByTestId("lessonviewer-download-9"));
    await screen.findByText("We could not download that file.");
  });
});
