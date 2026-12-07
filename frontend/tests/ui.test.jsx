// @vitest-environment jsdom
import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import client, { TOKEN_KEY, errorMessage } from "../src/api/client";
import {
  Badge, Button, Card, EmptyState, ErrorBanner, Field, ProgressBar, Spinner,
} from "../src/components/ui";

afterEach(() => {
  cleanup();
  localStorage.clear();
});

describe("api client", () => {
  it("US6: sends the stored token as a bearer header", async () => {
    localStorage.setItem(TOKEN_KEY, "tok");
    const handler = client.interceptors.request.handlers[0].fulfilled;
    expect((await handler({ headers: {} })).headers.Authorization).toBe("Bearer tok");
    localStorage.clear();
    expect((await handler({ headers: {} })).headers.Authorization).toBeUndefined();
  });

  it("US6: errorMessage prefers the server detail", () => {
    expect(errorMessage({ response: { data: { detail: "Nope" } } })).toBe("Nope");
    expect(errorMessage({}, "fallback")).toBe("fallback");
    expect(errorMessage({})).toMatch(/went wrong/);
  });
});

describe("ui kit", () => {
  it("US6: renders every shared component", () => {
    const retry = vi.fn();
    render(
      <div>
        <Button variant="danger">Del</Button>
        <Card>card body</Card>
        <Field label="Name" id="n" error="Required"><input id="n" /></Field>
        <Spinner />
        <EmptyState title="Empty" message="Nothing here" />
        <ErrorBanner message="Bad" onRetry={retry} />
        <Badge tone="info">b</Badge>
        <ProgressBar percent={150} />
      </div>,
    );
    expect(screen.getByText("Required")).toBeTruthy();
    expect(screen.getByText("Nothing here")).toBeTruthy();
    fireEvent.click(screen.getByRole("button", { name: /try again|retry/i }));
    expect(retry).toHaveBeenCalled();
    expect(screen.getByRole("progressbar").getAttribute("aria-valuenow")).toBe("100");
  });
});
