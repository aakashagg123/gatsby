# Data & the data model

*Part of [Technical product sense for the AI PM](./README.md)*

*Last reviewed: 2026-12 · Volatility: stable*

<!-- voice: human -->

Say you run the seller dashboard for a marketplace (an invented example we'll follow through the
lesson). Sellers keep asking which of their buyers come back, so you sketch a small "repeat
customer" badge and expect a quick yes. Instead the engineering lead says it's a two-sprint job
with a privacy review. The badge is tiny, and two sprints sounds absurd. The reason sits in a place
PMs rarely look, which is the shape of the data underneath the product.

## Entities and relationships

Every product has a **data model**: the things it stores, called entities (users, orders,
messages), and the **relationships** between them. That model quietly decides what the product
can and can't do. Here's a tiny commerce example.

```mermaid
erDiagram
  USER ||--o{ ORDER : places
  ORDER ||--|{ ORDER_ITEM : contains
  PRODUCT ||--o{ ORDER_ITEM : "appears in"
  USER {
    uuid id
    string email
    string plan
  }
  ORDER {
    uuid id
    datetime created_at
    string status
  }
  PRODUCT {
    uuid id
    string name
    int price_cents
  }
```

Read each line as "one-to-many". A user places many orders, an order contains many order items,
and a product appears in many order items. The relationships are what let you answer "what has
this user bought?" A question the relationships don't support, such as "which products get viewed
together?", needs new data to be collected. A cleverer query won't get you there, and that's the
moment a small feature turns into a migration.

## Structured or unstructured

**Structured** data fits neat rows and columns, like a user's email or an order's total. It lives
in a **relational database** that you query with SQL, and it's precise and easy to add up.
**Unstructured** data is text, images, audio and documents, which don't fit a table. It's kept in
file storage or in document and vector databases, and it's searched in different ways. Many AI
features, especially retrieval ones, work on this side, because they pull passages from documents
rather than joining tables. Knowing which kind your feature needs tells you which storage it uses and which failures
to expect.

## Two stores for two jobs

The same data often lives in two systems. The **transactional** store, which engineers call online
transaction processing (OLTP), is the live product's database. It handles many small, fast,
correct reads and writes, like placing an order or editing a profile. The **analytical** store,
called online analytical processing (OLAP), is usually a **data warehouse**. Data is copied there
for big reads such as dashboards, metrics and model training, and it's built for scanning history
rather than serving the present.

Data flows from the live store to the warehouse on a delay. How long depends on the pipeline, and
minutes to hours is a typical example rather than a rule.
That lag is why the number on the dashboard and the number in the app can differ. It's also why a
model trained from the warehouse is learning from a slightly old picture of the world.

## Consistency is a setting, not a given

That lag is one case of a wider pattern. In a distributed system a write doesn't appear everywhere
at once. It can take a noticeable time, which varies by system, to show up in another place that reads
it, such as a replica, a search index or another region. This is **eventual consistency**. The tradeoff
behind it is often summarised as the CAP theorem. When the network between parts of a system
fails, the system has to choose between answering with data that may be stale and refusing to
answer until it's sure.

In a product, that choice shows up as bugs that look ordinary. A user saves a profile edit,
refreshes and sees the old version, or a new record takes a few seconds to appear in search.
Neither is a malfunction. Each is the system's actual consistency guarantee, which somebody chose.
Your part is knowing which parts of a feature must read their own writes immediately (a payment
status) and which can live with a short, bounded lag (a follower count). The mechanics are in
[distributed data and consistency](../system-design/distributed-data-and-consistency.md) in the
system design track.

## Permissions are part of the model

Who may see each row isn't an afterthought. It's part of the data model, carried in tenant IDs,
access control lists (ACLs) and sharing rules. Any feature that surfaces data, whether search, a
feed or AI retrieval, has to enforce those rules when it runs the query. If it doesn't, one user's
data leaks to another. The AI engineering track covers this as the
[multi-tenant boundary](../content/05-safety-multitenancy/multi-tenant-isolation.md).

## From the show: "can we use this data?"

Diego Granados, an AI PM at Google when the episode was recorded, describes the questions an AI
PM works through about data, starting well before any model is involved.

> "Can you use this data? Can you use this data as is? Or do you need to change it somehow because of privacy, legal, ethical, you know, tons of constraints"
> — Diego Granados, [*The Ultimate Guide to Your Next Product Management Job | Diego Granados, AI PM at Google*](https://www.youtube.com/watch?v=t4hisfA97pE), The Growth Podcast, around 01:35:31

Jyothi Nookula puts the shift for AI PMs more bluntly.

> "Also, what is different here is data is your first class citizen now with AI PMs, where traditional PMs can focus on features and user flows."
> — Jyothi Nookula, [*AI PM at Netflix, Amazon and Meta - Here's How to Become an AI PM (Fundamentals + Job Search)*](https://www.youtube.com/watch?v=RlsOGvrpEsw), The Growth Podcast, around 10:24

Abishek Viswanathan goes a step further and argues that models change how data should be stored
in the first place.

> "I think data in the past was mostly captured in relational sort of structures [...] Now that you have LLMs and agents, the way that you capture and store data can be significantly different."
> — Abishek Viswanathan, [*"Product Management isn't going to exist in 5 years" - 2x CPO*](https://www.youtube.com/watch?v=7GjmKb8_3To), The Growth Podcast, around 45:50

That's his view of where things are heading, and the tables in this lesson aren't going away. The
practical point holds either way. For an AI feature, the data question comes before the model
question, and it includes whether you're allowed to use the data at all.

## Worked example: the repeat-customer badge

Back to the invented marketplace. The badge needs one thing: to know that two orders came from
the same buyer. The data model can't say that. Guest checkouts link each order to a browser
*session* rather than to a lasting customer identity, so the same buyer shows up as three
unrelated rows.

So the "small feature" is really four pieces of work. First you add a customer entity. Then you
decide how to match guests to it, by email or by payment details, and each option raises a
consent question. Next you backfill months of past orders. Only then can you count repeats. That's
where the two sprints and the privacy review come from, and they trace back to a modelling choice
made two years earlier when guest checkout shipped. Hearing that at spec time is cheap, while
hearing it halfway through the build means a slipped date.

The sequel shows the two-stores idea. The badge ships, and a "top sellers by repeat rate"
leaderboard follows. Someone points the leaderboard query at the live database, and checkout
slows down every hour on the hour while it runs. Reads that scan millions of rows don't belong on
the store that's processing live orders. They belong in the warehouse, fed by a pipeline, where
being a few minutes stale is fine.

## Where it goes wrong

- **Missing data** means a feature needs a relationship nobody ever stored, and you find out in
  the middle of the build.
- **The wrong kind of storage** forces documents into tables, or runs free-text search over data
  that should have been structured.
- **Stale numbers treated as live** happen when warehouse figures drive a real-time promise, or a
  model trains on data that lags reality.
- **Assumed instant consistency** means a feature says "saved" before the screen it returns to can
  see the change. Users report lost data when what they hit was a lag.
- **Permissions left out of retrieval** let search or an AI answer cross rows a user shouldn't see.

## What to do next

- [ ] Sketch the entities and relationships your next feature reads and writes, and ask an
      engineer to correct the sketch.
- [ ] For each question the feature answers, check that the data to answer it already exists in a
      usable shape.
- [ ] Ask whether each screen reads from the live store or the warehouse, and whether its
      freshness matches what the screen promises.
- [ ] For any read straight after a write, find out whether that path sees the write at once.
- [ ] For an AI feature, ask Granados's questions before the build starts: can you use this data,
      as it is, and under which constraints?

## Related lessons

- [How systems are built](./how-systems-are-built.md): where the database sits on the path.
- [APIs & contracts](./apis-and-contracts.md): the shapes data takes between systems.
- [Security & privacy sense](./security-and-privacy.md): permissions and personal data as risks.
- [Technical sense for AI systems](./technical-sense-for-ai.md): retrieval as a data problem.
- [System design: core building blocks](../system-design/core-building-blocks.md) and
  [distributed data and consistency](../system-design/distributed-data-and-consistency.md): the
  CAP theorem and consistency models in engineering depth.

## Sources

- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
