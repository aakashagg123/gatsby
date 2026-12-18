"""File sync: split into blocks, hash each, upload only blocks the server lacks. Run: python3 block_sync.py

Two ways to split a file:
  fixed_blocks   cuts every 4 KB, so inserting one byte at the start shifts every boundary.
  content_chunks cuts where a rolling hash of the last 48 bytes hits a chosen value, so the
                 boundaries move with the content and an insert only disturbs the chunk it lands in.
The input is seeded random bytes, so every run gives the same numbers. The demo skips compression and encryption.
"""
import hashlib
import random

BLOCK = 4096                 # fixed block size for the demo (real clients use larger blocks)

# Content-defined chunking settings, chosen for the demo (illustrative).
WINDOW = 48                  # bytes in the rolling window
MASK = 4095                  # cut when hash % 4096 == 0: about 4 KB past the 1 KB minimum, so chunks average about 5.3 KB
MIN_CHUNK = 1024             # no cut in the first 1 KB of a chunk
MAX_CHUNK = 16384            # force a cut after 16 KB
BASE = 257
MOD = (1 << 31) - 1          # a prime, so the hash mixes well
OUT = pow(BASE, WINDOW - 1, MOD)   # weight of the byte that leaves the window


def fixed_blocks(data):
    return [data[i:i + BLOCK] for i in range(0, len(data), BLOCK)]


def content_chunks(data):
    """Cut where a rolling hash of the last WINDOW bytes is 0 mod 4096 (min and max sizes apply)."""
    chunks, start, h = [], 0, 0
    for i, byte in enumerate(data):
        if i >= WINDOW:
            h = (h - data[i - WINDOW] * OUT) % MOD       # drop the oldest byte
        h = (h * BASE + byte) % MOD                       # add the newest byte
        size = i - start + 1
        if (size >= MIN_CHUNK and h & MASK == 0) or size >= MAX_CHUNK:
            chunks.append(data[start:i + 1])
            start = i + 1
    if start < len(data):
        chunks.append(data[start:])
    return chunks


def digest(b):
    return hashlib.sha256(b).hexdigest()


class Server:
    def __init__(self, split=fixed_blocks):
        self.store = {}
        self.split = split

    def upload(self, data):
        """Returns (blocks uploaded, blocks skipped because the server already had them)."""
        sent = skipped = 0
        for b in self.split(data):
            d = digest(b)
            if d in self.store:
                skipped += 1
            else:
                self.store[d] = b
                sent += 1
        return sent, skipped


if __name__ == "__main__":
    original = random.Random(42).randbytes(BLOCK * 100)       # a 400 KB file, 100 blocks
    pos = BLOCK * 50                                          # first byte of block 51
    edited = original[:pos] + bytes([original[pos] ^ 0xFF]) + original[pos + 1:]   # always a different byte
    inserted = b"X" + original                                # one byte inserted at the start
    assert edited != original and len(edited) == len(original) and len(inserted) == len(original) + 1

    # Fixed 4 KB blocks.
    s = Server(fixed_blocks)
    first = s.upload(original)
    second = s.upload(edited)
    copy = s.upload(original)                                 # the same file uploaded by another user
    shifted = Server(fixed_blocks)
    shifted.upload(original)
    insert_fixed = shifted.upload(inserted)
    print(f"fixed: first upload {first}; after a one-byte edit {second}; "
          f"a duplicate of the original {copy}; after a one-byte insert at the start {insert_fixed}")
    assert first == (100, 0) and second == (1, 99) and copy == (0, 100)
    assert insert_fixed == (101, 0)        # every boundary moved: 100 changed blocks plus a 1-byte tail

    # Content-defined chunks.
    c = Server(content_chunks)
    n = len(content_chunks(original))
    c_first = c.upload(original)
    c_insert = c.upload(inserted)
    print(f"content-defined: {n} chunks; first upload {c_first}; after a one-byte insert at the start {c_insert}")
    assert c_first == (n, 0)
    assert c_insert == (1, n - 1)          # only the first chunk changed
    assert n == 76                         # pinned for the lesson (about 5.3 KB per chunk on average: 409,600 / 76 = 5,390 bytes)
    print("block sync ok")
