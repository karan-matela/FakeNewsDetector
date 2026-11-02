import joblib

model = joblib.load("model.pkl")
vectorizer = joblib.load("vectorizer.pkl")


def predict_news(news_text):

    vectorized_text = vectorizer.transform([news_text])

    prediction = model.predict(vectorized_text)

    confidence = model.predict_proba(vectorized_text)

    result = "Real News" if prediction[0] == 1 else "Fake News"

    return {
        "prediction": result,
        "confidence": float(round(max(confidence[0]) * 100, 2))
    }