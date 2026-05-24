import { useNavigate } from "react-router-dom";
import { useForm } from "react-hook-form";
import { Alert, Card } from "../../../components/ui/Alert";
import { Button } from "../../../components/ui/Button";
import { useCategories } from "../../../hooks/useCategories";
import { useStartQuiz } from "../../../hooks/useQuizAttempts";
import { useQuizSession } from "../../../context/QuizSessionContext";
import type { Difficulty } from "../../../types/question";
import { ApiError } from "../../../api/client";

interface StartForm {
  category: string;
  difficulty: string;
}

export function QuizStartPage() {
  const navigate = useNavigate();
  const { setAttemptId, clearSession } = useQuizSession();
  const { data: categories, isLoading: loadingCategories } = useCategories();
  const startQuiz = useStartQuiz();
  const { register, handleSubmit } = useForm<StartForm>({
    defaultValues: { category: "", difficulty: "" },
  });

  const onSubmit = handleSubmit(async (values) => {
    clearSession();
    try {
      const payload: { category?: number; difficulty?: Difficulty } = {};
      if (values.category) payload.category = Number(values.category);
      if (values.difficulty) payload.difficulty = values.difficulty as Difficulty;

      const attempt = await startQuiz.mutateAsync(payload);
      setAttemptId(attempt.id);
      navigate(`/quiz/${attempt.id}`);
    } catch {
      /* shown via startQuiz.error */
    }
  });

  const errorMessage =
    startQuiz.error instanceof ApiError
      ? startQuiz.error.message
      : startQuiz.error
        ? "Could not start quiz. Try again."
        : null;

  return (
    <>
      <h1 className="page-title">Start a Quiz</h1>
      <p className="page-subtitle">
        You will get 5 random questions. Filters are optional.
      </p>

      <Card>
        <form onSubmit={onSubmit} className="stack" noValidate>
          <div className="grid-2">
            <div className="field">
              <label htmlFor="category">Category (optional)</label>
              <select id="category" {...register("category")} disabled={loadingCategories}>
                <option value="">All categories</option>
                {categories?.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name}
                  </option>
                ))}
              </select>
            </div>
            <div className="field">
              <label htmlFor="difficulty">Difficulty (optional)</label>
              <select id="difficulty" {...register("difficulty")}>
                <option value="">Any difficulty</option>
                <option value="easy">Easy</option>
                <option value="medium">Medium</option>
                <option value="hard">Hard</option>
              </select>
            </div>
          </div>

          {errorMessage && <Alert>{errorMessage}</Alert>}

          <Button type="submit" block disabled={startQuiz.isPending}>
            {startQuiz.isPending ? "Starting…" : "Start Quiz"}
          </Button>
        </form>
      </Card>
    </>
  );
}
