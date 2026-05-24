import { apiRequest } from "./client";
import type { PaginatedResponse } from "../types/question";
import type {
  QuizAttempt,
  QuizSubmitResult,
  SubmitAnswerPayload,
} from "../types/attempt";

interface StartQuizParams {
  category?: number;
  difficulty?: string;
}

export const quizAttemptsApi = {
  list: async () => {
    const data = await apiRequest<PaginatedResponse<QuizAttempt>>(
      "/quiz-attempts/",
      { session: true },
    );
    return data.results;
  },

  get: (id: number) =>
    apiRequest<QuizAttempt>(`/quiz-attempts/${id}/`, { session: true }),

  start: (params: StartQuizParams = {}) =>
    apiRequest<QuizAttempt>("/quiz-attempts/start/", {
      method: "POST",
      session: true,
      body: JSON.stringify(params),
    }),

  submit: (attemptId: number, answers: SubmitAnswerPayload[]) => {
    const hasImage = answers.some((a) => a.image instanceof File);

    if (hasImage) {
      const formData = new FormData();
      const jsonAnswers = answers.map(({ image, ...rest }) => rest);
      formData.append("answers", JSON.stringify(jsonAnswers));
      for (const answer of answers) {
        if (answer.image instanceof File) {
          formData.append(`image_${answer.order}`, answer.image);
        }
      }
      return apiRequest<QuizSubmitResult>(
        `/quiz-attempts/${attemptId}/submit/`,
        {
          method: "POST",
          session: true,
          body: formData,
        },
      );
    }

    return apiRequest<QuizSubmitResult>(
      `/quiz-attempts/${attemptId}/submit/`,
      {
        method: "POST",
        session: true,
        body: JSON.stringify({ answers }),
      },
    );
  },

  results: (id: number) =>
    apiRequest<QuizAttempt>(`/quiz-attempts/${id}/results/`, {
      session: true,
    }),
};
