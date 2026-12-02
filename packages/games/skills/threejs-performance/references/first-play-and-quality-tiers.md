# First play and quality tiers

Optimize time to control and the running game separately. A fast empty frame
is not first play. A warm steady-state average does not explain a long or
unresponsive startup.

## Measure the first controllable frame

1. Start the cold run at page navigation. Record the cache condition, browser,
   device or software renderer, backend, viewport, drawing-buffer size, and
   build. Compare like with like. Record warm repeat runs separately.
2. Mark renderer initialization, first required asset decode/upload, optional
   simulation initialization, and first frame with an interactive route.
   Send a representative input and verify its visible result. Record time to
   control and the first action's response separately. A loading indicator or
   canvas creation does not count as a response.
3. Load only the controls, collision, readable cue, and essential art for that
   route. Keep assets for later views and decorative effects outside the
   initial wait. If a shader stalls on the first action, warm its specific
   variant during a safe loading window. `compileAsync` alone does not prove
   first-use textures, shadow passes, or post passes are ready.
4. Keep the first-use hitch in the first-play result. Warm up for a separate
   steady-state capture. Run the same seeded route and input at normal and
   stress counts. Repeat each condition and report sample counts, median and
   p95 frame intervals, and separately timed simulation, snapshot/interop,
   and render submission when applicable. Label a CPU submission duration as
   CPU, not GPU. Report GPU timing only from supported instrumentation and
   do not extrapolate software rendering to hardware.

## Name what each tier preserves

Use one playable experience. A quality tier can change visual cost, not
collision, spawn rules, input timing, or the meaning of a cue. Name each tier's
invariants and visual losses before tuning. Prefer explicit presets first.
If an automatic change is needed, use sustained measurements, separate up
and down thresholds, and a cooldown. Never change tiers on one slow frame.

Example for a delivery route with an inspection marker and distant traffic:

| Tier     | Keep                                                       | Reduce or omit                                                        |
| -------- | ---------------------------------------------------------- | --------------------------------------------------------------------- |
| Minimum  | Collision, marker silhouette and lettering, route lighting | Secondary weather particles, distant decorative traffic detail, bloom |
| Standard | Same controls and marker, richer material highlights       | Distant shadow refresh and post-pass resolution                       |
| High     | Same state and cue, fuller decorative response             | Effects past the measured budget, such as shadows on distant traffic  |

Test cold, steady, and stress paths at the minimum and standard tiers. Toggle
the tier while moving through a representative boundary. Watch for changed
collision, popping landmarks, invalidated temporal history, or a new stall.
Capture the same cue without post effects and with reduced motion. If the
minimum tier cannot show the cue, restore it before raising the render budget.
Record the accepted losses and any target devices that you could not test.
