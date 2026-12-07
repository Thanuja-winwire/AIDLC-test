import { useCallback, useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { CheckCircle2, Circle, Download, ExternalLink, FileText, BookOpen } from "lucide-react";
import client, { errorMessage } from "../../api/client";
import { Badge, Button, Card, EmptyState, ErrorBanner, ProgressBar, Spinner } from "../../components/ui";

function formatSize(bytes) {
  if (!bytes) return "";
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export default function LessonViewer() {
  const { courseId } = useParams();
  const [lessons, setLessons] = useState([]);
  const [listState, setListState] = useState("loading");
  const [listError, setListError] = useState("");
  const [selectedId, setSelectedId] = useState(null);
  const [lesson, setLesson] = useState(null);
  const [lessonState, setLessonState] = useState("idle");
  const [lessonError, setLessonError] = useState("");
  const [completedIds, setCompletedIds] = useState([]);
  const [progress, setProgress] = useState(null);
  const [marking, setMarking] = useState(false);
  const [actionError, setActionError] = useState("");

  const loadLessons = useCallback(() => {
    setListState("loading");
    setListError("");
    client
      .get(`/courses/${courseId}/lessons`)
      .then((res) => {
        setLessons(res.data);
        setSelectedId((current) => current ?? (res.data[0] ? res.data[0].id : null));
        setListState("ready");
      })
      .catch((err) => {
        setListError(errorMessage(err, "We could not load the lessons."));
        setListState("error");
      });
  }, [courseId]);

  useEffect(() => {
    loadLessons();
  }, [loadLessons]);

  const loadLesson = useCallback((id) => {
    setLessonState("loading");
    setLessonError("");
    setActionError("");
    client
      .get(`/lessons/${id}`)
      .then((res) => {
        setLesson(res.data);
        if (res.data.completed) {
          setCompletedIds((ids) => (ids.includes(res.data.id) ? ids : [...ids, res.data.id]));
        }
        setLessonState("ready");
      })
      .catch((err) => {
        setLessonError(errorMessage(err, "We could not load this lesson."));
        setLessonState("error");
      });
  }, []);

  useEffect(() => {
    if (selectedId != null) loadLesson(selectedId);
  }, [selectedId, loadLesson]);

  const markComplete = async () => {
    setMarking(true);
    setActionError("");
    try {
      const res = await client.post(`/lessons/${lesson.id}/complete`);
      setProgress(res.data.progress);
      setLesson((l) => ({ ...l, completed: true }));
      setCompletedIds((ids) => (ids.includes(lesson.id) ? ids : [...ids, lesson.id]));
    } catch (err) {
      setActionError(errorMessage(err, "We could not save your progress."));
    } finally {
      setMarking(false);
    }
  };

  const download = async (attachment) => {
    setActionError("");
    try {
      const res = await client.get(`/attachments/${attachment.id}/download`, { responseType: "blob" });
      const url = URL.createObjectURL(res.data);
      const link = document.createElement("a");
      link.href = url;
      link.download = attachment.filename;
      link.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      setActionError(errorMessage(err, "We could not download that file."));
    }
  };

  if (listState === "loading") {
    return (
      <div className="flex justify-center py-16" data-testid="lessonviewer-loading">
        <Spinner label="Loading lessons" />
      </div>
    );
  }
  if (listState === "error") {
    return <ErrorBanner message={listError} onRetry={loadLessons} />;
  }
  if (lessons.length === 0) {
    return (
      <EmptyState
        icon={BookOpen}
        title="No lessons yet"
        message="The instructor has not added any lessons to this course. Check back soon."
      />
    );
  }

  return (
    <div className="grid gap-6 lg:grid-cols-[18rem_1fr]">
      <aside className="space-y-4">
        <Card className="p-4">
          <div className="mb-2 flex items-center justify-between text-sm">
            <span className="font-medium text-slate-700">Your progress</span>
            <span className="text-slate-500" data-testid="lessonviewer-progress-text">
              {progress ? `${progress.percent}%` : `${completedIds.length}/${lessons.length} lessons`}
            </span>
          </div>
          <ProgressBar percent={progress ? progress.percent : Math.round((completedIds.length * 100) / lessons.length)} />
        </Card>
        <nav aria-label="Lessons" className="rounded-xl border border-slate-200 bg-white p-2 shadow-sm">
          <ol className="space-y-1">
            {lessons.map((l, index) => {
              const done = completedIds.includes(l.id);
              const active = l.id === selectedId;
              return (
                <li key={l.id}>
                  <button
                    type="button"
                    onClick={() => setSelectedId(l.id)}
                    data-testid={`lessonviewer-lesson-${l.id}`}
                    aria-current={active ? "true" : undefined}
                    className={`flex w-full items-center gap-3 rounded-lg px-3 py-2 text-left text-sm transition focus:outline-none focus:ring-2 focus:ring-brand-500 ${
                      active ? "bg-brand-50 font-medium text-brand-700" : "text-slate-700 hover:bg-slate-100"
                    }`}
                  >
                    {done ? (
                      <CheckCircle2 size={18} className="shrink-0 text-emerald-600" aria-label="Completed" />
                    ) : (
                      <Circle size={18} className="shrink-0 text-slate-300" aria-hidden="true" />
                    )}
                    <span className="truncate">
                      {index + 1}. {l.title}
                    </span>
                  </button>
                </li>
              );
            })}
          </ol>
        </nav>
      </aside>

      <section aria-live="polite">
        {lessonState === "loading" && (
          <div className="flex justify-center py-16" data-testid="lessonviewer-lesson-loading">
            <Spinner label="Loading lesson" />
          </div>
        )}
        {lessonState === "error" && (
          <ErrorBanner message={lessonError} onRetry={() => loadLesson(selectedId)} />
        )}
        {lessonState === "ready" && lesson && (
          <Card className="space-y-6">
            <div className="flex flex-wrap items-start justify-between gap-3">
              <h1 data-testid="lessonviewer-lesson-title">{lesson.title}</h1>
              {lesson.completed && (
                <Badge tone="success">
                  <CheckCircle2 size={14} aria-hidden="true" /> Completed
                </Badge>
              )}
            </div>

            <div className="whitespace-pre-wrap leading-relaxed text-slate-700">{lesson.content}</div>

            {lesson.video_url && (
              <a
                href={lesson.video_url}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-2 text-sm font-medium text-brand-600 hover:text-brand-700"
              >
                <ExternalLink size={16} aria-hidden="true" /> Watch the video
              </a>
            )}

            <div>
              <h3 className="mb-2">Materials</h3>
              {lesson.attachments.length === 0 ? (
                <p className="text-sm text-slate-500">No materials for this lesson.</p>
              ) : (
                <ul className="divide-y divide-slate-100 rounded-lg border border-slate-200">
                  {lesson.attachments.map((a) => (
                    <li key={a.id} className="flex items-center justify-between gap-3 px-4 py-3">
                      <span className="flex min-w-0 items-center gap-2 text-sm text-slate-700">
                        <FileText size={18} className="shrink-0 text-slate-400" aria-hidden="true" />
                        <span className="truncate">{a.filename}</span>
                        <span className="text-xs text-slate-400">{formatSize(a.size_bytes)}</span>
                      </span>
                      <Button
                        variant="secondary"
                        onClick={() => download(a)}
                        data-testid={`lessonviewer-download-${a.id}`}
                      >
                        <Download size={16} aria-hidden="true" /> Download
                      </Button>
                    </li>
                  ))}
                </ul>
              )}
            </div>

            {actionError && <ErrorBanner message={actionError} />}

            <div className="flex justify-end border-t border-slate-100 pt-4">
              <Button
                variant="success"
                onClick={markComplete}
                disabled={marking || lesson.completed}
                data-testid="lessonviewer-complete-button"
              >
                <CheckCircle2 size={16} aria-hidden="true" />
                {lesson.completed ? "Completed" : marking ? "Saving…" : "Mark as complete"}
              </Button>
            </div>
          </Card>
        )}
      </section>
    </div>
  );
}
