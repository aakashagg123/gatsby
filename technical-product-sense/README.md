# Technical product sense for the AI PM

<!-- voice: human -->

Product sense tells you *what* to build. Technical product sense tells you what it will take to
build it, and what the system will and won't let you do. You don't need to write the code. You need
to understand the shape of the system well enough to make good calls, to hear "add a button" and
see the queue behind it, and to hold an honest conversation with engineers about the tradeoffs.

For a PM moving into AI product management, this matters more than it used to. An AI feature is a
distributed system with a probabilistic part wired into the middle of it. Latency, cost, failure,
security and data flow stop being back-end details and become product decisions. This module builds
the mental models one system concept at a time. Each lesson opens with a situation, works one
invented example through with the numbers shown, and ends with things to do next. Most include
short, credited moments from practitioners who have been guests on The Growth Podcast with Aakash
Gupta ([news.aakashg.com](https://www.news.aakashg.com)).

## How the lessons fit together

A system is a request path, plus the contracts and data it moves through, the forces that degrade
it, and the risks and costs it carries. The AI capstone puts a probabilistic component in the
middle of all of it.

```mermaid
flowchart TB
  REQ["THE REQUEST PATH<br/>client → edge → services → data<br/>(how systems are built)"] --> API["APIs & contracts<br/>how components talk"]
  REQ --> DATA["Data & the data model<br/>where truth lives"]
  subgraph FORCES["THE FORCES THAT DEGRADE IT"]
    LAT["Latency & scale"]
    REL["Reliability & failure"]
    DEBT["Tech debt & estimation"]
  end
  subgraph RISK["WHAT IT RISKS AND COSTS"]
    SEC["Security & privacy"]
    ECON["Economics of infrastructure"]
  end
  REQ --- FORCES
  REQ --- RISK
  API & DATA & FORCES & RISK --> AI["THE AI CAPSTONE<br/>a model in the request path:<br/>cost & latency as UX, evals,<br/>observability, tenant boundaries"]
  AI --> CONV["Credible technical conversations<br/>and better product calls"]
```

1. [**How systems are built**](./how-systems-are-built.md) covers clients, servers and services,
   the path a request travels, and when the user should wait.
2. [**APIs & contracts**](./apis-and-contracts.md) covers requests and errors, idempotency,
   versioning, webhooks and model APIs as contracts with end dates.
3. [**Data & the data model**](./data-and-the-data-model.md) covers entities and relationships,
   live and analytical stores, consistency, and why "can we use this data?" is a product question.
4. [**Latency, scale & performance**](./latency-scale-performance.md) covers the latency budget,
   the levers, scaling, overload and the tail.
5. [**Reliability & failure**](./reliability-and-failure.md) covers retries, timeouts, fallbacks,
   the cost of nines and error budgets.
6. [**Tech debt & estimation**](./tech-debt-and-estimation.md) covers debt as interest, reading an
   estimate, and how teams budget time for paying debt down.
7. [**Security & privacy sense**](./security-and-privacy.md) covers authentication and
   authorization, hostile input, blast radius, privacy as a product surface and agents as
   identities.
8. [**The economics of infrastructure**](./economics-of-infrastructure.md) covers the four cost
   families, cost curves, and the napkin every feature deserves.
9. [**Technical sense for AI systems**](./technical-sense-for-ai.md) is the capstone. It covers
   the anatomy of an AI feature, evals and observability, scoping, and the cost of a wrong answer.

## Where the depth lives

This module stays at the altitude a PM needs. When you want the engineering depth behind an idea,
go here.

| Idea in this module | Where it's covered in depth |
| --- | --- |
| The boxes on the request path | [Core building blocks](../system-design/core-building-blocks.md) (system design) |
| Caches, queues and choosing a store | [Traffic, caching, APIs and storage choice](../system-design/traffic-caching-apis-and-storage-choice.md) (system design) |
| Consistency and the CAP theorem | [Distributed data and consistency](../system-design/distributed-data-and-consistency.md) (system design) |
| Retries, failover and operations | [Reliability and operations](../system-design/reliability-and-operations.md) (system design) |
| API contracts in engineering detail | [The request-response contract](../api-integrations/the-request-response-contract.md) (API integrations) |
| MCP servers and tool contracts | [MCP and standard connectors](../api-integrations/mcp-and-standard-connectors.md) (API integrations) |
| Authentication and authorization | [Authentication, authorization and the access control model](../access-control/authentication-authorization-and-the-access-control-model.md) (access control) |
| Prompt injection and AI guardrails | [The threat model and guardrails](../ai-security-and-guardrails/the-threat-model-and-guardrails.md), [red-teaming](../ai-security-and-guardrails/red-teaming-and-proving-your-defenses.md) and [governance](../ai-security-and-guardrails/governance-audit-and-compliance.md) (AI security and guardrails) |
| Cost per user and margins | [Unit economics](../business-acumen/unit-economics.md) (business acumen) |
| AI costs, budgets and forecasting | [Cost optimization](../cost-optimization/README.md) |
| Evals and observability | [Evaluation and observability](../evaluation-and-observability/README.md) |
| Responding when it breaks | [Incidents & postmortems](../technical-product-management/incidents-and-postmortems.md) (technical product management) |
| Model upgrades and retirements | [Technical product management for AI](../technical-product-management/tpm-for-ai-products.md) |
| Estimates when agents write code | [Measuring and governing](../ai-assisted-development/measuring-and-governing.md) (AI-assisted development) |

## Connects to other tracks

- [Latency / quality / cost / reliability tradeoffs](../content/06-strategy-tradeoffs/inference-stack-tradeoffs.md): the same tradeoffs when the system has a model in it.
- [Reliability, evals & ops](../harness-engineering/phases/09-reliability-evals-and-ops/README.md): retries, budgets and degraded mode built by hand.
- [The job executor (Flowable)](../flowable/phases/02-the-engine-state-and-transactions/04-job-executor/docs/en.md): durable async execution in a real engine.
- [Technical product management](../technical-product-management/README.md): turning system understanding into delivery.

When you've worked through the lessons, the [recap](./recap.md) pulls them together with a
self-test.
