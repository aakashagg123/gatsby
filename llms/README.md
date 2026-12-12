# LLMs for the product leader

*Part of the [Generative AI family](../GENERATIVE_AI_ROADMAP.md).*

<!-- voice: human -->

Sooner or later, a model will surprise your team. It will quote a policy you retired, give two customers two different answers to the same question, or cost twice what the plan said. When that happens, someone will call it a bug, and someone else will say "that's just how LLMs work." You want to be the person in the room who can tell which one it is, because the right fix is completely different in each case.

A large language model is the engine under most of this curriculum. It sits beneath the chat product, the coding assistant, the support agent and the summarizer alike. Many product leaders treat it as a black box, with text going in and text coming out. That gap is expensive, because the model's shape decides what your product can promise, what it costs and how it fails. This module opens the hood at the height a product leader needs. It doesn't repeat the deep engineering mechanics; it tells you which lesson to open when you need them.

## The knowledge graph

An LLM is one idea applied at scale, and every lesson in this module hangs off this picture.

```mermaid
flowchart TB
  subgraph CORE["THE CORE IDEA — lesson 1"]
    TOK["Tokens<br/>the model's units of text"]
    PRED["Next-token prediction<br/>guess the most likely<br/>next piece, one at a time"]
    TOK --> PRED
  end
  subgraph LIMIT["THE LIMITS — lessons 2–3"]
    CTX["Context window<br/>a fixed amount of text<br/>the model can see at once"]
    JAG["The jagged frontier<br/>uneven skill: strong here,<br/>weak there, no clean line"]
  end
  subgraph TALK["TALKING TO IT — lessons 4–5"]
    PROMPT["Prompting &<br/>in-context learning"]
    TEMP["Temperature & sampling<br/>why the same question<br/>can get different answers"]
  end
  subgraph CHOOSE["THE DECISIONS — lessons 6–7"]
    PICK["Choosing a model<br/>size, cost, latency,<br/>open vs. closed"]
    LEVER["Prompting vs. RAG<br/>vs. fine-tuning<br/>which lever, and when"]
  end
  PRED --> CTX
  PRED --> JAG
  CTX --> PROMPT
  PRED --> TEMP
  JAG -->|"shapes what to trust it with"| PICK
  PROMPT --> LEVER
  TEMP -.->|"a cost every layer inherits"| LEVER
  PICK --> LEVER
```

Read it in three passes. **The core idea:** a model does one thing, predicting the next token, and the rest follows from that. **The limits:** prediction works over a fixed window of text, and the skill it produces is uneven with no clean edge. **The decisions:** once you know how to talk to the model and why its answers vary, you can choose a model for each job and know which lever to reach for first.

## The lessons

- [**What an LLM actually is**](./what-is-an-llm.md) covers tokens, next-token prediction, attention (the step that lets each token look at the others), and why a frozen model can't learn from one conversation.
- [**The context window**](./the-context-window.md) covers why a model sees a fixed amount of text, why a fuller window can answer worse, and where the price jumps.
- [**Capabilities & the jagged frontier**](./capabilities-and-the-jagged-frontier.md) covers why a model can ace one task and fail an easier one, and how one blended score hides that.
- [**Prompting & in-context learning**](./prompting-and-in-context-learning.md) covers how to brief a model well, and how examples can fake a score.
- [**Temperature, sampling & determinism**](./temperature-sampling-and-determinism.md) covers why the same question can get two answers, and what to do when it mustn't.
- [**Choosing a model**](./choosing-a-model.md) covers capability, cost, latency, effort and routing as one decision.
- [**Prompting vs. RAG vs. fine-tuning**](./prompting-vs-rag-vs-finetuning.md) covers the order to try the levers in, and how to name the gap you have.

Each lesson opens with a situation, works through an invented example with the numbers shown, and ends with things to do next. Most include short, credited moments from practitioners who have been guests on The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)). Guests' views are theirs, and the lessons say so.

## Where the depth lives

This module is a front door. It summarises ideas that other lessons cover in full, so go there for the deeper version.

| Idea | Covered in full in |
| --- | --- |
| Attention, the transformer block and generation | [Transformers](../transformers/README.md), starting with [Attention](../transformers/attention.md) |
| Prefill, decode, the KV cache and the cost of each token | [Inference internals](../content/01-inference-internals/README.md) |
| What goes in the window, and how to manage it | [Context engineering](../context-engineering/README.md) |
| Retrieval against a long, cached prompt | [RAG vs. long context vs. fine-tuning](../rag-vector-databases/rag-vs-long-context-vs-finetuning.md) |
| Fine-tuning, from dataset to checking the result | [Fine-tuning](../fine-tuning/README.md) |
| The engineering trade-offs between prompting, retrieval, fine-tuning and distillation | [Strategy & tradeoffs](../content/06-strategy-tradeoffs/README.md), especially [Fine-tuning vs. ICL vs. RAG vs. distillation](../content/06-strategy-tradeoffs/finetune-vs-icl-vs-rag.md) |
| Routing requests between models automatically | [Model routing](../content/02-reliable-outputs/model-routing.md) |
| The full set of cost levers, and when to self-host | [Cost optimization](../cost-optimization/README.md) |

**📌 Close out the module:** [Recap & real-world examples](./recap.md).
