// components/NewsForm.jsx

import { useState } from "react";
import API from "../services/api";

function NewsForm() {
    const [text, setText] = useState("");
    const [result, setResult] = useState(null);
    const [error, setError] = useState("");
    const [loading, setLoading] = useState(false);
    const [rating, setRating] = useState(0);
    const [feedback, setFeedback] = useState("");
    const [ratingError, setRatingError] = useState("");
    const [ratingSubmitted, setRatingSubmitted] = useState(false);
    const [ratingLoading, setRatingLoading] = useState(false);

    const ratingLabels = ["Very Poor", "Poor", "Average", "Good", "Excellent"];

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError("");
        setRatingError("");
        setRating(0);
        setFeedback("");
        setRatingSubmitted(false);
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

    const handleRatingSubmit = async (e) => {
        e.preventDefault();
        setRatingError("");
        setRatingLoading(true);

        try {
            await API.post("/rate", {
                prediction_id: result.prediction_id,
                rating,
                feedback,
            });
            setRatingSubmitted(true);
        } catch (requestError) {
            setRatingError(
                requestError.response?.data?.error ||
                "Could not submit your rating. Please try again."
            );
        } finally {
            setRatingLoading(false);
        }
    };

    return (
        <div className="news-form">
            <form className="news-input-card" onSubmit={handleSubmit}>
                <label className="form-label" htmlFor="news-article">
                    Article text
                </label>
                <textarea
                    id="news-article"
                    className="form-control"
                    rows="8"
                    placeholder="Paste News Here..."
                    value={text}
                    onChange={(e) => setText(e.target.value)}
                    required
                />
                <div className="news-submit-row">
                    <span className="news-input-hint">Paste the article you want to check.</span>
                    <button
                        className="btn btn-primary"
                        type="submit"
                        disabled={loading}
                    >
                        {loading ? "Analyzing..." : "Detect News"}
                    </button>
                </div>
            </form>

            {error && <div className="alert alert-danger mt-4">{error}</div>}
            {result && (
                <div className="card prediction-result-card mt-4 p-4">
                    <h3>Machine-learning prediction: {result.prediction}</h3>
                    <p className="prediction-confidence">ML confidence: {result.confidence}%</p>

                    <form className="prediction-rating mt-4" onSubmit={handleRatingSubmit}>
                        <h4>How helpful was this prediction?</h4>
                        <div className="rating-stars" role="group" aria-label="Rate this prediction">
                            {ratingLabels.map((label, index) => {
                                const value = index + 1;
                                return (
                                    <button
                                        className="rating-star"
                                        type="button"
                                        key={label}
                                        aria-label={`${value} - ${label}`}
                                        aria-pressed={rating === value}
                                        onClick={() => {
                                            setRating(value);
                                            setRatingSubmitted(false);
                                        }}
                                    >
                                        {value <= rating ? "★" : "☆"}
                                    </button>
                                );
                            })}
                        </div>
                        {rating > 0 && (
                            <p className="rating-label">{rating} = {ratingLabels[rating - 1]}</p>
                        )}
                        <label className="form-label mt-2" htmlFor="rating-feedback">
                            Additional comments (optional)
                        </label>
                        <textarea
                            id="rating-feedback"
                            className="form-control"
                            rows="2"
                            value={feedback}
                            onChange={(event) => {
                                setFeedback(event.target.value);
                                setRatingSubmitted(false);
                            }}
                            placeholder="Share any feedback about this prediction"
                        />
                        {ratingError && <p className="text-danger mt-2" role="alert">{ratingError}</p>}
                        {ratingSubmitted && (
                            <p className="text-success mt-2" role="status">Thanks for your feedback!</p>
                        )}
                        <button
                            className="btn btn-primary mt-3"
                            type="submit"
                            disabled={ratingLoading || rating === 0}
                        >
                            {ratingLoading ? "Submitting..." : "Submit Rating"}
                        </button>
                    </form>

                    <hr />
                    <h4 className="fact-check-title">Fact-check evidence</h4>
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