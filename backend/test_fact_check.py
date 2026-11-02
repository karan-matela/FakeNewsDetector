import os
import unittest
from unittest.mock import patch

import numpy as np

from fact_check import check_article_claims, verdict_score


class FactCheckTests(unittest.TestCase):
    def test_verdict_score_handles_common_ratings(self):
        self.assertEqual(verdict_score("False"), 0.0)
        self.assertEqual(verdict_score("Mostly False"), 0.25)
        self.assertEqual(verdict_score("Half True"), 0.5)
        self.assertEqual(verdict_score("Mostly True"), 0.75)
        self.assertEqual(verdict_score("True"), 1.0)
        self.assertIsNone(verdict_score("Unclear"))

    def test_missing_api_key_keeps_fact_check_disabled(self):
        with patch.dict(os.environ, {}, clear=True), patch(
            "fact_check.extract_claims_from_article"
        ) as extract_claims:
            result = check_article_claims("A news article.")

        self.assertEqual(result["status"], "not_configured")
        self.assertIsNone(result["truth_score"])
        extract_claims.assert_not_called()

    def test_fact_check_score_uses_similar_review_verdict(self):
        extracted_claims = [{"fact_check_query": "NASA found water on the moon."}]
        api_response = {
            "claims": [{
                "text": "NASA found water on the moon.",
                "claimReview": [{
                    "title": "Moon water claim checked",
                    "textualRating": "False",
                    "publisher": {"name": "Example Fact Check"},
                    "url": "https://example.test/review",
                }],
            }],
        }

        class FakeSentenceModel:
            def encode(self, texts, normalize_embeddings):
                self.normalize_embeddings = normalize_embeddings
                return np.array([[1.0, 0.0], [1.0, 0.0]])

        with (
            patch.dict(os.environ, {"GOOGLE_FACT_CHECK_API_KEY": "test-key"}),
            patch("fact_check.extract_claims_from_article", return_value=extracted_claims),
            patch("fact_check.fetch_fact_checks", return_value=api_response),
            patch("fact_check.load_sentence_model", return_value=FakeSentenceModel()),
        ):
            result = check_article_claims("NASA found water on the moon.")

        self.assertEqual(result["status"], "complete")
        self.assertEqual(result["truth_score"], 0.0)
        self.assertGreater(result["claims"][0]["matches"][0]["similarity"], 99)


if __name__ == "__main__":
    unittest.main()
