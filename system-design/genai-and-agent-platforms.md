# GenAI and agent platforms

*Part of [System design for the technical PM](./README.md)*

*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

You are planning the launch of a chat assistant (an invented example). The capacity plan says one accelerator can serve about 60 users at once, because the model's weights take only 12.6 GiB of its 80 GiB of memory. At launch, users paste long documents into their chats, and the service starts refusing requests at a fraction of that number. Nobody got the weights wrong. The plan left out the memory that each conversation needs while it is running.

This lesson is about turning a large language model (LLM) into a service, and then turning that service into a platform for agents. It stays at the level of the service's shape: the parts, what limits them and what each choice costs. The [AI engineering](../content/01-inference-internals/README.md) module and the [transformers](../transformers/README.md) track explain the model internals underneath. By the end you should be able to ask how many long conversations fit on one machine and what stops an agent from doing damage. You should also know what a crash halfway through an agent's run might repeat.

## A web service with an expensive worker {#the-mental-model-a-service-with-an-expensive-memory-bound-worker}

From the outside, an LLM chat service looks like most web services. A gateway checks who you are and how much you may use. A conversation layer keeps your history. A router picks a worker. The difference is the worker. Each one is an accelerator, usually a graphics processing unit (GPU), whose memory and memory bandwidth limit how many users it can serve.

```mermaid
flowchart LR
  U["User"] --> G["Gateway<br/>auth · token limits"] --> C["Conversation service<br/>history · prompt"] --> R["Router<br/>cache-aware"]
  R --> W1["GPU replica 1<br/>batching · KV cache"]
  R --> W2["GPU replica 2<br/>batching · KV cache"]
  W1 -- "stream tokens" --> U
```

Every layer before the workers is ordinary system design. The workers are where the costs that are new with AI live, so most of this lesson is about them.

## The parts of a chat service {#the-llm-chat-service}

- **Edge and gateway:** it handles authentication, safety checks and rate limits. The limits count tokens as well as requests, because one request that carries a long document can cost far more than a short one.
- **Conversation service:** it stores history and assembles each prompt from the system prompt, the history, any retrieved context and any tool results.
- **Router:** it picks the model and the region. It can also send a request to a replica that already holds the same prompt prefix in its cache, which saves that replica from reading the prefix again.
- **Inference engines:** they batch requests, manage the cache and stream tokens back as they are made, for example with server-sent events.
- **After the reply:** metering for billing, logging, evaluation and abuse monitoring all hang off the same request.

## Why memory is the limit {#why-memory-is-the-limit}

A model answers in two phases. **Prefill** reads the whole prompt in one pass and builds a store of keys and values for every prompt token, the **key-value (KV) cache**. **Decode** then makes one token per step. In this lesson's model of decoding, each step reads every weight from memory once, so the speed of one stream is set by memory bandwidth, not by arithmetic. The KV cache grows by one entry per token for every active conversation, and it shares memory with the weights. Long conversations therefore crowd each other out. The lessons on [prefill and decode](../content/01-inference-internals/prefill-vs-decode.md), [KV cache management](../content/01-inference-internals/kv-cache-management.md) and [generating text with the KV cache](../transformers/generating-text-and-the-kv-cache.md) give the detail.

One design lever is the number of key-value heads. Grouped-query attention, described by Joshua Ainslie and colleagues in 2023, uses fewer key-value heads than query heads. Fewer key-value heads means a smaller cache per token, so more conversations fit. The worked example below shows how much.

## Batching, and what to do with the gaps {#continuous-batching}

With **static batching**, a group of requests runs together until the longest one finishes, and the short ones sit idle in their slots. With **continuous batching**, a finished request leaves at once and a waiting one takes its slot at the next step. The Orca paper, presented at the Operating Systems Design and Implementation (OSDI) conference in 2022, called this iteration-level scheduling. Throughput rises because the accelerator stops spending steps on requests that are already done.

Memory has gaps too. A server that reserves cache space for each request's maximum length wastes whatever the request never uses. The PagedAttention paper behind the vLLM engine, presented at the Symposium on Operating Systems Principles (SOSP) in 2023, says KV cache memory "can be significantly wasted by fragmentation and redundant duplication". It manages the cache in pages, like an operating system manages memory, and reports 2 to 4 times the throughput of systems such as FasterTransformer and Orca at the same latency. The [batching and paged attention](../content/01-inference-internals/batching-and-paged-attention.md) lesson goes further.

## Splitting prefill from decode {#splitting-prefill-from-decode}

Prefill and decode want different things. Users judge prefill by the time to first token (TTFT) and decode by the time per output token (TPOT). When both phases share the same accelerators and batches, a long prefill can stall everyone's decode. The DistServe paper, presented at OSDI in 2024 by Yinmin Zhong and colleagues, reports that sharing causes "strong prefill-decoding interferences". So DistServe assigns prefill and decode to different accelerators. It sizes and parallelises each pool for its own phase, and places the two pools according to the cluster's bandwidth to limit the extra communication that splitting adds. The paper reports that it can serve 7.4 times more requests than the systems it compared against, or meet a service-level objective (SLO) 12.6 times tighter. Both figures hold its latency targets for over 90% of requests.

That is a research result against the baselines of 2024, not a promise for your stack. The cost of splitting is real, too. You run and size two pools instead of one, and each conversation's cache has to move from the prefill pool to the decode pool. Ask your team whether your traffic, long prompts or long answers, would gain enough to pay for that.

## The agent platform {#the-agent-platform}

An agent adds a loop. The model proposes a tool call, the platform runs it and returns the result, and the model decides what to do next, until the task is done. That loop needs its own parts:

- **Durable orchestration:** long-running agents save their state at each committed step in a workflow engine, so a crash resumes from the last step instead of starting over.
- **Tool gateway:** every tool call passes through one place that checks identity, per-tool permissions, quotas and timeouts.
- **Sandboxes:** code execution and browsing run in isolated environments.
- **Memory:** the context window holds the current task, and a retrieval store holds what does not fit.
- **Budgets and traces:** limits on steps, time and cost, and a trace of every model and tool call.

Durable orchestration is the part teams most often add late, in this lesson's judgment. Without it, an agent that crashes after charging a card and before writing down that it did may charge the card again on restart. [Agentic AI](../agentic-ai/README.md) and [tool calling](../tool-calling/README.md) explain how agents plan and call tools.

## Keeping agents safe {#keeping-agents-safe}

The Open Worldwide Application Security Project (OWASP) keeps a top-ten list of risks for LLM applications. Its 2025 edition names prompt injection first, as LLM01, and also lists excessive agency (LLM06) and unbounded consumption (LLM10). Those three map onto the controls a platform needs:

- **Least privilege:** scoped credentials per agent and per task, with no standing access to production.
- **Isolation:** sandboxed execution, an allow-list for network access and no access to other agents' data.
- **Human approval** for actions with high impact, such as payments, deletions and messages sent outside the company.
- **Limits and kill switches:** caps on rate, spend and steps that stop runaway behaviour quickly.
- **Audit and detection:** logs of every action that nobody can edit, and monitoring for unusual patterns.
- **Red-teaming** before launch and after changes.

Each control is independent, so an action must pass all of them before it touches the real world. A prompt injection that fools the model still meets the gateway's permission check and the spending cap. [AI security and guardrails](../ai-security-and-guardrails/README.md) goes deeper.

## Worked example: memory, batches and a crash

*The model shape, the hardware and the tool costs are invented for teaching. Every result is script output from `llm_serving.py` and `agent_budget.py` in `system-design/code/`, which assert them. Memory sizes use GiB, where 1 GiB is 1,073,741,824 bytes, and bandwidth uses decimal terabytes (TB), where 1 TB is 10¹² bytes.*

**Concurrency:** Assume an accelerator with 80 GiB of memory and a model with 32 layers, 32 query heads of 128 dimensions each and 16-bit numbers. Assume its weights take 12.6 GiB. Each token's cache holds keys and values, so it takes 2 × 32 layers × 32 heads × 128 × 2 bytes = 524,288 bytes. An 8,192-token conversation needs 8,192 × 524,288 bytes, which is 4.0 GiB. The free memory is 80 − 12.6 = 67.4 GiB, and 67.4 ÷ 4.0 = 16.85, so 16 conversations fit. Now give the same model grouped-query attention with 8 key-value heads, and assume its weights shrink to 11.1 GiB. Each token now needs 131,072 bytes, so a conversation needs 1.0 GiB. The free memory is 68.9 GiB, so 68 conversations fit, more than four times as many on the same hardware.

**Decoding:** Assume 2 TB per second of memory bandwidth. The weights are 12.6 × 1,073,741,824 ≈ 13.5 billion bytes, so the accelerator can read them about 2,000,000,000,000 ÷ 13,529,146,982 ≈ 148 times a second. One stream therefore decodes about 148 tokens per second. A batch of 16 shares each read of the weights, so it yields about 148 × 16 ≈ 2,365 tokens per second in total. (The script multiplies the unrounded 147.8, so the total is 2,365, not 2,368.) Both are upper bounds that ignore compute, cache reads and overhead.

**Batching:** The script makes 64 requests with random lengths between 20 and 400 tokens and runs them on 8 slots. Static batching needs 2,890 steps. Continuous batching needs 1,887, and 2,890 ÷ 1,887 ≈ 1.53, so it is 1.53 times faster.

**Agent safety:** An agent plans five tool calls in order: search, search, send an email, charge a card and search. Assume they cost 1, 1, 5, 20 and 1 units. The run crashes after the third call. With a checkpoint, the resumed run makes only the last two calls, so the total is five calls with no repeats. A call to a tool the agent is not permitted to use is denied. With a cost budget of 10, the first three calls spend 7 units, and the card charge would bring the total to 27, so the run stops after three calls. A kill switch stops the run before its first call.

## The tradeoffs, with their costs

- **Latency against throughput:** bigger batches serve more users per accelerator, and you pay with a longer wait for each user.
- **Long context against concurrency:** every extra token of context helps the answer, and you pay for it in cache memory that another user cannot have.
- **One pool against split prefill and decode:** one pool is simpler to run, and you pay with interference between phases. Split pools remove it, and you pay with two pools to size and cache transfers between them.
- **Autonomy against approval:** fewer approval prompts make agents faster, and you pay with a higher cost when one makes a mistake.
- **Shared against dedicated capacity:** shared pools are cheaper, and you pay with noisy neighbours that add latency.
- **Hosted model against self-hosted:** self-hosting gives control and can lower cost at scale, and you pay with the effort of running it.

## Under the hood

`llm_serving.py` computes how many long conversations fit beside the weights, the decode speed for one stream and a batch, and the steps that static and continuous batching need. `agent_budget.py` runs a permissioned agent loop with step and cost budgets, a kill switch and a checkpoint. The heart of continuous batching is that a free slot is refilled at every step:

```python
def continuous_steps(lengths, slots):
    pending, running, steps = list(lengths), [], 0
    while pending or running:
        while pending and len(running) < slots:
            running.append(pending.pop(0))          # a free slot is refilled at once
        steps += 1
        running = [r - 1 for r in running if r - 1 > 0]
    return steps
```

Static batching, by contrast, adds up the longest request in each group of eight, because every slot in the group waits for it.

## Where it goes wrong

- **Out of memory:** concurrency was planned on the weights alone, and the cache for real conversation lengths does not fit.
- **Cache fragmentation:** memory is reserved for each request's maximum length and never used.
- **Head-of-line blocking:** short requests wait behind long ones in a static batch, or behind a long prefill on a shared accelerator.
- **Repeated side effects:** an agent re-runs a paid or irreversible call after a crash because its progress was never saved.
- **Runaway loops:** an agent keeps retrying a hopeless task and spends the whole budget, or the bill.
- **Over-broad access:** a tool credential can reach far more than the task needs.
- **Prompt injection:** text in a web page or a file steers the agent into misusing a tool.

## What to do next

- [ ] Ask for the capacity plan as weights plus cache, at your real context lengths and concurrency.
- [ ] Ask whether the team tracks time to first token and time per output token separately, with a target for each.
- [ ] Check that rate limits count tokens as well as requests.
- [ ] Ask whether shared prompt prefixes are cached and routed to the replica that holds them.
- [ ] Ask whether split prefill and decode has been measured on your traffic, before anyone builds it.
- [ ] Check that every agent run has step, time and cost budgets, and that every tool call goes through a gateway.
- [ ] For every paid or irreversible tool, ask whether it is checkpointed, safe to repeat or approved by a person.
- [ ] Ask who can pull the kill switch, and when it was last tested.

## Related lessons

- [Prefill vs. decode latency](../content/01-inference-internals/prefill-vs-decode.md) explains the two phases and their limits.
- [KV cache management](../content/01-inference-internals/kv-cache-management.md) and [batching and paged attention](../content/01-inference-internals/batching-and-paged-attention.md) cover the worker in depth.
- [Generating text and the KV cache](../transformers/generating-text-and-the-kv-cache.md) shows why memory limits serving.
- [Agentic AI](../agentic-ai/README.md) covers how agents plan and act.
- [Tool calling](../tool-calling/README.md) covers how models call tools.
- [AI security and guardrails](../ai-security-and-guardrails/README.md) covers injection, least privilege and approval.
- [Cost optimization](../cost-optimization/README.md) covers token budgets and caching.
- [Economics of infrastructure](../technical-product-sense/economics-of-infrastructure.md) reads the same costs from the product side.

## Sources

- Yinmin Zhong et al., [*DistServe: Disaggregating Prefill and Decoding for Goodput-optimized Large Language Model Serving*](https://www.usenix.org/conference/osdi24/presentation/zhong-yinmin), OSDI 2024, as of 2026-12-21: "strong prefill-decoding interferences" when phases share hardware; prefill and decoding assigned to different accelerators; placement by cluster bandwidth; "7.4× more requests or 12.6× tighter SLO", within latency constraints for over 90% of requests.
- Gyeong-In Yu et al., [*Orca: A Distributed Serving System for Transformer-Based Generative Models*](https://www.usenix.org/conference/osdi22/presentation/yu), OSDI 2022, as of 2026-12-21: iteration-level scheduling.
- Woosuk Kwon et al., [*Efficient Memory Management for Large Language Model Serving with PagedAttention*](https://arxiv.org/abs/2309.06180), SOSP 2023, as of 2026-12-21: cache memory wasted by fragmentation and duplication; throughput improved "by 2-4×" against systems including FasterTransformer and Orca at the same level of latency.
- Joshua Ainslie et al., [*GQA: Training Generalized Multi-Query Transformer Models from Multi-Head Checkpoints*](https://arxiv.org/abs/2305.13245), 2023, as of 2026-12-21: grouped-query attention uses an intermediate number of key-value heads, more than one and fewer than the number of query heads.
- OWASP, [*Top 10 for LLM Applications*](https://genai.owasp.org/llm-top-10/), as of 2026-12-21, with the name spelled out on [OWASP's about page](https://owasp.org/about/): the page lists the 2025 edition, with LLM01 Prompt Injection, LLM06 Excessive Agency and LLM10 Unbounded Consumption.
- The opening is an illustration, not a real event. The model shape, weight sizes, bandwidth, request lengths and tool costs are invented. The worked example's results are script output from `system-design/code/llm_serving.py` and `system-design/code/agent_budget.py`. Serving methods change fast, so this lesson is marked fast.
