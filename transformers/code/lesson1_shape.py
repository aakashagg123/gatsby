"""Lesson 1: the shape of a transformer. Where the parameters live and where the multiplies go.

Run: python3 lesson1_shape.py
"""
from mini_transformer import Config, Transformer, count_params, reset_ops, OPS

GPT2_SMALL = dict(d=768, layers=12, vocab=50257, max_len=1024)      # the configuration of the small GPT-2 model


def shares(d, layers, vocab, max_len, d_ff=None):
    """Split a model's parameters into embeddings, attention and MLP."""
    d_ff = d_ff or 4 * d
    attn, mlp = layers * (4 * d * d + 4 * d), layers * (2 * d * d_ff + d_ff + d)
    emb = vocab * d + max_len * d
    return dict(embeddings=emb, attention=attn, mlp=mlp)


def flops_per_token(d, layers, vocab, n, d_ff=None):
    """Multiply-adds for one token in a pass over n tokens: projections, MLP, scores, unembedding."""
    d_ff = d_ff or 4 * d
    dense = layers * (4 * d * d + 2 * d * d_ff) + d * vocab
    attn = layers * 2 * n * d
    return dense, attn


def main():
    gpt2 = count_params(**GPT2_SMALL)
    s = shares(**GPT2_SMALL)
    cfg = Config(d_model=16, n_heads=4, n_layers=2, vocab=32, max_len=64)
    model = Transformer(cfg)
    formula = count_params(16, 2, 32, 64, bias=False, layernorm=False)
    n = 8
    reset_ops()
    model.forward(list(range(n)))
    counted = sum(OPS.values())
    dense, attn = flops_per_token(16, 2, 32, n)
    return dict(gpt2=gpt2, shares=s, tiny_counted=model.n_params(), tiny_formula=formula,
                madds_counted=counted, madds_formula=n * dense + n * attn,
                tiny_dense_per_token=dense, tiny_attn_per_token=attn)


if __name__ == "__main__":
    r = main()
    s = r["shares"]
    total = sum(s.values())
    print(f"GPT-2 small by formula: {r['gpt2']:,} parameters")
    for k, v in s.items():
        print(f"  {k:10s} {v:>12,}  {100 * v / r['gpt2']:.1f}%")
    block_total = s["attention"] + s["mlp"]
    print(f"  inside the 12 blocks: attention {100 * s['attention'] / block_total:.1f}%, MLP {100 * s['mlp'] / block_total:.1f}%")
    print(f"tiny model: {r['tiny_counted']:,} weights counted, {r['tiny_formula']:,} by formula")
    print(f"tiny forward pass over 8 tokens: {r['madds_counted']:,} multiply-adds counted, {r['madds_formula']:,} by formula")
    norms = r["gpt2"] - total                                           # layer-norm weights: 2 per block, plus a final one
    print(f"  {'norms':10s} {norms:>12,}  {100 * norms / r['gpt2']:.2f}%")
    print(f"tiny model per token: {r['tiny_dense_per_token']:,} dense multiply-adds, {r['tiny_attn_per_token']:,} for attention")
    print("active share, DeepSeek-V3 37 of 671 billion: %.1f%%; Qwen3-Next 3 of 80 billion: %.2f%%" % (100 * 37 / 671, 100 * 3 / 80))
    # Every number the lesson quotes, exactly as printed.
    assert r["gpt2"] == 124_439_808
    assert s == dict(embeddings=39_383_808, attention=28_348_416, mlp=56_669_184)
    assert norms == 38_400 == 12 * 4 * 768 + 2 * 768
    assert [round(100 * s[k] / r["gpt2"], 1) for k in ("embeddings", "attention", "mlp")] == [31.6, 22.8, 45.5]
    assert round(100 * s["attention"] / block_total, 1) == 33.3 and round(100 * s["mlp"] / block_total, 1) == 66.7
    assert r["tiny_counted"] == r["tiny_formula"] == 7_680
    assert r["madds_counted"] == r["madds_formula"] == 57_344
    assert r["tiny_dense_per_token"] == 6_656 and r["tiny_attn_per_token"] == 512
    assert 8 * 6_656 == 53_248 and 8 * 512 == 4_096 and 53_248 + 4_096 == 57_344
    assert round(100 * 37 / 671, 1) == 5.5 and round(100 * 3 / 80, 2) == 3.75   # both under a tenth
    # Lesson 6's illustrative dense and grouped-query cards: similar size, four times apart in cache per token.
    from lesson6_variants import DENSE, GQA, card
    dense_card, gqa_card = card(DENSE), card(GQA)
    print(f"lesson 6 cards: dense {dense_card['total'] / 1e9:.2f}B, grouped-query {gqa_card['total'] / 1e9:.2f}B, "
          f"cache ratio {dense_card['kv_per_token'] // gqa_card['kv_per_token']}x")
    assert f"{dense_card['total'] / 1e9:.2f}" == "6.74" and f"{gqa_card['total'] / 1e9:.2f}" == "5.93"
    assert dense_card["kv_per_token"] == 4 * gqa_card["kv_per_token"]
    print("lesson 1 ok")
