# Transformers — recap & real-world examples

*Part of [Transformers for the product and technology leader](./README.md)*

*Last reviewed: 2026-12 · Volatility: medium*

## Real-world examples

**The paper that started it (2017).** *Attention Is All You Need* has eight authors. Six are listed at Google Brain or Google Research. Of the other two, Aidan Gomez is listed at the University of Toronto, and the footnotes say his work was done while at Google Brain and Illia Polosukhin's while at Google Research. It dropped the recurrent networks that read text one word at a time and built a model on attention alone, with a feed-forward layer in each block. 🎯 *Takeaway:* that block, attention plus a feed-forward layer, is still the core of GPT-2, Mixtral and DeepSeek-V3, and the hybrids keep it in part, which is why [the shape](./the-shape-of-a-transformer.md) is worth learning once.

**Heads that copy (2022).** Anthropic researchers studied trained models and named heads with clear jobs: some look at the previous token, and induction heads finish a repeated pattern. They present preliminary and indirect evidence that induction heads might be the mechanism behind the majority of in-context learning in large models. 🎯 *Takeaway:* [attention](./attention.md) does nameable work, but Jain and Wallace found that attention weights largely don't give meaningful explanations, so don't use a heat map as the reason for an answer.

**Tiled attention (2022).** The FlashAttention authors kept the exact maths of attention and changed where the numbers live, working in small tiles and never storing the full score matrix. They report training speedups, such as 3 times on GPT-2 at a sequence length of 1K, and say the method enabled longer context in transformers. 🎯 *Takeaway:* [the score matrix is the cost of length](./position-and-the-cost-of-context.md), and a kernel change cut its memory without changing the answer.

**Sharing key and value heads (2023).** Meta's model card for Llama 2 says the 70B version uses grouped-query attention "for improved inference scalability", while the 7B and 13B versions don't. A smaller cache per token means more requests per machine. 🎯 *Takeaway:* [the cache sets concurrency](./generating-text-and-the-kv-cache.md), so an architecture choice became a capacity choice.

**Experts (2024).** Mixtral 8x7B has 8 feed-forward experts per layer and sends each token to 2. Its authors report 47 billion parameters in total and 13 billion active per token. 🎯 *Takeaway:* a [model card](./variants-and-reading-a-model-card.md) has two sizes, one for memory and one for compute.

**Latent attention and hybrids (2024 to 2025).** DeepSeek-AI reports that DeepSeek-V2 cut its cache by 93.3% against their earlier 67B model, using latent attention, and DeepSeek-V3 reached 671 billion parameters in total with 37 billion active. Qwen3-Next's card describes three Gated DeltaNet layers for every Gated Attention layer, and the Kimi Linear authors describe a layerwise hybrid of a linear-attention module with Multi-Head Latent Attention. 🎯 *Takeaway:* the cache formula in [lesson 5](./generating-text-and-the-kv-cache.md) is a starting point, so ask the vendor for the cache per token.

## Module recap

| Lesson | The one idea | The question it makes you ask |
| --- | --- | --- |
| [The shape of a transformer](./the-shape-of-a-transformer.md) | Five numbers on a spec sheet give parameters, memory and compute | What are the layers, width, heads, vocabulary and context, and what do they cost? |
| [Attention](./attention.md) | Each token blends the values of the tokens it matches | For our failures on long inputs, was the information missing or ignored? |
| [The block](./the-block.md) | Heads and feed-forward layers write notes into a shared stream, and the feed-forward layer holds two thirds of the weights | Where was this model compressed, and what did we test? |
| [Position and context](./position-and-the-cost-of-context.md) | Order must be added, and attention cost grows with the square of the length | What do latency, cost and accuracy look like at our longest input? |
| [Generation and the KV cache](./generating-text-and-the-kv-cache.md) | Keys and values are kept, so memory per request sets how many fit | How many requests fit beside the weights at our context length? |
| [Variants and the model card](./variants-and-reading-a-model-card.md) | Total parameters set memory, active parameters set compute, and key and value heads set the cache | What are total and active parameters and cache per token for each candidate? |

**The through-line.** A transformer is a stack of one repeated block, so the questions a leader brings to a model review, about memory, speed and cost, come down to counting. Count the parameters, then the multiply-adds, then the cache. A spec sheet hides several sizes behind one name: total parameters, active parameters, weight memory and cache per token. Turn the card into bytes and operations before you compare models.

> **Walk-away question:** *"For the model we plan to serve, can I state its total and active parameters, its cache per token, and how many requests fit on one machine at our context length?"*

## Test yourself

1. **GPT-2 small has 12 layers, a hidden size of 768, a vocabulary of 50,257 and 1,024 positions. About how many parameters does it have, and what share is in the embeddings?**
   <details><summary>Answer</summary>About 124 million: 124,439,808 by formula. The embeddings (tokens and positions) hold 39,383,808, which is 31.6%. (<a href="./the-shape-of-a-transformer.md">Lesson 1</a>)</details>
2. **In one block, which holds more parameters, attention or the feed-forward layer, and by how much?**
   <details><summary>Answer</summary>The feed-forward layer. Attention has four matrices of d by d, which is 4d². The feed-forward layer has two matrices of d by 4d, which is 8d². So, with a feed-forward width of 4d, the feed-forward layer holds two thirds of a block. (<a href="./the-shape-of-a-transformer.md">Lesson 1</a>)</details>
3. **A team doubles a model's hidden size. What happens to the size of a block?**
   <details><summary>Answer</summary>It multiplies by four, because block parameters grow with d². Doubling the number of layers only doubles it. (<a href="./the-shape-of-a-transformer.md">Lesson 1</a>)</details>
4. **What are queries, keys and values, in one sentence each?**
   <details><summary>Answer</summary>A query says what a token is looking for. A key says what a token offers. A value is what the token hands over when matched. (<a href="./attention.md">Lesson 2</a>)</details>
5. **Why are attention scores divided by the square root of the key length?**
   <details><summary>Answer</summary>A dot product of d_k numbers has variance proportional to d_k. Large scores push the softmax toward picking one key, and the original paper's authors suspected this leaves it with extremely small gradients. In the lesson's test at d_k = 256, the largest weight over 8 keys averages 0.92 without the scale and 0.34 with it. (<a href="./attention.md">Lesson 2</a>)</details>
6. **What does the causal mask do, and what goes wrong without it in training?**
   <details><summary>Answer</summary>It sets the score for every later token to minus infinity, so those weights are zero. Without it, a token could read the one it is meant to predict, so training would look perfect and the model would fail when serving. (<a href="./attention.md">Lesson 2</a>)</details>
7. **Why does a block whose output matrices are zero change nothing?**
   <details><summary>Answer</summary>Residual connections add each part's output to its input. With both output matrices at zero, each part adds nothing, so the block returns its input exactly and works as a no-op. (<a href="./the-block.md">Lesson 3</a>)</details>
8. **A model is compressed, and it still passes short tests. Why test long, multi-step tasks?**
   <details><summary>Answer</summary>The feed-forward layers hold two thirds of the block weights, so they're the biggest target, and Geva and colleagues tie them to how text patterns shape the next-word prediction. Attention is the only route between tokens. A cut to either can keep the average score and lose accuracy on inputs the short tests barely cover, so test the long and multi-step inputs your product depends on. (<a href="./the-block.md">Lesson 3</a>)</details>
9. **At what input length does attention start to cost more than the rest of a block, for a hidden size of 4,096?**
   <details><summary>Answer</summary>At about 6 times the hidden size, which is 24,576 tokens. Attention costs 2n²d multiply-adds and the rest costs 12nd², so they are equal at n = 6d. This is a simplification: it assumes a feed-forward width of 4d and no saving from the causal mask. (<a href="./position-and-the-cost-of-context.md">Lesson 4</a>)</details>
10. **A vendor says a model supports 128,000 tokens. What do you ask?**
   <details><summary>Answer</summary>What latency, cost and accuracy are at that length, with the answer at the start, middle and end. Whether the limit is native or extended. And whether the serving stack uses tiled attention. A full score matrix at 131,072 tokens, 32 heads and 16-bit numbers would take 1 TiB per layer. (<a href="./position-and-the-cost-of-context.md">Lesson 4</a>)</details>
11. **What does a KV cache hold, and what is its size?**
   <details><summary>Answer</summary>One key and one value vector for each token in each layer. The size is 2 × layers × key-value heads × head size × tokens × bytes per number. For a 7B-class shape (32 layers, 32 heads of 128) at 8,192 tokens and 16-bit, that is 4.0 GiB per sequence. (<a href="./generating-text-and-the-kv-cache.md">Lesson 5</a>)</details>
12. **The capacity plan for an 80 GiB accelerator counts only the weights. What's missing, and how do you fix the plan?**
   <details><summary>Answer</summary>The cache for each active request. Subtract the weights from the memory, then divide by the cache per request at your real prompt plus output length. In the lesson's example, the dense card leaves 67.4 GiB, which fits 16 requests of 8,192 tokens at 4.0 GiB each, before activations and overhead. (<a href="./generating-text-and-the-kv-cache.md">Lesson 5</a>)</details>
13. **One card has 32 key and value heads and another has 8, all else equal. What changes in serving?**
   <details><summary>Answer</summary>The cache per token falls to a quarter. On an 80 GiB accelerator in the lesson's example, 16 long requests fit with 32 heads and 68 with 8, which also trims the weights a little. (<a href="./variants-and-reading-a-model-card.md">Lesson 6</a>)</details>
14. **A mixture-of-experts model has 47 billion total and 13 billion active parameters. What does each number set?**
   <details><summary>Answer</summary>Total parameters set the memory needed to hold the weights. Active parameters set the compute per token. It needs the memory of a 47 billion model and computes like a 13 billion one. (<a href="./variants-and-reading-a-model-card.md">Lesson 6</a>)</details>

## Sources

- Vaswani et al., *Attention Is All You Need*, NeurIPS 2017 ([arxiv.org/abs/1706.03762](https://arxiv.org/abs/1706.03762)), as of 2026-12-26: first page, eight authors, six listed at Google Brain or Google Research, Aidan Gomez at the University of Toronto and Illia Polosukhin with no affiliation, with footnotes "Work performed while at Google Brain" and "Work performed while at Google Research"; a model based solely on attention, dispensing with recurrence.
- Olsson et al., *In-context Learning and Induction Heads*, Anthropic, 2022 ([arxiv.org/abs/2209.11895](https://arxiv.org/abs/2209.11895)), as of 2026-12-26: induction heads, and preliminary and indirect evidence that they might constitute the mechanism for the majority of in-context learning in large transformer models.
- Jain and Wallace, *Attention is not Explanation*, 2019 ([arxiv.org/abs/1902.10186](https://arxiv.org/abs/1902.10186)), as of 2026-12-26: attention weights largely do not provide meaningful explanations.
- Dao et al., *FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness*, NeurIPS 2022 ([arxiv.org/abs/2205.14135](https://arxiv.org/abs/2205.14135)), as of 2026-12-26: exact attention with tiling; a 3 times speedup on GPT-2 at sequence length 1K; FlashAttention enables longer context in transformers.
- Meta, [Llama 2 model card](https://raw.githubusercontent.com/meta-llama/llama/main/MODEL_CARD.md), as of 2026-12-26: sizes 7B, 13B and 70B; "The 70B version uses Grouped-Query Attention (GQA) for improved inference scalability", with the table marking GQA for 70B only.
- Jiang et al., *Mixtral of Experts*, 2024 ([arxiv.org/abs/2401.04088](https://arxiv.org/abs/2401.04088)), as of 2026-12-26: 8 experts per layer, two selected per token, 47B parameters with 13B active.
- DeepSeek-AI, *DeepSeek-V2* ([arxiv.org/abs/2405.04434](https://arxiv.org/abs/2405.04434)), as of 2026-12-26: Multi-head Latent Attention, KV cache reduced by 93.3% compared with DeepSeek 67B. *DeepSeek-V3 Technical Report* ([arxiv.org/abs/2412.19437](https://arxiv.org/abs/2412.19437)), as of 2026-12-26: 671B total parameters with 37B activated for each token.
- Qwen team, [*Qwen3-Next-80B-A3B-Instruct*](https://huggingface.co/Qwen/Qwen3-Next-80B-A3B-Instruct) model card, as of 2026-12-26: three Gated DeltaNet layers to one Gated Attention layer. Kimi Team, *Kimi Linear* ([arxiv.org/abs/2510.26692](https://arxiv.org/abs/2510.26692)), as of 2026-12-26: a layerwise hybrid of linear attention (Kimi Delta Attention) and Multi-Head Latent Attention.
- Geva et al., *Transformer Feed-Forward Layers Are Key-Value Memories*, 2021 ([arxiv.org/abs/2012.14913](https://arxiv.org/abs/2012.14913)), as of 2026-12-26: feed-forward layers operate as key-value memories whose values induce distributions over the output vocabulary.
- The numbers in the questions are invented or illustrative, and come from `transformers/code/`, where each lesson's file asserts them.
