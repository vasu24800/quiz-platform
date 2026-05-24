import type { PlayerChoice, PlayerQuestion, SubmitAnswerPayload } from "../../../types/attempt";
import { mediaUrl } from "../../../api/client";

interface AnswerInputProps {
  question: PlayerQuestion;
  order: number;
  value: SubmitAnswerPayload | undefined;
  onChange: (payload: SubmitAnswerPayload) => void;
  error?: string;
}

export function QuestionAnswerInput({
  question,
  order,
  value,
  onChange,
  error,
}: AnswerInputProps) {
  const fieldId = `answer-${order}`;
  const errorId = `${fieldId}-error`;
  const qtype = question.question_type;
  const imageSrc = mediaUrl(question.image);

  return (
    <fieldset className="stack" aria-describedby={error ? errorId : undefined}>
      <legend className="sr-only">Question {order}</legend>
      <p id={`${fieldId}-prompt`} style={{ fontSize: "1.125rem", fontWeight: 600, margin: 0 }}>
        {question.prompt}
      </p>
      {imageSrc && (
        <img
          src={imageSrc}
          alt="Question illustration"
          className="image-preview"
        />
      )}

      {qtype === "text" && (
        <div className="field">
          <label htmlFor={fieldId}>Your answer</label>
          <input
            id={fieldId}
            type="text"
            autoComplete="off"
            aria-invalid={!!error}
            aria-describedby={error ? errorId : undefined}
            value={value?.text_value ?? ""}
            onChange={(e) =>
              onChange({ order, text_value: e.target.value })
            }
          />
        </div>
      )}

      {qtype === "numerical" && (
        <div className="field">
          <label htmlFor={fieldId}>Enter a number</label>
          <input
            id={fieldId}
            type="number"
            step="any"
            inputMode="decimal"
            aria-invalid={!!error}
            aria-describedby={error ? errorId : undefined}
            value={value?.numeric_value ?? ""}
            onChange={(e) =>
              onChange({ order, numeric_value: e.target.value })
            }
          />
        </div>
      )}

      {qtype === "single_choice" &&
        question.choices.map((choice: PlayerChoice) => {
          const selected = value?.choice_ids?.[0] === choice.id;
          return (
            <label
              key={choice.id}
              className={`choice-option ${selected ? "selected" : ""}`}
            >
              <input
                type="radio"
                name={fieldId}
                value={choice.id}
                checked={selected}
                onChange={() => onChange({ order, choice_ids: [choice.id] })}
              />
              <span>{choice.text}</span>
            </label>
          );
        })}

      {qtype === "multiple_choice" &&
        question.choices.map((choice: PlayerChoice) => {
          const selected = value?.choice_ids?.includes(choice.id) ?? false;
          return (
            <label
              key={choice.id}
              className={`choice-option ${selected ? "selected" : ""}`}
            >
              <input
                type="checkbox"
                name={`${fieldId}-${choice.id}`}
                checked={selected}
                onChange={(e) => {
                  const current = value?.choice_ids ?? [];
                  const next = e.target.checked
                    ? [...current, choice.id]
                    : current.filter((id: number) => id !== choice.id);
                  onChange({ order, choice_ids: next });
                }}
              />
              <span>{choice.text}</span>
            </label>
          );
        })}

      {qtype === "image_upload" && (
        <ImageUploadField
          id={fieldId}
          value={value}
          order={order}
          onChange={onChange}
          error={error}
          errorId={errorId}
        />
      )}

      {error && (
        <p className="field-error" id={errorId} role="alert">
          {error}
        </p>
      )}
    </fieldset>
  );
}

function ImageUploadField({
  id,
  value,
  order,
  onChange,
  error,
  errorId,
}: {
  id: string;
  value: SubmitAnswerPayload | undefined;
  order: number;
  onChange: (payload: SubmitAnswerPayload) => void;
  error?: string;
  errorId: string;
}) {
  const preview = value?.image ? URL.createObjectURL(value.image) : null;

  return (
    <div className="field">
      <label htmlFor={id}>Upload an image (JPEG, PNG, GIF, WebP — max 5 MB)</label>
      <input
        id={id}
        type="file"
        accept="image/jpeg,image/png,image/gif,image/webp"
        aria-invalid={!!error}
        aria-describedby={error ? errorId : undefined}
        onChange={(e) => {
          const file = e.target.files?.[0];
          if (file) onChange({ order, image: file });
        }}
      />
      {preview && (
        <img src={preview} alt="Your uploaded answer preview" className="image-preview" />
      )}
    </div>
  );
}
