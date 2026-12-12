# Prompting vs. RAG vs. fine-tuning

*Part of [LLMs for the product leader](./README.md)*
*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

An engineer brings you a proposal: fine-tune a model on the company's HR handbook so the internal assistant "just knows" the policies. It sounds serious and thorough, and it comes with a training budget and a six-week timeline. Before you approve it, ask two questions. What, exactly, is the model getting wrong today? And has anyone tried the cheaper fixes properly?

You now know the pieces: tokens, the context window, the jagged frontier, prompting and sampling. This closing lesson answers the question they lead to. When a model doesn't do what you need, which lever do you pull first? The full depth of each option lives in other lessons, linked below. What this lesson adds is the order to try them in, and a way to tell which kind of gap you have.

## Three levers, three different costs

A better prompt costs time and ships in minutes. Retrieval, also called **RAG** (retrieval-augmented generation), fetches the relevant facts at request time and puts them in the prompt. It takes real engineering, but it keeps facts current without touching the model. **Fine-tuning** retrains a model on your examples; it takes the longest, costs the most, and leaves you with a model version you now have to manage. That gives a default order: prompt, then retrieval, then fine-tuning.

```mermaid
flowchart TB
  GAP["The model isn't doing<br/>what we need"] --> Q1{"Have we tried a genuinely<br/>specific, well-tested prompt?"}
  Q1 -->|"not yet"| PROMPT["Try prompting first<br/>quick to try,<br/>cheap to iterate"]
  PROMPT --> GAP
  Q1 -->|"yes, and the gap<br/>remains"| Q2{"Is the gap about facts<br/>the model doesn't have?"}
  Q2 -->|"yes — private,<br/>current, or too large"| RAG["Reach for retrieval<br/>slower to build,<br/>keeps facts current<br/>and citable"]
  Q2 -->|"no — it's about<br/>behavior or format"| TUNE["Consider fine-tuning<br/>slowest to build,<br/>the most expensive,<br/>least reversible lever"]
```

## Why this order

Each step up the ladder costs more and locks in more. A prompt change costs nothing to undo if it doesn't help. A retrieval pipeline, covered in the [RAG & vector databases module](../rag-vector-databases/README.md), can be adjusted or turned off without retraining anything. A fine-tuned model has to be evaluated, hosted and possibly retrained again when your needs or the base model change. Trying the levers in order means you pay for the expensive one only when the cheap ones were really tried and fell short. Too often they're skipped because they felt too simple.

## The one question that routes you

Ask what kind of gap you have. If the model doesn't know something, such as a private policy or this week's prices, that's a **facts** problem, and retrieval is the usual answer. If the model has the right facts but writes them in the wrong voice, format or style, that's a **behaviour** problem. Fine-tuning becomes a fair candidate there, once prompting has been tested properly. If the model does fine most of the time but occasionally misses, it's often still a prompting problem. More specific instructions or better examples close more of that gap than teams expect.

The HR handbook is a facts problem. Policies change, employees need to see where an answer came from, and a fine-tuned model can't cite a page or forget last year's rule. That points away from the six-week proposal.

## A fourth option for small, stable knowledge: a cached long prompt

If the facts are few and change rarely, you may not need retrieval at all. Current Claude models accept up to 1M tokens, and **prompt caching** bills a repeated prefix at a fraction of the base price. The rate is a tenth on most Claude models, 5 percent on Opus 5.5 and Sonnet 5.5, and 2.5 percent on Fable 5.2. A handbook of a few hundred thousand tokens can sit in a cached prompt.

The catch is quality, because accuracy can fall as the input grows (see [The context window](./the-context-window.md)). A cache entry also lasts five minutes or an hour, so the saving needs steady traffic. Test it against retrieval on your own questions. The [RAG vs. long-context comparison](../rag-vector-databases/rag-vs-long-context-vs-finetuning.md) goes deeper.

## Worked example: the handbook in a cached prompt

*An invented example. The handbook size, question volume and number of cache writes are assumed. The prices are Anthropic's list prices for Sonnet 5.5 as of December 2026. Only the handbook's input cost is counted.*

Say the HR handbook is 300,000 tokens and the assistant answers 10,000 questions a month on Sonnet 5.5.

1. **No caching.** Each question resends the handbook at $2 per million input tokens: 0.3 × $2 = **$0.60** a question, or 10,000 × $0.60 = **$6,000** a month.
2. **A cache read.** When the handbook is already cached, it's billed at $0.10 per million: 0.3 × $0.10 = **$0.03** a question.
3. **A cache write.** Writing it to the 5-minute cache costs $2.50 per million: 0.3 × $2.50 = **$0.75**, a little more than an uncached call.
4. **The month.** Questions come in bursts, so assume the cache expires and is rewritten 300 times. That's 300 × $0.75 = $225 for writes, plus 9,700 × $0.03 = $291 for reads, so **$516** a month.

That's less than a tenth of the uncached cost, with no retrieval pipeline to build. It's still not free of tradeoffs. Every question now carries 300,000 tokens through the model, which affects latency and, by the context-rot research, maybe accuracy. And if the handbook grows to several million tokens, it won't fit at all, and retrieval comes back into the picture. The cheapest test is to run your real questions both ways and compare the answers.

## From the show: the order, and where people disagree

Jyothi Nookula, a former AI PM at Netflix, Amazon and Meta, gives the same ladder in her fundamentals episode.

> "A practical hierarchy that I recommend is before you go and start with fine tuning is to first start with prompt optimizations to see if you can get better results."
> — Jyothi Nookula, [*AI PM at Netflix, Amazon and Meta - Here's How to Become an AI PM (Fundamentals + Job Search)*](https://www.youtube.com/watch?v=RlsOGvrpEsw), The Growth Podcast, around 51:55

Shreya Shankar names a cost of fine-tuning that teams tend to discover late. You have to keep retraining as you get new data and learn more about what your customers want, and then there's the base model.

> "They don't just automatically update if the base model updates."
> — Shreya Shankar, [*The PM’s Role in AI Evals: Step-by-Step*](https://www.youtube.com/watch?v=g_3LJ2QBOQE), The Growth Podcast, around 49:30

Pawel Huryn pushes back on treating RAG and fine-tuning as rivals at all. In his view, retrieval is the default when answers must be based on documents or quote them, and you can add fine-tuning on top for other reasons.

> "Those are two different use cases and there is no contradiction between them."
> — Pawel Huryn, [*Complete Course: AI Product Management*](https://www.youtube.com/watch?v=IfW1FMDkw4k), The Growth Podcast, around 31:44

Huryn's point sharpens the routing question rather than replacing it. The ladder tells you what to try first for one gap. A mature product can have two gaps at once, a facts gap that retrieval fixes and a behaviour gap that fine-tuning fixes. Then you use both, and you accept the extra cost of managing a fine-tuned model alongside a retrieval pipeline. These are the guests' views, not findings.

## Where it goes wrong

- **Skipping straight to fine-tuning:** it's treated as the serious default answer, with no well-tested attempt at prompting first.
- **Fine-tuning to fix a facts problem:** a knowledge base is baked into a model's weights when retrieval would keep the same facts current and citable.
- **Giving up on prompting too early:** one vague prompt fails, and the team moves to a costlier lever without testing a specific one.
- **Treating RAG and fine-tuning as either-or:** a product with both a facts gap and a behaviour gap picks one lever and lives with the other gap.
- **Never revisiting the choice:** the pipeline or fine-tune is built once, and nobody checks whether a newer base model now closes the gap with prompting alone.

## What to do next

- [ ] For any fine-tuning proposal, ask to see the best prompt attempt and its scores on a held-out set.
- [ ] Write one sentence naming the gap: facts, behaviour or occasional misses.
- [ ] For small, stable knowledge, price a cached long prompt against retrieval, and test both on real questions.
- [ ] If you fine-tune, budget for retraining when the data changes and for retesting when the base model updates.
- [ ] Put a date on the calendar to revisit the choice after the next major model release.

## Related lessons

These lessons go deep on the mechanics behind each comparison. Read them before committing real budget to fine-tuning or a large retrieval build.

- [Fine-tuning vs. ICL vs. RAG vs. distillation](../content/06-strategy-tradeoffs/finetune-vs-icl-vs-rag.md): the engineering-depth comparison, including distillation for high-volume narrow tasks.
- [RAG vs. long context vs. fine-tuning](../rag-vector-databases/rag-vs-long-context-vs-finetuning.md): the same decision from the retrieval side.
- [Deciding, costing and checking a fine-tune](../fine-tuning/deciding-costing-and-checking-a-fine-tune.md) in the Fine-tuning track: what a fine-tune really costs and how to check it worked.
- [Build, buy, or fine-tune](../generative-ai/build-buy-or-fine-tune.md): the same choice at the level of a whole product.
- [Prompting & in-context learning](./prompting-and-in-context-learning.md): the first and cheapest lever, in full.
- [Why RAG?](../rag-vector-databases/why-rag.md): the second lever, for facts problems.

## Sources

- Anthropic, Claude documentation,
  [Pricing](https://platform.claude.com/docs/en/about-claude/pricing): Sonnet 5.5 at $2 per million
  input tokens, $2.50 for 5-minute cache writes and $0.10 for cache hits; cache-hit multipliers by
  model (0.1x most, 0.05x Opus 5.5 and Sonnet 5.5, 0.025x Fable 5.2); 5-minute and 1-hour cache
  durations; the full 1M window at standard pricing on Claude 4.6 and later models except Haiku 5.5.
  As of 2026-12-12.
- Anthropic, Claude documentation,
  [Context windows](https://platform.claude.com/docs/en/build-with-claude/context-windows):
  context rot; cached prefixes still occupy the window. As of 2026-12-12.
- The HR handbook, its size, the question volume and the number of cache writes are invented for
  the worked example.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
