# ML in production: drift, skew and the lifecycle

*Part of [Machine learning for the product and technology leader](./README.md)*

*Last reviewed: 2026-10 · Volatility: medium*

<!-- voice: human -->

The churn model shipped in spring and nobody has touched the code since. In autumn the retention lead says the flagged list feels worse than it used to. The release log is empty, every service is up and no error has fired. Where would you even look?

Ordinary software tends to fail when somebody changes it or something underneath it breaks. A model can also get worse while its own code stays exactly the same, because what it reads and the world it describes keep changing. A 2015 paper by Google engineers on the "hidden technical debt" of machine learning (ML) systems says that "it is common to incur massive ongoing maintenance costs in real-world ML systems." So the decision in front of you comes before launch. You're deciding who will notice the decline, how they'll notice it and what they're allowed to do about it.

## A loop with five weak points

```mermaid
flowchart LR
  DATA["Data<br/>collect and label"] --> TRAIN["Train<br/>and evaluate"]
  TRAIN --> DEPLOY["Deploy<br/>ship the model"]
  DEPLOY --> LIVE["Live<br/>predictions on real traffic"]
  LIVE --> MON["Monitor<br/>inputs, scores, outcomes"]
  MON -->|"alarm or schedule"| DATA
  S1["1 Skew<br/>training and serving differ"] -.-> DEPLOY
  S2["2 Data drift<br/>the mix of cases moves"] -.-> LIVE
  S3["3 Concept drift<br/>the link to the outcome moves"] -.-> LIVE
  S4["4 Feedback loop<br/>our actions change the data"] -.-> DATA
  S5["5 Upstream change<br/>a column changes meaning"] -.-> DATA
```

The picture is a loop because a shipped model keeps needing data, checks and releases. It's simpler than real life in one way, since a single bad week can involve two or three of these at once, and the worked example below has exactly that problem.

The model is also a small piece of the machine. The same paper notes that only a tiny fraction of the code in many ML systems does the learning or predicting. The rest moves data around and serves answers. The authors add a warning they call CACE, "Changing Anything Changes Everything". Shift the distribution of one input and the weight or use of all the others may change too, so you can't safely repair one column in isolation.

## Five ways it goes stale

**Training-serving skew** means the model gets different inputs live from the ones it learned on. One piece of code builds the features for training and another builds them for live requests, and they disagree about a unit, a default or a lookup. Google's *Rules of Machine Learning* uses the term more widely, for a difference between performance in training and in serving. Its causes there include data changing in between and feedback loops. Its advice is to save the features actually used at serving time and train on that log, to share code between the two pipelines, and to measure the gap.

**Data drift** means the cases arriving now have a different mix from the ones you trained on, perhaps because a campaign brought in newer customers. **Concept drift** means the link between the inputs and the outcome has changed, as when a price rise changes why people cancel. A survey by João Gama and colleagues draws the line this way and points out that real concept drift can happen while the inputs look the same. Methods that handle it typically rely on feedback about how well the predictions did, which means waiting for outcomes.

A **feedback loop** starts when the model's own actions shape the data it learns from next. If you only offer discounts to customers the model flags, the history for flagged customers now includes your offer. A later model trained on it may read a saved customer as someone who was never at risk. The Google paper suggests some randomization, or keeping part of the data out of the model's reach. In product terms that's a holdout group, and you pay for it in missed offers.

The fifth is a **silent upstream change**. Another team changes a unit or a category, or a table stops updating, and your model reads the result as if nothing happened. Google's Rule #10 describes a table in Google Play that was stale for 6 months, where refreshing it alone raised the install rate by 2%. Even a fix can hurt. The 2015 paper warns that correcting a badly calibrated input can upset a model that had learned around the error.

## What to watch

You can watch three things, and they arrive at different speeds.

| Layer | What you watch | Example alarm | When you know |
| --- | --- | --- | --- |
| **Inputs** | The spread of each column and its share of missing values, against training | A key column has moved, or gone blank | As soon as a batch of live rows arrives |
| **Scores** | The spread of the model's outputs | The share of customers flagged doubles | As soon as a batch is scored |
| **Outcomes** | Predictions against what really happened | AUC or precision falls on recent labelled cases | After the label delay |

AUC and precision are explained in [lesson 5](./measuring-a-model.md). Input and score alarms are early and can't prove the model is wrong. Outcomes can, but a 30-day churn label means you're always reading last month. So you want all of them, with fast alarms that start an investigation and slow results that settle it. Google's monitoring course adds two cheap checks, the age of the model and its performance on important slices of customers, because a good average can hide a group that's failing.

One common input score is the **population stability index (PSI)**. You cut a column's training values into ten bands, count what share of live values falls in each and add up how far the shares have moved. It's zero when they match. Rules of thumb put 0.10 and 0.25 as the marks for "little shift" and "significant shift, action required". Bilal Yurdakul's 2018 dissertation on the statistic notes that these benchmarks are used without reference to error rates, so tune them on your own history.

## Retraining is a release

Retraining brings a model closer to current data, and it can also break it, so treat it as you would any other release. You need a **trigger**, which may be a schedule, an alarm or a drop in measured results. A schedule is simple and spends effort in quiet months, while an alarm is only as good as your monitoring.

You also need a safe rollout. In **shadow mode** the new model scores live traffic and nobody acts on it, so you can compare it with the old one. A **canary** then gives it a small share of traffic, with a way back in one step. Recheck the cutoff too. The 2015 paper points out that a threshold set by hand may be invalid once the model updates on new data. Finally, record the data, code and settings behind every version, or you won't be able to explain a past decision.

Would you let retraining run without a person approving it? Automation is faster, and a person is more likely to notice that last night's training data was broken. The answer depends on what a bad model would cost you before someone spotted it.

## Who owns it

Name one person or team who receives the alarms, can retrain and can switch the model off. Give them a short runbook that says what happens while the model is off, such as falling back to a plain rule. People call the practice around all this **MLOps**, and it's the ordinary discipline of running a service with data and models added. It costs time every month, which belongs in the plan you approve and tends to be missing from the prototype's estimate.

## Worked example: a unit slip, then five months of drift

*This example is invented. The customers are generated by code with a fixed seed, and every number below can be reproduced with `python3 machine-learning/code/lesson7_drift.py`.*

**Skew first.** We train the churn model on 3,000 customers whose tenure is in months. On another 3,000 it has an AUC of 0.727. Now suppose the serving system sends tenure in days, which we simulate by multiplying the column by 30. Nothing raises an error. The same model on the same customers scores 0.621, a loss of 10.6 points.

An input check would have flagged it on the first batch. The PSI for tenure is 7.51 and the PSI for support tickets, which nobody touched, is 0.00.

**Then drift.** A second run trains on 4,000 customers and scores 3,000 new ones each month. From month 0 to month 5, average tenure halves, logins fall by about 40% and support tickets become a much weaker warning of churn. The original model is never changed. Its month 0 score differs from the 0.727 above because these are different customers.

| Month | AUC of the original model | PSI of tenure | PSI of logins |
| --- | --- | --- | --- |
| 0 | 0.756 | 0.00 | 0.01 |
| 1 | 0.720 | 0.01 | 0.04 |
| 2 | 0.697 | 0.06 | 0.09 |
| 3 | 0.647 | 0.15 | 0.22 |
| 4 | 0.639 | 0.29 | 0.36 |
| 5 | 0.611 | 0.49 | 0.44 |

The AUC starts falling in month 1, but with a 30-day label you'd learn that a month later. Both input scores pass 0.10 in month 3 and 0.25 in month 4, by which time the AUC is down 10.9 and then 11.7 points. Neither alarm was quick here.

**Pull the two drifts apart.** Because we built the data, we can apply one change at a time to the month 5 customers. We can also rank them by the true churn risk the generator used, which shows roughly the best any model could do with these four columns.

| What changed | Original model's AUC | Ranking by true risk | PSI of tickets |
| --- | --- | --- | --- |
| Only the mix of customers (data drift) | 0.696 | 0.696 | 0.00 |
| Only the link between tickets and churn (concept drift) | 0.646 | 0.677 | 0.00 |
| Both | 0.594 | 0.615 | 0.00 |

The first row is worth a pause. The AUC is well below 0.756, yet the old model ranks these customers as well as the true risk does, so retraining could hardly help. They're simply harder to tell apart. In the second row there's room to recover, and the PSI on tickets sees nothing, because the column is spread as before and only its meaning for churn has changed.

**Retrain.** We train a new model on the month 5 customers and their outcomes, then score both models on 3,000 fresh ones. The old model gets 0.594 and the new one 0.613, a gain of 1.9 points that takes it close to the 0.615 ceiling. It doesn't get back to 0.756. If you'd promised the launch number on the roadmap, this is the conversation you'd need to have.

## Where it goes wrong

- **No owner:** the model keeps running and nobody is paid to see it decline.
- **Watching only accuracy:** outcomes arrive late, so the first alarm comes long after the damage started.
- **Two feature code paths:** training and serving build the same column differently.
- **Retraining on broken data:** an upstream error becomes part of what the new model learns.
- **A loop nobody drew:** the model's actions remove the evidence that it was wrong.
- **No fallback:** someone needs to switch the model off and there's no rule to replace it.

## Run it yourself

This is the PSI function from `machine-learning/code/lesson7_drift.py`, which needs `import math`. Band edges come from the training values only, and the small floor avoids taking the logarithm of zero.

```python
def psi(expected, actual, bins=10):
    ordered = sorted(expected)
    edges = [ordered[int(len(ordered) * i / bins)] for i in range(1, bins)]

    def shares(values):
        counts = [0] * bins
        for v in values:
            counts[sum(1 for e in edges if v > e)] += 1
        return [max(c / len(values), 1e-4) for c in counts]

    e, a = shares(expected), shares(actual)
    return sum((ai - ei) * math.log(ai / ei) for ei, ai in zip(e, a))
```

A skew test can run before each release. The sketch below assumes you have two functions, one for each pipeline, and a sample of real requests.

```python
for request in sample_of_live_requests:
    assert train_features(request) == serve_features(request)   # same inputs, same numbers
```

It won't catch data that changes between serving and training, which is why logging the features you actually served matters. Log the score with them, and attach the outcome to the same record when it arrives.

## What to do next

- [ ] Ask, "If this model got worse next Tuesday, which alarm fires, who gets it, and what do they do?"
- [ ] Name the owner and write the fallback rule before launch.
- [ ] Get a test that shows training and serving build the same features.
- [ ] Monitor inputs, including missing values, as well as scores and outcomes.
- [ ] Find out the label delay, and agree what you'll watch while you wait.
- [ ] Write down what triggers retraining, how the new model is rolled out and how you roll it back.
- [ ] Decide which group your actions won't touch, so you can still see what would have happened.

## Related lessons

- [Measuring a model](./measuring-a-model.md): the scores you keep watching.
- [Data: features, labels, splits and leakage](./data-features-labels-and-leakage.md): the same discipline before launch.
- [Evaluation and observability](../evaluation-and-observability/README.md): monitoring for features built on a large language model.
- [Running an agent in production](../ai-agents/running-an-agent-in-production.md): limits, approvals and a kill switch for a system that acts.
- [Cost optimization](../cost-optimization/README.md): what models cost to run over their life.

## Sources

- D. Sculley and co-authors, Google, [*Hidden Technical Debt in Machine Learning Systems*](https://papers.nips.cc/paper_files/paper/2015/file/86df7dcfd896fcaf2674f757a2463eba-Paper.pdf), Advances in Neural Information Processing Systems 28, 2015: the abstract and section 1 (maintenance costs); section 2 (the CACE principle); section 3 (unstable data dependencies, including a correction to a mis-calibrated signal); section 4 (direct feedback loops, randomization and isolating data); section 5 (only a tiny fraction of code is learning or prediction); section 7 (manually set thresholds after model updates) (as of 2026-12-26).
- Martin Zinkevich, Google, [*Rules of Machine Learning: Best Practices for ML Engineering*](https://developers.google.com/machine-learning/guides/rules-of-ml): Rule #10 (silent failures and the stale table in Google Play); the "Training-Serving Skew" section with Rules #29, #32 and #37 (as of 2026-12-26).
- Google, Machine Learning Crash Course, [Production ML systems: Monitoring pipelines](https://developers.google.com/machine-learning/crash-course/production-ml-systems/monitoring): monitoring model age and metrics for data slices (as of 2026-12-26).
- João Gama, Indrė Žliobaitė, Albert Bifet, Mykola Pechenizkiy and Abdelhamid Bouchachia, [*A Survey on Concept Drift Adaptation*](https://eprints.bournemouth.ac.uk/22491/1/ACM%20computing%20surveys.pdf), authors' copy at Bournemouth University of the article in ACM Computing Surveys; section 2.1 (pages 4 and 5 of the copy): real concept drift as a change in the link between inputs and target, with or without a change in the inputs, virtual drift as a change in the inputs alone, and reliance on performance feedback (as of 2026-12-26).
- Bilal Yurdakul, [*Statistical Properties of Population Stability Index*](https://scholarworks.wmich.edu/dissertations/3208/), Western Michigan University dissertation, 2018, abstract: the definition of PSI's use, the 0.10 and 0.25 rules of thumb and the lack of reference to Type I or Type II error rates (as of 2026-12-26).
- The data, the unit slip, the five months of drift and every score are invented and come from `machine-learning/code/lesson7_drift.py` and `machine-learning/code/data.py`, which reproduce them and assert each quoted value.
