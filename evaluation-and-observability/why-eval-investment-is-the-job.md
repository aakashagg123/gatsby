# Why eval investment is the job

*Part of [Evaluation & observability for the product leader](./README.md)*

*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

Say you own a support assistant (an invented case). On Tuesday an engineer tightens the prompt so answers come out shorter, three people try it, and everyone agrees it reads better. Two weeks later a support lead forwards you a thread of customers who were told the wrong refund window. Nobody can say when it started, or whether the prompt change caused it, or how many people saw it. One investment would have answered all three questions on Tuesday. This lesson is about why it belongs at the start of an AI feature rather than after launch.

## An eval set is the spec you can't write any other way

Ordinary software has a spec you can check against. Given this input, the function returns that output, and a test checks `f(x) == expected`. An AI feature doesn't work that way, because its output varies from run to run and "correct" is often a matter of degree. So the check has to change shape. An **eval set** is a sample of realistic inputs, each with a way to grade whether the output is acceptable. It becomes the closest thing the feature has to a spec.

```mermaid
flowchart LR
  INPUT["A realistic input"] --> OUTPUT["The system's<br/>actual output"]
  OUTPUT --> GRADE{"Graded against<br/>a rubric or<br/>known-good answer"}
  GRADE -->|"pass"| SHIP["Safe to ship<br/>this behavior"]
  GRADE -->|"fail"| CATCH["Caught before<br/>a user sees it"]
```

Once that set exists, "did this change make things better or worse" stops being a feeling and becomes a number you can gate a release on. It also survives the next change in a way that a written description of "good" never does, because it runs. The mechanics of building one, from golden sets to adversarial cases and model judges, live in [Evals](../content/04-evals-observability/evals.md). Here the question is whether to pay for it at all, and when.

## What skipping it costs

A team that ships without a real eval set doesn't save the overhead. It gives up the ability to tell whether its own changes are improvements. Every prompt edit, model upgrade and retrieval change becomes a bet judged by whichever handful of examples someone tried that afternoon.

The cost rarely shows up on the day. It arrives weeks later, as a slow slide in quality that nobody can trace to a cause, or as one sharp regression that a demo-sized check would never have caught. By the time users notice, it's an incident, and the eval set that would have caught it in review doesn't exist yet. So ask your team a plain question. If a change today quietly broke 5% of one kind of request, would we hear it from our own system or from a customer?

## Worked example: will your golden set notice?

The numbers here are invented. Your support assistant handles 20,000 conversations a week, and 10% of them are about refunds, so 2,000 refund conversations a week. A prompt change breaks 5% of refund answers. That's 100 customers a week getting a wrong answer about their money.

Your golden set has 50 cases, and it mirrors traffic, so 5 of them are refund cases. Assume each refund case now has a 5% chance of failing and the cases fail independently. The set catches the regression only if at least one refund case fails. The chance that all 5 still pass is 0.95⁵, which is about 0.774, so the chance of catching it is 1 − 0.774, or about 22.6%. Roughly three times in four, the change sails through with a clean score.

Now grow only the refund slice to 40 cases. The chance that all 40 pass is 0.95⁴⁰, about 0.128, so the chance of catching it rises to 1 − 0.128, or about 87.1%. Nothing else in the set had to change. The decision this drives is where to spend your labelling hours. Size the set by the category where a failure costs the most, not by the total, because a set that looks big can still be thin exactly where it matters.

The cost is real, though. Forty refund cases take someone's time to write and label, and a single failed case on its own may still look like noise. That's the next section.

## A score is an estimate, not a fact

An eval score is a measurement with noise. The model can answer the same input differently on each run, and the set is only a sample of real traffic. So a two-point gain on 50 cases may be luck. The noise band on a small set is worked through in [From pixels to evals](../building-ai-native-products/from-pixels-to-evals.md) under "Noise in a small eval". That lesson also covers the gap between passing once in k tries (pass@k) and passing every time (pass^k).

One habit belongs here because no other lesson teaches it: **balance the set**. GPT-4 is a version of OpenAI's generative pre-trained transformer (GPT). The first version of a 2023 paper by Chen, Zaharia and Zou reported that GPT-4's accuracy at spotting prime numbers fell from 97.6% in March to 2.4% in June. Arvind Narayanan and Sayash Kapoor replied that every number in that test was prime. The March model almost always guessed "prime" and the June model almost always guessed "composite", which would produce those scores on its own. Their reading was that the model's behaviour drifted while its capability stayed largely the same. The authors' revised test used 500 primes and 500 composites, and on it accuracy still fell, from 84% to 51%. An all-prime set can't tell a capable model from one that always says "prime", and a set of refund cases that all expect the same answer has the same blind spot.

## Offline evals are one method among several

An offline eval runs before a change ships, on a fixed set, so it misses what only real traffic shows. Anthropic's January 2026 guide to agent evals compares six methods: automated evals, production monitoring, A/B testing, user feedback, manual transcript review and systematic human studies. Each has a cost the guide spells out. For production monitoring the con is "Reactive; problems reach users before you know about them". For A/B testing it is "Slow; days or weeks to reach significance". No single method catches everything, so the useful question is which ones your feature runs, and in what order.

Anthropic's own postmortem from September 2025 shows the gap. Three infrastructure bugs degraded Claude's responses between August and early September 2025. The company wrote that it "relied too heavily on noisy evaluations". Its evals missed what users reported, it said, partly because Claude "often recovers well from isolated mistakes". It described developing more sensitive evaluations and said it will run quality evaluations continuously on true production systems. A pre-release suite on its own would not have been enough.

## From the show: the vibe check is the first eval

Every AI feature starts with someone trying it and deciding it feels right. That's the vibe check, and it would be odd to pretend teams skip it. Shreya Shankar, who says on the episode that she teaches an evals course with Hamel Husain, frames their work as building on the vibe check rather than replacing it.

> "[...] we are helping you codify, operationalize and scale up your vibe checks."
> — Shreya Shankar, [*The PM's Role in AI Evals: Step-by-Step*](https://www.youtube.com/watch?v=g_3LJ2QBOQE), The Growth Podcast, around 07:47

Ankur Goyal, whom the episode introduces as founder and CEO of Braintrust, an eval-tooling company, goes a step further in [*Evals are the new PRD*](https://www.youtube.com/watch?v=71qvIkO9d_A), an episode of The Growth Podcast. Around 02:10 he says a vibe check already is a form of eval, with your own judgement as the scoring function, and that it stops scaling once more people use the product. OpenAI's evaluation guide sits on the other side, at least on the surface. It lists "Vibe-based evals" as an anti-pattern, meaning "it seems like it's working" as a strategy, or "waiting until you ship" before adding any evals.

These views differ in stage rather than in substance. A vibe check is a fine first eval while you are still learning what good looks like. It turns into the anti-pattern when it is still the launch gate, because by then it can't cover the traffic and nobody else can repeat it. The practical move is to write down what your vibe check is noticing, so that it becomes the first rows of a real set.

## The smallest version that works

The bar for starting is much lower than "build a metrics dashboard". Take a spreadsheet of real production traces, with a pass or fail label and a note on why for each. It already beats scoring software that nobody has checked against real behaviour. Anthropic's guide says that "20-50 simple tasks drawn from real failures is a great start," and that you don't need hundreds to begin.

The habit that matters most is reading the traces before building anything to grade them. In this lesson's view, the first weeks belong to reading real transcripts rather than to scoring tooling, because the reading is what tells you what's worth measuring. What to build first, and in what order to grow it, is the subject of [the next lesson](./building-the-eval-stack-in-the-right-order.md).

## Where it goes wrong

- **"We'll add evals once it's working."** Measurement gets treated as a post-launch extra, when the eval set is how you'd know whether it's working at all.
- **Shipping on a vibe check.** A change goes out because it felt better in a handful of tries, with nothing representative behind the feeling.
- **A thin slice where the risk is.** The set has a respectable total but five cases in the category that costs the most when it breaks, so a real regression passes (see the worked example).
- **Generic metrics as the spec.** Off-the-shelf "helpfulness" or "hallucination" scores give false confidence because they don't encode what good means for your feature. OpenAI's guide warns against relying only on academic metrics such as perplexity or BLEU, an automatic score built for machine translation (Papineni et al., 2002). Hamel Husain, Shankar's co-teacher, puts it bluntly on the same episode:

> "the first thing to know about evals where people go off the rails is do not reach for generic metrics."
> — Hamel Husain, [*The PM's Role in AI Evals: Step-by-Step*](https://www.youtube.com/watch?v=g_3LJ2QBOQE), The Growth Podcast, around 17:07

- **Evals tied to one vendor's tool.** On 3 June 2026, OpenAI gave notice that its Evals API and dashboard, Datasets, prompt optimizer, and graders for eval workflows would shut down. The shutdown date was 30 November 2026, and the deprecations page lists Promptfoo among the replacements. Cases, labels and rubrics kept in files you own turn a shutdown like that into a move of days. Evals that live only in a vendor's dashboard have to be rebuilt.
- **One run, no error bar.** A small score change on a small set is read as a real gain, when run-to-run noise could explain it.
- **No regression gate.** Evals exist, but nothing stops a change from shipping when the score drops, so they work as a report rather than a safeguard.

## What to do next

- [ ] Name the eval set your team would point to as the spec for this feature, or admit that quality still lives in someone's head.
- [ ] Count the cases in the category where a failure costs the most, and check whether a 5% regression there would show up.
- [ ] Ask whether anyone has spent hours reading real production traces before a grading pipeline was built.
- [ ] Make the eval gate the release, rather than a report someone reads afterwards.
- [ ] Report an error bar with each score, and run cases that vary more than once.
- [ ] Keep cases and human labels in files under version control, so a vendor retiring its tool costs days.
- [ ] Decide which other methods, such as monitoring, A/B tests or transcript review, cover what offline evals miss.

## Related lessons

- [Building the eval stack in the right order](./building-the-eval-stack-in-the-right-order.md) turns this investment into a sequence, and covers who decides pass or fail and how far to trust a model judge.
- [From pixels to evals](../building-ai-native-products/from-pixels-to-evals.md) covers noise bands, pass@k and online evals.
- [Evals](../content/04-evals-observability/evals.md) has the engineering depth on golden sets, regression tests, adversarial tests and LLM-as-judge grading.
- [Technical product management for AI](../technical-product-management/tpm-for-ai-products.md) shows eval-driven development as an operating discipline.
- [Acceptance criteria in a PRD](../technical-product-management/specs-prds-and-rfcs.md) shows how an eval bar becomes a launch criterion.
- [One eval regression, traced to its cause](../explainers/one-eval-regression-traced.md) follows a single regression end to end.

## Sources

- Lingjiao Chen, Matei Zaharia and James Zou, *How is ChatGPT's behavior changing over time?*, arXiv 2307.09009, as of 2026-12-11. [Version 1](https://arxiv.org/abs/2307.09009v1), 18 July 2023, abstract: GPT-4 prime accuracy of 97.6% in March and 2.4% in June. [Version 3](https://arxiv.org/html/2307.09009v3), 31 October 2023, Section 3.1 and abstract: a test of 1,000 questions with 500 primes, accuracy of 84.0% falling to 51.1%, and the call for continuous monitoring.
- Arvind Narayanan and Sayash Kapoor, [*Is GPT-4 getting worse over time?*](https://www.normaltech.ai/p/is-gpt-4-getting-worse-over-time), 19 July 2023, as of 2026-12-11. It replies to version 1: every test number was prime, the March and June guessing behaviour, and behaviour drift versus capability.
- Anthropic, [*Demystifying evals for AI agents*](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents), 9 January 2026, as of 2026-12-11. Supports the six methods, their quoted cons, and the "20-50 simple tasks" advice.
- Anthropic, [*A postmortem of three recent issues*](https://www.anthropic.com/engineering/a-postmortem-of-three-recent-issues), 17 September 2025, as of 2026-12-11. Supports the three bugs between August and early September, both quotes, and the planned changes.
- OpenAI, [*Evaluation best practices*](https://developers.openai.com/api/docs/guides/evaluation-best-practices), as of 2026-12-11: the "Vibe-based evals" and generic-metrics anti-patterns.
- OpenAI, [*Deprecations*](https://developers.openai.com/api/docs/deprecations), as of 2026-12-11: notice 3 June 2026, shutdown 30 November 2026, affected features, and Promptfoo among the listed replacements.
- Kishore Papineni, Salim Roukos, Todd Ward and Wei-Jing Zhu, [*Bleu: a Method for Automatic Evaluation of Machine Translation*](https://aclanthology.org/P02-1040/), July 2002, as of 2026-12-11. It appeared at the 40th Annual Meeting of the Association for Computational Linguistics.
- The worked example and its numbers are invented. The catch rates assume independent cases, each with a 5% chance of failing: 1 − 0.95⁵ ≈ 22.6% and 1 − 0.95⁴⁰ ≈ 87.1%.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
