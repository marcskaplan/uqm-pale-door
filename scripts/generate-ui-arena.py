#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate Pale Drift 4.0 Master Edition Visual & HUD Overhaul assets:
  1. Flagship HUD Silhouette (base/ui/flagshipstatus.ani)
  2. Outfit Blueprint (base/ui/outfit.ani)
  3. Lantern Dockyard / Shipyard (base/ui/shipyard.ani)
  4. Precursor Vanguard Planetary Lander (base/lander/lander.ani & lander-pc.ani)
  5. Pale Drift Combat Arena:
     - Crystalline Quartz Asteroids (base/battle/asteroid-{big,med,sml}.ani)
     - Harmonic Plasma Booms (base/battle/boom-{big,med,sml}.ani)
     - Harmonic Impact Blasts (base/battle/blast-{big,med,sml}.ani)
     - Pale Drift Starfield (base/battle/stars.ani)
  6. Custom Beyond the Pale Door Credits Background & Script
     (base/cutscene/credits/credback.ani + credits.txt)

Preserves exact frame counts, dimensions, and hotspots from mm-0.8.5-content.uqm
so every UQM UI slot, hangar icon, and physics collider aligns pixel-for-pixel.
"""

import io
import math
import zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
SRC_UQM = ROOT / "public" / "assets" / "mm-0.8.5-content.uqm"
ADDON_BASE = ROOT / "addon-src" / "pale-door" / "base"


def clamp(v, lo=0, hi=255):
    return max(lo, min(hi, int(round(v))))


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_rgb(c1, c2, t):
    return (
        clamp(lerp(c1[0], c2[0], t)),
        clamp(lerp(c1[1], c2[1], t)),
        clamp(lerp(c1[2], c2[2], t)),
    )


def crisp_alpha(im: Image.Image, threshold: int = 96) -> Image.Image:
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
    """Return list of (filename, rest_tokens_str) for each frame line."""
    lines = []
    for raw in zf.read(ani_path).decode("utf-8", "replace").splitlines():
        s = raw.strip()
        if not s:
            continue
        parts = s.split()
        lines.append((parts[0], parts[1:]))
    return lines


def load_base_rgba(zf: zipfile.ZipFile, base_dir: str, fname: str, tokens) -> Image.Image:
    raw = zf.read(f"{base_dir}/{fname}")
    im = Image.open(io.BytesIO(raw))
    t_idx = int(tokens[0]) if len(tokens) >= 1 else -1
    if im.mode == "P" and t_idx >= 0:
        pal = im.getpalette()
        rgba = Image.new("RGBA", im.size, (0, 0, 0, 0))
        src = im.load()
        dst = rgba.load()
        for y in range(im.size[1]):
            for x in range(im.size[0]):
                idx = src[x, y]
                if idx == t_idx:
                    dst[x, y] = (0, 0, 0, 0)
                else:
                    dst[x, y] = (pal[idx * 3], pal[idx * 3 + 1], pal[idx * 3 + 2], 255)
        return rgba
    return im.convert("RGBA")


def remap_chrome_color(r: int, g: int, b: int, warm_gold: bool = True) -> tuple:
    """Shift classic 1992 steel-blue/grey UI chrome into Pale Drift obsidian-teal & gold."""
    lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
    sat = (max(r, g, b) - min(r, g, b)) / 255.0
    # Preserve strong warning reds / greens / bright yellows
    if r > g + 55 and r > b + 55:
        return (clamp(r * 1.05), clamp(g * 0.92 + 12), clamp(b * 0.85 + 10))
    if g > r + 45 and g > b + 45:
        return (clamp(r * 0.75 + 10), clamp(g * 1.02), clamp(b * 1.12 + 18))
    if r > 170 and g > 140 and b < 90:
        return (clamp(r * 1.02), clamp(g * 0.98), clamp(b * 0.85 + 10))

    # Blue / steel / grey panels -> deep obsidian teal with gold trim on bright edges
    if b >= r and b >= g and sat > 0.10:
        # Deep indigo-teal shadow to luminous cyan highlight
        if lum < 0.25:
            t = lum / 0.25
            return lerp_rgb((6, 13, 22), (16, 44, 62), t)
        elif lum < 0.65:
            t = (lum - 0.25) / 0.40
            return lerp_rgb((16, 44, 62), (48, 148, 178), t)
        else:
            t = (lum - 0.65) / 0.35
            return lerp_rgb((48, 148, 178), (156, 236, 250), t)

    # Neutral greys -> warm Precursor bronze-slate / antique gold bevels
    if warm_gold:
        if lum < 0.14:
            t = lum / 0.14
            return lerp_rgb((7, 12, 20), (18, 28, 42), t)
        elif lum < 0.48:
            t = (lum - 0.14) / 0.34
            return lerp_rgb((18, 28, 42), (76, 98, 114), t)
        elif lum < 0.78:
            t = (lum - 0.48) / 0.30
            return lerp_rgb((76, 98, 114), (206, 172, 102), t)
        else:
            t = (lum - 0.78) / 0.22
            return lerp_rgb((206, 172, 102), (255, 236, 178), t)
    else:
        return lerp_rgb((8, 16, 26), (168, 224, 240), lum)


def paint_vanguard_hud_silhouette(im: Image.Image):
    """Paint the golden-and-cyan Precursor Vanguard silhouette into flagshipstatus-000.png (63x137)
    aligned to UQM's exact module-slot coordinate region (y=46..106, center x=31)."""
    # Clear old grey ship silhouette interior while leaving borders & module lines crisp
    draw = ImageDraw.Draw(im)
    # Draw subtle dark obsidian recess behind ship bay (x=6..56, y=43..108)
    for y in range(43, 109):
        for x in range(6, 57):
            dist_c = abs(x - 31) / 26.0
            r, g, b, a = im.getpixel((x, y))
            # Soft deep space-teal recess
            bg = lerp_rgb((8, 18, 28), (4, 10, 18), min(1.0, dist_c))
            im.putpixel((x, y), (*bg, 255))

    # Subtle blueprint grid lines inside recess
    for gx in range(11, 56, 10):
        draw.line([(gx, 44), (gx, 107)], fill=(14, 34, 48, 255))
    for gy in range(48, 108, 10):
        draw.line([(7, gy), (55, gy)], fill=(14, 34, 48, 255))

    # Draw Precursor Vanguard silhouette (3x supersampled on overlay for crisp curves)
    S = 3
    ov = Image.new("RGBA", (63 * S, 137 * S), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    cx = 31 * S

    # Outer cyan harmonic energy halo
    halo_poly = [
        (cx, 44 * S),
        (cx + 10 * S, 56 * S),
        (cx + 21 * S, 70 * S),
        (cx + 21 * S, 96 * S),
        (cx + 12 * S, 104 * S),
        (cx - 12 * S, 104 * S),
        (cx - 21 * S, 96 * S),
        (cx - 21 * S, 70 * S),
        (cx - 10 * S, 56 * S),
    ]
    od.polygon(halo_poly, fill=(24, 92, 118, 95))

    # Swept Precursor wing nacelles (gold & bronze armor)
    wing_poly = [
        (cx, 46 * S),
        (cx + 7 * S, 55 * S),
        (cx + 18 * S, 68 * S),
        (cx + 19 * S, 95 * S),
        (cx + 13 * S, 100 * S),
        (cx + 11 * S, 88 * S),
        (cx + 7 * S, 98 * S),
        (cx - 7 * S, 98 * S),
        (cx - 11 * S, 88 * S),
        (cx - 13 * S, 100 * S),
        (cx - 19 * S, 95 * S),
        (cx - 18 * S, 68 * S),
        (cx - 7 * S, 55 * S),
    ]
    od.polygon(wing_poly, fill=(138, 108, 52, 255), outline=(238, 202, 118, 255))

    # Inner armored dorsal spine (dark obsidian-teal channel where UQM draws modules!)
    spine_poly = [
        (cx, 50 * S),
        (cx + 5 * S, 58 * S),
        (cx + 5 * S, 99 * S),
        (cx - 5 * S, 99 * S),
        (cx - 5 * S, 58 * S),
    ]
    od.polygon(spine_poly, fill=(18, 36, 52, 255), outline=(92, 214, 240, 255))

    # Twin cyan harmonic wing veins
    for side in (-1, 1):
        od.line(
            [(cx + side * 6 * S, 60 * S), (cx + side * 15 * S, 72 * S), (cx + side * 15 * S, 94 * S)],
            fill=(88, 234, 255, 255),
            width=S,
        )
        # Engine thruster tips at stern
        od.rectangle(
            [cx + side * 14 * S - 2 * S, 96 * S, cx + side * 14 * S + 2 * S, 101 * S],
            fill=(110, 242, 255, 255),
        )

    # Golden Precursor forward crest / prow gem
    od.polygon(
        [(cx, 46 * S), (cx + 3 * S, 52 * S), (cx, 55 * S), (cx - 3 * S, 52 * S)],
        fill=(255, 232, 148, 255),
    )
    od.ellipse([cx - 2 * S, 50 * S, cx + 2 * S, 54 * S], fill=(120, 250, 255, 255))

    ov_small = ov.resize((63, 137), Image.Resampling.LANCZOS)
    im.alpha_composite(ov_small)


def build_ui_chrome(zf: zipfile.ZipFile):
    """Build flagshipstatus.ani, outfit.ani, and shipyard.ani."""
    ui_dir = ADDON_BASE / "ui"
    ui_dir.mkdir(parents=True, exist_ok=True)

    # 1. flagshipstatus.ani (24 frames)
    fs_frames = parse_ani(zf, "base/ui/flagshipstatus.ani")
    fs_ani_lines = []
    for i, (fname, toks) in enumerate(fs_frames):
        if i == 0:
            im = load_base_rgba(zf, "base/ui", fname, toks)
            px = im.load()
            for y in range(im.size[1]):
                for x in range(im.size[0]):
                    r, g, b, a = px[x, y]
                    if a > 0:
                        px[x, y] = (*remap_chrome_color(r, g, b, warm_gold=True), a)
            paint_vanguard_hud_silhouette(im)
            im.convert("RGB").save(ui_dir / fname)
            fs_ani_lines.append(f"{fname} {' '.join(toks)}")
        else:
            # Preserve exact module/fuel/crew indicator frames verbatim
            (ui_dir / fname).write_bytes(zf.read(f"base/ui/{fname}"))
            fs_ani_lines.append(f"{fname} {' '.join(toks)}")
    (ui_dir / "flagshipstatus.ani").write_text("\n".join(fs_ani_lines) + "\n", encoding="utf-8")
    print(f"  [OK] base/ui/flagshipstatus.ani ({len(fs_frames)} frames, custom Vanguard HUD silhouette)")

    # 2. outfit.ani (2 frames: outfit-000.png & outfit-red.png)
    out_frames = parse_ani(zf, "base/ui/outfit.ani")
    out_ani_lines = []
    for i, (fname, toks) in enumerate(out_frames):
        im = load_base_rgba(zf, "base/ui", fname, toks)
        w, h = im.size
        px = im.load()
        # First pass: remap vanilla blue/grey blueprint to deep Precursor obsidian & gold
        for y in range(h):
            for x in range(w):
                r, g, b, a = px[x, y]
                lum = (r + g + b) / 3.0
                if i == 1 and r > g + 35 and r > b + 35:
                    # Keep outfit-red highlight vivid coral-crimson
                    px[x, y] = (clamp(r * 1.05), clamp(g * 0.75 + 16), clamp(b * 0.8 + 18), 255)
                elif lum < 12:
                    # Deep Precursor blueprint background with subtle engineering grid
                    grid = (x % 16 == 0 or y % 16 == 0)
                    px[x, y] = (12, 28, 42, 255) if grid else (6, 14, 24, 255)
                else:
                    px[x, y] = (*remap_chrome_color(r, g, b, warm_gold=True), 255)

        # Add subtle golden Precursor corner chevrons & cyan resonance rails along outer margin
        draw = ImageDraw.Draw(im)
        accent = (255, 118, 92, 255) if i == 1 else (76, 224, 248, 255)
        gold = (224, 186, 108, 255)
        # Outer frame accent rails (strictly in 3px border margin so zero module slots are touched)
        draw.rectangle([1, 1, w - 2, h - 2], outline=(38, 86, 108, 255))
        for cx, cy, dx, dy in [(3, 3, 1, 1), (w - 4, 3, -1, 1), (3, h - 4, 1, -1), (w - 4, h - 4, -1, -1)]:
            draw.line([(cx, cy), (cx + dx * 14, cy)], fill=gold, width=1)
            draw.line([(cx, cy), (cx, cy + dy * 14)], fill=gold, width=1)
            draw.point((cx + dx * 3, cy + dy * 3), fill=accent)
        # Subtle harmonic wing inlays near top/bottom perimeter (y=6..14, y=174..182)
        draw.line([(40, 8), (w - 40, 8)], fill=(26, 72, 92, 255))
        draw.line([(60, 10), (w - 60, 10)], fill=accent)
        draw.line([(40, h - 9), (w - 40, h - 9)], fill=(26, 72, 92, 255))

        im.convert("RGB").save(ui_dir / fname)
        out_ani_lines.append(f"{fname} {' '.join(toks)}")
    (ui_dir / "outfit.ani").write_text("\n".join(out_ani_lines) + "\n", encoding="utf-8")
    print(f"  [OK] base/ui/outfit.ani ({len(out_frames)} frames, Precursor Vanguard engineering blueprint)")

    # 3. shipyard.ani (29 frames)
    sy_frames = parse_ani(zf, "base/ui/shipyard.ani")
    sy_ani_lines = []
    for i, (fname, toks) in enumerate(sy_frames):
        if i in (0, 28):
            im = load_base_rgba(zf, "base/ui", fname, toks)
            px = im.load()
            w, h = im.size
            for y in range(h):
                for x in range(w):
                    r, g, b, a = px[x, y]
                    if a == 0:
                        continue
                    nr, ng, nb = remap_chrome_color(r, g, b, warm_gold=True)
                    # Add soft Lantern twilight nebula shimmer in the deep dark hangar recesses
                    if i == 0 and (r + g + b) < 30:
                        wave = 0.5 + 0.5 * math.sin(x * 0.045 + y * 0.03)
                        nr = clamp(nr + 4 + wave * 6)
                        ng = clamp(ng + 10 + wave * 12)
                        nb = clamp(nb + 16 + wave * 18)
                    px[x, y] = (nr, ng, nb, a)
            if i == 0:
                draw = ImageDraw.Draw(im)
                # Golden Lantern Dockyard trim beams across central promenade (y=72..78)
                draw.line([(2, 71), (w - 3, 71)], fill=(224, 184, 104, 255))
                draw.line([(2, 72), (w - 3, 72)], fill=(72, 218, 244, 255))
                draw.line([(2, 83), (w - 3, 83)], fill=(72, 218, 244, 255))
                draw.line([(2, 84), (w - 3, 84)], fill=(224, 184, 104, 255))
                # Glowing Lantern beacon nodes between hangar bays
                for bx in range(20, w - 15, 38):
                    draw.rectangle([bx - 1, 75, bx + 1, 80], fill=(128, 248, 255, 255))
                im.convert("RGB").save(ui_dir / fname)
                sy_ani_lines.append(f"{fname} {' '.join(toks)}")
            else:
                # Frame 28 has transparent mask color — save as crisp RGBA with -1 -1 hotspot
                im.save(ui_dir / fname)
                hx, hy = toks[2], toks[3]
                sy_ani_lines.append(f"{fname} -1 -1 {hx} {hy}")
        else:
            # Keep button / ship-nameplate overlay frames exact from base archive
            (ui_dir / fname).write_bytes(zf.read(f"base/ui/{fname}"))
            sy_ani_lines.append(f"{fname} {' '.join(toks)}")
    (ui_dir / "shipyard.ani").write_text("\n".join(sy_ani_lines) + "\n", encoding="utf-8")
    print(f"  [OK] base/ui/shipyard.ani ({len(sy_frames)} frames, Lantern crystalline dockyard)")


def draw_vanguard_shuttle_sprite(angle_deg: float, size: int = 12) -> Image.Image:
    """Render a sleek golden-and-cyan Precursor Vanguard Planetary Lander at `angle_deg`
    (0 deg = pointing UP / north, matching UQM 16-angle convention: idx*22.5 deg clockwise)."""
    S = 6
    canvas = Image.new("RGBA", (size * S, size * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    cx = cy = (size * S) / 2.0
    r = size * S * 0.44

    # In UQM facing 0 is UP (-Y), increasing clockwise
    rad = math.radians(angle_deg)
    fx, fy = math.sin(rad), -math.cos(rad)   # forward unit vector
    rx, ry = math.cos(rad), math.sin(rad)    # right unit vector

    def pt(fwd, side):
        return (cx + fx * fwd * r + rx * side * r, cy + fy * fwd * r + ry * side * r)

    # Dark gold/bronze outer outline hull (swept twin-prong Precursor shuttle)
    hull = [
        pt(1.02, 0.0),
        pt(0.35, 0.42),
        pt(-0.15, 0.92),
        pt(-0.82, 0.76),
        pt(-0.55, 0.32),
        pt(-0.88, 0.0),
        pt(-0.55, -0.32),
        pt(-0.82, -0.76),
        pt(-0.15, -0.92),
        pt(0.35, -0.42),
    ]
    d.polygon(hull, fill=(214, 172, 78, 255), outline=(120, 82, 26, 255))

    # Bright gold dorsal highlight
    core = [
        pt(0.86, 0.0),
        pt(0.22, 0.30),
        pt(-0.48, 0.48),
        pt(-0.48, -0.48),
        pt(0.22, -0.30),
    ]
    d.polygon(core, fill=(252, 224, 134, 255))

    # Glowing cyan Precursor canopy & wing harmonic strips
    canopy = [
        pt(0.55, 0.0),
        pt(0.08, 0.22),
        pt(-0.30, 0.14),
        pt(-0.30, -0.14),
        pt(0.08, -0.22),
    ]
    d.polygon(canopy, fill=(84, 240, 255, 255))
    d.line([pt(-0.08, 0.72), pt(-0.62, 0.62)], fill=(96, 246, 255, 255), width=max(2, S // 2))
    d.line([pt(-0.08, -0.72), pt(-0.62, -0.62)], fill=(96, 246, 255, 255), width=max(2, S // 2))

    # Bright stern ion pulse
    d.ellipse(
        [pt(-0.74, 0.0)[0] - S * 0.6, pt(-0.74, 0.0)[1] - S * 0.6,
         pt(-0.74, 0.0)[0] + S * 0.6, pt(-0.74, 0.0)[1] + S * 0.6],
        fill=(185, 252, 255, 255),
    )

    out = canvas.resize((size, size), Image.Resampling.LANCZOS)
    return crisp_alpha(out, threshold=92)


def draw_lander_hud_card(base_im: Image.Image, w: int, h: int, is_pc_sidebar: bool) -> Image.Image:
    """Repaint the lander status card (frame 32 = 54x51) or PC sidebar (frame 60 = 27x67)
    with our golden-and-cyan Precursor Vanguard Shuttle icon at the top."""
    im = base_im.copy().convert("RGBA")
    px = im.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a > 0:
                px[x, y] = (*remap_chrome_color(r, g, b, warm_gold=True), a)

    # Clear the old lander graphic region (top half) and paint our high-res Vanguard Shuttle
    d = ImageDraw.Draw(im)
    if is_pc_sidebar:
        # 27x67: ship is in x=4..22, y=2..21
        d.rectangle([3, 2, 23, 21], fill=(8, 18, 28, 255))
        shuttle = draw_vanguard_shuttle_sprite(0.0, size=18)
        im.alpha_composite(shuttle, (4, 3))
        return im.convert("RGB")
    else:
        # 54x51: ship is in x=10..43, y=2..21
        d.rectangle([10, 2, 43, 21], fill=(8, 18, 28, 255))
        shuttle = draw_vanguard_shuttle_sprite(0.0, size=19)
        im.alpha_composite(shuttle, (17, 2))
        return im


def build_lander(zf: zipfile.ZipFile):
    """Build base/lander/lander.ani (61 frames) and base/lander/lander-pc.ani (60 frames)."""
    ld_dir = ADDON_BASE / "lander"
    ld_dir.mkdir(parents=True, exist_ok=True)

    frames = parse_ani(zf, "base/lander/lander.ani")
    ani_lines = []
    for i, (fname, toks) in enumerate(frames):
        hx, hy = toks[2], toks[3]
        if i < 16:
            # 16 directional lander rotation frames (0..15)
            angle = i * (360.0 / 16.0)
            spr = draw_vanguard_shuttle_sprite(angle, size=12)
            spr.save(ld_dir / fname)
            ani_lines.append(f"{fname} -1 -1 6 6")
        elif i == 32:
            # 54x51 lander status display card
            base_im = load_base_rgba(zf, "base/lander", fname, toks)
            card = draw_lander_hud_card(base_im, base_im.size[0], base_im.size[1], is_pc_sidebar=False)
            card.save(ld_dir / fname)
            ani_lines.append(f"{fname} -1 -1 {hx} {hy}")
        elif i == 60:
            # 27x67 lander-pc.png opaque sidebar
            base_im = load_base_rgba(zf, "base/lander", fname, toks)
            card = draw_lander_hud_card(base_im, base_im.size[0], base_im.size[1], is_pc_sidebar=True)
            card.save(ld_dir / fname)
            ani_lines.append(f"{fname} {' '.join(toks)}")
        else:
            # Preserve thrust/weapon/shield/explosion frames verbatim for pixel-exact hitboxes
            (ld_dir / fname).write_bytes(zf.read(f"base/lander/{fname}"))
            ani_lines.append(f"{fname} {' '.join(toks)}")

    (ld_dir / "lander.ani").write_text("\n".join(ani_lines) + "\n", encoding="utf-8")

    # Also build lander-pc.ani (uses same shared lander-000..059.png files!)
    pc_frames = parse_ani(zf, "base/lander/lander-pc.ani")
    pc_lines = []
    for i, (fname, toks) in enumerate(pc_frames):
        hx, hy = toks[2], toks[3]
        if i < 16:
            pc_lines.append(f"{fname} -1 -1 6 6")
        elif i == 32:
            pc_lines.append(f"{fname} -1 -1 {hx} {hy}")
        else:
            if not (ld_dir / fname).exists():
                (ld_dir / fname).write_bytes(zf.read(f"base/lander/{fname}"))
            pc_lines.append(f"{fname} {' '.join(toks)}")
    (ld_dir / "lander-pc.ani").write_text("\n".join(pc_lines) + "\n", encoding="utf-8")
    print(f"  [OK] base/lander/lander.ani ({len(frames)} frames) & lander-pc.ani ({len(pc_frames)} frames)")


def render_crystal_asteroid(frame_idx: int, total_frames: int, size: int) -> Image.Image:
    """Render a rotating Pale Drift faceted obsidian-quartz asteroid with cyan & amber veins.
    Frames 0..19 rotate smoothly; frame 20 is the shattering/splitting frame."""
    S = 4
    w = h = size * S
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = cy = w / 2.0
    ang_off = (frame_idx / max(1, total_frames - 1)) * 2.0 * math.pi

    if frame_idx >= total_frames - 1:
        # Frame 20: shattering crystalline shards burst
        for k in range(6):
            a = k * (math.pi / 3.0) + 0.3
            px = cx + math.cos(a) * w * 0.28
            py = cy + math.sin(a) * h * 0.28
            sr = w * 0.14
            poly = [
                (px + math.cos(a) * sr, py + math.sin(a) * sr),
                (px + math.cos(a + 2.1) * sr * 0.7, py + math.sin(a + 2.1) * sr * 0.7),
                (px + math.cos(a - 2.1) * sr * 0.7, py + math.sin(a - 2.1) * sr * 0.7),
            ]
            d.polygon(poly, fill=(68, 222, 245, 255) if k % 2 == 0 else (244, 190, 92, 255))
        return crisp_alpha(im.resize((size, size), Image.Resampling.LANCZOS), threshold=85)

    # Irregular faceted 9-vertex rock contour
    radii = [0.43, 0.36, 0.45, 0.34, 0.42, 0.38, 0.44, 0.33, 0.40]
    n = len(radii)
    pts = []
    for k, rad_f in enumerate(radii):
        a = ang_off + k * (2.0 * math.pi / n)
        pts.append((cx + math.cos(a) * w * rad_f, cy + math.sin(a) * h * rad_f))

    # Deep obsidian-indigo base rock
    d.polygon(pts, fill=(26, 38, 56, 255), outline=(14, 20, 34, 255))

    # Lit facets (directional light from top-left)
    center = (cx - w * 0.04, cy - h * 0.04)
    for k in range(n):
        p1 = pts[k]
        p2 = pts[(k + 1) % n]
        mx = (p1[0] + p2[0]) * 0.5 - cx
        my = (p1[1] + p2[1]) * 0.5 - cy
        light = max(0.0, min(1.0, 0.52 - (mx * 0.65 + my * 0.75) / (w * 0.55)))
        col = lerp_rgb((22, 34, 52), (92, 134, 158), light)
        d.polygon([center, p1, p2], fill=(*col, 255))

    # Glowing harmonic crystal veins embedded in asteroid
    v1_a = ang_off + 0.55
    v2_a = ang_off + 2.85
    v3_a = ang_off + 4.70
    d.line(
        [(cx + math.cos(v1_a) * w * 0.32, cy + math.sin(v1_a) * h * 0.32),
         (cx + math.cos(v2_a) * w * 0.24, cy + math.sin(v2_a) * h * 0.24)],
        fill=(84, 238, 255, 255),
        width=max(2, S // 2),
    )
    d.line(
        [(cx, cy), (cx + math.cos(v3_a) * w * 0.30, cy + math.sin(v3_a) * h * 0.30)],
        fill=(248, 196, 98, 255),
        width=max(2, S // 2),
    )
    # Specular crystal gem dot
    gx = cx + math.cos(v1_a) * w * 0.18
    gy = cy + math.sin(v1_a) * h * 0.18
    gr = max(2, w * 0.06)
    d.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=(210, 252, 255, 255))

    return crisp_alpha(im.resize((size, size), Image.Resampling.LANCZOS), threshold=92)


def render_harmonic_boom(frame_idx: int, total_frames: int, max_size: int) -> Image.Image:
    """Render a cyan-to-gold harmonic plasma explosion frame (9 frames: tiny -> flare -> ring -> fade)."""
    t = frame_idx / max(1, total_frames - 1)
    # Size curve matches UQM boom (1 -> peak -> 1)
    if frame_idx in (0, total_frames - 1):
        im = Image.new("RGBA", (max(1, max_size // 4), max(1, max_size // 4)), (0, 0, 0, 0))
        im.putpixel((0, 0), (140, 248, 255, 255) if frame_idx == 0 else (240, 160, 72, 255))
        return im

    sz = max(3, int(round(max_size * math.sin(t * math.pi) ** 0.55)))
    if sz % 2 == 0:
        sz += 1
    S = 4
    im = Image.new("RGBA", (sz * S, sz * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = cy = (sz * S) / 2.0
    r = (sz * S) * 0.46

    # Color evolves: blinding cyan-white -> golden harmonic core -> coral-amber embers
    if t < 0.38:
        outer = (72, 232, 255, 255)
        inner = (242, 255, 255, 255)
    elif t < 0.68:
        outer = (248, 186, 76, 255)
        inner = (158, 248, 255, 255)
    else:
        outer = (224, 102, 64, 255)
        inner = (255, 212, 118, 255)

    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=outer)
    ir = r * (0.68 if t < 0.6 else 0.42)
    d.ellipse([cx - ir, cy - ir, cx + ir, cy + ir], fill=inner)

    return crisp_alpha(im.resize((sz, sz), Image.Resampling.LANCZOS), threshold=85)


def render_harmonic_blast(frame_idx: int, total_frames: int, size: int) -> Image.Image:
    """Render an 8-frame directional/sparkling harmonic energy impact blast."""
    sz = max(3, size)
    S = 4
    im = Image.new("RGBA", (sz * S, sz * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = cy = (sz * S) / 2.0
    ang = frame_idx * (math.pi / 4.0)
    r = (sz * S) * 0.45

    # 4-point star flare rotating across the 8 frames
    pts = []
    for k in range(8):
        a = ang + k * (math.pi / 4.0)
        rad = r if (k % 2 == 0) else r * 0.38
        pts.append((cx + math.cos(a) * rad, cy + math.sin(a) * rad))
    col_outer = (88, 238, 255, 255) if (frame_idx % 2 == 0) else (255, 206, 98, 255)
    d.polygon(pts, fill=col_outer)
    cr = r * 0.34
    d.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=(248, 255, 255, 255))
    return crisp_alpha(im.resize((sz, sz), Image.Resampling.LANCZOS), threshold=88)


def build_battle_arena(zf: zipfile.ZipFile):
    """Build Pale Drift combat arena sprites: asteroids, booms, blasts, and stars."""
    bt_dir = ADDON_BASE / "battle"
    bt_dir.mkdir(parents=True, exist_ok=True)

    # 1. Asteroids (big=26px, med=14px, sml=8px; 21 frames each)
    for tier, sz in [("big", 26), ("med", 14), ("sml", 8)]:
        ani_path = f"base/battle/asteroid-{tier}.ani"
        frames = parse_ani(zf, ani_path)
        out_lines = []
        for i, (fname, toks) in enumerate(frames):
            spr = render_crystal_asteroid(i, len(frames), sz)
            spr.save(bt_dir / fname)
            hx, hy = spr.size[0] // 2, spr.size[1] // 2
            out_lines.append(f"{fname} -1 -1 {hx} {hy}")
        (bt_dir / f"asteroid-{tier}.ani").write_text("\n".join(out_lines) + "\n", encoding="utf-8")

    # 2. Booms (big=9px, med=5px, sml=3px; 9 frames each)
    for tier, sz in [("big", 9), ("med", 5), ("sml", 3)]:
        ani_path = f"base/battle/boom-{tier}.ani"
        frames = parse_ani(zf, ani_path)
        out_lines = []
        for i, (fname, toks) in enumerate(frames):
            spr = render_harmonic_boom(i, len(frames), sz)
            spr.save(bt_dir / fname)
            hx, hy = spr.size[0] // 2, spr.size[1] // 2
            out_lines.append(f"{fname} -1 -1 {hx} {hy}")
        (bt_dir / f"boom-{tier}.ani").write_text("\n".join(out_lines) + "\n", encoding="utf-8")

    # 3. Blasts (big=11px, med=7px, sml=3px; 8 frames each)
    for tier, sz in [("big", 11), ("med", 7), ("sml", 3)]:
        ani_path = f"base/battle/blast-{tier}.ani"
        frames = parse_ani(zf, ani_path)
        out_lines = []
        for i, (fname, toks) in enumerate(frames):
            spr = render_harmonic_blast(i, len(frames), sz)
            spr.save(bt_dir / fname)
            hx, hy = spr.size[0] // 2, spr.size[1] // 2
            out_lines.append(f"{fname} -1 -1 {hx} {hy}")
        (bt_dir / f"blast-{tier}.ani").write_text("\n".join(out_lines) + "\n", encoding="utf-8")

    # 4. Stars (3 frames: 5x5 pale-gold twinkle, 11x11 cyan Pale Drift beacon star, 1x1 teal speck)
    st_frames = parse_ani(zf, "base/battle/stars.ani")
    st_lines = []
    # Frame 0: 5x5 warm pale gold star
    s0 = Image.new("RGBA", (5, 5), (0, 0, 0, 0))
    for x, y, col in [
        (2, 2, (255, 244, 210, 255)),
        (2, 1, (220, 186, 118, 255)), (2, 3, (220, 186, 118, 255)),
        (1, 2, (220, 186, 118, 255)), (3, 2, (220, 186, 118, 255)),
    ]:
        s0.putpixel((x, y), col)
    s0.save(bt_dir / st_frames[0][0])
    st_lines.append(f"{st_frames[0][0]} -1 -1 2 2")

    # Frame 1: 11x11 luminous cyan Pale Drift star cross
    s1 = Image.new("RGBA", (11, 11), (0, 0, 0, 0))
    d1 = ImageDraw.Draw(s1)
    d1.line([(5, 1), (5, 9)], fill=(68, 198, 224, 255))
    d1.line([(1, 5), (9, 5)], fill=(68, 198, 224, 255))
    d1.line([(5, 3), (5, 7)], fill=(176, 246, 255, 255))
    d1.line([(3, 5), (7, 5)], fill=(176, 246, 255, 255))
    d1.rectangle([4, 4, 6, 6], fill=(236, 254, 255, 255))
    s1.save(bt_dir / st_frames[1][0])
    st_lines.append(f"{st_frames[1][0]} -1 -1 5 5")

    # Frame 2: 1x1 deep teal distant star
    s2 = Image.new("RGBA", (1, 1), (118, 212, 232, 255))
    s2.save(bt_dir / st_frames[2][0])
    st_lines.append(f"{st_frames[2][0]} -1 -1 0 0")

    (bt_dir / "stars.ani").write_text("\n".join(st_lines) + "\n", encoding="utf-8")
    print("  [OK] base/battle/{asteroid,boom,blast}-{big,med,sml}.ani & stars.ani (Pale Drift arena)")


def build_credits():
    """Paint custom 320x240 Pale Drift Credits Background and write custom credits.txt."""
    cr_dir = ADDON_BASE / "cutscene" / "credits"
    cr_dir.mkdir(parents=True, exist_ok=True)

    W, H = 320, 240
    im = Image.new("RGB", (W, H), (5, 10, 18))
    px = im.load()

    # Deep Pale Drift twilight nebula with Eleventh Rainbow World horizon glow (kept rich & dark in center for crisp scrolling text)
    for y in range(H):
        ny = y / float(H - 1)
        for x in range(W):
            nx = x / float(W - 1)
            # Subtle radial horizon glow near bottom center
            dx = (nx - 0.5) * 1.4
            dy = (ny - 0.96) * 1.6
            dist = math.sqrt(dx * dx + dy * dy)
            glow = max(0.0, 1.0 - dist * 1.15) ** 2.2
            # Left/right teal & amber nebula ribbons (keeping center band dark for text readability)
            edge_w = abs(nx - 0.5) * 2.0
            neb1 = (0.5 + 0.5 * math.sin(nx * 6.0 + ny * 3.8)) * (edge_w ** 1.4)
            neb2 = (0.5 + 0.5 * math.cos(nx * 4.2 - ny * 5.1 + 1.1)) * (edge_w ** 1.6)

            r = clamp(6 + neb2 * 38 + glow * 135)
            g = clamp(12 + neb1 * 56 + neb2 * 24 + glow * 105)
            b = clamp(24 + neb1 * 88 + glow * 78)
            px[x, y] = (r, g, b)

    # Crisp starfield along outer columns
    d = ImageDraw.Draw(im)
    rng = 215908
    for _ in range(140):
        rng = (rng * 1103515245 + 12345) & 0x7FFFFFFF
        sx = rng % W
        rng = (rng * 1103515245 + 12345) & 0x7FFFFFFF
        sy = rng % (H - 32)
        rng = (rng * 1103515245 + 12345) & 0x7FFFFFFF
        bright = 80 + (rng % 140)
        if abs(sx - W // 2) < 92:
            bright = bright // 2  # keep center readable
        col = (bright, clamp(bright * 1.05), clamp(bright * 1.15)) if (rng & 1) else (clamp(bright * 1.1), bright, clamp(bright * 0.78))
        d.point((sx, sy), fill=col)

    # Eleventh Rainbow World silhouette arc at the bottom horizon
    d.arc([24, 198, W - 24, 320], start=200, end=340, fill=(108, 232, 250), width=2)
    d.arc([28, 200, W - 28, 322], start=202, end=338, fill=(242, 194, 108), width=1)

    # Faint Precursor golden border pillars on extreme left & right
    d.line([(6, 10), (6, H - 10)], fill=(54, 112, 128))
    d.line([(W - 7, 10), (W - 7, H - 10)], fill=(54, 112, 128))
    d.line([(9, 16), (9, H - 16)], fill=(112, 92, 54))
    d.line([(W - 10, 16), (W - 10, H - 16)], fill=(112, 92, 54))

    im.save(cr_dir / "credback-000.png")
    (cr_dir / "credback.ani").write_text("credback-000.png -1 -1 0 0\n", encoding="utf-8")

    credits_txt = """#(Pale Door Title)
17 C BEYOND THE PALE DOOR
13 C
An Unofficial Fan Total Conversion of The Ur-Quan Masters
Alpha/Beta Release v0.23 (Silence & Echo)
................................................... 
 

#(Story & World caption)
17 C STORY & WORLD DESIGN

#(Story & World crew)
13 C
Marc Kaplan & Antigravity
2,000+ Bespoke Spoken Lines across 19 Voiced Roles
33 Planetary Expedition Logs & 4 Earned Finale Endings
Painted Intro, Interlude, Ending, & Epilogue Sequences
 

#(Cast of the Pale Drift caption)
17 C CAST OF THE PALE DRIFT

#(Cast of the Pale Drift)
13 C
Caretaker Laleel -- The Lantern Waystation (AY 51725)
Archivist Vance -- Androsynth Echoes
Cantor Sola & Grieving Elders -- Veshari Bell-Spire
Root-Speaker Moss -- Mycelid Chorus
Factor Krag -- Korrak Syndicate
Warden Kael -- Iron Penitents
Stone-Speaker Korrath -- Living Taalo Enclave
Archon Vael-Orr -- The Last Living Precursor
The Choir of Silence -- The Stillness
Scout Clench & Spathi Refuge Council
The Lattice Architects & Trader Krell (Deep-Rim Melnorme)
Orz Unmasked, Arilou Watchers, Static Cult & Relay Drones
 

#(Visuals & Fleet Rework caption)
17 C ARTWORK & FLEET OVERHAUL

#(Visuals & Fleet crew)
13 C
Reworked Pale Drift Ships & Animated Combat Captains
4 Swappable Flagship Chassis & 33 Hull Modules
Phase-Silver Mirror Wingman & Under-Space Tethers
Custom Lantern Dockyard & Dynamic Epilogue Chronicle
 

#(Original Soundtrack caption)
17 C ORIGINAL AUDIO & SOUNDTRACK

#(Original Soundtrack crew)
13 C
23 Seamless Rotating Pale Drift OGG Themes
15 Custom Ship Victory Fanfares & Red Alert
19 Neural AI Faction Speech Voice Packs
 

#(Engine & Web Port caption)
17 C WASM ENGINE & WEB LAUNCHER

#(Engine & Web Port crew)
13 C
Emscripten 3.1.74 WebAssembly Runtime
Tactical StarMap, Native Long-Range Scanner & Live Atlas
Live Expedition HUD, Shareable Voyage Card & Story Reader
 

#(Original Masters caption)
17 C BASED ON THE IMMORTAL CLASSIC

#(Original Masters)
13 C
THE UR-QUAN MASTERS
Originally Created by Fred Ford & Paul Reiche III
Toys for Bob (1992)
 

#(UQM MegaMod caption)
17 C ENGINE FOUNDATION

#(UQM MegaMod)
13 C
The Ur-Quan Masters Project
UQM MegaMod 0.8.5 Crew (JHGuitarFreak, Kruzen,
Volasaurus, Bummer6, Clay, Nackles42 & Contributors)
 

#(Closing)
17 C THE LANTERN STAYS LIT

#(Closing note)
13 C
Thank you for sailing past the Pale Door, Captain.
The Lantern stays lit for every traveler still awake.
 
"""
    (cr_dir / "credits.txt").write_text(credits_txt, encoding="utf-8", newline="\n")
    print("  [OK] base/cutscene/credits/{credback.ani,credits.txt} (custom Beyond the Pale Door credits)")


def main():
    print("Generating Pale Drift 4.0 UI, HUD, Lander, Arena & Credits assets...")
    with zipfile.ZipFile(SRC_UQM, "r") as zf:
        build_ui_chrome(zf)
        build_lander(zf)
        build_battle_arena(zf)
    build_credits()
    print("Done! All UI/HUD/Lander/Arena/Credits assets generated.")


if __name__ == "__main__":
    main()
