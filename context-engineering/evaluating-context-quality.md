# Evaluating context quality

*Part of [Context engineering for the product leader](./README.md)*

*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

Picture an invented case. Your AI feature's eval score drops from 80% to 75% after a release. The team spends a week rewriting the prompt, and the score doesn't move. Then someone notices that the search index stopped updating on the day of the release. The prompt was never the problem, and no amount of rewording would have fixed it.

[Eval-driven development](../technical-product-management/tpm-for-ai-products.md) grades whether a feature's output is good. You need that, but on its own it can't tell you whether the model reasoned badly or was simply never shown what it needed. **Context evals** ask the narrower question first. Did the pipeline supply the right instructions, the right retrieved facts, the right memory and the right live state? Keeping "was the context right?" apart from "was the answer right?" turns a vague regression into a quick check.

## Two scores, not one

```mermaid
flowchart LR
  CTX["Context eval:<br/>was the RIGHT input<br/>assembled?"] --> MODEL["Model call"]
  MODEL --> OUT["Output eval:<br/>was the ANSWER good?"]
  CTX -.->|"fails here"| DIAG1["Fix retrieval, memory,<br/>or instructions"]
  OUT -.->|"fails here, context passed"| DIAG2["Fix the model, prompt,<br/>or reasoning"]
```

A failing output score with a passing context score points at the model and the prompt. A failing output score with a failing context score points upstream, at retrieval, memory or instructions, and prompt tuning can't fix an upstream miss. This lesson's judgment is that teams spend much of their debugging time reading model output for patterns, when checking what the model was shown would be faster. A context eval turns that check into a score you can repeat.

## Building a context eval set

Use the same discipline as an output eval set, aimed one layer earlier.

- **Retrieval recall:** For a graded set of real queries, did retrieval return the document that answers each one? Grade this apart from what the model does with it. [RAG architecture](../content/03-rag/rag-architecture.md) covers retrieval quality in depth.
- **Memory correctness:** For returning-user scenarios, did the right earlier fact surface, and only to the right audience? [Memory & context](../memory-and-context/README.md) explains what "right" means for each type of memory.
- **Instruction currency:** On a schedule, check that the encoded policy matches the current policy, rather than the one that held when the prompt was written.
- **Live-state freshness:** For time-sensitive answers, check how old the tool data was behind a sample of real responses, as well as whether the tool call succeeded.
- **Noise and size:** For the same queries, what share of the supplied context was relevant, and how many tokens did each request carry? A context with the right fact buried in a lot of irrelevant text can still fail, and it costs more. Track relevant share and size next to accuracy.
- **Conflicts:** Check whether two supplied sources disagree, such as an old policy page and a new one. The model has no way to know which one you meant.

When you change the model, rerun both sets. A newer model may handle long or noisy context better or worse than the old one. [Prompts in production](../prompt-engineering/prompts-in-production.md) has the upgrade steps.

## Worked example: 200 graded queries

*An invented case, with illustrative counts.*

Say you have 200 real questions, each graded with the document that answers it and a correct answer, and you run both evals on them.

- **Context eval:** Retrieval returned the right document for 164 questions, which is 82%, and missed it for the other 36.
- **Output eval:** The answer was right for 150 questions and wrong for 50.

Crossing the two results gives a small table.

| | Answer right | Answer wrong | Total |
| --- | --- | --- | --- |
| Right document retrieved | 145 | 19 | 164 |
| Right document missed | 5 | 31 | 36 |
| **Total** | **150** | **50** | **200** |

Check the sums: 145 + 5 = 150 right answers, and 19 + 31 = 50 wrong ones. Of the 50 wrong answers, 31 (62%) had no chance, because the model never saw the right document. Only 19 are model or prompt problems. The 5 right answers without the right document came from somewhere else, perhaps the model's general knowledge, and they won't hold for questions about your own policies.

The decision follows from that split. Most of the failures here start upstream, and the next sprint goes to retrieval. Tuning the prompt could at best help with the 19, and it can't touch the other 31. Without the context eval, all 50 failures would look alike.

## The quick triage

When one specific answer is wrong, do this before touching the prompt.

1. Pull the exact context the model was given for that call, as [the pipeline audit](./the-anatomy-of-a-context-pipeline.md) explains.
2. Check whether the needed fact was in there at all. If it wasn't, you have a retrieval or memory miss, not a model miss.
3. If it was there, was it buried in irrelevant text or contradicted by another source? Only when the context was clean is it a model or prompt problem worth iterating on.

This lesson's judgment is that skipping step 1 is a frequent reason prompt-tuning sessions run long without progress.

## Where it goes wrong

- **Output-only evals:** Only the final answer is graded, so a retrieval regression and a model regression look the same and get debugged the same slow way.
- **Prompt first:** The team reaches for prompt changes before checking whether the context was right, and spends its effort on the wrong layer.
- **A context eval that's never rerun:** The checks get built at launch and then go stale, just like the pipeline they were meant to watch.

## What to do next

- [ ] Grade context quality (retrieval, memory, instructions, live state) separately from output quality.
- [ ] For your last "the AI got worse" incident, check whether anyone looked at the context before blaming the model or prompt.
- [ ] Rerun context evals on a schedule, as you do output evals.
- [ ] Measure how much of the supplied context was relevant, as well as whether the right fact was present.

## Related lessons

- [The anatomy of a context pipeline](./the-anatomy-of-a-context-pipeline.md)
- [Technical product management for AI](../technical-product-management/tpm-for-ai-products.md) covers eval-driven development.
- [Building the eval stack in the right order](../evaluation-and-observability/building-the-eval-stack-in-the-right-order.md)
- [Context as a spec-able requirement](./context-as-a-spec-able-requirement.md)

## Sources

- The worked example is invented, and its query counts are illustrative.
