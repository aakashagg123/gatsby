# Prompting & in-context learning

*Part of [LLMs for the product leader](./README.md)*
*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

Your support lead tells you the model is "just bad at tagging tickets." It files billing questions under bugs and calls angry customers "neutral." Someone suggests switching vendors, and someone else suggests fine-tuning. Before either of those, open the prompt and read it. If it says something like "Tag this ticket," with no categories defined and no examples, the model isn't failing at your task. It's guessing at a task you never fully described.

A **prompt** is everything you send the model before it starts predicting: instructions, examples and the request itself. How you write it can change the quality of what comes back a great deal, with no change to the model. This lesson covers why that works, the few habits that carry most of the benefit, and one trap that makes a prompt look better than it is.

## A new temp who forgets everything

Imagine handing a task to a very capable temporary worker who has never seen your business and will forget everything the moment the task ends. Say "handle this" and you'll get an inconsistent result. Give them a specific instruction and a couple of worked examples, and you'll get something close to what an experienced employee would produce. The temp didn't get smarter between those two cases. You gave them more to work with, inside the one chance they have.

Where the analogy breaks is memory. A real temp who does the job twice gets better the second time. The model doesn't: every request starts from zero, so whatever made the first one work has to be in the prompt again.

```mermaid
flowchart TB
  subgraph WEAK["A vague prompt"]
    W1["'Summarize this.'"] --> W2["Model guesses length,<br/>tone, and focus"]
    W2 --> W3["Inconsistent,<br/>sometimes off-target output"]
  end
  subgraph STRONG["A specific prompt with examples"]
    S1["Clear instruction:<br/>audience, length, tone,<br/>plus 2 worked examples"] --> S2["Model matches the<br/>demonstrated pattern"]
    S2 --> S3["Consistent output,<br/>closer to what you want"]
  end
```

## In-context learning: teaching without training

The model you call today is frozen, and nothing you say changes its weights. Yet it can still pick up a task within a single request, from what you show it. That's **in-context learning**, and it comes in a few common shapes.

**Zero-shot** means you describe the task with no examples and the model attempts it directly. **Few-shot** means you show a handful of examples done correctly, and the model follows the pattern for the new case. **Chain-of-thought** means asking the model to work through its reasoning before it gives a final answer, which often helps on tasks with several logical steps. None of these retrain anything. They're all ways to use the one request you have more effectively.

## The habits that carry most of the benefit

**Be specific** about the audience, the format, the length and any constraints. A model can't read intent from what you left unsaid; it can only guess, and guesses vary. For the tickets, that means listing the tags and saying what each one means.

**Show the task as well as describing it.** A few well-chosen examples of the exact input and output you want usually beat a longer description in the abstract. Anthropic suggests three to five examples for best results. They should be relevant to your real inputs and diverse enough that the model doesn't copy an accidental pattern, like always picking the first tag. Wrap them in clear tags, so the model can tell them apart from your instructions.

**Let it reason before it gives the answer.** For anything with more than one logical step, reasoning first and answering last tends to give better answers. Many current models now do this themselves (see [reasoning models](./what-is-an-llm.md#reasoning-models-more-tokens-before-the-answer)). Anthropic's guidance for those models is to prefer a general instruction such as "think thoroughly" over a hand-written step list. If the reasoning still looks too shallow, the lever is usually the effort setting, not a longer prompt; Anthropic's effort page says exactly that for Opus 4.7. Asking for step-by-step working in the prompt is the fallback for when thinking is off. Examples also shape how a thinking model reasons, so a worked example that shows the method helps twice.

## When the output must follow a format, constrain it

If software reads the answer, a prompt that says "reply in JSON" is a request, not a guarantee. Anthropic offers **structured outputs**, a feature designed to hold a response to a given schema. Its guidance also says to try asking the model to follow your output structure, ideally with retries. For a classification task like ticket tags, it suggests a tool with a fixed list of allowed values, or structured outputs.

Two older tricks no longer work everywhere. A prefilled final assistant turn returns a 400 error on Claude 4.6 and later models. Forced tool use is rejected on Opus 5.5, Sonnet 5.5, Fable 5.2, Mythos 5.2, Fable 5.1 and Mythos 5.1, where Anthropic points you to strict tool use or structured outputs instead. So prompt tips copied from 2023 may not even run on today's API. Ask your team which method the feature uses, and what happens when the format check fails.

## Worked example: tagging 100 tickets, and a score that lied

*An invented example: the ticket counts and scores are assumed, for illustration.*

Say your team sets aside 100 real support tickets, each tagged by a senior agent, and never uses them for anything except scoring. That set is called a **held-out set**.

1. **Zero-shot:** the prompt lists the six tags with a one-line definition each. The model tags 71 of the 100 correctly.
2. **Four-shot:** the team adds four example tickets from last month, each with its correct tag, chosen to cover the confusing pairs: billing versus bug, and frustrated versus neutral. The score rises to 86 of 100, a gain of 15 tickets.
3. **The leak:** a month later, someone wants a bigger gain. They copy 20 tickets from the held-out set into the prompt as examples, because those are the hard ones. The score then rises to 88 of 100.

Look at the 88 more closely. The 20 copied tickets have their answers sitting in the prompt, so the model gets all 20 right. On the other 80 tickets it gets 68 right, which is 85 percent, about where the four-shot prompt already was. The two extra points came from handing the model the answers, so 88 tells you nothing about how the prompt will do on next week's tickets. The fix is cheap: keep the examples and the test set separate, and when you need more examples, pull them from a different month.

## From the show: show it, but don't show it the test

Jyothi Nookula, a former AI PM at Netflix, Amazon and Meta, makes the case for examples over description in her walk through prompt engineering.

> "So instead of trying to describe what you want in abstract terms, you could show AI concrete examples of ideal interactions."
> — Jyothi Nookula, [*AI PM at Netflix, Amazon and Meta - Here's How to Become an AI PM (Fundamentals + Job Search)*](https://www.youtube.com/watch?v=RlsOGvrpEsw), The Growth Podcast, around 46:19

Hamel Husain describes the trap from the worked example, which he says came from a real client. The team had a test set of cases it wanted to do well on, and then this happened.

> "you use the same data as few shot examples in your prompt. So that is a hilariously kind of straightforward way of overfitting because you have given the LLM the answer directly in the prompt."
> — Hamel Husain, [*The PM’s Role in AI Evals: Step-by-Step*](https://www.youtube.com/watch?v=g_3LJ2QBOQE), The Growth Podcast, around 33:42

**Overfitting**, in his words on the show, means you've improved against data that doesn't generalize. Read the two quotes together and you get the rule: examples are your strongest cheap lever, and they must never come from the set you grade with.

## Why this is a product skill

A prompt is closer to a piece of copy than a line of code. Its wording and structure shape what a user experiences, and small changes can have an outsized effect. Yet prompts often get written once by whoever built the first version and are never revisited. Treat the prompt as a product artifact: version it, test changes against the held-out set, and improve it the way you'd improve a key screen. It costs no new infrastructure and no model change. What it does cost is the discipline of keeping a clean test set, and someone's time to read the failures.

## Where it goes wrong

- **Vague by default:** the first draft ships with no examples and no stated constraints, and every inconsistency is blamed on the model.
- **Describing a pattern instead of showing it:** a formatting or classification task is explained in the abstract when a few examples would make it obvious.
- **Examples leak into the test set:** few-shot examples are drawn from the same tickets the team scores against, and the score goes up while real quality doesn't.
- **Relying on the prompt for a hard format rule:** the schema is requested in prose and whatever comes back is parsed, with no constraint and no retry.
- **Using tricks the API no longer accepts:** a prefill or a forced tool call from an old guide returns an error on a current model.
- **Calling the prompt finished:** nobody revisits it after launch, even as real traffic shows where it falls short.

## Under the hood: a few-shot prompt with tags

Here is a sketch of what the ticket prompt might look like. The tags keep examples apart from instructions, and the examples cover the confusing pairs.

```text
You tag customer support tickets. Use exactly one tag from:
billing, bug, account, feature_request, praise, other.
billing = charges, refunds, invoices. bug = the product did something wrong.

<examples>
<example>
<ticket>I was charged twice for March.</ticket>
<tag>billing</tag>
</example>
<example>
<ticket>Export to CSV crashes the app every time.</ticket>
<tag>bug</tag>
</example>
</examples>

<ticket>{ticket_text}</ticket>
```

In production, the tag would come back through a tool with an enum of the six values, or through structured outputs, rather than as free text.

## What to do next

- [ ] Read the prompt behind your weakest AI feature. Check that it states the audience, the format, the length and the constraints.
- [ ] Add three to five examples that cover the cases the feature gets wrong, and measure the change on a held-out set.
- [ ] Check where the examples came from, and if any came from the test set, replace them and rescore.
- [ ] If code parses the output, move to a schema constraint with a retry path.
- [ ] Put prompt changes on the roadmap as tested releases, not one-off edits.

## Related lessons

- [Fine-tuning vs. ICL vs. RAG vs. distillation](../content/06-strategy-tradeoffs/finetune-vs-icl-vs-rag.md): the engineering-depth comparison of when in-context learning is the right tool.
- [Few-shot, chain-of-thought and self-consistency](../prompt-engineering/few-shot-cot-self-consistency.md) in the Prompt engineering track goes deeper on each technique.
- [Structured output](../content/02-reliable-outputs/structured-output.md): holding a response to a schema.
- [Temperature, sampling & determinism](./temperature-sampling-and-determinism.md): the other lever that shapes what comes back from the same prompt.
- [Planning & reasoning](../agentic-ai/planning-and-reasoning.md): chain-of-thought inside an agent's loop.

## Sources

- Anthropic, Claude documentation,
  [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices):
  examples that are relevant, diverse and wrapped in `<example>` tags, with 3–5 for best
  results; multishot examples shape thinking; general instructions such as "think thoroughly"
  over prescriptive steps; manual step-by-step prompting as a fallback when thinking is off;
  structured outputs designed to constrain responses to a schema, and tools with an enum field
  for classification. As of 2026-12-12.
- Anthropic, Claude documentation,
  [Effort](https://platform.claude.com/docs/en/build-with-claude/effort): for Opus 4.7, if reasoning
  on complex problems looks shallow, raise effort rather than prompting around it. As of 2026-12-12.
- Anthropic, Claude documentation,
  [Thinking](https://platform.claude.com/docs/en/build-with-claude/thinking): prefilled final
  assistant turns return a 400 error on Claude 4.6 and later; forced tool use returns a 400 error
  on Opus 5.5, Sonnet 5.5, Fable 5.2, Mythos 5.2, Fable 5.1 and Mythos 5.1, which should use strict
  tool use or structured outputs instead. As of 2026-12-12.
- The ticket set, its tags and every score in the worked example are invented. The prompt in
  Under the hood is a sketch.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
