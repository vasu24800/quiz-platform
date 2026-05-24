# Quiz Platform — Frontend

React SPA (Vite + TypeScript) for the Django quiz API.

## Setup

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 — API requests proxy to http://127.0.0.1:8000.

Start the backend first:

```bash
cd backend && source .venv/bin/activate && python manage.py runserver
```

## Pages

| Route | Page |
|-------|------|
| `/` | Home |
| `/quiz/start` | Start quiz |
| `/quiz/:attemptId` | Quiz player (step-by-step) |
| `/quiz/:attemptId/results` | Results + review |
| `/attempts` | Previous attempts |
| `/admin/questions` | Question list |
| `/admin/questions/new` | Create question |
| `/admin/questions/:id/edit` | Edit question |

## Stack

- React 18, TypeScript, Vite
- React Router, TanStack Query, React Hook Form
- CSS variables (responsive, no UI framework)

## State management

- **TanStack Query** — categories, questions, attempts (server cache)
- **QuizSessionContext** — answers in progress until submit
- **localStorage** — `X-Quiz-Session` player id

See `src/api/` for integration examples.
