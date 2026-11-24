# LLM Research Agent

> A multi-step AI research agent that demonstrates real-world **caching and cost savings** in an agentic workflow — powered by [Prune](https://withprune.com).

![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Prune](https://img.shields.io/badge/proxy-Prune-black)

---

## What it does

Given a research topic, the agent runs a 3-step pipeline:

```
Topic → [ Plan ] → [ Answer × 4 ] → [ Synthesize ] → Report
```

Each step makes LLM calls through **Prune**, which caches repeated requests at the proxy layer. The synthesis step runs twice to demonstrate exact-match caching — no code changes needed, Prune handles it transparently.

---

## Demo output

```
──────────────────────────────────────────────────────
  Research Agent — via Prune
  Topic : the future of AI agents in software development
  Model : gemini-2.5-flash
──────────────────────────────────────────────────────
  📋 Planning sub-questions…
     ✅ CACHE HIT (exact) — 50 tokens saved

  💡 Answering sub-questions…

  [1/4] How are AI agents currently transforming coding workflows…
     ✅ CACHE HIT (exact) — 41 tokens saved
  [2/4] What are the key technical and security challenges…
     ✅ CACHE HIT (exact) — 48 tokens saved
  [3/4] How will the role of human software developers evolve…
     ✅ CACHE HIT (exact) — 44 tokens saved
  [4/4] What economic and organizational impacts will widespread…
     ✅ CACHE HIT (exact) — 47 tokens saved

  📝 Synthesizing report (run 1 — first synthesis)…
     ⬜ cache miss
  📝 Synthesizing report (run 2 — repeat (should cache))…
     ✅ CACHE HIT (exact) — 300 tokens saved

══════════════════════════════════════════════════════
  PRUNE SAVINGS DASHBOARD
══════════════════════════════════════════════════════
  Total LLM calls : 7
  Cache hits      : 6  (86%)
  Tokens saved    : 530
  Cost saved      : $0.000040
══════════════════════════════════════════════════════
```

**86% cache hit rate** across 7 LLM calls — without touching the agent logic.

---

## Why this matters

Agents make many LLM calls: planning, sub-tasks, retries, reflection loops. When similar context appears across calls, Prune intercepts the repeat at the proxy layer and returns a signed cached response instantly.

This demo runs the synthesis step twice with identical input to surface the cache hit live. In a real production agent — a ReAct loop, a multi-agent pipeline, a code review bot — cache hits compound across dozens of calls, cutting latency and cost without changing a single line of agent logic.

---

## Setup

**Prerequisites:** A [Prune account](https://app.withprune.com/signup) with a provider vaulted (this demo uses Google Gemini).

```bash
git clone https://github.com/hitesh-ctrl/llm-research-agent
cd llm-research-agent
pip install -r requirements.txt
cp .env.example .env
# Edit .env: set PRUNE_API_KEY
```

Your `.env`:
```
PRUNE_API_KEY=prune_...
MODEL=gemini-2.5-flash
```

---

## Run

```bash
python3 agent.py "the future of AI agents in software development"
python3 agent.py "how transformer attention mechanisms work"
python3 agent.py   # uses a default topic
```

---

## Observations on Prune (built during this demo)

| # | Finding |
|---|---------|
| 1 | **Dashboard ↔ SDK gap** — Vault page says "No SDK wrapper yet" for several providers, but `prune-sdk` ships fully working clients for Groq, Gemini, Anthropic and more. New users following the dashboard assume they need raw HTTP. |
| 2 | **Under-development providers aren't visible in onboarding** — Groq, DeepSeek, Mistral etc. are only discoverable by digging into the Vault page. No indication in the guided flow. |
| 3 | **`last_prune_metadata` is stateful on the client** — concurrent async calls would race on this field. A per-response metadata return would be safer for production agents. |
| 4 | **Stale model slugs in quickstart** — `gemini-2.0-flash-lite` was already deprecated; OpenRouter `:free` tier removed. Worth a periodic check to keep the quickstart runnable out of the box. |
| 5 | **Groq proxy returns connection resets** — listed as "under development" but no ETA or fallback suggestion in the error. |

---

## Author

Built by [Hitesh Venugopalan](https://github.com/hitesh-ctrl) as a Prune product exploration.
