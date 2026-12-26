# The block: heads, the feed-forward layer and the residual stream

*Part of [Transformers for the product and technology leader](./README.md)*

*Last reviewed: 2026-12 · Volatility: medium*

<!-- voice: human -->

Say your team proposes a smaller version of the model behind a feature, and it passes the usual eval. Before you sign off, you want to know where the savings came from, because a transformer's weights aren't spread evenly and the parts do different jobs. Cutting the wrong part can keep the average score and quietly lose something your product depends on. This lesson opens one block so you can ask that question well.

A transformer block has two parts. **Multi-head attention** lets tokens read from each other, and a **feed-forward layer**, also called the MLP (multilayer perceptron), then reworks each token's vector alone. Around both sit two helpers. A **residual connection** adds each part's output to its input instead of replacing it, and **layer normalization** rescales each vector so the numbers stay in a steady range. Stack a dozen or more of these, 12 in the small version of OpenAI's generative pre-trained transformer (GPT) model GPT-2, and you have the model.

## A shared notebook

```mermaid
flowchart TB
  X0["page for one token<br/>(the residual stream)"] --> N1["normalize"]
  N1 --> A["multi-head attention<br/>reads other pages"]
  A --> P1["add a note"]
  X0 --> P1
  P1 --> N2["normalize"]
  N2 --> F["feed-forward layer<br/>reworks this page alone"]
  F --> P2["add a note"]
  P1 --> P2
  P2 --> X1["page after the block"]
```

A good picture here is a shared notebook, which researchers call the **residual stream**. Each token has a page. Every attention head and every feed-forward layer reads the page, writes a small note and adds it on. The last page, after all the blocks, is what the model uses to predict the next token. Elhage and colleagues at Anthropic built their study of trained models on this view, treating the stream as a channel the parts use to talk to each other.

The analogy breaks in one place. "Nothing is erased" is true of the arithmetic, since each part adds to the page, but a later note can cancel an earlier one, so the page isn't a clean history of who wrote what.

## Multi-head attention

One attention step has one set of weights, so it can only look for one kind of match at a time. Multi-head attention splits each vector into `h` slices of size `d_k = d_model / h`, and each head runs its own attention on its slice. The heads' outputs are joined back together and multiplied by one output matrix.

That last step has a property worth knowing. Joining the heads and then applying the output matrix gives the same answer as applying a slice of that matrix to each head and adding the results. Elhage and colleagues describe heads this way, as independent operations that each add a result into the residual stream. They point out that the familiar "concatenate and multiply" form is mathematically the same thing. It means each head's contribution can be studied on its own, and removed on its own. Michel and colleagues did exactly that in 2019. They found that a large percentage of heads could be removed at test time without significantly hurting performance, which is a warning against reading a head count as a measure of capacity.

## The feed-forward layer

The feed-forward layer takes one token's vector, widens it to `4 × d_model`, applies a nonlinear function and narrows it back. The original paper used the rectified linear unit (ReLU) as that function, and this module's code uses the Gaussian error linear unit (GELU). No information crosses between tokens here.

With a width of `4 × d_model`, it holds two thirds of a block's parameters, as [lesson 1](./the-shape-of-a-transformer.md) counted. What it does with them is less settled. Geva and colleagues argue that these layers work as key-value memories: each key responds to patterns in the text, and each value pushes the prediction toward words likely to come next. They found the patterns readable by people, with shallow patterns in the lower layers and more semantic ones higher up. That's a finding about how the layers behave, not a map of where any given fact lives. Read it as a reason for caution when you cut them, not as a guarantee of what you'd lose.

Some designs use a *gated* feed-forward layer, from a family Shazeer called gated linear unit (GLU) variants. It has three matrices instead of two. In his 2020 tests on Text-to-Text Transfer Transformer (T5) models, some variants improved quality over the plain ReLU or GELU layer. To keep the parameter and compute counts the same, he cut the hidden width by a factor of 2/3, from 3,072 to 2,048. So a gated model's `d_ff` on a model card won't be `4 × d_model`, and that's expected.

## Residuals and normalization

A residual connection computes `x + f(x)`. If `f` outputs nothing, the block returns `x` unchanged. The design helps training in two ways. First, gradients can flow straight down the stack, which helps deep models train. Second, each part only has to learn a small change to the page, not a whole new page.

Layer normalization rescales each vector to mean 0 and spread 1. A full layer norm also multiplies by a learned scale and adds a learned shift, which this module's code leaves out as a simplification. Where the norm sits has changed over time. The original transformer applied it after each part, as `LayerNorm(x + Sublayer(x))`. GPT-2 moved it to the input of each part and added one more after the final block. Xiong and colleagues later showed why that matters. With the norm after each part, the gradients near the output are large at the start of training, so training needs a careful warm-up of the learning rate. With the norm first, the gradients are well behaved and the warm-up can be dropped.

## Worked example: four facts about a block

*This example is invented. Every input is stated below, and every number comes from `transformers/code/lesson3_block.py`, which asserts each one.*

**Heads add.** We build a model with `d_model = 12` and 3 heads, from random weights (seed 3), and feed it four tokens with ids 1, 5, 2 and 9. We run all three heads, join them and apply the output matrix. Then we keep one head's slice at a time, apply the output matrix to that alone, and sum the three results. The largest difference between the two answers is 4.4 × 10⁻¹⁶, which is floating-point rounding. They're the same.

**A block can do nothing.** We take a block with `d_model = 8` and 2 heads (seed 4) and feed it three tokens with ids 1, 2 and 3. Then we set its two output matrices, attention's and the feed-forward layer's, to zero. The block returns its input exactly: the largest change is 0.0. That's why a block added to a model with zeroed output matrices starts as a no-op.

**Normalization sets the scale.** We normalize two rows: `[3, -1, 7, 2, 0.5, 9]` and `[100, 120, 90, 80, 110, 130]`. After layer normalization both rows have mean 0 and mean square 1.0, to four decimals, even though one started around 3 and the other around 105.

**The weight split.** In GPT-2 small, attention has 33.3% of the block parameters and the feed-forward layer 66.7%, as lesson 1 counted.

Put those together and you have the compression question from the opening. The feed-forward layers are the biggest target, so quantizing them saves the most memory. Removing heads saves less, since attention is a third of a block, and some heads can go with little loss. Neither tells you what a cut does on the inputs your product depends on. Only a test on those inputs does.

## The tradeoffs

**More heads or wider heads.** At the same total width, more heads can look for more kinds of match, and each head has less room to do it.

**Dense or gated feed-forward.** A gated layer costs a third matrix, paid for with a narrower hidden width. Shazeer's results favour some gated variants on quality, at the price of a slightly more complex layer.

**Where to compress.** The feed-forward layers are the largest target, and Geva's findings tie them to how patterns in the text shape the next-word prediction. Attention is smaller and is the only route between tokens, so cuts there are worth testing on long inputs.

## Where it goes wrong

- **Unstable training.** With the norm after each part, a large learning rate early in training makes the run unstable, which is the problem Xiong and colleagues analysed and the reason post-norm models need a warm-up.
- **Heads counted as capacity.** Michel and colleagues removed a large share of heads with little loss, so a head count can overstate what the model uses.
- **Compression that hurts the wrong thing.** A cut keeps the average score and loses accuracy on a slice the eval barely covers.
- **Layers read as steps of thought.** A block is a layer of computation, not one step of reasoning.

## Run it yourself

The file is `transformers/code/lesson3_block.py`. Here's the check that a zeroed block changes nothing.

```python
def zero_block_is_identity(seed=4):
    model = Transformer(Config(d_model=8, n_heads=2, n_layers=1, vocab=10, max_len=8), seed)
    L = copy.deepcopy(model.layers[0])
    L["wo"] = [[0.0] * 8 for _ in range(8)]           # attention writes nothing
    L["w2"] = [[0.0] * 8 for _ in range(model.cfg.d_ff)]   # feed-forward writes nothing
    x = add([model.tok[t] for t in (1, 2, 3)], model.position_rows(0, 3))
    return max(abs(a - b) for r, s in zip(x, model.block(x, L)) for a, b in zip(r, s))
```

The other functions in the file check that the heads' notes add up and that layer normalization gives mean 0 and mean square 1. The block in `mini_transformer.py` normalizes before each part, the GPT-2 way, so you can read the order of operations straight from the code.

## What to do next

- [ ] Get the split of weights between attention and feed-forward layers for each model you compare.
- [ ] When a model is compressed, ask which layers were cut and by how much.
- [ ] Test compressed models on your longest and most multi-step inputs, not only the short eval.
- [ ] Treat the head count on a card as a design number, not a measure of capability.
- [ ] Don't describe layers as steps of reasoning in a product document.

## Related lessons

- [Attention](./attention.md): the first part of a block.
- [The shape of a transformer](./the-shape-of-a-transformer.md): the parameter counts.
- [One token through a transformer](../explainers/one-token-through-a-transformer.md): heads, the feed-forward layer and the residual stream in pictures.
- [Quantization formats](../content/01-inference-internals/quantization-formats.md): compressing the weights.
- [Automatic differentiation](../tensors/automatic-differentiation.md): why residual paths help gradients.
- [Model families](../machine-learning/model-families.md): where a transformer sits among the model kinds.

## Sources

- Vaswani et al., *Attention Is All You Need*, NeurIPS 2017 ([arxiv.org/abs/1706.03762](https://arxiv.org/abs/1706.03762)), as of 2026-12-26: section 3.1, residual connections and the output `LayerNorm(x + Sublayer(x))`; section 3.2.2, multi-head attention with heads concatenated and projected; section 3.3, a feed-forward network with a ReLU between two linear layers, inner size 2,048 for a model size of 512.
- Radford et al., *Language Models are Unsupervised Multitask Learners*, OpenAI, 2019 ([PDF](https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf)), as of 2026-12-26: section 2.3, layer normalization "was moved to the input of each sub-block" and an additional layer normalization was added after the final self-attention block.
- Xiong et al., *On Layer Normalization in the Transformer Architecture*, 2020 ([arxiv.org/abs/2002.04745](https://arxiv.org/abs/2002.04745)), as of 2026-12-26: in the post-norm transformer, the expected gradients near the output layer are large at initialization, so training needs a learning-rate warm-up; with pre-norm the gradients are well behaved and the warm-up can be removed.
- Elhage et al., *A Mathematical Framework for Transformer Circuits*, Anthropic, 2021 ([transformer-circuits.pub/2021/framework](https://transformer-circuits.pub/2021/framework/index.html)), as of 2026-12-26: the residual stream as a communication channel; attention heads as independent operations, each adding a result into the residual stream; the "concatenate and multiply" form as mathematically equivalent.
- Michel et al., *Are Sixteen Heads Really Better than One?*, NeurIPS 2019 ([arxiv.org/abs/1905.10650](https://arxiv.org/abs/1905.10650)), as of 2026-12-26: a large percentage of attention heads can be removed at test time without significantly impacting performance.
- Geva et al., *Transformer Feed-Forward Layers Are Key-Value Memories*, Conference on Empirical Methods in Natural Language Processing (EMNLP) 2021 ([arxiv.org/abs/2012.14913](https://arxiv.org/abs/2012.14913)), as of 2026-12-26: feed-forward layers make up two thirds of a transformer's parameters; they operate as key-value memories, with keys that correlate with textual patterns and values that induce distributions over the output vocabulary; the patterns are human-interpretable, shallower in lower layers and more semantic in upper ones.
- Shazeer, *GLU Variants Improve Transformer*, 2020 ([arxiv.org/abs/2002.05202](https://arxiv.org/abs/2002.05202)), as of 2026-12-26: some GLU variants give quality improvements over ReLU or GELU; section 2, the variants have three weight matrices, and the hidden size is reduced by a factor of 2/3 to keep parameters and computation constant; section 3.1, `d_ff` of 3,072 reduced to 2,048 in the T5 base setup.
- The tiny models and every number in the worked example are invented, and come from `transformers/code/lesson3_block.py`, which asserts each quoted value.
