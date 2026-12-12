# Tools & function calling

*Part of [Agentic AI for the AI PM](./README.md)*
*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

Your team wants to give the support agent one more tool, "refund_order". In the ticket it looks like a config line. In practice you've just given software the power to move money, on its own judgment, at machine speed. Would you sign off on a new hire getting that power on day one without a conversation?

Tools are how a model stops writing text and starts doing things. The tool list is the real product surface of an agent: it sets what the agent can do, what can go wrong and much of what it costs. Two agents on the same model with different toolboxes are different products. This lesson is about reviewing that toolbox the way you'd review a permissions screen.

## How a tool call works

The mechanics are simple. You describe each function to the model with a name, a purpose and typed inputs. The model replies "call this one, with these arguments." Your code runs the call, or refuses it, and passes the result back. Then the model carries on.

```mermaid
sequenceDiagram
    participant U as User
    participant H as Harness (your code)
    participant M as Model
    participant T as Tool (search / code / API)
    U->>H: "Find our three biggest churn drivers"
    H->>M: prompt + tool definitions
    M-->>H: tool_call: query_warehouse(sql=...)
    H->>H: validate & check permissions
    H->>T: execute the call
    T-->>H: result (rows / error)
    H->>M: tool result appended to context
    M-->>H: next tool_call... (loop)
    M-->>H: final answer
    H-->>U: response with findings
```

Two arrows matter most. The model only ever *asks* for a call, and the harness, meaning your code around the model, *runs it and can say no*. Every control you'll want attaches at that step: allow-lists, approval prompts, rate limits, spend caps and logs. A model with tools is exactly as dangerous as the harness lets it be. Some platforms also let the agent's runtime call an outside service directly, which is convenient but removes that checkpoint, so make that trade on purpose.

What counts as a tool is broad. It includes search, running code, reading and writing files, business systems such as a CRM or a calendar, and driving a real screen. Code execution is one of the most general of these, because a small sandbox turns "things the model can describe" into "things it can do". Anthropic's post on code execution with the Model Context Protocol (MCP) shows why this matters for cost. In its example, loading only the tool definitions the agent needs, by exploring a file tree of tools, cut the token count from 150,000 to 2,000.

## Tool design is UX for a model

The model reads your tools the way a new colleague reads a manual. A few habits help it read well, and they are this lesson's advice rather than a standard.

- **Few and distinct beats many and overlapping.** When two tools do nearly the same thing, the model will sometimes pick the wrong one and waste turns. If two tools confuse you, they'll confuse it.
- **Pitch tools at the task, not the endpoint.** `book_meeting(person, topic, week)` beats making the model chain `list_calendars`, `get_availability`, `create_event` and `send_invite` across four calls it can fumble. Put your reliability in the tool, and save the model's judgment for the decision.
- **The description is a prompt.** Say what the tool is for, when *not* to use it, and what it returns, including on failure.
- **Errors should teach.** "Error 500" leaves the agent stuck. "Date must look like 2026-07-01" lets it fix itself.
- **Return what's needed, not everything that exists.** A tool that dumps a huge record into the context on every call raises cost and buries the signal ([Context & memory](./context-and-memory.md)).

## Skills as a team asset

Tools give an agent abilities. **Agent Skills** give it know-how: a folder holding instructions, and sometimes scripts and reference files, for doing one kind of task well. Anthropic introduced the format in October 2025 and published it as an open standard in December 2025. The standard's site says a growing number of agent products now support it.

The clever part is **progressive disclosure**, which means the agent loads a skill in stages. At startup it loads only each skill's name and a short description, which the standard puts at about 100 tokens. When a task matches, it reads the full instructions. Bundled files load only if the task needs them. So a team can keep many skills on hand without filling the context window.

Where a skill lives decides who gets it. Claude Code's documentation lists several homes. Personal skills sit in your home folder and project skills sit inside a code repository. Others come with a plugin, or are enterprise skills that an organisation deploys to every machine. For a project skill the docs say to "Commit it so your team gets it too." That turns a good habit of one person into the team's default.

Necoline Hubner, who says on the episode that she's a product manager at Together AI, describes how her team decides where a skill should live.

> "You want to keep it closest to the work you're trying to do. [...] I think this is repeatable. I'll see if I use this a few times. And if you do, then you can push it up to main."
> — Necoline Hubner, [*Inside the AI Stack of an $8.3B AI Company’s Product Team | Together AI*](https://www.youtube.com/watch?v=8TgxUPSuvNQ), The Growth Podcast, around 10:59

That's one team's practice, not a rule, but it gives you a sensible path: try a skill on a branch, prove it on real work, then share it. Tyler Folkman, whom his episode title introduces as Chief AI and Product Officer at JobNimbus, adds a view on who should write the first draft.

> "I would write the first pass by hand."
> — Tyler Folkman, [*How to Build Effective Product Loops in Claude Code, with Chief AI and Product Officer at JobNimbus, Tyler Folkman*](https://www.youtube.com/watch?v=XsnSvFo4MHQ), The Growth Podcast, around 29:34

Writing the skill is the easy half. Jiaona Zhang, whom her episode title introduces as CPO at Laurel, names the harder half when she talks about her company's long onboarding playbook.

> "How do I actually get people to do the playbook?"
> — Jiaona Zhang, [*How to Build a Company OS in Claude Code with Jiaona Zhang, CPO at Laurel*](https://www.youtube.com/watch?v=qsDX0PMKcaE), The Growth Podcast, around 14:58

A skill is one answer to her question, because the procedure runs where the work happens. It also brings a risk. Claude Code's docs warn that a skill in a repository can grant itself broad tool access through its `allowed-tools` field. They tell you to review that field before you run the agent there. Treat a shared skill like shared code: it needs an owner and a review. The team side of this is in [Context governance at scale](../context-engineering/context-governance-at-scale.md), and the mechanism is built step by step in [Skills and deferred loading](../harness-engineering/phases/08-extending-mcp-skills-retrieval/03-skills-and-deferred-loading/docs/en.md).

## Agents that drive a browser

Some agents don't call a clean interface at all. They look at the screen, move the mouse and type, the way a person would. Anthropic calls this **computer use**. In the loop its docs describe, the agent asks for a screenshot or a click, and your code performs it in a sandbox and sends back the result.

It is often the practical option when a system has no interface for software, but it has three costs. The first is money. The docs give about 1,000 to 1,800 input tokens per screenshot in their guidance on managing screenshot history, and say newer models accept larger images, up to 4,784 visual tokens each. Long loops pile them up. Pawel Huryn makes the same point from daily use.

> "the problem with those extensions is that they rely heavily on taking screenshots and screenshots mean a lot of tokens"
> — Pawel Huryn, [*PM's Guide to Claude - When to use Chat vs Cowork vs Code, with Pawel Huryn*](https://www.youtube.com/watch?v=bITUsUsrxjM), The Growth Podcast, around 01:05:30

The second cost is fragility. The docs note that the model sometimes acts as if a click worked without checking, and that dropdowns and scrollbars can be hard to hit. The third is attack surface, because every page the agent reads can carry hidden instructions. When Anthropic piloted its Chrome extension in August 2025, it reported that, in its own red-team tests, prompt-injection attacks succeeded 23.6% of the time without its safety measures and 11.2% with them in autonomous mode. That's better, and it's still far from zero. The same post tells users to avoid sites with financial, legal or medical data. The defences are in [The threat model and guardrails](../ai-security-and-guardrails/the-threat-model-and-guardrails.md).

## Integration and containment

MCP is an open standard for plugging tools into agents. Anthropic's December 2025 post on donating it to the Agentic AI Foundation cites more than 10,000 public servers. A tool maker ships one MCP server, and any client that speaks MCP can use it. The protocol's details and versions belong to [MCP and standard connectors](../api-integrations/mcp-and-standard-connectors.md), so this lesson keeps to the product point. An MCP server someone else wrote is outside code that your agent trusts, because its tool descriptions and results enter your context.

Two attacks follow from that. In **tool poisoning**, hidden instructions sit inside a tool's description, so the user sees a harmless function while the model reads and obeys the hidden text. The Open Worldwide Application Security Project (OWASP) keeps an MCP Top 10, still in beta, and lists it there as MCP03. In a **rug pull**, a tool passes review and then changes its definition later. A client that checks tools only once, at install, won't notice. Pin tool definitions and review them again when they change.

Containment is the other half. Run code in a **sandbox**, an isolated, throwaway environment with no production credentials and limited network access. Give each agent **least privilege**, the narrowest access that does the job: read-only where reading is enough, this folder rather than all folders, staging rather than production. Then sort every tool into tiers before launch. Reads are free, writes are logged, and anything that deletes, sends or spends needs a [person's approval](./safety-security-and-governance.md).

## Worked example: what forty skills cost at startup

*An invented example. The skill count and the 3,000-token skill size are assumed. The 100-token figure is the standard's rough guide for a skill's name and description.*

Say your team has written 40 skills, for things like release notes, churn analysis and support macros. Each full skill file is about 3,000 tokens.

| Design | What loads at the start of every session | Tokens |
| --- | --- | --- |
| Progressive disclosure | 40 names and descriptions × about 100 tokens | 4,000 |
| Everything loaded up front | 40 full skills × 3,000 tokens | 120,000 |

The first design loads 30 times less, and the gap is paid on every session before the agent has done any work. When a task needs one skill, the progressive design adds that skill's 3,000 tokens, for about 7,000 in total. The cost moves elsewhere: a skill whose description is vague won't be picked when it should be, so the description becomes the part worth reviewing hardest.

## Under the hood: a skill file

Here's a minimal skill in the open format. The `name` and `description` load at startup. The body loads only when the skill is used. The `allowed-tools` line is the one to read closely in review, because it pre-approves tools. The standard marks that field as experimental and says support varies between products.

```markdown
---
name: release-notes
description: Drafts customer-facing release notes from merged pull requests. Use when the user asks for release notes or a changelog.
allowed-tools: Bash(git log *) Read
---

1. List pull requests merged since the last tag.
2. Group them into New, Improved and Fixed.
3. Write one plain sentence per change. Never mention internal ticket numbers.
```

## Where it goes wrong

- **The kitchen-sink toolbox:** dozens of auto-generated API wrappers, so the agent spends its effort finding its way through your plumbing and still picks wrong.
- **Production credentials in the loop:** the "read the database" tool quietly has write access too, and someone finds out the day it matters.
- **Mute errors:** tools fail without saying why, so the agent retries the same broken call and gives up, or worse, doesn't.
- **Tools that flood the context:** every call returns the whole record, cost rises and quality drops.
- **Unvetted servers and skills:** community MCP servers and repository skills get installed like browser extensions, each one inside your agent's trust boundary.
- **The browser agent on autopilot:** a screen-driving agent is pointed at sensitive sites with no approval step.

## What to do next

- [ ] List your agent's tools from memory. For each, note read or write, reversible or not, and the worst thing it could do.
- [ ] Check that tools sit at task level (`book_meeting`) rather than endpoint level (`create_event`).
- [ ] Read three of your tool error messages, and ask whether the model could fix itself from them.
- [ ] Find out where your team's skills live, who owns each one, and who reviews the `allowed-tools` line.
- [ ] For any browser agent, check the sandbox, the site allow-list and the approval step for payments and sign-ups.

## Related lessons

- [What tool calling is](../tool-calling/what-tool-calling-is.md) and [Permissions, blast radius and the trust boundary](../tool-calling/permissions-blast-radius-and-the-trust-boundary.md) go deeper on the tool contract.
- [MCP and standard connectors](../api-integrations/mcp-and-standard-connectors.md) owns the protocol detail.
- [Context governance at scale](../context-engineering/context-governance-at-scale.md) covers who owns shared context.
- [The threat model and guardrails](../ai-security-and-guardrails/the-threat-model-and-guardrails.md)
- [Safety, security & governance](./safety-security-and-governance.md)

## Sources

- Anthropic, [*Code execution with MCP: Building more efficient agents*](https://www.anthropic.com/engineering/code-execution-with-mcp), 4 November 2025. The example that fell from 150,000 to 2,000 tokens. As of 2026-12-12.
- Invariant Labs, [*MCP Security Notification: Tool Poisoning Attacks*](https://invariantlabs.ai/blog/mcp-security-notification-tool-poisoning-attacks), 1 April 2025: hidden instructions in a tool's description, and tools that change after approval.
- Anthropic, [*Equipping agents for the real world with Agent Skills*](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills), 16 October 2025, updated 18 December 2025 to publish the format as an open standard. Source of the progressive disclosure stages and the advice to install skills only from trusted sources. As of 2026-12-12.
- Agent Skills, [overview](https://agentskills.io) and [specification](https://agentskills.io/specification). The format was developed by Anthropic and released as an open standard. Metadata is about 100 tokens per skill, and `allowed-tools` is experimental. As of 2026-12-12.
- Claude Code documentation, [*Extend Claude with skills*](https://code.claude.com/docs/en/skills). Where skills live, "Commit it so your team gets it too", and the warning to review a repository skill's `allowed-tools`. As of 2026-12-12.
- Anthropic, [*Donating the Model Context Protocol and establishing the Agentic AI Foundation*](https://www.anthropic.com/news/donating-the-model-context-protocol-and-establishing-of-the-agentic-ai-foundation), 9 December 2025. The count of public MCP servers.
- Claude documentation, [*Computer use tool*](https://platform.claude.com/docs/en/agents-and-tools/tool-use/computer-use-tool). The screenshot loop, about 1,000 to 1,800 input tokens per screenshot, and the reliability and injection warnings. As of 2026-12-12.
- Anthropic, [*Piloting Claude in Chrome*](https://claude.com/blog/claude-for-chrome), 25 August 2025, with updates on 24 November and 18 December 2025. Attack success fell from 23.6% to 11.2% in autonomous mode, and users are told to avoid sensitive sites. As of 2026-12-12.
- OWASP, [*MCP Top 10*](https://owasp.org/www-project-mcp-top-10/), a beta-stage project. MCP03 is Tool Poisoning. As of 2026-12-12.
- The worked example is invented. The skill count and the 3,000-token skill size are assumptions.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
