# How a convolution sees: one small grid, used everywhere

*Part of [Convolutional networks for the product and technology leader](./README.md)*

*Last reviewed: 2026-10 · Volatility: medium*

<!-- voice: human -->

A customer complains that your inspection feature misses hairline cracks, and someone proposes feeding it the full-resolution photo. It sounds free, since the camera already takes that photo and you are only throwing pixels away. To judge the idea you need to know what a convolution does with each pixel, because that is where the bill comes from.

A **convolution** slides one small grid of numbers, called the **kernel**, such as 3 by 3 pixels, across an image. At each position it multiplies the pixels underneath by its numbers and adds up the results, which gives one value saying how strongly that patch matches the kernel's pattern. Collect the values from every position and you have a new grid, the **feature map**. A kernel whose numbers mean "dark on the left, bright on the right" produces large values wherever a vertical edge of that kind sits.

## A stamp pressed all over a page

```mermaid
flowchart LR
  IN["Image<br/>224 x 224 x 3"] --> K["3 x 3 x 3 kernel<br/>27 weights + 1 bias"]
  K -->|"slide one pixel at a time,<br/>same weights everywhere"| FM["Feature map<br/>224 x 224"]
  FM --> STACK["64 kernels<br/>= 64 feature maps<br/>224 x 224 x 64"]
```

Picture a rubber stamp with a small pattern cut into it, pressed on every spot of a page while you note how well the page matches it there. The stamp stays the same wherever you press it, which is called **weight sharing**. The picture breaks in two places. A real layer uses many stamps at once and learns their patterns from data, so nobody carves them by hand. Each stamp also reaches through all the colour channels of the image instead of lying on one flat sheet.

The learning works as it does elsewhere. The kernel's numbers (its **weights**, plus one offset called a bias) start out random, and training nudges them using the gradient, which [automatic differentiation](../tensors/automatic-differentiation.md) computes. Because one kernel is used at every position, its gradient is the sum of what each position had to say.

## The window, the step and the border

Three settings decide the size of the output. The kernel covers a window F pixels wide, and the **stride** S is how far that window moves each time. **Padding** P adds a border of zeros so that the window can sit on the edge pixels. The CS231n course notes give the output width, for an input of width W, as `(W − F + 2P) / S + 1`.

With a 7 by 7 input, a 3 by 3 kernel and no padding, a stride of 1 gives a 5 by 5 output and a stride of 2 gives 3 by 3. Add one pixel of padding at stride 1 and a 224-pixel side stays 224. A stride of 2 roughly halves each side, so later layers have about a quarter as many positions to visit, and the price is that fine detail gets dropped early.

A colour image has three channels (red, green and blue), and a kernel spans all of them. So a 3 by 3 kernel on a colour image has 3 × 3 × 3 = 27 weights. A layer runs many kernels side by side, and each produces its own feature map. With 64 kernels the output has 64 channels, which the next layer's kernels then span.

A **pooling** layer shrinks a feature map without any weights. Max pooling with a 2 by 2 window and a stride of 2 keeps the largest value in each window and discards three values in four. The CS231n notes call this its most common form. Torchvision's ResNet, a design you'll meet in the next lesson, has one max pool near the input and relies on strided convolutions after that. At the end it averages each map down to a single number.

## Why sharing matters so much

The CS231n notes work through the first layer of AlexNet. It produces 55 × 55 × 96 = 290,400 outputs, and each looks at a patch with 363 weights and 1 bias. If every output had its own, the layer would need 105,705,600 parameters. Because each of the 96 kernels is reused everywhere, it needs 34,944.

What you get for that saving rests on an assumption, namely that a pattern worth finding in one corner is worth finding in every corner. It also means that if you shift the input, the output shifts with it (at stride 1, away from the border). The assumption is weaker when position carries meaning, and the CS231n notes give centred faces as an example, where you might want different features learned for the eyes than for the hair.

## Worked example: one layer, counted

*This example is invented as a product case. The layer is a plain 3 by 3 layer of the kind vision networks are built from, and `cnns/code/lesson2_convolution.py` computes every figure.*

The input is a 224 by 224 colour image, and the layer has 64 kernels of size 3 by 3, stride 1, padding 1.

1. **Output size.** (224 − 3 + 2 × 1) ÷ 1 + 1 = 224, so the output is 224 × 224 × 64.
2. **Parameters.** Each kernel has 27 weights, so 64 kernels have 1,728 weights, and with 64 biases that makes **1,792 parameters**.
3. **Compute.** Each output value takes 27 multiplications and 27 additions, and there are 224 × 224 × 64 = 3,211,264 output values. That is **173,408,256 FLOPs** (floating-point operations), about 0.17 billion, ignoring the bias.
4. **Without any sharing or locality.** A fully connected layer with the same input and output would join 150,528 inputs to 3,211,264 outputs, which takes 483,385,147,392 weights, or 269,746,176 times as many parameters.
5. **Double the resolution.** At 448 by 448 the layer still has 1,792 parameters, but it now does 693,633,024 FLOPs, which is four times the work.

Step 5 answers the hairline-crack proposal. Doubling the width and height of the input roughly quadruples the compute of a convolution layer while the model file stays exactly the same size. A small parameter count tells you very little about the serving bill. Each of the 1,728 weights here is reused at all 224 × 224 = 50,176 positions, which is why [parameters understate compute](../tensors/matrix-multiplication.md) for convolutions.

Resolution isn't something to cut blindly either. Say a crack is 2 pixels wide on a photo 4,000 pixels wide (both assumed). Shrunk to 224 pixels, it becomes 2 × 224 ÷ 4,000 = 0.112 pixels wide, a faint tint blended into its neighbours at best. The real choice is between paying for more pixels, cropping the region you care about before the model sees it, or accepting that this crack won't be found.

## A warning about compute figures

This lesson counts a multiplication and an addition as two FLOPs. A multiply-accumulate (MAC) is one of each, so the layer above is 86,704,128 MACs, and vendors don't label their counts consistently. The TensorFlow MobileNet page reports MACs, while Torchvision's documentation heads its column "GFLOPS". For MobileNetV3-Large the two give the same number, 0.217 billion and 217 million, which suggests that Torchvision's figure may be a MAC count whatever the heading says. So before you set one source's figure beside another's, find out how each one counts, or you could be wrong by a factor of two.

## Where it goes wrong

- **Detail below one pixel.** The defect vanishes in the resize, and no amount of training brings it back.
- **Resolution changed late.** A team trains at 224 and serves at 512 to "see more". The convolution work rises about 5.2 times, and accuracy may fall because the model never saw objects at that scale.
- **Parameter count used as a cost estimate.** A small model on large images can cost more per request than a bigger model on small ones.
- **Mixed compute labels.** One table's MACs get compared with another's FLOPs and the winner changes.
- **The frame edge.** Padded zeros are not part of the scene, and objects cut off by the frame deserve their own test cases.

## Run it yourself

The core of `cnns/code/lesson2_convolution.py` is four nested loops that slide, multiply and add.

```python
def conv2d(img, kernel, stride=1, padding=0, bias=0.0):
    """One input channel, one kernel. Plain loops: slide, multiply, add."""
    x = pad(img, padding) if padding else img
    f = len(kernel)
    oh = out_size(len(img), f, stride, padding)
    ow = out_size(len(img[0]), f, stride, padding)
    out = []
    for i in range(oh):
        row = []
        for j in range(ow):
            total = bias
            for a in range(f):
                for b in range(f):
                    total += kernel[a][b] * x[i * stride + a][j * stride + b]
            row.append(total)
        out.append(row)
    return out
```

The file runs an edge detector with `[-1, 0, 1]` in each row over a 6 by 6 image that is dark on the left and bright on the right. Every output row is `[0, 3, 3, 0]`, so it fires only at the edge. Move the image one pixel to the right and the response moves with it. The file also checks a trick the CS231n notes describe, called **im2col**, which stretches each window into a column and does the whole convolution as one large matrix multiplication. That is why the cost rules in [Matrix multiplication](../tensors/matrix-multiplication.md) apply here too. In PyTorch the worked-example layer is `nn.Conv2d(3, 64, kernel_size=3, stride=1, padding=1)`.

## What to do next

- [ ] Write down your input resolution and the smallest detail the product has to see at that resolution.
- [ ] Price any resolution change as roughly the square of the change in side length, for the convolution layers.
- [ ] Compare models by compute at your resolution, and check how each source counts it.
- [ ] Confirm that training and serving use the same resolution.
- [ ] Add objects at the edge of the frame to the test set.

Then ask your engineering team: what resolution do we run at, what is the smallest thing we must see there, and what would doubling it cost per image?

## Related lessons

- [What computer vision does](./what-computer-vision-does.md): the four jobs these layers serve.
- [From edges to objects](./from-edges-to-objects.md): what stacking layers builds.
- [Matrix multiplication](../tensors/matrix-multiplication.md): the operation a convolution can become, and how to count it.
- [What a tensor is](../tensors/what-a-tensor-is.md): image shapes and bytes.
- [Model families](../machine-learning/model-families.md): where convolutional networks sit among other models.

## Sources

- Stanford CS231n, [*Convolutional Neural Networks (CNNs / ConvNets)*](https://cs231n.github.io/convolutional-networks/), sections "Convolutional Layer", "Pooling Layer" and "Implementation as Matrix Multiplication": the output-size formula with the 7 by 7 examples. Also the AlexNet first-layer figures: 290,400 neurons with 363 weights and 1 bias each, 105,705,600 parameters without sharing and 34,944 with. Also centred faces as a case where sharing may not make sense. Also 2 by 2 max pooling at stride 2 as the most common form, discarding 75% of activations, and im2col (as of 2026-12-26).
- PyTorch, [`torch/nn/modules/conv.py`](https://github.com/pytorch/pytorch/blob/main/torch/nn/modules/conv.py), `Conv2d` docstring and signature: the `in_channels`, `out_channels`, `kernel_size`, `stride` and `padding` arguments (as of 2026-12-26).
- PyTorch torchvision, [`torchvision/models/resnet.py`](https://github.com/pytorch/vision/blob/main/torchvision/models/resnet.py): one `MaxPool2d` after the first convolution, stride 2 at the start of `layer2` to `layer4`, and `AdaptiveAvgPool2d((1, 1))` at the end (as of 2026-12-26).
- TensorFlow Models, [*MobileNet* README](https://github.com/tensorflow/models/blob/master/research/slim/nets/mobilenet/README.md), sections "MACs" and "Mobilenet V3": efficiency reported in multiply-accumulates; 217 million MACs for the float "Large dm=1" model (as of 2026-12-26).
- PyTorch torchvision, [`torchvision/models/mobilenetv3.py`](https://github.com/pytorch/vision/blob/main/torchvision/models/mobilenetv3.py) and [`docs/source/conf.py`](https://github.com/pytorch/vision/blob/main/docs/source/conf.py): `_ops` of 0.217 for the MobileNetV3-Large weights, shown in a column the documentation generator names "GFLOPS" (as of 2026-12-26).
- The inspection case, the crack and the photo width are invented, and the layer arithmetic is checked in `cnns/code/lesson2_convolution.py`.
