# Position, and the cost of context

*Part of [Transformers for the product and technology leader](./README.md)*

*Last reviewed: 2026-12 · Volatility: medium*

<!-- voice: human -->

A vendor tells you their model supports a million tokens, and your team wants to send whole contracts instead of the relevant clauses. It's a tempting simplification. But "supports a million tokens" is a claim about what fits, and it says nothing about what each request costs at that length, how long it takes, or how well the model uses the middle of it. This lesson explains why all three change with length, so you can ask for the numbers before the design is fixed.

Attention, from [lesson 2](./attention.md), has two blind spots and one large bill. It can't see order on its own, so position has to be added. It hasn't seen lengths beyond its training, so long inputs can go wrong quietly. And every token scores every other token, so the work grows with the square of the length.

## A seating plan and a handshake count

```mermaid
flowchart LR
  A["1,024 tokens<br/>1 M pairs"] --> B["8,192 tokens<br/>67 M pairs<br/>64 times more"] --> C["131,072 tokens<br/>17 B pairs<br/>16,384 times more"]
```

Without positions, tokens are guests in a room with no seats. Each guest can talk to all the others, but nobody knows who sat where. A position signal hands out seat numbers. The cost is the handshakes: if `n` guests each greet every other guest, there are about `n²` greetings, so 8 times the guests means 64 times the greetings. The analogy breaks in one place. Real guests get tired and skip greetings, and full attention never does, though the designs in [lesson 6](./variants-and-reading-a-model-card.md) teach it to skip some.

## Why attention can't see order

The score between two tokens depends only on their vectors, not on where they sit. Shuffle the input and the outputs come back shuffled the same way, with nothing inside attention able to tell the difference. So position has to be added from outside.

Causal models get a little order for free. A token can only see earlier tokens, so the one at position 5 sees five tokens and the one at position 50 sees fifty. Haviv and colleagues found that causal language models trained with no explicit position signal were still competitive with standard ones, and they conjecture that the causal mask lets a model infer how many tokens came before. GPT-2, the LLaMA models and Qwen3-Next all add an explicit signal anyway, as the table shows.

| Method | The idea | An example |
| --- | --- | --- |
| Sinusoidal | Add fixed sine and cosine waves of different speeds. | The original transformer. |
| Learned | A table of vectors, one per position, learned in training. | OpenAI's generative pre-trained transformer (GPT) model GPT-2. It fixes the maximum length. |
| Rotary (RoPE) | Turn each pair of numbers in a query and key by an angle that grows with position. | LLaMA models, per Chen and colleagues; Qwen3-Next's card configures it. |
| ALiBi | Subtract a penalty from each score that grows with distance. | Press and colleagues, built for longer inputs than training. |

Rotary has a property worth knowing. The score between a rotated query and a rotated key depends only on how far apart the two tokens are, so position enters as a distance, not an address. Its rotation angles are fixed by a formula, which the RoFormer paper calls pre-defined parameters, so rotary adds nothing to the parameter count. That's why [lesson 1](./the-shape-of-a-transformer.md) says a longer context costs a rotary model no extra weights.

## Going past the trained length

A model only sees certain positions in training, and beyond them its position signal is untested. Methods that rescale positions let a model run longer than it was trained for, with a little extra training. Chen and colleagues' Position Interpolation extended LLaMA models to 32,768 tokens with fine-tuning of up to 1,000 steps. YaRN, from Peng and colleagues, reports needing 10 times fewer tokens and 2.5 times fewer training steps than earlier methods.

This is how a spec sheet number can grow. Qwen3-Next's model card lists a context of 262,144 tokens natively, extensible to 1,010,000, and says the team validated up to 1 million tokens with YaRN. The same card warns that the common open-source implementations use static YaRN, which keeps one scaling factor for every input, "potentially impacting performance on shorter texts." So an extended limit is a setting with its own costs, and it's worth asking whether a vendor's headline length is native or extended.

## What the length costs

Count the multiply-adds in one layer for `n` tokens. Projections and the feed-forward layer cost `12nd²` and attention costs `2n²d`, so the two are equal when `n = 6d`. For a hidden size of 4,096 that's 24,576 tokens. Below it, the model's weights dominate the work. Above it, attention does, and every extra token costs more than the one before.

That crossover is a simplification, and it's worth knowing which way it bends. It assumes a feed-forward width of `4d` and counts every pair of tokens, with no saving from the causal mask, which could skip about half of them. A gated feed-forward layer or grouped-query attention, from [lesson 6](./variants-and-reading-a-model-card.md), moves the line. Read it as an order of magnitude: on a model of that width, inputs in the tens of thousands of tokens are where attention starts to own the bill.

Memory is a second bill. A plain implementation stores the full `n × n` score matrix for each head. FlashAttention computes the same exact result in tiles and never stores the whole matrix, and its authors report a memory footprint that grows linearly with sequence length. The compute still grows with the square. FlashAttention-3, from July 2024, reports up to 740 TFLOPs/s (trillion floating-point operations per second) on an H100 graphics processing unit (GPU) in 16-bit floating point (FP16), which its authors give as 75% utilization of the chip.

## Worked example: a shuffle, a rotation and a crossover

*This example is invented. Every input is stated below, and every number comes from `transformers/code/lesson4_position_cost.py`, which asserts each one.*

**Order-blindness.** A 2-layer model with `d_model = 16` and 4 heads (seed 5) reads the tokens `4, 9, 2, 7, 1`, then the same tokens in another order, with no mask. With no position signal, the outputs are the same rows in the new order: the largest difference is 0.0. Give it learned positions and the largest difference jumps to 11.9, because now the model knows the tokens moved.

**Rotary is relative.** We draw a random query and key of 16 numbers each (seed 6). The score for the query at position 10 and the key at position 4 is -5.144915. Move both 100 places on, to 110 and 104. The offset is still 6, and the score is still -5.144915. Change the offset to 3, at positions 10 and 7, and the score becomes -0.512778.

**The crossover.** A one-layer model with `d_model = 8` reads 48 tokens, which is `6 × d_model`. Attention costs 2 × 48² × 8 = 36,864 multiply-adds, and everything else costs 12 × 48 × 8² = 36,864. At 24 tokens, attention costs 9,216 and the rest 18,432. At 96 tokens, attention costs 147,456 and the rest 73,728. Halving the length quarters attention's cost, while doubling it quadruples that cost.

**The stored matrix.** For 32 heads and 16-bit numbers, one layer's full score matrices for one sequence would take:

| Tokens | Pairs (n × n) | Memory per layer |
| --- | --- | --- |
| 1,024 | 1,048,576 | 64 MiB |
| 8,192 | 67,108,864 | 4 GiB |
| 131,072 | 17,179,869,184 | 1 TiB |

A terabyte for one layer of one request is why storing the full matrix isn't an option at long context, and why tiled attention matters.

## The tradeoffs

**A longer window or a cheaper request.** Every extra token adds to every later token's attention, so the last tokens of a long prompt are the most expensive ones.

**The whole document or the right passages.** Sending everything costs more than retrieving the passages that matter, and it may not be more accurate. [RAG vs. long context](../rag-vector-databases/rag-vs-long-context-vs-finetuning.md) weighs the two.

**Exact or windowed attention.** Windowed attention cuts the cost and loses direct links to anything outside the window. Xiao and colleagues showed that a pure window fails once the text passes the cache size, and that keeping the first few tokens, which they call attention sinks, largely recovers it.

## Where it goes wrong

- **Length taken on trust.** A long-context claim is accepted from the spec sheet and never tested at your length.
- **Answer position.** Accuracy drops when the answer sits in the middle of a long input, as [lesson 2](./attention.md) describes.
- **Flat pricing for long inputs.** A cost plan built on short requests meets long ones.
- **Order bugs.** A pipeline shuffles chunks or drops position information in preprocessing.
- **Memory surprise.** A long request fits the weights and fails on attention or cache memory.

## Run it yourself

The file is `transformers/code/lesson4_position_cost.py`. Rotary embeddings take a few lines.

```python
def rope(vec, pos, base=10000.0):
    out = []
    for i in range(0, len(vec), 2):
        angle = pos / base ** (i / len(vec))
        c, s = math.cos(angle), math.sin(angle)
        out += [vec[i] * c - vec[i + 1] * s, vec[i] * s + vec[i + 1] * c]
    return out
```

There are no weights in it: the angle depends only on the position and a fixed base. The cost check runs a one-layer model with the multiply-add counter at 24, 48 and 96 tokens, and compares attention with everything else.

## What to do next

- [ ] Measure latency, cost and accuracy at your longest realistic input, next to a short one.
- [ ] Test with the answer at the start, the middle and the end.
- [ ] Ask whether each candidate's context limit is native or extended.
- [ ] Price long inputs knowing that cost grows faster than length.
- [ ] Ask whether your serving stack uses a tiled attention implementation.
- [ ] Check that preprocessing keeps the token order.

## Related lessons

- [Attention](./attention.md): where the score matrix comes from.
- [Generating text and the KV cache](./generating-text-and-the-kv-cache.md): the other memory cost of length.
- [The context window](../llms/the-context-window.md): the context limit from the product side.
- [Prefill vs. decode](../content/01-inference-internals/prefill-vs-decode.md): how length affects serving.
- [Cost optimization](../cost-optimization/README.md): pricing long inputs.

## Sources

- Vaswani et al., *Attention Is All You Need*, NeurIPS 2017 ([arxiv.org/abs/1706.03762](https://arxiv.org/abs/1706.03762)), as of 2026-12-26: section 3.5, sinusoidal positional encodings.
- OpenAI, *gpt-2* source code, [`src/model.py`](https://raw.githubusercontent.com/openai/gpt-2/master/src/model.py), as of 2026-12-26: a learned position table `wpe` with one row per position up to `n_ctx`.
- Su et al., *RoFormer: Enhanced Transformer with Rotary Position Embedding*, 2021 ([arxiv.org/abs/2104.09864](https://arxiv.org/abs/2104.09864)), as of 2026-12-26: rotary position embedding encodes absolute position with a rotation matrix and brings in relative position dependency in self-attention; section 3.2.2, the rotary matrix has pre-defined parameters `θ_i = 10000^(-2(i-1)/d)`.
- Press et al., *Train Short, Test Long: Attention with Linear Biases Enables Input Length Extrapolation* (ALiBi), 2021 ([arxiv.org/abs/2108.12409](https://arxiv.org/abs/2108.12409)), as of 2026-12-26: a penalty on query-key scores proportional to their distance, with no positional embeddings; a model trained on length 1,024 extrapolates to 2,048.
- Haviv et al., *Transformer Language Models without Positional Encodings Still Learn Positional Information*, Findings of the Conference on Empirical Methods in Natural Language Processing (EMNLP) 2022 ([arxiv.org/abs/2203.16634](https://arxiv.org/abs/2203.16634)), as of 2026-12-26: causal models without explicit positional encoding are competitive with standard models; the conjecture that causal attention lets a model infer the number of predecessors.
- Chen et al., *Extending Context Window of Large Language Models via Positional Interpolation*, 2023 ([arxiv.org/abs/2306.15595](https://arxiv.org/abs/2306.15595)), as of 2026-12-26: RoPE-based pretrained models such as LLaMA extended to up to 32,768 tokens with minimal fine-tuning (within 1,000 steps).
- Peng et al., *YaRN: Efficient Context Window Extension of Large Language Models*, 2023 ([arxiv.org/abs/2309.00071](https://arxiv.org/abs/2309.00071)), as of 2026-12-26: extension of RoPE models with 10 times fewer tokens and 2.5 times fewer training steps than previous methods.
- Qwen team, [*Qwen3-Next-80B-A3B-Instruct*](https://huggingface.co/Qwen/Qwen3-Next-80B-A3B-Instruct) model card, as of 2026-12-26: "Context Length: 262,144 natively and extensible up to 1,010,000 tokens"; performance validated up to 1 million tokens with YaRN; static YaRN "potentially impacting performance on shorter texts"; a `rope_scaling` setting for YaRN.
- Dao et al., *FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness*, NeurIPS 2022 ([arxiv.org/abs/2205.14135](https://arxiv.org/abs/2205.14135)), as of 2026-12-26: exact attention computed in tiles; section 4.3, a memory footprint that grows linearly with sequence length.
- Shah, Bikshandi, Zhang, Thakkar, Ramani and Dao, *FlashAttention-3: Fast and Accurate Attention with Asynchrony and Low-precision*, arXiv 2407.08608 v2, 12 July 2024 ([arxiv.org/abs/2407.08608](https://arxiv.org/abs/2407.08608)), as of 2026-12-26: on H100 graphics processors, FP16 reaching up to 740 TFLOPs/s (75% utilization).
- Xiao et al., *Efficient Streaming Language Models with Attention Sinks*, International Conference on Learning Representations 2024 ([arxiv.org/abs/2309.17453](https://arxiv.org/abs/2309.17453)), as of 2026-12-26: window attention fails when the text length passes the cache size; keeping the keys and values of initial tokens largely recovers it.
- The tiny models and every number in the worked example are invented, and come from `transformers/code/lesson4_position_cost.py`, which asserts each quoted value.
