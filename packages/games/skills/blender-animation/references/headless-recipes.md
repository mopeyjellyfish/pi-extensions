# Headless Blender recipes

Adapted by `pi-games` from RobLe3's `blender-animation` and its overview.
See the package's [third-party notices](../../../THIRD_PARTY_NOTICES.md).
Use these recipes to write the target's local script. Do not install Blender
or assume a particular rig, scene, or export configuration.

## Key a named object in Blender 5.x

This example expects an unanimated `Prop` in a trusted `.blend`. It creates
one named Action and changes only its X-location curve. A frame range of 1
through 25 has 24 intervals, or one second at 24 fps.

```python
import bpy
from bpy_extras.anim_utils import action_get_channelbag_for_slot

scene = bpy.context.scene
prop = bpy.data.objects["Prop"]
scene.render.fps = 24
scene.render.fps_base = 1.0
scene.frame_start, scene.frame_end = 1, 25
start_x = prop.location.x
for frame, offset in [(1, 0.0), (13, 1.0), (25, 0.0)]:
    scene.frame_set(frame)
    prop.location.x = start_x + offset
    if not prop.keyframe_insert(data_path="location", index=0, frame=frame):
        raise RuntimeError(f"Could not key Prop at frame {frame}")

anim = prop.animation_data
anim.action.name = "PropSway"
bag = action_get_channelbag_for_slot(anim.action, anim.action_slot)
if bag is None:
    raise RuntimeError("Missing channelbag for Prop's Action slot")
curve = bag.fcurves.find("location", index=0)
if curve is None:
    raise RuntimeError("Missing X-location curve")
for key in curve.keyframe_points:
    key.interpolation = "BEZIER"
    key.handle_left_type = "AUTO_CLAMPED"
    key.handle_right_type = "AUTO_CLAMPED"
curve.update()
```

For older Blender, check the installed Action API. Use `action.fcurves` only
for a legacy Action. For layered Actions with multiple strips, locate the
specific strip and slot rather than assuming the first matching channelbag
is the one to edit. When editing existing work, preserve unrelated tracks and
make the intended edit repeatable without duplicating keys, Actions or strips.

## Shape keys, Actions, and export

- Add a `Basis` if there is no shape-key data, then create a named relative
  shape key. Set the changed vertex coordinates through `key.data[index].co`
  without changing topology or vertex order. Key its `value`, not the vertex
  array. Inspect `mesh.data.shape_keys.animation_data` for the weight Action.
- To reuse clips in Blender, name each Action and bind the intended slot. Use
  NLA strips to set repeat, scale, blend and placement without editing source
  keys. Avoid also leaving the same Action active on the timeline unless the
  double evaluation is intentional. Check the evaluated result at overlap and
  loop boundaries. For driven or constrained motion, verify bakes after
  removing or disabling the original influence on an export copy.
- Before saving, check sampled values on the evaluated object or pose. Save
  to a new path with `bpy.ops.wm.save_as_mainfile(filepath=...)` and check the
  result. Use `bpy.ops.export_scene.gltf` with explicit paths and compatible
  options. Inspect the installed exporter's supported animation modes. Match
  the mode to the asset contract (separate Actions, NLA tracks, or evaluated
  scene motion). Restrict export to the intended rig and objects. Do not
  export unrelated Actions as side effects of a selection or naming guess.
  If a loop must begin at time zero, use `export_anim_slide_to_zero=True` on
  supporting versions. Blender 5.3 can otherwise preserve a frame-1 offset in
  the GLB timestamps even when the sampled motion spans exactly one second.
- Inspect the output GLB before replacing any target asset. Confirm intended
  clip count, names, duration, target channels, and a visible mid-clip motion.
  Replay the GLB in the engine to check behavior that the export can change,
  such as interpolated rotations, stitched loops, and morph playback.
