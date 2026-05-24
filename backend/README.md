# Quiz Platform — Backend

Django + Django REST Framework API for question bank CRUD and quiz attempts.

## Setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser   # optional, for /admin/
python manage.py runserver
```

API base: `http://127.0.0.1:8000/api/v1/`

## PostgreSQL (optional)

```bash
export DB_ENGINE=postgres
export DB_NAME=quiz_platform
export DB_USER=postgres
export DB_PASSWORD=postgres
export DB_HOST=localhost
export DB_PORT=5432
python manage.py migrate
```

Or set `DATABASE_URL=postgresql://user:pass@host:5432/dbname`

## Migration steps

```bash
python manage.py makemigrations questions quiz
python manage.py migrate
```

## Seed data (24 questions, all types)

```bash
python manage.py seed_questions          # idempotent (skips duplicates by prompt)
python manage.py seed_questions --flush  # wipe bank and re-seed
```

## Tests

```bash
python manage.py test questions.tests quiz.tests
```

Covers models, REST APIs, grading engine, and seed command.

## Production checklist

- Set `DJANGO_DEBUG=false` and a strong `DJANGO_SECRET_KEY`
- Use PostgreSQL via `DATABASE_URL` or `DB_ENGINE=postgres`
- Configure `CORS_ALLOWED_ORIGINS` for your frontend domain
- Serve media/static via CDN or reverse proxy (not Django dev server)
- Hit `/health/` for load balancer probes
- Rate limits: `THROTTLE_QUIZ`, `THROTTLE_ANON` env vars

## Quiz engine API

Full request/response examples: [`quiz/API.md`](quiz/API.md)

| Method | URL | Description |
|--------|-----|-------------|
| POST | `/api/v1/quiz-attempts/start/` | 5 unique random questions |
| POST | `/api/v1/quiz-attempts/{id}/submit/` | Save, auto-grade, return score + review |
| GET | `/api/v1/quiz-attempts/{id}/results/` | Submitted attempt + review |
| GET | `/api/v1/quiz-attempts/` | Previous attempts (session-scoped) |

Session: header `X-Quiz-Session: <uuid>` or Django session cookie.

## Architecture (quiz engine)

```
views.py          → HTTP, error mapping
services/         → start_attempt, submit_attempt, answer validation
grading/          → strategies + GradingEngine
exceptions.py     → domain errors (409 on double submit)
```

Run tests: `python manage.py test quiz.tests`
