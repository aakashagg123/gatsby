# From pixels to evals

*Part of [Building AI-native products](./README.md)*

*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

Picture this (an illustration, with made-up numbers). A designer moves the "regenerate" button from a menu to the main toolbar. A week later, regenerations are up by a third, and someone posts in the team channel that the new model is worse. Is it? Nobody can say, because the same chart would rise if the model got worse or if the button simply got easier to find. In an AI product, the screen and the model are tied together, and this lesson is about building the chain that lets you tell those two stories apart.

## Two kinds of measurement, one chain

A change to the interface changes what users do, which changes what the model sees and how good the result is. A change to the model changes what the interface should show. So you need a chain that connects pixels, meaning what the user sees and does, to evals, meaning measurements of model quality, so each side can improve the other.

Two kinds of measurement make the chain. **Offline evals** run the system on a fixed set of cases and tell you quickly whether a change helped. **Product signals** come from real use, such as whether users accept, edit, regenerate or abandon. You need both, and a habit of moving between them, which the next lesson calls hill climbing.

```mermaid
flowchart LR
  A["Interface<br/>what users see and do"] --> B["Product signals<br/>accept, edit, regenerate, abandon"]
  B --> C["Failure cases<br/>added to the eval set"]
  C --> D["Offline evals<br/>fast, repeatable"]
  D --> E["Change<br/>prompt, context, model, UI"]
  E --> A
```

Think of it as two loops that feed each other. The fast loop runs offline, many times a day. The slow loop runs through real users, over days, and each cycle adds new failures to the eval set so the set keeps matching what users actually do.

## Product signals are weak labels

A user's action says something about quality, though never as much as it seems to. Read the table below as clues and cautions rather than verdicts.

| Signal | What it suggests | Caution |
| --- | --- | --- |
| Accepts with no edit | The output was good enough | Users may accept without reading |
| Edits lightly | Mostly good | The edit shows what was wrong |
| Edits heavily | Weak output | Or the user wanted something different |
| Regenerates | Unhappy with this answer | The next answer may not be better |
| Abandons | The feature failed, or the user changed their mind | Hard to tell which |
| Thumbs up or down | Direct opinion | Few users give it, and it is biased |

Signals point you at cases worth reading. They don't replace a rubric, because a rubric says what you want while a signal only says what users did.

## Offline evals and the judges that score them

An eval is a set of inputs, a way to run the system and a way to score each output. Scoring can be an exact match, a check rule, a human rating, or a model acting as a judge. Start with the cheapest scoring that works, and check any model judge against human ratings before you trust it.

Judges have known biases. The paper behind MT-Bench, a multi-turn (MT) question set, names position bias, verbosity bias and self-enhancement bias, and it reports that strong judges agreed with human preferences over 80% of the time. That's useful, and it also means some judgements are wrong. So read the judge's grades on many cases, because that's how you tell a bad answer from a bad grader. [Evaluation and observability](../evaluation-and-observability/README.md) covers the full stack.

## Online evals close the gap

An offline set is a guess about what users will do, made before they do it. **Online evals** are the other half: scorers that run on live production logs, flagging outputs that look wrong as real traffic flows through. The low scorers are the cases you didn't think to write, so the habit is to pull them into the offline set each week. Over time, that keeps the offline score honest about the product people actually use.

The gap between the two never fully closes. A change can lift the offline score and leave users no happier, because the set no longer describes their requests, or because the score measures something users don't care about. When offline and online numbers disagree, trust the disagreement as information and go read the cases behind it.

## Why classic A/B tests fall short alone

An A/B test compares behaviour between two groups of users. It measures what real people do, which an offline eval can't, so it stays the way to confirm what ships. For AI features it has limits, though. The same input can give different outputs, so every result carries noise. A prompt tweak often has a small effect, and a small effect needs a large sample of users to see. A test also takes days or weeks while you want to try several changes a day, and averages can hide a rare but severe error.

The working split is to use the offline eval to choose what to test, and the A/B test to confirm what ships. The cost is running two systems of measurement and keeping them in step.

## Noise in a small eval

A pass rate on a small set has an error band. With 200 cases and a true pass rate of 80%, a rough 95% band is about plus or minus 5.5 points. That comes from the normal approximation, 1.96 × √(0.8 × 0.2 ÷ 200) ≈ 0.055. So a change from 80% to 82% on that set sits inside the noise. To see small gains, use more cases, or run both versions on the same cases and compare them pair by pair. Evan Miller's paper on error bars argues that evaluations are experiments and should be reported that way.

Agents add a second kind of noise, because one case can pass on one run and fail on the next. Anthropic's engineering team separates **pass@k**, the chance that at least one of k tries succeeds, from **pass^k**, the chance that all k succeed. With a 75% success rate per run, the chance of passing three runs in a row is 0.75³, about 42%. For a feature users rely on every day, pass^k is usually the more honest number.

It also helps to split evals by job. **Capability evals** start at a low pass rate and show room to climb. **Regression evals** sit near 100% and catch backsliding. When a capability eval saturates, so that the system passes nearly everything it can, move it into the regression suite and make sure the new problems are hard enough to show progress.

## Pixels in the loop

Interface choices change the signals. A visible "regenerate" button makes regeneration easy, so a rise in regenerations may mean the button works rather than that quality fell. An "edit" mode creates edit data you didn't have before. Design the screen so that the signals you need are easy to capture and hard to misread, and when the screen changes, mark the date on every chart that depends on it.

## From the show: offline is a bet on online

Daniel McKinnon, whom the episode introduces as having written evals for Gemini, Llama and Ray-Ban Meta, described the offline set as a bet that it predicts what users will feel, and he's candid that the bet doesn't always pay.

> "[...] performance on that offline eval set will reflect the satisfaction of the user in the online eval. This obviously doesn't always happen, but that's the idea."
> — Daniel McKinnon, [*How to Build Frontier-Lab Quality Evals*](https://www.youtube.com/watch?v=ztN6bE_FuQQ), The Growth Podcast, around 04:26

Ankur Goyal, whom the show introduces as the founder and CEO of Braintrust, a company that sells eval tooling, described the online half on the show: run the scorers on live logs, filter to the low scorers, and add them to the dataset.

> "It becomes a really good flywheel for you to find examples that are worth including in your offline eval."
> — Ankur Goyal, [*Evals are the new PRD*](https://www.youtube.com/watch?v=71qvIkO9d_A), The Growth Podcast, around 46:20

On judges, Hamel Husain frames the job as trust you earn by checking. Shreya Shankar adds why you can't simply keep doing it all by hand.

> "How do I make this judge a proxy of me? [...] And so the only way to do that is to check it."
> — Hamel Husain, [*The PM's Role in AI Evals: Step-by-Step*](https://www.youtube.com/watch?v=g_3LJ2QBOQE), The Growth Podcast, around 18:20

> "Your vibe checks are very important, but they don't scale because they involve you, the human."
> — Shreya Shankar, [*The PM's Role in AI Evals: Step-by-Step*](https://www.youtube.com/watch?v=g_3LJ2QBOQE), The Growth Podcast, around 07:47

## Worked example: Mossdraft reads its own signals

*Mossdraft is the invented support copilot used throughout this track. All numbers are made up for teaching.*

In the first week, 61% of drafts were sent with no edit, and the team was pleased. Then a reviewer read 40 of the no-edit drafts and found 6 with a wrong detail the agent hadn't noticed, so "no edit" partly meant "didn't look". The team added a rule to its signal-to-eval map, *no-edit sends are sampled weekly and read*, and those 6 cases went into the eval set labelled "wrong order detail".

Heavy edits turned out to be more useful. The team read 30 and found 11 where the agent had replaced the whole opening, and the cause was tone, because drafts began too formally. That became a fix and a test case. The team also set up an online scorer that flags drafts quoting an order number not in the record, and its weekly flags go into the offline set.

The team now tracks the offline pass rate daily and the real-world "light edit" rate weekly. A prompt change that lifted the offline rate from 80% to 82% on 200 cases was not treated as a win, because the noise band is about 5.5 points. They grew the set to 600 cases before comparing again, which narrows the band to about 3.2 points (1.96 × √(0.8 × 0.2 ÷ 600) ≈ 0.032). A 2-point gain still needs the paired comparison to be believed.

## The signal-to-eval map

Fill this in for each user action in your feature. It forces you to say how each signal could fool you.

```text
User action:                       Where captured (event name):
What it suggests (good / bad / unclear):
How we confirm (sample and read n = ___ cases per week):
Online scorer on live logs (if any):
Goes into the eval set as:         input ___  expected ___  failure cause ___
Chance this signal misleads (why):
```

## Where it goes wrong

- **Metrics that move with the UI.** A redesign changes the signal, not the quality, and the team chases a problem that isn't there.
- **Small-sample wins.** The team celebrates a 2-point gain on 100 cases, and it vanishes on the next run.
- **A frozen eval set.** The set stops matching real use, so the offline score climbs while users drift away.
- **Teaching to the test.** The prompt is tuned on the eval cases until the score means little.
- **An unchecked model judge.** The judge prefers long answers, and the product gets wordier every week.
- **Average-only reporting.** A rare harmful failure disappears into the mean.

## What to do next

- [ ] Map every user action to a signal, with a note on how it can mislead.
- [ ] Build an offline eval set that includes real failures, not only written examples.
- [ ] Sample and read no-edit and thumbs-up cases instead of trusting them.
- [ ] Add at least one online scorer on live logs, and feed its flags into the offline set.
- [ ] Know the noise band for each comparison, and use paired comparisons for small gains.
- [ ] Check any model judge against human ratings before relying on it.
- [ ] Use the offline eval to pick changes, and an A/B test to confirm them.

## Related lessons

- [Practice: hill climbing](./hill-climbing-in-practice.md) is the working loop.
- [Practice: the AI feature spec](./ux-practice-the-ai-feature-spec.md) is where the first examples come from.
- [Why eval investment is the job](../evaluation-and-observability/why-eval-investment-is-the-job.md) makes the case for evals.
- [Building the eval stack in the right order](../evaluation-and-observability/building-the-eval-stack-in-the-right-order.md) covers the build order, who owns pass or fail, and how far to trust a model judge.
- [Metrics and experimentation](../technical-product-management/metrics-and-experimentation.md) covers classic A/B testing.

## Sources

- Hamel Husain and Shreya Shankar, [*AI Evals: Everything You Need to Know*](https://hamel.dev/blog/posts/evals-faq/), as of 2026-12-08: reading traces and building evals from failures, and validating a model judge against human labels.
- Lianmin Zheng and others, [*Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena*](https://arxiv.org/abs/2306.05685), 2023, abstract as of 2026-12-08: position, verbosity and self-enhancement biases, and over 80% agreement with human preferences for strong judges.
- Evan Miller, [*Adding Error Bars to Evals*](https://arxiv.org/abs/2411.00640), 2024, abstract as of 2026-12-08: evaluations are experiments. The abstract does not name paired comparisons, so the lesson cites it only for that framing.
- Anthropic, [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents), 9 January 2026, as of 2026-12-08: pass@k and pass^k, the 0.75³ ≈ 42% example, capability versus regression evals, saturation, and production monitoring after launch.
- The 95% bands are the normal approximation, 1.96 × √(p × (1 − p) ÷ n), and are a rough guide.
- Mossdraft and its numbers are invented for teaching.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
