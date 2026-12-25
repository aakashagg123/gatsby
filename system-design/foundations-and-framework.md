# Foundations & framework

*Part of [System design for the technical PM](./README.md)*

*Last reviewed: 2026-12 · Volatility: stable*

<!-- voice: human -->

Six weeks before launch, your tech lead asks for two sprints to shard the database. The argument sounds responsible: if the product takes off, one database won't hold, and moving data later is painful. You have no way to judge it, so you either say yes and lose a month, or say no and carry a worry you can't name. What would you need to know to make that call in ten minutes?

You'd need two things. The first is a rough number: how many requests a second you expect at peak, how much data a year, and where that load sits on the scale from "one database is bored" to "one database is on fire". The second is a picture of how systems usually grow, so you can see which step the team is proposing to skip ahead to. This lesson gives you both, plus a four-step way to run any design discussion so it doesn't drown in detail before anyone agrees on what is being built.

## Start with arithmetic, not boxes

Jeff Dean, in a 2009 talk at the workshop on Large-Scale Distributed Systems and Middleware (LADIS) about building large systems at Google, called estimation an important skill:

> "Important skill: ability to estimate performance of a system design – without actually having to build it!"
> — Jeff Dean, *Designs, Lessons and Advice from Building Large Distributed Systems*, LADIS 2009 talk slides

The same slide deck carries the table now passed around as "numbers everyone should know". This track keeps one copy of that table, with its date and its caveats, in [Numbers, formulas and papers](./numbers-and-formulas.md#latency-the-ladder-of-costs). The short version is that memory is fast, a disk seek is slow, and a trip across an ocean is slower still, so a design keeps its busiest path close to memory.

Estimation is not about precision. You want to know whether you need terabytes (TB) or petabytes (PB), and whether the load is hundreds of queries per second (QPS) or hundreds of thousands. Being off by a factor of two rarely changes the design. Being off by a factor of a thousand changes everything, and that is the mistake the arithmetic catches.

## Worked example: a Twitter-like service on one page

*An invented example: the inputs are assumed, and the results are script output from `system-design/code/estimator.py`.*

Say you're sizing a short-post service. Assume 200 million daily active users, 2 posts each per day, 300 bytes per post and 100 reads for every write. Also assume peak traffic runs at 3 times the average, which is this example's assumption rather than a law, so measure your own.

| Quantity | How it's computed | Result | What it tells you |
| --- | --- | --- | --- |
| Posts per day | 200 million × 2 | 400 million | |
| Write rate | 400 million ÷ 86,400 seconds | about 4,630 per second | This example assumes one well-tuned database cluster, with queues in front, can take this. Check it against your own database's measured limits. |
| Peak write rate | 4,630 × 3 | about 13,900 per second | Size the write path for this, not the average. |
| Read rate | 4,630 × 100 | about 463,000 per second | Reads outnumber writes a hundred to one, so cache and precompute. |
| Post text per day | 400 million × 300 bytes | about 120 gigabytes (GB) | Small. |
| Post text per year | 120 GB × 365 days | about 43.8 TB, before replicas | Media will dwarf this, so media goes to object storage and a content delivery network (CDN). |

Now go back to the sharding request. At 13,900 writes a second at peak, the write load is real but not exotic, and the reads are the bigger problem. That points first at caching and read replicas, with sharding as a later step you plan for but don't build yet. The numbers don't make the decision for you, but they move the argument from "what if" to "at what load".

Round hard and say so out loud. The goal is the right order of magnitude, not decimals.

## How one server becomes many

Most systems grow along a familiar path. Each step removes one bottleneck and exposes the next, which is why it helps to know where your system sits on the path before anyone proposes a jump.

```mermaid
flowchart TD
  A[Single server] --> B[Separate DB tier]
  B --> C[Load balancer + horizontal web]
  C --> D[Database replication]
  D --> E[Cache tier]
  E --> F[CDN for static assets]
  F --> G[Stateless web tier]
  G --> H[Multi-datacenter]
  H --> I[Message queues]
  I --> J[Database sharding]
```

Everything starts on one machine, with the web server, the database (DB), the cache and the static files sharing a box. The first split separates **compute**, the application servers, from **storage**, the database. They scale differently. Compute holds no state, so you can add copies, while storage needs replication and rules about consistency.

A **load balancer** then sits in front of the web servers and spreads requests across them. Users reach the balancer's public Internet Protocol (IP) address, while the servers behind it keep private addresses. That lets you add servers behind it and removes the single web server as a point of failure.

**Database replication** usually comes next, in the leader-follower shape. Writes go to one leader, and reads spread across follower copies. If the leader fails, a follower is promoted, and if a follower fails, reads move to the others. The cost is replication lag, so a read from a follower can be a little stale. That is fine for a profile page and dangerous for an account balance, and [Distributed data and consistency](./distributed-data-and-consistency.md) covers what each kind of replica promises.

A **cache tier**, such as Redis or Memcached, sits between the web tier and the database. In the common read path, called cache-aside, the app checks the cache first, falls back to the database on a miss, and fills the cache itself for next time. The decisions that matter are when entries expire, which entries to drop when the cache is full, where dropping the least recently used (LRU) entry is a common choice, and how to keep the cache in step with the database on writes. [Traffic, caching, APIs and storage choice](./traffic-caching-apis-and-storage-choice.md) goes through them.

A **CDN** keeps copies of static files on servers near users. Expiry tuning matters, because a short expiry sends traffic back to your servers and a long one serves stale files. **Statelessness** means moving session data out of each web server into a shared store, so any request can go to any server. That is what makes automatic scaling and a second data center possible.

**Sharding** is the last step on the path. When one database can no longer take the writes or hold the data, you split the data across several databases by a **shard key**. A good key spreads data evenly and keeps your most common queries inside one shard. Sharding brings three hard problems:

- **Resharding:** Shards grow unevenly, and moving data between them is slow and risky. [Consistent hashing](./core-building-blocks.md) limits how much data has to move when you add a shard.
- **Hot spots:** One shard gets far more traffic than the rest, for example because a celebrity's data lives there. Teams give hot keys their own shard, or split them further.
- **Joins:** A query that needs data from several shards is slow or impossible. You copy data into the shape each query needs, which trades storage for simpler reads.

This is why the sharding request in the opening deserves a number before a yes. Each step on the path costs engineering time and adds a way to fail, so you take the step when the arithmetic says the current one is about to run out.

## Availability in nines

Availability is often stated in "nines". The table turns each one into allowed downtime. The yearly column uses a 365.25-day year, and the daily column uses a 24-hour day.

| Availability | Downtime per year | Downtime per day |
|---|---|---|
| 99% (two nines) | 3.65 days | 14.4 minutes |
| 99.9% | 8.77 hours | 1.44 minutes |
| 99.99% | 52.6 minutes | 8.6 seconds |
| 99.999% (five nines) | 5.26 minutes | 0.86 seconds |

The same arithmetic per 30-day month, and what happens when services depend on each other, is in [Numbers, formulas and papers](./numbers-and-formulas.md#availability-turning-nines-into-minutes).

## A four-step way to run a design discussion

A design discussion goes wrong in a predictable way: someone draws a database before anyone has agreed how many users there are. The four-step framework in the *System Design Interview* books listed by ByteByteGo prevents that by fixing the order. The minute splits in the diagram are that chapter's suggestion for a 45-minute interview, so treat them as a guide rather than a rule.

```mermaid
flowchart LR
  S1["1. Understand & scope<br/>(3–10 min)"] --> S2["2. High-level design<br/>(10–15 min)"]
  S2 --> S3["3. Design deep dive<br/>(10–25 min)"]
  S3 --> S4["4. Wrap-up<br/>(3–5 min)"]
```

**Step 1, understand the problem and fix the scope:** Ask what the system must do, write down your assumptions, and fix the scale in users, QPS, storage and latency. You can't design everything in 45 minutes, so the scope decides what you detail and what you only sketch.

**Step 2, propose a high-level design and get agreement:** Draw the boxes: clients, load balancers, web servers, caches, databases, queues and CDNs. Walk the main use cases through the diagram and do a quick estimate. Get agreement before you go deeper, because a deep dive on the wrong design wastes everyone's time.

**Step 3, go deep:** Pick the two or three parts that are hardest or matter most. This is where algorithms, data models, interfaces, consistency and failure handling come in. A careful treatment of one part beats a shallow pass across all of them.

**Step 4, wrap up:** Summarize the design and name the bottlenecks you didn't address. Say what you'd improve next, such as error handling, the next scaling step, or monitoring. This is where you show you understand the system's limits as well as its strengths.

### What a good review looks for

The rubric below is this lesson's own, and it works in a team design review as well as in a hiring interview.

| What | The question behind it |
| --- | --- |
| Scoping | Did you ask what the system must do, separate functional from non-functional needs, and fix the scale before you drew boxes? |
| High-level design | Did you produce a working architecture, with interfaces, a data model and the core parts? |
| Depth and tradeoffs | Did you find the bottleneck, go deep on it, and say why you chose one option over another? |
| Communication | Did you state assumptions, think aloud and adapt to hints? |

If you want a finer split of the 45 minutes, this is the one this lesson suggests:

| Phase | Minutes | Output |
| --- | --- | --- |
| Requirements | about 5 | Features, scale, latency, availability, consistency |
| Estimates | about 5 | Queries per second, storage, bandwidth, to the precision that changes the design |
| Interface and data model | about 5 | The few calls and tables that matter |
| High-level design | about 10 | A box diagram that works end to end |
| Deep dives | about 15 | The hardest parts: hot spots, consistency, failure |
| Wrap-up | about 5 | Tradeoffs, bottlenecks, what you would do next |

Some reviewers want depth early, so follow their lead. Say your assumptions out loud and check them as you go: "I'll assume 100 million daily users and mostly reads. Does that match what you had in mind?"

## From the show

Abishek Viswanathan, whom his episode introduces as a two-time former CPO, was describing how product teams are reorganizing around platform roles when he said this:

> "For far too long, we have built products and platforms without systems thinking."
> — Abishek Viswanathan, [*“Product Management isn’t going to exist in 5 years” - 2x CPO*](https://www.youtube.com/watch?v=7GjmKb8_3To), The Growth Podcast, around 49:56

That's his view of where product roles are heading, not a finding. It is a fair description of the gap this track is for, though. A PM who can run the arithmetic above and walk the four steps can ask for the number behind a request like "shard before launch" instead of taking it on trust.

## What happens when you type a URL and press Enter

This one question touches every layer in the track. Practise telling it in two minutes, then go deep wherever someone points.

1. **Domain Name System (DNS):** The browser and the operating system check their caches. If the name is unknown, a resolver asks the root servers, then the servers for the top-level domain, then the servers that hold the answer, and gets back an address, often a CDN's.
2. **Connection:** Over the classic stack, a Transmission Control Protocol (TCP) handshake is followed by a Transport Layer Security (TLS) handshake. HTTP/3 runs instead over QUIC, a newer transport built on the User Datagram Protocol (UDP), which combines the transport and cryptographic handshakes into one.
3. **Request:** The HTTP request reaches the CDN's edge server. On a miss, a load balancer forwards it to an application server.
4. **Backend:** Services read caches and databases, may call other services, and build a response.
5. **Response:** The HyperText Markup Language (HTML) page returns. The browser parses it, fetches the style sheets (CSS), scripts and images, mostly from the CDN, and draws the page.

Each step is a place where a design can be fast or slow, and a place where it can fail.

## How to practise: a seven-stage plan

The stages and durations below are this lesson's suggestion, and they assume 8 to 12 focused hours a week. If you already know a stage, move through it faster.

| Stage | Focus | Build this |
| --- | --- | --- |
| 0. Foundations (2 to 4 weeks) | Networking, operating systems, SQL, indexes, transactions, big-O | A small REST API on Postgres. Add an index and a cache. Measure p50 and p95 latency before and after. |
| 1. Building blocks (4 to 6 weeks) | Load balancers, caches, CDNs, queues, search, rate limiters, ID generators | Write a load balancer and a rate limiter, then load-test them. |
| 2. Distributed systems core (4 to 6 weeks) | Replication, partitioning, consistency, quorums, consensus, clocks | A replicated key-value store sharded with consistent hashing. Kill nodes and watch. |
| 3. Classic designs (6 to 8 weeks) | 15 or more designs with the framework above | One design document a week, reviewed by someone else. |
| 4. Scale and reliability (3 to 4 weeks) | SLOs, timeouts, retries, circuit breakers, safe deploys, disaster recovery | Inject failures into your project and write a blameless postmortem. |
| 5. ML and GenAI design (4 to 6 weeks) | Recommendations, ranking, search, vector search, LLM serving, agents | A small two-stage recommender, or an open model served behind an API. |
| 6. Practice (ongoing) | Timed mock reviews, out loud | Ten or more mocks. Keep a log of the feedback and fix one habit a week. |

The study habit that works best here is recall. Read one design, then redraw it from memory on a blank page before you read it again. The [question bank](./question-bank.md) gives you fifty-odd prompts to practise on.

## Under the hood

The file is `system-design/code/estimator.py`. It holds the estimation formulas as small functions, so you can change an assumption and watch the answer move.

```python
def twitter_like(dau=200e6, posts_per_user=2, read_ratio=100, bytes_per_post=300):
    posts = dau * posts_per_user
    write_qps = posts / 86_400
    return dict(write_qps=write_qps, peak_write_qps=3 * write_qps, read_qps=write_qps * read_ratio,
                gb_per_day=posts * bytes_per_post / 1e9, tb_per_year=posts * bytes_per_post * 365 / 1e12)
```

The file ends with asserts for every number in the worked example, plus the Base62 and availability figures used in [Numbers, formulas and papers](./numbers-and-formulas.md). Run `python3 system-design/code/test_examples.py` to check them all.

## Where it goes wrong

- **Building for scale you don't have:** The team shards before it has used replication, or adds a cache before it has added the right index. Each step costs months and adds a failure mode, so take it when the numbers say so.
- **Estimates without units:** "We need a lot of storage" is not an estimate. Write every figure with its unit: requests per second, gigabytes (GB) per day, milliseconds.
- **Ignoring the read-to-write ratio:** A system with 100 reads per write and one with a single read per write need different designs, and a plan that doesn't state the ratio can't be judged.
- **State stuck in the web tier:** Sticky sessions pin each user to one server, which blocks scaling out and turns a server restart into logged-out users.
- **A single point of failure:** Any part without a spare can take the whole product down, and it is usually the one nobody listed, such as the load balancer or the DNS provider.

## What to do next

- [ ] Ask your team for the peak QPS, the storage per year and the read-to-write ratio, and how each number was derived.
- [ ] Ask which tier hits its limit first, compute, storage or network, and at what load.
- [ ] Before you approve a scaling project, place the system on the growth path above and check that the step being proposed is the next one.
- [ ] Check that the web tier holds no session state, so any request can go to any server.
- [ ] List every part that has no spare, including the load balancer and DNS.
- [ ] If sharding is on the table, ask what the shard key is and which common query it would split across shards.

## Related lessons

- [Numbers, formulas and papers](./numbers-and-formulas.md) has the latency table, the availability arithmetic and the classic papers.
- [Core building blocks](./core-building-blocks.md) covers consistent hashing, rate limiting and ID generation, which the growth path relies on.
- [How systems are built](../technical-product-sense/how-systems-are-built.md) reads the same parts from the product side, without designing them.
- [Latency, scale & performance](../technical-product-sense/latency-scale-performance.md) treats latency as a product budget.
- [Economics of infrastructure](../technical-product-sense/economics-of-infrastructure.md) puts a price on each scaling step.
- [Reliability and failure](../technical-product-sense/reliability-and-failure.md) explains what the nines mean for users.
- [Production failure modes](../content/06-strategy-tradeoffs/production-failure-modes.md) shows how these patterns fail when a language model is in the loop.

## Sources

- Jeff Dean, [*Designs, Lessons and Advice from Building Large Distributed Systems*](https://www.cs.cornell.edu/projects/ladis2009/talks/dean-keynote-ladis2009.pdf), talk slides, LADIS 2009. The quote on estimation and the "Numbers Everyone Should Know" slide, as of 2026-12-13.
- ["A framework for system design interviews"](https://bytebytego.com/courses/system-design-interview/a-framework-for-system-design-interviews), a chapter of the *System Design Interview* course at ByteByteGo, which ByteByteGo's own listing, ["System Design Interview Books: Volume 1 vs Volume 2"](https://blog.bytebytego.com/p/system-design-interview-books-volume), places in Volume 1 (listing as of 2026-12-23). The four steps and their minute ranges, as of 2026-12-13. The opened page names no author, so this lesson credits none.
- RFC 9000, [*QUIC: A UDP-Based Multiplexed and Secure Transport*](https://www.rfc-editor.org/rfc/rfc9000.html), May 2021, section 7: the combined cryptographic and transport handshake. RFC 9114, [*HTTP/3*](https://www.rfc-editor.org/rfc/rfc9114.html), June 2022: HTTP over QUIC, as of 2026-12-13.
- The availability table is arithmetic, with a 365.25-day year and an 86,400-second day. The worked example's inputs are invented, and its results are script output from `system-design/code/estimator.py`.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its [licence](https://github.com/aakashg/growth-podcast-transcripts/blob/main/LICENSE). The transcript text is machine-made and the quotes have not been checked against the audio.
