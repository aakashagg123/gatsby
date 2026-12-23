# Recap & real-world examples

*Part of [System design for the technical PM](./README.md)*

*Last reviewed: 2026-10 · Volatility: stable*

<!-- voice: human -->

A team brings you a design for something new, say a booking feature with live availability, reminders and a leaderboard for hosts. It looks unfamiliar on the slide. Most of it isn't. The booking is the hotel design, the reminders are the notification design, the leaderboard is a Redis sorted set, and the live availability is a question about which reads may be stale. If you can see that in the first five minutes, you can spend the meeting on the two parts that really are new.

That is what this recap is for. It covers 15 lessons, a question bank of 53 questions and 38 distinct designs, and the same few ideas keep coming back across them. Below you'll find some real outages and papers that show those ideas at work, one line per lesson, every design at a glance, the patterns that repeat, and a self-test. The answers link back to the lessons, so treat a wrong answer as a pointer to what to reread.

## Real-world examples

These cases come from the operators' own write-ups and from the papers cited in the lessons. Each one shows an idea from the track happening to someone else first.

**A policy change that reached every region in seconds (Google Cloud, 12 June 2025).** A policy change with "unintended blank fields" was written into the regional tables that Service Control reads, and because quota management is global, Google's report says it "was replicated globally within seconds". The code path it triggered had been added on 29 May without a feature flag and "was never exercised" during that rollout. Every region crash-looped. Then, in us-central1, restarting tasks without "randomized exponential backoff" created a herd effect on the infrastructure Service Control depends on. *What it teaches:* data and configuration are changes, and they need stages, flags and kill switches like code. Retries and restarts need backoff with jitter ([Reliability and operations](./reliability-and-operations.md)).

**A file that doubled in size (Cloudflare, 18 November 2025).** A permissions change in a database made a query return duplicate rows, and the Bot Management feature file built from it "doubled in size". The software that reads the file has a limit of 200 features, and the larger file broke it, so the proxy code panicked. *What it teaches:* a limit nobody tested is a failure waiting for its input, and generated configuration deserves the same care as user input ([Reliability and operations](./reliability-and-operations.md)).

**An empty DNS record (AWS, 19 and 20 October 2025).** Amazon Web Services (AWS) traced the disruption in its Northern Virginia region to "a latent race condition" in the automation that manages DynamoDB's Domain Name System (DNS) records. It left the regional endpoint with an empty record, and the disruption ran from 11:48 PM Pacific Daylight Time (PDT) on 19 October to 2:20 PM PDT on 20 October. *What it teaches:* automation that changes shared infrastructure can fail in ways no single person would, so it needs the same guardrails as a human operator ([Reliability and operations](./reliability-and-operations.md)).

**The shopping cart that must never forget (Amazon's Dynamo paper, 2007).** Amazon needed "Add to Cart" never to be forgotten or rejected, so Dynamo accepts writes during failures and merges divergent carts later. The paper names the cost too: "deleted items can resurface". *What it teaches:* availability and consistency are chosen per operation, and the choice has a visible cost to users ([Core building blocks](./core-building-blocks.md)).

**Warm photos, stored more cheaply (Facebook's f4 paper, 2014).** f4 is warm storage for binary large object (BLOB) data, such as photos, that is read far less often. By using erasure codes instead of full copies, it cut the effective replication factor of that warm data from Haystack's 3.6 to 2.8 or 2.1, on over 65 petabytes (PB) of logical data. *What it teaches:* tiering by how often data is read is one of the biggest cost levers in storage, as long as the slow tier stays correct ([Social and media systems](./social-and-media-systems.md), [Storage and sync](./storage-and-sync.md)).

## Module recap

| Lesson | The one idea | The question it makes you ask |
| --- | --- | --- |
| [Foundations & framework](./foundations-and-framework.md) | Put a number on the load before you draw boxes | At what load does the next scaling step become necessary? |
| [Numbers, formulas and papers](./numbers-and-formulas.md) | Promises are arithmetic: 99.99% of a 30-day month is 4.32 minutes | Can our slowest rollback fit inside the downtime we promise? |
| [Traffic, caching, APIs and storage choice](./traffic-caching-apis-and-storage-choice.md) | Each layer hides load from the one behind it | What does the database do when the cache is empty? |
| [Core building blocks](./core-building-blocks.md) | Four small parts sit inside almost every system | What does each one do when a server, a clock or a client misbehaves? |
| [Distributed data and consistency](./distributed-data-and-consistency.md) | Consistency is a promise you choose per feature | What does a user see right after their own write? |
| [Web-scale services](./web-scale-services.md) | Product decisions hide in engineering details | Which redirect code, which per-user cap, which celebrity threshold, and who chose them? |
| [Real-time systems](./real-time-systems.md) | Size for open connections and for retries, not only requests | How does the server know a resent message is a repeat? |
| [Storage & sync](./storage-and-sync.md) | Keep the facts about data apart from the bytes | How many bytes do we upload when a user inserts one line at the top? |
| [Location & geo services](./location-and-geo-services.md) | Turn "near each other on a map" into "near each other in a list" | What radius does the index cover without missing results? |
| [Data infrastructure](./data-infrastructure.md) | At-least-once delivery is safe only with effects that can repeat | Where can each event be lost, and where can it be counted twice? |
| [Transactional & financial systems](./transactional-and-financial.md) | When a bug costs money, accept slower answers for correct ones | What happens if this operation runs twice? |
| [ML system design](./ml-system-design.md) | The metric you pick becomes the product | Which number proves the new model is better for users? |
| [GenAI and agent platforms](./genai-and-agent-platforms.md) | Memory, not the weights alone, decides how many users fit | How many long conversations fit on one accelerator? |
| [Social and media systems](./social-and-media-systems.md) | Spread a hot spot, then combine the results when someone looks | Which numbers we show must be exact, and which may lag? |
| [Reliability and operations](./reliability-and-operations.md) | Big outages tend to be a small change plus a missing safeguard | How does a configuration change reach production? |
| [Question bank](./question-bank.md) | Familiar is not the same as known | Could I answer this aloud, without notes, in five minutes? |

## The designs at a glance

Every design in the track, in lesson order. The scale column holds each lesson's own assumptions, which are invented for teaching unless the row names a paper or a chapter. Use them to picture the size, not as facts about any company.

| # | Design | Lesson | Assumed scale | Core tradeoff | Key mechanism |
|---|---|---|---|---|---|
| 1 | Rate limiter | [Core building blocks](./core-building-blocks.md) | 5 tokens a second, a bucket of 10 (worked example) | Protecting shared capacity against letting bursts through | Token bucket or sliding-window counter, counted atomically in a shared store |
| 2 | Consistent hashing | [Core building blocks](./core-building-blocks.md) | 10 servers growing to 11, 20,000 keys (worked example) | Even spread against a bigger ring map | Hash ring with virtual nodes, so about 1/(n + 1) of keys move |
| 3 | Distributed key-value store | [Core building blocks](./core-building-blocks.md) | N = 3 copies | Fresh reads against latency and availability, chosen per operation | Quorums, where W + R > N gives overlap but not linearizability, plus vector clocks and Merkle trees |
| 4 | Unique ID generator | [Core building blocks](./core-building-blocks.md) | 4,096 IDs per millisecond per machine (Snowflake layout) | 64-bit compactness against a dependence on clocks and machine IDs | Snowflake (time, machine, sequence), or UUIDv7 at 128 bits |
| 5 | URL shortener | [Web-scale services](./web-scale-services.md) | 100 million new links a day, 10 redirects per link (the chapter's assumptions) | A cacheable 301 against a 302 that counts every click | Base62 of a unique ID, a cache in front of the store |
| 6 | Web crawler | [Web-scale services](./web-scale-services.md) | 1 billion pages a month (the chapter's figure) | Politeness against freshness | URL frontier with priority and per-host queues, robots.txt, a "URL seen?" check |
| 7 | Notification system | [Web-scale services](./web-scale-services.md) | 16 million messages a day | A fast channel against being held up by a slow one | A queue and workers per channel, per-user caps, backoff, a dead-letter queue, idempotency keys |
| 8 | News feed | [Web-scale services](./web-scale-services.md) | 100 million accounts, 10 million daily readers | Fan-out on write against fan-out on read | Push for most accounts, pull for accounts above a follower threshold |
| 9 | Chat system | [Real-time systems](./real-time-systems.md) | 50 million daily active users | Instant push against stateful servers | WebSocket, history keyed by time-ordered IDs, client message IDs |
| 10 | Search autocomplete | [Real-time systems](./real-time-systems.md) | About 3,470 requests a second on average, 48,000 at peak | Fresh suggestions against latency and memory | Trie with stored top-five lists, weekly rebuild, browser debounce, caching and cancel |
| 11 | Video platform | [Real-time systems](./real-time-systems.md) | 500,000 uploads and 200 million views a day | Quality against bandwidth and cost | Direct uploads with pre-signed URLs, a transcoding task graph, adaptive bitrate, a CDN for popular videos |
| 12 | Drive-like sync service | [Storage & sync](./storage-and-sync.md) | 50 million users, 10 GB free each | Upload speed against client work and privacy | Blocks named by hash, a pending flag, long polling, tiering |
| 13 | S3-like object store | [Storage & sync](./storage-and-sync.md) | 100 PB | Durability against storage cost | Metadata apart from bytes, small objects appended to large files, 8+4 erasure coding |
| 14 | Proximity service | [Location & geo services](./location-and-geo-services.md) | 200 million businesses, 100 million daily users | Query speed against index complexity | Geohash prefix search over nine cells, a cache keyed by cell |
| 15 | Nearby friends | [Location & geo services](./location-and-geo-services.md) | 10 million sharing, about 333,333 updates a second | Live accuracy against resource cost | WebSocket, a Redis pub/sub channel per user, a last-location cache |
| 16 | Maps-like service | [Location & geo services](./location-and-geo-services.md) | Global coverage | Fresh tiles against cheap serving | Pre-drawn zoom/x/y tiles on a CDN, contraction hierarchies, arrival times from live speeds |
| 17 | Delivery routing | [Location & geo services](./location-and-geo-services.md) | 40 stops (script) | Plan quality against compute time | A quick tour improved by 2-opt passes, 116.0 km to 103.0 km |
| 18 | Message queue | [Data infrastructure](./data-infrastructure.md) | Millions of messages a second | Durability against latency | Partitioned append-only log, in-sync replicas, `acks`, consumer groups |
| 19 | Metrics monitoring | [Data infrastructure](./data-infrastructure.md) | 10 million metrics, 1 million points a second | Resolution against storage cost | A Kafka buffer, downsampling, delta-of-delta and XOR compression |
| 20 | Ad click aggregation | [Data infrastructure](./data-infrastructure.md) | 1 billion clicks a day | Accurate bills against fresh dashboards | One streaming pipeline replayed when logic changes, event time and watermarks, keyed writes |
| 21 | Email service | [Data infrastructure](./data-infrastructure.md) | 100,000 emails a second | Reaching the inbox against sending fast | Queues between stages, one partition per user, SPF, DKIM and DMARC, warm-up |
| 22 | Hotel reservation | [Transactional & financial](./transactional-and-financial.md) | About 3 bookings a second | Simplicity against contention | Inventory rows per room type and night, a constraint or conditional update, `reservation_id` |
| 23 | Gaming leaderboard | [Transactional & financial](./transactional-and-financial.md) | 25 million registered, 5 million daily players | Memory against scale | Redis sorted set: `ZINCRBY`, `ZREVRANK`, `ZRANGE ... REV` |
| 24 | Payment system | [Transactional & financial](./transactional-and-financial.md) | Millions of payments a day | Safety against speed | The payment service provider's form, a double-entry ledger, idempotency keys, nightly reconciliation |
| 25 | Digital wallet | [Transactional & financial](./transactional-and-financial.md) | 1 million transfers a second at peak | Consistency against throughput | Event sourcing, CQRS, Raft groups |
| 26 | Stock exchange | [Transactional & financial](./transactional-and-financial.md) | 1 billion orders a day, bursts of 100,000 a second | Latency against distribution | Single-server matching, a sequencer, shared memory, UDP multicast |
| 27 | Short-video recommender | [ML system design](./ml-system-design.md) | Millions of items | Retrieval recall against cost | Retrieval, ranking and re-ranking funnel |
| 28 | Ads click prediction | [ML system design](./ml-system-design.md) | Four ads (worked example) | Ranking against calibration | Bid times pCTR, calibration checks, features first |
| 29 | Product search and classification | [ML system design](./ml-system-design.md) | Not sized | Automation against human review | Lexical plus embedding retrieval, learning to rank, a confidence line |
| 30 | Reverse image search | [ML system design](./ml-system-design.md) | 100 billion images | Recall against memory and speed | Approximate nearest-neighbour index; 51.2 TB of raw vectors, 3.2 TB of codes |
| 31 | LLM chat service | [GenAI and agent platforms](./genai-and-agent-platforms.md) | One 80 GiB accelerator (worked example) | Concurrency against context length | KV cache sizing, continuous batching, paged memory, optional prefill and decode split |
| 32 | Agent platform | [GenAI and agent platforms](./genai-and-agent-platforms.md) | Five tool calls (worked example) | Autonomy against approval | Checkpoints, a tool gateway, sandboxes, budgets, a kill switch |
| 33 | Likes | [Social and media systems](./social-and-media-systems.md) | 50,000 likes in one second | Exact against approximate counts | A unique (user, post) key, sharded counters, HyperLogLog |
| 34 | Social graph search | [Social and media systems](./social-and-media-systems.md) | Not sized; for context, Facebook's TAO paper (2013) reports that TAO can sustain a billion reads a second | Rich queries against the cost of a very popular node | Inverted index over edges, set intersection |
| 35 | Swipe and match | [Social and media systems](./social-and-media-systems.md) | Not sized | High write rate against exactly one match | Swipes partitioned by swiper, one lookup, a match keyed by the pair |
| 36 | Photo storage | [Social and media systems](./social-and-media-systems.md) | Over 65 PB of logical warm data (f4 paper) | Fast hot reads against cheap warm storage | Haystack as the hot tier, f4's erasure-coded warm tier |
| 37 | Video upload and processing | [Social and media systems](./social-and-media-systems.md) | A 10-minute video, 300 jobs | Speed against orchestration | Segment-parallel transcoding in a workflow |
| 38 | Live streaming | [Social and media systems](./social-and-media-systems.md) | Peak concurrency at a known event | The video against everything around it | CDNs, scaling up beforehand, graceful degradation |

## Patterns that keep coming back

**Keep the facts apart from the bytes.** The Drive-like service keeps file versions and block lists in a relational database and the blocks in object storage. The S3-like store keeps its catalogue in a sharded relational database and the objects on data nodes. The email design keeps message metadata in a wide-column store, attachments in a blob store and search in a separate index. Photo storage keeps metadata in a database and the image bytes in an object store. They need different promises, and losing each hurts in a different way: lose the bytes and users can't open files, lose the metadata and nothing knows where the bytes are.

**Append, don't overwrite.** Kafka partitions are append-only logs. The S3-like store appends small objects into large files. Log-structured stores write a commit log and immutable sorted files. The wallet appends events instead of changing balances, and the exchange logs every order, cancel and trade. Appending turns scattered writes into one stream and keeps history, and you pay later with compaction, replay time or snapshots.

**Make every write safe to repeat.** The hotel stores a client-made `reservation_id` under a unique constraint. The payment system sends `payment_order_id` to the provider as its idempotency key. The chat client sends its own message ID, the ad pipeline writes results under (ad, window start), notifications carry an idempotency key, webhook handlers record event IDs, and an agent checkpoints each committed step. The key has to exist before the first attempt and be saved with the effect, or the retry still charges twice.

**Hash the key to pick the machine.** The key-value store places keys on a ring with virtual nodes. Nearby friends spreads its Redis channels with consistent hashing. The crawler assigns each host to one machine by a hash of its name, which also keeps that host's politeness rules in one place. A leaderboard split by player hash spreads writes evenly, and then every rank query has to ask all the servers.

**Keep history where someone will audit it.** The wallet and the exchange keep event logs, the payment system keeps a double-entry ledger, and the ad pipeline keeps raw events so it can replay them when the counting logic changes. Regulators and auditors expect complete records of money movements. Event sourcing is one way to keep them, and an ordinary ledger table with an audit log is another.

**Fan out once, deliver many times.** Nearby friends uses a pub/sub channel per user. The feed copies post IDs into followers' caches, except for the biggest accounts. The metrics pipeline feeds both the database writers and the alert evaluator from one Kafka topic. The exchange sends market data by UDP multicast, and the chat design copies a group message into each member's inbox, which is why it caps group size.

**Tier by temperature.** The Drive-like service moves files to cheaper storage after 30 days without access and to cold storage after 90. The metrics design keeps 10-second points for a week and coarser averages after that. Facebook moved warm photos from Haystack to f4. Tiering pays only when cold data stays cold, because retrieval fees and slow first reads come back to bite.

**Turn two dimensions into one.** Geohash turns a location into a string, so a prefix search on an ordinary index finds a cell. Map tiles use zoom/x/y addresses, a quadtree where a tile's parent and children follow by arithmetic. Either way, the search looks at the target cell and its neighbours, because two points 50 metres apart can sit on either side of a boundary.

**Hold a connection open only when the server must speak first.** Chat and nearby friends keep a WebSocket open because the server pushes the moment something happens. The Drive-like service uses long polling, because change events are rare and plain HTTP passes most proxies. Autocomplete does the opposite on purpose: short requests that the browser debounces, caches and cancels, answered from a trie in memory. Video players fetch ordinary HTTP segments.

**"Exactly once" is built, not delivered.** Kafka's design documentation for version 4.4, as of December 2026, says its transactions give exactly-once delivery when you read from Kafka topics and write back to Kafka topics, and that other systems generally need to cooperate. Outside it, you get at-least-once delivery plus effects that can repeat safely, as in the 80-against-60 crash example. Removing duplicates has its own trap: a Bloom filter that removes repeat clicks throws away a real click on every false positive, so the bill comes out low.

**Stage every change, data included.** None of these three changes went out in stages. Cloudflare's 2019 firewall rule went global in seconds, the 2025 Google Cloud policy data was replicated globally within seconds, and the 2025 Cloudflare feature file, rebuilt every five minutes, was published to the whole network. In the reliability lesson's worked example, a staged rollout caught a bad version at its first stage, with only 1% of traffic exposed.

## The through-line

Every design in the track starts from the same few questions: how many requests a second, how much data a year, how fast, how fresh and what happens when it runs twice. The answers decide the architecture far more than any favourite tool, which is why a hotel booking at 3 a second sits happily on one ordinary database and an exchange runs its matching on one server on purpose. Then the design chooses, per operation, between correctness and throughput: payments, wallets, exchanges and bookings accept slower answers for correct ones, while metrics, feeds and crawlers accept stale or approximate data for speed. What separates a design that survives from one that doesn't is mostly the plumbing around that choice. Keys that make retries safe, metadata that's backed up, changes that roll out in stages and recovery tools that don't depend on the thing that failed.

> **Walk-away question:** *"For the system in front of me, can I state the peak load, say which operations must be correct and which may be stale, show what happens when each write runs twice, and explain how a bad change, code or data, would be stopped before it reaches everyone?"*

## Test yourself

1. **Adding an 11th server to 10 moves 91% of keys with hash mod N. How many move on a ring with 100 virtual nodes per server?**
   <details><summary>Answer</summary>About 9.7%, close to the ideal 1/11, which is 9.1%. Virtual nodes also even out the load: the busiest server held 1.08 times the average, against 2.69 times with one point per server. (<a href="./core-building-blocks.md">Core building blocks</a>)</details>
2. **A token bucket has a rate of 5 per second and a capacity of 10. What do 20 simultaneous requests get?**
   <details><summary>Answer</summary>10 are allowed and 10 are refused. The bucket holds 10 tokens, and refills are too slow to help within the same instant. (<a href="./core-building-blocks.md">Core building blocks</a>)</details>
3. **Why can a fixed-window rate limiter allow twice the limit?**
   <details><summary>Answer</summary>Requests just before and just after a window boundary count in different windows. In the example, 200 requests in a burst were all allowed, against 101 for a sliding-window counter. (<a href="./core-building-blocks.md">Core building blocks</a>)</details>
4. **With 3 replicas, which of W = 1 R = 1, W = 2 R = 2 and W = 3 R = 1 make every read set overlap every write set, and what does that overlap not promise?**
   <details><summary>Answer</summary>W = 2 R = 2 and W = 3 R = 1, because both satisfy R + W > N, so a read reaches at least one copy with the latest completed write. W = 1 R = 1 does not. Overlap is not linearizability: concurrent writes can still conflict, and a sloppy quorum can leave the read and write sets with nothing in common. (<a href="./core-building-blocks.md">Core building blocks</a>)</details>
5. **What should a Snowflake-style ID generator do if its clock moves back?**
   <details><summary>Answer</summary>Refuse to issue IDs until time passes the last timestamp, as Twitter's code does with "Clock moved backwards. Refusing to generate id". Issuing IDs would risk duplicates. (<a href="./core-building-blocks.md">Core building blocks</a>)</details>
6. **A feed has 100 celebrity accounts with 5 million followers each. Why is pure fan-out on write a poor fit?**
   <details><summary>Answer</summary>In the lesson's invented example the daily totals are close: about 4.25 billion writes for pure push against about 3.25 billion operations for the hybrid. The bigger problem is the burst. One celebrity post means 5,000,000 feed writes at once, while under the hybrid no single post causes more than 50,000. (<a href="./web-scale-services.md">Web-scale services</a>)</details>
7. **1,000 requests arrive at the moment a hot cache key expires. How do you keep the database safe?**
   <details><summary>Answer</summary>Coalesce requests so one request refills the cache and the rest wait: 1 read instead of 1,000. Add jitter to expiry times so keys do not expire together. (<a href="./web-scale-services.md">Web-scale services</a>)</details>
8. **At 100 million new links a day, how long do 7 Base62 characters last?**
   <details><summary>Answer</summary>About 96.4 years. 62 to the 7th power is about 3.52 trillion codes, which is about 35,216 days at that rate. (<a href="./web-scale-services.md">Web-scale services</a>)</details>
9. **A message log delivers at least once, and a consumer crashes after processing a message but before committing its offset. What protects you?**
   <details><summary>Answer</summary>An idempotent consumer, with the IDs it has processed saved in the same transaction as the effect. Without it the example charged 80 instead of 60. (<a href="./data-infrastructure.md">Data infrastructure</a>)</details>
10. **A user retries a chat send because the ack was lost. How do you avoid a duplicate message?**
    <details><summary>Answer</summary>The client sends the same message ID, and the server returns the stored sequence number instead of storing the message again. (<a href="./real-time-systems.md">Real-time systems</a>)</details>
11. **A user edits one byte in the middle of a 400 KB file. How much does a block-based sync client upload?**
    <details><summary>Answer</summary>Only the changed block. In the script's demo, which uses 4 KB blocks rather than the design's 4 MB, that is one 4 KB block: the client hashes blocks and skips the 99 the server already has. (<a href="./storage-and-sync.md">Storage and sync</a>)</details>
12. **How does a grid index make nearby search fast?**
    <details><summary>Answer</summary>It maps each location to a cell and searches only the rider's cell and its neighbours. In the example, 190 of 50,000 drivers were examined and none was missed. (<a href="./location-and-geo-services.md">Location and geo services</a>)</details>
13. **A payment is retried. What stops the ledger from posting it twice, and what rule catches a malformed entry?**
    <details><summary>Answer</summary>An idempotent transaction ID, and the rule that debits and credits in a transaction sum to zero. (<a href="./transactional-and-financial.md">Transactional and financial systems</a>)</details>
14. **A 99.99% SLO allows how much downtime in a 30-day month, and what do two 99.9% services in series give?**
    <details><summary>Answer</summary>About 4.32 minutes. In series, two 99.9% services give about 99.8%, which allows about 86 minutes a month. (<a href="./numbers-and-formulas.md">Numbers and formulas</a>)</details>
15. **For 200 million daily users with 2 posts each, what write rate and yearly storage do you estimate?**
    <details><summary>Answer</summary>About 4,630 writes per second on average and about 43.8 TB a year for 300-byte posts. Reads, at 100 times writes, are about 463,000 per second. (<a href="./foundations-and-framework.md">Foundations and framework</a>)</details>
16. **Round robin and least connections are compared with every third request slow. What happens?**
    <details><summary>Answer</summary>Round robin sends all the slow requests to one server, which reached 17 open connections. Least connections peaked at 6. (<a href="./traffic-caching-apis-and-storage-choice.md">Traffic, caching, APIs and storage choice</a>)</details>
17. **A write-back cache flushes every 100 writes and crashes after write 457. What is lost?**
    <details><summary>Answer</summary>The 57 acknowledged writes since the last flush (401 to 457). A write-through cache would lose none, at the cost of slower writes. (<a href="./traffic-caching-apis-and-storage-choice.md">Traffic, caching, APIs and storage choice</a>)</details>
18. **Two new rows arrive while a user reads a feed. Why does offset paging repeat rows, and cursor paging not?**
    <details><summary>Answer</summary>An offset counts positions, so inserting rows at the front shifts every row down. A cursor asks for rows older than the last one seen, so it does not move. (<a href="./traffic-caching-apis-and-storage-choice.md">Traffic, caching, APIs and storage choice</a>)</details>
19. **A user changes a photo, refreshes half a second later and sees the old one. Name the broken promise and a fix.**
    <details><summary>Answer</summary>Read-your-writes. Read from the leader for a short window after the user's own write, longer than the lag you normally see. (<a href="./distributed-data-and-consistency.md">Distributed data and consistency</a>)</details>
20. **A trip saga reserves a flight and a hotel and then the card charge fails. What happens next?**
    <details><summary>Answer</summary>The saga compensates in reverse order: it cancels the hotel, then the flight. (<a href="./distributed-data-and-consistency.md">Distributed data and consistency</a>)</details>
21. **Why does a transactional outbox beat updating the database and then publishing an event?**
    <details><summary>Answer</summary>A crash between the two steps loses the event. With an outbox the event is stored in the same transaction, and a relay publishes it later. In the example, 9 of 10 events were published with a dual write and 10 of 10 with an outbox. (<a href="./distributed-data-and-consistency.md">Distributed data and consistency</a>)</details>
22. **Why can last-write-wins by wall-clock timestamp drop the newest write?**
    <details><summary>Answer</summary>Clocks drift. A server running 2 seconds fast stamps an earlier write later than a later write on a correct clock. Logical clocks order by cause and effect instead. (<a href="./distributed-data-and-consistency.md">Distributed data and consistency</a>)</details>
23. **A service handles 100 requests per second and is offered 90. A one-second blip makes every call fail, and clients retry three times. Why does it not recover?**
    <details><summary>Answer</summary>The retries raise the offered load to 360 per second, so the service stays overloaded. Jittered retries capped by a budget of 10% of the base load kept the peak at 96 per second. (<a href="./reliability-and-operations.md">Reliability and operations</a>)</details>
24. **What did the Cloudflare 2019 outage and the GitLab 2017 outage each lack?**
    <details><summary>Answer</summary>Cloudflare's rule-change procedure allowed a global push, so a regular expression with excessive backtracking went global in seconds. Its fixes include performance profiling of rules in the test suite and staged rollouts. GitLab's daily dump had been failing without anyone noticing, disk snapshots were not enabled for the database servers, and its post says "nobody was responsible for testing this procedure". (<a href="./reliability-and-operations.md">Reliability and operations</a>)</details>
25. **Why does a funnel retrieve 500 of 20,000 items before the heavy model runs, and what is the risk?**
    <details><summary>Answer</summary>It cut the cost from 2,000,000 units to 70,000, about 29 times less. The risk is that an item dropped at retrieval can never come back: the pool of 500 held only 17 of the heavy model's top 20. So measure the recall of the retrieval stage. (<a href="./ml-system-design.md">ML system design</a>)</details>
26. **A model's click probabilities are all three times too high. Does the ad order change, and does it matter?**
    <details><summary>Answer</summary>The order does not change, and it still matters: predicted clicks are three times actual clicks, and every impression is mispriced. Calibration matters as much as ranking when the score sets a price. (<a href="./ml-system-design.md">ML system design</a>)</details>
27. **What do you trade when you probe more buckets in an approximate nearest-neighbour index?**
    <details><summary>Answer</summary>Recall against work. In the example, probing 1, 4 and 16 of 64 buckets scanned 2%, 6% and 26% of the vectors and found 24%, 60% and 94% of the true top 10. (<a href="./ml-system-design.md">ML system design</a>)</details>
28. **Why does grouped-query attention let one accelerator serve more long conversations?**
    <details><summary>Answer</summary>It shrinks the KV cache per conversation. In the example, 16 conversations fit with 32 key-value heads and 68 with 8. (<a href="./genai-and-agent-platforms.md">GenAI and agent platforms</a>)</details>
29. **Why is continuous batching faster than static batching?**
    <details><summary>Answer</summary>A finished request leaves at once and a waiting one takes its slot, so the accelerator does not spend steps on requests that are already done. In the example, 1,887 steps against 2,890, about 1.53 times faster. (<a href="./genai-and-agent-platforms.md">GenAI and agent platforms</a>)</details>
30. **An agent crashes after its third of five tool calls. How do you avoid repeating paid calls?**
    <details><summary>Answer</summary>Checkpoint progress after each committed step and resume from it. In the example, five calls were made in total with no repeats. Also add budgets, per-tool permissions and a kill switch. (<a href="./genai-and-agent-platforms.md">GenAI and agent platforms</a>)</details>
31. **50,000 likes arrive in one second on a viral post. How do you avoid a hot row?**
    <details><summary>Answer</summary>Shard the counter and sum the shards on read. In the example, the busiest row fell from 50,000 writes to 3,195 with 16 shards. Deduplicate (user, post) pairs so double taps count once. (<a href="./social-and-media-systems.md">Social and media systems</a>)</details>
32. **How can you count unique viewers of a post in a few kilobytes?**
    <details><summary>Answer</summary>With a HyperLogLog. Redis's version uses up to 12 KB and has a standard error of 0.81%. In the example, 100,000 distinct items were counted with an error of 0.42%. (<a href="./social-and-media-systems.md">Social and media systems</a>)</details>
33. **Your team picks random UUIDv4 keys for a new table that is mostly read by time. What would you suggest, and what does it cost?**
    <details><summary>Answer</summary>Look at UUIDv7. RFC 9562, published in May 2024, puts a 48-bit millisecond timestamp first, so new keys sort roughly by creation time, and the RFC says time-ordered UUIDs give better database-index locality. In the example, all 999 neighbouring UUIDv7 pairs sorted in creation order, against 510 for UUIDv4. It still takes 128 bits, twice a 64-bit Snowflake ID. (<a href="./core-building-blocks.md">Core building blocks</a>)</details>
34. **Marketing plans a first big campaign from a new sending domain. What do you check before it goes?**
    <details><summary>Answer</summary>Google's sender guidelines, as of December 2026, ask everyone sending to Gmail accounts for SPF or DKIM, valid forward and reverse DNS records, Transport Layer Security (TLS) and a spam rate below 0.3%. Senders of more than 5,000 messages a day to Gmail accounts also need both SPF and DKIM, a DMARC record with the From domain aligned, and one-click unsubscribe in marketing and subscribed messages. A new address also needs a warm-up, and the lesson's judgment is to start at 50 to 100 messages a day to engaged recipients and grow over four to six weeks. (<a href="./data-infrastructure.md">Data infrastructure</a>)</details>
35. **A teammate says a quota-rule change is "only data" and needs no canary. Which 2025 outage answers that, and what else did it teach?**
    <details><summary>Answer</summary>Google Cloud, 12 June 2025. Policy data with blank fields replicated globally within seconds and hit a code path with no feature flag, so every region crash-looped. Then restarts without randomized exponential backoff created a herd effect in us-central1. Stage data like code, keep kill switches, and give restarts backoff with jitter. (<a href="./reliability-and-operations.md">Reliability and operations</a>)</details>
36. **Time to first token spikes on your LLM service whenever long prompts arrive, even for short chats. What design does DistServe propose, and what does it cost?**
    <details><summary>Answer</summary>Run prefill and decode on separate pools of accelerators, so a long prefill can't stall everyone's decode. The paper reports 7.4 times more requests, or a 12.6 times tighter SLO, against the systems it compared in 2024, while staying within its latency limits for over 90% of requests. You pay with two pools to size and a KV cache to move between them, so measure it on your own traffic first. (<a href="./genai-and-agent-platforms.md">GenAI and agent platforms</a>)</details>
37. **A user inserts one byte at the start of the same 400 KB file. What does a fixed-block client upload, and what fixes it?**
    <details><summary>Answer</summary>Every boundary moves, so every block changes. In the script's demo, with 4 KB blocks, it uploads all 101 blocks, more than the first upload. With content-defined chunking the demo file splits into 76 chunks, and the same insert re-sends only 1 of them. (<a href="./storage-and-sync.md">Storage and sync</a>)</details>
38. **Your team says its S3 upload links are "one-time links". Are they?**
    <details><summary>Answer</summary>No. Amazon S3's documentation says a pre-signed URL can be used multiple times until it expires, and anyone holding it can use it. If you need one upload per link, give each upload its own key, keep the expiry short and process only the first completed upload for that key. (<a href="./real-time-systems.md">Real-time systems</a>)</details>

For more practice, use the [question bank](./question-bank.md).

## What to do on Monday

- Pick the system you own and find its closest designs in the table above. Then read the "Where it goes wrong" list in each matching lesson and ask which of those failures your team has a plan for.
- Ask for the peak load, the storage a year and the downtime the target allows, each with its units.
- For every operation that moves money, stock or messages, ask what happens if it runs twice.
- Ask how a configuration or data change reaches production, and whether it is staged like code.

## The full track

1. [Foundations & framework](./foundations-and-framework.md): scaling, estimation, the four-step design process and a practice plan
2. [Numbers, formulas and papers](./numbers-and-formulas.md): latency, nines, estimation shortcuts and classic papers
3. [Traffic, caching, APIs and storage choice](./traffic-caching-apis-and-storage-choice.md): load balancers, caches, CDNs, stores and APIs
4. [Core building blocks](./core-building-blocks.md): rate limiting, consistent hashing, key-value stores, and unique IDs from Snowflake to UUIDv7
5. [Distributed data and consistency](./distributed-data-and-consistency.md): replication, consistency, consensus, sagas and clocks
6. [Web-scale services](./web-scale-services.md): URL shortener, web crawler, notification system, news feed
7. [Real-time systems](./real-time-systems.md): chat, search autocomplete, video platform
8. [Storage & sync](./storage-and-sync.md): a Drive-like sync service and an S3-like object store
9. [Location & geo services](./location-and-geo-services.md): proximity service, nearby friends, a maps-like service and delivery routing
10. [Data infrastructure](./data-infrastructure.md): message queue, metrics monitoring, ad click aggregation, email service
11. [Transactional & financial systems](./transactional-and-financial.md): hotel reservation, leaderboard, payments, digital wallet, stock exchange
12. [ML system design](./ml-system-design.md): recommendation funnels, ads click prediction, product search and reverse image search
13. [GenAI and agent platforms](./genai-and-agent-platforms.md): LLM serving, continuous batching, splitting prefill from decode, agent runtimes and safety
14. [Social and media systems](./social-and-media-systems.md): likes, graph search, matching, photo tiers, video and live streaming
15. [Reliability and operations](./reliability-and-operations.md): SLOs, resilience, safe change, recovery and eight incident case studies
16. [Question bank](./question-bank.md): 53 design questions mapped to the lessons

## Sources

- Each fact in this recap is taken from a lesson, and the lesson's Sources list gives its primary source and date. The cases, patterns and answers above rest on these pages, each opened again on 2026-12-23:
  - Google Cloud, [incident report for 12 June 2025](https://status.cloud.google.com/incidents/ow5i3PPK96RduMcb1SsW), as of 2026-12-23, as cited in [Reliability and operations](./reliability-and-operations.md).
  - Cloudflare, [*Cloudflare outage on November 18, 2025*](https://blog.cloudflare.com/18-november-2025-outage/), as of 2026-12-23, as cited in [Reliability and operations](./reliability-and-operations.md).
  - Amazon Web Services, [summary of the DynamoDB service disruption in the Northern Virginia region](https://aws.amazon.com/message/101925/), October 2025, as of 2026-12-23, as cited in [Reliability and operations](./reliability-and-operations.md).
  - Giuseppe DeCandia et al., [*Dynamo: Amazon's Highly Available Key-value Store*](https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf), SOSP 2007, as of 2026-12-23, as cited in [Core building blocks](./core-building-blocks.md).
  - Nathan Bronson et al., [*TAO: Facebook's Distributed Data Store for the Social Graph*](https://files.usenix.org/s3fs-public/cdn/atc13-bronson.pdf), USENIX ATC 2013, as of 2026-12-23: "TAO can sustain a billion reads per second on a changing data set of many petabytes", as cited in [Social and media systems](./social-and-media-systems.md).
  - Subramanian Muralidhar et al., [*f4: Facebook's Warm BLOB Storage System*](https://files.usenix.org/s3fs-public/cdn/osdi14-paper-muralidhar.pdf), OSDI 2014, as of 2026-12-23, as cited in [Social and media systems](./social-and-media-systems.md).
  - Cloudflare, [*Details of the Cloudflare outage on July 2, 2019*](https://blog.cloudflare.com/details-of-the-cloudflare-outage-on-july-2-2019/), as of 2026-12-23: the procedure "specifically allows it to be pushed globally", the change "went global in seconds", excessive backtracking, profiling of rules in the test suite and staged rollouts.
  - GitLab, [*Postmortem of database outage of January 31*](https://about.gitlab.com/blog/postmortem-of-database-outage-of-january-31/), as of 2026-12-23: the failing `pg_dump` backup, rejected failure emails, snapshots not enabled for the database servers, and "nobody was responsible for testing this procedure".
  - Apache Kafka 4.4, [design documentation](https://kafka.apache.org/44/design/design/), as of 2026-12-23: "At its heart a Kafka partition is a replicated log"; exactly-once delivery when reading, processing and writing on Kafka topics; other systems "generally" need to cooperate; at-least-once by default.
  - Apache Cassandra, ["Storage engine"](https://cassandra.apache.org/doc/latest/cassandra/architecture/storage-engine.html), as of 2026-12-23: an append-only commit log, and SSTables that are immutable.
  - Twitter, [Snowflake `IdWorker.scala`](https://raw.githubusercontent.com/twitter-archive/snowflake/snowflake-2010/src/main/scala/com/twitter/service/snowflake/IdWorker.scala), `snowflake-2010` branch, as of 2026-12-23: "Clock moved backwards.  Refusing to generate id".
  - Kyzer Davis, Brad Peabody and Paul Leach, [RFC 9562](https://www.rfc-editor.org/rfc/rfc9562.html), May 2024, as of 2026-12-23: the 48-bit Unix timestamp in milliseconds in UUIDv7, the poor database-index locality of UUIDs that are not time-ordered, and that it obsoletes RFC 4122.
  - Google, [*Email sender guidelines*](https://support.google.com/a/answer/81126), as of 2026-12-23: the requirements for all senders to Gmail accounts from 1 February 2024, and for senders of "more than 5,000 messages per day" (a heading says "5,000 or more"), including one-click unsubscribe for "Marketing messages and subscribed messages".
  - Redis, [*HyperLogLog*](https://redis.io/docs/latest/develop/data-types/probabilistic/hyperloglogs/), as of 2026-12-23: "uses up to 12 KB of memory and provides a standard error rate of 0.81%".
  - Amazon Web Services, [*Download and upload objects with presigned URLs*](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html), Amazon S3 User Guide, as of 2026-12-23: "You can use the presigned URL multiple times, up to the expiration date and time", and presigned URLs "are bearer tokens".
  - Yinmin Zhong et al., [*DistServe*](https://www.usenix.org/conference/osdi24/presentation/zhong-yinmin), OSDI 2024, as of 2026-12-23: prefill and decoding on different GPUs, and "7.4× more requests or 12.6× tighter SLO" within latency constraints for over 90% of requests.
- The reference designs are modelled on the topics of chapters in the *System Design Interview* books listed by ByteByteGo, as each lesson explains. The opened chapter pages name no author, so this track credits none. Martin Kleppmann's [*Designing Data-Intensive Applications*](https://dataintensive.net/) (O'Reilly) is background reading for the distributed-data lessons.
- The counts on this page are this track's own: 15 lessons plus the question bank, the 53 rows of the question bank, and 38 distinct designs. The lessons have 39 design sections, because the short delivery-routing section in Social and media systems repeats the design in Location and geo services, so it is counted once. The numbers in the questions are invented inputs or script output from `system-design/code/`, as each lesson labels them.
