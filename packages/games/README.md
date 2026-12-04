# Game development skills

An independently installable Pi package for game development and focused
diagnostics. It ships 34 skills, including the `game-development` triage
entry, and one prompt template. It installs no engine, adds no Pi runtime
extension, and does not preload full skill instructions.

## Install and use

From a reviewed local checkout:

```sh
pi install ./packages/games
```

When published, install `npm:@mopeyjellyfish/pi-games`. Start a fresh Pi session
or use `/reload` after changing installed skills or prompts. If the same names exist
in personal directories, keep only the intended copy enabled to avoid
first-discovered-name collisions.

```text
/skill:game-development build a plain JavaScript Canvas game with a playable win/reset loop
/skill:camera-systems fix the follow camera in this game
/skill:threejs-model-inspect inspect the supplied GLB
/skill:input-systems make the interact action rebindable on keyboard and gamepad
/add-multiplayer two-player racing, private invite codes, no player collisions
/skill:game-art-direction define a readable visual identity for an isometric shop game
/skill:threejs-environment-art dress this Three.js station route without changing collisions
/skill:game-vfx confirm a successful pickup without depending on bloom or motion
/skill:game-playtesting observe whether a first-time player understands the lens puzzle
```

Pi advertises skill metadata and loads full instructions on demand. The triage
entry maps concrete work to installed skill names. It passes only selected paths
into delegated implementation. See [the selection map](skills/game-development/SKILL.md).
Engineering, frontend, Rust, and agent packages are optional companions, not
package dependencies. A missing companion is reported with a bounded fallback;
no unavailable skill or proof is claimed.

## Add real-time multiplayer

Use `/add-multiplayer [mode, room size, platform, or constraints]` in the game's
repository. The prompt passes your arguments to the workflow and selects
[`realtime-multiplayer`](skills/realtime-multiplayer/SKILL.md). You can also
invoke `/skill:realtime-multiplayer` directly. Both start from the existing
game and a plan for two clients to join and play through one local room.

For casual momentum-driven games, the guidance starts with immediate local
control and bounded predict-to-now for remote players. Compare a deliberate
delay buffer when the motion needs it. The bench measures same-time pose
error separately from presentation delay. The package provides guidance,
not a multiplayer server, an engine dependency, or a zero-lag promise.
The prompt does not authorize deployment, external services, or telemetry.

## Preferred new-game architecture

For new unconstrained web games, prefer Three.js for 3D and for 2.5D where
depth, lighting, or perspective contributes to play. For sprite, tilemap, or
conventional 2D games, prefer a 2D framework or Canvas. Preserve existing
stacks and explicit engine choices. Use Blender where the asset work warrants
it. For GPU-rendered games that need broad reach, keep a playable WebGL 2
path and check essential cues there. Verify conventional 2D on its selected
renderer. Canvas 2D needs no WebGL fallback.

Choose the simulation language separately. A stated CPU-heavy requirement
in a new unconstrained web game selects `rust-wasm` before source files exist.
Use standalone `bevy_ecs` only when many interacting entities justify it, not
the full Bevy engine or a replacement renderer. Keep lightweight JavaScript
loops.

JavaScript coordinates browser input and rendering. Rust simulation uses
fixed steps and batched inputs and snapshots, not per-entity Wasm calls.
Measure simulation, transfer, and rendering budgets on target devices. See
the triage skill's integration guidance. These preferences install no
dependencies or templates and do not guarantee quality.

## Game art and effects

Start with a playable moment, not a standalone beauty render. Select only the
method that owns the requested change:

| Task                                                                  | Skill                                                                |
| --------------------------------------------------------------------- | -------------------------------------------------------------------- |
| Interpret references and set visual rules tied to player decisions    | [`game-art-direction`](skills/game-art-direction/SKILL.md)           |
| Assemble and dress a readable Three.js world after direction is set   | [`threejs-environment-art`](skills/threejs-environment-art/SKILL.md) |
| Communicate gameplay events with bounded effects and stable fallbacks | [`game-vfx`](skills/game-vfx/SKILL.md)                               |

Use [Blender look development](skills/blender-game-asset-pipeline/references/material-look-development.md)
for baked PBR assets and [TSL materials](skills/webgpu-threejs-tsl/docs/materials.md#baked-baseline-and-runtime-variation)
only for actual node-material work. Use
[first play and quality tiers](skills/threejs-performance/references/first-play-and-quality-tiers.md)
to measure time to control and compare runtime tiers. Use the
[player cue check](skills/threejs-visual-validation/references/graphics-validation-protocol.md#player-cue-check)
to compare the same action in motion, without post-processing, and at the
minimum tier. Rust/Wasm and WebGPU are not prerequisites for these methods.

## Revise and verify a playable build

Report runtime, director, and player verdicts separately. An automated pass
does not show that the director accepts the revision or that a new player
understands it.

| Need                                                                       | Guidance                                                                                  |
| -------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| Observe an unfamiliar human without coaching                               | [`game-playtesting`](skills/game-playtesting/SKILL.md)                                    |
| Compare one visual revision with the named baseline in motion              | [Director revision loop](skills/game-art-direction/SKILL.md#revise-with-the-director)     |
| Load, play, restart, and tear down a scene                                 | [Three.js scene lifecycle](skills/game-development/references/threejs-scene-lifecycle.md) |
| Change a Blender source and preserve gameplay bindings in the shipping GLB | [Re-export contract](skills/blender-game-asset-pipeline/references/re-export-contract.md) |

## Gameplay and animation specialists

Select a specialist only when the task concerns its surface:

| Task                                                      | Skill                                                    |
| --------------------------------------------------------- | -------------------------------------------------------- |
| Named actions, buffering, device switching, or rebinding  | [`input-systems`](skills/input-systems/SKILL.md)         |
| HUD readability, controller focus, or pause/settings flow | [`game-ui-ux`](skills/game-ui-ux/SKILL.md)               |
| NPC perception, decisions, steering, or navigation        | [`game-ai`](skills/game-ai/SKILL.md)                     |
| Seeded maps, terrain, tiles, or loot                      | [`procedural-gen`](skills/procedural-gen/SKILL.md)       |
| 2D jump feel, wall jumps, or platformer checkpoints       | [`platformer`](skills/platformer/SKILL.md)               |
| Author or export a clip with headless Blender             | [`blender-animation`](skills/blender-animation/SKILL.md) |
| Play or blend an existing glTF clip or morph in Three.js  | [`threejs-animation`](skills/threejs-animation/SKILL.md) |

Headless Blender work uses the target's installed Blender and a local `bpy`
script. It does not require Blender MCP or any new package dependency. Three.js
playback uses the target's installed revision and does not require WebGPU.

For fixed-step scheduling, interpolation, or physics recovery after a hitch,
use [`physics-tuning`](skills/physics-tuning/SKILL.md) and its timing proof.

## Manual selection examples

These are expected routing examples, not automated tests of document text.
Verify discovery in the target Pi session, then inspect the selected paths
before implementation:

| Request and evidence                                                                                        | Selection                                                                                                                                         | Not selected                                                                                     |
| ----------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------ |
| Explicit plain JavaScript Canvas game, input/win/reset loop                                                 | `game-development`; `game-loop-and-visual-critic` for playable proof                                                                              | Rust, Three.js, WebGPU, Blender                                                                  |
| New lightweight 2D web puzzle, no CPU-heavy simulation                                                      | Prefer a 2D framework or Canvas with a JavaScript loop. Select `game-development` and applicable playable proof                                   | Three.js, Rust/Wasm, ECS, Blender, and WebGPU by default                                         |
| Existing 2D game: interpret references and establish a new visual identity without changing the engine      | `game-art-direction` for the brief and playable look test                                                                                         | Three.js, WebGPU, Blender, or Rust by default                                                    |
| Existing Three.js route: dress a hard-to-read junction with accepted art direction and fixed traversal      | `threejs-environment-art`; `threejs-visual-validation` if controlled before/after evidence is needed                                              | New art direction, layout rewrite, WebGPU, or Rust                                               |
| Existing game: add a readable pickup confirmation with a reduced-motion variant                             | `game-vfx` for the cue, lifetime, and fallback                                                                                                    | `game-feel` unless control feel also changes, and `webgpu-threejs-tsl` unless TSL work is needed |
| Three.js gameplay is smooth after a long load, but first input hitches                                      | `threejs-performance` for cold time to control and first-use cost                                                                                 | A renderer migration or Rust without measured need                                               |
| Greenfield 3D web crowd game with a stated CPU-heavy simulation and many interacting entities, no files yet | Prefer Three.js for rendering and select installed `rust-wasm` for simulation. Consider standalone `bevy_ecs` only if the interactions justify it | Full Bevy engine, renderer replacement, or the full specialist catalog                           |
| Three.js racer with a Rust `wasm-bindgen` simulation                                                        | `game-development`, `sim-feel-and-continuity-lab`; installed `rust-wasm` for its actual boundary; camera or rendering methods only when needed    | Every other Three.js specialist by default                                                       |
| Same Rust/Wasm game, but Rust companion is absent                                                           | Same applicable game skills; record missing `rust-wasm` and use target-repository Rust/Wasm standards in the direct parent                        | A guessed sibling path or a hard Rust package dependency                                         |
| Non-game Rust WASI component                                                                                | Direct `rust-wasm` from the Rust package                                                                                                          | `game-development` and game specialists                                                          |
| Browser game with a third-party `.wasm` decoder, no Rust work                                               | Applicable game methods only                                                                                                                      | `rust-wasm`                                                                                      |
| Existing Three.js scene: remap an action, blend existing clips, and navigate pause with a controller        | `input-systems`, `threejs-animation`, `game-ui-ux`; test one complete action-to-response and pause/resume route                                   | Blender, NPC AI, procedural generation, and WebGPU by default                                    |
| Headless Blender asset: author an idle clip and inspect the exported GLB                                    | `blender-animation`; check the exported clip name, duration, and motion                                                                           | `threejs-animation` until runtime playback is in scope                                           |
| Existing 2D platformer: taps just before landing are ignored, but input capture is correct                  | `platformer`; test the jump buffer on the fixed tick                                                                                              | `input-systems` unless the adapter drops or repeats action edges                                 |
| Small real-time online racer with room codes and remote jitter                                              | `realtime-multiplayer`; prove a local round and compare remote presentation strategies under induced delay/loss                                   | Engine migration, hosting, telemetry, or unrelated game specialists by default                   |
| Non-game TypeScript API change                                                                              | Target engineering/TypeScript methods                                                                                                             | Game and Rust/Wasm methods                                                                       |

## Helper prerequisites

Resolve each script relative to its skill directory, not a personal install
path. Node helpers use Node 22.20.0 or newer; Python helpers use Python 3.10 or
newer. Most analysis helpers need only the standard library. Run their
`--self-test` mode for an offline installation check.

- `threejs-model-inspect/scripts/inspect.mjs` reads GLB/glTF without decoders.
- `render.mjs` and `threejs-scene-doctor/scripts/doctor.mjs` need a Chrome-family
  browser (`CHROME_PATH` can select it). They use a temporary browser profile.
  Prefer the host's owned-browser tool when its cleanup contract requires it;
  do not launch an unmanaged second browser. The bundled viewer uses the target's
  local Three.js or a CDN fallback, which needs network access.
- `threejs-model-optimize/scripts/optimize.mjs` invokes `npx @gltf-transform/cli@4`
  only when optimization is requested. Review and authorize that optional
  download first; `--dry-run` prints the command without downloading. KTX2 needs
  the optional `ktx` CLI; without it the helper reports a WebP fallback.
  On Windows, it uses npm's JS CLI beside Node without a shell, or fails closed
  if that entry is unavailable. Configurator output is staged and verified
  before publication. Structural rewrites or external sidecars cause rejection
  without replacing the destination; use self-contained GLB output. The
  conservative check can also reject harmless structural normalization.
- `convert_blender.py` runs inside Blender and needs its `bpy` module. Blender
  importer support varies by version. Never load an untrusted `.blend` file
  without reviewing the tool's execution risks.
- `fetch_polyhaven_cc0.py` uses the Poly Haven API only for requested searches
  or downloads. Its self-test is offline. Downloaded asset licenses and
  attribution remain separate from this package's license.
  Downloads replace their destination atomically only after verification;
  failures preserve the previous file and remove the temporary download.
- Native PNG and WAV diagnostics need no pip packages. Image inputs outside
  their native support can need ImageMagick (`magick`); read the selected helper.
- Browser/Three.js examples are target-project templates, not Node programs.
  They need the target's compatible Three.js and browser/WebGPU support.

No optional engine, browser, model optimizer, Python package, or network access
is required merely to discover and read these skills.

## Validation and license

Repository development uses `npm --workspace @mopeyjellyfish/pi-games test` for
helper behavior. Pi source/packed discovery and package-content checks are
separate from those tests. A helper check is not playable-game acceptance.

The package combines MIT and Apache-2.0 material. See the
[third-party notices](THIRD_PARTY_NOTICES.md) for pinned sources, per-skill
license terms, and preserved notices. Rust WebAssembly guidance is shipped
only by [`pi-rust`](../rust/README.md), under its own license terms.
