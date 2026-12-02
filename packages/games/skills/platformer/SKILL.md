---
name: platformer
description: Design or tune 2D platformer jumps, coyote time, jump buffering, variable jump height, wall jumps, one-way platforms, and checkpoints. Use when jumping between surfaces is the core verb or a jump feels floaty, sticky, or late.
license: Apache-2.0
---

# Platformer

Modified by `pi-games` from `awesome-gamedev-agent-skills`. See the package's
[third-party notices](../../THIRD_PARTY_NOTICES.md) for the pinned source.

Prove one readable jump route before adding a movement variant. Inspect the
controller, input adapter, fixed tick rate, collision shape, world units, and
axis direction. Keep input collection outside the controller and jump
eligibility inside it. Do not adjust the renderer to make a missed press look
like a successful jump.

## Tune against measurable targets

For height `h` and time to apex `t`, use rise gravity `2h / t²` and launch speed
`2h / t`. The launch velocity is negative with down-positive Y. At a constant
rise gravity these formulas give a continuous approximation. The actual peak
depends on fixed-step integration, collision, and any extra apex behavior.
Measure actual height, time to peak, tap height, airtime, and reach at relevant
run speeds. Start around 3.5 tiles and 0.35 s to apex for a brisk jump, then set
values for the game. Do not treat these starting points as acceptance limits.

- If the jump floats, test shorter time to apex, stronger fall gravity, or a
  higher terminal fall speed separately. Keep the collision timestep and
  displacement appropriate for thin platforms. Select `physics-tuning` if
  the defect remains at the collision or integration layer.
- For variable height, choose release-cut (reduce upward velocity once on
  release), capped sustain while held, or stronger rise gravity after release.
  Do not stack them by default. End the ascent on a real ceiling collision.
  Add apex hang only if measurements and play support it.
- Size mandatory gaps from measured reach with margin. Optional routes can
  use tighter limits. Teach a mechanic safely before requiring it. If putting
  multiple routes in a level, test checkpoints, recovery and required gates,
  not only the longest jump.

## Resolve the jump on the fixed tick

1. Capture press edges between ticks in the input adapter. Track held state
   independently. The jump controller records the latest press tick and last
   eligible grounded tick. Convert grace durations to ticks once and define the
   inclusive boundary. Rough starting points: 0.1 s of coyote time (jump after
   leaving a ledge) and 0.1–0.15 s for a press shortly before landing.
2. On a valid ground or coyote jump, consume the press and invalidate the launch
   opportunity before moving the body. Refresh eligibility from valid standing
   contact only, never from stale contact while leaving the ground. If a
   buffered press was already released, start with the short-hop launch.
3. For optional wall or air jumps, define priority and reset rules. For example,
   resolve ground/coyote, then wall, then air. Resolve each press at most once.
   Handle wall-jump steering lock without blocking unrelated inputs.
4. Apply gravity, fall cap, and collision in the target controller. If adding
   ceiling corner correction, try the smallest clearance offset first. Use the
   body's sweep/overlap rules and a small distance cap. Do not bypass a solid
   ceiling or teleport through a thin obstacle.
5. If the game uses one-way platforms, allow contact only from the intended
   side. During drop-through, suppress the specific platform until clear, then
   restore collision. If the body inherits a platform's velocity, add it once.

For comparison with the analytic arc, inspect the target's integration order.
If velocity updates before motion, the rising step tends to undershoot by about
`launchSpeed * dt / 2` even at a fixed rate. Tune against the measured arc. Change
the integrator only if the specified motion needs it and collision semantics
support the change.

## Verify on the actual controller

Record tick, position, vertical velocity, held input, grounded state, and any
jump or collision result. Replay a tap and a hold, a press just before landing,
a buffered tap released before landing, and presses on both sides of coyote
expiry. Test a real ceiling corner, a one-way platform or a moving platform
where present, and death/respawn with no stale buffered jump. Repeat at
multiple render rates without changing the simulation timestep. Then play the
jump and reset route at the target device settings.
