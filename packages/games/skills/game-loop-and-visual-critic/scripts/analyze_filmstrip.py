#!/usr/bin/env python3
"""analyze_filmstrip.py: Zero-pip-dependency gameplay filmstrip & visual exposure/motion gate.

Decodes 8-bit PNGs natively via Python stdlib (zlib + PNG scanline unfiltering) and falls back
to ImageMagick (`magick`) or `ffmpeg` for JPEG/WebP/16-bit images. Writes contact-sheet PNGs
directly via stdlib zlib/CRC32.

Exit codes:
  0 = PASS
  1 = Usage / IO error
  2 = Visual / motion gate FAILED
"""

from __future__ import annotations

import argparse
import glob
import json
import math
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


_FONT_5X7 = {
    " ": (0x00, 0x00, 0x00, 0x00, 0x00),
    "#": (0x14, 0x7F, 0x14, 0x7F, 0x14),
    "%": (0x23, 0x13, 0x08, 0x64, 0x62),
    "(": (0x00, 0x1C, 0x22, 0x41, 0x00),
    ")": (0x00, 0x41, 0x22, 0x1C, 0x00),
    "-": (0x08, 0x08, 0x08, 0x08, 0x08),
    ".": (0x00, 0x60, 0x60, 0x00, 0x00),
    "=": (0x14, 0x14, 0x14, 0x14, 0x14),
    "[": (0x00, 0x7F, 0x41, 0x41, 0x00),
    "]": (0x00, 0x41, 0x41, 0x7F, 0x00),
    "0": (0x3E, 0x51, 0x49, 0x45, 0x3E),
    "1": (0x00, 0x42, 0x7F, 0x40, 0x00),
    "2": (0x42, 0x61, 0x51, 0x49, 0x46),
    "3": (0x21, 0x41, 0x45, 0x4B, 0x31),
    "4": (0x18, 0x14, 0x12, 0x7F, 0x10),
    "5": (0x27, 0x45, 0x45, 0x45, 0x39),
    "6": (0x3C, 0x4A, 0x49, 0x49, 0x30),
    "7": (0x01, 0x71, 0x09, 0x05, 0x03),
    "8": (0x36, 0x49, 0x49, 0x49, 0x36),
    "9": (0x06, 0x49, 0x49, 0x29, 0x1E),
    "A": (0x7E, 0x11, 0x11, 0x11, 0x7E),
    "C": (0x3E, 0x41, 0x41, 0x41, 0x22),
    "D": (0x7F, 0x41, 0x41, 0x22, 0x1C),
    "E": (0x7F, 0x49, 0x49, 0x49, 0x41),
    "F": (0x7F, 0x09, 0x09, 0x09, 0x01),
    "G": (0x3E, 0x41, 0x49, 0x49, 0x7A),
    "I": (0x00, 0x41, 0x7F, 0x41, 0x00),
    "L": (0x7F, 0x40, 0x40, 0x40, 0x40),
    "M": (0x7F, 0x02, 0x0C, 0x02, 0x7F),
    "N": (0x7F, 0x04, 0x08, 0x10, 0x7F),
    "O": (0x3E, 0x41, 0x41, 0x41, 0x3E),
    "P": (0x7F, 0x09, 0x09, 0x09, 0x06),
    "R": (0x7F, 0x09, 0x19, 0x29, 0x46),
    "S": (0x46, 0x49, 0x49, 0x49, 0x31),
    "T": (0x01, 0x01, 0x7F, 0x01, 0x01),
    "V": (0x1F, 0x20, 0x40, 0x20, 0x1F),
    "Y": (0x07, 0x08, 0x70, 0x08, 0x07),
}


def _write_png_rgb(path: Path, width: int, height: int, rgb_bytes: bytes | bytearray) -> None:
    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)
        raw.extend(rgb_bytes[y * stride : (y + 1) * stride])

    def chunk(tag: bytes, payload: bytes) -> bytes:
        return struct.pack(">I", len(payload)) + tag + payload + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    idat = zlib.compress(bytes(raw), level=6)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b""))


def _draw_text(buf: bytearray, w: int, h: int, x: int, y: int, text: str, color: Tuple[int, int, int]) -> None:
    cx = x
    r, g, b = color
    for ch in text.upper():
        cols = _FONT_5X7.get(ch, _FONT_5X7[" "])
        for dx, bits in enumerate(cols):
            px = cx + dx
            if 0 <= px < w:
                for dy in range(7):
                    if bits & (1 << dy):
                        py = y + dy
                        if 0 <= py < h:
                            off = (py * w + px) * 3
                            buf[off] = r
                            buf[off + 1] = g
                            buf[off + 2] = b
        cx += 6


def _decode_png_native(raw: bytes) -> Optional[Tuple[int, int, bytes]]:
    if raw[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    off = 8
    w = h = bit_depth = color_type = interlace = 0
    idat_parts: List[bytes] = []
    while off + 8 <= len(raw):
        clen = struct.unpack_from(">I", raw, off)[0]
        ctype = raw[off + 4 : off + 8]
        payload = raw[off + 8 : off + 8 + clen]
        off += 12 + clen
        if ctype == b"IHDR":
            w, h, bit_depth, color_type, _, _, interlace = struct.unpack_from(">IIBBBBB", payload, 0)
        elif ctype == b"IDAT":
            idat_parts.append(payload)
        elif ctype == b"IEND":
            break
    if bit_depth != 8 or interlace != 0 or color_type not in (2, 6):
        return None
    bpp = 3 if color_type == 2 else 4
    stride = w * bpp
    decomp = zlib.decompress(b"".join(idat_parts))
    prev = bytearray(stride)
    out_rgb = bytearray(w * h * 3)
    pos = 0
    for y in range(h):
        ftype = decomp[pos]
        pos += 1
        row = bytearray(decomp[pos : pos + stride])
        pos += stride
        if ftype == 1:
            for i in range(bpp, stride):
                row[i] = (row[i] + row[i - bpp]) & 0xFF
        elif ftype == 2:
            for i in range(stride):
                row[i] = (row[i] + prev[i]) & 0xFF
        elif ftype == 3:
            for i in range(stride):
                a = row[i - bpp] if i >= bpp else 0
                row[i] = (row[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif ftype == 4:
            for i in range(stride):
                a = row[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                row[i] = (row[i] + pr) & 0xFF
        prev = row
        if bpp == 3:
            out_rgb[y * w * 3 : (y + 1) * w * 3] = row
        else:
            dst = y * w * 3
            for x in range(w):
                out_rgb[dst + x * 3] = row[x * 4]
                out_rgb[dst + x * 3 + 1] = row[x * 4 + 1]
                out_rgb[dst + x * 3 + 2] = row[x * 4 + 2]
    return w, h, bytes(out_rgb)


def load_rgb_resized(path: Path, max_w: int = 480) -> Tuple[int, int, Tuple[int, int], bytes]:
    # Prefer ImageMagick when available for fast SIMD decode + resize across PNG/JPEG/WebP
    magick = shutil.which("magick")
    if magick:
        ident = subprocess.run([magick, "identify", "-format", "%w %h", str(path)], capture_output=True, text=True, check=True)
        ow, oh = [int(v) for v in ident.stdout.strip().split()[:2]]
        tw = min(ow, max_w)
        th = max(16, int(round(oh * (tw / max(ow, 1)))))
        proc = subprocess.run(
            [magick, str(path), "-resize", f"{tw}x{th}!", "-depth", "8", "rgb:-"],
            capture_output=True,
            check=True,
        )
        return tw, th, (ow, oh), proc.stdout

    decoded = _decode_png_native(path.read_bytes())
    if decoded is None:
        raise RuntimeError(f"Cannot decode {path} without ImageMagick (`magick`) unless 8-bit non-interlaced RGB/RGBA PNG")
    ow, oh, rgb = decoded
    if ow <= max_w:
        return ow, oh, (ow, oh), rgb
    tw = max_w
    th = max(16, int(round(oh * (tw / ow))))
    return tw, th, (ow, oh), _resize_nearest(rgb, ow, oh, tw, th)


def _resize_nearest(rgb: bytes, sw: int, sh: int, dw: int, dh: int) -> bytes:
    out = bytearray(dw * dh * 3)
    x_map = [(x * sw) // dw for x in range(dw)]
    for y in range(dh):
        sy = (y * sh) // dh
        s_row = sy * sw * 3
        d_row = y * dw * 3
        for x in range(dw):
            so = s_row + x_map[x] * 3
            do = d_row + x * 3
            out[do : do + 3] = rgb[so : so + 3]
    return bytes(out)


def _percentile(sorted_vals: List[float], q: float) -> float:
    if not sorted_vals:
        return 0.0
    pos = (len(sorted_vals) - 1) * (q / 100.0)
    lo = int(math.floor(pos))
    hi = min(len(sorted_vals) - 1, lo + 1)
    frac = pos - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def analyze_sequence(
    paths: List[Path],
    allow_single: bool = False,
    min_dynamic_range: float = 75.0,
    min_p50_luma: float = 18.0,
    max_p50_luma: float = 215.0,
    max_clipped_frac: float = 0.14,
    max_black_frac: float = 0.55,
    min_local_contrast: float = 2.2,
    max_frozen_pairs: int = 0,
    max_luma_jump: float = 45.0,
    sheet_path: Optional[Path] = None,
) -> Dict[str, Any]:
    if not paths:
        raise ValueError("No image files provided")

    per_frame: List[Dict[str, Any]] = []
    thumbs: List[Tuple[int, int, bytes]] = []
    prev_small: Optional[List[float]] = None
    prev_p50: Optional[float] = None
    frozen_pairs = 0
    flicker_jumps = 0
    motion_diffs: List[float] = []

    for idx, p in enumerate(paths):
        w, h, orig_size, rgb = load_rgb_resized(p, max_w=480)
        n_px = w * h
        luma = [0.0] * n_px
        sat_sum = 0.0
        clipped_cnt = 0
        black_cnt = 0

        for i in range(n_px):
            r = rgb[i * 3]
            g = rgb[i * 3 + 1]
            b = rgb[i * 3 + 2]
            L = 0.2126 * r + 0.7152 * g + 0.0722 * b
            luma[i] = L
            mx = r if (r >= g and r >= b) else (g if g >= b else b)
            mn = r if (r <= g and r <= b) else (g if g <= b else b)
            if mx > 1:
                sat_sum += (mx - mn) / mx
            if mx >= 250:
                clipped_cnt += 1
            if L < 3.0:
                black_cnt += 1

        sorted_L = sorted(luma)
        p1 = _percentile(sorted_L, 1.0)
        p50 = _percentile(sorted_L, 50.0)
        p99 = _percentile(sorted_L, 99.0)
        dyn_range = p99 - p1

        # 8x8 block std median
        stds: List[float] = []
        for by in range(0, h - 7, 8):
            for bx in range(0, w - 7, 8):
                vals = [luma[(by + dy) * w + (bx + dx)] for dy in range(8) for dx in range(8)]
                mean_v = sum(vals) / 64.0
                stds.append(math.sqrt(sum((v - mean_v) ** 2 for v in vals) / 64.0))
        stds.sort()
        loc_c = _percentile(stds, 50.0)

        # Downsampled 160x90 luma grid for motion MAD across frames
        small = [luma[((sy * h) // 90) * w + ((sx * w) // 160)] for sy in range(90) for sx in range(160)]
        mad = 0.0
        if prev_small is not None:
            mad = sum(abs(a - b) for a, b in zip(small, prev_small)) / len(small)
            motion_diffs.append(mad)
            if mad < 0.15:
                frozen_pairs += 1
        if prev_p50 is not None and abs(p50 - prev_p50) > max_luma_jump:
            flicker_jumps += 1

        prev_small = small
        prev_p50 = p50

        per_frame.append(
            {
                "index": idx,
                "file": str(p),
                "size": list(orig_size),
                "p1": round(p1, 2),
                "p50": round(p50, 2),
                "p99": round(p99, 2),
                "dynamic_range": round(dyn_range, 2),
                "mean_saturation": round(sat_sum / max(n_px, 1), 4),
                "local_contrast_8x8": round(loc_c, 3),
                "clipped_fraction": round(clipped_cnt / max(n_px, 1), 4),
                "black_fraction": round(black_cnt / max(n_px, 1), 4),
                "motion_mad_from_prev": round(mad, 3),
            }
        )
        if sheet_path is not None:
            thumbs.append((w, h, rgb))

    mean_dyn = sum(f["dynamic_range"] for f in per_frame) / len(per_frame)
    mean_p50 = sum(f["p50"] for f in per_frame) / len(per_frame)
    max_clip = max(f["clipped_fraction"] for f in per_frame)
    max_blk = max(f["black_fraction"] for f in per_frame)
    mean_loc = sum(f["local_contrast_8x8"] for f in per_frame) / len(per_frame)
    mean_sat = sum(f["mean_saturation"] for f in per_frame) / len(per_frame)
    mean_motion = sum(motion_diffs) / len(motion_diffs) if motion_diffs else 0.0

    reasons: List[str] = []
    if len(paths) < 2 and not allow_single:
        reasons.append("fewer_than_2_frames (pass >=2 motion frames or --allow-single)")
    if mean_dyn < min_dynamic_range:
        reasons.append(f"mean_dynamic_range {mean_dyn:.1f} < {min_dynamic_range} (flat / low-contrast image)")
    if mean_p50 < min_p50_luma:
        reasons.append(f"mean_p50_luma {mean_p50:.1f} < {min_p50_luma} (underexposed / black render)")
    if mean_p50 > max_p50_luma:
        reasons.append(f"mean_p50_luma {mean_p50:.1f} > {max_p50_luma} (washed-out / blown exposure)")
    if max_clip > max_clipped_frac:
        reasons.append(f"max_clipped_fraction {max_clip:.3f} > {max_clipped_frac} (blown highlights)")
    if max_blk > max_black_frac:
        reasons.append(f"max_black_fraction {max_blk:.3f} > {max_black_frac} (crushed blacks / missing fill)")
    if mean_loc < min_local_contrast:
        reasons.append(f"mean_local_contrast {mean_loc:.2f} < {min_local_contrast} (untextured / foggy graybox)")
    if len(paths) >= 2 and frozen_pairs > max_frozen_pairs:
        reasons.append(f"frozen_frame_pairs {frozen_pairs} > {max_frozen_pairs} (stalled render / duplicate frame)")
    if flicker_jumps > 0:
        reasons.append(f"exposure_flicker_jumps {flicker_jumps} (midtone jumped >{max_luma_jump} luma)")

    if sheet_path is not None and thumbs:
        _write_contact_sheet(sheet_path, thumbs, per_frame, reasons)

    return {
        "passed": len(reasons) == 0,
        "frame_count": len(paths),
        "summary": {
            "mean_p50_luma": round(mean_p50, 2),
            "mean_dynamic_range": round(mean_dyn, 2),
            "mean_saturation": round(mean_sat, 4),
            "mean_local_contrast_8x8": round(mean_loc, 3),
            "max_clipped_fraction": round(max_clip, 4),
            "max_black_fraction": round(max_blk, 4),
            "mean_motion_mad": round(mean_motion, 3),
            "frozen_pairs": frozen_pairs,
            "exposure_flicker_jumps": flicker_jumps,
        },
        "contact_sheet": str(sheet_path) if sheet_path else None,
        "reasons": reasons,
        "frames": per_frame,
    }


def _write_contact_sheet(
    sheet_path: Path, thumbs: List[Tuple[int, int, bytes]], meta: List[Dict[str, Any]], reasons: List[str]
) -> None:
    cols = min(3, len(thumbs))
    rows = math.ceil(len(thumbs) / cols)
    tw, th, _ = thumbs[0]
    pad = 12
    hdr_h = 30
    lbl_h = 18
    W = pad + cols * (tw + pad)
    H = hdr_h + pad + rows * (th + lbl_h + pad)
    buf = bytearray([16, 18, 24] * (W * H))

    status = "PASS" if not reasons else "FAIL"
    col = (90, 230, 140) if not reasons else (255, 100, 90)
    _draw_text(buf, W, H, pad, 10, f"FILMSTRIP GATE [{status}] ({len(thumbs)} FRAMES)", col)

    for idx, ((iw, ih, irgb), m) in enumerate(zip(thumbs, meta)):
        if (iw, ih) != (tw, th):
            irgb = _resize_nearest(irgb, iw, ih, tw, th)
        r, c = divmod(idx, cols)
        x0 = pad + c * (tw + pad)
        y0 = hdr_h + pad + r * (th + lbl_h + pad)
        for ry in range(th):
            do = ((y0 + ry) * W + x0) * 3
            so = ry * tw * 3
            buf[do : do + tw * 3] = irgb[so : so + tw * 3]
        lbl = f"#{idx} P50={m['p50']:.0f} DYN={m['dynamic_range']:.0f} CLIP={m['clipped_fraction']*100:.1f}% DM={m['motion_mad_from_prev']:.1f}"
        _draw_text(buf, W, H, x0 + 2, y0 + th + 5, lbl, (205, 212, 226))

    _write_png_rgb(sheet_path, W, H, buf)


def _run_self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        ok_paths = []
        w, h = 240, 136
        for i in range(4):
            buf = bytearray(w * h * 3)
            for y in range(h):
                sky = int(max(0, min(255, 45 + 160 * (1.0 - y / h))))
                for x in range(w):
                    off = (y * w + x) * 3
                    if y <= 70:
                        buf[off : off + 3] = bytes((int(sky * 0.95), int(sky * 0.92), min(255, int(sky * 1.1))))
                    else:
                        chk = (((x + i * 11) // 9 + (y // 9)) % 2) * 58
                        v = 36 + chk
                        buf[off : off + 3] = bytes((min(255, int(v * 1.08)), int(v * 0.92), int(v * 0.72)))
            p = tdir / f"ok_{i}.png"
            _write_png_rgb(p, w, h, buf)
            ok_paths.append(p)

        sheet = tdir / "sheet.png"
        r_ok = analyze_sequence(ok_paths, sheet_path=sheet)
        assert r_ok["passed"], f"Expected moving textured filmstrip to pass, got: {r_ok}"
        assert sheet.exists() and sheet.stat().st_size > 2000

        bad_paths = []
        flat = bytes([118, 120, 122] * (w * h))
        for i in range(3):
            p = tdir / f"bad_{i}.png"
            _write_png_rgb(p, w, h, flat)
            bad_paths.append(p)
        r_bad = analyze_sequence(bad_paths)
        assert not r_bad["passed"], f"Expected flat frozen frames to fail, got: {r_bad}"

    print("analyze_filmstrip.py self-test PASSED (zero-dep PNG/Magick filmstrip + contact sheet)")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Analyze a gameplay PNG/JPG filmstrip for exposure, contrast, and motion.")
    ap.add_argument("images", nargs="*", help="Image paths or glob patterns")
    ap.add_argument("--sheet", help="Optional output contact-sheet PNG path")
    ap.add_argument("--out-json", help="Optional output JSON metrics path")
    ap.add_argument("--allow-single", action="store_true", help="Allow single-image histogram audit without motion checks")
    ap.add_argument("--min-dynamic-range", type=float, default=75.0, help="Min p99-p1 luma span (default: 75)")
    ap.add_argument("--max-frozen-pairs", type=int, default=0, help="Max allowed identical adjacent frame pairs (default: 0)")
    ap.add_argument("--self-test", action="store_true", help="Run built-in synthetic pass/fail verification")
    args = ap.parse_args()

    if args.self_test:
        return _run_self_test()

    expanded: List[Path] = []
    for pat in args.images:
        if Path(pat).is_dir():
            expanded.extend(sorted(p for p in Path(pat).iterdir() if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")))
            continue
        matches = sorted(glob.glob(pat))
        if matches:
            for m in matches:
                mp = Path(m)
                if mp.is_file():
                    expanded.append(mp)
        elif Path(pat).is_file():
            expanded.append(Path(pat))

    if not expanded:
        ap.print_help()
        return 1

    report = analyze_sequence(
        expanded,
        allow_single=args.allow_single,
        min_dynamic_range=args.min_dynamic_range,
        max_frozen_pairs=args.max_frozen_pairs,
        sheet_path=Path(args.sheet) if args.sheet else None,
    )

    if args.out_json:
        Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out_json).write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(json.dumps({k: v for k, v in report.items() if k != "frames"}, indent=2))
    return 0 if report["passed"] else 2


if __name__ == "__main__":
    sys.exit(main())
