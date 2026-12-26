# Attention

*Part of [Transformers for the product and technology leader](./README.md)*

*Last reviewed: 2026-10 · Volatility: medium*

<!-- voice: human -->

A support assistant gives a wrong refund answer, and the right policy was in its prompt the whole time, four pages down. The team's first instinct is to add more context. Before anyone does, there's a better question to ask: was the information missing, or was it present and ignored? Those two failures have different fixes, and telling them apart starts with knowing what attention does with the text you send.

If you haven't met attention before, read [the attention section of *What an LLM actually is*](../llms/what-is-an-llm.md#inside-the-model-attention) first, or follow one token through the [picture-led explainer](../explainers/one-token-through-a-transformer.md). Both walk through queries, keys and values with a worked example, and this lesson doesn't repeat them. It adds three things they leave out. You'll see why the scores are divided by a square root, what the mask does and how a broken one fools you, and a head you can build by hand and count.

## The one-line version, and the diagram

Each token makes a query, a key and a value. Its query is compared with the keys of the tokens it can see, and a softmax turns the scores into weights that add up to 1. The token's new vector is the blend of their values, mixed by those weights. A card catalogue is a handy picture: a normal lookup returns the one best card, and attention returns a blend of every page, weighted by how well each label matched. The picture breaks because the "labels" are learned numbers, not words, so a model can match confidently on the wrong thing.

```mermaid
flowchart LR
  X["token vectors"] --> Q["queries<br/>X · Wq"]
  X --> K["keys<br/>X · Wk"]
  X --> V["values<br/>X · Wv"]
  Q --> S["scores<br/>Q · Kᵀ ÷ √d_k"]
  K --> S
  S --> M["causal mask<br/>hide later tokens"]
  M --> W["softmax<br/>weights add to 1"]
  W --> O["output<br/>weights · V"]
  V --> O
```

Attention is the only step in a transformer where tokens exchange information. Everything else works on each token alone. That's why context length, cost and a whole family of long-prompt failures trace back to this one step.

## Why divide by the square root

A score is the dot product of a query and a key, each `d_k` numbers long, so it adds up `d_k` products. Vaswani and colleagues spell out the arithmetic in the original paper: if the numbers are independent with mean 0 and variance 1, the dot product has mean 0 and variance `d_k`. Long keys mean wildly spread scores.

Spread-out scores are a problem for the softmax. When one score is far above the rest, the softmax puts nearly all the weight on it. The paper's authors suspected that this pushes the softmax into regions where it has extremely small gradients, which slows learning. They divide the scores by `√d_k` to counteract it, which brings the variance back to 1.

You can watch this happen in the worked example below. The design lesson for you is narrower than the maths. A hand-written attention layer that skips this step can look fine on small tests and then train badly, so it's worth a line in a code review.

## The causal mask

A language model learns by predicting each next token from the ones before it. If token 5 could read token 6, it would simply copy the answer, and the training loss would fall to almost nothing without the model learning anything useful. The mask prevents that. Before the softmax, it sets the score for every later token to minus infinity, which is how the original paper describes it, and after the softmax those weights are exactly zero.

A leaky mask is one of the nastier bugs in this area, because it makes training look excellent. The model only meets the truth when it serves, where the future tokens don't exist yet, and quality falls off a cliff. If a training run looks far better than the last one and nobody can say why, the mask is one of the first places to look.

## Worked example: a head that reads the previous token

*This example is invented. The tokens and the hand-set weights are stated below, and every number comes from `transformers/code/lesson2_attention.py`, which asserts each one.*

The input is six tokens, `the cat sat on the mat`. We build one head by hand. Each key is a one-hot vector saying "I am position `i`". Each query asks for "the position before me", with a strength of 12, and the first token, which has nothing before it, asks for itself. Each value is the token itself, written as a one-hot vector over the five distinct words.

Run it with the scale and the mask, and read each output as the token it took in:

`the, the, cat, sat, on, the`

The first position reads itself, and every other position reads the token before it. The last row of weights, rounded to three decimals, is `[0, 0, 0, 0, 1.0, 0]`: all the weight sits on position 4, counting from 0, which is the second `the`, which is the token just before `mat`. Every row sums to 1, and every weight on a later token is exactly 0, so the mask works.

This isn't a toy pattern. Olsson and colleagues at Anthropic found heads like it, previous-token heads, in trained models. They paired them with *induction heads*, which complete a repeated sequence: having seen "A B" earlier, on seeing "A" again they predict "B". They present preliminary and indirect evidence that induction heads might be the mechanism behind the majority of in-context learning in large transformer models. The evidence is causal in small attention-only models and correlational in larger ones.

**Now the scale.** We draw random queries and keys with variance 1 and measure the variance of their dot products over 2,000 trials.

| Key length `d_k` | Variance of a dot product |
| --- | --- |
| 16 | 16.7 |
| 256 | 248.0 |

The variance tracks `d_k`, as the argument says. Then we draw 8 random keys at `d_k = 256`, 200 times, and record the largest softmax weight each time. Without the scale it averages 0.92, so the softmax picks one key almost every time. With the scale it averages 0.34, and the weight is shared.

## Reading attention weights

It's tempting to show a heat map of attention weights and call it an explanation of an answer. Jain and Wallace tested this across several language tasks in 2019 and concluded that attention weights largely don't provide meaningful explanations. The weights were frequently uncorrelated with gradient-based measures of which inputs mattered, and very different weights could give the same prediction. Wiegreffe and Pinter replied the same year that the answer depends on what you mean by explanation, and proposed tests for when attention can be read as one. Wiegreffe and Pinter's tests were built for recurrent models, and neither paper studied the large language models you'd buy today.

So reasonable researchers disagree, and that disagreement is itself the useful fact. Treat a heat map as one clue, and don't put it in front of a customer or a regulator as the reason for an answer.

## The tradeoffs

**Sharp or blurred.** Sharp weights pick one source and blurred weights average many. A trained model needs both, and it chooses per head and per token, which you don't control.

**Every pair or a window.** Full attention compares every pair of tokens. A window compares only nearby ones, which is cheaper and loses direct links to anything far back. [Lesson 4](./position-and-the-cost-of-context.md) puts numbers on that cost.

**Clean context or complete context.** Extra text can add a useful fact, and it also adds keys that compete for weight. Liu and colleagues found that models' performance was often highest when the relevant information sat at the beginning or end of a long input, and could degrade significantly when it sat in the middle. They tested models available in 2023, so measure your own, but the direction is a reason to send fewer, better passages.

## Where it goes wrong

- **Distractors.** A near-duplicate of the right passage takes weight from it.
- **Buried information.** The answer sits in the middle of a long prompt and gets less use, as Liu and colleagues found. See [RAG vs. long context](../rag-vector-databases/rag-vs-long-context-vs-finetuning.md).
- **Weights treated as proof.** A heat map is shown as the reason for an answer.
- **Unscaled scores.** A hand-written attention without the `√d_k` division can train badly at large key sizes.
- **A leaky mask.** A token can see the future in training, so training looks perfect and serving fails.

## Run it yourself

The file is `transformers/code/lesson2_attention.py`. It writes one head from scratch, using the matrix multiply from [Tensors](../tensors/matrix-multiplication.md).

```python
def attention(q, k, v, scale=True, causal=True):
    dk = len(q[0])
    scores = matmul(q, transpose(k), "attn")
    weights = []
    for i, row in enumerate(scores):
        row = [(s / math.sqrt(dk) if scale else s) if (not causal or j <= i) else float("-inf")
               for j, s in enumerate(row)]
        weights.append(softmax(row))
    return matmul(weights, v, "attn"), weights
```

The mask is the `j <= i` test, and the scale is the division by `math.sqrt(dk)`. Flip `scale` to `False` and the sharpness number jumps from 0.34 to 0.92. Flip `causal` to `False` and the previous-token head still works, but the assert that no weight falls on a later token fails, which is exactly the check you'd want in a real codebase.

## What to do next

- [ ] For each failure on a long input, find out whether the information was missing or present and ignored.
- [ ] Put the most important text near the start or the end of the prompt, and test it at other positions too.
- [ ] Remove near-duplicates and boilerplate from long inputs before adding more.
- [ ] Don't present attention heat maps as explanations.
- [ ] Ask engineering whether there's a test that fails if the causal mask leaks.

## Related lessons

- [What an LLM actually is](../llms/what-is-an-llm.md#inside-the-model-attention): queries, keys and values with a worked example.
- [One token through a transformer](../explainers/one-token-through-a-transformer.md): the same step, picture by picture.
- [The block](./the-block.md): how many heads work together, and what comes after attention.
- [Position and the cost of context](./position-and-the-cost-of-context.md): why the score table grows with the square of the length.
- [The context window](../llms/the-context-window.md): the same limits as a product constraint.
- [Retrieval quality](../rag-vector-databases/retrieval-quality.md): why sending fewer, better passages helps.

## Sources

- Vaswani et al., *Attention Is All You Need*, NeurIPS 2017 ([arxiv.org/abs/1706.03762](https://arxiv.org/abs/1706.03762)), as of 2026-12-26: section 3.2.1, scaled dot-product attention, the suspicion that large dot products push the softmax into regions with extremely small gradients, and the `1/√d_k` scale; footnote 4, a dot product of independent mean-0, variance-1 components has mean 0 and variance `d_k`; section 3.2.3, masking by setting illegal connections to −∞ before the softmax.
- Jain and Wallace, *Attention is not Explanation*, Annual Conference of the North American Chapter of the Association for Computational Linguistics (NAACL) 2019 ([arxiv.org/abs/1902.10186](https://arxiv.org/abs/1902.10186)), as of 2026-12-26: attention weights largely do not provide meaningful explanations; they are frequently uncorrelated with gradient-based feature importance, and different attention distributions can give equivalent predictions.
- Wiegreffe and Pinter, *Attention is not not Explanation*, Conference on Empirical Methods in Natural Language Processing (EMNLP) 2019 ([arxiv.org/abs/1908.04626](https://arxiv.org/abs/1908.04626)), as of 2026-12-26: the claim depends on the definition of explanation; four alternative tests for when attention can be used as explanation, in recurrent models.
- Olsson et al., *In-context Learning and Induction Heads*, Anthropic, 2022 ([arxiv.org/abs/2209.11895](https://arxiv.org/abs/2209.11895)), as of 2026-12-26: induction heads complete sequences like [A][B] … [A] → [B]; preliminary and indirect evidence that they might constitute the mechanism for the majority of in-context learning in large transformer models; causal evidence for small attention-only models and correlational evidence for larger models.
- Liu et al., *Lost in the Middle: How Language Models Use Long Contexts*, Transactions of the Association for Computational Linguistics, vol. 12, 2024, pp. 157–173 ([anthology page](https://aclanthology.org/2024.tacl-1.9/)), as of 2026-12-26: performance is often highest when relevant information is at the beginning or end of the input context, and can degrade significantly when models must use information in the middle of a long context.
- The tokens, the hand-set head and every number in the worked example are invented, and come from `transformers/code/lesson2_attention.py`, which asserts each quoted value.
