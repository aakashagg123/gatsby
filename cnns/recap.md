# Convolutional networks: recap and real-world examples

*Part of [Convolutional networks for the product and technology leader](./README.md)*

*Last reviewed: 2026-12 · Volatility: medium*

<!-- voice: human -->

Picture the next meeting where someone proposes a vision feature and names a model in the same breath. You now have better questions to ask than which model is newest. This page gathers them, each with a documented case or a labelled illustration behind it.

## Real-world examples and war stories

The first five come from documentation and papers. The last two are invented to show a failure, and say so.

**Reusing weights shrinks a layer enormously.** The CS231n course notes work through the first layer of AlexNet. Without weight sharing it would need 105,705,600 parameters, and with shared kernels it needs 34,944. Parameters are cheap for a convolution and compute is not, so price the resolution. [Lesson 2](./how-a-convolution-sees.md) works through it.

**Shortcuts made very deep networks trainable.** Kaiming He and colleagues report that an ensemble of their residual networks took first place in the 2015 ImageNet classification task. Torchvision's ResNet block adds its input back with `out += identity` and then applies a ReLU. Depth still costs compute on every image, so ask what the deeper model buys. [Lesson 3](./from-edges-to-objects.md) has the detail.

**A headline and a table that don't quite match.** Meta's SAM 3 page says SAM 3.1 is significantly faster without sacrificing accuracy. The release notes show several video scores going up and some going down, such as 36.3 to 34.3 on one benchmark. Read the row that looks like your task. [Lesson 6](./vision-foundation-models.md) has the figures.

**A fresh test set, a lower score.** Researchers rebuilt an ImageNet test set as closely as they could to the original recipe, and the models they evaluated lost 11% to 14% in accuracy on it. One clean test set tells you less than you'd like about new images. This is why [lesson 7](./shipping-vision-in-production.md) asks you to score corrupted copies of your own.

**Eight bits, priced.** TensorFlow's MobileNet page lists MobileNetV3-Large on a Pixel 1 phone at 51.2 ms in float and 44 ms in 8-bit, with ImageNet top-1 of 75.2% and 73.9%. Lower precision is a trade, so test it on your images. See [lesson 7](./shipping-vision-in-production.md).

**The camera that swapped red and blue (an illustration).** A warehouse adds cameras whose frames arrive as blue, green, red, while the model expects red, green, blue. Accuracy falls, and latency and error rates look normal. A test comparing training and serving inputs would have caught it before launch, which is the case for treating preprocessing as a contract.

**The detector that should have been a classifier (an illustration).** A team spends months drawing boxes for a shelf monitor whose only product question is whether a shelf needs restocking. Three labels per photo would have answered it. The [labelling arithmetic is in lesson 1](./what-computer-vision-does.md), so pick the least detailed output that answers the question.

## Module recap

| Lesson | The one idea | The question it makes you ask |
| --- | --- | --- |
| [What computer vision does](./what-computer-vision-does.md) | Classify, detect, segment or embed. Detail tends to cost labels and compute. | What is the simplest output that answers our question? |
| [How a convolution sees](./how-a-convolution-sees.md) | A small kernel shared across the image. Compute grows with pixels. | What resolution do we need, and what does doubling it cost? |
| [From edges to objects](./from-edges-to-objects.md) | Depth widens the view. Early features are generic, late ones specific. | Which layer are we reusing, and did we compare it with an earlier one? |
| [Transfer learning and labels](./transfer-learning-and-labels.md) | Start from a pre-trained model. Data size and similarity guide how. | What did a frozen baseline score before we fine-tuned? |
| [CNNs vs. vision transformers](./cnns-vs-vision-transformers.md) | A ViT reads patches as tokens and builds in less about pictures. | What does each score and cost on our data, at our resolution? |
| [Vision foundation models](./vision-foundation-models.md) | Describe, probe, prompt or ask. Terms differ from model to model. | Does it meet the bar, and may we ship it? |
| [Shipping vision in production](./shipping-vision-in-production.md) | Preprocessing, hardware and changing images decide whether it keeps working. | Does a test fail if serving prepares images differently? |

The thread through all seven is that each choice has a price you can estimate before you commit. The framing sets the labelling bill, resolution sets much of the compute bill, and the model you borrow brings its own cost and terms. Then the camera and the preprocessing code decide whether any of it survives real pictures, which only your own images can tell you.

> **Walk-away question:** *"For our vision feature, what is the simplest output that answers the product question, what resolution and hardware does it need, what did a pre-trained baseline score, may we ship the model we used, and what test catches a preprocessing mismatch?"*

## Test yourself

1. **A team asks for pixel-level masks of every item on a shelf. The product only needs to know when a shelf is nearly empty. What do you suggest?**
   <details><summary>Answer</summary>Start with classification, one label per shelf image such as full, partly empty or empty. It answers the question and costs a fraction of the labelling time of masks. Move to detection or segmentation when the question needs location or area. (<a href="./what-computer-vision-does.md">Lesson 1</a>)</details>
2. **A predicted box and the true box overlap, but the IoU is 0.14. Does it count in COCO-style mAP?**
   <details><summary>Answer</summary>No. The thresholds it averages over run from 0.50 to 0.95, and 0.14 is below all of them. Touching the object is not enough. (<a href="./what-computer-vision-does.md">Lesson 1</a>)</details>
3. **Engineering wants to double the input side from 224 to 448 pixels. What happens to the parameters and the compute of a convolution layer?**
   <details><summary>Answer</summary>The parameters stay the same, because the kernels are shared across positions. The compute rises about four times, because there are four times as many positions. (<a href="./how-a-convolution-sees.md">Lesson 2</a>)</details>
4. **Torchvision lists ResNet-50 at 4.089 "GFLOPS". TensorFlow lists MobileNetV3-Large at 217 million MACs. Can you divide one by the other?**
   <details><summary>Answer</summary>Not safely. For MobileNetV3-Large, Torchvision lists 0.217 "GFLOPS" and TensorFlow 217 million MACs, so the labels may not mean what you assume. Find out how each source counts, then measure latency on your own hardware. (<a href="./how-a-convolution-sees.md">Lesson 2</a>)</details>
5. **Your images are X-ray scans, unlike everyday photos. Features from the last layer of an ImageNet model stall. What should the team try?**
   <details><summary>Answer</summary>Features from an earlier layer, which hold more generic patterns such as edges. For a small and very different dataset, the CS231n notes suggest trying activations from earlier in the network. Compare both on a held-out set. (<a href="./from-edges-to-objects.md">Lesson 3</a>)</details>
6. **You have 800 labelled images in 3 classes that look like everyday photos. What do you try first?**
   <details><summary>Answer</summary>A frozen pre-trained backbone with a linear classifier on its features. With a small, similar dataset, fine-tuning risks overfitting, so fund it only if the baseline misses the bar. (<a href="./transfer-learning-and-labels.md">Lesson 4</a>)</details>
7. **Why can a ViT's cost rise more than a CNN's when you double the image side?**
   <details><summary>Answer</summary>The number of patches, and so of tokens, rises about four times. Attention scores every token against every token, so that part grows about sixteen times. A convolution layer grows only about four times. (<a href="./cnns-vs-vision-transformers.md">Lesson 5</a>)</details>
8. **A team wants to train a ViT from scratch on 3,000 photos for a phone app. What do you raise?**
   <details><summary>Answer</summary>The ViT paper says these models do not generalize well when trained on insufficient amounts of data, because they build in less about pictures than CNNs. Start from pre-trained weights, and compare against a small CNN such as MobileNetV3 on the target phone. (<a href="./cnns-vs-vision-transformers.md">Lesson 5</a>)</details>
9. **A zero-shot CLIP prototype reports 98% probability on a photo. Is it 98% likely to be right?**
   <details><summary>Answer</summary>Not necessarily. CLIP's code multiplies small similarity gaps by 100 before softmax, so it can look sure and be wrong. Measure accuracy on labelled photos of your own and set a review threshold. (<a href="./vision-foundation-models.md">Lesson 6</a>)</details>
10. **A PM wants a multimodal LLM to count cartons on a crowded pallet. What is your concern?**
    <details><summary>Answer</summary>Anthropic's documentation says Claude's counts can be approximate, especially with large numbers of small objects. Test on labelled pallet photos, and compare a detector before you rely on the number. (<a href="./vision-foundation-models.md">Lesson 6</a>)</details>
11. **Before shipping a feature built on a pre-trained vision model, what do you read?**
    <details><summary>Answer</summary>The licence for the exact weights, the access terms and the vendor's intended-use statement. Terms can differ inside one repository. The DINOv2 repository, for example, releases its main code and weights under Apache 2.0, but its XRay-DINO weights are under a non-commercial research licence and its Cell-DINO models are marked for research use only. (<a href="./vision-foundation-models.md">Lesson 6</a>)</details>
12. **After a camera upgrade, accuracy drops with no errors and normal latency. What do you check first?**
    <details><summary>Answer</summary>The preprocessing contract, meaning colour order, resize and crop, scaling, orientation and layout. Compare the model inputs from the new cameras with the training pipeline's, then look at brightness and blur statistics. (<a href="./shipping-vision-in-production.md">Lesson 7</a>)</details>
13. **In lesson 7's setup, a GPU takes 20 ms for a batch of 8 images (assumed) and each camera sends 10 frames a second. How many cameras can one GPU serve at most?**
    <details><summary>Answer</summary>It can run 1,000 ÷ 20 = 50 batches a second, which is 400 images, so at most 40 cameras. Plan below that ceiling and confirm with a load test. (<a href="./shipping-vision-in-production.md">Lesson 7</a>)</details>

## Sources

- Stanford CS231n, [*Convolutional Neural Networks (CNNs / ConvNets)*](https://cs231n.github.io/convolutional-networks/), section "Convolutional Layer": the AlexNet first-layer counts with and without parameter sharing (as of 2026-12-26).
- Kaiming He, Xiangyu Zhang, Shaoqing Ren and Jian Sun, [*Deep Residual Learning for Image Recognition*](https://arxiv.org/abs/1512.03385), abstract: residual learning; an ensemble took 1st place on the ILSVRC 2015 classification task (as of 2026-12-26).
- PyTorch torchvision, [`torchvision/models/resnet.py`](https://github.com/pytorch/vision/blob/main/torchvision/models/resnet.py): `out += identity` followed by a ReLU; `_ops` of 4.089 for ResNet-50 (as of 2026-12-26).
- PyTorch torchvision, [`mobilenetv3.py`](https://github.com/pytorch/vision/blob/main/torchvision/models/mobilenetv3.py) and [`docs/source/conf.py`](https://github.com/pytorch/vision/blob/main/docs/source/conf.py): `_ops` of 0.217 for MobileNetV3-Large, in a column named "GFLOPS" (as of 2026-12-26).
- Meta, [*SAM 3* README](https://github.com/facebookresearch/sam3/blob/main/README.md), section "Latest updates", and [*SAM 3.1* release notes](https://github.com/facebookresearch/sam3/blob/main/RELEASE_SAM3p1.md), dated 27 March 2026: "without sacrificing accuracy"; video benchmark scores including LVVIS 36.3 to 34.3 (as of 2026-12-26).
- Benjamin Recht and colleagues, [*Do ImageNet Classifiers Generalize to ImageNet?*](https://arxiv.org/abs/1902.10811), abstract: accuracy drops of 11% to 14% on the new ImageNet test sets (as of 2026-12-26).
- TensorFlow Models, [*MobileNet* README](https://github.com/tensorflow/models/blob/master/research/slim/nets/mobilenet/README.md): MobileNetV3-Large latency and accuracy, float and 8-bit, on a Pixel 1; 217 million MACs (undated page, read 2026-12-26).
- COCO API, [`PythonAPI/pycocotools/cocoeval.py`](https://github.com/cocodataset/cocoapi/blob/master/PythonAPI/pycocotools/cocoeval.py): IoU thresholds from .5 to 0.95 in steps of .05 (as of 2026-12-26).
- Stanford CS231n, [*Transfer Learning*](https://cs231n.github.io/transfer-learning/), section "Transfer Learning": the advice for small datasets, similar or very different (as of 2026-12-26).
- Alexey Dosovitskiy and colleagues, [*An Image is Worth 16x16 Words*](https://arxiv.org/abs/2010.11929), section 1 "Introduction": ViTs do not generalize well when trained on insufficient amounts of data (as of 2026-12-26).
- OpenAI, [*CLIP* README](https://github.com/openai/CLIP/blob/main/README.md), section "Zero-Shot Prediction": the factor of 100 before softmax (undated page, read 2026-12-26).
- Anthropic, [*Vision*](https://platform.claude.com/docs/en/build-with-claude/vision), section "Limitations": approximate counting (undated page, read 2026-12-26).
- Meta AI Research, [*DINOv2* repository README](https://github.com/facebookresearch/dinov2/blob/main/README.md), the "License", "XRay-DINO" and "DINOv2 for Biology" sections: Apache 2.0; the FAIR Noncommercial Research License for XRay-DINO weights; Cell-DINO "intended for research use only" (undated page, read 2026-12-26).
- The two illustrations are invented. The 800 images, 3,000 photos and lesson 7 latency are assumed.
