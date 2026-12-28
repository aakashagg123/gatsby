# Batching, memory and precision

*Part of [Tensors for the product and technology leader](./README.md)*

*Last reviewed: 2026-12 · Volatility: medium*

<!-- voice: human -->

Say a team wants to fine-tune a model they already serve comfortably on one machine. Someone looks at the size of the weights file, sees that it fits with plenty of room, and books the same hardware for training. The first run stops with an out-of-memory error. Where did the memory go?

Training keeps far more on the chip than serving does. If you can name the parts and roughly size each one, you can catch this in a planning meeting instead of in a failed run.

## Four piles of numbers

```mermaid
flowchart TB
  P["PARAMETERS P"] --> W["WEIGHTS<br/>P × bytes"]
  P --> G["GRADIENTS<br/>P × bytes"]
  P --> O["OPTIMIZER STATE<br/>Adam: two more per parameter"]
  B["BATCH"] --> A["ACTIVATIONS<br/>grow with the batch"]
  W --> T["TRAINING MEMORY"]
  G --> T
  O --> T
  A --> T
```

- **Weights** are the model's parameters, one number each.
- **Gradients** say how to nudge each weight, so there is one per parameter. [Automatic differentiation](./automatic-differentiation.md) produces them.
- **Optimizer state** is what the update rule remembers between steps. Momentum keeps one extra number per parameter, and Adam, a common optimizer, keeps two.
- **Activations** are each layer's intermediate results, saved so the backward pass can use them. They grow with the batch size and the length of the input.

The first three grow with the size of the model, and the fourth grows with what you feed it. When memory runs out, you can shrink the batch, shrink the numbers or spread the piles over more devices, and each remedy touches different piles.

Serving needs the weights plus working memory for each request, including [the cache that grows with context](../content/01-inference-internals/kv-cache-management.md). It has no gradients and no optimizer state.

## Bytes per parameter

The authors of ZeRO, a method for spreading training memory across devices, give a clear accounting. In mixed-precision training with Adam, weights and gradients are held in 16-bit floating point (float16), at 2 bytes each. The optimizer state takes another 12 bytes per parameter: a 32-bit copy of the weights and Adam's two 32-bit numbers. The total is 16 bytes per parameter.

Their example is GPT-2 with 1.5 billion parameters, which needs at least 24 GB (gigabytes, here billions of bytes) for those three piles, about 22.4 GiB, against 3 GB for the float16 weights alone. Activations come on top. The same paper reports that training this model at a sequence length of 1K and a batch of 32 takes about 60 GB of activations, roughly 56 GiB.

So activations can be the biggest pile. **Activation checkpointing** trades compute for memory by recomputing some results during the backward pass. The ZeRO paper puts the cost at 33% recomputation and says it would bring that example down to about 8 GB, roughly 7.5 GiB.

## Smaller numbers, and what they give up

```text
format     bits   exponent   fraction   largest value    smallest step near 1.0
float32     32       8          23       about 3.4e38        about 1.2e-7
float16     16       5          10       65,504              about 9.8e-4
bfloat16    16       8           7       about 3.4e38        about 7.8e-3
```

The exponent bits set how large and how small a number can be, while the fraction bits set how finely you can tell two numbers apart. **float16** has a narrow range. **bfloat16** keeps float32's exponent size, so it has about the same range, and pays for it with coarser steps.

Coarse steps matter because a training update can be tiny next to the weight it changes. Add 0.0001 to 1.0 in either 16-bit format and you get 1.0 back. The Mixed Precision Training paper, by researchers at Baidu and NVIDIA, keeps a float32 **master copy** of the weights for this reason. It notes that not every network needs one, though a number do.

Narrow range matters because gradients can be very small. The same paper says any value smaller than 2⁻²⁴, about 6 × 10⁻⁸, becomes zero in float16. **Loss scaling** multiplies the loss by a constant before the backward pass, which lifts every gradient, and divides it out before the update.

Two sources suggest bfloat16 can skip that step. Google's account of its tensor processing units (TPUs) says bfloat16 comes close to being a drop-in replacement for float32, without the loss scaling that float16 typically needs. Kalamkar and colleagues, emulating bfloat16 across image, speech, language and recommendation models, matched their float32 results with no changes to hyper-parameters. Those are their workloads, so test yours.

## Worked example: will the fine-tune fit?

*This example is invented. The device, the models and the batch are made up, and `tensors/code/lesson4_memory.py` asserts every number.*

**A 1.5 billion parameter model.** We size the three fixed piles under four setups.

| Training setup | Bytes per parameter | Memory |
| --- | --- | --- |
| float32 + plain gradient descent | 8 | 11.2 GiB |
| float32 + momentum | 12 | 16.8 GiB |
| float32 + Adam | 16 | 22.4 GiB |
| mixed precision + Adam | 16 | 22.4 GiB |

The last two rows surprise people. By this count, mixed precision does not shrink the model's training state, because the float32 master copy takes back what the 16-bit copies saved. Its gains are faster arithmetic and smaller activations. Serving the same model in float16 takes about 2.8 GiB of weights.

**A 7 billion parameter model.** Serving needs about 13.0 GiB of float16 weights. Training with mixed precision and Adam needs 104.3 GiB before any activations, so it can't fit on one of our invented 80 GiB devices.

**The largest batch.** A 1 billion parameter model has 14.9 GiB of state, which leaves 65.1 GiB on the 80 GiB device. Our invented activation model has 32 layers, 2,048 tokens, width 4,096 and one float16 output saved per layer, which is 0.5 GiB per sample. The largest batch is 130. Halve the activations per sample and it rises to 260, while the state stays put. Real networks save more than one tensor per layer, so treat 130 as a ceiling.

**The formats.** The code rounds numbers into each format.

| Test | float16 | bfloat16 | float32 |
| --- | --- | --- | --- |
| Store 70,000 | infinity | 70,144 | 70,000 |
| Store 10⁻⁸ | 0 | about 1.0012 × 10⁻⁸ | about 10⁻⁸ |
| Add 0.0001 to 1.0, 10,000 times | 1.0 | 1.0 | 2.0002 |

The exact sum in the last row is 2.0, so float32 drifts a little while the 16-bit formats never move. Loss scaling rescues the second row: multiply 10⁻⁸ by 1,024, store it in float16, divide it back, and you get about 1.0012 × 10⁻⁸.

## What you trade

A bigger batch uses the hardware better and takes activation memory, so the batch you can afford is whatever the fixed piles leave behind. Checkpointing buys memory with compute time. Spreading the piles over more devices buys capacity with hardware cost and communication between devices.

A smaller format saves bytes and bandwidth and can change quality. Would you accept a format change that nobody had scored against your own evaluation set?

## Where it goes wrong

- **Sizing training from the weights file:** the weights are one pile of four.
- **A crash on the longest input:** activations grew with length and batch.
- **Infinity in float16:** a value far above 65,504 overflows.
- **A stalled weight:** small updates round away in a 16-bit copy, with no error raised.
- **A format chosen on speed alone:** quality gets checked late, or not at all.

## Run it yourself

The memory calculator in `tensors/code/lesson4_memory.py` is a table and one line.

```python
SCHEMES = {
    "fp32 + SGD":            {"weights": 4, "gradients": 4},
    "fp32 + SGD momentum":   {"weights": 4, "gradients": 4, "momentum": 4},
    "fp32 + Adam":           {"weights": 4, "gradients": 4, "adam_m": 4, "adam_v": 4},
    "mixed precision + Adam": {"weights fp16": 2, "gradients fp16": 2, "master weights fp32": 4, "adam_m": 4, "adam_v": 4},
}

def state_bytes(params, scheme):
    return params * sum(SCHEMES[scheme].values())
```

The same file rounds numbers with the standard library. bfloat16 is the top half of a float32, rounded.

```python
def round_bf16(x):
    bits = struct.unpack("<I", struct.pack("<f", x))[0]
    bits += 0x7FFF + ((bits >> 16) & 1)            # round to nearest, ties to even
    return struct.unpack("<f", struct.pack("<I", bits & 0xFFFF0000))[0]
```

## What to do next

- [ ] Ask for the memory budget as separate lines: weights, gradients, optimizer state, activations.
- [ ] Size training, fine-tuning and serving separately.
- [ ] Size activations for your largest batch and longest input.
- [ ] Ask which number format each pile uses, and whether a master copy and loss scaling are in place.
- [ ] Require a quality score on your own task before any format change ships.

## Related lessons

- [What a tensor is](./what-a-tensor-is.md): bytes from shape and dtype.
- [Matrix multiplication](./matrix-multiplication.md): what the batch buys in speed.
- [Automatic differentiation](./automatic-differentiation.md): where gradients and saved activations come from.
- [Quantization formats](../content/01-inference-internals/quantization-formats.md): number formats for a served model.
- [KV cache management](../content/01-inference-internals/kv-cache-management.md): the serving cache that grows with context.
- [Cost optimization](../cost-optimization/README.md): what memory and compute cost over a model's life.

## Sources

- Rajbhandari, Rasley, Ruwase and He, [*ZeRO: Memory Optimizations Toward Training Trillion Parameter Models*](https://arxiv.org/abs/1910.02054), arXiv version 3, 2020, as of 2026-12-26: section 3.1, 16 bytes per parameter for mixed-precision Adam and the 1.5 billion parameter example (24 GB, against 3 GB of float16 parameters); section 3.2, about 60 GB of activations at sequence length 1K and batch 32, and checkpointing to about 8 GB at 33% recomputation.
- Micikevicius et al., [*Mixed Precision Training*](https://arxiv.org/abs/1710.03740), International Conference on Learning Representations (ICLR) 2018, as of 2026-12-26: section 3.1, the float32 master copy, that not every network needs it, halved activation storage, and values smaller than 2⁻²⁴ becoming zero; section 3.2, loss scaling and 65,504 as the float16 maximum.
- Kalamkar et al., [*A Study of BFLOAT16 for Deep Learning Training*](https://arxiv.org/abs/1905.12322), 2019, as of 2026-12-26: abstract and introduction, emulated bfloat16 matching float32 results across the studied workloads with no hyper-parameter changes.
- Google Cloud, [BFloat16: The secret to high performance on Cloud TPUs](https://cloud.google.com/blog/products/ai-machine-learning/bfloat16-the-secret-to-high-performance-on-cloud-tpus), 2019, as of 2026-12-26: one sign, eight exponent and seven mantissa bits, the same dynamic range as FP32, and the comparison with FP16 loss scaling.
- Python documentation, [struct: interpret bytes as packed binary data](https://docs.python.org/3/library/struct.html), as of 2026-12-26: the note on IEEE 754 half precision, with a 5-bit exponent and 10 explicitly stored fraction bits.
- The 80 GiB device, the models, the activation shape and the computed values are invented and come from `tensors/code/lesson4_memory.py`. The GiB conversions of the paper's figures are our arithmetic.
