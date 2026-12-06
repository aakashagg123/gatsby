# Technical sense for AI systems

*Part of [Technical product sense for the AI PM](./README.md)*

*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

The support team wants an AI feature that drafts replies to tickets, and the demo is lovely (an
invented proposal we'll put numbers on below). Before it goes on the roadmap, someone has to answer
three questions the demo can't. What will it cost at real volume, how will you know it's working,
and what happens when it's wrong? An AI feature is an ordinary distributed system with one unusual
part wired in, a model that's slow, priced per token and sometimes confidently wrong. This lesson
pulls the other eight together around that part. Those eight cover the request path, contracts,
data, latency, reliability, debt, security and the cost curves.

## The anatomy of an AI feature

The model call is one box in a pipeline, and the product lives mostly in the boxes around it.

```mermaid
flowchart LR
  U["User input"] --> G["Guardrails<br/>(input checks)"]
  G --> R["Retrieval<br/>(fetch context)"]
  R --> P["Prompt assembly"]
  P --> M["Model call"]
  M --> V["Validate / parse"]
  V -->|valid| T["Tools / actions"]
  V -->|invalid| P
  T --> O["Response to user"]
  M -.->|traces, tokens, cost, latency| OBS[["Observability + evals"]]
  V -.-> OBS
  T -.-> OBS
```

- **Guardrails** check the input first and block prompt injection and out-of-scope requests before
  they reach the model.
- **Retrieval** fetches the right context, documents or data, so the model answers from *your*
  facts rather than its memory. Retrieval quality puts a ceiling on answer quality, as the AI
  engineering track's [RAG architecture](../content/03-rag/rag-architecture.md) lesson explains.
- **Prompt assembly** combines instructions, context and the user's input within the model's
  token limit, which is the work of
  [context engineering](../content/00-foundations/context-engineering.md).
- **The model call** is the probabilistic step. It's slow, it costs money per token, and it won't
  give the same answer every time.
- **Validation** checks that the output is well-formed and safe, and loops back for a repair if it
  isn't. Raw model output shouldn't flow downstream unchecked.
- **Tools and actions** let the model trigger real operations, which need to be
  [idempotent and bounded](./apis-and-contracts.md).
- **Observability and evals** record traces, tokens, cost and latency at every step, and grade
  quality continuously. Without them, you can't tell why anything changed.

## The earlier lessons, with a model in them

- **Latency and cost.** The model call is often the slowest hop and the priciest line. The levers
  are [streaming](./latency-scale-performance.md) for perceived speed, a smaller model, caching and
  retrieving less. Reasoning models add a hidden line, because thinking tokens are billed as output
  tokens and add waiting time before the first visible word. Ask for the thinking-token share of
  each call, and set the reasoning effort per task rather than leaving the default everywhere.
- **Reliability.** The model API rate-limits, times out and returns wrong answers with a success
  code. You need the whole [reliability toolkit](./reliability-and-failure.md), plus a plan for
  output that's well-formed but wrong, such as validation, an honest "I don't know" and a non-AI
  fallback.
- **Data.** The feature is only as good as its retrieval corpus, its examples and its permission
  model, so [where the data lives and who can see it](./data-and-the-data-model.md) is part of the
  product.
- **Security.** Every input the model reads is an input surface, and every tool it holds is a
  permission. The [lethal-trifecta test](./security-and-privacy.md) belongs in the design review.
- **Debt.** Prompts nobody can safely edit, missing evals, untracked model and prompt versions and
  a fragile pipeline are the [debt](./tech-debt-and-estimation.md) particular to AI. It stays
  invisible until quality slips and nobody can say why.

## Measuring whether it works

With ordinary software, a correct result is correct every time. With a model, quality is a
distribution, so you have to measure it. An **eval** is a graded set of typical and adversarial
cases the feature must pass, run continuously so regressions surface before users find them. Pair
it with **observability**, meaning traces of each step's tokens, cost, latency and errors, so that
when quality drops you can see which box caused it. The AI engineering track's
[evals](../content/04-evals-observability/evals.md) and
[observability](../content/04-evals-observability/observability.md) lessons go deeper. For an AI
feature, these two together are what reliability means.

## Scope to what the model does reliably

Model capability is uneven, strong on some tasks and unreliable on neighbouring ones, which
[product sense for AI](../product-sense/product-sense-for-ai.md) describes as the jagged frontier.
That makes scoping a central technical-product decision. Point the model at the jobs it does
reliably within your cost and latency budget. Use a deterministic path or a person for jobs where
a wrong answer is expensive. In this lesson's judgment, many good AI products use the model
for a small part of the experience, say a fifth, and plain, correct machinery for the rest. Treat
that split as a way of thinking, not a measured ratio.

## From the show: thinking in probabilities

Jayesh Govindarajan describes the data science teams at Salesforce that he calls "eval native".

> "They look at a system probabilistically. They understand that it's not going to work all the time."
> — Jayesh Govindarajan, [*What an AI-Native Product Team Actually Looks Like at Salesforce*](https://www.youtube.com/watch?v=_jBa_YEobGI), The Growth Podcast, around 17:56

Jack Hirsch, Okta's vice president (VP) of product management and AI when the episode was
recorded, draws the line on the other side, for work where a person needs to know exactly what
will happen.

> "If you're a security professional, you want deterministic steps. to be taken in an incident. [...] You do not want to outsource that to a non-deterministic system."
> — Jack Hirsch, [*The AI PM's Guide to Security - with Okta's VP of PM & AI, Jack Hirsch*](https://www.youtube.com/watch?v=4dWbwGCPjUY), The Growth Podcast, around 57:30

Those two views make the scoping decision concrete. And when someone shows you an eval score that
looks too good, Shreya Shankar's warning applies.

> "anytime you see a metric that is suspiciously too high, like I achieved 99% alignment or 95% or 100% or whatever, Immediate smell warning flags that something is off."
> — Shreya Shankar, [*The PM's Role in AI Evals: Step-by-Step*](https://www.youtube.com/watch?v=g_3LJ2QBOQE), The Growth Podcast, around 35:15

Her point is about leakage, where test cases have crept into what the system was tuned on. A
near-perfect score is a reason to check the eval before you celebrate it.

## Worked example: the napkin for drafted support replies

This example is invented. The volume, token counts, wage and times are assumptions, and only the
model prices come from Anthropic's price list. Prices change often, so redo the sums with the
current price sheet before you rely on them.

**The cost side.** Assume 60,000 tickets a month. Each ticket sends about 4,000 input tokens (the
thread plus retrieved help-centre passages) at p50 and gets back about 500 output tokens. Claude
Sonnet 5.5 costs $2 per million input tokens and $10 per million output tokens. So one ticket costs
4,000 × $2 / 1,000,000 = $0.008 for input plus 500 × $10 / 1,000,000 = $0.005 for output. That's
$0.013, or about 1.3 cents, a ticket. Across 60,000 tickets it's $780 a month before caching.

Long threads matter too. Assume the p95 thread is 12,000 input tokens. Then the input share
triples to $0.024, and that ticket costs $0.029. Price the distribution, not only the average.

The model tier moves the answer more than the volume does. On Claude Fable 5.2, at $8 and $40, a
ticket costs $0.032 + $0.020 = $0.052, which is $3,120 a month. On Claude Haiku 5.5, at $0.10 and
$0.50 for prompts up to 100,000 tokens, it costs $0.0004 + $0.00025 = $0.00065, which is $39 a
month. The system prompt and help-centre boilerplate repeat across tickets, so prompt caching
should cut the input cost further, though you should measure the hit rate rather than assume it.

**The value side.** Assume an accepted draft saves an agent 2 minutes, at a loaded cost of $40 an
hour, which is $40 × 2 / 60 ≈ $1.33 a ticket. A rejected draft isn't free, though. Assume the agent
spends 1 minute reading it before writing their own reply, which costs $0.67. Call the acceptance
rate *a*. Then the net value of each ticket on Sonnet 5.5 is as follows.

> net per ticket = 1.33 × *a* − 0.67 × (1 − *a*) − 0.013

Setting that to zero gives 2.00 × *a* = 0.68, so the feature breaks even at an acceptance rate of
about 34%. At 25% acceptance, each ticket loses about 0.33 − 0.50 − 0.013 = −$0.18, which is
roughly −$11,000 a month across 60,000 tickets. At 70% it gains about 0.93 − 0.20 − 0.013 = $0.72 a
ticket, or roughly $43,000 a month.

Look at what drove that. The model cost is about a penny a ticket, while the acceptance rate swings
the answer from a loss to a large gain. So the first thing to build isn't the prompt, it's the eval
that measures acceptance. This lesson's suggestion is to start with about 100 real tickets, graded
drafts and a pass bar agreed with the support lead. The right size depends on how varied your
tickets are. The napkin tells you whether to start, and the eval tells you whether to ship.

## Where it goes wrong

- **Model-shaped thinking** treats "the model" as the product and ignores the pipeline that makes
  it trustworthy.
- **No evals and no observability** leave you unable to tell whether the feature works, or why it
  got worse.
- **Unbounded cost or latency** makes a feature that's delightful in the demo too slow or too
  expensive in production.
- **Trusting raw output** lets a malformed or wrong answer flow straight to a user or an action.
- **Over-scoping** points the model at jobs outside what it does reliably, where failure is costly
  and hard to see.
- **Ignoring the cost of a wrong answer** prices only the model call, while the time people spend
  reading bad drafts decides whether the feature pays.

## What to do next

- [ ] Draw the full pipeline around the model call for one AI feature, not just the call.
- [ ] Price one call at p50 and p95 on the current price sheet, and multiply by expected volume.
- [ ] Write the value side of the napkin, including what a wrong answer costs, and find the
      break-even quality bar.
- [ ] Check there's validation, a wrong-answer path and a non-AI fallback.
- [ ] Build the eval before the prompt, and agree its pass bar with the people who'll use the
      output.
- [ ] Decide which jobs the model does and which stay deterministic or human.

## Related lessons

- [How systems are built](./how-systems-are-built.md),
  [APIs & contracts](./apis-and-contracts.md),
  [Data & the data model](./data-and-the-data-model.md),
  [Latency, scale & performance](./latency-scale-performance.md),
  [Reliability & failure](./reliability-and-failure.md),
  [Tech debt & estimation](./tech-debt-and-estimation.md),
  [Security & privacy sense](./security-and-privacy.md) and
  [The economics of infrastructure](./economics-of-infrastructure.md): the eight lessons this one
  builds on.
- [Product sense for AI](../product-sense/product-sense-for-ai.md): the jagged frontier and trust
  design.
- [Why eval investment is the job](../evaluation-and-observability/why-eval-investment-is-the-job.md)
  (evaluation and observability): the case for funding evals first.
- [Technical product management for AI](../technical-product-management/tpm-for-ai-products.md):
  eval-driven development and model upgrades.
- [Recap & real-world examples](./recap.md).

## Sources

- Anthropic, [*Pricing*](https://platform.claude.com/docs/en/about-claude/pricing) (Claude Sonnet
  5.5 at $2 and $10, Claude Fable 5.2 at $8 and $40, Claude Haiku 5.5 at $0.10 and $0.50 per
  million input and output tokens for prompts up to 100,000 tokens) (as of 2026-12-06).
- Anthropic, [*Steering thinking*](https://platform.claude.com/docs/en/build-with-claude/thinking-steering-and-cost)
  (thinking tokens billed as output tokens, and effort as the control) (as of 2026-12-06).
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
