import { apiRequest } from "./client";
import type { Category, PaginatedResponse } from "../types/question";

export const categoriesApi = {
  list: async () => {
    const data = await apiRequest<PaginatedResponse<Category>>("/categories/");
    return data.results;
  },

  create: (name: string) =>
    apiRequest<Category>("/categories/", {
      method: "POST",
      body: JSON.stringify({ name }),
    }),
};
