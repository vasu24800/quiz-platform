import { useCallback, useEffect, useMemo, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { Alert, Card } from "../../../components/ui/Alert";
import { Button } from "../../../components/ui/Button";
import { useAttempt, useSubmitQuiz } from "../../../hooks/useQuizAttempts";
import { useQuizSession } from "../../../context/QuizSessionContext";
import { QuestionAnswerInput } from "../components/QuestionAnswerInput";
import type { SubmitAnswerPayload } from "../../../types/attempt";
import { ApiError } from "../../../api/client";

function validateAnswer(
  qtype: string,
  answer: SubmitAnswerPayload | undefined,
): string | undefined {
  if (!answer) return "Please provide an answer.";

  switch (qtype) {
    case "text":
      if (!answer.text_value?.trim()) return "Text answer is required.";
      break;
    case "numerical":
      if (!answer.numeric_value?.trim()) return "Numeric answer is required.";
      break;
    case "single_choice":
      if (!answer.choice_ids?.length) return "Select one option.";
      break;
    case "multiple_choice":
      if (!answer.choice_ids?.length) return "Select at least one option.";
      break;
    case "image_upload":
      if (!answer.image) return "Please upload an image.";
      break;
  }
  return undefined;
}

export function QuizPlayPage() {
  const { attemptId } = useParams<{ attemptId: string }>();
  const id = Number(attemptId);
  const navigate = useNavigate();
  const { answers, setAnswer, setAttemptId } = useQuizSession();
  const { data: attempt, isLoading, error } = useAttempt(id);
  const submitQuiz = useSubmitQuiz();
  const [step, setStep] = useState(0);
  const [fieldError, setFieldError] = useState<string>();
  const [submitError, setSubmitError] = useState<string>();

  useEffect(() => {
    if (id) setAttemptId(id);
  }, [id, setAttemptId]);

  useEffect(() => {
    if (attempt?.status === "submitted") {
      navigate(`/quiz/${id}/results`, { replace: true });
    }
  }, [attempt, id, navigate]);

  const questions = useMemo(
    () => attempt?.attempt_questions.slice().sort((a, b) => a.order - b.order) ?? [],
    [attempt],
  );

  const current = questions[step];
  const total = questions.length;
  const progress = total ? ((step + 1) / total) * 100 : 0;

  const goNext = useCallback(() => {
    if (!current) return;
    const err = validateAnswer(current.question.question_type, answers[current.order]);
    if (err) {
      setFieldError(err);
      return;
    }
    setFieldError(undefined);
    setStep((s) => Math.min(s + 1, total - 1));
  }, [answers, current, total]);

  const goPrev = () => {
    setFieldError(undefined);
    setStep((s) => Math.max(s - 1, 0));
  };

  const handleSubmit = async () => {
    if (!attempt) return;
    setSubmitError(undefined);

    const missing = questions.find((q) =>
      validateAnswer(q.question.question_type, answers[q.order]),
    );
    if (missing) {
      setSubmitError(`Please answer question ${missing.order} before submitting.`);
      setStep(questions.indexOf(missing));
      return;
    }

    const payload = questions.map((q) => answers[q.order]);

    try {
      const result = await submitQuiz.mutateAsync({ attemptId: id, answers: payload });
      navigate(`/quiz/${id}/results`, { state: { result } });
    } catch (e) {
      setSubmitError(
        e instanceof ApiError ? e.message : "Submission failed. Please try again.",
      );
    }
  };

  if (isLoading) return <p role="status">Loading quiz…</p>;
  if (error || !attempt) {
    return <Alert>Could not load this quiz attempt.</Alert>;
  }

  if (!current) return <Alert>No questions in this attempt.</Alert>;

  return (
    <>
      <div className="row" style={{ justifyContent: "space-between", marginBottom: "1rem" }}>
        <h1 className="page-title" style={{ margin: 0 }}>
          Question {current.order} of {total}
        </h1>
        <span className="text-muted" aria-live="polite">
          {current.question.points} pt{current.question.points !== 1 ? "s" : ""}
        </span>
      </div>

      <div
        className="progress-bar"
        role="progressbar"
        aria-valuenow={step + 1}
        aria-valuemin={1}
        aria-valuemax={total}
        aria-label="Quiz progress"
      >
        <div className="progress-bar-fill" style={{ width: `${progress}%` }} />
      </div>

      <Card style={{ marginTop: "1.25rem" }}>
        <QuestionAnswerInput
          question={current.question}
          order={current.order}
          value={answers[current.order]}
          onChange={(payload) => {
            setAnswer(current.order, payload);
            setFieldError(undefined);
          }}
          error={fieldError}
        />

        {submitError && (
          <Alert role="alert" variant="error">
            {submitError}
          </Alert>
        )}

        <div className="row" style={{ marginTop: "1.5rem", justifyContent: "space-between" }}>
          <Button variant="secondary" onClick={goPrev} disabled={step === 0}>
            Previous
          </Button>

          {step < total - 1 ? (
            <Button onClick={goNext}>Next</Button>
          ) : (
            <Button onClick={handleSubmit} disabled={submitQuiz.isPending}>
              {submitQuiz.isPending ? "Submitting…" : "Submit Quiz"}
            </Button>
          )}
        </div>
      </Card>
    </>
  );
}
