# Production WebGPU & TSL Guardrails (Three.js r180+)

Hard-won runtime pitfalls in Three.js `WebGPURenderer`, `NodeMaterial`, and `RenderPipeline` (`PostProcessing`) that compile without errors yet corrupt visuals or blow frame budgets.

---

## 1. `ConstNode` WGSL Shader-Cache Aliasing Across Material Instances

**Bug:** Passing literal TSL constants (`color(r, g, b)`, `float(v)`, `vec3(x, y, z)`) into a `NodeMaterial` graph bakes those literals into the compiled WGSL shader source, **not** into a bind-group uniform buffer. If multiple `NodeMaterial` instances share the same graph topology, Three.js's program cache reuses the first compiled WGSL module — causing instances `1..N` to silently render with instance `0`'s color, UV row, or scalar!

```javascript
// WRONG: color() and float() create ConstNodes that alias in the WGSL program cache!
function makeActorMaterial(tintHex, atlasRow) {
  const mat = new THREE.MeshStandardNodeMaterial();
  mat.colorNode = color(tintHex);
  mat.userData.rowNode = float((atlasRow + 0.5) / 8.0);
  return mat;
}

// RIGHT: Wrap every per-instance value in uniform() (or attribute()/storage() for InstancedMesh)
import { uniform } from "three/tsl";

function makeActorMaterial(tintHex, atlasRow) {
  const mat = new THREE.MeshStandardNodeMaterial();
  const uTint = uniform(new THREE.Color(tintHex));
  const uAtlasRow = uniform((atlasRow + 0.5) / 8.0);
  mat.colorNode = uTint;
  mat.userData.uTint = uTint;
  mat.userData.uAtlasRow = uAtlasRow;
  return mat;
}
```

---

## 2. Custom `positionNode` Vertex Deformation vs `TRAANode` / `MotionBlur` (`VelocityNode`)

**Bug:** When a `NodeMaterial` displaces vertices via `material.positionNode` (skinning, cloth, soft-body FFD lattices, ocean waves, wind sway), Three.js's MRT `velocity` node computes screen-space motion vectors from `positionLocal` (current) minus `positionPrevious`. Unless you explicitly provide the previous frame's displaced local position, `VelocityNode` falls back to undeformed `positionGeometry` — generating huge phantom velocity vectors on **stationary** deformed meshes and smearing them under `TRAANode` or `motionBlur`!

**Fix:** Maintain both `prevDeformation` and `currDeformation` uniforms/textures (ping-ponged once per rendered frame) or register `mrt({ velocity: customVelocityNode })` using the true previous-frame deformed vertex position.

---

## 3. Energy-Preserving Motion Blur Tap Weights

**Bug:** Naive directional or velocity motion-blur loops that start with `acc = sample(uv)` and accumulate `i = 1..N` taps before dividing by `N` (`acc.div(N)` instead of `acc.div(N + 1)`) boost flat-field scene luminance by `(N + 1) / N` (e.g., `+12.5%` exposure shift at `N = 8`), washing out midtones whenever post-processing turns on.

**Fix:** Always assert unit tap-weight conservation (`sum(weights) === 1.0`) on a constant-color test target, and center velocity blur samples symmetrically (`t in [-0.5, +0.5]`) so silhouettes do not lag behind contact shadows.

---

## 4. Half-Resolution `GTAONode` / `DenoiseNode` & Dielectric `SSRNode`

- **AO Resolution Budget:** Evaluating `denoise(aoPass.getTextureNode(), depth, normal, camera)` inline at `1.0x` native `2560x1440` adds `3–5 ms` of bilateral filter bandwidth. Set `aoPass.resolutionScale = 0.5` and materialize denoised AO into a half-res `RedFormat` `PassTextureNode` before compositing into `scenePassColor`.
- **Dielectric Reflections (`SSRNode`):** Stock `SSRNode` defaults to `reflectNonMetals = false`, meaning wet asphalt (`metalness = 0.0, roughness = 0.08`), puddles, glass, and clearcoat paint produce **zero** screen-space reflections! Explicitly set:

  ```javascript
  ssrPass.reflectNonMetals = true;
  ssrPass.resolutionScale = 0.5;
  ssrPass.maxDistance.value = 35.0;
  ```

- **`RenderPipeline` Resolution Scaling with TRAA:** When running `TRAANode` for temporal antialiasing, rendering the primary `pass(scene, camera)` at `0.85x` resolution scale cuts fragment + MRT bandwidth by `~28%` while TRAA reconstructs crisp `1.0x` edges.

---

## 5. Deterministic Headless WebGPU Canvas Capture

**Bug:** In WebGPU, `HTMLCanvasElement` uses a swapchain texture that is invalidated as soon as the browser compositor presents the frame. If `requestAnimationFrame` is running while an async QA harness calls `createImageBitmap(canvas)` or `canvas.toDataURL()`, readback intermittently returns a `0`-luminance black frame!

**Fix:** In deterministic test/screenshot harnesses:

1. Pause the live `requestAnimationFrame` loop.
2. Call `await renderer.renderAsync(scene, camera)` (or `renderer.render(scene, camera)`).
3. Wait for `await renderer.backend.device.queue.onSubmittedWorkDone()`.
4. Immediately capture `await createImageBitmap(canvas)` in the same microtask turn before yielding to a macrotask timer (`setTimeout`).
