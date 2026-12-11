# Context governance at scale

*Part of [Context engineering for the product leader](./README.md)*

*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

A customer asks your web assistant about refunds and gets one answer. They ask the in-app helper the same question and get a different one. Both features belong to your company, and both read the refund policy. One team updated its copy in January, and the other never heard about the change. Could you find out why within an hour?

One AI feature's context is a design problem. Twenty features sharing policies, retrieval corpora and memory stores across teams is a governance problem, and it fails in ways a single-feature review never catches. The same refund rule ends up encoded three ways in three prompts. A corpus updated for one feature goes stale for another that shares it. After an incident, nobody can say what a specific model call saw six weeks ago. **Context governance** is the organisational layer that keeps shared context consistent and traceable across features.

## One source, many consumers

```mermaid
flowchart TB
  SRC["One shared context source<br/>(policy doc, corpus, org memory)"] --> F1["Feature A's prompt"]
  SRC --> F2["Feature B's retrieval"]
  SRC --> F3["Feature C's instructions"]
  SRC -.->|"updated"| V["Version + changelog"]
  V -.->|"who re-syncs?"| F1
  V -.->|"who re-syncs?"| F2
  V -.->|"who re-syncs?"| F3
```

Sources always change eventually, so a source changing is not the failure. The failure is that each consumer copied it at a different time, and nothing tells them a newer version exists. Governance answers two questions: who re-syncs, and how do you know when they haven't?

This lesson covers shared sources that more than one feature draws on. Two neighbouring questions have their own lessons. Trust in an individual user's memory, including staleness, leakage and the right to be forgotten, is in [When memory goes wrong](../memory-and-context/when-memory-goes-wrong.md). Provenance and quality for a structured knowledge graph are in [Governance, quality & trust](../knowledge-graphs/governance-quality-and-trust.md).

## Three moves that scale

- **One source of truth, versioned:** Each shared policy or corpus lives in one place, with a version and a changelog, rather than being pasted into each feature's prompt. A policy change becomes one edit instead of a hunt across every team's code.
- **A registry of consumers:** For each shared source, you know which features read it. Without the list, "we updated the refund policy" can't be followed by "so we told the three features that use it", because nobody knows there are three.
- **A staleness rule:** Decide, per source, how old is too old: a policy doc reviewed quarterly, say, or a corpus refreshed daily. Then alert when a consumer falls behind, as well as when the source itself goes untouched.

## A repo as the team's memory

Some teams now apply these three moves to the context they give their own AI assistants, and they do it with an ordinary shared code repository. The idea comes up on The Growth Podcast more than once.

Hannah Stulberg, whom the episode title introduces as a PM at DoorDash, walks through her team's repository in [*How to build a Team OS in Claude Code*](https://www.youtube.com/watch?v=0UArKLQ6bXA). Around 05:58 she argues that the top-level instruction file should stay very lean, because it loads in every session, while each folder carries its own small file that loads only when the work reaches that folder. Around 10:38 her test for what belongs in such a file is whether it's needed in most sessions. Around 21:28 she describes one person owning one area: the data scientist she works with owns the analytics folder. Jiaona Zhang, whom her episode title introduces as CPO at Laurel, shows a larger version in [*How to Build a Company OS in Claude Code*](https://www.youtube.com/watch?v=qsDX0PMKcaE): around 02:04, a company-wide repository with a folder for each function, from customer success to legal. Both are described here rather than quoted.

At Together AI the same question came up as a design choice for the whole team.

> "That led us to a bunch of decisions about what we wanted to do centrally and what we wanted to leave people to be free to do individually."
> — Charles Zedlewski, [*Inside the AI Stack of an $8.3B AI Company's Product Team | Together AI*](https://www.youtube.com/watch?v=8TgxUPSuvNQ), The Growth Podcast, around 03:15

When the host asks who keeps the shared context current, Necoline Hubner, who says on the episode that she's a product manager at Together, answers by area.

> "I think for the areas that, you know, the sandboxes or the customer intelligence that I own, it would be my responsibility."
> — Necoline Hubner, [*Inside the AI Stack of an $8.3B AI Company's Product Team | Together AI*](https://www.youtube.com/watch?v=8TgxUPSuvNQ), The Growth Podcast, around 09:23

These are one team's practices and the guests' views, not a standard. They do map neatly onto the three moves.

- **One owner per folder** is the registry of consumers turned around. Each area of shared context has a person who answers for it.
- **A lean root file, with folder files that load on demand,** is the size budget. Claude Code's documentation describes this loading behaviour: CLAUDE.md files in the directories above where you start load at launch, and those in subdirectories load once Claude reads, writes or edits a file in that subdirectory. The project file is shared with the team through version control.
- **Updates through review** is the staleness rule. In Hubner's description, a change from someone else arrives as a pull request like any other. This lesson recommends that every change to shared context go that way, so there's a record of who changed what and when.

How to write the file itself, how long it should be and what it costs per session are covered in [Specs and the context file](../ai-assisted-development/specs-and-the-context-file.md). This section is about who owns it.

## Worked example: what loads in a session

*An invented repository. The line counts and the tokens per line are assumed.*

Say a product team keeps its shared context in a repo with a root file and six area folders: customers, analytics, roadmap, research, support and engineering. Assume about 12 tokens per line.

| Design | What loads | Tokens |
| --- | --- | --- |
| Lean root, folder files on demand | Root file of 120 lines, every session | 120 × 12 = 1,440 |
| | Two folder files of 60 lines each, for a session that touches two areas | 2 × 60 × 12 = 1,440 |
| | **Total for that session** | **2,880** |
| Everything in the root | 120 + 6 × 60 = 480 lines, every session | 480 × 12 = 5,760 |

The lean design loads half as much for this session, and the saving grows with the number of areas a session doesn't touch. The governance gain matters more than the tokens, though. With six folder files there are six owners, and a stale customer list is one person's job to fix. With one 480-line file, everyone edits it and nobody owns it. The cost is real: a fact that belongs to two areas needs a home, and someone has to decide where.

## Trust and permissions: what may enter the context

Governance also decides which content may enter the context, and how far the model may trust it. Scale brings two problems.

- **Not all context is equally trusted:** Your own instructions are trusted. A retrieved web page, a customer email or a tool result is not, and any of them can contain text written to look like an instruction. That is *indirect prompt injection*, described by Greshake et al. (2023). Keep untrusted content clearly separated from instructions, and never let it grant new permissions. The layered defence is in the [security module](../ai-security-and-guardrails/the-threat-model-and-guardrails.md).
- **Retrieval must respect access rules:** If the retrieval step can fetch a document the current user may not read, the model can repeat it. Apply the user's permissions when you retrieve, not after the model has answered. Shared corpora make this harder, because one index may hold content for many audiences.

Add both to the registry. For each shared source, record who may read it and whether its content is trusted. Then a review can ask a concrete question: which untrusted sources reach which features, and what can those features do?

## Where it goes wrong

- **Policy drift:** The same rule is encoded in several features, updated in one, and left stale in the others.
- **The untraceable answer:** After an incident or a compliance request, nobody can reconstruct what a past model call saw.
- **Governance theatre:** A governance document exists, but no registry links a source to its consumers, so nobody can act on it when something changes.
- **The ownerless shared file:** A team context file grows with everyone's additions, nobody prunes it, and it slowly fills with stale and conflicting lines.
- **The over-permissive index:** Retrieval searches everything and filters later, so a question can surface a document the user should never see.
- **Untrusted text with authority:** A retrieved page or tool output sits next to the instructions with no separation, and text inside it is treated as a command.

## What to do next

- [ ] For each shared context source, check there's a version, a changelog and a list of the features that consume it.
- [ ] Make sure a policy change notifies every consuming feature, rather than relying on each team to notice.
- [ ] Test whether you could reconstruct exactly what a specific past model call was given.
- [ ] Mark each shared source trusted or untrusted, and check that retrieval applies the user's access rights first.
- [ ] If your team shares a context repository, give each folder a named owner and route changes through review.

## Related lessons

- [The anatomy of a context pipeline](./the-anatomy-of-a-context-pipeline.md)
- [Specs and the context file](../ai-assisted-development/specs-and-the-context-file.md) covers writing and sizing the file a coding agent reads.
- [Session, user & organizational memory](../memory-and-context/session-user-and-organizational-memory.md)
- [When memory goes wrong](../memory-and-context/when-memory-goes-wrong.md)
- [Governance, quality & trust (knowledge graphs)](../knowledge-graphs/governance-quality-and-trust.md)
- [Evaluating context quality](./evaluating-context-quality.md)

## Sources

- Claude Code documentation, [*How Claude remembers your project*](https://code.claude.com/docs/en/memory), as of 2026-12-11: CLAUDE.md files in the directory hierarchy above the working directory load at launch; files in subdirectories load once Claude reads, writes or edits a file in that subdirectory; the project file is shared through version control.
- Hannah Stulberg's views, [*How to build a Team OS in Claude Code with Hannah Stulberg, PM @ DoorDash*](https://www.youtube.com/watch?v=0UArKLQ6bXA), The Growth Podcast, around 05:58, 10:38 and 21:28. They are described here, not quoted, because the episode's speaker labels were inferred by machine.
- Jiaona Zhang's company repository, [*How to Build a Company OS in Claude Code with Jiaona Zhang, CPO at Laurel*](https://www.youtube.com/watch?v=qsDX0PMKcaE), The Growth Podcast, around 02:04. Described, not quoted.
- Kai Greshake et al., [*Not what you've signed up for: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection*](https://arxiv.org/abs/2302.12173), arXiv 2302.12173, submitted 23 February 2023: attackers place prompts in data an application is likely to retrieve, and applications blur the line between data and instructions.
- The worked example is invented. Its line counts and the 12 tokens per line are assumptions.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
