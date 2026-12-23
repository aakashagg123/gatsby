# Location & geo services

*Part of [System design for the technical PM](./README.md)*

*Last reviewed: 2026-10 · Volatility: stable*

<!-- voice: human -->

Your food delivery app launches "restaurants near you" in a dense city (an invented example). In testing it was instant. On launch night it takes four seconds, because for every search the database measures the distance from the user to every restaurant it holds, then throws almost all of them away. The fix is not a faster database. It is an index that knows which restaurants are near each other before anyone asks.

Every feature that says "nearby", "around me" or "arriving in 6 minutes" rests on that kind of index. This lesson walks through three designs that use one. A proximity search finds places near a point. A nearby-friends feature streams live locations between people. A maps-like service draws the map, finds routes and estimates arrival times. All three are reference designs modelled on the topics of chapters in the *System Design Interview* books listed by ByteByteGo, "Proximity Service", "Nearby Friends" and "Google Maps", as [ByteByteGo's listing of the chapters](https://blog.bytebytego.com/p/system-design-interview-books-volume) names them. This lesson could not open the chapters themselves, so it attributes nothing in them to their authors. Every scale figure below is an assumption for teaching, not a fact about any real company. By the end you should be able to ask how your team finds nearby things, what radius it searches, and what happens at the edges of its grid.

## Proximity service

Assume 100 million daily active users searching 200 million businesses within a radius of 500 metres to 5 kilometres. Business data changes rarely and searches never stop, so the system is read-heavy. Results should come back in under 200 milliseconds. Those numbers are invented.

### Why an ordinary index does not help

Scanning all 200 million businesses for every search means the work grows with the size of the database, and at this scale that is hopeless. The usual database index, a B-tree, sorts on one value, and a location is two values, latitude and longitude. An index on latitude finds everything in a thin band around the world at that latitude, which is still far too much. What you need is a way to turn "near each other on a map" into "near each other in one sorted list".

### The options

| Approach | How it works | Pros | Cons |
|---|---|---|---|
| **2D range scan** | `WHERE lat BETWEEN x1 AND x2 AND lng BETWEEN y1 AND y2` | Simple | Two index scans intersected; slow at scale |
| **Even grid** | Divide world into equal-sized cells | Conceptually simple | Uneven data distribution (ocean cells empty, city cells overloaded) |
| **Geohash** | Encode lat/lng into a base-32 string; shared prefix = spatial proximity | Sortable, standard DB index, easy neighbor lookup | Edge cases at cell boundaries |
| **Quadtree** | Recursively subdivide space; split cells that exceed a threshold | Adapts to density | Usually built in memory; changes reshape the tree |
| **Google S2** | Project the six faces of a cube onto the sphere, then order cells along a Hilbert curve | Works on the sphere, and its geodesic edges have no special cases at the poles or the 180° meridian; levels 0 to 30 | More concepts to learn |
| **H3** | Cover the sphere with mostly hexagons (plus 12 pentagons at each resolution) in a hierarchy of resolutions | Hexagons have six neighbours at the same distance; the 12 five-sided pentagons have five | Hexagons do not split exactly into smaller hexagons |

This lesson's judgment is that geohash is a sensible first choice when your database already supports range queries on a string column, because it needs no new infrastructure. S2 and H3 earn their extra concepts when you need to work on the sphere rather than a flat map, want less variation in cell size than geohash gives at high latitudes, or analyse movement between cells. Geohash cell width shrinks with the cosine of latitude, as derived below, so its cells get ever narrower toward the poles. H3's resolution table puts its largest hexagon at about 1.2 times the smallest at resolution 0, rising to about 2 times at fine resolutions. S2's documentation says its projection is designed to make cells roughly the same size on the sphere. Neither page compares itself with geohash.

### How geohash works

Geohash halves the world again and again, alternating between longitude and latitude, and writes down one bit for each choice. The first bit says west or east half, the second says south or north half of that, and so on. Every five bits become one character from a 32-character alphabet.

```mermaid
flowchart TD
  WORLD["World<br/>geohash: (empty)"]
  WORLD --> W["West half<br/>bit: 0"]
  WORLD --> E["East half<br/>bit: 1"]
  W --> SW["Southwest<br/>bits: 00"]
  W --> NW["Northwest<br/>bits: 01"]
  E --> SE["Southeast<br/>bits: 10"]
  E --> NE["Northeast<br/>bits: 11"]
```

Three properties follow. Points that share a prefix lie in the same cell, so they are usually close, with a catch at the edges that the next section covers. A longer hash means a smaller cell. And "everything in cell `9q8yy7`" becomes a prefix search on an ordinary sorted index. A point in San Francisco, at latitude 37.77 and longitude −122.42, is `9q8yy7` at six characters.

The cell sizes follow from the bit split. Four characters are 20 bits, 10 for longitude and 10 for latitude, so a cell is 360° ÷ 2¹⁰ wide and 180° ÷ 2¹⁰ tall. The table converts those angles to kilometres at the equator. East-west widths shrink as you move toward the poles, by the cosine of the latitude. At San Francisco that factor is about 0.79, so a six-character cell is about 0.97 km wide there.

| Geohash length | Width at the equator | Height | Fits a search of about |
|---|---|---|---|
| 4 | 39.1 km | 19.4 km | a region |
| 5 | 4.9 km | 4.9 km | a city district |
| 6 | 1.2 km | 0.6 km | a neighbourhood |
| 7 | 153 m | 152 m | a block |

These sizes are derived from the bit counts, and `geo_grid.py` in `system-design/code/` computes and checks them.

### The edge problem: search nine cells

Two restaurants can sit 50 metres apart on either side of a cell boundary and share no prefix at all. So the search never looks at the user's cell alone. It looks at that cell and its 8 neighbours.

```mermaid
flowchart TB
  subgraph "9-cell query grid"
    direction LR
    NW["NW neighbor"] --- N["N neighbor"] --- NE["NE neighbor"]
    W["W neighbor"] --- C["Target cell<br/>(user's geohash)"] --- E["E neighbor"]
    SW["SW neighbor"] --- S["S neighbor"] --- SE["SE neighbor"]
  end
```

The nine cells cover every point within one cell's shorter side of the user, wherever the user stands inside the centre cell. So the radius picks the hash length. A 500-metre search fits six characters, whose cells are 0.6 km tall. A 5 km search does not fit five characters at San Francisco, where those cells are only about 3.9 km wide, so it needs four characters and many more candidates to filter. That is nine prefix lookups on an indexed column, followed by an exact distance check on what comes back.

### A cache keyed by cell

Businesses change slowly and searches are constant, so the design caches business IDs by cell in Redis, an in-memory key-value store.

- **Key:** `geohash:{precision}:{geohash_value}`, for example `geohash:6:9q8yy7`
- **Value:** the IDs of the businesses in that cell
- **Time to live:** hours, because locations rarely change
- **Updates:** when a business is added, moved or removed, recompute its cell and update that key

A search becomes 9 cache reads, one for each cell, then an exact distance filter on the results.

```mermaid
flowchart LR
  C[Client] --> LB[Load balancer]
  LB --> API[API servers]
  API --> RC[Redis cache<br/>geohash -> business IDs]
  API --> DB[(Business DB<br/>business details)]
  BG[Background worker] -->|"Rebuild cache<br/>on business changes"| RC
  DB -->|"Change stream"| BG
```

## Nearby friends

Now the points move. Assume 1 billion users, 100 million online at any time and 10 million sharing their location at once. Each sharing phone reports every 30 seconds, so the servers receive 10,000,000 ÷ 30 ≈ 333,333 location updates a second. The feature shows friends within 5 miles, and the average user has 400 friends. All of these numbers are invented.

### Why polling falls over

With plain requests, every phone would send its location and then ask "which of my friends are near me now?" every 30 seconds. Each of those 333,333 requests a second would trigger a lookup of hundreds of friends' locations, and most answers would be the same as last time. The work grows with friends times updates, and nearly all of it is wasted.

### Holding a connection open

So each phone keeps a **WebSocket** open, a connection that stays up so the server can push data at any time. The server keeps a map in memory from each user ID to that user's connection.

```mermaid
flowchart TD
  subgraph "WebSocket server 1"
    U1[User A connection]
    U3[User C connection]
  end
  subgraph "WebSocket server 2"
    U2[User B connection]
    U4[User D connection]
    U5[User E connection]
  end
```

When User A's phone reports a new location, the server should tell each of A's friends who is close enough. The trouble is that those friends are spread over many servers. Server 1 needs a way to tell Server 2 that A moved.

### A channel per user

The design gives each user a **pub/sub channel** in Redis, named after their user ID. Publishers write to a channel, and every subscriber to that channel receives the message. When User A comes online, A's server subscribes to the channels of all A's friends. When a friend reports a location, the friend's server publishes it to the friend's channel. A's server receives it, computes the distance, and pushes it to A only if the friend is within range.

```mermaid
sequenceDiagram
  participant A as User A<br/>(WS Server 1)
  participant R as Redis pub/sub
  participant B as User B<br/>(WS Server 2)

  Note over A,B: User A and User B are friends
  A->>R: Subscribe to channel:user_b
  B->>R: Publish to channel:user_b (lat, lng, ts)
  R->>A: Receive User B's location
  A->>A: Compute distance, push to User A if nearby
```

The subscriptions add up quickly. With 10 million sharing users each subscribed to 400 friends' channels, that is 10,000,000 × 400 = 4 billion subscriptions, far more than one Redis server should hold. The design spreads channels over a cluster of Redis servers with consistent hashing. A hash of the user ID picks the server for that user's channel, and adding a server moves only a small share of the channels. The [Core building blocks](./core-building-blocks.md) lesson gives the ideal share from Karger and colleagues' paper. Since Redis 7.0, Redis also offers sharded pub/sub, which assigns channels to cluster slots the same way it assigns keys.

Redis pub/sub keeps nothing. Its documentation describes at-most-once delivery: a message reaches a subscriber once or not at all, and a subscriber that is disconnected at that moment loses it for good. So the design also keeps the last known position of each active user in a separate cache, under `loc:{user_id}`, with a 10-minute expiry (the design's setting). A phone that comes online reads its friends' last positions from there instead of waiting for each friend's next update, and a lost message is corrected by the next report.

### Another way: one process per user

Erlang and Elixir offer a different shape. Each user is a lightweight process that holds its own state, and processes send messages to each other directly, even across machines. That replaces the Redis layer, at the cost of tying the team to that ecosystem. WhatsApp's engineering blog reported in January 2012 that it could push its systems past 2 million simultaneous Transmission Control Protocol (TCP) connections. It showed one FreeBSD machine with 24 logical central processing units (CPUs), reported as hw.ncpu 24, running Erlang with about 2.28 million open sockets. That is what one well-tuned machine handled in 2012, not what yours will.

## A maps-like service (reference design) {#google-maps}

The third design draws the map, finds routes and predicts arrival times. Assume global coverage for driving, transit, walking and cycling, with map tiles that load in well under a second and routes that react to live traffic. Every scale figure is invented.

### Flattening the planet

A screen is flat and the Earth is not. OpenStreetMap's tile scheme uses the **Web Mercator** projection. It wraps the sphere onto a cylinder and unrolls it. In the common zoom/x/y tile convention, which OpenStreetMap's [slippy map tilenames page](https://wiki.openstreetmap.org/wiki/Slippy_map_tilenames) describes, one square tile covers the world at zoom level 0. Each zoom level splits every tile into 4, so zoom N has 2^N × 2^N = 4^N tiles. Zoom 0 is 1 tile, and zoom 21 is 4²¹, about 4.4 trillion tiles. The projection stretches areas near the poles, which is why Greenland looks huge, but shapes stay recognisable at street scale, which is what navigation needs.

### Tiles drawn ahead of time

In that convention each tile has an address of zoom, x and y, and the four tiles under (x, y) at the next zoom are (2x, 2y), (2x+1, 2y), (2x, 2y+1) and (2x+1, 2y+1). The tile set is a quadtree, so a tile's address tells you its parent and children with simple arithmetic. In this design the tiles are drawn in advance and served as static images from a CDN (content delivery network).

```mermaid
flowchart LR
  C[Client] -->|"tile request:<br/>zoom/x/y.png"| CDN[CDN edge server]
  CDN -->|"cache miss"| TILE[Tile render service]
  TILE --> MAPDB[(Map data store)]
  CDN -->|"cache hit"| C
```

The design assumes traffic is very uneven. Most people look at a handful of cities, so those tiles stay in the edge caches, while remote tiles are fetched rarely and a slow first load there is acceptable. Roads change on a scale of days or weeks, so tiles can be cached for a long time. That last point is also the design's weak spot, as the failure list shows.

### Routing: levels and shortcuts

A road network for a continent has millions of junctions, and searching all of them for every route is too slow. The design stacks the road network in levels, with local roads at the bottom, then arterial roads, then highways, each cut into tiles.

```mermaid
flowchart TD
  L0["Level 0: Local roads<br/>Small tiles, full detail"]
  L1["Level 1: Arterial roads<br/>Medium tiles, major roads only"]
  L2["Level 2: Highways<br/>Large tiles, highways and expressways"]
  L0 -->|"Connect to higher level<br/>at tile boundaries"| L1
  L1 -->|"Connect to higher level<br/>at tile boundaries"| L2
```

A long route goes up and down the levels. It uses local roads from the start to the nearest highway, highways for most of the distance, and local roads again near the end. The search only needs full detail near the two ends.

Two search methods matter here. **A\*** is Dijkstra's shortest-path search with a hint. It tries roads that head toward the destination first, using the straight-line distance as a guide. **Contraction hierarchies**, presented by Robert Geisberger, Peter Sanders, Dominik Schultes and Daniel Delling at the 7th International Workshop on Experimental Algorithms (WEA), do the hierarchy automatically. Before any query, they rank every junction by importance and remove the least important one at a time. Each time a junction is removed, they add a **shortcut edge** between its neighbours wherever the shortest path ran through it. The graph keeps every original road and gains shortcuts. A query then searches from both ends at once and only ever climbs toward more important junctions, so it touches a tiny part of the map. On a Western Europe road network of about 18 million junctions, the paper reports queries well under a millisecond on one core of a 2.0 GHz Opteron processor. It also reports that the data structure for computing distances needed less space than the input graph. The cost is the preprocessing, which has to be redone, or patched, when travel times change.

### Phones send location in batches

A phone's Global Positioning System (GPS) receiver can give a fix every second in this design, but sending each one would drain the battery and waste data. So the client collects readings and sends a batch every 15 to 30 seconds, or sooner when the phone has moved a lot. Each reading keeps its own timestamp, so the server can rebuild the path. These intervals are the design's settings.

### Arrival times from everyone's speeds

The estimated time of arrival (ETA) comes from what all the other navigating phones are doing right now.

```mermaid
flowchart LR
  CLIENTS["Millions of<br/>navigation clients"] -->|"GPS batches"| INGEST[Ingestion service]
  INGEST --> KAFKA[Kafka / stream processor]
  KAFKA --> AGG["Traffic aggregation<br/>(per segment, per 5-min window)"]
  AGG --> GRAPH["Routing graph<br/>edge weight update"]
  GRAPH --> ETA["ETA computation<br/>for new route requests"]
```

Navigating phones report where they are and how fast they move. A stream processor averages speeds for each road segment over 5-minute windows, a setting in this design, and writes them into the routing graph as edge weights. New routes and arrival times use those weights. The loop gets better as more people use it, which is also why it is weakest where few people drive. It carries a privacy cost too: the service is collecting a stream of where its users are.

## Worked example: 190 candidates instead of 50,000

*An invented example: the drivers are seeded random points, and every result is script output from `geo_grid.py` in `system-design/code/`.*

Spread 50,000 drivers over a square half a degree on a side near San Francisco's latitude, about 56 km north to south and 44 km east to west. Cut it into cells 0.01 degrees on a side, about 1.1 km tall and 0.9 km wide at that latitude. A rider in the middle asks for drivers within 0.01 degrees, measured as if the small area were flat. In kilometres that is not a circle but an oval, reaching about 1.11 km north or south and 0.89 km east or west. The 3 by 3 search looks at 190 candidates instead of 50,000, which is 0.38% of the drivers. Exactly 65 drivers are within range, and the search misses none of them. The figures hang together. 50,000 drivers over 50 × 50 = 2,500 cells is 20 a cell, so nine cells should hold about 180. A circle with a radius of one cell covers about 3.14 cells, which should hold about 63 drivers.

A square grid has one quirk worth knowing. A cell's corner neighbours are farther away than its side neighbours, so a ring of cells is a poor stand-in for a circle. Uber's H3 documentation makes the comparison. Squares have 8 neighbours at two different distances, and hexagons have 6 neighbours all at the same distance, which it says "allows for simpler analysis of movement".

## Delivery routing

A delivery company must plan routes for many vans from a list of addresses. That is the **vehicle routing problem**. Speaking generally, it is a hard optimisation problem with no known fast exact method for large cases, so real systems use heuristics and optimisation solvers, under constraints such as delivery windows, van capacity, driver hours and traffic. Planning happens in batch before the vans leave, using predicted travel times. During the day, a driver app shows the stops, live tracking and proof of delivery, and the plan is adjusted for failed deliveries, traffic and new orders. On the customer side, models estimate the promised delivery time.

The script `vrp.py` in `system-design/code/` shows why heuristics help (script output, invented stops). It places 40 stops in a 20 km square. A nearest-neighbour tour, which always drives to the closest unvisited stop, is 116.0 km. Repeated 2-opt passes, which reverse a stretch of the tour whenever that makes it shorter and stop when no reversal helps, bring it to 103.0 km, 11.2% shorter. Real solvers add constraints and much stronger search, and the pattern is the same: build a quick plan, then improve it.

## From the show

Anuj Rathi, introduced in his episode as a former senior vice president (SVP) of product and growth at the Indian food delivery company Swiggy, gave an example of the choices a product team faces. In his hypothetical, 1,000 customers are at the app's door but there are only 500 users to serve them, and he lists the options:

> "should I apply surge or should I change, remove or reduce the radius of delivery or should I apply delivery fees or should I re-rank? How do you choose that?"
> — Anuj Rathi, [*How Swiggy Went From 30K to 1 Million Orders Per DAY With Fmr SVP of Product + Growth, Anuj Rathi*](https://www.youtube.com/watch?v=uq68g8iROWk), The Growth Podcast, around 24:13

That is his example of a hard product choice, not a general rule. It makes a point this lesson's diagrams hide, though. The search radius is not only an engineering setting. It is a product lever that sits beside price, fees and ranking. Shrinking it changes which restaurants a customer sees and how far riders travel. Because the radius also picks the geohash length and the number of candidates, a team that wants to pull that lever during a rush needs an index that can change radius cheaply.

## The tradeoffs, with their costs

- **Geohash against S2 or H3:** Geohash runs on the database you already have, and you pay with distorted cells near the poles and awkward edges. S2 and H3 keep cell sizes within a narrower range than geohash at high latitudes, and you pay with a new library and new concepts for the team.
- **A small radius against a large one:** A small radius keeps queries cheap and delivery times short, and you pay with fewer choices for the customer. A large radius shows more, and you pay with more candidates to filter and longer trips.
- **Pushed locations against polling:** Open connections deliver moves at once, and you pay with stateful servers to run, balance and restart.
- **Redis pub/sub against a durable stream:** Pub/sub is simple and fast, and you pay with lost messages whenever a subscriber blinks. A durable stream keeps them, and you pay with more storage and more moving parts.
- **Precomputed shortcuts against plain search:** Contraction hierarchies make queries fast, and you pay with preprocessing that must be redone or patched when travel times change.
- **Pre-drawn tiles against drawing on demand:** Pre-drawn tiles are cheap to serve, and you pay with stale maps until the re-render catches up.

## Under the hood

The file is `system-design/code/geo_grid.py`. Its `near` function finds the rider's cell and gathers the drivers in that cell and the 8 around it. A plain grid stands in for geohash, S2 or H3, and the idea is the same.

```python
def near(index, lat, lon, ring=1):
    cx, cy = cell(lat, lon)
    found = []
    for dx in range(-ring, ring + 1):
        for dy in range(-ring, ring + 1):
            for d in index.get((cx + dx, cy + dy), []):
                found.append(d)
    return found
```

The same file has a short geohash encoder. It halves the longitude range, then the latitude range, and turns every five bits into a character. It checks the result against a commonly quoted test value, taken from the [Wikipedia geohash page](https://en.wikipedia.org/wiki/Geohash), a secondary source: the point (57.64911, 10.40744) gives the 11-character geohash `u4pruydqqvj`, which the script asserts. It also computes the cell sizes in the table above and the nine cells around `9q8yy7`.

## Where it goes wrong

- **Only the centre cell is searched.** A business 50 metres away across a boundary never appears. Always search the 8 neighbours too.
- **The radius outgrows the cell.** Someone widens the search to 5 km but the code still uses six-character cells, so results quietly thin out beyond about 0.6 km.
- **A WebSocket server crashes.** Thousands of users reconnect at once, re-subscribe to every friend's channel and reload their friends' positions. Plan for that burst.
- **Pub/sub drops a message.** A subscriber was disconnected for a moment and the update is gone. The location cache catches it up, but the map is stale until the next report.
- **The phone's location is off.** The US government's GPS site says GPS-enabled smartphones are typically accurate to within 4.9 metres under open sky, and worse near buildings, bridges and trees. In a dense city a friend can appear on the wrong street.
- **Traffic data lags.** If the speed pipeline falls behind, arrival times use old weights, and the error is worst right after an accident, when it matters most.
- **Tile re-rendering backs up.** A map data update means many tiles to redraw. If the render pipeline cannot keep up, users see stale roads for days.
- **One cell gets hot.** A stadium at the end of a match puts thousands of users in one cell, and that cache key becomes a hot spot. Split hot cells into smaller ones or copy the key.

## What to do next

- [ ] Ask your team: "Which spatial index do we use, what cell size, and what is the largest radius it covers without missing results?"
- [ ] Check that every search covers the 8 neighbouring cells, and that the hash length follows the radius.
- [ ] Decide who owns the search radius. If it is a product lever, as Rathi's list of options suggests, make sure it can change at runtime.
- [ ] For live locations, ask how lost pub/sub messages are corrected, and how long a friend's position can be stale.
- [ ] Ask how often tiles are re-rendered after a map data change, and how users see the delay.
- [ ] Ask what happens to arrival times when the traffic pipeline falls behind.
- [ ] Test with phones indoors and between tall buildings, not only in open sky.

## Related lessons

- [Core building blocks](./core-building-blocks.md) covers consistent hashing for spreading pub/sub channels, and key-value stores for the location cache.
- [Real-time systems](./real-time-systems.md) covers WebSocket connection management in the chat design.
- [Data infrastructure](./data-infrastructure.md) covers the stream processing behind traffic aggregation.
- [Storage and sync](./storage-and-sync.md) uses long polling for change notices, an alternative to WebSocket.
- [Latency, scale and performance](../technical-product-sense/latency-scale-performance.md) explains latency budgets from the product side.
- [Social and media systems](./social-and-media-systems.md) has a short take on delivery routing.

## Sources

- Robert Geisberger, Peter Sanders, Dominik Schultes and Daniel Delling, [*Contraction Hierarchies: Faster and Simpler Hierarchical Routing in Road Networks*](https://ae.iti.kit.edu/1536.php), 7th International Workshop on Experimental Algorithms (WEA), as of 2026-12-17. No opened page states the year, so none is given here. It covers nodes contracted in order of importance, with shortcut edges replacing paths through them, and bidirectional queries that only climb. It also gives the Western Europe network of 18,029,721 nodes, query times in microseconds in Table 1, and the negative space overhead. The venue is from the authors' [talk slides](https://ae.iti.kit.edu/1537.php).
- Uber Technologies, [H3 documentation](https://h3geo.org/docs/), as of 2026-12-17: "developed to address the challenges of Uber's data science needs". The [aggregation page](https://h3geo.org/docs/highlights/aggregation) compares neighbour counts and distances for triangles, squares and hexagons. The [indexing page](https://h3geo.org/docs/highlights/indexing) notes that hexagons do not cleanly subdivide.
- Uber Technologies, [H3 core library overview](https://h3geo.org/docs/core-library/overview), as of 2026-12-18: every resolution contains exactly 12 pentagons, one centred on each icosahedron vertex. That a five-sided cell has five neighbours is this lesson's geometry, not a quote from the page.
- Uber Technologies, [H3 table of cell statistics across resolutions](https://h3geo.org/docs/core-library/restable), as of 2026-12-18: cell area varies with position relative to the icosahedron vertices; the largest hexagon is about 1.21 times the smallest at resolution 0 and about 1.99 times from resolution 8 on.
- Google, [S2 cell hierarchy](https://s2geometry.io/devguide/s2cell_hierarchy) and [S2 overview](https://s2geometry.io/about/overview), as of 2026-12-17 (cell hierarchy page re-read 2026-12-18 for the transformation meant "to make the cells roughly the same size on the sphere"): the six cube faces projected onto the sphere, the Hilbert-curve ordering, levels 0 to 30, spherical projections, and geodesic edges with no special cases near the poles or the 180° meridian.
- Redis, [Redis Pub/sub](https://redis.io/docs/latest/develop/pubsub/), as of 2026-12-17: at-most-once delivery, messages lost when a subscriber cannot handle them, and sharded pub/sub from Redis 7.0.
- WhatsApp, [*1 million is so 2011*](https://blog.whatsapp.com/1-million-is-so-2011), 6 January 2012, as of 2026-12-17: "over 2 million tcp connections", and machine output showing 2,277,845 open sockets on a host with 24 logical CPUs (hw.ncpu 24) running FreeBSD 8.2 and Erlang R14B03.
- US government, [GPS accuracy](https://archive.gps.gov/systems/gps/performance/accuracy/), archived gps.gov page, as of 2026-12-17: smartphones typically within 4.9 m under open sky, worse near buildings, bridges and trees. The site says its contents have not been updated since February 2025.
- Wikipedia, [*Geohash*](https://en.wikipedia.org/wiki/Geohash), secondary source, as of 2026-12-18: the example point 57.64911, 10.40744 and its hash `u4pruydqqvj`, used only as a test value.
- OpenStreetMap Wiki, [*Slippy map tilenames*](https://wiki.openstreetmap.org/wiki/Slippy_map_tilenames), as of 2026-12-18: one tile for the world at zoom 0, 2^n × 2^n tiles at zoom n, and the subtiles 2x,2y; 2x+1,2y; 2x,2y+1; 2x+1,2y+1. It describes a common convention, not a formal standard.
- Geohash cell sizes, the tile counts (4^N) and the San Francisco geohash are derived by arithmetic, and `system-design/code/geo_grid.py` checks them.
- *System Design Interview* books, as listed by ByteByteGo: the "Proximity Service", "Nearby Friends" and "Google Maps" chapters, whose topics the three reference designs are modelled on. The chapter titles are from ByteByteGo's [listing of the books' chapters](https://blog.bytebytego.com/p/system-design-interview-books-volume), as of 2026-12-18. The chapters themselves could not be opened for this revision, and the lesson takes no facts from them. The scale figures and settings are the designs' assumptions.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its [licence](https://github.com/aakashg/growth-podcast-transcripts/blob/main/LICENSE). The transcript text is machine-made and the quotes have not been checked against the audio.
- The opening is an illustration, not a real event. The worked example's results are script output from `system-design/code/geo_grid.py`, and the routing figures are script output from `system-design/code/vrp.py`.
