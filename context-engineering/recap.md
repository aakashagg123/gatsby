# Context engineering: recap, examples and a self-test

*Part of [Context engineering for the product leader](./README.md)*

*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

## Six illustrations

None of these is a reported incident. Each is a situation built to show one lesson's idea, and each is labelled as an illustration.

**The support bot that answers the FAQ, not the question (an illustration):** Picture a bot tuned on a handful of common phrasings. A customer asks the same question in different words and gets a fluent answer about the wrong policy. *Takeaway:* [fragility](./why-prompt-engineering-doesnt-scale.md) is a likely cause, and the fix is retrieval and clear instructions rather than a bigger model.

**The assistant that "knew" a policy that had changed (an illustration):** Picture an internal assistant grounded on a company wiki. It states a rule with total confidence months after the policy changed, because nothing tracked that the source page had gone stale. *Takeaway:* an [unowned seam](./the-anatomy-of-a-context-pipeline.md) with no freshness check produced a wrong answer while every component reported healthy.

**Two bots, two refund answers (an illustration):** Picture a company with two AI features built on the same policies. One prompt encodes last year's refund window and the other encodes this year's, so a customer who asks both gets two answers. *Takeaway:* [context governance](./context-governance-at-scale.md) exists to prevent this, with one versioned source and a registry of the features that read it.

**The "regression" that was an index (an illustration):** Picture a quality drop that gets blamed on the model. The team rewrites the prompt several times with no improvement, and the cause turns out to be a retrieval index that stopped updating. *Takeaway:* [checking the context before blaming the model](./evaluating-context-quality.md) would have found it far sooner.

**The demo that needed a second rebuild (an illustration):** Picture a demo that worked because the context it needed happened to be ready. Real users then ask questions that need a corpus or a memory feature nobody built, because the context work was scheduled after the model work. *Takeaway:* [context work has a different job at each stage](./context-across-the-product-lifecycle.md), and the discovery audit is where this gets caught.

**The assistant that got worse when given everything (an illustration):** Picture a team that fixes a wrong answer by adding the whole policy handbook to every request. Anthropic's context-engineering post treats context as a finite resource with diminishing returns, and its API docs say accuracy and recall degrade as the token count grows. So answers can get worse while cost and latency rise. The better fix is smaller: retrieve the relevant paragraphs and drop the rest. *Takeaway:* [the goal is the smallest useful context](./what-is-context-engineering.md).

## Module recap

| Lesson | The one idea | The question it makes you ask |
| --- | --- | --- |
| [What is context engineering, for a product leader?](./what-is-context-engineering.md) | Ask "what does this decision need to see?", and aim for the smallest useful context | Could I name what our riskiest AI feature is shown before it answers, and what we could remove? |
| [Why prompt engineering doesn't scale](./why-prompt-engineering-doesnt-scale.md) | Fragility, no reuse and no memory are system problems, while the prompt still owns wording | Was our last "prompt fix" really a retrieval, memory or live-state gap? |
| [The anatomy of a context pipeline](./the-anatomy-of-a-context-pipeline.md) | Every stage has an owner but the seams often don't, and an agent rebuilds its context at every step | Which stage would I check first, and what must compaction keep? |
| [Context as a spec-able requirement](./context-as-a-spec-able-requirement.md) | Context gets its own section in the spec, next to the eval bar, with a size budget | Does our spec name what the model must know, remember and retrieve, and how much? |
| [Context governance at scale](./context-governance-at-scale.md) | Shared sources need one version, a registry of consumers, an owner, a trust label and access rules | Could two of our features contradict each other today, and who owns each piece of shared context? |
| [Evaluating context quality](./evaluating-context-quality.md) | Grade whether the context was right separately from whether the answer was good | Did we check the context before we started rewriting the prompt? |
| [Context across the product lifecycle](./context-across-the-product-lifecycle.md) | Context work has a different job at discovery, delivery and launch | Did we audit context before scoping behaviour, or find the gaps after launch? |

**The through-line, as this module sees it:** When an AI quality problem gets escalated as "the model is bad", this module's view is that the first thing to check is what the model was shown, because the fix is often there rather than in the model. That points funding toward the less glamorous work: retrieval quality, memory scoping, governance, and a spec that names context requirements out loud. It also means learning to remove context. More is not better, and the best context is the smallest set that makes the decision right.

> **Walk-away question:** *The next time an AI feature gives a wrong answer, will the first question in the room be "what did the model see?" or "let's rewrite the prompt"?*

## Test yourself

Seven questions, one per lesson. The answers fold out, and each links back to its lesson.

1. **An engineer proposes moving to a larger model because the assistant keeps getting a pricing question wrong. What do you ask first?**
   <details><summary>Answer</summary>What the model was shown when it answered. If the current price list wasn't in its context, a larger model won't help, and the fix is retrieval. Name which of the four context types is missing before you change the model. (<a href="./what-is-context-engineering.md">What is context engineering, for a product leader?</a>)</details>
2. **Of 20 "prompt fix" tickets, 16 turn out to be missing facts, history or live state. Where does next quarter's effort go?**
   <details><summary>Answer</summary>To the context infrastructure behind those 16, meaning retrieval, memory scope and tool calls, before another round of prompt tuning. Only the 4 wording tickets were prompt problems. (<a href="./why-prompt-engineering-doesnt-scale.md">Why prompt engineering doesn't scale</a>)</details>
3. **After a policy change, the assistant gives the old answer for eight days, and every component reports healthy. What is the finding?**
   <details><summary>Answer</summary>An unowned seam. The handoff from "policy changed" to "instruction updated" had no owner. Name one, and add a check that compares the instruction with the current policy. Also ask for the exact assembled input behind a bad answer, since it shows the contradiction directly. (<a href="./the-anatomy-of-a-context-pipeline.md">The anatomy of a context pipeline</a>)</details>
4. **A PRD for an AI feature has a behaviour section and an eval bar. What's missing, and what goes in it?**
   <details><summary>Answer</summary>A context contract: the instructions, retrieval, memory and live state the feature needs, each with a source and an owner, plus a size budget and, for an agent, what compaction must keep. (<a href="./context-as-a-spec-able-requirement.md">Context as a spec-able requirement</a>)</details>
5. **Your team's shared context file for its AI assistant has grown to 480 lines that everyone edits. What do you change?**
   <details><summary>Answer</summary>Keep a lean root file and move area-specific context into folder files with one owner each, so a session loads only what it touches and a stale section is one person's job. Route changes through review. In the lesson's invented example, a session touching two areas loads 2,880 tokens instead of 5,760. (<a href="./context-governance-at-scale.md">Context governance at scale</a>)</details>
6. **Of 50 wrong answers, 31 came from questions where retrieval missed the right document. Do you tune the prompt?**
   <details><summary>Answer</summary>Not first. 31 of 50 failures (62%) started upstream, and prompt tuning can't fix those. Fund retrieval, and look at the prompt for the 19 failures where the right document was present. (<a href="./evaluating-context-quality.md">Evaluating context quality</a>)</details>
7. **Corpus work takes about four weeks and prompt work about one. Which starts first, and what do you log at launch?**
   <details><summary>Answer</summary>Start the corpus work first, because it has the longer lead time. At launch, log the questions that had no good context as a separate signal from user ratings, since they tell you what to add next. (<a href="./context-across-the-product-lifecycle.md">Context engineering across the product lifecycle</a>)</details>

## Sources

- Anthropic, [*Effective context engineering for AI agents*](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents), 29 September 2025, as of 2026-12-11: context as a finite resource with diminishing marginal returns.
- Anthropic, [*Context windows*](https://platform.claude.com/docs/en/build-with-claude/context-windows), Claude API docs, as of 2026-12-11: accuracy and recall degrade as token count grows.
- The illustrations and the numbers in the self-test answers are invented. The numbers come from the lessons' worked examples.
- The lessons draw on The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and has not been checked against the audio.
