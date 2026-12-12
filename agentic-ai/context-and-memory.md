# Context & memory

*Part of [Agentic AI for the AI PM](./README.md)*
*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

A user tells your research agent at the start of a long task: "Only use sources from the last two years." Forty steps later, it hands back a report built on a 2019 study. Nobody changed the model, and nobody changed the prompt. So where did the instruction go?

A model has no memory between calls. On any step, an agent's whole "mind" is what sits in its **context window**: the instructions, the conversation, the tool results and anything it retrieved. That window is finite, every token in it is paid for on every step, and the user's early instruction is now buried under thirty-nine steps of tool output. This lesson is about deciding what goes in the window, what comes out, and what the agent should remember after the session ends.

## The memory hierarchy

Agents are built around a simple hierarchy. The window is fast, small working memory. Behind it sit larger, cheaper stores that the agent reaches into when it needs them.

```mermaid
flowchart TB
  subgraph WINDOW["Context window — working memory (per step, paid every step)"]
    SYS["Instructions<br/>(system prompt)"]
    HIST["Recent turns &<br/>tool results"]
    JIT["Retrieved snippets<br/>(just-in-time)"]
  end
  subgraph EXT["External memory — big, cheap, durable"]
    CORP["Knowledge corpora<br/>docs, code, tickets"]
    NOTES["Agent notes & scratchpads<br/>plans, progress files"]
    PROF["Persistent memory<br/>profiles, preferences,<br/>learned procedures"]
  end
  CORP -->|"retrieval / search"| JIT
  NOTES -->|"reread when needed"| HIST
  PROF -->|"loaded at session start"| SYS
  HIST -->|"compaction: summarize,<br/>drop stale tool output"| NOTES
  HIST -->|"write-back: 'remember this'"| PROF
```

- **Working memory (the window):** everything the model can see right now. It's paid for on every step, so a bloated window multiplies cost across the whole loop. It also gets less reliable as it fills. Chroma's "context rot" study in July 2025 tested 18 models and found that performance fell as input grew longer, even on tasks that were simple on purpose. A big window gives you headroom. It isn't a plan.
- **Retrieval:** instead of loading everything, the agent fetches what this step needs. Classic retrieval-augmented generation (RAG) searches an index of documents. Many agents also search the way a person would, with search and file tools, which fits the loop well. [Retrieval as memory](../memory-and-context/retrieval-as-memory.md) compares the designs.
- **Notes and scratchpads:** on long tasks, agents write their plan and progress to a file and reread it, like a person with a notebook. Notes survive when old turns are summarised, and you can open and read them, which makes them one of the easiest forms of memory to debug.
- **Persistent memory:** what lasts across sessions, such as user preferences or "how we did this last time". It's the feature users love and the one that gets you in trouble. It needs a retention rule, a place users can see and edit it, and a hard boundary between customers.

## Keeping the window clean

The naive approach is to append everything, forever. It fails in a predictable way, so teams use a handful of techniques.

- **Compaction:** when the window nears its limit, summarise the oldest turns and replace them with the summary. It's cheap and it loses detail. Deciding what to keep (decisions, constraints, open questions) and what to drop (raw tool output, dead ends) is a product call. A summary that drops the user's constraint is the bug from the opening of this lesson.
- **Tool-result hygiene:** tool output is often the biggest polluter. Trim or summarise it at the source, and keep a pointer such as "full results in file X" instead of the whole payload ([Tools & function calling](./tools-and-function-calling.md)).
- **Offloading:** move state out of the window. Write the plan to a file, keep the checklist in a task tool, and store big intermediate data as files. The window should hold pointers and the current working set.
- **Sub-agent isolation:** hand a messy side task, such as a deep search or a huge log, to a [sub-agent](./multi-agent-and-protocols.md) with its own window, and take back only its conclusion.
- **Anchoring instructions:** durable rules about tone, limits and safety belong in the system prompt, which survives compaction. Don't count on a remark the user made at turn 3 still being visible at turn 60.

People disagree about how long all this will matter. Some practitioners expect bigger windows and smarter tools to handle much of it for you. Anthropic's own guidance argues that windows of every size will suffer from clutter for the foreseeable future, at least where the strongest agent performance is wanted. [The anatomy of a context pipeline](../context-engineering/the-anatomy-of-a-context-pipeline.md) sets out both sides with sources. This lesson's view is that, whoever is right about window size, someone still has to decide what a summary must keep, and that someone is the product team.

## From the show: loading context on purpose

You can also add context deliberately at the start of a session, rather than hoping the agent finds it. James McAulay shows this in his growth system on The Growth Podcast.

> "And I've set up a session hook so that when you start Claude, every time it's basically reminding you of your goals."
> — James McAulay, [*Claude Code for Growth: Complete Masterclass with James McAulay*](https://www.youtube.com/watch?v=FTbkpiKWLKw), The Growth Podcast, around 10:56

The mechanism he's describing is real and simple. Claude Code's hooks documentation describes a `SessionStart` hook that runs when a session begins or resumes. Whatever text the hook prints becomes context the model can see. That puts a small amount of high-value context, such as this quarter's goals, in front of the agent every time, without stuffing everything else in with it. The cost is that it loads on every session, so keep it short.

## What "the agent remembers me" really means

Product memory is three features wearing one name, and they need separate specs.

- **Session memory** ("it remembers what we said an hour ago") is the window plus compaction.
- **User memory** ("it knows my preferences") is a stored profile. It needs consent, a place users can see it, and edit and delete. Decide what's worth remembering, because a model left to write its own memories may save trivia.
- **Organisational memory** ("it knows how we do things here") is shared procedures and knowledge. The boundary between customers is the wall that holds everything up. A leak across users or companies is the memory feature's worst failure.

[Session, user & organizational memory](../memory-and-context/session-user-and-organizational-memory.md) goes deeper on each.

## Worked example: what a long task costs

*An invented example. The token sizes, step count and price are assumed.*

Say an agent starts each run with 3,000 tokens of instructions and task. Each step adds about 2,500 tokens of tool results, and the agent re-reads the whole window on every step. So step 1 reads 3,000 tokens, step 2 reads 5,500, and step *i* reads 3,000 + 2,500 × (*i* − 1).

Over 40 steps the fixed part is 40 × 3,000 = 120,000 tokens. The growing part is 2,500 × (0 + 1 + ... + 39). The sum 0 + 1 + ... + 39 is 39 × 40 ÷ 2 = 780, so the growing part is 2,500 × 780 = 1,950,000 tokens.

| Design | Tokens read over 40 steps | Cost at $3 per million input tokens |
| --- | --- | --- |
| Raw tool results kept | 120,000 + 1,950,000 = 2,070,000 | $6.21 |
| Tool results trimmed to 500 tokens | 120,000 + 500 × 780 = 510,000 | $1.53 |

Trimming tool results at the source cuts this run's cost by about three quarters, and it leaves the user's instruction far less buried. The cost is that a trimmed result can drop the detail a later step needed, so the tool should keep the full result somewhere the agent can fetch it. Notice too that cost grows faster than task length here: double the steps and the raw design costs nearly four times as much.

## Where it goes wrong

- **Context stuffing:** "the window holds a million tokens, so put everything in." Cost multiplies per step, quality drops quietly, and nobody can say what the agent actually used.
- **Losing the fact that mattered:** the summary drops the user's constraint, and the agent cheerfully breaks it twenty steps later.
- **Goldfish agents:** no notes and no offloading, so every session starts from zero and users retype context forever.
- **Hoarder memory:** stored memory piles up stale, wrong or sensitive facts, with no expiry and no way for users to fix them.
- **The leaky tenant:** memory or retrieval crosses a boundary between users or companies. One "why does it know *that*?" costs more trust than the feature ever earned.

## What to do next

- [ ] For a long task, ask the team what is in the window at step 40, what was summarised, and who decided what a summary keeps.
- [ ] Check whether tool results are trimmed at the source or pasted in whole.
- [ ] Ask whether the agent writes its plan and progress to notes on long work.
- [ ] For stored memory, find out what's kept, where users can see and delete it, when it expires, and what enforces the boundary between customers.
- [ ] Ask for the context cost per task, and how it grows as tasks get longer.

## Related lessons

- [The anatomy of a context pipeline](../context-engineering/the-anatomy-of-a-context-pipeline.md) covers context assembly and the compaction debate.
- [Retrieval as memory](../memory-and-context/retrieval-as-memory.md)
- [Session, user & organizational memory](../memory-and-context/session-user-and-organizational-memory.md)
- [When memory goes wrong](../memory-and-context/when-memory-goes-wrong.md)
- [Multi-agent systems & protocols](./multi-agent-and-protocols.md)

## Sources

- Chroma, [*Context Rot: How Increasing Input Tokens Impacts LLM Performance*](https://www.trychroma.com/research/context-rot), 14 July 2025. Tested 18 models. Performance fell as input grew, on tasks kept simple on purpose. As of 2026-12-12.
- Anthropic, [*Effective context engineering for AI agents*](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents), 29 September 2025. Argues that context windows of all sizes will be subject to context pollution. As of 2026-12-12.
- Claude Code documentation, [*Hooks reference*](https://code.claude.com/docs/en/hooks). `SessionStart` runs when a session begins or resumes, and its plain-text output is added as context. As of 2026-12-12.
- James McAulay's session hook, [*Claude Code for Growth: Complete Masterclass with James McAulay*](https://www.youtube.com/watch?v=FTbkpiKWLKw), The Growth Podcast, around 10:56.
- The worked example is invented. Its token sizes, step count and the $3 per million tokens price are assumptions.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
