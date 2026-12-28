# Model families: linear models, trees and neural networks

*Part of [Machine learning for the product and technology leader](./README.md)*

*Last reviewed: 2026-12 · Volatility: medium*

<!-- voice: human -->

An engineer proposes a neural network for your churn table. It sounds modern, the budget has room, and you have a nagging sense that a simpler model might do the job. What should you ask? Ask what a plain linear model scores on the same data, because without that number nobody can say what the network is buying.

It helps to think in three families. A **linear model** adds up weighted facts, along the lines of "each support ticket adds this much risk". A **tree model** asks a chain of yes-or-no questions. A **neural network** stacks layers of weighted sums with bends between them. Each can find a different shape of pattern. The family you pick sets how well you can explain a decision, what the model costs to run and how much data it wants.

## What each family can see

```mermaid
flowchart TB
  D["Your data"] --> Q{"What kind?"}
  Q -->|"Rows and columns<br/>(customers, orders, sensors)"| T["Start with a LINEAR model<br/>then TREE ENSEMBLES<br/>(forest, boosting)"]
  Q -->|"Text, images, audio"| N["NEURAL NETWORK<br/>start from a pre-trained one"]
  T --> E{"Must you explain<br/>each decision?"}
  E -->|"yes"| L["Linear model or a<br/>small tree"]
  E -->|"no"| B["Try boosted trees<br/>as the model to beat"]
```

A model can only find patterns its shape allows, in the way a ruler can't draw a circle however carefully you hold it. That's why the choice of family comes before any tuning. The diagram is a starting order, and your own comparison on your own data overrides it.

## Linear models

A linear model scores a case as a weighted sum of its features plus a starting value. In the [lesson 3](./training-loss-and-gradient-descent.md) churn model the weight on tickets is positive and the weight on tenure is negative, and you can check both against common sense. It's quick to train and cheap to run. **Logistic regression** is the version for yes-or-no questions.

Its limit is that each feature pushes the score the same way at every level. It can't learn that tickets matter only for new customers unless someone builds that combined feature by hand. It can also overfit when there are many columns, so keep the regularization from [lesson 4](./generalization-overfitting-and-bias-variance.md). On calibration, the scikit-learn guide says logistic regression is more likely to return well calibrated predictions by itself, under conditions where the model suits the data and the regularization is tuned.

## Trees and their ensembles

A **decision tree** splits the cases on a question such as "two or fewer tickets in 90 days?", then splits each group again, until each leaf holds similar cases and the share of them that left. The scikit-learn guide lists why people like them: they're simple to read, they need little data preparation and you can draw one. It also lists the catch. A tree can grow complex enough to memorize, and a small change in the data can produce a completely different tree.

The fix is to use many trees. A **random forest** grows each tree on a random sample of the rows and lets each split consider a random subset of the columns. It then combines their answers, so some of their separate errors cancel. Leo Breiman's paper on the method is from 2001. **Gradient boosting** builds trees one after another, each trained to correct the errors the earlier ones still make. The scikit-learn guide points to a 2001 paper by Jerome Friedman as the seminal work. XGBoost is a well-known implementation; its authors reported that 17 of the 29 winning solutions published on Kaggle's blog during 2015 used it. What you give up with either is the single readable tree.

How good are they on tables? At the NeurIPS conference in 2022, Grinsztajn, Oyallon and Varoquaux compared methods on 45 datasets. They found that tree-based models remained state of the art on medium-sized data, around 10,000 samples. That result is now several years old, and newer work complicates it. **TabPFN** is one example, a model pre-trained on large synthetic collections of tabular tasks. In a late-2025 report on version 2.5, its own developers, Prior Labs, say it substantially outperforms tuned tree-based models on the TabArena benchmark. Treat that as a vendor's claim about its own product. The **TabArena** benchmark, published at NeurIPS 2025, finds gradient-boosted trees still strong contenders, deep learning methods caught up when given more time and ensembling, and foundation models excelling on smaller datasets. So keep boosted trees as a model to beat, and be ready for something else to beat them on your data.

## Neural networks

A **neural network** is a stack of layers. Each unit takes a weighted sum of the layer before and passes it through a bend called an **activation function**. Without the bends, the whole stack would collapse into one linear model. The layers between input and output are **hidden layers**, and nobody tells them what to detect. A 1986 paper on the training method reports that hidden units come to represent important features of the task.

That ability is why neural networks are the family to reach for with text, images and audio, where nobody can write the useful columns by hand. The price is data, compute and decisions that are hard to explain. You can dodge much of the data cost by starting from a network someone has already trained. A large language model is a very large neural network of a particular design, as [What an LLM actually is](../llms/what-is-an-llm.md) explains. Two other modules go further, into how these networks handle numbers in bulk ([Tensors](../tensors/README.md)) and how they read images ([convolutional networks](../cnns/README.md)).

## Backpropagation in two passes

A network is trained with the same loop as before. The hard part is working out the slope for a weight buried several layers deep, and **backpropagation** is how that's done. David Rumelhart, Geoffrey Hinton and Ronald Williams described the procedure in *Nature* in 1986.

The *forward pass* pushes an input through the layers to get a prediction, saving each layer's output along the way. The *backward pass* starts with the slope of the loss at the output and uses the chain rule from calculus to carry it back one layer at a time. At each weight, the slope is the slope arriving from the layer above times the value that went into the weight. Libraries do this for you, so you're unlikely to need to write it.

## Choosing a family

These first choices are this lesson's judgment. Each is somewhere to start, and a comparison on held-back data decides.

| Situation | A first choice | What you give up |
| --- | --- | --- |
| A customer or transaction table | Logistic or linear regression, then boosted trees | Boosted trees are harder to explain |
| Few rows and many columns | A regularized linear model | Interactions you didn't build in |
| You must give reasons for each decision | A linear model or a small tree | Possibly some accuracy |
| Interactions matter and you can't name them | A tree ensemble | A readable rule |
| Free text, images or speech | A pre-trained neural network | Explanation, and some control over what it learned |

## Worked example: when the shape of the model decides

*This example is invented. The data is generated by code with a fixed seed, and every number can be reproduced with `python3 machine-learning/code/lesson6_model_families.py`.*

**Data A, the churn table.** These are the training and test customers from [lesson 5](./measuring-a-model.md), 4,000 of each. We compare two models by AUC on the test customers.

| Model | AUC |
| --- | --- |
| Logistic regression | 0.760 |
| Decision tree, depth 4 | 0.704 |

The plain linear model wins. That is partly rigged, and you should know it: we generated the churn data from a weighted sum, so a weighted sum fits it well. What carries over to real data is the habit of trying the cheap model first.

**Data B, an interaction.** Each case has two numbers between −1 and 1, and the label is 1 when they have the same sign. Neither number says anything alone. We flip 5% of the labels as noise, train on 300 cases and test on 400.

| Model | Accuracy on the 400 test cases |
| --- | --- |
| Logistic regression | 47.25% |
| Decision tree, depth 5 | 90.75% |
| Neural network, 6 hidden units, 25 parameters | 89.5% |

The linear model is guessing, because "same sign" can't be written as a sum of the two numbers. The tree and the network both find it. The network's training loss fell from 0.911 to 0.217 over 800 steps. A tree limited to depth 3 reaches only 81%, because a tree picks one question at a time and here no single first question helps much. The scikit-learn guide names this kind of problem, called exclusive or (XOR), as one that decision trees don't express easily.

Would you have guessed from the accuracy of 47.25% that the problem was easy? It's tempting to conclude that the data holds no signal, when the signal is there and the model can't see it.

## Where it goes wrong

- **A deep network on a small table:** cost and upkeep rise while accuracy may not.
- **A linear model on interacting inputs:** it reports a weak result, and the team concludes the problem is hard.
- **Complexity creep:** each extra piece adds a little accuracy and another thing to maintain.
- **No reasons to give:** someone asks why a person was refused, and the model can't say.
- **Benchmark chasing:** a family wins a public comparison on data unlike yours.
- **Scores read as probabilities:** a model ranks well and reports numbers that are off, so check [calibration](./measuring-a-model.md) before you use them.

Feature importance charts help with explanation, but they summarize a model's behaviour across cases. Don't present one to a customer as the reason for their decision.

## Run it yourself

The backward pass for the small network lives in `machine-learning/code/mlp.py`. Read it next to the two passes described above.

```python
def gradients(self, rows, labels):
    n = len(rows)
    g_w1 = [[0.0] * len(self.w1[0]) for _ in self.w1]
    g_b1 = [0.0] * len(self.b1)
    g_w2 = [0.0] * len(self.w2)
    g_b2 = 0.0
    for x, y in zip(rows, labels):
        h, p = self.forward(x)                                 # forward pass, keeping hidden values h
        d_out = p - y                                          # slope of the loss at the output
        for j, a in enumerate(h):
            g_w2[j] += d_out * a / n                           # output weights
            d_hidden = d_out * self.w2[j] * (1 - a * a)        # pass the slope back through tanh
            g_b1[j] += d_hidden / n
            for i, v in enumerate(x):
                g_w1[j][i] += d_hidden * v / n                 # hidden weights
        g_b2 += d_out / n
    return g_w1, g_b1, g_w2, g_b2
```

Hand-written gradients are easy to get wrong, so the lesson code checks a few of them. It nudges one weight up and down by a tiny amount, measures how the loss moves and compares that with the backward pass. Here the two agree to about 2 parts in 10 billion. For real work use a library, such as scikit-learn for linear models and tree ensembles, or a deep learning library that computes gradients for you.

## What to do next

- [ ] Fit the simplest model first and record its score on held-back data.
- [ ] Ask how much the chosen model beats it by, and whether that gain pays for the extra cost.
- [ ] Ask whether each decision must be explained, and to whom.
- [ ] Get the training cost, serving cost and response time for each candidate.
- [ ] Check calibration if anyone will read the score as a probability.
- [ ] Ask whether a pre-trained model could replace training your own.

## Related lessons

- [Training: loss and gradient descent](./training-loss-and-gradient-descent.md): the loop these models learn by.
- [Generalization](./generalization-overfitting-and-bias-variance.md): why combining trees reduces variance.
- [What an LLM actually is](../llms/what-is-an-llm.md): a very large neural network.
- [Choosing a model](../llms/choosing-a-model.md): the same kind of decision for language models.
- [Build, buy, or fine-tune](../generative-ai/build-buy-or-fine-tune.md): when to start from someone else's trained network.

## Sources

- scikit-learn 1.10.0 user guide, [1.10. Decision Trees](https://scikit-learn.org/stable/modules/tree.html): the listed advantages and disadvantages, including overfitting, instability and XOR as a hard concept (as of 2026-12-26).
- scikit-learn 1.10.0 user guide, [1.11. Ensembles](https://scikit-learn.org/stable/modules/ensemble.html): section 1.11.1 on gradient-boosted trees and the pointer to Friedman's 2001 paper; section 1.11.2.1 on random forests, their two sources of randomness and sequential boosting (as of 2026-12-26).
- Leo Breiman, [*Random Forests*](https://www.stat.berkeley.edu/~breiman/randomforest2001.pdf), author's manuscript dated January 2001, pages 1 and 2: the definition of a random forest (as of 2026-12-26).
- Tianqi Chen and Carlos Guestrin, [*XGBoost: A Scalable Tree Boosting System*](https://arxiv.org/pdf/1603.02754), arXiv:1603.02754v3, presented at the 2016 Knowledge Discovery and Data Mining (KDD) conference; page 1: 17 of 29 Kaggle winning solutions in 2015 used XGBoost (as of 2026-12-26).
- Léo Grinsztajn, Edouard Oyallon and Gaël Varoquaux, [*Why do tree-based models still outperform deep learning on typical tabular data?*](https://proceedings.neurips.cc/paper_files/paper/2022/hash/0378c7692da36807bdec87ab043cdadc-Abstract-Datasets_and_Benchmarks.html), NeurIPS 2022 Datasets and Benchmarks Track; abstract: 45 datasets, trees state of the art on medium-sized data of about 10,000 samples (as of 2026-12-26).
- Prior Labs Team, [*TabPFN-2.5: Advancing the State of the Art in Tabular Foundation Models*](https://arxiv.org/pdf/2511.08667), arXiv:2511.08667v2, report dated 6 November 2025; the abstract on page 1 for the claim against tuned tree-based models on TabArena, and the introduction on page 2 for pre-training on large synthetic distributions of tabular tasks (as of 2026-12-26).
- Nick Erickson and co-authors, [*TabArena: A Living Benchmark for Machine Learning on Tabular Data*](https://arxiv.org/pdf/2506.16791), arXiv:2506.16791v4, NeurIPS 2025 Datasets and Benchmarks Track; page 1 abstract (as of 2026-12-26).
- David E. Rumelhart, Geoffrey E. Hinton and Ronald J. Williams, [*Learning representations by back-propagating errors*](https://www.cs.toronto.edu/~hinton/absps/naturebp.pdf), Nature 323, 1986, page 533: the procedure, and hidden units coming to represent important features (copy on Hinton's University of Toronto page, as of 2026-12-26).
- scikit-learn 1.10.0 user guide, [1.16. Probability calibration](https://scikit-learn.org/stable/modules/calibration.html): logistic regression and well calibrated predictions, with a well specified model and tuned regularization (as of 2026-12-26).
- The data, models and scores are invented and come from `machine-learning/code/lesson6_model_families.py`, `machine-learning/code/mlp.py` and `machine-learning/code/tree.py`, which reproduce them and assert each quoted value.
