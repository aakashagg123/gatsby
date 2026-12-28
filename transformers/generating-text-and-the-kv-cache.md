# Generating text and the KV cache

*Part of [Transformers for the product and technology leader](./README.md)*

*Last reviewed: 2026-12 · Volatility: medium*

<!-- voice: human -->

The capacity plan for a new assistant says one accelerator can serve dozens of users at once, because the model's weights fill only a small part of its memory. Then real users paste long documents into their chats, and the service starts refusing requests at a fraction of the planned number. Nobody got the weights wrong. The plan left out the memory each conversation needs while it's running, and this lesson is about that memory.

A transformer writes one token at a time. It reads the whole text so far, picks the next token, adds it, and reads again. Done naively, each step repeats almost all of the last step's work. The fix is the **KV cache** (key-value cache). When a token passes through a layer, the model computes its key and value vectors, and those never change for that token, so the model stores them. For each new token it computes one query, one key and one value, and reads the stored keys and values of every earlier token.

## Notes you keep instead of rewriting

```mermaid
flowchart LR
  P["Prompt<br/>(prefill)"] --> C1["compute keys and values<br/>for every prompt token<br/>store them"]
  C1 --> D1["first new token"]
  D1 --> C2["compute key and value<br/>for the new token only<br/>read the stored ones"]
  C2 --> D2["next token"]
  D2 --> C2
```

Picture writing a report one sentence at a time. After each sentence you could reread the whole page and redo your notes on every earlier sentence, or you could keep the notes and add one line. The cache is the notebook. The analogy breaks on cost: a paper notebook is cheap to keep, and this one lives in the accelerator's scarcest memory, one notebook per request.

The work happens in two phases. **Prefill** reads the whole prompt in one pass and builds the cache for every prompt token. **Decode** then makes one token per pass, adding one entry to the cache each time. The two phases have different bottlenecks, which [Prefill vs. decode](../content/01-inference-internals/prefill-vs-decode.md) explains, and that's why the first token of an answer arrives at a different pace from the rest.

## How big the cache is

For each layer and each token, the cache holds one key vector and one value vector. In bytes, that's

`2 × layers × kv_heads × d_head × tokens × bytes per number`

The `2` is for keys and values. In a standard model, `kv_heads × d_head` equals `d_model`. In a hybrid or local-global model, from [lesson 6](./variants-and-reading-a-model-card.md), count only the layers that keep a full-length cache.

What it saves is easy to state. Without the cache, each step recomputes keys and values for every token so far, so over a whole generation of `n` tokens the work grows with `n²`. With the cache it grows with `n`.

## Why it limits serving

The accelerator holds the weights once, and each active request needs its own cache. So the memory left after the weights, divided by the cache per request, gives the number of requests that fit at once. That division is the whole capacity question, and the worked example below runs it.

Output length matters as much as prompt length, because the cache grows with every generated token too. A model that writes a long reasoning trace before it answers holds a larger cache for longer, so plan memory for the prompt plus the longest output you allow. [Lesson 6](./variants-and-reading-a-model-card.md) comes back to this for reasoning models.

Serving engineers have several levers here. Kwon and colleagues found that cache memory, managed naively, "can be significantly wasted by fragmentation and redundant duplication", and their PagedAttention design manages it in pages, the way an operating system manages memory. Sharing key and value heads, from Shazeer's multi-query attention to the grouped-query attention in lesson 6, shrinks the cache per token. [GenAI and agent platforms](../system-design/genai-and-agent-platforms.md#why-memory-is-the-limit) is the serving home for these choices, and it uses the same numbers as the example below.

## Worked example: the same text, seven times less key and value work

*This example is invented. The model shapes are illustrative, every input is stated below, and every number comes from `transformers/code/lesson5_kv_cache.py`, which asserts each one. Memory is in binary units: 1 MiB is 2²⁰ bytes and 1 GiB is 2³⁰ bytes.*

**Same output:** a 2-layer tiny model with `d_model = 16` (seed 7) reads the 6-token prompt `3, 7, 1, 9, 4, 2` and generates 10 more tokens, so 16 in all. With the cache and without it, the 16 tokens are identical.

**Less work:** here are the multiply-adds spent on keys and values.

| Method | Key and value multiply-adds |
| --- | --- |
| Recompute everything at each step | 107,520 |
| Keep a cache | 15,360 |

That's 7.0 times fewer, and the gap widens as the generation gets longer.

**The cache size matches the formula:** the cache holds 960 numbers for 15 tokens, because the last generated token never needs a step of its own. The formula gives `2 × 2 layers × 16 × 15 = 960`.

**Real sizes, at 16-bit.**

| Model shape | Tokens | Cache per sequence |
| --- | --- | --- |
| GPT-2 small (12 layers, 12 heads of 64) | 1,024 | 36 MiB |
| 7B-class, 32 layers, 32 heads of 128 | 8,192 | 4.0 GiB |
| Same, with 8 key and value heads | 8,192 | 1.0 GiB |

**Concurrency on an 80 GiB accelerator:** here we use the dense and grouped-query cards from lesson 6, which have 32 layers and a hidden size of 4,096. This ignores activations and runtime overhead, so real numbers are lower. The dense card has 12.6 GiB of weights and needs 4.0 GiB of cache per 8,192-token request. That leaves 67.4 GiB, room for 16 requests. The grouped-query card has 11.1 GiB of weights and needs 1.0 GiB per request, which leaves 68.9 GiB, room for 68. The same hardware serves more than four times as many long requests, and nothing about the model's size on a slide would tell you so.

## The tradeoffs

**Memory or recompute:** keeping the cache costs memory, and dropping it costs compute that grows with the square of the length. For long generations the cache wins, so the real decision is how much memory to give it.

**Precision:** storing the cache in fewer bits saves memory and can cost quality, so measure it on your task. See [quantization formats](../content/01-inference-internals/quantization-formats.md).

**Shared prefixes:** when many requests start with the same prompt prefix, the cache for that prefix can be reused instead of rebuilt. [Prompt caching vs. semantic caching](../content/01-inference-internals/prompt-vs-semantic-caching.md) covers how vendors and engines do it.

**Batch size or latency:** more requests per pass use the weights better, and each one needs cache memory, so concurrency trades against how long each user waits.

## Where it goes wrong

- **A weights-only capacity plan:** the weights fit, and the cache for real traffic doesn't.
- **Long prompts at high concurrency:** cache memory per request multiplies by the number of requests.
- **Reserved space:** memory is reserved for each request's maximum length and never used.
- **Mixed-up latency:** a slow first token, from prefill, is blamed on decode, or the reverse.
- **A stale prefix:** a cached prefix is reused after the prompt template changed.

## Run it yourself

The file is `transformers/code/lesson5_kv_cache.py`. The model has a `step` method that handles one token and a cache of keys and values.

```python
def generate_with_cache(model, prompt, steps):
    cache, tokens = model.new_cache(), list(prompt)
    for pos, t in enumerate(prompt):                      # prefill
        logits = model.step(t, pos, cache)
    for i in range(steps):                                # decode
        tokens.append(argmax(logits))
        if i < steps - 1:
            logits = model.step(tokens[-1], len(tokens) - 1, cache)
    return tokens, cache
```

The version without a cache calls `model.forward` on the whole list at every step. The file runs both, compares the tokens, counts the key and value work, and then runs the concurrency division for the two cards.

## What to do next

- [ ] Compute cache memory per request at your target context length, prompt plus maximum output.
- [ ] Ask for the capacity plan as weights plus cache, with a margin for overhead.
- [ ] Measure time to first token and time per token separately.
- [ ] Check that shared prompt prefixes are cached and reused.
- [ ] Ask whether the serving stack allocates cache memory as needed, not as fixed reservations.
- [ ] Get the key and value head count of each model you compare.

## Related lessons

- [GenAI and agent platforms](../system-design/genai-and-agent-platforms.md): the serving system around the cache, with the same concurrency example.
- [Position and the cost of context](./position-and-the-cost-of-context.md): the cost of attention over a long cache.
- [Variants and reading a model card](./variants-and-reading-a-model-card.md): shrinking the cache with grouped-query attention.
- [KV cache management](../content/01-inference-internals/kv-cache-management.md): the engineering view.
- [Prefill vs. decode](../content/01-inference-internals/prefill-vs-decode.md): two phases, two bottlenecks.

## Sources

- Vaswani et al., *Attention Is All You Need*, NeurIPS 2017 ([arxiv.org/abs/1706.03762](https://arxiv.org/abs/1706.03762)), as of 2026-12-26: section 3, the decoder generates its output one element at a time, auto-regressively; section 3.2.3, masked self-attention in the decoder.
- Shazeer, *Fast Transformer Decoding: One Write-Head is All You Need*, 2019 ([arxiv.org/abs/1911.02150](https://arxiv.org/abs/1911.02150)), as of 2026-12-26: incremental decoding is slowed by the memory-bandwidth cost of loading keys and values; multi-query attention shares them across heads.
- Pope et al., *Efficiently Scaling Transformer Inference*, 2022 ([arxiv.org/abs/2211.05102](https://arxiv.org/abs/2211.05102)), as of 2026-12-26: the lower memory requirements of multi-query attention enable up to 32 times longer context lengths.
- Kwon et al., *Efficient Memory Management for Large Language Model Serving with PagedAttention*, Symposium on Operating Systems Principles (SOSP) 2023 ([arxiv.org/abs/2309.06180](https://arxiv.org/abs/2309.06180)), as of 2026-12-26: key-value cache memory for each request is large and grows and shrinks dynamically, and "can be significantly wasted by fragmentation and redundant duplication"; paging techniques from operating systems.
- The tiny model, the model shapes and every number in the worked example are invented or illustrative, and come from `transformers/code/lesson5_kv_cache.py`, which asserts each quoted value.
