# PayPilot FAQ Chatbot (`CodeAlpha_FAQ_Chatbot`)

An offline-first FAQ chatbot for **PayPilot** (an AI finance assistant app for the Azerbaijani market built with React Native Expo, TypeScript, Supabase, and Gemini). Built for **CodeAlpha AI Internship — Task 2 (Chatbot for FAQs)**.

## Features
- **38 Grounded PayPilot FAQs** (`data/faqs.json`) covering Overview, Tech Stack, Commands (voice/text), Cards & Cashback, Transactions (Supabase RPC), Insights Dashboard, and Chatbot internals, each with synonym/keyword lists.
- **Offline NLTK + TF-IDF Engine** (`nlp_engine.py`):
  - Text normalization, punctuation stripping, NLTK `word_tokenize`, stopword filtering (preserving negation/contrast cues), and `WordNetLemmatizer`.
  - 1–2 gram `TfidfVectorizer` + cosine similarity + lightweight keyword/intent boost.
  - Tuned confidence threshold (`0.34`) with top-3 **"Did you mean"** fallback suggestions for low-confidence or out-of-scope queries.
- **PayPilot Ledger Desk UI** (`templates/index.html`, `static/style.css`, `static/app.js`):
  - Editorial banking-ledger layout with self-hosted `Fraunces`, `Plus Jakarta Sans`, and `JetBrains Mono` fonts (100% offline).
  - Light & Dark themes, `>= 44px` touch targets, keyboard shortcuts (`/` focus, `Esc` clear, `Alt+T` theme), `aria-live="polite"` ledger stream, `prefers-reduced-motion` support, starter Quick Inquiries, and collapsible **Audit Trace** details.

## Architecture
```mermaid
flowchart LR
    U[User Inquiry / Chip] --> UI[PayPilot Ledger Desk UI]
    UI -->|POST /api/chat| API[Flask App app.py]
    API --> NLP[NLTK Preprocess: Tokenize + Lemmatize]
    NLP --> TFIDF[TF-IDF 1-2 grams + Cosine Similarity]
    TFIDF --> BOOST[Keyword & Intent Boost]
    BOOST --> THRESH{Score >= 0.34?}
    THRESH -->|Yes| MATCH[Matched Answer + Audit Trace]
    THRESH -->|No| FALLBACK[Graceful Fallback + Top-3 Did You Mean Chips]
    MATCH --> UI
    FALLBACK --> UI
```

## Run Steps
```powershell
cd CodeAlpha_FAQ_Chatbot
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```
Open `http://127.0.0.1:5050/` in your browser.

### Run Evaluation & Tests
```powershell
.\.venv\Scripts\python.exe eval.py
.\.venv\Scripts\python.exe -m pytest -v
```

## Evaluation Results (`eval.py`)
Evaluated on **114 paraphrased in-scope queries** (3 per FAQ across 38 FAQs) + **10 out-of-scope queries** at tuned threshold `t = 0.34`:
- **Top-1 Accuracy**: `91.2%` (`104/114`)
- **Top-3 Accuracy**: `98.2%`
- **Out-of-Scope Rejection Rate**: `90.0%` (`9/10`)
- **Unit & API Tests (`pytest`)**: `7/7` passed.

## Screenshot
![PayPilot FAQ Ledger Mobile Dark](screenshots/mobile-dark.png)

## Limitations
- **Single-turn matching**: Each query is matched independently against the 38-FAQ knowledge base without multi-turn conversational memory.
- **Lexical overlap**: Very short or heavily paraphrased queries with zero shared n-grams/keywords can fall below the `0.34` threshold and trigger the top-3 suggestion chips instead of a direct match.
- **English-only preprocessing**: NLTK stopwords and WordNet lemmatization are configured for English queries.
