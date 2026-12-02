#!/usr/bin/env python3
"""fetch_polyhaven_cc0.py: Zero-dependency CLI to search & download CC0 HDRIs and PBR texture sets
from Poly Haven (https://api.polyhaven.com), verify MD5 checksums, report real-world physical
dimensions in meters for accurate UV tiling, and maintain ATTRIBUTION.md.

Zero telemetry; Python 3 stdlib only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

API_BASE = "https://api.polyhaven.com"
SITE_BASE = "https://polyhaven.com"
USER_AGENT = "game-asset-pipeline-cli/1.0 (+https://polyhaven.com)"
SLUG_RE = re.compile(r"^[A-Za-z0-9_-]{1,80}$")

# Exact Poly Haven /files map keys in preferred download order for PBR engines (Three.js / Blender / glTF)
DEFAULT_TEXTURE_MAPS = {
    "Diffuse": "albedo",
    "nor_gl": "normal_gl",
    "arm": "orm",
    "Rough": "roughness",
    "AO": "ao",
}


def api_get(path: str, params: Optional[Dict[str, str]] = None) -> Any:
    url = f"{API_BASE}/{path.lstrip('/')}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def select_texture_maps(files_data: Dict[str, Any], resolution: str, fmt: str) -> Dict[str, Dict[str, Any]]:
    chosen: Dict[str, Dict[str, Any]] = {}
    for ph_key, role in DEFAULT_TEXTURE_MAPS.items():
        by_res = files_data.get(ph_key)
        if isinstance(by_res, dict) and fmt in by_res.get(resolution, {}):
            chosen[role] = by_res[resolution][fmt]

    # Fallback if Diffuse is named col_1 / col_01
    if "albedo" not in chosen:
        for k in sorted(files_data.keys()):
            if k.lower().startswith(("col", "diff")):
                by_res = files_data[k]
                if isinstance(by_res, dict) and fmt in by_res.get(resolution, {}):
                    chosen["albedo"] = by_res[resolution][fmt]
                    break
    # If packed 'arm' (AO+Rough+Metal) is present, individual Rough/AO are redundant unless explicitly needed
    if "orm" in chosen:
        chosen.pop("roughness", None)
        chosen.pop("ao", None)
    return chosen


def download_verified(url: str, dest: Path, expected_md5: Optional[str] = None) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    digest = hashlib.md5()
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=dest.parent, prefix=f".{dest.name}.", suffix=".part", delete=False) as out:
            temporary = Path(out.name)
            with urllib.request.urlopen(req, timeout=60) as resp:
                while True:
                    chunk = resp.read(1024 * 256)
                    if not chunk:
                        break
                    digest.update(chunk)
                    out.write(chunk)
        if expected_md5 and digest.hexdigest().lower() != expected_md5.lower():
            raise ValueError(f"MD5 mismatch for {dest.name}: expected {expected_md5}, got {digest.hexdigest()}")
        temporary.replace(dest)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def append_attribution(attr_path: Path, slug: str, name: str, asset_type: str, authors: List[str]) -> None:
    attr_path.parent.mkdir(parents=True, exist_ok=True)
    existing = attr_path.read_text(encoding="utf-8") if attr_path.exists() else "# Asset Attribution\n\n"
    marker = f"https://polyhaven.com/a/{slug}"
    if marker in existing:
        return
    author_str = ", ".join(authors) if authors else "Poly Haven Contributors"
    line = f"- **{name}** (`{slug}`, {asset_type}) — by {author_str}, CC0 1.0 Universal ({marker})\n"
    if not existing.endswith("\n"):
        existing += "\n"
    attr_path.write_text(existing + line, encoding="utf-8")


def _run_self_test() -> int:
    assert SLUG_RE.match("asphalt_02")
    assert not SLUG_RE.match("../bad")
    mock_files = {
        "Diffuse": {"2k": {"jpg": {"url": "https://example/diff.jpg", "md5": "abc"}}},
        "nor_gl": {"2k": {"png": {"url": "https://example/nor.png", "md5": "def"}, "jpg": {"url": "https://example/nor.jpg", "md5": "ghi"}}},
        "arm": {"2k": {"jpg": {"url": "https://example/arm.jpg", "md5": "jkl"}}},
        "Rough": {"2k": {"jpg": {"url": "https://example/rough.jpg", "md5": "mno"}}},
    }
    sel = select_texture_maps(mock_files, "2k", "jpg")
    assert set(sel.keys()) == {"albedo", "normal_gl", "orm"}, f"Unexpected map set: {sel}"
    with tempfile.TemporaryDirectory() as td:
        ap = Path(td) / "ATTRIBUTION.md"
        append_attribution(ap, "asphalt_02", "Asphalt 02", "textures", ["Rob Tuytel"])
        append_attribution(ap, "asphalt_02", "Asphalt 02", "textures", ["Rob Tuytel"])  # idempotent
        txt = ap.read_text(encoding="utf-8")
        assert txt.count("https://polyhaven.com/a/asphalt_02") == 1, txt
    print("fetch_polyhaven_cc0.py self-test PASSED")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Search & download CC0 HDRIs and PBR texture sets from Poly Haven.")
    ap.add_argument("--search", help="Keyword search query")
    ap.add_argument("--id", dest="slug", help="Exact Poly Haven asset slug to download")
    ap.add_argument("--type", choices=["hdris", "textures", "all"], default="textures", help="Asset type")
    ap.add_argument("--res", default="2k", help="Resolution: 1k, 2k, 4k (default: 2k)")
    ap.add_argument("--format", help="Preferred file format (hdr/exr for hdris; jpg/png for textures)")
    ap.add_argument("--out-dir", default=".", help="Output directory for downloaded files")
    ap.add_argument("--attribution", help="Optional path to ATTRIBUTION.md to append CC0 credit")
    ap.add_argument("--limit", type=int, default=12, help="Max search results to print")
    ap.add_argument("--self-test", action="store_true", help="Run offline unit self-test")
    args = ap.parse_args()

    if args.self_test:
        return _run_self_test()

    if args.search:
        assets = api_get("assets", {"t": args.type} if args.type != "all" else None)
        terms = [t.lower() for t in args.search.split() if t.strip()]
        hits = []
        for slug, rec in assets.items():
            hay = " ".join([slug, rec.get("name", ""), " ".join(rec.get("tags", [])), " ".join(rec.get("categories", []))]).lower()
            score = sum(1 for t in terms if t in hay)
            if score > 0:
                hits.append((score, rec.get("download_count", 0), slug, rec))
        hits.sort(reverse=True)
        for _, dl, slug, rec in hits[: args.limit]:
            dims = rec.get("dimensions")
            dim_s = f" size={dims[0]/1000:.2f}x{dims[1]/1000:.2f}m" if isinstance(dims, list) and len(dims) == 2 else ""
            print(f"{slug:38s} | {rec.get('name',''):28s} | dl={dl:7d}{dim_s}")
        return 0

    if not args.slug:
        ap.print_help()
        return 1

    if not SLUG_RE.match(args.slug):
        raise ValueError(f"Invalid Poly Haven slug: {args.slug}")

    info = api_get(f"info/{args.slug}")
    files = api_get(f"files/{args.slug}")
    out_dir = Path(args.out_dir)
    authors = sorted((info.get("authors") or {}).keys()) if isinstance(info.get("authors"), dict) else []
    dims = info.get("dimensions")
    dims_m = [round(dims[0] / 1000.0, 4), round(dims[1] / 1000.0, 4)] if isinstance(dims, list) and len(dims) == 2 else None

    downloaded: Dict[str, str] = {}
    if args.type == "hdris" or "hdri" in files:
        fmt = args.format or "hdr"
        entry = files.get("hdri", {}).get(args.res, {}).get(fmt)
        if not entry:
            raise ValueError(f"HDRI {args.slug} not available at res={args.res} format={fmt}")
        dest = out_dir / f"{args.slug}_{args.res}.{fmt}"
        download_verified(entry["url"], dest, entry.get("md5"))
        downloaded["hdri"] = str(dest)
    else:
        fmt = args.format or "jpg"
        selected = select_texture_maps(files, args.res, fmt)
        if not selected:
            raise ValueError(f"No PBR maps matched for {args.slug} at res={args.res} format={fmt}")
        for role, entry in selected.items():
            # Keep PNG for normal maps if available to avoid JPEG 8x8 block artifacts on smooth surfaces
            if role == "normal_gl":
                png_entry = files.get("nor_gl", {}).get(args.res, {}).get("png")
                if png_entry and not args.format:
                    entry = png_entry
            ext = urllib.parse.urlparse(entry["url"]).path.rsplit(".", 1)[-1]
            dest = out_dir / f"{args.slug}_{role}_{args.res}.{ext}"
            download_verified(entry["url"], dest, entry.get("md5"))
            downloaded[role] = str(dest)

    if args.attribution:
        append_attribution(Path(args.attribution), args.slug, info.get("name", args.slug), args.type, authors)

    print(
        json.dumps(
            {
                "id": args.slug,
                "name": info.get("name", args.slug),
                "license": "CC0-1.0",
                "authors": authors,
                "dimensions_m": dims_m,
                "files": downloaded,
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
