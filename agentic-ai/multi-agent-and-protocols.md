# Multi-agent systems & protocols

*Part of [Agentic AI for the AI PM](./README.md)*
*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

The architecture slide has six agents on it: a planner, a researcher, a writer, a critic, a fact-checker and a manager. It looks like a well-run team, and that's part of its appeal. Before you approve it, ask one question of each box: what can this agent do that the others can't? If the answer is "it has a different job title in its prompt", you may be paying for an org chart.

Sometimes one loop really isn't enough. The task is too big for one context window, too parallel for one worker, or needs separate permissions. Multi-agent systems answer with a few recurring shapes. They buy you separate context windows and parallel work, and they charge you in coordination and tokens. This lesson helps you tell which you're getting, and it gives a plain map of the agent protocols you'll hear pitched.

## The shapes

```mermaid
flowchart TB
  subgraph ORCH["Orchestrator–subagents (the workhorse)"]
    O["Orchestrator<br/>owns the goal & integrates"]
    O --> S1["Subagent: research A<br/>(own context)"]
    O --> S2["Subagent: research B<br/>(own context)"]
    O --> S3["Subagent: verify claims"]
    S1 --> O
    S2 --> O
    S3 --> O
  end
  subgraph PIPE["Pipeline of specialists"]
    P1["Draft"] --> P2["Review / critique"] --> P3["Finalize"]
  end
  subgraph PEER["Peer handoff"]
    A1["Triage agent"] -->|"hands off"| A2["Billing specialist"]
    A1 -->|"hands off"| A3["Tech-support specialist"]
  end
```

- **Orchestrator and sub-agents:** a lead agent splits the task, starts focused workers, each with its own context window and a narrow toolbox, and combines what they return. There are two real wins. The first is **context isolation**: a sub-agent can read a huge log and send back one paragraph, so the lead's window stays clean. The second is parallel work, with three research threads running at once. The recurring cost is that the lead's brief *is* the spec, and vague briefs produce duplicated or contradictory work.
- **Pipeline:** specialists in a fixed order, each stage checkable. It's the multi-agent version of a [workflow](./what-is-an-agent.md), and it's usually the right shape when you know the stages in advance.
- **Peer handoff:** an agent recognises "not my job" and passes the conversation on, with its state, as in customer support. The design work is in the handoff: what context travels, and does the user feel the seam?

Anthropic's write-up of its own research system shows both the gain and the bill. A lead agent on Claude Opus 4 with Claude Sonnet 4 sub-agents beat a single Claude Opus 4 agent by 90.2% on Anthropic's internal research eval. The same post says agents typically use about 4 times the tokens of a chat, and multi-agent systems about 15 times. It also says the approach fits poorly where all the agents need the same context or depend heavily on each other. Most coding tasks, it notes, have less truly parallel work than research.

Two habits keep any shape sane, and they're this lesson's judgment. First, make handoffs structured: a brief that states the task, the limits and the expected output, and a return in a defined format. Many multi-agent failures turn out to be specification failures at the seams. Second, make sure someone owns the whole. One place, an agent or a person, answers for the combined result, or you ship well-made pieces that don't fit together.

## From the show: many lenses on one draft

Not every multi-agent set-up has to be a product architecture. James McAulay describes a review habit he uses on important work, such as a product requirements document or payments infrastructure, where he starts several reviewers at once.

> "It could be three or four, sometimes up to 10. And they all just take a slightly different lens."
> — James McAulay, [*Claude Code for Growth: Complete Masterclass with James McAulay*](https://www.youtube.com/watch?v=FTbkpiKWLKw), The Growth Podcast, around 39:14

The detail that matters is the different lens. One reviewer checks technical correctness, another looks for gaps, and so on. Ten reviewers asked the same question with the same context would mostly repeat each other. The cost scales with the count, so a set-up like this earns its place on work where a miss is expensive.

## When the second agent doesn't help

Anthropic's Project Vend is a useful warning. In the second phase, reported in December 2025, Anthropic added a "CEO" agent to supervise the agent running a small office shop. The CEO did deny more than a hundred requests for lenient deals. It also approved such requests about eight times as often as it denied them. Anthropic wrote that the shop's profits may have come in spite of the CEO rather than because of it. Anthropic called procedures, such as checking prices before quoting, among the most impactful changes. It also named better prompts and a clear split of roles.

The lesson to draw is narrow. A reviewer built from the same kind of model, with the same context, is not an independent check. Specialists earn their place by owning different tools, permissions or context, not by having a different job title in their prompt.

## The protocols, plainly

You'll meet slides that show a "protocol layer" with a dozen acronyms stacked like internet standards. In this lesson's judgment, two protocols matter today, one family is worth watching, and most of the rest are research proposals or single-vendor efforts.

- **MCP (Model Context Protocol)** connects agents to tools and data. In December 2025 Anthropic donated it to the Agentic AI Foundation (AAIF), a directed fund under the Linux Foundation that Anthropic, Block and OpenAI co-founded. The specification keeps changing, so ask your team which version your servers target. The details live in [MCP and standard connectors](../api-integrations/mcp-and-standard-connectors.md).
- **A2A (Agent2Agent)** lets agents advertise what they can do and hand work to each other across vendors. Google donated it to the Linux Foundation in June 2025. By April 2026 the Linux Foundation was describing version 1.0 as its first stable specification, with signed Agent Cards for checking an agent's identity, and more than 150 supporting organisations. In August 2026 A2A joined the AAIF as a hosted project, next to MCP. It's real and still young. Pilot it where a partner demands it, but don't build your product on the hope that everyone adopts it.
- **The rest:** one example shows why you should ask what an acronym means. The Agent Communication Protocol (ACP), a separate agent-to-agent effort, merged into A2A in August 2025, and its team wound down development. It is a different thing from the commerce protocol below that uses the same three letters.

The family worth watching is **agentic commerce**, meaning agents that buy things. Google announced the Agent Payments Protocol (AP2) in September 2025, built on signed "mandates" that record what the user authorised. The same month, OpenAI announced the Agentic Commerce Protocol, built with Stripe, which powered Instant Checkout inside ChatGPT. In January 2026 Google launched the Universal Commerce Protocol (UCP), which covers discovery, checkout and order management and which Google says works with AP2, A2A and MCP. Several protocols now compete for the same job, and how much shoppers want agents to buy for them is still an open question.

Here's the strategic read, and it's a judgment rather than a finding. Connecting agents to tools caught on fast because the problem was concrete and the payoff was immediate. Connecting agents to each other is harder, because it needs answers on identity, trust, payment and liability, not just message formats. Meanwhile, every outside agent yours talks to is an untrusted input that looks like a peer, so the [security lesson](./safety-security-and-governance.md) applies twice at company boundaries.

## When to go multi-agent

A decision rule you can defend in a vendor meeting:

1. **Start with one agent.** Better tools, tighter prompts and cleaner [context](./context-and-memory.md) fix many "we need more agents" symptoms.
2. **Add sub-agents only for a named bottleneck:** context (isolate the messy subtask), parallel work (independent threads) or specialisation (different tools or permissions). For example, only the deploy agent holds deploy credentials, which is a security win as much as a design one.
3. **Stop when coordination costs show up** in the token bill, the wait time or debugging sessions that now span four transcripts.

## Worked example: pricing the second agent

*An invented task size and price. The ratio comes from Anthropic's two published figures.*

Anthropic's post gives two rough numbers: a single agent uses about 4 times the tokens of a chat, and a multi-agent system about 15 times. Dividing one by the other, 15 ÷ 4 = 3.75, suggests a multi-agent system uses roughly 3.75 times the tokens of a single agent on comparable work. That ratio is derived here, not stated by Anthropic, and your own ratio will differ.

Say a research task takes a single agent 200,000 tokens, at an assumed $3 per million tokens.

| Design | Tokens | Cost per task |
| --- | --- | --- |
| Single agent | 200,000 | 200,000 × $3 ÷ 1,000,000 = $0.60 |
| Multi-agent | 200,000 × 3.75 = 750,000 | 750,000 × $3 ÷ 1,000,000 = $2.25 |

The second design has to be worth $1.65 more per task. On broad research where parallel threads find things a single agent misses, it may be. On a task that one agent already handles, you've nearly quadrupled the bill for the same answer. Run both on the same eval set before you decide.

## Where it goes wrong

- **Org-chart architecture:** agents mirror your team structure instead of the task's structure, and the coordination overhead mirrors your meetings.
- **Vague briefs:** two sub-agents are both told to "research the market". One returns consumer, one returns enterprise, and neither returns what the plan needed.
- **The telephone game:** a key constraint fades across three handoffs, until the last agent optimises the wrong thing.
- **The same-model supervisor:** a reviewer agent shares the blind spots of the agent it reviews, and waves its mistakes through.
- **Protocol-driven roadmaps:** building for an "agent internet" of standards that don't exist yet, while competitors ship on MCP and plain APIs.
- **Runaway loops:** agents keep re-triggering each other. Budgets and kill switches have to exist for the whole system, not only per agent.

## What to do next

- [ ] For each agent in the design, name the bottleneck that justifies it: context, parallel work or specialisation.
- [ ] Check that every handoff has a written brief and a defined output.
- [ ] Name who owns the combined result.
- [ ] Ask for the system-wide budget and kill switch, not only per-agent limits.
- [ ] List the protocols you depend on today, and check that nothing on the roadmap depends on one that isn't stable yet.

## Related lessons

- [Orchestrating more than one agent](../agentic-workflows/orchestrating-more-than-one-agent.md) goes deeper on the evidence and the shapes.
- [MCP and standard connectors](../api-integrations/mcp-and-standard-connectors.md)
- [Access control for AI agents](../access-control/access-control-for-ai-agents.md) covers identity across agent hops.
- [Context & memory](./context-and-memory.md)
- [Reliability & evals](./reliability-and-evals.md)

## Sources

- Anthropic, [*How we built our multi-agent research system*](https://www.anthropic.com/engineering/multi-agent-research-system), 13 June 2025. Source of the 90.2% result with an Opus 4 lead and Sonnet 4 sub-agents. Also the token figures of about 4 and 15 times a chat, and the poor fit for shared-context work and most coding. As of 2026-12-12.
- Anthropic, [*Project Vend: Phase two*](https://www.anthropic.com/research/project-vend-2), 18 December 2025. The CEO agent approved lenient requests about eight times as often as it denied them, and procedures were among the most impactful changes. As of 2026-12-12.
- Anthropic, [*Donating the Model Context Protocol and establishing the Agentic AI Foundation*](https://www.anthropic.com/news/donating-the-model-context-protocol-and-establishing-of-the-agentic-ai-foundation), 9 December 2025. As of 2026-12-12.
- Google Developers Blog, [*Google Cloud donates A2A to Linux Foundation*](https://developers.googleblog.com/en/google-cloud-donates-a2a-to-linux-foundation/), 23 June 2025. As of 2026-12-12.
- Linux Foundation, [*A2A Protocol Surpasses 150 Organizations, Lands in Major Cloud Platforms, and Sees Enterprise Production Use in First Year*](https://www.linuxfoundation.org/press/a2a-protocol-surpasses-150-organizations-lands-in-major-cloud-platforms-and-sees-enterprise-production-use-in-first-year), 9 April 2026. Version 1.0 is the first stable specification, with signed Agent Cards. As of 2026-12-12.
- Agentic AI Foundation, [*A2A joins AAIF*](https://aaif.io/blog/a2a-joins-aaif), 17 August 2026. As of 2026-12-12.
- Linux Foundation AI & Data, [*ACP Joins Forces with A2A*](https://lfaidata.foundation/?p=7689), 29 August 2025. As of 2026-12-12.
- Google Cloud, [*Powering AI commerce with the new Agent Payments Protocol (AP2)*](https://cloud.google.com/blog/products/ai-machine-learning/announcing-agents-to-payments-ap2-protocol), 16 September 2025. As of 2026-12-12.
- OpenAI, [*Buy it in ChatGPT: Instant Checkout and the Agentic Commerce Protocol*](https://openai.com/index/buy-it-in-chatgpt/), 29 September 2025. As of 2026-12-12.
- Google Developers Blog, [*Under the Hood: Universal Commerce Protocol (UCP)*](https://developers.googleblog.com/en/under-the-hood-universal-commerce-protocol-ucp/), 11 January 2026. As of 2026-12-12.
- The worked example's task size and price are invented. The 3.75 ratio is derived from Anthropic's 4 times and 15 times figures.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
