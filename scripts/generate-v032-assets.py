#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate v0.32 ('The Living Frontier & The Undertow') custom artwork:
  1. 5 animated 4-frame (243x107 RGB) comm portraits + 640x360 web Codex JPEGs:
     - base/comm/zoqfotpik  <- Hearth-Elder Mara & The Hollowed (race-hollowed.jpg)
     - base/comm/thraddash  <- Salvage Captain Rask & Kesh Salvage Clans (race-kesh.jpg)
     - base/comm/ilwrath    <- Exile Master Vex & Bellwrights' Exiles (race-exiles.jpg)
     - base/comm/yehat      <- Magistrate Vero & The Undertow Court (race-undertow.jpg)
     - base/comm/shofixti   <- The Mirror Captain Bridge Channel (race-mirror-bridge.jpg)
  2. 4 bespoke 16-rotation combat ships, weapon effects, HUD/Melee icons, web Codex
     transparent ship PNGs, and 15-frame 55x30 animated 4-zone combat captains:
     - base/ships/zoqfotpik <- Hollowed *Whisper-Skiff*
     - base/ships/thraddash <- Kesh *Torch-Cutter*
     - base/ships/ilwrath   <- Bellwright Exile *Null-Chime Skiff*
     - base/ships/yehat     <- Undertow Court *Arbiter Galleon*
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageOps

ROOT = Path(__file__).resolve().parent.parent
ADDON_BASE = ROOT / "addon-src" / "pale-door" / "base"
ADDON_COMM = ADDON_BASE / "comm"
ADDON_SHIPS = ADDON_BASE / "ships"
IMG_DIR = ROOT / "public" / "img"

ARTIFACT_DIR = Path(
    "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/"
    "045a444e-8f20-4ccf-8bec-6179891f7ccb"
)

COMM_W, COMM_H = 243, 107
CAP_W, CAP_H = 55, 30
ZONE_TURN = (15, 0, 25, 18)
ZONE_THRUST = (0, 0, 15, 30)
ZONE_WEAPON = (40, 0, 15, 30)
ZONE_SPECIAL = (15, 18, 25, 12)


def clamp(v: float, lo: int = 0, hi: int = 255) -> int:
    return max(lo, min(hi, int(round(v))))


def find_latest_artifact(prefix: str) -> Path:
    matches = sorted(ARTIFACT_DIR.glob(f"{prefix}_*.jpg"))
    if not matches:
        raise FileNotFoundError(f"Missing generated artifact matching {prefix}_*.jpg in {ARTIFACT_DIR}")
    return matches[-1]


def crisp_alpha(im: Image.Image, threshold: int = 100) -> Image.Image:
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


def render_16_rotations(master_hi: Image.Image, target_w: int, target_h: int, alpha_thresh: int = 98):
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
    im0 = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    mw, mh = master_hi.size
    sc = min((size - 2) / mw, (size - 2) / mh)
    nw, nh = max(2, int(round(mw * sc))), max(2, int(round(mh * sc)))
    resized = crisp_alpha(master_hi.resize((nw, nh), Image.Resampling.LANCZOS), threshold=90)
    im0.paste(resized, ((size - nw) // 2, (size - nh) // 2), resized)

    im1 = im0.copy()
    px = im1.load()
    for y in range(size):
        for x in range(size):
            r, g, b, a = px[x, y]
            if a > 0:
                px[x, y] = (min(255, r + 45), min(255, g + 45), min(255, b + 45), 255)
    return [(im0, size // 2, size // 2), (im1, size // 2, size // 2)]


def make_melee_18(master_hi: Image.Image, size: int = 28):
    pair = make_icon_pair(master_hi, size)
    rots = render_16_rotations(master_hi, size - 2, size - 2, alpha_thresh=92)
    return pair + rots


def add_radial_glow(im: Image.Image, cx_frac: float, cy_frac: float, rad_frac: float, color: tuple, strength: float):
    out = im.copy().convert("RGB")
    px = out.load()
    w, h = out.size
    cx, cy = w * cx_frac, h * cy_frac
    rad = max(4.0, min(w, h) * rad_frac)
    for y in range(max(0, int(cy - rad * 1.4)), min(h, int(cy + rad * 1.4) + 1)):
        for x in range(max(0, int(cx - rad * 1.4)), min(w, int(cx + rad * 1.4) + 1)):
            d = math.hypot(x - cx, y - cy) / rad
            if d < 1.0:
                a = ((1.0 - d) ** 1.7) * strength
                r, g, b = px[x, y]
                px[x, y] = (
                    clamp(r + color[0] * a),
                    clamp(g + color[1] * a),
                    clamp(b + color[2] * a),
                )
    return out


def add_scanline_phase(im: Image.Image, phase: int, color: tuple, strength: float):
    out = im.copy().convert("RGB")
    px = out.load()
    w, h = out.size
    for y in range(h):
        wave = 0.5 + 0.5 * math.sin((y * 0.28) + phase * (math.pi / 2.0))
        a = wave * strength * (1.3 if (y + phase) % 4 == 0 else 0.35)
        for x in range(w):
            r, g, b = px[x, y]
            px[x, y] = (
                clamp(r + color[0] * a),
                clamp(g + color[1] * a),
                clamp(b + color[2] * a),
            )
    return out


def build_comm_portraits():
    specs = [
        {
            "slot": "zoqfotpik",
            "artifact_prefix": "hollowed_mara_portrait",
            "web_jpg": "race-hollowed.jpg",
            "glow_pt": (0.57, 0.73, 0.28),
            "glow_col": (255, 175, 72),
            "alt_ani": False,
            "scan": False,
        },
        {
            "slot": "thraddash",
            "artifact_prefix": "kesh_rask_portrait",
            "web_jpg": "race-kesh.jpg",
            "glow_pt": (0.48, 0.77, 0.26),
            "glow_col": (64, 224, 255),
            "alt_ani": False,
            "scan": False,
        },
        {
            "slot": "ilwrath",
            "artifact_prefix": "bellwright_vex_portrait",
            "web_jpg": "race-exiles.jpg",
            "glow_pt": (0.69, 0.52, 0.34),
            "glow_col": (165, 112, 245),
            "alt_ani": False,
            "scan": False,
        },
        {
            "slot": "yehat",
            "artifact_prefix": "undertow_vero_portrait",
            "web_jpg": "race-undertow.jpg",
            "glow_pt": (0.49, 0.30, 0.32),
            "glow_col": (236, 184, 255),
            "alt_ani": False,
            "scan": False,
        },
        {
            "slot": "shofixti",
            "artifact_prefix": "mirror_captain_visor",
            "web_jpg": "race-mirror-bridge.jpg",
            "glow_pt": (0.49, 0.43, 0.28),
            "glow_col": (235, 195, 120),
            "alt_ani": True,
            "scan": True,
        },
    ]

    IMG_DIR.mkdir(parents=True, exist_ok=True)
    for sp in specs:
        src_file = find_latest_artifact(sp["artifact_prefix"])
        master = Image.open(src_file).convert("RGB")
        # Save 640x360 web Codex & HD source thumbnail
        web_im = ImageOps.fit(master, (640, 360), method=Image.Resampling.LANCZOS, centering=(0.5, 0.38))
        web_im.save(IMG_DIR / sp["web_jpg"], "JPEG", quality=92)

        # Build 4-frame (243x107 RGB) SD comm animation
        sd_base = ImageOps.fit(master, (COMM_W, COMM_H), method=Image.Resampling.LANCZOS, centering=(0.5, 0.36))
        sd_base = ImageEnhance.Contrast(sd_base).enhance(1.06)

        out_dir = ADDON_COMM / sp["slot"]
        out_dir.mkdir(parents=True, exist_ok=True)
        gx, gy, gr = sp["glow_pt"]
        gcol = sp["glow_col"]
        strengths = [0.0, 0.14, 0.26, 0.12]
        ani_lines = []
        for idx, st in enumerate(strengths):
            fr = add_radial_glow(sd_base, gx, gy, gr, gcol, st) if st > 0 else sd_base.copy()
            if sp["scan"]:
                fr = add_scanline_phase(fr, idx, (148, 196, 255), 0.06 if idx == 0 else 0.11)
            fname = f"{sp['slot']}-{idx:03d}.png"
            fr.save(out_dir / fname, "PNG")
            ani_lines.append(f"{fname} -1 -1 0 0")
        ani_txt = "\n".join(ani_lines) + "\n"
        (out_dir / f"{sp['slot']}.ani").write_text(ani_txt, encoding="utf-8")
        if sp["alt_ani"]:
            (out_dir / f"{sp['slot']}-alt.ani").write_text(ani_txt, encoding="utf-8")
        print(f"  [OK] Comm portrait {sp['slot']} (243x107 x4) + public/img/{sp['web_jpg']}")


def draw_bar_gauge(img: Image.Image, x: int, y_bottom: int, width: int, height: int, level: float, fg_low, fg_high):
    d = ImageDraw.Draw(img)
    y_top = y_bottom - height + 1
    d.rectangle([x - 1, y_top - 1, x + width, y_bottom + 1], outline=(24, 28, 36), fill=(10, 12, 18))
    filled = int(round(height * level))
    for i in range(filled):
        yy = y_bottom - i
        t = i / max(1, height - 1)
        col = (
            clamp(fg_low[0] * (1 - t) + fg_high[0] * t),
            clamp(fg_low[1] * (1 - t) + fg_high[1] * t),
            clamp(fg_low[2] * (1 - t) + fg_high[2] * t),
        )
        d.line([(x, yy), (x + width - 1, yy)], fill=col)


def build_animated_captain(out_dir: Path, stem: str, web_jpg_name: str, accent_main, accent_alt):
    src = Image.open(IMG_DIR / web_jpg_name).convert("RGB")
    portrait = ImageOps.fit(src, (CAP_W, CAP_H), method=Image.Resampling.LANCZOS, centering=(0.5, 0.34))
    portrait = ImageEnhance.Contrast(portrait).enhance(1.16)

    def render_cap(turn=0, thrust=0, weapon=0, special=0):
        im = portrait.copy()
        d = ImageDraw.Draw(im)
        # Thrust gauge on left zone (0..14)
        draw_bar_gauge(im, 2, 27, 4, 20, 0.18 + 0.27 * thrust, (36, 90, 140), accent_main)
        if thrust > 0:
            d.ellipse([7, 18 - thrust * 3, 12, 23 - thrust * 3], fill=accent_main)
        # Turn chevron in top-center zone (15..39, 0..17)
        if turn < 0:
            off = abs(turn) * 2
            d.polygon([(20 - off, 5), (25 - off, 2), (25 - off, 8)], fill=accent_main)
        elif turn > 0:
            off = turn * 2
            d.polygon([(35 + off, 5), (30 + off, 2), (30 + off, 8)], fill=accent_main)
        # Weapon reticle on right zone (40..54)
        draw_bar_gauge(im, 49, 27, 4, 20, 0.15 + 0.28 * weapon, (110, 48, 36), accent_alt)
        if weapon > 0:
            r = 1 + weapon
            d.ellipse([44 - r, 8 - r, 44 + r, 8 + r], outline=accent_alt, fill=accent_main if weapon >= 2 else None)
        # Special resonance bar on bottom-center zone (15..39, 18..29)
        if special > 0:
            w_bar = 6 + special * 5
            d.rectangle([27 - w_bar // 2, 25, 27 + w_bar // 2, 28], fill=accent_alt, outline=accent_main)
        return im

    base_im = render_cap()
    zones = {
        "turn": [render_cap(turn=-2), render_cap(turn=-1), render_cap(turn=0), render_cap(turn=1), render_cap(turn=2)],
        "thrust": [render_cap(thrust=1), render_cap(thrust=2), render_cap(thrust=3)],
        "weapon": [render_cap(weapon=1), render_cap(weapon=2), render_cap(weapon=3)],
        "special": [render_cap(special=1), render_cap(special=2), render_cap(special=3)],
    }

    out_dir.mkdir(parents=True, exist_ok=True)
    ani_lines = []
    base_im.save(out_dir / f"{stem}-000.png", "PNG")
    ani_lines.append(f"{stem}-000.png -1 1 0 0")
    idx = 1
    for (zx, zy, zw, zh), imgs in [
        (ZONE_TURN, zones["turn"]),
        (ZONE_THRUST, zones["thrust"]),
        (ZONE_WEAPON, zones["weapon"]),
        (ZONE_SPECIAL, zones["special"]),
    ]:
        for im in imgs:
            sub = im.crop((zx, zy, zx + zw, zy + zh))
            fname = f"{stem}-{idx:03d}.png"
            sub.save(out_dir / fname, "PNG")
            ani_lines.append(f"{fname} -1 1 {-zx} {-zy}")
            idx += 1
    (out_dir / f"{stem}.ani").write_text("\n".join(ani_lines) + "\n", encoding="utf-8")


# ==============================================================================
# 1. HOLLOWED *WHISPER-SKIFF* (base/ships/zoqfotpik)
# ==============================================================================
def draw_whisper_skiff_master() -> Image.Image:
    w, h = 144, 152
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = w // 2
    slate_dark = (28, 38, 52, 255)
    slate_mid = (58, 76, 98, 255)
    frost_hi = (146, 206, 238, 255)
    amber = (248, 178, 72, 255)
    amber_core = (255, 236, 168, 255)

    # Frosted crescent stealth wings
    for s in (-1, 1):
        wing = [
            (cx + s * 10, 26),
            (cx + s * 56, 78),
            (cx + s * 62, 118),
            (cx + s * 32, 108),
            (cx + s * 14, 126),
        ]
        d.polygon(wing, fill=slate_mid, outline=slate_dark, width=3)
        d.line([(cx + s * 16, 38), (cx + s * 52, 86)], fill=frost_hi, width=2)

    # Central stealth hull + thermal lance prow
    hull = [(cx, 6), (cx + 20, 46), (cx + 18, 122), (cx, 138), (cx - 18, 122), (cx - 20, 46)]
    d.polygon(hull, fill=slate_dark, outline=frost_hi, width=2)
    # Shrouded Fifth-Lamp amber core
    d.polygon([(cx, 50), (cx + 12, 74), (cx, 98), (cx - 12, 74)], fill=amber, outline=amber_core, width=2)
    d.ellipse([cx - 5, 69, cx + 5, 79], fill=amber_core)
    # Forward thermal needle
    d.line([(cx, 4), (cx, 32)], fill=amber_core, width=3)
    return im


def build_whisper_skiff():
    out_dir = ADDON_SHIPS / "zoqfotpik"
    master = draw_whisper_skiff_master()
    master.resize((96, 96), Image.Resampling.LANCZOS).save(IMG_DIR / "ship-whisper-skiff.png", "PNG")

    save_ani_frames(out_dir, "stinger-big", render_16_rotations(master, 24, 24))
    save_ani_frames(out_dir, "stinger-med", render_16_rotations(master, 12, 12))
    save_ani_frames(out_dir, "stinger-sml", render_16_rotations(master, 7, 7, alpha_thresh=80))
    save_ani_frames(out_dir, "stinger-icons", make_icon_pair(master, 14))
    save_ani_frames(out_dir, "stinger-meleeicons", make_melee_18(master, 24))

    # Proboscis (16 rotations: close-range amber thermal lance)
    lance = Image.new("RGBA", (32, 64), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lance)
    dl.polygon([(16, 2), (22, 34), (16, 60), (10, 34)], fill=(255, 182, 68, 255), outline=(255, 242, 185, 255))
    save_ani_frames(out_dir, "proboscis-big", render_16_rotations(lance, 7, 14, alpha_thresh=70))
    save_ani_frames(out_dir, "proboscis-med", render_16_rotations(lance, 4, 7, alpha_thresh=65))
    save_ani_frames(out_dir, "proboscis-sml", render_16_rotations(lance, 3, 4, alpha_thresh=60))

    # Spit (13 frames: frost-amber flechette)
    for stem, sz in [("spit-big", 5), ("spit-med", 3), ("spit-sml", 2)]:
        frames = []
        for i in range(13):
            im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            col = (165, 232, 255, 255) if i % 2 == 0 else (255, 198, 92, 255)
            d.ellipse([0, 0, sz - 1, sz - 1], fill=col)
            frames.append((im, sz // 2, sz // 2))
        save_ani_frames(out_dir, stem, frames)

    build_animated_captain(out_dir, "stinger-cap", "race-hollowed.jpg", (138, 214, 248), (255, 184, 77))
    print("  [OK] Ship zoqfotpik -> Hollowed Whisper-Skiff")


# ==============================================================================
# 2. KESH *TORCH-CUTTER* (base/ships/thraddash)
# ==============================================================================
def draw_torch_cutter_master() -> Image.Image:
    w, h = 148, 148
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = w // 2
    rust_dark = (84, 46, 26, 255)
    scrap_mid = (158, 102, 54, 255)
    brass_hi = (232, 186, 96, 255)
    teal = (54, 212, 224, 255)
    flame = (255, 134, 44, 255)

    # Twin forward salvage jaws / cutting prongs
    for s in (-1, 1):
        jaw = [
            (cx + s * 14, 10),
            (cx + s * 34, 28),
            (cx + s * 46, 86),
            (cx + s * 22, 102),
            (cx + s * 12, 46),
        ]
        d.polygon(jaw, fill=scrap_mid, outline=rust_dark, width=3)
        d.line([(cx + s * 16, 14), (cx + s * 28, 44)], fill=brass_hi, width=3)
        # Side stabilizer fin
        d.polygon([(cx + s * 42, 74), (cx + s * 64, 108), (cx + s * 38, 114)], fill=rust_dark, outline=brass_hi, width=2)

    # Core scrap fuselage + oversized aft afterburner bell
    d.polygon([(cx, 26), (cx + 22, 56), (cx + 26, 118), (cx - 26, 118), (cx - 22, 56)], fill=rust_dark, outline=brass_hi, width=3)
    d.ellipse([cx - 12, 58, cx + 12, 82], fill=teal, outline=(215, 255, 255, 255), width=2)
    # Huge afterburner nozzle
    d.polygon([(cx - 20, 118), (cx + 20, 118), (cx + 14, 140), (cx - 14, 140)], fill=(48, 52, 60, 255), outline=flame, width=3)
    d.ellipse([cx - 10, 128, cx + 10, 142], fill=flame)
    return im


def build_torch_cutter():
    out_dir = ADDON_SHIPS / "thraddash"
    master = draw_torch_cutter_master()
    master.resize((96, 96), Image.Resampling.LANCZOS).save(IMG_DIR / "ship-torch-cutter.png", "PNG")

    save_ani_frames(out_dir, "torch-big", render_16_rotations(master, 24, 24))
    save_ani_frames(out_dir, "torch-med", render_16_rotations(master, 12, 12))
    save_ani_frames(out_dir, "torch-sml", render_16_rotations(master, 6, 6, alpha_thresh=78))
    save_ani_frames(out_dir, "torch-icons", make_icon_pair(master, 14))
    save_ani_frames(out_dir, "torch-meleeicons", make_melee_18(master, 24))

    # Horn projectile (16 rotations: cyan-core salvage plasma bolt)
    bolt = Image.new("RGBA", (28, 52), (0, 0, 0, 0))
    db = ImageDraw.Draw(bolt)
    db.polygon([(14, 2), (22, 24), (14, 48), (6, 24)], fill=(64, 224, 245, 255), outline=(255, 210, 110, 255), width=2)
    save_ani_frames(out_dir, "horn-big", render_16_rotations(bolt, 6, 11, alpha_thresh=70))
    save_ani_frames(out_dir, "horn-med", render_16_rotations(bolt, 4, 6, alpha_thresh=65))
    save_ani_frames(out_dir, "horn-sml", render_16_rotations(bolt, 3, 3, alpha_thresh=60))

    # Napalm wake (8 frames: roaring orange-cyan plasma torch cloud)
    for stem, sz in [("napalm-big", 9), ("napalm-med", 5), ("napalm-sml", 3)]:
        frames = []
        for i in range(8):
            im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            t = i / 7.0
            r_out = max(1, int(round((sz - 1) * (1.0 - 0.35 * t))))
            c_out = (255, clamp(165 - 90 * t), clamp(60 + 140 * t), 255)
            pad = (sz - r_out) // 2
            d.ellipse([pad, pad, pad + r_out, pad + r_out], fill=c_out)
            frames.append((im, sz // 2, sz // 2))
        save_ani_frames(out_dir, stem, frames)

    build_animated_captain(out_dir, "torch-cap", "race-kesh.jpg", (255, 162, 64), (72, 232, 255))
    print("  [OK] Ship thraddash -> Kesh Torch-Cutter")


# ==============================================================================
# 3. BELLWRIGHT EXILE *NULL-CHIME SKIFF* (base/ships/ilwrath)
# ==============================================================================
def draw_null_chime_master() -> Image.Image:
    w, h = 180, 164
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = w // 2
    obs = (28, 24, 42, 255)
    indigo = (66, 52, 108, 255)
    bronze = (176, 132, 78, 255)
    violet = (188, 126, 255, 255)
    pale = (238, 224, 255, 255)

    # Split tuning-fork bow prongs + swept cloaking bell-shroud wings
    for s in (-1, 1):
        wing = [
            (cx + s * 14, 8),
            (cx + s * 26, 16),
            (cx + s * 24, 58),
            (cx + s * 78, 114),
            (cx + s * 82, 144),
            (cx + s * 36, 126),
            (cx + s * 12, 140),
        ]
        d.polygon(wing, fill=indigo, outline=bronze, width=3)
        # Inner tuning slot
        d.line([(cx + s * 19, 16), (cx + s * 19, 82)], fill=violet, width=3)
        d.line([(cx + s * 28, 72), (cx + s * 70, 120)], fill=bronze, width=2)

    # Central split dampening bell chamber
    d.polygon([(cx - 12, 54), (cx + 12, 54), (cx + 18, 132), (cx - 18, 132)], fill=obs, outline=bronze, width=3)
    d.ellipse([cx - 12, 76, cx + 12, 100], fill=violet, outline=pale, width=2)
    # Split gap down center of bell
    d.rectangle([cx - 3, 22, cx + 3, 74], fill=(0, 0, 0, 0))
    return im


def build_null_chime():
    out_dir = ADDON_SHIPS / "ilwrath"
    master = draw_null_chime_master()
    master.resize((96, 96), Image.Resampling.LANCZOS).save(IMG_DIR / "ship-null-chime.png", "PNG")

    save_ani_frames(out_dir, "avenger-big", render_16_rotations(master, 36, 31))
    save_ani_frames(out_dir, "avenger-med", render_16_rotations(master, 18, 16))
    save_ani_frames(out_dir, "avenger-sml", render_16_rotations(master, 11, 9, alpha_thresh=80))
    save_ani_frames(out_dir, "avenger-icons", make_icon_pair(master, 16))
    save_ani_frames(out_dir, "avenger-meleeicons", make_melee_18(master, 30))

    # Fire wave (8 frames: violet-indigo counter-phase dampening pulse)
    for stem, sz in [("fire-big", 9), ("fire-med", 5), ("fire-sml", 3)]:
        frames = []
        for i in range(8):
            im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            t = i / 7.0
            c = (clamp(215 - 95 * t), clamp(145 - 80 * t), 255, 255)
            d.ellipse([0, 0, sz - 1, sz - 1], outline=c, fill=(88, 48, 148, 255) if sz >= 5 else c)
            frames.append((im, sz // 2, sz // 2))
        save_ani_frames(out_dir, stem, frames)

    build_animated_captain(out_dir, "avenger-cap", "race-exiles.jpg", (184, 130, 255), (218, 174, 106))
    print("  [OK] Ship ilwrath -> Bellwright Exile Null-Chime Skiff")


# ==============================================================================
# 4. UNDERTOW COURT *ARBITER GALLEON* (base/ships/yehat)
# ==============================================================================
def draw_arbiter_galleon_master(with_shield: bool = False) -> Image.Image:
    w, h = 160, 136
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = w // 2
    obs = (32, 24, 46, 255)
    gilt = (228, 184, 88, 255)
    gilt_hi = (255, 236, 168, 255)
    amethyst = (176, 98, 246, 255)

    if with_shield:
        d.ellipse([8, 6, w - 8, h - 6], fill=(116, 58, 188, 150), outline=gilt_hi, width=5)

    # Swept balance-scale judicial wings with twin forward edict lances
    for s in (-1, 1):
        wing = [
            (cx + s * 22, 16),
            (cx + s * 72, 68),
            (cx + s * 66, 104),
            (cx + s * 26, 92),
            (cx + s * 14, 114),
        ]
        d.polygon(wing, fill=obs, outline=gilt, width=4)
        # Forward twin cannon spire
        d.polygon([(cx + s * 26, 6), (cx + s * 32, 34), (cx + s * 20, 34)], fill=gilt_hi, outline=gilt)
        d.ellipse([cx + s * 42 - 6, 66, cx + s * 42 + 6, 78], fill=amethyst, outline=gilt_hi)

    # Central tribunal spire
    d.polygon([(cx, 12), (cx + 18, 48), (cx + 14, 118), (cx, 128), (cx - 14, 118), (cx - 18, 48)], fill=(52, 38, 76, 255), outline=gilt_hi, width=3)
    d.polygon([(cx, 38), (cx + 10, 62), (cx, 86), (cx - 10, 62)], fill=amethyst, outline=gilt_hi, width=2)
    return im


def build_arbiter_galleon():
    out_dir = ADDON_SHIPS / "yehat"
    master = draw_arbiter_galleon_master(with_shield=False)
    shield_master = crisp_alpha(draw_arbiter_galleon_master(with_shield=True), threshold=80)
    master.resize((96, 96), Image.Resampling.LANCZOS).save(IMG_DIR / "ship-arbiter-galleon.png", "PNG")

    save_ani_frames(out_dir, "terminator-big", render_16_rotations(master, 21, 16))
    save_ani_frames(out_dir, "terminator-med", render_16_rotations(master, 11, 8))
    save_ani_frames(out_dir, "terminator-sml", render_16_rotations(master, 6, 5, alpha_thresh=75))

    save_ani_frames(out_dir, "shield-big", render_16_rotations(shield_master, 24, 19, alpha_thresh=75))
    save_ani_frames(out_dir, "shield-med", render_16_rotations(shield_master, 15, 11, alpha_thresh=75))
    save_ani_frames(out_dir, "shield-sml", render_16_rotations(shield_master, 9, 7, alpha_thresh=70))

    save_ani_frames(out_dir, "terminator-icons", make_icon_pair(master, 14))
    save_ani_frames(out_dir, "terminator-meleeicons", make_melee_18(master, 22))

    # Missile (16 rotations: gilt-violet edict bolt)
    edict = Image.new("RGBA", (20, 32), (0, 0, 0, 0))
    de = ImageDraw.Draw(edict)
    de.polygon([(10, 2), (16, 16), (10, 30), (4, 16)], fill=(255, 224, 132, 255), outline=(196, 118, 255, 255))
    save_ani_frames(out_dir, "missile-big", render_16_rotations(edict, 4, 5, alpha_thresh=65))
    save_ani_frames(out_dir, "missile-med", render_16_rotations(edict, 3, 3, alpha_thresh=60))
    save_ani_frames(out_dir, "missile-sml", render_16_rotations(edict, 2, 2, alpha_thresh=55))

    build_animated_captain(out_dir, "terminator-cap", "race-undertow.jpg", (242, 198, 98), (196, 122, 255))
    print("  [OK] Ship yehat -> Undertow Court Arbiter Galleon")


def main():
    print("Generating v0.32 Living Frontier & Undertow portraits and ships...")
    build_comm_portraits()
    build_whisper_skiff()
    build_torch_cutter()
    build_null_chime()
    build_arbiter_galleon()
    print("[DONE] All v0.32 portraits and ship sprites generated.")


if __name__ == "__main__":
    main()
