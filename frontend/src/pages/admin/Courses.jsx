import { useCallback, useEffect, useState } from "react";
import { fetchAdminCourses, removeCourse } from "../../api/adminApi.js";
import { errorMessage } from "../../api/client.js";
import { Badge, Button, Card, EmptyState, ErrorBanner, Spinner } from "../../components/ui.jsx";

export default function Courses() {
  const [courses, setCourses] = useState(null);
  const [error, setError] = useState("");
  const [confirmId, setConfirmId] = useState(null);
  const [busy, setBusy] = useState(false);

  const load = useCallback(() => {
    setError("");
    setCourses(null);
    fetchAdminCourses()
      .then(setCourses)
      .catch((err) => setError(errorMessage(err, "Could not load courses.")));
  }, []);

  useEffect(load, [load]);

  async function confirmRemove(course) {
    setBusy(true);
    setError("");
    try {
      await removeCourse(course.id);
      setCourses((list) => list.filter((c) => c.id !== course.id));
      setConfirmId(null);
    } catch (err) {
      setError(errorMessage(err, "Could not remove the course."));
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-slate-900">Courses</h1>
        <p className="mt-1 text-sm text-slate-500">All courses on the platform, including drafts.</p>
      </div>
      {error && <ErrorBanner message={error} onRetry={courses ? undefined : load} />}
      {!courses && !error && <Spinner label="Loading courses..." />}
      {courses && courses.length === 0 && (
        <EmptyState title="No courses yet" message="Courses created by instructors will appear here." />
      )}
      {courses && courses.length > 0 && (
        <ul className="space-y-3">
          {courses.map((c) => (
            <li key={c.id}>
              <Card className="flex flex-wrap items-center justify-between gap-4 p-4">
                <div>
                  <p className="font-semibold text-slate-900">{c.title}</p>
                  <p className="mt-0.5 text-sm text-slate-500">By {c.instructor_name || "Unknown"}</p>
                </div>
                <div className="flex items-center gap-3">
                  <Badge tone={c.status === "published" ? "success" : "neutral"}>{c.status}</Badge>
                  {confirmId === c.id ? (
                    <>
                      <span className="text-sm text-slate-600">Remove this course and all its content?</span>
                      <Button variant="danger" disabled={busy} onClick={() => confirmRemove(c)}>
                        Confirm remove
                      </Button>
                      <Button variant="secondary" disabled={busy} onClick={() => setConfirmId(null)}>
                        Cancel
                      </Button>
                    </>
                  ) : (
                    <Button variant="secondary" onClick={() => setConfirmId(c.id)}>
                      Remove
                    </Button>
                  )}
                </div>
              </Card>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
