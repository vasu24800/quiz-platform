import { Link, useLocation, useParams } from "react-router-dom";
import { Alert, Card } from "../../../components/ui/Alert";
import { Button } from "../../../components/ui/Button";
import { useAttempt } from "../../../hooks/useQuizAttempts";
import type { QuizSubmitResult, ReviewItem } from "../../../types/attempt";

export function QuizResultsPage() {
  const { attemptId } = useParams<{ attemptId: string }>();
  const id = Number(attemptId);
  const location = useLocation();
  const stateResult = location.state?.result as QuizSubmitResult | undefined;
  const { data: attempt, isLoading } = useAttempt(id);

  const result = stateResult ?? attempt;
  const review = result?.review ?? [];

  if (isLoading && !stateResult) {
    return <p role="status">Loading results…</p>;
  }

  if (!result || result.status !== "submitted") {
    return (
      <Alert>
        Results not available.{" "}
        <Link to={`/quiz/${id}`}>Return to quiz</Link>
      </Alert>
    );
  }

  const score = result.score ?? "0";
  const maxScore = result.max_score ?? "0";
  const percentage = result.percentage ?? 0;
  const correctCount = result.correct_count ?? review.filter((r) => r.is_correct).length;

  return (
    <>
      <h1 className="page-title">Quiz Results</h1>
      <p className="page-subtitle" role="status" aria-live="polite">
        You scored {score} / {maxScore} ({percentage.toFixed(0)}%) — {correctCount} correct
      </p>

      <Card className="stack" style={{ marginBottom: "1.5rem" }}>
        <div className="row" style={{ justifyContent: "space-around", textAlign: "center" }}>
          <div>
            <p className="text-muted" style={{ margin: 0 }}>Score</p>
            <p style={{ fontSize: "2rem", fontWeight: 800, margin: "0.25rem 0" }}>
              {score}/{maxScore}
            </p>
          </div>
          <div>
            <p className="text-muted" style={{ margin: 0 }}>Accuracy</p>
            <p style={{ fontSize: "2rem", fontWeight: 800, margin: "0.25rem 0" }}>
              {percentage.toFixed(0)}%
            </p>
          </div>
        </div>
        <div className="row" style={{ justifyContent: "center", gap: "0.75rem" }}>
          <Link to="/quiz/start">
            <Button>Take Another Quiz</Button>
          </Link>
          <Link to="/attempts">
            <Button variant="secondary">View All Attempts</Button>
          </Link>
        </div>
      </Card>

      <h2 style={{ fontSize: "1.25rem" }}>Review</h2>
      <div className="stack">
        {review.map((item) => (
          <ReviewCard key={item.order} item={item} />
        ))}
      </div>
    </>
  );
}

function ReviewCard({ item }: { item: ReviewItem }) {
  return (
    <Card
      className={`review-item ${item.is_correct ? "correct" : "incorrect"}`}
      aria-label={`Question ${item.order}: ${item.is_correct ? "correct" : "incorrect"}`}
    >
      <div className="row" style={{ justifyContent: "space-between" }}>
        <strong>Q{item.order}. {item.prompt}</strong>
        <span className={item.is_correct ? "text-success" : "text-error"}>
          {item.is_correct ? "Correct" : "Incorrect"} ({item.points_awarded}/{item.max_points})
        </span>
      </div>
      <p className="text-muted" style={{ margin: "0.5rem 0", fontSize: "0.875rem" }}>
        Type: {item.question_type.replace("_", " ")}
      </p>
      <p style={{ margin: "0.25rem 0" }}>
        <strong>Your answer:</strong> {formatAnswer(item.your_answer)}
      </p>
      <p style={{ margin: "0.25rem 0" }}>
        <strong>Correct answer:</strong> {formatAnswer(item.correct_answer)}
      </p>
      {item.feedback && (
        <p className="text-muted" style={{ margin: "0.5rem 0 0", fontSize: "0.875rem" }}>
          {item.feedback}
        </p>
      )}
    </Card>
  );
}

function formatAnswer(data: Record<string, unknown>): string {
  if (data.text !== undefined) return String(data.text);
  if (data.numeric !== undefined) return String(data.numeric);
  if (Array.isArray(data.choice_ids)) return `Choices: ${data.choice_ids.join(", ")}`;
  if (data.image_url) return "Image uploaded";
  if (data.note) return String(data.note);
  return JSON.stringify(data);
}
