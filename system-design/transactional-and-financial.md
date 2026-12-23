# Transactional & financial systems

*Part of [System design for the technical PM](./README.md)*

*Last reviewed: 2026-10 · Volatility: stable*

<!-- voice: human -->

A customer taps "Pay" on a train, the signal drops, and the app shows a spinner (an invented example). They tap again. Behind the scenes the first request reached your server, your server reached the card processor, and the card was charged. Only the reply got lost. Whether the second tap charges the card a second time depends on a design decision someone made months ago, probably without a product manager in the room.

In the systems this lesson covers, a bug is measured in money, and that changes the design rules. You accept slower answers for correct ones, you make every write safe to repeat, and you budget for checking your own books. The lesson walks through five reference designs: a hotel booking system, a game leaderboard, a payment system, a digital wallet and a stock exchange. They are modelled on the topics of chapters in the *System Design Interview* books listed by ByteByteGo, "Hotel Reservation", "Real-time Gaming Leaderboard", "Payment System", "Digital Wallet" and "Stock Exchange", as [ByteByteGo's listing of the chapters](https://blog.bytebytego.com/p/system-design-interview-books-volume) names them. This lesson could not open the chapters, so it attributes nothing in them to their authors. Every scale figure is an assumption for teaching. By the end you should be able to ask, for any operation that moves money or stock, what happens when it runs twice.

## Hotel reservation system (reference design) {#hotel-reservation-system}

Assume 5,000 hotels with 1 million rooms between them, and about 3 bookings a second on average. People browse far more than they book, so the system is read-heavy. Double-booking is not acceptable, and many people will try to book the same kind of room on the same night.

### Book a room type, not a room

The design's key move is that a guest books a **room type**, such as "king room", and the hotel picks the actual room at check-in. That turns "is room 412 free?" into a counter: how many king rooms are left on the night of 15 October? Each night is one row in an inventory table. A stay for the nights of 15, 16 and 17 October, checking out on the 18th, changes three rows in one transaction, and it can only be booked if every one of those rows has a room left.

```mermaid
flowchart LR
  subgraph "Booking flow"
    USER[Guest] -->|"Book: Hotel X,<br/>King Room,<br/>nights of Oct 15, 16, 17"| API[Reservation API]
    API -->|"Check availability:<br/>roomTypeID=KNG,<br/>date range"| DB[(MySQL)]
    DB -->|"At least 1 King room<br/>free on each of the 3 nights"| API
    API -->|"Reserve 1 unit"| DB
  end
  subgraph "Check-in flow"
    CLERK[Front desk] -->|"Assign room 412<br/>to reservation R-1234"| ASSIGN[Room assignment]
  end
```

### Three ways to stop a double booking

Two guests ask for the last king room at the same moment. Both read "1 left". Unless something stops it, both bookings succeed. The design considers three ways to stop it.

**Lock the row while you decide.** The transaction reads the counter with a locking read, so any other booking for that room type and night waits until this one commits.

```sql
START TRANSACTION;
SELECT available_count FROM inventory
  WHERE hotel_id = 42 AND room_type = 'KNG' AND date = '2026-10-15'
  FOR UPDATE;
-- the application checks available_count > 0, then:
UPDATE inventory SET available_count = available_count - 1
  WHERE hotel_id = 42 AND room_type = 'KNG' AND date = '2026-10-15';
COMMIT;
```

It is safe, and it makes every booking for that night wait in line, which hurts when a popular hotel opens its dates.

**Check a version number when you write.** The transaction reads the counter and a version number without locking. Its update only applies if the version is still the same, and if no row changed, someone else got there first, so it retries.

```sql
SELECT available_count, version FROM inventory WHERE ...;
UPDATE inventory SET available_count = available_count - 1, version = version + 1
  WHERE ... AND version = 7;   -- the version read above
-- 0 rows changed: conflict, read again and retry
```

Nobody waits on a lock, but under heavy contention many requests retry, and each retry adds delay.

**Let the database refuse.** A constraint says the counter can never go below zero, and the database rejects any update that would break it.

```sql
ALTER TABLE inventory ADD CONSTRAINT chk_availability CHECK (available_count >= 0);
UPDATE inventory SET available_count = available_count - 1
  WHERE hotel_id = 42 AND room_type = 'KNG' AND date = '2026-10-15';
-- the update fails if available_count would drop below zero
```

This lesson's preference at 3 bookings a second is to let the database hold the rule, because no application code can forget it. There is a trap, though. MySQL's manual says that before version 8.0.16, check constraints were parsed and ignored, and that from 8.0.16 they are supported for all storage engines. On an older server, the constraint above is accepted without complaint and protects nothing. A guard that works on any version is a conditional update, one that only subtracts while the count is above zero, followed by a check that exactly one row changed.

### Retrying without booking twice

The opening story applies here too. The client creates a unique `reservation_id` before it sends the request, and the server stores it under a unique constraint. If the same ID arrives again, the second insert fails and the server returns the booking it already made. The [APIs and contracts](../technical-product-sense/apis-and-contracts.md) lesson covers idempotency keys from the product side. This lesson uses the same idea in every design below.

### Why one ordinary database is enough

At about 3 writes a second, there is no case for a distributed database. One MySQL primary with read replicas handles it. Transactions make the check and the booking happen together, constraints enforce the business rule, replicas serve the browsing, and a standby takes over if the primary fails. The lesson for a PM is to be suspicious of a proposal for a distributed store when the write rate fits on one machine.

## Gaming leaderboard (reference design) {#gaming-leaderboard}

Assume 5 million daily players and 25 million registered ones. Every finished game adds to a player's score, players want their rank and the top 10 at once, and there are weekly, monthly and all-time boards. A rank lookup should take under 50 milliseconds.

### Redis sorted sets

Redis, an in-memory data store, has a **sorted set** type that keeps members ordered by score, which is exactly what a leaderboard needs. Three commands do most of the work:

```text
ZINCRBY  leaderboard:2026-10 50 player_123       # add 50 to the score; O(log N)
ZREVRANK leaderboard:2026-10 player_123          # rank, highest score first, 0-based; O(log N)
ZRANGE   leaderboard:2026-10 0 9 REV WITHSCORES  # top 10 with scores; O(log N + M)
```

N is the number of players in the set and M is the number returned. The Redis documentation gives those costs. It marks the older top-N command, ZREVRANGE, as deprecated as of Redis 6.2.0, and the third command above, a range query (ZRANGE) with the reverse option, replaces it. With 25 million players, log₂ of 25,000,000 is about 24.6, a rough sense of how slowly the cost grows, not an exact count of steps.

```mermaid
flowchart LR
  GAME[Game server] -->|"ZINCRBY<br/>+50 points"| REDIS[Redis sorted set<br/>leaderboard:2026-10]
  CLIENT[Client] -->|"ZREVRANK<br/>my rank?"| REDIS
  CLIENT -->|"ZRANGE 0 9 REV<br/>top 10?"| REDIS
```

Each period gets its own key, such as `leaderboard:2026-10` for a month or `leaderboard:alltime`. Period keys get an expiry, say 90 days after the period ends, so old boards do not pile up in memory.

### When one Redis server is not enough

The raw data for 25 million players, at 8 bytes of score and about 20 bytes of player name each, is 25,000,000 × 28 = 700,000,000 bytes, or 700 megabytes. Redis adds its own bookkeeping for every entry on top of that, so the real figure is higher, and the team should measure it on a test set. Either way it fits on one server.

If the player base grows into the hundreds of millions, or there are thousands of boards, the design has two ways to split.

- **Split by score range.** Server 1 holds scores 0 to 999, server 2 holds 1,000 to 9,999, and so on. Ranks are easy to compute across servers, but players bunch up in the middle ranges, so one server gets most of the load.
- **Split by player.** A hash of the player ID picks the server. Writes spread evenly, but every rank and every top 10 must ask all the servers and merge the answers.

This lesson's judgment is that a game with fewer than about 100 million players is usually simpler on one large Redis server than on either split. Check that against your own memory measurement before you rely on it.

## Payment system (reference design) {#payment-system}

Assume millions of payments a day, taken through a **payment service provider (PSP)**, an outside company that processes the payment. Every money movement goes into a double-entry ledger, each payment must run exactly once, and the books are checked against the PSP and the bank every night.

### Keep card numbers off your servers

The design never lets raw card numbers touch the merchant's systems. Stripe's Payment Intents API, as its documentation describes it as of December 2026, is one example of the pattern. The server creates a payment for an amount and currency, and passes its **client secret** to the app. The customer types card details into the PSP's own form inside the app, and the PSP's code confirms the payment. Stripe's guide then calls it best practice for the server to learn the result from **webhooks**, messages the PSP sends to the merchant's server, rather than trusting the app to report it.

```mermaid
sequenceDiagram
  participant U as User
  participant C as Client app
  participant PSP as PSP (Stripe)
  participant M as Merchant backend

  C->>M: Start checkout
  M->>PSP: Create payment (amount, currency, idempotency key)
  PSP-->>M: Client secret
  M-->>C: Client secret
  U->>PSP: Enter card details in the PSP's form
  C->>PSP: Confirm payment
  PSP-->>M: Webhook: payment succeeded or failed
  M-->>C: Order confirmation
```

This shrinks the merchant's compliance work under the **Payment Card Industry (PCI) Data Security Standard (DSS)**, usually written PCI DSS, but it does not remove it. Card data never passes through the merchant's own systems, so fewer of them are in scope, and merchants that qualify can use the **self-assessment questionnaire (SAQ)** called SAQ A. The PCI Security Standards Council's answers to common questions set conditions. Every element of the payment page must come only and directly from a PCI DSS validated provider. For a form embedded in the merchant's page, from 1 April 2025 the merchant must also confirm that its site is not open to attacks from scripts. And SAQ A for PCI DSS version 4.x still requires outside vulnerability scans of the merchant's web pages by an **Approved Scanning Vendor (ASV)**. So "we use a hosted payment form" is the start of the compliance answer, not the end of it.

### Every movement written twice

A **double-entry ledger** records each movement of money as entries that sum to zero: money leaves one account and arrives in another. The amounts in this table are illustrative, and the $2.90 fee on $100 is a different invented example from the 60-cent fee on $20 in the worked example below. Both show the same idea. The "from" and "to" in the headings are this lesson's simplification: in these examples the debit side lowers an account and the credit side raises it. In bookkeeping itself, as IRS Publication 583 puts it, each account simply has a left side for debits and a right side for credits.

| Event | Debit (from) | Credit (to) | Amount |
|---|---|---|---|
| Customer pays | Customer wallet | Merchant revenue | $100.00 |
| PSP fee | Merchant revenue | PSP fees payable | $2.90 |
| Refund | Merchant revenue | Customer wallet | $100.00 |

The rule is that total debits equal total credits, always. If they ever differ, something is broken, and the team stops to find out why before more money moves. The method earns its keep in three ways. Every entry says where money came from and where it went. A one-sided or malformed entry shows up as books that do not balance, though a wrong amount or a wrong account posted on both sides still balances. And an auditor can follow the chain of entries from any balance back to its causes.

### The charge that happened twice

A costly failure in payments is the opening story: the PSP charges the card, the reply is lost, and the merchant retries. The fix is to create a `payment_order_id` before calling the PSP, send it as the PSP's idempotency key, and store it under a unique constraint in your own database. Stripe's documentation, as of December 2026, says that for its version 1 API it saves the result of the first request with a given key and returns that same result for retries, including 500 errors, and removes keys once they are at least 24 hours old. It suggests random version 4 universally unique identifiers (UUIDs) as keys. Webhooks need the same care, because Stripe says an endpoint may receive the same event more than once, and events may arrive out of order. So record the IDs of events you have processed, and skip any you have seen.

### Retry queue and dead-letter queue

```mermaid
flowchart LR
  PAY[Payment request] --> EXEC[Execute via PSP]
  EXEC -->|"Success"| LEDGER[Record in ledger]
  EXEC -->|"Transient failure<br/>(timeout, 500)"| RETRY["Retry queue<br/>(exponential backoff)"]
  RETRY -->|"Retry attempt"| EXEC
  RETRY -->|"Max retries<br/>exceeded"| DLQ["Dead-letter queue<br/>(manual investigation)"]
  EXEC -->|"Final decline<br/>(e.g. expired card)"| FAIL[Mark failed]
```

A timeout or a server error is worth retrying, with waits that double each time, such as 1, 2, 4 and 8 seconds. In this design, after 3 to 5 tries the payment goes to a **dead-letter queue**, where a person looks at it. Declines need more care, because some are final and some are not. Stripe's decline-codes page says to attempt the payment again for codes such as `issuer_not_available`, `processing_error` and `reenter_transaction`. For `insufficient_funds` or `expired_card`, it says the customer needs another payment method or card. In this lesson's judgment, an automatic retry of that second kind of decline is unlikely to help, so the design marks it failed and asks the customer.

### Checking the books every night

Your ledger, the PSP and the bank each keep their own record of every payment. **Reconciliation** is the nightly job that compares them. It downloads the PSP's settlement report and the bank statement, matches them line by line against the ledger, and flags anything that does not match. Mismatches come from time zones, currency rounding, PSP delays and partial refunds, among other things. A team that skips reconciliation does not have fewer mismatches. It finds them later, when they are harder to explain.

## Digital wallet (reference design) {#digital-wallet}

Assume a wallet that must handle 1 million transfers a second at peak. No cent may be lost or created, every balance change must be kept for audit, and a balance check should take under 10 milliseconds. The design reaches that scale in four stages, and each stage fixes a problem of the one before.

**Stage 1: balances in Redis.** Each balance is a key, and a transfer adds to one and subtracts from another. It is fast, but a crash can lose recent changes, which rules it out for money.

**Stage 2: a sharded relational database.** Balances move to MySQL, split across servers by user. A transfer between users on two servers needs **two-phase commit (2PC)**. In the prepare phase, both servers lock the rows and promise they can commit. In the commit phase, a coordinator tells both to go ahead. If the coordinator crashes between the two, both servers keep their locks until it returns, which is the blocking problem of 2PC. A business-level alternative is **Try-Confirm/Cancel**: put a hold on the sender's money, then either credit the receiver and finalise the debit, or release the hold. It avoids holding locks across servers, at the price of writing the undo logic for every step.

**Stage 3: event sourcing.** Instead of overwriting a balance, the system appends an event, such as `{type: "transfer", from: A, to: B, amount: 50}`. The balance becomes a **projection**: the result of replaying a user's events, cached in a read model for fast lookups. Writes go to the event store and reads come from the read model, so the two can scale apart. That split is called command query responsibility segregation (CQRS).

```mermaid
flowchart LR
  CMD[Transfer command] --> ES["Event store<br/>(append-only log)"]
  ES --> PROJ["Projection<br/>(materialize balances)"]
  PROJ --> READ["Read model<br/>(current balances)"]
  ES --> AUDIT["Audit log<br/>(complete history)"]
```

**Stage 4: Raft replication.** At the assumed peak, the design replaces the database with its own storage built on **Raft**, a consensus algorithm. Each shard is a group of three servers, one leader and two followers. The leader confirms a write once a majority of the group, itself and at least one follower, has stored the event, and the event log is the Raft log, so there is no second replication system. If the leader fails, the followers elect a new one. The Raft paper recommends election timeouts such as 150 to 300 ms, so with those timeouts, expect a failover pause of at least that order, not microseconds. That figure is derived from the timeout, not measured.

### Why event sourcing suits a wallet

Event sourcing is one way to keep a complete history of money movements. It is not the only way: an ordinary ledger table with an audit log also keeps one. What the event log gives you is history by construction. You can rebuild any balance at any past moment by replaying events up to that point. You fix a mistake by appending a reversal, never by editing the past. And you can replay the same events through a new projection to answer a question nobody thought of when the events were written. The cost is replay time, which grows with history until you add periodic snapshots.

## From the show

Abhishek Fatehpuria, introduced in his episode as the vice president (VP) of product behind Robinhood's growth, was asked what guardrails his team thought about when building AI products in fintech. He began with why the area is hard:

> "You have a lot of regulatory constraints. You're dealing with people's actual money, so you need a high degree of trust."
> — Abhishek Fatehpuria, [*How to Build AI products in FinTech | $100B Lessons from Robinhood VP PM*](https://www.youtube.com/watch?v=pc04_TW7Z3U), The Growth Podcast, around 03:11

He was talking about an AI product, not a ledger. His point still explains this lesson's designs. Trust is earned in the plumbing: in a retry that never charges twice, in books that balance every night, and in a history a regulator can read. A PM who treats idempotency and reconciliation as engineering details is spending that trust without knowing it.

## A stock exchange (reference design) {#stock-exchange}

Assume 1 billion orders a day. Spread over 24 hours that is 1,000,000,000 ÷ 86,400 ≈ 11,600 orders a second, but orders arrive during trading hours. Over an assumed 6.5-hour session, 23,400 seconds, the average is 1,000,000,000 ÷ 23,400 ≈ 42,700 a second, and the design plans for bursts of 100,000 a second. Matching must take microseconds, the same inputs must always produce the same trades, no message on the main path may be lost, and price updates must reach thousands of subscribers at once.

### One server on purpose

The surprising choice is that the matching engine runs on a single server. Every hop across a network costs time, and messages passed between programs in the same machine's memory avoid it. A single sequence of events on one machine also keeps the result deterministic, with no coordination between machines while orders are matched.

```mermaid
flowchart LR
  subgraph "Single server"
    SEQ["Sequencer<br/>(assign order)"]
    OB["Order book<br/>(matching engine)"]
    REPORT["Trade reporter"]
    SEQ -->|"mmap shared<br/>memory"| OB
    OB -->|"mmap shared<br/>memory"| REPORT
  end
  GW["Gateway<br/>(network I/O)"] --> SEQ
  REPORT --> MD["Market data<br/>publisher"]
```

The parts talk through memory-mapped files, set up with the `mmap` system call, which let several processes share one region of memory. The sequencer writes an order into the shared region and the matching engine reads it in place, with no copying and no conversion.

### A custom sequencer

The **sequencer** takes orders from the gateway, stamps each with the next number in one global sequence, and writes it to a ring buffer in shared memory. The matching engine reads the buffer in sequence order. The design does not use Kafka here. Kafka orders messages only within a partition, and every message crosses the network to a broker, while the exchange wants one order for all its inputs and no network hop on the main path.

### The order book

The **order book** holds every resting buy and sell order for one stock, ordered by price and then by arrival time. The prices in this picture are illustrative.

```mermaid
flowchart TB
  subgraph "Order book for AAPL"
    subgraph "Asks (sell orders, ascending price)"
      A1["$150.10 x 200 shares"]
      A2["$150.15 x 500 shares"]
      A3["$150.20 x 300 shares"]
    end
    subgraph "Bids (buy orders, descending price)"
      B1["$150.05 x 400 shares"]
      B2["$150.00 x 600 shares"]
      B3["$149.95 x 100 shares"]
    end
  end
  A1 --- A2 --- A3
  B1 --- B2 --- B3
```

How fast it runs depends on the data structure. The teaching script `order_book.py` keeps the book in two **heaps**, one for buys and one for sells, with the best price and earliest arrival on top. Adding a resting order costs O(log n), and each fill pops the top order, which also costs O(log n), so an order that fills against K resting orders costs about K × log n. The script has no cancel. In a heap, removing an order from the middle means finding it first, which is slow.

A production engine needs fast cancels too. One layout keeps each price level as a queue in arrival order, plus a hash map from order ID to its place in that queue, so a cancel is O(1) once the map finds the order. Finding the best price then depends on how the price levels are stored. A balanced tree costs O(log P) for P price levels, and an array indexed by price step makes each level a direct lookup, at the cost of memory for prices nobody uses. Each choice trades speed in one operation for cost in another. Ask which operation your team optimised for, and why.

### Durability without slowing the main path

The exchange records every order, cancel and trade as an event in an append-only log, and the order book is a deterministic result of that log. For recovery, the log is copied to standby servers with Raft. If the primary fails, a standby that has replayed the same log has the same book at the same sequence number and can take over. The failover pause depends on Raft's election timeout, as in the wallet: with the recommended 150 to 300 ms timeouts, it is derived to be at least that order, not microseconds.

### Sending prices to everyone at once

Market data must reach thousands of subscribers together. With one Transmission Control Protocol (TCP) connection each, the exchange sends every update thousands of times, and slow readers hold things up. The design uses **multicast** over the User Datagram Protocol (UDP) instead. One packet sent to a multicast group reaches every subscriber in the network. Each packet carries a sequence number, a subscriber that sees a gap asks for the missing packets on a side channel, and the exchange keeps recent packets ready to resend. The cost is that multicast needs network support, such as switches that handle the Internet Group Management Protocol (IGMP), so it works inside a data centre or between connected trading networks, not across the public internet.

## Worked example: a charge, a retry and a match

*The amounts are invented, including the 60-cent fee. Every result is script output from `ledger.py` and `order_book.py` in `system-design/code/`, which assert them. Amounts are in cents.*

**Ledger.** A customer pays $20.00. The ledger posts −2,000 to the card account, +1,940 to the merchant and +60 to fees, a 3% fee. The check is −2,000 + 1,940 + 60 = 0. Then the client retries and the same transaction ID arrives again. The ledger posts nothing and returns false, so the merchant still holds 1,940 and fees hold 60. A malformed transaction with a debit of 100 and a credit of 90 sums to −10, and the ledger rejects it. Money is held as whole numbers of cents, never as floating point, so binary rounding error cannot creep into the sums. Splitting an amount, such as a fee shared three ways, still needs an explicit rounding rule.

**Order book.** Three sell orders rest in the book, in this order: 50 shares at 101, then 30 at 100, then 20 at 100. A buy of 60 with a limit of 101 arrives. It fills 30 at 100 first, then 20 at 100, then 10 at 101. The two orders at 100 fill in the order they arrived, which is the price-time rule. The buyer gets 30 + 20 + 10 = 60 shares, and 40 shares remain at 101. A later buy of 10 at 99 does not cross any sell order, so it rests as the best bid.

## The tradeoffs, with their costs

- **Locking against a version check against a constraint:** locking is simple and makes buyers wait in line. A version check avoids waiting and pays in retries under contention. A database constraint keeps the rule in one place, and it depends on a database version that enforces it.
- **One Redis server against a split leaderboard:** one server keeps every query simple, and you pay with a memory ceiling. Splitting removes the ceiling, and you pay with uneven load or scatter-gather reads.
- **A hosted payment form against your own:** the hosted form shrinks your compliance work, and you pay with less control over the checkout screen and dependence on the PSP.
- **2PC against Try-Confirm/Cancel:** 2PC gives one atomic step, and you pay with locks held while a coordinator may be down. Try-Confirm/Cancel avoids those locks, and you pay by writing and testing a reversal for every step.
- **Event sourcing against updating balances in place:** you get full history and replays, and you pay with replay time, snapshots and a second model for reads.
- **One exchange server against a cluster:** one server gives speed and determinism, and you pay with a single point of failure that Raft standbys must cover.
- **Heaps against queues and a hash map in an order book:** heaps are short and correct, and you pay with slow cancels. The queue-and-map layout makes cancels fast, and you pay with more code and memory.

## Under the hood

The ledger in `system-design/code/ledger.py` refuses a repeat before it checks anything else, and refuses an unbalanced transaction before it writes anything. Balances are always summed from entries, never stored.

```python
def post(self, txn_id, lines):
    if txn_id in self.seen:                      # idempotent: a retry changes nothing
        return False
    if sum(a for _, a in lines) != 0:
        raise ValueError("debits and credits must balance")
    ...
```

The order book in `system-design/code/order_book.py` keeps each side in a heap of tuples. Buys are stored as `(-price, seq, qty)`, so the highest price comes out first, and sells as `(price, seq, qty)`. The sequence number `seq` breaks ties by arrival, which is what makes price-time priority work.

```python
while qty and self.asks and self.asks[0][0] <= price:   # best ask crosses the buy limit
    p, s, q = heapq.heappop(self.asks)                   # O(log n)
    take = min(q, qty)
    fills.append((p, take))
    qty -= take
    if q > take:
        heapq.heappush(self.asks, (p, s, q - take))      # the rest keeps its place in the queue
```

## Where it goes wrong

- **A retry charges twice.** The idempotency key was created on the server after the PSP call, or not stored, so a retry looks like a new payment.
- **The constraint is not enforced.** A check constraint on MySQL older than 8.0.16 is parsed and ignored, and the hotel double-books with no error.
- **An idempotency key is reused.** Two different payments share a key. Stripe compares the parameters with the original request and returns an error if they differ, so the second payment fails instead of going through. Stripe suggests V4 UUIDs or another random string with enough entropy to avoid collisions.
- **Webhooks are processed twice or out of order.** The order ships twice, or a "failed" event lands after "succeeded" and overwrites it. Record event IDs and check the current state before acting.
- **The 2PC coordinator crashes.** Shards hold their locks, and transfers for those users stall until it recovers.
- **Reconciliation is skipped.** Mismatches pile up for weeks and become hard to trace. Treat a failed reconciliation run as an incident.
- **Replay takes too long.** Rebuilding a busy wallet from years of events is slow without snapshots.
- **The sequencer fails over badly.** A standby that skips or repeats a sequence number corrupts the order of trades. The sequence state must be replicated, not guessed.
- **A multicast gap storm.** Many subscribers miss the same packet and all ask for it at once, overloading the resend server. Add random jitter to resend requests.

## What to do next

- [ ] Ask your team, for every operation that moves money, stock or inventory: "What happens if this runs twice?"
- [ ] Check that each payment's idempotency key is created before the PSP call and stored under a unique constraint.
- [ ] Check that webhook handlers record processed event IDs and do not depend on event order.
- [ ] For bookings, ask which of the three guards the system uses, and confirm the database version enforces it.
- [ ] Ask the payments team which PCI DSS questionnaire the company files, and what work remains under it.
- [ ] Confirm that reconciliation runs every night, that someone is alerted on a mismatch, and that it has an owner.
- [ ] For a leaderboard, ask for a measured memory figure, not an estimate from raw bytes.
- [ ] For a matching engine, ask which operations the order book makes fast, and what a failover pause costs traders.

## Related lessons

- [Data infrastructure](./data-infrastructure.md) covers at-least-once and exactly-once delivery, and the crash that charges twice.
- [Distributed data and consistency](./distributed-data-and-consistency.md) covers Raft, sagas and two-phase commit in more depth.
- [Core building blocks](./core-building-blocks.md) covers unique ID generation and consistent hashing for shards.
- [Real-time systems](./real-time-systems.md) covers pushing updates to many subscribers.
- [APIs and contracts](../technical-product-sense/apis-and-contracts.md) explains idempotency keys and webhooks from the product side.
- [Reliability and failure](../technical-product-sense/reliability-and-failure.md) covers retries, timeouts and failover from the product side.
- [Data and the data model](../technical-product-sense/data-and-the-data-model.md) covers transactions and where the truth lives.

## Sources

- MySQL, [*MySQL 8.0 Reference Manual: CHECK Constraints*](https://dev.mysql.com/doc/refman/8.0/en/create-table-check-constraints.html), as of 2026-12-18: before 8.0.16 the limited `CHECK` syntax is parsed and ignored; from 8.0.16 the core features are supported for all storage engines; a violated constraint on an update gives an error.
- MySQL, [*MySQL 8.0 Reference Manual: Locking Reads*](https://dev.mysql.com/doc/refman/8.0/en/innodb-locking-reads.html), as of 2026-12-20: a locking read for update sets the same locks a searched update would set, and other transactions are blocked from updating those rows.
- Redis, [ZINCRBY](https://redis.io/docs/latest/commands/zincrby/), [ZREVRANK](https://redis.io/docs/latest/commands/zrevrank/), [ZRANGE](https://redis.io/docs/latest/commands/zrange/) and [ZREVRANGE](https://redis.io/docs/latest/commands/zrevrange/) command pages, as of 2026-12-18: O(log(N)) for ZINCRBY and ZREVRANK, O(log(N)+M) for ZRANGE and ZREVRANGE, ZRANGE's reverse option from 6.2.0, and ZREVRANGE "Deprecated as of Redis v6.2.0".
- Stripe, [*The Payment Intents API*](https://docs.stripe.com/payments/payment-intents), as of 2026-12-18: create on the server, pass the client secret to the client, confirm with Stripe.js, and monitor webhooks after the client confirms. The page also recommends Stripe's Checkout Sessions API for most integrations.
- Stripe, [*Receive Stripe events in your webhook endpoint*](https://docs.stripe.com/webhooks), as of 2026-12-18: endpoints may receive the same event more than once, so log processed event IDs; no guaranteed order; retries for up to three days in live mode.
- Stripe, [*Idempotent requests*](https://docs.stripe.com/api/idempotent_requests), as of 2026-12-18: for API v1, the first response for a key is saved and returned for retries, including 500 errors; keys removed after they are at least 24 hours old; V4 UUIDs or another random string with enough entropy suggested; keys up to 255 characters; parameters compared with the original request, with an error if they differ.
- Stripe, [*Stripe decline codes*](https://docs.stripe.com/declines/codes), as of 2026-12-18: "Attempt the payment again" for `issuer_not_available` and `approve_with_id`, similar advice for `processing_error` and `reenter_transaction`; another payment method for `insufficient_funds`; another card for `expired_card`.
- PCI Security Standards Council, [FAQ 1438: *How is the payment page determined for SAQ A merchants using iframe?*](https://www.pcisecuritystandards.org/faqs/1438/) and [FAQ 1604 on ASV scans in SAQ A](https://www.pcisecuritystandards.org/faqs/1604), as of 2026-12-18: all elements of the payment page must originate only and directly from a PCI DSS validated third-party service provider; SAQ A for PCI DSS v4.x includes external vulnerability scans by an ASV even where payment processing is fully outsourced.
- PCI Security Standards Council, [*FAQ Clarifies New SAQ A Eligibility Criteria for E-Commerce Merchants*](https://blog.pcisecuritystandards.org/faq-clarifies-new-saq-a-eligibility-criteria-for-e-commerce-merchants), 28 February 2025, as of 2026-12-18: the criterion "not susceptible to attacks from scripts", taking effect 1 April 2025, for merchants whose page embeds a provider's payment form. No opened PCI page compares the questionnaires with each other, so this lesson does not rank SAQ A against them.
- Internal Revenue Service, [*Publication 583 (12/2024), Starting a Business and Keeping Records*](https://www.irs.gov/publications/p583), as of 2026-12-23: "In the double-entry system, each account has a left side for debits and a right side for credits", and "the total debits must equal the total credits after you post the journal entries to the ledger accounts."
- Microsoft, [*Event Sourcing pattern*](https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing), Azure Architecture Center, page updated 25 September 2026, as of 2026-12-23: events recorded in an append-only store, current state derived by replaying them, read-only projections for queries, compensating events instead of edits, snapshots to cut replay cost, and the common pairing with CQRS.
- Martin Fowler, [*Event Sourcing*](https://martinfowler.com/eaaDev/EventSourcing.html), 12 December 2005, as of 2026-12-23: "Capture all changes to an application state as a sequence of events", and using the event log "to reconstruct past states".
- Martin Fowler, [*CQRS*](https://martinfowler.com/bliki/CQRS.html), 14 July 2011, as of 2026-12-23: splitting the conceptual model "into separate models for update and display".
- Diego Ongaro and John Ousterhout, [*In Search of an Understandable Consensus Algorithm (Extended Version)*](https://raft.github.io/raft.pdf), 2014, as of 2026-12-18: "We recommend using a conservative election timeout such as 150–300ms"; the leader proceeds once a majority of the cluster has responded.
- *System Design Interview* books, as listed by ByteByteGo: the "Hotel Reservation", "Real-time Gaming Leaderboard", "Payment System", "Digital Wallet" and "Stock Exchange" chapters, whose topics the reference designs are modelled on. The chapter titles are from ByteByteGo's [listing of the books' chapters](https://blog.bytebytego.com/p/system-design-interview-books-volume), as of 2026-12-18. The chapters themselves could not be opened, and the lesson takes no facts from them.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its [licence](https://github.com/aakashg/growth-podcast-transcripts/blob/main/LICENSE). The transcript text is machine-made and the quotes have not been checked against the audio.
- The opening is an illustration, not a real event. The scale figures, retry counts, timeouts and the 100-million-player line are the designs' assumptions or this lesson's judgment. The worked example's results are script output from `system-design/code/ledger.py` and `system-design/code/order_book.py`.
