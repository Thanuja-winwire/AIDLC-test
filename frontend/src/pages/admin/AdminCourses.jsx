import { useEffect, useState } from "react";
import { deleteAdminCourse, listAdminCourses, updateAdminCourse } from "../../api/admin.js";
import { Badge, Button, Card, ConfirmDialog, EmptyState, ErrorState, Input, Spinner } from "../../components/ui/index.jsx";

export default function AdminCourses() {
  const [courses, setCourses] = useState(null);
  const [error, setError] = useState(null);
  const [editing, setEditing] = useState(null);
  const [pendingDelete, setPendingDelete] = useState(null);

  const load = () => {
    setError(null);
    listAdminCourses().then(setCourses).catch((e) => setError(e.message));
  };
  useEffect(load, []);

  const run = async (action) => {
    try {
      await action();
      load();
    } catch (e) {
      setError(e.message);
    }
  };

  const saveEdit = async (e) => {
    e.preventDefault();
    const { id, title, description } = editing;
    setEditing(null);
    await run(() => updateAdminCourse(id, { title, description }));
  };

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold tracking-tight">Courses</h1>
      {error && <ErrorState message={error} onRetry={load} />}
      {!error && !courses && <Spinner label="Loading courses" />}
      {courses && courses.length === 0 && (
        <EmptyState title="No courses yet" message="Courses created by instructors will appear here." />
      )}

      {editing && (
        <Card>
          <form onSubmit={saveEdit} className="space-y-4" aria-label="Edit course">
            <Input id="edit-title" label="Title" required value={editing.title}
              onChange={(e) => setEditing({ ...editing, title: e.target.value })} />
            <Input id="edit-desc" label="Description" value={editing.description}
              onChange={(e) => setEditing({ ...editing, description: e.target.value })} />
            <div className="flex gap-2">
              <Button type="submit">Save changes</Button>
              <Button variant="secondary" onClick={() => setEditing(null)}>Cancel</Button>
            </div>
          </form>
        </Card>
      )}

      {courses && courses.length > 0 && (
        <ul className="space-y-3">
          {courses.map((c) => (
            <li key={c.id}>
              <Card className="flex flex-wrap items-center justify-between gap-4">
                <div>
                  <p className="font-medium">{c.title}</p>
                  <p className="mt-1 text-sm text-slate-500">
                    {c.instructor_name ?? "No instructor"} · {c.enrollment_count} enrolled
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  <Badge tone={c.is_published ? "green" : "amber"}>{c.is_published ? "Published" : "Unpublished"}</Badge>
                  <Button variant="secondary" onClick={() => setEditing({ id: c.id, title: c.title, description: c.description })}>Edit</Button>
                  <Button variant="secondary" onClick={() => run(() => updateAdminCourse(c.id, { is_published: !c.is_published }))}>
                    {c.is_published ? "Unpublish" : "Publish"}
                  </Button>
                  <Button variant="danger" onClick={() => setPendingDelete(c)}>Delete</Button>
                </div>
              </Card>
            </li>
          ))}
        </ul>
      )}

      {pendingDelete && (
        <ConfirmDialog
          title="Delete course"
          message={`Delete “${pendingDelete.title}” and its enrollments? This cannot be undone.`}
          confirmLabel="Delete course"
          onCancel={() => setPendingDelete(null)}
          onConfirm={async () => {
            const id = pendingDelete.id;
            setPendingDelete(null);
            await run(() => deleteAdminCourse(id));
          }}
        />
      )}
    </div>
  );
}
