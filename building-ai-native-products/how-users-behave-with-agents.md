# How users behave with agents

*Part of [Building AI-native products](./README.md)*

*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

Two support agents on the same team use the same AI drafting tool. One sends almost every draft without reading it, and the other rewrites every draft from scratch. The tool is identical, its accuracy is identical, and yet one person ships its mistakes while the other gets none of its value. Neither of them is behaving strangely, because this is what people do with an agent. This lesson is about those behaviours and the design choices that shape them.

## Delegation changes behaviour

People don't use an agent the way they use a button. A button does one known thing, while an agent does something that depends on judgement, so the user has to decide how far to trust it. That changes behaviour in fairly predictable ways. Users delegate a task and then check it, or fail to. They form a mental model of what the agent can do, which is often wrong. And their trust swings, rising too high after a few good results and falling too low after one bad one.

The aim this lesson uses is **calibrated trust**, where the user relies on the agent about as much as it deserves on each kind of task. Two errors pull away from it. **Over-reliance** means accepting output without checking it. **Under-reliance** means ignoring a good agent, or redoing its work. Your product can nudge users toward the middle through what it shows, what it asks and how it fails.

```mermaid
flowchart LR
  A["Delegate<br/>user hands off a task"] --> B["Supervise<br/>watch, sample or ignore"]
  B --> C["Judge the result<br/>accept, fix or redo"]
  C --> D["Update trust<br/>up, down or calibrated"]
  D --> A
```

Each cycle changes how the user delegates the next time. The product shapes that loop through its signals, such as previews, sources, confidence cues, progress views and easy ways to correct.

## How users delegate, and what they believe

Users tend to pick tasks to hand off by risk and by effort. They start with low-risk tasks to test the agent, and if it does well they hand off more. They often delegate vague goals and expect the agent to fill in the details, which is why a good clarifying question helps. Some users never delegate the tasks where the agent would help most, simply because nobody told them it could.

Behind each choice is a mental model, meaning the user's picture of what the agent knows and can do. It's built from the first few interactions and from what the product says about itself. A model that's too generous ("it knows everything about my account") leads to over-reliance, while one that's too narrow ("it only writes emails") leads to missed value. The interface does much of the shaping, through what it shows about scope, sources and limits.

Trust moves with experience. A run of good results raises it, sometimes past what the agent deserves, and one memorable failure can drop it sharply. The goal isn't high trust or low trust. It's trust that matches reliability, task by task.

## What supervision looks like

When users supervise an agent, a few patterns show up. Spot-checking means reading a sample, which works if the sample is random and the user stays alert. Rubber-stamping means approving without reading, and it's common when the agent is usually right. Redoing means repeating the agent's work to be sure, which removes the benefit entirely. Intervening early means stopping the agent when it looks off, and it needs visible progress to work at all. Complacency is the slow one, where attention fades as the agent proves reliable, just when a rare error would hurt most.

Real usage data from coding agents shows these patterns at scale. Anthropic reported in March 2026 that users of Claude Code accept 93% of manual permission prompts. It describes the result as approval fatigue, where people stop paying close attention to what they approve. In a February 2026 study of Claude Code sessions, about 20% of new users' sessions used full auto-approve, rising to over 40% by around 750 sessions. Interruptions also rose, from 5% of turns for users with around 10 sessions to about 9% for experienced users.

Anthropic's reading is that new users tend to approve each action before it runs. Experienced users let the agent work and step in when something goes wrong, which Anthropic describes as a form of active monitoring. It also notes that Claude Code's defaults require approving each action, so part of the shift may simply be users changing their settings. Treat this as one product's data rather than a law of behaviour. The design lesson this course draws is that a prompt on every action doesn't keep people alert. Give users visible progress and an easy way to interrupt, and keep approval for the few actions that carry real risk.

## What the product can do

Show the work. Sources, steps and inputs let users check quickly, and checking that takes seconds actually happens. Make errors visible by marking uncertain parts instead of hiding failures. Vary scrutiny with risk, asking for closer review only on actions with real impact. Give honest feedback on reliability, because a line such as "correct on 92% of past tickets of this type" (an illustrative cue) calibrates better than a confident tone. And keep users able to do the task themselves, because skills fade when the agent does everything and faded skills can't catch errors.

Users also work with agents in a few recurring ways. With an **assistant**, the user drives and the agent suggests. With a **delegate**, the agent drives and the user checks. With a **collaborator**, both iterate on the same thing. Each needs different controls: an assistant needs fast suggestions, a delegate needs reports and checks, and a collaborator needs shared state and easy back-and-forth.

## The tradeoffs

Showing more of the work builds trust and adds noise, so pick what to show by what users actually check. Some friction keeps users alert, and too much sends them away. A confident tone feels good, though it fails badly when the agent is wrong. And automation trades against skill, because doing more for the user can weaken their ability to catch the errors that remain.

## From the show: trust is earned and easily lost

Matt Arbesfeld, whom the episode introduces as the founder and CEO of LogRocket, described what happens to trust after a few wrong answers.

> "And you start to lose trust in the data. [...] You don't really believe it unless it cites something for you."
> — Matt Arbesfeld, [*15 Steps to Build a $100M+ AI Company*](https://www.youtube.com/watch?v=LofdaeSJiLs), The Growth Podcast, around 45:02

Anthony Maggio, whom the episode introduces as Airtable's head of product when it was recorded, described the answer his team chose: show the plan, the tables it reads and the sources.

> "We really want our users to be able to trust the output. So we try to show a lot of the work."
> — Anthony Maggio, [*We Built an AI Agent to Automate PM in 73 mins*](https://www.youtube.com/watch?v=vh-urCCJhTs), The Growth Podcast, around 15:37

Meng To described where trust starts for a new user, which is the reason the first sessions matter so much.

> "This is when you're a new user you don't trust the ai yet you know your level of trust is like zero to 100 at the beginning is more like zero and then eventually you learn to trust"
> — Meng To, [*The PM's Guide to AI Design that isn't Slop*](https://www.youtube.com/watch?v=tTTG1Nn-kkw), The Growth Podcast, around 28:15

## Worked example: Mossdraft users learn to trust a draft

*Mossdraft is the invented support copilot used throughout this track. The behaviours, quotes and numbers are made up for teaching.*

The Mossdraft team studied how support agents used drafts, and within three weeks two patterns appeared. Some agents sent 95% of drafts unedited, and a reviewer found a wrong order detail in 4% of those. Other agents rewrote every draft from scratch and saved no time at all.

The trust map showed the gap. Agents believed Mossdraft "knows the order system", while in fact it only saw the fields passed to it. The team made three changes. A source line under each factual sentence let agents check in seconds. A confidence cue marked drafts that relied on missing data. And a weekly note showed each agent how often a sent draft turned out to be wrong. A typical note read "In 12 of the 300 drafts you sent, we later found a wrong detail," which is the same 4% rate made personal.

Rubber-stamping fell from 95% of drafts sent unedited to 71%, and the rewrite-everything agents began to accept clean drafts. The team kept one rule as well: refund approvals are never summarized. Each one shows the full card, because complacency around money is costly, and the cost of that rule is a slower approval on every refund.

## The trust and supervision map

Fill this in for each task your agent does. The gap line is the one that matters most.

```text
Task:                         Risk if wrong (L/M/H):
What users believe the agent can do (from interviews / copy):
What it can really do (from evals):          Gap:
Expected supervision: spot-check / rubber-stamp / redo / watch live
What we show: sources ___ steps ___ confidence cue ___ past accuracy ___
How a wrong result becomes visible:
Signals to track: edit rate ___ override rate ___ time to approve ___ undo rate ___
Over-reliance risk (H/M/L) and control:        Under-reliance risk (H/M/L) and control:
```

## Where it goes wrong

- **Over-reliance.** Users send agent output unread, and its errors reach customers under their name.
- **Under-reliance.** Users redo or ignore good output, so the product costs money and saves no time.
- **Trust cliffs.** One visible error ends use, often in the first week.
- **Complacency.** Review quality falls as the agent improves, so the rare error gets through.
- **A wrong mental model.** Users expect abilities the agent doesn't have, and blame it when it can't deliver.
- **Hidden failures.** The agent fails quietly, so users never learn its limits.

## What to do next

- [ ] Find out what users believe the agent can do from interviews, not from your own copy.
- [ ] Write down the gap between belief and ability.
- [ ] Make the interface show sources, steps and uncertainty.
- [ ] Track edit, override, undo and time to approve.
- [ ] Keep high-risk review deliberate, and drop approval prompts on low-risk actions.
- [ ] Give users feedback on the agent's real accuracy.
- [ ] Watch for complacency over months, not only at launch.

## Related lessons

- [Practice: researching agent interactions](./researching-agent-interactions.md) gives methods for finding these behaviours.
- [Designing agentic flows](./designing-agentic-flows.md) covers the controls the user sees.
- [Practice: the agent spec and risk register](./agentic-flows-practice.md) covers approval design.
- [User research](../product-sense/user-research.md) is the general craft.
- [Cognitive empathy](../product-sense/cognitive-empathy.md) is about seeing the product as the user does.
- [Agentic AI as a product](../agentic-ai/agentic-ai-as-a-product.md) gives the product view of agents.

## Sources

- Saleema Amershi and others, [*Guidelines for Human-AI Interaction*](https://www.microsoft.com/en-us/research/publication/guidelines-for-human-ai-interaction/), Microsoft Research, 2019, and the [HAX Toolkit guidelines library](https://www.microsoft.com/en-us/haxtoolkit/library/), both as of 2026-12-08: guidelines such as "Make clear how well the system can do what it can do" and "Make clear why the system did what it did".
- Anthropic, [Measuring AI agent autonomy in practice](https://www.anthropic.com/research/measuring-agent-autonomy), 18 February 2026, as of 2026-12-08: auto-approve rising from roughly 20% of new users' sessions to over 40% by 750 sessions, interruptions rising from 5% to about 9% of turns, the default-settings caveat, and Anthropic's reading of active monitoring.
- Anthropic, [Claude Code auto mode](https://www.anthropic.com/engineering/claude-code-auto-mode), 25 March 2026, as of 2026-12-08: users accept 93% of manual permission prompts, and approval fatigue.
- Mossdraft and the behaviours, quotes and numbers above are invented for teaching. "Calibrated trust" is the term this lesson uses.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
