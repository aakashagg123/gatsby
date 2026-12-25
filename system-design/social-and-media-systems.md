# Social and media systems

*Part of [System design for the technical PM](./README.md)*

*Last reviewed: 2026-12 · Volatility: stable*

<!-- voice: human -->

At nine on a Friday evening, a creator's post takes off (an invented example). Within a minute, tens of thousands of people a second are tapping "like". The count under the post freezes, and then the database row that holds it starts timing out. Soon the feed is slow for everyone, including people who never saw the post. Nothing is broken in the usual sense. One small action, repeated by a crowd, landed on one place.

Social and media products share that shape: a small action by one person has to reach many people, fast, at huge volume. A like updates a number that millions watch. A friend search walks a graph. A swipe has to meet another person's swipe. A photo from fifteen years ago has to come back on demand. An upload has to become a set of playable videos within minutes, and a live event has to stream to a crowd that arrives all at once. This lesson walks through those designs. They are this lesson's own reference designs, with every scale figure invented, and the named Facebook systems come from the papers listed in Sources. By the end you should be able to decide which numbers in your product must be exact, which can lag, and what you switch off first when a crowd arrives.

## Likes at global scale {#likes-at-global-scale}

Picture a stadium with one ticket window. Every fan queues at the same window, and the clerk's speed hardly matters. Open sixteen windows and put up a screen that adds their tallies, and the queue melts away. The analogy breaks in one place, which is also the cost: the screen is now a sum that takes work to compute and can be a moment behind. The fix for counters, feeds and live events follows the same idea. Spread the hot spot, then combine the results when someone looks.

```mermaid
flowchart LR
  T["Tap like"] --> API["Like API"] --> DB["Likes table<br/>unique (user, post)"] --> LOG["Event log"] --> AGG["Aggregator"] --> SC["Sharded counters"] --> CC["Count cache"]
  SC --> PUSH["Batched push to viewers"]
```

- **The write path:** record each (user, post) pair once, under a unique key, so a double tap does not count twice. Then publish a like event to a log.
- **The count:** an aggregator reads the log and updates the count in batches, and a cache serves it. For a viral post, use **sharded counters**: split one counter into many rows, write each like to a random row, and add the rows up when someone reads.
- **Live updates:** push batched count changes to viewers over WebSockets or server-sent events, not one message per like.
- **Approximate counts:** displayed counts can lag by seconds. For unique counts, such as distinct viewers, a probabilistic structure called **HyperLogLog** answers in fixed memory. Redis's documentation says its version uses up to 12 kilobytes (KB) per counter and gives a standard error of 0.81%.

The product question hiding here is which numbers must be exact. A like count can be a few seconds stale and nobody minds. A count of paid votes, or anything that decides money, cannot be approximate at all.

## Search over a social graph {#search-over-a-social-graph}

Facebook's paper on its graph store (TAO), presented in 2013, models the social graph as **objects**, such as people and pages, and **associations** between them, such as friendships. TAO keeps MySQL for persistent storage and puts its own graph-aware cache in front. The paper says it favours availability and efficiency over strong consistency, and can sustain a billion reads per second.

Search needs a different structure. Facebook's Unicorn system, described in the Proceedings of the Very Large Data Bases (VLDB) Endowment in 2013, is an **inverted index over edges**. Each term names an edge type and a node, such as `friend:5` for the friends of user 5. The term maps to a sorted list of matching IDs, which the paper calls a posting list. A query is a set operation on those lists. The paper's own example finds the female friends of a user by intersecting the lists for `friend:5` and `gender:1`. Unicorn splits its index by result ID rather than by term, so most set operations run on each index server before results are merged and ranked. "Friends of Alice who live in London" works the same way: intersect `friend:alice` with `lives_in:london`.

The trap is the very popular node. A celebrity's friend list is huge, and a query that starts there touches a lot of every shard. Bound those queries, by limiting how many results each server returns, before they bound you.

## Swipe and match (reference design) {#swipe-and-match}

A dating app pre-computes a stack of candidates for each person from location and preferences, and filters out anyone already swiped. Swipes arrive at a very high write rate, so the design stores each one as (swiper, target, direction) in a store partitioned by swiper. On a right swipe, it looks up whether the target already swiped right on the swiper. That is one key lookup. If the answer is yes, it creates the match once, atomically, and notifies both people. A ranking model decides who appears next, balancing relevance, freshness and a fair share of exposure.

The failure to design against is two people swiping right on each other in the same instant. Each request checks for the other's swipe, and each may see it, so both may try to create the match. Storing the match under a key built from the pair, so the second attempt finds the first, makes the outcome one match however the timing falls.

## Photo storage that lasts {#photo-storage-that-lasts}

Keep **metadata**, such as who uploaded a photo, when, where and in which album, in a database. Keep the image bytes, the **blobs**, in an object store with a content delivery network (CDN) in front for popular content. Then tier storage by how often each photo is read.

Facebook published two systems that show the idea. Haystack, presented at the Operating Systems Design and Implementation (OSDI) conference in 2010, packs many photos into large files and keeps all the metadata needed to find one in memory. The paper says that design needs "at most one disk operation per read". The f4 paper, presented at OSDI in 2014, describes Haystack as the hot storage system. f4 is warm storage for binary large object (BLOB) data that is read far less often. Content moves to f4 once its request and delete rates have cooled. The paper reports that f4 stores over 65 petabytes (PB) of logical data. Using erasure codes instead of full copies, it cuts the effective replication factor from Haystack's 3.6 to either 2.8 or 2.1.

The principle is to keep hot data fast and warm data cheap, and to keep a slow fetch from the warm tier correct. The [storage and sync](./storage-and-sync.md) lesson explains the erasure coding itself.

## Video upload and processing {#video-upload-and-processing}

Clients upload straight to object storage through signed, resumable upload links, so the bytes never pass through your application servers. The [real-time systems](./real-time-systems.md) lesson covers those links. The finished upload starts a workflow, a directed graph of jobs. Jobs transcode the video into a ladder of resolutions and bitrates. They package it for adaptive streaming formats such as HTTP Live Streaming (HLS) and Dynamic Adaptive Streaming over HTTP (DASH), make thumbnails, and run moderation and feature extraction. Last, the system writes the metadata, warms the CDN and adds the video to recommendation pools.

Speed comes from parallel work. Split the video into short segments and transcode each segment on a different worker, and do the most-watched formats first. The cost is orchestration: a workflow engine to track hundreds of small jobs, retry the ones that fail and stitch the results together.

## Live streaming at peak concurrency {#live-streaming-at-peak-concurrency}

The video path runs from the broadcaster's encoder to ingest, transcoding, packaging and an origin server, and then out through one or more CDNs. With HLS, players fetch a playlist and then short media segments over ordinary HTTP, so the CDNs can absorb most of the load. In this lesson's judgment, the hard part of a big live event is often everything around the video. Login, home-page APIs, ads and the counter of live viewers all spike together when the big moment arrives.

Reactive autoscaling tends to react after a sudden surge has already hit, so for a known event this lesson's advice is to scale up beforehand. Load-test at the target number of viewers, and plan **graceful degradation**: a written list of features to switch off under load, in order, so the video keeps playing while the extras go dark.

## Delivery routing in one paragraph {#delivery-routing-in-one-paragraph}

Next-day delivery is a vehicle routing problem: plan the stops for many vans under time windows, van capacity, driver hours and traffic. It is a hard optimisation problem with no known fast exact method for large cases, so real systems use heuristics and solvers. [Location and geo services](./location-and-geo-services.md) works a small example.

## Worked example: a viral post, a match and a photo archive

*The traffic, users and archive sizes are invented, except the f4 figures, which are the paper's. Every result is script output from the files in `system-design/code/` named in "Under the hood", which assert them.*

**Counters:** 50,000 likes arrive in one second. With one counter, the busiest row takes all 50,000 writes. With 16 shards and each like sent to a random shard, the busiest row takes 3,195. Reads add the 16 shards and still get exactly 50,000. A user who taps three times is counted once.

**Unique counts:** a HyperLogLog with 16,384 registers counts 100,000 distinct items as 99,583, an error of 0.42%. The script's formula for the expected error, 1.04 divided by the square root of 16,384, gives 1.04 ÷ 128 ≈ 0.81%, the figure Redis quotes. Two overlapping sets, 0 to 99,999 and 50,000 to 149,999, merge to an estimate of 150,032 against a true 150,000.

**Graph search:** "friends of Alice who live in London" intersects two lists and returns Bob and Dev. "Friends of Alice who live in Berlin" returns nothing.

**Match:** Ana swipes right on Ben, and nothing happens. Ben swipes right on Ana, and a match is created. Ben's repeated swipe reports the match again and stores no second one.

**Photos:** take the f4 paper's figures at face value, 65 PB of logical warm data and a replication factor falling from 3.6 to 2.1. The physical storage falls from 65 × 3.6 = 234 PB to 65 × 2.1 = 136.5 PB, a saving of 97.5 PB. The paper's own accounting is lower. It says f4 would save over 87 PB at 2.1, because f4 does not reclaim the space of deleted photos, which it measured at 6.8%. It reports saving over 53 PB with 2.1 only partly deployed. Now an invented archive: 100 PB of photos, 10% hot at 3.6 and 90% warm at 2.1. Tiered, it takes 10 × 3.6 + 90 × 2.1 = 36 + 189 = 225 PB. Without tiers, at 3.6 throughout, it takes 360 PB. That is 135 PB less, or 37.5%.

**Video:** assume a 10-minute video split into 60 segments of 10 seconds, in 5 renditions, with each segment taking 4 seconds to transcode. That is 300 jobs. One worker needs 300 × 4 = 1,200 seconds. One worker per rendition, each doing the whole video, needs 60 × 4 = 240 seconds. Thirty workers on segments need 300 ÷ 30 × 4 = 40 seconds.

## The tradeoffs, with their costs

- **Exact against approximate counts:** exact counts cost a hot row or a slow sum. Approximate counts cost a small, known error.
- **Push against pull for counts:** pushing batches makes counts feel live, and you pay with open connections to every viewer.
- **Full copies against erasure codes:** full copies give fast reads and simple repair, and you pay with more storage. Codes save storage, and you pay with slower repair and more work on a degraded read.
- **Parallel jobs against simple jobs:** splitting a video finishes faster, and you pay with a workflow engine and more failure cases.
- **Scaling up early against autoscaling:** early capacity costs money before the event, and it buys you protection from the surge.
- **More features against survival:** every live feature is a thing that can fail under load. Decide in advance what goes first.

## Under the hood

Seven files in `system-design/code/` model the ideas on small data. `sharded_counter.py` spreads 50,000 likes over 16 shards and dedupes double taps. `hyperloglog.py` is a small HyperLogLog. `graph_search.py` answers a query with inverted indexes and set intersection. `match.py` detects a mutual swipe with one lookup. `photo_tiers.py` compares storage with and without tiers. `video_dag.py` compares serial, per-rendition and per-segment transcoding. `vrp.py` improves a delivery tour with a heuristic. Two more, `funnel.py` and `ann_search.py`, belong to the [ML lesson](./ml-system-design.md).

The HyperLogLog trick is in its count. Each register remembers the longest run of leading zero bits among the hashes that landed in it. A long run hints that many distinct items passed through.

```python
def count(self):
    alpha = 0.7213 / (1 + 1.079 / M)
    est = alpha * M * M / sum(2.0 ** -r for r in self.reg)
    zeros = self.reg.count(0)
    if est <= 2.5 * M and zeros:
        est = M * math.log(M / zeros)           # small-range correction
    return est
```

Merging two counters takes the larger value in each register, which is why HyperLogLog counts can be combined across servers without double counting the overlap.

## Where it goes wrong

- **Hot counter:** one row takes every write for a viral post and starts timing out.
- **Double counting:** retries or double taps are counted twice because nothing records who already liked.
- **Duplicate matches:** two simultaneous swipes create two matches.
- **Graph explosion:** a celebrity's friend list makes one query touch too much of every shard.
- **Cold tier surprise:** old photos load slowly, or cost more to fetch than anyone budgeted.
- **Transcoding backlog:** a queue of uploads delays publishing, and creators notice first.
- **Collateral failure:** login and home-page APIs fail before the video does.

## What to do next

- [ ] List the numbers your product shows, and mark each one exact, approximate or allowed to lag, with how stale it may be.
- [ ] Ask whether hot counters are sharded and whether every write is deduplicated by a unique key.
- [ ] Ask how a match, a booking or any other pairing is made to happen exactly once.
- [ ] Ask what bounds a graph query that starts from a very popular node.
- [ ] Ask for measured read rates by photo age before anyone picks storage tiers.
- [ ] For video, ask how long the transcoding queue can grow before publishing is late, and who is alerted.
- [ ] Before a big live event, ask for the scale-up plan, the load test result and the ordered list of features to switch off.

## Related lessons

- [ML system design](./ml-system-design.md) covers recommendation and ranking.
- [Web-scale services](./web-scale-services.md) covers the news feed and fan-out.
- [Real-time systems](./real-time-systems.md) covers video streaming, upload links and chat.
- [Storage and sync](./storage-and-sync.md) covers object storage and erasure coding.
- [Core building blocks](./core-building-blocks.md) covers consistent hashing and rate limiting.
- [Data and the data model](../technical-product-sense/data-and-the-data-model.md) covers where the truth lives, from the product side.
- [Latency, scale and performance](../technical-product-sense/latency-scale-performance.md) covers hot spots and caching from the product side.

## Sources

- Nathan Bronson et al., [*TAO: Facebook's Distributed Data Store for the Social Graph*](https://www.usenix.org/system/files/conference/atc13/atc13-bronson.pdf), Annual Technical Conference (ATC) 2013, as of 2026-12-21: objects and associations; MySQL for persistent storage behind a graph-aware cache; favours availability and per-machine efficiency over strong consistency; "a billion reads per second".
- Michael Curtiss et al., [*Unicorn: A System for Searching the Social Graph*](https://www.vldb.org/pvldb/vol6/p1150-curtiss.pdf), Proceedings of the VLDB Endowment, volume 6, number 11, 2013, as of 2026-12-21: posting lists keyed by terms of the form edge-type:id, the `friend:5` and `gender:1` intersection, and sharding by result ID.
- Doug Beaver, Sanjeev Kumar, Harry C. Li, Jason Sobel and Peter Vajgel, [*Finding a Needle in Haystack: Facebook's Photo Storage*](https://www.usenix.org/legacy/event/osdi10/tech/full_papers/Beaver.pdf), OSDI 2010, as of 2026-12-21: all metadata in main memory, and "at most one disk operation per read".
- Subramanian Muralidhar et al., [*f4: Facebook's Warm BLOB Storage System*](https://www.usenix.org/system/files/conference/osdi14/osdi14-paper-muralidhar.pdf), OSDI 2014, as of 2026-12-21: Haystack as the hot storage system; over 65 PB of logical data stored in f4 (paraphrased from the abstract); effective replication factor reduced "from 3.6 to either 2.8 or 2.1"; Haystack's "effective-replication-factor of 3 * 1.2 = 3.6" from triple replication and RAID-6 (section 4, hot storage with Haystack); deleted data at 6.8% of f4's space; savings of over 39 PB at 2.8, a projected over 87 PB at 2.1, and over 53 PB with 2.1 partly deployed.
- Redis, [*HyperLogLog*](https://redis.io/docs/latest/develop/data-types/probabilistic/hyperloglogs/), as of 2026-12-21: "uses up to 12 KB of memory and provides a standard error rate of 0.81%".
- R. Pantos and W. May, [*HTTP Live Streaming*](https://www.rfc-editor.org/rfc/rfc8216), RFC 8216, August 2017, as of 2026-12-21: playlists that point to media segments delivered over HTTP.
- The opening is an illustration, not a real event. The traffic, users, archive split and video sizes are invented, and the advice on live events is this lesson's judgment. The worked example's results are script output from `system-design/code/sharded_counter.py`, `hyperloglog.py`, `graph_search.py`, `match.py`, `photo_tiers.py` and `video_dag.py`.
