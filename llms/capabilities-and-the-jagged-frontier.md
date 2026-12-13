# Capabilities & the jagged frontier

*Part of [LLMs for the product leader](./README.md)*
*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

Say a colleague comes back from a vendor briefing excited. The new model scores near the top on professional exams, the kind with long, tricky legal questions. "If it can do that," they say, "it can certainly read our supplier invoices." It's a reasonable-sounding leap, and it's the leap this lesson is about. A model that handles a hard exam can still stumble on a crumpled, handwritten invoice, and nothing in the exam score tells you which way your task will go.

A model's skill has no clean edge. It can write a subtle, well-argued essay and then trip on a task that looks easier. That uneven boundary is called the **jagged frontier**, and you can't map it from intuition or from a leaderboard. You map it by testing your own task, on your own inputs, before the roadmap depends on it.

## A mountain range, not a smooth hill

If capability were a smooth hill, harder tasks would always be harder for the model and easier ones easier. You could predict it from difficulty alone. It's closer to a mountain range. Capability rises and falls across tasks that look, to a person, about equally hard. As an illustration, not a measured map, a model can stand on a tall peak, like writing persuasively or summarizing a long report, right beside a deep valley, like a familiar-looking task with an unusual twist. No gentle slope warns you that the valley is coming.

The analogy has a limit worth knowing. A real mountain range stays put, while this one moves with every model release. A valley you found last quarter may have filled in, and a new one may have opened somewhere you weren't looking.

```mermaid
flowchart TB
  subgraph FRONTIER["The jagged frontier — capability by task, not by 'difficulty'"]
    HIGH1["Peak: fluent writing<br/>and summarization"]
    LOW1["Valley: a task that looks<br/>easy but fails"]
    HIGH2["Peak: broad general<br/>knowledge recall"]
    LOW2["Valley: knowing the edge<br/>of its own knowledge"]
    HIGH3["Peak: pattern-matching<br/>a familiar task shape"]
    LOW3["Valley: a task that looks<br/>familiar but has a<br/>subtle, unusual twist"]
  end
  TEST["Real test on your task"] -->|"a reliable way<br/>to find your product's<br/>actual frontier"| FRONTIER
```

## Why the frontier is jagged

The shape probably comes from training; this is the lesson's plain-language explanation, not a measured result. A model's skill comes from patterns in enormous amounts of text, and those patterns aren't spread evenly across tasks. Fluent prose is everywhere in that text, so the model is strong at it. Some careful, multi-step tasks may be rarer in that text, so the model may be weaker at them. How hard a task feels to a person has no fixed link to how well the model's training covered it. That's why "this seems easy" and "this seems hard" are poor guides to what a model will do well.

How models are scored adds a second source of unevenness. OpenAI's 2025 analysis argues that accuracy-only benchmarks reward guessing. A model can look better on a leaderboard while being wrong more often (see [What an LLM actually is](./what-is-an-llm.md)). When you compare models, ask for the wrong-answer rate and the abstention rate on your own task, not accuracy alone.

## Where the phrase comes from

The term comes from a field experiment by Dell'Acqua and colleagues with 758 consultants at one large firm, about 7 percent of its individual-contributor workforce. According to the Harvard Business School summary, access to ChatGPT-4 helped on tasks inside the frontier. Speed rose by over 25 percent, human-rated performance by over 40 percent, and task completion by over 12 percent. The same summary describes a frontier where AI excels in some tasks and falls short in others.

The part those headline gains leave out matters more to you. Gains like these hold only inside the line, and users can't see the line from the outside. The study used ChatGPT-4, as the HBS page names it, so read the numbers as a snapshot of the effect, not as today's gain.

## Why benchmarks don't settle it for you

A vendor benchmark measures performance on a fixed, public set of tasks, and, as a general risk, models can be tuned against exactly those tasks. A high score is real evidence about tasks like the benchmark's. It isn't evidence about yours, which almost certainly differs in its data, its edge cases and its stakes. Two products on the same model, doing tasks that sound alike from a distance, can land in very different places on the frontier.

Benchmarks also wear out. When the top models all score near the ceiling on a test, it stops telling them apart, and that's called **benchmark saturation**. Labs can then move to new tests, as one guest describes below, which makes it hard to compare this year's claims with last year's.

## From the show: their benchmark isn't your eval

On an episode about the PM's role in evals, Hamel Husain and Shreya Shankar draw this line sharply. Husain starts with the difference between the general benchmarks a lab reports and the evals a business needs.

> "there's a really big difference between foundation model benchmarks."
> — Hamel Husain, [*The PM’s Role in AI Evals: Step-by-Step*](https://www.youtube.com/watch?v=g_3LJ2QBOQE), The Growth Podcast, around 42:51

He goes on to say the labs rightly focus on general benchmarks, because that's relevant to their product. Shankar then explains why the labs won't do your part for you. Her example is two companies building email assistants with different ideas of what a good email is.

> "That's all the stuff that you've got to build that's domain specific that no foundation model company is going to do for you."
> — Shreya Shankar, [*The PM’s Role in AI Evals: Step-by-Step*](https://www.youtube.com/watch?v=g_3LJ2QBOQE), The Growth Podcast, around 43:51

Daniel McKinnon, a former PM at Meta and Google, explains why the benchmarks in lab announcements keep changing. He compares how OpenAI reported progress two years earlier with how Anthropic reports it now, and gives two reasons for the shift.

> "It's partially because those evals are saturated [...] but it's partially because the task is really different."
> — Daniel McKinnon, [*How to Build Frontier-Lab Quality Evals with Daniel McKinnon, ex-PM at Meta, Google*](https://www.youtube.com/watch?v=ztN6bE_FuQQ), The Growth Podcast, around 12:33

His second reason is the one that should worry a product leader. If the labs' own tasks keep changing, last year's benchmark tells you even less about your feature this year. These are the guests' views. They match Anthropic's own advice, covered in [Choosing a model](./choosing-a-model.md): build tests from your own tasks.

## Worked example: 84 percent that hides a 50

*An invented example. The invoice counts and results are assumed, for illustration.*

Back to the invoices. Say you pull 200 real supplier invoices from last quarter and ask the model to extract the total, the currency and the due date. You score an invoice as right only if all three fields are right. You split the set by type before you look at the score, because you suspect the frontier is jagged.

| Invoice type | Count | Right | Share right |
| --- | --- | --- | --- |
| Typed, one currency | 120 | 117 | 97.5% |
| Typed, several currencies | 50 | 36 | 72% |
| Handwritten or scanned | 30 | 15 | 50% |
| **All** | **200** | **168** | **84%** |

The headline is 168 ÷ 200 = 84 percent, which might pass a launch review. The split tells a different story. The model is near-perfect on clean typed invoices, shaky on mixed currencies, and a coin flip on handwritten ones. If your largest supplier sends handwritten invoices, 84 percent is the wrong number to plan on.

Now try one change. You let the model answer "can't read this, send to a person" instead of forcing a guess. Assume the typed results stay the same, and on the 30 handwritten invoices it gets 14 right, flags 13 and gets 3 wrong.

| | Must answer | May flag |
| --- | --- | --- |
| Right | 168 (84%) | 117 + 36 + 14 = 167 (83.5%) |
| Wrong | 3 + 14 + 15 = 32 (16%) | 3 + 14 + 3 = 20 (10%) |
| Flagged for a person | 0 | 13 (6.5%) |

Accuracy barely moves, from 84 to 83.5 percent. Wrong answers fall from 32 to 20, and on handwritten invoices from 15 to 3. If a wrong total means paying a supplier the wrong amount, the second version is the better product, and accuracy alone would never have shown you that. What you give up is 13 of every 200 invoices landing on a person's desk, so someone has to own that queue.

## Scoping is the product skill

Because you can't see the frontier from outside, your real skill is **scoping**. Point the model at the jobs it demonstrably does well. Around the jobs where it doesn't, build a deterministic check, a human review step, or a different tool entirely. In the invoice case, that might mean the model handles typed invoices alone while handwritten ones go to a person. The product-strategy side of this is covered in [Product sense for AI](../product-sense/product-sense-for-ai.md). It starts the same way every time: test the actual task before betting the roadmap on an assumption.

## Where it goes wrong

- **Trusting a benchmark as a promise:** a high published score is read as a guarantee for your task, which nobody has tested.
- **Borrowing human intuition about difficulty:** the team expects the model to struggle where a person would, and coast where a person would, and the frontier doesn't follow that logic.
- **Reporting one blended number:** an overall accuracy hides a segment where the model fails, like the handwritten invoices above.
- **No fallback for the valley:** the feature rests entirely on a capability that turns out to sit in a weak spot, with no check or human review to catch it.
- **Not retesting after an update:** a new model version ships, and the team assumes the frontier hasn't moved.

## What to do next

- [ ] Build a test set of 100 to 200 real inputs for your feature, split by the input types you think are hard, before you look at any overall score.
- [ ] Report right, wrong and "declined" separately, and ask what a wrong answer costs in each segment.
- [ ] Try letting the model decline, and measure how many errors that removes and how much human work it adds.
- [ ] For each weak segment, decide on a check, a human step or a different tool.
- [ ] Rerun the set on every model update, and when you compare vendors.

## Related lessons

- [What an LLM actually is](./what-is-an-llm.md): the training mechanism that produces the jagged frontier.
- [Product sense for AI products](../product-sense/product-sense-for-ai.md): scoping as a product-strategy skill.
- [Why eval investment is the job](../evaluation-and-observability/why-eval-investment-is-the-job.md) in the evaluation track: turning "we tested it" into a repeatable practice.
- [Evals](../content/04-evals-observability/evals.md): the engineering-depth version.
- [Model intuition](../building-ai-native-products/model-intuition.md): building a feel for where your model is strong and weak.

## Sources

- Harvard Business School, Digital Data Design Institute,
  [Navigating the Jagged Technological Frontier](https://aiinstitute.hbs.edu/navigating-the-jagged-technological-frontier/):
  758 consultants, 7 percent of the individual-contributor workforce; inside the frontier,
  speed up over 25 percent, human-rated performance up over 40 percent, task completion up
  over 12 percent; the page names ChatGPT-4 and gives no figures for tasks outside the
  frontier. As of 2026-12-12.
- Dell'Acqua and colleagues, *Navigating the Jagged Technological Frontier: Field Experimental Evidence of the Effects of AI on Knowledge Worker Productivity and Quality* (see the authors page at [aiinstitute.hbs.edu/?p=29980](https://aiinstitute.hbs.edu/?p=29980), which lists Fabrizio Dell'Acqua first). Used for authorship of the study above. As of 2026-12-12.
- OpenAI, [Why language models hallucinate](https://openai.com/index/why-language-models-hallucinate/)
  (5 September 2025): accuracy-only scoring rewards guessing; SimpleQA error and abstention
  rates. As of 2026-12-12.
- The invoice test set, its counts and its results are invented for the worked example.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
