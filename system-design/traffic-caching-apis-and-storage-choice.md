# Traffic, caching, APIs and storage choice

*Part of [System design for the technical PM](./README.md)*

*Last reviewed: 2026-12 · Volatility: stable*

<!-- voice: human -->

Picture a Tuesday morning (an illustration, not a real incident). The cache cluster restarts after a routine upgrade and comes back empty. Every request that used to stop at the cache now goes to the database, which was sized for the few percent of requests the cache missed. Within a minute the database is at full load, queries time out, the app retries them, and the retries make it worse. The status page says "degraded performance", and the cause is a component that was supposed to make things faster.

That failure lives in the layers a request passes through before your code does any real work. A load balancer spreads traffic over servers, a content delivery network (CDN) answers from a nearby copy, and a cache answers from memory. Behind them sit a database, chosen for the way you read and write, and an application programming interface (API) that clients will depend on for years. Each layer is a choice with a cost, and this lesson names the choices and what each one costs, so you can ask the question that would have caught the Tuesday morning: what does the database do when the cache is empty?

## The mental model: a request passes five doors

```mermaid
flowchart LR
  C["Client"] --> D["CDN<br/>nearby copy"]
  D --> L["Load balancer<br/>spread and health-check"]
  L --> A["App servers<br/>stateless"]
  A --> K["Cache<br/>memory"]
  K --> S["Database<br/>source of truth"]
```

Each door tries to answer before the request goes deeper, and the deeper a request goes, the slower and costlier it gets. A good design makes most requests stop at the first or second door. The model breaks in one important way, though: the doors are not independent. When an outer door stops answering, all of its traffic lands on the next one, which is exactly what happened on that Tuesday.

## Load balancers

A **layer 4** balancer routes by Internet Protocol (IP) address and port, and never reads the request itself, so it is very fast. A **layer 7** balancer reads the HTTP request. It can route by path, header or cookie, end the encrypted connection, retry and rewrite, and it costs more per request because it does more work.

The balancer also decides which server gets each request. **Round robin** sends each request to the next server in turn, which is fair when requests cost about the same. **Least connections** sends each request to the server with the fewest open connections, which copes better when some requests are slow. **Hashing** sends the same key to the same server every time, which helps that server's local cache.

**Health checks** take failing servers out of the pool. **Connection draining** lets requests already in progress finish before a server leaves, which is what makes a deploy safe. Run balancers in pairs or fleets, so the balancer itself isn't the one part with no spare.

## Caching: the fast door that can take the slow one down

There are four common ways to wire a cache to a database, and each trades something.

| Strategy | How it works | Cost |
| --- | --- | --- |
| Cache-aside | The app reads the cache. On a miss it reads the database and fills the cache. | Data stays stale until it expires or is invalidated. A common pattern. |
| Read-through | The cache layer loads from the database itself. | Simpler app code, more logic in the cache layer. |
| Write-through | Writes go to the cache and the database together. | Consistent, and every write is slower. |
| Write-back | Writes go to the cache and are flushed to the database later. | Fast, and unflushed writes are lost if the cache crashes. |

**Eviction** decides what to drop when the cache is full. Least recently used (LRU) eviction drops the entry nobody has asked for in the longest time. An expiry time, or time to live, puts a ceiling on how stale an entry can get. **Invalidation** means deleting or updating entries when the data changes, and it is the hard part. This lesson suggests a simple rule: update the database first and then delete the cache key, so the next read fetches the fresh value. It narrows the window for stale reads but doesn't close it, because a slow reader can still put an old value back.

The Tuesday morning is the failure that matters most here. A cache hides how much load the database would take without it, so the team forgets the number. So protect the database on purpose, before the day you need it. Cap how many requests can reach it at once, let one request refill a missing key while the others wait, warm the cache before it takes traffic, and be willing to serve slightly stale data for a few minutes. The related **cache stampede**, where many requests miss the same hot key at once, is covered in [Web-scale services](./web-scale-services.md).

## CDNs

A CDN keeps copies of content at edge servers near users. It fits static files, images, video segments and API responses that can be cached. In a **pull** CDN, the edge fetches from your servers on the first miss. In a **push** CDN, you upload content ahead of time, which gives you control at the cost of more work.

Control freshness with cache keys and expiry times. Prefer versioned file names (`app.3f9c.js`) over purges, because a new name can't be stale. A CDN can do more than cache. Amazon CloudFront, for example, serves encrypted traffic (HTTPS) over Transport Layer Security (TLS) 1.3, works with the Amazon Web Services (AWS) Shield service as a layered defence against distributed denial-of-service (DDoS) attacks, and runs code at the edge with CloudFront Functions and Lambda@Edge. Check what your own CDN includes before you build those parts yourself.

## Choosing a store

Choose a database from the way you will read and write, and from how fresh and consistent the data must be. This lesson's default is to start with a relational database unless you can name the access pattern it cannot serve. That default costs you some write scale and some schema flexibility, and it buys you joins, transactions and the freedom to ask questions you didn't plan for.

| Family | Shape | Fits |
| --- | --- | --- |
| Relational | Tables, joins, transactions with ACID guarantees (atomic, consistent, isolated, durable) | Most business data, flexible queries |
| Key-value | Get and put by key | Sessions, caches, counters |
| Wide-column | Partition key plus sorted columns | Very high write rates, queries designed around the key |
| Document | JSON-like records | Flexible, nested records |
| Graph | Nodes and edges | Queries that follow many relationships |

Many systems end up with several stores, each doing the job it is best at. Each extra store is another thing to run, back up and keep in step, so add one when a named pattern needs it.

## Queues and logs

A queue hands each message to one consumer and removes it once the consumer acknowledges it. A log keeps messages in ordered partitions that many consumer groups can read and replay. Both absorb bursts and let producers and consumers run at different speeds. [Data infrastructure](./data-infrastructure.md) covers what the delivery guarantees really promise.

## APIs: the contract clients hold you to

Three styles cover most cases between them. **REST** over HTTP and JSON is widely supported, and its responses can be cached with standard HTTP caching, which suits public APIs. **gRPC** carries Protocol Buffers messages over HTTP/2 and supports streaming in both directions, which suits calls between your own services. **GraphQL** lets a client ask for exactly the fields it needs, so watch for clients writing very expensive queries.

Two design choices decide whether clients see correct data. Use **cursor pagination** for long or changing lists. Offset paging gets slower the deeper you go, and it skips or repeats rows when new data arrives, while a cursor asks for "rows after the last one I saw". The other choice is **idempotency keys**, which make an unsafe operation safe to retry. The client sends a unique key with the request, and the server remembers what it did the first time.

The design decisions hide in the details, and Stripe's documentation is a useful reference because it spells them out. For its API v1, Stripe saves the status code and body of the first request made with a key once the endpoint starts running, and replays that saved response to any retry with the same key, including a `500` error. Keys can be up to 255 characters. Stripe removes a key once it is at least 24 hours old, and a key reused after that counts as a new request. A retry with the same key but different parameters gets an error rather than a silent replay. A request that fails validation, or clashes with a request still running under the same key, isn't saved, so the client can retry it. Stripe's newer API v2 works differently and tries to finish failed work on a retry. Each of those details is a choice your team makes too: what you store, for how long, and what a mismatched retry gets back. A shared `Idempotency-Key` header is being standardized, but it is still an Internet-Draft at the Internet Engineering Task Force (IETF), not a finished standard: revision 09 is dated November 2026. The contract side of idempotency is in [APIs and contracts](../technical-product-sense/apis-and-contracts.md).

Version every public API and rate-limit it, because once clients depend on a response shape you can't change it freely.

## Worked example: four layers, four numbers

*An invented example: the traffic, keys and crash point are invented, and the results are script output from `load_balancer.py`, `cache_policies.py` and `pagination.py` in `system-design/code/`.*

**Balancing:** Across 3 servers, every third request is slow (5 seconds) and the rest are fast (0.1 seconds). Round robin sends every slow request to the same server, because the slow requests line up with that server's turn, and it reaches 17 open connections. Least connections peaks at 6 on any one server. After a failed health check on server `b`, round robin uses only `a` and `c`, and after `c` is drained it uses only `a`.

**Cache size:** The load is skewed, so a few keys get most of the requests. The script draws 200,000 requests over 100,000 keys from a Zipf distribution with exponent 1.1, using random seed 7, so you can rerun it and get the same numbers. An LRU cache of 100 entries answers 45% of requests. One of 1,000 entries, which is 1% of the keys, answers 67%, and one of 10,000 entries answers 83%. A small cache goes a long way, and each tenfold increase buys less than the one before: the first adds 22 points, the second 16. Turn that round and you get the Tuesday morning: with a 67% hit rate, an empty cache roughly triples the load on the database, because it goes from seeing 33% of requests to seeing all of them.

**Write-back risk:** A write-back cache flushes to the database every 100 writes, and it crashes right after write 457. The last flush came after write 400, so the 57 writes it had acknowledged since then, numbers 401 to 457, are gone. A write-through cache would have lost none, at the cost of a slower write every time.

**Pagination:** A user reads page 1 of a newest-first feed, and two new rows arrive while they read. With offset paging, page 2 shows rows 92 and 91 again. Cursor paging, which asks for "rows older than the last one I saw", repeats nothing.

## The tradeoffs, with their costs

- **Layer 4 against layer 7:** Layer 7 gives you routing by path and header, and you pay for it in latency and cost per request.
- **Round robin against least connections:** Least connections handles uneven requests better, and it needs the balancer to track live connection counts.
- **Write-through against write-back:** Write-back gives you fast writes, and you pay with lost data on a crash.
- **Pull against push CDN:** Push gives you control over what is cached, and you pay with upload work and storage you manage.
- **Relational against a specialized store:** A specialized store scales one access pattern further, and you lose joins and flexible queries.
- **REST, gRPC or GraphQL:** gRPC and GraphQL buy efficiency and flexibility, and you lose some of REST's reach and easy caching.
- **Offset against cursor:** Cursors give stable results, and users lose the ability to jump straight to page 40.

## Under the hood

Three files in `system-design/code/` measure the choices.

- `load_balancer.py` has a pool with round robin, least connections, health-check removal and draining.
- `cache_policies.py` runs an LRU cache under a skewed load and counts what a write-back cache loses in a crash.
- `pagination.py` shows offset paging repeating rows while new rows arrive, and cursor paging not repeating them.

```python
def pick_least_connections(self):
    return min(self.eligible(), key=lambda s: self.active[s])

def eligible(self):
    return [s for s in self.active if s in self.healthy and s not in self.draining]
```

## Where it goes wrong

- **The cold cache:** A restart or a flush sends all traffic to a database that was never sized to take it.
- **The stale cache:** Updated data never reaches readers, because one write path forgot to invalidate the key.
- **The hot key:** One very popular key overloads the single cache node that holds it.
- **Uneven balancing:** Round robin piles slow requests on one server while the others sit idle.
- **Health checks tuned badly:** Too slow, and failing servers stay in the pool. Too eager, and healthy servers get removed under load, which pushes more load onto the rest.
- **The wrong store:** A document store holds data that needs joins and transactions, and the joins end up in application code.
- **Broken clients:** An API change ships that existing apps can't handle, and you find out from support tickets.
- **Duplicate side effects:** A retried request charges a customer twice, because the endpoint had no idempotency key.

## What to do next

- [ ] Ask your team what the cache hit rate is, and what the database does when the cache is empty. If nobody knows, ask for a test.
- [ ] Find the written rule for cache invalidation, and check that every write path follows it.
- [ ] Check that every server pool has health checks and draining.
- [ ] Where request cost varies widely, check that the balancer uses least connections rather than round robin.
- [ ] For each data store, ask which access pattern it was chosen for.
- [ ] Check that list endpoints use cursors, and that every endpoint that moves money or sends messages accepts an idempotency key.
- [ ] Ask what a retry with a reused key and different parameters gets back, and how long keys are kept.

## Related lessons

- [Web-scale services](./web-scale-services.md) covers the cache stampede and the news feed.
- [Core building blocks](./core-building-blocks.md) covers rate limiting and consistent hashing.
- [Distributed data and consistency](./distributed-data-and-consistency.md) explains what replicas and caches promise about freshness.
- [Data infrastructure](./data-infrastructure.md) covers queues, logs and delivery guarantees.
- [APIs and contracts](../technical-product-sense/apis-and-contracts.md) reads the API side as a product contract.
- [How systems are built](../technical-product-sense/how-systems-are-built.md) follows a request through the same layers from the product side.
- [Cost optimization](../cost-optimization/README.md) treats caching as a cost lever, including prompt caching.

## Sources

- Stripe API reference, ["Idempotent requests"](https://docs.stripe.com/api/idempotent_requests). Saving and replaying the first response for API v1 (including `500` errors), the 255-character limit, removal after at least 24 hours, the error on mismatched parameters, unsaved validation failures and concurrent conflicts, and the different API v2 behaviour, as of 2026-12-13.
- Roy Fielding, Mark Nottingham and Julian Reschke, [*HTTP Semantics*](https://www.rfc-editor.org/rfc/rfc9110.html), RFC 9110, June 2022, section 9.2.2: PUT, DELETE and the safe methods are idempotent, as of 2026-12-13.
- gRPC, ["Introduction to gRPC"](https://grpc.io/docs/what-is-grpc/introduction/) (Protocol Buffers by default), ["Core concepts"](https://grpc.io/docs/what-is-grpc/core-concepts/) (server, client and bidirectional streaming) and ["gRPC over HTTP2"](https://github.com/grpc/grpc/blob/master/doc/PROTOCOL-HTTP2.md), as of 2026-12-13.
- IETF HTTPAPI working group, [*The Idempotency-Key HTTP Header Field*](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/), Internet-Draft, revision 09 dated 21 November 2026, as of 2026-12-14.
- Amazon Web Services, ["Amazon CloudFront features"](https://aws.amazon.com/cloudfront/features/): TLS 1.3, AWS Shield, CloudFront Functions and Lambda@Edge, as of 2026-12-14.
- GraphQL Foundation, [graphql.org](https://graphql.org/): "Ask for what you need, get exactly that", as of 2026-12-13.
- The opening incident is an illustration, not a real event. The worked example's traffic, keys and load are invented, and its results are script output from `system-design/code/`.
