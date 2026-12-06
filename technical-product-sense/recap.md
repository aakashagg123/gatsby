# Technical product sense — recap & real-world examples

*Part of [Technical product sense for the AI PM](./README.md)*

<!-- voice: human -->

This page pulls the module together. It starts with four short stories, all of them labelled
illustrations rather than real incidents, then a table with one idea and one question per lesson.
It ends with a self-test you can use to check what stuck.

## Stories worth remembering

**The duplicate charge (an illustration).** A payment request times out and the app retries.
Without [idempotency](./apis-and-contracts.md), the customer is charged twice, and one missing key
turns into a week of refunds. "What happens on retry?" is a question worth asking of every write,
because the answer stays invisible until the day it isn't.

**The p95 that averaged fine (an illustration).** A feature ships with a healthy 200 ms average
response time. The users with the most data, who are often the most valuable, quietly wait 4
seconds, and nobody looked at the [p95 tail](./latency-scale-performance.md). Averages hide your
worst experiences, so ask for percentiles.

**The migration nobody scoped (an illustration).** A "quick" feature turns out to need a
relationship the [data model](./data-and-the-data-model.md) never stored, and a two-week estimate
becomes a two-month migration. "Does this data exist, in a usable shape?" belongs in discovery,
not in the middle of the build.

**The AI feature nobody could debug (an illustration).** A model feature ships without evals or
observability. Weeks later quality has drifted, and nobody can tell whether the prompt, the
retrieval, the model version or the data is to blame. [Evals and
observability](./technical-sense-for-ai.md) are the reliability of an AI feature, and the
[debt](./tech-debt-and-estimation.md) of skipping them tends to come due at the worst moment.

## Module recap

| Lesson | The one idea | The question it makes you ask |
| --- | --- | --- |
| [How systems are built](./how-systems-are-built.md) | A request travels a chain of boxes | Which box does the expensive work, and does the user wait for it? |
| [APIs & contracts](./apis-and-contracts.md) | Components talk through promises | What happens on failure or retry? |
| [Data & the data model](./data-and-the-data-model.md) | The model decides what's possible | Does this data exist, usably, and may we use it? |
| [Latency, scale & performance](./latency-scale-performance.md) | Latency is a budget, and scale is load | Which hop dominates, and is this about speed or load? |
| [Reliability & failure](./reliability-and-failure.md) | Design the unhappy paths | When this fails, what does the user see? |
| [Tech debt & estimation](./tech-debt-and-estimation.md) | Debt charges interest, and estimates are ranges | What is this estimate made of? |
| [Security & privacy sense](./security-and-privacy.md) | Check who may see what, and bound the damage | If this piece were compromised tonight, what would an attacker hold? |
| [The economics of infrastructure](./economics-of-infrastructure.md) | The curve matters more than the total | What multiplies as we grow? |
| [Technical sense for AI](./technical-sense-for-ai.md) | The system around the model is the product | At what quality does this feature pay for itself? |

**The through-line.** Technical product sense is the ability to see the system behind a feature.
That means the boxes a request travels, the contracts between them, where the data lives, where
time and money go, who can see what, how it fails and what it costs to change. With a model in the
system, every one of these gets a probabilistic twist, but the discipline stays the same. You
understand the shape of the system well enough to build with it, and to earn the trust of the
engineers who do.

> **Walk-away question:** *"For this feature, can I draw the system on a whiteboard, with the
> boxes, the slow hop, the costly line and the failure paths? And if there's a model in it, do I
> know the quality bar at which it pays for itself?"*

## Test yourself

1. **A colleague asks for "a button that exports everything to PDF". What do you ask before you
   promise a date?**
   <details><summary>Answer</summary>Where the work sits on the request path. Heavy rendering held synchronously means a long spinner and timeouts for the biggest accounts. Queued, it needs a job queue, a visible status, retries and a storage policy. Ask whether the user should wait. (<a href="./how-systems-are-built.md">How systems are built</a>)</details>
2. **A payment call times out and the app retries. What property makes that safe, and how does it
   work?**
   <details><summary>Answer</summary>Idempotency. The client sends a unique key with each payment attempt, and the server returns the original result for a repeated key, so a retry can't charge twice. (<a href="./apis-and-contracts.md">APIs & contracts</a>)</details>
3. **Your model provider starts returning 429s with no retry-after header. Why shouldn't your code
   just keep retrying?**
   <details><summary>Answer</summary>Not every 429 is a passing rate limit. On Anthropic's API, a usage tier's monthly spend cap also returns a 429 with no retry-after, and it keeps failing until access resumes. That's a budget alert for a person, not a blip to retry. (<a href="./apis-and-contracts.md">APIs & contracts</a>)</details>
4. **Why is "where does this data live, and how is it shaped?" a product question?**
   <details><summary>Answer</summary>The data model decides which features are possible without a migration. A question the model can't answer needs new data, and heavy analytical reads don't belong on the live store. For AI, you also need to know whether you're allowed to use the data. (<a href="./data-and-the-data-model.md">Data & the data model</a>)</details>
5. **"It's slow" and "it falls over under load". Why must you keep these apart?**
   <details><summary>Answer</summary>Latency is how long one request takes, and scale is how many the system handles. Latency is fixed by finding the dominant hop in the budget. Scale is fixed by adding copies and relieving the shared bottleneck. Fixing the wrong one wastes months. (<a href="./latency-scale-performance.md">Latency, scale & performance</a>)</details>
6. **Name four tools that keep a dependency's slowdown from becoming your outage.**
   <details><summary>Answer</summary>Timeouts cap the wait. Retries with backoff and jitter stop retries piling up at once. Circuit breakers fail fast while the dependency is sick. A designed fallback controls what the user sees. (<a href="./reliability-and-failure.md">Reliability & failure</a>)</details>
7. **Engineering says "three weeks" for two form fields. What's the better response than "it's a
   form"?**
   <details><summary>Answer</summary>Ask them to walk you through the three weeks. The pieces (a migration, a backfill, several services, old app versions, a partner export) turn a fight about the total into choices about scope. (<a href="./tech-debt-and-estimation.md">Tech debt & estimation</a>)</details>
8. **Your support agent reads incoming emails, can see account details and sends replies. What's
   the risk, and what's the fix?**
   <details><summary>Answer</summary>It has all three legs of the lethal trifecta: private data, untrusted content and a way to send data out. An email can instruct it to leak the account. Remove a leg, for example by sending replies only to the verified address and putting a person in front of replies that contain account data. (<a href="./security-and-privacy.md">Security & privacy sense</a>)</details>
9. **Two features cost the same today. Why might one become a margin problem next year?**
   <details><summary>Answer</summary>Their costs may grow along different curves. A cost that scales with links between users, like per-post notifications to followers, can grow faster than the user count. Ask "what multiplies?" at spec time. (<a href="./economics-of-infrastructure.md">The economics of infrastructure</a>)</details>
10. **The drafted-reply feature costs about a penny a ticket in model fees. Why isn't that the
    number that decides whether to build it?**
    <details><summary>Answer</summary>Because the acceptance rate decides the value. An accepted draft saves agent time, while a rejected one costs reading time. In the lesson's invented numbers the feature loses money below about 34% acceptance, so the first thing to build is the eval that measures acceptance. (<a href="./technical-sense-for-ai.md">Technical sense for AI systems</a>)</details>

---

← Back to [module overview](./README.md)

## Sources

The stories on this page are illustrations, not reports of real incidents. The facts behind each
answer, such as vendor behaviour and prices, are sourced in the lesson it links to.
