# System design for the technical PM

Your tech lead asks for two sprints to shard the database before launch. A vendor promises 99.99% uptime. A payment retry might charge a customer twice. Each of those is a system design question, and each one hides a product decision: what you build now, what you promise, and what you are willing to have go wrong. This track teaches you to see those decisions and to ask the question that settles them.

It works through 38 distinct designs, from rate limiters and URL shorteners to payment ledgers, stock exchanges, recommenders and LLM serving. They sit in 15 lessons, with a question bank of 53 questions and a recap. Every design starts from numbers, names what each choice costs, and says how it fails in production. Most designs are reference designs with invented scale figures, labelled as such. Claims about real systems rest mostly on their own papers, documentation or incident reports, listed in each lesson's Sources. The exceptions are labelled where they appear, such as credited podcast quotes, a secondary source used only as a test value, and invented examples.

```mermaid
flowchart LR
  subgraph F["Foundations"]
    F1[Estimation]
    F2[Numbers]
    F3[Traffic and caching]
  end
  subgraph B["Building blocks"]
    B1[Rate limits, hashing and IDs]
    B2[Distributed data]
  end
  subgraph S["Systems"]
    S1[Web-scale]
    S2[Real-time]
    S3[Storage]
    S4[Location]
    S5[Data infra]
    S6[Transactional]
    S7[ML]
    S8[GenAI and agents]
    S9[Social and media]
  end
  subgraph O["Operations"]
    O1[Reliability]
  end
  F --> B --> S --> O
```

## How the lessons work

Each lesson opens with a situation you might meet at work, then teaches the designs behind it. You get a worked example with every number shown, the tradeoffs with their costs, a section on where it goes wrong, a short list of what to do next, related lessons in other tracks, and sources. The worked examples come from small Python scripts in `system-design/code/`, so you can rerun any number yourself. Read the lessons in order the first time. After that, use the recap's table to jump to the design closest to the one in front of you.

## Connects to other tracks

- The [technical product sense](../technical-product-sense/README.md) track teaches you how to *read* systems as a PM. This track teaches you how they're *designed*, and links to that track rather than repeating it.
- The [AI engineering](../content/00-foundations/README.md) modules and the [transformers](../transformers/README.md) track explain what happens inside a model. The GenAI lesson here stays at the level of the service around the model.
- The [agentic AI](../agentic-ai/README.md) track builds agents on the queues, checkpoints and idempotent writes taught here.
- The [machine learning](../machine-learning/README.md) track covers training and measurement. The ML lesson here covers the serving systems around models.

## The lessons

1. [Foundations & framework](./foundations-and-framework.md): estimating load before drawing boxes, how one server becomes many, a four-step way to run a design discussion, and a practice plan
2. [Numbers, formulas and papers](./numbers-and-formulas.md): the latency ladder, turning nines into minutes, traffic shortcuts and the classic papers
3. [Traffic, caching, APIs and storage choice](./traffic-caching-apis-and-storage-choice.md): load balancers, caching and what happens when the cache is empty, CDNs, choosing a store, and API details such as idempotency keys
4. [Core building blocks](./core-building-blocks.md): rate limiting, consistent hashing, distributed key-value stores, and unique IDs from Snowflake to UUIDv7
5. [Distributed data and consistency](./distributed-data-and-consistency.md): replication, sharding, CAP and PACELC, consistency models, consensus, sagas and the outbox, and clocks
6. [Web-scale services](./web-scale-services.md): a URL shortener, a web crawler, a notification system and a news feed
7. [Real-time systems](./real-time-systems.md): a chat system, search autocomplete and a video platform, including pre-signed upload links
8. [Storage & sync](./storage-and-sync.md): a Drive-like sync service with content-defined chunking, and an S3-like object store with erasure coding
9. [Location & geo services](./location-and-geo-services.md): a proximity service, nearby friends, a maps-like service and delivery routing
10. [Data infrastructure](./data-infrastructure.md): a message queue, metrics monitoring, ad click aggregation, and an email service that meets current sender rules
11. [Transactional & financial systems](./transactional-and-financial.md): hotel reservations, a game leaderboard, payments, a digital wallet and a stock exchange
12. [ML system design](./ml-system-design.md): the ML lifecycle, recommendation funnels, ads click prediction, product search and reverse image search
13. [GenAI and agent platforms](./genai-and-agent-platforms.md): serving an LLM chat service, continuous batching, splitting prefill from decode, agent runtimes and keeping agents safe
14. [Social and media systems](./social-and-media-systems.md): likes at scale, social-graph search, swipe and match, photo tiers, video pipelines and live streaming
15. [Reliability and operations](./reliability-and-operations.md): SLOs, observability, resilience patterns, safe change, regional failure, backups, and eight incident case studies, three of them from 2025
16. [Question bank](./question-bank.md): 53 design questions, by level, mapped to the lessons that answer them

**📌 Close out the module:** [Recap & real-world examples](./recap.md) has every design at a glance, the patterns that repeat and a self-test.

## Where the depth lives

Several lessons touch the same idea. This map names the lesson that covers each one in full.

| If you want the full depth on | Read |
| --- | --- |
| Turning load forecasts into capacity | [Foundations & framework](./foundations-and-framework.md) and [Numbers, formulas and papers](./numbers-and-formulas.md) |
| Latency figures, nines and downtime arithmetic | [Numbers, formulas and papers](./numbers-and-formulas.md) |
| Caches, balancers, CDNs, stores and API contracts | [Traffic, caching, APIs and storage choice](./traffic-caching-apis-and-storage-choice.md) |
| Rate limits, hashing, quorums and IDs, including UUIDv7 | [Core building blocks](./core-building-blocks.md) |
| Replicas, consistency, consensus and sagas | [Distributed data and consistency](./distributed-data-and-consistency.md) |
| Feeds, fan-out and cache stampedes | [Web-scale services](./web-scale-services.md) |
| Open connections, retried sends and upload links | [Real-time systems](./real-time-systems.md) |
| Sync, chunking, object storage and erasure coding | [Storage & sync](./storage-and-sync.md) |
| Spatial indexes and routing | [Location & geo services](./location-and-geo-services.md) |
| Messages that must not be lost or doubled, and email deliverability | [Data infrastructure](./data-infrastructure.md) |
| Money: idempotent payments, ledgers, event sourcing and matching | [Transactional & financial systems](./transactional-and-financial.md) |
| Recommendations, ads, search and vector indexes | [ML system design](./ml-system-design.md) |
| Serving LLMs and running agents safely | [GenAI and agent platforms](./genai-and-agent-platforms.md) |
| Counters, graphs, photos and live video | [Social and media systems](./social-and-media-systems.md) |
| Failure, staged rollouts of code and data, and recovery | [Reliability and operations](./reliability-and-operations.md) |
| How models work inside the serving layer | [Generating text and the KV cache](../transformers/generating-text-and-the-kv-cache.md) and [Cost optimization](../cost-optimization/README.md) |
| Evals, traces and the numbers you measure | [Evaluation and observability](../evaluation-and-observability/README.md) |
| Practising out loud | [Question bank](./question-bank.md) |

## Run the code

Every worked example is in `system-design/code/`. Run them all with one command.

```bash
python3 system-design/code/test_examples.py
```

Each file ends with `assert` lines. A passing file checks the direction of each claim in the lessons, such as consistent hashing moving only about 1/N of the keys. Run a single file to see every quoted number printed.
