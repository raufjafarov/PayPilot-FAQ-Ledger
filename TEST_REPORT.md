# TEST_REPORT.md — PayPilot FAQ Chatbot

## 1. Automated Unit & API Tests (`pytest`)
Command: `.\.venv\Scripts\python.exe -m pytest -v`
Result: **7 passed in 3.96s** (`tests/test_chatbot.py`):
- `test_preprocess_cleans_and_lemmatizes`: PASSED
- `test_exact_and_paraphrased_matching`: PASSED
- `test_keyword_boost_improves_paraphrase`: PASSED
- `test_threshold_rejects_out_of_scope_with_suggestions`: PASSED
- `test_empty_and_punctuation_queries`: PASSED
- `test_api_health_and_faqs`: PASSED
- `test_api_chat_endpoint`: PASSED

## 2. Offline NLP Evaluation (`eval.py`)
Dataset: 38 PayPilot FAQs, 114 paraphrased in-scope queries (3 per FAQ), 10 out-of-scope queries.
Threshold sweep:
- `t=0.20`: Top-1 `92.1%` (105/114), Top-3 `98.2%`, OOS-Reject `70.0%` (7/10)
- `t=0.28`: Top-1 `92.1%` (105/114), Top-3 `98.2%`, OOS-Reject `80.0%` (8/10)
- **`t=0.34` (selected `DEFAULT_THRESHOLD`)**: **Top-1 `91.2%` (104/114)**, **Top-3 `98.2%`**, **OOS-Reject `90.0%` (9/10)**

## 3. Browser UI Verification (`http://127.0.0.1:5050/`)
Verified via browser subagent:
- **Chat flow & Audit Trace**: Clicked `"What is PayPilot?"` -> stamped `#001` (`Matched · 39%`), expanded `<details>` Audit Trace showing matched FAQ, confidence `0.3870`, cosine `0.1570`, boost `+0.2300`, NLTK token `paypilot`.
- **Low-confidence fallback**: Submitted `"Can you book a flight to Paris?"` -> stamped `#002` (`Low Confidence · 9%`) with 3 `"Did you mean"` chips; clicked `"Which market is PayPilot built for?"` -> stamped `#003` (`Matched · 67%`).
- **Themes & Mobile (`390x844`)**: Light and Dark modes verified; mobile viewport had zero horizontal overflow (`375.6px <= 390px`) and `44px+` interactive targets. Host-exported screenshot saved at `screenshots/mobile-dark.png`.
- **Console / Network**: 0 console errors, 0 failed network requests.

## 4. CodeAlpha PDF Compliance Checklist
| Requirement | Status | Evidence |
|---|---|---|
| Collect FAQs related to a topic/product | Done | `data/faqs.json` (38 PayPilot FAQs with keywords) |
| Preprocess text using NLTK or SpaCy | Done | `nlp_engine.py` (`word_tokenize`, stopwords, `WordNetLemmatizer`) |
| Match user questions (cosine similarity / intent) | Done | `nlp_engine.py` (TF-IDF 1–2 grams + cosine similarity + keyword boost) |
| Display best matching answer as chatbot response | Done | `app.py` (`/api/chat`) + `static/app.js` ledger stream |
| Create a chat UI for user interaction | Done | `templates/index.html`, `static/style.css`, `static/app.js` |
| GitHub repo named `CodeAlpha_FAQ_Chatbot` | Pending S9 | Pushing in S9 |
| Demo video & LinkedIn post tagging `@CodeAlpha` | Scripted | `DEMO_SCRIPT.md` & `LINKEDIN_POST.md` ready for user recording/posting |

## 5. Honest Limitations
- The browser verification tool does not support video recording, so screenshots were captured instead; `DEMO_SCRIPT.md` is provided for recording the 60-second LinkedIn video.
- 1 of 10 out-of-scope queries still crossed `0.34` (`90.0%` OOS rejection), and 10 of 114 paraphrases ranked a closely related PayPilot FAQ #1 instead of the exact target FAQ (`91.2%` Top-1, `98.2%` Top-3).
