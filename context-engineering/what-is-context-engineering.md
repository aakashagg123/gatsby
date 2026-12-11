# What is context engineering, for a product leader?

*Part of [Context engineering for the product leader](./README.md)*

*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

Say your support assistant (an invented case) tells a customer the refund window is 30 days, when the policy changed to 14 days back in March. The model wrote a clear, confident answer, and the team's first instinct is to ask for a better model. Before anyone does that, ask a plainer question. What was the model actually shown when it answered? If the current policy was never in front of it, no model would have got this right.

That question is the whole subject of this module. **Context engineering** is deciding what a model sees at the moment it has to act: its instructions, the facts fetched for this request, what it remembers from before, and the live state of the world. You can't make the model read your mind, but you can decide what lands in front of it.

## From "what data do we have?" to "what does this decision need?"

In this lesson's framing, the classic product question was "what data do we have?" You collected it, cleaned it, put it on a dashboard and let a person decide. The filtering happened in a human head, at read time.

```mermaid
flowchart LR
  subgraph OLD["DATA-FIRST (pre-AI default)"]
    D1["Collect everything"] --> D2["Clean & warehouse it"] --> D3["Human reads a dashboard"] --> D4["Human decides"]
  end
  subgraph NEW["CONTEXT-FIRST (AI-era)"]
    C1["Ask: what does THIS decision need?"] --> C2["Assemble instructions + retrieval +<br/>memory + live state, per request"] --> C3["Model decides"]
  end
```

An AI feature moves that filtering earlier. The model makes a fresh decision on every call, so something has to choose, before the call, which slice of your company's knowledge belongs in front of it. Usually that something is your product, not the model. So the sharper question for a product leader is this one: what does the model need to know, right now, to make this one decision well?

## Four things people mean by "context"

When someone says "give the model more context", they could mean any of four different things, and each one is fixed in a different place.

- **Instructions and policy:** What the model is told to do, and the limits it works under: whose voice, which guardrails, what is out of scope. These change rarely, but each is still a product decision.
- **Retrieved knowledge:** Facts fetched at the moment of the request, usually through [RAG](../content/03-rag/rag-architecture.md) (retrieval-augmented generation): documents, records, past tickets. This is where "the model doesn't know our data" gets fixed.
- **Memory:** What carries forward from earlier in the session, from this user's history, or from the organisation. [Memory & context](../memory-and-context/README.md) covers it in full.
- **Live tool and environment state:** What is true right now, such as an account balance, a calendar or a system status. When this goes stale, the model answers confidently about a present that no longer exists.

Naming which of the four is missing turns "the AI seems dumb" into a fix someone can build. This lesson's judgment is that many escalations filed as model problems turn out to be one of these four. Check that first, because it is cheaper to check than a model change.

## More context is not better context

The tempting move is to add more of each. Anthropic's engineering post on context engineering argues against it. It says context "must be treated as a finite resource with diminishing marginal returns", and it names the problem *context rot*: as the number of tokens in the window grows, the model's ability to recall what is in it falls. Anthropic's API docs put it plainly, saying that as token count grows, accuracy and recall degrade. Every extra token also costs money and time on every call.

The post's guiding principle is a good one for a product leader: find "the smallest possible set of high-signal tokens" that gives the model what it needs. So context engineering has two jobs. You add what is missing, such as the fact, the rule, the history or the live state. And you remove what does not help: stale documents, sources that contradict each other, and the "just in case" pages that bury the one paragraph that matters.

That makes it a product decision, because it trades quality against cost and speed. A pipeline that sends the whole handbook on every request isn't well grounded. It is expensive and slow, and it can be less accurate than one that sends three good paragraphs.

## Thinking room

Hannah Stulberg, whom the episode title introduces as a PM at DoorDash, gives this a name in [*How to build a Team OS in Claude Code*](https://www.youtube.com/watch?v=0UArKLQ6bXA), an episode of The Growth Podcast. Around 07:34 she calls it "thinking room" in her own framing: the gap between how much is already in the conversation and how big the context window is. Her point is that the model reasons in that gap, so the more you load, the less room is left to think.

It is her phrase from that episode, but the mechanics support the instinct. Anthropic's docs say the context window holds the output Claude generates too, and that with extended thinking every input and output token, thinking tokens included, counts toward the window limit. A full window leaves less space for the answer and for the reasoning behind it. Context rot adds a second cost, since recall weakens as the window fills.

## Worked example: the handbook or three paragraphs

*An invented case. Every number is assumed for illustration, and the price is not a vendor quote.*

Say you run a support assistant that handles 50,000 requests a day. The team has two designs on the table.

- **Design A** sends the whole policy handbook with every request: 120,000 tokens.
- **Design B** retrieves the three paragraphs most relevant to the question: 1,500 tokens.

Assume input costs $3 per million tokens.

| | Design A | Design B |
| --- | --- | --- |
| Tokens per request | 120,000 | 1,500 |
| Tokens per day (× 50,000) | 6,000,000,000 | 75,000,000 |
| Cost per day (÷ 1,000,000 × $3) | $18,000 | $225 |
| Thinking room in a 200,000-token window | 200,000 − 120,000 = 80,000 | 200,000 − 1,500 = 198,500 |

Design A costs 80 times as much a day, and leaves the model 40% of the window to work in. The table doesn't show quality, and this lesson won't invent a number for it. What you can say is that Design A puts the one refund paragraph among hundreds of others, which is the condition context rot describes. Design B has its own risk: if retrieval picks the wrong three paragraphs, the model never sees the right one. So the decision is less about cost than about where you want to spend your effort. Design B asks you to invest in retrieval quality, and [Evaluating context quality](./evaluating-context-quality.md) shows how to check it.

## Why this needed a name at all

Before the discipline had a name, teams reached for **prompt engineering**: write a clever instruction, ship it, move on. That is the right first move for a prototype. But it folds all four inputs into one string, decided once, and it gives way when the product meets real users at real volume. [The next lesson](./why-prompt-engineering-doesnt-scale.md) shows how and where it gives way.

## Where it goes wrong

- **The bigger-model reflex:** Every quality miss becomes a reason to upgrade the model, when the model was never shown what it needed.
- **The data-first hangover:** A team wires the analytics warehouse straight into a prompt with no filtering and calls that "giving the model context".
- **The unnamed input:** Nobody can say which of the four context types a feature depends on, so nobody notices when one of them breaks.
- **The kitchen-sink context:** Everything that might be relevant goes in. The useful fact gets buried, cost and latency rise, and answers can get worse.

## What to do next

- [ ] For your highest-stakes AI feature, list its instructions, retrieval, memory and live state, separately.
- [ ] The next time it gives a wrong answer, check what it was shown before anyone blames the model.
- [ ] In your next planning conversation, ask "what does this decision need to see?" instead of "what data do we have?"
- [ ] For each context source, decide what you would remove if the window got tight.

## Related lessons

- [Why prompt engineering doesn't scale](./why-prompt-engineering-doesnt-scale.md), the next lesson.
- [Context engineering (engineering depth)](../content/00-foundations/context-engineering.md) covers the window as a scarce, ordered resource.
- [Context & memory](../agentic-ai/context-and-memory.md) covers an agent's working memory and compaction.
- [Memory & context for the product leader](../memory-and-context/README.md) covers memory as a trust decision.
- [Technical product management for AI](../technical-product-management/tpm-for-ai-products.md) shows where context work sits in the operating loop.

## Sources

- Anthropic, [*Effective context engineering for AI agents*](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents), 29 September 2025, as of 2026-12-11: context as "a finite resource with diminishing marginal returns", context rot, and "the smallest possible set of high-signal tokens".
- Anthropic, [*Context windows*](https://platform.claude.com/docs/en/build-with-claude/context-windows), Claude API docs, as of 2026-12-11: accuracy and recall degrade as token count grows; the window includes the generated output; with thinking, thinking tokens count toward the window limit.
- Hannah Stulberg's "thinking room" framing, [*How to build a Team OS in Claude Code with Hannah Stulberg, PM @ DoorDash*](https://www.youtube.com/watch?v=0UArKLQ6bXA), The Growth Podcast, around 07:34. It is described here, not quoted, because the episode's speaker labels were inferred by machine.
- The worked example is invented. Its request volume, token counts, window size and the $3 per million tokens price are assumptions for illustration.
- Material from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and has not been checked against the audio.
