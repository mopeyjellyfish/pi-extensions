---
name: threejs-animation
description: Implement or tune Three.js animation playback with AnimationMixer, glTF clips, crossfades, skeletal poses, or morph targets. Use when adding clip transitions or procedural motion in Three.js. Not for authoring Blender assets or general rendering diagnosis.
license: MIT
---

# Three.js animation

Adapted by `pi-games` from CloudAI-X's `threejs-animation`. See the package's
[third-party notices](../../THIRD_PARTY_NOTICES.md) for the pinned source.
The upstream examples target Three.js r186. Check the target project's installed
revision before applying version-sensitive APIs. Use its existing renderer and
frame loop. CPU clip playback does not require WebGPU.

## Play a named clip on the right root

1. Inspect the model's clip names, durations, bones and morph targets. Use
   `threejs-model-inspect` when the GLB is unknown. Load the glTF through the
   project's `GLTFLoader` path. Look up required clips by name. Report a
   missing or misbound clip instead of silently using array order.
2. `AnimationClip` holds track data. `AnimationMixer` samples tracks on a root
   and descendants. `AnimationAction` holds playback state for one clip/root.
   Create one mixer per independent animated character by default. Reuse clips
   and cached actions. Use `SkeletonUtils.clone()` for independently posed
   skinned duplicates, not `model.clone()` alone.
3. Keep physics and navigation on an outer entity transform. Animate the
   visual child. Use in-place locomotion clips or an explicit root-motion
   extraction contract. Do not let the mixer and simulation both translate the
   collision body. Keep visual motion out of the authoritative simulation tick.
4. Update each live mixer once per render frame with elapsed **seconds**, then
   apply procedural pose overrides, then render. Reuse the target's frame
   delta. If using `THREE.Timer` on a supporting revision, call `update()` once
   before `getDelta()`. Handle tab resume and pauses in the existing time owner.

```javascript
const mixer = new THREE.AnimationMixer(gltf.scene);
const clip = THREE.AnimationClip.findByName(gltf.animations, "Idle");
if (!clip) throw new Error("Missing required clip: Idle");
const idle = mixer.clipAction(clip).play();
// In the existing render loop: mixer.update(deltaSeconds).
// On teardown: mixer.stopAllAction(); mixer.uncacheRoot(gltf.scene).
```

## Blend states, not frames of input

- Start transitions when the visual locomotion state changes, not each frame.
  Start the target action (reset, enable, set its effective weight/time scale,
  and play) before crossfading from the active action with
  `from.crossFadeTo(to, durationSeconds, false)`. Resetting an already-active
  action on every update prevents progress. If transitions can interrupt each
  other, blend from the current weights or use the existing blend controller.
  Verify stop/start and fast reversals without a pose snap.
- For concurrent idle/run loops, drive complementary normal weights from speed.
  Match loop phase and playback speed where needed to avoid foot skating.
  Use additive clips relative to an explicit reference pose for upper-body or
  breathing layers. Use `AnimationUtils.makeClipAdditive()` on a clone if the
  original clip is shared. Do not blend absolute pose data as if it were a delta.
- For a one-shot, use `setLoop(THREE.LoopOnce, 1)` and decide whether to retain
  the final pose with `clampWhenFinished`. Filter mixer finish events by action.
  Do not make a gameplay event depend on a mixer that can stop when off-screen.
- Stop retired actions when no longer needed. On teardown, remove listeners,
  stop all actions, and uncache the root. Dispose owned timers and assets through
  the target's lifecycle. If culling clips parts of a pose, inspect the skinned
  bounds before paying to recompute them every frame.

## Author tracks or extend an existing pose

- Track names bind to properties: `.position[y]` for one scalar on the root,
  `Hips.quaternion` for a named descendant, and `.morphTargetInfluences[Smile]`
  for a named morph on the bound mesh. Use the correct value stride and sorted
  key times. Use normalized quaternions for rotation, numeric tracks for morph
  weights, and discrete interpolation for step changes. Validate authored clips.
- Attach visual props to the intended bone. If a procedural look or aim changes
  a mixer-controlled bone, apply it after the mixer and from the sampled pose.
  Do not accumulate an offset onto an unanimated bone without a baseline.
- Drive morph weights by the mesh's dictionary, not a guessed index. For an
  existing TSL node material, use `positionLocal` as the base for extra local
  displacement so mixer-driven skinning and morphs are preserved. Select
  `webgpu-threejs-tsl` only for actual node material or GPU animation work.

## Verify playback in the game

Play idle → move → stop, reverse direction while fading, and repeat the loop.
Check clip timing and the pose seam in motion. Verify a second character can
play a different pose, the entity does not move twice, and reload or respawn
removes the old mixer. Measure mixer work only if it matters to frame time.
For clip export or source animation, select `blender-animation` separately.
