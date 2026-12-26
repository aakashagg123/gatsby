# Shipping vision in production

*Part of [Convolutional networks for the product and technology leader](./README.md)*

*Last reviewed: 2026-10 · Volatility: medium*

<!-- voice: human -->

The warehouse gets new cameras on a Friday, and by the next week the damage detector is missing dents it used to catch. Latency looks normal and nothing has thrown an error. Where would you look first? With a vision feature it pays to look at what happens to the picture before the model ever sees it, and at what has changed in front of the lens.

The general machinery of running models, including drift and monitors, is in [ML in production](../machine-learning/ml-in-production.md). This lesson covers the parts that are particular to images, which are the recipe for preparing a picture, the cost of pixels and frames, and the ways real pictures differ from your test set.

## The journey of one image

```mermaid
flowchart LR
  CAM["Camera or upload<br/>sensor · compression ·<br/>orientation"] --> PRE["Preprocessing<br/>resize · crop · colour order ·<br/>normalise"]
  PRE --> MOD["Model<br/>batch · precision ·<br/>hardware"]
  MOD --> POST["Decision<br/>threshold · human review"]
  POST --> MON["Monitor<br/>image stats · scores ·<br/>outcomes"]
  MON -.->|"new labels"| MOD
```

Think of a blood sample on its way to a lab machine. If it's stored or prepared differently from the samples the machine was calibrated on, a perfect machine reports the wrong number. The picture breaks in one place, because a lab can reject a spoiled sample, while a plain classifier returns scores for whatever array of numbers you hand it.

## The recipe belongs to the weights

Pre-trained weights expect their input prepared in a particular way, and this lesson calls that recipe the **preprocessing contract**. Torchvision, the vision library that ships alongside PyTorch, puts it plainly in its documentation. There is no standard way to do it, it can vary across families, variants "or even weight versions", and getting it wrong "may lead to decreased accuracy or incorrect outputs".

Its newer ResNet-50 weights, for instance, resize the shorter side of a photo to 232 pixels, cut out the central 224 by 224 and scale pixel values into the range 0 to 1. Then they **normalise** each colour channel (subtract a fixed mean and divide by a fixed spread). The older weights for the same network resize to 256 instead. ConvNeXt-Tiny's use 236, and EfficientNet-B0's use 256 with a different resampling method. DINOv3's satellite-trained weights even expect different means and spreads from its web-trained ones.

Here are the places where serving code tends to have room to differ from training.

- **Colour order.** OpenCV's `imread` hands back blue, green, red by default, while Torchvision's `pil_loader` converts image files to red, green, blue. A swapped image has the same shape, so a shape check won't catch it.
- **Resize and crop.** Squashing the whole photo into a square is not the same as resizing and then cropping, and objects change shape.
- **Scaling.** Values from 0 to 255 go in where 0 to 1 was expected, or the means are the wrong ones.
- **Layout.** Channels come first or last, which [What a tensor is](../tensors/what-a-tensor-is.md) explains.
- **Orientation.** Phone and camera files can carry an EXIF tag (metadata stored in the photo) that says which way is up. OpenCV's `imread` applies it unless you tell it not to, and Pillow offers `exif_transpose` to apply it. Two code paths that handle it differently will disagree on a rotated photo.

Each of these is a case of **training-serving skew**, where the live system prepares data differently from the training system. The useful move is to write the contract down per set of weights and test it, so that a change of model or camera code can't slip past. Some models also require one input size. Torchvision's ViT asserts it. A CNN can run at other sizes when its strides fit, but then you are relying on an accuracy nobody measured.

## Pixels, frames and hardware

For the convolution layers, doubling the side of the input costs about four times the compute, as [How a convolution sees](./how-a-convolution-sees.md) shows. Video multiplies that again by frames per second and number of cameras. So a resolution request is a capacity request, even when nobody calls it that.

The hardware then limits which model you can run. TensorFlow's MobileNet page lists MobileNetV3-Large on a Pixel 1 phone at 51.2 ms per image in ordinary 32-bit form and 44 ms in 8-bit form, with ImageNet top-1 accuracy of 75.2% and 73.9%. So on that phone the 8-bit version saves 7.2 ms and gives up 1.3 points. Whether that trade is good depends on your images, and [Quantization formats](../content/01-inference-internals/quantization-formats.md) covers the idea in depth.

## Real pictures drift away from your test set

Photos get blurred, darkened, compressed and partly blocked. A research benchmark called ImageNet-C measures this by applying 15 kinds of corruption, each at five strengths, to ImageNet's validation images. Another set, ImageNet-A, collects unmodified natural images that make model accuracy "substantially degrade". And when researchers built a fresh ImageNet test set as close to the original recipe as they could, the models they evaluated lost 11% to 14% in accuracy on it.

The same idea is cheap to apply to your own product. Make blurred, dark and compressed copies of your test photos and score those too. In production, track simple image statistics such as brightness, blur and size, and feed them into the monitors you already have, because a camera change can show up there before anyone has labelled a single new image.

## Worked example: eight cameras on a loading dock

*This example is invented. The camera count, frame rate, batch size, latency and utilisation target are assumed. The arithmetic is shown.*

A warehouse runs damage detection on 8 cameras at 10 frames per second each, which is 8 × 10 = **80 images per second**. The service takes one frame from each camera into a batch of 8, so it runs 80 ÷ 8 = 10 batches per second.

Suppose a load test on the chosen GPU (graphics processor) measures 20 ms per batch. Ten batches then keep it busy for 200 ms of every second, or about **20%**. At most it could run 1,000 ÷ 20 = 50 batches a second, which is 400 images, or **40 cameras**. That is a ceiling, since work starts to queue before a processor is fully busy. If the team plans to stay at half busy or less, the figure is 20 cameras.

Now the team asks to double the input side so that small dents show up. As a first estimate, compute per image rises about four times, and if latency rises in step, a batch takes 80 ms. The ceiling drops to 1,000 ÷ 80 = 12.5 batches a second, which is 100 images or **10 cameras**, and today's 8 cameras would keep the GPU 80% busy. Time doesn't always scale with arithmetic ([Matrix multiplication](../tensors/matrix-multiplication.md)), so they rerun the load test before agreeing.

Then comes the check that would have saved that Friday. Before launch, the team pushes 200 test images (assumed) through both the training pipeline and the serving pipeline and compares the model inputs value by value. They differ, because the new cameras' frames arrive as blue, green, red. The fix is a line of code, and without the comparison the dashboard would have gone on showing normal latency and no errors.

## What each choice gives up

- **On the device or in the cloud.** A model on the device keeps the image local and needs no network, but it has to be small and you have to get updates out to every device. A cloud model can be larger and easier to change, at the price of network delay, bandwidth and a serving bill.
- **More resolution.** You find smaller defects and pay for it on every image. Cropping to the region you care about can be a cheaper way to put more pixels on the object.
- **Fewer frames.** Sampling 2 frames a second instead of 10 cuts load five times, and you might miss something brief.
- **Lower precision.** Faster and smaller, sometimes a little less accurate, so test it.
- **Human review.** Sending uncertain images to a person catches errors and costs labour, though it also gives you labels for the next training run.

## Where it goes wrong

- **Silent preprocessing skew.** Colour order, resize, scaling or orientation differ between training and serving, and accuracy falls quietly.
- **A camera or firmware update.** Colour, exposure or compression changes under you.
- **Night, rain and glare.** The test set was shot in daylight.
- **Resolution raised without a load test.** Latency targets break at peak.
- **Labels only for flagged images.** The model is never checked on the images it was sure about.
- **New weights, old contract.** The model is swapped and the serving code keeps the previous resize.

## Run it yourself

This sketch writes a contract as data and fails a test when two pipelines disagree. It uses only the standard library and isn't part of the module's code files.

```python
CONTRACT = {                       # torchvision ResNet50_Weights.IMAGENET1K_V2
    "resize": 232, "crop": 224, "channel_order": "RGB",
    "scale": 1 / 255, "mean": (0.485, 0.456, 0.406), "std": (0.229, 0.224, 0.225),
}

def normalise(pixel, c=CONTRACT):
    """One pixel, values 0-255 -> the three numbers the model receives."""
    return tuple((v * c["scale"] - m) / s for v, m, s in zip(pixel, c["mean"], c["std"]))

def check_same_inputs(train_inputs, serve_inputs, tol=1e-4):
    worst = max(abs(a - b) for a, b in zip(train_inputs, serve_inputs))
    assert worst < tol, f"serving preprocessing differs from training by {worst:.4f}"

red = (255, 0, 0)
check_same_inputs(normalise(red), normalise(red))
try:
    check_same_inputs(normalise(red), normalise(red[::-1]))   # serving swapped the channels
except AssertionError as e:
    print(e)
else:
    raise SystemExit("the swap went unnoticed")

def cameras_supported(batch_ms, batch_size=8, fps=10):
    return (1000 / batch_ms) * batch_size / fps

assert (cameras_supported(20), cameras_supported(80)) == (40, 10)
```

In Torchvision you can take the transform from the weights instead of typing it, with `ResNet50_Weights.IMAGENET1K_V2.transforms()`. Note that it resizes and crops as well, which the per-pixel sketch above leaves out.

## What to do next

- [ ] Write the preprocessing contract down for the exact weights you serve.
- [ ] Add a test that fails when serving inputs differ from training inputs.
- [ ] Decide explicitly how colour order, orientation and layout are handled.
- [ ] Score blurred, dark and compressed copies of your test images.
- [ ] Size hardware from cameras, frame rate and a measured load test, and rerun it after any change.
- [ ] Send low-confidence images to a person, and audit a sample of the confident ones too.

Then ask your engineering team: which test fails if serving prepares images differently from training, and what does our model score on blurred, dark and compressed copies of our test set?

## Related lessons

- [ML in production](../machine-learning/ml-in-production.md): skew, drift, monitors and retraining for any model.
- [How a convolution sees](./how-a-convolution-sees.md): why resolution sets the cost.
- [Batching, memory and precision](../tensors/batching-memory-and-precision.md): memory and number formats.
- [Matrix multiplication](../tensors/matrix-multiplication.md): why batching pays, and why arithmetic is not time.
- [Quantization formats](../content/01-inference-internals/quantization-formats.md): lower precision for serving.
- [Cost optimization](../cost-optimization/README.md): what serving costs over a model's life.

## Sources

- PyTorch torchvision, [`docs/source/models.rst`](https://github.com/pytorch/vision/blob/main/docs/source/models.rst), the section on initialising pre-trained models: no standard way to preprocess, variation across weight versions, "may lead to decreased accuracy or incorrect outputs", transforms bundled with each weight (as of 2026-12-26).
- PyTorch torchvision, [`torchvision/transforms/_presets.py`](https://github.com/pytorch/vision/blob/main/torchvision/transforms/_presets.py) and [`functional.py`](https://github.com/pytorch/vision/blob/main/torchvision/transforms/functional.py): `ImageClassification` resizes, centre-crops, rescales and normalises, with `resize_size` defaulting to 256 and default mean and std; an integer size sets the shorter edge (as of 2026-12-26).
- PyTorch torchvision, [`resnet.py`, `convnext.py`, `efficientnet.py` and `vision_transformer.py`](https://github.com/pytorch/vision/tree/main/torchvision/models): ResNet-50 V2 `resize_size=232` and V1 with the default; ConvNeXt-Tiny 236; EfficientNet-B0 256 with bicubic interpolation; the ViT input-size assertions (as of 2026-12-26).
- PyTorch torchvision, [`torchvision/datasets/folder.py`](https://github.com/pytorch/vision/blob/main/torchvision/datasets/folder.py), `pil_loader`: `img.convert("RGB")` (as of 2026-12-26).
- Meta AI Research, [*DINOv3* README](https://github.com/facebookresearch/dinov3/blob/main/README.md), section "Image transforms": different mean and std for the web-trained and satellite-trained weights (undated page, read 2026-12-26).
- OpenCV, [`imgcodecs.hpp`](https://github.com/opencv/opencv/blob/4.x/modules/imgcodecs/include/opencv2/imgcodecs.hpp), `ImreadModes` and the `imread` documentation: the default `IMREAD_COLOR_BGR`; EXIF orientation is applied unless flags say to ignore it (as of 2026-12-26).
- Pillow, [`src/PIL/ImageOps.py`](https://github.com/python-pillow/Pillow/blob/main/src/PIL/ImageOps.py), `exif_transpose`: transposes an image with an EXIF Orientation tag other than 1 (as of 2026-12-26).
- TensorFlow Models, [*MobileNet* README](https://github.com/tensorflow/models/blob/master/research/slim/nets/mobilenet/README.md), "Mobilenet V3 Imagenet Checkpoints": Large model on a Pixel 1 large core, 51.2 ms float and 44 ms 8-bit, top-1 75.2% and 73.9% (undated page, read 2026-12-26).
- Dan Hendrycks and Thomas Dietterich, [*Benchmarking Neural Network Robustness to Common Corruptions and Perturbations*](https://arxiv.org/abs/1903.12261), section on ImageNet-C: 15 corruption types at five severity levels on ImageNet validation images (as of 2026-12-26).
- Dan Hendrycks, [*robustness* repository README](https://github.com/hendrycks/robustness/blob/master/README.md): ImageNet-A as unmodified natural images "that cause model accuracy to substantially degrade" (undated page, read 2026-12-26).
- Benjamin Recht and colleagues, [*Do ImageNet Classifiers Generalize to ImageNet?*](https://arxiv.org/abs/1902.10811), abstract: new test sets following the original process; accuracy drops of 11% to 14% on ImageNet (as of 2026-12-26).
- The warehouse, its cameras, frame rate, batch size, latency, target and test-image count are invented. The arithmetic is shown in the lesson.
