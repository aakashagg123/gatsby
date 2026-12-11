# Context engineering across the product lifecycle

*Part of [Context engineering for the product leader](./README.md)*

*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

"The engineers will handle the context." It sounds reasonable in a kickoff meeting, and it is how a feature ends up with the wrong context at the stage where fixing it costs the most. A context gap found in discovery costs a conversation. Found after launch, the same gap can cost a rebuild, a trust incident with users, or both.

Context work is not one step done once during implementation. It has a different job at each stage. In discovery you audit what context exists and what's missing. In delivery you build the four context inputs alongside the model work. After launch, real usage shows you what context to add next. That last loop is separate from the eval-and-model flywheel in [Technical product management for AI](../technical-product-management/tpm-for-ai-products.md), because it improves what the model is shown, not how the model behaves.

## A different job at each stage

```mermaid
flowchart LR
  D["DISCOVERY<br/>audit what context<br/>exists & is missing"] --> B["DELIVERY<br/>build the four inputs<br/>alongside the model work"]
  B --> L["LAUNCH<br/>instrument what<br/>gets captured"]
  L -.->|"real usage becomes<br/>better retrieval,<br/>better memory"| D
```

The loop closes into discovery for the next feature or iteration, not the current one. What you learn after launch tells you what the next context contract can assume exists.

## Discovery: the context audit

Before you scope behaviour, check what context is really available and what is only assumed. Does the corpus this feature needs exist, indexed and current? Is there an owner for the policy it must follow? What can a competitor's version of this feature see that yours can't? A spike that comes back with "the corpus exists but hasn't been updated in eight months" is a real finding, and it is far cheaper now than after launch.

## Delivery: build the contract, don't discover it in code review

Once [the context contract](./context-as-a-spec-able-requirement.md) is written, the delivery work splits. Retrieval and memory infrastructure often runs on its own timeline, and it is often the longer one. As this lesson's rule of thumb, with no study behind it, a retrieval pipeline that needs new indexing usually runs longer than a prompt change. So start the long work first. This lesson's judgment is that sequencing the model work ahead of the context infrastructure is a common reason a feature demos well inside the company and then needs a second, quieter rebuild before it's ready for real data.

## Launch: what to capture

Two things are worth instrumenting at launch that a standard analytics plan tends to miss. First, log which retrieved documents were used in answers the user accepted. That is a signal for improving retrieval ranking, not just a usage count. Second, log which questions had no good context at all. That is the clearest and cheapest signal of what to add to the corpus next.

A team's own shared context has the same need. When the host asks how Together AI's product team keeps its shared context current, Necoline Hubner, who says on the episode that she's a product manager at Together, describes fixing gaps as they surface.

> "But as soon as you want to pull from it and you realize it's missing, then you go ahead and make that change."
> — Necoline Hubner, [*Inside the AI Stack of an $8.3B AI Company's Product Team | Together AI*](https://www.youtube.com/watch?v=8TgxUPSuvNQ), The Growth Podcast, around 10:15

That works for a team's own repository, where the person who hits the gap can fix it. In a customer-facing product the person who hits the gap is a user, and they can't fix it. So you have to log the miss for them.

## Worked example: an onboarding assistant, start to finish

*An invented case. The durations and counts are assumed.*

Say you're building an assistant that answers setup questions for new customers.

**Discovery:** The audit finds that the help-centre corpus was last updated 8 months ago and covers none of the three features shipped since. That changes the plan before anyone writes a prompt.

**Delivery:** Refreshing and re-indexing the corpus is an assumed 4 weeks of work, and the prompt and model work is an assumed 1 week. So the retrieval workstream starts in week 1 and the prompt work starts in week 3, leaving the prompt team a week of slack before the corpus is ready at the end of week 4. If the order were reversed, the team would spend week 1 tuning a prompt against a corpus it knows is stale.

**Launch:** In the first week, 1,000 questions come in. For 120 of them, retrieval finds no document above the relevance threshold. That is 120 ÷ 1,000 = 12%. When you group those 120 by topic, three topics account for 70 of them: 70 ÷ 120 ≈ 58%. Those three topics are next sprint's corpus work, and you found them from the logs instead of from complaints.

## After launch: re-audit when things change

Context assumptions expire. A corpus ages, a policy changes, and a model upgrade changes how the model handles long context. A bigger context window can also tempt a team to send more than the feature needs. Put a re-audit on the calendar for each of these events: a model change, a major source change, and a new feature that shares a source. Rerun the checks from [Evaluating context quality](./evaluating-context-quality.md) each time. A bigger window is a reason to check your budget again, not to fill it.

## Where it goes wrong

- **Context as an afterthought:** Behaviour and the eval bar get scoped, and only during implementation does anyone discover that the corpus doesn't exist.
- **Risk sequenced backwards:** The prompt is built first and the context infrastructure last, so the longest work starts latest.
- **Capturing usage but not gaps:** The team logs whether users liked the answer and never logs which questions had no good context.

## What to do next

- [ ] Add a context audit to discovery: which sources exist, which are current, and who owns each.
- [ ] Put context infrastructure on the delivery plan as its own workstream, sequenced by its own lead time.
- [ ] Log questions with no good context as a separate signal from user ratings.
- [ ] Schedule a context re-audit for a model change, a source change, or a new feature that shares a source.

## Related lessons

- [Context as a spec-able requirement](./context-as-a-spec-able-requirement.md)
- [Technical product management for AI](../technical-product-management/tpm-for-ai-products.md) covers the operating loop and the data flywheel.
- [Discovery to delivery](../technical-product-management/discovery-to-delivery.md)
- [Context governance at scale](./context-governance-at-scale.md) covers a team's shared context repository.

## Sources

- The worked example is invented. Its durations, question counts and topic counts are assumptions.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
