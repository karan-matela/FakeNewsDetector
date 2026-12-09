# Fake News Detector

A full-stack fake news detection application that classifies news articles as **Real News** or **Fake News** using a machine-learning model. It also retrieves relevant fact-check evidence, stores prediction history, and allows users to rate predictions.

## Features

- Article text classification using TF-IDF and Logistic Regression
- Prediction confidence score
- Claim extraction and Google Fact Check API integration
- Similarity-weighted truth score
- Prediction history with search and filtering
- User feedback and star ratings
- SQLite database storage
- React-based responsive interface

## Technology Stack

### Frontend
- React
- Vite
- React Router
- Axios
- CSS

### Backend
- Python
- Flask
- Flask-CORS
- Scikit-learn
- Pandas
- Joblib
- SQLite
- Sentence Transformers
- spaCy
- Google Fact Check Tools API

## Project Structure

```text
FakeNewsDetector/
├── backend/
│   ├── app.py
│   ├── predict.py
│   ├── train_model.py
│   ├── fact_check.py
│   ├── database.py
│   ├── extract_claim.py
│   ├── model.pkl
│   ├── vectorizer.pkl
│   └── requirements.txt
└── frontend/
    ├── src/
    ├── public/
    └── package.json

```

## Prerequisites

Install:

- Python 3.10 or later
- Node.js 18 or later
- npm
- A Google Fact Check Tools API key

## Backend Setup

Open a terminal in the project directory:

```powershell
cd backend
py -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Download required NLP resources:

```powershell
py setup_nltk.py
python -m spacy download en_core_web_sm
```

Set the Google Fact Check API key:

```powershell
$env:GOOGLE_FACT_CHECK_API_KEY="your_api_key_here"
```

Training Dataset Setup
Create a folder named dataset at the project root:


The existing training script expects these files:


## Training Dataset Setup

Create a folder named `dataset` at the project root:

```text
FakeNewsDetector/
├── backend/
├── frontend/
├── dataset/
│   ├── Fake.csv
│   ├── True.csv
│   └── WELFake_Dataset.csv
└── README.md
```

The existing training script expects these files:

```text
../dataset/Fake.csv
../dataset/True.csv
```

### Required Format

**Fake.csv** must contain at least a `text` column:

```csv
title,text,subject,date
Example heading,Complete text of the fake news article.,News
```

**True.csv** must contain at least a `text` column:

```csv
title,text,subject,date
Example heading,Complete text of the real news article.,News
```

The script automatically assigns labels:

- `Fake.csv` → `0`
- `True.csv` → `1`

Do not rename the `text` column or remove it. Extra columns such as `title`, `subject`, and `date` are allowed.

- `0` represents fake news.
- `1` represents real news.
- Text values must not be empty.
- The file must be UTF-8 encoded.
- The default `train_model.py` currently reads `Fake.csv` and `True.csv`, so WELFake support requires updating the dataset-loading code.

## Setup Steps

1. Create the project-level `dataset` folder.
2. Download or collect fake and real news CSV files.
3. Ensure each file contains a valid `text` column.
4. Place the files inside `dataset/`.
5. From the `backend` folder, run:

```powershell
py train_model.py
```

The script will save `model.pkl` and `vectorizer.pkl` inside the `backend` folder.

Start the Flask server:

```powershell
py app.py
```

The backend will run at:

```text
http://127.0.0.1:5000
```

## Frontend Setup

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

The frontend will normally run at:

```text
http://localhost:5173
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Checks whether the API is running |
| POST | `/predict` | Predicts whether an article is fake or real |
| GET | `/history` | Retrieves prediction history |
| POST | `/rate` | Saves feedback and a star rating |
| GET | `/ratings/stats` | Retrieves rating statistics |
| GET | `/model-report` | Retrieves model evaluation metrics |

### Example Prediction Request

```json
{
  "text": "Enter the complete news article text here."
}
```

### Example Prediction Response

```json
{
  "prediction": "Real News",
  "confidence": 95.42,
  "prediction_id": 1,
  "fact_check": {
    "status": "complete",
    "truth_score": 78.5,
    "claims": []
  }
}
```

## Machine-Learning Workflow

1. Load the real and fake news datasets.
2. Assign binary labels to the records.
3. Clean and preprocess the article text.
4. Split the data into training and testing sets.
5. Convert text into numerical features using TF-IDF.
6. Train a Logistic Regression classifier.
7. Evaluate the model using accuracy and classification metrics.
8. Save the trained model and vectorizer.
9. Use the saved model to classify new articles.

## Fact-Checking Workflow

1. Extract potential claims from submitted article text.
2. Send claims to the Google Fact Check Tools API.
3. Compare extracted claims with returned fact-check reviews.
4. Generate semantic embeddings using a Sentence Transformer model.
5. Calculate cosine similarity between claims and reviews.
6. Produce a similarity-weighted truth score.

## Database

SQLite is used to store:

- Article text
- Prediction labels
- Confidence values
- Prediction timestamps
- Extracted fact-check queries
- User ratings
- User feedback

## Security Notes

- Never commit `.env` files or API keys.
- Add API keys to environment variables.
- Rotate exposed credentials immediately.
- Keep dependencies updated before deployment.

## Future Improvements

- User authentication
- Cloud database integration
- Model deployment and API hosting
- Multilingual news support
- Image-based misinformation detection
- More advanced deep-learning models
- Automated dataset and model updates
