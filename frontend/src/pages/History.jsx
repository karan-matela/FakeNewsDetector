import { useEffect, useState } from "react";
import API from "../services/api";

function History() {
  const [history, setHistory] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([API.get("/history"), API.get("/ratings/stats")])
      .then(([historyResponse, statsResponse]) => {
        setHistory(historyResponse.data);
        setStats(statsResponse.data);
      })
      .catch((requestError) => {
        console.error("Could not load prediction history and rating stats:", requestError);
        setError("Could not load history and rating statistics. Please try again.");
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

      {!error && stats && (
        <section className="rating-summary card my-4 p-3" aria-labelledby="rating-summary-title">
          <div className="rating-summary-total">
            <h3 id="rating-summary-title">Overall User Rating</h3>
            <p className="rating-average">
              <span aria-hidden="true">★</span>{" "}
              {stats.average_rating === null
                ? "No ratings yet"
                : `${stats.average_rating.toFixed(1)} / 5.0`}
            </p>
            <p>{stats.total_ratings} Ratings Submitted</p>
          </div>
          <div className="rating-distribution">
            {[5, 4, 3, 2, 1].map((stars) => {
              const count = stats[["", "one_star", "two_star", "three_star", "four_star", "five_star"][stars]];
              const percentage = stats.total_ratings
                ? Math.round((count / stats.total_ratings) * 100)
                : 0;
              return (
                <div className="rating-distribution-row" key={stars}>
                  <span aria-label={`${stars} stars`}>
                    {"★".repeat(stars)}
                  </span>
                  <div
                    className="rating-distribution-track"
                    role="progressbar"
                    aria-label={`${stars}-star ratings`}
                    aria-valuemin="0"
                    aria-valuemax="100"
                    aria-valuenow={percentage}
                  >
                    <div className="rating-distribution-fill" style={{ width: `${percentage}%` }} />
                  </div>
                  <span>{percentage}% ({count})</span>
                </div>
              );
            })}
          </div>
        </section>
      )}

      {!error && history.length === 0 && (
        <p>No predictions have been saved yet.</p>
      )}

      {history.length > 0 && (
        <div className="table-responsive">
          <table className="table">
            <thead>
              <tr>
                <th className="history-date">Date</th>
                <th>News text</th>
                <th>Prediction</th>
                <th>Confidence</th>
                <th>Rating</th>
              </tr>
            </thead>
            <tbody>
              {history.map((item) => (
                <tr key={item.id}>
                  <td className="history-date">{item.created_at}</td>
                  <td>{item.news_text}</td>
                  <td>{item.prediction}</td>
                  <td>{item.confidence}%</td>
                  <td>
                    {item.rating ? (
                      <span aria-label={`${item.rating} out of 5 stars`}>
                        {"★".repeat(item.rating)}{"☆".repeat(5 - item.rating)}
                      </span>
                    ) : (
                      "Not Rated"
                    )}
                  </td>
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