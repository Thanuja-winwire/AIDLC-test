import { useCallback, useEffect, useState } from "react";
import { fetchUsers, updateUser } from "../../api/adminApi.js";
import { errorMessage } from "../../api/client.js";
import { Badge, Button, EmptyState, ErrorBanner, Spinner } from "../../components/ui.jsx";

const ROLES = ["student", "instructor", "admin"];

const selectClass =
  "block w-full max-w-[10rem] rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-800 shadow-sm focus:border-brand-500 focus:outline-none focus:ring-2 focus:ring-brand-500/30 disabled:opacity-50";

export default function Users() {
  const [users, setUsers] = useState(null);
  const [error, setError] = useState("");
  const [busyId, setBusyId] = useState(null);

  const load = useCallback(() => {
    setError("");
    setUsers(null);
    fetchUsers()
      .then(setUsers)
      .catch((err) => setError(errorMessage(err, "Could not load users.")));
  }, []);

  useEffect(load, [load]);

  async function change(user, changes) {
    setBusyId(user.id);
    setError("");
    try {
      const saved = await updateUser(user.id, changes);
      setUsers((list) => list.map((u) => (u.id === saved.id ? saved : u)));
    } catch (err) {
      setError(errorMessage(err, "Could not update the user."));
    } finally {
      setBusyId(null);
    }
  }

  return (
    <section className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-slate-900">Users</h1>
        <p className="mt-1 text-sm text-slate-500">Change roles and activate or deactivate accounts.</p>
      </div>
      {error && <ErrorBanner message={error} onRetry={users ? undefined : load} />}
      {!users && !error && <Spinner label="Loading users..." />}
      {users && users.length === 0 && <EmptyState title="No users yet" message="Registered users will appear here." />}
      {users && users.length > 0 && (
        <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white shadow-sm">
          <table className="min-w-full divide-y divide-slate-200 text-sm">
            <thead className="bg-slate-50 text-left text-xs font-semibold uppercase tracking-wide text-slate-500">
              <tr>
                <th className="px-4 py-3">Name</th>
                <th className="px-4 py-3">Email</th>
                <th className="px-4 py-3">Role</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {users.map((u) => (
                <tr key={u.id} className="hover:bg-slate-50">
                  <td className="px-4 py-3 font-medium text-slate-900">{u.name}</td>
                  <td className="px-4 py-3 text-slate-600">{u.email}</td>
                  <td className="px-4 py-3">
                    <select
                      aria-label={`Role for ${u.name}`}
                      className={selectClass}
                      value={u.role}
                      disabled={busyId === u.id}
                      onChange={(e) => change(u, { role: e.target.value })}
                    >
                      {ROLES.map((r) => (
                        <option key={r} value={r}>
                          {r}
                        </option>
                      ))}
                    </select>
                  </td>
                  <td className="px-4 py-3">
                    <Badge tone={u.is_active ? "success" : "warning"}>{u.is_active ? "Active" : "Deactivated"}</Badge>
                  </td>
                  <td className="px-4 py-3 text-right">
                    <Button
                      variant={u.is_active ? "danger" : "secondary"}
                      disabled={busyId === u.id}
                      onClick={() => change(u, { is_active: !u.is_active })}
                    >
                      {u.is_active ? "Deactivate" : "Activate"}
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
