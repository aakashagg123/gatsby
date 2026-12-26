# Vision foundation models: CLIP, DINO and SAM

*Part of [Convolutional networks for the product and technology leader](./README.md)*

*Last reviewed: 2026-10 · Volatility: fast*

<!-- voice: human -->

A marketplace wants every new product photo sent to the right team, whether that is shoes, bags or watches. The plan on the table starts with a labelling project. It might not need to, because there are models already trained on very large image collections that you can try this week. The harder questions are which way of reusing one fits your job, and whether you're allowed to ship it.

A **vision foundation model** is a large model pre-trained on a very large image collection, often without hand-made labels, and meant to be reused for many tasks. You'll meet three families here (CLIP, DINO and SAM) and one neighbouring route, which is sending the image to a multimodal language model. This field moves quickly, so read every name, licence and price below as of 2026-12-26.

## Four ways to reuse a big model

```mermaid
flowchart TB
  NEED["Your vision task"] --> Z["Describe the classes in words<br/>CLIP: zero-shot"]
  NEED --> F["Reuse the features<br/>DINOv2 / DINOv3:<br/>train a small head"]
  NEED --> S["Prompt for masks<br/>SAM 3: points, boxes,<br/>or a short phrase"]
  NEED --> L["Ask a question about the image<br/>multimodal LLM:<br/>image + text in, text out"]
  Z --> T["Test on your images,<br/>check the terms"]
  F --> T
  S --> T
  L --> T
```

It helps to think of hiring an outside specialist who has already looked at a huge number of pictures. You can describe the categories in words, give a few labelled examples, point at the thing you want outlined, or hand over a photo and ask a question. The comparison breaks because you can't interview the specialist about what they have and haven't seen. OpenAI's own description of CLIP's training data says it is "more representative of people and societies most connected to the internet", and your images may sit outside that.

## CLIP compares a picture with sentences

**CLIP** learns from images paired with captions. It has one encoder for images and one for text, trained so that a matching pair ends up with similar vectors. To classify a photo, you write one sentence per class, such as "a photo of a shoe", encode the photo and the sentences, and pick the closest sentence. Doing this with classes the model was never trained on as a fixed list is called **zero-shot** classification.

OpenAI reports that CLIP "matches the performance of the original ResNet50 on ImageNet 'zero-shot' without using any of the original 1.28M labeled examples". The same project's model card is far more cautious. It says "any deployed use case of the model", commercial or not, "is currently out of scope". Certain surveillance and facial-recognition uses always are, and use should be limited to English. It also names fine-grained classification and counting objects as weak spots. The code repository carries the permissive MIT licence, and that doesn't cancel the card's warning.

## DINO gives you features to build on

Meta's **DINOv2** was "pretrained on a dataset of 142 M images without using any labels or annotations". Its authors say the features work "with classifiers as simple as linear layers" and perform well across domains without fine-tuning. That makes it a natural frozen backbone for the approach in [Transfer learning and labels](./transfer-learning-and-labels.md). You still need labels for your classes, but only the small final layer has to learn from them.

**DINOv3** continues the line. It offers ViT and ConvNeXt backbones pre-trained on web images, plus ViT backbones pre-trained on satellite imagery, ranging from 21 million parameters to 6,716 million. The satellite ones are a useful reminder to ask what a model was trained on, and not only how big it is. To get DINOv3 weights you request access, and links arrive by email once you're accepted.

## SAM cuts out what you point at

**SAM** stands for Segment Anything Model. Meta describes **SAM 3** as "a unified foundation model for promptable segmentation in images and videos". You prompt it with points, boxes, masks or a short phrase, and it returns masks. What it adds over SAM 2 is finding every instance of a concept you name, such as "a player in white". Meta reports that it reaches 75 to 80% of human performance on SA-CO, a benchmark Meta built itself, so weigh that figure accordingly. The README lists among its prerequisites a GPU (graphics processor) that supports CUDA, NVIDIA's computing platform, and you request access to the weights on Hugging Face.

Meta released **SAM 3.1** on 27 March 2026, with new weights and a way of tracking many objects in video together. The release notes report about a 7 times speedup at 128 objects on a single H100 GPU, compared with the November 2025 release. The project's front page says it is faster "without sacrificing accuracy". The table in the release notes is more mixed. Several video scores went up, and some went down, for example from 36.3 to 34.3 on a video benchmark called LVVIS and from 57.4 to 56.6 on YTVIS21. That is worth remembering whenever a new version is announced: read the row that looks like your task.

## Sending the image to a multimodal LLM

A **multimodal LLM** is a language model that accepts images as well as text. You send the photo with an instruction in plain English, such as "Is this a shoe, a bag or a watch? Say unsure if you can't tell", and you get text back. There is no training step and no class list to build into a model, which makes it a quick way to test whether a task is possible at all.

The cost is counted in tokens, and Anthropic's Claude is a concrete example (its documentation as read on 2026-12-26). Claude splits an image into 28 by 28 pixel patches, each one a **visual token**. An image therefore costs the width divided by 28, rounded up, times the height divided by 28, rounded up. A 1,000 by 1,000 photo is 1,296 tokens. Larger images are scaled down first, to a limit that depends on the model. The documentation gives about $5.18 for 1,000 such photos on Claude Opus 5.6 and about $1.30 on Claude Haiku 4.5. You also pay for your instruction and for the answer.

The same page lists limits that should shape your design. Counts may be approximate, especially with many small objects. Positions and coordinates are approximate. The model can make mistakes on low-quality, rotated or very small images under 200 pixels. It will not name people, and it isn't designed to read complex diagnostic scans such as CT scans. Claude also receives no image metadata, so turn photos the right way up before you send them.

Here is the lesson's own rule of thumb. Try this route when the job needs reading or judgment across many kinds of image and your volume is modest. Lean to a specialised model when you need exact counts or tight boxes, when the image can't leave the device, or when volume makes the per-image price add up.

## Licences and access

| Model | Licence | How you get it | Note |
| --- | --- | --- | --- |
| CLIP | MIT, in the code repository | Downloaded by the library | Model card rules out deployed use |
| DINOv2 | Apache 2.0 for code and weights | Direct download links | XRay-DINO weights are non-commercial, and Cell-DINO is research use only |
| DINOv3 | DINOv3 License | Access request | Meta's own terms |
| SAM 3 | SAM License | Access request on Hugging Face | Meta's own terms |

The DINOv3 and SAM licences are royalty-free. Both require you to pass on the same terms if you distribute the model or work derived from it. Both forbid certain uses tied to trade controls, including military ones, and both say Meta may change the terms. Have a lawyer read the one you plan to use. The habit to build is a table like this for your own shortlist, because two sets of weights in one repository can carry different licences.

## Worked example: a score that looks too sure

*This example is invented. The similarity values, photo counts and volumes are assumed, and no model produced them. The scoring method follows CLIP's published code.*

The marketplace tries CLIP zero-shot with "a photo of a shoe", "a photo of a bag" and "a photo of a watch". For one photo, assume the similarities come out at 0.31, 0.27 and 0.22.

CLIP's code multiplies these by 100, giving 31, 27 and 22, and then applies softmax, which turns a list of scores into probabilities that add to 1. Subtract the largest to get 0, −4 and −9, raise the number e to each, and divide by the total. The result is **0.982, 0.018 and 0.0001**. The model looks 98% sure, although its top two raw scores differ by only 0.04.

Now assume another photo scores 0.29, 0.28 and 0.27. The same steps give **0.665, 0.245 and 0.090**, so this time it hedges.

The team shouldn't route on the printed probability alone. They set aside 300 labelled photos as a test set, 100 per class, measure accuracy for each class and choose a threshold below which a person decides. Then they read the model card and see that deploying CLIP is out of scope. For production they compare a linear probe on DINOv2 features, trained on separate labelled photos, against a multimodal LLM, and score both on the same 300.

Price is part of that comparison. Assume 200,000 photos a month, each 1,000 by 1,000. The image tokens alone then come to about $259 a month on Claude Haiku 4.5 and $1,037 on Claude Opus 5.6. A self-hosted probe has its own serving bill, which the team has to measure.

## What each route costs you

Zero-shot needs no training labels and is fast to try, but its results move when you reword a class. A trained head needs labelled examples and can fit your categories more closely. Prompted segmentation gives you masks without training, yet you carry a large model and Meta's terms. A multimodal LLM is flexible, though you pay on every image, and the image has to travel to wherever the model runs. All four need a labelled test set from your own images, and none of them lets you skip it.

## Where it goes wrong

- **A licence found at launch.** The prototype used weights you may not ship, and the work starts again.
- **Confident scores taken at face value.** Softmax can make a small gap look like certainty.
- **Wording drift.** Someone edits a class sentence, results shift, and no test notices.
- **Bias in the categories.** The CLIP model card says performance and biases "can depend significantly on class design".
- **Images unlike the training data.** Everyday-photo features may do poorly on X-rays or wafer scans.
- **Counting on a model that says it can't count well.** Both CLIP's card and Claude's documentation flag it.

## Run it yourself

This is CLIP's zero-shot step, abridged from its README. It needs the `clip` package and isn't run by this module.

```python
model, preprocess = clip.load('ViT-B/32', device)
text_inputs = torch.cat([clip.tokenize(f"a photo of a {c}") for c in classes]).to(device)
with torch.no_grad():
    image_features = model.encode_image(image_input)
    text_features = model.encode_text(text_inputs)
image_features /= image_features.norm(dim=-1, keepdim=True)
text_features /= text_features.norm(dim=-1, keepdim=True)
similarity = (100.0 * image_features @ text_features.T).softmax(dim=-1)
```

And this is the arithmetic from the worked example in plain Python, which runs with no install.

```python
import math

def probs(sims, scale=100.0):
    logits = [scale * s for s in sims]
    top = max(logits)
    e = [math.exp(x - top) for x in logits]
    return [x / sum(e) for x in e]

assert [round(p, 3) for p in probs([0.31, 0.27, 0.22])] == [0.982, 0.018, 0.0]
assert [round(p, 3) for p in probs([0.29, 0.28, 0.27])] == [0.665, 0.245, 0.09]

tokens = math.ceil(1000 / 28) * math.ceil(1000 / 28)
assert tokens == 1296
# $ per million input tokens: Haiku 4.5 is 1, Opus 5.6 is 4
assert [round(200_000 * tokens * price / 1_000_000, 2) for price in (1, 4)] == [259.2, 1036.8]
```

## What to do next

- [ ] Try zero-shot, a linear probe or a multimodal LLM before you fund a large labelling job.
- [ ] Build a small labelled test set from your own images first.
- [ ] Set a threshold below which a person decides.
- [ ] Read the licence, access terms and intended-use note for the exact weights.
- [ ] Version your class sentences and prompts, and test them like code.
- [ ] Check results across the groups of people or products you serve.

Then ask your engineering team: which of these did we try first, what did it score on our own images, and do its terms allow what we plan to do?

## Related lessons

- [Transfer learning and labels](./transfer-learning-and-labels.md): frozen features and linear probes.
- [CNNs vs. vision transformers](./cnns-vs-vision-transformers.md): the backbones these models use.
- [Embeddings and semantic search](../rag-vector-databases/embeddings-and-semantic-search.md): comparing vectors by similarity.
- [The modalities](../generative-ai/the-modalities.md): making images rather than reading them.
- [Build, buy, or fine-tune](../generative-ai/build-buy-or-fine-tune.md): the same decision for generative models.
- [Governance, audit and compliance](../ai-security-and-guardrails/governance-audit-and-compliance.md): making licence checks part of the process.

## Sources

- OpenAI, [*CLIP* README](https://github.com/openai/CLIP/blob/main/README.md), introduction, "Usage", "API" and "Zero-Shot Prediction": trained on image and text pairs; matching the original ResNet-50 on ImageNet zero-shot without the 1.28M labelled examples; `clip.load` downloads the model; the code with "a photo of a {c}", normalised features and the factor of 100 before softmax. The [LICENSE](https://github.com/openai/CLIP/blob/main/LICENSE) file is MIT (undated page, read 2026-12-26).
- OpenAI, [*CLIP* model card](https://github.com/openai/CLIP/blob/main/model-card.md), sections "Model Type", "Out-of-Scope Use Cases", "Data" and "Limitations": contrastive training of image and text encoders; deployed use out of scope; surveillance and facial recognition; English only; data skew; fine-grained classification, counting and class design (undated page, read 2026-12-26).
- Meta AI Research, [*DINOv2* README](https://github.com/facebookresearch/dinov2/blob/main/README.md), the introduction and the "Pretrained models", "XRay-DINO", "DINOv2 for Biology" and "License" sections: 142 M images without labels; linear classifiers without fine-tuning; download links; Apache 2.0; the FAIR Noncommercial Research License for XRay-DINO weights; Cell-DINO code and weights "intended for research use only" (undated page, read 2026-12-26).
- Meta AI Research, [*DINOv3* README](https://github.com/facebookresearch/dinov3/blob/main/README.md), sections "Pretrained models" and "License", and [*DINOv3 License*](https://github.com/facebookresearch/dinov3/blob/main/LICENSE.md), dated 19 August 2025: web and satellite backbones, 21M to 6,716M parameters, access by request; royalty-free grant, redistribution under the same terms, trade-control restrictions, modification clause (as of 2026-12-26).
- Meta, [*SAM 3* README](https://github.com/facebookresearch/sam3/blob/main/README.md), introduction, "Latest updates", "Installation", "Getting Started" and "License": the quoted description; prompts; all instances of a concept; 75 to 80% of human performance on SA-CO; CUDA GPU; access request on Hugging Face; SAM 3.1 "without sacrificing accuracy" (as of 2026-12-26).
- Meta, [*SAM 3.1* release notes](https://github.com/facebookresearch/sam3/blob/main/RELEASE_SAM3p1.md), dated 27 March 2026: Object Multiplex; about 7 times speedup at 128 objects on one H100 against the November 2025 release; the video benchmark tables, including LVVIS 36.3 to 34.3 and YTVIS21 57.4 to 56.6 (as of 2026-12-26).
- Meta, [*SAM License*](https://github.com/facebookresearch/sam3/blob/main/LICENSE), dated 19 November 2025: royalty-free grant, redistribution under the same terms, trade-control restrictions, modification clause (as of 2026-12-26).
- Anthropic, [*Vision*](https://platform.claude.com/docs/en/build-with-claude/vision), sections "Resolution and token cost" and "Limitations", and the FAQ on image metadata: 28 by 28 patches; the token formula; downscaling; the Haiku 4.5 ($1 per million input tokens) and Opus 5.6 ($4) cost examples; the listed limitations (undated page, read 2026-12-26).
- The marketplace, its similarity values, photo counts and volume are invented. The arithmetic is shown in the lesson.
