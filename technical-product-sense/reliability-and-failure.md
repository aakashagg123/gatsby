# Reliability & failure

*Part of [Technical product sense for the AI PM](./README.md)*

*Last reviewed: 2026-12 · Volatility: stable*

<!-- voice: human -->

It's a Tuesday afternoon and your payment provider has a bad twenty minutes (an invented scenario
we'll walk through below). By the time it recovers, your whole site has been down, including pages
that have nothing to do with payments. The provider's blip didn't cause that on its own. Your own
system's reaction to the blip did, and that reaction was designed by somebody, or more often by
nobody. This lesson is about designing what happens when things go wrong, because in a system made
of many parts, something always is.

## The paths a request can take

In a distributed system, networks drop, services time out and dependencies go down as a matter of
routine. Reliability doesn't mean nothing fails. It means failure is contained, and that every
path a request can take ends somewhere acceptable.

```mermaid
stateDiagram-v2
  [*] --> Request
  Request --> Success: ok
  Request --> Retry: transient error
  Retry --> Success: ok on retry
  Retry --> Fallback: retries exhausted
  Request --> Timeout: too slow
  Timeout --> Fallback
  Fallback --> Degraded: cached / partial / simpler result
  Success --> [*]
  Degraded --> [*]
```

The goal is that no path ends in a hang or an unhandled crash. A product that holds up under
failure differs from a fragile one mainly in whether these unhappy paths were designed on purpose
or left to chance.

## The four tools

- **Retries with backoff** handle the many failures that are brief, such as a network blip or a
  moment of overload. Retrying immediately and forever turns an outage into a stampede, though, so
  teams use **exponential backoff**, which waits longer before each attempt, plus a retry limit.
  Retries are only safe when the operation is [idempotent](./apis-and-contracts.md).
- **Timeouts** stop a request waiting forever. A timeout turns "hung indefinitely" into "failed
  quickly", which gives you the chance to fall back, so every call to another system needs one.
- **Fallbacks and graceful degradation** return a good-enough answer when the best one isn't
  available, such as a cached result, a simpler calculation or a sensible default. A search box
  that falls back to plain keyword results when the smart ranking service is down still works.
- **Circuit breakers** stop calls to a dependency that is clearly down. The breaker "trips" and
  sends requests straight to the fallback until the dependency recovers, which stops one failure
  spreading across the system.

## How reliable is reliable enough?

Reliability is often measured as **uptime**, described in "nines". Over a 365-day year, 99.9%
uptime ("three nines") allows about 8.76 hours of downtime, and 99.99% allows about 52.6 minutes.
Each extra nine tends to cost far more engineering than the one before it, so the target is a
product tradeoff. A payments flow may need four nines, while a "related articles" widget can fail
silently and hurt nobody. Match the target to what a failure costs the user.

Two terms come up in these conversations. A **service level agreement (SLA)** is the promise you
make to customers, often in a contract. A **service level objective (SLO)** is the internal target
the team engineers towards, which is usually stricter than the SLA so there's headroom.

An **error budget** turns the SLO into a decision rule. Google's site reliability engineering
(SRE) workbook defines it as 100% minus the SLO, so a 99.9% target leaves 0.1% of requests free to
fail. The workbook says the policy for spending that budget should be approved by all the key
stakeholders, which it names as the product manager, the development team and the site reliability engineers
(SREs). Its
example actions for an exhausted budget include giving reliability bugs top priority and a
production freeze that halts certain changes. Notice that the product manager is on that list.
Deciding what happens when the budget runs out is partly your call.

For an AI feature, this lesson's view is that a wrong or refused answer should count as a bad
event alongside HTTP errors. A model that returns a confident wrong answer with a success code is
down as far as the user is concerned, even though nothing on the server dashboard turned red.

## From the show: practise the failure

Vineeth Madhusudanan, an individual contributor (IC) PM who has worked at Microsoft, Meta and
Statsig, describes what he learned from a Microsoft team that worked on the
infrastructure holding Office 365's user-level data.

> "Any failure you wanted to protect against needed to be a very common failure. You couldn't have failures that only happened once a year because you'd be terrible at dealing with it."
> — Vineeth Madhusudanan, [*Stop Using Frameworks: Lessons from Super-Senior IC PM Vineeth Madhusudanan (Microsoft, Meta, Statsig)*](https://www.youtube.com/watch?v=vZDTWn--zrc), The Growth Podcast, around 01:24:44

In his telling, the team would literally unplug a server to make sure the system coped. The idea
carries over to small teams. A fallback that has never run is a guess, so exercise it on purpose.

For AI features, Jyothi Nookula frames reliability as a question about trust rather than uptime.

> "what is the error rate that our users can tolerate before your trust breaks for that user? [...] Or do we need a fallback deterministic system to begin with?"
> — Jyothi Nookula, [*AI PM at Netflix, Amazon and Meta - Here's How to Become an AI PM (Fundamentals + Job Search)*](https://www.youtube.com/watch?v=RlsOGvrpEsw), The Growth Podcast, around 10:24

A common fallback for a model feature is a second model, from the same provider or another one.
That only works if you know how the second model behaves on your task, and Ankur Goyal's habit
applies here as much as to upgrades.

> "If you have evals that are failing, then when a new model comes out, the first thing you should do is just rerun those evals."
> — Ankur Goyal, [*Evals are the new PRD. Here is the playbook with the CEO of the leader in the space (Ankur Goyal, Founder and CEO, Braintrust)*](https://www.youtube.com/watch?v=71qvIkO9d_A), The Growth Podcast, around 39:12

Goyal runs an eval company, so he has a stake in the advice. The point still holds that a fallback
model you've never scored is an untested fallback.

## Worked example: the retry storm

This example is invented, and so are its numbers. Your payment provider slows down, and its
responses go from 300 ms to 8 seconds. Every service that calls it starts timing out and, trying to
be helpful, retries. Traffic to the struggling provider triples. Your own request threads are now
parked waiting on payments, so unrelated pages slow down too. Users refresh, which sends a second
wave of retries from one layer up. A 20-minute slowdown at the provider becomes a site-wide outage,
caused less by the failure than by your system's response to it.

Now apply the tools in order. A **timeout** caps how long anything waits, so the 8-second calls are
cut off at 2 seconds. **Backoff with jitter**, which adds a random delay to each wait, spreads the
retries out so they don't all land at once. A **circuit breaker** notices the provider is sick and
fails fast for a while instead of queueing more requests behind it. Then the **fallback** decides
what the user sees. A message that says "payment is taking longer than usual, we'll email your
receipt" beats a spinner, and a spinner beats an error page.

The product decision hiding in that incident is which of those experiences you chose in the spec,
and which ones users got by accident. Write the failure experience down before launch, because the
system will run it whether or not anyone designed it. How the team responds while it's happening,
from severity to the postmortem, is covered in [incidents and
postmortems](../technical-product-management/incidents-and-postmortems.md).

## Under the hood

Here's a common shape for retries. Each wait doubles, a cap stops it growing without limit, and a
random draw spreads the clients out. The base, cap and attempt limit below are illustrative.

```python
import random, time

def call_with_retries(call, max_attempts=4, base=0.5, cap=8.0):
    for attempt in range(max_attempts):
        try:
            return call(timeout=2.0)          # never wait forever
        except TransientError:
            if attempt == max_attempts - 1:
                raise                         # hand over to the fallback
            delay = min(cap, base * 2 ** attempt)
            time.sleep(random.uniform(0, delay))   # jitter spreads retries out
```

The error budget arithmetic is just as simple. Suppose, as an illustration, the service handles
10 million requests in a 30-day window with a 99.9% SLO. The budget is 0.1% of 10,000,000, which is
10,000 failed requests for the window. If a bad deploy burns 6,000 of them in an afternoon, the
policy, rather than a debate, decides what happens next.

## Where it goes wrong

- **No degraded path** leaves the feature with two states, working and a blank screen, so the
  first outage reaches every user.
- **Retry storms** come from naive retries with no backoff, which turn a small blip into a full
  outage.
- **Calls with no timeout** let one slow dependency hang the whole request.
- **The retired model** is a pinned model version whose retirement date nobody owns. The date
  arrives, requests start failing, and the replacement behaves differently on your evals. Keep a
  list of every model version in use with its retirement date and an owner, and score the
  replacement well before the date.
- **Uniform reliability** spends four-nines effort on a widget that could fail quietly, while the
  checkout has no fallback.

## What to do next

- [ ] For your feature, write down what the user sees when each dependency is slow, down or wrong.
- [ ] Check that every outside call has a timeout, a bounded number of retries with backoff, and a
      fallback.
- [ ] Confirm that every retried operation is idempotent.
- [ ] Agree an error-budget policy with engineering, including what happens when the budget runs
      out.
- [ ] Run the fallback on purpose at least once before you rely on it.
- [ ] For each model version in use, name the owner and the retirement date, and score the
      replacement on your evals.

## Related lessons

- [APIs & contracts](./apis-and-contracts.md): idempotency, the thing that makes retries safe.
- [Latency, scale & performance](./latency-scale-performance.md): when slow turns into down.
- [Technical sense for AI systems](./technical-sense-for-ai.md): wrong answers as failures.
- [Incidents & postmortems](../technical-product-management/incidents-and-postmortems.md)
  (technical product management): responding when it fails anyway.
- [Reliability and operations](../system-design/reliability-and-operations.md) (system design):
  the mechanics in engineering depth.
- [Agentic AI: reliability & evals](../agentic-ai/reliability-and-evals.md): the same discipline
  when the component is a model in a loop.

## Sources

- Google, [*Implementing SLOs*](https://sre.google/workbook/implementing-slos/),
  in *The Site Reliability Workbook*, Google (the error budget as 100% minus the SLO, the policy
  approved by the product manager, the development team and the SREs, and the example actions)
  (as of 2026-12-06).
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
