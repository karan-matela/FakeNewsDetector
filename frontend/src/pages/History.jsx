import { useEffect, useState } from "react";
import API from "../services/api";

function History() {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    API.get("/history")
      .then((response) => {
        setHistory(response.data);
      })
      .catch((requestError) => {
        console.error("Could not load prediction history:", requestError);
        setError("Could not load prediction history. Please try again.");
      })
      .finally(() => {
        setLoading(false);
      });
  }, []);

  if (loading) {
    return <div className="container mt-4">Loading history...</div>;
  }

  return (
    <div className="container mt-4">
      <h2>Prediction History</h2>

      {error && <p role="alert" className="text-danger">{error}</p>}

      {!error && history.length === 0 && (
        <p>No predictions have been saved yet.</p>
      )}

      {history.length > 0 && (
        <div className="table-responsive">
          <table className="table">
            <thead>
              <tr>
                <th>Date</th>
                <th>News text</th>
                <th>Prediction</th>
                <th>Confidence</th>
              </tr>
            </thead>
            <tbody>
              {history.map((item) => (
                <tr key={item.id}>
                  <td>{item.created_at}</td>
                  <td>{item.news_text}</td>
                  <td>{item.prediction}</td>
                  <td>{item.confidence}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

export default History;