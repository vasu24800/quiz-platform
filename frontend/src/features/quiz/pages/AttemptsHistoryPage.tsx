import { Link } from "react-router-dom";
import { Alert, Card } from "../../../components/ui/Alert";
import { Button } from "../../../components/ui/Button";
import { useAttempts } from "../../../hooks/useQuizAttempts";

export function AttemptsHistoryPage() {
  const { data: attempts, isLoading, error } = useAttempts();

  if (isLoading) return <p role="status">Loading attempts…</p>;
  if (error) return <Alert>Could not load your quiz history.</Alert>;

  const list = attempts ?? [];

  return (
    <>
      <h1 className="page-title">Previous Attempts</h1>
      <p className="page-subtitle">Attempts are tied to your browser session.</p>

      {list.length === 0 ? (
        <Card>
          <p style={{ margin: 0 }}>No attempts yet.</p>
          <Link to="/quiz/start" style={{ marginTop: "1rem", display: "inline-block" }}>
            <Button>Start your first quiz</Button>
          </Link>
        </Card>
      ) : (
        <div className="table-wrap card" style={{ padding: 0 }}>
          <table>
            <thead>
              <tr>
                <th scope="col">#</th>
                <th scope="col">Status</th>
                <th scope="col">Score</th>
                <th scope="col">Started</th>
                <th scope="col">Actions</th>
              </tr>
            </thead>
            <tbody>
              {list.map((a) => (
                <tr key={a.id}>
                  <td>{a.id}</td>
                  <td>{a.status.replace("_", " ")}</td>
                  <td>
                    {a.status === "submitted" && a.score != null
                      ? `${a.score} / ${a.max_score} (${a.percentage?.toFixed(0) ?? 0}%)`
                      : "—"}
                  </td>
                  <td>{new Date(a.started_at).toLocaleString()}</td>
                  <td>
                    {a.status === "submitted" ? (
                      <Link to={`/quiz/${a.id}/results`}>View results</Link>
                    ) : (
                      <Link to={`/quiz/${a.id}`}>Continue</Link>
                    )}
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
