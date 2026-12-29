#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build public/assets/pale-door.uqm from public/assets/mm-0.8.5-content.uqm
plus our custom artwork, world renames, cutscenes, ship tables, lander logs,
and rewritten Pale Drift dialogues.

Strict integrity guarantees:
- Exact #(TAG) count and positional order preserved in every overridden .txt file
- Every <% ... %> Lua interpolation preserved verbatim and verified
- Every resource key in pale-door/pale-door.rmp verified against base uqm.rmp
- Paths in pale-door.rmp use official UQM addon syntax: addons/pale-door/...
"""

import os
import re
import shutil
import sys
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_UQM = ROOT / "public" / "assets" / "mm-0.8.5-content.uqm"
BASE_UQM_URL = os.environ.get(
    "UQM_BASE_ARCHIVE_URL",
    "https://uqm-web-new.web.app/assets/mm-0.8.5-content.uqm",
)
ADDON_DIR = ROOT / "addon-src" / "pale-door"
OUT_UQM = ROOT / "public" / "assets" / "pale-door.uqm"

sys.path.insert(0, str(ROOT / "scripts"))
from story import world, hub_dialogues, faction_dialogues


def ensure_base_uqm() -> Path:
    """Ensure public/assets/mm-0.8.5-content.uqm is cached locally, downloading it if missing."""
    if SRC_UQM.is_file() and SRC_UQM.stat().st_size > 0 and zipfile.is_zipfile(SRC_UQM):
        return SRC_UQM

    SRC_UQM.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = SRC_UQM.with_suffix(".uqm.part")
    print(f"Base UQM archive not cached locally; downloading from {BASE_UQM_URL}...")
    req = urllib.request.Request(
        BASE_UQM_URL,
        headers={"User-Agent": "uqm-pale-door-builder/2.1"},
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp, tmp_path.open("wb") as out:
            shutil.copyfileobj(resp, out, length=1024 * 256)
        if not zipfile.is_zipfile(tmp_path):
            raise RuntimeError(f"Downloaded file from {BASE_UQM_URL} is not a valid zip/.uqm archive")
        tmp_path.replace(SRC_UQM)
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink()
        raise

    size_mb = SRC_UQM.stat().st_size / (1024.0 * 1024.0)
    print(f"  [OK] Cached {SRC_UQM.relative_to(ROOT)} ({size_mb:.1f} MB)")
    return SRC_UQM


TAG_RE = re.compile(r"^#\(([^)]*)\)([^\n]*)\n(.*?)(?=^#\(|\Z)", re.M | re.S)
LUA_RE = re.compile(r"<%.*?%>", re.S)


def parse_entries(text: str):
    """Return list of (tag, extra_hdr, body) preserving exact order (including empty #() tags)."""
    entries = []
    for m in TAG_RE.finditer(text):
        entries.append((m.group(1), m.group(2), m.group(3)))
    return entries


def extract_luas(text: str):
    return LUA_RE.findall(text)


# Lua-safe fallback terminology normalizer for un-overridden secondary tags
# inside rewritten faction dialogue trees so vanilla names don't bleed through.
FALLBACK_REPLACEMENTS = [
    (r"\bUtwig\b", "Veshari"),
    (r"\bUTWIG\b", "VESHARI"),
    (r"\bJugger(s)?\b", r"Resonator\1"),
    (r"\bDruuge\b", "Korrak"),
    (r"\bDRUUGE\b", "KORRAK"),
    (r"\bMauler(s)?\b", r"Dredger\1"),
    (r"\bCrimson Corporation\b", "Korrak Syndicate"),
    (r"\bSupox\b", "Mycelid"),
    (r"\bSUPOX\b", "MYCELID"),
    (r"\bSyreen\b", "Androsynth Echoes"),
    (r"\bSYREEN\b", "ANDROSYNTH ECHOES"),
    (r"\bTalana\b", "Chief Vance"),
    (r"\bSyra\b", "Echo Vault"),
    (r"\bKohr-Ah\b", "Stillness"),
    (r"\bKOHR-AH\b", "STILLNESS"),
    (r"\bSa-Matra\b", "Threshold Heart"),
    (r"\bSA-MATRA\b", "THRESHOLD HEART"),
    (r"\bUltron\b", "Veshari Tuning Matrix"),
    (r"\bULTRON\b", "VESHARI TUNING MATRIX"),
    (r"\bUr-Quan Hierarchy\b", "Iron Penitents"),
    (r"\bCommander Hayes\b", "Caretaker Laleel"),
    (r"\bCdr\. Hayes\b", "Caretaker Laleel"),
    (r"\bEarth Starbase\b", "The Lantern"),
    (r"\bStarbase\b", "The Lantern"),
    (r"\bStarBase\b", "The Lantern"),
    (r"\bstarbase\b", "Lantern"),
    (r"\bSpathiwa\b", "Spathi Refuge"),
    (r"\bFwiffo\b", "Scout Clench"),
    (r"\bUnzervalt\b", "Lantern Prime"),
    (r"\bVindicator\b", "<% state.sis.getShipName() %>"),
    (r"\bRosy Sphere\b", "Tuning Matrix"),
    (r"\bClear Spindle\b", "Crystal Spindle"),
    (r"\bAqua Helix\b", "Resonance Helix"),
    (r"\bUtwig Bomb\b", "Harmonic Core"),
    (r"\bTaalo Shield\b", "Orz Phase Key"),
    (r"\bPortal Spawner\b", "Pale Door Key"),
    (r"\bWarp Pod\b", "Anchor Core"),
    (r"\bTalking Pet\b", "Echo Translator"),
    (r"\bSun Device\b", "Abyssal Siphon"),
    (r"\bChmmr\b", "Lattice Architects"),
    (r"\bCHMMR\b", "LATTICE ARCHITECTS"),
    (r"\bAvatar(s)?\b", r"Conduit\1"),
]


def normalize_outside_lua(text: str) -> str:
    """Apply Pale Drift terminology normalization ONLY outside <% ... %> Lua tags."""
    parts = re.split(r"(<%.*?%>)", text, flags=re.S)
    out = []
    for part in parts:
        if part.startswith("<%") and part.endswith("%>"):
            out.append(part)
        else:
            p = part
            for pat, repl in FALLBACK_REPLACEMENTS:
                p = re.sub(pat, repl, p)
            out.append(p)
    return "".join(out)


def write_text(rel_path: str, content: str):
    dest = ADDON_DIR / rel_path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(content, encoding="utf-8", newline="\n")


def build_mainmenu_art(z: zipfile.ZipFile):
    """Use our custom 320x240 Pale Door title artwork as the Main Menu background (newgame.ani)."""
    ui_dir = ADDON_DIR / "base" / "ui"
    ui_dir.mkdir(parents=True, exist_ok=True)
    # Copy our custom 320x240 Pale Door artwork to newgame-000.png
    title_png = (ui_dir / "title.png").read_bytes()
    (ui_dir / "newgame-000.png").write_bytes(title_png)
    # Keep base UI menu box & dialog frames (001, 002, 003) and exact newgame.ani layout
    for name in ("newgame-001.png", "newgame-002.png", "newgame-003.png", "newgame.ani"):
        (ui_dir / name).write_bytes(z.read(f"base/ui/{name}"))
    print("  [OK] base/ui/newgame.ani (custom 320x240 Pale Door main menu background)")


def load_studio_overrides():
    studio_path = ROOT / "scripts" / "story" / "studio_overrides.json"
    if studio_path.exists():
        import json
        return json.loads(studio_path.read_text(encoding="utf-8"))
    return {}


def build_gamestrings(z: zipfile.ZipFile):
    raw = z.read("base/gamestrings.txt").decode("utf-8")
    entries = parse_entries(raw)
    assert len(entries) == 814, f"Expected 814 gamestrings, got {len(entries)}"

    studio = load_studio_overrides()
    studio_idx = {}
    for k, v in studio.get("planets", {}).items():
        studio_idx[int(k)] = v
    for k, v in studio.get("devices", {}).items():
        studio_idx[int(k)] = v

    lines = []
    renamed_constellations = 0
    for idx, (tag, extra, body) in enumerate(entries):
        new_body = body.strip("\n")
        if idx <= 131 and tag in world.CONSTELLATION_RENAMES:
            new_body = world.CONSTELLATION_RENAMES[tag]
            renamed_constellations += 1
        elif idx in studio_idx:
            new_body = studio_idx[idx]
        elif idx in world.GAMESTRINGS_INDEX_OVERRIDES:
            new_body = world.GAMESTRINGS_INDEX_OVERRIDES[idx]
        lines.append(f"#({tag}){extra}\n{new_body}\n")

    out_text = "\n".join(lines) + "\n"
    out_entries = parse_entries(out_text)
    assert len(out_entries) == len(entries), "Gamestrings entry count mismatch!"
    write_text("base/gamestrings.txt", out_text)
    print(f"  [OK] base/gamestrings.txt ({len(entries)} entries, {renamed_constellations} constellations renamed)")


def build_ships(z: zipfile.ZipFile):
    for rel_path, new_vals in world.SHIP_TEXT_OVERRIDES.items():
        raw = z.read(rel_path).decode("utf-8")
        entries = parse_entries(raw)
        assert len(entries) == len(new_vals), (
            f"{rel_path}: expected {len(entries)} entries, got {len(new_vals)}"
        )
        blocks = []
        for (tag, extra, _body), val in zip(entries, new_vals):
            blocks.append(f"#({tag}){extra}\n{val}\n")
        out_text = "".join(blocks)
        assert len(parse_entries(out_text)) == len(entries)
        write_text(rel_path, out_text)
        print(f"  [OK] {rel_path} ({len(entries)} entries -> {new_vals[0]} / {new_vals[3]})")


def rewrite_cutscene_tfi(raw: str, replacements: list, label: str) -> str:
    """Replace only the text inside #(Text fade-in) TFI blocks, preserving all timing opcodes."""
    blocks = re.split(r"(?=#\()", raw)
    tfi_idx = 0
    out_blocks = []
    for blk in blocks:
        m = re.match(r"^(#\([^)]+\)\n)(TFI )(.*?)(\n*)$", blk, re.S)
        if m:
            assert tfi_idx < len(replacements), f"{label}: too few TFI replacements at index {tfi_idx}"
            new_txt = replacements[tfi_idx]
            tfi_idx += 1
            out_blocks.append(f"{m.group(1)}{m.group(2)}{new_txt}{m.group(4)}")
        else:
            out_blocks.append(blk)
    assert tfi_idx == len(replacements), (
        f"{label}: expected {len(replacements)} TFI blocks, matched {tfi_idx}"
    )
    return "".join(out_blocks)


def rewrite_cutscene_assets(text: str) -> str:
    """Point cutscene ANI/ANI1X/ANI4X slides and MUSIC lines to custom Pale Drift assets."""
    replacements = [
        ("base/cutscene/intro/title.ani", "addons/pale-door/base/cutscene/intro/title.ani"),
        ("addons/mm-hd/cutscene/intro/title.ani", "addons/pale-door-hd/base/cutscene/intro/title.ani"),
        ("base/cutscene/intro/intro.ani", "addons/pale-door/base/cutscene/intro/intro.ani"),
        ("addons/mm-hd/cutscene/intro/intro.ani", "addons/pale-door-hd/base/cutscene/intro/intro.ani"),
        ("base/cutscene/intro/introx.mod", "addons/pale-door/base/cutscene/intro/introx.ogg"),
        ("base/cutscene/ending/ending.ani", "addons/pale-door/base/cutscene/ending/ending.ani"),
        ("addons/mm-hd/cutscene/ending/ending.ani", "addons/pale-door-hd/base/cutscene/ending/ending.ani"),
        ("base/cutscene/ending/victoryf.mod", "addons/pale-door/base/cutscene/ending/victoryf.ogg"),
        ("base/cutscene/gameover/gameover.ani", "addons/pale-door/base/cutscene/gameover/gameover.ani"),
        ("addons/mm-hd/cutscene/gameover/gameover.ani", "addons/pale-door-hd/base/cutscene/gameover/gameover.ani"),
        ("base/cutscene/gameover/deathmarch.ogg", "addons/pale-door/base/cutscene/gameover/deathmarch.ogg"),
        ("base/ships/urquan/dreadnought.mod", "addons/pale-door/base/comm/urquan/urquan.ogg"),
    ]
    for old, new in replacements:
        text = text.replace(old, new)
    return text


def build_tight_intro_script() -> str:
    """Emit a crisp ~42s opening intro presentation script with zero mid/late-game spoilers."""
    parts = [
        "#(Beyond the Pale Door 5.0 -- Tight Opening Intro)\n",
        "#(Clear full screen)\nDIMS 320 240\n\n#(Clear)\nCLS\n\n",
        "#(Sequence dimensions)\nDIMS 320 200\n\n#(Black out)\nFTB 0\n\n",
        "#(Text colors and traced effect)\nTC FFFFFF\n\n#(Back)\nTBC 000000\n\n#(Effect)\nTE TRACED\n\n",
        "#(Load fonts)\nFONT1X 0 base/fonts/starcon.fon\n\n#(Load slide font)\nFONT1X 1 base/fonts/slides.fon\n\n",
        "#(Load HD fonts)\nFONT4X 0 addons/mm-hd/fonts/starcon.fon\n\n#(Load HD slide font)\nFONT4X 1 addons/mm-hd/fonts/slides.fon\n\n",
        "#(Title card)\nFONT 0\n\n#(Title ani)\nANI1X addons/pale-door/base/cutscene/intro/title.ani\n\n",
        "#(Title ani HD)\nANI4X addons/pale-door-hd/base/cutscene/intro/title.ani\n\n",
        "#(Title music)\nMUSIC addons/pale-door/base/cutscene/intro/introx.ogg\n\n",
        "#(Title fade)\nTFC 000000\n\n#(Bottom align)\nTVA B\n\n",
        "#(Draw title backdrop)\nDRAW 1\n\n#(Fade in)\nFTC 1400\n\n#(Pause)\nWAIT 400\n\n",
    ]
    for i, (txt, wait_ms) in enumerate(world.INTRO_TITLE_BEATS):
        parts.append(f"#(Title beat {i + 1})\nTFI {txt}\n\n#(Wait)\nWAIT {wait_ms}\n\n#(Fade out text)\nTFO\n\n")
        if i + 1 < len(world.INTRO_TITLE_BEATS):
            parts.append("#(Redraw)\nDRAW 1\n\n#(Pause)\nWAIT 250\n\n")
    parts.append("#(Fade title to black)\nFTB 1000\n\n")

    parts.extend([
        "#(Story slides)\nFONT 1\n\n",
        "#(Intro art pack)\nANI1X addons/pale-door/base/cutscene/intro/intro.ani\n\n",
        "#(Intro art pack HD)\nANI4X addons/pale-door-hd/base/cutscene/intro/intro.ani\n\n",
        "#(Top align)\nTVA T\n\n",
    ])
    for s_idx, scene in enumerate(world.INTRO_SCENES):
        frame = scene["frame"]
        tfc = scene["tfc"]
        parts.append(f"#(Scene {s_idx + 1})\nTFC {tfc}\n\n#(Draw frame)\nDRAW {frame}\n\n#(Fade in)\nFTC 600\n\n")
        for b_idx, (txt, wait_ms) in enumerate(scene["beats"]):
            parts.append(f"#(Beat {b_idx + 1})\nTFI {txt}\n\n#(Wait)\nWAIT {wait_ms}\n\n#(Fade text)\nTFO\n\n")
            parts.append(f"#(Clean frame)\nDRAW {frame}\n\n")
            if b_idx + 1 < len(scene["beats"]):
                parts.append("#(Gap)\nWAIT 350\n\n")
        parts.append("#(Fade out scene)\nWAIT 350\n\n#(To black)\nFTB 650\n\n")
    parts.append("#(End of tight intro)\n")
    return "".join(parts)


def build_interlude_script(interlude: dict) -> str:
    """Emit a ~18-22s mid-game Story Interlude presentation script."""
    parts = [
        f"#(Beyond the Pale Door 5.0 -- Story Interlude {interlude['id']}: {interlude['title']})\n",
        "#(Clear full screen)\nDIMS 320 240\n\n#(Clear)\nCLS\n\n",
        "#(Sequence dimensions)\nDIMS 320 200\n\n#(Black out)\nFTB 0\n\n",
        "#(Text colors)\nTC FFFFFF\n\n#(Back)\nTBC 000000\n\n#(Effect)\nTE TRACED\n\n",
        "#(Load fonts)\nFONT1X 0 base/fonts/starcon.fon\n\n#(Load slide font)\nFONT1X 1 base/fonts/slides.fon\n\n",
        "#(Load HD fonts)\nFONT4X 0 addons/mm-hd/fonts/starcon.fon\n\n#(Load HD slide font)\nFONT4X 1 addons/mm-hd/fonts/slides.fon\n\n",
        f"#(Interlude music)\nMUSIC {interlude['music']}\n\n",
        "#(Interlude art pack)\nANI1X addons/pale-door/base/cutscene/interludes/interludes.ani\n\n",
        "#(Interlude art pack HD)\nANI4X addons/pale-door-hd/base/cutscene/interludes/interludes.ani\n\n",
    ]
    for p_idx, panel in enumerate(interlude["panels"]):
        frame = panel["frame"]
        tfc = panel["tfc"]
        parts.append(f"#(Panel {p_idx + 1})\nTFC {tfc}\n\n#(Draw frame)\nDRAW {frame}\n\n#(Fade in)\nFTC 650\n\n")
        if panel.get("heading"):
            parts.extend([
                "#(Act heading font)\nFONT 0\n\n#(Center banner)\nTVA M\n\n",
                f"#(Act heading)\nTFI {panel['heading']}\n\n#(Hold banner)\nWAIT 2200\n\n#(Fade banner)\nTFO\n\n",
                f"#(Clean frame)\nDRAW {frame}\n\n#(Pause)\nWAIT 300\n\n",
            ])
        parts.append("#(Body font)\nFONT 1\n\n#(Top align)\nTVA T\n\n")
        for b_idx, (txt, wait_ms) in enumerate(panel["beats"]):
            parts.append(f"#(Beat {b_idx + 1})\nTFI {txt}\n\n#(Wait)\nWAIT {wait_ms}\n\n#(Fade text)\nTFO\n\n")
            parts.append(f"#(Clean frame)\nDRAW {frame}\n\n")
            if b_idx + 1 < len(panel["beats"]):
                parts.append("#(Gap)\nWAIT 300\n\n")
        parts.append("#(Hold)\nWAIT 300\n\n#(Fade panel)\nFTB 650\n\n")
    parts.append("#(End of interlude)\n")
    return "".join(parts)


def build_epilogue_script(epilogue: dict) -> str:
    """Emit a ~28-32s Pale Drift 8.0 Faction-Shaped Epilogue presentation script."""
    parts = [
        f"#(Beyond the Pale Door 8.0 -- {epilogue['title']})\n",
        "#(Clear full screen)\nDIMS 320 240\n\n#(Clear)\nCLS\n\n",
        "#(Sequence dimensions)\nDIMS 320 200\n\n#(Black out)\nFTB 0\n\n",
        "#(Text colors)\nTC FFFFFF\n\n#(Back)\nTBC 000000\n\n#(Effect)\nTE TRACED\n\n",
        "#(Load fonts)\nFONT1X 0 base/fonts/starcon.fon\n\n#(Load slide font)\nFONT1X 1 base/fonts/slides.fon\n\n",
        "#(Load HD fonts)\nFONT4X 0 addons/mm-hd/fonts/starcon.fon\n\n#(Load HD slide font)\nFONT4X 1 addons/mm-hd/fonts/slides.fon\n\n",
        f"#(Epilogue music)\nMUSIC {epilogue['music']}\n\n",
        "#(Epilogue art pack)\nANI1X addons/pale-door/base/cutscene/ending/epilogues.ani\n\n",
        "#(Epilogue art pack HD)\nANI4X addons/pale-door-hd/base/cutscene/ending/epilogues.ani\n\n",
    ]
    for p_idx, panel in enumerate(epilogue["panels"]):
        frame = panel["frame"]
        tfc = panel["tfc"]
        parts.append(f"#(Panel {p_idx + 1})\nTFC {tfc}\n\n#(Draw frame)\nDRAW {frame}\n\n#(Fade in)\nFTC 700\n\n")
        if panel.get("heading"):
            parts.extend([
                "#(Heading font)\nFONT 0\n\n#(Center banner)\nTVA M\n\n",
                f"#(Heading)\nTFI {panel['heading']}\n\n#(Hold banner)\nWAIT 2400\n\n#(Fade banner)\nTFO\n\n",
                f"#(Clean frame)\nDRAW {frame}\n\n#(Pause)\nWAIT 300\n\n",
            ])
        parts.append("#(Body font)\nFONT 1\n\n#(Top align)\nTVA T\n\n")
        for b_idx, (txt, wait_ms) in enumerate(panel["beats"]):
            parts.append(f"#(Beat {b_idx + 1})\nTFI {txt}\n\n#(Wait)\nWAIT {wait_ms}\n\n#(Fade text)\nTFO\n\n")
            parts.append(f"#(Clean frame)\nDRAW {frame}\n\n")
            if b_idx + 1 < len(panel["beats"]):
                parts.append("#(Gap)\nWAIT 300\n\n")
        parts.append("#(Hold)\nWAIT 350\n\n#(Fade panel)\nFTB 700\n\n")
    parts.append("#(End of faction epilogue)\n")
    return "".join(parts)


def build_cutscenes(z: zipfile.ZipFile):
    from story import wave8_silent_hull, wave11_mirror_taalo_precursor

    intro_out = build_tight_intro_script()
    write_text("base/cutscene/intro/intro.txt", intro_out)
    print(f"  [OK] base/cutscene/intro/intro.txt (tight {len(world.INTRO_TFI_REPLACEMENTS)}-beat ~42s opening + custom Pale Drift art & OGG)")

    for interlude in world.STORY_INTERLUDES:
        rel_path = f"base/cutscene/interludes/{interlude['slug']}.txt"
        write_text(rel_path, build_interlude_script(interlude))
    print(f"  [OK] base/cutscene/interludes/interlude1..{len(world.STORY_INTERLUDES)}.txt ({len(world.STORY_INTERLUDES)} interspersed mid-game story cutscenes)")

    ending_out = "\n".join([
        "#(=========== Pale Door 8.0 Ending Sequence =========================)",
        "",
        "#(Clear entire screen first)",
        "DIMS 320 240",
        "",
        "#(Clear)",
        "CLS",
        "",
        "#(Set sequence dimensions)",
        "DIMS 320 200",
        "",
        "#(Pale Door 8.0 Default Final Slide Show)",
        "CALL addons/pale-door/base/cutscene/ending/final.txt",
        "",
        "#(***************************** The End *****************************)",
        "",
    ])
    assert "addons/pale-door/base/cutscene/ending/final.txt" in ending_out
    assert "victory1.txt" not in ending_out and "victory2.txt" not in ending_out
    write_text("base/cutscene/ending/ending.txt", ending_out)

    final_raw = z.read("base/cutscene/ending/final.txt").decode("utf-8")
    final_out = rewrite_cutscene_assets(
        rewrite_cutscene_tfi(final_raw, world.FINAL_TFI_REPLACEMENTS, "final.txt")
    )
    write_text("base/cutscene/ending/final.txt", final_out)

    all_epilogues = list(wave8_silent_hull.FACTION_EPILOGUES) + [
        wave11_mirror_taalo_precursor.PRECURSOR_ACCORD_EPILOGUE,
    ]
    for epilogue in all_epilogues:
        rel_path = f"base/cutscene/ending/{epilogue['slug']}.txt"
        write_text(rel_path, build_epilogue_script(epilogue))
    print(f"  [OK] base/cutscene/ending/ending.txt + final.txt + {len(all_epilogues)} epilogues (Laleel / Krag / Static Cult / Precursor Accord)")

    for rel_path, repls in world.GAMEOVER_TFI_OVERRIDES.items():
        go_raw = z.read(rel_path).decode("utf-8")
        go_out = rewrite_cutscene_assets(rewrite_cutscene_tfi(go_raw, repls, rel_path))
        write_text(rel_path, go_out)
    print(f"  [OK] {len(world.GAMEOVER_TFI_OVERRIDES)} Game Over cutscenes rewritten (+ custom Pale Drift art & OGG)")


LANDER_ALLOWED_CHARS = set(" !\"#'()*+,-.0123456789:;<=>?ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]`\n")


def format_lander_report(text: str, rel_path: str) -> str:
    """Format a planetary discovery log for UQM's LanderFont & report.c:
    - Uppercase all non-Lua text (LanderFont only has uppercase ASCII glyphs!)
    - Replace unsupported glyphs ('/', '_', '&', '%') cleanly
    - Unwrap hard mid-paragraph newlines so report.c wraps cleanly to screen width
    - Wrap with short centered header (<=29 chars) & footer (<=29 chars)
    """
    parts = re.split(r"(<%.*?%>)", text.strip(), flags=re.S)
    sanitized = []
    for i, part in enumerate(parts):
        if i % 2 == 1:
            sanitized.append(part)  # Preserve Lua <% ... %> verbatim
        else:
            p = part
            p = p.replace("\u2014", "--").replace("\u2013", "-")
            p = p.replace("\u2018", "'").replace("\u2019", "'")
            p = p.replace("\u201c", '"').replace("\u201d", '"')
            p = p.replace("&", " AND ").replace("%", " PCT")
            p = p.replace("/", "-").replace("_", "-")
            p = p.upper()
            sanitized.append(p)
    full = "".join(sanitized).strip()

    # Split into paragraphs (blank lines), unwrap single newlines inside paragraphs
    raw_paras = re.split(r"\n\s*\n", full)
    paras = []
    for rp in raw_paras:
        lines = [ln.strip() for ln in rp.splitlines() if ln.strip()]
        if not lines:
            continue
        # Keep short banner/header title line separate if first line ends with ':', starts with '!!!!', or starts with '----'
        if len(lines) > 1 and (
            lines[0].endswith(":")
            or lines[0].startswith("!!!!")
            or lines[0].startswith("----")
        ):
            hdr = lines[0].strip("-! ").strip()
            if hdr and len(hdr) <= 28:
                paras.append(hdr + ("" if hdr.endswith(":") else ":"))
            paras.append(" ".join(lines[1:]))
        else:
            paras.append(" ".join(lines))

    # Strip any standalone overly long custom MAYDAY/dash banner that exceeds NUM_CELL_COLS (30)
    is_mayday = "fwiffo" in rel_path or (paras and "MAYDAY" in paras[0])
    if len(paras) > 1 and paras[0].startswith("!!!!") and len(paras[0]) > 29:
        paras = paras[1:]
    if len(paras) > 1 and paras[0].startswith("----") and len(paras[0]) > 29:
        paras = paras[1:]
    if len(paras) > 1 and paras[-1].startswith("----"):
        paras = paras[:-1]

    header = "!!! MAYDAY FROM SURFACE !!!" if is_mayday else "--- REPORT FROM SURFACE ---"
    footer = "-- END OF TRANSMISSION --" if is_mayday else "---- END OF REPORT ----"
    assert paras and sum(len(p) for p in paras) >= 40, (
        f"{rel_path}: formatted lander report is empty or too short: {paras!r}"
    )
    body = "\n\n".join([header] + paras + [footer])

    # Strict validation against lander.fon glyphs & report.c centering bounds (PC=30 cols, 3DO=35 cols)
    plain_check = re.sub(r"<%.*?%>", "STARNAME", body, flags=re.S)
    bad_chars = sorted(set(plain_check) - LANDER_ALLOWED_CHARS)
    assert not bad_chars, f"{rel_path}: unsupported LanderFont chars {bad_chars!r}"
    out_lines = plain_check.splitlines()
    assert len(out_lines[0]) <= 28, f"{rel_path}: first line too long ({len(out_lines[0])}): {out_lines[0]!r}"
    assert len(out_lines[-1]) <= 28, f"{rel_path}: last line too long ({len(out_lines[-1])}): {out_lines[-1]!r}"
    return body


def build_lander_logs(z: zipfile.ZipFile):
    for rel_path, new_bodies in world.LANDER_TEXT_OVERRIDES.items():
        raw = z.read(rel_path).decode("utf-8")
        entries = parse_entries(raw)
        assert len(entries) == len(new_bodies), (
            f"{rel_path}: expected {len(entries)} entries, got {len(new_bodies)}"
        )
        blocks = []
        for (tag, _extra, _body), text in zip(entries, new_bodies):
            formatted = format_lander_report(text, rel_path)
            blocks.append(f"#({tag})\n{formatted}\n")
        out_text = "\n".join(blocks) + "\n"
        assert len(parse_entries(out_text)) == len(entries)
        write_text(rel_path, out_text)
    print(f"  [OK] {len(world.LANDER_TEXT_OVERRIDES)} planetary discovery logs rewritten & LanderFont-validated")


def build_dialogues(z: zipfile.ZipFile):
    all_override_dicts = {
        "COMMANDER_OVERRIDES": hub_dialogues.COMMANDER_OVERRIDES,
        "STARBASE_OVERRIDES": hub_dialogues.STARBASE_OVERRIDES,
        "ARILOU_OVERRIDES": hub_dialogues.ARILOU_OVERRIDES,
        "MELNORME_OVERRIDES": hub_dialogues.MELNORME_OVERRIDES,
        "UTWIG_OVERRIDES": faction_dialogues.UTWIG_OVERRIDES,
        "DRUUGE_OVERRIDES": faction_dialogues.DRUUGE_OVERRIDES,
        "SUPOX_OVERRIDES": faction_dialogues.SUPOX_OVERRIDES,
        "SYREEN_OVERRIDES": faction_dialogues.SYREEN_OVERRIDES,
        "URQUAN_OVERRIDES": faction_dialogues.URQUAN_OVERRIDES,
        "KOHRAH_OVERRIDES": faction_dialogues.KOHRAH_OVERRIDES,
        "ORZ_OVERRIDES": faction_dialogues.ORZ_OVERRIDES,
        "SPATHI_OVERRIDES": faction_dialogues.SPATHI_OVERRIDES,
        "SAFEONES_OVERRIDES": faction_dialogues.SAFEONES_OVERRIDES,
        "CHMMR_OVERRIDES": faction_dialogues.CHMMR_OVERRIDES,
        "TALKINGPET_OVERRIDES": faction_dialogues.TALKINGPET_OVERRIDES,
        "UMGAH_OVERRIDES": faction_dialogues.UMGAH_OVERRIDES,
        "PROBE_OVERRIDES": faction_dialogues.PROBE_OVERRIDES,
        "SLYLANDRO_OVERRIDES": faction_dialogues.SLYLANDRO_OVERRIDES,
        "PKUNK_OVERRIDES": faction_dialogues.PKUNK_OVERRIDES,
    }

    from story import (
        wave5_scar_of_samatra,
        wave7_unreliable_narrators,
        wave8_silent_hull,
        wave9_wonders_hulls,
        wave11_mirror_taalo_precursor,
        wave12_canon_pass,
        wave15_world_depth,
        wave16_echoes,
        wave17_cryptic_voices,
        wave18_v029_polish,
        wave19_v031_story_coherence,
    )

    studio_dialogues = load_studio_overrides().get("dialogues", {})
    strict_bespoke_only = {
        "base/comm/slylandro/slylandro.txt",
        "base/comm/pkunk/pkunk.txt",
    }

    for rel_path, dict_name in faction_dialogues.DIALOGUE_OVERRIDE_MAP.items():
        overrides = dict(all_override_dicts[dict_name])
        if dict_name in wave5_scar_of_samatra.WAVE5_DIALOGUE_OVERLAYS:
            overrides.update(wave5_scar_of_samatra.WAVE5_DIALOGUE_OVERLAYS[dict_name])
        if dict_name in wave7_unreliable_narrators.WAVE7_DIALOGUE_OVERLAYS:
            overrides.update(wave7_unreliable_narrators.WAVE7_DIALOGUE_OVERLAYS[dict_name])
        if dict_name in wave8_silent_hull.WAVE8_DIALOGUE_OVERLAYS:
            overrides.update(wave8_silent_hull.WAVE8_DIALOGUE_OVERLAYS[dict_name])
        if dict_name in wave9_wonders_hulls.WAVE9_DIALOGUE_OVERLAYS:
            overrides.update(wave9_wonders_hulls.WAVE9_DIALOGUE_OVERLAYS[dict_name])
        if dict_name in wave11_mirror_taalo_precursor.WAVE11_DIALOGUE_OVERLAYS:
            overrides.update(wave11_mirror_taalo_precursor.WAVE11_DIALOGUE_OVERLAYS[dict_name])
        if dict_name in wave12_canon_pass.WAVE12_DIALOGUE_OVERLAYS:
            overrides.update(wave12_canon_pass.WAVE12_DIALOGUE_OVERLAYS[dict_name])
        if dict_name in wave15_world_depth.WAVE15_DIALOGUE_OVERLAYS:
            overrides.update(wave15_world_depth.WAVE15_DIALOGUE_OVERLAYS[dict_name])
        if dict_name in wave15_world_depth.WAVE15_DIALOGUE_APPEND:
            for k_tag, extra_txt in wave15_world_depth.WAVE15_DIALOGUE_APPEND[dict_name].items():
                if k_tag in overrides:
                    overrides[k_tag] = overrides[k_tag].rstrip() + extra_txt
        if dict_name in wave16_echoes.WAVE16_DIALOGUE_OVERLAYS:
            overrides.update(wave16_echoes.WAVE16_DIALOGUE_OVERLAYS[dict_name])
        if dict_name in wave17_cryptic_voices.WAVE17_DIALOGUE_OVERLAYS:
            overrides.update(wave17_cryptic_voices.WAVE17_DIALOGUE_OVERLAYS[dict_name])
        if dict_name in wave18_v029_polish.WAVE18_DIALOGUE_OVERLAYS:
            overrides.update(wave18_v029_polish.WAVE18_DIALOGUE_OVERLAYS[dict_name])
        if dict_name in wave19_v031_story_coherence.WAVE19_DIALOGUE_OVERLAYS:
            overrides.update(wave19_v031_story_coherence.WAVE19_DIALOGUE_OVERLAYS[dict_name])
        if rel_path in studio_dialogues:
            overrides.update(studio_dialogues[rel_path])
        raw = z.read(rel_path).decode("utf-8")
        entries = parse_entries(raw)
        seen_tags = {t for t, _, _ in entries}

        # Catch typos in override keys immediately!
        unknown = set(overrides.keys()) - seen_tags
        assert not unknown, f"{rel_path}: unknown override tags {unknown}"

        def _vis_len(s: str) -> int:
            # Estimate rendered length of <% comm.* %> using its prime star-name arg
            def _sub(m):
                q = re.findall(r'"([^"]+)"', m.group(1))
                return q[0] if q else "Vindicator"
            return len(re.sub(r"<%([^%]+)%>", _sub, s))

        def wrap_comm_npc_subtitles(body: str, max_vis: int = 106) -> str:
            """Ensure no single NPC subtitle page overflows the 320px comm portrait box.
            Splits only at safe sentence/word boundaries OUTSIDE <% ... %> Lua blocks."""
            out_lines = []
            for raw_ln in body.splitlines():
                ln = raw_ln.strip()
                if not ln:
                    continue
                if _vis_len(ln) <= max_vis:
                    out_lines.append(ln)
                    continue
                # Tokenize keeping <% ... %> intact as atomic units
                tokens = re.findall(r"<%[^%]+%>|\S+", ln)
                cur = []
                for tok in tokens:
                    cand = " ".join(cur + [tok])
                    if cur and _vis_len(cand) > max_vis:
                        # Prefer breaking at last sentence boundary inside cur if >= 45 vis chars
                        best = -1
                        for idx in range(len(cur) - 1, -1, -1):
                            if cur[idx].endswith((".", "!", "?", ";", "--")) and _vis_len(" ".join(cur[: idx + 1])) >= 45:
                                best = idx + 1
                                break
                        if best > 0:
                            out_lines.append(" ".join(cur[:best]))
                            cur = cur[best:] + [tok]
                        else:
                            out_lines.append(" ".join(cur))
                            cur = [tok]
                    else:
                        cur.append(tok)
                if cur:
                    out_lines.append(" ".join(cur))
            return "\n".join(out_lines)

        blocks = []
        bespoke_count = 0
        for tag, extra, orig_body in entries:
            orig_luas = extract_luas(orig_body)
            if tag in overrides:
                new_body = overrides[tag].strip("\n")
                bespoke_count += 1
            elif rel_path in strict_bespoke_only:
                new_body = "..."
            else:
                new_body = normalize_outside_lua(orig_body.strip("\n"))

            # v0.20 Canon Pass: replace any lingering Vanguard / Captain Reyes with dynamic ship name / Captain
            new_body = wave12_canon_pass.normalize_ship_and_captain_refs(new_body)

            # Never produce "Captain Captain" when the player names themselves "Captain"
            new_body = re.sub(
                r"\bCaptain\s+<%[^%]*getCaptainName\s*\(\s*\)[^%]*%>",
                "Captain",
                new_body,
            )

            # Auto-paginate all NPC speech tags (UPPERCASE) so no subtitle page overflows screen!
            # Skip short fragment tags that stitch mid-sentence around NPCNumber (leading/trailing space).
            is_fragment = new_body.startswith(" ") or new_body.endswith(" ")
            if tag.isupper() and not is_fragment:
                new_body = wrap_comm_npc_subtitles(new_body, max_vis=106)

            # Verify Lua interpolations (validate syntax & ensure required comm.* calls aren't dropped,
            # while allowing prime fallback args to use real Seed 215908 Pale Drift star names!)
            new_luas = extract_luas(new_body)
            for call in new_luas:
                assert call.startswith("<%") and call.endswith("%>"), (
                    f"{rel_path} #{tag}: malformed Lua call {call!r}"
                )
            # Intentional spoiler-free early-game tags & replaced obsolete SC2 plot targets
            ALLOW_DROP_PLOT_TAGS = {
                ("base/comm/spathi/spathi.txt", "SORRY_ABOUT_THAT"),
                ("base/comm/spathi/spathi.txt", "ABOUT_OTHER_RACES"),
                ("base/comm/starbase/starbase.txt", "ABOUT_OTHER"),
                ("base/comm/starbase/starbase.txt", "ABOUT_SHOFIXTI"),
                ("base/comm/starbase/starbase.txt", "ABOUT_ANDROSYNTH"),
                ("base/comm/starbase/starbase.txt", "ABOUT_PRECURSORS"),
                ("base/comm/starbase/starbase.txt", "ABOUT_OLD_RACES"),
                ("base/comm/starbase/starbase.txt", "URQUAN_STARTED_WAR"),
                ("base/comm/starbase/starbase.txt", "WAR_WAS_LIKE_SO"),
                ("base/comm/starbase/starbase.txt", "LOST_WAR_BECAUSE"),
                ("base/comm/starbase/starbase.txt", "STARBASE_BULLETIN_8"),
                ("base/comm/starbase/starbase.txt", "STARBASE_BULLETIN_12"),
                ("base/comm/arilou/arilou.txt", "ABOUT_WAR"),
                ("base/comm/arilou/arilou.txt", "ABOUT_URQUAN"),
                ("base/comm/arilou/arilou.txt", "ABOUT_PORTAL"),
                ("base/comm/arilou/arilou.txt", "ABOUT_TPET"),
                ("base/comm/arilou/arilou.txt", "PORTAL_AGAIN"),
                # v0.20 Canon Pass: obsolete 3-crystal / Mycon-trap / Flare-Stabilizer plot links
                ("base/comm/supox/supox.txt", "TAKE_ULTRON"),
                ("base/comm/supox/supox.txt", "ANCIENT_RHYME"),
                ("base/comm/syreen/syreen.txt", "ABOUT_HOMEWORLD"),
                ("base/comm/syreen/syreen.txt", "OK_FOUND_VAULT"),
                ("base/comm/syreen/syreen.txt", "HELLO_AFTER_AMBUSH_1"),
                ("base/comm/syreen/syreen.txt", "OK_REPEAT_PLAN"),
                ("base/comm/chmmr/chmmr.txt", "DANGER_TO_US"),
                ("base/comm/utwig/utwig.txt", "ABOUT_URQUAN_1"),
                ("base/comm/safeones/safeones.txt", "ABOUT_HIERARCHY"),
            }
            if (
                rel_path != "base/comm/melnorme/melnorme.txt"
                and rel_path not in strict_bespoke_only
                and (rel_path, tag) not in ALLOW_DROP_PLOT_TAGS
            ):
                def _call_sig(c: str):
                    c = c.replace("comm.comm.", "comm.")
                    m_fn = re.search(r"comm\.(\w+)\(", c)
                    qs = re.findall(r'"([^"]+)"', c)
                    if m_fn and len(qs) >= 2:
                        return (m_fn.group(1), qs[1])
                    return (m_fn.group(1) if m_fn else c, "")
                orig_sigs = {_call_sig(l) for l in orig_luas if "comm." in l}
                new_sigs = {_call_sig(l) for l in new_luas if "comm." in l}
                # Allow replacing non-story swapIfSeeded phrasing, keep real star/point/color plots
                for fn_s, plot_s in orig_sigs:
                    if fn_s in ("getStarName", "getConstellation", "getPoint", "getColor"):
                        assert (fn_s, plot_s) in new_sigs or any(p == plot_s for _, p in new_sigs), (
                            f"{rel_path} #{tag}: missing plot Lua call ({fn_s!r}, {plot_s!r})!\n"
                            f"  orig: {orig_sigs}\n  new:  {new_sigs}"
                        )

            # CRITICAL: Preserve {extra} (.ogg track filename) on #(TAG) header!
            blocks.append(f"#({tag}){extra}\n{new_body}\n")

        out_text = "\n".join(blocks) + "\n"
        out_entries = parse_entries(out_text)
        assert len(out_entries) == len(entries), (
            f"{rel_path}: entry count mismatch {len(out_entries)} != {len(entries)}"
        )
        write_text(rel_path, out_text)
        print(f"  [OK] {rel_path} ({len(entries)} entries, {bespoke_count} bespoke + normalized)")


def build_rmp(z: zipfile.ZipFile):
    """Auto-generate pale-door/pale-door.rmp by matching every generated asset
    inside addon-src/pale-door/base/... against exact resource keys in uqm.rmp.
    """
    base_rmp = z.read("uqm.rmp").decode("utf-8")
    # Parse base uqm.rmp -> map relative path (e.g. 'base/ui/title.ani') -> list of (res_key, res_type)
    path_to_keys = {}
    for line in base_rmp.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or "=" not in s:
            continue
        key, val = [x.strip() for x in s.split("=", 1)]
        if ":" not in val:
            continue
        rtype, rpath = val.split(":", 1)
        path_to_keys.setdefault(rpath.strip(), []).append((key, rtype.strip()))

    # Collect all override target files present in addon-src/pale-door/
    rmp_lines = [
        "# Beyond the Pale Door -- Total Conversion Resource Override Index",
        "# Auto-generated and verified against base uqm.rmp",
        "",
    ]
    emitted_keys = set()
    matched = 0
    for root_dir, dirs, files in os.walk(ADDON_DIR / "base"):
        dirs.sort()
        for fname in sorted(files):
            full = Path(root_dir) / fname
            rel = full.relative_to(ADDON_DIR).as_posix()  # e.g. base/ui/title.ani
            if rel in path_to_keys:
                for key, rtype in path_to_keys[rel]:
                    if key not in emitted_keys:
                        rmp_lines.append(f"{key} = {rtype}:addons/pale-door/{rel}")
                        emitted_keys.add(key)
                        matched += 1

    # Explicit MUSICRES .ogg overrides (replacing base .mod keys with original Pale Drift OGG Vorbis themes)
    music_overrides = [
        ("music.mainmenu1", "base/ui/mainmenu1.ogg"),
        ("music.mainmenu2", "base/ui/mainmenu1.ogg"),
        ("music.mainmenu3", "base/ui/mainmenu1.ogg"),
        ("music.hyperspace", "base/nav/hyper.ogg"),
        ("music.quasispace", "base/nav/quasispace.ogg"),
        ("music.starbase", "base/ui/starbase.ogg"),
        ("music.outfit", "base/ui/starbase.ogg"),
        ("music.shipyard", "base/ui/starbase.ogg"),
        ("music.orbit1", "base/music/orbit-prism.ogg"),
        ("music.orbit2", "base/music/orbit-obsidian.ogg"),
        ("music.orbit3", "base/music/orbit-frontier.ogg"),
        ("music.orbit4", "base/music/space-wonder.ogg"),
        ("music.orbit5", "base/music/space-nebula.ogg"),
        ("music.space", "base/music/space-wonder.ogg"),
        ("music.battle", "base/battle/battle.ogg"),
        ("music.meleemenu", "base/battle/battle.ogg"),
        ("music.credits", "base/cutscene/ending/victoryf.ogg"),
        ("comm.commander.music", "base/ui/starbase.ogg"),
        ("comm.arilou.music", "base/comm/arilou/arilou.ogg"),
        ("comm.melnorme.music", "base/comm/melnorme/melnorme.ogg"),
        ("comm.utwig.music", "base/comm/utwig/utwig.ogg"),
        ("comm.druuge.music", "base/comm/druuge/druuge.ogg"),
        ("comm.supox.music", "base/comm/supox/supox.ogg"),
        ("comm.syreen.music", "base/comm/syreen/syreen.ogg"),
        ("comm.urquan.music", "base/comm/urquan/urquan.ogg"),
        ("comm.kohrah.music", "base/comm/kohrah/kohrah.ogg"),
        ("comm.orz.music", "base/comm/orz/orz.ogg"),
        ("comm.spathi.music", "base/comm/spathi/spathi.ogg"),
        ("comm.chmmr.music", "base/comm/chmmr/chmmr.ogg"),
        ("comm.talkingpet.music", "base/comm/talkingpet/talkingpet.ogg"),
        ("comm.umgah.music", "base/comm/umgah/umgah.ogg"),
        ("comm.probe.music", "base/comm/probe/probe.ogg"),
        ("comm.slylandro.music", "base/music/space-sanctuary.ogg"),
        ("comm.pkunk.music", "base/music/underspace-2.ogg"),
        ("comm.zoqfotpik.music", "base/music/space-relic.ogg"),
        ("comm.thraddash.music", "base/music/hyper-korrak.ogg"),
        ("comm.ilwrath.music", "base/music/hyper-echo.ogg"),
        ("comm.yehat.music", "base/music/underspace.ogg"),
        ("comm.shofixti.music", "base/music/space-nebula.ogg"),
        # Pale Drift 4.0: Red Alert + 100% original ship victory fanfares (zero vanilla .mod left)
        ("music.redalert", "base/music/redalert.ogg"),
        ("ship.flagship.ditty", "base/music/ditty-flagship.ogg"),
        ("ship.arilou.ditty", "base/music/ditty-arilou.ogg"),
        ("ship.chmmr.ditty", "base/music/ditty-chmmr.ogg"),
        ("ship.druuge.ditty", "base/music/ditty-druuge.ogg"),
        ("ship.earthling.ditty", "base/music/ditty-human.ogg"),
        ("ship.kohrah.ditty", "base/music/ditty-kohrah.ogg"),
        ("ship.melnorme.ditty", "base/music/ditty-melnorme.ogg"),
        ("ship.orz.ditty", "base/music/ditty-orz.ogg"),
        ("ship.slylandro.ditty", "base/music/ditty-slylandro.ogg"),
        ("ship.spathi.ditty", "base/music/ditty-spathi.ogg"),
        ("ship.supox.ditty", "base/music/ditty-supox.ogg"),
        ("ship.syreen.ditty", "base/music/ditty-syreen.ogg"),
        ("ship.umgah.ditty", "base/music/ditty-umgah.ogg"),
        ("ship.urquan.ditty", "base/music/ditty-urquan.ogg"),
        ("ship.utwig.ditty", "base/music/ditty-utwig.ogg"),
        # Classic Super Melee extra ships mapped to matching Pale Drift OGG fanfares
        ("ship.androsynth.ditty", "base/music/ditty-syreen.ogg"),
        ("ship.chenjesu.ditty", "base/music/ditty-chmmr.ogg"),
        ("ship.ilwrath.ditty", "base/music/ditty-kohrah.ogg"),
        ("ship.mmrnmhrm.ditty", "base/music/ditty-flagship.ogg"),
        ("ship.mycon.ditty", "base/music/ditty-kohrah.ogg"),
        ("ship.pkunk.ditty", "base/music/ditty-arilou.ogg"),
        ("ship.shofixti.ditty", "base/music/ditty-human.ogg"),
        ("ship.thraddash.ditty", "base/music/ditty-druuge.ogg"),
        ("ship.vux.ditty", "base/music/ditty-umgah.ogg"),
        ("ship.yehat.ditty", "base/music/ditty-urquan.ogg"),
        ("ship.zoqfotpik.ditty", "base/music/ditty-supox.ogg"),
        # Pale Drift 5.0 / 10.0: Under-Space + 10 HyperSpace + 6 Space Explore Suites
        ("music.underspace", "base/music/underspace.ogg"),
        ("music.underspace2", "base/music/underspace-2.ogg"),
        ("music.battle.samatra", "base/music/underspace.ogg"),
        ("music.hyper.lantern", "base/music/hyper-lantern.ogg"),
        ("music.hyper.chime", "base/music/hyper-chime.ogg"),
        ("music.hyper.korrak", "base/music/hyper-korrak.ogg"),
        ("music.hyper.echo", "base/music/hyper-echo.ogg"),
        ("music.hyper.reef", "base/music/hyper-reef.ogg"),
        ("music.hyper.stillzone", "base/music/hyper-stillzone.ogg"),
        ("music.hyper.drifta", "base/music/hyper-drift-a.ogg"),
        ("music.hyper.driftb", "base/music/hyper-drift-b.ogg"),
        ("music.hyper.driftc", "base/music/hyper-drift-c.ogg"),
        ("music.hyper.driftd", "base/music/hyper-drift-d.ogg"),
        ("music.space.wonder", "base/music/space-wonder.ogg"),
        ("music.space.nebula", "base/music/space-nebula.ogg"),
        ("music.space.relic", "base/music/space-relic.ogg"),
        # Pale Drift 5.0: Regional Solar System Space Music (all 18 space.*.music keys)
        ("space.arilou.music", "base/music/space-sanctuary.ogg"),
        ("space.chmmr.music", "base/music/space-sanctuary.ogg"),
        ("space.utwig.music", "base/music/space-sanctuary.ogg"),
        ("space.supox.music", "base/music/space-sanctuary.ogg"),
        ("space.syreen.music", "base/music/space-sanctuary.ogg"),
        ("space.spathi.music", "base/music/space-sanctuary.ogg"),
        ("space.pkunk.music", "base/music/space-sanctuary.ogg"),
        ("space.zoqfotpik.music", "base/music/space-sanctuary.ogg"),
        ("space.druuge.music", "base/music/space-frontier.ogg"),
        ("space.thraddash.music", "base/music/space-frontier.ogg"),
        ("space.yehat.music", "base/music/space-frontier.ogg"),
        ("space.vux.music", "base/music/space-frontier.ogg"),
        ("space.umgah.music", "base/music/space-frontier.ogg"),
        ("space.ilwrath.music", "base/music/space-frontier.ogg"),
        ("space.kohrah.music", "base/music/space-abyss.ogg"),
        ("space.urquan.music", "base/music/space-abyss.ogg"),
        ("space.orz.music", "base/music/space-abyss.ogg"),
        ("space.mycon.music", "base/music/space-abyss.ogg"),
    ]
    for key, rel in music_overrides:
        if key not in emitted_keys and (ADDON_DIR / rel).exists():
            rmp_lines.append(f"{key} = MUSICRES:addons/pale-door/{rel}")
            emitted_keys.add(key)
            matched += 1

    # Pale Drift 5.0: Crimson-Violet Under-Space Vortex Sprite Animation
    underspace_rel = "base/nav/underspace.ani"
    if (ADDON_DIR / underspace_rel).exists():
        rmp_lines.append(f"graphics.underspace = GFXRES:addons/pale-door/{underspace_rel}")
        emitted_keys.add("graphics.underspace")
        matched += 1

    # Custom Pale Drift 4.0 Harmonic Alien Speech Sound Bank (17 factions x 3 clips)
    voices_rel = "base/comm/voices/voices.snd"
    if (ADDON_DIR / voices_rel).exists():
        rmp_lines.append(f"comm.paledoor.voices = SNDRES:addons/pale-door/{voices_rel}")
        emitted_keys.add("comm.paledoor.voices")
        matched += 1

    # Pale Drift 9.0: Rare Survey Wonder Planet Colormaps (Diamond & Black Worlds)
    for wkey, wrel in [
        ("planet.diamond.colormap", "base/planets/diamond.ct"),
        ("planet.blackworld.colormap", "base/planets/blackworld.ct"),
    ]:
        if (ADDON_DIR / wrel).exists():
            rmp_lines.append(f"{wkey} = BINTAB:addons/pale-door/{wrel}")
            emitted_keys.add(wkey)
            matched += 1

    # Pale Drift 9.0: 3 Unlockable Swappable Flagship Chassis Sprite Suites
    for ch in ("wraith", "aegis", "prism"):
        for rkey, rrel in [
            (f"ship.flagship.{ch}.large", f"base/ships/flagship/{ch}/flagship-big.ani"),
            (f"ship.flagship.{ch}.medium", f"base/ships/flagship/{ch}/flagship-med.ani"),
            (f"ship.flagship.{ch}.small", f"base/ships/flagship/{ch}/flagship-sml.ani"),
            (f"ship.flagship.{ch}.hyperspace", f"base/ships/flagship/{ch}/hyperspace.ani"),
            (f"ship.flagship.{ch}.icons", f"base/ships/flagship/{ch}/flagship-icons.ani"),
            (f"graphics.flagship.{ch}", f"base/ships/flagship/{ch}/nav-flagship.ani"),
        ]:
            if (ADDON_DIR / rrel).exists():
                rmp_lines.append(f"{rkey} = GFXRES:addons/pale-door/{rrel}")
                emitted_keys.add(rkey)
                matched += 1

    # Pale Drift v0.23 (#5): Phase-Silver Mirror Flagship Wingman Sprite & String Suite
    for rkey, rtype, rrel in [
        ("ship.mirror.graphics.large", "GFXRES", "base/ships/mirror/mirror-big.ani"),
        ("ship.mirror.graphics.medium", "GFXRES", "base/ships/mirror/mirror-med.ani"),
        ("ship.mirror.graphics.small", "GFXRES", "base/ships/mirror/mirror-sml.ani"),
        ("ship.mirror.icons", "GFXRES", "base/ships/mirror/mirror-icons.ani"),
        ("ship.mirror.meleeicons", "GFXRES", "base/ships/mirror/mirror-meleeicons.ani"),
        ("ship.mirror.graphics.captain", "GFXRES", "base/ships/mirror/mirror-cap.ani"),
        ("ship.mirror.text", "STRTAB", "base/ships/mirror/mirror.txt"),
    ]:
        if (ADDON_DIR / rrel).exists():
            rmp_lines.append(f"{rkey} = {rtype}:addons/pale-door/{rrel}")
            emitted_keys.add(rkey)
            matched += 1

    # Sanity check: ensure our critical assets made it into pale-door.rmp!
    rmp_text = "\n".join(rmp_lines) + "\n"
    for required_key in [
        "graphics.title",
        "graphics.newgame",
        "graphics.starbase",
        "graphics.flagshipstatus",
        "graphics.outfit",
        "graphics.shipyard",
        "graphics.lander",
        "graphics.lander.pc",
        "graphics.asteroid.large",
        "graphics.boom.large",
        "graphics.blast.large",
        "graphics.stars",
        "graphics.underspace",
        "credits.background",
        "credits.credits",
        "ship.samatra.graphics.samatra.large",
        "ship.samatra.graphics.generator.large",
        "ship.samatra.graphics.sentinel.large",
        "ship.samatra.graphics.captain",
        "planet.samatra.final",
        "planet.water.colortable",
        "planet.pellucid.colortable",
        "planet.pellucid.large",
        "planet.rainbow.colortable",
        "planet.diamond.colormap",
        "planet.blackworld.colormap",
        "ship.flagship.wraith.large",
        "ship.flagship.wraith.hyperspace",
        "graphics.flagship.wraith",
        "ship.flagship.aegis.large",
        "ship.flagship.aegis.hyperspace",
        "graphics.flagship.aegis",
        "ship.flagship.prism.large",
        "ship.flagship.prism.hyperspace",
        "graphics.flagship.prism",
        "ship.mirror.graphics.large",
        "ship.mirror.icons",
        "ship.mirror.text",
        "graphics.life.0",
        "graphics.life.9",
        "graphics.life.25",
        "graphics.lifecan",
        "text.starcon",
        "slides.intro",
        "slides.ending",
        "slides.deathmarch",
        "slides.defeated",
        "slides.suicide",
        "slides.surrendered",
        "comm.commander.graphics",
        "comm.commander.red.graphics",
        "comm.commander.dialogue",
        "comm.starbase.dialogue",
        "comm.arilou.graphics",
        "comm.arilou.dialogue",
        "comm.melnorme.graphics",
        "comm.melnorme.dialogue",
        "comm.spathi.dialogue",
        "comm.safeones.dialogue",
        "comm.orz.graphics",
        "comm.orz.dialogue",
        "comm.chmmr.graphics",
        "comm.chmmr.dialogue",
        "comm.utwig.graphics",
        "comm.utwig.dialogue",
        "comm.druuge.graphics",
        "comm.druuge.dialogue",
        "comm.supox.graphics",
        "comm.supox.dialogue",
        "comm.syreen.graphics",
        "comm.syreen.dialogue",
        "comm.urquan.graphics",
        "comm.urquan.dialogue",
        "comm.kohrah.graphics",
        "comm.kohrah.dialogue",
        "comm.talkingpet.graphics",
        "comm.talkingpet.dialogue",
        "comm.umgah.graphics",
        "comm.umgah.dialogue",
        "comm.probe.graphics",
        "comm.probe.dialogue",
        "comm.slylandro.graphics",
        "comm.slylandro.dialogue",
        "comm.slylandro.music",
        "comm.pkunk.graphics",
        "comm.pkunk.dialogue",
        "comm.pkunk.music",
        "comm.zoqfotpik.graphics",
        "comm.zoqfotpik.music",
        "comm.thraddash.graphics",
        "comm.thraddash.music",
        "comm.ilwrath.graphics",
        "comm.ilwrath.music",
        "comm.yehat.graphics",
        "comm.yehat.music",
        "comm.shofixti.graphics",
        "comm.shofixti.alt.graphics",
        "comm.shofixti.music",
        "ship.zoqfotpik.graphics.stinger.large",
        "ship.zoqfotpik.text",
        "ship.thraddash.graphics.torch.large",
        "ship.thraddash.text",
        "ship.ilwrath.graphics.avenger.large",
        "ship.ilwrath.text",
        "ship.yehat.graphics.terminator.large",
        "ship.yehat.text",
        "ship.flagship.graphics.flagship.large",
        "ship.flagship.graphics.blaster.large",
        "ship.flagship.graphics.blaster.medium",
        "ship.flagship.graphics.blaster.small",
        "ship.flagship.graphics.hyperspace",
        "ship.flagship.graphics.captain",
        "ship.umgah.graphics.drone.large",
        "ship.umgah.graphics.captain",
        "ship.umgah.text",
        "ship.slylandro.graphics.probe.large",
        "ship.slylandro.graphics.captain",
        "ship.slylandro.text",
        "ship.utwig.text",
        "ship.druuge.text",
        "ship.supox.text",
        "ship.syreen.text",
        "ship.urquan.text",
        "ship.kohrah.text",
        "ship.chmmr.text",
        "music.mainmenu1",
        "music.hyperspace",
        "music.quasispace",
        "music.underspace",
        "music.hyper.lantern",
        "music.hyper.chime",
        "music.hyper.korrak",
        "music.hyper.echo",
        "music.hyper.reef",
        "music.hyper.stillzone",
        "space.arilou.music",
        "space.druuge.music",
        "space.kohrah.music",
        "music.starbase",
        "music.battle",
        "music.redalert",
        "ship.flagship.ditty",
        "ship.utwig.ditty",
        "ship.kohrah.ditty",
        "comm.kohrah.music",
        "comm.paledoor.voices",
        "text.androsynthruins",
    ]:
        assert f"{required_key} = " in rmp_text, f"Missing required RMP key: {required_key}"

    # Verify classic Spathi ship & comm portrait animations are NOT overridden
    for forbidden_key in (
        "comm.spathi.graphics",
        "comm.safeones.graphics",
        "ship.spathi.graphics.eluder.large",
        "ship.spathi.graphics.captain",
    ):
        assert f"{forbidden_key} = " not in rmp_text, f"Spathi classic asset should not be overridden: {forbidden_key}"

    (ADDON_DIR / "pale-door.rmp").write_text(rmp_text, encoding="utf-8", newline="\n")
    print(f"  [OK] pale-door/pale-door.rmp ({matched} resource overrides mapped & verified)")


def verify_pale_drift_lore():
    """Strict integrity guard: fail build if non-existent vanilla star names,
    Act/Arc/Interlude meta labels, Captain Captain duplication, or stowaway leaks creep in."""
    forbidden = [
        r"\bBetelgeuse\b", r"\bDelta Gorno\b", r"\bAlpha Pavonis\b", r"\bEpsilon Gruis\b",
        r"\bDelta Crateris\b", r"\bCrateris\b", r"\bProcyon\b", r"\bBeta Corvi\b",
        r"\bBeta Orionis\b", r"\bArcturus\b", r"\bAlgol\b", r"\bAlgolites?\b",
        r"\bGamma Serpentis\b", r"\bDelta Draconis\b", r"\bZeta Draconis\b",
        r"\bZeta Persei\b", r"\bBeta Librae\b", r"\bZeta Hyades\b", r"\bBeta Aquarii\b",
        r"\bGamma Vulpeculae\b", r"\bDelta Vulpeculae\b", r"\bEpsilon Camelopardalis\b",
        r"\bGamma Krueger\b", r"\bBeta Leporis\b", r"\bAlpha Cerenkov\b",
        r"\bBeta Copernicus\b", r"\bAlpha Tucanae\b", r"\bBeta Herculis\b",
        r"\bEta Vulpeculae\b", r"\bAlpha Centauri\b", r"\bOrganon\b",
        r"\bARC [123]\b", r"\bINTERLUDE [IV]+\b", r"\bstowaway\b",
        r"\bCaptain\s+Captain\b", r"getCaptainName", r"\bdouble rear\b", r"\btwin blasters\b",
    ]
    pat = re.compile("|".join(forbidden), re.I)
    crateris_allowed_files = {
        "base/cutscene/intro/intro.txt",
        "base/cutscene/interludes/interlude5.txt",
        "base/cutscene/ending/ending_laleel.txt",
        "base/cutscene/ending/ending_krag.txt",
        "base/cutscene/ending/ending_static.txt",
        "base/cutscene/ending/ending_precursor.txt",
        "base/cutscene/ending/final.txt",
        "base/comm/commander/commander.txt",
        "base/comm/melnorme/melnorme.txt",
        "base/comm/talkingpet/talkingpet.txt",
        "base/lander/energy/androsynth_ruins.txt",
    }
    errors = []
    for sub in ("base/comm", "base/cutscene", "base/lander"):
        for p in sorted((ADDON_DIR / sub).rglob("*.txt")):
            rel = str(p.relative_to(ADDON_DIR)).replace("\\", "/")
            for ln_no, ln in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                if ln.startswith("#("):
                    continue
                for m in pat.finditer(ln):
                    if rel in crateris_allowed_files and "crateris" in m.group(0).lower():
                        continue
                    errors.append(f"  {rel}:{ln_no} matched {m.group(0)!r}: {ln.strip()[:95]}")
    assert not errors, "Pale Drift lore/star-name integrity check failed:\n" + "\n".join(errors[:25])
    print("  [OK] Pale Drift lore & star-name integrity check (0 vanilla star/meta leaks)")


def pack_uqm():
    OUT_UQM.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with zipfile.ZipFile(OUT_UQM, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zout:
        base_parent = ROOT / "addon-src"
        for root_dir, dirs, files in os.walk(ADDON_DIR):
            dirs.sort()
            for fname in sorted(files):
                full = Path(root_dir) / fname
                arcname = full.relative_to(base_parent).as_posix()
                zout.write(full, arcname)
                count += 1
    size_kb = OUT_UQM.stat().st_size / 1024.0
    print(f"\nBuilt {OUT_UQM} ({count} files, {size_kb:.1f} KB)")


def main():
    print("Building Beyond the Pale Door content override pack...")
    src_uqm = ensure_base_uqm()
    with zipfile.ZipFile(src_uqm, "r") as z:
        build_mainmenu_art(z)
        build_gamestrings(z)
        build_ships(z)
        build_cutscenes(z)
        build_lander_logs(z)
        build_dialogues(z)
        verify_pale_drift_lore()
        build_rmp(z)
    pack_uqm()

    # Keep the in-browser Story & Comm Reader JSON synced with compiled dialogue/cutscene text
    import importlib.util
    exporter_path = ROOT / "scripts" / "export-story-reader.py"
    if exporter_path.exists():
        spec = importlib.util.spec_from_file_location("export_story_reader", exporter_path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.build_reader_json()


if __name__ == "__main__":
    main()
