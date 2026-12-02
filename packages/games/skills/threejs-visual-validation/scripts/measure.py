#!/usr/bin/env python3
"""measure.py: compare a render against a target image by quantitative region metrics,
and detect open-water horizon barcodes.

Usage:
  python3 measure.py ref.png render.png [--regions regions.json] [--grid 4x3] [--glow X,Y]
                     [--class NAME:hmin,hmax,smin,vmin] [--sbs out.png] [--diff out.png]
  python3 measure.py render.png --stripes Y0,Y1[,X0,X1]   horizon barcode check (normalised band)
  python3 measure.py --self-test

Zero pip dependencies: uses ImageMagick (`magick`) or native stdlib 8-bit PNG decode/encode.
"""

from __future__ import annotations

import json
import math
import random
import shutil
import struct
import subprocess
import sys
import zlib
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


class RGBImage:
    def __init__(self, width: int, height: int, data: List[float]):
        self.width = width
        self.height = height
        self.data = data  # flat [r, g, b, ...] floats in 0..255, length = width * height * 3


def _write_png_rgb(path: str, img: RGBImage) -> None:
    w, h = img.width, img.height
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        base = y * w * 3
        for x in range(w * 3):
            raw.append(max(0, min(255, int(round(img.data[base + x])))))

    def chunk(tag: bytes, payload: bytes) -> bytes:
        return struct.pack(">I", len(payload)) + tag + payload + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes(
        b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b"")
    )


def load(p: str, size: Optional[Tuple[int, int]] = None) -> RGBImage:
    magick = shutil.which("magick")
    if magick:
        if size:
            tw, th = size
        else:
            ident = subprocess.run([magick, "identify", "-format", "%w %h", str(p)], capture_output=True, text=True, check=True)
            tw, th = [int(v) for v in ident.stdout.strip().split()[:2]]
        cmd = [magick, str(p)]
        if size:
            cmd += ["-resize", f"{tw}x{th}!"]
        cmd += ["-depth", "8", "rgb:-"]
        raw = subprocess.run(cmd, capture_output=True, check=True).stdout
        return RGBImage(tw, th, [float(b) for b in raw])

    raw_bytes = Path(p).read_bytes()
    if raw_bytes[:8] != b"\x89PNG\r\n\x1a\n":
        raise RuntimeError("Install ImageMagick (`magick`) for non-PNG inputs")
    off = 8
    w = h = bd = ct = il = 0
    idats: List[bytes] = []
    while off + 8 <= len(raw_bytes):
        clen = struct.unpack_from(">I", raw_bytes, off)[0]
        ctype = raw_bytes[off + 4 : off + 8]
        payload = raw_bytes[off + 8 : off + 8 + clen]
        off += 12 + clen
        if ctype == b"IHDR":
            w, h, bd, ct, _, _, il = struct.unpack_from(">IIBBBBB", payload, 0)
        elif ctype == b"IDAT":
            idats.append(payload)
    if bd != 8 or il != 0 or ct not in (2, 6):
        raise RuntimeError("Unsupported PNG subtype without `magick`")
    bpp = 3 if ct == 2 else 4
    stride = w * bpp
    dec = zlib.decompress(b"".join(idats))
    prev = bytearray(stride)
    floats: List[float] = []
    pos = 0
    for _ in range(h):
        ft = dec[pos]
        pos += 1
        row = bytearray(dec[pos : pos + stride])
        pos += stride
        if ft == 1:
            for i in range(bpp, stride):
                row[i] = (row[i] + row[i - bpp]) & 0xFF
        elif ft == 2:
            for i in range(stride):
                row[i] = (row[i] + prev[i]) & 0xFF
        elif ft == 3:
            for i in range(stride):
                a = row[i - bpp] if i >= bpp else 0
                row[i] = (row[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif ft == 4:
            for i in range(stride):
                a = row[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                pv = a + b - c
                pa, pb, pc = abs(pv - a), abs(pv - b), abs(pv - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                row[i] = (row[i] + pr) & 0xFF
        prev = row
        for x in range(w):
            floats.extend((float(row[x * bpp]), float(row[x * bpp + 1]), float(row[x * bpp + 2])))
    if size and (w, h) != size:
        tw, th = size
        resized: List[float] = []
        for y in range(th):
            sy = (y * h) // th
            for x in range(tw):
                sx = (x * w) // tw
                idx = (sy * w + sx) * 3
                resized.extend(floats[idx : idx + 3])
        return RGBImage(tw, th, resized)
    return RGBImage(w, h, floats)


def _pct(sorted_vals: List[float], q: float) -> float:
    if not sorted_vals:
        return 0.0
    pos = (len(sorted_vals) - 1) * (q / 100.0)
    lo = int(math.floor(pos))
    hi = min(len(sorted_vals) - 1, lo + 1)
    f = pos - lo
    return sorted_vals[lo] * (1.0 - f) + sorted_vals[hi] * f


def crop(img: RGBImage, box: List[float]) -> RGBImage:
    W, H = img.width, img.height
    x0 = max(0, min(W - 1, int(box[0] * W)))
    y0 = max(0, min(H - 1, int(box[1] * H)))
    x1 = max(x0 + 1, min(W, int(box[2] * W)))
    y1 = max(y0 + 1, min(H, int(box[3] * H)))
    cw, ch = x1 - x0, y1 - y0
    sub: List[float] = []
    for y in range(y0, y1):
        s0 = (y * W + x0) * 3
        s1 = (y * W + x1) * 3
        sub.extend(img.data[s0:s1])
    return RGBImage(cw, ch, sub)


def region_stats(img: RGBImage, classes: Optional[Dict[str, Tuple[float, float, float, float]]]) -> Dict[str, Any]:
    W, H = img.width, img.height
    n = max(1, W * H)
    d = img.data
    mr = mg = mb = sat_sum = 0.0
    clipped = 0
    L = [0.0] * n
    cls_counts = {k: 0 for k in (classes or {})}

    for i in range(n):
        r, g, b = d[i * 3], d[i * 3 + 1], d[i * 3 + 2]
        mr += r
        mg += g
        mb += b
        L[i] = 0.2126 * r + 0.7152 * g + 0.0722 * b
        mx = max(r, g, b)
        mn = min(r, g, b)
        if mx >= 250.0:
            clipped += 1
        rn, gn, bn = r / 255.0, g / 255.0, b / 255.0
        mxn = mx / 255.0
        mnn = mn / 255.0
        dn = mxn - mnn + 1e-12
        s = (mxn - mnn) / max(mxn, 1e-6) if mxn > 1e-6 else 0.0
        sat_sum += s
        if classes:
            if mxn == rn:
                hue = (((gn - bn) / dn) % 6.0) * 60.0
            elif mxn == gn:
                hue = (((bn - rn) / dn) + 2.0) * 60.0
            else:
                hue = (((rn - gn) / dn) + 4.0) * 60.0
            for cname, (h0, h1, smin, vmin) in classes.items():
                if h0 <= hue <= h1 and s >= smin and mxn >= vmin:
                    cls_counts[cname] += 1

    sL = sorted(L)
    stds: List[float] = []
    for by in range(0, (H // 8) * 8, 8):
        for bx in range(0, (W // 8) * 8, 8):
            blk = [L[(by + dy) * W + (bx + dx)] for dy in range(8) for dx in range(8)]
            mv = sum(blk) / 64.0
            stds.append(math.sqrt(sum((v - mv) ** 2 for v in blk) / 64.0))
    stds.sort()

    out: Dict[str, Any] = {
        "mean": [round(mr / n, 1), round(mg / n, 1), round(mb / n, 1)],
        "pct": {f"p{p}": round(_pct(sL, p), 1) for p in (1, 5, 25, 50, 75, 95, 99)},
        "sat": round(sat_sum / n, 3),
        "local": round(_pct(stds, 50.0), 2) if stds else 0.0,
        "clipped": round(clipped / n, 4),
    }
    if classes:
        out["classes"] = {k: round(cls_counts[k] / n, 4) for k in classes}
    return out


def diff(r: Dict[str, Any], q: Dict[str, Any]) -> Dict[str, Any]:
    d: Dict[str, Any] = {
        "mean": [round(q["mean"][i] - r["mean"][i], 1) for i in range(3)],
        "pct": {k: round(q["pct"][k] - r["pct"][k], 1) for k in r["pct"]},
        "sat": round(q["sat"] - r["sat"], 3),
        "local": round(q["local"] - r["local"], 2),
        "clipped": round(q["clipped"] - r["clipped"], 4),
    }
    if "classes" in r:
        d["classes"] = {k: round(q["classes"][k] - r["classes"][k], 4) for k in r["classes"]}
    return d


def glow_profile(img: RGBImage, cx: float, cy: float, radii: Tuple[int, ...] = (10, 25, 50, 90, 140)) -> Dict[str, Optional[float]]:
    W, H = img.width, img.height
    X, Y = cx * W, cy * H
    buckets: Dict[int, List[float]] = {r: [] for r in radii}
    for y in range(H):
        dy = y - Y
        for x in range(W):
            dist = math.hypot(x - X, dy)
            for r in radii:
                if r - 2 <= dist <= r + 2:
                    idx = (y * W + x) * 3
                    buckets[r].append(0.2126 * img.data[idx] + 0.7152 * img.data[idx + 1] + 0.0722 * img.data[idx + 2])
    return {str(r): (round(sum(v) / len(v), 1) if v else None) for r, v in buckets.items()}


def stripes(img: RGBImage, y0: float, y1: float, x0: float = 0.0, x1: float = 1.0, win: int = 9) -> Dict[str, Any]:
    W, H = img.width, img.height
    ry0 = int(y0 * H)
    ry1 = max(int(y1 * H), ry0 + 2)
    rx0 = int(x0 * W)
    rx1 = max(int(x1 * W), rx0 + win * 3)
    bw = rx1 - rx0
    bh = ry1 - ry0

    rows: List[List[float]] = []
    for y in range(ry0, min(H, ry1)):
        row = []
        for x in range(rx0, min(W, rx1)):
            idx = (y * W + x) * 3
            row.append(0.2126 * img.data[idx] + 0.7152 * img.data[idx + 1] + 0.0722 * img.data[idx + 2])
        rows.append(row)

    half = win // 2

    def hp(seq: List[float]) -> List[float]:
        n = len(seq)
        out = []
        for i in range(win, n - win):
            avg = sum(seq[i - half : i - half + win]) / win
            out.append(seq[i] - avg)
        return out

    hp_rows = [hp(r) for r in rows]
    col_mean = [sum(rows[r][c] for r in range(len(rows))) / len(rows) for c in range(bw)]
    prof = hp(col_mean)
    per_row = (sum(v * v for r in hp_rows for v in r) / max(1, sum(len(r) for r in hp_rows))) + 1e-9
    prof_mse = sum(v * v for v in prof) / max(1, len(prof))
    coherence = prof_mse / per_row
    mean_p = sum(prof) / max(1, len(prof))
    amp = math.sqrt(sum((v - mean_p) ** 2 for v in prof) / max(1, len(prof)))
    return {
        "rows": bh,
        "coherence": round(coherence, 3),
        "amplitude": round(amp, 2),
        "barcode": bool(coherence > max(0.3, 3.0 / max(1, bh)) and amp > 0.5),
    }


def measure(ref: RGBImage, ren: RGBImage, regions=None, grid=None, classes=None, glow=None) -> Dict[str, Any]:
    regs = dict(regions or {})
    if grid:
        gx, gy = grid
        for j in range(gy):
            for i in range(gx):
                regs[f"tile_{i}_{j}"] = [i / gx, j / gy, (i + 1) / gx, (j + 1) / gy]
    regs = {"frame": [0, 0, 1, 1], **regs}
    out: Dict[str, Any] = {}
    for name, box in regs.items():
        r, q = region_stats(crop(ref, box), classes), region_stats(crop(ren, box), classes)
        out[name] = {"ref": r, "render": q, "delta": diff(r, q)}
    if glow:
        out["glow"] = {"ref": glow_profile(ref, *glow), "render": glow_profile(ren, *glow)}
    return out


def self_test() -> None:
    rng = random.Random(0)
    W, H = 160, 120
    ref = RGBImage(W, H, [max(0.0, min(255.0, 120.0 + 40.0 * rng.gauss(0, 1))) for _ in range(W * H * 3)])
    flat = RGBImage(W, H, [120.0] * (W * H * 3))
    m = measure(ref, flat)["frame"]
    assert abs(m["delta"]["mean"][0]) < 2.5, m["delta"]
    assert m["ref"]["local"] > 20 and m["render"]["local"] < 1, "local contrast should expose flatness"

    gold = RGBImage(40, 40, [210.0, 160.0, 60.0] * (40 * 40))
    gray = RGBImage(40, 40, [128.0] * (40 * 40 * 3))
    g = measure(gold, gray, classes={"gold": (20.0, 50.0, 0.35, 0.35)})["frame"]
    assert g["ref"]["classes"]["gold"] > 0.99 and g["render"]["classes"]["gold"] == 0, g

    sW, sH = 300, 48
    water_data: List[float] = []
    bars_data: List[float] = []
    for y in range(sH):
        phase = rng.gauss(0, 1)
        for x in range(sW):
            v = max(0.0, min(255.0, 110.0 + 8.0 * math.sin(y * 0.9 + phase) + 6.0 * rng.gauss(0, 1)))
            water_data.extend((v, v, v))
            bv = max(0.0, v - (8.0 if (x % 7 in (0, 1)) else 0.0))
            bars_data.extend((bv, bv, bv))
    clean = stripes(RGBImage(sW, sH, water_data), 0, 1)
    dirty = stripes(RGBImage(sW, sH, bars_data), 0, 1)
    assert not clean["barcode"] and dirty["barcode"], (clean, dirty)
    print("measure self-test passed (zero-pip-dependency)")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0)
    if a[0] == "--self-test":
        self_test()
        sys.exit(0)
    opt = lambda k: a[a.index(k) + 1] if k in a else None
    if opt("--stripes"):
        v = [float(x) for x in opt("--stripes").split(",")]
        print(json.dumps(stripes(load(a[0]), *v), indent=1))
        sys.exit(0)
    ref_p, ren_p = a[0], a[1]
    ref = load(ref_p)
    ren = load(ren_p, (ref.width, ref.height))
    regions = json.load(open(opt("--regions"), encoding="utf-8")) if opt("--regions") else None
    grid = tuple(int(x) for x in opt("--grid").split("x")) if opt("--grid") else None
    classes = {}
    for i, t in enumerate(a):
        if t == "--class":
            n, v = a[i + 1].split(":")
            classes[n] = tuple(float(x) for x in v.split(","))  # type: ignore
    glow = tuple(float(x) for x in opt("--glow").split(",")) if opt("--glow") else None
    print(json.dumps(measure(ref, ren, regions, grid, classes or None, glow), indent=1))
    if opt("--sbs"):
        sbs_data: List[float] = []
        for y in range(ref.height):
            sbs_data.extend(ref.data[y * ref.width * 3 : (y + 1) * ref.width * 3])
            sbs_data.extend(ren.data[y * ren.width * 3 : (y + 1) * ren.width * 3])
        _write_png_rgb(opt("--sbs"), RGBImage(ref.width * 2, ref.height, sbs_data))
    if opt("--diff"):
        diff_data = [max(0.0, min(255.0, 128.0 + 3.0 * (qv - rv))) for rv, qv in zip(ref.data, ren.data)]
        _write_png_rgb(opt("--diff"), RGBImage(ref.width, ref.height, diff_data))
