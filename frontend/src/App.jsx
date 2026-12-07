import { Route, Routes } from "react-router-dom";
import Layout from "./components/Layout";
import ProtectedRoute from "./components/ProtectedRoute";
import LessonViewer from "./pages/student/LessonViewer";

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route
          path="/courses/:courseId/learn"
          element={
            <ProtectedRoute roles={["student"]}>
              <LessonViewer />
            </ProtectedRoute>
          }
        />
      </Route>
    </Routes>
  );
}
