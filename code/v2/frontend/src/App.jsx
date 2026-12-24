import React, { useEffect, useState } from "react";
import { useAuth } from "./auth.jsx";
import AuthPage from "./pages/AuthPage.jsx";
import DecisionListPage from "./pages/DecisionListPage.jsx";
import DecisionEditorPage from "./pages/DecisionEditorPage.jsx";
import VersionHistoryPage from "./pages/VersionHistoryPage.jsx";
import VersionViewerPage from "./pages/VersionViewerPage.jsx";
import VersionDiffPage from "./pages/VersionDiffPage.jsx";

function useHashRoute() {
  const [hash, setHash] = useState(window.location.hash || "#/");
  useEffect(() => {
    const on = () => setHash(window.location.hash || "#/");
    window.addEventListener("hashchange", on);
    return () => window.removeEventListener("hashchange", on);
  }, []);
  return hash;
}

// Remove trailing slashes but always keep the first character (linear time, no regex).
function stripTrailingSlashes(s) {
  let end = s.length;
  while (end > 1 && s[end - 1] === "/") end -= 1;
  return s.slice(0, end);
}

function NotFoundPage({ path }) {
  return (
    <section
      data-testid="not-found"
      style={{ textAlign: "center", padding: "72px 16px", maxWidth: 480, margin: "0 auto" }}
    >
      <div style={{ fontSize: 56, fontWeight: 700, lineHeight: 1, opacity: 0.25 }} aria-hidden="true">404</div>
      <h1 style={{ margin: "16px 0 8px" }}>Page not found</h1>
      <p className="muted" style={{ marginBottom: 24 }}>
        We couldn't find anything at <code>{path}</code>. The link may be broken or the page may have moved.
      </p>
      <a className="btn btn-primary" href="#/" data-testid="not-found-home">Back to my decisions</a>
    </section>
  );
}

export default function App() {
  const { user, loading, logout } = useAuth();
  const hash = useHashRoute();

  if (loading) {
    return (
      <div className="center-screen">
        <div className="spinner" aria-label="Loading" />
      </div>
    );
  }
  if (!user) return <AuthPage />;

  // Strip any query string, and a trailing slash, before matching.
  const [rawPath, query = ""] = hash.replace(/^#/, "").split("?");
  const path = stripTrailingSlashes(rawPath) || "/";
  const params = new URLSearchParams(query);
  const editor = path.match(/^\/decisions\/(\d+)$/);
  const history = path.match(/^\/decisions\/(\d+)\/history$/);
  const viewer = path.match(/^\/decisions\/(\d+)\/versions\/(\d+)$/);
  const compare = path.match(/^\/decisions\/(\d+)\/compare$/);

  let page;
  if (path === "/") page = <DecisionListPage />;
  else if (editor) page = <DecisionEditorPage key={editor[1]} id={Number(editor[1])} />;
  else if (history) page = <VersionHistoryPage key={history[1]} id={Number(history[1])} />;
  else if (viewer) page = <VersionViewerPage key={`${viewer[1]}-${viewer[2]}`} id={Number(viewer[1])} number={Number(viewer[2])} />;
  else if (compare) {
    const from = Number(params.get("from"));
    const to = Number(params.get("to"));
    page = <VersionDiffPage key={`${compare[1]}-${from}-${to}`} id={Number(compare[1])} from={from} to={to} />;
  } else page = <NotFoundPage path={hash} />;

  return (
    <div className="app-shell">
      <header className="topbar">
        <a className="brand" href="#/">
          <span className="brand-mark">◆</span> Decision Journal
        </a>
        <div className="topbar-right">
          <span className="muted" data-testid="user-email">{user.email}</span>
          <button className="btn btn-ghost" onClick={logout} data-testid="logout-btn">Sign out</button>
        </div>
      </header>
      <main className="container">{page}</main>
    </div>
  );
}
