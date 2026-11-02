from predict import predict_news
from extract_claim import extract_claims_from_article
news = """
NASA confirms discovery of water on the moon.
"""

result = predict_news(news)

print(result)
print(extract_claims_from_article(news))