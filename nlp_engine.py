"""Offline NLP FAQ matching engine for PayPilot using NLTK + TF-IDF cosine similarity."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

BASE_DIR = Path(__file__).resolve().parent
LOCAL_NLTK_DATA = BASE_DIR / "nltk_data"
if LOCAL_NLTK_DATA.exists():
    nltk.data.path.insert(0, str(LOCAL_NLTK_DATA))

DEFAULT_FAQS_PATH = BASE_DIR / "data" / "faqs.json"
DEFAULT_THRESHOLD = 0.34

# Preserve negation/contrast cues while filtering generic interrogatives so OOS queries do not match on "what"/"how" alone.
_KEEP_WORDS = {"both", "without", "not", "no"}


class FAQEngine:
    """Matches user questions to PayPilot FAQs using NLTK + TF-IDF + keyword boost."""

    def __init__(
        self,
        faqs_path: str | Path = DEFAULT_FAQS_PATH,
        threshold: float = DEFAULT_THRESHOLD,
    ) -> None:
        self.faqs_path = Path(faqs_path)
        self.threshold = threshold
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words("english")) - _KEEP_WORDS
        self.faqs: list[dict[str, Any]] = self._load_faqs(self.faqs_path)
        self._faq_docs: list[str] = []
        self._faq_kw_phrases: list[list[str]] = []
        self._faq_kw_tokens: list[set[str]] = []
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
        self.tfidf_matrix = None
        self._build_index()

    @staticmethod
    def _load_faqs(path: Path) -> list[dict[str, Any]]:
        with path.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
        if not isinstance(data, list) or not data:
            raise ValueError(f"FAQ dataset at {path} must be a non-empty JSON list.")
        return data

    def preprocess(self, text: str) -> str:
        """Normalize, tokenize, remove non-intent stopwords, and lemmatize."""
        cleaned = re.sub(r"[^a-z0-9\s]", " ", text.lower()).strip()
        if not cleaned:
            return ""
        tokens = word_tokenize(cleaned)
        processed: list[str] = []
        for tok in tokens:
            if tok in self.stop_words or len(tok) < 2 and not tok.isdigit():
                continue
            lemma = self.lemmatizer.lemmatize(tok)
            processed.append(lemma)
        return " ".join(processed)

    def _build_index(self) -> None:
        self._faq_docs = []
        self._faq_kw_phrases = []
        self._faq_kw_tokens = []

        for faq in self.faqs:
            q_proc = self.preprocess(faq["question"])
            kw_list = faq.get("keywords", [])
            kw_procs = [self.preprocess(kw) for kw in kw_list]
            kw_procs = [kp for kp in kw_procs if kp]
            self._faq_kw_phrases.append(kw_procs)

            kw_tok_set: set[str] = set()
            for kp in kw_procs:
                kw_tok_set.update(kp.split())
            self._faq_kw_tokens.append(kw_tok_set)

            doc = f"{q_proc} {' '.join(kw_procs)}".strip()
            self._faq_docs.append(doc)

        self.tfidf_matrix = self.vectorizer.fit_transform(self._faq_docs)

    def _keyword_boost(self, query_proc: str, query_tokens: set[str], idx: int, base_sim: float) -> float:
        """Compute lightweight intent/keyword boost for candidate FAQ index."""
        if not query_tokens:
            return 0.0
        phrases = self._faq_kw_phrases[idx]
        kw_tokens = self._faq_kw_tokens[idx]

        phrase_hits = sum(1 for p in phrases if p and p in query_proc)
        overlap = len(query_tokens & kw_tokens)
        overlap_ratio = overlap / max(len(query_tokens), 1)

        if base_sim < 0.04 and phrase_hits == 0:
            return 0.0
        boost = 0.09 * min(phrase_hits, 2) + 0.14 * overlap_ratio
        return min(0.26, boost)

    def rank(self, query: str) -> list[dict[str, Any]]:
        """Return all FAQs ranked by combined TF-IDF cosine similarity + keyword boost."""
        query_proc = self.preprocess(query)
        if not query_proc:
            return []

        q_vec = self.vectorizer.transform([query_proc])
        sims = cosine_similarity(q_vec, self.tfidf_matrix).flatten()
        query_tokens = set(query_proc.split())

        scored: list[dict[str, Any]] = []
        for idx, faq in enumerate(self.faqs):
            base_sim = float(sims[idx])
            boost = self._keyword_boost(query_proc, query_tokens, idx, base_sim)
            score = min(1.0, base_sim + boost)
            scored.append(
                {
                    "id": faq["id"],
                    "category": faq.get("category", "General"),
                    "question": faq["question"],
                    "answer": faq["answer"],
                    "confidence": round(score, 4),
                    "cosine_similarity": round(base_sim, 4),
                    "keyword_boost": round(boost, 4),
                }
            )

        scored.sort(key=lambda item: item["confidence"], reverse=True)
        return scored

    def query(self, user_text: str, threshold: float | None = None) -> dict[str, Any]:
        """Match a user question and return best answer or low-confidence fallback."""
        active_threshold = self.threshold if threshold is None else threshold
        cleaned = (user_text or "").strip()
        if not cleaned:
            return {
                "matched": False,
                "status": "empty",
                "query": user_text,
                "preprocessed": "",
                "answer": "Please enter a question about PayPilot (for example: tech stack, voice/text commands, card & cashback recommendations, Supabase RPC, or Insights).",
                "matched_id": None,
                "matched_question": None,
                "category": None,
                "confidence": 0.0,
                "threshold": active_threshold,
                "suggestions": [
                    {"id": f["id"], "question": f["question"], "category": f.get("category", "General"), "confidence": 0.0}
                    for f in self.faqs[:3]
                ],
            }

        query_proc = self.preprocess(cleaned)
        ranked = self.rank(cleaned)
        if not ranked:
            return {
                "matched": False,
                "status": "unknown",
                "query": cleaned,
                "preprocessed": query_proc,
                "answer": "I could not extract recognizable terms from that input. Try asking about PayPilot's features, tech stack, commands, or Insights dashboard.",
                "matched_id": None,
                "matched_question": None,
                "category": None,
                "confidence": 0.0,
                "threshold": active_threshold,
                "suggestions": [
                    {"id": f["id"], "question": f["question"], "category": f.get("category", "General"), "confidence": 0.0}
                    for f in self.faqs[:3]
                ],
            }

        top = ranked[0]
        suggestions = [
            {
                "id": item["id"],
                "question": item["question"],
                "category": item["category"],
                "confidence": item["confidence"],
            }
            for item in ranked[:3]
        ]

        if top["confidence"] >= active_threshold:
            return {
                "matched": True,
                "status": "matched",
                "query": cleaned,
                "preprocessed": query_proc,
                "answer": top["answer"],
                "matched_id": top["id"],
                "matched_question": top["question"],
                "category": top["category"],
                "confidence": top["confidence"],
                "cosine_similarity": top["cosine_similarity"],
                "keyword_boost": top["keyword_boost"],
                "threshold": active_threshold,
                "suggestions": suggestions,
            }

        return {
            "matched": False,
            "status": "low_confidence",
            "query": cleaned,
            "preprocessed": query_proc,
            "answer": (
                "I'm not confident that matches a PayPilot FAQ. "
                "PayPilot topics include React Native Expo, TypeScript, Supabase RPC atomic transaction logs, "
                "Gemini AI, voice/text commands, card & cashback recommendations, and the Insights dashboard."
            ),
            "matched_id": top["id"],
            "matched_question": top["question"],
            "category": top["category"],
            "confidence": top["confidence"],
            "cosine_similarity": top["cosine_similarity"],
            "keyword_boost": top["keyword_boost"],
            "threshold": active_threshold,
            "suggestions": suggestions,
        }


if __name__ == "__main__":
    engine = FAQEngine()
    for sample in [
        "What is PayPilot?",
        "How does it save transactions safely?",
        "Can you book a flight to Paris?",
    ]:
        res = engine.query(sample)
        print(f"[{res['status']}] ({res['confidence']:.2f}) {sample} -> {res['matched_question']}")
