# Prune Research Agent

A multi-step AI research agent that runs through [Prune](https://withprune.com) to demonstrate real-world caching and cost savings in an agentic workflow.

## What it does

1. **Plans** — breaks your topic into 4 focused sub-questions
2. **Researches** — answers each sub-question via LLM
3. **Synthesizes** — produces a 3-paragraph report (runs twice to show caching)
4. **Reports** — prints a Prune savings dashboard: cache hits, tokens saved, cost saved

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

## Setup

```bash
git clone https://github.com/your-username/prune-research-agent
cd prune-research-agent
cp .env.example .env
# Edit .env: set your PRUNE_API_KEY
pip install -r requirements.txt
```

You need a [Prune account](https://app.withprune.com/signup) with OpenRouter vaulted.

## Run

```bash
python agent.py "the future of AI agents in software development"
python agent.py "how transformer attention mechanisms work"
python agent.py  # uses a default topic
```

## Why this matters

Agents make repeated LLM calls — planning, tool calls, retries, reflection loops. Each call with similar context is a cache opportunity. Prune intercepts those at the proxy layer, so **you get savings without changing your agent logic**.

This demo runs the synthesis step twice with identical context to show the cache hit live. In a real agent (ReAct loop, multi-agent pipeline), cache hits compound across dozens of calls.

## Observations / Feedback for Prune

Noted while building this:

- **Dashboard vs SDK inconsistency**: the onboarding dashboard shows "No SDK wrapper yet for this provider" for OpenRouter, but `prune-sdk` ships `from prune import OpenRouter`. Confusing for new users.
- **No streaming support visible in the SDK** — agents often need streaming for UX; worth documenting if supported.
- **`last_prune_metadata` is stateful on the client** — in concurrent agent scenarios (async, threads) this would race. A per-response metadata return would be safer.
- **Free model rate limits** — `meta-llama/llama-3.2-3b-instruct:free` hits 429s quickly. The quickstart should recommend a specific free model that's more stable, or document the retry strategy more clearly.

## Author

Built by Hitesh Venugopalan as a Prune product exploration.
