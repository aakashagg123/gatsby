# Automatic differentiation

*Part of [Tensors for the product and technology leader](./README.md)*

*Last reviewed: 2026-12 · Volatility: medium*

<!-- voice: human -->

Picture a new model in training, where the loss curve slopes down nicely. Weeks later someone notices that one layer still holds exactly the numbers it started with. It never learned anything, the other layers worked around it, and no alarm fired. How can a part of a model sit idle while the headline number improves?

The answer lies in how training gets its **gradients**, the slope of the loss for every parameter. In the [machine learning module](../machine-learning/model-families.md) we wrote them out by hand for a tiny network. Deep learning libraries compute them for you, by a method called **automatic differentiation**, and PyTorch names its engine autograd. Backpropagation is this idea applied to a neural network.

## Record forward, replay backward

```mermaid
flowchart LR
  X["inputs"] --> L1["matmul"] --> L2["+ bias"] --> L3["tanh"] --> L4["matmul"] --> L5["+ bias"] --> L6["sigmoid"] --> LOSS["loss"]
  LOSS -.->|"gradient 1"| L6
  L6 -.-> L5
  L5 -.-> L4
  L4 -.-> L3
  L3 -.-> L2
  L2 -.-> L1
```

While the model computes its answer, the library records each operation in a **graph**. It then walks that record backward from the loss. Each operation has one small rule for turning the gradient that arrives from above into gradients for its inputs, and the chain rule strings those rules together.

| Operation | Forward | Backward, given the gradient `g` from above |
| --- | --- | --- |
| Matrix multiply | `Y = A B` | `A` gets `g Bᵀ` and `B` gets `Aᵀ g` |
| Add with broadcasting | `Y = A + b` | each input gets `g`, summed over any stretched axis |
| tanh | `y = tanh(a)` | `a` gets `g × (1 − y²)` |
| Sigmoid | `p = σ(a)` | `a` gets `g × p × (1 − p)` |

The second row is [broadcasting](./operations-and-broadcasting.md) run in reverse. A bias of shape `(6,)` was stretched over 200 rows on the way forward, so the 200 rows of gradient are added back into 6 numbers.

## Why the direction matters

You can apply the chain rule from the inputs forward or from the output backward. Baydin and colleagues' survey explains why training goes backward, in what is called **reverse mode**. A loss is a single number with a great many inputs, and one reverse pass gives the slope with respect to all of them. Forward mode would need a separate pass for each.

It isn't free. The same survey notes that reverse mode needs extra storage, which in the worst case grows with the number of operations. PyTorch's documentation puts it concretely: some operations need intermediate results saved during the forward pass to run the backward pass. Those saved values are the activations you budgeted in [lesson 4](./batching-memory-and-precision.md).

The backward pass also takes compute. Kaplan and colleagues estimate it at about twice the forward pass for transformer language models, which gives about `6N` operations per training token, where `N` excludes the embedding parameters.

## Two habits of the machine

PyTorch rebuilds the graph from scratch on every iteration. That is why ordinary `if` statements and loops work inside a model, or as its documentation says, "what you run is what you differentiate". It also means that a path your code didn't take in this step contributes nothing to this step's gradients.

Gradients also **accumulate**. PyTorch adds each new gradient into the parameter's `.grad` field rather than replacing it, so a training loop has to clear the field between steps. Its optimizer's `zero_grad` sets gradients to `None` by default, which has a useful side effect. After the next backward pass, a parameter that received no gradient still shows `None`, and you can test for that.

## Worked example: a layer that never learns

*This example is invented. The data is generated with a fixed seed, and `tensors/code/lesson5_autograd.py` asserts the quoted values.*

We build the churn network from the machine learning module out of our own small operations: 2 inputs, 6 hidden units and 1 output, 25 parameters in all, trained on 200 customers.

**Does it agree with the hand-written gradients?** Yes, to within rounding, with a largest gap below 10⁻¹⁵. A slow check that nudges four parameters and measures the change in loss agrees to better than 10⁻⁹.

**What does it keep?** For one pass, the graph holds 4,201 computed numbers: three tensors of shape `(200, 6)`, three of shape `(200, 1)` and the loss. A batch twice as large keeps nearly twice as many.

**What happens if you forget to clear?** A second forward and backward pass doubles the gradients.

**What if the graph is cut?** We take the hidden layer's output out of the graph by wrapping its values in a new node with no history. PyTorch's `detach` also returns a tensor cut from the graph, one that shares the original's storage. In our small library the hidden weights now get a gradient of exactly zero (PyTorch's `zero_grad` page says a parameter that receives none keeps `None`), while the largest gradient in the output weights is 0.228. Then we train both versions for 300 steps with a step size of 0.8.

| Network | Loss at start | Loss after 300 steps | Hidden layer changed? |
| --- | --- | --- | --- |
| Intact graph | 0.816 | 0.385 | yes |
| Cut graph | 0.816 | 0.396 | no |

Look at how close those two losses are. The broken network ends about 0.01 behind, so a team watching only the loss curve would have little reason to suspect anything. On a bigger model the gap could be larger or smaller, and you can't tell which from the curve.

## What you trade

Keeping the activations makes the backward pass quick and costs memory, while recomputing some of them does the reverse. Automatic gradients let you change an architecture without deriving anything by hand. When your team does write its own backward rule, to save memory or time, that rule needs a test against a numerical slope, because a wrong one still produces plausible updates.

## Where it goes wrong

- **A cut graph:** layers before the cut stop learning while the loss can keep falling.
- **Gradients never cleared:** each step piles onto the last, so updates drift from what you intended.
- **A saved value changed in place:** PyTorch keeps a version counter on saved tensors and raises an error when one has been modified. Treat that error as a bug rather than something to work around.
- **A wrong custom rule:** training runs and learns the wrong thing.
- **Tiny gradients in float16:** they round to zero unless the loss is scaled, as [lesson 4](./batching-memory-and-precision.md) shows.

## Run it yourself

The engine in `tensors/code/lesson5_autograd.py` is short. A `Var` holds a value, remembers what it was made from, and carries a function that passes the gradient back.

```python
class Var:
    def __init__(self, value, parents=(), backward=None):
        self.value = value
        self.parents = parents
        self._backward = backward
        self.grad = Tensor.full(value.shape, 0.0)

    def _accumulate(self, g):
        self.grad = self.grad + g                       # gradients add up, they are not overwritten


def matmul(a, b):
    def back(g):
        a._accumulate(g.matmul(b.value.transpose()))
        b._accumulate(a.value.transpose().matmul(g))
    return Var(a.value.matmul(b.value), (a, b), back)
```

Run `python3 tensors/code/lesson5_autograd.py`. The cut is one line, `h = Var(h.value)`, a new node with no history. It is worth seeing how innocent that line looks.

## What to do next

- [ ] Ask how the team knows that every parameter receives a gradient, and get the check into the training code.
- [ ] Log the size of the gradient for each layer and alert on zero or missing values.
- [ ] Compare any custom backward rule with a numerical slope before it ships.
- [ ] Confirm the training loop clears gradients every step, unless it accumulates them on purpose.
- [ ] Look for places where values are detached or otherwise taken out of the graph, and ask why each one is there.

## Related lessons

- [Training: loss and gradient descent](../machine-learning/training-loss-and-gradient-descent.md): the loop that needs the gradient.
- [Model families](../machine-learning/model-families.md): backpropagation by hand on a tiny network.
- [Operations and broadcasting](./operations-and-broadcasting.md): why the backward pass sums over stretched axes.
- [Batching, memory and precision](./batching-memory-and-precision.md): the memory the graph keeps alive.
- [What an LLM actually is](../llms/what-is-an-llm.md): training at the scale of a language model.

## Sources

- Baydin, Pearlmutter, Radul and Siskind, [*Automatic Differentiation in Machine Learning: a Survey*](https://www.jmlr.org/papers/volume18/17-468/17-468.pdf), Journal of Machine Learning Research 18, 2018, as of 2026-12-26: section 3.2, reverse mode as a generalized backpropagation, one reverse pass for a full gradient against n forward passes, and storage growing in the worst case with the number of operations.
- PyTorch 2.16 documentation, [Autograd mechanics](https://docs.pytorch.org/docs/2.16/notes/autograd.html), as of 2026-12-26: the graph recreated at every iteration, "what you run is what you differentiate", saved tensors, gradients accumulated into `.grad`, and the version counter for in-place changes.
- PyTorch 2.16 documentation, [torch.Tensor.detach](https://docs.pytorch.org/docs/2.16/generated/torch.Tensor.detach.html), as of 2026-12-26: a detached tensor is cut from the current graph, never requires a gradient and shares storage with the original.
- PyTorch 2.16 documentation, [Optimizer.zero_grad](https://docs.pytorch.org/docs/2.16/generated/torch.optim.Optimizer.zero_grad.html), as of 2026-12-26: `set_to_none=True` is the default, and parameters that receive no gradient keep `.grad` as `None`.
- PyTorch 2.16 documentation, [Extending PyTorch](https://docs.pytorch.org/docs/2.16/notes/extending.html), as of 2026-12-26: it recommends `torch.autograd.gradcheck` to check a custom function's `backward`.
- Kaplan et al., [*Scaling Laws for Neural Language Models*](https://arxiv.org/abs/2001.08361), 2020, as of 2026-12-26: section 2.1, the backward pass at approximately twice the forward compute, and about `6N` per training token.
- The data, the network and the computed values are invented and come from `tensors/code/lesson5_autograd.py`.
