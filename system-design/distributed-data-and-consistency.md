# Distributed data and consistency

*Part of [System design for the technical PM](./README.md)*

*Last reviewed: 2026-10 · Volatility: stable*

<!-- voice: human -->

A user uploads a new profile photo, sees "saved", and refreshes the page half a second later. The old photo is back. They upload it again, and a support ticket follows. Nothing crashed, and every server did what it was told. The write went to one copy of the data, the refresh read another copy that hadn't caught up yet, and nobody had decided what the product should promise in that half second.

That gap is the subject of this lesson. One machine can't hold or serve all the data of a large product, so the data is copied across machines, which is **replication**, and split across them, which is **sharding**. Once there are copies, they can disagree, and the network between them can fail. [Data and the data model](../technical-product-sense/data-and-the-data-model.md) makes the product point that consistency is a setting somebody chose. This lesson covers the mechanics behind that setting: how copies are kept, what each consistency promise means, and what to use when one business action spans several services. By the end you should be able to write a consistency promise for each feature, and know what it costs.

## The mental model: a ladder of promises

```mermaid
flowchart TB
  A["Linearizable<br/>acts like one copy"] --> B["Causal<br/>effects follow causes"]
  B --> C["Read-your-writes<br/>you see your own updates"]
  C --> D["Monotonic reads<br/>time never goes backwards"]
  D --> E["Eventual<br/>copies converge if writes stop"]
```

The rungs near the top are easier to reason about, and they cost more latency and less availability, because the copies have to talk before they answer. The rungs near the bottom are faster and cheaper, and the application has to live with surprises. So choose the lowest rung each feature can live with. The ladder is a simplification, though. Real systems mix these promises, and read-your-writes and monotonic reads are promises to one user's session rather than to everyone, so treat the order as a rough guide rather than a strict hierarchy.

## Replication: who takes the writes

There are three common shapes, and the difference between them is how many copies accept writes.

- **Leader-follower.** All writes go to one leader, which streams changes to followers, and the followers serve reads. It is the simplest to reason about. Followers can lag behind, and you need a plan for promoting a follower when the leader dies.
- **Multi-leader.** Several leaders accept writes, often one per region, so writes are fast wherever the user is. Two leaders can accept conflicting writes to the same data, so the system needs a rule for resolving them.
- **Leaderless.** Clients write to and read from several copies at once and count answers with quorums, as Dynamo-style stores do. It stays available when some copies are down, and conflict handling becomes part of the design.

The second choice is when a write counts as done. **Synchronous** replication waits for followers to confirm, which means no data is lost on failover, and every write pays the extra wait. **Asynchronous** replication confirms as soon as the leader has the write, which is faster, and a failover can lose the last few writes. **Semi-synchronous** replication sits between them: the leader waits for at least one follower, not all of them.

## Sharding: who holds which rows

Sharding splits data across machines by a key, and the choice of key shapes everything after it. **Range** sharding keeps neighbouring keys together, which suits range scans, and it creates hot ranges, because new writes all land at "now". **Hash** sharding spreads load evenly, and a range query then has to visit every shard. A **directory**, a lookup service that records where each key lives, lets you move data freely at the cost of an extra hop on every request. [Core building blocks](./core-building-blocks.md) covers consistent hashing, which limits how much data moves when you add a machine.

Pick the shard key that matches your most common query and spreads load evenly. Then plan for the two things that will happen anyway. One is the **hot key**, such as a celebrity account that gets far more traffic than any shard can serve, which you handle with caching or by splitting that one key. The other is **resharding** as data grows, which moves data while users are still reading and writing it.

## CAP and PACELC: two questions, not two labels

Eric Brewer stated the CAP idea in a keynote in July 2000, and Seth Gilbert and Nancy Lynch proved a formal version in 2002. It says that when a network partition splits the system, it must choose between consistency, where every read sees the latest write, and availability, where every request gets an answer that isn't an error. Partitions happen whether you plan for them or not, so the real question is what each operation gives up while one lasts.

Daniel Abadi's PACELC, published in 2012, adds the case CAP leaves out, which is most of the time. If there is a Partition, choose Availability or Consistency. Else, when the system is running normally, choose Latency or Consistency. That second half matters more day to day, because even without a failure, a read that must see the latest write usually waits on more copies.

So don't label a whole system "CP" or "AP". One database often serves a payment status, which should refuse or wait rather than show a stale value, and a like count, which can lag. Say which operations need which guarantee, and write that down.

## Consistency models

| Model | Promise |
| --- | --- |
| Linearizable | Once a write completes, every later read sees it, as if there were one copy |
| Causal | Effects are seen after their causes: a reply never appears before the comment it answers |
| Read-your-writes | A user always sees their own updates |
| Monotonic reads | A user never sees data go back in time |
| Eventual | If writes stop, copies converge. Nothing is promised meanwhile |

The profile photo at the top of this lesson is a broken read-your-writes promise. The write went to the leader, and the refresh hit a follower that was behind. One common fix is to send a user's reads to the leader for a short time after that user writes, so their own changes are always visible, while everyone else keeps reading from followers. The cost is extra load on the leader, and you have to pick the window, which should be longer than the lag you normally see.

## Quorums

With N copies, a write waits for W acknowledgements and a read asks R copies. If R + W > N, every read set overlaps every write set, so a read reaches at least one copy that has the latest completed write. [Core building blocks](./core-building-blocks.md) shows the check and the common settings.

Quorums alone do not give you linearizability. Two concurrent writes can land in different orders on different copies. A sloppy quorum, which writes to stand-in servers when the usual ones are down, can leave the read set and the write set with nothing in common. And a write that failed partway can sit on some copies and not others. So treat W + R > N as a statement about overlap, and ask separately what happens with concurrent writes and failed writes.

## Consensus

**Consensus** lets a group of nodes agree on a sequence of values, such as a shared log of changes, even when some nodes fail. Every decision needs a majority, so a group of 2f + 1 nodes keeps working with f of them down. The Raft paper puts it plainly: "a typical cluster of five servers can tolerate the failure of any two servers". Raft, published in 2014, was designed to be easier to understand than Paxos, and splits the problem into leader election, log replication and safety. The etcd key-value store uses it. Paxos is the older family. Spanner replicates its data with Paxos, and the Raft paper notes that Google's Chubby lock service claims to be based on Paxos too.

Use consensus for small, critical state: who the leader is, configuration, locks and metadata. Don't push every high-volume write through it, because every write then waits on a majority of a small group, and that group becomes your throughput ceiling.

## Consistency across services

When one business action touches several services, each with its own database, no single database transaction covers it. There are three tools for this, and they fail in different ways.

- **Two-phase commit** asks every participant to prepare, then tells them all to commit. It is atomic, and it blocks: if the coordinator fails at the wrong moment, participants hold their locks until it recovers.
- A **saga** splits the action into local transactions, each with a compensating action that undoes it. The idea comes from a 1987 paper by Hector Garcia-Molina and Kenneth Salem, where either every step completes or compensating transactions "amend a partial execution". If charging a card fails after a flight and a hotel were reserved, the saga cancels the hotel and then the flight. Sagas keep services available, and other readers can see the half-finished state until compensation runs.
- The **transactional outbox** makes "update the database and publish an event" safe. The service writes the event into an outbox table in the same database transaction as the change. A separate relay publishes it afterwards. Without it, a crash between the two steps loses the event, and other services never hear about the change.

## Time

Clocks on different machines drift, and time-sync corrections move them, so timestamps from two machines can't safely order events. "Last write wins" by timestamp can quietly drop the newest write if the older one came from a fast clock. Leslie Lamport's 1978 paper showed how to order events with **logical clocks** instead, counters that move forward on each event and jump ahead when a message arrives. **Vector clocks** go further and can tell when two events are concurrent, and **hybrid logical clocks** combine a logical counter with physical time. Spanner takes a different path: its TrueTime interface reports the clock's uncertainty as an interval, and Spanner waits that uncertainty out before it commits. The Spanner paper says the uncertainty is generally kept under 10 ms.

## Worked example: four failures, four fixes

*An invented example: the data, delays and failures are invented, and the results are script output from `replication_lag.py`, `saga.py`, `outbox.py` and `lamport.py` in `system-design/code/`.*

**Read-your-writes.** The follower lags 2 seconds behind the leader. A user uploads a new photo and refreshes half a second later. A read from the follower returns the old photo. A read from the leader, which the product uses for 5 seconds after a user's own write, returns the new one. Three seconds after the upload, the follower has caught up and returns the new photo too. The 5-second window is longer than the 2-second lag, which is why the fix works here, and a lag spike past 5 seconds would break it again.

**Saga.** A trip books a flight, then a hotel, then charges a card, and the charge fails. The saga cancels the hotel, then the flight, in reverse order. The final state shows no flight, no hotel and no charge.

**Outbox.** Ten orders are placed, and the process crashes after storing order 6 but before publishing its event. With a dual write, 10 orders are stored and only 9 events are published, so one order is never announced. With an outbox, 10 are stored and 10 are published, because the relay finds the pending record after the restart and publishes it.

**Clocks.** Server A sends a message at logical time 2. B receives it, moves its clock to 3, then replies at 4, and the order 2 < 3 < 4 matches cause and effect. With wall clocks, a server that runs 2 seconds fast stamps an earlier write as 7.0, and a later write on a correct clock gets 6.0. "Last write wins" keeps the earlier write and drops the later one.

## The tradeoffs, with their costs

- **Stronger consistency against latency:** Reading the latest value needs more round trips, so you pay on every request, not only during failures.
- **Consistency against availability during a partition:** Refusing protects correctness, and you pay with errors. Answering keeps users moving, and you pay with stale or conflicting data.
- **Leader against leaderless:** A single leader is easy to reason about, and you pay with a failover plan and lower write availability.
- **Synchronous against asynchronous replication:** Synchronous loses nothing on failover, and you pay with slower writes.
- **Range against hash sharding:** Range makes scans cheap, and you pay with hot ranges. Hash spreads load, and you pay with scatter-gather queries.
- **Two-phase commit against a saga:** Two-phase commit is atomic, and you pay with blocking. A saga stays available, and you pay with compensations to build and a visible half-finished state.
- **Wall clock against logical clock:** Wall-clock time is readable by people, and you pay with wrong ordering when clocks drift.

## Under the hood

Four files in `system-design/code/` run the ideas on small models.

- `replication_lag.py` shows a read-your-writes violation on a lagging follower and the read-from-leader fix.
- `saga.py` runs a three-step saga and compensates in reverse order when the last step fails.
- `outbox.py` compares a dual write with an outbox when the process crashes between the two steps.
- `lamport.py` orders events with logical clocks, and shows last-write-wins losing a write under clock skew.

```python
def receive(self, remote):            # Lamport clock: take the later clock, then count the event
    self.t = max(self.t, remote) + 1
    return self.t
```

## Where it goes wrong

- **Stale reads.** A follower or a cache lags behind the leader, and a user sees old data right after changing it.
- **Lost updates.** Concurrent writes are resolved by wall-clock timestamp, and the newer one disappears.
- **Split brain.** After a failover, two nodes both believe they are the leader and both accept writes.
- **Lost events.** A service updates its database, crashes before publishing, and downstream systems never learn about the change.
- **A hot shard.** One key or range takes most of the load while the other shards sit idle.
- **A resharding outage.** A data move meant to add capacity takes the system down instead.
- **A compensation that can't undo.** The saga's undo step meets an email already sent or money already paid out.
- **Consensus used as a database.** High-volume writes go through a small consensus group, which becomes the bottleneck.

## What to do next

- [ ] For each key flow, write the consistency promise in plain words: what a user sees after their own write, and what everyone else sees.
- [ ] Ask what replication lag looks like on a normal day and on a bad one, and check that any read-from-leader window is longer than the bad day.
- [ ] Check that settings and profile edits honour read-your-writes.
- [ ] Ask what the shard key is, which query it serves, and what the plan is for hot keys and resharding.
- [ ] Check that every flow across services is a saga or uses an outbox, not two separate writes.
- [ ] Ask whether every compensation exists and is tested, and what happens for steps that can't be undone.
- [ ] Check that events are ordered by logical clocks or versions, not wall-clock timestamps.
- [ ] Check that consensus guards only small, critical state.

## Related lessons

- [Core building blocks](./core-building-blocks.md) covers consistent hashing, quorums and vector clocks inside a key-value store.
- [Data and the data model](../technical-product-sense/data-and-the-data-model.md) treats consistency as a product setting someone chooses.
- [Transactional and financial systems](./transactional-and-financial.md) applies these ideas to payments, ledgers and exchanges.
- [Data infrastructure](./data-infrastructure.md) covers logs, delivery guarantees and idempotent consumers.
- [Traffic, caching, APIs and storage choice](./traffic-caching-apis-and-storage-choice.md) covers caches and replicas as sources of stale data.
- [Reliability and operations](./reliability-and-operations.md) covers what to do when a region fails.
- [Reliability and failure](../technical-product-sense/reliability-and-failure.md) reads failover and degraded modes from the product side.

## Sources

- Eric Brewer, [keynote slides](https://people.eecs.berkeley.edu/~brewer/cs262b-2004/PODC-keynote.pdf), Principles of Distributed Computing conference, 19 July 2000, as of 2026-12-14.
- Seth Gilbert and Nancy Lynch, *Brewer's Conjecture and the Feasibility of Consistent, Available, Partition-Tolerant Web Services*, SIGACT News, the newsletter of the Association for Computing Machinery (ACM) Special Interest Group on Algorithms and Computation Theory (SIGACT), June 2002. The ACM page was not reachable. The citation is as the authors list it in their [*Perspectives on the CAP Theorem*](https://groups.csail.mit.edu/tds/papers/Gilbert/Brewer2.pdf), as of 2026-12-14.
- Daniel Abadi, [*Consistency Tradeoffs in Modern Distributed Database System Design*](https://www.cs.umd.edu/~abadi/papers/abadi-pacelc.pdf), *Computer*, the magazine of the Institute of Electrical and Electronics Engineers (IEEE) Computer Society, February 2012: PACELC, as of 2026-12-14.
- Diego Ongaro and John Ousterhout, [*In Search of an Understandable Consensus Algorithm*](https://www.usenix.org/conference/atc14/technical-sessions/presentation/ongaro), Annual Technical Conference (ATC) of the Advanced Computing Systems Association (USENIX), 2014: Raft, and the [extended version](https://raft.github.io/raft.pdf) for five servers tolerating two failures and for Chubby and Spanner being based on Paxos, as of 2026-12-14.
- etcd, [project page](https://github.com/etcd-io/etcd): etcd uses Raft to manage a replicated log, as of 2026-12-16.
- Hector Garcia-Molina and Kenneth Salem, [*Sagas*](https://www.cs.princeton.edu/techreports/1987/070.pdf), Princeton University technical report, January 1987, as of 2026-12-14.
- Leslie Lamport, [*Time, Clocks, and the Ordering of Events in a Distributed System*](https://lamport.azurewebsites.net/pubs/time-clocks.pdf), Communications of the ACM 21(7), July 1978, as of 2026-12-14.
- James Corbett et al., [*Spanner: Google's Globally-Distributed Database*](https://static.googleusercontent.com/media/research.google.com/en//archive/spanner-osdi2012.pdf), USENIX Symposium on Operating Systems Design and Implementation (OSDI), 2012: Paxos replication, TrueTime's uncertainty interval, and uncertainty generally under 10 ms, as of 2026-12-14.
- Martin Kleppmann, [*Designing Data-Intensive Applications*](https://dataintensive.net/), O'Reilly: background on replication, consistency models and consensus, as of 2026-12-14.
- The opening and the worked example are invented. Their results are script output from `system-design/code/`.
