# Evaluation & observability for the product leader

*Part of the [Generative AI family](../GENERATIVE_AI_ROADMAP.md).*

<!-- voice: human -->

An AI system fails quietly. A wrong answer looks just like a right one, and quality can slide with no code change at all. A model update behind an API can do it, and so can a prompt tweak with a side effect, or a document store that aged out from under a retrieval system. Evals tell you whether the system is good enough before a change ships. Observability tells you whether it's still working once real traffic hits it. Teams that put both off tend to hear about regressions from users first, which is the most expensive way to find out.

**A note on scope.** This topic is taught in five other places already, and this module links to them rather than repeating them. [Evals](../content/04-evals-observability/evals.md) and [Observability](../content/04-evals-observability/observability.md) carry the engineering depth. [Reliability & evals](../agentic-ai/reliability-and-evals.md) covers trajectory evals for agents. [Technical product management for AI](../technical-product-management/tpm-for-ai-products.md) treats eval-driven development as an operating discipline, and [From pixels to evals](../building-ai-native-products/from-pixels-to-evals.md) connects product signals to offline scores. This module answers the questions those lessons don't lead with: why this is worth paying for before a team feels ready, and in what order to build it. It also asks who decides pass or fail, and how far to trust a model judge. Two lessons cover that ground, and they link out for everything else.

## The knowledge graph

```mermaid
flowchart TB
  subgraph WHY["WHY IT'S THE JOB — lesson 1"]
    SPEC["The eval set is the spec<br/>for a system with no exact answer"]
  end
  subgraph ORDER["WHAT TO BUILD FIRST — lesson 2"]
    READ["Read traces first —<br/>error analysis"]
    GOLD["Then a golden set<br/>and a regression gate"]
    JUDGE["Then calibrated<br/>LLM-as-judge, at scale"]
    OBS["Then full observability —<br/>traces, spans, drift"]
  end
  SPEC --> READ
  READ --> GOLD --> JUDGE --> OBS
  OBS -.->|"the mature end state"| GATE["Nothing ships<br/>without a score"]
```

Read the picture as two questions in sequence. The first lesson asks why. An AI feature can't be specified the way ordinary software is, so the eval set has to do the spec's job. That makes it something a product leader should insist on rather than trade away. The second lesson asks what to build first. The stack has a build order. Jumping to dashboards before anyone has read real traces is a common way to spend heavily on tooling and too little on the judgement that makes it useful.

## The lessons

- [**Why eval investment is the job**](./why-eval-investment-is-the-job.md) makes the case for treating measurement as the product spec. It shows what skipping it costs, and works out whether a small golden set would even notice a regression.
- [**Building the eval stack in the right order**](./building-the-eval-stack-in-the-right-order.md) gives the sequence from a handful of read traces to a full practice. It also covers who owns the pass or fail call, and how to measure and correct a model judge.

Each lesson opens with a situation, works through an invented example step by step, and ends with things to do next. Both include short, credited moments from practitioners who have been guests on The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)).

## Where the depth lives

This module touches several ideas that other lessons cover in full. When you want the deeper version, go here.

| Idea in this module | Where it's covered in depth |
| --- | --- |
| Noise bands, pass@k and pass^k, online evals | [From pixels to evals](../building-ai-native-products/from-pixels-to-evals.md) |
| When to stop, holdout sets, overfitting to the eval | [Practice: hill climbing](../building-ai-native-products/hill-climbing-in-practice.md) |
| Rubrics that change as you read more failures | [Practice: probing and choosing models](../building-ai-native-products/model-intuition-practice.md) |
| Error analysis, golden sets, adversarial tests, LLM-as-judge | [Evals](../content/04-evals-observability/evals.md) |
| Traces, spans and drift | [Observability](../content/04-evals-observability/observability.md) |
| Cost per feature and per user journey | [Cost attribution](../content/04-evals-observability/cost-attribution.md) |
| Trajectory evals for agents | [Reliability & evals](../agentic-ai/reliability-and-evals.md) |
| Eval-driven development, and why the PM owns error analysis | [Technical product management for AI](../technical-product-management/tpm-for-ai-products.md) |
| The eval bar as acceptance criteria in a PRD | [Specs, PRDs & RFCs](../technical-product-management/specs-prds-and-rfcs.md) |
| True and false positives, recall and precision | [Measuring a model](../machine-learning/measuring-a-model.md) |
| A regression traced end to end | [One eval regression, traced to its cause](../explainers/one-eval-regression-traced.md) |

**📌 Close out the module:** [Recap & real-world examples](./recap.md).
