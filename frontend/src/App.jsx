import { Link, Route, Routes } from "react-router-dom";
import Catalog from "./pages/Catalog.jsx";
import LessonViewer from "./pages/student/LessonViewer";
import AssignmentSubmit from "./pages/student/AssignmentSubmit.jsx";
import CourseEditor from "./pages/instructor/CourseEditor.jsx";
import AdminDashboard from "./pages/admin/Dashboard.jsx";
import AdminUsers from "./pages/admin/Users.jsx";
import AdminCourses from "./pages/admin/Courses.jsx";
import { EmptyState } from "./components/ui.jsx";

function Layout({ children }) {
  return (
    <div className="min-h-screen">
      <header className="border-b border-slate-200 bg-white shadow-sm">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-4 sm:px-6">
          <Link to="/" className="flex items-center gap-2 text-lg font-semibold text-slate-900">
            <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-brand-600 text-white" aria-hidden="true">
              <svg viewBox="0 0 24 24" className="h-5 w-5" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v16H6.5A2.5 2.5 0 0 0 4 21.5v-16Z" />
              </svg>
            </span>
            LMS
          </Link>
          <nav className="flex gap-1 text-sm font-medium text-slate-600">
            <Link to="/" className="rounded-md px-3 py-2 hover:bg-slate-100 hover:text-slate-900">
              Courses
            </Link>
            <Link to="/admin" className="rounded-md px-3 py-2 hover:bg-slate-100 hover:text-slate-900">
              Admin
            </Link>
          </nav>
        </div>
      </header>
      <main className="mx-auto max-w-6xl px-4 py-8 sm:px-6">{children}</main>
    </div>
  );
}

export default function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Catalog />} />
        <Route path="/courses/:courseId/learn" element={<LessonViewer />} />
        <Route path="/assignments/:assignmentId" element={<AssignmentSubmit />} />
        <Route path="/instructor/courses/:courseId" element={<CourseEditor />} />
        <Route path="/admin" element={<AdminDashboard />} />
        <Route path="/admin/users" element={<AdminUsers />} />
        <Route path="/admin/courses" element={<AdminCourses />} />
        <Route
          path="*"
          element={<EmptyState title="Page not found" message="The page you are looking for does not exist." />}
        />
      </Routes>
    </Layout>
  );
}
