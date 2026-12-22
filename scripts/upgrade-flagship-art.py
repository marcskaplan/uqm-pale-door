#!/usr/bin/env python3
"""Generate Pale Drift 5.0 Vanguard Mk II Rift-Damaged Art & Exotic Weapon Sprites.

Updates:
  1. Intro cutscene slide intro-003.png + public/img/vanguard-damaged.jpg from
     our painted Rift-Damaged Vanguard Mk II illustration.
  2. Rift-scorch / violet shear fractures along the flagship hull in
     outfit-000.png, outfit-red.png, flagshipstatus-000.png, flagshipstatus-red.png.
  3. Brand-new high-energy plasma projectile sprites (blaster-{big,med,sml} 000..026):
       - 0..8   : Rift-Arc Repeater (electric cyan-white)
       - 9..15  : Singularity Lance (cobalt-violet plasma)
       - 16..19 : Hellfire Plasma Orb / Antimatter Bomb Core (solar-crimson & magenta-white)
       - 20..26 : Hellfire Plasma & Antimatter Shockwave Nova (crimson-gold-violet burst)
"""

import io
import math
import zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

REPO = Path(__file__).resolve().parent.parent
BASE_UQM = REPO / "public/assets/mm-0.8.5-content.uqm"
ADDON = REPO / "addon-src/pale-door/base"
DAMAGED_SRC = Path(
    "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/"
    "045a444e-8f20-4ccf-8bec-6179891f7ccb/cutscene_v5_vanguard_damaged_1797905057809.jpg"
)


def install_intro_slide():
    if not DAMAGED_SRC.exists():
        print(f"  [SKIP] {DAMAGED_SRC} not found")
        return
    im = Image.open(DAMAGED_SRC).convert("RGB")
    # 320x200 intro slide
    intro_dst = ADDON / "cutscene/intro/intro-003.png"
    im.resize((320, 200), Image.Resampling.LANCZOS).save(intro_dst, optimize=True)
    # 640x480 web Codex card art
    web_dst = REPO / "public/img/vanguard-damaged.jpg"
    im.resize((640, 480), Image.Resampling.LANCZOS).save(web_dst, quality=88, optimize=True)
    print(f"  [OK] Updated {intro_dst.name} (320x200) and {web_dst.name} (640x480)")


def paint_hull_rift_scars(img_path: Path, is_outfit: bool):
    """Add crisp violet rift-shear fracture streaks + dark scorch marks strictly on non-black hull pixels."""
    im = Image.open(img_path).convert("RGBA")
    w, h = im.size
    src = im.load()
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    if is_outfit:
        # Outfit blueprint (243x187): Vanguard side profile upper (y~20..82) & top profile lower (y~102..172)
        scars = [
            # Forward bow scorch + violet fracture on side silhouette
            [(182, 42), (195, 48), (204, 44), (214, 52)],
            [(128, 34), (138, 41), (146, 39), (156, 48)],
            [(72, 45), (84, 52), (91, 49)],
            # Top-down dorsal spine rift shear marks
            [(165, 132), (178, 138), (188, 134), (198, 141)],
            [(108, 128), (118, 136), (129, 133)],
        ]
        # Dark carbon scorch halo
        for pts in scars:
            draw.line(pts, fill=(18, 10, 28, 155), width=5)
            draw.line(pts, fill=(168, 85, 247, 195), width=2)
            draw.line(pts, fill=(238, 210, 255, 210), width=1)
    else:
        # Flagship status HUD (63x137): vertical ship hull center around x=18..45, y=48..108
        scars = [
            [(24, 54), (30, 59), (35, 57), (39, 63)],
            [(22, 82), (28, 87), (34, 85), (40, 91)],
        ]
        for pts in scars:
            draw.line(pts, fill=(18, 10, 28, 150), width=3)
            draw.line(pts, fill=(175, 95, 255, 190), width=1)

    ov_px = overlay.load()
    # Apply scar overlay ONLY onto existing lit hull pixels (avoid black space/empty slots/borders)
    for y in range(h):
        for x in range(w):
            or_, og, ob, oa = ov_px[x, y]
            if oa == 0:
                continue
            r, g, b, a = src[x, y]
            # Only paint onto ship hull material (not pure black background or pure blue menu box)
            luma = (r * 299 + g * 587 + b * 114) // 1000
            if a > 200 and luma >= 38 and not (b > r + 55 and b > g + 55 and luma < 90):
                alpha = oa / 255.0
                nr = int(r * (1 - alpha) + or_ * alpha)
                ng = int(g * (1 - alpha) + og * alpha)
                nb = int(b * (1 - alpha) + ob * alpha)
                src[x, y] = (nr, ng, nb, a)

    im.convert("RGB").save(img_path, optimize=True)
    print(f"  [OK] Painted Vanguard Mk II rift scars onto {img_path.name}")


def recolor_plasma_frame(base_img: Image.Image, frame_idx: int) -> Image.Image:
    """Transform base flagship blaster frame into vibrant Pale Drift plasma tiers."""
    im = base_img.convert("RGBA")
    w, h = im.size
    px = im.load()

    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            lum = max(r, g, b) / 255.0
            if frame_idx <= 8:
                # Tier 1: Rift-Arc Repeater — crisp electric cyan-white
                nr = int(min(255, 65 + 190 * (lum ** 1.6)))
                ng = int(min(255, 190 + 65 * lum))
                nb = 255
            elif frame_idx <= 15:
                # Tier 2: Singularity Lance — vivid cobalt-violet plasma
                nr = int(min(255, 120 + 135 * (lum ** 1.3)))
                ng = int(min(255, 70 + 165 * (lum ** 1.8)))
                nb = 255
            elif frame_idx <= 19:
                # Tier 3: Hellfire Plasma Orb & Antimatter Bomb Core — blazing crimson-magenta-gold core
                cx, cy = (w - 1) / 2.0, (h - 1) / 2.0
                dist = math.hypot(x - cx, y - cy) / max(1.0, max(w, h) / 2.0)
                if dist < 0.42 or lum > 0.85:
                    nr, ng, nb = 255, int(min(255, 210 + 45 * lum)), int(min(255, 170 + 85 * lum))
                elif dist < 0.72:
                    nr, ng, nb = 255, int(75 + 90 * lum), int(125 + 95 * lum)
                else:
                    nr, ng, nb = int(min(255, 220 + 35 * lum)), 30, int(110 + 90 * lum)
            else:
                # Frames 20..26: Hellfire Plasma / Antimatter Shockwave Nova explosion!
                nr = 255
                ng = int(min(255, 55 + 200 * (lum ** 1.25)))
                nb = int(min(255, 85 + 170 * (lum ** 1.8)))
            px[x, y] = (nr, ng, nb, a)

    return im


def build_blaster_sprites():
    out_dir = ADDON / "ships/flagship"
    out_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(BASE_UQM) as z:
        for size in ("big", "med", "sml"):
            ani_rel = f"base/ships/flagship/blaster-{size}.ani"
            ani_txt = z.read(ani_rel).decode("utf-8")
            (out_dir / f"blaster-{size}.ani").write_text(ani_txt, encoding="utf-8")
            for idx in range(27):
                png_name = f"blaster-{size}-{idx:03d}.png"
                raw = z.read(f"base/ships/flagship/{png_name}")
                base_im = Image.open(io.BytesIO(raw))
                upgraded = recolor_plasma_frame(base_im, idx)
                upgraded.save(out_dir / png_name, optimize=True)
    print("  [OK] Built 81 custom Pale Drift plasma/antimatter projectile sprites (big/med/sml)")


if __name__ == "__main__":
    print("Upgrading Pale Drift 5.0 Vanguard Mk II artwork & exotic weapon sprites...")
    install_intro_slide()
    for name, is_outfit in [
        ("outfit-000.png", True),
        ("outfit-red.png", True),
        ("flagshipstatus-000.png", False),
        ("flagshipstatus-red.png", False),
    ]:
        p = ADDON / "ui" / name
        if p.exists():
            paint_hull_rift_scars(p, is_outfit)
    build_blaster_sprites()
    print("Done!")
