"""Nearby search with a grid index: look in the rider's cell and its neighbours, not at every driver.
A plain square grid stands in for geohash, S2 or H3. The geohash helpers at the bottom compute real
geohash cells and their sizes, which the lesson's table and figure use. Run: python3 geo_grid.py"""
import math
import random

CELL = 0.01   # degrees: about 1.1 km north-south, about 0.9 km east-west at latitude 37


def cell(lat, lon):
    return (math.floor(lat / CELL), math.floor(lon / CELL))


def build(drivers):
    index = {}
    for d, (lat, lon) in drivers.items():
        index.setdefault(cell(lat, lon), []).append(d)
    return index


def near(index, lat, lon, ring=1):
    cx, cy = cell(lat, lon)
    found = []
    for dx in range(-ring, ring + 1):
        for dy in range(-ring, ring + 1):
            for d in index.get((cx + dx, cy + dy), []):
                found.append(d)
    return found


def dist(a, b):
    """Distance in degrees, treating the small area as flat (good enough for the demo)."""
    return math.hypot(a[0] - b[0], a[1] - b[1])


# --- Geohash -------------------------------------------------------------------------------
B32 = "0123456789bcdefghjkmnpqrstuvwxyz"


def geohash(lat, lon, length):
    """Halve the longitude range, then the latitude range, and so on; every 5 bits make one character."""
    lat_r, lon_r = [-90.0, 90.0], [-180.0, 180.0]
    out, ch, bits, use_lon = "", 0, 0, True
    while len(out) < length:
        r, v = (lon_r, lon) if use_lon else (lat_r, lat)
        mid = (r[0] + r[1]) / 2
        ch <<= 1
        if v >= mid:
            ch |= 1
            r[0] = mid
        else:
            r[1] = mid
        use_lon = not use_lon
        bits += 1
        if bits == 5:
            out += B32[ch]
            ch, bits = 0, 0
    return out


def cell_degrees(length):
    """(width, height) of a geohash cell in degrees. Longitude gets the extra bit when 5 * length is odd."""
    total = 5 * length
    return 360 / 2 ** ((total + 1) // 2), 180 / 2 ** (total // 2)


def cell_km_at_equator(length):
    w, h = cell_degrees(length)
    return w * 111.32, h * 110.574      # km per degree of longitude and latitude at the equator


def bounds(gh):
    lat_r, lon_r, use_lon = [-90.0, 90.0], [-180.0, 180.0], True
    for c in gh:
        v = B32.index(c)
        for k in range(4, -1, -1):
            r = lon_r if use_lon else lat_r
            mid = (r[0] + r[1]) / 2
            if (v >> k) & 1:
                r[0] = mid
            else:
                r[1] = mid
            use_lon = not use_lon
    return lat_r, lon_r


def neighbours(gh):
    """The 3x3 block of cells around gh, north row first, west to east."""
    (la0, la1), (lo0, lo1) = bounds(gh)
    clat, clon = (la0 + la1) / 2, (lo0 + lo1) / 2
    w, h = cell_degrees(len(gh))
    return [[geohash(clat + dy * h, clon + dx * w, len(gh)) for dx in (-1, 0, 1)] for dy in (1, 0, -1)]


if __name__ == "__main__":
    rng = random.Random(3)
    drivers = {i: (37.0 + rng.random() * 0.5, -122.5 + rng.random() * 0.5) for i in range(50_000)}
    index = build(drivers)
    rider = (37.25, -122.25)
    cands = near(index, *rider, ring=1)
    truth = {d for d, p in drivers.items() if dist(p, rider) <= CELL}
    missed = truth - set(cands)
    print(f"{len(drivers):,} drivers; the grid looked at {len(cands)} candidates instead of all of them")
    print(f"drivers within one cell width (0.01 degrees): {len(truth)}; missed by the 3x3 search: {len(missed)}")
    assert len(cands) == 190 and len(truth) == 65 and not missed      # pinned for the lesson

    # Geohash checks.
    assert geohash(57.64911, 10.40744, 11) == "u4pruydqqvj"            # a widely published test vector
    sizes = {n: tuple(round(x, 2) for x in cell_km_at_equator(n)) for n in (4, 5, 6, 7)}
    print("geohash cell size at the equator, km (width, height):", sizes)
    assert sizes == {4: (39.14, 19.44), 5: (4.89, 4.86), 6: (1.22, 0.61), 7: (0.15, 0.15)}
    sf = geohash(37.77, -122.42, 6)
    grid = neighbours(sf)
    print(f"geohash of (37.77, -122.42), 6 characters: {sf}; 3x3 block: {grid}")
    assert sf == "9q8yy7"
    assert grid == [["9q8yyh", "9q8yyk", "9q8yys"],
                    ["9q8yy5", "9q8yy7", "9q8yye"],
                    ["9q8yy4", "9q8yy6", "9q8yyd"]]
    print("geo grid ok")
