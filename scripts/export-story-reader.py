#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Export compiled Beyond the Pale Door story assets (all 17 comm trees,
all 33 planetary discovery logs, all 6 cutscenes, and Seed 215908 Warp Guide)
to public/story-reader-data.json for the in-web Story & Comm Reader.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ADDON_DIR = ROOT / "addon-src" / "pale-door"
OUT_JSON = ROOT / "public" / "story-reader-data.json"

TAG_RE = re.compile(r"^#\(([^)]*)\)([^\n]*)\n(.*?)(?=^#\(|\Z)", re.M | re.S)
TFI_RE = re.compile(r"^TFI (.*?)(?=^#\(|^WAIT |^TFO|\Z)", re.M | re.S)


def _load_seed_plot_maps():
    star_map = {}
    point_map = {}
    const_map = {}
    try:
        gh_path = ROOT / "engine" / "src" / "uqm" / "gendef.h"
        sc_path = ROOT / "engine" / "src" / "uqm" / "starmap.c"
        at_path = ROOT / "public" / "atlas-data.json"
        if gh_path.exists() and sc_path.exists() and at_path.exists():
            gh = gh_path.read_text(encoding="utf-8", errors="replace")
            m = re.search(r"SOL_DEFINED.*?NUM_PLOTS", gh, re.S)
            if m:
                enums = {}
                val = 1
                for line in m.group(0).splitlines():
                    line = re.sub(r"//.*", "", line).strip().rstrip(",")
                    if not line or line.startswith("/*") or line.startswith("*"):
                        continue
                    if "=" in line:
                        k, v = [x.strip() for x in line.split("=", 1)]
                        if v.isdigit():
                            val = int(v)
                        enums[k] = val
                    elif re.match(r"^[A-Z0-9_]+$", line):
                        enums[line] = val
                    else:
                        continue
                    val += 1
                atlas = json.loads(at_path.read_text(encoding="utf-8"))
                by_plot = {s["plot"]: s for s in atlas["stars"] if s.get("plot", 0) > 0}
                sc = sc_path.read_text(encoding="utf-8", errors="replace")
                for m2 in re.finditer(r'\{"([^"]+)",\s*([A-Z0-9_]+)\}', sc):
                    pname, ename = m2.group(1), m2.group(2)
                    pid = enums.get(ename, -1)
                    if pid in by_plot:
                        s = by_plot[pid]
                        sname = s["name"]
                        star_map[pname] = sname
                        const_map[pname] = sname.split()[-1]
                        point_map[pname] = f"{s['x'] / 10.0:05.1f}, {s['y'] / 10.0:05.1f}"
    except Exception:
        pass
    return star_map, const_map, point_map


SEED_STAR_MAP, SEED_CONST_MAP, SEED_POINT_MAP = _load_seed_plot_maps()


def prettify_lua(text: str) -> str:
    """Turn UQM <% ... %> Lua calls into accurate Seed 215908 preview text for the web reader."""
    def repl(m):
        expr = m.group(1).strip()
        if "getCaptainName" in expr:
            return "Captain"
        if "getShipName" in expr:
            return "Vindicator"
        if "NEW_ALLIANCE_NAME" in expr:
            return "Lantern Accord"
        qs = re.findall(r'"([^"]+)"', expr)
        if "swapIfSeeded" in expr and len(qs) >= 2:
            return qs[1]
        if "getPoint" in expr and len(qs) >= 2 and qs[1] in SEED_POINT_MAP:
            return SEED_POINT_MAP[qs[1]]
        if "getConstellation" in expr and len(qs) >= 2 and qs[1] in SEED_CONST_MAP:
            return SEED_CONST_MAP[qs[1]]
        if "getStarName" in expr and len(qs) >= 2 and qs[1] in SEED_STAR_MAP:
            return SEED_STAR_MAP[qs[1]]
        if qs:
            return qs[0]
        return "Dynamic"
    return re.sub(r"<%(.*?)%>", repl, text, flags=re.S).strip()


FACTION_META = [
    ("commander",  "Caretaker Laleel (Opening)",  "/img/laleel.jpg",          "Act I", "Lantern (503.9 : 37.3)",              "Opening Lantern briefing, cracked Precursor bays & Drift coalition naming",
     ["ARE_YOU_SUPPLY_SHIP", "HAPPENED_TO_EARTH", "URQUAN_LEFT", "THIS_MAY_SEEM_SILLY"]),
    ("starbase",   "The Lantern Waystation Hub",  "/img/lantern-station.jpg", "Act I", "Lantern (503.9 : 37.3)",              "100% bespoke station operations, artifact analysis & Drift briefings",
     ["STARBASE_IS_READY", "ABOUT_ALIENS", "MUST_DEFEAT", "ABOUT_ARILOU", "ABOUT_DESTRUCT"]),
    ("spathi",     "Scout Clench (Quiet Rim)",    "/img/clench.jpg",          "Pale Drift", "Quiet Rim (Lantern VI)",          "Nervous Spathi Retreat lookout in his classic Spathi Eluder",
     ["SORRY_ABOUT_THAT", "I_FWIFFO", "WHEN_URQUAN_ARRIVED", "ENEMY_IS", "WILL_JOIN"]),
    ("melnorme",   "Trader Krell (Bridge-Ship)",  "/img/krell.jpg",           "Pale Drift", "Alpha Braidstar (486.1 : 26.2)",  "Deep-Rim Melnorme Directorate trade, 13 tech tiers, rumors & Drift dossiers",
     ["HELLO_NOW_DOWN_TO_BUSINESS_1", "OK_BUY_HISTORY_5", "OK_BUY_HISTORY_6", "OK_BUY_HISTORY_7", "OK_BUY_HISTORY_8", "OK_BUY_ALIEN_RACE_13"]),
    ("arilou",     "The Arilou Watchers",         "/img/arilou.jpg",          "Pale Drift", "Falayalaralfali (QS 613.4 : 590.0)",  "100% bespoke Arilou Schism, First Hush & Under-Space lore",
     ["INIT_HELLO", "ABOUT_PORTAL", "IDF_PARASITES", "BAD_NEWS_ABOUT_TPET", "GIVE_PORTAL"]),
    ("orz",        "The Orz",                     "/img/orz.jpg",             "Pale Drift", "Alpha Ephemeris (200.4 : 044.1)",     "100% bespoke *double camper* encounters, Below lore & Orz Phase Key",
     ["INIT_HELLO", "HERE_BECAUSE", "ABOUT_US_3", "GENERAL_INFO_ALLY_2", "OK_TALK_ALLIANCE"]),
    ("syreen",     "Chief Vance (Echoes)",        "/img/androsynth.jpg",      "Pale Drift", "Threshold Key (74.2 : 226.8)",        "Androsynth First-Hush investigation, Fatigue Black Boxes & Abyssal Siphon",
     ["HELLO_BEFORE_AMBUSH_1", "WHAT_ABOUT_DEEP_CHILDREN", "HORRIBLE_TRUTH", "MORE_COMFORTABLE", "THEN_LET_ME_TEACH"]),
    ("supox",      "The Mycelid Chorus",          "/img/mycelid.jpg",         "Pale Drift", "Cunning (570.8 : 460.4)",             "100% bespoke rhyming memory-forest, Frost-Veil liberation & Requiems",
     ["NEUTRAL_HOMEWORLD_HELLO_1", "WE_ARE_SUPOX", "OUR_SHIP", "YEAH_SORRY", "HAVE_4_SHIPS"]),
    ("druuge",     "The Korrak Syndicate",        "/img/korrak.jpg",          "Pale Drift", "Beta Smiling Reef (364.1 : 251.2)",   "100% bespoke roaring scrap-lords, Section 4 audit & clean 2,500 RU Matrix trade",
     ["INITIAL_TRADE_WORLD_HELLO", "TRADE_FOR_SPHERE", "GENERAL_INFO_IN_SPACE_1", "GEN_INFO_AT_TRADE_WORLD_4"]),
    ("utwig",      "The Veshari Bell-Makers",     "/img/veshari.jpg",         "Pale Drift", "Eta Longreach (620.8 : 422.9)",       "100% bespoke Veshari Tuning Matrix, Grieving Elders & Harmonic Core",
     ["NEUTRAL_HOMEWORLD_HELLO_1", "ABOUT_US_1", "GLORIOUS_ULTRON", "HAPPY_DAYS", "OK_ATTACK_KOHRAH", "SAMATRA"]),
    ("chmmr",      "The Lattice Architects",      "/img/architect.jpg",       "Pale Drift", "Delta Lattice (725.0 : 458.3)",       "100% bespoke Precursor forge, Twin Rainbow Beacons & non-destructive Core Fusion",
     ["HYBRID_PROCESS", "WE_ARE_FREE", "SCARY_BUT_USEFUL", "WE_WILL_IMPROVE_BOMB", "ABOUT_SAMATRA"]),
    ("urquan",     "The Iron Penitents",         "/img/penitent.jpg",        "Pale Drift", "Eta Ephemeris (174.0 : 042.3)",       "20,000-year Path of the Anchor cordon, Taalo absolution & Mirror Parley",
     ["INIT_HELLO", "INIT_URQUAN_WAKE_UP", "URQUAN_STORY", "HAPPENS_NOW", "ABOUT_US"]),
    ("kohrah",     "The Stillness (Below)",       "/img/stillness.jpg",       "Below",  "Alpha Plumbline (142.5 : 540.4)",     "Calm Voice of Below, Void-Shards & 3/6/9-star transmissions",
     ["HELLO_AND_DIE_1", "RESPONSE_TO_KEY_PHRASE", "YOU_DIE", "THEN_DIE", "BONE_PILE", "HELLO_SAMATRA"]),
    ("talkingpet", "True Threshold Heart",        "/img/stillness.jpg",       "Climax", "True Threshold Heart (US 500.0 : 615.0)", "Face-to-face philosophical parley with Below & all 4 earned endings",
     ["HUMAN_PEP_TALK", "CYBORG_PEP_TALK", "HERE_WE_GO", "SAVING_MY_POWER", "STUPID_FOP"]),
    ("umgah",      "Arch-Scrambler Null-Nine",    "/img/static-cultist.jpg",  "Pale Drift", "Beta Shoalstar (879.1 : 354.1)",      "300-year First-Hush White-Noise Lullaby & peaceful Jammer decode",
     ["HWLD_PRE_ZOMBIE_HELLO_1", "UNKNOWN_ZOMBIE_HELLO_1", "WHAT_TPET", "THEN_DIE", "GIVE_LIFEDATA", "TRICK_URQUAN"]),
    ("probe",      "Tally-Keeper 09 (The Tally)", "/img/relay-drone.jpg",     "Pale Drift", "Five-Lamp Lanes & Epsilon Motesong",  "5,000-year Concord of Five Lamps acoustic decibel auditors & census obelisks",
     ["WE_COME_IN_PEACE_7", "NOMINAL_FUNCTION_2", "THIS_IS_PROBE_1", "PEACEFUL_MISSION_1", "HOSTILE"]),
    ("safeones",   "Spathi Refuge Council",       "/img/clench.jpg",          "Pale Drift", "Delta Threshold (620.0 : 593.5)",     "Retreat Flotilla moon bunkers, classic Spathi Eluder scouts & Stillness warning buoys",
     ["YES_GOOD_PASSWORD", "ABOUT_HISTORY", "GENERAL_INFO_1", "HELLO_ALLIES_1", "ABOUT_PRECURSORS"]),
    ("slylandro",  "Stone-Speaker Korrath (Taalo)", "/img/taalo-korrath.jpg", "Pale Drift", "Eta Ephemeris (174.0 : 042.3)",       "Living Taalo Enclave behind the crystal shield -> Taalo Resonance Stone (-2 Echo) & Ur-Quan Reunion",
     ["HELLO_1", "WE_ARE_SLY", "PERSONALITY_CHANGE", "ABOUT_PRECURSORS", "ABOUT_HISTORY"]),
    ("pkunk",      "Archon Vael-Orr (Precursor)", "/img/precursor-vaelorr.jpg", "Under-Space", "Amber Sanctuary (US 500.0 : 540.0)", "The Last Living Precursor -> reveals the 250,000-year secret & unlocks THE PRECURSOR ACCORD",
     ["NEUTRAL_HOMEWORLD_HELLO_1", "ABOUT_HISTORY", "WHY_YOU_HERE", "ABOUT_FUTURE", "GIVE_HELP"]),
]

WARP_GUIDE = [
    {"step": "Arrival",     "name": "The Lantern & Quiet Rim",         "star": "Lantern",              "coords": "503.9 : 37.3",    "qs": "456.0 : 456.0", "wave": "Lantern Core",
     "note": "Dock at The Lantern (Planet I Moon) to sync your clock to AY 51725, hear Caretaker Laleel's briefing, and equip the Arilou Drift Refinery, then visit Quiet Rim (Planet VI) for Scout Clench (Mirror Clue #1)."},
    {"step": "Footprints",  "name": "Crashed Mirror Lander",           "star": "Beta Blueflash",       "coords": "450.0 : 200.0",   "qs": "Mirror Trail",  "wave": "Mirror Mystery",
     "note": "Land on the stripped waystation at Beta Blueflash to find your own future Drift Lander (Mirror Clue #4) pointing toward the Living Taalo at Eta Ephemeris!"},
    {"step": "Relay",       "name": "Dead Relay (Fatigue Black Box 2)", "star": "Gamma Tidepool",      "coords": "500.6 : 501.1",   "qs": "Northern Still", "wave": "Siphon Trail",
     "note": "Recover the dual-feed Fatigue Black Box exposing the post-Sa-Matra Arilou panic alongside Factor Krag's Section 4 Rift Maintenance Accord."},
    {"step": "Foundry",     "name": "Factor Krag (Korrak Furnace)",    "star": "Beta Smiling Reef",    "coords": "364.1 : 251.2",   "qs": "530.0 : 528.0", "wave": "Siphon Trail",
     "note": "Confront Krag (Mirror Clue #2: future repair invoice!) — choose the Peace Path (decode or disable the Beta Shoalstar Jammer) or buy the Veshari Tuning Matrix for 2,500 RU."},
    {"step": "Jammer",      "name": "Arch-Scrambler Null-Nine's Abbey", "star": "Beta Shoalstar",      "coords": "879.1 : 354.1",   "qs": "Peace Path",    "wave": "Siphon Trail",
     "note": "Peacefully decode Null-Nine's jammer carrier to uncover the Static Cult's three-century First-Hush White-Noise Lullaby and recover the Veshari Tuning Matrix intact."},
    {"step": "Bell-Spire",  "name": "Veshari Bell-Spire (Harmonic Core)", "star": "Eta Longreach",     "coords": "620.8 : 422.9",   "qs": "472.0 : 506.0", "wave": "Siphon Trail",
     "note": "Deliver the intact Veshari Tuning Matrix to Cantor Sola (Mirror Clue #3: out-of-phase bell chord) -> immediate Harmonic Core transfer aboard your flagship!"},
    {"step": "Living Taalo", "name": "Stone-Speaker Korrath & Orz Key", "star": "Eta & Alpha Ephemeris", "coords": "174.0:042.3 · 200.4:044.1", "qs": "450.0 : 520.0", "wave": "Taalo & Orz",
     "note": "Orbit Eta Ephemeris I to hail Stone-Speaker Korrath -> Taalo Resonance Stone (-2 Echo, +1,500 RU) & Phase Lens on Moon II-c; ally the Orz at Alpha Ephemeris for the Orz Phase Key!"},
    {"step": "Reunion",     "name": "20,000-Year Taalo-Ur-Quan Reunion", "star": "Epsilon Stingveil",  "coords": "629.1 : 220.8",   "qs": "Optional Peace", "wave": "Iron Penitents",
     "note": "Show the Taalo Resonance Stone to Warden Kael -> ends 20,000 Earth years of penance peacefully, lifts cordon, allies Ur-Quan, awards +3,000 RU & 2 Anchorite escorts!"},
    {"step": "Echo Vault",  "name": "Chief Vance (Abyssal Siphon)",    "star": "Threshold Key",        "coords": "74.2 : 226.8",    "qs": "488.0 : 482.0", "wave": "The Abyss",
     "note": "Bring 2+ conflicting Fatigue Black Boxes + Orz Phase Key, Taalo Stone, or Phase Lens -> forge the ABYSSAL SIPHON in Faraday Chamber Zero!"},
    {"step": "Lattice",     "name": "Twin Beacons -> Lattice Forge",   "star": "Delta Lattice",        "coords": "725.0 : 458.3",   "qs": "476.0 : 468.0", "wave": "Lattice Forge",
     "note": "Orbit ANY 2 Precursor Rainbow Beacon Worlds -> Lattice Architects awaken automatically at Delta Lattice and fuse the Harmonic Core non-destructively into your forward spine!"},
    {"step": "Mirage",      "name": "Mirror Flagship Paradox",         "star": "Alpha Plumbline",      "coords": "142.5 : 540.4",   "qs": "508.0 : 454.0", "wave": "Shadow Mirage",
     "note": "Approach with Echo <= 3, >= 1 Mirror Clue, or the Taalo Stone -> calm parley with your future self, fix the Under-Space bearing (500.0 : 540.0), and recruit your Phase-Silver Mirror Wingman!"},
    {"step": "Precursor",   "name": "Archon Vael-Orr (Last Precursor)", "star": "Amber Sanctuary (US)", "coords": "US 500.0 : 540.0", "qs": "Under-Space",  "wave": "Last Builder",
     "note": "Inside Under-Space: visit Node 7 Amber Sanctuary to meet the Last Living Precursor (+25% fuel, +15 crew, +1,500 RU), shape the Final Stillness Chord, and unlock THE PRECURSOR ACCORD!"},
    {"step": "Finale",      "name": "THE TRUE THRESHOLD HEART",        "star": "Under-Space Core",     "coords": "US 500.0 : 615.0", "qs": "Needs 3/3 Tethers", "wave": "4 Endings",
     "note": "Shatter Abyssal Tethers Alpha, Beta, and Gamma, parley face-to-face with The Voice of the Stillness, and choose Laleel's Seal, Krag's Bleed-Off, Static Lullaby, or THE PRECURSOR ACCORD!"},
]


def parse_dialogue_file(path: Path, bespoke_keys: set):
    raw = path.read_text(encoding="utf-8")
    entries = []
    for m in TAG_RE.finditer(raw):
        tag = m.group(1).strip()
        body = prettify_lua(m.group(3))
        if not tag or not body or body.strip() == "...":
            continue
        # Skip raw numeric/module grammar helper tokens in reader view
        if tag.startswith("ENUMERATE_") or tag.startswith("COORD_") or tag in (
            "SOLD_LIFE_DATA1", "SOLD_LIFE_DATA2", "SOLD_LIFE_DATA3",
            "SOLD_RAINBOW_LOCATIONS1", "SOLD_RAINBOW_LOCATIONS2", "SOLD_RAINBOW_LOCATIONS3",
            "CREDIT_IS0", "CREDIT_IS1", "NEED_MORE_CREDIT0", "NEED_MORE_CREDIT1",
            "THIS_IS_PROBE_41", "THIS_IS_PROBE_42", "END_LIST_WITH_AND", "STRIP_HEAD",
            "RESCUE_TANKS", "RESCUE_HOME", "HYPNO_TAIL",
            "LANDERS", "THRUSTERS", "JETS", "PODS", "BAYS", "DYNAMOS",
            "FURNACES", "GUNS", "BLASTERS", "CANNONS", "TRACKERS", "DEFENSES",
        ):
            continue
        is_player = (tag == tag.lower())
        entries.append({
            "tag": tag,
            "kind": "player" if is_player else "npc",
            "bespoke": tag in bespoke_keys,
            "text": body,
        })
    return entries


def parse_cutscene_slides(path: Path):
    raw = path.read_text(encoding="utf-8")
    slides = []
    for m in TFI_RE.finditer(raw):
        txt = m.group(1).strip()
        if txt:
            slides.append(txt)
    return slides


def build_reader_json():
    sys.path.insert(0, str(ROOT / "scripts"))
    from story import (
        hub_dialogues,
        faction_dialogues,
        wave5_scar_of_samatra,
        wave7_unreliable_narrators,
        wave8_silent_hull,
        wave11_mirror_taalo_precursor,
        wave15_world_depth,
        wave16_echoes,
        wave17_cryptic_voices,
        wave18_v029_polish,
        wave19_v031_story_coherence,
    )

    dict_lookup = {
        "commander":  hub_dialogues.COMMANDER_OVERRIDES,
        "starbase":   hub_dialogues.STARBASE_OVERRIDES,
        "arilou":     hub_dialogues.ARILOU_OVERRIDES,
        "melnorme":   hub_dialogues.MELNORME_OVERRIDES,
        "utwig":      faction_dialogues.UTWIG_OVERRIDES,
        "druuge":     faction_dialogues.DRUUGE_OVERRIDES,
        "supox":      faction_dialogues.SUPOX_OVERRIDES,
        "syreen":     faction_dialogues.SYREEN_OVERRIDES,
        "urquan":     faction_dialogues.URQUAN_OVERRIDES,
        "kohrah":     faction_dialogues.KOHRAH_OVERRIDES,
        "orz":        faction_dialogues.ORZ_OVERRIDES,
        "spathi":     faction_dialogues.SPATHI_OVERRIDES,
        "safeones":   faction_dialogues.SAFEONES_OVERRIDES,
        "chmmr":      faction_dialogues.CHMMR_OVERRIDES,
        "talkingpet": faction_dialogues.TALKINGPET_OVERRIDES,
        "umgah":      faction_dialogues.UMGAH_OVERRIDES,
        "probe":      faction_dialogues.PROBE_OVERRIDES,
        "slylandro":  faction_dialogues.SLYLANDRO_OVERRIDES,
        "pkunk":      faction_dialogues.PKUNK_OVERRIDES,
    }
    overlay_key_map = {
        "commander": "COMMANDER_OVERRIDES",
        "starbase": "STARBASE_OVERRIDES",
        "arilou": "ARILOU_OVERRIDES",
        "melnorme": "MELNORME_OVERRIDES",
        "druuge": "DRUUGE_OVERRIDES",
        "umgah": "UMGAH_OVERRIDES",
        "utwig": "UTWIG_OVERRIDES",
        "supox": "SUPOX_OVERRIDES",
        "syreen": "SYREEN_OVERRIDES",
        "urquan": "URQUAN_OVERRIDES",
        "orz": "ORZ_OVERRIDES",
        "spathi": "SPATHI_OVERRIDES",
        "chmmr": "CHMMR_OVERRIDES",
        "kohrah": "KOHRAH_OVERRIDES",
        "talkingpet": "TALKINGPET_OVERRIDES",
        "probe": "PROBE_OVERRIDES",
        "slylandro": "SLYLANDRO_OVERRIDES",
        "pkunk": "PKUNK_OVERRIDES",
        "safeones": "SAFEONES_OVERRIDES",
    }

    factions = []
    for fid, name, portrait, wave, star, summary, highlights in FACTION_META:
        fpath = ADDON_DIR / "base" / "comm" / fid / f"{fid}.txt"
        if not fpath.exists():
            continue
        bkeys = set(dict_lookup.get(fid, {}).keys())
        ov_key = overlay_key_map.get(fid)
        if ov_key:
            for ov_dict in (
                wave5_scar_of_samatra.WAVE5_DIALOGUE_OVERLAYS,
                wave7_unreliable_narrators.WAVE7_DIALOGUE_OVERLAYS,
                wave8_silent_hull.WAVE8_DIALOGUE_OVERLAYS,
                wave11_mirror_taalo_precursor.WAVE11_DIALOGUE_OVERLAYS,
                wave15_world_depth.WAVE15_DIALOGUE_OVERLAYS,
                wave16_echoes.WAVE16_DIALOGUE_OVERLAYS,
                wave17_cryptic_voices.WAVE17_DIALOGUE_OVERLAYS,
                wave18_v029_polish.WAVE18_DIALOGUE_OVERLAYS,
                wave19_v031_story_coherence.WAVE19_DIALOGUE_OVERLAYS,
            ):
                if ov_key in ov_dict:
                    bkeys |= set(ov_dict[ov_key].keys())
        entries = parse_dialogue_file(fpath, bkeys)
        bespoke_cnt = sum(1 for e in entries if e["bespoke"])
        factions.append({
            "id": fid,
            "name": name,
            "portrait": portrait,
            "wave": wave,
            "star": star,
            "summary": summary,
            "highlights": highlights,
            "bespokeCount": bespoke_cnt,
            "totalCount": len(entries),
            "entries": entries,
        })

    # Export v0.32 Wave 20 C-driven voiced comm roles (24 voiced roles total)
    from story import wave20_v032_living_frontier as w20
    pd20_by_race = {}
    for vr, clip, text in w20.PD20_INTERACTIVE_CLIPS:
        tag = clip.replace(".ogg", "").upper()
        pd20_by_race.setdefault(vr, []).append({
            "tag": tag,
            "kind": "npc",
            "bespoke": True,
            "text": text,
        })
    PD20_FACTION_META = [
        ("zoqfotpik", "Hearth-Elder Mara (The Hollowed)", "/img/race-hollowed.jpg", "Living Frontier", "Theta Lanthorn (201.1 : 304.3) & Dimmed Stars",
         "First-Hush border nomads & descendants of the chiselled Fifth Lamp — recover the Drowned Fifth Lamp from Under-Space!",
         "engine/src/uqm/comm/zoqfot/zoqfotc.c"),
        ("thraddash", "Captain Rask (Kesh Salvage Clans)", "/img/race-kesh.jpg", "Living Frontier", "Epsilon Shifting (487.9 : 720.1) & Raider Sphere",
         "Four-armed outer-rim scavengers trading looted Requiems, 47 welded Tally plaques, Frontier Salvage Pacts & Torch-Cutter escorts",
         "engine/src/uqm/comm/thradd/thraddc.c"),
        ("ilwrath",   "Exile Master Vex (Bellwrights' Exiles)", "/img/race-exiles.jpg", "Living Frontier", "Epsilon Silverwing (025.0 : 458.3)",
         "Cantor Sola's banished mentor tending the black Dampening Clapper — unlocks the Two-Bells Standing Wave (-1 Echo)",
         "engine/src/uqm/comm/ilwrath/ilwrathc.c"),
        ("yehat",     "Magistrate Vero (The Undertow Court)", "/img/race-undertow.jpg", "Under-Space", "Undertow Toll-Court (US 368.0 : 492.0)",
         "Dimensional easement tribunal holding the notarized Subpoenaed Watch-Ledger on Caretaker Laleel's Order 44-Null",
         "engine/src/uqm/comm/yehat/yehatc.c"),
        ("shofixti",  "The Mirror Captain (Bridge Link)", "/img/race-mirror-bridge.jpg", "Mirror Link", "Mirror Link Device · Amber Graveyard (US 384.0 : 576.0)",
         "Phase-silver future version of you — hailable anytime via Mirror Link, at The Amber Graveyard, and before the True Heart",
         "engine/src/uqm/comm/shofixt/shofixt.c"),
    ]
    resp_re = re.compile(r'static\s+char\s+([A-Za-z0-9_]+)\s*\[\]\s*=\s*"((?:[^"\\]|\\.)*)"')
    for fid, name, portrait, wave, star, summary, c_rel in PD20_FACTION_META:
        entries = list(pd20_by_race.get(fid, []))
        c_path = ROOT / c_rel
        if c_path.exists():
            seen_p = set()
            for m in resp_re.finditer(c_path.read_text(encoding="utf-8")):
                ptag = f"prompt_{m.group(1).lower()}"
                ptxt = m.group(2).replace('\\"', '"').strip()
                if ptxt and ptxt not in seen_p:
                    seen_p.add(ptxt)
                    entries.append({"tag": ptag, "kind": "player", "bespoke": True, "text": ptxt})
        hi = [e["tag"] for e in entries if e["kind"] == "npc"][:5]
        factions.append({
            "id": fid,
            "name": name,
            "portrait": portrait,
            "wave": wave,
            "star": star,
            "summary": summary,
            "highlights": hi,
            "bespokeCount": len(entries),
            "totalCount": len(entries),
            "entries": entries,
        })

    landers = []
    for cat in ("energy", "bio"):
        cdir = ADDON_DIR / "base" / "lander" / cat
        if not cdir.exists():
            continue
        for lpath in sorted(cdir.glob("*.txt")):
            raw = lpath.read_text(encoding="utf-8")
            logs = [m.group(3).strip() for m in TAG_RE.finditer(raw) if m.group(3).strip()]
            first_line = lpath.stem
            if logs:
                for ln in logs[0].splitlines():
                    cleaned = ln.strip("-! ")
                    if cleaned and cleaned not in ("REPORT FROM SURFACE", "MAYDAY FROM SURFACE", "END OF REPORT", "END OF TRANSMISSION"):
                        first_line = cleaned
                        break
            landers.append({
                "id": lpath.stem,
                "file": f"base/lander/{cat}/{lpath.name}",
                "category": cat.title(),
                "title": first_line[:64],
                "logs": logs,
            })

    cutscene_specs = [
        ("intro",            "Opening — The Pale Door & the Crateris Rift (~76s)",   "base/cutscene/intro/intro.txt",              "Opening",        "/img/cutscene-intro-samatra.jpg"),
        ("interlude1",       "First Jump — Caretaker Laleel's Telepathic Whisper",   "base/cutscene/interludes/interlude1.txt",    "Departure",      "/img/cutscene-stillness.jpg"),
        ("interlude2",       "The Siphon Dispute — Krag's Pressure & Cult Static",   "base/cutscene/interludes/interlude2.txt",    "Siphon Trail",   "/img/cutscene-anchors.jpg"),
        ("interlude3",       "The Amber Graveyard — Below QuasiSpace",               "base/cutscene/interludes/interlude3.txt",    "Deep Reveal",    "/img/cutscene-intro-realms.jpg"),
        ("interlude4",       "Alpha Plumbline — Your Mirror Flagship",               "base/cutscene/interludes/interlude4.txt",    "Late Twist",     "/img/cutscene-threshold.jpg"),
        ("interlude5",       "Descent into Under-Space — Toward the True Heart",     "base/cutscene/interludes/interlude5.txt",    "Finale Intro",   "/img/cutscene-underspace.jpg"),
        ("ending_laleel",    "Ending — Laleel's Seal (Safe, Trapped)",               "base/cutscene/ending/ending_laleel.txt",     "Ending A",       "/img/ending-laleel.jpg"),
        ("ending_krag",      "Ending — Krag's Bleed-Off (Open Trade Bridge)",        "base/cutscene/ending/ending_krag.txt",       "Ending B",       "/img/ending-krag.jpg"),
        ("ending_static",    "Ending — Static Cult's Lullaby (Quiet Truce)",         "base/cutscene/ending/ending_static.txt",     "Ending C",       "/img/ending-static.jpg"),
        ("ending_precursor", "Secret Ending — The Precursor Accord (Two Realms Healed)", "base/cutscene/ending/ending_precursor.txt", "Ending D (Secret)", "/img/ending-precursor.jpg"),
        ("final",            "Victory — Default Chronicle Slide Show",               "base/cutscene/ending/final.txt",             "Chronicle",      "/img/cutscene-ending.jpg"),
        ("deathmarch",       "Game Over — The Pale Silence",                         "base/cutscene/gameover/deathmarch.txt",      "Game Over",      "/img/cutscene-deathmarch.jpg"),
        ("defeated",         "Game Over — Flagship Lost",                            "base/cutscene/gameover/defeated.txt",        "Game Over",      "/img/cutscene-defeated.jpg"),
        ("suicide",          "Game Over — Unanchored Core",                          "base/cutscene/gameover/suicide.txt",         "Game Over",      "/img/cutscene-suicide.jpg"),
        ("surrendered",      "Game Over — Cordon Quarantine",                        "base/cutscene/gameover/surrendered.txt",     "Game Over",      "/img/cutscene-surrendered.jpg"),
    ]
    cutscenes = []
    for cid, title, rel, wave, img in cutscene_specs:
        cpath = ADDON_DIR / rel
        if cpath.exists():
            cutscenes.append({
                "id": cid,
                "title": title,
                "file": rel,
                "wave": wave,
                "image": img,
                "slides": parse_cutscene_slides(cpath),
            })

    # Export v0.27 World Depth: 5 Lore Trails (20 logs), 36 Frontier POIs, 14-Faction Gossip, 21 Reacts, 12 Krell Rumors, 14 Biomes
    from story import world_depth_data as wd

    TRAIL_NAMES = {
        1: "Concord of Five Lamps",
        2: "Precursor Surveyor's Diary",
        3: "Penitent Deserter",
        4: "Hollowed Child's Letters",
        5: "Watchman's Notes",
    }
    FAC_LABELS = {
        "arilou": "The Arilou Watchers & Laleel",
        "melnorme": "Trader Krell (Melnorme Directorate)",
        "spathi": "Scout Clench & Spathi Refuge",
        "druuge": "Factor Krag (Korrak Syndicate)",
        "utwig": "Cantor Sola (Veshari Bell-Spire)",
        "supox": "Root-Speaker Moss (Mycelid Chorus)",
        "umgah": "Null-Nine (The Static Cult)",
        "chmmr": "The Lattice Architects",
        "syreen": "Chief Researcher Vance (Androsynth)",
        "urquan": "Warden Kael (Iron Penitents)",
        "kohrah": "The Stillness (Below)",
        "orz": "Orz (Alpha Ephemeris)",
        "slylandro": "Stone-Speaker Korrath (Living Taalo)",
        "pkunk": "Archon Vael-Orr (Last Precursor)",
    }

    lore_trails = []
    frontier_pois = []
    for sid, ux10, uy10, pidx, sname, kind, trail_id, step_num, title, report, ru in wd.FRONTIER_SITES:
        rec = {
            "id": sid,
            "star": sname,
            "coords": f"{ux10 / 10.0:.1f} : {uy10 / 10.0:.1f}",
            "planet": pidx + 1,
            "kind": "Lore Trail" if kind == 1 else "Frontier POI",
            "trailId": trail_id,
            "trailName": TRAIL_NAMES.get(trail_id, ""),
            "step": step_num,
            "title": title,
            "report": report,
            "rewardRu": ru,
        }
        if kind == 1:
            lore_trails.append(rec)
        else:
            frontier_pois.append(rec)
    lore_trails.sort(key=lambda r: (r["trailId"], r["step"]))

    gossip_by_fac = {}
    for fac_slug, opener in wd.FACTION_GOSSIP_OPENERS.items():
        gossip_by_fac[fac_slug] = {
            "id": fac_slug,
            "name": FAC_LABELS.get(fac_slug, fac_slug.title()),
            "opener": opener,
            "topics": [],
            "reacts": [],
        }
    for fac_slug, tidx, _, _, _, open_lbl, known_lbl, reply in wd.FACTION_GOSSIP:
        grp = gossip_by_fac.setdefault(fac_slug, {
            "id": fac_slug,
            "name": FAC_LABELS.get(fac_slug, fac_slug.title()),
            "opener": "",
            "topics": [],
            "reacts": [],
        })
        grp["topics"].append({
            "index": tidx,
            "prompt": known_lbl or open_lbl,
            "earlyPrompt": open_lbl,
            "reply": reply,
        })
    for rid, fac_slug, rtxt in wd.REACTIVE_GREETINGS:
        grp = gossip_by_fac.setdefault(fac_slug, {
            "id": fac_slug,
            "name": FAC_LABELS.get(fac_slug, fac_slug.title()),
            "opener": "",
            "topics": [],
            "reacts": [],
        })
        grp["reacts"].append({"id": rid, "text": rtxt})
    faction_gossip = list(gossip_by_fac.values())

    krell_rumors = [
        {
            "id": rid,
            "title": title,
            "linkedSiteId": linked_site,
            "verifiedLead": linked_site >= 0,
            "rumor": rtxt,
            "payoff": ptxt or "",
        }
        for rid, title, linked_site, _, rtxt, ptxt in wd.KRELL_RUMORS
    ]

    biome_surveys = [
        {"name": bname, "description": desc, "xenofauna": bio}
        for bname, desc, bio in wd.BIOME_SURVEYS
    ]

    payload = {
        "generatedFrom": "addon-src/pale-door",
        "factions": factions,
        "landers": landers,
        "cutscenes": cutscenes,
        "warpGuide": WARP_GUIDE,
        "loreTrails": lore_trails,
        "frontierPois": frontier_pois,
        "factionGossip": faction_gossip,
        "krellRumors": krell_rumors,
        "biomeSurveys": biome_surveys,
    }
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    size_kb = OUT_JSON.stat().st_size / 1024.0
    print(
        f"  [OK] Exported {OUT_JSON.relative_to(ROOT)} "
        f"({len(factions)} factions, {len(landers)} lander logs, {len(cutscenes)} cutscenes, "
        f"{len(lore_trails)} lore trail logs, {len(frontier_pois)} frontier POIs, "
        f"{len(faction_gossip)} gossip factions, {len(krell_rumors)} Krell rumors, {len(biome_surveys)} biomes, {size_kb:.1f} KB)"
    )


if __name__ == "__main__":
    build_reader_json()
