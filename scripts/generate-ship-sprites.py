#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate custom ship, weapon, special, and HUD/Melee icon sprites for:
  1. Stillness Void-Shard  (addon-src/pale-door/base/ships/kohrah/)
  2. Penitent Anchorite    (addon-src/pale-door/base/ships/urquan/)

All sprites are rendered cleanly at 4x supersampling, rotated across all 16
UQM headings (0 = North/Up, clockwise in 22.5 deg steps), downsampled with
crisp alpha thresholding (so UQM's pixel-accurate RGBA alpha collision mask
has zero fuzzy halo pixels), and emitted with valid .ani files using `-2 -1`
(native PNG RGBA transparency, no palette remapping).
"""

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
ADDON_SHIPS = ROOT / "addon-src" / "pale-door" / "base" / "ships"


def crisp_alpha(im: Image.Image, threshold: int = 110) -> Image.Image:
    """Convert anti-aliased RGBA edges to binary opaque/transparent so UQM's
    pixel-perfect collision mask never triggers on faint alpha=1 halos."""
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
    """Tightly crop transparent borders while tracking the exact hotspot."""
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
    """Rotate a centered 4x master RGBA sprite across UQM's 16 clockwise angles
    (0 = UP, 4 = RIGHT, 8 = DOWN, 12 = LEFT) and downsample to target scale."""
    mw, mh = master_hi.size
    scale_x = target_w / mw
    scale_y = target_h / mh
    scale = min(scale_x, scale_y)

    results = []
    for i in range(16):
        # PIL rotate is CCW, so negative angle rotates clockwise
        angle_deg = -i * 22.5
        rot = master_hi.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
        nw = max(3, int(round(rot.width * scale)))
        nh = max(3, int(round(rot.height * scale)))
        down = rot.resize((nw, nh), Image.Resampling.LANCZOS)
        down = crisp_alpha(down, threshold=alpha_thresh)
        cropped, hx, hy = trim_with_hotspot(down, nw / 2.0, nh / 2.0, pad=1)
        results.append((cropped, hx, hy))
    return results


# =============================================================================
# 1. STILLNESS VOID-SHARD (kohrah)
#    Sleek obsidian & violet crescent-monolith with twin forward tuning prongs,
#    swept crystal wings, and an abyssal-cyan/magenta singularity core.
# =============================================================================

def draw_void_shard_master() -> Image.Image:
    # 4x master for target big ~30x44 -> 120x176 canvas
    W, H = 128, 184
    cx, cy = W // 2, H // 2
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # Outer swept crystalline crescent wings (obsidian-indigo)
    left_wing = [
        (cx - 10, cy - 12),
        (cx - 46, cy + 16),
        (cx - 56, cy + 56),
        (cx - 38, cy + 72),
        (cx - 26, cy + 42),
        (cx - 14, cy + 54),
        (cx - 8, cy + 28),
    ]
    right_wing = [(W - x, y) for (x, y) in left_wing]
    d.polygon(left_wing, fill=(26, 24, 48, 255), outline=(140, 122, 195, 255))
    d.polygon(right_wing, fill=(26, 24, 48, 255), outline=(140, 122, 195, 255))

    # Inner wing bevel facets (deep slate-violet)
    left_facet = [
        (cx - 12, cy - 4),
        (cx - 40, cy + 20),
        (cx - 46, cy + 48),
        (cx - 28, cy + 32),
        (cx - 12, cy + 26),
    ]
    right_facet = [(W - x, y) for (x, y) in left_facet]
    d.polygon(left_facet, fill=(56, 48, 96, 255))
    d.polygon(right_facet, fill=(56, 48, 96, 255))

    # Glowing violet rift-veins along the wings
    d.line([(cx - 14, cy + 4), (cx - 42, cy + 34), (cx - 48, cy + 58)], fill=(217, 70, 239, 255), width=4)
    d.line([(cx + 14, cy + 4), (cx + 42, cy + 34), (cx + 48, cy + 58)], fill=(217, 70, 239, 255), width=4)

    # Twin forward tuning-fork scythe prongs (predatory silhouette!)
    left_prong = [
        (cx - 10, cy + 14),
        (cx - 28, cy - 16),
        (cx - 24, cy - 58),
        (cx - 12, cy - 84),
        (cx - 8, cy - 62),
        (cx - 14, cy - 30),
        (cx - 6, cy - 12),
    ]
    right_prong = [(W - x, y) for (x, y) in left_prong]
    d.polygon(left_prong, fill=(38, 34, 68, 255), outline=(196, 168, 245, 255))
    d.polygon(right_prong, fill=(38, 34, 68, 255), outline=(196, 168, 245, 255))

    # Inner bright lavender prong edges
    d.line([(cx - 12, cy - 78), (cx - 20, cy - 52), (cx - 12, cy - 22)], fill=(233, 213, 255, 255), width=3)
    d.line([(cx + 12, cy - 78), (cx + 20, cy - 52), (cx + 12, cy - 22)], fill=(233, 213, 255, 255), width=3)

    # Central obsidian monolith spine + rear tail spike
    spine = [
        (cx, cy - 24),
        (cx + 14, cy + 2),
        (cx + 12, cy + 52),
        (cx, cy + 82),
        (cx - 12, cy + 52),
        (cx - 14, cy + 2),
    ]
    d.polygon(spine, fill=(22, 20, 42, 255), outline=(156, 138, 214, 255))

    # Spine highlight ridge
    d.polygon([
        (cx, cy - 14),
        (cx + 7, cy + 12),
        (cx + 5, cy + 56),
        (cx, cy + 72),
        (cx - 5, cy + 56),
        (cx - 7, cy + 12),
    ], fill=(74, 64, 122, 255))

    # Floating abyssal singularity orb cradled between the forward prongs
    d.ellipse((cx - 12, cy - 48, cx + 12, cy - 24), fill=(192, 38, 211, 255))
    d.ellipse((cx - 8, cy - 44, cx + 8, cy - 28), fill=(56, 189, 248, 255))
    d.ellipse((cx - 4, cy - 40, cx + 4, cy - 32), fill=(240, 253, 255, 255))

    # Central void-core reactor gem
    d.polygon([(cx, cy - 2), (cx + 8, cy + 14), (cx, cy + 30), (cx - 8, cy + 14)], fill=(217, 70, 239, 255))
    d.polygon([(cx, cy + 4), (cx + 4, cy + 14), (cx, cy + 24), (cx - 4, cy + 14)], fill=(165, 243, 252, 255))

    # Rear hush-drive thruster glow
    d.ellipse((cx - 6, cy + 68, cx + 6, cy + 82), fill=(147, 51, 234, 255))
    d.ellipse((cx - 3, cy + 72, cx + 3, cy + 79), fill=(224, 242, 254, 255))

    return im


def draw_rift_saw_frames(scale_factor: float):
    """8 frames: 0-1 spinning 4-blade violet/cyan rift-saw, 2-7 shattering plasma shards."""
    frames = []
    # Base sizes for big: spin 19x19, shatter expanding 17 -> 31
    for idx in range(8):
        if idx < 2:
            sz = max(7, int(round(19 * scale_factor)))
            if sz % 2 == 0:
                sz += 1
            hi = sz * 4
            im = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            c = hi / 2.0
            r_outer = hi * 0.46
            r_inner = hi * 0.22
            rot_offset = idx * (math.pi / 4.0)

            # 4 curved obsidian-violet razor blades
            for b in range(4):
                a0 = rot_offset + b * (math.pi / 2.0)
                a1 = a0 + 0.55
                a2 = a0 + 1.05
                pts = [
                    (c + math.cos(a0) * r_inner, c + math.sin(a0) * r_inner),
                    (c + math.cos(a1) * r_outer, c + math.sin(a1) * r_outer),
                    (c + math.cos(a2) * (r_outer * 0.78), c + math.sin(a2) * (r_outer * 0.78)),
                    (c + math.cos(a1 + 0.15) * (r_inner * 1.15), c + math.sin(a1 + 0.15) * (r_inner * 1.15)),
                ]
                d.polygon(pts, fill=(168, 85, 247, 255), outline=(245, 208, 254, 255))

            # Glowing cyan-white singularity hub
            d.ellipse((c - r_inner * 1.05, c - r_inner * 1.05, c + r_inner * 1.05, c + r_inner * 1.05),
                      fill=(217, 70, 239, 255))
            d.ellipse((c - r_inner * 0.65, c - r_inner * 0.65, c + r_inner * 0.65, c + r_inner * 0.65),
                      fill=(103, 232, 249, 255))
            d.ellipse((c - r_inner * 0.30, c - r_inner * 0.30, c + r_inner * 0.30, c + r_inner * 0.30),
                      fill=(255, 255, 255, 255))

            out = crisp_alpha(im.resize((sz, sz), Image.Resampling.LANCZOS), threshold=95)
            frames.append((out, sz // 2, sz // 2))
        else:
            # Shatter frames 2..7
            step = idx - 2  # 0..5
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

            # Expanding violet ring + flying cyan-magenta shards
            if step <= 2:
                ring_r = hi * (0.20 + 0.14 * step)
                d.ellipse((c - ring_r, c - ring_r, c + ring_r, c + ring_r),
                          outline=(232, 121, 249, 255), width=max(2, int(round(4 * scale_factor))))

            for s in range(6):
                ang = s * (math.pi / 3.0) + step * 0.25
                sx = c + math.cos(ang) * dist
                sy = c + math.sin(ang) * dist
                col = (103, 232, 249, 255) if (s + step) % 2 == 0 else (217, 70, 239, 255)
                if step >= 4:
                    col = (147, 51, 234, 255)
                d.ellipse((sx - shard_r, sy - shard_r, sx + shard_r, sy + shard_r), fill=col)

            out = crisp_alpha(im.resize((sz, sz), Image.Resampling.LANCZOS), threshold=90)
            frames.append((out, sz // 2, sz // 2))
    return frames


def draw_void_plasma_frames(scale_factor: float):
    """8 frames of expanding violet -> ice-cyan -> deep-indigo void plasma cloud."""
    frames = []
    # Colors progress from blinding white-cyan core -> bright magenta -> deep violet wisp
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
        base_sz = 9 + idx * 1.7
        sz = max(3, int(round(base_sz * scale_factor)))
        if sz % 2 == 0:
            sz += 1
        hi = sz * 4
        im = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        c = hi / 2.0
        c_core, c_mid, c_outer = palettes[idx]

        # Organic multi-lobe plasma puff
        lobes = 5 if idx < 5 else 6
        for k in range(lobes):
            ang = k * (2 * math.pi / lobes) + idx * 0.45
            dist = hi * (0.14 + 0.025 * idx)
            r = hi * max(0.14, (0.28 - 0.02 * idx))
            lx = c + math.cos(ang) * dist
            ly = c + math.sin(ang) * dist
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
#    Broad armored iron-and-burnished-gold cathedral battlecruiser with twin
#    prow lance-sponsons, central harmonic lantern spine, and azure drives.
# =============================================================================

def draw_anchorite_master() -> Image.Image:
    # 4x master for target big ~34x38 -> 144x160 canvas
    W, H = 148, 164
    cx, cy = W // 2, H // 2
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # Wide armored flanking cathedral-sponsons (gunmetal steel + bronze trim)
    left_sponson = [
        (cx - 18, cy - 68),
        (cx - 34, cy - 58),
        (cx - 46, cy - 26),
        (cx - 62, cy + 4),
        (cx - 60, cy + 46),
        (cx - 42, cy + 68),
        (cx - 22, cy + 56),
        (cx - 18, cy + 28),
        (cx - 22, cy - 20),
        (cx - 14, cy - 54),
    ]
    right_sponson = [(W - x, y) for (x, y) in left_sponson]
    d.polygon(left_sponson, fill=(52, 60, 74, 255), outline=(188, 146, 62, 255))
    d.polygon(right_sponson, fill=(52, 60, 74, 255), outline=(188, 146, 62, 255))

    # Secondary steel armor plates on sponsons
    left_plate = [
        (cx - 24, cy - 52),
        (cx - 42, cy - 18),
        (cx - 52, cy + 12),
        (cx - 48, cy + 46),
        (cx - 30, cy + 40),
        (cx - 24, cy - 10),
    ]
    right_plate = [(W - x, y) for (x, y) in left_plate]
    d.polygon(left_plate, fill=(84, 96, 114, 255))
    d.polygon(right_plate, fill=(84, 96, 114, 255))

    # Gilded gold prow chevrons / lance emitters (twin muzzle tips!)
    left_emitter = [
        (cx - 18, cy - 72),
        (cx - 28, cy - 56),
        (cx - 22, cy - 42),
        (cx - 14, cy - 52),
    ]
    right_emitter = [(W - x, y) for (x, y) in left_emitter]
    d.polygon(left_emitter, fill=(234, 179, 54, 255), outline=(254, 240, 138, 255))
    d.polygon(right_emitter, fill=(234, 179, 54, 255), outline=(254, 240, 138, 255))

    # Glowing lance tips
    d.ellipse((cx - 23, cy - 75, cx - 15, cy - 65), fill=(255, 245, 190, 255))
    d.ellipse((cx + 15, cy - 75, cx + 23, cy - 65), fill=(255, 245, 190, 255))

    # Heavy cross-bridge connecting twin hulls
    d.rectangle((cx - 30, cy - 14, cx + 30, cy + 44), fill=(42, 48, 60, 255), outline=(170, 128, 48, 255))

    # Central gilded cathedral keel & harmonic lantern core
    keel = [
        (cx, cy - 52),
        (cx + 14, cy - 22),
        (cx + 18, cy + 40),
        (cx + 10, cy + 68),
        (cx - 10, cy + 68),
        (cx - 18, cy + 40),
        (cx - 14, cy - 22),
    ]
    d.polygon(keel, fill=(146, 102, 32, 255), outline=(250, 204, 88, 255))

    # Inner brushed-gold deck
    d.polygon([
        (cx, cy - 40),
        (cx + 9, cy - 14),
        (cx + 11, cy + 38),
        (cx, cy + 56),
        (cx - 11, cy + 38),
        (cx - 9, cy - 14),
    ], fill=(214, 158, 46, 255))

    # Radiant sun-amber harmonic lantern spine
    d.polygon([
        (cx, cy - 28),
        (cx + 6, cy + 4),
        (cx, cy + 34),
        (cx - 6, cy + 4),
    ], fill=(255, 232, 128, 255))
    d.ellipse((cx - 5, cy - 4, cx + 5, cy + 12), fill=(255, 255, 235, 255))

    # Gold shoulder ribs across outer wings
    d.line([(cx - 56, cy + 16), (cx - 24, cy + 16)], fill=(234, 179, 54, 255), width=5)
    d.line([(cx + 24, cy + 16), (cx + 56, cy + 16)], fill=(234, 179, 54, 255), width=5)
    d.line([(cx - 52, cy + 36), (cx - 24, cy + 36)], fill=(214, 158, 46, 255), width=4)
    d.line([(cx + 24, cy + 36), (cx + 52, cy + 36)], fill=(214, 158, 46, 255), width=4)

    # Twin royal-azure rear drive thrusters (strong color contrast with gold hull!)
    for tx in (cx - 34, cx, cx + 34):
        ty = cy + 62 if tx != cx else cy + 68
        d.ellipse((tx - 9, ty - 5, tx + 9, ty + 9), fill=(14, 165, 233, 255))
        d.ellipse((tx - 5, ty - 2, tx + 5, ty + 6), fill=(186, 230, 253, 255))

    return im


def draw_anchor_lance_frames(scale_factor: float):
    """24 frames: 0..15 rotated sun-gold lance bolts, 16..23 golden impact burst."""
    # Master lance bolt facing UP (North), 4x resolution for ~6x16 big
    mw, mh = 28, 68
    im = Image.new("RGBA", (mw, mh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = mw / 2.0, mh / 2.0

    # Outer amber-orange plasma halo
    d.polygon([
        (cx, 3),
        (cx + 10, 22),
        (cx + 7, mh - 10),
        (cx, mh - 2),
        (cx - 7, mh - 10),
        (cx - 10, 22),
    ], fill=(245, 130, 24, 255))

    # Bright gold body
    d.polygon([
        (cx, 7),
        (cx + 6, 22),
        (cx + 4, mh - 14),
        (cx, mh - 6),
        (cx - 4, mh - 14),
        (cx - 6, 22),
    ], fill=(253, 224, 71, 255))

    # Blinding white-gold spear core
    d.polygon([
        (cx, 12),
        (cx + 3, 24),
        (cx + 2, mh - 20),
        (cx, mh - 12),
        (cx - 2, mh - 20),
        (cx - 3, 24),
    ], fill=(255, 255, 240, 255))

    tw = max(3, int(round(7 * scale_factor)))
    th = max(4, int(round(17 * scale_factor)))
    frames = render_16_rotations(im, tw, th, alpha_thresh=90)

    # Impact explosion frames 16..23 (8 frames, crisp golden sunburst)
    for step in range(8):
        sz = max(5, int(round((14 + step * 3.0) * scale_factor)))
        if sz % 2 == 0:
            sz += 1
        hi = sz * 4
        ex = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
        ed = ImageDraw.Draw(ex)
        c = hi / 2.0
        frac = step / 7.0
        # Starburst rays
        num_rays = 8
        for r_i in range(num_rays):
            ang = r_i * (2 * math.pi / num_rays) + step * 0.18
            inner = hi * (0.06 + 0.22 * frac)
            outer = hi * (0.34 + 0.14 * frac)
            col = (254, 240, 138, 255) if step < 4 else (234, 128, 24, 255)
            ed.line(
                [(c + math.cos(ang) * inner, c + math.sin(ang) * inner),
                 (c + math.cos(ang) * outer, c + math.sin(ang) * outer)],
                fill=col,
                width=max(2, int(round((5 - step * 0.4) * scale_factor))),
            )
        if step < 5:
            cr = hi * (0.28 - 0.04 * step)
            ed.ellipse((c - cr, c - cr, c + cr, c + cr), fill=(251, 191, 36, 255))
            if step < 3:
                ed.ellipse((c - cr * 0.55, c - cr * 0.55, c + cr * 0.55, c + cr * 0.55), fill=(255, 255, 245, 255))

        out = crisp_alpha(ex.resize((sz, sz), Image.Resampling.LANCZOS), threshold=90)
        frames.append((out, sz // 2, sz // 2))
    return frames


def draw_anchor_drone_frames(scale_factor: float):
    """16-angle gilded gold & cyan Anchor-Drone interceptors."""
    mw, mh = 28, 32
    im = Image.new("RGBA", (mw, mh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = mw / 2.0, mh / 2.0

    # Swept diamond gold wings
    d.polygon([
        (cx, 2),
        (cx + 12, cy + 4),
        (cx + 6, mh - 3),
        (cx, cy + 5),
        (cx - 6, mh - 3),
        (cx - 12, cy + 4),
    ], fill=(234, 179, 54, 255), outline=(254, 240, 138, 255))

    # Glowing cyan canopy nose
    d.polygon([(cx, 5), (cx + 4, cy + 1), (cx, cy + 5), (cx - 4, cy + 1)], fill=(56, 189, 248, 255))
    d.ellipse((cx - 2, 7, cx + 2, 12), fill=(224, 242, 254, 255))

    tw = max(3, int(round(6 * scale_factor)))
    th = max(3, int(round(7 * scale_factor)))
    return render_16_rotations(im, tw, th, alpha_thresh=80)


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
    weapon_prefix: str,
    weapon_fn,
    special_prefix: str,
    special_fn,
):
    out_dir = ADDON_SHIPS / ship_folder
    out_dir.mkdir(parents=True, exist_ok=True)

    bw, bh = big_dims
    # Hull: big, med (1/2), sml (1/4)
    big_hull = render_16_rotations(master_hi, bw, bh, alpha_thresh=105)
    med_hull = render_16_rotations(master_hi, max(8, bw // 2), max(10, bh // 2), alpha_thresh=95)
    sml_hull = render_16_rotations(master_hi, max(5, bw // 4), max(6, bh // 4), alpha_thresh=85)

    save_ani_frames(out_dir, f"{hull_prefix}-big", big_hull)
    save_ani_frames(out_dir, f"{hull_prefix}-med", med_hull)
    sml_lines = save_ani_frames(out_dir, f"{hull_prefix}-sml", sml_hull)

    # Weapon: big (1.0), med (0.55), sml (0.35)
    save_ani_frames(out_dir, f"{weapon_prefix}-big", weapon_fn(1.0))
    save_ani_frames(out_dir, f"{weapon_prefix}-med", weapon_fn(0.55))
    save_ani_frames(out_dir, f"{weapon_prefix}-sml", weapon_fn(0.35))

    # Special: big (1.0), med (0.55), sml (0.35)
    save_ani_frames(out_dir, f"{special_prefix}-big", special_fn(1.0))
    save_ani_frames(out_dir, f"{special_prefix}-med", special_fn(0.55))
    save_ani_frames(out_dir, f"{special_prefix}-sml", special_fn(0.35))

    # HUD Icons: frame 0 = 16x16 fleet sidebar icon (hotspot 0,0), frame 1 = 36x38 info silhouette
    icon0 = make_icon_frame(master_hi, 16, 16, center_hotspot=False)
    icon1 = make_icon_frame(master_hi, 34, 38, center_hotspot=True)
    save_ani_frames(out_dir, f"{hull_prefix}-icons", [icon0, icon1])

    # Super Melee Icons: frame 0 = 32x31 melee picker icon, frame 1 = 8x8 pip, frames 2..17 = sml 0..15
    melee0 = make_icon_frame(master_hi, 31, 31, center_hotspot=True)
    melee1 = make_icon_frame(master_hi, 8, 8, center_hotspot=True)
    melee_lines = []
    for idx, (im, hx, hy) in enumerate([melee0, melee1]):
        fname = f"{hull_prefix}-meleeicons-{idx:03d}.png"
        im.save(out_dir / fname, "PNG")
        melee_lines.append(f"{fname} -2 -1 {hx} {hy}")
    melee_lines.extend(sml_lines)
    (out_dir / f"{hull_prefix}-meleeicons.ani").write_text("\n".join(melee_lines) + "\n", encoding="utf-8")

    print(f"  [ART] Generated {ship_folder} ({hull_prefix}, {weapon_prefix}, {special_prefix}, icons, meleeicons)")
    return big_hull, weapon_fn(1.0), special_fn(1.0)


def main():
    print("Generating custom Pale Door ship sprites...")
    vs_master = draw_void_shard_master()
    an_master = draw_anchorite_master()

    vs_hull, vs_wpn, vs_spc = build_ship_pack(
        ship_folder="kohrah",
        hull_prefix="marauder",
        master_hi=vs_master,
        big_dims=(30, 44),
        weapon_prefix="buzzsaw",
        weapon_fn=draw_rift_saw_frames,
        special_prefix="gas",
        special_fn=draw_void_plasma_frames,
    )

    an_hull, an_wpn, an_spc = build_ship_pack(
        ship_folder="urquan",
        hull_prefix="dreadnought",
        master_hi=an_master,
        big_dims=(34, 38),
        weapon_prefix="fusion",
        weapon_fn=draw_anchor_lance_frames,
        special_prefix="fighter",
        special_fn=draw_anchor_drone_frames,
    )

    # Optional preview contact sheet if --preview PATH is passed
    import sys
    if len(sys.argv) >= 3 and sys.argv[1] == "--preview":
        out_path = Path(sys.argv[2])
        out_path.parent.mkdir(parents=True, exist_ok=True)
        sheet = Image.new("RGBA", (680, 420), (10, 12, 22, 255))
        draw = ImageDraw.Draw(sheet)

        def paste_zoomed(img, x, y, zoom=3):
            z = img.resize((img.width * zoom, img.height * zoom), Image.Resampling.NEAREST)
            sheet.alpha_composite(z, (x, y))

        # Row 1: Void-Shard (angles 0, 2, 4, 6 + rift-saw + plasma)
        draw.text((16, 10), "STILLNESS VOID-SHARD (3x): Hull Angles 0/2/4/6  |  Rift-Saw & Shatter  |  Void-Plasma", fill=(216, 180, 254, 255))
        for i, ang in enumerate((0, 2, 4, 6)):
            paste_zoomed(vs_hull[ang][0], 16 + i * 115, 36, zoom=2)
        paste_zoomed(vs_wpn[0][0], 485, 50, zoom=3)
        paste_zoomed(vs_wpn[4][0], 555, 42, zoom=2)
        paste_zoomed(vs_spc[1][0], 615, 55, zoom=3)
        paste_zoomed(vs_spc[4][0], 615, 110, zoom=3)

        # Row 2: Penitent Anchorite (angles 0, 2, 4, 6 + anchor lance + burst + drones)
        draw.text((16, 215), "PENITENT ANCHORITE (3x): Hull Angles 0/2/4/6  |  Anchor Lance & Burst  |  Anchor-Drones", fill=(253, 224, 71, 255))
        for i, ang in enumerate((0, 2, 4, 6)):
            paste_zoomed(an_hull[ang][0], 16 + i * 115, 245, zoom=2)
        paste_zoomed(an_wpn[0][0], 490, 255, zoom=3)
        paste_zoomed(an_wpn[18][0], 535, 245, zoom=2)
        paste_zoomed(an_spc[0][0], 615, 255, zoom=4)
        paste_zoomed(an_spc[2][0], 615, 305, zoom=4)

        sheet.convert("RGB").save(out_path, "PNG")
        print(f"  [PREVIEW] Saved contact sheet -> {out_path}")


if __name__ == "__main__":
    main()
