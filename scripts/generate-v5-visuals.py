#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate Pale Drift 5.0 visual assets:
  1. base/nav/underspace.ani (6 crimson-violet abyssal reality-tear vortex sprites matching quasispace.ani)
  2. Custom painted Sa-Matra Sequel Intro & Ending cutscenes (320x200 .png + 640x360 web banners)
"""

import io
import math
import zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent.parent
SRC_UQM = ROOT / "public" / "assets" / "mm-0.8.5-content.uqm"
ADDON_BASE = ROOT / "addon-src" / "pale-door" / "base"
IMG_DIR = ROOT / "public" / "img"
ART_DIR = Path("/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/045a444e-8f20-4ccf-8bec-6179891f7ccb")


def clamp(v, lo=0, hi=255):
    return max(lo, min(hi, int(round(v))))


def crisp_alpha(im: Image.Image, threshold: int = 86) -> Image.Image:
    rgba = im.convert("RGBA")
    px = rgba.load()
    w, h = rgba.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < threshold:
                px[x, y] = (0, 0, 0, 0)
            else:
                px[x, y] = (r, g, b, 255)
    return rgba


def build_underspace_vortices():
    """Create base/nav/underspace.ani (6 frames matching quasispace.ani geometry & hotspots)
    with jagged crimson-violet & obsidian-white abyssal reality tears."""
    nav_dir = ADDON_BASE / "nav"
    nav_dir.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(SRC_UQM, "r") as zf:
        qs_lines = [l.strip() for l in zf.read("base/nav/quasispace.ani").decode("utf-8").splitlines() if l.strip()]
        out_lines = []
        for idx, line in enumerate(qs_lines):
            parts = line.split()
            orig_name = parts[0]
            hx, hy = parts[3], parts[4]
            base_im = Image.open(io.BytesIO(zf.read(f"base/nav/{orig_name}")))
            w, h = base_im.size

            S = 4
            canvas = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
            d = ImageDraw.Draw(canvas)
            cx, cy = (w * S) / 2.0, (h * S) / 2.0
            rx, ry = (w * S) * 0.45, (h * S) * 0.45

            # Outer violet-crimson jagged rift aura
            n_pts = 12
            phase = idx * 0.52
            outer_pts = []
            for k in range(n_pts):
                a = phase + k * (2.0 * math.pi / n_pts)
                rad_m = 1.0 if (k % 2 == 0) else 0.72
                outer_pts.append((cx + math.cos(a) * rx * rad_m, cy + math.sin(a) * ry * rad_m))
            d.polygon(outer_pts, fill=(118, 22, 132, 255), outline=(228, 72, 198, 255))

            # Swirling crimson-magenta inner vortex ring
            irx, iry = rx * 0.72, ry * 0.72
            d.ellipse([cx - irx, cy - iry, cx + irx, cy + iry], fill=(198, 34, 118, 255), outline=(255, 118, 178, 255))

            # Dark obsidian eye + blinding pale-violet fissure core
            crx, cry = rx * 0.44, ry * 0.44
            d.ellipse([cx - crx, cy - cry, cx + crx, cy + cry], fill=(22, 6, 36, 255), outline=(242, 176, 255, 255))

            # Vertical abyssal slit / eye glint
            slit = [
                (cx, cy - cry * 0.85),
                (cx + crx * 0.35, cy),
                (cx, cy + cry * 0.85),
                (cx - crx * 0.35, cy),
            ]
            d.polygon(slit, fill=(255, 232, 255, 255))

            spr = crisp_alpha(canvas.resize((w, h), Image.Resampling.LANCZOS), threshold=82)
            out_name = f"underspace-{idx:03d}.png"
            spr.save(nav_dir / out_name)
            out_lines.append(f"{out_name} -1 -1 {hx} {hy}")

    (nav_dir / "underspace.ani").write_text("\n".join(out_lines) + "\n", encoding="utf-8")
    print(f"  [OK] base/nav/underspace.ani ({len(out_lines)} crimson-violet Under-Space vortices)")


def find_latest_artifact(prefix: str) -> Path:
    matches = sorted(ART_DIR.glob(f"{prefix}*.jpg"))
    if not matches:
        raise FileNotFoundError(f"Missing generated cutscene image: {prefix}*.jpg in {ART_DIR}")
    return matches[-1]


def install_v5_cutscenes():
    """Convert our 6 painted Sa-Matra sequel & Under-Space cutscenes into 320x200 UQM PNGs
    (intro-000..004.png, ending-004..005.png) and 640x360 web banners."""
    intro_dir = ADDON_BASE / "cutscene" / "intro"
    end_dir = ADDON_BASE / "cutscene" / "ending"
    intro_dir.mkdir(parents=True, exist_ok=True)
    end_dir.mkdir(parents=True, exist_ok=True)
    IMG_DIR.mkdir(parents=True, exist_ok=True)

    intro_map = [
        ("cutscene_v5_samatra_nova",    intro_dir / "intro-000.png", IMG_DIR / "cutscene-intro-samatra.jpg"),
        ("cutscene_v5_scar_blooms",     intro_dir / "intro-001.png", IMG_DIR / "cutscene-intro.jpg"),
        ("cutscene_v5_vanguard_pulled", intro_dir / "intro-002.png", IMG_DIR / "cutscene-intro-vanguard.jpg"),
        ("cutscene_v5_three_realms",    intro_dir / "intro-003.png", IMG_DIR / "cutscene-intro-realms.jpg"),
        ("cutscene_v5_underspace_heart",intro_dir / "intro-004.png", IMG_DIR / "cutscene-underspace.jpg"),
    ]
    for prefix, png_out, web_out in intro_map:
        src = find_latest_artifact(prefix)
        im = Image.open(src).convert("RGB")
        # 320x200 cropped cleanly for UQM cutscene slides
        uqm_im = ImageOps.fit(im, (320, 200), method=Image.Resampling.LANCZOS)
        uqm_im.save(png_out)
        # 640x360 web banner for Story Reader & Codex
        web_im = ImageOps.fit(im, (640, 360), method=Image.Resampling.LANCZOS)
        web_im.save(web_out, quality=88, optimize=True)
        print(f"  [OK] {png_out.relative_to(ADDON_BASE)} + {web_out.relative_to(ROOT)}")

    # Also update ending climax & finale slides (ending-003, ending-004, ending-005)
    end_map = [
        ("cutscene_v5_underspace_heart", end_dir / "ending-002.png", None),
        ("cutscene_v5_scar_sealed",      end_dir / "ending-004.png", IMG_DIR / "cutscene-ending.jpg"),
        ("cutscene_v5_scar_sealed",      end_dir / "ending-005.png", None),
    ]
    for prefix, png_out, web_out in end_map:
        src = find_latest_artifact(prefix)
        im = Image.open(src).convert("RGB")
        ImageOps.fit(im, (320, 200), method=Image.Resampling.LANCZOS).save(png_out)
        if web_out is not None:
            ImageOps.fit(im, (640, 360), method=Image.Resampling.LANCZOS).save(web_out, quality=88, optimize=True)
        print(f"  [OK] {png_out.relative_to(ADDON_BASE)}")


def main():
    print("Building Pale Drift 5.0 Under-Space vortices & painted Sa-Matra sequel cutscenes...")
    build_underspace_vortices()
    install_v5_cutscenes()
    print("Done!")


if __name__ == "__main__":
    main()
