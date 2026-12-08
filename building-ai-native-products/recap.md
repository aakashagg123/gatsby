# Building AI-native products — recap & real-world examples

*Part of [Building AI-native products](./README.md)*

*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

This page pulls the track together. It starts with a few real, sourced cases where the ideas show up, then a table with one judgement lesson and one practice lesson per skill, and it ends with a self-test you can use to check what stuck. The worked examples in the lessons all follow Mossdraft, an invented support copilot, so any question below that uses its numbers is an illustration rather than a report.

## Real-world examples

**Eighteen guidelines for human-AI interaction (2019).** Researchers at Microsoft proposed 18 design guidelines for human-AI interaction and later published them as an interactive library. They include "Make clear what the system can do", "Make clear how well the system can do what it can do", "Support efficient correction" and "Scope services when in doubt". The practices in [Designing for ambiguity](./designing-for-ambiguity.md) are written down and testable, so a team can use them as a review checklist rather than relying on taste.

**Workflows and agents are different things (2024).** Anthropic's engineering team describes workflows as systems where models and tools follow code paths set in advance, and agents as systems where the model directs its own process and tool use. It advises finding the simplest solution and adding complexity only when needed. That's the reason [Designing agentic flows](./designing-agentic-flows.md) starts from a workflow and adds agent freedom only where the task needs it.

**Tool design is interface design (2024).** The same post reports that, in its coding agent work, changing a tool so that it always required absolute file paths led the model to use it flawlessly. It also advises giving tool descriptions the same care as prompts. The [tool table](./agentic-flows-practice.md) is a design artifact for that reason, not an engineering detail left to the end.

**Capability is uneven (2023).** BCG's write-up of an experiment with its own consultants found that on a task chosen to sit outside the model's capability, consultants using GPT-4 performed 23% worse than those working without it. Tasks that look similar can fall on either side of what a model does well. [Probe on your own tasks](./model-intuition-practice.md), because a general score won't tell you where your edge lies, and [Product sense for AI](../product-sense/product-sense-for-ai.md) covers the study in more depth.

## Module recap

| Skill | Judgement lesson | Practice lesson | The question it makes you ask |
| --- | --- | --- | --- |
| 1. Vision and opinionated UX | [Designing for ambiguity](./designing-for-ambiguity.md) | [The AI feature spec](./ux-practice-the-ai-feature-spec.md) | What does the user see first, and what happens when the model is wrong? |
| 2. Model intuition | [Model intuition](./model-intuition.md) | [Probing and choosing models](./model-intuition-practice.md) | Where does this model fail on our inputs, and what does the fix cost? |
| 3. Pixels to evals to hill climbing | [From pixels to evals](./from-pixels-to-evals.md) | [Hill climbing](./hill-climbing-in-practice.md) | Which user action tells us the output was right, and is the gain bigger than the noise? |
| 4. Agentic flows | [Designing agentic flows](./designing-agentic-flows.md) | [The agent spec and risk register](./agentic-flows-practice.md) | What is the worst thing it can do, and what stops it? |
| 5. User understanding for agents | [How users behave with agents](./how-users-behave-with-agents.md) | [Researching agent interactions](./researching-agent-interactions.md) | When the agent is wrong, do users notice? |

The through-line is that an AI-native product is designed around uncertainty. You decide what the model should do, measure it with evals and improve it step by step. You shape the flow so that people can trust it, check it and correct it. And you keep watching how real people behave, because their trust moves over weeks and months, not only at launch.

> **Walk-away question:** *"For our feature, can I show the spec, the model choice, the eval set with a holdout, the agent's limits and risks, the research findings and the launch gate, and name the weakest of the five?"*

## Test yourself

1. **A new AI feature opens with a blank chat box. What is the likely problem, and what do you do first?**
   <details><summary>Answer</summary>Users don't know what to ask or what the system can do. Make it opinionated: set the scope, offer a starting point such as a ready draft, and design how uncertainty and correction appear. (<a href="./designing-for-ambiguity.md">Lesson 1</a>)</details>
2. **Name the parts of a one-page AI feature spec that a classic spec leaves out.**
   <details><summary>Answer</summary>Examples of accepted and rejected outputs, what happens when the model is unsure or wrong, a quality bar with a definition of pass, and a launch gate. (<a href="./ux-practice-the-ai-feature-spec.md">Lesson 2</a>)</details>
3. **Model capability is uneven. What does that mean, and how do you find the edge for your product?**
   <details><summary>Answer</summary>Capability is uneven, so a model can do a hard task and fail at an easy-looking one. You find the edge by probing on real inputs, reading the failures and keeping the cases that still fail. (<a href="./model-intuition.md">Lesson 3</a>)</details>
4. **A model fails because it lacks a policy fact. What is the first lever to try?**
   <details><summary>Answer</summary>Retrieval and context, not tuning and not a bigger model. Name the failure cause before you choose the fix. (<a href="./model-intuition.md">Lesson 3</a>)</details>
5. **In a bake-off, what do you set before you look at any result?**
   <details><summary>Answer</summary>The constraints: the quality bar, the latency the user will tolerate, the cost per use, and the must-not-fail cases. Then pick the cheapest model that meets all of them, and name a fallback. (<a href="./model-intuition-practice.md">Lesson 4</a>)</details>
6. **61% of drafts are sent with no edit. Is that good?**
   <details><summary>Answer</summary>Not necessarily. It may mean the output is good or that users didn't look, so sample and read the no-edit cases. In the lesson's invented example, 6 of 40 held a wrong detail. (<a href="./from-pixels-to-evals.md">Lesson 5</a>)</details>
7. **Why is a 2-point gain on a 200-case eval not a win?**
   <details><summary>Answer</summary>With 200 cases and an 80% pass rate, the rough 95% band is about plus or minus 5.5 points, so 2 points is inside the noise. Add cases or compare pairs. (<a href="./from-pixels-to-evals.md">Lesson 5</a>)</details>
8. **Why use offline evals and A/B tests together?**
   <details><summary>Answer</summary>Offline evals are fast and controlled, so they pick what to try. A/B tests measure what real users do, so they confirm what ships. Online scorers on live logs feed new failures back into the offline set. (<a href="./from-pixels-to-evals.md">Lesson 5</a>)</details>
9. **The dev score rose from 79% to 88%, and the holdout barely moved. What happened?**
   <details><summary>Answer</summary>The prompt was overfitted to the dev set, in the lesson's invented example by adding examples close to dev cases. Trust the holdout, refresh the dev set from production and keep the log. (<a href="./hill-climbing-in-practice.md">Lesson 6</a>)</details>
10. **Workflow or agent: how do you choose?**
    <details><summary>Answer</summary>Use a workflow when you can write the steps in advance. Use an agent when the number of steps is unknown and the path can't be fixed. Add complexity only when it helps. (<a href="./designing-agentic-flows.md">Lesson 7</a>)</details>
11. **What are the four levels of autonomy, and how does a product move up?**
    <details><summary>Answer</summary>Suggest (the agent proposes, the user does everything), act with approval (the user approves each action), act and notify (the agent acts within limits and tells the user), and act silently (the agent acts within limits and only logs what it did). Place each action by how good the model is at it and how high the stakes are, and move up only on evidence written down in advance. (<a href="./designing-agentic-flows.md">Lesson 7</a>)</details>
12. **What makes an approval prompt protect users?**
    <details><summary>Answer</summary>A plain preview of who, what and how much, with the reason and source, a safe default and no prompts on low-risk actions. Track approval and edit rates. (<a href="./agentic-flows-practice.md">Lesson 8</a>)</details>
13. **Define over-reliance and under-reliance, and say what the goal is.**
    <details><summary>Answer</summary>Over-reliance is accepting output without checking. Under-reliance is ignoring or redoing good output. The goal is calibrated trust, meaning reliance that matches reliability on each task. (<a href="./how-users-behave-with-agents.md">Lesson 9</a>)</details>
14. **Why ask "tell me about the last time the agent was wrong" instead of "do you trust it"?**
    <details><summary>Answer</summary>Specific past episodes show what people actually did. General opinions about trust often differ from behaviour, so they're a weak guide on their own. (<a href="./researching-agent-interactions.md">Lesson 10</a>)</details>
15. **What are the three parts of a launch gate?**
    <details><summary>Answer</summary>Ship, widen and roll back, each with numbers: quality on the holdout, severe incidents, rates such as light-edit, cost and latency, and a named kill-switch owner. (<a href="./capstone-ship-one-ai-native-feature.md">Capstone</a>)</details>

## Sources

- Saleema Amershi and others, [*Guidelines for Human-AI Interaction*](https://www.microsoft.com/en-us/research/publication/guidelines-for-human-ai-interaction/), Microsoft Research, 2019, and the [HAX Toolkit guidelines library](https://www.microsoft.com/en-us/haxtoolkit/library/), both as of 2026-12-08.
- Anthropic, [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents), 19 December 2024, as of 2026-12-08. The page notes that much of the tooling it describes has changed since December 2024.
- BCG, [How People Can Create—and Destroy—Value with Generative AI](https://www.bcg.com/publications/2023/how-people-create-and-destroy-value-with-gen-ai), 21 September 2023, as of 2026-12-08: participants using GPT-4 on a task outside the model's frontier performed 23% worse than those without it.
- Mossdraft and all numbers in the questions come from invented teaching examples.
