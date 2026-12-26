# Generalization: overfitting and the bias–variance tradeoff

*Part of [Machine learning for the product and technology leader](./README.md)*

*Last reviewed: 2026-10 · Volatility: medium*

<!-- voice: human -->

The prototype scored 95% and the room liked it. Then someone ran it on last week's customers and got something close to a coin flip. Before anyone says the data changed, check a simpler explanation, which is that the 95% was measured on the same customers the model learned from.

A model earns its keep on cases it has never seen, and that skill is called **generalization**. Two opposite mistakes damage it. A model that is too simple misses a real pattern and scores poorly everywhere, which is **underfitting**. A model that is too flexible learns the quirks and accidents of its training rows along with the pattern, so it looks excellent on those rows and much worse on new ones, which is **overfitting**. Your decision (more data, a simpler model or better inputs) depends on which one you have.

## Three fits to the same dots

```mermaid
flowchart LR
  U["UNDERFIT<br/>too simple<br/>(high bias)<br/>train: poor · new: poor"] --> J["ABOUT RIGHT<br/>follows the pattern,<br/>ignores the noise<br/>train: good · new: good"] --> O["OVERFIT<br/>too flexible<br/>(high variance)<br/>train: great · new: poor"]
```

Picture a scatter of noisy points along a gentle curve. A straight line can't follow the bend. A line that wriggles through every point follows the noise and swings wildly in the gaps, while a smooth curve between the two does the job. The scikit-learn guide runs exactly this experiment with polynomials of degree 1, 4 and 15, and finds that the first is too simple, the second is close to the true curve, and the third fits the training points perfectly while missing the curve.

The picture makes it look as if you can see the right answer, and with two variables you can. With forty columns nobody can draw it, so you have to infer the fit from scores.

## Bias, variance and noise

The same guide splits the error on new data into three parts. **Bias** is the error that stays however you pick the training rows; a model that can only draw straight lines keeps a straight line's mistakes. **Variance** is how much the model changes when the training rows change, and a flexible model that chases each point has a lot of it. **Noise** is randomness in the world. Whether a customer cancels this month depends partly on things nobody recorded, and no model can recover those.

Making a model more flexible tends to lower bias and raise variance, and making it simpler does the reverse. You're looking for the setting where the two together are smallest, knowing that the noise stays whatever you do.

## Chart 1: score against complexity

Train the same kind of model at several levels of flexibility, and score each one twice: on its training rows, and on validation rows it didn't learn from. For a decision tree, the flexibility setting is depth, meaning how many yes-or-no questions it may chain. A tree of depth 1 asks one question. A tree of depth 12 can carve out tiny groups of customers, some of them holding a single person.

Watch the two lines separate. The training score keeps climbing with depth, because a deeper tree can fit its own rows more closely. The validation score climbs for a while and then falls, and the point where it turns is where the model started learning accidents.

## Chart 2: score against data

Now fix the model and feed it more rows. Its training score tends to fall, since a larger crowd is harder to memorize, while its validation score tends to rise, and the gap closes. This chart, called a *learning curve*, answers the question a budget holder cares about. If there's still a wide gap, more data is likely to help. If the two lines have met at a score you don't like, more rows of the same kind probably won't move it, and you need better inputs or a different model. The scikit-learn guide adds a caution that belongs in your planning: collect more data only if the true pattern is too complex for a lower-variance model to capture.

## What to do about each picture

| What you see | Diagnosis | Try |
| --- | --- | --- |
| Training poor, validation poor, small gap | Underfitting | A more flexible model, or better inputs |
| Training great, validation poor, large gap | Overfitting | A simpler model, more data, regularization, fewer inputs, or early stopping |
| Both good, small gap | It generalizes on this data | Test once, ship, then monitor |
| Both good, production poor | Something else | Check for [leakage](./data-features-labels-and-leakage.md) and [drift or skew](./ml-in-production.md) |

**Regularization** adds a price for complexity to the loss from [lesson 3](./training-loss-and-gradient-descent.md). A common form penalizes large weights, so the model accepts a sharp effect only when the data insists. **Early stopping** ends training when validation loss stops improving. Averaging many models lowers variance, because their separate mistakes partly cancel, and [lesson 6](./model-families.md) uses that idea. Each of these costs something. Too much regularization brings underfitting back, early stopping gives up whatever later passes might have found, and a hundred averaged trees are harder to explain than one.

## A caution about very large models

The U-shaped picture, where error falls and then rises with flexibility, is the classic one. In 2019 Mikhail Belkin and co-authors described what they called **double descent**: push capacity well past the point where the model fits its training data exactly, and the error on new data can fall a second time. They reported it for neural networks and also for ensembles of decision trees, on the datasets they studied.

So "bigger will overfit more" isn't a safe assumption for large models, and this lesson's judgment is to treat the U shape as a good working picture for small models on tables. Either way you still judge a model on rows it hasn't seen.

## Worked example: how deep should the tree be?

*This example is invented. The customers are generated by code with a fixed seed, and every number below can be reproduced with `python3 machine-learning/code/lesson4_overfitting.py`.*

We train decision trees on 600 churn customers and score each tree on those 600 and on 1,500 separate validation customers. The score is balanced accuracy from [lesson 1](./what-machine-learning-is.md), where 50% is what you get by flagging nobody.

| Tree depth | Training score | Validation score |
| --- | --- | --- |
| 1 | 64.4% | 60.8% |
| 2 | 67.7% | 63.7% |
| 3 | 69.8% | 63.9% |
| **4** | 74.5% | **65.1%** |
| 6 | 79.5% | 63.7% |
| 8 | 83.7% | 59.2% |
| 12 | 95.5% | 54.2% |

The depth-12 tree gets 95.5% on the customers it studied and 54.2% on the others, barely better than flagging nobody. That collapse is the story of the table. The winner is less clear than the bold type suggests, though. The validation rows hold 270 churners, and a rough standard error on the depth-4 score is 1.5 points, so depths 2 through 6 are too close to separate with confidence. We pick depth 4, then score 1,500 more customers that nothing has touched. The result is 66.5%, in line with validation, and that's the number to report.

Next, fix the depth at 8, which was too flexible above, and vary the number of training rows.

| Training rows | Training score | Validation score | Gap |
| --- | --- | --- | --- |
| 50 | 100.0% | 53.7% | 46.3 points |
| 200 | 94.0% | 55.3% | 38.7 points |
| 800 | 88.3% | 59.7% | 28.6 points |
| 1,600 | 81.9% | 64.6% | 17.3 points |
| 3,000 | 76.3% | 62.6% | 13.7 points |

More data helps a lot, and the gap shrinks from 46 points to 14. The validation score doesn't rise smoothly (it dips at the last step), which is a reminder that one sample is noisy. And the depth-8 tree trained on 3,000 rows scores 62.6%, below the 65.1% of a depth-4 tree trained on 600. Five times the data didn't make up for the wrong depth. Give the depth-4 tree the same 3,000 rows and it reaches 66.7% on validation, so more data helped there too, by 1.6 points.

What would you fund? On this invented problem, fixing the depth is free and gets you most of the way. A data-collection project buys a point or two.

## Where it goes wrong

- **Judging by training score:** the demo uses the data the model learned from.
- **Tuning on the test set:** each choice made after looking at the test score moves a little of the test set into the model.
- **Wearing out the validation set:** try a hundred settings and the best one looks good partly by luck. The scikit-learn guide notes that a score you optimized on is biased, which is why the separate test set exists.
- **Buying data that can't help:** the gap is small and the score is poor, so more rows repeat the same failure.
- **Blaming overfitting for a changed world:** a model that was fine last quarter and is poor now may be drifting, which [lesson 7](./ml-in-production.md) covers.

## Run it yourself

The first chart is a short loop, from `machine-learning/code/lesson4_overfitting.py`. `scores` returns the training score and the second set's score. Notice that the depth is chosen on validation rows and the test rows appear once, on the last line.

```python
complexity = {}
for depth in (1, 2, 3, 4, 6, 8, 12):
    tree = grow(train[0], train[1], depth, min_leaf=1)
    complexity[depth] = scores(tree, cut, train, valid)       # (train score, validation score)

best_depth = max(complexity, key=lambda d: complexity[d][1])  # choose on validation rows
tree = grow(train[0], train[1], best_depth, min_leaf=1)
final = scores(tree, cut, train, test)[1]                     # test rows are used once
```

Regularization for a linear model fits on one line. This is simplified, since libraries scale the penalty in their own ways.

```text
total loss = average loss on the training rows + alpha × (sum of squared weights)
```

A larger `alpha` pulls the weights toward zero. When labelled data is scarce, teams also use **k-fold cross-validation**, which splits the rows into `k` parts, trains on all but one, scores on the part left out and rotates. It costs `k` training runs. If one customer owns several rows, split by customer, as [lesson 2](./data-features-labels-and-leakage.md) explains.

## What to do next

- [ ] Ask for training and validation scores side by side, never one alone.
- [ ] Ask for the score-against-complexity and score-against-data charts before funding more data.
- [ ] Confirm that settings were chosen on validation rows and the test set was scored once.
- [ ] Ask how big a difference has to be before it beats the noise in the validation set.
- [ ] Keep a simple model as a reference, and make the complex one earn its place.

## Related lessons

- [Data: features, labels, splits and leakage](./data-features-labels-and-leakage.md): how to build a validation set that tells the truth.
- [Measuring a model](./measuring-a-model.md): which score to compare.
- [Model families](./model-families.md): models that average away variance.
- [ML in production](./ml-in-production.md): when a good model stops fitting today's customers.
- [Evaluation and observability](../evaluation-and-observability/README.md): the same habit of holding data back, for LLM features.

## Sources

- scikit-learn 1.10.0 user guide, [3.5. Validation curves: plotting scores to evaluate models](https://scikit-learn.org/stable/modules/learning_curve.html): bias, variance and noise; the degree 1, 4 and 15 polynomials; collecting more data only if a lower-variance estimator cannot approximate the true function; section 3.5.1 on the biased validation score and the separate test set; section 3.5.2 on learning curves (as of 2026-12-26).
- scikit-learn 1.10.0 user guide, [1.17. Neural network models (supervised)](https://scikit-learn.org/stable/modules/neural_networks_supervised.html), section 1.17.4 "Regularization": a penalty on large weights, set by `alpha`, that helps avoid overfitting (as of 2026-12-26).
- Mikhail Belkin, Daniel Hsu, Siyuan Ma and Soumik Mandal, [*Reconciling modern machine learning practice and the bias-variance trade-off*](https://arxiv.org/pdf/1812.11118), arXiv:1812.11118v2, 2019: the abstract on the "double descent" curve, and section 3 (page 7) on decision tree ensembles and random forests (as of 2026-12-26).
- scikit-learn 1.10.0 user guide, [3.1. Cross-validation: evaluating estimator performance](https://scikit-learn.org/stable/modules/cross_validation.html): k-fold cross-validation and grouped splits (as of 2026-12-26).
- The churn data, tree depths and scores are invented and come from `machine-learning/code/lesson4_overfitting.py`, which reproduces them and asserts each quoted value. The 1.5-point standard error is a rough estimate computed there from the depth-4 tree's catch rate and leave-alone rate.
