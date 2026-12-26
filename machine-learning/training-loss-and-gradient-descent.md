# Training: loss and gradient descent

*Part of [Machine learning for the product and technology leader](./README.md)*

*Last reviewed: 2026-10 · Volatility: medium*

<!-- voice: human -->

Your team asked for another week of training, and the status note says the model is "still learning". You're the one who decides whether that week is worth it, and you can't tell from the note whether the model improved on Tuesday or stopped improving the week before. There is a chart that answers this, and reading it takes a few minutes once you know what training is doing.

Training is a loop with four steps. The model makes predictions on past cases, a **loss** function turns its mistakes into one number, and the loop works out which way to nudge each parameter to lower that number. Then it nudges them a small step, and it repeats until the number stops falling, or until someone stops it. The nudging method is **gradient descent**, where the *gradient* is the slope of the loss for each parameter and the size of the step is set by the *learning rate*. A large language model is trained with a far bigger version of the same idea, which is why this small loop is worth understanding.

## Walking downhill in fog

Picture a hiker on a hillside in thick fog. She can't see the valley, but she can feel the slope under her feet, so she takes a step downhill, feels the slope again and takes another.

```mermaid
flowchart LR
  P["1 Predict<br/>run the model<br/>on training rows"] --> L["2 Loss<br/>one number:<br/>how wrong"]
  L --> G["3 Gradient<br/>which way is down,<br/>for every parameter"]
  G --> U["4 Update<br/>step each parameter<br/>by learning rate × slope"]
  U --> P
  U -. "stop when the curve flattens" .-> D["Trained model"]
```

The height of the ground is the loss, and each parameter is a direction she can walk in. The picture breaks in one place. A hiker has two directions to think about, while a model may have millions of parameters, and a single step moves all of them at once, each by its own slope.

## The loss decides what gets learned

A loss scores one prediction against what really happened, and training tries to shrink the average over all the training rows. Lower is better. The choice of loss looks technical, but it's a product decision, because the model will chase whatever the loss rewards.

**Squared error** suits numbers such as a price forecast. A miss of 10 scores 100 and a miss of 5 scores 25, so one large miss hurts as much as four of the smaller ones. **Log loss** suits probabilities, and it measures how surprised the model was by the truth. A model that gave a 2% chance to something that then happened scores about 3.91 on that case, while a model that shrugged and said 50% scores 0.693. You can also write a loss that carries business costs, so that a missed churner counts more than a wasted retention offer. [Lesson 5](./measuring-a-model.md) shows a way to apply those costs after training instead, which lets you change them without training again.

## One parameter, step by step

The smallest training run has a single parameter, `w`. Say the loss is the squared distance from the best value, which is 3. The slope at any point is `2 × (w − 3)`, and with a learning rate of 0.1 each step moves `w` against the slope by a tenth of it. The table rounds to two decimals.

| Step | `w` | Slope | New `w` |
| --- | --- | --- | --- |
| 0 | 0.00 | −6.00 | 0.60 |
| 1 | 0.60 | −4.80 | 1.08 |
| 2 | 1.08 | −3.84 | 1.46 |
| 3 | 1.46 | −3.07 | 1.77 |
| 4 | 1.77 | −2.46 | 2.02 |

The steps shrink without anyone asking them to, because the slope gets flatter as `w` approaches 3. After five steps it still hasn't arrived, which is normal. Training gets close and then someone decides that close is enough.

## The learning rate

The learning rate multiplies every step, and you choose it before training starts. Google's machine learning crash course puts the two failures simply. Set it too low and the model can take a long time to converge. Set it too high and the model never converges, because the loss bounces around or keeps rising. Somewhere between is a rate that falls fast and then flattens, and each model and dataset has its own.

Two more words show up in status notes. An **epoch** is one pass over all the training rows. A **mini-batch** is a small group of rows that the model learns from before it updates, so one epoch can hold many updates. Mini-batches make the loss curve noisier, and they let you train on data that would be too large to process in one go. Some optimizers also adjust step sizes for you. Adam is a well-known one, and the paper that introduced it says it computes "individual adaptive learning rates for different parameters". You still set a starting rate.

## Reading the loss curve

Ask to see the loss plotted against epochs, once for the training rows and once for validation rows that the model doesn't learn from. These readings are this lesson's judgment about what to try first, so treat them as leads to check.

| What you see | What it may mean | What to try |
| --- | --- | --- |
| Both fall, then flatten together | Training has converged | Stop; more epochs buy little |
| Both still falling at the end | Stopped early, or the rate is low | Train longer, or raise the rate |
| The loss swings up and down, or rises | The rate is too high, or the data has a problem | Lower the rate and check the inputs |
| Training falls while validation rises | The model is memorizing the training rows | See [lesson 4](./generalization-overfitting-and-bias-variance.md) |
| Flat from the start | A bug, a tiny rate, or inputs with no signal | Check the data pipeline |

When nothing makes sense, there's a debugging move your team can use. Google's course suggests cutting the training data down to a tiny number of examples you trust and checking that the model converges on those. Then they add data back until the trouble reappears.

## Worked example: training a churn model

*This example is invented. The 4,000 customers are generated by code with a fixed seed, and every number below can be reproduced with `python3 machine-learning/code/lesson3_gradient_descent.py`. None of it is real customer data.*

We train a logistic regression, which is a weighted sum turned into a probability, on the churn data from [lesson 1](./what-machine-learning-is.md). It has one weight for each of four columns, plus one starting value called the bias. We learn from 3,000 customers and hold back 1,000. The columns are standardized using the training rows only, as [lesson 2](./data-features-labels-and-leakage.md) describes, with a learning rate of 0.5 for 150 epochs. All rows go into every update, so one epoch is one step.

| After this many epochs | Loss on 3,000 training rows | Loss on 1,000 held-back rows |
| --- | --- | --- |
| 1 | 0.636 | 0.638 |
| 10 | 0.453 | 0.466 |
| 150 | 0.403 | 0.424 |

The loss started near the shrug value of 0.693, fell fast and then flattened; by epoch 100 it already read 0.403. A model that predicts the average churn rate for everyone scores 0.482 on the held-back rows, so ours learned something real. Both curves fell together, which is what you want to see. We only watched the held-back rows here and chose nothing from them. In a real project you'd watch a validation set and keep the test rows for the end.

The weights are readable, which is one reason to start with a model like this.

| Column (standardized) | Weight | Reading |
| --- | --- | --- |
| tenure_months | −0.70 | Longer-standing customers cancel less |
| tickets_90d | +0.69 | More support tickets go with more cancellations |
| logins_30d | −0.41 | More logins go with fewer cancellations |
| monthly_spend | +0.13 | A small effect |

If we flag customers whose predicted risk is at least the training churn rate of 18%, balanced accuracy on the held-back rows is 67.4%, against 58.9% for the hand-written rule in lesson 1.

Now keep the data, model and code, and change only the learning rate.

| Learning rate | What happened |
| --- | --- |
| 0.01 | After 150 epochs the training loss is 0.563, still far from done |
| 0.5 | After 150 epochs it is 0.403 |
| 60 | Over 20 epochs it swings between 0.92 and 3.69; in the last 5 it still moves between 0.94 and 2.23 |

One number decided whether the run worked. So when a run fails, "we tried it and ML didn't work" is too early a conclusion until someone has tried a different rate.

## What training costs

Three things multiply together: the number of training rows, the number of parameters, and the number of passes, including every repeat run while the team tunes settings. Our churn model trains on a laptop. A large language model runs a similar loop over vastly more text and parameters, which is why [What an LLM actually is](../llms/what-is-an-llm.md) treats training as its own, very expensive stage.

That gives you choices with costs attached. A search over several learning rates spends compute up front to avoid a long bad run. Training longer keeps lowering the training loss and can raise the validation loss. So teams use *early stopping*, which ends the run when validation stops improving and gives up any gain that might have come later. Starting from a model someone else trained and adjusting it is far cheaper than training from nothing, though you inherit whatever it learned. [Build, buy, or fine-tune](../generative-ai/build-buy-or-fine-tune.md) covers that decision.

## Where it goes wrong

- **Divergence:** the rate is too high and the loss grows until it's huge. A loss of `nan` ("not a number") can also come from bad input values, so check the data as well as the rate.
- **A silent stall:** the loss barely moves, because the rate is tiny or a pipeline bug feeds the model nonsense.
- **The wrong objective:** the loss is easy to compute and doesn't match what the product needs. The model improves the number and nothing else.
- **A run nobody can repeat:** no fixed random seed and no record of settings, so a good result can't be reproduced and a bad one can't be debugged.
- **Watching one curve:** the training loss looks wonderful while the validation loss climbs.

## Run it yourself

This is the whole loop for logistic regression, from `machine-learning/code/lesson3_gradient_descent.py`. The `err` line is the heart of it, since for this model the gradient comes down to prediction minus truth, multiplied by the input.

```python
def train_logistic(rows, labels, lr=0.5, epochs=150):
    n, d = len(rows), len(rows[0])
    weights, bias, curve = [0.0] * d, 0.0, []
    for _ in range(epochs):
        grad_w, grad_b = [0.0] * d, 0.0
        for x, y in zip(rows, labels):
            err = sigmoid(sum(w * v for w, v in zip(weights, x)) + bias) - y   # prediction minus truth
            for j in range(d):
                grad_w[j] += err * x[j]
            grad_b += err
        weights = [w - lr * g / n for w, g in zip(weights, grad_w)]           # step downhill
        bias -= lr * grad_b / n
        curve.append(log_loss(weights, bias, rows, labels))
    return weights, bias, curve
```

A network with several layers needs more work to get its gradient. The method is called **backpropagation**, and [lesson 6](./model-families.md) writes it out by hand for a small network. The [Tensors module](../tensors/automatic-differentiation.md) shows how libraries do it for you.

## What to do next

- [ ] Ask for training and validation loss on one chart for every run you're asked to approve.
- [ ] Ask what the loss rewards, and whether that matches the product goal.
- [ ] Ask which learning rates were tried.
- [ ] Ask that the random seed, data version and settings are recorded with each run.
- [ ] Find out what one run costs and how often the team expects to repeat it.
- [ ] Ask whether starting from an existing model would do.

## Related lessons

- [Generalization: overfitting and the bias–variance tradeoff](./generalization-overfitting-and-bias-variance.md): what the validation curve is for.
- [Measuring a model](./measuring-a-model.md): from a loss to a decision.
- [Model families](./model-families.md): backpropagation for a small neural network.
- [What an LLM actually is](../llms/what-is-an-llm.md): training and inference at a very large scale.
- [Cost optimization](../cost-optimization/README.md): where model spend goes.

## Sources

- scikit-learn 1.10.0 user guide, [1.17. Neural network models (supervised)](https://scikit-learn.org/stable/modules/neural_networks_supervised.html), sections 1.17.2 "Classification" and 1.17.5 "Algorithms": the gradient descent update with the learning rate as the step size, gradients calculated by backpropagation, log loss (cross-entropy) for classification, and Adam as an optimizer that adjusts update sizes from adaptive estimates (as of 2026-12-26).
- Google, Machine Learning Crash Course, [Linear regression: Hyperparameters](https://developers.google.com/machine-learning/crash-course/linear-regression/hyperparameters): the effect of a learning rate that is too low or too high, the ideal rate depending on the problem, mini-batch gradient descent and the definition of an epoch (as of 2026-12-26).
- Google, Machine Learning Crash Course, [Overfitting: Interpreting loss curves](https://developers.google.com/machine-learning/crash-course/overfitting/interpreting-loss-curves): lowering the rate for an oscillating curve, bad input values as a cause of a sharp rise, rising test loss as a sign of overfitting, and debugging on a tiny set of trusted examples (as of 2026-12-26).
- Diederik P. Kingma and Jimmy Ba, [*Adam: A Method for Stochastic Optimization*](https://arxiv.org/pdf/1412.6980), arXiv:1412.6980v9, published at the International Conference on Learning Representations 2015; page 1: "individual adaptive learning rates for different parameters" (as of 2026-12-26).
- The churn data, weights, losses and learning-rate results are invented and come from `machine-learning/code/lesson3_gradient_descent.py`, which reproduces them and asserts each quoted value. The log-loss figures 0.693 and 3.91 are derived: they are the natural logarithm of 2 and of 50.
