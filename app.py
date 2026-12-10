"""Flask web application for the PayPilot FAQ Chatbot."""

from __future__ import annotations

import os
from flask import Flask, jsonify, render_template, request

from nlp_engine import FAQEngine

app = Flask(__name__)
engine = FAQEngine()

STARTER_QUESTIONS = [
    "What is PayPilot?",
    "What is the tech stack of PayPilot?",
    "How does PayPilot help with cashback?",
    "How are transactions recorded in PayPilot?",
    "Does PayPilot support voice commands?",
    "What is the Insights dashboard used for?",
]


@app.get("/")
def index():
    """Serve the PayPilot Ledger Desk FAQ interface."""
    return render_template(
        "index.html",
        starter_questions=STARTER_QUESTIONS,
        faq_count=len(engine.faqs),
        threshold=engine.threshold,
    )


@app.get("/api/health")
def health():
    """Health check endpoint."""
    return jsonify({"status": "ok", "faq_count": len(engine.faqs), "threshold": engine.threshold})


@app.get("/api/faqs")
def list_faqs():
    """Return FAQ entries and starter questions."""
    return jsonify(
        {
            "count": len(engine.faqs),
            "starter_questions": STARTER_QUESTIONS,
            "faqs": [
                {
                    "id": item["id"],
                    "category": item.get("category", "General"),
                    "question": item["question"],
                }
                for item in engine.faqs
            ],
        }
    )


@app.post("/api/chat")
def chat():
    """Match a user question against the PayPilot FAQ knowledge base."""
    payload = request.get_json(silent=True) or {}
    message = payload.get("message", "")
    if not isinstance(message, str):
        return jsonify({"error": "Field 'message' must be a string."}), 400

    result = engine.query(message)
    status_code = 400 if result["status"] == "empty" else 200
    return jsonify(result), status_code


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5050"))
    app.run(host="127.0.0.1", port=port, debug=False)
