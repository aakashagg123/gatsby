# Matrix multiplication: the workhorse

*Part of [Tensors for the product and technology leader](./README.md)*

*Last reviewed: 2026-10 · Volatility: medium*

<!-- voice: human -->

Say your team serves a model one request at a time, because that was the simplest thing to build. The bill for the graphics processing unit (GPU) is high, yet the chip's monitoring suggests it spends much of its time waiting. To see why the order of work matters so much, it helps to look at the one operation that sits inside a neural network layer.

That operation is **matrix multiplication**. A layer takes a batch of inputs, multiplies it by a table of learned weights, adds a bias and applies a bend, a simple curve. [Lesson 6 of the machine learning module](../machine-learning/model-families.md) builds that layer one weighted sum at a time. Written for a whole batch, those sums become a single multiplication.

## A layer in one picture

```mermaid
flowchart LR
  X["INPUTS<br/>(batch, in)"] --> M["MULTIPLY<br/>by weights (in, out)"] --> A["ADD BIAS<br/>(out,) stretched<br/>over the batch"] --> F["BEND<br/>tanh, sigmoid, ..."] --> Y["OUTPUTS<br/>(batch, out)"]
```

The shape rule is short. An `(m, k)` table times a `(k, n)` table gives an `(m, n)` table, so the two inner sizes must match and then disappear. In a layer, `m` is the batch size, `k` is the number of inputs and `n` is the number of outputs. The bias is added by [broadcasting](./operations-and-broadcasting.md). Libraries may store the weights the other way round, and PyTorch's `Linear` layer keeps them as `(out, in)`.

## Counting the work

Each of the `m × n` outputs takes `k` multiplies and about as many adds. The standard count, which NVIDIA's performance guide uses, is `2 × m × n × k` floating-point operations, or **FLOPs**. Divide by the batch and you get about two FLOPs per weight for each input.

So the size of the weight tables drives the compute per input. Kaplan and colleagues estimate the forward pass of a transformer at roughly `2N` operations per token, plus a term that depends on the context length, where `N` counts the parameters outside the embedding tables. That is our two per weight again, at the scale of a language model.

## Why the same FLOPs can cost more time

A chip has to fetch numbers from memory before it can multiply them. **Arithmetic intensity** is the FLOPs you get for each byte moved. NVIDIA's guide compares it with a ratio for the hardware, compute speed over memory speed. An operation below the ratio is limited by memory, and one above it is limited by arithmetic.

Its example chip is the V100, with 16-bit inputs, 32-bit accumulation and data loaded from the GPU's memory, where the ratio is 138.9 FLOPs per byte. The guide adds that a matrix-vector product, where one of the outer sizes is 1, always has an intensity below 1 and so is always memory limited. It also calls the whole comparison a simplified rule of thumb, which ignores caches and other overheads.

A single request is that matrix-vector case. The chip reads every weight from memory, uses each one once, and throws it away. A batch reads the weights once and uses them for every input in it.

## Worked example: one input or a batch

*This example is invented. The layer is made up, the intensity is a model rather than a measurement, and `tensors/code/lesson3_matmul.py` asserts every number.*

Take one layer with 4,096 inputs and 4,096 outputs, stored in float16. Its weights take 32 MiB. We count the bytes of all three tables, inputs, weights and outputs, each moved once, as the guide does.

| Batch size | FLOPs per byte | Against the guide's V100 ratio of 138.9 |
| --- | --- | --- |
| 1 | 1.00 (just under) | memory limited |
| 8 | 7.97 | memory limited |
| 64 | 62.06 | memory limited |
| 512 | 409.60 | arithmetic limited |

The crossover for this layer is a batch of 150. A team that "added batching" with a batch of 8 has made real progress and is still far from using the arithmetic it pays for, at least by this rule of thumb. Serving 512 requests one at a time would also read the weights 512 times, 16 GiB in total against 32 MiB for one batched multiply, assuming nothing stays cached between requests.

Would your users wait long enough for 150 requests to arrive? That depends on your traffic and your latency budget, and this calculation can't answer it for you.

## The same network, two ways

The code also rewrites the tiny churn network from the machine learning module, with 2 inputs, 6 hidden units and 1 output, as two matrix multiplications. For 200 customers the first is `(200, 2)` times `(2, 6)` and the second is `(200, 6)` times `(6, 1)`. That comes to 4,800 plus 2,400, or 7,200 FLOPs for the multiplies, leaving out the bias and the bend. The outputs match the original loop to within rounding.

## What you trade

A bigger batch spreads each weight read over more work, but the first request in the batch waits for the others. [Batching at serving time](../content/01-inference-internals/batching-and-paged-attention.md) is how serving systems manage that tension. A bigger layer can learn more and costs more compute on every input. Smaller number formats move fewer bytes per operation, and [lesson 4](./batching-memory-and-precision.md) covers what they cost in accuracy.

A FLOP count also isn't a stopwatch. Two jobs with equal FLOPs can run at quite different speeds, so use the count to plan and a measurement on the real device to decide.

## Where it goes wrong

- **Inner sizes that don't match:** the error is loud, and a transposed weight table is a likely cause.
- **A square table turned on its side:** it multiplies either way, and the answer is wrong.
- **Parameters mistaken for compute:** a layer that reuses its weights, such as a convolution, does far more work than its parameter count suggests.
- **One request at a time:** by the arithmetic above, the chip waits on memory.
- **A speed test on a toy:** overheads can swamp the arithmetic on a tiny matrix.

## Run it yourself

The whole operation is a few loops, from `tensors/code/tensor.py` (shape checks omitted).

```python
out = [0.0] * (m * n)
for i in range(m):
    row = self.data[i * k: (i + 1) * k]
    for j in range(n):
        out[i * n + j] = sum(row[t] * other.data[t * n + j] for t in range(k))
```

And the intensity model, from `tensors/code/lesson3_matmul.py`.

```python
def intensity(m, k, n, dtype="float32"):
    """FLOPs per byte moved, if each matrix is read or written once. A model, not a measurement."""
    moved = DTYPE_BYTES[dtype] * (m * k + k * n + m * n)
    return matmul_flops(m, k, n) / moved
```

Run `python3 tensors/code/lesson3_matmul.py`. It also reproduces the guide's two large examples, at 124.1 and about 2,730 FLOPs per byte.

## What to do next

- [ ] Ask for the FLOPs per request next to the parameter count.
- [ ] Ask what batch size you serve at, and what delay it adds.
- [ ] Ask how the arithmetic intensity of your heaviest layers compares with your hardware's ratio.
- [ ] Check that shape tests use a non-square layer, so a transposed table fails.
- [ ] Get a timing on the real device before committing to a plan.

## Related lessons

- [What a tensor is](./what-a-tensor-is.md): shape and size.
- [Operations and broadcasting](./operations-and-broadcasting.md): the bias add inside a layer.
- [Batching, memory and precision](./batching-memory-and-precision.md): what a batch costs in memory.
- [Prefill vs. decode](../content/01-inference-internals/prefill-vs-decode.md): the two phases of serving a language model.
- [Batching and paged attention](../content/01-inference-internals/batching-and-paged-attention.md): batching requests while serving.
- [Model families](../machine-learning/model-families.md): the layer as a weighted sum plus a bend.

## Sources

- NVIDIA, [Matrix Multiplication Background User's Guide](https://docs.nvidia.com/deeplearning/performance/dl-performance-matrix-multiplication/index.html), as of 2026-12-26: section 2, "Math And Memory Bounds". The `2 × M × N × K` count, arithmetic intensity, the 138.9 FLOPs per byte ratio for a V100 with FP16 inputs and FP32 accumulation, the 8,192-size examples, matrix-vector products being memory limited, and the "simplified rule of thumb" caveat.
- Kaplan et al., [*Scaling Laws for Neural Language Models*](https://arxiv.org/abs/2001.08361), 2020, as of 2026-12-26: section 2.1, equation 2.2, forward cost of about `2N + 2 n_layer n_ctx d_model` per token, with `N` the non-embedding parameters.
- PyTorch 2.16 documentation, [Linear](https://docs.pytorch.org/docs/2.16/generated/torch.nn.Linear.html), as of 2026-12-26: "Variables", the weight has shape `(out_features, in_features)`.
- The layer, the churn network, the batch sizes and the computed values are invented and come from `tensors/code/lesson3_matmul.py`.
