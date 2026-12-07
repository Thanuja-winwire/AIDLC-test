import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";
import App from "../src/App.jsx";

beforeEach(() => {
  global.fetch = vi.fn().mockResolvedValue({ ok: true, status: 200, json: async () => [] });
});

describe("App routes", () => {
  it("US4-AC1 shows guidance on the fallback route", () => {
    render(
      <MemoryRouter initialEntries={["/"]}>
        <App />
      </MemoryRouter>
    );
    expect(screen.getByText(/manage its lessons/i)).toBeInTheDocument();
  });

  it("US4-AC1 mounts the course editor on the instructor course route", async () => {
    render(
      <MemoryRouter initialEntries={["/instructor/courses/1"]}>
        <App />
      </MemoryRouter>
    );
    expect(screen.queryByText(/manage its lessons/i)).not.toBeInTheDocument();
    await vi.waitFor(() => expect(fetch).toHaveBeenCalled());
  });
});
