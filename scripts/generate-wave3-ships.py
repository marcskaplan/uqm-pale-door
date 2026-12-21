#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate custom ship sprites, weapon effects, HUD/Melee icons, HyperSpace
warp animations, and 15-frame 55x30 animated combat captains for the final 3
Pale Drift ships:
  1. Precursor Flagship *Vanguard*  (base/ships/flagship + base/nav/flagship)
  2. Static Cultist *Broadcaster*   (base/ships/umgah)
  3. Corrupted Relay Drone          (base/ships/slylandro)

Zero non-Arilou vanilla ship sprites remain anywhere in Beyond the Pale Door!
"""

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance

ROOT = Path(__file__).resolve().parent.parent
ADDON_BASE = ROOT / "addon-src" / "pale-door" / "base"
ADDON_SHIPS = ADDON_BASE / "ships"
IMG_DIR = ROOT / "public" / "img"

CAP_W, CAP_H = 55, 30
ZONE_TURN = (15, 0, 25, 18)
ZONE_THRUST = (0, 0, 15, 30)
ZONE_WEAPON = (40, 0, 15, 30)
ZONE_SPECIAL = (15, 18, 25, 12)


def clamp(v, lo=0, hi=255):
    return max(lo, min(hi, int(round(v))))


def blend_px(base, color, alpha):
    return (
        clamp(base[0] * (1 - alpha) + color[0] * alpha),
        clamp(base[1] * (1 - alpha) + color[1] * alpha),
        clamp(base[2] * (1 - alpha) + color[2] * alpha),
    )


def crisp_alpha(im: Image.Image, threshold: int = 105) -> Image.Image:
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


def trim_with_hotspot(im: Image.Image, cx: float, cy: float, pad: int = 1):
    bbox = im.getbbox()
    if not bbox:
        return im, int(round(cx)), int(round(cy))
    x0 = max(0, bbox[0] - pad)
    y0 = max(0, bbox[1] - pad)
    x1 = min(im.width, bbox[2] + pad)
    y1 = min(im.height, bbox[3] + pad)
    cropped = im.crop((x0, y0, x1, y1))
    hx = max(0, min(cropped.width - 1, int(round(cx - x0))))
    hy = max(0, min(cropped.height - 1, int(round(cy - y0))))
    return cropped, hx, hy


def save_ani_frames(out_dir: Path, stem: str, frames_and_hotspots, transparent_flag: int = -2):
    out_dir.mkdir(parents=True, exist_ok=True)
    ani_lines = []
    for idx, (im, hx, hy) in enumerate(frames_and_hotspots):
        fname = f"{stem}-{idx:03d}.png"
        im.save(out_dir / fname, "PNG")
        ani_lines.append(f"{fname} {transparent_flag} -1 {hx} {hy}")
    (out_dir / f"{stem}.ani").write_text("\n".join(ani_lines) + "\n", encoding="utf-8")
    return ani_lines


def render_16_rotations(master_hi: Image.Image, target_w: int, target_h: int, alpha_thresh: int = 105):
    mw, mh = master_hi.size
    scale = min(target_w / mw, target_h / mh)
    results = []
    for i in range(16):
        angle_deg = -i * 22.5
        rot = master_hi.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
        nw = max(3, int(round(rot.width * scale)))
        nh = max(3, int(round(rot.height * scale)))
        down = rot.resize((nw, nh), Image.Resampling.LANCZOS)
        down = crisp_alpha(down, threshold=alpha_thresh)
        cropped, hx, hy = trim_with_hotspot(down, nw / 2.0, nh / 2.0, pad=1)
        results.append((cropped, hx, hy))
    return results


def make_icon_pair(master_hi: Image.Image, size: int):
    """Two-frame icon pair (frame 0 = full color, frame 1 = bright highlight)."""
    im0 = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    mw, mh = master_hi.size
    sc = min((size - 2) / mw, (size - 2) / mh)
    nw, nh = max(2, int(round(mw * sc))), max(2, int(round(mh * sc)))
    resized = crisp_alpha(master_hi.resize((nw, nh), Image.Resampling.LANCZOS), threshold=95)
    im0.paste(resized, ((size - nw) // 2, (size - nh) // 2), resized)

    im1 = im0.copy()
    px = im1.load()
    for y in range(size):
        for x in range(size):
            r, g, b, a = px[x, y]
            if a > 0:
                px[x, y] = (min(255, r + 45), min(255, g + 45), min(255, b + 45), 255)
    return [(im0, size // 2, size // 2), (im1, size // 2, size // 2)]


def draw_pixel(img, x, y, color, alpha=1.0):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        if alpha >= 1.0:
            img.putpixel((x, y), color)
        else:
            img.putpixel((x, y), blend_px(img.getpixel((x, y)), color, alpha))


def add_glow_rect(img, box, color, strength):
    px = img.load()
    w, h = img.size
    x0, y0, x1, y1 = box
    cx = (x0 + x1 - 1) / 2.0
    cy = (y0 + y1 - 1) / 2.0
    rx = max(1.0, (x1 - x0) / 2.0)
    ry = max(1.0, (y1 - y0) / 2.0)
    for y in range(max(0, y0), min(h, y1)):
        for x in range(max(0, x0), min(w, x1)):
            d = (((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2) ** 0.5
            if d < 1.25:
                a = max(0.0, 1.0 - d / 1.25) * strength
                b = px[x, y]
                px[x, y] = (clamp(b[0] + color[0] * a), clamp(b[1] + color[1] * a), clamp(b[2] + color[2] * a))


def draw_bar_gauge(img, x, y_bottom, width, height, level, bg, fg_low, fg_high, active_glow=None):
    draw = ImageDraw.Draw(img)
    y_top = y_bottom - height + 1
    draw.rectangle([x - 1, y_top - 1, x + width, y_bottom + 1], outline=(24, 28, 36), fill=bg)
    filled = int(round(height * level))
    for i in range(filled):
        yy = y_bottom - i
        t = i / max(1, height - 1)
        col = (
            clamp(fg_low[0] * (1 - t) + fg_high[0] * t),
            clamp(fg_low[1] * (1 - t) + fg_high[1] * t),
            clamp(fg_low[2] * (1 - t) + fg_high[2] * t),
        )
        for dx in range(width):
            draw_pixel(img, x + dx, yy, col)
    if active_glow and level > 0.3:
        add_glow_rect(img, (x - 2, y_top - 2, x + width + 3, y_bottom + 3), active_glow, 0.35 * level)


def save_captain_ani(out_dir: Path, stem: str, base_im: Image.Image, zone_frames: dict):
    """Write 15-frame 55x30 non-overlapping 4-zone captain .ani."""
    out_dir.mkdir(parents=True, exist_ok=True)
    ani_lines = []
    # Frame 000: full 55x30 resting portrait
    base_im.convert("RGB").save(out_dir / f"{stem}-000.png", "PNG")
    ani_lines.append(f"{stem}-000.png -1 1 0 0")

    order = [
        (ZONE_TURN, zone_frames["turn"]),       # 001..005
        (ZONE_THRUST, zone_frames["thrust"]),   # 006..008
        (ZONE_WEAPON, zone_frames["weapon"]),   # 009..011
        (ZONE_SPECIAL, zone_frames["special"]), # 012..014
    ]
    idx = 1
    for (zx, zy, zw, zh), imgs in order:
        for im in imgs:
            sub = im.convert("RGB").crop((zx, zy, zx + zw, zy + zh))
            fname = f"{stem}-{idx:03d}.png"
            sub.save(out_dir / fname, "PNG")
            ani_lines.append(f"{fname} -1 1 {-zx} {-zy}")
            idx += 1
    (out_dir / f"{stem}.ani").write_text("\n".join(ani_lines) + "\n", encoding="utf-8")


# ==============================================================================
# 1. PRECURSOR FLAGSHIP *VANGUARD*
# ==============================================================================
def draw_vanguard_master(red_variant: bool = False) -> Image.Image:
    """4x supersampled Precursor Flagship Vanguard (128x200 pointing North).
    Sleek golden Precursor armor + swept twin bow prongs + glowing cyan Pale Door
    harmonic spine (or burnished crimson-gold for the red variant).
    """
    w, h = 128, 200
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = w // 2

    if not red_variant:
        hull_dark = (128, 92, 34, 255)
        hull_mid = (196, 152, 68, 255)
        hull_hi = (242, 212, 130, 255)
        core_glow = (98, 240, 228, 255)
        core_mid = (36, 172, 178, 255)
        trim = (82, 58, 24, 255)
    else:
        hull_dark = (132, 46, 36, 255)
        hull_mid = (204, 84, 58, 255)
        hull_hi = (248, 176, 108, 255)
        core_glow = (255, 224, 112, 255)
        core_mid = (224, 132, 42, 255)
        trim = (78, 26, 22, 255)

    # Outer swept catamaran/wing nacelles (left & right)
    for sign in (-1, 1):
        wing = [
            (cx + sign * 18, 42),
            (cx + sign * 44, 82),
            (cx + sign * 54, 138),
            (cx + sign * 46, 176),
            (cx + sign * 34, 168),
            (cx + sign * 30, 128),
            (cx + sign * 16, 98),
        ]
        d.polygon(wing, fill=hull_dark, outline=trim)
        wing_in = [
            (cx + sign * 20, 56),
            (cx + sign * 40, 88),
            (cx + sign * 47, 138),
            (cx + sign * 42, 165),
            (cx + sign * 35, 134),
            (cx + sign * 22, 92),
        ]
        d.polygon(wing_in, fill=hull_mid)
        # Forward twin bow mandibles
        prong = [
            (cx + sign * 14, 16),
            (cx + sign * 28, 44),
            (cx + sign * 24, 80),
            (cx + sign * 12, 76),
            (cx + sign * 10, 38),
        ]
        d.polygon(prong, fill=hull_mid, outline=trim)
        d.line([(cx + sign * 15, 22), (cx + sign * 23, 48)], fill=hull_hi, width=3)
        # Wing harmonic strip
        d.line([(cx + sign * 36, 94), (cx + sign * 43, 152)], fill=core_mid, width=4)
        d.line([(cx + sign * 36, 98), (cx + sign * 42, 146)], fill=core_glow, width=2)
        # Twin fusion thruster bells at stern
        d.rectangle([cx + sign * 36 - 6, 168, cx + sign * 36 + 6, 184], fill=(64, 72, 84, 255), outline=trim)
        d.ellipse([cx + sign * 36 - 5, 178, cx + sign * 36 + 5, 192], fill=core_glow)

    # Central Precursor spine & nose lance
    spine = [
        (cx, 6),
        (cx + 16, 44),
        (cx + 22, 118),
        (cx + 18, 178),
        (cx, 188),
        (cx - 18, 178),
        (cx - 22, 118),
        (cx - 16, 44),
    ]
    d.polygon(spine, fill=hull_mid, outline=trim)

    # Raised inner ridge
    ridge = [
        (cx, 14),
        (cx + 11, 50),
        (cx + 13, 154),
        (cx, 172),
        (cx - 13, 154),
        (cx - 11, 50),
    ]
    d.polygon(ridge, fill=hull_hi)

    # Glowing Pale Door Harmonic Spine Channel
    d.polygon([(cx, 28), (cx + 6, 62), (cx + 7, 140), (cx, 156), (cx - 7, 140), (cx - 6, 62)], fill=core_mid)
    d.polygon([(cx, 38), (cx + 3, 66), (cx + 4, 134), (cx, 146), (cx - 4, 134), (cx - 3, 66)], fill=core_glow)

    # Command Bridge Dome
    d.ellipse([cx - 12, 92, cx + 12, 124], fill=hull_dark, outline=hull_hi, width=2)
    d.ellipse([cx - 7, 98, cx + 7, 116], fill=core_glow)
    d.ellipse([cx - 4, 100, cx + 4, 108], fill=(245, 255, 255, 255))

    # Main central engine glow
    d.ellipse([cx - 10, 176, cx + 10, 196], fill=core_mid)
    d.ellipse([cx - 6, 180, cx + 6, 192], fill=core_glow)
    return im


def build_vanguard_flagship():
    out_dir = ADDON_SHIPS / "flagship"
    master = draw_vanguard_master(red_variant=False)
    master_red = draw_vanguard_master(red_variant=True)

    # Combat sprites (normal + red)
    for label, m, target_dir in [("normal", master, out_dir), ("red", master_red, out_dir / "red")]:
        save_ani_frames(target_dir, "flagship-big", render_16_rotations(m, 34, 52, alpha_thresh=100))
        save_ani_frames(target_dir, "flagship-med", render_16_rotations(m, 18, 28, alpha_thresh=100))
        save_ani_frames(target_dir, "flagship-sml", render_16_rotations(m, 9, 15, alpha_thresh=90))
        # Icon (32x47)
        ic = Image.new("RGBA", (32, 47), (0, 0, 0, 0))
        mw, mh = m.size
        sc = min(30 / mw, 45 / mh)
        nw, nh = int(round(mw * sc)), int(round(mh * sc))
        res = crisp_alpha(m.resize((nw, nh), Image.Resampling.LANCZOS), threshold=95)
        ic.paste(res, ((32 - nw) // 2, (47 - nh) // 2), res)
        save_ani_frames(target_dir, "flagship-icons", [(ic, 16, 23)])

    # HyperSpace flagship (34 frames: 0..15 = 16 headings, 16..33 = Pale Door rift warp-shrink!)
    hs_frames = render_16_rotations(master, 34, 52, alpha_thresh=100)
    for step in range(18):
        frac = (step + 1) / 18.0
        angle_deg = -(step * 28.0)
        rot = master.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
        scale_val = max(0.04, (1.0 - frac * 0.94))
        nw = max(1, int(round(rot.width * (52 / 200.0) * scale_val)))
        nh = max(1, int(round(rot.height * (52 / 200.0) * scale_val)))
        down = rot.resize((nw, nh), Image.Resampling.LANCZOS)
        # Tint progressively toward Arilou cyan Pale Door light as ship enters rift
        px = down.load()
        for y in range(nh):
            for x in range(nw):
                r, g, b, a = px[x, y]
                if a >= 80:
                    mix = min(0.85, frac * 0.9)
                    px[x, y] = (
                        clamp(r * (1 - mix) + 120 * mix),
                        clamp(g * (1 - mix) + 245 * mix),
                        clamp(b * (1 - mix) + 235 * mix),
                        255,
                    )
                else:
                    px[x, y] = (0, 0, 0, 0)
        hs_frames.append((down, nw // 2, nh // 2))
    save_ani_frames(out_dir, "hyperspace", hs_frames)

    # Solar System / StarMap nav flagship (base/nav/flagship.ani & flagship-red/flagship.ani)
    save_ani_frames(ADDON_BASE / "nav", "flagship", render_16_rotations(master, 9, 15, alpha_thresh=90))
    save_ani_frames(ADDON_BASE / "nav" / "flagship-red", "flagship", render_16_rotations(master_red, 9, 15, alpha_thresh=90))

    # Vanguard Bridge Captain (55x30, 15 frames, 4 non-overlapping zones)
    def render_vanguard_cap(turn=0, thrust=0, weapon=0, special=0):
        im = Image.new("RGB", (CAP_W, CAP_H), (7, 14, 22))
        d = ImageDraw.Draw(im)
        # Starfield bridge viewport
        for sx, sy, col in [(18, 2, (110, 220, 215)), (24, 5, (230, 195, 110)), (32, 3, (170, 235, 240)), (37, 6, (120, 180, 200))]:
            draw_pixel(im, sx, sy, col)
        # Golden Precursor bridge frame
        d.rectangle([0, 0, 54, 29], outline=(168, 128, 54))
        d.line([(15, 0), (15, 29)], fill=(54, 78, 92))
        d.line([(39, 0), (39, 29)], fill=(54, 78, 92))
        # Captain head & visor in Turn zone (15..39, 0..17)
        hx = 27 + turn * 2
        # Shoulders / gold-trimmed collar
        d.polygon([(hx - 8, 17), (hx - 5, 12), (hx + 5, 12), (hx + 8, 17)], fill=(28, 58, 76), outline=(212, 168, 78))
        # Helmet / head
        d.ellipse([hx - 5, 3, hx + 5, 13], fill=(208, 166, 128), outline=(112, 78, 52))
        # Dark hair / commander crest
        d.pieslice([hx - 5, 2, hx + 5, 9], 180, 360, fill=(38, 32, 42))
        # Cyan holographic tactical visor
        d.rectangle([hx - 4, 6, hx + 4, 8], fill=(98, 242, 230))
        draw_pixel(im, hx + turn, 7, (240, 255, 255))

        # Left Thrust zone (0..14, 0..29): Fusion thruster gauge + amber throttle
        draw_bar_gauge(im, 4, 25, 4, 18, 0.25 + thrust * 0.37, (12, 20, 28), (40, 180, 185), (140, 255, 245),
                       active_glow=(80, 230, 220) if thrust > 0 else None)
        ly = 23 - thrust * 5
        d.line([(11, 8), (11, 24)], fill=(26, 36, 46))
        d.rectangle([9, ly - 1, 13, ly + 1], fill=(235, 182, 74))

        # Right Weapon zone (40..54, 0..29): Precursor blaster capacitor & trigger
        draw_bar_gauge(im, 47, 25, 4, 18, 0.2 + weapon * 0.4, (18, 14, 22), (210, 120, 42), (255, 238, 130),
                       active_glow=(255, 196, 84) if weapon > 0 else None)
        wy = 23 - weapon * 5
        d.line([(43, 8), (43, 24)], fill=(36, 28, 32))
        d.rectangle([41, wy - 1, 45, wy + 1], fill=(255, 120, 72))

        # Bottom-center Special zone (15..39, 18..29): Pale Door Harmonic Core console
        d.rectangle([16, 19, 38, 28], fill=(12, 24, 34), outline=(72, 138, 148))
        orb_col = [(48, 130, 140), (98, 228, 220), (220, 255, 248)][special]
        d.ellipse([23, 20, 31, 27], fill=orb_col, outline=(230, 186, 88))
        if special > 0:
            add_glow_rect(im, (17, 19, 37, 28), (98, 240, 230), 0.35 * special)
        return im

    base_cap = render_vanguard_cap(0, 0, 0, 0)
    zones = {
        "turn": [render_vanguard_cap(t, 0, 0, 0) for t in (2, 1, 0, -1, -2)],
        "thrust": [render_vanguard_cap(0, t, 0, 0) for t in (0, 1, 2)],
        "weapon": [render_vanguard_cap(0, 0, w, 0) for w in (0, 1, 2)],
        "special": [render_vanguard_cap(0, 0, 0, s) for s in (0, 1, 2)],
    }
    save_captain_ani(out_dir, "flagship-cap", base_cap, zones)
    print("  [OK] Reworked Precursor Flagship Vanguard (combat, red, 34-frame hyperspace, nav, icons, 15-frame captain)")


# ==============================================================================
# 2. STATIC CULTIST *BROADCASTER* (base/ships/umgah)
# ==============================================================================
def draw_static_cultist_master() -> Image.Image:
    """4x supersampled Static Cultist Broadcaster (104x116 pointing North).
    Antenna-crowned crimson/copper broadcast dish hull with glowing amber static emitter.
    """
    w, h = 104, 116
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = w // 2, h // 2 + 6

    crimson_dark = (108, 26, 48, 255)
    crimson_mid = (176, 46, 76, 255)
    crimson_hi = (232, 92, 118, 255)
    copper = (196, 132, 62, 255)
    amber = (255, 206, 86, 255)
    cyan = (104, 242, 236, 255)

    # Three swept broadcast antenna spikes at bow & flanks
    d.polygon([(cx, 4), (cx + 5, 34), (cx - 5, 34)], fill=copper)
    d.ellipse([cx - 5, 2, cx + 5, 12], fill=amber)
    for sign in (-1, 1):
        d.line([(cx + sign * 26, 46), (cx + sign * 46, 18)], fill=copper, width=4)
        d.ellipse([cx + sign * 46 - 4, 14, cx + sign * 46 + 4, 22], fill=cyan)
        # Rear stabilizer fins
        d.polygon([
            (cx + sign * 20, 74),
            (cx + sign * 44, 98),
            (cx + sign * 34, 108),
            (cx + sign * 14, 92),
        ], fill=crimson_dark, outline=copper)

    # Dish hull body
    d.ellipse([cx - 34, cy - 30, cx + 34, cy + 32], fill=crimson_dark, outline=copper, width=3)
    d.ellipse([cx - 26, cy - 22, cx + 26, cy + 24], fill=crimson_mid)
    d.arc([cx - 24, cy - 20, cx + 24, cy + 22], 200, 340, fill=crimson_hi, width=3)

    # Glowing parabolic static dish & pulsing core
    d.ellipse([cx - 14, cy - 12, cx + 14, cy + 14], fill=(42, 18, 36, 255), outline=amber, width=3)
    d.ellipse([cx - 7, cy - 5, cx + 7, cy + 7], fill=amber)
    d.ellipse([cx - 3, cy - 2, cx + 3, cy + 4], fill=(255, 250, 210, 255))

    # Rear phase-blink thruster
    d.rectangle([cx - 10, 96, cx + 10, 108], fill=copper)
    d.ellipse([cx - 7, 102, cx + 7, 114], fill=cyan)
    return im


def build_static_cultist_ship():
    out_dir = ADDON_SHIPS / "umgah"
    master = draw_static_cultist_master()

    big = render_16_rotations(master, 24, 26, alpha_thresh=100)
    med = render_16_rotations(master, 13, 14, alpha_thresh=95)
    sml = render_16_rotations(master, 7, 8, alpha_thresh=85)
    save_ani_frames(out_dir, "drone-big", big)
    save_ani_frames(out_dir, "drone-med", med)
    save_ani_frames(out_dir, "drone-sml", sml)

    # Icons (2 frames) & Melee icons (18 frames: 2 icons + 16 med frames)
    icons = make_icon_pair(master, 16)
    save_ani_frames(out_dir, "drone-icons", icons)

    melee_pair = make_icon_pair(master, 24)
    melee_lines = []
    for idx, (im, hx, hy) in enumerate(melee_pair):
        fname = f"drone-meleeicons-{idx:03d}.png"
        im.save(out_dir / fname, "PNG")
        melee_lines.append(f"{fname} -2 -1 {hx} {hy}")
    for idx, (_im, hx, hy) in enumerate(med):
        melee_lines.append(f"drone-med-{idx:03d}.png -2 -1 {hx} {hy}")
    (out_dir / "drone-meleeicons.ani").write_text("\n".join(melee_lines) + "\n", encoding="utf-8")

    # Static Wave Cone (48 frames = 3 anim phases x 16 angles)
    for stem, scale in [("cone-big", 1.0), ("cone-med", 0.52), ("cone-sml", 0.25)]:
        frames = []
        mw, mh = 152, 192
        pivot_x, pivot_y = mw // 2, mh - 18  # Nose anchor at bottom of north-facing cone
        for phase in range(3):
            cone_hi = Image.new("RGBA", (mw, mh), (0, 0, 0, 0))
            cd = ImageDraw.Draw(cone_hi)
            # Jagged static-wave arcs expanding north from pivot
            for ring in range(4):
                r = 28 + ring * 34 + phase * 10
                half_w = int(r * 0.44)
                y_top = pivot_y - r
                pts = []
                segs = 9
                for s in range(segs + 1):
                    t = -1.0 + 2.0 * s / segs
                    px = pivot_x + t * half_w
                    jitter = ((s + phase + ring) % 2 * 2 - 1) * (5 + ring * 1.5)
                    py = y_top + abs(t) * 14 + jitter
                    pts.append((px, py))
                col = (255, 206, 86, 255) if (ring + phase) % 2 == 0 else (98, 242, 236, 255)
                cd.line(pts, fill=col, width=7 if ring < 2 else 5)
            # Cone beam edges
            cd.line([(pivot_x, pivot_y), (pivot_x - 56, 26)], fill=(232, 92, 118, 220), width=4)
            cd.line([(pivot_x, pivot_y), (pivot_x + 56, 26)], fill=(232, 92, 118, 220), width=4)

            for ang_i in range(16):
                angle_deg = -ang_i * 22.5
                rad = math.radians(ang_i * 22.5)
                # Rotate around center, then compute transformed pivot hotspot
                rot = cone_hi.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
                nw = max(4, int(round(rot.width * (42 / 152.0) * scale)))
                nh = max(4, int(round(rot.height * (42 / 152.0) * scale)))
                down = crisp_alpha(rot.resize((nw, nh), Image.Resampling.LANCZOS), threshold=95)
                # Pivot offset from center of cone_hi: (0, pivot_y - mh/2)
                dy0 = pivot_y - mh / 2.0
                # Clockwise rotation by rad
                rx = -dy0 * math.sin(rad)
                ry = dy0 * math.cos(rad)
                hx = int(round(nw / 2.0 + rx * (42 / 152.0) * scale))
                hy = int(round(nh / 2.0 + ry * (42 / 152.0) * scale))
                # Pull hotspot slightly forward of ship nose (~11px at big scale)
                hx -= int(round(math.sin(rad) * 10.0 * scale))
                hy += int(round(math.cos(rad) * 10.0 * scale))
                frames.append((down, hx, hy))
        save_ani_frames(out_dir, stem, frames)

    # Spritz (6 frames — phase-blink static crackle)
    spritz_frames = []
    for step in range(6):
        sz = 44
        hi = sz * 4
        sp = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sp)
        c = hi // 2
        frac = step / 5.0
        for k in range(10):
            ang = k * (2 * math.pi / 10.0) + step * 0.3
            r0 = int(hi * (0.08 + frac * 0.25))
            r1 = int(hi * (0.28 + frac * 0.20))
            col = (255, 206, 86, 255) if k % 2 == 0 else (98, 242, 236, 255)
            sd.line([(c + math.cos(ang) * r0, c + math.sin(ang) * r0),
                     (c + math.cos(ang) * r1, c + math.sin(ang) * r1)], fill=col, width=5)
        out = crisp_alpha(sp.resize((sz, sz), Image.Resampling.LANCZOS), threshold=90)
        spritz_frames.append((out, sz // 2, sz // 2))
    save_ani_frames(out_dir, "spritz", spritz_frames)

    # Static Cultist Captain (55x30 derived from public/img/static-cultist.jpg)
    src_cap = Image.open(IMG_DIR / "static-cultist.jpg").convert("RGB")
    portrait = src_cap.resize((CAP_W, CAP_H), Image.Resampling.LANCZOS)
    portrait = ImageEnhance.Contrast(portrait).enhance(1.18)

    def render_cultist_cap(turn=0, thrust=0, weapon=0, special=0):
        im = portrait.copy()
        d = ImageDraw.Draw(im)
        # Shift head subtly in turn zone
        if turn != 0:
            crop = portrait.crop((15, 0, 40, 18))
            im.paste((18, 10, 22), (15, 0, 40, 18))
            im.paste(crop, (15 + turn, 0))
        # Left thrust static dial
        draw_bar_gauge(im, 3, 26, 4, 18, 0.2 + thrust * 0.4, (20, 10, 20), (190, 52, 82), (255, 206, 86),
                       active_glow=(255, 180, 72) if thrust > 0 else None)
        # Right weapon static cone meter
        draw_bar_gauge(im, 47, 26, 4, 18, 0.2 + weapon * 0.4, (14, 18, 28), (60, 210, 220), (255, 238, 130),
                       active_glow=(98, 242, 236) if weapon > 0 else None)
        # Bottom-center phase-blink relay coil
        d.rectangle([17, 20, 37, 28], fill=(24, 12, 24), outline=(196, 132, 62))
        col = [(110, 50, 70), (255, 196, 78), (110, 245, 240)][special]
        d.ellipse([24, 21, 30, 27], fill=col)
        if special > 0:
            add_glow_rect(im, (17, 19, 37, 28), col, 0.4 * special)
        return im

    save_captain_ani(
        out_dir,
        "drone-cap",
        render_cultist_cap(0, 0, 0, 0),
        {
            "turn": [render_cultist_cap(t, 0, 0, 0) for t in (2, 1, 0, -1, -2)],
            "thrust": [render_cultist_cap(0, t, 0, 0) for t in (0, 1, 2)],
            "weapon": [render_cultist_cap(0, 0, w, 0) for w in (0, 1, 2)],
            "special": [render_cultist_cap(0, 0, 0, s) for s in (0, 1, 2)],
        },
    )
    print("  [OK] Reworked Static Cultist Broadcaster (umgah: hull, 48-frame static cone, spritz, icons, 15-frame captain)")


# ==============================================================================
# 3. CORRUPTED RELAY DRONE (base/ships/slylandro)
# ==============================================================================
def draw_relay_drone_master() -> Image.Image:
    """4x supersampled Corrupted Relay Drone (136x148 pointing North).
    Hexagonal Precursor brass-and-obsidian survey beacon with fractured glowing optic core.
    """
    w, h = 136, 148
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = w // 2, h // 2

    obs_dark = (28, 36, 48, 255)
    obs_mid = (52, 68, 86, 255)
    brass = (198, 154, 72, 255)
    brass_hi = (242, 206, 122, 255)
    cyan = (98, 240, 232, 255)
    amber = (255, 174, 64, 255)

    # 6 radial capacitor pylons
    for k in range(6):
        ang = -math.pi / 2 + k * (math.pi / 3.0)
        x1 = cx + math.cos(ang) * 60
        y1 = cy + math.sin(ang) * 60
        x0 = cx + math.cos(ang) * 34
        y0 = cy + math.sin(ang) * 34
        d.line([(x0, y0), (x1, y1)], fill=brass, width=7)
        d.ellipse([x1 - 7, y1 - 7, x1 + 7, y1 + 7], fill=cyan if k % 2 == 0 else amber, outline=brass_hi, width=2)

    # Outer hexagon carapace
    hex_out = [(cx + math.cos(-math.pi / 2 + k * math.pi / 3.0) * 44,
                cy + math.sin(-math.pi / 2 + k * math.pi / 3.0) * 44) for k in range(6)]
    d.polygon(hex_out, fill=obs_dark, outline=brass, width=4)

    hex_in = [(cx + math.cos(-math.pi / 2 + k * math.pi / 3.0) * 31,
               cy + math.sin(-math.pi / 2 + k * math.pi / 3.0) * 31) for k in range(6)]
    d.polygon(hex_in, fill=obs_mid, outline=brass_hi, width=2)

    # Forward sensor needle (North indicator)
    d.polygon([(cx, 4), (cx + 8, 32), (cx - 8, 32)], fill=brass_hi, outline=obs_dark)
    d.ellipse([cx - 4, 6, cx + 4, 14], fill=cyan)

    # Glowing fractured Precursor optic eye
    d.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], fill=(16, 28, 38, 255), outline=cyan, width=3)
    d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=amber)
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(255, 250, 215, 255))
    # Glitch crack line across core
    d.line([(cx - 14, cy - 6), (cx - 2, cy + 2), (cx + 12, cy - 10)], fill=cyan, width=2)
    return im


def build_relay_drone_ship():
    out_dir = ADDON_SHIPS / "slylandro"
    master = draw_relay_drone_master()

    save_ani_frames(out_dir, "probe-big", render_16_rotations(master, 34, 38, alpha_thresh=100))
    save_ani_frames(out_dir, "probe-med", render_16_rotations(master, 18, 20, alpha_thresh=95))
    save_ani_frames(out_dir, "probe-sml", render_16_rotations(master, 10, 11, alpha_thresh=85))

    save_ani_frames(out_dir, "probe-icons", make_icon_pair(master, 16))
    save_ani_frames(out_dir, "probe-meleeicons", make_icon_pair(master, 32))

    # Relay Drone Captain (55x30 derived from public/img/relay-drone.jpg)
    src_cap = Image.open(IMG_DIR / "relay-drone.jpg").convert("RGB")
    portrait = src_cap.resize((CAP_W, CAP_H), Image.Resampling.LANCZOS)
    portrait = ImageEnhance.Contrast(portrait).enhance(1.18)

    def render_probe_cap(turn=0, thrust=0, weapon=0, special=0):
        im = portrait.copy()
        d = ImageDraw.Draw(im)
        if turn != 0:
            crop = portrait.crop((15, 0, 40, 18))
            im.paste((10, 16, 24), (15, 0, 40, 18))
            im.paste(crop, (15 + turn, 0))
        # Left gyro thruster ring gauge
        draw_bar_gauge(im, 3, 26, 4, 18, 0.25 + thrust * 0.37, (10, 18, 26), (48, 178, 192), (120, 250, 240),
                       active_glow=(98, 240, 232) if thrust > 0 else None)
        # Right lightning arc charge bar
        draw_bar_gauge(im, 47, 26, 4, 18, 0.2 + weapon * 0.4, (22, 16, 10), (210, 130, 42), (255, 244, 140),
                       active_glow=(255, 184, 72) if weapon > 0 else None)
        # Bottom-center black-box telemetry status strip
        d.rectangle([17, 20, 37, 28], fill=(10, 18, 26), outline=(198, 154, 72))
        col = [(72, 130, 140), (255, 174, 64), (110, 250, 245)][special]
        d.rectangle([20, 22, 34, 26], fill=col)
        if special > 0:
            add_glow_rect(im, (17, 19, 37, 28), col, 0.38 * special)
        return im

    save_captain_ani(
        out_dir,
        "probe-cap",
        render_probe_cap(0, 0, 0, 0),
        {
            "turn": [render_probe_cap(t, 0, 0, 0) for t in (2, 1, 0, -1, -2)],
            "thrust": [render_probe_cap(0, t, 0, 0) for t in (0, 1, 2)],
            "weapon": [render_probe_cap(0, 0, w, 0) for w in (0, 1, 2)],
            "special": [render_probe_cap(0, 0, 0, s) for s in (0, 1, 2)],
        },
    )
    print("  [OK] Reworked Corrupted Relay Drone (slylandro: hexagonal beacon, icons, 15-frame captain)")


if __name__ == "__main__":
    print("Generating Wave 3 ship sprites & captains (Vanguard, Static Cultist, Relay Drone)...")
    build_vanguard_flagship()
    build_static_cultist_ship()
    build_relay_drone_ship()
