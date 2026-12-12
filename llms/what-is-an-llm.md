# What an LLM actually is

*Part of [LLMs for the product leader](./README.md)*

*Last reviewed: 2026-10 · Volatility: fast*

<!-- voice: human -->

A customer asks your support bot how long they have to return a jacket. The bot answers in a warm, confident paragraph, and it quotes last month's refund policy, the one you replaced two weeks ago. Nobody on the team told it the old policy. Nobody told it the new one either. So where did the answer come from, and why did it sound so sure?

The answer to that question explains most of what you'll ever need to know about a large language model (LLM). It isn't a database that looked up the wrong row. It's a very well-read guesser that produced the most likely-sounding answer, and likely-sounding is not the same as true. This lesson walks through that one mechanism. Then, when the model surprises you, you'll be able to tell a bug from the machine working exactly as built.

## One trick, repeated

Given some text, an LLM predicts the most likely next small piece of text, called a **token**. It appends that token and predicts again, and again, until it decides to stop. A sentence, a paragraph and a whole essay are all built this way, one token at a time. There is no separate "understanding" step and no table of stored answers.

The skill comes from **training**. Before you ever call it, the model reads an enormous amount of text and adjusts billions of internal numbers so its next-token guesses get better. Then training ends and the model is frozen. Every call your product makes after that is **inference**: using the frozen model to make guesses, not teaching it anything new.

Picture someone who has read a large share of the internet, every book they could find and millions of conversations, and who has one skill honed to an extreme. Give them the start of a sentence and they'll guess the next word. Feed each guess back in, and you get a full answer. The guessing isn't random, because everything they read shapes it. But it's still weighted toward what's likely, and nothing in the loop checks it against what's true. That's also where the analogy stops working. A well-read person can say "I'm not sure" from a sense of their own knowledge, while the model only has whatever its training rewarded.

```mermaid
flowchart LR
  subgraph TRAIN["Training — happens once, in advance"]
    DATA["Enormous amounts<br/>of text"] --> ADJUST["Adjust billions of<br/>internal numbers so<br/>next-token guesses improve"]
    ADJUST --> MODEL["A frozen model"]
  end
  subgraph INFER["Inference — happens every request"]
    IN["Your input text"] --> M1["Model predicts<br/>the next token"]
    M1 --> APPEND["Append it,<br/>feed it back in"]
    APPEND --> M2["Predict the<br/>next token again"]
    M2 --> LOOP["...repeat until<br/>the model stops"]
    LOOP --> OUT["The full response"]
  end
  MODEL -.->|"used, unchanged,<br/>on every request"| IN
```

## Tokens: the model's actual unit of text

A model doesn't see words the way you do. It sees tokens, which are pieces of text, often smaller than a word, that a fixed vocabulary breaks language into. As an illustration, a long word may split into two or three pieces, while a short, common word is often one token on its own.

The tokenizer can change between models. Anthropic says Claude 4.7 and later models use a newer tokenizer that turns the same text into about 30 percent more tokens than earlier models did. On the current tokenizer, 1M tokens is about 555,000 words, against about 750,000 on earlier models. So count tokens with the model you plan to use, not the one you used last year.

Tokens matter to you for three plain reasons. Cost is usually counted in them: Anthropic, for example, bills Claude by input tokens and output tokens, and other vendors set their own pricing, so check your vendor's page. The [context window](./the-context-window.md), covered next, is measured in tokens, not words. And some tasks that look easy to a person are awkward for a model because of tokens. Counting the letters in a word is hard for something that never sees single letters, only chunks that may not line up with them.

## Inside the model: attention

To predict the next token, the model has to decide which earlier tokens matter. The step that does this is the **attention mechanism**. It's the core of the **transformer**, the model design behind LLMs such as Llama 3 and GPT-2 (GPT stands for Generative Pre-trained Transformer). Meta's model card for Llama 3 describes it as "an auto-regressive language model that uses an optimized transformer architecture." Auto-regressive just means it predicts one token at a time, as above.

Here's the mechanism in plain words. Each token starts as a list of numbers, and the model turns each token into three new lists:

- a **query**: what this token is looking for
- a **key**: what this token offers, like a label
- a **value**: the content this token passes on

For each token, the model compares its query with the key of every token it can see, and a close match gives a high score. The scores become weights that add up to 1. The token then takes a blend of the values, weighted by those scores. After this step, each token's numbers carry information from the tokens it found relevant.

Three more terms complete the picture. **Self-attention** means the queries, keys and values all come from the same text, so the text attends to itself. A **causal mask** lets each token look only at tokens before it, never after, which keeps next-token prediction honest because the model can't peek at the answer. **Multi-head** attention runs several of these comparisons side by side, so different heads can attend to different parts of the text. A transformer stacks many blocks, and each block has an attention layer plus a small network that works on each token alone.

```mermaid
flowchart LR
  T1["The<br/>0.067"] --> IT["it"]
  T2["refund<br/>0.498"] --> IT
  T3["failed<br/>0.183"] --> IT
  T4["because<br/>0.067"] --> IT
  T5["it<br/>0.183"] --> IT
```

Think of a reader who meets the word "it" and glances back to find what "it" means. That's the intuition, and it breaks in two places. The model doesn't look up a meaning: its scores are learned numbers, and they can favour the wrong word. It also doesn't glance at one word at a time, because every head scores every earlier token at once.

**Why this matters for speed and compute.** Every token is scored against every token it can see. With n tokens, that's a table of n × n scores, for each head in each layer, so when you double the tokens the table grows about four times. This is why the [context window](./the-context-window.md) has a real ceiling. It's also why the compute and the wait for a long prompt grow faster than its length. The scores are matrix multiplications, the operation covered in [Tensors: matrix multiplication](../tensors/matrix-multiplication.md).

**The tradeoff.** Full attention lets every token see every earlier token, and you pay for that with compute that grows with the square of the length. Model makers trim it with other designs. Grouped-query attention shares each key and value head across several query heads, and Meta's Llama 3 model card says it uses this "to improve inference efficiency". In sliding-window attention, each token sees only the most recent tokens inside a window, so older tokens drop out of its direct view. [KV cache management](../content/01-inference-internals/kv-cache-management.md) covers these designs, and this lesson doesn't repeat them.

Here's one question for your next review: *"When our prompt doubles in length, what happens to our cost and latency, and have we measured it or assumed it?"*

## Worked example: what "it" looks at

*This example is illustrative. The scores are assumed, not taken from a real model. The code in "Under the hood" below reproduces every number.*

The text so far is "The refund failed because it". The model must decide what "it" refers to, so let's follow the attention step for the token "it".

1. **Score.** Compare the query of "it" with the key of each token it can see. The assumed scores, after scaling, are: The 0, refund 2, failed 1, because 0, it 1.
2. **Turn scores into weights.** Raise e to each score: 1, 7.389, 2.718, 1 and 2.718. They add up to 14.826. Divide each by 14.826, and the weights are 0.067, 0.498, 0.183, 0.067 and 0.183. They add up to 1, apart from rounding.
3. **Blend.** The new numbers for "it" are a mix of the values, about half from "refund". The model has linked "it" to "refund".

Now the cost. All figures below are derived: they're n × n, and the step is shown.

| Prompt length (n) | Scores per head, per layer (n × n) | With the causal mask (n × (n + 1) ÷ 2) |
| --- | --- | --- |
| 8,000 tokens | 64,000,000 | 32,004,000 |
| 16,000 tokens | 256,000,000 | 128,008,000 |

The prompt doubled and the score table grew four times. The mask roughly halves the table, but it doesn't change the fourfold growth.

## Training versus inference: two very different costs

Training happens once, on a huge amount of computing power, and produces the frozen model. That's why a vendor can spend a long time and a lot of money building a model and then let millions of people use it. Inference happens every time your product calls the model. Each call costs far less than training did, but the calls never stop, so inference is the cost that shows up on your monthly bill.

Confusing the two leads to a real mistake. Teams sometimes think that mentioning a new fact once has "taught" the model, when nothing in the frozen model changed at all. What changed was only the text you sent for that one request. The next request starts from the same frozen model and knows nothing extra unless you send it again. That's exactly what happened to the support bot: nobody sent it the new refund policy, so it guessed from whatever its training made likely.

## Reasoning models: more tokens before the answer

Many current models are trained to think first. Before the visible answer, they write out working in their own words, then answer. This is still next-token prediction; the model just predicts more tokens, and the working helps on math, code and multi-step analysis.

Three product facts follow. Thinking tokens are billed as output tokens, even when the vendor doesn't show them, and OpenAI and Anthropic both say so. They also take up room in the context window. And you steer the amount with a setting, usually called **reasoning effort** (OpenAI) or **effort** (Anthropic), not with a longer prompt. Higher effort tends to give better answers on hard tasks, at the price of a slower, costlier call. [Choosing a model](./choosing-a-model.md) covers how to set it.

## Why confident and wrong is normal

The model is built to produce likely-sounding continuations, not checked facts. So a confident, wrong answer is a normal output of the mechanism, not a rare bug. OpenAI's 2025 research adds a second cause. Most benchmarks score only accuracy, so a guess earns a chance of credit and "I don't know" earns none, and training toward those scores teaches models to guess.

OpenAI's SimpleQA example makes the point with numbers. The o4-mini model scored slightly higher accuracy (24 percent) than gpt-5-thinking-mini (22 percent). But o4-mini was wrong far more often (75 percent against 26 percent), because the smaller model declined to answer 52 percent of the time and o4-mini only 1 percent. When someone shows you a model's accuracy, ask for its error rate and its abstention rate too.

Two more things follow from the same mechanism. Any fact that must be current or specific to your business has to be supplied at request time, because the model has no memory beyond its training and the current request. That's the whole premise of retrieval, covered in the [RAG & vector databases module](../rag-vector-databases/README.md). And a longer answer costs more, because every extra token is another prediction step.

## From the show: what power users know, and whether hallucination can be fixed

Alex Danilowicz, who runs the prototyping company Magic Patterns, was asked what PMs should learn first about these tools. His list started with how LLMs work, and he named the context window and context rot. Then he made an observation about his own users.

> "I notice our power users, they understand the context window."
> — Alex Danilowicz, [*I put the 5 best AI prototyping tools to the test with Magic Patterns CEO Alex Danilowicz*](https://www.youtube.com/watch?v=qPFRsJzb8tk), The Growth Podcast, around 39:33

On hallucination, two guests land in different places. Jack Hirsch, Okta's vice president (VP) of product management and AI, talks about it as something you plan around, the way you'd check the original sources behind a Wikipedia article.

> "doesn't matter how good you think you've gotten your prompt. There's always going to be hallucination."
> — Jack Hirsch, [*The AI PM's Guide to Security - with Okta's VP of PM & AI, Jack Hirsch*](https://www.youtube.com/watch?v=4dWbwGCPjUY), The Growth Podcast, around 50:19

Aman Khan pushes back on treating hallucination only as a defect. In his walk through prompting, RAG and fine-tuning, he says these models are now very good at generalizing. Fine-tuning a model to specialise it, he says, can trade away some of that generality.

> "hallucinations are a feature, not a bug of these models."
> — Aman Khan, [*AI PM Crash Course 2026: Prototyping → Observability → Evals*](https://www.youtube.com/watch?v=Ej4pBDaHspk), The Growth Podcast, around 01:42:31

This lesson's reading is that the two views fit together better than they first appear. Hirsch's context is security, where a made-up fact is a defect you have to catch. Khan's context is the model's broad ability to produce something new, which is what you want when it drafts or brainstorms. Both are views from the show, not findings. What decides which one applies to you is the cost of a wrong answer in your feature.

## Where it goes wrong

- **Treating the model like a database:** the team expects it to "know" a fact it was never trained on or told in this request. It can only guess.
- **Assuming a mention becomes memory:** someone tells the model something once and expects it to remember in a later, separate conversation.
- **Pricing by the call, not the token:** the feature is costed as "one API call" instead of by tokens sent and received. Vendors such as Anthropic bill by the token, so the invoice is a surprise.
- **Expecting letter-level precision:** the model is asked to count characters or reverse a word, and its frequent mistakes get logged as bugs when they follow directly from how tokens work.
- **Planning long context as linear:** the team assumes a prompt twice as long needs twice the compute and time. Attention grows faster than that, so a long-document feature can miss its latency target at the largest inputs.

## Under the hood: attention in a few lines

The formula is `softmax(Q·Kᵀ / √d + mask) · V`. `Q`, `K` and `V` hold the queries, keys and values, one row per token, and `d` is the length of each key. The mask adds minus infinity to every score for a later token, so its weight becomes 0. PyTorch's reference version of `scaled_dot_product_attention` follows the same steps: multiply queries by keys, scale by `1 / √d`, apply a lower-triangle mask when `is_causal` is set, take the softmax, then multiply by the values.

This standard-library version reproduces the worked example. The queries and keys are assumed. The values are one-hot, so the output for "it" shows its weights directly.

```python
import math

def softmax(row):
    top = max(row)
    e = [math.exp(x - top) for x in row]     # exp(-inf) is 0, so masked tokens get no weight
    return [x / sum(e) for x in e]

def attention(Q, K, V, causal=True):
    """softmax(Q Kᵀ / √d + mask) · V, one query row at a time."""
    d = len(K[0])
    out, weights = [], []
    for i, q in enumerate(Q):
        scores = [sum(a * b for a, b in zip(q, k)) / math.sqrt(d) for k in K]
        if causal:                               # token i may look only at tokens 0..i
            scores = [s if j <= i else float("-inf") for j, s in enumerate(scores)]
        w = softmax(scores)
        weights.append(w)
        out.append([sum(w[j] * V[j][c] for j in range(len(V))) for c in range(len(V[0]))])
    return out, weights

tokens = ["The", "refund", "failed", "because", "it"]
K = [[0, 1, 0, 0], [2, 0, 0, 0], [1, 0, 1, 0], [0, 0, 0, 1], [1, 1, 0, 0]]   # assumed keys
Q = K[:4] + [[2, 0, 0, 0]]                                                   # assumed queries
V = [[1 if r == c else 0 for c in range(5)] for r in range(5)]              # one-hot values

out, w = attention(Q, K, V)
print([round(x, 3) for x in w[4]])
assert all(abs(sum(row) - 1) < 1e-12 for row in w)                 # weights sum to 1
assert all(w[i][j] == 0 for i in range(5) for j in range(i + 1, 5))  # no peeking ahead
assert [round(x, 3) for x in w[4]] == [0.067, 0.498, 0.183, 0.067, 0.183]
assert out[4] == w[4]                                              # one-hot values show the blend
for n in (8_000, 16_000):
    print(n, n * n, n * (n + 1) // 2)
assert 16_000 ** 2 == 4 * 8_000 ** 2
```

The query for "it" is `[2, 0, 0, 0]`. Its dot products with the five keys are 0, 4, 2, 0 and 2, and dividing by √4 = 2 gives the scores 0, 2, 1, 0 and 1 from the worked example. A real model learns `Q`, `K` and `V` from weight tables, uses hundreds of numbers per token, and runs many heads in parallel. PyTorch's `MultiheadAttention` documents that last step: each head runs attention on its own projections, and the heads are joined and multiplied by one more weight table.

## What to do next

- [ ] In your next planning meeting, listen for the model being described as something that "knows". Reframe it as a predictor, and ask where a wrong guess would hurt.
- [ ] List the facts your feature depends on, and mark which ones must be sent at request time because they change or are yours alone.
- [ ] Rebuild your cost model in tokens in and tokens out, not calls.
- [ ] Test any task that needs exact counting, spelling or character-level detail directly, before you promise it.
- [ ] If you use a reasoning model, budget for thinking tokens and set effort on purpose.
- [ ] For long-input features, measure cost and latency at your largest real input, not only a typical one.

## Related lessons

- [The context window](./the-context-window.md): the limit that follows directly from how prediction works.
- [Attention](../transformers/attention.md) in the Transformers track goes deeper on the mechanism above.
- [Why RAG?](../rag-vector-databases/why-rag.md): supplying facts the frozen model doesn't have.
- [Inference internals](../content/01-inference-internals/README.md): the engineering depth behind prefill, decode and the cost of each token.
- [KV cache management](../content/01-inference-internals/kv-cache-management.md): why a model keeps the keys and values of earlier tokens while it generates.
- [Matrix multiplication](../tensors/matrix-multiplication.md): the operation that computes the attention scores, and how to count its cost.

## Sources

- PyTorch source, `torch/nn/functional.py`, docstring of `scaled_dot_product_attention`
  ([GitHub, main branch](https://github.com/pytorch/pytorch/blob/main/torch/nn/functional.py)):
  a reference version that multiplies queries by keys, scales by `1 / sqrt(d)`, applies a
  lower-triangle mask when `is_causal` is set, takes the softmax and multiplies by the
  values. With `enable_gqa`, it repeats each key and value head across several query heads.
  Read 2026-10.
- PyTorch source, `torch/nn/modules/activation.py`, docstring of `MultiheadAttention`
  ([GitHub, main branch](https://github.com/pytorch/pytorch/blob/main/torch/nn/modules/activation.py)):
  multi-head attention as the heads joined and multiplied by an output weight table, and
  the layer as the architecture of *Attention Is All You Need*. Read 2026-10.
- Stanford CS231n course notes, *Transformers*
  ([GitHub source, master branch](https://github.com/cs231n/cs231n.github.io/blob/master/transformers.md)):
  credits the transformer to Vaswani et al., *Attention Is All You Need*; self-attention
  derives queries, keys and values from the input; the masked decoder attends only to
  previous inputs. Read from the GitHub source, 2026-10.
- OpenAI, source code of GPT-2, its second Generative Pre-trained Transformer (GPT) model, `src/model.py`
  ([GitHub, master branch](https://github.com/openai/gpt-2/blob/master/src/model.py)): the attention mask
  keeps ones in the lower triangle, so each token sees only earlier tokens. Read 2026-10.
- Meta, Llama 3 model card
  ([GitHub, main branch](https://github.com/meta-llama/llama3/blob/main/MODEL_CARD.md)): "an
  auto-regressive language model that uses an optimized transformer architecture", with
  grouped-query attention "to improve inference efficiency". Read 2026-10.
- Hugging Face Transformers source, `src/transformers/masking_utils.py`, function
  `sliding_window_overlay`
  ([GitHub, main branch](https://github.com/huggingface/transformers/blob/main/src/transformers/masking_utils.py)):
  added on top of a causal mask, it keeps a key only when `kv_idx > q_idx - sliding_window`,
  so each token sees only the most recent tokens inside the window. Read 2026-10.
- Anthropic, Claude documentation,
  [Context windows](https://platform.claude.com/docs/en/build-with-claude/context-windows):
  conversation history is billed as input tokens and thinking tokens as output tokens; thinking
  tokens count toward the window. As of 2026-12-12. Other vendors set their own pricing.
- OpenAI, [Why language models hallucinate](https://openai.com/index/why-language-models-hallucinate/)
  (5 September 2025): standard training and evaluation reward guessing over admitting
  uncertainty; the SimpleQA figures above (abstentions 52 and 1 percent, accuracy 22 and 24
  percent, errors 26 and 75 percent). As of 2026-12-12.
- Anthropic, Claude documentation,
  [Models overview](https://platform.claude.com/docs/en/models/overview): 1M tokens is
  roughly 555,000 words on the tokenizer introduced with Opus 4.7, against about 750,000 on
  earlier models. As of 2026-12-12.
- Anthropic, Claude documentation,
  [Token counting](https://platform.claude.com/docs/en/build-with-claude/token-counting):
  Claude 4.7 and later models use a newer tokenizer, and the same input text produces
  approximately 30 percent more tokens than on earlier models, depending on the content.
  The page advises recounting prompts against the model you plan to use. As of 2026-12-12.
- Anthropic, Claude documentation,
  [Thinking](https://platform.claude.com/docs/en/build-with-claude/thinking): thinking
  tokens are billed as output tokens, even when the text is not returned, and count toward
  `max_tokens`. As of 2026-12-12.
- OpenAI, [Reasoning guide](https://developers.openai.com/api/docs/guides/reasoning):
  reasoning tokens are not visible through the API, occupy context-window space, and are
  billed as output tokens; effort values vary by model. Read 2026-11-24.
- The opening support-bot scene is invented. The worked example's scores, queries, keys and
  values are assumed. The weights and the score counts are computed by the code in Under the hood.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
