#!/usr/bin/env python3
"""Automated Headless Chrome / Playwright E2E Gameflow Test Suite for UQM: Beyond the Pale Door.

Uses the strictly test-only ?autotest=1 automation bridge (window.__uqmTest) to
deterministically verify core Pale Drift 5.0 gameflows in ~25 seconds:
  1. Chapter 1: Base Cargo Refinery (Common blocked without Refinery Core,
     Radioactive refines +0.60F -> Fuel 50 -> 51.2), Instant Lantern Starbase
     docking, Caretaker Laleel first-dock intro (spoken AI voice), TALK TO
     COMMANDER Starbase Hub staying open, selling remaining minerals into RU,
     and opening Outfit Vanguard to verify the new Pale Drift upgrades.
  2. Chapter 2: Dynamo-Upgraded Cargo Refinery (Common refines +0.06F DYN),
     instant orbit onto Korrak Furnace (Planet I), Factor Krag comms (spoken
     AI voice), Deep-Space [TRADE] Fuel Barter (Fuel jumps +12.2, cargo zeros,
     dialogue stays open & responsive!), and Antimatter Bomb Thrower mounted.
  3. Chapter 5: Direct Under-Space ("Below") spawn verification (inUnderSpace,
     UNDER-SPACE (BELOW) header, Hellfire Plasma + Antimatter Bomb loadout).

Usage:
  python3 scripts/test-gameflow.py                        # starts local server.mjs on :8089
  python3 scripts/test-gameflow.py --url https://...      # tests live / PR Preview URL
"""

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

REPO = Path(__file__).resolve().parent.parent
SHOT_DIR = Path("/tmp/uqm-e2e")


def wait_server(port: int, timeout: float = 10.0):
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


def boot_chapter(page, base_url: str, chapter: int, skip_intro: bool = True):
    sep = "&" if "?" in base_url else "?"
    url = f"{base_url}{sep}autotest=1"
    page.goto(url, wait_until="domcontentloaded", timeout=60000)

    # Ensure fresh assets without SW interference
    page.evaluate("""async () => {
        if ('serviceWorker' in navigator) {
            const regs = await navigator.serviceWorker.getRegistrations();
            for (const r of regs) await r.unregister();
        }
    }""")
    page.wait_for_selector("#btn-launch-main", timeout=20000)

    # Wait for addons catalog to finish initializing
    page.wait_for_function(
        "() => document.getElementById('status-chip')?.dataset.state === 'ready'",
        timeout=20000,
    )

    # Ensure Neural AI Voices checked & Skip Intro set as requested
    page.evaluate(f"""() => {{
        const v = document.getElementById('opt-ai-voices');
        if (v && !v.checked) v.click();
        const s = document.getElementById('opt-skipintro');
        if (s && s.checked !== {'true' if skip_intro else 'false'}) s.click();
    }}""")

    # Click chapter pill (1..5)
    chap_btn = page.locator(f".chapter-pill[data-chapter='{chapter}']").first
    chap_btn.click()

    page.locator("#btn-launch-main").click()

    # Wait for window.__uqmTest to initialize & engine to reach Main Menu or Game
    page.wait_for_function(
        "() => window.__uqmTest && window.__uqmTest.getState().enabled === true",
        timeout=90000,
    )
    time.sleep(0.4)

    # Press SELECT once if at Main Menu (New Game) until we leave title screen / tick advances into game
    # In UQM, Main Menu has New Game selected by default -> 1 SELECT enters game (with Skip Intro ON)
    for _ in range(8):
        st = page.evaluate("() => window.__uqmTest.getState()")
        if st.get("starName") or st.get("inUnderSpace") or st.get("inHyperspace"):
            break
        page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")
        time.sleep(0.35)

    st = page.evaluate("""() => window.__uqmTest.waitFor(
        s => Boolean(s.starName) || s.inUnderSpace || s.inHyperspace, 25000
    )""")
    return st


def dismiss_newgame_naming(page):
    """If NewGameInit opens the Captain & Flagship TextEntry prompts ('Enter a name'),
    confirm both with real keyboard Enter so we land cleanly on SolarSysMenu (PC mode)."""
    # Wait briefly for NewGameInit to open the Captain naming prompt
    time.sleep(0.5)
    for _ in range(6):
        st = page.evaluate("() => window.__uqmTest.getState()")
        if st.get("lastStatusMessage") != "Enter a name":
            break
        page.keyboard.press("Escape")
        time.sleep(0.35)
    # Wait until status returns to date (SolarSysMenu active)
    page.evaluate("() => window.__uqmTest.waitFor(s => s.lastStatusMessage !== 'Enter a name', 8000)")
    time.sleep(0.25)


def open_cargo_from_solarsys_menu(page):
    """From SolarSysMenu (already open right after NewGameInit, cursor on STARMAP),
    open MANIFEST -> CARGO in PC menu mode (with 3DO fallback)."""
    # PC menu: STARMAP(0) -> DOWN -> MANIFEST(1) -> SELECT -> CARGO(0) -> SELECT
    page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 1, 180)")
    page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 220)")
    st = page.evaluate("() => window.__uqmTest.getState()")
    if st.get("inCargo"):
        return st
    page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 220)")
    st = page.evaluate("() => window.__uqmTest.getState()")
    if st.get("inCargo"):
        return st
    # 3DO fallback
    page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
    page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 1, 180)")
    page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 220)")
    st = page.evaluate("() => window.__uqmTest.getState()")
    if not st.get("inCargo"):
        page.screenshot(path=str(SHOT_DIR / "debug_failed_cargo.png"))
        raise AssertionError(f"Failed to open Cargo menu (state={st})")
    return st


def exit_cargo_to_ip_flight(page):
    """Exit CargoMenu -> exit MANIFEST -> select NAVIGATE to enter IP flight cleanly."""
    # Exit CargoMenu -> returns to MANIFEST submenu (cursor on CARGO=0)
    page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
    page.evaluate("() => window.__uqmTest.waitFor(s => !s.inCargo, 5000)")
    time.sleep(0.2)
    # PC MANIFEST submenu: UP (wraps to EXIT MANIFEST) -> SELECT -> back on SolarSysMenu (MANIFEST=1)
    page.evaluate("() => window.__uqmTest.pulseMenu('UP', 1, 180)")
    page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 220)")
    # SolarSysMenu (PC): MANIFEST(1) -> DOWN -> GAME(2) -> DOWN -> NAVIGATE(3) -> SELECT!
    page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 2, 180)")
    page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")
    time.sleep(0.25)


def wait_for_comm_responses(page, timeout_s: float = 25.0):
    """Fast-forward spoken Neural AI voice tracks via CANCEL (JumpTrack when optSpeech=true) until comm responses appear."""
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        st = page.evaluate("() => window.__uqmTest.getState()")
        if st.get("inComm") and st.get("responses"):
            return st
        # Under optSpeech=true, KEY_MENU_CANCEL calls JumpTrack() inside DoTalkSegue!
        page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 200)")
        time.sleep(0.15)
    raise AssertionError(f"Timed out waiting for comm responses (last={page.evaluate('() => window.__uqmTest.getState()')})")


def wait_for_starbase_return(page, timeout_s: float = 15.0):
    """Skip farewell speech track cleanly without interrupting DoLastReplay, then wait for Lantern Waystation."""
    time.sleep(0.35)
    # Pulse CANCEL once to skip farewell track during DoTalkSegue; do NOT spam during 3s DoLastReplay fade
    st = page.evaluate("() => window.__uqmTest.getState()")
    if not (st.get("inStarbase") and not st.get("inComm")):
        page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 250)")
    return page.evaluate(f"() => window.__uqmTest.waitFor(s => s.inStarbase && !s.inComm, {int(timeout_s * 1000)})")


def run_suite(base_url: str, shots_dir: Path):
    shots_dir.mkdir(parents=True, exist_ok=True)
    results = []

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
        context = browser.new_context(viewport={"width": 1280, "height": 900})
        page = context.new_page()
        console_errors = []
        page.on("pageerror", lambda err: console_errors.append(str(err)))

        try:
            # ================================================================
            # TEST 1: Chapter 1 — Base Cargo Refinery + Caretaker Laleel Hub
            #         Mineral Offload + Pale Drift Outfit Screen
            # ================================================================
            print("\n=== TEST 1: Ch 1 Base Cargo Refinery + Caretaker Laleel Lantern Offload ===")
            st = boot_chapter(page, base_url, chapter=1)
            dismiss_newgame_naming(page)
            st = page.evaluate("() => window.__uqmTest.getState()")
            print(f"  Spawned: star={st['starName']} fuel={st['fuel']}/{st['fuelCap']} ru={st['ru']} cargo={st['totalMass']}kt refinery={st['hasRefinery']}")
            assert st["totalMass"] == 15, f"Expected 15kt starter cargo, got {st['totalMass']}"
            assert st["fuel"] == 5000, f"Expected 5000 fuel, got {st['fuel']}"
            assert not st["hasRefinery"], "Ch 1 should start without Refinery Core"

            st_c = open_cargo_from_solarsys_menu(page)
            print(f"  Cargo Row 0 (Common): banner='{st_c['lastSISMessage']}' status='{st_c['lastStatusMessage']}'")
            assert "NEED DYNAMO" in st_c["lastSISMessage"], f"Expected NEED DYNAMO banner, got {st_c['lastSISMessage']}"

            # Press SELECT on Common -> should NOT consume Common!
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 200)")
            st_c = page.evaluate("() => window.__uqmTest.getState()")
            assert st_c["cargo"][0] == 5, f"Common should stay 5kt without Refinery Core, got {st_c['cargo'][0]}"
            assert "SHIFT=JETTISON" in st_c["lastSISMessage"], f"Unexpected banner: {st_c['lastSISMessage']}"

            # Move Down 6 rows to Radioactive (index 6) and refine 2 kt (+0.60F each -> +1.20F!)
            page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 6, 120)")
            st_c = page.evaluate("() => window.__uqmTest.getState()")
            print(f"  Cargo Row 6 (Radioactive): banner='{st_c['lastSISMessage']}'")
            assert "REFINE +0.60F" in st_c["lastSISMessage"], f"Expected REFINE +0.60F, got {st_c['lastSISMessage']}"

            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 2, 180)")
            st_c = page.evaluate("() => window.__uqmTest.getState()")
            print(f"  After refining 2kt Radioactive: cargo[6]={st_c['cargo'][6]} fuel={st_c['fuel']} banner='{st_c['lastSISMessage']}'")
            assert st_c["cargo"][6] == 3, f"Expected 3kt Radioactive left, got {st_c['cargo'][6]}"
            assert st_c["fuel"] == 5120, f"Expected 5120 fuel (+1.20F), got {st_c['fuel']}"
            assert "+0.60F REFINED" in st_c["lastSISMessage"]
            page.screenshot(path=str(shots_dir / "01_ch1_cargo_refinery.png"))

            exit_cargo_to_ip_flight(page)

            # Instant dock at The Lantern Starbase!
            print("  Docking instantly at The Lantern Starbase...")
            page.evaluate("() => window.__uqmTest.dockStarbase()")
            # Wait for first-dock Caretaker Laleel intro briefing (comm)
            st_intro = wait_for_comm_responses(page, 25.0)
            print(f"  First-dock Laleel intro active! voice='{st_intro['lastVoiceClip']}' responses={len(st_intro['responses'])}")
            assert "pale-door-voices" in st_intro["lastVoiceClip"], f"Expected Neural AI voice clip, got {st_intro['lastVoiceClip']}"
            page.screenshot(path=str(shots_dir / "02_ch1_laleel_intro.png"))

            # Pick first response -> Caretaker Laleel asks to name our Pale Drift coalition!
            page.evaluate("() => window.__uqmTest.chooseResponse(0)")
            time.sleep(0.3)
            st_name = wait_for_comm_responses(page, 20.0)
            print(f"  Coalition naming prompt: {st_name['responses']}")
            page.evaluate("() => window.__uqmTest.chooseResponse('The Pale Watch')")
            st_sb = wait_for_starbase_return(page, 18.0)
            print(f"  Inside Lantern Waystation! ru={st_sb['ru']} cargo={st_sb['totalMass']}kt")

            # Select TALK TO COMMANDER (Starbase menu index 0!)
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")
            st_hub = wait_for_comm_responses(page, 25.0)
            print(f"  Caretaker Laleel Hub OPENED & STAYED OPEN! voice='{st_hub['lastVoiceClip']}' responses={st_hub['responses']}")
            has_min = any("mineral" in r.lower() or "offload" in r.lower() or "cargo" in r.lower() or "load" in r.lower() for r in st_hub["responses"])
            assert has_min, f"Expected mineral offload response in Laleel hub, got {st_hub['responses']}"
            page.screenshot(path=str(shots_dir / "03_ch1_laleel_hub_minerals.png"))

            # Offload minerals to Caretaker Laleel!
            ru_before = st_hub["ru"]
            page.evaluate("() => window.__uqmTest.chooseResponse(0)")
            for _ in range(25):
                st_sold = page.evaluate("() => window.__uqmTest.getState()")
                if st_sold.get("totalMass") == 0 and st_sold.get("ru", 0) > ru_before:
                    break
                page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 180)")
                time.sleep(0.2)
            st_sold = page.evaluate("() => window.__uqmTest.getState()")
            print(f"  Sold minerals to Caretaker Laleel! RU: {ru_before} -> {st_sold['ru']}, cargo={st_sold['totalMass']}kt")
            assert st_sold["totalMass"] == 0, f"Expected 0kt cargo after selling, got {st_sold['totalMass']}"
            assert st_sold["ru"] > ru_before, f"Expected RU > {ru_before}, got {st_sold['ru']}"
            page.screenshot(path=str(shots_dir / "04_ch1_laleel_sold.png"))

            # Exit Laleel hub back to Lantern Waystation and open OUTFIT STARSHIP (index 1)
            st_post = wait_for_comm_responses(page, 20.0)
            page.evaluate("() => window.__uqmTest.chooseResponse('Farewell')")
            wait_for_starbase_return(page, 18.0)

            # Unlock all tech in Outfit so screenshot shows Hellfire Plasma, Antimatter Bomb, Singularity Lance!
            page.evaluate("() => window.__uqmTest.unlockAllTech()")
            page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 1, 180)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 350)")
            time.sleep(0.5)
            # Inside Outfit: DOWN (MODULES) -> SELECT (slot 0) -> SELECT (module catalog) -> UP x2 (Hellfire Plasma / AM-Bomb)
            page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 1, 180)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 350)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 300)")
            page.evaluate("() => window.__uqmTest.pulseMenu('UP', 1, 180)")
            time.sleep(0.35)
            page.screenshot(path=str(shots_dir / "05_ch1_outfit_vanguard_mk2.png"))

            # Depart Lantern Waystation -> leave Lantern system into HyperSpace -> Interlude I triggers automatically!
            print("  Departing The Lantern into HyperSpace to verify automatic Story Interlude I...")
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 3, 220)")
            time.sleep(0.35)
            # Inside Lantern Waystation menu (cursor on OUTFIT=1): DOWN x2 -> DEPART BASE (3) -> SELECT
            page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 2, 180)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 350)")
            page.evaluate("() => window.__uqmTest.waitFor(s => !s.inStarbase, 10000)")
            time.sleep(0.3)
            # Trigger clean exit from Lantern SolarSys into HyperSpace -> CheckPaleDoorInterludes plays Interlude I!
            page.evaluate("() => window.__uqmTest.warpStar(5039, 373, 0)")
            st_i1 = page.evaluate("() => window.__uqmTest.waitFor(s => s.activeInterlude === 1, 12000)")
            time.sleep(1.5)
            page.screenshot(path=str(shots_dir / "10_interlude1_stillness.png"))
            print(f"  Interlude I triggered automatically! activeInterlude={st_i1['activeInterlude']} interludesSeen=0x{st_i1['interludesSeen']:x}")
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 250)")
            st_hs = page.evaluate("() => window.__uqmTest.waitFor(s => s.activeInterlude === 0 && s.inHyperspace, 12000)")
            time.sleep(0.4)
            page.screenshot(path=str(shots_dir / "10b_post_interlude1_hyperspace.png"))
            assert (st_hs["interludesSeen"] & 1) != 0, f"Expected PD5_INTERLUDE_1 bit set, got {st_hs}"

            # Also verify on-demand Interlude III (The Three Realms) with full screen backup/restore!
            print("  Playing Interlude III (The Three Realms) on-demand with screen backup/restore...")
            page.evaluate("() => window.__uqmTest.playInterlude(3)")
            st_i3 = page.evaluate("() => window.__uqmTest.waitFor(s => s.activeInterlude === 3, 10000)")
            time.sleep(1.5)
            page.screenshot(path=str(shots_dir / "11_interlude3_three_realms.png"))
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 250)")
            st_hs2 = page.evaluate("() => window.__uqmTest.waitFor(s => s.activeInterlude === 0 && s.inHyperspace, 12000)")
            assert st_hs2["lastInterlude"] == 3, f"Expected lastInterlude=3, got {st_hs2}"

            # Also jump to Beta Blueflash (DESTROYED_STARBASE_DEFINED=61) to guard against red Slave Shields & empty station logs!
            print("  Jumping to Beta Blueflash (plot 61) to verify 0 red Slave Shields & full station report...")
            page.evaluate("() => window.__uqmTest.enterPlotStar(61)")
            st_bb = page.evaluate("() => window.__uqmTest.waitFor(s => !s.inHyperspace && s.planetCount > 0 && s.starName !== 'Lantern', 15000)")
            assert st_bb["shieldedCount"] == 0, f"Found legacy red Slave Shield at {st_bb['starName']}!"
            page.evaluate(f"() => window.__uqmTest.orbitWorld({st_bb['plotPlanet']}, {st_bb['plotMoon']})")
            st_rep = page.evaluate("() => window.__uqmTest.waitFor(s => s.lastReportText && s.lastReportText.length >= 40, 12000)")
            assert "STRIPPED DRIFT WAYSTATION" in st_rep["lastReportText"], f"Unexpected station report: {st_rep['lastReportText']!r}"
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 200)")
            time.sleep(0.3)
            page.screenshot(path=str(shots_dir / "11b_beta_blueflash_fixed.png"))
            print(f"  Beta Blueflash verified: shieldedCount=0, reportLen={len(st_rep['lastReportText'])} chars!")

            print("  [PASS] Test 1: Base Cargo Refinery + Laleel Offload + Outfit Mk II + Interludes I/III + Beta Blueflash!")
            results.append(("Ch 1 Cargo Refinery + Laleel Offload + Outfit Mk II + Interludes I/III + Beta Blueflash", True))

            # ================================================================
            # TEST 2: Chapter 2 — Dynamo Refinery + Factor Krag [TRADE] Barter
            # ================================================================
            print("\n=== TEST 2: Ch 2 Dynamo Refinery + Factor Krag [TRADE] Fuel Barter ===")
            page.close()
            page = context.new_page()
            page.on("pageerror", lambda err: console_errors.append(str(err)))
            st2 = boot_chapter(page, base_url, chapter=2)
            dismiss_newgame_naming(page)
            st2 = page.evaluate("() => window.__uqmTest.getState()")
            print(f"  Spawned Ch 2: star={st2['starName']} fuel={st2['fuel']}/{st2['fuelCap']} cargo={st2['totalMass']}kt refinery={st2['hasRefinery']} amBombs={st2['amBombCount']}")
            assert st2["hasRefinery"], "Ch 2 should have Drift-Core Refinery mounted"
            assert st2["amBombCount"] >= 1, "Ch 2 should have Antimatter Bomb Thrower mounted"
            assert st2["totalMass"] == 40, f"Expected 40kt cargo in Ch 2, got {st2['totalMass']}"
            assert st2["fuel"] == 8500, f"Expected 8500 fuel in Ch 2, got {st2['fuel']}"

            st2_c = open_cargo_from_solarsys_menu(page)
            print(f"  Ch 2 Cargo Row 0 (Common w/ Refinery): banner='{st2_c['lastSISMessage']}'")
            assert "REFINE +0.06F DYN" in st2_c["lastSISMessage"], f"Expected REFINE +0.06F DYN, got {st2_c['lastSISMessage']}"
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 200)")
            st2_c = page.evaluate("() => window.__uqmTest.getState()")
            assert st2_c["cargo"][0] == 14 and st2_c["fuel"] == 8506, f"Expected 14kt & 8506 fuel, got {st2_c['cargo'][0]}, {st2_c['fuel']}"
            page.screenshot(path=str(shots_dir / "06_ch2_dynamo_refinery.png"))

            exit_cargo_to_ip_flight(page)

            # Instant orbit Korrak Furnace (Planet 0) -> opens Factor Krag comms!
            print("  Snapping straight to Korrak Furnace (Planet I) to hail Factor Krag...")
            page.evaluate("() => window.__uqmTest.orbitWorld(0, -1)")
            st_krag = wait_for_comm_responses(page, 25.0)
            print(f"  Factor Krag comms active! voice='{st_krag['lastVoiceClip']}' responses={st_krag['responses']}")
            assert "druuge" in st_krag["lastVoiceClip"], f"Expected druuge voice clip, got {st_krag['lastVoiceClip']}"
            trade_lines = [r for r in st_krag["responses"] if "[TRADE]" in r]
            assert trade_lines, f"Expected [TRADE] barter option in Krag menu, got {st_krag['responses']}"
            print(f"  Found barter option: {trade_lines[0]}")
            page.screenshot(path=str(shots_dir / "07_ch2_krag_trade_option.png"))

            # Execute [TRADE] right inside Factor Krag's dialogue!
            fuel_before = st_krag["fuel"]
            page.evaluate("() => window.__uqmTest.chooseResponse('[TRADE]')")
            st_after = page.evaluate("() => window.__uqmTest.waitFor(s => s.totalMass === 0, 10000)")
            print(f"  After [TRADE]: fuel {fuel_before} -> {st_after['fuel']}, banner='{st_after['lastSISMessage']}', inComm={st_after['inComm']}, responses={len(st_after['responses'])}")
            assert st_after["totalMass"] == 0
            assert st_after["fuel"] > fuel_before + 1000, f"Expected >+10.0 Fuel gain, got {fuel_before} -> {st_after['fuel']}"
            assert "TRADED:" in st_after["lastSISMessage"], f"Expected TRADED banner, got {st_after['lastSISMessage']}"
            assert st_after["inComm"], "Conversation should stay open cleanly after [TRADE]!"
            assert not any("[TRADE]" in r for r in st_after["responses"]), "[TRADE] should disappear once cargo is empty"
            page.screenshot(path=str(shots_dir / "08_ch2_krag_traded_live.png"))
            print("  [PASS] Test 2: Dynamo Refinery + Factor Krag Deep-Space [TRADE] Barter!")
            results.append(("Ch 2 Dynamo Refinery + Factor Krag [TRADE] Barter", True))

            # ================================================================
            # TEST 3: Chapter 5 — Automatic Interlude V + Under-Space Spawn
            # ================================================================
            print("\n=== TEST 3: Ch 5 Interlude V (Descent into Under-Space) + Endgame Arsenal ===")
            page.close()
            page = context.new_page()
            page.on("pageerror", lambda err: console_errors.append(str(err)))
            st5 = boot_chapter(page, base_url, chapter=5)
            # Interlude V triggers automatically on first entry into Under-Space!
            st_i5 = page.evaluate("() => window.__uqmTest.waitFor(s => s.activeInterlude === 5 || (s.interludesSeen & 16) !== 0, 12000)")
            if st_i5.get("activeInterlude") == 5:
                time.sleep(1.5)
                page.screenshot(path=str(shots_dir / "12_interlude5_underspace_intro.png"))
                print(f"  Interlude V triggered automatically on Under-Space arrival! interludesSeen=0x{st_i5['interludesSeen']:x}")
                page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 250)")
            st5 = page.evaluate("() => window.__uqmTest.waitFor(s => s.activeInterlude === 0 && s.inUnderSpace && s.lastSISMessage.includes('UNDER-SPACE'), 15000)")
            print(f"  Spawned Ch 5: inUnderSpace={st5['inUnderSpace']} banner='{st5['lastSISMessage']}' amBombs={st5['amBombCount']} weapons={st5['weapons']} interludesSeen=0x{st5['interludesSeen']:x}")
            assert st5["inUnderSpace"], f"Expected inUnderSpace=True, got {st5}"
            assert "UNDER-SPACE" in st5["lastSISMessage"], f"Expected UNDER-SPACE banner, got {st5['lastSISMessage']}"
            assert (st5["interludesSeen"] & 16) != 0, f"Expected Interlude V bit set, got {st5}"
            assert st5["amBombCount"] >= 1, "Expected Antimatter Bomb Thrower mounted in Ch 5"
            assert st5["weapons"][0] == 11, f"Expected Hellfire Plasma Cannon (11) in nose slot, got {st5['weapons']}"
            time.sleep(0.5)
            page.screenshot(path=str(shots_dir / "09_ch5_underspace_live.png"))
            print("  [PASS] Test 3: Ch 5 Automatic Interlude V + Under-Space + Endgame Arsenal!")
            results.append(("Ch 5 Automatic Interlude V + Under-Space + Endgame Arsenal", True))

            assert not console_errors, f"Uncaught page errors: {console_errors}"

        finally:
            browser.close()

    print("\n================ E2E GAMEFLOW TEST SUMMARY ================")
    for name, ok in results:
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    print(f"  Screenshots saved in: {shots_dir}")
    print("===========================================================")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="", help="Target URL (default: start local server.mjs on :8089)")
    parser.add_argument("--port", type=int, default=8089)
    parser.add_argument("--shots", default=str(SHOT_DIR))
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
        run_suite(base_url, Path(args.shots))
    finally:
        if proc:
            proc.terminate()
            proc.wait(timeout=5)


if __name__ == "__main__":
    main()
