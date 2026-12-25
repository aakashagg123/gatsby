# Numbers, formulas and papers to know

*Part of [System design for the technical PM](./README.md)*

*Last reviewed: 2026-12 · Volatility: stable*

<!-- voice: human -->

A sales lead forwards you a contract draft for a large customer. It promises 99.99% uptime a month, with service credits if you miss. Engineering says the platform is "very reliable", and the deal closes Friday. Would you sign it?

You can answer that in about a minute, without a meeting, if you carry a handful of numbers in your head. 99.99% of a 30-day month is 4.32 minutes of allowed downtime, so a single bad deploy that takes five minutes to roll back breaks the promise on its own. Most arguments about scope, cost and reliability turn out to be arithmetic arguments in disguise. This lesson gives you the figures to settle them: how slow each kind of operation is, what each "nine" allows, how to turn a daily total into a rate, how big common things are, and the papers that named the ideas real systems still use.

None of these numbers is exact, so say "roughly", show your working and round hard, because being right to a factor of two is enough. Being wrong by a factor of a thousand is the mistake to avoid.

## Latency: the ladder of costs

Picture the operations a computer does as rungs on a ladder, from a read of memory at the top to a packet crossing an ocean at the bottom. Each rung down is much slower, and the gap from top to bottom is huge: an ocean round trip (about 150 ms) takes roughly 1.5 million times as long as a memory read (about 100 ns). Design mostly means keeping the busiest path on the upper rungs.

```mermaid
flowchart LR
  A["Memory<br/>about 100 ns"] --> B["SSD random read<br/>between memory and a disk seek"] --> C["Data center round trip<br/>about 0.5 ms"] --> D["Disk seek<br/>about 10 ms"] --> E["Ocean round trip<br/>about 150 ms"]
```

This is the track's one copy of the latency table. Every figure in it comes from the "Numbers Everyone Should Know" slide in Jeff Dean's 2009 LADIS talk, so the figures describe hardware of that time.

| Operation | Roughly |
| --- | --- |
| L1 cache reference | 0.5 ns |
| Main memory reference | 100 ns |
| Send 2 KB over a 1 Gbps network | 20 µs |
| Read 1 MB sequentially from memory | 250 µs |
| Round trip within the same data center | 0.5 ms |
| Disk seek | 10 ms |
| Read 1 MB sequentially from disk | 20 ms |
| Send a packet California → Netherlands → California | 150 ms |
| Random read from a solid-state drive (SSD) | between a memory read and a disk seek; see your drive's specification sheet |

The solid-state drive (SSD) row is not on Dean's slide, so it carries no number here. An SSD read is much slower than memory and much faster than a spinning disk's seek, and the exact figure varies by drive, so look it up on your own drive's specification sheet. The other rows describe 2009 hardware and some will have changed since, so use the table for ratios and replace the digits with your own measurements before launch.

## Availability: turning nines into minutes

An availability target is a downtime budget in disguise. Google's *Site Reliability Engineering* book defines the terms: a service level indicator (SLI) is "a carefully defined quantitative measure of some aspect of the level of service that is provided", and a service level objective (SLO) is "a target value or range of values for a service level that is measured by an SLI". A service level agreement (SLA) is, in the book's words, "an explicit or implicit contract with your users" that sets what happens when its SLOs are met or missed. The yearly column uses a 365.25-day year, and the monthly column uses a 30-day month.

| Availability | Per year | Per 30-day month |
| --- | --- | --- |
| 99% | 3.65 days | 7.2 hours |
| 99.9% | 8.77 hours | 43.2 minutes |
| 99.99% | 52.6 minutes | 4.32 minutes |
| 99.999% | 5.26 minutes | 26 seconds |

Services that depend on each other in a chain multiply their availabilities. Two 99.9% services in a series chain give about 99.8%, which is twice the downtime of either one. Independent copies in parallel multiply their chances of failure instead, so two 99.9% replicas give 1 − 0.001² = 99.9999%. That only holds if their failures really are independent, and they rarely are, because copies tend to share a rack, a region, a deploy pipeline or a configuration file.

## Turning traffic into rates

A forecast usually arrives as a daily or monthly total, and a design needs a rate per second. These shortcuts do the conversion in your head.

| Fact | Value |
| --- | --- |
| Seconds in a day | 86,400, close to 10⁵ |
| 1 million requests a day | about 12 per second |
| 1 billion requests a day | about 11,600 per second |
| Peak against average | this lesson's rule of thumb: plan for 2 to 3 times the average, then measure yours |
| Powers of two | 2¹⁰ is about a thousand (KB), 2²⁰ a million (MB), 2³⁰ a billion (GB), 2⁴⁰ a trillion (TB) |

Sizes matter too, so keep a few in mind. A universally unique identifier (UUID) is 128 bits, or 16 bytes. A 64-bit ID is 8 bytes, and a character in the American Standard Code for Information Interchange (ASCII), stored as text, takes 1 byte. A short code of 6 Base62 characters (a to z, A to Z, 0 to 9) gives about 56.8 billion values, and 7 characters give about 3.52 trillion.

## Worked example: three promises, checked

*An invented example: the promises and sizes are assumed, and the results are script output from `system-design/code/estimator.py`.*

**The availability promise:** back to the contract, where a promise of 99.99% a month allows 4.32 minutes of downtime, because 0.0001 × 30 days × 24 hours × 60 minutes = 4.32. If your team's usual rollback takes five minutes, one bad deploy breaks the promise, so either the rollback gets faster or the contract says 99.9%.

**Two dependencies:** A checkout depends on a payment service and an inventory service, each at 99.9%. In series they give 0.999 × 0.999 = 99.8%, which allows about 86 minutes of downtime in a 30-day month. That is double what either service promises alone, and it is the number your checkout can honestly promise before you add anything of your own.

**A memory estimate:** A reverse image search holds 100 billion images as vectors of 128 numbers, each number 4 bytes. That's 100 billion × 128 × 4 bytes = 51.2 terabytes (TB). Compressing each vector to 32 bytes gives 100 billion × 32 bytes = 3.2 TB. In this lesson's rough judgment, that moves the index from a large cluster to a handful of big-memory servers, which changes the cost conversation.

## What the arithmetic trades away

Every estimate rests on choices, and each choice costs something.

- **Precision against speed:** More decimals rarely change the design. The cost of stopping early is that you might miss a factor of two, so stop when the next digit would not change what you build.
- **Average against peak:** Sizing for the average fails at the daily peak. Sizing for the worst peak you can imagine wastes money most of the day, so pick a peak you have measured or a ratio you can defend.
- **Nines against cost:** Each extra nine needs more redundancy, faster detection and more practised recovery. The cost is engineering time and spare capacity, and it climbs steeply with each nine.
- **Remembered numbers against measured ones:** The tables get you started in a meeting. They are a decade or more old in places, so they cost you accuracy the moment real measurements exist.

## Classic papers worth knowing

These papers named ideas that engineers still use as shorthand. Most appeared at the Symposium on Operating Systems Principles (SOSP), the Symposium on Operating Systems Design and Implementation (OSDI) or the USENIX Annual Technical Conference (ATC). You don't need to read them all, but it helps to know what someone means by "a Dynamo-style store".

| Year | Paper | Why it still matters |
| --- | --- | --- |
| 2003 | The Google File System | Distributed storage on cheap commodity machines |
| 2004 | MapReduce | Batch processing as map and reduce steps |
| 2006 | Bigtable | Storage as a sparse, distributed, persistent, sorted map |
| 2006 | Chubby | A lock service for loosely coupled systems |
| 2007 | Dynamo | A highly available key-value store with no single leader |
| 2010 | Haystack | Photo storage that keeps metadata in memory to save disk reads |
| 2011 | Kafka | A messaging system for log processing, built around a log |
| 2012 | Spanner | A globally distributed database |
| 2013 | TAO | A data store for the social graph |
| 2014 | Raft | A consensus algorithm designed to be understandable |
| 2015 | Borg | Cluster management, whose lessons shaped Kubernetes |
| 2016 | Deep Neural Networks for YouTube Recommendations | A recommender split into candidate generation and ranking |

## Under the hood

The code lives in `system-design/code/estimator.py`, and the [foundations lesson](./foundations-and-framework.md) uses the same file for its traffic estimate, and it also holds the availability and Base62 functions.

```python
def downtime_minutes(availability, days=30):
    return (1 - availability) * days * 24 * 60

def series(*avail):
    out = 1.0
    for a in avail:
        out *= a
    return out

def parallel(*avail):
    out = 1.0
    for a in avail:
        out *= (1 - a)
    return 1 - out
```

## Where it goes wrong

- **No units:** "A lot of storage" is not an estimate, and nobody can check a number that has no unit.
- **The peak is ignored:** The plan holds on average and falls over at the busiest hour of the busiest day.
- **Nines in the contract but not in the design:** Someone signs an agreement that no part of the architecture was built to meet.
- **Independence is assumed:** Two replicas in the same rack, region or deploy pipeline fail together, so the parallel formula overstates their availability.
- **Old numbers treated as current:** The latency table dates from 2009. Use its ratios, and measure the digits.

## What to do next

- [ ] Turn every availability promise you own into minutes of downtime per month, and compare it with your slowest rollback.
- [ ] Multiply the availabilities of everything on your critical path, and check the result against what you promise customers.
- [ ] Ask your team for peak requests per second, storage per year and the downtime the target allows, and how they got each number.
- [ ] Write down the inputs and units behind every estimate in your next design document.
- [ ] For any redundant pair, ask what they share: a rack, a region, a pipeline or a config file.

## Related lessons

- [Foundations and framework](./foundations-and-framework.md) has the four-step framework and a full traffic estimate.
- [Core building blocks](./core-building-blocks.md) puts IDs and Base62 codes to work.
- [Latency, scale & performance](../technical-product-sense/latency-scale-performance.md) treats latency as a budget a product spends.
- [Reliability and failure](../technical-product-sense/reliability-and-failure.md) explains error budgets from the product side.
- [Cost optimization](../cost-optimization/README.md) turns capacity into money.
- [Generating text and the KV cache](../transformers/generating-text-and-the-kv-cache.md) applies the same counting habit to model serving.
- [Evaluation and observability](../evaluation-and-observability/README.md) covers measuring the real numbers.

## Sources

- Jeff Dean, [*Designs, Lessons and Advice from Building Large Distributed Systems*](https://www.cs.cornell.edu/projects/ladis2009/talks/dean-keynote-ladis2009.pdf), talk slides, LADIS 2009, slide "Numbers Everyone Should Know". Every latency figure in the table, as of 2026-12-13.
- Betsy Beyer et al., *Site Reliability Engineering*, [chapter 4, "Service Level Objectives"](https://sre.google/sre-book/service-level-objectives/): the quoted definitions of SLI, SLO and SLA, as of 2026-12-13.
- RFC 9562, [*Universally Unique IDentifiers (UUIDs)*](https://www.rfc-editor.org/rfc/rfc9562.html), May 2024: a UUID is 128 bits long, as of 2026-12-13.
- The papers, each opened at its publisher's or author's page on 2026-12-13:
  - Ghemawat, Gobioff and Leung, [*The Google File System*](https://research.google/pubs/the-google-file-system/), SOSP 2003.
  - Dean and Ghemawat, [*MapReduce: Simplified Data Processing on Large Clusters*](https://research.google/pubs/mapreduce-simplified-data-processing-on-large-clusters/), OSDI 2004.
  - Chang et al., [*Bigtable: A Distributed Storage System for Structured Data*](https://www.usenix.org/legacy/event/osdi06/tech/chang/chang_html/index.html), OSDI 2006. Section 2 describes the data model as "a sparse, distributed, persistent multi-dimensional sorted map". As of 2026-12-14.
  - Burrows, [*The Chubby Lock Service for Loosely-Coupled Distributed Systems*](https://research.google/pubs/the-chubby-lock-service-for-loosely-coupled-distributed-systems/), OSDI 2006.
  - DeCandia et al., [*Dynamo: Amazon's Highly Available Key-value Store*](https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf), SOSP 2007.
  - Beaver et al., [*Finding a Needle in Haystack: Facebook's Photo Storage*](https://www.usenix.org/conference/osdi10/finding-needle-haystack-facebooks-photo-storage), OSDI 2010.
  - Kreps, Narkhede and Rao, [*Kafka: a Distributed Messaging System for Log Processing*](https://www.microsoft.com/en-us/research/wp-content/uploads/2017/09/Kafka.pdf), NetDB 2011.
  - Corbett et al., [*Spanner: Google's Globally-Distributed Database*](https://www.usenix.org/conference/osdi12/technical-sessions/presentation/corbett), OSDI 2012.
  - Bronson et al., [*TAO: Facebook's Distributed Data Store for the Social Graph*](https://www.usenix.org/conference/atc13/technical-sessions/presentation/bronson), USENIX ATC 2013.
  - Ongaro and Ousterhout, [*In Search of an Understandable Consensus Algorithm*](https://www.usenix.org/conference/atc14/technical-sessions/presentation/ongaro), USENIX ATC 2014.
  - Verma et al., [*Large-scale cluster management at Google with Borg*](https://research.google/pubs/large-scale-cluster-management-at-google-with-borg/), EuroSys 2015. Section 8 describes how lessons from Borg informed Kubernetes.
  - Covington, Adams and Sargin, [*Deep Neural Networks for YouTube Recommendations*](https://research.google/pubs/deep-neural-networks-for-youtube-recommendations/), RecSys 2016.
- The availability, rate and size figures are arithmetic, and the worked example's results are script output from `system-design/code/estimator.py`.
