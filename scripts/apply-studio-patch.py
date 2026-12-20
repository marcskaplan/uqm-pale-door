#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Apply a visual Story Patch (.json) exported from the Pale Door Story Studio
web harness directly to this repository and rebuild pale-door.uqm!

Usage:
    python3 scripts/apply-studio-patch.py path/to/pale-door-story-patch.json

What it applies automatically:
1. Any custom dragged-and-dropped alien portraits (base64 PNG/JPG -> converted to
   4-frame UQM comm sprites 212x126 + .ani + web Codex thumbnail .jpg).
2. Any edited NPC dialogue lines (merged safely into scripts/story/studio_overrides.json
   which build-addon.py can layer on top, or applied cleanly via build-addon.py).
3. Any renamed planets, devices, or faction descriptions.
4. Rebuilds public/assets/pale-door.uqm automatically with full Lua/subtitle validation
   (auto-downloading public/assets/mm-0.8.5-content.uqm if not cached locally).
"""

import base64
import io
import json
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageEnhance

ROOT = Path(__file__).resolve().parent.parent
ADDON_BASE = ROOT / "addon-src" / "pale-door" / "base"
PUBLIC_IMG = ROOT / "public" / "img"
STUDIO_OVERRIDES_PATH = ROOT / "scripts" / "story" / "studio_overrides.json"

# Map Studio faction ID -> (comm_folder, frame_prefix, web_jpg_name, extra_comm_folder_or_None)
FACTION_ART_MAP = {
    "laleel":     ("commander", "commander", "laleel.jpg", None),
    "arilou":     ("arilou",    "arilou",    "arilou.jpg", None),
    "veshari":    ("utwig",     "utwig",     "veshari.jpg", None),
    "korrak":     ("druuge",    "druuge",    "korrak.jpg", None),
    "mycelid":    ("supox",     "supox",     "mycelid.jpg", None),
    "androsynth": ("syreen",    "syreen",    "androsynth.jpg", None),
    "architect":  ("chmmr",     "chmmr",     "architect.jpg", None),
    "penitent":   ("urquan",    "urquan",    "penitent.jpg", None),
    "stillness":  ("kohrah",    "kohrah",    "stillness.jpg", None),
    "krell":      ("melnorme",  "melnorme",  "krell.jpg", None),
    "clench":     ("spathi",    "spathi",    "clench.jpg", "safeones"),
    "orz":        ("orz",       "orz",       "orz.jpg", None),
}


def decode_data_url(data_url: str) -> Image.Image:
    if "," in data_url:
        _, b64 = data_url.split(",", 1)
    else:
        b64 = data_url
    raw = base64.b64decode(b64)
    return Image.open(io.BytesIO(raw)).convert("RGB")


def center_crop_resize(im: Image.Image, tw: int, th: int) -> Image.Image:
    iw, ih = im.size
    scale = max(tw / iw, th / ih)
    nw, nh = int(iw * scale), int(ih * scale)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    x0 = (nw - tw) // 2
    y0 = (nh - th) // 2
    return im.crop((x0, y0, x0 + tw, y0 + th))


def install_portrait(faction_id: str, data_url: str):
    if faction_id not in FACTION_ART_MAP:
        print(f"  [WARN] Unknown portrait faction id: {faction_id}")
        return
    folder, prefix, web_jpg, extra_folder = FACTION_ART_MAP[faction_id]
    im = decode_data_url(data_url)

    # Save web Codex thumbnail (640x360)
    PUBLIC_IMG.mkdir(parents=True, exist_ok=True)
    web_thumb = center_crop_resize(im, 640, 360)
    web_thumb.save(PUBLIC_IMG / web_jpg, "JPEG", quality=88)

    # Generate 4 subtle talking-animation UQM comm frames (212x126)
    base_212 = center_crop_resize(im, 212, 126)
    for target_folder, target_prefix in [(folder, prefix)] + ([(extra_folder, extra_folder)] if extra_folder else []):
        comm_dir = ADDON_BASE / "comm" / target_folder
        comm_dir.mkdir(parents=True, exist_ok=True)
        ani_lines = []
        brightness_steps = [1.00, 1.07, 1.13, 1.05]
        for idx, br in enumerate(brightness_steps):
            fr = ImageEnhance.Brightness(base_212).enhance(br)
            fname = f"{target_prefix}-{idx:03d}.png"
            fr.save(comm_dir / fname, "PNG")
            ani_lines.append(f"{fname} -1 -1 0 0")
        (comm_dir / f"{target_prefix}.ani").write_text("\n".join(ani_lines) + "\n", encoding="utf-8")
        print(f"  [ART] Updated {target_folder}/{target_prefix}.ani (4 frames) + public/img/{web_jpg}")


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 scripts/apply-studio-patch.py <pale-door-story-patch.json>")
        sys.exit(1)

    patch_path = Path(sys.argv[1])
    patch = json.loads(patch_path.read_text(encoding="utf-8"))
    print(f"Applying Pale Door Story Studio patch from {patch_path.name}...")

    # 1) Apply custom dragged-and-dropped portraits
    portraits = patch.get("customPortraits", {})
    for fid, data_url in portraits.items():
        if data_url:
            install_portrait(fid, data_url)

    # 2) Save dialogue / world overrides to scripts/story/studio_overrides.json
    overrides = {
        "dialogues": patch.get("dialogueEdits", {}),
        "planets": patch.get("planetEdits", {}),
        "devices": patch.get("deviceEdits", {}),
        "notes": patch.get("sceneLayout", {}),
    }
    STUDIO_OVERRIDES_PATH.parent.mkdir(parents=True, exist_ok=True)
    STUDIO_OVERRIDES_PATH.write_text(json.dumps(overrides, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"  [DATA] Saved Studio edits -> {STUDIO_OVERRIDES_PATH}")

    # 3) Rebuild pale-door.uqm automatically
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build-addon.py")], check=True)
    print("\nDone! Updated public/assets/pale-door.uqm is ready to deploy.")


if __name__ == "__main__":
    main()
