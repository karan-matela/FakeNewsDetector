import pandas as pd
import numpy as np
import nltk
import re
import string
import json
from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
import joblib
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

# Load datasets
fake_df = pd.read_csv("../dataset/Fake.csv")
true_df = pd.read_csv("../dataset/True.csv")

# Assign labels
fake_df["label"] = 0
true_df["label"] = 1

# Merge datasets
data = pd.concat([fake_df, true_df], axis=0)

# Shuffle data
data = data.sample(frac=1).reset_index(drop=True)

# Text Cleaning
def clean_text(text):

    text = str(text)

    text = text.lower()

    text = re.sub(r'\[.*?\]', '', text)

    text = re.sub(r'https?://\S+|www\.\S+', '', text)

    text = re.sub(r'<.*?>+', '', text)

    text = re.sub(r'[%s]' % re.escape(string.punctuation), '', text)

    text = re.sub(r'\w*\d\w*', '', text)

    return text

data["text"] = data["text"].apply(clean_text)

# Features and Labels
X = data["text"]
y = data["label"]

# Split Dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)

# TF-IDF
vectorizer = TfidfVectorizer(stop_words='english')

X_train_tfidf = vectorizer.fit_transform(X_train)
X_test_tfidf = vectorizer.transform(X_test)

# Logistic Regression
model = LogisticRegression(max_iter=1000)

model.fit(X_train_tfidf, y_train)

predictions = model.predict(X_test_tfidf)

accuracy = accuracy_score(y_test, predictions)

print(f"Accuracy: {accuracy * 100:.2f}%")

# Save Model
joblib.dump(model, "model.pkl")
joblib.dump(vectorizer, "vectorizer.pkl")

print("Model Saved Successfully")

predictions = model.predict(X_test_tfidf)

accuracy = accuracy_score(y_test, predictions)

print("\nAccuracy:")
print(accuracy)

print("\nClassification Report:")
print(classification_report(y_test, predictions))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, predictions))

metrics = classification_report(
    y_test,
    predictions,
    output_dict=True,
    zero_division=0,
)

report_data = {
    "accuracy": float(accuracy),
    "test_samples": int(len(y_test)),
    "class_metrics": {
        "fake": metrics["0"],
        "real": metrics["1"],
    },
    "confusion_matrix": confusion_matrix(y_test, predictions).tolist(),
}

report_path = Path(__file__).with_name("model_report.json")
report_path.write_text(
    json.dumps(report_data, indent=2),
    encoding="utf-8",
)