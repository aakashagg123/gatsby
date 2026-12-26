# The shape of a transformer

*Part of [Transformers for the product and technology leader](./README.md)*

*Last reviewed: 2026-10 · Volatility: medium*

<!-- voice: human -->

Two vendors pitch you a model in the same week. One says 7 billion parameters, the other says 8, and someone in the room concludes that the 7 billion one will be cheaper to run. It might be. But a parameter count is one number, and what you pay for memory, speed and hardware depends on the shape behind it. By the end of this lesson you should be able to ask for that shape and turn it into a rough bill on one page, before anyone runs a test.

A **transformer** is a stack of identical blocks. Text goes in at the bottom as token ids, and each block rewrites a vector of numbers for every token. At the top, the last vector becomes a score for every word in the vocabulary. The model picks one token, adds it to the input and runs again. That's the whole loop, and because the blocks are identical, the questions in this lesson can all be answered by counting them.

## A stack that keeps one vector per token

```mermaid
flowchart TB
  T["token ids"] --> E["Embedding<br/>one vector per token, plus position"]
  E --> B1["Block 1<br/>attention + feed-forward"]
  B1 --> B2["Block 2"]
  B2 --> BN["... Block N"]
  BN --> N["Final norm"]
  N --> U["Unembedding<br/>one score per vocabulary word"]
  U --> S["Softmax<br/>probabilities for the next token"]
```

Picture a table with one row per token. The embedding fills each row with a vector of `d_model` numbers, and every block rewrites the table. Inside a block, attention lets a row read from other rows, which is the only place tokens exchange anything, and the feed-forward layer then reworks each row on its own. The table keeps the same shape all the way up, and only the last row is used to pick the next token.

The picture is a simplification in one way worth knowing. The rows aren't rewritten from scratch: each block adds its changes to what's already there, which [lesson 3](./the-block.md) calls the residual stream. The table view is still the right one for counting.

## Five numbers on the spec sheet

| Number | Symbol | What it sets |
| --- | --- | --- |
| Layers | `L` | How many blocks. Depth. |
| Hidden size | `d_model` | The length of each token's vector. Width. |
| Heads | `h` | How many attention comparisons run side by side. |
| Vocabulary | `V` | How many distinct tokens the model knows. |
| Context length | `n_max` | The most tokens it can read at once. |

These five give you the weights. A model card for a newer model adds a few more, such as key and value heads and experts, and [lesson 6](./variants-and-reading-a-model-card.md) reads one of those in full.

## Where the parameters live

In one block, attention has four matrices of size `d × d`, written `d` for `d_model`: query, key, value and output. That's `4d²` numbers. The feed-forward layer widens each vector to `4d` and narrows it back, which is two matrices of `d × 4d`, or `8d²`. So the feed-forward layer holds `8 / 12`, about two thirds, of a block, and Kaplan and colleagues use the same `12d²` per layer when they count model size. The two-thirds split holds when the feed-forward width is `4d`, which is the width the original paper used (2,048 for a hidden size of 512).

Outside the blocks sits the embedding table, with `V × d` numbers. The original transformer paper shares one matrix between the embedding and the output layer, and Hugging Face's GPT-2 implementation ties them the same way, so in those models the table counts once. Not every model ties them, so check the card.

The width matters more than the depth. Doubling `d` multiplies each block's weights by four, while doubling the layers only doubles the number of blocks. The vocabulary's share is largest in small models, because blocks grow with `d²` and the table only with `d`.

## Where the multiplies go

For one token, each weight in a block does one multiply-add, and a multiply-add counts as two floating-point operations (FLOPs). So a forward pass costs about `2N` FLOPs per token, where `N` is the parameter count without the embeddings. Kaplan and colleagues give the same estimate, `C_forward ≈ 2N`, plus a term that grows with the context.

Attention adds that context term. For a pass over `n` tokens, the scores and the weighted sum cost `2n²d` multiply-adds in each layer, counted the simple way, with every pair scored whether the mask hides it or not. At short inputs this is small next to `2N`, and at long ones it takes over, which is the subject of [lesson 4](./position-and-the-cost-of-context.md).

## Worked example: counting GPT-2 small on one page

*This example uses a published configuration and an invented tiny model. Every number comes from `transformers/code/lesson1_shape.py`, which asserts each one.*

The small model in OpenAI's generative pre-trained transformer (GPT) family GPT-2 has 12 layers, a hidden size of 768, a vocabulary of 50,257 and 1,024 positions, all from the GPT-2 paper. OpenAI's released code for the model fills in the rest. Its positions are learned, so they add a table of their own, and every layer has a bias. Each block has two layer norms, there's a final one, and the output layer reuses the token table. Put all of that through the formula and you get 124,439,808 parameters.

| Part | How it's counted | Parameters | Share |
| --- | --- | --- | --- |
| Embeddings (tokens and positions) | 50,257 × 768 + 1,024 × 768 | 39,383,808 | 31.6% |
| Attention, 12 blocks | 12 × (4 × 768² + 4 × 768) | 28,348,416 | 22.8% |
| Feed-forward, 12 blocks | 12 × (2 × 768 × 3,072 + 3,072 + 768) | 56,669,184 | 45.5% |
| Layer norms | 12 × 4 × 768 + 2 × 768 | 38,400 | 0.03% |

Inside the blocks, attention is 33.3% and the feed-forward layer is 66.7%. Nearly a third of this small model is the token and position tables, not the blocks.

Two published figures sit near this count, and they don't agree with each other. Hugging Face's model card for the smallest GPT-2 says 124M parameters, which our count matches. The GPT-2 paper's own table lists the smallest model as 117M. The paper doesn't explain the gap, and we won't guess at it. The useful habit is to quote the source of any parameter count you put in a plan.

**The tiny model.** The code also builds an invented model with 2 layers, `d = 16`, 4 heads, a vocabulary of 32 and 64 positions, with no biases and no norm weights. The formula gives 32 × 16 + 64 × 16 = 1,536 for the embeddings and 2 × (4 × 16² + 2 × 16 × 64) = 6,144 for the blocks, so 7,680 weights. Counting the real matrices gives 7,680 as well.

Then we run it on 8 tokens and count every multiply-add as it happens. Per token, the blocks cost 2 × 3,072 = 6,144 and the output matrix 16 × 32 = 512, so 6,656, and attention costs 2 layers × 2 × 8 × 16 = 512. Over 8 tokens that's 53,248 + 4,096 = 57,344. The counter reads 57,344. The model does exactly the arithmetic the formula predicts, which is the point of the module: once you trust the formula, you can count a model you'll never run.

## The tradeoffs in the shape

**Deep or wide.** More layers mean more rounds of read and rewrite on each token's vector, and more width gives each round more room. Both cost parameters. Depth also costs latency, because layers run one after another and can't be done side by side.

**A big vocabulary or a small one.** A larger vocabulary cuts text into fewer tokens, which saves work on every request. You pay for it in a larger embedding table and output matrix.

**Long context or memory.** For models with rotary positions, covered in [lesson 4](./position-and-the-cost-of-context.md), a longer `n_max` adds no parameters at all. It costs you in request memory and in the attention term instead, and those costs grow with every token a user sends.

**Total or active parameters.** A mixture-of-experts model uses only part of its weights for each token, so it has two sizes. DeepSeek-AI's DeepSeek-V3 report (December 2024) gives 671 billion parameters in total and 37 billion active per token. The Qwen team's Qwen3-Next-80B-A3B model card (published September 2025) gives 80 billion in total and 3 billion active. Dividing those, the active share is about 5.5% and 3.75%, both under a tenth (derived). Total sets the memory you need, and active sets the compute, so one headline number can mislead you by more than ten times. [Lesson 6](./variants-and-reading-a-model-card.md) covers these models.

Here's the question to bring to the next model review: *"What are the layers, hidden size, heads, vocabulary and context length, and what do they give us for weights, memory per request and compute per token?"* Lesson 6's illustrative cards show why it matters. A dense card with 6.74 billion parameters and a grouped-query card with 5.93 billion differ by four times in cache memory per token (derived from those cards), a gap the headline size doesn't show.

## Where it goes wrong

- **Counting only parameters.** The headline number leaves out the cache that each request adds, which [lesson 5](./generating-text-and-the-kv-cache.md) sizes.
- **Forgetting the embedding.** In GPT-2 small, 31.6% of the weights are the token and position tables.
- **Mixing up depth and width.** Going from 32 to 40 layers adds 25% more blocks. A change in width changes each block by its square.
- **Trusting a rule past its range.** "Two FLOPs per parameter" leaves out attention, which dominates at long inputs.
- **Comparing models across vocabularies.** Cost per token and cost per word differ when the tokenizers differ, so compare on your own text.
- **Comparing a mixture on its active size.** It computes like a small model and needs the memory of a large one.

## Run it yourself

The file is `transformers/code/mini_transformer.py`. It's a small decoder-only transformer in plain Python, with random weights and a counter for multiply-adds. The weights say nothing useful. Their job is to let every claim in this module be counted.

```python
def count_params(d, layers, vocab, max_len, d_ff=None, bias=True, layernorm=True, tied=True):
    d_ff = d_ff or 4 * d
    attn = 4 * d * d + (4 * d if bias else 0)           # query, key, value and output matrices
    mlp = 2 * d * d_ff + ((d_ff + d) if bias else 0)
    norms = 4 * d if layernorm else 0                    # two norms per block
    block = attn + mlp + norms
    emb = vocab * d + max_len * d
    return emb + layers * block + (2 * d if layernorm else 0) + (0 if tied else vocab * d)
```

`lesson1_shape.py` calls this for GPT-2 small and for the tiny model. For the tiny model it also counts the real weights and the real multiply-adds, and asserts that both match the formula. Run it with `python3 transformers/code/lesson1_shape.py` and every number in the worked example prints. Change `d_ff` or `tied` and watch the split move, which is a quick way to see what a gated feed-forward layer or an untied output matrix does to the count.

## What to do next

- [ ] Ask for the five numbers for every model you compare, not the headline size.
- [ ] Split the weights into embeddings, attention and feed-forward layers.
- [ ] Get total and active parameters for any mixture-of-experts model.
- [ ] Add the request memory to the weight memory before you size hardware.
- [ ] Compare cost per word or per task on your own text, not only cost per token.
- [ ] Write down the source of every parameter count you quote.

## Related lessons

- [Attention](./attention.md): the first of the two parts of a block.
- [What an LLM actually is](../llms/what-is-an-llm.md): the same machine, described for the product reader.
- [One token through a transformer](../explainers/one-token-through-a-transformer.md): a picture-led walk through one block.
- [Matrix multiplication: the workhorse](../tensors/matrix-multiplication.md): why the multiplies dominate.
- [Batching, memory and precision](../tensors/batching-memory-and-precision.md): turning parameters into bytes.
- [Choosing a model](../llms/choosing-a-model.md): reading a spec sheet in a buying decision.

## Sources

- Vaswani et al., *Attention Is All You Need*, NeurIPS 2017 ([arxiv.org/abs/1706.03762](https://arxiv.org/abs/1706.03762)), as of 2026-12-26: the transformer as a stack of attention and feed-forward layers; section 3.3, a feed-forward inner size of 2,048 for a model size of 512; section 3.4, one weight matrix shared between the embedding layers and the pre-softmax linear layer.
- Radford et al., *Language Models are Unsupervised Multitask Learners*, OpenAI, 2019 ([PDF](https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf)), as of 2026-12-26: section 2.3, a vocabulary of 50,257 and a context of 1,024 tokens; Table 2, the smallest model with 12 layers, a model size of 768 and 117M parameters.
- OpenAI, *gpt-2* source code, [`src/model.py`](https://raw.githubusercontent.com/openai/gpt-2/master/src/model.py), as of 2026-12-26: a learned position table `wpe` of shape `[n_ctx, n_embd]` added to the token table `wte`; every linear layer (`conv1d`) has a bias; each layer norm has a gain `g` and a bias `b`, with two per block (`ln_1`, `ln_2`) and one final (`ln_f`); the MLP width is `nx*4`, so 3,072 for a model size of 768, with a GELU between its two layers; the output logits multiply by `wte` itself, so the token table is shared with the output layer.
- Hugging Face, [*openai-community/gpt2*](https://huggingface.co/openai-community/gpt2) model card, as of 2026-12-26: "the smallest version of GPT-2, with 124M parameters", a vocabulary size of 50,257 and inputs of 1,024 tokens.
- Hugging Face Transformers documentation, [*GPT-2*](https://huggingface.co/docs/transformers/model_doc/gpt2), as of 2026-12-26: `GPT2LMHeadModel` has a language modeling head "with weights tied to the input embeddings".
- Kaplan et al., *Scaling Laws for Neural Language Models*, 2020 ([arxiv.org/abs/2001.08361](https://arxiv.org/abs/2001.08361)), as of 2026-12-26: section 2.1, equation 2.1, `N ≈ 12 n_layer d_model²` non-embedding parameters with `d_ff = 4 d_model`; equation 2.2, `C_forward ≈ 2N + 2 n_layer n_ctx d_model` add-multiply operations per token, the factor of two coming from the multiply-accumulate.
- DeepSeek-AI, *DeepSeek-V3 Technical Report*, submitted 27 December 2024 ([arxiv.org/abs/2412.19437](https://arxiv.org/abs/2412.19437)), as of 2026-12-26: 671B total parameters with 37B activated for each token.
- Qwen team, [*Qwen3-Next-80B-A3B-Instruct*](https://huggingface.co/Qwen/Qwen3-Next-80B-A3B-Instruct) model card, as of 2026-12-26: 80B parameters in total and 3B activated. The repository was created on 9 September 2025, per the Hugging Face [model API record](https://huggingface.co/api/models/Qwen/Qwen3-Next-80B-A3B-Instruct) (`createdAt`).
- The tiny model, every count and the active-share percentages are computed by `transformers/code/lesson1_shape.py`, which asserts each quoted value. The 6.74 and 5.93 billion sizes and the four-times cache gap come from the illustrative cards in `transformers/code/lesson6_variants.py`, and `lesson1_shape.py` asserts them too.
