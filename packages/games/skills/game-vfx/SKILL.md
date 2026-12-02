---
name: game-vfx
description: Design and implement readable, bounded in-game visual effects for gameplay events. Use for telegraphs, impacts, trails, particles, emissive cues, or reduced-motion and low-tier effect variants. Not for game state, camera feel, weather coupled to surfaces, or general render-pipeline setup.
---

# Game visual effects

Give each effect one job: warn, confirm, explain direction, or decorate.
Gameplay owns the state and timing. Effects consume events and display that
state. A particle lifetime, animation callback, or GPU result must not decide
whether the player succeeds.

## Build the minimum cue first

1. Define the event source, trigger, world or screen anchor, lifetime, and
   reset behavior. If events can repeat during one render frame, consume them
   by event ID or cursor instead of comparing a boolean once per frame.
2. Draw an essential cue with simple geometry, an icon, or a surface state.
   Test it against both the brightest and darkest backgrounds it can cross.
   Keep it readable without post-processing, optional audio, or hue alone.
3. Add an onset to show when and where, a brief accent to explain direction
   or force, and a decay that clears the scene for the next action. Keep the
   important signal separate from soft additive detail. Budget by screen
   coverage, overlap, and simultaneous events, not particle count alone.
4. Use an alpha cutout for crisp shapes where appropriate. For soft
   transparent particles, normally keep depth testing on and disable depth
   writes. Check intersections and overlapping emitters. Additive blending
   can still clip, wash out cues, or cost fill rate. Use bloom only as a
   small enhancement. Give tone mapping and output conversion one owner.
5. Bound transient effects with a pool or batched buffer. Reserve capacity for
   critical cues and drop or replace decorative entries first. Update by age
   in seconds, not frames. Clear or reseed on reset and expire by policy on
   tab resume. Reuse geometry and materials. Release owned GPU resources when
   the scene exits.

## Worked example: a magnetic socket accepts a component

A successful snap needs a clear confirmation even if the background is
bright. The simulation emits `snapAccepted(id, pose, tick)` once, and marks
that socket occupied. The effect treats the event pose as a visual anchor,
not as the source of occupancy.

| Phase            | Starting treatment                                                              | Minimum treatment                          |
| ---------------- | ------------------------------------------------------------------------------- | ------------------------------------------ |
| Onset            | Show the filled socket mark in the same rendered update that consumes the event | Same mark, visible without bloom           |
| Next 180 ms      | Expand a thin local ring once and fade up to six small tangential streaks       | Static contrasting outline and filled mark |
| Decay            | Remove the ring and streaks by 300 ms                                           | Remove the outline on the same schedule    |
| Persistent state | Retain the filled mark while the socket is occupied                             | Same mark                                  |

The times and counts are illustrative starting points. Derive warning windows
from gameplay, not from these values. For a prototype, reserve 24 decorative
streak slots for four overlapping snaps. If a fifth snap arrives, show its
filled mark immediately and omit decorative streaks as needed. Base the
persistent mark on state, so a pool overflow cannot hide a success. On reset,
clear transient entries and rebuild marks from the reset state.

Capture before, onset, peak, and after in one fixed route at normal speed.
Repeat in reduced motion and a low tier. Stress simultaneous triggers, an
occluding object, rapid reset, and hidden-tab resume. A pass shows exactly
one onset per accepted event, no cue for a rejected snap, a persistent state
that survives optional effects, no stale entries after reset, and bounded
active counts and coverage. Inspect the slowest target case before increasing
quantity or moving cosmetic work to GPU compute.

## Handoffs

Resolve `game-feel` for shake, hit-stop, and control response. Resolve
`threejs-precipitation-surfaces` for weather that changes the ground. Resolve
`webgpu-threejs-tsl` for a target that actually uses node materials, compute,
or a TSL post graph. Keep gameplay and the minimum cue runnable without an
optional effect pass. Use `threejs-performance` for cost and
`threejs-visual-validation` to isolate a rendered effect from its inputs. If a
companion is absent, use the target renderer's own APIs and report unverified
paths. This skill does not supply a standalone lens-flare, water-optics, or
atmosphere implementation.
