# AI technical courses: gap report and plan

*Prepared 2026-12-09. Plan only. Nothing in the AI courses has been changed, and nothing will be until you approve.*

About the sources: Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.

## 1. Summary for the owner

You found the courses dull, dry and machine-sounding. The four PM tracks have since been rewritten in a human teaching voice with quotes from The Growth Podcast, and all four are merged. You then asked for a content gap analysis of the AI technical courses against the same transcripts, and a plan. This is that plan, merged from three research passes whose numbers I re-checked.

The main finding is that the show is PM and builder talk. It helps a lot with evals, context engineering, cost and pricing, skills, and the agent-or-workflow choice. It offers almost nothing on the technical core: no episode mentions KV cache, quantization, speculative decoding or prefill, and retrieval quality, knowledge graphs, A2A, system design and API reliability get a word or two at most. So "transcript-driven rewrite" and "voice-only rewrite" are two different jobs. The first adds real practitioner views. The second only changes the prose, and its sources have to be vendor docs and papers.

The numbers, re-measured today:

- **0 of 170** lessons in the AI technical tracks are voice-rewritten (147 in 23 flat tracks, 23 in `content/`). The phased tracks add 97 more, also not rewritten.
- `check_module.py`: **1 FAIL** (api-integrations), **9 WARN**, 13 PASS among the 23 flat tracks. The 7 `content/` modules score 2 FAIL (both caused by a missing heading) and 5 WARN.
- **75 lessons have no review stamp** (52 flat, 23 in `content/`). None of the existing stamps is overdue yet, but 22 lessons stamped `fast` in 2026-10 fall due in January 2027.
- The daily refresh job has logged nothing since 2026-11-25. Seven tier-2 tracks are past their 30-day cadence, and five tracks are missing from its table.

The plan in five lines:

1. A cheap first step: fix a handful of stale or rule-breaking lines, repair the refresh table and fix two headings. One small fact-check.
2. Strong support: rewrite evaluation-and-observability and context-engineering from the transcripts.
3. Partial support: llms, cost-optimization, agentic-ai, then api-integrations with tool-calling as one pass.
4. Add sections to four passing tracks: ai-assisted-development, agentic-workflows, ai-agents and prompt-engineering.
5. Everything else gets no transcript work. A voice pass from primary sources is your call (section 7).

## 2. What the transcripts can and cannot support

The corpus has 166 episodes (2024-08-19 to 2026-11-24, about 2.3 million words). The research passes grouped them by title and keyword counts, then read the turns around the hits. Support below means "a practitioner view worth quoting or a topic we lack". It never means "a fact we can print".

| Track group | Support | Episodes that matter (guest, date) |
|---|---|---|
| Evals: evaluation-and-observability, content/04 | **Strong** | Hamel Husain and Shreya Shankar, 2025-07-11; Ankur Goyal (Braintrust), 2026-03-20 (labels inferred); Daniel McKinnon, 2026-07-28 |
| Context: context-engineering, parts of memory-and-context | **Strong** | Teresa Torres, 2025-08-12 (inferred); Hannah Stulberg, 2026-04-07; Frank Lee, 2026-02-25; Tyler Folkman, 2026-09-04 |
| Skills, subagents, shared context repos (sections in agentic-ai, context-engineering) | **Strong for practice, weak for facts** | Carl Vellotti, 2026-01-12 and 2026-03-30 (the second inferred); James McAulay, 2026-10-20; Jiaona Zhang, 2026-06-24; Together AI team, 2026-09-14 |
| Cost and pricing: cost-optimization | **Partial** | Zach Lloyd (Warp), 2025-09-27; Charles Zedlewski (Together AI), 2026-09-14; Todd Olson, 2025-12-03 (inferred) |
| Agent or workflow: agentic-workflows, ai-agents | **Partial** | Jan Oberhauser (n8n), 2026-10-05; Flo Crivello, 2025-08-18; Pawel Huryn, 2026-01-06; Mahesh Yadav, 2026-04-20 |
| AI-assisted development | **Partial**, one good episode | Shuhao Zhang, 2026-11-20 |
| llms, prompt-engineering | **Partial**, a few lines | Jyothi Nookula, 2026-07-13 and 2026-03-23; Husain, 2025-07-11; Pawel Huryn, 2026-01-06 |
| MCP and tool permissions: api-integrations (MCP lesson), tool-calling | **Thin** | Bryan Helmig, 2025-04-01 (mixed labels); Mike Bal, 2026-02-03 |
| Security: ai-security-and-guardrails, access-control | **Thin** | Jake Brill (OpenAI), 2025-08-24; Jack Hirsch (Okta), 2025-09-22 |
| Inference internals, transformers, tensors, CNNs, machine learning, fine-tuning mechanics | **None** | Zero hits for the core terms |
| RAG internals, knowledge graphs, A2A, GraphRAG | **None** | GraphRAG 4 hits, rerank/BM25 1, A2A 0 |
| system-design, API reliability, data pipelines, CI, privacy law | **None** | The one "governance" episode (Eric Ries, 2026-07-20) is about corporate boards |
| harness-engineering, flowable | **None** | BPMN, Temporal and Flowable have no relevant hits |

Data-quality caveats:

- **Bad or swapped speaker labels.** Eleven episodes are unusable for quotes, and in three "usable" ones some turns sit under the wrong name (Armand Ruiz, Hamza Farooq, and a sponsor read in Bryan Helmig). The full list is in the appendix.
- **Inferred labels.** Torres, Goyal, Fisk, Olson, Shukla (2026-02-19) and Vellotti #3 have machine-inferred labels. A quote from them needs a check against the audio.
- **Machine text.** Shuhao Zhang's line comes out as "Common reviewer" in the body turn (probably "human reviewer"). Nookula's turns have no capitals or punctuation.
- **Quotes only after `check_quotes.py`.** Every quote in section 6 passed it today. Some passes depend on the timestamp: two lines pass only at their intro-teaser time.
- **Model names date.** Folkman names "Opus 5 or Fable 5" as the better models. Our lessons are on Opus 5.5 and Fable 5.2.

## 3. Track-by-track status

Metrics are from `python3 scripts/check_module.py <track>`, run 2026-12-09. WX and UTH count lessons missing a worked example and an Under the hood section. "Last refresh" is from [MODULE_REFRESH_LOG.md](MODULE_REFRESH_LOG.md). No lesson in any track listed here is voice-rewritten (voice marker grep: 0 hits outside the four PM tracks).

| Track | Lessons | Verdict (avg / >30w / Flesch) | WX / UTH | Stamps | Last refresh | Transcripts | Overlap |
|---|---|---|---|---|---|---|---|
| [llms](llms/README.md) | 7 | WARN (19.9 / 18% / 55) | 6 / 6 | 1 of 7 (2026-10 fast) | 2026-11-24 | partial | content/06, generative-ai |
| [generative-ai](generative-ai/README.md) | 6 | WARN (19.6 / 16% / 58) | 6 / 6 | 0 | 2026-11-02, overdue | none | llms, fine-tuning |
| [prompt-engineering](prompt-engineering/README.md) | 10 | WARN (13.4 / 3% / 67) | 8 / 10 | 0 | 2026-11-09, due | partial | context-engineering |
| [cost-optimization](cost-optimization/README.md) | 2 | WARN (20.6 / 19% / 53) | 0 / 2 | 0 | 2026-10-29, overdue | partial | content/04 cost-attribution, technical-product-sense economics |
| [fine-tuning](fine-tuning/README.md) | 6 | PASS (11.7 / 2% / 66) | 0 / 0 | 6 (2026-10 fast) | 2026-11-14 | none | llms decision lesson |
| [transformers](transformers/README.md) | 6 | PASS (11.2 / 1% / 68) | 0 / 0 | 6 (2026-10) | 2026-11-15 | none | content/01 |
| [tensors](tensors/README.md) | 5 | PASS (10.9 / 2% / 70) | 0 / 0 | 5 (2026-10 medium) | not in table | none | none |
| [cnns](cnns/README.md) | 7 | PASS (13.0 / 4% / 63) | 0 / 0 | 7 (2026-10) | 2026-10-11 | none | none |
| [machine-learning](machine-learning/README.md) | 8 | PASS (11.0 / 1% / 72) | 0 / 0 | 8 (2026-10) | not in table | none | technical-product-sense |
| [agentic-ai](agentic-ai/README.md) | 8 | WARN (14.9 / 5% / 53) | 8 / 8 | 0 | 2026-11-23 | partial | ai-agents, harness-engineering |
| [ai-agents](ai-agents/README.md) | 5 | PASS (11.8 / 2% / 69) | 0 / 0 | 5 (2026-10 fast) | 2026-10-30, overdue | partial | agentic-ai |
| [agentic-workflows](agentic-workflows/README.md) | 3 | PASS (12.1 / 2% / 65) | 0 / 0 | 3 (2026-11 fast) | 2026-11-08, overdue | partial | flowable |
| [tool-calling](tool-calling/README.md) | 3 | WARN (20.7 / 16% / 53) | 3 / 3 | 0 | 2026-10-31, overdue | thin | api-integrations MCP |
| [context-engineering](context-engineering/README.md) | 7 | WARN (19.5 / 13% / 55) | 6 / 7 | 0 | not in table | strong | content/00, memory-and-context |
| [memory-and-context](memory-and-context/README.md) | 5 | PASS (10.8 / 1% / 63) | 0 / 0 | 5 (2026-11 fast) | 2026-11-03, overdue | partial | context-engineering |
| [rag-vector-databases](rag-vector-databases/README.md) | 10 | PASS (12.2 / 2% / 66) | 0 / 0 | 10 (2026-11) | 2026-11-11 | none | content/03 |
| [knowledge-graphs](knowledge-graphs/README.md) | 8 | WARN (15.6 / 6% / 51) | 7 / 8 | 0 | 2026-11-16 | none | rag GraphRAG lesson |
| [api-integrations](api-integrations/README.md) | 6 | **FAIL** (21.8 / 22% / 51) | 6 / 6 | 0 | 2026-11-01, overdue | thin (MCP only) | tool-calling, system-design |
| [evaluation-and-observability](evaluation-and-observability/README.md) | 2 | WARN (20.6 / 15% / 55) | 2 / 2 | 0 | 2026-11-25 | strong | content/04, building-ai-native-products |
| [ai-security-and-guardrails](ai-security-and-guardrails/README.md) | 3 | PASS (11.9 / 2% / 62) | 0 / 0 | 3 (2026-10 fast) | 2026-11-22 | thin | agentic-ai safety, content/05 |
| [ai-assisted-development](ai-assisted-development/README.md) | 6 | PASS (12.0 / 2% / 69) | 0 / 0 | 6 (2026-11 fast) | 2026-11-13 | partial | harness-engineering |
| [system-design](system-design/README.md) | 16 | PASS (12.2 / 2% / 53) | 0 / 0 | 16 (2026-10) | 2026-10-19 | none | technical-product-sense |
| [access-control](access-control/README.md) | 8 | PASS (11.5 / 3% / 60) | 0 / 0 | 8 (2026-10) | not in table | thin | tool-calling permissions |
| content/00 to 06 | 23 | 2 FAIL, 5 WARN (see below) | 23 / 23 | 0 | 2026-11-18 | none except 04 | many spokes |
| harness-engineering, flowable | 41, 56 | not scored (phased) | n/a | harness 2026-10 fast | 2026-09-20, due 2026-12-19 | none | ai-assisted-development |

`content/` scores per folder (`check_module.py content/04-evals-observability`). Readability passes in all seven. The verdicts: 00 WARN, 01 FAIL, 02 WARN, 03 WARN, 04 WARN, 05 WARN (Flesch 49), 06 FAIL. Both FAILs come from a "failure modes" heading the scorer looks for and cannot find. In [quantization-formats.md](content/01-inference-internals/quantization-formats.md) the section is called "When quantization *hurts*". In [production-failure-modes.md](content/06-strategy-tradeoffs/production-failure-modes.md) the whole lesson is failure modes. Renaming a heading in each fixes it.

Adjacent tracks (outside the AI technical scope): explainers 16 lessons, PASS; learning-paths 5, PASS, 4 of 5 stamped (`visual-paths.md` has none); first-principles 6, WARN, no stamps; business-acumen 15, WARN only for 292 unsourced numeric paragraphs, which follow your decision to remove Sources.

## 4. Gap register

The verdicts are COVERED, THIN, MISSING, STALE and TENSION. Every "view" is a guest claim. It needs a primary source before it becomes a fact in a lesson. "TS" marks time-sensitive rows (vendor, model or price facts). Effort is S, M or L.

### evaluation-and-observability and content/04

| Topic | Our coverage | Verdict | Evidence | View to verify | TS | Proposed action | Effort |
|---|---|---|---|---|---|---|---|
| Who decides pass or fail (one domain expert) | not stated; [building-the-eval-stack](evaluation-and-observability/building-the-eval-stack-in-the-right-order.md) line 112 says "grades yourself" | MISSING | Husain, around 01:07:38 and 00:25:41 | His heuristic, label as his view | no | Short section on eval ownership | S |
| Judge error rate, agreement, correcting a judge's score | eval-stack line 112 and content/04 cover validation only | THIN | Husain and Shankar, around 01:08:29 to 01:10:37 | Needs Shankar's paper "Who Validates the Validators" (arXiv) as primary | no | Short section with an invented worked example whose arithmetic computes | M |
| Generic off-the-shelf metrics | partly in the eval stack | THIN | Husain, around 17:07 | View | no | One sentence plus quote | S |
| Vibe checks as the first eval, a real disagreement | [why-eval-investment](evaluation-and-observability/why-eval-investment-is-the-job.md) | THIN | Goyal, around 02:10, against Husain and Shankar | Goyal sells an eval platform | mild | Show it as a disagreement | S |
| Online scorers feeding the golden set | eval-stack line 68; content/04 observability | THIN here, **COVERED in [from-pixels-to-evals](building-ai-native-products/from-pixels-to-evals.md)** | Goyal, around 45:27 to 48:41 | Vendor practice | mild | Link to the PM lesson. Do not re-teach it | S |
| Stop rule for error analysis (saturation) | **COVERED in [hill-climbing-in-practice](building-ai-native-products/hill-climbing-in-practice.md)**, lines 61 to 66, with the same Shankar quote | COVERED elsewhere | Shankar, around 01:00:42 | none | no | Link only. Research area C marked this THIN with no overlap, which is wrong | S |
| Explainer: one error-analysis pass | [one-eval-regression-traced](explainers/one-eval-regression-traced.md) covers a later step | THIN | Husain and Shankar | Invented example | no | Optional new explainer (passes the overlap gate as the earlier step) | M |

COVERED, no action: error analysis and reading traces first, binary pass/fail (lines 89 to 91), judge validation basics, pass@k and pass^k (line 72), saturated suites, agentic trajectory scoring, observability basics, cost attribution.

### context-engineering, memory-and-context

| Topic | Our coverage | Verdict | Evidence | View to verify | TS | Proposed action | Effort |
|---|---|---|---|---|---|---|---|
| A repo as the team's memory (lean root file, nested files load on demand, one owner per area) | [context-governance-at-scale](context-engineering/context-governance-at-scale.md); memory-and-context org memory | THIN | Stulberg, around 05:58 to 07:34; Jiaona Zhang, 2026-06-24; Together AI, around 08:57 | Claude Code docs on memory file loading | yes | New section in context-governance-at-scale, pointer from memory-and-context. Keep context-file mechanics in ai-assisted-development | M |
| "Thinking room", the space left for reasoning | absent as a phrase | THIN | Stulberg, around 07:34 | Her framing | no | Quote plus one sentence in what-is-context-engineering | S |
| Compaction is lasting work, or windows will grow (a disagreement) | agentic-ai [context-and-memory](agentic-ai/context-and-memory.md) lines 83 and 104 | TENSION | Frank Lee, around 08:13 | A forecast. Any "windows are growing" claim needs a dated vendor source | yes | Show the disagreement, keep our position | S |

COVERED: compaction mechanics, context rot (Chroma study at agentic-ai context-and-memory line 62, to re-verify), memory types. Also COVERED, quote only: the prompt cannot be refined once live and the right context at the right time ([why-prompt-engineering-doesnt-scale](context-engineering/why-prompt-engineering-doesnt-scale.md); Torres, around 00:45 and 40:05).

### agentic-ai, ai-agents, agentic-workflows

| Topic | Our coverage | Verdict | Evidence | View to verify | TS | Proposed action | Effort |
|---|---|---|---|---|---|---|---|
| Skills as a team asset | [tools-and-function-calling](agentic-ai/tools-and-function-calling.md) lines 79 to 84, one paragraph; harness 08/03 | THIN | Vellotti, 2026-01-12; Jiaona Zhang; Folkman; McAulay, around 40:00 | Skills spec (Anthropic docs, agentskills.io); "December 2025" date | yes | Section with an invented example, link to harness 08/03 | M |
| Agents that drive a browser | same lesson line 91, one sentence | THIN | Naman Pandey, 2026-01-29 | Primary sources for any browser-agent fact; do not use the host's privacy finding | high | Short sourced section; link injection risk to ai-security | M |
| Hooks as hard guardrails | harness 06/02, rag lesson; not in agentic-ai safety | THIN | Vellotti, around 50:50 to 53:21 | Claude Code docs (already cited in rag) | yes | One cross-reference paragraph | S |
| Loop after launch; skills that regress on a model change | [running-an-agent-in-production](ai-agents/running-an-agent-in-production.md) line 133 | THIN | Folkman, around 07:52 to 09:39 | His view; model names date | yes | Short section with an invented example | S |
| Where you build it: no-code builder, code framework, agent | [choosing-a-workflow-pattern](agentic-workflows/choosing-a-workflow-pattern.md); no n8n | THIN | Oberhauser, around 13:32 to 25:29; Crivello, around 20:13; Huryn; Yadav | All vendor positioning, no rankings | high | Short section that shows the disagreement | M |
| Autonomy ladder with a real product | ai-agents autonomy lesson | THIN | Pawel Huryn, 2026-05-14 | Anthropic product docs | high | One sourced example, only if the fact-check budget allows | S |

COVERED, no action: subagents and parallel reviewers, multi-agent topologies and A2A, audit trail per run, memory types, model plus tools plus orchestration as the definition of an agent.

### api-integrations, tool-calling

| Topic | Our coverage | Verdict | Evidence | View to verify | TS | Proposed action | Effort |
|---|---|---|---|---|---|---|---|
| Readability (the only FAIL) | [integrating-into-existing-systems](api-integrations/integrating-into-existing-systems.md) avg 26.4, 35% long | FAIL | n/a | n/a | n/a | Voice rewrite, worked examples, Test yourself, depth map | L |

COVERED, check facts: MCP governance and adoption in [mcp-and-standard-connectors](api-integrations/mcp-and-standard-connectors.md) lines 86 to 99 (9 Dec 2025 foundation move, ">10,000 servers", spec 2026-07-28; Helmig, around 03:06); ask before write in the tool-calling [permissions lesson](tool-calling/permissions-blast-radius-and-the-trust-boundary.md) (Mike Bal, around 27:08); tool-definition cost in [tool-contracts-and-reliability](tool-calling/tool-contracts-and-reliability.md) line 59 (the 55,000-token example; llms should link here, not repeat it); retries, rate limits, webhooks and structured output, with no transcript support.

### llms, prompt-engineering, cost-optimization, generative-ai, fine-tuning

| Topic | Our coverage | Verdict | Evidence | View to verify | TS | Proposed action | Effort |
|---|---|---|---|---|---|---|---|
| Why flat-rate plans break when cost scales with use | [finops lesson](cost-optimization/finops-budgets-forecasting-and-the-cost-review.md) has cost per outcome only | THIN | Lloyd, around 20:49 to 28:03; Olson, around 32:08 | Lloyd's "10x or 100x" and Olson's "sub-15%" margin are unsourced; do not import | yes | One section, labelled judgment, invented worked example | M |
| Small tuned models as a margin answer | scattered | THIN | Olson; Shukla (inferred) | Unproven view | yes | At most a labelled paragraph in finops | S |
| Meta-prompting and learning prompts from labels | [prompts-in-production](prompt-engineering/prompts-in-production.md) has GEPA | THIN | Fisk (inferred); Aman Khan, around 01:01:00 | Anthropic prompt-generator docs, vendor posts | medium | Short section | M |
| Do deterministic steps in code, not the model | [prompt-chaining-and-workflows](prompt-engineering/prompt-chaining-and-workflows.md) | THIN | Huryn, 2026-01-06, around 00:20 to 00:30 | Practitioner view | low | Invented worked-example paragraph | S |
| Fine-tune vs RAG vs prompt, taught five times | llms, generative-ai build-buy, fine-tuning, content/06, rag-vs-long-context | over-covered | Khan; Huryn | n/a | low | Fold [build-buy-or-fine-tune](generative-ai/build-buy-or-fine-tune.md) into links when generative-ai is rewritten | S |

COVERED, quote optional: benchmarks vs your own evals in [choosing-a-model](llms/choosing-a-model.md) (Husain, around 42:51); model tiers in daily use (Nookula, around 07:14, her habit, not a rule); labeler taste in [preference-tuning](fine-tuning/preference-tuning-and-reward-hacking.md) (Husain, around 45:30; research area A said "near the end").

COVERED and silent in the transcripts: inference internals, quantization, speculative decoding, structured outputs, reasoning effort, context window and context rot, hallucination, scaling, tensors, CNNs and machine-learning basics.

### ai-assisted-development, ai-security-and-guardrails, access-control

| Topic | Our coverage | Verdict | Evidence | View to verify | TS | Proposed action | Effort |
|---|---|---|---|---|---|---|---|
| Human review is the bottleneck; risk-tiered auto-merge | [verification-is-the-product](ai-assisted-development/verification-is-the-product.md) lines 52 to 58 | THIN | Zhang, around 00:03 and 09:55 to 11:10 | One company's practice; a policy judgment | yes | "Review at scale" subsection with invented risk-tier arithmetic | M |
| Bypass mode used as a default by practitioners | [control-permissions-modes-and-hooks](ai-assisted-development/control-permissions-modes-and-hooks.md) lines 23, 76, 114 | TENSION | Host, Vellotti episode 2026-01-12, around 00:11:44 (not quote-checked) | Practice, not evidence of safety | yes | Counterpoint; our rule stays (section 5) | S |
| Sandbox first, agents given traces and logs | [running-at-scale](ai-assisted-development/running-at-scale.md) | THIN | Zhang, around 15:04 and 28:06 | Single company | yes | One paragraph | S |

COVERED: red-teaming as a loop in the [red-teaming lesson](ai-security-and-guardrails/red-teaming-and-proving-your-defenses.md) (Brill, around 07:22, one quote possible); agents as unmanaged identities in [access-control-for-ai-agents](access-control/access-control-for-ai-agents.md) (Hirsch, around 07:17, already quoted in [security-and-privacy](technical-product-sense/security-and-privacy.md), so do not reuse).

COVERED and silent in the transcripts: prompt injection, privacy and GDPR, EU AI Act, system design for AI, data pipelines and CI (missing in both, so do not add).

## 5. Contradictions, stale and rule-breaking content

These need fixing whatever you decide about the voice work. Line numbers were checked today.

1. **Editor's note leaked into a lesson, resting on an unopened source.** [finops-budgets-forecasting-and-the-cost-review.md](cost-optimization/finops-budgets-forecasting-and-the-cost-review.md) lines 109 to 111 say "Gartner's March 2026 forecast puts agentic tasks at 5 to 30 times the tokens of a chatbot exchange. (Source: search result only, not opened.)" Under the PM-rewrite rule a claim that rests only on a secondary source is cut. Cut the sentence. The paragraph's point (price per token falls while the bill rises) stands without it.
2. **Stale price that contradicts another lesson. (Resolved in Phase 0; the cost page now says Fable 5.2 at $8 and $40.)** [the-cost-stack-and-the-build-vs-buy-breakeven.md](cost-optimization/the-cost-stack-and-the-build-vs-buy-breakeven.md) line 128 says "Fable 5.1 lists at $10 and $50". [choosing-a-model.md](llms/choosing-a-model.md) line 96 has Fable 5.2 at $8/$40, and the llms refresh on 2026-11-24 flagged this cross-module copy. None of the three research passes caught it. Research area A called the cost price table "correct per the refresh log".
3. **Stale "newest model" lines.** [few-shot-cot-self-consistency.md](prompt-engineering/few-shot-cot-self-consistency.md) line 138 calls "Opus 5.5 and Fable 5.1" the newest models, and [prompts-in-production.md](prompt-engineering/prompts-in-production.md) line 124 describes Fable 5.1's behaviour. Re-check both against current Anthropic docs.
4. **Two READMEs both claim to be the most covered topic.** [cost-optimization/README.md](cost-optimization/README.md) line 12 and [evaluation-and-observability/README.md](evaluation-and-observability/README.md) line 14 each say theirs is "the most exhaustively covered topic in the curriculum". They cannot both be true. Rewrite each as a plain scope note.
5. **Unsourced superlative and dated framing.** [model-routing.md](content/02-reliable-outputs/model-routing.md) lines 63 to 68 call GPT-5 "the biggest product in the industry" and present its router as the current default. It needs a source and an "as of", or softer wording.
6. **The bypass-permissions tension.** Our rule, in [control-permissions-modes-and-hooks.md](ai-assisted-development/control-permissions-modes-and-hooks.md) lines 23, 76 and 114, is that bypass mode belongs in an isolated container with no secrets. On the show, the host says he almost always runs Claude with permission checks skipped (Vellotti episode, around 00:11:44), and the Codex guide says the same, but its labels are wrong. This is a difference in risk appetite, not a factual error. Keep the rule, and show the disagreement with our reason. The host line was not quote-checked, so describe it rather than quote it.
7. **"Not opened" notes in Sources lists.** [planning-reasoning-and-reliability-across-a-run.md](ai-agents/planning-reasoning-and-reliability-across-a-run.md) line 232 (METR four-to-five-month figure) and [retrieval-as-memory.md](memory-and-context/retrieval-as-memory.md) line 197 (Mem0 and Zep scores) admit their claims rest on unopened pages. Earlier passes allowed that label; the PM rule since then says cut. Cut or source them at the next pass.
8. **Missing stamps while the log says "refreshed".** The nine unstamped tracks in section 3, six llms lessons and all of `content/` count as unreviewed under section 6 of [CONTENT_FRAMEWORK.md](CONTENT_FRAMEWORK.md). A stamp needs a clean independent fact-check first, so adding lines does not fix this.
9. **Refresh rotation stalled and incomplete.** The last rotation entry is 2026-11-25. Generative-ai, api-integrations, memory-and-context, tool-calling, ai-agents, agentic-workflows and cost-optimization are past their 30-day cadence, and prompt-engineering is due today. context-engineering, machine-learning, tensors, access-control and learning-paths are not in the table at all, so the job never picks them.
10. **Volatility stamps that section 6 does not record.** [learning-and-doing-ml-with-claude-code](machine-learning/learning-and-doing-ml-with-claude-code.md) is fast in a medium track. [genai-and-agent-platforms](system-design/genai-and-agent-platforms.md) is fast and [ml-system-design](system-design/ml-system-design.md) is medium in a stable track. Three access-control lessons are stable and [access-control-for-ai-agents](access-control/access-control-for-ai-agents.md) is fast, while section 6 names only the Keycloak lessons as exceptions. Either record these or change the stamps at the next review.
11. **Two structural FAILs in `content/`** (section 3): rename a heading in each.

No guest flatly contradicts a fact in our lessons. The real disagreements (compaction or bigger windows, agent or workflow, vibe checks, bypass mode) are worth teaching as disagreements.

## 6. Plan of action

Calibration from the PM programme: the four modules took 8, 7, 4 and 5 blind fact-check passes and used 23, 21, 28 and 31 quotes. The first module needed the most passes. Most rows that blocked a pass were UNSUPPORTED claims, not WRONG ones. The technical tracks carry more vendor facts (prices, model names, spec dates), so I expect the first technical module to need about 6 passes and later ones 3 to 5. A track with dense vendor facts will sit at the top of that range.

Every pass below follows [VOICE-GUIDE.md](VOICE-GUIDE.md) and section 2b of [CONTENT_FRAMEWORK.md](CONTENT_FRAMEWORK.md). Each runs the PLAN, BUILD, fact-check, FIX and STAMP loop, so you approve a gap table before any edit. All quotes listed passed `check_quotes.py` today, and none is already used in the four PM tracks.

### Phase 0: cheap first step (no voice work)

- **Scope:** items 1 to 5 and 11 in section 5. Add context-engineering, machine-learning, tensors, access-control and learning-paths to the refresh table. Record or correct the volatility exceptions in item 10.
- **Shape:** fixes only. About eight lines of lesson text, two headings, a log table edit.
- **Facts to check:** the Fable 5.2 price, the "newest model" lines, GPT-5 routing wording.
- **Fact-check rounds:** 1, maybe 2.
- **Stamps:** none from this step, because no whole lesson is checked.
- **Risk:** low. **Depends on:** nothing.

### Phase 1: strong transcript support

**1. evaluation-and-observability (2 lessons, README, recap).**
- **Shape:** voice rewrite plus two new sections: who decides, and how good is your judge. Add Test yourself, a Where the depth lives map, worked examples and stamps. Link out for the stop rule and online evals, which the PM track teaches. `content/04` stays the engineering spoke: stamps and readability only, no restructure.
- **Guests:** Husain and Shankar (2025-07-11), Goyal (2026-03-20, inferred labels), McKinnon (2026-07-28).
- **Candidate quotes:**
  - "so binary judgments force you to kind of make a pass fail decision" (Hamel Husain, *The PM's Role in AI Evals: Step-by-Step*, around 09:00)
  - "You need to have a benevolent dictator in most situations." (Husain, same episode, around 01:07:38)
  - "do not reach for generic metrics" (Husain, same episode, around 17:07)
  - "I actually think vibe checks are a form of eval" (Ankur Goyal, *Evals are the new PRD...*, around 02:10)
  - "models have generally saturated QA" (Daniel McKinnon, *How to Build Frontier-Lab Quality Evals...*, around 08:33)
- **Facts to check:** Shankar's judge-validation paper, the judge-correction method, the existing nine unsourced numeric paragraphs, the Hamel FAQ figures.
- **Rounds:** about 6 (first technical module). **Effort:** M.
- **Risks:** the judge-correction arithmetic is easy to get wrong. Goyal is a vendor. Hamel and Shreya's course is their product, so teach the ideas in our own words. Husain's "80% ... praying" line passed the check, but it is an estimate, so leave it out or label it his.
- **Depends on:** your decision on folding (section 7, question 3).

**2. context-engineering (7 lessons).**
- **Shape:** voice rewrite plus one new section ("A repo as the team's memory") and a disagreement note on compaction. Add worked examples, Test yourself, the map and stamps.
- **Guests:** Torres, Stulberg, Frank Lee, Folkman, Zedlewski.
- **Candidate quotes:**
  - "how do I give it the right context at the right time?" (Teresa Torres, *Teresa Torres' Step-by-Step Guide to AI Product Discovery*, around 40:05)
  - "thinking room is basically the difference between how much information you have in the conversation and how big the context window is." (Hannah Stulberg, *How to build a Team OS in Claude Code...*, around 07:34)
  - "You can worry about like context management now." (Frank Lee, *Claude Code + Analytics = Vibe PMing*, around 08:13)
  - "We're all going to live in a multi-model, multi-harness world." (Charles Zedlewski, *Inside the AI Stack of an $8.3B AI Company's Product Team | Together AI*, around 00:57)
- **Facts to check:** memory-file loading behaviour, the Chroma study, compaction status.
- **Rounds:** 4 to 5. **Effort:** L.
- **Risks:** Torres's labels are inferred. Her line "But when you're building a product, the prompt can't be refined by you." passes only when credited around 00:45, the intro teaser (checked today), not at the 36:17 body turn.
- **Depends on:** your call on where the team-repo idea lives (question 7).

### Phase 2: partial support, high reader impact

**3. llms (7 lessons).**
- **Shape:** voice rewrite plus framework fixes (6 worked examples, Test yourself, the map, stamps). No new sections. This is the front door of the curriculum.
- **Guests:** Nookula (2026-07-13), Husain.
- **Candidate quotes:**
  - "sonnet is where 90% of my work lives it has the best quality to cost ratio" (Jyothi Nookula, *Claude PM Masterclass from Former FAANG AI PM Jyothi Nookula*, around 07:14). Present it as her habit, not a rule.
  - "there's a really big difference between foundation model benchmarks." (Husain, *The PM's Role in AI Evals*, around 42:51)
- **Facts to check:** everything dated in choosing-a-model (prices, effort defaults, retirement dates).
- **Rounds:** 5 to 6. **Effort:** L.
- **Risk:** prices move monthly, so stamp as fast and expect a STALE row.

**4. cost-optimization (2 lessons).**
- **Shape:** voice rewrite plus one section on why flat-rate plans break. Add Under the hood (or the 2b shape), Test yourself, the map and stamps.
- **Guests:** Lloyd, Zedlewski.
- **Candidate quotes:**
  - "it's like we're in this awkward position where it's like the more someone uses it, the more it costs us." (Zach Lloyd, *The AI PM's Guide to Building AI Agents, with Warp CEO Zach Lloyd*, around 20:49)
  - "You really want something where as the usage grows, you make more money, not less." (Lloyd, same episode, around 20:49)
  - "It was easier for us to mitigate because we can use our own open weight models and they're a lot less expensive." (Zedlewski, Together AI episode, around 56:56)
- **Facts to check:** the price table, the Opus price history, the breakeven arithmetic.
- **Rounds:** 3 to 4. **Effort:** M.
- **Risks:** this overlaps technical-product-sense economics and business-acumen pricing, so link to them and do not restate margin theory. Use the Lloyd lines here only, not in business-acumen as well.
- **Depends on:** Phase 0 having fixed the Gartner and Fable lines.

**5. agentic-ai (8 lessons, the flagship).**
- **Shape:** voice rewrite plus three short sections: skills for teams, agents that drive a browser, and a hooks cross-reference. Fix 8 of 8 worked examples and the 21 unsourced numeric paragraphs. Add stamps.
- **Guests:** McAulay, Vellotti (2026-01-12), Mahesh Yadav (2026-04-20, not his evals episode), Zhang.
- **Candidate quotes:**
  - "if you ask an agent what's missing from this plan, It very often surfaces things that you hadn't thought of" (James McAulay, *Claude Code for Growth: Complete Masterclass with James McAulay*, around 40:44)
  - "The model is just the intelligence layer." (Mahesh Yadav, *How to Become a "Builder PM" with n8n, Claude Code, and OpenClaw*, around 08:23)
  - "in the blink, the human reviewer becomes the bottleneck." (Shuhao Zhang, *How to Ship to Production with AI Agents*, around 00:03, teaser wording only)
- **Facts to check:** the skills standard and its date, the MCP governance move, the Chroma study, browser-agent behaviour, Anthropic's multi-agent figures.
- **Rounds:** 6 or more. **Effort:** L, the largest pass.
- **Risks:** browser-agent facts age fast. The injection risk belongs to ai-security, so link to it.

**6. api-integrations and tool-calling together (6 + 3 lessons).**
- **Shape:** voice rewrite for readability (the only FAIL). Add worked examples, Under the hood or the 2b shape, Test yourself, the map and stamps. Mostly primary sources. Doing both in one pass keeps the MCP story in one voice.
- **Guests:** Mike Bal, plus Helmig only if his turn is checked by ear.
- **Candidate quotes:**
  - "they do ask for permission before they edit anything or push any changes" (Mike Bal, *How to Build An AI Native PM Operating System with Mike Bal...*, around 27:08)
  - "it's a protocol to let your AI agent or AI assistant list tools." (Bryan Helmig, *Model Context Protocol (MCP) Explained for Product Managers in 2026*, around 03:06; the episode's labels are mixed)
- **Facts to check:** MCP foundation date, server count, spec 2026-07-28, the 55,000-token example, the "30 to 50 tools" line, rate-limit and retry behaviour.
- **Rounds:** 4 to 5. **Effort:** L.

### Phase 3: sections added to passing, stamped tracks

These tracks pass already. Each gets a section and an optional light voice pass. Added facts go to the fact-checker before the stamp moves; prose-only edits keep the stamp.

- **7. ai-assisted-development:** a "review at scale" subsection and the bypass counterpoint. Rounds 2 to 3. Effort M.
- **8. agentic-workflows:** a "where you build it" section that shows the vendor disagreement and ranks no products. Quote: "you have no reliability that the thing that worked yesterday is still going to be working tomorrow as well." (Jan Oberhauser, *n8n CEO: Why we aren't dead...*, around 22:20; he is a vendor). Rounds 2. Effort M.
- **9. ai-agents:** a "loop after launch" section. Quote: "you might go to a better model like Opus 5 or Fable 5 and find that your skill gets worse." (Tyler Folkman, *How to Build Effective Product Loops in Claude Code...*, around 09:39). Cut it at "a better model" if the model names look stale. Rounds 2. Effort S.
- **10. prompt-engineering:** a voice rewrite is optional. Add meta-prompting and a worked example on keeping deterministic steps in code. Fix 8 missing worked examples and add stamps. Quotes are optional, since support is thin. Rounds 3 to 4. Effort L.

### Phase 4 (your option): voice pass from primary sources only

Do **not** rewrite these from the transcripts, which have nothing for them; a guest quoted for colour would only pad the lesson. If you want one voice across the site, they can get a voice pass from vendor docs, papers and specs, with no "From the show" section. Section 2b allows that: it asks for a quote only "when real practitioners have said something worth hearing".

- generative-ai (also fold build-buy-or-fine-tune; heavy fact-check for the two unsourced numeric lessons)
- knowledge-graphs (no stamps, 7 of 8 worked examples missing)
- memory-and-context and rag-vector-databases (both PASS and stamped)
- ai-security-and-guardrails (PASS; one Brill quote is possible: "red teaming happens at all stages of product development", around 07:22)
- access-control, system-design (31,800 words, so costly for little gain)
- transformers, tensors, cnns, machine-learning, fine-tuning (PASS; define the undefined acronyms)
- `content/` (23 lessons, engineering spoke; stamps and readability matter more than voice)
- harness-engineering and flowable (phased, not scored; no voice pass recommended)

Two optional quotes would fit even here: the Husain labeler line for fine-tuning ("whoever's labeling the data, you know, they kind of bias towards like longer explanations and like overusing bullet points", around 45:30), and Nookula for machine-learning ("a simple machine learning model would have solved the problem in a week and at fraction of a cost.", *AI PM at Netflix, Amazon and Meta...*, around 20:58).

### Rough total

Phases 0 to 2 cover six passes and about 35 lessons, with roughly 30 fact-check rounds at PM-programme rates. Phase 3 adds four smaller passes. Phase 4 is open-ended and should wait until the first two phases show what a technical voice rewrite costs.

## 7. Decisions needed from you

1. **Scope and order.** Do Phases 0 to 2 in the order above? *Recommended: yes. Start with Phase 0, then evaluation-and-observability, because its transcript support is strongest and it is small enough to calibrate the technical voice.* If clearing the only FAIL matters more to you, move api-integrations ahead of llms.
2. **Voice-only passes for tracks with no transcript support.** *Recommended: not now. Decide after Phase 2.* Most of these pass readability already, so the gain is tone, not comprehension.
3. **Fold evaluation-and-observability and content/04?** The eval README itself says the topic is covered four times, and the PM track now makes it five. *Recommended: keep both, with sharp roles.* evaluation-and-observability becomes the human-voice front door (why, in what order, who decides, how good is the judge). content/04 stays the engineering spoke with stamps only. Repeated material gets a link, not a restatement. A full merge would break the incoming links in technical-product-management and elsewhere.
4. **Stamps-first pass?** A stamp needs a clean blind fact-check, so a stamps-only pass is a full fact-check of 75 lessons. *Recommended: stamp each track inside its rewrite. Run stamps-only fact-checks only on unstamped tracks that are not scheduled soon (knowledge-graphs, `content/`, first-principles).*
5. **Volatility exceptions.** *Recommended: record the system-design, machine-learning and access-control exceptions in section 6 as they stand. They match the topics (agent platforms and Claude Code move fast).*
6. **Should access-control and learning-paths (and context-engineering, machine-learning, tensors) join the refresh rotation?** *Recommended: yes, all five.* Put context-engineering in tier 2 and the other four in tier 3.
7. **Where does the team-repo idea live?** *Recommended: context-engineering, with a pointer from memory-and-context.* ai-assisted-development keeps the context-file mechanics.
8. **A no-code workflow builder section (n8n, Zapier, Lindy)?** *Recommended: yes, short, in agentic-workflows. Name the products only as examples and show the vendors' disagreement.*
9. **business-acumen in this programme?** *Recommended: no.* It is outside the AI technical scope. Its 292 unsourced numeric paragraphs follow your earlier decision to remove Sources. Put the Lloyd pricing quote in cost-optimization only.
10. **Restart the daily refresh job?** Seven tracks are overdue. *Recommended: restart it, but skip any track while its voice pass is open, so two edits do not collide.*
11. **Can quotes come from inferred-label episodes (Torres, Goyal)?** *Recommended: yes, if `check_quotes.py` passes and someone checks the sentence against the audio. Otherwise no.*
12. **Should check_module learn the `content/` track key?** Today it scores the folders one by one but reports 0 lessons for `content`. *Recommended: yes, as a separate tooling change outside this plan.*

## 8. Appendix

### Method

Three research passes ran on 2026-12-09, each on one area: models, inference, prompting and cost; agents, tools, context and retrieval; evals, security, AI-assisted development and systems. Each built a topic map from our lessons, clustered episodes from the titles and subtitles in `index.json`, counted keyword hits per episode, and read the turns around the hits. None read whole episodes. Research area A read passages in about 15 episodes and research area C in 12. Research area B gave no count. Lesson reading was uneven. Research area A read `content/` 00, 01, 02 and 06 and the llms and cost lessons in depth. Research area B read the READMEs, headings and targeted sections, and says a full read of agentic-ai and context-engineering is still owed before their PLAN phase. Research area C read the eval lessons and the cited sections.

What I re-verified myself for this report:

- `check_module.py` on all 23 flat tracks, the seven `content/` folders, the four adjacent tracks and harness-engineering. Every metric in section 3 is mine.
- Lesson, stamp and voice-marker counts by grep across every in-scope track.
- Refresh dates and overdue days, computed from the table.
- These file:line claims: the Gartner line (cost finops 110 to 111), the bypass lines (23, 76, 114), skills and browser lines (agentic-ai tools 79 to 84 and 91), the MCP lines (86 to 99), the Chroma line (context-and-memory 62; the "reliably fails" text is at 83 and 104, not 80 to 81), the 55,000-token line (tool-contracts 59), the eval-stack lines (54, 89 to 91, 112), pass@k (why-eval 72), the June 2025 multi-agent lines (68 and 73, not 70 to 72), verification-is-the-product 52 to 58, and the content/04 OpenTelemetry note (line 138; it now says the stability level is unconfirmed, and the old "OpenAI Evals" mention is gone).
- Quotes: I re-ran `check_quotes.py` on research areas B and C's 27 candidates (24 pass) ran research area A's 6 for the first time (all pass, after one time fix), and re-ran the Torres teaser line at 00:45 (pass). I checked by grep which candidates the four PM tracks already use.

Taken from the findings files without re-checking: episode clusters and keyword counts, guest roles, the timestamps of passages that are not quoted, transcript label quality beyond the failed quotes, and every claim about what a guest said outside a checked quote.

Corrections to the findings files:

- Research area A said generative-ai lacks worked examples in 5 of 6 lessons. It is 6 of 6.
- Research area A said prompt-engineering has 3 lessons without a worked example. It is 8 of 10, and 10 of 10 lack Under the hood.
- Research area A placed the Husain labeler quote near the end of the episode. It is around 45:30.
- Research area A missed the stale Fable 5.1 lines.
- Research area C said 5 of 6 api-integrations lessons lack a worked example. It is 6 of 6.
- Research area C said learning-paths has 5 of 5 lessons stamped. It is 4 of 5.
- Research area C proposed three quotes the PM tracks already use: Shankar on saturation, Goyal on "evals that fail" and Hirsch on identities. It also marked the stop rule as having no overlap, when building-ai-native-products already teaches it.
- Research areas A and C both said `content/` cannot be scored. It can, per folder.
- No research area noticed that context-engineering, machine-learning and tensors are missing from the refresh table, or that the rotation stopped after 2026-11-25.

Overlaps reconciled (details are in sections 4 and 6): api-integrations gets one pass, with quotes only in its MCP lesson. MCP facts stay in api-integrations, tool-calling and agentic-ai, and the tool-definition cost stays in tool-calling. Security: ai-security-and-guardrails owns injection and red-teaming, access-control owns agent identity, and agentic-ai links to both. Cost: cost-optimization owns the flat-rate section and the Lloyd quotes, content/04 keeps cost attribution, and the PM tracks keep margin theory. Evals: see question 3.

### Episodes to avoid, and why

| Episode | Reason |
|---|---|
| Lopopolo, 2026-05-25; Jason Knight, 2024-08-26 | Speakers mislabelled (known bad) |
| Hamel and Shreya #2, 2026-01-15; Mahesh Yadav evals, 2026-11-24 | Speakers not separated |
| "How to Design like OpenAI and Figma"; Srini Raghavan; Oji Udezue, 2026-08-06; Aparna Dhinakaran, 2026-05-22; Kyle Poyar pricing; ZoomInfo | Labels unusable |
| Codex guide, 2025-12-08 | Guest labelled as "OpenAI's Claude Code" |
| Armand Ruiz, 2025-09-05; Hamza Farooq, 2025-11-19 | Guest and host turns swapped; views only, no quotes |
| Carl Vellotti #3, 2026-03-30 | Inferred labels; the context-rot line is the host's |
| Host-voiced claims (Dia privacy, the 90% compact habit, bypass by default) | The host, not evidence; skip host monologue about products |

Lines never to import as facts: Lloyd's "10x or 100x" per-token decline, Olson's "sub-15%" margin, Nookula's "RAG might solve 80% of your problems", Shcheglov's "54% coverage" (a model rating itself), and Husain's "80%" judge estimate unless it is labelled his.

### What was not assessed

- No claim in our lessons or in the episodes was checked against a primary source in this work. The fact-checker does that in each pass.
- harness-engineering and flowable were read only at README and phase level. check_module does not score phased tracks, so its "FAIL" for harness-engineering is not a real verdict.
- `content/` 03, 04 and 05 were not read in depth for voice. The code folders (`ai-assisted-development/code/`, `system-design/code/` and others) were not checked against their lessons.
- The episodes with unusable labels probably hold more eval detail (Mahesh Yadav's evals episode, Hamel and Shreya #2, Aparna Dhinakaran). Only someone listening to the audio can use them.
- The "views to verify" in section 4 have not been verified. Each one needs a primary source before it enters a lesson.
