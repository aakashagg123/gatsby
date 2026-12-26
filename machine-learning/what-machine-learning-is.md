# What machine learning is, and when to use it

*Part of [Machine learning for the product and technology leader](./README.md)*

*Last reviewed: 2026-10 · Volatility: medium*

<!-- voice: human -->

A roadmap review ends with someone asking whether "we can add some AI to churn". Nobody asks what that means, so it goes on the plan as one line. Three months later the team has a model, a dashboard and a number, 80%, and nobody can say whether 80% is good. Nobody ever scored the simplest alternative, so there is nothing to compare it with. This lesson is about the conversation that should have happened in that review.

Machine learning (ML) builds a decision from examples instead of from rules. You show a program past cases whose outcomes you know, it adjusts itself until its answers match those outcomes, and then it applies what it found to new cases. Tom Mitchell's lecture slides at Carnegie Mellon University give a definition that works well as a test. Machine learning, in his words, studies algorithms that improve their performance P at some task T with experience E, and a well-defined learning task names all three. If you can't name the task, the experience and the measure, you don't have an ML problem yet.

## Two ways to build the same decision

```mermaid
flowchart LR
  subgraph RULES["Rules: a person writes the logic"]
    R1["Domain expert<br/>writes the rule"] --> R2["Program"]
    R3["New case"] --> R2
    R2 --> R4["Answer"]
  end
  subgraph LEARN["Learning: the logic is found from data"]
    L1["Past cases<br/>with known outcomes"] --> L2["Training<br/>adjust the model<br/>until it fits"]
    L2 --> L3["Model"]
    L5["New case"] --> L3
    L3 --> L6["Prediction"]
  end
```

Both sides produce the same kind of output: an answer for a new case. What differs is who wrote the logic. On the left a person did, so the logic is exact, cheap to run and easy to audit, but someone has to understand the problem well enough to write it down. On the right the data did, which lets the model find patterns nobody could state, and it also makes the data part of the logic. A badly labelled history or a missing group of customers changes the decision as surely as a bug in a rule would, which is why data quality becomes a product concern the moment you choose to learn.

The picture breaks in one place that matters. A person who writes a rule can explain it. A learned model may not be able to explain itself in the terms a customer or a regulator wants, and you find that out on the day someone asks why.

## The three parts you should be able to point at

Every learned system has data, a model and an objective. The data is the past cases, and each case has *features*, the facts you know at the moment you predict, such as how long a customer has subscribed, and many cases also have a *label*, the outcome you want to predict, such as "cancelled within 30 days". The model is a function with adjustable numbers called *parameters*. A tiny model may have two, while a large language model (LLM) has billions. The objective is a score of how wrong the model is, and training turns the parameters to improve that score.

The objective deserves close attention, because the model chases whatever you score, even when that isn't what you meant. Score a recommender on clicks and it will find you clicks, whether or not customers end up happier. *Training* sets the parameters, slowly and in advance. *Inference* uses the finished model on each new case, quickly and on every request. [What an LLM actually is](../llms/what-is-an-llm.md) shows the same split at a much larger scale.

## Four ways a machine learns

| Kind | What the data looks like | Example | Where you meet it |
| --- | --- | --- | --- |
| **Supervised** | Cases with labels | Customer history with "cancelled" or "stayed" | Churn, fraud, price and demand forecasts |
| **Unsupervised** | Cases with no labels | Raw purchase logs | Grouping customers into segments, finding outliers |
| **Self-supervised** | The data supplies its own labels | Text where the model predicts the next word | The first stage of training a language model |
| **Reinforcement** | A score for actions over time | A reward for winning a game | Game play, robotics, tuning a model with human feedback |

Supervised learning, the kind behind churn, fraud and forecasting models, carries a cost that is easy to underestimate. Labels take money and time, because someone has to record each outcome and the outcome has to arrive. A 30-day churn label doesn't exist until 30 days have passed, so your newest customers are always the least labelled. Language models sidestep this by learning mostly through self-supervision, where the next word of real text is the label, which is why their training data could grow so large. Later stages add human-written examples and feedback, as the [LLMs](../llms/README.md) track explains.

## Rules, a trained model or an LLM

| If the situation is... | Reach for | Why |
| --- | --- | --- |
| The logic fits on a page and rarely changes | **Rules** | Exact, cheap, easy to audit and explain |
| Many weak signals, recorded outcomes, structured data, a score or a category as the answer | **A model trained on your data** | It finds weights no one could write by hand |
| Free text, images or speech, no labelled history, wording that varies | **A pre-trained model such as an LLM**, steered by prompts or retrieval | It already learned language or vision from far more data than you have |
| High stakes and a duty to explain every decision | **Rules first.** A model may advise, with a person deciding | Auditability is a feature you can lose |

Four questions help you place a problem in one of these rows. Can someone write the rule? If an expert can state it on a page, write it, and keep it as your baseline even if you build a model later. Do you have recorded outcomes? A trained model needs many past cases with known results, and without them you're choosing between a pre-trained model and a plan to start collecting. What does a wrong answer cost, and can a person check it before it lands? A poor film suggestion costs a click, while a poor credit decision costs a customer and may break a law. And will the world change under the model? One trained on last year's customers can fail on this year's, which is the subject of [lesson 7](./ml-in-production.md).

Martin Zinkevich's *Rules of Machine Learning*, published by Google, opens with Rule #1: "Don't be afraid to launch a product without machine learning." His reasoning is blunt: "Machine learning is cool, but it requires data." He adds that if you think machine learning will give you a 100% boost, "a heuristic will get you 50% of the way there." The same guide also warns against the opposite mistake. Rule #3 says a simple heuristic gets a product out the door, but "a complex heuristic is unmaintainable," and that once you have data you should move to ML. So the rules you write first are a starting point and a measuring stick, and they stop being worth it when they turn into a tangle of exceptions.

Once you've chosen an LLM, the next decision, between prompting, retrieval and fine-tuning, lives in [Prompting vs. RAG vs. fine-tuning](../llms/prompting-vs-rag-vs-finetuning.md) and [Build, buy, or fine-tune](../generative-ai/build-buy-or-fine-tune.md). This lesson sits one step earlier and asks whether the problem needs a learned model at all.

## Worked example: a rule, a learned rule and doing nothing

*This example is invented. The 4,000 customers are generated by code with a fixed seed, so every number here can be reproduced with `python3 machine-learning/code/lesson1_rules_vs_learning.py`, and none of it is real customer data.*

A subscription company wants to know which customers will cancel in the next 30 days, and about 18% of them do: 727 of 4,000. We have 4,000 customers, and we use 3,000 to learn from and hold back 1,000 for testing.

We compare three approaches with one score, **balanced accuracy**. It is the average of two rates: the share of cancelling customers we catch, and the share of staying customers we leave alone. A program that flags nobody scores exactly 50% on it, because it catches no one and leaves everyone alone. Plain accuracy would give that same do-nothing program about 81% on this test set, since about 81% of the test customers stay, and that number hides the fact that it catches nobody; [lesson 5](./measuring-a-model.md) goes deeper on why.

| Approach | Where the logic came from | Balanced accuracy on the 1,000 test customers |
| --- | --- | --- |
| Do nothing (predict that nobody cancels) | No logic at all | 50.0% |
| Hand-written rule: "3 or more support tickets in 90 days" | A product manager's instinct | 58.9% |
| Learned rule: the best single yes-or-no cut found by searching the data | The data | 59.7% |

The search picked the same column the manager picked, tickets in the last 90 days, and chose "2 or more" instead of "3 or more". It beat the instinct by under a point. If you stopped here you might conclude that ML isn't worth the trouble on this problem, and for a single cut on a single column you'd be right.

The payoff comes from combining weak signals. [Lesson 3](./training-loss-and-gradient-descent.md) trains a model on all four columns at once and flags customers whose predicted risk is at least the training churn rate of 18%. It scores 67.4% on the same test, 8.5 points above the hand-written rule. Nobody would write that rule by hand, because its weights have no natural round numbers. One honest caveat: we generated this data from a weighted sum of four columns, so combining them was bound to win here. On your own data you won't know in advance, and the baseline is how you find out.

## Worked example: train a classifier, or call an LLM?

*This example is invented. The ticket volume, the token counts, the labelling time and the hourly rate are assumed. The prices are Anthropic's list prices as of 26 December 2026 and will change.*

Say your support team wants new tickets routed into one of 12 queues, and you get about 300,000 tickets a month. Two designs are on the table: one sends each ticket to an LLM with the list of queues and asks for one queue name back. The other labels a few thousand past tickets and trains a classifier.

Start with the LLM bill, and assume each call sends 600 input tokens (the instructions, the queue list and the ticket) and gets 10 output tokens back. Count your own with a real prompt before you trust any of this.

1. **Small model:** Claude Haiku 5.5 lists $0.10 per million input tokens and $0.50 per million output tokens for prompts up to 100,000 tokens. One ticket costs 600 × $0.10 ÷ 1,000,000 = $0.00006 for input plus 10 × $0.50 ÷ 1,000,000 = $0.000005 for output, which is $0.000065. A month is 300,000 × $0.000065 = **$19.50**.
2. **Larger model:** Claude Sonnet 5.5 lists $2 and $10 per million. One ticket costs 600 × $2 ÷ 1,000,000 = $0.0012 plus 10 × $10 ÷ 1,000,000 = $0.0001, which is $0.0013. A month is 300,000 × $0.0013 = **$390**.

For the trained classifier, assume you label 6,000 past tickets at 20 seconds each, paid at $30 an hour. That's 6,000 × 20 = 120,000 seconds, or about 33.3 hours, so about **$1,000** before anyone writes a line of training code. It then needs somewhere to run, an owner and retraining as the queues change.

At this volume the API bill is small next to the labelling bill, so money doesn't decide it. What decides it is how often each design sends a ticket to the wrong queue, how fast it answers, and whether your data terms allow sending tickets to a vendor. You can only learn the first of those by measuring, which means both designs need a labelled test set. Assume 600 labelled tickets for that, about $100 at the same rate. The labels don't go away when you choose an LLM; they shrink from a training set to a test set.

Now change one assumption: a marketplace with 30 million tickets a month pays 30,000,000 × $0.000065 = **$1,950** a month on the small model and 30,000,000 × $0.0013 = **$39,000** on the larger one. At that scale the larger model's bill is a real line item, and a trained classifier, or a small model you've shown is accurate enough, starts to pay for its labels. Anthropic also lists a Batch API at half these prices for work that can wait, which suits a nightly backfill better than live routing.

This comparison is a simplification: it ignores retries, the people who fix misrouted tickets, and the engineering time on either side. It still shows the shape of the decision. The cost of an LLM call scales with volume and with model size, while the cost of a trained model sits mostly up front in labels and upkeep.

## Where it goes wrong

- **ML where a rule would do:** the team builds a model for logic one analyst could write in an hour. The upkeep and the risk arrive, and the gain doesn't.
- **No baseline:** the model scores 80% and nobody knows whether that's good, because nobody scored the simple rule or doing nothing on the same test.
- **Labels that never arrive:** the project starts without a plan to record outcomes, and the first usable label lands after the budget is spent.
- **An objective that isn't the goal:** the model is scored on clicks while the product wanted satisfied customers, so it delivers more clicks.
- **An LLM chosen on the demo:** ten hand-picked tickets route perfectly, so nobody builds the 600-ticket test set, and the error rate on real traffic stays unknown.
- **A model treated as finished:** it launches, nobody owns it, and it decays in the ways [lesson 7](./ml-in-production.md) describes.

## Run it yourself

The smallest learner is a search, and this function, from `machine-learning/code/lesson1_rules_vs_learning.py`, tries every column, every cut point and both directions, and keeps the rule with the best balanced accuracy. The program is the search, and the rule is what it found.

```python
def learn_stump(rows, labels):
    best = (-1, None)
    for f in range(len(rows[0])):                      # every column
        for cut in sorted({r[f] for r in rows}):       # every cut point seen in the data
            for sign in (1, -1):                       # "at least" and "at most"
                pred = [1 if sign * (r[f] - cut) >= 0 else 0 for r in rows]
                score = balanced_accuracy(pred, labels)
                if score > best[0]:
                    best = (score, (f, cut, sign))
    return best[1]
```

Real training works the same way in spirit: define a score, search for the parameters that improve it, and stop. A decision stump can afford to try every option. A model with millions of parameters can't, so it follows the slope of the score instead, as [lesson 3](./training-loss-and-gradient-descent.md) shows. Three habits from this file carry over to real projects. Score on rows the model never saw. Fix the random seed, so a change in score means a change in the model. And run the baseline through the same scoring code as the model, or the comparison means nothing.

## What to do next

- [ ] Write the task, the data and the score in one sentence each before anyone builds.
- [ ] Score the best simple rule and "do nothing" on the same test set the model will use.
- [ ] Find out how long each outcome takes to arrive, and plan the labels around it.
- [ ] Write down what a wrong answer costs and whether a person can check it first.
- [ ] Price the LLM option at your real volume and model size, and price the labels for a trained model.
- [ ] Build a labelled test set whichever design you pick.
- [ ] Name the person who owns the model after launch.

## Related lessons

- [Data: features, labels, splits and leakage](./data-features-labels-and-leakage.md): what the model learns from, and how to keep the test honest.
- [Training: loss and gradient descent](./training-loss-and-gradient-descent.md): how the parameters get set.
- [What an LLM actually is](../llms/what-is-an-llm.md): the same learning loop at a very large scale.
- [Choosing a model](../llms/choosing-a-model.md): picking among LLMs once you've decided to use one.
- [Build, buy, or fine-tune](../generative-ai/build-buy-or-fine-tune.md): the business side of the same choice.
- [The method (first principles)](../first-principles/the-method.md): a way to test whether the problem is what you think it is.

## Sources

- Tom M. Mitchell, Carnegie Mellon University, Machine Learning 10-601 lecture slides, 4 September 2012, lecture "Intro to ML / Decision Trees" ([slides](http://www.cs.cmu.edu/~tom/10601_fall2012/slides/DTreesAndOverfitting-9-4-2012.pdf), as listed on the [course lecture page](http://www.cs.cmu.edu/~tom/10601_fall2012/lectures.shtml)), slide 2 (page 1 of the two-slides-per-page PDF): machine learning as the study of algorithms that "improve their performance P at some task T with experience E", and a "well-defined learning task: <P,T,E>" (as of 2026-12-26).
- Martin Zinkevich, Google, [*Rules of Machine Learning: Best Practices for ML Engineering*](https://developers.google.com/machine-learning/guides/rules-of-ml): Rule #1, "Don't be afraid to launch a product without machine learning", with "Machine learning is cool, but it requires data" and "If you think that machine learning will give you a 100% boost, then a heuristic will get you 50% of the way there"; Rule #3, "Choose machine learning over a complex heuristic", with "a complex heuristic is unmaintainable" (as of 2026-12-26).
- scikit-learn 1.10.0 user guide, [Model evaluation: balanced accuracy score](https://scikit-learn.org/stable/modules/model_evaluation.html): balanced accuracy as the average of the recall on each class, which drops to 1/number of classes, 0.5 for two classes, when a classifier scores above chance only by exploiting an imbalanced test set (as of 2026-12-26).
- Anthropic, Claude documentation, [Pricing](https://platform.claude.com/docs/en/about-claude/pricing): Claude Haiku 5.5 at $0.10 per million input tokens and $0.50 per million output tokens for prompts up to 100,000 tokens; Claude Sonnet 5.5 at $2 and $10; the Batch API at a 50% discount on input and output tokens (as of 2026-12-26).
- The churn data, the rules and every balanced-accuracy score are invented and come from `machine-learning/code/lesson1_rules_vs_learning.py` and `machine-learning/code/lesson3_gradient_descent.py`, which reproduce them and assert each quoted value.
- The ticket-routing example is invented, and its volumes, token counts, labelling time and hourly rate are assumptions, and its arithmetic is shown in the lesson.
