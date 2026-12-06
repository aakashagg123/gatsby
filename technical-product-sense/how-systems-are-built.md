# How systems are built

*Part of [Technical product sense for the AI PM](./README.md)*

*Last reviewed: 2026-12 · Volatility: stable*

<!-- voice: human -->

Say a customer success lead stops you in the corridor and asks whether you can add "export to PDF"
to the reports page. It sounds like a button, and you're tempted to say yes on the spot. Your
engineering lead winces when you mention it, and you can't tell whether that's caution or
something real. This lesson gives you the picture you need to tell the difference. Once you can
see the path a request travels, you can hear "add a button" and see the work hiding behind it.

## The path of a request

Almost every product is a **client**, the browser or app, talking to a **server**. The server is
rarely one thing, though. It's a chain of boxes, and each one has its own job, its own cost and its
own way of failing.

```mermaid
flowchart LR
  U["User / client"] --> CDN["CDN / edge"]
  CDN --> LB["Load balancer"]
  LB --> API["API layer"]
  API --> S1["Service A<br/>(business logic)"]
  API --> S2["Service B"]
  S1 --> DB[("Database")]
  S1 --> C[("Cache")]
  S1 --> Q["Queue"]
  Q --> W["Worker<br/>(async jobs)"]
  W --> DB
```

- The **client** is the browser or app. Work done there costs your servers nothing, but it's
  limited by the user's device and network.
- A **CDN or edge** layer, short for content delivery network, serves static files and cached
  responses from machines close to the user. It's usually cheap and fast, so teams push whatever
  they safely can out to it.
- A **load balancer** spreads traffic across many identical copies of a server. It's how a system
  handles more users: run more copies behind the balancer.
- The **API layer** is the front door to your logic. It checks who's calling, validates the
  request and routes it on.
- **Services** are where business logic lives. Large systems split it into several services,
  sometimes called microservices, so that teams and scaling concerns can move independently.
- The **database** is the source of truth, stored on disk. It's reliable but slower than memory,
  and because every copy of every service shares it, it's often where trouble starts under load.
- A **cache** is a fast, in-memory copy of data that's read often (Redis is a common example). It
  turns a slow database read into a quick one, at the cost of sometimes being **stale**, meaning
  out of date.
- A **queue and worker** handle work the user shouldn't wait on, such as sending an email,
  building a report or calling a slow model. The request returns straight away, and a worker picks
  up the job later.

## Does the user wait?

The most useful question you can ask about any piece of work is whether the user waits for it.
**Synchronous** work sits in the request path, so the user watches a spinner until it's done, and
every box you add makes that wait longer. **Asynchronous** work goes on a queue. The request comes
back with "got it, working on it", and the result arrives later as a notification or a status that
flips to "ready".

Async is how you make heavy work feel instant, but it isn't free. You now have to design for
"it's not done yet". That means a pending state, a ready state, a failed state and some way to
tell the user which one they're in. That's why choosing between the two is a product decision. It
shapes the experience (spinner or "we'll email you"), how fast the product feels, and how well the
system holds up when something downstream is slow.

## Monolith or services

Early products are often a **monolith**: one codebase, deployed as one unit. It's simple and quick
to build on. As the team and the load grow, systems tend to split into services so that parts can
scale and ship on their own. Neither shape is right in general. You're trading simplicity for
independence, and the cost of independence is coordination, since a change that crosses services
needs several teams to agree.

You won't pick the architecture, but knowing which one you're in explains a lot. It's why one
change is a one-line tweak and the next touches five teams, and that's worth knowing before you
put a date on a roadmap.

## From the show: understand the why, not the wiring

Shravan Tickoo, talking about the technical fluency PMs need, draws the line at roughly this
altitude.

> "But at least from an architectural point of view, if you're able to understand why somebody is suggesting this kind of complexity or this kind of a product, that's an amazing thing to have."
> — Shravan Tickoo, [*The Product Management Job Search in 2024: How to Win, with Shravan Tickoo, Former Byju's, Bhanzu PM Leader*](https://www.youtube.com/watch?v=dOrrxtVsbyQ), The Growth Podcast, around 42:03

Sergio Pereira, who has worked as a fractional CPO and CTO for early-stage startups, argues for
keeping that complexity small at the start, and his reason is about people as much as code.

> "I'm a very big proponent of simple architectures, at least early on, like avoid things like very fragmented microservices and so on, because that is a sort of a blueprint for teams to be built around these different modules [...]"
> — Sergio Pereira, [*How to PM with AI at Early Stage Startups | Fractional CPO and CTO, Sergio Pereira*](https://www.youtube.com/watch?v=oJLcUx2Vd8U), The Growth Podcast, around 01:07:00

His point is that the boxes in the diagram tend to become the boxes on the org chart. Split too
early and you can end up with silos that slow every cross-cutting feature. That's his view for
early-stage teams, and a large company with many teams may weigh it differently.

## Worked example: "add PDF export"

This example is invented, so go back to the corridor request and walk it down the path. The click
reaches the API layer, and the service gathers the report's data, which takes several database
reads. Then it renders a PDF, which is heavy work for the server's processor, the central
processing unit (CPU). For a large report that might take somewhere between 5 and 30 seconds
(assumed figures for this example).

Held synchronously, that's a spinner the user stares at for half a minute. On the biggest
accounts the request may time out altogether, and those are often the customers who want export
the most. Meanwhile the service is tied up rendering instead of answering other users.

So the shape changes, and the click *enqueues* an export job and returns at once with "we'll let you
know when it's ready". A worker renders the PDF, saves it to file storage and notifies the user.
It's the same feature, but it makes a different promise, and it carries work nobody mentioned in
the corridor. You now need a jobs queue and a status the user can see ("preparing your
export"). You also need retry behaviour for renders that fail, and a rule for how long stored files
are kept. All of that
was implied by where the work sits on the path, and none of it was in the one-line request.

That's the answer to your engineering lead's wince. It wasn't caution for its own sake. It was the
queue, the status screen and the storage policy arriving in their head at once.

## Where it goes wrong

- **Treating "the backend" as one box** leaves you unable to say where the slowness or the failure
  comes from, so every problem sounds equally hard.
- **Making everything synchronous** forces heavy work into the request path, where it becomes a
  long spinner that times out, usually for your largest customers first.
- **Treating the cache as the truth** leads you to promise "live" data when the screen is reading
  a copy that can be minutes old.
- **Skipping the async states** means choosing a queue without designing the pending, ready and
  failed states. Users then see a job vanish with no word about what happened.

## What to do next

- [ ] Pick one feature you own and draw the boxes a request for it passes through.
- [ ] Mark which box does the expensive work, and ask an engineer whether you got it right.
- [ ] For that feature's heaviest step, decide whether the user should wait for it or be told
      later, and write down what the pending and failed states look like.
- [ ] Find out whether your screens read from the database or from a cache, and how stale the
      cache can be.
- [ ] Tear down a product you use every day. Aman Khan suggests doing this with any experience
      that feels magical.

> "So when you see an experience that feels magical, try to go one level deeper and understand how the system works a bit [...]"
> — Aman Khan, [*AI PM Crash Course 2026: Prototyping → Observability → Evals*](https://www.youtube.com/watch?v=Ej4pBDaHspk), The Growth Podcast, around 01:55:33

Guess which steps are synchronous and which are queued, then look for clues in the interface,
such as a progress bar, an email that arrives later or a "processing" badge.

## Related lessons

- [APIs & contracts](./apis-and-contracts.md): how the boxes talk to each other.
- [Latency, scale & performance](./latency-scale-performance.md): where the time goes along the
  path.
- [Technical sense for AI systems](./technical-sense-for-ai.md): the same path with a model in it.
- [System design: core building blocks](../system-design/core-building-blocks.md): each box in
  engineering depth.
- [Traffic, caching, APIs and storage choice](../system-design/traffic-caching-apis-and-storage-choice.md)
  (system design): how engineers choose between caches, queues and stores.

## Sources

- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
