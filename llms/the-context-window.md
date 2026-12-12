# The context window

*Part of [LLMs for the product leader](./README.md)*

<!-- voice: human -->

Someone on your team is building a contract-review feature, and the plan in the doc is one line long: "Just paste the whole contract in. The model takes a million tokens." It sounds like the safe choice. Nothing gets left out, nobody has to decide what matters, and the demo works on the first try. Before you approve it, it's worth knowing what that line will cost you, and what it can quietly do to the answers.

A model can only consider a fixed amount of text at once, measured in [tokens](./what-is-an-llm.md). That amount is its **context window**. Everything the model needs for a request has to fit inside it: your instructions, the conversation so far and any documents you supply. The model can't see anything outside it. This lesson treats the window as a hard constraint with a cost curve. It doesn't cover the craft of choosing what to put inside; that lives in [context engineering](../context-engineering/README.md).

## A desk, not a filing cabinet

Think of the window as a desk. A filing cabinet can hold everything you own, and you walk over and pull out what you need. A desk has a fixed surface, and whatever isn't on it right now isn't part of the work, however relevant it might be. Every request starts by laying out instructions, history and documents on that desk, and the model works only with what's laid out.

The analogy breaks in one useful place. A person with a crowded desk still knows which page they're reading. A model with a crowded window spreads its attention across everything on it, and it can do worse with more paper in front of it. That second effect is the one teams miss.

```mermaid
flowchart TB
  subgraph WINDOW["The context window — a fixed size, in tokens"]
    SYS["System instructions"]
    HIST["Conversation history<br/>so far"]
    DOCS["Any documents or<br/>retrieved passages supplied"]
    TASK["The current request"]
  end
  WINDOW --> MODEL["The model predicts<br/>the next token, using<br/>only what's on the desk"]
  OUT["Anything outside<br/>the window"] -.->|"invisible to<br/>this request"| MODEL
```

## Why the limit exists at all

Inside the model, each token is compared with every other token in the window to decide what matters for the next prediction. Double the tokens and that work grows faster than double. That comparison step is called attention, and [What an LLM actually is](./what-is-an-llm.md#inside-the-model-attention) explains it in plain words, with the arithmetic. The deep mechanics, including the memory tricks that make long windows practical, live in [Inference internals](../content/01-inference-internals/README.md). The product fact is simpler: a bigger window isn't free, and someone chose its size for physical reasons, not as a policy a vendor could relax with a setting.

Windows have grown from a few thousand tokens to a million in a few years. As of December 2026, Anthropic lists 1M tokens for all four of its current models. That growth made real products possible, like reading a full document instead of a fragment, or holding a long conversation without forgetting the start. It didn't remove the limit, though, and it exposed a second problem.

## Bigger windows, uneven attention

In 2023, Nelson Liu and colleagues published *Lost in the Middle*, later accepted by the journal Transactions of the Association for Computational Linguistics (TACL). They found that models often did best when the relevant information sat at the start or the end of a long input, and worse when it sat in the middle. A window large enough to hold everything is not a window that uses everything equally well.

That result came from older models, and newer work shows a wider problem. In July 2025 Chroma tested 18 models and found that performance fell as the input grew, even on simple tasks. Even a single distractor passage made things worse. And models did much better on a focused prompt of about 300 tokens than on a full prompt of about 113,000 tokens that held the same facts. Anthropic's documentation now calls this **context rot**: as the token count grows, accuracy and recall degrade. So don't lean on position tricks alone. Measure quality at your real input sizes.

## The budget has more lines than you think

Everything in the request counts toward the window, which includes the system prompt, tool definitions, tool results, documents and the model's own output. For a model that thinks before it answers, the thinking tokens count too. Cached text still takes up room, because caching changes what you pay for those tokens, not whether they count.

Price can also change with length. Anthropic's pricing page bills its other current 1M-token models at standard rates across the full window. Haiku 5.5 is the exception: a prompt over 100,000 tokens pays $0.50 instead of $0.10 per million input tokens, and $2.50 instead of $0.50 per million output tokens. The whole request moves to the higher price, not only the tokens above the line. Tokens aren't words either; on the current Claude tokenizer, 1M tokens is about 555,000 words.

For long-running agents, Anthropic offers server-side compaction, which summarizes older turns so a conversation can continue past the limit. As of December 2026 it's in beta. It saves room and it can drop a detail that mattered, so test what it keeps.

## Worked example: the contract that doubled

*An invented example. The model choice, token counts and volume are assumed. The prices are Anthropic's list prices as of December 2026.*

Go back to the contract feature. Say the team runs it on Haiku 5.5 to keep it cheap, and a typical request, with the instructions and one contract, comes to 90,000 input tokens. Then the team decides to "be safe" and also paste in the master agreement the contract refers to, which doubles the prompt to 180,000 tokens. Look only at input cost for now.

1. **Before.** 90,000 tokens is under the 100,000-token line, so it's billed at $0.10 per million: 0.09 × $0.10 = **$0.009** a request.
2. **After.** 180,000 tokens is over the line, so the whole prompt is billed at $0.50 per million: 0.18 × $0.50 = **$0.09** a request.
3. **The ratio.** Twice the tokens now costs ten times as much: $0.09 ÷ $0.009 = 10.
4. **At volume.** At an assumed 100,000 requests a month, input cost goes from 100,000 × $0.009 = **$900** to 100,000 × $0.09 = **$9,000**.

The cost jump is the part you can see on the invoice. The part you can't see is quality: by the context-rot research above, the extra agreement may make the answers worse, not better. The better test is to send the clauses the question is about, measure answer quality, and compare. If the lean version holds quality, you've saved the money and probably improved the answers. If it drops, you've learned the extra text was earning its place, and you can pay for it knowingly.

## From the show: the window costs money, and it isn't read evenly

Jyothi Nookula, who has worked as an AI PM at Netflix, Amazon and Meta, describes context engineering in three layers. Then she says the next point is something she learned the hard way. Her warning is about teams that load a whole knowledge base into every interaction.

> "Context window management directly impacts your cost because every token you process costs money."
> — Jyothi Nookula, [*AI PM at Netflix, Amazon and Meta - Here's How to Become an AI PM (Fundamentals + Job Search)*](https://www.youtube.com/watch?v=RlsOGvrpEsw), The Growth Podcast, around 47:30

Tal Raviv was feeding Claude a pile of app store reviews when the host asked how big its context window is. His answer points at the quality half of the problem.

> "The gotcha here is even if the context window is a certain amount, it doesn't necessarily indicate that everything in the context window is gonna be addressed."
> — Tal Raviv, [*We Built an AI Product Manager in 58 mins (Claude, ChatGPT, Loom + Notion AI)*](https://www.youtube.com/watch?v=sLI4KCjGXdQ), The Growth Podcast, around 02:13

Put the two together and you have the reason a window is a budget, not a target. Both the bill and the attention get spread thinner as you add text.

## Where it goes wrong

- **Filling the window "to be safe":** the team pastes in every document that might be relevant and pays for tokens the model barely uses. Sometimes the answer gets worse, too.
- **Treating the window as limitless:** a feature assumes context can grow forever as the product grows, with no plan for the day it doesn't fit.
- **Burying the key instruction:** the one rule that matters most sits in the middle of a long prompt instead of at the start or the end.
- **Missing a price line:** a prompt crosses a length threshold, like Haiku 5.5's 100,000 tokens, and the cost per request jumps with no change in the feature.
- **Choosing by window size:** the team picks a model mainly for its advertised window, without testing whether the feature needs it or does better because of it.

## What to do next

- [ ] Find out, in tokens, how much of the window your busiest feature uses on a typical request and on its largest one.
- [ ] Ask whether any model you use changes price above a prompt length, and where your traffic sits against that line.
- [ ] Run a lean version of the prompt against the current one on the same questions, and compare quality as well as cost.
- [ ] Put your most important instructions at the start or the end of the prompt.
- [ ] For long conversations or agents, ask what gets dropped or summarized when the window fills, and test it.

## Related lessons

- [What an LLM actually is](./what-is-an-llm.md): why the window is measured in tokens, and where its cost comes from.
- [Context engineering](../context-engineering/README.md): the skill of deciding what goes in the window once you know its size.
- [Position and the cost of context](../transformers/position-and-the-cost-of-context.md) in the Transformers track goes deeper on why long inputs cost more.
- [RAG vs. long context vs. fine-tuning](../rag-vector-databases/rag-vs-long-context-vs-finetuning.md): when sending less, through retrieval, beats sending everything.
- [Context & memory](../agentic-ai/context-and-memory.md): the agent-side view of managing a window across a long task.

## Sources

- Anthropic, Claude documentation,
  [Context windows](https://platform.claude.com/docs/en/build-with-claude/context-windows):
  1M-token windows on current models; everything in the request counts, including tool
  definitions, output and thinking tokens; cached prefixes still occupy the window; "context
  rot"; server-side compaction in beta for Claude 4.6 and later models. As of 2026-12-12.
- Anthropic, Claude documentation,
  [Models overview](https://platform.claude.com/docs/en/models/overview): 1M context for
  Fable 5.2, Opus 5.5, Sonnet 5.5 and Haiku 5.5; 1M tokens is about 555,000 words on the
  current tokenizer. As of 2026-12-12.
- Anthropic, Claude documentation,
  [Pricing](https://platform.claude.com/docs/en/about-claude/pricing): Haiku 5.5 at $0.10/$0.50
  per million tokens for prompts up to 100,000 tokens and $0.50/$2.50 above; a request over the
  threshold pays the higher prices for the whole request; other 4.6-and-later models bill the
  full 1M window at standard rates. As of 2026-12-12.
- Liu et al., [Lost in the Middle: How Language Models Use Long Contexts](https://arxiv.org/abs/2307.03172),
  submitted July 2023, accepted for publication in Transactions of the Association for
  Computational Linguistics (TACL), 2023: performance is often highest when relevant information
  is at the start or end of the input. As of 2026-12-12.
- Chroma, [Context Rot](https://www.trychroma.com/research/context-rot) (14 July 2025): 18
  models; performance degrades as input length grows, even on simple tasks; a single distractor
  reduces performance; focused prompts of about 300 tokens did better than the full input of
  about 113,000 tokens. As of 2026-12-12.
- The contract feature and its token counts and volume are invented for the worked example.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
