import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { downloadAttachment, lessonsApi } from "../src/api/lessonsApi.js";

const ok = (body, status = 200) => ({ ok: true, status, json: async () => body });
const fail = (status, body) => ({ ok: false, status, json: async () => body });

beforeEach(() => {
  localStorage.setItem("token", "tkn");
  global.fetch = vi.fn();
});
afterEach(() => {
  localStorage.clear();
  vi.restoreAllMocks();
});

describe("lessonsApi (real module, fetch stubbed)", () => {
  it("US4-AC1 lists, creates, updates and deletes lessons with auth", async () => {
    fetch.mockResolvedValueOnce(ok([{ id: 1 }]));
    expect(await lessonsApi.list(3)).toEqual([{ id: 1 }]);
    expect(fetch.mock.calls[0][0]).toBe("/api/courses/3/lessons");
    expect(fetch.mock.calls[0][1].headers.Authorization).toBe("Bearer tkn");

    fetch.mockResolvedValueOnce(ok({ id: 2 }, 201));
    await lessonsApi.create(3, { title: "A" });
    expect(fetch.mock.calls[1][1].method).toBe("POST");
    expect(JSON.parse(fetch.mock.calls[1][1].body)).toEqual({ title: "A" });

    fetch.mockResolvedValueOnce(ok({ id: 2 }));
    await lessonsApi.update(2, { position: 1 });
    expect(fetch.mock.calls[2][0]).toBe("/api/lessons/2");
    expect(fetch.mock.calls[2][1].method).toBe("PUT");

    fetch.mockResolvedValueOnce({ ok: true, status: 204 });
    expect(await lessonsApi.remove(2)).toBeNull();
  });

  it("US4-AC2 uploads and removes an attachment", async () => {
    fetch.mockResolvedValueOnce(ok({ id: 9 }, 201));
    await lessonsApi.upload(2, new File(["x"], "n.pdf"));
    expect(fetch.mock.calls[0][0]).toBe("/api/lessons/2/attachments");
    expect(fetch.mock.calls[0][1].body).toBeInstanceOf(FormData);

    fetch.mockResolvedValueOnce({ ok: true, status: 204 });
    await lessonsApi.removeAttachment(9);
    expect(fetch.mock.calls[1][0]).toBe("/api/attachments/9");
  });

  it("US4-AC2 downloads an attachment through an authenticated fetch", async () => {
    fetch.mockResolvedValueOnce({ ok: true, blob: async () => new Blob(["x"]) });
    URL.createObjectURL = vi.fn(() => "blob:x");
    URL.revokeObjectURL = vi.fn();
    const click = vi.spyOn(HTMLAnchorElement.prototype, "click").mockImplementation(() => {});
    await downloadAttachment({ id: 5, filename: "n.pdf" });
    expect(fetch.mock.calls[0][0]).toBe("/api/attachments/5/download");
    expect(click).toHaveBeenCalled();

    fetch.mockResolvedValueOnce({ ok: false, status: 404 });
    await expect(downloadAttachment({ id: 6, filename: "x" })).rejects.toThrow("Download failed");
  });

  it("US4-AC3 surfaces the backend rejection message for a bad upload", async () => {
    fetch.mockResolvedValueOnce(fail(400, { detail: "File type '.exe' is not allowed" }));
    await expect(lessonsApi.upload(2, new File(["MZ"], "v.exe"))).rejects.toThrow("not allowed");

    fetch.mockResolvedValueOnce(fail(413, { detail: [{ msg: "File too large" }] }));
    await expect(lessonsApi.upload(2, new File(["x"], "big.pdf"))).rejects.toThrow("File too large");

    fetch.mockResolvedValueOnce({ ok: false, status: 500, json: async () => { throw new Error("x"); } });
    await expect(lessonsApi.list(1)).rejects.toThrow("Request failed (500)");
  });

  it("US4-AC4 saves a video link on a lesson", async () => {
    fetch.mockResolvedValueOnce(ok({ id: 1, video_url: "https://e.com/v" }));
    await lessonsApi.update(1, { video_url: "https://e.com/v" });
    expect(JSON.parse(fetch.mock.calls[0][1].body).video_url).toBe("https://e.com/v");
  });

  it("US4-AC1 sends no auth header when logged out", async () => {
    localStorage.clear();
    fetch.mockResolvedValueOnce(ok([]));
    await lessonsApi.list(1);
    expect(fetch.mock.calls[0][1].headers.Authorization).toBeUndefined();
  });
});
