import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv
import requests
from rag.retrieve import retrieve

load_dotenv()
SARVAM_API_KEY = os.getenv("SARVAM_API_KEY")

app = FastAPI()


class ChatRequest(BaseModel):
    message: str
    session_id: str | None = None
    context: dict | None = None


class FeedbackRequest(BaseModel):
    session_id: str | None = None
    message: str
    rating: str


FALLBACK_ANSWER = "I couldn't find sufficiently reliable information for this in the prepared knowledge base. Please verify using the official Odisha Transport Department portal or Parivahan Sewa."

import json, glob

def load_full_record(service_name):
    for path in glob.glob("data/raw/*.json"):
        with open(path, encoding="utf-8") as f:
            record = json.load(f)
        if record.get("service_name") == service_name:
            return record
    return None


def call_sarvam(prompt):
    try:
        r = requests.post(
            "https://api.sarvam.ai/v1/chat/completions",
            headers={"Authorization": f"Bearer {SARVAM_API_KEY}", "Content-Type": "application/json"},
            json={
                "messages": [
                    {"role": "system", "content": "You are an assistant for Odisha transport/RTO services. Answer ONLY using the provided context. If the context doesn't contain the answer, say you don't know. Never invent facts, fees, or timelines."},
                    {"role": "user", "content": prompt}
                ]
            },
            timeout=15
        )
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]
    except Exception as e:
        print("Sarvam API error:", e)
        return None


@app.post("/chat")
def chat(req: ChatRequest):
    results = retrieve(req.message, k=1)
    docs = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    RELEVANCE_THRESHOLD = 1.25  # lower distance = more similar; tune if needed
    is_relevant = docs and distances and distances[0] < RELEVANCE_THRESHOLD

    if not is_relevant:
        return {
            "response_type": "answer",
            "answer": FALLBACK_ANSWER,
            "documents": [], "steps": [], "caveats": [], "sources": [],
            "confidence": {"label": "low", "reason": "No matching record found in prepared knowledge base."},
            "data_status": "mock"
        }

    context = docs[0]
    service_name = metadatas[0].get("service_name", "Unknown")
    conf_label = metadatas[0].get("confidence", "medium")

    prompt = f"Context:\n{context}\n\nQuestion: {req.message}\n\nAnswer clearly and concisely using only the context above."
    answer = call_sarvam(prompt)
    if not answer:
        answer = f"Based on prepared data: {context[:500]}"

    full_record = load_full_record(service_name)
    documents = full_record.get("documents_required", []) if full_record else []
    steps = full_record.get("application_steps", []) if full_record else []
    next_action = full_record.get("appointment_preparation", "") if full_record else ""
    source_url = full_record.get("source_url", "") if full_record else ""

    return {
        "response_type": "answer",
        "service": {"service_id": service_name, "service_name": service_name, "state": "Odisha"},
        "answer": answer,
        "documents": [{"name": d, "required": True} for d in documents],
        "steps": steps,
        "next_action": next_action,
        "caveats": ["This is a guidance-only prototype, not an official RTO system."],
        "sources": [{"title": f"Prepared KB — {service_name}", "url": source_url}],
        "confidence": {"label": conf_label, "reason": "Based on prepared/curated Odisha transport data."},
        "data_status": "mock"
    }


@app.post("/feedback")
def feedback(fb: FeedbackRequest):
    print(f"FEEDBACK received — rating: {fb.rating}, message: {fb.message[:80]}")
    return {"status": "received"}


@app.get("/")
def root():
    return {"status": "backend running"}