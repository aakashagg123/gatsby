# Real-time systems

*Part of [System design for the technical PM](./README.md)*

*Last reviewed: 2026-12 · Volatility: stable*

<!-- voice: human -->

A user on a train types "running late, start without me" and taps send just as the train enters a tunnel (an invented example). The app spins, so they tap send again. When the train comes out, their friend either sees the message twice, or sees nothing for two minutes and then both copies at once. Nothing crashed. Nobody had decided how the chat system should retry a send, put messages in order, or catch a phone up after it went quiet.

In these products, speed and correctness are the feature. A chat message that takes three seconds feels broken, a suggestion that arrives after the user finished typing is useless, and a video that stalls loses the viewer. This lesson walks through three designs. The chat system and the video platform are reference designs drawn from chapters of the *System Design Interview* books listed by ByteByteGo, and the search autocomplete design is the lesson's own example. Every scale figure is an assumption for teaching, not a measurement of a real company. By the end you should be able to set a latency budget for each interaction and size for open connections, not only for requests. You should also know the questions that catch duplicate messages and leaky upload links before users do.

## A chat system (reference design)

Say you are building messaging for 50 million daily active users, with one-to-one chats, groups of up to 500 members (an invented cap), online indicators and message history. The basic problem is that the web's request-and-response model only lets the client ask. Chat needs the server to push a message to a phone the moment it arrives.

### Getting messages to the phone

There are three ways to fake or build a server push, and they cost very different amounts.

With **polling**, the client asks "anything new?" every few seconds and the server answers at once, usually with nothing. It is simple and works everywhere. If all 50 million users were online and polling every 3 seconds, that would be about 16.7 million requests a second, nearly all of them empty. A message could still wait up to 3 seconds to be seen.

With **long polling**, the client asks and the server holds the request open until a message arrives or a timeout passes, then the client asks again. Empty answers mostly go away and delivery gets faster. Each cycle is still a fresh request, though. And the server holding a user's open request may not be the one that received their message, so servers have to coordinate.

A **WebSocket**, defined in RFC 6455 in December 2011, starts as an ordinary web request that asks to upgrade, then stays open so both sides can send at any time. After that, each message travels in a frame with a header of 2 to 14 bytes. The size depends on the message length, and on the 4-byte masking key that every frame from client to server must carry. Compare that with a full set of request headers on every poll. The cost moves to the servers, which now hold state. Each connection lives on one machine, load balancing has to keep it there, and restarting a machine drops everyone on it. This lesson's view is that WebSocket is the sensible default for chat, with a fallback for the networks that block it.

The figure shows how the design fits together, for a one-to-one message and for a group.

```mermaid
flowchart LR
  subgraph "Polling"
    P1[Client] -->|"Any messages? (every 3s)"| P2[Server]
    P2 -->|"No / Yes + data"| P1
  end

  subgraph "Long Polling"
    LP1[Client] -->|"Any messages?"| LP2[Server]
    LP2 -.->|"Hold until message or timeout"| LP1
  end

  subgraph "WebSocket"
    WS1[Client] <-->|"Persistent full-duplex"| WS2[Server]
  end
```

### Two tiers: stateless and stateful

The design splits the work in two. Logging in, profiles and group management are ordinary stateless web services behind a load balancer, backed by a relational database, and any server can answer any request. The chat servers are different, because each one holds the open connections of the users assigned to it and must know where everyone else is connected. A service-discovery layer, Apache ZooKeeper in the chapter's design, keeps the list of chat servers and picks one for each new client by load and location.

```mermaid
flowchart TD
  Client[Client apps] <-->|WebSocket| CS[Chat Servers<br/>stateful]
  Client -->|HTTP| SL[Stateless Services<br/>auth, profile, group mgmt]
  SL --> DB[(Relational DB)]
  CS --> KV[(KV Store<br/>chat history)]
  CS --> MQ[Message Queue]
  SL --> SD[Service Discovery<br/>Zookeeper]
  SD --> CS
```

### Storing the history

Message history has a particular shape. Recent messages are read all the time, old ones rarely, and messages are appended rather than changed. The volume adds up fast, too: if each of the 50 million users sends 40 messages a day (another invented figure), that is 2 billion new messages a day. The chapter's design keeps history in a key-value store, with HBase and Cassandra as examples. For one-to-one chats the key is the message ID, which grows with time like the Snowflake IDs in [Core building blocks](./core-building-blocks.md). For group chats it is the pair (channel ID, message ID). "Show the latest 50 messages" then becomes one short scan of neighbouring keys. The cost is that the store answers the questions you planned for and little else. A new kind of query, such as search across all chats, needs its own index.

### Sending, groups and catching up

For a one-to-one message, the sender's chat server gives it a message ID, stores it, and looks up which chat server holds the recipient. It passes the message there through an internal queue, and that server pushes it down the recipient's connection. If the recipient is offline, the message waits in storage and a push notification goes out through the [notification system](./web-scale-services.md).

In the chapter's design, a group message is copied into each member's inbox, and connected members get it pushed. A variation, which is this lesson's own and not the chapter's, stores the message once and puts only a reference in each inbox. Either way it is fan-out on write, the same idea as the [news feed](./web-scale-services.md), and it is why the design caps group size. The chapter notes that WeChat caps groups at 500 members, and with groups that small the copying is cheap. A broadcast channel with millions of followers would switch to fan-out on read.

When a phone reconnects after a tunnel, a network switch or a server restart, it sends the highest message ID it has seen. The server returns everything newer, and because IDs follow time, that is again a simple scan. The send side needs one more idea, which the worked example below walks through. Each send carries an ID the phone made up, so the server recognises a retried send and doesn't store it twice. That is the fix for the train in the opening.

### Who is online

Showing who is online sounds trivial and turns out to be expensive, because phones lock, switch networks and drop into the background all day. In this design each client sends a heartbeat every 5 seconds, and the server marks a user offline after 30 seconds of silence. Those are example settings, and the chapter says its own 30 seconds was picked arbitrarily. A shorter timeout makes the dot more honest and costs more heartbeats. Each status change is published to the user's friends, so a user with 500 friends online triggers 500 updates. For large groups, the chapter suggests, as a possible solution, fetching online status only when a user enters a group or refreshes the friend list, rather than pushing every change.

```mermaid
flowchart TD
  UC[User Client] -->|heartbeat every 5s| PS[Presence Service]
  PS -->|status change| PubSub[Pub/Sub Channel]
  PubSub --> F1[Friend 1's chat server]
  PubSub --> F2[Friend 2's chat server]
  PubSub --> FN[Friend N's chat server]
```

## Search autocomplete (example design)

This section is the lesson's own example design. The books' autocomplete chapter could not be checked, so treat every setting here, from the five stored completions to the weekly rebuild, as an assumption to replace with your own. As a user types into a search box, show the five best completions within 100 milliseconds (an invented target). Assume 10 million daily users, each typing 5 searches of 6 characters a day, which is 300 million keystrokes. Spread evenly, that is 300,000,000 ÷ 86,400 ≈ 3,470 requests a second. Searches bunch into a few busy hours, so assume a peak of about 48,000 a second, roughly 14 times the average. That peak factor is invented too, and your own traffic logs should replace it.

### A tree of prefixes with the answers stored inside

A **trie** is a tree where each step down adds one character, so the path from the top to a node spells a prefix. Finding "din" means walking d, then i, then n, which takes as many steps as the prefix has characters. Collecting every word below that node would be far too slow, because there could be millions. So this example design stores the top five completions at every node, ready to return. A lookup becomes a short walk plus reading a stored list. The cost is memory, and the fact that the stored lists are expensive to keep current, so the trie is rebuilt on a schedule rather than updated on every search.

```mermaid
flowchart TD
  Root["(root)"] --> D["d<br/>top-5: dinner, disney, dinosaur, dine, direct"]
  D --> DI["di<br/>top-5: dinner, disney, dinosaur, dine, direct"]
  DI --> DIN["din<br/>top-5: dinner, dinosaur, dine, dining, dingo"]
  DI --> DIS["dis<br/>top-5: disney, discover, discount, discuss, display"]
  DIN --> DINN["dinn<br/>top-5: dinner, dinnerware, dinning, ..."]
  DIN --> DINO["dino<br/>top-5: dinosaur, dino, dinosaurs, ..."]
```

### One service builds, one service answers

The work splits into a data-gathering service that runs offline and a query service that answers keystrokes. The gathering side runs weekly in this example, an assumed schedule. It counts queries from the logs, ranks them, builds a new trie and saves a snapshot to object storage. The query side loads the latest snapshot into memory on each trie server and answers from there. If the trie is too big for one machine, it is split by prefix range. The ranges come from measured traffic rather than the alphabet, because far more searches start with "s" than with "x". Splitting by a hash of the prefix spreads load more evenly, but it scatters related prefixes across machines.

```mermaid
flowchart TD
  subgraph "Data Gathering Service (offline)"
    QL[Query Logs] --> Agg[Aggregator<br/>weekly batch]
    Agg --> TB[Trie Builder]
    TB --> Snap[Trie Snapshot<br/>to object storage]
  end

  subgraph "Query Service (online)"
    User[User keystroke] --> API[API Server]
    API --> Cache[Browser/CDN cache]
    Cache -->|miss| TS[Trie Servers]
    TS --> Snap
  end
```

A weekly rebuild is a cost choice, and it means a breaking news term can be missing from suggestions for days. You can accept that lag, since full search still works. You can run a streaming pipeline, for example with Kafka and Flink, that spots sudden spikes and injects hot terms between rebuilds. Or you can keep a small overlay of hot terms that is rebuilt more often, say hourly (an assumed setting), and merged with the weekly trie at query time. Each step toward freshness adds a pipeline someone has to run.

### Most of the speed comes from the browser

The cheapest request is the one never sent. **Debouncing** means the browser waits a moment after the last keystroke before asking, so a fast typist doesn't send a request for every letter. Results for a prefix change slowly, so the browser can cache them with a header such as `Cache-Control: max-age=3600`, an illustrative one hour. And when the user types "di" before the answer for "d" comes back, the page cancels the older request. Browsers support this with the `AbortController` interface, which can abort a `fetch` request. This lesson's assumed rule of thumb is a wait of 50 to 100 milliseconds. As an illustrative, assumed figure, these steps together might cut server requests by 80% or more, compared with one request per keystroke. Nothing here measures that, so measure your own.

## A video platform (reference design)

Say your platform takes 500,000 uploads and serves 200 million views a day (invented figures). Four jobs have to scale separately: taking uploads, converting video into many formats, storing it, and streaming it.

### Uploads go straight to storage

An upload splits into two paths. The metadata goes to a metadata service and is saved quickly, so the video page can show "processing" right away. The video chapter's example metadata is the file name, size and format, and this lesson adds title, description and tags as its own example. The video file goes to storage and then into the slow, compute-heavy conversion pipeline.

```mermaid
flowchart TD
  User[Creator uploads] --> UP[Upload Service]
  UP --> VS[Video Storage<br/>original file]
  UP --> MD[Metadata Service]
  MD --> MDB[(Metadata DB<br/>e.g. file name, size, format)]
  MD --> MDC[Metadata Cache]
  VS --> TC[Transcoding Pipeline]
  TC --> TS[Transcoded Storage<br/>multiple resolutions]
  TS --> CDN[CDN Distribution]
```

Large files shouldn't pass through your application servers. Pre-signed uniform resource locators (URLs) let the client upload directly to object storage instead. A **pre-signed URL** is a link that carries a signature allowing one operation on one object for a limited time. The client asks your API for an upload link, and the API signs one for a single object key. The client uploads with it, and the storage service raises an event that starts processing. The client never sees your storage credentials.

Amazon S3's documentation says a pre-signed URL can be used multiple times, up to its expiry time. It is a bearer token, so anyone who holds the link can use it until then, and an upload to a key that already holds an object replaces that object. You choose the expiry. The S3 console allows 1 minute to 12 hours. The command-line tools and software development kits allow up to 7 days, when signing with a long-term user's credentials under Signature Version 4. A link signed with temporary credentials dies when those credentials do. So if you need "one upload per link", build it yourself. Give each upload its own random key, keep the expiry short, and process only the first completed upload for that key. A bucket policy can also reject signatures older than an age you set.

### Conversion runs as a graph of tasks

Converting a raw upload into many formats, sizes and bit rates, which is called **transcoding**, is a graph of dependent tasks rather than one job. A preprocessor checks the file and cuts it into groups of pictures (GOPs), short runs of frames that can each be decoded on their own. Many workers can then encode pieces of one video at once. A scheduler works out which tasks depend on which. Each resolution can be encoded in parallel, audio runs alongside video, and combining them waits for both. A resource manager hands tasks to workers. One example placement policy, not from the chapter, is to give the heaviest encodes to machines with graphics processors. The workers themselves are stateless: they take a task from a queue, process it and write the output.

```mermaid
flowchart TD
  Raw[Original video, example ladder - illustrative] --> PP[Preprocessor<br/>split into GOPs]
  PP --> V1[Video encoding<br/>360p H.264]
  PP --> V2[Video encoding<br/>720p H.264]
  PP --> V3[Video encoding<br/>1080p H.264]
  PP --> V4[Video encoding<br/>4K H.265]
  PP --> A1[Audio encoding<br/>AAC]
  PP --> A2[Audio encoding<br/>Opus]
  V1 --> Merge[Muxer<br/>combine audio + video]
  V2 --> Merge
  V3 --> Merge
  V4 --> Merge
  A1 --> Merge
  A2 --> Merge
  Merge --> Thumb[Thumbnail generation]
  Merge --> WM[Watermark / DRM]
  WM --> QC[Quality check]
  QC --> Store[Transcoded storage]
```

### Streaming adapts to the viewer's connection

Viewers range from a television on fibre to a phone on a weak mobile signal, so a single bit rate is wrong for most of them. With **adaptive bitrate streaming**, the video is encoded at several quality levels and each level is cut into segments a few seconds long. The player fetches one segment at a time and picks the level that fits its current bandwidth. When the signal drops, the next segment comes at lower quality instead of the video stalling.

| Protocol | From | What the source says |
| --- | --- | --- |
| **HTTP Live Streaming (HLS)** | Apple | RFC 8216 (August 2017, informational) splits the manifest in two: a master playlist offers variant streams at different bit rates, and each variant has its own media playlist listing its segments. Segments can be MPEG-2 transport streams or fragmented MP4. Apple describes HLS as sending live and on-demand audio and video to Apple devices and PCs from ordinary web servers and content delivery networks |
| **MPEG-DASH** (Dynamic Adaptive Streaming over HTTP) | The Moving Picture Experts Group (MPEG) | ISO/IEC 23009, a suite of standards for streaming over existing web infrastructure. Part 1 defines the media description and segment formats |

Both work the same way. A manifest file lists the quality levels and the address of every segment, and the player downloads segments over ordinary HTTP, so no special streaming servers are needed. In HLS that manifest is the master playlist plus one media playlist per variant.

### Popular videos at the edge, rare ones at the origin

Views pile up on a small share of videos, while a long tail of videos is watched rarely. The popular ones are copied to content delivery network (CDN) servers near viewers, which cuts latency and keeps load off the origin. A video watched once a month stays on origin storage, because keeping it on every edge would cost more than it saves. When a rare video suddenly takes off, the edge fetches it from the origin on the first request and keeps it from then on.

```mermaid
flowchart LR
  subgraph "Popular content (head)"
    CDN[CDN Edge Servers<br/>worldwide]
  end
  subgraph "Long-tail content"
    Origin[Origin Servers<br/>centralized storage]
  end
  Viewer[Viewer] -->|popular video| CDN
  Viewer -->|rare video| Origin
  Origin -->|on first request| CDN
```

Video is expensive, so a few habits save real money. Don't encode above the source: a 360p upload needs no 4K version. Encode the resolutions your viewers watch most first and queue the rest, using your own viewing data to decide which those are. Place content only in the regions where people watch it. And move old, rarely watched files to a colder, cheaper storage class, keeping the original and the popular versions close at hand.

## Worked example: a lost ack and an offline phone

*An invented example: the messages are invented, and the results are script output from `chat_sync.py` in `system-design/code/`.*

A user sends "hi" with the client message ID `m-1`. The server stores it as message 1, but the acknowledgement is lost on the way back, so the app sends "hi" again with the same ID. The server finds `m-1` already stored, answers with sequence number 1 and stores nothing new. The recipient's phone receives message 1 and then goes offline. Two more messages, "are you there?" and "call me", are sent while it is away. When that phone reconnects, it says "I last saw message 1" and gets messages 2 and 3. The log holds 3 messages, no message was lost and none was stored twice.

Two ideas do all the work here: a sequence number per conversation, and a send that is safe to repeat because it carries its own ID. With both in place, the app in the opening can retry as often as the tunnel demands.

## The tradeoffs, with their costs

- **WebSocket against polling:** Open connections give fast delivery with little overhead per message, and you pay with stateful servers that are harder to balance, deploy and restart.
- **A short heartbeat timeout against a long one:** A short timeout keeps the online dot honest, and you pay with more heartbeat traffic and battery.
- **Fan-out on write for groups against on read:** Copying to each inbox makes reads cheap, and you pay with a group size cap.
- **Stored top-five lists against computing at query time:** Stored lists make lookups fast, and you pay with memory and stale suggestions between rebuilds.
- **Weekly rebuilds against a streaming pipeline:** Weekly is cheap, and you pay with days of lag on trending terms. Streaming is fresh, and you pay with another system to run.
- **Long upload links against short ones:** Long expiry is kinder to slow connections, and you pay with a longer window for anyone holding the link.
- **Edge caching for everything against the head only:** Caching everything makes every first view fast, and you pay to store videos almost nobody watches.

## Under the hood

The file is `system-design/code/chat_sync.py`. A conversation is an append-only log. Each message gets the next sequence number. A retried send carries the same client message ID, so it is not stored twice. A phone that was offline asks for everything after the last sequence number it saw.

```python
def send(self, client_msg_id, text):
    if client_msg_id in self.seen:
        return self.seen[client_msg_id]          # a retry: return the original position
    seq = len(self.log) + 1
    self.log.append((seq, client_msg_id, text))
    self.seen[client_msg_id] = seq
    return seq
```

## Where it goes wrong

- **A chat server restarts.** Every client on it drops at once and reconnects at once, which can swamp the other servers. Drain a server before shutdown: stop taking new connections, tell clients to move, then stop.
- **Messages show out of order.** Messages that pass through different servers or queue partitions can arrive out of order. Order the display by server-assigned IDs, never by the phone's clock.
- **The online dot lies.** A phone loses signal for 20 seconds, under a 30-second timeout, so the user looks online while messages queue up.
- **Suggestions go stale.** A big story breaks and autocomplete doesn't know it for a week, unless there is a hot-term path.
- **The trie outgrows memory.** Lookups fall back to disk and latency jumps, which can break the 100-millisecond budget once network time is added.
- **Transcoding backs up.** A burst of uploads, say ten times normal, leaves videos processing for hours. Autoscale the workers, with a spending cap, because unbounded scaling turns into a large cloud bill.
- **The edge cache expires everywhere at once.** All edges ask the origin for the same popular video together. Add jitter to expiry times, or let one request fetch while the others wait.
- **The picture flickers.** A player that switches quality on every small change in bandwidth looks worse than one that stays put. Require a change to hold for several segments before switching.
- **An upload link leaks.** Someone reuses a long-lived pre-signed URL to overwrite an object before it expires.

## What to do next

- [ ] Write a latency budget for each interaction: a one-to-one message, a group message, a presence change, a suggestion and the start of a video.
- [ ] Ask your team: "If a phone resends a message after a lost acknowledgement, how does the server know it's a repeat?" Look for a client message ID.
- [ ] Check that chat connections have a fallback for networks that block WebSocket, and that servers drain before a deploy.
- [ ] Ask what the maximum group size is, and what changes above it.
- [ ] Ask how often autocomplete rebuilds, and how a trending term gets in sooner.
- [ ] Check that the browser debounces keystrokes, caches results and cancels stale requests.
- [ ] Ask how long upload links live, whether each upload gets its own key, and what stops a second upload to the same link.
- [ ] Check that the player waits several segments before changing quality.

## Related lessons

- [Core building blocks](./core-building-blocks.md) covers time-ordered IDs and the consistent hashing used to place connections.
- [Web-scale services](./web-scale-services.md) covers the notification system for offline users and the fan-out behind group messages.
- [Latency, scale and performance](../technical-product-sense/latency-scale-performance.md) explains latency budgets from the product side.
- [Location and geo services](./location-and-geo-services.md) uses the same WebSocket and pub/sub pattern for live locations.
- [Social and media systems](./social-and-media-systems.md) covers video processing and delivery at a larger scale.
- [Storage and sync](./storage-and-sync.md) covers object storage and resumable uploads.
- [Data infrastructure](./data-infrastructure.md) covers the queues and streams that feed chat and autocomplete.

## Sources

- Ian Fette and Alexey Melnikov, [*The WebSocket Protocol*](https://www.rfc-editor.org/rfc/rfc6455.html), RFC 6455, December 2011, as of 2026-12-16. Sections 5.1 and 5.2 give a payload length in 7, 7+16 or 7+64 bits and a masking key of 0 or 4 bytes. Every frame from client to server must be masked. The 2-to-14-byte header range is the sum of those fields: 2 bytes, plus 0, 2 or 8 for the length, plus 0 or 4 for the key.
- Amazon Web Services, [*Download and upload objects with presigned URLs*](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html), Amazon S3 User Guide, as of 2026-12-16. It covers reuse until expiry, bearer-token behaviour and replacement of an existing object. It also gives 1 minute to 12 hours in the console, up to 7 days with Signature Version 4, expiry with temporary credentials, and the `s3:signatureAge` condition.
- Roger Pantos (editor) and William May, [*HTTP Live Streaming*](https://www.rfc-editor.org/rfc/rfc8216.html), RFC 8216, August 2017, informational: master and media playlists, variant streams and segment formats, as of 2026-12-16.
- Apple Developer, [HTTP Live Streaming](https://developer.apple.com/streaming/): Apple's description of HLS, as of 2026-12-16.
- Mozilla Developer Network (MDN) Web Docs, [AbortController](https://developer.mozilla.org/en-US/docs/Web/API/AbortController): the interface and its use to abort `fetch` requests, as of 2026-12-16.
- Moving Picture Experts Group (MPEG), [MPEG-DASH](https://www.mpeg.org/standards/MPEG-DASH/): the 23009 suite of international standards and its part 1, as of 2026-12-16.
- [*Design a chat system*](https://bytebytego.com/courses/system-design-interview/design-a-chat-system), a chapter of the *System Design Interview* course at ByteByteGo, which ByteByteGo's own listing, ["System Design Interview Books: Volume 1 vs Volume 2"](https://blog.bytebytego.com/p/system-design-interview-books-volume), places in Volume 1 (listing as of 2026-12-23): the two tiers, ZooKeeper service discovery, key-value history and the heartbeat example with its arbitrary 30 seconds, as of 2026-12-16.
- [*Design YouTube*](https://bytebytego.com/courses/system-design-interview/design-youtube), another chapter of the same course, which the same listing also places in Volume 1: the upload paths, groups of pictures, the task graph and pre-signed upload links, as of 2026-12-16. The autocomplete chapter was not reachable online, and this lesson takes no figures from it. The opened chapter pages name no author, so this lesson credits none.
- The autocomplete section is the lesson's own example design. Its settings, including five stored completions, the weekly rebuild, the hot-term overlay, the snapshot in object storage and splitting by measured prefix range, are assumptions, not sourced figures.
- The opening is an illustration, not a real event. The scale figures are invented, and the worked example's results are script output from `system-design/code/chat_sync.py`.
