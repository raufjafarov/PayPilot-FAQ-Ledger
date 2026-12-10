# 60-Second Demo Video Script — PayPilot FAQ Chatbot

- **0:00–0:10 (Intro)**: "Hi everyone! For Task 2 of my CodeAlpha AI Internship, I built an offline-first FAQ Chatbot for PayPilot — an AI finance assistant app for the Azerbaijani market."
- **0:10–0:25 (Architecture & NLP)**: "Under the hood, it runs locally with Flask, NLTK tokenization and lemmatization, scikit-learn TF-IDF 1–2 gram cosine similarity, and a lightweight keyword boost across 38 PayPilot FAQs — no paid APIs required."
- **0:25–0:42 (Live UI Demo)**: "Here is the PayPilot Ledger Desk UI. Clicking a Quick Inquiry stamps an entry with its confidence score and an expandable Audit Trace showing the matched FAQ and NLTK tokens. When I ask an out-of-scope question like booking a flight, it gracefully rejects it and offers three 'Did you mean' chips."
- **0:42–0:52 (Themes, Eval & Tests)**: "It supports light and dark mode, mobile layouts, and achieves 91.2% Top-1 accuracy and 90% out-of-scope rejection on a 124-query evaluation suite, with all 7 pytest tests passing."
- **0:52–1:00 (Outro)**: "The full source code is on GitHub in `CodeAlpha_FAQ_Chatbot`. Thanks @CodeAlpha for the opportunity!"
