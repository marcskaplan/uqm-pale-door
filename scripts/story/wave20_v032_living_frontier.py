# -*- coding: utf-8 -*-
"""Wave 20 (v0.32 — 'The Living Frontier & The Undertow') voice & story registry.

Extracts and validates all bespoke `addons/pale-door-voices/base/comm/pd20/*.ogg`
tracks directly from the C comm drivers (`zoqfotc.c`, `thraddc.c`, `ilwrathc.c`,
`yehatc.c`, `shofixt.c`, `utwigc.c`, `starbas.c`) plus updated `pd15` clips so
spoken Neural AI audio and in-game subtitles remain 100% identical.
"""

from __future__ import annotations

import glob
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent

VOICE_PREFIX_MAP = {
    "mara_": "zoqfotpik",
    "rask_": "thraddash",
    "vex_": "ilwrath",
    "vero_": "yehat",
    "mirror_": "shofixti",
    "sola_": "utwig",
    "laleel_": "starbase",
}


def collect_pd20_clips() -> list[tuple[str, str, str]]:
    """Return sorted list of (voice_race, clip_filename, spoken_text) for all pd20 clips."""
    pattern = re.compile(
        r'PD15_SpeakTrack\s*\(\s*"addons/pale-door-voices/base/comm/pd20/([^"]+\.ogg)"\s*,\s*"((?:[^"\\]|\\.)*)"\s*\)',
        re.S,
    )
    found: dict[str, tuple[str, str, str]] = {}
    for c_file in sorted(glob.glob(str(ROOT / "engine" / "src" / "uqm" / "**" / "*.c"), recursive=True)):
        src = Path(c_file).read_text(encoding="utf-8")
        for m in pattern.finditer(src):
            clip = m.group(1)
            raw_text = m.group(2).replace("\\n", " ").replace('\\"', '"').strip()
            voice_race = None
            for pref, vr in VOICE_PREFIX_MAP.items():
                if clip.startswith(pref):
                    voice_race = vr
                    break
            if voice_race is None:
                raise ValueError(f"Unmapped pd20 voice prefix for {clip} in {c_file}")
            found[clip] = (voice_race, clip, raw_text)
    return [found[k] for k in sorted(found.keys())]


PD20_INTERACTIVE_CLIPS = collect_pd20_clips()

# Updated pd15 interactive clips whose C text evolved in v0.32
PD20_PD15_UPDATES = [
    (
        "urquan",
        "pd18_kael_taalo_reunion.ogg",
        "Living... Taalo?! Twenty thousand years of penance for slaying our only friends -- and they SURVIVED behind the Frozen Ark! Our quarantine ends today. Our bronze fleet moves south to hold the Alpha Plumbline cordon against the Stillness, and two Anchorite dreadnoughts join your wing!",
    ),
]
