# Machine learning — recap & real-world examples

*Part of [Machine learning for the product and technology leader](./README.md)*

*Last reviewed: 2026-12 · Volatility: medium*

Imagine you have ten minutes before a review of a model that somebody else built. You won't remember eight lessons, so this page keeps one idea and one question from each, a few cases that show what goes wrong outside the classroom, and a self-test.

## Real-world examples & war stories

**Google Flu Trends overshoots (2013).** Google built a model, Google Flu Trends, that used search terms to predict flu reports from the US Centers for Disease Control and Prevention (CDC). In February 2013, the journal *Nature* reported that it was predicting more than double the CDC's proportion of doctor visits for influenza-like illness. David Lazer and colleagues examined the failure in *Science* in 2014. The first version had searched 50 million search terms for matches to just 1,152 data points, which invited matches by chance, and Google updated the model in 2009. For the later errors, the authors point to changes in Google's own search algorithm as a more likely culprit than a media-driven panic, since such changes can alter what people search for. The takeaway is that the data feeding a model can change under it, even when your own company makes the change. See [generalization](./generalization-overfitting-and-bias-variance.md) and [ML in production](./ml-in-production.md).

**A sepsis alert, tested outside the vendor (2021 and 2026).** A 2021 study in *JAMA Internal Medicine* tested the Epic Sepsis Model, a proprietary tool then in use at hundreds of US hospitals, on 38,455 hospitalizations at Michigan Medicine. It reported an area under the ROC curve (AUC) of 0.63. At an alert score of 6 or higher, the model raised alerts for 18% of all hospitalized patients and still did not identify 67% of the patients with sepsis. A 2026 study in *JAMA Network Open* followed an updated version, version 2, across four US health systems. It found improved discrimination, with AUC from 0.82 to 0.92 by site, but positive predictive value (the share of alerts that were right) stayed low, from 0.13 to 0.26. The takeaway is to test the version you run on your own patients or customers, and to read the [confusion matrix at your threshold](./measuring-a-model.md) as well as the headline score.

**The unit that changed (an illustration).** A team ships a churn model that scores an AUC of 0.727 before launch. The serving system then sends tenure in days where training used months, no error appears, and the AUC falls to 0.621. The story is invented, and the [numbers come from the lesson 7 code](./ml-in-production.md). A check on the spread of each input would flag it on the first batch of live rows.

## Module recap

| Lesson | The one idea | The question it makes you ask |
| --- | --- | --- |
| [What machine learning is, and when to use it](./what-machine-learning-is.md) | A learned system has data, a model and an objective. Rules, a trained model and an LLM suit different problems. | What is the best simple rule, and how much better is the model? |
| [Data: features, labels, splits and leakage](./data-features-labels-and-leakage.md) | The data is part of the logic. A score that looks too good is a reason to look for a leak. | For every input, do we know it at prediction time, and was the test split honest? |
| [Training: loss and gradient descent](./training-loss-and-gradient-descent.md) | Training is a loop: predict, measure the loss, step downhill, repeat. The learning rate sets the size of each step. | Did training and validation loss flatten together? |
| [Generalization: overfitting and bias–variance](./generalization-overfitting-and-bias-variance.md) | A model must work on cases it has not seen. Two charts help you choose between more data, a simpler model and better inputs. | What is the gap between training and validation, and would more data close it? |
| [Measuring a model](./measuring-a-model.md) | One number hides the decision. Use a baseline, a confusion matrix, a cost-based cutoff and a calibration check. | What does each error cost, and where did we set the threshold? |
| [Model families](./model-families.md) | A model can only find patterns its shape allows. Fit a simple one first and make anything larger earn its place. | How much better is this family than a linear model on the same data? |
| [ML in production](./ml-in-production.md) | A model can get worse with no code change, through skew, drift, feedback loops and upstream changes. | If it got worse next Tuesday, which alarm fires and who owns it? |
| [Learning and doing ML with Claude Code](./learning-and-doing-ml-with-claude-code.md) | An agent speeds up the loop and leaves the honest score to you. You set the contract and back it with checks. | How many times did the agent score the test rows, and where is the log? |

**The through-line:** a learned model is a bet that the future will resemble the data you gave it. Lesson 2 asks whether that data describes the future, and lesson 4 whether the model learned the pattern or the noise. Lesson 5 asks whether the score means what you think, and lesson 7 asks what happens when the world moves. Choosing the model matters, and in this module's judgment the expensive surprises tend to start in the data, the test and the months after launch.

> **Walk-away question:** *"For our most important model, what is the baseline, was the test split honest, what does each kind of error cost and where is the threshold, and which alarm fires if it gets worse?"*

If you can answer all of it, you can steer the project. If you can't, you know which lesson to reread.

## Test yourself

1. **A team proposes a model for a decision that fits on one page of rules. What do you ask?**
   <details><summary>Answer</summary>Ask for the best simple rule and its score, and how much better the model is. A model has to beat that baseline by enough to pay for its data, upkeep and risk. (<a href="./what-machine-learning-is.md">Lesson 1</a>)</details>
2. **Name the three parts of every learned system.**
   <details><summary>Answer</summary>Data (past cases, with features and often a label), a model (a function with adjustable parameters) and an objective (a score of how wrong the model is). (<a href="./what-machine-learning-is.md">Lesson 1</a>)</details>
3. **A model scores 97% in testing and 50% in production. What is a good first suspect?**
   <details><summary>Answer</summary>Leakage. A feature known only after the outcome, or a split that puts the same customer on both sides, makes the test easier than real life. (<a href="./data-features-labels-and-leakage.md">Lesson 2</a>)</details>
4. **Why should the test set be scored once, at the end?**
   <details><summary>Answer</summary>Each choice made by looking at the test score moves a little of the test set into the model. Choose on validation rows and report on the test rows. (<a href="./data-features-labels-and-leakage.md">Lesson 2</a>)</details>
5. **What are the four steps of the training loop, and what happens if the learning rate is far too large?**
   <details><summary>Answer</summary>Predict, compute the loss, work out the gradient and update the parameters, then repeat. With a rate far too large the model never converges, and the loss bounces around or keeps rising. (<a href="./training-loss-and-gradient-descent.md">Lesson 3</a>)</details>
6. **Training loss keeps falling while validation loss rises. What is happening, and what do you try?**
   <details><summary>Answer</summary>Overfitting: the model is memorizing the training rows. Try more data, a simpler model, regularization, fewer features or early stopping. (<a href="./generalization-overfitting-and-bias-variance.md">Lesson 4</a>)</details>
7. **In the worked example, why did the depth-4 tree on 600 rows beat the depth-8 tree on 3,000 rows?**
   <details><summary>Answer</summary>The depth-8 tree was too flexible. Five times the data narrowed its gap but didn't make up for the wrong depth. (<a href="./generalization-overfitting-and-bias-variance.md">Lesson 4</a>)</details>
8. **About 18% of customers cancel, and a model predicting "nobody cancels" is about 82% accurate. What do you ask for instead?**
   <details><summary>Answer</summary>A baseline, a confusion matrix, and precision and recall or a total cost. On a rare outcome, accuracy can reward a model that does nothing. (<a href="./measuring-a-model.md">Lesson 5</a>)</details>
9. **A missed churner costs $60 and a wasted offer costs $15, both assumed. With calibrated scores and no cost for a correct call, where does the cutoff sit?**
   <details><summary>Answer</summary>At 15 ÷ (15 + 60) = 0.20, so flag customers whose risk is 20% or more. The cutoff follows the costs, and it moves when they move. (<a href="./measuring-a-model.md">Lesson 5</a>)</details>
10. **Two models have the same AUC. Why might you still prefer one?**
    <details><summary>Answer</summary>AUC measures ranking only. One model can report probabilities that are far off, which matters if anyone reads the score as a probability or computes a cutoff from it. (<a href="./measuring-a-model.md">Lesson 5</a>)</details>
11. **Why does a linear model fail when two inputs matter only together?**
    <details><summary>Answer</summary>A linear model adds up separate effects, so it can't express "same sign". In the lesson's example the linear model scored 47.25% and the tree 90.75%. (<a href="./model-families.md">Lesson 6</a>)</details>
12. **You have a customer table. What do you fit first?**
    <details><summary>Answer</summary>A linear or logistic model as the reference, then boosted trees. These are the lesson's starting points, and a comparison on held-back data decides. For text, images or speech, start from a pre-trained neural network. (<a href="./model-families.md">Lesson 6</a>)</details>
13. **What is training-serving skew, and why might nothing crash?**
    <details><summary>Answer</summary>The model gets different inputs live than in training, such as a different unit or a stale lookup. The values are still valid numbers, so no error fires. Share the feature code, log what you served and monitor input spread. (<a href="./ml-in-production.md">Lesson 7</a>)</details>
14. **AUC has fallen, yet the old model still ranks customers about as well as the true risk would. Will retraining help much?**
    <details><summary>Answer</summary>No. The new mix of customers is harder to tell apart. In the lesson's invented data, a change in mix alone left the old model at 0.696, level with the true-risk ranking. A change in what tickets mean left room to recover. (<a href="./ml-in-production.md">Lesson 7</a>)</details>
15. **An agent tried 36 settings and reports its best test score. Why is the number too good, and what do you ask for?**
    <details><summary>Answer</summary>Picking the winner by its test score picks partly on luck. In the lesson 8 example the average overstatement was 2.5 points. Ask for the log of every evaluation and a score on rows that were never used to choose. (<a href="./learning-and-doing-ml-with-claude-code.md">Lesson 8</a>)</details>
16. **Why is a deny rule on the test files not enough to protect the test rows from an agent?**
    <details><summary>Answer</summary>The rule covers Claude's file tools and some shell commands it recognizes. A script the agent writes can open the file itself. Keep the final labels out of its reach and score them yourself. (<a href="./learning-and-doing-ml-with-claude-code.md">Lesson 8</a>)</details>

## Sources

- David Lazer, Ryan Kennedy, Gary King and Alessandro Vespignani, [*The Parable of Google Flu: Traps in Big Data Analysis*](https://gking.harvard.edu/files/gking/files/0314policyforumff.pdf), Science 343, 14 March 2014, authors' copy on Gary King's Harvard page, pages 1203 and 1204: what *Nature* reported in February 2013, the 50 million terms and 1,152 data points of the first version, the 2009 update and the changes to Google's search algorithm as a likely culprit (as of 2026-12-26).
- Andrew Wong and co-authors, *External Validation of a Widely Implemented Proprietary Sepsis Prediction Model in Hospitalized Patients*, JAMA Internal Medicine 181(8), 2021, [abstract from the US National Library of Medicine](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=34152373&retmode=text&rettype=abstract) (PubMed 34152373): hundreds of US hospitals, 38,455 hospitalizations, AUC 0.63, 1,709 of 2,552 sepsis patients (67%) not identified and alerts on 18% of patients at a score of 6 or higher (as of 2026-12-26).
- Andrew Wong and co-authors, *Multicenter Prospective Validation of an Updated Proprietary Sepsis Prediction Model*, JAMA Network Open 9(2), 2026, [abstract from the US National Library of Medicine](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=41758510&retmode=text&rettype=abstract) (PubMed 41758510): 227,091 encounters at four health systems, encounter-level AUC from 0.82 to 0.92, positive predictive value from 0.13 to 0.26 and improved discrimination (as of 2026-12-26).
- The unit-mismatch story is an invented illustration. The figures from the lesson examples come from the code in `machine-learning/code/`.

---

← Back to [module overview](./README.md)
