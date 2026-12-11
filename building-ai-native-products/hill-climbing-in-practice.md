# Practice: hill climbing

*Part of [Building AI-native products](./README.md)*

*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

The team reports a big week. The eval score went from 79% to 88% after someone added a dozen worked examples to the prompt, and the slide has a green arrow on it. You ask one question, which is what the holdout set did, and the room gets quieter. It moved one case. This practice lesson is about the loop that turns an eval set into a better product, and about the habits that keep a rising score honest.

## The loop

**Hill climbing** is a simple loop. You score the current version, read the failures and name their causes. You pick the most common cause and make one change aimed at it. Then you score again on the same set, and if the score rose and a fresh set agrees, you keep the change and go round again.

Four habits make the loop work. Read failures by hand, because the cause is in the text and not in the score. Change one thing at a time, so you know what helped. Keep a log, so the team can see what it already tried. And protect a holdout set, so you don't climb a hill that exists only in your test.

```mermaid
flowchart LR
  A["Score on dev set"] --> B["Read failures<br/>name causes"]
  B --> C["Pick the top cause<br/>one change"]
  C --> D["Re-score on dev set"]
  D --> E{"Holdout agrees?"}
  E -- "yes" --> F["Keep, log, repeat"]
  E -- "no" --> G["Undo, log, think again"]
  F --> A
  G --> B
```

The dev set is where you climb, and the holdout is where you check that you're still standing on real ground. The metaphor has a limit worth knowing: a real hill stays put, while your users keep changing what they ask, so the ground itself moves under a long climb.

### Build the eval set

Start from the examples in your spec, then add real failures from production and from user signals. Label each failing case with a category, so you can count them. Split the set into a **dev set**, which you look at and tune on, and a **holdout set**, which you score rarely and never tune on. A 70/30 split and a starting size of about 100 cases are illustrative rather than a standard, and your set will grow as production brings new failures.

### Run the error-analysis loop

Run the system on the dev set and record pass or fail per case. Then read failures in full. This lesson's floor is at least 30 per round, and a better stopping rule is to keep reading until new failures stop showing you new types of problem. Name the cause of each failure in a few words, group them, and count the groups. The largest group is your target.

Choose the cheapest fix for that cause, whether it's a prompt line, better context, a tool or a model change. Make one change, re-run, and compare on the same cases. It's slower than changing five things at once, and that's the price of knowing which change actually helped.

### Compare fairly

Use the same cases and the same scoring each time, and compare pairs. Which cases flipped from fail to pass, and which flipped from pass to fail? A change that fixes 10 cases and breaks 8 isn't an improvement of 2, so read the broken ones before you decide. Check the noise band too, before you believe a small gain.

### Guard against overfitting your own eval

Each time you look at the dev set and change the prompt, you fit the prompt to that set a little. After many rounds the dev score flatters you, and the holdout is what shows the truth. If the dev score rises and the holdout doesn't, you're overfitting. Refresh the dev set with new production cases, and keep the holdout fixed for longer.

### Run each case more than once

If your system is an agent, or the output is open-ended, one run per case hides variance. Run each case several times and report how many cases pass every time, not only the average, which Anthropic's engineering team calls pass^k. Once the dev set passes almost everywhere it can no longer show progress, so move it to a regression suite and add harder cases. [From pixels to evals](./from-pixels-to-evals.md) explains both ideas.

### Keep the log

Record each step: what you changed and why, the dev score before and after, the holdout score, the cases that flipped each way, and any change in cost or latency. The log is the team's memory. It's also what stops the same failed idea from coming back every quarter under a new name.

## The tradeoffs

A bigger set gives smoother scores, while reading failures gives you causes, and you need both even though they compete for the same hours. The dev score is for speed and the holdout is for decisions. Single changes teach more, while batches save time and hide causes. An automated judge scales, while reading by hand finds the surprises, and the surprises are usually where the next big gain is.

## From the show: read the data, and don't leak the answers

Shreya Shankar and Hamel Husain spent much of their episode on this loop. Shankar described when to stop reading, which she calls theoretical saturation, a term from qualitative research.

> "I keep looking at data and I just keep adding to my existing failure modes. At that point, you can kind of stop."
> — Shreya Shankar, [*The PM's Role in AI Evals: Step-by-Step*](https://www.youtube.com/watch?v=g_3LJ2QBOQE), The Growth Podcast, around 01:00:42

Husain told a story he said came from a real client, a team that used its test cases as the few-shot examples in its own prompt.

> "So that is a hilariously kind of straightforward way of overfitting because you have given the LLM the answer directly in the prompt."
> — Hamel Husain, [*The PM's Role in AI Evals: Step-by-Step*](https://www.youtube.com/watch?v=g_3LJ2QBOQE), The Growth Podcast, around 33:42

He added that subtler versions exist, such as a prompt written around the details of specific test cases. That's exactly the trap in step 5 of the worked example below. Teresa Torres described the same reading habit on an AI product of her own, as she tells it, working through traces in batches.

> "And then once I've done a batch of 50, I'm looking across my annotations and I'm looking for what are my common errors."
> — Teresa Torres, [*Teresa Torres' Step-by-Step Guide to AI Product Discovery*](https://www.youtube.com/watch?v=wGuRuuPuYNQ), The Growth Podcast, around 46:50

## Worked example: five rounds on Mossdraft

*Mossdraft is the invented support copilot used throughout this track. Its eval set and every number are made up for teaching.*

The team built an eval set of 200 cases and split it into 140 dev and 60 holdout. The table shows passing cases, with the percentage beside each count.

| Step | Change | Dev (of 140) | Holdout (of 60) | Notes |
| --- | --- | --- | --- | --- |
| 1 | Baseline | 87 (62%) | 36 (60%) | Top cause: missing policy facts (31 of 53 fails) |
| 2 | Add policy retrieval | 100 (71%) | 41 (68%) | Fixed 17, broke 4 |
| 3 | Rewrite opening to be less formal | 104 (74%) | 42 (70%) | Tone failures down |
| 4 | Add "ask a question when order data is missing" | 111 (79%) | 44 (73%) | Awkward cases up |
| 5 | Add 12 worked examples to the prompt | 123 (88%) | 45 (75%) | Dev jumped, holdout barely moved |

Check step 2 the paired way. The baseline had 87 passes and 53 fails, and the change fixed 17 and broke 4, so 87 + 17 − 4 = 100 passes, which is 71% of 140.

Step 5 was the warning. Twelve new examples in the prompt were close to dev cases, so the prompt had partly memorized the dev set, which is Husain's leak in a milder form. The team removed the examples that matched dev cases and replaced 40 dev cases with new production cases. On rescoring, dev fell to 112 of 140 (80%) and holdout rose to 46 of 60 (77%). That was the honest number. The log kept the lesson: *check the holdout on every step, and never copy dev cases into the prompt.*

> **Capstone step 3.** Build an eval set from your spec examples. Split dev and holdout. Run one round of the loop on your feature and fill in the tally and the log.

## The template

There are three sheets: one for the set, one for each round's tally, and the running log.

```text
EVAL SET SHEET
Case id | Source (spec / production / signal) | Input | Expected | Group (dev/holdout) | Category if failing
```

```text
FAILURE TALLY (dev set, run on ___)
Read so far: ___   New failure types in the last 10 read: ___
Cause                        | Count | Share | Example case ids | Cheapest fix
 1)
 2)
Target for this round: ___
```

```text
HILL-CLIMB LOG
Step | Change (one thing) | Dev before → after | Holdout | Fixed (n) / Broken (n) | Cost / latency | Keep?
```

## Where it goes wrong

- **No holdout.** Every number is a flattering one, and the first real users find the gap.
- **Peeking.** The holdout gets checked so often that it turns into a second dev set.
- **Leaking the answers.** Dev or test cases end up in the prompt as examples, and the score stops meaning anything.
- **Averaging away the dangerous cases.** The rare severe failure isn't tracked on its own, so a rising average hides it.
- **Moving the goalposts.** The rubric changes to make the score rise.
- **Gains that cost too much.** Quality rises while latency or cost quietly breaks the budget.
- **A stale set.** Users have changed and the cases haven't.

## What to do next

- [ ] Split a dev set and a protected holdout, and decide who is allowed to look at the holdout.
- [ ] Read at least 30 failures in full each round, and keep going while new failure types appear.
- [ ] Make one change per step, and compare paired results with fixed and broken counts.
- [ ] Know the noise band before you believe a small gain.
- [ ] Keep the log, with the holdout score on every line.
- [ ] Track severe failures on their own, and refresh the dev set from production.

## Related lessons

- [From pixels to evals](./from-pixels-to-evals.md) is the judgement behind this loop.
- [Practice: probing and choosing models](./model-intuition-practice.md) picks the model to climb with.
- [Building the eval stack in the right order](../evaluation-and-observability/building-the-eval-stack-in-the-right-order.md) covers the build order, who owns pass or fail, and how far to trust a model judge.
- [When prompts fail](../prompt-engineering/when-prompts-fail.md) is about reading failures.
- [Evaluating context quality](../context-engineering/evaluating-context-quality.md) covers evals for retrieval.

## Sources

- Hamel Husain and Shreya Shankar, [*AI Evals: Everything You Need to Know*](https://hamel.dev/blog/posts/evals-faq/), as of 2026-12-08: reading traces and grouping failures, continuing until new traces stop revealing new failure modes, and keeping a test set that never influenced any decision.
- Anthropic, [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents), 9 January 2026, as of 2026-12-08: repeated trials, pass^k, saturation and regression suites.
- Mossdraft, its eval set and every number are invented for teaching. The 30-failure floor, the 70/30 split and the 100-case start are this lesson's illustrations, not standards.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
