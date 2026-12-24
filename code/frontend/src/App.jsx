import React, { useEffect, useState } from "react";
import { useAuth } from "./auth.jsx";
import AuthPage from "./pages/AuthPage.jsx";
import DecisionListPage from "./pages/DecisionListPage.jsx";
import DecisionEditorPage from "./pages/DecisionEditorPage.jsx";

function useHashRoute() {
  const [hash, setHash] = useState(window.location.hash || "#/");
  useEffect(() => {
    const on = () => setHash(window.location.hash || "#/");
    window.addEventListener("hashchange", on);
    return () => window.removeEventListener("hashchange", on);
  }, []);
  return hash;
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

  const match = hash.match(/^#\/decisions\/(\d+)/);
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
      <main className="container">
        {match ? <DecisionEditorPage key={match[1]} id={Number(match[1])} /> : <DecisionListPage />}
      </main>
    </div>
  );
}
