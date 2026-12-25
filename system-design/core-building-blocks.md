# Core building blocks

*Part of [System design for the technical PM](./README.md)*

*Last reviewed: 2026-12 · Volatility: stable*

<!-- voice: human -->

Say your team runs a public API, and on a Thursday one customer ships a mobile release with a retry bug (an invented example). Their app now sends about forty times its normal traffic, the shared database slows, and every other customer's dashboard starts to spin. The postmortem turns up three more puzzles. When operations added two cache servers to absorb the load, the hit rate fell instead of rising. A few users saw their old balance after an update had succeeded. And order IDs from two servers came back out of time order in a report.

Each puzzle belongs to one of four small parts inside almost every system in this track. A **rate limiter** stops one client from using up capacity that everyone shares. **Consistent hashing** decides which server holds which key, so adding a server moves only a slice of the data. A **distributed key-value store** keeps copies on several machines, with settings that decide how fresh a read is. A **unique ID generator** hands out IDs on many machines without a central counter. By the end, "we rate-limit at 1,000 a minute" should sound like half an answer to you.

## Rate limiter

A rate limiter caps how many requests a client can send in a period of time. It sits in the request path and refuses requests over the limit, usually with the status `429 Too Many Requests`. Without one, a client with a bug, a retry storm or an attack can fill a service and take down everything behind it, as it did on Thursday.

### Where to put it

| Placement | What you get | What it costs |
|---|---|---|
| **Client** | No server load | Easy to bypass, and it can't count across clients |
| **Server** | Full control over the real request | Work on every request, shipped with each app deploy |
| **API gateway** | One policy, kept apart from the app | Another system to run, with less app context |

The gateway is a common home, because it sees every request before the application does. Amazon Web Services (AWS) documents that its API Gateway throttles with a token bucket, and that clients may get a `429` once they pass the rate and the burst. If you already run a gateway, this lesson's advice is to put the limit there rather than build a second layer.

### The algorithms

Five algorithms come up again and again. They differ in memory, in how exactly they count, and in whether they let a short burst through.

```mermaid
flowchart LR
  subgraph "Token Bucket"
    TB1[Tokens added at fixed rate] --> TB2[Request consumes 1 token]
    TB2 --> TB3{Tokens > 0?}
    TB3 -->|Yes| TB4[Allow]
    TB3 -->|No| TB5[Reject]
  end
```

A **token bucket** holds up to *b* tokens and refills at *r* tokens a second. Each request spends a token, and a request that finds the bucket empty is refused. So a client can burst up to *b* requests while the long-run rate stays at *r*. Stripe wrote in 2017 that it uses the token bucket for its rate limiting.

A **leaking bucket** puts requests in a first-in, first-out (FIFO) queue and drains it at a constant rate, dropping requests when the queue is full. Its output is perfectly smooth, which suits a downstream service that can't take spikes. The cost is that a well-behaved client's short burst waits in line or gets dropped.

A **fixed window counter** keeps one counter per window, such as one per minute. It is cheap, and it has a known flaw: a burst just before a boundary and another just after it count in different windows, so both pass.

A **sliding window log** stores a timestamp for every request and counts those inside the window. It is exact, and it stores one entry per request.

A **sliding window counter** keeps fixed-window counters but weights the previous window by how much of it still overlaps. If the last window had 70 requests and the current one is 30% over, the estimate is `70 × 0.70 + current_count`. It needs two counters per client and smooths away most of the boundary burst. This lesson's default for a per-client limit without bursts is the sliding window counter. The cost is that its count is an estimate.

### Sharing the count across servers

If ten application servers each keep their own counter, a client gets ten times the limit. So the count has to live where every server can see it. Redis is a common choice, because its `INCR` command adds one atomically, and Stripe's post says it builds its limiters on Redis.

```mermaid
flowchart TD
  C1[Client request] --> GW[API Gateway / Middleware]
  GW --> R[Redis cluster]
  R -->|counter < limit| GW
  GW -->|allow| APP[Application servers]
  R -->|counter >= limit| GW
  GW -->|429 Too Many Requests| C1
```

Two races appear once the count is shared. In the first, two servers read the counter, both see it under the limit, and both let a request through. The fix is one atomic step, either `INCR` alone or a short Lua script that Redis runs as one command. The second race is in the expiry. Redis's documentation warns that if a client runs `INCR` but never runs `EXPIRE`, the key is leaked until the same IP address shows up again, which may be never. It suggests a `MULTI` and `EXEC` block, or a Lua script, so both happen together.

### Telling clients when to come back

A client needs to know how close it is to the limit, and how long to wait after a refusal. Without that, clients retry at once and make the overload worse, or give up and the user sees an outage. RFC 6585 defines `429` and says the response may include a `Retry-After` header. RFC 9110 defines `Retry-After` as either a date or a number of seconds, so `Retry-After: 120` means wait two minutes.

The headers that report the remaining quota are a convention, not a standard. Many APIs send `X-RateLimit-Limit`, `X-RateLimit-Remaining` and `X-RateLimit-Reset`, and the meanings vary between APIs. The Internet Engineering Task Force (IETF) is drafting standard `RateLimit` and `RateLimit-Policy` header fields. As of December 2026 that is still an Internet-Draft, at revision 12. So check what your clients actually read before you rename a header, and document the headers as part of the API contract.

## Consistent hashing

With *n* servers, the obvious way to place a key is `hash(key) % n`. It works until a server joins or leaves. Then *n* changes and almost every key maps to a different server. In a cache, that means a mass of misses just as you added capacity, which is Thursday's second puzzle. In a database, it means moving nearly all the data.

Consistent hashing, from a 1997 paper by David Karger and colleagues, fixes this. They describe a consistent hash function as one that "changes minimally as the range of the function changes". The paper's Theorem 4.4 puts a number on it for the class of hash functions it calls monotonic and universal, which its proofs apply to an idealised random construction rather than to the ring as such: between two sets of servers, the expected share of keys that keep their server is the number of servers in both sets divided by the number in either. Going from *n* to *n* + 1 servers, that is *n*/(*n* + 1), so about 1/(*n* + 1) of the keys move, and removing one of *n* servers moves about 1/*n*. Treat those figures as the ideal, which a ring with many points per server approximates. The ring picture below shows why, and the worked example measures 9.7% against the ideal 9.1%.

### The hash ring

Picture the output of the hash function bent into a circle. Dynamo, Amazon's internal key-value store described in a 2007 paper, hashes each key with MD5 to a 128-bit number and treats that range as a ring. Servers and keys are both placed on the ring, and a key belongs to the first server clockwise from it.

```mermaid
flowchart TD
  subgraph "Hash Ring"
    direction TB
    S0["Server A (hash: 0°)"]
    S1["Server B (hash: 90°)"]
    S2["Server C (hash: 210°)"]
    K1["Key 1 (hash: 45°) → Server B"]
    K2["Key 2 (hash: 130°) → Server C"]
    K3["Key 3 (hash: 330°) → Server A"]
  end
```

Adding a server moves only the keys between it and the server before it. Removing a server moves only its own keys, to the next server clockwise.

### Virtual nodes

With a few servers, the ring is badly unbalanced, because their positions are random. One server may own most of the ring, and a departing server dumps its whole load on one neighbour. The fix is to give each server many positions. Dynamo calls them virtual nodes, and a new node gets "multiple positions (henceforth, 'tokens') in the ring". Load spreads more evenly, and a departing server's keys scatter across many neighbours. The cost is a bigger map, though it stays small: 200 virtual nodes on each of 1,000 servers (an invented setting) is 200 × 1,000 = 200,000 entries.

### Where you'll meet it

Dynamo's paper describes this scheme with virtual nodes. Apache Cassandra's documentation says it partitions data "using a special form of hashing called consistent hashing", also with virtual nodes. Discord wrote in 2017 that it uses a consistent hash ring to find the node that hosts each guild, which is what Discord calls a server. Google's Maglev load balancer, presented at the 2016 Symposium on Networked Systems Design and Implementation (NSDI), uses consistent hashing and connection tracking to keep connections on the same backend. Dynamo the paper is not DynamoDB the AWS product, and this lesson makes no claim about how DynamoDB places data.

## Distributed key-value store

A key-value store does `put(key, value)` and `get(key)`. On one machine it is a hash map. Across many machines it must survive failures, network splits and concurrent writes to one key, and that forces the central choice in distributed data.

### A partition forces a choice, one operation at a time

Eric Brewer stated it in a keynote in July 2000: a shared-data system can have at most two of consistency, availability and tolerance to network partitions. Seth Gilbert and Nancy Lynch proved a formal version in 2002. Partitions happen anyway, so the real question is what an operation does during one. It can refuse to answer, or answer with data that may be stale.

[Distributed data and consistency](./distributed-data-and-consistency.md) covers this theorem, CAP, and its extension PACELC. The point here is that you shouldn't label a whole system "CP" or "AP", because one database often serves both kinds of operation. Cassandra, for example, offers "a per-operation tradeoff between consistency and availability". So decide per operation.

| Operation (illustrative) | During a partition | What it costs |
|---|---|---|
| Payment status, or the last unit of stock | Refuse or wait until the copies agree | Some users see an error or a delay |
| A cart, a like count, a feed | Accept the write and reconcile later | Users may see stale or conflicting values |

Dynamo's paper gives a real case for the second row. Amazon's shopping cart needed "Add to Cart" never to be forgotten or rejected, so divergent carts are merged later. The paper names the cost too: "deleted items can resurface".

### Partitioning and replication

The store places each key on the ring, as above, and keeps *N* copies on the next *N* distinct physical servers clockwise. Dynamo calls that list the preference list. With virtual nodes, the next few positions can belong to one machine, so the list skips positions until it has *N* different servers.

### Quorums: overlap, not a guarantee

Three settings control how fresh a read is.

- **N** is the number of copies.
- **W** is how many copies must confirm a write before it counts.
- **R** is how many copies a read asks.

If W + R > N, every write set overlaps every read set. So a read reaches at least one copy with the latest completed write. Dynamo's paper is careful to call this "a quorum-like system", and Cassandra's documentation says writes will "generally" be visible to later reads. Overlap is not linearizability, where the system acts like one copy. Concurrent writes can still conflict, and a sloppy quorum (below) can write outside the usual set. [Distributed data and consistency](./distributed-data-and-consistency.md#quorums) covers what quorums alone don't give you.

| Setting | What you get | When it fits |
|---|---|---|
| W = 1, R = N | Fast writes, slow reads | Write-heavy workloads |
| W = N, R = 1 | Fast reads, and one dead copy blocks writes | Read-heavy workloads |
| W and R both a majority | Balanced, and reads overlap writes | A common starting point, such as Dynamo's usual (3,2,2) |
| W = 1, R = 1 | Fast, and reads can miss the latest write | Caches and analytics |

Dynamo's paper says its common setting was N = 3, R = 2, W = 2, the third row.

### Conflicts and vector clocks

When two copies accept different writes to one key, the store has a conflict. A **vector clock** is a list of `[server, counter]` pairs recording which server has seen which version. If one clock is at least as high on every counter, its version descends from the other and replaces it. If neither is ahead on every counter, the writes were concurrent, and the application merges them.

```mermaid
flowchart TD
  D0["D([S1,1]) — initial write"] --> D1["D([S1,1],[S2,1]) — S2 modifies"]
  D0 --> D2["D([S1,1],[S3,1]) — S3 modifies concurrently"]
  D1 --> D3["Conflict: neither vector dominates"]
  D2 --> D3
  D3 --> D4["Application resolves (e.g., last-writer-wins or merge)"]
```

Vector clocks grow as more servers handle writes to a key. Dynamo caps them at a threshold, "say 10" pairs, and then drops the oldest pair. The paper admits this can make reconciliation less accurate, and says the problem "has not surfaced in production".

### Noticing failures: gossip

A central monitor that pings every server is a single point of failure. So stores like this spread news by **gossip**: each node regularly swaps what it knows with a random peer, and news reaches everyone after a few rounds. In Dynamo, each node contacts a random peer every second to reconcile membership changes. Cassandra uses gossip too. The cost is the delay, because until the news spreads, clients can still send requests to a dead server.

### Sloppy quorum and hinted handoff

A strict quorum refuses writes when too many of a key's usual servers are down. Dynamo uses a **sloppy quorum** instead, writing to the first *N* healthy servers on the preference list. A stand-in server keeps a hint naming the intended owner and hands the data back when the owner recovers, which is **hinted handoff**. It keeps writes available, and it is why a sloppy W + R > N doesn't promise that a read sees the write.

### Catching up: Merkle trees

When a copy returns after a long outage, comparing every key is slow. A **Merkle tree** is a tree of hashes: leaves hash individual keys, and each parent hashes its children. Two servers compare the top hashes. If they match, the data matches. If not, they walk down only the branches that differ. Dynamo's paper says Merkle trees "minimize the amount of data that needs to be transferred for synchronization and reduce the number of disk reads". Each Dynamo server keeps one tree per key range it hosts.

### Write and read paths

Many stores like this use a **log-structured merge (LSM) tree**. Cassandra's documentation describes its version.

- **Write:** append to a commit log on disk, so the write survives a crash. Add it to a sorted table in memory, the memtable. When the memtable fills, flush it to disk as an immutable sorted file, an SSTable (sorted string table).
- **Read:** merge what the memtable holds for the key with what the SSTables on disk hold, because pieces of one row can sit in several places. Each SSTable has a **Bloom filter**, which can say a key is definitely not in that file, so the read skips that file. A "probably" answer can be wrong, so a read sometimes opens a file and finds nothing.

The diagram below is a simplified picture of a generic log-structured store, not Cassandra's exact read path: it shows a read that stops early when the newest value is in memory, and a Bloom filter ruling out a file.

```mermaid
flowchart LR
  subgraph "Write Path"
    W1[Client write] --> W2[Commit log]
    W2 --> W3[Memtable]
    W3 -->|threshold exceeded| W4[Flush to SSTable]
  end
  subgraph "Read Path"
    R1[Client read] --> R2{In memtable?}
    R2 -->|Newest value| R3[Return, simplified]
    R2 -->|No| R4{Bloom filter}
    R4 -->|Definitely not| R5[Skip this SSTable]
    R4 -->|Maybe| R6[Read SSTable and merge]
  end
```

Writes are cheap because they append to the commit log and land in memory, and the flush writes a new immutable file rather than changing old ones. Reads can touch several SSTables, so the store runs **compaction**, merging SSTables into fewer, larger ones. The cost is disk and processor time spent merging.

## Unique ID generator

On one database, `auto_increment` hands out IDs. Across many servers you usually want IDs that are unique everywhere and sort roughly by time. You also want them to fit in 64 bits and to need no coordination. No option gives you all four for free.

### Database counters with a step

Each database counts with a step equal to the number of servers. With three servers, one issues 1, 4, 7, the next 2, 5, 8, and the last 3, 6, 9. It is simple. The IDs don't sort by time across servers, and adding a server means changing the step everywhere at once.

### UUIDs, version 4 and version 7

A universally unique identifier (UUID) is 128 bits, and any server can make one alone. Version 4 fills 122 bits at random, so collisions are vanishingly unlikely, and new values land at random places in a database index. RFC 9562, published in May 2024, replaced the old standard, RFC 4122, and added **version 7**. It puts a 48-bit Unix timestamp in milliseconds at the front and fills 74 of the other bits with random data or a counter. The RFC says time-ordered UUIDs "benefit from greater database-index locality", and it recommends version 7 over the older time-based versions 1 and 6.

So the old complaint that "UUIDs don't sort by time" is true of version 4, not of version 7. Both still take 128 bits, twice a 64-bit integer. The standard text form is 32 hexadecimal digits and four hyphens, 36 characters in all, which is long in a URL.

### Ticket server

Flickr described its approach in 2010: a dedicated database that hands out the next number from an `auto_increment` counter. The IDs are numeric and in order. One server would be a single point of failure, so Flickr ran two, one issuing odd numbers and one even. That gives up strict global order, and Flickr wrote that the two sides drifted apart, which "hurts no one".

### Snowflake

Twitter's open-source Snowflake project, archived in 2021, packs time, machine and a counter into one 64-bit ID. Its project description asked for at least 10,000 IDs a second per process, under 64 bits, and "k-sorted", meaning roughly in time order.

```mermaid
flowchart LR
  subgraph "64-bit Snowflake ID"
    B0["0<br/>sign<br/>(1 bit)"]
    B1["Timestamp<br/>(41 bits)<br/>ms since epoch"]
    B2["Datacenter<br/>(5 bits)<br/>0–31"]
    B3["Worker<br/>(5 bits)<br/>0–31"]
    B4["Sequence<br/>(12 bits)<br/>0–4095"]
  end
  B0 --- B1 --- B2 --- B3 --- B4
```

- **Top bit:** derived from the layout rather than stated by Twitter. The fields use 41 + 10 + 12 = 63 bits, so the top bit of 64 is left at 0, and the ID stays positive in a signed 64-bit integer.
- **Timestamp, 41 bits:** milliseconds since a custom epoch, which Twitter says "gives us 69 years".
- **Machine, 10 bits:** up to 1,024 machines. Twitter's code splits it into a 5-bit data centre ID and a 5-bit worker ID.
- **Sequence, 12 bits:** 4,096 IDs per millisecond per machine, or 4,096 × 1,000 = 4,096,000 a second in theory.

The timestamp leads, so IDs sort roughly by time, and the machine and sequence bits keep them apart without coordination. That makes Snowflake a strong fit when you need compact keys made on many machines. The cost is a hard dependence on the clock. If a clock jumps backward, the machine could reissue an ID. Twitter's code refuses instead, with the error "Clock moved backwards. Refusing to generate id".

## Worked example: five claims, checked

*An invented example: the traffic, keys and clock times are invented, and the results are script output from `rate_limiter.py`, `consistent_hash.py`, `quorum.py` and `snowflake.py` in `system-design/code/`.*

**Token bucket.** The rate is 5 tokens a second and the bucket holds 10. Twenty requests arrive at once, and 10 get through, because only 10 tokens are saved. A steady 10 requests a second for 10 seconds gets 59 through. That is the 10 saved tokens plus 49 refilled over the 9.9 seconds between first and last request (5 × 9.9 = 49.5).

**Fixed window against sliding counter.** The limit is 100 requests per 10 seconds. A client sends 100 just before a window boundary and 100 just after. The fixed-window counter allows all 200, because each half lands in a fresh window. The sliding-window counter allows 101, because the first 100 still weigh on the second window.

**Consistent hashing.** Add an 11th server to 10, with 20,000 keys. With `hash mod N`, 91% of keys change server. On a ring with 100 virtual nodes per server, 9.7% move, close to the ideal 1/11, which is 9.1%. The busiest server holds 2.69 times the average load with 1 virtual node each, 1.25 times with 10, and 1.08 times with 100.

**Quorums.** With 3 copies, W = 2 and R = 2 always overlap, and so do W = 3 and R = 1. W = 1 and R = 1 can miss the latest write. The script checks every read set against every write set for every N up to 7. Overlap holds exactly when R + W > N, which proves overlap, not linearizability.

**IDs.** 41 timestamp bits last about 69.7 years of 365.25 days. From Twitter's epoch in November 2010, they run out in July 2080. If the clock moves back 5 ms, the generator refuses to issue an ID. Then UUIDs: the script makes 1,000 of each kind, one millisecond apart. The first UUIDv7 is stamped 1,700,000,000,000 ms after 1 January 1970, which is 14 November 2023. In hexadecimal that number is `18bcfe56800`, so the ID starts `018bcfe5-6800-7`, and the next one starts `018bcfe5-6801-7`. Sorted as text, all 999 neighbouring pairs of UUIDv7 values are in creation order. For UUIDv4 it is 510 of 999, about half, which is what random order gives you.

## Under the hood

Four small files test the four building blocks.

- `rate_limiter.py` has a token bucket and a sliding-window counter, driven by a fake clock.
- `consistent_hash.py` builds a ring, adds a server and counts how many keys move.
- `quorum.py` checks every read set against every write set for a range of N, W and R.
- `snowflake.py` builds 64-bit IDs, refuses to issue them when the clock moves back, and compares UUIDv4 and UUIDv7 order.

```python
def allow(self, now):                      # token bucket
    self.tokens = min(self.capacity, self.tokens + (now - self.last) * self.rate)
    self.last = now
    if self.tokens >= 1:
        self.tokens -= 1
        return True
    return False

def uuid7(ms, rand_a, rand_b):             # RFC 9562 layout: 48 + 4 + 12 + 2 + 62 bits
    return uuid.UUID(int=(ms << 80) | (0x7 << 76) | (rand_a << 64) | (0b10 << 62) | rand_b)
```

## The tradeoffs, with their costs

- **Token bucket against leaking bucket:** The token bucket lets clients burst, and you pay with spikes downstream. The leaking bucket smooths output, and bursty clients pay with delay or drops.
- **Shared counter against local counters:** A shared store counts correctly, and you pay with a network call per request and one more thing that can fail.
- **More virtual nodes against fewer:** More gives better balance, and you pay with a bigger ring map.
- **Larger W or R against smaller:** Larger values overlap more. You pay in latency, since each call waits for the slowest copy it needs, and in availability.
- **Sloppy quorum against strict quorum:** Sloppy keeps writes available during failures, and you pay with reads that can miss them.
- **Snowflake against UUIDv7:** Snowflake fits in 64 bits, and you pay with machine IDs to assign and a clock to trust. UUIDv7 needs neither, and you pay with 128-bit keys.

## Where it goes wrong

- **Limits keyed on the wrong thing.** A limit per Internet Protocol (IP) address fails against an attack from many addresses, and it hurts everyone behind one office network. Key limits on the account or API key too.
- **The limiter's store goes down.** The limiter must fail open, with no protection, or fail closed, which is an outage. Neither is safe by default, so make it a written decision.
- **Too few virtual nodes.** One server carries far more keys than the rest. This lesson's rule of thumb is to look again if the busiest server runs more than 20% above the average.
- **Truncated vector clocks.** Dropping old pairs can make related versions look concurrent, though Dynamo's paper says this did not surface in production.
- **Slow gossip.** In a big cluster, news of a dead server takes several rounds to spread, and requests keep going to it.
- **Clock jumps.** A clock correction moves time backward, and an ID generator that doesn't check issues duplicates.
- **Quorums mistaken for a promise.** With N = 3, W = 1 and R = 1, reads miss writes, and the bugs are hard to reproduce. Even with W + R > N, a sloppy quorum can show stale data.
- **Headers clients don't read.** A client ignores an unfamiliar `X-RateLimit-*` name and hammers the service anyway.

## What to do next

- [ ] Ask which rate-limit algorithm you use, what it is keyed on, and whether it fails open or closed.
- [ ] Check that all servers share one counter per client, updated in one atomic step.
- [ ] Check that `429` responses carry `Retry-After`, and write down which quota headers your API sends.
- [ ] Ask how many keys move when a node is added, and what users see during rebalancing.
- [ ] Ask for the real key distribution across nodes, not the theory.
- [ ] For each key operation, write down what it does during a partition: refuse, or answer stale.
- [ ] Ask what N, W and R are, and whether the quorum is strict or sloppy.
- [ ] Ask what the ID generator does when the clock moves back, and whether it meets the peak from [Foundations and framework](./foundations-and-framework.md).
- [ ] For a new database key, compare UUIDv7 and a Snowflake-style ID before reaching for UUIDv4.

## Related lessons

- [Foundations and framework](./foundations-and-framework.md) covers the growth path and the estimates these blocks support.
- [Distributed data and consistency](./distributed-data-and-consistency.md) covers CAP, PACELC, consistency models and the limits of quorums.
- [Web-scale services](./web-scale-services.md) puts the limiter, the ring and the ID generator to work.
- [Data infrastructure](./data-infrastructure.md) builds queues and metrics systems on the same parts.
- [Transactional and financial systems](./transactional-and-financial.md) treats quorum settings as a business decision.
- [How systems are built](../technical-product-sense/how-systems-are-built.md) reads these boxes from the product side.
- [Data and the data model](../technical-product-sense/data-and-the-data-model.md) treats consistency as a product setting.
- [APIs and contracts](../technical-product-sense/apis-and-contracts.md) treats rate limits and headers as part of the contract.
- [Reliability and failure](../technical-product-sense/reliability-and-failure.md) covers retry storms and graceful failure.

## Sources

- David Karger, Eric Lehman, Tom Leighton, Rina Panigrahy and others, [*Consistent Hashing and Random Trees*](https://people.csail.mit.edu/karger/Papers/web.pdf), authors' copy. The venue, the 1997 Association for Computing Machinery (ACM) Symposium on Theory of Computing, is as the Dynamo paper cites it. As of 2026-12-14.
- Giuseppe DeCandia et al., [*Dynamo: Amazon's Highly Available Key-value Store*](https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf), ACM Symposium on Operating Systems Principles, 2007. Ring, virtual nodes, preference list, quorums, the (3,2,2) setting, vector clocks, sloppy quorum, Merkle trees, gossip and the shopping cart, as of 2026-12-14.
- Apache Cassandra, ["Dynamo"](https://cassandra.apache.org/doc/latest/cassandra/architecture/dynamo.html): consistent hashing, virtual nodes, per-operation consistency, gossip, as of 2026-12-14.
- Apache Cassandra, ["Storage engine"](https://cassandra.apache.org/doc/latest/cassandra/architecture/storage-engine.html): commit log, memtable, immutable SSTables and compaction, as of 2026-12-14.
- Apache Cassandra, ["Bloom filters"](https://cassandra.apache.org/doc/latest/cassandra/managing/operating/bloom_filters.html): the read merges data in memtables with data in SSTables, and each filter says a key is definitely not, or probably, in one SSTable, as of 2026-12-16.
- Eric Brewer, [keynote slides](https://people.eecs.berkeley.edu/~brewer/cs262b-2004/PODC-keynote.pdf), Principles of Distributed Computing conference, 19 July 2000, as of 2026-12-14. Gilbert and Lynch's 2002 proof is cited as they list it in [*Perspectives on the CAP Theorem*](https://groups.csail.mit.edu/tds/papers/Gilbert/Brewer2.pdf), as of 2026-12-14.
- Paul Tarjan, ["Scaling your API with rate limiters"](https://stripe.com/blog/rate-limiters), Stripe, 30 March 2017: token bucket and Redis, as of 2026-12-14.
- AWS, ["Throttle requests to your REST APIs"](https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-request-throttling.html), API Gateway Developer Guide, as of 2026-12-14.
- Redis, ["INCR"](https://redis.io/docs/latest/commands/incr/): atomic increment and the rate limiter patterns, as of 2026-12-14.
- Mark Nottingham and Roy Fielding, [RFC 6585](https://www.rfc-editor.org/rfc/rfc6585.html), April 2012, section 4: `429` and `Retry-After`, as of 2026-12-14.
- Roy Fielding, Mark Nottingham and Julian Reschke, [RFC 9110, *HTTP Semantics*](https://www.rfc-editor.org/rfc/rfc9110.html), June 2022, section 10.2.3: `Retry-After`, as of 2026-12-14.
- IETF HTTP API working group, [*RateLimit header fields for HTTP*](https://datatracker.ietf.org/doc/draft-ietf-httpapi-ratelimit-headers/), Internet-Draft, revision 12, 20 November 2026. Its appendix lists the `X-RateLimit-*` names in common use. As of 2026-12-14.
- Kyzer Davis, Brad Peabody and Paul Leach, [RFC 9562, *Universally Unique IDentifiers (UUIDs)*](https://www.rfc-editor.org/rfc/rfc9562.html), May 2024, as of 2026-12-14.
- Twitter, [Snowflake project description and code](https://github.com/twitter-archive/snowflake/tree/snowflake-2010), `snowflake-2010` branch, archived 18 September 2021, as of 2026-12-14. Twitter's announcement post returned an error when opened, so the project itself is cited.
- Kay Kremerskothen, ["Ticket Servers: Distributed Unique Primary Keys on the Cheap"](https://code.flickr.net/2010/02/08/ticket-servers-distributed-unique-primary-keys-on-the-cheap/), Flickr, 8 February 2010, as of 2026-12-14.
- Stanislav Vishnevskiy, ["How Discord Scaled Elixir to 5,000,000 Concurrent Users"](https://discord.com/blog/how-discord-scaled-elixir-to-5-000-000-concurrent-users), Discord, 6 July 2017, as of 2026-12-14.
- Danielle Eisenbud et al., [*Maglev: A Fast and Reliable Software Network Load Balancer*](https://www.usenix.org/conference/nsdi16/technical-sessions/presentation/eisenbud), NSDI 2016, as of 2026-12-14.
- The opening incident is an illustration, not a real event. The worked example's inputs are invented, and its results are script output from `system-design/code/`.
