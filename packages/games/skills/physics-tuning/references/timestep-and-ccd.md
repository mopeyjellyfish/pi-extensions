# Fixed timestep, interpolation, CCD, and stability

Read the loop and evidence recipe for scheduling, catch-up, or interpolation
work. The later sections cover collision and solver tuning.

## Why a fixed timestep

The solver advances the game clock by a constant `dt`. Rendering can happen
at a different rate. Integration, contact detection, and constraints can
change behavior with step size. Do not feed display-frame intervals to the
solver, or use a shorter step just to empty the time accumulator.

## Schedule whole ticks and carry the fraction

If the engine already owns fixed stepping, use its physics callback and
interpolation settings. Do not schedule a second physics loop. For a custom
loop, decide `dt`, a per-frame step cap, and an overload policy first.

1. Start both render snapshots at the initial state. On the first display
   callback, establish the frame clock baseline rather than adding a delta.
2. Add elapsed frame time in seconds to the accumulator. While at least one
   tick is due and the budget permits, preserve the current snapshot as
   previous, simulate exactly `dt` with the inputs for that tick, capture the
   new current snapshot, and subtract `dt`. Zero steps on a frame is normal.
3. If less than one tick remains, carry that fraction into the next frame.
   For example, with a 20 ms tick and frame intervals of 14, 14, and 32 ms,
   run 0, 1, and 2 steps, leaving 14, 8, and 0 ms. If the cap leaves whole
   ticks outstanding, that is **time debt**, not an interpolation fraction.

Use the browser's `requestAnimationFrame` timestamp to measure display
intervals, converting milliseconds to seconds once. It reflects the display's
cadence, not a 60 Hz contract. Background callbacks commonly stop. Detect
visibility changes and long gaps. Rebase the frame clock on return. Do not
replay every missed display callback or send an oversized step to the solver.

## Budget catch-up and choose what happens to debt

Pick a cap from measured on-device cost. A tick budget of `dt` is not a
target cost. Leave headroom for rendering, input, and temporary catch-up.
If stepping costs as much wall time as it advances in simulation time, more
steps increase the next frame's debt. Track tick costs and cap hits instead
of automatically raising the cap. Reduce cost or change the tick budget with
evidence if overload is sustained.

- **Offline:** A hitch can leave a bounded number of whole ticks to catch up.
  Beyond the bound, explicitly pause or drop elapsed wall time and let the
  simulation run slow relative to the clock. Retain the fractional remainder
  unless intentionally restarting the clock after a pause. Count discarded
  time. Do not advance the simulation's tick ID for time you did not simulate.
- **Online:** The local render or prediction clock can fall behind. Do not
  discard authoritative ticks, fabricate historical inputs, or stretch `dt`.
  Catch up within the agreed window. Otherwise stop stale prediction and
  resync from an authoritative state or use the session's recovery protocol.
  Deterministic lockstep needs a checkpoint, a coordinated pause, or rejoin,
  not a local reset of the shared timeline. On return from a suspended tab,
  check freshness before resuming. Treat server overload as a simulation or
  capacity issue, not a reason to skip authoritative steps.
- **Display with debt:** Do not pass `accumulator / dt` as an interpolation
  factor if whole ticks remain. Hold the latest valid pose or use the target's
  explicit resync presentation until the timeline can interpolate again.

## Render interpolation

Drawing only the latest completed physics pose can stutter as display and
physics ticks drift past one another. At draw time, blend positions linearly
and blend orientations along the shortest rotation path. Start at the previous
pose for `alpha = 0` and approach the current pose as `alpha` approaches `1`.

In steady state, `alpha = remainder / dt` and rendering samples one physics
tick behind the clock admitted to the simulation. At 60 Hz that is about
16.7 ms of deliberate delay. It is not a measure of total input latency.
Never feed the interpolated pose back into collisions or authoritative state.
Prefer the engine's built-in interpolation. Apply it only once per transform.
On a teleport, respawn, or authoritative reset, set both snapshots to the
new pose, or use the engine's interpolation reset, so drawing does not slide
through the discontinuity.

## Distinguish the rates

A **simulation tick** advances authoritative gameplay and selects its input.
A **solver substep** divides that tick into smaller intervals for contacts and
joints. For example, current Box2D takes `timeStep` and `subStepCount` in
`b2World_Step`: a 60 Hz step with four substeps still advances `1/60` s and
does not run gameplay four times. Substeps are also distinct from repeated
constraint iterations. More substeps cost CPU and do not substitute for a
measured CCD test. A **network tick or send rate** is a protocol cadence and
need not match the solver or display. Do not tie it to `requestAnimationFrame`.

## Verify the timing contract

1. Run the real fixed step headless with identical initial state and a
   recorded input stream indexed by simulation tick. Drive it with virtual
   30, 60, and 144 Hz display schedules. Compare completed tick IDs, gameplay
   events, and state at matching ticks. Assert exact hashes only if exact replay
   is a requirement. Otherwise name the allowed numeric tolerance.
2. Add a fractional-frame sequence, a hitch that reaches the cap, and a
   multi-second suspend/resume. Record frame interval, steps per frame, tick ID,
   fractional remainder, outstanding whole ticks, dropped time or resync,
   and interpolation factor. Assert constant `dt`, the step cap, fraction carry,
   and the chosen offline or online recovery. Verify no stale lerp after reset.
3. At the target scene load and on a target device, report median and p95 tick
   cost, peak work per frame, and cap-hit frequency. Observe smooth motion at a
   display rate unrelated to the tick rate. For a browser, verify a real tab
   suspend and return as well as the virtual-clock test.

Fixed `dt` removes a source of variation, not all variation. If exact replay
matters, control initial state, input ordering, random streams, iteration and
creation order, and numeric/build differences. Verify replay across the builds
and platforms that must agree. Even a deterministic physics library does not
make the rest of a game deterministic.

Sources for these distinct concerns: [Gaffer on Games: Fix Your Timestep!](https://gafferongames.com/post/fix_your_timestep/)
for scheduling and interpolation, [current Box2D simulation documentation](https://box2d.org/documentation/md_simulation.html)
for solver substeps and determinism, and [MDN: `requestAnimationFrame`](https://developer.mozilla.org/en-US/docs/Web/API/Window/requestAnimationFrame)
for browser cadence and timestamps.

## Continuous collision detection (CCD)

Discrete collision tests positions once per step; a body moving more than its own
thickness per step can pass through a thin collider entirely (tunneling). CCD
sweeps the body along its motion and catches the first contact.

- Enable CCD only on bodies that need it (small + fast: bullets, balls); it costs
  more than discrete checks.
- Modes vary: sweep against static geometry only, or against dynamic bodies too
  (more expensive). Use the cheapest mode that fixes your case. Unity names them
  `Continuous` (static geometry only), `ContinuousDynamic` (static and dynamic)
  and `ContinuousSpeculative` (static and dynamic, cheaper, but can cause "ghost
  collisions" where a speculative contact deflects a body that would not have hit).
  Godot `RigidBody3D.continuous_cd` is a bool; `RigidBody2D.continuous_cd` is
  `CCD_MODE_DISABLED`, `CCD_MODE_CAST_RAY` or `CCD_MODE_CAST_SHAPE`. In a Godot
  4.7.2 test only the ray mode stopped a small fast circle at a thin wall.
- Complementary fixes: cap maximum velocity so
  `speed / PHYSICS_HZ < thinnest_collider`; thicken thin walls; raise PHYSICS_HZ.
  For bullets, a ray or shape cast along the frame's motion is often simpler
  than a fast rigid body.

## Solver iterations and stability

The constraint solver runs a fixed number of iterations per step; more iterations
= stiffer, more stable stacks and joints, at CPU cost.

- **Exploding/penetrating stacks**: raise solver (position/velocity) iterations.
  Where the knob lives: Unity `Physics.defaultSolverIterations` (default 6) and
  `defaultSolverVelocityIterations` (default 1), or per body. Godot 4.6+ creates
  new projects on **Jolt Physics** (`physics/3d/physics_engine`); with Jolt use
  `physics/jolt_physics_3d/simulation/velocity_steps` (default 10, keep ≥ 2 or
  friction stops working) and `position_steps` (default 2) —
  `physics/3d/solver/solver_iterations` only affects GodotPhysics3D.
- **Extreme mass ratios** (a feather resting under a boulder) are inherently
  unstable — keep ratios within ~1:10 where you can.
- **Jittery resting contacts**: enable a small contact offset / allowed
  penetration, and let bodies sleep.

## Sleeping

Bodies at rest should **sleep** (stop being simulated) until disturbed. This
saves CPU and stops micro-jitter on resting objects. Tune the linear/angular
sleep thresholds and time-to-sleep; ensure gameplay-critical bodies wake on the
right events (collisions, force application).

## Stability checklist

- Physics in the fixed step; rendering interpolated.
- Step count bounded against hitches, with an explicit debt and resume policy.
- CCD on fast/small bodies; max velocity capped.
- Mass ratios modest; gravity_scale/drag tuned for feel, not mass.
- Solver iterations high enough for your stacks/joints.
- Sleeping enabled with sane thresholds.
- Collision layer/mask matrix verified in both directions.
- Tested at low and high frame rates and under CPU load.
