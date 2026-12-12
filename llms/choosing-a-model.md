# Choosing a model

*Part of [LLMs for the product leader](./README.md)*
*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

Your AI bill doubled last month. You ask what changed, and the answer is "nothing, we didn't touch the model." That turns out to be the problem. A new feature that summarizes support tickets took off, and every one of those short, simple requests goes to the same top-tier model that handles your hardest contract questions. Nobody decided that. It was simply the model the first prototype used.

There's no single best model, only the best model for a specific job, at a specific price and speed. This lesson gives you the handful of dimensions that decide the choice, the settings that change cost without changing the model, and a way to send each request to a model that fits it. It also covers how to keep the choice current without chasing every release.

## Staffing a task, not filling a role

Choosing a model is like staffing a task rather than filling one permanent role. A simple, well-defined task doesn't need your most senior and most expensive person, while a hard, ambiguous one does. A product with several AI features is staffing several tasks, and the efficient answer is rarely the most senior person for everything.

The analogy breaks in a way that helps you. People can't be swapped per task without cost, but models mostly can. A routing rule can send each request to a different model, so the staffing decision can be made on every request instead of once a year.

```mermaid
flowchart TB
  REQ["A request<br/>comes in"] --> Q{"How hard is<br/>this specific task?"}
  Q -->|"simple, well-defined<br/>(classify, extract, format)"| SMALL["Smaller, cheaper,<br/>faster model"]
  Q -->|"complex reasoning,<br/>nuance, high stakes"| BIG["Larger, more capable,<br/>costlier model"]
  SMALL --> COST1["Lower cost,<br/>lower latency"]
  BIG --> COST2["Higher cost,<br/>higher latency,<br/>better on hard cases"]
```

## The four dimensions

**Capability.** Larger models generally handle ambiguity, nuance and multi-step reasoning better. That's a rough rule, not a straight line, because the [jagged frontier](./capabilities-and-the-jagged-frontier.md) means a bigger model isn't better at everything. Still, harder and higher-stakes tasks lean toward more capable models.

**Cost.** Models are priced per token, and the gap between the cheapest and the most capable can be a large multiple, not a few percent. Anthropic and OpenAI list an 80-times spread on input as of December 2026. A feature running millions of requests a month feels that multiple directly.

**Latency.** A chat where someone is watching the screen needs a fast reply, and an overnight report doesn't. Larger models are usually slower, so the capability tradeoff shows up as a speed tradeoff too.

**Open versus closed.** A closed model is called through a vendor's API. You run no infrastructure and get updates automatically, but you depend on that vendor's prices, uptime and policies. An openly released model can run on your own servers, which gives you more control over cost at scale and over where your data goes. What you give up is the work of running and maintaining it yourself.

## Effort: a fifth dial inside one model

Many current models let you trade quality for speed and cost without switching models. The setting is called effort at Anthropic and reasoning effort at OpenAI. It controls how many tokens the model spends, including thinking tokens, which are billed as output. Anthropic says tuning effort is often a better lever than switching models.

Defaults differ by model, which is easy to miss. As of December 2026, Anthropic's default is `medium` on Opus 5.5 and Haiku 5.5 and `high` on Fable 5.2 and Sonnet 5.5. Opus 5 and earlier Opus models default to `high`, so a request that leaves effort out runs one level lower on Opus 5.5. If your team moves to a successor model and doesn't set effort, the default may change, and your cost, latency and quality will change with it. Anthropic's advice is to run an effort sweep on your own evals each time you switch.

Anthropic also sells **fast mode** on some models, including Fable 5.2 and Opus 5.5. It gives up to 2.5 times the output speed at premium pricing, which on Fable 5.2 is $16/$80 per million tokens, twice the base price. It's a latency lever, not a quality one.

## Where to start, and what it costs

Anthropic's models page gives a plain default: if you're unsure, start with Claude Opus 5.5 for most workloads. Its guide to choosing also describes two starting points. **Efficiency-first** starts with a faster, more cost-effective model such as Haiku 5.5, tests it, and moves up only where a gap shows; it suits prototypes, tight latency and high volume. **Capability-first** starts with Opus 5.5, gets the feature working, then lowers effort or moves down a tier to cut cost. If your evals at the highest effort levels still fall short, the guide points you to Fable 5.2. Either way, the vendor says a good evaluation set built from your own tasks is the most important step.

Prices show why the choice matters. As of December 2026, Anthropic lists these input/output prices per million tokens:

| Model | Input | Output |
| --- | --- | --- |
| Fable 5.2 | $8 | $40 |
| Opus 5.5 | $4 | $20 |
| Sonnet 5.5 | $2 | $10 |
| Haiku 5.5 (prompts up to 100,000 tokens) | $0.10 | $0.50 |
| Haiku 5.5 (prompts over 100,000 tokens) | $0.50 | $2.50 |

That's a spread of 80 times on input between Fable 5.2 and Haiku 5.5. The Haiku price line matters for long inputs: past 100,000 tokens a prompt costs five times as much, so a long-document feature loses much of its price edge ([The context window](./the-context-window.md) works through an example). OpenAI's models page shows a similar ladder for its Generative Pre-trained Transformer (GPT) models: $8/$40 for GPT-6.3 Astra, $2/$10 for GPT-6.2 Sol, $1/$5 for GPT-6.1 Terra and $0.10/$0.50 for GPT-6 Luna. The page links to a fuller catalogue, so it may not list every model. Treat all of these numbers as a dated snapshot.

Two discounts also move the bill. Batch requests cost 50 percent less. Cached input costs a small fraction of the base price: a tenth on most Claude models, 5 percent on Opus 5.5 and Sonnet 5.5, and 2.5 percent on Fable 5.2. Both suit work that can wait or that repeats a long prefix.

Price isn't the only contract term. Anthropic states a retirement commitment for each model, for example not sooner than 22 September 2027 for Opus 5.5, and older models retire on a schedule. A model name is a dependency with an end date, so put the retirement date for every model you use on your roadmap.

## Routing: the practical answer to "which one?"

Anthropic's guide describes combining models, and you don't have to pick one model for the whole product. You can route each request type to a model that fits how hard it is, a pattern called **model routing**. A simple classification goes to a small, fast model, and a complex, ambiguous question goes to a larger one. Model choice stops being one static decision and becomes a rule applied per request. When a product sends many more simple requests than hard ones, as in the example below with its assumed 70% split, routing can save a lot.

A second pattern pairs models inside one task. Anthropic documents two versions: an orchestrator that hands bulk work to cheaper workers, and a cheaper executor that escalates hard decisions to a stronger advisor. Either way, most tokens are billed at the lower rate.

## Worked example: routing the ticket summaries

*An invented example. The volume, token counts and traffic split are assumed. The prices are Anthropic's list prices as of December 2026, and the calculation leaves out caching and batch discounts.*

Back to the doubled bill. Say the ticket feature handles 1,000,000 requests a month, each with about 2,000 input tokens and 400 output tokens.

1. **Everything on Opus 5.5.** Input is 1,000,000 × 2,000 = 2 billion tokens, or 2,000 million × $4 = $8,000. Output is 400 million tokens × $20 per million = $8,000. Total: **$16,000** a month.
2. **Route 70 percent to Haiku 5.5.** Assume testing shows 70 percent of tickets are routine. Haiku handles 700,000 requests: 1,400 million input tokens × $0.10 = $140, and 280 million output tokens × $0.50 = $140. Opus handles the other 300,000: 600 million × $4 = $2,400 input and 120 million × $20 = $2,400 output. Total: $140 + $140 + $2,400 + $2,400 = **$5,080**.
3. **Pay for the router.** A small Haiku call decides each request's route, with an assumed 300 input tokens and 5 output tokens. That's 300 million × $0.10 = $30 plus 5 million × $0.50 = $2.50, so $32.50. New total: **$5,112.50**, about a third of the original.
4. **Price the misroutes.** Say the router sends 5 percent of the Haiku-bound tickets to Haiku when they needed Opus. That's 5 percent of 700,000, or 35,000 weaker summaries a month.

Step 4 is the cost of the tradeoff, and it's the number to bring to your review. Saving about $10,900 a month is clear. Whether 35,000 weaker summaries are acceptable depends on who reads them and what a bad one costs. If agents skim summaries before replying, it may be fine. If summaries feed an automatic refund decision, it may not be.

## From the show: how practitioners split the work

Jyothi Nookula, a former AI PM at Meta, Amazon and Netflix, describes her own daily habit on a Claude masterclass episode that introduces her as a former big-tech (FAANG) AI PM. She says most of her work lives in Sonnet, which she calls the best quality-to-cost ratio, and she uses it for drafting PRDs, research synthesis and roadmap thinking. She keeps Haiku for volume work like quick classification and tagging, and Opus for high-stakes reasoning (*Claude PM Masterclass from Former FAANG AI PM Jyothi Nookula*, around 07:14). Later in the episode she says she doesn't chase each new model; she focuses on improving her own productivity instead (around 01:27:17). That's her habit for a PM's own work, not a rule for a product.

Mikhail Shcheglov describes a more formal split among his company's engineers. He says they use the most expensive models to break down the most complex work, and then something different for the simple items.

> "they use like smaller models or sometimes even locally deployed open source models."
> — Mikhail Shcheglov, [*How to build a Company Operating System with Hermes and OpenClaw*](https://www.youtube.com/watch?v=zocznD8Z-6k), The Growth Podcast, around 47:50

Both are routing by hand, at the level of a person or a team. The worked example above is the same idea built into a product.

## Open and closed: how far behind is open?

Open-weight models trail the closed frontier by months, not years, on Epoch AI's measure. Between January and May 2026, Epoch estimated an average lag of about four months, or 8 points on its Epoch Capabilities Index. Two caveats come with the number. Epoch includes only models with enough public benchmark coverage to score, and it notes that open-weight models tend to do worse on private benchmarks than closed ones. So the gap depends on what you measure. If you're weighing an open model, test the exact deployment you plan to run on your own tasks, not the model's name on a leaderboard.

## Choosing without chasing every release

New models arrive often, and each one claims to beat the last on some benchmark. Chasing every release has its own cost: engineering time, plus the testing debt of re-checking features against a model that changed. A steadier habit is to review model choice on a set cadence, such as quarterly. Test each candidate against your own [tested tasks](./capabilities-and-the-jagged-frontier.md) rather than its benchmark score, and switch only when the gain is real for your product.

## Where it goes wrong

- **One model for everything:** every request, simple or hard, goes to the same expensive model, and you pay a premium on the simple majority.
- **Chasing every release:** the team re-integrates each new model on launch day without a measured reason tied to its own tasks.
- **Choosing by benchmark alone:** a model is picked for a published score and never tested on real requests.
- **Inheriting the default effort:** a move to a newer model quietly changes the default, and cost, latency and quality shift with it.
- **Forgetting the end date:** a model's retirement date arrives with no migration planned.
- **Routing without measuring misroutes:** the savings are reported, and the hard requests that went to the small model are not.

## What to do next

- [ ] Pull last month's requests for your biggest AI feature, and estimate what share a smaller model could handle. Test that share on real examples before routing it.
- [ ] Ask what effort level each feature sends, and whether it's set on purpose or inherited.
- [ ] Put every model's retirement date on the roadmap, with an owner.
- [ ] Set a review cadence for model choice, and a small eval set to run at each review.
- [ ] If you route, add a metric for misroutes and decide what rate you'll accept.

## Related lessons

- [Capabilities & the jagged frontier](./capabilities-and-the-jagged-frontier.md): why "more capable" doesn't mean better at everything.
- [Model routing](../content/02-reliable-outputs/model-routing.md): the engineering-depth lesson on routing requests automatically.
- [The cost stack and the build-vs-buy breakeven](../cost-optimization/the-cost-stack-and-the-build-vs-buy-breakeven.md) in the Cost optimization track: where routing sits among the other cost levers.
- [Cost attribution](../content/04-evals-observability/cost-attribution.md): tracking what each model choice costs, per feature.
- [Variants and reading a model card](../transformers/variants-and-reading-a-model-card.md): what a model card tells you, and what it doesn't.

## Sources

- Anthropic, Claude documentation,
  [Models overview](https://platform.claude.com/docs/en/models/overview): "If you're unsure which
  model to use, start with Claude Opus 5.5 for most workloads"; prices; default effort (`high` on
  Fable 5.2 and Sonnet 5.5, `medium` on Opus 5.5 and Haiku 5.5); retirement not sooner than
  22 September 2027 for Opus 5.5; batch 50 percent off; cache-read rates. As of 2026-12-12.
- Anthropic, Claude documentation,
  [Choosing the right model](https://platform.claude.com/docs/en/about-claude/models/choosing-a-model):
  efficiency-first (Haiku 5.5) and capability-first (Opus 5.5) starts; move to Fable 5.2 if evals at
  `xhigh` or `max` still fall short; tuning effort is often a better lever than switching models; a
  good evaluation set is the most important step; combining models (executor and advisor,
  orchestrator and workers). As of 2026-12-12.
- Anthropic, Claude documentation,
  [Pricing](https://platform.claude.com/docs/en/about-claude/pricing): the price table above; Haiku 5.5
  prompt-length tiers; cache-hit multipliers (0.025x Fable 5.2, 0.05x Opus 5.5 and Sonnet 5.5, 0.1x
  others); fast mode up to 2.5x output speed, on Fable 5.2, Mythos 5.2, Opus 5.5 and Opus 5, at
  $16/$80 on Fable 5.2. As of 2026-12-12.
- Anthropic, Claude documentation,
  [Effort](https://platform.claude.com/docs/en/build-with-claude/effort): effort covers all output
  tokens, including thinking; Opus 5 and earlier Opus models default to `high`, so a request that
  omits effort runs one level lower on Opus 5.5; run an effort sweep rather than carrying settings
  over. As of 2026-12-12.
- OpenAI, [Models](https://developers.openai.com/api/docs/models): GPT-6.3 Astra, GPT-6.2 Sol,
  GPT-6.1 Terra and GPT-6 Luna prices; the page links to a fuller catalogue. As of 2026-12-12.
- OpenAI, [Reasoning guide](https://developers.openai.com/api/docs/guides/reasoning):
  reasoning effort values vary by model. Read 2026-11-24.
- Epoch AI, [Open-weight vs closed gap](https://epoch.ai/data-insights/open-closed-eci-gap)
  (29 May 2026): average lag of four months, 8 index points, January to May 2026; only models with
  enough public benchmark coverage are included; open-weight models tend to perform worse on
  private benchmarks. As of 2026-12-12.
- Jyothi Nookula's habits, [*Claude PM Masterclass from Former FAANG AI PM Jyothi Nookula*](https://www.youtube.com/watch?v=uEK9ONplfRk),
  The Growth Podcast, around 07:14 and 01:27:17. Described, not quoted, because the transcript
  has no punctuation.
- The ticket feature, its volume, token counts, traffic split, router size and misroute rate are
  invented for the worked example.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
