# Navigation cost and progress

Modified by `pi-games` from `awesome-gamedev-agent-skills`'s pathfinding
reference. See the package's [third-party notices](../../../THIRD_PARTY_NOTICES.md)
for the pinned source.

Prefer the project's existing navmesh or grid. Use a graph of valid body
transitions, not just visually empty tiles. Include clearance, one-way edges,
or climb/jump reach where supported by the controller.

## Select a lower bound for A*

Use finite, nonnegative edge costs. Let `dx` and `dy` be absolute grid-axis
distances. For A* to return the cheapest route, the heuristic must not
overestimate the remaining cost.

| Moves                                 | Lower bound with uniform costs                    |
| ------------------------------------- | ------------------------------------------------- |
| Four axes, unit cost                  | Manhattan: `dx + dy`                              |
| Eight directions, diagonal costs `√2` | Octile: `dx + dy + (sqrt(2) - 2) * min(dx, dy)`   |
| Eight directions, unit diagonal cost  | Chebyshev: `max(dx, dy)`                          |
| Arbitrary weighted links or shortcuts | Use a proven bound, or `0` (Dijkstra's algorithm) |

Scale the bound by the cheapest applicable terrain multiplier, not by an
average. If any link violates the assumed topology (for example, a cheap
teleport), use a bound that accounts for that link. Otherwise use `0`.

## Keep the graph and traversal in agreement

- Push queue entries by `g + h` with a stable tie breaker. Improve `g` and the
  predecessor when a cheaper route is found. Skip obsolete queue entries. Allow
  improved nodes to re-enter the queue. Accept the goal when it is popped with
  its current best cost, not when first discovered.
- In a tile world where bodies cannot squeeze through corners, require both
  orthogonal neighbors to be open before crossing diagonally. Verify the
  engine's default, including body radius and all off-grid movement links.
- Return a distinct no-route outcome. If the world has stable connected
  regions, reject impossible requests early. Bound expansions in large or
  dynamic worlds. A budget exhausted before the search finishes is not proof
  that no route exists.
- Compare cost, not path identity, against Dijkstra. Assert every returned edge
  is legal. Include reachability, a cheaper weighted detour, a blocked
  diagonal, and start-equals-goal. Inspect corners in play with the actual
  body attached: an optimal path for a point can still be unusable for an NPC.
