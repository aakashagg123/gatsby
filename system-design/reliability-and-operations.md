# Reliability and operations

*Part of [System design for the technical PM](./README.md)*

*Last reviewed: 2026-12 · Volatility: stable*

<!-- voice: human -->

It is Thursday afternoon, and your platform team wants to push a change to the quota rules for every region at once (an invented example). "It's only data," someone says. "No code changes, so no canary." The change looks harmless in review. Do you let it go out everywhere, or do you ask for it to roll out region by region, like code?

Hold that question while you read the 2025 incidents later in this lesson. Two of the three began with data or configuration rather than code, and the third with automation that rewrote a Domain Name System (DNS) record.

Every system fails. Reliability is the work of deciding how much failure is acceptable, noticing it fast, stopping it from spreading and recovering quickly. This lesson covers the targets that put a number on it, the patterns that contain it, and eight outages told from the operators' own write-ups. By the end you should be able to ask how any change reaches production, and what happens if it is wrong.

## Five parts of the job {#five-parts-of-the-job}

Reliability work has five parts, and each answers a different question.

- **Targets:** a service-level objective and an error budget say how much unreliability you can afford to spend.
- **Visibility:** metrics, logs and traces tell you what is wrong and where.
- **Resilience patterns:** timeouts, retries, circuit breakers and load shedding stop a small failure from becoming a large one.
- **Safe change:** canaries, feature flags and staged rollouts limit the damage your own changes can do.
- **Recovery:** several regions, cells and tested backups limit how long and how far a failure reaches.

Most large outages in the write-ups below were not caused by a brand-new kind of bug. They were a small change, or a small fault, plus a missing safeguard. That pattern is this lesson's reading of the eight cases, not a statistic, but it is the most useful thing to carry into a planning meeting.

## Layers of defence {#the-mental-model-layers-of-defence}

```mermaid
flowchart TB
  A["A change or a fault"] --> B["Safe rollout<br/>canary · flags · rollback"]
  B --> C["Resilience patterns<br/>timeout · breaker · shed load"]
  C --> D["Blast radius<br/>cells · regions"]
  D --> E["Recovery<br/>backups · failover · runbooks"]
```

No layer is perfect, so each one is there to catch what the layer above missed. A bad change that slips past the canary should meet a circuit breaker. A failure that gets past the breaker should be stuck inside one cell. And if all of that fails, a tested backup and a practised failover bring the service back.

## SLIs, SLOs, SLAs and error budgets {#slis-slos-slas-and-error-budgets}

A **service-level indicator (SLI)** is a measurement, such as the share of requests that succeed. A **service-level objective (SLO)** is the target for it, such as 99.9% over 30 days. A **service-level agreement (SLA)** is a contract with consequences, usually money back. The gap between 100% and the SLO is the **error budget**: at 99.9% over a 30-day month, that is 0.1% of 43,200 minutes, or 43.2 minutes of failure. Google's *Site Reliability Engineering* book describes the rule that follows. While there is budget left, new releases can go out, and if the budget is spent, releases are halted for a while. [Numbers, formulas and papers](./numbers-and-formulas.md) turns other targets into minutes.

The SLO is a product decision as much as an engineering one. Each extra nine costs more than the last, so set the target from what users need, not from what sounds impressive.

## Seeing what is wrong {#observability}

- **Metrics for services:** the **rate, errors and duration (RED)** method, from Tom Wilkie, tracks how many requests a service gets per second, how many fail and how long they take.
- **Metrics for resources:** the **utilization, saturation and errors (USE)** method, from Brendan Gregg, says "For every resource, check utilization, saturation, and errors."
- **Logs:** structured, with request and trace IDs, so you can follow one request across services.
- **Traces:** distributed tracing, for example with OpenTelemetry, shows where the time goes across services.
- **Alerts:** page people on what users feel, such as how fast the error budget is burning, not on every internal cause.

A rough division of labour, in this lesson's framing: metrics say something is wrong, traces show where, and logs explain why.

## Resilience patterns {#resilience-patterns}

- **Timeouts:** every network call gets one. An unbounded wait ties up a thread for as long as the other side is stuck.
- **Retries with backoff and jitter:** Amazon's Builders' Library warns that when a system is overloaded, "retries can make the overload worse instead of better". So clients wait longer between each try, which is backoff. They also add randomness to the wait, which is jitter, to "spread the retries around in time". A **retry budget** caps the extra load retries may add.
- **Circuit breakers:** after repeated failures, the breaker stops calling a failing dependency and fails fast. Martin Fowler's description has three states. Closed passes calls through, open returns an error without calling, and half-open lets one trial call through to see if the problem is fixed.
- **Bulkheads:** separate pools of threads or connections, so one bad dependency cannot use them all up.
- **Load shedding and backpressure:** refuse work early when overloaded, instead of accepting it and failing slowly.
- **Idempotency:** design every operation so a retry is safe. The [transactional and financial](./transactional-and-financial.md) lesson shows why this matters for money.

## Safe change {#safe-change}

Roll out gradually. A **canary** exposes a change to a small slice of traffic, compares its health with the rest, and then widens or rolls back automatically. **Blue-green** deployment keeps the old version running, so switching back is instant. **Feature flags** separate deploying code from turning it on. And configuration, policy data and rule files are changes too. Review them, test them and roll them out in stages, because three of the eight cases below began with exactly that kind of change.

## Regional failure and recovery {#regional-failure-and-recovery}

The **recovery point objective (RPO)** is how much data you can afford to lose. The **recovery time objective (RTO)** is how long recovery may take. **Active-passive** keeps a standby region ready and is simpler to run. **Active-active** serves from several regions at once and needs a way to handle conflicting writes, or a rule that gives each piece of data one owning region. Practise failover on a schedule. Keep your recovery tools independent of the thing that failed, because two of the cases below, at Meta and at Amazon S3, show recovery tools going down with the system.

## Blast radius {#blast-radius}

Partition the system into **cells**: complete, independent copies of the stack, each serving a subset of customers. A bad change or a fault then reaches only one cell. Add guardrails to operational tools as well. They should check their inputs, remove capacity slowly and refuse to go below a safe minimum.

## Backups that restore {#backups-that-restore}

Use more than one backup method, and keep copies off site. Archive the database's write-ahead log continuously, so you can restore to any point in time. Alert when a backup job fails or produces a file that is suspiciously small. Above all, test restores on a schedule, because a backup that has never been restored is a hope rather than a plan.

## Three outages from 2025 {#three-outages-from-2025}

*Each summary uses only what the operator's own write-up states, as listed in Sources.*

**Google Cloud, 12 June 2025: policy data that reached every region in seconds.** Service Control is the core binary in Google Cloud's policy check system, and it reads quota and policy information from a regional datastore. On 29 May 2025, a new feature added quota policy checks to it. Google's report says the failing code path "was never exercised" during that rollout, because only a policy change would trigger it. The change also had neither proper error handling nor a feature flag. On 12 June, a policy change with "unintended blank fields" was inserted into the regional Spanner tables that Service Control reads. Because quota management is global, "this metadata was replicated globally within seconds". Every region hit a null pointer, and the binaries went into a crash loop.

Within 10 minutes the root cause was found and a "red-button" switch to disable the serving path was being put in place, and within 40 minutes it was rolled out. Then a second problem began. In the large us-central1 region, restarting Service Control tasks "created a herd effect" on the infrastructure it depends on. The report says Service Control "did not have the appropriate randomized exponential backoff implemented to avoid this". That region took up to about 2 hours 40 minutes to fully recover. The page gives two time spans: its header says the incident ran from 10:51 to 18:18 US/Pacific, and its mini report says 10:49 to 13:49. The fixes include feature flags, off by default, for all changes to critical binaries, and an audit for randomized exponential backoff. Google also says globally replicated data will spread in steps, with time to validate it.

**Cloudflare, 18 November 2025: a file that doubled in size.** Cloudflare's post says its network began failing to deliver core traffic at 11:20 Coordinated Universal Time (UTC). A permissions change in one of its database systems made a query return duplicate rows. The feature file that the Bot Management system builds from that query "doubled in size". The post says the file is refreshed every few minutes and published to the entire network. The software that reads it has a limit of 200 features, "well above our current use of ~60 features". The larger file broke that limit, and the proxy code panicked. The outage flickered at first. The file was rebuilt every five minutes, and only runs on database nodes that had received the change produced a bad file, so good and bad versions alternated. The post says the issue "was not caused, directly or indirectly, by a cyber attack." Core traffic was largely flowing by 14:30 UTC, and all systems were normal by 17:06. The fixes listed include treating Cloudflare-generated configuration files with the same care as user input, and "Enabling more global kill switches for features".

**AWS, 19 and 20 October 2025: an empty DNS record.** Amazon Web Services (AWS) says the disruption in its Northern Virginia (us-east-1) region began at 11:48 PM Pacific Daylight Time (PDT) on 19 October. It ended at 2:20 PM PDT on 20 October, about 14 and a half hours later. The trigger was "a latent race condition" in the automation that manages the DNS records for DynamoDB, its database service. A delayed process applied an old plan over a newer one, a clean-up step then deleted that old plan, and the regional endpoint was left with an empty DNS record. Clients could not open new connections to DynamoDB, and its errors lasted until 2:40 in the morning, PDT. Other services depended on it. The system that manages the physical servers behind EC2 had entered what AWS calls "congestive collapse" by the time DynamoDB came back, and engineers had to restart its hosts. Health checks for the Network Load Balancer (NLB) then flapped while network state for new servers caught up. AWS says it has disabled the automation that plans and applies DynamoDB's DNS records worldwide until the race is fixed. It is also adding a "velocity control" that limits how much capacity one NLB can remove during a failover.

## Five older cases {#case-studies-from-operators-own-postmortems}

**Cloudflare, 2 July 2019: a regular expression, deployed everywhere.** A new rule for the web application firewall (WAF) held a regular expression that caused "excessive backtracking". It used up every central processing unit (CPU) core that handled web traffic across the network. The standard procedure for a rule change "specifically allows it to be pushed globally", so it reached everything at once. Cloudflare's post says the service was down for 27 minutes. The firewall was switched off globally at 14:07, and by 14:09 traffic and CPU were back to expected levels. The fixes listed include restoring a removed CPU protection and checking all 3,868 managed rules. They also add performance profiling for rules to the test suite, a move to a regex engine with run-time guarantees, and staged rollouts for rules.

**Meta, 4 October 2021: a maintenance command and a DNS safeguard.** During routine maintenance, a command meant to assess the capacity of the global backbone took down all the backbone's connections. The post says "a bug in that audit tool prevented it from properly stopping the command". Meta's DNS servers are built to withdraw their Border Gateway Protocol (BGP) route announcements when they cannot reach the data centres, and so they did. The post says this made it impossible for the rest of the internet to find Meta's servers, even though the DNS servers were still running. Engineers had to go to the data centres in person to restart systems. The post gives no overall duration. This lesson's reading is that safeguards need safeguards, and recovery access must not depend on the network that failed.

**Amazon S3, 28 February 2017: a mistyped input.** An authorized team member using an established playbook meant to remove a small number of servers. One of the inputs to the command was entered incorrectly, and a larger set was removed. They included servers for two subsystems: the index, which tracks where objects live, and placement, which allocates space for new data. Both needed a full restart, and AWS said it had not completely restarted them in its larger regions "for many years". The index subsystem was fully recovered at 1:18 PM Pacific Standard Time (PST) and placement at 1:54 PM. The status dashboard could not be updated at first, because its admin console depended on S3. AWS changed the tool to remove capacity more slowly and to refuse to go below minimum capacity. It also audited other tools and planned to split services into smaller partitions it calls cells.

**GitLab, 31 January 2017: backups nobody had tested.** An engineer, working to resync a database replica, wiped the database directory on the primary instead of the secondary. About 300 gigabytes (GB) were gone before the command was stopped. The daily dump had been failing because it used an older client version than the database. Its failure emails were rejected because they lacked Domain-based Message Authentication, Reporting and Conformance (DMARC) set-up, so nobody knew. Cloud disk snapshots were not enabled for the database servers, and replication could not help. The team restored from a snapshot taken about six hours earlier. The post estimates at least 5,000 projects, 5,000 comments and roughly 700 users were lost. It also says that "nobody was responsible for testing this procedure". The follow-ups include hourly snapshots, automated tests of restores, a look at point-in-time recovery and an owner for data durability.

**Cloudflare, 1 January 2017: time went backwards.** When a leap second arrived, a calculation of elapsed time came out negative. That value reached a random-number function that "promptly panics if its argument is negative". Only customers using canonical name (CNAME) records were affected, at about 0.2% of DNS queries at peak. The post says the root cause was "the belief that *time cannot go backwards*". Google recommends a different approach to leap seconds: a 24-hour linear "smear" from noon to noon UTC, during which each second runs about 11.6 microseconds longer than normal.

## Worked example: a blip, a storm and a rollout

*The loads, rates and thresholds are invented. Every result is script output from `circuit_breaker.py`, `retries.py` and `canary.py` in `system-design/code/`, which assert them.*

**Circuit breaker:** a dependency fails three times and the breaker opens. In the next 20 seconds, 20 calls are refused without touching the dependency. At 31 seconds, once the 30-second wait has passed, one trial call goes through. It fails, so the breaker opens again. After another wait, at 62 seconds, a second trial succeeds and the breaker closes.

**Retry storm:** a service can handle 100 requests per second and is offered 90. For one second it returns errors to everyone. Clients that retry each failed request three times in the next second turn 90 failures into 270 retries, so the offered load becomes 90 + 270 = 360. Most of those fail again and are retried again. The service stays overloaded for all 24 seconds left in the 30-second run, and in the simulation it never recovers on its own. With jittered retries capped by a budget of 10% of the base load, at most 9 retries are added in any second. The peak is 96 per second, and the service is never overloaded again.

This is the shape of the second half of the Google Cloud outage. Once the bad path was switched off, the crowd of tasks restarting together, without randomized exponential backoff, overloaded the database they all depended on. The cure was the same as in the script: slow the crowd down and spread it out. Google's report says engineers throttled task creation and routed traffic to multi-regional databases to reduce the load.

**Canary:** a bad version has an 8% error rate against a baseline of 0.2%. A staged rollout checks the new version at 1%, 10%, 50% and 100% of traffic, and rolls back if its error rate is more than one point above the baseline. The bad version is rolled back at the first stage, with only 1% of traffic exposed. A good version passes every stage and completes.

## The tradeoffs, with their costs

- **More nines against cost:** each nine costs more than the last, in hardware, people and slower releases.
- **Retries against overload:** retries rescue brief faults, and you pay with the risk of keeping an overload going.
- **Fast rollout against safe rollout:** a staged rollout slows every release, and it buys you a bad change that reaches 1% instead of 100%.
- **Fast global data against staged data:** pushing quota, policy or rule data everywhere in seconds keeps it consistent, and you pay when bad data arrives everywhere in seconds too.
- **Active-active against active-passive:** serving from several regions raises availability, and you pay with conflict handling.
- **Strict tools against flexible tools:** guardrails slow operators down, and they stop the mistyped command.
- **Alerting on symptoms against causes:** fewer, better pages cost you some early detail.

## Under the hood

The scripts use a fake clock and fixed random seeds, so every run gives the same numbers. `circuit_breaker.py` is a state machine with closed, open and half-open states. `retries.py` simulates a retry storm and the same load with a retry budget and jitter. `canary.py` rolls a change out in stages and rolls back when the canary slice is worse than the baseline. The breaker's whole decision fits in a few lines:

```python
def record(self, now, ok):
    if ok:
        self.state, self.failures = "closed", 0
    else:
        self.failures += 1
        if self.state == "half-open" or self.failures >= self.threshold:
            self.state, self.opened_at = "open", now
```

A success closes the breaker and clears the count. A failure in the half-open state, or a run of failures that reaches the threshold, opens it and notes the time, so the reset timer starts again.

## Where it goes wrong

- **A global change with no stages:** one push, of code or of data, reaches every machine within seconds or minutes.
- **A retry storm:** clients multiply the load on a struggling service, or a crowd of restarts hits the same dependency together.
- **A cascading failure:** a slow dependency fills every thread, and the failure spreads upward.
- **Recovery that depends on the failed system:** dashboards, DNS and access tools go down together.
- **A limit nobody tested:** an input grows past a hard limit, such as the 200-feature cap, and the code that reads it crashes instead of refusing the input.
- **Untested backups:** they fail when needed, and nobody noticed they were failing.
- **Alert fatigue:** pages fire on causes rather than on user pain, so people stop reading them.
- **No owner:** reliability work that belongs to everyone belongs to no one.

## What to do next

- [ ] Ask for the SLO of each main user journey and how much error budget is left this month.
- [ ] Ask how a configuration or policy change reaches production, and whether it is staged like code.
- [ ] Ask whether every retry uses backoff with jitter and a budget, including retries on restart.
- [ ] Ask which global kill switches exist, who can use them and when each was last tested.
- [ ] Ask whether operational tools check their inputs and refuse to go below safe minimums.
- [ ] Ask for the RPO and RTO in writing, and when failover was last practised.
- [ ] Ask when a backup was last restored, how long it took and who owns durability.
- [ ] Check that recovery tools, status pages and access work when the main system is down.

## Related lessons

- [Reliability and failure](../technical-product-sense/reliability-and-failure.md) covers the same tools from the product side.
- [Incidents and postmortems](../technical-product-management/incidents-and-postmortems.md) covers the PM's job during and after an outage.
- [Launches, rollouts and migrations](../technical-product-management/launches-rollouts-and-migrations.md) covers staged releases from the delivery side.
- [Numbers, formulas and papers](./numbers-and-formulas.md) covers nines, downtime and availability maths.
- [Distributed data and consistency](./distributed-data-and-consistency.md) covers replication and failover.
- [Traffic, caching, APIs and storage choice](./traffic-caching-apis-and-storage-choice.md) covers health checks, draining and cold caches.
- [AI security and guardrails](../ai-security-and-guardrails/README.md) covers limits and kill switches for agents.

## Sources

- Google Cloud, [incident report for 12 June 2025](https://status.cloud.google.com/incidents/ow5i3PPK96RduMcb1SsW), as of 2026-12-21: Service Control and the 29 May feature; "unintended blank fields"; "replicated globally within seconds"; the red-button within 10 and 40 minutes; the us-central1 "herd effect" and missing "randomized exponential backoff"; "up to ~2h 40 mins"; the two time spans; remediation.
- Cloudflare, [*Cloudflare outage on November 18, 2025*](https://blog.cloudflare.com/18-november-2025-outage/), 18 November 2025, as of 2026-12-21: the start at 11:20 UTC, the feature file that "doubled in size", the 200-feature limit, five-minute regeneration, "not caused ... by a cyber attack", recovery at 14:30 and 17:06, and remediation. The page carries text addressed to automated agents, which this lesson treated as page content only.
- Amazon Web Services, [summary of the DynamoDB service disruption in the Northern Virginia region](https://aws.amazon.com/message/101925/), October 2025, as of 2026-12-21: 11:48 PM PDT on 19 October to 2:20 PM PDT on 20 October; "a latent race condition"; the empty DNS record; DynamoDB errors until 2:40 in the morning PDT on 20 October; "congestive collapse"; NLB health checks; disabled automation and "velocity control".
- Cloudflare, [*Details of the Cloudflare outage on July 2, 2019*](https://blog.cloudflare.com/details-of-the-cloudflare-outage-on-july-2-2019/), 12 July 2019, as of 2026-12-21.
- Santosh Janardhan, [*More details about the October 4 outage*](https://engineering.fb.com/2021/10/05/networking-traffic/outage-details/), Meta, 5 October 2021, as of 2026-12-21.
- Amazon Web Services, [summary of the Amazon S3 service disruption in the Northern Virginia region](https://aws.amazon.com/message/41926/), 2017, as of 2026-12-21: the mistyped input, the index and placement subsystems, recovery at 1:18 PM and 1:54 PM PST, and the tool changes.
- GitLab, [*Postmortem of database outage of January 31*](https://about.gitlab.com/blog/postmortem-of-database-outage-of-january-31/), 10 February 2017, as of 2026-12-21.
- Cloudflare, [*How and why the leap second affected Cloudflare DNS*](https://blog.cloudflare.com/how-and-why-the-leap-second-affected-cloudflare-dns/), 1 January 2017, as of 2026-12-21.
- Google, [*Leap Smear*](https://developers.google.com/time/smear), as of 2026-12-21: a "24-hour linear smear from noon to noon UTC"; each smeared second about 11.6 microseconds longer than a standard second.
- Marc Alvidrez, ["Embracing Risk"](https://sre.google/sre-book/embracing-risk/), chapter 3 of Google's *Site Reliability Engineering* book, sre.google, as of 2026-12-21: the error budget and halting releases once it is spent.
- Amazon Builders' Library, [*Timeouts, retries, and backoff with jitter*](https://builder.aws.com/content/3EumjoZascWd1oZiEgL8ORlv3qE/timeouts-retries-and-backoff-with-jitter), as of 2026-12-21: retries can make an overload worse; jitter spreads retries in time; a token bucket limits retries.
- Martin Fowler, [*CircuitBreaker*](https://martinfowler.com/bliki/CircuitBreaker.html), 6 March 2014, as of 2026-12-21: closed, open and half-open states, and the trial call.
- Brendan Gregg, [*The USE Method*](https://www.brendangregg.com/usemethod.html), as of 2026-12-21; Grafana Labs, [*The RED Method: How to instrument your services*](https://grafana.com/blog/2018/08/02/the-red-method-how-to-instrument-your-services/), 2018, as of 2026-12-21: rate, errors and duration, from a talk by Tom Wilkie.
- The opening is an illustration, not a real event. The loads, rates and thresholds in the worked example are invented, and the results are script output from `system-design/code/circuit_breaker.py`, `retries.py` and `canary.py`.
