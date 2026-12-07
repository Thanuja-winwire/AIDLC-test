import { useCallback, useEffect, useState } from "react";
import { fetchMyProgress } from "../api/progressApi.js";
import { Card, EmptyState, ErrorBanner, ProgressBar, Spinner } from "./ui.jsx";

// Student's own progress for one course: completed items / total items.
export default function CourseProgress({ courseId }) {
  const [progress, setProgress] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      setProgress(await fetchMyProgress(courseId));
    } catch (e) {
      setError(e?.message || "Could not load your progress.");
    } finally {
      setLoading(false);
    }
  }, [courseId]);

  useEffect(() => {
    load();
  }, [load]);

  if (loading) return <Spinner label="Loading your progress..." />;
  if (error) return <ErrorBanner message={error} onRetry={load} />;
  if (!progress || progress.total_items === 0) {
    return <EmptyState title="No progress yet" message="This course has no lessons, quizzes or assignments yet." />;
  }

  return (
    <Card className="p-5">
      <div className="mb-3 flex items-baseline justify-between">
        <h3 className="text-base font-semibold text-slate-900">Your progress</h3>
        <span className="text-2xl font-semibold text-brand-700">{progress.percent}%</span>
      </div>
      <ProgressBar percent={progress.percent} label="Course progress" />
      <p className="mt-2 text-sm text-slate-500">
        {progress.completed_items} of {progress.total_items} items completed
      </p>
    </Card>
  );
}
