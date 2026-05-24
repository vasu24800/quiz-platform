import { apiRequest } from "./client";
import type {
  PaginatedResponse,
  Question,
  QuestionFormData,
} from "../types/question";

export const questionsApi = {
  list: (params?: Record<string, string | number | boolean>) => {
    const search = params
      ? "?" + new URLSearchParams(
          Object.entries(params).map(([k, v]) => [k, String(v)]),
        ).toString()
      : "";
    return apiRequest<PaginatedResponse<Question>>(`/questions/${search}`);
  },

  get: (id: number) => apiRequest<Question>(`/questions/${id}/`),

  create: (data: QuestionFormData) =>
    apiRequest<Question>("/questions/", {
      method: "POST",
      body: JSON.stringify(data),
    }),

  update: (id: number, data: Partial<QuestionFormData>) =>
    apiRequest<Question>(`/questions/${id}/`, {
      method: "PATCH",
      body: JSON.stringify(data),
    }),

  delete: (id: number) =>
    apiRequest<void>(`/questions/${id}/`, { method: "DELETE" }),
};
