#!/usr/bin/env python3
"""Generate Pale Drift 9.0 ("Wonders & Hulls") Visual Assets:
  1. Rare Survey Planet Colormaps (.ct, 1,182 bytes each):
       - addon-src/pale-door/base/planets/diamond.ct    (Prism-Diamond Core)
       - addon-src/pale-door/base/planets/blackworld.ct (Obsidian Null-World)
  2. Three Brand-New Swappable Flagship Chassis Sprite Suites:
       - wraith : Wraith-Drifter   (Obsidian-Violet Stealth Dart, -2 Echo)
       - aegis  : Aegis Bastion    (Crimson-Bronze Twin-Prow Dreadnought, +50% Batt/+25% Armor)
       - prism  : Prism Sovereign  (Iridescent Crystal-Blue Precursor Tri-Wing, -25% Wpn/Fuel)
     Each chassis gets:
       - flagship-big.ani / flagship-med.ani / flagship-sml.ani (16 angles each)
       - hyperspace.ani (16 angles + 14 portal-shrink frames)
       - flagship-icons.ani (32x47 battle status icon)
       - nav-flagship.ani (16 IP flight angles)
       - ui/flagshipstatus-{wraith,aegis,prism}.png (appended to flagshipstatus.ani as frames 24..26)
       - ui/outfit-{wraith,aegis,prism}.png         (appended to outfit.ani as frames 2..4)
"""

import math
import struct
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

REPO = Path(__file__).resolve().parent.parent
ADDON = REPO / "addon-src" / "pale-door" / "base"
PLANETS_DIR = ADDON / "planets"
UI_DIR = ADDON / "ui"
SHIPS_DIR = ADDON / "ships" / "flagship"


def clamp(v: float, lo: int = 0, hi: int = 255) -> int:
    return max(lo, min(hi, int(round(v))))


def lerp_rgb(a, b, t: float):
    return (
        clamp(a[0] + (b[0] - a[0]) * t),
        clamp(a[1] + (b[1] - a[1]) * t),
        clamp(a[2] + (b[2] - a[2]) * t),
    )


def build_band_ramp(hi_rgb, mid_rgb, lo_rgb):
    out = []
    for i in range(32):
        t = i / 31.0
        if t < 0.55:
            c = lerp_rgb(hi_rgb, mid_rgb, t / 0.55)
        else:
            c = lerp_rgb(mid_rgb, lo_rgb, (t - 0.55) / 0.45)
        out.append(c)
    return out


def shift_climate_special(rgb, climate: int, mode: str):
    r, g, b = rgb
    if mode == "diamond":
        if climate == 0:  # Cold: extra icy-cyan refraction
            return (clamp(r * 0.90 + 16), clamp(g * 0.98 + 18), clamp(b * 1.05 + 24))
        if climate == 2:  # Hot: rose-prism diamond fire
            return (clamp(r * 1.08 + 20), clamp(g * 0.92 + 8), clamp(b * 0.96 + 12))
        return (clamp(r), clamp(g), clamp(b))
    else:  # blackworld
        if climate == 0:  # Cold: deep indigo-violet fissure glow
            return (clamp(r * 0.85), clamp(g * 0.90), clamp(b * 1.15 + 10))
        if climate == 2:  # Hot: amber-magenta Under-Space magma fissures
            return (clamp(r * 1.18 + 12), clamp(g * 0.88), clamp(b * 0.82))
        return (clamp(r), clamp(g), clamp(b))


def write_ct(path: Path, bands_temperate, mode: str):
    buf = bytearray(struct.pack(">6I", 0xFFFFFFFF, 3, 0, 386, 386, 386))
    for climate in (0, 1, 2):
        buf.extend((128, 255))
        for hi_rgb, mid_rgb, lo_rgb in bands_temperate:
            c_hi = shift_climate_special(hi_rgb, climate, mode)
            c_mid = shift_climate_special(mid_rgb, climate, mode)
            c_lo = shift_climate_special(lo_rgb, climate, mode)
            for r, g, b in build_band_ramp(c_hi, c_mid, c_lo):
                buf.extend((r, g, b))
    assert len(buf) == 1182, f"Bad .ct size {len(buf)}"
    path.write_bytes(bytes(buf))
    print(f"  [OK] Wrote {path.relative_to(REPO)} ({len(buf)} bytes)")


def generate_wonder_colormaps():
    PLANETS_DIR.mkdir(parents=True, exist_ok=True)
    # 1. Diamond World (Prism-Diamond Core): refractive crystal shelves, cyan-violet facets, blinding white peaks
    diamond_bands = [
        ((118, 232, 255), (42, 128, 212), (14, 34, 82)),    # Deep prism-sapphire cleavage basins
        ((204, 240, 255), (126, 178, 236), (48, 72, 126)),  # Faceted ice-diamond plains
        ((244, 214, 255), (186, 148, 234), (72, 54, 114)),  # Refractive violet-prism ridges
        ((255, 255, 255), (232, 250, 255), (138, 174, 208)),# Blinding pure diamond spires
    ]
    write_ct(PLANETS_DIR / "diamond.ct", diamond_bands, "diamond")

    # 2. Black World (Obsidian Null-World): pitch-black light-drinking obsidian plains + razor violet-gold cracks
    black_bands = [
        ((18, 12, 28), (8, 5, 14), (2, 1, 4)),              # Light-drinking pitch-black obsidian abyss
        ((38, 24, 58), (18, 11, 30), (5, 3, 10)),           # Matte basalt-obsidian shelf
        ((164, 72, 255), (78, 24, 146), (20, 6, 42)),       # Glowing Under-Space violet fissure lines
        ((255, 214, 118), (196, 118, 248), (52, 20, 88)),   # Radiant gold-violet rift scar crests
    ]
    write_ct(PLANETS_DIR / "blackworld.ct", black_bands, "black")


# ---------------------------------------------------------------------------
# Procedural 4x-Supersampled Flagship Chassis Artwork (facing UP / North = 0)
# ---------------------------------------------------------------------------

def draw_wraith_master(size: int = 240) -> Image.Image:
    """Wraith-Drifter: Sleek obsidian-violet stealth dart with twin forward needle prongs."""
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = size // 2, size // 2
    s = size / 240.0

    def pt(x, y):
        return (cx + x * s, cy + y * s)

    # Outer swept stealth wings (dark obsidian-indigo)
    wing_outer = [
        pt(0, -104), pt(14, -76), pt(24, -42), pt(66, 26),
        pt(78, 72), pt(50, 86), pt(26, 62), pt(14, 88),
        pt(0, 74), pt(-14, 88), pt(-26, 62), pt(-50, 86),
        pt(-78, 72), pt(-66, 26), pt(-24, -42), pt(-14, -76),
    ]
    d.polygon(wing_outer, fill=(24, 18, 42, 255), outline=(126, 86, 214, 255))

    # Swept razor stealth strakes (mid slate-violet)
    inner_body = [
        pt(0, -100), pt(12, -62), pt(48, 30), pt(58, 66),
        pt(38, 72), pt(18, 48), pt(0, 68),
        pt(-18, 48), pt(-38, 72), pt(-58, 66), pt(-48, 30), pt(-12, -62),
    ]
    d.polygon(inner_body, fill=(48, 36, 82, 255), outline=(168, 124, 248, 255))

    # Twin forward stealth sensor needles
    for sign in (-1, 1):
        prong = [pt(sign * 16, -98), pt(sign * 24, -48), pt(sign * 12, -46)]
        d.polygon(prong, fill=(68, 52, 114, 255), outline=(194, 146, 255, 255))
        # Luminous magenta-cyan stealth phase trim along leading edge
        d.line([pt(sign * 16, -70), pt(sign * 56, 36), pt(sign * 66, 68)],
               fill=(218, 92, 255, 255), width=max(2, int(4 * s)))
        d.line([pt(sign * 18, -58), pt(sign * 46, 26)],
               fill=(112, 242, 255, 235), width=max(1, int(2 * s)))

    # Central stealth spine & faceted cockpit
    spine = [pt(0, -90), pt(11, -30), pt(15, 42), pt(0, 62), pt(-15, 42), pt(-11, -30)]
    d.polygon(spine, fill=(76, 62, 124, 255), outline=(198, 168, 255, 255))
    cockpit = [pt(0, -68), pt(7, -38), pt(0, -20), pt(-7, -38)]
    d.polygon(cockpit, fill=(96, 244, 255, 255), outline=(235, 255, 255, 255))

    # Twin whisper-ion rear exhaust plumes (muted violet-cyan)
    for sign in (-1, 1):
        d.ellipse([cx + (sign * 28 - 9) * s, cy + 68 * s, cx + (sign * 28 + 9) * s, cy + 92 * s],
                  fill=(146, 76, 255, 255))
        d.ellipse([cx + (sign * 28 - 5) * s, cy + 72 * s, cx + (sign * 28 + 5) * s, cy + 86 * s],
                  fill=(188, 246, 255, 255))
    return im


def draw_aegis_master(size: int = 240) -> Image.Image:
    """Aegis Bastion: Heavy crimson-bronze twin-prow siege dreadnought with armored sponsons."""
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = size // 2, size // 2
    s = size / 240.0

    def pt(x, y):
        return (cx + x * s, cy + y * s)

    # Heavy armored outer hull with broad twin siege prows & thick flank bulwarks
    outer = [
        pt(-34, -98), pt(-14, -98), pt(-10, -66), pt(10, -66), pt(14, -98), pt(34, -98),
        pt(54, -52), pt(84, -12), pt(88, 54), pt(66, 92), pt(28, 92), pt(20, 78),
        pt(-20, 78), pt(-28, 92), pt(-66, 92), pt(-88, 54), pt(-84, -12), pt(-54, -52),
    ]
    d.polygon(outer, fill=(96, 30, 26, 255), outline=(238, 174, 88, 255))

    # Mid bronze-crimson plated deck
    deck = [
        pt(-28, -88), pt(-18, -88), pt(-14, -52), pt(14, -52), pt(18, -88), pt(28, -88),
        pt(46, -42), pt(70, -4), pt(72, 48), pt(54, 78), pt(-54, 78), pt(-72, 48),
        pt(-70, -4), pt(-46, -42),
    ]
    d.polygon(deck, fill=(148, 48, 36, 255), outline=(252, 198, 108, 255))

    # Reinforced dorsal fortress citadel (gold-bronze plates)
    citadel = [pt(0, -60), pt(26, -24), pt(28, 56), pt(0, 70), pt(-28, 56), pt(-26, -24)]
    d.polygon(citadel, fill=(186, 128, 58, 255), outline=(255, 228, 152, 255))

    # Armored bulkhead ribs & siege emitter strips
    for sign in (-1, 1):
        d.polygon(
            [pt(sign * 42, -32), pt(sign * 66, -2), pt(sign * 66, 42), pt(sign * 42, 56)],
            fill=(118, 38, 30, 255), outline=(245, 184, 92, 255),
        )
        # Glowing furnace-orange siege conduits on twin prows
        d.line([pt(sign * 24, -90), pt(sign * 24, -46)], fill=(255, 196, 74, 255), width=max(2, int(6 * s)))
        d.line([pt(sign * 52, -10), pt(sign * 52, 42)], fill=(255, 148, 46, 255), width=max(2, int(5 * s)))

    # Glowing amber bridge visor & central reactor core
    d.polygon([pt(-14, -36), pt(14, -36), pt(10, -20), pt(-10, -20)], fill=(255, 232, 118, 255))
    d.ellipse([cx - 12 * s, cy + 8 * s, cx + 12 * s, cy + 32 * s],
              fill=(255, 122, 36, 255), outline=(255, 238, 156, 255))
    d.ellipse([cx - 6 * s, cy + 14 * s, cx + 6 * s, cy + 26 * s], fill=(255, 250, 214, 255))

    # Quad heavy amber-white siege engines
    for ex in (-52, -34, 34, 52):
        d.rectangle([cx + (ex - 7) * s, cy + 82 * s, cx + (ex + 7) * s, cy + 98 * s],
                    fill=(255, 154, 42, 255))
        d.rectangle([cx + (ex - 4) * s, cy + 86 * s, cx + (ex + 4) * s, cy + 96 * s],
                    fill=(255, 244, 186, 255))
    return im


def draw_prism_master(size: int = 240) -> Image.Image:
    """Prism Sovereign: Iridescent crystal-blue & pearl-gold Precursor/Arilou tri-wing cutter."""
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = size // 2, size // 2
    s = size / 240.0

    def pt(x, y):
        return (cx + x * s, cy + y * s)

    # Swept crescent crystal wings (forward-swept Precursor blades)
    wings = [
        pt(0, -104), pt(16, -64), pt(38, -28), pt(74, -56), pt(84, -22),
        pt(62, 38), pt(36, 78), pt(18, 62), pt(0, 96),
        pt(-18, 62), pt(-36, 78), pt(-62, 38), pt(-84, -22), pt(-74, -56),
        pt(-38, -28), pt(-16, -64),
    ]
    d.polygon(wings, fill=(28, 108, 184, 255), outline=(176, 246, 255, 255))

    # Inner crystalline pearl-cyan facets
    inner = [
        pt(0, -92), pt(14, -46), pt(64, -36), pt(48, 28), pt(24, 60),
        pt(0, 82), pt(-24, 60), pt(-48, 28), pt(-64, -36), pt(-14, -46),
    ]
    d.polygon(inner, fill=(76, 178, 244, 255), outline=(228, 252, 255, 255))

    # Iridescent gold & prism-violet harmonic inlays
    for sign in (-1, 1):
        d.polygon(
            [pt(sign * 34, -22), pt(sign * 70, -44), pt(sign * 66, -16), pt(sign * 42, 22)],
            fill=(154, 118, 255, 255), outline=(246, 232, 162, 255),
        )
        d.line([pt(sign * 20, -40), pt(sign * 58, -32), pt(sign * 36, 54)],
               fill=(255, 236, 146, 255), width=max(2, int(4 * s)))

    # Central harmonic ring & white-diamond Precursor core
    d.ellipse([cx - 22 * s, cy - 26 * s, cx + 22 * s, cy + 18 * s],
              fill=(24, 68, 138, 255), outline=(255, 238, 152, 255), width=max(2, int(4 * s)))
    d.ellipse([cx - 14 * s, cy - 18 * s, cx + 14 * s, cy + 10 * s],
              fill=(132, 248, 255, 255), outline=(255, 255, 255, 255))
    d.ellipse([cx - 7 * s, cy - 11 * s, cx + 7 * s, cy + 3 * s], fill=(255, 255, 255, 255))

    # Forward needle crystal prow & radiant rear prism thruster
    d.polygon([pt(0, -100), pt(8, -56), pt(0, -34), pt(-8, -56)], fill=(236, 252, 255, 255))
    d.polygon([pt(0, 56), pt(11, 74), pt(0, 98), pt(-11, 74)], fill=(116, 248, 255, 255))
    d.polygon([pt(0, 64), pt(6, 76), pt(0, 90), pt(-6, 76)], fill=(255, 255, 255, 255))
    return im


def trim_and_hotspot(im: Image.Image):
    """Trim transparent margin while preserving exact geometric center as UQM hotspot."""
    w, h = im.size
    cx, cy = w / 2.0, h / 2.0
    bbox = im.getbbox()
    if not bbox:
        return im.crop((0, 0, 4, 4)), 2, 2
    x0, y0, x1, y1 = bbox
    # Pad 1px so edges never clip
    x0 = max(0, x0 - 1)
    y0 = max(0, y0 - 1)
    x1 = min(w, x1 + 1)
    y1 = min(h, y1 + 1)
    cropped = im.crop((x0, y0, x1, y1))
    hx = int(round(cx - x0))
    hy = int(round(cy - y0))
    return cropped, hx, hy


def crisp_alpha(im: Image.Image, thresh: int = 96) -> Image.Image:
    """Clean anti-aliased alpha fringe into crisp UQM pixel-art edges."""
    out = im.copy()
    px = out.load()
    w, h = out.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < thresh:
                px[x, y] = (0, 0, 0, 0)
            else:
                px[x, y] = (r, g, b, 255)
    return out


def build_chassis_sprite_suite(key: str, master: Image.Image):
    out_dir = SHIPS_DIR / key
    out_dir.mkdir(parents=True, exist_ok=True)

    # 16 angles: UQM facing 0 = UP, increasing clockwise by 22.5 deg (PIL rotate is CCW, so -angle!)
    scales = {
        "big": 54,
        "med": 30,
        "sml": 16,
        "nav": 15,
    }
    for tag, target_px in scales.items():
        ani_lines = []
        prefix = "nav-flagship" if tag == "nav" else f"flagship-{tag}"
        for idx in range(16):
            angle_deg = -idx * 22.5
            rot = master.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=False)
            small = rot.resize((target_px, target_px), Image.Resampling.LANCZOS)
            small = crisp_alpha(small, thresh=92 if target_px >= 28 else 72)
            trimmed, hx, hy = trim_and_hotspot(small)
            fname = f"{prefix}-{idx:03d}.png"
            trimmed.save(out_dir / fname, optimize=True)
            ani_lines.append(f"{fname} -2 -1 {hx} {hy}")
        (out_dir / f"{prefix}.ani").write_text("\n".join(ani_lines) + "\n", encoding="utf-8")

    # Hyperspace (30 frames: 0..15 normal 16 angles + 16..29 vortex-shrink frames!)
    hs_lines = []
    for idx in range(16):
        rot = master.rotate(-idx * 22.5, resample=Image.Resampling.BICUBIC, expand=False)
        small = crisp_alpha(rot.resize((52, 52), Image.Resampling.LANCZOS), thresh=90)
        trimmed, hx, hy = trim_and_hotspot(small)
        fname = f"hyperspace-{idx:03d}.png"
        trimmed.save(out_dir / fname, optimize=True)
        hs_lines.append(f"{fname} -2 -1 {hx} {hy}")
    for k in range(14):
        idx = 16 + k
        t = (k + 1) / 14.0
        px_sz = max(10, int(round(52 * (1.0 - 0.78 * t))))
        rot = master.rotate(-k * 36.0, resample=Image.Resampling.BICUBIC, expand=False)
        small = crisp_alpha(rot.resize((px_sz, px_sz), Image.Resampling.LANCZOS), thresh=70)
        trimmed, hx, hy = trim_and_hotspot(small)
        fname = f"hyperspace-{idx:03d}.png"
        trimmed.save(out_dir / fname, optimize=True)
        hs_lines.append(f"{fname} -2 -1 {hx} {hy}")
    (out_dir / "hyperspace.ani").write_text("\n".join(hs_lines) + "\n", encoding="utf-8")

    # Battle icon (32x47 RGBA, single frame)
    icon = Image.new("RGBA", (32, 47), (0, 0, 0, 0))
    scaled_icon = crisp_alpha(master.resize((44, 44), Image.Resampling.LANCZOS), thresh=88)
    tb = scaled_icon.getbbox()
    if tb:
        crop = scaled_icon.crop(tb)
        crop.thumbnail((30, 45), Image.Resampling.LANCZOS)
        crop = crisp_alpha(crop, thresh=80)
        ox = (32 - crop.width) // 2
        oy = (47 - crop.height) // 2
        icon.paste(crop, (ox, oy), crop)
    icon.save(out_dir / "flagship-icons-000.png", optimize=True)
    (out_dir / "flagship-icons.ani").write_text("flagship-icons-000.png -2 -1 16 23\n", encoding="utf-8")

    print(f"  [OK] Built full combat/HS/IP/icon sprite suite for '{key}' ({out_dir.relative_to(REPO)})")


def build_hud_and_outfit_art(masters: dict):
    """Build flagshipstatus-{wraith,aegis,prism}.png (63x137) & outfit-{wraith,aegis,prism}.png (243x187)."""
    base_hud = Image.open(UI_DIR / "flagshipstatus-000.png").convert("RGB")
    base_outfit = Image.open(UI_DIR / "outfit-000.png").convert("RGB")

    # Palette themes for HUD & Outfit drydock re-styling
    themes = {
        "wraith": {
            "hud_bg_tint": (14, 10, 26),
            "hull_hi": (148, 104, 232),
            "hull_mid": (62, 44, 108),
            "hull_dark": (28, 20, 52),
            "accent": (218, 92, 255),
            "glow": (112, 242, 255),
            "outfit_hull": (74, 52, 128),
            "outfit_edge": (176, 122, 252),
            "outfit_engine": (178, 86, 255),
        },
        "aegis": {
            "hud_bg_tint": (24, 12, 12),
            "hull_hi": (244, 184, 92),
            "hull_mid": (152, 52, 38),
            "hull_dark": (84, 24, 20),
            "accent": (255, 198, 78),
            "glow": (255, 134, 44),
            "outfit_hull": (146, 52, 38),
            "outfit_edge": (242, 182, 86),
            "outfit_engine": (255, 154, 42),
        },
        "prism": {
            "hud_bg_tint": (10, 18, 32),
            "hull_hi": (192, 246, 255),
            "hull_mid": (62, 152, 224),
            "hull_dark": (24, 72, 142),
            "accent": (255, 236, 146),
            "glow": (122, 248, 255),
            "outfit_hull": (56, 138, 212),
            "outfit_edge": (178, 244, 255),
            "outfit_engine": (126, 248, 255),
        },
    }

    for key, th in themes.items():
        # --- 1. Right-hand HUD schematic (63x137) ---
        hud = base_hud.copy()
        d = ImageDraw.Draw(hud)
        # Clear old Vanguard hull area (preserve CAPTAIN bar, FUEL, CREW, bottom green bar, & crisp grid!)
        grid_x0, grid_y0, grid_x1, grid_y1 = 7, 38, 56, 106
        d.rectangle([grid_x0, grid_y0, grid_x1, grid_y1], fill=(8, 12, 22))
        # Redraw subtle tactical grid lines inside bay box
        for gx in range(11, 56, 7):
            d.line([(gx, grid_y0), (gx, grid_y1)], fill=(18, 28, 44))
        for gy in range(42, 106, 7):
            d.line([(grid_x0, gy), (grid_x1, gy)], fill=(18, 28, 44))

        # Paste scaled crisp chassis silhouette centered in HUD bay (x=31, y=73)
        sil = crisp_alpha(masters[key].resize((58, 66), Image.Resampling.LANCZOS), thresh=88)
        hud.paste(sil, (31 - sil.width // 2, 72 - sil.height // 2), sil)

        # Carve clean central vertical module slot spine (x=27..35, y=51..100) so UQM's 16 module stripes pop!
        d.rectangle([26, 51, 36, 101], fill=(16, 24, 38), outline=th["hull_hi"])
        hud.save(UI_DIR / f"flagshipstatus-{key}.png", optimize=True)

        # --- 2. Outfit Drydock Blueprint (243x187) ---
        # Recolor existing Vanguard structural hull pixels to chassis theme while preserving grid & slot outlines!
        out = base_outfit.copy()
        px = out.load()
        w, h = out.size
        hr, hg, hb = th["outfit_hull"]
        er, eg, eb = th["outfit_edge"]
        gr, gg, gb = th["outfit_engine"]
        for y in range(h):
            for x in range(w):
                r, g, b = px[x, y]
                # Keep dark grid / background untouched
                if r < 34 and g < 44 and b < 60:
                    continue
                # Engine / bridge neon-green glow pixels -> chassis signature engine glow
                if g > r + 40 and g > b + 30:
                    lum = g / 255.0
                    px[x, y] = (clamp(gr * lum), clamp(gg * lum), clamp(gb * lum))
                # Violet rift scars -> keep crisp accent on Wraith, polish into chassis highlight on Aegis/Prism
                elif r > 130 and b > 150 and g < 150:
                    px[x, y] = th["accent"]
                else:
                    # Hull structure steel-grey/cyan pixels -> blend with chassis armor palette
                    lum = (r * 0.299 + g * 0.587 + b * 0.114) / 255.0
                    if lum > 0.55:
                        px[x, y] = (clamp(er * (0.65 + 0.35 * lum)),
                                    clamp(eg * (0.65 + 0.35 * lum)),
                                    clamp(eb * (0.65 + 0.35 * lum)))
                    else:
                        px[x, y] = (clamp(hr * (0.55 + 0.75 * lum)),
                                    clamp(hg * (0.55 + 0.75 * lum)),
                                    clamp(hb * (0.55 + 0.75 * lum)))

        # Stamp a clean mini top-down chassis emblem badge in the upper-center drydock header
        mini = crisp_alpha(masters[key].resize((22, 22), Image.Resampling.LANCZOS), thresh=84)
        out.paste(mini, (216, 4), mini)
        out.save(UI_DIR / f"outfit-{key}.png", optimize=True)
        print(f"  [OK] Built HUD schematic + Outfit drydock art for '{key}'")

    # Append frames 24..26 to flagshipstatus.ani idempotently
    fs_ani = UI_DIR / "flagshipstatus.ani"
    lines = [ln for ln in fs_ani.read_text(encoding="utf-8").splitlines()
             if ln.strip() and not any(k in ln for k in ("-wraith.png", "-aegis.png", "-prism.png"))]
    assert len(lines) == 24, f"Expected 24 base lines in flagshipstatus.ani, got {len(lines)}"
    lines.append("flagshipstatus-wraith.png -2 -1 -1 -1")
    lines.append("flagshipstatus-aegis.png -2 -1 -1 -1")
    lines.append("flagshipstatus-prism.png -2 -1 -1 -1")
    fs_ani.write_text("\n".join(lines) + "\n", encoding="utf-8")

    # Append frames 2..4 to outfit.ani idempotently
    of_ani = UI_DIR / "outfit.ani"
    olines = [ln for ln in of_ani.read_text(encoding="utf-8").splitlines()
              if ln.strip() and not any(k in ln for k in ("-wraith.png", "-aegis.png", "-prism.png"))]
    assert len(olines) == 2, f"Expected 2 base lines in outfit.ani, got {len(olines)}"
    olines.append("outfit-wraith.png -2 -1 0 0")
    olines.append("outfit-aegis.png -2 -1 0 0")
    olines.append("outfit-prism.png -2 -1 0 0")
    of_ani.write_text("\n".join(olines) + "\n", encoding="utf-8")
    print("  [OK] Updated flagshipstatus.ani (27 frames) and outfit.ani (5 frames)")


def save_preview_sheet(masters: dict):
    """Save a crisp preview contact sheet in /tmp to visually inspect all 3 chassis & HUDs."""
    sheet = Image.new("RGB", (760, 280), (10, 14, 24))
    d = ImageDraw.Draw(sheet)
    x = 20
    for key, label in [("wraith", "WRAITH-DRIFTER"), ("aegis", "AEGIS BASTION"), ("prism", "PRISM SOVEREIGN")]:
        m = masters[key].resize((140, 140), Image.Resampling.LANCZOS)
        sheet.paste(m, (x, 26), m)
        hud = Image.open(UI_DIR / f"flagshipstatus-{key}.png")
        sheet.paste(hud, (x + 152, 26))
        d.text((x + 10, 178), label, fill=(220, 240, 255))
        x += 245
    sheet.save("/tmp/pd9_chassis_preview.png")
    print("  [OK] Saved visual contact sheet -> /tmp/pd9_chassis_preview.png")


if __name__ == "__main__":
    print("Generating Pale Drift 9.0 Wonders & Hulls assets...")
    generate_wonder_colormaps()
    masters = {
        "wraith": draw_wraith_master(240),
        "aegis": draw_aegis_master(240),
        "prism": draw_prism_master(240),
    }
    for key, m in masters.items():
        build_chassis_sprite_suite(key, m)
    build_hud_and_outfit_art(masters)
    save_preview_sheet(masters)
    print("All Pale Drift 9.0 assets generated cleanly!")
