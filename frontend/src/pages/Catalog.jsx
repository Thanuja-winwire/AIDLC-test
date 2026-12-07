import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { fetchCourses } from "../api/catalogApi.js";
import { Badge, Card, EmptyState, ErrorBanner, Spinner } from "../components/ui.jsx";

const CATEGORIES = ["Programming", "Data", "Design", "Business"];

function useDebounced(value, delay = 300) {
  const [debounced, setDebounced] = useState(value);
  useEffect(() => {
    const t = setTimeout(() => setDebounced(value), delay);
    return () => clearTimeout(t);
  }, [value, delay]);
  return debounced;
}

export default function Catalog() {
  const [q, setQ] = useState("");
  const [category, setCategory] = useState("");
  const [courses, setCourses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [attempt, setAttempt] = useState(0);
  const debouncedQ = useDebounced(q);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError("");
    fetchCourses({ q: debouncedQ, category })
      .then((data) => {
        if (!cancelled) setCourses(Array.isArray(data) ? data : []);
      })
      .catch(() => {
        if (!cancelled) setError("We couldn't load the course catalog. Please try again.");
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [debouncedQ, category, attempt]);

  return (
    <section>
      <div className="mb-8">
        <h1 className="text-3xl font-bold tracking-tight text-slate-900">Course catalog</h1>
        <p className="mt-1 text-slate-500">Find the right course by keyword or category.</p>
      </div>

      <div className="mb-8 flex flex-col gap-3 sm:flex-row">
        <div className="relative flex-1">
          <svg
            viewBox="0 0 24 24"
            className="pointer-events-none absolute left-3 top-1/2 h-5 w-5 -translate-y-1/2 text-slate-400"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            aria-hidden="true"
          >
            <circle cx="11" cy="11" r="7" />
            <path d="m20 20-3.5-3.5" />
          </svg>
          <input
            type="search"
            aria-label="Search courses"
            placeholder="Search courses by title or description"
            value={q}
            onChange={(e) => setQ(e.target.value)}
            className="w-full rounded-lg border border-slate-300 bg-white py-2.5 pl-10 pr-3 text-sm shadow-sm focus:border-brand-600 focus:outline-none focus:ring-2 focus:ring-brand-100"
          />
        </div>
        <select
          aria-label="Filter by category"
          value={category}
          onChange={(e) => setCategory(e.target.value)}
          className="rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm shadow-sm focus:border-brand-600 focus:outline-none focus:ring-2 focus:ring-brand-100 sm:w-56"
        >
          <option value="">All categories</option>
          {CATEGORIES.map((c) => (
            <option key={c} value={c}>
              {c}
            </option>
          ))}
        </select>
      </div>

      {loading && <Spinner label="Loading courses..." />}

      {!loading && error && <ErrorBanner message={error} onRetry={() => setAttempt((n) => n + 1)} />}

      {!loading && !error && courses.length === 0 && (
        <EmptyState title="No courses found" message="Try a different keyword or clear the category filter." />
      )}

      {!loading && !error && courses.length > 0 && (
        <ul className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {courses.map((course) => (
            <li key={course.id}>
              <Link to={`/courses/${course.id}`} className="block h-full">
                <Card className="flex h-full flex-col p-5">
                  <div className="mb-3">
                    <Badge>{course.category}</Badge>
                  </div>
                  <h2 className="text-lg font-semibold text-slate-900">{course.title}</h2>
                  <p className="mt-2 line-clamp-3 flex-1 text-sm text-slate-600">{course.description}</p>
                  <p className="mt-4 border-t border-slate-100 pt-3 text-xs text-slate-500">
                    By {course.instructor_name}
                  </p>
                </Card>
              </Link>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
