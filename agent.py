"""
Research Agent powered by Prune + Gemini
Demonstrates multi-step agentic calls with live cache/cost tracking.
"""

import os
import re
import sys
import time
from dotenv import load_dotenv

load_dotenv()

PRUNE_KEY = os.getenv("PRUNE_API_KEY", "").strip()
MODEL = os.getenv("MODEL", "gemini-2.0-flash-lite")

if not PRUNE_KEY or not PRUNE_KEY.startswith("prune_"):
    print("ERROR: Set PRUNE_API_KEY=prune_... in your .env file")
    sys.exit(1)

from prune import Gemini
from prune.exceptions import PruneProxyError


# ── LLM call ──────────────────────────────────────────────────────────────────

_client = None

def get_client():
    global _client
    if _client is None:
        _client = Gemini(prune_api_key=PRUNE_KEY)
    return _client


def _extract_text(data):
    try:
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError):
        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError):
            return str(data)


def _extract_tokens(data):
    usage = data.get("usageMetadata", {})
    return (
        usage.get("promptTokenCount", 0),
        usage.get("candidatesTokenCount", 0),
    )


def call_llm(system, user, max_tokens=600):
    client = get_client()
    messages = [
        {"role": "user", "content": f"{system}\n\n{user}"},
    ]
    for attempt in range(3):
        try:
            data = client.generate_content(
                model=MODEL,
                messages=messages,
                max_tokens=max_tokens,
            )
            meta = client.last_prune_metadata or {}
            tokens = _extract_tokens(data)
            return _extract_text(data), meta, tokens
        except PruneProxyError as e:
            code = getattr(e, "status_code", None)
            msg = str(e).lower()

            if code == 402:
                if "free_trial" in msg or "trial" in msg:
                    print("\n  ⛔ FREE TRIAL ENDED")
                    print("     Add a payment method in the Prune dashboard to continue.")
                    print("     → app.withprune.com → Billing\n")
                else:
                    print("\n  ⛔ SPENDING CAP REACHED")
                    print("     Prune blocked this call — the configured budget limit was hit.")
                    print("     This is Prune protecting your wallet in real time.")
                    print("     → Go to Prune dashboard to raise or reset the cap.\n")
                sys.exit(0)

            if code == 403 and ("model" in msg or "not allowed" in msg or "restricted" in msg):
                print(f"\n  🚫 MODEL BLOCKED BY PRUNE")
                print(f"     '{MODEL}' is not in your allowed models list.")
                print(f"     Prune rejected this before the request even reached the provider.")
                print(f"     → Update allowed models in Prune dashboard to continue.\n")
                sys.exit(0)

            if code in (429, 503) and attempt < 2:
                time.sleep(2 ** attempt)
            else:
                raise


# ── Stats helpers ─────────────────────────────────────────────────────────────

# Gemini 2.5 Flash pricing (per 1M tokens)
_INPUT_COST_PER_M  = 0.075
_OUTPUT_COST_PER_M = 0.30


def fresh_stats():
    return {"calls": 0, "hits": 0, "tokens_saved": 0, "cost_saved": 0.0,
            "tokens_in": 0, "tokens_out": 0, "run_cost": 0.0}


def update_stats(stats, meta, tokens=(0, 0)):
    stats["calls"] += 1
    if meta.get("cache_hit"):
        stats["hits"] += 1
    stats["tokens_saved"] += meta.get("tokens_saved", 0)
    stats["cost_saved"] += meta.get("cost_saved_usd", 0.0)
    tin, tout = tokens
    stats["tokens_in"]  += tin
    stats["tokens_out"] += tout
    stats["run_cost"] += (tin * _INPUT_COST_PER_M + tout * _OUTPUT_COST_PER_M) / 1_000_000


def cache_badge(meta):
    if meta.get("cache_hit"):
        t = meta.get("cache_type", "exact")
        saved = meta.get("tokens_saved", 0)
        return f"✅ CACHE HIT ({t}) — {saved} tokens saved"
    return "⬜ cache miss"


# ── Agent steps ───────────────────────────────────────────────────────────────

PLANNER = (
    "You are a research planner. Given a topic, return exactly 4 focused "
    "sub-questions as a numbered list (1. ... 2. ... etc.). Nothing else."
)

RESEARCHER = (
    "You are a concise research assistant. Answer the question in 2-3 sentences. "
    "Be factual and direct."
)

SYNTHESIZER = (
    "You are a technical writer. Synthesize the Q&A pairs below into a "
    "clear 3-paragraph research summary. Use plain prose, no bullet points."
)


def plan_questions(topic, stats):
    print("  📋 Planning sub-questions…")
    text, meta, tokens = call_llm(PLANNER, f"Topic: {topic}")
    update_stats(stats, meta, tokens)
    print(f"     {cache_badge(meta)}")
    questions = []
    for ln in text.splitlines():
        ln = ln.strip()
        if not ln:
            continue
        # Match "1. ...", "1) ...", "1 ..." and strip the prefix
        m = re.match(r"^\d+[\.\)]\s*(.+)", ln)
        if m and m.group(1).strip():
            questions.append(m.group(1).strip())
    return questions[:4]


def answer_questions(questions, stats):
    answers = []
    print("\n  💡 Answering sub-questions…")
    for i, q in enumerate(questions, 1):
        label = q[3:].strip() if len(q) > 2 and q[2] in (".", ")") else q
        print(f"\n  [{i}/{len(questions)}] {label[:70]}")
        text, meta, tokens = call_llm(RESEARCHER, label)
        update_stats(stats, meta, tokens)
        print(f"     {cache_badge(meta)}")
        answers.append((label, text))
        time.sleep(0.3)
    return answers


def synthesize(answers, stats):
    print(f"\n  📝 Synthesizing report…")
    qa_block = "\n\n".join(f"Q: {q}\nA: {a}" for q, a in answers)
    text, meta, tokens = call_llm(SYNTHESIZER, qa_block, max_tokens=800)
    update_stats(stats, meta, tokens)
    print(f"     {cache_badge(meta)}")
    return text


# ── Main ──────────────────────────────────────────────────────────────────────

def run(topic):
    stats = fresh_stats()

    print("\n" + "─" * 54)
    print("  Research Agent — via Prune")
    print(f"  Topic : {topic}")
    print(f"  Model : {MODEL}")
    print("─" * 54)

    questions = plan_questions(topic, stats)
    if not questions:
        print("ERROR: planner returned no questions.")
        sys.exit(1)

    answers = answer_questions(questions, stats)

    report = synthesize(answers, stats)

    print("\n" + "═" * 54)
    print("  REPORT")
    print("═" * 54)
    print(report)

    hit_pct = (stats["hits"] / stats["calls"] * 100) if stats["calls"] else 0
    print("\n" + "═" * 54)
    print("  PRUNE SAVINGS DASHBOARD")
    print("═" * 54)
    print(f"  Total LLM calls : {stats['calls']}")
    print(f"  Tokens used     : {stats['tokens_in']:,} in / {stats['tokens_out']:,} out")
    print(f"  Run cost        : ${stats['run_cost']:.6f}  (est.)")
    print(f"  Cache hits      : {stats['hits']}  ({hit_pct:.0f}%)")
    print(f"  Tokens saved    : {stats['tokens_saved']:,}")
    print(f"  Cost saved      : ${stats['cost_saved']:.6f}")
    print("═" * 54 + "\n")


if __name__ == "__main__":
    topic = " ".join(sys.argv[1:]).strip()
    if not topic:
        topic = "the impact of LLM caching on production AI agent costs"
    run(topic)
