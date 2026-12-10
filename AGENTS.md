# AGENTS.md — PayPilot FAQ Chatbot (CodeAlpha Task 2)

## Rules
- Keep source in `CodeAlpha_FAQ_Chatbot/`. Do not invent PayPilot features beyond prompt + `data/faqs.json`.
- Offline-first: no API keys, no paid services, all NLP (NLTK + scikit-learn) runs locally.
- Apple HIG + Ledger Desk UI: light/dark mode, 44px+ targets, keyboard & screen-reader support, `prefers-reduced-motion`.
- Edit with small diffs; update `STATE.md` after every step; commit in small meaningful commits.

## Commands
- Python: `.\.venv\Scripts\python.exe`
- Run app: `.\.venv\Scripts\python.exe app.py`
- Run eval: `.\.venv\Scripts\python.exe eval.py`
- Run tests: `.\.venv\Scripts\python.exe -m pytest -v`
