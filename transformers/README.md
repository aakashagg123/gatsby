# Transformers for the product and technology leader

*Part of the [foundation modules](../tensors/README.md). It follows [machine learning](../machine-learning/README.md), [tensors](../tensors/README.md) and [convolutional networks](../cnns/README.md).*

A **transformer** is a stack of identical blocks, and each block does two things: attention lets each token read from the others, and a feed-forward layer then reworks each token on its own. GPT-2, from 2019, is built exactly this way, and the smallest GPT-2 has 12 identical blocks. DeepSeek-V3, from 2024, says its architecture is still within the transformer framework, with two changes to the parts: its attention is Multi-Head Latent Attention, and in all but its first three layers the feed-forward layer is replaced by a mixture of experts. Qwen3-Next's model card says it "replaces standard attention with the combination of Gated DeltaNet and Gated Attention", in a layout of three Gated DeltaNet layers to one Gated Attention layer, repeated 12 times. [Lesson 6](./variants-and-reading-a-model-card.md) covers these variants. Either way, the block in this module is the thing to understand first.

You don't need the mathematics to decide well about these models. You need to count. How many parameters does it have, and how many are active for each token? How much memory does one more request add, and what happens to cost when the input is ten times longer? Those questions come up in vendor reviews, capacity plans and pricing, and each one has an answer you can work out from a model's spec sheet. By the end of this module you should be able to turn that sheet into memory, compute and cost on one page.

Each lesson is written for the person who decides, and each has a short section for the engineer who builds. That section points to code that runs on the Python standard library alone, with no install, and ends in `assert` lines so the lesson's numbers are checked. The code builds one small transformer with random weights and a counter for multiply-adds. The weights say nothing useful; their job is to let every claim be counted. The matrix multiplication underneath is the one from [Tensors](../tensors/matrix-multiplication.md).

**What this module leaves out.** [LLMs](../llms/README.md) covers the models you call from a product: tokens, context, prompting and choosing, and [its attention section](../llms/what-is-an-llm.md#inside-the-model-attention) explains attention for the product reader. [Inference internals](../content/01-inference-internals/README.md) covers serving in engineering depth. This module sits between them and adds the counted, runnable version: parameters, multiply-adds, the cache and the model card.

## Where the depth lives

Each lesson summarizes an idea and points to the lesson that covers it in full.

| If you want the full depth on | Read |
| --- | --- |
| What an LLM is, and how to choose one | [What an LLM actually is](../llms/what-is-an-llm.md) and [Choosing a model](../llms/choosing-a-model.md) |
| Queries, keys and values, picture by picture | [One token through a transformer](../explainers/one-token-through-a-transformer.md) |
| The context window as a product limit | [The context window](../llms/the-context-window.md) |
| Serving: prefill, decode, batching and the cache | [Prefill vs. decode](../content/01-inference-internals/prefill-vs-decode.md) and [KV cache management](../content/01-inference-internals/kv-cache-management.md) |
| Smaller number formats for weights and cache | [Quantization formats](../content/01-inference-internals/quantization-formats.md) |
| Why the multiplies dominate | [Matrix multiplication: the workhorse](../tensors/matrix-multiplication.md) |
| The training loop and gradients | [Training: loss and gradient descent](../machine-learning/training-loss-and-gradient-descent.md) and [Automatic differentiation](../tensors/automatic-differentiation.md) |
| The same block applied to images | [CNNs vs. vision transformers](../cnns/cnns-vs-vision-transformers.md) |
| What a model costs over its life | [Cost optimization](../cost-optimization/README.md) |

## The knowledge graph

```mermaid
flowchart TB
  S["1 · The shape<br/>layers · width · parameters"] --> A["2 · Attention<br/>query · key · value"]
  A --> B["3 · The block<br/>heads · feed-forward · residuals"]
  B --> P["4 · Position and context<br/>order · the n² cost"]
  P --> G["5 · Generation<br/>prefill · decode · KV cache"]
  G --> V["6 · Variants and the model card<br/>grouped-query · experts · tiles"]
  V -. "spec sheet to cost" .-> S
```

Read it as a chain with one loop back. You start with the shape, five numbers on a spec sheet, and then the one step where tokens exchange information, which is attention. The block pairs attention with a feed-forward layer around a running notebook called the residual stream. Position adds word order, and it's also where you see attention's cost grow with the square of the input length. Generation writes one token at a time, and the cache of keys and values that keeps it affordable also decides how many requests fit on a machine. The variants change all of these costs, and reading a model card takes you from the spec sheet back to the shape you started with.

## The lessons

1. [The shape of a transformer](./the-shape-of-a-transformer.md): five numbers, where the parameters live, what a forward pass costs, and why total and active size differ.
2. [Attention](./attention.md): why the scores are scaled, what the mask protects, and a head you can build by hand and count.
3. [The block: heads, the feed-forward layer and the residual stream](./the-block.md): what one block does, where its weights sit, and what that means for compression.
4. [Position, and the cost of context](./position-and-the-cost-of-context.md): why order must be added, and when attention takes over the bill.
5. [Generating text and the KV cache](./generating-text-and-the-kv-cache.md): prefill, decode, and why memory per request limits serving.
6. [Variants, and reading a model card](./variants-and-reading-a-model-card.md): grouped-query attention, mixtures of experts and tiled kernels.

Then the [recap and real-world examples](./recap.md), with a self-test.

## Run the code

Every example is in `transformers/code/`. Run them all with one command.

```bash
python3 transformers/code/test_examples.py
```

The files run from `lesson1_shape.py` to `lesson6_variants.py`, built on `mini_transformer.py`. The files for lessons 1 to 3 assert every number their lessons quote. The others check the direction of each claim, such as the cache giving the same tokens as recomputing. Run a single file to see its numbers printed.

## Sources

- OpenAI, *gpt-2* source code, [`src/model.py`](https://raw.githubusercontent.com/openai/gpt-2/master/src/model.py), as of 2026-12-26: each block applies attention and then an MLP (feed-forward layer), each to a layer-normalized copy of its input, and adds the result back to the input; the `n_layer` hyperparameter sets the number of blocks. Radford et al., *Language Models are Unsupervised Multitask Learners*, OpenAI, 2019 ([PDF](https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf)), Table 2: the smallest model has 12 layers.
- DeepSeek-AI, *DeepSeek-V3 Technical Report*, submitted 27 December 2024 ([arxiv.org/abs/2412.19437](https://arxiv.org/abs/2412.19437)), as of 2026-12-26: section 2.1, "The basic architecture of DeepSeek-V3 is still within the Transformer … framework"; section 2.1.1, attention uses Multi-head Latent Attention (MLA); section 4.2, 61 transformer layers, with all feed-forward networks except those in the first three layers replaced by mixture-of-experts layers.
- Qwen team, [*Qwen3-Next-80B-A3B-Instruct*](https://huggingface.co/Qwen/Qwen3-Next-80B-A3B-Instruct) model card, as of 2026-12-26: "Hybrid Attention: Replaces standard attention with the combination of Gated DeltaNet and Gated Attention"; "Hybrid Layout: 12 \* (3 \* (Gated DeltaNet -> MoE) -> 1 \* (Gated Attention -> MoE))".
