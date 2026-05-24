import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { quizAttemptsApi } from "../api/quizAttempts";
import type { SubmitAnswerPayload } from "../types/attempt";

export function useAttempts() {
  return useQuery({
    queryKey: ["quiz-attempts"],
    queryFn: quizAttemptsApi.list,
  });
}

export function useAttempt(id: number) {
  return useQuery({
    queryKey: ["quiz-attempts", id],
    queryFn: () => quizAttemptsApi.get(id),
    enabled: id > 0,
  });
}

export function useStartQuiz() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: quizAttemptsApi.start,
    onSuccess: () => qc.invalidateQueries({ queryKey: ["quiz-attempts"] }),
  });
}

export function useSubmitQuiz() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({
      attemptId,
      answers,
    }: {
      attemptId: number;
      answers: SubmitAnswerPayload[];
    }) => quizAttemptsApi.submit(attemptId, answers),
    onSuccess: (_data, vars) => {
      qc.invalidateQueries({ queryKey: ["quiz-attempts"] });
      qc.invalidateQueries({ queryKey: ["quiz-attempts", vars.attemptId] });
    },
  });
}
