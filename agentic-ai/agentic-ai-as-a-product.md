# Agentic AI as a product

*Part of [Agentic AI for the AI PM](./README.md)*
*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

The pilot report says your claims-processing agent costs 40 cents a task, against $15 for a person doing the same work. The slide calls it a 97% saving. Then someone asks how long the team spends checking the agent's work, and how much the mistakes it lets through cost to fix. The room goes quiet, because nobody measured either.

After seven lessons you could roughly build an agent. The harder question is where an agent pays. The economics are unusual: the cost of each task is real and it varies with tokens, steps and thinking. Reliability decides how much human checking each task still needs. The number to beat is therefore the **supervised cost**. It's the agent's cost plus the cost of the people checking it and fixing its misses, set against the old way of doing the work. This lesson is about choosing the agent's lane, running that arithmetic honestly, and designing a product people trust enough to use.

## Where agents pay

```mermaid
quadrantChart
    title Stakes vs. verifiability — picking the agent's lane
    x-axis Hard to verify --> Easy to verify
    y-axis Low stakes --> High stakes
    quadrant-1 Draft, human approves
    quadrant-2 Agent assists
    quadrant-3 Cautious automation
    quadrant-4 Full autonomy - sweet spot
    "Code with strong tests": [0.85, 0.35]
    "Support triage & drafting": [0.6, 0.45]
    "Data extraction & entry": [0.8, 0.2]
    "Outbound customer emails": [0.55, 0.7]
    "Contract commitments": [0.35, 0.9]
    "Strategic analysis": [0.2, 0.65]
    "Research summarization": [0.45, 0.3]
```

Three forces pick the lane, and the placements above are this lesson's judgment rather than measured positions.

**Verifiability** decides how far autonomy can go. Work you can check cheaply, where tests pass, a record matches its source or a format validates, is where autonomy builds on itself. Work you can't check cheaply tends to stay at "assistant".

**Stakes** decide whether autonomy is safe. Reversible, low-impact work invites autonomy. Work that can't be undone, or that carries your reputation, needs a person's sign-off however good the quality looks ([Safety, security & governance](./safety-security-and-governance.md)).

**Volume** decides whether autonomy pays for itself. Doing agents properly costs money up front, for evals, tools, security review and the design of the checking step. Those costs spread over repetition, so a task done twice a month rarely pays them back.

The usual entry path follows from this. Start with "the agent drafts, a person approves". Build up [eval evidence](./reliability-and-evals.md) and trust, then earn autonomy one tier at a time. Do it the other way round, launching autonomous and adding oversight after the incident, and you pay in trust that's hard to win back.

## From the show: naming the lane honestly

Practitioners who build these systems tend to be careful about how they describe them. James McAulay, describing the growth system he shares on the show, takes care to lower expectations.

> "I guess I want to manage expectations here that these are not fully autonomous growth agents."
> — James McAulay, [*Claude Code for Growth: Complete Masterclass with James McAulay*](https://www.youtube.com/watch?v=FTbkpiKWLKw), The Growth Podcast, around 30:39

That framing is a product decision, not modesty. "Drafts your replies for approval" can delight users at 90% quality. "Handles your inbox" can disappoint them at 98%, because the promise sets the bar. This lesson's judgment is that many failed agent launches were oversold more than they were badly built.

## The unit economics

Before an agent feature reaches the [roadmap](../technical-product-management/prioritization-and-roadmaps.md), it deserves a napkin model with three lines.

**Cost per task** is steps × (context size × token price), plus thinking, plus tool and infrastructure costs. Context grows as a task gets longer ([Context & memory](./context-and-memory.md)), so cost per task tends to grow faster than the task length. Long, fully autonomous runs are expensive by construction.

**Supervised cost per task** is the cost per task, plus (intervention rate × human minutes × cost per minute), plus (miss rate × cost of a miss). This is the honest number. An agent that's cheap per run but wrong often enough to need a full review can cost more than the person it replaced. It has moved the work from doing to checking without reducing it.

**Re-run the numbers when inputs change.** Token prices, model capability and your own completion rate all move. An agent that's slightly uneconomic today may clear easily after a price cut or a better model. So build the eval and checking machinery now, and rerun the napkin model when the inputs shift. The same logic warns against hard-coding today's model limits into the product's structure.

**Pricing should follow the value.** Per-seat pricing fits assistants, because value grows with users. Usage pricing fits variable work, because value grows with tasks. Outcome pricing, per resolved ticket or completed job, prices what the customer actually buys, and some call this selling the work itself, or service-as-a-software. It also moves the reliability risk onto you, so price outcomes only when your completion rate is boringly stable.

## The absorption test

If you sell the work rather than the software, one number tells you whether you have a software business: how much of the work the software actually does. Jiaona Zhang, whom her episode title introduces as CPO at Laurel, frames the question while describing her company's onboarding playbook.

> "And how much of the playbook is actually done by the human versus actually done by, you know, agents or workflow automations, right?"
> — Jiaona Zhang, [*How to Build a Company OS in Claude Code with Jiaona Zhang, CPO at Laurel*](https://www.youtube.com/watch?v=qsDX0PMKcaE), The Growth Podcast, around 14:58

Turn her question into a metric: human reviews per task, or human minutes per task, tracked over time. It should fall as evals improve and the agent earns autonomy. If it stays flat while revenue grows, you're running a services firm with extra software costs, whatever the pitch deck says. That's this lesson's view of the metric, not a claim Zhang makes.

## Worked example: the supervised cost

*An invented claims-processing agent. Every input is assumed.*

Say the agent costs $0.40 per claim in tokens and tools. People review 25% of claims, each review takes 6 minutes, and a reviewer's time costs $1 a minute. Two percent of claims slip through wrong, and each miss costs $50 to fix. A person doing the whole claim takes 15 minutes.

| Line | Calculation | Cost per claim |
| --- | --- | --- |
| Agent | tokens and tools | $0.40 |
| Review | 25% × 6 min × $1 | $1.50 |
| Misses | 2% × $50 | $1.00 |
| **Supervised cost** | $0.40 + $1.50 + $1.00 | **$2.90** |
| Human baseline | 15 min × $1 | $15.00 |

The agent wins clearly, at about a fifth of the human cost. Now change one assumption. Say the agent is wrong often enough that the team ends up reviewing every claim. A full review takes 14 minutes, because the reviewer has to redo much of the work. The review line becomes 100% × 14 × $1 = $14.00, and the supervised cost becomes $0.40 + $14.00 + $1.00 = $15.40. That's worse than the $15 baseline, even though the agent itself still costs 40 cents. The review rate and the review time drive the result, so measure them in the pilot before anyone quotes the 97% saving.

## Designing for trust

Users don't experience your architecture. They experience a colleague whose thinking they can't see. These patterns make handing over work feel safe.

- **Show intent:** show the plan before long or important work runs ([Planning & reasoning](./planning-and-reasoning.md)), so users can redirect before the spend.
- **Show progress:** long tasks should report milestones, such as "found three likely causes, testing the second". Silence reads as failure, and a progress trail gives people a place to step in.
- **Deliver reviewable work:** hand back drafts, diffs and previews rather than finished decisions. Aim for output a person can approve at a glance.
- **Be honest about doubt:** "I couldn't verify this" and "I'm stuck, here's where" build more trust than a confident wrong answer ([Reliability & evals](./reliability-and-evals.md)).
- **Let autonomy be earned:** start with conservative defaults, and let users loosen them as they gain confidence.

## Where it goes wrong

- **Demo economics:** nobody modelled the unit costs, and each new customer deepens the loss.
- **The checking treadmill:** automation turns doers into full-time reviewers, and the promised savings never arrive.
- **The wrong lane:** full autonomy on high-stakes work that's hard to check, because the demo went smoothly.
- **Autonomy as a launch stunt:** maximum independence ships for the announcement, and oversight is bolted on after the first incident.
- **Frozen pricing:** your margin story assumes today's token prices and today's review rate will last.

## What to do next

- [ ] Place each agent task on stakes, verifiability and volume, and check that its autonomy tier matches.
- [ ] Build the supervised-cost table for one agent, with measured review rate, review time and miss rate.
- [ ] Pick the human-minutes-per-task metric, and put it on the same dashboard as revenue.
- [ ] Check that users see a plan before spend, progress during the work and reviewable output after.
- [ ] As a hypothetical, ask which tasks would flip to profitable if token prices fell fivefold, and whether you're ready to catch them.

## Related lessons

- [When not to build an agent](../ai-agents/when-not-to-build-an-agent.md)
- [Choosing and acceptance-testing an agent](../ai-agents/choosing-and-acceptance-testing-an-agent.md)
- [Making a workflow durable and worth owning](../agentic-workflows/making-a-workflow-durable-and-worth-owning.md)
- [Technical product management for AI](../technical-product-management/tpm-for-ai-products.md)
- [Product sense for AI products](../product-sense/product-sense-for-ai.md) covers the trust judgment that agent UX demands.

## Sources

- The supervised-cost model and the worked example are this lesson's own. Every input in the example is invented.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
