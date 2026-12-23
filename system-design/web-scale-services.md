# Web-scale services

*Part of [System design for the technical PM](./README.md)*

*Last reviewed: 2026-10 · Volatility: stable*

<!-- voice: human -->

Say your growth team puts short links in a campaign email to two million customers (an invented example). On day one the click dashboard looks healthy. By day three it has nearly flatlined, yet orders from the campaign keep arriving. Nothing broke. The link shortener answered every click with a 301 redirect, which tells the browser the move is permanent and allows it to cache the answer. Repeat clicks went straight to the shop without touching your server. The analytics team was counting requests that never came.

This lesson walks through four designs that come up whenever people talk about internet scale: a URL shortener, a web crawler, a notification system and a news feed. The shortener, the crawler and the feed are reference designs drawn from chapters of the *System Design Interview* books listed by ByteByteGo. The notification design is this lesson's own, in the same style, built from Apple's and Google's documentation. Every scale figure here is an assumption for teaching, not a measurement of a real company. Each design hides a product decision that looks like an engineering detail. Which redirect code do you send, how hard may you hit other sites, how many messages may one user get in an hour, and who pays when a celebrity posts? By the end you should be able to make each of those calls on purpose and say what it costs.

## A URL shortener (reference design)

The product is simple. Given a long URL, return a short one such as `tinyurl.com/zn9edcu`, and when someone opens the short one, send them on to the original. Assume 100 million new links a day and ten redirects for every new link, which are the chapter's assumptions. That gives 100,000,000 ÷ 86,400 ≈ 1,160 writes a second and about 11,600 redirects a second on average. If you also assume the busiest hour runs at twice the average, plan for about 23,000 redirects a second at peak.

Storage is just as easy to estimate. Ten years of links is 100 million × 365 × 10 = 365 billion records, and at about 100 bytes each that comes to 36.5 terabytes (TB). That fits a sharded relational database, or a key-value store split across machines with consistent hashing.

### Making the short code

There are two ways to make the code. The first runs the long URL through a checksum such as CRC32 (cyclic redundancy check) or a hash such as MD5 (Message Digest 5) and keeps the first seven characters. Two different addresses can land on the same seven characters. So every write has to ask the database whether the code is taken, and retry with a changed input when it is. That check gets more expensive as the table fills.

The second asks a distributed ID generator for a unique number, using the Snowflake approach from [Core building blocks](./core-building-blocks.md). It writes that number in Base62, the 62 characters 0-9, a-z and A-Z. In the chapter's example, ID 2009215674938 becomes `zn9edcu`. Seven characters give 62^7 codes, about 3.52 trillion, and the ID is unique already, so there is no collision check at all. You pay for it in two ways. You now run an ID service, and codes made from time-ordered IDs are easy to guess, which matters if a short link points at something private.

### The redirect code is a product decision

The choice between two status codes decides what your analytics can see. The definitions come from RFC 9110, the HTTP standard.

| Code | What the standard says | What it means for your product |
| --- | --- | --- |
| **301 Moved Permanently** | Future requests ought to use the new URL, and the response is "heuristically cacheable", so a browser may store it with no cache header | Repeat clicks can skip your server, so you undercount them |
| **302 Found** | The move is temporary, and the client ought to keep using the original URL | Every click reaches you and can be counted, and you pay to serve each one |

If clicks feed analytics, billing or fraud checks, send a 302 and size the redirect path for it. Send a 301 only when you have no reason to see repeat visits. A 301 is also hard to take back, because a browser that cached it won't ask you again until its copy expires. The team in the opening picked the faster code without asking who needed the numbers.

```mermaid
flowchart TD
  C[Client] --> LB[Load Balancer]
  LB --> WS[Web Servers]
  WS --> Cache[Cache - Redis]
  WS --> DB[(Database)]
  WS --> IDGen[ID Generator - Snowflake]

  subgraph "Write flow"
    W1[Long URL] --> W2[Generate unique ID]
    W2 --> W3[Base62 encode]
    W3 --> W4[Store mapping in DB]
  end

  subgraph "Read flow"
    R1[Short URL] --> R2{In cache?}
    R2 -->|Yes| R3[302 redirect]
    R2 -->|No| R4[DB lookup]
    R4 --> R5[Populate cache]
    R5 --> R3
  end
```

On the write path, the service gets a new ID, encodes it, stores the pair of short code and long URL, and returns the short link. On the read path, it checks the cache first and redirects on a hit. On a miss, it reads the database, fills the cache and then redirects. Popular links are read over and over, so a cache in front of the database catches most redirects. What happens when a hot link's cache entry expires is part of the worked example below.

## A web crawler (reference design)

A crawler downloads a page, pulls out its links, and adds their addresses, the uniform resource locators (URLs), to the list of pages to fetch next. The chapter sizes one at a billion pages a month. At that size the hard part isn't downloading. It is staying polite to the sites you visit, not fetching the same thing twice, and not getting stuck in a loop.

The crawl usually runs breadth-first, a breadth-first search (BFS) that fetches the pages nearest the starting points before going deeper. A depth-first search (DFS) can wander for hours down one site's endless archive or calendar, while breadth-first reaches many sites early.

### The URL frontier

The **URL frontier** is the queue of pages waiting to be fetched, and it does two jobs. The first is priority. A prioritizer scores each URL by how useful the page is likely to be. The chapter's examples of that are PageRank, which counts links from other pages, the site's web traffic and how often the page changes. Then it puts the URL in a queue for its priority level. A selector reads from the high-priority queues more often than the low ones, so news pages get refreshed before an old forum thread.

```mermaid
flowchart TD
  Seeds[Seed URLs] --> Frontier[URL Frontier]

  subgraph Frontier
    PQ[Priority Queues<br/>PageRank, freshness, type]
    PQ --> PS[Politeness Scheduler<br/>Per-host queues with delay]
  end

  Frontier --> DL[Downloader<br/>DNS cache, timeouts]
  DL --> Parser[HTML Parser]
  Parser --> Dedup[Content Dedup<br/>Checksums]
  Dedup --> Extract[URL Extractor]
  Extract --> Filter[URL Filter<br/>robots.txt, blocklist]
  Filter --> Seen{URL seen?}
  Seen -->|No| Frontier
  Seen -->|Yes| Discard[Discard]
```

The second job is politeness. Every URL for one host goes into that host's own queue, one worker drains it, and the worker waits between requests. How long to wait is a judgment call. This lesson's assumed rule of thumb, not a sourced figure, is one to two seconds between requests to the same host, and longer if the site slows down. The crawler also reads each site's robots.txt file, which says what it may fetch. Since September 2022 the format has been written down in RFC 9309, a Standards Track RFC. It says a crawler should not rely on a cached copy for more than 24 hours unless the file can't be reached. A crawler that caps how much of the file it reads must still read at least 500 kibibytes.

### Not doing the same work twice

The crawler checks for duplicates at two levels. Before a URL joins the frontier, a "URL seen?" check looks it up in a set, and the chapter names a Bloom filter or a hash table as the usual tools. A **Bloom filter** is a compact bit array that can say "seen" for a URL it has never seen, though never the reverse. So its cost is that a small share of new pages get skipped, while no page gets fetched twice. After download, a content check catches different URLs that serve the same page. The chapter says hashes or checksums help detect these copies. This lesson adds one more option that is not from the chapter: for near copies, a fingerprint where similar pages get similar values, such as a simhash.

### Traps and slow spots

Some sites generate pages forever, such as a calendar where every month links to the next. These are **spider traps**. The chapter's fix is a maximum URL length, and it notes that no single rule catches every trap. This lesson adds its own advice: cap the crawl depth per site and watch for URL patterns that repeat. Lookups in the Domain Name System (DNS), which turns a host name into an address, are slow, so the crawler caches them. Short timeouts keep one slow server from holding a worker for long. And when many crawler machines share the work, a hash of each host's name assigns it to one machine. That avoids duplicate fetches and keeps each host's politeness rules in one place.

## A notification system (example design)

Say your product sends 10 million push notifications, 1 million text messages over the Short Message Service (SMS) and 5 million emails a day, 16 million in all (invented figures). Each channel has its own providers, speed, cost and ways to fail, and the push channels have both changed under teams that weren't watching. In the table, the push rows come from Apple's and Google's documentation, while the SMS and email rows are general descriptions, not claims about any one vendor.

| Channel | Example provider | How you send | Details that shape the design |
| --- | --- | --- | --- |
| iOS push | Apple Push Notification service (APNs) | HTTP/2 request, authenticated with a signed token or with a provider certificate | Payload up to 4 KB (4,096 bytes), or 5 KB for Voice over Internet Protocol (VoIP) calls. Status 410 means the device token is no longer active |
| Android push | Firebase Cloud Messaging (FCM) | HTTP v1 API, authorized with an OAuth 2.0 access token | Error `UNREGISTERED` means the token is no longer valid and a new one is needed |
| SMS | Vonage, or another SMS provider | Web API | In general, each message costs money and delivery depends on the carrier |
| Email | An email provider | Mail protocol or web API | In general, sender reputation and bounce handling decide whether mail reaches the inbox |

The Android row is the one to ask about. Firebase's migration guide says sending through the legacy FCM APIs was deprecated on 20 June 2023, and that shutdown begins on 22 July 2024. The newer HTTP v1 API replaces the old server key with an OAuth 2.0 access token. A push service built years ago and never touched since may still depend on the old path, so it is worth asking which API yours uses. Apple made an earlier change: its documentation says APNs doesn't support the legacy binary protocol as of 31 March 2021, so senders must use the HTTP/2 interface. Apple's service gives you two ways in: a signed token, where one token can serve all of your apps, or a separate certificate for each app.

### One queue per channel

The core idea of this example design is that each channel gets its own message queue and its own pool of workers. A text message waits on carrier networks, while a push request usually returns much faster. In one shared queue, a slow SMS provider would hold up every push behind it. With separate queues, the SMS backlog grows on its own and push keeps flowing.

```mermaid
flowchart TD
  Svc[Service / Trigger] --> NS[Notification Service]
  NS --> Valid[Validation & templating]
  Valid --> Cache[User preference cache]
  Cache --> MQ1[Push Queue]
  Cache --> MQ2[SMS Queue]
  Cache --> MQ3[Email Queue]
  MQ1 --> PW[Push Workers<br/>APNS / FCM]
  MQ2 --> SW[SMS Workers<br/>SMS provider]
  MQ3 --> EW[Email Workers<br/>email provider]
  PW --> Track[Event Tracking]
  SW --> Track
  EW --> Track
```

Messages come from stored, versioned templates such as `Your order {{order.id}} has shipped`, filled in with each user's data at send time. Templates let you translate, test two wordings against each other, and change copy without a code release.

### Limits, retries and clean-up

A bug or a badly set campaign can send millions of people the same message several times, and that is a quick way to get your app's notifications turned off. So the system applies limits at three levels. Each user gets a cap per channel, such as three marketing pushes an hour (an invented setting). Each campaign gets a total budget. And each provider has limits of its own. APNs returns status 429 when "too many requests were made consecutively to the same device token". FCM returns `QUOTA_EXCEEDED` when the sending limit for a target is exceeded. The rate limiter itself is the building block from [Core building blocks](./core-building-blocks.md).

Sends fail all the time, so the retry plan matters as much as the happy path. Retry with exponential backoff, for example after 1, 2, 4 and 8 seconds, up to a ceiling. After a set number of tries, move the message to a **dead-letter queue**, a holding queue where failed messages wait for a person or a repair job. When APNs answers 410 or FCM answers `UNREGISTERED`, delete that device token, because every later send to it is wasted. A hard email bounce, such as an address that doesn't exist, should suppress the address for good, while a soft bounce, such as a full mailbox, can be retried. And give every notification an idempotency key, so a retry after a lost acknowledgement doesn't reach the user twice. [Traffic, caching, APIs and storage choice](./traffic-caching-apis-and-storage-choice.md) covers how idempotency keys work.

The system records each message as it moves from created to queued, sent, delivered, opened and clicked. "Delivered" exists only where the provider reports it, so don't compare delivery rates across channels as if they meant the same thing.

## A news feed (reference design)

Each user sees a timeline of posts from the accounts they follow. The hard case is an account with 5 million followers that posts during the evening peak. How do you get that post into 5 million feeds quickly, without the rest of the system grinding to a halt?

There are two basic answers, and each one pays in a different place. **Fan-out on write** copies the post's ID into every follower's feed cache the moment it is posted. Reading a feed is then one cache lookup, which is fast. Writing costs one copy per follower, though, and you also build feeds for followers who never open the app. **Fan-out on read** does nothing at post time. When a user opens the app, the system fetches recent posts from everyone they follow, merges them and ranks them. Writing is cheap, and reading is slow for someone who follows thousands of accounts.

The chapter's design mixes the two. Most accounts use fan-out on write. Accounts above a follower threshold, the celebrities, skip it, and their posts are pulled and merged in when a follower opens the feed. The threshold is a setting your team chooses, and the worked example shows what the mix saves with its invented numbers: mostly the size of write bursts and the width of each read, more than the daily total. The price of the hybrid is two code paths and a merge step on every read. What the work costs in money is covered in [Economics of infrastructure](../technical-product-sense/economics-of-infrastructure.md).

```mermaid
flowchart TD
  subgraph "Fanout on Write (normal users)"
    P1[User posts] --> FW[Fanout Service]
    FW --> SG[Social Graph<br/>get followers]
    SG --> FW
    FW --> FC1[Follower 1 feed cache]
    FW --> FC2[Follower 2 feed cache]
    FW --> FCN[Follower N feed cache]
  end

  subgraph "Fanout on Read (celebrities)"
    FR1[Feed request] --> Fetch[Fetch Service]
    Fetch --> CP[Celebrity posts store]
    Fetch --> Merge[Merge with cached feed]
  end
```

When a user posts, the post is saved and the fan-out service asks the social graph who follows the author. The post ID then goes into each follower's feed cache. If the author is over the threshold, that step is skipped. When a user opens the feed, the system reads their cached list of post IDs and fetches recent posts from the celebrities they follow. It merges and ranks the two, then fills in each post's text, images and author details from other caches.

The chapter's design splits that caching into five layers and says what each one stores. The reasons for keeping them apart in the table are this lesson's design reasoning, and running each layer with its own cluster, eviction rule and expiry time is one way to act on them. Treat it as one sensible layout, not a description of how any particular company runs its feed.

| Cache layer | What it holds | Why it stays separate |
| --- | --- | --- |
| **News feed** | The list of post IDs for each user | Every feed load reads it |
| **Content** | Post bodies and metadata | Large objects that age differently from ID lists |
| **Social graph** | Who follows whom | Read on every fan-out, and changes rarely |
| **Action** | Whether a user liked or replied to a post | Changes often, so it shouldn't push out content |
| **Counters** | Like, reply and follower counts | Written constantly, and often fine to approximate |

Mixing them in one cache lets the busiest data push out the data that changes least, and hit rates fall for everything.

## Worked example: what the hybrid feed actually saves

*An invented example: the accounts, rates and keys are invented, and the results are script output from `fanout.py`, `stampede.py` and `estimator.py` in `system-design/code/`.*

**Feed fan-out.** Take 100 million accounts, of which 10 million open the feed on a given day, 30 times each. Followers here are follow edges, so one account can follow many others, and no account has more followers than there are accounts. 990,000 regular accounts have 200 followers and post twice a day. 9,000 popular accounts have 50,000 followers and post three times a day. 100 celebrities have 5 million followers and post five times a day. That is 198M + 450M + 500M = 1,148M follow edges, or 11.48 follows per account on average, 5 of them celebrities. The celebrity threshold is 1 million followers.

| Strategy | How it adds up | Operations per day |
| --- | --- | --- |
| Fan-out on write for everyone | 990,000 × 200 × 2 + 9,000 × 50,000 × 3 + 100 × 5,000,000 × 5 = 396M + 1,350M + 2,500M | about 4.25 billion feed writes, and 58.9% of them come from the 100 celebrities |
| Fan-out on read for everyone | 10,000,000 readers × 30 reads × 11.48 follows | about 3.44 billion lookups |
| Hybrid, with celebrities pulled | 396M + 1,350M pushed, plus 10,000,000 × 30 × 5 = 1,500M pulled | about 3.25 billion |

On total work the three are close. The hybrid does about 1.31 times less than pure push (4,246 ÷ 3,246) and about 1.06 times less than pure pull (3,444 ÷ 3,246). So with these inputs the case for the hybrid isn't the daily total. It is the shape of the work. Under pure push, one celebrity post means 5,000,000 feed writes in one burst, while under the hybrid the biggest burst from any post is 50,000. Under pure pull, every feed open merges the posts of 11.48 accounts on average, while the hybrid reads one ready-made feed plus the recent posts of about 5 celebrities. Change the inputs and the totals move, which is why the threshold should come from your real follower counts and read rates rather than from this table.

**Cache stampede.** A hot key expires while 1,000 requests are waiting for it. Done naively, that is 1,000 database reads at once. With request coalescing, one request refills the cache while the others wait, so the database sees 1 read. A second trap is expiry that lines up. 5,000 keys created together with the same 600-second time to live (TTL) all expire in the same second. Add up to 20% random jitter to each TTL, and in this run, with a fixed random seed, the busiest second has 59 expiries.

**Short codes.** Seven Base62 characters give 62^7 = 3,521,614,606,208 codes. At 100 million new links a day, that is 3,521,614,606,208 ÷ 100,000,000 ≈ 35,216 days, and 35,216 ÷ 365.25 ≈ 96.4 years.

## The tradeoffs, with their costs

- **301 against 302:** A 301 saves you traffic, and you pay with clicks you can't count. A 302 counts every click, and you pay to serve every one.
- **Hashed codes against ID-based codes:** Hashing needs no ID service, and you pay with a collision check on every write. IDs never collide, and you pay with an extra service and codes that are easy to guess.
- **Politeness against freshness:** Waiting between requests keeps you from being blocked, and you pay with a slower, staler crawl.
- **A Bloom filter against an exact set:** The filter saves memory, and you pay by never fetching a few pages it wrongly thinks it has seen.
- **Separate channel queues against one queue:** Separate queues keep a slow channel from blocking a fast one, and you pay with more queues and workers to run.
- **Hybrid fan-out against one strategy:** The hybrid removes the huge write bursts and keeps reads narrow, and you pay with two code paths, a merge on every read and a threshold to tune.
- **Separate cache layers against one cache:** Separate layers protect hit rates, and you pay with more clusters to run and watch.

## Under the hood

- `fanout.py` counts the daily cost of fan-out on write, fan-out on read and a hybrid, for an invented and consistent population of accounts, and the largest write burst from one post.
- `stampede.py` counts database reads when a hot key expires, with and without request coalescing, and shows how random jitter on the time to live spreads expiry.
- `estimator.py` gives the Base62 numbers for the URL shortener.

```python
def hybrid_cost(accounts):
    pushed = sum(f * p for _, f, p in accounts if f < THRESHOLD)                       # copy into feeds
    pulled = DAILY_READERS * READS_PER_READER_PER_DAY * follows_per_account(accounts, True)  # merge at read time
    return pushed + pulled
```

## Where it goes wrong

- **Collisions pile up.** With hashed codes, a busy shortener spends more and more writes on retries. This lesson's assumed rule of thumb is to switch to ID-based codes once retries pass about 1% of writes.
- **A hot link expires.** Thousands of redirects miss the cache at once and land on the database. Coalesce the refills and add jitter to expiry times.
- **The crawler gets blocked.** A bug in the per-host delay sends a burst of requests, and sites block your address range. Watch requests per host and stop a host's queue when it crosses a hard limit.
- **The crawler loops forever.** A calendar or session-ID URL generates endless pages. Set a maximum URL length, and, as this lesson's own advice, cap depth per site and detect repeating URL patterns.
- **Everyone gets notified at once.** A "service restored" message goes to every user in the same minute and overwhelms the provider. Spread the sends over a window.
- **A user gets the same message twice.** A retry without an idempotency key sends again after a lost acknowledgement.
- **Dead tokens pile up.** The system keeps sending to device tokens that APNs or FCM has already rejected, which wastes quota and invites throttling.
- **Android push rests on a retired API.** A sender still on the legacy FCM API depends on APIs that Firebase deprecated in 2023, with shutdown beginning in July 2024. Check which API your service calls, and check Firebase's current status before relying on the legacy API.
- **A celebrity post slows feeds.** Even with the hybrid, merging celebrity posts at read time can push feed latency up at peak. Some designs cache each celebrity's recent posts so the merge reads one hot list.
- **Unfollowed posts keep appearing.** The social graph cache still lists the follow, so the posts show until the entry expires.

## What to do next

- [ ] Ask which redirect code your short links send, and who downstream depends on the click counts.
- [ ] Check that short codes come from an ID service, or that someone watches the collision rate.
- [ ] Check that the crawler honours robots.txt, keeps per-host delays and limits URL length or crawl depth.
- [ ] Ask your team: "If our SMS provider stalls for an hour, what happens to push and email?" The answer should be that nothing happens to them.
- [ ] Ask which FCM API your Android push uses, and whether APNs uses a token or a certificate, including when the certificate expires.
- [ ] Check that per-user notification caps exist, and that dead device tokens are removed on 410 or `UNREGISTERED`.
- [ ] Ask what the celebrity threshold is for the feed, and what data it came from.
- [ ] Ask for the 99th-percentile feed load time, and compare it with what the product promises.

## Related lessons

- [Core building blocks](./core-building-blocks.md) covers the rate limiter, consistent hashing and the ID generator these designs use.
- [Traffic, caching, APIs and storage choice](./traffic-caching-apis-and-storage-choice.md) covers cache failures and idempotency keys.
- [Economics of infrastructure](../technical-product-sense/economics-of-infrastructure.md) prices fan-out and the other scaling steps.
- [Real-time systems](./real-time-systems.md) applies the queue-and-worker pattern to chat, and fan-out to group messages.
- [Data infrastructure](./data-infrastructure.md) covers the message queues under notifications and feeds.
- [Social and media systems](./social-and-media-systems.md) covers the social graph and ranking behind a feed.
- [Foundations and framework](./foundations-and-framework.md) covers the estimation used to size these systems.

## Sources

- [*Design a URL shortener*](https://bytebytego.com/courses/system-design-interview/design-a-url-shortener), a chapter of the *System Design Interview* course at ByteByteGo, which ByteByteGo's own listing, ["System Design Interview Books: Volume 1 vs Volume 2"](https://blog.bytebytego.com/p/system-design-interview-books-volume), places in Volume 1 (listing as of 2026-12-23): the 10:1 ratio, 100 million links a day, 365 billion records, 36.5 TB and the `zn9edcu` example, as of 2026-12-16.
- [*Design a web crawler*](https://bytebytego.com/courses/system-design-interview/design-a-web-crawler), another chapter of the same course, which the same listing places in Volume 1: a billion pages a month, the frontier and the "URL seen?" check, as of 2026-12-16.
- [*Design a news feed system*](https://bytebytego.com/courses/system-design-interview/design-a-news-feed-system), another chapter of the same course, which the same listing places in Volume 1: the hybrid fan-out and the five cache layers, as of 2026-12-16. The notification chapter was not reachable online, and this lesson takes no figures from it. The opened chapter pages name no author, so this lesson credits none.
- Roy Fielding, Mark Nottingham and Julian Reschke, [*HTTP Semantics*](https://www.rfc-editor.org/rfc/rfc9110.html), RFC 9110, June 2022, sections 15.4.2 and 15.4.3: what 301 and 302 mean, and 301 being heuristically cacheable, as of 2026-12-16.
- Martijn Koster, Gary Illyes, Henner Zeller and Lizzi Sassman, [*Robots Exclusion Protocol*](https://www.rfc-editor.org/rfc/rfc9309.html), RFC 9309, September 2022: the 24-hour cache rule and the 500-kibibyte parsing minimum, as of 2026-12-16.
- Apple Developer, [*Sending notification requests to APNs*](https://developer.apple.com/documentation/usernotifications/sending-notification-requests-to-apns): HTTP/2, token or certificate authentication, and the payload limits, as of 2026-12-16; no legacy binary protocol support as of 31 March 2021, as of 2026-12-17.
- Apple Developer, [*Establishing a token-based connection to APNs*](https://developer.apple.com/documentation/usernotifications/establishing-a-token-based-connection-to-apns) and [*Establishing a certificate-based connection to APNs*](https://developer.apple.com/documentation/usernotifications/establishing-a-certificate-based-connection-to-apns): one token across apps, or a certificate per app, as of 2026-12-16.
- Apple Developer, [*Handling notification responses from APNs*](https://developer.apple.com/documentation/usernotifications/handling-notification-responses-from-apns): status 410 and 429, as of 2026-12-16.
- Firebase, [*Migrate from legacy FCM APIs to HTTP v1*](https://firebase.google.com/docs/cloud-messaging/migrate-v1): deprecation on 20 June 2023, shutdown from 22 July 2024, and OAuth 2.0 access tokens in place of the server key. The web page returned an error, and the facts were read from Firebase's own plain-text copy at [migrate-v1.md.txt](https://firebase.google.com/docs/cloud-messaging/migrate-v1.md.txt), as of 2026-12-16.
- Firebase, [FCM `ErrorCode` reference](https://firebase.google.com/docs/reference/fcm/rest/v1/ErrorCode.md.txt): `UNREGISTERED` and `QUOTA_EXCEEDED`, as of 2026-12-16.
- Vonage, [SMS API overview](https://developer.vonage.com/en/messaging/sms/overview), as of 2026-12-16.
- The opening is an illustration, not a real event. The worked example's inputs are invented, and its results are script output from `system-design/code/`. The short-code day and year counts are arithmetic with a 365.25-day year.
