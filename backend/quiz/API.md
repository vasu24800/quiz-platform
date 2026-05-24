# Quiz Platform API

Base URL: `/api/v1/`

Session header (optional): `X-Quiz-Session: <player-uuid>`

---

## Categories

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/categories/` | List categories |
| POST | `/categories/` | Create category |
| GET | `/categories/{id}/` | Retrieve category |
| PATCH | `/categories/{id}/` | Update category |
| DELETE | `/categories/{id}/` | Delete category |

### Category request

```json
{
  "name": "General Knowledge"
}
```

### Category response

```json
{
  "id": 1,
  "name": "General Knowledge",
  "slug": "general-knowledge",
  "created_at": "2026-05-23T12:00:00Z"
}
```

---

## Questions

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/questions/` | List questions |
| POST | `/questions/` | Create question |
| GET | `/questions/{id}/` | Retrieve question |
| PATCH | `/questions/{id}/` | Update question |
| DELETE | `/questions/{id}/` | Delete question |

### Query parameters

| Parameter | Example | Description |
|-----------|---------|-------------|
| `category` | `1` | Filter by category id |
| `difficulty` | `easy` | `easy`, `medium`, or `hard` |
| `question_type` | `single_choice` | Filter by question type |
| `is_active` | `true` | Include/exclude inactive questions |
| `search` | `capital` | Search prompt and category name |
| `ordering` | `-created_at` | Sort by `created_at`, `updated_at`, `points`, or `difficulty` |

### Create single-choice question

```json
{
  "category": 1,
  "difficulty": "easy",
  "question_type": "single_choice",
  "prompt": "Capital of France?",
  "points": 1,
  "is_active": true,
  "choices": [
    { "text": "Paris", "is_correct": true, "order": 1 },
    { "text": "London", "is_correct": false, "order": 2 },
    { "text": "Berlin", "is_correct": false, "order": 3 }
  ]
}
```

### Create text question

```json
{
  "category": 1,
  "difficulty": "medium",
  "question_type": "text",
  "prompt": "Name the capital of France.",
  "points": 1,
  "validation_rule": {
    "expected_answer": "Paris",
    "case_sensitive": false
  }
}
```

### Create numerical question

```json
{
  "category": 1,
  "difficulty": "medium",
  "question_type": "numerical",
  "prompt": "What is pi rounded to two decimals?",
  "points": 1,
  "validation_rule": {
    "numeric_answer": "3.140000",
    "tolerance": "0.010000"
  }
}
```

### Question validation notes

- `single_choice` requires exactly one correct choice.
- `multiple_choice` requires at least two choices and at least one correct choice.
- `text` requires `validation_rule.expected_answer`.
- `numerical` requires `validation_rule.numeric_answer`; `tolerance` is optional.
- `image_upload` is graded by presence of a valid uploaded image.
- Question images and answer images are validated for file size and MIME type.

---

## 1. Start quiz

`POST /quiz-attempts/start/`

### Request

```json
{
  "category": 1,
  "difficulty": "easy"
}
```

Both fields optional. Returns **5 unique** active questions (DB-enforced per attempt).

### Response `201`

```json
{
  "id": 42,
  "status": "in_progress",
  "score": null,
  "max_score": null,
  "percentage": null,
  "correct_count": null,
  "question_count": 5,
  "started_at": "2026-05-23T12:00:00Z",
  "submitted_at": null,
  "attempt_questions": [
    {
      "id": 201,
      "order": 1,
      "question": {
        "id": 10,
        "question_type": "single_choice",
        "prompt": "Capital of France?",
        "image": null,
        "points": 1,
        "choices": [
          { "id": 1, "text": "Paris", "order": 1 },
          { "id": 2, "text": "London", "order": 2 }
        ]
      }
    }
  ],
  "review": []
}
```

> Correct answers are **never** included while `in_progress`.

---

## 2. Submit answers (auto-grade)

`POST /quiz-attempts/{id}/submit/`

### Request (JSON)

```json
{
  "answers": [
    { "order": 1, "choice_ids": [1] },
    { "order": 2, "text_value": "Paris" },
    { "order": 3, "numeric_value": "3.14" },
    { "order": 4, "choice_ids": [7, 9] },
    { "order": 5, "image": "<use multipart instead>" }
  ]
}
```

### Request (multipart — image answer)

- Field `answers`: JSON string (same structure; omit inline file for image orders)
- Field `image_5`: file for `order: 5`

### Response `200`

```json
{
  "id": 42,
  "status": "submitted",
  "score": "4.00",
  "max_score": "5.00",
  "percentage": 80.0,
  "correct_count": 4,
  "question_count": 5,
  "submitted_at": "2026-05-23T12:05:00Z",
  "review": [
    {
      "order": 1,
      "question_id": 10,
      "question_type": "single_choice",
      "prompt": "Capital of France?",
      "is_correct": true,
      "points_awarded": "1.00",
      "max_points": "1.00",
      "your_answer": { "choice_ids": [1] },
      "correct_answer": { "choice_ids": [1] },
      "grading_strategy": "single_choice_exact",
      "feedback": null
    },
    {
      "order": 2,
      "question_id": 11,
      "question_type": "text",
      "prompt": "Name the capital",
      "is_correct": true,
      "points_awarded": "1.00",
      "max_points": "1.00",
      "your_answer": { "text": "Paris" },
      "correct_answer": { "text": "Paris" },
      "grading_strategy": "text_exact_match",
      "feedback": null
    },
    {
      "order": 5,
      "question_id": 14,
      "question_type": "image_upload",
      "prompt": "Upload your diagram",
      "is_correct": true,
      "points_awarded": "1.00",
      "max_points": "1.00",
      "your_answer": { "image_url": "/media/answers/photo.png" },
      "correct_answer": { "note": "Any valid uploaded image receives credit." },
      "grading_strategy": "image_upload_present",
      "feedback": "Credit awarded for valid image submission (manual review not required)."
    }
  ]
}
```

### Error responses

| Status | When |
|--------|------|
| `400` | Wrong answer count, bad order, invalid payload, pool too small on start |
| `409` | Attempt already submitted (duplicate submit) |

---

## 3. Results / history

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/quiz-attempts/` | List attempts for session |
| GET | `/quiz-attempts/{id}/` | Detail (includes `review` when submitted) |
| GET | `/quiz-attempts/{id}/results/` | Same as detail when submitted |

---

## Grading strategies

| Type | Strategy key | Rule |
|------|----------------|------|
| Text | `text_exact_match` | Trim; optional case fold; exact match to `expected_answer` |
| Single choice | `single_choice_exact` | Selected ids == correct ids (exactly one) |
| Multiple choice | `multiple_choice_exact` | Selected set == correct set (all-or-nothing) |
| Numerical | `numerical_tolerance` | `abs(answer - expected) <= tolerance` |
| Image upload | `image_upload_present` | Valid file present, ≤5MB, allowed MIME |
