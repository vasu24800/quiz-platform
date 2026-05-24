import type { QuestionType } from "./question";

export type AttemptStatus = "in_progress" | "submitted";

export interface PlayerChoice {
  id: number;
  text: string;
  order: number;
}

export interface PlayerQuestion {
  id: number;
  question_type: QuestionType;
  prompt: string;
  image: string | null;
  points: number;
  choices: PlayerChoice[];
}

export interface AttemptQuestion {
  id: number;
  order: number;
  question: PlayerQuestion;
}

export interface ReviewItem {
  order: number;
  question_id: number;
  question_type: QuestionType;
  prompt: string;
  is_correct: boolean;
  points_awarded: string;
  max_points: string;
  your_answer: Record<string, unknown>;
  correct_answer: Record<string, unknown>;
  grading_strategy: string;
  feedback: string | null;
}

export interface QuizAttempt {
  id: number;
  status: AttemptStatus;
  score: string | null;
  max_score: string | null;
  percentage: number | null;
  correct_count: number | null;
  question_count: number;
  started_at: string;
  submitted_at: string | null;
  attempt_questions: AttemptQuestion[];
  review: ReviewItem[];
}

export interface SubmitAnswerPayload {
  order: number;
  text_value?: string;
  numeric_value?: string;
  choice_ids?: number[];
  image?: File;
}

export interface QuizSubmitResult {
  id: number;
  status: AttemptStatus;
  score: string;
  max_score: string;
  percentage: number;
  correct_count: number;
  question_count: number;
  submitted_at: string;
  review: ReviewItem[];
}

/** Local answer state keyed by question order (1–5). */
export type QuizAnswersState = Record<number, SubmitAnswerPayload>;
