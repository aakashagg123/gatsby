# The anatomy of a context pipeline

*Part of [Context engineering for the product leader](./README.md)*

*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

An AI feature gives a wrong answer, and you ask the team what happened. Search says the index is healthy. The platform team says memory is fine. The integration is up. Every dashboard is green, and the answer is still wrong. Where do you look?

People call this a black box, but it usually isn't one. The full request pipeline, from guardrails and retrieval through the model call to validation, is mapped in [Technical sense for AI systems](../technical-product-sense/technical-sense-for-ai.md). This lesson asks a different question of the same pipeline: who owns each stage, and who owns the handoffs between them? A context pipeline works like an assembly line with several owners. When it breaks, the cause is often a stage nobody was watching, quietly feeding the model stale or missing input.

## An assembly line with unowned seams

```mermaid
flowchart LR
  I["Instructions & policy<br/>(owner: PM/policy)"] --> A["Assembly"]
  R["Retrieval<br/>(owner: search/data)"] --> A
  M["Memory<br/>(owner: platform)"] --> A
  T["Live tool state<br/>(owner: integrations)"] --> A
  A --> MODEL["Model call"]
  MODEL --> V["Validate output<br/>(owner: eng)"]
  V -.->|"seam: who notices<br/>when this box's input<br/>silently degrades?"| I
  V -.-> R
  V -.-> M
  V -.-> T
```

On a typical team each box already has an owner. The seams between the boxes usually don't. From the outside, a seam failure looks the same as a model failure: a wrong answer, with every component reporting healthy.

Each of the four sources from [the first lesson](./what-is-context-engineering.md) breaks quietly in its own way.

- **Instructions and policy** break when the policy changes, say a new refund rule, and nobody updates the instruction that encodes it. The model keeps applying last quarter's rule with confidence.
- **Retrieval** breaks when the corpus goes stale or gets reorganised, or a ranking change demotes the document that used to answer a common question. [RAG architecture](../content/03-rag/rag-architecture.md) has the mechanics.
- **Memory** breaks through staleness, leakage across a boundary, or no way for a user to correct what's stored. [When memory goes wrong](../memory-and-context/when-memory-goes-wrong.md) covers each.
- **Live tool state** breaks when an integration goes down or quietly returns cached data. The model then answers fluently about a state that stopped being true an hour ago.

## Worked example: eight days of the old refund rule

*An invented case. The dates and volumes are assumed.*

Say your company cuts its refund window from 30 days to 14 days on 1 March. The policy team updates the help-centre page that day. The retrieval corpus picks up the new page at its weekly reindex. But nobody owns the line in the assistant's instructions that says "refunds are allowed within 30 days", so it never changes.

The first customer complaint arrives on 9 March. That is 8 days after the change. At an assumed 400 refund questions a day, 8 × 400 = 3,200 answers were at risk.

When the team pulls the assembled input for one bad answer, it shows two things at once. The instruction says 30 days. After the reindex, the retrieved page says 14. The model was shown a contradiction and picked one side. No box was broken, because search, the index and the model all did their jobs. The handoff between "policy changed" and "instruction updated" had no owner. The fix is one named person for that seam, plus a check that compares the instruction with the current policy page.

## When the agent builds its own context

That assembly line fits a feature that builds one request and gets one answer. An **agent** works differently. It runs many steps, and at each step it decides what to fetch, what to keep and what to drop. The pipeline becomes a loop.

Anthropic's context-engineering post names the techniques agents use, and [Context & memory](../agentic-ai/context-and-memory.md) covers the mechanics. Three of them raise product questions.

- **Load up front, or fetch on demand?** The post describes keeping "lightweight identifiers", such as file paths, stored queries and links, and loading the content only when it's needed. That keeps the window clean but adds steps and delay. Which documents must always be present, and which can wait?
- **What survives compaction?** On long tasks the system summarises old turns to make room. A summary can drop the user's stated constraint. Who decided what the summary must keep, and is it written down?
- **What goes in notes, and what goes to a sub-agent?** The post describes agents writing notes that outlive one window, and sub-agents that do a messy side task in their own clean window and hand back a short result. Which tasks should never run in the main window?

Tool definitions and tool results are context too. A long tool list, or two tools that overlap, adds noise on every step. [Prompting for tools and agents](../prompt-engineering/prompting-for-tools-and-agents.md) shows how to keep tool descriptions clear.

For an agent, the audit question changes. "What did the model see?" becomes "What did it see at step 14, after two compactions?"

## From the show: will bigger windows make compaction pointless?

Frank Lee, whom the episode introduces as Amplitude's principal AI PM, takes a relaxed view of context management for now. In [*Claude Code + Analytics = Vibe PMing*](https://www.youtube.com/watch?v=WK0bZrS8pVs) he first describes Claude Code's compaction, which summarises a thread when it runs low on room. Then he looks ahead.

> "The reality is in like the next few months, a lot of the new models release, they'll probably expand their context windows or have some different mechanisms with an agent client to handle some of that complexity for you."
> — Frank Lee, [*Claude Code + Analytics = Vibe PMing*](https://www.youtube.com/watch?v=WK0bZrS8pVs), The Growth Podcast, around 08:13

That is a forecast, in an episode published in February 2026, and it is a reasonable bet on tooling. This module takes the other side for product decisions, for two reasons. Anthropic's own post says "Waiting for larger context windows might seem like an obvious tactic", and then argues that windows "of all sizes will be subject to context pollution" for the foreseeable future. And Anthropic's API docs, as of December 2026, list 1 million tokens as the largest window on current Claude models, while calling server-side compaction "the primary strategy" for long conversations. Compaction itself is still in beta there, for Claude 4.6 and later models. So even the vendor treats summarising and curating context as ongoing work, whatever the window size.

The two views agree more than they seem to. Lee's second half, about tools that handle the complexity for you, is close to what compaction already is. The disagreement is about who decides what a summary must keep. This lesson's answer is that the product team decides, because a summary that drops the user's constraint is a product bug.

## Auditing a pipeline you didn't build

You don't need to read code to audit the pipeline. Three questions in a working session with the engineering lead expose most gaps.

1. **"Walk me through what the model actually saw the last time this feature answered wrong."** If nobody can produce the assembled input, as opposed to the code, that is the first finding.
2. **"Which of the four boxes changed most recently, and who signed off on it?"** This lesson's judgment is that a ranking tweak or a policy update that shipped without anyone linking it to the AI feature is a frequent cause of a sudden quality drop.
3. **"If this box went stale quietly, how would we find out?"** Ask it once per box. An "I don't know" is a monitoring gap.

## Where it goes wrong

- **The unowned seam:** Every box has an owner, the handoffs don't, and a regression takes weeks to trace because it is nobody's first place to look.
- **Silent staleness:** A source goes out of date with no alert, and the pipeline keeps serving it as current.
- **Debugging the model first:** The team asks "is the model getting worse?" before checking what the model was shown.
- **The lossy summary:** In an agent, compaction drops a rule or a user's constraint, and the agent later acts as if it never existed.

## What to do next

- [ ] Give every stage of your AI feature's pipeline a named person as owner, and name an owner for each handoff too.
- [ ] Ask for the exact assembled input behind one real past failure.
- [ ] Check that each context source has a staleness alert, so a user complaint isn't how you find out.
- [ ] For an agent feature, write down what loads up front, what is fetched on demand, and what compaction must keep.

## Related lessons

- [What is context engineering, for a product leader?](./what-is-context-engineering.md)
- [Technical sense for AI systems](../technical-product-sense/technical-sense-for-ai.md) has the full pipeline mechanics.
- [Context & memory](../agentic-ai/context-and-memory.md) covers compaction, offloading and sub-agents in depth.
- [When memory goes wrong](../memory-and-context/when-memory-goes-wrong.md)
- [Context as a spec-able requirement](./context-as-a-spec-able-requirement.md)

## Sources

- Anthropic, [*Effective context engineering for AI agents*](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents), 29 September 2025, as of 2026-12-11: lightweight identifiers, compaction, structured note-taking, sub-agents with clean context windows, and the passage on waiting for larger context windows.
- Anthropic, [*Context windows*](https://platform.claude.com/docs/en/build-with-claude/context-windows), Claude API docs, as of 2026-12-11: windows of up to 1M tokens depending on the model (200k on other models); server-side compaction as "the primary strategy for context management", in beta for Claude 4.6 and later models.
- The worked example is invented. Its dates, reindex schedule and question volume are assumptions.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
