# Why prompt engineering doesn't scale

*Part of [Context engineering for the product leader](./README.md)*

*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

A clever prompt is the fastest way to a working demo. You write an instruction, try five examples, tweak a word, and it works. Then the feature meets real users, and the same prompt starts failing in ways that a tweak fixes for a day. Why does something that worked so well in the demo keep breaking in production?

The answer is that the demo hid three weaknesses that only show up at volume. None of them is a model problem. Each comes from treating an architecture decision as a wording exercise.

## Three ways a prompt-only system breaks

```mermaid
flowchart TB
  P["One tuned prompt"] --> F{"New real-world input"}
  F -->|"same intent,<br/>different phrasing"| FRAGILE["Fragility:<br/>output collapses"]
  F -->|"a genuinely new<br/>scenario"| SCALE["No scale:<br/>needs its own new prompt"]
  F -->|"depends on what<br/>happened earlier"| MEMORY["No memory:<br/>context isn't carried forward"]
  FRAGILE -.->|"patched with<br/>one more example"| P
  SCALE -.->|"patched with<br/>one more prompt"| P
  MEMORY -.->|"patched with<br/>a workaround"| P
```

**Fragility:** A prompt tuned on "how do I request a refund?" may stumble on "can I get my money back if I cancel mid-cycle?" The intent is the same and the words are different. Real inputs are never as clean as the five examples a prompt was tuned on, and a fragile feature tends to wobble just when volume and scrutiny are highest.

**No scale across use cases:** Every new scenario, from drafting a PRD to answering a niche support question, earns its own hand-tuned prompt. That library of one-off strings is operational debt. Someone has to remember which prompt does what, and update all of them when the policy underneath changes.

**No memory:** A prompt answers in isolation unless something else supplies the history. Without it, an AI roadmap assistant can recommend the small and medium-sized business (SMB) segment on Monday and enterprise only on Tuesday, because nothing told it what was decided last week. That is a context problem before it is a memory feature, and [Memory & context](../memory-and-context/README.md) covers how to scope memory once you've decided you need it.

Look at the dotted lines in the diagram. Every patch loops back into the same prompt, and each fix makes the next one more likely, because the gap underneath never closes.

## From the show: a live prompt gets one shot

Teresa Torres, whom the episode introduces as the author of *Continuous Discovery Habits*, puts the difference well in [*Teresa Torres' Step-by-Step Guide to AI Product Discovery*](https://www.youtube.com/watch?v=wGuRuuPuYNQ), an episode of The Growth Podcast. Around 36:17 she contrasts chatting with an assistant, where a weak first prompt is easy to refine in the next turn, with a product. Once a prompt is live in your product, she says, you can't refine it in the moment. It is a one shot, so the prompt has to do the same thing reliably across thousands of instances.

That is why prompt craft alone runs out. In a chat you are the missing context, because you notice the miss and add what was needed. In a product nobody is there to do that, so the context has to arrive through the system.

## Is it a prompt problem or a context problem?

Before rewriting a prompt again, ask which of these four gaps you are looking at.

1. **A missing fact** is a retrieval gap, so fetch the fact rather than asking the model to guess it or carry it in the instructions.
2. **Missing history** is a memory gap, so decide, as a product choice, what should carry forward and for whom.
3. **Missing live state** calls for a tool, because the answer depends on something that is true right now.
4. **Ambiguous wording** is the only one of the four that is a true prompt problem.

This lesson's judgment is that the fourth is often the smallest share, and that many "the prompt is broken" tickets turn out to be one of the first three. That is why rewording the prompt one more time so rarely holds. The worked example shows how to test the judgment on your own tickets.

## Worked example: twenty prompt-fix tickets

*An invented case, with illustrative ticket counts.*

Say your team closed 20 tickets last quarter that were all labelled "prompt fix". You run each one through the four questions above.

| Question | Tickets | What the fix should have been |
| --- | --- | --- |
| 1. Missing fact | 9 | Retrieval: index the new pricing page |
| 2. Missing history | 4 | Memory: carry the user's plan tier across sessions |
| 3. Missing live state | 3 | Tool call: read the account status at answer time |
| 4. Ambiguous wording | 4 | Prompt: rewrite the instruction |

Nine plus four plus three is 16. So 16 of 20 tickets, or 80%, were context gaps wearing a prompt label. Only the last 4 were wording problems. The decision this changes is where next quarter's effort goes: with numbers like these, you fund a retrieval fix and a memory scope before another round of prompt tuning. Your own split will differ, which is the reason to count it.

## What prompt engineering still owns

None of this argues against writing good prompts. The prompt is the part of the context you control most directly. Anthropic's context-engineering post says the instructions should sit at the "right altitude", which it calls "the Goldilocks zone between two common failure modes". One failure is brittle, hard-coded logic that breaks on the first new case. The other is vague advice that assumes the model shares context it doesn't have.

The work splits cleanly between the two. The prompt owns wording, structure and examples, and the [prompt engineering module](../prompt-engineering/README.md) teaches how to write it. The pipeline owns what fills the prompt: retrieved facts, memory and live state come from systems, not from a person typing.

Anthropic also says its latest models are trained for precise instruction following. In this lesson's judgment, that makes a missing fact easier to spot. A model told to answer only from the supplied documents can say the answer isn't there, and that reply is a hint that retrieval failed rather than the wording.

## Where it goes wrong

- **Prompt spaghetti:** A growing, undocumented pile of one-off prompts, each tuned for one complaint, and nobody can say what happens when two of them interact.
- **Whack-a-mole tuning:** Fixing today's failing example breaks yesterday's passing one, because the fix is a wording change with no test suite behind it.
- **Memory as the answer to everything:** "Add memory" becomes the fix for every "the AI seems inconsistent" complaint, when the gap is really retrieval or live state.

## What to do next

- [ ] Run your last three "prompt fix" tickets through the four questions. Count how many were really retrieval, memory or live state.
- [ ] Ask whether anyone can list every prompt in production without going to look.
- [ ] Check that a test suite catches a prompt change that breaks a case that used to pass. The setup is in [Prompts in production](../prompt-engineering/prompts-in-production.md).

## Related lessons

- [What is context engineering, for a product leader?](./what-is-context-engineering.md)
- [The anatomy of a context pipeline](./the-anatomy-of-a-context-pipeline.md)
- [Memory & context for the product leader](../memory-and-context/README.md)
- [Prompt engineering](../prompt-engineering/README.md), the craft this lesson does not replace.
- [Prompting for tools and agents](../prompt-engineering/prompting-for-tools-and-agents.md)

## Sources

- Anthropic, [*Effective context engineering for AI agents*](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents), 29 September 2025, as of 2026-12-11: the "right altitude" and its two failure modes.
- Anthropic, [*Prompting best practices*](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices), Claude API docs, as of 2026-12-11: "Claude's latest models are trained for precise instruction following".
- Teresa Torres's view on live prompts, [*Teresa Torres' Step-by-Step Guide to AI Product Discovery*](https://www.youtube.com/watch?v=wGuRuuPuYNQ), The Growth Podcast, around 36:17. It is described here, not quoted, because the episode's speaker labels were inferred by machine.
- The worked example is invented, and its ticket counts are illustrative.
- Material from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and has not been checked against the audio.
