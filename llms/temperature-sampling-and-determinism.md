# Temperature, sampling & determinism

*Part of [LLMs for the product leader](./README.md)*
*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

A customer asks your support assistant whether they can cancel within 30 days, and gets a clear yes. An hour later their colleague asks the same question in the same words. This time the answer is a cautious "it depends on your plan", and both screenshots land in a support escalation with the subject line "Your bot contradicts itself." Your engineers look at the logs and find nothing broken. The model behaved exactly as built, and that's the part you need to understand before you answer the escalation.

When a model predicts the next token, it doesn't compute one fixed answer. It computes a list of candidate tokens, each with a probability, and then **samples** one, picking it at random but weighted by those probabilities. Usually it takes the likeliest; sometimes it takes a less likely one. This lesson covers the dials that shape that choice and why some current models no longer let you touch them. It also covers what to do when a feature really does need the same answer every time.

## A loaded die with an adjustable weighting

The [probabilistic software](../generative-ai/probabilistic-software.md) lesson describes a model as a loaded die rather than a switch. **Temperature** is the dial that sets how loaded the die is. Turn it down, and the die lands on the most likely face almost every time, close to a switch but never quite one. Turn it up, and the other faces become real contenders, so you see more variety and more chances of an odd result.

The die picture breaks in one way that matters. A die is rolled once per answer, but the model rolls once per token, hundreds of times in a single reply. An early unlikely pick changes every roll after it, which is how two answers can drift apart even though each individual roll was usually the obvious one.

```mermaid
flowchart TB
  PRED["Model computes likelihoods<br/>for many candidate<br/>next tokens"] --> DIAL{"Temperature dial"}
  DIAL -->|"low"| LOW["Heavily favors the<br/>most likely candidate<br/>→ steady, consistent output"]
  DIAL -->|"high"| HIGH["Less likely candidates<br/>become competitive<br/>→ varied, sometimes<br/>surprising output"]
  LOW --> SAMPLE["Sample one token"]
  HIGH --> SAMPLE
  SAMPLE -->|"feed back in,<br/>repeat for next token"| PRED
```

## Two related dials worth knowing by name

Temperature is the dial you'll hear about most, but two others shape the same step. **Top-p**, also called nucleus sampling, keeps only the smallest set of candidates whose probabilities add up to a threshold, such as 0.9. The long tail of unlikely ones is dropped entirely. **Top-k sampling** keeps only a fixed number of the most likely candidates, such as the top 40. You don't need the math to use them well. All three trade consistency for variety, and a good default for one feature can be the wrong default for another.

## Worked example: one token, three temperatures

*The scores are illustrative. The probabilities are computed from them, and the code in "Under the hood" reproduces every number.*

Say the model has just written "You can cancel" and is choosing the next token. To keep it small, imagine only three candidates, with raw scores (called logits) of 2 for "anytime", 1 for "within" and 0 for "only". Temperature divides each score before the scores become probabilities.

| Temperature | "anytime" | "within" | "only" |
| --- | --- | --- | --- |
| 0.5 (scores become 4, 2, 0) | 0.867 | 0.117 | 0.016 |
| 1 (scores stay 2, 1, 0) | 0.665 | 0.245 | 0.090 |
| 2 (scores become 1, 0.5, 0) | 0.506 | 0.307 | 0.186 |

At temperature 0.5, "only" turns up about 1.6 times in 100 picks. At temperature 2 it turns up about 19 times in 100, and in a support reply "you can cancel only..." starts a very different answer. That's the escalation from the opening, produced by a single token.

Now add top-p of 0.9 at temperature 1. Sort the candidates by probability and add them up until you reach 0.9: 0.665, then 0.665 + 0.245 = 0.910. Two tokens make the cut, so "only" is dropped and can't be picked at all. The two survivors are rescaled to 0.731 and 0.269. Top-k sampling with k = 2 gives the same result here, though with a real vocabulary of many thousands of tokens the two methods usually keep different sets.

## Setting the dial on purpose

Different jobs want different points on the dial, and that's a product decision. A low temperature suits tasks where consistency matters more than variety: pulling a field from a document, answering a factual support question, or producing code. A higher temperature suits tasks where variety is the point, like brainstorming names or drafting several taglines to choose from. One default applied to every feature isn't a neutral choice. It means some features are tuned for a job they don't do.

## Some current models take the dials away

Check your vendor's API before you plan around any of this. Take Anthropic's current models: Fable 5.2, Opus 5.5, Sonnet 5.5, Haiku 5.5 and several earlier ones. On these, a non-default `temperature`, `top_p` or `top_k` returns a 400 error on every request. On those models the `top_p` default is 0.99. So setting `top_p` to 1 returns an error, and so does sending both `temperature` and `top_p`, even at their defaults. From API version `2026-10-21`, sending any of the three at any value returns a 400 error on every model.

The four current models can think before they answer (see [What an LLM actually is](./what-is-an-llm.md#reasoning-models-more-tokens-before-the-answer)), and Anthropic steers them with a different control, **effort**. A higher effort level spends more tokens on thinking, and a lower one is faster and cheaper. Other vendors differ, so read each model's page. The product point doesn't change: variety and consistency are still decisions. On these models you make them with prompt wording, with effort and with checks on the output. A feature spec that says "temperature 0.2" needs rewriting when the team moves to one of them.

## Determinism is a spectrum

Even at the lowest temperature, a model may not give the same output twice. Research from Thinking Machines Lab, on an open model, traces much of the variation to the server rather than the model. The result can depend on how many other requests share the same batch, and that changes with load. In their test, 1,000 completions at temperature 0 gave 80 different texts, the most common appearing 78 times. With kernels redesigned so batch size didn't matter, all 1,000 were identical, at some cost in speed.

On a hosted API, you can't change the serving software yourself. So if your feature needs the exact same output for the exact same input every time, temperature alone won't get you there. The honest fix is usually a cache that stores the approved answer, or a rule-based check on top of the model. For the cancellation question, that might mean a stored, reviewed answer for the twenty most common policy questions, with the model handling the rest.

## From the show: the same input, two outputs

Brian Balfour, whom the host introduces as the founder of Reforge, says the old growth principles still hold for AI products. But he lists non-determinism as one of the new things they force you to think about.

> "the non-deterministic nature of these features that the same user can put in the same input and get two different outputs."
> — Brian Balfour, [*Reforge Growth Crash Course in 82 Minutes | The Brian Balfour Episode*](https://www.youtube.com/watch?v=sWWRBOXo6rA), The Growth Podcast, around 01:01:12

Elizabeth Laraki, a designer who worked on Google Search and Maps, describes what it's like from the user's side. She was using ChatGPT to plan a weekend in Madrid with her son. When a place turned out to be closed, she asked it to adjust the plan.

> "Regenerate the itinerary, but it would also hallucinate a little bit each time."
> — Elizabeth Laraki, [*Crash Course in AI Product Design from Google Search + Maps Designer, Elizabeth Laraki*](https://www.youtube.com/watch?v=83ajrVQDowc), The Growth Podcast, around 39:38

Her complaint, in this lesson's reading, is about more than a sampling dial. Each regeneration rebuilt the whole plan, so small random changes crept into the parts she hadn't asked to change. That points at a design fix as much as a model fix: change only the part the user asked about, and keep the rest fixed.

## Where it goes wrong

- **One temperature for every feature:** every feature runs on the same default, whether it wants consistency or variety.
- **Blaming the model for expected variation:** a normal low-probability pick is treated as a bug to hunt down in the prompt.
- **Assuming zero means identical:** a feature that needs exact reproducibility relies on the lowest temperature to provide it.
- **Specs that outlive the model:** a requirement says "temperature 0.2" and the new model rejects the parameter with an error.
- **Regenerating everything:** a user asks for one change, and the whole answer is rebuilt, with new random differences everywhere.

## Under the hood: temperature and top-p in a few lines

Temperature divides the logits before the softmax. Top-p sorts the probabilities, keeps the smallest set that reaches the threshold, and rescales. This standard-library sketch reproduces the worked example.

```python
import math

def softmax(logits, temperature=1.0):
    scaled = [x / temperature for x in logits]
    top = max(scaled)
    e = [math.exp(x - top) for x in scaled]
    return [x / sum(e) for x in e]

def top_p(probs, p):
    order = sorted(range(len(probs)), key=lambda i: -probs[i])
    kept, total = [], 0.0
    for i in order:
        kept.append(i)
        total += probs[i]
        if total >= p:
            break
    return {i: probs[i] / total for i in kept}

logits = [2, 1, 0]                       # "anytime", "within", "only" (illustrative)
for t in (0.5, 1, 2):
    print(t, [round(x, 3) for x in softmax(logits, t)])
# 0.5 [0.867, 0.117, 0.016]
# 1   [0.665, 0.245, 0.09]
# 2   [0.506, 0.307, 0.186]
print({i: round(v, 3) for i, v in top_p(softmax(logits, 1), 0.9).items()})
# {0: 0.731, 1: 0.269}
```

## What to do next

- [ ] List your AI features and write down, for each, whether it needs consistency or variety.
- [ ] Ask your team which sampling settings each feature sends, and whether the current model still accepts them.
- [ ] For any feature whose spec names a temperature, rewrite the requirement as an outcome, such as "the same policy question gets the same answer."
- [ ] Where exact repeatability matters, add a cache of approved answers or a rule-based check.
- [ ] Where users regenerate, design the flow to change only the part they asked about.

## Related lessons

- [Probabilistic software](../generative-ai/probabilistic-software.md): the product consequence of the mechanism in this lesson.
- [Generating text and the KV cache](../transformers/generating-text-and-the-kv-cache.md) in the Transformers track shows where sampling sits in the generation loop.
- [Prompting & in-context learning](./prompting-and-in-context-learning.md): the other lever that shapes what the model produces.
- [Evals](../content/04-evals-observability/evals.md): measuring quality across many runs, since no single run represents the rest.

## Sources

- Anthropic, Claude documentation,
  [Thinking](https://platform.claude.com/docs/en/build-with-claude/thinking), section "Sampling
  parameters". The list of models is Fable 5.2, Mythos 5.2, Fable 5.1, Mythos 5.1, Fable 5, Mythos 5, Mythos Preview,
  Opus 5.5, Opus 5, Opus 4.8, Opus 4.7, Sonnet 5.5, Sonnet 5 and Haiku 5.5. On them, non-default
  `temperature`, `top_p` or `top_k` return a 400 error. The `top_p` default is 0.99, so `top_p` of 1
  returns a 400 error, as does sending both `temperature` and `top_p`. From API version
  `2026-10-21`, any value returns a 400 error on every model. As of 2026-12-12.
- Anthropic, Claude documentation,
  [Effort](https://platform.claude.com/docs/en/build-with-claude/effort): effort affects all output
  tokens, including thinking; the default differs by model. As of 2026-12-12.
- Thinking Machines Lab,
  [Defeating Nondeterminism in LLM Inference](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/).
  On Qwen3-235B, 1,000 completions at temperature 0 gave 80 unique completions, the most common
  78 times. With batch-invariant kernels, all 1,000 were identical. The cause is batch size varying
  with server load. The deterministic version ran slower in their test. As of 2026-12-12.
- The support conversation, the three candidate tokens and their logits are invented. The
  probabilities are computed by the code in Under the hood.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
