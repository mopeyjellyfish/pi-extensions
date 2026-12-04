---
name: game-development
description: Triage game creation and development. Select gameplay, art, effects, and proof skills. For new unconstrained web games, prefer Three.js for 3D or 2.5D where depth, lighting, or perspective contributes to play. Prefer a 2D framework or Canvas for conventional 2D. Consider Rust/Wasm for CPU-heavy simulation.
---

# Game development

Start with the playable outcome and shortest runnable proof. Read the target
repository's instructions. Inspect its engine, language, assets, and tests.
This entry selects methods. It does not approve implementation or publication.

## Capture intent before building

For a new game, record the main player action, the intended feeling, and one
thing the game must not become. Ask what the human wants to direct personally.
Agree on the target platform and the smallest playable loop before building
supporting graphics or tooling. Ask follow-up questions only if work is blocked.

## Preferred architecture for new web games

For a new unconstrained web game, prefer Three.js for 3D or for 2.5D when depth,
lighting, or a perspective camera contributes to play. For a primarily sprite,
tilemap, or conventional 2D game, prefer a 2D framework such as Phaser or use
Canvas. Do not choose Three.js just to raise perceived quality. Preserve an
existing stack or an explicit engine choice.

Choose the renderer, authoring workflow, simulation language, and deployment
reach separately. Use Blender where the model or texture work warrants it.
For each choice, record the default, target devices, likely bottleneck, and
one condition that would reverse the choice. Do not compare multiple engines
by default. Three.js does not imply WebGPU. For GPU-rendered games that need
broad reach, keep a playable WebGL 2 path and check essential cues there.
Verify conventional 2D on its selected renderer. Canvas 2D needs no WebGL
fallback.

For CPU-intensive game loops or simulation, prefer Rust compiled to WebAssembly
with the selected renderer. A stated CPU-heavy simulation requirement in a
greenfield web game is affirmative design evidence: select installed
`rust-wasm` now, even before `.rs` files exist. Lightweight games can keep their
loop in JavaScript; do not add Rust or an ECS without the corresponding need.

Use standalone **`bevy_ecs`** when many entities with interacting components and
systems justify an ECS. This does not select the full Bevy engine or replace
the renderer. Check the crate version and Wasm-compatible features.

### Keep the browser boundary small

- JavaScript owns browser input, browser APIs, and rendering. Rust owns the
  selected simulation state and advances it in fixed steps. Pass time from the
  browser rather than depend on a native Rust clock.
- Batch input commands and render-state snapshots across Wasm. Prefer packed
  buffers or typed arrays over per-entity or per-component interop calls. Keep
  ownership explicit and refresh JavaScript views after Wasm memory growth.
- Accumulate fixed steps and bound catch-up in the browser adapter.
  Interpolate render snapshots without tying simulation to frame rate.
- Measure simulation, Wasm transfer, JavaScript update, rendering, and loading
  cost on target devices before claiming a gain. Architecture alone does not
  establish visual quality or good gameplay.

For an actual Rust/Wasm browser simulation bridge, use the installed
`rust-wasm` skill's game-snapshot reference for layout, lifetime, parity,
and release-build evidence. Do not read that reference for JavaScript-only
loops or cosmetic GPU effects.

These defaults authorize no new dependencies, extensions, or templates.

## Select, do not preload

Resolve skills by installed name from the host's available-skill metadata. Read
only the selected `SKILL.md` files and the references needed for the next step.
Do not preload an engine catalog or select tools merely because they are
available. A proposed stack is not evidence of the existing stack.

Select the smallest set supported by the request or inspected source:

| Evidence or task                                                                | Installed skill                  |
| ------------------------------------------------------------------------------- | -------------------------------- |
| New game visual identity, a visual brief, reference interpretation, readability | `game-art-direction`             |
| Three.js world blockout, terrain, scenery, wayfinding, or dressing              | `threejs-environment-art`        |
| Gameplay telegraphs, particles, impact visuals, trails, or reduced-motion cues  | `game-vfx`                       |
| Playable loop verification, input-to-outcome proof, motion filmstrips           | `game-loop-and-visual-critic`    |
| Uncoached observation of an unfamiliar human's first session                    | `game-playtesting`               |
| Hit feedback, shake, hit-stop, squash, knockback                                | `game-feel`                      |
| Named actions, rebinding, dropped taps, controller deadzones, touch controls    | `input-systems`                  |
| Game HUD, pause/settings flow, safe areas, focus and menu navigation            | `game-ui-ux`                     |
| NPC perception, decisions, steering, and pathfinding                            | `game-ai`                        |
| Seeded maps, terrain, tile constraints or loot                                  | `procedural-gen`                 |
| 2D jump feel, coyote time, wall jumps, and platformer checkpoints               | `platformer`                     |
| Live online rooms, synchronization, prediction, or transport fallback           | `realtime-multiplayer`           |
| Level layout, traversal metrics, gates, pacing                                  | `level-design`                   |
| Follow, orbit, first-person framing, camera collision                           | `camera-systems`                 |
| Fixed step, collision tunnelling, damping, solver settings                      | `physics-tuning`                 |
| Vehicle or character controller, solver continuity, velocity-feedforward follow | `sim-feel-and-continuity-lab`    |
| Author or condition 3D assets; PBR/HDRI sourcing and geometry gates             | `blender-game-asset-pipeline`    |
| Author keyframes, shape keys or Actions/NLA in Blender for a game asset         | `blender-animation`              |
| Play or blend Three.js glTF clips, skeletal poses, or morph targets             | `threejs-animation`              |
| WebAudio synthesis, foley, mix buses, WAV diagnostics                           | `webaudio-foley-and-mix`         |
| Three.js WebGPU renderer, TSL, compute, WGSL                                    | `webgpu-threejs-tsl`             |
| Three.js lens solve, camera rigs, cinematic framing                             | `threejs-camera-direction`       |
| Three.js sun, sky, GI, practical lights, reflections                            | `threejs-lighting-and-gi`        |
| Three.js exposure, tone mapping, grading                                        | `threejs-exposure-color-grading` |
| Three.js shadow cascades, clipmaps, bias, update budgets                        | `threejs-shadow-systems`         |
| Three.js rain, snow, wetness, accumulation                                      | `threejs-precipitation-surfaces` |
| Three.js AA, motion artifacts, temporal stability                               | `threejs-temporal-stability`     |
| Inspect a glTF/GLB before loading it                                            | `threejs-model-inspect`          |
| Model loads or renders incorrectly                                              | `threejs-model-fix`              |
| Model download size, compression, draw-call reduction                           | `threejs-model-optimize`         |
| Runtime scene diagnosis, leaks, missing lights, stuck mixers                    | `threejs-scene-doctor`           |
| Measured rendering bottlenecks, first-play hitches, or quality tiers            | `threejs-performance`            |
| Authored Three.js visual contracts, measured image and motion comparisons       | `threejs-visual-validation`      |

Overlapping skills have distinct scopes: use `camera-systems` for general game
framing and `threejs-camera-direction` for Three.js-specific camera work. Add
`sim-feel-and-continuity-lab` for controller continuity, not for every visual
animation. Use `physics-tuning` for timestep and collision settings, not as a
reason to rewrite gameplay. Engine-neutral guidance can apply to engines whose
companion skills are not installed; do not claim those companions loaded.

For a new visual identity, select `game-art-direction` before production art.
For an accepted direction, select only the owner of the requested change.
World composition and dressing are `threejs-environment-art` work, not a reason
to change traversal rules or add Blender. A visual cue belongs to `game-vfx`.
Add `game-feel` only when hit-stop, camera shake, or interaction response also
changes. Weather that alters the ground belongs to
`threejs-precipitation-surfaces`. Add `webgpu-threejs-tsl` only for actual node
material, compute, or TSL post-processing work. A visual brief does not
select WebGPU, Rust, or a renderer migration.

Select `input-systems` for input capture and bindings. Add `platformer` only
for jump eligibility and traversal, or `game-ui-ux` only for HUD or menu flow.
Use `game-ai` for NPC movement decisions, not to generate its map. Use
`procedural-gen` for a generated map and `level-design` only when its pacing
or reachable traversal also needs design work. Use `blender-animation` to
author or export a clip and `threejs-animation` to play it in the game. Using
an existing clip does not call for Blender. Using Three.js does not select
its animation skill without animation work.

Use `realtime-multiplayer` only for real-time online play or a measured netcode
problem. Local co-op or turn-based play does not select it. Add another skill
only for a separate concern such as render-tick scheduling or room menu focus.

## Rust WebAssembly is an optional route

Resolve installed `rust-wasm` for existing Rust-to-WebAssembly work, an explicit
request to build that boundary, or the greenfield CPU-heavy web-game requirement
above. Existing evidence includes Rust targeting `wasm32-*`, `wasm-pack`,
`wasm-bindgen`, or a Rust WASI component. Do not wait for `.rs` files when the
accepted design already selects Rust/Wasm. A browser game alone, JavaScript's
`WebAssembly` API, a third-party `.wasm` dependency, native Rust, or a general
Rust toolchain does not select it. Non-game Rust Wasm work uses `rust-wasm`
directly, without game skills.

Neither this package nor a target repository must depend on a Rust skill
package. When a selected companion is unavailable, name the missing skill and
use the target repository's standards with a bounded direct-parent fallback.
If an indispensable capability or acceptance proof is missing, report the
blocker rather than claim it ran. Never substitute a guessed monorepo path.

## Carry the selection into implementation

For a coding request, resolve installed `developing-changes` or `implement` and
preserve its authority and approval rules. If neither is available, follow the
target repository's implementation process and report that workflow fallback.
Do not create a fake runtime extension or require a particular agent package.

Before delegating, give the fresh implementation writer only the selected
installed names and portable resolved `SKILL.md` paths, selection reasons,
accepted playable outcome, engine/language evidence, allowed files, runtime
setup evidence, and proof obligations. Do not pass the full catalog, local
personal skill paths, or unselected reference documents. Resolve names in the
active host; paths come from that resolution, not from this repository layout.
Re-evaluate the selection only when new task evidence changes the work.

## Prove the playable outcome

Prove the goal, input, state change, cue, outcome, and reset or continuation.
Use `game-loop-and-visual-critic` for runtime and motion evidence. Select
`game-playtesting` only for first-session human observation, not automated
checks. Keep runtime, director, and player verdicts separate. Report unmet
checks. Neither a still image nor a helper self-test proves interaction.

For a Three.js scene that must load, play, restart, and tear down, read the
[scene lifecycle reference](references/threejs-scene-lifecycle.md).

Run bundled scripts by resolving their paths from the selected skill directory.
Check the selected helper's prerequisites before use. Optional downloads,
network requests, browser launches, and tool installation remain subject to
the host's permissions and the user's authority.
