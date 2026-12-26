#!/usr/bin/env python3
"""Dump the final merged per-tag dialogue across all 19 Pale Drift factions
and run Pale Drift 0.20 Canon Pass lint checks to surface legacy contradictions,
UI/mechanics leaks, hardcoded dates/ship names, and vestigial SC2 remnants.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))


def load_merged_dialogues() -> dict[str, list[tuple[str, str, bool]]]:
    """Compute exact final merged dialogue entries identically to scripts/build-addon.py."""
    from story import (
        faction_dialogues,
        hub_dialogues,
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

    base_uqm = ROOT / "public" / "assets" / "mm-0.8.5-content.uqm"
    strict_bespoke_only = {
        "base/comm/slylandro/slylandro.txt",
        "base/comm/pkunk/pkunk.txt",
    }
    out: dict[str, list[tuple[str, str, bool]]] = {}

    with zipfile.ZipFile(base_uqm, "r") as z:
        for rel_path, dict_name in faction_dialogues.DIALOGUE_OVERRIDE_MAP.items():
            overrides = dict(all_override_dicts[dict_name])
            for mod in (
                wave5_scar_of_samatra.WAVE5_DIALOGUE_OVERLAYS,
                wave7_unreliable_narrators.WAVE7_DIALOGUE_OVERLAYS,
                wave8_silent_hull.WAVE8_DIALOGUE_OVERLAYS,
                wave9_wonders_hulls.WAVE9_DIALOGUE_OVERLAYS,
                wave11_mirror_taalo_precursor.WAVE11_DIALOGUE_OVERLAYS,
                wave12_canon_pass.WAVE12_DIALOGUE_OVERLAYS,
                wave15_world_depth.WAVE15_DIALOGUE_OVERLAYS,
            ):
                if dict_name in mod:
                    overrides.update(mod[dict_name])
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
            raw = z.read(rel_path).decode("utf-8")
            parts = re.split(r"(?m)^#\(([^)]+)\)(?:[^\n]*)?$", raw)
            entries: list[tuple[str, str, bool]] = []
            for i in range(1, len(parts), 2):
                tag = parts[i]
                block = parts[i + 1]
                lines = block.splitlines()
                body_lines = [ln for ln in lines if not re.match(r"^\s*[^#\s]+\.ogg\b", ln)]
                is_ovr = tag in overrides
                if is_ovr:
                    body = overrides[tag]
                elif rel_path in strict_bespoke_only:
                    body = "..."
                else:
                    body = "\n".join(body_lines).strip()
                body = wave12_canon_pass.normalize_ship_and_captain_refs(body)
                entries.append((tag, body, is_ovr))
            out[rel_path] = entries
    return out


CANON_RULES: list[tuple[str, str]] = [
    ("HARDCODED_EARTH_YEAR", r"\b(215[0-9]|216[0-9])\b"),
    ("FOUR_YEARS_MISMATCH", r"\bfour years\b"),
    ("OLD_FIVE_ANCHORS", r"\b(Five Harmonic Anchors|Five Anchors|Great Chime|Flare Stabilizer|Three-Crystal|three crystal)\b"),
    ("OLD_MYCON_TRAP", r"\b(spore casing|fungal resonance|Mycon trap)\b"),
    ("OLD_POD_FINALE", r"\b(escape pod|consumed in the blast|bolted to the bomb)\b"),
    ("OLD_PRECURSOR_AGE_MISMATCH", r"\b(200,000|two hundred thousand|(?<!quarter of )a million years)\b"),
    ("OLD_PENITENT_AGE_MISMATCH", r"\b(two centuries|200 years)\b"),
    ("SYREEN_CRUFT", r"\b(make love|spend the night|seduce|silver Starbase jumpsuit)\b"),
    ("FOURTH_WALL_OUTTAKE", r"\b(voice actor|blooper|recording booth|script writer|fourth wall|out-?take|soundstage|Furnace Boogaloo|Strikes Back|1947|headphones at 3 AM|double cheeseburger|moisturizer|summer camp counselor|rolling again)\b"),
    ("UI_MECHANICS_LEAK", r"(MANIFEST\s*[-–>]+|Hit Special in combat|hit Echo \d|Stillness Sphere is shrinking|\(\d[\d,]*\s*RU\)|OUTFIT VANGUARD)"),
    ("HARDCODED_VANGUARD_NAME", r"\bVanguard(\s+Mk\s*II)?\b"),
    ("HARDCODED_CAPTAIN_REYES", r"\b(Captain|Mirror)\s+Reyes\b"),
    ("UN_ERASED_OR_ELEVENTH_TEASE", r"\b(Eleventh (Rainbow )?(World|Beacon)|Un-Erased)\b"),
    ("OLD_ANCHOR_PROOF", r"\b(anchor proof|harmonic anchors?|anchor relic)\b"),
    ("OLD_CHIME_CRYSTALS", r"\b(chime sphere|crystal spindle|resonance helix)\b"),
    ("OLD_FATIGUE_STORM", r"\bfatigue-storm\b"),
    ("OLD_STRANDED_HUMANS", r"\bstranded humans\b"),
    ("OLD_STILLNESS_WARD_VAULT_SEAL", r"\b(stillness ward|vault seal)\b"),
    ("OLD_FARADAY_LAMP_CRUFT", r"skin is crawling"),
]

# Allowed intentional hits (e.g. Spathi joke about blowing up their own escape pod)
ALLOWED_EXCEPTIONS = {
    ("spathi", "do_cultural", "OLD_POD_FINALE"),
    ("commander", "ARE_YOU_SUPPLY_SHIP", "FORTY_THOUSAND_LY"),
    ("melnorme", "HELLO_NOW_DOWN_TO_BUSINESS_1", "FORTY_THOUSAND_LY"),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dump-json", type=Path, default=None, help="Optional JSON dump path")
    ap.add_argument("--faction", type=str, default=None, help="Filter to one faction path substring")
    ap.add_argument("--strict", action="store_true", help="Exit non-zero if any canon lint errors remain")
    args = ap.parse_args()

    merged = load_merged_dialogues()

    if args.dump_json:
        args.dump_json.write_text(json.dumps(merged, indent=2), encoding="utf-8")
        print(f"Dumped {len(merged)} merged factions to {args.dump_json}")

    counts: dict[str, int] = {}
    hits: dict[str, list[tuple[str, str, str]]] = {}
    forty_k_hits: list[tuple[str, str]] = []

    for rel_path, entries in merged.items():
        if args.faction and args.faction not in rel_path:
            continue
        race = rel_path.split("/")[-2]
        for tag, body, is_ovr in entries:
            if race in ("slylandro", "pkunk") and not is_ovr:
                continue
            for rule_name, pat in CANON_RULES:
                if (race, tag, rule_name) in ALLOWED_EXCEPTIONS:
                    continue
                m = re.search(pat, body, re.I)
                if m:
                    counts[rule_name] = counts.get(rule_name, 0) + 1
                    hits.setdefault(rule_name, []).append((race, tag, m.group(0)))
            if re.search(r"\bforty thousand light-years\b", body, re.I):
                forty_k_hits.append((race, tag))

        # Check duplicate insult lines
        insults = [(tag, body) for tag, body, is_ovr in entries if tag.startswith("insult_") and (race not in ("slylandro", "pkunk") or is_ovr)]
        seen_ins: dict[str, str] = {}
        for tag, body in insults:
            if body in seen_ins:
                counts["DUP_INSULT"] = counts.get("DUP_INSULT", 0) + 1
                hits.setdefault("DUP_INSULT", []).append((race, tag, f"dup of {seen_ins[body]}"))
            else:
                seen_ins[body] = tag

    # Also lint merged world cutscenes, epilogues, planetary discovery logs, and gamestrings.txt
    if not args.faction:
        from story import world, wave8_silent_hull, wave11_mirror_taalo_precursor
        extra_docs: list[tuple[str, str, str]] = []
        for idx, txt in enumerate(world.INTRO_TFI_REPLACEMENTS):
            extra_docs.append(("cutscene", f"intro:{idx}", txt))
        for il in world.STORY_INTERLUDES:
            for p_i, p in enumerate(il["panels"]):
                for b_i, (txt, _) in enumerate(p["beats"]):
                    extra_docs.append(("cutscene", f"{il['slug']}:{p_i}:{b_i}", txt))
        for idx, txt in enumerate(world.FINAL_TFI_REPLACEMENTS):
            extra_docs.append(("cutscene", f"final:{idx}", txt))
        for ep in list(wave8_silent_hull.FACTION_EPILOGUES) + [wave11_mirror_taalo_precursor.PRECURSOR_ACCORD_EPILOGUE]:
            for p_i, p in enumerate(ep["panels"]):
                for b_i, (txt, _) in enumerate(p["beats"]):
                    extra_docs.append(("epilogue", f"{ep['slug']}:{p_i}:{b_i}", txt))
        for fname, texts in world.GAMEOVER_TFI_OVERRIDES.items():
            for idx, txt in enumerate(texts):
                extra_docs.append(("gameover", f"{Path(fname).stem}:{idx}", txt))
        for fname, texts in world.LANDER_TEXT_OVERRIDES.items():
            for idx, txt in enumerate(texts):
                extra_docs.append(("lander", f"{Path(fname).stem}:{idx}", txt))
        for g_idx, g_val in world.GAMESTRINGS_INDEX_OVERRIDES.items():
            extra_docs.append(("gamestring", f"gs:{g_idx}", g_val))
        from story import world_depth_data
        for fac, open_txt in world_depth_data.FACTION_GOSSIP_OPENERS.items():
            extra_docs.append(("gossip_open", fac, open_txt))
        for rid, fac, rtxt in world_depth_data.REACTIVE_GREETINGS:
            extra_docs.append(("react", f"{fac}:{rid:02d}", rtxt))
        for fac, tidx, _, _, _, open_lbl, known_lbl, body in world_depth_data.FACTION_GOSSIP:
            extra_docs.append(("gossip", f"{fac}:{tidx}", open_lbl + " " + known_lbl + " " + body))
        for rid, title, _, _, rtxt, ptxt in world_depth_data.KRELL_RUMORS:
            extra_docs.append(("rumor", f"krell:{rid}", title + " " + rtxt + " " + ptxt))
        for sid, _, _, _, sname, _, _, _, title, rtxt, _ in world_depth_data.FRONTIER_SITES:
            extra_docs.append(("poi", f"site{sid}:{sname}", title + " " + rtxt))
        for bname, desc, bio in world_depth_data.BIOME_SURVEYS:
            extra_docs.append(("biome", bname, desc + " " + bio))
        for src, tag, body in extra_docs:
            for rule_name, pat in CANON_RULES:
                if src == "lander" and tag.startswith("destroyedbase") and rule_name == "OLD_POD_FINALE":
                    continue
                m = re.search(pat, body, re.I)
                if m:
                    counts[rule_name] = counts.get(rule_name, 0) + 1
                    hits.setdefault(rule_name, []).append((src, tag, m.group(0)))

        # Also lint web shell HTML pages for hardcoded player/ship name leaks
        web_rules = [
            ("HARDCODED_CAPTAIN_REYES", r"\b(Captain|Mirror)\s+Reyes\b"),
            ("HARDCODED_THE_VANGUARD", r"\bthe\s+Vanguard(\s+Mk\s*II)?\b"),
        ]
        for web_rel in ("public/index.html", "public/watch.html"):
            wpath = ROOT / web_rel
            if wpath.exists():
                wtxt = wpath.read_text(encoding="utf-8")
                for rule_name, pat in web_rules:
                    m = re.search(pat, wtxt, re.I)
                    if m:
                        counts[rule_name] = counts.get(rule_name, 0) + 1
                        hits.setdefault(rule_name, []).append(("web", web_rel, m.group(0)))

    if len(forty_k_hits) > 3:
        counts["FORTY_THOUSAND_LY_SPAM"] = len(forty_k_hits)
        hits["FORTY_THOUSAND_LY_SPAM"] = [(r, t, "40k ly") for r, t in forty_k_hits]

    # World Bible (docs/WORLD.md) Relationship Matrix cross-faction gossip coverage check
    if not args.faction:
        FACTION_PATTERNS: dict[str, str] = {
            "arilou": r"\b(Arilou|Laleel|Lantern)\b",
            "melnorme": r"\b(Melnorme|Krell|Directorate)\b",
            "spathi": r"\b(Spathi|Clench|Quiet Rim)\b",
            "druuge": r"\b(Korrak|Krag|Syndicate)\b",
            "utwig": r"\b(Veshari|Sola|Bell-Spire|Bellwright)\b",
            "supox": r"\b(Mycelid|Moss|Cunning|Spore-Heart)\b",
            "umgah": r"\b(Static Cult|Lullaby|Null-Nine)\b",
            "chmmr": r"\b(Lattice|Architects|Septem)\b",
            "syreen": r"\b(Androsynth|Vance)\b",
            "urquan": r"\b(Penitent|Ur-Quan|Kael)\b",
            "kohrah": r"\b(Stillness|Void-Shard|Hush)\b",
            "orz": r"\b(Orz|camper|Below)\b",
            "slylandro": r"\b(Taalo|Korrath)\b",
            "pkunk": r"\b(Vael-Orr|Precursor)\b",
            "frontier": r"\b(Concord of Five Lamps|First Hush|Hollowed|Kesh|Tally|Undertow Court)\b",
        }
        matrix_required_min = {
            "arilou": 4, "melnorme": 4, "spathi": 4, "druuge": 4, "utwig": 4,
            "supox": 4, "umgah": 4, "chmmr": 4, "syreen": 4, "urquan": 4,
            "kohrah": 5, "orz": 3, "slylandro": 3, "pkunk": 3, "probe": 3,
        }
        matrix_summary = []
        for rel_path, entries in sorted(merged.items()):
            race = rel_path.split("/")[-2]
            if race not in matrix_required_min:
                continue
            blob = "\n".join(b for _, b, is_ovr in entries if race not in ("slylandro", "pkunk") or is_ovr)
            mentions = []
            for other, pat in FACTION_PATTERNS.items():
                if other == race:
                    continue
                if re.search(pat, blob, re.I):
                    mentions.append(other)
            wcount = len(blob.split())
            matrix_summary.append((race, wcount, len(mentions)))
            req = matrix_required_min[race]
            if len(mentions) < req:
                counts["WORLD_MATRIX_ISLAND"] = counts.get("WORLD_MATRIX_ISLAND", 0) + 1
                hits.setdefault("WORLD_MATRIX_ISLAND", []).append((race, "matrix", f"{len(mentions)}/{req}"))

        print("=== PALE DRIFT v0.27 WORLD BIBLE & CANON AUDIT ===")
        print("  Faction depth (words / cross-faction links): " + ", ".join(
            f"{r}:{w}w/{m}x" for r, w, m in matrix_summary
        ))
    else:
        print("=== PALE DRIFT v0.27 MERGED-DIALOGUE & WORLD CANON AUDIT ===")

    print(f"  'forty thousand light-years' dialogue mentions: {len(forty_k_hits)} (budget <= 3): {forty_k_hits}")
    total = 0
    for rule_name in sorted(counts):
        c = counts[rule_name]
        total += c
        sample = ", ".join(f"{r}:{t}({v})" for r, t, v in hits[rule_name][:6])
        more = f" (+{c - 6} more)" if c > 6 else ""
        print(f"  [{c:3d}] {rule_name}: {sample}{more}")
    print(f"Total flagged items: {total}")

    if args.strict and total > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()

