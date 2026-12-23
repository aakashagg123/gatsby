# Question bank: 53 design questions mapped to the lessons

*Part of [System design for the technical PM](./README.md)*

*Last reviewed: 2026-12 · Volatility: stable*

<!-- voice: human -->

Next week you're in a design review for a feature that touches payments, notifications and a new data store. You've read most of this track, and it all felt familiar while you were reading. Could you explain, out loud and without notes, what happens to a payment when the client retries after a timeout?

Familiar is not the same as known, and this page exists to show you the difference. It holds 53 questions that come up in design reviews and interviews, grouped by the kind of knowledge each one tests. Each row says how hard the question is and which lesson answers it. The way to use it is recall: pick a question, answer it aloud on a blank page in about five minutes, then read the lesson and mark what you missed. Pulling an answer out of your own head teaches far more than reading it a second time.

## From the show

Lewis C. Lin, whom his episode introduces as the author of the interview book *Decode and Conquer*, described the kind of question this page collects when he sorted technical interview questions into categories:

> "system design questions, which is like, hey, I want you to build Instagram Go, where it's really focused on the how, the technical how, and less about the what"
> — Lewis C. Lin, [*500,000 Professionals Have Used His Book To Crack Interviews at Big Companies*](https://www.youtube.com/watch?v=jkTPnrqs1zw), The Growth Podcast, around 40:02

That split between the how and the what is a useful test for a PM too. A product design question asks what to build and for whom. Every question below asks how it works and how it fails, which is the part a design review will press you on.

## How the list is organized

Think of the list as an index into the track. The levels are this track's judgment, not a standard: junior questions test fundamentals, mid questions test core designs, and senior questions test depth and tradeoffs. A strong answer at any level states its assumptions, gives numbers and says what happens when something fails.

The rows run in groups. Questions 1 to 10 cover building blocks, and 11 to 20 cover data and distributed systems. Questions 21 to 34 are classic product designs, 35 to 42 cover machine learning (ML) and generative AI systems, and 43 to 49 cover reliability and operations. Question 50 is the classic "type a URL" question from the foundations lesson, and questions 51 to 53 cover IDs, email delivery and configuration changes.

| # | Question | Level | Where |
| --- | --- | --- | --- |
| 1 | What does a design discussion test, and how do you spend 45 minutes? | Junior | [Read](./foundations-and-framework.md) |
| 2 | Why prefer stateless services and horizontal scaling? | Junior | [Read](./foundations-and-framework.md) |
| 3 | How do L4 and L7 load balancers differ, and what do health checks do? | Junior | [Read](./traffic-caching-apis-and-storage-choice.md) |
| 4 | Which caching strategies exist, and how do you avoid a stampede? | Mid | [Read](./traffic-caching-apis-and-storage-choice.md) |
| 5 | What does a CDN do, and when is it the right tool? | Junior | [Read](./traffic-caching-apis-and-storage-choice.md) |
| 6 | How do you choose between SQL and NoSQL? | Mid | [Read](./traffic-caching-apis-and-storage-choice.md) |
| 7 | How do message queues differ from event logs, and what do the delivery guarantees mean? | Mid | [Read](./data-infrastructure.md) |
| 8 | How do you design an API: REST, gRPC, GraphQL, pagination, idempotency? | Mid | [Read](./traffic-caching-apis-and-storage-choice.md) |
| 9 | Estimate the load and storage for a Twitter-like service. | Mid | [Read](./foundations-and-framework.md) |
| 10 | Design a rate limiter and distribute it. | Mid | [Read](./core-building-blocks.md) |
| 11 | Compare leader-follower, multi-leader and leaderless replication. | Mid | [Read](./distributed-data-and-consistency.md) |
| 12 | How do you shard a database, and what goes wrong? | Mid | [Read](./distributed-data-and-consistency.md) |
| 13 | Explain consistent hashing and virtual nodes. | Mid | [Read](./core-building-blocks.md) |
| 14 | What do CAP and PACELC say? | Mid | [Read](./distributed-data-and-consistency.md) |
| 15 | Explain the main consistency models with an example. | Senior | [Read](./distributed-data-and-consistency.md) |
| 16 | How do quorum reads and writes work? | Senior | [Read](./core-building-blocks.md) |
| 17 | What is consensus, and where do Raft and Paxos fit? | Senior | [Read](./distributed-data-and-consistency.md) |
| 18 | How do you keep data consistent across services: 2PC, sagas, outbox? | Senior | [Read](./distributed-data-and-consistency.md) |
| 19 | How do you generate unique IDs at scale? | Mid | [Read](./core-building-blocks.md) |
| 20 | Why can you not trust wall-clock time? | Senior | [Read](./distributed-data-and-consistency.md) |
| 21 | Design a URL shortener. | Mid | [Read](./web-scale-services.md) |
| 22 | Design a chat system. | Senior | [Read](./real-time-systems.md) |
| 23 | Design a news feed. | Senior | [Read](./web-scale-services.md) |
| 24 | Design find-nearby-drivers for ride hailing. | Senior | [Read](./location-and-geo-services.md) |
| 25 | Design a payment system. | Senior | [Read](./transactional-and-financial.md) |
| 26 | Design a short-video upload and processing pipeline. | Senior | [Read](./social-and-media-systems.md) |
| 27 | Design live streaming for tens of millions of viewers. | Senior | [Read](./social-and-media-systems.md) |
| 28 | Design a like button that updates for everyone at global scale. | Mid | [Read](./social-and-media-systems.md) |
| 29 | Design photo storage that serves a 15-year-old photo on demand. | Senior | [Read](./social-and-media-systems.md) |
| 30 | Design metrics collection and monitoring for thousands of servers. | Mid | [Read](./data-infrastructure.md) |
| 31 | Design search over a social graph. | Senior | [Read](./social-and-media-systems.md) |
| 32 | Design a swipe-and-match system. | Mid | [Read](./social-and-media-systems.md) |
| 33 | Design a delivery routing system. | Senior | [Read](./location-and-geo-services.md) |
| 34 | Design a notification system. | Mid | [Read](./web-scale-services.md) |
| 35 | How does ML system design differ from classic system design? | Mid | [Read](./ml-system-design.md) |
| 36 | Design a recommendation system for short videos. | Senior | [Read](./ml-system-design.md) |
| 37 | Design ads click prediction. | Senior | [Read](./ml-system-design.md) |
| 38 | Design product search ranking and listing classification. | Mid | [Read](./ml-system-design.md) |
| 39 | Design reverse image search over 100 billion images. | Senior | [Read](./ml-system-design.md) |
| 40 | Design an LLM chat service. | Senior | [Read](./genai-and-agent-platforms.md) |
| 41 | Design a platform that runs AI agents at scale. | Senior | [Read](./genai-and-agent-platforms.md) |
| 42 | How do you keep autonomous agents safe in production? | Senior | [Read](./genai-and-agent-platforms.md) |
| 43 | Reason about availability with SLIs, SLOs, SLAs and nines. | Junior | [Read](./numbers-and-formulas.md) |
| 44 | What should an observability setup include? | Mid | [Read](./reliability-and-operations.md) |
| 45 | Which resilience patterns prevent cascading failures? | Senior | [Read](./reliability-and-operations.md) |
| 46 | How do you deploy changes safely, including configuration? | Mid | [Read](./reliability-and-operations.md) |
| 47 | Design for regional failure: multi-region, RPO and RTO. | Senior | [Read](./reliability-and-operations.md) |
| 48 | How do you limit the blast radius of human error? | Mid | [Read](./reliability-and-operations.md) |
| 49 | What does a backup strategy that works look like? | Mid | [Read](./reliability-and-operations.md) |
| 50 | What happens when you type a URL and press Enter? | Junior | [Read](./foundations-and-framework.md) |
| 51 | Why might you choose a time-ordered ID such as UUIDv7 over a random UUIDv4 as a database key? | Mid | [Read](./core-building-blocks.md) |
| 52 | Design bulk email sending that mailbox providers accept rather than mark as spam. | Mid | [Read](./data-infrastructure.md) |
| 53 | One configuration change took down every region at once. How would you stage configuration changes so that can't happen again? | Senior | [Read](./reliability-and-operations.md) |

## How to answer well

Use the same steps every time. Scope the problem, estimate the load, sketch the design, go deep on the hardest part, and close with the tradeoffs and how it fails. The [foundations lesson](./foundations-and-framework.md) has the full framework, and [Numbers, formulas and papers](./numbers-and-formulas.md) has the figures most answers lean on.

Breadth and depth pull against each other. Covering many questions lightly shows range, and going deep on a few shows judgment, so mix both, and expect the senior rows to need depth. An answer you can derive from numbers beats one you remember, because a reviewer can push on a derivation and it holds. Each lesson covers its questions at the depth of a design review, so for a question that matters to your product, follow the lesson's sources further.

## Worked example: answering question 9

*An invented example: the inputs are assumed, and the results are script output from `system-design/code/estimator.py`.*

The question is "Estimate the load and storage for a Twitter-like service." Start by saying your assumptions: 200 million daily users, 2 posts each, 300 bytes per post and 100 reads per write. Then compute. 400 million posts a day divided by 86,400 seconds is about 4,630 writes per second, and reads are 100 times that, about 463,000 per second. Post text is 400 million × 300 bytes, about 120 gigabytes (GB) a day, or about 43.8 terabytes (TB) over a 365-day year.

Then say what the numbers mean, which is the part most answers skip. Reads dominate, so the design caches and precomputes feeds. Text is small, so storage will be dominated by media, which belongs in object storage behind a CDN. That conclusion is what a reviewer is listening for, more than the digits.

## Under the hood

The levels and the coverage column are a plain table in this file. Each link points to the lesson with the closest answer, so if you add a lesson, link it from the matching row. The code behind most answers is in `system-design/code/`, and `python3 system-design/code/test_examples.py` runs all of it.

## Where it goes wrong

- **Reading instead of recalling:** The answer feels familiar on the page, so you think you know it, and the gap shows up in the meeting.
- **Skipping the numbers:** A design with no estimate can't be judged, by you or by anyone else.
- **Naming tools:** "Use Kafka" is not a design until you say which problem it solves here and what it costs.
- **Ignoring failure:** An answer that never says what breaks, and what the user sees when it does, is half an answer.

## What to do next

- [ ] Answer ten questions aloud without notes, and time each one to about five minutes.
- [ ] Check that every answer included an estimate with units and said what happens on failure.
- [ ] Mark the rows you missed, and read those lessons first.
- [ ] Ask an engineer you trust to grade one answer.
- [ ] Ask your team which three of these questions they would struggle to answer for your own system.

## Related lessons

- [Foundations and framework](./foundations-and-framework.md) has the answer framework and a seven-stage practice plan.
- [Numbers, formulas and papers](./numbers-and-formulas.md) has the figures every answer uses.
- [Recap](./recap.md) has the systems at a glance and a self-test.
- [Technical product sense](../technical-product-sense/README.md) is about reading systems rather than designing them.
- [Evaluation and observability](../evaluation-and-observability/README.md) covers measuring what you build.

## Sources

- The question wording, the levels and the coverage column are this track's own. The levels are a judgment, not a standard.
- The worked example's inputs are invented, and its results are script output from `system-design/code/estimator.py`.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its [licence](https://github.com/aakashg/growth-podcast-transcripts/blob/main/LICENSE). The transcript text is machine-made and the quotes have not been checked against the audio.
