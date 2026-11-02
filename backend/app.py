from flask import Flask, request, jsonify
from flask_cors import CORS
from predict import predict_news
from fact_check import FactCheckError, check_article_claims
from database import (
    fetch_history,
    fetch_rating_stats,
    init_db,
    save_prediction,
    save_rating,
)
from pathlib import Path
import json

app = Flask(__name__)
CORS(app)

init_db()


@app.route("/")
def home():
    return {"message": "Fake News Detector API Running"}


@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "A JSON request body is required."}), 400

    news_text = data.get("text")

    if not isinstance(news_text, str) or not news_text.strip():
        return jsonify({"error": "Please provide non-empty news text."}), 400

    news_text = news_text.strip()
    result = predict_news(news_text)
    try:
        result["fact_check"] = check_article_claims(news_text)
    except FactCheckError as exc:
        result["fact_check"] = {
            "status": "error",
            "truth_score": None,
            "claims": [],
            "message": str(exc),
        }

    prediction_id = save_prediction(
        news_text,
        result["prediction"],
        result["confidence"],
    )
    result["prediction_id"] = prediction_id

    return jsonify(result)


@app.route("/history", methods=["GET"])
def history():
    return jsonify(fetch_history())


@app.route("/rate", methods=["POST"])
def rate_prediction():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "A JSON request body is required."}), 400

    prediction_id = data.get("prediction_id")
    rating = data.get("rating")
    feedback = data.get("feedback", "")

    if isinstance(prediction_id, bool) or not isinstance(prediction_id, int) or prediction_id < 1:
        return jsonify({"error": "prediction_id must be a positive integer."}), 400
    if isinstance(rating, bool) or not isinstance(rating, int) or not 1 <= rating <= 5:
        return jsonify({"error": "rating must be an integer from 1 to 5."}), 400
    if not isinstance(feedback, str):
        return jsonify({"error": "feedback must be a string."}), 400

    if not save_rating(prediction_id, rating, feedback.strip() or None):
        return jsonify({"error": "Prediction not found."}), 404

    return jsonify({"success": True})


@app.route("/ratings/stats", methods=["GET"])
def rating_stats():
    return jsonify(fetch_rating_stats())


@app.route("/model-report", methods=["GET"])
def model_report():
    report_path = Path(__file__).with_name("model_report.json")

    if not report_path.exists():
        return jsonify({"error": "Model report not found. Train the model first."}), 404

    with report_path.open(encoding="utf-8") as file:
        return jsonify(json.load(file))


if __name__ == "__main__":
    app.run(debug=True)
