---
name: game-ai
description: Design or debug gameplay NPC decisions, perception, patrol/chase, steering, A* navigation, and crowds. Use for stuck agents, corner oscillation, unfair detection, or choosing an AI decision model. Not for language models or rigid-body tuning.
license: Apache-2.0
---

# Game AI architecture

Modified by `pi-games` from `awesome-gamedev-agent-skills`. See the package's
[third-party notices](../../THIRD_PARTY_NOTICES.md) for the pinned source.

Start with a runnable NPC encounter. Define what the NPC can sense, what it
can decide, and how the player can tell. Inspect the existing controller,
collision, navmesh or grid, and navigation API. Extend the existing stack.
Do not add an AI framework to get one guard to patrol and investigate.

## Separate the layers

| Layer    | Owns                                           | Produces                            |
| -------- | ---------------------------------------------- | ----------------------------------- |
| Perceive | Sensing and memory at a bounded cadence        | Seen/heard facts, last known target |
| Decide   | Behavior and transitions driven by those facts | An intent, such as approach a point |
| Path     | A route over traversable space                 | Waypoints or no-route result        |
| Steer    | Follow the route and avoid local obstacles     | Preferred movement for the body     |
| Animate  | Read simulation state                          | A visible signal, not a second body |

A flat finite-state machine fits a few explicit states. Use hierarchical states
for shared exits such as stun or defeat. Use a behavior tree for reusable,
interruptible priorities, utility scores for graded trade-offs, and goal-oriented
action planning only when the game needs emergent sequences of actions. Keep
transition rules in one place. Enter the initial state through the normal
transition path and apply at most one queued transition per update.

## Make perception and movement predictable

- Sense cheap to expensive: range, field of view, then occlusion. Stagger
  expensive sensor work. Decisions consume recent observations, not a second
  set of raycasts or the target's live position after losing sight. Have the
  NPC visit the last known point before searching or returning to patrol. Add
  telegraphing and a playtested reaction delay for readable difficulty.
- Use different thresholds for acquiring and losing the target. If the agent
  flips states around a threshold, measure transitions and add hysteresis or
  minimum dwell time without hiding legitimate interrupts.
- Use the coarsest traversable graph that works. Repath on meaningful goal
  movement, invalidation, or a bounded retry. Stagger searches and avoid running
  A* every render frame. For many agents with one stable goal, measure whether a
  shared flow field is cheaper. Retain local avoidance for dynamic neighbors.
- Advance waypoints based on reachable distance per step without skipping
  blocked segments. If preferred motion and avoidance cancel, prioritize safe
  motion and use remaining speed for following. Let only one system apply body
  movement. If progress stalls, make a bounded repath and fall back to another
  goal or explicit failure. Do not let the same request loop indefinitely.

Read [navigation](references/navigation.md) when selecting an A* cost model,
checking diagonal rules, or debugging slow and unreachable paths.

## Verify with a scripted encounter

Replay patrol → acquire → lose sight → investigate → recover. Record the sensed
facts, state transitions, path changes, and progress. Include an occluded target
and an obstructed route. If the pathfinder changes, compare route costs and
unreachable cases against Dijkstra on known and seeded maps. Draw the path and
sight cone in the playable scene, then verify players can read the behavior
without debug overlays. If scaling to crowds is part of the task, measure
sensing and path work at the target population.
