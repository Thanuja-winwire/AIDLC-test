import React, { useState } from "react";
import { useAuth } from "../auth.jsx";

export default function AuthPage() {
  const { authenticate } = useAuth();
  const [mode, setMode] = useState("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState(null);
  const [fields, setFields] = useState({});
  const [busy, setBusy] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setError(null);
    setFields({});
    setBusy(true);
    try {
      await authenticate(mode, email, password);
    } catch (err) {
      setError(err.message);
      setFields(err.fields || {});
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="auth-wrap">
      <div className="auth-hero">
        <div className="brand brand-lg"><span className="brand-mark">◆</span> Decision Journal</div>
        <h1>Make better decisions, then learn from them.</h1>
        <ul className="hero-list">
          <li>Compare options with weighted pros and cons</li>
          <li>Save your final choice and why you made it</li>
          <li>Come back later and review how it turned out</li>
        </ul>
      </div>
      <form className="card auth-card" onSubmit={submit} noValidate>
        <h2>{mode === "login" ? "Welcome back" : "Create your account"}</h2>
        <p className="muted">{mode === "login" ? "Sign in to your journal." : "Start recording decisions in minutes."}</p>

        {error && <div className="banner banner-error" role="alert" data-testid="auth-error">{error}</div>}

        <label className="field">
          <span>Email</span>
          <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} autoComplete="email"
                 data-testid="email-input" className={fields.email ? "invalid" : ""} />
          {fields.email && <small className="field-error">{fields.email}</small>}
        </label>
        <label className="field">
          <span>Password</span>
          <input type="password" value={password} onChange={(e) => setPassword(e.target.value)}
                 autoComplete={mode === "login" ? "current-password" : "new-password"}
                 data-testid="password-input" className={fields.password ? "invalid" : ""} />
          {fields.password ? <small className="field-error">{fields.password}</small>
            : mode === "register" && <small className="muted">At least 8 characters.</small>}
        </label>

        <button type="submit" className="btn btn-primary btn-block" disabled={busy} data-testid="auth-submit">
          {busy ? "Please wait…" : mode === "login" ? "Sign in" : "Create account"}
        </button>
        <button type="button" className="btn btn-link" data-testid="auth-toggle"
                onClick={() => { setMode(mode === "login" ? "register" : "login"); setError(null); setFields({}); }}>
          {mode === "login" ? "New here? Create an account" : "Already registered? Sign in"}
        </button>
      </form>
    </div>
  );
}
