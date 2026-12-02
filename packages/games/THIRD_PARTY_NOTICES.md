# Third-party notices

The package's original guidance, helpers, and integration changes use the MIT
license in `LICENSE`. Imported unmarked material is redistributed with the
owner's permission under that license.
Package integration normalizes formatting, replaces personal script paths,
adds selective routing and helper tests, and repairs local-server traversal,
space-containing installation paths, and browser startup cleanup.

## Three.js performance

`skills/threejs-performance/SKILL.md` derives from
[cloudai-x/threejs-skills](https://github.com/cloudai-x/threejs-skills/tree/0e181866f095b5f06d005133876e926515390d95/skills/threejs-performance)
at commit `0e181866f095b5f06d005133876e926515390d95`.
Copyright (c) 2026 CloudAI-X. Its original MIT notice is preserved in
`skills/threejs-performance/LICENSE`.

## Three.js examples

The examples in `skills/webgpu-threejs-tsl/examples/` credit
[mrdoob/three.js](https://github.com/mrdoob/three.js) under MIT.
Their original credit comments remain in place. The upstream r187 notice,
Copyright © 2010-2026 three.js authors, is preserved in
`skills/webgpu-threejs-tsl/LICENSE`.

## Gameplay specialists

Five skills are modified adaptations of
[`gamedev-skills/awesome-gamedev-agent-skills`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/tree/93d39af1870675611f2542b4aa417cd42b2314a0)
at commit `93d39af1870675611f2542b4aa417cd42b2314a0`, under Apache-2.0.
Copyright 2026 Abhishek Barali and the awesome-gamedev-agent-skills contributors.
The original [LICENSE](licenses/awesome-gamedev-agent-skills/LICENSE) and
[NOTICE](licenses/awesome-gamedev-agent-skills/NOTICE) are included unchanged.

| Local skill      | Pinned upstream directory                                                                                                                                                             | Adaptation                                                                                                                        |
| ---------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------- |
| `input-systems`  | [`skills/disciplines/input-systems`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/tree/93d39af1870675611f2542b4aa417cd42b2314a0/skills/disciplines/input-systems)   | Reworks the skill and buffering/accessibility guidance for portable action capture and browser/engine adapters.                   |
| `game-ui-ux`     | [`skills/disciplines/game-ui-ux`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/tree/93d39af1870675611f2542b4aa417cd42b2314a0/skills/disciplines/game-ui-ux)         | Combines layout and flow guidance with DOM options and controller proof.                                                          |
| `game-ai`        | [`skills/disciplines/game-ai`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/tree/93d39af1870675611f2542b4aa417cd42b2314a0/skills/disciplines/game-ai)               | Reworks perception, decisions, and steering. Adapts pathfinding into `references/navigation.md`.                                  |
| `procedural-gen` | [`skills/disciplines/procedural-gen`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/tree/93d39af1870675611f2542b4aa417cd42b2314a0/skills/disciplines/procedural-gen) | Consolidates dungeon and noise references into `references/generation-patterns.md` and adds replay checks across target runtimes. |
| `platformer`     | [`skills/genres/platformer`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/tree/93d39af1870675611f2542b4aa417cd42b2314a0/skills/genres/platformer)                   | Combines the skill and feel-tuning reference into fixed-tick guidance. Does not ship the upstream tuner script.                   |

## Three.js animation

`skills/threejs-animation/SKILL.md` adapts
[`cloudai-x/threejs-skills/skills/threejs-animation`](https://github.com/cloudai-x/threejs-skills/tree/0e181866f095b5f06d005133876e926515390d95/skills/threejs-animation)
at commit `0e181866f095b5f06d005133876e926515390d95`.
Copyright (c) 2026 CloudAI-X. The original MIT notice is preserved in
[`skills/threejs-animation/LICENSE`](skills/threejs-animation/LICENSE).
The adaptation focuses on clip playback, game-loop ownership, and cleanup.

## Blender animation

`skills/blender-animation/SKILL.md` and its headless recipes adapt
[`roble3/cc-blender-skill/plugin/skills/blender-animation`](https://github.com/roble3/cc-blender-skill/tree/a2634b588e80265e796aa53f8ab178d75105c2af/plugin/skills/blender-animation)
at commit `a2634b588e80265e796aa53f8ab178d75105c2af`.
Copyright (c) 2026 RobLe3. The original MIT notice is preserved in
[`skills/blender-animation/LICENSE`](skills/blender-animation/LICENSE).
The adaptation replaces MCP with headless `bpy` workflows and adds GLB
export verification. The upstream tool allowlist and evaluation files are not
included.

## External assets and documentation

External documentation links do not include that documentation in this package.
Poly Haven assets are downloaded only on request; they are not bundled here.
The download helper records their CC0 attribution separately.
