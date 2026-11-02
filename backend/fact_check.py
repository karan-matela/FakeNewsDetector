import json
import os
from functools import lru_cache
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen

import numpy as np

from extract_claim import extract_claims_from_article


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
FACT_CHECK_URL = "https://factchecktools.googleapis.com/v1alpha1/claims:search"
SIMILARITY_THRESHOLD = 0.3
MAX_CLAIMS = 5


class FactCheckError(Exception):
    pass


@lru_cache(maxsize=1)
def load_sentence_model():
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError as exc:
        raise FactCheckError(
            "Install the sentence-transformers package to enable fact-check matching."
        ) from exc

    try:
        return SentenceTransformer(MODEL_NAME)
    except (OSError, RuntimeError, TimeoutError, ConnectionError) as exc:
        raise FactCheckError(
            f"Could not load the {MODEL_NAME} model: {exc}"
        ) from exc


def fetch_fact_checks(query, api_key):
    url = f"{FACT_CHECK_URL}?{urlencode({'query': query, 'key': api_key})}"

    try:
        with urlopen(url, timeout=15) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        details = exc.read().decode("utf-8", errors="replace")
        raise FactCheckError(f"Google Fact Check API returned HTTP {exc.code}: {details}") from exc
    except URLError as exc:
        raise FactCheckError(f"Could not reach Google Fact Check API: {exc.reason}") from exc
    except (TimeoutError, json.JSONDecodeError) as exc:
        raise FactCheckError(f"Could not read the Google Fact Check API response: {exc}") from exc


def verdict_score(rating):
    text = (rating or "").strip().lower()

    if any(term in text for term in (
        "half true", "partly true", "partially true", "partly false",
        "partially false", "not entirely true", "mixed",
    )):
        return 0.5
    if "mostly false" in text or "mostly wrong" in text:
        return 0.25
    if "mostly true" in text:
        return 0.75
    if any(term in text for term in (
        "false", "fake", "incorrect", "misleading", "pants on fire",
        "fabricated", "no evidence", "wrong", "inaccurate",
    )):
        return 0.0
    if any(term in text for term in ("true", "accurate", "correct", "verified")):
        return 1.0

    return None


def _review_text(claim, review):
    parts = (
        claim.get("text", ""),
        review.get("title", ""),
        review.get("textualRating", ""),
    )
    return " ".join(part.strip() for part in parts if isinstance(part, str) and part.strip())


def check_article_claims(article):
    api_key = os.environ.get("GOOGLE_FACT_CHECK_API_KEY", "").strip()
    if not api_key:
        return {
            "status": "not_configured",
            "truth_score": None,
            "claims": [],
            "message": "Set GOOGLE_FACT_CHECK_API_KEY to enable Google Fact Check lookups.",
        }

    try:
        extracted_claims = extract_claims_from_article(article)
    except (ImportError, LookupError, OSError) as exc:
        raise FactCheckError(
            "Claim extraction dependencies are missing. Install spaCy, download "
            "en_core_web_sm, and run setup_nltk.py."
        ) from exc

    extracted_claims = extracted_claims[:MAX_CLAIMS]
    if not extracted_claims:
        return {
            "status": "no_claims",
            "truth_score": None,
            "claims": [],
            "message": "No fact-checkable claims were found in the article.",
        }

    candidates = []
    for extracted in extracted_claims:
        query = extracted["fact_check_query"]
        response = fetch_fact_checks(query, api_key)

        for claim in response.get("claims", []):
            for review in claim.get("claimReview", []):
                review_text = _review_text(claim, review)
                if review_text:
                    candidates.append((extracted, claim, review, review_text))

    if not candidates:
        return {
            "status": "no_matches",
            "truth_score": None,
            "claims": [
                {
                    "claim": item["fact_check_query"],
                    "matches": [],
                }
                for item in extracted_claims
            ],
            "message": "Google Fact Check returned no reviews for the extracted claims.",
        }

    model = load_sentence_model()
    texts = [
        item["fact_check_query"] for item in extracted_claims
    ] + [item[3] for item in candidates]
    embeddings = model.encode(texts, normalize_embeddings=True)
    claim_vectors = embeddings[:len(extracted_claims)]
    review_vectors = embeddings[len(extracted_claims):]

    results = []
    weighted_scores = []
    for index, extracted in enumerate(extracted_claims):
        matched_reviews = []
        for candidate_index, (candidate, claim, review, _) in enumerate(candidates):
            if candidate is not extracted:
                continue

            similarity = float(np.dot(claim_vectors[index], review_vectors[candidate_index]))
            if similarity < SIMILARITY_THRESHOLD:
                continue

            rating = review.get("textualRating", "")
            score = verdict_score(rating)
            matched_reviews.append({
                "title": review.get("title", ""),
                "rating": rating,
                "publisher": (review.get("publisher") or {}).get("name", ""),
                "url": review.get("url", ""),
                "review_date": review.get("reviewDate", ""),
                "similarity": round(similarity * 100, 2),
                "verdict_score": None if score is None else round(score * 100, 2),
            })
            if score is not None:
                weighted_scores.append((score, similarity))

        matched_reviews.sort(key=lambda item: item["similarity"], reverse=True)
        results.append({
            "claim": extracted["fact_check_query"],
            "matches": matched_reviews,
        })

    total_weight = sum(weight for _, weight in weighted_scores)
    truth_score = None
    if total_weight:
        truth_score = round(
            sum(score * weight for score, weight in weighted_scores) / total_weight * 100,
            2,
        )

    has_matches = any(item["matches"] for item in results)
    return {
        "status": "complete" if has_matches else "no_matches",
        "truth_score": truth_score,
        "claims": results,
        "message": (
            "Truth score is a similarity-weighted summary of available fact-check ratings."
            if truth_score is not None
            else "Matching reviews were found, but their ratings could not be mapped to a truth score."
            if has_matches
            else "No sufficiently similar fact-check reviews were found."
        ),
    }
