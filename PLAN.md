# PLAN.md — PayPilot FAQ Chatbot

## 8-Line Design Concept (PayPilot Ledger Desk)
1. **Visual Idea**: Editorial banking ledger & receipt-tape workspace (numbered Q&A entries on a hairline timeline, not a bubble chat clone).
2. **Light Palette**: `#F6F4EF` bg, `#FFFFFF` sheet, `#E6E1D6` rule, `#111613` ink, `#5A625B` muted, `#0F6B4E` emerald, `#B45309` amber.
3. **Dark Palette**: `#0C100E` bg, `#141A17` sheet, `#242E29` rule, `#EDEAE2` ivory, `#9AA39C` ash, `#2EC492` emerald, `#F59E0B` amber.
4. **Fonts**: Self-hosted `Fraunces` (editorial headings) + `Plus Jakarta Sans` (body) + `JetBrains Mono` (confidence/IDs) in `static/fonts/`.
5. **Interaction Model**: Command-bar inquiry + live ledger stream; `/` focuses input, `Esc` clears, starter chips & "Did you mean" chips stamp new rows.
6. **Transitions**: (a) Ledger row slide-up `220ms`, (b) Audit Trace accordion reveal `180ms`, (c) Theme crossfade `180ms` (zeroed in `prefers-reduced-motion`).
7. **Hover Behaviours**: (a) Chips shift + emerald left bar, (b) Ledger row activates left rule accent, (c) Confidence pill reveals "Inspect match" cue.
8. **Accessibility**: `>=44px` interactive targets, WCAG AA contrast, `aria-live="polite"` ledger, full keyboard focus rings.

## Steps & Acceptance Checks
- **S1**: Workspace setup, `AGENTS.md`, `PLAN.md`, `STATE.md`, design concept. (Done when files exist).
- **S2**: `data/faqs.json` with 38 PayPilot FAQs (question, answer, keywords, category). (Done when JSON valid, 35-40 entries, grounded facts).
- **S3**: `nlp_engine.py` + `app.py` (NLTK tokenize/clean/lemmatize, TF-IDF 1-2 grams, keyword boost, threshold, top-3 fallback, `/api/chat`, `/api/faqs`).
- **S4**: `templates/index.html`, `static/style.css`, `static/app.js`, self-hosted fonts; matches Ledger Desk concept.
- **S5**: `eval.py` (3+ paraphrases/FAQ + 10 out-of-scope); tune until top-1 >= 90% & OOS >= 90%.
- **S6**: `tests/test_chatbot.py` (pytest for preprocessing, matching, threshold, API).
- **S7**: Browser agent verification: chat flow, light/dark/mobile screenshots, screen recording.
- **S8**: `README.md`, `TEST_REPORT.md`, `DEMO_SCRIPT.md`, `LINKEDIN_POST.md`.
- **S9**: Git init, meaningful commits, push to GitHub repo `CodeAlpha_FAQ_Chatbot`.
