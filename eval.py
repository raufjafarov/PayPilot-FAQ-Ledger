"""Evaluation and threshold-tuning script for the PayPilot FAQ Chatbot."""

from __future__ import annotations

from nlp_engine import FAQEngine

# 3 paraphrased queries per FAQ (faq-01 .. faq-38) = 114 in-scope queries
IN_SCOPE_CASES: list[tuple[str, str]] = [
    # faq-01: What is PayPilot?
    ("Tell me about PayPilot", "faq-01"),
    ("What does the PayPilot app do?", "faq-01"),
    ("Give me an overview of PayPilot", "faq-01"),
    # faq-02: Which market is PayPilot built for?
    ("What country is PayPilot made for?", "faq-02"),
    ("Which region does PayPilot target?", "faq-02"),
    ("Is PayPilot built for the Azerbaijan market?", "faq-02"),
    # faq-03: What mobile framework does PayPilot use?
    ("Which mobile framework powers PayPilot?", "faq-03"),
    ("Is PayPilot built with React Native?", "faq-03"),
    ("What UI framework does the PayPilot mobile app use?", "faq-03"),
    # faq-04: What programming language is PayPilot written in?
    ("Which coding language is PayPilot built in?", "faq-04"),
    ("Does PayPilot use TypeScript?", "faq-04"),
    ("What programming language powers the PayPilot codebase?", "faq-04"),
    # faq-05: What backend and database platform powers PayPilot?
    ("What database does PayPilot use?", "faq-05"),
    ("Which backend platform runs PayPilot?", "faq-05"),
    ("What db and backend storage does PayPilot rely on?", "faq-05"),
    # faq-06: Which AI model powers PayPilot?
    ("What AI model does PayPilot run on?", "faq-06"),
    ("Does PayPilot use Google Gemini?", "faq-06"),
    ("Which LLM powers PayPilot's intelligence?", "faq-06"),
    # faq-07: How can users interact with PayPilot?
    ("How do I interact with PayPilot?", "faq-07"),
    ("What ways can users use PayPilot?", "faq-07"),
    ("How do users give input to PayPilot?", "faq-07"),
    # faq-08: Does PayPilot support voice commands?
    ("Can I speak voice commands to PayPilot?", "faq-08"),
    ("Does PayPilot have microphone voice input?", "faq-08"),
    ("Is speech command supported in PayPilot?", "faq-08"),
    # faq-09: Can I type text commands instead of using voice?
    ("Can I type text queries in PayPilot?", "faq-09"),
    ("Does PayPilot allow keyboard text commands?", "faq-09"),
    ("Is written chat input supported instead of voice?", "faq-09"),
    # faq-10: What card-related help does PayPilot provide?
    ("How does PayPilot help with payment cards?", "faq-10"),
    ("Does PayPilot give card recommendations?", "faq-10"),
    ("Can PayPilot suggest which payment card to use?", "faq-10"),
    # faq-11: How does PayPilot help with cashback?
    ("Does PayPilot recommend cashback rewards?", "faq-11"),
    ("How can PayPilot help me get better cashback?", "faq-11"),
    ("What cashback bonus help does PayPilot offer?", "faq-11"),
    # faq-12: Can PayPilot recommend both cards and cashback together?
    ("Does PayPilot optimize card and cashback together?", "faq-12"),
    ("Can PayPilot compare cards for the best cashback?", "faq-12"),
    ("Is card and cashback recommendation combined in PayPilot?", "faq-12"),
    # faq-13: How are transactions recorded in PayPilot?
    ("How does PayPilot save transaction entries?", "faq-13"),
    ("In what way are transactions logged in PayPilot?", "faq-13"),
    ("How does PayPilot record a financial transaction?", "faq-13"),
    # faq-14: Why does PayPilot use Supabase RPC for transactions?
    ("Why did PayPilot choose Supabase RPC for logging?", "faq-14"),
    ("What is the reason for using Supabase RPC for transactions?", "faq-14"),
    ("Why does PayPilot rely on database RPC functions?", "faq-14"),
    # faq-15: What does atomic transaction logging mean in PayPilot?
    ("Explain atomic transaction logging in PayPilot", "faq-15"),
    ("What does atomicity mean for PayPilot transaction logs?", "faq-15"),
    ("How do atomic writes prevent partial writes in PayPilot?", "faq-15"),
    # faq-16: What analytics view does PayPilot offer?
    ("What kind of analytics view is in PayPilot?", "faq-16"),
    ("Does PayPilot provide financial reports or analytics?", "faq-16"),
    ("Where is the analytics overview in PayPilot?", "faq-16"),
    # faq-17: What is the Insights dashboard used for?
    ("What can I do on the Insights dashboard?", "faq-17"),
    ("What is the purpose of PayPilot's Insights dashboard?", "faq-17"),
    ("How does the Insights dashboard show spending summaries?", "faq-17"),
    # faq-18: Is PayPilot a mobile app or a desktop website?
    ("Is PayPilot a phone app or a website?", "faq-18"),
    ("What platform type is PayPilot, mobile or desktop?", "faq-18"),
    ("Is PayPilot built as a mobile app?", "faq-18"),
    # faq-19: Can PayPilot run on iOS and Android?
    ("Does PayPilot work on both iPhone and Android?", "faq-19"),
    ("Is PayPilot cross platform for iOS and Android?", "faq-19"),
    ("Can I run PayPilot on Android and iOS smartphones?", "faq-19"),
    # faq-20: Why is TypeScript used in PayPilot?
    ("What are the benefits of TypeScript in PayPilot?", "faq-20"),
    ("Why did the developer pick TypeScript for PayPilot?", "faq-20"),
    ("How does static type safety help PayPilot?", "faq-20"),
    # faq-21: What role does Gemini play in PayPilot?
    ("How does Gemini work inside PayPilot?", "faq-21"),
    ("What is Gemini's role in the PayPilot assistant?", "faq-21"),
    ("What does the Gemini AI engine handle in PayPilot?", "faq-21"),
    # faq-22: What role does Supabase play in PayPilot?
    ("What is Supabase's role in PayPilot?", "faq-22"),
    ("How does the Supabase data layer support PayPilot?", "faq-22"),
    ("What does Supabase handle in PayPilot's backend?", "faq-22"),
    # faq-23: Who is PayPilot designed for?
    ("Who are the target users of PayPilot?", "faq-23"),
    ("Who is PayPilot built for?", "faq-23"),
    ("Which customers is PayPilot meant for?", "faq-23"),
    # faq-24: Can I use PayPilot quietly without speaking?
    ("Can I use PayPilot silently without voice?", "faq-24"),
    ("Is it possible to run PayPilot quietly with text only?", "faq-24"),
    ("Can I operate PayPilot without speaking aloud?", "faq-24"),
    # faq-25: How does PayPilot keep transaction logs reliable?
    ("How does PayPilot ensure reliable transaction logs?", "faq-25"),
    ("What keeps PayPilot's transaction log integrity safe?", "faq-25"),
    ("How are transaction logs kept consistent in PayPilot?", "faq-25"),
    # faq-26: Can PayPilot help me choose a card before paying?
    ("Can PayPilot pick a card for me at checkout?", "faq-26"),
    ("Before paying, can PayPilot help select a card?", "faq-26"),
    ("Does PayPilot advise which card to pay with before checkout?", "faq-26"),
    # faq-27: What is the full technology stack of PayPilot?
    ("List the full tech stack of PayPilot", "faq-27"),
    ("What technologies and architecture make up PayPilot?", "faq-27"),
    ("Tell me all components in PayPilot's technology stack", "faq-27"),
    # faq-28: Is Expo used in PayPilot?
    ("Does PayPilot use the Expo SDK?", "faq-28"),
    ("Is the Expo framework part of PayPilot?", "faq-28"),
    ("Was PayPilot created with React Native Expo?", "faq-28"),
    # faq-29: Does PayPilot have a dashboard?
    ("Is there a dashboard screen in PayPilot?", "faq-29"),
    ("Does PayPilot include a visual dashboard panel?", "faq-29"),
    ("Can I open a dashboard in PayPilot?", "faq-29"),
    # faq-30: What are the main features of PayPilot?
    ("What are PayPilot's key capabilities?", "faq-30"),
    ("List the main features and highlights of PayPilot", "faq-30"),
    ("What can PayPilot do?", "faq-30"),
    # faq-31: Does PayPilot support atomic database transactions?
    ("Are database transactions atomic in PayPilot?", "faq-31"),
    ("Does PayPilot execute ACID atomic database RPC calls?", "faq-31"),
    ("Is atomic database transaction support built into PayPilot?", "faq-31"),
    # faq-32: Are both voice and text inputs available in PayPilot?
    ("Does PayPilot offer dual voice and text input?", "faq-32"),
    ("Are both speech and text modalities available?", "faq-32"),
    ("Can users switch between voice and text commands?", "faq-32"),
    # faq-33: How does PayPilot combine AI and personal finance?
    ("How does PayPilot merge AI with personal finance?", "faq-33"),
    ("How does PayPilot work as a smart AI finance assistant?", "faq-33"),
    ("In what way does PayPilot combine Gemini AI and finance?", "faq-33"),
    # faq-34: Does PayPilot provide cashback optimization?
    ("Can PayPilot maximize my cashback earnings?", "faq-34"),
    ("Does PayPilot offer cashback optimization?", "faq-34"),
    ("How do I earn the best cashback with PayPilot?", "faq-34"),
    # faq-35: Where are PayPilot transaction logs stored?
    ("Where does PayPilot store transaction history?", "faq-35"),
    ("Where are financial transaction logs saved?", "faq-35"),
    ("In which database are PayPilot logs stored?", "faq-35"),
    # faq-36: Can I review my financial activity in PayPilot?
    ("How can I check my spending activity in PayPilot?", "faq-36"),
    ("Can I review my financial overview in PayPilot?", "faq-36"),
    ("Where do I review my past financial activity?", "faq-36"),
    # faq-37: Is PayPilot tailored to local Azerbaijani users?
    ("Is PayPilot localized for Baku and Azerbaijani users?", "faq-37"),
    ("Is PayPilot tailored to local needs in Azerbaijan?", "faq-37"),
    ("Does PayPilot focus on local Azerbaijani users?", "faq-37"),
    # faq-38: How does this FAQ chatbot answer questions about PayPilot?
    ("How does this offline FAQ chatbot work?", "faq-38"),
    ("Does this chatbot use NLTK and TF-IDF cosine similarity?", "faq-38"),
    ("Explain how this FAQ chatbot matches PayPilot questions", "faq-38"),
]

OUT_OF_SCOPE_CASES: list[str] = [
    "Book a flight ticket from Baku to Istanbul tomorrow",
    "What is the weather forecast in London right now?",
    "Write a Python quicksort algorithm for integers",
    "Who won the FIFA World Cup in 2022?",
    "Give me a recipe for chocolate chip cookies",
    "How do I fix a leaking kitchen faucet?",
    "What is the capital city of Japan?",
    "Recommend a sci-fi movie on Netflix tonight",
    "Translate good morning into Spanish",
    "Calculate the derivative of x squared plus 3x",
]


def evaluate(engine: FAQEngine, threshold: float) -> dict[str, float]:
    top1_hits = 0
    top3_hits = 0
    matched_in_scope = 0

    for query_text, expected_id in IN_SCOPE_CASES:
        res = engine.query(query_text, threshold=threshold)
        ranked_ids = [item["id"] for item in res.get("suggestions", [])]
        if res["matched"] and res["matched_id"] == expected_id:
            top1_hits += 1
        if res["matched"]:
            matched_in_scope += 1
        if expected_id in ranked_ids:
            top3_hits += 1

    oos_rejected = 0
    for oos_query in OUT_OF_SCOPE_CASES:
        res = engine.query(oos_query, threshold=threshold)
        if not res["matched"]:
            oos_rejected += 1

    n_in = len(IN_SCOPE_CASES)
    n_oos = len(OUT_OF_SCOPE_CASES)
    return {
        "threshold": threshold,
        "top1_accuracy": top1_hits / n_in,
        "top3_accuracy": top3_hits / n_in,
        "in_scope_match_rate": matched_in_scope / n_in,
        "oos_rejection_rate": oos_rejected / n_oos,
        "top1_hits": top1_hits,
        "top3_hits": top3_hits,
        "oos_rejected": oos_rejected,
    }


def main() -> None:
    engine = FAQEngine()
    print(f"Loaded {len(engine.faqs)} FAQs | {len(IN_SCOPE_CASES)} in-scope | {len(OUT_OF_SCOPE_CASES)} out-of-scope\n")
    print("Threshold sweep:")
    for t in [0.20, 0.24, 0.28, 0.30, 0.34, 0.38]:
        metrics = evaluate(engine, t)
        print(
            f"  t={t:.2f} | Top-1={metrics['top1_accuracy']*100:5.1f}% ({metrics['top1_hits']}/{len(IN_SCOPE_CASES)}) "
            f"| Top-3={metrics['top3_accuracy']*100:5.1f}% "
            f"| OOS-Reject={metrics['oos_rejection_rate']*100:5.1f}% ({metrics['oos_rejected']}/{len(OUT_OF_SCOPE_CASES)})"
        )


if __name__ == "__main__":
    main()
