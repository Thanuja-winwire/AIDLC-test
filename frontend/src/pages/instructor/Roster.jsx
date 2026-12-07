import { useCallback, useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { fetchStudentsProgress } from "../../api/progressApi.js";
import { Card, EmptyState, ErrorBanner, ProgressBar, Spinner } from "../../components/ui.jsx";

// Instructor view: each enrolled student with their course progress percentage.
export default function Roster() {
  const { courseId } = useParams();
  const [students, setStudents] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      setStudents(await fetchStudentsProgress(courseId));
    } catch (e) {
      setError(e?.message || "Could not load student progress.");
    } finally {
      setLoading(false);
    }
  }, [courseId]);

  useEffect(() => {
    load();
  }, [load]);

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold text-slate-900">Student progress</h1>
      {loading && <Spinner label="Loading students..." />}
      {!loading && error && <ErrorBanner message={error} onRetry={load} />}
      {!loading && !error && students.length === 0 && (
        <EmptyState title="No students yet" message="Students who enroll in this course will appear here." />
      )}
      {!loading && !error && students.length > 0 && (
        <Card className="divide-y divide-slate-100">
          {students.map((s) => (
            <div key={s.student_id} className="flex items-center gap-4 px-5 py-4">
              <span className="w-48 truncate text-sm font-medium text-slate-800">{s.name}</span>
              <div className="flex-1">
                <ProgressBar percent={s.percent} label={`${s.name} progress`} />
              </div>
              <span className="w-12 text-right text-sm font-semibold text-slate-700">{s.percent}%</span>
            </div>
          ))}
        </Card>
      )}
    </div>
  );
}
