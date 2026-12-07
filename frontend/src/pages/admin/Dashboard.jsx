import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { fetchStats } from "../../api/adminApi.js";
import { errorMessage } from "../../api/client.js";
import { Card, ErrorBanner, Spinner } from "../../components/ui.jsx";

const TILES = [
  { key: "users", label: "Users", tone: "bg-brand-50 text-brand-700" },
  { key: "courses", label: "Courses", tone: "bg-emerald-50 text-emerald-700" },
  { key: "enrollments", label: "Enrollments", tone: "bg-amber-50 text-amber-700" },
  { key: "certificates", label: "Certificates", tone: "bg-slate-100 text-slate-700" },
];

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [error, setError] = useState("");

  const load = useCallback(() => {
    setError("");
    setStats(null);
    fetchStats()
      .then(setStats)
      .catch((err) => setError(errorMessage(err, "Could not load platform statistics.")));
  }, []);

  useEffect(load, [load]);

  return (
    <section className="space-y-8">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">Admin dashboard</h1>
          <p className="mt-1 text-sm text-slate-500">A snapshot of the whole platform.</p>
        </div>
        <div className="flex gap-2 text-sm font-medium">
          <Link to="/admin/users" className="rounded-lg bg-brand-600 px-4 py-2 text-white shadow-sm hover:bg-brand-700">
            Manage users
          </Link>
          <Link
            to="/admin/courses"
            className="rounded-lg bg-white px-4 py-2 text-slate-700 shadow-sm ring-1 ring-inset ring-slate-300 hover:bg-slate-50"
          >
            Manage courses
          </Link>
        </div>
      </div>

      {error && <ErrorBanner message={error} onRetry={load} />}
      {!stats && !error && <Spinner label="Loading statistics..." />}
      {stats && (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {TILES.map((t) => (
            <Card key={t.key} className="p-5" data-testid={`stat-${t.key}`}>
              <span className={`inline-block rounded-full px-2.5 py-0.5 text-xs font-medium ${t.tone}`}>{t.label}</span>
              <p className="mt-3 text-3xl font-bold text-slate-900">{stats[t.key]}</p>
            </Card>
          ))}
        </div>
      )}
    </section>
  );
}
