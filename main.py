from pathlib import Path
import joblib
import re
import string

from fastapi import FastAPI
from pydantic import BaseModel, Field
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

# Base directory
BASE_DIR = Path(__file__).parent

# Load saved files
model = joblib.load(BASE_DIR / "urdu_fake_news_model.pkl")
vectorizer = joblib.load(BASE_DIR / "tfidf_vectorizer.pkl")
label_mapping = joblib.load(BASE_DIR / "label_mapping.pkl")

# Reverse label mapping
reverse_mapping = {v: k for k, v in label_mapping.items()}

# Stopwords
stop_word = {
    'ہے', 'ہیں', 'تھا', 'تھی', 'تھے',
    'کے', 'کی', 'کا', 'اور', 'میں',
    'سے', 'پر', 'کو', 'یہ', 'وہ',
    'ایک', 'بھی', 'نے', 'تو'
}

# FastAPI app
app = FastAPI(
    title="Urdu Fake News Detection API",
    description="AI-powered Urdu Fake News Detection System",
    version="1.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Input schema
class NewsInput(BaseModel):
    news: str = Field(min_length=1, description="Urdu news text")

# Text preprocessing
def preprocess_text(txt):

    txt = txt.translate(
        str.maketrans('', '', string.punctuation)
    )

    txt = re.sub(r'[؟،؛۔٪]', '', txt)

    words = txt.split()

    new_words = [
        word for word in words
        if word not in stop_word
    ]

    return ' '.join(new_words)


# Frontend routes
@app.get("/")
def home():
    return FileResponse(BASE_DIR / "index.html")


@app.get("/style.css")
def css():
    return FileResponse(BASE_DIR / "style.css", media_type="text/css")


@app.get("/script.js")
def js():
    return FileResponse(BASE_DIR / "script.js", media_type="application/javascript")


# Prediction route
@app.post("/predict")
def predict(data: NewsInput):

    # Preprocessing
    cleaned_news = preprocess_text(data.news)

    # Vectorization
    news_vector = vectorizer.transform([cleaned_news])

    # Prediction
    prediction = model.predict(news_vector)[0]

    # Convert numeric label to original label
    result = reverse_mapping[int(prediction)]

    return {
        "prediction": result,
        "message": "News prediction successful"
    }