# LLMs: recap & real-world examples

*Part of [LLMs for the product leader](./README.md)*
*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

Seven lessons, one mechanism. A model predicts the next token, and almost everything in this module follows from that. It explains a window with a hard size, skill that's uneven in ways you can't guess, and answers that are sampled rather than computed. It also explains the levers you pull when the answer isn't good enough. The cases below show two of those ideas happening in public. Then there's a table to review the module, and some questions to test your judgment.

## Real-world examples

**Lost in the middle, 2023:** researchers led by Nelson Liu tested language models on long inputs, moving the passage that held the answer to different positions. Performance was often highest when the relevant passage sat at the start or the end, and dropped when it sat in the middle. That held even though the whole input fit inside the model's window. *What it teaches:* a [context window](./the-context-window.md) big enough to hold everything doesn't use everything equally well. Where you put the important part still matters, and newer work on context rot suggests that the size of the input matters too.

**Bing Chat's long sessions, 2023:** Microsoft said in a 15 February 2023 post that in chat sessions of 15 or more questions Bing could become repetitive or be provoked into replies that were unhelpful or off its intended tone. On 17 February 2023 Microsoft capped chat at 5 turns per session and 50 per day. Its own post gave the reason: "very long chat sessions can confuse the underlying chat model". *What it teaches:* Microsoft pointed to session length, not a setting. Treat conversation length as a product risk you can cap, test and watch, which is the budget idea from [The context window](./the-context-window.md).

**Fine-tuning on facts that go stale (an illustration):** picture a support team that fine-tunes a model on last quarter's policy documents, to teach it the answers. Months later the policies change, and the model keeps repeating the old ones with full confidence. The only fix is to fine-tune again. This is an invented scenario, not a reported incident. *What it teaches:* facts that change belong in retrieval or in the prompt, not baked into weights, which is the routing question in [Prompting vs. RAG vs. fine-tuning](./prompting-vs-rag-vs-finetuning.md).

## Module recap

| Lesson | The one idea | The question it makes you ask |
| --- | --- | --- |
| [What an LLM actually is](./what-is-an-llm.md) | Next-token prediction explains most of what a model does and doesn't do | Are we treating the model as a predictor, or as a database? |
| [The context window](./the-context-window.md) | The window is a budget, and a fuller window can cost more and answer worse | What does this request need to see, and what does the extra text cost? |
| [Capabilities & the jagged frontier](./capabilities-and-the-jagged-frontier.md) | Skill has no clean edge, and one blended score hides the valleys | What's our score on each segment, counting wrong answers and declines? |
| [Prompting & in-context learning](./prompting-and-in-context-learning.md) | Specific instructions and good examples are the cheapest lever, if the test set stays clean | Did any of our examples come from the test set? |
| [Temperature, sampling & determinism](./temperature-sampling-and-determinism.md) | Answers are sampled, and some models no longer let you set the dials | Where do we need the same answer every time, and what guarantees it? |
| [Choosing a model](./choosing-a-model.md) | Match each request to a model, and know your effort settings and end dates | Which requests are going to a model they don't need? |
| [Prompting vs. RAG vs. fine-tuning](./prompting-vs-rag-vs-finetuning.md) | Name the gap, then pull the cheapest lever that fits it | Is this a facts gap, a behaviour gap, or occasional misses? |

**The through-line:** every lesson traces back to next-token prediction. That mechanism sets a hard limit on how much text the model can see, produces skill that's jagged rather than smooth, and samples its way to each answer. The rest of the module is about acting on those facts well. Give the model what it needs and no more, and test the exact task. Write prompts you can measure and decide where consistency matters. Then match each request to a model, and reach for the cheapest lever that closes the gap.

> **Walk-away question:** *"For our main AI feature, do we know what it costs per request in tokens, how it scores on each kind of input, where it must give the same answer every time, which model and effort it runs on, and what we tried before anything expensive?"*

If you can answer all of that, you understand the engine well enough to build on it. If you can't, the table above tells you which lesson to reread. The deeper mechanics live one module away, in [Inference internals](../content/01-inference-internals/README.md) and [Strategy & tradeoffs](../content/06-strategy-tradeoffs/README.md).

## Test yourself

1. **Your support bot quotes a refund policy you replaced two weeks ago. What do you say to an engineer who suggests telling it the new policy in a chat so it learns?**
   <details><summary>Answer</summary>That won't work. The model is frozen, and a fact mentioned in one conversation is gone in the next. The new policy has to be sent with every request that needs it, through the system prompt or retrieval. Then add a test that asks the policy question and checks the answer. (<a href="./what-is-an-llm.md">What an LLM actually is</a>)</details>
2. **What two costs do you raise when a team wants to double a Haiku 5.5 prompt from 90,000 to 180,000 tokens "to be safe"?**
   <details><summary>Answer</summary>Price and quality. Crossing 100,000 tokens moves the whole request to the higher price, so input cost goes up about ten times for twice the tokens. And context-rot research suggests the extra text can make answers worse. Ask for a test of a lean prompt against the full one. (<a href="./the-context-window.md">The context window</a>)</details>
3. **A pilot reports 84 percent accuracy on invoice extraction, and the vendor's benchmark looks even better, so what do you ask for before launch?**
   <details><summary>Answer</summary>The score split by input type, and wrong answers and declines counted separately. A blended 84 percent can hide a 50 percent segment, and letting the model decline can cut wrong answers sharply at the cost of some human review. The vendor benchmark says little about your invoices. (<a href="./capabilities-and-the-jagged-frontier.md">Capabilities & the jagged frontier</a>)</details>
4. **Do you ship a prompt change that lifts your tagging score from 86 to 88, when the new examples are "the hard tickets from the test set"?**
   <details><summary>Answer</summary>Not on that evidence. The model has the answers to those tickets in its prompt, so the score is inflated. Rescore on the tickets the examples didn't come from, or replace the examples with tickets from another period. Keep examples and the test set separate. (<a href="./prompting-and-in-context-learning.md">Prompting & in-context learning</a>)</details>
5. **What's wrong with a spec for a new Opus 5.5 feature that says "temperature 0, so answers are always the same"?**
   <details><summary>Answer</summary>Two things. On Opus 5.5 a non-default temperature returns a 400 error, so the setting can't be sent. And even where temperature 0 is allowed, the output can still vary: Thinking Machines Lab showed batching changing results on an open model. Write the requirement as an outcome, and meet it with a cache of approved answers or a rule-based check. (<a href="./temperature-sampling-and-determinism.md">Temperature, sampling & determinism</a>)</details>
6. **A routing proposal saves about $10,900 a month by sending 70 percent of requests to a small model, so what's missing from the pitch?**
   <details><summary>Answer</summary>The misroute rate and what a misroute costs. If 5 percent of the routed requests needed the big model, that's tens of thousands of weaker answers a month. Whether that's acceptable depends on who reads them and what a bad one triggers. (<a href="./choosing-a-model.md">Choosing a model</a>)</details>
7. **Why might cost and answer depth both shift when your team moves a feature from Opus 5 to Opus 5.5 and changes nothing else?**
   <details><summary>Answer</summary>The default effort changed. Opus 5 defaults to high and Opus 5.5 to medium, so a request that omits effort runs one level lower. Set effort explicitly and run an effort sweep on your own evals whenever you switch models. (<a href="./choosing-a-model.md">Choosing a model</a>)</details>
8. **How do you respond to a proposal for six weeks of fine-tuning so the HR assistant "knows" the handbook?**
   <details><summary>Answer</summary>It's a facts gap, so fine-tuning is the wrong first lever. Policies change and employees need sources, which a fine-tuned model can't give. Try a cached long prompt or retrieval first, and test both on real questions. Fine-tuning comes in only if a behaviour gap remains. (<a href="./prompting-vs-rag-vs-finetuning.md">Prompting vs. RAG vs. fine-tuning</a>)</details>

---

← Back to [module overview](./README.md)

## Sources

- Liu et al., [Lost in the Middle: How Language Models Use Long Contexts](https://arxiv.org/abs/2307.03172),
  2023, accepted for publication in Transactions of the Association for Computational Linguistics
  (TACL): performance is often highest when relevant information is at the start or end of the input.
  As of 2026-12-12.
- Microsoft Bing blog, [The new Bing & Edge – Learning from our first week](https://blogs.bing.com/search/february-2023/The-new-Bing-Edge-Learning-from-our-first-week) (15 February 2023): in chat sessions of 15 or more questions, Bing could become repetitive or be provoked into unhelpful or off-tone replies. As of 2026-12-12.
- Microsoft Bing blog, [The new Bing & Edge – Updates to Chat](https://blogs.bing.com/search/february-2023/The-new-Bing-Edge-Updates-to-Chat)
  (17 February 2023): chat capped at 50 turns per day and 5 per session; "very long chat sessions can
  confuse the underlying chat model in the new Bing." As of 2026-12-12.
- The fine-tuning scenario is an illustration, not a reported incident.
