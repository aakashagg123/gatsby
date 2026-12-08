# Designing for ambiguity

*Part of [Building AI-native products](./README.md)*

*Last reviewed: 2026-12 · Volatility: medium*

<!-- voice: human -->

Your team ships an AI assistant with a friendly empty box that says "Ask me anything." The demo went well, because the person giving it knew exactly what to type. Then real users arrive. They type "help", get three paragraphs of general advice, and close the panel, and the usage chart flattens after the first week. Nothing in the model changed between the demo and the launch. What changed is who had to do the design work, and with an empty box, it was the user.

## What changes when the input is free text

In classic software, the designer decides every step. The user picks from a menu, and the system does what the menu says. In an AI-native product, the user says what they want in their own words and the model decides how to respond. The input is ambiguous, and the output is uncertain. The design job moves from drawing fixed flows to shaping a space of possible conversations, and that space needs edges.

This lesson argues for four moves. Start from the user's job rather than from the model's power. Be opinionated, choosing defaults, scope and a point of view instead of offering a blank box. Design for being wrong, which means showing uncertainty, making correction cheap and keeping the user in control. And match the interface to the task, because chat suits open exploration while a button, a form or a suggestion suits a task with a known shape.

A useful picture is a funnel of intent. Every request starts as a cloud of possible meanings. The interface narrows that cloud in stages, by what it offers, by what it asks and by what it shows back. A good design narrows quickly and cheaply, and it leaves the user in charge of the last step. The picture breaks down for truly open exploration, where the user doesn't want to be narrowed yet, and that is exactly the case where chat earns its place.

```mermaid
flowchart LR
  A["User job<br/>what they are trying to get done"] --> B["Opinionated start<br/>defaults, examples, scope"]
  B --> C["Open input<br/>free text or voice"]
  C --> D["Model response<br/>uncertain by nature"]
  D --> E["Check and correct<br/>preview, edit, undo"]
  E -. "feedback" .-> B
```

## Start from the job, then fit the model

List the jobs users hire your product for. Then ask, for each one, whether a language model is the right tool. A model is good at open-ended text, summaries, drafts and fuzzy matching. It's a poor fit for exact arithmetic, strict rules and anything where one wrong answer is costly and can't be checked. [Capabilities and the jagged frontier](../llms/capabilities-and-the-jagged-frontier.md) shows where those edges tend to sit.

The output of this step is a sentence you can defend in a review. "Agents need a first reply drafted in seconds" is a job. "Use AI in support" isn't, because it names the tool and leaves the job blank.

## Be opinionated

An opinionated product makes choices the user would otherwise have to make. It states its scope, saying what the feature is for and what it is not for. It picks defaults for tone, length and format that fit the job. It offers starting points, such as examples and suggested actions, so nobody faces a blank box. And it has a point of view, preferring one way of doing the job and making that way easy.

Each of these choices costs something. Scope turns away some users with a valid request, defaults will be wrong for someone, and a point of view can feel bossy to an expert. Those costs are usually smaller than the cost of an empty box, though they're real, so write down who you are disappointing on purpose.

## Choose the interface for the task

Chat is one interface among several, and it's often not the right one. The table below is this lesson's rough guide, not a law.

| Task shape | Better interface |
| --- | --- |
| Open exploration, unclear goal | Conversation |
| Repeated task with a known shape | A button, a form or a template that calls the model behind the scenes |
| Editing something that exists | In-place suggestions the user accepts or rejects |
| Co-creating an artifact, such as a document, a plan or a design | A canvas that holds the artifact, with chat beside it as a tool |
| A decision with consequences | A preview and a confirmation step |
| Background work | A status view and a summary at the end |

The co-creation row matters more than it looks. A long thread is a poor place to build something, because each answer pushes the last one off the screen. The user also can't point at the paragraph they want changed. Putting the artifact at the centre and treating chat as one way to edit it gives the user something stable to work on.

## Design uncertainty on purpose

The model will sometimes be wrong, and it will sound sure when it is. Microsoft's research on human-AI interaction proposed 18 guidelines, and several apply directly here. Make clear what the system can do and how well it can do it. Support efficient correction, scope services when in doubt, and make clear why the system did what it did.

In practice that turns into three habits. Show what the system knows by citing sources, showing the input it used and saying when it's guessing. Make correction cheap, with one click to edit, regenerate or undo. And degrade gracefully, so that when the system is unsure it asks a short question or narrows the task instead of guessing.

Latency belongs in the same conversation. A model can take seconds to answer, and a wait with no feedback feels like failure. So stream the answer, show what the system is doing, or offer a fast first result and a better one later. Each of those costs engineering time and some complexity in the interface, which is why it has to be in the spec rather than left for later.

## From the show: chat as a tool, not the interface

Elizabeth Laraki, in an episode on AI product design, made the case that chat should be one tool inside a product rather than the whole product.

> "I think the more we can sort of position chat as a tool versus chat as the interface."
> — Elizabeth Laraki, [*Crash Course in AI Product Design*](https://www.youtube.com/watch?v=83ajrVQDowc), The Growth Podcast, around 40:34

Her reason is the one behind the canvas row in the table above.

> "I think one of the biggest constraints with chat is that it gives you a linear output."
> — Elizabeth Laraki, [*Crash Course in AI Product Design*](https://www.youtube.com/watch?v=83ajrVQDowc), The Growth Podcast, around 38:36

Frank Lee, whom the episode introduces as a principal AI PM at Amplitude, told a story about the blank-box problem in his own product. Users building an agent didn't know what to ask it for, and he described the fix as starter prompts.

> "They're not sure like what knobs they can turn when they're creating an agent."
> — Frank Lee, [*Claude Code + Analytics = Vibe PMing*](https://www.youtube.com/watch?v=WK0bZrS8pVs), The Growth Podcast, around 28:22

By his account, agent creation conversion improved a lot once the starter prompts went in. That's one team's report rather than a study, though it matches the funnel idea: a good starting point does part of the narrowing for the user. Claire Vo adds the latency side, asking how long somebody will have to wait and what feedback tells them the AI is working.

> "So you really have to work with how long is somebody going to have to wait, set expectations? How do you create feedback that the AI is thinking or working for?"
> — Claire Vo, [*PM is Dead. So Now What?*](https://www.youtube.com/watch?v=EZQUrQzd280), The Growth Podcast, around 01:01:38

## Worked example: Mossdraft, an invented support copilot

*Mossdraft is an invented product used throughout this track. It helps support agents at a mid-size online retailer. It's a teaching composite, not a real company, and every detail below is made up.*

Mossdraft's first prototype was a chat box in the corner of the ticket screen that said "Ask Mossdraft anything." In testing, agents typed things like "help" and "what do I say", and the answers came back long and general. Few agents tried it twice, which is the empty-box pattern from the opening.

The team ran an ambiguity audit. The job turned out to be narrow: draft a first reply to a customer ticket. The model was good at tone and structure and weak at policy details, so the team made three changes. First, scope: Mossdraft does one thing at first, drafting a reply, and it doesn't answer policy questions. Second, a starting point: when an agent opens a ticket, a draft is already there with a one-line reason, "Drafted from the customer's message and the order history."

Third, uncertainty and correction. Any sentence that states a policy is underlined, with a link to the source paragraph, and a policy sentence with no source is marked "check this". One click regenerates the draft and one keystroke undoes an edit. The chat box stayed as a secondary tool for open questions, while the primary path became a pre-made draft the agent could accept, edit or discard. What did the team give up? Agents who wanted to ask free-form policy questions lost the feature they had asked for. The team accepted that trade for a reply path that worked on day one.

## The ambiguity audit

Fill this in for one feature before anyone draws a screen. As a rough estimate it takes about half an hour, and it surfaces the decisions that a blank box would hand to users.

```text
Feature:
User job (one sentence):
What the model is good at here:        What it is bad at here:
What we will NOT do (scope):
Starting point the user sees first:
Three ways the input can be ambiguous:
  1.
  2.
  3.
For each: ask, assume or scope down?
How the user sees uncertainty:
How the user corrects a wrong result (steps):
How the user undoes an action:
Wait time (p50, p95) and what the user sees meanwhile:
```

## Where it goes wrong

- **The blank box.** Users don't know what to ask, so they ask vague questions, get vague answers and leave. You see it as a steep drop between first and second use.
- **Capability theatre.** The demo shows the best case and hides the limits, so the first real failure feels like a betrayal.
- **Chat for everything.** A task with a clear shape is forced through conversation, and users retype the same request every day.
- **Silent errors.** A wrong answer looks right and carries no cue to check it, so the error reaches a customer before anyone notices.
- **No undo.** The model acts and the user can't reverse it, which teaches users to stop using the feature for anything that matters.
- **A wait with no feedback.** The user leaves before the answer arrives, and the logs show abandoned requests that look like successes.

## What to do next

- [ ] Write the user's job in one sentence, and say where the model is weak for that job.
- [ ] State the scope, including what the feature will not do and who that disappoints.
- [ ] Give the user a starting point, a draft or a set of examples, instead of a blank box.
- [ ] Decide for each likely ambiguity whether to ask, assume or narrow, and write the choice down.
- [ ] Show uncertainty, and make correction a single step.
- [ ] Make every action reversible, or confirm it first.
- [ ] Design the wait, with streaming or visible progress, and put the p95 wait in the spec.

## Related lessons

- [Practice: the AI feature spec](./ux-practice-the-ai-feature-spec.md) turns this audit into a spec.
- [Model intuition](./model-intuition.md) helps you know where the model is weak.
- [Probabilistic software](../generative-ai/probabilistic-software.md) explains why the output varies.
- [Product sense for AI](../product-sense/product-sense-for-ai.md) covers judgement about what to build.
- [Context engineering](../context-engineering/README.md) is about giving the model what it needs to be right.

## Sources

- Saleema Amershi and others, [*Guidelines for Human-AI Interaction*](https://www.microsoft.com/en-us/research/publication/guidelines-for-human-ai-interaction/), presented at the 2019 Conference on Human Factors in Computing Systems (CHI); Microsoft Research publication page, as of 2026-12-08: proposes 18 guidelines for human-AI interaction.
- Microsoft, [HAX Toolkit guidelines library](https://www.microsoft.com/en-us/haxtoolkit/library/), as of 2026-12-08: the guideline titles quoted above, including G1 "Make clear what the system can do", G2 "Make clear how well the system can do what it can do", G9 "Support efficient correction", G10 "Scope services when in doubt" and G11 "Make clear why the system did what it did".
- Mossdraft, the retailer and every detail in the worked example are invented for teaching.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
