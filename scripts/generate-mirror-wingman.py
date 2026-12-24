#!/usr/bin/env python3
"""Generate Phase-Silver Mirror Flagship Wingman sprite suite (Pale Drift v0.23 #5).

Transforms our custom Vindicator-class flagship sprites into a luminous phase-silver
& spectral-cyan Mirror Flagship escort ship (`addon-src/pale-door/base/ships/mirror/`).
Registered in `pale-door.rmp` under `ship.mirror.*` so classic Earthling Cruiser in
Super Melee remains untouched while campaign Mirror Wingman flies as a true twin hull.
"""

from pathlib import Path
from PIL import Image, ImageFilter

REPO = Path(__file__).resolve().parent.parent
FLAG_DIR = REPO / "addon-src" / "pale-door" / "base" / "ships" / "flagship"
OUT_DIR = REPO / "addon-src" / "pale-door" / "base" / "ships" / "mirror"


def phase_silver_tint(im: Image.Image) -> Image.Image:
    """Convert RGBA sprite to luminous phase-silver with icy cyan-violet rim glow."""
    rgba = im.convert("RGBA")
    px = rgba.load()
    w, h = rgba.size
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    opx = out.load()

    # Identify outer edge pixels for spectral cyan rim highlight
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < 16:
                continue
            lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
            # Edge detection against transparent neighbors
            is_edge = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if nx < 0 or ny < 0 or nx >= w or ny >= h or px[nx, ny][3] < 16:
                    is_edge = True
                    break
            if is_edge:
                nr = int(min(255, 165 + lum * 90))
                ng = int(min(255, 232 + lum * 23))
                nb = 255
            else:
                # Cool mirror silver-chrome gradient with luminous cyan highlights
                nr = int(min(255, 118 + lum * 130))
                ng = int(min(255, 148 + lum * 105))
                nb = int(min(255, 185 + lum * 70))
            opx[x, y] = (nr, ng, nb, a)
    return out


def convert_ani_suite(src_ani_name: str, dst_prefix: str):
    src_ani = FLAG_DIR / src_ani_name
    lines = src_ani.read_text(encoding="utf-8").splitlines()
    out_lines = []
    for idx, ln in enumerate(lines):
        parts = ln.strip().split()
        if not parts:
            continue
        src_png = FLAG_DIR / parts[0]
        dst_png_name = f"{dst_prefix}-{idx:03d}.png"
        im = Image.open(src_png)
        tinted = phase_silver_tint(im)
        tinted.save(OUT_DIR / dst_png_name, "PNG")
        parts[0] = dst_png_name
        out_lines.append(" ".join(parts))
    (OUT_DIR / f"{dst_prefix}.ani").write_text("\n".join(out_lines) + "\n", encoding="utf-8")


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    convert_ani_suite("flagship-big.ani", "mirror-big")
    convert_ani_suite("flagship-med.ani", "mirror-med")
    convert_ani_suite("flagship-sml.ani", "mirror-sml")
    convert_ani_suite("flagship-cap.ani", "mirror-cap")

    # Fleet icons: 16x16 escort icon + 17x38 status icon
    big0 = Image.open(OUT_DIR / "mirror-big-000.png").convert("RGBA")
    bbox = big0.getbbox()
    cropped = big0.crop(bbox) if bbox else big0

    ico0 = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    c16 = cropped.copy()
    c16.thumbnail((14, 14), Image.Resampling.LANCZOS)
    ico0.paste(c16, ((16 - c16.width) // 2, (16 - c16.height) // 2), c16)
    ico0.save(OUT_DIR / "mirror-icons-000.png", "PNG")

    ico1 = Image.new("RGBA", (17, 38), (0, 0, 0, 0))
    c38 = cropped.copy()
    c38.thumbnail((15, 34), Image.Resampling.LANCZOS)
    ico1.paste(c38, ((17 - c38.width) // 2, (38 - c38.height) // 2), c38)
    ico1.save(OUT_DIR / "mirror-icons-001.png", "PNG")

    (OUT_DIR / "mirror-icons.ani").write_text(
        "mirror-icons-000.png -1 -1 0 0\n"
        "mirror-icons-001.png -1 -1 8 19\n",
        encoding="utf-8",
    )

    mico0 = Image.new("RGBA", (13, 32), (0, 0, 0, 0))
    c32 = cropped.copy()
    c32.thumbnail((11, 28), Image.Resampling.LANCZOS)
    mico0.paste(c32, ((13 - c32.width) // 2, (32 - c32.height) // 2), c32)
    mico0.save(OUT_DIR / "mirror-meleeicons-000.png", "PNG")

    mico1 = Image.new("RGBA", (9, 8), (0, 0, 0, 0))
    c8 = cropped.copy()
    c8.thumbnail((8, 7), Image.Resampling.LANCZOS)
    mico1.paste(c8, ((9 - c8.width) // 2, (8 - c8.height) // 2), c8)
    mico1.save(OUT_DIR / "mirror-meleeicons-001.png", "PNG")

    sml_lines = (OUT_DIR / "mirror-sml.ani").read_text(encoding="utf-8").splitlines()
    melee_lines = [
        "mirror-meleeicons-000.png -1 -1 6 16",
        "mirror-meleeicons-001.png -1 -1 4 4",
    ] + sml_lines
    (OUT_DIR / "mirror-meleeicons.ani").write_text("\n".join(melee_lines) + "\n", encoding="utf-8")

    # Race/Ship string table (exact 24 tags matching base/ships/human/cruiser.txt)
    mirror_txt = """#(Mirror)
Mirror
#(Mirror)
Mirror
#(Mirr.)
Mirr.
#(Wingman)
Wingman
#(Wingman)
Wingman
#(Echo-1)
Echo-1
#(Echo-2)
Echo-2
#(Echo-3)
Echo-3
#(Echo-4)
Echo-4
#(Echo-5)
Echo-5
#(Echo-6)
Echo-6
#(Echo-7)
Echo-7
#(Echo-8)
Echo-8
#(Echo-9)
Echo-9
#(Echo-10)
Echo-10
#(Echo-11)
Echo-11
#(Echo-12)
Echo-12
#(Echo-13)
Echo-13
#(Echo-14)
Echo-14
#(Echo-15)
Echo-15
#(Echo-16)
Echo-16
#(MIRROR)
MIRROR
#(WINGMAN)
WINGMAN
#(Desc)
Phase-silver twin flagship.
Seeking Precursor torps & PD.
"""
    (OUT_DIR / "mirror.txt").write_text(mirror_txt, encoding="utf-8", newline="\n")
    print(f"[OK] Generated Phase-Silver Mirror Wingman suite in {OUT_DIR}")


if __name__ == "__main__":
    main()
