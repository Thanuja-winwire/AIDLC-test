import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";

const { get, create } = vi.hoisted(() => {
  const get = vi.fn();
  return { get, create: vi.fn(() => ({ get })) };
});

vi.mock("axios", () => ({ default: { create, get } }));

import * as clientModule from "../src/api/client.js";
import { api, ApiError, downloadAttachment } from "../src/api/client.js";

const ok = (body, status = 200) => ({ ok: true, status, json: async () => body });

beforeEach(() => {
  get.mockReset();
  get.mockResolvedValue({ data: [{ id: 1, title: "Python 101" }] });
  localStorage.setItem("token", "tkn");
  global.fetch = vi.fn();
});

afterEach(() => {
  localStorage.clear();
  vi.restoreAllMocks();
});

describe("api/client (catalog)", () => {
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

describe("shared api client (lessons)", () => {
  it("US4-AC1 get/post/put/del send the bearer token to /api", async () => {
    fetch.mockResolvedValue(ok({ a: 1 }));
    await api.get("/courses/1/lessons");
    expect(fetch.mock.calls[0][0]).toBe("/api/courses/1/lessons");
    expect(fetch.mock.calls[0][1].headers.Authorization).toBe("Bearer tkn");
    await api.post("/x", { t: 1 });
    await api.put("/x", { t: 2 });
    expect(fetch.mock.calls[2][1].method).toBe("PUT");
    fetch.mockResolvedValueOnce({ ok: true, status: 204 });
    expect(await api.del("/x")).toBeNull();
  });

  it("US4-AC2 uploads a file as multipart form data", async () => {
    fetch.mockResolvedValueOnce(ok({ id: 1 }, 201));
    await api.upload("/lessons/1/attachments", new File(["x"], "n.pdf"));
    expect(fetch.mock.calls[0][1].body).toBeInstanceOf(FormData);
  });

  it("US4-AC3 raises ApiError with the backend detail on rejection", async () => {
    fetch.mockResolvedValueOnce({ ok: false, status: 400, json: async () => ({ detail: "not allowed" }) });
    await expect(api.upload("/p", new File(["x"], "a.exe"))).rejects.toMatchObject({ message: "not allowed", status: 400 });
    fetch.mockResolvedValueOnce({ ok: false, status: 422, json: async () => ({ detail: [{ msg: "bad" }] }) });
    await expect(api.get("/p")).rejects.toBeInstanceOf(ApiError);
    fetch.mockResolvedValueOnce({ ok: false, status: 500, json: async () => { throw new Error("x"); } });
    await expect(api.get("/p")).rejects.toThrow("Request failed (500)");
  });

  it("US4-AC2 downloads an attachment with auth", async () => {
    localStorage.clear();
    fetch.mockResolvedValueOnce({ ok: true, blob: async () => new Blob(["x"]) });
    URL.createObjectURL = vi.fn(() => "blob:x");
    URL.revokeObjectURL = vi.fn();
    vi.spyOn(HTMLAnchorElement.prototype, "click").mockImplementation(() => {});
    await downloadAttachment({ id: 5, filename: "n.pdf" });
    expect(URL.revokeObjectURL).toHaveBeenCalled();
    fetch.mockResolvedValueOnce({ ok: false, status: 403 });
    await expect(downloadAttachment({ id: 5, filename: "n.pdf" })).rejects.toBeInstanceOf(ApiError);
  });
});
