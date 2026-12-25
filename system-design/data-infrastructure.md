# Data infrastructure

*Part of [System design for the technical PM](./README.md)*

*Last reviewed: 2026-12 · Volatility: stable*

<!-- voice: human -->

An advertiser emails on Monday morning (an invented example). Your invoice charges them for 1,000 more clicks than their own logs show, out of about 50,000. Nobody on your team changed the billing code. What changed is that a click-counting worker crashed twice last week, and each time it restarted, it counted some clicks again. The pipeline did exactly what it was built to do, and the bill is still wrong.

This lesson is about the plumbing under products like that one. It walks through four reference designs. A **message queue** moves events from the systems that produce them to the systems that use them. A **metrics pipeline** watches your servers. An **ad click pipeline** counts events that someone pays for. An **email service** sends and receives mail at scale. All four are modelled on the topics of chapters in the *System Design Interview* books listed by ByteByteGo, "Distributed Message Queue", "Metrics Monitoring", "Ad Click Event Aggregation" and "Distributed Email Service", as [ByteByteGo's listing of the chapters](https://blog.bytebytego.com/p/system-design-interview-books-volume) names them. This lesson could not open the chapters, so it attributes nothing in them to their authors. Every scale figure and setting below is an assumption for teaching. By the end you should be able to ask where your pipeline can lose an event or count it twice, and what that costs.

## A distributed message queue (reference design) {#distributed-message-queue}

Assume a queue in the style of Apache Kafka that carries millions of messages a second. Messages are written to disk and copied to other machines, so a crash does not lose them. They are kept for days or weeks, not deleted as soon as someone reads them. Order matters, but only within a stream of related events, not across the whole system.

### Topics, partitions and consumer groups

A **topic** is a named stream of messages, such as `user-events`. Each topic is split into **partitions**, and the partition is the unit of parallel work. Inside a partition, messages sit in the order they arrived, and each gets a number called its **offset**. There is no order across partitions. So if all the events for one user must stay in order, the producer gives them the same key, and the same key always lands in the same partition.

```mermaid
flowchart LR
  subgraph Producers
    P1[Producer A]
    P2[Producer B]
  end
  subgraph "Topic: user-events"
    PA["Partition 0"]
    PB["Partition 1"]
    PC["Partition 2"]
  end
  subgraph "Consumer group: analytics"
    C1[Consumer 1<br/>reads P0]
    C2[Consumer 2<br/>reads P1, P2]
  end
  P1 --> PA
  P1 --> PB
  P2 --> PC
  PA --> C1
  PB --> C2
  PC --> C2
```

A **consumer group** is a set of workers that share the reading. Each partition goes to exactly one worker in the group, so the group reads every message once between them. In the picture, the analytics group has two workers and three partitions, so one worker reads two partitions. A second group, say for search, would read the same messages again on its own, because each group keeps its own offsets.

### The log underneath

Each partition is an append-only log on disk. New messages go to the end of the newest file, and older files never change. The original Kafka paper, by Jay Kreps, Neha Narkhede and Jun Rao in 2011, describes the log as a set of segment files of about the same size, giving 1 gigabyte (GB) as an example. Writing only at the end keeps disk writes sequential, which disks handle well. Old data is discarded once it passes the retention period.

```mermaid
flowchart LR
  subgraph "Partition 0 on disk"
    direction LR
    S1["Segment 0<br/>offsets 0-999"]
    S2["Segment 1<br/>offsets 1000-1999"]
    S3["Segment 2 (active)<br/>offsets 2000-2487"]
  end
  W["New message"] --> S3
```

### Readers pull at their own pace

In Kafka the consumer asks the broker for messages, rather than the broker pushing them out. The 2011 paper gives two reasons. Each consumer can read at the fastest rate it can sustain without being flooded, and it is easy to **rewind** a consumer to an older offset. Rewinding is what lets you fix a bug and then reprocess last Tuesday's events, or fill a new feature with history. The cost is that an idle consumer has to keep asking. Kafka softens this with the consumer setting `fetch.max.wait.ms`, the longest time the broker will hold a fetch request when there is not yet enough data, 500 milliseconds by default in the Kafka 4.4 documentation.

### Copies and acknowledgements

Each partition has one leader and some followers that copy it. The leader and the followers that are up to date form the **in-sync replica (ISR)** set. When a producer sends a message, its `acks` setting says how long it waits before treating the write as done. The Kafka 4.4 producer documentation, as of December 2026, lists three values:

| Setting | The producer waits for | What can go wrong |
|---|---|---|
| `acks=0` | nothing | The message may never have arrived, and the producer will not know |
| `acks=1` | the leader to write it | If the leader fails before a follower copies it, the message is lost |
| `acks=all` | every in-sync replica | The documentation says no loss while at least one in-sync replica stays alive |

`acks=all` is the default in those docs. It is also the slowest, because the slowest in-sync copy sets the pace.

### When consumers join or leave

When a worker joins or leaves a group, the group's partitions are moved around, which is called a **rebalance**. During the move, some partitions are not being read, so a group whose workers keep restarting can spend much of its time rebalancing. Apache Kafka 4.0, announced on 18 March 2025, made two changes worth knowing. It was the first major release to run entirely without Apache ZooKeeper, a separate coordination service that older Kafka clusters needed. It also made a new rebalance protocol, from Kafka Improvement Proposal (KIP) 848, generally available, saying it is designed to cut the downtime and delay of rebalances. Clients opt in by setting `group.protocol=consumer`, and the Kafka 4.4 consumer documentation still lists `classic` as the default. So if your team reports rebalance pauses, ask which protocol the consumers use before anyone tunes timeouts.

The same release offered early access to **share groups** (KIP-932), a way for many workers to share one topic more like a classic work queue. The Kafka 4.2.0 announcement, on 17 February 2026, called them production-ready. The latest release on Kafka's downloads page as of December 2026 is 4.4.0, released on 22 October 2026, which adds dead-letter queues for share groups.

### Delivery guarantees

| Guarantee | How | What you give up |
|---|---|---|
| **At most once** | Save the offset, then process | A crash after saving loses the message |
| **At least once** | Process, then save the offset | A crash before saving processes the message again |
| **Exactly once** | Kafka transactions, plus care outside Kafka | More setup, and it only covers what the transaction covers |

The words "exactly once" promise less than they sound. Kafka's design documentation says its transactions give exactly-once delivery when you read from Kafka topics, process, and write back to Kafka topics, with consumers set to read only committed data. For any other system, such as a database or a payment provider, it says exactly-once "generally requires cooperation" from that system. In practice that means storing the offset in the same place as the output, or making the effect safe to repeat. Otherwise Kafka gives at-least-once delivery by default. The worked example below shows what that means for money.

## Metrics monitoring (reference design) {#metrics-monitoring}

Assume 10 million metrics, such as central processing unit (CPU) use, memory, request counts and error rates. If each reports every 10 seconds, that is 1 million data points a second, or 60 million a minute, and the design plans for peaks of 100 million a minute. Dashboards look back hours or months, and alerts should fire within a minute or two of a problem.

### Pull or push

There are two ways to collect the numbers. In the **pull** model, a server scrapes each target on a timer, every 10 seconds in this design. Prometheus's documentation says it collects time series "via a pull model over HTTP". In the **push** model, an agent on each machine sends its numbers to a gateway, on the same 10-second timer here.

```mermaid
flowchart LR
  subgraph "Pull model (Prometheus)"
    PROM[Prometheus server] -->|"HTTP scrape<br/>every 10s"| T1[Target /metrics]
    PROM --> T2[Target /metrics]
    PROM --> T3[Target /metrics]
  end
  subgraph "Push model (agents)"
    A1[Agent] -->|"Push metrics<br/>every 10s"| GW[Gateway / aggregator]
    A2[Agent] --> GW
    GW --> CW[Metrics backend]
  end
```

| Question | Pull | Push |
|---|---|---|
| How are targets found? | The scraper must discover them | Targets announce themselves by sending |
| What about firewalls? | The scraper must reach every target | Agents only send outward |
| Short jobs? | A job can finish between two scrapes and never be seen | The job sends before it exits |
| Is the target alive? | A failed scrape says so | You infer it from missing data |

Each model covers the other's weak spot, so a design can mix them. Prometheus offers a Pushgateway for that, though its own guidance says the only valid use is usually the outcome of a service-level batch job. It also warns that a shared Pushgateway becomes a single point of failure, and that it keeps every series pushed to it until someone deletes it.

### A queue in front of the database

The numbers land in a **time-series database (TSDB)**, a store built for values stamped with times. This design puts a Kafka topic between the collectors and the database.

```mermaid
flowchart LR
  COLLECT[Metric collectors] --> KAFKA[Kafka<br/>metrics topic]
  KAFKA --> WRITE[TSDB writer pool]
  WRITE --> TSDB[(Time-series DB<br/>e.g., InfluxDB, Prometheus)]
  KAFKA --> ALERT[Alert evaluator]
```

The reason is timing. Metric volume jumps during a deploy, an incident or a sales peak, which are the moments you most need the data. Without the queue, the spike hits the database directly and points get dropped. With it, the queue absorbs the burst and the writers catch up at a steady rate. You pay with another system to run and a short delay before points show up.

### Keeping years of points without keeping all of them

Raw points pile up fast, so the design keeps less detail as data ages. These settings are the design's, not a rule:

| Age | Resolution | Kept as |
|---|---|---|
| 0 to 7 days | 10 seconds | Raw points |
| 7 to 30 days | 1 minute | Average, minimum, maximum |
| 30 to 365 days | 1 hour | Average, minimum, maximum |
| Over a year | 1 day | Average, minimum, maximum |

Compression does the rest. Facebook's Gorilla paper, presented at the Very Large Data Bases (VLDB) conference in 2015, describes two tricks. Timestamps usually arrive at a fixed interval, so it stores the change in the gap between them, the "delta of deltas", which is usually zero. Values usually change slowly, so it stores each value combined with the previous one by an exclusive-or (XOR), which leaves mostly zero bits. The paper reports that about 96% of timestamps compress to a single bit, and about 51% of values do too, because they equal the previous value. Together that took a point from 16 bytes to an average of 1.37 bytes, which the paper calls a 12x reduction.

### Alerts

```mermaid
flowchart LR
  RULES["Alert rules<br/>(YAML config)"]
  EVAL["Rule evaluator<br/>(every 30-60s)"]
  KAFKA2[Kafka<br/>alert events]
  NOTIFY["Notification<br/>channels"]
  RULES --> EVAL
  EVAL -->|"Rule fires"| KAFKA2
  KAFKA2 --> NOTIFY
  NOTIFY --> EMAIL[Email]
  NOTIFY --> PD[PagerDuty]
  NOTIFY --> SLACK[Slack]
```

A rule evaluator runs on a timer and checks each rule against recent data. A rule has two parts that people often mix up. The **query** asks a question of the data, for example "is the share of 5xx errors over the last five minutes above 1%?" The **hold time** says how long that must stay true before anyone is paged. In Prometheus the hold time is the `for` field of the alerting rule, not part of the query language, and the Under the hood section shows both. The design sends fired alerts through Kafka, so a slow paging service cannot hold up evaluation.

The design problem that hurts most teams here is not technical. When alerts fire too often, people learn to ignore them, and then they miss the real one. The [incidents and postmortems](../technical-product-management/incidents-and-postmortems.md) lesson covers the human side.

## Ad click aggregation (reference design) {#ad-click-aggregation}

Assume 1 billion ad clicks a day. That is 1,000,000,000 ÷ 86,400 seconds ≈ 11,574 clicks a second on average, and the design plans for peaks of about 30,000 a second. The counts feed **billing**, so a wrong number is a wrong invoice. Advertisers also want a dashboard that is no more than a minute or two behind, and analysts want history.

### Counting in stages

```mermaid
flowchart LR
  RAW["Raw click events<br/>(Kafka)"] --> MAP["Map<br/>extract (ad_id, click)"]
  MAP --> AGG["Aggregate<br/>count per ad_id<br/>per time window"]
  AGG --> REDUCE["Reduce<br/>merge partial counts"]
  REDUCE --> STORE["Aggregated store<br/>(real-time queries)"]
  REDUCE --> OLAP["OLAP warehouse<br/>(historical analytics)"]
```

The pipeline works in the style of MapReduce. The map step pulls out the fields that matter: the ad, the time, the user and the device. The aggregate step counts clicks for each ad in each time window, giving small (ad, window, count) rows. As an illustration, assume 100,000 ads that can be clicked and one-minute windows: that is at most 100,000 × 1,440 = 144 million rows a day against 1 billion raw clicks, and fewer in practice, because most ads get no click in most minutes. The reduce step merges partial counts from many workers into the final ones. Results go to a fast store for the dashboard and to an online analytical processing (OLAP) warehouse for history.

### One pipeline, replayed when the logic changes

One way to build this is two pipelines: a batch one for accurate numbers and a streaming one for fast numbers, and someone has to reconcile them. The design here uses a single streaming pipeline instead. Every event goes through Kafka, a stream processor such as Apache Flink counts in near real time, and if the counting logic changes, you replay the topic from the start. The cost is that replay has to finish in a sensible time, which depends on how long you keep the raw events and how fast you can reprocess them.

### Which clock counts

A click at 14:00:03 can reach the server at 14:00:07, or minutes later from a phone that was offline. **Processing time** is when the server saw the click. It is simple, but a burst of delayed events lands in the wrong minute. **Event time** is when the click happened. It puts clicks in the right minute, but the system has to decide how long to wait for stragglers.

That decision is a **watermark**: a moving point in event time that says "we do not expect anything older than this". When the watermark passes the end of a window, the window is closed and counted. A click that arrives later goes to a side output for correction, or is dropped. The wait, say five minutes, is a product decision dressed up as a setting, because it trades how fast advertisers see numbers against how many late clicks are missed.

### Windows

| Window | How it works | Typical use |
|---|---|---|
| **Tumbling** | Fixed slots that do not overlap, such as every minute | Per-minute counts |
| **Sliding** | A fixed length that moves by a step, such as five minutes every minute | Moving averages |
| **Session** | Grouped by gaps in a user's activity | Session analysis |

This design bills from tumbling windows, because each click falls into exactly one of them, so no click can be counted in two windows.

### Counting each click once

Three different things can make a count too high, and each needs its own fix.

1. **A worker crashes and re-reads events.** Inside Kafka, transactions cover this, as above. Where results leave Kafka, the design writes each result under a key of (ad, window start), so writing the same result twice leaves one row.
2. **A result is written twice.** The same keyed write handles it, as long as each write carries the full count for the window rather than an increment.
3. **A person clicks the same ad twice in a minute.** That is not a system fault. It is a billing rule, and the design removes such repeats with a key of (ad, user, minute).

How you store those keys matters. A **Bloom filter** is a compact structure that answers "have I seen this key?" It never misses a key it has seen, but it sometimes says yes for a key it has not seen, which is called a false positive. Used for click removal, each false positive throws away a real click, so the bill comes out too low and the advertiser is undercharged. An exact set has no false positives and costs more memory. In Redis that could be one set per minute, each with an expiry. The Redis expire command sets a timeout on a key, and the key is deleted when the timeout has passed, so each minute's set disappears on its own. Choose knowingly, and if you use the filter, measure its false-positive rate against what an undercount costs you.

### Answering analysts quickly

For questions like "clicks by country, by device, by hour for campaign X", the design stores pre-counted rows in a **star schema**. One central fact table holds the counts, keyed by ad and minute, and small dimension tables hold the details of ads, campaigns, advertisers, places and devices. The warehouse then scans millions of rows instead of billions.

## A distributed email service (reference design) {#distributed-email-service}

Assume 1 billion users and 100,000 emails sent or received a second, which is 100,000 × 86,400 ≈ 8.64 billion a day. An average message is 50 kilobytes of text and metadata, with attachments stored separately. Search over a whole mailbox should answer within a second, and mail should land in the inbox, not the spam folder.

```mermaid
flowchart TB
  subgraph "Inbound path"
    SMTP_IN["Inbound SMTP<br/>workers"] --> MQ_IN["Message queue<br/>(inbound)"]
    MQ_IN --> PROC["Email processor<br/>(spam filter, virus scan)"]
    PROC --> STORE["Write to storage"]
  end
  subgraph "Outbound path"
    API["API servers<br/>(compose, send)"] --> MQ_OUT["Message queue<br/>(outbound)"]
    MQ_OUT --> SMTP_OUT["Outbound SMTP<br/>workers"]
    SMTP_OUT --> EXT["External mail servers"]
  end
  subgraph "Storage layer"
    META[(Metadata store<br/>Cassandra-like)]
    BLOB[Blob store<br/>attachments]
    ES["Elasticsearch<br/>search index"]
    STORE --> META
    STORE --> BLOB
    STORE --> ES
  end
  subgraph "Client access"
    WEB[Web client]
    MOBILE[Mobile client]
    IMAP["IMAP/POP3<br/>server"]
  end
  WEB --> API
  MOBILE --> API
  IMAP --> META
```

### Queues between every stage

Mail is asynchronous by nature: the sender does not wait for the reader. So the design puts a queue between each stage. Inbound workers speak the Simple Mail Transfer Protocol (SMTP), parse each message and queue it. Processors take it from there for spam and virus checks and routing rules. On the way out, sending workers look up the recipient domain's mail exchanger (MX) record in the Domain Name System (DNS), connect over Transport Layer Security (TLS) and deliver. Failures go to a retry queue with growing delays. The queues matter because mail traffic is spiky, with newsletters and holiday greetings arriving in bursts.

### One user's mail in one place

The design stores message metadata (sender, subject, time, folder, read flag, labels) in a wide-column store in the style of Apache Cassandra, keyed by user:

| Partition key | Clustering key | Data |
|---|---|---|
| user_id | (folder, timestamp DESC) | subject, from, snippet, is_read, labels |

All of one user's mail sits in one partition, sorted newest first within each folder, so opening the inbox reads one partition in order. Attachments go to blob storage, with only a reference in the metadata row. Full-text search runs on a separate Elasticsearch index, split by user, which is updated after the message is stored. So a message that just arrived may take a few seconds to show up in search, and the index can be rebuilt from the metadata store if it breaks.

### Getting into the inbox

Sending mail is easy. Being trusted by the mailbox providers is harder, and since February 2024 Gmail and Yahoo have enforced requirements for senders.

- **Sender Policy Framework (SPF)** is a DNS record that lists which servers may send mail for your domain.
- **DomainKeys Identified Mail (DKIM)** signs each message, and receivers check the signature with a public key published in DNS.
- **Domain-based Message Authentication, Reporting and Conformance (DMARC)** adds the missing link to the address people actually see. A message passes only if SPF or DKIM passes **for a domain that aligns with the From address**. RFC 9989, the standards-track DMARC specification published in May 2026, says a message passes when one or more authenticated identifiers align with that domain. The domain owner's policy then tells receivers what to do with mail that fails.

Google's email sender guidelines, as of December 2026, set two tiers. Since 1 February 2024, everyone sending to personal Gmail accounts must set up SPF or DKIM, have valid forward and reverse DNS (PTR) records, use TLS, and keep the spam rate in Google's Postmaster Tools below 0.3%. Bulk senders, about 5,000 messages a day to personal Gmail accounts (the page's wording varies between "more than" and "or more"), must also set up both SPF and DKIM, publish a DMARC record (a policy of `none` is allowed), align the From domain with the SPF or DKIM domain, and support one-click unsubscribe in marketing mail. Yahoo's sender best practices set the same 0.3% spam line and similar rules for bulk senders, and add that unsubscribes must be honoured within 2 days. Microsoft announced that after 5 May 2025 Outlook.com would route non-compliant mail from high-volume domains to Junk. Its current support page for the non-delivery report (NDR) error 550 5.7.515 describes the next step: mail from a sender of 5,000 or more messages to Microsoft's consumer services is rejected with that error unless SPF and DKIM both pass and DMARC passes with alignment. The page gives no start date.

A new sending address has no reputation, so a large first send looks like spam. Teams **warm up** a new internet protocol (IP) address by starting small and growing slowly while they watch bounces and complaints. This lesson's judgment is that a start of 50 to 100 messages a day to engaged recipients, rising over four to six weeks, is a reasonable plan. We found no published warm-up schedule on the provider pages cited here.

## Worked example: one crash, two outcomes

*The amounts are invented. Both totals are script output from `delivery_semantics.py` in `system-design/code/`, which asserts them.*

Three messages carry charges of 10, 20 and 30, so the right total is 60. The consumer processes a message, then saves its offset. It crashes once, after charging the second message and before saving that offset. When it restarts, it reads from the last saved offset, so it sees the second message again.

| Consumer | Total charged |
|---|---|
| Not idempotent | 80, because the charge of 20 is applied twice |
| Idempotent: it keeps the IDs of messages it has already charged | 60 |

The arithmetic is 10 + 20 + 20 + 30 = 80 against 10 + 20 + 30 = 60. This is the opening story in miniature. At-least-once delivery is the normal setting, and it is safe only when the effect can be repeated without harm. One catch hides in the idempotent row. The set of processed IDs must be saved together with the charge, in the same transaction. If the charge is saved and the ID is lost in the crash, you are back to 80.

## The tradeoffs, with their costs

- **`acks=all` against `acks=1`:** waiting for every in-sync copy means a leader crash loses nothing, and you pay with the latency of the slowest copy.
- **Exactly-once against at-least-once with idempotent writes:** Kafka transactions cover reading and writing inside Kafka, and you pay with extra configuration and the overhead of transactions. Idempotent writes cover the world outside Kafka, and you pay by designing a key for every effect.
- **A short watermark against a long one:** a short wait shows advertisers numbers sooner, and you pay with more late clicks to correct or drop.
- **A Bloom filter against an exact set:** the filter saves memory, and you pay with real clicks thrown away on every false positive.
- **Pull against push for metrics:** pull tells you when a target dies, and you pay with discovery and missed short jobs. Push catches short jobs, and you pay with guessing whether silence means a dead host.
- **Downsampling:** you keep years of history cheaply, and you lose the detail of a ten-second spike after the first week.
- **A Kafka buffer in front of the time-series database:** points survive spikes, and you pay with one more system to run and a short delay.

## Under the hood

The file is `system-design/code/delivery_semantics.py`. It reads three payment messages from a log. The consumer crashes after it processes the second message but before it commits the offset, so on restart it reads that message again.

```python
if not (idempotent and msg_id in done_ids):
    processed.append(amount)
    done_ids.add(msg_id)
if crash_after_processing_at == committed and not crashed:
    crashed = True          # restart from the last committed offset
    continue
committed += 1
```

The script keeps `done_ids` in memory, which survives its simulated crash. A real consumer must store those IDs durably, alongside the effect.

An alerting rule in Prometheus keeps the query and the hold time apart. The query is in `expr`, written in the PromQL query language. The hold time is the separate `for` field, which makes Prometheus wait that long before the alert fires. The rule names and thresholds here are illustrative.

```yaml
groups:
- name: api
  rules:
  - alert: HighCPU
    expr: avg(cpu_usage{service="api"}) > 0.85
    for: 5m
  - alert: High5xxRate
    expr: sum(rate(http_requests_total{code=~"5.."}[5m])) / sum(rate(http_requests_total[5m])) > 0.01
    for: 2m
```

A producer that must not lose messages, as a client config:

```properties
acks=all
enable.idempotence=true
```

Kafka's producer documentation notes that idempotence requires `acks=all`.

## Where it goes wrong

- **Consumer lag grows past retention.** If workers cannot keep up, the backlog grows until the oldest messages expire unread, and those events are gone. Watch lag as a product metric, not only an ops one.
- **Rebalance storms.** Workers that restart in a loop keep the group rebalancing, and throughput drops with no errors in the logs.
- **The idempotency key is lost in the crash.** The charge is saved, the record of it is not, and the retry charges again.
- **Silent undercounting.** A Bloom filter removing "repeat" clicks drops real ones, and nobody complains, because the advertiser is the one who benefits.
- **The watermark is too tight.** Late clicks from phones on poor connections are dropped, and counts for mobile campaigns run low.
- **Alert storms.** One failure fires thousands of alerts at once, the paging system slows, and the on-call engineer cannot see the cause. Group and deduplicate alerts, and alert on what users feel.
- **A hot partition.** If one ad gets most of the clicks, the partition keyed on it takes most of the load. Add a random suffix to the key and merge the counts afterwards.
- **Mail goes to spam.** A new domain sends a big campaign without DMARC alignment or a warm-up, and the providers' filters bury it. Your sends look successful because the receiving servers accepted the mail.
- **The search index drifts.** The metadata store is the truth. If search breaks, rebuild the index from it, and expect a delay for heavy users.

## What to do next

- [ ] Ask your team: "For each event that touches money, where can it be lost, and where can it be counted twice?"
- [ ] Check which delivery guarantee each topic needs, and which `acks` setting its producers use.
- [ ] Ask whether the consumers use Kafka's new rebalance protocol (`group.protocol=consumer`) or the classic one, and how often groups rebalance.
- [ ] For billing, check that every write outside Kafka is keyed so a repeat changes nothing, and that the key is saved with the effect.
- [ ] If clicks are deduplicated with a Bloom filter, ask for its false-positive rate and what that costs in revenue.
- [ ] Decide who owns the watermark. It sets how quickly advertisers see numbers and how many late clicks are missed.
- [ ] For email, check SPF, DKIM and DMARC alignment against the Gmail, Yahoo and Outlook.com rules, and plan a warm-up for any new sending address.
- [ ] Review the alert list with on-call engineers and delete what nobody acts on.

## Related lessons

- [Transactional and financial systems](./transactional-and-financial.md) applies the same retry safety to payments and ledgers.
- [Distributed data and consistency](./distributed-data-and-consistency.md) covers replication and consensus behind leaders and in-sync replicas.
- [Location and geo services](./location-and-geo-services.md) uses a stream processor for live traffic speeds.
- [Core building blocks](./core-building-blocks.md) covers partitioning with consistent hashing.
- [APIs and contracts](../technical-product-sense/apis-and-contracts.md) explains idempotency keys from the product side.
- [Data and the data model](../technical-product-sense/data-and-the-data-model.md) covers where data lives and why it matters to a PM.
- [Incidents and postmortems](../technical-product-management/incidents-and-postmortems.md) covers paging and on-call from the PM's seat.

## Sources

- Jay Kreps, Neha Narkhede and Jun Rao, [*Kafka: a Distributed Messaging System for Log Processing*](https://www.microsoft.com/en-us/research/wp-content/uploads/2017/09/Kafka.pdf), NetDB 2011, as of 2026-12-18: segment files of about the same size (e.g. 1 GB), the pull model and its two reasons, and rewinding consumers.
- Apache Kafka, [*Apache Kafka 4.0.0 release announcement*](https://kafka.apache.org/blog/2025/03/18/apache-kafka-4.0.0-release-announcement/), 18 March 2025, as of 2026-12-18: first major release without ZooKeeper, KIP-848 generally available with `group.protocol=consumer`, early access to share groups (KIP-932).
- Apache Kafka, [*Apache Kafka 4.2.0 release announcement*](https://kafka.apache.org/blog/2026/02/17/apache-kafka-4.2.0-release-announcement/), 17 February 2026, as of 2026-12-18: share groups "production-ready".
- Apache Kafka, [*Apache Kafka 4.4.0 release announcement*](https://kafka.apache.org/blog/2026/10/22/apache-kafka-4.4.0-release-announcement/), 22 October 2026, as of 2026-12-18: dead-letter queues for share groups. The [downloads page](https://kafka.apache.org/community/downloads/), as of 2026-12-18, lists 4.4.0, released 22 October 2026, as the latest release.
- Apache Kafka 4.4, [producer configs](https://kafka.apache.org/44/configuration/producer-configs/) and [consumer configs](https://kafka.apache.org/44/configuration/consumer-configs/), as of 2026-12-18: the meaning of `acks=0`, `1` and `all`, default `all`, idempotence requires `all`; `group.protocol` default `classic`; `fetch.max.wait.ms`, the maximum time the server blocks before answering a fetch without enough data, default 500 (milliseconds).
- Apache Kafka 4.4, [design documentation](https://kafka.apache.org/44/design/design/), as of 2026-12-18: idempotent producer with sequence numbers, transactions, exactly-once for Kafka-to-Kafka processing with `read_committed`, other systems need cooperation, at-least-once by default.
- Prometheus, [overview](https://prometheus.io/docs/introduction/overview/), [when to use the Pushgateway](https://prometheus.io/docs/practices/pushing/) and [alerting rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/), as of 2026-12-18: Prometheus "collects and stores its metrics as time series data", pull over HTTP, the Pushgateway's single valid use and its pitfalls, and the `for` clause.
- Tuomas Pelkonen and colleagues at Facebook, [*Gorilla: A Fast, Scalable, In-Memory Time Series Database*](https://www.vldb.org/pvldb/vol8/p1816-teller.pdf), Proceedings of the VLDB Endowment, volume 8, number 12, 2015, as of 2026-12-18: 16 bytes to an average of 1.37 bytes per point, "a 12x reduction"; about 96% of timestamps and about 51% of values compressed to a single bit.
- Redis, [expire command page](https://redis.io/docs/latest/commands/expire/), as of 2026-12-18: "Set a timeout on key. After the timeout has expired, the key will automatically be deleted."
- Google, [*Email sender guidelines*](https://support.google.com/a/answer/81126), as of 2026-12-18: requirements for all senders from 1 February 2024, and the added requirements for bulk senders of about 5,000 messages a day; the page words the threshold both as "more than" and "or more".
- Yahoo, [*Sender best practices*](https://senders.yahooinc.com/best-practices/), as of 2026-12-18: SPF or DKIM for all senders, spam rate below 0.3%, and for bulk senders SPF and DKIM, DMARC of at least `p=none`, From alignment, one-click unsubscribe honoured within 2 days, enforcement from February 2024.
- Microsoft, [*Fix NDR error "550 5.7.515" in Outlook.com*](https://support.microsoft.com/en-us/outlook/fix-ndr-error-550-5-7-515-in-outlook-com), as of 2026-12-18: senders of "5,000 or more email messages to Microsoft consumer email services" from one From domain must pass SPF and DKIM and pass DMARC with alignment, or get the 550 5.7.515 rejection; no dates given.
- Microsoft, [*Strengthening Email Ecosystem: Outlook's New Requirements for High-Volume Senders*](https://techcommunity.microsoft.com/blog/microsoftdefenderforoffice365blog/strengthening-email-ecosystem-outlook%E2%80%99s-new-requirements-for-high%E2%80%90volume-senders/4399730), published 2 April 2025 and updated 30 April 2025, as of 2026-12-18: the post's threshold of domains sending more than 5,000 emails a day, SPF, DKIM, DMARC of at least `p=none` aligned with SPF or DKIM, announced routing to Junk after 5 May 2025.
- T. Herr and J. Levine (editors), [RFC 9989: *Domain-Based Message Authentication, Reporting, and Conformance (DMARC)*](https://www.rfc-editor.org/rfc/rfc9989.html), Internet Engineering Task Force, May 2026, as of 2026-12-18: section 5.3.5, pass when an authenticated identifier aligns with the Author Domain; obsoletes RFC 7489.
- *System Design Interview* books, as listed by ByteByteGo: the "Distributed Message Queue", "Metrics Monitoring", "Ad Click Event Aggregation" and "Distributed Email Service" chapters, whose topics the reference designs are modelled on. The chapter titles are from ByteByteGo's [listing of the books' chapters](https://blog.bytebytego.com/p/system-design-interview-books-volume), as of 2026-12-18. The chapters themselves could not be opened, and the lesson takes no facts from them.
- The opening is an illustration, not a real event. The scale figures, settings, retention table and warm-up plan are the designs' assumptions or this lesson's judgment. The worked example's totals are script output from `system-design/code/delivery_semantics.py`.
