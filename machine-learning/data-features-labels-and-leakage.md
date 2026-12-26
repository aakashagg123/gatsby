# Data: features, labels, splits and leakage

*Part of [Machine learning for the product and technology leader](./README.md)*

*Last reviewed: 2026-10 · Volatility: medium*

<!-- voice: human -->

The model review goes well. The churn model scores 97% on held-out customers, the slide is green, and the launch is approved. Six weeks later the retention team says the flagged list is no better than random. Nobody changed the code. The model was never as good as the slide said, because the test it passed was easier than the job it was given.

That gap is the subject of this lesson. A model learns only what its data shows. So three data decisions shape the project: what you describe each case with, what outcome you record, and how you build the test that stands in for the future. The third is the one that fails quietly. The scikit-learn guide defines **data leakage** as using information that would not be available at prediction time when building the model. The result is an overly optimistic score, and poorer performance on genuinely new data. One sign of a leak you can see from outside the team is a score that looks too good.

## A line in time

```mermaid
flowchart LR
  PAST["Before today<br/>FEATURES<br/>what we know at<br/>prediction time"] --> NOW(("Prediction<br/>moment"))
  NOW --> FUT["The next 30 days<br/>LABEL<br/>what happened"]
  PAST -. "anything dated after the moment<br/>is a LEAK if it becomes a feature" .-> BAD["Leaked feature<br/>e.g. retention offer sent"]
  FUT -. "same customer in<br/>train and test = LEAK" .-> BAD2["Split that<br/>shares customers"]
```

Draw this line for every model you're asked to approve. Everything to the left of the prediction moment may be a feature. Everything to the right is the label, or it's off limits. A leak of this kind is a fact from the right-hand side that slid into a column on the left, which can happen when the historical table has the column and nobody asks when it was written.

The line is a simplification, and it breaks when the same customer appears more than once. Then the problem isn't when a fact was recorded but who it belongs to, and the second worked example below shows how much that can cost.

## Features and labels are product decisions

A **feature** is one fact about a case: months as a customer, support tickets in the last 90 days, logins last month. A row is the list of features for one case. A **label** is the outcome you want to predict, and choosing it is a product decision dressed up as a data task. "Cancelled" could mean the customer pressed the cancel button, the payment lapsed, or the account went silent for 60 days. Each definition produces a different model that serves a different business action, so the person who owns that action should sign off on the definition.

Labels go wrong in four familiar ways. They arrive late: a 30-day churn label doesn't exist until 30 days pass, so recent behaviour is always the least labelled. They're noisy, because people and rules record them and both make mistakes. They're selected: you only see outcomes for cases you let through, so if a rule already blocks the riskiest loans, your history has no record of how those loans would have gone. And they're proxies: "clicked" stands in for "found it useful", and the model learns the proxy, whatever you hoped it would learn.

## Three sets, three jobs

| Set | What it is for | Who looks at it |
| --- | --- | --- |
| **Training** | The model learns its parameters from these rows | The training process, every step |
| **Validation** | You compare model choices: depth, features, settings | The team, many times |
| **Test** | One final check of the chosen model | The team, **once**, at the end |

A held-out set stays honest only while nobody uses it to make choices. Each time the team picks a model because it did well on the test rows, a little of the test set leaks into the decision. After enough rounds it has quietly become a second training set. That's why teams keep a validation set for choosing and a separate test set for reporting. The scikit-learn guide puts the rule plainly: never call `fit` on the test data, and that includes preprocessing steps such as scaling. A model's score on its own training rows isn't evidence about the future, since a flexible model can simply memorize them, as [lesson 4](./generalization-overfitting-and-bias-variance.md) shows.

## Four ways the test gets easier than real life

The first is **a feature from the future**: a column recorded after the outcome. In our churn data it's "retention offer sent", which a company sends after a customer asks to cancel. In the history it predicts churn very well, and on the day you need a prediction it doesn't exist yet.

The second is **the same entity on both sides of the split**. If each customer has one row per month and you split the rows at random, some of a customer's months land in training and some in the test. The model recognizes the customer and looks brilliant. The fix is to split by customer, so each customer sits on one side only. The scikit-learn guide describes the same problem for medical data with several samples per patient. Every sample in the validation fold must come from groups that aren't in the training fold at all, and its `GroupKFold` splitter enforces that.

The third is **preprocessing that peeked**. If you scale or select features using all the data and then split, the test rows have shaped the training step. Feature selection shows how large the effect can be. In scikit-learn's own example the columns are 10,000 random numbers and the labels are random too. Choosing features before splitting gives an accuracy of 0.76, while choosing them from the training rows only gives 0.5, the chance level it should be.

The fourth is **time running backwards**. A random split mixes next year's rows into training for last year's test. For anything that changes over time, train on the past and test on the future.

## Worked example: two leaks, two collapses

*An invented example. The data is generated by code with a fixed seed, and every number below can be reproduced with `python3 machine-learning/code/lesson2_leakage.py`. It is not real customer data.*

**Leak 1: a feature from the future.** We add the column "retention offer sent" to the 4,000-customer churn data from [lesson 1](./what-machine-learning-is.md). In the code, a churner gets the offer 96% of the time and a stayer 2% of the time, so the column agrees with the label in about 98% of rows. We run the same single-rule search as lesson 1, and it picks that column straight away.

| Where the score is measured | Balanced accuracy |
| --- | --- |
| On the test rows, where the column is filled in | **97.0%** |
| In "production", where no offer has been sent yet, so the column is 0 for everyone | **50.0%** |

In production the rule does exactly as well as flagging nobody. A team that stopped at 97.0% would celebrate. A team that asked "do we know this at prediction time?" would have caught it in the review.

**Leak 2: the same customer on both sides.** We build 300 customers with six monthly rows each, 1,800 rows in all. Each customer's churn is a personal quirk the columns can't predict, so an honest model should do badly. We use a one-nearest-neighbour model, which copies the label of the most similar row it has seen, and hold back a quarter of the data for testing.

| How the rows were split | Accuracy |
| --- | --- |
| Random rows, so a customer's other months sit in training | **100.0%** |
| By customer, so each customer is on one side only (75 customers, 450 test rows) | **57.3%** |

The honest score is worse than guessing "stays" for everyone, which would get 72% on that 450-row test set. The model learned nothing about customers it hadn't met, and the 100% was memory.

Both leaks share a signature: the score is too good. When a model beats your experts by a wide margin, look for a leak before you look for a launch date.

## Is the data ready? A checklist to run before anyone builds

A "no" in this table is a finding, and it's cheaper to find now than after launch.

| Question | Why it matters |
| --- | --- |
| Is the label defined in one sentence that the business agrees with? | Two definitions mean two models |
| Does each outcome get recorded, and how long after the event? | The delay sets how fresh the training data can be |
| Is every feature available at prediction time, in the same form? | Otherwise it's a leak, or it will break in production |
| Does one customer or device appear on both sides of the split? | That's group-level leakage |
| Are the rare cases present in enough numbers? | A model can't learn fraud from a dozen examples |
| Who is missing from the data? | The model will be weakest where the data is thin |
| Are we allowed to use this data for this purpose? | A legal and trust question; see [Governance, audit & compliance](../ai-security-and-guardrails/governance-audit-and-compliance.md) |

The tradeoffs here all cost something. In this lesson's judgment, fixing a label definition can help more than doubling a pile of noisy labels, but it means arguing with the business about what "cancelled" means. A fast proxy label lets you iterate while the true label arrives late. One option is to train on the proxy and audit with the truth, accepting that the two can drift apart. Splitting by customer or by time shrinks the data you can learn from, which is the price of a score you can believe. And a powerful feature that takes a day to compute is useless for a decision made in a second, so check how quickly each input is available.

## Where it goes wrong

- **The hindsight column:** a field filled in after the fact becomes a feature.
- **Shared entities across the split:** the same customer, device or document sits on both sides.
- **Peeking preprocessing:** scaling or feature selection runs on all rows before the split.
- **The test set becomes a training set:** the team tries twenty ideas and keeps the one with the best test score.
- **Unrepresentative history:** the data covers last year's customers, a policy that has since changed, or only the cases an old rule let through.

## Run it yourself

Split first, then learn every statistic from the training rows only. This helper from `machine-learning/code/data.py` standardizes the columns with the training mean and spread, and applies the same numbers to the test rows.

```python
def standardize(train_rows, other_rows_list=()):
    cols = list(zip(*train_rows))
    mean = [sum(c) / len(c) for c in cols]
    sd = [math.sqrt(sum((v - m) ** 2 for v in c) / len(c)) or 1.0 for c, m in zip(cols, mean)]
    apply = lambda rows: [[(v - m) / s for v, m, s in zip(r, mean, sd)] for r in rows]
    return (apply(train_rows),) + tuple(apply(r) for r in other_rows_list)
```

To split by customer, shuffle the customer ids and send every row of a customer to the same side, as `machine-learning/code/lesson2_leakage.py` does.

```python
customers = sorted(set(owner))
rng.shuffle(customers)
held_out = set(customers[: len(customers) // 4])
test_idx  = [i for i in idx if owner[i] in held_out]
train_idx = [i for i in idx if owner[i] not in held_out]
```

Four engineering habits catch the leaks in this lesson early. Name the prediction moment in code and build features only from rows dated before it. Score each column on its own, and read the definition of any single column that does nearly as well as the full model. Compare a random split with a grouped split, because a large gap means the same entity crosses the line. And use a pipeline: in scikit-learn a `Pipeline` learns each preprocessing step inside each training fold, which removes the peeking problem by construction.

## What to do next

- [ ] Get the label defined in one sentence and signed off by the owner of the action it drives.
- [ ] For each feature, ask when it's known and whether it's known in the same form at prediction time.
- [ ] Confirm the data was split before any preprocessing.
- [ ] Check that each customer, device or document sits on one side of the split only.
- [ ] For anything that changes over time, train on the past and test on the future.
- [ ] Agree that the test set is scored once, at the end.
- [ ] Treat any score that looks too good as a reason to investigate.

## Related lessons

- [What machine learning is, and when to use it](./what-machine-learning-is.md): the baseline every score should be compared with.
- [Generalization: overfitting and bias–variance](./generalization-overfitting-and-bias-variance.md): why a score on training rows means little.
- [Measuring a model](./measuring-a-model.md): which score to report on the honest test.
- [Evaluation and observability](../evaluation-and-observability/README.md): the same discipline for LLM features, where an eval set plays the part of the test set.
- [ML system design](../system-design/ml-system-design.md): where features and labels sit in a production ML system.
- [Security & privacy sense](../technical-product-sense/security-and-privacy.md): what you may do with the data.

## Sources

- scikit-learn 1.10.0 user guide, [Common pitfalls and recommended practices](https://scikit-learn.org/stable/common_pitfalls.html): the definition of data leakage; "never call `fit` on the test data", including preprocessing; the feature-selection example on 10,000 random features with a random target, scoring 0.76 when selection uses all the data and 0.5 when it uses the training subset only; the pipeline as a safeguard (as of 2026-12-26).
- scikit-learn 1.10.0 user guide, [Cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html): grouped data such as several samples per patient, validation folds drawn only from groups absent from the training fold, `GroupKFold`, and preprocessing learned from the training set and applied to held-out data (as of 2026-12-26).
- The churn data, both leaks and every score are invented and come from `machine-learning/code/lesson2_leakage.py` and `machine-learning/code/data.py`, which reproduce them and assert each quoted value. The retention-offer column is added to lesson 1's 4,000 customers with its own random stream, so the other four columns are lesson 1's data.
