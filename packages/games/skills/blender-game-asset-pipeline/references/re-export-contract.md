# Blender game asset re-export contract

Keep the `.blend` file and source textures as the editable source. Use an
unoptimized reference GLB as the comparison baseline.
Do not introduce USD or another intermediate format unless an upstream tool
or collaborator needs it.

## Define the bindings before the first export

Pin the Blender version and record the export settings in the target project.
For each asset, write the contract that gameplay depends on:

- Units and scale, including at least one known dimension.
- Pivot position and orientation, with the coordinate space named (Blender or glTF).
- Node names that game code looks up.
- Attachment and interaction points, with their intended transforms.
- Animation clip names and durations.
- Material slots the game changes at runtime.

Only include bindings the game uses. For example, a wall switch can depend on
a hinge pivot, a named interaction node, and an indicator material slot. It
need not reserve names for unrelated screws.

## Test a real source change

1. Edit the `.blend` file or a source texture. Choose an edit you can see in play
   without changing a contract item.
2. Re-export the reference GLB with the pinned settings. For near-field or hero
   assets, run `box_score.py` on the reference or a GLB with decoded geometry.
   It cannot decode Draco or meshopt.
3. If you test optimization, use a separate copy. Keep it only if it gives a
   meaningful measured gain over the reference and passes the checks below.
   Otherwise keep the reference GLB and run the same checks on it.
4. Run the Khronos glTF Validator on the GLB you plan to ship if the validator
   is available. Record any findings or note that it was unavailable. Format
   validity does not prove that the production loader has the required decoders.
5. Load the GLB that will ship with the production loader and decoder settings.
   Play the interaction again. Check every contract item against the loaded
   asset, not just the export report. Ship only a GLB that passes these checks.
6. Record the time from starting the source edit to seeing it in the playable
   build. Name the step that delayed play if the cycle took too long.

Resolve installed `threejs-model-inspect` to check the exported bindings,
`threejs-model-optimize` when optimization is warranted, and
`blender-animation` for changes to source clips. If a companion is missing,
name it and report which checks remain unverified. A smaller file or a valid
GLB cannot replace the production-loader and interaction checks.
