"""A Snowflake-style 64-bit ID generator, what it does when the clock moves back, and UUIDv4 against UUIDv7 ordering.
Run: python3 snowflake.py"""
import datetime
import random
import uuid

EPOCH = 1_288_834_974_657  # Twitter's custom epoch, in milliseconds
TS_BITS, MACHINE_BITS, SEQ_BITS = 41, 10, 12


class Snowflake:
    def __init__(self, machine, clock):
        self.machine, self.clock, self.last, self.seq = machine, clock, -1, 0

    def next(self):
        now = self.clock()
        if now < self.last:
            raise RuntimeError(f"clock moved back {self.last - now} ms; refuse to issue IDs")
        if now == self.last:
            self.seq = (self.seq + 1) & ((1 << SEQ_BITS) - 1)
            if self.seq == 0:                       # 4,096 IDs in this millisecond: wait for the next one
                while now <= self.last:
                    now = self.clock()
        else:
            self.seq = 0
        self.last = now
        return ((now - EPOCH) << (MACHINE_BITS + SEQ_BITS)) | (self.machine << SEQ_BITS) | self.seq


def uuid7(ms, rand_a, rand_b):
    """RFC 9562 UUIDv7: 48-bit Unix time in ms, version 7, 12 random bits, variant 0b10, 62 random bits."""
    return uuid.UUID(int=(ms << 80) | (0x7 << 76) | (rand_a << 64) | (0b10 << 62) | rand_b)


if __name__ == "__main__":
    t = [1_700_000_000_000]
    g = Snowflake(machine=7, clock=lambda: t[0])
    ids = [g.next() for _ in range(5)]
    t[0] += 1
    ids.append(g.next())
    print("IDs:", ids[:3], "... sorted by time:", ids == sorted(ids))
    years = (1 << TS_BITS) / (1000 * 3600 * 24 * 365.25)
    print(f"41 timestamp bits last {years:.1f} years; {1 << MACHINE_BITS} machines; {1 << SEQ_BITS} IDs per ms per machine")
    t[0] -= 5
    try:
        g.next()
        raised = False
    except RuntimeError as e:
        raised = True
        print("clock rollback:", e)
    assert ids == sorted(ids) and len(set(ids)) == len(ids)
    assert round(years, 1) == 69.7 and raised
    assert (ids[0] >> (MACHINE_BITS + SEQ_BITS)) + EPOCH == 1_700_000_000_000
    wrap = datetime.datetime.fromtimestamp((EPOCH + (1 << TS_BITS)) / 1000, datetime.timezone.utc)
    print(f"Twitter's epoch plus 2^41 ms runs out in {wrap:%B %Y}")
    assert (wrap.year, wrap.month) == (2080, 7)
    # UUIDv7 against UUIDv4: 1,000 IDs made one millisecond apart, in creation order
    rng = random.Random(7)
    v7 = [uuid7(1_700_000_000_000 + i, rng.getrandbits(12), rng.getrandbits(62)) for i in range(1000)]
    v4 = [uuid.UUID(int=rng.getrandbits(128), version=4) for _ in range(1000)]
    in_order = lambda ids: sum(str(a) < str(b) for a, b in zip(ids, ids[1:]))
    print("first two UUIDv7:", v7[0], v7[1])
    print("first two UUIDv4:", v4[0], v4[1])
    print(f"consecutive pairs in sorted order, of 999: UUIDv7 {in_order(v7)}, UUIDv4 {in_order(v4)}")
    assert str(v7[0]).startswith("018bcfe5-6800-7") and str(v7[1]).startswith("018bcfe5-6801-7")
    assert all(u.version == 7 for u in v7) and all(u.version == 4 for u in v4)
    assert in_order(v7) == 999 and in_order(v4) == 510
    print("snowflake ok")
