# Blender material look development

Author one swatch and one representative mesh before building a material
library. Judge the exported material in the target renderer, not only in
Blender's preview lighting. Use the accepted material roles, player distance,
and lighting envelope as the brief.

## Separate material scales

| Scale                                       | Author it in                          | Check                                          |
| ------------------------------------------- | ------------------------------------- | ---------------------------------------------- |
| Large shape: lip, bevel, missing corner     | Geometry                              | Readable in single-sided clay at play distance |
| Medium variation: joints, runoff, edge wear | UV masks, decals, or material zones   | Variation has a cause and follows the mesh     |
| Fine grain and scratches                    | Mipmapped normal and roughness detail | The surface stays stable during camera motion  |

Make a plain baseline first. Set facing, UV scale, base color, metalness, and
roughness before adding wear. Leave lighting out of base color. Use edge or
curvature masks where contact exposes a different substrate, not on every edge.
Keep world-scale grime where it has a plausible cause. Reduce the amplitude or
frequency of detail that vanishes or sparkles at the intended distance.

## Bake a small material family

For a painted utility panel, start with a dielectric coat and a small exposed
metal mask on handled edges. Keep chipped areas distinct by roughness and
reflection, not just color. Compare the coat, base metal, and rubber seal on the
same mesh in a neutral key/fill setup. Keep the bevel only where it contributes
to the silhouette or a visible highlight. Give the seal its own shape before
trying to imply its entire depth in a normal map.

1. Apply scale on the export copy. Unwrap the low mesh and reserve gutter space
   for bake dilation and lower mips. Avoid UV overlap on unique bakes. Set the
   same triangulation and tangent convention for the bake and export.
2. For projected detail, select the high mesh and make the low mesh active.
   In Cycles, enable selected-to-active and set the target image node active.
   Adjust cage or ray distance to prevent hits from the opposite side. Inspect
   seams, cavities, and grazing highlights before baking the whole asset set.
3. Bake procedural channels into images for portable glTF. Use tangent-space
   normals and the target's expected normal-map orientation. Use sRGB for base
   color and emissive color images. Use Non-Color for masks, normals, and packed
   occlusion/roughness/metalness data (R/G/B). If baking AO, retain the intended
   occlusion input in export rather than multiplying it into base color.
4. Wire an exportable Principled BSDF graph and export a self-contained GLB.
   Inspect the actual GLB material slots, image dimensions, and channel wiring.
   Blender procedural nodes and arbitrary math do not transfer as live shaders.
   If a surface needs runtime behavior, document the baked baseline and pass
   the required masks and units to the target's material implementation.

## Prove material separation

Record identical swatch and gameplay-distance views under a neutral key/fill,
then under task lighting. Capture lit, albedo, roughness, and clay where the
renderer supports them. Orbit through a grazing highlight and move through the
intended near-to-far range. If the file looks wrong, compare the baked maps and
an ungraded render before changing exposure or layering more wear. Reject a
lost coat/metal distinction, flipped normal response, visible UV seams, or
fine grain that shimmers. Record what was inspected in Blender versus the
exported asset in the target renderer. If only Blender ran, do not claim GLB
look parity.
