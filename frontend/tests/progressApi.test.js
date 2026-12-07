import { describe, it, expect, vi, beforeEach } from "vitest";

const { get } = vi.hoisted(() => ({ get: vi.fn() }));
vi.mock("axios", () => ({
  default: { create: () => ({ get }) },
}));

import { fetchMyProgress, fetchStudentsProgress } from "../src/api/progressApi.js";

describe("progressApi", () => {
  beforeEach(() => {
    get.mockReset();
    localStorage.clear();
  });

  it("US10-AC1 fetchMyProgress returns the student's progress with auth header", async () => {
    localStorage.setItem("token", "tok");
    get.mockResolvedValue({ data: { percent: 50, completed: 4, total: 8 } });
    const data = await fetchMyProgress(7);
    expect(data.percent).toBe(50);
    expect(get).toHaveBeenCalledWith("/courses/7/progress", {
      headers: { Authorization: "Bearer tok" },
    });
  });

  it("US10-AC2 fetchStudentsProgress returns the instructor's roster progress", async () => {
    localStorage.setItem("token", "tok");
    get.mockResolvedValue({ data: [{ student_id: 1, percent: 25 }] });
    const data = await fetchStudentsProgress(7);
    expect(data).toHaveLength(1);
    expect(get).toHaveBeenCalledWith("/courses/7/progress/students", {
      headers: { Authorization: "Bearer tok" },
    });
  });

  it("US10-AC3 fetchMyProgress works without a token and returns 0% progress", async () => {
    get.mockResolvedValue({ data: { percent: 0, completed: 0, total: 0 } });
    const data = await fetchMyProgress(9);
    expect(data.percent).toBe(0);
    expect(get).toHaveBeenCalledWith("/courses/9/progress", { headers: {} });
  });
});
