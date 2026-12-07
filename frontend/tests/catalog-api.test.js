import { describe, it, expect, vi, beforeEach } from "vitest";

const { get } = vi.hoisted(() => ({ get: vi.fn() }));

vi.mock("axios", () => ({ default: { get } }));

import { fetchCourses } from "../src/api/catalogApi.js";

beforeEach(() => {
  get.mockReset();
  get.mockResolvedValue({ data: [{ id: 1, title: "Python 101" }] });
});

describe("catalogApi.fetchCourses", () => {
  it("US2-AC1: requests /api/courses and returns the course list", async () => {
    const data = await fetchCourses();
    expect(get).toHaveBeenCalledWith("/api/courses", { params: {} });
    expect(data).toEqual([{ id: 1, title: "Python 101" }]);
  });

  it("US2-AC2: sends a trimmed keyword as q", async () => {
    await fetchCourses({ q: "  python " });
    expect(get).toHaveBeenCalledWith("/api/courses", { params: { q: "python" } });
  });

  it("US2-AC3: sends the category and combines it with q", async () => {
    await fetchCourses({ q: "sql", category: " Data " });
    expect(get).toHaveBeenCalledWith("/api/courses", {
      params: { q: "sql", category: "Data" },
    });
  });

  it("US2-AC4: omits empty filters and returns an empty list as is", async () => {
    get.mockResolvedValue({ data: [] });
    const data = await fetchCourses({ q: "   ", category: "" });
    expect(get).toHaveBeenCalledWith("/api/courses", { params: {} });
    expect(data).toEqual([]);
  });
});
