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
        ("interlude-000.png", "cutscene_intro_stillness_1797823471128.jpg"),      # 0: Stillness frontier
        ("interlude-001.png", "cutscene_intro_rift_1797823461907.jpg"),           # 1: Pale Drift exile & rift
        ("interlude-002.png", "cutscene_intro_anchors_1797823506161.jpg"),        # 2: Siphon & Harmonic Anchors
        ("interlude-003.png", "cutscene_v5_vanguard_pulled_1797893151445.jpg"),   # 3: Vanguard caught in Drift
        ("interlude-004.png", "cutscene_v5_three_realms_1797893047759.jpg"),      # 4: The Three Realms reveal!
        ("interlude-005.png", "cutscene_v5_scar_blooms_1797893110132.jpg"),       # 5: Scar bleeding beneath QS
        ("interlude-006.png", "cutscene_intro_threshold_1797823461681.jpg"),      # 6: Shadow Spire mirage
        ("interlude-007.png", "cutscene_v5_underspace_heart_1797893052501.jpg"),  # 7: Under-Space Heart
        ("interlude-008.png", "cutscene_ending_ignition_1797823501732.jpg"),      # 8: Harmonic Core Ignition
    ]

    ani_lines = []
    for fname, src_name in interlude_frames:
        save_slide_320x200(ART_DIR / src_name, INTERLUDE_DIR / fname)
        ani_lines.append(f"{fname} -1 -1 0 0")

    (INTERLUDE_DIR / "interludes.ani").write_text("\n".join(ani_lines) + "\n", encoding="utf-8")
    print(f"  [OK] {(INTERLUDE_DIR / 'interludes.ani').relative_to(ROOT)} ({len(ani_lines)} frames)")

    # Extra web Story Reader thumbnails for the 5 interludes
    save_thumb_640x360(ART_DIR / "cutscene_intro_anchors_1797823506161.jpg", WEB_IMG_DIR / "cutscene-anchors.jpg")
    save_thumb_640x360(ART_DIR / "cutscene_intro_threshold_1797823461681.jpg", WEB_IMG_DIR / "cutscene-threshold.jpg")


if __name__ == "__main__":
    main()
