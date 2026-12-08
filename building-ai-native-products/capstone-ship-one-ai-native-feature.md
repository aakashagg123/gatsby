# Capstone: ship one AI-native feature

*Part of [Building AI-native products](./README.md)*

*Last reviewed: 2026-12 · Volatility: medium*

<!-- voice: human -->

It's launch review, and every team brings its best slide. Design shows a polished draft view, the ML lead shows a model that tops the internal bake-off, and the eval dashboard is green. Then someone asks whether the bad-day scenarios from the agent spec are in the eval set, and nobody is sure. Each piece is strong on its own. What this capstone checks is whether the pieces agree with each other, because the gaps between them are where a launch tends to break.

## Five artifacts, one plan

Each practice lesson gave you one artifact. Together they're the plan for shipping a feature: a spec, a model choice, an eval set and log, an agent spec with a risk register, and a research plan. This capstone puts them in order, checks that they agree, and ends with a **launch gate**, a short list of conditions that must be true before you ship, before you widen, and that trigger a rollback.

The point is to see the five skills as one system. The spec sets the job, and model intuition says what's possible. Evals show whether it works, the agent design bounds what it can do, and user research shows what happens when real people use it. A gap in any one of them tends to show up in the others, usually at the worst moment.

```mermaid
flowchart TB
  A["1 Spec and UX"] --> G["Launch gate"]
  B["2 Model choice"] --> G
  C["3 Eval set and log"] --> G
  D["4 Agent spec and risks"] --> G
  E["5 Research plan"] --> G
  G --> H["Ship small"]
  H --> I["Widen on evidence"]
  I -. "rollback condition met" .-> J["Roll back"]
```

### Assemble the plan

Put the artifacts on one page each, in order. First the spec from [Practice: the AI feature spec](./ux-practice-the-ai-feature-spec.md), then the model decision record from [Practice: probing and choosing models](./model-intuition-practice.md). Next come the eval set, tally and hill-climb log from [Practice: hill climbing](./hill-climbing-in-practice.md), and the agent spec, risk register and approval cards from [Practice: the agent spec and risk register](./agentic-flows-practice.md). Last is the research plan and its findings from [Practice: researching agent interactions](./researching-agent-interactions.md).

### Check the joints

Read across the artifacts and look for places where they disagree. The table lists the six joints worth checking every time.

| Joint | Question |
| --- | --- |
| Spec and evals | Does every spec example appear in the eval set? Does the quality bar match the eval's definition of pass? |
| Model and evals | Was the model chosen on the same inputs and rubric that the evals use? |
| Evals and agent | Do the agent's bad-day scenarios exist as eval cases? |
| Agent and research | Do the approval cards match what research says users read? |
| Research and spec | Did each finding change the spec, the evals or the register? |
| All and cost | Are cost per use and latency within the targets in the spec? |

### Write the launch gate

A gate has three parts, and each needs numbers. **Ship** to a small group when the quality bar is met on the holdout, no must-not-fail case fails, the limits and kill switch work in the sandbox, and the register has no open high-impact risk without a control. **Widen** to more users when, after a set period, quality signals hold, severe incidents are zero, approval and edit rates are in range, and research shows no sign of over-reliance. **Roll back** on any severe incident, a quality signal below a floor, cost or latency beyond a limit, or a finding of harm.

### Plan the first month

Name an owner for each check, and set dates for the first readout, the first eval refresh and the first research round after launch. Decide who can pull the kill switch without asking anyone. That last decision feels small in a planning meeting, though it decides how long a bad night lasts.

## The tradeoffs

Shipping early gets you real data, and skipping the gate gets you incidents. So the usual answer is to ship small behind a gate rather than to choose between speed and safety. One gate per stage keeps decisions honest, at the cost of more meetings. A named owner for each check acts, while a team tends to wait for someone else. And a useful plan beats a perfect one, because one page per artifact is enough to find the gaps.

## From the show: launch early, or get accuracy first?

Practitioners on the show disagree about how much quality you need before a launch. Marily Nika, whom the episode introduces as an AI PM at Google, argued against waiting for perfection, describing a minimum viable quality and a gated early release.

> "But the pitfall is thinking that you need to be perfect in order to launch."
> — Marily Nika, [*How to Become and Succeed as an AI Product Manager in 2026*](https://www.youtube.com/watch?v=GQd54gFtQJE), The Growth Podcast, around 01:04:07

> "Just gate something, tell people, hey, this is only for a few trusted folks, and we need your feedback, there's going to be hallucinations."
> — Marily Nika, [*How to Become and Succeed as an AI Product Manager in 2026*](https://www.youtube.com/watch?v=GQd54gFtQJE), The Growth Podcast, around 01:04:07

Matt Arbesfeld, whom the episode introduces as the founder and CEO of LogRocket, put the weight on the other side. In the same answer, he described how users stop trusting a product after it gets things wrong.

> "So building very accurate AI products and ensuring that accuracy before you launch it too widely, I'd say is the biggest challenge we've run into with AI."
> — Matt Arbesfeld, [*15 Steps to Build a $100M+ AI Company*](https://www.youtube.com/watch?v=LofdaeSJiLs), The Growth Podcast, around 45:02

Read closely, the two views fit together, and the launch gate is how. Nika's gated release is the "ship small" step, to trusted users who know it will make mistakes. Arbesfeld's warning is about launching "too widely", which is the "widen" step, and that's where the gate should demand evidence of accuracy. Where you set each bar depends on how much a wrong answer costs your users and how quickly a lost user comes back.

## Worked example: Mossdraft goes to ten agents

*Mossdraft is the invented support copilot used throughout this track. All details and numbers are made up for teaching.*

The Mossdraft team assembled its five artifacts and found three gaps. The spec's must-not-fail cases weren't all in the eval set, so they added four, which took the must-not-fail list from the 8 used in the bake-off to 12. The refund agent's "crash repeats a refund" scenario had a control but no test, so they ran it. And research showed that agents skimmed the approval card, so they moved the order id to the top in bold.

There was also a gap in the numbers. The hill-climbing log ended at a holdout of 46 of 60 (77%), well short of the 85% quality bar in the spec. Three more rounds followed: better retrieval of order history, a fix for orders with several items, and a shorter opening line. The holdout rose to 52 of 60, which is 86.7% and clears the bar. The team logged each round the same way as before, with fixed and broken counts.

The gate read as follows. **Ship** to 10 agents if the holdout is at least 85% (51 of 60 or better), none of the 12 must-not-fail cases fails, and the sandbox bad-day tests pass. **Widen** to all agents after two weeks if the light-edit rate is between 50% and 80% (a very high rate may mean skimming), there are no severe incidents, and a diary round shows no new over-reliance. **Roll back** on any wrong refund, a holdout score under 80% (fewer than 48 of 60), p95 latency over 3 seconds, or cost over $6 per 1,000 drafts. The support lead owned the kill switch and could pull it alone.

After two weeks the light-edit rate was 88%, above the range. The team didn't widen on schedule. It added the random-confirmation step from the research round first, then widened once the rate came back inside the range. That delay cost two weeks of wider use, and the gate made the call without a debate.

> **Capstone step 6.** Fill in the launch gate for your own feature. Run the joints check. Write down the weakest skill and what you will do about it.

## The template

This is the launch gate. One page, filled in before the review.

```text
FEATURE:                         OWNER:                        DATE:
Joints checked (✓ / gap):  spec↔evals ___  model↔evals ___  evals↔agent ___  agent↔research ___  research↔spec ___  cost ___
SHIP to ___ users if:   holdout ≥ ___%   must-not-fail = 0   limits tested ___   no open high risk ___
WIDEN after ___ weeks if:  quality ≥ ___%   severe incidents = 0   edit rate ___–___%   no over-reliance signal
ROLL BACK if:  any severe incident / quality < ___% / cost > $___ / latency p95 > ___ s / harm finding
Kill switch: owner ___   can pull without asking: yes / no
First-month checks: readout ___  eval refresh ___  research round ___
```

## Where it goes wrong

- **A plan in pieces.** The artifacts disagree with each other, and nobody reads across them.
- **A gate as ritual.** The conditions have no numbers, so every launch passes.
- **No rollback rule.** Rollback needs a debate in the middle of an incident.
- **No owner.** Nobody runs the first-month checks, and the readout never happens.
- **Evidence from the team only.** No outside users try it before widening.

## What to do next

- [ ] Put all five artifacts on one page each, in order.
- [ ] Check the six joints and list every gap.
- [ ] Give the gate numbers for ship, widen and roll back.
- [ ] Give each check an owner and a date.
- [ ] Decide who can pull the kill switch without asking.
- [ ] Name the weakest skill, with a plan to fix it before launch.

## Related lessons

- [Practice: the AI feature spec](./ux-practice-the-ai-feature-spec.md) is the first artifact.
- [Practice: probing and choosing models](./model-intuition-practice.md) gives the model decision.
- [Practice: hill climbing](./hill-climbing-in-practice.md) gives the eval set and log.
- [Practice: the agent spec and risk register](./agentic-flows-practice.md) gives the agent design.
- [Launches, rollouts and migrations](../technical-product-management/launches-rollouts-and-migrations.md) covers general launch craft.

## Sources

- This lesson combines the artifacts of the earlier lessons, and their sources are listed there.
- Mossdraft and its gate are invented for teaching.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
