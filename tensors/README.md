# Tensors for the product and technology leader

*Part of [ML foundations](../MACHINE_LEARNING_ROADMAP.md), with [machine learning](../machine-learning/README.md), [convolutional networks](../cnns/README.md) and [transformers](../transformers/README.md). This is the second of the four.*

A model is, to a large extent, arithmetic on grids of numbers. The grid is called a **tensor**, and a table of customers, a batch of images and the weights of a language model are all held as tensors. Once you can read a tensor's shape and number format, you can estimate what a model needs in memory and compute before anyone buys hardware.

The questions behind that show up in ordinary planning. Will it fit on one device? Why does a longer input cost more, and what does a smaller number format put at risk? How can a model train without a single error and still be wrong? None of them needs much mathematics, only a clear picture of shapes, of matrix multiplication and of how a library gets its gradients.

Each lesson is written for the person who decides, and ends its teaching with real code for the person who builds. The code runs on the Python standard library alone and ends in `assert` lines, so the numbers it produces are checked. The examples reuse the churn data and tiny network from the machine learning module. All of it is invented and generated with a fixed seed.

**What this module leaves out.** It doesn't teach how a transformer works, how to serve a model at scale or how to write PyTorch. [LLMs](../llms/README.md) covers large language models, and [its attention section](../llms/what-is-an-llm.md#inside-the-model-attention) explains the core of a transformer. [Inference internals](../content/01-inference-internals/README.md) covers serving. [Convolutional networks](../cnns/README.md) come next.

## Where the depth lives

Each lesson summarizes some ideas that another lesson covers in full.

| If you want the full depth on | Read |
| --- | --- |
| Number formats for a served model | [Quantization formats](../content/01-inference-internals/quantization-formats.md) |
| Why serving splits into two phases | [Prefill vs. decode](../content/01-inference-internals/prefill-vs-decode.md) |
| The cache that grows with context | [KV cache management](../content/01-inference-internals/kv-cache-management.md) |
| Batching requests while serving | [Batching and paged attention](../content/01-inference-internals/batching-and-paged-attention.md) |
| Training and inference for a language model | [What an LLM actually is](../llms/what-is-an-llm.md) |
| The training loop and a hand-written backward pass | [Training: loss and gradient descent](../machine-learning/training-loss-and-gradient-descent.md) |
| What a model costs over its life | [Cost optimization](../cost-optimization/README.md) |

## The knowledge graph

```mermaid
flowchart TB
  subgraph LOOK["READ IT: lesson 1"]
    W["What a tensor is<br/>shape · rank · dtype"]
  end
  subgraph COMBINE["COMBINE IT: lesson 2"]
    O["Operations<br/>broadcasting · reductions"]
  end
  subgraph MULTIPLY["MULTIPLY IT: lesson 3"]
    M["Matrix multiplication<br/>FLOPs · intensity"]
  end
  subgraph FIT["FIT IT: lesson 4"]
    F["Memory and precision<br/>weights · gradients · activations"]
  end
  subgraph DIFF["DIFFERENTIATE IT: lesson 5"]
    A["Automatic differentiation<br/>the graph · the backward pass"]
  end
  W --> O --> M --> F
  M --> A
  A -. "saved activations cost memory" .-> F
```

Read it as a chain with one loop. You read a tensor by its shape and dtype, combine tensors under the broadcasting rule, and multiply them, which is where a layer spends its arithmetic. Then you count the bytes to see whether the pieces fit. The library differentiates the whole thing automatically, and what it saves along the way feeds back into the memory count.

## The lessons

1. [What a tensor is: shape, rank and dtype](./what-a-tensor-is.md): the object a model works on, and how many bytes it takes.
2. [Operations and broadcasting](./operations-and-broadcasting.md): the shape rule, and how a legal shape can give a wrong answer.
3. [Matrix multiplication: the workhorse](./matrix-multiplication.md): what a layer costs, and why batching changes the price.
4. [Batching, memory and precision](./batching-memory-and-precision.md): the four piles of training memory, and what 16-bit formats trade.
5. [Automatic differentiation](./automatic-differentiation.md): how a library gets gradients, and how part of a model can silently stop learning.

Then the [recap and real-world examples](./recap.md), which ends with a self-test.

## Run the code

Every example is in `tensors/code/`, and one command runs them all.

```bash
python3 tensors/code/test_examples.py
```

The files run from `lesson1_shapes.py` to `lesson5_autograd.py`, with the shared `tensor.py` and an optional `numpy_check.py`. A passing run means the computed values the lessons quote still come out the same. The NumPy check prints a skip message if NumPy isn't installed.
