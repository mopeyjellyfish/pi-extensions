---
name: blender-animation
description: Author or repair game animation in headless Blender with bpy. Use for keyframes, F-curves, easing, shape keys, reusable Actions/NLA, drivers, and animated glTF export. Not for Three.js playback or static mesh conditioning.
license: MIT
---

# Blender animation

Adapted by `pi-games` from RobLe3's `blender-animation`. See the package's
[third-party notices](../../THIRD_PARTY_NOTICES.md) for the pinned source.

Start with one named clip that the target game can play. Inspect the source
rig, rest pose, working file, Blender version, export settings, target frames
per second, axes, and whether the clip must be in-place or carry root motion.
Use the target's existing tools and asset directories. This skill does not
require Blender MCP, a GUI, or an add-on install.

## Work headless and preserve the source

Review the script and source asset before processing them. Use a local Blender
installation approved for the project. Do not load an untrusted `.blend` or
enable automatic script execution. Run against a trusted working copy and
write the edited `.blend` and exported GLB to separate output paths.

```sh
blender --background --factory-startup --disable-autoexec source.blend \
  --python-exit-code 1 --python animate.py -- staged-output.blend staged-output.glb
```

`animate.py` is a target-specific script, not a bundled program. Build it with
the [headless recipes](references/headless-recipes.md) and the target's export
settings. Check `blender --version` and the installed `bpy` APIs first. Set
`--python-exit-code` before running the script. Treat context-dependent
operators as a last resort. Use `bpy.data` and data-block methods to edit an
explicitly named object or bone.

## Choose an animation method

| Need                           | Method                                                               |
| ------------------------------ | -------------------------------------------------------------------- |
| Object, light, camera or pose  | Key the correct Blender data block and property                      |
| Natural starts and stops       | Bézier keys with clamped auto handles where overshoot is undesirable |
| Constant motion or a pose hold | Linear or constant interpolation                                     |
| Posed deformation or face      | Relative shape keys and animated weights on unchanged topology       |
| Reuse, retime or layer clips   | Named Actions and NLA strips with explicit slots and ranges          |
| Property linked to another     | A constraint or simple driver, baked if the runtime cannot use it    |

- Set frame rate and clip range deliberately. Key transforms on the intended
  object or pose bone. For a multi-turn spin, use intermediate keys and check
  the exported rotation between frames. An exporter can collapse endpoints
  that represent the same orientation.
- Blender 5.x removed `Action.fcurves`. For layered Actions, edit the
  channelbag belonging to the animated data block's slot, not all curves on
  the Action. Do not use unrelated slots as a compatibility fallback.
- Add anticipation and follow-through only where they improve readability.
  For a looping clip, verify start/end poses and the velocity across the seam.
  Keep authored root motion separate from game movement where required.
- Drivers, constraints, easing modes, and NLA mixing do not execute as Blender
  systems in glTF. Bake the evaluated motion where needed and inspect the
  exported channels. Key shape weights, keep vertex order, and verify exported
  morph names. Avoid assuming a driver or rig control survives export.

## Verify the source and exported clip

Sample start, middle, end, and the loop join with `scene.frame_set()`. Inspect
pose or transform values and render representative frames when appearance
matters. In the exported GLB, verify named clips, duration in seconds, intended
channels, and morph targets. Then play the clip in the target engine, including
its loop or transition. Use `threejs-animation` only when implementing Three.js
playback. A successful export is not proof that the game plays the clip well.
