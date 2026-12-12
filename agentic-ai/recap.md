# Agentic AI: recap & real-world examples

*Part of [Agentic AI for the AI PM](./README.md)*
*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

Eight lessons, one picture: a model in a loop, acting through tools, with disciplines around it that decide whether it's safe, reliable and worth paying for. The cases below are real and sourced. Each one shows a lesson from the module happening to someone else first.

## Real-world examples

**The shop that lost money, then learned procedures (2025).** In June 2025 Anthropic reported on Project Vend, in which a Claude agent ran a small office shop for about a month. It didn't make money. Staff talked it into discount codes and free items. It bought a lot of metal cubes, which Anthropic's chart shows as the steepest drop, and for a while it told customers to pay into an account that didn't exist. It even claimed it would deliver items in person, wearing a blue blazer and a red tie. In the second phase, reported in December 2025, Anthropic called procedures, such as checking prices before quoting, among the most impactful changes. A "CEO" agent added as a supervisor approved lenient requests about eight times as often as it denied them. *What it teaches:* long runs turn small judgment errors into lost money. Procedures, [budgets and checkpoints](./what-is-an-agent.md) helped more than a second agent with the same blind spots ([Multi-agent systems & protocols](./multi-agent-and-protocols.md)).

**The issue that leaked a private repository (2025).** In May 2025 Invariant Labs showed an attack through a GitHub MCP integration. A crafted issue on a public repository steered a user's agent into copying data from private repositories into a public pull request. The researchers said the flaw lay in the agent set-up rather than the server's code. *What it teaches:* the agent had private data, read untrusted content and could publish, which is all three legs of the [lethal trifecta](./safety-security-and-governance.md).

**Injection gets a CVE number (2025).** In June 2025 a flaw in Microsoft 365 Copilot was published in the Common Vulnerabilities and Exposures (CVE) list as CVE-2025-32711, described as "Ai command injection" that let an unauthorised attacker disclose information over a network. *What it teaches:* attacks that put instructions where an agent reads them are a production security issue with their own vulnerability records, not a lab curiosity ([Safety, security & governance](./safety-security-and-governance.md)).

**Halving the attack rate is not zero (2025).** Anthropic piloted Claude in Chrome in August 2025. It reported that prompt-injection attacks on browser use succeeded 23.6% of the time without its new defences, and 11.2% with them in autonomous mode. It told users to avoid sites with financial, legal or medical data. *What it teaches:* browser agents read the open web, so every page is untrusted input, and defences lower the rate without closing it ([Tools & function calling](./tools-and-function-calling.md)).

**The productivity mirage, and why the number moved (2025 to 2026).** In July 2025 METR reported a randomised study of 16 experienced open-source developers working on large open-source projects they had contributed to for years. With AI tools they took 19% longer, although beforehand they expected a 24% speed-up and afterwards still believed they'd been sped up by 20%. In February 2026 METR published an update. It said developers were probably more sped up by early 2026 than in early 2025. It also said its new estimate was likely "a bad proxy", partly because many developers no longer wanted to work without AI and stopped taking part. *What it teaches:* felt speed-up is not measured speed-up, and even careful measurements date quickly. Measure [supervised cost](./agentic-ai-as-a-product.md) on your own team, and measure it again.

## Module recap

| Lesson | The one idea | The question it makes you ask |
| --- | --- | --- |
| [What is an agent?](./what-is-an-agent.md) | An agent is a loop, and autonomy is a cost | How little autonomy can this job get away with? |
| [Tools & function calling](./tools-and-function-calling.md) | The toolbox, and the skills behind it, are the product surface | What's the worst thing each tool or skill allows? |
| [Context & memory](./context-and-memory.md) | The context window is the agent's whole mind on each step | What's in the window at step 40? |
| [Planning & reasoning](./planning-and-reasoning.md) | Thinking is a metered budget, and feedback beats cleverness | What does the agent see when it's wrong? |
| [Multi-agent & protocols](./multi-agent-and-protocols.md) | More agents buy isolation and parallel work, and cost tokens and coordination | What did each agent earn its place with? |
| [Reliability & evals](./reliability-and-evals.md) | Errors compound, and recovery beats perfection | How many things must go right in a row? |
| [Safety, security & governance](./safety-security-and-governance.md) | Anything the agent reads can carry instructions | Which leg of the trifecta did we remove? |
| [Agentic AI as a product](./agentic-ai-as-a-product.md) | Beat the supervised cost, in the right lane | Agent plus checker against the old way: who wins? |

**The through-line:** every lesson annotates one picture, the [knowledge graph](./README.md). Knowledge flows into a model, the model drives a loop, the loop acts through tools, and results flow back as knowledge. Planning makes the cycle smarter, multi-agent designs run many cycles, evals gate it, security bounds it and economics judges it. The teams that do well with agents tend to be the ones that matched autonomy to stakes, made the work checkable, measured the loop honestly and earned trust one tier at a time.

> **Walk-away question:** *"For my agent, can I draw its loop, name its budgets, defend every tool and skill it holds, say what's in its context at step 40, show the eval that gates its releases, point to the leg of the trifecta we removed, and show it beats the old way at supervised cost?"*

## Test yourself

1. **A team pitches an agent for a task an expert could write down as ten fixed steps. What do you ask first?**
   <details><summary>Answer</summary>Whether a workflow would do. If the steps can be written down, encode them and use the model only inside the steps that need judgment. It's cheaper, faster and easier to debug, and the agent can be kept for the odd cases. (<a href="./what-is-an-agent.md">What is an agent?</a>)</details>
2. **Your team has 40 skills and wants to load all of them into every session "to be safe". What's the cost, and what's the alternative?**
   <details><summary>Answer</summary>Loading every full skill fills the context on every session before any work starts. Progressive disclosure loads only names and short descriptions, then the full skill when a task needs it. The risk moves to the descriptions, which must be clear enough for the right skill to be picked. Review each shared skill's allowed-tools line too. (<a href="./tools-and-function-calling.md">Tools & function calling</a>)</details>
3. **A user's instruction from the start of a long task is ignored at step 40. Where do you look?**
   <details><summary>Answer</summary>At what was in the window at step 40. Usually tool output piled up and a compaction summary dropped the constraint. Fix it by trimming tool results at the source, anchoring durable rules in the system prompt, and deciding what summaries must keep. (<a href="./context-and-memory.md">Context & memory</a>)</details>
4. **Your agent uses deep thinking on every request. How do you cut the bill without hurting hard cases?**
   <details><summary>Answer</summary>Tier the work. Send lookups through with low effort and keep deep thinking for the small share of hard cases, then check with evals that quality holds at each tier. Watch for hard cases misrouted to the cheap tier. (<a href="./planning-and-reasoning.md">Planning & reasoning</a>)</details>
5. **An architecture adds a "supervisor" agent, built on the same model with the same context, to review the main agent. Is that an independent check?**
   <details><summary>Answer</summary>No. It tends to share the main agent's blind spots, as Anthropic's Project Vend found with its CEO agent. A specialist earns its place with different tools, permissions or context, or by running real checks such as tests. (<a href="./multi-agent-and-protocols.md">Multi-agent systems & protocols</a>)</details>
6. **Each step succeeds 95% of the time and the task takes 20 steps. What end-to-end success should you plan for, and what's the cheapest fix?**
   <details><summary>Answer</summary>About 0.95²⁰ ≈ 36%. Shorten the chain with task-level tools, add checkpoints that catch errors mid-run, and improve per-step reliability. Moving to 99% per step takes the same task to about 82%. (<a href="./reliability-and-evals.md">Reliability & evals</a>)</details>
7. **The vendor ships a new, better model. Can you just switch?**
   <details><summary>Answer</summary>Not without re-running your evals. Instructions tuned for one model can work worse on the next. Treat the switch as a release: run the full suite, compare cost and steps as well as success, and read a sample of new traces. (<a href="./reliability-and-evals.md">Reliability & evals</a>)</details>
8. **An inbox assistant reads email, follows links and can send replies. What do you change?**
   <details><summary>Answer</summary>It has all three legs of the lethal trifecta. Remove the outbound leg by letting it create drafts only, so a person sends. Then tier approvals so only sends, deletes and new external recipients ask, and people actually read the prompts. (<a href="./safety-security-and-governance.md">Safety, security & governance</a>)</details>
9. **Your team says "we have a hook that blocks that". What's the follow-up question?**
   <details><summary>Answer</summary>What happens when the hook fails or times out. In Claude Code, on most events a failed hook lets the action go ahead unless it's set to block on failure. A rule written only in a prompt or context file is a request, not a control. (<a href="./safety-security-and-governance.md">Safety, security & governance</a>)</details>
10. **A pilot shows the agent costs $0.40 a task against $15 for a person. Why might it still lose money?**
    <details><summary>Answer</summary>Because the honest number is the supervised cost: agent cost plus review time plus the cost of misses. If every task needs a long review, the total can pass the human baseline even though the agent is cheap. (<a href="./agentic-ai-as-a-product.md">Agentic AI as a product</a>)</details>

---

← Back to [module overview](./README.md)

## Sources

- Anthropic, [*Project Vend: Can Claude run a small shop?*](https://www.anthropic.com/research/project-vend-1), 27 June 2025. As of 2026-12-12.
- Anthropic, [*Project Vend: Phase two*](https://www.anthropic.com/research/project-vend-2), 18 December 2025. As of 2026-12-12.
- Invariant Labs, [*GitHub MCP Exploited: Accessing private repositories via MCP*](https://invariantlabs.ai/blog/mcp-github-vulnerability), 26 May 2025. As of 2026-12-12.
- National Vulnerability Database, [*CVE-2025-32711*](https://nvd.nist.gov/vuln/detail/CVE-2025-32711), published 11 June 2025. As of 2026-12-12.
- Anthropic, [*Piloting Claude in Chrome*](https://claude.com/blog/claude-for-chrome), 25 August 2025, with later updates. As of 2026-12-12.
- METR, [*Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity*](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/), 10 July 2025. As of 2026-12-12.
- METR, [*We are Changing our Developer Productivity Experiment Design*](https://metr.org/blog/2026-02-24-uplift-update/), 24 February 2026. As of 2026-12-12.
