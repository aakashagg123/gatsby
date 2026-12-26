# From edges to objects: what depth buys

*Part of [Convolutional networks for the product and technology leader](./README.md)*

*Last reviewed: 2026-12 · Volatility: medium*

<!-- voice: human -->

Your team takes a model trained on everyday photos, and puts a new final step on it to spot scratches in metal parts. The score stalls well short of what you need. The first suspicion may fall on the labels. It could also be that the model is being asked at the wrong depth, using features built to tell dogs from cars when the job is to notice a thin bright line.

One convolution layer sees a small window, such as 3 by 3 pixels, yet a network that recognises a dog has to take in the whole dog. Stacking layers closes that gap. Each layer looks at a small window of the layer beneath it, so the patch of the original image that any one value depends on keeps growing. That patch is called the **receptive field**, and it is the thing to compare with the size of whatever you need to detect.

## A view that widens layer by layer

```mermaid
flowchart LR
  L1["Layer 1<br/>sees 3 x 3 pixels<br/>edges, colour blobs"] --> L2["Layer 2<br/>sees 5 x 5<br/>small local patterns"]
  L2 --> L3["Deeper layers<br/>after downsampling<br/>larger, more specific patterns"]
  L3 --> L4["Last layers<br/>very wide view<br/>whole objects"]
```

Think of people reading a huge map through small windows. The first readers each see a few streets, the next ones read summaries from several of them and so cover a neighbourhood, and a few levels up someone covers the city. The picture breaks because nobody hands these readers their topics. The network learns what each layer responds to, and a single unit often has no clean meaning. The CS231n course notes warn that individual neurons "do not necessarily have any semantic meaning by themselves."

## How the view grows

With a stride of 1, a second 3 by 3 layer sees three values of the first, which together cover 5 pixels, and a third covers 7. In general n such layers see 2n + 1 pixels. The CS231n notes compare that stack of three with a single 7 by 7 layer that sees the same patch. The stack applies a non-linear step (a bend that lets the network express more than weighted sums) after each layer. It also needs 27C² weights against 49C², where C is the number of channels.

Growth speeds up when the network **downsamples**, shrinking the grid with a stride of 2 or a pooling layer. After that, each step on the smaller grid spans two pixels of the grid before it. Torchvision's ResNet begins with a 7 by 7 convolution at stride 2 followed by a 3 by 3 max pool at stride 2. After those two steps each value already sees 11 by 11 pixels, and one more 3 by 3 layer takes it to 19. By the last stage a 224 by 224 image has become a 7 by 7 grid, 32 times smaller on each side.

A receptive field counts every pixel that *can* affect a value, which is more generous than what matters in practice. Luo and colleagues studied this and found that the **effective** receptive field, the region with real influence, occupies only a fraction of the theoretical one. So treat the figures below as upper limits.

## What the layers pick up

The CS231n notes show the first-layer weights of a trained AlexNet, which look like clean little patterns, and describe them as "very nice and smooth". Deeper down, the notes show the images that most strongly activate particular units in the fifth pooling layer of AlexNet. Some of those units respond to upper bodies, to text or to glints of light, each drawing on a large part of the image.

The practical conclusion comes from the same course's notes on transfer learning, which means reusing a trained model for a new task. Early features are generic, such as edge and colour-blob detectors, and useful for many tasks. Later features grow more specific to the classes in the original dataset. So the layer you take features from decides how much of someone else's idea of what matters you inherit.

## Why very deep networks use shortcuts

A plain block of layers replaces its input with something new, written y = F(x). A **residual block** adds to its input instead, y = x + F(x), and Torchvision's ResNet code does this in one line, `out += identity`. If the weights in F were all zero, the formula would pass the input through untouched, whereas a plain block would pass on nothing. Torchvision's block applies a ReLU after that addition, which zeroes any negative values. Each block therefore only has to learn a correction, which is the idea Kaiming He and colleagues used to train much deeper networks. Their paper reports that an ensemble of these networks, the **ResNet** family, took first place in the classification task of the 2015 ImageNet competition (ILSVRC).

## Worked example: how far does each stage see?

*This example is invented. The scratch size and the team are assumed. The layer layout follows Torchvision's ResNet-50, and `cnns/code/lesson3_receptive_field.py` computes the figures.*

A defect-inspection team works with 224 by 224 images of metal parts, and the scratches it needs to catch are about 30 pixels long. ResNet-50 has an opening pair of steps (the stem) and then four stages, which the code calls `layer1` to `layer4`.

| Features taken after | Grid size | Pixels between neighbouring values | Receptive field |
| --- | --- | --- | --- |
| Stem | 56 x 56 | 4 | 11 |
| `layer1` | 56 x 56 | 4 | 35 |
| `layer2` | 28 x 28 | 8 | 91 |
| `layer3` | 14 x 14 | 16 | 267 |
| `layer4` | 7 x 7 | 32 | 427 |

Partway through `layer1`, after its first block, each value sees only 19 pixels, which is less than a scratch. By the end of that stage it sees 35, enough in principle to cover one, on a fine 56 by 56 grid. At the other end, a value from `layer4` can draw on more than the whole image. Its neighbours sit 32 pixels apart (about one scratch length), and its features were shaped by the classes of the original photos.

So the team should try features from an early or middle stage rather than only the last one. Because the effective view is smaller than the table says, it makes sense to compare `layer1` with `layer2`, and both with `layer4`, on images held back for that purpose. The table gives you a shortlist and the held-back images give you the answer.

Depth is paid for on every image. Torchvision lists compute of 1.814 for ResNet-18 and 4.089 for ResNet-50 (billions of operations, under a "GFLOPS" heading), so the deeper model lists more than twice the arithmetic. Compare those two with each other only, for the counting reason given in [lesson 2](./how-a-convolution-sees.md). Whether the extra depth earns its latency on your images is something to measure.

## Where it goes wrong

- **Features from the wrong depth.** The team uses only the last stage on images unlike the pre-training photos, and the score stalls.
- **Small objects washed out.** After repeated downsampling a tiny defect is a small part of what each value sees. If your product hunts small things, ask which higher-resolution grid the model keeps for them.
- **A story built on one unit.** Someone shows a picture and says "this neuron detects wheels", a claim goes into a deck, and the same unit turns out to fire on other round things.
- **Dead filters.** The CS231n notes warn that feature maps that stay at zero across many different inputs can indicate dead filters, sometimes from a learning rate set too high.
- **A bigger model for nothing.** The deeper network is slower and its gain sits within the noise of your test set.

## Run it yourself

This function from `cnns/code/lesson3_receptive_field.py` computes a receptive field. Each layer adds (kernel − 1) times the current gap between neighbouring values, and each stride multiplies the gap.

```python
def receptive_field(layers):
    """layers: list of (kernel, stride). Returns the receptive field in input pixels.
    Each layer adds (kernel - 1) times the current step between neighbouring values."""
    r, jump = 1, 1
    for k, s in layers:
        r += (k - 1) * jump
        jump *= s
    return r
```

The receptive-field calculation leaves out ResNet's 1 by 1 convolutions and shortcuts, since neither widens the view. It also checks that y = x + F(x) with all-zero weights returns its input, without the ReLU that Torchvision adds afterwards. To reuse a middle stage in Torchvision, you take the output of one of the named stages, `layer1` to `layer4`, instead of the final layer.

## What to do next

- [ ] Set the receptive field at your chosen layer beside the size, in pixels, of what you need to detect.
- [ ] Compare features from at least two depths on your own held-back images.
- [ ] For small objects, check that a higher-resolution feature map survives.
- [ ] Use pictures of what units respond to for debugging, and test behaviour before you claim anything about it.
- [ ] Measure the latency a deeper model adds before you accept its gain.

Then ask your engineering team: our images look unlike the pre-training photos, so which layer are we taking features from, and did we compare it with an earlier one?

## Related lessons

- [How a convolution sees](./how-a-convolution-sees.md): one layer, its window and its stride.
- [Transfer learning and labels](./transfer-learning-and-labels.md): choosing what to freeze and what to retrain.
- [Automatic differentiation](../tensors/automatic-differentiation.md): how gradients flow back through these layers.
- [Batching, memory and precision](../tensors/batching-memory-and-precision.md): why training takes so much memory.
- [Model families](../machine-learning/model-families.md): neural networks next to linear models and trees.

## Sources

- Stanford CS231n, [*Convolutional Neural Networks (CNNs / ConvNets)*](https://cs231n.github.io/convolutional-networks/), section "ConvNet Architectures": three stacked 3 by 3 layers have a 7 by 7 view, with non-linearities in between, and 27C² parameters against 49C² for one 7 by 7 layer (as of 2026-12-26).
- Stanford CS231n, [*Visualizing what ConvNets learn*](https://cs231n.github.io/understanding-cnn/): first-layer weights "very nice and smooth". AlexNet POOL5 neurons responsive to "upper bodies, text, or specular highlights". ReLU neurons without semantic meaning on their own, and all-zero activation maps as a possible sign of dead filters and high learning rates (as of 2026-12-26).
- Stanford CS231n, [*Transfer Learning*](https://cs231n.github.io/transfer-learning/): earlier features are more generic, later layers more specific to the classes of the original dataset (as of 2026-12-26).
- Wenjie Luo, Yujia Li, Raquel Urtasun and Richard Zemel, [*Understanding the Effective Receptive Field in Deep Convolutional Neural Networks*](https://arxiv.org/abs/1701.04128), abstract: the effective receptive field "only occupies a fraction of the full theoretical receptive field" (as of 2026-12-26).
- Kaiming He, Xiangyu Zhang, Shaoqing Ren and Jian Sun, [*Deep Residual Learning for Image Recognition*](https://arxiv.org/abs/1512.03385), abstract: layers reformulated as learning residual functions, easing the training of much deeper networks; 1st place on the ILSVRC 2015 classification task (as of 2026-12-26).
- PyTorch torchvision, [`torchvision/models/resnet.py`](https://github.com/pytorch/vision/blob/main/torchvision/models/resnet.py): `out += identity`, followed by a ReLU. The 7 by 7 stride-2 first convolution and 3 by 3 stride-2 max pool. Four stages of 3, 4, 6 and 3 blocks for ResNet-50, with the stage's stride on a 3 by 3 convolution. Also `_ops` of 1.814 for ResNet-18 and 4.089 for ResNet-50 (as of 2026-12-26).
- PyTorch torchvision, [`docs/source/conf.py`](https://github.com/pytorch/vision/blob/main/docs/source/conf.py): the column for `_ops` is named "GFLOPS" (as of 2026-12-26).
- The inspection team and the scratch are invented. The receptive fields are computed in `cnns/code/lesson3_receptive_field.py`.
