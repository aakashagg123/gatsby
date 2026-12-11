# Context as a spec-able requirement

*Part of [Context engineering for the product leader](./README.md)*

*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

Open the last PRD you wrote for an AI feature. It probably says what the feature should do, and it may set an eval bar for how good the output has to be. Does it say anywhere what the model gets to see?

Many AI specs skip that part, and an engineer fills the gap while writing the prompt. That is how "it doesn't work for this edge case" turns up late in a build, as an engineering surprise, when it could have been a scoping decision made at the start. This lesson's judgment is that this gap is a common reason AI feature timelines slip. The fix is a **context contract**: a short section of the spec that names what the system must know, remember and retrieve for the feature to be trustworthy, and where each piece comes from.

## The missing layer in many AI specs

```mermaid
flowchart TB
  PROB["Problem statement"] --> BEHAVE["Desired behavior<br/>(the usual spec)"]
  BEHAVE -.->|"the missing step"| CTX["Context contract:<br/>what must it know,<br/>remember, retrieve?"]
  CTX --> EVAL["Eval bar<br/>(the usual spec)"]
  BEHAVE --> EVAL
```

In this lesson's experience of reading specs, many draw a straight line from "what it should do" to "how we'll grade it". The layer in the middle is what makes the other two achievable, and without it engineering has to guess while building. In this lesson's judgment, writing it down costs a page, while leaving it out can cost a rewrite.

Teresa Torres, whom the episode introduces as the author of *Continuous Discovery Habits*, makes the same point from the builder's side in [*Teresa Torres' Step-by-Step Guide to AI Product Discovery*](https://www.youtube.com/watch?v=wGuRuuPuYNQ), an episode of The Growth Podcast. Around 40:05 she warns against the instinct to give the model everything it could possibly need, because models lose track of instructions in a long context well before the limit. In her framing, working out how to give the model the right context at the right time is one of the keys to the first of the differences she sees in building AI products. A context contract is where you write that answer down.

## Writing a context contract

Put it next to the eval thresholds described in [Specs, PRDs & RFCs](../technical-product-management/specs-prds-and-rfcs.md). Answer one question for each of the four context types from [the opening lesson](./what-is-context-engineering.md), plus a fifth about size.

- **Instructions and policy:** Which rules, tone and boundaries must the feature follow, and who updates them when the policy changes?
- **Retrieval:** What knowledge must be fetched at query time, from where, and how fresh must it be? That is a scoping question, and [RAG architecture](../content/03-rag/rag-architecture.md) covers how it gets built.
- **Memory:** What must carry forward across turns or sessions, and for whom? If the answer is "nothing", write that down too, because it's a decision. [Memory & context](../memory-and-context/README.md) has the full framing.
- **Live state:** What must be true right now for a correct answer, and which tool supplies it?
- **Budget and survival:** How much context can each request carry before cost or latency becomes a problem, and what has priority when space runs out? For an agent, also name what must survive compaction, such as "the user's stated constraints and the approval status", so a summary can't quietly drop it.

A spec that can answer all five specifically is ready to build. A spec where any answer is "we'll figure that out later" is the one most likely to need a rewrite once real usage starts.

## Worked example: a renewal-risk assistant

*An invented case, built to show the shape of a contract.*

Say you're scoping an assistant that flags accounts at risk of churning before a renewal call. A behaviour-only spec says "identify at-risk accounts and summarise why". The context contract adds the missing layer.

| Context type | What the contract says | Owner |
| --- | --- | --- |
| Instructions | The company's definition of "at risk", reviewed by the CS (customer success) lead, not invented by whoever writes the prompt | CS lead |
| Retrieval | Usage trends, support-ticket sentiment and contract terms, refreshed daily, not whatever was cached at onboarding | Data team |
| Memory | The rep's notes from the last call, carried forward per account and visible only to that rep's team | Platform team |
| Live state | The current contract status, read from the CRM at call time | Integrations |
| Budget | One account's context at a time; the contract terms and the rep's notes keep priority if space runs out | PM |

Each row is a build item with an owner. Each was found during scoping, which is a lot cheaper than finding it in a support ticket six weeks after launch.

## Where it goes wrong

- **Behaviour-only specs:** The PRD says what the feature does and how it's graded, and nothing about what it's shown, so whoever writes the prompt decides.
- **"The AI will figure it out."** Context sourcing gets treated as an implementation detail beneath the PM's attention, until the implementation guesses wrong.
- **A contract nobody revisits:** It gets written at kickoff and never updated as policy, data sources or scope change underneath it.

## What to do next

- [ ] Add a context contract to your current AI feature's spec, as its own section.
- [ ] Put a named owner on each of the four context types, so none defaults to "engineering decided".
- [ ] State a size budget and, for an agent, what compaction must keep.
- [ ] Add a step that updates the contract when policy or a data source changes.

## Related lessons

- [What is context engineering, for a product leader?](./what-is-context-engineering.md)
- [Specs, PRDs & RFCs](../technical-product-management/specs-prds-and-rfcs.md)
- [Specs and the context file](../ai-assisted-development/specs-and-the-context-file.md) applies the same idea to a coding agent.
- [The anatomy of a context pipeline](./the-anatomy-of-a-context-pipeline.md)
- [Evaluating context quality](./evaluating-context-quality.md)

## Sources

- Teresa Torres's view on giving the model the right context at the right time, [*Teresa Torres' Step-by-Step Guide to AI Product Discovery*](https://www.youtube.com/watch?v=wGuRuuPuYNQ), The Growth Podcast, around 40:05. It is described here, not quoted, because the episode's speaker labels were inferred by machine.
- The worked example is invented, including its owners and budget.
- Material from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and has not been checked against the audio.
