# Game development skills

An independently installable Pi skill package for game creation, gameplay,
Three.js rendering, assets, audio, and focused diagnostics. It ships 21 imported
specialists plus the `game-development` triage entry. It adds no Pi runtime
extension and does not install an engine or preload full skill instructions.

## Install and use

From a reviewed local checkout:

```sh
pi install ./packages/games
```

When published, install `npm:@mopeyjellyfish/pi-games`. Start a fresh Pi session
or use `/reload` after changing installed skills. If the same skill names exist
in personal directories, keep only the intended copy enabled to avoid
first-discovered-name collisions.

```text
/skill:game-development build a plain JavaScript Canvas game with a playable win/reset loop
/skill:camera-systems fix the follow camera in this game
/skill:threejs-model-inspect inspect the supplied GLB
```

Pi advertises skill metadata and loads full instructions on demand. The triage
entry maps concrete work to installed skill names. It passes only selected paths
into delegated implementation. See [the selection map](skills/game-development/SKILL.md).
Engineering, frontend, Rust, and agent packages are optional companions, not
package dependencies. A missing companion is reported with a bounded fallback;
no unavailable skill or proof is claimed.

## Preferred new-game architecture

For new unconstrained high-quality 2D and 3D web games, recommend Three.js
rendering and Blender model/texture work where applicable. Prefer Rust/Wasm
for CPU-heavy game loops or simulation; a greenfield CPU-heavy requirement
selects `rust-wasm` before source files exist. Use standalone `bevy_ecs` only
when many interacting entities/components/systems justify it, not the full
Bevy engine or a replacement renderer. Existing stacks, explicit engine choices,
lightweight games, and non-game/non-Wasm work keep their appropriate methods.

JavaScript coordinates browser input and Three.js rendering. Rust simulation
uses fixed steps with batched inputs and render-state buffers, not per-entity
Wasm calls. Measure simulation, transfer, and rendering budgets on target devices
in both 2D and 3D. See the triage skill's practical integration guidance. These
preferences install no dependencies or templates and do not promise AAA quality.

## Manual selection examples

These are expected routing examples, not automated tests of document text.
Verify discovery in the target Pi session, then inspect the selected paths
before implementation:

| Request and evidence                                                                                              | Selection                                                                                                                                                  | Not selected                                                           |
| ----------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------- |
| Explicit plain JavaScript Canvas game, input/win/reset loop                                                       | `game-development`; `game-loop-and-visual-critic` for playable proof                                                                                       | Rust, Three.js, WebGPU, Blender                                        |
| New lightweight 2D web puzzle, no CPU-heavy simulation                                                            | Recommend Three.js rendering with a JavaScript loop; `game-development` and applicable playable proof                                                      | Rust/Wasm, ECS, Blender, and WebGPU by default                         |
| Greenfield 2D or 3D web crowd game with a stated CPU-heavy simulation and many interacting entities, no files yet | Recommend Three.js + Rust/Wasm; select installed `rust-wasm` now; consider standalone `bevy_ecs` for components/systems and asset methods only when needed | Full Bevy engine, renderer replacement, or the full specialist catalog |
| Three.js racer with a Rust `wasm-bindgen` simulation                                                              | `game-development`, `sim-feel-and-continuity-lab`; installed `rust-wasm` for its actual boundary; camera or rendering methods only when needed             | Every other Three.js specialist by default                             |
| Same Rust/Wasm game, but Rust companion is absent                                                                 | Same applicable game skills; record missing `rust-wasm` and use target-repository Rust/Wasm standards in the direct parent                                 | A guessed sibling path or a hard Rust package dependency               |
| Non-game Rust WASI component                                                                                      | Direct `rust-wasm` from the Rust package                                                                                                                   | `game-development` and game specialists                                |
| Browser game with a third-party `.wasm` decoder, no Rust work                                                     | Applicable game methods only                                                                                                                               | `rust-wasm`                                                            |
| Non-game TypeScript API change                                                                                    | Target engineering/TypeScript methods                                                                                                                      | Game and Rust/Wasm methods                                             |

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

MIT. See [third-party notices](THIRD_PARTY_NOTICES.md) for the preserved
CloudAI-X and three.js MIT notices. Rust WebAssembly guidance is shipped only
by [`pi-rust`](../rust/README.md), under its own license terms.
