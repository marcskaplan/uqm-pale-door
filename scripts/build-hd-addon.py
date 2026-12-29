#!/usr/bin/env python3
"""Build public/assets/pale-door-hd.uqm — the 4x HD (1280x960) visual override pack
for UQM: Beyond the Pale Door when MegaMod 0.8.5 HD (mm-hd) is enabled.

Architecture:
  - In SD mode (resolutionfactor = 0), only pale-door.uqm loads (100% unchanged).
  - In HD mode (resolutionfactor = 2, 1280x960), engine/src/uqm/setup.c loads:
      mm-0.8.5-content.uqm -> mm-hd -> pale-door -> pale-door-hd -> pale-door-voices
  - pale-door-hd.uqm overrides EVERY GFXRES key from pale-door.rmp with crisp 4x HD
    sprites, 4x hotspots, 4x comm portraits (972x428), 4x combat captains (220x120),
    4x ships/planets/xenofauna/UI, plus HD-only comm aliases (comm.starbas.graphics,
    comm.chmmr.red.graphics, comm.orz.angry.graphics) and 1280x800 ANI4X cutscene packs.
  - Uses high-resolution public/img/*.jpg master paintings where mathematically matched
    for cutscenes, premultiplied RGBa LANCZOS scaling for halo-free transparent sprites,
    and deterministic ZIP packaging so CI can build public/assets/pale-door-hd.uqm
    cleanly without checking bulky HD PNG binaries into Git.
"""

from __future__ import annotations

import io
import os
import sys
import time
import zipfile
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Dict, List, Set, Tuple

from PIL import Image, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parent.parent
SD_ROOT = ROOT / "addon-src" / "pale-door"
SD_RMP = SD_ROOT / "pale-door.rmp"
WEB_IMG_DIR = ROOT / "public" / "img"
OUT_UQM = ROOT / "public" / "assets" / "pale-door-hd.uqm"

SCALE = 4

# Mathematically verified 1:1 matches (RMS < 0.8) between SD 320x200 cutscene frames
# and higher-resolution source paintings in public/img/ (640x400 / 640x360 / 960x540).
HIGHRES_SLIDE_SOURCES: Dict[str, str] = {
    "base/cutscene/intro/title-001.png": "hero-pale-door.jpg",
    "base/cutscene/intro/intro-000.png": "cutscene-intro-samatra.jpg",
    "base/cutscene/intro/intro-001.png": "cutscene-intro.jpg",
    "base/cutscene/intro/intro-002.png": "cutscene-intro-vanguard.jpg",
    "base/cutscene/intro/intro-003.png": "vanguard-damaged.jpg",
    "base/cutscene/interludes/interlude-000.png": "cutscene-stillness.jpg",
    "base/cutscene/interludes/interlude-001.png": "vanguard-damaged.jpg",
    "base/cutscene/interludes/interlude-002.png": "cutscene-anchors.jpg",
    "base/cutscene/interludes/interlude-004.png": "cutscene-intro-realms.jpg",
    "base/cutscene/interludes/interlude-006.png": "cutscene-threshold.jpg",
    "base/cutscene/interludes/interlude-007.png": "cutscene-underspace.jpg",
    "base/cutscene/interludes/interlude-008.png": "cutscene-suicide.jpg",
    "base/cutscene/ending/ending-001.png": "cutscene-suicide.jpg",
    "base/cutscene/ending/ending-003.png": "cutscene-reborn.jpg",
    "base/cutscene/ending/ending-004.png": "cutscene-ending.jpg",
    "base/cutscene/ending/ending-005.png": "cutscene-ending.jpg",
    "base/cutscene/ending/epilogue-000.png": "ending-laleel.jpg",
    "base/cutscene/ending/epilogue-001.png": "ending-krag.jpg",
    "base/cutscene/ending/epilogue-002.png": "ending-static.jpg",
    "base/cutscene/ending/epilogue-005.png": "cutscene-intro-realms.jpg",
    "base/cutscene/ending/epilogue-007.png": "ending-precursor.jpg",
    "base/cutscene/gameover/gameover-000.png": "cutscene-defeated.jpg",
    "base/cutscene/gameover/gameover-001.png": "cutscene-deathmarch.jpg",
    "base/cutscene/gameover/gameover-002.png": "cutscene-surrendered.jpg",
    "base/ui/newgame-000.png": "hero-pale-door.jpg",
    "base/ui/title.png": "hero-pale-door.jpg",
    # v0.32 Master 16:9 paintings for crisp native 972x428 HD comm screens (frame 000 resting face)
    "base/comm/zoqfotpik/zoqfotpik-000.png": "race-hollowed.jpg",
    "base/comm/thraddash/thraddash-000.png": "race-kesh.jpg",
    "base/comm/ilwrath/ilwrath-000.png": "race-exiles.jpg",
    "base/comm/yehat/yehat-000.png": "race-undertow.jpg",
    "base/comm/shofixti/shofixti-000.png": "race-mirror-bridge.jpg",
}

# Cutscene .ani packs loaded directly via ANI4X (not listed in pale-door.rmp)
EXTRA_CUTSCENE_ANIS = [
    "base/cutscene/intro/title.ani",
    "base/cutscene/intro/intro.ani",
    "base/cutscene/interludes/interludes.ani",
    "base/cutscene/ending/ending.ani",
    "base/cutscene/ending/epilogues.ani",
    "base/cutscene/gameover/gameover.ani",
]

# Extra HD-only comm graphics keys defined in mm-hd.rmp that Pale Door must keep custom
HD_COMM_ALIASES = [
    ("comm.starbas.graphics", "GFXRES:addons/pale-door-hd/base/comm/commander/commander.ani"),
    ("comm.chmmr.red.graphics", "GFXRES:addons/pale-door-hd/base/comm/chmmr/chmmr.ani"),
    ("comm.orz.angry.graphics", "GFXRES:addons/pale-door-hd/base/comm/orz/orz.ani"),
    ("comm.shofixti.alt.graphics", "GFXRES:addons/pale-door-hd/base/comm/shofixti/shofixti.ani"),
]


def _palette_to_rgba_with_trans(im: Image.Image, trans_idx: int) -> Image.Image:
    """Convert a palette-indexed ('P') image to RGBA, forcing trans_idx pixels to alpha=0."""
    # Respect both embedded PNG tRNS and .ani explicit transparent palette index
    pal = im.getpalette()
    if pal is None:
        return im.convert("RGBA")
    idx_data = im.tobytes()
    t_info = im.info.get("transparency", None)
    rgba_bytes = bytearray(len(idx_data) * 4)
    for i, idx in enumerate(idx_data):
        off = i * 4
        if trans_idx >= 0 and idx == trans_idx:
            rgba_bytes[off] = 0
            rgba_bytes[off + 1] = 0
            rgba_bytes[off + 2] = 0
            rgba_bytes[off + 3] = 0
        else:
            p_off = idx * 3
            rgba_bytes[off] = pal[p_off] if p_off < len(pal) else 0
            rgba_bytes[off + 1] = pal[p_off + 1] if p_off + 1 < len(pal) else 0
            rgba_bytes[off + 2] = pal[p_off + 2] if p_off + 2 < len(pal) else 0
            if isinstance(t_info, bytes) and idx < len(t_info):
                rgba_bytes[off + 3] = t_info[idx]
            elif isinstance(t_info, int) and idx == t_info:
                rgba_bytes[off + 3] = 0
            else:
                rgba_bytes[off + 3] = 255
    return Image.frombytes("RGBA", im.size, bytes(rgba_bytes))


def _is_painted_art(rel_png: str) -> bool:
    """True for full-bleed painterly assets (comm portraits, cutscenes, captains, full-screen UI)."""
    if rel_png.startswith(("base/comm/", "base/cutscene/")):
        return True
    if "-cap-" in rel_png or rel_png.endswith("-cap.png"):
        return True
    if rel_png in (
        "base/ui/newgame-000.png",
        "base/ui/title.png",
        "base/ui/title-000.png",
        "base/ui/title-001.png",
        "base/ui/starbase-000.png",
        "base/ui/shipyard-000.png",
    ) or rel_png.startswith("base/ui/outfit-"):
        return True
    return False


def _save_hd_png(im: Image.Image, quantize_opaque: bool = False) -> bytes:
    """Encode an HD PNG compactly; optionally quantize large opaque RGB scenes to 256-color P-mode."""
    out_im = im
    if quantize_opaque and im.mode == "RGB":
        out_im = im.quantize(
            colors=256,
            method=Image.Quantize.MEDIANCUT,
            dither=Image.Dither.FLOYDSTEINBERG,
        )
    buf = io.BytesIO()
    out_im.save(buf, format="PNG", compress_level=6)
    return buf.getvalue()


def _upscale_single_png(task: Tuple[str, int]) -> Tuple[str, bytes, bool]:
    """Worker function: upscale one SD PNG to 4x HD PNG bytes.

    Returns (rel_png, png_bytes, has_alpha).
    """
    rel_png, trans_idx = task
    src_path = SD_ROOT / rel_png
    sd_im = Image.open(src_path)
    sd_w, sd_h = sd_im.size
    hd_w, hd_h = sd_w * SCALE, sd_h * SCALE

    # 1. High-res master painting override for verified cutscene slides
    hi_name = HIGHRES_SLIDE_SOURCES.get(rel_png)
    if hi_name is not None:
        hi_path = WEB_IMG_DIR / hi_name
        if hi_path.exists():
            hi_im = Image.open(hi_path).convert("RGB")
            hd_im = ImageOps.fit(hi_im, (hd_w, hd_h), method=Image.Resampling.LANCZOS)
            hd_im = hd_im.filter(ImageFilter.UnsharpMask(radius=1.0, percent=80, threshold=3))
            return (rel_png, _save_hd_png(hd_im, quantize_opaque=True), False)

    # 2. Determine whether the sprite needs an alpha channel
    needs_alpha = False
    if sd_im.mode == "RGBA":
        needs_alpha = True
        work_im = sd_im
    elif sd_im.mode == "LA":
        needs_alpha = True
        work_im = sd_im.convert("RGBA")
    elif sd_im.mode == "P":
        if trans_idx >= 0 or "transparency" in sd_im.info:
            needs_alpha = True
            work_im = _palette_to_rgba_with_trans(sd_im, trans_idx)
        else:
            work_im = sd_im.convert("RGB")
    else:
        work_im = sd_im.convert("RGB")

    # 3. Upscale cleanly
    painted = _is_painted_art(rel_png)
    if needs_alpha:
        # Very tiny pixel dots (<= 4px in either dim, e.g. boom/status dots) look cleanest with NEAREST
        if sd_w <= 4 or sd_h <= 4:
            hd_im = work_im.resize((hd_w, hd_h), resample=Image.Resampling.NEAREST)
        else:
            # Premultiplied RGBa prevents dark edge halos around glowing ships & plasma bolts
            premul = work_im.convert("RGBa")
            hd_im = premul.resize((hd_w, hd_h), resample=Image.Resampling.LANCZOS).convert("RGBA")
        return (rel_png, _save_hd_png(hd_im, quantize_opaque=False), True)

    hd_im = work_im.resize((hd_w, hd_h), resample=Image.Resampling.LANCZOS)
    if painted:
        hd_im = hd_im.filter(ImageFilter.UnsharpMask(radius=1.1, percent=95, threshold=3))
    # Quantize large opaque scenes (> 200k HD pixels: cutscenes, comm portraits, menus) to save ~65% bandwidth
    quant = (hd_w * hd_h) >= 200_000
    return (rel_png, _save_hd_png(hd_im, quantize_opaque=quant), False)


def parse_sd_rmp() -> List[Tuple[str, str]]:
    """Return all (key, rel_ani_path) pairs for GFXRES entries in pale-door.rmp."""
    entries: List[Tuple[str, str]] = []
    prefix = "GFXRES:addons/pale-door/"
    for raw in SD_RMP.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = [x.strip() for x in line.split("=", 1)]
        if val.startswith(prefix):
            entries.append((key, val[len(prefix):]))
    return entries


def build_hd_addon() -> None:
    t0 = time.time()
    if not SD_RMP.exists():
        sys.exit(f"Missing {SD_RMP}. Run python3 scripts/build-addon.py first.")

    gfx_entries = parse_sd_rmp()
    ani_paths: Set[str] = {rel_ani for _, rel_ani in gfx_entries}
    for extra_ani in EXTRA_CUTSCENE_ANIS:
        if (SD_ROOT / extra_ani).exists():
            ani_paths.add(extra_ani)

    print(f"[pale-door-hd] Found {len(gfx_entries)} GFXRES keys across {len(ani_paths)} .ani packs")

    # Parse every .ani file and collect unique (rel_png, trans_idx) upscale tasks
    ani_parsed: Dict[str, List[Tuple[str, int, int, int, int]]] = {}
    png_tasks: Dict[str, int] = {}

    for rel_ani in sorted(ani_paths):
        ani_file = SD_ROOT / rel_ani
        if not ani_file.exists():
            sys.exit(f"Missing referenced SD .ani file: {ani_file}")
        ani_dir = str(Path(rel_ani).parent).replace("\\", "/")
        frames: List[Tuple[str, int, int, int, int]] = []
        for raw in ani_file.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line:
                continue
            parts = line.split()
            fn = parts[0]
            trans = int(parts[1]) if len(parts) > 1 else -1
            cmap = int(parts[2]) if len(parts) > 2 else -1
            hotx = int(parts[3]) if len(parts) > 3 else 0
            hoty = int(parts[4]) if len(parts) > 4 else 0
            rel_png = f"{ani_dir}/{fn}"
            if not (SD_ROOT / rel_png).exists():
                sys.exit(f"Missing SD PNG {rel_png} referenced by {rel_ani}")
            frames.append((fn, trans, cmap, hotx, hoty))
            # Prefer non-negative trans index if the same PNG is referenced twice
            if rel_png not in png_tasks or (png_tasks[rel_png] < 0 and trans >= 0):
                png_tasks[rel_png] = trans
        ani_parsed[rel_ani] = frames

    print(f"[pale-door-hd] Upscaling {len(png_tasks)} unique PNG frames to 4x HD (workers={os.cpu_count() or 4})...")

    # Parallel 4x upscaling
    hd_png_bytes: Dict[str, bytes] = {}
    hd_png_alpha: Dict[str, bool] = {}
    tasks = sorted(png_tasks.items())
    workers = max(1, min(8, os.cpu_count() or 4))
    with ProcessPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(_upscale_single_png, t) for t in tasks]
        done = 0
        for fut in as_completed(futs):
            rel_png, data, has_alpha = fut.result()
            hd_png_bytes[rel_png] = data
            hd_png_alpha[rel_png] = has_alpha
            done += 1
            if done % 600 == 0 or done == len(tasks):
                print(f"  ... {done}/{len(tasks)} HD sprites rendered ({time.time() - t0:.1f}s)")

    # Build pale-door-hd.rmp
    rmp_lines = [
        "# Beyond the Pale Door HD -- 4x (1280x960) Visual Override Index",
        "# Auto-generated by scripts/build-hd-addon.py",
        "",
    ]
    seen_keys: Set[str] = set()
    for key, rel_ani in gfx_entries:
        rmp_lines.append(f"{key} = GFXRES:addons/pale-door-hd/{rel_ani}")
        seen_keys.add(key)
    for key, val in HD_COMM_ALIASES:
        if key not in seen_keys:
            rmp_lines.append(f"{key} = {val}")
            seen_keys.add(key)
    rmp_text = "\n".join(rmp_lines) + "\n"

    # Build 4x .ani files
    ani_texts: Dict[str, str] = {}
    for rel_ani, frames in sorted(ani_parsed.items()):
        ani_dir = str(Path(rel_ani).parent).replace("\\", "/")
        out_lines = []
        for fn, orig_trans, orig_cmap, hotx, hoty in frames:
            rel_png = f"{ani_dir}/{fn}"
            has_alpha = hd_png_alpha[rel_png]
            # Truecolor PNGs in HD: -2 -1 for RGBA alpha, -1 -1 for opaque RGB
            hd_trans = -2 if has_alpha else -1
            hd_cmap = -1
            out_lines.append(f"{fn} {hd_trans} {hd_cmap} {hotx * SCALE} {hoty * SCALE}")
        ani_texts[rel_ani] = "\n".join(out_lines) + "\n"

    # Write deterministic ZIP archive: public/assets/pale-door-hd.uqm
    OUT_UQM.parent.mkdir(parents=True, exist_ok=True)
    tmp_out = OUT_UQM.with_suffix(".uqm.tmp")
    fixed_date = (2026, 1, 1, 0, 0, 0)

    def _writestr(zf: zipfile.ZipFile, arcname: str, payload: bytes, compress: int) -> None:
        zi = zipfile.ZipInfo(filename=arcname, date_time=fixed_date)
        zi.create_system = 3  # Unix
        zi.compress_type = compress
        zi.external_attr = 0o100644 << 16  # S_IFREG | 0644 (required by UQM uio_zip)
        zf.writestr(zi, payload)

    with zipfile.ZipFile(tmp_out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        _writestr(zf, "pale-door-hd/pale-door-hd.rmp", rmp_text.encode("utf-8"), zipfile.ZIP_DEFLATED)
        for rel_ani, txt in sorted(ani_texts.items()):
            _writestr(zf, f"pale-door-hd/{rel_ani}", txt.encode("utf-8"), zipfile.ZIP_DEFLATED)
        for rel_png in sorted(hd_png_bytes.keys()):
            # PNGs are already zlib-compressed; ZIP_STORED avoids wasted CPU & decompresses faster in WASM
            _writestr(zf, f"pale-door-hd/{rel_png}", hd_png_bytes[rel_png], zipfile.ZIP_STORED)

    tmp_out.replace(OUT_UQM)
    size_bytes = OUT_UQM.stat().st_size
    elapsed = time.time() - t0
    print(
        f"[pale-door-hd] Built {OUT_UQM.relative_to(ROOT)} "
        f"({size_bytes:,} bytes / {size_bytes / (1024 * 1024):.2f} MB) "
        f"in {elapsed:.1f}s — {len(seen_keys)} RMP keys, {len(ani_texts)} .ani packs, {len(hd_png_bytes)} HD PNGs"
    )


if __name__ == "__main__":
    build_hd_addon()
