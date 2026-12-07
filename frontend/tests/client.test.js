import { describe, it, expect, vi, beforeEach } from "vitest";

const { get, create } = vi.hoisted(() => {
  const get = vi.fn();
  return { get, create: vi.fn(() => ({ get })) };
});

vi.mock("axios", () => ({ default: { create, get } }));

import * as clientModule from "../src/api/client.js";

beforeEach(() => {
  get.mockReset();
  get.mockResolvedValue({ data: [{ id: 1, title: "Python 101" }] });
});

describe("api/client", () => {
  it("US2-AC1: creates the shared client with the /api base URL", () => {
    expect(create).toHaveBeenCalledWith({ baseURL: "/api" });
    expect(clientModule.default).toBeDefined();
  });

  it("US2-AC2: sends a trimmed keyword as q to /courses", async () => {
    const data = await clientModule.fetchCourses({ q: "  python " });
    expect(get).toHaveBeenCalledWith("/courses", { params: { q: "python" } });
    expect(data).toEqual([{ id: 1, title: "Python 101" }]);
  });

  it("US2-AC3: sends category together with q", async () => {
    await clientModule.fetchCourses({ q: "sql", category: " Data " });
    expect(get).toHaveBeenCalledWith("/courses", {
      params: { q: "sql", category: "Data" },
    });
  });

  it("US2-AC4: omits empty filters", async () => {
    get.mockResolvedValue({ data: [] });
    const data = await clientModule.fetchCourses({ q: " ", category: "" });
    expect(get).toHaveBeenCalledWith("/courses", { params: {} });
    expect(data).toEqual([]);
  });
});
