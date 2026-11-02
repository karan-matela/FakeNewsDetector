// components/NewsForm.jsx

import { useState } from "react";
import API from "../services/api";

function NewsForm() {
    const [text, setText] = useState("");
    const [result, setResult] = useState(null);
    const [error, setError] = useState("");
    const [loading, setLoading] = useState(false);

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError("");
        setResult(null);
        setLoading(true);
        try {
            const response = await API.post("/predict", {
                text
            });
            setResult(response.data);
        } catch (error) {
            setError(error.response?.data?.error || "Could not analyze the article. Please try again.");
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="container mt-5">
            <form onSubmit={handleSubmit}>
                <textarea
                    className="form-control"
                    rows="8"
                    placeholder="Paste News Here..."
                    value={text}
                    onChange={(e) => setText(e.target.value)}
                    required
                />
                <button
                    className="btn btn-primary mt-3"
                    type="submit"
                    disabled={loading}
                >
                    {loading ? "Analyzing..." : "Detect News"}
                </button>
            </form>

            {error && <div className="alert alert-danger mt-4">{error}</div>}
            {result && (
                <div className="card mt-4 p-3">
                    <h3>Machine-learning prediction: {result.prediction}</h3>
                    <p>ML confidence: {result.confidence}%</p>

                    <hr />
                    <h4>Fact-check evidence</h4>
                    {result.fact_check?.truth_score !== null &&
                    result.fact_check?.truth_score !== undefined ? (
                        <p>
                            Similarity-weighted truth score: {result.fact_check.truth_score}%
                        </p>
                    ) : null}
                    <p>{result.fact_check?.message}</p>

                    {result.fact_check?.claims?.map((claim, index) => (
                        <section className="text-start mt-3" key={`${claim.claim}-${index}`}>
                            <strong>Claim:</strong> {claim.claim}
                            {claim.matches.length === 0 ? (
                                <p className="text-muted">No matching reviews found.</p>
                            ) : (
                                <ul>
                                    {claim.matches.map((match, matchIndex) => (
                                        <li key={`${match.url}-${matchIndex}`}>
                                            {match.url ? (
                                                <a href={match.url} target="_blank" rel="noreferrer">
                                                    {match.title || "Fact-check review"}
                                                </a>
                                            ) : (
                                                match.title || "Fact-check review"
                                            )}
                                            {" — "}
                                            {match.rating || "Unrated"} ({match.similarity}% similarity)
                                            {match.publisher ? `, ${match.publisher}` : ""}
                                        </li>
                                    ))}
                                </ul>
                            )}
                        </section>
                    ))}
                </div>
            )}
        </div>
    );
}

export default NewsForm;