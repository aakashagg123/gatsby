# Evaluation & observability — recap & real-world examples

*Part of [Evaluation & observability for the product leader](./README.md)*

*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

This page pulls the module together. It starts with stories, most of them documented and one labelled an illustration, then a table with one idea and one question per lesson. It ends with a self-test you can use to check what stuck.

## Real-world examples & war stories

**A provider's model changes, and nobody on your side touched the code.** Providers change what runs behind an endpoint, so behaviour can shift with no change in your code. In 2023, Chen, Zaharia and Zou reported large shifts in OpenAI's generative pre-trained transformer (GPT) models between March and June, and called for continuous monitoring. The first version of their paper had GPT-4's accuracy at spotting prime numbers falling from 97.6% to 2.4%. Arvind Narayanan and Sayash Kapoor replied that every number in that test was prime. The March model almost always guessed "prime" and the June model "composite", which they read as behaviour drift rather than lost capability. On the authors' revised, balanced test, accuracy still fell from 84% to 51%. In September 2025, Anthropic's postmortem of three infrastructure bugs said it had relied too heavily on noisy evaluations, and it described plans to run quality evaluations continuously on production systems. Either way, a balanced, repeatable regression suite is how you tell a real change from a measurement artifact. 🎯 *Takeaway:* [a regression gate on a balanced set](./why-eval-investment-is-the-job.md) turns an invisible provider-side change into something a team can detect.

**An agent graded only on its final answer (an illustration).** Say a support agent reaches the right answer through a wasteful path, calling tools it didn't need and taking three times as long as a clean run. An outcome-only eval scores it as a pass every time, while cost and latency creep up. Anthropic's agent-evals guide adds a limit on the fix: grade what the agent produced, because checks on an exact step sequence are too rigid. It suggests tracking turns, tokens, cost and latency as metrics, and this module adds reading the first wrong step in failing traces. 🎯 *Takeaway:* [trajectory evals alongside outcome evals](./building-the-eval-stack-in-the-right-order.md) catch a path that degrades before the destination does.

**Dashboards nobody looks at.** Hamel Husain, who co-teaches an evals course with Shreya Shankar, describes what happens when a team puts generic evals on a dashboard before anyone trusts them. In his telling, the scores stay up and people quietly stop reading them.

> "And then people stop looking at them because they're like, oh, we have these evals, but you know what? The product doesn't really work."
> — Hamel Husain, [*The PM's Role in AI Evals: Step-by-Step*](https://www.youtube.com/watch?v=g_3LJ2QBOQE), The Growth Podcast, around 19:16

That's his view of a pattern, not a measured result, but it matches the order this module argues for. 🎯 *Takeaway:* [reading real traces, and checking the judge against a named owner's labels](./building-the-eval-stack-in-the-right-order.md), is what makes a later dashboard worth looking at.

**A serving change that quietly hurt one kind of task.** A peer-reviewed study of quantized multilingual models (Marchisio et al., Findings of EMNLP 2024) found that automatic metrics understated the harm. In Japanese, a 1.7% average drop across automatic tasks matched a 16.0% drop in human ratings on realistic prompts, and hard tasks such as mathematical reasoning degraded fastest. The same risk applies to any serving change, because an averaged score can hide one category falling off a cliff. 🎯 *Takeaway:* [an aggregate number can hide a category in trouble](./why-eval-investment-is-the-job.md), so score each high-risk category on its own and give it enough cases to notice.

**A judge that favours its own family.** Model judges show position, verbosity and self-preference biases, summarised in [From pixels to evals](../building-ai-native-products/from-pixels-to-evals.md). Panickssery, Bowman and Feng (2024) found that the better a model recognises its own output, the more it favours it. Such bias shows up only when someone checks the judge's grades against human labels. 🎯 *Takeaway:* [an unchecked judge](./building-the-eval-stack-in-the-right-order.md) produces confident numbers that look like measurement until someone compares them with ground truth.

## Module recap

| Lesson | The one idea | The question it makes you ask |
| --- | --- | --- |
| [Why eval investment is the job](./why-eval-investment-is-the-job.md) | The eval set is the closest thing a system with no exact answer has to a spec, and it has to be big enough where the risk is | If a change quietly broke 5% of our riskiest requests, would our set notice, or would a customer? |
| [Building the eval stack in the right order](./building-the-eval-stack-in-the-right-order.md) | Reading traces, a named owner and a checked judge make every later stage trustworthy | Who owns the pass or fail call, and what is the judge's corrected failure rate? |

**The through-line:** an AI system's biggest risk is that it fails quietly. The defence is measurement built in the right order, starting with someone who knows the users reading real failures, and only then adding tooling. This module stays at that decision level and leaves the mechanics to [Evals](../content/04-evals-observability/evals.md), [Observability](../content/04-evals-observability/observability.md) and [Reliability & evals](../agentic-ai/reliability-and-evals.md). The mistake that sinks eval work is more often the order than the technique: a dashboard built before anyone read a trace, or a judge trusted before anyone checked it.

> **Walk-away question:** *"For this AI feature, who owns the pass or fail call, and has that person read real failures? Does a regression gate block a bad change, and would we hear about a quiet regression from our own system before a user does?"*

If the answer to all four is yes, the team can stand behind this feature's quality. If not, you know which lesson to reread, and the engineering depth is one module away in [Evals](../content/04-evals-observability/evals.md) and [Observability](../content/04-evals-observability/observability.md).

## Test yourself

Six questions, at least one per lesson. The answers fold out, and each links back to its lesson.

1. **An engineer says a prompt change "felt better" in ten manual tries. Do you ship it?**
   <details><summary>Answer</summary>Not on that evidence alone. Ten tries is a vibe check, which is a fine first eval and a poor launch gate. Ask what the tries noticed, add those cases to the set, and ship when the change passes the regression suite. (<a href="./why-eval-investment-is-the-job.md">Why eval investment is the job</a>)</details>
2. **Your 50-case set has 5 refund cases. How likely is it to catch a change that breaks 5% of refund answers?**
   <details><summary>Answer</summary>About 22.6%, assuming each case fails independently with a 5% chance: 1 − 0.95⁵ ≈ 0.226. Growing only the refund slice to 40 cases lifts it to about 87.1%. Size the set by the riskiest category, not the total. (<a href="./why-eval-investment-is-the-job.md">Why eval investment is the job</a>)</details>
3. **Three reviewers label the same 40 traces and split on 9 of them. Do you average their votes?**
   <details><summary>Answer</summary>No. Name one domain expert as owner of the pass or fail call. The owner settles each disagreement and writes it down as a rule with a passing and a failing example, and a second labeller checks a sample of the owner's labels. In the lesson's invented example, one written rule took agreement from 77.5% to 92.5%. (<a href="./building-the-eval-stack-in-the-right-order.md">Building the eval stack in the right order</a>)</details>
4. **A model judge flags 15% of live traces. On held-out labels its TPR is 0.80 and its TNR is 0.90. Do you report a 15% failure rate?**
   <details><summary>Answer</summary>No. The corrected rate is (0.15 + 0.90 − 1) ÷ (0.80 + 0.90 − 1) ≈ 7.1%. Report it beside the raw rate, with its uncertainty, because a small change in TNR moves it a lot: at a TNR of 0.95 it would be about 13.3%, and the 10% bar flips at a TNR of about 0.92. (<a href="./building-the-eval-stack-in-the-right-order.md">Building the eval stack in the right order</a>)</details>
5. **The team wants to build an eval dashboard before anyone has read a trace. What do you ask for first?**
   <details><summary>Answer</summary>A named owner who annotates at least 30 real traces, then at least 100 overall, until new traces stop showing new failure types. The dashboard comes after there's a golden set and a regression gate to put on it. (<a href="./building-the-eval-stack-in-the-right-order.md">Building the eval stack in the right order</a>)</details>
6. **Is a vibe check an eval or an anti-pattern?**
   <details><summary>Answer</summary>It depends on the stage. Early on it's the first eval, and Ankur Goyal argues on [*Evals are the new PRD*](https://www.youtube.com/watch?v=71qvIkO9d_A) that it is a form of eval. OpenAI's guide calls "vibe-based evals" an anti-pattern when they are the strategy or when evals wait until you ship. Write down what the vibe check notices so it becomes the first rows of a real set. (<a href="./why-eval-investment-is-the-job.md">Why eval investment is the job</a>)</details>

## Sources

- Lingjiao Chen, Matei Zaharia and James Zou, *How is ChatGPT's behavior changing over time?*, arXiv 2307.09009, as of 2026-12-11: [version 1](https://arxiv.org/abs/2307.09009v1) (18 July 2023, abstract, 97.6% to 2.4%) and [version 3](https://arxiv.org/html/2307.09009v3) (31 October 2023, 500 primes and 500 composites, 84% to 51%).
- Arvind Narayanan and Sayash Kapoor, [*Is GPT-4 getting worse over time?*](https://www.normaltech.ai/p/is-gpt-4-getting-worse-over-time), 19 July 2023, as of 2026-12-11.
- Anthropic, [*A postmortem of three recent issues*](https://www.anthropic.com/engineering/a-postmortem-of-three-recent-issues), 17 September 2025, as of 2026-12-11.
- Anthropic, [*Demystifying evals for AI agents*](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents), 9 January 2026, as of 2026-12-11.
- Kelly Marchisio and others, [*How Does Quantization Affect Multilingual LLMs?*](https://aclanthology.org/2024.findings-emnlp.935/), Findings of EMNLP 2024, abstract as of 2026-12-11.
- Arjun Panickssery, Samuel R. Bowman and Shi Feng, [*LLM Evaluators Recognize and Favor Their Own Generations*](https://arxiv.org/abs/2404.13076), arXiv preprint, 2024, abstract as of 2026-12-11.
- OpenAI, [*Evaluation best practices*](https://developers.openai.com/api/docs/guides/evaluation-best-practices), as of 2026-12-11.
- The agent story is an illustration. The test-yourself numbers come from the invented worked examples in the two lessons.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
