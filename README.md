# PayPilot FAQ Chatbot

**Offline-first NLP FAQ assistant for PayPilot, built with Flask, NLTK, and scikit-learn TF-IDF cosine similarity.**

![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1-000000?logo=flask&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.10-F7931E?logo=scikit-learn&logoColor=white)
![NLTK](https://img.shields.io/badge/NLTK-3.10-154F3C)
![License](https://img.shields.io/badge/License-MIT-green)

## Overview
PayPilot FAQ Chatbot answers user questions about **PayPilot** (an AI finance assistant app for the Azerbaijani market built with React Native Expo, TypeScript, Supabase, and Gemini) completely offline—with zero external API keys or paid LLM calls. It pairs NLTK text preprocessing and TF-IDF cosine similarity with a lightweight keyword boost, a tuned confidence threshold, and an editorial Ledger Desk web UI.

## Key Features
- 📚 **38 Grounded PayPilot FAQs**: Covers Overview, Tech Stack, Voice/Text Commands, Cards & Cashback, Supabase RPC Atomic Transactions, Insights Dashboard, and Chatbot internals (`data/faqs.json`).
- 🧠 **Offline NLTK + TF-IDF Engine**: Tokenizes, filters non-intent stopwords, lemmatizes with WordNet, and ranks 1–2 gram TF-IDF vectors using cosine similarity plus a bounded keyword/intent boost (`nlp_engine.py`).
- 🎯 **Tuned Confidence Threshold (`0.34`)**: Achieves **91.2% Top-1 accuracy**, **98.2% Top-3 accuracy**, and **90.0% out-of-scope rejection** across 124 evaluation queries (`eval.py`).
- 💡 **Low-Confidence "Did You Mean" Chips**: Gracefully rejects out-of-scope or ambiguous queries and surfaces the top-3 closest PayPilot FAQ suggestions.
- 🔍 **PayPilot Ledger Desk UI**: Editorial banking-ledger interface with self-hosted fonts (`Fraunces`, `Plus Jakarta Sans`, `JetBrains Mono`), Light/Dark themes, `44px+` touch targets, keyboard shortcuts (`/`, `Esc`, `Alt+T`), and an expandable **Audit Trace** showing matched FAQ, confidence, cosine/boost breakdown, and NLTK tokens.

## Architecture
The Flask backend (`app.py`) serves the single-page Ledger Desk UI and exposes `/api/chat`, `/api/faqs`, and `/api/health`. Incoming queries are preprocessed by `FAQEngine` (`nlp_engine.py`), vectorized against the 38-FAQ index, boosted by keyword/phrase overlap, and routed either to a matched response or a top-3 suggestion fallback.

```mermaid
flowchart LR
    U[User Inquiry or Chip] --> UI[PayPilot Ledger Desk UI]
    UI -->|POST /api/chat| API[Flask Server app.py]
    API --> PRE[NLTK Preprocess: Tokenize + Stopwords + WordNet Lemmatizer]
    PRE --> VEC[TF-IDF 1-2 Grams + Cosine Similarity]
    VEC --> BOOST[Keyword & Phrase Intent Boost]
    BOOST --> GATE{Confidence >= 0.34?}
    GATE -->|Yes| MATCH[Matched Answer + Audit Trace]
    GATE -->|No| FALLBACK[Low-Confidence Fallback + Top-3 Did You Mean Chips]
    MATCH --> UI
    FALLBACK --> UI
```

## Tech Stack
| Layer | Technology | Purpose |
|---|---|---|
| Backend | Python 3.14, Flask | HTTP server, template rendering, JSON API (`/api/chat`, `/api/faqs`, `/api/health`) |
| NLP & ML | NLTK (`punkt`, `wordnet`, `stopwords`), scikit-learn (`TfidfVectorizer`, `cosine_similarity`) | Text preprocessing, 1–2 gram TF-IDF indexing, similarity scoring |
| Frontend | HTML5, CSS3, Vanilla JS | PayPilot Ledger Desk UI, theme toggle, keyboard navigation, Audit Trace |
| Typography | Self-hosted `Fraunces`, `Plus Jakarta Sans`, `JetBrains Mono` | Offline editorial & tabular-numeral typography |
| Testing & Eval | `pytest`, custom `eval.py` | Unit/API test suite (7 tests) & 124-query accuracy/OOS evaluation |

## Project Structure
```text
CodeAlpha_FAQ_Chatbot/
├── app.py                  # Flask web server and REST API endpoints
├── nlp_engine.py           # Offline NLTK preprocessing, TF-IDF cosine similarity & keyword boost
├── eval.py                 # 124-query evaluation script (114 paraphrases + 10 out-of-scope)
├── requirements.txt        # Python dependencies (Flask, NLTK, scikit-learn, pytest)
├── data/
│   └── faqs.json           # 38 PayPilot FAQ entries with categories and keyword lists
├── templates/
│   └── index.html          # PayPilot Ledger Desk HTML template
├── static/
│   ├── style.css           # Light/Dark theme styles, transitions, accessible 44px+ targets
│   ├── app.js              # Ledger stream logic, theme toggle, keyboard shortcuts
│   └── fonts/              # Self-hosted .woff2 fonts for offline rendering
├── tests/
│   └── test_chatbot.py     # Pytest suite for preprocessing, matching, threshold, and API
├── screenshots/
│   └── mobile-dark.png     # Verified mobile dark-mode UI screenshot
├── TEST_REPORT.md          # Evaluation metrics, pytest results, and CodeAlpha checklist
├── DEMO_SCRIPT.md          # 60-second walkthrough script
└── LINKEDIN_POST.md        # LinkedIn post draft
```

## Installation & Usage
### Prerequisites
- Python 3.11+ (tested on Python 3.14.1)

### Setup
```powershell
cd CodeAlpha_FAQ_Chatbot
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
If NLTK corpora are not yet cached locally, download them once:
```powershell
python -c "import nltk; [nltk.download(p, download_dir='nltk_data') for p in ['punkt', 'punkt_tab', 'wordnet', 'stopwords', 'omw-1.4']]"
```

### Run the Chatbot
```powershell
python app.py
```
Open `http://127.0.0.1:5050/` in your browser.

### Example Queries
- **Matched**: `"What is PayPilot?"`, `"How does PayPilot help with cashback?"`, `"How are transactions recorded in PayPilot?"`
- **Out-of-scope (triggers top-3 Did You Mean chips)**: `"Can you book a flight to Paris?"`

### Run Evaluation & Tests
```powershell
python eval.py
pytest -v
```

## Configuration Notes
- `PORT` (optional): Port for the Flask development server in `app.py` (defaults to `5050`).
- `NLTK_ALLOW_PROXIED_URLOPEN` (optional): Set to `1` only if downloading NLTK corpora behind a trusted proxy.
- No API keys or `.env` secrets are required; the chatbot runs 100% offline.

---

Part of the **CodeAlpha AI Internship (Task 2: Chatbot for FAQs)** — Author: **Rauf Jafarov**
