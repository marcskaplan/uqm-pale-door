#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate a comprehensive 1280x720 @ 24fps walkthrough & visual QA showcase video
for UQM: Beyond the Pale Door (v0.32 — The Living Frontier & The Undertow)
directly from live repository assets.

Automatically pulls:
- Current packVersion & metadata from public/addons.json
- Current RMP override count from addon-src/pale-door/pale-door.rmp
- Bespoke dialogue, voice clip & planetary discovery log counts from scripts/story/
- All 14 custom 16-angle ship hulls, weapon/special projectiles, Super Melee icons,
  and animated 55x30 combat captains from addon-src/pale-door/base/ships/
- All 22 custom painted faction & character portraits from public/img/

Requires: Pillow (PIL) and ffmpeg on PATH.
"""

import argparse
import datetime
import json
import math
import subprocess
import sys
import textwrap
import zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
IMG_DIR = ROOT / "public" / "img"
SHIPS_DIR = ROOT / "addon-src" / "pale-door" / "base" / "ships"
RMP_PATH = ROOT / "addon-src" / "pale-door" / "pale-door.rmp"
ADDONS_JSON = ROOT / "public" / "addons.json"
VOICES_UQM = ROOT / "public" / "assets" / "pale-door-voices.uqm"

W, H = 1280, 720
FPS = 24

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
    ("kohrah",    "marauder",    "buzzsaw", "gas",       "Void-Shard",         "Void-disk + hush burst"),
    ("urquan",    "dreadnought", "fusion",  "fighter",   "Penitent Anchorite", "Twin plasma + 3-drone pods"),
    ("utwig",     "jugger",      "lance",   None,        "Veshari Resonator",  "Harmonic lances + shield"),
    ("druuge",    "mauler",      "cannon",  None,        "Korrak Dredger",     "Slag cannon + 3x shrapnel"),
    ("supox",     "blade",       "glob",    None,        "Mycelid Spore-Pod",  "Twin spore volleys + dodge"),
    ("syreen",    "penetrator",  "dagger",  None,        "Androsynth Echo",    "Phase stilettos + echo call"),
    ("chmmr",     "avatar",      "satellite", None,      "Architect Conduit",  "Prism beam + 4 satellites"),
    ("orz",       "nemesis",     "howitzer", None,       "Orz Nemesis",        "Rotating turret + boarders"),
    ("spathi",    "eluder",      "missile", "butt",      "Spathi Eluder",      "Blaster + 2x rear torpedoes"),
    ("melnorme",  "trader",      "pumpup",  "confuse",   "Melnorme Bridge",    "Charge plasma + EMP spin"),
    ("zoqfotpik", "stinger",     "spit",    "proboscis", "Whisper-Skiff",      "NEW v0.32 • Stealth dart + lash"),
    ("thraddash", "torch",       "horn",    "napalm",    "Torch-Cutter",       "NEW v0.32 • Plasma cutter + wake"),
    ("ilwrath",   "avenger",     "fire",    None,        "Null-Chime Skiff",   "NEW v0.32 • Phase cloak + chime"),
    ("yehat",     "terminator",  "missile", "shield",    "Arbiter Galleon",    "NEW v0.32 • Twin pulse + aegis"),
]

CAST_ROLES = [
    ("vanguard-damaged",   "Vindicator Flagship", "Custom-Named Hull"),
    ("lantern-station",    "The Lantern",         "AY 51725 Sanctuary"),
    ("laleel",             "Caretaker Laleel",    "Warden 04 • Summit"),
    ("arilou",             "Arilou Watchers",     "Falayalaralfali (QS)"),
    ("krell",              "Trader Krell",        "Deep-Rim Melnorme"),
    ("clench",             "Scout Clench",        "Quiet Rim • Eluders"),
    ("orz",                "The Orz",             "Orz Phase Key"),
    ("androsynth",         "Chief Vance",         "Abyssal Siphon"),
    ("mycelid",            "Mycelid Chorus",      "Rhyming Requiems"),
    ("korrak",             "Factor Krag",         "Section 4 Bleed-Off"),
    ("veshari",            "Cantor Sola",         "Bell-Spire • Core"),
    ("architect",          "Lattice Architects",  "Non-Destructive Fuse"),
    ("penitent",           "Warden Kael",         "20,000-Yr Cordon"),
    ("stillness",          "The Stillness",       "Voice of Below"),
    ("static-cultist",     "Null-Nine",           "White-Noise Lullaby"),
    ("relay-drone",        "Tally-Keeper 09",     "Five-Lamp Auditor"),
    ("taalo-korrath",      "Korrath (Taalo)",     "Resonance Stone"),
    ("precursor-vaelorr",  "Archon Vael-Orr",     "Last Precursor"),
    ("race-hollowed",      "Elder Mara",          "NEW v0.32 • Hollowed"),
    ("race-kesh",          "Captain Rask",        "NEW v0.32 • Kesh Clans"),
    ("race-exiles",        "Master Vex",          "NEW v0.32 • Exiles"),
    ("race-undertow",      "Magistrate Vero",     "NEW v0.32 • Undertow"),
    ("race-mirror-bridge", "Mirror Captain",      "NEW v0.32 • Bridge Link"),
    ("ending-precursor",   "Precursor Accord",    "4 Earned Endings"),
]

STARS = {
    "Lantern":    (0.52, 0.88, CYAN,   "Lantern (503.9:37.3)"),
    "Krell":      (0.49, 0.92, GOLD,   "Alpha Braidstar"),
    "Hollowed":   (0.22, 0.64, GREEN,  "Theta Lanthorn"),
    "Exiles":     (0.08, 0.50, PURPLE, "Epsilon Silverwing"),
    "Kesh":       (0.50, 0.25, AMBER,  "Epsilon Shifting"),
    "Taalo":      (0.19, 0.89, CYAN,   "Eta Ephemeris"),
    "Orz":        (0.24, 0.84, PURPLE, "Alpha Ephemeris"),
    "Vance":      (0.11, 0.72, GREEN,  "Threshold Key"),
    "Krag":       (0.38, 0.70, AMBER,  "Beta Smiling Reef"),
    "Cunning":    (0.58, 0.50, GREEN,  "Cunning"),
    "Veshari":    (0.64, 0.55, GOLD,   "Eta Longreach"),
    "Architect":  (0.74, 0.50, CYAN,   "Delta Lattice"),
    "Static":     (0.88, 0.60, AMBER,  "Beta Shoalstar"),
    "Mirror":     (0.16, 0.42, PINK,   "Alpha Plumbline"),
    "UnderSpace": (0.50, 0.36, PINK,   "11-Node Under-Space"),
}


def load_font(name, size):
    for p in (f"/usr/share/fonts/truetype/dejavu/{name}", f"/usr/share/fonts/TTF/{name}"):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


FONTS = {
    "hero_title": load_font("DejaVuSans-Bold.ttf", 46),
    "hero_sub":   load_font("DejaVuSans.ttf", 19),
    "hero_tag":   load_font("DejaVuSansMono-Bold.ttf", 14),
    "hdr":        load_font("DejaVuSans-Bold.ttf", 16),
    "pill":       load_font("DejaVuSansMono-Bold.ttf", 11),
    "label":      load_font("DejaVuSansMono-Bold.ttf", 12),
    "speaker":    load_font("DejaVuSans-Bold.ttf", 15),
    "body":       load_font("DejaVuSans.ttf", 14),
    "mono":       load_font("DejaVuSansMono.ttf", 12),
    "tiny":       load_font("DejaVuSansMono.ttf", 10),
    "ship_name":  load_font("DejaVuSans-Bold.ttf", 12),
}


def collect_repo_stats():
    addons = json.loads(ADDONS_JSON.read_text(encoding="utf-8"))
    pack_ver = addons.get("paleDoorPack", {}).get("packVersion", 52)
    rmp_count = 0
    if RMP_PATH.exists():
        for line in RMP_PATH.read_text(encoding="utf-8").splitlines():
            s = line.strip()
            if s and not s.startswith("#") and "=" in s:
                rmp_count += 1

    voice_clips = 1807
    if VOICES_UQM.exists():
        with zipfile.ZipFile(VOICES_UQM, "r") as zf:
            voice_clips = sum(1 for n in zf.namelist() if n.endswith(".ogg"))

    sys.path.insert(0, str(ROOT / "scripts"))
    from story import world
    lander_count = len(world.LANDER_TEXT_OVERRIDES)

    return {
        "release": "v0.32",
        "pack_version": pack_ver,
        "rmp_count": rmp_count,
        "lander_count": lander_count,
        "voice_clips": voice_clips,
        "voice_roles": 24,
        "ship_count": len(FLEET_SHIPS),
        "us_nodes": 11,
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

    pills = ["24 ROLES", "14 SHIPS", "COMBAT", "CAMPAIGN", "FRONTIER", "UNDER-SPACE", "4 ENDINGS"]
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


def draw_bottom_progress_bar(draw, completed_stages, status_note):
    y0 = H - 56
    draw.rectangle([0, y0, W, H], fill=(9, 17, 27))
    draw.line([(0, y0), (W, y0)], fill=BORDER_TEAL, width=1)
    draw.text((22, y0 + 20), "PALE DRIFT ARC", font=FONTS["label"], fill=TEXT_MUTED)

    stages = [
        "1. Lantern AY 51725",
        "2. Siphon & Lullaby",
        "3. Living Frontier",
        "4. Taalo & Mirror",
        "5. Under-Space Heart",
    ]
    x = 166
    for i, label in enumerate(stages):
        lit = (i + 1) <= completed_stages
        tw = 166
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
    draw.text((x0 + 14, y0 + 10), "SEED 215908 STARMAP (502 STARS)", font=FONTS["label"], fill=CYAN_DIM)
    draw.text((x1 - 155, y0 + 10), f"MORAL CLOCK: {int(still_radius)}", font=FONTS["tiny"], fill=PURPLE)

    for gx in range(1, 6):
        xx = x0 + int(mw * gx / 6)
        draw.line([(xx, y0 + 32), (xx, y1 - 30)], fill=(18, 34, 48), width=1)
    for gy in range(1, 5):
        yy = y0 + 32 + int((mh - 62) * gy / 5)
        draw.line([(x0 + 12, yy), (x1 - 12, yy)], fill=(18, 34, 48), width=1)

    def to_xy(key):
        nx, ny, _, _ = STARS[key]
        return (x0 + 24 + int(nx * (mw - 48)), y0 + 44 + int(ny * (mh - 84)))

    tx, ty = to_xy("Mirror")
    r_px = max(12, int(still_radius * 0.65))
    pulse = int(2 * math.sin(frame_idx * 0.25))
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.ellipse([tx - r_px - pulse, ty - r_px - pulse, tx + r_px + pulse, ty + r_px + pulse],
               fill=(132, 34, 146, 52), outline=(218, 92, 232, 210), width=2)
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
        if is_hi or key in route_keys or key in ("Lantern", "Mirror"):
            draw.text((sx + 8, sy - 6), label, font=FONTS["tiny"], fill=(255, 255, 255) if is_hi else TEXT_MUTED)

    draw.text((x0 + 14, y1 - 22), "3 REALMS: TRUESPACE • QUASISPACE • 11-NODE UNDER-SPACE", font=FONTS["tiny"], fill=CYAN_DIM)
    return draw


def draw_waveform(draw, box, frame_idx, color=CYAN):
    x0, y0, x1, y1 = box
    draw_rounded_box(draw, box, fill=(8, 16, 24), outline=BORDER_TEAL, radius=4)
    draw.text((x0 + 8, y0 + 5), "NEURAL AI VOICE LINK (48 KHZ)", font=FONTS["tiny"], fill=CYAN_DIM)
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
        tag = f"BEYOND THE PALE DOOR  •  {stats['release'].upper()} (PACK v{stats['pack_version']})  •  THE LIVING FRONTIER & THE UNDERTOW"
        draw.text((54, 332), tag, font=FONTS["hero_tag"], fill=CYAN)
        draw.text((54, 366), "The Ur-Quan Masters:", font=FONTS["hero_title"], fill=(255, 255, 255))
        draw.text((54, 422), "Beyond the Pale Door", font=FONTS["hero_title"], fill=CYAN)
        draw.text((56, 492),
                  "24 Voiced Roles (1,807 Clips)  •  14 Custom Ships & Captains  •  11-Node Under-Space  •  MegaMod HD",
                  font=FONTS["hero_sub"], fill=TEXT_MAIN)

        badges = [
            f"{stats['voice_roles']} Voiced Roles ({stats['voice_clips']:,} Clips)",
            f"{stats['ship_count']} Custom Ships & Captains",
            "11-Node Under-Space",
            "5 Lore Trails + 36 POIs",
            f"{stats['rmp_count']} RMP Overrides",
        ]
        bx = 56
        for b in badges:
            bw = int(draw.textlength(b, font=FONTS["pill"])) + 18
            draw_rounded_box(draw, [bx, 552, bx + bw, 582], fill=(12, 34, 48), outline=BORDER_BRIGHT, radius=5)
            draw.text((bx + 9, 560), b, font=FONTS["pill"], fill=GOLD)
            bx += bw + 10
        draw.text((56, 616), "Play free in your browser (MegaMod HD 1280x960):  https://uqm-web-new.web.app/?hd=1",
                  font=FONTS["mono"], fill=TEXT_MUTED)
    else:
        draw.text((56, 224), "FOUR EARNED ENDINGS  •  THREE-PAGE PROSE EPILOGUES", font=FONTS["hero_tag"], fill=GOLD)
        draw.text((56, 258), "Beyond the Pale Door v0.32", font=FONTS["hero_title"], fill=(255, 255, 255))
        draw.text((56, 320), f"Pack v{stats['pack_version']}  •  The Living Frontier & The Undertow  •  Arilou Year AY 51725",
                  font=FONTS["hero_sub"], fill=CYAN)

        summary = [
            "• 5 new animated & voiced roles: Elder Mara, Captain Rask, Master Vex, Magistrate Vero & Mirror Link",
            "• 14 custom 16-rotation combat ships + 4x HD sprites + 15-frame animated combat captains",
            "• 11-node Under-Space (Undertow Toll-Court, Drowned Fifth Lamp, Amber Graveyard & True Heart)",
            "• Mid-Game Second Hush Surge, Two-Bells Standing Wave (-1 Echo) & Open-Lantern Coalition Summit",
        ]
        yy = 382
        for s in summary:
            draw.text((58, yy), s, font=FONTS["body"], fill=TEXT_MAIN)
            yy += 28

        draw_rounded_box(draw, [56, 538, 612, 594], fill=(16, 62, 74), outline=CYAN, width=2, radius=8)
        draw.text((78, 558), "PLAY NOW:  https://uqm-web-new.web.app/?hd=1", font=FONTS["hdr"], fill=(255, 255, 255))

    fade = 1.0
    if t_sec < 0.7:
        fade = t_sec / 0.7
    elif dur_sec - t_sec < 0.7:
        fade = max(0.0, (dur_sec - t_sec) / 0.7)
    if fade < 0.99:
        img = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), img, fade)
    return img


def render_cast_gallery(portraits, stats, t_sec, dur_sec, global_frame):
    """6x4 full-cast gallery showcasing all 24 Pale Drift Codex roles & custom paintings."""
    img = Image.new("RGB", (W, H), BG_DEEP)
    draw_starfield_bg(img, seed_offset=global_frame * 0.25)
    draw = ImageDraw.Draw(img)

    draw_header_bar(draw, "ALL 24 VOICED PALE DRIFT ROLES — INCLUDING 5 NEW v0.32 FRONTIER FACTIONS", 0)

    cols, rows = 6, 4
    pad_x, pad_y = 10, 8
    cw = (W - 44 - (cols - 1) * pad_x) // cols
    ch = (H - 124 - (rows - 1) * pad_y) // rows
    hi_idx = int((t_sec / max(0.1, dur_sec)) * len(CAST_ROLES)) % len(CAST_ROLES)

    for idx, (pkey, name, tag) in enumerate(CAST_ROLES):
        c = idx % cols
        r = idx // cols
        x0 = 22 + c * (cw + pad_x)
        y0 = 56 + r * (ch + pad_y)
        x1, y1 = x0 + cw, y0 + ch
        is_new = "v0.32" in tag
        is_hi = (idx == hi_idx)
        outline = GOLD if is_new else (CYAN if is_hi else BORDER_TEAL)
        draw_rounded_box(draw, (x0, y0, x1, y1), fill=PANEL_BG, outline=outline, width=2 if (is_hi or is_new) else 1, radius=5)
        if pkey in portraits:
            port = portraits[pkey].resize((cw - 10, ch - 38), Image.Resampling.LANCZOS)
            img.paste(port, (x0 + 5, y0 + 5))
        draw.text((x0 + 6, y1 - 31), name, font=FONTS["ship_name"], fill=GOLD if is_new else TEXT_MAIN)
        draw.text((x0 + 6, y1 - 15), tag, font=FONTS["tiny"], fill=GREEN if is_new else TEXT_MUTED)

    draw_bottom_progress_bar(draw, 5, f"24 VOICED ROLES • {stats['voice_clips']:,} CLIPS")
    return img


def render_fleet_showcase(ship_assets, stats, t_sec, dur_sec, global_frame):
    """7x2 hangar where all 14 custom ships spin live beside their animated captains & melee icons."""
    img = Image.new("RGB", (W, H), BG_DEEP)
    draw_starfield_bg(img, seed_offset=global_frame * 0.35)
    draw = ImageDraw.Draw(img)

    draw_header_bar(draw, "14 BESPOKE 16-ROTATION COMBAT SHIPS & ANIMATED 55x30 CAPTAINS", 1)

    cols, rows = 7, 2
    pad_x, pad_y = 10, 12
    card_w = (W - 44 - (cols - 1) * pad_x) // cols
    card_h = (H - 132 - (rows - 1) * pad_y) // rows
    active_card = int((t_sec / max(0.1, dur_sec)) * len(FLEET_SHIPS)) % len(FLEET_SHIPS)

    for idx, (ship_dir, _prefix, _w, _s, title, role) in enumerate(FLEET_SHIPS):
        c = idx % cols
        r = idx // cols
        x0 = 22 + c * (card_w + pad_x)
        y0 = 60 + r * (card_h + pad_y)
        x1, y1 = x0 + card_w, y0 + card_h
        is_new = "v0.32" in role
        border = GOLD if is_new else (CYAN if idx == active_card else BORDER_TEAL)
        draw_rounded_box(draw, (x0, y0, x1, y1), fill=PANEL_BG, outline=border, width=2 if (idx == active_card or is_new) else 1, radius=6)
        draw.text((x0 + 8, y0 + 8), title, font=FONTS["ship_name"], fill=GOLD if is_new else TEXT_MAIN)
        draw.text((x0 + 8, y0 + 24), ship_dir.upper(), font=FONTS["tiny"], fill=CYAN_DIM)

        sdata = ship_assets[ship_dir]
        if sdata["melee_icon"] is not None:
            mi = sdata["melee_icon"].resize((24, 24), Image.Resampling.NEAREST)
            img.paste(mi, (x1 - 32, y0 + 7), mi)

        hulls = sdata["hulls"]
        if hulls:
            hull = hulls[(global_frame // 2 + idx) % len(hulls)]
            hw, hh = hull.size
            scale = min(3, max(2, int(74 / max(1, max(hw, hh)))))
            paste_centered(img, hull, x0 + card_w // 2, y0 + 92, scale=scale)

        cap_im = composite_captain(sdata["cap_frames"], global_frame + idx * 5)
        cap_z = cap_im.resize((110, 60), Image.Resampling.NEAREST)
        cx0 = x0 + card_w // 2 - 55
        cy0 = y0 + 150
        draw.rectangle([cx0 - 2, cy0 - 2, cx0 + 111, cy0 + 61], outline=BORDER_BRIGHT, width=1)
        img.paste(cap_z, (cx0, cy0))

        yy = y0 + 220
        for ln in textwrap.wrap(role, width=22)[:2]:
            draw.text((x0 + 8, yy), ln, font=FONTS["tiny"], fill=GREEN if is_new else TEXT_MUTED)
            yy += 14

    draw_bottom_progress_bar(draw, 2, "14 CUSTOM SHIPS • 4x HD READY")
    return img


def render_combat_weapons_demo(ship_assets, stats, t_sec, dur_sec, global_frame):
    """2x2 live simulated arena showcasing the 4 new v0.32 frontier ships & signature fleet duels!"""
    img = Image.new("RGB", (W, H), BG_DEEP)
    draw_starfield_bg(img, seed_offset=global_frame * 0.45)
    draw = ImageDraw.Draw(img)

    draw_header_bar(draw, "v0.32 FRONTIER FLEET DUELS — NEW SHIPS, WEAPONS & CAPTAIN SYNC", 2)

    duels = [
        ("thraddash", "yehat",     "NEW: Kesh Torch-Cutter (Plasma + Wake)  vs  Undertow Arbiter Galleon (Pulse + Shield)"),
        ("ilwrath",   "zoqfotpik", "NEW: Exile Null-Chime Skiff (Cloak + Chime)  vs  Hollowed Whisper-Skiff (Dart + Lash)"),
        ("kohrah",    "urquan",    "Stillness Void-Shard (Void-Disk + Hush)  vs  Penitent Anchorite (Plasma + Drones)"),
        ("chmmr",     "druuge",    "Lattice Architect Conduit (Beam + Satellites)  vs  Korrak Dredger (Slag Shrapnel)"),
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

        if ls["hulls"]:
            paste_centered(img, ls["hulls"][4 % len(ls["hulls"])], lx, ly, scale=2)
        if rs["hulls"]:
            paste_centered(img, rs["hulls"][12 % len(rs["hulls"])], rx, ry, scale=2)

        phase = ((global_frame * 6 + idx * 45) % 240) / 240.0
        firing_l = (phase < 0.72)
        firing_r = (0.18 < phase < 0.90)
        special_l = (0.45 < phase < 0.85)
        special_r = (0.55 < phase < 0.95)

        if ls["weapons"] and firing_l:
            wx = lx + 30 + int((rx - lx - 60) * min(1.0, phase / 0.72))
            w_im = ls["weapons"][(global_frame // 2) % len(ls["weapons"])]
            paste_centered(img, w_im, wx, ly, scale=2)
            if left_k == "chmmr":
                draw.line([(lx + 24, ly), (rx - 22, ry)], fill=(165, 250, 255), width=3)
        if ls["specials"] and special_l:
            sp_l = ls["specials"][(global_frame // 2) % len(ls["specials"])]
            paste_centered(img, sp_l, lx - 26, ly, scale=2)

        if rs["weapons"] and firing_r:
            p2 = min(1.0, (phase - 0.18) / 0.72)
            wx2 = rx - 30 - int((rx - lx - 60) * p2)
            w2 = rs["weapons"][(global_frame // 2) % len(rs["weapons"])]
            paste_centered(img, w2, wx2, ry - 5, scale=2)
        if rs["specials"] and special_r:
            sp_im = rs["specials"][(global_frame // 2) % len(rs["specials"])]
            paste_centered(img, sp_im, rx, ry, scale=2)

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

    draw_bottom_progress_bar(draw, 3, "9 ACTIVE SPHERE FLEETS • SUPER MELEE READY")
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
    draw.text((528, 563), f"COORDS:  {scene['route_text']}", font=FONTS["mono"], fill=CYAN)
    draw.text((528, 587), f"PAYOFF:  {scene['unlock_text']}", font=FONTS["mono"], fill=GREEN)
    draw.text((528, 610), f"v0.32:   {scene['new_badge']}", font=FONTS["tiny"], fill=GOLD)

    draw_bottom_progress_bar(draw, scene["stage_done"], f"{stats['release'].upper()} • PACK v{stats['pack_version']}")
    return img


def render_v032_living_frontier(portraits, stats, t_sec, dur_sec, global_frame):
    """3-column v0.32 Living Frontier & Undertow Spotlight showcasing Mara, Vex, Vero & Mirror Link."""
    img = Image.new("RGB", (W, H), BG_DEEP)
    draw_starfield_bg(img, seed_offset=global_frame * 0.28)
    draw = ImageDraw.Draw(img)

    draw_header_bar(draw, "NEW IN v0.32 — THE LIVING FRONTIER, TWO BELLS & THE UNDERTOW COURT", 4)

    cards = [
        (
            "race-hollowed",
            "HEARTH-ELDER MARA",
            "Theta Lanthorn (201.1 : 304.3) • Whisper-Skiff",
            "First-Hush survivors & descendants of the Concord's chiselled Fifth Lamp. Recover their Drowned Fifth Lamp from Under-Space (US 628.0 : 496.0)!",
            "\"Six days before the First Hush dimmed our sun, an Arilou skiff folded its wings and left without warning.\"",
            GREEN,
        ),
        (
            "race-exiles",
            "EXILE MASTER VEX",
            "Epsilon Silverwing (025.0 : 458.3) • Null-Chime Skiff",
            "Cantor Sola's banished mentor tending the black Dampening Clapper. Reunite both bells at Eta Longreach for the -1 Echo Standing Wave!",
            "\"Wedded together, high bronze and dark counter-phase lock into a standing wave that leaks nothing Below.\"",
            CYAN,
        ),
        (
            "race-undertow",
            "MAGISTRATE VERO",
            "Undertow Toll-Court (US 368.0 : 492.0) • Arbiter Galleon",
            "Dimensional easement tribunal inside Under-Space holding Caretaker Laleel's notarized Subpoenaed Watch-Ledger on Order 44-Null!",
            "\"Under Article Nine of the Five-Lamp Easement Compact, your flagship holds diplomatic immunity in Below!\"",
            GOLD,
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
    draw.text((38, 586), "PLUS CAPTAIN RASK'S KESH SALVAGE CLANS, MIRROR LINK DEVICE & OPEN-LANTERN COALITION SUMMIT:", font=FONTS["label"], fill=PURPLE)
    draw.text((38, 610),
              "• Captain Rask (487.9:720.1)   • Mirror Link Bridge Channel & Amber Graveyard (US 384:576)   • Open-Lantern Summit (Mends 2 Cracked Bays!)",
              font=FONTS["mono"], fill=TEXT_MAIN)

    draw_bottom_progress_bar(draw, 4, f"v0.32 • 11-NODE UNDER-SPACE")
    return img


SCENES = [
    {"type": "title",    "dur": 5.5},
    {"type": "cast",     "dur": 9.5},
    {"type": "fleet",    "dur": 10.5},
    {"type": "combat",   "dur": 10.5},
    {
        "type": "tactical",
        "dur": 8.0,
        "header": "ACT I — THE LANTERN WAYSTATION (AY 51725) & CRACKED PRECURSOR BAYS",
        "pill_idx": 3,
        "portrait": "laleel",
        "speaker": "Caretaker Laleel — The Lantern Sanctuary (50,000+ Earth Years)",
        "ship": "spathi",
        "wave_col": CYAN,
        "still_start": 28, "still_end": 34,
        "route": ["Lantern", "Krell"],
        "focus_star": "Lantern",
        "dialogue_label": "CRATERIS TWIN RIFT ARRIVAL • SCRAMBLED CLOCK -> AY 51725",
        "player_prompt": "Our clocks scrambled coming through the Crateris rift — and eleven hull bays cracked.",
        "quote": (
            "\"Five Earth years since your Sa-Matra tore the outer *hinge*, Captain. Dock at our cradle to sync "
            "your bridge to Arilou Year AY 51725, mend your fractured Precursor bays, check Quiet Rim VI, "
            "and trade rare world surveys with the Deep-Rim Melnorme at supergiant suns.\""
        ),
        "route_text": "Lantern (503.9 : 37.3) -> Quiet Rim VI (Clench) -> Alpha Braidstar (486.1 : 26.2, Krell)",
        "unlock_text": "AY 51725 Clock Sync + Drift Refinery + 13 Melnorme Tech Tiers + 4 Swappable Hulls",
        "new_badge": "Open-Lantern Coalition Summit mends 2 cracked Precursor bays free of charge after the Surge!",
        "stage_done": 1,
    },
    {
        "type": "tactical",
        "dur": 8.0,
        "header": "THE SIPHON TRAIL — KRAG, NULL-NINE'S LULLABY, VESHARI & CHIEF VANCE",
        "pill_idx": 3,
        "portrait": "androsynth",
        "speaker": "Chief Researcher Vance — Androsynth Echo Vault (Faraday Zero)",
        "ship": "syreen",
        "wave_col": GREEN,
        "still_start": 34, "still_end": 44,
        "route": ["Lantern", "Krag", "Static", "Veshari", "Vance"],
        "focus_star": "Vance",
        "dialogue_label": "FIRST-HUSH BLACK-BOX DETECTIVE ARC & NON-DESTRUCTIVE CORE FUSION",
        "player_prompt": "We brought the Fatigue Black Boxes and the Orz Phase Key — can we descend Below?",
        "quote": (
            "\"Our oldest black box came from a crashed First-Hush Arilou watch-skiff: they saw the surge coming "
            "three centuries ago and kept silent so panic wouldn't wake Below. Step into Faraday Chamber Zero — "
            "we will forge the Abyssal Siphon for your descent into Under-Space!\""
        ),
        "route_text": "Beta Smiling Reef -> Beta Shoalstar -> Eta Longreach -> Delta Lattice -> Threshold Key",
        "unlock_text": "Peacefully Decoded Jammer + Fused Harmonic Core + Portal Spawner #2 (Abyssal Siphon)",
        "new_badge": "Reunite Master Vex's Dampening Clapper with Cantor Sola for the -1 Echo Two-Bells Wave!",
        "stage_done": 2,
    },
    {"type": "frontier", "dur": 10.5},
    {
        "type": "tactical",
        "dur": 8.5,
        "header": "LIVING TAALO, 20,000-YR UR-QUAN CORDON & CAPTAIN RASK'S KESH CLANS",
        "pill_idx": 4,
        "portrait": "race-kesh",
        "speaker": "Salvage Captain Rask — Kesh Salvage Clans (Epsilon Shifting)",
        "ship": "thraddash",
        "wave_col": AMBER,
        "still_start": 44, "still_end": 30,
        "route": ["Taalo", "Cunning", "Hollowed", "Kesh"],
        "focus_star": "Kesh",
        "dialogue_label": "NEW IN v0.32 — VOICED KESH SALVAGE DIPLOMACY & PENITENT REDEPLOYMENT",
        "player_prompt": "The Tally says you welded forty-seven brass acoustic citations onto your bridge!",
        "quote": (
            "\"Free bronze armor plating, Captain! Sign a Frontier Salvage Pact with my cutters — we'll leave "
            "Elder Mara's Hollowed ice-domes untouched, turn over our First-Hush Requiems, and put two "
            "Torch-Cutters right on your wing while Warden Kael's dreadnoughts hold Alpha Plumbline!\""
        ),
        "route_text": "Eta Ephemeris (174.0:42.3) -> Cunning (570.8:460.4) -> Epsilon Shifting (487.9:720.1)",
        "unlock_text": "Taalo Stone (-2 Echo) + Cunning Rekindled (-1 Echo) + Penitent Cordon + Kesh Torch-Cutters",
        "new_badge": "Penitent Cordon & Two-Bells Wave physically blunt the Mid-Game Second Hush Surge!",
        "stage_done": 3,
    },
    {
        "type": "tactical",
        "dur": 8.5,
        "header": "MIRROR LINK BRIDGE CHANNEL & 11-NODE UNDER-SPACE",
        "pill_idx": 5,
        "portrait": "race-mirror-bridge",
        "speaker": "The Mirror Captain — Phase-Silver Bridge Channel & Amber Graveyard",
        "ship": "yehat",
        "wave_col": PURPLE,
        "still_start": 30, "still_end": 22,
        "route": ["Mirror", "UnderSpace"],
        "focus_star": "UnderSpace",
        "dialogue_label": "NEW IN v0.32 — MIRROR LINK DEVICE, AMBER GRAVEYARD & ARCHON VAEL-ORR",
        "player_prompt": "Tell me everything: what really broke us in your first timeline?",
        "quote": (
            "\"I fought the Drift like a second Ur-Quan war — bolted on loud cannons, skipped Cunning, and "
            "reached the Heart alone while nine suns went dark. Synchronize our timelines, visit Archon "
            "Vael-Orr at US 500:540, and hail me anytime on our private Mirror Link band.\""
        ),
        "route_text": "Alpha Plumbline (142.5:540.4) -> Toll-Court (US 368:492) -> Graveyard (US 384:576) -> Vael-Orr",
        "unlock_text": "Mirror Wingman + Mirror Link Transceiver + Drowned Fifth Lamp + Archon Vael-Orr's Chord",
        "new_badge": "Automatic bridge-to-bridge farewell with your Mirror right after breaking the 3rd Tether!",
        "stage_done": 4,
    },
    {
        "type": "tactical",
        "dur": 8.5,
        "header": "CLIMAX — TRUE THRESHOLD HEART PARLEY & 4 EARNED 3-PAGE EPILOGUES",
        "pill_idx": 6,
        "portrait": "stillness",
        "speaker": "The Voice of the Stillness — True Threshold Heart (US 500.0 : 615.0)",
        "ship": "kohrah",
        "wave_col": PINK,
        "still_start": 22, "still_end": 12,
        "route": ["Mirror", "UnderSpace", "Lantern"],
        "focus_star": "UnderSpace",
        "dialogue_label": "FACE-TO-FACE PHILOSOPHICAL PARLEY WITH BELOW & THE PRECURSOR ACCORD",
        "player_prompt": "Why try to hush two halves of the galaxy when living voices can harmonize?",
        "quote": (
            "\"For a quarter-million years your Precursors hammered sparks across our ceiling. Yet you come "
            "bearing Taalo stone, Vael-Orr's chord, two reconciled bells, and a twin willing to hold the "
            "Anchor Watch in amber peace. Choose how the Pale Door closes, Captain.\""
        ),
        "route_text": "3 Abyssal Tethers -> Mirror Pre-Heart Farewell -> True Threshold Heart (US 500.0 : 615.0)",
        "unlock_text": "Laleel's Seal • Krag's Bleed-Off • Static Lullaby • THE PRECURSOR ACCORD (3-Page Epilogues)",
        "new_badge": "3-page Dynamic Narrative Prose & Voyage Ledger reflecting all v0.32 factions & Requiems!",
        "stage_done": 5,
    },
    {"type": "closing",  "dur": 5.5},
]


def build_video(out_path: Path):
    stats = collect_repo_stats()
    portraits = load_portraits()
    ship_assets = load_ship_assets()

    total_dur = sum(s["dur"] for s in SCENES)
    total_frames = int(round(total_dur * FPS))
    print(f"Generating {out_path.name} ({W}x{H} @ {FPS}fps, {total_dur:.1f}s / {total_frames} frames)...")
    print(f"  Repo stats: {stats['release']} packVersion={stats['pack_version']}, {stats['rmp_count']} RMP overrides, "
          f"{stats['ship_count']} custom ships, {stats['voice_roles']} voices ({stats['voice_clips']} clips)")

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
                elif stype == "frontier":
                    frame = render_v032_living_frontier(portraits, stats, t_sec, scene["dur"], global_frame)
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
    parser = argparse.ArgumentParser(description="Generate comprehensive Beyond the Pale Door v0.32 walkthrough & QA MP4")
    parser.add_argument("--out", type=Path, default=None, help="Output .mp4 path")
    args = parser.parse_args()

    if args.out is None:
        stats = collect_repo_stats()
        today = datetime.date.today().isoformat()
        out_path = Path(f"/tmp/Pale_Door_v0_32_{today}.mp4")
    else:
        out_path = args.out

    build_video(out_path)


if __name__ == "__main__":
    main()
