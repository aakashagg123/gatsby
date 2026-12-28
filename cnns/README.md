# Convolutional networks for the product and technology leader

*Part of [ML foundations](../MACHINE_LEARNING_ROADMAP.md), with [machine learning](../machine-learning/README.md), [Tensors](../tensors/README.md) and [transformers](../transformers/README.md). This is the third of the four.*

<!-- voice: human -->

Someone on your team wants the app to check shelf photos, and the meeting moves quickly to model names. Before it does, there are plainer questions that only the person who owns the product can settle. Should the model return one label, a box around each item, or a mark on every pixel? How sharp does the photo need to be, and what will that sharpness cost on each request? Do you pay people to label thousands of images, or start from a model someone else trained? And when accuracy drops the week the stores get new cameras, where do you look first?

Computer vision is the part of AI that reads images, and one of its core tools is the **convolutional neural network (CNN)**. A CNN is a network that slides small grids of learned numbers across a picture. The course notes for Stanford's CS231n credit AlexNet, entered in the 2012 ImageNet challenge, as the first work that popularized these networks in computer vision. Vision transformers and large pre-trained "foundation" models now sit beside them, and this module covers all three.

You won't need the mathematics to make the decisions above. You do need a clear picture of what one convolution does and what stacking many of them buys. You also need to know how a model trained on other people's images gets reused, and how vision features break once real cameras are involved. Each lesson is written for the person who decides, and lessons 1 to 5 also come with code for the engineer who builds. That code runs on the Python standard library and ends in `assert` lines, so the numbers it computes are checked.

This module leaves some things to its neighbours. Tensors, shapes, matrix multiplication and automatic differentiation belong to the [Tensors module](../tensors/README.md), and attention is explained in [the attention section of *What an LLM actually is*](../llms/what-is-an-llm.md#inside-the-model-attention). Making images, as opposed to reading them, is covered in [The modalities](../generative-ai/the-modalities.md).

## Where the depth lives

Each lesson here summarizes some ideas and points to the lesson that covers them properly.

| If you want the full depth on | Read |
| --- | --- |
| How an image batch is stored: shape, channel order, bytes | [What a tensor is](../tensors/what-a-tensor-is.md) |
| Why a convolution becomes a matrix multiplication, and how to count its cost | [Matrix multiplication](../tensors/matrix-multiplication.md) |
| Memory for training and the number formats a model can use | [Batching, memory and precision](../tensors/batching-memory-and-precision.md) |
| How the kernels' weights get their gradients, and what freezing a layer means | [Automatic differentiation](../tensors/automatic-differentiation.md) |
| How attention works, and why its cost grows with the square of the length | [Inside the model: attention](../llms/what-is-an-llm.md#inside-the-model-attention) |
| Labels, splits and leakage for any model | [Data: features, labels, splits and leakage](../machine-learning/data-features-labels-and-leakage.md) |
| Precision, recall and thresholds for any classifier | [Measuring a model](../machine-learning/measuring-a-model.md) |
| Training-serving skew, drift and monitoring for any model | [ML in production](../machine-learning/ml-in-production.md) |
| Lower-precision formats for serving | [Quantization formats](../content/01-inference-internals/quantization-formats.md) |
| Searching by vector similarity | [Embeddings and semantic search](../rag-vector-databases/embeddings-and-semantic-search.md) |

## The knowledge graph

```mermaid
flowchart TB
  subgraph FRAME["FRAME IT: lesson 1"]
    J["What computer vision does<br/>classify · detect · segment · embed"]
  end
  subgraph SEE["SEE IT: lessons 2-3"]
    C["How a convolution sees<br/>kernel · stride · sharing"]
    D["From edges to objects<br/>receptive field · depth · residuals"]
  end
  subgraph REUSE["REUSE IT: lessons 4-6"]
    T["Transfer learning and labels<br/>freeze · fine-tune · probe"]
    V["CNNs vs. vision transformers<br/>patches · backbones · cost"]
    F["Vision foundation models<br/>CLIP · DINO · SAM · licences"]
  end
  subgraph SHIP["SHIP IT: lesson 7"]
    P["Shipping vision in production<br/>preprocessing · hardware · shift"]
  end
  J --> C --> D --> T
  D --> V
  T --> F
  V --> F
  F --> P
  C -. "resolution sets cost" .-> P
```

The path runs from a product question to a feature in production. You first **frame** the question as one of four vision jobs, then learn how a network **sees**, starting with one small grid and building up to many layers. After that you **reuse** someone else's model, which means picking a way to adapt it and a family to take it from. Finally you **ship** it, where preprocessing, hardware and changing images decide whether it keeps working.

## The lessons

1. [What computer vision does: the four jobs](./what-computer-vision-does.md): classification, detection, segmentation and embeddings, and what each costs to label and measure.
2. [How a convolution sees: one small grid, used everywhere](./how-a-convolution-sees.md): kernels, stride, padding, weight sharing, and why resolution sets the cost.
3. [From edges to objects: what depth buys](./from-edges-to-objects.md): receptive fields, what layers learn, residual connections, and which layer to reuse.
4. [Transfer learning and labels: start from someone else's model](./transfer-learning-and-labels.md): frozen features, fine-tuning, linear probes and the labelling budget.
5. [CNNs vs. vision transformers: picking a backbone](./cnns-vs-vision-transformers.md): patches as tokens, built-in assumptions, and a backbone table.
6. [Vision foundation models: CLIP, DINO and SAM](./vision-foundation-models.md): zero-shot classification, reusable pre-trained features, promptable segmentation, images in a multimodal LLM, and licences.
7. [Shipping vision in production](./shipping-vision-in-production.md): the preprocessing contract, hardware sizing and image shift.

Then come the [recap and real-world examples](./recap.md), with a self-test.

## Run the code

The examples live in `cnns/code/`, one file each for lessons 1 to 5, and one command runs them all.

```bash
python3 cnns/code/test_examples.py
```

## Sources

- Stanford CS231n, [*Convolutional Neural Networks (CNNs / ConvNets)*](https://cs231n.github.io/convolutional-networks/), section "Case studies": AlexNet as "the first work that popularized Convolutional Networks in Computer Vision", submitted to the ImageNet ILSVRC challenge in 2012 (as of 2026-12-26).
