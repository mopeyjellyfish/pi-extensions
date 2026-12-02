#!/usr/bin/env python3
"""render_audio_diagnostics.py: Zero-dependency WAV mix gate + multi-panel PNG spectrogram renderer
so coding agents can inspect game audio visually and numerically.

Zero external pip dependencies (Python 3 stdlib only: wave, struct, math, cmath, zlib, array).

Exit codes:
  0 = PASS
  1 = Usage / IO error
  2 = Audio mix gate FAILED (silence, clipping, crushed crest factor, or DC offset)
"""

from __future__ import annotations

import argparse
import array
import cmath
import json
import math
import struct
import sys
import tempfile
import wave
import zlib
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# Compact 5x7 ASCII glyph bitmap for PNG HUD overlays (zero Pillow dependency)
_FONT_5X7 = {
    " ": (0x00, 0x00, 0x00, 0x00, 0x00),
    "+": (0x08, 0x08, 0x3E, 0x08, 0x08),
    "-": (0x08, 0x08, 0x08, 0x08, 0x08),
    ".": (0x00, 0x60, 0x60, 0x00, 0x00),
    ":": (0x00, 0x36, 0x36, 0x00, 0x00),
    "|": (0x00, 0x00, 0x7F, 0x00, 0x00),
    "=": (0x14, 0x14, 0x14, 0x14, 0x14),
    "(": (0x00, 0x1C, 0x22, 0x41, 0x00),
    ")": (0x00, 0x41, 0x22, 0x1C, 0x00),
    "[": (0x00, 0x7F, 0x41, 0x41, 0x00),
    "]": (0x00, 0x41, 0x41, 0x7F, 0x00),
    "/": (0x20, 0x10, 0x08, 0x04, 0x02),
    "%": (0x23, 0x13, 0x08, 0x64, 0x62),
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
    "B": (0x7F, 0x49, 0x49, 0x49, 0x36),
    "C": (0x3E, 0x41, 0x41, 0x41, 0x22),
    "D": (0x7F, 0x41, 0x41, 0x22, 0x1C),
    "E": (0x7F, 0x49, 0x49, 0x49, 0x41),
    "F": (0x7F, 0x09, 0x09, 0x09, 0x01),
    "G": (0x3E, 0x41, 0x49, 0x49, 0x7A),
    "H": (0x7F, 0x08, 0x08, 0x08, 0x7F),
    "I": (0x00, 0x41, 0x7F, 0x41, 0x00),
    "K": (0x7F, 0x08, 0x14, 0x22, 0x41),
    "L": (0x7F, 0x40, 0x40, 0x40, 0x40),
    "M": (0x7F, 0x02, 0x0C, 0x02, 0x7F),
    "N": (0x7F, 0x04, 0x08, 0x10, 0x7F),
    "O": (0x3E, 0x41, 0x41, 0x41, 0x3E),
    "P": (0x7F, 0x09, 0x09, 0x09, 0x06),
    "R": (0x7F, 0x09, 0x19, 0x29, 0x46),
    "S": (0x46, 0x49, 0x49, 0x49, 0x31),
    "T": (0x01, 0x01, 0x7F, 0x01, 0x01),
    "U": (0x3F, 0x40, 0x40, 0x40, 0x3F),
    "V": (0x1F, 0x20, 0x40, 0x20, 0x1F),
    "W": (0x3F, 0x40, 0x38, 0x40, 0x3F),
    "Z": (0x61, 0x51, 0x49, 0x45, 0x43),
}


def _write_png_rgb(path: Path, width: int, height: int, rgb_bytes: bytearray) -> None:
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


def _fft_radix2(x: List[complex]) -> List[complex]:
    n = len(x)
    j = 0
    a = list(x)
    for i in range(1, n):
        bit = n >> 1
        while j & bit:
            j ^= bit
            bit >>= 1
        j ^= bit
        if i < j:
            a[i], a[j] = a[j], a[i]
    length = 2
    while length <= n:
        ang = -2.0 * math.pi / length
        wlen = cmath.rect(1.0, ang)
        half = length >> 1
        for i in range(0, n, length):
            w = 1.0 + 0.0j
            for k in range(i, i + half):
                u = a[k]
                v = a[k + half] * w
                a[k] = u + v
                a[k + half] = u - v
                w *= wlen
        length <<= 1
    return a


def read_wav_mono_and_peak(path: Path) -> Tuple[int, int, List[float], float, int]:
    raw = path.read_bytes()
    if raw[:4] != b"RIFF" or raw[8:12] != b"WAVE":
        raise ValueError(f"Not a standard RIFF WAVE file: {path}")

    offset = 12
    audio_fmt = 1
    channels = 1
    sample_rate = 48000
    bits_per_sample = 16
    data_bytes = b""

    while offset + 8 <= len(raw):
        cid = raw[offset : offset + 4]
        clen = struct.unpack_from("<I", raw, offset + 4)[0]
        payload = raw[offset + 8 : offset + 8 + clen]
        offset += 8 + clen + (clen & 1)
        if cid == b"fmt ":
            audio_fmt, channels, sample_rate, _, _, bits_per_sample = struct.unpack_from("<HHIIHH", payload, 0)
        elif cid == b"data":
            data_bytes = payload

    if not data_bytes:
        raise ValueError(f"WAV contains no data chunk: {path}")

    if audio_fmt == 3 and bits_per_sample == 32:
        arr = array.array("f")
        arr.frombytes(data_bytes[: len(data_bytes) - (len(data_bytes) % 4)])
        floats = [float(v) for v in arr]
    elif audio_fmt == 1 and bits_per_sample == 16:
        arr = array.array("h")
        arr.frombytes(data_bytes[: len(data_bytes) - (len(data_bytes) % 2)])
        floats = [v / 32768.0 for v in arr]
    elif audio_fmt == 1 and bits_per_sample == 24:
        floats = []
        for i in range(0, len(data_bytes) - 2, 3):
            s = data_bytes[i] | (data_bytes[i + 1] << 8) | (data_bytes[i + 2] << 16)
            if s & 0x800000:
                s -= 0x1000000
            floats.append(s / 8388608.0)
    elif audio_fmt == 1 and bits_per_sample == 32:
        arr = array.array("i")
        arr.frombytes(data_bytes[: len(data_bytes) - (len(data_bytes) % 4)])
        floats = [v / 2147483648.0 for v in arr]
    else:
        raise ValueError(f"Unsupported WAV encoding (fmt={audio_fmt}, bits={bits_per_sample})")

    n_frames = len(floats) // max(channels, 1)
    sample_peak = 0.0
    clipped_runs = 0
    for ch in range(channels):
        run = 0
        for i in range(ch, n_frames * channels, channels):
            av = abs(floats[i])
            if av > sample_peak:
                sample_peak = av
            if av >= 0.999:
                run += 1
                if run == 3:
                    clipped_runs += 1
            else:
                run = 0

    if channels == 1:
        mono = floats[:n_frames]
    else:
        inv_c = 1.0 / channels
        mono = [sum(floats[i * channels : (i + 1) * channels]) * inv_c for i in range(n_frames)]

    return sample_rate, channels, mono, sample_peak, clipped_runs


def _dbfs(val: float) -> float:
    return round(20.0 * math.log10(max(val, 1e-9)), 2)


def analyze_audio(
    path: Path,
    max_peak_dbfs: float = -0.1,
    min_rms_dbfs: float = -50.0,
    min_crest_db: float = 4.0,
    max_clipped_runs: int = 0,
    out_png: Optional[Path] = None,
) -> Dict[str, Any]:
    sr, channels, mono, peak, clipped_runs = read_wav_mono_and_peak(path)
    n = len(mono)
    duration_s = n / max(sr, 1)
    sum_sq = sum(x * x for x in mono)
    rms = math.sqrt(sum_sq / max(n, 1))
    dc_offset = sum(mono) / max(n, 1)

    peak_db = _dbfs(peak)
    rms_db = _dbfs(rms)
    crest_db = round(peak_db - rms_db, 2)

    # STFT with N=1024 radix-2 FFT (up to 320 time columns for crisp fast diagnostics)
    n_fft = 1024
    bins = n_fft // 2 + 1
    padded = mono + [0.0] * max(0, n_fft - n)
    max_cols = 320
    hop = max(512, (len(padded) - n_fft) // max_cols) if len(padded) > n_fft else 512
    n_cols = max(1, 1 + (len(padded) - n_fft) // hop)
    hann = [0.5 * (1.0 - math.cos(2.0 * math.pi * i / (n_fft - 1))) for i in range(n_fft)]
    norm_scale = 2.0 / n_fft

    spec_cols: List[List[float]] = []
    frame_rms_db: List[float] = []
    mean_power = [0.0] * bins

    for c in range(n_cols):
        start = c * hop
        seg = padded[start : start + n_fft]
        frms = math.sqrt(sum(v * v for v in seg) / n_fft + 1e-18)
        frame_rms_db.append(20.0 * math.log10(max(frms, 1e-5)))
        cx_in = [complex(seg[i] * hann[i], 0.0) for i in range(n_fft)]
        fft_out = _fft_radix2(cx_in)
        mags = [max(abs(fft_out[b]) * norm_scale, 1e-9) for b in range(bins)]
        spec_cols.append(mags)
        for b in range(bins):
            mean_power[b] += mags[b] * mags[b]

    for b in range(bins):
        mean_power[b] /= n_cols

    freqs = [b * sr / n_fft for b in range(bins)]
    total_power = sum(mean_power) + 1e-18
    centroid_hz = sum(freqs[b] * mean_power[b] for b in range(bins)) / total_power

    band_powers = [max(mean_power[b], 1e-18) for b in range(bins) if 80.0 <= freqs[b] <= min(12000.0, sr * 0.48)]
    if band_powers:
        geo = math.exp(sum(math.log(p) for p in band_powers) / len(band_powers))
        arith = sum(band_powers) / len(band_powers)
        flatness = geo / max(arith, 1e-18)
    else:
        flatness = 0.0

    low_share = sum(mean_power[b] for b in range(bins) if freqs[b] < 250.0) / total_power
    mid_share = sum(mean_power[b] for b in range(bins) if 250.0 <= freqs[b] < 4000.0) / total_power
    high_share = sum(mean_power[b] for b in range(bins) if freqs[b] >= 4000.0) / total_power

    mean_f_db = sum(frame_rms_db) / len(frame_rms_db)
    dyn_std_db = math.sqrt(sum((d - mean_f_db) ** 2 for d in frame_rms_db) / len(frame_rms_db))

    reasons: List[str] = []
    if rms_db < min_rms_dbfs:
        reasons.append(f"rms_dbfs {rms_db} < {min_rms_dbfs} (near-silent output)")
    if peak_db > max_peak_dbfs:
        reasons.append(f"peak_dbfs {peak_db} > {max_peak_dbfs} (missing limiter ceiling)")
    if clipped_runs > max_clipped_runs:
        reasons.append(f"clipped_runs {clipped_runs} > {max_clipped_runs} (hard digital clipping)")
    if crest_db < min_crest_db:
        reasons.append(f"crest_factor_db {crest_db} < {min_crest_db} (over-compressed / brickwalled drone)")
    if abs(dc_offset) > 0.02:
        reasons.append(f"dc_offset {dc_offset:.4f} exceeds +-0.02")

    if out_png is not None:
        _render_png(out_png, mono, sr, spec_cols, freqs, peak_db, rms_db, crest_db, centroid_hz, flatness, reasons)

    return {
        "file": str(path),
        "passed": len(reasons) == 0,
        "sample_rate_hz": sr,
        "channels": channels,
        "duration_s": round(duration_s, 3),
        "peak_dbfs": peak_db,
        "rms_dbfs": rms_db,
        "crest_factor_db": crest_db,
        "clipped_runs": clipped_runs,
        "dc_offset": round(dc_offset, 5),
        "spectral_centroid_hz": round(centroid_hz, 1),
        "spectral_flatness": round(flatness, 4),
        "energy_shares": {
            "low_lt_250hz": round(low_share, 3),
            "mid_250_4khz": round(mid_share, 3),
            "high_gt_4khz": round(high_share, 3),
        },
        "temporal_dynamics_std_db": round(dyn_std_db, 2),
        "diagnostic_png": str(out_png) if out_png else None,
        "reasons": reasons,
    }


def _colormap(t: float) -> Tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    stops = (
        (0.00, 12, 14, 26),
        (0.25, 62, 24, 96),
        (0.50, 152, 40, 98),
        (0.75, 234, 114, 44),
        (1.00, 252, 246, 198),
    )
    for i in range(len(stops) - 1):
        t0, r0, g0, b0 = stops[i]
        t1, r1, g1, b1 = stops[i + 1]
        if t <= t1:
            u = (t - t0) / max(t1 - t0, 1e-6)
            return (int(r0 + (r1 - r0) * u), int(g0 + (g1 - g0) * u), int(b0 + (b1 - b0) * u))
    return (252, 246, 198)


def _render_png(
    out_png: Path,
    mono: List[float],
    sr: int,
    spec_cols: List[List[float]],
    freqs: List[float],
    peak_db: float,
    rms_db: float,
    crest_db: float,
    centroid_hz: float,
    flatness: float,
    reasons: List[str],
) -> None:
    W, H = 920, 540
    buf = bytearray([14, 16, 22] * (W * H))

    status = "PASS" if not reasons else "FAIL"
    hdr_col = (90, 230, 140) if not reasons else (255, 100, 90)
    _draw_text(buf, W, H, 18, 12, f"AUDIO DIAGNOSTICS [{status}]", hdr_col)
    _draw_text(
        buf,
        W,
        H,
        18,
        26,
        f"PEAK={peak_db}DB  RMS={rms_db}DB  CREST={crest_db}DB  CENT={centroid_hz:.0f}HZ  FLAT={flatness:.3f}",
        (205, 212, 226),
    )

    # Waveform panel (y: 46..186)
    px0, px1 = 52, W - 18
    py0, py1 = 46, 186
    pw, ph = px1 - px0, py1 - py0
    mid_y = (py0 + py1) // 2
    for x in range(px0, px1):
        off = (mid_y * W + x) * 3
        buf[off : off + 3] = bytes((45, 52, 68))

    if mono:
        n = len(mono)
        for x in range(pw):
            i0 = (x * n) // pw
            i1 = max(i0 + 1, ((x + 1) * n) // pw)
            seg = mono[i0:i1]
            lo, hi = min(seg), max(seg)
            y_hi = int(mid_y - max(-1.0, min(1.0, hi)) * (ph * 0.46))
            y_lo = int(mid_y - max(-1.0, min(1.0, lo)) * (ph * 0.46))
            col = bytes((255, 80, 80) if max(abs(lo), abs(hi)) >= 0.995 else (88, 184, 255))
            for y in range(min(y_hi, y_lo), max(y_hi, y_lo) + 1):
                if py0 <= y < py1:
                    off = (y * W + (px0 + x)) * 3
                    buf[off : off + 3] = col

    _draw_text(buf, W, H, 8, py0 + 2, "+1.0", (140, 150, 170))
    _draw_text(buf, W, H, 14, mid_y - 3, "0.0", (140, 150, 170))
    _draw_text(buf, W, H, 8, py1 - 9, "-1.0", (140, 150, 170))

    # Log-frequency spectrogram panel (y: 204..520)
    sy0, sy1 = 204, 520
    sh = sy1 - sy0
    f_min, f_max = 35.0, min(20000.0, sr * 0.49)
    log_ratio = math.log(f_max / f_min)
    n_cols = len(spec_cols)
    n_bins = len(freqs)
    df = freqs[1] - freqs[0] if n_bins > 1 else 1.0
    lut = [_colormap(i / 255.0) for i in range(256)]

    row_bins = []
    for ry in range(sh):
        f = f_max * math.exp(-log_ratio * (ry / max(sh - 1, 1)))
        row_bins.append(min(n_bins - 1, max(0, int(round(f / df)))))

    col_indices = [min(n_cols - 1, (x * n_cols) // pw) for x in range(pw)]
    for ry in range(sh):
        b = row_bins[ry]
        y_base = (sy0 + ry) * W
        for x in range(pw):
            mag = spec_cols[col_indices[x]][b]
            db = 20.0 * math.log10(mag)
            idx = max(0, min(255, int(((db + 85.0) / 80.0) * 255.0)))
            r, g, bl = lut[idx]
            off = (y_base + px0 + x) * 3
            buf[off] = r
            buf[off + 1] = g
            buf[off + 2] = bl

    for mark_hz in (50, 100, 250, 500, 1000, 2000, 4000, 8000, 16000):
        if f_min <= mark_hz <= f_max:
            yy = sy0 + int((math.log(f_max / mark_hz) / log_ratio) * sh)
            lbl = f"{mark_hz // 1000}K" if mark_hz >= 1000 else str(mark_hz)
            _draw_text(buf, W, H, 8, yy - 3, lbl, (140, 150, 170))

    _write_png_rgb(out_png, W, H, buf)


def _write_pcm16_wav(path: Path, sr: int, samples: List[float]) -> None:
    arr = array.array("h", [max(-32768, min(32767, int(s * 32767.0))) for s in samples])
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(arr.tobytes())


def _run_self_test() -> int:
    sr = 48000
    n = int(sr * 1.0)
    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        # Deterministic LCG pseudo-noise + transient foley burst (-3 dBFS peak) -> MUST PASS
        state = 1234567
        sig: List[float] = []
        peak = 1e-9
        for i in range(n):
            t = i / sr
            state = (state * 1664525 + 1013904223) & 0xFFFFFFFF
            noise = (state / 2147483648.0) - 1.0
            env = 0.16 + 0.68 * math.exp(-((t - 0.35) ** 2) / 0.015)
            v = env * (0.55 * math.sin(2.0 * math.pi * (110.0 + 45.0 * t) * t) + 0.30 * noise)
            sig.append(v)
            if abs(v) > peak:
                peak = abs(v)
        sig = [v / peak * 0.70 for v in sig]
        ok_wav = tdir / "ok.wav"
        ok_png = tdir / "ok.png"
        _write_pcm16_wav(ok_wav, sr, sig)
        r_ok = analyze_audio(ok_wav, out_png=ok_png)
        assert r_ok["passed"], f"Expected dynamic mix to pass, got: {r_ok}"
        assert ok_png.exists() and ok_png.stat().st_size > 2000

        # Hard-clipped square buzzsaw -> MUST FAIL
        bad = [max(-1.0, min(1.0, 2.5 * math.sin(2.0 * math.pi * 220.0 * (i / sr)))) for i in range(n)]
        bad_wav = tdir / "bad.wav"
        _write_pcm16_wav(bad_wav, sr, bad)
        r_bad = analyze_audio(bad_wav)
        assert not r_bad["passed"], f"Expected clipped buzzsaw to fail, got: {r_bad}"

    print("render_audio_diagnostics.py self-test PASSED (zero-dep FFT + PNG spectrogram + mix gate)")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Analyze a WAV file and render a visual spectrogram + mix gate report.")
    ap.add_argument("wav", nargs="?", help="Input .wav file")
    ap.add_argument("--out-png", help="Output diagnostic PNG path (waveform + log spectrogram)")
    ap.add_argument("--out-json", help="Optional output JSON report path")
    ap.add_argument("--max-peak-dbfs", type=float, default=-0.1, help="Max allowed sample peak in dBFS (default: -0.1)")
    ap.add_argument("--min-rms-dbfs", type=float, default=-50.0, help="Min required RMS in dBFS (default: -50.0)")
    ap.add_argument("--min-crest-db", type=float, default=4.0, help="Min required crest factor in dB (default: 4.0)")
    ap.add_argument("--max-clipped-runs", type=int, default=0, help="Max allowed clipped sample runs (default: 0)")
    ap.add_argument("--self-test", action="store_true", help="Run synthetic pass/fail verification")
    args = ap.parse_args()

    if args.self_test:
        return _run_self_test()
    if not args.wav:
        ap.print_help()
        return 1

    report = analyze_audio(
        Path(args.wav),
        max_peak_dbfs=args.max_peak_dbfs,
        min_rms_dbfs=args.min_rms_dbfs,
        min_crest_db=args.min_crest_db,
        max_clipped_runs=args.max_clipped_runs,
        out_png=Path(args.out_png) if args.out_png else None,
    )

    if args.out_json:
        Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out_json).write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(json.dumps(report, indent=2))
    return 0 if report["passed"] else 2


if __name__ == "__main__":
    sys.exit(main())
