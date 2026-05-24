import { Link } from "react-router-dom";
import { Alert, Card } from "../../../components/ui/Alert";
import { Button } from "../../../components/ui/Button";
import { useQuestions, useQuestionMutations } from "../../../hooks/useQuestions";

export function QuestionListPage() {
  const { data, isLoading, error } = useQuestions();
  const { remove } = useQuestionMutations();

  const questions = data?.results ?? [];

  const handleDelete = async (id: number, prompt: string) => {
    if (!window.confirm(`Delete question: "${prompt.slice(0, 40)}…"?`)) return;
    await remove.mutateAsync(id);
  };

  if (isLoading) return <p role="status">Loading questions…</p>;
  if (error) return <Alert>Failed to load questions.</Alert>;

  return (
    <>
      <div className="row" style={{ justifyContent: "space-between", marginBottom: "1rem" }}>
        <div>
          <h1 className="page-title">Question Bank</h1>
          <p className="page-subtitle" style={{ margin: 0 }}>
            Manage categories, types, and validation rules.
          </p>
        </div>
        <Link to="/admin/questions/new">
          <Button>Add Question</Button>
        </Link>
      </div>

      {questions.length === 0 ? (
        <Card>
          <p>No questions yet. Create at least 5 active questions to run quizzes.</p>
        </Card>
      ) : (
        <div className="table-wrap card" style={{ padding: 0 }}>
          <table>
            <thead>
              <tr>
                <th scope="col">Prompt</th>
                <th scope="col">Type</th>
                <th scope="col">Category</th>
                <th scope="col">Difficulty</th>
                <th scope="col">Active</th>
                <th scope="col">Actions</th>
              </tr>
            </thead>
            <tbody>
              {questions.map((q) => (
                <tr key={q.id}>
                  <td>{q.prompt.slice(0, 60)}{q.prompt.length > 60 ? "…" : ""}</td>
                  <td>{q.question_type.replace("_", " ")}</td>
                  <td>{q.category_name ?? q.category}</td>
                  <td>
                    <span className={`badge badge-${q.difficulty}`}>{q.difficulty}</span>
                  </td>
                  <td>{q.is_active ? "Yes" : "No"}</td>
                  <td className="row">
                    <Link to={`/admin/questions/${q.id}/edit`}>Edit</Link>
                    <button
                      type="button"
                      className="btn btn-danger"
                      style={{ padding: "0.35rem 0.75rem", fontSize: "0.875rem" }}
                      onClick={() => handleDelete(q.id, q.prompt)}
                      disabled={remove.isPending}
                    >
                      Delete
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </>
  );
}
