# The economics of infrastructure

*Part of [Technical product sense for the AI PM](./README.md)*

*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

A feature takes off. Usage is double the plan, the launch post did well, and then finance asks why
the cloud bill grew faster than revenue. Nothing is broken, and every server is doing exactly what
it was built to do. The problem was decided months earlier, in a spec that never asked what one more
user would cost. This lesson is about seeing that cost at the spec stage, when changing it is
cheap, rather than on the invoice.

## Where the money goes

Every feature has a **cost of goods sold** hiding in its infrastructure. It's spread across four
families, and each one grows in its own way.

```mermaid
flowchart TB
  F["A feature in production"] --> C["Compute<br/>servers · containers ·<br/>autoscaling"]
  F --> S["Storage<br/>databases · object storage ·<br/>backups & retention"]
  F --> N["Network<br/>egress · cross-region ·<br/>CDN"]
  F --> T["Third parties<br/>APIs · per-seat tools ·<br/>model tokens"]
  C & S & N & T --> U["UNIT ECONOMICS<br/>cost per user · per action ·<br/>per tenant"]
  U --> P["Pricing, packaging,<br/>and budget decisions"]
```

- **Compute** grows with work done, such as requests, jobs and renders. Autoscaling makes it
  elastic, which is efficient, but it also means a traffic spike or a [retry
  storm](./reliability-and-failure.md) turns straight into a bill.
- **Storage** grows with what you keep, and it only goes up unless someone decides otherwise.
  Retention is a product decision dressed as an infrastructure one, because "keep every version
  forever" and "keep 30 days" are different businesses.
- **Network** cost is easy to miss. Moving data out of a cloud provider, called egress, or between
  regions costs real money. Features like "export everything" or "sync across regions" carry a cost
  that rarely shows up in a design review.
- **Third parties**, such as payments, maps, messaging and models, charge per action. This cost is
  the easiest to attribute, and for an AI feature it's often the largest line.

## The curves matter more than the totals

Two features with the same bill today can be very different businesses next year, so sort each
cost by how it grows. **Fixed** costs, like a base cluster or the monitoring stack, are heavy when
you're small and fade as you grow. **Linear** costs grow one-for-one with users or actions, which
is sustainable as long as pricing grows the same way. Under flat-rate pricing with unlimited usage,
they're a risk.

**Super-linear** costs grow faster than usage, and they're the ones that end up in postmortems.
Examples include fan-out, where every post notifies every follower, and long AI sessions where the
[context grows with the conversation](../agentic-ai/context-and-memory.md), so each turn costs
more than the last. The question that finds them at spec time is what multiplies as you grow.

AI changes the arithmetic in three ways. Model prices per token have fallen fast. Epoch AI published an
analysis on 12 March 2025 that measured declines of between 9x and 900x a year at a fixed level of
capability, depending on the benchmark threshold. It also warned that the fastest drops may not
continue. So it's worth [re-running last year's "too expensive"
verdicts](../content/06-strategy-tradeoffs/inference-stack-tradeoffs.md) on a schedule.

[Prompt caching](../content/01-inference-internals/prompt-vs-semantic-caching.md) is the second.
On Anthropic's current price list, writing a prompt prefix to the cache costs 1.25 times the base
input price for a five-minute cache and 2 times for a one-hour cache. Reading it back costs 0.025
times the base price on Claude Fable and Mythos 5.1 and 5.2. It's 0.05 times on Claude Sonnet 5.5
and Opus 5.5, and 0.1 times on other models. When most of a prompt is the same on every call, that can
cut input cost by an order of magnitude or more. That only works if the prompt is built for reuse
and the cache actually gets hit.

The third is reasoning. Thinking tokens are billed as output tokens, so a hard question can cost
much more than an easy one even when the visible answers are the same length. Budget at p95, not
at the average.

## From the show: architecture is margin

Todd Olson, CEO of Pendo, puts the link between design and the business in one line.

> "And the truth is how you build and design systems affects your cost of goods sold, your cogs, which ultimately affect your gross margin, which ultimately affects your success of the business."
> — Todd Olson, [*How to Upskill from Core PM to Great AI PM: Masterclass from Pendo CEO Todd Olson*](https://www.youtube.com/watch?v=C9hL_4Hrr8E), The Growth Podcast, around 32:08

His example of waste is work recomputed on every page view when a cached result would do.

> "Do we really need to recompute some cluster algorithm every single time? [...] Wildly inefficient and expensive."
> — Todd Olson, [*How to Upskill from Core PM to Great AI PM: Masterclass from Pendo CEO Todd Olson*](https://www.youtube.com/watch?v=C9hL_4Hrr8E), The Growth Podcast, around 36:27

Jyothi Nookula adds why AI makes this harder to plan.

> "Now, because of this probabilistic nature of AI products, your unit economics of AI products are also variable."
> — Jyothi Nookula, [*AI PM at Netflix, Amazon and Meta - Here's How to Become an AI PM (Fundamentals + Job Search)*](https://www.youtube.com/watch?v=RlsOGvrpEsw), The Growth Podcast, around 13:56

Two requests that look alike can cost very different amounts, depending on how much the model
reads, writes and thinks. That's why the napkin below prices the distribution rather than
one number.

## Worked example: the follower notification

This example is invented, and so are its numbers. Every price here is assumed, not a vendor price.
Your community app wants to email each follower whenever a creator they follow posts. Assume one
million users, 10,000 creators who each post once a day, and users who follow 20 creators on
average. Assume each email costs $0.10 per thousand to send, which is $0.0001 an email.

Start with the volume. One million users times 20 follows is 20 million follow links. Since each
creator posts once a day, every link produces one email a day, so that's 20 million emails a day.
Over a 30-day month it's 600 million emails, and at $0.0001 each the bill is $60,000 a month, or 6
cents per user.

Now ask what multiplies. Suppose the app doubles to two million users and, as the network grows
denser, the average user follows 30 creators instead of 20 (another assumption). Follow links grow
to 60 million, so emails reach 60 million a day and 1.8 billion a month. The bill becomes $180,000
a month, which is 9 cents per user. Users doubled and cost tripled, because the cost scales with
the links between users rather than the users themselves.

A daily digest changes the curve. Each user gets one email a day listing the new posts, so at two
million users the volume is 2,000,000 × 30 = 60 million emails a month. At $0.0001 each that's
$6,000 a month, or 0.3 cents per user, and it stays flat per user however dense the network gets.
The cost of the digest is freshness, since a follower hears about a post hours later. Some creators
will want instant alerts, which is a good candidate for a paid tier.

## Under the hood

The napkin every feature deserves fits in four lines.

```text
cost_per_action      = price of the expensive path, at p95 usage
actions_per_user     = per month, taken from a similar feature
revenue_per_user     = per month, what the plan actually recovers
margin_per_user      = revenue_per_user - cost_per_action × actions_per_user
```

Price the cost per action at p95, because heavy users set your bill, not the median user. Then find
the dominant line. This lesson's rule of thumb, not a measured law, is to look for the one cost family
that makes up most of the total, often around 80% of it. Optimise that one first.

A negative margin at target adoption isn't a veto. It's a design constraint. You can add a usage
tier, batch the work, cache the common case, route easy cases to a [cheaper
path](../content/02-reliable-outputs/model-routing.md) or price the feature as the premium it is.
The outcome to avoid is learning the napkin's answer from the invoice.

## Where it goes wrong

- **The success disaster** puts flat pricing on costs that grow with usage, so every new customer
  deepens the loss.
- **Average-cost pricing** computes margins at median usage, while the p95 users, who are often
  your most engaged, each lose money.
- **The immortal archive** lets storage grow forever because nobody owned a retention decision.
- **Invisible egress** designs a sync, export or multi-region feature without pricing the data
  movement.
- **Optimising the wrong line** spends weeks shaving compute while a third-party API dominates the
  bill, which is the money version of the [latency-budget
  mistake](./latency-scale-performance.md).
- **An assumed cache hit rate** builds the cost model on caching that nobody has measured.

## What to do next

- [ ] For your top three features, work out what one more action costs and which cost family
      dominates.
- [ ] Ask "what multiplies?" for each feature, and look for anything that grows with links,
      followers or conversation length.
- [ ] Check whether pricing recovers cost at p95 usage, not only at the average.
- [ ] Name an owner for retention on every data store your feature writes to.
- [ ] For each AI feature, ask for the measured cache hit rate and the thinking-token share, and
      re-price with the current price sheet.

## Related lessons

- [Latency, scale & performance](./latency-scale-performance.md): the time version of the same
  budget.
- [Technical sense for AI systems](./technical-sense-for-ai.md): the napkin applied to an AI
  feature.
- [Unit economics](../business-acumen/unit-economics.md) (business acumen): the finance side of
  cost per user.
- [The cost stack and the build-vs-buy breakeven](../cost-optimization/the-cost-stack-and-the-build-vs-buy-breakeven.md)
  and [FinOps, budgets and forecasting](../cost-optimization/finops-budgets-forecasting-and-the-cost-review.md)
  (cost optimisation): AI costs in depth.
- [Cost attribution](../content/04-evals-observability/cost-attribution.md) and [agentic AI as a
  product](../agentic-ai/agentic-ai-as-a-product.md).

## Sources

- Ben Cottier, Ben Snodin, David Owen and Tom Adamczewski, [*LLM inference prices have fallen
  rapidly but unequally across tasks*](https://epoch.ai/data-insights/llm-inference-price-trends),
  Epoch AI, 12 March 2025 (9x to 900x a year, and the caution about the fastest drops) (as of
  2026-12-06).
- Anthropic, [*Pricing*](https://platform.claude.com/docs/en/about-claude/pricing) (cache write
  and read multipliers by model) (as of 2026-12-06).
- Anthropic, [*Steering thinking*](https://platform.claude.com/docs/en/build-with-claude/thinking-steering-and-cost)
  (thinking tokens billed as output tokens) (as of 2026-12-06).
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
