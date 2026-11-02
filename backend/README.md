# Backend setup

Install the Python dependencies from this directory:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m spacy download en_core_web_sm
.\venv\Scripts\python.exe ..\setup_nltk.py
```

Set `GOOGLE_FACT_CHECK_API_KEY` to a Google Fact Check Tools API key before
starting the Flask server. Without a key, the machine-learning prediction still
runs and the fact-check section reports that it is not configured.

The fact-check section uses `sentence-transformers/all-MiniLM-L6-v2` to compare
extracted claims with Google Fact Check reviews. Its truth score is a
similarity-weighted summary of review ratings; it is separate from the
machine-learning prediction and confidence.

Prediction history supports 1-to-5-star ratings and optional text feedback.
The prediction response includes `prediction_id`, which can be submitted to
`POST /rate` with `rating` and an optional `feedback` field. `GET
/ratings/stats` returns the overall average, total, and count for each star
level, along with total prediction, fake-news, and real-news counts; existing
SQLite history databases are migrated automatically at startup.

`GET /history` optionally accepts `search`, `sort`, and `filter` query
parameters. Supported sort values are `date_desc`, `date_asc`, `rating_desc`,
and `article_asc`; supported filters are `all`, `Fake News`, and `Real News`.
Search matches article text, prediction labels, and extracted fact-check claims.
The claim text is stored with each prediction for subsequent history searches.
