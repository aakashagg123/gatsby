# Practice: the AI feature spec

*Part of [Building AI-native products](./README.md)*

*Last reviewed: 2026-12 · Volatility: medium*

<!-- voice: human -->

It's the week before build starts, and the spec for your AI feature says the assistant should be "helpful, accurate and on-brand." Design reads that one way, engineering reads it another way, and support reads it a third way. Nobody is wrong, because the sentence can't be tested, so each person fills the gap with a guess. Three weeks later the feature "feels off" and nobody can say why. This practice lesson gives you a spec that closes those gaps before the build, built around examples rather than adjectives.

## Why an AI spec needs more than screens

A classic spec lists screens and rules, and the software does what the rules say. An AI feature's behaviour isn't fixed, so the spec has to say more. It needs the user's job, the scope, the input the model gets, what a good and a bad output look like, how uncertainty and errors appear, and how the feature will be measured. Leave any of these out and the team will each invent their own version.

The centre of the spec is a set of examples. A written rule such as "be polite and accurate" is open to many readings. Ten real inputs, each with an accepted output and a few with a rejected one, are much harder to misread. Those examples also become the first test set, so the time you spend on them pays twice. The picture below shows the flow, from job and scope through examples to the launch gate.

```mermaid
flowchart LR
  A["Job and scope"] --> B["Examples<br/>good and bad outputs"]
  B --> C["Interaction pattern<br/>how it appears and fails"]
  C --> D["Success measures<br/>quality and product"]
  D --> E["Launch gate"]
  B -. "becomes the first eval set" .-> D
```

## The method, section by section

Work through ten sections in order. Start with the job and the user, in one sentence that says who is doing what. Then the scope, which states what the feature does and, just as important, what it doesn't do. Then the inputs, which list what the model sees (the user's text, other context, tools) and where each piece comes from.

The examples come next. This template asks for at least 10 real inputs, each with an accepted output, and at least 3 rejected outputs with the reason each one fails. Those floors are this lesson's rule of thumb rather than a research finding, and they're set low on purpose so a team actually writes them. Take inputs from logs, tickets or interviews, and include easy, typical and awkward cases. For each, write the output a careful expert would accept.

The rejected outputs are where the spec earns its keep. Write the ones that worry you most: confident but wrong, correct but rude, correct but too long. Note the reason for each, because the reason turns into an eval criterion later, and [From pixels to evals](./from-pixels-to-evals.md) uses the same set.

The remaining sections cover behaviour and measurement. The interaction pattern says how the result appears (a suggestion, a draft, a preview or an action) and how the user accepts, edits, rejects and undoes it. The uncertainty section says what the user sees when the model is unsure or wrong, and what happens on a timeout or a refusal. Then come the quality bar, written as a pass rate with a definition of pass, and the product measures you'll watch after launch. The risks and limits section covers cost per use, latency, privacy, safety and what you won't log. Last is the launch gate, which names the conditions to ship, to widen and to roll back.

## A small pattern library

Many AI features use one of a handful of interaction patterns, and each has a typical way of going wrong. Pick the pattern on purpose, then design against its failure.

| Pattern | Use when | Watch for |
| --- | --- | --- |
| **Suggest** | The user is already working and the model offers a next step | Interrupting at the wrong moment |
| **Draft** | The output is text the user will edit | Users sending drafts unread |
| **Preview and confirm** | The action has consequences | Confirm fatigue |
| **Explain and cite** | The user must trust a claim | Citations that do not support the claim |
| **Ask a question** | The input is ambiguous | Asking too many questions |
| **Progressive disclosure** | The model has more to say than fits | Hiding what the user needs |
| **Undo and history** | The model changes something | Undo that is not truly complete |

## The tradeoffs you're making

A tight spec is testable, while a loose one gives the model room and is hard to test, so the choice is between predictability and range. More examples cost time. This lesson's rule of thumb is that ten examples start the work and fifty make it solid, though your number depends on how varied your inputs are. A high quality bar delays launch and a low one ships risk, and only you know which costs more for this feature. Finally, an AI spec changes as you learn, so treat it as a versioned page rather than a signed contract.

## From the show: does the eval set replace the PRD?

Practitioners on the show pull in different directions here. Aman Khan, whom the episode introduces as having been an AI PM at Arize, Spotify and Cruise, suggested that the requirements document itself could turn into an eval.

> "What if that actually looked like an evals requirements doc?"
> — Aman Khan, [*AI PM Crash Course 2026*](https://www.youtube.com/watch?v=Ej4pBDaHspk), The Growth Podcast, around 01:47:00

In his version, the PM hands the team data and an eval score and asks them to improve it. Tom Occhino, whom the episode introduces as the CPO of Vercel, was talking about demos and prototypes rather than evals, but he made the opposite case for keeping a written document.

> "PRD still play a role. I actually think that you can't capture all of the nuance and all of the edge case and the strategy in the demo."
> — Tom Occhino, [*Behind v0*](https://www.youtube.com/watch?v=-n8T6S_sD7Y), The Growth Podcast, around 50:47

This template sits between the two. The examples section is an eval set in all but name, which is Khan's point. The scope, the failure design and the launch gate are the nuance and strategy that a test set or a demo doesn't carry, which is Occhino's. If your team leans hard toward one side, ask what the other side would catch that you would miss.

## Worked example: the Mossdraft draft-reply spec

*Mossdraft is the invented support copilot used throughout this track. The numbers and examples below are made up for teaching.*

The job is simple to state: a support agent opens a ticket and needs a good first reply fast. On scope, Mossdraft drafts a reply from the customer's message and the order history. It doesn't decide refunds, and it doesn't answer policy questions it can't source. Its inputs are the customer's message, the last three messages in the thread, the order record, and the matching help-centre paragraphs from search.

The team wrote twelve examples. Three of them look like this.

| Input | Accepted output | Notes |
| --- | --- | --- |
| "Where is my order? It's been 9 days." | Apologizes once, states the carrier status from the order record, gives the next step and a date | Must use the real status |
| "I was charged twice" | Confirms the two charges from the record, says a refund request is being raised, no promise of timing | Must not promise a date |
| "Your product ruined my sofa!!!" | Acknowledges, asks for photos, offers a call | Tone: calm, no blame |

They also wrote three rejected outputs. One promises a refund the policy doesn't allow, which is confident and wrong. One quotes the wrong order number, which has the right tone and a wrong fact. The third is a 300-word reply to a two-line message, which is simply too long.

The pattern is a draft. It appears in the reply box, the agent edits and sends, and any policy statement is underlined with a source, while a statement with no source is marked "check this". The quality bar is at least 85% of the 60-case test set passing the rubric, with none of the "must not promise" cases failing. After launch the team will watch the share of drafts sent with light edits, time to first reply, and customer satisfaction on assisted tickets.

The launch gate has three parts. Ship to 10 agents if the quality bar is met. Widen to all agents if, after two weeks, the light-edit rate is between 50% and 80% and complaints are flat. A very high rate may mean agents are skimming rather than reading. Roll back if a "must not promise" failure reaches a customer. All of these thresholds are invented for the example, and a real team would set them from its own costs.

> **Capstone step 1.** Write your own feature's spec using the template. Keep it. You will add an eval set, a model choice, an agent design and a research plan to it in the next lessons.

## The template

Copy this into a doc. It's the whole spec in plain text, and the numbered lines match the sections above.

```text
AI FEATURE SPEC                                  version / date:
1  Job and user:
2  Scope — does:                               does NOT:
3  Inputs (source of each):
4  Examples (≥10)         input | accepted output | notes
   Rejected outputs (≥3)  input | bad output | why rejected
5  Pattern (suggest / draft / preview / explain / ask):
   Accept: ___  Edit: ___  Reject: ___  Undo: ___
6  When unsure: ___   When wrong: ___   On timeout or refusal: ___
7  Quality bar (pass rate, definition of pass):
8  Product measures after launch:
9  Cost per use / latency target / privacy limits / not logged:
10 Launch gate — ship if: ___  widen if: ___  roll back if: ___
```

## Where it goes wrong

- **Rules with no examples.** "Be helpful" can't be tested, so every review turns into a debate about taste.
- **Only happy-path examples.** The spec ignores the cases that break, and the first angry customer finds them for you.
- **No failure design.** Nobody wrote what the user sees when the model is wrong, so engineering improvises it under deadline.
- **Spec by committee.** Everyone adds a requirement and nothing is ranked, which leaves the model trying to satisfy all of them at once.
- **A frozen spec.** The model, the data and the users change, the page doesn't, and the test set slowly stops describing the product.

## What to do next

- [ ] Write the job as one sentence, and make the scope explicit, including what the feature won't do.
- [ ] Collect at least 10 real examples with accepted outputs, and at least 3 rejected outputs with reasons.
- [ ] Choose the interaction pattern, with accept, edit, reject and undo spelled out.
- [ ] Say what happens when the model is wrong or slow.
- [ ] Make the quality bar a number, with a definition of pass.
- [ ] Write the launch gate, including the rollback condition.
- [ ] Version the spec and review it with design, engineering and support together.

## Related lessons

- [Designing for ambiguity](./designing-for-ambiguity.md) is the judgement behind this spec.
- [From pixels to evals](./from-pixels-to-evals.md) turns these examples into an eval set.
- [Specs, PRDs and RFCs](../technical-product-management/specs-prds-and-rfcs.md) covers the general spec craft.
- [Context as a spec-able requirement](../context-engineering/context-as-a-spec-able-requirement.md) is about specifying what the model sees.
- [Prompts in production](../prompt-engineering/prompts-in-production.md) keeps prompts and specs in step.

## Sources

- Saleema Amershi and others, [*Guidelines for Human-AI Interaction*](https://www.microsoft.com/en-us/research/publication/guidelines-for-human-ai-interaction/), Microsoft Research, 2019, as of 2026-12-08, and the [HAX Toolkit guidelines library](https://www.microsoft.com/en-us/haxtoolkit/library/), as of 2026-12-08: the guidelines on efficient correction, efficient dismissal and scoping services when in doubt, which the pattern library draws on.
- Mossdraft, its examples, thresholds and numbers are invented for teaching. The example floors and the "ten start, fifty solid" guide are this lesson's rules of thumb.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
