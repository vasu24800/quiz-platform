import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { AppShell } from "./components/layout/AppShell";
import { QuizSessionProvider } from "./context/QuizSessionContext";
import { QuestionListPage } from "./features/admin/pages/QuestionListPage";
import { QuestionFormPage } from "./features/admin/pages/QuestionFormPage";
import { AttemptsHistoryPage } from "./features/quiz/pages/AttemptsHistoryPage";
import { QuizPlayPage } from "./features/quiz/pages/QuizPlayPage";
import { QuizResultsPage } from "./features/quiz/pages/QuizResultsPage";
import { QuizStartPage } from "./features/quiz/pages/QuizStartPage";
import { HomePage } from "./pages/HomePage";

export function AppRoutes() {
  return (
    <Routes>
      <Route element={<AppShell />}>
        <Route index element={<HomePage />} />
        <Route path="quiz/start" element={<QuizStartPage />} />
        <Route path="quiz/:attemptId" element={<QuizPlayPage />} />
        <Route path="quiz/:attemptId/results" element={<QuizResultsPage />} />
        <Route path="attempts" element={<AttemptsHistoryPage />} />
        <Route path="admin/questions" element={<QuestionListPage />} />
        <Route path="admin/questions/new" element={<QuestionFormPage />} />
        <Route path="admin/questions/:id/edit" element={<QuestionFormPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  );
}

export function App() {
  return (
    <BrowserRouter>
      <QuizSessionProvider>
        <AppRoutes />
      </QuizSessionProvider>
    </BrowserRouter>
  );
}
