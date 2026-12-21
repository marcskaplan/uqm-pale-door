#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate an up-to-date 1280x720 @ 24fps walkthrough & showcase video for
UQM: Beyond the Pale Door directly from live repository assets.

Automatically pulls:
- Current packVersion & metadata from public/addons.json
- Current RMP override count from addon-src/pale-door/pale-door.rmp
- Bespoke dialogue & lander log coverage from scripts/story/
- Live 16-angle ship sprites (*-big-000..015.png) & custom animated 55x30
  combat captains (*-cap-000..014.png) from addon-src/pale-door/base/ships/
- Painted faction portraits from public/img/

Requires: Pillow (PIL) and ffmpeg on PATH.

Usage:
  python3 scripts/generate-walkthrough-video.py
  python3 scripts/generate-walkthrough-video.py --out /tmp/Pale_Door_v8.mp4
"""

import argparse
import datetime
import json
import math
import subprocess
import sys
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
IMG_DIR = ROOT / "public" / "img"
SHIPS_DIR = ROOT / "addon-src" / "pale-door" / "base" / "ships"
RMP_PATH = ROOT / "addon-src" / "pale-door" / "pale-door.rmp"
ADDONS_JSON = ROOT / "public" / "addons.json"

W, H = 1280, 720
FPS = 24

# Palette matching the Pale Door tactical HUD aesthetic
BG_DEEP = (7, 13, 21)
PANEL_BG = (11, 20, 31)
PANEL_ALT = (14, 26, 39)
BORDER_TEAL = (38, 86, 108)
BORDER_BRIGHT = (78, 178, 206)
CYAN = (102, 232, 245)
CYAN_DIM = (52, 128, 146)
GOLD = (244, 198, 92)
AMBER = (242, 156, 72)
PURPLE = (176, 84, 196)
GREEN = (86, 224, 148)
TEXT_MAIN = (228, 240, 248)
TEXT_MUTED = (144, 176, 196)

FLEET_SHIPS = [
    ("kohrah", "marauder", "Void-Shard", "Void-disk + plasma burst"),
    ("urquan", "dreadnought", "Penitent Anchorite", "Twin plasma + 3-drone pods"),
    ("utwig", "jugger", "Veshari Resonator", "Fast harmonic lances + shield"),
    ("druuge", "mauler", "Korrak Dredger", "Slag cannon + 3x shrapnel"),
    ("supox", "blade", "Mycelid Spore-Pod", "Twin parallel spore volleys"),
    ("syreen", "penetrator", "Androsynth Echo", "Twin stilettos + echo call"),
    ("chmmr", "avatar", "Architect Conduit", "Diamond laser + 4 satellites"),
    ("orz", "nemesis", "Orz Nemesis", "Twin-barrel turret + marines"),
    ("spathi", "eluder", "Clench Eluder", "Twin blasters + 2x rear torps"),
    ("melnorme", "trader", "Trader Krell", "Rapid plasma pump + EMP"),
]

# Stylized Pale Drift StarMap nodes (normalized 0..1 inside map box)
STARS = {
    "Lantern":     (0.54, 0.56, CYAN,   "Lantern Prime"),
    "Krell":       (0.68, 0.44, GOLD,   "Krell Bridge"),
    "Arilou":      (0.30, 0.34, CYAN,   "Pale Door / QS"),
    "Penitent":    (0.75, 0.25, AMBER,  "Anchor Core"),
    "Orz":         (0.62, 0.75, PURPLE, "Smiling Reef"),
    "Vance":       (0.24, 0.66, GREEN,  "Echo Vault"),
    "Vault":       (0.18, 0.48, AMBER,  "Stabilizer Vault"),
    "Mycelid":     (0.78, 0.66, GREEN,  "Mycelid Chorus"),
    "Korrak":      (0.84, 0.50, AMBER,  "Korrak Prime"),
    "Veshari":     (0.42, 0.80, GOLD,   "Veshari Spire"),
    "Architect":   (0.45, 0.24, CYAN,   "Lattice Forge"),
    "Threshold":   (0.32, 0.52, (255, 86, 138), "THE THRESHOLD"),
}


def load_font(name, size):
    candidates = [
        f"/usr/share/fonts/truetype/dejavu/{name}",
        f"/usr/share/fonts/TTF/{name}",
    ]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


FONTS = {
    "hero_title": load_font("DejaVuSans-Bold.ttf", 48),
    "hero_sub":   load_font("DejaVuSans.ttf", 21),
    "hero_tag":   load_font("DejaVuSansMono-Bold.ttf", 14),
    "hdr":        load_font("DejaVuSans-Bold.ttf", 17),
    "pill":       load_font("DejaVuSansMono-Bold.ttf", 11),
    "label":      load_font("DejaVuSansMono-Bold.ttf", 12),
    "speaker":    load_font("DejaVuSans-Bold.ttf", 16),
    "body":       load_font("DejaVuSans.ttf", 15),
    "mono":       load_font("DejaVuSansMono.ttf", 13),
    "tiny":       load_font("DejaVuSansMono.ttf", 11),
    "ship_name":  load_font("DejaVuSans-Bold.ttf", 13),
}


def collect_repo_stats():
    addons = json.loads(ADDONS_JSON.read_text(encoding="utf-8"))
    pack_ver = addons.get("paleDoorPack", {}).get("packVersion", 1)
    rmp_count = 0
    if RMP_PATH.exists():
        for line in RMP_PATH.read_text(encoding="utf-8").splitlines():
            s = line.strip()
            if s and not s.startswith("#") and "=" in s:
                rmp_count += 1

    sys.path.insert(0, str(ROOT / "scripts"))
    from story import world, hub_dialogues, faction_dialogues
    lander_count = len(world.LANDER_TEXT_OVERRIDES)
    bespoke_total = 0
    for dict_name in faction_dialogues.DIALOGUE_OVERRIDE_MAP.values():
        mod = hub_dialogues if hasattr(hub_dialogues, dict_name) else faction_dialogues
        bespoke_total += len(getattr(mod, dict_name))

    return {
        "pack_version": pack_ver,
        "rmp_count": rmp_count,
        "lander_count": lander_count,
        "bespoke_total": bespoke_total,
        "ship_count": len(FLEET_SHIPS),
    }


def load_ship_assets():
    """Load 16-angle big ship sprites and 15-frame combat captain sets for all 10 ships."""
    assets = {}
    for ship_dir, prefix, title, role in FLEET_SHIPS:
        sdir = SHIPS_DIR / ship_dir
        hulls = []
        for i in range(16):
            p = sdir / f"{prefix}-big-{i:03d}.png"
            if p.exists():
                hulls.append(Image.open(p).convert("RGBA"))
        cap_frames = []
        ani_path = sdir / f"{prefix}-cap.ani"
        if ani_path.exists():
            for line in ani_path.read_text(encoding="utf-8").splitlines():
                parts = line.strip().split()
                if len(parts) >= 5:
                    fp = sdir / parts[0]
                    if fp.exists():
                        cap_frames.append((Image.open(fp).convert("RGB"), int(parts[3]), int(parts[4])))
        assets[ship_dir] = {
            "hulls": hulls,
            "cap_frames": cap_frames,
            "title": title,
            "role": role,
        }
    return assets


def load_portraits():
    out = {}
    for p in IMG_DIR.glob("*.jpg"):
        out[p.stem] = Image.open(p).convert("RGB")
    return out


def composite_captain(cap_frames, tick):
    """Animate the 55x30 combat captain cycling turn, thrust, weapon, and special."""
    if not cap_frames or len(cap_frames) < 15:
        return Image.new("RGB", (55, 30), (15, 22, 34))
    canvas = cap_frames[0][0].copy()
    # Turn cycle: neutral -> left -> neutral -> right
    turn_seq = [3, 4, 5, 5, 4, 3, 2, 1, 1, 2]
    t_idx = turn_seq[(tick // 3) % len(turn_seq)]
    # Thrust pulses smoothly
    th_idx = 6 + ([0, 1, 2, 2, 1, 0][(tick // 4) % 6])
    # Weapon fires periodically
    wp_idx = 9 + ([0, 0, 1, 2, 2, 1, 0, 0][(tick // 3) % 8])
    # Special activates periodically
    sp_idx = 12 + ([0, 0, 0, 1, 2, 2, 1, 0, 0, 0][(tick // 4) % 10])
    for idx in (t_idx, th_idx, wp_idx, sp_idx):
        im, hx, hy = cap_frames[idx]
        canvas.paste(im, (-hx, -hy))
    return canvas


def draw_rounded_box(draw, box, fill, outline, width=1, radius=6):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def draw_starfield_bg(img, seed_offset=0.0):
    draw = ImageDraw.Draw(img)
    # Deterministic crisp starfield
    for i in range(140):
        x = int(((i * 7919 + 104729) % W + seed_offset * (1 + (i % 3))) % W)
        y = int((i * 3571 + 4219) % H)
        b = 55 + (i * 37) % 130
        col = (b, min(255, b + 15), min(255, b + 35))
        draw.point((x, y), fill=col)
        if i % 11 == 0:
            draw.point((min(W - 1, x + 1), y), fill=(b // 2, b // 2, b))


def draw_header_bar(draw, title, active_idx):
    draw.rectangle([0, 0, W, 46], fill=(9, 17, 27))
    draw.line([(0, 46), (W, 46)], fill=BORDER_TEAL, width=1)
    draw.text((22, 13), title, font=FONTS["hdr"], fill=CYAN)

    pills = ["ACT I", "KRELL", "FLEET 10", "ANCHOR 1-2", "ANCHOR 3", "ANCHOR 4", "FINALE"]
    px = W - 20
    for idx in range(len(pills) - 1, -1, -1):
        label = pills[idx]
        tw = int(draw.textlength(label, font=FONTS["pill"])) + 16
        px -= tw
        is_active = (idx == active_idx)
        is_done = (idx < active_idx)
        fill = (24, 78, 96) if is_active else ((16, 44, 52) if is_done else (14, 24, 36))
        outline = CYAN if is_active else (GREEN if is_done else BORDER_TEAL)
        tcol = (255, 255, 255) if is_active else (GREEN if is_done else TEXT_MUTED)
        draw_rounded_box(draw, [px, 11, px + tw, 35], fill=fill, outline=outline, radius=4)
        draw.text((px + 8, 16), label, font=FONTS["pill"], fill=tcol)
        px -= 6


def draw_bottom_anchor_bar(draw, completed_anchors, status_note):
    y0 = H - 56
    draw.rectangle([0, y0, W, H], fill=(9, 17, 27))
    draw.line([(0, y0), (W, y0)], fill=BORDER_TEAL, width=1)
    draw.text((22, y0 + 20), "FIVE HARMONIC ANCHORS", font=FONTS["label"], fill=TEXT_MUTED)

    anchors = [
        "1. Pale Door Key",
        "2. Stillness Ward",
        "3. Stabilizer Vault",
        "4. Great Chime",
        "5. Harmonic Core",
    ]
    x = 206
    for i, label in enumerate(anchors):
        lit = (i + 1) <= completed_anchors
        tw = 158
        fill = (16, 56, 52) if lit else (13, 22, 34)
        outline = GREEN if lit else BORDER_TEAL
        tcol = GREEN if lit else TEXT_MUTED
        draw_rounded_box(draw, [x, y0 + 12, x + tw, y0 + 44], fill=fill, outline=outline, radius=5)
        dot = "✓ " if lit else "• "
        draw.text((x + 10, y0 + 20), dot + label, font=FONTS["pill"], fill=tcol)
        x += tw + 8

    # Right status badge
    draw.text((W - 22 - int(draw.textlength(status_note, font=FONTS["pill"])), y0 + 20),
              status_note, font=FONTS["pill"], fill=GOLD)


def draw_starmap_panel(img, draw, box, still_radius, route_keys, progress, highlight_key, frame_idx):
    x0, y0, x1, y1 = box
    mw, mh = x1 - x0, y1 - y0
    draw_rounded_box(draw, box, fill=PANEL_BG, outline=BORDER_TEAL, width=1, radius=6)
    draw.text((x0 + 14, y0 + 10), "PALE DRIFT STARMAP", font=FONTS["label"], fill=CYAN_DIM)
    draw.text((x1 - 155, y0 + 10), f"STILLNESS: {int(still_radius)} RAD", font=FONTS["tiny"], fill=PURPLE)

    # Subtle grid
    for gx in range(1, 6):
        xx = x0 + int(mw * gx / 6)
        draw.line([(xx, y0 + 32), (xx, y1 - 30)], fill=(18, 34, 48), width=1)
    for gy in range(1, 5):
        yy = y0 + 32 + int((mh - 62) * gy / 5)
        draw.line([(x0 + 12, yy), (x1 - 12, yy)], fill=(18, 34, 48), width=1)

    def to_xy(key):
        nx, ny, _, _ = STARS[key]
        return (x0 + 24 + int(nx * (mw - 48)), y0 + 44 + int(ny * (mh - 84)))

    # Shrinking Stillness Sphere centered on Threshold
    tx, ty = to_xy("Threshold")
    r_px = max(8, int(still_radius * 0.72))
    pulse = int(2 * math.sin(frame_idx * 0.25))
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.ellipse([tx - r_px - pulse, ty - r_px - pulse, tx + r_px + pulse, ty + r_px + pulse],
               fill=(132, 34, 146, 52), outline=(218, 92, 232, 210), width=2)
    od.ellipse([tx - r_px // 2, ty - r_px // 2, tx + r_px // 2, ty + r_px // 2],
               outline=(245, 110, 175, 95), width=1)
    img.paste(Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB"))
    draw = ImageDraw.Draw(img)

    # Animated dotted flight path along route_keys
    if len(route_keys) >= 2:
        pts = [to_xy(k) for k in route_keys]
        total_segs = len(pts) - 1
        cur_pos = progress * total_segs
        for si in range(total_segs):
            ax, ay = pts[si]
            bx, by = pts[si + 1]
            seg_t = max(0.0, min(1.0, cur_pos - si))
            if seg_t <= 0:
                continue
            steps = 22
            for k in range(steps + 1):
                u = (k / steps) * seg_t
                px = int(ax + (bx - ax) * u)
                py = int(ay + (by - ay) * u)
                if k % 2 == 0:
                    draw.ellipse([px - 1, py - 1, px + 1, py + 1], fill=CYAN)
            if 0.0 < seg_t < 1.0 or (si == total_segs - 1 and seg_t >= 1.0):
                sx = int(ax + (bx - ax) * seg_t)
                sy = int(ay + (by - ay) * seg_t)
                draw.ellipse([sx - 5, sy - 5, sx + 5, sy + 5], outline=(255, 255, 255), width=2)
                draw.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=GOLD)

    # Draw star nodes
    for key, (_, _, col, label) in STARS.items():
        sx, sy = to_xy(key)
        is_hi = (key == highlight_key)
        r = 5 if is_hi else 3
        if is_hi:
            ring = 9 + int(2.5 * math.sin(frame_idx * 0.35))
            draw.ellipse([sx - ring, sy - ring, sx + ring, sy + ring], outline=col, width=2)
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=col)
        if is_hi or key in route_keys or key in ("Lantern", "Threshold"):
            draw.text((sx + 8, sy - 6), label, font=FONTS["tiny"], fill=(255, 255, 255) if is_hi else TEXT_MUTED)

    draw.text((x0 + 14, y1 - 22), "QUASISPACE WEB: 15 PORTALS ACTIVE", font=FONTS["tiny"], fill=CYAN_DIM)
    return draw


def draw_waveform(draw, box, frame_idx, color=CYAN):
    x0, y0, x1, y1 = box
    draw_rounded_box(draw, box, fill=(8, 16, 24), outline=BORDER_TEAL, radius=4)
    draw.text((x0 + 8, y0 + 5), "SUBSPACE COMM LINK", font=FONTS["tiny"], fill=CYAN_DIM)
    cy = (y0 + y1 + 12) // 2
    pts = []
    for x in range(x0 + 8, x1 - 8, 3):
        t = (x - x0) * 0.09 + frame_idx * 0.38
        amp = 9 * math.sin(t) * math.cos(t * 0.37 + frame_idx * 0.09)
        pts.append((x, int(cy + amp)))
    if len(pts) >= 2:
        draw.line(pts, fill=color, width=2)


def draw_wrapped_typewriter(draw, x, y, text, max_chars_per_line, visible_chars, font, fill, line_h=21):
    shown = text[:visible_chars]
    lines = []
    for para in shown.split("\n"):
        wrapped = textwrap.wrap(para, width=max_chars_per_line) or [""]
        lines.extend(wrapped)
    cy = y
    for i, ln in enumerate(lines[:9]):
        suffix = "_" if (i == len(lines) - 1 and visible_chars < len(text)) else ""
        draw.text((x, cy), ln + suffix, font=font, fill=fill)
        cy += line_h


def render_title_card(portraits, stats, t_sec, dur_sec, closing=False):
    img = Image.new("RGB", (W, H), BG_DEEP)
    hero = portraits["hero-pale-door"].resize((W, H), Image.Resampling.LANCZOS)
    # Slow cinematic zoom-in (Ken Burns)
    zoom = 1.0 + 0.06 * (t_sec / max(0.1, dur_sec))
    zw, zh = int(W * zoom), int(H * zoom)
    hero_z = portraits["hero-pale-door"].resize((zw, zh), Image.Resampling.LANCZOS)
    cx, cy = (zw - W) // 2, (zh - H) // 2
    img.paste(hero_z.crop((cx, cy, cx + W, cy + H)), (0, 0))

    # Dark atmospheric scrim for razor-sharp readability over the glowing portal
    scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrim)
    for y in range(H):
        a = int(min(235, max(95, (y / H) * 245)))
        sd.line([(0, y), (W, y)], fill=(6, 12, 20, a))
    for x in range(W * 3 // 4):
        a = int(max(0, (1.0 - x / (W * 3 / 4)) * 185))
        sd.line([(x, 0), (x, H)], fill=(6, 12, 20, a))
    img = Image.alpha_composite(img.convert("RGBA"), scrim).convert("RGB")
    draw = ImageDraw.Draw(img)

    if not closing:
        tag = f"BEYOND THE PALE DOOR  •  PACK v{stats['pack_version']}  •  STORY WAVES 1 & 2 + FULL FLEET REWORK"
        draw.text((54, 342), tag, font=FONTS["hero_tag"], fill=CYAN)
        draw.text((54, 374), "The Ur-Quan Masters:", font=FONTS["hero_title"], fill=(255, 255, 255))
        draw.text((54, 432), "Beyond the Pale Door", font=FONTS["hero_title"], fill=CYAN)
        draw.text((56, 502),
                  "40,000 Light-Years From Sol  •  10 Reworked Ships & Captains  •  Zero Vanilla Stragglers",
                  font=FONTS["hero_sub"], fill=TEXT_MAIN)

        badges = [
            f"{stats['ship_count']} Reworked Ships",
            f"{stats['ship_count']} Animated Captains",
            f"{stats['bespoke_total']}+ Bespoke Lines",
            f"{stats['lander_count']}/{stats['lander_count']} Planetary Logs",
            f"{stats['rmp_count']} RMP Overrides",
        ]
        bx = 56
        for b in badges:
            bw = int(draw.textlength(b, font=FONTS["pill"])) + 22
            draw_rounded_box(draw, [bx, 558, bx + bw, 588], fill=(12, 34, 48), outline=BORDER_BRIGHT, radius=5)
            draw.text((bx + 11, 566), b, font=FONTS["pill"], fill=GOLD)
            bx += bw + 12
        draw.text((56, 620), "Play live in your browser:  https://uqm-web-new.web.app", font=FONTS["mono"], fill=TEXT_MUTED)
    else:
        draw.text((56, 250), "THE LONG DOOR HOME AWAITS", font=FONTS["hero_tag"], fill=GOLD)
        draw.text((56, 284), "Beyond the Pale Door", font=FONTS["hero_title"], fill=(255, 255, 255))
        draw.text((56, 346), f"Live Release  •  Pack v{stats['pack_version']}  •  Story Waves 1 & 2 + Full 10-Ship Rework",
                  font=FONTS["hero_sub"], fill=CYAN)

        summary = [
            f"• All 10 Pale Drift ships & animated 55x30 combat captains rebuilt (Arilou classic)",
            f"• Story Wave 1: 100% bespoke Krell, Stillness, Penitents, Vance, Clench, Laleel & 33/33 ruins",
            f"• Story Wave 2: Custom art & dialogue for Echo Translator, Static Cultists & Relay Drones",
            f"• All 4 Game Over sequences rewritten (including 'The Pale Silence' Stillness victory)",
        ]
        yy = 404
        for s in summary:
            draw.text((58, yy), s, font=FONTS["body"], fill=TEXT_MAIN)
            yy += 28

        draw_rounded_box(draw, [56, 558, 520, 610], fill=(16, 62, 74), outline=CYAN, width=2, radius=8)
        draw.text((78, 574), "PLAY NOW:  https://uqm-web-new.web.app", font=FONTS["hdr"], fill=(255, 255, 255))

    # Smooth fade in / out
    fade = 1.0
    if t_sec < 0.7:
        fade = t_sec / 0.7
    elif dur_sec - t_sec < 0.7:
        fade = max(0.0, (dur_sec - t_sec) / 0.7)
    if fade < 0.99:
        black = Image.new("RGB", (W, H), (0, 0, 0))
        img = Image.blend(black, img, fade)
    return img


def render_tactical_scene(scene, portraits, ship_assets, stats, t_sec, dur_sec, global_frame):
    img = Image.new("RGB", (W, H), BG_DEEP)
    draw_starfield_bg(img, seed_offset=global_frame * 0.2)
    draw = ImageDraw.Draw(img)

    draw_header_bar(draw, scene["header"], scene["pill_idx"])

    # Left: Animated StarMap (x=22..478, y=62..648)
    progress = min(1.0, t_sec / max(1.0, dur_sec * 0.78))
    still_r = scene["still_start"] + (scene["still_end"] - scene["still_start"]) * progress
    draw = draw_starmap_panel(
        img, draw, (22, 62, 478, 648), still_r, scene["route"], progress, scene["focus_star"], global_frame
    )

    # Right outer panel (x=496..1258, y=62..648)
    draw_rounded_box(draw, (496, 62, 1258, 648), fill=PANEL_BG, outline=BORDER_TEAL, radius=6)

    # Top-right: Main Portrait (x=514..954, y=78..322) + Live Ship & Captain Showcase (x=970..1240, y=78..322)
    port = portraits[scene["portrait"]].resize((440, 244), Image.Resampling.LANCZOS)
    img.paste(port, (514, 78))
    draw.rectangle([514, 78, 954, 322], outline=BORDER_BRIGHT, width=2)
    draw.rectangle([516, 294, 952, 320], fill=(8, 16, 24))
    draw.text((526, 299), scene["speaker"], font=FONTS["speaker"], fill=GOLD)

    # Right showcase box: rotating reworked ship + live animated 55x30 combat captain!
    draw_rounded_box(draw, (970, 78, 1240, 244), fill=PANEL_ALT, outline=BORDER_TEAL, radius=5)
    ship_key = scene["ship"]
    sdata = ship_assets[ship_key]
    draw.text((982, 86), f"SHIP: {sdata['title'].upper()}", font=FONTS["pill"], fill=CYAN)

    # Rotating ship sprite (2x crisp nearest)
    hulls = sdata["hulls"]
    if hulls:
        hull = hulls[(global_frame // 2) % len(hulls)]
        hw, hh = hull.size
        scale = min(3, max(2, int(92 / max(1, max(hw, hh)))))
        hull_z = hull.resize((hw * scale, hh * scale), Image.Resampling.NEAREST)
        hx = 970 + 68 - hull_z.width // 2
        hy = 166 - hull_z.height // 2
        img.paste(hull_z, (hx, hy), hull_z)

    # Live animated combat captain window (2x = 110x60)
    cap_im = composite_captain(sdata["cap_frames"], global_frame)
    cap_z = cap_im.resize((110, 60), Image.Resampling.NEAREST)
    cx0, cy0 = 1114, 124
    draw.rectangle([cx0 - 2, cy0 - 2, cx0 + 111, cy0 + 61], outline=BORDER_BRIGHT, width=1)
    img.paste(cap_z, (cx0, cy0))
    draw.text((cx0, cy0 + 66), "COMBAT CAPTAIN", font=FONTS["tiny"], fill=TEXT_MUTED)
    draw.text((982, 222), sdata["role"], font=FONTS["tiny"], fill=GOLD)

    # Subspace Waveform directly beneath showcase box
    draw_waveform(draw, (970, 254, 1240, 322), global_frame, color=scene.get("wave_col", CYAN))

    # Middle-right: Typewriter dialogue quote box (x=514..1240, y=336..540)
    draw_rounded_box(draw, (514, 336, 1240, 540), fill=(9, 18, 28), outline=BORDER_TEAL, radius=5)
    draw.text((528, 346), scene["dialogue_label"], font=FONTS["pill"], fill=CYAN_DIM)
    quote = scene["quote"]
    chars_vis = int(len(quote) * min(1.0, t_sec / max(1.0, dur_sec * 0.68)))
    draw_wrapped_typewriter(draw, 528, 368, quote, 78, chars_vis, FONTS["body"], TEXT_MAIN, line_h=22)

    # Lower-right: Objective & Unlocks box (x=514..1240, y=552..634)
    draw_rounded_box(draw, (514, 552, 1240, 634), fill=(12, 25, 36), outline=BORDER_BRIGHT, radius=5)
    draw.text((528, 563), f"ROUTE:   {scene['route_text']}", font=FONTS["mono"], fill=CYAN)
    draw.text((528, 587), f"UNLOCKS: {scene['unlock_text']}", font=FONTS["mono"], fill=GREEN)
    draw.text((528, 610), f"NEW IN v{stats['pack_version']}: {scene['new_badge']}", font=FONTS["tiny"], fill=GOLD)

    draw_bottom_anchor_bar(draw, scene["anchors_done"], f"PACK v{stats['pack_version']} • LIVE")
    return img


def render_fleet_showcase(ship_assets, stats, t_sec, dur_sec, global_frame):
    """Dedicated 2x5 showcase where ALL 10 reworked ships spin live alongside
    their animated 55x30 combat captains!"""
    img = Image.new("RGB", (W, H), BG_DEEP)
    draw_starfield_bg(img, seed_offset=global_frame * 0.35)
    draw = ImageDraw.Draw(img)

    draw_header_bar(draw, "FLEET REWORK — 10 CUSTOM SHIPS & ANIMATED CAPTAINS", 2)

    cols, rows = 5, 2
    pad_x, pad_y = 14, 14
    card_w = (W - 44 - (cols - 1) * pad_x) // cols
    card_h = (H - 134 - (rows - 1) * pad_y) // rows

    for idx, (ship_dir, _prefix, title, role) in enumerate(FLEET_SHIPS):
        c = idx % cols
        r = idx // cols
        x0 = 22 + c * (card_w + pad_x)
        y0 = 64 + r * (card_h + pad_y)
        x1 = x0 + card_w
        y1 = y0 + card_h

        # Subtle highlight sweep across cards over time
        active_card = int((t_sec / max(0.1, dur_sec)) * 10) % 10
        border = CYAN if idx == active_card else BORDER_TEAL
        draw_rounded_box(draw, (x0, y0, x1, y1), fill=PANEL_BG, outline=border, width=2 if idx == active_card else 1, radius=7)

        # Header
        draw.text((x0 + 10, y0 + 10), title, font=FONTS["ship_name"], fill=GOLD if idx == active_card else TEXT_MAIN)
        draw.text((x0 + 10, y0 + 28), f"{ship_dir.upper()}", font=FONTS["tiny"], fill=CYAN_DIM)

        # Rotating ship sprite (centered upper-middle)
        sdata = ship_assets[ship_dir]
        hulls = sdata["hulls"]
        if hulls:
            hull = hulls[(global_frame // 2 + idx) % len(hulls)]
            hw, hh = hull.size
            scale = min(3, max(2, int(86 / max(1, max(hw, hh)))))
            hull_z = hull.resize((hw * scale, hh * scale), Image.Resampling.NEAREST)
            img.paste(hull_z, (x0 + card_w // 2 - hull_z.width // 2, y0 + 96 - hull_z.height // 2), hull_z)

        # Live animated combat captain window (2x = 110x60)
        cap_im = composite_captain(sdata["cap_frames"], global_frame + idx * 5)
        cap_z = cap_im.resize((110, 60), Image.Resampling.NEAREST)
        cx0 = x0 + card_w // 2 - 55
        cy0 = y0 + 154
        draw.rectangle([cx0 - 2, cy0 - 2, cx0 + 111, cy0 + 61], outline=BORDER_BRIGHT, width=1)
        img.paste(cap_z, (cx0, cy0))

        # Mechanic subtitle
        wrapped = textwrap.wrap(role, width=28)
        yy = y0 + 224
        for ln in wrapped[:2]:
            draw.text((x0 + 10, yy), ln, font=FONTS["tiny"], fill=GREEN if idx == active_card else TEXT_MUTED)
            yy += 15

    draw_bottom_anchor_bar(draw, 2, "TEST ALL 10 IN SUPER MELEE!")
    return img


def render_wave2_showcase(portraits, stats, t_sec, dur_sec, global_frame):
    """3-column Story Wave 2 showcase featuring the brand-new painted portraits
    for Echo Translator, Static Cultists, and Corrupted Relay Drones + Game Over rewrites."""
    img = Image.new("RGB", (W, H), BG_DEEP)
    draw_starfield_bg(img, seed_offset=global_frame * 0.28)
    draw = ImageDraw.Draw(img)

    draw_header_bar(draw, "STORY WAVE 2 — NEW FACTIONS & GAME OVER ENDINGS", 6)

    cards = [
        (
            "echo-translator",
            "ECHO TRANSLATOR",
            "talkingpet.txt • 112/112 Bespoke",
            "Fractured Precursor-era psychic relic in a brass containment ring. Argues from cargo bay 3 & shatters the Threshold cordon!",
            "\"CAPTAIN!! YOU'RE LEAVING MY RING BOLTED TO THE BOMB?!\"",
            GOLD,
        ),
        (
            "static-cultist",
            "STATIC CULTISTS",
            "umgah.txt • 85/85 Bespoke",
            "Signal scavengers in copper antenna crowns & oscilloscope goggles who wired the Echo Translator into a 50MW dish!",
            "\"FREE SKULL-ANTENNA SURGERY!! THE ULTIMATE GIFT!!\"",
            GREEN,
        ),
        (
            "relay-drone",
            "CORRUPTED RELAY DRONES",
            "probe.txt • 100% Dialogue + Art",
            "Bleed-warped Melnorme survey probes that leak eerie black-box fragments of vanished Drift worlds while chasing you!",
            "\"WE COME IN PEACE. [REPLICATION: 999% OVERFLOW]\"",
            CYAN,
        ),
    ]

    pad = 18
    cw = (W - 44 - 2 * pad) // 3
    y0, y1 = 66, 562
    active = int((t_sec / max(0.1, dur_sec)) * 3) % 3

    for i, (pkey, title, sub, desc, quote, accent) in enumerate(cards):
        x0 = 22 + i * (cw + pad)
        x1 = x0 + cw
        is_hi = (i == active)
        draw_rounded_box(draw, (x0, y0, x1, y1), fill=PANEL_BG,
                         outline=accent if is_hi else BORDER_TEAL, width=2 if is_hi else 1, radius=7)
        if pkey in portraits:
            port = portraits[pkey].resize((cw - 20, 210), Image.Resampling.LANCZOS)
            img.paste(port, (x0 + 10, y0 + 12))
            draw.rectangle([x0 + 10, y0 + 12, x1 - 10, y0 + 222], outline=accent if is_hi else BORDER_BRIGHT, width=2)

        draw.text((x0 + 14, y0 + 234), title, font=FONTS["hdr"], fill=accent)
        draw.text((x0 + 14, y0 + 258), sub, font=FONTS["tiny"], fill=TEXT_MUTED)

        yy = y0 + 284
        for ln in textwrap.wrap(desc, width=42)[:4]:
            draw.text((x0 + 14, yy), ln, font=FONTS["body"], fill=TEXT_MAIN)
            yy += 22

        draw_rounded_box(draw, (x0 + 12, y1 - 92, x1 - 12, y1 - 12), fill=(9, 17, 26), outline=BORDER_TEAL, radius=5)
        qy = y1 - 80
        for ln in textwrap.wrap(quote, width=38)[:3]:
            draw.text((x0 + 20, qy), ln, font=FONTS["mono"], fill=GOLD)
            qy += 20

    # Bottom banner for the 4 rewritten Game Over sequences
    draw_rounded_box(draw, (22, 574, W - 22, 646), fill=(16, 20, 32), outline=PURPLE, width=1, radius=6)
    draw.text((38, 586), "ALL 4 GAME OVER SEQUENCES REWRITTEN (ZERO VANILLA KOHR-AH TEXT):", font=FONTS["label"], fill=PURPLE)
    draw.text((38, 610),
              "• The Pale Silence (deathmarch.txt, 9 slides)   • Vanguard Lost (defeated.txt)   • Unanchored Core (suicide.txt)   • Cordon Quarantine (surrendered.txt)",
              font=FONTS["mono"], fill=TEXT_MAIN)

    draw_bottom_anchor_bar(draw, 5, f"PACK v{stats['pack_version']} • STORY WAVE 2")
    return img


SCENES = [
    {
        "type": "title",
        "dur": 5.5,
    },
    {
        "type": "tactical",
        "dur": 9.5,
        "header": "ACT I — THE LANTERN SANCTUARY & SCOUT CLENCH",
        "pill_idx": 0,
        "portrait": "laleel",
        "speaker": "Caretaker Laleel — The Lantern Waystation",
        "ship": "spathi",
        "wave_col": CYAN,
        "still_start": 165, "still_end": 160,
        "route": ["Lantern"],
        "focus_star": "Lantern",
        "dialogue_label": "STORY WAVE 1 — 100% BESPOKE OPENING BRIEFING",
        "quote": (
            "\"We have been flung forty thousand light-years from Sol into the Pale Drift. "
            "Human minds carry a fierce, chaotic static the Stillness cannot erase. "
            "Fire your Pale Door Key in HyperSpace for 3 fuel — and check Quiet Rim for Scout Clench!\""
        ),
        "route_text": "Dock at The Lantern (Lantern Prime) -> Swing by Quiet Rim for Scout Clench",
        "unlock_text": "Prototype Pale Door Key (3 fuel) + 2 Arilou Skiffs + Clench Eluder escort",
        "new_badge": "100% bespoke Caretaker Laleel & Scout Clench dialogue + custom Clench captain!",
        "anchors_done": 0,
    },
    {
        "type": "tactical",
        "dur": 9.5,
        "header": "TRADER KRELL — THE ELEVENTH RAINBOW WORLD",
        "pill_idx": 1,
        "portrait": "krell",
        "speaker": "Trader Krell — Stranded Melnorme Bridge-Ship",
        "ship": "melnorme",
        "wave_col": GOLD,
        "still_start": 160, "still_end": 152,
        "route": ["Lantern", "Krell"],
        "focus_star": "Krell",
        "dialogue_label": "STORY WAVE 1 — COMPLETE INTEL LEDGER (224/281 BESPOKE)",
        "quote": (
            "\"Two hundred thousand years ago, something Below pressed a single pale finger against "
            "QuasiSpace. The Precursors seeded ten Rainbow Beacons — and my encrypted Bridge chart "
            "reveals an Eleventh frequency pointing past the far rim of the Pale Drift.\""
        ),
        "route_text": "Trade Drift lifeform scans & Rainbow Beacons -> Buy Anchor intel & Precursor tech",
        "unlock_text": "Hellbore Cannons, Shiva Furnaces, Tracking Matrix & full Drift conspiracy archive",
        "new_badge": "All 11 alien dossiers, 4 deep history chapters & 13 tech blueprints rewritten!",
        "anchors_done": 1,
    },
    {
        "type": "fleet",
        "dur": 11.0,
    },
    {
        "type": "tactical",
        "dur": 9.0,
        "header": "ANCHORS 1–2 — ARILOU, ORZ & STILLNESS WARD",
        "pill_idx": 3,
        "portrait": "orz",
        "speaker": "Orz Unmasked — Smiling Reef (Below's Fingers)",
        "ship": "orz",
        "wave_col": PURPLE,
        "still_start": 150, "still_end": 120,
        "route": ["Lantern", "Arilou", "Penitent", "Orz"],
        "focus_star": "Orz",
        "dialogue_label": "QUASISPACE WEB & STILLNESS WARD ROUTE",
        "quote": (
            "\"Oh no, no! *Stillness* is the *Quiet Neighbor* down *Below* — very rude, eats all the *party*! "
            "Deliver the Penitent Anchor Core to Falayalaralfali for 1-fuel jumps & Flare Stabilizer, "
            "then claim the Stillness Ward near our Smiling Reef!\""
        ),
        "route_text": "Salvage Anchor Core -> Arilou at Falayalaralfali -> Stillness Ward near Smiling Reef",
        "unlock_text": "1-Fuel Pale Door Key + Precursor Flare Stabilizer + Stillness Ward",
        "new_badge": "Reworked twin-barrel Orz Nemesis + live animated iridescent Orz captain!",
        "anchors_done": 2,
    },
    {
        "type": "tactical",
        "dur": 9.0,
        "header": "ANCHOR 3 — ARCHIVIST VANCE & FARADAY CHAMBER ZERO",
        "pill_idx": 4,
        "portrait": "androsynth",
        "speaker": "Archivist Vance — Androsynth Echo Vault",
        "ship": "syreen",
        "wave_col": GREEN,
        "still_start": 120, "still_end": 95,
        "route": ["Lantern", "Vance", "Vault", "Vance"],
        "focus_star": "Vance",
        "dialogue_label": "STORY WAVE 1 — 100% BESPOKE VANCE + FARADAY CHAMBER ZERO",
        "quote": (
            "\"Locking the lead bulkhead... cutting lamps. Everything Below isn't empty space at all — "
            "it's a single vast ocean of attention. The Orz are its playful fingers, and the Stillness "
            "is what happens when it breathes IN. Take our Echo Shuttle and unseal the Stabilizer Vault.\""
        ),
        "route_text": "Echo Vault -> Verify Stabilizer Vault -> Return for Echo Shuttle -> Unseal Fleet",
        "unlock_text": "Androsynth Echo interceptors unlocked at Lantern Dockyard + Vault Anchor Seal",
        "new_badge": "Zero vanilla Syreen bleed-through — brand-new Faraday Chamber Zero black-box reveal!",
        "anchors_done": 3,
    },
    {
        "type": "tactical",
        "dur": 9.0,
        "header": "ANCHOR 4 — MYCELIDS, KORRAK & GREAT CHIME",
        "pill_idx": 5,
        "portrait": "veshari",
        "speaker": "The Veshari Bell-Makers — Harmonic Core",
        "ship": "utwig",
        "wave_col": GOLD,
        "still_start": 95, "still_end": 68,
        "route": ["Lantern", "Mycelid", "Korrak", "Veshari"],
        "focus_star": "Veshari",
        "dialogue_label": "THREE CHIME CRYSTALS & ALL 33 PLANETARY LOGS",
        "quote": (
            "\"Recover the Cracked Great Chime from the Mycelid Chorus, buy the Chime Sphere from "
            "Korrak Prime (2,500 RU), salvage the Crystal Spindle & Resonance Helix from the Drift's "
            "silent ruins — and let the Great Chime sing again to unlock the Precursor Harmonic Core!\""
        ),
        "route_text": "Mycelid Chorus -> Korrak Prime + Ruins -> Restore Great Chime -> Claim Harmonic Core",
        "unlock_text": "Veshari Resonators + Mycelid Spore-Pods + Precursor Harmonic Core",
        "new_badge": "All 33/33 planetary discovery ruins rewritten + Korrak slag shrapnel & furnace captain!",
        "anchors_done": 4,
    },
    {
        "type": "tactical",
        "dur": 9.5,
        "header": "FINALE — ARCHITECTS, PENITENTS & THE STILLNESS",
        "pill_idx": 6,
        "portrait": "stillness",
        "speaker": "The Stillness — Voice of Below (The Mirror Archive)",
        "ship": "kohrah",
        "wave_col": (255, 86, 138),
        "still_start": 68, "still_end": 22,
        "route": ["Lantern", "Architect", "Threshold"],
        "focus_star": "Threshold",
        "dialogue_label": "STORY WAVE 1 — 100% BESPOKE STILLNESS & IRON PENITENTS",
        "quote": (
            "\"Each floating shard of white glass in my Mirror Archive holds the erased name of a world "
            "we soothed. Half the Ur-Quan wept and surrendered their Excruciator agony to become our "
            "Void-Shards. Come then, loud spark — let us see if your Five Anchors can drown out Below!\""
        ),
        "route_text": "Wake Lattice Architects (Flare Stabilizer) -> Fuse Core -> Swear Penitent Oath -> Threshold",
        "unlock_text": "Amplified Vanguard + Architect Conduits + Penitent Anchorites -> Long Door Home!",
        "new_badge": "100% bespoke Stillness & Penitent philosophy + Void-Shard plasma disk rework!",
        "anchors_done": 5,
    },
    {
        "type": "wave2",
        "dur": 9.5,
    },
    {
        "type": "closing",
        "dur": 6.0,
    },
]


def build_video(out_path: Path):
    stats = collect_repo_stats()
    portraits = load_portraits()
    ship_assets = load_ship_assets()

    total_dur = sum(s["dur"] for s in SCENES)
    total_frames = int(round(total_dur * FPS))
    print(f"Generating {out_path.name} ({W}x{H} @ {FPS}fps, {total_dur:.1f}s / {total_frames} frames)...")
    print(f"  Repo stats: packVersion={stats['pack_version']}, {stats['rmp_count']} RMP overrides, "
          f"{stats['ship_count']} reworked ships/captains, {stats['bespoke_total']} bespoke lines, "
          f"{stats['lander_count']} lander logs")

    out_path.parent.mkdir(parents=True, exist_ok=True)

    # Atmospheric Pale Drift stereo synth soundtrack generated cleanly by ffmpeg:
    # Deep D2/A2/F3/A3 space-pad drone + shimmering QuasiSpace bell overtones + gentle pulse
    audio_expr_l = (
        "0.18*sin(2*PI*73.42*t)*(0.75+0.25*sin(2*PI*0.12*t))"
        "+0.12*sin(2*PI*110.0*t)*(0.7+0.3*cos(2*PI*0.09*t))"
        "+0.08*sin(2*PI*174.61*t)*(0.6+0.4*sin(2*PI*0.18*t))"
        "+0.06*sin(2*PI*220.0*t)*sin(2*PI*0.25*t)"
        "+0.05*sin(2*PI*587.33*t)*exp(-3*mod(t,4.5))"
        "+0.04*sin(2*PI*440.0*t)*exp(-2.5*mod(t+2.2,4.5))"
    )
    audio_expr_r = (
        "0.18*sin(2*PI*73.42*t)*(0.75+0.25*cos(2*PI*0.11*t))"
        "+0.12*sin(2*PI*110.4*t)*(0.7+0.3*sin(2*PI*0.08*t))"
        "+0.08*sin(2*PI*174.61*t)*(0.6+0.4*cos(2*PI*0.17*t))"
        "+0.06*sin(2*PI*261.63*t)*cos(2*PI*0.22*t)"
        "+0.05*sin(2*PI*659.25*t)*exp(-3*mod(t+1.4,4.5))"
        "+0.04*sin(2*PI*523.25*t)*exp(-2.5*mod(t+3.1,4.5))"
    )
    fade_out_start = max(0.5, total_dur - 2.0)

    cmd = [
        "ffmpeg", "-y", "-v", "warning",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
        "-f", "lavfi", "-i",
        f"aevalsrc='{audio_expr_l}|{audio_expr_r}':s=44100:d={total_dur:.2f},"
        f"lowpass=f=2400,afade=t=in:st=0:d=1.5,afade=t=out:st={fade_out_start:.2f}:d=2.0,volume=0.85",
        "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
        "-shortest", str(out_path),
    ]

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    global_frame = 0
    try:
        for scene in SCENES:
            n_frames = int(round(scene["dur"] * FPS))
            stype = scene["type"]
            for fi in range(n_frames):
                t_sec = fi / FPS
                if stype == "title":
                    frame = render_title_card(portraits, stats, t_sec, scene["dur"], closing=False)
                elif stype == "closing":
                    frame = render_title_card(portraits, stats, t_sec, scene["dur"], closing=True)
                elif stype == "fleet":
                    frame = render_fleet_showcase(ship_assets, stats, t_sec, scene["dur"], global_frame)
                elif stype == "wave2":
                    frame = render_wave2_showcase(portraits, stats, t_sec, scene["dur"], global_frame)
                else:
                    frame = render_tactical_scene(scene, portraits, ship_assets, stats, t_sec, scene["dur"], global_frame)
                proc.stdin.write(frame.tobytes())
                global_frame += 1
        proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"ffmpeg exited with code {ret}")
    except Exception:
        proc.kill()
        raise

    size_mb = out_path.stat().st_size / (1024 * 1024)
    print(f"  [OK] Wrote {out_path} ({size_mb:.2f} MB, {global_frame} frames)")
    return out_path, stats


def main():
    parser = argparse.ArgumentParser(description="Generate Beyond the Pale Door walkthrough & showcase MP4")
    parser.add_argument("--out", type=Path, default=None, help="Output .mp4 path")
    args = parser.parse_args()

    if args.out is None:
        stats = collect_repo_stats()
        today = datetime.date.today().isoformat()
        out_path = ROOT / f"Pale_Door_v{stats['pack_version']}_{today}.mp4"
    else:
        out_path = args.out

    build_video(out_path)


if __name__ == "__main__":
    main()
