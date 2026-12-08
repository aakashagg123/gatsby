# Designing agentic flows

*Part of [Building AI-native products](./README.md)*

*Last reviewed: 2026-10 · Volatility: fast*

<!-- voice: human -->

A support lead asks for something that sounds small: "Can the assistant just issue the refund instead of drafting a message about it?" Saying yes turns a feature that writes text into one that moves money. The model is the same, the prompt is mostly the same, and yet the worst thing the product can do has changed completely. This lesson is about designing for that shift, from a model that answers to a system that acts.

## Workflow or agent

An agentic flow is a system where a model does more than answer. It chooses a step, uses a tool, reads the result and decides what to do next, until the job is done or something stops it. Anthropic's engineering team draws a useful line here. **Workflows** run models and tools along code paths you define in advance, while **agents** let the model direct its own process and tool use.

Anthropic's advice is to find the simplest solution and add complexity only when you need it. This lesson's view follows from that. Most product features are better served by a workflow, and an agent is for tasks where the number of steps can't be known in advance. Workflows are more predictable, cheaper and easier to test. Agents are more flexible, and they pay for it in cost, latency and harder testing. For many tasks, one well-built model call with good context is enough, and it's worth trying that first.

The mental model is a loop on a leash. The agent loops through look, decide, act and observe. The leash is the set of controls around that loop: which tools it can reach, how far it can go without asking, and when it has to stop. Where the analogy breaks is that a leash pulls back on its own, while an agent's limits only work if someone wrote them down before the run started.

```mermaid
flowchart LR
  A["Goal"] --> B["Model decides next step"]
  B --> C["Tool call<br/>read, draft or act"]
  C --> D["Result observed"]
  D --> E{"Done, blocked or limit hit?"}
  E -- "no" --> B
  E -- "blocked" --> F["Ask a human"]
  E -- "done" --> G["Report and log"]
```

## Tools define power

Each tool is a capability you grant, and the set of tools is the outer limit of what the agent can do. Sort tools by what they can do to the world, then give each class a default.

| Class | Example | Default |
| --- | --- | --- |
| **Read** | Look up an order | Allow |
| **Draft** | Write a reply the user can edit | Allow |
| **Act, reversible** | Tag a ticket | Allow with a log |
| **Act, costly or irreversible** | Issue a refund, send an email | Approval, or tight limits |
| **Never** | Delete accounts | Do not grant |

Tools also need careful design. Write each tool's description as carefully as a prompt, with examples and clear limits, and shape the tool's arguments so mistakes are harder to make. Anthropic's example comes from its coding agent work, where the team changed a tool to always require absolute file paths. The post reports that the model then used that tool flawlessly.

## How much freedom, and for which task

Treat autonomy as a ladder the product climbs with evidence. At level 1, suggest, the agent proposes and the user does everything. At level 2, act with approval, the agent prepares an action and the user approves each one. At level 3, act and notify, the agent acts within limits and tells the user. At level 4, act silently, it acts within limits and only logs what it did, which suits only low-risk actions that you've measured well.

Where a given action should sit depends on two questions, and this lesson's judgement is to ask both every time. How good is the AI likely to be at this task? And how high are the stakes if it gets it wrong? A task the model does well with low stakes can climb high on the ladder. A task with high stakes should stay at approval until you have evidence, however good the model looks. A task the model does badly shouldn't be automated at all, whatever the stakes.

## Context, memory and long-running work

An agent plans from what it can see. Give it the task, the relevant records and the results of earlier steps, and keep irrelevant material out, because long sessions fill the context window and weaken planning. Save progress outside the context so that a run can resume after a crash without repeating what it already did. [Context engineering](../context-engineering/README.md) goes deeper.

Some agent work runs for minutes or hours in the background, and that changes the interface as much as the engineering. Users need to see progress, such as which step the agent is on and what it has done so far, because a silent agent looks the same as a stuck one. They need a way to steer mid-run, to correct a wrong assumption without starting over. And they need a handoff at the end: a short summary of what was done, what was skipped and what needs a human decision. Each of these costs design and engineering time, and skipping them tends to show up as users who start a long task and then don't trust the result.

## Guardrails and stops

Set hard limits, including a maximum number of steps, a spend cap per run, a time limit and an allow-list of tools. Let the agent pause for human feedback at checkpoints or when it's blocked. Add a kill switch with a named owner, test in a sandbox before real data, and record every step.

Agents that read outside content, such as web pages, emails or uploaded files, carry an extra risk. Text in that content can carry instructions that steer the agent, which is called prompt injection. The danger grows when the same agent can also reach private data and act on the outside world. [Safety, security and governance](../agentic-ai/safety-security-and-governance.md) covers the named frameworks for this risk and the controls in depth.

Errors also compound in agents. A small mistake in step 2 shapes steps 3 to 8, and agents can loop, repeat a paid action or misread a tool result. [AI security and guardrails](../ai-security-and-guardrails/README.md) covers the wider set of threats.

## The tradeoffs

A workflow buys predictability and gives up flexibility. More autonomy buys speed, and you pay for it in oversight. More tools give the agent more power and also more ways to go wrong, including confusion about which tool to use. Long runs can do more, while errors and cost compound across the steps. And approval prompts buy safety at the cost of flow, which is why the next lesson spends time on approval fatigue.

## From the show: start supervised, then earn autonomy

Flo Crivello, CEO of the agent company Lindy, made the point about tools in plain terms.

> "Agents can also only do the things you gave them access to do. [...] unless you gave the agent the ability to issue a refund on Stripe, for example, it's not going to be able to do that, right?"
> — Flo Crivello, [*He built the top AI agent startup*](https://www.youtube.com/watch?v=fbeNnNh1LGY), The Growth Podcast, around 09:58

Jacob Bank, who runs an agent-automation company, described the two questions behind the autonomy ladder. His example in the episode was a competitor pricing tracker, which he'd run fully on its own because the AI is good at it and the stakes are low.

> "think about two axes one is how good is the ai likely to be at that task and the second is how high stakes is the task"
> — Jacob Bank, [*How to Build AI Agents to 10x your PM Productivity*](https://www.youtube.com/watch?v=SGUXMugyo6g), The Growth Podcast, around 05:25

Tyler Fisk, who builds multi-agent systems for clients, described the climb itself. He starts with a human checkpoint and widens autonomy case by case once the system is in production.

> "And you can begin to, once you have it in production, add more autonomy into the system where you then like know for these certain use cases, we can kind of auto send it."
> — Tyler Fisk, [*How to Build Multi-Agent AI Systems That Actually Work in Production*](https://www.youtube.com/watch?v=WVU7MCfFet4), The Growth Podcast, around 01:24:32

## Worked example: Mossdraft gets a refund tool

*Mossdraft is the invented support copilot used throughout this track. All details are made up for teaching.*

Support agents asked Mossdraft to go beyond drafting and "just issue the refund". The team listed the tools. `lookup_order` is read-only, `draft_reply` writes a draft, `tag_ticket` is reversible, `issue_refund` moves money, and `send_message` reaches the customer.

They chose a workflow with one agentic step. The fixed path was to look up the order, check the refund policy, draft a reply and propose a refund. The model chose the content and the code chose the order of steps. On the two questions, refunds were a task the model did reasonably well, with stakes that were real but capped by amount. So `issue_refund` started at autonomy level 2: Mossdraft prepares the refund and the support agent approves it with one click.

The limits were at most 8 steps and $0.50 of model spend per ticket, a $30 cap on refunds for any future level 3, and no deletes of any kind. A run that can't find the order stops and asks the agent. The team agreed in advance that, after four weeks of data, if approvals of small refunds were 98% unedited, it would consider level 3 for refunds under $30 only. Writing that condition down before launch kept the later decision from turning into a matter of mood.

## The tool and autonomy table

Fill one row in for each tool, then the run limits.

```text
Tool | What it does | Class (read / draft / act-reversible / act-irreversible) | Model good at it? | Stakes if wrong | Autonomy level (1–4) | Limit | Needs approval? | Undo?
```

```text
RUN LIMITS
Max steps: ___   Max spend per run: $___   Max time: ___   Allowed tools: ___
Stop and ask a human when: ___
Progress shown to user: ___   Steering mid-run: ___   Handoff summary: ___
Kill switch owner: ___   Log kept for: ___
```

## Where it goes wrong

- **An agent where a workflow would do.** The team pays in cost and risk and gets no benefit.
- **Over-powered tools.** One tool can do too much, so one bad decision does a lot of damage.
- **No stop.** The agent loops until the budget is gone, and the first sign is the invoice.
- **Repeated side effects.** A crash replays a paid action, and a customer gets refunded twice.
- **Silent autonomy too soon.** Actions run unwatched before there's evidence they're safe.
- **Hidden instructions.** Text in a page or file steers the agent.
- **A silent long run.** The user can't tell a working agent from a stuck one, and cancels both.
- **Approval fatigue.** Users click yes without reading.

## What to do next

- [ ] Ask whether a fixed workflow could do this job before you design an agent.
- [ ] Classify every tool, and give it an autonomy level from the two questions: how good, and how high the stakes.
- [ ] Put irreversible actions behind approval or tight caps.
- [ ] Set step, spend and time limits, and name a kill-switch owner.
- [ ] Make sure progress survives a crash without repeating paid actions.
- [ ] For long runs, design the progress view, the steering control and the handoff summary.
- [ ] If an agent reads outside content and can also act, read the safety lesson and put a human on the acting step.
- [ ] Log every run step by step, test in a sandbox first, and raise autonomy only with evidence.

## Related lessons

- [Practice: the agent spec and risk register](./agentic-flows-practice.md) turns this into a spec.
- [What an agent is and how much autonomy it needs](../ai-agents/what-an-agent-is-and-how-much-autonomy-it-needs.md) covers the concepts.
- [When not to build an agent](../ai-agents/when-not-to-build-an-agent.md) makes the case for workflows.
- [Safety, security and governance](../agentic-ai/safety-security-and-governance.md) covers prompt injection and controls in depth.
- [GenAI and agent platforms](../system-design/genai-and-agent-platforms.md) shows how the platform side works.

## Sources

- Anthropic, [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents), 19 December 2024, as of 2026-12-08: workflows versus agents, the advice to find the simplest solution, human checkpoints, stopping conditions such as a maximum number of iterations, sandboxed testing, and the tool-design example of requiring absolute file paths. The page notes that much of the tooling it describes has changed since December 2024, and it points readers to Anthropic's newer Managed Agents material.
- Mossdraft, its tools and its limits are invented for teaching. The two-question framing for autonomy is this lesson's judgement, informed by the guests quoted above.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
