# ML system design: recommendations, ads and search

*Part of [System design for the technical PM](./README.md)*

*Last reviewed: 2026-12 · Volatility: medium*

<!-- voice: human -->

Your ranking team ships a new model for the home feed (an invented example). Offline it wins clearly: on last month's logged data it orders videos better than the old model by every score the team tracks. Two weeks into the live test, watch time is flat and more people tap "not interested". Which result do you believe, and what do you ask the team before the next model ships?

This lesson is about systems whose behaviour comes from data as well as code. A classic service does what its code says. A machine learning (ML) service does what its training data taught it, and the world that produced that data keeps changing. So the design has to cover more than servers. It covers how labels are collected, how features are computed, how the model is trained and judged, how it serves inside a latency budget, and how you notice when it quietly gets worse. The lesson walks through four reference designs: a short-video recommender, an ads click predictor, product search and reverse image search. Every scale figure in them is an assumption for teaching. By the end you should be able to ask where in a model's path a quality problem starts, and which number proves a model is better.

## Two loops: the lifecycle and the funnel {#the-mental-model-a-funnel-and-a-loop-around-it}

Most large ML products share one serving shape, the **funnel**. A catalogue of billions of items is too big for a heavy model to score on every request. So a cheap **retrieval** stage narrows it to thousands, a **ranking** model scores those, and a **re-ranking** stage applies rules for variety, freshness and policy. Each stage has its own cost and its own errors. An item that retrieval drops can never be rescued by a better ranker, because the ranker never sees it.

Around the funnel sits a second loop, the lifecycle. Production data becomes the next model's training data, which is why the diagram below closes on itself.

```mermaid
flowchart LR
  A["Data + labels"] --> B["Features"] --> C["Training"] --> D["Offline eval"] --> E["Deploy + A/B test"] --> F["Monitor drift"]
  F -- "retrain" --> A
```

The loop is what makes ML systems drift. When the world changes, the inputs shift away from what the model learned, and its quality falls without any code changing. That slow decline is called **drift**, and the main defence is to measure it and retrain.

## How ML design differs from classic design {#how-ml-design-differs-from-classic-design}

You start by framing the problem as a learning task and choosing how to judge it. **Offline** metrics, such as the area under the curve (AUC) or normalised discounted cumulative gain (NDCG), score a model on logged data. They are fast and cheap. **Online** metrics, such as watch time or revenue, come from a live A/B test, and they are the ones the business feels. The opening story is the gap between the two. An offline win says the model predicts last month's behaviour better. It does not say users will like what the model shows them this month.

Then you design the path: data and labels, features, model, serving within a latency budget, the A/B test, and monitoring. A **feature store** keeps one definition of each feature for both training and serving. That matters because of **training-serving skew**, which Google's *Rules of Machine Learning* defines as "a difference between performance during training and performance during serving". Its advice is to reuse code between the training pipeline and the serving pipeline whenever possible. A feature computed one way in a nightly batch and another way in the live service is a common source of that skew.

The 2015 paper *Hidden Technical Debt in Machine Learning Systems*, by D. Sculley and colleagues, names more risks of this kind. Its list includes hidden feedback loops, data dependencies and changes in the external world. Each of the three has an entry in "Where it goes wrong" below, with drift standing for changes in the external world.

## The recommendation funnel {#the-recommendation-funnel}

For short-video recommendation, the stages look like this:

- **Candidate generation:** millions of items become hundreds or thousands. One method is a pair of embedding models, one for users and one for items, searched with approximate nearest-neighbour lookup. Other sources add candidates too, such as accounts the user follows and trending items.
- **Ranking:** a deeper model predicts several outcomes, such as watch time, a like or a share, and blends them into one score.
- **Re-ranking:** rules for variety, freshness, integrity and business goals reorder the final list.

Google's 2016 paper on YouTube recommendations, by Paul Covington, Jay Adams and Emre Sargin, describes this two-stage structure: a deep candidate generation model, then a separate deep ranking model. Two additions help in practice, in this lesson's judgment. Real-time features, such as what the user just watched, keep the feed responsive. Some exploration, showing items the model is unsure about, gives new content a chance to collect data at all.

The blend of outcomes in the ranker is a product decision dressed as a formula. Weight likes heavily and the feed drifts toward whatever earns quick taps. Weight completed watches and it drifts toward short clips. That is why the metric you pick becomes the product.

## Ads click prediction {#ads-click-prediction}

Here the model predicts the probability that a user clicks each candidate ad, often written pCTR, for predicted click-through rate. This lesson uses a simple model of the auction that ranks ads by expected value, bid times pCTR. Real auctions add quality factors and their own rules, so treat it as a teaching model. Even in that simple form, it shows why **calibration**, whether predicted probabilities match real click rates, matters as much as ranking accuracy. A model whose probabilities are all three times too high keeps the same order of ads and still misprices every one of them.

The features come from the user, the ad, the advertiser and the context. Facebook's 2014 paper *Practical Lessons from Predicting Clicks on Ads at Facebook*, by Xinran He and colleagues, reports that a model combining decision trees with logistic regression outperformed either method on its own by over 3%. It also says "the most important thing is to have the right features", with features that capture history about the user or ad dominating the rest. Tuning data freshness, the learning rate and data sampling improved the model only slightly, by the paper's account. For a PM, that ordering is the useful part: ask about the features before you ask about the algorithm.

## Product search and classification {#product-search-and-classification}

For product search, retrieve candidates two ways and merge them. Lexical matching, with a scoring function such as BM25, finds items that share the query's words. Embedding similarity finds items that mean the same thing in other words. A learning-to-rank model then orders the merged list using relevance and conversion signals, and business rules come last.

Listing classification, such as assigning a category or flagging a policy violation, uses models that read the title, the description and the images together. The design acts automatically on high-confidence predictions and routes low-confidence ones to human reviewers. Their decisions become new labels, which feed the next round of training. Where you set that confidence line is a product call, because it decides how many cases people see and how many mistakes reach customers.

## Reverse image search {#reverse-image-search}

A vision model turns each image into a vector, and similar images land close together. Search then becomes **approximate nearest-neighbour (ANN)** lookup, using an index such as hierarchical navigable small world graphs (HNSW) or an inverted file index (IVF) with product quantization (PQ). HNSW is a graph-based method that Yu. A. Malkov and D. A. Yashunin described in 2016. Approximate means the index trades a little recall for a lot of speed and memory.

Do the memory arithmetic before anything else. Assume 100 billion images, each a vector of 128 numbers at 4 bytes each. That is 100,000,000,000 × 128 × 4 = 51.2 terabytes (TB) of raw vectors. Compress each vector to a 32-byte code and the codes take 100,000,000,000 × 32 = 3.2 TB. The Faiss library's index table, as of December 2026, lists the size of an IVF index with PQ codes as the code size plus 8 bytes per vector, so with 32-byte codes the index holds 40 bytes per vector, or 4.0 TB. Either figure is small enough to shard across machines. The pattern this lesson assumes is to retrieve candidates from the compressed codes and then re-rank the short list exactly. The [vector databases](../rag-vector-databases/vector-databases.md) lesson covers the same indexes from the retrieval side.

## From the show

Lewis C. Lin, whom the episode introduces as the author of *Decode and Conquer*, was explaining how to choose a North Star metric in a product interview. After noting that time spent can be gamed, he named the category of metric that guards against it:

> "The first one is counter metrics, which is what are some additional metrics that can look at that kind of balances things out."
> — Lewis C. Lin, [*500,000 Professionals Have Used His Book To Crack Interviews at Big Companies*](https://www.youtube.com/watch?v=jkTPnrqs1zw), The Growth Podcast, around 24:16

He was talking about interviews, not model training. The point carries straight over to a ranker, though. The online metric you optimise is the model's target, and a model will find ways to raise it that you did not intend. A counter metric, such as "not interested" taps or a survey of satisfaction, is the alarm that tells you the target is being gamed.

## Worked example: a funnel, a price and an index

*Every input here is invented: the items, the vectors, the costs and the bids. Every result is script output from `funnel.py`, `calibration.py` and `ann_search.py` in `system-design/code/`, which assert them.*

**Funnel:** A catalogue holds 20,000 items. Assume the heavy model costs 100 units per item and retrieval costs 1 unit per item. Scoring every item with the heavy model costs 20,000 × 100 = 2,000,000 units. The heavy model also uses a taste signal that the cheap score cannot see, so the two scores partly disagree. A funnel that scores all 20,000 items cheaply and then 500 with the heavy model costs 20,000 + 500 × 100 = 70,000 units, which is 2,000,000 ÷ 70,000 ≈ 28.6, or about 29 times cheaper. But those 500 items hold only 17 of the heavy model's top 20, so 3 items the heavy model would have shown are lost for ever. A pool of 2,000 keeps all 20 and costs 20,000 + 2,000 × 100 = 220,000 units, about 9.1 times cheaper than scoring everything. That is the retrieval tradeoff in two numbers: a bigger pool buys recall with heavy-model work.

**Calibration:** Four ads, a, b, c and d, have bids of $2.00, $1.00, $0.50 and $3.00 per click. Their true click probabilities are 1.0%, 3.0%, 5.0% and 0.5%. Bid times probability gives $0.020, $0.030, $0.025 and $0.015, so the order is b, c, a, d. Now suppose the model's probabilities are all three times too high. The order stays b, c, a, d, but predicted clicks are 3.00 times actual clicks, and an impression of ad a is valued at $0.060 instead of $0.020. If the model instead doubles only ad a's probability, to 2.0%, ad a's value becomes $0.040 and the order changes to a, b, c, d.

**Approximate search:** The script puts 20,000 random vectors into 64 buckets around 64 centres, then runs 30 queries. Probing the nearest 1 bucket scans 2% of the vectors and finds 24% of the true top 10. Probing 4 buckets scans 6% and finds 60%. Probing 16 scans 26% and finds 94%. More probes buy recall, and each one costs more work per query.

## The tradeoffs, with their costs

- **Retrieval recall against cost:** a bigger candidate pool lets the ranker find more good items, and you pay for every extra item the heavy model scores.
- **Offline against online metrics:** offline tests are fast and cheap, and you pay with a gap between what they predict and what users do. Online tests show the truth, and you pay with weeks of traffic.
- **Engagement against satisfaction:** optimising quick engagement is easy to measure, and you pay with a feed that can narrow or annoy. Counter metrics cost more design work.
- **Freshness against stability:** frequent retraining adapts quickly, and you pay with a model that can chase noise or a bad day of data.
- **Exact against approximate search:** approximate search saves memory and time, and you pay with missed neighbours.
- **Automation against review:** a low confidence line catches more cases automatically, and you pay with more mistakes reaching customers. A high line costs reviewer hours.

## Under the hood

The three scripts model the ideas on small synthetic data. `funnel.py` retrieves 500 of 20,000 items with a dot product, then ranks them with a heavier score that adds a signal retrieval cannot see. It repeats the run with a pool of 2,000. `calibration.py` ranks four ads by bid times pCTR, with true, inflated and skewed probabilities. `ann_search.py` builds a coarse index of 64 buckets and measures recall against the share of vectors scanned. Its search function is the whole idea of an IVF index in four lines:

```python
def search(data, centroids, buckets, q, nprobe, k=10):
    order = sorted(range(len(centroids)), key=lambda c: -dot(q, centroids[c]))[:nprobe]
    cand = [i for c in order for i in buckets[c]]
    return sorted(cand, key=lambda i: -dot(q, data[i]))[:k], len(cand)
```

The first line picks the `nprobe` bucket centres nearest the query. The second gathers every vector in those buckets. The third scores only those vectors exactly and keeps the top `k`, returning the count scanned so you can see the cost.

## Where it goes wrong

- **Drift:** the world changes and the model does not. Sales seasons, new slang and a new competitor all move the inputs away from the training data.
- **Training-serving skew:** a feature is computed one way offline and another way online, so the live model sees inputs it never trained on.
- **Hidden feedback loops:** the model shows what it already predicts people like, collects clicks only on those, and never learns about the rest.
- **Data dependencies:** the model reads signals produced by other systems. When an upstream table or feed changes its meaning or format, the model's quality shifts with no change to the model's own code.
- **Retrieval blind spots:** items that never reach the ranker cannot win, however good the ranker is.
- **Miscalibration:** the ranking is right and the prices are wrong, so the auction over-charges or under-charges.
- **Cold start:** new users and new items have no history, so the model has nothing to go on.
- **Proxy metric gaming:** the metric rises and the product gets worse. The [reward hacking](../fine-tuning/preference-tuning-and-reward-hacking.md) lesson shows the same failure in language models.

## What to do next

- [ ] Ask for the objective in writing, with one offline metric, one online metric and at least one counter metric.
- [ ] Ask what share of the ranker's best items the retrieval stage keeps, measured on a sample against the full ranker.
- [ ] Ask whether training and serving compute each feature with the same code.
- [ ] For anything that sets a price, ask how calibration is measured and who is alerted when it slips.
- [ ] Ask how drift is detected, and whether retraining is a scheduled job or a heroic effort.
- [ ] Ask how new items and new users get exposure.
- [ ] For any vector index, ask for the memory arithmetic, including per-vector overhead such as IDs.

## Related lessons

- [Machine learning](../machine-learning/README.md) covers training, measurement and drift from first principles.
- [ML in production](../machine-learning/ml-in-production.md) covers what changes once a model is live.
- [Measuring a model](../machine-learning/measuring-a-model.md) explains offline metrics such as AUC.
- [RAG and vector databases](../rag-vector-databases/README.md) covers embeddings and approximate search.
- [Evaluation and observability](../evaluation-and-observability/README.md) covers offline and online evaluation for AI systems.
- [GenAI and agent platforms](./genai-and-agent-platforms.md) covers serving language models.
- [Social and media systems](./social-and-media-systems.md) covers feeds, likes and matching.

## Sources

- Paul Covington, Jay Adams and Emre Sargin, [*Deep Neural Networks for YouTube Recommendations*](https://research.google/pubs/deep-neural-networks-for-youtube-recommendations/), Proceedings of the 10th Association for Computing Machinery (ACM) Conference on Recommender Systems, 2016, as of 2026-12-21: a deep candidate generation model, then a separate deep ranking model.
- Xinran He et al., [*Practical Lessons from Predicting Clicks on Ads at Facebook*](https://research.facebook.com/publications/practical-lessons-from-predicting-clicks-on-ads-at-facebook/), International Workshop on Data Mining for Online Advertising (ADKDD), 2014, as of 2026-12-21: trees plus logistic regression outperform either alone "by over 3%"; "the most important thing is to have the right features"; data freshness, learning rate and sampling improve the model slightly.
- Google, [*Rules of Machine Learning*](https://developers.google.com/machine-learning/guides/rules-of-ml), as of 2026-12-21: the definition of training-serving skew, and Rule 32, "Re-use code between your training pipeline and your serving pipeline whenever possible."
- D. Sculley et al., [*Hidden Technical Debt in Machine Learning Systems*](https://papers.nips.cc/paper_files/paper/2015/hash/86df7dcfd896fcaf2674f757a2463eba-Abstract.html), Advances in Neural Information Processing Systems 28, 2015, as of 2026-12-21: risk factors including hidden feedback loops, data dependencies and changes in the external world.
- Yu. A. Malkov and D. A. Yashunin, [the paper introducing Hierarchical Navigable Small World graphs](https://arxiv.org/abs/1603.09320) for approximate nearest-neighbour search, arXiv 1603.09320, first submitted 30 March 2016, as of 2026-12-21.
- Meta, [*Faiss indexes*](https://github.com/facebookresearch/faiss/wiki/Faiss-indexes), Faiss wiki, as of 2026-12-21: an IVF index with PQ codes uses `ceil(M * nbits/8)+8` bytes per vector, with a code size "typically a power of two between 4 and 64".
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its [licence](https://github.com/aakashg/growth-podcast-transcripts/blob/main/LICENSE). The transcript text is machine-made and the quotes have not been checked against the audio.
- The opening is an illustration, not a real event. The auction model, the 100-billion-image scale and the 32-byte code are this lesson's assumptions. The worked example's results are script output from `system-design/code/funnel.py`, `calibration.py` and `ann_search.py`.
