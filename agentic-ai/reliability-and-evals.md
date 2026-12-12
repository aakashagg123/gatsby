# Reliability & evals

*Part of [Agentic AI for the AI PM](./README.md)*
*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

The demo was flawless. Five tasks, five clean runs, and the room applauded. Three weeks after launch, support tickets say the agent "gets lost" on about half of real requests. Nothing broke between the demo and launch. The demo tasks took four steps, and the real ones take twenty.

Agent reliability follows one unforgiving rule: errors compound across steps. That's why agents demo well and deploy badly, and it's why the reliability toolkit looks the way it does. You shorten the chain, check work in the middle, recover from mistakes, and measure everything with evals and traces. This lesson gives you the arithmetic to set honest targets, and the measurements to tell whether you're hitting them.

## The compounding law

If each step succeeds independently with probability *p*, a task of *n* steps succeeds end to end with probability *p* multiplied by itself *n* times, written *p*ⁿ. Real steps aren't perfectly independent, so treat this as a planning model rather than a law of nature. It's still the right first estimate.

```mermaid
xychart-beta
    title "End-to-end success vs. task length"
    x-axis "Steps in the task" [1, 5, 10, 20, 30, 50]
    y-axis "Success rate %" 0 --> 100
    line "99% per step" [99, 95, 90, 82, 74, 61]
    line "95% per step" [95, 77, 60, 36, 21, 8]
    line "90% per step" [90, 59, 35, 12, 4, 1]
```

Work through the middle line. At 95% per step, a 20-step task succeeds 0.95²⁰ ≈ 0.36 of the time, about 36%. At 99% per step, the same task succeeds 0.99²⁰ ≈ 0.82, about 82%. A step that sounds good is not good enough once you chain twenty of them. Three consequences follow.

- **Small gains per step are huge end to end.** Moving from 95% to 99% per step more than doubles success on a 20-step task. That's why unglamorous work, such as [better tool errors](./tools-and-function-calling.md), [cleaner context](./context-and-memory.md) and tighter prompts, often beats a model upgrade.
- **A shorter chain is a reliability strategy.** One well-designed tool call that replaces four small ones removes three chances to fail. Narrowing scope does the same, and an agent that does less, more reliably, is often the better product ([Agentic AI as a product](./agentic-ai-as-a-product.md)).
- **Checkpoints reset the maths.** A check in the middle that catches and fixes an error starts the count again. The goal is recovery, not perfection, and good agents notice their own mistakes.

Benchmarks that report "how long a task agents can do" need the same care. The research group METR measures a **time horizon**. It's the length of task, timed by how long human experts take, at which a model is predicted to succeed half the time. It also reports an 80% horizon. Half the time is not a service level. METR's page warns that measurements above 16 hours are unreliable with its current task suite. It also notes that the page is no longer actively updated, and was last updated on 8 September 2026. Before you promise customers a task length, ask for the success rate at that length on your own work.

Design recovery in tiers. **Retry** handles brief glitches, with a pause and a cap, because the same action repeated five times is a loop, not persistence. **Revise** passes the error back and lets the model change approach, which is where [errors that teach](./tools-and-function-calling.md) pay off. **Restart** rolls back to a checkpoint, which beats forty steps of drift. **Escalate** hands off to a person with the context attached. An agent that says "I'm stuck, here's where" keeps the trust that a confident wrong answer destroys.

## Evals: grade the journey and the destination

Everything in [eval-driven development](../technical-product-management/tpm-for-ai-products.md) applies, with one extra layer. Two runs can reach the same answer, one cleanly and one through eleven wasted tool calls and a lucky guess. So you grade both.

- **Outcome evals** ask whether the task succeeded. Prefer endpoints you can check: the test passes, the record updated correctly, the extracted data matches the source. For fuzzy outcomes, use a rubric scored by a model acting as judge, with people spot-checking it.
- **Trajectory evals** ask whether the path was sane: the right tools, no forbidden actions, no thrashing, a reasonable step count and a timely escalation when stuck. In this lesson's judgment, trajectory scores can give you early warning, because a path may get worse before outcomes do.
- **The suite** is a set of realistic tasks (in this lesson's judgment, enough to cover your main cases and known failures), run on every change to the prompt, the tools or the model, with production failures added back over time. Include **cost and steps per task**, because a change that keeps quality but doubles tokens is a regression.

Agents also add two traps for measurement. The first is randomness: run each eval task several times and report the spread, because one green run proves little. The τ-bench benchmark (Yao et al., 2024) separates *pass@k*, where at least one of *k* tries succeeds, from *pass^k*, where all *k* succeed. A customer-facing agent needs the second number. In that paper, even leading function-calling agents succeeded on fewer than half the tasks, and on the retail tasks pass^8 fell below 25%. The second trap is a moving test environment. Agent evals need stable sandboxes with seeded data and frozen services, because an eval that fails for environmental reasons teaches the team to ignore red.

When a run fails, mark the **first step that went wrong**, not the visibly wrong final answer. Twenty turns of confusion usually trace back to one bad retrieval or tool result. Before you build an elaborate evaluator for a step, ask whether the step should exist at all. A step that's hard to evaluate is often one you can simplify away. The full method, from error analysis to judges, is in [Building the eval stack in the right order](../evaluation-and-observability/building-the-eval-stack-in-the-right-order.md).

## Every run replayable

The non-negotiable is a full **trace**: every model call, every tool call and result, every decision point, linked per run. Traces are how you debug ("why did it delete that?"), how you build eval sets (yesterday's odd trace is tomorrow's test case) and how you audit ([Safety, security & governance](./safety-security-and-governance.md)). On top of traces, track completion rate by task tier, escalation rate, steps and cost per task, and tool-error rate by tool. Then add the one teams forget: **user overrides**, how often people redo the agent's work. It's an honest quality signal, and in this lesson's judgment it may move before churn does.

## The loop after launch

Launch is not the end of reliability work, because the ground keeps moving. Tyler Folkman draws the line between a one-off procedure and a system that improves.

> "A skill goes to a loop when you feed back the learning so that it continues to improve."
> — Tyler Folkman, [*How to Build Effective Product Loops in Claude Code, with Chief AI and Product Officer at JobNimbus, Tyler Folkman*](https://www.youtube.com/watch?v=XsnSvFo4MHQ), The Growth Podcast, around 12:59

He also warns that a model upgrade can hurt as well as help.

> "Different models perform differently and you might go to a better model [...] and find that your skill gets worse."
> — Tyler Folkman, [*How to Build Effective Product Loops in Claude Code, with Chief AI and Product Officer at JobNimbus, Tyler Folkman*](https://www.youtube.com/watch?v=XsnSvFo4MHQ), The Growth Podcast, around 09:39

His explanation is that instructions written to force one model's behaviour may not suit the next one. That's his view from practice, and it lines up with the eval habit this lesson recommends. Treat every model change as a release: re-run the full suite, compare cost and steps as well as success, and read a sample of new traces before you switch. Feed each production failure back into the suite, so the next change is tested against it. [Running an agent in production](../ai-agents/running-an-agent-in-production.md) covers the operating routine.

## Worked example: setting an honest target

*An invented agent. The per-step rate, step counts and run success rate are assumed.*

Say your team measures a document-processing agent at 97% success per step, and a typical task takes 20 steps.

1. **End to end at 20 steps:** 0.97²⁰ ≈ 0.54. About 54% of tasks finish cleanly.
2. **Shorten the chain to 12 steps** with two task-level tools: 0.97¹² ≈ 0.69. About 69% now finish, with no change to the model.
3. **Now look at consistency.** Say the improved agent completes a given task 80% of the time. The chance that four separate tries *all* succeed is pass^4 = 0.8⁴ ≈ 0.41. The chance that *at least one* of four succeeds is pass@4 = 1 − 0.2⁴ = 1 − 0.0016 ≈ 99.8%.

Those last two numbers describe the same agent, and they tell very different stories. If a person can pick the best of four drafts, the agent looks nearly perfect. If every customer request has to work the first time, only about 41% of customers who make four requests will see all four work. Choose the number that matches how your product is used, and put it in the spec.

## Under the hood: the formulas

```text
End-to-end success over n independent steps:   P(task) = p ^ n
pass@k  (at least one of k tries succeeds):     1 - (1 - s) ^ k
pass^k  (all k tries succeed):                  s ^ k
  where p = per-step success rate, s = per-run success rate
```

## Where it goes wrong

- **Demo-grade confidence:** five hand-picked three-step tasks are taken as proof for thirty-step production work. The compounding law collects either way.
- **Outcome-only evals:** the answer is right, the path is decaying, and nobody notices until the paths stop reaching answers.
- **Retry theatre:** identical retries hammer a failing step, spending budget to fail more slowly.
- **The unknowable agent:** no traces, so every incident is archaeology and every fix is a guess.
- **Silent model swaps:** the model changes under the product with no eval run, and quality shifts with no one watching.
- **Flaky eval environments:** tests fail for environmental reasons until nobody believes red means anything.

## What to do next

- [ ] Ask for the measured per-step success rate and the typical number of steps, and work out the end-to-end number yourself.
- [ ] Find the checkpoints that catch errors mid-task, and the recovery ladder: retry, revise, restart, escalate.
- [ ] Check that evals grade paths and cost, not only answers, and that each number rests on several runs.
- [ ] Pick one production run from last week and ask to see its full trace.
- [ ] Write the rule for model changes: which suite runs, who reads the results, and what blocks a switch.

## Related lessons

- [Building the eval stack in the right order](../evaluation-and-observability/building-the-eval-stack-in-the-right-order.md)
- [Running an agent in production](../ai-agents/running-an-agent-in-production.md)
- [Planning, reasoning and reliability across a run](../ai-agents/planning-reasoning-and-reliability-across-a-run.md)
- [Planning & reasoning](./planning-and-reasoning.md)
- [Agentic AI as a product](./agentic-ai-as-a-product.md)

## Sources

- METR, [*Task-Completion Time Horizons of Frontier AI Models*](https://metr.org/time-horizons/). Defines the 50% and 80% time horizons. Measurements above 16 hours are unreliable with the current task suite. The page says it is no longer actively updated and was last updated on 8 September 2026. As of 2026-12-12.
- Shunyu Yao, Noah Shinn, Pedram Razavi and Karthik Narasimhan, [*τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains*](https://arxiv.org/abs/2406.12045), arXiv 2406.12045, June 2024. Leading function-calling agents succeeded on under 50% of tasks, and pass^8 was under 25% in retail. As of 2026-12-12.
- Tyler Folkman's views, [*How to Build Effective Product Loops in Claude Code*](https://www.youtube.com/watch?v=XsnSvFo4MHQ), The Growth Podcast, around 09:39 and 12:59.
- The compounding figures are computed here: 0.95²⁰ ≈ 0.36 and 0.99²⁰ ≈ 0.82. The worked example is invented, and its rates and step counts are assumptions.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
