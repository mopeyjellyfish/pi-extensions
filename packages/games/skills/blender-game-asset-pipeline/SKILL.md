---
name: blender-game-asset-pipeline
description: "Headless Blender (`--background --python`) game asset authoring, CAD/SketchUp mesh conditioning, CC0 Poly Haven PBR/HDRI sourcing (`scripts/fetch_polyhaven_cc0.py`), and automated anti-programmer-box geometry gating (`scripts/box_score.py`). Use when generating, conditioning, baking, or auditing 3D props, modular environment kits, architecture, weapons, or vehicles for games."
---

# Blender Game Asset Pipeline & Anti-Box Gate

Resolve script paths from this installed skill directory. In the examples,
`$SKILL_DIR` is that resolved absolute directory, not a personal installation
path. Keep input and output paths relative to the target project. Check Blender
and optional network permissions before use. Resolve companion skills by
installed name and report an unavailable companion rather than guess its path.

Left unguarded, coding agents build 3D game assets by stacking `bpy.ops.mesh.primitive_cube_add()` boxes with flat procedural noise colors — producing unmistakable "programmer graybox" worlds. Equally often, agents import community CAD/SketchUp `.glb`/`.obj` models with inverted backface normals, double-sided duplicate shells, `100x` scale errors, and 60+ unmerged material slots.

This skill defines a repeatable headless Blender pipeline plus two zero-dependency CLI tools:

- `scripts/box_score.py` — Audits any `.glb` binary for programmer-box geometry, inverted normals, and missing UVs.
- `scripts/fetch_polyhaven_cc0.py` — Searches and downloads CC0 scanned PBR texture sets & HDRI skies from Poly Haven with MD5 verification, real-world physical meter dimensions, and automatic `ATTRIBUTION.md` logging.

For authored surface families, read
[material look development](references/material-look-development.md) before
building the kit. It covers swatches, texture scale, baking, export wiring, and
target-renderer proof. Resolve `game-art-direction` for a missing visual brief
and `threejs-environment-art` for runtime world assembly, not for the bake.

---

## 1. Anti-Box Modeling Rules in Headless Blender (`bpy`)

1. **Ban Raw `primitive_cube_add` Silhouettes in Near-Field Assets:**
   - **Linear / Architectural Kits (barriers, curbs, rails, pipes, trusses, moldings, cables):** Extrude or sweep a 2D cross-section profile (`bpy.data.curves` bevel profile or `bmesh.ops.spin` / loft) with explicit chamfers, base footings, and drainage/bolt recesses.
   - **Hard-Surface Props (crates, containers, machinery, terminals, weaponry):** Use corrugated/ribbed profiles, boolean recesses, `BEVEL` modifiers (`segments >= 2`, `width` scaled to physical bevel radius `8–25 mm`, `harden_normals = True`), and weighted face normals (`WEIGHTED_NORMAL`).
   - **Organic / Rock / Terrain Cliffs:** Displace subdivided cages with multi-octave Voronoi/Musgrave fracture planes + planar decimation (`DECIMATE` planar/collapse) so silhouettes read as stratified facets, never stretched grid noise or rectangular slabs.

2. **High-to-Low Normal & AO Baking (Cycles Headless):**
   - When runtime triangle budgets are tight, author high-poly detail (corrugations, rivets, panel seams, bevels) on a `*_hi` mesh and bake tangent-space `NORMAL` + `AO` onto a clean `*_lo` UV-unwrapped mesh via `bpy.ops.object.bake(type='NORMAL')` in `CYCLES` (`--background`).

3. **Real-World Physical UV Texel Density:**
   - Standardize scene units (`1.0 = 1 meter`, `+Y` up in glTF, `-Z` forward).
   - Never apply arbitrary `uv * 10.0` tiling! Match UV tiling to the scanned texture's physical `dimensions_m` reported by `fetch_polyhaven_cc0.py` (e.g., if a scanned asphalt map covers `2.4 m x 2.4 m`, scale UVs by `1.0 / 2.4` per meter).

---

## 2. Conditioning Imported Community / CAD / SketchUp Models

Before shipping any third-party CC0 / CC-BY `.blend`, `.obj`, `.fbx`, or `.glb`:

1. **Normalize Transform & Bounds:** Apply scale/rotation (`Ctrl+A` / `transform_apply`), align ground contact (`min_y = 0.0`), and center lateral/longitudinal pivot consistently.
2. **Repair Inverted / Double-Sided Normals:**
   - SketchUp and CAD exports routinely paint exterior materials onto **backfaces** (`dot(face.normal, face_center - interior_spine) < 0`).
   - Do **not** blindly trust `bmesh.ops.recalc_face_normals` on non-manifold multi-shell meshes! Test exterior material faces against an interior spine/centroid vector and flip faces whose outward dot product is negative, or weld duplicate backfaces (`remove_doubles(dist=0.0005)`).
3. **Consolidate Material Slots & Textures:** Merge fragmented material slots into clean semantic PBR materials (`sRGB` on BaseColor/Emissive only; `Non-Color` / linear on Normal, Roughness, Metallic, AO/ORM!).
4. **Inspect Visually From All 6 Angles:** Pair `box_score.py` with the installed `threejs-model-inspect` skill's `scripts/render.mjs` to inspect a 6-view contact sheet before wiring into the game. Use the host's owned-browser tool when required by its cleanup contract.

---

## 3. Sourcing Scanned CC0 PBR & HDRIs (`scripts/fetch_polyhaven_cc0.py`)

Never paint `128x128` Python RGB noise arrays for asphalt, concrete, metal, wood, rock, or skies when CC0 scanned PBR sets and HDRIs can be fetched cleanly:

```bash
# Search CC0 HDRIs or PBR textures
python3 "$SKILL_DIR/scripts/fetch_polyhaven_cc0.py" \
  --search "coastal sunset" --type hdris

# Download a 2K HDRI sky and log CC0 credit to ATTRIBUTION.md
python3 "$SKILL_DIR/scripts/fetch_polyhaven_cc0.py" \
  --id kloofendal_48d_partly_cloudy_puresky --type hdris --res 2k \
  --out-dir assets/hdri --attribution ATTRIBUTION.md

# Download a 2K PBR texture set (Diffuse, nor_gl, arm [AO+Rough+Metal]) + real-world meter scale
python3 "$SKILL_DIR/scripts/fetch_polyhaven_cc0.py" \
  --id asphalt_02 --type textures --res 2k \
  --out-dir assets/textures/asphalt_02 --attribution ATTRIBUTION.md
```

> **Three.js / glTF ORM Tip:** Poly Haven's `arm` map packs Ambient Occlusion (`R`), Roughness (`G`), and Metallic (`B`) into one texture — matching glTF / Three.js `aoMap` + `roughnessMap` + `metalnessMap` channel layout in a single sampler!

---

## 4. Automated Geometry Quality Gate (`scripts/box_score.py`)

Run `box_score.py` on every near-field or hero `.glb` asset before accepting it into the build:

```bash
python3 "$SKILL_DIR/scripts/box_score.py" \
  path/to/asset.glb --require-uvs --per-mesh
```

### Default Pass Criteria (Exit Code `0` = PASS, `2` = FAIL)

- **`axis_aligned_area_ratio <= 0.85`** (`--max-axis-ratio`): Fraction of total triangle surface area whose geometric face normal lies within `~10 deg` (`max(|nx|,|ny|,|nz|) >= 0.985`) of a cardinal X/Y/Z axis. Stacked axis-aligned cubes score `1.00`; beveled/chamfered/curved game art scores `0.10 – 0.75`.
- **`distinct_normal_bins >= 12`** (`--min-normal-bins`): Number of octahedral hemisphere directions carrying `>= 0.5%` of surface area (a raw box has `<= 6`).
- **`outward_area_ratio >= 0.60`** (`--min-outward-ratio`): Catches inside-out / inverted normal exports.
- **`has_uvs == True`** (when `--require-uvs` is set).

Self-test at any time:

```bash
python3 "$SKILL_DIR/scripts/box_score.py" --self-test
```
