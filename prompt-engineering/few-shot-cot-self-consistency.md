# Few-shot, chain-of-thought, and self-consistency

*Part of [Prompt engineering, from productivity to coding agents](./README.md)*

## TL;DR

Three techniques from the research literature reliably lift model quality on tasks
that are harder than "reword this paragraph." **Few-shot** — showing the model a few
worked input-output pairs before the real input — lifts consistency on classification,
extraction, and any task with a house style words can't fully describe.
**Chain-of-thought** (CoT), from Wei et al. 2022, asks the model to reason step by
step before answering, and lifts accuracy on math, logic, and multi-hop reasoning.
**Self-consistency**, from Wang et al. 2022, samples several answers and takes the
majority, at the cost of running the same prompt several times. Each has a specific
job, a specific cost, and a specific failure mode. Beginner-level prompts often work
without them. Anything harder than pattern-matching against training data usually
needs one.

> 🎯 **For the AI PM (or coding-agent user)**
>
> **Why it matters** — Modern models often do CoT internally on hard problems (the
> reasoning-model class does it by default), but you still need to know when the
> technique earns its cost — and when few-shot gives you a bigger lift than a bigger
> model.
>
> **What it changes in your decisions** — Before you upgrade to a more expensive
> model, you first try three worked examples and step-by-step reasoning. Cheaper,
> faster, often enough.
>
> **Ask yourself** — *"Have I actually shown this model what the right answer looks
> like, or have I only described it in words?"*
>
> **Risk if ignored** — You pay for a bigger model to solve a problem a smaller model
> with three examples would have handled. Or you ship a reasoning-heavy feature that
> silently fabricates answers when a two-line "think step by step" would have caught
> the error.

## The three techniques

```mermaid
flowchart TB
  BASE["Baseline prompt<br/>instructions only"] --> FS["Few-shot<br/>+ 1-5 worked examples"]
  BASE --> COT["Chain-of-thought<br/>+ 'think step by step'"]
  FS & COT --> SC["Self-consistency<br/>sample N times,<br/>take majority answer"]
  BASE -.->|"harder problem"| FS
  FS -.->|"multi-step reasoning"| COT
  COT -.->|"stakes justify N calls"| SC
```

Read the diagram as a decision ladder. Start with the baseline prompt. When
consistency slips, add few-shot examples. When the problem involves multi-step
reasoning, add chain-of-thought. When the stakes justify running the same call
several times, add self-consistency on top.

## Few-shot: show, don't tell

The pattern is simple. Put 1-5 worked examples between the instructions and the
input, each labeled clearly:

```
<examples>
<example>
<input>Meeting notes: "Team agreed to ship v2 by Q3. Anna will draft the plan by Friday."</input>
<output>{"action_items": [{"owner": "Anna", "task": "draft the plan", "due": "Friday"}]}</output>
</example>
<example>
<input>Meeting notes: "We discussed the roadmap. No decisions."</input>
<output>{"action_items": []}</output>
</example>
</examples>

<input>{{USER_INPUT}}</input>
```

Four lessons from practice:

- **Cover the edges.** One example of the happy path, one of a common edge case
  (empty result, malformed input), one of a case you'd otherwise expect the model to
  get wrong. In our judgment, a few well-chosen examples teach more than many random ones.
- **Match the format exactly.** If the output should be JSON, the example outputs
  are JSON. If it should be a paragraph, they're paragraphs. Format drift in
  examples produces format drift in outputs.
- **Vary the examples on purpose.** If every example ends the same way or has the same
  length, the model copies that accident. Change the length, the topic, and the
  difficulty from one example to the next. Wrap each one in `<example>` tags so the
  model can tell examples from instructions.
- **More is not always better.** Anthropic suggests 3 to 5 examples as a starting
  point. Past that you spend tokens, and the gain varies by task. Test on your own
  cases to find the knee.

Few-shot works because it's a shorthand for a specification that would be tedious to
write. The model interpolates between the examples. The right examples define the
right interpolation.

## Chain-of-thought: reason step by step

Two 2022 papers set up this technique. Wei et al. showed that worked examples with
visible reasoning steps lift accuracy on math and logic problems. Kojima et al. then
showed that no examples are needed: appending "let's think step by step" to a prompt
gave a large gain on the same kind of task.

The mechanism, roughly: the model is a next-token predictor. When it commits to an
answer first, it has no way to backtrack. When it commits to reasoning first, each
step in the reasoning constrains the next, and the final answer inherits the
constraint.

Two flavours:

- **Zero-shot CoT** (Kojima et al.). Add "think step by step before answering" to the
  prompt. No examples needed. Works on many tasks; often not enough on the hardest
  ones.
- **Few-shot CoT** (Wei et al.). Provide examples where the *output* itself shows
  step-by-step reasoning ending in the answer. Stronger; requires the effort of
  writing worked reasoning traces.

A concrete shape:

> Think step by step. Show your reasoning. Then give the final answer inside
> `<answer>...</answer>`.

The `<answer>` tag lets the calling code parse just the answer while the reasoning
trace is available for debugging and evaluation.

**A note on reasoning models.** Reasoning-tuned models think before they answer.
OpenAI's [reasoning guide](https://developers.openai.com/api/docs/guides/reasoning)
says its reasoning models use internal reasoning tokens before they respond (as of
2026-12-09). Claude with thinking turned on works the same way. Explicit "think step by step" prompts are less
necessary on these models, and sometimes counterproductive, since the model has
already been trained to reason. OpenAI's guide for reasoning models says to avoid
chain-of-thought prompts. A 2025 Wharton study (Meincke, Mollick and colleagues)
found the same pattern: step-by-step prompting added little accuracy on reasoning
models, and it cost 20 to 80 percent more time. Treat the study's exact figures as
a snapshot of the models it tested.

On current Claude models, you steer thinking with settings, not with prompt phrases:

- **Adaptive thinking.** The model decides when and how much to think. This replaces
  the older manual thinking budget. On Claude 4.7 and later, setting `budget_tokens`
  returns an error. On some current models, thinking is always on, so you cannot turn
  it off. Anthropic's [models overview](https://platform.claude.com/docs/en/about-claude/models/overview)
  lists Fable 5.2 and Opus 5.5 this way (as of 2026-12-09).
- **Do not ask for the reasoning in the reply.** Anthropic's guide says to remove
  prompt lines that make the model write out its reasoning as a stand-in for thinking.
  On Opus 5.5, such a request can be declined with a `reasoning_extraction` refusal.
  Read the reasoning from the summarized thinking blocks instead. You can still ask
  for a short explanation of the answer.
- **The `effort` setting.** It controls how deep the model thinks. Lower it if
  responses are slow or costly. Raise it for hard tasks.
- **Prompt guidance for triggering.** If the model thinks more often than you want,
  which can happen with large system prompts, you can add a sentence that tells it
  to think only when a task needs multi-step reasoning.

The technique still applies to non-reasoning models, and to cases where you need the
reasoning trace visible in the output.

## Self-consistency: sample and vote

Wang et al. (2022) showed that on reasoning tasks, running the same prompt N times
with a nonzero temperature, then taking the majority answer, beats a single
greedy chain-of-thought answer. The intuition: the model's
"single answer" is one sample from a distribution. Sampling several and voting
approximates the mode of the distribution, which is often closer to correct than
any one sample.

The cost is real: N calls instead of 1. Reserve self-consistency for:

- High-stakes decisions where a wrong answer is expensive.
- Structured problems (math, code, extraction) where "majority" is well-defined.
- Cases where you can't verify the answer another way.

Don't reach for it on open-ended generation (essays, creative writing) — there's no
majority to vote on.

## Tradeoffs

- **Few-shot vs. bigger model.** A few good examples can sometimes let a smaller,
  cheaper model do the job. Try them before you upgrade tiers.
- **CoT vs. latency.** Chain-of-thought lengthens outputs. If your product has a
  strict latency budget and the reasoning trace isn't needed, use a reasoning-tuned
  model that thinks internally instead of prompting for visible steps.
- **Self-consistency vs. cost.** N× the calls is N× the token bill. Fine for a batch
  overnight; painful for a real-time feature at scale.
- **Explicit CoT vs. reasoning models.** With a reasoning-tuned model, extra
  "think step by step" prompting sometimes hurts. Test both. Then tune the effort
  setting before you add more prompt text.

## Failure modes

- **Examples that don't represent the input distribution.** Three cheerful,
  well-formed examples produce a model that fails on the first messy real input.
  Draw examples from real user inputs, not synthetic ones.
- **Format drift in few-shot.** Your examples end in a period, the real output
  doesn't. The one you didn't notice contaminated the rest.
- **CoT that hallucinates the reasoning.** The model produces plausible-looking
  steps that don't actually support the answer. Chain-of-thought is more legible,
  not more truthful. Anthropic's 2025 study of reasoning models (Claude 3.7 Sonnet and
  DeepSeek R1) found that, when a hint had changed the answer, the written reasoning
  mentioned the hint only about 25 percent (Claude) and 39 percent (R1) of the time.
  Verify the answer, not the trace.
- **Self-consistency on the wrong task.** Voting on an essay doesn't make it
  better. It makes it more expensive.
- **Few-shot that leaks answers.** Your example inputs happen to be from your eval
  set. You are now measuring memorization, not generalization.

## Practitioner checklist

- [ ] For any task the model handles inconsistently: have I tried 3-5 worked
      examples before assuming the model can't do it?
- [ ] For reasoning-heavy tasks: does my prompt ask for step-by-step reasoning, or
      am I using a reasoning-tuned model where the trace is internal?
- [ ] For high-stakes decisions: is self-consistency (N samples, majority vote)
      worth the cost, or am I gambling on one call?
- [ ] Do my few-shot examples cover the edges (empty result, malformed input, hard
      case) — not just three variants of the happy path?
- [ ] Are my few-shot inputs drawn from real user data, and disjoint from my
      evaluation set?

## Related lessons

- [The anatomy of a prompt](./the-anatomy-of-a-prompt.md)
- [Structured prompting: XML, delimiters, scaffolds](./structured-prompting.md)
- [Prompt chaining and multi-step workflows](./prompt-chaining-and-workflows.md)
- [TPM for AI products](../technical-product-management/tpm-for-ai-products.md) — the
  eval-driven discipline that decides whether a technique earned its cost.

## Sources

All opened 2026-12-09.

- Wei et al., [Chain-of-Thought Prompting Elicits Reasoning in Large Language Models](https://arxiv.org/abs/2201.11903), 2022.
- Kojima et al., [Large Language Models are Zero-Shot Reasoners](https://arxiv.org/abs/2205.11916), 2022.
- Wang et al., [Self-Consistency Improves Chain of Thought Reasoning in Language Models](https://arxiv.org/abs/2203.11171), 2022.
- Meincke, Mollick, Mollick and Shapiro, [Prompting Science Report 2: The Decreasing Value of Chain of Thought in Prompting](https://arxiv.org/abs/2506.07142), Wharton, 2025.
- OpenAI, [Reasoning models](https://developers.openai.com/api/docs/guides/reasoning) and [Reasoning best practices](https://developers.openai.com/api/docs/guides/reasoning-best-practices).
- Anthropic, [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices) and [Models overview](https://platform.claude.com/docs/en/about-claude/models/overview).
- Anthropic, [Reasoning models don't always say what they think](https://www.anthropic.com/research/reasoning-models-dont-say-think), 3 April 2025.
