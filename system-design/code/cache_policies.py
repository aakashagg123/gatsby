"""Cache policies under a skewed load: hit rate with an LRU cache, and what a write-back cache loses when it crashes.
Run: python3 cache_policies.py"""
import random
from collections import OrderedDict


class LRU:
    def __init__(self, capacity):
        self.capacity, self.data = capacity, OrderedDict()

    def get(self, k):
        if k in self.data:
            self.data.move_to_end(k)
            return self.data[k]
        return None

    def put(self, k, v):
        self.data[k] = v
        self.data.move_to_end(k)
        if len(self.data) > self.capacity:
            self.data.popitem(last=False)


def zipf_keys(n_keys, n_requests, s=1.1, seed=7):
    rng = random.Random(seed)
    weights = [1 / (i + 1) ** s for i in range(n_keys)]
    return rng.choices(range(n_keys), weights=weights, k=n_requests)


def hit_rate(capacity, requests):
    c, hits = LRU(capacity), 0
    for k in requests:
        if c.get(k) is not None:
            hits += 1
        else:
            c.put(k, "v")                              # cache-aside: read the database, fill the cache
    return hits / len(requests)


def write_back_loss(writes, flush_every, crash_after):
    """Writes are numbered from 1 and buffered; every flush_every-th write flushes the buffer to the database.
    The cache crashes right after write number crash_after and loses whatever is still buffered."""
    buffer = []
    for n in range(1, writes + 1):
        buffer.append(n)
        if n % flush_every == 0:
            buffer = []                                # flushed to the database
        if n == crash_after:
            return len(buffer)                         # acknowledged, never flushed, lost with the cache
    return 0


if __name__ == "__main__":
    reqs = zipf_keys(n_keys=100_000, n_requests=200_000)   # Zipf exponent 1.1, seed 7
    tiny, small, large = hit_rate(100, reqs), hit_rate(1_000, reqs), hit_rate(10_000, reqs)
    print(f"Zipf(1.1) load, 100,000 keys, 200,000 requests, seed 7: an LRU cache of 100 entries hits {tiny:.0%}, "
          f"of 1,000 entries {small:.0%}, of 10,000 entries {large:.0%}")
    lost = write_back_loss(writes=1_000, flush_every=100, crash_after=457)
    print(f"write-back cache flushed every 100 writes, crash right after write 457: {lost} acknowledged writes lost (401 to 457); write-through loses 0")
    assert round(tiny * 100) == 45 and round(small * 100) == 67 and round(large * 100) == 83
    assert (small - tiny) > (large - small)                # each tenfold step buys less than the one before
    assert lost == 57
    print("cache policies ok")
