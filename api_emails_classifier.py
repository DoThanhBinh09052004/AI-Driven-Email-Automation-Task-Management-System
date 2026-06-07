from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import joblib
import re
from typing import List, Dict, Any, Optional

app = FastAPI(title="Email Classifier")

# CORS: cho phép gọi từ trang HTML
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # demo local: cho hết
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

email_model = joblib.load("email_classifier.joblib")
task_sentence_model = joblib.load("task_sentence_classifier.joblib")


class EmailIn(BaseModel):
    from_email: str = ""
    subject: str = ""
    body: str = ""


class SentenceIn(BaseModel):
    text: str


def _split_sentences(text: str) -> List[str]:
    text = (text or "").strip()
    if not text:
        return []

    text = re.sub(r"\r\n|\r", "\n", text)
    parts = re.split(r"(?<=[\.\?\!])\s+|\n+", text)

    sentences = []
    for p in parts:
        s = p.strip()
        if len(s) >= 3:
            sentences.append(s)
    return sentences


@app.post("/classify")
def classify(email: EmailIn):
    text = f"FROM: {email.from_email}\nSUBJECT: {email.subject}\nBODY: {email.body}"
    label = email_model.predict([text])[0]

    proba = None
    if hasattr(email_model, "predict_proba"):
        p = email_model.predict_proba([text])[0]
        classes = list(email_model.classes_)
        proba = {classes[i]: float(p[i]) for i in range(len(classes))}

    return {"label": label, "proba": proba}


@app.post("/extract-tasks")
def extract_tasks(email: EmailIn):
    body = email.body or ""
    sentences = _split_sentences(body)

    if not sentences:
        return {"tasks": [], "sentences": []}

    preds = task_sentence_model.predict(sentences)
    tasks = [sentences[i] for i, y in enumerate(preds) if int(y) == 1]

    return {
        "tasks": tasks,
        "sentences": [{"text": sentences[i], "label": int(preds[i])} for i in range(len(sentences))]
    }


# Endpoint 1-click: vừa classify vừa extract tasks
@app.post("/analyze")
def analyze(email: EmailIn):
    c = classify(email)
    t = extract_tasks(email)
    return {
        "label": c["label"],
        "proba": c["proba"],
        "tasks": t["tasks"],
        "sentences": t["sentences"],
    }