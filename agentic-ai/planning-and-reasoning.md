# Planning & reasoning

*Part of [Agentic AI for the AI PM](./README.md)*
*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

Your agent answers a simple FAQ question after a long pause, and the invoice shows it "thought" for thousands of tokens first. The same week, it charges through a ten-step data migration without pausing once, and step 2 was wrong. Both are planning problems, and both are settings someone on your team chose, or forgot to choose.

Thinking is now a metered feature. The same model can answer almost at once or deliberate for much longer at many times the tokens, and somebody has to decide what each task deserves. That somebody is usually you, because the choice drives the three numbers users feel: quality, wait time and cost. This lesson covers the patterns agents use to plan, how to budget thinking, and why good feedback from the world beats extra cleverness.

## The patterns

"Cognition" in an agent isn't a part you install. It's the model, prompted and orchestrated into a few recurring patterns.

```mermaid
flowchart TB
  subgraph REACT["ReAct — think, act, observe, repeat"]
    R1["Thought: I need the Q3 numbers"] --> R2["Act: query warehouse"]
    R2 --> R3["Observe: rows returned"]
    R3 --> R4["Thought: now compare to Q2..."]
    R4 --> R2
  end
  subgraph PLANEX["Plan-and-execute"]
    P1["Draft full plan<br/>(steps 1–6)"] --> P2["Execute steps"]
    P2 --> P3{"Reality matches<br/>plan?"}
    P3 -->|"no"| P1
    P3 -->|"yes"| P4["Done"]
  end
  subgraph REFLECT["Reflection"]
    F1["Generate draft"] --> F2["Critique own draft<br/>(or run the tests)"]
    F2 -->|"issues found"| F1
    F2 -->|"passes"| F3["Deliver"]
  end
```

- **ReAct** interleaves thinking and acting: reason about the situation, take one action, look at the result, reason again. It's the default loop from [What is an agent?](./what-is-an-agent.md) with the thinking made visible. It suits work where each result should shape the next step, like debugging or research. Its weakness is a short view: with no overall picture, it can wander or circle.
- **Plan-and-execute** drafts the whole plan first and then works through it. It suits long tasks with several parts. It also gives you a natural checkpoint, because showing the plan before anything runs is one of the cheapest approval gates you can add. It only works if there's a clear path to revise the plan when reality disagrees.
- **Reflection** produces a draft, critiques it and tries again. Research finds that models struggle to correct their own reasoning when nothing outside can check it (Huang et al., 2023). In this lesson's judgment, outside checks such as failing tests, compiler errors, format validators or a checklist give a model something firmer to correct against. So reflection pays off roughly in line with how checkable the work is, and that is one reason coding agents, which have tests, are easier to improve than open-ended writing agents.
- **Decomposition** splits the goal into subtasks, often handed to [sub-agents](./multi-agent-and-protocols.md), and then combines the results. It buys focus and parallel work, and it costs coordination. Subtasks done well can still add up to nonsense unless something owns the whole.

These patterns have a short research history, and vendors still name frameworks after it. Chain-of-thought prompting (Wei et al., 2022) showed that asking for intermediate reasoning steps improves complex reasoning. Self-consistency (Wang et al., 2022) sampled several reasoning paths and took the most consistent answer. Tree of Thoughts (Yao et al., 2023) explored several branches with backtracking. ReAct (Yao et al., 2022) interleaved reasoning with actions. Today's reasoning models do much of this internally, so you buy it as "thinking" rather than writing it into prompts. The moves still show up in every agent transcript you read.

The patterns combine. A serious coding agent plans, works each step ReAct-style, checks itself against tests and splits big jobs. Frameworks mostly package these patterns with plumbing, so judge a framework on its plumbing, because the patterns themselves fit on a page.

## Thinking as a budget

Reasoning models produce internal reasoning before they answer, and they can spend more of it on harder problems. That extra reasoning at answer time is called **test-time compute**, and you pay for it on every request.

Newer models increasingly manage this themselves. On current Claude models, Anthropic's docs describe adaptive thinking, where the model decides per request whether and how much to think, steered by an **effort** setting. The docs list five levels: `low`, `medium`, `high`, `xhigh` and `max`. Most models default to `high`, while Claude Opus 5.5 and Claude Haiku 5.5 default to `medium`. The docs call effort "a behavioral signal, not a strict token budget", so the setting is an intent you express, not a fixed number of tokens. Three product consequences follow.

- **Thinking can be tiered.** Send lookups through with little or no thinking, everyday tasks with a standard amount, and the hard few with deep thinking. One global setting overspends on the easy work and underserves the hard.
- **Wait time is now a quality dial that users can see.** A long pause is fine for "audit this contract" and fatal for autocomplete. Set the budget per surface, not per model.
- **More thinking doesn't always mean more value.** Anthropic's guidance for some of its models says that above `high` the gains are uneven and depend on the task. For some models it adds that `max` can cost more for only a small gain. Find the point where extra thinking stops paying with [evals](./reliability-and-evals.md), not by feel.

One boundary keeps you honest. Reasoning improves derivation: maths, code, juggling constraints, chains of logic. It doesn't add knowledge the model lacks, which is a [retrieval](./context-and-memory.md) problem, and a model can reason beautifully from a false premise. Work out which failure you have before you buy more thinking.

## From the show: ask what's missing

One cheap planning move is to have a second agent attack the plan before anything runs. James McAulay describes using it on product plans.

> "if you ask an agent what's missing from this plan, It very often surfaces things that you hadn't thought of"
> — James McAulay, [*Claude Code for Growth: Complete Masterclass with James McAulay*](https://www.youtube.com/watch?v=FTbkpiKWLKw), The Growth Podcast, around 40:44

That's one practitioner's experience, not a measured result. It fits the reflection pattern, though, with one improvement: the critic starts fresh, so it doesn't share the first agent's momentum. The cost is extra tokens and wait time before work begins, which is why it belongs on plans that are expensive to get wrong.

## Feedback beats brilliance

The strongest lever on an agent's intelligence is often the feedback its environment gives back, more than the pattern or the budget. An agent with tests, validators, error messages that teach and results it can check tends to converge. An agent acting into silence drifts, however clever it is. That's why "make the work checkable" often beats "make the model think harder" as an investment. Add a checking tool, write acceptance criteria the agent can run, and return [errors that explain](./tools-and-function-calling.md). When someone proposes a bigger model, first ask what the agent would see if it were wrong.

## Worked example: tiering thinking for a support agent

*An invented example. The traffic mix, the output tokens per tier and the price are assumed.*

Say an agent handles 10,000 requests a day. You sort them into three tiers and give each a different thinking budget.

| Tier | Share | Requests | Output tokens each | Tokens a day |
| --- | --- | --- | --- | --- |
| Lookups | 80% | 8,000 | 500 | 8,000 × 500 = 4.0 million |
| Everyday tasks | 18% | 1,800 | 3,000 | 1,800 × 3,000 = 5.4 million |
| Hard cases, deep thinking | 2% | 200 | 30,000 | 200 × 30,000 = 6.0 million |
| **Total** | | 10,000 | | **15.4 million** |

At an assumed $15 per million output tokens, the tiered design costs 15.4 × $15 = $231 a day. If you sent every request through deep thinking, it would be 10,000 × 30,000 = 300 million tokens, or $4,500 a day, nearly 20 times as much. Notice that the 2% of hard cases still make up the biggest single slice of the tiered bill. The cost of tiering is a router that can misjudge a request, so a hard case sent to the lookup tier gets a shallow answer. Watch that misroute rate in your evals.

## Where it goes wrong

- **Thinking as decoration:** maximum effort on every request because the demo looked smarter. The invoice and the latency graph disagree.
- **Plan worship:** the agent follows a plan that step 1 already disproved, because nobody built a way to revise it.
- **Self-grading inflation:** the team trusts the model's "I checked my work" with no outside check. Reflection without verification only adds confidence.
- **Endless pondering:** on an unclear task the agent thinks in circles at your expense instead of asking a person.
- **Copying a framework's org chart:** a five-agent planner, critic and executor set-up for a task one well-prompted loop does better and cheaper.

## What to do next

- [ ] For each task tier, write down the pattern, the effort level and the wait the user will see.
- [ ] Find where a person sees the plan before costly or risky work starts.
- [ ] List the outside checks the agent's work passes through, and one more you could add.
- [ ] Ask for an eval run at two effort levels on your own tasks, and compare quality, cost and wait time.
- [ ] When the agent is unsure, check whether it asks or keeps thinking toward a guess.

## Related lessons

- [Planning, reasoning and reliability across a run](../ai-agents/planning-reasoning-and-reliability-across-a-run.md) goes deeper on planning inside one run.
- [Reliability & evals](./reliability-and-evals.md)
- [Multi-agent systems & protocols](./multi-agent-and-protocols.md)
- [First principles: the method](../first-principles/the-method.md) is the human version of decompose, challenge, rebuild.

## Sources

- Claude documentation, [*Effort*](https://platform.claude.com/docs/en/build-with-claude/effort). Five levels from `low` to `max`. Default `high` on most models and `medium` on Claude Opus 5.5 and Claude Haiku 5.5. Effort is "a behavioral signal, not a strict token budget". For several models, gains above `high` are uneven and `max` often adds cost for a small gain. As of 2026-12-12.
- Jie Huang et al., [*Large Language Models Cannot Self-Correct Reasoning Yet*](https://arxiv.org/abs/2310.01798), arXiv 2310.01798, October 2023: models struggle to self-correct reasoning without external feedback.
- Jason Wei et al., [*Chain-of-Thought Prompting Elicits Reasoning in Large Language Models*](https://arxiv.org/abs/2201.11903), arXiv, January 2022.
- Xuezhi Wang et al., [*Self-Consistency Improves Chain of Thought Reasoning in Language Models*](https://arxiv.org/abs/2203.11171), arXiv, March 2022.
- Shunyu Yao et al., [*ReAct: Synergizing Reasoning and Acting in Language Models*](https://arxiv.org/abs/2210.03629), arXiv, October 2022.
- Shunyu Yao et al., [*Tree of Thoughts: Deliberate Problem Solving with Large Language Models*](https://arxiv.org/abs/2305.10601), arXiv, May 2023.
- The worked example is invented. Its traffic mix, tokens per tier and the $15 per million output tokens price are assumptions.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
