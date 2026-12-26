# Transfer learning and labels: start from someone else's model

*Part of [Convolutional networks for the product and technology leader](./README.md)*

*Last reviewed: 2026-10 · Volatility: medium*

<!-- voice: human -->

The estimate on your desk says the defect classifier needs a few months: collect a large image set, label it, train a network. Most of that plan assumes the model starts out knowing nothing. It doesn't have to, and the CS231n course notes say that in practice very few people train a whole convolutional network from scratch, because datasets big enough are relatively rare.

The route the same notes describe as common is **transfer learning**, where you take a network already trained on a large dataset such as ImageNet and reuse it for your task. You can use it as a **frozen feature extractor**, leaving its weights alone and training only a small classifier on top. Or you can **fine-tune** it, which means training some or all of its layers further on your own images. Which one to pick depends mainly on how many labelled images you have and how much they resemble the images it was trained on.

## Two questions, four cases

```mermaid
flowchart TB
  Q{"How many labelled images,<br/>and how similar to<br/>the pre-training data?"}
  Q -->|"small, similar"| A["Freeze the backbone<br/>train a linear classifier<br/>on its features"]
  Q -->|"large, similar"| B["Fine-tune<br/>through the whole network"]
  Q -->|"small, different"| C["Freeze, but take features<br/>from an earlier layer"]
  Q -->|"large, different"| D["Fine-tune everything<br/>still starting from<br/>pre-trained weights"]
```

The word **backbone** means the main body of the network, the part that turns an image into features, while the small final layer (the *head*) turns features into your answer. The CS231n notes offer rules of thumb for the four corners of this grid.

1. **Small and similar.** Fine-tuning risks overfitting, so train a linear classifier on the backbone's features.
2. **Large and similar.** You have enough data to fine-tune through the whole network with more confidence.
3. **Small and very different.** Train only a linear classifier, but it may work better on features from earlier in the network, since the top layers are tuned to the original data.
4. **Large and very different.** You could train from scratch, yet the notes say it is very often still better to start from pre-trained weights and fine-tune everything.

The grid has soft edges, because the notes give no number for "small" or "large". Your own test set is what tells you which corner you are in.

## What freezing and fine-tuning change

A classifier pre-trained on ImageNet ends with a layer that scores 1,000 classes. You remove it, and what remains turns each image into a list of numbers. If you **freeze** the backbone, you tell the library to compute no gradients for those weights and train only your new head on the lists. A single linear layer used this way is called a **linear probe**, and it is a cheap first test of whether someone else's features suit your task. Meta says of its DINOv2 models that their features can be used with classifiers "as simple as linear layers" and perform well across domains without fine-tuning. Test that claim on your own images before you rely on it.

Fine-tuning lets the backbone itself move. You can unfreeze all of it, or keep the early layers fixed (they hold the generic edge and colour detectors) and train the later ones. The CS231n notes also advise a smaller learning rate for the pre-trained weights than for the new head, so that training doesn't quickly distort what the backbone already knows.

Neither route changes what makes a set of labels good. You still need labels that are correct, enough examples of each class, and a test set the model never trains on. [Data: features, labels, splits and leakage](../machine-learning/data-features-labels-and-leakage.md) covers splits in general. Images add one trap of their own, which is that several near-identical photos of one item must all land on the same side of the split.

## Worked example: the defect classifier

*This example is invented. The photo counts, the classes and the split are assumed. The parameter count for ResNet-50 is Torchvision's, and `cnns/code/lesson4_transfer.py` does the arithmetic.*

A factory wants to sort photos of parts into four classes: good, scratched, dented and discoloured. It has 1,200 labelled photos, 300 per class. They are close-ups of metal, which look little like ImageNet's photos, so this is the third corner of the grid: small and different.

Start by counting what each option would train. Torchvision lists ResNet-50 at 25,557,032 parameters. Its last layer maps 2,048 features to 1,000 classes, which is 2,048 × 1,000 + 1,000 = 2,049,000 parameters, so the rest comes to 23,508,032. A new four-class head adds 2,048 × 4 + 4 = 8,196.

| Option | Parameters trained | Share of the new model |
| --- | --- | --- |
| Frozen backbone, new head | 8,196 | 0.035% |
| Fine-tune everything | 23,516,228 | 100% |

With 1,200 photos, the team trains the 8,196 first. It runs two probes, one on the final features and one on features from an earlier stage, as [lesson 3](./from-edges-to-objects.md) suggests. It compares them on a validation set made of photos taken on different days from the training photos, and keeps a separate test set for one last check. If the better probe meets the bar, the team ships it. If it doesn't, the choice is between labelling more photos and fine-tuning the later layers with a small learning rate, and the cheaper one goes first.

Now look at how much the test set can tell you. With 20% of each class held out for testing, each class has 60 test photos. A single mistake moves that class's recall (the share of its real cases the model catches) by 1 ÷ 60, about 1.7 points. A gap of a point or two between two models can then come down to a single photo. If missing a dent is the expensive error, the next labelling money should probably buy more dented parts before it buys a bigger model.

## What each choice costs you

A frozen backbone is cheap to train and has little room to memorise your photos, but it can only be as good as what it already sees. Fine-tuning can adapt to your images, and in return it takes more compute and care and can overfit a small set. Features from an earlier layer are more generic, which helps when your images look unusual, though they leave your head more work to do. And sharing one frozen backbone across several product features can save serving cost, at the price that all of them now depend on its blind spots.

## Where it goes wrong

- **A big fine-tune on a small set.** The model memorises the training photos and does worse on new ones.
- **Leakage across the split.** Five photos of the same part sit partly in training and partly in test, and the score comes out higher than it deserves.
- **A high learning rate on pre-trained weights.** The useful features get distorted early in training.
- **Different preprocessing.** Pre-trained weights come with a particular resize and colour scaling, and feeding them something else can lower accuracy without raising any error. [Shipping vision in production](./shipping-vision-in-production.md) covers this.
- **A licence nobody read.** The DINOv2 repository releases its main code and weights under Apache 2.0, but its XRay-DINO and Cell-DINO weights are under the FAIR Noncommercial Research License (as of 2026-12-26). Check the terms of the exact weights you plan to use, and see [Vision foundation models](./vision-foundation-models.md).

## Run it yourself

This sketch freezes a ResNet-50 and gives it a four-class head in PyTorch. It needs PyTorch and Torchvision installed, and it isn't run by this module's tests.

```python
from torchvision.models import resnet50, ResNet50_Weights
import torch.nn as nn

weights = ResNet50_Weights.IMAGENET1K_V2
model = resnet50(weights=weights)
for p in model.parameters():
    p.requires_grad = False          # freeze: no gradients for the backbone
model.fc = nn.Linear(2048, 4)        # new head; its weights train by default
model.eval()                         # stop batch-norm layers updating their running statistics
preprocess = weights.transforms()    # the preprocessing these weights expect
```

The `eval()` line matters. ResNet contains batch-normalisation layers, which by default keep updating running averages during training even when their weights are frozen, so keep the model in evaluation mode while you train the head. To fine-tune later layers instead, unfreeze `model.layer4` and give it a smaller learning rate than `model.fc`. The parameter and test-set arithmetic from the worked example runs without any install, with `python3 cnns/code/lesson4_transfer.py`.

## What to do next

- [ ] Get a frozen-backbone score before anyone proposes fine-tuning.
- [ ] Say which corner of the grid you are in, and why.
- [ ] For unusual-looking images, try features from an earlier layer too.
- [ ] Count the test images in your rarest class, and work out what one mistake is worth.
- [ ] Keep near-duplicate photos on one side of the split.
- [ ] Use the preprocessing that ships with the weights, and check their licence.

Then ask your engineering team: what did a frozen backbone with a simple classifier score on our test set before we decided to fine-tune?

## Related lessons

- [From edges to objects](./from-edges-to-objects.md): why early features transfer and late ones are specific.
- [Vision foundation models](./vision-foundation-models.md): large pre-trained backbones and their licences.
- [Automatic differentiation](../tensors/automatic-differentiation.md): what it means to cut the gradient on purpose.
- [Generalization: overfitting and the bias–variance tradeoff](../machine-learning/generalization-overfitting-and-bias-variance.md): why a small set overfits a big model.
- [Prompting vs. RAG vs. fine-tuning](../llms/prompting-vs-rag-vs-finetuning.md): the same cheapest-step-first habit for language models.

## Sources

- Stanford CS231n, [*Transfer Learning*](https://cs231n.github.io/transfer-learning/), section "Transfer Learning": few people train from scratch. The fixed-feature-extractor and fine-tuning strategies, and the four scenarios by dataset size and similarity. Early features generic and later ones specific, and a smaller learning rate for fine-tuned weights (as of 2026-12-26).
- Meta AI Research, [*DINOv2* repository README](https://github.com/facebookresearch/dinov2/blob/main/README.md), the introduction and the "License", "XRay-DINO" and "Cell-DINO" sections: features usable "with classifiers as simple as linear layers" that "perform well across domains without any requirement for fine-tuning". Code and model weights are under Apache 2.0, and XRay-DINO and Cell-DINO weights under the FAIR Noncommercial Research License (as of 2026-12-26).
- PyTorch torchvision, [`torchvision/models/resnet.py`](https://github.com/pytorch/vision/blob/main/torchvision/models/resnet.py): `ResNet50_Weights.IMAGENET1K_V2` with `num_params` 25,557,032; the final layer `fc` with `512 * block.expansion` inputs and `expansion = 4`; batch normalisation as the default `norm_layer` (as of 2026-12-26).
- PyTorch torchvision, [`torchvision/models/_api.py`](https://github.com/pytorch/vision/blob/main/torchvision/models/_api.py): each weights entry carries its own `transforms` (as of 2026-12-26).
- PyTorch, [`torch/nn/modules/batchnorm.py`](https://github.com/pytorch/pytorch/blob/main/torch/nn/modules/batchnorm.py), `BatchNorm2d` docstring: by default the layer keeps running estimates of mean and variance during training and uses them in evaluation (as of 2026-12-26).
- The factory, its photo counts, classes and split are invented. The arithmetic is checked in `cnns/code/lesson4_transfer.py`.
