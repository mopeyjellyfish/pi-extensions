---
name: game-art-direction
description: Turn a game's visual brief or references into a playable art direction. Use for visual identity, palette and value hierarchy, shape language, gameplay readability, and acceptance of a new look. Not for an isolated shader, asset export, or visual regression check.
---

# Game art direction

Decide what the player must notice, feel, and do. Express the look as rules
that survive the real camera, motion, and minimum supported presentation.
This method owns the visual brief and its acceptance criteria. It does not
choose the engine or replace level layout, production art, or rendering work.

## Derive the brief from player decisions

1. List two or three moments at which the player must read the scene. For each,
   name the decision, the information needed, and the expected response.
2. For each supplied reference, record an observation, a likely mechanism,
   and what to keep or reject. For example, a subject reads against a quiet
   background because it has a distinct silhouette and value, not necessarily
   because the image uses that hue. If the mechanism is uncertain, test it in
   a blockout. Do not copy the reference's layout, assets, or branding.
3. Give the environment, usable objects, and urgent states distinct visual
   roles. Assign each role a silhouette, value range, accent allowance, and
   motion rule. Reserve the strongest contrast and motion for the active
   decision. Do not encode essential state only in color, bloom, or motion.
4. Record the camera and minimum viewport, allowed variation, restricted
   motifs, and non-goals. If direction is not settled, compare two materially
   different treatments of the same playable moment before building the set.
   Keep camera, action, and renderer conditions identical for the comparison.
5. Make one small playable look test. Start with large shapes and flat values.
   Add materials, light, and effects in that order only where they improve the
   decision or support the accepted visual identity.

## Worked example: a 2D museum repair puzzle

The player must identify a damaged display and distinguish it from a repaired
one. A reference shows a bright museum interior with dense wall graphics. Keep
its clean rectangular framing, but reject bright text behind interactive props.

| Role             | Direction                                                        | Reason                                               |
| ---------------- | ---------------------------------------------------------------- | ---------------------------------------------------- |
| Gallery          | Broad mid-value walls, widely spaced horizontal seams, no motion | Give small objects a quiet background                |
| Damaged display  | Broken corner silhouette and a high-value wrench mark            | Read the repair target in grayscale                  |
| Repaired display | Continuous frame and a persistent check mark                     | Show completion after the effect ends                |
| Repair feedback  | One brief edge highlight, no repeated flash                      | Confirm the change without obscuring the next target |

Build one damaged display and one repaired display in the same view. Start
without the edge highlight. At the minimum viewport, ask an observer who has
not seen the key to point to the next repair and then identify the changed
display. Record the first choice and hesitation. Repeat with grayscale and
reduced motion. If both displays still compete, quiet the completed display
before adding a larger highlight to the damaged one. The sample proves this
cue pair, not the full game's accessibility or visual quality.

## Hand off and accept

Hand off the player decisions, reference observations, a fixed-camera target
frame, and a short clip of the look test. State which cues must survive a low
quality tier, reduced motion, and no post-processing. Use one representative
failure case, such as the target against the brightest allowed background.
If you cannot run the game or get a fresh observer, record what was assessed
and what remains unverified.

## Revise with the director

Turn the director's note into three items: what changes, what stays fixed,
and what the director will compare. For example, make the gallery more
mysterious by darkening its walls. Keep the repair target easy to find.

Save the starting state as a named preset so you can restore it. Make one
alternative. Compare both in motion at the same playable moment, with the
same camera, action, and renderer conditions. Ask the director to accept,
reject, or adjust the revision. Track time to an accepted revision, not time
to the first screenshot.

If live tuning helps, expose only the decision values, such as key-light
warmth or cue intensity, in a development-only panel. Export accepted values
back to source defaults.

Select companions by installed name only for work they own:

- `threejs-environment-art` for a Three.js world and its dressing.
- `blender-game-asset-pipeline` for authored assets and baked materials.
- `game-vfx` for event-driven world effects and their fallback cues.
- `game-ui-ux` for HUD and menu presentation.
- `game-playtesting` for first-session player comprehension without coaching.
- `game-loop-and-visual-critic` for playable-loop evidence, or
  `threejs-visual-validation` for Three.js visual controls and comparisons.

If a companion is absent, keep the brief and proof obligations. Use the target
project's tools for the next bounded step and report the missing method.
