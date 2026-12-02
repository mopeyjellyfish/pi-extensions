---
name: threejs-environment-art
description: Build readable Three.js game environments from an accepted direction. Use for world blockout, environmental composition and wayfinding, terrain and modular dressing, foliage placement, and distance-tier visual continuity. Not for level rules, asset export, or a new renderer.
---

# Three.js environment art

Build a world that reads from the actual player camera. Preserve the accepted
style, traversal, and renderer. Set the scale from the controller and camera
before authoring details. If the art direction is unsettled, use installed
`game-art-direction` first. Use `level-design` for changes to routes, metrics,
or progression, not to tune the appearance of an existing route.

## Work in camera order

1. **Blockout:** Run one route with the real camera and collisions. Bookmark
   the first view, a turn or occlusion, and the decision point. Use clay
   geometry to establish foreground, playable space, and distance layers.
   At each bookmark, keep space around the next decision or landmark.
2. **Kit:** Pick modules that cover the visible joins, corners, and endings.
   Write dimensions, pivot, alignment, material slots, and collision ownership
   before duplicating them. Keep large silhouettes in geometry. Put seams and
   surface relief into material or decals unless they alter the silhouette.
3. **Dressing:** Place details where they have a cause: debris at a catch point,
   stains under runoff, and foliage where it can grow. Use weighted clusters
   with cleared margins, not even random scatter. Seed variation for repeatable
   inspection. Check overlap and footing against the walkable surface and do
   not let dressing obstruct play, the camera, or a critical silhouette.
4. **Depth:** Use silhouettes, value grouping, and occlusion before adding
   fog. If distance haze is needed, tune world-distance falloff from the actual
   camera. Keep the next action readable and do not use screen-position haze
   as a substitute for world depth. Tune key and fill on a no-post view first.
5. **Runtime:** Share materials and instance repeats by spatial cell where it
   reduces measured cost without disabling useful culling. Keep collision
   independent of render LOD. Choose swaps from projected size, not desktop
   stills. Use simpler meshes or cards that preserve outline and value. Leave
   a hysteresis band between the two switch thresholds to prevent chatter.
   Use a bounded transition only if a swap is still visible in motion.

## Worked example: cliffside freight halt

An existing downhill route forks at a cliff. The turn toward the freight halt
is legal but hard to see. Keep the route geometry and controls unchanged.

- At the approach bookmark, place a broad roof silhouette against open sky.
  Slope the background ridge away from the outline. Keep the nearer cliff as
  a darker mass rather than brightening the roof with bloom.
- Use a repeatable platform kit with square deck sections, a corner cap, and
  visible support feet where the platform meets the slope. Reserve one large
  stripe for the platform ends. Do not repeat that stripe on rocks and rails.
- Put scrub in seed-stable groups parallel to drainage channels. Keep scrub
  low at the fork. Use individual geometry near the player and clustered
  low-detail silhouettes farther away.
- For an initial test, swap the scrub cluster to its simplified form below
  18 projected pixels and back above 24. Measure from the real drawing-buffer
  height. Treat the thresholds as tuning values, not defaults for other games.
  For a perspective camera, estimate pixel height as
  `height * bufferHeight / (2 * depth * tan(verticalFov / 2))` with positive
  camera-space depth and effective FOV in radians. Project the asset bounds
  directly if it is close to the camera or the approximation is unreliable.

Prove the fork in motion with the baseline and dressed version at the same
camera bookmarks. Capture a no-post view at the minimum viewport. Walk both
ways through a tier boundary. Reject a disappearing roof, flickering scrub,
collision changes, or a readable turn only in the final wide still. Measure
world draws and frame time on that route before adding more density.

## Select only the production help needed

Resolve `blender-game-asset-pipeline` for mesh authoring or baking,
`threejs-lighting-and-gi` for key/fill and reflections, and `threejs-shadow-systems`
for shadow coverage and budgets. Use `threejs-performance` for measured
cost and `threejs-visual-validation` for controlled comparisons. Use
`threejs-precipitation-surfaces` for falling weather coupled to the ground,
not for static landform dressing. The environment method does not require
WebGPU or supply an atmosphere, water, or vegetation simulation. If a required
mechanism or companion is unavailable, state the gap and keep the test local
and bounded.
