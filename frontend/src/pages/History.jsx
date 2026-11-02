import { useEffect, useState } from "react";
import API from "../services/api";

function History() {
  const [history, setHistory] = useState([]);
  const [stats, setStats] = useState(null);
  const [search, setSearch] = useState("");
  const [sort, setSort] = useState("date_desc");
  const [predictionFilter, setPredictionFilter] = useState("all");
  const [initialLoading, setInitialLoading] = useState(true);
  const [historyLoading, setHistoryLoading] = useState(true);
  const [historyError, setHistoryError] = useState("");
  const [statsError, setStatsError] = useState("");

  useEffect(() => {
    API.get("/ratings/stats")
      .then((response) => setStats(response.data))
      .catch((requestError) => {
        console.error("Could not load rating statistics:", requestError);
        setStatsError("Could not load rating statistics. Please try again.");
      });
  }, []);

  useEffect(() => {
    let active = true;
    const debounce = window.setTimeout(() => {
      setHistoryLoading(true);
      setHistoryError("");
      API.get("/history", {
        params: {
          search,
          sort,
          filter: predictionFilter,
        },
      })
        .then((response) => {
          if (active) {
            setHistory(response.data);
          }
        })
        .catch((requestError) => {
          if (active) {
            console.error("Could not load prediction history:", requestError);
            setHistoryError("Could not load prediction history. Please try again.");
          }
        })
        .finally(() => {
          if (active) {
            setInitialLoading(false);
            setHistoryLoading(false);
          }
        });
    }, 250);

    return () => {
      active = false;
      window.clearTimeout(debounce);
    };
  }, [search, sort, predictionFilter]);

  const hasHistoryFilters =
    search.trim() !== "" || sort !== "date_desc" || predictionFilter !== "all";

  if (initialLoading) {
    return <main className="history-page container-fluid">Loading history...</main>;
  }

  return (
    <main className="history-page container-fluid">
      <h1 className="history-title">Prediction History</h1>

      {historyError && <p role="alert" className="text-danger">{historyError}</p>}
      {statsError && <p role="alert" className="text-danger">{statsError}</p>}

      {!statsError && stats && (
        <>
          <section className="history-stat-cards" aria-label="Prediction summary">
            <article className="history-stat-card">
              <h2><span className="stat-icon stat-star" aria-hidden="true">★</span> Average Rating</h2>
              <p>{stats.average_rating === null ? "—" : `${stats.average_rating.toFixed(1)} / 5.0`}</p>
            </article>
            <article className="history-stat-card">
              <h2><span className="stat-icon" aria-hidden="true">▤</span> Total Checks</h2>
              <p>{stats.total_predictions}</p>
            </article>
            <article className="history-stat-card">
              <h2><span className="stat-icon stat-fake" aria-hidden="true">▣</span> Fake News</h2>
              <p>{stats.fake_news}</p>
            </article>
            <article className="history-stat-card">
              <h2><span className="stat-icon stat-real" aria-hidden="true">✓</span> Real News</h2>
              <p>{stats.real_news}</p>
            </article>
          </section>

          <section className="history-rating-distribution" aria-labelledby="rating-summary-title">
            <h2 id="rating-summary-title">Rating Distribution</h2>
            {[5, 4, 3, 2, 1].map((stars) => {
              const count = stats[["", "one_star", "two_star", "three_star", "four_star", "five_star"][stars]];
              const percentage = stats.total_ratings
                ? Math.round((count / stats.total_ratings) * 100)
                : 0;
              return (
                <div className="rating-distribution-row" key={stars}>
                  <span className="distribution-stars" aria-label={`${stars} stars`}>
                    {"★".repeat(stars)}{"☆".repeat(5 - stars)}
                  </span>
                  <span className="distribution-count">{percentage}% ({count})</span>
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
                </div>
              );
            })}
          </section>
        </>
      )}

      <section className="history-controls" aria-label="Search and filter prediction history">
        <label className="history-search">
          <input
            className="form-control"
            type="search"
            aria-label="Search articles"
            placeholder="Search articles"
            value={search}
            onChange={(event) => setSearch(event.target.value)}
          />
        </label>
        <label className="history-sort">
          <span className="visually-hidden">Sort by</span>
          <select className="form-select" value={sort} onChange={(event) => setSort(event.target.value)} aria-label="Sort by">
            <option value="" disabled>Sort By</option>
            <option value="date_desc">Newest First</option>
            <option value="date_asc">Oldest First</option>
            <option value="rating_desc">Rating High to Low</option>
            <option value="article_asc">Article A-Z</option>
          </select>
        </label>
        <label className="history-filter">
          <span className="visually-hidden">Filter predictions</span>
          <select
            className="form-select"
            value={predictionFilter}
            onChange={(event) => setPredictionFilter(event.target.value)}
            aria-label="Filter predictions"
          >
            <option value="all">Filter</option>
            <option value="Fake News">Fake News</option>
            <option value="Real News">Real News</option>
          </select>
        </label>
      </section>

      <p className="history-result-count" aria-live="polite">
        {historyLoading ? "Updating..." : `Showing ${history.length} records`}
      </p>

      {!historyError && history.length === 0 && (
        <p>
          {hasHistoryFilters
            ? "No predictions match your search and filters."
            : "No predictions have been saved yet."}
        </p>
      )}

      {!historyError && history.length > 0 && (
        <div className="table-responsive">
          <table className="table history-table">
            <thead>
              <tr>
                <th className="history-date">Date</th>
                <th>News Text</th>
                <th>Prediction</th>
                <th>Confidence</th>
                <th>Rating</th>
              </tr>
            </thead>
            <tbody>
              {history.map((item) => (
                <tr key={item.id}>
                  <td className="history-date">{item.created_at.split(" ")[0]}</td>
                  <td className="history-news-text" title={item.news_text}>{item.news_text}</td>
                  <td>
                    <span className={`prediction-badge ${item.prediction === "Fake News" ? "prediction-badge-fake" : "prediction-badge-real"}`}>
                      {item.prediction}
                    </span>
                  </td>
                  <td>{item.confidence}%</td>
                  <td>
                    {item.rating ? (
                      <span className="history-rating-stars" aria-label={`${item.rating} out of 5 stars`}>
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
    </main>
  );
}

export default History;