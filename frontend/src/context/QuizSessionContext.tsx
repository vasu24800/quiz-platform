import {
  createContext,
  useCallback,
  useContext,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import type { QuizAnswersState, SubmitAnswerPayload } from "../types/attempt";

interface QuizSessionContextValue {
  attemptId: number | null;
  answers: QuizAnswersState;
  setAttemptId: (id: number | null) => void;
  setAnswer: (order: number, payload: SubmitAnswerPayload) => void;
  clearSession: () => void;
}

const QuizSessionContext = createContext<QuizSessionContextValue | null>(null);

export function QuizSessionProvider({ children }: { children: ReactNode }) {
  const [attemptId, setAttemptId] = useState<number | null>(null);
  const [answers, setAnswers] = useState<QuizAnswersState>({});

  const setAnswer = useCallback((order: number, payload: SubmitAnswerPayload) => {
    setAnswers((prev) => ({ ...prev, [order]: { ...payload, order } }));
  }, []);

  const clearSession = useCallback(() => {
    setAttemptId(null);
    setAnswers({});
  }, []);

  const value = useMemo(
    () => ({ attemptId, answers, setAttemptId, setAnswer, clearSession }),
    [attemptId, answers, setAnswer, clearSession],
  );

  return (
    <QuizSessionContext.Provider value={value}>{children}</QuizSessionContext.Provider>
  );
}

export function useQuizSession() {
  const ctx = useContext(QuizSessionContext);
  if (!ctx) throw new Error("useQuizSession must be used within QuizSessionProvider");
  return ctx;
}
