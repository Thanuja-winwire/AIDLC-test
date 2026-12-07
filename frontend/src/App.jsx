import { Route, Routes } from "react-router-dom";
import CourseEditor from "./pages/instructor/CourseEditor.jsx";

export default function App() {
  return (
    <Routes>
      <Route path="/instructor/courses/:courseId" element={<CourseEditor />} />
      <Route
        path="*"
        element={
          <div className="mx-auto max-w-xl p-10 text-center text-slate-500">
            Open a course from your instructor dashboard to manage its lessons.
          </div>
        }
      />
    </Routes>
  );
}
