import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

vi.mock("../src/api/lessonsApi.js", () => ({
  lessonsApi: {
    list: vi.fn(),
    create: vi.fn(),
    update: vi.fn(),
    remove: vi.fn(),
    upload: vi.fn(),
    removeAttachment: vi.fn(),
  },
  downloadAttachment: vi.fn(),
}));

import { lessonsApi } from "../src/api/lessonsApi.js";
import { LessonsTab } from "../src/pages/instructor/CourseEditor.jsx";

const lesson = {
  id: 1,
  title: "Intro",
  content: "Welcome",
  video_url: "https://example.com/v",
  position: 1,
  attachments: [{ id: 5, filename: "notes.pdf", size_bytes: 2048 }],
};

describe("Lessons tab", () => {
  it("US4-AC1 renders ordered lessons with materials", async () => {
    lessonsApi.list.mockResolvedValue([lesson]);
    render(<LessonsTab courseId="1" />);
    expect(await screen.findByText("Intro")).toBeInTheDocument();
    expect(screen.getByText(/notes\.pdf/)).toBeInTheDocument();
  });

  it("US4-AC4 shows the video link", async () => {
    lessonsApi.list.mockResolvedValue([lesson]);
    render(<LessonsTab courseId="1" />);
    const link = await screen.findByRole("link", { name: /watch video/i });
    expect(link).toHaveAttribute("href", "https://example.com/v");
  });

  it("US4-AC3 shows the backend error when an upload is rejected", async () => {
    lessonsApi.list.mockResolvedValue([lesson]);
    lessonsApi.upload.mockRejectedValue(new Error("File type '.exe' is not allowed"));
    render(<LessonsTab courseId="1" />);
    const input = await screen.findByLabelText(/attach file to intro/i);
    fireEvent.change(input, { target: { files: [new File(["MZ"], "virus.exe")] } });
    await waitFor(() => expect(screen.getByText(/not allowed/i)).toBeInTheDocument());
  });
});
