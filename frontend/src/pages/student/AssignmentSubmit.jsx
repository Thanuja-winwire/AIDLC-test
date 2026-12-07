import { useCallback, useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { fetchAssignment, fetchMySubmissions, submitAssignment } from "../../api/assignmentsApi.js";
import { Badge, Button, Card, EmptyState, ErrorBanner, Spinner } from "../../components/ui.jsx";

function errorMessage(err) {
  return err?.response?.data?.detail || err?.message || "Request failed";
}

export default function AssignmentSubmit() {
  const { assignmentId } = useParams();
  const [assignment, setAssignment] = useState(null);
  const [submission, setSubmission] = useState(null);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState("");
  const [text, setText] = useState("");
  const [file, setFile] = useState(null);
  const [submitting, setSubmitting] = useState(false);
  const [formError, setFormError] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    setLoadError("");
    try {
      const [a, subs] = await Promise.all([fetchAssignment(assignmentId), fetchMySubmissions(assignmentId)]);
      setAssignment(a);
      setSubmission(subs[0] || null);
    } catch (err) {
      setLoadError(errorMessage(err));
    } finally {
      setLoading(false);
    }
  }, [assignmentId]);

  useEffect(() => {
    load();
  }, [load]);

  async function onSubmit(e) {
    e.preventDefault();
    setFormError("");
    if (!text.trim() && !file) {
      setFormError("Add some text or choose a file to submit.");
      return;
    }
    setSubmitting(true);
    try {
      const saved = await submitAssignment(assignmentId, { text, file });
      setSubmission(saved);
      setText("");
      setFile(null);
    } catch (err) {
      setFormError(errorMessage(err));
    } finally {
      setSubmitting(false);
    }
  }

  if (loading) return <Spinner label="Loading assignment..." />;
  if (loadError) return <ErrorBanner message={loadError} onRetry={load} />;
  if (!assignment) return <EmptyState title="Assignment not found" message="It may have been removed." />;

  const due = new Date(assignment.due_date + (assignment.due_date.endsWith("Z") ? "" : "Z"));
  const pastDue = due.getTime() < Date.now();

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div>
        <div className="flex flex-wrap items-center gap-3">
          <h1 className="text-2xl font-semibold text-slate-900">{assignment.title}</h1>
          <Badge tone={pastDue ? "warning" : "brand"}>{pastDue ? "Closed" : "Open"}</Badge>
        </div>
        <p className="mt-1 text-sm text-slate-500">Due {due.toLocaleString()}</p>
        {assignment.description && <p className="mt-3 text-slate-700">{assignment.description}</p>}
      </div>

      {submission && (
        <Card className="p-4">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold text-slate-900">Your submission</h2>
            <Badge tone="success">Submitted</Badge>
          </div>
          <p className="mt-1 text-xs text-slate-500">
            {submission.submitted_at && new Date(submission.submitted_at + "Z").toLocaleString()}
          </p>
          {submission.text_content && <p className="mt-2 whitespace-pre-wrap text-sm text-slate-700">{submission.text_content}</p>}
          {submission.original_filename && <p className="mt-2 text-sm text-slate-700">File: {submission.original_filename}</p>}
        </Card>
      )}

      {pastDue ? (
        <EmptyState title="Submissions are closed" message="The due date has passed for this assignment." />
      ) : (
        <Card className="p-6">
          <form onSubmit={onSubmit} className="space-y-4" noValidate>
            <h2 className="text-base font-semibold text-slate-900">{submission ? "Resubmit" : "Submit your work"}</h2>
            <div>
              <label htmlFor="text" className="block text-sm font-medium text-slate-700">
                Answer text
              </label>
              <textarea
                id="text"
                rows={5}
                value={text}
                onChange={(e) => setText(e.target.value)}
                className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm shadow-sm focus:border-brand-600 focus:outline-none focus:ring-1 focus:ring-brand-600"
              />
            </div>
            <div>
              <label htmlFor="file" className="block text-sm font-medium text-slate-700">
                File (pdf, doc, docx, txt, zip, png, jpg)
              </label>
              <input
                id="file"
                type="file"
                onChange={(e) => setFile(e.target.files?.[0] || null)}
                className="mt-1 block w-full text-sm text-slate-600 file:mr-4 file:rounded-lg file:border-0 file:bg-slate-100 file:px-4 file:py-2 file:text-sm file:font-medium hover:file:bg-slate-200"
              />
            </div>
            {formError && (
              <p role="alert" className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-800">
                {formError}
              </p>
            )}
            <Button type="submit" disabled={submitting}>
              {submitting ? "Submitting..." : "Submit"}
            </Button>
          </form>
        </Card>
      )}
    </div>
  );
}
