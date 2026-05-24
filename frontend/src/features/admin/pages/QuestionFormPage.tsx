import { useEffect } from "react";
import { useForm, useFieldArray } from "react-hook-form";
import { useNavigate, useParams } from "react-router-dom";
import { Alert, Card } from "../../../components/ui/Alert";
import { Button } from "../../../components/ui/Button";
import { useCategories } from "../../../hooks/useCategories";
import { useQuestion, useQuestionMutations } from "../../../hooks/useQuestions";
import type { QuestionFormData, QuestionType } from "../../../types/question";

const QUESTION_TYPES: { value: QuestionType; label: string }[] = [
  { value: "text", label: "Text" },
  { value: "single_choice", label: "Single choice" },
  { value: "multiple_choice", label: "Multiple choice" },
  { value: "numerical", label: "Numerical" },
  { value: "image_upload", label: "Image upload" },
];

const defaultValues: QuestionFormData = {
  category: 0,
  difficulty: "easy",
  question_type: "text",
  prompt: "",
  is_active: true,
  points: 1,
  choices: [
    { text: "", is_correct: false, order: 1 },
    { text: "", is_correct: false, order: 2 },
  ],
  validation_rule: {
    expected_answer: "",
    case_sensitive: false,
    numeric_answer: "",
    tolerance: "0",
  },
};

export function QuestionFormPage() {
  const { id } = useParams<{ id: string }>();
  const isEdit = Boolean(id);
  const questionId = Number(id);
  const navigate = useNavigate();
  const { data: categories } = useCategories();
  const { data: existing, isLoading } = useQuestion(isEdit ? questionId : 0);
  const { create, update } = useQuestionMutations();

  const {
    register,
    handleSubmit,
    watch,
    reset,
    control,
    formState: { errors },
  } = useForm<QuestionFormData>({ defaultValues });

  const { fields, append, remove } = useFieldArray({ control, name: "choices" });
  const questionType = watch("question_type");
  const isChoice =
    questionType === "single_choice" || questionType === "multiple_choice";

  useEffect(() => {
    if (existing) {
      reset({
        category: existing.category,
        difficulty: existing.difficulty,
        question_type: existing.question_type,
        prompt: existing.prompt,
        is_active: existing.is_active,
        points: existing.points,
        choices: existing.choices?.length
          ? existing.choices
          : defaultValues.choices,
        validation_rule:
          existing.validation_rule ?? defaultValues.validation_rule,
      });
    }
  }, [existing, reset]);

  const onSubmit = handleSubmit(async (data) => {
    const payload: QuestionFormData = {
      ...data,
      category: Number(data.category),
      points: Number(data.points),
      choices: isChoice ? data.choices : [],
      validation_rule:
        data.question_type === "text" || data.question_type === "numerical"
          ? data.validation_rule
          : {},
    };

    if (isEdit) {
      await update.mutateAsync({ id: questionId, data: payload });
    } else {
      await create.mutateAsync(payload);
    }
    navigate("/admin/questions");
  });

  if (isEdit && isLoading) return <p role="status">Loading question…</p>;

  return (
    <>
      <h1 className="page-title">{isEdit ? "Edit Question" : "New Question"}</h1>
      <Card>
        <form onSubmit={onSubmit} className="stack" noValidate>
          <div className="field">
            <label htmlFor="prompt">Prompt *</label>
            <textarea
              id="prompt"
              aria-invalid={!!errors.prompt}
              {...register("prompt", { required: "Prompt is required" })}
            />
            {errors.prompt && (
              <p className="field-error" role="alert">
                {errors.prompt.message}
              </p>
            )}
          </div>

          <div className="grid-2">
            <div className="field">
              <label htmlFor="category">Category *</label>
              <select
                id="category"
                {...register("category", { required: true, valueAsNumber: true })}
              >
                <option value={0} disabled>
                  Select category
                </option>
                {categories?.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name}
                  </option>
                ))}
              </select>
            </div>
            <div className="field">
              <label htmlFor="question_type">Question type *</label>
              <select id="question_type" {...register("question_type")}>
                {QUESTION_TYPES.map((t) => (
                  <option key={t.value} value={t.value}>
                    {t.label}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="grid-2">
            <div className="field">
              <label htmlFor="difficulty">Difficulty *</label>
              <select id="difficulty" {...register("difficulty")}>
                <option value="easy">Easy</option>
                <option value="medium">Medium</option>
                <option value="hard">Hard</option>
              </select>
            </div>
            <div className="field">
              <label htmlFor="points">Points *</label>
              <input
                id="points"
                type="number"
                min={1}
                {...register("points", {
                  required: true,
                  valueAsNumber: true,
                  min: 1,
                })}
              />
            </div>
          </div>

          <label className="row">
            <input type="checkbox" {...register("is_active")} />
            Active (included in random quizzes)
          </label>

          {questionType === "text" && (
            <fieldset className="stack">
              <legend>Text validation</legend>
              <div className="field">
                <label htmlFor="expected_answer">Expected answer *</label>
                <input
                  id="expected_answer"
                  {...register("validation_rule.expected_answer", {
                    required: true,
                  })}
                />
              </div>
              <label className="row">
                <input
                  type="checkbox"
                  {...register("validation_rule.case_sensitive")}
                />
                Case sensitive
              </label>
            </fieldset>
          )}

          {questionType === "numerical" && (
            <fieldset className="stack">
              <legend>Numerical validation</legend>
              <div className="grid-2">
                <div className="field">
                  <label htmlFor="numeric_answer">Correct value *</label>
                  <input
                    id="numeric_answer"
                    {...register("validation_rule.numeric_answer", {
                      required: true,
                    })}
                  />
                </div>
                <div className="field">
                  <label htmlFor="tolerance">Tolerance</label>
                  <input
                    id="tolerance"
                    {...register("validation_rule.tolerance")}
                  />
                </div>
              </div>
            </fieldset>
          )}

          {isChoice && (
            <fieldset className="stack">
              <legend>Choices</legend>
              {fields.map((field, index) => (
                <div
                  key={field.id}
                  className="row"
                  style={{ alignItems: "flex-end" }}
                >
                  <div className="field" style={{ flex: 1 }}>
                    <label htmlFor={`choice-${index}`}>Option {index + 1}</label>
                    <input
                      id={`choice-${index}`}
                      {...register(`choices.${index}.text` as const, {
                        required: true,
                      })}
                    />
                  </div>
                  <label className="row">
                    <input
                      type="checkbox"
                      {...register(`choices.${index}.is_correct` as const)}
                    />
                    Correct
                  </label>
                  <input
                    type="hidden"
                    {...register(`choices.${index}.order` as const, {
                      valueAsNumber: true,
                    })}
                    value={index + 1}
                  />
                  {fields.length > 2 && (
                    <Button
                      type="button"
                      variant="danger"
                      onClick={() => remove(index)}
                    >
                      Remove
                    </Button>
                  )}
                </div>
              ))}
              <Button
                type="button"
                variant="secondary"
                onClick={() =>
                  append({ text: "", is_correct: false, order: fields.length + 1 })
                }
              >
                Add choice
              </Button>
            </fieldset>
          )}

          {(create.error || update.error) && (
            <Alert>Could not save question. Check fields and try again.</Alert>
          )}

          <div className="row">
            <Button type="submit" disabled={create.isPending || update.isPending}>
              {isEdit ? "Save changes" : "Create question"}
            </Button>
            <Button type="button" variant="secondary" onClick={() => navigate(-1)}>
              Cancel
            </Button>
          </div>
        </form>
      </Card>
    </>
  );
}
