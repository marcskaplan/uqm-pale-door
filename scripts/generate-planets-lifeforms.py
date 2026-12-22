#!/usr/bin/env python3
"""Generate Pale Drift 6.0 Exotic Planet Topographies (.ct), Custom Shaded
Orbital Planet Globes (*-{big,med,sml}.ani), and 26 Animated Alien Surface
Lifeforms (lifea..lifez + lifecan) for UQM: Beyond the Pale Door.

Outputs:
  - addon-src/pale-door/base/planets/*.ct            (41 custom 1,182-byte tri-climate colormaps)
  - addon-src/pale-door/base/planets/*-{big,med,sml} (59 custom 3D-shaded orbital globes x 3 sizes)
  - addon-src/pale-door/base/lander/bio/life{a..z}   (26 brand-new 4-frame animated xenofauna + lifecan)

All generated assets are indexed cleanly by scripts/build-addon.py into pale-door.rmp.
"""

import math
import struct
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
PLANETS_DIR = ROOT / "addon-src" / "pale-door" / "base" / "planets"
BIO_DIR = ROOT / "addon-src" / "pale-door" / "base" / "lander" / "bio"


def clamp(v: float, lo: int = 0, hi: int = 255) -> int:
    return max(lo, min(hi, int(round(v))))


def lerp_rgb(a, b, t: float):
    return (
        clamp(a[0] + (b[0] - a[0]) * t),
        clamp(a[1] + (b[1] - a[1]) * t),
        clamp(a[2] + (b[2] - a[2]) * t),
    )


def shift_climate(rgb, climate: int):
    """Shift a temperate RGB color toward Cold (0) or Hot (2) climate."""
    r, g, b = rgb
    if climate == 0:  # Cold: frosty pale-blue shift
        return (
            clamp(r * 0.78 + 38),
            clamp(g * 0.88 + 44),
            clamp(b * 0.96 + 56),
        )
    if climate == 2:  # Hot: volcanic amber-crimson shift
        return (
            clamp(r * 1.14 + 34),
            clamp(g * 0.86 + 14),
            clamp(b * 0.62),
        )
    return (clamp(r), clamp(g), clamp(b))


def build_band_ramp(hi_rgb, mid_rgb, lo_rgb):
    """Build 32-entry bright -> mid -> deep-shadow ramp matching UQM plangen.c lighting."""
    out = []
    for i in range(32):
        t = i / 31.0
        if t < 0.55:
            c = lerp_rgb(hi_rgb, mid_rgb, t / 0.55)
        else:
            c = lerp_rgb(mid_rgb, lo_rgb, (t - 0.55) / 0.45)
        out.append(c)
    return out


def write_ct(path: Path, bands_temperate):
    """Write a valid 1,182-byte UQM .ct binary color table (3 climate variants x 4 bands x 32 shades)."""
    # Exact UQM BINTAB colortable header: 0xFFFFFFFF, count=3, 0, len0=386, len1=386, len2=386
    buf = bytearray(struct.pack(">6I", 0xFFFFFFFF, 3, 0, 386, 386, 386))
    for climate in (0, 1, 2):
        buf.extend((128, 255))
        for hi_rgb, mid_rgb, lo_rgb in bands_temperate:
            c_hi = shift_climate(hi_rgb, climate)
            c_mid = shift_climate(mid_rgb, climate)
            c_lo = shift_climate(lo_rgb, climate)
            for r, g, b in build_band_ramp(c_hi, c_mid, c_lo):
                buf.extend((r, g, b))
    assert len(buf) == 1182, f"Bad .ct size {len(buf)}"
    path.write_bytes(bytes(buf))


# 41 bespoke Pale Drift planetary biome palettes:
# Each entry defines 4 elevation bands: [(hi, mid, lo) x 4] (Basin/Sea, Lowland, Highland, Peak)
CT_BIOMES = {
    "water": [
        ((72, 232, 248), (18, 118, 198), (4, 18, 52)),      # Bioluminescent Pelagic-Drift sea
        ((96, 224, 152), (34, 134, 88), (10, 34, 22)),      # Teal-emerald archipelagos
        ((212, 188, 118), (128, 96, 54), (36, 22, 10)),     # Warm ochre highlands
        ((244, 250, 255), (164, 192, 214), (44, 58, 72)),   # Pale-mist peaks
    ],
    "pellucid": [
        ((96, 245, 255), (34, 118, 210), (10, 14, 58)),     # Rift-Glass mirror seas
        ((198, 232, 255), (112, 148, 224), (28, 36, 86)),   # Glass crystalline shelves
        ((232, 178, 255), (138, 86, 196), (34, 16, 62)),    # Iridescent amethyst fault plates
        ((255, 255, 255), (190, 238, 255), (58, 86, 116)),  # Blinding prism ridges
    ],
    "purple": [
        ((186, 98, 255), (92, 32, 168), (18, 4, 44)),       # Stillness-Touched void basins
        ((230, 136, 255), (136, 56, 194), (34, 10, 56)),    # Ultraviolet plains
        ((196, 190, 238), (102, 92, 144), (24, 20, 42)),    # Ghostly pale-silver ridges
        ((246, 244, 255), (168, 154, 210), (42, 34, 62)),   # Still-frost spires
    ],
    "emerald": [
        ((48, 242, 196), (14, 138, 112), (4, 34, 28)),      # Viridian-Reef lagoons
        ((104, 250, 118), (34, 156, 58), (8, 40, 14)),      # Lush bioluminescent reefs
        ((198, 238, 94), (108, 144, 36), (26, 38, 8)),      # Chartreuse canopy plateaus
        ((236, 255, 208), (134, 188, 118), (30, 52, 28)),   # Luminous emerald peaks
    ],
    "green": [
        ((32, 210, 164), (12, 102, 86), (4, 26, 24)),       # Spore-Canopy mire
        ((118, 246, 134), (44, 152, 62), (10, 40, 18)),     # Neon-mint spore plains
        ((220, 196, 78), (126, 104, 30), (34, 24, 6)),      # Amber fungal hills
        ((246, 252, 184), (156, 178, 92), (38, 46, 20)),    # Spore-crown peaks
    ],
    "banded": [
        ((64, 196, 218), (22, 96, 128), (6, 22, 40)),       # Mycelial-Spore / Caustic-Salt bands
        ((108, 236, 158), (38, 140, 92), (10, 38, 24)),     # Living mycelial terraces
        ((244, 192, 92), (156, 102, 34), (44, 22, 6)),      # Saffron spore-domes
        ((255, 244, 212), (186, 162, 122), (52, 42, 26)),   # Cream calcified crests
    ],
    "sapphire": [
        ((64, 178, 255), (20, 82, 210), (4, 16, 68)),       # Lattice-Sapphire chasms
        ((134, 218, 255), (56, 128, 228), (14, 32, 82)),    # Crystal lattice flats
        ((198, 228, 255), (108, 150, 214), (26, 44, 78)),   # Geometric azure mesas
        ((255, 255, 255), (196, 228, 255), (62, 84, 118)),  # Diamond spires
    ],
    "rainbow": [
        ((112, 92, 255), (42, 24, 178), (10, 4, 52)),       # Precursor-Beacon harmonic indigo
        ((255, 86, 214), (168, 28, 134), (48, 6, 38)),      # Prismatic magenta band
        ((58, 248, 224), (18, 152, 146), (4, 42, 44)),      # Electric aurora cyan-emerald
        ((255, 236, 110), (218, 154, 28), (64, 38, 4)),     # Radiant gold-prism peaks
    ],
    "shattered": [
        ((255, 92, 54), (178, 28, 14), (48, 4, 2)),         # Rift-Shattered molten fault abyss
        ((88, 96, 126), (38, 42, 62), (10, 10, 20)),        # Fractured obsidian crust
        ((148, 162, 198), (74, 82, 112), (20, 22, 36)),     # Shattered basalt plates
        ((120, 252, 244), (44, 168, 180), (12, 44, 54)),    # Glowing rift-energy ridges
    ],
    "orange": [
        ((255, 216, 72), (236, 98, 12), (82, 16, 0)),       # Furnace-Caldera magma rivers
        ((152, 84, 62), (76, 36, 24), (22, 8, 6)),          # Charred basalt crust
        ((224, 130, 62), (128, 56, 20), (36, 12, 4)),       # Scorched copper ridges
        ((255, 238, 162), (212, 134, 48), (66, 30, 6)),     # Incandescent caldera vents
    ],
    "dust": [
        ((228, 62, 92), (126, 22, 44), (34, 4, 12)),        # Under-Scar crimson rift basins
        ((216, 126, 96), (124, 58, 42), (34, 14, 10)),      # Scorched ash dunes
        ((182, 106, 98), (98, 48, 48), (28, 12, 14)),       # Weathered terracotta mesas
        ((252, 204, 186), (168, 112, 98), (48, 28, 24)),    # Glowing rose-ash peaks
    ],
    "ruby": [
        ((255, 68, 124), (162, 18, 62), (48, 4, 18)),       # Crimson-Quartz canyons
        ((244, 114, 152), (144, 42, 78), (42, 10, 22)),     # Faceted ruby plains
        ((255, 174, 136), (168, 84, 62), (48, 20, 14)),     # Rose-gold crystal ridges
        ((255, 234, 242), (212, 142, 168), (64, 34, 46)),   # Gleaming quartz spires
    ],
    "opalescent": [
        ((118, 218, 255), (46, 122, 188), (12, 30, 62)),    # Pale-Opal mother-of-pearl sea
        ((252, 178, 234), (168, 92, 156), (48, 22, 48)),    # Iridescent rose-opal flats
        ((164, 248, 216), (78, 166, 142), (20, 48, 42)),    # Mint-opal terraces
        ((255, 252, 255), (210, 202, 232), (64, 58, 78)),   # Radiant pearl peaks
    ],
    "azure": [
        ((44, 204, 255), (14, 102, 198), (4, 22, 62)),      # Luminous-Brine ocean
        ((106, 238, 236), (38, 144, 158), (10, 40, 48)),    # Turquoise salt flats
        ((186, 224, 242), (96, 134, 164), (24, 38, 54)),    # Silver-cyan cliffs
        ((244, 254, 255), (168, 212, 230), (46, 68, 82)),   # Ice-cyan peaks
    ],
    "primordial": [
        ((224, 74, 156), (118, 24, 82), (32, 6, 24)),       # Cinder-Cradle / Violet-Brine mire
        ((212, 174, 72), (118, 88, 26), (34, 22, 6)),       # Sulfurous amber crust
        ((134, 106, 148), (64, 46, 78), (18, 12, 24)),      # Charcoal-violet crags
        ((255, 208, 118), (188, 118, 36), (54, 28, 6)),     # Glowing ember peaks
    ],
    "redux": [
        ((92, 148, 206), (38, 68, 116), (10, 18, 38)),      # Still-Tundra / Flux-Dynamo permafrost
        ((158, 212, 236), (78, 126, 154), (20, 36, 50)),    # Frosty cyan-steel plains
        ((204, 214, 228), (114, 124, 142), (30, 34, 44)),   # Silver-slate ridges
        ((250, 254, 255), (186, 208, 224), (54, 66, 78)),   # Glacier-white caps
    ],
    "rusted": [
        ((186, 246, 64), (92, 148, 18), (24, 42, 4)),       # Vitriol-Sea acid pools
        ((208, 120, 62), (114, 54, 22), (32, 14, 6)),       # Oxidized bronze flats
        ((178, 102, 72), (92, 46, 30), (26, 12, 8)),        # Corroded copper ridges
        ((246, 232, 142), (166, 142, 58), (48, 38, 12)),    # Pale sulfur vents
    ],
    "treasure": [
        ((58, 126, 228), (20, 52, 132), (6, 14, 42)),       # Precursor-Relic lapis basins
        ((252, 208, 78), (166, 118, 22), (48, 30, 4)),      # Antique gold-bronze vaults
        ((86, 236, 186), (30, 142, 110), (8, 40, 32)),      # Emerald-gilt ruins
        ((255, 250, 210), (218, 188, 98), (64, 50, 18)),    # White-gold monoliths
    ],
    "yellow": [
        ((242, 178, 52), (144, 88, 14), (42, 22, 2)),       # Gilded-Vein / Lanthanum basins
        ((255, 224, 102), (174, 134, 34), (50, 34, 6)),     # Luminous honey-gold flats
        ((246, 234, 174), (156, 138, 86), (44, 38, 20)),    # Ivory-gold plateaus
        ((255, 254, 228), (214, 202, 148), (62, 56, 36)),   # Sunlit gold peaks
    ],
    "copper": [
        ((56, 212, 198), (18, 114, 112), (4, 32, 34)),      # Verdigris-Core patina seas
        ((118, 232, 198), (46, 138, 118), (12, 38, 34)),    # Oxidized verdigris plains
        ((226, 142, 88), (132, 68, 34), (38, 18, 8)),       # Burnished bronze hills
        ((246, 238, 210), (168, 152, 124), (48, 42, 32)),   # Bright mint-bronze crests
    ],
    "cimmerian": [
        ((72, 68, 112), (28, 26, 52), (6, 6, 16)),          # Umbral-Night abyss
        ((116, 108, 156), (52, 46, 82), (14, 12, 26)),      # Midnight slate plains
        ((164, 158, 196), (82, 76, 112), (22, 20, 34)),     # Shadowy violet cliffs
        ((228, 230, 248), (142, 144, 174), (38, 40, 56)),   # Moonlight-silver ridges
    ],
    "maroon": [
        ((196, 62, 86), (104, 22, 38), (30, 6, 12)),        # Rust-Expanse burgundy canyons
        ((186, 98, 88), (98, 44, 40), (28, 12, 10)),        # Crimson-brown steppes
        ((216, 156, 136), (124, 78, 66), (36, 20, 16)),     # Dusty rose mesas
        ((248, 228, 214), (174, 142, 126), (50, 38, 32)),   # Pale bone peaks
    ],
    "metal": [
        ((96, 126, 158), (42, 58, 82), (12, 16, 26)),       # Ferro-Slag gunmetal pits
        ((168, 186, 208), (88, 104, 126), (24, 30, 40)),    # Brushed titanium flats
        ((210, 222, 238), (122, 136, 158), (34, 40, 52)),   # Chrome-blue ridges
        ((255, 255, 255), (196, 212, 232), (58, 68, 82)),   # Specular silver spires
    ],
    "noble": [
        ((106, 198, 255), (42, 102, 188), (10, 26, 62)),    # Xenon-Haze twilight cyan
        ((168, 192, 255), (82, 102, 194), (22, 28, 64)),    # Luminous periwinkle haze
        ((218, 198, 255), (128, 106, 186), (36, 28, 58)),   # Pale violet-sky ridges
        ((250, 248, 255), (192, 188, 230), (54, 52, 74)),   # Glowing xenon caps
    ],
    "oolite": [
        ((186, 146, 98), (98, 70, 42), (28, 18, 10)),       # Calcite-Shell ochre pits
        ((232, 206, 158), (144, 118, 82), (42, 32, 20)),    # Pearly chalk-amber terraces
        ((244, 232, 204), (166, 150, 124), (48, 42, 34)),   # Pale limestone ridges
        ((255, 252, 242), (206, 198, 180), (62, 58, 50)),   # Alabaster crests
    ],
    "plutonic": [
        ((82, 92, 134), (34, 38, 66), (8, 10, 22)),         # Deep-Basalt abyss
        ((124, 120, 154), (58, 54, 82), (16, 14, 26)),      # Leaden-violet basalt
        ((164, 174, 194), (84, 92, 112), (24, 26, 36)),     # Cold iron-grey ridges
        ((226, 238, 252), (144, 162, 186), (40, 48, 62)),   # Frosty blue-white peaks
    ],
    "selenic": [
        ((118, 116, 138), (54, 52, 70), (14, 14, 22)),      # Pale-Crater shadow basins
        ((176, 174, 194), (96, 94, 114), (26, 26, 36)),     # Moonstone plains
        ((216, 212, 232), (132, 128, 150), (38, 36, 48)),   # Silver-lilac crater rims
        ((252, 252, 255), (192, 192, 208), (56, 56, 66)),   # Stark lunar ridges
    ],
    "superdense": [
        ((134, 62, 156), (58, 22, 78), (16, 4, 24)),        # Grav-Anvil crushed plum
        ((146, 136, 188), (68, 62, 104), (18, 16, 34)),     # Tungsten-indigo flats
        ((224, 126, 210), (128, 56, 122), (38, 14, 38)),    # Magenta-steel pressure bands
        ((255, 228, 250), (198, 148, 198), (58, 38, 60)),   # White-hot pressure ridges
    ],
    "ultramarine": [
        ((38, 116, 255), (12, 46, 182), (2, 10, 56)),       # Abyssal-Azure deep cobalt
        ((88, 168, 255), (32, 86, 212), (8, 22, 72)),       # Electric ultramarine plains
        ((146, 216, 255), (68, 134, 218), (18, 38, 76)),    # Sky-blue ridges
        ((232, 250, 255), (156, 204, 238), (44, 64, 86)),   # Pale cyan peaks
    ],
    "vinyl": [
        ((174, 96, 196), (84, 36, 108), (24, 8, 34)),       # Resin-Haze / Yttrium-Vein pools
        ((212, 214, 78), (118, 122, 28), (34, 36, 6)),      # Glossy olive-gold resin
        ((96, 216, 196), (36, 124, 112), (10, 36, 34)),     # Teal-ochre ridges
        ((252, 248, 164), (186, 178, 78), (54, 50, 18)),    # Bright lemon-amber peaks
    ],
    "xenolithic": [
        ((58, 86, 118), (22, 36, 58), (6, 10, 20)),         # Drift-Monolith obsidian trenches
        ((94, 174, 164), (38, 92, 88), (10, 28, 28)),       # Fractured jade monoliths
        ((164, 198, 204), (82, 112, 120), (22, 32, 38)),    # Teal-slate glyph towers
        ((148, 255, 242), (68, 192, 182), (18, 56, 54)),    # Glowing turquoise glyphs
    ],
    "chrondrite": [
        ((134, 96, 76), (64, 42, 32), (18, 10, 8)),         # Rift-Chondrite meteoric iron
        ((204, 152, 106), (114, 78, 48), (32, 20, 12)),     # Ochre-bronze crust
        ((188, 176, 168), (104, 94, 88), (28, 26, 24)),     # Silver-rust rims
        ((248, 242, 228), (178, 168, 152), (52, 48, 42)),   # Bright quartz flecks
    ],
    # 9 Exotic Gas Giants
    "bluegasgiant": [
        ((46, 156, 255), (16, 74, 198), (4, 18, 62)),
        ((96, 212, 255), (38, 122, 214), (10, 34, 74)),
        ((178, 232, 255), (92, 158, 224), (24, 46, 82)),
        ((244, 252, 255), (174, 214, 242), (48, 68, 88)),
    ],
    "cyangasgiant": [
        ((32, 228, 236), (10, 126, 146), (2, 34, 44)),
        ((106, 252, 226), (38, 162, 152), (10, 46, 46)),
        ((184, 248, 246), (92, 176, 186), (24, 52, 60)),
        ((246, 255, 255), (176, 228, 232), (48, 72, 78)),
    ],
    "greengasgiant": [
        ((38, 218, 134), (12, 118, 66), (4, 32, 18)),
        ((126, 250, 118), (48, 158, 46), (12, 44, 12)),
        ((206, 244, 136), (114, 164, 56), (30, 46, 14)),
        ((244, 255, 214), (172, 212, 132), (48, 64, 34)),
    ],
    "greygasgiant": [
        ((118, 132, 156), (52, 60, 78), (14, 16, 24)),
        ((168, 182, 202), (88, 98, 118), (24, 28, 38)),
        ((212, 218, 230), (126, 134, 152), (36, 38, 48)),
        ((248, 250, 255), (186, 194, 210), (54, 58, 68)),
    ],
    "orangegasgiant": [
        ((255, 134, 48), (178, 58, 12), (52, 14, 2)),
        ((255, 186, 78), (186, 98, 22), (54, 26, 4)),
        ((255, 222, 136), (196, 138, 56), (56, 36, 12)),
        ((255, 248, 212), (218, 186, 122), (66, 52, 28)),
    ],
    "purplegasgiant": [
        ((178, 86, 255), (86, 28, 174), (22, 6, 52)),
        ((232, 126, 255), (134, 48, 194), (36, 10, 58)),
        ((208, 182, 255), (118, 88, 192), (32, 22, 60)),
        ((248, 242, 255), (188, 168, 232), (54, 44, 74)),
    ],
    "redgasgiant": [
        ((255, 58, 88), (164, 16, 36), (48, 4, 10)),
        ((255, 118, 96), (174, 48, 34), (50, 12, 8)),
        ((255, 176, 136), (184, 92, 64), (54, 22, 14)),
        ((255, 232, 214), (212, 152, 128), (64, 40, 32)),
    ],
    "violetgasgiant": [
        ((134, 78, 255), (56, 24, 174), (14, 6, 52)),
        ((186, 118, 255), (96, 46, 194), (26, 12, 58)),
        ((164, 186, 255), (78, 98, 196), (22, 26, 62)),
        ((240, 244, 255), (168, 178, 236), (48, 52, 78)),
    ],
    "yellowgasgiant": [
        ((246, 192, 48), (154, 98, 12), (44, 24, 2)),
        ((255, 232, 92), (184, 144, 28), (52, 38, 6)),
        ((255, 244, 162), (194, 176, 86), (56, 48, 20)),
        ((255, 254, 228), (218, 212, 154), (66, 62, 38)),
    ],
}

# Map every UQM planet resource slug -> biome palette name + style ("rocky", "rift", "crystal", "gas")
PLANET_GLOBE_MAP = {
    "acid": ("rusted", "rift"),
    "alkali": ("banded", "rocky"),
    "auric": ("yellow", "crystal"),
    "azure": ("azure", "rocky"),
    "bluegas": ("bluegasgiant", "gas"),
    "carbide": ("orange", "rift"),
    "chlorine": ("rusted", "rocky"),
    "chondrite": ("chrondrite", "rocky"),
    "cimmerian": ("cimmerian", "rift"),
    "copper": ("copper", "rocky"),
    "crimson": ("dust", "rift"),
    "cyangas": ("cyangasgiant", "gas"),
    "cyanic": ("copper", "crystal"),
    "dust": ("dust", "rocky"),
    "emerald": ("emerald", "rocky"),
    "fluorescent": ("purple", "crystal"),
    "green": ("green", "rocky"),
    "greengas": ("greengasgiant", "gas"),
    "greygas": ("greygasgiant", "gas"),
    "halide": ("redux", "crystal"),
    "hydrocarbon": ("azure", "rift"),
    "infrared": ("dust", "rift"),
    "iodine": ("primordial", "rocky"),
    "lanthanide": ("yellow", "rocky"),
    "magma": ("orange", "rift"),
    "magnetic": ("redux", "rift"),
    "maroon": ("maroon", "rocky"),
    "metal": ("metal", "crystal"),
    "noble": ("noble", "rocky"),
    "oolite": ("oolite", "rocky"),
    "opalescent": ("opalescent", "crystal"),
    "orangegas": ("orangegasgiant", "gas"),
    "organic": ("banded", "rocky"),
    "pellucid": ("pellucid", "crystal"),
    "plutonic": ("plutonic", "rocky"),
    "primordial": ("primordial", "rift"),
    "purple": ("purple", "rift"),
    "purplegas": ("purplegasgiant", "gas"),
    "quasidegenerate": ("primordial", "crystal"),
    "radioactive": ("orange", "rift"),
    "rainbow": ("rainbow", "crystal"),
    "redgas": ("redgasgiant", "gas"),
    "redux": ("redux", "rocky"),
    "ruby": ("ruby", "crystal"),
    "sapphire": ("sapphire", "crystal"),
    "selenic": ("selenic", "rocky"),
    "shattered": ("shattered", "rift"),
    "superdense": ("superdense", "rift"),
    "telluric": ("water", "rocky"),
    "treasure": ("treasure", "crystal"),
    "ultramarine": ("ultramarine", "rocky"),
    "ultraviolet": ("purple", "crystal"),
    "urea": ("yellow", "rocky"),
    "vinylogous": ("vinyl", "rocky"),
    "violetgas": ("violetgasgiant", "gas"),
    "water": ("water", "rocky"),
    "xenolithic": ("xenolithic", "crystal"),
    "yellowgas": ("yellowgasgiant", "gas"),
    "yttric": ("vinyl", "crystal"),
}


def _fbm3(x: float, y: float, z: float, seed: float) -> float:
    """Smooth 3D multi-octave trigonometric fBm for seamless organic planetary continents (no polar pinch!)."""
    s1 = seed * 0.37
    s2 = seed * 0.71
    # Domain warp coordinates for natural tectonic coastlines
    wx = x + 0.42 * math.sin(y * 3.1 + z * 2.3 + s1)
    wy = y + 0.42 * math.sin(z * 2.9 + x * 2.5 + s2)
    wz = z + 0.42 * math.cos(x * 3.3 - y * 2.7 + s1)
    v = 0.0
    amp = 0.55
    freq = 2.4
    for oct_i in range(4):
        p = oct_i * 1.7 + s1
        v += amp * (
            math.sin(wx * freq + p) * math.cos(wy * freq * 1.13 - wz * freq * 0.7)
            + 0.6 * math.sin(wz * freq * 1.27 + wx * freq * 0.8 + s2)
        )
        freq *= 2.05
        amp *= 0.48
    return max(0.0, min(0.999, 0.5 + v * 0.42))


def render_planet_globe(slug: str, biome_key: str, style: str, size):
    """Render a crisp 3D-shaded procedural Pale Drift planet globe with organic continents & rim glow."""
    w, h = size
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    bands = CT_BIOMES[biome_key]
    cx, cy = w * 0.5, h * 0.5
    rx, ry = w * 0.46, h * 0.46
    seed = float(sum(ord(c) * (i + 7) for i, c in enumerate(slug)) % 97)

    # Light direction (upper-left)
    lx, ly, lz = -0.52, -0.45, 0.72

    for y in range(h):
        for x in range(w):
            nx = (x + 0.5 - cx) / rx
            ny = (y + 0.5 - cy) / ry
            r2 = nx * nx + ny * ny
            if r2 > 1.0:
                if r2 < 1.13:
                    alpha = clamp((1.13 - r2) / 0.13 * 95)
                    rim = bands[3][0]
                    px[x, y] = (rim[0], rim[1], rim[2], alpha)
                continue

            nz = math.sqrt(max(0.0, 1.0 - r2))
            if style == "gas":
                turbulence = _fbm3(nx * 1.3, ny * 2.2, nz * 1.3, seed)
                val = 0.5 + 0.34 * math.sin(ny * 10.5 + (turbulence - 0.5) * 3.8 + seed * 0.2) \
                      + 0.14 * math.cos(ny * 21.0 - turbulence * 2.4)
            elif style == "crystal":
                n1 = _fbm3(nx, ny, nz, seed)
                facet = abs(math.sin((nx * 4.2 + ny * 3.1 + nz * 2.7 + n1 * 2.5)))
                val = 0.55 * n1 + 0.45 * facet
            elif style == "rift":
                n1 = _fbm3(nx, ny, nz, seed)
                crack = abs(math.sin(nx * 3.6 + ny * 2.8 + (n1 - 0.5) * 4.2 + seed * 0.15))
                val = n1 * 0.72
                if crack < 0.11:
                    val = 0.96  # Glowing Pale Drift energy fissure!
            else:
                val = _fbm3(nx, ny, nz, seed)

            val = max(0.0, min(0.999, val))
            # Smoothly interpolate between adjacent biome elevation bands!
            f_band = val * 3.0
            b0 = min(2, int(f_band))
            bt = f_band - b0
            hi_c = lerp_rgb(bands[b0][0], bands[b0 + 1][0], bt)
            mid_c = lerp_rgb(bands[b0][1], bands[b0 + 1][1], bt)
            lo_c = lerp_rgb(bands[b0][2], bands[b0 + 1][2], bt)

            # Lambertian + ambient + atmospheric fresnel rim
            ndotl = nx * lx + ny * ly + nz * lz
            shade = max(0.08, min(1.0, ndotl * 0.92 + 0.22))
            if shade > 0.55:
                col = lerp_rgb(mid_c, hi_c, (shade - 0.55) / 0.45)
            else:
                col = lerp_rgb(lo_c, mid_c, shade / 0.55)

            fresnel = (1.0 - nz) ** 2.6
            if ndotl > -0.15 and fresnel > 0.25:
                col = lerp_rgb(col, bands[3][0], min(0.45, fresnel * 0.5))

            px[x, y] = (col[0], col[1], col[2], 255)
    return im


def generate_planets():
    PLANETS_DIR.mkdir(parents=True, exist_ok=True)
    # 1. Write all 41 .ct color tables
    for ct_name, bands in CT_BIOMES.items():
        write_ct(PLANETS_DIR / f"{ct_name}.ct", bands)

    # 2. Render 59 custom orbital planet globes (big 75x67, med 38x34, sml 19x17) + .ani
    for slug, (biome_key, style) in PLANET_GLOBE_MAP.items():
        for tag, dims in (("big", (75, 67)), ("med", (38, 34)), ("sml", (19, 17))):
            img_name = f"{slug}-{tag}-000.png"
            im = render_planet_globe(slug, biome_key, style, dims)
            im.save(PLANETS_DIR / img_name)
            cx, cy = dims[0] // 2, dims[1] // 2
            (PLANETS_DIR / f"{slug}-{tag}.ani").write_text(
                f"{img_name} -1 -1 {cx} {cy}\n", encoding="utf-8"
            )
    print(f"  [OK] Generated {len(CT_BIOMES)} exotic Pale Drift .ct palettes + {len(PLANET_GLOBE_MAP)*3} 3D orbital planet globes")


# ============================================================================
# 26 Brand-New 4-Frame Animated Alien Pale Drift Surface Lifeforms + Canister
# ============================================================================

def outline_sprite(im: Image.Image, outline_rgba=(10, 12, 22, 235)) -> Image.Image:
    """Add a crisp 1px dark outline around non-transparent pixels for visibility over any terrain."""
    w, h = im.size
    src = im.load()
    out = im.copy()
    dst = out.load()
    for y in range(h):
        for x in range(w):
            if src[x, y][3] == 0:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] > 80:
                        dst[x, y] = outline_rgba
                        break
    return out


def draw_lifeform_frame(code: str, frame: int) -> Image.Image:
    """Procedurally draw 1 of 4 crisp animated frames for each of the 26 Pale Drift xenofauna."""
    ph = frame * math.pi * 0.5  # 0, pi/2, pi, 3pi/2
    bob = int(round(math.sin(ph) * 1.6))
    sway = int(round(math.cos(ph) * 1.8))
    pulse = 0.5 + 0.5 * math.sin(ph)

    def glow(c1, c2):
        return (*lerp_rgb(c1, c2, pulse), 255)

    if code == "lifea":  # Lumen-Coral (pulsing crystal coral)
        im = Image.new("RGBA", (14, 16), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        c_stem = (34, 178, 198, 255)
        c_tip = glow((120, 255, 255), (255, 236, 120))
        d.line([(7, 14), (7, 5)], fill=c_stem, width=2)
        d.line([(7, 10), (3 + sway // 2, 5)], fill=c_stem, width=2)
        d.line([(7, 9), (11 + sway // 2, 4)], fill=c_stem, width=2)
        for pt in ((7, 3), (3 + sway // 2, 4), (11 + sway // 2, 3)):
            d.ellipse([pt[0]-2, pt[1]-2, pt[0]+2, pt[1]+2], fill=c_tip)
        return outline_sprite(im)

    if code == "lifeb":  # Aether-Frond (swaying violet-teal fern)
        im = Image.new("RGBA", (18, 16), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        c1 = (54, 224, 196, 255)
        c2 = glow((184, 118, 255), (124, 255, 240))
        for dx in (-4, 0, 4):
            d.line([(9, 14), (9 + dx + sway, 4 + abs(dx) // 2)], fill=c1, width=2)
            d.ellipse([7 + dx + sway, 2 + abs(dx)//2, 11 + dx + sway, 6 + abs(dx)//2], fill=c2)
        return outline_sprite(im)

    if code == "lifec":  # Spore-Vent (puffing fungal chimney)
        im = Image.new("RGBA", (16, 14), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.polygon([(3, 12), (5, 5), (11, 5), (13, 12)], fill=(168, 92, 52, 255))
        d.ellipse([5, 4, 11, 7], fill=glow((132, 255, 92), (255, 234, 88)))
        # Rising spore puffs
        py = 3 - (frame % 3)
        d.ellipse([6 + (frame % 2), py, 8 + (frame % 2), py + 2], fill=(164, 255, 118, 220))
        d.ellipse([9 - (frame % 2), max(0, py - 1), 11 - (frame % 2), py + 1], fill=(238, 255, 134, 200))
        return outline_sprite(im)

    if code == "lifed":  # Thorn-Lasher (whip-shrub)
        im = Image.new("RGBA", (16, 22), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.ellipse([5, 15, 11, 20], fill=(82, 168, 72, 255))
        d.line([(8, 16), (8 + sway * 2, 9), (8 - sway * 2, 3)], fill=(232, 68, 102, 255), width=2)
        d.ellipse([6 - sway * 2, 1, 10 - sway * 2, 5], fill=glow((255, 198, 78), (255, 72, 124)))
        return outline_sprite(im)

    if code == "lifee":  # Prism-Monolith (rotating diamond crystal)
        im = Image.new("RGBA", (16, 18), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        w_half = 4 if frame % 2 == 0 else 6
        c_body = glow((96, 236, 255), (218, 134, 255))
        d.polygon([(8, 2 + bob//2), (8 + w_half, 9 + bob//2), (8, 16 + bob//2), (8 - w_half, 9 + bob//2)], fill=c_body)
        d.polygon([(8, 5 + bob//2), (8 + max(2, w_half-2), 9 + bob//2), (8, 13 + bob//2), (8 - max(2, w_half-2), 9 + bob//2)], fill=(255, 255, 255, 230))
        return outline_sprite(im)

    if code == "lifef":  # Phase-Ribbon (undulating neon energy serpent)
        im = Image.new("RGBA", (18, 14), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        pts = [(2 + i * 3, 7 + int(round(math.sin(ph + i * 1.1) * 3.2))) for i in range(5)]
        d.line(pts, fill=glow((64, 248, 255), (248, 92, 236)), width=3)
        d.ellipse([pts[-1][0]-2, pts[-1][1]-2, pts[-1][0]+2, pts[-1][1]+2], fill=(255, 255, 210, 255))
        return outline_sprite(im)

    if code == "lifeg":  # Glass-Urchin (spinning quartz roller)
        im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for k in range(6):
            ang = ph * 0.5 + k * math.pi / 3.0
            x2 = 8 + int(round(math.cos(ang) * 6.5))
            y2 = 8 + int(round(math.sin(ang) * 6.5))
            d.line([(8, 8), (x2, y2)], fill=(196, 244, 255, 255), width=2)
        d.ellipse([5, 5, 11, 11], fill=glow((98, 198, 255), (236, 162, 255)))
        return outline_sprite(im)

    if code == "lifeh":  # Gloom-Ooze (pulsing rift amoeba)
        im = Image.new("RGBA", (14, 12), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        rx = 5 + (frame % 2)
        ry = 4 - (frame % 2)
        d.ellipse([7-rx, 7-ry, 7+rx, 7+ry], fill=glow((162, 68, 232), (104, 148, 248)))
        d.ellipse([6, 5, 9, 8], fill=(255, 248, 162, 255))
        return outline_sprite(im)

    if code == "lifei":  # Choral-Jelly (pulsing bell-medusa)
        im = Image.new("RGBA", (22, 22), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        bw = 7 + (1 if frame in (1, 2) else 0)
        d.pieslice([11-bw, 2+bob, 11+bw, 13+bob], 180, 360, fill=glow((78, 242, 255), (178, 132, 255)))
        d.ellipse([8, 4+bob, 14, 8+bob], fill=(255, 250, 210, 220))
        for tx in (-5, -2, 2, 5):
            d.line([(11+tx, 8+bob), (11+tx+sway, 14+bob), (11+tx-sway, 19)], fill=(96, 234, 255, 230), width=1)
        return outline_sprite(im)

    if code == "lifej":  # Rift-Stalker (six-legged obsidian-crimson apex predator)
        im = Image.new("RGBA", (20, 18), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        # Animated legs
        for lx in (5, 10, 15):
            step = (2 if (lx + frame) % 2 == 0 else -1)
            d.line([(lx, 10), (lx - 2, 15 + step//2)], fill=(196, 48, 86, 255), width=2)
            d.line([(lx, 8), (lx + 2, 3 - step//2)], fill=(196, 48, 86, 255), width=2)
        d.ellipse([4, 5, 16, 13], fill=(64, 34, 78, 255))
        d.polygon([(14, 7), (19, 9), (14, 11)], fill=(255, 76, 98, 255))
        d.point([(13, 8), (13, 10)], fill=(255, 244, 92, 255))
        return outline_sprite(im)

    if code == "lifek":  # Static-Swarm (crackling plasma hornets)
        im = Image.new("RGBA", (20, 16), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for k in range(5):
            ang = ph + k * 1.25
            bx = 10 + int(round(math.cos(ang) * (5 + (k % 2) * 2)))
            by = 8 + int(round(math.sin(ang * 1.3) * 4.5))
            d.ellipse([bx-2, by-1, bx+2, by+1], fill=glow((96, 236, 255), (255, 236, 84)))
            d.point((bx, by), fill=(255, 255, 255, 255))
        return outline_sprite(im)

    if code == "lifel":  # Pulse-Hopper (bouncing neon pod)
        im = Image.new("RGBA", (12, 12), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        hy = 2 if frame in (1, 2) else 5
        d.ellipse([3, hy, 9, hy + 5], fill=glow((92, 255, 162), (186, 255, 92)))
        d.point([(5, hy+2), (7, hy+2)], fill=(16, 24, 32, 255))
        return outline_sprite(im)

    if code == "lifem":  # Cinder-Mite (armored ember crustacean)
        im = Image.new("RGBA", (14, 14), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.ellipse([3, 3, 11, 11], fill=(178, 62, 34, 255))
        d.line([(5, 5), (9, 9)], fill=glow((255, 224, 72), (255, 114, 32)), width=2)
        for dy in (-2, 0, 2):
            off = 1 if (frame + dy) % 2 == 0 else -1
            d.line([(3, 7+dy), (1, 7+dy+off)], fill=(238, 128, 52, 255))
            d.line([(11, 7+dy), (13, 7+dy-off)], fill=(238, 128, 52, 255))
        return outline_sprite(im)

    if code == "lifen":  # Shard-Hound (crystal pack hunter)
        im = Image.new("RGBA", (18, 16), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.polygon([(3, 9), (8, 4), (15, 7), (12, 12), (5, 11)], fill=(96, 192, 248, 255))
        d.polygon([(7, 4), (10, 1), (12, 5)], fill=glow((198, 248, 255), (255, 178, 255)))
        step = 2 if frame % 2 == 0 else -2
        d.line([(5, 11), (4 + step, 14)], fill=(178, 232, 255, 255), width=2)
        d.line([(12, 11), (13 - step, 14)], fill=(178, 232, 255, 255), width=2)
        d.point((14, 7), fill=(255, 240, 82, 255))
        return outline_sprite(im)

    if code == "lifeo":  # Void-Manta (flapping crimson-violet Under-Space ray)
        im = Image.new("RGBA", (22, 20), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        wing = 4 if frame in (0, 2) else (1 if frame == 1 else 7)
        d.polygon([(11, 4), (20, 6 + wing//2), (11, 14), (2, 6 + wing//2)], fill=glow((226, 46, 118), (146, 42, 212)))
        d.line([(11, 14), (11 + sway, 19)], fill=(255, 178, 102, 255), width=2)
        d.ellipse([9, 7, 13, 11], fill=(255, 224, 126, 255))
        return outline_sprite(im)

    if code == "lifep":  # Spark-Dart (electric lightning dart)
        im = Image.new("RGBA", (16, 12), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.polygon([(2, 6), (9, 2), (14, 6), (9, 10)], fill=glow((255, 242, 74), (84, 228, 255)))
        d.line([(1, 6 + (frame % 2) - 1), (5, 6)], fill=(255, 255, 255, 255), width=1)
        return outline_sprite(im)

    if code == "lifeq":  # Drift-Moth (four-winged opal aether moth)
        im = Image.new("RGBA", (16, 12), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        wy = 2 if frame % 2 == 0 else 4
        c_wing = glow((122, 248, 255), (242, 152, 255))
        d.polygon([(8, 6), (2, wy), (3, 10 - wy//2)], fill=c_wing)
        d.polygon([(8, 6), (14, wy), (13, 10 - wy//2)], fill=c_wing)
        d.line([(8, 3), (8, 9)], fill=(255, 248, 198, 255), width=2)
        return outline_sprite(im)

    if code == "lifer":  # Mycelid-Squid (emerald-gold floating cephalopod)
        im = Image.new("RGBA", (22, 14), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.ellipse([10, 3, 20, 11], fill=glow((62, 232, 138), (186, 248, 86)))
        d.point([(16, 6), (16, 8)], fill=(255, 248, 162, 255))
        for ty in (4, 7, 10):
            d.line([(10, ty), (5, ty + bob//2), (2, ty - bob//2)], fill=(96, 244, 178, 255), width=1)
        return outline_sprite(im)

    if code == "lifes":  # Ocular-Strider (tall one-eyed tripod)
        im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        st = 2 if frame % 2 == 0 else -1
        d.line([(8, 8), (3 + st, 14)], fill=(124, 196, 212, 255), width=2)
        d.line([(8, 8), (8, 14 - abs(st)//2)], fill=(124, 196, 212, 255), width=2)
        d.line([(8, 8), (13 - st, 14)], fill=(124, 196, 212, 255), width=2)
        d.ellipse([4, 2, 12, 9], fill=(82, 136, 196, 255))
        d.ellipse([6, 4, 10, 7], fill=glow((255, 224, 72), (255, 118, 42)))
        return outline_sprite(im)

    if code == "lifet":  # Ash-Fowl (crested volcanic runner)
        im = Image.new("RGBA", (14, 12), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.ellipse([3, 4, 11, 9], fill=(238, 112, 58, 255))
        d.polygon([(8, 4), (10, 1), (12, 4)], fill=(255, 232, 82, 255))
        step = 2 if frame % 2 == 0 else -1
        d.line([(6, 9), (5 + step, 11)], fill=(255, 202, 118, 255))
        d.line([(8, 9), (9 - step, 11)], fill=(255, 202, 118, 255))
        return outline_sprite(im)

    if code == "lifew":  # Resonance-Vine (coiled neon tendril)
        im = Image.new("RGBA", (14, 14), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.arc([2, 2, 12, 12], 0, 270, fill=glow((198, 92, 255), (72, 248, 234)), width=2)
        d.ellipse([5+sway//2, 5+bob//2, 9+sway//2, 9+bob//2], fill=(255, 250, 164, 255))
        return outline_sprite(im)

    if code == "lifex":  # Lure-Polyp (stalk-eyed cyan angler crawler)
        im = Image.new("RGBA", (14, 14), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.ellipse([3, 7, 11, 12], fill=(64, 152, 212, 255))
        d.line([(5, 7), (4+sway//2, 3)], fill=(122, 224, 255, 255), width=1)
        d.line([(9, 7), (10-sway//2, 3)], fill=(122, 224, 255, 255), width=1)
        c_eye = glow((255, 112, 218), (112, 255, 244))
        d.ellipse([3+sway//2, 1, 6+sway//2, 4], fill=c_eye)
        d.ellipse([8-sway//2, 1, 11-sway//2, 4], fill=c_eye)
        return outline_sprite(im)

    if code == "lifey":  # Amber-Cyst (low glowing golden bio-resin dome)
        im = Image.new("RGBA", (16, 10), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.pieslice([2, 2, 14, 12], 180, 360, fill=glow((244, 182, 42), (255, 238, 122)))
        d.ellipse([6, 4, 10, 6], fill=(255, 255, 224, 240))
        return outline_sprite(im)

    if code == "lifeu":  # Stillness-Wisp (eerie stark white/black void tear)
        im = Image.new("RGBA", (18, 20), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        w2 = 4 + (frame % 2) * 2
        d.polygon([(9, 1), (9+w2, 10), (9, 19), (9-w2, 10)], fill=(246, 250, 255, 255))
        d.polygon([(9, 4), (9+max(2, w2-2), 10), (9, 16), (9-max(2, w2-2), 10)], fill=(12, 10, 22, 255))
        d.point((9, 10), fill=(118, 246, 255, 255))
        return outline_sprite(im, (132, 212, 255, 200))

    if code == "lifev":  # Relic-Golem (ancient Precursor hex-crawler)
        im = Image.new("RGBA", (16, 14), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.polygon([(4, 4), (12, 4), (14, 7), (12, 10), (4, 10), (2, 7)], fill=(218, 174, 62, 255))
        d.ellipse([6, 5, 10, 9], fill=glow((78, 248, 255), (255, 255, 255)))
        step = 1 if frame % 2 == 0 else -1
        for lx in (4, 8, 12):
            d.line([(lx, 10), (lx + step, 13)], fill=(168, 134, 46, 255))
        return outline_sprite(im)

    if code == "lifez":  # Abyssal-Leviathan (colossal Under-Space titan)
        im = Image.new("RGBA", (22, 22), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.ellipse([4, 4+bob//2, 18, 18+bob//2], fill=glow((238, 36, 82), (174, 24, 138)))
        for ang_deg in range(0, 360, 60):
            ang = math.radians(ang_deg) + ph * 0.4
            d.line([(11, 11+bob//2), (11 + int(math.cos(ang)*9), 11+bob//2 + int(math.sin(ang)*9))],
                   fill=(255, 184, 72, 255), width=2)
        for ex, ey in ((8, 9), (11, 8), (14, 9)):
            d.point((ex, ey+bob//2), fill=(255, 252, 142, 255))
        return outline_sprite(im)

    # lifecan: Glowing Pale Drift bio-stasis canister
    im = Image.new("RGBA", (11, 9), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([1, 1, 9, 7], radius=2, fill=(38, 86, 134, 255), outline=(146, 244, 255, 255))
    d.rectangle([3, 3, 7, 5], fill=glow((82, 255, 224), (255, 255, 255)))
    return im


def generate_lifeforms():
    BIO_DIR.mkdir(parents=True, exist_ok=True)
    codes = [f"life{ch}" for ch in "abcdefghijklmnopqrstuvwxyz"] + ["lifecan"]
    for code in codes:
        ani_lines = []
        for f in range(4):
            im = draw_lifeform_frame(code, f)
            fname = f"{code}-{f:03d}.png"
            im.save(BIO_DIR / fname)
            cx, cy = im.size[0] // 2, im.size[1] // 2
            ani_lines.append(f"{fname} -1 -1 {cx} {cy}")
        (BIO_DIR / f"{code}.ani").write_text("\n".join(ani_lines) + "\n", encoding="utf-8")
    print(f"  [OK] Generated 26 animated Pale Drift xenofauna + bio-stasis canister ({len(codes)*4} RGBA frames)")


def main():
    print("Generating Pale Drift 6.0 Exotic Planets & Surface Xenofauna...")
    generate_planets()
    generate_lifeforms()
    print("Done!")


if __name__ == "__main__":
    main()
