# What is an agent?

*Part of [Agentic AI for the AI PM](./README.md)*
*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

An engineer walks into your roadmap review and says the team wants to "build an agent" for expense reports. It sounds modern, and the demo looks good. Before you nod, try to answer one question: could someone draw this task as a flowchart on a whiteboard? If they could, you may be about to pay a model to rediscover that flowchart on every single request.

The word "agent" now covers everything from a scheduled job with one model call to a coding system that works alone for an hour. Those two can differ a great deal in cost, risk and the ways they fail. This lesson gives you a way to place any proposal on that range, so you can price it and question it before anyone builds it.

## The loop

Strip away every framework and an agent is a language model with tools, a goal and permission to loop. It gathers context, picks an action, runs it, looks at the result and goes round again. It stops when it meets the goal, runs out of budget or gets stuck.

```mermaid
flowchart LR
  G["Goal<br/>(user intent)"] --> GATHER["Gather context<br/>instructions, history,<br/>retrieved knowledge"]
  GATHER --> DECIDE["Model decides<br/>next action"]
  DECIDE -->|"tool call"| ACT["Act<br/>search, run code,<br/>call an API, write"]
  ACT --> OBS["Observe result<br/>append to context"]
  OBS --> CHECK{"Goal met?<br/>Budget left?"}
  CHECK -->|"no — loop"| DECIDE
  CHECK -->|"stuck / risky"| ESC["Escalate to human"]
  CHECK -->|"yes"| DONE["Respond / deliver"]
```

On each pass the model sees everything so far: the goal, what it already did and what came back. Three things follow from that shape, and they explain most of what agents do in production.

- **The agent's memory is the transcript.** The context grows every turn, so a bad early result can poison every step after it. Long tasks also get slower and dearer, which [Context & memory](./context-and-memory.md) covers.
- **The agent is only as good as its feedback.** The loop corrects itself only when the world pushes back, with a failing test, an error message or an empty search. If the agent can't see whether an action worked, it will carry on with its mistake ([Reliability & evals](./reliability-and-evals.md)).
- **The agent needs budgets and exits.** Left alone, a loop can run for a long time, spend money or drift off task. Step limits, cost caps, time-outs and a clear "ask a human" path are product decisions, not plumbing.

Inside that loop you'll hear engineers name three parts. The **model** makes each decision. The **tools** let it act on the world, and without them it can only describe actions ([Tools & function calling](./tools-and-function-calling.md)). The **orchestration layer** is the code that runs the loop, holds the history and enforces your budgets. If a pitch calls something an agent but it has no tools, no loop and no history, it's a single model call with a new name.

## How much agency, not whether

"Agent or not" is the wrong question to ask. The useful question is how much of the path the model gets to choose, because cost, speed and risk all follow from that.

| Level | What decides the steps | Example | How it fails |
| --- | --- | --- | --- |
| One model call | Nothing, one shot | Summarise this ticket | Wrong output |
| Workflow | Your code; the model fills slots | Extract, classify, route | Predictably, one step at a time |
| Router | The model picks a branch, code runs it | Support triage choosing a playbook | Wrong branch |
| Tool-using agent | The model picks actions from a toolbox and loops | Research helper with search and docs | Wanders, calls too many tools |
| Autonomous agent | The model plans, acts and corrects itself over a long run | Coding agent fixing a bug end to end | Costly, and in new ways each time |

Anthropic's guide *Building effective agents* draws the same line. It calls a **workflow** a system where models and tools run "through predefined code paths", and an **agent** a system where the model directs its own process and tool use. It names five workflow patterns that sit below full agency: prompt chaining, routing, parallelisation, orchestrator-workers and evaluator-optimizer. It also warns that agents "often trade latency and cost for better task performance", and it recommends the simplest solution that works.

Two rules of thumb carry most decisions, and they're this lesson's judgment rather than a standard. If an expert can write the steps down, encode the steps as a workflow and use the model only inside the steps that need language or judgment. If the steps depend on what you find along the way, as in debugging or research, a fixed pipeline either grows endless branches or breaks on the first surprise, and that's what the loop is for. A third rule sits on top: match autonomy to stakes. An agent that drafts replies a person sends can be bold. An agent with delete access to production data should not be ([Safety, security & governance](./safety-security-and-governance.md)).

## From the show: autonomy is a cost, not a badge

On The Growth Podcast, Pawel Huryn recalls building the same agent in three versions: mostly code with one model call, then a hybrid, then fully autonomous. His conclusion for production work is blunt.

> "in production everything that doesn't have to be autonomous shouldn't be autonomous"
> — Pawel Huryn, [*PM's Guide to Claude - When to use Chat vs Cowork vs Code, with Pawel Huryn*](https://www.youtube.com/watch?v=bITUsUsrxjM), The Growth Podcast, around 01:27:07

James McAulay makes a related point on another episode. The host describes a daily automation that reviews his posts and suggests the next experiment. McAulay says you could call that a proactive agent, or even autonomous if you use the word liberally, and then adds a caveat.

> "But as we both know, it's probably a skill that runs on a schedule."
> — James McAulay, [*Claude Code for Growth: Complete Masterclass with James McAulay*](https://www.youtube.com/watch?v=FTbkpiKWLKw), The Growth Podcast, around 35:00

Neither guest is against agents. Both are saying that the honest name for a thing sets the right expectations, and that a schedule plus a fixed procedure is often all the job needs.

## Where you build it: the vendors disagree

The same argument shows up between tool vendors, and each side sells the answer it believes in. Flo Crivello, whom his episode title introduces as CEO and founder of Lindy AI, a company that sells agents, puts his position simply.

> "We don't build workflows. We build AI agents."
> — Flo Crivello, [*He built the top AI agent startup | Flo Crivello, Former PM, now CEO & Founder, Lindy AI*](https://www.youtube.com/watch?v=fbeNnNh1LGY), The Growth Podcast, around 20:13

Jan Oberhauser, the CEO of the workflow company n8n, argues the other way in [*n8n CEO: Why we aren't dead...*](https://www.youtube.com/watch?v=PkoX6R5sn8Y), around 22:20. In his view an agent alone gives you no guarantee that what worked yesterday will work tomorrow, so business-critical work should mix the model with fixed logic and human review steps. That is described here, not quoted. Both men run companies whose products match their views, so read them as positions, not findings. This lesson ranks no product. [Choosing a workflow pattern](../agentic-workflows/choosing-a-workflow-pattern.md) goes deeper on where to build.

## Worked example: an expense checker, two ways

*An invented example. The step counts, token counts, price and volume are all assumed.*

Say your finance team wants software to check expense reports against policy. Picture two designs.

The **workflow** makes three model calls in a fixed order: read the receipt, compare it to the policy, write a short verdict. Assume each call uses about 2,000 tokens, so one report costs 3 × 2,000 = 6,000 tokens.

The **agent** gets the same goal and a toolbox, and decides its own steps. It might look up the policy, check the card feed, search past reports and ask a follow-up. Assume a typical run takes 12 steps and averages 8,000 tokens a step, because the context grows as it goes. One report costs 12 × 8,000 = 96,000 tokens.

| | Tokens per report | Reports a month | Tokens a month | Cost at $3 per million tokens |
| --- | --- | --- | --- | --- |
| Workflow | 6,000 | 20,000 | 120 million | $360 |
| Agent | 96,000 | 20,000 | 1.92 billion | $5,760 |

The agent costs 16 times as much for this job. It might still be worth it if reports are messy enough that the workflow fails often and a person has to step in. That's the real comparison, and it's covered in [Agentic AI as a product](./agentic-ai-as-a-product.md). If the workflow handles most reports, you could send only the odd ones to an agent and keep most of the bill at the workflow's price.

## Where it goes wrong

- **Agent-washing:** a scripted workflow is sold as an agent, or an agent is sold as a workflow. Either way the price and the failure modes are wrong from day one.
- **Maximum autonomy by default:** the team reaches for a free-roaming agent because it demos well, when the task is a five-step flowchart.
- **No exits:** the loop has no step budget, cost cap or escalation path, and you find out on the invoice or in the incident channel.
- **Actions it can't check:** the agent gets tools whose results it can't see, and then never corrects itself.
- **Demo-length thinking:** the team judges the agent on a three-step task, when real tasks take thirty. [Compounding error](./reliability-and-evals.md) does the rest.

## What to do next

- [ ] Place your current "agent" proposal in the table above, and ask whether one level less would do the job.
- [ ] Ask the team to draw the loop, including what the agent sees after each action to know whether it worked.
- [ ] Write down the budgets for steps, cost and time, and what happens when each is hit.
- [ ] List the actions that can't be undone, and check that autonomy drops where the stakes rise.
- [ ] Take the word "agent" out of the pitch and see if the design still makes sense.

## Related lessons

- [What an agent is and how much autonomy it needs](../ai-agents/what-an-agent-is-and-how-much-autonomy-it-needs.md) covers the autonomy dial in more depth.
- [When not to build an agent](../ai-agents/when-not-to-build-an-agent.md)
- [Choosing a workflow pattern](../agentic-workflows/choosing-a-workflow-pattern.md) covers the five patterns and where to build them.
- [Tools & function calling](./tools-and-function-calling.md)
- [Agentic AI as a product](./agentic-ai-as-a-product.md)

## Sources

- Anthropic, [*Building effective agents*](https://www.anthropic.com/engineering/building-effective-agents), 19 December 2024. Source of the workflow and agent definitions, the five workflow patterns, the latency and cost tradeoff and the advice to start simple. As of 2026-12-12.
- Jan Oberhauser's view, [*n8n CEO: Why we aren't dead, how to build great AI products, and what I look for in an AI PM*](https://www.youtube.com/watch?v=PkoX6R5sn8Y), The Growth Podcast, around 22:20. Described, not quoted.
- The worked example is invented. Its step counts, token counts, volume and the $3 per million tokens price are assumptions.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
