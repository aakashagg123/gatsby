# Building the eval stack in the right order

*Part of [Evaluation & observability for the product leader](./README.md)*

*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

Picture a team three weeks into its eval work (an invented case). There's a dashboard with twelve scores on it, a model judge grading every reply, and traces flowing into a tool the company pays for. Then a sales lead asks a simple question: is the assistant better than it was last month? Nobody can answer, because nobody agrees on what "better" means, and nobody knows whether the judge agrees with any of them. Everything they built is real. It was built in an order that made none of it trustworthy, and this lesson is about the order that does.

## Each stage earns the next

The full stack is a lot to build at once: reading traces, a golden set, a regression gate, a model judge, production tracing, and trajectory evals for agents. Trying to build all of it before you ship is its own kind of failure. Each stage pays off only once the one before it exists, so the order matters as much as the parts.

```mermaid
flowchart TB
  READ["Read real traces —<br/>label failures in your own words"] --> CLUSTER["Cluster into a small,<br/>named set of failure modes"]
  CLUSTER --> GOLDEN["Build a golden set from<br/>the modes that recur"]
  GOLDEN --> GATE["Gate changes on it —<br/>a regression suite"]
  GATE --> JUDGE["Add calibrated LLM-as-judge<br/>to grade at scale"]
  JUDGE --> OBSERVE["Add full production<br/>tracing and drift detection"]
  OBSERVE --> AGENT["If the system is an agent,<br/>add trajectory evals"]
```

A golden set built before anyone read real traces measures whatever the team guessed mattered. A model judge built before there are human labels has nothing to be checked against. Full production tracing built before a regression gate gives you a detailed view of a system nobody can yet say is getting better or worse. That's the sense in which the order is the method. Skip a step and the later ones still run, but nobody believes their numbers.

## Start by reading, not scoring

The first step is qualitative. Pull real traces, a random sample plus anything a user flagged, and read them one by one. Write what went wrong in plain words, in the team's own language, without forcing the notes into categories yet. Only once you have a pile of these notes does it make sense to group them into a handful of named, recurring failure modes.

Hamel Husain and Shreya Shankar's evals FAQ gives working sizes. It recommends annotating at least 30 traces yourself before you review suggestions from an AI agent, and reviewing at least 100 traces overall. It also says to keep going until new traces stop revealing failure modes or changing the ones you have. This reading is what tells you which failures deserve an automated check, and it's the step that's easiest to skip when a dashboard is due. The full method is in [Evals](../content/04-evals-observability/evals.md).

## Who decides pass or fail

Reading traces raises a question that teams tend to dodge: whose judgement counts? If three people label the same trace and two say pass, what you have is a vote. The FAQ's answer is to use one domain expert who understands your users as the quality decision maker. For most small and medium-sized companies, it says, appointing a single domain expert as a "benevolent dictator" "is the most effective approach". We'll use the term **benevolent dictator** for that one named owner of the pass or fail call.

Husain made the same point on the show, and he was direct about why the whole team doesn't get a vote.

> "Do I just involve the whole team? The answer is no. You need to have a benevolent dictator in most situations."
> — Hamel Husain, [*The PM's Role in AI Evals: Step-by-Step*](https://www.youtube.com/watch?v=g_3LJ2QBOQE), The Growth Podcast, around 01:07:38

The owner should be the person who knows what a good answer looks like to a user, and that is often not an engineer. Husain argues that developers usually lack the context to label the data. He names one exception, developer tools, where the developer is the domain expert. For a support assistant the owner might be a support lead, and for a legal tool, a lawyer.

> "You want your domain expert inside the inner loop. So what you don't want to do is give your developer the task of annotating your data and, you know, writing evals necessarily because they don't know enough."
> — Hamel Husain, [*The PM's Role in AI Evals: Step-by-Step*](https://www.youtube.com/watch?v=g_3LJ2QBOQE), The Growth Podcast, around 25:41

Daniel McKinnon, whom the episode introduces as having written evals for Gemini, Llama and Ray-Ban Meta, adds that expertise isn't optional for whoever writes the eval.

> "You will unlikely be successful in creating an eval for some topic if you don't have some background in it or haven't really educated yourself on it."
> — Daniel McKinnon, [*How to Build Frontier-Lab Quality Evals*](https://www.youtube.com/watch?v=ztN6bE_FuQQ), The Growth Podcast, around 17:20

A single owner doesn't mean a single opinion stays private. When labellers disagree, the owner settles it and writes the decision down as a rule, with one example that passes and one that fails. Shankar puts the standard plainly.

> "But you better have a very precise definition for pass, fail, have some examples of pass, have some examples of fail."
> — Shreya Shankar, [*The PM's Role in AI Evals: Step-by-Step*](https://www.youtube.com/watch?v=g_3LJ2QBOQE), The Growth Podcast, around 08:36

The cost is that you inherit one person's blind spots. This lesson's judgement is to have a second labeller check a sample of the owner's labels each round, so a blind spot shows up as disagreement rather than as a quiet bias in the set. How rubrics drift as people see more failures is covered in [Practice: probing and choosing models](../building-ai-native-products/model-intuition-practice.md). Why the PM shouldn't outsource this work is argued in [Technical product management for AI](../technical-product-management/tpm-for-ai-products.md), and how the resulting bar becomes a launch criterion is in [Specs, PRDs and RFCs](../technical-product-management/specs-prds-and-rfcs.md).

### Worked example: three labellers, one unwritten rule

This example and its numbers are invented. A PM, a support lead and an engineer each label the same 40 traces as pass or fail. All three agree on 31 of them, which is 31 ÷ 40 = 77.5%. The support lead is the named owner, so she reads the 9 disagreements. Six of them come from one rule nobody wrote down: whether a reply that answers the question but skips the refund deadline is a pass.

She decides it's a fail, and writes the rule with one passing reply and one failing reply as examples. The three label the same 40 traces again. This time they agree on 37, which is 37 ÷ 40 = 92.5%. The remaining 3 disagreements become the next rules to write. The gain came from writing down one decision, with no extra labelling, which is why a named owner tends to speed the work up.

## Pass or fail beats a 1 to 5 scale

Once someone owns the call, make the call binary. A 1 to 5 score feels more precise, but nobody can say what separates a 3 from a 4, and two labellers will draw that line in different places. Husain's version of the problem is hard to argue with.

> "If you have a average score of 3.2 versus average score of 3.7, what does that really mean?"
> — Hamel Husain, [*The PM's Role in AI Evals: Step-by-Step*](https://www.youtube.com/watch?v=g_3LJ2QBOQE), The Growth Podcast, around 09:00

Pass or fail labels are easier to agree on and easier to check a judge against. To track gradual progress, use several specific pass or fail checks rather than one vague score. OpenAI's evaluation guide makes a related point about model judges: it advises pairwise comparison or pass and fail for more reliability. Gate a release on a pass-all rate, where a case passes only if it passes every check that blocks a release.

## How good is your judge

A model judge, often called LLM-as-judge, lets you grade thousands of traces that no person could read. It's only as useful as its agreement with your owner's labels, and agreement has two sides. In this lesson a failure is the positive class, the thing the judge is trying to catch. The **true positive rate (TPR)** is the share of real failures the judge flags. The **true negative rate (TNR)** is the share of good outputs the judge passes. The [confusion matrix](../machine-learning/measuring-a-model.md) is the table these come from, and TPR is the same thing as recall.

Measure both on human labels the judge's prompt was never tuned on, a held-out set. Then track both, because a judge that flags everything has a perfect TPR and a useless TNR. The FAQ adds a further step: once you know a judge's TPR and TNR, you can correct its estimates to get the actual failure rate in your system. A raw flag rate reported on its own can be badly off, as the example below shows.

The correction is simple algebra. Let p be the true failure rate. The judge flags real failures at the rate TPR and wrongly flags good outputs at the rate 1 − TNR. So the share of traces it flags is TPR × p + (1 − TNR) × (1 − p). Solve that for p and you get the formula in the box at the end of this section.

### Worked example: correcting the judge

This example and its numbers are invented. Your owner has labelled a held-out set of 200 traces: 50 failures and 150 good outputs. The judge catches 40 of the 50 failures, so TPR = 40 ÷ 50 = 0.80. It passes 135 of the 150 good outputs, so TNR = 135 ÷ 150 = 0.90.

You run the judge on 10,000 live traces and it flags 1,500, an observed rate of 15%. The corrected failure rate is p = (0.15 + 0.90 − 1) ÷ (0.80 + 0.90 − 1) = 0.05 ÷ 0.70, which is about 7.1%, or roughly 714 traces. Check it by running forward. The judge should catch 714 × 0.80 ≈ 571 real failures and wrongly flag 9,286 × 0.10 ≈ 929 good outputs, and 571 + 929 = 1,500, which matches.

Now say the launch bar is "failures under 10%". On the raw rate of 15% you'd hold the launch, and on the corrected 7.1% you'd ship. The answer is sensitive to TNR, though. If the judge's real TNR were 0.95, the corrected rate would be (0.15 + 0.95 − 1) ÷ (0.80 + 0.95 − 1) = 0.10 ÷ 0.75, about 13.3%, and you'd hold again. The decision flips where (0.15 + TNR − 1) ÷ (TNR − 0.20) = 0.10, which gives 0.9 × TNR = 0.83, so a TNR of about 0.92. A 150-case sample can't pin TNR down that tightly, so report the corrected rate with its uncertainty, using the noise band in [From pixels to evals](../building-ai-native-products/from-pixels-to-evals.md).

Two assumptions sit under this. The judge's TPR and TNR on the held-out set have to carry over to live traffic, which breaks when traffic shifts. And the owner's labels have to stay stable, which they often don't. A 2024 preprint by Shankar and colleagues calls this **criteria drift**: people need criteria to grade outputs, but grading outputs helps them define the criteria. So re-measure the judge whenever the rubric, the judge's prompt or the model changes.

### Under the hood

```text
Convention: failure = positive class.
TPR = failures the judge flags / all real failures      (held-out human labels)
TNR = good outputs the judge passes / all good outputs  (held-out human labels)

observed flag rate  o = TPR * p + (1 - TNR) * (1 - p)
corrected rate      p = (o + TNR - 1) / (TPR + TNR - 1)

Valid only when TPR + TNR > 1 (the judge beats a coin flip).
Clip p to the range 0 to 1, since sampling noise can push it outside.
```

A judge also has known biases. Position, verbosity and self-preference effects are summarised in [From pixels to evals](../building-ai-native-products/from-pixels-to-evals.md). One study adds a sharper warning: Panickssery, Bowman and Feng (2024) found, in their fine-tuning experiments, that the better a model recognises its own output, the more it favours it. Don't let a model family judge itself without a human check.

## Growing from a golden set to a full practice

Once a few recurring failure modes are named, they become a small, version-controlled golden set. It holds real inputs, each with a pass or fail rule from the owner, and it runs before every change to gate the release. From there, the stack grows to match the system's stakes and traffic. The split between capability evals and regression evals, and the online scorers that keep reading live traffic after launch, are covered in [From pixels to evals](../building-ai-native-products/from-pixels-to-evals.md). When to stop climbing a score is in [Practice: hill climbing](../building-ai-native-products/hill-climbing-in-practice.md).

A few choices keep the set honest as it grows. Anthropic's agent-evals guide advises testing both the cases where a behaviour should happen and the cases where it shouldn't, because one-sided evals create one-sided optimization. Its example is an agent tested only on when it should search, which can end up searching for almost everything. It suggests giving a model judge a way out, an "Unknown" answer when it lacks the information. It also warns that checks on an exact sequence of steps are too rigid, because agents find valid approaches the eval's designers didn't expect. So grade what the agent produced, and track turns, tokens, cost and latency as metrics alongside it.

Full tracing and drift detection earn their cost once the system is live, because quality can decay in ways no single deploy caused. If the system is an agent, trajectory evals grade the path a run took as well as its final answer, since an early mistake can compound into a failure that only shows at the end. The engineering depth is in [Observability](../content/04-evals-observability/observability.md) and [Reliability and evals](../agentic-ai/reliability-and-evals.md). Synthetic test data can widen coverage, but it can't tell you how common a failure is in production, so check it against real traces as soon as you have them.

## Where it goes wrong

- **Dashboards before reading.** Scoring software arrives before anyone spent the hours reading real traces, so it measures guesses.
- **Labels by committee.** Nobody owns the pass or fail call, disagreements are averaged away, and the set encodes a vote rather than a standard.
- **Developers labelling a domain they don't know.** Outside developer tools, the people closest to the code are often furthest from what a good answer looks like.
- **A judge with nothing to check against.** An automated judge is switched on before a human-labelled set exists.
- **Reporting the judge's raw rate.** The flag rate is read as the failure rate, and a launch bar is met or missed for the wrong reason.
- **A judge nobody re-checks.** The judge was measured once, then the model, prompt, rubric or traffic changed and its agreement with people quietly fell.
- **Observability before a working gate.** Full tracing exists, but nothing tells you whether a change should have shipped.
- **Trajectory evals skipped on an agent.** Only the final answer is graded, so the early step that caused the failure goes unseen.

## What to do next

- [ ] Name one person as the owner of the pass or fail call for this feature, and write it down.
- [ ] Have that owner annotate at least 30 traces before anyone builds an automated check.
- [ ] Turn every recurring disagreement into a written rule with one passing and one failing example.
- [ ] Ask for the judge's TPR and TNR on held-out labels, and for the corrected failure rate beside the raw one.
- [ ] Have a second labeller check a sample of the owner's labels each round.
- [ ] Re-measure the judge when the rubric, the judge's prompt or the model changes.
- [ ] Hold full observability spend until a regression gate exists, and add trajectory evals if the system is an agent.

## Related lessons

- [Why eval investment is the job](./why-eval-investment-is-the-job.md) makes the case for this investment before a team feels ready.
- [From pixels to evals](../building-ai-native-products/from-pixels-to-evals.md) covers noise bands, judge biases, capability and regression evals, and online scorers.
- [Practice: hill climbing](../building-ai-native-products/hill-climbing-in-practice.md) covers the working loop and when to stop.
- [Measuring a model](../machine-learning/measuring-a-model.md) explains the confusion matrix, recall and precision.
- [Evals](../content/04-evals-observability/evals.md) has the engineering depth on error analysis, golden sets and LLM-as-judge.
- [Observability](../content/04-evals-observability/observability.md) covers traces, spans and drift detection.
- [Reliability and evals](../agentic-ai/reliability-and-evals.md) covers trajectory evals for agents.

## Sources

- Hamel Husain and Shreya Shankar, [*AI Evals: Everything You Need to Know*](https://hamel.dev/blog/posts/evals-faq/), last modified 28 November 2026, as of 2026-12-11. Supports annotating at least 30 traces yourself, reviewing at least 100, and stopping when new traces stop revealing failure modes. It also supports the single domain expert as "benevolent dictator", TPR and TNR for a judge, and correcting a judge's estimates.
- Arjun Panickssery, Samuel R. Bowman and Shi Feng, [*LLM Evaluators Recognize and Favor Their Own Generations*](https://arxiv.org/abs/2404.13076), arXiv preprint, April 2024, abstract as of 2026-12-11. Supports the link between self-recognition and self-preference.
- Shreya Shankar and others, [*Who Validates the Validators?*](https://arxiv.org/abs/2404.12272), arXiv preprint, April 2024, abstract as of 2026-12-11. Supports the term criteria drift and its definition.
- Anthropic, [*Demystifying evals for AI agents*](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents), 9 January 2026, as of 2026-12-11. Supports balanced problem sets and the "agent that searches for almost everything" example, the "Unknown" option for model graders, grading what the agent produced over exact step sequences, and tracking turns, tokens, cost and latency.
- OpenAI, [*Evaluation best practices*](https://developers.openai.com/api/docs/guides/evaluation-best-practices), as of 2026-12-11. Supports pairwise or pass and fail grading for more reliability.
- The judge-correction formula is derived in this lesson from the definitions of TPR and TNR. The worked examples and their numbers are invented. The second labeller is this lesson's judgement, not a cited rule.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
