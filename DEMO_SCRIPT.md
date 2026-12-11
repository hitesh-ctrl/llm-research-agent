# Live Demo Script — Prune Campus Ambassador Workshop
## Section 4: Live Demo (15 minutes)

---

### SETUP (before going live)
- Terminal open, in `/prune-research-agent` folder
- Prune dashboard open in a browser tab (Controls / Shield page ready)
- Spending cap set to NO CAP (default)
- All models allowed

---

## PART 1 — The Agent Running Normally (4 min)

**Say:**
> "I've built a simple AI research agent. You give it a topic, it breaks it into questions, answers each one, and writes a report. Sounds simple — but every one of these steps calls an LLM. That's where the cost comes from."

**Type in terminal:**
```
python3 agent.py "career paths in AI for university students"
```

**While it runs, say:**
> "Watch the steps. Planning — that's one LLM call. Each answer — four more calls. The report — one more. That's six API calls just to research a single topic."

**When dashboard appears, point to it and say:**
> "Prune tracked every single call. We can see exactly how many were made, how many tokens were used, and what it cost. This is the visibility Prune gives you — before costs spiral."

---

## PART 2 — Spending Cap (5 min)

**Say:**
> "Now imagine this agent runs hundreds of times a day. Or a student deploys it and forgets about it. Costs can add up fast. Here's how Prune stops that."

**Switch to Prune dashboard. Go to Controls / Shield.**

**Say:**
> "I'm going to set a spending cap right now. I'll set it to something very small — just to show what happens."

**Set Daily spend cap to $0.0001. Save.**

**Say:**
> "Cap is set. Now let's run the agent again."

**Type in terminal:**
```
python3 agent.py "career paths in AI for university students"
```

**When it hits the cap and prints the block message, say:**
> "Prune stopped it. Mid-run. Before the next API call could go through. No code change, no try-catch, nothing on my side — Prune just blocked it at the proxy layer. That's the whole point."

**Switch back to Prune dashboard, reset cap to No cap. Save.**

> "I'll reset it now so we can keep going."

---

## PART 3 — Model Restriction (4 min)

**Say:**
> "Cost isn't just about how many calls you make. It's also about which model you use. GPT-4o is 50x more expensive than a small model for the same simple task. Prune lets you control that too."

**Switch to Prune dashboard. Go to Controls / Policy / Advanced.**

**Say:**
> "I'm going to block the model this agent uses — gemini-2.5-flash. So if the agent tries to use it, Prune will reject it."

**Set model restriction to block gemini-2.5-flash (or restrict to a different model). Save.**

**Type in terminal:**
```
python3 agent.py "career paths in AI for university students"
```

**When it hits the model block message, say:**
> "Prune rejected it before the request even reached Google. The model isn't on the allowed list, so it never went through. In a real system, this means a junior developer can't accidentally use an expensive model — the policy enforces it automatically."

**Switch back to dashboard, re-allow gemini-2.5-flash. Save.**

---

## PART 4 — Recap (2 min)

**Say:**
> "So in 15 minutes, we saw three things Prune does out of the box:
>
> One — it tracks every LLM call your agent makes and shows you the cost in real time.
>
> Two — it enforces a spending cap. When your agent hits the limit, Prune blocks it. Your wallet is protected without touching a single line of code.
>
> Three — it controls which models your agent is allowed to use. No surprises from expensive model choices.
>
> All of this happens at the proxy layer. Your agent code doesn't change. You just route through Prune."

---

## TIPS
- If the agent errors for any other reason during the demo, run it again — transient 503s from Gemini happen
- Keep the terminal font large enough for the audience to read
- After each demo section, pause and ask "does this make sense?" before moving on
