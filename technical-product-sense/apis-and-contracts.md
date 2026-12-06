# APIs & contracts

*Part of [Technical product sense for the AI PM](./README.md)*

*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

Picture a Monday morning support queue (an illustration, not a real incident). Forty customers
say they were charged twice for one order, finance wants to know how, and the engineers are
already pointing at a network blip on Friday night. Nobody wrote a bad line of code. The app
retried a payment that had already gone through, and the payment service had no way to know it
was the same payment. This lesson is about the promises between systems, and about the questions
that would have caught that one before launch.

## What a contract holds

An **API** (application programming interface) is how one piece of software asks another for
something: your app asking your server, your server asking a payment provider, your product asking
a model. The contract is the set of promises around that ask. You won't design the wire format,
but for anything integrated, the contract *is* the product surface, and it's expensive to change
because other people build on it.

```mermaid
sequenceDiagram
  participant C as Client
  participant A as API layer
  participant S as Service
  participant D as Database
  C->>A: POST /orders  (Idempotency-Key: abc)
  A->>A: authenticate + validate
  A->>S: create order
  S->>D: INSERT order
  D-->>S: ok
  S-->>A: order created
  A-->>C: 201 Created  {order_id}
  Note over C,A: A retry with the same key returns the same order — no duplicate
```

Each arrow is a promise. The client promises a well-formed request with its credentials. The API
promises to validate it, do the work and return a **status code**. A 2xx code means success, a 4xx
means the caller got something wrong and a 5xx means the server did. A contract usually covers five
things.

- **The endpoint and method** say what you're doing. The common HTTP verbs are read (`GET`),
  create (`POST`), replace (`PUT`), update (`PATCH`) and remove (`DELETE`). Reads should be safe
  to repeat, while writes change state.
- **The request shape** lists the parameters the caller must send and which ones are required.
- **The response shape** lists the fields that come back and their types. Downstream code depends
  on these exactly, so removing or renaming a field breaks callers.
- **The errors** need enough detail for the caller to choose between retrying, telling the user
  and giving up. "Card declined" and "try again" should never look the same.
- **Auth and rate limits** say who may call and how often. Go over the limit and you're throttled
  with a 429, which is a real ceiling on a feature's throughput.

That last one has a trap in it. When a 429 carries a `retry-after` header, you wait that long and
try again. Not every 429 is a passing rate limit, though. Anthropic's API also returns a 429 when
an organisation reaches its usage tier's monthly spend cap, and that response has no `retry-after`
and keeps failing until access resumes. A spend limit you set yourself on an organisation or
workspace behaves differently again, and usually returns a 400. So the status code alone doesn't tell your feature whether to
wait, alert someone or stop, and your code has to read the error details too.

## Idempotency: making a retry safe

Networks fail mid-request, so clients retry. If a retried "create payment" runs twice, the user
pays twice. **Idempotency** means that doing the same operation twice has the same effect as doing
it once. The usual way to get it is an **idempotency key**. The client sends a unique ID with each
attempt, and the server remembers it and returns the first result for any repeat.

The `Idempotency-Key` header is still an Internet-Draft at the Internet Engineering Task Force
(IETF), the body that publishes internet standards, rather than a finished standard. The draft
says a server should answer a concurrent request carrying the same key with a 409, and a reused key
with a different payload with a 422. Providers don't all follow it the same way, so check each one
you depend on. Reads are naturally idempotent. Writes are where the danger is, and wherever a
duplicate would hurt (payments, messages, actions an agent takes) the contract needs to be
idempotent.

## Versioning: changing without breaking

Once other teams call your API, you can't change it freely, because a rename breaks their code.
Teams handle change with **versions** (`/v1/`, `/v2/`) and by making only **backward-compatible**
changes to a live version, which means adding optional fields and never removing or repurposing
existing ones. The product consequence is that API changes are slow and deliberate. Design the
contract as if you'll live with it for years, because you probably will.

The same rule runs the other way for contracts you consume, and model providers change theirs.
Anthropic removed the `temperature`, `top_p` and `top_k` parameters in its `2026-10-21` API
version, so a request on that version that sets them fails with a 400. Providers also retire whole
models on a published schedule. Anthropic, for example, told developers on 30 September 2026 that
Claude Sonnet 4.5 would retire, and it was retired on Anthropic's own platforms on 30 November
2026. Treat every model version as a dependency with
an end date. The notice periods and the migration playbook are in [Technical product management
for AI](../technical-product-management/tpm-for-ai-products.md), and the integration side is in
[the request-response contract](../api-integrations/the-request-response-contract.md).

## REST isn't the only shape

Everything above describes **representational state transfer (REST)**, where each resource has a
URL and each call is one round trip. It's the default most third-party integrations speak, but you'll
hear about other shapes in engineering conversations.

- **GraphQL** lets the client ask for exactly the fields it needs in one call, instead of making
  several REST calls to build one screen. It suits complex screens that pull from many backend
  services. In this lesson's view it takes more work to run than REST, so teams tend to adopt it
  where that benefit is large rather than everywhere.
- **gRPC** is a fast, strictly typed format built for calls between services inside your own
  infrastructure. When an engineer says "we moved the internal calls to gRPC", your questions
  don't change: what's sent, what comes back, what happens on failure and whether a retry is safe.
- **MCP** (Model Context Protocol) is an open protocol that lets an AI app discover and call tools
  on a server through one standard contract. If your product exposes actions to an agent, or plugs
  into one, the MCP server is the contract. Its 2026-07-28 specification says clients must treat
  tool annotations as untrusted unless they come from a trusted server. It also says there should
  always be a human in the loop who can deny a tool call. That makes a tool contract a security
  surface as well as an integration.

Engineering picks the protocol. Your job is noticing that the contract questions apply the same
way to all of them, so a GraphQL or gRPC conversation doesn't need a different mental model.

## Webhooks: the API that calls you

Sometimes you need to know when something happens elsewhere, such as a payment clearing or a job
finishing. Asking over and over ("is it done yet?") is called polling, and it's wasteful. A
**webhook** flips it around, so the other system sends a `POST` to *your* endpoint when the event
happens. Webhooks bring their own contract problems. They can arrive out of order, arrive more than
once (idempotency again) or not arrive at all, so you still need a reconciliation job that checks
for anything missed.

## From the show: contracts shape the plan

Bryan Helmig of Zapier describes MCP at the altitude a PM needs.

> "And MCP is just kind of a standard and a protocol to define and call those tools."
> — Bryan Helmig, [*Model Context Protocol (MCP) Explained for Product Managers in 2026*](https://www.youtube.com/watch?v=a9wO6GSAoGk), The Growth Podcast, around 03:54

A provider's limits don't only shape the code. Benjamin Humphrey, CEO of Dovetail when the episode
was recorded, explains why his team releases features that call AI services on Amazon Web Services (AWS)
gradually.

> "especially AI stuff where it's going to hit our [...] AWS and Bedrock, they put in place throttling and rate limits and stuff. So we have to kind of progressively deploy new features that are using those services [...]"
> — Benjamin Humphrey, [*What it means to be Design-Led, with Benjamin Humphrey (Former Growth Designer at Atlassian, CEO at Dovetail)*](https://www.youtube.com/watch?v=Rdo2N_xO8z8), The Growth Podcast, around 31:31

In his telling, the upstream rate limit decides the rollout plan, which makes it a product
constraint as much as an engineering one. Jack Hirsch, Okta's vice president (VP) of product management and AI when the episode was
recorded, adds a warning about who checks the
contracts. Many teams each build a piece of a company's API surface and rarely compare access
patterns, while an agent can call across all of them.

> "Everyone is so siloed. AI is not siloed."
> — Jack Hirsch, [*The AI PM's Guide to Security - with Okta's VP of PM & AI, Jack Hirsch*](https://www.youtube.com/watch?v=4dWbwGCPjUY), The Growth Podcast, around 09:20

## Worked example: the double charge

This example is invented. A user taps "Pay", and the request reaches the payment service. The
charge succeeds, but the response is lost to a network blip, so the app sees a timeout and
retries. Without idempotency the second request is a second charge. The user pays twice, support
gets an angry ticket, and finance spends a week on refunds.

With an idempotency key, the app generates one ID when the user taps "Pay" and sends it with the
first attempt and every retry. The server sees the repeated key and returns the original result
instead of charging again, so the retry is harmless. One header is the difference between a
system that survives a blip and a refund queue.

You could have caught this in review by asking five questions, and none of them needs you to
design anything.

1. *What happens if this call is retried?* That's idempotency.
2. *What does the caller see when it fails?* That's the error contract, and whether "declined" is
   distinguishable from "try again".
3. *Who else uses this, and what breaks if we rename a field?* That's versioning, where additions
   are safe and renames and removals break callers.
4. *How does the other side learn that something happened?* That's webhook or polling, plus what
   happens when the receiver is down.
5. *What are the rate limits, and what do we do when we hit them?* That's throughput, and for a
   model provider it's often the rollout plan too.

Each one is a user-visible behaviour dressed up as an engineering detail.

## Under the hood

Here's the shape of a retried payment that carries a key. The second request is identical, so the
server can return the stored result.

```http
POST /v1/payments HTTP/1.1
Idempotency-Key: 8e03978e-40d5-43e8-bc93-6894a57f9324
Content-Type: application/json

{"order_id": "ord_123", "amount_cents": 4999, "currency": "USD"}

HTTP/1.1 201 Created
{"payment_id": "pay_789", "status": "succeeded"}
```

A retry with the same key and body gets the same `pay_789` back. A retry that arrives while the
first is still running gets a 409 under the IETF draft, and the same key with a different
`amount_cents` gets a 422. The server has to store keys for some period and decide when they
expire, which is a policy question worth asking about.

## Where it goes wrong

- **No retry plan** means the feature assumes every call succeeds, so the first upstream 500
  takes it down for everyone.
- **Non-idempotent writes** turn ordinary retries into duplicate charges, orders or messages.
- **A breaking change** removes or renames a response field and silently breaks every caller you
  didn't know about.
- **Treating every 429 as a blip** means retrying into a spend cap that won't lift until next
  month, while users see failures and nobody is alerted.
- **Designing past the limits** happens when a feature needs more calls than the upstream API
  allows, which tends to surface on launch day.

## What to do next

- [ ] For each call your feature makes to another system, write down what happens on success and
      on each kind of failure.
- [ ] Ask which state-changing calls would hurt a user if they ran twice, and whether they carry an
      idempotency key.
- [ ] Check whether the change you're asking for is backward-compatible or needs a new version.
- [ ] Find out the rate limits and spend caps of every model or API you depend on, and how your
      code tells them apart.
- [ ] List every model version in use and its retirement date, with an owner for each.

## Related lessons

- [How systems are built](./how-systems-are-built.md): the boxes the contracts connect.
- [Reliability & failure](./reliability-and-failure.md): retries, timeouts and fallbacks.
- [Technical sense for AI systems](./technical-sense-for-ai.md): tool calls as contracts.
- [The request-response contract](../api-integrations/the-request-response-contract.md) (API
  integrations): the contract in engineering depth.
- [MCP and standard connectors](../api-integrations/mcp-and-standard-connectors.md) (API
  integrations): how MCP servers are built and secured.
- [Technical product management for AI](../technical-product-management/tpm-for-ai-products.md):
  model upgrades and retirements as migrations.

## Sources

- Anthropic, [*Claude API errors*](https://platform.claude.com/docs/en/api/errors) (429 for a rate
  limit or a usage tier's monthly spend cap, no `retry-after` on the spend-cap 429, 400 for a spend
  limit you set) (as of 2026-12-06).
- Anthropic, [*Model deprecations*](https://platform.claude.com/docs/en/about-claude/model-deprecations)
  (`temperature`, `top_p` and `top_k` removed in API version `2026-10-21`; Claude Sonnet 4.5
  retirement notice of 30 September 2026, retired 30 November 2026) (as of 2026-12-06).
- IETF HTTPAPI working group, [*The Idempotency-Key HTTP Header
  Field*](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/),
  Internet-Draft version 09, 21 November 2026, expires 25 May 2027 (409 and 422 behaviour) (as of
  2026-12-06).
- Model Context Protocol, [*Specification 2026-07-28: Tools*](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)
  (untrusted annotations, human able to deny tool invocations) (as of 2026-12-06).
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
