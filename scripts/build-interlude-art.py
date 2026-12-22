#!/usr/bin/env python3
"""Build 320x200 UQM slide artwork for the 5 interspersed mid-game Story Interludes
and tighten intro-001..004.png so the opening intro keeps mid/late-game mysteries unspoiled.
"""

from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
ART_DIR = Path(
    "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/"
    "045a444e-8f20-4ccf-8bec-6179891f7ccb"
)
INTERLUDE_DIR = ROOT / "addon-src" / "pale-door" / "base" / "cutscene" / "interludes"
INTRO_DIR = ROOT / "addon-src" / "pale-door" / "base" / "cutscene" / "intro"
WEB_IMG_DIR = ROOT / "public" / "img"


def save_slide_320x200(src: Path, dst: Path):
    im = Image.open(src).convert("RGB")
    im = ImageOps.fit(im, (320, 200), method=Image.Resampling.LANCZOS)
    dst.parent.mkdir(parents=True, exist_ok=True)
    im.save(dst, format="PNG", optimize=True)
    print(f"  [OK] {dst.relative_to(ROOT)} <- {src.name} (320x200)")


def save_thumb_640x360(src: Path, dst: Path):
    im = Image.open(src).convert("RGB")
    im = ImageOps.fit(im, (640, 360), method=Image.Resampling.LANCZOS)
    dst.parent.mkdir(parents=True, exist_ok=True)
    im.save(dst, format="JPEG", quality=88, optimize=True)
    print(f"  [OK] {dst.relative_to(ROOT)} <- {src.name} (640x360)")


def main():
    # Update intro-004.png to The Lantern beacon so opening intro ends on the golden beacon mystery
    # (saving the Three Realms reveal for Interlude 3!)
    intro_lantern = ART_DIR / "cutscene_intro_lantern_1797823453276.jpg"
    save_slide_320x200(intro_lantern, INTRO_DIR / "intro-004.png")

    # 9 crisp 320x200 frames for the 5 interspersed mid-game Story Interludes
    interlude_frames = [
        ("interlude-000.png", "cutscene_intro_stillness_1797823471128.jpg"),        # 0: Stillness frontier
        ("interlude-001.png", "cutscene_v5_vanguard_damaged_1797905057809.jpg"),    # 1: Vanguard hull humming 2155 pitch
        ("interlude-002.png", "cutscene_v7_audit_cutout_1797924114344.jpg"),        # 2: Krag Section 4 audit cutout!
        ("interlude-003.png", "cutscene_intro_anchors_1797823506161.jpg"),          # 3: Static Cult lullaby & Siphon
        ("interlude-004.png", "cutscene_v7_amber_graveyard_1797924113028.jpg"),     # 4: Under-Space Amber Graveyard!
        ("interlude-005.png", "cutscene_v5_three_realms_1797893047759.jpg"),        # 5: The Arilou Lie & Three Realms
        ("interlude-006.png", "cutscene_v7_mirror_vanguard_1797924113871.jpg"),     # 6: Shadow Mirage = Mirror Vanguard!
        ("interlude-007.png", "cutscene_v7_tuning_fork_1797924109435.jpg"),         # 7: Turn Off the Tuning Fork!
        ("interlude-008.png", "cutscene_ending_ignition_1797823501732.jpg"),        # 8: Sever or Rewrite the Siphon
    ]

    ani_lines = []
    for fname, src_name in interlude_frames:
        save_slide_320x200(ART_DIR / src_name, INTERLUDE_DIR / fname)
        ani_lines.append(f"{fname} -1 -1 0 0")

    (INTERLUDE_DIR / "interludes.ani").write_text("\n".join(ani_lines) + "\n", encoding="utf-8")
    print(f"  [OK] {(INTERLUDE_DIR / 'interludes.ani').relative_to(ROOT)} ({len(ani_lines)} frames)")

    # Web Story Reader 640x360 thumbnails for the 5 reworked interludes
    save_thumb_640x360(ART_DIR / "cutscene_v7_audit_cutout_1797924114344.jpg", WEB_IMG_DIR / "cutscene-anchors.jpg")
    save_thumb_640x360(ART_DIR / "cutscene_v7_amber_graveyard_1797924113028.jpg", WEB_IMG_DIR / "cutscene-intro-realms.jpg")
    save_thumb_640x360(ART_DIR / "cutscene_v7_mirror_vanguard_1797924113871.jpg", WEB_IMG_DIR / "cutscene-threshold.jpg")
    save_thumb_640x360(ART_DIR / "cutscene_v7_tuning_fork_1797924109435.jpg", WEB_IMG_DIR / "cutscene-underspace.jpg")


if __name__ == "__main__":
    main()
