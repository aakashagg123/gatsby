# Model routing, graceful fallback logic, and degraded-mode UX

*Part of [02 · Reliable Outputs & Tool Use](./README.md)*

## TL;DR

Don't hard-wire one model to every request. **Routing** sends each request
to the *right* model for its difficulty, latency budget, and cost: a
small, cheap model for easy cases, a large, expensive one for hard ones.
**Fallback** keeps the system up when a model times out, errors,
rate-limits, or returns low-confidence output, by trying another path.
**Degraded-mode UX** makes the fallback *honest and usable* for the user,
instead of a silent quality drop or a hard failure. Together they decouple
your product's reliability from any single model's reliability.

> 🎯 **For the AI-native PM**
>
> **Why it matters** — Routing decouples your product's reliability and cost from any single model. It's how you survive a provider outage and how you hit margin without tanking quality.
>
> **What it changes in your decisions** — Your vendor strategy, the SLA you can credibly offer, and your degraded-mode UX.
>
> **Ask your eng team** — *"If our main provider has a bad hour, what do our users experience?"*
>
> **Product risk if ignored** — Single-vendor dependence means their outage is your outage. Silent quality drops on fallback quietly erode trust.


## Mental model

Your provider or model is a dependency with its own latency, error rate, and
outages. Production systems don't bet availability on a single dependency —
they route and fall back. The same applies here:

```
request ──▶ classify (difficulty / cost ceiling / latency SLO / privacy)
        ──▶ pick model (cheap → capable)
        ──▶ call with timeout
        ──▶ on error / timeout / rate-limit / low-confidence:
              ├─ retry (backoff, idempotent only)
              ├─ failover to alt provider / model
              ├─ degrade (smaller model, cached, simpler answer)
              └─ clean typed error + degraded-mode UX
```

## Routing strategies

- **Difficulty-based (cascade).** Try a cheap, fast model first, and
  escalate to a stronger one only when needed — low confidence, validation
  failure, an explicit "I'm not sure." When much of your traffic is easy,
  cascades often cut cost a lot. The saving depends on your traffic mix, and
  escalated requests pay extra latency. This pairs
  naturally with [structured-output fallback](./structured-output.md).
- **Classifier / router model.** A small upfront classifier predicts which
  model can handle the request, routing in one hop with no escalation
  latency, at the cost of router accuracy.
- **Capability-based.** Route by need: vision goes to a multimodal model,
  code goes to a code model, long context goes to a long-context model,
  cheap bulk work goes to a small model.
- **Constraint-based.** Honor latency SLOs (a fast model for interactive
  use), [cost budgets](../04-evals-observability/cost-attribution.md), and
  **data-residency and privacy** rules — sensitive data goes only to an
  on-prem or approved model, a
  [safety boundary](../05-safety-multitenancy/safety-engineering.md).

A market note on the "is routing worth it?" debate: OpenAI launched GPT-5 on
7 August 2025 as a routed system. Its
[launch post](https://openai.com/index/introducing-gpt-5/) describes a
real-time router that decides per request whether a fast model or a deeper
reasoning model answers (read 2026-12-09). Our view: if a frontier lab builds
routing into a launch, treat routing as a design choice for your stack too, not
only a later optimization.

The story has a second half, and it is a product lesson. OpenAI's
[ChatGPT release notes](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)
show the router changing after launch (read 2026-12-09). On 12 August 2025,
users could choose "Auto", "Fast" or "Thinking" for GPT-5, and GPT-4o was back
in the model picker for paid users. On 11 December 2025, with GPT-5.2, ChatGPT
stopped routing some questions to the Thinking model automatically for Free and
Go users. They default to the Instant model and can pick Thinking themselves.
On 14 September 2026, OpenAI retired automatic switching from Instant to
Thinking for Plus and Pro users. ChatGPT can still switch automatically for
safety purposes.

A router changes *which* answer a user gets, so users notice when it picks wrong. Give users a visible override, and
measure per-route satisfaction, not just cost. Check OpenAI's release notes for
the current state.

## Graceful fallback logic

Fail over on the right signals, in order of cost:
1. **Transient errors** (timeout, 5xx, rate-limit) — retry with backoff,
   only for [idempotent](./function-calling.md) operations, then fail over
   to an alternate provider or model.
2. **Quality signals** (validation failure, low confidence, refusal) —
   escalate to a stronger model or stricter generation.
3. **Hard outage** — serve from a
   [semantic cache](../01-inference-internals/prompt-vs-semantic-caching.md),
   a smaller local model, or a non-LLM fallback such as a templated or
   rule-based response.

Principles:
- **Multi-provider** removes single-vendor outage risk. But you must keep
  prompts and [evals](../04-evals-observability/evals.md) portable, since
  models behave differently.
- **Circuit breakers**: when a model is failing, stop routing to it for a
  cooldown rather than piling on.
- **Idempotency and budgets**: fallback chains can multiply calls, so bound
  them like any [agent loop](./agent-guardrails.md).

## Degraded-mode UX

A fallback that silently lowers quality is a *trust* bug. Make degradation
legible:
- **Be honest.** "We're experiencing high load — here's a quick answer; ask
  for more detail to retry" beats a confidently worse answer presented as
  normal.
- **Preserve the core job.** Drop nice-to-haves — citations, rich
  formatting, long reasoning — before dropping the actual answer.
- **Offer a path back.** Let the user retry the full-quality path when it
  recovers.
- **Never expose internals.** No stack traces, raw model text, or "provider
  X 503." Surface a clean, typed, user-appropriate message instead — the end
  of the [structured-output fallback chain](./structured-output.md).

## Tradeoffs

| Strategy | Buys | Costs |
| --- | --- | --- |
| Cheap-first cascade | Big cost savings | Added latency on escalations |
| Upfront router | Low latency, one hop | Router errors mis-route |
| Multi-provider failover | Outage resilience | Prompt/eval portability burden |
| Degraded mode | Stays up under stress | Lower quality; must be honest |

## Failure modes

- **No fallback** — the provider has a bad hour, and your whole feature is
  down.
- **Silent degradation** — quality quietly drops on fallback. Users lose
  trust, and evals don't catch it because they only test the happy path.
- **Routing misclassification** — an easy task goes to the expensive model
  (a cost problem), or a hard task goes to the weak model (a quality
  problem). Monitor per-route success and cost.
- **Fallback amplification** — chained retries and failovers explode cost
  and latency without budgets.
- **Portability gaps** — the failover model gives differently-shaped output
  that breaks downstream parsing. Validate every route against the same
  schema and evals.

## Practitioner checklist

- [ ] Does every model call have a timeout and a defined fallback path?
- [ ] Do you route by difficulty/capability/cost/latency, not one-model-fits-all?
- [ ] Is there a second provider/model for outage failover?
- [ ] Are retries idempotent and the whole fallback chain budget-bounded?
- [ ] Is degraded mode honest, job-preserving, and free of raw internals?
- [ ] Do you monitor per-route success rate, latency, and cost?
- [ ] Are all routes validated against the same output schema and evals?

## Related lessons

- [Structured output & fallback chains](./structured-output.md)
- [Agent guardrails](./agent-guardrails.md)
- [Cost attribution](../04-evals-observability/cost-attribution.md)
- [Evals](../04-evals-observability/evals.md)
- [Inference-stack tradeoffs](../06-strategy-tradeoffs/inference-stack-tradeoffs.md)
