# Practice: probing and choosing models

*Part of [Building AI-native products](./README.md)*

*Last reviewed: 2026-10 · Volatility: fast*

<!-- voice: human -->

Your engineering lead wants the newest large model for the feature, finance has asked what it will cost per user, and a designer is worried the replies take too long. Everyone in the meeting has an opinion and nobody has numbers. This practice lesson gives you two small experiments that turn that meeting into a decision. A **probe** finds where a model fails on your task, and a **bake-off** compares candidate models on quality, speed and cost with the same inputs. Both take a day or two, need no code and produce evidence you can show a team.

## The method

The rules fit in a few sentences. Use real inputs, and use the same inputs for every model. Score with a written rubric that you fix before you compare models, and record the cause of each failure. Then choose the cheapest option that meets your quality bar, and write down what would make you change your mind.

The picture is the same test with three numbers. Give every candidate the same inputs, measure quality, latency and cost, and read the three numbers against your constraints rather than against each other. A model that wins on quality and blows the latency budget hasn't won anything.

```mermaid
flowchart LR
  A["Probe set<br/>same inputs for all"] --> B["Candidate models"]
  B --> C["Quality<br/>rubric pass rate"]
  B --> D["Latency<br/>p50 and p95"]
  B --> E["Cost<br/>per 1,000 uses"]
  C --> F["Decision<br/>cheapest that meets the bar"]
  D --> F
  E --> F
```

### Build the probe set

Collect real inputs and split them into easy, typical and awkward, making sure the cases that worry you are in there. This lesson's rule of thumb is 40 to 60 cases, which is enough to catch big gaps in a day of work, though it won't separate two models that are close. Don't tune your prompt on these cases and then judge on them, because the score will flatter you. Keep a fresh set aside for the final check.

### Write the rubric, then freeze it

For each case, define what a pass looks like. Use two or three yes-or-no checks rather than a score out of ten, such as "uses the real order status", "does not promise a refund" and "under 120 words". Binary checks are easier to apply the same way each time, and two reviewers are more likely to agree on them.

Expect the rubric to change while you're still reading outputs, because looking at data shows you failure types you hadn't thought of. That's healthy during exploration. The rule is to finish that drafting on a first look at the data, then freeze the rubric before you score the models you're comparing, so every candidate is judged by the same rules.

### Run and score

Run each model with the same prompt and the same inputs. Score blind if you can, hiding which model wrote which output, and record pass or fail with a failure cause for each fail. Write down the reasoning-effort setting for each run, and try at least two levels on your leading candidate. If the task is open-ended, run each case more than once, because a single run can mislead.

### Measure speed and cost

Measure time to the first token and time to the full answer, at the median and at the 95th percentile. Count input and output tokens, and include thinking tokens, which Anthropic bills as output tokens even when the visible answer is short. Multiply by the price and express cost per 1,000 uses, using real token counts from your runs rather than a guess from the price list.

### Decide, and name a fallback

Write the constraints first: the quality bar, the latency the user will tolerate and the cost per use the business can pay. Pick the cheapest model that meets all three. If none does, decide whether to change the task, the prompt or the context, not only the model.

Then name a fallback model, ideally from a different provider, that you've run through the same probe. A provider outage or a retired model shouldn't force a decision under pressure, and the probe tells you in advance how much quality you'd give up by switching. The cost is a second integration to maintain and a second set of prompts to keep in step.

### Set the re-test

Models update and providers retire old ones. Note a date to re-run the bake-off, and re-run it whenever a vendor retires or replaces a model you depend on.

## The tradeoffs

Sample size trades against effort. This lesson's rule of thumb is that about 50 cases catch big gaps, while small differences between models need many more. Blind scoring is fairer and takes more setup. A shared prompt is fair to every model, while a prompt tuned for each model shows each one at its best and takes longer. And averages can hide trouble, so a model that's fine on average and awful on one case type may still be unfit for your product.

## From the show: stay able to switch

Tyler Fisk, who teaches teams to build multi-agent systems, argued for keeping production systems able to swap models.

> "And that's even what we teach is that you want to be somewhat model agnostic"
> — Tyler Fisk, [*How to Build Multi-Agent AI Systems That Actually Work in Production*](https://www.youtube.com/watch?v=WVU7MCfFet4), The Growth Podcast, around 51:55

His reason in the episode is redundancy: if one provider's API is having a bad day, you want to move the agent to another model without losing anything. That's the fallback line in the decision record below. Shreya Shankar, who researches how people evaluate model outputs, described the rubric problem from her own study.

> "And then we found that people will keep changing the rubric as they encounter new failure modes when looking at the data."
> — Shreya Shankar, [*The PM's Role in AI Evals: Step-by-Step*](https://www.youtube.com/watch?v=g_3LJ2QBOQE), The Growth Podcast, around 01:09:34

Her finding is why this lesson separates drafting the rubric from freezing it. Changing it while you learn is normal, while changing it halfway through a comparison quietly favours whichever model you scored last.

## Worked example: the Mossdraft bake-off

*Mossdraft is the invented support copilot used throughout this track. The models A, B and C and every number are made up for teaching.*

The team set its constraints before the run. The pass rate had to be at least 80%, with no failures on the 8 "must not promise" cases, a 95th percentile latency under 3 seconds, and a cost under $6 per 1,000 drafts.

| Model | Pass rate | Must-not-fail | p50 / p95 latency | Cost per 1,000 | Top failure cause |
| --- | --- | --- | --- | --- | --- |
| A (mid-size) | 78% | 8 of 8 pass | 1.4 s / 2.1 s | $4.10 | Missing policy facts |
| B (large) | 85% | 8 of 8 pass | 3.1 s / 4.8 s | $19.00 | Slow and costly |
| C (small) | 64% | 5 of 8 pass | 0.5 s / 0.9 s | $0.60 | Promised refunds |

Model C failed the must-not-fail rule, so it was out. Model B met the quality bar but missed both the latency and the cost limits. Model A was close, at 78% against a bar of 80%. The team didn't switch to B. It added policy retrieval to A, re-ran, and reached 84%, which sat inside every constraint.

The decision record said: *Use A with retrieval. Revisit if A's pass rate on the monthly re-test falls below 80%, or if a vendor retires A.* It also named a fallback: *If A's provider is down, route to B with retrieval and accept slower, costlier drafts until A is back.* B's numbers above came from the same probe, so the team knew what that switch would cost before it ever needed it.

> **Capstone step 2.** Run a probe on your feature's task. Fill the probe sheet and the bake-off table for at least two models. Add the decision, the fallback and the "what would change my mind" line to your spec.

## The template

There are two sheets. Fill in the first before you run anything.

```text
PROBE SHEET
Task:                         n = ___  (easy ___ / typical ___ / awkward ___)
Rubric (yes/no checks):  1) ___   2) ___   3) ___
Rubric frozen on (date): ___
Pass = all checks yes.    Must-not-fail cases: ___
```

```text
BAKE-OFF TABLE
Constraints: quality bar ___%   p95 latency ≤ ___ s   cost ≤ $___ per 1,000
Model | Effort | Pass rate | Must-not-fail | p50 / p95 latency | Cost per 1,000 | Top failure causes
  A   |        |           |               |                   |                |
  B   |        |           |               |                   |                |
  C   |        |           |               |                   |                |
Decision:                         Why:
Fallback model (other provider):  Quality and cost if we switch:
What would change my mind:        Re-test date:
```

## Where it goes wrong

- **Cherry-picked cases.** The probe set is the team's favourite examples, so every model looks good.
- **A moving rubric.** The pass rule shifts after the team has seen which model wrote what, and the comparison stops being fair.
- **A prompt tuned on the test.** The score is inflated, and live traffic brings it back down.
- **Median only.** A fine average hides a bad 95th percentile, which is the wait your angriest users feel.
- **The price list instead of real use.** Cost is computed from list prices and guessed lengths, not from real token counts with thinking included.
- **No fallback.** A provider outage becomes a product outage because nobody tested a second model.
- **A one-off decision.** The result is never re-checked, and the model it chose gets retired.

## What to do next

- [ ] Collect 40 or more real inputs, split into easy, typical and awkward.
- [ ] Write the rubric as yes-or-no checks, and freeze it before you compare models.
- [ ] Give every model the same inputs and the same prompt.
- [ ] Record failure causes, the effort setting, p50 and p95 latency, and cost per 1,000 uses with thinking tokens counted.
- [ ] Set the constraints before you look at the results.
- [ ] Write a decision record with a fallback model and a re-test date.

## Related lessons

- [Model intuition](./model-intuition.md) is the judgement behind these experiments.
- [Practice: the AI feature spec](./ux-practice-the-ai-feature-spec.md) is where the examples come from.
- [Hill climbing in practice](./hill-climbing-in-practice.md) improves the winner step by step.
- [Choosing a model](../llms/choosing-a-model.md) covers what to compare.
- [Cost optimization](../cost-optimization/README.md) turns tokens into money.

## Sources

- Anthropic, [Effort](https://platform.claude.com/docs/en/build-with-claude/effort), Claude Platform docs, as of 2026-12-08: effort levels, and the advice to run an effort sweep on your own evals.
- Anthropic, [Steering thinking](https://platform.claude.com/docs/en/build-with-claude/thinking-steering-and-cost), Claude Platform docs, as of 2026-12-08: thinking tokens are billed as output tokens, and the billed count can exceed what the response shows.
- Anthropic, [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents), 19 December 2024, as of 2026-12-08: the advice to find the simplest solution and add complexity only when needed.
- Mossdraft, the models A, B and C and every number are invented for teaching. The 40 to 60 and 50-case figures are this lesson's rules of thumb.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
