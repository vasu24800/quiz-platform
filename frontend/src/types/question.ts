export type QuestionType =
  | "text"
  | "single_choice"
  | "multiple_choice"
  | "numerical"
  | "image_upload";

export type Difficulty = "easy" | "medium" | "hard";

export interface Category {
  id: number;
  name: string;
  slug: string;
  created_at: string;
}

export interface Choice {
  id?: number;
  text: string;
  is_correct: boolean;
  order: number;
}

export interface ValidationRule {
  expected_answer?: string;
  case_sensitive?: boolean;
  numeric_answer?: string;
  tolerance?: string;
}

export interface Question {
  id: number;
  category: number;
  category_name?: string;
  difficulty: Difficulty;
  question_type: QuestionType;
  prompt: string;
  image: string | null;
  is_active: boolean;
  points: number;
  choices?: Choice[];
  validation_rule?: ValidationRule | null;
  created_at?: string;
  updated_at?: string;
}

export interface QuestionFormData {
  category: number;
  difficulty: Difficulty;
  question_type: QuestionType;
  prompt: string;
  is_active: boolean;
  points: number;
  choices: Choice[];
  validation_rule: ValidationRule;
}

export interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}
