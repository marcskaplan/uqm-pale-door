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


def prettify_lua(text: str) -> str:
    """Turn UQM <% ... %> Lua calls into human-readable preview text for the web reader."""
    def repl(m):
        expr = m.group(1).strip()
        if "getCaptainName" in expr:
            return "Captain"
        if "getShipName" in expr:
            return "Vindicator"
        if "NEW_ALLIANCE_NAME" in expr:
            return "Lantern Accord"
        # Extract first quoted arg if present (e.g. comm.getStarName("Alpha Pavonis", ...))
        q = re.search(r'"([^"]+)"', expr)
        if q:
            return q.group(1)
        return "Dynamic"
    return re.sub(r"<%(.*?)%>", repl, text, flags=re.S).strip()


FACTION_META = [
    ("commander",  "Caretaker Laleel (Opening)",  "/img/laleel.jpg",          "Wave 1", "Lantern (503.9 : 37.3)",              "Opening Lantern briefing & Drift coalition naming",
     ["ARE_YOU_SUPPLY_SHIP", "HAPPENED_TO_EARTH", "URQUAN_LEFT", "THIS_MAY_SEEM_SILLY"]),
    ("starbase",   "The Lantern Waystation Hub",  "/img/lantern-station.jpg", "Wave 3", "Lantern (503.9 : 37.3)",              "100% bespoke station operations, artifact analysis & Drift briefings",
     ["STARBASE_IS_READY", "ABOUT_ALIENS", "MUST_DEFEAT", "ABOUT_ARILOU", "ABOUT_DESTRUCT"]),
    ("spathi",     "Scout Clench (Quiet Rim)",    "/img/clench.jpg",          "Pale Drift", "Quiet Rim (Lantern VI)",          "Nervous Spathi Retreat lookout in his classic Spathi Eluder",
     ["SORRY_ABOUT_THAT", "I_FWIFFO", "WHEN_URQUAN_ARRIVED", "ENEMY_IS", "WILL_JOIN"]),
    ("melnorme",   "Trader Krell (Bridge-Ship)",  "/img/krell.jpg",           "Pale Drift", "Alpha Braidstar (486.1 : 26.2)",  "Deep-Rim Melnorme Directorate trade, 13 tech tiers & Drift dossiers",
     ["HELLO_NOW_DOWN_TO_BUSINESS_1", "OK_BUY_HISTORY_5", "OK_BUY_HISTORY_6", "OK_BUY_HISTORY_7", "OK_BUY_HISTORY_8", "OK_BUY_ALIEN_RACE_10"]),
    ("arilou",     "The Arilou Watchers",         "/img/arilou.jpg",          "Pale Drift", "Falayalaralfali (QS 613.4 : 590.0)",  "100% bespoke Arilou Schism, Earth static-tuning & Echo Translator lore",
     ["INIT_HELLO", "ABOUT_PORTAL", "IDF_PARASITES", "BAD_NEWS_ABOUT_TPET", "GIVE_PORTAL"]),
    ("orz",        "Orz Unmasked",                "/img/orz.jpg",             "Pale Drift", "Alpha Ephemeris (200.4 : 44.1)",      "100% bespoke Smiling Reef *parties*, Below lore & Stillness Ward clue",
     ["INIT_HELLO", "HERE_BECAUSE", "ABOUT_US_3", "GENERAL_INFO_ALLY_2", "KNOW_TOO_MUCH"]),
    ("syreen",     "Archivist Vance (Echoes)",    "/img/androsynth.jpg",      "Pale Drift", "Threshold Key (74.2 : 226.8)",        "Androsynth exile, Stabilizer Vault & Faraday Chamber Zero",
     ["HELLO_BEFORE_AMBUSH_1", "ABOUT_WAR", "MORE_COMFORTABLE", "SOMETHING_LIKE_THIS", "LIGHTS_OFF_BECAUSE", "SEX_GOODBYE"]),
    ("supox",      "The Mycelid Chorus",          "/img/mycelid.jpg",         "Pale Drift", "Cunning (570.8 : 460.4)",             "100% bespoke fungal memory-forest & Cracked Great Chime",
     ["NEUTRAL_HOMEWORLD_HELLO_1", "BROKE_ULTRON", "TAKE_ULTRON", "ANCIENT_RHYME", "GOOD_GIVE_TO_UTWIG", "SAMATRA"]),
    ("druuge",     "The Korrak Syndicate",        "/img/korrak.jpg",          "Pale Drift", "Beta Smiling Reef (364.1 : 251.2)",   "100% bespoke roaring scrap-lords & clean 2,500 RU Chime Sphere trade",
     ["INITIAL_TRADE_WORLD_HELLO", "TRADE_FOR_SPHERE", "WE_SELL_FOR_CREW", "GENERAL_INFO_IN_SPACE_1", "GEN_INFO_AT_TRADE_WORLD_4"]),
    ("utwig",      "The Veshari Bell-Makers",     "/img/veshari.jpg",         "Pale Drift", "Eta Longreach (620.8 : 422.9)",       "100% bespoke Crystal Great Chime, Resonance Masks & Harmonic Core",
     ["NEUTRAL_HOMEWORLD_HELLO_1", "ABOUT_US_1", "GLORIOUS_ULTRON", "HAPPY_DAYS", "OK_ATTACK_KOHRAH", "SAMATRA"]),
    ("chmmr",      "The Lattice Architects",      "/img/architect.jpg",       "Pale Drift", "Delta Lattice (725.0 : 458.3)",       "100% bespoke Precursor forge, Echo Translator counsel & final Fusion",
     ["HYBRID_PROCESS", "WE_ARE_FREE", "SCARY_BUT_USEFUL", "WE_WILL_IMPROVE_BOMB", "TAKE_2_WEEKS"]),
    ("urquan",     "The Iron Penitents",         "/img/penitent.jpg",        "Pale Drift", "Epsilon Stingveil (629.1 : 220.8)",   "Third Doctrine (Path of the Anchor) & tragic collapse",
     ["INIT_HELLO", "INIT_URQUAN_WAKE_UP", "URQUAN_STORY", "FLEE_BECAUSE", "ABOUT_US"]),
    ("kohrah",     "The Stillness (Below)",       "/img/stillness.jpg",       "Wave 1", "Alpha Plumbline (142.5 : 540.4)",     "Mirror Archive, Excruciator revelation & Threshold climax",
     ["HELLO_AND_DIE_1", "RESPONSE_TO_KEY_PHRASE", "YOU_DIE", "THEN_DIE", "BONE_PILE", "HELLO_SAMATRA"]),
    ("talkingpet", "Echo Translator",             "/img/echo-translator.jpg", "Wave 2", "Static Cult Tower / Cargo Bay 3",     "Awakened Precursor-era psychic relic & Threshold key",
     ["JUST_TALKING_PET", "LETS_MAKE_A_DEAL", "POOR_DNYARRI", "GENERAL_INFO_ONBOARD_5", "HUMAN_PEP_TALK"]),
    ("umgah",      "The Static Cultists",         "/img/static-cultist.jpg",  "Pale Drift", "Static Cult Tower (Beta Shoalstar)", "Antenna-crowned signal monks broadcasting a century-old lullaby",
     ["HWLD_PRE_ZOMBIE_HELLO_1", "UNKNOWN_ZOMBIE_HELLO_1", "GIVE_LIFEDATA", "TRICK_URQUAN", "FUNNY_IDEA"]),
    ("probe",      "Corrupted Relay Drones",      "/img/relay-drone.jpg",     "Pale Drift", "Roaming HyperSpace (Pale Drift)",     "Runaway survey drones leaking Drift black-box fragments",
     ["WE_COME_IN_PEACE_7", "NOMINAL_FUNCTION_2", "THIS_IS_PROBE_1", "PEACEFUL_MISSION_1", "HOSTILE"]),
    ("safeones",   "Spathi Refuge Council",       "/img/clench.jpg",          "Pale Drift", "Delta Threshold (Spathi Refuge)",     "Retreat Flotilla moon bunkers, classic Spathi Eluder scouts & Stillness warning buoys",
     ["YES_GOOD_PASSWORD", "ABOUT_HISTORY", "GENERAL_INFO_3", "HELLO_ALLIES_1", "ABOUT_PRECURSORS"]),
    ("slylandro",  "Stone-Speaker Korrath (Taalo)", "/img/taalo-korrath.jpg", "Pale Drift", "Eta Ephemeris (174.0 : 42.3)",        "Living Taalo Enclave behind the crystal shield -> Taalo Resonance Stone (-2 Echo) & Ur-Quan Reunion",
     ["HELLO_1", "WE_ARE_SLY", "PERSONALITY_CHANGE", "ABOUT_PRECURSORS", "ABOUT_BIOLOGY"]),
    ("pkunk",      "Archon Vael-Orr (Precursor)", "/img/precursor-vaelorr.jpg", "Under-Space", "Amber Sanctuary (US 500.0 : 540.0)", "The Last Living Precursor -> reveals the 250,000-year secret & unlocks THE PRECURSOR ACCORD",
     ["NEUTRAL_HOMEWORLD_HELLO_1", "ABOUT_HISTORY", "WHY_YOU_HERE", "ABOUT_FUTURE", "GIVE_HELP"]),
]

WARP_GUIDE = [
    {"step": "Arrival",     "name": "The Lantern & Quiet Rim",         "star": "Lantern",              "coords": "503.9 : 37.3",    "qs": "456.0 : 456.0", "wave": "Lantern Core",
     "note": "Dock at The Lantern (Planet I Moon) for Caretaker Laleel's briefing and the Arilou Drift Refinery, then visit Quiet Rim (Planet VI) for Scout Clench (Mirror Clue #1)."},
    {"step": "Footprints",  "name": "Crashed Mirror Lander",           "star": "Beta Blueflash",       "coords": "570.4 : 97.9",    "qs": "Mirror Trail",  "wave": "Mirror Mystery",
     "note": "Land on the stripped waystation at Beta Blueflash to find your own future Drift Lander (Mirror Clue #4) warning of the Living Taalo at Eta Ephemeris!"},
    {"step": "Relay",       "name": "Dead Relay (Witness Log B)",      "star": "Gamma Tidepool",       "coords": "500.6 : 501.1",   "qs": "Northern Still", "wave": "Siphon Trail",
     "note": "Recover Factor Krag's Carrier Audit Log and Witness Log B exposing the 2155 Arilou panic and Section 4 of the Rift Maintenance Accord."},
    {"step": "Foundry",     "name": "Factor Krag (Korrak Furnace)",    "star": "Beta Smiling Reef",    "coords": "364.1 : 251.2",   "qs": "530.0 : 528.0", "wave": "Siphon Trail",
     "note": "Confront Krag (Mirror Clue #2: future repair invoice!) — choose the Peace Path (decode or disable the Beta Shoalstar Jammer) or strike a 2,500 RU deal."},
    {"step": "Jammer",      "name": "Static Cultist Hijack Jammer",    "star": "Beta Shoalstar",       "coords": "879.1 : 354.1",   "qs": "Peace Path",    "wave": "Siphon Trail",
     "note": "Peacefully decode the jammer carrier to uncover the Static Cult's century-old lullaby, or clear their Relay Drones to recover the Veshari Tuning Matrix."},
    {"step": "Bell-Spire",  "name": "Veshari Bell-Spire (Harmonic Core)", "star": "Eta Longreach",     "coords": "620.8 : 422.9",   "qs": "472.0 : 506.0", "wave": "Siphon Trail",
     "note": "Deliver the intact Veshari Tuning Matrix to Cantor Sola (Mirror Clue #3: future harmonic echo) -> immediate Harmonic Core transfer aboard Vanguard Mk II!"},
    {"step": "Living Taalo", "name": "Stone-Speaker Korrath & Orz Door", "star": "Eta & Alpha Ephemeris", "coords": "174.0:42.3 · 200.4:44.1", "qs": "450.0 : 520.0", "wave": "Taalo Enclave",
     "note": "Orbit Eta Ephemeris main planet to hail Stone-Speaker Korrath of the Living Taalo Enclave -> Taalo Resonance Stone (-2 Echo, +1,500 RU), Ur-Quan Reunion key, and Under-Space coords 500.0 : 540.0!"},
    {"step": "Reunion",     "name": "20,000-Year Taalo-Ur-Quan Reunion", "star": "Epsilon Stingveil",  "coords": "629.1 : 220.8",   "qs": "Optional Peace", "wave": "Iron Penitents",
     "note": "Show the Taalo Resonance Stone to Warden Kael -> ends 20,000 years of penance peacefully, lifts cordon, allies Ur-Quan, awards +3,000 RU & 2 Anchorite escorts!"},
    {"step": "Echo Vault",  "name": "Archivist Vance (Abyssal Siphon)", "star": "Threshold Key",       "coords": "74.2 : 226.8",    "qs": "488.0 : 482.0", "wave": "The Abyss",
     "note": "Bring 2+ Fatigue Black Boxes + Orz Phase Membrane -> forge the ABYSSAL SIPHON (Portal Spawner 2)!"},
    {"step": "Lattice",     "name": "Twin Beacons -> Lattice Forge",   "star": "Delta Lattice",        "coords": "725.0 : 458.3",   "qs": "476.0 : 468.0", "wave": "Lattice Forge",
     "note": "Orbit ANY 2 Precursor Rainbow Beacon Worlds -> Lattice Architects awaken automatically at Delta Lattice and fuse your Harmonic Core!"},
    {"step": "Mirage",      "name": "Mirror Vanguard Paradox",         "star": "Alpha Plumbline",      "coords": "142.5 : 540.4",   "qs": "508.0 : 454.0", "wave": "Shadow Mirage",
     "note": "Approach with Echo <= 3, >= 2 Mirror Clues, or the Taalo Stone -> calm parley with your rejected timeline and synchronize timelines to recruit Mirror Vanguard (+2,500 RU & Wingman)!"},
    {"step": "Precursor",   "name": "Archon Vael-Orr (Last Precursor)", "star": "Amber Sanctuary (US)", "coords": "US 500.0 : 540.0", "qs": "Under-Space",  "wave": "Last Builder",
     "note": "Inside Under-Space: visit Node 7 Amber Sanctuary to meet the Last Living Precursor (+4,000 RU, full crew & fuel) and unlock the 4th Secret Finale!"},
    {"step": "Finale",      "name": "THE TRUE THRESHOLD HEART",        "star": "Under-Space Core",     "coords": "US 500.0 : 615.0", "qs": "Needs 3/3 Tethers", "wave": "4 Endings",
     "note": "Shatter Abyssal Tethers Alpha, Beta, and Gamma, then choose Laleel's Seal, Krag's Bleed-Off, Static Lullaby, or THE PRECURSOR ACCORD!"},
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
        ("intro",            "Opening — The Pale Door & the Crateris Rift (~42s)",   "base/cutscene/intro/intro.txt",              "Opening",        "/img/cutscene-intro-samatra.jpg"),
        ("interlude1",       "Telepathic Whisper — Caretaker Laleel's Farewell",     "base/cutscene/interludes/interlude1.txt",    "Departure",      "/img/cutscene-stillness.jpg"),
        ("interlude2",       "The Dead Relay — Krag's Audit & The Cutout",           "base/cutscene/interludes/interlude2.txt",    "Siphon Trail",   "/img/cutscene-anchors.jpg"),
        ("interlude3",       "The Amber Graveyard — Below QuasiSpace",               "base/cutscene/interludes/interlude3.txt",    "Deep Reveal",    "/img/cutscene-intro-realms.jpg"),
        ("interlude4",       "The Shadow Mirage — Your Mirror Flagship",             "base/cutscene/interludes/interlude4.txt",    "Late Twist",     "/img/cutscene-threshold.jpg"),
        ("interlude5",       "Descent into Under-Space — Silence the Core",          "base/cutscene/interludes/interlude5.txt",    "Finale Intro",   "/img/cutscene-underspace.jpg"),
        ("ending_laleel",    "Ending — Laleel's Seal (Safe, Trapped)",               "base/cutscene/ending/ending_laleel.txt",     "Ending A",       "/img/ending-laleel.jpg"),
        ("ending_krag",      "Ending — Krag's Bleed-Off (Open Trade Route)",         "base/cutscene/ending/ending_krag.txt",       "Ending B",       "/img/ending-krag.jpg"),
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
