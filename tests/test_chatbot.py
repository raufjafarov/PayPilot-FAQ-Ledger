"""Pytest suite for PayPilot FAQ Chatbot preprocessing, matching, threshold, and API."""

from __future__ import annotations

import pytest

from app import app
from nlp_engine import DEFAULT_THRESHOLD, FAQEngine


@pytest.fixture(scope="module")
def engine() -> FAQEngine:
    return FAQEngine()


@pytest.fixture()
def client():
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_preprocess_cleans_and_lemmatizes(engine: FAQEngine) -> None:
    tokens = engine.preprocess("Transactions & Cashback Rewards?!")
    assert "transaction" in tokens
    assert "cashback" in tokens
    assert "reward" in tokens
    assert "?" not in tokens


def test_exact_and_paraphrased_matching(engine: FAQEngine) -> None:
    res = engine.query("Does PayPilot use Google Gemini?")
    assert res["matched"] is True
    assert res["matched_id"] == "faq-06"
    assert res["confidence"] >= DEFAULT_THRESHOLD
    assert "Gemini" in res["answer"]


def test_keyword_boost_improves_paraphrase(engine: FAQEngine) -> None:
    res = engine.query("Can PayPilot help me maximize cashback?")
    assert res["matched"] is True
    assert res["keyword_boost"] > 0
    assert "cashback" in res["answer"].lower()


def test_threshold_rejects_out_of_scope_with_suggestions(engine: FAQEngine) -> None:
    res = engine.query("Give me a recipe for chocolate chip cookies")
    assert res["matched"] is False
    assert res["status"] == "low_confidence"
    assert res["confidence"] < DEFAULT_THRESHOLD
    assert len(res["suggestions"]) == 3


def test_empty_and_punctuation_queries(engine: FAQEngine) -> None:
    empty_res = engine.query("   ")
    assert empty_res["matched"] is False
    assert empty_res["status"] == "empty"
    assert len(empty_res["suggestions"]) == 3

    punct_res = engine.query("??? !!!")
    assert punct_res["matched"] is False
    assert punct_res["status"] == "unknown"


def test_api_health_and_faqs(client) -> None:
    health_res = client.get("/api/health")
    assert health_res.status_code == 200
    health_json = health_res.get_json()
    assert health_json["status"] == "ok"
    assert 35 <= health_json["faq_count"] <= 40

    faqs_res = client.get("/api/faqs")
    assert faqs_res.status_code == 200
    faqs_json = faqs_res.get_json()
    assert faqs_json["count"] == health_json["faq_count"]
    assert len(faqs_json["starter_questions"]) >= 3


def test_api_chat_endpoint(client) -> None:
    ok_res = client.post("/api/chat", json={"message": "How are transactions recorded in PayPilot?"})
    assert ok_res.status_code == 200
    ok_json = ok_res.get_json()
    assert ok_json["matched"] is True
    assert "Supabase RPC" in ok_json["answer"]

    empty_res = client.post("/api/chat", json={"message": ""})
    assert empty_res.status_code == 400
    assert empty_res.get_json()["status"] == "empty"

    bad_type = client.post("/api/chat", json={"message": 123})
    assert bad_type.status_code == 400
