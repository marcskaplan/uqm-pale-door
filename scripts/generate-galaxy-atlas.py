#!/usr/bin/env python3
"""
Pale Drift 10.0 — Live Seed 215908 Galaxy Atlas Generator

Boots the real compiled WASM engine via Playwright (?autotest=1), invokes
window.__uqmTest.dumpGalaxyAtlas() to extract all 502 Seed 215908 stars,
their actual procedural planet types, Rare Wonders (10 Rainbow, 8 Diamond,
8 Black), 12 [STATIC] Drifting Silence stars, and 15 QuasiSpace Portals.

Outputs:
  1. public/atlas-data.json                (Interactive web Star Atlas dataset)
  2. public/img/stillness-frontier-atlas.png  (2400x1800 printable poster map)
"""

import json
import math
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT_JSON = ROOT / "public" / "atlas-data.json"
OUT_PNG = ROOT / "public" / "img" / "stillness-frontier-atlas.png"

RICH_TYPES = {
    "Lattice-Sapphire", "Crimson-Quartz", "Pale-Opal", "Gilded-Vein",
    "Precursor-Relic", "Aether-Bloom", "Viridian-Reef", "Pelagic-Drift",
    "Luminous-Brine", "Stillness-Touched", "Rift-Glass", "Resonant-Loam",
    "Abyssal-Azure", "Mycelial-Spore", "Spore-Canopy",
    "Rainbow World", "Prism-Diamond World", "Obsidian Black World",
}

# Plot index metadata (matching engine/src/uqm/gendef.h; Index == 0 is ordinary star!)
PLOT_META = {
    1:  ("plot",    "The Lantern (Home)",    "Lantern Sanctuary & Shipyard",
         "Caretaker Laleel's Arilou waystation. Refit hull modules, swap 4 flagship chassis, trade cargo for RU, and track the Pale Drift mystery.",
         "Home Base · Outfit Shipyard · Hull Bay · 5 Starter Modules"),
    2:  ("faction", "Shofixti Outpost",      "Stranded Recon Patrol",
         "Veteran scout holdout caught in the rift wake.",
         "Lore & Escort Recruits"),
    3:  ("plot",    "Vux Spire Ruins",       "Pale Drift Ruin Site",
         "Ancient Vux / Stillness survey beacon site.",
         "Exploration & Surface Ruin"),
    4:  ("plot",    "Quiet Colony",          "Drift Relay Colony",
         "Outpost monitoring frontier rift drift.",
         "Exploration & Surface Survey"),
    5:  ("faction", "Spathi Refuge",         "Delta Threshold Safe-Shells",
         "Older Spathi Retreat Flotilla who slipped through an ancient shimmer years ago and dug bunkers here.",
         "Faction Dialogue & Classic Spathi Eluders"),
    6:  ("faction", "Hollowed Sanctuary (Mara)", "Theta Lanthorn — Hearth-Elder Mara & The Hollowed",
         "First-Hush border nomads & descendants of the Concord's chiselled Fifth Lamp. Share supplies, open Lantern Bay Four sanctuary, or return the Drowned Fifth Lamp from Under-Space (US 628.0 : 496.0)!",
         "Voiced Diplomacy · Drowned Fifth Lamp · Whisper-Skiff Escort"),
    16: ("plot",    "Static Cult Jammer",    "Static Cult Hijack Jammer",
         "Broadcast spire radiating white noise — decode their Jammer peacefully to discover their century-old lullaby keeping Below asleep, or fight their drones.",
         "Main Objective · Decode Peacefully OR Assault"),
    17: ("plot",    "Lattice Forge",         "Lattice Architects Forge",
         "Bring survey coordinates from 2+ Rainbow Beacons to awaken the Lattice Architects and fuse your Harmonic Core.",
         "Main Objective · Fuses the Harmonic Core"),
    18: ("plot",    "Echo Vault (Vance)",    "Archivist Vance — Echo Vault",
         "Androsynth Echoes sanctuary: synthesizes your conflicting Witness Logs and forges the Abyssal Siphon for Under-Space descent.",
         "Main Objective · Witness Synthesis & Siphon"),
    19: ("plot",    "Dead Relay (Log B)",    "Dead Relay — Witness Log B",
         "Derelict relay moon holding Witness Log B, exposing the Sa-Matra blast Arilou panic AND Factor Krag's Section 4 Rift Maintenance Accord.",
         "Detective Site · Black Box Witness Log B"),
    20: ("faction", "Bellwrights' Exiles (Vex)", "Epsilon Silverwing — Exile Master Vex's Silent Chapel",
         "Cantor Sola's banished mentor tending a phase-inverted black Dampening Bell. Claim the Dampening Clapper peacefully to reunite the Two Bells at Eta Longreach (-1 Echo Standing Wave)!",
         "Voiced Diplomacy · Dampening Clapper · Null-Chime Skiff Escort"),
    21: ("plot",    "Foundry (Factor Krag)", "Factor Krag — Korrak Furnace",
         "Bureaucratic Korrak salvage broker hoarding fuel to bleed off the Abyssal Siphon safely — resolve by Peace Path, Audit, or Trade.",
         "Main Objective · Factor Krag Siphon Accord"),
    22: ("plot",    "Harmonic Vault",        "Precursor Resonator Vault",
         "Ancient acoustic chamber tied to the Veshari Tuning Matrix and Harmonic Core.",
         "Relic Site · Harmonic Component"),
    23: ("plot",    "Submerged Relay",       "Frontier Storm Basin",
         "Submerged acoustic relay hidden beneath frontier storms.",
         "Relic Site · Frontier Survey"),
    24: ("plot",    "Shattered Crucible",    "Precursor Thermal Crucible",
         "Thermal anomaly site linked to Precursor rift anchors.",
         "Relic Site · Heavy Ore & Artifact"),
    25: ("plot",    "Living Taalo & Log A",  "Eta Ephemeris — Living Taalo Enclave",
         "Behind the crystalline shield dwells Stone-Speaker Korrath of the Living Taalo Enclave (-2 Echo Taalo Stone, +1,500 RU, Ur-Quan Reunion key, and Under-Space coords 500.0 : 540.0), alongside Witness Log A.",
         "Living Taalo · -2 Echo Shield · Precursor Lead"),
    26: ("plot",    "Stabilizer Vault",      "Iron Penitent Stabilizer Vault",
         "Fortified Precursor hull vault guarding deep-drift stabilizer blueprints.",
         "Relic Site · Stabilizer Vault"),
    27: ("plot",    "Penitent Wreck (Log C)","Penitent Wreck — Witness Log C",
         "Shattered Penitent hulk proving Factor Krag secretly cooled The Lantern's reactor and Static Cult noise repels Under-Space.",
         "Detective Site · Black Box Witness Log C"),
    28: ("plot",    "Frontier Bio-Preserve", "Exotic Xenofauna World",
         "Rare biological reserve teeming with high-value bio-data for Trader Krell.",
         "High Bio-Data Payout at Trader Krell"),
    29: ("plot",    "Mirror Flagship",       "Alpha Plumbline — Mirror Paradox",
         "A future echo of your own Vindicator-class flagship reflecting the timeline you rejected. Arrive with Echo <= 3, >= 2 Mirror Clues, or the Taalo Stone to parley and synchronize timelines for a Wingman (+2,500 RU) & the Mirror Link transceiver!",
         "Main Objective · Calm Parley, Mirror Wingman & Mirror Link"),
    30: ("plot",    "Scout Beacon",          "Frontier Patrol Beacon",
         "Listening post near the Lantern Twilight Core.",
         "Early Exploration Marker"),
    31: ("faction", "Deep-Mantle Cult",      "Geothermal Mantle Sect",
         "Bio-engineered geothermal cult sensing tremors rising from Under-Space.",
         "Faction Dialogue & Lore"),
    32: ("plot",    "Spore Vault I",         "Deep-Mantle Egg Vault",
         "Volcanic vault holding dormant thermal pods.",
         "Surface Survey & Heavy Minerals"),
    33: ("plot",    "Spore Vault II",        "Deep-Mantle Egg Vault",
         "Volcanic vault holding dormant thermal pods.",
         "Surface Survey & Heavy Minerals"),
    34: ("plot",    "Spore Vault III",       "Deep-Mantle Egg Vault",
         "Volcanic vault holding dormant thermal pods.",
         "Surface Survey & Heavy Minerals"),
    35: ("faction", "Wind-Choir Enclave",    "Drift Harmonic Mystics",
         "Free-spirited mystics hearing melodies carried across QuasiSpace.",
         "Faction Dialogue & Fleet Ally"),
    36: ("plot",    "Veshari Bell-Spire",    "Veshari Conclave — Harmonic Core",
         "Home of the crystalline Veshari bell-makers guarding the Harmonic Core — and where Exile Master Vex's Dampening Clapper strikes the Two-Bells Standing Wave.",
         "Main Objective · Harmonic Core & Two-Bells Wave"),
    37: ("faction", "Mycelid Homeworld (Frozen)", "Mycelid Chorus — Frozen by Stillness",
         "Starts visibly dimmed beneath a Stillness frost-veil! Break the hush from orbit with any living resonance (Taalo Stone, Veshari Harmonic Chord, Inverted Static Lullaby, or 2+ Requiems) to rekindle Cunning's green sun.",
         "Rescue Quest · Fleet Ally & -1 Echo"),
    38: ("faction", "Exile Wing-Clans",      "Frontier Wing-Clans",
         "Proud exile armadas patrolling the outer borders of the Stillness.",
         "Faction Dialogue & Fleet Ally"),
    39: ("faction", "Border Watchers",       "Outer Frontier Sentinels",
         "Suspicious frontier sentinels guarding old rift charts.",
         "Faction Dialogue & Combat"),
    40: ("plot",    "Orz Under-Space Door",  "Orz Reefs — Forbidden 'Double Camper'",
         "The Orz react in hilarious cosmic dread to your Sa-Matra echo and point the way to the Under-Space ('Below') Phase Membrane.",
         "Main Objective · Under-Space Key"),
    41: ("faction", "Kesh Salvage Yards (Rask)", "Epsilon Shifting — Captain Rask & Kesh Salvage Clans",
         "Four-armed outer-rim scavengers with 47 Tally brass citations welded to their hull! Buy back looted Black-Box Requiems, sign the Frontier Salvage Pact, hire a Torch-Cutter escort, or fight their raiders.",
         "Voiced Diplomacy · Requiem Trade · Torch-Cutter Escort"),
    52: ("plot",    "Static Relay Outpost",  "Static Cult Broadcast Relay",
         "Outer signal relay echoing white-noise hymns across the Lantern Twilight Core.",
         "Frontier Signal Relay & Lore"),
    53: ("plot",    "Androsynth Ruin",       "Abandoned Research Station",
         "Silenced dimensional research world linked to the Orz breach.",
         "Lore Ruins & High-Value Salvage"),
    54: ("plot",    "False Beacon Trap",     "Deep-Space Ambush Beacon",
         "Lure signal masking a hostile ambush — approach with shields ready.",
         "Combat Encounter"),
    55: ("faction", "Stillness Watch I",     "Void-Shard Patrol Post",
         "Heavily patrolled sentinel post in the Northern Still Zone.",
         "Combat & Frontier Intel"),
    56: ("faction", "Stillness Watch II",    "Void-Shard Patrol Post",
         "Deep-sector rift patrol garrison.",
         "Combat & Frontier Intel"),
    57: ("faction", "Stillness Watch III",   "Void-Shard Patrol Post",
         "Outer perimeter hunter staging star.",
         "Combat & Frontier Intel"),
    58: ("faction", "Anchorite Post I",      "Anchorite Warden Outpost",
         "Silent dreadnought outpost guarding Under-Space approaches.",
         "High-Threat Combat"),
    59: ("faction", "Anchorite Post II",     "Anchorite Warden Outpost",
         "Deep rift fortress on the northern frontier.",
         "High-Threat Combat"),
    60: ("faction", "Anchorite Post III",    "Anchorite Warden Outpost",
         "Outer northern ward near the Shadow Spire.",
         "High-Threat Combat"),
    61: ("plot",    "Mirror Lander Wreck",   "Beta Blueflash — Future Drift Lander",
         "Stripped waystation holding a charred Drift Lander bearing YOUR OWN serial number stamped six cycles in the future (Mirror Clue #4), pointing to the Living Taalo at Eta Ephemeris!",
         "Mirror Footprint · Leads to Living Taalo"),
    62: ("plot",    "Mother-Ark Drydock",    "Precursor Ark Yard",
         "Ancient drydock shell echoing the architecture of your Vindicator-class flagship.",
         "Precursor Lore Site"),
    67: ("plot",    "Quiet Monolith",        "Ancient Frontier Monument",
         "Airless ruin bearing Precursor harmonic glyphs.",
         "Surface Ruin Survey"),
    68: ("plot",    "Crystal Monument",      "Spathi Crystal Cairn",
         "Crystalline waymarker placed near safe frontier lanes.",
         "Surface Ruin Survey"),
    69: ("plot",    "Rift Excavation Site",  "Precursor Dig Site",
         "Active archaeological crater uncovering ancient Precursor rift hardware.",
         "Surface Ruin Survey"),
}


def find_free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def get_region(x, y):
    if y >= 4700:
        return "Northern Still Zone"
    if y < 2000 and x < 2800:
        return "Smiling Reefs (Orz)"
    if x >= 5500 and 2400 <= y < 4700:
        return "Eastern Chime Reaches"
    if 2900 <= x < 5500 and 1700 <= y < 4700:
        return "Central Foundry Rim"
    if x < 2900 and 2000 <= y < 4700:
        return "Western Echo Frontier"
    return "Lantern Twilight Core"


def dump_live_atlas_from_wasm():
    port = find_free_port()
    env = dict(os.environ)
    env["PORT"] = str(port)
    srv = subprocess.Popen(
        ["node", "server.mjs"],
        cwd=str(ROOT),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    time.sleep(1.0)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(viewport={"width": 1280, "height": 860})
            page = context.new_page()
            page.goto(f"http://127.0.0.1:{port}/?autotest=1", wait_until="domcontentloaded", timeout=60000)
            page.wait_for_function("() => document.getElementById('status-text')?.textContent?.includes('Ready')", timeout=45000)
            # Launch Ch 1 silently (skip cutscene wait — test bridge initializes immediately inside InitGameStructures)
            page.click("#btn-launch-main")
            page.wait_for_function("() => window.__uqmTest && window.__uqmTest.getState().enabled === true", timeout=60000)
            # Wait briefly for InitGalaxy / star_array + portal_map to be ready (once game starts or in intro/menu -> Start New Game)
            # Click Start New Game if we are on the title/intro
            for _ in range(18):
                st = page.evaluate("() => window.__uqmTest.getState()")
                if st.get("inStarbase") or st.get("inHyperspace") or st.get("starName"):
                    break
                page.keyboard.press("Space")
                time.sleep(0.35)
                page.keyboard.press("Enter")
                time.sleep(0.35)
            # Wait until starName is populated (meaning star_array + Seed 215908 initialized)
            page.wait_for_function(
                "() => { const s = window.__uqmTest.getState(); return s && s.starName && s.starName.length > 0; }",
                timeout=45000,
            )
            time.sleep(0.4)
            # Advance Drifting Silence to 12 so all 12 canonical [STATIC] frontier stars are tagged
            page.evaluate("async () => { await window.__uqmTest.advanceSilence(12); }")
            time.sleep(0.2)
            raw = page.evaluate("async () => await window.__uqmTest.dumpGalaxyAtlas()")
            browser.close()
            return raw
    finally:
        srv.terminate()
        try:
            srv.wait(timeout=5)
        except subprocess.TimeoutExpired:
            srv.kill()


def enrich_atlas(raw):
    stars = raw.get("stars", [])
    portals = raw.get("portals", [])
    enriched = []
    counts = {
        "total": len(stars),
        "diamond": 0,
        "black": 0,
        "rainbow": 0,
        "plot": 0,
        "faction": 0,
        "krell": 0,
        "static": 0,
        "rich": 0,
        "portals": len(portals),
    }

    for s in stars:
        x = int(s["x"])
        y = int(s["y"])
        plot = int(s["plot"])
        d_slot = int(s.get("diamond", -1))
        b_slot = int(s.get("black", -1))
        s_slot = int(s.get("silence", -1))
        planets = list(s.get("planets", []))
        if plot == 1:
            planets = [
                "Searing Drift", "Sulfur-Vein", "Lantern Prime (The Lantern)",
                "Rust-Expanse", "Lantern Gas-Giant", "Spathi Refuge World",
            ]
        region = get_region(x, y)

        has_rich = any(pt in RICH_TYPES for pt in planets)
        category = "star"
        short_label = s["name"]
        role = ""
        notes = ""
        reward = ""

        # Melnorme / Trader Krell haunts (indices 7..15)
        if 7 <= plot <= 15:
            category = "krell"
            k_num = plot - 7
            short_label = f"Krell #{k_num + 1}"
            role = f"Trader Krell Bridge-Ship Haunt #{k_num + 1}"
            notes = (
                "Hail Trader Krell here to sell Bio-Data & Rare World coordinates, buy 13 tiers of "
                "exotic ship technology (unlocking all 22 exotic Pale Drift modules at The Lantern!), "
                "convert Credits to Lantern RU, buy the Wraith-Drifter hull, or uncover his contraband Vindicator Signet."
            )
            reward = "13 Tech Blueprints · Credit→RU Exchange · Wraith-Drifter Hull · Amber Graveyard Side-Arc"
            counts["krell"] += 1
        elif 42 <= plot <= 51:
            category = "rainbow"
            r_num = plot - 42
            short_label = f"Rainbow #{r_num}"
            role = f"Rainbow World (Precursor Beacon #{r_num})"
            notes = "Iridescent Precursor beacon world. Visiting two or more unlocks the Lattice Forge harmonic calibration."
            reward = "Sell to Trader Krell: +500 Cr & +2,500 RU (counts toward Prism Sovereign 6-Wonder unlock)"
            counts["rainbow"] += 1
        elif plot in PLOT_META:
            cat, short_lbl, r_title, r_notes, r_rew = PLOT_META[plot]
            category = cat
            short_label = short_lbl
            role = r_title
            notes = r_notes
            reward = r_rew
            counts[cat] += 1

        if d_slot >= 0:
            counts["diamond"] += 1
            if d_slot == 0:
                short_label = f"DIAMOND #0 (Prism Hull)"
                role = "Prism-Diamond World #0 — Precursor Drydock"
                notes = "Crystalline prism-cyan world harboring the intact Precursor tri-wing hull schematic."
                reward = "ORBIT PLANET I: Unlocks PRISM SOVEREIGN Flagship Chassis! · Sell to Krell: +750 Cr & +4,000 RU"
            else:
                if not role:
                    short_label = f"Diamond #{d_slot}"
                    role = f"Prism-Diamond World #{d_slot}"
                    notes = "Faceted ice-white and prism-cyan super-crystal world rich in Harmonic Helices."
                    reward = "Sell to Trader Krell: +750 Cr & +4,000 RU"

        if b_slot >= 0:
            counts["black"] += 1
            if b_slot == 0:
                short_label = f"BLACK #0 (Aegis Hull)"
                role = "Obsidian Black World #0 — Derelict Dreadnought"
                notes = "Pitch-black obsidian world cracked with violet-gold Under-Space light; hosts a derelict twin-prow hull."
                reward = "ORBIT PLANET I: Unlocks AEGIS BASTION Flagship Chassis! · Sell to Krell: +1,000 Cr & +5,500 RU"
            else:
                if not role:
                    short_label = f"Black #{b_slot}"
                    role = f"Obsidian Black World #{b_slot}"
                    notes = "Light-drinking obsidian anomaly pulsing with Under-Space gold fissures."
                    reward = "Sell to Trader Krell: +1,000 Cr & +5,500 RU"

        if s_slot >= 0:
            counts["static"] += 1
            extra_static = (
                f"Drifting Silence Target #{s_slot + 1}: when dimmed into static, ambient music cuts dead, "
                "your original Vindicator sends a phantom radio hail, and landing yields +1,200 RU + 5 Exotic Minerals."
            )
            notes = f"{notes} {extra_static}".strip() if notes else extra_static
            if not role:
                role = f"Static Frontier Star #{s_slot + 1}"
            if not reward:
                reward = "When dimmed into static: Phantom Vindicator Hail + +1,200 RU & 5 Exotic Minerals on landing"

        if has_rich:
            counts["rich"] += 1
            if not role:
                rich_list = [pt for pt in planets if pt in RICH_TYPES]
                role = f"Rich Frontier System ({', '.join(rich_list[:2])})"

        # v0.27 World Depth: badge all 56 Authored Frontier Sites (5 Lore Trails + 36 POIs)
        from story import world_depth_data as _wd
        _site_map = {(ux, uy): (sid, p_i, kind, tid, ch, ttl, ru)
                     for sid, ux, uy, p_i, _, kind, tid, ch, ttl, _, ru in _wd.FRONTIER_SITES}
        if (x, y) in _site_map:
            sid, p_i, kind, tid, ch, ttl, ru = _site_map[(x, y)]
            kind_lbl = f"Lore Trail {tid} · Ch. {ch}/4" if kind == 1 else "Frontier Point of Interest"
            role = f"{kind_lbl}: {ttl}"
            extra_n = f"Authored landing anomaly on Planet {p_i + 1} ({ttl})."
            notes = f"{notes} {extra_n}".strip() if notes else extra_n
            if not reward:
                reward = f"Land & scan surface signal: +{ru} RU + World Archive Entry"

        enriched.append({
            "idx": int(s["idx"]),
            "name": s["name"],
            "shortLabel": short_label,
            "x": x,
            "y": y,
            "plot": plot,
            "color": int(s["color"]),
            "size": int(s["size"]),
            "diamond": d_slot,
            "black": b_slot,
            "silence": s_slot,
            "category": category,
            "region": region,
            "role": role,
            "notes": notes,
            "reward": reward,
            "hasRichWorld": has_rich,
            "planets": planets,
        })

    return {
        "edition": "Beyond the Pale Door v0.32 — The Living Frontier & The Undertow (24 Voiced Roles, 14 Custom Ships & 11-Node Under-Space)",
        "seed": 215908,
        "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "counts": counts,
        "underspace": {
            "tethers": [
                {"name": "Abyssal Tether Gamma", "x": 5000, "y": 3900},
                {"name": "Abyssal Tether Alpha", "x": 5760, "y": 4420},
                {"name": "Abyssal Tether Beta",  "x": 4240, "y": 4480},
            ],
            "nodes": [
                {"name": "Abyssal Tether Gamma", "x": 5000, "y": 3900, "role": "Southern Silence Tether"},
                {"name": "Abyssal Tether Alpha", "x": 5760, "y": 4420, "role": "Eastern Silence Tether"},
                {"name": "Abyssal Tether Beta",  "x": 4240, "y": 4480, "role": "Western Silence Tether"},
                {"name": "Undertow Toll-Court",  "x": 3680, "y": 4920, "role": "Magistrate Vero — Dimensional Easement Tribunal & Subpoenaed Watch-Ledger"},
                {"name": "Drowned Fifth Lamp",   "x": 6280, "y": 4960, "role": "Chiselled Fifth Lamp of the Hollowed Ancestors"},
                {"name": "Under-Space Entry",    "x": 5000, "y": 5000, "role": "Abyssal Siphon Descent Entry"},
                {"name": "Amber Sanctuary",      "x": 5000, "y": 5400, "role": "Archon Vael-Orr — The Last Living Precursor"},
                {"name": "Sunken Archive West",  "x": 4120, "y": 5480, "role": "Sunken Precursor Resonance Vault"},
                {"name": "Sunken Archive East",  "x": 5880, "y": 5580, "role": "Sunken Precursor Resonance Vault"},
                {"name": "The Amber Graveyard",  "x": 3840, "y": 5760, "role": "Frozen Failed-Loop Flagships & Mirror Bridge Parley"},
                {"name": "True Threshold Heart", "x": 5000, "y": 6150, "role": "Face-to-Face Parley with The Voice of the Stillness & 4 Endings"},
            ],
            "heart": {"name": "True Threshold Heart", "x": 5000, "y": 6150},
        },
        "portals": portals,
        "stars": enriched,
    }


def load_font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def load_mono(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return load_font(size, bold)


def render_poster_png(atlas):
    W, H = 2400, 1800
    img = Image.new("RGB", (W, H), (4, 8, 22))
    draw = ImageDraw.Draw(img, "RGBA")

    f_title = load_font(34, bold=True)
    f_sub = load_font(18, bold=False)
    f_sec = load_font(16, bold=True)
    f_lbl = load_font(14, bold=True)
    f_small = load_font(13, bold=False)
    f_mono = load_mono(13, bold=False)
    f_mono_b = load_mono(14, bold=True)

    # Top Title Bar
    draw.rectangle([0, 0, W, 94], fill=(8, 14, 34, 255))
    draw.line([0, 94, W, 94], fill=(56, 189, 248, 95), width=2)
    draw.text((34, 18), "STILLNESS FRONTIER STAR ATLAS  ·  UQM: BEYOND THE PALE DOOR v0.32", fill=(248, 250, 252, 255), font=f_title)
    draw.text((36, 60), "Canonical Live Seed 215908  ·  All 502 Star Systems · 24 Voiced Roles · 11 Under-Space Nodes · 26 Rare Worlds · 15 QuasiSpace Portals", fill=(148, 163, 184, 255), font=f_sub)

    # Map Frame (Left 1720px wide, 1640px tall)
    mx0, my0 = 56, 124
    mw, mh = 1620, 1620
    draw.rectangle([mx0, my0, mx0 + mw, my0 + mh], fill=(3, 6, 17, 255), outline=(56, 189, 248, 90), width=2)

    def to_px(wx, wy):
        px = mx0 + (wx / 10000.0) * mw
        py = my0 + ((10000.0 - wy) / 10000.0) * mh
        return int(round(px)), int(round(py))

    # 6 Regional Sectors (true RGBA blending onto RGB dark space canvas)
    regions = [
        ("NORTHERN STILL ZONE",   0, 4700, 10000, 10000, (136, 19, 55, 34),  (251, 113, 133, 75)),
        ("EASTERN CHIME REACHES", 5500, 2400, 10000, 4700, (16, 185, 129, 26), (52, 211, 153, 70)),
        ("CENTRAL FOUNDRY RIM",   2900, 1700, 5500, 4700,  (245, 158, 11, 24), (251, 191, 36, 70)),
        ("WESTERN ECHO FRONTIER", 0, 2000, 2900, 4700,     (139, 92, 246, 30), (167, 139, 250, 75)),
        ("SMILING REEFS (ORZ)",   0, 0, 2800, 2000,        (236, 72, 153, 28), (244, 114, 182, 70)),
        ("LANTERN TWILIGHT CORE", 2800, 0, 10000, 1700,    (56, 189, 248, 22), (56, 189, 248, 65)),
    ]
    for name, x0, y0, x1, y1, fill, stroke in regions:
        p0 = to_px(x0, y1)
        p1 = to_px(x1, y0)
        draw.rectangle([p0[0], p0[1], p1[0], p1[1]], fill=fill, outline=stroke, width=1)
        draw.text((p0[0] + 12, p0[1] + 10), name, fill=(148, 163, 184, 155), font=f_sec)

    # Coordinate Grid every 100.0
    for g in range(0, 10001, 1000):
        gx, _ = to_px(g, 0)
        _, gy = to_px(0, g)
        draw.line([gx, my0, gx, my0 + mh], fill=(148, 163, 184, 34), width=1)
        draw.line([mx0, gy, mx0 + mw, gy], fill=(148, 163, 184, 34), width=1)
        lbl = f"{g // 10:03d}"
        draw.text((gx - 12, my0 + mh + 8), lbl, fill=(148, 163, 184, 210), font=f_mono)
        draw.text((16, gy - 7), lbl, fill=(148, 163, 184, 210), font=f_mono)

    # Portals (15 QuasiSpace exits)
    for pt in atlas["portals"]:
        px, py = to_px(pt["x"], pt["y"])
        draw.ellipse([px - 7, py - 7, px + 7, py + 7], outline=(96, 165, 250, 180), width=2)
        draw.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(147, 197, 253, 220))

    star_rgb = [
        (96, 165, 250, 210),
        (74, 222, 128, 210),
        (251, 146, 60, 210),
        (248, 113, 113, 210),
        (241, 245, 249, 210),
        (250, 204, 21, 210),
        (34, 211, 238, 210),
    ]

    # Pass 1: Ordinary stars & static rings
    for s in atlas["stars"]:
        px, py = to_px(s["x"], s["y"])
        if s["diamond"] >= 0 or s["black"] >= 0 or s["category"] in ("rainbow", "plot", "faction", "krell"):
            continue
        if s["silence"] >= 0:
            draw.ellipse([px - 6, py - 6, px + 6, py + 6], outline=(148, 163, 184, 195), width=1)
            draw.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(203, 213, 225, 230))
        else:
            r = 3 if s["size"] == 2 else (2 if s["size"] == 1 else 2)
            col = star_rgb[s["color"] % len(star_rgb)]
            draw.ellipse([px - r, py - r, px + r, py + r], fill=col)

    # Pass 2: Highlight markers + collision-avoided labels
    placed_boxes = []

    def try_label(px, py, text, color, important=False):
        bbox = draw.textbbox((0, 0), text, font=f_lbl if important else f_small)
        tw = bbox[2] - bbox[0] + 10
        th = bbox[3] - bbox[1] + 6
        offsets = [
            (12, -th // 2),
            (-tw - 12, -th // 2),
            (-tw // 2, -th - 11),
            (-tw // 2, 12),
            (12, -th - 8),
            (12, 10),
            (-tw - 12, -th - 8),
            (-tw - 12, 10),
            (18, -th - 18),
            (18, 18),
        ]
        chosen = None
        for ox, oy in offsets:
            x0, y0 = px + ox, py + oy
            x1, y1 = x0 + tw, y0 + th
            if x0 < mx0 + 4 or x1 > mx0 + mw - 4 or y0 < my0 + 4 or y1 > my0 + mh - 4:
                continue
            hit = False
            for bx0, by0, bx1, by1 in placed_boxes:
                if not (x1 < bx0 - 2 or x0 > bx1 + 2 or y1 < by0 - 2 or y0 > by1 + 2):
                    hit = True
                    break
            if not hit:
                chosen = (x0, y0, x1, y1)
                break
        if chosen is None and important:
            x0 = max(mx0 + 6, min(mx0 + mw - tw - 6, px + 12))
            y0 = max(my0 + 6, min(my0 + mh - th - 6, py - th // 2))
            chosen = (x0, y0, x0 + tw, y0 + th)
        if chosen:
            x0, y0, x1, y1 = chosen
            placed_boxes.append(chosen)
            # Subtle leader line if shifted far
            if abs((x0 + x1) // 2 - px) > tw // 2 + 16 or abs((y0 + y1) // 2 - py) > 16:
                draw.line([px, py, (x0 + x1) // 2, (y0 + y1) // 2], fill=(color[0], color[1], color[2], 120), width=1)
            draw.rounded_rectangle([x0, y0, x1, y1], radius=4, fill=(4, 8, 22, 220), outline=(color[0], color[1], color[2], 125), width=1)
            draw.text((x0 + 5, y0 + 2), text, fill=color, font=f_lbl if important else f_small)

    # Order highlights so most important get prime label placement first
    key_plot_ids = {1, 17, 19, 21, 25, 26, 27, 29, 36, 40, 52}
    highlights = []
    for s in atlas["stars"]:
        if s["plot"] == 1:
            prio = 0
        elif s["diamond"] == 0 or s["black"] == 0:
            prio = 1
        elif s["plot"] in key_plot_ids:
            prio = 2
        elif s["diamond"] > 0 or s["black"] > 0:
            prio = 3
        elif s["category"] == "rainbow":
            prio = 4
        elif s["category"] == "krell":
            prio = 5
        elif s["category"] in ("plot", "faction"):
            prio = 6
        else:
            continue
        highlights.append((prio, s))
    highlights.sort(key=lambda t: (t[0], t[1]["idx"]))

    for prio, s in highlights:
        px, py = to_px(s["x"], s["y"])
        coord_short = f"{s['x'] / 10:.0f}:{s['y'] / 10:.0f}"
        if s["plot"] == 1:
            draw.ellipse([px - 14, py - 14, px + 14, py + 14], outline=(251, 191, 36, 255), width=3)
            draw.ellipse([px - 9, py - 9, px + 9, py + 9], outline=(254, 240, 138, 180), width=2)
            draw.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(254, 240, 138, 255))
            try_label(px, py, f"THE LANTERN ({s['x']/10:.1f}:{s['y']/10:.1f})", (254, 240, 138, 255), important=True)
        elif s["diamond"] >= 0:
            r = 12 if s["diamond"] == 0 else 8
            pts = [(px, py - r), (px + r, py), (px, py + r), (px - r, py)]
            draw.polygon(pts, fill=(8, 145, 178, 90), outline=(34, 211, 238, 255), width=3 if s["diamond"] == 0 else 2)
            draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(207, 250, 254, 255))
            lbl = f"DIAMOND #0 PRISM HULL ({s['x']/10:.1f}:{s['y']/10:.1f})" if s["diamond"] == 0 else f"Diamond #{s['diamond']} ({coord_short})"
            try_label(px, py, lbl, (103, 232, 249, 255), important=(s["diamond"] == 0))
        elif s["black"] >= 0:
            r = 12 if s["black"] == 0 else 8
            draw.ellipse([px - r, py - r, px + r, py + r], fill=(30, 10, 50, 200), outline=(192, 132, 252, 255), width=3 if s["black"] == 0 else 2)
            draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(5, 3, 12, 255), outline=(251, 191, 36, 255), width=1)
            lbl = f"BLACK #0 AEGIS HULL ({s['x']/10:.1f}:{s['y']/10:.1f})" if s["black"] == 0 else f"Black #{s['black']} ({coord_short})"
            try_label(px, py, lbl, (233, 213, 255, 255), important=(s["black"] == 0))
        elif s["category"] == "rainbow":
            draw.ellipse([px - 8, py - 8, px + 8, py + 8], outline=(251, 191, 36, 240), width=2)
            draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(254, 249, 195, 255))
            try_label(px, py, f"{s['shortLabel']} ({coord_short})", (253, 230, 138, 255), important=False)
        elif s["category"] == "krell":
            draw.rectangle([px - 6, py - 6, px + 6, py + 6], outline=(251, 146, 60, 235), width=2)
            draw.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(253, 186, 116, 255))
            try_label(px, py, f"{s['shortLabel']} ({coord_short})", (253, 186, 116, 255), important=False)
        else:
            imp = s["plot"] in key_plot_ids
            r = 9 if imp else 6
            draw.ellipse([px - r, py - r, px + r, py + r], outline=(52, 211, 153, 240), width=2 if imp else 1)
            draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(110, 231, 183, 255))
            if imp:
                try_label(px, py, f"{s['shortLabel']} ({s['x']/10:.1f}:{s['y']/10:.1f})", (110, 231, 183, 255), important=True)
            else:
                try_label(px, py, s["shortLabel"], (167, 243, 208, 220), important=False)

    # Right-Hand Gazetteer Sidebar (x = 1704..2370)
    sx = 1704
    sw = 666
    draw.rounded_rectangle([sx, my0, sx + sw, my0 + mh], radius=12, fill=(9, 14, 32, 245), outline=(56, 189, 248, 85), width=2)

    cy = my0 + 18

    def draw_section_header(title, col=(103, 232, 249, 255)):
        nonlocal cy
        draw.text((sx + 18, cy), title, fill=col, font=f_sec)
        cy += 22
        draw.line([sx + 18, cy, sx + sw - 18, cy], fill=(col[0], col[1], col[2], 70), width=1)
        cy += 10

    # 1. Legend
    draw_section_header("MAP LEGEND & RARE WORLD PAYOUTS", (253, 230, 138, 255))
    leg_rows = [
        ((251, 191, 36, 255), "The Lantern (Home Shipyard)", "Outfit, Drift Refinery, Hull Bay"),
        ((34, 211, 238, 255), "8 Prism-Diamond Worlds", "+750 Cr / +4,000 RU (#0 = Prism Hull)"),
        ((192, 132, 252, 255), "8 Obsidian Black Worlds", "+1,000 Cr / +5,500 RU (#0 = Aegis Hull)"),
        ((253, 224, 71, 255), "10 Rainbow Beacons", "+500 Cr / +2,500 RU (Lattice Forge)"),
        ((52, 211, 153, 255), "Story & Faction Hubs", "Main Quests, Witness Logs, Allies"),
        ((251, 146, 60, 255), "9 Trader Krell Haunts", "13 Tech Unlocks, Wraith Hull, Trade"),
        ((96, 165, 250, 255), "15 QuasiSpace Portals", "Instant cross-galaxy shortcut exits"),
        ((148, 163, 184, 255), "12 Static Frontier Stars", "Phantom Vindicator Hail + +1,200 RU salvage"),
    ]
    for col, title, desc in leg_rows:
        draw.ellipse([sx + 20, cy + 3, sx + 30, cy + 13], fill=col)
        draw.text((sx + 40, cy), title, fill=(241, 245, 249, 255), font=f_lbl)
        draw.text((sx + 286, cy + 1), desc, fill=(148, 163, 184, 255), font=f_small)
        cy += 23
    cy += 12

    # 2. Story Hubs
    draw_section_header("MAIN CAMPAIGN & FACTION HUBS (SEED 215908)", (110, 231, 183, 255))
    story_order = [1, 19, 21, 52, 36, 25, 27, 40, 26, 17, 29]
    by_plot = {s["plot"]: s for s in atlas["stars"] if s["plot"] > 0}
    for pid in story_order:
        s = by_plot.get(pid)
        if not s:
            continue
        draw.text((sx + 20, cy), f"{s['x']/10:5.1f} : {s['y']/10:5.1f}", fill=(253, 230, 138, 255), font=f_mono_b)
        draw.text((sx + 150, cy), f"{s['shortLabel']}", fill=(248, 250, 252, 255), font=f_lbl)
        draw.text((sx + 382, cy + 1), s["name"][:28], fill=(148, 163, 184, 255), font=f_small)
        cy += 22
    cy += 12

    # 3. Diamond Worlds (8)
    draw_section_header("8 PRISM-DIAMOND WORLDS (+750 Cr · +4,000 RU EACH)", (103, 232, 249, 255))
    diamonds = sorted([s for s in atlas["stars"] if s["diamond"] >= 0], key=lambda s: s["diamond"])
    for s in diamonds:
        tag = "★ PRISM HULL!" if s["diamond"] == 0 else s["region"].split()[0]
        draw.text((sx + 20, cy), f"#{s['diamond']}  {s['x']/10:5.1f} : {s['y']/10:5.1f}", fill=(103, 232, 249, 255), font=f_mono_b)
        draw.text((sx + 180, cy), s["name"][:24], fill=(241, 245, 249, 255), font=f_lbl if s["diamond"] == 0 else f_small)
        draw.text((sx + 440, cy), tag, fill=(254, 240, 138, 255) if s["diamond"] == 0 else (148, 163, 184, 255), font=f_lbl if s["diamond"] == 0 else f_small)
        cy += 21
    cy += 12

    # 4. Black Worlds (8)
    draw_section_header("8 OBSIDIAN BLACK WORLDS (+1,000 Cr · +5,500 RU EACH)", (233, 213, 255, 255))
    blacks = sorted([s for s in atlas["stars"] if s["black"] >= 0], key=lambda s: s["black"])
    for s in blacks:
        tag = "★ AEGIS HULL!" if s["black"] == 0 else s["region"].split()[0]
        draw.text((sx + 20, cy), f"#{s['black']}  {s['x']/10:5.1f} : {s['y']/10:5.1f}", fill=(233, 213, 255, 255), font=f_mono_b)
        draw.text((sx + 180, cy), s["name"][:24], fill=(241, 245, 249, 255), font=f_lbl if s["black"] == 0 else f_small)
        draw.text((sx + 440, cy), tag, fill=(254, 240, 138, 255) if s["black"] == 0 else (148, 163, 184, 255), font=f_lbl if s["black"] == 0 else f_small)
        cy += 21
    cy += 12

    # 5. Rainbow Worlds (10) in 2 columns
    draw_section_header("10 RAINBOW BEACONS (+500 Cr · +2,500 RU EACH)", (253, 230, 138, 255))
    rainbows = sorted([s for s in atlas["stars"] if s["category"] == "rainbow"], key=lambda s: s["plot"])
    for i in range(0, len(rainbows), 2):
        for col_idx in range(2):
            if i + col_idx >= len(rainbows):
                continue
            s = rainbows[i + col_idx]
            rx = sx + 20 + col_idx * 320
            draw.text((rx, cy), f"R{s['plot']-42} {s['x']/10:5.1f}:{s['y']/10:5.1f}", fill=(253, 230, 138, 255), font=f_mono)
            draw.text((rx + 128, cy), s["name"][:20], fill=(226, 232, 240, 255), font=f_small)
        cy += 21
    cy += 12

    # 6. Trader Krell Closest Haunts (first 4)
    draw_section_header("TRADER KRELL HAUNTS (BUY 13 TECH TIERS)", (253, 186, 116, 255))
    krells = sorted([s for s in atlas["stars"] if s["category"] == "krell"], key=lambda s: s["plot"])
    for i in range(0, min(6, len(krells)), 2):
        for col_idx in range(2):
            if i + col_idx >= len(krells):
                continue
            s = krells[i + col_idx]
            rx = sx + 20 + col_idx * 320
            draw.text((rx, cy), f"K{s['plot']-6} {s['x']/10:5.1f}:{s['y']/10:5.1f}", fill=(253, 186, 116, 255), font=f_mono)
            draw.text((rx + 128, cy), s["name"][:20], fill=(226, 232, 240, 255), font=f_small)
        cy += 21
    cy += 12

    # 7. Under-Space Finale Box
    draw.rounded_rectangle([sx + 18, cy, sx + sw - 18, my0 + mh - 16], radius=8, fill=(42, 10, 38, 240), outline=(244, 114, 182, 170), width=1)
    draw.text((sx + 30, cy + 10), "UNDER-SPACE ('BELOW') — ENDGAME COORDINATES", fill=(249, 168, 212, 255), font=f_sec)
    draw.text((sx + 30, cy + 36), "Tethers: Alpha 576.0:442.0 · Beta 424.0:448.0 · Gamma 500.0:390.0", fill=(226, 232, 240, 255), font=f_mono)
    draw.text((sx + 30, cy + 58), "Amber Sanctuary (Vael-Orr): 500.0 : 540.0", fill=(103, 232, 249, 255), font=f_mono)
    draw.text((sx + 30, cy + 80), "True Heart: 500.0 : 615.0  (4 Earned Finale Endings!)", fill=(254, 240, 138, 255), font=f_mono_b)
    draw.text((sx + 30, cy + 106), "Live-Synced Web Atlas: https://uqm-web-new.web.app/atlas.html", fill=(167, 243, 208, 255), font=f_small)

    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(OUT_PNG, "PNG", optimize=True)


def main():
    print("Booting WASM engine to extract live Seed 215908 Galaxy Atlas...")
    raw = dump_live_atlas_from_wasm()
    print(f"Extracted {len(raw.get('stars', []))} stars and {len(raw.get('portals', []))} portals.")
    assert len(raw.get("stars", [])) == 502, f"Expected 502 stars, got {len(raw.get('stars', []))}"

    atlas = enrich_atlas(raw)
    OUT_JSON.write_text(json.dumps(atlas, indent=2), encoding="utf-8")
    print(f"Wrote {OUT_JSON} ({OUT_JSON.stat().st_size / 1024:.1f} KB)")

    render_poster_png(atlas)
    print(f"Rendered {OUT_PNG} ({OUT_PNG.stat().st_size / 1024:.1f} KB)")

    # Print key highlights for WALKTHROUGH.md
    c = atlas["counts"]
    print(f"Counts: {json.dumps(c)}")
    for s in atlas["stars"]:
        if s["diamond"] == 0 or s["black"] == 0 or s["plot"] in (1, 17, 19, 21, 25, 26, 27, 29, 36, 40, 52):
            print(f"  {s['shortLabel']:26s} | {s['name']:24s} | {s['x']/10:5.1f} : {s['y']/10:5.1f} | {s['planets'][:3]}")


if __name__ == "__main__":
    main()
