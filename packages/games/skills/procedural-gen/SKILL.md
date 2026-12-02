---
name: procedural-gen
description: Design or verify seeded game maps, dungeons, terrain, tile constraints, and loot tables. Use for reproducible layouts, waves of generated content, unreachable exits, or unfair seeds. Not for hand-authored pacing or NPC pathfinding.
license: Apache-2.0
---

# Procedural generation

Modified by `pi-games` from `awesome-gamedev-agent-skills`. See the package's
[third-party notices](../../THIRD_PARTY_NOTICES.md) for the pinned source.

Make one seed produce a playable result in the target game before expanding
the algorithm. Decide which properties every result must satisfy and which
properties should vary. Keep the generator independent of rendering and input.

## Choose the simplest generator

| Need                         | Start with                                                 |
| ---------------------------- | ---------------------------------------------------------- |
| Rooms and corridors          | Place rooms with bounded retries, then connect their graph |
| Organic caves                | A bounded random walk or seeded cellular smoothing         |
| Tile adjacency constraints   | Wave function collapse with bounded search                 |
| Continuous terrain or biomes | Seeded noise fields and explicit scale/thresholds          |
| Weighted item drops          | A weighted choice, or a bag/pity rule for bounded droughts |

Read [generation patterns](references/generation-patterns.md) for map
connectivity, tile propagation, terrain fields, or distribution control.

## Make the seed a replay contract

1. Pass an explicit seeded random stream. Never use global randomness inside
   generation. Derive independent streams from stable stream IDs (layout, loot,
   decoration, chunk coordinates), so extra draws in one do not change another.
2. If a seed is shared or saved, record the generator version and inputs with
   it. Use stable iteration and deterministic tie-breaking. If cross-runtime
   replay is required, pin and test the PRNG's sequence, unsigned arithmetic,
   integer sampling, and numeric behavior on each target. Do not assume JS and
   Rust libraries agree for the same seed. Otherwise store generated data if
   replay after an algorithm upgrade is required.
3. Generate plain data: tiles, room links, spawn points, exits, loot. Apply
   validation after all changes that affect traversal. Check that the spawn is
   safe and can reach the exit with the intended movement rules. For locks,
   carry acquired key state in the reachability check. A floor-only flood fill
   can report a route that the player cannot take.
4. Bound generation attempts and retries. Record the base seed, attempt or
   derived seed, and rejection reason. If attempts are exhausted, return an
   explicit error or an agreed playable fallback, not a partial map.

## Verify reproducibility and variety

Pick named seeds for iteration. Use an independently run seed sweep for the
invariants, including small maps and difficult constraints. For example, run
200 seeds twice in separate processes. Report failures by seed and reason,
retry counts, distinct results, and useful distributions such as path length or
floor fraction. Matching digests verify replay of canonical output, not gameplay
quality. Play a sample of the results and replay any unfair seed in the actual
game. If traversal or pacing is the concern, select `level-design` only for
that separate job.
