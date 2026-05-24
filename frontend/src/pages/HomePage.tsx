import { Link } from "react-router-dom";
import { Card } from "../components/ui/Alert";
import { Button } from "../components/ui/Button";

export function HomePage() {
  return (
    <>
      <h1 className="page-title">Welcome to Quiz Platform</h1>
      <p className="page-subtitle">
        Take a 5-question quiz or manage the question bank in admin.
      </p>
      <div className="grid-2">
        <Card>
          <h2 style={{ marginTop: 0 }}>Quiz Player</h2>
          <p className="text-muted">Random questions, instant grading, review screen.</p>
          <Link to="/quiz/start">
            <Button block>Start Quiz</Button>
          </Link>
        </Card>
        <Card>
          <h2 style={{ marginTop: 0 }}>Admin</h2>
          <p className="text-muted">CRUD for all question types and validation rules.</p>
          <Link to="/admin/questions">
            <Button variant="secondary" block>
              Manage Questions
            </Button>
          </Link>
        </Card>
      </div>
    </>
  );
}
