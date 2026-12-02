# Generation patterns

Modified by `pi-games` from `awesome-gamedev-agent-skills`'s dungeon and noise
references. See the package's [third-party notices](../../../THIRD_PARTY_NOTICES.md)
for the pinned source.

## Rooms, caves, and connectivity

- Place rooms with minimum spacing and a retry budget. Connect a spanning tree
  on the room graph, then add a few measured loops. For structured layout,
  recursively split only axes long enough for two valid partitions. Join sibling
  regions as recursion unwinds. A graph edge is not proof that the corridor
  really connects walkable space after carving.
- A bounded cardinal random walk produces connected caves. Reject impossible
  target coverage up front, including space reserved for borders. If a
  cellular pass smooths cave walls, read each iteration from the previous
  complete grid. Smoothing can split regions. Recheck gameplay reachability.
- Check with player movement edges. If movement includes jump or drop edges,
  validate direction and measured reach. If the game has one-use keys, consume
  them in the search model. If the result fails, reconnect relevant regions or
  retry under an explicit budget and repeat the checks.

## Tile adjacency

In the simple tiled model, start each cell with a domain of allowed tiles.
Propagate fixed boundary and initial constraints. Choose an undecided cell with
fewest options, break ties deterministically or with the seeded stream, pick a
tile by weight, and propagate from that cell. For each relevant neighbor,
intersect its domain with the tiles supported by any remaining choice here.
Queue domain changes until no domain shrinks. An empty domain is a
contradiction. Backtrack or retry within a fixed budget. Confirm directional
rules agree in both directions, and validate singleton and boundary cases too.
Satisfying tile adjacency does not guarantee a connected map.

## Terrain, biomes, and loot

- Use frequency for feature size and amplitude for how loudly each layer
  contributes. Sum octaves with increasing frequency and decreasing amplitude,
  normalize by the amplitude sum, and know the source noise range. If Perlin
  samples are flat, check whether the positions land on lattice points.
- Use separate seeds or fixed offsets for fields such as elevation and moisture.
  View each field and its combined biome map. For chunks, sample the same world
  coordinates on both sides of a seam. Verify borders and negative coordinates.
- For weighted picks, reject negative, nonfinite, or all-zero weights. Draw from
  the nonzero total and choose the first cumulative boundary above the draw.
  A probability does not bound a player's longest streak. Use a shuffled bag
  for a fixed composition per cycle or an explicit pity rule for a maximum
  drought. Verify both the intended distribution and replay from the seed.
