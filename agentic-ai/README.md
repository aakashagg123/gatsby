# Agentic AI for the AI PM

<!-- voice: human -->

Someone on your team will soon pitch "an agent" for something. It might be support, research, finance operations or code. The demo will look good, because demos of agents usually do. The questions that decide whether it becomes a product come later: how much freedom the agent really needs, what it can touch, what it costs once a person checks its work, and what happens when someone plants an instruction in a web page it reads.

A chatbot answers. An agent acts. Give a language model tools, a goal and permission to loop (look, decide, act, check the result, repeat) and you get software that can do things. The engineering behind this is real, and so is the hype on top of it, from a flood of new protocol acronyms to elaborate layered diagrams. This module is a plain map. It covers what an agent is and the machinery that makes it work: tools, context, memory and planning. It covers what changes when agents multiply, and the three disciplines that separate shipped agents from demos: reliability, security and unit economics.

## The knowledge graph

Agentic AI isn't a layer cake. It's a loop with disciplines attached, and every lesson in this module hangs off this picture.

```mermaid
flowchart TB
  subgraph CORE["THE CORE — lesson 1"]
    LLM["Language model<br/>reasoning & generation"]
    LOOP["The agent loop<br/>gather → decide → act → observe"]
    LLM <--> LOOP
  end
  subgraph KNOW["WHAT IT KNOWS — lesson 3"]
    CENG["Context engineering<br/>curation, compaction, offloading"]
    CTX["Context window<br/>(working memory)"]
    RET["Retrieval / RAG"]
    MEM["Persistent memory<br/>(files, notes, profiles)"]
  end
  subgraph ACTS["HOW IT ACTS — lesson 2"]
    TOOLS["Tools & function calling"]
    MCP["Integrations & MCP"]
    SBX["Sandboxes & permissions"]
  end
  subgraph THINK["HOW IT THINKS — lesson 4"]
    PLAN["Planning & decomposition"]
    REFL["Reflection & self-correction"]
  end
  subgraph MANY["WHEN AGENTS MULTIPLY — lesson 5"]
    MAS["Multi-agent patterns<br/>(orchestrator, subagents)"]
    PROTO["Agent protocols<br/>(MCP, A2A)"]
  end
  subgraph TRUST["WHY IT'S TRUSTED — lessons 6–7"]
    TRC["Traces<br/>(per-step record of every run)"]
    ERR["Error analysis<br/>open coding → failure taxonomy"]
    EVAL["Evals & observability"]
    GUARD["Guardrails<br/>(inline output checks)"]
    SEC["Security<br/>(prompt injection, least privilege)"]
    HITL["Human in the loop"]
  end
  subgraph PROD["WHY IT'S A BUSINESS — lesson 8"]
    ECON["Unit economics<br/>cost · latency · pricing"]
    WFC["Workflow capture<br/>service-as-a-software,<br/>outcomes not seats"]
    UX["Agent UX & user trust"]
    VP["Viable product"]
  end
  CTX --> LLM
  CENG --> CTX
  RET --> CTX
  MEM --> CTX
  LOOP --> TOOLS
  TOOLS --> MCP
  TOOLS --> SBX
  TOOLS -->|"results feed back"| CTX
  PLAN --> LOOP
  REFL --> LOOP
  LOOP --> MAS
  MAS --> PROTO
  LOOP -->|"every run leaves"| TRC
  TRC --> ERR
  ERR -->|"failure modes become evaluators"| EVAL
  EVAL -->|"gates changes to (offline)"| LOOP
  GUARD -->|"blocks bad outputs (inline)"| LOOP
  SEC -->|"bounds"| TOOLS
  HITL -->|"approves risky acts"| SBX
  LOOP --> ECON
  ECON --> VP
  ECON -->|"prices"| WFC
  WFC -->|"outcomes,<br/>not seats"| VP
  UX --> VP
  EVAL --> UX
```

Read it in three passes. **The spine:** knowledge flows into the model, the model drives the loop, the loop acts through tools, and tool results flow back as new knowledge. That cycle is the agent. **The amplifiers:** planning and reflection make each cycle smarter, and multi-agent patterns run many cycles at once. **The disciplines:** every cycle leaves a trace, error analysis turns traces into evals, guardrails police the loop as it runs, and evals gate changes before they ship. Security bounds every tool, a person approves what can't be undone, and economics decides whether any of it is a business.

## The lessons

- [**What is an agent?**](./what-is-an-agent.md) covers the loop, the range from workflow to agent, and when not to build one.
- [**Tools & function calling**](./tools-and-function-calling.md) covers how a model acts on the world, tool design, skills as a team asset, browser agents and containment.
- [**Context & memory**](./context-and-memory.md) covers the context window as working memory, retrieval, notes and stored memory.
- [**Planning & reasoning**](./planning-and-reasoning.md) covers the planning patterns, thinking as a budget, and why feedback beats cleverness.
- [**Multi-agent systems & protocols**](./multi-agent-and-protocols.md) covers orchestrators and sub-agents, and a plain map of the protocols.
- [**Reliability & evals**](./reliability-and-evals.md) covers compounding error, evals that grade the path, traces and the loop after launch.
- [**Safety, security & governance**](./safety-security-and-governance.md) covers prompt injection, the lethal trifecta and the Rule of Two, hooks as hard guardrails and agent identity.
- [**Agentic AI as a product**](./agentic-ai-as-a-product.md) is the capstone: where agents pay, supervised cost, pricing and designing for trust.

Each lesson opens with a situation, works through an invented example with the numbers shown, and ends with things to do next. Most include short, credited moments from practitioners who have been guests on The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)). Guests' views are theirs, and the lessons say so.

## Where the depth lives

This module is the hub. It summarises many ideas that other lessons cover in full, so go there for the deeper version.

| Idea | Covered in full in |
| --- | --- |
| The autonomy dial, and when not to build an agent | [AI agents](../ai-agents/README.md), especially [What an agent is and how much autonomy it needs](../ai-agents/what-an-agent-is-and-how-much-autonomy-it-needs.md) |
| Workflow patterns and where to build them | [Agentic workflows](../agentic-workflows/README.md), starting with [Choosing a workflow pattern](../agentic-workflows/choosing-a-workflow-pattern.md) |
| The tool contract and blast radius | [Tool calling](../tool-calling/README.md) |
| MCP versions and connectors | [MCP and standard connectors](../api-integrations/mcp-and-standard-connectors.md) |
| Context pipelines and shared team context | [Context engineering](../context-engineering/README.md) |
| Retrieval and stored memory | [Memory & context](../memory-and-context/README.md) |
| Prompt injection defences in depth | [AI security & guardrails](../ai-security-and-guardrails/README.md) |
| Agent identity and permissions across hops | [Access control for AI agents](../access-control/access-control-for-ai-agents.md) |
| Eval method, from error analysis to judges | [Evaluation & observability](../evaluation-and-observability/README.md) |
| Building the loop, tools, hooks and skills yourself | [Harness engineering](../harness-engineering/README.md) |

## Connects to other tracks

- [Tools & function calling reliability](../content/02-reliable-outputs/function-calling.md) is the contract layer under the agent's tool calls.
- [Knowledge graphs & LLMs](../knowledge-graphs/knowledge-graphs-and-llms.md) covers GraphRAG as durable agent memory.
- [Flowable](../flowable/README.md) compares orchestration by a shared engine with orchestration by autonomous agents.
- [Product sense for AI products](../product-sense/product-sense-for-ai.md) covers the taste and trust judgment that agent UX demands.

**Close out the module:** [Recap & real-world examples](./recap.md).
