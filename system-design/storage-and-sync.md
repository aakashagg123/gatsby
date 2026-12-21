# Storage & sync

*Part of [System design for the technical PM](./README.md)*

*Last reviewed: 2026-10 · Volatility: stable*

<!-- voice: human -->

A designer adds a one-line title to the top of a large file and saves it on hotel Wi-Fi (an invented example). The sync icon spins for minutes, because the app is uploading the whole file again for one new line. Fix a typo in the middle instead, swapping one letter for another, and it finishes at once. Nothing is broken. The sync client cuts files into blocks at fixed positions, and an insert near the start moves every boundary after it.

This lesson covers the two storage shapes most products end up with. A **file sync service** keeps files that people edit consistent across their devices. An **object store** keeps large blobs that are written once and read many times, such as photos, backups and logs. Both keep the facts about the data apart from the data itself, for different reasons. By the end you should know which shape your product needs, what decides the upload speed users feel, and which durability and cost figures to ask your team to defend.

Both designs are reference designs modelled on the topics of two chapters in the *System Design Interview* books listed by ByteByteGo, "Design Google Drive" and "S3-like Object Storage", as [ByteByteGo's listing of the chapters](https://blog.bytebytego.com/p/system-design-interview-books-volume) names them. This lesson could not open the chapters themselves, so it attributes nothing in them to their authors. Every scale figure and setting below is an assumption for teaching, not a fact about any real company's service.

## A Drive-like sync service (reference design) {#google-drive-cloud-file-storage}

Assume 50 million registered users and 10 million daily active users. Each gets 10 gigabytes (GB) of free space, and the average file is about 500 kilobytes (KB), mostly documents and images. A change should reach the user's other devices within seconds, old versions should be kept, and two people editing the same file must not silently overwrite each other. Desktop, phone and web clients all need to work. Every number here is invented.

### Splitting files into blocks

The design does not upload whole files. The client cuts each file into **blocks**, 4 megabytes (MB) each in this design, then compresses and encrypts every block on its own and hashes the result, before anything is sent. The hash is a SHA-256 fingerprint, from the Secure Hash Algorithm (SHA) family, of the encrypted block, so the block servers can recompute it, check that the block arrived intact and store it under that name. In this design encryption is deterministic for a given key: the same block under the same key always gives the same bytes, and so the same name. That is what lets the service spot a repeated block without reading it, and it is also a small leak, because anyone who sees the names can tell when two blocks under one key are equal. The compression (gzip or lz4) and the cipher (AES-256, from the Advanced Encryption Standard (AES)) in the figures are examples, not requirements.

```mermaid
flowchart LR
  F[Original file] --> SP[Block splitter]
  SP --> B1["Block 1"]
  SP --> B2["Block 2"]
  SP --> B3["Block 3"]
  B1 --> COMP[Compress<br/>gzip/lz4]
  B2 --> COMP
  B3 --> COMP
  COMP --> ENC[Encrypt<br/>AES-256]
  ENC --> HASH[Hash encrypted block<br/>SHA-256]
  HASH --> BSV[Block servers<br/>recompute hash, store]
  BSV --> CS[Cloud storage]
```

Blocks pay off in four ways. When a user overwrites a few bytes in place, only the blocks holding them change, so an edit inside one block of a 100 MB file uploads 4 MB, not 100 MB. Identical blocks under the same key are stored once, because a block is named by its hash. A dropped connection resumes from the last unfinished block instead of the start. And each block is compressed before it is encrypted, because encrypted bytes look random and no longer compress. How much compression saves depends on the file type. Text shrinks well, while photos in the Joint Photographic Experts Group (JPEG) format and video are already compressed and barely shrink. For text-heavy files, assume a saving of perhaps 30 to 50%, an illustrative and assumed figure that you should replace with a measurement on your own files.

### When an insert moves every block

Fixed blocks have a blind spot, and it is the one in the opening. Insert one byte at the start of a file and every byte after it moves one place, so every block now holds different bytes and gets a different hash. The authors of the Low-Bandwidth Network File System (LBFS) named this problem in their 2001 paper. A single byte at the start of a large file shifts all the block boundaries and changes every block's hash.

There are two well-known fixes. The rsync algorithm, described by Andrew Tridgell and Paul Mackerras, compares two copies of a file. The receiver sends a cheap "rolling" checksum and a strong checksum for each of its fixed blocks. The sender then slides a window through its own copy and checks every byte offset, not only multiples of the block size. The rolling checksum makes that affordable, because moving the window by one byte updates it with a little arithmetic instead of a full recount. That works well between two known copies. It fits a store full of blocks from many files less well.

**Content-defined chunking** is the fix LBFS used, and it suits a block store. Instead of cutting every 4 MB, the client slides a small window over the file, 48 bytes in LBFS, and computes a rolling hash of the window at every position. It cuts wherever the hash's low bits match a chosen value. LBFS used Rabin fingerprints and the low-order 13 bits, which gives chunks of about 8 KB on average. It also set a 2 KB minimum and a 64 KB maximum, to stop very small or very large chunks. Because the cut points depend on the content and not on the position, an insert only changes the chunk it lands in. The boundaries after it move along with the bytes. The cost is more work on the client, chunks of uneven size, and a few odd cases, such as long runs of zeros that never produce a cut.

### Keeping the facts apart from the bytes

The design separates **metadata** from **data**. Metadata is file names, versions, block lists, sharing permissions and user records. Data is the block bytes. They live in different stores, because they need different promises.

| Concern | Metadata store | Data store |
|---|---|---|
| Storage | Relational DB (MySQL/PostgreSQL) | Cloud/object storage (S3) |
| Consistency | Strong (ACID transactions) | S3: strong read-after-write for object `PUT`, `DELETE` and `LIST`; bucket settings eventual |
| Scale strategy | Sharding by user_id | Content-addressed, replicated |
| Access pattern | Small reads, frequent updates | Large reads/writes, append-mostly |
| Failure impact | Users can't see their files | Users can't open their files |

At the centre of the metadata database is a `file_versions` table, which maps each version of a file to an ordered list of block hashes. A `blocks` table maps each hash to where its bytes are stored. Losing either store hurts in a different way, as the last row of the table shows.

### Uploading: a pending flag, then the switch

An upload in this design runs like this.

```mermaid
sequenceDiagram
  participant C as Client
  participant API as API servers
  participant BS as Block servers
  participant CS as Cloud storage
  participant MDB as Metadata DB
  participant NS as Notification service

  C->>API: Upload request (file metadata)
  API->>MDB: Create file entry, status=pending
  API-->>C: Pre-signed upload URLs
  C->>BS: Upload new blocks (compressed, encrypted, then hashed)
  BS->>BS: Recompute each encrypted block's hash
  BS->>CS: Store blocks
  BS->>MDB: Update block references
  BS->>MDB: Set file status=uploaded
  MDB->>NS: Trigger sync notification
  NS->>C: Notify other devices
```

The API server hands the client signed, time-limited upload links, so block bytes never pass through the API servers. In this design the links point at the block servers. That is a simplification: a real S3 pre-signed link sends the bytes straight to S3. The [real-time systems lesson](./real-time-systems.md) covers how such links behave, including the fact that S3's pre-signed links can be reused until they expire. The file's row is written first with status "pending" and switched to "uploaded" only after every block has landed. A background job deletes rows that stay pending too long, because the client vanished halfway. This is a status flag on one row in one database, not two-phase commit, which is a protocol for making several databases agree to commit together. Calling it two-phase commit in a design review invites the wrong questions.

### Catching up and resolving conflicts

When a device comes online or gets a change notice, it asks the metadata service what has changed since its last checkpoint. It gets back a list of new, changed and deleted files with their block lists. It compares each list with the blocks it already holds, downloads only the missing ones, then decrypts, decompresses and joins them in order.

Two devices can edit the same file at the same time. In this design the first upload the metadata service processes becomes the new version. The second is saved as a separate file, with a name like "report (conflict copy - Alice - Jan 5).docx", and the user sorts it out. That is deliberately plain. Live co-editing, such as operational transforms or CRDTs (conflict-free replicated data types), belongs in the editor of a particular file type, not in the storage layer. The cost of the plain approach is friction: users meet conflict copies, and some never notice them.

### Telling devices something changed

This design uses **long polling** for change notices. The client sends a request, and the server holds it open until something changes or a timeout passes, 30 to 60 seconds in this design. Then the client asks again at once. Long polling fits here because change events are rare, seconds or minutes apart, and flow only from server to client. It also uses plain HTTP requests, which tend to pass through corporate proxies that block other connection types. A held request still ties up a connection on the server, so the saving over a WebSocket is simplicity, not fewer open connections. The [real-time systems lesson](./real-time-systems.md) compares the options in more depth.

### Hot, warm and cold storage

Most files go quiet soon after they are written. This design moves a file to cheaper storage after 30 days without access, and to cold storage after 90. It brings the file back when someone opens it. Those thresholds are the design's own settings.

```mermaid
flowchart TD
  HOT["Hot storage<br/>(SSD, fast access)<br/>Files accessed in the last 30 days"]
  WARM["Warm storage<br/>(HDD, moderate access)<br/>Files not accessed for 30 to 90 days"]
  COLD["Cold storage<br/>(cheaper per GB, costs more to read back)<br/>Files untouched 90+ days"]
  HOT -->|"Auto-tier after 30d inactivity"| WARM
  WARM -->|"Auto-tier after 90d inactivity"| COLD
  COLD -->|"User accesses file"| HOT
```

How much cheaper is cold storage? Real list prices give a feel. In Amazon S3's US East (N. Virginia) region, the price list published on 14 December 2026 charges $0.023 per GB-month for S3 Standard on the first 50 terabytes (TB), $0.0125 for Standard-Infrequent Access and $0.004 for Glacier Instant Retrieval. Standard is about 1.8 times the price of Standard-Infrequent Access (0.023 ÷ 0.0125 = 1.84) and about 5.75 times the price of Glacier Instant Retrieval (0.023 ÷ 0.004). The colder classes charge in other ways, though. Glacier Instant Retrieval costs $0.03 per GB read back, and an object deleted within 90 days is still billed for 90 days.

Here is an invented example with those prices. Say the service stores 40,000 GB, all in S3 Standard, which costs 40,000 × $0.023 = $920 a month. Move the 80% nobody has opened in 90 days to Glacier Instant Retrieval. The bill becomes 8,000 × $0.023 + 32,000 × $0.004 = $184 + $128 = $312 a month. If users open 5% of the cold data each month, retrieval adds 1,600 GB × $0.03 = $48, for $360 in total, still about 61% less than $920. The move saves $920 − $312 = $608 a month in storage, and retrieval fees eat all of it once users read back about 20,000 GB a month (608 ÷ 0.03 ≈ 20,267), which is roughly 63% of the cold data. The sketch ignores request and transition fees. Tiering pays only when cold data really stays cold.

### Deduplication against privacy

Storing identical blocks once is cheapest when it works across all users. If a million people store the same popular PDF, the service keeps one copy. In this design that only works if both users' blocks are encrypted under the same key, a service-wide one, so that the same plaintext gives the same encrypted block and the same name. Then the server, or anyone who can read its metadata, also knows that both users hold the same file. The upload itself can leak it, too. In the worked example below, a second user uploading a file the server already holds sends zero blocks, and an upload that finishes instantly tells that user someone else already stored it. Encrypting each user's blocks with that user's own key closes the leak, because the same file then encrypts to different bytes, and different names, for every user. The cost is that deduplication only works within one account. This lesson's judgment is to deduplicate within an account and not across accounts for private files such as documents and photos. Cross-account deduplication makes more sense for public content such as shared software packages, where knowing who holds a copy reveals little.

## An S3-like object store (reference design) {#s3-like-object-storage}

Now the other shape. Assume the store holds 100 petabytes (PB), has billions of objects from 1 KB to 5 GB, and never edits an object in place. It also supports versions and lifecycle rules. The design requires at least six nines of durability (99.9999%), which means losing at most about 1 object in a million in a year. In the design's own assumptions, three-way replication just meets that and 8+4 erasure coding exceeds it at about eleven nines, as the table below shows. It targets four nines of availability (99.99%), which is about 52.6 minutes of downtime a year over a 365.25-day year. All of these are the design's own targets, not measurements.

### Buckets and objects

An object store is flat. It has no real folders, and the "path" is just part of a key string.

```
s3://my-bucket/photos/2024/vacation/IMG_0042.jpg
        ^           ^
      bucket      object key (opaque string)
```

Each object has a **key** that is unique within its bucket, the **data** bytes, which never change once written, and **metadata**. The metadata holds system fields, such as size, content type and creation time, plus any key-value pairs the user adds.

### Control plane and data plane

```mermaid
flowchart TB
  subgraph "Control plane"
    API[API service]
    IAM[Identity & access<br/>management]
    META[Metadata store<br/>sharded relational DB]
  end
  subgraph "Data plane"
    DS[Data store<br/>distributed storage nodes]
    REP[Replication /<br/>erasure coding]
  end
  API --> IAM
  API --> META
  API --> DS
  DS --> REP
```

The metadata store is a relational database, sharded by a hash of the bucket and object key. It keeps bucket settings, such as owner, access control lists (ACLs), region and versioning. It also keeps each object's key, version ID, size, checksum, storage class and the nodes that hold its bytes. It never holds the bytes themselves. The data store is a cluster of storage nodes that manage local disks and report their health and free space to a placement service.

### Many small objects in one big file

Real workloads include many small objects of 1 to 100 KB. Writing each one as its own file on a storage node wastes a disk seek per file, a filesystem entry per file, and the slack left when a small file fills a whole filesystem block. So the design appends small objects one after another into a large file on each node, the way a write-ahead log (WAL) is written.

```mermaid
flowchart LR
  subgraph "Incoming objects"
    O1["obj-a<br/>2 KB"]
    O2["obj-b<br/>500 B (padded to 512 B)"]
    O3["obj-c<br/>8 KB"]
  end
  subgraph "WAL file on data node"
    W["offset 0: obj-a (2 KB)<br/>offset 2048: obj-b (500 B + 12 B padding)<br/>offset 2560: obj-c (8 KB)"]
  end
  O1 --> W
  O2 --> W
  O3 --> W
```

In this example each object is padded to a multiple of 512 bytes, so the 500-byte obj-b takes 512 bytes and obj-c starts at offset 2,560. The metadata store records the file, the offset and the length for each object, and a read jumps straight to that offset. Random small writes become one stream of appends, which disks handle well. Facebook's Haystack photo store, described at the Operating Systems Design and Implementation (OSDI) conference in 2010, used the same idea. It appended photos as "needles" to large volume files and kept a map of each photo's offset and size in memory, so a read needed no disk lookups for metadata.

### Copies or erasure codes

The design can survive failed disks and nodes in two ways, and the choice is mostly a cost decision.

With **three-way replication**, every object is stored three times on different nodes, ideally in different failure zones. That is 200% extra storage. Recovery is fast, because any surviving copy is the whole object, and reads are simple. It suits hot data.

With **erasure coding (8+4)**, the object is cut into 8 data pieces, and 4 parity pieces are computed with Reed-Solomon coding. Any 8 of the 12 pieces can rebuild the object, so it survives the loss of any 4. That is 50% extra storage. Reads and repairs are slower, because a rebuild must read 8 pieces and compute. It suits warm and cold data.

| Property | 3x Replication | Erasure coding (8+4) |
|---|---|---|
| Storage overhead | 200% | 50% |
| Durability | ~6 nines (design assumption) | ~11 nines (design assumption) |
| Read latency | Low (single copy read) | Higher (multi-shard read) |
| Recovery speed | Fast (copy) | Slow (reconstruct) |
| Write amplification | 3x | 1.5x |
| Use case | Hot/active data | Warm/cold data |

The durability row holds the reference design's assumptions, not results. Real durability depends on how often disks fail, how fast a repair finishes, and whether failures arrive together, as when a whole rack loses power. For comparison, Amazon Web Services (AWS) says S3 is designed to exceed eleven nines (99.999999999%) of durability. It says S3 stores data across at least three Availability Zones by default, except in the One Zone classes, and that page does not say whether that means copies, codes or both. Facebook's f4 paper, presented at OSDI 2014, is a published example of the move to codes. f4 used Reed-Solomon(10,4) coding within a datacenter. To survive the loss of a datacenter, it paired each volume with a buddy volume in another datacenter and stored the exclusive-or (XOR) of the two in a third. It cut the effective replication factor of its warm binary large object (BLOB) data, such as photos, from 3.6 to 2.8 or 2.1.

At 100 PB, the storage gap is concrete: replication needs 300 PB of raw disk and 8+4 coding needs 150 PB. That is 150 PB of disks, power and floor space you either buy or don't.

### Large uploads in parts

Large objects go up in parts. The client starts a multipart upload and gets an upload ID. It sends parts in parallel and gets back an ETag (entity tag) for each. Then it asks the server to finish, listing the ETags, and the server joins the parts into one object. Parallel parts use the full bandwidth, a failed part can be retried alone, each finished part is a progress event, and neither side has to hold the whole object in memory. If the client never finishes, a lifecycle rule deletes the orphaned parts after a set time. S3's own limits make a useful reference. As of December 2026, its documentation suggests multipart uploads from about 100 MB, and allows up to 10,000 parts of 5 MiB to 5 GiB each, with no minimum for the last part. It allows objects up to 48.8 TiB.

### Deletes, compaction and versions

Because object bytes never change, a delete only writes a marker, called a tombstone, in the metadata store. A background **compaction** job later scans the big append files, copies the live objects into new files and frees the old ones once nothing points at them. Log-structured merge-tree (LSM) databases work in a similar way. LevelDB's design notes say its compactions drop overwritten values, and drop deletion markers once no deeper level has a file whose key range overlaps the key.

With versioning on, every write makes a new version with its own ID. A read without an ID returns the latest version, and a read with one returns that version. A delete adds a "delete marker" that holds no data, so the object looks deleted while its old versions remain. Lifecycle rules then move objects to cheaper classes after a number of days, remove old versions, and clean up unfinished multipart uploads.

## Worked example: a one-byte edit and a one-byte insert

*An invented example: the file is seeded random bytes, and every result is script output from `block_sync.py` in `system-design/code/`. The script uses 4 KB blocks to keep the demo small, and it skips compression and encryption, so it behaves like one key shared by every user.*

A 400 KB file (409,600 bytes) is 100 fixed blocks of 4 KB, and the first upload sends all 100. The user then changes one byte inside block 51, and the second upload sends 1 block and skips 99. Another user uploads an identical copy of the original, which sends 0 blocks and skips 100. That instant upload is the privacy leak described above.

Now insert one byte at the very start instead. Every boundary moves, so all 100 blocks change, and the file gains a 101st block holding its last byte. The upload sends 101 blocks and skips none, which is more than the first upload sent. With content-defined chunking, the same 400 KB file splits into 76 chunks, about 5.3 KB each on average (409,600 ÷ 76 ≈ 5,390 bytes, with 1 KB = 1,024 bytes). The script's settings, a 48-byte window, a 1 KB minimum and a 16 KB maximum, are its own choices. After the same one-byte insert, only the first chunk changes, so the upload sends 1 chunk and skips 75. For the designer in the opening, that is the difference between re-sending the whole file and re-sending one small piece.

## The tradeoffs, with their costs

- **Fixed blocks against content-defined chunks:** Fixed blocks are simple and cheap to compute, and you pay with a full re-upload after an insert near the start. Content-defined chunks survive inserts, and you pay with more client work for the central processing unit (CPU) and uneven chunk sizes.
- **Large blocks against small ones:** Large blocks mean fewer hashes and smaller metadata, and you pay with bigger uploads for small edits. Small blocks make edits cheap, and you pay with more metadata rows and more lookups.
- **Cross-user deduplication against per-user keys:** Sharing blocks across users saves the most storage, and you pay with a leak about who holds which file. Per-user keys keep files private, and you pay with storage for every user's copy.
- **Conflict copies against merging:** Conflict copies never lose data, and you pay with confused users. Live merging feels better, and you pay with per-format editor logic.
- **Long polling against WebSocket:** Long polling is plain HTTP that passes most proxies, and you pay with a new request after every event or timeout.
- **Tiering against keeping everything hot:** Tiering cuts the storage bill, and you pay with retrieval fees, minimum storage periods and slower first opens.
- **Replication against erasure coding:** Replication gives fast reads and repairs, and you pay with three times the disk. Erasure coding needs half as much, and you pay with slower reads and heavier repairs.

## Under the hood

The file is `system-design/code/block_sync.py`. Its `content_chunks` function keeps a rolling hash of the last 48 bytes. Adding a byte and dropping the oldest one updates the hash without rereading the window. Once a chunk is at least the 1 KB minimum, it cuts wherever the hash is divisible by 4,096. It always cuts when a chunk reaches the 16 KB maximum.

```python
def content_chunks(data):
    chunks, start, h = [], 0, 0
    for i, byte in enumerate(data):
        if i >= WINDOW:
            h = (h - data[i - WINDOW] * OUT) % MOD       # drop the oldest byte
        h = (h * BASE + byte) % MOD                       # add the newest byte
        size = i - start + 1
        if (size >= MIN_CHUNK and h & MASK == 0) or size >= MAX_CHUNK:
            chunks.append(data[start:i + 1])
            start = i + 1
    if start < len(data):
        chunks.append(data[start:])
    return chunks
```

The server side is the same for both splitters. It hashes each block with SHA-256, stores the blocks it has not seen, and counts the ones it skipped.

## Where it goes wrong

- **An insert re-uploads the whole file.** Fixed blocks plus an edit near the start of a large file means a full upload, which users feel as sync that is slow for no visible reason.
- **Two devices both think they hold the latest version.** The conflict copy keeps both edits, and users find a strangely named file weeks later, or never.
- **Two different blocks get the same hash.** With SHA-256 this is not expected to happen in practice, but the system would then treat two different blocks as one. Verifying checksums on read limits the damage.
- **The metadata store goes down.** Every byte is safe, yet nobody can list, open or save files, because nothing knows where the blocks are. It needs replicas and a tested failover.
- **A node dies and repairs swamp the rest.** Rebuilding erasure-coded data reads from many surviving nodes at once. If those are already busy, user reads slow down or fail. Throttle repairs and keep headroom.
- **A cold file takes a long time to open.** A product that promises instant access and then archives quietly breaks trust. Show the delay, or choose a class with fast retrieval.
- **One corrupt append file hits many objects.** Every object in that file is affected. Per-object checksums checked on every read, plus coding or copies of the file itself, contain it.
- **A bulk restore floods the change notices.** Restoring a large batch of files at once, say 10,000 as an illustrative number, can delay sync for everyone. Batch the notices and limit each user's event rate.
- **Deduplication leaks.** An upload that finishes instantly tells a user that someone else already stored that file.

## What to do next

- [ ] Decide whether your data is files people edit or objects written once, and say so in the design doc.
- [ ] Ask your team: "If a user inserts a line at the top of a large file, how many bytes do we upload?" A fixed-block answer of "the whole file" is your cue to ask about content-defined chunking.
- [ ] Ask whether blocks are deduplicated across users. If they are, ask what an instant upload reveals and who signed off on that.
- [ ] Ask for the durability target as a number, and for the assumptions behind it: disk failure rate, repair time and correlated failures.
- [ ] Price your tiering plan with real retrieval fees and minimum storage periods, and with how often cold data really gets opened.
- [ ] Check that pending uploads are cleaned up and that unfinished multipart uploads expire.
- [ ] Check that checksums are verified on both write and read.

## Related lessons

- [Core building blocks](./core-building-blocks.md) covers consistent hashing, which places metadata shards and data nodes.
- [Real-time systems](./real-time-systems.md) covers pre-signed upload links and compares long polling with WebSocket.
- [Social and media systems](./social-and-media-systems.md) works through f4's tiered photo storage in numbers.
- [Data infrastructure](./data-infrastructure.md) shows the same append-only log idea in message queues.
- [Economics of infrastructure](../technical-product-sense/economics-of-infrastructure.md) explains storage and egress costs from the product side.
- [Data and the data model](../technical-product-sense/data-and-the-data-model.md) covers why metadata needs stronger promises than the bytes.
- [Foundations and framework](./foundations-and-framework.md) has the estimation method for sizing storage.

## Sources

- Athicha Muthitacharoen, Benjie Chen and David Mazières, [*A Low-bandwidth Network File System*](https://pdos.csail.mit.edu/papers/lbfs:sosp01/lbfs.pdf), Proc. 18th Symposium on Operating Systems Principles (SOSP), Banff, October 2001, as of 2026-12-17. Section 3.1 covers the single-byte insert that shifts every aligned block, the 48-byte window, Rabin fingerprints and the low-order 13 bits, the 8 KB expected chunk, and the 2K minimum and 64K maximum. The citation is from the [LBFS publications page](https://pdos.csail.mit.edu/archive/lbfs/pubs.html).
- Andrew Tridgell and Paul Mackerras, [*The rsync algorithm*](https://rsync.samba.org/tech_report/), technical report, Australian National University, as of 2026-12-17. The [algorithm](https://rsync.samba.org/tech_report/node2.html) and [rolling checksum](https://rsync.samba.org/tech_report/node3.html) sections cover the fixed blocks with weak and strong checksums, the search at any offset, and the cheap update of the rolling checksum.
- Amazon Web Services, [Amazon S3 pricing](https://aws.amazon.com/s3/pricing/). The storage table did not render, so the prices come from AWS's own [price list file for S3 in us-east-1](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonS3/current/us-east-1/index.json), publication date 2026-12-14, read on 2026-12-17. It gives Standard at $0.023 per GB-month for the first 50 TB, Standard-Infrequent Access at $0.0125, Glacier Instant Retrieval at $0.004, a Glacier Instant Retrieval read fee of $0.03 per GB, and prorated charges for objects deleted before 90 days.
- Amazon Web Services, [Amazon S3 storage classes](https://aws.amazon.com/s3/storage-classes/), as of 2026-12-17: "designed to exceed 99.999999999% (11 nines) data durability", and data stored across a minimum of 3 Availability Zones by default.
- Amazon Web Services, [Amazon S3 multipart upload limits](https://docs.aws.amazon.com/AmazonS3/latest/userguide/qfacts.html), Amazon S3 User Guide, as of 2026-12-17: the 100 MB suggestion, 10,000 parts, 5 MiB to 5 GiB per part, and the 48.8 TiB maximum object size.
- Amazon Web Services, [*What is Amazon S3?*](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html), Amazon S3 User Guide, data consistency model section, as of 2026-12-18: strong read-after-write consistency for `PUT` and `DELETE` of objects in all Regions, `LIST` reflecting a successful `PUT` or `DELETE`, and eventual consistency for bucket configurations.
- Amazon Web Services, Amazon S3 User Guide, as of 2026-12-18: [*Download and upload objects with presigned URLs*](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html) (a link can be used multiple times until it expires; up to 7 days with Signature Version 4, 1 minute to 12 hours in the console); [*Uploading and copying objects using multipart upload*](https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpuoverview.html) (upload ID, a part number and ETag per part, completion with the list of parts, and a lifecycle rule with `AbortIncompleteMultipartUpload` to delete unfinished uploads); [*Working with delete markers*](https://docs.aws.amazon.com/AmazonS3/latest/userguide/DeleteMarker.html) (a simple delete in a versioned bucket adds a delete marker with no data, which becomes the current version, and a read without a version ID then returns 404).
- Google, [*LevelDB implementation notes*](https://github.com/google/leveldb/blob/main/doc/impl.md), as of 2026-12-17: "Compactions drop overwritten values", and deletion markers are dropped when no higher-numbered level holds an overlapping file.
- Doug Beaver, Sanjeev Kumar, Harry C. Li, Jason Sobel and Peter Vajgel, [*Finding a Needle in Haystack: Facebook's Photo Storage*](https://www.usenix.org/legacy/event/osdi10/tech/full_papers/Beaver.pdf), OSDI 2010, as of 2026-12-17: needles appended to large volume files, and an in-memory map of offsets and sizes.
- Subramanian Muralidhar et al., [*f4: Facebook's Warm BLOB Storage System*](https://www.usenix.org/system/files/conference/osdi14/osdi14-paper-muralidhar.pdf), OSDI 2014, as of 2026-12-17: Reed-Solomon(10,4), XOR of buddy volumes stored in a third datacenter, and the effective replication factor cut from 3.6 to 2.8 or 2.1.
- *System Design Interview* books, as listed by ByteByteGo: the "Design Google Drive" and "S3-like Object Storage" chapters, whose topics the two reference designs are modelled on. The chapter titles are from ByteByteGo's [listing of the books' chapters](https://blog.bytebytego.com/p/system-design-interview-books-volume), as of 2026-12-18. The chapters themselves could not be opened for this revision, and the lesson takes no facts from them. The scale figures, block size, tier thresholds and durability rows are the designs' assumptions.
- The opening and the storage bill are illustrations, not real events. The worked example's results are script output from `system-design/code/block_sync.py`.
