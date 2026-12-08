# Model intuition

*Part of [Building AI-native products](./README.md)*

*Last reviewed: 2026-10 · Volatility: fast*

<!-- voice: human -->

An engineer shows you a prototype that summarizes customer calls, and it looks great on the five calls in the demo. Then someone asks whether it can also pull out the refund amount the customer mentioned, and the room goes quiet, because nobody knows. That small silence is where model intuition lives. It's a feel for what a model will do before you run it, and the useful version is built from your own tests rather than from a leaderboard or a launch post.

## What model intuition is, and where it comes from

Model intuition tells you which task is easy, which is risky and which is out of reach. It tells you which model to try first, how a change in wording will shift the output, and when the problem needs a different tool altogether. For a product leader, it's the difference between promising a feature with some confidence and promising it on hope.

It isn't magic, and it isn't something you either have or don't. It comes from three habits that anyone can build. The first is probing many models on your own tasks. The second is reading the failures closely enough to name their cause, and the third is tracking the trade-offs between quality, speed and cost as you go.

The reason you have to test is that capability is uneven. A model can do something hard and then fail at something that looks easy. Researchers working with Boston Consulting Group named this the jagged technological frontier, to describe the uneven capabilities of generative AI. [Product sense for AI](../product-sense/product-sense-for-ai.md) and [Capabilities and the jagged frontier](../llms/capabilities-and-the-jagged-frontier.md) cover the study behind the term. For your product, the only way to find where the edge runs is to walk along it with test cases.

Picture the set of tasks as a landscape, with the model's ability as a ragged coastline rather than a smooth line. Some hard tasks sit inside it and some easy-looking tasks sit outside, so you find the coast one probe at a time. The analogy breaks in one way that matters: the coastline moves every time a new model ships, which is why the probing never really ends.

```mermaid
flowchart LR
  A["Task idea"] --> B["Probe on real inputs<br/>easy, typical, awkward"]
  B --> C["Read failures<br/>why did it fail?"]
  C --> D{"Inside the edge?"}
  D -- "yes" --> E["Build, then evaluate"]
  D -- "near it" --> F["Change prompt, context or model"]
  D -- "outside" --> G["Change the task or the tool"]
  F --> B
```

## What models do well and badly

Models tend to be strong at language tasks with fuzzy boundaries, such as drafting, summarizing, rewriting, classifying, extracting, translating and explaining. They tend to be weaker at exact arithmetic without a tool, long chains of strict logic, facts they weren't trained on, and tasks where one tiny error ruins the result. They can also sound sure when they're wrong. Treat this as a starting map, because your own inputs will move some tasks from one side to the other.

## The dials: quality, speed, cost and effort

A larger model usually answers better, slower and at a higher price. A smaller one is faster and cheaper, and it fails sooner on hard cases. Many current models add another control on the same model, called **reasoning effort**. A lower setting spends fewer tokens and answers faster, while a higher setting thinks longer and costs more.

Anthropic's documentation tells teams to run an effort sweep on their own evals rather than carrying a setting over from an earlier model, and it notes that the default level differs between models. So "which model" and "which effort" are really one decision. A model choice is a position on those dials, and the product sets it. A reply drafted while a support agent waits has to be fast, while an overnight report can afford to be slow. [Choosing a model](../llms/choosing-a-model.md) goes further.

## Three levers when the model falls short

When a model falls short, there are three levers, roughly in order of cost. Prompts and examples are cheap and fast, and they fix format, tone and many mistakes. Retrieval and context give the model the facts it lacks, which fixes missing knowledge. Tuning changes the model itself, which can give consistent behaviour but costs the most and is the slowest to redo. Anthropic's agent guidance makes a similar point in general form: find the simplest solution and add complexity only when you need it. [Prompting vs. RAG vs. fine-tuning](../llms/prompting-vs-rag-vs-finetuning.md) covers the decision in depth.

The trap is reaching for the expensive lever first. A team that tunes a model to fix what was really a retrieval bug spends weeks and gets a model that's still missing the facts.

## Reading failures

A failure has a cause, and naming it tells you the fix. Common causes are a missing fact, a misread instruction, context that was too long or messy, a task that needed a tool, and a question with no clear answer. "The model is bad" tells you nothing you can act on. "It lacked the refund policy in 7 of 18 failures" tells you to fix retrieval before you shop for a bigger model.

Models also change. New versions arrive often and behaviour shifts with them, so a prompt that worked on one model may fail on the next. Keep your probe set, and re-run it on every new model you consider.

## From the show: keep the evals that fail

Ankur Goyal, who runs the evals company Braintrust, makes a point that sounds backwards at first.

> "If you only have evals that succeed, then you don't know what problems there are."
> — Ankur Goyal, [*Evals are the new PRD*](https://www.youtube.com/watch?v=71qvIkO9d_A), The Growth Podcast, around 00:48

A probe set where everything passes has stopped teaching you anything. The cases a model fails today are your map of the edge, and they're the first thing to re-run when a new model ships. Aman Khan adds a warning about the advice that piles up around each model.

> "Those prompting guides, a lot of them, they do end up getting out of date when there's a new model"
> — Aman Khan, [*AI PM Crash Course 2026*](https://www.youtube.com/watch?v=Ej4pBDaHspk), The Growth Podcast, around 01:02:41

Shuhao Zhang, a CPO at an AI company, put the underlying uncertainty plainly. He says he doesn't know what models will be able to do in six months, which is the honest position for you too.

> "But we are also in this amazing world when we don't really know what the models can do in six months."
> — Shuhao Zhang, [*How to Ship to Production with AI Agents*](https://www.youtube.com/watch?v=-xQPRlk7VRE), The Growth Podcast, around 55:19

## Worked example: Mossdraft finds its edge

*Mossdraft is the invented support copilot used throughout this track. All numbers are made up for teaching.*

The Mossdraft team probed a mid-size model on 60 real tickets: 20 easy, 25 typical and 15 awkward. Pass rates were 95%, 72% and 33%. In counts, that's 19 of 20 easy tickets, 18 of 25 typical and 5 of 15 awkward, so 1 + 7 + 10 = 18 tickets failed. The team sorted those 18 failures into four causes: 7 missing policy facts, 5 misread instructions, 3 wrong order details, and 3 where the right answer was "ask the customer".

That told the team three things. The model was fine for easy and typical tickets, so the feature was viable. Policy facts were the biggest gap, so retrieval would help more than a bigger model. And for awkward tickets, the right design was to ask a question rather than guess. The team added policy retrieval and an "ask first" rule, and a re-run lifted typical tickets to 21 of 25 (84%) and awkward ones to 8 of 15 (53%).

They also did two things that are easy to skip. They wrote a one-line limit into the spec, *Mossdraft does not handle multi-order disputes*, and they kept the seven awkward tickets that still failed in the probe set. Those failing cases are the first thing they'll run when the next model comes out.

## The model boundary log

Keep one of these per feature. It's short on purpose, so it actually gets updated.

```text
Task:                                   Date:       Model + version:   Effort:
Probe inputs (n = ___): easy ___  typical ___  awkward ___
Pass rate by group:   easy ___%  typical ___%  awkward ___%
Failure causes (count, should add up to total failures):
  missing fact ___   misread instruction ___   too much context ___
  needs a tool ___   no clear answer ___      other ___
Fix tried:             Prompt / context / model / tool / change the task
Result after fix:
Still failing (keep these, re-run on every new model):
"This model cannot do ..." (update the running list):
Re-test due:
```

## Where it goes wrong

- **Demo bias.** The team picks a model from five hand-picked prompts, and the first week of real traffic finds the gaps.
- **Brand loyalty.** One vendor gets every task, including ones another model handles better or cheaper.
- **Treating fluency as correctness.** A smooth answer isn't a true one, and reviewers skim smooth answers.
- **Ignoring cost until the bill.** Quality is tested at one model and effort setting, then shipped at another.
- **No re-test.** A model update changes behaviour and nobody notices until a customer does.
- **Fixing the wrong layer.** The team tunes a model to fix a retrieval bug.

## What to do next

- [ ] Probe on real inputs, split into easy, typical and awkward, not on demo prompts.
- [ ] Sort failures by cause, and check the counts add up.
- [ ] Place each candidate on the quality, speed, cost and effort dials.
- [ ] Try prompt and context fixes before tuning.
- [ ] Keep a written list of what the model can't do, and put it in the spec.
- [ ] Keep the failing cases, and re-run them on every new model.

## Related lessons

- [Practice: probing and choosing models](./model-intuition-practice.md) runs the probe and the bake-off.
- [Capabilities and the jagged frontier](../llms/capabilities-and-the-jagged-frontier.md) covers the idea in depth.
- [Product sense for AI](../product-sense/product-sense-for-ai.md) covers the study behind the jagged frontier.
- [Choosing a model](../llms/choosing-a-model.md) compares candidates.
- [Prompt engineering](../prompt-engineering/README.md) is the working skill.
- [Variants and reading a model card](../transformers/variants-and-reading-a-model-card.md) explains what a spec sheet tells you.

## Sources

- [Back to the Beginnings of AI at Work](https://aiinstitute.hbs.edu/?p=29980), aiinstitute.hbs.edu, posted 9 April 2026, as of 2026-12-08: describes the "jagged technological frontier" concept from a 2023 Harvard Business School working paper by Dell'Acqua and others, introduced to describe the uneven capabilities of generative AI. The working paper itself was not opened.
- Anthropic, [Effort](https://platform.claude.com/docs/en/build-with-claude/effort), Claude Platform docs, as of 2026-12-08: what the effort setting controls, that the default level differs by model, and the advice to run an effort sweep on your own evals rather than carry settings over from an earlier model.
- Anthropic, [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents), 19 December 2024, as of 2026-12-08: the advice to find the simplest solution and add complexity only when needed.
- Mossdraft and its numbers are invented for teaching.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
