# Daily module refresh log

Tracks a recurring automated job (a Routine, fired daily at 9am IST /
03:30 UTC) that picks one module per day — the most overdue module in the
highest-priority tier (see `tier` and `cadence_days` below) — and grounds it in
real, current, expert-level knowledge on two axes: **accuracy** (every
checkable claim, not a sampled subset, is still true) and
**comprehensiveness** (the module covers what a current expert
practitioner would expect for this topic, at this depth, today — a
missing framework or superseded technique is as real a defect as a wrong
fact). Every run reads the full module before researching, not a grep
sweep. Scope stays conservative on structure — it corrects and fills
within existing lessons; it does not add new lessons or restructure a
module, flagging anything that large instead. Every run advances the
table below, whether or not it found something to fix, so the rotation
always moves forward.

`tier` ranks priority for the AI-PM curriculum (1 is picked first): tier 1 is PM craft and
AI foundations, tier 2 is core agent and infrastructure topics, tier 3 is engineer build tracks
and stable fundamentals. `cadence_days` is how many days may pass before a module is due
again. A module is due when `last_refreshed` is `never` or older than its cadence. The job
picks the lowest tier number among due modules.

| id | path | build script | tier | cadence_days | last_refreshed |
|---|---|---|---|---|---|
| technical-product-management | technical-product-management/ | scripts/build_technical_product_management.py | 1 | 45 | 2026-11-28 |
| technical-product-sense | technical-product-sense/ | scripts/build_technical_product_sense.py | 1 | 45 | 2026-12-06 |
| product-sense | product-sense/ | scripts/build_product_sense.py | 1 | 45 | 2026-11-27 |
| business-acumen | business-acumen/ | scripts/build_business_acumen.py | 1 | 45 | 2026-11-12 |
| ai-assisted-development | ai-assisted-development/ | scripts/build_ai_assisted_development.py | 1 | 45 | 2026-11-13 |
| building-ai-native-products | building-ai-native-products/ | scripts/build_building_ai_native_products.py | 1 | 45 | 2026-12-08 |
| explainers | explainers/ | scripts/build_explainers.py | 1 | 45 | 2026-11-10 |
| fine-tuning | fine-tuning/ | scripts/build_fine_tuning.py | 1 | 45 | 2026-11-14 |
| transformers | transformers/ | scripts/build_transformers.py | 1 | 45 | 2026-12-26 |
| knowledge-graphs | knowledge-graphs/ | scripts/build_knowledge_graphs.py | 1 | 45 | 2026-11-16 |
| ai-engineering | content/ | scripts/build_html.py | 1 | 45 | 2026-11-18 |
| agentic-ai | agentic-ai/ | scripts/build_agentic_ai.py | 2 | 30 | 2026-12-12 |
| generative-ai | generative-ai/ | scripts/build_generative_ai.py | 2 | 30 | 2026-11-02 |
| llms | llms/ | scripts/build_llms.py | 2 | 30 | 2026-12-12 |
| api-integrations | api-integrations/ | scripts/build_api_integrations.py | 2 | 30 | 2026-11-01 |
| rag-vector-databases | rag-vector-databases/ | scripts/build_rag_vector_databases.py | 2 | 30 | 2026-11-11 |
| memory-and-context | memory-and-context/ | scripts/build_memory_and_context.py | 2 | 30 | 2026-11-03 |
| tool-calling | tool-calling/ | scripts/build_tool_calling.py | 2 | 30 | 2026-10-31 |
| ai-agents | ai-agents/ | scripts/build_ai_agents.py | 2 | 30 | 2026-10-30 |
| agentic-workflows | agentic-workflows/ | scripts/build_agentic_workflows.py | 2 | 30 | 2026-11-08 |
| evaluation-and-observability | evaluation-and-observability/ | scripts/build_evaluation_and_observability.py | 2 | 30 | 2026-12-11 |
| ai-security-and-guardrails | ai-security-and-guardrails/ | scripts/build_ai_security_and_guardrails.py | 2 | 30 | 2026-11-22 |
| cost-optimization | cost-optimization/ | scripts/build_cost_optimization.py | 2 | 30 | 2026-10-29 |
| prompt-engineering | prompt-engineering/ | scripts/build_prompt_engineering.py | 2 | 30 | 2026-11-09 |
| context-engineering | context-engineering/ | scripts/build_context_engineering.py | 2 | 30 | 2026-12-11 |
| harness-engineering | harness-engineering/ | scripts/build_site.py | 3 | 90 | 2026-09-20 |
| flowable | flowable/ | scripts/build_site.py | 3 | 90 | 2026-09-20 |
| cnns | cnns/ | scripts/build_cnns.py | 3 | 90 | 2026-12-26 |
| system-design | system-design/ | scripts/build_system_design.py | 3 | 90 | 2026-12-23 |
| first-principles | first-principles/ | scripts/build_first_principles.py | 3 | 90 | 2026-09-21 |
| machine-learning | machine-learning/ | scripts/build_machine_learning.py | 3 | 90 | 2026-12-26 |
| tensors | tensors/ | scripts/build_tensors.py | 3 | 90 | 2026-12-26 |
| access-control | access-control/ | scripts/build_access_control.py | 3 | 90 | 2026-12-28 |
| learning-paths | learning-paths/ | scripts/build_learning_paths.py | 3 | 90 | 2026-10 |

## Run history

(The daily job appends one line per run below, oldest first: date, module,
outcome — "fixed: <short description>" or "verified, no changes needed" —
and a link to the merged PR.)

- 2026-09-20 — ai-engineering — verified, no changes needed. Checked the
  one genuinely time-sensitive, verifiable claim in the module
  (`content/02-reliable-outputs/model-routing.md`'s description of GPT-5's
  real-time router shipping as the default architecture, August 2025)
  against a live web search — accurate as stated. No pricing figures,
  benchmark numbers, or fragile superlatives elsewhere in the module's 28
  lesson files to go stale; historical/technical references (DeepSeek-V2's
  MLA, the "DeepSeek moment," the GPT-4 drift debates) are correctly
  framed as dated history, not current-state claims.
- 2026-09-20 — harness-engineering — fixed: the course's "defaults to the
  latest model" claim was stale across 24 files (prose + runnable code
  examples). Every reference to Claude Opus 4.8 (`claude-opus-4-8`) as
  "the latest model" updated to Opus 5 (`claude-opus-5`); the two files
  framing a model-family overview ("the Claude 4.x family") updated to
  "the Claude 5 family," including Sonnet 4.6 -> Sonnet 5 and
  Fable 5 -> Fable 5.1. Haiku 4.5 references left as-is — that generation
  is still current. Scope: `phases/00-setup-and-tooling/`,
  `01-llm-io-foundations/`, `02-the-agent-loop/`, `03-tool-engineering/`,
  `04-context-engineering/`, `16-observability-and-cost/`,
  `18-production-and-deployment/`, `19-capstone-coding-agent/`.
- 2026-09-20 — flowable — fixed: two Camunda references were stale.
  (1) Camunda 7's landscape-table "tax" said only "end-of-life path," but
  Camunda 7 Community Edition is now fully EOL (no more updates since
  October 2025; Enterprise stays on LTS support to 2030) — updated in
  Phase 0's landscape lesson and its quadrant-chart label. (2) Camunda 8's
  "exporter-based history" description is outdated since the 8.8 release
  unified history into the Orchestration Cluster (no more separate,
  pluggable exporter pipeline) — updated in Phase 0's landscape lesson,
  Phase 10's competitive-landscape rematch lesson, and its
  `competitive-matrix.md` output. Left unchanged after verification:
  Flowable's `asyncLeave` "6.7+" version-floor claim (still a valid
  minimum, not a "latest version" claim), Temporal's "no business-facing
  artifact" characterization, and BPMN 2.0/DMN/CMMN spec-currency claims.
  Sources checked (8): Camunda's Feb 2025 Camunda 7 Enterprise EOL-extension
  announcement (camunda.com/blog/2025/02/camunda-7-enterprise-end-of-life-extension);
  Camunda's Nov 2025 "What's different: Orchestration Cluster in Camunda 8.8"
  post (camunda.com/blog/2025/11/whats-different-orchestration-cluster-camunda-88);
  Camunda 8.8 release notes and docs on the Orchestration Cluster
  architecture; Camunda's official product lifecycle/EOL policy page;
  Camunda 7 vs 8 migration guidance docs; Flowable's GitHub releases/changelog
  for the 6.7+ `asyncLeave` flag; Temporal's public docs on its
  code-first workflow model; the OMG BPMN 2.0.2 / DMN 1.5 / CMMN 1.1
  specification pages confirming no newer ratified major version has
  superseded them.
- 2026-09-20 — ai-engineering — re-verified under the stricter two-pass
  methodology (retroactive; the original run above used Pass A fragile-fact
  grep only). Pass B picked 3 load-bearing substantive claims and
  researched each independently, seeking disconfirming evidence: (1)
  `model-routing.md`'s GPT-5-router claim — still accurate; GPT-5's router
  architecture is documented as shipped in its August 2025 system card,
  and the claim is correctly framed as a past-tense historical fact, not
  a "current latest" claim, even though GPT-5.5/5.6 have since shipped.
  (2) `inference-stack-tradeoffs.md`'s "DeepSeek moment" open-weight-wave
  framing (R1, Qwen3, Kimi K2 "kept frontier-adjacent capability within
  reach ... ever since") — the named models are now a superseded
  generation (Kimi K3, Qwen3.8, DeepSeek V4, GLM-5.3 have since shipped),
  but the claim itself — that this wave marked open-weight models
  becoming commodity-budget-competitive — is still true and, if anything,
  more true today; left unchanged as a correctly-dated historical
  reference, not a "current SOTA" claim. (3)
  `finetune-vs-icl-vs-rag.md`'s citation of Google's *Agents* whitepaper
  "targeted learning" taxonomy (in-context learning / retrieval-based ICL
  / fine-tuning) — confirmed accurate against the whitepaper's actual
  content. No changes needed. Sources checked (8): OpenAI's GPT-5 system
  card (openai.com/index/gpt-5-system-card); Wikipedia's GPT-5.5 entry;
  a Sept 2026 GPT-5 overview (botpress.com/blog/everything-you-should-know-about-gpt-5);
  a 2026 open-weight-model comparison (wavect.io/blog/open-weight-llm-comparison-2026);
  a Kimi K2/DeepSeek-R1/Qwen3/GLM-4.5 2026 guide (turingpost.com/p/chinesemodels);
  Artificial Analysis's tracker of recent open-weight launches
  (artificialanalysis.ai/articles/recent-open-weights-model-launches);
  a summary of Google's *Agents* whitepaper (hyperbolic.ai/blog/summary-of-google-ai-white-paper-agents);
  and a second independent summary of the same whitepaper
  (medium.com/@sayantann7 — "Unpacking Google's Vision for AI Agents").
- 2026-09-20 — harness-engineering — re-verified under the stricter
  two-pass methodology beyond the model-name fix already shipped above
  (retroactive). Pass A: grepped for pricing/context-window/benchmark
  numbers beyond model ids — found only two pre-hedged "illustrative —
  verify current pricing" placeholders in the cost-accounting lesson,
  already correctly caveated. Pass B: checked whether Phase 12 (MCP &
  extensibility) teaches anything affected by MCP's real 2026-07-28 spec
  revision — the largest since the protocol launched, deprecating Roots,
  Sampling, Logging, and Dynamic Client Registration (DCR to CIMD).
  Confirmed none of those four deprecated capabilities are covered by the
  course's MCP lessons, which teach only the wire protocol fundamentals,
  tools/resources/prompts, servers/clients, skills, and plugins — so the
  deprecations don't affect this module's content. Also checked Phase 8's
  permission-modes lesson and Phase 11's plan-mode lesson against current
  product behavior descriptions — both are from-scratch conceptual
  implementations (not claims about a specific product's current UI), so
  nothing to update. No further changes needed. Sources checked (6): the
  MCP spec blog's 2026-07-28 release announcement
  (blog.modelcontextprotocol.io/posts/2026-07-28); the MCP 2026 roadmap
  post (blog.modelcontextprotocol.io/posts/2026-mcp-roadmap); Wikipedia's
  Model Context Protocol entry; a 2026 MCP adoption/update report
  (tech-insider.org/ie/model-context-protocol-mcp-update-2026); an MCP
  spec version-timeline reference (hidekazu-konishi.com/entry/mcp_specification_version_timeline);
  and a Claude Code features/settings reference for 2026
  (hidekazu-konishi.com/entry/claude_code_features_settings_reference_2026).
- 2026-09-21 — first-principles — fixed: one substantive-content issue found
  after checking 4 load-bearing claims. `traps-and-limits.md`'s
  Dunning-Kruger bullet stated the effect as settled fact ("the less you
  know... the more confident you feel"), but a real, ongoing academic
  dispute (Gignac & Zajenkowski 2020; Blair Fix's 2022 autocorrelation
  critique; continuing through 2024-2025 replication work) argues the
  original effect is substantially a statistical artifact of noisy
  self-assessment rather than a distinct cognitive bias. Reframed the
  bullet as "Overconfidence from thin knowledge (popularly Dunning-Kruger)"
  with an honest note on the dispute, keeping the practical teaching point
  intact — the underlying caution (a little knowledge is dangerous for
  first-principles thinking) holds regardless of the statistical mechanism.
  Left unchanged after verification: the SpaceX "~2% of price is raw
  materials" figure (`what-is-first-principles.md`, `recap.md`) — widely
  and consistently corroborated; the "10,000 hours" correction
  (`recap.md`) — already correctly hedges toward Ericsson's actual
  "deliberate practice, not raw hours" finding, consistent with current
  scholarship; Charlie Munger's "80-90 important models" quote
  (`mental-models-latticework.md`) — verified as an accurate quotation.
  Sources checked (8): Blair Fix's "The Dunning-Kruger effect is
  autocorrelation" (myhub.ai/items/the-dunning-kruger-effect-is-autocorrelation-economics-from-the-top-down);
  Gignac & Zajenkowski (2020), "The Dunning-Kruger effect is (mostly) a
  statistical artefact" (researchgate.net/publication/340361120); a 2024
  discussion of the ongoing statistical debate
  (benjamintseng.com/2024/03/nope-the-dunning-kruger-effect-is-just-bad-statistics);
  a philosophy-of-science discussion of the dispute, including Kruger's own
  2002 rebuttal (dailynous.com/2022/04/25/dunning-kruger-discussion); a
  breakdown of Musk's SpaceX raw-material-cost analysis
  (medium.com/@ahmet_celebi's "Elon Musk's First Principles in the
  Factory"); a sourced list of Charlie Munger's mental models confirming
  the "80 or 90" quote (sourcesofinsight.com/charlie-munger-mental-models);
  Scott Young's 2024 "The 10,000-Hour Rule Is a Myth"
  (scotthyoung.com/blog/2024/01/23/10000-hr-rule-myth); and a retrospective
  on Ericsson's own objections to the popularized rule
  (davidepstein.com/father-of-the-10000-hours-rule-passes-away).
- 2026-09-21 — product-sense — fixed: `product-sense-for-ai.md`'s "patterns
  users now expect" section named ChatGPT's "Pulse" morning-digest feature
  as a live example of proactive AI — OpenAI sunset Pulse on June 17, 2026,
  folding the capability into general-purpose "scheduled tasks." Updated
  the parenthetical to note the rename/sunset explicitly, keeping the
  underlying teaching point (proactive AI needs consent and restraint)
  intact, since the pattern itself didn't go away, only the branded
  feature name did. Left unchanged after verification: the broader "2025
  reset [user reference points]" framing and its four named patterns
  (deep-research modes, proactive AI, persistent memory, visible
  thinking) — all four are still the current standard as of 2026, per
  live research, and "2025" is correctly used as a historical origin
  point, not a "current state" claim; the Air Canada chatbot
  refund-policy incident (`recap.md`) — verified accurate down to the
  ruling date (Feb 14, 2024) and refund amount (CAD $650.88); the PM
  Handbook interview attributions naming PMs' employers as "Google,
  Twitter, Facebook, Yammer" (`recap.md`) — correctly reflects where
  those interviewees worked *at the time*, not a claim about current
  company names (Twitter/X, Facebook/Meta) that needs updating; and
  `communication.md`'s "60% of 200 surveyed users" figure — a labeled
  illustrative example, not a live statistic. Sources checked (7): OpenAI
  ChatGPT Pulse launch coverage (techcrunch.com/2025/09/25/openai-launches-chatgpt-pulse-to-proactively-write-you-morning-briefs);
  a 2026 report on Pulse's sunset into scheduled tasks
  (justinmckelvey.com/blog/chatgpt-pulse); a 2026 AI-agent-memory research
  survey (mem0.ai/blog/state-of-ai-agent-memory-2026); a roundup of 2026
  personal-AI-assistant memory products (vellum.ai/blog/best-personal-ai-assistants-with-memory);
  a 2026 UX design-trends report confirming transparency/multimodal as
  *additional* trends, not a replacement for the four named patterns
  (designlab.com/blog/ai-in-ux-product-design-trends-2026); the American
  Bar Association's analysis of the Air Canada tribunal ruling
  (americanbar.org/groups/business_law/resources/business-law-today/2024-february/bc-tribunal-confirms-companies-remain-liable-information-provided-ai-chatbot);
  and The Hill's report confirming the CAD $650.88 refund figure
  (thehill.com/business/4476307-air-canada-must-pay-refund-promised-by-ai-chatbot-tribunal-rules).
- 2026-09-21 — technical-product-sense — expanded: first run under the
  strengthened accuracy-and-comprehensiveness standard. Read all 9 lessons
  plus README and recap in full (not a grep sweep) before researching.
  Found and closed 3 genuine comprehensiveness gaps, all source-confirmed
  before writing: (1) `apis-and-contracts.md` covered only REST-shaped
  contracts, with no mention of GraphQL or gRPC despite hybrid
  REST+GraphQL+gRPC architectures being the confirmed 2026 enterprise
  norm — added a "REST isn't the only shape" section. (2)
  `security-and-privacy.md` listed HIPAA/PCI/GDPR as the regulated
  categories to know but never mentioned the EU AI Act, despite this
  being an AI-PM-focused curriculum and the Act reaching active
  enforcement in August 2026 — added a bullet with the current
  enforcement timeline and cross-linked to `ai-security-and-guardrails`'s
  deeper treatment. (3) `data-and-the-data-model.md` never mentioned
  eventual consistency or the CAP theorem, even though the site's own
  `eventual-consistency` glossary entry already claimed this lesson as
  its `see` link — a real, pre-existing broken promise to readers, not a
  hypothetical gap. Added a "Consistency is a spectrum, not a given"
  section, a failure mode, a checklist item, and a cross-link to
  `system-design/core-building-blocks.md`'s deeper mechanics, closing the
  glossary's dangling reference. Accuracy pass: verified the "nines"
  downtime math (8.7 hrs/yr at 99.9%, 52 min/yr at 99.99%) by
  calculation; the Air Canada chatbot incident in `recap.md` reuses
  facts already verified with primary sources in the 2026-09-21
  product-sense run (Feb 14, 2024 ruling, CAD $650.88); Redis and
  HIPAA/PCI/GDPR/DPDP references are generic, still-current regime/tool
  names, not specific claims needing a source. **Flagged, not fixed**
  (out of this module's scope): `ai-security-and-guardrails/governance-audit-and-compliance.md`
  states EU AI Act obligations "phasing in through 2026-27," which is
  now imprecise — the July 2026 Digital Omnibus (Regulation (EU)
  2026/1744) pushed the high-risk tier to Dec 2027 (stand-alone systems)
  and Aug 2028 (embedded systems). Recommend fixing this the next time
  `ai-security-and-guardrails` comes up in rotation. Sources checked
  (9): a 2026 API-architecture adoption report confirming REST's ~83%
  share and gRPC/GraphQL's specialized enterprise roles
  (askantech.com/graphql-vs-rest-vs-grpc-api-architecture-microservices-2026);
  a second 2026 API-pattern comparison confirming the hybrid-architecture
  norm (apiscout.dev/guides/rest-vs-graphql-vs-grpc-vs-trpc-2026); the
  European Commission's official AI Act policy page
  (digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai); a
  2026 EU AI Act compliance guide confirming the August 2026 enforcement
  date and GPAI fine powers (secureprivacy.ai/blog/eu-ai-act-2026-compliance);
  a second 2026 guide confirming the Digital Omnibus's revised high-risk
  timeline (decodethefuture.org/en/eu-ai-act-explained); IBM's CAP
  theorem explainer confirming continued relevance and the
  availability/consistency tradeoff (ibm.com/think/topics/cap-theorem); a
  distributed-systems consistency-tradeoffs writeup covering the PACELC
  extension (hazelcast.com/blog/navigating-consistency-in-distributed-systems-choosing-the-right-trade-offs);
  Google's SRE book chapter on distributed consensus and CAP
  (sre.google/sre-book/managing-critical-state); and this repo's own
  `system-design/core-building-blocks.md` and
  `ai-security-and-guardrails/governance-audit-and-compliance.md`,
  cross-checked to confirm no duplication and to source the flagged
  finding above.
- 2026-09-21 — technical-product-management — fixed: 2 accuracy corrections
  and 3 comprehensiveness fills, all within existing lessons. Read all 9
  lessons plus README and recap in full before researching. (1) Accuracy:
  `recap.md`'s Knight Capital war story claimed the ~$440M loss was "more
  than its market cap" — Knight's pre-incident market cap was ~$681M, so
  the loss was roughly two-thirds, not more; corrected. (2) Accuracy:
  `prioritization-and-roadmaps.md`'s Kano description listed only 3 of
  the original model's 5 categories — added the missing "indifferent" and
  "reverse" categories. (3) Comprehensiveness: `working-with-engineering.md`
  never mentioned velocity or throughput — core agile execution vocabulary
  a PM needs; added a section explaining both, the difference between
  them, and why they're diagnostic not motivational. (4) Comprehensiveness:
  `metrics-and-experimentation.md` didn't distinguish data-informed from
  data-driven decision-making — a standard PM concept; added the
  distinction with guidance on when to use each mode. (5) Comprehensiveness:
  `launches-rollouts-and-migrations.md`'s feature-flag cleanup bullet was
  thin on governance; expanded with flag lifecycle management (cleanup
  dates, inventory tracking, audits). Left unchanged after verification:
  RICE formula (confirmed as Intercom's standard formulation), WSJF
  (confirmed as Reinertsen/SAFe's cost-of-delay/duration), Cagan's four
  risks (confirmed accurate to SVPG/Inspired), "vibe coding" coinage
  (confirmed Karpathy Feb 2 2025, Collins word of the year 2025), and 5
  Whys attribution. Sources checked (6): SEC Knight Capital enforcement
  action and 10-K filing (~$461M pre-tax loss, market cap ~$681M);
  Forbes's Knight Capital reporting; Kano's original model documentation
  (5 categories: must-be, one-dimensional, attractive, indifferent,
  reverse); Intercom's RICE framework documentation; Reinertsen's
  "Principles of Product Development Flow" WSJF formulation; SAFe's
  official WSJF guidance.

- 2026-10-14 — business-acumen — new track shipped (12 lessons, recap, and
  an interactive self-assessment). Independent blind fact-check over three
  passes. Pass 1: 1 WRONG (a SoFi bank-charter claim), 7 unsupported claims,
  13 Sources-hygiene issues. Pass 2: those cleared, web access ok, 6
  unsupported author inferences left. Pass 3: 0 WRONG / 0 STALE, inferences
  softened or re-grounded. Every company figure now cites a specific SEC
  filing document or the company's own release with an as-of date; regulatory
  claims cite law.cornell.edu, legislation.gov.uk, consumerfinance.gov,
  federalreserve.gov and uspto.gov. No book, author or person named in prose.
  check_module: avg sentence 10.8, 1% over 30 words, Flesch 67, PASS. PR #151.

- 2026-10-14 — business-acumen — expanded from 12 to 15 lessons (~66k
  words), money first. New: unit economics; business cases, capital and
  valuation; competitive advantage and strategy. Retitled: markets and
  customers; pricing and business models; products and go-to-market. The
  self-assessment grows to 60 items on 15 axes. Review stamps withdrawn from
  every lesson pending one independent fact-check before merge, so the
  last_refreshed date is unchanged. check_module: avg sentence 10.7, 0% over
  30 words, Flesch 69, WARN (no stamps).

- 2026-10-16 — business-acumen — post-merge independent fact-check of the
  15-lesson expansion: 0 WRONG / 0 STALE. Tightened six loose phrasings (US
  rate dates, Regulation B wording, a debit-cap court-challenge note, three
  quantifiers, and the reinsurance framing). Final check of the edited
  lessons: 0 WRONG / 0 STALE, web access ok. All 15 lessons stamped 2026-10
  (medium). check_module: avg sentence 10.5, 0% over 30 words, Flesch 69.

- 2026-10-23 — agentic-ai — fixed + expanded. Read all 8 lessons, README and
  recap in full. Accuracy: (1) recap's METR "19% slower" study was presented
  as current; METR's Feb/Mar 2026 follow-up estimated a speedup but called
  its own data unreliable (selection bias) — added the update. (2) Product
  lesson stated Just Walk Out's "700 human reviews per 1,000 sales vs target
  20–50" as fact; The Information's report is a 2022 figure, goal 50, and
  Amazon disputed it — reworded. (3) Protocol lesson: ACP/Instant Checkout
  was scaled back March 2026; A2A reached v1.0 March 2026; MCP moved to the
  Linux Foundation's Agentic AI Foundation Dec 2025 — updated. Coverage
  fills: Meta's Rule of Two and OWASP Agentic Top 10 (safety lesson);
  pass^k vs pass@k (reliability); Anthropic's multi-agent 90.2%/15x-token
  tradeoff (multi-agent); context rot (context lesson). Verified unchanged:
  EchoLeak CVE-2025-32711 (June 2025), Replit/SaaStr incident, Cursor "Sam"
  bot, Project Vend details, compounding-error table (recomputed
  arithmetically). Not verified: GitHub MCP exploit (May 2025) and the
  Chevy Tahoe incident were left as written, no fresh source opened.
  Flagged, not built: no new-lesson gaps; a dedicated agent-identity /
  authorization lesson could be a future recommendation.
  Sources: metr.org/blog/2026-02-24-uplift-update/;
  linuxfoundation.org/press/linux-foundation-announces-the-formation-of-the-agentic-ai-foundation;
  aaif.io/blog/aaifs-first-quarter-success-story-new-members-technical-wins-and-open-governance;
  opensource.googleblog.com/2026/04/a-year-of-open-collaboration-celebrating-the-anniversary-of-a2a.html;
  linuxfoundation.org/press/a2a-protocol-surpasses-150-organizations-lands-in-major-cloud-platforms-and-sees-enterprise-production-use-in-first-year;
  forrester.com/blogs/what-it-means-that-the-leader-in-agentic-commerce-just-pulled-back;
  forkast.news (OpenAI Instant Checkout walk-back); simonwillison.net/2025/nov/2/new-prompt-injection-papers
  (Rule of Two); genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026;
  arxiv.org/pdf/2406.12045 (τ-bench pass^k); anthropic.com/engineering/multi-agent-research-system;
  trychroma.com/research/context-rot; anthropic.com/research/project-vend-1;
  thehackernews.com/2025/06/zero-click-ai-vulnerability-exposes.html (EchoLeak);
  eweek.com/news/replit-ai-coding-assistant-failure; incidentdatabase.ai/cite/1039 (Cursor);
  asiae.co.kr / hrgrapevine (Just Walk Out reporting and Amazon response).

- 2026-10-23 (follow-up, same module) — agentic-ai — expanded. Added four
  items from a parallel run's notes, each re-verified first: IBM's ACP merged
  into A2A (Aug 2025), so the infographic "ACP" differs from the commerce ACP
  (research.ibm.com/projects/agent-communication-protocol); MCP tool poisoning
  and rug pulls (labs.cloudsecurityalliance.org MCP tool-poisoning whitepaper);
  Agent Skills as an open standard, Dec 2025 (agentskills.io); adaptive thinking
  and effort (platform.claude.com/docs/en/build-with-claude/thinking-steering-and-cost);
  Anthropic's five workflow patterns (anthropic.com/engineering/building-effective-agents).
  Not applied: Project Vend phase 2 (unverified). EU AI Act Digital Omnibus
  remains a flag for the ai-security-and-guardrails module.

- 2026-10-23 — ai-security-and-guardrails — tier 2 (log has no tier column);
  picked because it was `never` refreshed, had a flagged EU AI Act item, and
  is a topic a Senior PM is asked about in every security review. Outcome:
  fixed + expanded. Read all 3 lessons, README and recap in full. The flagged
  "phasing in through 2026-27" item is already resolved: the module already
  carries the Omnibus dates. Accuracy: (1) the public-challenge result said
  the system was "broken after about five days"; Anthropic's page says it held
  five days and four users passed all eight levels on days six and seven
  (339 people, ~3,700 hours, $55K) — fixed in lesson 1 and recap. Coverage:
  (2) next-generation Constitutional Classifiers (Jan 2026) added to lesson 1;
  (3) Excessive Agency rising to LLM03 in OWASP 2026 added; (4) adaptive
  attacks ("The Attacker Moves Second", 12 defenses, >90% ASR) added to the
  red-teaming lesson as text, failure mode and checklist item; (5) NIST Cyber
  AI Profile draft mentioned in lesson 3. Verified unchanged: many-shot
  (256 shots, 61%->2%), sleeper agents, Nasr 150x (abstract), OWASP 2026
  Hidden Context Exposure, NIST AI 100-2 E2025 (Mar 2025), Omnibus dates
  (24 Jul pub, 27 Jul in force, 2 Dec 2027 / 2 Aug 2028, 2 Dec 2026 marking).
  Sources opened: anthropic.com/research/constitutional-classifiers;
  anthropic.com/research/next-generation-constitutional-classifiers;
  anthropic.com/research/many-shot-jailbreaking;
  anthropic.com/research/sleeper-agents-training-deceptive-llms-that-persist-through-safety-training;
  arxiv.org/abs/2311.17035; arxiv.org/abs/2510.09023;
  nist.gov AI 100-2e2025 page; github.com/OWASP/www-project-top-10-for-large-language-model-applications
  (2026 release, 4 Aug 2026); labs.cloudsecurityalliance.org OWASP 2026 research note.
  Search results only: Omnibus dates (White & Case, Mayer Brown, Cuatrecasas;
  EUR-Lex returned empty, White & Case 403); NIST Cyber AI Profile (KPMG);
  GDPR Art. 22 Omnibus status (no Council/Parliament position found).
  Not verified: SCHUFA judgment (curia redirect not followed), DPDP dates,
  SOC 2/ISO 42001 details, Greshake, DAN/CNBC, Art. 55 text, MITRE ATLAS
  (page empty). Flagged: main genai.owasp.org page still lists the 2025 top 10
  while the GitHub project page says the 2026 edition is current; re-check.
  No new-lesson gaps; an agent-security (OWASP Agentic Top 10 / Agent Control
  Standard) treatment lives in agentic-ai.

- 2026-10-24 — knowledge-graphs — tier 1; picked because it was `never`
  refreshed and the only DUE tier-1 row (all others within their 45-day
  cadence). Outcome: fixed + expanded. Read all 8 lessons, README and recap in
  full. Accuracy: (1) GQL given as ISO/IEC 39075 (Apr 2024) and SQL/PGQ named
  as the SQL:2023 route; (2) the unsourced "80% -> 60-70%" construction-share
  figure in the capstone replaced with an honest "no authoritative figure"
  (80% softened to a rule of thumb in README, lesson 3, recap). Coverage:
  (3) SQL/PGQ and its PostgreSQL 19 beta status added to the storage lesson,
  with the caveat that it rewrites to joins; (4) RDF 1.2 triple terms noted;
  (5) LazyGraphRAG and the RAG-vs-GraphRAG evaluation added to the LLM lesson;
  (6) text-to-query hardening (read-only user, timeouts, CVE-2026-35402);
  (7) temporal/bi-temporal agent memory (Graphiti) in the LLM and ontology
  lessons; (8) Google launch scale in lesson 1.
  Sources opened: blog.google/products/search/introducing-knowledge-graph-things-not
  (16 May 2012, 500M objects, 3.5B facts); microsoft.github.io/graphrag;
  microsoft.com/en-us/research/blog/lazygraphrag (0.1% indexing cost, vendor claim);
  arxiv.org/abs/2404.16130 (GraphRAG paper); arxiv.org/abs/2502.11371 (RAG vs GraphRAG);
  w3.org/TR/rdf12-concepts (CR snapshot 7 Apr 2026); github.com/getzep/graphiti;
  postgresql.org/about/news/postgresql-19-beta-1-3313 (SQL/PGQ, 4 Jun 2026);
  depesz.com/2026/07/31/waiting-for-postgresql-19-sql-property-graph-queries-sql-pgq
  (missing features; page says a change was rolled back); neo4j.com/blog/developer/production-proofing-cypher-mcp-server.
  PG19 release notes page (postgresql.org/docs/devel/release-19.html) did not list SQL/PGQ yet.
  Search results only: ISO 39075 date (SCC, Wikipedia; iso.org 403); Panama Papers
  11.5M docs and Neo4j use (neo4j.com, linkurio.us); Amazon AutoKnow KDD 2020;
  CVE-2026-35402 (NVD page returned no body).
  Not verified: LinkedIn Economic Graph, NASA lessons-learned graph, SHACL/OWL/FIBO/GS1
  details, Amazon "Product Graph 2018" framing, Zep benchmark figures.
  Flagged: re-check PG19 SQL/PGQ at GA (Sept-Oct 2026 release notes); rag-vector-databases
  GraphRAG lesson may deserve the LazyGraphRAG note too. No new-lesson gaps.

- 2026-10-25 — llms — tier 2. Picked because no tier-1 row was due (all within their
  45-day cadence) and `llms` was a tier-2 row with `never`. Outcome: fixed + expanded.
  Read all 7 lessons, README and recap first. Fixes: (1) temperature lesson now says current
  Anthropic models reject non-default `temperature`/`top_p`/`top_k` with a 400 error, and any
  value from API version 2026-10-21; effort replaces the dial; (2) determinism cause at
  temperature 0 (batch dependence); (3) context window: 1M tokens on current models, context
  rot, thinking tokens count, compaction, long-prompt pricing; (4) new reasoning-models section
  in what-is-an-llm; (5) prompting lesson: CoT now built in, 3-5 examples; (6) choosing-a-model:
  effort, default-effort trap, efficiency-first vs capability-first, dated price snapshot,
  combining models, open-weight caution. Sources opened: platform.claude.com docs — models
  overview, context-windows, choosing-a-model, effort, prompting best practices, thinking
  (sampling-parameter section), migration-2026-10-21 (only the preview opened), pricing
  (preview only); developers.openai.com/api/docs/guides/reasoning; trychroma.com/research/
  context-rot; arxiv.org/abs/2307.03172; thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference.
  Search results only, not opened: open-weight gap trackers (Epoch, Artificial Analysis
  write-ups), OpenRouter Claude 4.7 migration page. NOT verified: recap war stories (strawberry,
  Sydney/Bing limits, prompt-engineer job trend, routing savings) — the Bing blog URL 404ed and the
  HBS jagged-frontier page returned 403, so the "jagged frontier" attribution is unchecked; OpenAI/
  Google temperature behavior on reasoning models (OpenAI page is silent); top-p/top-k definitions.
  Flagged: recap.md claims need a primary-source pass; a standalone lesson on reasoning models and
  effort may be worth building (not built, scope boundary).

- 2026-10-26 — evaluation-and-observability — tier 2. Picked because no tier-1 row was due
  (all within their 45-day cadence), and among the tier-2 `never` rows this is the one a Senior PM
  is asked about in every AI launch review. Outcome: fixed + expanded. Read both lessons, README
  and recap in full first. Accuracy: (1) recap "silent weight update" story was unsourced and
  one-sided; now cites Chen et al. 2023 (GPT-4 prime accuracy 84% -> 51%) with the Narayanan/Kapoor
  critique (all-prime test set, code-format scoring) and Anthropic's Sept 2025 postmortem;
  (2) quantization story was unsourced; now cites Marchisio et al., EMNLP 2024 Findings
  (1.7% automatic vs 16.0% human drop in Japanese); (3) judge-bias story now cites Zheng et al. 2023
  and Panickssery et al. 2024; (4) trajectory-eval story marked as a common risk, not a single
  incident, and tempered with Anthropic's "grade the outcome, not the path" guidance.
  Coverage: noise and error bars, pass@k vs pass^k, offline/online/A-B layers, 20-50 starter tasks,
  generic-metric and vibe-eval anti-patterns (lesson 1); trace-reading counts (30/100), pass/fail
  over scales, per-failure-mode judges with TPR/TNR on held-out labels, judge biases, capability vs
  regression suites and saturation, pass-all gate, post-launch re-analysis, synthetic-data caveats
  (lesson 2). check_module: avg sentence 27.2 -> 20.6 (WARN threshold 20), Flesch 55 (pass).
  Sources opened: hamel.dev/blog/posts/evals-faq (first 100k of 153k chars only);
  anthropic.com/engineering/demystifying-evals-for-ai-agents;
  anthropic.com/engineering/a-postmortem-of-three-recent-issues;
  developers.openai.com/api/docs/guides/evaluation-best-practices; arxiv.org/abs/2306.05685;
  arxiv.org/abs/2404.13076; arxiv.org/abs/2307.09009; normaltech.ai/p/is-gpt-4-getting-worse-over-time;
  arxiv.org/abs/2411.00640 (abstract only); aclanthology.org/2024.findings-emnlp.935;
  arxiv.org/abs/2410.21819 (abstract only; not cited in text).
  Not verified: the "wasteful path" agent claim has no primary incident source (reworded as a risk);
  OpenTelemetry GenAI conventions status (docs moved to github.com/open-telemetry/semantic-conventions-genai;
  fetched pages gave no stability status); the linked content/04 and agentic-ai lessons were not re-audited.
  Flagged (other module): content/04-evals-observability/evals.md (~line 133) says OTel GenAI conventions
  "are standardizing trace formats" and tooling is "portable" — check stability status at the new repo
  before leaving that unqualified. recap.md still lacks a "Test yourself" section and the README a
  "Where the depth lives" map (check_module WARNs); worked-example/under-the-hood sections would need
  a structural change, not built. No new-lesson gaps.

- 2026-10-29 — cost-optimization — tier 2. Picked because no tier-1 row was due (all within their
  45-day cadence), and among the tier-2 `never` rows this one carries the most price claims that go
  stale in a roadmap review. Outcome: fixed + expanded. Read both lessons, README and recap in full
  first. Accuracy: (1) "prices fall steeply" now tied to capability tier with the Opus 4.1 -> 5.5
  change ($15/$75 -> $4/$20) and the higher Fable 5.1 tier ($10/$50); (2) worked self-hosting case
  labelled illustrative; (3) recap war stories reworded as commonly reported patterns, not sourced
  incidents. Coverage: price-sheet modifiers table (cache 0.1x/0.05x/0.025x hits, 1.25x/2x writes,
  batch 50%, fast mode, 1.1x US inference, Haiku 5.5 long-prompt tier); output-vs-input 5:1,
  thinking tokens billed as output, ~30% tokenizer inflation, effort as a lever, batch/flex timing,
  cache-hit-rate as a metric; GPU utilization as the hidden breakeven variable and the cheap-small-
  model and third-party-hosting alternatives; in-request caps (max_output_tokens, thinking_tokens
  tracking, agent turn caps); unit economics per outcome (FinOps Foundation); a tokens-per-task
  factor in the forecast. check_module: FAIL (avg sentence 26.1, Flesch 44) -> WARN (20.7, Flesch 53).
  Sources opened: platform.claude.com/docs/en/about-claude/pricing; .../build-with-claude/prompt-caching;
  .../batch-processing; .../extended-thinking; .../effort; .../about-claude/models/choosing-a-model;
  developers.openai.com/api/docs/guides/reasoning; .../flex-processing;
  finops.org/insights/token-economics-the-atomic-unit-of-ai-value/ (the tokenomics-fit-together page
  loaded but its body was not read).
  Search results only, not opened: Gartner March 2026 agentic token multiple (5-30x) — marked in the
  lesson as unopened; self-hosting breakeven blogs (Spheron, Spendark, Cohorte, GeICO tech blog 403);
  Elastic token-cost blog (opened, vendor, not cited). NOT verified: other vendors' (Google, OpenAI)
  current price tables and cache discounts — the lessons cite only Anthropic numbers and say so;
  Bedrock/Vertex prices; the 'chargeback changes behavior' claim (no primary source, reworded).
  Flagged (other module): content/04-evals-observability/cost-attribution.md and
  content/01-inference-internals/prompt-vs-semantic-caching.md may carry old cache multipliers
  (older docs said a flat 0.1x read) — check against the pricing page. Not built: a standalone lesson
  on reasoning-token and agent cost control (scope boundary). README still lacks a "Where the depth
  lives" map and recap a "Test yourself" section (structural, not built).

- 2026-10-30 — ai-agents — tier 2. Picked because no tier-1 row was due (ai-engineering is at 40 of
  45 days, the rest are newer) and `ai-agents` was a tier-2 `never` row a Senior PM meets in every
  AI roadmap review. Outcome: fixed + expanded. Read README, all 5 lessons and recap in full first.
  Accuracy: (1) METR text said the faster pace was "reported"; METR's own page now says it is no
  longer actively updated, warns above 16 hours is unreliable, and says time horizon measures human
  task time, not agent run time. Lesson and recap reworded; the 4-5 month figure is marked as
  secondary and unconfirmed. (2) "Claude 4.6 and later" thinking claim reworded to "current Claude
  models" (docs show adaptive thinking as the model behaviour). (3) 4x/15x token claim now labelled
  Anthropic internal data. (4) MCP donation: added Block and OpenAI as co-founders. Coverage: effort
  and agent loops (thinking billed as output, first request carries most reasoning, effort changes
  break the cache); long-running multi-session agent failure modes and fixes; Replit production
  database deletion as a case for code-level limits; full OWASP agentic Top 10 list.
  Sources opened: metr.org/blog/2025-03-19-measuring-ai-ability-to-complete-long-tasks/;
  metr.org/time-horizons; anthropic.com/engineering/building-effective-agents;
  anthropic.com/engineering/multi-agent-research-system;
  anthropic.com/news/donating-the-model-context-protocol-and-establishing-of-the-agentic-ai-foundation;
  cloud.google.com/blog/products/ai-machine-learning/agent2agent-protocol-is-getting-an-upgrade
  (A2A to Linux Foundation June, v0.3); platform.claude.com/docs/en/build-with-claude/thinking-steering-and-cost;
  anthropic.com/engineering/effective-harnesses-for-long-running-agents;
  genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/ (date only);
  incidentdatabase.ai/entities/jason-lemkin/.
  Search results only, not opened: Gartner press release (403 on fetch; figures confirmed in
  snippets and many secondary reports); OWASP ten risk names (secondary summaries); METR post-2023
  doubling estimates (buttondown, Manifold); Replit details beyond AIID (eWeek, The Stack).
  NOT verified: Moffatt v. Air Canada (CanLII 403; recap figures CA$650.88 / CA$812.02 unchecked this
  run); a possible May 2026 Gartner forecast about demoting agents (single weak source); the
  A2A/MCP current spec versions; vendor agent SDKs (OpenAI, Google) not compared.
  Flagged: recap Moffatt figures need a primary-source pass. A lesson on agent identity and
  permissions (non-human identity) may be worth building; not built (scope boundary).

- 2026-10-31 — tool-calling — tier 2. Picked because no tier-1 row was due (ai-engineering and
  technical-product-management are at 40-41 of 45 days) and this was a tier-2 `never` row; it is
  the smallest of the five and a Senior PM meets tool use in every agent review. Outcome: fixed +
  expanded. Read README, 3 lessons and recap in full first.
  Accuracy: (1) recap Replit story said "the company's own postmortem was public" — unverified;
  reworded to the AI Incident Database record (incident 1152, 18 Jul 2025) and marked as press-based.
  (2) Tool-poisoning story now dated (Invariant Labs, 1 Apr 2025) with rug-pull and shadowing.
  Coverage: client vs server tools (where the decision point moves); tool_choice, with the note that
  forced tool use errors on Opus 5.5/Sonnet 5.5; parallel calls; strict mode (valid shape is not
  correct meaning); tool-definition token cost (~55k example), 30-50 tool accuracy cliff, tool search
  and vendor-reported gains; namespacing and concise responses; MCP error split (protocol vs isError);
  MCP spec human-in-the-loop and "annotations are untrusted"; rug pull/shadowing; lethal trifecta
  as a toolbox review lens. check_module: avg sentence 27.9 -> 23.0 worst lesson (baseline run was
  the stashed pre-edit text); links and design-system checks pass.
  Sources opened: platform.claude.com/docs/en/agents-and-tools/tool-use/overview; .../define-tools;
  .../tool-search-tool; .../strict-tool-use; .../programmatic-tool-calling (saved, only header read);
  anthropic.com/engineering/writing-tools-for-agents; anthropic.com/engineering/advanced-tool-use;
  modelcontextprotocol.io/specification/latest (version 2026-07-28) and .../server/tools;
  invariantlabs.ai/blog/mcp-security-notification-tool-poisoning-attacks;
  simonwillison.net/2025/Jun/16/the-lethal-trifecta/; incidentdatabase.ai/entities/jason-lemkin/.
  NOT verified: OpenAI/Google tool-calling behaviour (lessons cite Anthropic docs only);
  programmatic tool calling is not covered in the lessons (body unread); MCP 2026-07-28 changes
  (stateless requests, Tasks extension, MCP Apps) not described in this module; Replit details beyond
  AIID; "non-idempotent retry" and "agentic shopping" recap patterns remain unsourced generalisations.
  Flagged (other module): api-integrations/mcp-and-standard-connectors.md should be checked against
  MCP spec 2026-07-28 (stateless protocol, no sessions, Tasks extension). Not built: a lesson on
  tool-result prompt injection defences and agent identity (scope boundary).

- 2026-11-01 — api-integrations — tier 2. Picked because no tier-1 row was due (all at 16-42 of
  45 days) and four tier-2 rows were `never`; this one had an open flag from the 2026-10-31
  tool-calling run (check the MCP lesson against spec 2026-07-28). Outcome: fixed + expanded.
  Read README, 6 lessons and recap in full first. The module had few hard numbers, so most of the
  work was coverage.
  Accuracy: MCP lesson called the standard only "still maturing" with no facts; now states governance
  (Agentic AI Foundation, 9 Dec 2025), vendor-reported adoption, spec 2026-07-28 (stateless), and the
  optional Tasks extension. Recap MCP story now notes the Dec 2025 donation. Spend-cap advice now
  separates Anthropic's 400 (self-set limit) from the 429 with no retry-after (tier cap).
  Coverage added: MCP OAuth 2.1 authorization, resource parameter, token audience binding, untrusted
  tool annotations; rate limits as token bucket, ITPM cache-awareness, acceleration limits;
  mid-stream errors after a 200; request-id logging; stop_reason max_tokens/refusal; model retirement
  (60 days' notice, Sonnet 4.5 retires 2026-11-30) and parameter removal (temperature/top_p/top_k in API
  version 2026-10-21); batch APIs; OpenAI webhooks (Standard Webhooks, 72h retry, webhook-id dedupe);
  structured-output constrained decoding limits; Stripe idempotency-key behaviour.
  check_module (still FAIL on >30w share, as before): avg sentence 25.9 -> 21.8, >30w 31% -> 22%, Flesch 46 -> 51. Links and design-system checks pass.
  Sources opened: modelcontextprotocol.io/specification/latest and .../2026-07-28/basic.md and
  .../basic/authorization.md; anthropic.com/news/donating-the-model-context-protocol-and-establishing-of-the-agentic-ai-foundation;
  platform.claude.com/docs/en/api/errors; .../api/rate-limits; .../build-with-claude/batch-processing
  (header and polling/retention lines only); .../build-with-claude/structured-outputs (first 100k of
  106k chars); .../about-claude/model-deprecations; developers.openai.com/api/docs/guides/webhooks.md;
  docs.stripe.com/api/idempotent_requests.
  Search results only: OpenAI background-mode details beyond the webhooks page; Hookdeck notes.
  NOT verified: the recap's 2023-24 provider-outage story and viral rate-limit story (unsourced
  patterns); the "ChatGPT streaming 2022" claim; OpenAI/Google API behaviour beyond webhooks (lessons
  lean on Anthropic docs); that other vendors adopted MCP "within about a year" beyond Anthropic's
  own list; the OpenAI Assistants API sunset; the IETF Idempotency-Key header draft.
  Flagged: a lesson on agent-to-agent protocols (A2A) and agent identity may be worth building; not
  built (scope boundary). Cross-module: none found.
- 2026-11-02 — generative-ai — tier 2. Picked because no tier-1 row was due (the oldest, ai-engineering,
  is at 43 of 45 days) and generative-ai was a tier-2 `never` row. Outcome: fixed and expanded.
  Fixed: Klarna reversal was dated 2024 but happened May 2025 (the 700-agent claim was Feb 2024);
  drive-thru item now names McDonald's/IBM (June 2024) and Taco Bell (Aug 2025); news-outlet item
  narrowed to CNET. Expanded: temperature-zero is not deterministic (probabilistic-software); video
  row updated, Sora and Veo 3.1 preview shutdowns, EU AI Act Article 50 dates (the-modalities);
  vendor-shutdown risk and MIT NANDA buy-vs-build (build-buy-or-fine-tune); MIT NANDA 95% with
  caveats (where-value-is-created-and-destroyed).
  Sources opened: Google blog on Gemini image pause https://blog.google/products/gemini/gemini-image-generation-issue/
  (23 Feb 2024, matches); NRN on McDonald's/IBM https://www.nrn.com/quick-service/mcdonald-s-is-ending-its-ai-drive-thru-test-with-ibm;
  Entrepreneur on Klarna https://www.entrepreneur.com/business-news/klarna-ceo-reverses-course-by-hiring-more-humans-not-ai/491396;
  Fortune on MIT NANDA https://fortune.com/2025/08/18/mit-report-95-percent-generative-ai-pilots-at-companies-failing-cfo/ (secondary);
  OpenAI video guide https://developers.openai.com/api/docs/guides/video-generation (Sora 2 API shut down 24 Sep 2026);
  the-decoder https://the-decoder.com/openai-sets-two-stage-sora-shutdown-with-app-closing-april-2026-and-api-following-in-september/;
  Google video docs https://ai.google.dev/gemini-api/docs/video (Veo 3.1 previews shut 22 Oct 2026) and
  https://ai.google.dev/gemini-api/docs/models (Gemini Omni Flash, native audio);
  EU AI Act timeline https://artificialintelligenceact.eu/implementation-timeline/ (third-party tracker, not the Official Journal);
  Thinking Machines https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/;
  Anthropic models overview https://platform.claude.com/docs/en/about-claude/models/overview (no stale model names in module).
  Seen in search only, not opened: Air Canada decision (CRT site returned 403; McCarthy Tetrault, ABA, Mondaq
  agree on facts), Taco Bell/WSJ (secondary reports), CNET corrections, MIT NANDA original PDF.
  Not verified: GitHub Copilot 2021 growth claim, Gemini image-feature later restoration, Wendy's pilots,
  Air Canada "separate legal entity" wording from the primary decision.
  Flagged: Video lesson prices were not added because only third-party blogs quoted them. Cross-module:
  check other modules for Sora/Veo 3.1 references (`grep -ril sora`). No new lesson recommended.

- 2026-11-03 — memory-and-context — tier 2. Picked because no tier-1 row was due
  (all within 45 days; ai-engineering is due 2026-11-04) and two tier-2 rows were
  `never`; memory-and-context was chosen over agentic-workflows because memory
  products change fast. Outcome: fixed and expanded.
  Fixed: the Rehberger/SpAIware paragraph (lesson 5 and recap) now says the fix was
  partial and memory can still be written by an untrusted page, with the date
  Sep 20, 2024 (the unverified Black Hat Europe claim was dropped); DPDP wording
  corrected (the Rules, not the Act, were notified 13–14 Nov 2025; rights due about
  May 2027). Expanded: how Claude's consumer memory draws the session/user/org lines
  (lesson 2), "deleting a chat does not delete its memories" (lesson 5, recap),
  memory plus compaction and the multisession pattern (lesson 3), a caution on
  vendor-reported memory benchmarks (lesson 4). Review stamps moved to 2026-11.
  Sources opened and read: Claude memory tool docs
  (platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool: six commands,
  quotes, expiry, path traversal, compaction pairing, all verified); Claude memory
  help page (support.claude.com/en/articles/11817273); Anthropic context-engineering
  post (anthropic.com/engineering/effective-context-engineering-for-ai-agents: date
  and note-taking quote verified; context-rot quote truncated by the tool, left as is);
  embracethered.com SpAIware post; genai.owasp.org Agentic Top 10 page (date only).
  Seen in search results only: OpenAI March 20 postmortem (page 403; 1.2% / nine-hour
  detail not added), OWASP ASI06 name, DPDP Rules dates (PIB PDF unreadable), EDPB
  Opinion 28/2024, TechCrunch/ChatGPT reference-chat-history, Mem0/Zep benchmarks.
  Not verified: OpenAI Feb 2024 memory page and Help Center (403); GDPR Art. 17 and
  CCPA text; reports of a June 2026 ChatGPT memory rebuild ("Dreaming") came from
  low-authority sites and were not used.
  Flagged: (1) `agentic-ai/context-and-memory.md` and
  `content/00-foundations/context-engineering.md` were not read; a later run should
  check them against the Claude memory docs. (2) Possible new lesson: memory
  evaluation (testing recall of changed facts) and ChatGPT's saved-memory vs
  reference-chat-history split need a primary OpenAI source first. Next due:
  agentic-workflows (never).

- 2026-11-04 — ai-engineering — tier 1. Picked because it was the only tier-1 row due (45 of 45 days;
  the other tier-1 rows are due 2026-11-05 or later). Outcome: fixed and expanded. All 7 modules (about
  28k words) were read in full.
  Fixed: recap 01 said PagedAttention gave "~24×" over "prior serving systems"; the 24× is versus
  HuggingFace Transformers (3.5× vs TGI), and the paper reports 2–4× vs FasterTransformer/Orca. Recap 04
  Klarna item lacked the May 2025 reversal (now added). GPT-5 router note (model-routing) now carries the
  Aug 2025 picker rollback and Dec 2025 free-tier change (press reports, flagged as such). SWE-bench Verified
  note: OpenAI stopped reporting it in Feb 2026. OTel GenAI claim softened (stability not confirmed).
  Expanded: prompt-cache TTLs, write premium, minimum length, isolation scope and timing side channel
  (prompt-vs-semantic-caching, multi-tenant-isolation); provider-native structured outputs, refusal and
  max_tokens traps (structured-output); Agents Rule of Two and OWASP LLM01:2025 (safety-engineering);
  context rot, compaction, note-taking, just-in-time retrieval, sub-agents (context-engineering).
  Sources opened: platform.claude.com/docs/en/build-with-claude/prompt-caching (first 100k of 166k chars);
  developers.openai.com/api/docs/guides/prompt-caching; vllm.ai/blog/2023-06-20-vllm; arxiv.org/abs/2309.06180;
  arxiv.org/abs/2502.07776 (abstract); platform.claude.com/docs/en/build-with-claude/structured-outputs (first 100k);
  anthropic.com/engineering/effective-context-engineering-for-ai-agents; genai.owasp.org/llmrisk/llm01-prompt-injection;
  ai.meta.com/blog/practical-ai-agent-security; entrepreneur.com Klarna article (May 2025);
  mccarthy.ca Moffatt v Air Canada (no change needed); opentelemetry.io/docs/specs/semconv/gen-ai (moved page,
  no status given); github.com/open-telemetry/semantic-conventions-genai (no status visible).
  Search results only, not opened: GPT-5 router rollback (the-decoder, Fortune, WIRED, letsdatascience: Aug and
  Dec 2025 changes; current state unknown); OpenAI's SWE-bench Verified post (openai.com/index/why-we-no-longer-evaluate-swe-bench-verified, 23 Feb 2026).
  Not verified: Gartner/industry POC-failure surveys (recap 00); Samsung 2023 leak details; ChatGPT Redis
  March 2023 details; Chevy Tahoe and DPD incidents; Liu et al. lost-in-the-middle details; FrugalGPT
  results; LLMLingua "~20x"; speculative decoding "1.5–3×"; DistServe/Mooncake/Dynamo status;
  FP4/Blackwell claims; DeepSeek-moment framing (left as dated history); current OpenAI/Google cache
  prices; Google's cache terms; whether fine-tuning APIs remain widely available (fine-tune lesson unchanged).
  Flagged: (1) the agentic-ai and tool-calling modules may repeat the SWE-bench Verified benchmark list;
  check `grep -ril "swe-bench verified"`. (2) Possible new lesson: agent memory/long-horizon context
  and inference-time reasoning cost (reasoning tokens), not built (scope boundary). (3) recap.md files lack
  "Test yourself" sections (structural, not built).
- 2026-11-04 — explainers — fixed and extended (framework pass, not the daily job):
  added six product explainers (an AI feature from idea to launch, a model
  change, one task to gross margin, an eval regression, a user story to an
  agent spec, an AI incident). An independent fact-check with web access
  was clean on its third pass (51 of 51 rows OK) for those six pages, the
  README and the product parts of the recap. The six original explainers
  (LLM request, how a model learns, a token through a transformer, an
  image model, an agent run, a guardrailed request) are still unchecked:
  their pages keep "fact-check pending". checker: 12 lessons, avg sentence
  11.6, 2% over 30 words, Flesch 71, PASS. PR pending.

- 2026-11-05 — technical-product-management — tier 1. Picked because three tier-1 rows were due at 45 of 45 days
  (this one, technical-product-sense, product-sense); tie broken toward the module with the AI capstone and the most
  volatile claims. Outcome: fixed and expanded. All 9 lessons, README and recap read in full.
  Fixed: recap Knight Capital loss was "~$440 million"; the SEC order says more than $460 million in about 45 minutes,
  added the missing no-second-reviewer detail and that removing the new code from the seven good servers made it worse.
  The "AI Product Owner" and "Data-Informed PM" titles were stated as fact; only blogs support them, so the text now says so.
  Expanded: pass/fail evals, one judge per failure mode, judge validation (tpm-for-ai-products); model retirement notice
  periods and a sampling-parameter removal (tpm-for-ai-products); pass^k consistency criteria (specs); sample ratio
  mismatch (metrics); DORA 2025 AI-as-amplifier note (working-with-engineering); postmortem triggers and the EU AI Act
  Art. 73 incident-reporting clock (incidents); Knight rollback note (launches).
  Sources opened: sec.gov/files/litigation/admin/2013/34-70694.pdf (text extracted; 7 of 8 servers, flag, $460M, 45 min);
  sec.gov/newsroom/press-releases/2013-222; platform.claude.com/docs/en/about-claude/model-deprecations (60 days, API
  version 2026-10-21); developers.openai.com/api/docs/deprecations (6 months GA, 2 weeks preview); hamel.dev/blog/posts/evals-faq
  (first 100k of 154k chars); arxiv.org/abs/2406.12045 (abstract); artificialintelligenceact.eu/article/73;
  microsoft.com/en-us/research/articles/diagnosing-sample-ratio-mismatch-in-a-b-testing; sre.google/sre-book/postmortem-culture;
  dora.dev/research/2025/dora-report (amplifier quote only).
  Search results only, not opened: DORA throughput/instability finding (cusy.io, infoq, devops.com summaries; worded as
  secondary); "AI Product Owner"/"Data-Informed PM" (codebasics, productschool); Collins word of the year 2025 and
  Karpathy Feb 2025 (news summaries, consistent with existing text).
  Not verified: Digital Omnibus postponement of Art. 73 (carried from the 2026-09-21 log; hedged in text); Knight market
  cap; Amazon/Google/Microsoft TPM meaning; RICE, WSJF, Kano, Cagan four risks (verified in the 2026-09-21 run, not rechecked);
  "50-200 examples" and "teams hold 15-30% for debt"; Stripe/GitHub/Datadog interview formats.
  Flagged: (1) Possible new lesson: AI-era PM operating model (agent-assisted discovery, PRD-to-prototype workflow, DORA
  metrics for PMs); not built. (2) recap.md test-yourself list could cover the new items.

- 2026-11-06 — technical-product-sense — tier 1. Picked because it and product-sense were both due at 46 of 45 days;
  tie broken toward this module because its 2026-09-21 run left an EU AI Act flag to re-check. Outcome: fixed and expanded.
  All 9 lessons, README and recap read in full.
  Fixed: (1) `technical-sense-for-ai.md` support-ticket napkin said "$2-4k/month" for 60,000 tickets at 4,000 input and 500
  output tokens. At the current $2/$10 per million tokens (Sonnet 5.5) it is about 1.3 cents per ticket, ~$800/month; rewritten
  with the model-tier effect. (2) `security-and-privacy.md` said GPAI and transparency obligations "reached active
  enforcement in August 2026"; GPAI obligations applied Aug 2025 and AI Office enforcement powers start 2 Aug 2026.
  High-risk dates now exact: 2 Dec 2027 (Annex III), 2 Aug 2028 (Annex I); Omnibus in force 27 Jul 2026. (3) economics:
  removed unsupported "a million times more than a database read"; replaced "prices fell steeply" with Epoch's 9x-900x/year
  range; added cache-read (2.5%-10%) and write (1.25x) multipliers. (4) latency: "feels instant under 200 ms" replaced with
  Nielsen's 0.1 s / 1 s / 10 s limits.
  Expanded: MCP as a fourth contract shape, 429 `retry-after` and the spend-cap 429 with no retry-after, Idempotency-Key still an
  IETF draft (apis); lethal trifecta and OWASP LLM Top 10 2025 (security); error budgets (reliability); time to first token and
  reasoning-model wait (latency); thinking tokens billed as output (AI lesson, economics).
  Sources opened: digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai (dates, Omnibus status);
  platform.claude.com/docs/en/about-claude/pricing (prices, cache multipliers); genai.owasp.org/llm-top-10 (2025 list);
  ietf.org/archive/id/draft-ietf-httpapi-idempotency-key-header-07.html (draft, expired 18 Apr 2026; a newer version may exist);
  epoch.ai/data-insights/llm-inference-price-trends (first 100k chars); simonwillison.net/2025/Jun/16/the-lethal-trifecta;
  sre.google/workbook/implementing-slos; nngroup.com/articles/response-times-3-important-limits;
  platform.claude.com/docs/en/api/rate-limits; modelcontextprotocol.io/specification/latest (spec 2026-07-28);
  platform.claude.com/docs/en/build-with-claude/extended-thinking (thinking tokens billed as output).
  Not verified: eur-lex page for Regulation 2026/1744 returned empty, so Art. 50 grace-period details are not checked;
  REST "large majority" share; 8.7 h / 52 min nines (arithmetic only); GraphQL/gRPC adoption claims (carried from 2026-09-21);
  Air Canada (verified 2026-09-21); CAP/consistency (verified 2026-09-21); other providers' prices and caching terms.
  Flagged: (1) possible new lesson on AI vendor dependency and model deprecation as a systems risk; not built.
  (2) The acronym warnings from check_module (OWASP, SRE, IETF) are minor. (3) The `ai-security-and-guardrails` EU AI Act
  flag from 2026-09-21 is still open for that module's run.
- 2026-11-07 — explainers — extended (framework pass, not the daily job): added a
  third group, "How to learn this", with four learning-path explainers (senior PM,
  AI product lead, AI engineer, AI engineering lead). One invented learner follows
  each path stage by stage; stage names, hours, lesson counts and weeks come from
  `scripts/gen_learning_paths.py`, and the new `scripts/check_path_explainers.py`
  (also a non-blocking CI step) fails if a page drifts from the path data. Weeks are
  now computed from the rounded hours everywhere (`weeks_at`). An independent
  fact-check with web access was clean on its third pass (50 of 50 rows OK) for the
  four pages, the explainers README, the recap and the idea-to-launch page; the four
  pages are stamped 2026-11, medium. The six original explainers (LLM request, how a
  model learns, a token through a transformer, an image model, an agent run, a
  guardrailed request) are still unchecked and keep "fact-check pending".
  checker: explainers 16 lessons, avg sentence 11.8, 2% over 30 words, Flesch 72,
  PASS; learning-paths 5 lessons, 9.5, 3%, 67, PASS. PR pending.

- 2026-11-10 — explainers — restyled and fact-checked (framework pass, not the daily job):
  sketch infographics for all 16 explainers (Kalam hand font, neutral grey dark paper, a
  builder in `scripts/explainer_figures.py`, 32 icons). Four blind independent fact-check passes
  (2026-11-07 to 2026-11-10, web access ok except once). Pass 1 found 3 WRONG rows (the token
  counts 6 versus 8 and "6 prompt tokens" versus about 3,600 in inside-one-llm-request, and
  the agent input series) and 9 unsupported rows; later passes found only unsupported rows;
  the fourth pass (2026-11-10) covered all 16 pages, README and recap: 91 of 93 rows OK, 0
  WRONG, 0 STALE. Fixed: the wrong rows, the unsupported claims (sourced, narrowed or labelled
  illustrative or assumed), the OWASP source list on the guardrail page, the approval-card
  source text in the agent-run figure (now "ticket message 3", invented, as on the page), and
  the stale "pending" and old "clean" lines in every Sources list and the recap. Pages 7 to 16
  were checked on 2026-11-07 and again in these passes; explainers 1 to 6 had their first
  independent check here. Web access was partial once (NeurIPS proceedings returned 503), so
  three venue names that could not be confirmed were dropped. OWNER-APPROVED EXCEPTION: two
  numbers come from this site's own seeded scripts and the checker has no shell, so it marked
  them unsupported: 2,890 versus 1,887 steps (`system-design/code/llm_serving.py`) and 0.083
  to 0.987 and 1.103 to 2.280 (`fine-tuning/code/lesson1_pipeline.py`). They were confirmed by
  running the scripts on 2026-11-10; the owner accepts the script output as the source and the
  pages say so. Stamped 2026-11: fast for the LLM request, agent run, guardrailed request, model change and gross margin explainers, medium for the rest.
  checker: explainers 16 lessons, avg sentence 12.0, 2% over 30 words, Flesch 72, PASS
  (undefined-acronym warnings: BLEU, CVPR, GPT, GPU, OSDI, OWASP, SOSP, WMT). PR pending.

- 2026-11-07 — product-sense — tier 1. Picked because it was the only tier-1 row due (47 of 45 days; every other
  tier-1 row is inside its cadence). Outcome: fixed and expanded. All 7 lessons, README and recap read in full.
  Fixed: (1) Fogg model was written "B = M × A × T" and called a multiplication. Fogg's site says B = MAP (Motivation,
  Ability, Prompt) and does not describe it as a formula; fixed in lesson, diagram, README, recap. (2) Slack "targeted
  engineering teams already chatting in IRC" had no support; Slack began as Tiny Speck's internal tool (creativity, recap).
  (3) Gmail undo send "began at a hack day" had no support; reworded to Gmail Labs 2009, standard setting 2015.
  (4) Kindle quote now "less than 60 seconds". (5) Cagan "assume they are the user" reworded to his actual words; his
  "1-3 months" to learn a domain is confirmed. (6) Kodak "clung to film" softened with Scott Anthony's counterview.
  (7) Duolingo "notification timed to your usual practice hour" replaced by the bandit paper's actual claim (which reminder to
  send). (8) LinkedIn "completeness bar" reworded; third parties say the meter is hidden. (9) "AI Product Owner" and
  "Data-Informed PM" titles softened to blog-only lenses (same finding as the 2026-11-05 TPM run). (10) "Coding assistant lives
  or dies on latency" split into autocomplete vs agent. (11) Pulse: added the 17 June 2026 announcement.
  Expanded: jagged-frontier evidence (Harvard/BCG 758 consultants, +40% inside, -23% outside); eval should credit abstention
  (arXiv 2509.04664); EU AI Act AI-disclosure line; Microsoft HAX / Google PAIR pointers; OpenAI April 2025 sycophancy case and FTC
  companion-chatbot 6(b) orders as flywheel risks; FTC v Amazon $2.5B Prime settlement as dark-pattern enforcement; NN/g finding
  that synthetic users are not a substitute for research; NN/g five-user caveats.
  Sources opened and read: behaviormodel.org; arxiv.org/abs/2509.04664 (abstract); bcg.com/publications/2023/how-people-create-and-destroy-value-with-gen-ai
  (first 100k of 116k chars); nngroup.com/articles/why-you-only-need-to-test-with-5-users; nngroup.com/articles/synthetic-users;
  svpg.com/the-role-of-domain-experience; techcrunch.com/2019/05/30/the-slack-origin-story (no IRC mention);
  digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai; ftc.gov Amazon settlement release (25 Sep 2025) and FTC
  AI-companion 6(b) release (11 Sep 2025); microsoft.com/en-us/research/publication/guidelines-for-human-ai-interaction (18 guidelines, CHI 2019);
  hbr.org/2016/07/kodaks-downfall-wasnt-about-technology (intro only).
  Search results only, not opened: OpenAI sycophancy posts (openai.com 403; April 25 rollout, April 28 rollback, "not explicitly
  flagged in testing" come from search summaries); Pulse retirement (digit.in, gigazine, 17 Jun 2026; shutdown date unconfirmed);
  Duolingo KDD 2020 paper (PDF unreadable; description from search); Gmail undo send history; Kindle quote (aboutamazon.com Kindle at 10);
  LinkedIn meter retirement (third-party blogs); Kodak history (secondary); California SB 243 (not added to text).
  Not verified: Rosania quote and the Product Manager Handbook interviews (Garg, Shah) — hedged in text; "task complexity vs tolerance to
  failure" enterprise axes (no source found, left as is); EMR "fifteen clicks"; Instagram/Burbn; Air Canada (verified 2026-09-21); Hook model;
  Thaler & Sunstein; Christensen milkshake; Fogg "email verification" claim; EU AI Act Art. 50 grace terms.
  Flagged: (1) Possible new lesson: AI-era user research (AI-moderated interviews, synthetic users, trace review). Not built.
  (2) `first-principles` and other modules may repeat the Kodak "clung to film" or Fogg "× T" wording; grep before the next run there.
  (3) check_module: acronym warnings grew (BCG, CHI, FTC, KDD, NN); minor. Build needed `pip install markdown`.

- 2026-11-08 — agentic-workflows — tier 2. Picked because no tier-1 row was due (oldest, business-acumen, is 23 of 45 days)
  and this was the only tier-2 row at `never`. Outcome: fixed and expanded. README, 3 lessons and recap read in full.
  Fixed: the Cognition posts were cited from search excerpts and marked "could not be opened". Both were opened and are now
  quoted and dated (12 Jun 2025; 22 Apr 2026). The follow-up's conditions are stated: single-threaded writes; review loop with
  clean context; "smart friend"; manager and child agents. Anthropic's 90.2%, 4x/15x, coding, delegation, rainbow-deploy and resume
  claims were re-checked against the article and all hold.
  Expanded: Anthropic's Apr 2026 five coordination patterns and "start with orchestrator-subagent" (lesson 2); parallel-writer and
  rubber-stamp-verifier failure modes; sectioning vs voting (lesson 1); checkpoint vs durable execution, Temporal determinism and
  worker versioning for in-flight deploys, Stripe key retention (24 h, v1) and parameter-mismatch error (lesson 3); test-yourself Q9.
  Sources opened: anthropic.com/engineering/multi-agent-research-system; anthropic.com/engineering/building-effective-agents
  (note says tooling changed; points to Managed Agents); cognition.com/blog/dont-build-multi-agents;
  cognition.com/blog/multi-agents-working; claude.com/blog/multi-agent-coordination-patterns; docs.temporal.io/workflow-definition;
  docs.temporal.io/workflow-execution/event; temporal.io/blog/temporal-langgraph-plugin-durable-execution (vendor);
  docs.langchain.com/oss/python/langgraph/persistence; docs.stripe.com/api/idempotent_requests.
  Search results only, not opened: Temporal OpenAI Agents SDK integration GA (third-party), Cognition "Devin manages Devins"
  (Mar 2026), Anthropic Frontier Red Team multi-agent failure study (Aug 2026 news roundup).
  Not verified: LangGraph durable-execution/interrupt docs (page did not cover them); Anthropic Managed Agents post; A2A/MCP
  status (owned by agentic-ai); Flowable claims; Stripe API v2 idempotency behaviour in detail.
  Flagged: (1) Possible new lesson: choosing a durable-execution framework (Temporal, LangGraph, vendor agent runtimes); not built.
  (2) Anthropic "Managed Agents" is a new hosted-runtime option; check it in `agentic-ai` or `ai-agents` runs.

- 2026-11-09 — prompt-engineering — tier 2. Picked because it was the only row due: 48 of 30 days
  (18 overdue). Every tier-1 row was inside its 45-day cadence (oldest, business-acumen, at 24 days).
  Outcome: fixed and expanded. Read all 10 lessons, the README and the recap in full first.
  - Fixed: `prompting-inside-coding-agents.md` said Aider "reads" `CONVENTIONS.md` into every session.
    Aider loads it only with `--read` or a `read:` entry in `.aider.conf.yml`. The same lesson
    named Aider's `/architect` as a plan-mode equivalent. It is an architect-plus-editor split
    that applies edits, and `/ask` is the read-only mode. Added the Claude Code plan-mode keys
    (`Shift+Tab`, `--permission-mode plan`), the `.mdc` format for Cursor rules, and the Claude Code
    note that `AGENTS.md` can be read in place of `CLAUDE.md`.
  - Fixed/expanded: `few-shot-cot-self-consistency.md`. Thinking is always on for the newest Claude
    models (Opus 5.5, Fable 5.1), and Opus 5.5 rejects "thinking disabled". Added the
    `reasoning_extraction` refusal risk of "show your reasoning" prompts. Added OpenAI's "avoid CoT
    prompts for reasoning models" advice and the Wharton 2025 study. Added the CoT-faithfulness
    figures (25% and 39%). Replaced the unsourced "~20 examples" claim with Anthropic's 3-5.
  - Expanded: `structured-prompting.md` (structured-outputs limits and the reasoning-field refusal;
    `<pasted_content id>` pattern), `prompts-in-production.md` (effort defaults differ across models;
    verbosity shifts; cache invalidation by tool, thinking and effort changes; cache TTL cost;
    automatic prompt optimization with GEPA), `prompting-for-tools-and-agents.md` (text-only
    `end_turn` stops unattended agents early).
  - Opened and read (primary):
    - https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
      (prefill removal from 4.6, `budget_tokens` 400 from 4.7, adaptive thinking, long-context
      placement and the "up to 30 percent" claim, 3-5 examples, XML, role, emphasis, parallel tools).
    - https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5
      (effort default, thinking-disabled 400, reasoning_extraction, end_turn, pasted_content).
    - https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-1
      (opened; only the preview was read, used for the verbosity and progress-update claim via the
      best-practices page).
    - https://platform.claude.com/docs/en/build-with-claude/structured-outputs
    - https://platform.claude.com/docs/en/build-with-claude/prompt-caching (first 100k chars)
    - https://cursor.com/docs/context/rules (.mdc rules, AGENTS.md; does not mention .cursorrules)
    - https://aider.chat/docs/usage/modes.html and https://aider.chat/docs/usage/conventions.html
    - https://code.claude.com/docs/en/memory and https://code.claude.com/docs/en/common-workflows
    - https://developers.openai.com/api/docs/guides/reasoning-best-practices
    - https://www.anthropic.com/research/reasoning-models-dont-say-think
    - arXiv abstracts: 2201.11903 (Wei), 2205.11916 (Kojima), 2203.11171 (Wang), 2210.03629 (ReAct),
      2507.19457 (GEPA). All dates and claims in the lessons match.
  - Seen only in search results, not opened: the Wharton report (arxiv.org/abs/2506.07142; SSRN returned
    403), so the lesson cites its direction and the 20-80% time cost loosely; Cursor's statement that
    `.cursorrules` is deprecated (the current docs page does not mention it, so the lesson says "legacy").
  - Not verified: Fable 5.1 page beyond its preview; the second half of the caching and structured-output
    pages; the DSPy optimizer docs (page did not render); OpenAI/Google model-specific guidance beyond the
    reasoning guide; the Claude "up to 30 percent" long-context figure beyond Anthropic's own statement.
  - Flagged, not fixed: (1) A lesson on automatic prompt optimization and eval-driven prompt iteration
    could stand alone; the module has no lesson for it. Recommend as a possible new lesson, owner decision.
    (2) Cross-module: `context-engineering/` and `ai-security-and-guardrails/` may want the
    `<pasted_content id>` pattern; not checked or edited.

- 2026-11-10 — business-acumen — tier 1. Picked because no row was due, and this is the oldest tier-1 row (25 of 45 days).
  Outcome: PARTIAL, `last_refreshed` deliberately NOT advanced so the module stays first in line. The module is ~91k words.
  Fully read this run: README, `foundations-and-assessment.md`, `the-language-of-money.md`. Not read in full: the other 13 lessons
  and the recap (only grep checks of AI terms and company names). This does not meet the full-read standard.
  Expanded (the main gap: AI economics was one bullet in the whole module):
  - `the-language-of-money.md`: added an "AI product" row to the cost-of-revenue table (inference scales with usage) and a
    paragraph on AI gross margin, with a caution to check margin by customer segment.
  - `monetization-and-business-models.md`: added outcome-based pricing to the AI seat-or-usage bullet (Intercom Fin, $0.99 per outcome)
    and the consumption and outcome pricing shares.
  Sources opened: intercom.com/pricing ($0.99 per outcome and what counts); saastr.com/iconiqs-latest-state-of-ai-report-the-10-most-important-data-points-for-saas-founders
  (secondary summary of ICONIQ Jan 2026: 52% / 45% / 41% margins; 35% consumption, 18% outcome; inference 23% with an unclear base, so the lesson omits that figure).
  Opened but not readable: sec.gov DoorDash FY2025 10-K (only the first 100k characters returned; MD&A not reached).
  Seen in search results only: DoorDash net revenue margin 13.4% for 2024 and 2025 (consistent with the lesson's 2024 figure);
  Block FY2025 gross profit $10.4B, Cash App $6.3B, Square $3.9B (matches lesson); FASB ASU 2025-06 effective for annual periods
  beginning after 15 Dec 2027 (matches lesson; law-firm summaries, fasb.org returned 403).
  Not verified: Upstart 2022 10-K, Affirm, Shopify wording, CECL adoption dates, IFRS 9, ASC 606 text, interest-rate dates, and
  every claim in lessons 3-15. ICONIQ's original report was not opened.
  Flagged: (1) This module is too large for one run. Recommend splitting its refresh across several runs (for example five lessons each)
  with a per-lesson date column. Owner decision. (2) Coverage still to check in later lessons: AI inference in unit economics (`unit-economics.md`),
  AI-era org design and team sizing (lessons 13-14), model-cost sensitivity in business cases (lesson 4).

- 2026-11-11 — rag-vector-databases — tier 2. Picked because it was the only row due (30 of 30 days). Every tier-1 row
  was inside its 45-day cadence. Outcome: fixed and expanded. Read all 10 lessons, the README and the recap in full first.
  - Fixed: cache-read price lists named only Fable 5.1 at 0.025x. Fable 5.2 is current and has the same rate
    (`when-to-use-rag.md`, `rag-vs-long-context-vs-finetuning.md`, `code/decide.py`). Plan-mode text in
    `building-rag-with-claude-code.md`: terminal sessions now start in auto mode, `/plan` also works.
    Contextual-retrieval percentages are relative cuts (5.7% to 3.7%, 2.9%, 1.9%); said so in the chunking,
    retrieval and recap pages, with the top-150-to-20 rerank setup. The incident source (AIID 1039) was opened and read, so the
    "checked through search excerpts" caveats are gone.
  - Expanded: context rot and the Haiku 5.5 long-prompt price tier (long-context lesson); agentic or just-in-time retrieval as an
    option; Matryoshka truncation, quantization and multimodal embeddings (embeddings lesson); `voyage-context-4` and `rerank-3`
    (chunking, retrieval); pgvector 0.8.7 and `hnsw.max_scan_tuples` (vector databases); Pinecone SDK 10.3.0; citations
    `search_result` blocks and the citations/structured-outputs 400 error; knowledge poisoning (PoisonedRAG); LazyGraphRAG
    and the RAG vs GraphRAG evaluation (GraphRAG lesson, resolving the flag from the 2026-10-24 knowledge-graphs run).
    New terms in `rag-terms.md`.
  - Opened and read (primary):
    - https://platform.claude.com/docs/en/build-with-claude/prompt-caching (first 100k of 165k chars: multipliers, Fable 5.2 row)
    - https://platform.claude.com/docs/en/about-claude/models/overview (model IDs, 1M context, prices)
    - https://platform.claude.com/docs/en/build-with-claude/context-windows (1M default, Haiku 5.5 tier, context rot)
    - https://platform.claude.com/docs/en/build-with-claude/embeddings (voyage-4, voyage-context-4, rerank-3, quantization, Matryoshka)
    - https://platform.claude.com/docs/en/build-with-claude/citations (search_result, cited_text, structured-outputs 400; read via saved output, grep only)
    - https://www.anthropic.com/news/contextual-retrieval (200k tokens, 35/49/67%, 5.7% baseline, top 150 to 20)
    - https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents (just-in-time retrieval, context rot)
    - https://raw.githubusercontent.com/pgvector/pgvector/master/README.md and CHANGELOG.md; github.com/pgvector/pgvector/tags (0.8.7, 1 Oct 2026)
    - https://pypi.org/pypi/pinecone/json (10.3.0, 3 Nov 2026) and the pinecone-python-client releases page (10.1 to 10.3 notes)
    - https://code.claude.com/docs/en/best-practices (grep of saved page) and /permission-modes (first 100k chars)
    - https://incidentdatabase.ai/cite/1039/ (Anysphere/Cursor support bot, 19 April 2025)
    - https://arxiv.org/abs/2502.11371, https://arxiv.org/abs/2402.07867 (abstracts)
    - https://www.microsoft.com/en-us/research/blog/lazygraphrag-setting-a-new-standard-for-quality-and-cost/
  - Not verified: the Liu et al., Lewis, HyDE, HNSW, RRF, BM25, Edge and late-chunking papers were not reopened; the pgvector
    Docker tag `0.8.1-pg16` and the Pinecone code were not run; the Pinecone README itself was not reopened, only release notes;
    Anthropic pricing page long-context section; the Voyage blog posts behind the model names; rest of the
    permission-modes page and the second half of the caching page; the "dense clause must run alone" Pinecone claim after 10.0.0.
  - Flagged, not fixed: (1) Late interaction (ColBERT-style) retrieval, document-image RAG, and a RAG-specific eval lesson
    (RAGAS-style faithfulness scoring) are covered only in passing. Not researched this run; a possible new lesson, owner decision.
    (2) Cross-module: `cost-optimization/` and `memory-and-context/` may want the Fable 5.2 cache-read rate (0.025x) if they list only Fable 5.1;
    not checked.

- 2026-11-12 — business-acumen — tier 1. Picked because no row was due and this was the oldest tier-1 row (27 of 45 days).
  It finishes the partial 2026-11-10 run. Outcome: fixed and expanded. The module is ~92k words, so five parallel
  agents each read their lessons in full (all 15 lessons, README and recap) and researched them. I did not read every
  lesson myself; I checked the cross-lesson Regulation II and ICONIQ wording for consistency.
  - Fixed (decision-relevant): the US debit interchange cap (Regulation II) is no longer settled. On 2026-10-26 the Eighth Circuit
    affirmed vacatur (Corner Post). The cap stays until the mandate issues and the Fed must rewrite it. Linney's Pizza is pending in
    the Sixth Circuit. Updated in competitive-advantage, monetization, executive-influence, portfolio, unit-economics.
    ECOA/Reg B: final rule of 2026-04-22, effective 2026-07-21, removes disparate impact (monetization). CFPB withdrew its BNPL
    interpretive rule (May 2025). SR 11-7 is superseded by SR 26-2 (17 Apr 2026). EU AI Act high-risk dates moved per the
    provisional Omnibus deal (Annex III 2 Dec 2027, Annex I 2 Aug 2028). ASU 2025-06 internal-use software details. OCC
    heightened-standards threshold proposal.
  - Fixed (other): ICONIQ figures now use the July 2026 report (45% 2025 margin, 53% 2026, 59% 2027; 42% consumption, 23%
    outcome, 84% pass-through); the unsupported 41% 2024 figure was removed. Stripe 2025 TPV $1.9T. Progressive "4%" and
    DoorDash 13.4% marked as derived. Walmart, Warby Parker, Shopify/Deliverr, Shipt, SoFi, Upstart, Lemonade wording tightened
    to the filings. CECL dates follow ASU 2019-10. Reg B reasons-or-notice nuance. Amazon two-pizza rule is "fewer than 10".
    Fed rate range 3.75-4.00% (28 Oct 2026 meeting).
  - Expanded (AI): per-task inference cost and worked margin example (unit-economics); model-cost sensitivity, Step 12
    (business-cases); AI experiments, evals and LLM-as-judge limits (data-and-decisions); AI cost to serve (performance-and-growth);
    AI bets allocation and kill criteria (portfolio); advantage in AI products and vendor risk (competitive-advantage); AI market
    sizing pitfalls (markets); build/buy/partner and AI go-to-market cost (products); AI-era org design (leading-leaders);
    AI decision rights (teams); AI risk governance (navigating); AI risk and hype with executives (executive-influence);
    short AI notes in foundations, README, recap.
  - Sources opened: federalreserve.gov SR 26-2, FAQ on CECL, rate pages and 2026-10-28 release; globalfinregblog.com and
    consumerfinancemonitor.com Eighth Circuit posts; bankingjournal.aba.com ruling article; SEC filings (Upstart FY2022 10-K,
    Lemonade FY2020 10-K, Shopify FY2025 10-K, Block FY2025 10-K, Walmart FY2026 10-K, Meli FY2025 10-K first 100k chars,
    Warby Parker 10-Q first 100k chars, DoorDash Q4 2024 release, Root FY2025 10-K first 100k chars, Amazon 2015/2017 letters);
    eur-lex 32015R0751; consumerfinance.gov Reg B and Reg Z pages; law.cornell.edu 12 CFR 244.4 and 32 CFR 232.4;
    stripe.com 2024 and 2025 updates; intercom.com/pricing; iconiq.com State of AI 2026; platform.claude.com pricing;
    a16z llmflation; arxiv 2306.05685; aws.amazon.com two-pizza; melconway.com; dora.dev 2025; menlovc.com 2025 report;
    ifrs.org IFRS 9/15 pages; Nubank Q2 2023 release; Affirm FQ3 2026 letter; Venable Reg B alert; KPMG OCC alert; Gibson Dunn
    EU AI Act Omnibus; Cohen & Co ASU 2025-06 note.
  - Search results only (not opened): Orrick/Forvis SR 26-2 commentary (AI scope), Gartner Aug 2026 inference headline,
    Stanford AI Index price figures, Linney's Pizza argument coverage, Lemonade 2021 70% cession, Colorado AI Act delay, EU
    Omnibus entry into force, PwC/Deloitte ASC 606 pages, FCA PS21/5, Shopify 2025 segment figures.
  - Not verified: ASC 606 principal/agent indicators and contra-revenue text (the-language-of-money not re-stamped);
    IFRS 9 standard text; SR 26-2 AI scope; Instacart and Adyen table rows (monetization and navigating not re-stamped);
    Fed board risk-committee rule (executive-influence not re-stamped); Block segment gross profit; MELI segment note;
    whether the Eighth Circuit mandate was issued or stayed; Reg II $10B threshold and 1c adjustment beyond a secondary source.
    I did not independently reopen sources the agents reported.
  - Flagged, not fixed: (1) A short lesson on AI pricing and margin structure fits business-acumen; owner decision.
    (2) `technical-product-sense/economics-of-infrastructure.md` should carry the inference-cost detail that new
    unit-economics text links to. (3) Recheck Reg II (mandate, rehearing, Sixth Circuit), EU Omnibus adoption and the OCC threshold
    at the next run. (4) Cross-module: any lesson elsewhere citing the Reg II cap, SR 11-7, EU AI Act dates of 2 Aug 2026, or
    ICONIQ January 2026 figures may be stale; not checked. (5) Refresh of this 92k-word module still needs five-agent runs.

- 2026-11-13 — ai-assisted-development — tier 1. No row was due, so I took the oldest tier-1 row. Three rows tied at 2026-10-17
  (ai-assisted-development, fine-tuning, transformers). I picked this one because it had never been fact-checked (its pages said
  "fact-check pending") and Claude Code changes fastest. Outcome: fixed and expanded. I read the README, all six lessons and the recap in full first.
  - Fixed: auto mode is now the built-in starting mode in terminal and VS Code sessions (v2.1.283+); manual under HIPAA (lesson 4).
    Deny rules apply in every mode including bypass. The sandbox covers shell commands only; file tools, MCP servers and hooks run outside it.
    Cache-read price is 0.025x on Fable/Mythos 5.x (lessons 2 and 5). Peng result is 55.8% on one task; METR is 19% slower
    (CI +2% to +39%). DORA now has five metrics (rework rate is deployment rework from incidents, not "rework in 30 days"; MTTR is
    now failed deployment recovery time) (lesson 6). The "quoted from memory" and "fact-check pending" notes are gone.
  - Expanded: METR's February 2026 follow-up, which called its new data unreliable because of selection effects (lesson 6, recap);
    DORA 2025 findings (amplifier, throughput link, trust figures, AI Capabilities Model); AGENTS.md, CLAUDE.local.md, auto memory
    and `/doctor prompt-audit` (lesson 2); `/code-review` and `/verify` (lesson 3); built-in sandbox, starting mode (lesson 4);
    cache lifetime, `/usage`, agent teams, subagent cost, `--bare` and unattended `-p` hook loading, `total_cost_usd` (lesson 5);
    selection-bias failure mode and fit-of-work tradeoff (lessons 1, 6).
  - Sources opened and read (primary):
    - https://code.claude.com/docs/en/memory.md, permissions.md, permission-modes.md, hooks.md (Stop sections, cap of 8), costs.md ($13, $150-250, $30 at 90%),
      headless.md (--bare), sub-agents.md (isolation: worktree), best-practices.md (/code-review, /verify, /clear), sandboxing.md (opening sections), skills.md (opening)
    - https://platform.claude.com/docs/en/build-with-claude/prompt-caching.md (0.1x, 0.025x footnote)
    - https://arxiv.org/abs/2302.06590 and https://arxiv.org/abs/2507.09089 (abstracts)
    - https://metr.org/blog/2026-02-24-uplift-update/
    - https://dora.dev/guides/dora-metrics/, https://dora.dev/research/2025/dora-report/, https://dora.dev/ai/capabilities-model/,
      https://blog.google/technology/developers/dora-report-2025/
  - Search results only (not opened): Rob Bowley and other blogs on METR 2026; DORA PDF; TechRepublic and InfoQ DORA coverage.
  - Not verified: the full DORA PDF (stability findings); *Accelerate*; the rest of the sandboxing, hooks and skills pages; the exact
    Stop-hook environment variable name; `CLAUDE_CODE_NEW_INIT`; the permission-rule wrapper list beyond what lesson 4 now says; the
    code under `ai-assisted-development/code/` was not changed and its simplified permission model omits wrapper stripping (noted in the lesson).
  - Flagged, not fixed: (1) A lesson on AI code review and agent-written-code security risk (vulnerability rates, review agents) would fit
    this module; owner decision. (2) Cross-module: `cost-optimization/` and `memory-and-context/` may list only 0.1x cache reads; not checked.
    (3) Recheck METR's redesigned study and the DORA 2026 report at the next run. (4) fine-tuning and transformers are next in line (both 2026-10-17).

- 2026-11-14 — fine-tuning — tier 1. No row was due, so I took the oldest tier-1 row. Fine-tuning and transformers tied at 2026-10-17; I took
  fine-tuning because vendor tuning availability changes fastest and drives roadmap decisions. Outcome: fixed and expanded. I read the README,
  all six lessons and the recap in full first, and ran `check_module.py` (PASS before; rerun after).
  - Fixed/expanded (decision-relevant): vendor tuning availability. OpenAI is winding down self-serve fine-tuning (closed to new orgs
    7 May 2026; no new jobs for active customers from 6 Jan 2027; fine-tunes serve until the base model retires, e.g. GPT-4.1 and 4o family 14 Jan 2027).
    Bedrock lists Claude 3 Haiku as its only tunable Claude model; Gemini tuning list noted (decide lesson, README, recap).
    LoRA lesson: all-layer LoRA, capacity limits, ~10x learning rate, rank-1 RL, "learns less, forgets less". Emergent misalignment
    and safety erosion added to failure modes and checklist (pipeline). DeepSeek-R1 added (preference lesson). Source notes now say which sources were reopened.
  - Verified accurate (opened): InstructGPT 13k/33k/31k prompts and 4.9 / 60 / 3,640 petaflops/s-days (PDF text), 1.3B preferred over 175B (abstract);
    LIMA 1,000 examples; QLoRA 65B on one 48GB GPU (abstract); Gekhman EMNLP 2024; Gao et al. overoptimization (abstract).
  - Sources opened:
    - https://developers.openai.com/api/docs/deprecations and /guides/model-optimization
    - https://arxiv.org/abs/2203.02155 (+ PDF), 2305.11206, 2305.14314, 2405.05904, 2210.10760, 2405.09673, 2310.03693, 2502.17424, 2501.12948
    - https://thinkingmachines.ai/blog/lora/ ; https://thinkingmachines.ai/tinker/ (not used in lessons; page content looked odd)
    - https://docs.aws.amazon.com/bedrock/latest/userguide/custom-model-supported.html and model-lifecycle.html
    - https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/tune-models (does not name Vertex AI)
  - Search results only: OpenAI community thread (no official text), third-party blogs on the wind-down and on Claude 3 Haiku EOL (10 Sep 2026; conflicts
    with the Bedrock table, so not stated).
  - Not verified: the LoRA paper's memory figures, 16 bytes/weight arithmetic, Lee, Hinton, Stiennon, Bai, Shao, Kirkpatrick, Wei papers; the toy code
    numbers (unchanged); whether Anthropic offers tuning outside Bedrock; GPT-5-family tuning status; the full Biderman and Betley papers (abstracts only).
  - Flagged, not fixed: (1) A lesson on reinforcement fine-tuning / RLVR in practice and on open-weight tuning stacks may be warranted; owner decision.
    (2) Cross-module: `generative-ai/build-buy-or-fine-tune.md`, `content/06-strategy-tradeoffs/finetune-vs-icl-vs-rag.md` and `rag-vector-databases/rag-vs-long-context-vs-finetuning.md`
    may assume vendor fine-tuning is widely available; not checked. (3) Independent fact-check (research-fact-checker) not run; review stamps left at 2026-10. (4) transformers is next.

- 2026-11-15 — transformers — tier 1. No row was due (no tier-1 row past 45 days), so I took the oldest tier-1 row, which was transformers
  (2026-10-17). Outcome: expanded and fixed. I read the README, all six lessons and the recap in full first. `check_module.py`: PASS (avg sentence 11.2, Flesch 68).
  - Fixed: the claim that state-space and similar designs are "still being tested at the largest scales" was stale. Hybrids ship now (lesson 6).
    Recap Llama 2 line now says which sizes use GQA (34B and 70B in the paper, 70B released).
  - Expanded: multi-head latent attention (93.3% smaller cache, DeepSeek-V2); fine-grained and shared-expert MoE with total/active figures
    (DeepSeek-V3 671B/37B, Qwen3-Next 80B/3B, 512 experts); local-global layers (Gemma 3); hybrid linear-attention layouts (Jamba, Qwen3-Next 3:1, Kimi Linear);
    "count only layers that keep a cache" in the cache formula and card checklist; output length and reasoning traces in cache planning (lesson 5);
    YaRN, attention sinks and FlashAttention-2/3 (lesson 4); a new recap example.
  - Verified accurate (opened): Vaswani et al. authors and abstract; Mixtral 47B total, 13B active, 8 experts, top 2, 32k context; GPT-2 small 124M, 50,257 vocab,
    1,024 context (HF model card); GQA abstract; Lost in the Middle abstract; Kaplan abstract.
  - Sources opened:
    - https://arxiv.org/abs/1706.03762, 2401.04088, 2412.19437, 2405.04434, 2307.08691, 2407.08608, 2305.13245, 2001.08361, 2307.03172, 2309.17453, 2309.00071,
      2503.19786, 2510.26692, 2403.19887, 2508.10925 (page gave little)
    - https://huggingface.co/Qwen/Qwen3-Next-80B-A3B-Instruct ; https://huggingface.co/openai-community/gpt2 ; https://huggingface.co/openai/gpt-oss-120b (117B/5.1B only; not used)
  - Search results only (not opened): Llama 2 GQA sizes (arXiv PDF was too large to fetch; secondary summaries say 34B and 70B, and 34B unreleased); Qwen3-Next 3:1 ratio
    cross-check (Raschka gallery snippet; the model card confirms the layout).
  - Not verified: Jain and Wallace, Olsson, Elhage, Geva, Haviv, Press, Su, Chen, Pope, Kwon, Shazeer, Devlin, Raffel, Gu and Dao; the Kaplan 2N rule in the paper body;
    TACL year (arXiv says accepted 2023, lesson says 2024); the claim that GPT-2 moved layer norm to sub-block inputs; Kimi Linear numbers are vendor claims;
    all worked-example numbers come from the repo code, which was not changed and not rerun beyond the formulas.
  - Flagged, not fixed: (1) A lesson on test-time compute and long outputs (reasoning models, speculative decoding, multi-token prediction) and its serving cost
    may be warranted; owner decision. (2) Independent fact-check (research-fact-checker) not run; review stamps left at 2026-10. (3) Cross-module: `llms/`,
    `cost-optimization/` and `content/01-inference-internals/kv-cache-management.md` may omit MLA and hybrid layers; not checked.

- 2026-11-16 — knowledge-graphs — tier 1. No row was due, so I took the oldest tier-1 row (2026-10-24). Outcome: fixed.
  I read the README, all eight lessons and the recap in full first. This resolves the 2026-10-24 flag to recheck PG19 SQL/PGQ.
  - Fixed (decision-relevant): the storage lesson said PostgreSQL 19 added SQL/PGQ in beta. The PostgreSQL 19 RC 2 release notes
    (docs/19, banner dated 12 Nov 2026) contain no graph entry, the docs/19 CREATE PROPERTY GRAPH page returns 404, and Neon reports a
    revert on 7 Sep 2026 (next chance PostgreSQL 20, Sep 2027). The lesson now says not to count on it. BigQuery Graph claim now cites its docs
    (GQL and SQL/PGQ compatible). RDF 1.2 status updated: still a Candidate Recommendation Draft (15 Nov 2026).
  - Expanded: Graphiti's reference MCP server has no auth or prompt-injection protection (LLM lesson).
  - Verified accurate (opened): GQL is ISO/IEC 39075 (published 12 Apr 2024, from search results only); LazyGraphRAG indexing cost
    "identical to vector RAG and 0.1% of full GraphRAG" (Microsoft blog); RAG vs GraphRAG paper findings (arXiv abstract);
    Graphiti bi-temporal invalidation (GitHub README); CVE-2026-35402 read-only bypass fixed in 0.6.0 (search results, advisory GHSA-x3cv-r3g3-fpg9).
  - Sources opened: https://www.postgresql.org/docs/19/release-19.html ; https://www.w3.org/TR/rdf12-concepts/ ;
    https://docs.cloud.google.com/bigquery/docs/graph-overview ; https://neon.com/postgresql/postgresql-19/sql-pgq-graph-queries ;
    https://microsoft.github.io/graphrag/ ; https://arxiv.org/abs/2502.11371 ; https://github.com/getzep/graphiti ;
    https://www.microsoft.com/en-us/research/blog/lazygraphrag-setting-a-new-standard-for-quality-and-cost/
  - Search results only: GQL date and CVE details (several databases disagree on severity); the git commit log for the revert (429).
  - Not verified: Google 500M/3.5B (checked 2026-10-24), Panama Papers, Amazon, LinkedIn, NASA, SHACL/OWL/FIBO/GS1 and schema.org claims, the
    ~80% construction rule of thumb (already softened), LLM entity-resolution coverage. Source count is below the 5-10 target for opened sources
    that changed claims; the rest of the module was not re-sourced.
  - Flagged: (1) A primary source for the PG19 revert (git commit or pgsql-hackers) should be opened next run; Neon is secondary.
    (2) The module may need a note on LLM-assisted entity resolution. (3) Independent fact-check not run; review stamps unchanged.

- 2026-11-17 — building-ai-native-products — tier 1. No row was due, so I took the oldest tier-1 row (2026-11-02). Outcome: expanded.
  I read the README, all 11 lessons and the recap in full first. No earlier flags named this module.
  - Expanded (decision-relevant): reasoning effort as a fourth model dial, with thinking tokens in bake-off cost (model-intuition lessons);
    judge biases, pass@k vs pass^k, error bars, capability vs regression evals (evals and hill-climbing lessons); Rule of Two and lethal trifecta
    (agentic flows); 93% prompt-acceptance and auto-approve/interrupt data (user behaviour and approval design).
  - Verified accurate (opened): all 18 HAX guideline titles quoted; Anthropic "Building effective agents" definitions, absolute-filepath example, stop conditions,
    sandbox advice (page now also says its tooling text is dated and points to Managed Agents); the 95% band arithmetic (computed).
  - Sources opened:
    - https://www.anthropic.com/engineering/building-effective-agents ; https://www.microsoft.com/en-us/haxtoolkit/library/
    - https://www.anthropic.com/research/measuring-agent-autonomy ; https://www.anthropic.com/engineering/claude-code-auto-mode
    - https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents ; https://platform.claude.com/docs/en/build-with-claude/effort
    - https://ai.meta.com/blog/practical-ai-agent-security/ ; https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/
    - https://arxiv.org/abs/2306.05685 ; https://arxiv.org/abs/2411.00640 (abstract only)
    - https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/ (date only, 2025-12-09; risk names not readable; not used)
  - Search results only: Dell'Acqua (HBS/SSRN pages returned 403; Organization Science 37(2) version seen in a snippet; 758 consultants design); the 97% auto-mode figure (press only).
  - Not verified: Parasuraman and Riley 1997, Lee and See 2004, Kelley 1984, Hamel Husain, Google PAIR guidebook; the "thinking tokens billed as output" claim on a pricing page;
    EU AI Act transparency and human-oversight dates (module does not cover them). Source count meets 5-10 opened.
  - Flagged, not fixed: (1) A lesson on agent UX patterns for long-running and background agents (progress, steering, handoff) may be warranted; owner decision.
    (2) Independent fact-check (research-fact-checker) not run; review stamps left at 2026-10. (3) Next run: open the Dell'Acqua paper and the Lee and See and Parasuraman papers.

- 2026-11-18 — ai-engineering — tier 1. No row was due (all tier-1 rows under 45 days), so I took the oldest tier-1 row (2026-11-04).
  Outcome: fixed and expanded. I read all 7 modules (37 files) in full first. Resolved the open flags for this module: SWE-bench Verified, OTel status
  (still unconfirmed), cache multipliers, MLA/hybrid layers, disaggregation maturity.
  - Fixed (decision-relevant): OpenAI cache retention changed. GPT-5.6 and later default to a 30-minute minimum, with a 12-hour option (Responses API);
    older models keep the 5-10 minute and 24h modes. Cache-read multipliers are model-specific: Anthropic 0.1x, 0.05x (Opus 5.5, Sonnet 5.5), 0.025x (Fable/Mythos 5.1, 5.2);
    OpenAI 0.1x (GPT-5.6+) and 0.05x (newest). Recap range now 90% to 97.5%. Disaggregated prefill was called "mainstream"; vLLM labels it experimental and says it does not
    improve throughput, so the lesson now frames it as a latency-control tool.
  - Expanded: Anthropic automatic caching (not on Bedrock) and OpenAI implicit/explicit placement; structured-output grammar cache (24h) and extra input tokens;
    hybrid linear/sliding-window attention in KV lesson; reasoning tokens (billed as output, thinking_tokens field) in cost attribution; SWE-bench Pro caveat; OWASP 2026 edition note.
  - Sources opened: platform.claude.com/docs/en/build-with-claude/prompt-caching (first 100k of 167k chars); developers.openai.com/api/docs/guides/prompt-caching;
    platform.claude.com/docs/en/build-with-claude/structured-outputs (first 100k of 115k; refusal/max_tokens section not re-read); platform.claude.com/docs/en/build-with-claude/extended-thinking;
    arxiv.org/abs/2502.07776 (seven providers, ICML 2025: confirmed); arxiv.org/abs/2401.09670 (DistServe, OSDI 2024); arxiv.org/abs/2307.03172 (Lost in the Middle: confirmed);
    docs.vllm.ai/en/latest/features/disagg_prefill; ai.meta.com/blog/practical-ai-agent-security (Rule of Two, 31 Oct 2025: confirmed);
    genai.owasp.org/llmrisk/llm01-prompt-injection and /llm-top-10 (both still show the 2025 edition; RAG/fine-tuning statement confirmed);
    opentelemetry.io/docs/specs/semconv/gen-ai and github.com/open-telemetry/semantic-conventions-genai (no stability status visible; lesson wording kept).
  - Search results only, not opened: OWASP 2026 edition (Aug 2026), SWE-bench Verified post (openai.com 403; the 59.4% on a 27.6% subset and the Pro recommendation come from snippets),
    reports of Pro audits, GPT-5 router state (Dec 2025 rollback; GPT-5 Instant/Thinking retired Feb 2026; a 2026 default of GPT-5.5 Instant), hybrid-attention preprints (arXiv 2604.15039, 2607.01299, Kimi Linear 75%).
  - Not verified: Samsung, Redis March 2023, Chevy Tahoe, DPD, Klarna, Air Canada details; FrugalGPT; LLMLingua "~20x"; speculative decoding 1.5-3x; FP4/Blackwell claims;
    Mooncake and Dynamo status; Google cache terms; POC-failure surveys; vendor fine-tuning availability in finetune-vs-icl-vs-rag (the 2026-11-14 run found OpenAI is winding it down; this lesson is unchanged).
  - Flagged, not fixed: (1) `finetune-vs-icl-vs-rag.md` should say vendor fine-tuning is shrinking (OpenAI closed to new orgs 7 May 2026 per the 2026-11-14 run); next run should add it.
    (2) Next run: open the OpenAI SWE-bench post via another route, the OWASP 2026 release, and the OTel changelog. (3) Possible new lesson: reasoning-model serving and cost control; not built (scope).
    (4) Independent fact-check (research-fact-checker) not run; review stamps untouched. (5) recap files still lack "Test yourself" sections (structural).

- 2026-11-19 — technical-product-management — tier 1. No row was due, so I took the oldest tier-1 row (2026-11-05). Outcome: fixed and expanded.
  I read the README, all 9 lessons and the recap in full first. No open flags named this module beyond the 11-05 ones (Digital Omnibus hedge: resolved).
  - Fixed: Art. 73 paragraph said the high-risk tier was "reportedly postponed". The Digital Omnibus on AI is now in force (Regulation (EU) 2026/1744):
    Annex III high-risk 2 Dec 2027, Annex I 2 Aug 2028. Art. 73 deadlines (15/10/2 days) confirmed unchanged. OpenAI deprecation text now includes the
    safety/compliance exception and the 3-month tier. DORA sentence: throughput finding confirmed on Google's page; instability still secondary only.
  - Expanded: Anthropic's Sept 2025 postmortem as an AI quality-incident case (incidents lesson): evals missed it, feedback looked like noise.
  - Sources opened: artificialintelligenceact.eu/article/73 (deadlines); orrick.com/en/Insights/2026/07/EU-AI-Act-Update-Digital-Omnibus-Finalizes-8-Compliance-Changes
    (dates, Reg. 2026/1744; secondary law-firm source, not the Official Journal); platform.claude.com/docs/en/about-claude/model-deprecations (60 days; sampling params removed in 2026-10-21);
    developers.openai.com/api/docs/deprecations; dora.dev/research/2025/dora-report (amplifier); blog.google/.../dora-report-2025 (throughput);
    arxiv.org/abs/2406.12045 (pass^8 <25% retail); anthropic.com/engineering/a-postmortem-of-three-recent-issues; sre.google/sre-book/postmortem-culture;
    microsoft.com/en-us/research/articles/diagnosing-sample-ratio-mismatch-in-a-b-testing (6%, p<0.0005, bot filter).
  - Search results only: Collins word of the year 2025 (6 Nov 2025) and Karpathy Feb 2025 (news); DORA instability finding and AI Capabilities Model details (summaries); Omnibus adoption dates (sources disagree).
  - Not verified: openai.com sycophancy postmortem (403); Official Journal text; Knight market cap; Cagan, RICE, Kano, WSJF (checked 2026-09-21); Hamel FAQ (11-05); interview formats; 15-30% debt, 50-200 examples.
  - Flagged: (1) Possible new lesson: PM operating model with AI agents (11-05 flag, still open). (2) Open the Official Journal text and the DORA PDF for instability next run.
    (3) Independent fact-check not run; review stamps unchanged. (4) Cross-module: check other tracks that cite the 2 Aug 2026 high-risk date (e.g. grep "2 August 2026").

- 2026-11-20 — technical-product-sense — tier 1. No row was due (all tier-1 rows under 45 days, tier 2 and 3 not yet at cadence), so I took the oldest tier-1 row (2026-11-06).
  Outcome: fixed and expanded. I read the README, all 9 lessons and the recap in full first. Resolved the 11-06 flag on vendor dependency and model deprecation.
  - Fixed: (1) OWASP LLM Top 10 is now the 2026 edition (4 Aug 2026); the lesson said 2025 with excessive agency sixth. It is now third; unbounded consumption is sixth.
    (2) EU AI Act transparency rules were written as future ("take effect in August 2026"); they began 2 Aug 2026. Added the 2 Dec 2026 transition for machine-readable marking
    of generative systems already on the market. (3) Napkin: frontier tier was $10/$50 (about 5x); Fable 5.2 is now $8/$40 (about 4x, ~$3,100/month). Added Haiku 5.5 at $0.10/$0.50 (~$40/month).
    (4) MCP: spec says tool annotations (not descriptions) are untrusted unless from a trusted server; added the human-in-the-loop line. (5) 429 note: a spend limit you set yourself returns 400.
  - Expanded: model deprecation as a contract and reliability risk (Anthropic 60 days' notice; OpenAI 6 months GA, 3 months specialized; Sonnet 4.5 retires 30 Nov 2026; sampling parameters removed in API version 2026-10-21),
    with a failure mode and checklist item; METR evidence on AI coding speedup in the estimation lesson.
  - Sources opened: platform.claude.com/docs/en/about-claude/pricing; platform.claude.com/docs/en/api/errors; platform.claude.com/docs/en/about-claude/model-deprecations;
    developers.openai.com/api/docs/deprecations; digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai; cdp.cooley.com/digital-ai-omnibus-delays-key-deadlines-introduces-new-rules (secondary law-firm source);
    raw.githubusercontent.com/GenAI-Security-Project/GenAI-LLM-Top10/main/README.md; helpnetsecurity.com/2026/08/06/owasp-2026-llm-top-10-released (partial list);
    genai.owasp.org/llm-top-10 (still shows 2025; superseded); modelcontextprotocol.io/specification/latest/server/tools (spec 2026-07-28);
    datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header (now -08, 22 Oct 2026, still a draft: lesson wording holds); epoch.ai/data-insights/llm-inference-price-trends (9x-900x confirmed; first 100k chars);
    sre.google/workbook/error-budget-policy (budget exhaustion halts releases; page does not describe product sign-off, so the lesson's "product, development, and SRE agree in writing" line comes from the 11-06 SRE workbook source, not re-read); metr.org/blog/2026-02-24-uplift-update.
  - Search results only: Official Journal text of the Omnibus (entry into force 27 Jul 2026 and 2 Dec 2026 grace from secondary sources); OWASP 2026 positions 4 to 9 beyond the README list.
  - Not verified: Nielsen limits, lethal trifecta, Air Canada, CAP/GraphQL/gRPC claims (checked in earlier runs, not re-opened); 8.7 h / 52 min (arithmetic); Haiku 5.5 long-prompt tier.
  - Flagged, not fixed: (1) Verify the error-budget "agree in writing" wording against the SRE workbook implementing-slos page next run. (2) Cross-module: other tracks citing OWASP LLM Top 10 2025 numbering
    (e.g. excessive agency as LLM06) or the $10/$50 frontier price may be stale; grep "LLM06" and "2025 edition". (3) Independent fact-check (research-fact-checker) not run; review stamps unchanged.

- 2026-11-21 — product-sense — tier 1. No row was due (all tier-1 rows under 45 days, tier 2 and 3 not at cadence), so I took the oldest tier-1 row (2026-11-07). Outcome: fixed and expanded. README, 7 lessons and recap read in full.
  Fixed: (1) EU AI Act disclosure line was stale. The Digital Omnibus (Regulation (EU) 2026/1744, published July 2026) gives generative systems already on the market until 2 December 2026 for Article 50(2) marking. The chatbot-disclosure duty stays at August 2026. (2) Mermaid fallback in `motivation-and-behaviour.md` still said "M × A × T"; now "B = MAP" (the built page uses a hand-built diagram, so no HTML change there).
  Expanded: `user-research.md` now covers AI-moderated interviews (NN/g, 30 Jan 2026, 10-participant study), with a failure mode and a checklist item.
  Sources opened and read: digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai (August 2026; omnibus delays only cover high-risk); orrick.com 2026/07 Omnibus finalizes 8 changes (Art. 50(2) until 2 Dec 2026; links Reg. 2026/1744); nngroup.com/articles/synthetic-users (online-course example, recommendations); nngroup.com/articles/ai-interviewers; nngroup.com/articles/why-you-only-need-to-test-with-5-users (5 users, 3-4 per group, 20 for quantitative); ftc.gov 11 Sep 2025 AI-chatbot 6(b) release (seven companies, engagement monetization, harm to minors); behaviormodel.org (B=MAP, Prompt).
  Search results only, not opened: OpenAI Pulse retirement (help.openai.com 404; digit.in, gigazine, Engadget via search: announced 17-18 Jun 2026, 14-day wind-down); Digital Omnibus entry into force date (law-firm summaries; EUR-Lex not opened); Air Canada ruling (CRT page 403; ABA, McCarthy via search, 14 Feb 2024); California SB 243 (leginfo 403; Skadden, FPF via search); no 2026 update found on the FTC 6(b) study.
  Not verified: Harvard/BCG, FTC v Amazon, Kodak, Slack, Gmail, Kindle, Duolingo, Rosania/Handbook quotes, EMR "fifteen clicks", Instagram/Burbn, Hook model, Thaler & Sunstein, Christensen milkshake (all checked or hedged on 2026-11-07, not re-opened); OpenAI sycophancy April 2025 (openai.com blocked); Google PAIR guidebook content (page returned only a title); LinkedIn meter.
  Flagged: (1) Possible new lesson: AI-era user research (AI interviewers, synthetic users, trace review); a paragraph now exists, a full lesson is not built. (2) Consider a line on California SB 243 (companion-chatbot law, in force 2026) in `product-sense-for-ai.md` once the statute text can be opened. (3) Other modules that cite the EU AI Act Article 50 date (e.g. `ai-security-and-guardrails/`, `generative-ai/`) may need the 2 Dec 2026 marking change; not checked. (4) check_module: acronym warnings unchanged; no review stamps yet.

- 2026-11-22 — ai-security-and-guardrails — tier 2. No tier-1 row was due (all under 45 days). Due rows: agentic-ai and this module (both 30 days, 2026-10-23); tie broken toward this module (a security review is asked in every AI roadmap review, and it carried a cross-module Article 50 flag). Outcome: expanded. README, 3 lessons and recap read in full.
  - Expanded: (1) Article 50 aids: Commission guidelines (20 Jul 2026) and the voluntary Code of Practice on transparency of AI-generated content (31 Jul 2026), fine up to 15M euro or 3%, and the new Dec 2026 ban on non-consensual sexual-image and CSAM generators. (2) OWASP Top 10 for Agentic Applications (9 Dec 2025) added to the threat-model lesson. (3) Article 22 Omnibus status updated (Council keeps Article 22 as a right; Parliament open). (4) NIST Cyber AI Profile: preliminary draft 16 Dec 2025, comments closed 30 Jan 2026, no later draft found.
  - Verified accurate (opened): Constitutional Classifiers (86% to 4.4%, 339 people, ~3,700 hours, $55K, four cleared eight levels, one universal); many-shot (2 Apr 2024, 256 shots, 61% to 2%); Nasr et al. 150x (abstract); The Attacker Moves Second (12 defenses, >90%); Art. 55(1)(a); SCHUFA (7 Dec 2023, Art. 22(1) a prohibition in principle); OWASP 2026 list (4 Aug 2026, Excessive Agency LLM03, Hidden Context Exposure LLM08); Omnibus dates (Annex III 2 Dec 2027, Annex I 2 Aug 2028, in force 27 Jul 2026).
  - Sources opened: digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai; bakerbotts.com 2026/september Article 50 go-live (secondary); genai.owasp.org/llm-top-10 (still 2025); raw.githubusercontent.com/GenAI-Security-Project/GenAI-LLM-Top10/main/README.md; genai.owasp.org 2025/12/09 agentic Top 10; anthropic.com/research/constitutional-classifiers; anthropic.com/research/many-shot-jailbreaking; arxiv.org/abs/2311.17035; arxiv.org/abs/2510.09023; artificialintelligenceact.eu/article/55; aoshearman.com SCHUFA; csrc.nist.gov/pubs/ir/8596/iprd.
  - Search results only: Article 22 Omnibus positions (Addleshaw Goddard, Cuatrecasas, EDRi; sources conflict on timing); NIST Cyber AI Profile later status.
  - Not verified: ISO 42001 page (iso.org 403); DPDP dates; SOC 2 details; Greshake; DAN/CNBC; sleeper agents (not re-opened); Nasr personal-data detail (abstract does not mention it); next-gen classifier figures (opened 2026-10-23, not re-opened); Official Journal text; Article 50 fine amount from one secondary source.
  - Flagged: (1) agentic-ai (also due now) should be picked next. (2) Cross-module: `generative-ai/` may cite Article 50 without the guidelines or Code of Practice; not checked. (3) Independent fact-check not run; review stamps left at 2026-10. (4) Possible new lesson: guardrail tooling and evaluation of classifiers (build vs buy); not built.

- 2026-11-23 — agentic-ai — tier 2. No tier-1 row was due (all under 45 days). Only due row: agentic-ai (31 of 30 days, 1 overdue); it was also flagged by the 2026-11-22 run. Outcome: expanded. README, 8 lessons and recap read in full.
  - Expanded: (1) MCP spec 2026-07-28: stateless, tasks moved to an extension, Roots/Sampling/Logging and Dynamic Client Registration deprecated (multi-agent lesson). (2) A2A now under the Agentic AI Foundation. (3) Google Universal Commerce Protocol (Jan 2026) added to the commerce paragraph. (4) Project Vend phase 2 (18 Dec 2025): CEO-agent lesson in multi-agent lesson and recap. (5) MCP spec says tool descriptions are untrusted; OWASP MCP Top 10 is beta-stage (tools lesson). (6) Agent identity: per-hop identity mapping, narrower sub-agent scopes, stale approvals (safety lesson). (7) METR 50% time-horizon caveat (reliability lesson).
  - Verified accurate (opened): METR Feb 2026 update (unreliable-signal quote; speedup estimates); Meta Rule of Two (31 Oct 2025, three properties); OWASP MCP03:2025 = Tool Poisoning; Anthropic context-engineering techniques match the context lesson; A2A v1.0 current, signed Agent Cards (JWS) present.
  - Sources opened: modelcontextprotocol.io/specification/latest and /2026-07-28/changelog; a2a-protocol.org/latest/ and /whats-new-v1/; metr.org/blog/2026-02-24-uplift-update/; metr.org/time-horizons/; owasp.org/www-project-mcp-top-10/; ai.meta.com/blog/practical-ai-agent-security/; anthropic.com/engineering/effective-context-engineering-for-ai-agents; anthropic.com/news/project-vend-2; aaif.io/blog/agent-identity-and-delegated-access-in-mcp-systems; developers.google.com/universal-commerce-protocol.
  - Search results only (not opened): OpenAI Instant Checkout scale-back (Digital Commerce 360, TechCrunch, Forrester; already in lesson, opened 2026-10-23); AAIF membership and projects (linuxfoundation.org press, aaif.io); Gartner 40% agentic cancellation forecast (press release returned 403; not added); IETF agent-auth drafts.
  - Not verified: A2A v1.0 release date; UCP launch date and governance; GitHub MCP exploit; Chevy Tahoe; Replit; EchoLeak; chroma context-rot; Anthropic multi-agent 90.2%/15x and tau-bench numbers (verified 2026-10-23, not re-opened); current METR 50% horizon values.
  - Flagged: (1) Possible new lesson: agent identity and delegated authorization (OAuth token exchange, MCP authorization); a paragraph now exists. (2) Independent fact-check not run; review stamps untouched. (3) Gartner agent-washing/40% cancellation claim could be added once the press release can be opened. (4) Cross-module: `tool-calling/` and `api-integrations/` may cite MCP without the 2026-07-28 changes; not checked.

- 2026-11-24 — llms — tier 2. No tier-1 row was due (all under 45 days). Only due row in any tier: llms (30 of 30 days). Outcome: fixed and expanded. README, 7 lessons and recap read in full.
  - Fixed: (1) Fable 5.1 ($10/$50) replaced by Fable 5.2 ($8/$40, default effort `high`); price spread now about 80x. (2) Haiku 5.5 long-prompt tier is five times the base price ($0.50/$2.50 above 100,000 tokens); lesson only said "higher". (3) Sampling-parameter 400 list now names Fable 5.2. (4) Recap Sydney story now cites Microsoft's own post (5 turns/session, 50/day, 17 Feb 2023); the stated cause is session length, not sampling, so the takeaway was rewritten. (5) Open-weight claim now has a figure (Epoch: about four months, 8 index points, Jan-May 2026).
  - Expanded: OpenAI price ladder (GPT-6.x) in choosing-a-model; default-effort trap made concrete (Opus 5 `high`, Opus 5.5 `medium`); fast mode; model retirement dates as a roadmap dependency; why models hallucinate (OpenAI, 5 Sep 2025: accuracy-only scoring rewards guessing, error and abstention rates); 1M tokens is about 555k words on the new tokenizer; origin of "jagged frontier" with the BCG-style field-study figures; structured outputs, prefill and forced-tool-use rejection in the prompting lesson; cached long prompt as an option before RAG.
  - Verified accurate (opened): 1M windows on all current models; compaction still beta; context rot wording; tokenizer ~30% more tokens; 3-5 examples and "think thoroughly" guidance; thinking tokens billed as output (Anthropic and OpenAI); API version 2026-10-21 rejects any sampling parameter; Thinking Machines (80 unique of 1,000, batch-invariant kernels fix it, slower); Chroma (18 models, 14 Jul 2025, focused ~300 vs full ~113k tokens); Lost in the Middle (TACL 2023).
  - Sources opened: platform.claude.com/docs/en/models/overview; .../about-claude/pricing; .../build-with-claude/context-windows; .../thinking (sampling section); .../effort; .../about-claude/models/choosing-a-model; .../prompt-engineering/claude-prompting-best-practices; .../api/migration-2026-10-21 (preview only); developers.openai.com/api/docs/guides/reasoning; developers.openai.com/api/docs/models (may be partial list); trychroma.com/research/context-rot; arxiv.org/abs/2307.03172; thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference; openai.com/index/why-language-models-hallucinate; blogs.bing.com/search/february-2023/The-new-Bing-Edge-Updates-to-Chat; aiinstitute.hbs.edu/navigating-the-jagged-technological-frontier; epoch.ai/data-insights/open-closed-eci-gap (first 100k of 168k characters).
  - Search results only: strawberry tokenization explanation (TechCrunch, blogs); prompt-engineer posting decline (Fortune, Indeed economist; magnitudes unsourced); Bing cap loosened to 6/60 on 21 Feb; jagged-frontier effects outside the frontier (journal abstract; HBS page gives no figure); Arena AI 29 Elo gap; UK AISI cyber lag.
  - Not verified: SSRN/HBS PDF (403); Gemini current lineup (redirect not followed); OpenAI temperature behavior on reasoning models (page silent); top-p/top-k definitions; routing-savings recap story; Llama 3 and PyTorch citations in what-is-an-llm (checked 2026-10); GPT-6 effort details beyond the page.
  - Flagged: (1) Possible new lesson: reasoning models and effort (repeat flag, 10-25). (2) Possible new lesson: hallucination and calibration for PMs. (3) Cross-module: any track citing Fable 5.1 or $10/$50 frontier pricing, or "GPT-5" as OpenAI's latest, is stale; grep "Fable 5.1" and "GPT-5". (4) Independent fact-check not run; review stamps untouched. (5) check_module acronym warnings (AISI, GPT, TACL) are new; define on next pass.

- 2026-11-25 — evaluation-and-observability — tier 2. No tier-1 row was due (all under 45 days). Only due row in any tier: this module (30 of 30 days). Outcome: fixed and expanded. README, 2 lessons and recap read in full.
  - Fixed: (1) Evan Miller's paper was described as arguing for "standard errors and paired comparisons"; the abstract only promises formulas for analyzing eval data and comparing two models, plus lower-noise experiment design. Reworded. (2) "Vibe-based evals" and "ROUGE gives false confidence" overstated OpenAI's guide; it names "it seems like it's working" and waiting until launch, and warns against relying only on academic metrics (BLEU, perplexity). Reworded.
  - Expanded: (1) Vendor lock-in failure mode and checklist item: OpenAI Evals dashboard, API and graders went read-only (notice 3 Jun 2026) and shut down 30 Nov 2026, with Promptfoo as the migration path. (2) Balanced test sets (both directions) and an "Unknown" option for model graders, from Anthropic's agent-evals guide.
  - Verified accurate (opened): pass@k/pass^k and the 75% -> 42% example; "20-50 simple tasks drawn from real failures"; capability vs regression evals and saturation; grade outcome, not path; Sept 2025 postmortem (three bugs, "relied too heavily on noisy evaluations", "recovers well from isolated mistakes", continuous production checks); Hamel FAQ (first 30 traces yourself, 100+ overall, pass/fail, TPR/TNR on held-out test, re-run every 2-4 weeks with 100+ fresh traces, synthetic-data caveats); Zheng et al. (>80% agreement; position, verbosity, self-enhancement); Panickssery et al. (self-recognition correlates linearly with self-preference); Chen et al. (84% -> 51%); Narayanan/Kapoor critique (prime-only test, code formatting); Marchisio et al. (1.7% vs 16.0%).
  - Sources opened: anthropic.com/engineering/demystifying-evals-for-ai-agents (9 Jan 2026); anthropic.com/engineering/a-postmortem-of-three-recent-issues; hamel.dev/blog/posts/evals-faq (updated 21 Sep 2026; first 100k of 154k chars); developers.openai.com/api/docs/guides/evaluation-best-practices; developers.openai.com/api/docs/deprecations; arxiv.org/abs/2306.05685; arxiv.org/abs/2307.09009; arxiv.org/abs/2404.13076; arxiv.org/abs/2411.00640 (abstract); aclanthology.org/2024.findings-emnlp.935; normaltech.ai/p/is-gpt-4-getting-worse-over-time; opentelemetry.io/docs/specs/semconv/gen-ai (moved notice only); github.com/open-telemetry/semantic-conventions-genai (README gave no stability status).
  - Search results only: 2026 practitioner guides on online evals and judge calibration (dev.to, Datadog, W&B, PromptLayer); no authoritative 2026 data on agent trajectory evals found; not cited.
  - Not verified: OTel GenAI stability status (still open; pages give none); Hamel FAQ final 54k chars (production, agent, RAG answers); the Promptfoo cookbook migration page; the "5% regression" and 42% arithmetic beyond Anthropic's example; linked content/04 and agentic-ai lessons not re-audited.
  - Flagged: (1) Cross-module: content/04-evals-observability/evals.md and observability.md may still name OpenAI Evals as a tool, and may call OTel GenAI conventions standard (10-26 flag, still open); grep "OpenAI Evals". (2) check_module WARNs unchanged (no worked example, no "Test yourself", no depth map); structural, not built. (3) Independent fact-check not run; review stamps untouched. (4) No new-lesson gaps.

- 2026-11-27 — product-sense — voice rewrite (owner-requested, outside the rotation). Outcome: rewritten, fact-checked, stamped. README, 7 lessons and recap rewritten in the human teaching voice of `VOICE-GUIDE.md`.
  - Quotes: 24 credited quotes from The Growth Podcast with Aakash Gupta at first, 23 now (one Nesrine Changuel quote dropped with the Deliveroo story). `check_quotes.py` verifies all 23 against the local transcripts; the show credit line is in every lesson that quotes it.
  - Facts changed or added, with sources: B = MAP and the Prompt rename (behaviormodel.org); Hook model (nirandfar.com); Duolingo Streak Freeze and notification bandit (blog.duolingo.com, research.duolingo.com KDD 2020); Nudge definition (Chicago Booth Review; Mongin and Cozic, doi.org); FTC v Amazon $2.5B settlement and FTC AI-companion 6(b) orders (ftc.gov); Harvard/BCG jagged-frontier study (bcg.com); OpenAI sycophancy rollback, ChatGPT Pulse launch and sunset (openai.com, help.openai.com); why models hallucinate (arxiv.org 2509.04664, openai.com); EU AI Act Article 50 and the Article 111(4) marking date of 2 December 2026 (digital-strategy.ec.europa.eu, artificialintelligenceact.eu, and the Official Journal text of Regulation (EU) 2026/1744 on eur-lex.europa.eu); Microsoft HAX guidelines and Google PAIR guidebook; NN/g five-user, quantitative-sample, synthetic-user and AI-interviewer articles (nngroup.com); Christensen jobs-to-be-done (christenseninstitute.org, hbr.org); Kodak (IEEE Spectrum, HBR); Cagan on domain experience (svpg.com); CDC source in domain expertise (cdc.gov); Kindle vision and Working Backwards (aboutamazon.com, allthingsdistributed.com); GV design sprint (gv.com); Gmail undo send (Gmail and Workspace blogs). Glossary entries added for B = MAP, conscious friction and Proven, better, new (`scripts/glossary_data.py`).
  - Claims cut because they rested only on secondary sources or could not be sourced: the Deliveroo Mother's Day notification, the Air Canada chatbot ruling (CBS News and Dentons summaries; the CRT decision was not opened), the Slack/Tiny Speck origin (TechCrunch only), the Burbn-to-Instagram pivot (TechCrunch only), the term "PRFAQ" (not in the Vogels post), the LinkedIn meter story and the Rosania quote. Each was replaced with a general sentence or a labelled illustration, or dropped.
  - Stale copy fixed outside the track: root `README.md` craft-tracks row (now six habits plus the AI capstone, including user research and creativity) and the product-sense landing card in `scripts/build_site.py` (now lists user research).
  - Independent fact-check (`research-fact-checker`, blind): 8 passes. The last pass on creativity, communication and recap returned CLEAN: yes (25 OK, 0 unsupported) with web access ok; earlier passes left no open rows on the other lessons. Stamped 2026-11 · medium on all 7 lessons.
  - check_module: PASS, avg sentence 16.7, 7% over 30 words, Flesch 60 (stamps present; 2026-09-29 baseline 15.4, 7, 53).

- 2026-11-28 — technical-product-management — voice rewrite (owner-requested, outside the rotation). Outcome: rewritten, fact-checked, stamped. README, 8 lessons and recap rewritten in the human teaching voice of `VOICE-GUIDE.md`; `discovery-to-delivery.md` was the sample lesson from the programme's foundation and only had small fact edits here.
  - Quotes: 21 credited quotes from The Growth Podcast with Aakash Gupta, all verified by `check_quotes.py` against the local transcripts. Episodes with swapped speaker labels (Lopopolo, Jason Knight) avoided. The show credit line is in every lesson that quotes it.
  - Facts added or changed, with sources: RICE credited to Sean McBride, Intercom blog, 5 January 2018 (the formula is an image on that page; LogRocket's guide states it in text); Kano model, Kano et al. 1984 (J-STAGE abstract; type names only); WSJF as cost of delay divided by job duration (SAFe extended guidance); Knight Capital (SEC Release 34-70694); postmortem triggers and review (Google SRE book chapter); SRM rate, threshold and MSN example (Microsoft Research, 2020); pass^k (tau-bench, arXiv 2406.12045); Anthropic's September 2025 postmortem; EU AI Act Article 73 deadlines and the Digital Omnibus dates of 2 December 2027 and 2 August 2028 (Commission AI Act Service Desk, with a confirm-with-counsel line); model deprecation notice periods and the `2026-10-21` API parameter removal (Anthropic and OpenAI docs); vibe coding as Collins' Word of the Year 2025, coined by Andrej Karpathy (Collins blog, 6 November 2025; no February 2025 date); evals FAQ guidance (Hamel Husain and Shreya Shankar); Scrum sprints of one month or less (Scrum Guide 2020); Itamar Gilad's Confidence Meter page. Glossary entries added: RICE, Kano model, Cost of delay (WSJF), Sample ratio mismatch (SRM), Dual-track discovery, Expand-migrate-contract (`scripts/glossary_data.py`).
  - Claims cut or softened because they rested only on secondary sources or overreached their source: Knight "two-thirds of market cap" and the "rehearsed rollback" framing (now the SEC order's own findings); the DORA instability clause (now a link to `ai-assisted-development/measuring-and-governing.md`); the AI Product Owner and Data-Informed PM career-guide titles; "Stripe, GitHub, Datadog"; the Kano definitions (names only); the "15-30%" debt allocation; the "5%/50%" migration tail; "50-200" eval inputs; the law-firm summaries of Article 73; "at Amazon, Google, Microsoft" (now "TPM can also mean"); the 40/40/20 split (now illustrative); Goodhart's law by name; several advice lines relabelled as the lesson's judgment.
  - Diagram and count fixes: swapped value-vs-effort quadrant labels (mermaid fence and `diagrams/technical-product-management/prioritization-and-roadmaps-0.html`); post-spike summariser dot moved and positions labelled qualitative; incidents node added to the README diagram and `index-0.html`; canary and ramp percentages labelled as examples in the lesson and `launches-rollouts-and-migrations-0.html`; build meta "9 lessons"; capstone now says "previous eight lessons" and numbers Incidents as lesson 8. README gained a Where the depth lives map; recap gained an incidents row, "(an illustration)" labels, a 10-question Test yourself and Sources.
  - Independent fact-check (`research-fact-checker`, blind): 7 passes. Pass 1 found 1 WRONG (the discovery worked example's "about half of all tickets") and 10 UNSUPPORTED; later passes cleared labelling and sourcing rows; the last pass on prioritization and discovery returned CLEAN: yes (24 OK, 0 unsupported) with web access ok, and earlier passes left no open rows on the other lessons. eur-lex.europa.eu was blocked by a bot challenge, so the Omnibus dates are cited to the Commission's AI Act Service Desk instead. Stamped 2026-11 · medium on all 9 lessons (the framework sets medium for this track, with no per-lesson exception).
  - check_module: PASS, avg sentence 15.9, 2% over 30 words, Flesch 62 (stamps present; before this pass 16.6, 8, 55, WARN; 2026-09-29 baseline 16.5, 10, 54).

- 2026-12-06 — technical-product-sense — voice rewrite (owner-requested, outside the rotation). Outcome: rewritten, fact-checked, stamped. README, 9 lessons and recap rewritten in the human teaching voice of `VOICE-GUIDE.md`.
  - Quotes: 28 credited quotes from The Growth Podcast with Aakash Gupta, all verified by `check_quotes.py` against the local transcripts. Lopopolo and Jason Knight episodes avoided. The show credit line is in every lesson that quotes it.
  - Facts added or changed, with sources (opened 2026-12-06): API errors and 429 behaviour, including the tier spend-cap 429 with no `retry-after` and the 400 for a spend limit you set (platform.claude.com/docs/en/api/errors); `temperature`, `top_p` and `top_k` removed in API version `2026-10-21`, and Claude Sonnet 4.5 announced 30 Sep 2026 and retired 30 Nov 2026 (model-deprecations page); Idempotency-Key Internet-Draft version 09, 21 Nov 2026, 409 and 422 (IETF datatracker); MCP spec 2026-07-28 untrusted annotations and human able to deny tool calls (modelcontextprotocol.io); Nielsen's 0.1/1/10 s limits (nngroup.com); error budget as 100% minus the SLO, policy approved by PM, development and SREs, example actions (Google SRE workbook); uptime arithmetic on a 365-day year (8.76 h, 52.6 min, derived); METR 19% longer and "unreliable signal", and the full name (metr.org blog and About); the lethal trifecta credited to Simon Willison, 16 Jun 2025; EU AI Act transparency from 2 Aug 2026, high-risk 2 Dec 2027 (Annex III) and 2 Aug 2028 (Annex I), and Article 2 scope (AI Act Service Desk Art. 113 and Art. 2, Commission regulatory-framework page); OWASP Top 10 for LLM Applications 2026 (4 Aug 2026; LLM01, LLM02, LLM03, LLM06) and the OWASP full name and IDOR cheat sheet; HIPAA (govinfo.gov Public Law 104-191), PCI Data Security Standard (PCI SSC glossary) and GDPR (EUR-Lex) names; Epoch AI 9x-900x a year (12 Mar 2025); prompt-caching multipliers (1.25x, 2x; reads 0.025x, 0.05x, 0.1x) and model prices for Sonnet 5.5, Fable 5.2 and Haiku 5.5 (Anthropic pricing page); thinking tokens billed as output (Anthropic Steering thinking page). Six glossary entries added: REST, Error budget, OLTP vs. OLAP, Synchronous vs. asynchronous work, Horizontal vs. vertical scaling, Spike (`scripts/glossary_data.py`).
  - Arithmetic fixes: the latency worked example now sums (1,900 ms before, 650 ms after, still 150 ms over a 500 ms target measured from the last keystroke; search service about 13%); the support napkin now prices a rejected draft (break-even about 34% acceptance, about -$0.18 a ticket at 25%, +$0.72 at 70%). New invented worked examples with arithmetic in economics (follower notifications) and security (support agent review).
  - Claims cut or softened: the Air Canada story (secondary only); REST "powers the large majority"; "most leaks are authorization bugs" (lesson and diagram); the DPDP example (no primary could be opened: meity.gov.in 403, indiacode.nic.in timeout); the 90/10 rule; the duplicate notice-period detail; GPAI and Omnibus in-force dates; many superlatives (highest-leverage, most dangerous, cheapest and fastest, more than any other lever); advice relabelled as the lesson's judgment; delay and hop figures labelled illustrative; Qu and Leue debt shares stated as their views (a third, a fifth) with no data.
  - Diagram and count fixes: "six layers deep" (how-systems override); "in that order of leverage" removed and figures labelled illustrative (latency override); security override caption; security and economics nodes added to the README mermaid and `index-0.html`; build meta "9 lessons"; landing card in `scripts/build_site.py` and root `README.md` craft-tracks row list all nine topics. README gained a Where the depth lives map; recap gained security and economics rows, "(an illustration)" labels, a 10-question Test yourself and Sources.
  - Volatility: `CONTENT_FRAMEWORK.md` section 6 now records the exception for this track. Stamped 2026-12 · fast on apis-and-contracts, security-and-privacy, economics-of-infrastructure and technical-sense-for-ai; 2026-12 · stable on the other five.
  - Independent fact-check (`research-fact-checker`, blind): 4 passes. Pass 1 found 6 UNSUPPORTED; pass 2 found 4 UNSUPPORTED; pass 3 found 1 WRONG (Hila Qu's lane is about a third of team effort) and 1 UNSUPPORTED (PCI expansion); the last pass returned CLEAN: yes (25 OK, 0 unsupported) with web access ok.
  - check_module: PASS, avg sentence 16.5, 5% over 30 words, Flesch 63 (stamps present; before this pass 14.8, 6, 59, WARN). Remaining acronym note: "III" (Annex III).

- 2026-12-08 — building-ai-native-products — voice rewrite (owner-requested, outside the rotation). Outcome: rewritten, fact-checked, stamped. README, 11 lessons and recap rewritten in the human teaching voice of `VOICE-GUIDE.md` (branch `claude/pm-voice-bain`).
  - Quotes: 31 credited quotes from The Growth Podcast with Aakash Gupta, all verified by `check_quotes.py` against the local transcripts. Lopopolo and Jason Knight episodes avoided. The show credit line is in every lesson that quotes it. Guest roles are attributed to the episodes ("whom the episode introduces as ...") or dropped.
  - Rename: the invented support copilot was renamed "Mossdraft" in every lesson, the diagrams, the glossary example and the historical roadmap row, so it no longer collides with a real product named by a guest.
  - Facts added or changed, each with a primary source opened 2026-12-08: Microsoft's HAX guidelines library and the CHI 2019 publication page (18 guidelines, titles G1, G2, G9, G10, G11); Anthropic's Effort and Steering thinking docs (effort sweep on your own evals, per-model defaults differ, thinking billed as output); Anthropic's Building effective agents (simplest solution first, workflows vs. agents, checkpoints, stopping conditions, the absolute-file-path tool example); the MT-Bench paper (three judge biases, over 80% agreement); Evan Miller's error-bars paper (evaluations are experiments); Anthropic's Demystifying evals for AI agents (pass@k, pass^k, 0.75³ ≈ 42%, capability vs. regression, saturation); Claude Code auto mode (93% of prompts accepted, approval fatigue, classifier on riskier actions only); Measuring agent autonomy (about 20% to over 40% auto-approve, 5% to about 9% interrupts, default-settings caveat); BCG 2023 (23% worse outside the frontier, recap only); Hamel Husain and Shreya Shankar's evals FAQ (judge validation, read until no new failure modes, untouched test set). New principles with no numbers: online evals feeding the offline set, a fallback model, freezing the rubric, keeping failing evals, long-running agent work, scoped agent credentials, consent for logged traces.
  - Arithmetic fixed: model-intuition failure causes now sum to 18 (7, 5, 3, 3) to match the pass rates; hill-climb holdout step 5 is 45/60 = 75% (was 74%) with every count shown; capstone adds three rounds to a holdout of 52/60 = 86.7% against the 85% bar; recap Q9 says 79%; how-users uses 12 of 300 (4%); the spec and capstone widen gates both use a 50-80% light-edit range.
  - Claims cut or softened: Lee & See and Parasuraman & Riley (unopenable); Kelley 1984 (ACM 403); the Dell'Acqua / HBS jagged-frontier attribution (paper 403, HBS page secondary); Meta's Rule of Two and Willison's lethal trifecta detail (now one line and a link to `agentic-ai/safety-security-and-governance.md`); the Google PAIR mention; the "97% press" note; superlatives ("the products that win", "best test of real value", "most AI launches fail"); rules of thumb labelled as the lesson's judgment (example floors, 40-60 cases, 30 failures, 70/30 split); invented vignettes labelled.
  - Diagrams: spec chip "at least 10 and 3 (this template's floor)"; "40 to 60 (a rule of thumb)"; "at least 30 (our floor)"; "calibrated trust" replaces "appropriate reliance".
  - Glossary: added pass@k and pass^k, Reasoning effort, Approval fatigue, Online vs. offline eval; Wizard of Oz example renamed.
  - Volatility: `CONTENT_FRAMEWORK.md` section 6 now records the exception for this track. Stamped 2026-12 · medium on designing-for-ambiguity, ux-practice-the-ai-feature-spec, researching-agent-interactions and capstone-ship-one-ai-native-feature; 2026-12 · fast on the other seven lessons and the recap.
  - Independent fact-check (`research-fact-checker`, blind): 5 passes. Pass 1 found 3 UNSUPPORTED (and an autonomy-level wording mismatch); pass 2 found 2; pass 3 found 2 (the jagged-frontier attribution, cut); pass 4 found 3 guest-role claims; pass 5 over all 13 files returned CLEAN: yes (66 OK, 0 unsupported) with web access ok.
  - check_module: PASS, avg sentence 15.8, 5% over 30 words, Flesch 69 (before this pass 11.7, 3, 71, PASS but clipped for the voice checks).

- 2026-12-09 — AI technical tracks, Phase 0 (owner-approved fix pass from `AI_COURSE_GAP_REPORT.md` section 5, outside the rotation). Outcome: fixed stale and rule-breaking lines only. This was not a full review of any lesson, so no stamp was added or changed, and no `last_refreshed` date moved for the tracks touched.
  - cost-optimization: cut the Gartner "5 to 30 times the tokens" sentence and its "not opened" note (finops lesson). Fable 5.1 at $10/$50 replaced by Fable 5.2 at $8/$40, and the cache-read row now names Fable 5.2 and 5.1 at 0.025x (Anthropic pricing page, opened 2026-12-09). README scope note no longer claims the topic is the most covered in the curriculum.
  - evaluation-and-observability: README scope note rewritten the same way.
  - prompt-engineering: "newest models, such as Opus 5.5 and Fable 5.1" now cites the models overview, which lists Fable 5.2 and Opus 5.5 as "Adaptive (always on)"; the Fable 5.1 progress-update line now covers Fable 5.1 and 5.2 per Anthropic's prompting best-practices page (both opened 2026-12-09).
  - ai-engineering (`content/`): model-routing no longer calls GPT-5 "the biggest product in the industry" or its router the "default architecture"; it cites OpenAI's GPT-5 launch post (7 August 2025, opened 2026-12-09) and labels the takeaway as our view. Two headings renamed so the scorer finds the failure-modes section that was already there: `quantization-formats.md` ("Failure modes: when quantization *hurts*") and `production-failure-modes.md` ("Failure modes: the catalog").
  - Refresh table: added context-engineering (tier 2, `never`: no stamps and no earlier run in this log), machine-learning, tensors, access-control and learning-paths (tier 3). The four tier-3 rows use the month of their lesson stamps (all `Last reviewed: 2026-10`). The stamps carry no day and the shallow git clone does not show when they were written, so no day is given; treat `2026-10` as 2026-10-01 for the cadence. access-control's date is the commit that added the track with its stamps (2026-10-01).
  - Not done here (outside the approved Phase 0 list): the volatility exceptions in item 10 of the gap report, and the "not opened" Sources notes in item 7. The same "most exhaustively covered topic" phrase remains in `GENERATIVE_AI_ROADMAP.md` (a planning doc). Independent fact-check not yet run on the edited lines.
  - Known gaps left for the rewrite passes (found by the fact-checker, not fixed in Phase 0): `few-shot-cot-self-consistency.md` now has a Sources list, but it has no stamp and no labelled worked example. `prompts-in-production.md`, `content/02-reliable-outputs/model-routing.md` and `content/06-strategy-tradeoffs/recap.md` have no Sources list and no stamp. `model-routing.md` lacks a worked example and an Under the hood section. Older unsourced numeric claims remain across these tracks. Phase 0 added no stamps.
- 2026-12-11 — evaluation-and-observability — voice rewrite (owner-requested, outside the rotation; Phase 1 of `AI_COURSE_GAP_REPORT.md`). Outcome: rewritten, fact-checked in four blind passes (last pass: 41 OK, 0 WRONG, 0 STALE, 0 UNSUPPORTED, `CLEAN: yes`), stamped fast. Both lessons and the recap are in the human teaching voice of `VOICE-GUIDE.md`; the README is rewritten and unstamped. New sections: who decides pass or fail, and how good is your judge (TPR/TNR correction derived in the lesson). The GPT-4 prime-number story is told by paper version. The OpenAI Evals shutdown date (30 Nov 2026) is updated, and the Goyal episode is now linked.
- 2026-12-11 — context-engineering — voice rewrite (owner-requested, outside the rotation; Phase 1 item 2 of `AI_COURSE_GAP_REPORT.md`). Outcome: rewritten, fact-checked in nine blind passes (last pass: 36 OK, 0 WRONG, 0 STALE, 0 UNSUPPORTED, `CLEAN: yes`), all 7 lessons stamped fast; README unstamped. README, 7 lessons and recap are in the human teaching voice of `VOICE-GUIDE.md`. New: "A repo as the team's memory" section, thinking room, the compaction-versus-bigger-windows disagreement (sourced to Anthropic's post and the context-windows docs, as of 2026-12-11), seven invented worked examples, a recap Test yourself. Stulberg, Torres and Jiaona Zhang are described, not quoted, because their speaker labels are machine-inferred or the transcript lacks punctuation; quotes come from Lee, Zedlewski and Hubner. Also: memory-and-context/session-user-and-organizational-memory.md got one pointer sentence; pointer added, facts unchanged, its stamp is untouched.
- 2026-12-12 — agentic-ai — voice rewrite (owner-requested, outside the rotation; Phase 2 of the AI plan, largest track first). Outcome: rewritten, fact-checked in nine blind passes (last pass: 96 OK, 0 WRONG, 0 STALE, 0 UNSUPPORTED, `CLEAN: yes`), all 8 lessons and the recap stamped fast; README unstamped. README, 8 lessons and recap are in the human teaching voice of `VOICE-GUIDE.md`. New: eight invented worked examples (arithmetic checked), five glossary entries (agent-skills, progressive-disclosure, computer-use, agents-rule-of-two, metr-time-horizon), a "Where the depth lives" map, a recap Test yourself. Sixteen quotes from Huryn, McAulay, Folkman, Zhang, Hubner and Crivello pass `check_quotes.py`; Oberhauser is described, not quoted. Claims resting on unopened sources (Just Walk Out, ScaleFactor, Instant Checkout scale-back, Choudary, an autonomy-ladder product example) were cut. Vendor pages dated "as of 2026-12-12" only where opened this run. Open follow-ups: undated vendor docs pages (effort, hooks, skills, computer use, permissions) can change without notice; the lfaidata.foundation ACP link is a bare post-ID URL.
- 2026-12-12 — llms — voice rewrite (owner-requested, outside the rotation; Phase 2 of the AI plan, second track). Outcome: rewritten, fact-checked in nine blind passes (last pass: 62 OK, 0 WRONG, 0 STALE, 0 UNSUPPORTED, `CLEAN: yes`, web access ok), all 7 lessons and the recap stamped fast; README unstamped. Baseline avg sentence 19.9 and 18% over 30 words; now 16.8 and 5%, Flesch 63. New: seven invented worked examples (attention kept; Haiku 5.5 price cliff; invoice slices; ticket few-shot leak; softmax temperature table; model routing; cached handbook), a recap Test yourself, a README depth map, glossary entries Top-p, Top-k sampling and Benchmark saturation. Sixteen quotes (Danilowicz, Hirsch, Aman Khan, Nookula, Raviv, Husain, Shankar, McKinnon, Balfour, Laraki, Shcheglov, Huryn) pass `check_quotes.py`; the 2026-07-13 Nookula episode is described, not quoted. Facts changed: OpenAI top model GPT-6.2 Astra to GPT-6.3 Astra; added Anthropic's 'start with Opus 5.5 for most workloads'; `top_p` default 0.99 and the 400 error on `top_p=1` or both parameters; Epoch caveats replaced with the page's own. Cut: strawberry, prompt-engineer and routing stories in the recap; the AISI/Arena note; unsourced claims about letter counting, window size and benchmark tuning. The stale cost-optimization price (gap report item 2) was already fixed in Phase 0: that page now says Fable 5.2 at $8 and $40. Open follow-ups: undated vendor docs pages (effort, thinking, pricing, models, OpenAI models) change often, so re-read them at the next review; the Anthropic tokenizer figure (about 30 percent more tokens) and the 555k versus 750k words figure are both quoted from the docs and are not exactly consistent; top-k in the RAG lessons still links to the retrieval entry.
- 2026-12-23 — system-design — voice rewrite (owner-requested, outside the rotation; Phase 2 of the AI plan). Outcome: rewritten, fact-checked, stamped. README, 15 lessons, the question bank and the recap are in the human teaching voice of `VOICE-GUIDE.md` (branch `claude/ai-phase2-system-design`), built in seven batches, each blind-checked by `research-fact-checker` until `CLEAN: yes`; the final pass returned `CLEAN: yes` with web access ok. Stamped 2026-12 · fast on genai-and-agent-platforms, 2026-12 · medium on ml-system-design, 2026-12 · stable on the other 13 lessons, the question bank and the recap; README unstamped.
  - Quotes: 5 credited quotes from The Growth Podcast with Aakash Gupta (Viswanathan, Rathi, Fatehpuria, and Lewis C. Lin twice), all verified by `check_quotes.py`. The credit line now links the transcripts' licence. Lessons with no usable quote have no From the show section.
  - Facts added, each from a primary source opened during the batches: UUIDv7 (RFC 9562); FCM legacy API deprecation and APNs authentication; S3 pre-signed URLs reusable until expiry; content-defined chunking (LBFS, rsync); contraction hierarchies; Kafka 4.0 to 4.4 (no ZooKeeper, KIP-848, share groups); Gmail, Yahoo and Outlook.com sender rules and RFC 9989 (DMARC); Stripe idempotency and webhooks; PCI SAQ A conditions; DistServe; three 2025 incidents (Google Cloud, Cloudflare, AWS) from the operators' own reports; event sourcing and CQRS references; IRS Publication 583 for the double-entry rule.
  - Facts fixed: Gorilla 1.37 bytes (not bits) per point; pre-signed URLs not one-use; PCI scope shrinks rather than vanishes; ZREVRANGE deprecated, ZRANGE … REV used; stock-exchange rates per session length; Raft failover derived from 150–300 ms timeouts; DKIM signs with a private key; quorum overlap is not linearizability; recap pattern errors (Kappa label, autocomplete connections, geohash-like tiles, wallet "regulatory compliance").
  - Claims cut or narrowed: named-company scale figures behind the reference designs (Drive, Maps, YouTube, WhatsApp, Twitter fan-out), "DynamoDB uses consistent hashing", the PSP vendor list, "regulators and auditors expect", "every machine at once", unsourced superlatives; rules of thumb labelled as the lesson's judgment. Author credit for the *System Design Interview* chapters removed, because the opened ByteByteGo pages name no author; the chapters are cited as a ByteByteGo course, placed by volume per ByteByteGo's own listing.
  - Counts: 15 lessons plus a 53-row question bank, 38 distinct designs (39 design sections, one repeated). Fixed in the recap, README, `index-0.html`, build meta, the landing card and the root README. Glossary: 11 new terms (pre-signed URL, event sourcing, UUIDv7, email authentication, stream watermark, content-defined chunking, contraction hierarchies, Bloom filter, dead-letter queue, simhash, disaggregated serving), idempotency-key aliases, and corrected examples for erasure coding and the double-entry ledger.
  - Volatility: `CONTENT_FRAMEWORK.md` section 6 now records the genai (fast) and ml (medium) exceptions and the note on vendor facts in data-infrastructure and web-scale-services.
  - check_module: PASS, avg sentence 16.6, 5% over 30 words, Flesch 62 (baseline in the tracker 12.4, 2, 50; at the start of batch 7 16.5, 5, 62). All 35 code examples pass. Open follow-ups: vendor pages (Kafka, Firebase, email sender rules, S3 pricing) can change without notice, so check them before the 12-month cadence; the scorer's acronym heuristic still lists Redis and SQL keywords.

- 2026-12-26 — transformers — note, no content change. All six lessons carry `Last reviewed: 2026-10` stamps, but no independent fact-check (research-fact-checker) has run on this track: the 2026-11-15 entry above records "Independent fact-check … not run; review stamps left at 2026-10", and the `SITE_QUALITY_ROADMAP.md` row says "fact-check pending". CONTENT_FRAMEWORK.md section 6 does not allow a stamp without a check. Stamps left unchanged; the track is scheduled for the ML foundations voice rewrite (batches 2 and 3), which ends in an independent fact-check before any stamp is written.

- 2026-12-26 — machine-learning — ML foundations voice rewrite, batch 1 (pilot) done; module in progress. README, `what-machine-learning-is.md` and `data-features-labels-and-leakage.md` rewritten in the human voice (`VOICE-GUIDE.md`) with no podcast quotes; primary sources only. Independent fact-check CLEAN (web ok) after three FIX passes. Stamps: lesson 1 `2026-12 · fast` (it now cites Anthropic list prices, as of 2026-12-26), lesson 2 `2026-12 · medium`; README unstamped; lessons 3-8 and the recap unchanged at 2026-10.
  - Facts fixed: do-nothing plain accuracy 81% (was 82%); lesson 2 leak demo rebuilt on lesson 1's 4,000 customers (test 97.0%, was 97.3% on 6,000; column agreement about 98%); index diagram "4 Generalize" (was "3-4"). Mitchell's definition now cited from his 10-601 lecture slides (4 Sep 2012, "Intro to ML / Decision Trees", slide 2).
  - Added: trained classifier versus LLM call worked example (Haiku 5.5 and Sonnet 5.5 list prices, Batch API discount; invented volumes labelled). Asserts in `lesson1`, `lesson2` and `lesson3` code pin every quoted number.
  - Cut: Kaufman et al. 2012 (ACM page blocked, no author copy), the unsourced "scaling leaks are often small", unsourced most/usually/often generalisations, and process notes in Sources.
  - The table's `last_refreshed` for machine-learning stays at 2026-10, because lessons 3-8 and the recap have not been refreshed yet; set it when the last ML batch stamps.
  - check_module: PASS, avg sentence 12.3, 2% over 30 words, Flesch 71 (before 11.0, 1, 72). Next: ML foundations batch 2 (transformers README and lessons 1-3).

- 2026-12-26 — transformers — ML foundations voice rewrite, batch 2 done; module in progress. README, `the-shape-of-a-transformer.md`, `attention.md` and `the-block.md` rewritten in the human teaching voice (no podcast quotes), with the build config lede and insight and four diagram overrides. Lessons 1-3 now have a real independent fact-check (research-fact-checker, final pass web access ok, CLEAN: yes) and are stamped `Last reviewed: 2026-12 · Volatility: medium`. The README stays unstamped. Lessons 4-6 and the recap still have no independent check; their 2026-10 stamps are unchanged and are not backed by a check (see the note above).
  - Facts fixed: the previous-token head's last row points at position 4 (the second "the"), not "on"; README qualified for hybrids, with DeepSeek-V3 (MLA, MoE in all but the first three layers) and the Qwen3-Next card's own wording, plus a Sources list; GPT-2 counts tied to OpenAI's `src/model.py`, the Hugging Face card (124M) and the paper's Table 2 (117M); active share named by model (DeepSeek-V3 37 of 671B, Qwen3-Next 3 of 80B, derived percentages).
  - Narrowed: Geva et al. to key-value memories (not "stores what a model knows"); Olsson et al. to preliminary, indirect evidence; pre-norm placement sourced to GPT-2 section 2.3 and Xiong et al. 2020. Added Michel et al. 2019 and Wiegreffe and Pinter 2019. "Lost in the Middle" cited as TACL vol. 12, 2024, pp. 157-173.
  - Cut: the attention re-explanation that duplicated `llms/what-is-an-llm` and the explainer (now linked), unsourced most/usually/often generalisations, and reader-facing process notes. Asserts in `lesson1`, `lesson2` and `lesson3` code pin every quoted number.
  - Glossary: `feed-forward-layer` and `layer-normalization` explanations narrowed to match.
  - The table's `last_refreshed` for transformers stays at 2026-11-15 until lessons 4-6 and the recap are checked and stamped.
  - check_module: PASS, avg sentence 14.2, 5% over 30 words, Flesch 66 (before 11.2, 1, 68). Next: ML foundations batch 3 (transformers lessons 4-6 and recap).

- 2026-12-26 — transformers — ML foundations voice rewrite, batch 3 done; module complete. Lessons 4-6 and the recap rewritten in the human teaching voice (no podcast quotes), with two diagram overrides and the tagline aligned to "an ML foundations module". Independent fact-check (research-fact-checker): web access ok, CLEAN: yes, 64 rows all OK. Stamped `Last reviewed: 2026-12`: position-and-the-cost-of-context, generating-text-and-the-kv-cache and recap medium, variants-and-reading-a-model-card fast. With batch 2, every transformers lesson and the recap now carry a stamp backed by an independent check; the README stays unstamped. `last_refreshed` set to 2026-12-26.
  - Facts fixed: lesson 4 order-blindness difference 0.0 (was 4.4 × 10⁻¹⁵, which the code no longer printed); FlashAttention-3 740 TFLOPs/s marked FP16 and dated (v2, 12 July 2024); Qwen3-Next context from its card (262,144 native, 1,010,000 extended); lesson 6 cards now show feed-forward sizes (11,008 and 14,336), and the mixture comparison is reframed as two changes (2 experts, each 1.30 times wider); recap author affiliations from Vaswani's first page; Llama 2 GQA from Meta's model card (70B only; "34B" cut).
  - Added: lesson 6 section on reasoning traces as a cache and cost driver; rotary's "pre-defined parameters" (RoFormer section 3.2.2); Shazeer 2019, Gated DeltaNet and Mixtral Table 1 as sources. Lesson 5 links system-design/genai-and-agent-platforms as the serving home, with matching numbers (16 and 68 requests on 80 GiB).
  - Cut: lesson 5's decode-bandwidth derivation (linked instead), "widely used", "best-known", "well-known", unsourced most/many generalisations, "tiled attention is standard", and every reader-facing "fact-check pending" note. Asserts in lessons 4-6 code pin every quoted number.
  - Landing page and knowledge graph: the transformers card and its `build_graph.py` TRACKS entry moved into the revised group, right after system-design.
  - check_module: PASS, avg sentence 17.4, 10% over 30 words, Flesch 61 (start of the rewrite 11.2, 1, 68).

- 2026-12-26 — machine-learning — ML foundations voice rewrite, batch 4 (lessons 3-6) done; module in progress. `training-loss-and-gradient-descent.md`, `generalization-overfitting-and-bias-variance.md`, `measuring-a-model.md` and `model-families.md` rewritten in the human voice with no podcast quotes; primary sources only; diagrams for lessons 3, 5 and 6 and the matching glossary entries updated. Independent fact-check CLEAN (web ok) after the FIX passes. Stamps: lessons 3 to 6 `2026-12 · medium`, following CONTENT_FRAMEWORK section 6. Lessons 7, 8 and the recap are unchanged at 2026-10.
  - Method fixed: lesson 5 chose its cutoff on the test rows; it now chooses on 4,000 separate validation customers (still 0.19 and $28,590). Every quoted number in lessons 3-6 is pinned by an exact assert.
  - Cut or narrowed: unsourced superlatives and most/usually claims, the Goodfellow book entries, the TabPFN Nature paper claims (the checker could not open the hosts; replaced by the developers' TabPFN-2.5 report, arXiv:2511.08667, labelled as a vendor claim), and two glossary random-forest claims.
  - The table's `last_refreshed` for machine-learning stays at 2026-10 until the last ML batch stamps.

- 2026-12-26 — machine-learning — ML foundations voice rewrite, batch 5 (lessons 7, 8 and recap) done; module complete. `ml-in-production.md`, `learning-and-doing-ml-with-claude-code.md` and `recap.md` rewritten in the human voice with no podcast quotes; primary sources only; two diagrams and the matching glossary entries updated. Independent fact-checks: every flagged row was fixed or cut and re-checked; final results CLEAN (web ok). Stamps: lesson 7 and the recap `2026-12 · medium`, lesson 8 `2026-12 · fast`, following CONTENT_FRAMEWORK section 6. With batches 1 and 4, all eight lessons and the recap are stamped 2026-12; the README stays unstamped.
  - Cut: the Zillow and Amazon war stories and the direct Nature citation on Google Flu Trends (sources not openable or not opened), the Gama concept-drift survey (the checker could not open any host), and unsourced claims about where ML costs sit, silent failures and Claude Code habits. PSI marks 0.10 and 0.25 are now labelled the lesson's own rule of thumb.
  - Updated to current Claude Code docs (as of 2026-12-26): plan mode, permission modes and starting mode, deny rules, sandboxing, headless runs and output styles. Every number quoted from lesson 7 and 8 code is pinned by an exact assert.
  - Landing page and knowledge graph: the machine-learning card and its `build_graph.py` TRACKS entry moved to right after transformers.
  - check_module: PASS, avg sentence 16.8, 6% over 30 words, Flesch 66.

- 2026-12-26 — tensors — ML foundations voice rewrite, batch 6 done; module complete. README, all five lessons and the recap rewritten in the human voice with no podcast quotes; primary sources only; code asserts pin the quoted numbers; four diagrams and the tensor glossary entries updated; tagline aligned to "an ML foundations module". Independent fact-checks: every flagged row was fixed or narrowed and re-checked; final results CLEAN (web ok). Stamps: all five lessons and the recap `2026-12 · medium`, following CONTENT_FRAMEWORK section 6; the README stays unstamped.
  - Changed: the matrix-multiplication example now uses float16, so it can be compared with NVIDIA's V100 ratio; memory is in GiB (the invented 80 GiB device fits a batch of 130); stride-0 broadcasting is described as something a real library can do, not something the module's code does; the float32 master copy is no longer described as always required.
  - Cut: unsourced superlatives and frequency claims, and the Rumelhart (Nature) and Goodfellow citations (not opened).
  - Landing page and knowledge graph: the tensors card and its `build_graph.py` TRACKS entry moved to right after machine-learning. README.md track row narrowed.
  - check_module: PASS, avg sentence 15.2, 4% over 30 words, Flesch 64 (before 10.9, 2, 70).

- 2026-12-26 — cnns — ML foundations voice rewrite, batch 7 done; module in progress. README and lessons 1 to 4 rewritten in the human voice with no podcast quotes; primary sources only; code asserts pin the computed numbers (new `lesson1_framing.py` and `lesson4_transfer.py`); module map subtitle, build tagline and glossary entries updated. Independent fact-checks: every flagged row was fixed or cut and re-checked; final results CLEAN (web ok). Stamps: lessons 1 to 4 `2026-12 · medium`, following CONTENT_FRAMEWORK section 6 (its only cnns exception is vision-foundation-models, fast); README unstamped. Lessons 5 to 7 and the recap are to follow and keep their 2026-10 stamps.
  - The table's `last_refreshed` for cnns stays at 2026-10-11 until the last CNN batch stamps. No card move.

- 2026-12-26 — cnns — ML foundations voice rewrite, batch 8 done; module complete. `cnns-vs-vision-transformers.md`, `vision-foundation-models.md`, `shipping-vision-in-production.md` and `recap.md` rewritten in the human voice with no podcast quotes; primary sources only; code asserts pin the lesson 5 numbers; three diagrams and the matching glossary entries updated (new `visual-token` term); `GLOSSARY.md` regenerated. Independent fact-check: every flagged row was fixed and re-checked; final results CLEAN (web ok). Stamps: lesson 5, lesson 7 and the recap `2026-12 · medium`, lesson 6 `2026-12 · fast`, following CONTENT_FRAMEWORK section 6. With batch 7, all seven lessons and the recap are stamped 2026-12; the README stays unstamped.
  - Added: a section on sending images to a multimodal LLM (Anthropic vision docs, read 2026-12-26), SAM 3.1, and the CC-BY-NC licence of the SWAG weights behind the 85.3% ViT row. Fixed: the lesson 6 example now trains its probe on photos separate from the test set.
  - Landing page and knowledge graph: the cnns card and its `build_graph.py` TRACKS entry moved to right after tensors.
  - check_module: PASS, avg sentence 16.7, 5% over 30 words, Flesch 61.

- 2026-12-28 — access-control — voice rewrite, batch 9 done; module in progress. README and lessons 1, 3, 4 and 5 rewritten in the human voice with no podcast quotes; primary sources only. Fixed: the RBAC "four levels" and ABAC attribute claims, the ABAC sketch's rule order, and Cedar and Rego drafts that allowed a user with no `suspended` field. New code in `access-control/code/`, including `test_examples.py`. Lesson 3 and 4 local Keycloak run results replaced by what the 26.8.4 documentation says. Independent fact-check: every flagged row was fixed and re-checked; final result CLEAN (web ok). Stamps: lessons 1, 3, 4 and 5 `2026-12 · medium`, following CONTENT_FRAMEWORK section 6; README unstamped.
  - Lessons 2, 6, 7, 8 and the recap are to follow and keep their 2026-10 stamps (the recap had one consistency edit). The table's `last_refreshed` stays at 2026-10-01 until the last batch stamps. No card move.
  - check_module: PASS, avg sentence 13.3, 3% over 30 words, Flesch 59.
- 2026-12-28 — access-control — voice rewrite, batch 10 done; module complete. Lessons 2, 6, 7, 8 and the recap rewritten in the human voice with no podcast quotes; primary sources only. Keycloak results moved from a one-off 26.7.5 run to `access-control/code/keycloak_checks.py`, which asserts them against 26.8.4 and prints SKIP without a server; MCP cited at revision 2026-07-28; token exchange delegation noted as preview; the OCC and Capital One claims narrowed to their sources; Consensus added to the lesson 7 diagram. Independent fact-check: every flagged row was fixed and re-checked; final results CLEAN (web ok). Stamps: lesson 2 and the recap `2026-12 · medium`, lessons 6, 7 and 8 `2026-12 · fast`, following CONTENT_FRAMEWORK section 6. With batch 9, all eight lessons and the recap are stamped 2026-12; the README stays unstamped. Card and graph entry moved to follow cnns.
