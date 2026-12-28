# Measuring a model: metrics, thresholds and baselines

*Part of [Machine learning for the product and technology leader](./README.md)*

*Last reviewed: 2026-12 · Volatility: medium*

<!-- voice: human -->

"The model is 83% accurate." Someone says it in a launch review, people nod, and the meeting moves to the rollout date. Would you approve it? You can't yet, because you don't know what a model that does nothing would score, which mistakes it makes, or what each of them costs you.

A model that predicts yes or no does two jobs, and they need separate measures. First it gives each case a score, which should put the cases that matter near the top. Then something turns that score into an action, such as flag, block or call. The scikit-learn guide draws the same line, between the statistical problem of estimating a probability and the decision problem of acting on it. The line that does the deciding is called the **threshold**, and you own it more than your data scientists do.

## Score, then cutoff, then action

```mermaid
flowchart LR
  M["Model<br/>gives every case<br/>a score 0 to 1"] --> R["RANKING<br/>are the cases that matter<br/>near the top?<br/>(AUC, capture rate)"]
  M --> C["CALIBRATION<br/>does 0.3 mean<br/>about 30%?"]
  R --> T{"THRESHOLD<br/>flag if score ≥ cutoff"}
  C --> T
  COST["Cost of a miss<br/>vs. cost of a false alarm"] --> T
  T --> A["ACTION<br/>offer, review, block"]
  A --> O["Online result<br/>the business metric"]
```

Moving the threshold changes who gets flagged without changing the model at all. That's why a debate about "the model" can turn out to be a debate about a number somebody left at its default.

## Four kinds of outcome

Every yes-or-no prediction lands in one of four boxes, together called the **confusion matrix**. In churn terms it looks like this.

| | Customer **left** | Customer **stayed** |
| --- | --- | --- |
| **We flagged** | True positive: we caught a leaver | False positive: a wasted offer |
| **We did not flag** | False negative: a leaver slipped through | True negative: correctly left alone |

Two rates come out of it. **Precision** asks what share of the flagged customers really leave, so it tells you how clean the list is. **Recall** asks what share of all leavers you flagged, so it tells you how many you catch. Raise the threshold and the list gets shorter, which means recall can only fall or hold. Precision tends to improve as you raise it, though nothing guarantees that at every step. [Retrieval quality](../rag-vector-databases/retrieval-quality.md) uses the same two words for search.

## Why accuracy misleads

**Accuracy** is the share of cases the model gets right. When one outcome is rare, a model can score well by ignoring it. In our invented churn data, where about 18% of customers leave, a program that predicts "nobody leaves" is right 81.7% of the time and catches no one. **Balanced accuracy**, which you met in [lesson 1](./what-machine-learning-is.md), averages the catch rate with the leave-alone rate, so doing nothing scores 50% on it.

For the ranking job there are two other measures. **AUC**, the area under the receiver operating characteristic (ROC) curve, has a plain reading: pick one customer who left and one who stayed at random, and AUC is the chance that the model scored the leaver higher. A coin flip gives 0.5 and a perfect ranking gives 1.0, with no threshold involved. **Capture rate at the top** answers a capacity question. If your retention team can call only the top 10% by score, what share of all the leavers is on their list? A random list would hold about 10% of them.

## The threshold comes from the cost of each mistake

Suppose, and these figures are invented, that a leaver you fail to flag costs $60 in lost margin, and a retention offer sent to someone who would have stayed costs $15. Charles Elkan's 2001 paper on cost-sensitive learning shows where to put the cutoff when you know each case's probability. With nothing charged for a correct decision, flag a customer when the chance of leaving is at least

`cost of a false alarm ÷ (cost of a false alarm + cost of a miss)`

Here that's 15 ÷ (15 + 60) = 0.20, so anyone with a risk of 20% or more gets flagged. Nothing in that sum came from the model. If the offer gets cheaper or a lost customer gets more expensive, the cutoff should move, and somebody needs to own moving it.

The formula is only as good as two assumptions. The scores must behave like real probabilities, and the costs must be right. Ours also quietly assumes that an offer sent to a real leaver costs nothing and always keeps them, which is generous. Write your own version of that sentence before you trust any total.

Your library won't do this for you. The scikit-learn guide says its classifiers use a hard-coded cut-off of 0.5 for two-class probabilities, and that such defaults are "most certainly not ideal for most use cases". It offers `TunedThresholdClassifierCV` to tune the cutoff against a score you choose.

## Calibration: do the numbers mean what they say?

A model is **calibrated** when its scores behave like probabilities. The guide's example is that among cases scored close to 0.8, about 80% should turn out positive. You need this when someone uses the number itself: to forecast how many customers will leave, to set a cutoff from costs, or to show a risk figure to a person. A model can rank customers well while every number it reports is too high or too low, and AUC won't notice.

## Offline scores are a forecast

Everything so far is **offline**, measured on past data you held back. Two gaps remain between that and the business result. A churn model predicts who will leave, and it says nothing about whom an offer will keep. Some flagged customers would have stayed anyway and others will leave whatever you send, so the offer pays off only on the ones it changes. And live traffic differs from your history, partly because your own actions change what customers do.

The way to find out is an experiment. Give a random group the model-driven action, hold another group back, and compare the business number, such as retained revenue. [Metrics and experimentation](../technical-product-management/metrics-and-experimentation.md) covers how.

## Worked example: from 83% to a cost-based cutoff

*This example is invented. The customers and costs are made up, and every number can be reproduced with `python3 machine-learning/code/lesson5_metrics.py`.*

We train the kind of model from [lesson 3](./training-loss-and-gradient-descent.md) on 4,000 customers. We choose the cutoff on a separate 4,000 validation customers, and we report results on another 4,000 test customers that played no part in either. In the test group 734 left, about 18%.

**Step 1, accuracy.** At the default cutoff of 0.5 the model is 83.1% accurate, while doing nothing scores 81.7%. It looks 1.4 points better.

**Step 2, the confusion matrix at 0.5.**

| | Left | Stayed |
| --- | --- | --- |
| Flagged | 109 | 52 |
| Not flagged | 625 | 3,214 |

Precision is 67.7%, since 109 of the 161 flagged customers really leave. Recall is only 14.9%: the model catches 109 of the 734 leavers and misses the rest. A single accuracy figure hid that.

**Step 3, ranking.** AUC is 0.76, and the top 10% by score holds 30.7% of all leavers, about three times what a random list would hold. The ranking is useful even though the default decision is poor.

**Step 4, the cutoff.** On the validation customers we try every cutoff from 0.01 to 0.99 and add up the invented costs. The cheapest is 0.19, close to the 0.20 from the formula. Then we apply it to the test customers.

| Policy, on the test customers | Flagged | Leavers caught | Total cost |
| --- | --- | --- | --- |
| Do nothing | 0 | 0 of 734 | $44,040 |
| Cutoff 0.5 (the default) | 161 | 109 of 734 | $38,280 |
| **Cutoff 0.19** | 1,420 | 490 of 734 | **$28,590** |

Each total is the missed leavers times $60 plus the wasted offers times $15. The new cutoff costs $15,450 less than doing nothing, with the generous assumption about offers noted above. Precision drops to 34.5% and recall rises to 66.8%. The list is much dirtier and the policy is much cheaper. Could your team work a list of 1,420 people? If it can call only 400, the cost table doesn't apply as it stands, and capacity sets the cutoff.

**Step 5, calibration.** Now square every score. The ranking stays the same, so AUC stays at 0.76. But the calibration error, the average gap between stated risk and observed rate across ten score bands, rises from 1.4 points to 13.1. A team that watched only AUC would not see that the numbers had stopped meaning anything.

## Choosing what to report

A fraud team that can review 200 cases a day needs a different cutoff from one that can review 20,000, even with the same model. You might also use two cutoffs, acting automatically above the higher one and sending the cases between them to a person, which buys safety with reviewer time. Ask for scores by segment as well, because a good average can hide a group where the model fails, and the price of looking is a set of smaller, noisier numbers.

## Where it goes wrong

- **Accuracy on a rare outcome:** a model that does nothing looks good.
- **The default cutoff:** nobody chose 0.5, and it came with the library.
- **The cutoff tuned on the test set:** the reported cost is then a little too kind.
- **AUC alone:** the ranking is fine while the probabilities are wrong.
- **No baseline:** a score means nothing without something to beat.
- **A proxy that improves alone:** the offline metric rises and the business number doesn't move.
- **No control group:** you can't separate the effect of the offer from the customers who would have stayed.

## Run it yourself

These three functions from `machine-learning/code/lesson5_metrics.py` count the four boxes, price them and try every cutoff. Feed `best_threshold` your validation scores, never your test scores.

```python
def confusion(pred, truth):
    tp = sum(1 for p, t in zip(pred, truth) if p == 1 and t == 1)
    fp = sum(1 for p, t in zip(pred, truth) if p == 1 and t == 0)
    fn = sum(1 for p, t in zip(pred, truth) if p == 0 and t == 1)
    tn = sum(1 for p, t in zip(pred, truth) if p == 0 and t == 0)
    return tp, fp, fn, tn

def total_cost(pred, truth):
    _, fp, fn, _ = confusion(pred, truth)
    return fn * COST_MISSED_CHURNER + fp * COST_WASTED_OFFER

def best_threshold(scores, truth):
    best = None
    for i in range(1, 100):
        t = i / 100
        c = total_cost([1 if s >= t else 0 for s in scores], truth)
        if best is None or c < best[1]:
            best = (t, c)
    return best
```

Treat the cutoff as part of the model: version it, and count a changed cutoff as a new release. Log the scores as well as the flags, so you can change the cutoff later without training again.

## What to do next

- [ ] Ask for the baseline, scored on the same data with the same code.
- [ ] Ask for the confusion matrix at the proposed cutoff, not one summary score.
- [ ] Write down the cost of a miss and of a false alarm, including what you're assuming about the action.
- [ ] Find out how many cases your team can act on each week.
- [ ] Check that the cutoff was chosen on validation data, and the result reported on test data.
- [ ] Ask for a calibration check if anyone will read the score as a probability.
- [ ] Plan the online test with a control group before launch.

## Related lessons

- [Generalization](./generalization-overfitting-and-bias-variance.md): why these scores must come from rows the model never saw.
- [ML in production](./ml-in-production.md): keeping the numbers true after launch.
- [Retrieval quality](../rag-vector-databases/retrieval-quality.md): precision and recall for search.
- [Evaluation and observability](../evaluation-and-observability/README.md): the eval set that plays this role for LLM features.
- [Metrics and experimentation](../technical-product-management/metrics-and-experimentation.md): running the online test.

## Sources

- scikit-learn 1.10.0 user guide, [3.3. Tuning the decision threshold for class prediction](https://scikit-learn.org/stable/modules/classification_threshold.html): the split between the statistical problem and the decision problem, the hard-coded 0.5 probability cut-off, the quoted "most certainly not ideal for most use cases", and `TunedThresholdClassifierCV` (as of 2026-12-26).
- scikit-learn 1.10.0 user guide, [3.4. Metrics and scoring](https://scikit-learn.org/stable/modules/model_evaluation.html): section 3.4.4.4 balanced accuracy, 3.4.4.6 confusion matrix, 3.4.4.9 precision and recall, 3.4.4.15 ROC and ROC AUC (as of 2026-12-26).
- Charles Elkan, [*The Foundations of Cost-Sensitive Learning*](https://cseweb.ucsd.edu/~elkan/rescale.pdf), International Joint Conference on Artificial Intelligence, 2001, section 1.3 and equation 2 (page 2): the cost-optimal probability threshold, which reduces to the ratio used here when correct decisions cost nothing (as of 2026-12-26).
- scikit-learn 1.10.0 user guide, [1.16. Probability calibration](https://scikit-learn.org/stable/modules/calibration.html): the definition of a well calibrated classifier, with the 0.8 example (as of 2026-12-26).
- The churn data, the costs of $60 and $15, the cutoffs and every score are invented and come from `machine-learning/code/lesson5_metrics.py`, which reproduces them and asserts each quoted value.
