# Variants, and reading a model card

*Part of [Transformers for the product and technology leader](./README.md)*

*Last reviewed: 2026-10 · Volatility: fast*

<!-- voice: human -->

You're comparing three open models for a feature you'll host yourself. One is described as "7B", one as "8x7B", and one as "80B-A3B". The names look like sizes, and they hide much of what decides your bill: how much memory the weights need, how much compute each token takes, and how much cache each request adds. This lesson teaches you to read the model card behind the name, so the comparison happens on those three numbers instead of on the headline.

The transformer of 2017 has a long line of descendants, and the changes that matter to a buyer fall into four groups. Some change **what the model reads**: encoder-only, decoder-only and encoder-decoder designs. Some change **how attention is stored**, shrinking the cache by sharing or compressing keys and values. Some change **how much of the model runs per token**, which is what a mixture of experts does. And some change **how attention is computed**, with tiled kernels, local windows and linear-time layers mixed in with full attention.

## Four dials on one card

```mermaid
flowchart TB
  M["Model card"] --> A["What it reads<br/>encoder · decoder · both"]
  M --> B["Cache per token<br/>kv heads · layers · d_head"]
  M --> C["Compute per token<br/>active parameters"]
  M --> D["Memory for weights<br/>total parameters"]
  B --> S["Serving cost"]
  C --> S
  D --> S
```

Think of the card as four dials that feed one bill. The first decides what the model is for. The other three set the cache, the compute and the weight memory, and each of the variants below turns one of them. The picture is tidy where reality isn't: a hybrid model turns two dials at once, and quality, which no dial shows, still has to be measured.

## Encoder, decoder or both

An **encoder-only** model reads all its tokens in both directions and produces a vector for each token or for the whole text. Bidirectional Encoder Representations from Transformers (BERT) is the classic example, and encoders suit classification, ranking and the embeddings behind [search and RAG](../rag-vector-databases/embeddings-and-semantic-search.md). A **decoder-only** model uses the causal mask and writes text one token at a time, and OpenAI's generative pre-trained transformer (GPT) model GPT-2 works this way. An **encoder-decoder** model reads an input with an encoder and writes an output with a decoder that attends to it. T5 (Text-to-Text Transfer Transformer) is one, and its authors used it for tasks such as summarization and question answering.

## Sharing or compressing keys and values

In standard multi-head attention, each head has its own query, key and value. Shazeer's **multi-query attention** shares one key and value head across all the query heads, which shrinks the tensors that decoding has to load. **Grouped-query attention**, from Ainslie and colleagues, sits in between: the query heads are split into groups and each group shares one key and value head. The cache shrinks by the ratio of query heads to key and value heads. The authors report that their uptrained grouped-query models reach quality close to full multi-head attention at a speed close to multi-query attention.

**Multi-head latent attention (MLA)** goes further. It stores a small compressed vector per token and rebuilds keys and values from it. DeepSeek-AI reports that DeepSeek-V2, from May 2024, cut its cache by 93.3% compared with their earlier DeepSeek 67B model. On a card that uses latent attention, the head count no longer gives you the cache size, so ask for the cache per token directly.

## Mixtures of experts

A mixture replaces one feed-forward layer with `E` of them, called experts, and a small router picks the top `k` experts for each token. The token passes through only those, so the model holds `E` times the feed-forward weights and does `k` times the work of one. Shazeer and colleagues proposed this sparse form in 2017. Mixtral 8x7B, from January 2024, has 8 experts per layer and uses 2 per token, and its authors report 47 billion parameters in total with 13 billion active.

So a mixture has two sizes. **Total parameters** set the memory to hold the model, and **active parameters** set the compute per token. Newer mixtures push the gap further. DeepSeek-V3 has 671 billion in total and 37 billion active. Qwen3-Next-80B-A3B has 512 experts, routes each token to 10 of them plus 1 shared expert, and uses 3 billion of its 80 billion parameters per token. That's a ratio above 26 to 1 (derived), so the "3B" in its name tells you the compute and nothing about the memory.

## Windows, linear layers and hybrids

**FlashAttention** computes exact attention in small tiles and never stores the full score matrix, so the answer is the same and the memory is smaller, as [lesson 4](./position-and-the-cost-of-context.md) shows. **Sliding-window** attention limits each token to its nearest neighbours, trading long-range reach for cost. Gemma 3, from March 2025, raises the ratio of local to global attention layers and keeps the local span short, which its authors say reduces the cache memory at long context, and it supports at least 128,000 tokens.

Other designs replace some attention layers with linear-time layers, such as state-space models or gated delta rules, which keep a fixed-size state instead of a cache that grows. Yang and colleagues note that linear transformers have been limited on retrieval and long-context tasks, and the hybrids below keep some attention layers alongside the linear ones. Jamba interleaves Transformer and Mamba layers. Qwen3-Next's card describes a layout of three Gated DeltaNet layers to one Gated Attention layer, so only a quarter of its layers carry a cache that grows with the input. The Kimi Linear authors, in October 2025, report up to 75% less cache and up to 6 times the decoding throughput at a 1-million-token context, compared with a full-attention baseline. Those are the authors' own results on their own models. For a card, count the layers that carry a cache, not all layers.

## Reasoning models make output length a cost driver

A reasoning model writes a long trace of working before its visible answer, which [What an LLM actually is](../llms/what-is-an-llm.md#reasoning-models-more-tokens-before-the-answer) describes. For serving, those tokens are ordinary output tokens. Each one adds an entry to the cache from [lesson 5](./generating-text-and-the-kv-cache.md), and each one takes a decode step, so a model that thinks for thousands of tokens holds a large cache for a long time even when the prompt is short. When you read a card for a reasoning model, size the cache for prompt plus maximum output, and treat the effort or thinking-budget setting as a capacity setting as well as a quality one. [Cost attribution](../content/04-evals-observability/cost-attribution.md) covers how those tokens show up on the bill.

## Reading a card

| Field | What you compute from it |
| --- | --- |
| Layers, hidden size, feed-forward size, vocabulary | Weights, in parameters and bytes |
| Heads, key and value heads, head size | Cache per token |
| Experts and experts per token | Total and active parameters |
| Context length, and maximum output | Cache per request, attention cost |
| Number format | Bytes per weight and per cache number |

## Worked example: three cards

*These three cards are illustrative configurations, not products. Every input is stated below, and every number comes from `transformers/code/lesson6_variants.py`, which asserts each one. Memory is in GiB, where 1 GiB is 2³⁰ bytes, and 1 MiB is 2²⁰ bytes.*

All three cards have 32 layers, a hidden size of 4,096, 32 query heads, a vocabulary of 32,000, a separate output matrix, a gated feed-forward layer with three matrices, and 16-bit weights. They differ in three inputs: the dense and grouped-query cards have a feed-forward size of 11,008, while the mixture has 8 experts of 14,336 each, with 2 used per token.

| Card | Key and value heads | Feed-forward size | Experts | Total parameters | Active parameters | Weights | Cache per token |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Dense | 32 | 11,008 | 1 | 6.74 billion | 6.61 billion | 12.6 GiB | 0.500 MiB |
| Grouped-query | 8 | 11,008 | 1 | 5.93 billion | 5.80 billion | 11.1 GiB | 0.125 MiB |
| Mixture | 8 | 14,336 | 8, top 2 | 46.70 billion | 12.75 billion | 87.0 GiB | 0.125 MiB |

**Grouped-query against dense.** Going from 32 key and value heads to 8 cuts the cache per token to a quarter and removes 0.8 billion weights, with everything else equal. The tiny model confirms the cache ratio: with 8 heads, 6 tokens fill 384 numbers in the cache, and with 2 key and value heads they fill 96. [Lesson 5](./generating-text-and-the-kv-cache.md) turns this into 16 against 68 long requests on one 80 GiB accelerator.

**Mixture against dense.** This comparison changes two things at once, so read it carefully. The mixture uses 2 experts per token, and each expert is 14,336 wide, about 1.30 times the dense card's 11,008. Together, those give 12.75 billion active parameters, 1.93 times the dense card's 6.61 billion. Meanwhile it holds 46.70 billion, 6.9 times the dense card and 3.66 times its own active size. At 16-bit its weights take 87.0 GiB, more than one 80 GiB accelerator holds, even though its compute per token is modest. The mixture card's shape matches the architecture table in the Mixtral paper, whose authors report about 47 billion total and 13 billion active parameters.

## The tradeoffs

**A mixture or a dense model.** A mixture buys more parameters for each unit of compute. You pay in memory for every expert, and in a router that has to spread tokens evenly.

**Fewer key and value heads or quality.** Fewer heads shrink the cache, and the grouped-query authors report quality close to full multi-head attention, at the cost of a check on your own task.

**A native window or an extended one.** A window extended after training, as in [lesson 4](./position-and-the-cost-of-context.md), may not match native quality across the whole range.

**A new architecture or tested tooling.** Serving software and kernels have to support a new design before you can run it well, so check your stack before you pick the model.

**A hybrid or full attention.** A hybrid cuts cache and long-context cost. A fixed-size state has to compress the past, so test exact recall of details far back in the input at your own length.

## Where it goes wrong

- **Judging by active parameters.** The mixture fits no machine you own.
- **Judging by total parameters.** A mixture that is cheap to run per token gets ranked as expensive.
- **Ignoring the cache.** Two models of similar size, one with four times the cache per token.
- **Counting every layer for the cache.** In a hybrid or local-global model, only some layers keep a full-length cache, so the plain formula overstates it.
- **Forgetting the output.** A reasoning model's long traces fill the cache that the capacity plan sized for prompts.
- **A spec sheet from a blog post.** The numbers don't match the released weights.
- **Router imbalance.** Requests pile onto a few experts, and latency spikes.

## Run it yourself

The file is `transformers/code/lesson6_variants.py`. A card is a dictionary of numbers, and one function turns it into the four quantities.

```python
def card(c, gated=True, bytes_per=2):
    d, dh = c["d"], c["d"] // c["heads"]
    attn = d * d * 2 + 2 * d * c["kv_heads"] * dh                      # query and output, then key and value
    mlp = (3 if gated else 2) * d * c["d_ff"]                           # a gated MLP has three matrices
    norms = (2 * c["layers"] + 1) * d
    emb = 2 * c["vocab"] * d                                            # input table and a separate output matrix
    total = emb + c["layers"] * (attn + c["experts"] * mlp) + norms
    active = emb // 2 + c["layers"] * (attn + c["top_k"] * mlp) + norms     # the input table is a lookup, not a multiply
    kv_per_token = 2 * c["layers"] * c["kv_heads"] * dh * bytes_per
    return dict(total=total, active=active, weight_bytes=total * bytes_per, kv_per_token=kv_per_token)
```

The file also runs the tiny model with 8 heads and then with 2 key and value heads, and counts the numbers in the cache. Put a real card's numbers into the dictionary and you have a first estimate of its memory, compute and cache before anyone downloads the weights.

## What to do next

- [ ] Get total and active parameters for every model you compare, not one size.
- [ ] Get the key and value head count, or the latent size for latent attention, and the cache per token.
- [ ] Find out which layers are full attention, windowed or linear.
- [ ] For a reasoning model, size the cache for prompt plus maximum output.
- [ ] Check the card against the released weights.
- [ ] Ask whether the context length is native or extended.
- [ ] Price serving as weights plus cache, at your concurrency.

## Related lessons

- [Generating text and the KV cache](./generating-text-and-the-kv-cache.md): why the cache sets concurrency.
- [The block](./the-block.md): the feed-forward layer a mixture multiplies.
- [Choosing a model](../llms/choosing-a-model.md): the buying decision.
- [GenAI and agent platforms](../system-design/genai-and-agent-platforms.md): serving these models as a system.
- [Convolutional networks vs. vision transformers](../cnns/cnns-vs-vision-transformers.md): the same block applied to image patches.
- [Cost optimization](../cost-optimization/README.md): turning a card into a serving bill.

## Sources

- Devlin et al., *BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding*, 2018 ([arxiv.org/abs/1810.04805](https://arxiv.org/abs/1810.04805)), as of 2026-12-26: Bidirectional Encoder Representations from Transformers, conditioning on both left and right context in all layers.
- Raffel et al., *Exploring the Limits of Transfer Learning with a Unified Text-to-Text Transformer*, 2019 ([arxiv.org/abs/1910.10683](https://arxiv.org/abs/1910.10683)), as of 2026-12-26: a text-to-text framework with results on summarization, question answering and text classification.
- OpenAI, *gpt-2* source code, [`src/model.py`](https://raw.githubusercontent.com/openai/gpt-2/master/src/model.py), as of 2026-12-26: a stack of masked self-attention blocks with no encoder.
- Shazeer, *Fast Transformer Decoding: One Write-Head is All You Need*, 2019 ([arxiv.org/abs/1911.02150](https://arxiv.org/abs/1911.02150)), as of 2026-12-26: multi-query attention shares keys and values across all heads, reducing the memory bandwidth needed for incremental decoding.
- Ainslie et al., *GQA: Training Generalized Multi-Query Transformer Models from Multi-Head Checkpoints*, Conference on Empirical Methods in Natural Language Processing 2023 ([arxiv.org/abs/2305.13245](https://arxiv.org/abs/2305.13245)), as of 2026-12-26: grouped-query attention with an intermediate number of key-value heads; uptrained GQA achieves quality close to multi-head attention with speed comparable to multi-query attention.
- DeepSeek-AI, *DeepSeek-V2: A Strong, Economical, and Efficient Mixture-of-Experts Language Model*, submitted 7 May 2024 ([arxiv.org/abs/2405.04434](https://arxiv.org/abs/2405.04434)), as of 2026-12-26: Multi-head Latent Attention compresses the key-value cache into a latent vector; compared with DeepSeek 67B, it reduces the KV cache by 93.3%.
- Shazeer et al., *Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer*, 2017 ([arxiv.org/abs/1701.06538](https://arxiv.org/abs/1701.06538)), as of 2026-12-26: a trainable gating network picks a sparse combination of feed-forward experts for each example.
- Jiang et al., *Mixtral of Experts*, submitted 8 January 2024 ([arxiv.org/abs/2401.04088](https://arxiv.org/abs/2401.04088)), as of 2026-12-26: 8 feed-forward experts per layer, 2 selected per token, 47B parameters with 13B active; Table 1, dim 4,096, 32 layers, 32 heads, 8 key-value heads, hidden size 14,336, vocabulary 32,000, context 32,768.
- DeepSeek-AI, *DeepSeek-V3 Technical Report*, submitted 27 December 2024 ([arxiv.org/abs/2412.19437](https://arxiv.org/abs/2412.19437)), as of 2026-12-26: 671B total parameters with 37B activated for each token.
- Qwen team, [*Qwen3-Next-80B-A3B-Instruct*](https://huggingface.co/Qwen/Qwen3-Next-80B-A3B-Instruct) model card, as of 2026-12-26: 80B in total and 3B activated; 512 experts, 10 activated and 1 shared; 48 layers in the layout 12 × (3 × (Gated DeltaNet → MoE) → 1 × (Gated Attention → MoE)).
- Gemma Team, *Gemma 3 Technical Report*, submitted 25 March 2025 ([arxiv.org/abs/2503.19786](https://arxiv.org/abs/2503.19786)), as of 2026-12-26: context of at least 128K tokens; KV-cache memory reduced by increasing the ratio of local to global attention layers and keeping the local span short.
- Yang et al., *Gated Delta Networks: Improving Mamba2 with Delta Rule*, International Conference on Learning Representations 2025 ([arxiv.org/abs/2412.06464](https://arxiv.org/abs/2412.06464)), as of 2026-12-26: linear transformers' performance in retrieval and long-context tasks has been limited.
- Lieber et al., *Jamba: A Hybrid Transformer-Mamba Language Model*, 2024 ([arxiv.org/abs/2403.19887](https://arxiv.org/abs/2403.19887)), as of 2026-12-26: interleaved blocks of Transformer and Mamba layers.
- Kimi Team, *Kimi Linear: An Expressive, Efficient Attention Architecture*, submitted 30 October 2025 ([arxiv.org/abs/2510.26692](https://arxiv.org/abs/2510.26692)), as of 2026-12-26: a hybrid of linear attention and Multi-Head Latent Attention, reducing KV cache usage by up to 75% and achieving up to 6 times decoding throughput for a 1M context.
- Dao et al., *FlashAttention*, NeurIPS 2022 ([arxiv.org/abs/2205.14135](https://arxiv.org/abs/2205.14135)), as of 2026-12-26: exact attention in tiles.
- Gu and Dao, *Mamba: Linear-Time Sequence Modeling with Selective State Spaces*, 2023 ([arxiv.org/abs/2312.00752](https://arxiv.org/abs/2312.00752)), as of 2026-12-26: a selective state-space model with linear scaling in sequence length.
- The three cards and every number in the worked example are illustrative, and come from `transformers/code/lesson6_variants.py`, which asserts each quoted value.
