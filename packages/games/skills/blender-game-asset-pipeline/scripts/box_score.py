#!/usr/bin/env python3
"""box_score.py: Zero-dependency binary glTF (.glb / .gltf) geometry quality & anti-box auditor.

Measures directly from raw glTF buffers (no Blender or third-party packages needed):
  - Triangle count & total surface area (m^2)
  - Axis-aligned surface-area ratio (fraction of area with max(|nx|,|ny|,|nz|) >= 0.985)
    -> Pure programmer boxes score ~1.00; beveled/profiled/organic assets score < 0.78.
  - Distinct normal direction bins (64-cell octahedral sphere quantization, >= 0.5% area each)
    -> Axis-aligned boxes hit <= 6 bins; real game art hits >= 12-50+ bins.
  - Outward normal coherence (area fraction where vertex/face normal points away from mesh centroid)
  - UV presence & non-zero UV bounding span

Exit codes:
  0 = PASS
  1 = Usage / IO error
  2 = Geometry gate FAILED (programmer box, inverted normals, or missing UVs)
"""

from __future__ import annotations

import argparse
import base64
import json
import math
import re
import struct
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

GLB_MAGIC = 0x46546C67
CHUNK_JSON = 0x4E4F534A
CHUNK_BIN = 0x004E4942

COMP_FMT = {
    5120: ("b", 1),
    5121: ("B", 1),
    5122: ("h", 2),
    5123: ("H", 2),
    5125: ("I", 4),
    5126: ("f", 4),
}
TYPE_COUNTS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def load_gltf(path: Path) -> Tuple[Dict[str, Any], List[bytes]]:
    raw = path.read_bytes()
    if len(raw) >= 12 and struct.unpack_from("<I", raw, 0)[0] == GLB_MAGIC:
        offset = 12
        gltf_json: Optional[Dict[str, Any]] = None
        bin_chunk = b""
        while offset + 8 <= len(raw):
            chunk_len, chunk_type = struct.unpack_from("<II", raw, offset)
            offset += 8
            payload = raw[offset : offset + chunk_len]
            offset += chunk_len
            if chunk_type == CHUNK_JSON:
                gltf_json = json.loads(payload.decode("utf-8"))
            elif chunk_type == CHUNK_BIN:
                bin_chunk = payload
        if gltf_json is None:
            raise ValueError(f"Missing JSON chunk in GLB: {path}")
        buffers = [bin_chunk]
        for b in gltf_json.get("buffers", [])[1:]:
            uri = b.get("uri", "")
            if uri.startswith("data:"):
                buffers.append(base64.b64decode(uri.split(",", 1)[1]))
            elif uri:
                buffers.append((path.parent / uri).read_bytes())
        return gltf_json, buffers

    gltf_json = json.loads(raw.decode("utf-8"))
    buffers = []
    for b in gltf_json.get("buffers", []):
        uri = b.get("uri", "")
        if uri.startswith("data:"):
            buffers.append(base64.b64decode(uri.split(",", 1)[1]))
        elif uri:
            buffers.append((path.parent / uri).read_bytes())
        else:
            buffers.append(b"")
    return gltf_json, buffers


def read_accessor(gltf: Dict[str, Any], buffers: List[bytes], acc_idx: int) -> List[Tuple[float, ...]]:
    acc = gltf["accessors"][acc_idx]
    if "sparse" in acc or "bufferView" not in acc:
        return []
    bv = gltf["bufferViews"][acc["bufferView"]]
    buf = buffers[bv.get("buffer", 0)]
    fmt_char, comp_size = COMP_FMT[acc["componentType"]]
    num_comp = TYPE_COUNTS[acc["type"]]
    elem_size = comp_size * num_comp
    stride = bv.get("byteStride", elem_size)
    base_offset = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    count = acc["count"]
    unpack_fmt = "<" + (fmt_char * num_comp)
    out: List[Tuple[float, ...]] = []
    for i in range(count):
        off = base_offset + i * stride
        vals = struct.unpack_from(unpack_fmt, buf, off)
        if acc.get("normalized"):
            if acc["componentType"] == 5121:
                vals = tuple(v / 255.0 for v in vals)
            elif acc["componentType"] == 5123:
                vals = tuple(v / 65535.0 for v in vals)
            elif acc["componentType"] == 5120:
                vals = tuple(max(-1.0, v / 127.0) for v in vals)
            elif acc["componentType"] == 5122:
                vals = tuple(max(-1.0, v / 32767.0) for v in vals)
        out.append(vals)
    return out


def _oct_bin(nx: float, ny: float, nz: float, grid: int = 8) -> int:
    inv = 1.0 / max(abs(nx) + abs(ny) + abs(nz), 1e-9)
    ox, oy = nx * inv, ny * inv
    if nz < 0.0:
        ox, oy = (1.0 - abs(oy)) * (1.0 if ox >= 0.0 else -1.0), (1.0 - abs(ox)) * (1.0 if oy >= 0.0 else -1.0)
    ix = min(grid - 1, max(0, int((ox * 0.5 + 0.5) * grid)))
    iy = min(grid - 1, max(0, int((oy * 0.5 + 0.5) * grid)))
    return iy * grid + ix


def _mat_mul(a: List[float], b: List[float]) -> List[float]:
    # Column-major 4x4 matrix multiply (glTF convention)
    out = [0.0] * 16
    for col in range(4):
        for row in range(4):
            out[col * 4 + row] = sum(a[k * 4 + row] * b[col * 4 + k] for k in range(4))
    return out


def _trs_to_mat4(node: Dict[str, Any]) -> List[float]:
    if "matrix" in node:
        return [float(x) for x in node["matrix"]]
    t = node.get("translation", [0.0, 0.0, 0.0])
    q = node.get("rotation", [0.0, 0.0, 0.0, 1.0])
    s = node.get("scale", [1.0, 1.0, 1.0])
    x, y, z, w = q
    xx, yy, zz = x * x, y * y, z * z
    xy, xz, yz = x * y, x * z, y * z
    wx, wy, wz = w * x, w * y, w * z
    sx, sy, sz = s
    return [
        (1.0 - 2.0 * (yy + zz)) * sx, (2.0 * (xy + wz)) * sx, (2.0 * (xz - wy)) * sx, 0.0,
        (2.0 * (xy - wz)) * sy, (1.0 - 2.0 * (xx + zz)) * sy, (2.0 * (yz + wx)) * sy, 0.0,
        (2.0 * (xz + wy)) * sz, (2.0 * (yz - wx)) * sz, (1.0 - 2.0 * (xx + yy)) * sz, 0.0,
        float(t[0]), float(t[1]), float(t[2]), 1.0,
    ]


def _xform_pt(m: List[float], p: Tuple[float, ...]) -> Tuple[float, float, float]:
    x, y, z = p[0], p[1], p[2]
    return (
        m[0] * x + m[4] * y + m[8] * z + m[12],
        m[1] * x + m[5] * y + m[9] * z + m[13],
        m[2] * x + m[6] * y + m[10] * z + m[14],
    )


def _xform_dir(m: List[float], d: Tuple[float, ...]) -> Tuple[float, float, float]:
    x, y, z = d[0], d[1], d[2]
    rx = m[0] * x + m[4] * y + m[8] * z
    ry = m[1] * x + m[5] * y + m[9] * z
    rz = m[2] * x + m[6] * y + m[10] * z
    ln = math.sqrt(rx * rx + ry * ry + rz * rz)
    return (rx / ln, ry / ln, rz / ln) if ln > 1e-12 else (0.0, 1.0, 0.0)


def analyze_gltf(
    path: Path,
    max_axis_ratio: float = 0.85,
    min_normal_bins: int = 12,
    min_outward_ratio: float = 0.60,
    require_uvs: bool = False,
    exclude_regex: Optional[str] = None,
) -> Dict[str, Any]:
    gltf, buffers = load_gltf(path)
    nodes = gltf.get("nodes", [])
    meshes = gltf.get("meshes", [])
    excl = re.compile(exclude_regex, re.I) if exclude_regex else None

    # Collect world matrices per mesh instance; fall back to identity for unreferenced meshes
    mesh_instances: List[Tuple[int, List[float]]] = []
    visited = set()

    def walk(node_idx: int, parent_mat: List[float]) -> None:
        if node_idx in visited or node_idx >= len(nodes):
            return
        visited.add(node_idx)
        nd = nodes[node_idx]
        world = _mat_mul(parent_mat, _trs_to_mat4(nd))
        if "mesh" in nd:
            mesh_instances.append((nd["mesh"], world))
        for ch in nd.get("children", []):
            walk(ch, world)

    ident = [1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0]
    if gltf.get("scenes"):
        sc = gltf["scenes"][gltf.get("scene", 0)]
        for root_nd in sc.get("nodes", []):
            walk(root_nd, ident)
    if not mesh_instances:
        for midx in range(len(meshes)):
            mesh_instances.append((midx, ident))

    total_tris = 0
    degenerate_tris = 0
    total_area = 0.0
    axis_area = 0.0
    outward_area = 0.0
    bin_areas = [0.0] * 64
    has_any_uvs = False
    missing_uv_prims = 0
    per_mesh_reports: List[Dict[str, Any]] = []

    bmin = [float("inf")] * 3
    bmax = [float("-inf")] * 3

    for midx, world_mat in mesh_instances:
        mesh = meshes[midx]
        m_name = mesh.get("name", f"mesh_{midx}")
        if excl and excl.search(m_name):
            continue
        m_tris: List[Tuple[Tuple[float, float, float], Tuple[float, float, float], Tuple[float, float, float], float]] = []
        m_min = [float("inf")] * 3
        m_max = [float("-inf")] * 3
        m_uv = False

        for prim in mesh.get("primitives", []):
            if prim.get("mode", 4) != 4:
                continue
            attrs = prim.get("attributes", {})
            if "POSITION" not in attrs:
                continue
            raw_pos = read_accessor(gltf, buffers, attrs["POSITION"])
            if not raw_pos:
                continue
            pos = [_xform_pt(world_mat, p) for p in raw_pos]
            for p in pos:
                for c in range(3):
                    m_min[c] = min(m_min[c], p[c])
                    m_max[c] = max(m_max[c], p[c])
                    bmin[c] = min(bmin[c], p[c])
                    bmax[c] = max(bmax[c], p[c])

            raw_nrm = read_accessor(gltf, buffers, attrs["NORMAL"]) if "NORMAL" in attrs else []
            nrm = [_xform_dir(world_mat, n) for n in raw_nrm] if len(raw_nrm) == len(pos) else []

            if "TEXCOORD_0" in attrs:
                uvs = read_accessor(gltf, buffers, attrs["TEXCOORD_0"])
                if uvs:
                    us = [u[0] for u in uvs]
                    vs = [u[1] for u in uvs]
                    if (max(us) - min(us)) > 1e-5 or (max(vs) - min(vs)) > 1e-5:
                        m_uv = True
                        has_any_uvs = True
                    else:
                        missing_uv_prims += 1
            else:
                missing_uv_prims += 1

            if "indices" in prim:
                indices = [int(i[0]) for i in read_accessor(gltf, buffers, prim["indices"])]
            else:
                indices = list(range(len(pos)))

            for i in range(0, len(indices) - 2, 3):
                i0, i1, i2 = indices[i], indices[i + 1], indices[i + 2]
                p0, p1, p2 = pos[i0], pos[i1], pos[i2]
                e1 = (p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2])
                e2 = (p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2])
                cx = e1[1] * e2[2] - e1[2] * e2[1]
                cy = e1[2] * e2[0] - e1[0] * e2[2]
                cz = e1[0] * e2[1] - e1[1] * e2[0]
                dbl_area = math.sqrt(cx * cx + cy * cy + cz * cz)
                total_tris += 1
                if dbl_area < 1e-10:
                    degenerate_tris += 1
                    continue
                area = 0.5 * dbl_area
                fn = (cx / dbl_area, cy / dbl_area, cz / dbl_area)
                # Local geometric face normal (catches yaw-rotated axis-aligned boxes)
                lp0, lp1, lp2 = raw_pos[i0], raw_pos[i1], raw_pos[i2]
                le1 = (lp1[0] - lp0[0], lp1[1] - lp0[1], lp1[2] - lp0[2])
                le2 = (lp2[0] - lp0[0], lp2[1] - lp0[1], lp2[2] - lp0[2])
                lcx = le1[1] * le2[2] - le1[2] * le2[1]
                lcy = le1[2] * le2[0] - le1[0] * le2[2]
                lcz = le1[0] * le2[1] - le1[1] * le2[0]
                ldbl = max(math.sqrt(lcx * lcx + lcy * lcy + lcz * lcz), 1e-12)
                lfn = (lcx / ldbl, lcy / ldbl, lcz / ldbl)
                # Prefer vertex shading normal average for bevel/smooth-group awareness when aligned with face
                if nrm:
                    vnx = nrm[i0][0] + nrm[i1][0] + nrm[i2][0]
                    vny = nrm[i0][1] + nrm[i1][1] + nrm[i2][1]
                    vnz = nrm[i0][2] + nrm[i1][2] + nrm[i2][2]
                    vlen = math.sqrt(vnx * vnx + vny * vny + vnz * vnz)
                    sn = (vnx / vlen, vny / vlen, vnz / vlen) if vlen > 1e-8 else fn
                else:
                    sn = fn
                fc = ((p0[0] + p1[0] + p2[0]) / 3.0, (p0[1] + p1[1] + p2[1]) / 3.0, (p0[2] + p1[2] + p2[2]) / 3.0)
                m_tris.append((fc, sn, lfn, area))

        if not m_tris:
            continue
        mc = ((m_min[0] + m_max[0]) * 0.5, (m_min[1] + m_max[1]) * 0.5, (m_min[2] + m_max[2]) * 0.5)
        m_area = sum(t[3] for t in m_tris)
        m_axis = 0.0
        m_local_axis = 0.0
        m_out = 0.0
        m_bins = [0.0] * 64
        for fc, sn, lfn, area in m_tris:
            total_area += area
            if max(abs(sn[0]), abs(sn[1]), abs(sn[2])) >= 0.985:
                axis_area += area
                m_axis += area
            if max(abs(lfn[0]), abs(lfn[1]), abs(lfn[2])) >= 0.985:
                m_local_axis += area
            bidx = _oct_bin(sn[0], sn[1], sn[2])
            bin_areas[bidx] += area
            m_bins[bidx] += area
            out_vec = (fc[0] - mc[0], fc[1] - mc[1], fc[2] - mc[2])
            if (sn[0] * out_vec[0] + sn[1] * out_vec[1] + sn[2] * out_vec[2]) >= 0.0:
                outward_area += area
                m_out += area

        m_sig_bins = sum(1 for ba in m_bins if ba >= 0.005 * m_area)
        per_mesh_reports.append(
            {
                "name": m_name,
                "triangles": len(m_tris),
                "area_m2": round(m_area, 4),
                "axis_aligned_area_ratio": round(max(m_axis, m_local_axis) / max(m_area, 1e-12), 4),
                "distinct_normal_bins": m_sig_bins,
                "outward_area_ratio": round(m_out / max(m_area, 1e-12), 4),
                "has_uvs": m_uv,
            }
        )

    axis_ratio = axis_area / max(total_area, 1e-12)
    outward_ratio = outward_area / max(total_area, 1e-12)
    distinct_bins = sum(1 for ba in bin_areas if ba >= 0.005 * max(total_area, 1e-12))
    dims = [round(bmax[i] - bmin[i], 4) if bmax[i] >= bmin[i] else 0.0 for i in range(3)]

    reasons: List[str] = []
    if total_tris == 0:
        reasons.append("no_decoded_triangles (note: decompress Draco/meshopt before running box_score)")
    if axis_ratio > max_axis_ratio:
        reasons.append(f"axis_aligned_area_ratio {axis_ratio:.3f} > {max_axis_ratio:.3f} (programmer-box geometry)")
    if distinct_bins < min_normal_bins:
        reasons.append(f"distinct_normal_bins {distinct_bins} < {min_normal_bins} (insufficient bevel/silhouette curvature)")
    if outward_ratio < min_outward_ratio:
        reasons.append(f"outward_area_ratio {outward_ratio:.3f} < {min_outward_ratio:.3f} (inverted/backface normals)")
    if require_uvs and (not has_any_uvs or missing_uv_prims > 0):
        reasons.append(f"missing_or_zero_area_uvs (missing_primitives={missing_uv_prims})")

    return {
        "file": str(path),
        "passed": len(reasons) == 0,
        "triangles": total_tris,
        "degenerate_triangles": degenerate_tris,
        "surface_area_m2": round(total_area, 4),
        "dimensions_m": dims,
        "axis_aligned_area_ratio": round(axis_ratio, 4),
        "distinct_normal_bins": distinct_bins,
        "outward_area_ratio": round(outward_ratio, 4),
        "has_uvs": has_any_uvs,
        "missing_uv_primitives": missing_uv_prims,
        "reasons": reasons,
        "meshes": per_mesh_reports,
    }


def _write_minimal_glb(path: Path, verts: List[Tuple[float, float, float]], tris: List[Tuple[int, int, int]]) -> None:
    pos_bytes = b"".join(struct.pack("<fff", *v) for v in verts)
    idx_bytes = b"".join(struct.pack("<HHH", *t) for t in tris)
    while len(idx_bytes) % 4:
        idx_bytes += b"\x00"
    bin_blob = pos_bytes + idx_bytes
    while len(bin_blob) % 4:
        bin_blob += b"\x00"

    gltf = {
        "asset": {"version": "2.0"},
        "buffers": [{"byteLength": len(bin_blob)}],
        "bufferViews": [
            {"buffer": 0, "byteOffset": 0, "byteLength": len(pos_bytes)},
            {"buffer": 0, "byteOffset": len(pos_bytes), "byteLength": len(tris) * 6},
        ],
        "accessors": [
            {"bufferView": 0, "componentType": 5126, "count": len(verts), "type": "VEC3"},
            {"bufferView": 1, "componentType": 5123, "count": len(tris) * 3, "type": "SCALAR"},
        ],
        "meshes": [{"name": "test_mesh", "primitives": [{"attributes": {"POSITION": 0}, "indices": 1}]}],
        "nodes": [{"mesh": 0}],
        "scenes": [{"nodes": [0]}],
        "scene": 0,
    }
    jb = json.dumps(gltf).encode("utf-8")
    while len(jb) % 4:
        jb += b" "
    total_len = 12 + 8 + len(jb) + 8 + len(bin_blob)
    header = struct.pack("<III", GLB_MAGIC, 2, total_len)
    c_json = struct.pack("<II", len(jb), CHUNK_JSON) + jb
    c_bin = struct.pack("<II", len(bin_blob), CHUNK_BIN) + bin_blob
    path.write_bytes(header + c_json + c_bin)


def _run_self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        # 1. Pure axis-aligned cube -> MUST FAIL
        cube_v = [
            (-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
            (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1),
        ]
        cube_t = [
            (0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7),
            (0, 1, 5), (0, 5, 4), (2, 3, 7), (2, 7, 6),
            (0, 4, 7), (0, 7, 3), (1, 2, 6), (1, 6, 5),
        ]
        cube_path = tdir / "cube.glb"
        _write_minimal_glb(cube_path, cube_v, cube_t)
        r_cube = analyze_gltf(cube_path)
        assert not r_cube["passed"], f"Expected cube to fail box_score, got: {r_cube}"
        assert r_cube["axis_aligned_area_ratio"] > 0.99, r_cube

        # 2. Inverted-winding UV-sphere -> MUST FAIL outward normal check
        sp_v: List[Tuple[float, float, float]] = []
        sp_t_in: List[Tuple[int, int, int]] = []
        sp_t_out: List[Tuple[int, int, int]] = []
        rings, segs = 10, 16
        for r in range(rings + 1):
            phi = math.pi * r / rings
            for s in range(segs):
                th = 2.0 * math.pi * s / segs
                sp_v.append((math.sin(phi) * math.cos(th), math.cos(phi), math.sin(phi) * math.sin(th)))
        for r in range(rings):
            for s in range(segs):
                ns = (s + 1) % segs
                a, b = r * segs + s, r * segs + ns
                c, d = (r + 1) * segs + s, (r + 1) * segs + ns
                if r > 0:
                    sp_t_in.append((a, c, b))
                    sp_t_out.append((a, b, c))
                if r < rings - 1:
                    sp_t_in.append((b, c, d))
                    sp_t_out.append((b, d, c))
        inv_path = tdir / "sphere_inverted.glb"
        _write_minimal_glb(inv_path, sp_v, sp_t_in)
        r_inv = analyze_gltf(inv_path)
        assert not r_inv["passed"] and r_inv["outward_area_ratio"] < 0.1, f"Expected inverted sphere to fail: {r_inv}"

        # 3. Outward-winding UV-sphere -> MUST PASS
        sp_path = tdir / "sphere_outward.glb"
        _write_minimal_glb(sp_path, sp_v, sp_t_out)
        r_sp = analyze_gltf(sp_path)
        assert r_sp["passed"], f"Expected curved mesh to pass box_score, got: {r_sp}"

    print("box_score.py self-test PASSED (cube=FAIL, inverted_normals=FAIL, curved_outward=PASS)")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit a .glb/.gltf asset for programmer-box geometry, normals, and UVs.")
    ap.add_argument("model", nargs="?", help="Path to .glb or .gltf file")
    ap.add_argument("--max-axis-ratio", type=float, default=0.85, help="Max allowed cardinal axis-aligned area fraction (default: 0.85)")
    ap.add_argument("--min-normal-bins", type=int, default=12, help="Min distinct octahedral normal bins >=0.5%% area (default: 12)")
    ap.add_argument("--min-outward-ratio", type=float, default=0.60, help="Min outward normal area ratio (default: 0.60)")
    ap.add_argument("--exclude-regex", help="Regex of mesh names to ignore (e.g. 'sea|water|ground_plane')")
    ap.add_argument("--require-uvs", action="store_true", help="Fail if TEXCOORD_0 is missing or zero-area")
    ap.add_argument("--per-mesh", action="store_true", help="Print breakdown per mesh node")
    ap.add_argument("--json", action="store_true", help="Print JSON report")
    ap.add_argument("--self-test", action="store_true", help="Run synthetic GLB pass/fail verification")
    args = ap.parse_args()

    if args.self_test:
        return _run_self_test()
    if not args.model:
        ap.print_help()
        return 1

    report = analyze_gltf(
        Path(args.model),
        max_axis_ratio=args.max_axis_ratio,
        min_normal_bins=args.min_normal_bins,
        min_outward_ratio=args.min_outward_ratio,
        require_uvs=args.require_uvs,
        exclude_regex=args.exclude_regex,
    )

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        status = "PASS" if report["passed"] else "FAIL"
        print(
            f"[{status}] {report['file']}: tris={report['triangles']} area={report['surface_area_m2']}m^2 "
            f"dims={report['dimensions_m']}m axis_ratio={report['axis_aligned_area_ratio']:.3f} "
            f"normal_bins={report['distinct_normal_bins']} outward={report['outward_area_ratio']:.3f} uvs={report['has_uvs']}"
        )
        if args.per_mesh:
            for m in report["meshes"]:
                print(
                    f"  mesh {m['name']:28s} tris={m['triangles']:6d} axis={m['axis_aligned_area_ratio']:.3f} "
                    f"bins={m['distinct_normal_bins']:2d} outward={m['outward_area_ratio']:.3f} uvs={m['has_uvs']}"
                )
        for r in report["reasons"]:
            print(f"  ! {r}")

    return 0 if report["passed"] else 2


if __name__ == "__main__":
    sys.exit(main())
