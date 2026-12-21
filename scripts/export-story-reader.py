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
    """Turn UQM <% ... %> Lua calls into human-readable preview tags for the web reader."""
    def repl(m):
        expr = m.group(1).strip()
        if "getCaptainName" in expr:
            return "[Captain]"
        if "getShipName" in expr:
            return "[Vanguard]"
        if "NEW_ALLIANCE_NAME" in expr:
            return "[Lantern Accord]"
        # Extract first quoted arg if present (e.g. comm.getStarName("Alpha Pavonis", ...))
        q = re.search(r'"([^"]+)"', expr)
        if q:
            return f"[{q.group(1)}]"
        return "[Dynamic]"
    return re.sub(r"<%(.*?)%>", repl, text, flags=re.S).strip()


FACTION_META = [
    ("commander",  "Caretaker Laleel (Opening)",  "/img/laleel.jpg",          "Wave 1", "Lantern (503.9 : 37.3)",              "Opening Lantern briefing & Drift coalition naming",
     ["ARE_YOU_SUPPLY_SHIP", "HAPPENED_TO_EARTH", "URQUAN_LEFT", "THIS_MAY_SEEM_SILLY"]),
    ("starbase",   "The Lantern Waystation Hub",  "/img/lantern-station.jpg", "Wave 3", "Lantern (503.9 : 37.3)",              "100% bespoke station operations, artifact analysis & Drift briefings",
     ["STARBASE_IS_READY", "ABOUT_ALIENS", "MUST_DEFEAT", "ABOUT_ARILOU", "ABOUT_DESTRUCT"]),
    ("spathi",     "Scout Clench (Stowaway)",     "/img/clench.jpg",          "Wave 1", "Quiet Rim (Lantern VI)",              "Panicked Spathi stowaway comedy & Drift rumors",
     ["SORRY_ABOUT_THAT", "I_FWIFFO", "WHEN_URQUAN_ARRIVED", "ENEMY_IS", "WILL_JOIN"]),
    ("melnorme",   "Trader Krell (Bridge-Ship)",  "/img/krell.jpg",           "Wave 1", "Alpha Braidstar (486.1 : 26.2)",      "Complete Pale Drift conspiracy, History & Alien Dossiers",
     ["HELLO_NOW_DOWN_TO_BUSINESS_1", "OK_BUY_HISTORY_5", "OK_BUY_HISTORY_6", "OK_BUY_HISTORY_7", "OK_BUY_HISTORY_8", "OK_BUY_ALIEN_RACE_10"]),
    ("arilou",     "The Arilou Watchers",         "/img/arilou.jpg",          "Wave 3", "Falayalaralfali (QS 613.4 : 590.0)",  "100% bespoke Arilou Schism, Earth static-tuning & Echo Translator lore",
     ["INIT_HELLO", "ABOUT_PORTAL", "IDF_PARASITES", "BAD_NEWS_ABOUT_TPET", "GIVE_PORTAL"]),
    ("orz",        "Orz Unmasked",                "/img/orz.jpg",             "Wave 3", "Alpha Ephemeris (200.4 : 44.1)",      "100% bespoke Smiling Reef *parties*, Below lore & Stillness Ward clue",
     ["INIT_HELLO", "HERE_BECAUSE", "ABOUT_US_3", "GENERAL_INFO_ALLY_2", "KNOW_TOO_MUCH"]),
    ("syreen",     "Archivist Vance (Echoes)",    "/img/androsynth.jpg",      "Wave 1", "Threshold Key (74.2 : 226.8)",        "Androsynth exile, Stabilizer Vault & Faraday Chamber Zero",
     ["HELLO_BEFORE_AMBUSH_1", "ABOUT_WAR", "MORE_COMFORTABLE", "SOMETHING_LIKE_THIS", "LIGHTS_OFF_BECAUSE", "SEX_GOODBYE"]),
    ("supox",      "The Mycelid Chorus",          "/img/mycelid.jpg",         "Wave 3", "Cunning (570.8 : 460.4)",             "100% bespoke fungal memory-forest & Cracked Great Chime",
     ["NEUTRAL_HOMEWORLD_HELLO_1", "BROKE_ULTRON", "TAKE_ULTRON", "ANCIENT_RHYME", "GOOD_GIVE_TO_UTWIG", "SAMATRA"]),
    ("druuge",     "The Korrak Syndicate",        "/img/korrak.jpg",          "Wave 3", "Beta Smiling Reef (364.1 : 251.2)",   "100% bespoke roaring scrap-lords & clean 2,500 RU Chime Sphere trade",
     ["INITIAL_TRADE_WORLD_HELLO", "TRADE_FOR_SPHERE", "WE_SELL_FOR_CREW", "GENERAL_INFO_IN_SPACE_1", "GEN_INFO_AT_TRADE_WORLD_4"]),
    ("utwig",      "The Veshari Bell-Makers",     "/img/veshari.jpg",         "Wave 3", "Eta Longreach (620.8 : 422.9)",       "100% bespoke Crystal Great Chime, Resonance Masks & Harmonic Core",
     ["NEUTRAL_HOMEWORLD_HELLO_1", "ABOUT_US_1", "GLORIOUS_ULTRON", "HAPPY_DAYS", "OK_ATTACK_KOHRAH", "SAMATRA"]),
    ("chmmr",      "The Lattice Architects",      "/img/architect.jpg",       "Wave 3", "Delta Lattice (725.0 : 458.3)",       "100% bespoke Precursor forge, Echo Translator counsel & final Fusion",
     ["HYBRID_PROCESS", "WE_ARE_FREE", "SCARY_BUT_USEFUL", "WE_WILL_IMPROVE_BOMB", "TAKE_2_WEEKS"]),
    ("urquan",     "The Iron Penitents",         "/img/penitent.jpg",        "Wave 1", "Threshold Cordon (near Crateris)",    "Third Doctrine (Path of the Anchor) & tragic collapse",
     ["INIT_HELLO", "INIT_URQUAN_WAKE_UP", "URQUAN_STORY", "FLEE_BECAUSE", "ABOUT_US"]),
    ("kohrah",     "The Stillness (Below)",       "/img/stillness.jpg",       "Wave 1", "Alpha Plumbline (142.5 : 540.4)",     "Mirror Archive, Excruciator revelation & Threshold climax",
     ["HELLO_AND_DIE_1", "RESPONSE_TO_KEY_PHRASE", "YOU_DIE", "THEN_DIE", "BONE_PILE", "HELLO_SAMATRA"]),
    ("talkingpet", "Echo Translator",             "/img/echo-translator.jpg", "Wave 2", "Static Cult Tower / Cargo Bay 3",     "Awakened Precursor-era psychic relic & Threshold key",
     ["JUST_TALKING_PET", "LETS_MAKE_A_DEAL", "POOR_DNYARRI", "GENERAL_INFO_ONBOARD_5", "HUMAN_PEP_TALK"]),
    ("umgah",      "The Static Cultists",         "/img/static-cultist.jpg",  "Wave 2", "Static Cult Tower (Beta Orionis eq.)", "Antenna-crowned signal scavengers & zombie hijack",
     ["HWLD_PRE_ZOMBIE_HELLO_1", "UNKNOWN_ZOMBIE_HELLO_1", "GIVE_LIFEDATA", "TRICK_URQUAN", "FUNNY_IDEA"]),
    ("probe",      "Corrupted Relay Drones",      "/img/relay-drone.jpg",     "Wave 2", "Roaming HyperSpace (Pale Drift)",     "Runaway survey drones leaking Drift black-box fragments",
     ["WE_COME_IN_PEACE_7", "NOMINAL_FUNCTION_2", "THIS_IS_PROBE_1", "PEACEFUL_MISSION_1", "HOSTILE"]),
    ("safeones",   "Spathi Refuge Council",       "/img/clench.jpg",          "Wave 3", "Spathi Refuge",                       "100% bespoke Retreat Flotilla moon bunker, 400% bluffing warning buoys & Stillness key-question hint",
     ["YES_GOOD_PASSWORD", "ABOUT_HISTORY", "GENERAL_INFO_3", "HELLO_ALLIES_1", "ABOUT_PRECURSORS"]),
]

WARP_GUIDE = [
    {"step": "Start",    "name": "The Lantern & Quiet Rim",       "star": "Lantern",           "coords": "503.9 : 37.3",  "qs": "456.0 : 456.0", "wave": "Wave 1 & 3",
     "note": "Dock at Lantern (Planet I Moon) for Laleel's briefing, then visit Planet VI (Quiet Rim) for Scout Clench."},
    {"step": "Intel",    "name": "Trader Krell (Bridge-Ship)",    "star": "Alpha Braidstar",   "coords": "486.1 : 26.2",  "qs": "Near Lantern",  "wave": "Wave 1",
     "note": "With Story Explorer Infinite Credits, buy ALL of Krell's History, Alien Dossiers, Current Events & 13 Tech blueprints!"},
    {"step": "Anchor 1", "name": "Arilou Watchers Sanctuary",     "star": "Falayalaralfali",   "coords": "QS 613.4 : 590.0", "qs": "Use Pale Door Key", "wave": "Wave 3",
     "note": "Activate Pale Door Key in HyperSpace, fly NE to Falayalaralfali; return Anchor Core here for 1-fuel Key + Flare Stabilizer."},
    {"step": "Anchor 1", "name": "Fallen Penitent Wreck",         "star": "Epsilon Stingveil", "coords": "629.1 : 220.8", "qs": "496.0 : 468.0", "wave": "Wave 1",
     "note": "Salvage the intact Anchor Core from the Penitent dreadnought wreck."},
    {"step": "Anchor 2", "name": "Orz Smiling Reef",              "star": "Alpha Ephemeris",   "coords": "200.4 : 44.1",  "qs": "450.0 : 520.0", "wave": "Wave 3",
     "note": "Speak with Orz Unmasked, then hop next door to Eta Ephemeris (174.0 : 42.3) for the Stillness Ward."},
    {"step": "Anchor 3", "name": "Archivist Vance (Echo Vault)",  "star": "Threshold Key",     "coords": "74.2 : 226.8",  "qs": "488.0 : 482.0", "wave": "Wave 1",
     "note": "Meet Vance, verify Stabilizer Vault at Beta Sailsong (92.6 : 397.2), return for Echo Shuttle & Faraday Chamber Zero!"},
    {"step": "Anchor 4", "name": "Mycelids -> Korrak -> Veshari", "star": "Cunning / Korrak / Eta Longreach", "coords": "570.8:460.4 / 364.1:251.2 / 620.8:422.9", "qs": "528:506 / 530:528 / 472:506", "wave": "Wave 3",
     "note": "Get Cracked Chime at Cunning, buy Chime Sphere at Beta Smiling Reef (2,500 RU), Spindle at Beta Coilreach (781.2:656.2), Helix at Iota Shifting (514.5:687.5), return to Eta Longreach -> Harmonic Core at Delta Longreach (627.0:383.3)."},
    {"step": "Wave 2",   "name": "Corrupted Relay Drones",        "star": "Roaming HyperSpace", "coords": "Any outer sector", "qs": "Fly out from Lantern", "wave": "Wave 2",
     "note": "Cruise HyperSpace for ~20s to meet our reworked hexagonal Relay Drone leaking Pale Drift black-box fragments!"},
    {"step": "Anchor 5", "name": "Lattice Architects Forge",      "star": "Delta Lattice",     "coords": "725.0 : 458.3", "qs": "476.0 : 468.0", "wave": "Wave 3",
     "note": "Activate Flare Stabilizer in orbit to wake the Architects and fuse the Harmonic Core into the Vanguard."},
    {"step": "Finale",   "name": "The Threshold (Stillness)",     "star": "Alpha Plumbline",   "coords": "142.5 : 540.4", "qs": "508.0 : 454.0", "wave": "Wave 1 & 2",
     "note": "Confront Iron Penitents (swear Oath of the Anchor) & The Stillness (ask 'Why do you do this thing?' for the Mirror Archive reveal!)."},
]


def parse_dialogue_file(path: Path, bespoke_keys: set):
    raw = path.read_text(encoding="utf-8")
    entries = []
    for m in TAG_RE.finditer(raw):
        tag = m.group(1).strip()
        body = prettify_lua(m.group(3))
        if not tag or not body:
            continue
        # Skip raw numeric/module grammar helper tokens in reader view
        if tag.startswith("ENUMERATE_") or tag.startswith("COORD_") or tag in (
            "SOLD_LIFE_DATA1", "SOLD_LIFE_DATA2", "SOLD_LIFE_DATA3",
            "SOLD_RAINBOW_LOCATIONS1", "SOLD_RAINBOW_LOCATIONS2", "SOLD_RAINBOW_LOCATIONS3",
            "SOLD_PRECURSOR_FIND",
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
    from story import hub_dialogues, faction_dialogues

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
    }

    factions = []
    for fid, name, portrait, wave, star, summary, highlights in FACTION_META:
        fpath = ADDON_DIR / "base" / "comm" / fid / f"{fid}.txt"
        if not fpath.exists():
            continue
        bkeys = set(dict_lookup.get(fid, {}).keys())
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
        ("intro",       "Opening Story Crawl",                  "base/cutscene/intro/intro.txt",              "Wave 3 Art", "/img/cutscene-intro.jpg"),
        ("final",       "Threshold Victory — Long Door Home",   "base/cutscene/ending/final.txt",             "Wave 3 Art", "/img/cutscene-final.jpg"),
        ("deathmarch",  "Game Over — The Pale Silence",         "base/cutscene/gameover/deathmarch.txt",      "Wave 3 Art", "/img/cutscene-deathmarch.jpg"),
        ("defeated",    "Game Over — Vanguard Lost",            "base/cutscene/gameover/defeated.txt",        "Wave 3 Art", "/img/cutscene-defeated.jpg"),
        ("suicide",     "Game Over — Unanchored Core",          "base/cutscene/gameover/suicide.txt",         "Wave 3 Art", "/img/cutscene-suicide.jpg"),
        ("surrendered", "Game Over — Cordon Quarantine",        "base/cutscene/gameover/surrendered.txt",     "Wave 3 Art", "/img/cutscene-surrendered.jpg"),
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

    payload = {
        "generatedFrom": "addon-src/pale-door",
        "factions": factions,
        "landers": landers,
        "cutscenes": cutscenes,
        "warpGuide": WARP_GUIDE,
    }
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    size_kb = OUT_JSON.stat().st_size / 1024.0
    print(f"  [OK] Exported {OUT_JSON.relative_to(ROOT)} ({len(factions)} factions, {len(landers)} lander logs, {len(cutscenes)} cutscenes, {size_kb:.1f} KB)")


if __name__ == "__main__":
    build_reader_json()
