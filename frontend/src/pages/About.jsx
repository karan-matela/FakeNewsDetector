import { useEffect, useState } from "react";
import API from "../services/api";

function About() {
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    API.get("/model-report")
      .then((response) => {
        setReport(response.data);
      })
      .catch((requestError) => {
        console.error("Could not load the model report:", requestError);
        setError("Model evaluation results are currently unavailable.");
      })
      .finally(() => {
        setLoading(false);
      });
  }, []);

  return (
    <main className="container mt-4">
      <h1>About This Project</h1>

      <p>
        The Fake News Detection System is an intelligent fact-verification platform that combines machine learning, natural language processing (NLP), and external fact-checking services. The system analyzes news articles, extracts key claims, compares them against fact-check databases, and provides evidence-based credibility assessments.
      </p>

      <section className="mt-4">
        <h2>Model evaluation</h2>
        <p>
          These results are loaded from the backend evaluation report.
          The confusion matrix follows the label order used during training:
          0 = Fake News, 1 = Real News.
        </p>

        {loading && <p>Loading evaluation report...</p>}
        {error && <p className="text-danger" role="alert">{error}</p>}
        {!loading && !error && (
          <div className="model-results">
            {report && (
                <>
                    <div className="row g-3 my-3">
                    <div className="col-md-6">
                        <div className="card p-3 h-100">
                        <h3>Overall accuracy</h3>
                        <p className="fs-2 mb-1">
                            {(report.accuracy * 100).toFixed(2)}%
                        </p>
                        <p className="mb-0">
                            Correct predictions on {report.test_samples.toLocaleString()} test
                            articles.
                        </p>
                        </div>
                    </div>

                    <div className="col-md-6">
                        <div className="card p-3 h-100">
                        <h3>What these scores mean</h3>
                        <ul className="mb-0">
                            <li><strong>Precision:</strong> When the system makes a prediction, how often it is correct.</li>
                            <li><strong>Recall:</strong> How many relevant articles the system successfully identifies.</li>
                            <li><strong>F1-score:</strong> A balanced measure combining precision and recall.</li>
                            <li><strong>Support:</strong> The number of evaluation samples for a category.</li>
                        </ul>
                        </div>
                    </div>
                    </div>

                    <h3 className="mt-4">Scores by news class</h3>
                    <div className="table-responsive">
                    <table className="table table-bordered">
                        <thead>
                        <tr>
                            <th>Actual class</th>
                            <th>Precision</th>
                            <th>Recall</th>
                            <th>F1-score</th>
                            <th>Test articles</th>
                        </tr>
                        </thead>
                        <tbody>
                        {[
                            ["Fake News", report.class_metrics.fake],
                            ["Real News", report.class_metrics.real],
                        ].map(([label, scores]) => (
                            <tr key={label}>
                            <th scope="row">{label}</th>
                            <td>{(scores.precision * 100).toFixed(2)}%</td>
                            <td>{(scores.recall * 100).toFixed(2)}%</td>
                            <td>{(scores["f1-score"] * 100).toFixed(2)}%</td>
                            <td>{scores.support}</td>
                            </tr>
                        ))}
                        </tbody>
                    </table>
                    </div>

                    <h3 className="mt-4">Confusion matrix</h3>
                    <p>
                    Rows are the actual class; columns are the model’s predicted class.
                    Values on the diagonal are correct predictions.
                    </p>
                    <div className="table-responsive">
                    <table className="table table-bordered text-center">
                        <thead>
                        <tr>
                            <th>Actual / Predicted</th>
                            <th>Fake News</th>
                            <th>Real News</th>
                        </tr>
                        </thead>
                        <tbody>
                        <tr>
                            <th scope="row">Fake News</th>
                            <td>{report.confusion_matrix[0][0]}</td>
                            <td>{report.confusion_matrix[0][1]}</td>
                        </tr>
                        <tr>
                            <th scope="row">Real News</th>
                            <td>{report.confusion_matrix[1][0]}</td>
                            <td>{report.confusion_matrix[1][1]}</td>
                        </tr>
                        </tbody>
                    </table>
                    </div>

                    <p className="text-muted">
                    These scores describe this model’s test set only. They do not guarantee
                    correct predictions for new articles.
                    </p>
                </>
                )}
          </div>
        )}
      </section>

      <section className="mt-4">
        <h2>Dataset source</h2>
        <p>
          The current training script uses <code>Fake.csv</code> and{" "}
          <code>True.csv</code>. They are distributed on this dataset page:
        </p>
        <p>
          <a
            href="https://www.kaggle.com/datasets/clmentbisaillon/fake-and-real-news-dataset"
            target="_blank"
            rel="noreferrer"
          >
            View and download the Fake and Real News dataset on Kaggle
          </a>
        </p>
      </section>

      <section className="mt-4 mb-5">
        <h2>Disclaimer</h2>
        <p>
          This system provides an automated credibility assessment based on machine learning predictions and available fact-check evidence. Results should be considered informational rather than definitive. While the system attempts to identify misinformation and retrieve relevant fact-checks, predictions and confidence scores may not always reflect the actual truthfulness of a claim. Users should verify important information using reliable and authoritative sources.
        </p>
      </section>
    </main>
  );
}

export default About;