#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate a comprehensive 1280x720 @ 24fps walkthrough & visual QA showcase video
for UQM: Beyond the Pale Door directly from live repository assets.

Automatically pulls:
- Current packVersion & metadata from public/addons.json
- Current RMP override count from addon-src/pale-door/pale-door.rmp
- Bespoke dialogue & planetary discovery log counts from scripts/story/
- Live 16-angle ship hulls, weapon/special projectiles, Super Melee icons, and
  custom animated 55x30 combat captains from addon-src/pale-door/base/ships/
- All 15 custom painted faction portraits from public/img/

Scenes (~116s total):
  1. Title Card (live build stats)
  2. Full 15-Faction Cast Gallery (Waves 1 & 2)
  3. 10-Ship Rework Hangar (spinning hulls + animated 55x30 captains + melee icons)
  4. Live 2x2 Combat & Weapons Demo (actual reworked projectiles + captain sync)
  5. Act I: Lantern Sanctuary & Scout Clench (StarMap + Wave 1 Q&A)
  6. Trader Krell & Eleventh Rainbow World (StarMap + Wave 1 Intel)
  7. Anchors 1-2: Arilou Watchers, Orz & Stillness Ward
  8. Anchor 3: Archivist Vance & Faraday Chamber Zero
  9. Anchor 4: Mycelids, Korrak & Veshari Great Chime
 10. Planetary Discovery Black-Box Archive (6 rewritten ruin logs from 33/33)
 11. Story Wave 2 Spotlight: Echo Translator, Static Cultists & Relay Drones
 12. Finale & Game Over Preview: Stillness Mirror Archive + The Pale Silence
 13. Closing Card

Requires: Pillow (PIL) and ffmpeg on PATH.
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
PINK = (255, 92, 142)
GREEN = (86, 224, 148)
TEXT_MAIN = (228, 240, 248)
TEXT_MUTED = (144, 176, 196)

FLEET_SHIPS = [
    ("kohrah",   "marauder",    "buzzsaw",   "gas",       "Void-Shard",         "Void-disk + plasma burst"),
    ("urquan",   "dreadnought", "fusion",    "fighter",   "Penitent Anchorite", "Twin plasma + 3-drone pods"),
    ("utwig",    "jugger",      "lance",     None,        "Veshari Resonator",  "Fast harmonic lances + shield"),
    ("druuge",   "mauler",      "cannon",    None,        "Korrak Dredger",     "Slag cannon + 3x shrapnel"),
    ("supox",    "blade",       "glob",      None,        "Mycelid Spore-Pod",  "Twin parallel spore volleys"),
    ("syreen",   "penetrator",  "dagger",    None,        "Androsynth Echo",    "Twin stilettos + echo call"),
    ("chmmr",    "avatar",      "satellite", None,        "Architect Conduit",  "Diamond laser + 4 satellites"),
    ("orz",      "nemesis",     "howitzer",  None,        "Orz Nemesis",        "Twin-barrel turret + marines"),
    ("spathi",   "eluder",      "missile",   "butt",      "Clench Eluder",      "Twin blasters + 2x rear torps"),
    ("melnorme", "trader",      "pumpup",    "confuse",   "Trader Krell",       "Rapid plasma pump + EMP"),
]

CAST_15 = [
    ("laleel",          "Caretaker Laleel",  "Lantern Hub • W1"),
    ("arilou",          "Arilou Watchers",   "QuasiSpace Key"),
    ("krell",           "Trader Krell",      "Intel & Tech • W1"),
    ("clench",          "Scout Clench",      "Quiet Rim • W1"),
    ("orz",             "Orz Unmasked",      "Smiling Reef"),
    ("androsynth",      "Archivist Vance",   "Faraday Zero • W1"),
    ("mycelid",         "Mycelid Chorus",    "Spore Archivists"),
    ("korrak",          "Korrak Syndicate",  "Slag & Chime"),
    ("veshari",         "The Veshari",       "Great Chime"),
    ("architect",       "Lattice Architects","Harmonic Forge"),
    ("penitent",        "Iron Penitents",   "3rd Doctrine • W1"),
    ("stillness",       "The Stillness",     "Mirror Archive • W1"),
    ("echo-translator", "Echo Translator",   "NEW ART • Wave 2"),
    ("static-cultist",  "Static Cultists",   "NEW ART • Wave 2"),
    ("relay-drone",     "Relay Drones",      "NEW ART • Wave 2"),
]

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
    "Threshold":   (0.32, 0.52, PINK,   "THE THRESHOLD"),
}


def load_font(name, size):
    for p in (f"/usr/share/fonts/truetype/dejavu/{name}", f"/usr/share/fonts/TTF/{name}"):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


FONTS = {
    "hero_title": load_font("DejaVuSans-Bold.ttf", 48),
    "hero_sub":   load_font("DejaVuSans.ttf", 20),
    "hero_tag":   load_font("DejaVuSansMono-Bold.ttf", 14),
    "hdr":        load_font("DejaVuSans-Bold.ttf", 16),
    "pill":       load_font("DejaVuSansMono-Bold.ttf", 11),
    "label":      load_font("DejaVuSansMono-Bold.ttf", 12),
    "speaker":    load_font("DejaVuSans-Bold.ttf", 15),
    "body":       load_font("DejaVuSans.ttf", 14),
    "mono":       load_font("DejaVuSansMono.ttf", 12),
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


def load_ani_frames(sdir: Path, ani_name: str, mode="RGBA"):
    frames = []
    ani_path = sdir / ani_name
    if not ani_path.exists():
        return frames
    for line in ani_path.read_text(encoding="utf-8").splitlines():
        parts = line.strip().split()
        if len(parts) >= 5:
            fp = sdir / parts[0]
            if fp.exists():
                frames.append((Image.open(fp).convert(mode), int(parts[3]), int(parts[4])))
    return frames


def load_ship_assets():
    assets = {}
    for ship_dir, prefix, weap, spec, title, role in FLEET_SHIPS:
        sdir = SHIPS_DIR / ship_dir
        hulls = [im for im, _, _ in load_ani_frames(sdir, f"{prefix}-big.ani", "RGBA")]
        weapons = [im for im, _, _ in load_ani_frames(sdir, f"{weap}-big.ani", "RGBA")] if weap else []
        specials = [im for im, _, _ in load_ani_frames(sdir, f"{spec}-big.ani", "RGBA")] if spec else []
        cap_frames = load_ani_frames(sdir, f"{prefix}-cap.ani", "RGB")
        melee_icon = None
        mp = sdir / f"{prefix}-meleeicons-000.png"
        if mp.exists():
            melee_icon = Image.open(mp).convert("RGBA")
        assets[ship_dir] = {
            "hulls": hulls,
            "weapons": weapons,
            "specials": specials,
            "cap_frames": cap_frames,
            "melee_icon": melee_icon,
            "title": title,
            "role": role,
        }
    return assets


def load_portraits():
    out = {}
    for p in IMG_DIR.glob("*.jpg"):
        out[p.stem] = Image.open(p).convert("RGB")
    return out


def composite_captain(cap_frames, tick, force_weapon=False, force_special=False):
    if not cap_frames or len(cap_frames) < 15:
        return Image.new("RGB", (55, 30), (15, 22, 34))
    canvas = cap_frames[0][0].copy()
    turn_seq = [3, 4, 5, 5, 4, 3, 2, 1, 1, 2]
    t_idx = turn_seq[(tick // 3) % len(turn_seq)]
    th_idx = 6 + ([0, 1, 2, 2, 1, 0][(tick // 4) % 6])
    wp_idx = 11 if force_weapon else (9 + ([0, 0, 1, 2, 2, 1, 0, 0][(tick // 3) % 8]))
    sp_idx = 14 if force_special else (12 + ([0, 0, 0, 1, 2, 2, 1, 0, 0, 0][(tick // 4) % 10]))
    for idx in (t_idx, th_idx, wp_idx, sp_idx):
        im, hx, hy = cap_frames[idx]
        canvas.paste(im, (-hx, -hy))
    return canvas


def draw_rounded_box(draw, box, fill, outline, width=1, radius=6):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def draw_starfield_bg(img, seed_offset=0.0):
    draw = ImageDraw.Draw(img)
    for i in range(145):
        x = int(((i * 7919 + 104729) % W + seed_offset * (1 + (i % 3))) % W)
        y = int((i * 3571 + 4219) % H)
        b = 55 + (i * 37) % 130
        draw.point((x, y), fill=(b, min(255, b + 15), min(255, b + 35)))
        if i % 11 == 0:
            draw.point((min(W - 1, x + 1), y), fill=(b // 2, b // 2, b))


def draw_header_bar(draw, title, active_idx):
    draw.rectangle([0, 0, W, 46], fill=(9, 17, 27))
    draw.line([(0, 46), (W, 46)], fill=BORDER_TEAL, width=1)
    draw.text((22, 14), title, font=FONTS["hdr"], fill=CYAN)

    pills = ["CAST", "FLEET", "COMBAT", "STORY W1", "RUINS", "WAVE 2", "FINALE"]
    px = W - 18
    for idx in range(len(pills) - 1, -1, -1):
        label = pills[idx]
        tw = int(draw.textlength(label, font=FONTS["pill"])) + 14
        px -= tw
        is_active = (idx == active_idx)
        is_done = (idx < active_idx)
        fill = (24, 78, 96) if is_active else ((16, 44, 52) if is_done else (14, 24, 36))
        outline = CYAN if is_active else (GREEN if is_done else BORDER_TEAL)
        tcol = (255, 255, 255) if is_active else (GREEN if is_done else TEXT_MUTED)
        draw_rounded_box(draw, [px, 11, px + tw, 35], fill=fill, outline=outline, radius=4)
        draw.text((px + 7, 16), label, font=FONTS["pill"], fill=tcol)
        px -= 5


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

    draw.text((W - 22 - int(draw.textlength(status_note, font=FONTS["pill"])), y0 + 20),
              status_note, font=FONTS["pill"], fill=GOLD)


def draw_starmap_panel(img, draw, box, still_radius, route_keys, progress, highlight_key, frame_idx):
    x0, y0, x1, y1 = box
    mw, mh = x1 - x0, y1 - y0
    draw_rounded_box(draw, box, fill=PANEL_BG, outline=BORDER_TEAL, width=1, radius=6)
    draw.text((x0 + 14, y0 + 10), "PALE DRIFT STARMAP", font=FONTS["label"], fill=CYAN_DIM)
    draw.text((x1 - 155, y0 + 10), f"STILLNESS: {int(still_radius)} RAD", font=FONTS["tiny"], fill=PURPLE)

    for gx in range(1, 6):
        xx = x0 + int(mw * gx / 6)
        draw.line([(xx, y0 + 32), (xx, y1 - 30)], fill=(18, 34, 48), width=1)
    for gy in range(1, 5):
        yy = y0 + 32 + int((mh - 62) * gy / 5)
        draw.line([(x0 + 12, yy), (x1 - 12, yy)], fill=(18, 34, 48), width=1)

    def to_xy(key):
        nx, ny, _, _ = STARS[key]
        return (x0 + 24 + int(nx * (mw - 48)), y0 + 44 + int(ny * (mh - 84)))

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


def draw_wrapped_typewriter(draw, x, y, text, max_chars, visible_chars, font, fill, line_h=20, max_lines=7):
    shown = text[:visible_chars]
    lines = []
    for para in shown.split("\n"):
        lines.extend(textwrap.wrap(para, width=max_chars) or [""])
    cy = y
    for i, ln in enumerate(lines[:max_lines]):
        suffix = "_" if (i == len(lines) - 1 and visible_chars < len(text)) else ""
        draw.text((x, cy), ln + suffix, font=font, fill=fill)
        cy += line_h


def paste_centered(img, sprite, cx, cy, scale=2):
    if sprite is None:
        return
    sw, sh = sprite.size
    z = sprite.resize((max(1, int(sw * scale)), max(1, int(sh * scale))), Image.Resampling.NEAREST)
    img.paste(z, (int(cx - z.width // 2), int(cy - z.height // 2)), z if z.mode == "RGBA" else None)


# ---------------------------------------------------------------------------
# Scene Renderers
# ---------------------------------------------------------------------------

def render_title_card(portraits, stats, t_sec, dur_sec, closing=False):
    img = Image.new("RGB", (W, H), BG_DEEP)
    zoom = 1.0 + 0.06 * (t_sec / max(0.1, dur_sec))
    zw, zh = int(W * zoom), int(H * zoom)
    hero_z = portraits["hero-pale-door"].resize((zw, zh), Image.Resampling.LANCZOS)
    cx, cy = (zw - W) // 2, (zh - H) // 2
    img.paste(hero_z.crop((cx, cy, cx + W, cy + H)), (0, 0))

    scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrim)
    for y in range(H):
        a = int(min(238, max(100, (y / H) * 245)))
        sd.line([(0, y), (W, y)], fill=(6, 12, 20, a))
    for x in range(W * 3 // 4):
        a = int(max(0, (1.0 - x / (W * 3 / 4)) * 195))
        sd.line([(x, 0), (x, H)], fill=(6, 12, 20, a))
    img = Image.alpha_composite(img.convert("RGBA"), scrim).convert("RGB")
    draw = ImageDraw.Draw(img)

    if not closing:
        tag = f"BEYOND THE PALE DOOR  •  PACK v{stats['pack_version']}  •  COMPREHENSIVE WALKTHROUGH & SHOWCASE"
        draw.text((54, 336), tag, font=FONTS["hero_tag"], fill=CYAN)
        draw.text((54, 368), "The Ur-Quan Masters:", font=FONTS["hero_title"], fill=(255, 255, 255))
        draw.text((54, 426), "Beyond the Pale Door", font=FONTS["hero_title"], fill=CYAN)
        draw.text((56, 496),
                  "15 Custom Factions  •  10 Reworked Ships & Combat Captains  •  Story Waves 1 & 2",
                  font=FONTS["hero_sub"], fill=TEXT_MAIN)

        badges = [
            "15 Painted Factions",
            f"{stats['ship_count']} Reworked Ships & Captains",
            f"{stats['bespoke_total']}+ Bespoke Lines",
            f"{stats['lander_count']}/{stats['lander_count']} Planetary Logs",
            f"{stats['rmp_count']} RMP Overrides",
        ]
        bx = 56
        for b in badges:
            bw = int(draw.textlength(b, font=FONTS["pill"])) + 20
            draw_rounded_box(draw, [bx, 554, bx + bw, 584], fill=(12, 34, 48), outline=BORDER_BRIGHT, radius=5)
            draw.text((bx + 10, 562), b, font=FONTS["pill"], fill=GOLD)
            bx += bw + 10
        draw.text((56, 618), "Play live in your browser (zero install):  https://uqm-web-new.web.app",
                  font=FONTS["mono"], fill=TEXT_MUTED)
    else:
        draw.text((56, 236), "THE LONG DOOR HOME AWAITS", font=FONTS["hero_tag"], fill=GOLD)
        draw.text((56, 270), "Beyond the Pale Door", font=FONTS["hero_title"], fill=(255, 255, 255))
        draw.text((56, 332), f"Pack v{stats['pack_version']}  •  Full 10-Ship Rework + Animated Captains + Story Waves 1 & 2",
                  font=FONTS["hero_sub"], fill=CYAN)

        summary = [
            f"• 10 reworked ships + live combat weapons + animated 55x30 combat captains (Arilou classic)",
            f"• 15 custom painted comm portraits (including Wave 2 Echo Translator, Static Cultists & Relay Drones)",
            f"• {stats['bespoke_total']}+ bespoke dialogue lines, 33/33 rewritten planetary discovery logs, 4 rewritten Game Overs",
            f"• Ready to play in Super Melee or Full Campaign right inside your browser!",
        ]
        yy = 392
        for s in summary:
            draw.text((58, yy), s, font=FONTS["body"], fill=TEXT_MAIN)
            yy += 28

        draw_rounded_box(draw, [56, 548, 536, 602], fill=(16, 62, 74), outline=CYAN, width=2, radius=8)
        draw.text((78, 566), "PLAY NOW:  https://uqm-web-new.web.app", font=FONTS["hdr"], fill=(255, 255, 255))

    fade = 1.0
    if t_sec < 0.7:
        fade = t_sec / 0.7
    elif dur_sec - t_sec < 0.7:
        fade = max(0.0, (dur_sec - t_sec) / 0.7)
    if fade < 0.99:
        img = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), img, fade)
    return img


def render_cast_gallery(portraits, stats, t_sec, dur_sec, global_frame):
    """3x5 full-cast gallery showcasing all 15 custom painted Pale Drift factions."""
    img = Image.new("RGB", (W, H), BG_DEEP)
    draw_starfield_bg(img, seed_offset=global_frame * 0.25)
    draw = ImageDraw.Draw(img)

    draw_header_bar(draw, "FULL PALE DRIFT CAST — ALL 15 CUSTOM PAINTED FACTIONS", 0)

    cols, rows = 5, 3
    pad_x, pad_y = 12, 10
    cw = (W - 44 - (cols - 1) * pad_x) // cols
    ch = (H - 126 - (rows - 1) * pad_y) // rows
    hi_idx = int((t_sec / max(0.1, dur_sec)) * 15) % 15

    for idx, (pkey, name, tag) in enumerate(CAST_15):
        c = idx % cols
        r = idx // cols
        x0 = 22 + c * (cw + pad_x)
        y0 = 60 + r * (ch + pad_y)
        x1, y1 = x0 + cw, y0 + ch
        is_w2 = "Wave 2" in tag
        is_hi = (idx == hi_idx)
        outline = GOLD if is_w2 else (CYAN if is_hi else BORDER_TEAL)
        draw_rounded_box(draw, (x0, y0, x1, y1), fill=PANEL_BG, outline=outline, width=2 if (is_hi or is_w2) else 1, radius=6)
        if pkey in portraits:
            port = portraits[pkey].resize((cw - 12, ch - 46), Image.Resampling.LANCZOS)
            img.paste(port, (x0 + 6, y0 + 6))
        draw.text((x0 + 8, y1 - 36), name, font=FONTS["ship_name"], fill=GOLD if is_w2 else TEXT_MAIN)
        draw.text((x0 + 8, y1 - 19), tag, font=FONTS["tiny"], fill=GREEN if is_w2 else TEXT_MUTED)

    draw_bottom_anchor_bar(draw, 5, "15 CUSTOM FACTIONS • 0 VANILLA")
    return img


def render_fleet_showcase(ship_assets, stats, t_sec, dur_sec, global_frame):
    """2x5 hangar where all 10 reworked ships spin live beside their animated captains & melee icons."""
    img = Image.new("RGB", (W, H), BG_DEEP)
    draw_starfield_bg(img, seed_offset=global_frame * 0.35)
    draw = ImageDraw.Draw(img)

    draw_header_bar(draw, "FLEET REWORK — 10 CUSTOM SHIPS, ICONS & ANIMATED CAPTAINS", 1)

    cols, rows = 5, 2
    pad_x, pad_y = 14, 14
    card_w = (W - 44 - (cols - 1) * pad_x) // cols
    card_h = (H - 134 - (rows - 1) * pad_y) // rows
    active_card = int((t_sec / max(0.1, dur_sec)) * 10) % 10

    for idx, (ship_dir, _prefix, _w, _s, title, role) in enumerate(FLEET_SHIPS):
        c = idx % cols
        r = idx // cols
        x0 = 22 + c * (card_w + pad_x)
        y0 = 64 + r * (card_h + pad_y)
        x1, y1 = x0 + card_w, y0 + card_h

        border = CYAN if idx == active_card else BORDER_TEAL
        draw_rounded_box(draw, (x0, y0, x1, y1), fill=PANEL_BG, outline=border, width=2 if idx == active_card else 1, radius=7)
        draw.text((x0 + 10, y0 + 10), title, font=FONTS["ship_name"], fill=GOLD if idx == active_card else TEXT_MAIN)
        draw.text((x0 + 10, y0 + 28), ship_dir.upper(), font=FONTS["tiny"], fill=CYAN_DIM)

        sdata = ship_assets[ship_dir]
        # Top-right custom Super Melee icon
        if sdata["melee_icon"] is not None:
            mi = sdata["melee_icon"].resize((28, 28), Image.Resampling.NEAREST)
            img.paste(mi, (x1 - 38, y0 + 8), mi)

        # Rotating ship hull
        hulls = sdata["hulls"]
        if hulls:
            hull = hulls[(global_frame // 2 + idx) % len(hulls)]
            hw, hh = hull.size
            scale = min(3, max(2, int(86 / max(1, max(hw, hh)))))
            paste_centered(img, hull, x0 + card_w // 2, y0 + 96, scale=scale)

        # Live animated 55x30 combat captain (2x = 110x60)
        cap_im = composite_captain(sdata["cap_frames"], global_frame + idx * 5)
        cap_z = cap_im.resize((110, 60), Image.Resampling.NEAREST)
        cx0 = x0 + card_w // 2 - 55
        cy0 = y0 + 154
        draw.rectangle([cx0 - 2, cy0 - 2, cx0 + 111, cy0 + 61], outline=BORDER_BRIGHT, width=1)
        img.paste(cap_z, (cx0, cy0))

        yy = y0 + 224
        for ln in textwrap.wrap(role, width=28)[:2]:
            draw.text((x0 + 10, yy), ln, font=FONTS["tiny"], fill=GREEN if idx == active_card else TEXT_MUTED)
            yy += 15

    draw_bottom_anchor_bar(draw, 2, "TEST ALL 10 IN SUPER MELEE!")
    return img


def render_combat_weapons_demo(ship_assets, stats, t_sec, dur_sec, global_frame):
    """2x2 live simulated Super Melee arena showing actual reworked ships firing
    their real reworked weapon & special sprites with synchronized combat captains!"""
    img = Image.new("RGB", (W, H), BG_DEEP)
    draw_starfield_bg(img, seed_offset=global_frame * 0.45)
    draw = ImageDraw.Draw(img)

    draw_header_bar(draw, "LIVE SUPER MELEE SHOWCASE — WEAPONS, SPECIALS & CAPTAIN SYNC", 2)

    duels = [
        ("kohrah",   "urquan",   "Void-Shard (Void-Disk + Plasma)  vs  Penitent Anchorite (Twin Plasma + Drones)"),
        ("druuge",   "utwig",    "Korrak Dredger (Slag + 3x Shrapnel)  vs  Veshari Resonator (Fast Lances)"),
        ("chmmr",    "orz",      "Architect Conduit (4 Satellites + Beam)  vs  Orz Nemesis (Twin-Barrel Turret)"),
        ("spathi",   "melnorme", "Clench Eluder (Blasters + 2x Rear Torps)  vs  Trader Krell (Pumpup + EMP)"),
    ]

    pad_x, pad_y = 18, 16
    aw = (W - 44 - pad_x) // 2
    ah = (H - 134 - pad_y) // 2

    for idx, (left_k, right_k, title) in enumerate(duels):
        c = idx % 2
        r = idx // 2
        x0 = 22 + c * (aw + pad_x)
        y0 = 62 + r * (ah + pad_y)
        x1, y1 = x0 + aw, y0 + ah

        draw_rounded_box(draw, (x0, y0, x1, y1), fill=(8, 14, 24), outline=BORDER_BRIGHT, width=1, radius=7)
        draw.rectangle([x0 + 1, y0 + 1, x1 - 1, y0 + 28], fill=(13, 25, 38))
        draw.text((x0 + 12, y0 + 8), title, font=FONTS["tiny"], fill=GOLD)

        # Arena space stars
        for si in range(28):
            sx = x0 + 10 + ((si * 211 + idx * 71 + global_frame * (1 + si % 2)) % (aw - 20))
            sy = y0 + 34 + ((si * 137 + idx * 43) % (ah - 108))
            draw.point((sx, sy), fill=(110, 140, 175))

        ls = ship_assets[left_k]
        rs = ship_assets[right_k]
        cy = y0 + 114
        lx = x0 + 130 + int(16 * math.sin(global_frame * 0.14 + idx))
        ly = cy + int(22 * math.cos(global_frame * 0.11 + idx))
        rx = x1 - 130 - int(16 * math.cos(global_frame * 0.13 + idx))
        ry = cy + int(22 * math.sin(global_frame * 0.12 + idx))

        # Ships facing right (frame 4) and left (frame 12) in UQM 16-angle order (0=up, 4=right, 12=left)
        if ls["hulls"]:
            paste_centered(img, ls["hulls"][4 % len(ls["hulls"])], lx, ly, scale=2)
        if rs["hulls"]:
            paste_centered(img, rs["hulls"][12 % len(rs["hulls"])], rx, ry, scale=2)

        # Real weapon sprites flying between ships!
        phase = ((global_frame * 6 + idx * 45) % 240) / 240.0
        firing_l = (phase < 0.72)
        firing_r = (0.18 < phase < 0.90)
        special_l = (0.45 < phase < 0.85)
        special_r = (0.55 < phase < 0.95)

        if ls["weapons"] and firing_l:
            wx = lx + 30 + int((rx - lx - 60) * min(1.0, phase / 0.72))
            w_im = ls["weapons"][(global_frame // 2) % len(ls["weapons"])]
            paste_centered(img, w_im, wx, ly, scale=2)
            # Extra visual flair for signature mechanics
            if left_k == "druuge" and phase > 0.56:
                # 3-way slag shrapnel burst!
                for ang in (-0.6, 0.0, 0.6):
                    dx = int(26 * math.cos(ang) * (phase - 0.56) * 5)
                    dy = int(26 * math.sin(ang) * (phase - 0.56) * 5)
                    draw.ellipse([wx + dx - 3, ly + dy - 3, wx + dx + 3, ly + dy + 3], fill=AMBER)
            elif left_k == "chmmr":
                # Diamond-cyan laser + 4 orbiting satellites!
                draw.line([(lx + 24, ly), (rx - 22, ry)], fill=(165, 250, 255), width=3)
                for sat_i in range(4):
                    a = global_frame * 0.18 + sat_i * (math.pi / 2)
                    sx = lx + int(42 * math.cos(a))
                    sy = ly + int(34 * math.sin(a))
                    paste_centered(img, ls["weapons"][sat_i % len(ls["weapons"])], sx, sy, scale=2)
            elif left_k == "spathi" and ls["specials"]:
                # Double rear homing torpedoes!
                bx = lx - 24 - int(48 * phase)
                paste_centered(img, ls["specials"][12 % len(ls["specials"])], bx, ly - 10, scale=2)
                paste_centered(img, ls["specials"][12 % len(ls["specials"])], bx, ly + 10, scale=2)

        if left_k == "kohrah" and ls["specials"] and special_l:
            # Expanding plasma hush-nova ring around Void-Shard!
            rad = int(18 + 38 * ((phase - 0.45) / 0.40))
            draw.ellipse([lx - rad, ly - rad, lx + rad, ly + rad], outline=PINK, width=2)
            paste_centered(img, ls["specials"][(global_frame // 2) % len(ls["specials"])], lx + rad, ly, scale=2)

        if rs["weapons"] and firing_r:
            p2 = min(1.0, (phase - 0.18) / 0.72)
            wx2 = rx - 30 - int((rx - lx - 60) * p2)
            w2 = rs["weapons"][(global_frame // 2) % len(rs["weapons"])]
            paste_centered(img, w2, wx2, ry - 6, scale=2)
            if right_k in ("urquan", "utwig", "orz"):
                paste_centered(img, w2, wx2, ry + 8, scale=2)
        if rs["specials"] and special_r:
            sp_im = rs["specials"][(global_frame // 2) % len(rs["specials"])]
            paste_centered(img, sp_im, rx - 36, ry - 26, scale=2)
            paste_centered(img, sp_im, rx - 36, ry + 26, scale=2)

        # Bottom synchronized animated combat captain strip (left captain & right captain!)
        strip_y = y1 - 68
        draw.line([(x0 + 6, strip_y - 4), (x1 - 6, strip_y - 4)], fill=BORDER_TEAL, width=1)
        cap_l = composite_captain(ls["cap_frames"], global_frame + idx * 3, force_weapon=firing_l, force_special=special_l)
        cap_r = composite_captain(rs["cap_frames"], global_frame + idx * 7, force_weapon=firing_r, force_special=special_r)
        img.paste(cap_l.resize((110, 60), Image.Resampling.NEAREST), (x0 + 12, strip_y))
        draw.rectangle([x0 + 11, strip_y - 1, x0 + 122, strip_y + 60], outline=CYAN, width=1)
        draw.text((x0 + 132, strip_y + 10), ls["title"], font=FONTS["ship_name"], fill=CYAN)
        draw.text((x0 + 132, strip_y + 30), "LIVE CAPTAIN SYNC", font=FONTS["tiny"], fill=TEXT_MUTED)

        img.paste(cap_r.resize((110, 60), Image.Resampling.NEAREST), (x1 - 122, strip_y))
        draw.rectangle([x1 - 123, strip_y - 1, x1 - 12, strip_y + 60], outline=GOLD, width=1)
        rtw = int(draw.textlength(rs["title"], font=FONTS["ship_name"]))
        draw.text((x1 - 132 - rtw, strip_y + 10), rs["title"], font=FONTS["ship_name"], fill=GOLD)
        draw.text((x1 - 132 - int(draw.textlength("LIVE CAPTAIN SYNC", font=FONTS["tiny"])), strip_y + 30),
                  "LIVE CAPTAIN SYNC", font=FONTS["tiny"], fill=TEXT_MUTED)

    draw_bottom_anchor_bar(draw, 3, "SUPER MELEE READY • ZERO HANG")
    return img


def render_tactical_scene(scene, portraits, ship_assets, stats, t_sec, dur_sec, global_frame):
    img = Image.new("RGB", (W, H), BG_DEEP)
    draw_starfield_bg(img, seed_offset=global_frame * 0.2)
    draw = ImageDraw.Draw(img)

    draw_header_bar(draw, scene["header"], scene["pill_idx"])

    progress = min(1.0, t_sec / max(1.0, dur_sec * 0.78))
    still_r = scene["still_start"] + (scene["still_end"] - scene["still_start"]) * progress
    draw = draw_starmap_panel(
        img, draw, (22, 62, 478, 648), still_r, scene["route"], progress, scene["focus_star"], global_frame
    )

    draw_rounded_box(draw, (496, 62, 1258, 648), fill=PANEL_BG, outline=BORDER_TEAL, radius=6)

    port = portraits[scene["portrait"]].resize((440, 244), Image.Resampling.LANCZOS)
    img.paste(port, (514, 78))
    draw.rectangle([514, 78, 954, 322], outline=BORDER_BRIGHT, width=2)
    draw.rectangle([516, 294, 952, 320], fill=(8, 16, 24))
    draw.text((526, 299), scene["speaker"], font=FONTS["speaker"], fill=GOLD)

    draw_rounded_box(draw, (970, 78, 1240, 244), fill=PANEL_ALT, outline=BORDER_TEAL, radius=5)
    sdata = ship_assets[scene["ship"]]
    draw.text((982, 86), f"SHIP: {sdata['title'].upper()}", font=FONTS["pill"], fill=CYAN)

    if sdata["hulls"]:
        hull = sdata["hulls"][(global_frame // 2) % len(sdata["hulls"])]
        hw, hh = hull.size
        scale = min(3, max(2, int(92 / max(1, max(hw, hh)))))
        paste_centered(img, hull, 970 + 68, 166, scale=scale)

    cap_im = composite_captain(sdata["cap_frames"], global_frame)
    cap_z = cap_im.resize((110, 60), Image.Resampling.NEAREST)
    cx0, cy0 = 1114, 124
    draw.rectangle([cx0 - 2, cy0 - 2, cx0 + 111, cy0 + 61], outline=BORDER_BRIGHT, width=1)
    img.paste(cap_z, (cx0, cy0))
    draw.text((cx0, cy0 + 66), "COMBAT CAPTAIN", font=FONTS["tiny"], fill=TEXT_MUTED)
    draw.text((982, 222), sdata["role"], font=FONTS["tiny"], fill=GOLD)

    draw_waveform(draw, (970, 254, 1240, 322), global_frame, color=scene.get("wave_col", CYAN))

    # Middle-right: Player Prompt + NPC Response exchange!
    draw_rounded_box(draw, (514, 336, 1240, 540), fill=(9, 18, 28), outline=BORDER_TEAL, radius=5)
    draw.text((528, 345), scene["dialogue_label"], font=FONTS["pill"], fill=CYAN_DIM)
    if scene.get("player_prompt"):
        draw.text((528, 366), f"> CAPTAIN: {scene['player_prompt']}", font=FONTS["mono"], fill=GOLD)
        q_y = 390
        max_l = 6
    else:
        q_y = 368
        max_l = 7
    quote = scene["quote"]
    chars_vis = int(len(quote) * min(1.0, t_sec / max(1.0, dur_sec * 0.68)))
    draw_wrapped_typewriter(draw, 528, q_y, quote, 80, chars_vis, FONTS["body"], TEXT_MAIN, line_h=21, max_lines=max_l)

    draw_rounded_box(draw, (514, 552, 1240, 634), fill=(12, 25, 36), outline=BORDER_BRIGHT, radius=5)
    draw.text((528, 563), f"ROUTE:   {scene['route_text']}", font=FONTS["mono"], fill=CYAN)
    draw.text((528, 587), f"UNLOCKS: {scene['unlock_text']}", font=FONTS["mono"], fill=GREEN)
    draw.text((528, 610), f"NEW IN v{stats['pack_version']}: {scene['new_badge']}", font=FONTS["tiny"], fill=GOLD)

    draw_bottom_anchor_bar(draw, scene["anchors_done"], f"PACK v{stats['pack_version']} • LIVE")
    return img


def render_planetary_logs_scene(stats, t_sec, dur_sec, global_frame):
    """2x3 Field Terminal Gallery showcasing 6 rewritten planetary discovery logs from all 33/33."""
    img = Image.new("RGB", (W, H), BG_DEEP)
    draw_starfield_bg(img, seed_offset=global_frame * 0.22)
    draw = ImageDraw.Draw(img)

    draw_header_bar(draw, "PLANETARY BLACK-BOX ARCHIVE — ALL 33/33 DISCOVERY LOGS REWRITTEN", 4)

    logs = [
        ("ANDROSYNTH ECHO BUNKER 01", "androsynth_ruins.txt", CYAN,
         "Lead-lined domes half-buried in ash. A scratched warning reads: 'DO NOT OPEN THE BLUE CHANNELS. BELOW LISTENS THROUGH CURIOSITY.'"),
        ("KORRAK DECOY BEACON", "burvixeseruins.txt", AMBER,
         "'THE KORRAK PLANTED A SCREAMING BEACON ON OUR MOON. VOID-SHARDS IN ORBIT. NO WEAPONS FIRED... ONLY A PALE HUSH FALLING THROUGH THE CEILING...'"),
        ("DEEP-CRUST SPORE CASING", "eggcase.txt", GREEN,
         "Diamond-hard fungal shell impervious to mantle magma. Isotopes match the crust fracture that destroyed First Haven — Vance needs this proof!"),
        ("IRON PENITENT OATH-STELE", "stele.txt", GOLD,
         "'We rejected both the Slave Shield and Eternal Cleansing. We chose the Third Doctrine: THE PATH OF THE ANCHOR. Until the Bleed is sealed, we hold Watch.'"),
        ("CLENCH'S REFUGE NOTE", "umgahcaster.txt", PURPLE,
         "'DEAR LOUD HUMANS: WE BOLTED OUR PLANET BEHIND TWELVE LAYERS OF STASIS GLASS! P.S. TAKE THIS STATIC-CULT PRANK CASTER FAR AWAY FROM US!'"),
        ("PALE DRIFT SILENT RUINS", "ruins.txt", PINK,
         "Weathered spires of pale glass beneath an alien sky. No scorch marks, no signs of war — only tables set for meals no one finished when Stillness took their names."),
    ]

    cols, rows = 3, 2
    pad_x, pad_y = 16, 16
    cw = (W - 44 - (cols - 1) * pad_x) // cols
    ch = (H - 136 - (rows - 1) * pad_y) // rows
    hi = int((t_sec / max(0.1, dur_sec)) * 6) % 6

    for i, (title, fname, col, body) in enumerate(logs):
        c, r = i % cols, i // cols
        x0 = 22 + c * (cw + pad_x)
        y0 = 64 + r * (ch + pad_y)
        x1, y1 = x0 + cw, y0 + ch
        draw_rounded_box(draw, (x0, y0, x1, y1), fill=PANEL_BG, outline=col if i == hi else BORDER_TEAL,
                         width=2 if i == hi else 1, radius=7)
        draw.rectangle([x0 + 1, y0 + 1, x1 - 1, y0 + 44], fill=(13, 24, 36))
        draw.text((x0 + 12, y0 + 8), title, font=FONTS["ship_name"], fill=col)
        draw.text((x0 + 12, y0 + 26), f"base/lander/energy/{fname}", font=FONTS["tiny"], fill=TEXT_MUTED)

        yy = y0 + 58
        for ln in textwrap.wrap(body, width=44)[:8]:
            draw.text((x0 + 14, yy), ln, font=FONTS["body"], fill=TEXT_MAIN)
            yy += 23

    draw_bottom_anchor_bar(draw, 4, "33/33 PLANETARY LOGS • 0 VANILLA")
    return img


def render_wave2_showcase(portraits, stats, t_sec, dur_sec, global_frame):
    """3-column Story Wave 2 showcase featuring the brand-new painted portraits
    for Echo Translator, Static Cultists, and Corrupted Relay Drones + Game Over rewrites."""
    img = Image.new("RGB", (W, H), BG_DEEP)
    draw_starfield_bg(img, seed_offset=global_frame * 0.28)
    draw = ImageDraw.Draw(img)

    draw_header_bar(draw, "STORY WAVE 2 — NEW FACTIONS, PORTRAITS & GAME OVER ENDINGS", 5)

    cards = [
        (
            "echo-translator",
            "ECHO TRANSLATOR",
            "talkingpet.txt • 112/112 Bespoke + NEW ART",
            "Fractured Precursor-era psychic eye inside a brass containment ring. Trash-talks from cargo bay 3 & shatters the Threshold cordon!",
            "\"CAPTAIN!! YOU'RE EJECTING AND LEAVING MY RING BOLTED TO THE BOMB?! HELP!!\"",
            GOLD,
        ),
        (
            "static-cultist",
            "STATIC CULTISTS",
            "umgah.txt • 85/85 Bespoke + NEW ART",
            "Eccentric signal scavengers in copper antenna crowns & oscilloscope goggles who wired the Echo Translator into a 50MW HyperWave dish!",
            "\"FREE SKULL-ANTENNA SURGERY!! THREE BRASS DIPOLES RIGHT ON YOUR FOREHEAD!!\"",
            GREEN,
        ),
        (
            "relay-drone",
            "CORRUPTED RELAY DRONES",
            "probe.txt • 100% Dialogue + NEW ART",
            "Bleed-warped Melnorme survey probes that leak chilling black-box fragments of vanished Drift worlds while hunting your alloy!",
            "\"WE COME IN PEACE. [BLACK-BOX: '...ELEVENTH BEACON LOCKED...'] [999%]\"",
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
        for ln in textwrap.wrap(desc, width=44)[:4]:
            draw.text((x0 + 14, yy), ln, font=FONTS["body"], fill=TEXT_MAIN)
            yy += 22

        draw_rounded_box(draw, (x0 + 12, y1 - 96, x1 - 12, y1 - 12), fill=(9, 17, 26), outline=BORDER_TEAL, radius=5)
        qy = y1 - 84
        for ln in textwrap.wrap(quote, width=40)[:3]:
            draw.text((x0 + 20, qy), ln, font=FONTS["mono"], fill=GOLD)
            qy += 21

    draw_rounded_box(draw, (22, 574, W - 22, 646), fill=(18, 16, 30), outline=PURPLE, width=1, radius=6)
    draw.text((38, 586), "ALL 4 GAME OVER SEQUENCES REWRITTEN (THE PALE SILENCE REPLACES VANILLA DEATH MARCH):", font=FONTS["label"], fill=PURPLE)
    draw.text((38, 610),
              "• The Pale Silence (deathmarch.txt, 9 slides)   • Vanguard Lost (defeated.txt)   • Unanchored Core (suicide.txt)   • Cordon Quarantine (surrendered.txt)",
              font=FONTS["mono"], fill=TEXT_MAIN)

    draw_bottom_anchor_bar(draw, 5, f"PACK v{stats['pack_version']} • STORY WAVE 2")
    return img


SCENES = [
    {"type": "title",  "dur": 5.5},
    {"type": "cast",   "dur": 9.5},
    {"type": "fleet",  "dur": 10.5},
    {"type": "combat", "dur": 11.0},
    {
        "type": "tactical",
        "dur": 8.5,
        "header": "ACT I — THE LANTERN SANCTUARY & SCOUT CLENCH",
        "pill_idx": 3,
        "portrait": "laleel",
        "speaker": "Caretaker Laleel — The Lantern Waystation",
        "ship": "spathi",
        "wave_col": CYAN,
        "still_start": 165, "still_end": 160,
        "route": ["Lantern"],
        "focus_star": "Lantern",
        "dialogue_label": "STORY WAVE 1 — 100% BESPOKE LALEEL & SCOUT CLENCH",
        "player_prompt": "Wait -- why did the Arilou really bring humanity through the Pale Door?",
        "quote": (
            "\"Something ancient -- the Stillness, the Voice of Below -- is bleeding into QuasiSpace. "
            "We brought humanity here because human minds carry a fierce, chaotic static Below cannot erase. "
            "Fire your Pale Door Key for 3 fuel -- and check Quiet Rim for Scout Clench!\""
        ),
        "route_text": "Dock at The Lantern (Lantern Prime) -> Swing by Quiet Rim for Scout Clench",
        "unlock_text": "Prototype Pale Door Key (3 fuel) + 2 Arilou Skiffs + Clench Eluder escort",
        "new_badge": "100% bespoke Caretaker Laleel & Scout Clench dialogue + custom Clench captain!",
        "anchors_done": 0,
    },
    {
        "type": "tactical",
        "dur": 8.5,
        "header": "TRADER KRELL — THE ELEVENTH RAINBOW WORLD",
        "pill_idx": 3,
        "portrait": "krell",
        "speaker": "Trader Krell — Stranded Melnorme Bridge-Ship",
        "ship": "melnorme",
        "wave_col": GOLD,
        "still_start": 160, "still_end": 150,
        "route": ["Lantern", "Krell"],
        "focus_star": "Krell",
        "dialogue_label": "STORY WAVE 1 — COMPLETE INTEL LEDGER (224/281 BESPOKE)",
        "player_prompt": "Sell me deep history: the Precursors, Below, and the Pale Door.",
        "quote": (
            "\"Two hundred thousand years ago, something Below pressed a single pale finger against "
            "QuasiSpace. The Precursors seeded ten Rainbow Beacons — and my encrypted Bridge chart "
            "reveals an Eleventh frequency pointing past the far rim of the Pale Drift.\""
        ),
        "route_text": "Trade Drift bio-scans & Rainbow Beacons -> Buy Anchor intel & Precursor blueprints",
        "unlock_text": "Hellbore Cannons, Shiva Furnaces, Tracking Matrix & full Drift conspiracy archive",
        "new_badge": "All 11 alien dossiers, 4 deep history chapters & 13 tech blueprints rewritten!",
        "anchors_done": 1,
    },
    {
        "type": "tactical",
        "dur": 8.0,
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
        "player_prompt": "Are the Orz causing the Still Zones and the Bleed?!",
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
        "dur": 8.5,
        "header": "ANCHOR 3 — ARCHIVIST VANCE & FARADAY CHAMBER ZERO",
        "pill_idx": 3,
        "portrait": "androsynth",
        "speaker": "Archivist Vance — Androsynth Echo Vault",
        "ship": "syreen",
        "wave_col": GREEN,
        "still_start": 120, "still_end": 95,
        "route": ["Lantern", "Vance", "Vault", "Vance"],
        "focus_star": "Vance",
        "dialogue_label": "STORY WAVE 1 — 100% BESPOKE VANCE + FARADAY CHAMBER ZERO",
        "player_prompt": "Why did we have to cut every light in the chamber just to watch a recording?",
        "quote": (
            "\"Everything Below isn't empty space at all — it's a single vast ocean of attention! "
            "The Orz are its playful fingers, and the Stillness is what happens when it breathes IN. "
            "Take our lead-shielded Echo Shuttle and unseal the Iron Penitent Stabilizer Vault.\""
        ),
        "route_text": "Echo Vault -> Verify Stabilizer Vault -> Return for Echo Shuttle -> Unseal Fleet",
        "unlock_text": "Androsynth Echo interceptors unlocked at Lantern Dockyard + Vault Anchor Seal",
        "new_badge": "Zero vanilla Syreen bleed-through — brand-new Faraday Chamber Zero black-box reveal!",
        "anchors_done": 3,
    },
    {
        "type": "tactical",
        "dur": 8.0,
        "header": "ANCHOR 4 — MYCELIDS, KORRAK & GREAT CHIME",
        "pill_idx": 3,
        "portrait": "veshari",
        "speaker": "The Veshari Bell-Makers — Harmonic Core",
        "ship": "utwig",
        "wave_col": GOLD,
        "still_start": 95, "still_end": 68,
        "route": ["Lantern", "Mycelid", "Korrak", "Veshari"],
        "focus_star": "Veshari",
        "dialogue_label": "THREE CHIME CRYSTALS & HARMONIC CORE",
        "player_prompt": "How do we restore the Great Chime and claim the Precursor Harmonic Core?",
        "quote": (
            "\"Take the Cracked Chime from the Mycelids, buy the Chime Sphere on Korrak Prime "
            "(2,500 RU), salvage the Crystal Spindle & Resonance Helix from the Drift's silent ruins — "
            "and let the Great Chime ring again to unlock the Precursor Harmonic Core!\""
        ),
        "route_text": "Mycelid Chorus -> Korrak Prime + Ruins -> Restore Great Chime -> Claim Harmonic Core",
        "unlock_text": "Veshari Resonators + Mycelid Spore-Pods + Precursor Harmonic Core",
        "new_badge": "Korrak Dredger slag shrapnel + Veshari fast harmonic lances + animated captains!",
        "anchors_done": 4,
    },
    {"type": "logs",   "dur": 9.0},
    {"type": "wave2",  "dur": 10.5},
    {
        "type": "tactical",
        "dur": 9.5,
        "header": "FINALE — ARCHITECTS, PENITENTS & THE STILLNESS",
        "pill_idx": 6,
        "portrait": "stillness",
        "speaker": "The Stillness — Voice of Below (The Mirror Archive)",
        "ship": "kohrah",
        "wave_col": PINK,
        "still_start": 68, "still_end": 18,
        "route": ["Lantern", "Architect", "Threshold"],
        "focus_star": "Threshold",
        "dialogue_label": "STORY WAVE 1 & 2 — STILLNESS REVELATION & THE THRESHOLD",
        "player_prompt": "Wait -- what you are doing to the Drift is wrong! Why do you do this thing?",
        "quote": (
            "\"Each shard of white glass in my Mirror Archive holds the erased name of a world we soothed. "
            "Half the Ur-Quan wept and surrendered their Excruciator agony to become our Void-Shards. "
            "Come then, loud spark — let us see whether your Five Anchors can drown out Below!\""
        ),
        "route_text": "Wake Lattice Architects -> Fuse Core -> Swear Penitent Oath / Echo Chord -> Threshold",
        "unlock_text": "Amplified Vanguard + Architect Conduits + Penitent Anchorites -> Long Door Home!",
        "new_badge": "100% bespoke Stillness & Penitent philosophy + 'The Pale Silence' Game Over rewrite!",
        "anchors_done": 5,
    },
    {"type": "closing", "dur": 5.5},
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
                elif stype == "cast":
                    frame = render_cast_gallery(portraits, stats, t_sec, scene["dur"], global_frame)
                elif stype == "fleet":
                    frame = render_fleet_showcase(ship_assets, stats, t_sec, scene["dur"], global_frame)
                elif stype == "combat":
                    frame = render_combat_weapons_demo(ship_assets, stats, t_sec, scene["dur"], global_frame)
                elif stype == "logs":
                    frame = render_planetary_logs_scene(stats, t_sec, scene["dur"], global_frame)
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
    parser = argparse.ArgumentParser(description="Generate comprehensive Beyond the Pale Door walkthrough & QA MP4")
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
