# What computer vision does: the four jobs

*Part of [Convolutional networks for the product and technology leader](./README.md)*

*Last reviewed: 2026-10 · Volatility: medium*

<!-- voice: human -->

A retailer asks for a system that "detects empty shelves", and the word *detects* quietly settles the design. An engineer hears object detection. The plan now includes drawing a box around every product in thousands of photos, and the labelling budget is gone before anyone has checked whether the store manager needs boxes at all. The manager may only want to know which shelf to walk to.

Computer vision turns pixels into a decision, and you can sort many product requests into one of four questions about an image. What is in it is **classification**. Where each thing is gets answered by **detection**, which draws a box around every object. Which pixels belong to what is **segmentation**, which assigns every pixel. And what the image resembles is an **embedding**, a list of numbers you can search and compare. Choosing among these is a product decision, because it sets what your labellers do all day, which score decides launch and how long each image takes to process.

## Four questions, four outputs

```mermaid
flowchart LR
  IMG["An image"] --> C["Classification<br/>what is in it?<br/>one label"]
  IMG --> D["Detection<br/>where is each thing?<br/>boxes + labels"]
  IMG --> S["Segmentation<br/>which pixels?<br/>a mask"]
  IMG --> E["Embedding<br/>what is it like?<br/>a vector to compare"]
```

It helps to read the first three as a ladder of detail, where each step tells you more about the image and asks more of the person labelling it. The embedding sits off to one side, because it produces a description you compare rather than an answer you read. The ladder is a simplification, since real products often chain two jobs together and some models return several outputs at once.

This lesson doesn't explain how a picture becomes numbers. [What a tensor is](../tensors/what-a-tensor-is.md) covers that, including why a batch of images has the shape (batch, channels, height, width).

## What each job hands back

A **classifier** returns a score for each class it knows, and the highest score wins. One trained on ImageNet, a public dataset of about 1.2 million images, chooses among 1,000 classes, while a product classifier might need only three: shelf full, partly empty or empty. You judge it with precision and recall for each class, and [Measuring a model](../machine-learning/measuring-a-model.md) shows how to set a threshold from what each kind of error costs you.

A **detector** returns a list of boxes. In Torchvision, the vision library that ships alongside PyTorch, each detected object comes with a box written as `[x1, y1, x2, y2]` (two opposite corners), a label and a score. A predicted box rarely lands exactly on the true one, so it's scored by **intersection over union (IoU)**, the area the two boxes share divided by the area they cover together. A prediction counts as correct when its IoU reaches a threshold you choose. The summary number you'll see in model tables is **mean average precision (mAP)**, and the evaluation code for the Common Objects in Context (COCO) benchmark averages it over ten IoU thresholds, from 0.50 to 0.95 in steps of 0.05. Model tables label that version "mAP 50-95".

A **segmentation** model returns masks. *Semantic* segmentation gives every pixel a class, such as road or sky, and *instance* segmentation also keeps separate objects apart, so two cars get two masks. Torchvision's Mask R-CNN returns one mask for each detected object as values between 0 and 1, which you turn into a yes-or-no mask with a cutoff, generally 0.5 according to its documentation.

An **embedding** is a vector. The layer just before a ResNet-50's classifier, for instance, holds 2,048 numbers for each image, and images that look alike to the model should end up with nearby vectors. That lets you find look-alike products or near-duplicate uploads, and the search side works as it does for text in [Embeddings and semantic search](../rag-vector-databases/embeddings-and-semantic-search.md). You need no labels to produce the vectors, though you still need some labelled pairs to find out whether "nearby" means what your users mean by "similar". [Vision foundation models](./vision-foundation-models.md) covers models that produce useful vectors without training on your data.

## Worked example: the shelf monitor

*This example is invented. The image count, the labelling times and the hourly rate are assumed, not measured.*

Our retailer has 5,000 shelf photos to label, and three ways to frame the job. Assume about 10 products in each photo, about 7 seconds to draw a box, about 30 seconds to trace a mask, and labellers paid $30 an hour.

| Framing | What a labeller does | Time per image | Hours for 5,000 images | Labelling cost |
| --- | --- | --- | --- | --- |
| Classification | Picks one of three labels | 3 seconds | 4.2 | $125 |
| Detection | Draws 10 boxes | 70 seconds | 97.2 | $2,917 |
| Segmentation | Traces 10 masks | 300 seconds | 416.7 | $12,500 |

Each row is seconds per image times 5,000, divided by 3,600 to get hours, then multiplied by $30. On these assumptions masks cost 100 times as much as labels, and you pay again each time the photos change enough to need relabelling.

Now put the product question next to the table. "Does this shelf need restocking?" is answered by classification. "Which product has run out?" needs detection, and "how much of the shelf is bare?" needs segmentation. If the manager only asked the first, the team can label in an afternoon, ship, and move up the ladder when somebody needs the extra detail. What you give up is that classification labels won't give you boxes later. So if the second question is clearly coming next quarter, it may be cheaper to box from the start.

Scoring has its own trap. Say two boxes, each 10 by 10 pixels, share only a 5 by 5 corner. The shared area is 25, and the two together cover 100 + 100 − 25 = 175. The IoU is 25 ÷ 175, or 0.143, so at a threshold of 0.5 this is a miss even though the prediction touches the object. In the other direction, a box twice as tall as the object, containing all of it, scores exactly 0.5 and counts as a hit at that threshold. If your product measures things from boxes, a threshold of 0.5 is probably too forgiving.

## What the extra detail costs at run time

Detail tends to cost compute as well as labels, and one vendor's table shows the direction. Ultralytics reports these latencies for the smallest models in its YOLO26 family on a central processing unit (CPU), the ordinary processor in a computer (as of 2026-12-26).

| Model | Job | Input size in pixels | CPU latency per image |
| --- | --- | --- | --- |
| YOLO26n-cls | Classification | 224 | 0.53 ms |
| YOLO26n | Detection | 640 | 5.49 ms |
| YOLO26n-seg | Instance segmentation | 640 | 8.92 ms |

The conditions matter. Ultralytics timed single images on 8 cores of an EPYC 9655 server processor, using Open Neural Network Exchange (ONNX) Runtime 1.32 at full 32-bit precision. It also left out preprocessing and external postprocessing. Your hardware will give different numbers, and part of the gap between the first row and the others is simply the larger input.

If a table like this tempts you towards a particular library, read the licence in the same sitting. Ultralytics offers its code under the GNU Affero General Public License (AGPL-3.0), an open-source licence with obligations to share source, or under a paid Enterprise License. Its licensing page states that using its code or models, including ones you train yourself, means either open-sourcing your whole project under AGPL-3.0 or buying the Enterprise License. That is the vendor's reading of its own terms, so get your lawyer's before you build on it.

## Where it goes wrong

- **Too much detail.** The team builds detection when the product needed a label, and the labelling money runs out first.
- **Too little detail.** A classifier says "damaged", the repair crew needs to know where, and somebody ends up searching by eye.
- **A score that flatters.** If 95 of 100 shelves in the test set are full, a model that always says "full" is 95% accurate and finds no empty shelf at all.
- **A forgiving threshold.** Boxes pass at IoU 0.5 in the report and are still too loose to count or measure with.
- **Labellers who disagree.** Two people draw different boxes for the same item and the model learns their disagreement. Have both label the same sample before you scale up.

## Run it yourself

The code in `cnns/code/lesson1_framing.py` recomputes the labelling table, both box scores and the 95% trap. This function is the whole of IoU.

```python
def iou(a, b):
    """Boxes are [x1, y1, x2, y2]. Overlap divided by the area the two cover together."""
    w = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    h = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = w * h
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union
```

## What to do next

- [ ] Write the product question in one sentence before anyone names a job or a model.
- [ ] Pick the least detailed output that answers it, and note which later question would force a move up.
- [ ] Time a real labeller on 50 of your own images, then price the full set.
- [ ] Name the launch score, and check what a model that always guesses the common case would get.
- [ ] For detection, set the IoU threshold from what your product does with the box.

Then ask your engineering team: what is the simplest output that answers our question, and what would it cost us to label 5,000 images for it?

## Related lessons

- [How a convolution sees](./how-a-convolution-sees.md): how a network gets from pixels towards these outputs.
- [What a tensor is](../tensors/what-a-tensor-is.md): the shape and size of an image batch.
- [Measuring a model](../machine-learning/measuring-a-model.md): precision, recall and thresholds for any classifier.
- [Data: features, labels, splits and leakage](../machine-learning/data-features-labels-and-leakage.md): labels and honest test sets.
- [The modalities](../generative-ai/the-modalities.md): making images rather than reading them.

## Sources

- Stanford CS231n, [*Transfer Learning*](https://cs231n.github.io/transfer-learning/), section "Transfer Learning": ImageNet "contains 1.2 million images with 1000 categories" (as of 2026-12-26).
- PyTorch torchvision, [`torchvision/models/detection/faster_rcnn.py`](https://github.com/pytorch/vision/blob/main/torchvision/models/detection/faster_rcnn.py), model docstring: predictions as `boxes` in `[x1, y1, x2, y2]` format, with `labels` and `scores` (as of 2026-12-26).
- PyTorch torchvision, [`torchvision/models/detection/mask_rcnn.py`](https://github.com/pytorch/vision/blob/main/torchvision/models/detection/mask_rcnn.py), model docstring: one predicted mask per instance, in the 0-1 range, thresholded "generally with a value of 0.5" (as of 2026-12-26).
- COCO API, [`PythonAPI/pycocotools/cocoeval.py`](https://github.com/cocodataset/cocoapi/blob/master/PythonAPI/pycocotools/cocoeval.py): IoU thresholds from .5 to 0.95 in steps of .05, and a match requires an IoU no lower than the threshold (as of 2026-12-26).
- PyTorch torchvision, [`torchvision/models/resnet.py`](https://github.com/pytorch/vision/blob/main/torchvision/models/resnet.py): the final layer is `nn.Linear(512 * block.expansion, num_classes)`, with `expansion = 4` in the block ResNet-50 uses, so 2,048 inputs (as of 2026-12-26).
- Ultralytics, [README](https://github.com/ultralytics/ultralytics/blob/main/README.md), sections "Models" and "License": CPU latencies of 0.53 ms (YOLO26n-cls, 224 pixels), 5.49 ms (YOLO26n, 640) and 8.92 ms (YOLO26n-seg, 640). Timing was on 8 EPYC 9655 cores with ONNX Runtime 1.32 FP32, "excluding preprocessing and external postprocessing such as NMS" (non-maximum suppression). The licence section gives AGPL-3.0 and Enterprise License options (as of 2026-12-26).
- Ultralytics, [*Ultralytics License*](https://www.ultralytics.com/license), frequently asked questions: the vendor's statement that users of its code, models or trained models must open-source the entire project under AGPL-3.0 or obtain an Enterprise License (as of 2026-12-26).
- The shelf example, its labelling times and its hourly rate are invented, and the arithmetic is checked in `cnns/code/lesson1_framing.py`.
