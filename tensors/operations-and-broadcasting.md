# Operations and broadcasting

*Part of [Tensors for the product and technology leader](./README.md)*

*Last reviewed: 2026-10 · Volatility: medium*

<!-- voice: human -->

Picture a team that has spent two weeks on a model whose quality won't improve. The code runs, the loss is a sensible-looking number, and nobody has seen an error. One cause worth ruling out is that two tensors of different shapes were combined, the library stretched one of them to fit, and the result answered a different question from the one the team asked.

That stretching is called **broadcasting**. It saves a lot of code and it exists because it is useful, which is why a wrong case is so easy to miss. You don't need to write tensor code to guard against it, but you do need to know what to ask for.

## Three kinds of operation

Three groups of operations matter here. **Elementwise** operations act on matching numbers, such as adding two tables or applying a function to each value. **Reductions** collapse an axis by combining its numbers, with a sum, a mean or a maximum. **Reshapes** change the shape and keep the numbers, as in [lesson 1](./what-a-tensor-is.md).

Reductions deserve a second look, because choosing the axis is choosing what gets combined. On a `(1000, 4)` table, a mean over axis 0 gives 4 numbers, one per column. A mean over axis 1 gives 1,000, one per customer. You can also ask the library to keep the reduced axis with size 1, an option called **keepdims**, which returns `(1000, 1)` instead of `(1000,)`. The difference matters in the next section.

## The rule for unequal shapes

```mermaid
flowchart LR
  A["TABLE<br/>(1000, 4)"] --> OP["subtract"]
  B["COLUMN MEANS<br/>(4,)"] -->|"stretched down 1000 rows<br/>(a real library can avoid a copy)"| OP
  OP --> C["CENTERED TABLE<br/>(1000, 4)"]
```

Write the two shapes one above the other, lined up on the right. NumPy compares them from the last axis leftward, and two sizes are compatible when they are equal or one of them is 1. A missing size counts as 1. The result takes the larger size in each position, and if any position fails, you get an error. PyTorch documents the same trailing-dimension rule.

```text
Table         (1000, 4)
Column means          (4,)    ->  works, result (1000, 4)

Predictions   (300, 1)
Labels             (300,)     ->  works, but the result is (300, 300)
```

The second case is legal and almost certainly unintended. It pairs every prediction with every label. PyTorch's own broadcasting notes make the same point with a small case, where adding shapes `(4, 1)` and `(4,)` produces a `(4, 4)` result.

The stretching doesn't have to copy anything. NumPy's documentation calls the analogy "only conceptual", because the smaller array is reused. One way to avoid the copy is a stride of 0, and PyTorch documents that its `expand` method stretches a size-one axis that way, without allocating new memory. Our small library works out those strides but then builds a full-size copy, to keep the code simple. The result of an operation can also be large. NumPy warns that broadcasting is sometimes a bad idea because it uses memory inefficiently, and our `(300, 300)` result holds 90,000 numbers where 300 were meant.

## Worked example: two silent bugs and one loud one

*This example is invented. The data is generated with a fixed seed, and `tensors/code/lesson2_broadcasting.py` asserts every number.*

**Where it works.** We take the churn table from the [machine learning module](../machine-learning/data-features-labels-and-leakage.md) and subtract a `(4,)` vector of column means from the `(1000, 4)` table. Each column of the result now averages zero, apart from rounding.

**Silent bug 1, the wrong axis.** Take a `4 × 4` table with rows `[1, 2, 3, 4]`, `[2, 4, 6, 8]`, `[0, 0, 0, 0]` and `[10, 20, 30, 40]`. To center each row, you subtract the row means with keepdims, shape `(4, 1)`, and every row then averages zero. Forget keepdims and the means have shape `(4,)`, which lines up with the columns instead. Nothing complains, and the row averages of the result are −5.625, −3.125, −8.125 and 16.875. The same slip on a `5 × 4` table raises an error, so a test with square toy data would have missed what a lopsided one catches.

**Silent bug 2, the loss over the wrong pairs.** We take the labels of the first 300 customers, of whom 54 left. Our made-up predictions are 0.65 for leavers and 0.15 for stayers, with shape `(300, 1)`. Subtracting the `(300,)` labels gives the `(300, 300)` grid, and a squared-error loss averages all of it.

| Predictions scored | Correct loss | Loss under the wrong shape |
| --- | --- | --- |
| Our made-up predictions | 0.0405 | 0.1881 |
| A perfect model | 0 | 0.2952 |
| The same guess, 0.18, for everyone | 0.1476 | 0.1476 |

The last row is the one to remember. Under the broken loss, guessing the overall leave rate for everybody beats a perfect model. Training against that loss would push the model toward one answer for every customer, and the team would conclude that the data holds no signal.

**The loud one.** Adding a `(3,)` tensor to a `(4,)` tensor raises an error at once, because neither size is 1. This is the failure you hope for.

## What the guard costs

Relying on broadcasting keeps code short, while writing the shapes out takes a few more lines and makes the intent visible. A shape check at the start of a function costs very little. It does go stale when the design changes, so someone has to own it.

Libraries help in places. PyTorch 2.10.0's mean-squared-error function, `mse_loss`, warns when the target's size differs from the input's and says this will likely give wrong results. A warning in a long training log is easy to scroll past, though, and plain subtraction like ours raises none. Does anyone on your team treat that warning as a failed build?

## Where it goes wrong

- **A column against a row:** `(n, 1)` minus `(n,)` becomes `(n, n)`, and both the loss and the memory are wrong.
- **A forgotten keepdims:** a row statistic lines up with the columns, which only fails loudly when the two sizes differ.
- **A square test case:** the test passes because the wrong axis has the same length as the right one.
- **Memory that grows with the square:** doubling `n` gives four times as many numbers.

## Run it yourself

The broadcasting rule fits in a short function, from `tensors/code/tensor.py`.

```python
def broadcast_shapes(a, b):
    out = []
    for i in range(1, max(len(a), len(b)) + 1):
        x = a[-i] if i <= len(a) else 1
        y = b[-i] if i <= len(b) else 1
        if x != y and x != 1 and y != 1:
            raise ValueError(f"shapes {tuple(a)} and {tuple(b)} cannot be broadcast together")
        out.append(max(x, y) if x != 1 and y != 1 else (y if x == 1 else x))
    return tuple(reversed(out))
```

Run `python3 tensors/code/lesson2_broadcasting.py`. If NumPy is installed, `tensors/code/numpy_check.py` also compares our small tensor with NumPy on a set of products, reductions and shapes.

## What to do next

- [ ] Ask which operations in your loss and metrics rely on broadcasting.
- [ ] Ask for a shape check on the inputs of every loss function.
- [ ] Require tests with non-square inputs and a batch of one.
- [ ] Have shape warnings from the library fail the build.
- [ ] Compare against a slow, obvious calculation on a tiny input before trusting a new loss.

## Related lessons

- [What a tensor is](./what-a-tensor-is.md): shape, rank and strides.
- [Matrix multiplication](./matrix-multiplication.md): the operation with its own shape rule.
- [Automatic differentiation](./automatic-differentiation.md): the backward pass has to undo each broadcast.
- [Measuring a model](../machine-learning/measuring-a-model.md): why a score needs a baseline to check it against.
- [Learning and doing ML with Claude Code](../machine-learning/learning-and-doing-ml-with-claude-code.md): checks a coding agent can run for you.

## Sources

- NumPy v2.5 manual, [Broadcasting](https://numpy.org/doc/stable/user/basics.broadcasting.html), as of 2026-12-26: the introduction and "General broadcasting rules". The trailing-dimension rule, missing dimensions treated as size one, the stretching analogy being "only conceptual", and broadcasting sometimes using memory inefficiently.
- PyTorch 2.16 documentation, [Broadcasting semantics](https://docs.pytorch.org/docs/2.16/notes/broadcasting.html), as of 2026-12-26: "General semantics", and "Backwards compatibility" for the `(4, 1)` plus `(4,)` result of size `(4, 4)`.
- PyTorch 2.16 documentation, [torch.Tensor.expand](https://docs.pytorch.org/docs/2.16/generated/torch.Tensor.expand.html), as of 2026-12-26: expanding does not allocate new memory; a size-one dimension is expanded by setting its stride to 0.
- PyTorch source, release 2.10.0, [`torch/nn/functional.py`](https://github.com/pytorch/pytorch/blob/v2.10.0/torch/nn/functional.py), as of 2026-12-26: `mse_loss` warns when `target.size()` differs from `input.size()`.
- The churn data, the tables, the predictions and every loss value are invented and come from `tensors/code/lesson2_broadcasting.py`.
