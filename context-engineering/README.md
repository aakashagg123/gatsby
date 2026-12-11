# Context engineering for the product leader

<!-- voice: human -->

An AI feature gives a confident, fluent, wrong answer. The model had access to more text than your team could ever read, and it still got the decision wrong. What it lacked was the right slice of that text, put in front of it at the moment it had to act: its instructions, the facts fetched for this request, what it remembered from before, and the live state from your tools. **Context engineering** is deciding what a model sees at that moment. Get it right and the feature reasons over grounded, current information. Get it wrong and the failure reads as "the model is bad", when the model never had a chance.

**A note on scope:** Other parts of this curriculum already cover context in engineering depth. [Context engineering](../content/00-foundations/context-engineering.md) treats the context window as a scarce, ordered resource. [Context & memory](../agentic-ai/context-and-memory.md) covers an agent's working memory and compaction. [Memory & context](../memory-and-context/README.md) treats memory as a decision about user trust. This module sits one level up. It is about context as a product leader's job: how to spec it, audit it, govern it across teams and evaluate it. Each lesson links out to the deeper treatment of any mechanism it names.

## Where the depth lives

This module touches several ideas that other lessons cover in full. When you want the deeper version, go here.

| Idea in this module | Where it's covered in depth |
| --- | --- |
| Context window mechanics, context rot, lost in the middle | [Context engineering (engineering depth)](../content/00-foundations/context-engineering.md) |
| Compaction, notes, sub-agents and the agent memory hierarchy | [Context & memory](../agentic-ai/context-and-memory.md) |
| Memory as a trust decision: scope, staleness, leakage, deletion | [Memory & context for the product leader](../memory-and-context/README.md) |
| Writing, sizing and pricing the context file a coding agent reads | [Specs and the context file](../ai-assisted-development/specs-and-the-context-file.md) |
| Prompt wording, structure, examples and versioning | [Prompt engineering](../prompt-engineering/README.md) |
| Retrieval design and retrieval quality | [RAG architecture](../content/03-rag/rag-architecture.md) |
| Output evals and eval-driven development | [Evaluation & observability](../evaluation-and-observability/README.md) |

## The knowledge graph

Every lesson hangs off one picture: the four things "context" means, and where the work sits at each stage of a product's life.

```mermaid
flowchart TB
  subgraph SHIFT["THE SHIFT — lessons 1-2"]
    Q1["Data-first: what data<br/>do we have?"] -->|"replaced by"| Q2["Context-first: what does<br/>THIS decision need?"]
    Q2 --> WHY["Why prompt engineering<br/>alone doesn't survive<br/>production"]
  end
  subgraph SOURCES["THE FOUR SOURCES — lesson 3"]
    I["Instructions<br/>& policy"]
    R["Retrieval"]
    M["Memory"]
    T["Live tool state"]
  end
  subgraph SPEC["OWNING IT — lessons 4-5"]
    CONTRACT["Context contract<br/>in the spec"]
    GOV["Governance across<br/>features & teams"]
  end
  subgraph PROVE["PROVING IT WORKS — lesson 6"]
    EVAL["Context evals,<br/>separate from<br/>output evals"]
  end
  subgraph WHEN["WHEN IT HAPPENS — lesson 7"]
    LIFECYCLE["Discovery, delivery,<br/>launch — a different<br/>job at each stage"]
  end
  Q2 --> I & R & M & T
  I & R & M & T --> CONTRACT
  CONTRACT --> GOV
  CONTRACT --> EVAL
  GOV --> LIFECYCLE
  EVAL --> LIFECYCLE
  LIFECYCLE -.->|"real usage becomes<br/>the next feature's context"| SOURCES
```

Read it in three passes. First the shift: the question that predicts an AI feature's quality moved from "what data do we have?" to "what does this decision need?", and a prompt alone can't answer that at scale. Then the system: four separate context sources feed every decision, and each one can be specified, governed and tested on its own. Then the loop: real usage becomes the raw material for better context on the next feature, aimed at what the model sees rather than how it behaves.

## The lessons

- [**What is context engineering, for a product leader?**](./what-is-context-engineering.md) covers the shift from data-first to context-first, the four things "context" means, and why the goal is the smallest useful context. It prices a handbook against three paragraphs.
- [**Why prompt engineering doesn't scale**](./why-prompt-engineering-doesnt-scale.md) is a diagnostic for fragility, no reuse and no memory, and says what the prompt still owns.
- [**The anatomy of a context pipeline**](./the-anatomy-of-a-context-pipeline.md) audits who owns each stage, finds the unowned seams, and shows what changes when an agent builds its own context. It also sets out the disagreement over compaction and bigger windows.
- [**Context as a spec-able requirement**](./context-as-a-spec-able-requirement.md) gives the context contract: what a PRD should name before an engineer has to guess, including a size budget.
- [**Context governance at scale**](./context-governance-at-scale.md) keeps shared policy, corpora and team memory consistent across features. It covers trust and permissions, and a shared repository as a team's memory.
- [**Evaluating context quality**](./evaluating-context-quality.md) grades whether the context was right, separately from whether the answer was good.
- [**Context engineering across the product lifecycle**](./context-across-the-product-lifecycle.md) covers the different job context work does at discovery, delivery and launch.

Each lesson opens with a situation, works through an invented example step by step, and ends with things to do next. Several include short, credited moments from practitioners who have been guests on The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)).

## Connects to other tracks

- [Prompt engineering](../prompt-engineering/README.md) is the craft inside context engineering. The prompt is one part of the context, and that module covers how to write, version and test it.
- [Context engineering (engineering depth)](../content/00-foundations/context-engineering.md) and [Context & memory](../agentic-ai/context-and-memory.md) cover the mechanics behind every context source this module names.
- [Memory & context for the product leader](../memory-and-context/README.md) covers memory, one of this module's four context types, as a trust decision.
- [Technical product management (TPM) for AI products](../technical-product-management/tpm-for-ai-products.md) covers the eval-driven operating loop and the data flywheel that the evals and lifecycle lessons connect to.
- [Technical sense for AI systems](../technical-product-sense/technical-sense-for-ai.md) maps the full request pipeline that the audit lesson examines.
- [AI-assisted development](../ai-assisted-development/README.md) applies the same ideas to the context file a coding agent reads.
- [Knowledge graphs](../knowledge-graphs/README.md) shows how a structured, governed knowledge asset can serve as a retrieval source.

**Close out the module:** [Recap, examples and a self-test](./recap.md).
