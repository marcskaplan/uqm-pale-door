#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate custom ship, weapon, special, and HUD/Melee icon sprites for all 10
reworked Pale Drift ships (every active ship except classic Arilou):
  1. Stillness Void-Shard  (kohrah)
  2. Penitent Anchorite    (urquan)
  3. Veshari Resonator     (utwig)
  4. Korrak Dredger        (druuge)
  5. Mycelid Spore-Pod     (supox)
  6. Androsynth Echo       (syreen)
  7. Architect Conduit     (chmmr)
  8. Orz Nemesis           (orz)
  9. Scout Clench Eluder   (spathi)
 10. Trader Krell Cruiser  (melnorme)

All sprites are rendered at 4x supersampling, rotated across UQM's 16 clockwise
headings (0 = North/Up, 22.5 deg steps), downsampled with binary alpha
thresholding (crisp pixel-accurate RGBA collision masks), and saved with `.ani`
files using `-2 -1` (native PNG RGBA alpha, no palette remapping).
"""

import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
ADDON_SHIPS = ROOT / "addon-src" / "pale-door" / "base" / "ships"


def crisp_alpha(im: Image.Image, threshold: int = 110) -> Image.Image:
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


def make_burst_frames(count: int, scale_factor: float, base_sz: float, step_sz: float, col_core, col_mid, col_outer):
    frames = []
    for step in range(count):
        sz = max(5, int(round((base_sz + step * step_sz) * scale_factor)))
        if sz % 2 == 0:
            sz += 1
        hi = sz * 4
        ex = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
        ed = ImageDraw.Draw(ex)
        c = hi / 2.0
        frac = step / max(1, count - 1)
        for r_i in range(8):
            ang = r_i * (math.pi / 4.0) + step * 0.22
            inner = hi * (0.08 + 0.22 * frac)
            outer = hi * (0.34 + 0.14 * frac)
            col = col_mid if step < count // 2 else col_outer
            ed.line(
                [(c + math.cos(ang) * inner, c + math.sin(ang) * inner),
                 (c + math.cos(ang) * outer, c + math.sin(ang) * outer)],
                fill=col,
                width=max(2, int(round((4.5 - frac * 2.0) * scale_factor))),
            )
        if frac < 0.7:
            cr = hi * (0.28 * (1.0 - frac * 0.6))
            ed.ellipse((c - cr, c - cr, c + cr, c + cr), fill=col_mid)
            if frac < 0.45:
                ed.ellipse((c - cr * 0.55, c - cr * 0.55, c + cr * 0.55, c + cr * 0.55), fill=col_core)
        out = crisp_alpha(ex.resize((sz, sz), Image.Resampling.LANCZOS), threshold=85)
        frames.append((out, sz // 2, sz // 2))
    return frames


def make_dart_16(scale_factor: float, base_w: float, base_h: float, col_outer, col_mid, col_core):
    mw, mh = 28, 64
    im = Image.new("RGBA", (mw, mh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = mw / 2.0
    d.polygon([(cx, 3), (cx + 10, 22), (cx + 7, mh - 10), (cx, mh - 2), (cx - 7, mh - 10), (cx - 10, 22)], fill=col_outer)
    d.polygon([(cx, 7), (cx + 6, 22), (cx + 4, mh - 14), (cx, mh - 6), (cx - 4, mh - 14), (cx - 6, 22)], fill=col_mid)
    d.polygon([(cx, 12), (cx + 3, 24), (cx + 2, mh - 20), (cx, mh - 12), (cx - 2, mh - 20), (cx - 3, 24)], fill=col_core)
    tw = max(3, int(round(base_w * scale_factor)))
    th = max(3, int(round(base_h * scale_factor)))
    return render_16_rotations(im, tw, th, alpha_thresh=85)


def make_icon_frame(master_hi: Image.Image, max_w: int, max_h: int, center_hotspot: bool = True):
    im = master_hi.copy()
    im.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
    im = crisp_alpha(im, threshold=90)
    if center_hotspot:
        return im, im.width // 2, im.height // 2
    return im, 0, 0


def build_ship_pack(
    ship_folder: str,
    hull_prefix: str,
    master_hi: Image.Image,
    big_dims: tuple[int, int],
    weapon_prefix: str | None = None,
    weapon_fn=None,
    special_prefix: str | None = None,
    special_fn=None,
):
    out_dir = ADDON_SHIPS / ship_folder
    out_dir.mkdir(parents=True, exist_ok=True)

    bw, bh = big_dims
    big_hull = render_16_rotations(master_hi, bw, bh, alpha_thresh=105)
    med_hull = render_16_rotations(master_hi, max(8, bw // 2), max(10, bh // 2), alpha_thresh=95)
    sml_hull = render_16_rotations(master_hi, max(5, bw // 4), max(6, bh // 4), alpha_thresh=85)

    save_ani_frames(out_dir, f"{hull_prefix}-big", big_hull)
    save_ani_frames(out_dir, f"{hull_prefix}-med", med_hull)
    sml_lines = save_ani_frames(out_dir, f"{hull_prefix}-sml", sml_hull)

    wpn_big = None
    if weapon_prefix and weapon_fn:
        wpn_big = weapon_fn(1.0)
        save_ani_frames(out_dir, f"{weapon_prefix}-big", wpn_big)
        save_ani_frames(out_dir, f"{weapon_prefix}-med", weapon_fn(0.55))
        save_ani_frames(out_dir, f"{weapon_prefix}-sml", weapon_fn(0.35))

    spc_big = None
    if special_prefix and special_fn:
        spc_big = special_fn(1.0)
        save_ani_frames(out_dir, f"{special_prefix}-big", spc_big)
        save_ani_frames(out_dir, f"{special_prefix}-med", special_fn(0.55))
        save_ani_frames(out_dir, f"{special_prefix}-sml", special_fn(0.35))

    # HUD Icons: frame 0 = 16x16 fleet icon, frame 1 = 34x38 info icon
    icon0 = make_icon_frame(master_hi, 16, 16, center_hotspot=False)
    icon1 = make_icon_frame(master_hi, 34, 38, center_hotspot=True)
    save_ani_frames(out_dir, f"{hull_prefix}-icons", [icon0, icon1])

    # Super Melee Icons: frame 0 = 31x31 picker icon, frame 1 = 8x8 pip, frames 2..17 = sml 0..15
    melee0 = make_icon_frame(master_hi, 31, 31, center_hotspot=True)
    melee1 = make_icon_frame(master_hi, 8, 8, center_hotspot=True)
    melee_lines = []
    for idx, (im, hx, hy) in enumerate([melee0, melee1]):
        fname = f"{hull_prefix}-meleeicons-{idx:03d}.png"
        im.save(out_dir / fname, "PNG")
        melee_lines.append(f"{fname} -2 -1 {hx} {hy}")
    melee_lines.extend(sml_lines)
    (out_dir / f"{hull_prefix}-meleeicons.ani").write_text("\n".join(melee_lines) + "\n", encoding="utf-8")

    print(f"  [ART] Generated {ship_folder} ({hull_prefix}, wpn={weapon_prefix}, spc={special_prefix})")
    return big_hull, wpn_big, spc_big


# =============================================================================
# 1. STILLNESS VOID-SHARD (kohrah)
# =============================================================================
def draw_void_shard_master() -> Image.Image:
    W, H = 128, 184
    cx, cy = W // 2, H // 2
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    left_wing = [(cx - 10, cy - 12), (cx - 46, cy + 16), (cx - 56, cy + 56),
                 (cx - 38, cy + 72), (cx - 26, cy + 42), (cx - 14, cy + 54), (cx - 8, cy + 28)]
    right_wing = [(W - x, y) for (x, y) in left_wing]
    d.polygon(left_wing, fill=(26, 24, 48, 255), outline=(140, 122, 195, 255))
    d.polygon(right_wing, fill=(26, 24, 48, 255), outline=(140, 122, 195, 255))

    left_facet = [(cx - 12, cy - 4), (cx - 40, cy + 20), (cx - 46, cy + 48), (cx - 28, cy + 32), (cx - 12, cy + 26)]
    right_facet = [(W - x, y) for (x, y) in left_facet]
    d.polygon(left_facet, fill=(56, 48, 96, 255))
    d.polygon(right_facet, fill=(56, 48, 96, 255))

    d.line([(cx - 14, cy + 4), (cx - 42, cy + 34), (cx - 48, cy + 58)], fill=(217, 70, 239, 255), width=4)
    d.line([(cx + 14, cy + 4), (cx + 42, cy + 34), (cx + 48, cy + 58)], fill=(217, 70, 239, 255), width=4)

    left_prong = [(cx - 10, cy + 14), (cx - 28, cy - 16), (cx - 24, cy - 58),
                  (cx - 12, cy - 84), (cx - 8, cy - 62), (cx - 14, cy - 30), (cx - 6, cy - 12)]
    right_prong = [(W - x, y) for (x, y) in left_prong]
    d.polygon(left_prong, fill=(38, 34, 68, 255), outline=(196, 168, 245, 255))
    d.polygon(right_prong, fill=(38, 34, 68, 255), outline=(196, 168, 245, 255))
    d.line([(cx - 12, cy - 78), (cx - 20, cy - 52), (cx - 12, cy - 22)], fill=(233, 213, 255, 255), width=3)
    d.line([(cx + 12, cy - 78), (cx + 20, cy - 52), (cx + 12, cy - 22)], fill=(233, 213, 255, 255), width=3)

    spine = [(cx, cy - 24), (cx + 14, cy + 2), (cx + 12, cy + 52), (cx, cy + 82), (cx - 12, cy + 52), (cx - 14, cy + 2)]
    d.polygon(spine, fill=(22, 20, 42, 255), outline=(156, 138, 214, 255))
    d.polygon([(cx, cy - 14), (cx + 7, cy + 12), (cx + 5, cy + 56), (cx, cy + 72), (cx - 5, cy + 56), (cx - 7, cy + 12)],
              fill=(74, 64, 122, 255))

    d.ellipse((cx - 12, cy - 48, cx + 12, cy - 24), fill=(192, 38, 211, 255))
    d.ellipse((cx - 8, cy - 44, cx + 8, cy - 28), fill=(56, 189, 248, 255))
    d.ellipse((cx - 4, cy - 40, cx + 4, cy - 32), fill=(240, 253, 255, 255))

    d.polygon([(cx, cy - 2), (cx + 8, cy + 14), (cx, cy + 30), (cx - 8, cy + 14)], fill=(217, 70, 239, 255))
    d.polygon([(cx, cy + 4), (cx + 4, cy + 14), (cx, cy + 24), (cx - 4, cy + 14)], fill=(165, 243, 252, 255))
    d.ellipse((cx - 6, cy + 68, cx + 6, cy + 82), fill=(147, 51, 234, 255))
    d.ellipse((cx - 3, cy + 72, cx + 3, cy + 79), fill=(224, 242, 254, 255))
    return im


def draw_rift_saw_frames(scale_factor: float):
    frames = []
    for idx in range(8):
        if idx < 2:
            sz = max(7, int(round(19 * scale_factor)))
            if sz % 2 == 0:
                sz += 1
            hi = sz * 4
            im = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            c = hi / 2.0
            r_outer, r_inner = hi * 0.46, hi * 0.22
            rot_offset = idx * (math.pi / 4.0)
            for b in range(4):
                a0 = rot_offset + b * (math.pi / 2.0)
                a1, a2 = a0 + 0.55, a0 + 1.05
                pts = [
                    (c + math.cos(a0) * r_inner, c + math.sin(a0) * r_inner),
                    (c + math.cos(a1) * r_outer, c + math.sin(a1) * r_outer),
                    (c + math.cos(a2) * (r_outer * 0.78), c + math.sin(a2) * (r_outer * 0.78)),
                    (c + math.cos(a1 + 0.15) * (r_inner * 1.15), c + math.sin(a1 + 0.15) * (r_inner * 1.15)),
                ]
                d.polygon(pts, fill=(168, 85, 247, 255), outline=(245, 208, 254, 255))
            d.ellipse((c - r_inner * 1.05, c - r_inner * 1.05, c + r_inner * 1.05, c + r_inner * 1.05), fill=(217, 70, 239, 255))
            d.ellipse((c - r_inner * 0.65, c - r_inner * 0.65, c + r_inner * 0.65, c + r_inner * 0.65), fill=(103, 232, 249, 255))
            d.ellipse((c - r_inner * 0.30, c - r_inner * 0.30, c + r_inner * 0.30, c + r_inner * 0.30), fill=(255, 255, 255, 255))
            out = crisp_alpha(im.resize((sz, sz), Image.Resampling.LANCZOS), threshold=95)
            frames.append((out, sz // 2, sz // 2))
        else:
            step = idx - 2
            sz = max(7, int(round((17 + step * 2.8) * scale_factor)))
            if sz % 2 == 0:
                sz += 1
            hi = sz * 4
            im = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            c = hi / 2.0
            frac = step / 5.0
            dist = hi * (0.18 + 0.28 * frac)
            shard_r = max(3.0, hi * (0.14 * (1.0 - 0.55 * frac)))
            if step <= 2:
                ring_r = hi * (0.20 + 0.14 * step)
                d.ellipse((c - ring_r, c - ring_r, c + ring_r, c + ring_r),
                          outline=(232, 121, 249, 255), width=max(2, int(round(4 * scale_factor))))
            for s in range(6):
                ang = s * (math.pi / 3.0) + step * 0.25
                sx, sy = c + math.cos(ang) * dist, c + math.sin(ang) * dist
                col = (103, 232, 249, 255) if (s + step) % 2 == 0 else (217, 70, 239, 255)
                if step >= 4:
                    col = (147, 51, 234, 255)
                d.ellipse((sx - shard_r, sy - shard_r, sx + shard_r, sy + shard_r), fill=col)
            out = crisp_alpha(im.resize((sz, sz), Image.Resampling.LANCZOS), threshold=90)
            frames.append((out, sz // 2, sz // 2))
    return frames


def draw_void_plasma_frames(scale_factor: float):
    frames = []
    palettes = [
        ((240, 253, 255, 255), (103, 232, 249, 255), (217, 70, 239, 255)),
        ((245, 208, 254, 255), (217, 70, 239, 255), (147, 51, 234, 255)),
        ((232, 121, 249, 255), (168, 85, 247, 255), (107, 33, 168, 255)),
        ((192, 132, 252, 255), (147, 51, 234, 255), (88, 28, 135, 255)),
        ((165, 243, 252, 255), (126, 34, 206, 255), (76, 29, 149, 255)),
        ((168, 85, 247, 255), (107, 33, 168, 255), (59, 7, 100, 255)),
        ((147, 51, 234, 255), (88, 28, 135, 255), (46, 16, 101, 255)),
        ((126, 34, 206, 255), (76, 29, 149, 255), (35, 12, 78, 255)),
    ]
    for idx in range(8):
        sz = max(3, int(round((9 + idx * 1.7) * scale_factor)))
        if sz % 2 == 0:
            sz += 1
        hi = sz * 4
        im = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        c = hi / 2.0
        c_core, c_mid, c_outer = palettes[idx]
        lobes = 5 if idx < 5 else 6
        for k in range(lobes):
            ang = k * (2 * math.pi / lobes) + idx * 0.45
            dist = hi * (0.14 + 0.025 * idx)
            r = hi * max(0.14, (0.28 - 0.02 * idx))
            lx, ly = c + math.cos(ang) * dist, c + math.sin(ang) * dist
            d.ellipse((lx - r, ly - r, lx + r, ly + r), fill=c_outer)
            d.ellipse((lx - r * 0.65, ly - r * 0.65, lx + r * 0.65, ly + r * 0.65), fill=c_mid)
        if idx < 6:
            cr = hi * (0.24 - 0.025 * idx)
            d.ellipse((c - cr, c - cr, c + cr, c + cr), fill=c_core)
        out = crisp_alpha(im.resize((sz, sz), Image.Resampling.LANCZOS), threshold=90)
        frames.append((out, sz // 2, sz // 2))
    return frames


# =============================================================================
# 2. PENITENT ANCHORITE (urquan)
# =============================================================================
def draw_anchorite_master() -> Image.Image:
    W, H = 148, 164
    cx, cy = W // 2, H // 2
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    left_sponson = [(cx - 18, cy - 68), (cx - 34, cy - 58), (cx - 46, cy - 26), (cx - 62, cy + 4),
                    (cx - 60, cy + 46), (cx - 42, cy + 68), (cx - 22, cy + 56), (cx - 18, cy + 28),
                    (cx - 22, cy - 20), (cx - 14, cy - 54)]
    right_sponson = [(W - x, y) for (x, y) in left_sponson]
    d.polygon(left_sponson, fill=(52, 60, 74, 255), outline=(188, 146, 62, 255))
    d.polygon(right_sponson, fill=(52, 60, 74, 255), outline=(188, 146, 62, 255))

    left_plate = [(cx - 24, cy - 52), (cx - 42, cy - 18), (cx - 52, cy + 12),
                  (cx - 48, cy + 46), (cx - 30, cy + 40), (cx - 24, cy - 10)]
    right_plate = [(W - x, y) for (x, y) in left_plate]
    d.polygon(left_plate, fill=(84, 96, 114, 255))
    d.polygon(right_plate, fill=(84, 96, 114, 255))

    left_emitter = [(cx - 18, cy - 72), (cx - 28, cy - 56), (cx - 22, cy - 42), (cx - 14, cy - 52)]
    right_emitter = [(W - x, y) for (x, y) in left_emitter]
    d.polygon(left_emitter, fill=(234, 179, 54, 255), outline=(254, 240, 138, 255))
    d.polygon(right_emitter, fill=(234, 179, 54, 255), outline=(254, 240, 138, 255))
    d.ellipse((cx - 23, cy - 75, cx - 15, cy - 65), fill=(255, 245, 190, 255))
    d.ellipse((cx + 15, cy - 75, cx + 23, cy - 65), fill=(255, 245, 190, 255))

    d.rectangle((cx - 30, cy - 14, cx + 30, cy + 44), fill=(42, 48, 60, 255), outline=(170, 128, 48, 255))
    keel = [(cx, cy - 52), (cx + 14, cy - 22), (cx + 18, cy + 40), (cx + 10, cy + 68),
            (cx - 10, cy + 68), (cx - 18, cy + 40), (cx - 14, cy - 22)]
    d.polygon(keel, fill=(146, 102, 32, 255), outline=(250, 204, 88, 255))
    d.polygon([(cx, cy - 40), (cx + 9, cy - 14), (cx + 11, cy + 38), (cx, cy + 56),
               (cx - 11, cy + 38), (cx - 9, cy - 14)], fill=(214, 158, 46, 255))
    d.polygon([(cx, cy - 28), (cx + 6, cy + 4), (cx, cy + 34), (cx - 6, cy + 4)], fill=(255, 232, 128, 255))
    d.ellipse((cx - 5, cy - 4, cx + 5, cy + 12), fill=(255, 255, 235, 255))
    d.line([(cx - 56, cy + 16), (cx - 24, cy + 16)], fill=(234, 179, 54, 255), width=5)
    d.line([(cx + 24, cy + 16), (cx + 56, cy + 16)], fill=(234, 179, 54, 255), width=5)
    d.line([(cx - 52, cy + 36), (cx - 24, cy + 36)], fill=(214, 158, 46, 255), width=4)
    d.line([(cx + 24, cy + 36), (cx + 52, cy + 36)], fill=(214, 158, 46, 255), width=4)
    for tx in (cx - 34, cx, cx + 34):
        ty = cy + 62 if tx != cx else cy + 68
        d.ellipse((tx - 9, ty - 5, tx + 9, ty + 9), fill=(14, 165, 233, 255))
        d.ellipse((tx - 5, ty - 2, tx + 5, ty + 6), fill=(186, 230, 253, 255))
    return im


def draw_anchor_lance_frames(scale_factor: float):
    frames = make_dart_16(scale_factor, 7, 17, (245, 130, 24, 255), (253, 224, 71, 255), (255, 255, 240, 255))
    frames.extend(make_burst_frames(8, scale_factor, 14, 3.0, (255, 255, 245, 255), (251, 191, 36, 255), (234, 128, 24, 255)))
    return frames


def draw_anchor_drone_frames(scale_factor: float):
    mw, mh = 28, 32
    im = Image.new("RGBA", (mw, mh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = mw / 2.0, mh / 2.0
    d.polygon([(cx, 2), (cx + 12, cy + 4), (cx + 6, mh - 3), (cx, cy + 5), (cx - 6, mh - 3), (cx - 12, cy + 4)],
              fill=(234, 179, 54, 255), outline=(254, 240, 138, 255))
    d.polygon([(cx, 5), (cx + 4, cy + 1), (cx, cy + 5), (cx - 4, cy + 1)], fill=(56, 189, 248, 255))
    d.ellipse((cx - 2, 7, cx + 2, 12), fill=(224, 242, 254, 255))
    return render_16_rotations(im, max(3, int(round(6 * scale_factor))), max(3, int(round(7 * scale_factor))), alpha_thresh=80)


# =============================================================================
# 3. VESHARI RESONATOR (utwig)
#    Aquamarine & rose-quartz harmonic crystal tuning-bell craft
# =============================================================================
def draw_veshari_master() -> Image.Image:
    W, H = 148, 140
    cx, cy = W // 2, H // 2
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # Outer swept harmonic crescent tuning wings (aquamarine crystal)
    left_arc = [(cx - 16, cy - 56), (cx - 48, cy - 38), (cx - 66, cy + 6), (cx - 56, cy + 44),
                (cx - 38, cy + 54), (cx - 44, cy + 18), (cx - 32, cy - 16), (cx - 12, cy - 32)]
    right_arc = [(W - x, y) for (x, y) in left_arc]
    d.polygon(left_arc, fill=(20, 148, 168, 255), outline=(165, 243, 252, 255))
    d.polygon(right_arc, fill=(20, 148, 168, 255), outline=(165, 243, 252, 255))

    # Inner rose-quartz harmonic ribs (6 emitter tips along the crescent!)
    left_rib = [(cx - 18, cy - 42), (cx - 44, cy - 22), (cx - 54, cy + 10), (cx - 42, cy + 14), (cx - 30, cy - 18)]
    right_rib = [(W - x, y) for (x, y) in left_rib]
    d.polygon(left_rib, fill=(236, 122, 176, 255), outline=(252, 207, 232, 255))
    d.polygon(right_rib, fill=(236, 122, 176, 255), outline=(252, 207, 232, 255))

    # Central crystal bell spire
    bell = [(cx, cy - 58), (cx + 16, cy - 20), (cx + 22, cy + 28), (cx + 12, cy + 56),
            (cx - 12, cy + 56), (cx - 22, cy + 28), (cx - 16, cy - 20)]
    d.polygon(bell, fill=(14, 116, 144, 255), outline=(207, 250, 254, 255))

    # Inner pearl-cyan resonant core
    d.polygon([(cx, cy - 42), (cx + 10, cy - 8), (cx + 12, cy + 32), (cx, cy + 44),
               (cx - 12, cy + 32), (cx - 10, cy - 8)], fill=(56, 214, 224, 255))
    d.ellipse((cx - 11, cy - 8, cx + 11, cy + 18), fill=(244, 114, 182, 255))
    d.ellipse((cx - 6, cy - 3, cx + 6, cy + 13), fill=(240, 253, 255, 255))

    # 6 bright cyan emitter pearls along forward edge
    for ex, ey in [(cx - 18, cy - 52), (cx - 44, cy - 32), (cx - 60, cy + 4),
                   (cx + 18, cy - 52), (cx + 44, cy - 32), (cx + 60, cy + 4)]:
        d.ellipse((ex - 5, ey - 5, ex + 5, ey + 5), fill=(224, 255, 255, 255))
    return im


def draw_veshari_lance_frames(scale_factor: float):
    return make_dart_16(scale_factor, 4, 10, (34, 211, 238, 255), (165, 243, 252, 255), (255, 255, 255, 255))


# =============================================================================
# 4. KORRAK DREDGER (druuge)
#    Heavy rust-crimson, hazard-amber & iron foundry-barge with rail-cannon
# =============================================================================
def draw_korrak_master() -> Image.Image:
    W, H = 108, 164
    cx, cy = W // 2, H // 2
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # Heavy blocky industrial hull
    hull = [(cx - 16, cy - 34), (cx - 38, cy - 16), (cx - 44, cy + 36), (cx - 32, cy + 68),
            (cx + 32, cy + 68), (cx + 44, cy + 36), (cx + 38, cy - 16), (cx + 16, cy - 34)]
    d.polygon(hull, fill=(118, 36, 30, 255), outline=(214, 134, 52, 255))

    # Gunmetal industrial armor slabs
    d.rectangle((cx - 34, cy - 8, cx - 14, cy + 54), fill=(68, 72, 82, 255), outline=(148, 152, 162, 255))
    d.rectangle((cx + 14, cy - 8, cx + 34, cy + 54), fill=(68, 72, 82, 255), outline=(148, 152, 162, 255))

    # Hazard-amber stripes on sponsons
    for sy in (cy + 4, cy + 20, cy + 36):
        d.line([(cx - 32, sy), (cx - 16, sy + 6)], fill=(245, 158, 11, 255), width=4)
        d.line([(cx + 16, sy + 6), (cx + 32, sy)], fill=(245, 158, 11, 255), width=4)

    # Oversized forward twin-rail molten slag cannon barrel
    d.rectangle((cx - 13, cy - 76, cx - 4, cy + 24), fill=(86, 90, 102, 255), outline=(224, 158, 66, 255))
    d.rectangle((cx + 4, cy - 76, cx + 13, cy + 24), fill=(86, 90, 102, 255), outline=(224, 158, 66, 255))
    d.rectangle((cx - 4, cy - 68, cx + 4, cy + 16), fill=(239, 68, 68, 255))
    d.rectangle((cx - 2, cy - 72, cx + 2, cy - 32), fill=(254, 240, 138, 255))

    # Molten foundry furnace core & glowing rear slag-thrusters
    d.ellipse((cx - 14, cy + 16, cx + 14, cy + 44), fill=(220, 38, 38, 255))
    d.ellipse((cx - 9, cy + 21, cx + 9, cy + 39), fill=(251, 146, 60, 255))
    d.ellipse((cx - 4, cy + 26, cx + 4, cy + 34), fill=(254, 249, 195, 255))
    for tx in (cx - 24, cx, cx + 24):
        d.ellipse((tx - 7, cy + 62, tx + 7, cy + 74), fill=(249, 115, 22, 255))
        d.ellipse((tx - 3, cy + 65, tx + 3, cy + 71), fill=(254, 240, 138, 255))
    return im


def draw_korrak_cannon_frames(scale_factor: float):
    frames = make_dart_16(scale_factor, 6, 12, (220, 38, 38, 255), (251, 146, 60, 255), (254, 249, 195, 255))
    frames.extend(make_burst_frames(8, scale_factor, 11, 2.4, (254, 249, 195, 255), (249, 115, 22, 255), (185, 28, 28, 255)))
    return frames


# =============================================================================
# 5. MYCELID SPORE-POD (supox)
#    Bioluminescent emerald-jade & chartreuse fungal-manta craft
# =============================================================================
def draw_mycelid_master() -> Image.Image:
    W, H = 104, 144
    cx, cy = W // 2, H // 2
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # Organic manta-like fungal cap wings
    cap = [(cx, cy - 62), (cx + 22, cy - 42), (cx + 44, cy - 8), (cx + 42, cy + 26),
           (cx + 22, cy + 16), (cx + 14, cy + 52), (cx, cy + 66),
           (cx - 14, cy + 52), (cx - 22, cy + 16), (cx - 42, cy + 26), (cx - 44, cy - 8), (cx - 22, cy - 42)]
    d.polygon(cap, fill=(16, 118, 78, 255), outline=(134, 239, 172, 255))

    # Inner lime-chartreuse bioluminescent gill plates
    d.polygon([(cx, cy - 46), (cx + 30, cy - 6), (cx + 24, cy + 12), (cx, cy + 36),
               (cx - 24, cy + 12), (cx - 30, cy - 6)], fill=(34, 197, 94, 255))
    d.line([(cx - 12, cy - 34), (cx - 32, cy + 6)], fill=(217, 249, 157, 255), width=4)
    d.line([(cx + 12, cy - 34), (cx + 32, cy + 6)], fill=(217, 249, 157, 255), width=4)

    # Twin forward glowing spore-ducts
    d.ellipse((cx - 18, cy - 52, cx - 8, cy - 38), fill=(190, 242, 100, 255))
    d.ellipse((cx + 8, cy - 52, cx + 18, cy - 38), fill=(190, 242, 100, 255))
    d.ellipse((cx - 15, cy - 49, cx - 11, cy - 41), fill=(247, 254, 231, 255))
    d.ellipse((cx + 11, cy - 49, cx + 15, cy - 41), fill=(247, 254, 231, 255))

    # Central glowing bioluminescent nucleus & trailing spore tail
    d.ellipse((cx - 11, cy - 16, cx + 11, cy + 16), fill=(163, 230, 53, 255))
    d.ellipse((cx - 6, cy - 10, cx + 6, cy + 10), fill=(236, 252, 203, 255))
    d.ellipse((cx - 5, cy + 50, cx + 5, cy + 64), fill=(45, 212, 191, 255))
    return im


def draw_mycelid_glob_frames(scale_factor: float):
    frames = make_dart_16(scale_factor, 4, 11, (22, 163, 74, 255), (163, 230, 53, 255), (236, 253, 245, 255))
    frames.extend(make_burst_frames(5, scale_factor, 9, 2.2, (236, 253, 245, 255), (132, 204, 22, 255), (21, 128, 61, 255)))
    return frames


# =============================================================================
# 6. ANDROSYNTH ECHO (syreen)
#    Sleek cobalt-silver & lead-armored phase interceptor
# =============================================================================
def draw_androsynth_master() -> Image.Image:
    W, H = 96, 148
    cx, cy = W // 2, H // 2
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # Sharp swept delta phase-wings (slate-cobalt lead armor)
    wings = [(cx, cy - 66), (cx + 14, cy - 22), (cx + 42, cy + 30), (cx + 34, cy + 54),
             (cx + 14, cy + 36), (cx + 10, cy + 62), (cx, cy + 50),
             (cx - 10, cy + 62), (cx - 14, cy + 36), (cx - 34, cy + 54), (cx - 42, cy + 30), (cx - 14, cy - 22)]
    d.polygon(wings, fill=(46, 62, 92, 255), outline=(147, 197, 253, 255))

    # Brushed-silver stealth fuselage needle
    d.polygon([(cx, cy - 60), (cx + 10, cy - 8), (cx + 12, cy + 44), (cx, cy + 36),
               (cx - 12, cy + 44), (cx - 10, cy - 8)], fill=(148, 163, 184, 255), outline=(226, 232, 240, 255))

    # Ice-blue phase canopy & harmonic wing strips
    d.line([(cx - 14, cy + 2), (cx - 34, cy + 36)], fill=(56, 189, 248, 255), width=4)
    d.line([(cx + 14, cy + 2), (cx + 34, cy + 36)], fill=(56, 189, 248, 255), width=4)
    d.polygon([(cx, cy - 36), (cx + 6, cy - 10), (cx, cy + 16), (cx - 6, cy - 10)], fill=(56, 189, 248, 255))
    d.polygon([(cx, cy - 26), (cx + 3, cy - 10), (cx, cy + 6), (cx - 3, cy - 10)], fill=(240, 249, 255, 255))

    # Twin cobalt-white rear phase drives
    d.ellipse((cx - 14, cy + 50, cx - 4, cy + 64), fill=(96, 165, 250, 255))
    d.ellipse((cx + 4, cy + 50, cx + 14, cy + 64), fill=(96, 165, 250, 255))
    return im


def draw_androsynth_dagger_frames(scale_factor: float):
    return make_dart_16(scale_factor, 4, 10, (59, 130, 246, 255), (147, 197, 253, 255), (255, 255, 255, 255))


# =============================================================================
# 7. ARCHITECT CONDUIT (chmmr)
#    Radiant diamond-white, cobalt-sapphire & prism-gold star-octahedron
# =============================================================================
def draw_architect_master() -> Image.Image:
    W, H = 160, 160
    cx, cy = W // 2, H // 2
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # Outer geometric sapphire-lattice diamond star
    outer = [(cx, cy - 72), (cx + 22, cy - 28), (cx + 68, cy - 12), (cx + 38, cy + 20),
             (cx + 54, cy + 62), (cx + 16, cy + 44), (cx, cy + 68),
             (cx - 16, cy + 44), (cx - 54, cy + 62), (cx - 38, cy + 20), (cx - 68, cy - 12), (cx - 22, cy - 28)]
    d.polygon(outer, fill=(30, 64, 148, 255), outline=(186, 230, 253, 255))

    # Interlocking diamond-white inner lattice frame
    inner = [(cx, cy - 58), (cx + 46, cy), (cx, cy + 52), (cx - 46, cy)]
    d.polygon(inner, fill=(224, 242, 254, 255), outline=(253, 224, 71, 255))

    # Sapphire faceted core
    d.polygon([(cx, cy - 40), (cx + 30, cy), (cx, cy + 36), (cx - 30, cy)], fill=(56, 189, 248, 255))
    d.polygon([(cx, cy - 24), (cx + 18, cy), (cx, cy + 22), (cx - 18, cy)], fill=(254, 240, 138, 255))
    d.ellipse((cx - 10, cy - 10, cx + 10, cy + 10), fill=(255, 255, 255, 255))

    # Gilded prism emitter crown at the prow
    d.polygon([(cx, cy - 74), (cx + 10, cy - 52), (cx, cy - 44), (cx - 10, cy - 52)],
              fill=(250, 204, 21, 255), outline=(255, 255, 255, 255))
    return im


def draw_architect_satellite_frames(scale_factor: float):
    """8 frames of spinning sapphire-and-gold crystal prism Zap-Nodes."""
    frames = []
    sz = max(5, int(round(18 * scale_factor)))
    if sz % 2 == 0:
        sz += 1
    hi = sz * 4
    for idx in range(8):
        im = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        c = hi / 2.0
        ang = idx * (math.pi / 4.0)
        r1, r2 = hi * 0.44, hi * 0.24
        pts = []
        for k in range(6):
            a = ang + k * (math.pi / 3.0)
            r = r1 if k % 2 == 0 else r2
            pts.append((c + math.cos(a) * r, c + math.sin(a) * r))
        d.polygon(pts, fill=(56, 189, 248, 255), outline=(253, 224, 71, 255))
        cr = hi * 0.18
        d.ellipse((c - cr, c - cr, c + cr, c + cr), fill=(255, 255, 255, 255))
        out = crisp_alpha(im.resize((sz, sz), Image.Resampling.LANCZOS), threshold=85)
        frames.append((out, sz // 2, sz // 2))
    return frames


# =============================================================================
# 8. ORZ NEMESIS (orz)
#    Abyssal coral-crimson & bone-ivory cephalopod-cruiser with amber eye-sigils
# =============================================================================
def draw_orz_master() -> Image.Image:
    W, H = 136, 116
    cx, cy = W // 2, H // 2
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # Flared coral-crimson cephalopod mantle
    mantle = [(cx, cy - 48), (cx + 28, cy - 36), (cx + 58, cy - 6), (cx + 52, cy + 30),
              (cx + 24, cy + 44), (cx + 12, cy + 28), (cx, cy + 48),
              (cx - 12, cy + 28), (cx - 24, cy + 44), (cx - 52, cy + 30), (cx - 58, cy - 6), (cx - 28, cy - 36)]
    d.polygon(mantle, fill=(159, 26, 56, 255), outline=(253, 164, 175, 255))

    # Bone-ivory carapace ridges
    d.polygon([(cx, cy - 38), (cx + 40, cy - 2), (cx + 30, cy + 26), (cx, cy + 16),
               (cx - 30, cy + 26), (cx - 40, cy - 2)], fill=(226, 214, 198, 255))

    # Dark turret mount well in center
    d.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), fill=(48, 16, 30, 255), outline=(245, 158, 11, 255))

    # Glowing neon-amber "Below" eye-sigils on port & starboard flanks
    for ex in (cx - 34, cx + 34):
        d.ellipse((ex - 9, cy - 4, ex + 9, cy + 12), fill=(245, 158, 11, 255))
        d.ellipse((ex - 4, cy, ex + 4, cy + 8), fill=(254, 249, 195, 255))

    # Rear teal-amber drives
    d.ellipse((cx - 24, cy + 34, cx - 12, cy + 46), fill=(45, 212, 191, 255))
    d.ellipse((cx + 12, cy + 34, cx + 24, cy + 46), fill=(45, 212, 191, 255))
    return im


def draw_orz_howitzer_frames(scale_factor: float):
    frames = make_dart_16(scale_factor, 4, 9, (225, 29, 72, 255), (251, 146, 60, 255), (255, 251, 235, 255))
    frames.extend(make_burst_frames(6, scale_factor, 9, 2.0, (255, 251, 235, 255), (251, 113, 133, 255), (159, 18, 57, 255)))
    return frames


# =============================================================================
# 9. SCOUT CLENCH'S ELUDER (spathi)
#    Quirky mint-teal, coral-orange & chrome twin-pod escape-skiff
# =============================================================================
def draw_clench_master() -> Image.Image:
    W, H = 128, 108
    cx, cy = W // 2, H // 2
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # Stubby swept twin-pod mint-teal fuselage
    body = [(cx - 20, cy - 44), (cx - 46, cy - 16), (cx - 52, cy + 20), (cx - 32, cy + 42),
            (cx + 32, cy + 42), (cx + 52, cy + 20), (cx + 46, cy - 16), (cx + 20, cy - 44)]
    d.polygon(body, fill=(20, 148, 134, 255), outline=(153, 246, 228, 255))

    # Chrome cockpit dome & coral-orange racing stripes
    d.ellipse((cx - 22, cy - 26, cx + 22, cy + 16), fill=(203, 213, 225, 255), outline=(255, 255, 255, 255))
    d.ellipse((cx - 12, cy - 18, cx + 12, cy + 2), fill=(56, 189, 248, 255))
    d.polygon([(cx - 42, cy - 6), (cx - 26, cy - 14), (cx - 22, cy + 28), (cx - 40, cy + 24)], fill=(251, 113, 68, 255))
    d.polygon([(cx + 42, cy - 6), (cx + 26, cy - 14), (cx + 22, cy + 28), (cx + 40, cy + 24)], fill=(251, 113, 68, 255))

    # Twin forward peashooter tips
    d.rectangle((cx - 22, cy - 48, cx - 14, cy - 30), fill=(253, 224, 71, 255))
    d.rectangle((cx + 14, cy - 48, cx + 22, cy - 30), fill=(253, 224, 71, 255))

    # Massive oversized rear twin panic-thrusters!
    for tx in (cx - 20, cx + 20):
        d.ellipse((tx - 12, cy + 30, tx + 12, cy + 48), fill=(249, 115, 22, 255))
        d.ellipse((tx - 6, cy + 34, tx + 6, cy + 44), fill=(254, 240, 138, 255))
    return im


def draw_clench_missile_frames(scale_factor: float):
    return make_dart_16(scale_factor, 4, 7, (45, 212, 191, 255), (253, 224, 71, 255), (255, 255, 255, 255))


def draw_clench_butt_frames(scale_factor: float):
    return make_dart_16(scale_factor, 5, 10, (239, 68, 68, 255), (251, 146, 60, 255), (254, 249, 195, 255))


# =============================================================================
# 10. TRADER KRELL'S CRUISER (melnorme)
#     Ornate royal-amethyst, pearl-silver & solar-gold astrolabe ring-cruiser
# =============================================================================
def draw_krell_master() -> Image.Image:
    W, H = 148, 148
    cx, cy = W // 2, H // 2
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # Outer ornate royal-amethyst & gold astrolabe halo ring
    d.ellipse((cx - 62, cy - 62, cx + 62, cy + 62), fill=(88, 28, 135, 255), outline=(250, 204, 21, 255))
    d.ellipse((cx - 44, cy - 44, cx + 44, cy + 44), fill=(0, 0, 0, 0))
    d.ellipse((cx - 46, cy - 46, cx + 46, cy + 46), outline=(216, 180, 254, 255), width=4)

    # 4 gilded cardinal spokes + central pearl-silver bridge spire
    d.rectangle((cx - 8, cy - 66, cx + 8, cy + 66), fill=(212, 162, 52, 255), outline=(254, 240, 138, 255))
    d.rectangle((cx - 62, cy - 7, cx + 62, cy + 7), fill=(192, 142, 46, 255), outline=(254, 240, 138, 255))

    # Forward prow spear-tip (clear facing cue!)
    d.polygon([(cx, cy - 72), (cx + 16, cy - 38), (cx, cy - 28), (cx - 16, cy - 38)],
              fill=(233, 213, 255, 255), outline=(254, 240, 138, 255))

    # Central glowing solar-gold bridge sanctuary dome
    d.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), fill=(147, 51, 234, 255), outline=(254, 240, 138, 255))
    d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=(250, 204, 21, 255))
    d.ellipse((cx - 7, cy - 7, cx + 7, cy + 7), fill=(255, 255, 240, 255))
    return im


def draw_krell_pumpup_frames(scale_factor: float):
    """26 frames: 4 charge tiers x 5 pulsing orb frames (0..19) + 6 burst frames (20..25)."""
    tier_colors = [
        ((52, 211, 153, 255), (167, 243, 208, 255), (255, 255, 255, 255)),  # Tier 1: emerald
        ((245, 158, 11, 255), (253, 224, 71, 255), (255, 255, 240, 255)),   # Tier 2: solar gold
        ((217, 70, 239, 255), (245, 208, 254, 255), (255, 255, 255, 255)),  # Tier 3: magenta
        ((56, 189, 248, 255), (254, 240, 138, 255), (255, 255, 255, 255)),  # Tier 4: prismatic nova
    ]
    frames = []
    for tier in range(4):
        c_out, c_mid, c_core = tier_colors[tier]
        for sub in range(5):
            base_sz = (8 + tier * 2.5 + (sub % 3) * 0.8) * scale_factor
            sz = max(3, int(round(base_sz)))
            if sz % 2 == 0:
                sz += 1
            hi = sz * 4
            im = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            c = hi / 2.0
            r = hi * 0.44
            d.ellipse((c - r, c - r, c + r, c + r), fill=c_out)
            d.ellipse((c - r * 0.68, c - r * 0.68, c + r * 0.68, c + r * 0.68), fill=c_mid)
            d.ellipse((c - r * 0.36, c - r * 0.36, c + r * 0.36, c + r * 0.36), fill=c_core)
            out = crisp_alpha(im.resize((sz, sz), Image.Resampling.LANCZOS), threshold=85)
            frames.append((out, sz // 2, sz // 2))
    frames.extend(make_burst_frames(6, scale_factor, 11, 2.5, (255, 255, 255, 255), (250, 204, 21, 255), (192, 38, 211, 255)))
    return frames


def draw_krell_confuse_frames(scale_factor: float):
    """16 frames: 0..7 spinning iridescent cyan-magenta EMP pulse, 8..15 ship halo."""
    frames = []
    for idx in range(16):
        is_halo = idx >= 8
        sz = max(3, int(round((15 if is_halo else 11) * scale_factor)))
        if sz % 2 == 0:
            sz += 1
        hi = sz * 4
        im = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        c = hi / 2.0
        col1 = (56, 189, 248, 255) if idx % 2 == 0 else (232, 121, 249, 255)
        col2 = (253, 224, 71, 255) if idx % 2 == 0 else (165, 243, 252, 255)
        r = hi * (0.44 if is_halo else 0.40)
        d.ellipse((c - r, c - r, c + r, c + r), outline=col1, width=max(2, int(round(5 * scale_factor))))
        for k in range(4):
            a = idx * 0.5 + k * (math.pi / 2.0)
            px, py = c + math.cos(a) * r * 0.8, c + math.sin(a) * r * 0.8
            pr = max(2.0, hi * 0.12)
            d.ellipse((px - pr, py - pr, px + pr, py + pr), fill=col2)
        out = crisp_alpha(im.resize((sz, sz), Image.Resampling.LANCZOS), threshold=85)
        frames.append((out, sz // 2, sz // 2))
    return frames


def main():
    print("Generating custom sprites for all 10 Pale Drift ships...")
    specs = [
        ("kohrah",   "marauder",    draw_void_shard_master(),  (30, 44), "buzzsaw",  draw_rift_saw_frames,        "gas",       draw_void_plasma_frames),
        ("urquan",   "dreadnought", draw_anchorite_master(),   (34, 38), "fusion",   draw_anchor_lance_frames,    "fighter",   draw_anchor_drone_frames),
        ("utwig",    "jugger",      draw_veshari_master(),     (34, 32), "lance",    draw_veshari_lance_frames,   None,        None),
        ("druuge",   "mauler",      draw_korrak_master(),      (24, 38), "cannon",   draw_korrak_cannon_frames,   None,        None),
        ("supox",    "blade",       draw_mycelid_master(),     (22, 32), "glob",     draw_mycelid_glob_frames,    None,        None),
        ("syreen",   "penetrator",  draw_androsynth_master(),  (22, 34), "dagger",   draw_androsynth_dagger_frames, None,      None),
        ("chmmr",    "avatar",      draw_architect_master(),   (38, 38), None,       None,                        "satellite", draw_architect_satellite_frames),
        ("orz",      "nemesis",     draw_orz_master(),         (32, 26), "howitzer", draw_orz_howitzer_frames,    None,        None),
        ("spathi",   "eluder",      draw_clench_master(),      (30, 24), "missile",  draw_clench_missile_frames,  "butt",      draw_clench_butt_frames),
        ("melnorme", "trader",      draw_krell_master(),       (34, 34), "pumpup",   draw_krell_pumpup_frames,    "confuse",   draw_krell_confuse_frames),
    ]

    generated = []
    for folder, prefix, master, dims, wpn_p, wpn_fn, spc_p, spc_fn in specs:
        hull, wpn, spc = build_ship_pack(folder, prefix, master, dims, wpn_p, wpn_fn, spc_p, spc_fn)
        generated.append((folder, hull, wpn, spc))

    if len(sys.argv) >= 3 and sys.argv[1] == "--preview":
        out_path = Path(sys.argv[2])
        out_path.parent.mkdir(parents=True, exist_ok=True)
        # Render 2-column x 5-row showcase of all 10 reworked ships
        sheet = Image.new("RGBA", (920, 620), (10, 12, 22, 255))
        draw = ImageDraw.Draw(sheet)

        def paste_zoomed(img, x, y, zoom=2):
            z = img.resize((img.width * zoom, img.height * zoom), Image.Resampling.NEAREST)
            sheet.alpha_composite(z, (x, y))

        labels = {
            "kohrah": "1. STILLNESS VOID-SHARD",
            "urquan": "2. PENITENT ANCHORITE",
            "utwig": "3. VESHARI RESONATOR",
            "druuge": "4. KORRAK DREDGER",
            "supox": "5. MYCELID SPORE-POD",
            "syreen": "6. ANDROSYNTH ECHO",
            "chmmr": "7. ARCHITECT CONDUIT",
            "orz": "8. ORZ NEMESIS",
            "spathi": "9. SCOUT CLENCH ELUDER",
            "melnorme": "10. TRADER KRELL CRUISER",
        }
        for idx, (folder, hull, wpn, spc) in enumerate(generated):
            col = idx % 2
            row = idx // 2
            ox = 16 + col * 455
            oy = 12 + row * 122
            draw.text((ox, oy), labels[folder], fill=(224, 232, 255, 255))
            paste_zoomed(hull[0][0], ox, oy + 18, zoom=2)
            paste_zoomed(hull[2][0], ox + 92, oy + 18, zoom=2)
            paste_zoomed(hull[4][0], ox + 190, oy + 26, zoom=2)
            if wpn:
                paste_zoomed(wpn[0][0], ox + 295, oy + 32, zoom=3)
            if spc:
                paste_zoomed(spc[0][0], ox + 355, oy + 32, zoom=3)

        sheet.convert("RGB").save(out_path, "PNG")
        print(f"  [PREVIEW] Saved 10-ship contact sheet -> {out_path}")


if __name__ == "__main__":
    main()
