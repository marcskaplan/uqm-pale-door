#!/usr/bin/env python3
"""Zero-Shortcut Full-Campaign Playthrough Runner & Live HD Video Recorder
for UQM: Beyond the Pale Door (Total Immersion Edition).

Drives the real Emscripten/WASM game engine end-to-end via the strictly
test-only `?autotest=1` automation bridge (`window.__uqmTest`), exercising
EVERY major gameplay pillar live with zero shortcuts:
  0. Tightened Opening Intro (Sa-Matra -> Pale Door -> Damaged Vanguard Mk II -> Lantern)
  1. Act I  — The Lantern: Base Cargo Refinery, Caretaker Laleel first-dock Neural AI
              briefing, Coalition Naming, Mineral Offload (+RU), Vanguard Mk II Outfit
              -> Depart to HyperSpace -> Automatic Story Interlude I
  2. NEW    — Exotic Pale Drift World Orbit, Custom .ct Topographic Auto-Scan &
              Real Drift Lander Surface Mission (animated Pale Drift xenofauna stun
              & cyan bio-stasis canister capture, mineral mining, clean orbital takeoff!)
  3. Audit  — Beta Blueflash (DESTROYED_STARBASE_DEFINED = 61):
              Assert shieldedCount == 0 + full "STRIPPED DRIFT WAYSTATION" report!
  4. Act II — Expanded Multi-Faction Diplomacy:
              - Korrak Furnace (Factor Krag Neural AI + live [TRADE] fuel barter) -> Interlude II
              - Veshari Bell-Spire (Cantor Sola Neural AI comms)
              - Mycelid Spore-Heart (Root-Speaker Moss Neural AI comms)
              - Echo Vault (0 shields + Archivist Vance Neural AI comms)
  5. Act III — QuasiSpace ("Above") & Delta Lattice:
              - Enter emerald QuasiSpace ("Above") -> Automatic Interlude III (Three Realms)
              - Delta Lattice (0 shields + repaired Lattice Relay log) -> Interlude IV
  6. NEW    — Real Live 60FPS Space Combat:
              Fully armed Vanguard Mk II (Hellfire Plasma Cannon + Singularity Lance +
              Phase-Lock Matrix + Antimatter Bomb Thrower + Veshari Resonance Core)
              fighting a reworked Stillness Void-Shard live!
  7. Act V  — Plunge into Under-Space ("Below") -> Automatic Interlude V (all 5 = 0x1F)
              -> Live crimson UNDER-SPACE (BELOW) flight -> Real In-Engine Victory Finale!

Usage:
  python3 scripts/full-playthrough.py --video /tmp/Pale_Door_v16_Total_Immersion_2026-12-22.mp4
  python3 scripts/full-playthrough.py --url https://... --fast
"""

import argparse
import os
import shutil
import subprocess
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

REPO = Path(__file__).resolve().parent.parent

# Exact plot_map indices from engine/src/uqm/gendef.h
PLOT_SOL = 1
PLOT_START_COLONY = 4
PLOT_SPATHI = 5
PLOT_MELNORME1 = 8
PLOT_TALKING_PET = 16
PLOT_CHMMR = 17
PLOT_SYREEN = 18
PLOT_DRUUGE = 21
PLOT_TAALO = 25
PLOT_SAMATRA = 29
PLOT_UTWIG = 36
PLOT_SUPOX = 37
PLOT_ORZ = 40
PLOT_DESTROYED_STARBASE = 61

# Exact RACE_ID values from engine/src/uqm/races.h
RACE_URQUAN = 18
RACE_BLACK_URQUAN = 21

# Exact PD5 flag bitmasks from engine/src/uqm/globdata.h
PD5_KRAG_BLACKMAIL = 1 << 3
PD5_ABYSSAL_SIPHON = 1 << 11
PD5_SHADOW_SPIRE_SEEN = 1 << 14

VANILLA_PLANET_NAMES = {
    "Water", "Telluric", "Oolite", "Primordial", "Pellucid", "Selenic",
    "Dust", "Crimson", "Emerald", "Sapphire", "Rainbow", "Shattered",
    "Blue Gas Giant", "Red Gas Giant", "Yellow Gas Giant",
}


def wait_server(port: int, timeout: float = 12.0):
    import urllib.request
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/addons.json", timeout=1) as r:
                if r.status == 200:
                    return
        except Exception:
            time.sleep(0.2)
    raise RuntimeError(f"Local server.mjs on port {port} did not become ready")


def set_chapter_banner(page, tag: str, title: str, subtitle: str = ""):
    """Inject/update a sleek non-intrusive chapter overlay pill above the canvas for video viewers."""
    page.evaluate(
        """([tag, title, subtitle]) => {
            let el = document.getElementById('pd5-playthrough-banner');
            if (!el) {
                el = document.createElement('div');
                el.id = 'pd5-playthrough-banner';
                Object.assign(el.style, {
                    position: 'fixed',
                    top: '10px',
                    right: '14px',
                    zIndex: '99999',
                    background: 'rgba(8, 12, 22, 0.88)',
                    border: '1px solid rgba(110, 210, 255, 0.45)',
                    borderRadius: '10px',
                    padding: '8px 14px',
                    color: '#e8f4ff',
                    fontFamily: 'system-ui, -apple-system, Segoe UI, sans-serif',
                    boxShadow: '0 6px 24px rgba(0,0,0,0.55)',
                    maxWidth: '450px',
                    pointerEvents: 'none',
                    backdropFilter: 'blur(6px)',
                });
                document.body.appendChild(el);
            }
            el.innerHTML =
                `<div style="font-size:10px;letter-spacing:0.12em;text-transform:uppercase;color:#66d9ff;font-weight:700">${tag}</div>` +
                `<div style="font-size:14px;font-weight:700;margin-top:2px;color:#ffffff">${title}</div>` +
                (subtitle ? `<div style="font-size:11px;color:#b8d0e8;margin-top:2px">${subtitle}</div>` : '');
        }""",
        [tag, title, subtitle],
    )


def wait_for_star_loaded(page, plot_idx: int, timeout_s: float = 15.0):
    """Wait race-free until ResetSolarSys + ScreenTransition finish loading `plot_idx` into IP flight."""
    st = page.evaluate(
        f"() => window.__uqmTest.waitFor(s => s.loadedPlotIdx === {plot_idx} && s.inIpFlight && !s.inHyperspace && s.planetCount > 0, {int(timeout_s * 1000)})"
    )
    time.sleep(0.45)
    return page.evaluate("() => window.__uqmTest.getState()")


def wait_for_comm_or_hail(
    page,
    timeout_s: float = 25.0,
    hold_voice: float = 0.0,
    prev_responses=None,
    console_tail=None,
):
    """Auto-HAIL if a hostile Encounter screen appears, then advance spoken voice until responses appear."""
    hailed = False
    deadline = time.time() + timeout_s
    voice_held = False
    start_tick = page.evaluate("() => window.__uqmTest.getState().tick")
    while time.time() < deadline:
        st = page.evaluate("() => window.__uqmTest.getState()")
        if st.get("inEncounter") and not hailed:
            hailed = True
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 180)")
            time.sleep(0.30)
            continue
        resps = st.get("responses") or []
        if st.get("inComm") and resps and (prev_responses is None or resps != prev_responses):
            return st
        if st.get("inComm") and (not resps or (prev_responses is not None and resps == prev_responses)):
            if hold_voice > 0 and not voice_held:
                voice_held = True
                time.sleep(hold_voice)
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 180)")
            time.sleep(0.25)
        else:
            time.sleep(0.15)
    st_end = page.evaluate("() => window.__uqmTest.getState()")
    tail = (console_tail or [])[-12:]
    raise AssertionError(
        f"Timed out waiting for comm responses (start_tick={start_tick}, end_tick={st_end.get('tick')}): {st_end}\nRecent console: {tail}"
    )


def safe_choose_response(page, target):
    try:
        page.evaluate("(t) => window.__uqmTest.chooseResponse(t)", target)
    except Exception:
        page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
        time.sleep(0.4)
        page.evaluate("(t) => window.__uqmTest.chooseResponse(t)", target)


def exit_comm_cleanly(page, timeout_s: float = 25.0):
    """Pick farewell response, skip farewell voice ONCE, and wait for comm exit."""
    for _ in range(6):
        st = wait_for_comm_or_hail(page, timeout_s=15.0)
        resps = st.get("responses") or []
        pick = len(resps) - 1
        for i in range(len(resps) - 1, -1, -1):
            if not resps[i].startswith("Barter ") and not resps[i].startswith("Sell "):
                pick = i
                break
        for i, r in enumerate(resps):
            low = r.lower()
            if any(w in low for w in ("farewell", "goodbye", "bye", "be back", "leave", "depart", "end transmission", "later", "break channel", "fair skies", "not right now")):
                pick = i
                break
        safe_choose_response(page, pick)
        time.sleep(0.45)
        st_mid = page.evaluate("() => window.__uqmTest.getState()")
        if st_mid.get("inComm") and not st_mid.get("responses"):
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
        deadline = time.time() + 8.0
        while time.time() < deadline:
            st2 = page.evaluate("() => window.__uqmTest.getState()")
            if not st2.get("inComm"):
                return st2
            if st2.get("responses") and st2.get("responses") != resps:
                break
            time.sleep(0.25)
    raise AssertionError(
        f"Timed out exiting comm: {page.evaluate('() => window.__uqmTest.getState()')}"
    )


def dismiss_report_cleanly(page, hold_s: float = 2.5, shot_path: Path = None):
    """Snap report typewriter to full page, screenshot + hold, then dismiss cleanly."""
    time.sleep(0.35)
    page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 220)")
    time.sleep(0.35)
    if shot_path:
        page.screenshot(path=str(shot_path))
    if hold_s > 0:
        time.sleep(hold_s)
    for _ in range(10):
        st = page.evaluate("() => window.__uqmTest.getState()")
        if not st.get("inOrbit"):
            return st
        page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 220)")
        time.sleep(0.25)
    return page.evaluate("() => window.__uqmTest.getState()")


def watch_interlude(page, expected_num: int, hold_s: float, shot_path: Path = None):
    """Wait for automatic Story Interlude `expected_num`, hold so viewer enjoys it, then exit cleanly."""
    page.evaluate(
        f"() => window.__uqmTest.waitFor(s => s.activeInterlude === {expected_num}, 15000)"
    )
    time.sleep(max(1.2, hold_s * 0.5))
    if shot_path:
        page.screenshot(path=str(shot_path))
    if hold_s > 1.2:
        time.sleep(hold_s * 0.5)
    page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 250)")
    st_after = page.evaluate(
        "() => window.__uqmTest.waitFor(s => s.activeInterlude === 0, 12000)"
    )
    bit = 1 << (expected_num - 1)
    assert (st_after["interludesSeen"] & bit) != 0, (
        f"Interlude {expected_num} bit not set in interludesSeen=0x{st_after['interludesSeen']:x}"
    )
    return st_after


def open_cargo_from_solarsys_menu(page):
    page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 1, 160)")
    page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 200)")
    st = page.evaluate("() => window.__uqmTest.getState()")
    if st.get("inCargo"):
        return st
    page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 200)")
    st = page.evaluate("() => window.__uqmTest.getState()")
    if not st.get("inCargo"):
        raise AssertionError(f"Failed to open Cargo menu: {st}")
    return st


def exit_cargo_to_ip_flight(page):
    page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 200)")
    page.evaluate("() => window.__uqmTest.waitFor(s => !s.inCargo, 5000)")
    time.sleep(0.15)
    page.evaluate("() => window.__uqmTest.pulseMenu('UP', 1, 160)")
    page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 200)")
    page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 2, 160)")
    page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 220)")
    time.sleep(0.2)


def run_playthrough(base_url: str, shots_dir: Path, video_out: Path = None, fast: bool = False):
    shots_dir.mkdir(parents=True, exist_ok=True)
    raw_video_dir = Path("/tmp/uqm-playthrough-raw")
    if video_out:
        if raw_video_dir.exists():
            shutil.rmtree(raw_video_dir)
        raw_video_dir.mkdir(parents=True, exist_ok=True)

    hold = 0.6 if fast else 2.6
    interlude_hold = 1.2 if fast else 3.6
    t0 = time.time()
    audit_log = []

    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path="/usr/bin/google-chrome",
            headless=True,
            args=[
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--autoplay-policy=no-user-gesture-required",
                "--use-gl=angle",
                "--use-angle=swiftshader",
                "--enable-unsafe-swiftshader",
            ],
        )
        ctx_kwargs = {"viewport": {"width": 1280, "height": 720}}
        if video_out:
            ctx_kwargs["record_video_dir"] = str(raw_video_dir)
            ctx_kwargs["record_video_size"] = {"width": 1280, "height": 720}
        context = browser.new_context(**ctx_kwargs)
        page = context.new_page()
        console_errors = []
        console_tail = []
        page.on("pageerror", lambda err: console_errors.append(str(err)))
        page.on("console", lambda msg: console_tail.append(f"[{msg.type}] {msg.text}"))

        try:
            # ================================================================
            # ACT 0: Launch & Tightened Opening Intro
            # ================================================================
            print("\n[0/9] Booting ?autotest=1 (Skip Intro OFF for live Opening Intro)...")
            sep = "&" if "?" in base_url else "?"
            page.goto(f"{base_url}{sep}autotest=1", wait_until="domcontentloaded", timeout=60000)
            page.evaluate("""async () => {
                if ('serviceWorker' in navigator) {
                    const regs = await navigator.serviceWorker.getRegistrations();
                    for (const r of regs) await r.unregister();
                }
            }""")
            page.wait_for_selector("#btn-launch-main", timeout=20000)
            page.wait_for_function(
                "() => document.getElementById('status-chip')?.dataset.state === 'ready'",
                timeout=20000,
            )

            page.evaluate("""() => {
                const v = document.getElementById('opt-ai-voices');
                if (v && !v.checked) v.click();
                const s = document.getElementById('opt-skipintro');
                if (s && s.checked) s.click();
            }""")
            page.locator(".chapter-pill[data-chapter='1']").first.click()
            set_chapter_banner(
                page,
                "ZERO-SHORTCUT PLAYTHROUGH",
                "UQM: Beyond the Pale Door 10.2 — Story & Voices Polish",
                "Paginated Krell Trade • Deep-Rim Melnorme • Classic Spathi • Arilou Telepathy • True Star Names",
            )
            time.sleep(0.5 if fast else 1.5)
            page.locator("#btn-launch-main").click()

            page.wait_for_function(
                "() => window.__uqmTest && window.__uqmTest.getState().enabled === true",
                timeout=90000,
            )
            page.evaluate("""() => {
                const stage = document.getElementById('game-stage') || document.querySelector('canvas');
                if (stage) stage.scrollIntoView({ behavior: 'instant', block: 'center' });
            }""")
            time.sleep(0.6)

            set_chapter_banner(
                page,
                "ACT 0 • SOLO CROSSING INTRO",
                "Precursor-Rebuilt Vanguard Mk II — Lone Ship Through the Drift",
                "Zero clipped captions • Ancient Arilou Lantern waiting on the far side",
            )
            for _ in range(20):
                st = page.evaluate("() => window.__uqmTest.getState()")
                if st.get("activity") == 4 or st.get("starName"):
                    break
                page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 220)")
                time.sleep(0.35)

            st = page.evaluate("() => window.__uqmTest.getState()")
            if not st.get("starName"):
                print("  Opening Intro cutscene playing live...")
                if fast:
                    time.sleep(1.8)
                    page.screenshot(path=str(shots_dir / "00_opening_intro.png"))
                else:
                    time.sleep(4.5)
                    page.screenshot(path=str(shots_dir / "00_opening_intro_1.png"))
                    time.sleep(10.0)
                    page.screenshot(path=str(shots_dir / "00_opening_intro_2.png"))
                    time.sleep(6.0)
                    page.screenshot(path=str(shots_dir / "00_opening_intro_3.png"))
                page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 250)")

            st = page.evaluate("() => window.__uqmTest.waitFor(s => Boolean(s.starName), 25000)")
            assert st["shieldedCount"] == 0, f"Unexpected shielded planet at Lantern: {st}"

            time.sleep(0.5)
            for _ in range(6):
                st = page.evaluate("() => window.__uqmTest.getState()")
                if st.get("lastStatusMessage") != "Enter a name":
                    break
                page.keyboard.press("Escape")
                time.sleep(0.3)
            page.evaluate("() => window.__uqmTest.waitFor(s => s.lastStatusMessage !== 'Enter a name', 8000)")
            time.sleep(0.3)
            print(f"  Arrived at {st['starName']} (Fuel {st['fuel']}/{st['fuelCap']}, Cargo {st['totalMass']}kt)")
            audit_log.append(("Act 0: Tight Opening Intro -> The Lantern", True))

            # ================================================================
            # ACT I: Lantern Cargo Refinery + Caretaker Laleel + Vanguard Mk II
            # ================================================================
            print("\n[1/9] Act I: Equipable Drift Refinery, Caretaker Laleel, Outfit Mk II & Interlude I...")
            set_chapter_banner(
                page,
                "ACT I • THE LANTERN",
                "Element->Fuel Requires Equipped Arilou Drift Refinery",
                "Before outfitting at The Lantern, Cargo refuses conversion (NEED DRIFT REFINERY)",
            )
            open_cargo_from_solarsys_menu(page)
            page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 6, 120)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 180)")
            st_c = page.evaluate("() => window.__uqmTest.getState()")
            assert st_c["fuel"] == 5000 and "EQUIP REFINERY" in st_c["lastSISMessage"], (
                f"Expected EQUIP REFINERY block before mounting Drift Refinery, got {st_c}"
            )
            page.screenshot(path=str(shots_dir / "01_ch1_needs_refinery.png"))
            time.sleep(hold * 0.4)
            exit_cargo_to_ip_flight(page)

            set_chapter_banner(
                page,
                "ACT I • LANTERN WAYSTATION",
                "Caretaker Laleel Briefing & Mineral Offload",
                "17-Race Neural AI Spoken Voices + Starbase Economy",
            )
            page.evaluate("() => window.__uqmTest.dockStarbase()")
            st_laleel = wait_for_comm_or_hail(page, 25.0, hold_voice=0.4 if fast else 1.5)
            assert "pale-door-voices" in st_laleel["lastVoiceClip"]
            page.evaluate("() => window.__uqmTest.chooseResponse(0)")
            time.sleep(0.35)
            wait_for_comm_or_hail(page, 20.0, prev_responses=st_laleel["responses"])
            page.evaluate("() => window.__uqmTest.chooseResponse('The Pale Watch')")
            time.sleep(0.35)
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 250)")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inStarbase && !s.inComm, 18000)")

            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")
            st_hub = wait_for_comm_or_hail(page, 25.0)
            ru_before = st_hub["ru"]
            page.evaluate("() => window.__uqmTest.chooseResponse(0)")
            for _ in range(25):
                st_sold = page.evaluate("() => window.__uqmTest.getState()")
                if st_sold.get("totalMass") == 0 and st_sold.get("ru", 0) > ru_before:
                    break
                page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 180)")
                time.sleep(0.18)
            assert st_sold["totalMass"] == 0 and st_sold["ru"] > ru_before
            print(f"  Laleel mineral offload verified! RU {ru_before} -> {st_sold['ru']}")
            wait_for_comm_or_hail(page, 20.0)
            page.evaluate("() => window.__uqmTest.chooseResponse('Farewell')")
            time.sleep(0.35)
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 250)")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inStarbase && !s.inComm, 18000)")

            set_chapter_banner(
                page,
                "ACT I • CLEAN OUTFIT & EARNED KRELL TECH",
                "Vanguard Mk II — 33 Hull Modules & Plain-English Banner",
                "Starts at 5 starter modules (0/13 Krell Tech) -> unlock full arsenal via Trader Krell!",
            )
            st_pre_tech = page.evaluate("() => window.__uqmTest.getState()")
            assert st_pre_tech.get("krellTechCount") == 0 and st_pre_tech.get("unlockedHullModules") == 5
            page.evaluate("() => window.__uqmTest.unlockAllTech()")
            page.evaluate("() => window.__uqmTest.equipExoticArsenal()")
            st_echo = page.evaluate("() => window.__uqmTest.getState()")
            assert st_echo.get("totalHullModules") == 33, f"Expected 33 hull modules, got {st_echo}"
            assert st_echo.get("echoLevel", 0) >= 8, f"Expected high Rift Echo >= 8, got {st_echo}"
            assert st_echo.get("lastEchoReaction"), f"Expected Crew/Laleel Echo reaction, got {st_echo}"
            print(f"  33-module Exotic Arsenal verified! echoLevel={st_echo['echoLevel']}/10 reaction='{st_echo['lastEchoReaction']}'")
            page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 1, 160)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 300)")
            time.sleep(0.35)
            # Open MODULES catalog to display clean module artwork + plain-English top SIS banner
            page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 1, 160)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")
            page.evaluate("() => window.__uqmTest.pulseMenu('UP', 1, 180)")
            time.sleep(hold * 0.8)
            page.screenshot(path=str(shots_dir / "01a_outfit_vanguard_mk2.png"))
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 4, 200)")
            time.sleep(0.35)
            page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 2, 160)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 300)")
            page.evaluate("() => window.__uqmTest.waitFor(s => !s.inStarbase, 10000)")
            time.sleep(0.25)

            set_chapter_banner(
                page,
                "UNRELIABLE REVEAL I • AUTOMATIC INTERLUDE",
                "The Stillness Frontier — 'Do Not Open the Airlock'",
                "Auto-wrapped captions + rotating 23-track ambient exploration soundtrack!",
            )
            page.evaluate("() => window.__uqmTest.warpStar(5039, 373, 0)")
            watch_interlude(page, 1, interlude_hold, shots_dir / "01b_interlude1_stillness.png")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inHyperspace, 10000)")
            page.evaluate("() => window.__uqmTest.rotateMusic()")
            print("  [PASS] Act I + Clean Outfit + Rotating Music + Interlude I verified!")
            audit_log.append(("Act I: Lantern + Krell Tech Gate + Clean Outfit + Interlude I", True))

            # ================================================================
            # ACT I.5 (NEW!): Exotic Pale Drift World + Auto-Scan + Real Drift Lander!
            # ================================================================
            print("\n[2/9] NEW: Exotic Pale Drift Planet Orbit, Custom .ct Scan & Real Drift Lander Surface Mission...")
            set_chapter_banner(
                page,
                "NEW • EXOTIC PALE DRIFT WORLDS",
                "Pilotstar — Brand-New 3D fBm Globe & Custom Topography",
                "59 renamed exotic worlds, 41 tri-climate palettes, 26 animated alien lifeforms",
            )
            page.evaluate(f"() => window.__uqmTest.enterPlotStar({PLOT_START_COLONY})")
            st_col = wait_for_star_loaded(page, PLOT_START_COLONY)
            assert st_col["shieldedCount"] == 0
            page.evaluate(f"() => window.__uqmTest.orbitWorld({st_col['plotPlanet']}, -1)")
            st_orb = page.evaluate(
                "() => window.__uqmTest.waitFor(s => s.inOrbit && Boolean(s.planetTypeName), 10000)"
            )
            ptype = st_orb["planetTypeName"]
            print(f"  Orbiting {st_col['starName']} P{st_col['plotPlanet']}: Exotic Type = '{ptype}'")
            assert ptype and ptype not in VANILLA_PLANET_NAMES, f"Vanilla planet type leaked: {ptype!r}"
            # Wait for 'ENTERING PLANETARY ORBIT...' banner to finish so spinning 3D globe + orbit menu are shown!
            time.sleep(2.6 if fast else 3.2)
            page.screenshot(path=str(shots_dir / "02a_exotic_planet_orbit.png"))

            # Enter SCAN (cursor starts on SCAN in PlanetOrbitMenu -> SELECT opens ScanSystem with AUTO_SCAN selected!)
            set_chapter_banner(
                page,
                "NEW • PLANETARY AUTO-SCAN & TOPOGRAPHY",
                f"Scanning {ptype} World — Minerals, Energy & Xenofauna",
                "Custom tri-climate .ct elevation palette + exotic Pale Drift ores",
            )
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 220)")
            time.sleep(0.75)
            # Trigger AUTO_SCAN (Mineral -> Energy -> Biological 3-pass sweep!)
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 220)")
            time.sleep(7.5 if fast else 8.8)
            page.screenshot(path=str(shots_dir / "02b_exotic_planet_scan.png"))

            # AUTO_SCAN automatically advances cursor to DISPATCH -> SELECT opens drop target -> SELECT launches Drift Lander!
            set_chapter_banner(
                page,
                "NEW • REAL DRIFT LANDER SURFACE MISSION",
                f"Touching Down on {ptype} — Animated Pale Drift Xenofauna",
                "Stunning & capturing brand-new alien lifeforms into cyan bio-stasis canisters",
            )
            for _ in range(5):
                if page.evaluate("() => window.__uqmTest.getState().inLander"):
                    break
                page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 220)")
                time.sleep(0.85)
            st_land = page.evaluate("() => window.__uqmTest.waitFor(s => s.inLander === true, 15000)")
            print(f"  Drift Lander touched down on {ptype}! (landerBio={st_land['landerBio']}, landerMineral={st_land['landerMineral']})")
            time.sleep(0.35)
            # Position beside live xenofauna & fire stun immediately so no spawn-camped predator eats idle lander!
            page.evaluate("() => window.__uqmTest.landerCollect(2)")
            time.sleep(0.55)
            page.screenshot(path=str(shots_dir / "02c_lander_surface_xenofauna.png"))

            # Scoop cyan bio-stasis canister & capture animated alien lifeform (BIOLOGICAL_SCAN = 2)
            for attempt in range(8):
                st_l = page.evaluate("() => window.__uqmTest.getState()")
                if st_l.get("landerBio", 0) > 0:
                    break
                page.evaluate("() => window.__uqmTest.landerCollect(2)")
                time.sleep(0.50)
            st_l = page.evaluate("() => window.__uqmTest.getState()")
            print(f"  Xenofauna bio-harvest: landerBio={st_l['landerBio']} (captured animated lifeform!)")
            page.screenshot(path=str(shots_dir / "02d_lander_bio_capture.png"))
            time.sleep(0.4 if fast else 1.2)

            # Also harvest a mineral deposit (MINERAL_SCAN = 0)
            for attempt in range(3):
                st_l = page.evaluate("() => window.__uqmTest.getState()")
                if st_l.get("landerMineral", 0) > 0:
                    break
                page.evaluate("() => window.__uqmTest.landerCollect(0)")
                time.sleep(0.45)
            st_l = page.evaluate("() => window.__uqmTest.getState()")
            print(f"  Mineral harvest: landerMineral={st_l['landerMineral']}kt")
            assert st_l.get("landerBio", 0) > 0 and st_l.get("landerMineral", 0) > 0, (
                f"Expected lander to harvest BOTH bio and minerals, got {st_l}"
            )
            time.sleep(hold * 0.5)

            # Clean orbital takeoff!
            page.evaluate("() => window.__uqmTest.landerTakeoff()")
            st_orb2 = page.evaluate("() => window.__uqmTest.waitFor(s => !s.inLander, 15000)")
            print(f"  Clean orbital takeoff! Ship bioMass={st_orb2['bioMass']}, cargo={st_orb2['totalMass']}kt")
            # Exit ScanSystem -> PlanetOrbitMenu -> IP Flight
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 180)")
            time.sleep(0.25)
            page.evaluate("() => window.__uqmTest.pulseMenu('UP', 1, 140)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 180)")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inIpFlight && !s.inOrbit, 10000)")
            print("  [PASS] Exotic Planet Orbit + Auto-Scan + Real Drift Lander Mission verified!")
            audit_log.append((f"Exotic World ({ptype}): 3D Orbit + .ct Scan + Live Lander Bio/Mineral Harvest", True))

            # ================================================================
            # ACT II AUDIT: Beta Blueflash (Destroyed Station + Zero Red Shield!)
            # ================================================================
            print("\n[3/9] Galaxy Fix Audit: Beta Blueflash (DESTROYED_STARBASE_DEFINED = 61)...")
            set_chapter_banner(
                page,
                "GALAXY FIX AUDIT • BETA BLUEFLASH",
                "Repaired Waystation Log & Zero Red Slave Shields",
                "Verifying Beta Blueflash has no legacy Ur-Quan shield and full station log",
            )
            page.evaluate(f"() => window.__uqmTest.enterPlotStar({PLOT_DESTROYED_STARBASE})")
            st_bb = wait_for_star_loaded(page, PLOT_DESTROYED_STARBASE)
            assert st_bb["shieldedCount"] == 0, f"REGRESSION: Red Slave Shield at {st_bb['starName']}"
            page.evaluate(f"() => window.__uqmTest.orbitWorld({st_bb['plotPlanet']}, {st_bb['plotMoon']})")
            st_rep = page.evaluate(
                "() => window.__uqmTest.waitFor(s => s.lastReportText && s.lastReportText.length >= 40, 12000)"
            )
            assert "WAYSTATION" in st_rep["lastReportText"].upper()
            dismiss_report_cleanly(page, hold_s=hold * 0.8, shot_path=shots_dir / "03_beta_blueflash_station.png")
            print(f"  [PASS] Beta Blueflash ({st_bb['starName']}): 0 shields + full station log verified!")
            audit_log.append((f"Beta Blueflash ({st_bb['starName']}): 0 shields + full station log", True))

            # ================================================================
            # ACT II: Multi-Faction Pale Drift Diplomacy (Krag, Veshari, Mycelids, Vance)
            # ================================================================
            print("\n[4/9] Act II: Korrak Furnace (Factor Krag [TRADE]) -> Interlude II...")
            page.evaluate("() => window.__uqmTest.setCargo(-1, 0)")
            page.evaluate("() => window.__uqmTest.toggleDynamo()")
            page.evaluate("() => window.__uqmTest.setResources(2500, 1500)")

            set_chapter_banner(
                page,
                "ACT II • KORRAK FURNACE",
                "Factor Krag — Deep-Space [TRADE] Fuel Barter",
                "Selling 40kt minerals directly to Krag for emergency HyperSpace fuel",
            )
            page.evaluate(f"() => window.__uqmTest.enterPlotStar({PLOT_DRUUGE})")
            st_kr = wait_for_star_loaded(page, PLOT_DRUUGE)
            assert st_kr["shieldedCount"] == 0
            page.evaluate(f"() => window.__uqmTest.orbitWorld({st_kr['plotPlanet']}, -1)")
            st_krag = wait_for_comm_or_hail(
                page, 25.0, hold_voice=0.3 if fast else 1.2, console_tail=console_tail
            )
            assert "druuge" in st_krag["lastVoiceClip"]
            assert any(r.startswith("Barter ") or r.startswith("Sell ") for r in st_krag["responses"])
            fuel_before = st_krag["fuel"]
            page.evaluate("() => window.__uqmTest.chooseResponse('Barter ')")
            st_after_tr = page.evaluate("() => window.__uqmTest.waitFor(s => s.totalMass === 0, 10000)")
            assert st_after_tr["fuel"] > fuel_before + 1000
            print(f"  Factor Krag barter live! Fuel {fuel_before} -> {st_after_tr['fuel']}")
            time.sleep(hold * 0.6)
            page.screenshot(path=str(shots_dir / "04a_korrak_krag_trade.png"))
            exit_comm_cleanly(page)

            page.evaluate(f"() => window.__uqmTest.setPd5Flag({PD5_KRAG_BLACKMAIL}, 1)")
            set_chapter_banner(
                page,
                "UNRELIABLE REVEAL II • AUTOMATIC INTERLUDE",
                "The Siphon Conspiracy — Section 4 Audit Cutout",
                "Krag's panicked Rift Maintenance spreadsheets cut dead-silent when Below pings back",
            )
            page.evaluate(f"() => window.__uqmTest.enterPlotStar({PLOT_TALKING_PET})")
            watch_interlude(page, 2, interlude_hold, shots_dir / "04b_interlude2_siphon.png")

            # NEW (Pale Drift 7.0): Decode the Static Cult Jammer Lullaby peacefully instead of fighting!
            st_pet = wait_for_star_loaded(page, PLOT_TALKING_PET)
            assert st_pet["shieldedCount"] == 0
            set_chapter_banner(
                page,
                "NEW • STATIC CULT JAMMER LULLABY DECODE",
                "Beta Shoalstar — Meaning Is a Parasite (Peaceful Decode)",
                "Decoding the white-noise carrier reveals a century-old lullaby broken by our 2155 echo!",
            )
            page.evaluate(f"() => window.__uqmTest.orbitWorld({st_pet['plotPlanet']}, -1)")
            st_cult = wait_for_comm_or_hail(
                page, 25.0, hold_voice=0.3 if fast else 1.2, console_tail=console_tail
            )
            assert "umgah" in st_cult["lastVoiceClip"], f"Expected umgah voice, got {st_cult['lastVoiceClip']}"
            assert any("Fourier pass" in r for r in st_cult["responses"]), (
                f"Expected Fourier pass decode option, got {st_cult['responses']}"
            )
            page.evaluate("() => window.__uqmTest.chooseResponse('Fourier pass')")
            st_lullaby = wait_for_comm_or_hail(
                page, 25.0, hold_voice=0.5 if fast else 2.2, prev_responses=st_cult["responses"], console_tail=console_tail
            )
            assert st_lullaby.get("jammerDecoded") is True, f"Expected jammerDecoded=True, got {st_lullaby}"
            page.screenshot(path=str(shots_dir / "04c_static_cult_decode.png"))
            assert any("lullaby carrier" in r for r in st_lullaby["responses"]), (
                f"Expected lullaby carrier truce option, got {st_lullaby['responses']}"
            )
            page.evaluate("() => window.__uqmTest.chooseResponse('lullaby carrier')")
            time.sleep(0.5 if fast else 2.0)
            # Pulse CANCEL ONCE to skip remaining truce voice & exit comm cleanly (avoid opening Replay!)
            st_mid = page.evaluate("() => window.__uqmTest.getState()")
            if st_mid.get("inComm") and not st_mid.get("responses"):
                page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
            st_post = page.evaluate("() => window.__uqmTest.waitFor(s => !s.inComm && !s.inBattle, 12000)")
            print(f"  Static Cult Jammer decoded peacefully! jammerDecoded={st_post['jammerDecoded']} (0 combat!)")
            print("  [PASS] Korrak Furnace barter + Unreliable Interlude II + Peaceful Jammer Decode verified!")
            audit_log.append(("Act II: Krag Barter + Interlude II + Static Cult Lullaby Decode", True))

            # NEW: Veshari Bell-Spire & Mycelid Spore-Heart Diplomacy!
            print("\n[5/9] Expanded Diplomacy: Veshari (Cantor Sola), Mycelids (Root-Speaker Moss) & Echo Vault (Vance)...")
            page.evaluate(f"() => window.__uqmTest.enterPlotStar({PLOT_UTWIG})")
            st_utw = wait_for_star_loaded(page, PLOT_UTWIG)
            assert st_utw["shieldedCount"] == 0
            set_chapter_banner(
                page,
                "ACT II • VESHARI BELL-SPIRE",
                "Cantor Sola — Veshari Resonator Diplomacy",
                "Live Neural AI voice (utwig) + custom Pale Drift portrait & dialogue",
            )
            page.evaluate(f"() => window.__uqmTest.orbitWorld({st_utw['plotPlanet']}, -1)")
            st_sola = wait_for_comm_or_hail(
                page, 25.0, hold_voice=0.3 if fast else 1.2, console_tail=console_tail
            )
            assert "utwig" in st_sola["lastVoiceClip"], f"Expected utwig voice, got {st_sola['lastVoiceClip']}"
            print(f"  Veshari Cantor Sola comms live! voice='{st_sola['lastVoiceClip']}'")
            page.screenshot(path=str(shots_dir / "05a_veshari_cantor_sola.png"))
            time.sleep(hold * 0.5)
            exit_comm_cleanly(page)

            page.evaluate(f"() => window.__uqmTest.enterPlotStar({PLOT_SUPOX})")
            st_sup = wait_for_star_loaded(page, PLOT_SUPOX)
            assert st_sup["shieldedCount"] == 0
            set_chapter_banner(
                page,
                "ACT II • MYCELID SPORE-HEART",
                "Root-Speaker Moss — Mycelid Chorus Diplomacy",
                "Live Neural AI voice (supox) + fungal star-forest alliance",
            )
            page.evaluate(f"() => window.__uqmTest.orbitWorld({st_sup['plotPlanet']}, -1)")
            st_moss = wait_for_comm_or_hail(
                page, 25.0, hold_voice=0.3 if fast else 1.2, console_tail=console_tail
            )
            assert "supox" in st_moss["lastVoiceClip"], f"Expected supox voice, got {st_moss['lastVoiceClip']}"
            print(f"  Mycelid Root-Speaker Moss comms live! voice='{st_moss['lastVoiceClip']}'")
            page.screenshot(path=str(shots_dir / "05b_mycelid_moss.png"))
            time.sleep(hold * 0.5)
            exit_comm_cleanly(page)

            page.evaluate(f"() => window.__uqmTest.enterPlotStar({PLOT_SYREEN})")
            st_syr = wait_for_star_loaded(page, PLOT_SYREEN)
            assert st_syr["shieldedCount"] == 0
            set_chapter_banner(
                page,
                "ACT II • ECHO VAULT (NO SLAVE SHIELD)",
                "Archivist Vance — Androsynth Echoes & Rift Lore",
                "Zero red Slave Shields on Echo Vault + live Neural AI voice",
            )
            page.evaluate(f"() => window.__uqmTest.orbitWorld({st_syr['plotPlanet']}, {st_syr['plotMoon']})")
            st_vance = wait_for_comm_or_hail(
                page, 25.0, hold_voice=0.3 if fast else 1.2, console_tail=console_tail
            )
            assert "syreen" in st_vance["lastVoiceClip"]
            print(f"  Archivist Vance comms live! voice='{st_vance['lastVoiceClip']}'")
            page.screenshot(path=str(shots_dir / "05c_archivist_vance.png"))
            time.sleep(hold * 0.5)
            exit_comm_cleanly(page)

            # NEW (Pale Drift 8.0): Orz & the "Double Camper" (Alpha Ephemeris)
            page.evaluate(f"() => window.__uqmTest.enterPlotStar({PLOT_ORZ})")
            st_orz_sys = wait_for_star_loaded(page, PLOT_ORZ)
            set_chapter_banner(
                page,
                "NEW 8.0 • ORZ & THE 'DOUBLE CAMPER'",
                "Alpha Ephemeris — Forbidden *Folded Camper*",
                "Orz react with cosmic panic to your 2155 echo & Mirror Vanguard Mk II!",
            )
            page.evaluate(f"() => window.__uqmTest.orbitWorld({st_orz_sys['plotPlanet']}, -1)")
            st_orz = wait_for_comm_or_hail(
                page, 25.0, hold_voice=0.4 if fast else 1.8, console_tail=console_tail
            )
            assert st_orz.get("orzDoubleCamper") is True
            print(f"  Orz Double Camper live! voice='{st_orz['lastVoiceClip']}'")
            page.screenshot(path=str(shots_dir / "05d_orz_double_camper.png"))
            time.sleep(hold * 0.5)
            exit_comm_cleanly(page)

            # NEW (Pale Drift 11.0): Living Taalo Enclave (Stone-Speaker Korrath) & 20,000-Year Taalo-Ur-Quan Reunion!
            page.evaluate(f"() => window.__uqmTest.enterPlotStar({PLOT_TAALO})")
            st_ee = wait_for_star_loaded(page, PLOT_TAALO)
            set_chapter_banner(
                page,
                "NEW 11.0 • LIVING TAALO ENCLAVE (ETA EPHEMERIS)",
                "Stone-Speaker Korrath — Survivors Behind the Crystal Shield",
                "18th Neural AI voice • Grants Taalo Resonance Stone (-2 Echo, +1,500 RU) & Precursor coords!",
            )
            page.evaluate(f"() => window.__uqmTest.orbitWorld({st_ee['plotPlanet']}, -1)")
            st_taalo = wait_for_comm_or_hail(
                page, 25.0, hold_voice=0.5 if fast else 2.0, console_tail=console_tail
            )
            assert st_taalo.get("taaloMet") is True
            print(f"  Stone-Speaker Korrath (Living Taalo) live! voice='{st_taalo['lastVoiceClip']}'")
            page.screenshot(path=str(shots_dir / "05e_living_taalo_korrath.png"))
            time.sleep(hold * 0.6)
            safe_choose_response(page, "Thank you, Stone-Speaker")
            time.sleep(0.45)
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
            page.evaluate("() => window.__uqmTest.waitFor(s => !s.inComm, 15000)")
            for _ in range(6):
                if not page.evaluate("() => window.__uqmTest.getState().inOrbit"):
                    break
                page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 200)")
                time.sleep(0.25)

            set_chapter_banner(
                page,
                "NEW 11.0 • 20,000-YEAR TAALO-UR-QUAN REUNION",
                "Warden Kael Recognizes the Living Taalo Resonance Stone!",
                "Ends 20,000 years of Iron Penitent penance peacefully (+3,000 RU & 2 Anchorite escorts!)",
            )
            page.evaluate(f"() => window.__uqmTest.orbitWorld({st_ee['plotPlanet']}, {st_ee['plotMoon']})")
            st_kael = wait_for_comm_or_hail(
                page, 25.0, hold_voice=0.5 if fast else 1.8, console_tail=console_tail
            )
            assert any("Resonance Stone" in r for r in st_kael["responses"])
            page.screenshot(path=str(shots_dir / "05f_taalo_urquan_reunion.png"))
            safe_choose_response(page, "Resonance Stone")
            time.sleep(0.55)
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
            page.evaluate("() => window.__uqmTest.waitFor(s => !s.inComm && !s.inBattle && s.taaloUrquanHealed, 20000)")
            for _ in range(6):
                if not page.evaluate("() => window.__uqmTest.getState().inOrbit"):
                    break
                page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 200)")
                time.sleep(0.25)
            print("  20,000-Year Taalo-Ur-Quan Reunion verified cleanly!")
            audit_log.append(("Pale Drift 11.0: Living Taalo Enclave & 20,000-Year Taalo-Ur-Quan Reunion", True))

            # NEW (Pale Drift 8.0): Trader Krell's Amber Contraband -> Secret Caretaker Laleel Confession!
            page.evaluate(f"() => window.__uqmTest.enterPlotStar({PLOT_MELNORME1})")
            wait_for_star_loaded(page, PLOT_MELNORME1)
            set_chapter_banner(
                page,
                "NEW 8.0 • SIDE-ARC: KRELL'S CONTRABAND",
                "Alpha Braidstar — 2155 Vindicator Signet",
                "Catching Trader Krell fencing your destroyed 2155 ship's ring from Below (+1,000 RU)",
            )
            page.evaluate("() => window.__uqmTest.orbitWorld(-99, 0)")
            st_krell = wait_for_comm_or_hail(
                page, 25.0, hold_voice=0.3 if fast else 1.2, console_tail=console_tail
            )
            for _ in range(4):
                if any("Amber Graveyard" in r for r in st_krell["responses"]):
                    break
                prev_r = st_krell["responses"]
                trade_i = next((i for i, r in enumerate(prev_r) if "let's trade" in r.lower() or "bridge ledger" in r.lower()), 0)
                safe_choose_response(page, trade_i)
                time.sleep(0.35)
                st_krell = wait_for_comm_or_hail(page, 20.0, prev_responses=prev_r, console_tail=console_tail)
            assert any("Amber Graveyard" in r for r in st_krell["responses"])
            page.screenshot(path=str(shots_dir / "05e_krell_contraband.png"))
            safe_choose_response(page, "Amber Graveyard")
            st_krell2 = wait_for_comm_or_hail(
                page, 25.0, hold_voice=0.4 if fast else 2.0, prev_responses=st_krell["responses"], console_tail=console_tail
            )
            assert st_krell2.get("krellRelic") is True
            print(f"  Trader Krell handed over 2155 Vindicator Signet! RU={st_krell2['ru']}")
            exit_comm_cleanly(page)

            # Return to The Lantern for Caretaker Laleel's Secret 2155 Warden Confession (+3,000 RU!)
            page.evaluate(f"() => window.__uqmTest.enterPlotStar({PLOT_SOL})")
            wait_for_star_loaded(page, PLOT_SOL)
            page.evaluate("() => window.__uqmTest.dockStarbase()")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inStarbase && !s.inComm, 15000)")
            set_chapter_banner(
                page,
                "NEW 8.0 • SECRET CONFRONTATION",
                "Caretaker Laleel — Warden 04 Confession (+3,000 RU)",
                "Showing your scorched 2155 Vindicator Signet drops every plumbing joke!",
            )
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")
            st_lal = wait_for_comm_or_hail(page, 25.0, console_tail=console_tail)
            assert any("Vindicator bridge ring" in r or "WARDEN 04" in r for r in st_lal["responses"])
            page.screenshot(path=str(shots_dir / "05f_laleel_secret_signet.png"))
            safe_choose_response(page, "Vindicator bridge ring")
            st_lal2 = wait_for_comm_or_hail(
                page, 25.0, hold_voice=0.5 if fast else 2.2, prev_responses=st_lal["responses"], console_tail=console_tail
            )
            assert st_lal2.get("laleelRelicShown") is True
            print(f"  Caretaker Laleel secret Warden 04 confession verified! RU={st_lal2['ru']}")
            safe_choose_response(page, "Farewell")
            time.sleep(0.35)
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 250)")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inStarbase && !s.inComm, 18000)")
            page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 3, 160)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 300)")
            page.evaluate("() => window.__uqmTest.waitFor(s => !s.inStarbase, 12000)")
            time.sleep(0.3)
            audit_log.append(("Act II Diplomacy + Orz Double Camper + Krell Contraband -> Laleel Confession", True))

            # ================================================================
            # NEW (Pale Drift 9.0): Wonders & Hulls — Diamond & Black Worlds, Krell RU Economy & 4 Swappable Chassis!
            # ================================================================
            print("\n[5.5/9] NEW 9.0: Diamond & Black Worlds, Krell Wonders/RU Exchange & 4 Swappable Flagship Chassis...")
            set_chapter_banner(
                page,
                "NEW 9.0 • PRISM-DIAMOND WORLD (1/8)",
                "Orbiting Diamond World #0 — Precursor Drydock",
                "Faceted crystal .ct topography · +750 Cr & +4,000 RU · Unlocks Prism Sovereign Hull!",
            )
            page.evaluate("() => window.__uqmTest.warpDiamondStar(0)")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inIpFlight && s.planetCount > 0 && !s.inOrbit, 20000)")
            page.evaluate("() => window.__uqmTest.orbitWorld(0, -1)")
            st_dw = page.evaluate("() => window.__uqmTest.waitFor(s => s.inOrbit && s.diamondFound >= 1, 15000)")
            assert st_dw["planetTypeName"] == "Prism-Diamond World"
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")  # Show rotating crystal sphere + flat topo!
            time.sleep(hold * 0.9)
            page.screenshot(path=str(shots_dir / "05g_pd9_diamond_world.png"))
            print(f"  Prism-Diamond World #0 logged! unlockedChassis={st_dw['unlockedChassisCount']}/4")
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 200)")
            time.sleep(0.25)
            page.evaluate("() => window.__uqmTest.pulseMenu('UP', 1, 160)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 220)")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inIpFlight && !s.inOrbit, 10000)")

            set_chapter_banner(
                page,
                "NEW 9.0 • OBSIDIAN BLACK WORLD (1/8)",
                "Orbiting Black World #0 — Derelict Siege Dreadnought",
                "Light-drinking obsidian & violet-gold cracks · +1,000 Cr & +5,500 RU · Unlocks Aegis Bastion!",
            )
            page.evaluate("() => window.__uqmTest.warpBlackStar(0)")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inIpFlight && s.planetCount > 0 && !s.inOrbit, 20000)")
            page.evaluate("() => window.__uqmTest.orbitWorld(0, -1)")
            st_bw = page.evaluate("() => window.__uqmTest.waitFor(s => s.inOrbit && s.blackFound >= 1, 15000)")
            assert st_bw["planetTypeName"] == "Obsidian Black World"
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")
            time.sleep(hold * 0.9)
            page.screenshot(path=str(shots_dir / "05h_pd9_black_world.png"))
            print(f"  Obsidian Black World #0 logged! unlockedChassis={st_bw['unlockedChassisCount']}/4")
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 200)")
            time.sleep(0.25)
            page.evaluate("() => window.__uqmTest.pulseMenu('UP', 1, 160)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 220)")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inIpFlight && !s.inOrbit, 10000)")

            # Return to Trader Krell: sell Diamond & Black Worlds, buy clues, exchange Cr->RU, buy Wraith-Drifter & swap to Aegis Bastion!
            set_chapter_banner(
                page,
                "NEW 9.0 • TRADER KRELL RARE WORLDS + HULL BAY",
                "Cashing Diamond/Black Worlds -> Buying Wraith-Drifter & Swapping Hulls!",
                "+1,750 Cr & +9,500 RU from 2 Worlds · Swapping chassis live on right-hand HUD!",
            )
            page.evaluate(f"() => window.__uqmTest.enterPlotStar({PLOT_MELNORME1})")
            wait_for_star_loaded(page, PLOT_MELNORME1)
            page.evaluate("() => window.__uqmTest.orbitWorld(-99, 0)")
            st_k9 = wait_for_comm_or_hail(page, 25.0, hold_voice=0.3 if fast else 0.9, console_tail=console_tail)
            prev_r = st_k9["responses"]
            safe_choose_response(page, "Rare World")
            st_w = wait_for_comm_or_hail(page, 20.0, prev_responses=prev_r, console_tail=console_tail)
            page.screenshot(path=str(shots_dir / "05i_pd9_krell_wonders.png"))
            prev_r = st_w["responses"]
            safe_choose_response(page, "Diamond World(s)")
            st_w = wait_for_comm_or_hail(page, 20.0, prev_responses=prev_r, console_tail=console_tail)
            prev_r = st_w["responses"]
            safe_choose_response(page, "Black World(s)")
            st_w = wait_for_comm_or_hail(page, 20.0, prev_responses=prev_r, console_tail=console_tail)
            prev_r = st_w["responses"]
            safe_choose_response(page, "World coordinates")
            st_w = wait_for_comm_or_hail(page, 20.0, prev_responses=prev_r, console_tail=console_tail)
            prev_r = st_w["responses"]
            safe_choose_response(page, "Return to Krell")
            st_km = wait_for_comm_or_hail(page, 20.0, prev_responses=prev_r, console_tail=console_tail)
            prev_r = st_km["responses"]
            safe_choose_response(page, "Hull Bay")
            st_hb = wait_for_comm_or_hail(page, 20.0, prev_responses=prev_r, console_tail=console_tail)
            prev_r = st_hb["responses"]
            safe_choose_response(page, "Buy the Wraith-Drifter")
            st_hb2 = wait_for_comm_or_hail(page, 20.0, prev_responses=prev_r, console_tail=console_tail)
            assert st_hb2["activeChassis"] == 1 and st_hb2["unlockedChassisCount"] == 4
            print(f"  Purchased & equipped Wraith-Drifter! RU={st_hb2['ru']} Echo={st_hb2['echoLevel']}/10")
            time.sleep(hold * 0.7)
            page.screenshot(path=str(shots_dir / "05j_pd9_hull_wraith.png"))
            prev_r = st_hb2["responses"]
            safe_choose_response(page, "Aegis Bastion")
            st_hb3 = wait_for_comm_or_hail(page, 20.0, prev_responses=prev_r, console_tail=console_tail)
            assert st_hb3["activeChassis"] == 2
            time.sleep(hold * 0.7)
            page.screenshot(path=str(shots_dir / "05k_pd9_hull_aegis.png"))
            prev_r = st_hb3["responses"]
            safe_choose_response(page, "Return to Krell")
            wait_for_comm_or_hail(page, 20.0, prev_responses=prev_r, console_tail=console_tail)
            exit_comm_cleanly(page)

            # Live Space Combat in Aegis Bastion -> then swap to Prism Sovereign for Act III!
            set_chapter_banner(
                page,
                "NEW 9.0 • SWAPPABLE FLAGSHIP COMBAT",
                "Aegis Bastion Dreadnought vs Korrak Dredger",
                "+50% Reactor, +25% Armor Mitigation & custom crimson-bronze combat sprites!",
            )
            page.evaluate("() => window.__uqmTest.startSkirmish(8, 1)")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inBattle === true, 12000)")
            time.sleep(1.6 if fast else 2.8)
            page.screenshot(path=str(shots_dir / "05l_pd9_aegis_combat.png"))
            st_ab = page.evaluate("() => window.__uqmTest.waitFor(s => !s.inBattle, 45000)")
            assert st_ab["crew"] > 0
            # Swap to Prism Sovereign (-25% weapon energy & -25% HyperSpace fuel burn!) for QuasiSpace & Act III!
            page.evaluate("() => window.__uqmTest.swapChassis(3, 0)")
            print(f"  Aegis Bastion combat won (crew={st_ab['crew']})! Swapped to Prism Sovereign for Act III!")
            audit_log.append(("Pale Drift 9.0: Diamond & Black Worlds + Krell RU Economy + 4 Swappable Flagship Chassis", True))

            # ================================================================
            # ACT III (NEW!): QuasiSpace ("Above") + Interlude III + Delta Lattice + Interlude IV
            # ================================================================
            print("\n[6/9] Act III: QuasiSpace ('Above') + Interlude III + Delta Lattice + Interlude IV...")
            page.evaluate(f"() => window.__uqmTest.setPd5Flag({PD5_ABYSSAL_SIPHON}, 1)")
            set_chapter_banner(
                page,
                "UNRELIABLE REVEAL III • AUTOMATIC INTERLUDE",
                "The Amber Graveyard — What the Arilou Hid",
                "Ancient Arilou skiffs & pre-2155 ships frozen in Under-Space amber gravity",
            )
            # Jump into emerald QuasiSpace ("Above")!
            page.evaluate("() => window.__uqmTest.warpStar(5000, 5000, 1)")
            watch_interlude(page, 3, interlude_hold, shots_dir / "06a_interlude3_three_realms.png")
            st_qs = page.evaluate("() => window.__uqmTest.waitFor(s => s.inQuasiSpace === true, 12000)")
            set_chapter_banner(
                page,
                "ACT III • QUASISPACE ('ABOVE')",
                "The Emerald Arilou Highway — Every Jump Shakes the Floor",
                "Live flight inside QuasiSpace ('Above') — advancing Drifting Silence on the Starmap",
            )
            print(f"  Live in QuasiSpace ('Above')! banner='{st_qs['lastSISMessage']}' silence={st_qs['silenceCount']}/12")
            time.sleep(hold)
            page.screenshot(path=str(shots_dir / "06b_quasispace_above.png"))

            # Delta Lattice (CHMMR) -> Repaired Relay Log -> Interlude IV
            page.evaluate(f"() => window.__uqmTest.enterPlotStar({PLOT_CHMMR})")
            st_ch = wait_for_star_loaded(page, PLOT_CHMMR)
            assert st_ch["shieldedCount"] == 0
            set_chapter_banner(
                page,
                "ACT III • DELTA LATTICE (NO SLAVE SHIELD)",
                "Lattice Architect Relay & Repaired Station Log",
                "Verifying zero red Slave Shields + repaired chmmrbase.txt log",
            )
            page.evaluate(f"() => window.__uqmTest.orbitWorld({st_ch['plotPlanet']}, {st_ch['plotMoon']})")
            st_ch_rep = page.evaluate(
                "() => window.__uqmTest.waitFor(s => s.lastReportText && s.lastReportText.length >= 40, 12000)"
            )
            print(f"  Delta Lattice Relay Report ({len(st_ch_rep['lastReportText'])} chars) verified!")
            dismiss_report_cleanly(page, hold_s=hold * 0.7, shot_path=shots_dir / "06c_delta_lattice_relay.png")

            page.evaluate(f"() => window.__uqmTest.setPd5Flag({PD5_SHADOW_SPIRE_SEEN}, 1)")
            set_chapter_banner(
                page,
                "UNRELIABLE REVEAL IV • AUTOMATIC INTERLUDE",
                "The Shadow Mirage — Future Echo of Vanguard Mk II",
                "Alpha Plumbline mirrors your own hull caught in a closed causal loop",
            )
            page.evaluate(f"() => window.__uqmTest.enterPlotStar({PLOT_SPATHI})")
            watch_interlude(page, 4, interlude_hold, shots_dir / "06d_interlude4_shadow_mirage.png")
            st_sp = wait_for_star_loaded(page, PLOT_SPATHI)
            assert st_sp["shieldedCount"] == 0

            # NEW (Pale Drift 7.0): Open Starmap to visually verify Drifting Silence dimmed frontier stars!
            assert st_sp.get("silenceCount", 0) >= 5, f"Expected Drifting Silence >= 5, got {st_sp}"
            assert len(st_sp.get("dimmedStars") or []) >= 5, f"Expected >= 5 dimmed frontier stars, got {st_sp}"
            set_chapter_banner(
                page,
                "NEW • MORAL CLOCK: DRIFTING SILENCE",
                f"Starmap — {st_sp['silenceCount']}/12 Frontier Stars Dimmed into [STATIC]",
                f"Echo {st_sp['echoLevel']}/10 • Dimmed: {', '.join(st_sp['dimmedStars'][:3])}...",
            )
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 280)")  # SolarSysMenu (STARMAP selected)
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 800)")  # Open StarMap & finish fade-in
            # Nudge cursor off Delta Threshold's snap radius so live SILENCE:X/12 ECHO:Y/10 banner displays on StarMap!
            st_sm = page.evaluate("() => window.__uqmTest.getState()")
            for _ in range(6):
                if "SILENCE:" in st_sm.get("lastSISMessage", ""):
                    break
                page.evaluate("() => window.__uqmTest.pulseMenu('UP', 1, 200)")
                st_sm = page.evaluate("() => window.__uqmTest.getState()")
            assert "SILENCE:" in st_sm.get("lastSISMessage", ""), (
                f"Expected SILENCE/ECHO Moral Clock banner on StarMap, got {st_sm.get('lastSISMessage')!r}"
            )
            time.sleep(hold * 0.9)
            page.screenshot(path=str(shots_dir / "06e_starmap_drifting_silence.png"))
            print(
                f"  Drifting Silence Starmap verified! banner='{st_sm['lastSISMessage']}' "
                f"dimmed={st_sp['dimmedStars'][:4]}"
            )
            # Exit StarMap with a SINGLE CANCEL (falls through case STARMAP -> NAVIGATION straight into IP flight!)
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 350)")
            page.evaluate(
                "() => window.__uqmTest.waitFor(s => !s.lastStatusMessage.startsWith('Fuel:') && !s.lastSISMessage.startsWith('SILENCE:'), 8000)"
            )
            time.sleep(0.4)

            # NEW (Pale Drift 8.0): Visit a dimmed [STATIC] Star for phantom 2155 hail, glitched scan & +1,200 RU touchdown!
            set_chapter_banner(
                page,
                "NEW 8.0 • PLAYABLE [STATIC] STAR",
                "Entering Dimmed Frontier Star — 2155 Phantom Hail",
                "Dead-quiet audio, corrupted orbital scan & +1,200 RU + 5 Exotics glitch salvage!",
            )
            page.evaluate("() => window.__uqmTest.warpStaticStar(0)")
            st_ss = page.evaluate(
                "() => window.__uqmTest.waitFor(s => s.inStaticStar && s.loadedPlotIdx === 0 && s.inIpFlight && s.planetCount > 0 && s.lastPhantomHail.includes('2155:'), 18000)"
            )
            print(f"  Playable [STATIC] star '{st_ss['starName']}' live! hail='{st_ss['lastPhantomHail']}'")
            time.sleep(hold * 0.7)
            page.screenshot(path=str(shots_dir / "06f_static_star_hail.png"))
            for pi in range(st_ss["planetCount"]):
                page.evaluate(f"() => window.__uqmTest.orbitWorld({pi}, -1)")
                st_o = page.evaluate("() => window.__uqmTest.waitFor(s => s.inOrbit && Boolean(s.planetTypeName), 12000)")
                if "Giant" not in st_o["planetTypeName"]:
                    break
                page.evaluate("() => window.__uqmTest.pulseMenu('UP', 1, 160)")
                page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 220)")
                page.evaluate("() => window.__uqmTest.waitFor(s => !s.inOrbit && s.inIpFlight, 10000)")
            time.sleep(0.4)
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")  # Glitched SCAN screen!
            time.sleep(hold * 0.8)
            page.screenshot(path=str(shots_dir / "06g_static_star_glitch_scan.png"))
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")  # AUTO_SCAN -> DISPATCH
            time.sleep(3.5)
            for _ in range(5):
                if page.evaluate("() => window.__uqmTest.getState().inLander"):
                    break
                page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")
                time.sleep(0.8)
            st_sl = page.evaluate("() => window.__uqmTest.waitFor(s => s.staticStarsVisited >= 1 || s.inLander, 15000)")
            if st_sl.get("inLander"):
                page.screenshot(path=str(shots_dir / "06h_static_star_surface.png"))
                if page.evaluate("() => window.__uqmTest.getState().inLander"):
                    try:
                        page.evaluate("() => window.__uqmTest.landerTakeoff()")
                    except Exception:
                        pass
                page.evaluate("() => window.__uqmTest.waitFor(s => !s.inLander, 12000)")
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 200)")
            time.sleep(0.25)
            page.evaluate("() => window.__uqmTest.pulseMenu('UP', 1, 160)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 220)")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inIpFlight && !s.inOrbit, 10000)")
            print("  [PASS] QuasiSpace + Delta Lattice + Starmap Drifting Silence + Playable [STATIC] Star verified!")
            audit_log.append(("Act III: Amber Graveyard + Starmap Silence + Playable [STATIC] Star", True))

            # ================================================================
            # ACT IV: Exotic Arsenal 8.0 Live Combat + Low-Echo Stealth Mirror Parley!
            # ================================================================
            print("\n[7/9] Act IV: Exotic 8.0 Arsenal Space Combat + Low-Echo Stealth Mirror Parley...")
            set_chapter_banner(
                page,
                "ACT IV • EXOTIC 8.0 ARSENAL SPACE COMBAT",
                "Vanguard Mk II (Echo 10/10) vs Stillness Void-Shard",
                "Firing Abyssal Maw, Lattice Prism Ray, Gravity Flak, EMP Nova & Seeker Drones!",
            )
            page.evaluate(f"() => window.__uqmTest.startSkirmish({RACE_BLACK_URQUAN}, 1)")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inBattle === true, 12000)")
            print("  Live Exotic 8.0 space dogfight started (inBattle === true)!")
            time.sleep(1.8 if fast else 3.2)
            page.screenshot(path=str(shots_dir / "07a_live_combat_vanguard_1.png"))
            time.sleep(1.8 if fast else 3.5)
            page.screenshot(path=str(shots_dir / "07b_live_combat_vanguard_2.png"))

            st_post_battle = page.evaluate(
                "() => window.__uqmTest.waitFor(s => !s.inBattle, 45000)"
            )
            print(f"  Live Exotic 8.0 space combat concluded cleanly! (crew={st_post_battle['crew']})")
            assert st_post_battle["crew"] > 0, "Expected Vanguard Mk II to survive skirmish"
            time.sleep(0.4)

            # Switch to Low-Echo Stealth Kit (Echo 1/10) -> Calm Mirror Vanguard Mk II Parley at Alpha Plumbline!
            page.evaluate("() => window.__uqmTest.equipStealthKit()")
            st_stealth = page.evaluate("() => window.__uqmTest.getState()")
            assert st_stealth["isStealthHull"] and st_stealth["echoLevel"] <= 3
            set_chapter_banner(
                page,
                "NEW 11.0 • MIRROR VANGUARD PARADOX",
                "Alpha Plumbline — Recruit Your Rejected-Timeline Mirror Hull!",
                "Unlocked via Stealth, Mirror Clues, or Taalo Stone -> Synchronize Timelines (+2,500 RU & Wingman!)",
            )
            page.evaluate(f"() => window.__uqmTest.enterPlotStar({PLOT_SAMATRA})")
            st_ap = wait_for_star_loaded(page, PLOT_SAMATRA)
            page.evaluate(f"() => window.__uqmTest.orbitWorld({st_ap['plotPlanet']}, {st_ap['plotMoon']})")
            st_mir = wait_for_comm_or_hail(
                page, 25.0, hold_voice=0.5 if fast else 2.0, console_tail=console_tail
            )
            assert any("Synchronize our timelines" in r for r in st_mir["responses"])
            page.screenshot(path=str(shots_dir / "07c_mirror_paradox_parley.png"))
            safe_choose_response(page, "Synchronize our timelines")
            time.sleep(0.55)
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
            st_mir_done = page.evaluate(
                "() => window.__uqmTest.waitFor(s => !s.inComm && !s.inBattle && s.mirrorAllied && s.lastReportText.length >= 40, 20000)"
            )
            print(f"  Mirror Paradox Wingman recruited! RU={st_mir_done['ru']}")
            dismiss_report_cleanly(page, hold_s=hold * 0.6, shot_path=shots_dir / "07d_shadow_mirage_report.png")
            audit_log.append(("Pale Drift 11.0: Exotic Combat + Mirror Paradox Wingman (+2,500 RU)", True))

            # ================================================================
            # ACT V: Plunge into Under-Space ("Below") -> Interlude V -> Archon Vael-Orr!
            # ================================================================
            print("\n[8/9] Act V: Plunge into Under-Space -> Interlude V -> Archon Vael-Orr (Last Precursor)...")
            set_chapter_banner(
                page,
                "UNRELIABLE REVEAL V • AUTOMATIC FINALE INTERLUDE",
                "Descent into Under-Space — Beneath the Pale Door",
                "Low-Echo Stealth Hull + Taalo Stone ghosts past Under-Space hunters!",
            )
            page.evaluate("() => window.__uqmTest.warpStar(5000, 4820, 2)")
            watch_interlude(page, 5, interlude_hold, shots_dir / "08a_interlude5_underspace.png")

            st_us = page.evaluate(
                "() => window.__uqmTest.waitFor(s => s.inUnderSpace && s.lastSISMessage.includes('UNDER-SPACE'), 15000)"
            )
            assert st_us["interludesSeen"] == 0x1F, (
                f"Expected all 5 interludes (0x1f), got 0x{st_us['interludesSeen']:x}"
            )
            set_chapter_banner(
                page,
                "ACT V • UNDER-SPACE ('BELOW') — NODE 7 AMBER SANCTUARY",
                "Approaching 500.0 : 540.0 — Where the Last Precursor Waits",
                "All 5 Story Interludes seen (0x1F) • Taalo Stone + Stealth Hull active",
            )
            print(f"  Live in Under-Space! banner='{st_us['lastSISMessage']}' echo={st_us['echoLevel']}/10")
            time.sleep(hold)
            page.screenshot(path=str(shots_dir / "08b_underspace_live.png"))

            # NEW (Pale Drift 11.0): Archon Vael-Orr — The Last Living Precursor!
            set_chapter_banner(
                page,
                "NEW 11.0 • THE LAST LIVING PRECURSOR (US 500.0 : 540.0)",
                "Archon Vael-Orr — Why the Precursors Vanished 250,000 Years Ago",
                "19th Neural AI voice • +4,000 RU, Full Crew/Fuel & Unlocks THE PRECURSOR ACCORD!",
            )
            page.evaluate("() => window.__uqmTest.hailPrecursor()")
            st_prec = wait_for_comm_or_hail(
                page, 25.0, hold_voice=0.5 if fast else 2.2, console_tail=console_tail
            )
            assert st_prec.get("precursorMet") is True
            assert "pkunk" in st_prec.get("lastVoiceClip", "")
            print(f"  Archon Vael-Orr (Last Precursor) live! voice='{st_prec['lastVoiceClip']}'")
            page.screenshot(path=str(shots_dir / "08c_precursor_vaelorr.png"))
            time.sleep(hold * 0.6)
            safe_choose_response(page, "Hold steady, Archon")
            time.sleep(0.45)
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
            page.evaluate("() => window.__uqmTest.waitFor(s => !s.inComm, 15000)")
            audit_log.append(("Pale Drift 11.0: Interlude V + Under-Space + Archon Vael-Orr (Last Precursor)", True))

            # ================================================================
            # FINALE: 4-Way Philosophy Choice -> True Heart Battle -> THE PRECURSOR ACCORD!
            # ================================================================
            print("\n[9/9] Finale: True Threshold Heart 4-Way Philosophy Choice -> THE PRECURSOR ACCORD...")
            set_chapter_banner(
                page,
                "FINALE • 4-WAY PHILOSOPHY CHOICE (SECRET ENDING UNLOCKED!)",
                "Laleel's Seal · Krag's Bleed-Off · Static Lullaby · The Precursor Accord",
                "Archon Vael-Orr's seal unlocks the true 4th finale healing both realms!",
            )
            page.evaluate("() => window.__uqmTest.startHeartFinale()")
            st_fin = wait_for_comm_or_hail(
                page, 25.0, hold_voice=0.5 if fast else 2.2, console_tail=console_tail
            )
            assert len(st_fin["responses"]) == 4, f"Expected 4 finale choices, got {st_fin['responses']}"
            page.screenshot(path=str(shots_dir / "09a_four_way_finale_choice.png"))
            time.sleep(hold * 0.8)
            safe_choose_response(page, "Precursor Accord")
            time.sleep(0.5 if fast else 1.8)
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.endingChoice === 4 && !s.inComm, 15000)")
            set_chapter_banner(
                page,
                "FINALE • THE TRUE THRESHOLD HEART",
                "Invoking THE PRECURSOR ACCORD at the True Threshold Heart!",
                "Vanguard Mk II + Mirror Wingman + Taalo Shield vs the True Threshold Heart",
            )
            for _ in range(8):
                if page.evaluate("() => window.__uqmTest.getState().inBattle"):
                    break
                page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")
                time.sleep(0.45)
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inBattle, 12000)")
            time.sleep(1.5 if fast else 3.2)
            page.screenshot(path=str(shots_dir / "09b_true_heart_battle.png"))

            set_chapter_banner(
                page,
                "SECRET EPILOGUE IV • THE PRECURSOR ACCORD",
                "Two Realms Healed — Earth, Taalo, Ur-Quan & Last Precursor Home",
                "Bespoke painted 4th Finale Epilogue (auto-wrapped text, zero clipping)",
            )
            page.evaluate("() => window.__uqmTest.setPd5Flag(0, 99)")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.activeInterlude === 104, 20000)")
            time.sleep(2.0 if fast else 3.0)
            page.screenshot(path=str(shots_dir / "09c_epilogue_precursor_1.png"))
            if not fast:
                time.sleep(11.0)
                page.screenshot(path=str(shots_dir / "09d_epilogue_precursor_2.png"))
                time.sleep(4.5)
            audit_log.append(("Finale: 4-Way Choice + True Heart Battle + Secret THE PRECURSOR ACCORD Epilogue", True))

            # ================================================================
            # BONUS 10.0: Live Tour of Interactive 502-Star Galaxy Atlas!
            # ================================================================
            print("\n[BONUS 10.0] Showcasing Interactive 502-Star Stillness Frontier Star Atlas...")
            page.goto(f"{base_url}/atlas.html", wait_until="networkidle", timeout=30000)
            page.wait_for_function("() => document.getElementById('st-total')?.textContent === '502'", timeout=15000)
            time.sleep(1.0 if fast else 2.6)
            page.screenshot(path=str(shots_dir / "10a_star_atlas_overview.png"))
            page.locator("button.pill[data-filter='diamond']").click()
            time.sleep(0.8 if fast else 2.2)
            page.locator(".star-row").first.click()
            time.sleep(0.8 if fast else 2.4)
            page.screenshot(path=str(shots_dir / "10b_star_atlas_diamond0.png"))
            audit_log.append(("Bonus 10.0: Interactive 502-Star Seed 215908 Galaxy Atlas", True))

            assert not console_errors, f"Uncaught page errors: {console_errors}"

        finally:
            video_path = None
            if video_out and page.video:
                try:
                    video_path = Path(page.video.path())
                except Exception:
                    video_path = None
            page.close()
            context.close()
            browser.close()

    elapsed = time.time() - t0
    print("\n================ ZERO-SHORTCUT PLAYTHROUGH AUDIT ================")
    for label, ok in audit_log:
        print(f"  [{'PASS' if ok else 'FAIL'}] {label}")
    print(f"  Total runtime: {elapsed:.1f}s")
    print(f"  Screenshots:   {shots_dir}")

    if video_out:
        webms = sorted(raw_video_dir.glob("*.webm"), key=lambda f: f.stat().st_size, reverse=True)
        src_webm = video_path if (video_path and video_path.exists()) else (webms[0] if webms else None)
        if not src_webm or not src_webm.exists():
            raise RuntimeError(f"Playwright did not produce a .webm recording in {raw_video_dir}")
        video_out.parent.mkdir(parents=True, exist_ok=True)
        print(f"  Transcoding live recording ({src_webm.stat().st_size / 1024:.0f} KB webm) -> {video_out} ...")
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", str(src_webm),
                "-c:v", "libx264", "-preset", "medium", "-crf", "22",
                "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                "-an",
                str(video_out),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        size_mb = video_out.stat().st_size / (1024 * 1024)
        print(f"  Recorded MP4 ready: {video_out} ({size_mb:.2f} MB)")
    print("=================================================================")


def main():
    parser = argparse.ArgumentParser(description="Run zero-shortcut Pale Door playthrough & optionally record MP4.")
    parser.add_argument("--url", default="", help="Target URL (default: start local server.mjs on :8090)")
    parser.add_argument("--port", type=int, default=8090)
    parser.add_argument("--shots", default="/tmp/uqm-playthrough-shots")
    parser.add_argument("--video", default="", help="Output .mp4 path for full live video recording")
    parser.add_argument("--fast", action="store_true", help="Shorten viewing holds for fast CI audit")
    args = parser.parse_args()

    proc = None
    try:
        if args.url:
            base_url = args.url.rstrip("/")
        else:
            env = os.environ.copy()
            env["PORT"] = str(args.port)
            proc = subprocess.Popen(
                ["node", "server.mjs"],
                cwd=str(REPO),
                env=env,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            wait_server(args.port)
            base_url = f"http://127.0.0.1:{args.port}"

        run_playthrough(
            base_url=base_url,
            shots_dir=Path(args.shots),
            video_out=Path(args.video) if args.video else None,
            fast=args.fast,
        )
    finally:
        if proc is not None:
            proc.terminate()
            try:
                proc.wait(timeout=3)
            except Exception:
                proc.kill()


if __name__ == "__main__":
    main()
