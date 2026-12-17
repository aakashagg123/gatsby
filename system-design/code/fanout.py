"""News feed: cost of fan-out on write vs fan-out on read, and the hybrid. Run: python3 fanout.py

Numbers are invented. Followers are follow edges: one account can follow many others, and every
follower is one of the ACCOUNTS_TOTAL accounts, so no account has more followers than there are accounts.
"""

# (kind, followers, posts per day) for each posting account.
ACCOUNTS = [("regular", 200, 2)] * 990_000 + [("popular", 50_000, 3)] * 9_000 + [("celebrity", 5_000_000, 5)] * 100
ACCOUNTS_TOTAL = 100_000_000          # all accounts, including those that only read
DAILY_READERS = 10_000_000            # accounts that open the feed on a given day
READS_PER_READER_PER_DAY = 30
THRESHOLD = 1_000_000                 # accounts at or above this are pulled at read time


def follows_per_account(accounts, celebrities_only=False):
    """Average number of accounts each account follows (all follows, or celebrity follows only)."""
    edges = sum(f for _, f, _ in accounts if not celebrities_only or f >= THRESHOLD)
    return edges / ACCOUNTS_TOTAL


def push_cost(accounts):
    """Feed-cache writes per day: every post is copied into every follower's feed."""
    return sum(f * p for _, f, p in accounts)


def pull_cost(accounts):
    """Post-list lookups per day: every feed read merges the posts of every followed account."""
    return DAILY_READERS * READS_PER_READER_PER_DAY * follows_per_account(accounts)


def hybrid_cost(accounts):
    pushed = sum(f * p for _, f, p in accounts if f < THRESHOLD)                       # copy into feeds
    pulled = DAILY_READERS * READS_PER_READER_PER_DAY * follows_per_account(accounts, True)  # merge at read time
    return pushed + pulled


if __name__ == "__main__":
    assert max(f for _, f, _ in ACCOUNTS) <= ACCOUNTS_TOTAL
    push, pull, hybrid = push_cost(ACCOUNTS), pull_cost(ACCOUNTS), hybrid_cost(ACCOUNTS)
    celeb_share = sum(f * p for _, f, p in ACCOUNTS if f >= THRESHOLD) / push
    follows, celeb_follows = follows_per_account(ACCOUNTS), follows_per_account(ACCOUNTS, True)
    biggest_push_burst = max(f for _, f, _ in ACCOUNTS)
    biggest_hybrid_burst = max(f for _, f, _ in ACCOUNTS if f < THRESHOLD)
    print(f"follows per account {follows:.2f}, of which celebrities {celeb_follows:.0f}")
    print(f"push: {push:,.0f} writes/day, {celeb_share:.1%} of them for 100 celebrity accounts")
    print(f"pull: {pull:,.0f} lookups/day")
    print(f"hybrid: {hybrid:,.0f} operations/day")
    print(f"largest burst from one post: push {biggest_push_burst:,} writes, hybrid {biggest_hybrid_burst:,}")
    assert round(follows, 2) == 11.48 and celeb_follows == 5
    assert push == 4_246_000_000 and round(celeb_share, 3) == 0.589
    assert round(pull) == 3_444_000_000 and round(hybrid) == 3_246_000_000
    assert round(push / hybrid, 2) == 1.31 and round(pull / hybrid, 2) == 1.06
    assert biggest_push_burst == 5_000_000 and biggest_hybrid_burst == 50_000
    print("fanout ok")
