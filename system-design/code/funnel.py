"""A recommendation funnel: cheap retrieval narrows a big catalogue so an expensive ranker scores only a few
hundred items. The heavy score uses a signal the cheap score cannot see, so retrieval can drop items the heavy
model would have ranked highly. Run: python3 funnel.py"""
import math
import random

DIM = 16


def vec(rng):
    v = [rng.gauss(0, 1) for _ in range(DIM)]
    n = math.sqrt(sum(x * x for x in v))
    return [x / n for x in v]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def build(n_items=20_000, seed=2):
    rng = random.Random(seed)
    return [vec(rng) for _ in range(n_items)], vec(rng)


HIDDEN = vec(random.Random(7))   # a taste signal only the heavy model uses, e.g. recent behaviour


def true_scores(items, user):
    """The 'heavy model': the cheap similarity plus a signal the retrieval stage cannot see, so the two can disagree."""
    return [dot(it, user) + 0.5 * dot(it, HIDDEN) for it in items]


if __name__ == "__main__":
    items, user = build()
    heavy = true_scores(items, user)
    best = set(sorted(range(len(items)), key=lambda i: -heavy[i])[:20])      # what the heavy model would show
    cheap = [dot(it, user) for it in items]                                  # retrieval: one dot product per item
    cost_all = len(items) * 100                                              # heavy model costs 100 units, retrieval 1
    results = {}
    for k in (500, 2000):
        pool = sorted(range(len(items)), key=lambda i: -cheap[i])[:k]
        kept = len(best & set(pool))
        cost = len(items) * 1 + k * 100
        results[k] = (kept, cost)
        print(f"pool of {k:,} from {len(items):,} items keeps {kept} of the heavy model's top 20; cost {cost:,} units against {cost_all:,} ({cost_all / cost:.1f}x cheaper)")
    assert results[500][0] < 20 and results[2000][0] == 20            # a small pool drops good items; a bigger one costs more
    assert results == {500: (17, 70_000), 2000: (20, 220_000)} and cost_all == 2_000_000   # pinned for the lesson
    assert (round(cost_all / 70_000, 1), round(cost_all / 220_000, 1)) == (28.6, 9.1)
    print("funnel ok")
