# CNNs vs. vision transformers: picking a backbone

*Part of [Convolutional networks for the product and technology leader](./README.md)*

*Last reviewed: 2026-10 · Volatility: medium*

<!-- voice: human -->

Someone on your team wants to swap the inspection model for a vision transformer, because transformers are what everyone is building with. The camera feeds a small computer beside the production line, and you have 5,000 labelled photos. Before you say yes, you'd want to know what the new model assumes about pictures, what it costs on each image and how much data it needs to get there.

A **backbone** is the main body of a vision model, the part that turns pixels into features. A convolutional network (CNN) builds its backbone from small kernels slid across the image. A **vision transformer (ViT)** cuts the image into square **patches** and turns each one into a token (one entry in a list the model reads). The tokens then look at one another through attention. The mechanics of attention are in [Inside the model: attention](../llms/what-is-an-llm.md#inside-the-model-attention), so this lesson only covers what is different for images.

## Patches become tokens

```mermaid
flowchart LR
  IMG["Image<br/>224 x 224 x 3"] --> P["Cut into 16 x 16 patches<br/>14 x 14 = 196 patches"]
  P --> E["Each patch becomes one token<br/>+ position embedding<br/>+ 1 class token = 197"]
  E --> T["Transformer encoder<br/>every token attends<br/>to every token"]
  T --> OUT["Class scores<br/>from the class token"]
```

Picture a jigsaw puzzle laid face up on a table. A CNN studies each small area with its neighbours, then steps back and combines those areas, layer after layer. A ViT lets any piece compare itself with any other piece from the very first step. The picture breaks because a jigsaw piece has a shape that says where it belongs, and a patch token doesn't. The model adds a learned **position embedding** to each token so that it can tell the top left corner from the bottom right.

Google's ViT repository puts the recipe in one sentence. "We split an image into fixed-size patches, linearly embed each of them, add position embeddings, and feed the resulting sequence of vectors to a standard Transformer encoder." For classification, an extra learnable "classification token" joins the list, and the class scores are read from it.

## What each family assumes

A CNN starts with two ideas about pictures already in its wiring. Nearby pixels belong together, and a pattern worth finding in one place is worth finding elsewhere too, as [How a convolution sees](./how-a-convolution-sees.md) explains. A ViT has much less of this built in, so it has to learn from examples which patches matter to which.

The authors of the first ViT paper are direct about the price. Transformers lack some of the assumptions CNNs carry, they write, and so "do not generalize well when trained on insufficient amounts of data". Trained on ImageNet, a mid-sized set by their standard, without strong regularization (extra measures against memorising), their models scored a few points below ResNets of similar size. When they trained on 14 million to 300 million images first, the picture changed, and they conclude that "large scale training trumps inductive bias". **Inductive bias** is the term for those built-in assumptions.

The recipe matters as well as the data. Torchvision, the vision library that ships alongside PyTorch, notes that one of its ViT-B/16 weight sets was trained from scratch with a modified version of a data-efficient training recipe called DeiT. For your 5,000 photos, the practical reading is to start from pre-trained weights in either family. The ViT repository's recommended checkpoints are ones pre-trained on ImageNet-21k.

The CNN side has moved too. The ConvNeXt authors, at Facebook AI Research and UC Berkeley, describe their model as "a pure ConvNet model constructed entirely from standard ConvNet modules". So the choice in front of you isn't simply between an old design and a new one.

## Why resolution costs a ViT more

Double the width and height of an image and you have four times the pixels. A convolution layer then does four times the work. A ViT cuts four times as many patches, and each attention head scores every token against every token, so that part of its work grows roughly sixteen times. The other parts, which handle one token at a time, grow about four times, and the total lands in between.

There is a second catch. Position embeddings are made for one number of tokens, and Torchvision's ViT raises an error if the image isn't the size it was built for. To run pre-trained weights at another size, you resize the embeddings (Torchvision has a helper called `interpolate_embeddings`). The ViT paper says it is often beneficial to fine-tune at the higher resolution. A CNN is easier here. The CS231n course notes say a pre-trained ConvNet can run on images of a different size, as long as the strides "fit".

## Worked example: two resolutions, one table

*This example is invented as a product case. The photo count and the two hardware settings are assumed. The counts are computed in `cnns/code/lesson5_patches.py`, and the model figures are Torchvision's own (as of 2026-12-26).*

Start with tokens. ViT-B/16 uses patches 16 pixels on a side. At 224 pixels that is 14 patches by 14, so 196 patches plus the class token make **197 tokens**. At 448 pixels it is 28 by 28, so **785 tokens**.

Now count attention scores for one head in one layer. At 224 that is 197 × 197 = **38,809**, and at 448 it is 785 × 785 = **616,225**, about **15.9 times** as many. This model has 12 layers with 12 heads each, so the totals are 5,588,496 and 88,736,400. The 64-kernel convolution layer from lesson 2 does only 4 times the work over the same change.

Then read the vendor's table. All of these classify ImageNet's 1,000 classes.

| Weights in Torchvision | Family | Parameters | Compute ("GFLOPS") | ImageNet top-1 | Input size |
| --- | --- | --- | --- | --- | --- |
| MobileNetV3-Large, IMAGENET1K_V2 | CNN | 5.5 million | 0.217 | 75.3% | 224 |
| EfficientNet-B0, IMAGENET1K_V1 | CNN | 5.3 million | 0.386 | 77.7% | 224 |
| ResNet-50, IMAGENET1K_V2 | CNN | 25.6 million | 4.089 | 80.9% | 224 |
| ConvNeXt-Tiny, IMAGENET1K_V1 | CNN | 28.6 million | 4.456 | 82.5% | 224 |
| ViT-B/16, IMAGENET1K_V1 | Transformer | 86.6 million | 17.564 | 81.1% | 224 |
| ViT-B/16, IMAGENET1K_SWAG_E2E_V1 | Transformer | 86.9 million | 55.484 | 85.3% | 384 |

ConvNeXt-Tiny and the 224-pixel ViT sit within 1.5 points of each other, and the ViT lists about 3.9 times the compute. These are released weights with their own training recipes, so the table doesn't isolate the architecture. The compute figures compare with one another, but Torchvision's heading doesn't say what one operation is, a warning [lesson 2](./how-a-convolution-sees.md) spells out.

The last row is the tempting one. It lists about 12 times the compute of ConvNeXt-Tiny for 2.8 more points. Its 384-pixel input has 2.94 times the pixels of 224, while its listed compute is 3.16 times that of the other ViT. Its weights also started from a different pre-training, called SWAG, so resolution isn't the only cause of the gain. And there is a catch a product team can't skip. SWAG's repository releases its models under a Creative Commons non-commercial licence (CC-BY-NC 4.0), and Torchvision points to that licence for these weights.

So what would you tell the team? On the line-side computer, start with MobileNetV3 or EfficientNet-B0 from pre-trained weights and measure. If the inspection runs on a server graphics processor (GPU) instead, try ConvNeXt-Tiny and ViT-B/16 side by side on your own held-back photos, at the resolution your defects need. Pick on accuracy for the cost. That order is this lesson's judgment, and a test on your data can overturn it.

## What you give up either way

Choosing a CNN keeps compute growing with the pixel count and makes new input sizes easier. You give up easy access to some large pre-trained backbones. DINOv2's backbones are ViTs, for instance, though DINOv3 ships both ViT and ConvNeXt versions ([Vision foundation models](./vision-foundation-models.md)).

Choosing a ViT gives you attention across the whole image from the start and access to those backbones. You pay in compute that climbs steeply with resolution, and in a heavier reliance on pre-trained weights.

## Where it goes wrong

- **The headline accuracy wins the meeting.** The best row is picked, and the latency target and the licence turn up later.
- **A ViT trained from scratch on a small set.** It tends to generalize poorly, for the reason the paper gives. Start from pre-trained weights.
- **Resolution raised without re-costing.** The attention scores grow about sixteen times when the side doubles.
- **A serving size the model wasn't built for.** Torchvision's ViT raises an error. Code of your own might resize the image without telling anyone, and small defects blur.
- **Two compute columns compared.** One source counts multiply-accumulates, another may count something else, and the winner flips.

## Run it yourself

The token count is one line, and it follows Torchvision's `(image_size // patch_size) ** 2` plus one class token.

```python
def vit_tokens(image, patch, class_token=True):
    assert image % patch == 0
    return (image // patch) ** 2 + (1 if class_token else 0)

assert (vit_tokens(224, 16), vit_tokens(448, 16)) == (197, 785)
assert (197 ** 2, 785 ** 2) == (38_809, 616_225)
```

`cnns/code/lesson5_patches.py` also shows that the patch step is a convolution. It flattens each 4 by 4 patch of an 8 by 8 image and multiplies by one table of weights. A convolution with a kernel of 4 and a stride of 4 gives the same tokens. Torchvision's ViT does this with a convolution whose kernel and stride both equal the patch size. A 16 by 16 colour patch holds 768 numbers, and ViT-B/16 also happens to use tokens 768 wide.

## What to do next

- [ ] Compare at least one CNN and one ViT on your own test images, at your own resolution.
- [ ] Record compute and measured latency for each, on the hardware you will ship.
- [ ] Start from pre-trained weights, and read the licence of the exact weights.
- [ ] Re-cost the model before any change in resolution.
- [ ] Check that serving feeds the input size the model expects.

Then ask your engineering team: at the resolution we need, what do a CNN and a ViT each score on our test set, and what does each cost per image on our hardware?

## Related lessons

- [How a convolution sees](./how-a-convolution-sees.md): locality, weight sharing and the cost of resolution.
- [Vision foundation models](./vision-foundation-models.md): large pre-trained backbones you can reuse.
- [Inside the model: attention](../llms/what-is-an-llm.md#inside-the-model-attention): the step a ViT borrows from language models.
- [Matrix multiplication](../tensors/matrix-multiplication.md): counting compute for both families.
- [Choosing a model](../llms/choosing-a-model.md): the same cost against capability choice for language models.

## Sources

- Alexey Dosovitskiy and colleagues, [*An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale*](https://arxiv.org/abs/2010.11929), sections 1 "Introduction" and 3 "Method": fewer image-specific inductive biases than CNNs; "do not generalize well when trained on insufficient amounts of data"; a few points below ResNets of comparable size on mid-sized datasets such as ImageNet without strong regularization; 14M to 300M images and "large scale training trumps inductive bias"; fine-tuning at higher resolution with interpolated position embeddings (as of 2026-12-26).
- Google Research, [*Vision Transformer and MLP-Mixer Architectures* README](https://github.com/google-research/vision_transformer/blob/main/README.md), sections "Vision Transformer" and "Fine-tuning a model": the patch recipe and the classification token as quoted; "recommended" checkpoints are the best ImageNet-21k ones by validation accuracy (undated page, read 2026-12-26).
- Zhuang Liu and colleagues, [*ConvNeXt* repository README](https://github.com/facebookresearch/ConvNeXt/blob/main/README.md): Facebook AI Research and UC Berkeley; "a pure ConvNet model constructed entirely from standard ConvNet modules" (undated page, read 2026-12-26).
- PyTorch torchvision, [`torchvision/models/vision_transformer.py`](https://github.com/pytorch/vision/blob/main/torchvision/models/vision_transformer.py): `conv_proj` with `kernel_size=patch_size, stride=patch_size`; `seq_length` plus a class token; the input-size assertions; `interpolate_embeddings`; `vit_b_16` with patch 16, 12 layers, 12 heads, hidden size 768; the `IMAGENET1K_V1` entry (86,567,656 parameters, 81.072%, 17.564, "trained from scratch" with a modified DeiT recipe) and the `IMAGENET1K_SWAG_E2E_V1` entry (86,859,496, 85.304%, 55.484, 384 pixels, SWAG licence link) (as of 2026-12-26).
- PyTorch torchvision, [`convnext.py`, `resnet.py`, `mobilenetv3.py` and `efficientnet.py`](https://github.com/pytorch/vision/tree/main/torchvision/models): parameters, top-1 and `_ops` for ConvNeXt-Tiny (28,589,128; 82.520%; 4.456), ResNet-50 V2 (25,557,032; 80.858%; 4.089), MobileNetV3-Large V2 (5,483,032; 75.274%; 0.217) and EfficientNet-B0 (5,288,548; 77.692%; 0.386) (as of 2026-12-26).
- PyTorch torchvision, [`docs/source/conf.py`](https://github.com/pytorch/vision/blob/main/docs/source/conf.py): the column for `_ops` is named "GFLOPS" (as of 2026-12-26).
- Meta AI Research, [*SWAG* repository README](https://github.com/facebookresearch/SWAG/blob/main/README.md), section "License": SWAG models are released under CC-BY-NC 4.0 (undated page, read 2026-12-26).
- Stanford CS231n, [*Transfer Learning*](https://cs231n.github.io/transfer-learning/): a pretrained network runs on images of a different spatial size "as long as the strides 'fit'" (as of 2026-12-26).
- Meta AI Research, [*DINOv2*](https://github.com/facebookresearch/dinov2/blob/main/README.md) and [*DINOv3*](https://github.com/facebookresearch/dinov3/blob/main/README.md) READMEs: the DINOv2 pretrained backbone tables list ViT models; DINOv3 lists ViT and ConvNeXt backbones (undated pages, read 2026-12-26).
- The inspection case, the photo count and the two hardware settings are invented. The arithmetic is checked in `cnns/code/lesson5_patches.py`.
