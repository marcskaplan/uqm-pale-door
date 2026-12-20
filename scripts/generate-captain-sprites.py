#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate custom 15-frame 55x30 combat captain animations for all 10 reworked
Pale Drift ships in UQM: Beyond the Pale Door.

UQM captain window layout (engine/src/uqm/status.c):
  - Frame 000: 55x30 resting cockpit portrait (drawn once at combat start)
  - Frames 001..005: Turn zone (001=full right, 002=half right, 003=neutral,
                                004=half left, 005=full left)
  - Frames 006..008: Thrust zone (006=idle, 007=half, 008=full)
  - Frames 009..011: Weapon zone (009=idle, 010=half, 011=full)
  - Frames 012..014: Special zone (012=idle, 013=half, 014=full)

All four animated zones partition the 55x30 window with zero overlap:
  - Thrust:  ( 0,  0, 15, 30)  hotspot (  0,   0)
  - Turn:    (15,  0, 25, 18)  hotspot (-15,   0)
  - Special: (15, 18, 25, 12)  hotspot (-15, -18)
  - Weapon:  (40,  0, 15, 30)  hotspot (-40,   0)

Because each sub-frame is an opaque RGB rectangle covering its exact zone,
turning, thrusting, firing, and activating specials can all animate
simultaneously and cleanly restore to neutral without artifacts.
"""

import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
IMG_DIR = ROOT / "public" / "img"
ADDON_SHIPS = ROOT / "addon-src" / "pale-door" / "base" / "ships"

CAP_W, CAP_H = 55, 30

# Exact non-overlapping zone rectangles (x, y, w, h)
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


def add_glow_rect(img, box, color, strength):
    """Soft additive/blended glow over a box (x0, y0, x1, y1)."""
    px = img.load()
    w, h = img.size
    x0, y0, x1, y1 = box
    cx = (x0 + x1 - 1) / 2.0
    cy = (y0 + y1 - 1) / 2.0
    rx = max(1.0, (x1 - x0) / 2.0)
    ry = max(1.0, (y1 - y0) / 2.0)
    for y in range(max(0, y0), min(h, y1)):
        for x in range(max(0, x0), min(w, x1)):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d = (dx * dx + dy * dy) ** 0.5
            if d < 1.25:
                a = max(0.0, 1.0 - d / 1.25) * strength
                b = px[x, y]
                px[x, y] = (
                    clamp(b[0] + color[0] * a),
                    clamp(b[1] + color[1] * a),
                    clamp(b[2] + color[2] * a),
                )


def tint_region(img, box, color, alpha):
    px = img.load()
    w, h = img.size
    x0, y0, x1, y1 = box
    for y in range(max(0, y0), min(h, y1)):
        for x in range(max(0, x0), min(w, x1)):
            px[x, y] = blend_px(px[x, y], color, alpha)


def draw_pixel(img, x, y, color, alpha=1.0):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        if alpha >= 1.0:
            img.putpixel((x, y), color)
        else:
            img.putpixel((x, y), blend_px(img.getpixel((x, y)), color, alpha))


def draw_bar_gauge(img, x, y_bottom, width, height, level, bg, fg_low, fg_high, active_glow=None):
    """Draw a crisp retro vertical instrument gauge."""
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


def draw_lever(img, x_base, y_base, level, handle_col, shaft_col=(150, 160, 175)):
    """Draw a cockpit throttle/fire lever moving upward with level in [0, 1]."""
    # Slot track
    for yy in range(y_base - 9, y_base + 2):
        draw_pixel(img, x_base, yy, (18, 20, 26))
        draw_pixel(img, x_base + 1, yy, (36, 40, 50))
    knob_y = y_base - int(round(level * 8))
    # Shaft from bottom to knob
    for yy in range(knob_y, y_base + 1):
        draw_pixel(img, x_base, yy, shaft_col)
    # Handle T-bar
    for dx in (-2, -1, 0, 1, 2):
        draw_pixel(img, x_base + dx, knob_y, handle_col)
        draw_pixel(img, x_base + dx, knob_y - 1, blend_px(handle_col, (255, 255, 255), 0.35))


def render_portrait_crop(src_img, cx=0.5, cy=0.48, zoom=0.86, pan_px=0.0):
    """Crop src_img (360x200) to 55:30 aspect ratio around (cx, cy), shifting
    horizontally by pan_px (in 55x30 output pixels) before Lanczos downscale."""
    sw, sh = src_img.size
    target_aspect = CAP_W / CAP_H
    crop_h = sh * zoom
    crop_w = crop_h * target_aspect
    if crop_w > sw:
        crop_w = sw
        crop_h = crop_w / target_aspect

    # Convert output-space pan into source pixels
    src_pan = pan_px * (crop_w / CAP_W)
    center_x = sw * cx - src_pan
    center_y = sh * cy

    x0 = center_x - crop_w / 2.0
    y0 = center_y - crop_h / 2.0
    # Clamp smoothly inside source bounds
    x0 = max(0.0, min(sw - crop_w, x0))
    y0 = max(0.0, min(sh - crop_h, y0))

    cropped = src_img.crop((x0, y0, x0 + crop_w, y0 + crop_h))
    out = cropped.resize((CAP_W, CAP_H), Image.Resampling.LANCZOS)
    # Crisp retro contrast & micro-sharpening so 55x30 reads vividly on UQM HUD
    out = ImageEnhance.Contrast(out).enhance(1.16)
    out = ImageEnhance.Color(out).enhance(1.14)
    out = out.filter(ImageFilter.UnsharpMask(radius=0.8, percent=110, threshold=2))
    return out


# ---------------------------------------------------------------------------
# Per-species configuration & bespoke cockpit animation drawers
# ---------------------------------------------------------------------------

SPECIES_SPECS = [
    {
        "ship_dir": "kohrah",
        "prefix": "marauder",
        "img": "stillness.jpg",
        "label": "Stillness Void-Shard",
        "cx": 0.50, "cy": 0.45, "zoom": 0.86,
        "turn_col": (175, 240, 255),
        "thrust_lo": (40, 175, 210), "thrust_hi": (210, 255, 255),
        "weapon_col": (210, 110, 255), "weapon_hi": (255, 235, 255),
        "special_col": (255, 70, 110), "special_hi": (190, 250, 255),
        "style": "stillness",
    },
    {
        "ship_dir": "urquan",
        "prefix": "dreadnought",
        "img": "penitent.jpg",
        "label": "Penitent Anchorite",
        "cx": 0.50, "cy": 0.44, "zoom": 0.84,
        "turn_col": (255, 195, 70),
        "thrust_lo": (210, 95, 25), "thrust_hi": (255, 225, 100),
        "weapon_col": (95, 245, 110), "weapon_hi": (235, 255, 185),
        "special_col": (245, 185, 50), "special_hi": (120, 255, 165),
        "style": "penitent",
    },
    {
        "ship_dir": "utwig",
        "prefix": "jugger",
        "img": "veshari.jpg",
        "label": "Veshari Resonator",
        "cx": 0.52, "cy": 0.45, "zoom": 0.86,
        "turn_col": (255, 225, 115),
        "thrust_lo": (55, 165, 255), "thrust_hi": (210, 245, 255),
        "weapon_col": (90, 230, 255), "weapon_hi": (255, 245, 180),
        "special_col": (255, 200, 65), "special_hi": (255, 252, 220),
        "style": "veshari",
    },
    {
        "ship_dir": "druuge",
        "prefix": "mauler",
        "img": "korrak.jpg",
        "label": "Korrak Dredger",
        "cx": 0.50, "cy": 0.46, "zoom": 0.86,
        "turn_col": (255, 185, 55),
        "thrust_lo": (210, 70, 20), "thrust_hi": (255, 215, 70),
        "weapon_col": (255, 95, 30), "weapon_hi": (255, 240, 155),
        "special_col": (255, 50, 20), "special_hi": (255, 235, 120),
        "style": "korrak",
    },
    {
        "ship_dir": "supox",
        "prefix": "blade",
        "img": "mycelid.jpg",
        "label": "Mycelid Spore-Pod",
        "cx": 0.51, "cy": 0.48, "zoom": 0.86,
        "turn_col": (255, 190, 95),
        "thrust_lo": (45, 200, 120), "thrust_hi": (180, 255, 145),
        "weapon_col": (165, 255, 65), "weapon_hi": (230, 255, 195),
        "special_col": (205, 85, 255), "special_hi": (125, 245, 255),
        "style": "mycelid",
    },
    {
        "ship_dir": "syreen",
        "prefix": "penetrator",
        "img": "androsynth.jpg",
        "label": "Androsynth Echo",
        "cx": 0.49, "cy": 0.47, "zoom": 0.86,
        "turn_col": (95, 240, 255),
        "thrust_lo": (35, 210, 115), "thrust_hi": (165, 255, 210),
        "weapon_col": (255, 80, 95), "weapon_hi": (255, 235, 200),
        "special_col": (110, 195, 255), "special_hi": (225, 165, 255),
        "style": "androsynth",
    },
    {
        "ship_dir": "chmmr",
        "prefix": "avatar",
        "img": "architect.jpg",
        "label": "Architect Conduit",
        "cx": 0.50, "cy": 0.50, "zoom": 0.88,
        "turn_col": (165, 248, 255),
        "thrust_lo": (55, 175, 255), "thrust_hi": (235, 255, 255),
        "weapon_col": (100, 240, 255), "weapon_hi": (255, 255, 255),
        "special_col": (80, 225, 255), "special_hi": (255, 240, 175),
        "style": "architect",
    },
    {
        "ship_dir": "orz",
        "prefix": "nemesis",
        "img": "orz.jpg",
        "label": "Orz Nemesis",
        "cx": 0.54, "cy": 0.48, "zoom": 0.86,
        "turn_col": (215, 165, 255),
        "thrust_lo": (95, 220, 235), "thrust_hi": (255, 175, 245),
        "weapon_col": (255, 90, 200), "weapon_hi": (255, 235, 150),
        "special_col": (175, 95, 255), "special_hi": (125, 255, 235),
        "style": "orz",
    },
    {
        "ship_dir": "spathi",
        "prefix": "eluder",
        "img": "clench.jpg",
        "label": "Scout Clench",
        "cx": 0.50, "cy": 0.48, "zoom": 0.86,
        "turn_col": (255, 230, 130),
        "thrust_lo": (140, 225, 45), "thrust_hi": (255, 250, 130),
        "weapon_col": (255, 105, 45), "weapon_hi": (255, 245, 170),
        "special_col": (255, 45, 45), "special_hi": (255, 225, 70),
        "style": "clench",
    },
    {
        "ship_dir": "melnorme",
        "prefix": "trader",
        "img": "krell.jpg",
        "label": "Trader Krell",
        "cx": 0.55, "cy": 0.46, "zoom": 0.86,
        "turn_col": (255, 235, 85),
        "thrust_lo": (45, 215, 150), "thrust_hi": (185, 255, 220),
        "weapon_col": (90, 255, 120), "weapon_hi": (255, 245, 130),
        "special_col": (140, 135, 255), "special_hi": (220, 245, 255),
        "style": "krell",
    },
]


def draw_cockpit_base_accents(img, spec):
    """Add crisp subtle idle cockpit indicators into the 55x30 resting frame so
    the animated controls feel organically anchored to the bridge."""
    style = spec["style"]
    # Subtle dark HUD bevel strip at very bottom corners of left & right panels
    # Left throttle idle (inside ZONE_THRUST x=0..14)
    if style in ("penitent", "korrak", "clench"):
        draw_bar_gauge(img, 2, 27, 2, 10, 0.15, (14, 16, 20), spec["thrust_lo"], spec["thrust_hi"])
        draw_lever(img, 8, 27, 0.0, (120, 110, 105))
    elif style in ("androsynth", "krell"):
        # Left tactical CRT / holo-map idle line
        draw_bar_gauge(img, 2, 27, 2, 10, 0.2, (10, 22, 18), spec["thrust_lo"], spec["thrust_hi"])
    elif style in ("stillness", "architect", "veshari"):
        # Minimalist crystalline/geometric chevron nodes on left edge
        for yy in (24, 21, 18):
            draw_pixel(img, 3, yy, (55, 75, 95))
            draw_pixel(img, 4, yy, (35, 50, 68))
    elif style in ("mycelid", "orz"):
        # Organic bioluminescent / bubble nodes on left
        for (px, py) in ((3, 25), (6, 22), (4, 18)):
            draw_pixel(img, px, py, blend_px(spec["thrust_lo"], (20, 25, 35), 0.65))

    # Right weapon indicator idle (inside ZONE_WEAPON x=40..54)
    if style in ("penitent", "korrak", "clench", "androsynth", "krell"):
        draw_bar_gauge(img, 51, 27, 2, 10, 0.15, (18, 14, 16), spec["weapon_col"], spec["weapon_hi"])
    elif style in ("stillness", "architect", "veshari"):
        for yy in (24, 21, 18):
            draw_pixel(img, 51, yy, (60, 70, 90))
            draw_pixel(img, 50, yy, (40, 48, 65))

    # Lower center special console pip (inside ZONE_SPECIAL x=15..39, y=18..29)
    if style == "clench":
        # Big red panic button (unpressed) at bottom center
        draw = ImageDraw.Draw(img)
        draw.rectangle([24, 24, 30, 28], fill=(150, 28, 28), outline=(55, 45, 40))
        draw.line([25, 25, 29, 25], fill=(225, 85, 85))
    elif style in ("stillness", "architect", "veshari"):
        # Subtle dormant core crystal pip at (27, 25)
        draw_pixel(img, 27, 25, blend_px(spec["special_col"], (40, 50, 65), 0.55))


def build_turn_frame(src_img, base_img, spec, dir_step):
    """Build one of frames 001..005 for ZONE_TURN (15, 0, 25, 18).
    dir_step: -2 (full left), -1 (half left), 0 (neutral), +1 (half right), +2 (full right).
    """
    x0, y0, w, h = ZONE_TURN
    if dir_step == 0:
        return base_img.crop((x0, y0, x0 + w, y0 + h))

    # Pan the portrait slightly in the turn direction so the captain's head/shoulders lean!
    pan_px = dir_step * 1.15
    shifted = render_portrait_crop(src_img, cx=spec["cx"], cy=spec["cy"], zoom=spec["zoom"], pan_px=pan_px)
    patch = shifted.crop((x0, y0, x0 + w, y0 + h))
    # Feather outer 2px edges of the shifted turn patch into base_img so there
    # is zero visible vertical/horizontal seam against the surrounding cockpit!
    base_patch = base_img.crop((x0, y0, x0 + w, y0 + h))
    p_px = patch.load()
    b_px = base_patch.load()
    for yy in range(h):
        for xx in range(w):
            dist_x = min(xx, w - 1 - xx)
            dist_y = h - 1 - yy
            edge = min(dist_x, dist_y)
            if edge == 0:
                p_px[xx, yy] = blend_px(b_px[xx, yy], p_px[xx, yy], 0.25)
            elif edge == 1:
                p_px[xx, yy] = blend_px(b_px[xx, yy], p_px[xx, yy], 0.65)

    col = spec["turn_col"]
    mag = abs(dir_step) / 2.0  # 0.5 or 1.0
    style = spec["style"]

    # Directional rim-light / steering indicator along the turned side of the turn zone
    if dir_step > 0:
        # Turning RIGHT: bright highlight/chevron on right side of turn zone
        add_glow_rect(patch, (w - 8, 2, w - 1, h - 2), col, 0.28 * mag)
        cx = w - 3
        draw_pixel(patch, cx, 3, col)
        draw_pixel(patch, cx - 1, 2, col, 0.75 * mag)
        draw_pixel(patch, cx - 1, 4, col, 0.75 * mag)
        if abs(dir_step) == 2:
            draw_pixel(patch, cx + 1, 3, (255, 255, 255))
    else:
        # Turning LEFT: bright highlight/chevron on left side of turn zone
        add_glow_rect(patch, (1, 2, 8, h - 2), col, 0.28 * mag)
        cx = 2
        draw_pixel(patch, cx, 3, col)
        draw_pixel(patch, cx + 1, 2, col, 0.75 * mag)
        draw_pixel(patch, cx + 1, 4, col, 0.75 * mag)
        if abs(dir_step) == 2:
            draw_pixel(patch, cx - 1, 3, (255, 255, 255))

    # Species-specific head/eye flair when turning
    if style == "stillness":
        sx = (w - 5) if dir_step > 0 else 4
        draw_pixel(patch, sx, 6, (235, 255, 255))
        draw_pixel(patch, sx + (1 if dir_step > 0 else -1), 7, col)
    elif style == "androsynth":
        ex = 15 + (1 if dir_step > 0 else -1)
        draw_pixel(patch, ex, 10, (220, 255, 255))
        draw_pixel(patch, ex + (1 if dir_step > 0 else -1), 10, (60, 235, 255))
    elif style == "krell":
        ex = 12 + (1 if dir_step > 0 else -1)
        draw_pixel(patch, ex, 9, (255, 255, 190))
        draw_pixel(patch, ex, 10, (255, 220, 60))
    elif style == "clench":
        # Nervous eye glints shifting inside Clench's wide eyes
        shift = 1 if dir_step > 0 else -1
        draw_pixel(patch, 10 + shift, 12, (255, 255, 240))
        draw_pixel(patch, 15 + shift, 12, (255, 255, 240))
    elif style == "architect":
        add_glow_rect(patch, (9 + dir_step, 6, 16 + dir_step, 13), (200, 252, 255), 0.35 * mag)
    elif style == "veshari":
        shift = 1 if dir_step > 0 else -1
        draw_pixel(patch, 10 + shift, 7, (255, 240, 140))
        draw_pixel(patch, 14 + shift, 7, (255, 240, 140))
    elif style == "korrak":
        shift = 1 if dir_step > 0 else -1
        draw_pixel(patch, 10 + shift, 8, (255, 235, 120))
        draw_pixel(patch, 15 + shift, 8, (255, 235, 120))
    elif style == "penitent":
        shift = 1 if dir_step > 0 else -1
        draw_pixel(patch, 10 + shift, 8, (255, 210, 80))
        draw_pixel(patch, 15 + shift, 8, (255, 210, 80))
    elif style == "mycelid":
        shift = 1 if dir_step > 0 else -1
        draw_pixel(patch, 12 + shift, 8, (255, 215, 110))
        draw_pixel(patch, 12 + shift, 7, (255, 150, 60), 0.7)
    elif style == "orz":
        shift = 1 if dir_step > 0 else -1
        for (ox, oy) in ((10, 6), (14, 7), (12, 10)):
            draw_pixel(patch, ox + shift, oy, (240, 255, 255), 0.85 * mag)

    return patch


def build_thrust_frame(base_img, spec, stage):
    """Build one of frames 006..008 for ZONE_THRUST (0, 0, 15, 30).
    stage: 0=idle, 1=half, 2=full.
    """
    x0, y0, w, h = ZONE_THRUST
    patch = base_img.crop((x0, y0, x0 + w, y0 + h))
    if stage == 0:
        return patch

    level = 0.55 if stage == 1 else 1.0
    lo = spec["thrust_lo"]
    hi = spec["thrust_hi"]
    style = spec["style"]

    # Ambient engine wash along left viewport/console
    add_glow_rect(patch, (0, 2, 13, 28), lo, 0.35 * level)
    if stage == 2:
        add_glow_rect(patch, (0, 5, 9, 24), hi, 0.30)

    if style in ("penitent", "korrak", "clench"):
        draw_bar_gauge(patch, 2, 27, 2, 10, 0.15 + 0.85 * level, (14, 16, 20), lo, hi, active_glow=hi)
        draw_lever(patch, 8, 27, level, hi if stage == 2 else lo)
        # Engine warning/boost LEDs near top-left
        for idx, yy in enumerate((4, 7, 10)):
            if stage == 2 or idx < 2:
                draw_pixel(patch, 3, yy, hi)
                draw_pixel(patch, 4, yy, lo)
    elif style in ("androsynth", "krell"):
        draw_bar_gauge(patch, 2, 27, 2, 10, 0.2 + 0.8 * level, (10, 22, 18), lo, hi, active_glow=hi)
        # Scrolling CRT oscilloscope / holo-vector thrust waveform
        pts = [(6, 12), (8, 9), (10, 13), (12, 8)] if stage == 1 else [(5, 11), (7, 6), (9, 13), (11, 5), (13, 10)]
        for i in range(len(pts) - 1):
            ImageDraw.Draw(patch).line([pts[i], pts[i + 1]], fill=hi)
        if stage == 2:
            for yy in (4, 15, 22):
                draw_pixel(patch, 11, yy, hi)
    elif style in ("stillness", "architect", "veshari"):
        # Ascending photonic/shard acceleration chevrons
        rows = (24, 20, 16) if stage == 1 else (24, 20, 16, 12, 8, 4)
        for i, yy in enumerate(rows):
            col = hi if (stage == 2 and i >= 3) else lo
            draw_pixel(patch, 4, yy, col)
            draw_pixel(patch, 3, yy + 1, col)
            draw_pixel(patch, 5, yy + 1, col)
            if stage == 2:
                draw_pixel(patch, 9, yy, blend_px(col, (255, 255, 255), 0.4), 0.8)
    elif style in ("mycelid", "orz"):
        # Rising bioluminescent spores / dimensional thruster bubbles
        bubbles = [(4, 22), (8, 17), (5, 11)] if stage == 1 else [(3, 24), (8, 20), (4, 15), (10, 11), (5, 6), (9, 3)]
        for bx, by in bubbles:
            draw_pixel(patch, bx, by, hi)
            draw_pixel(patch, bx + 1, by, lo, 0.85)
            draw_pixel(patch, bx, by + 1, lo, 0.75)

    return patch


def build_weapon_frame(base_img, spec, stage):
    """Build one of frames 009..011 for ZONE_WEAPON (40, 0, 15, 30).
    stage: 0=idle, 1=half, 2=full.
    """
    x0, y0, w, h = ZONE_WEAPON
    patch = base_img.crop((x0, y0, x0 + w, y0 + h))
    if stage == 0:
        return patch

    level = 0.55 if stage == 1 else 1.0
    col = spec["weapon_col"]
    hi = spec["weapon_hi"]
    style = spec["style"]

    # Bright muzzle/console glow on right bulkhead
    add_glow_rect(patch, (2, 2, 15, 28), col, 0.42 * level)
    if stage == 2:
        add_glow_rect(patch, (4, 4, 15, 22), hi, 0.42)

    if style in ("penitent", "korrak", "clench", "androsynth", "krell"):
        # Weapon charge/recoil bar at far right (x=11..12 inside 15px patch -> screen x=51..52)
        draw_bar_gauge(patch, 11, 27, 2, 10, 0.15 + 0.85 * level, (18, 14, 16), col, hi, active_glow=hi)
        # Targeting reticle / firing flash in upper-right viewport
        cx, cy = 7, 9
        if stage == 1:
            for d in (-2, 2):
                draw_pixel(patch, cx + d, cy, col)
                draw_pixel(patch, cx, cy + d, col)
            draw_pixel(patch, cx, cy, hi)
        else:
            # Starburst discharge flash + spark pixels
            for d in (-3, -2, -1, 0, 1, 2, 3):
                draw_pixel(patch, cx + d, cy, hi if abs(d) <= 1 else col)
                draw_pixel(patch, cx, cy + d, hi if abs(d) <= 1 else col)
            for (sx, sy) in ((cx - 2, cy - 2), (cx + 2, cy - 2), (cx - 2, cy + 2), (cx + 2, cy + 2), (3, 16), (9, 19)):
                draw_pixel(patch, sx, sy, hi)
    elif style in ("stillness", "architect", "veshari"):
        # Twin vertical prism/shard lances discharging along right panel
        x_a, x_b = 6, 10
        y_top = 12 if stage == 1 else 2
        for yy in range(y_top, 27):
            draw_pixel(patch, x_a, yy, hi if stage == 2 else col)
            draw_pixel(patch, x_a - 1, yy, col, 0.55)
            draw_pixel(patch, x_b, yy, hi if stage == 2 else col)
            draw_pixel(patch, x_b + 1, yy, col, 0.55)
        if stage == 2:
            # Horizontal resonance flash across emitters
            for xx in range(3, 14):
                draw_pixel(patch, xx, 8, hi, 0.85)
    elif style in ("mycelid", "orz"):
        # Twin glowing spore pods / turret firing bursts
        centers = [(6, 10), (10, 18)]
        for cx, cy in centers:
            draw_pixel(patch, cx, cy, hi)
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                draw_pixel(patch, cx + dx, cy + dy, hi if stage == 2 else col)
            if stage == 2:
                for dx, dy in ((-2, -1), (2, -1), (-2, 1), (2, 1), (0, -2), (0, 2)):
                    draw_pixel(patch, cx + dx, cy + dy, col)

    return patch


def build_special_frame(base_img, spec, stage):
    """Build one of frames 012..014 for ZONE_SPECIAL (15, 18, 25, 12).
    stage: 0=idle, 1=half, 2=full.
    """
    x0, y0, w, h = ZONE_SPECIAL
    patch = base_img.crop((x0, y0, x0 + w, y0 + h))
    if stage == 0:
        return patch

    level = 0.55 if stage == 1 else 1.0
    col = spec["special_col"]
    hi = spec["special_hi"]
    style = spec["style"]
    cx, cy = w // 2, h // 2  # (12, 6)

    # Ambient central special core wash
    add_glow_rect(patch, (2, 1, w - 2, h - 1), col, 0.45 * level)
    if stage == 2:
        add_glow_rect(patch, (5, 2, w - 5, h - 2), hi, 0.40)

    draw = ImageDraw.Draw(patch)
    if style == "stillness":
        # Expanding Void-Ring / F.R.I.E.D. concentric shockwave across lower chest
        r = 3 if stage == 1 else 5
        draw.ellipse([cx - r * 2, cy - r, cx + r * 2, cy + r], outline=hi if stage == 2 else col)
        if stage == 2:
            draw.ellipse([cx - 5, cy - 2, cx + 5, cy + 2], outline=col)
            draw_pixel(patch, cx, cy, (255, 255, 255))
    elif style == "penitent":
        # Fighter-drone launch bay indicators + golden reliquary crest
        bay_xs = (6, 12, 18) if stage == 1 else (3, 7, 12, 17, 21)
        for bx in bay_xs:
            draw_pixel(patch, bx, 8, hi)
            draw_pixel(patch, bx, 7, col)
            if stage == 2:
                draw_pixel(patch, bx, 5, (255, 255, 220))
    elif style == "veshari":
        # Shimmering golden harmonic shield arc over lower chest
        r = 5 if stage == 1 else 9
        draw.arc([cx - r, 1, cx + r, h + 5], start=190, end=350, fill=hi)
        if stage == 2:
            draw.arc([cx - r + 2, 3, cx + r - 2, h + 3], start=190, end=350, fill=col)
            for xx in (cx - 4, cx, cx + 4):
                draw_pixel(patch, xx, 6, (255, 255, 255))
    elif style == "korrak":
        # Furnace hatch roaring white-hot behind dark iron grate bars!
        draw.rectangle([5, 4, 19, 10], fill=col, outline=(55, 28, 16))
        if stage == 2:
            draw.rectangle([7, 5, 17, 9], fill=hi)
            for fx in (8, 11, 14, 16):
                draw_pixel(patch, fx, 3, hi)
                draw_pixel(patch, fx, 2, col)
        # Iron grate bars over the furnace glow
        for gx in (8, 12, 16):
            draw.line([(gx, 4), (gx, 10)], fill=(48, 26, 18))
    elif style == "mycelid":
        # Bioluminescent psychic mycelium wave pulsing horizontally
        for xx in range(2, w - 2):
            yy = cy + (1 if ((xx + stage) % 4) < 2 else -1)
            draw_pixel(patch, xx, yy, hi if stage == 2 else col)
            if stage == 2:
                draw_pixel(patch, xx, yy + 2, col, 0.8)
    elif style == "androsynth":
        # Psionic Echo Call concentric cyan/violet sonar rings
        for r in ((3,) if stage == 1 else (2, 5, 8)):
            draw.ellipse([cx - r, cy - min(r, 4), cx + r, cy + min(r, 4)], outline=hi if r < 5 else col)
        draw_pixel(patch, cx, cy, (255, 255, 255))
    elif style == "architect":
        # Gravity-well tractor prism diamond + converging beams
        r = 3 if stage == 1 else 5
        pts = [(cx, cy - r), (cx + r * 2, cy), (cx, cy + r), (cx - r * 2, cy)]
        draw.polygon(pts, outline=hi)
        if stage == 2:
            draw.line([(2, 2), (cx, cy), (w - 3, 2)], fill=col)
            draw.line([(2, h - 2), (cx, cy), (w - 3, h - 2)], fill=col)
            draw_pixel(patch, cx, cy, (255, 255, 255))
    elif style == "orz":
        # *Frumple* dimensional ripple + marine pod sparks
        draw.ellipse([4, 2, w - 5, h - 2], outline=col)
        if stage == 2:
            draw.ellipse([7, 3, w - 8, h - 3], outline=hi)
            for px, py in ((6, 5), (12, 6), (18, 5), (10, 8), (15, 8)):
                draw_pixel(patch, px, py, (255, 255, 255))
    elif style == "clench":
        # Big red PANIC / BUTT-MISSILE button slammed down + crisp hazard LEDs!
        draw.rectangle([9, 6, 15, 10], fill=(245, 40, 40), outline=(55, 38, 30))
        if stage == 2:
            draw.rectangle([10, 7, 14, 9], fill=(255, 235, 130))
            for hx in (4, 6, 18, 20):
                draw_pixel(patch, hx, 5, hi)
                draw_pixel(patch, hx, 6, col)
                draw_pixel(patch, hx, 8, hi)
        else:
            for hx in (5, 19):
                draw_pixel(patch, hx, 7, hi)
    elif style == "krell":
        # Crackling violet-blue EMP lightning arcs across console
        pts = [(2, 7), (7, 4), (12, 8), (17, 4), (22, 7)]
        draw.line(pts, fill=hi if stage == 2 else col)
        if stage == 2:
            pts2 = [(3, 4), (9, 9), (15, 3), (21, 9)]
            draw.line(pts2, fill=col)
            for px, py in ((7, 4), (12, 8), (17, 4)):
                draw_pixel(patch, px, py, (255, 255, 255))

    return patch


def generate_captain(spec):
    src_path = IMG_DIR / spec["img"]
    src_img = Image.open(src_path).convert("RGB")

    # Frame 000: Full 55x30 resting portrait + idle cockpit anchors
    base_img = render_portrait_crop(src_img, cx=spec["cx"], cy=spec["cy"], zoom=spec["zoom"], pan_px=0.0)
    draw_cockpit_base_accents(base_img, spec)

    frames = []
    # 000: Background
    frames.append((base_img, 0, 0))

    # 001..005: Turn (full right, half right, neutral, half left, full left)
    for dir_step in (+2, +1, 0, -1, -2):
        frames.append((build_turn_frame(src_img, base_img, spec, dir_step), -ZONE_TURN[0], -ZONE_TURN[1]))

    # 006..008: Thrust (idle, half, full)
    for stage in (0, 1, 2):
        frames.append((build_thrust_frame(base_img, spec, stage), -ZONE_THRUST[0], -ZONE_THRUST[1]))

    # 009..011: Weapon (idle, half, full)
    for stage in (0, 1, 2):
        frames.append((build_weapon_frame(base_img, spec, stage), -ZONE_WEAPON[0], -ZONE_WEAPON[1]))

    # 012..014: Special (idle, half, full)
    for stage in (0, 1, 2):
        frames.append((build_special_frame(base_img, spec, stage), -ZONE_SPECIAL[0], -ZONE_SPECIAL[1]))

    assert len(frames) == 15

    out_dir = ADDON_SHIPS / spec["ship_dir"]
    out_dir.mkdir(parents=True, exist_ok=True)
    prefix = f"{spec['prefix']}-cap"

    ani_lines = []
    for idx, (im, hx, hy) in enumerate(frames):
        fname = f"{prefix}-{idx:03d}.png"
        im.save(out_dir / fname, format="PNG", optimize=True)
        ani_lines.append(f"{fname} -1 -1 {hx} {hy}")

    (out_dir / f"{prefix}.ani").write_text("\n".join(ani_lines) + "\n", encoding="utf-8", newline="\n")
    print(f"  [OK] {spec['ship_dir']}/{prefix}.ani (15 frames -> {spec['label']})")
    return frames


def composite_preview(frames, active_indices):
    canvas = frames[0][0].copy()
    for idx in active_indices:
        im, hx, hy = frames[idx]
        canvas.paste(im, (-hx, -hy))
    return canvas


def build_contact_sheet(all_results, out_path: Path):
    """Build a 3x zoomed contact sheet comparing all states for all 10 captains."""
    scale = 3
    cw, ch = CAP_W * scale, CAP_H * scale
    cols = [
        ("Rest (000)", []),
        ("Left (005)", [5]),
        ("Right (001)", [1]),
        ("Thrust (008)", [8]),
        ("Weapon (011)", [11]),
        ("Special (014)", [14]),
        ("ALL ACTIVE", [5, 8, 11, 14]),
    ]
    pad = 8
    label_w = 138
    header_h = 26
    total_w = label_w + len(cols) * (cw + pad) + pad
    total_h = header_h + len(all_results) * (ch + pad) + pad

    sheet = Image.new("RGB", (total_w, total_h), (12, 14, 22))
    draw = ImageDraw.Draw(sheet)

    for ci, (cname, _) in enumerate(cols):
        x = label_w + ci * (cw + pad)
        draw.text((x + 4, 6), cname, fill=(190, 220, 255))

    for ri, (spec, frames) in enumerate(all_results):
        y = header_h + ri * (ch + pad)
        draw.text((8, y + ch // 2 - 12), spec["label"], fill=(240, 245, 255))
        draw.text((8, y + ch // 2 + 2), f"{spec['ship_dir']}/{spec['prefix']}", fill=(130, 155, 185))
        for ci, (_, indices) in enumerate(cols):
            x = label_w + ci * (cw + pad)
            comp = composite_preview(frames, indices)
            zoomed = comp.resize((cw, ch), Image.Resampling.NEAREST)
            # Subtle 1px UQM-style frame border
            draw.rectangle([x - 1, y - 1, x + cw, y + ch], outline=(75, 85, 105))
            sheet.paste(zoomed, (x, y))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)
    print(f"\nSaved contact sheet: {out_path}")


def main():
    parser = argparse.ArgumentParser(description="Generate 10 custom Pale Drift combat captain animations")
    parser.add_argument("--preview", type=Path, default=None, help="Optional path to write visual contact sheet PNG")
    args = parser.parse_args()

    print("Generating custom 55x30 combat captain animations for all 10 reworked ships...")
    all_results = []
    for spec in SPECIES_SPECS:
        frames = generate_captain(spec)
        all_results.append((spec, frames))

    if args.preview:
        build_contact_sheet(all_results, args.preview)


if __name__ == "__main__":
    main()
