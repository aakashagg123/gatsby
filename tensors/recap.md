# Tensors: recap and real-world examples

*Part of [Tensors for the product and technology leader](./README.md)*

*Last reviewed: 2026-12 · Volatility: medium*

<!-- voice: human -->

Suppose you have ten minutes before a planning review where someone will propose training a model on hardware you already own. What would you ask? This page collects the questions, with a documented case or a labelled illustration behind each one.

## Real-world examples and war stories

The first five come from documentation and papers. The last two are invented to show a failure, and say so.

**NumPy warns about its own feature.** The NumPy documentation says broadcasting avoids needless copies and usually leads to efficient code. It also says there are cases where it is a bad idea, because it uses memory inefficiently and slows computation. So ask for the output shape of any operation that mixes a column and a row. [Lesson 2](./operations-and-broadcasting.md) shows one going wrong.

**Sixteen bits with a safety net.** The *Mixed Precision Training* paper runs the forward and backward passes in float16, keeps a float32 master copy of the weights, and scales the loss so small gradients survive. The authors note that not every network needs the master copy. Treat a smaller format as a tradeoff with known repairs, which [lesson 4](./batching-memory-and-precision.md) walks through.

**A format chosen for range.** Google's account of bfloat16 says it has the same dynamic range as float32. Kalamkar and colleagues emulated it across several kinds of model and matched their float32 results without changing hyper-parameters. Two 16-bit formats can behave quite differently, so ask which one you are getting.

**Memory, counted by pile.** The ZeRO authors count 16 bytes per parameter for mixed-precision training with the Adam optimizer, before activations. Their 1.5 billion parameter example needs at least 24 GB for that, against 3 GB for the float16 weights alone. Ask for the budget by pile, not the file size.

**One input at a time.** NVIDIA's matrix multiplication guide says a matrix-vector product is always memory limited. Serving requests one by one puts you in that case, and batching is the way out. [Lesson 3](./matrix-multiplication.md) works through the numbers.

**The loss that rewarded a shrug (an illustration).** A team subtracts labels of shape `(n,)` from predictions of shape `(n, 1)`. The code runs, and on our invented data a model that gives everyone the same guess scores better than a perfect one. The [numbers come from the lesson 2 code](./operations-and-broadcasting.md).

**The layer that never trained (an illustration).** A team takes a hidden layer's output out of the gradient graph. On our invented data the loss still falls from 0.816 to 0.396, close to the 0.385 of the intact network, while the hidden weights never change. The [numbers come from the lesson 5 code](./automatic-differentiation.md).

## Module recap

| Lesson | The one idea | The question it makes you ask |
| --- | --- | --- |
| [What a tensor is](./what-a-tensor-is.md) | A grid of numbers with a shape, and its memory is count times bytes. | What are the shapes and dtypes of our biggest tensors? |
| [Operations and broadcasting](./operations-and-broadcasting.md) | A wrong axis can still be legal. | Which operations rely on broadcasting, and what test fails if an axis is wrong? |
| [Matrix multiplication](./matrix-multiplication.md) | A batch reuses the weights it reads. | What is our batch size, and what delay does it cost? |
| [Batching, memory and precision](./batching-memory-and-precision.md) | Training keeps four piles of numbers. | What is the budget by pile, and which format does each use? |
| [Automatic differentiation](./automatic-differentiation.md) | A cut graph can hide behind a falling loss. | How do we know every parameter gets a gradient? |

The thread running through all five is that many questions about a model are counting questions. You count numbers, bytes, multiplications and what has to be kept for the backward pass. Some mistakes stop the program, and the expensive ones are those that don't, which is why shape checks and gradient checks belong in the code.

> **Walk-away question:** "For our biggest model, what are the shapes and formats of the large tensors, what is the memory budget for training and for serving, what batch size do we run, and how do we know every part receives a gradient?"

## Test yourself

1. **A batch of 16 images with 3 colour channels, 256 by 256 pixels, is stored as float32. How much memory is that?**
   <details><summary>Answer</summary>16 × 3 × 256 × 256 = 3,145,728 numbers. At 4 bytes each that is 12,582,912 bytes, or 12 MiB, and float16 would take 6 MiB. (<a href="./what-a-tensor-is.md">Lesson 1</a>)</details>
2. **A cleanup step reshapes an array and then overwrites some values. Why might the original change too?**
   <details><summary>Answer</summary>A reshape returns a view where it can, and a view shares the data. If the step needs its own data, it has to copy. (<a href="./what-a-tensor-is.md">Lesson 1</a>)</details>
3. **Predictions of shape (n, 1) are compared with labels of shape (n,). What shape results, and what does it do to a squared-error loss?**
   <details><summary>Answer</summary>The result is (n, n), so each prediction is compared with every label. The loss is wrong and memory grows with n squared. Reshape the predictions to (n,). (<a href="./operations-and-broadcasting.md">Lesson 2</a>)</details>
4. **Your tests use a 4 by 4 input and pass. Why is that weak evidence for the axis choice?**
   <details><summary>Answer</summary>On a square input, a mean over rows and a mean over columns have the same shape, so the wrong axis is also legal. Use a non-square input. (<a href="./operations-and-broadcasting.md">Lesson 2</a>)</details>
5. **How many FLOPs does the multiply in a 4,096-by-4,096 layer need for a batch of 8?**
   <details><summary>Answer</summary>2 × 8 × 4,096 × 4,096 = 268,435,456, about 0.27 billion. (<a href="./matrix-multiplication.md">Lesson 3</a>)</details>
6. **Your team proposes a batch of 8 to fix low GPU use. What would you ask next?**
   <details><summary>Answer</summary>How the arithmetic intensity at that batch compares with the hardware's ratio, and how much delay a larger batch would add. In the invented layer of lesson 3, a batch of 8 is still memory limited by the guide's V100 ratio. (<a href="./matrix-multiplication.md">Lesson 3</a>)</details>
7. **About how much memory does the training state of a 1.5 billion parameter model take in mixed precision with Adam?**
   <details><summary>Answer</summary>16 bytes per parameter gives 24 billion bytes, about 22.4 GiB, before activations. (<a href="./batching-memory-and-precision.md">Lesson 4</a>)</details>
8. **Training runs out of memory only on long inputs. Which pile is the first suspect, and what are two remedies?**
   <details><summary>Answer</summary>Activations, which grow with input length and batch size. You can cut the batch, or recompute some activations in the backward pass at extra compute cost. (<a href="./batching-memory-and-precision.md">Lesson 4</a>)</details>
9. **float16 or bfloat16: which has float32's range, and which is finer near 1.0?**
   <details><summary>Answer</summary>bfloat16 has about float32's range. float16 has the finer step near 1.0 and a much smaller range, which is why Google says it typically needs loss scaling. (<a href="./batching-memory-and-precision.md">Lesson 4</a>)</details>
10. **Training loss is falling, but one layer's gradient is zero at every step. What do you suspect?**
    <details><summary>Answer</summary>A likely cause is that the graph is cut after that layer, for example by a detached value. Layers after the cut still learn, so the loss can fall. (<a href="./automatic-differentiation.md">Lesson 5</a>)</details>

## Sources

- NumPy v2.5 manual, [Broadcasting](https://numpy.org/doc/stable/user/basics.broadcasting.html), as of 2026-12-26: the introduction, on avoiding needless copies and on cases where broadcasting uses memory inefficiently.
- Micikevicius et al., [*Mixed Precision Training*](https://arxiv.org/abs/1710.03740), ICLR 2018, as of 2026-12-26: sections 3.1 and 3.2, the float32 master copy, that not every network needs it, and loss scaling.
- Google Cloud, [BFloat16: The secret to high performance on Cloud TPUs](https://cloud.google.com/blog/products/ai-machine-learning/bfloat16-the-secret-to-high-performance-on-cloud-tpus), 2019, as of 2026-12-26: the same dynamic range as FP32.
- Kalamkar et al., [*A Study of BFLOAT16 for Deep Learning Training*](https://arxiv.org/abs/1905.12322), 2019, as of 2026-12-26: abstract, emulated bfloat16 matching float32 results with no hyper-parameter changes.
- Rajbhandari et al., [*ZeRO: Memory Optimizations Toward Training Trillion Parameter Models*](https://arxiv.org/abs/1910.02054), arXiv version 3, 2020, as of 2026-12-26: section 3.1, 16 bytes per parameter and the 24 GB and 3 GB figures.
- NVIDIA, [Matrix Multiplication Background User's Guide](https://docs.nvidia.com/deeplearning/performance/dl-performance-matrix-multiplication/index.html), as of 2026-12-26: section 2, matrix-vector products are always memory limited.
- The illustrations and test questions are invented. Their figures come from `tensors/code/`.

---

Back to [module overview](./README.md)
