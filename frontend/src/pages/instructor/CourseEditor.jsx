import { useCallback, useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { downloadAttachment, lessonsApi } from "../../api/lessonsApi.js";
import { Button, Card, EmptyState, ErrorBanner, Spinner } from "../../components/ui.jsx";

const inputClass =
  "mt-1 block w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-800 placeholder-slate-400 shadow-sm focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/30";

function LessonForm({ initial, submitLabel, onSubmit, onCancel }) {
  const [form, setForm] = useState({ title: "", content: "", video_url: "", ...initial });
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const set = (key) => (e) => setForm({ ...form, [key]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    setSaving(true);
    setError("");
    try {
      await onSubmit({
        title: form.title,
        content: form.content,
        video_url: (form.video_url || "").trim() || null,
      });
    } catch (err) {
      setError(err.message);
      setSaving(false);
    }
  };

  return (
    <form onSubmit={submit} className="space-y-4">
      <label className="block text-sm font-medium text-slate-700">
        Lesson title
        <input className={inputClass} value={form.title} onChange={set("title")} required maxLength={200} placeholder="e.g. Introduction" />
      </label>
      <label className="block text-sm font-medium text-slate-700">
        Content
        <textarea className={inputClass} rows={4} value={form.content} onChange={set("content")} placeholder="Lesson notes or text" />
      </label>
      <label className="block text-sm font-medium text-slate-700">
        Video link (optional)
        <input className={inputClass} value={form.video_url || ""} onChange={set("video_url")} placeholder="https://…" />
      </label>
      {error && <ErrorBanner>{error}</ErrorBanner>}
      <div className="flex gap-2">
        <Button type="submit" disabled={saving}>{saving ? "Saving…" : submitLabel}</Button>
        <Button type="button" variant="secondary" onClick={onCancel}>Cancel</Button>
      </div>
    </form>
  );
}

function Attachments({ lesson, onChanged }) {
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const run = async (fn) => {
    setError("");
    try {
      await fn();
    } catch (err) {
      setError(err.message);
    }
  };

  const upload = async (e) => {
    const file = e.target.files?.[0];
    e.target.value = "";
    if (!file) return;
    setBusy(true);
    await run(async () => {
      await lessonsApi.upload(lesson.id, file);
      await onChanged();
    });
    setBusy(false);
  };

  return (
    <div className="mt-4 border-t border-slate-100 pt-3">
      <div className="flex items-center justify-between">
        <h4 className="text-xs font-semibold uppercase tracking-wide text-slate-500">Materials</h4>
        <label className="cursor-pointer text-sm font-medium text-indigo-600 hover:text-indigo-700">
          {busy ? "Uploading…" : "📎 Attach file"}
          <input type="file" className="sr-only" onChange={upload} disabled={busy} aria-label={`Attach file to ${lesson.title}`} />
        </label>
      </div>
      {lesson.attachments.length === 0 ? (
        <p className="mt-2 text-sm text-slate-400">No files attached yet.</p>
      ) : (
        <ul className="mt-2 space-y-1.5">
          {lesson.attachments.map((a) => (
            <li key={a.id} className="flex items-center justify-between rounded-lg bg-slate-50 px-3 py-1.5 text-sm">
              <button type="button" onClick={() => run(() => downloadAttachment(a))} className="truncate text-left font-medium text-indigo-600 hover:underline">
                ⬇ {a.filename}
              </button>
              <span className="ml-3 flex shrink-0 items-center gap-3 text-xs text-slate-500">
                {(a.size_bytes / 1024).toFixed(1)} KB
                <button
                  type="button"
                  className="text-red-600 hover:underline"
                  aria-label={`Remove ${a.filename}`}
                  onClick={() => run(async () => { await lessonsApi.removeAttachment(a.id); await onChanged(); })}
                >
                  Remove
                </button>
              </span>
            </li>
          ))}
        </ul>
      )}
      {error && <div className="mt-2"><ErrorBanner>{error}</ErrorBanner></div>}
    </div>
  );
}

export function LessonsTab({ courseId }) {
  const [lessons, setLessons] = useState(null);
  const [error, setError] = useState("");
  const [editing, setEditing] = useState(null); // lesson id, "new", or null

  const load = useCallback(async () => {
    try {
      setLessons(await lessonsApi.list(courseId));
      setError("");
    } catch (err) {
      setError(err.message);
      setLessons((prev) => prev ?? []);
    }
  }, [courseId]);

  useEffect(() => {
    load();
  }, [load]);

  const act = async (fn) => {
    setError("");
    try {
      await fn();
      await load();
    } catch (err) {
      setError(err.message);
    }
  };

  const move = (lesson, delta) =>
    act(() => lessonsApi.update(lesson.id, {
      title: lesson.title, content: lesson.content, video_url: lesson.video_url, position: lesson.position + delta,
    }));

  const remove = (lesson) => {
    if (window.confirm(`Delete "${lesson.title}"? This also removes its files.`)) {
      act(() => lessonsApi.remove(lesson.id));
    }
  };

  if (lessons === null) return <Spinner />;

  return (
    <section aria-label="Lessons" className="space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-semibold text-slate-900">Lessons</h2>
        {editing !== "new" && <Button onClick={() => setEditing("new")}>＋ Add lesson</Button>}
      </div>
      {error && <ErrorBanner>{error}</ErrorBanner>}

      {editing === "new" && (
        <Card>
          <div className="p-5">
            <LessonForm
              submitLabel="Add lesson"
              onCancel={() => setEditing(null)}
              onSubmit={async (data) => { await lessonsApi.create(courseId, data); setEditing(null); await load(); }}
            />
          </div>
        </Card>
      )}

      {lessons.length === 0 && editing !== "new" ? (
        <EmptyState title="No lessons yet">Add your first lesson to start building this course.</EmptyState>
      ) : (
        <ol className="space-y-3">
          {lessons.map((lesson, i) => (
            <li key={lesson.id}>
              <Card>
                <div className="p-5">
                  {editing === lesson.id ? (
                    <LessonForm
                      initial={lesson}
                      submitLabel="Save changes"
                      onCancel={() => setEditing(null)}
                      onSubmit={async (data) => { await lessonsApi.update(lesson.id, data); setEditing(null); await load(); }}
                    />
                  ) : (
                    <>
                      <div className="flex items-start justify-between gap-4">
                        <div className="min-w-0">
                          <p className="text-xs font-medium text-slate-400">Lesson {lesson.position}</p>
                          <h3 className="truncate text-base font-semibold text-slate-900">{lesson.title}</h3>
                          {lesson.content && <p className="mt-1 whitespace-pre-line text-sm text-slate-600">{lesson.content}</p>}
                          {lesson.video_url && (
                            <a href={lesson.video_url} target="_blank" rel="noreferrer" className="mt-2 inline-block text-sm font-medium text-indigo-600 hover:underline">
                              ▶ Watch video
                            </a>
                          )}
                        </div>
                        <div className="flex shrink-0 gap-1.5">
                          <Button variant="secondary" disabled={i === 0} onClick={() => move(lesson, -1)} aria-label={`Move ${lesson.title} up`}>↑</Button>
                          <Button variant="secondary" disabled={i === lessons.length - 1} onClick={() => move(lesson, 1)} aria-label={`Move ${lesson.title} down`}>↓</Button>
                          <Button variant="secondary" onClick={() => setEditing(lesson.id)}>Edit</Button>
                          <Button variant="danger" onClick={() => remove(lesson)}>Delete</Button>
                        </div>
                      </div>
                      <Attachments lesson={lesson} onChanged={load} />
                    </>
                  )}
                </div>
              </Card>
            </li>
          ))}
        </ol>
      )}
    </section>
  );
}

export default function CourseEditor() {
  const { courseId } = useParams();
  const [tab, setTab] = useState("lessons");

  return (
    <main className="mx-auto max-w-3xl px-4 py-8">
      <header className="mb-6">
        <h1 className="text-2xl font-bold tracking-tight text-slate-900">Course editor</h1>
        <p className="mt-1 text-sm text-slate-500">Manage the content learners will see.</p>
      </header>
      <nav className="mb-6 flex gap-1 border-b border-slate-200" aria-label="Course sections">
        <button
          type="button"
          onClick={() => setTab("lessons")}
          className={`-mb-px border-b-2 px-4 py-2 text-sm font-medium ${tab === "lessons" ? "border-indigo-600 text-indigo-700" : "border-transparent text-slate-500 hover:text-slate-700"}`}
        >
          Lessons
        </button>
      </nav>
      {tab === "lessons" && <LessonsTab courseId={courseId} />}
    </main>
  );
}
