#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate Final Boss Overhaul: "The Threshold" (Sa-Matra Spire replacement)
for Beyond the Pale Door (Pale Drift 4.0 Master Edition).

Replaces:
  - base/ships/samatra/samatra-{big,med,sml}.ani   (15 frames each: Spire hull, Void-Tear orbs, Pale Rift shield)
  - base/ships/samatra/generator-{big,med,sml}.ani (22 frames each: Rotating Stillness Stasis Generators)
  - base/ships/samatra/sentinel-{big,med,sml}.ani  (30 frames each: Orbiting Stillness Stasis Sentinels)
  - base/ships/samatra/samatra-cap.ani             (1 frame 64x120: Threshold Core Combat HUD)
  - base/planets/samatra-final.ani                 (1 frame 148x74: Orbital Threshold Spire)

All frame counts, pixel dimensions, and hotspots strictly match mm-0.8.5-content.uqm.
"""

import io
import math
import zipfile
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SRC_UQM = ROOT / "public" / "assets" / "mm-0.8.5-content.uqm"
ADDON_BASE = ROOT / "addon-src" / "pale-door" / "base"


def clamp(v, lo=0, hi=255):
    return max(lo, min(hi, int(round(v))))


def lerp_rgb(c1, c2, t):
    t = max(0.0, min(1.0, t))
    return (
        clamp(c1[0] + (c2[0] - c1[0]) * t),
        clamp(c1[1] + (c2[1] - c1[1]) * t),
        clamp(c1[2] + (c2[2] - c1[2]) * t),
    )


def crisp_alpha(im: Image.Image, threshold: int = 92) -> Image.Image:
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


def parse_ani(zf: zipfile.ZipFile, ani_path: str):
    lines = []
    for raw in zf.read(ani_path).decode("utf-8", "replace").splitlines():
        s = raw.strip()
        if not s:
            continue
        parts = s.split()
        lines.append((parts[0], parts[1:]))
    return lines


def render_threshold_spire_master(w: int = 296, h: int = 148) -> Image.Image:
    """Render the monumental Fractured Obsidian Threshold Spire (296x148 at 2x supersampling)."""
    S = 2
    W, H = w * S, h * S
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = W * 0.53, H * 0.48

    # 1. Outer pale-violet & ice-cyan abyssal rift aura around the central core
    for step in range(9, 0, -1):
        rx = W * (0.20 + step * 0.015)
        ry = H * (0.28 + step * 0.020)
        t = 1.0 - step / 9.0
        col = lerp_rgb((28, 16, 56), (118, 224, 252), t)
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(*col, clamp(32 + t * 90)))

    # 2. Outer fractured obsidian monolith wings (swept cathedral-spire silhouette spanning 296x148)
    outer_hull = [
        (W * 0.04, H * 0.50),
        (W * 0.14, H * 0.30),
        (W * 0.28, H * 0.14),
        (W * 0.44, H * 0.04),
        (W * 0.62, H * 0.04),
        (W * 0.78, H * 0.14),
        (W * 0.92, H * 0.32),
        (W * 0.97, H * 0.50),
        (W * 0.91, H * 0.70),
        (W * 0.76, H * 0.88),
        (W * 0.60, H * 0.96),
        (W * 0.42, H * 0.96),
        (W * 0.26, H * 0.86),
        (W * 0.13, H * 0.70),
    ]
    d.polygon(outer_hull, fill=(18, 16, 30, 255), outline=(66, 54, 108, 255))

    # 3. Sculpted obsidian monolith ridges & angular Precursor armor plates
    plates = [
        # Left obelisk spire arm
        [(W * 0.06, H * 0.50), (W * 0.22, H * 0.24), (W * 0.38, H * 0.22), (W * 0.32, H * 0.50), (W * 0.38, H * 0.78), (W * 0.22, H * 0.76)],
        # Right obelisk spire arm
        [(W * 0.95, H * 0.50), (W * 0.80, H * 0.24), (W * 0.66, H * 0.22), (W * 0.72, H * 0.50), (W * 0.66, H * 0.78), (W * 0.80, H * 0.76)],
        # Upper obsidian crown
        [(W * 0.34, H * 0.12), (W * 0.52, H * 0.04), (W * 0.70, H * 0.12), (W * 0.62, H * 0.26), (W * 0.42, H * 0.26)],
        # Lower obsidian crown
        [(W * 0.34, H * 0.88), (W * 0.52, H * 0.96), (W * 0.70, H * 0.88), (W * 0.62, H * 0.74), (W * 0.42, H * 0.74)],
    ]
    for idx, poly in enumerate(plates):
        fill = (32, 30, 54, 255) if idx < 2 else (42, 36, 68, 255)
        d.polygon(poly, fill=fill, outline=(108, 104, 158, 255))

    # 4. Shattered golden Precursor containment arcs (trying and failing to bind the rift!)
    for rx, ry, col, width in [
        (W * 0.29, H * 0.39, (186, 146, 72, 255), 5),
        (W * 0.25, H * 0.34, (242, 206, 118, 255), 3),
    ]:
        # Broken arc segments around the central abyssal tear
        for s_deg, e_deg in [(18, 80), (105, 168), (195, 258), (282, 344)]:
            d.arc([cx - rx, cy - ry, cx + rx, cy + ry], start=s_deg, end=e_deg, fill=col, width=width)

    # 5. Glowing QuasiSpace fracture veins radiating from core into the obsidian arms
    cracks = [
        [(cx, cy), (W * 0.26, H * 0.34), (W * 0.12, H * 0.48)],
        [(cx, cy), (W * 0.28, H * 0.66), (W * 0.14, H * 0.54)],
        [(cx, cy), (W * 0.76, H * 0.34), (W * 0.90, H * 0.48)],
        [(cx, cy), (W * 0.78, H * 0.64), (W * 0.90, H * 0.53)],
        [(cx, cy), (W * 0.46, H * 0.16), (W * 0.52, H * 0.06)],
        [(cx, cy), (W * 0.58, H * 0.82), (W * 0.52, H * 0.93)],
    ]
    for crack in cracks:
        d.line(crack, fill=(132, 86, 224, 255), width=6)
        d.line(crack, fill=(116, 238, 255, 255), width=2)

    # 6. Central Threshold Singularity ("The Pale Rift" heart)
    for r_f, col in [
        (0.18, (46, 22, 92, 255)),
        (0.14, (96, 62, 188, 255)),
        (0.105, (84, 212, 248, 255)),
        (0.070, (202, 248, 255, 255)),
        (0.038, (255, 255, 255, 255)),
    ]:
        rx, ry = W * r_f, H * r_f * 1.45
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=col)

    # 7. Crisp silver-violet harmonic pylons on outer tips
    for px, py in [
        (W * 0.08, H * 0.50), (W * 0.94, H * 0.50),
        (W * 0.52, H * 0.08), (W * 0.52, H * 0.92),
    ]:
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=(166, 244, 255, 255), outline=(244, 210, 124, 255))

    return crisp_alpha(im.resize((w, h), Image.Resampling.LANCZOS), threshold=86)


def render_void_orb(w: int, h: int, phase: float) -> Image.Image:
    S = 4
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = (w * S) / 2.0, (h * S) / 2.0
    r = min(cx, cy) * 0.9
    outer = (146, 86, 244, 255) if phase < 0.5 else (92, 226, 255, 255)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=outer)
    d.ellipse([cx - r * 0.62, cy - r * 0.62, cx + r * 0.62, cy + r * 0.62], fill=(210, 248, 255, 255))
    d.ellipse([cx - r * 0.30, cy - r * 0.30, cx + r * 0.30, cy + r * 0.30], fill=(255, 255, 255, 255))
    return crisp_alpha(im.resize((w, h), Image.Resampling.LANCZOS), threshold=85)


def render_rift_shield_bar(w: int, h: int, step: int) -> Image.Image:
    """Pulsing Pale Rift barrier arc (frames 11..14 of samatra.ani)."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    for y in range(h):
        ny = abs((y / max(1, h - 1)) - 0.5) * 2.0
        for x in range(w):
            nx = (x / max(1, w - 1)) * 2.0 - 1.0
            # Tapered arc shape
            arc = 1.0 - (nx * nx) * 0.65 - ny * 0.85
            if arc > 0.08:
                wave = 0.5 + 0.5 * math.sin(nx * 10.0 + step * 1.57)
                c1 = (116, 72, 232)
                c2 = (112, 242, 255)
                col = lerp_rgb(c1, c2, wave * 0.7 + arc * 0.3)
                if arc > 0.62:
                    col = lerp_rgb(col, (255, 255, 255), 0.55)
                px[x, y] = (*col, 255)
    return im


def render_stasis_generator(w: int, h: int, frame_idx: int, total: int) -> Image.Image:
    """Rotating Stillness Stasis Generator (22 frames: 0..19 active rotating ring, 20..21 fractured core)."""
    S = 4
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = (w * S) / 2.0, (h * S) / 2.0
    r = min(cx, cy) * 0.88
    ang = (frame_idx / 20.0) * 2.0 * math.pi

    if frame_idx >= 20:
        # Shattering overload burst
        col = (255, 212, 118, 255) if frame_idx == 20 else (164, 246, 255, 255)
        for k in range(8):
            a = k * (math.pi / 4.0) + frame_idx * 0.4
            d.line([(cx, cy), (cx + math.cos(a) * r, cy + math.sin(a) * r)], fill=col, width=max(2, S))
        d.ellipse([cx - r * 0.45, cy - r * 0.45, cx + r * 0.45, cy + r * 0.45], fill=(255, 255, 255, 255))
        return crisp_alpha(im.resize((w, h), Image.Resampling.LANCZOS), threshold=85)

    # Dark obsidian octagonal housing
    oct_pts = []
    for k in range(8):
        a = ang + k * (math.pi / 4.0)
        oct_pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    d.polygon(oct_pts, fill=(24, 20, 44, 255), outline=(142, 108, 232, 255))

    # Rotating golden Precursor stabilizer prongs (4 prongs)
    for k in range(4):
        a = ang + k * (math.pi / 2.0)
        x1, y1 = cx + math.cos(a) * r * 0.42, cy + math.sin(a) * r * 0.42
        x2, y2 = cx + math.cos(a) * r * 0.94, cy + math.sin(a) * r * 0.94
        d.line([(x1, y1), (x2, y2)], fill=(238, 198, 104, 255), width=max(2, S))

    # Pulsing pale-cyan/violet stasis core
    pulse = 0.82 + 0.18 * math.sin(frame_idx * 0.62)
    cr = r * 0.48 * pulse
    d.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=(92, 224, 252, 255))
    d.ellipse([cx - cr * 0.55, cy - cr * 0.55, cx + cr * 0.55, cy + cr * 0.55], fill=(240, 252, 255, 255))

    return crisp_alpha(im.resize((w, h), Image.Resampling.LANCZOS), threshold=88)


def render_stasis_sentinel(w: int, h: int, frame_idx: int) -> Image.Image:
    """Orbiting Stillness Stasis Sentinel (0..5 rotating diamond eye, 24..29 collapsing spark)."""
    if w <= 1 or h <= 1:
        return Image.new("RGBA", (1, 1), (0, 0, 0, 0))
    S = 4
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = (w * S) / 2.0, (h * S) / 2.0
    r = min(cx, cy) * 0.88

    if frame_idx < 6:
        ang = frame_idx * (math.pi / 3.0)
        pts = [(cx + math.cos(ang + k * math.pi / 2.0) * r, cy + math.sin(ang + k * math.pi / 2.0) * r) for k in range(4)]
        d.polygon(pts, fill=(32, 22, 60, 255), outline=(140, 232, 255, 255))
        d.ellipse([cx - r * 0.48, cy - r * 0.48, cx + r * 0.48, cy + r * 0.48], fill=(186, 112, 255, 255))
        d.ellipse([cx - r * 0.22, cy - r * 0.22, cx + r * 0.22, cy + r * 0.22], fill=(255, 255, 255, 255))
    else:
        # Frames 24..29: shrinking cyan-violet collapse
        col = (128, 240, 255, 255) if (frame_idx % 2 == 0) else (206, 134, 255, 255)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
        d.ellipse([cx - r * 0.45, cy - r * 0.45, cx + r * 0.45, cy + r * 0.45], fill=(255, 255, 255, 255))

    return crisp_alpha(im.resize((w, h), Image.Resampling.LANCZOS), threshold=85)


def render_threshold_cap() -> Image.Image:
    """64x120 Threshold Spire combat status readout (samatra-cap-000.png)."""
    W, H = 64, 120
    im = Image.new("RGB", (W, H), (10, 8, 22))
    d = ImageDraw.Draw(im)

    # Subtle obsidian-violet radial background
    px = im.load()
    for y in range(H):
        for x in range(W):
            dx = (x - W / 2.0) / (W * 0.5)
            dy = (y - H * 0.46) / (H * 0.5)
            dist = math.sqrt(dx * dx + dy * dy)
            g = max(0.0, 1.0 - dist * 0.95) ** 1.8
            px[x, y] = lerp_rgb((8, 6, 18), (48, 26, 86), g)

    # Ornate Precursor border
    d.rectangle([1, 1, W - 2, H - 2], outline=(92, 74, 148))
    d.rectangle([3, 3, W - 4, H - 4], outline=(218, 178, 96))

    # Vertical fractured obsidian spire silhouette inside status frame
    cx = W // 2
    spire = [
        (cx, 12), (cx + 14, 34), (cx + 20, 58), (cx + 14, 84),
        (cx, 106), (cx - 14, 84), (cx - 20, 58), (cx - 14, 34),
    ]
    d.polygon(spire, fill=(22, 18, 38), outline=(124, 118, 178))
    # Glowing violet-cyan fracture spine
    d.line([(cx, 18), (cx, 100)], fill=(122, 238, 255), width=2)
    d.ellipse([cx - 10, 48, cx + 10, 68], fill=(116, 74, 228), outline=(156, 244, 255))
    d.ellipse([cx - 5, 53, cx + 5, 63], fill=(242, 254, 255))
    # Broken golden rings
    d.arc([cx - 18, 38, cx + 18, 78], start=20, end=155, fill=(240, 200, 112), width=2)
    d.arc([cx - 18, 38, cx + 18, 78], start=200, end=335, fill=(240, 200, 112), width=2)

    return im


def main():
    print("Generating Final Boss Overhaul: The Threshold Spire...")
    sm_dir = ADDON_BASE / "ships" / "samatra"
    sm_dir.mkdir(parents=True, exist_ok=True)
    pl_dir = ADDON_BASE / "planets"
    pl_dir.mkdir(parents=True, exist_ok=True)

    master_spire = render_threshold_spire_master(296, 148)

    with zipfile.ZipFile(SRC_UQM, "r") as zf:
        # 1. samatra-{big,med,sml}.ani (15 frames each)
        for tier in ("big", "med", "sml"):
            ani_path = f"base/ships/samatra/samatra-{tier}.ani"
            frames = parse_ani(zf, ani_path)
            lines = []
            for i, (fname, toks) in enumerate(frames):
                base_im = Image.open(io.BytesIO(zf.read(f"base/ships/samatra/{fname}")))
                bw, bh = base_im.size
                hx, hy = toks[2], toks[3]
                if i == 0:
                    spr = crisp_alpha(master_spire.resize((bw, bh), Image.Resampling.LANCZOS), threshold=86)
                    spr.save(sm_dir / fname)
                    lines.append(f"{fname} -1 -1 {hx} {hy}")
                elif i in (1, 2):
                    spr = render_void_orb(bw, bh, 0.0 if i == 1 else 0.6)
                    spr.save(sm_dir / fname)
                    lines.append(f"{fname} -1 -1 {hx} {hy}")
                elif i >= 11:
                    spr = render_rift_shield_bar(bw, bh, i - 11)
                    spr.save(sm_dir / fname)
                    lines.append(f"{fname} -1 -1 {hx} {hy}")
                else:
                    # 1x1 empty spacer frames (3..10)
                    Image.new("RGBA", (1, 1), (0, 0, 0, 0)).save(sm_dir / fname)
                    lines.append(f"{fname} -1 -1 {hx} {hy}")
            (sm_dir / f"samatra-{tier}.ani").write_text("\n".join(lines) + "\n", encoding="utf-8")

        # 2. generator-{big,med,sml}.ani (22 frames each)
        for tier in ("big", "med", "sml"):
            ani_path = f"base/ships/samatra/generator-{tier}.ani"
            frames = parse_ani(zf, ani_path)
            lines = []
            for i, (fname, toks) in enumerate(frames):
                base_im = Image.open(io.BytesIO(zf.read(f"base/ships/samatra/{fname}")))
                bw, bh = base_im.size
                hx, hy = toks[2], toks[3]
                spr = render_stasis_generator(bw, bh, i, len(frames))
                spr.save(sm_dir / fname)
                lines.append(f"{fname} -1 -1 {hx} {hy}")
            (sm_dir / f"generator-{tier}.ani").write_text("\n".join(lines) + "\n", encoding="utf-8")

        # 3. sentinel-{big,med,sml}.ani (30 frames each)
        for tier in ("big", "med", "sml"):
            ani_path = f"base/ships/samatra/sentinel-{tier}.ani"
            frames = parse_ani(zf, ani_path)
            lines = []
            for i, (fname, toks) in enumerate(frames):
                base_im = Image.open(io.BytesIO(zf.read(f"base/ships/samatra/{fname}")))
                bw, bh = base_im.size
                hx, hy = toks[2], toks[3]
                spr = render_stasis_sentinel(bw, bh, i)
                spr.save(sm_dir / fname)
                lines.append(f"{fname} -1 -1 {hx} {hy}")
            (sm_dir / f"sentinel-{tier}.ani").write_text("\n".join(lines) + "\n", encoding="utf-8")

        # 4. samatra-cap.ani (64x120)
        cap = render_threshold_cap()
        cap.save(sm_dir / "samatra-cap-000.png")
        (sm_dir / "samatra-cap.ani").write_text("samatra-cap-000.png -1 -1 0 0\n", encoding="utf-8")

        # 5. base/planets/samatra-final.ani (148x74 orbital view)
        orb = crisp_alpha(master_spire.resize((148, 74), Image.Resampling.LANCZOS), threshold=86)
        orb.save(pl_dir / "samatra-final-000.png")
        (pl_dir / "samatra-final.ani").write_text("samatra-final-000.png -1 -1 74 44\n", encoding="utf-8")

    print("  [OK] base/ships/samatra/{samatra,generator,sentinel}-{big,med,sml}.ani + samatra-cap.ani")
    print("  [OK] base/planets/samatra-final.ani (orbital Threshold Spire)")


if __name__ == "__main__":
    main()
