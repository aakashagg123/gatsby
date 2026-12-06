# Latency, scale & performance

*Part of [Technical product sense for the AI PM](./README.md)*

*Last reviewed: 2026-12 · Volatility: stable*

<!-- voice: human -->

Users keep saying search "feels slow", and the team proposes a month of work tuning the search
service (an invented case we'll work through below). It sounds reasonable, because search is the
thing that's slow. Before you agree to the month, though, you want to know where the time actually
goes, and that question has a habit of pointing somewhere nobody expected. This lesson gives you
two ideas that make the conversation precise: latency is a budget, and scale is a different
problem.

## Latency is a budget

**Latency** is how long one request takes, and the total is the sum of every hop the request
makes. Start with a target. Jakob Nielsen's three response-time limits still frame it well. About
0.1 seconds feels instant, about 1 second keeps the user's flow of thought unbroken, and about 10
seconds is the limit for holding their attention on the task. Once you have a target, every hop
spends from it. The hop times in the diagram below are illustrative figures, not measurements.

```mermaid
flowchart LR
  A["Client<br/>network +20 ms"] --> B["Edge<br/>+5 ms"]
  B --> C["API<br/>+10 ms"]
  C --> D["Service<br/>+15 ms"]
  D --> E[("Cache hit<br/>+5 ms")]
  D --> F[("DB read<br/>+40 ms")]
  D --> G["External API<br/>+300 ms"]
```

In a budget like this illustrative one, a single hop tends to dominate. Shaving the 5 ms cache while a 300 ms
external call sits next to it is wasted effort, so find the biggest bar first. The usual suspects
are database reads, calls to other services or outside APIs, and work done one step after another
that could have run side by side.

## The levers

- **Caching** keeps a fast copy of a slow result. It's often the first lever teams reach for, and
  its cost is that the copy can be stale.
- **Doing less, or doing it earlier** means precomputing results, paginating, and fetching only
  what's on screen.
- **Parallelising** fires independent calls at the same time instead of one after another.
- **Moving work async** applies when the user doesn't need to wait. You [queue
  it](./how-systems-are-built.md) and return straight away.
- **Streaming** shows partial results as they arrive, so the wait *feels* shorter even when the
  total time doesn't change. That's why chat interfaces stream their answers word by word.

For model calls, track *time to first token* separately from total time. A reasoning model can
think for a while before it shows its first word, so streaming alone may not fix the wait. You can
lower the reasoning effort for tasks that don't need it, or show progress while the model works.

## Scale is a different axis

Making one request fast is a separate problem from handling a million of them. **Scale**, or
throughput, is how many requests the system can handle at once, and there are two ways to add it.
**Vertical scaling** means a bigger machine, which is simple but hits a ceiling and gets expensive.
**Horizontal scaling** means more machines behind a [load balancer](./how-systems-are-built.md),
and it's how large systems grow. It only works if the service is **stateless**, meaning any copy
can handle any request, which is why architecture choices made early limit how you can scale
later.

Under load, the bottleneck is often the database, because it's the one thing all those copies
share. When an engineer says "it doesn't scale", it usually means something shared is full.

When more requests arrive than a service can handle, it needs a way to push back instead of
falling over. **Backpressure** is that push-back, such as a queue that stops accepting new work
when it's full, so the senders slow down. **Load shedding** goes further and deliberately rejects
some requests with a quick "try again shortly", so the rest stay healthy. Both are product
decisions in disguise, because someone has to choose which requests get turned away and what those
users see.

## Measure the tail, not the average

Averages hide pain. Say the average response is 200 ms, but the **p95**, the time that 95% of
requests beat, is 4 seconds. That means one request in twenty takes 4 seconds or more, and the
slow ones often belong to the users with the most data, who are frequently your most valuable. Ask
for **percentiles** (p95 and p99), not the mean. A good average with a bad tail is a common
failure, and it's invisible on a dashboard that only shows the mean.

## From the show: where is the time going?

Shuhao Zhang, talking about using traces to find bottlenecks across services, frames the first
question in a way you can borrow word for word.

> "if the overall latency is high, but where? Is it the login? Is it the database?"
> — Shuhao Zhang, [*How to Ship to Production with AI Agents*](https://www.youtube.com/watch?v=-xQPRlk7VRE), The Growth Podcast, around 32:04

Ankit Shukla makes the same point about averages when he describes monitoring an AI feature after
launch.

> "we will have the latency so p50 p95 p99 means that whenever we do averaging averaging is not going to give you the right kind of results"
> — Ankit Shukla, [*AI Evals Explained Simply by Ankit Shukla*](https://www.youtube.com/watch?v=Raa3qjEBvKE), The Growth Podcast, around 50:28

Claire Vo adds the design side. With AI features some waits can't be engineered away, so the
interface has to carry them.

> "So you really have to work with how long is somebody going to have to wait, set expectations? How do you create feedback that the AI is thinking or working for?"
> — Claire Vo, [*PM is Dead. So Now What? | The Claire Vo Episode*](https://www.youtube.com/watch?v=EZQUrQzd280), The Growth Podcast, around 01:01:38

## Worked example: the search box that "feels slow"

This example is invented, and so are its numbers. The target is results within 500 ms of the
user's last keystroke, so the wait for typing to pause counts against it. The measured p95, timed
the same way, is 1,900 ms. Instead of tuning the search service
straight away, you ask for the hop-by-hop budget, and it looks like this.

| Hop | Time at p95 |
| --- | --- |
| Client debounce (waiting for the user to stop typing) | 300 ms |
| Network | 80 ms |
| API layer | 20 ms |
| Search service | 250 ms |
| Permissions check, one call per result row | 1,190 ms |
| Serialisation (packing the response) | 60 ms |
| **Total** | **1,900 ms** |

The search service is 250 of 1,900 ms, which is about 13%, or roughly an eighth of the budget. The
permissions check is 1,190 ms, nearly two-thirds of the total. It makes 40 lookups to another
service one after another, about 30 ms each, when a single batched call could do the same job.
Nobody mentioned it because nobody thought of it as part of search.

So you fix the biggest bar first. Batching the lookups takes the permissions check from 1,190 ms
to 90 ms. With results now cheap, the team also halves the debounce from 300 ms to 150 ms. The new
p95 is 150 + 80 + 20 + 250 + 90 + 60 = 650 ms.

That's a large improvement for an afternoon's work, and it still misses the 500 ms target by 150
ms. Now look at the budget again. The biggest bar left is the search service itself, at 250 ms, so
the team's original idea has become the right next step. The difference is that it's now aimed at
a known 150 ms gap, with the cheap fix already banked. The habit to keep is never accepting
"X is slow" without the hop-by-hop budget, because intuition points at the famous component while
the milliseconds often sit in a dull one.

## Where it goes wrong

- **Optimising the wrong hop** shaves milliseconds off a fast step while a slow one dominates.
- **Confusing latency with scale** means buying bigger machines to fix a slow query, or tuning a
  query when the real problem is a shared database that's full.
- **Watching only the average** lets you ship on a good mean while the p95 tail is awful.
- **Heavy work in the request path** blocks the user on something that should have been queued or
  streamed.
- **No plan for overload** means a traffic spike takes everything down, when shedding some
  requests would have kept most users served.

## What to do next

- [ ] Set a latency target for your most important interaction, using Nielsen's limits as a
      starting point.
- [ ] Ask for the hop-by-hop budget at p95, and check which hop dominates before anyone starts
      tuning.
- [ ] Decide whether the complaint is about latency or about scale, because the fixes differ.
- [ ] Make sure your dashboards show p95 and p99, not only the mean.
- [ ] For an AI feature, find out the time to first token and the total time per call at your
      expected volume, and design what the user sees while they wait.
- [ ] Ask what the service does when it's overloaded, and who chose which requests get turned away.

## Related lessons

- [How systems are built](./how-systems-are-built.md): the path the budget is spent along.
- [Reliability & failure](./reliability-and-failure.md): what happens when a slow hop becomes a
  failed one.
- [Technical sense for AI systems](./technical-sense-for-ai.md): the model call as the expensive
  hop.
- [Traffic, caching, APIs and storage choice](../system-design/traffic-caching-apis-and-storage-choice.md)
  (system design): caching and scaling in engineering depth.
- [Agentic AI as a product](../agentic-ai/agentic-ai-as-a-product.md): latency and cost as an
  agent's business model.

## Sources

- Jakob Nielsen, [*Response Times: The 3 Important Limits*](https://www.nngroup.com/articles/response-times-3-important-limits/),
  Nielsen Norman Group, originally from *Usability Engineering*, 1993 (the 0.1, 1 and 10 second
  limits) (as of 2026-12-06).
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
