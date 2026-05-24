# Quiz Platform

A full-stack quiz platform built for a take-home assignment. The application includes a Django REST Framework API for managing a question bank and quiz attempts, plus a React/TypeScript SPA for creating questions, taking quizzes, submitting answers, and reviewing results.

## Highlights

- Question bank CRUD for text, single-choice, multiple-choice, numerical, and image-upload questions
- Category, difficulty, search, ordering, and pagination support
- Session-scoped quiz attempts with 5 unique random questions per attempt
- Auto-grading engine with type-specific strategies and detailed review output
- Image upload validation for question media and image-answer submissions
- React quiz flow with attempt history, results review, and admin question forms
- Environment-driven configuration for local development and production deployment
- Backend tests covering models, API behavior, grading, quiz flow, and seed data

## Tech Stack

| Layer | Technology |
| --- | --- |
| Backend | Python, Django, Django REST Framework |
| Database | SQLite for local development; PostgreSQL supported via env vars |
| Frontend | React 18, TypeScript, Vite |
| Client state | TanStack Query, React Hook Form, localStorage session id |
| Media | Django `ImageField` with Pillow validation |
| Testing | Django test runner |

## Project Structure

```text
quiz-platform/
├── backend/
│   ├── config/              # Django settings, URL routing, health check, exception handling
│   ├── questions/           # Question/category models, serializers, API, seed command
│   ├── quiz/                # Attempts, grading engine, quiz services, API docs, tests
│   ├── manage.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/api/             # API client wrappers
│   ├── src/features/        # Quiz and admin pages
│   ├── src/components/      # Shared UI/layout components
│   ├── package.json
│   └── .env.example
└── docker-compose.yml       # Optional local Docker setup
```

## Setup Instructions

### Prerequisites

- Python 3.10+
- Node.js 18+
- npm
- Optional: PostgreSQL 14+ for production-like local testing
- Optional: Docker and Docker Compose

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py seed_questions
python manage.py runserver
```

Backend URLs:

- API base: `http://127.0.0.1:8000/api/v1/`
- Health check: `http://127.0.0.1:8000/health/`
- Django admin: `http://127.0.0.1:8000/admin/`

To create an admin user:

```bash
python manage.py createsuperuser
```

### Frontend

Open a second terminal:

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Frontend URL:

- App: `http://localhost:5173`

The Vite dev server proxies `/api` and `/media` requests to `http://127.0.0.1:8000`, so the default frontend env file can stay commented for local development.

## Tests

```bash
cd backend
source .venv/bin/activate
python manage.py test questions.tests quiz.tests
```

Frontend production build:

```bash
cd frontend
npm run build
```

## Environment Variables

Backend example: [backend/.env.example](backend/.env.example)

```env
DJANGO_SECRET_KEY=change-me-in-production
DJANGO_DEBUG=true
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
CORS_ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173

API_PAGE_SIZE=20
QUIZ_QUESTIONS_PER_ATTEMPT=5
MAX_UPLOAD_IMAGE_BYTES=5242880

THROTTLE_ANON=120/hour
THROTTLE_QUIZ=60/hour
THROTTLE_BURST=20/minute
```

PostgreSQL can be configured either with individual database variables or `DATABASE_URL`:

```env
DB_ENGINE=postgres
DB_NAME=quiz_platform
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
```

Frontend example: [frontend/.env.example](frontend/.env.example)

```env
VITE_API_URL=http://127.0.0.1:8000/api/v1
```

## API Documentation

Base URL: `http://127.0.0.1:8000/api/v1/`

Session-scoped quiz endpoints accept an optional `X-Quiz-Session: <uuid>` header. The frontend stores this id in localStorage so anonymous users can revisit attempt history without an account.

### Core Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/categories/` | List categories |
| POST | `/categories/` | Create a category |
| GET | `/categories/{id}/` | Retrieve a category |
| PATCH | `/categories/{id}/` | Update a category |
| DELETE | `/categories/{id}/` | Delete a category |
| GET | `/questions/` | List questions with filters/search |
| POST | `/questions/` | Create a question |
| GET | `/questions/{id}/` | Retrieve question details |
| PATCH | `/questions/{id}/` | Update a question |
| DELETE | `/questions/{id}/` | Delete a question |
| POST | `/quiz-attempts/start/` | Start a 5-question attempt |
| GET | `/quiz-attempts/` | List attempts for the current session |
| GET | `/quiz-attempts/{id}/` | Retrieve attempt detail |
| POST | `/quiz-attempts/{id}/submit/` | Submit answers and receive score/review |
| GET | `/quiz-attempts/{id}/results/` | Retrieve submitted results |

### Filters

`GET /questions/` supports:

- `category=<id>`
- `difficulty=easy|medium|hard`
- `question_type=text|single_choice|multiple_choice|numerical|image_upload`
- `is_active=true|false`
- `search=<prompt-or-category>`
- `ordering=created_at|updated_at|points|difficulty`

`GET /quiz-attempts/` supports:

- `status=in_progress|submitted`
- `ordering=started_at|submitted_at`

Full quiz request/response examples are available in [backend/quiz/API.md](backend/quiz/API.md).

## Architecture Explanation

The backend is split into two domain apps:

- `questions` owns the reusable question bank: categories, question metadata, choices, validation rules, serializers, and management commands.
- `quiz` owns the runtime quiz workflow: attempt creation, fixed attempt-question ordering, answer submission, grading, review generation, and attempt history.

The API layer is intentionally thin. DRF viewsets handle HTTP concerns, parsing, filters, and response status codes. Quiz behavior lives in service modules under `backend/quiz/services/`, while grading logic lives under `backend/quiz/grading/`. This makes the quiz engine testable without coupling it tightly to request/response code.

Data integrity is enforced at the model level where it matters:

- Each attempt stores its selected questions so refreshes do not reshuffle the quiz.
- Unique constraints prevent duplicate questions and duplicate order positions inside an attempt.
- `UserAnswer` is one-to-one with an attempt question, which keeps grading idempotent and easy to reason about.
- Question structure validation ensures choice questions have valid choices and answer-rule questions have valid rules.

The frontend mirrors the backend domains: API wrappers in `src/api`, quiz pages under `src/features/quiz`, admin pages under `src/features/admin`, and shared layout/UI components under `src/components`.

## Technical Decisions

- **Django REST Framework:** Fast to build, strong serializer validation, browsable patterns, and reliable CRUD primitives for a take-home scope.
- **Service-layer quiz workflow:** Keeps random selection, answer normalization, grading, and review assembly outside views so core behavior can be tested directly.
- **Strategy-based grading:** Each question type has a focused grading strategy, making it straightforward to add partial credit or new question types later.
- **Anonymous session id:** Avoids authentication overhead while still allowing attempt history and user-specific results.
- **SQLite default with PostgreSQL support:** Keeps setup simple for reviewers while preserving a realistic production path.
- **Vite + React + TypeScript:** Gives a fast SPA development loop, typed API integration, and maintainable form-heavy UI.
- **Exact all-or-nothing grading for choice questions:** Predictable and transparent for users, with future room for partial credit.

## Tradeoffs Made

- **No user authentication:** The assignment focuses on quiz mechanics, so session-scoped anonymous attempts were chosen over full accounts and permissions.
- **Image answers are auto-credited when valid:** This demonstrates upload handling and validation without introducing a manual review queue.
- **SQLite as the default local database:** Simplifies reviewer setup, while PostgreSQL remains supported through environment variables.
- **Synchronous grading:** Appropriate for small quizzes and immediate feedback; background jobs would be unnecessary at this scale.
- **Basic admin UI in the SPA:** The frontend includes question management, but role-based access control is out of scope.
- **No generated OpenAPI schema:** API examples are documented manually to keep the submission readable and focused.

## Deployment Steps

### Backend Deployment

1. Provision a Python runtime and PostgreSQL database.
2. Set production environment variables:

   ```env
   DJANGO_DEBUG=false
   DJANGO_SECRET_KEY=<strong-secret>
   DJANGO_ALLOWED_HOSTS=<api-domain>
   CORS_ALLOWED_ORIGINS=https://<frontend-domain>
   DATABASE_URL=postgresql://user:password@host:5432/quiz_platform
   SECURE_SSL_REDIRECT=true
   SECURE_HSTS_SECONDS=31536000
   ```

3. Install dependencies:

   ```bash
   pip install -r backend/requirements.txt
   ```

4. Run database migrations:

   ```bash
   cd backend
   python manage.py migrate
   ```

5. Seed demo data if needed:

   ```bash
   python manage.py seed_questions
   ```

6. Collect static files:

   ```bash
   python manage.py collectstatic --noinput
   ```

7. Run the Django app behind a production WSGI server and reverse proxy.
8. Configure persistent media storage for uploaded images.
9. Point health checks at `/health/`.

### Frontend Deployment

1. Set the API base URL:

   ```env
   VITE_API_URL=https://<api-domain>/api/v1
   ```

2. Build static assets:

   ```bash
   cd frontend
   npm ci
   npm run build
   ```

3. Deploy `frontend/dist/` to a static host or CDN.
4. Ensure backend CORS allows the deployed frontend origin.

## Optional Docker Setup

This repo includes a lightweight Docker Compose setup for local review.

```bash
docker compose up --build
```

Then open:

- Frontend: `http://localhost:5173`
- Backend: `http://localhost:8000`
- API health: `http://localhost:8000/health/`

The backend container runs migrations and seeds demo questions before starting the development server. This Docker setup is intended for local evaluation rather than hardened production hosting.

## AI Tools Usage

AI assistance was used as a development accelerator for planning, code review, documentation drafting, and identifying edge cases to test. The core implementation decisions, final code structure, and validation were reviewed manually. AI-generated suggestions were treated as drafts, then checked against the actual Django/React codebase and adjusted to match the assignment requirements.

Representative uses:

- Drafting service-layer and grading-engine organization
- Generating test-case ideas for quiz submission and validation edge cases
- Improving README/API documentation clarity
- Reviewing tradeoffs and deployment checklist wording

## Estimated Time Spent

Approximate total: **10-14 hours**

| Area | Time |
| --- | --- |
| Backend models, serializers, and validation | 2-3 hours |
| Quiz attempt workflow and grading engine | 3-4 hours |
| Frontend quiz/admin experience | 2-3 hours |
| Tests, seed data, and error handling | 1.5-2 hours |
| Documentation and submission polish | 1-2 hours |

## Future Improvements

- Add authentication, roles, and protected admin routes
- Add partial-credit scoring for multiple-choice questions
- Add OpenAPI/Swagger documentation generated from serializers
- Move uploaded media to S3 or equivalent object storage
- Add background jobs for manual review or larger grading workflows
- Add frontend unit and end-to-end tests
- Add analytics for question performance and quiz completion rates
- Add import/export tooling for question banks
- Add Docker production profiles with Gunicorn, Nginx, and managed static/media handling

## Final Submission Checklist

- [ ] Backend starts locally with `python manage.py runserver`
- [ ] Frontend starts locally with `npm run dev`
- [ ] Migrations run successfully
- [ ] Seed data loads with `python manage.py seed_questions`
- [ ] Backend tests pass with `python manage.py test questions.tests quiz.tests`
- [ ] Frontend builds with `npm run build`
- [ ] `.env.example` files are included and real secrets are not committed
- [ ] API documentation is included
- [ ] Deployment steps are documented
- [ ] Docker setup is documented as optional
- [ ] Estimated time spent is included
- [ ] AI tools usage is disclosed

