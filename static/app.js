(() => {
  const form = document.getElementById("faq-form");
  const input = document.getElementById("query-input");
  const submitBtn = document.getElementById("submit-btn");
  const ledgerStream = document.getElementById("ledger-stream");
  const emptyState = document.getElementById("empty-state");
  const entryCounter = document.getElementById("entry-counter");
  const themeToggle = document.getElementById("theme-toggle");
  const themeLabel = document.getElementById("theme-label");
  const clearBtn = document.getElementById("clear-ledger-btn");
  const starterButtons = document.querySelectorAll(".starter-chips .chip-btn");

  let entryIndex = 0;

  function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    const isDark = theme === "dark";
    themeToggle.setAttribute("aria-pressed", String(isDark));
    themeLabel.textContent = isDark ? "Light" : "Dark";
    try {
      localStorage.setItem("paypilot-theme", theme);
    } catch (_) {
      // Ignore storage errors in restricted contexts
    }
  }

  function initTheme() {
    let saved = null;
    try {
      saved = localStorage.getItem("paypilot-theme");
    } catch (_) {
      saved = null;
    }
    if (saved === "dark" || saved === "light") {
      applyTheme(saved);
      return;
    }
    const prefersDark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
    applyTheme(prefersDark ? "dark" : "light");
  }

  function formatTime(date) {
    return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" });
  }

  function updateCounter() {
    entryCounter.textContent = `${entryIndex} ${entryIndex === 1 ? "entry" : "entries"}`;
    emptyState.hidden = entryIndex > 0;
  }

  function createAuditItem(label, value) {
    const wrap = document.createElement("div");
    const lbl = document.createElement("span");
    lbl.className = "audit-item-label";
    lbl.textContent = label;
    const val = document.createElement("span");
    val.className = "audit-item-val";
    val.textContent = value;
    wrap.append(lbl, val);
    return wrap;
  }

  function appendLedgerRow(questionText, data) {
    entryIndex += 1;
    updateCounter();

    const isLow = !data.matched;
    const li = document.createElement("li");
    li.className = `ledger-row${isLow ? " is-low" : ""}`;

    const meta = document.createElement("div");
    meta.className = "row-meta";

    const idGroup = document.createElement("div");
    idGroup.className = "row-id-group";
    const numSpan = document.createElement("span");
    numSpan.className = "row-num";
    numSpan.textContent = `#${String(entryIndex).padStart(3, "0")}`;
    const timeSpan = document.createElement("span");
    timeSpan.textContent = formatTime(new Date());
    const catSpan = document.createElement("span");
    catSpan.textContent = data.category || "General";
    idGroup.append(numSpan, timeSpan, catSpan);

    const pill = document.createElement("span");
    pill.className = `confidence-pill${isLow ? " is-low" : ""}`;
    const pct = Math.round((data.confidence || 0) * 100);
    const pillText = document.createElement("span");
    pillText.textContent = isLow ? `Low Confidence · ${pct}%` : `Matched · ${pct}%`;
    const cue = document.createElement("span");
    cue.className = "inspect-cue";
    cue.textContent = "Inspect match";
    pill.append(pillText, cue);

    meta.append(idGroup, pill);

    const qHeading = document.createElement("h3");
    qHeading.className = "row-question";
    qHeading.textContent = questionText;

    const ans = document.createElement("p");
    ans.className = "row-answer";
    ans.textContent = data.answer;

    li.append(meta, qHeading, ans);

    if (isLow && Array.isArray(data.suggestions) && data.suggestions.length > 0) {
      const dym = document.createElement("div");
      dym.className = "did-you-mean";
      const dymLabel = document.createElement("span");
      dymLabel.className = "did-you-mean-label";
      dymLabel.textContent = "Did you mean one of these PayPilot FAQs?";
      const dymList = document.createElement("div");
      dymList.className = "did-you-mean-list";

      data.suggestions.forEach((sug) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "chip-btn";
        btn.textContent = sug.question;
        btn.addEventListener("click", () => submitQuery(sug.question));
        dymList.appendChild(btn);
      });

      dym.append(dymLabel, dymList);
      li.appendChild(dym);
    }

    const details = document.createElement("details");
    details.className = "audit-details";
    const summary = document.createElement("summary");
    summary.className = "audit-toggle";
    summary.textContent = "Audit Trace (matched FAQ & score)";

    const body = document.createElement("div");
    body.className = "audit-body";
    body.append(
      createAuditItem("Matched FAQ", data.matched_question || "None above threshold"),
      createAuditItem("Confidence", `${(data.confidence || 0).toFixed(4)} (threshold ${(data.threshold || 0.34).toFixed(2)})`),
      createAuditItem("Cosine / Boost", `${(data.cosine_similarity || 0).toFixed(4)} / +${(data.keyword_boost || 0).toFixed(4)}`),
      createAuditItem("NLTK Tokens", data.preprocessed || "—")
    );

    details.append(summary, body);
    li.appendChild(details);

    ledgerStream.prepend(li);
  }

  async function submitQuery(rawText) {
    const trimmed = (rawText || "").trim();
    if (!trimmed) {
      appendLedgerRow("(empty inquiry)", {
        matched: false,
        category: "Validation",
        confidence: 0,
        threshold: 0.28,
        answer: "Please enter a question about PayPilot or select a Quick Inquiry chip above.",
        suggestions: Array.from(starterButtons)
          .slice(0, 3)
          .map((btn) => ({ question: btn.dataset.question })),
      });
      input.focus();
      return;
    }

    submitBtn.disabled = true;
    try {
      const res = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: trimmed }),
      });
      const data = await res.json();
      appendLedgerRow(trimmed, data);
      input.value = "";
    } catch (_) {
      appendLedgerRow(trimmed, {
        matched: false,
        category: "Connection",
        confidence: 0,
        threshold: 0.28,
        answer: "Unable to reach the local Flask server. Ensure app.py is running.",
        suggestions: [],
      });
    } finally {
      submitBtn.disabled = false;
      input.focus();
    }
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    submitQuery(input.value);
  });

  starterButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      submitQuery(btn.dataset.question);
    });
  });

  themeToggle.addEventListener("click", () => {
    const current = document.documentElement.getAttribute("data-theme") || "light";
    applyTheme(current === "light" ? "dark" : "light");
  });

  clearBtn.addEventListener("click", () => {
    ledgerStream.innerHTML = "";
    entryIndex = 0;
    updateCounter();
    input.focus();
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "/" && document.activeElement !== input) {
      event.preventDefault();
      input.focus();
    } else if (event.key === "Escape" && document.activeElement === input) {
      input.value = "";
    } else if (event.altKey && event.key.toLowerCase() === "t") {
      event.preventDefault();
      themeToggle.click();
    }
  });

  initTheme();
  updateCounter();
})();
