# What a tensor is: shape, rank and dtype

*Part of [Tensors for the product and technology leader](./README.md)*

*Last reviewed: 2026-12 · Volatility: medium*

<!-- voice: human -->

Say your image feature works in the demo, where someone uploads one small photo. In testing, a user sends a batch of large ones and the service runs out of memory. Could anyone have known that before writing the code? Mostly yes, with a few lines of multiplication, provided somebody asks what shape the data takes and how each number is stored.

A **tensor** is a grid of numbers with a **shape**. A single number is a tensor, and so is a list, a table or a stack of images. The inputs, weights and gradients of a neural network are all held as tensors. That is why you can size much of a model's memory by counting numbers and multiplying by the bytes each one takes.

## Axes stack up

```mermaid
flowchart LR
  S["RANK 0<br/>scalar<br/>shape ()"] --> V["RANK 1<br/>vector<br/>shape (4,)"] --> M["RANK 2<br/>table<br/>shape (1000, 4)"] --> T["RANK 3<br/>text batch<br/>shape (8, 512, 768)"] --> B["RANK 4<br/>image batch<br/>shape (32, 3, 224, 224)"]
```

Picture nested lists. A table is a list of rows, and each row is a list of numbers. A batch of images adds more layers, because each image is a list of colour channels, each channel a list of pixel rows, and each row a list of pixels. The picture stops working once you care about speed, since libraries don't store separate little lists, as you'll see below.

Each level of nesting is an **axis**. The number of axes is the **rank**, the list of axis sizes is the **shape**, and the product of those sizes is the count of numbers.

| Data (invented sizes) | Shape | Rank | Numbers |
| --- | --- | --- | --- |
| One number | `()` | 0 | 1 |
| One customer's four features | `(4,)` | 1 | 4 |
| A table of 1,000 customers | `(1000, 4)` | 2 | 4,000 |
| 8 text snippets of 512 tokens, 768 numbers per token | `(8, 512, 768)` | 3 | 3,145,728 |
| 32 colour images, 224 by 224 pixels | `(32, 3, 224, 224)` | 4 | 4,816,896 |

The order of the axes is a convention, and conventions differ. PyTorch's image convolution layer, `Conv2d`, expects batch, channels, height, width. The Keras layer of the same kind puts channels last unless its settings say otherwise. When data moves between two tools, that is a detail worth checking, because a swapped pair of axes doesn't always raise an error.

## The number format sets the price

The **dtype** is the format of each number, and it fixes how many bytes the number takes. A float32 number is 32 bits, or 4 bytes. The 16-bit formats, float16 and bfloat16, take 2 bytes, while float64 takes 8 and int8 takes 1. [Lesson 4](./batching-memory-and-precision.md) covers what you give up with the smaller ones, and [quantization](../content/01-inference-internals/quantization-formats.md) covers compressed formats for serving.

Memory for a tensor is the number count times the bytes per number. The image batch at float32 is 4,816,896 × 4 = 19,267,584 bytes. That is 18.4 MiB, where one KiB is 1,024 bytes and one MiB is 1,048,576, and float16 halves it.

## Same numbers, new shape

A tensor's numbers sit in one flat run of memory. In **row-major** order, which new NumPy arrays use unless you ask otherwise, the last axis changes fastest. The **strides** say how far to jump in that run to move one step along each axis. A `(1000, 4)` table has strides of 4 and 1, counted in numbers, so one step down jumps over a whole row. (NumPy reports strides in bytes.)

This makes some operations nearly free. A **reshape** can often keep the numbers where they are and change only the shape and strides. The result is called a **view**. NumPy's documentation says reshape returns a view where possible and a copy otherwise, which can happen after you transpose an array. A view shares the data, so a change made through it shows up in the original too.

That is convenient until somebody assumes they were editing a private copy. If your pipeline cleans data in place, ask which steps hand back views.

## Worked example: sizing three batches

*This example is invented. The shapes and data are made up, and `tensors/code/lesson1_shapes.py` computes and asserts the sizes.*

A team wants to know what three inputs cost in memory before choosing hardware.

| Tensor | Shape | Numbers | float32 | float16 | int8 |
| --- | --- | --- | --- | --- | --- |
| Customer table | `(1000, 4)` | 4,000 | 15.6 KiB | 7.8 KiB | 3.9 KiB |
| Text batch | `(8, 512, 768)` | 3,145,728 | 12.0 MiB | 6.0 MiB | 3.0 MiB |
| Image batch | `(32, 3, 224, 224)` | 4,816,896 | 18.4 MiB | 9.2 MiB | 4.6 MiB |

The customer table is tiny. Now suppose the product team asks for snippets twice as long, at 1,024 tokens. The text batch becomes `(8, 1024, 768)` and doubles from 12 MiB to 24 MiB, because the size is the product of the axes.

These figures cover the input only. A model also holds its weights and its intermediate results, which [lesson 4](./batching-memory-and-precision.md) adds up.

## What you trade

A smaller dtype fits more numbers in the same memory and stores each one less exactly. A bigger batch gives the hardware more to do at once, though every tensor that carries the batch axis grows with it. Views save memory and time, and the price is that two names can change the same data.

Some layers also accept extra leading axes, which is handy and lets a mistake through. PyTorch's `Linear` layer, for instance, takes any number of leading dimensions as long as the last one matches. Would your tests notice if the batch and token axes traded places?

## Where it goes wrong

- **Swapped axes:** two axes of the same size trade places, the shapes still fit, and the model reads the wrong numbers.
- **A missing batch axis:** one example has shape `(4,)` and a batch has `(32, 4)`, so code written for one may break or misbehave on the other.
- **An input nobody sized:** a longer text or a larger image multiplies memory, and you find out on the largest request.
- **An edited view:** a cleanup step changes data that another step was still using.

## Run it yourself

This is the core of the small `Tensor` class in `tensors/code/tensor.py`, written with the Python standard library so you can read it.

```python
class Tensor:
    def __init__(self, data, shape):
        shape = tuple(shape)
        if len(data) != prod(shape):
            raise ValueError(f"{len(data)} numbers cannot fill the shape {shape}")
        self.data = data            # one flat list, row-major
        self.shape = shape

    @property
    def strides(self):              # how far to move in the flat list per step on each axis
        return row_major_strides(self.shape)

    def reshape(self, *shape):      # a view: the same list of numbers, a new shape
        ...
```

Run `python3 tensors/code/lesson1_shapes.py`. It builds the invented churn table from the [machine learning module](../machine-learning/what-machine-learning-is.md), checks every size in the table above, and writes through a view to show that the original changes. It also shows the good kind of failure: asking for a `(2, 2)` tensor from three numbers raises an error.

## What to do next

- [ ] Ask for the shape and dtype of the largest tensors in your feature, not only the parameter count.
- [ ] Ask for the input memory of your worst-case request, in bytes, with the multiplication shown.
- [ ] Get the expected axis order written down where two tools meet.
- [ ] Check that tests cover a batch of one and a batch of many.

## Related lessons

- [Operations and broadcasting](./operations-and-broadcasting.md): what happens when two shapes differ.
- [Batching, memory and precision](./batching-memory-and-precision.md): turning sizes into a memory budget.
- [Quantization formats](../content/01-inference-internals/quantization-formats.md): what fewer bits do to a served model.
- [What an LLM actually is](../llms/what-is-an-llm.md): where a batch of token vectors fits.
- [Model families](../machine-learning/model-families.md): the models whose weights these tensors hold.

## Sources

- NumPy v2.5 manual, [Copies and views](https://numpy.org/doc/stable/user/basics.copies.html), as of 2026-12-26: sections "View" and "Other operations". A view changes metadata such as strides without changing the data buffer, changes through it show in the original, and `reshape` creates a view where possible or a copy otherwise, for example after a transpose.
- NumPy v2.5 manual, [The N-dimensional array (ndarray)](https://numpy.org/doc/stable/reference/arrays.ndarray.html), as of 2026-12-26: section "Internal memory layout of an ndarray". Strides, the row-major scheme, and new arrays being row-major unless otherwise specified.
- PyTorch 2.16 documentation, [Conv2d](https://docs.pytorch.org/docs/2.16/generated/torch.nn.Conv2d.html), as of 2026-12-26: "Shape", input `(N, C_in, H_in, W_in)` or `(C_in, H_in, W_in)`.
- Keras documentation, [Conv2D layer](https://keras.io/api/layers/convolution_layers/convolution2d/), as of 2026-12-26: the `data_format` argument, which is `"channels_last"` if you never set it in the Keras config.
- PyTorch 2.16 documentation, [Linear](https://docs.pytorch.org/docs/2.16/generated/torch.nn.Linear.html), as of 2026-12-26: "Shape", any number of leading dimensions.
- PyTorch 2.16 documentation, [Tensor Attributes](https://docs.pytorch.org/docs/2.16/tensor_attributes.html), as of 2026-12-26: the dtype table with the bit widths of the float and integer types.
- The customer table, the batch shapes and the sizes are invented and computed by `tensors/code/lesson1_shapes.py`.
