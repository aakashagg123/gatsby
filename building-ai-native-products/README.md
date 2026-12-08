# Building AI-native products

*Part of the [craft tracks](../README.md). It builds on [generative AI](../generative-ai/README.md), [LLMs](../llms/README.md), [agentic AI](../agentic-ai/README.md) and [evaluation and observability](../evaluation-and-observability/README.md).*

<!-- voice: human -->

Most software has a fixed flow. The user clicks, the system does one thing, and you can test every path before launch. An AI-native product works differently, because the user states a goal in their own words and the model answers in a way that can differ each time. Sometimes it also acts for the user, so you can't list every path in advance. Building that kind of product well takes judgement that most product training never covered, and this track is about that judgement.

It teaches five skills in order, with two lessons for each. The first lesson of a pair builds **judgement**, meaning what good looks like and why. The second is **practice**: a method, a fill-in template and a worked teardown you can copy into your own work.

1. **Vision and opinionated UX design.** Balance what a language model can do with what users need, in interactions that are open-ended and conversational.
2. **Model intuition.** Know which model to use, how to prompt it, and where its limits are.
3. **From pixels to evals to hill climbing.** Link interface decisions to measurable model quality, and improve that quality step by step.
4. **Agentic flows.** Design systems that take actions, keep context and stay safe.
5. **Deep user understanding for agent interactions.** Learn how people really behave when an agent works for them.

You build one feature across the whole track. Each practice lesson ends with a **capstone step**, and by the end you have a feature plan with a launch gate that you could take into a real review.

A note on scope. The track teaches the product craft, and it links to the modules that cover the engineering basics rather than repeating them. The product in the teardowns, a support copilot called Mossdraft, is **invented**. It's a composite made for teaching, so it has no company facts to check, and every number attached to it is made up. The lessons also quote practitioners from The Growth Podcast, credited in each lesson, as views rather than facts. There's no runnable code here, and the practice artifacts are templates and worksheets.

## Where the depth lives

| If you want the full depth on | Read |
| --- | --- |
| How to write a good prompt | [Prompt engineering](../prompt-engineering/README.md) |
| What models can and cannot do | [Capabilities and the jagged frontier](../llms/capabilities-and-the-jagged-frontier.md) and [Choosing a model](../llms/choosing-a-model.md) |
| Why AI output varies | [Probabilistic software](../generative-ai/probabilistic-software.md) |
| Building the eval stack | [Evaluation and observability](../evaluation-and-observability/README.md) |
| How agents work and how far to trust them | [Agentic AI](../agentic-ai/README.md) and [AI agents](../ai-agents/README.md) |
| Threats, guardrails and red-teaming | [AI security and guardrails](../ai-security-and-guardrails/README.md) |
| Running interviews and reading users | [User research](../product-sense/user-research.md) |
| Running a launch or an experiment | [Technical product management for AI](../technical-product-management/tpm-for-ai-products.md) |

## The knowledge graph

```mermaid
flowchart TB
  A["1-2 · Vision and UX"] --> B["3-4 · Model intuition"]
  B --> C["5-6 · Pixels to evals to hill climbing"]
  C --> D["7-8 · Agentic flows"]
  D --> E["9-10 · Users and agents"]
  E --> F["Capstone · ship one feature"]
  E -. "what you learn reshapes the design" .-> A
```

Read the graph as a loop rather than a ladder. **Vision** says what the feature is for, and **model intuition** says what the model can really do. **Evals** show whether it does it, and **agentic design** adds actions and the controls around them. **User research** shows what happens when real people use it, and that usually sends you back to the design with something you didn't know.

## The lessons

1. [Designing for ambiguity](./designing-for-ambiguity.md) builds judgement for AI product design: ambiguous input, opinionated defaults and uncertainty as a design material.
2. [Practice: the AI feature spec](./ux-practice-the-ai-feature-spec.md) gives you a one-page spec and an interaction-pattern library.
3. [Model intuition](./model-intuition.md) builds judgement about what models do well, badly and not at all.
4. [Practice: probing and choosing models](./model-intuition-practice.md) gives you a probe worksheet and a bake-off template.
5. [From pixels to evals](./from-pixels-to-evals.md) builds judgement for linking interface choices to model quality.
6. [Practice: hill climbing](./hill-climbing-in-practice.md) gives you an eval set, an error-analysis loop and a hill-climb log.
7. [Designing agentic flows](./designing-agentic-flows.md) builds judgement for tools, autonomy and failure modes.
8. [Practice: the agent spec and risk register](./agentic-flows-practice.md) gives you a spec, a risk register and an approval design.
9. [How users behave with agents](./how-users-behave-with-agents.md) builds judgement about delegation, trust and reliance.
10. [Practice: researching agent interactions](./researching-agent-interactions.md) gives you methods and an interview guide that fit agents.
11. [Capstone: ship one AI-native feature](./capstone-ship-one-ai-native-feature.md) assembles the plan and the launch gate.

Then read the [recap and real-world examples](./recap.md), which ends with a self-test.
