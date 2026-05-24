import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { questionsApi } from "../api/questions";
import type { QuestionFormData } from "../types/question";

export function useQuestions(filters?: Record<string, string | number | boolean>) {
  return useQuery({
    queryKey: ["questions", filters],
    queryFn: () => questionsApi.list(filters),
  });
}

export function useQuestion(id: number) {
  return useQuery({
    queryKey: ["questions", id],
    queryFn: () => questionsApi.get(id),
    enabled: id > 0,
  });
}

export function useQuestionMutations() {
  const qc = useQueryClient();

  const invalidate = () => qc.invalidateQueries({ queryKey: ["questions"] });

  const create = useMutation({
    mutationFn: (data: QuestionFormData) => questionsApi.create(data),
    onSuccess: invalidate,
  });

  const update = useMutation({
    mutationFn: ({ id, data }: { id: number; data: Partial<QuestionFormData> }) =>
      questionsApi.update(id, data),
    onSuccess: invalidate,
  });

  const remove = useMutation({
    mutationFn: (id: number) => questionsApi.delete(id),
    onSuccess: invalidate,
  });

  return { create, update, remove };
}
