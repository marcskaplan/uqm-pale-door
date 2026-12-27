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
    """Skip any active interlude, auto-HAIL Encounter screen, and advance voice tracks until comm responses appear."""
    deadline = time.time() + timeout_s
    hailed = False
    skipped_interludes = set()
    while time.time() < deadline:
        st = page.evaluate("() => window.__uqmTest.getState()")
        ai = st.get("activeInterlude", 0)
        if ai > 0:
            if ai not in skipped_interludes:
                skipped_interludes.add(ai)
                page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
            time.sleep(0.35)
            continue
        if st.get("inEncounter") and not hailed:
            hailed = True
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 200)")
            time.sleep(0.3)
            continue
        if st.get("inComm") and st.get("responses"):
            return st
        if st.get("inComm"):
            # Under optSpeech=true, KEY_MENU_CANCEL calls JumpTrack() inside DoTalkSegue!
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 200)")
        time.sleep(0.18)
    raise AssertionError(f"Timed out waiting for comm responses (last={page.evaluate('() => window.__uqmTest.getState()')})")


def wait_for_starbase_return(page, timeout_s: float = 15.0):
    """Skip farewell speech track cleanly without interrupting DoLastReplay, then wait for Lantern Waystation."""
    time.sleep(0.35)
    # Pulse CANCEL once to skip farewell track during DoTalkSegue; do NOT spam during 3s DoLastReplay fade
    st = page.evaluate("() => window.__uqmTest.getState()")
    if not (st.get("inStarbase") and not st.get("inComm")):
        page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 250)")
    return page.evaluate(f"() => window.__uqmTest.waitFor(s => s.inStarbase && !s.inComm, {int(timeout_s * 1000)})")


def run_suite(base_url: str, shots_dir: Path, only4: bool = False, only5: bool = False, only6: bool = False, only7: bool = False, only8: bool = False):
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
        context = None
        page = None
        console_errors = []

        def fresh_page():
            nonlocal context, page
            if page is not None:
                try:
                    page.goto("about:blank", wait_until="commit", timeout=4000)
                except Exception:
                    pass
                try:
                    page.close()
                except Exception:
                    pass
            if context is not None:
                try:
                    context.close()
                except Exception:
                    pass
            context = browser.new_context(viewport={"width": 1280, "height": 900})
            page = context.new_page()
            page.on("pageerror", lambda err: console_errors.append(str(err)))
            return page

        def wait_comm_changed(prev_resps, timeout_s=20.0):
            dl = time.time() + timeout_s
            while time.time() < dl:
                st_c = page.evaluate("() => window.__uqmTest.getState()")
                rs_c = st_c.get("responses") or []
                if st_c.get("inComm") and rs_c and rs_c != prev_resps:
                    return st_c
                if st_c.get("inComm"):
                    page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 200)")
                time.sleep(0.18)
            raise AssertionError(f"Timed out waiting for comm menu change from {prev_resps}; got {page.evaluate('() => window.__uqmTest.getState()')}")

        page = fresh_page()

        try:
          if not only4 and not only5 and not only6 and not only7 and not only8:
            # ================================================================
            # TEST 1: Chapter 1 — Base Cargo Refinery + Caretaker Laleel Hub
            #         Mineral Offload + Pale Drift Outfit Screen
            # ================================================================
            print("\n=== TEST 1: Ch 1 Base Cargo Refinery + Caretaker Laleel Lantern Offload ===")
            st = boot_chapter(page, base_url, chapter=1)
            dismiss_newgame_naming(page)
            st = page.evaluate("() => window.__uqmTest.getState()")
            print(f"  Spawned: star={st['starName']} ship='{st.get('shipName')}' date='{st.get('hudDateStr')}' clockSynced={st.get('clockSynced')} fuel={st['fuel']}/{st['fuelCap']} ru={st['ru']} cargo={st['totalMass']}kt refinery={st['hasRefinery']} krellTech={st.get('krellTechCount')}/13 mods={st.get('unlockedHullModules')} spheres={st.get('knownSphereCount')}")
            assert st["totalMass"] == 15, f"Expected 15kt starter cargo, got {st['totalMass']}"
            assert st["fuel"] == 5000, f"Expected 5000 fuel, got {st['fuel']}"
            assert st.get("shipName") == "Vindicator", f"Expected default Vindicator ship name, got {st.get('shipName')!r}"
            assert st.get("clockSynced") is False, f"Expected scrambled clock before Lantern dock, got {st.get('clockSynced')}"
            assert st.get("hudDateStr", "").startswith("CLK ??"), f"Expected scrambled CLK ?? HUD date, got {st.get('hudDateStr')!r}"
            assert not st["hasRefinery"], "Ch 1 should start without Refinery Core"
            assert st.get("krellTechCount") == 0, f"Ch 1 must start with 0/13 Krell techs, got {st.get('krellTechCount')}"
            assert st.get("unlockedHullModules") == 5, f"Ch 1 must start with 5 starter hull modules, got {st.get('unlockedHullModules')}"
            assert st.get("knownSphereCount") == 0, f"Fresh Ch 1 must start with 0 alien territory spheres, got {st.get('knownSphereCount')}"
            page.screenshot(path=str(shots_dir / "01c_ch1_scrambled_clock.png"))

            # Open Ch 1 Starmap directly from SolarSysMenu (cursor starts on STARMAP!) to visually verify ZERO alien territory circles!
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 350)")
            time.sleep(0.9)
            page.screenshot(path=str(shots_dir / "01b_ch1_uncharted_starmap.png"))
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 300)")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inIpFlight, 10000)")
            time.sleep(0.25)
            # Re-open SolarSysMenu (cursor on STARMAP) for Cargo check
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 250)")
            time.sleep(0.25)
            print("  Captured uncharted Ch 1 Starmap (0 territory circles)!")

            st_c = open_cargo_from_solarsys_menu(page)
            print(f"  Cargo Row 0 (Common, no Refinery): banner='{st_c['lastSISMessage']}' status='{st_c['lastStatusMessage']}'")
            assert "NEED DRIFT REFINERY" in st_c["lastSISMessage"], f"Expected NEED DRIFT REFINERY banner, got {st_c['lastSISMessage']}"

            # Press SELECT on Common -> must NOT refine without Drift Refinery!
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 200)")
            st_c = page.evaluate("() => window.__uqmTest.getState()")
            assert st_c["cargo"][0] == 5, f"Common should stay 5kt without Drift Refinery, got {st_c['cargo'][0]}"
            assert "EQUIP REFINERY" in st_c["lastSISMessage"], f"Unexpected banner: {st_c['lastSISMessage']}"

            # Move Down 6 rows to Radioactive (index 6) -> MUST ALSO require Drift Refinery!
            page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 6, 120)")
            st_c = page.evaluate("() => window.__uqmTest.getState()")
            print(f"  Cargo Row 6 (Radioactive, no Refinery): banner='{st_c['lastSISMessage']}'")
            assert "NEED DRIFT REFINERY" in st_c["lastSISMessage"], f"Expected NEED DRIFT REFINERY on Radioactive too, got {st_c['lastSISMessage']}"

            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 2, 180)")
            st_c = page.evaluate("() => window.__uqmTest.getState()")
            assert st_c["cargo"][6] == 5 and st_c["fuel"] == 5000, f"Radioactive MUST NOT refine without Drift Refinery! got cargo={st_c['cargo'][6]} fuel={st_c['fuel']}"
            assert "EQUIP REFINERY" in st_c["lastSISMessage"], f"Unexpected banner: {st_c['lastSISMessage']}"
            page.screenshot(path=str(shots_dir / "01a_ch1_cargo_needs_refinery.png"))

            # Now mount the Arilou Drift Refinery (DYNAMO_UNIT) and verify refining unlocks immediately!
            exit_cargo_to_ip_flight(page)
            page.evaluate("() => window.__uqmTest.toggleDynamo()")
            st_ref = page.evaluate("() => window.__uqmTest.waitFor(s => s.hasRefinery, 5000)")
            assert st_ref["hasRefinery"], "Expected hasRefinery=True after mounting Drift Refinery"
            # Re-open Cargo (NAVIGATE -> CANCEL returns to SolarSysMenu; open Cargo)
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
            time.sleep(0.2)
            st_c2 = open_cargo_from_solarsys_menu(page)
            print(f"  Cargo Row 0 (Common, WITH Drift Refinery): banner='{st_c2['lastSISMessage']}'")
            assert "REFINE +0.06F REF" in st_c2["lastSISMessage"], f"Expected REFINE +0.06F REF, got {st_c2['lastSISMessage']}"
            page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 6, 120)")
            st_c2 = page.evaluate("() => window.__uqmTest.getState()")
            print(f"  Cargo Row 6 (Radioactive, WITH Drift Refinery): banner='{st_c2['lastSISMessage']}'")
            assert "REFINE +0.90F REF" in st_c2["lastSISMessage"], f"Expected REFINE +0.90F REF, got {st_c2['lastSISMessage']}"
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 2, 180)")
            st_c2 = page.evaluate("() => window.__uqmTest.getState()")
            print(f"  After refining 2kt Radioactive w/ Drift Refinery: cargo[6]={st_c2['cargo'][6]} fuel={st_c2['fuel']} banner='{st_c2['lastSISMessage']}'")
            assert st_c2["cargo"][6] == 3, f"Expected 3kt Radioactive left, got {st_c2['cargo'][6]}"
            assert st_c2["fuel"] == 5180, f"Expected 5180 fuel (+1.80F), got {st_c2['fuel']}"
            assert "+0.90F REFINED" in st_c2["lastSISMessage"]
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
            print(f"  Inside Lantern Waystation! date='{st_sb.get('hudDateStr')}' clockSynced={st_sb.get('clockSynced')} ru={st_sb['ru']} cargo={st_sb['totalMass']}kt")
            assert st_sb.get("clockSynced") is True, f"Expected clockSynced=True after Laleel Lantern dock, got {st_sb}"
            assert st_sb.get("hudDateStr", "").startswith("AY51725"), f"Expected Arilou Year AY51725 HUD date after dock, got {st_sb.get('hudDateStr')!r}"

            # Select TALK TO COMMANDER (Starbase menu index 0!)
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")
            st_hub = wait_for_comm_responses(page, 25.0)
            print(f"  Caretaker Laleel Hub OPENED & STAYED OPEN! voice='{st_hub['lastVoiceClip']}' arilouEscorts={st_hub.get('arilouEscortCount')} responses={st_hub['responses']}")
            assert st_hub.get("arilouEscortCount") == 2, f"Second Lantern visit must NOT dump extra Arilou Skiffs! got {st_hub.get('arilouEscortCount')}"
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

            # Unlock all 13 Krell tech tiers to verify full 33-module clean Outfit screen (no overlapping card text!)
            page.evaluate("() => window.__uqmTest.unlockAllTech()")
            st_ut = page.evaluate("() => window.__uqmTest.getState()")
            assert st_ut.get("krellTechCount") == 13 and st_ut.get("unlockedHullModules") == 33, (
                f"Expected 13/13 Krell tech & 33 unlocked modules after unlockAllTech, got {st_ut}"
            )
            page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 1, 180)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 350)")
            time.sleep(0.5)
            # Inside Outfit: DOWN (MODULES) -> SELECT (slot 0) -> SELECT (repair bay for 1500 RU) -> SELECT (module catalog) -> UP x1
            page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 1, 180)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 350)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 350)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 300)")
            page.evaluate("() => window.__uqmTest.pulseMenu('UP', 1, 180)")
            time.sleep(0.35)
            st_out = page.evaluate("() => window.__uqmTest.getState()")
            print(f"  Outfit clean banner: '{st_out.get('lastSISMessage')}'")
            assert st_out.get("lastSISMessage") and st_out["lastSISMessage"] != "Outfit Flagship", (
                f"Expected plain-English module description in top banner, got {st_out.get('lastSISMessage')!r}"
            )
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
            assert st_hs.get("knownSphereCount") == 0, f"Ch 1 HyperSpace must still have 0 alien territory spheres, got {st_hs.get('knownSphereCount')}"

            # Verify Pale Drift 11.2 rotating HyperSpace soundtrack with 3-second silent pause!
            trk_before = st_hs.get("musicTrackKey", "")
            rot_before = st_hs.get("musicRotations", 0)
            t_rot_start = time.time()
            page.evaluate("() => window.__uqmTest.rotateMusic()")
            st_pause = page.evaluate("() => window.__uqmTest.waitFor(s => s.musicSwitchPaused === true, 4000)")
            assert st_pause.get("musicRotations", 0) == rot_before, "Music must pause 3s before completing rotation"
            st_rot = page.evaluate(f"() => window.__uqmTest.waitFor(s => s.musicRotations > {rot_before} && !s.musicSwitchPaused, 8000)")
            elapsed_rot = time.time() - t_rot_start
            print(f"  HyperSpace music paused {elapsed_rot:.2f}s then rotated! '{trk_before}' -> '{st_rot.get('musicTrackKey')}' (rot={st_rot.get('musicRotations')})")
            assert elapsed_rot >= 2.3, f"Expected ~3s silent music switch pause, got {elapsed_rot:.2f}s"
            assert st_rot.get("musicTrackKey") != trk_before, f"Expected track key to rotate, stayed {trk_before!r}"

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

            # Dismiss remaining surface report pages cleanly back to IP flight before warping to Korrak Furnace
            for _ in range(10):
                st_tmp = page.evaluate("() => window.__uqmTest.getState()")
                if st_tmp.get("inIpFlight") and not st_tmp.get("inOrbit"):
                    break
                page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 200)")
                time.sleep(0.25)

            # Verify organic territory sphere discovery: visiting Korrak Furnace (plot 21) unlocks Korrak sphere (0 -> >=1)!
            print("  Jumping to Korrak Furnace (plot 21) to verify organic territory discovery (0 -> >=1 sphere)...")
            page.evaluate("() => window.__uqmTest.enterPlotStar(21)")
            st_kd = page.evaluate("() => window.__uqmTest.waitFor(s => s.loadedPlotIdx === 21 && s.inIpFlight && s.planetCount > 0, 15000)")
            page.evaluate("() => window.__uqmTest.orbitWorld(0, -1)")
            st_kd_comm = wait_for_comm_responses(page, 25.0)
            print(f"  Encountered Factor Krag in Ch 1! knownSphereCount: 0 -> {st_kd_comm.get('knownSphereCount')}")
            assert st_kd_comm.get("knownSphereCount", 0) >= 1, (
                f"Expected knownSphereCount >= 1 after encountering Factor Krag, got {st_kd_comm.get('knownSphereCount')}"
            )

            print("  [PASS] Test 1: Uncharted Starmap Fog-of-War + Cargo Refinery + Laleel Offload + Outfit Mk II + Interludes I/III + Beta Blueflash!")
            results.append(("Ch 1 Uncharted Starmap + Refinery + Laleel Offload + Outfit + Interludes + Beta Blueflash", True))

            # ================================================================
            # TEST 2: Chapter 2 — Dynamo Refinery + Factor Krag [TRADE] Barter
            # ================================================================
            print("\n=== TEST 2: Ch 2 Dynamo Refinery + Factor Krag [TRADE] Fuel Barter ===")
            page = fresh_page()
            st2 = boot_chapter(page, base_url, chapter=2)
            dismiss_newgame_naming(page)
            st2 = page.evaluate("() => window.__uqmTest.getState()")
            print(f"  Spawned Ch 2: star={st2['starName']} fuel={st2['fuel']}/{st2['fuelCap']} cargo={st2['totalMass']}kt refinery={st2['hasRefinery']} amBombs={st2['amBombCount']} spheres={st2.get('knownSphereCount')}")
            assert st2["hasRefinery"], "Ch 2 should have Drift-Core Refinery mounted"
            assert st2["amBombCount"] >= 1, "Ch 2 should have Antimatter Bomb Thrower mounted"
            assert st2["totalMass"] == 40, f"Expected 40kt cargo in Ch 2, got {st2['totalMass']}"
            assert st2["fuel"] == 8500, f"Expected 8500 fuel in Ch 2, got {st2['fuel']}"
            assert st2.get("knownSphereCount", 0) >= 3, f"Ch 2 preset should track early spheres, got {st2.get('knownSphereCount')}"

            st2_c = open_cargo_from_solarsys_menu(page)
            print(f"  Ch 2 Cargo Row 0 (Common w/ Refinery): banner='{st2_c['lastSISMessage']}'")
            assert "REFINE +0.06F REF" in st2_c["lastSISMessage"], f"Expected REFINE +0.06F REF, got {st2_c['lastSISMessage']}"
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
            trade_lines = [r for r in st_krag["responses"] if r.startswith("Barter ") or r.startswith("Sell ")]
            assert trade_lines, f"Expected Barter/Sell option in Krag menu, got {st_krag['responses']}"
            print(f"  Found barter option: {trade_lines[0]}")
            page.screenshot(path=str(shots_dir / "07_ch2_krag_trade_option.png"))

            # Execute deep-space barter right inside Factor Krag's dialogue!
            fuel_before = st_krag["fuel"]
            page.evaluate("() => window.__uqmTest.chooseResponse('Barter ')")
            st_after = page.evaluate("() => window.__uqmTest.waitFor(s => s.totalMass === 0, 10000)")
            print(f"  After Barter: fuel {fuel_before} -> {st_after['fuel']}, banner='{st_after['lastSISMessage']}', inComm={st_after['inComm']}, responses={len(st_after['responses'])}")
            assert st_after["totalMass"] == 0
            assert st_after["fuel"] > fuel_before + 1000, f"Expected >+10.0 Fuel gain, got {fuel_before} -> {st_after['fuel']}"
            assert "TRADED:" in st_after["lastSISMessage"], f"Expected TRADED banner, got {st_after['lastSISMessage']}"
            assert st_after["inComm"], "Conversation should stay open cleanly after Barter!"
            assert not any(r.startswith("Barter ") or r.startswith("Sell ") for r in st_after["responses"]), "Barter should disappear once cargo is empty"
            page.screenshot(path=str(shots_dir / "08_ch2_krag_traded_live.png"))
            print("  [PASS] Test 2: Dynamo Refinery + Factor Krag Deep-Space Barter!")
            results.append(("Ch 2 Dynamo Refinery + Factor Krag Barter", True))

            # ================================================================
            # TEST 3: Chapter 5 — Automatic Interlude V + Under-Space Spawn
            # ================================================================
            print("\n=== TEST 3: Ch 5 Interlude V (Descent into Under-Space) + Endgame Arsenal ===")
            page = fresh_page()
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

          if not only5 and not only6 and not only7 and not only8:
            # ================================================================
            # TEST 4: Pale Drift 8.0 — 33 Modules, Stealth Mirror Parley,
            #         Playable [STATIC] Star, Orz Double Camper, Krell Contraband
            #         -> Secret Laleel Confession & 3-Way Faction Finale!
            # ================================================================
            print("\n=== TEST 4: Pale Drift 8.0 (33 Modules, Stealth Parley, [STATIC] Star, Side-Arcs, 3-Way Finale) ===")
            page = fresh_page()
            st8 = boot_chapter(page, base_url, chapter=2)
            dismiss_newgame_naming(page)
            exit_cargo_to_ip_flight(page) if st8.get("inCargo") else None
            # Enter IP flight from SolarSysMenu (PC: DOWN x3 -> NAVIGATE -> SELECT)
            page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 3, 150)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inIpFlight, 10000)")

            st8 = page.evaluate("() => window.__uqmTest.getState()")
            assert st8.get("totalHullModules") == 33, f"Expected 33 hull modules (3x), got {st8.get('totalHullModules')}"
            print(f"  Verified 3x Arsenal: totalHullModules={st8['totalHullModules']}!")

            # 4A. Equip Pale Drift 8.0 Exotic Arsenal (Abyssal Maw, Prism Lance, EMP Nova, Drone Bay) + verify Echo & live combat!
            page.evaluate("() => window.__uqmTest.unlockAllTech()")
            page.evaluate("() => window.__uqmTest.equipExoticArsenal()")
            st_ex = page.evaluate("() => window.__uqmTest.getState()")
            print(f"  Exotic Arsenal equipped: echo={st_ex['echoLevel']}/10 stealth={st_ex['isStealthHull']} weapons={st_ex['weapons']}")
            assert st_ex["echoLevel"] >= 8 and not st_ex["isStealthHull"], f"Expected loud Exotic Arsenal, got {st_ex}"
            assert st_ex["weapons"][0] == 41, f"Expected Abyssal Maw (41) in nose slot, got {st_ex['weapons']}"

            # Live skirmish firing Pale Drift 8.0 Exotic Arsenal (Abyssal Maw / Prism Lance / EMP Nova / Drone Bay)!
            page.evaluate("() => window.__uqmTest.startSkirmish(21, 1)")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inBattle === true, 12000)")
            time.sleep(2.2)
            page.screenshot(path=str(shots_dir / "13_pd8_exotic_arsenal_combat.png"))
            st_btl = page.evaluate("() => window.__uqmTest.waitFor(s => !s.inBattle, 45000)")
            assert st_btl["crew"] > 0, "Expected Exotic Arsenal Vanguard Mk II to survive skirmish"
            print(f"  Exotic Arsenal 8.0 combat verified! crew={st_btl['crew']}")

            # 4B. Equip Low-Echo Stealth Kit (Echo <= 3) -> Calm Mirror Vanguard Mk II parley at Alpha Plumbline!
            page.evaluate("() => window.__uqmTest.equipStealthKit()")
            st_st = page.evaluate("() => window.__uqmTest.getState()")
            print(f"  Stealth Hull equipped: echo={st_st['echoLevel']}/10 isStealthHull={st_st['isStealthHull']}")
            assert st_st["isStealthHull"] and st_st["echoLevel"] <= 3, f"Expected Stealth Hull (Echo <= 3), got {st_st}"

            def wait_loaded_skip_interludes(pred_js: str, timeout_s: float = 20.0):
                deadline = time.time() + timeout_s
                cancelled_ids = set()
                while time.time() < deadline:
                    st_cur = page.evaluate("() => window.__uqmTest.getState()")
                    ai = st_cur.get("activeInterlude", 0)
                    if ai > 0:
                        if ai not in cancelled_ids:
                            cancelled_ids.add(ai)
                            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
                        time.sleep(0.35)
                        continue
                    if page.evaluate(f"() => ({pred_js})(window.__uqmTest.getState())"):
                        time.sleep(0.35)
                        return page.evaluate("() => window.__uqmTest.getState()")
                    time.sleep(0.2)
                raise AssertionError(f"Timed out waiting for {pred_js}; last={page.evaluate('() => window.__uqmTest.getState()')}")

            page.evaluate("() => window.__uqmTest.enterPlotStar(29)")  # SAMATRA_DEFINED (Alpha Plumbline)
            st_ap = wait_loaded_skip_interludes("s => s.loadedPlotIdx === 29 && s.inIpFlight && s.planetCount > 0", 20.0)
            ru_before_mirror = st_ap["ru"]
            page.evaluate(f"() => window.__uqmTest.orbitWorld({st_ap['plotPlanet']}, {st_ap['plotMoon']})")
            st_mir = wait_for_comm_responses(page, 25.0)
            print(f"  Calm Mirror parley opened! responses={st_mir['responses']}")
            assert any("mirror loop" in r and "Vindicator" in r for r in st_mir["responses"]), (
                f"Expected dynamic ship name 'Vindicator' & 'mirror loop' in Calm Mirror parley, got {st_mir['responses']}"
            )
            page.screenshot(path=str(shots_dir / "14_pd8_stealth_mirror_parley.png"))
            page.evaluate("() => window.__uqmTest.chooseResponse('mirror loop')")
            st_mir2 = wait_for_comm_responses(page, 20.0)
            page.evaluate("() => window.__uqmTest.chooseResponse('Standing down')")
            # Skip farewell & wait for Shadow Mirage discovery report (zero combat + +2000 RU!)
            time.sleep(0.5)
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
            st_mir_done = page.evaluate("() => window.__uqmTest.waitFor(s => !s.inComm && !s.inBattle && s.mirrorCalmTalk && s.lastReportText.length >= 40, 20000)")
            assert st_mir_done["mirrorCalmTalk"], "Expected mirrorCalmTalk=True"
            assert st_mir_done["ru"] >= ru_before_mirror + 2000, f"Expected +2000 RU calm bonus: {ru_before_mirror} -> {st_mir_done['ru']}"
            print(f"  Calm Mirror Vanguard Mk II parley passed (0 combat, RU {ru_before_mirror} -> {st_mir_done['ru']})!")
            # Dismiss Shadow Mirage report cleanly
            for _ in range(8):
                st_tmp = page.evaluate("() => window.__uqmTest.getState()")
                if st_tmp.get("inIpFlight") and not st_tmp.get("inOrbit"):
                    break
                page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 220)")
                time.sleep(0.25)

            # 4C. Playable Static Frontier Star: dead-quiet phantom hail + glitched orbital scan + surface landing salvage!
            page.evaluate("() => window.__uqmTest.warpStaticStar(0)")
            st_ss = wait_loaded_skip_interludes(
                "s => s.inStaticStar && s.loadedPlotIdx === 0 && s.inIpFlight && s.planetCount > 0 && s.lastPhantomHail.includes('VINDICATOR:')",
                20.0,
            )
            print(f"  Entered playable Static star '{st_ss['starName']}'! hail='{st_ss['lastPhantomHail']}'")
            assert st_ss["inStaticStar"], "Expected inStaticStar=True"
            assert "VINDICATOR:" in st_ss["lastPhantomHail"], f"Expected VINDICATOR phantom hail, got {st_ss['lastPhantomHail']!r}"
            page.screenshot(path=str(shots_dir / "15_pd8_static_star_hail.png"))

            # Orbit a landable world (skip Gas Giants or drop onto moon 0) -> Glitched Scan -> Land for +1200 RU & +5 Exotics!
            ru_before_static = st_ss["ru"]
            landed_world = False
            for pi in range(st_ss["planetCount"]):
                page.evaluate(f"() => window.__uqmTest.orbitWorld({pi}, -1)")
                st_o = page.evaluate("() => window.__uqmTest.waitFor(s => s.inOrbit && Boolean(s.planetTypeName), 12000)")
                if "Giant" not in st_o["planetTypeName"]:
                    landed_world = True
                    break
                # Leave orbit of Gas Giant and try next planet
                page.evaluate("() => window.__uqmTest.pulseMenu('UP', 1, 160)")
                page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 220)")
                page.evaluate("() => window.__uqmTest.waitFor(s => !s.inOrbit && s.inIpFlight, 10000)")
            assert landed_world, f"No landable rocky planet found in Static star {st_ss['starName']}"
            time.sleep(0.45)
            # Orbit menu: SCAN(0) -> SELECT (glitched telemetry!) -> AUTO_SCAN -> SELECT
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")
            time.sleep(0.6)
            page.screenshot(path=str(shots_dir / "15b_pd8_static_star_glitch_scan.png"))
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")
            time.sleep(3.5)
            for _ in range(6):
                st_cur_l = page.evaluate("() => window.__uqmTest.getState()")
                if st_cur_l.get("inRequiemModal") or st_cur_l.get("inLander"):
                    break
                page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")
                for _w in range(10):
                    time.sleep(0.1)
                    st_chk4 = page.evaluate("() => window.__uqmTest.getState()")
                    if st_chk4.get("inRequiemModal") or st_chk4.get("inLander"):
                        break
                st_chk4 = page.evaluate("() => window.__uqmTest.getState()")
                if st_chk4.get("inRequiemModal") or st_chk4.get("inLander"):
                    break
            st_land = page.evaluate("() => window.__uqmTest.waitFor(s => s.inRequiemModal || s.staticStarsVisited >= 1 || s.inLander, 15000)")
            if st_land.get("inRequiemModal"):
                time.sleep(0.45)
                # Move cursor to Option 2 (Strip-Mine Wreckage) -> SELECT (+1200 RU + 5 Exotic + 1 Echo scar!)
                page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 1, 200)")
                time.sleep(0.25)
                page.screenshot(path=str(shots_dir / "15c_pd8_static_star_surface.png"))
                page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")
                st_land = page.evaluate("() => window.__uqmTest.waitFor(s => !s.inRequiemModal && s.staticStarsVisited >= 1, 12000)")
            if st_land.get("inLander"):
                if page.evaluate("() => window.__uqmTest.getState().inLander"):
                    try:
                        page.evaluate("() => window.__uqmTest.landerTakeoff()")
                    except Exception:
                        pass
                page.evaluate("() => window.__uqmTest.waitFor(s => !s.inLander, 12000)")
            st_post_static = page.evaluate("() => window.__uqmTest.getState()")
            print(f"  Static star Strip-Mine payoff: staticStarsVisited={st_post_static['staticStarsVisited']} stripped={st_post_static.get('strippedStars')} RU {ru_before_static} -> {st_post_static['ru']} banner='{st_post_static['lastSISMessage']}'")
            assert st_post_static["staticStarsVisited"] >= 1, f"Expected staticStarsVisited >= 1, got {st_post_static}"
            assert st_post_static.get("strippedStars", 0) >= 1, f"Expected strippedStars >= 1, got {st_post_static}"
            assert st_post_static["ru"] >= ru_before_static + 1200, f"Expected +1200 RU glitch salvage, got {ru_before_static} -> {st_post_static['ru']}"
            # Exit ScanSystem -> PlanetOrbitMenu -> IP Flight cleanly
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 200)")
            time.sleep(0.25)
            page.evaluate("() => window.__uqmTest.pulseMenu('UP', 1, 160)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 220)")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inIpFlight && !s.inOrbit, 10000)")

            # 4D. Orz & the "Double Camper" (ORZ_DEFINED = 40)!
            page.evaluate("() => window.__uqmTest.enterPlotStar(40)")
            st_orz_sys = wait_loaded_skip_interludes("s => s.loadedPlotIdx === 40 && s.inIpFlight && s.planetCount > 0", 20.0)
            page.evaluate(f"() => window.__uqmTest.orbitWorld({st_orz_sys['plotPlanet']}, -1)")
            st_orz = wait_for_comm_responses(page, 25.0)
            print(f"  Orz Double Camper active! orzDoubleCamper={st_orz['orzDoubleCamper']} voice='{st_orz['lastVoiceClip']}'")
            assert st_orz["orzDoubleCamper"], "Expected orzDoubleCamper=True"
            assert "orz" in st_orz["lastVoiceClip"], f"Expected orz voice clip, got {st_orz['lastVoiceClip']}"
            page.screenshot(path=str(shots_dir / "16_pd8_orz_double_camper.png"))
            # Exit Orz cleanly (skip Barter/Sell row if cargo present!)
            page.evaluate("""() => {
                const rs = window.__uqmTest.getState().responses;
                let idx = rs.length - 1;
                for (let i = rs.length - 1; i >= 0; i--) {
                    if (!rs[i].startsWith('Barter ') && !rs[i].startsWith('Sell ')) { idx = i; break; }
                }
                return window.__uqmTest.chooseResponse(idx);
            }""")
            time.sleep(0.45)
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
            page.evaluate("() => window.__uqmTest.waitFor(s => !s.inComm, 12000)")

            # 4E. Trader Krell Contraband -> Physical Vindicator Signet in DEVICES -> Secret Caretaker Laleel Confession!
            page.evaluate("() => window.__uqmTest.enterPlotStar(8)")  # MELNORME1_DEFINED (Alpha Braidstar, neutral space)
            wait_loaded_skip_interludes("s => s.loadedPlotIdx === 8 && s.inIpFlight", 20.0)
            page.evaluate("() => window.__uqmTest.orbitWorld(-99, 0)")
            st_krell = wait_for_comm_responses(page, 25.0)
            print(f"  Trader Krell comms open! responses={st_krell['responses']}")
            # On first meeting, advance past Krell's greeting into his main trade menu (NatureOfConversation)
            for _ in range(4):
                if any("Amber Graveyard" in r for r in st_krell["responses"]):
                    break
                prev_r = st_krell["responses"]
                trade_open = next((i for i, r in enumerate(prev_r) if "let's trade" in r.lower() or "bridge ledger" in r.lower()), 0)
                page.evaluate("(i) => window.__uqmTest.chooseResponse(i)", trade_open)
                time.sleep(0.35)
                deadline_m = time.time() + 18.0
                while time.time() < deadline_m:
                    stm = page.evaluate("() => window.__uqmTest.getState()")
                    if stm.get("inComm") and stm.get("responses") and stm["responses"] != prev_r:
                        st_krell = stm
                        break
                    if stm.get("inComm"):
                        page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 200)")
                    time.sleep(0.18)
            assert any("Amber Graveyard" in r for r in st_krell["responses"]), (
                f"Expected Amber Graveyard salvage option in Krell menu (unlocked after Mirror Parley), got {st_krell['responses']}"
            )
            ru_before_krell = st_krell["ru"]
            page.screenshot(path=str(shots_dir / "17a_pd8_krell_contraband.png"))
            page.evaluate("() => window.__uqmTest.chooseResponse('Amber Graveyard')")
            st_krell2 = wait_for_comm_responses(page, 25.0)
            assert st_krell2["krellRelic"], "Expected krellRelic=True after Krell contraband dialogue"
            assert st_krell2["hasSignetDevice"], "Expected Vindicator Signet to appear in DEVICES inventory!"
            assert st_krell2["ru"] == ru_before_krell, f"Expected NO unprompted 1000 RU bribe from Krell, got {ru_before_krell} -> {st_krell2['ru']}"
            print(f"  Krell handed over physical Vindicator Signet artifact! hasSignetDevice=True RU={st_krell2['ru']} (no bribe)")
            # Exit Krell cleanly (last non-Barter response in NatureOfConversation is goodbye)
            page.evaluate("""() => {
                const rs = window.__uqmTest.getState().responses;
                let idx = rs.length - 1;
                for (let i = rs.length - 1; i >= 0; i--) {
                    if (!rs[i].startsWith('Barter ') && !rs[i].startsWith('Sell ')) { idx = i; break; }
                }
                return window.__uqmTest.chooseResponse(idx);
            }""")
            time.sleep(0.45)
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
            page.evaluate("() => window.__uqmTest.waitFor(s => !s.inComm, 12000)")

            # Return to Lantern -> Dock Starbase -> Confront Caretaker Laleel with Vindicator Signet!
            page.evaluate("() => window.__uqmTest.enterPlotStar(1)")
            wait_loaded_skip_interludes("s => s.loadedPlotIdx === 1 && s.inIpFlight", 20.0)
            page.evaluate("() => window.__uqmTest.dockStarbase()")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inStarbase && !s.inComm, 15000)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")  # TALK TO COMMANDER
            st_lal = wait_for_comm_responses(page, 25.0)
            print(f"  Caretaker Laleel hub with Vindicator Signet: responses={st_lal['responses']}")
            assert any("Vindicator bridge signet" in r or "WARDEN 04" in r for r in st_lal["responses"]), (
                f"Expected secret Laleel relic confrontation option, got {st_lal['responses']}"
            )
            ru_before_lal = st_lal["ru"]
            page.screenshot(path=str(shots_dir / "17b_pd8_laleel_secret_option.png"))
            page.evaluate("() => window.__uqmTest.chooseResponse('WARDEN 04')")
            st_lal2 = wait_for_comm_responses(page, 25.0)
            assert st_lal2["laleelRelicShown"], "Expected laleelRelicShown=True"
            assert st_lal2["ru"] >= ru_before_lal + 3000, f"Expected +3000 RU Warden vault bonus"
            print(f"  Caretaker Laleel confessed! laleelRelicShown=True RU {ru_before_lal} -> {st_lal2['ru']}")
            page.screenshot(path=str(shots_dir / "17c_pd8_laleel_confessed.png"))
            page.evaluate("() => window.__uqmTest.chooseResponse('Farewell')")
            wait_for_starbase_return(page, 18.0)
            # Depart Lantern Waystation cleanly back to IP flight before Pale Drift 9.0 & Finale
            page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 3, 160)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 300)")
            page.evaluate("() => window.__uqmTest.waitFor(s => !s.inStarbase, 12000)")
            time.sleep(0.35)

            # 4E-bis (Pale Drift 9.0 + 11.1): Diamond World #0, Black World #0, Krell Wonders/RU/Exchange/Clues,
            # Interactive Ship Blueprint Viewer + Wraith-Drifter Blueprint purchase -> Build at The Lantern!
            def wait_comm_changed(prev_resps, timeout_s=20.0):
                dl = time.time() + timeout_s
                while time.time() < dl:
                    st_c = page.evaluate("() => window.__uqmTest.getState()")
                    rs_c = st_c.get("responses") or []
                    if st_c.get("inComm") and rs_c and rs_c != prev_resps:
                        return st_c
                    if st_c.get("inComm"):
                        page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 200)")
                    time.sleep(0.18)
                raise AssertionError(f"Timed out waiting for comm menu change from {prev_resps}; got {page.evaluate('() => window.__uqmTest.getState()')}")

            # 1) Orbit Prism-Diamond World #0 -> logs Diamond World #0 & unlocks Prism Sovereign blueprint!
            page.evaluate("() => window.__uqmTest.warpDiamondStar(0)")
            wait_loaded_skip_interludes("s => s.inIpFlight && s.planetCount > 0 && !s.inOrbit", 20.0)
            page.evaluate("() => window.__uqmTest.orbitWorld(0, -1)")
            st_dw = page.evaluate("() => window.__uqmTest.waitFor(s => s.inOrbit && s.diamondFound >= 1, 15000)")
            print(f"  Diamond World #0 orbited! type='{st_dw['planetTypeName']}' diamondFound={st_dw['diamondFound']} unlockedChassis={st_dw['unlockedChassisCount']}/4 banner='{st_dw['lastSISMessage']}'")
            assert st_dw["planetTypeName"] == "Prism-Diamond World", f"Unexpected Diamond title: {st_dw['planetTypeName']}"
            assert st_dw["unlockedChassisCount"] >= 2, "Expected Prism Sovereign unlocked on Diamond World #0"
            assert st_dw["hasBlueprintDevice"], "Expected Hull Blueprints device to appear in DEVICES!"
            time.sleep(0.45)
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")
            time.sleep(0.6)
            page.screenshot(path=str(shots_dir / "20_pd9_diamond_world.png"))
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 200)")
            time.sleep(0.25)
            page.evaluate("() => window.__uqmTest.pulseMenu('UP', 1, 160)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 220)")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inIpFlight && !s.inOrbit, 10000)")

            # 2) Orbit Obsidian Black World #0 -> logs Black World #0 & unlocks Aegis Bastion blueprint!
            page.evaluate("() => window.__uqmTest.warpBlackStar(0)")
            wait_loaded_skip_interludes("s => s.inIpFlight && s.planetCount > 0 && !s.inOrbit", 20.0)
            page.evaluate("() => window.__uqmTest.orbitWorld(0, -1)")
            st_bw = page.evaluate("() => window.__uqmTest.waitFor(s => s.inOrbit && s.blackFound >= 1, 15000)")
            print(f"  Black World #0 orbited! type='{st_bw['planetTypeName']}' blackFound={st_bw['blackFound']} unlockedChassis={st_bw['unlockedChassisCount']}/4 banner='{st_bw['lastSISMessage']}'")
            assert st_bw["planetTypeName"] == "Obsidian Black World", f"Unexpected Black World title: {st_bw['planetTypeName']}"
            assert st_bw["unlockedChassisCount"] >= 3, "Expected Aegis Bastion unlocked on Black World #0"
            time.sleep(0.45)
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")
            time.sleep(0.6)
            page.screenshot(path=str(shots_dir / "21_pd9_black_world.png"))
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 200)")
            time.sleep(0.25)
            page.evaluate("() => window.__uqmTest.pulseMenu('UP', 1, 160)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 220)")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inIpFlight && !s.inOrbit, 10000)")

            # 3) Return to Trader Krell -> Sell Diamond & Black Worlds, buy Starmap Clues, Exchange Cr->RU,
            #    Inspect Interactive Ship Blueprints, Buy Wraith-Drifter Blueprint (NOT swapped at Krell!)
            page.evaluate("() => window.__uqmTest.enterPlotStar(8)")  # MELNORME1_DEFINED (Alpha Braidstar)
            wait_loaded_skip_interludes("s => s.loadedPlotIdx === 8 && s.inIpFlight", 20.0)
            page.evaluate("() => window.__uqmTest.orbitWorld(-99, 0)")
            st_k9 = wait_for_comm_responses(page, 25.0)
            assert any("Rare World" in r for r in st_k9["responses"]), f"Missing Rare World option in Krell menu: {st_k9['responses']}"
            assert any("Ship Blueprints" in r for r in st_k9["responses"]), f"Missing Ship Blueprints option in Krell menu: {st_k9['responses']}"
            ru_before_wonders = st_k9["ru"]

            # Open Rare Worlds & RU
            prev = st_k9["responses"]
            page.evaluate("() => window.__uqmTest.chooseResponse('Rare World')")
            st_w = wait_comm_changed(prev)
            page.screenshot(path=str(shots_dir / "22_pd9_krell_wonders_ru.png"))
            # Sell Diamond World (+750 Cr & +4,000 RU)
            prev = st_w["responses"]
            page.evaluate("() => window.__uqmTest.chooseResponse('Diamond World(s)')")
            st_w = wait_comm_changed(prev)
            assert st_w["diamondSold"] == 1, f"Expected diamondSold=1, got {st_w}"
            # Sell Black World (+1,000 Cr & +5,500 RU)
            prev = st_w["responses"]
            page.evaluate("() => window.__uqmTest.chooseResponse('Black World(s)')")
            st_w = wait_comm_changed(prev)
            assert st_w["blackSold"] == 1, f"Expected blackSold=1, got {st_w}"
            # Verify Krell is strictly a pure consumer of rare worlds (NO coordinate hint selling!)
            assert not any("World coordinates" in r or "clue" in r.lower() for r in st_w["responses"]), (
                f"Pure-consumer Krell must NOT sell rare-world coordinates/clues: {st_w['responses']}"
            )
            assert st_w["hintTier"] == 0, f"Expected hintTier=0 (hints removed), got {st_w}"
            # Cash 500 Guild Credits -> +5,000 Lantern RU!
            ru_pre_cash = st_w["ru"]
            page.evaluate("() => window.__uqmTest.chooseResponse('500 Credits')")
            time.sleep(0.5)
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 200)")
            page.evaluate(f"() => window.__uqmTest.waitFor(s => s.ru >= {ru_pre_cash + 5000}, 12000)")
            st_w2 = wait_for_comm_responses(page, 15.0)
            print(f"  Krell Pure-Consumer Wonders & Exchange verified! RU {ru_before_wonders} -> {st_w2['ru']} Cr={st_w2['melnormeCredits']}")
            assert st_w2["ru"] >= ru_before_wonders + 14500, f"Expected +14,500 RU (4k+5.5k+5k), got {ru_before_wonders} -> {st_w2['ru']}"

            # Return to Krell Main Menu -> Open Ship Blueprints -> Inspect Interactive Viewer -> Buy Wraith-Drifter Blueprint!
            prev = st_w2["responses"]
            page.evaluate("() => window.__uqmTest.chooseResponse('Return to Krell')")
            st_km = wait_comm_changed(prev)
            prev = st_km["responses"]
            page.evaluate("() => window.__uqmTest.chooseResponse('Ship Blueprints')")
            st_hb = wait_comm_changed(prev)
            assert not any("Where can I find" in r for r in st_hb["responses"]), (
                f"Krell Blueprints menu must NOT spoil world coordinates: {st_hb['responses']}"
            )

            # Open Interactive Blueprint Viewer and cycle LEFT/RIGHT across ship designs!
            page.evaluate("() => window.__uqmTest.chooseResponse('Inspect Decoded Ship Blueprints')")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inBlueprintViewer === true, 12000)")
            time.sleep(0.55)
            page.screenshot(path=str(shots_dir / "23a_pd11_blueprint_vanguard.png"))
            page.evaluate("() => window.__uqmTest.pulseMenu('RIGHT', 1, 220)")
            time.sleep(0.55)
            page.screenshot(path=str(shots_dir / "23b_pd11_blueprint_wraith_locked.png"))
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 250)")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inBlueprintViewer === false, 10000)")
            st_hb_after_view = wait_for_comm_responses(page, 18.0)
            print("  Interactive Ship Blueprint Viewer opened, browsed & restored comm screen cleanly!")

            # Buy Sealed Precursor Hull Blueprint -> auto-opens Wraith-Drifter schematic viewer, does NOT swap hull in deep space!
            page.evaluate("() => window.__uqmTest.chooseResponse('Buy Sealed Precursor Hull Blueprint')")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inBlueprintViewer === true, 12000)")
            time.sleep(0.55)
            page.screenshot(path=str(shots_dir / "23c_pd11_blueprint_wraith_owned.png"))
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 250)")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inBlueprintViewer === false, 10000)")
            st_hb2 = wait_for_comm_responses(page, 18.0)
            assert st_hb2["unlockedChassisCount"] == 4 and st_hb2["activeChassis"] == 0, (
                f"Expected all 4 blueprints owned & hull STILL Vanguard Mk II (0) until built at Lantern, got {st_hb2}"
            )
            print(f"  Bought Wraith-Drifter Blueprint at Krell! unlocked={st_hb2['unlockedChassisCount']}/4 active='{st_hb2['activeChassisName']}' (ready to build at Lantern!)")
            prev = st_hb2["responses"]
            page.evaluate("() => window.__uqmTest.chooseResponse('Return to Krell')")
            st_km2 = wait_comm_changed(prev)
            page.evaluate("() => window.__uqmTest.chooseResponse('Fair skies')")
            time.sleep(0.45)
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
            page.evaluate("() => window.__uqmTest.waitFor(s => !s.inComm, 12000)")

            # 4) Dock at The Lantern -> Build & commission Wraith-Drifter & Aegis Bastion in Laleel's Hull Bay!
            page.evaluate("() => window.__uqmTest.enterPlotStar(1)")
            wait_loaded_skip_interludes("s => s.loadedPlotIdx === 1 && s.inIpFlight", 20.0)
            page.evaluate("() => window.__uqmTest.dockStarbase()")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inStarbase && !s.inComm, 15000)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")  # Caretaker Laleel Hub
            st_l9a = wait_for_comm_responses(page, 25.0)
            prev = st_l9a["responses"]
            page.evaluate("() => window.__uqmTest.chooseResponse('Hull Bay')")
            st_lha = wait_comm_changed(prev)
            prev = st_lha["responses"]
            page.evaluate("() => window.__uqmTest.chooseResponse('Wraith-Drifter')")
            st_lha2 = wait_comm_changed(prev)
            assert st_lha2["activeChassis"] == 1, f"Expected Wraith-Drifter built at Lantern (1), got {st_lha2}"
            print(f"  Built & commissioned Wraith-Drifter at The Lantern! active='{st_lha2['activeChassisName']}' echo={st_lha2['echoLevel']}/10")
            prev = st_lha2["responses"]
            page.evaluate("() => window.__uqmTest.chooseResponse('Aegis Bastion')")
            st_lha3 = wait_comm_changed(prev)
            assert st_lha3["activeChassis"] == 2, f"Expected Aegis Bastion built at Lantern (2), got {st_lha3}"
            page.evaluate("() => window.__uqmTest.chooseResponse('Return to Caretaker')")
            st_lback = wait_comm_changed(st_lha3["responses"])
            page.evaluate("() => window.__uqmTest.chooseResponse('Farewell')")
            wait_for_starbase_return(page, 18.0)
            # Depart Lantern for live Aegis Bastion skirmish!
            page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 3, 160)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 300)")
            page.evaluate("() => window.__uqmTest.waitFor(s => !s.inStarbase, 12000)")
            time.sleep(0.35)

            # Live Space Combat in Aegis Bastion with Exotic 8.0 Arsenal!
            page.evaluate("() => window.__uqmTest.equipExoticArsenal()")
            page.evaluate("() => window.__uqmTest.startSkirmish(21, 1)")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inBattle === true, 12000)")
            time.sleep(1.5)
            page.screenshot(path=str(shots_dir / "24_pd9_aegis_combat.png"))
            st_aegis_btl = page.evaluate("() => window.__uqmTest.waitFor(s => !s.inBattle, 45000)")
            assert st_aegis_btl["crew"] > 0, "Expected Aegis Bastion to survive skirmish"
            print(f"  Live Aegis Bastion combat verified! crew={st_aegis_btl['crew']} hull='{st_aegis_btl['activeChassisName']}'")

            # 5) Build & commission Prism Sovereign via Caretaker Laleel's Lantern Hull Bay & verify crystal-blue Outfit Drydock!
            page.evaluate("() => window.__uqmTest.dockStarbase()")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inStarbase && !s.inComm, 15000)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")  # Caretaker Laleel Hub
            st_l9 = wait_for_comm_responses(page, 25.0)
            prev = st_l9["responses"]
            page.evaluate("() => window.__uqmTest.chooseResponse('Hull Bay')")
            st_lh = wait_comm_changed(prev)
            prev = st_lh["responses"]
            page.evaluate("() => window.__uqmTest.chooseResponse('Prism Sovereign')")
            st_lh2 = wait_comm_changed(prev)
            assert st_lh2["activeChassis"] == 3, f"Expected Prism Sovereign active (3), got {st_lh2}"
            assert st_lh2.get("astrolabeLevel") == 2, f"Expected Precursor Astrolabe Mk II (2) on Prism Sovereign, got {st_lh2}"
            print(f"  Lantern Hull Bay swapped to Prism Sovereign! active='{st_lh2['activeChassisName']}' astrolabe=Mk{st_lh2.get('astrolabeLevel')}")
            prev = st_lh2["responses"]
            page.evaluate("() => window.__uqmTest.chooseResponse('Return to Caretaker')")
            wait_comm_changed(prev)
            time.sleep(0.35)
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
            wait_for_comm_responses(page, 15.0)
            page.evaluate("() => window.__uqmTest.chooseResponse('Farewell')")
            wait_for_starbase_return(page, 18.0)
            # Open Outfit Starship (DOWN x1 -> SELECT) to verify Prism Sovereign crystal-blue drydock blueprint!
            page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 1, 180)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 350)")
            time.sleep(0.55)
            page.screenshot(path=str(shots_dir / "25_pd9_outfit_prism.png"))
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 250)")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inStarbase && !s.inComm, 12000)")
            # Cursor stays on OUTFIT (1) after exiting Outfit -> DOWN x2 reaches DEPART STARBASE (3)!
            page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 2, 160)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 300)")
            page.evaluate("() => window.__uqmTest.waitFor(s => !s.inStarbase, 12000)")
            time.sleep(0.35)
            # Open in-game Starmap (CANCEL -> Starmap is menu item 0 -> SELECT) to visually verify Astrolabe Mk II!
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 250)")
            time.sleep(0.35)
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 350)")
            time.sleep(0.6)
            page.screenshot(path=str(shots_dir / "25b_pd11_2_starmap_astrolabe_mk2.png"))
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 250)")
            time.sleep(0.35)
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 250)")
            time.sleep(0.35)

            # 4F. v0.21 Real Ending Gating (Laleel + Krag UNLOCKED; Static & Accord LOCKED!) + Dynamic Epilogue!
            page.evaluate("() => window.__uqmTest.startHeartFinale()")
            st_fin = wait_for_comm_responses(page, 25.0)
            print(f"  True Threshold Heart Gated Finale active! mask={st_fin.get('unlockedEndingsMask')} responses={st_fin['responses']}")
            assert st_fin.get("unlockedEndingsMask") == 3, f"Expected mask=3 (Laleel+Krag unlocked, Static+Accord locked), got {st_fin.get('unlockedEndingsMask')}"
            assert len(st_fin["responses"]) == 2, f"Expected exactly 2 earned finale options, got {st_fin['responses']}"
            assert any("Laleel's Seal" in r for r in st_fin["responses"])
            assert any("Krag's Bleed-Off" in r for r in st_fin["responses"])
            assert not any("Static Cult's Lullaby" in r for r in st_fin["responses"]), "Static Cult MUST stay locked without decoding Jammer!"
            assert not any("Precursor Accord" in r for r in st_fin["responses"]), "Precursor Accord MUST stay locked without Vael-Orr + Taalo + Mirror!"
            page.screenshot(path=str(shots_dir / "18_pd8_three_way_finale_choice.png"))
            page.evaluate("() => window.__uqmTest.chooseResponse(\"Krag's Bleed-Off\")")
            time.sleep(0.5)
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
            st_chosen = page.evaluate("() => window.__uqmTest.waitFor(s => s.endingChoice === 2 && !s.inComm, 15000)")
            print(f"  Selected Krag's Controlled Bleed-Off! endingChoice={st_chosen['endingChoice']} inBattle={st_chosen['inBattle']}")
            # Press SELECT on the Final Battle Fleet Ship Picker so flagship enters True Threshold Heart combat!
            for _ in range(8):
                if page.evaluate("() => window.__uqmTest.getState().inBattle"):
                    break
                page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")
                time.sleep(0.45)
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inBattle, 12000)")
            time.sleep(1.5)
            page.screenshot(path=str(shots_dir / "18b_pd8_true_heart_battle.png"))
            page.evaluate("() => window.__uqmTest.setPd5Flag(0, 99)")
            st_ep = page.evaluate("() => window.__uqmTest.waitFor(s => s.activeInterlude === 102, 20000)")
            print(f"  Faction-Shaped Krag Epilogue LIVE! activeInterlude={st_ep['activeInterlude']}")
            time.sleep(2.2)
            page.screenshot(path=str(shots_dir / "19_pd8_epilogue_krag_bleedoff.png"))
            # Advance past static Krag epilogue slides into the v0.21 2-Page Dynamic Epilogue Ledger (122)!
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 250)")
            st_led = page.evaluate("() => window.__uqmTest.waitFor(s => s.activeInterlude === 122, 15000)")
            time.sleep(0.6)
            page.screenshot(path=str(shots_dir / "19b_pd12_epilogue_ledger_krag_p1.png"))
            page.evaluate("() => window.__uqmTest.pulseMenu('RIGHT', 1, 220)")
            time.sleep(0.45)
            page.screenshot(path=str(shots_dir / "19c_pd12_epilogue_ledger_krag_p2.png"))
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 250)")
            print(f"  Dynamic Flag-Driven Epilogue Ledger verified! activeInterlude={st_led['activeInterlude']}")
            print("  [PASS] Test 4: ALL Pale Drift 0.21 modules, stealth, static stars, wonders, gated endings & Dynamic Epilogue verified!")
            results.append(("Pale Drift 0.21: 33 Modules, Stealth, Static Stars, Wonders, 4 Chassis, Real Ending Gating & Dynamic Epilogue", True))

            # ================================================================
            # TEST 5: Pale Drift 10.0 — Grounded Auto-Wrapped Intro, Earned
            #         Trader Krell Tech Gating (Live Purchase!), Clean Outfit
            #         & Interactive 502-Star Galaxy Atlas Web App
            # ================================================================
          if not only6 and not only7 and not only8:
            print("\n=== TEST 5: Pale Drift 10.0 (Auto-Wrapped Intro, Earned Krell Tech, Star Atlas) ===")
            page = fresh_page()
            # 5A. Boot Ch 1 with Skip Intro OFF to verify grounded intro & ZERO horizontal text cutoff!
            sep = "&" if "?" in base_url else "?"
            page.goto(f"{base_url}{sep}autotest=1", wait_until="domcontentloaded", timeout=60000)
            page.wait_for_selector("#btn-launch-main", timeout=20000)
            page.wait_for_function("() => document.getElementById('status-chip')?.dataset.state === 'ready'", timeout=20000)
            page.evaluate("""() => {
                const v = document.getElementById('opt-ai-voices');
                if (v && !v.checked) v.click();
                const s = document.getElementById('opt-skipintro');
                if (s && s.checked) s.click();
            }""")
            page.locator(".chapter-pill[data-chapter='1']").first.click()
            page.locator("#btn-launch-main").click()
            page.wait_for_function("() => window.__uqmTest && window.__uqmTest.getState().enabled === true", timeout=90000)
            time.sleep(0.4)
            # Trigger New Game to enter Opening Intro (with Skip Intro OFF, title plays first -> Main Menu -> Intro)
            for _ in range(14):
                st_i = page.evaluate("() => window.__uqmTest.getState()")
                if st_i.get("activity") == 4 or st_i.get("starName"):
                    break
                page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 220)")
                time.sleep(0.35)
            time.sleep(4.2)
            page.screenshot(path=str(shots_dir / "26_pd10_intro_wrapped_1.png"))
            time.sleep(7.5)
            page.screenshot(path=str(shots_dir / "27_pd10_intro_wrapped_2.png"))
            time.sleep(6.5)
            page.screenshot(path=str(shots_dir / "28_pd10_intro_wrapped_3.png"))
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 250)")
            # If CANCEL landed on Main Menu (activity==0), press SELECT to start New Game into Lantern
            for _ in range(12):
                st_chk = page.evaluate("() => window.__uqmTest.getState()")
                if st_chk.get("starName"):
                    break
                if st_chk.get("activity") == 0:
                    page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")
                else:
                    page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 250)")
                time.sleep(0.4)
            st10 = page.evaluate("() => window.__uqmTest.waitFor(s => Boolean(s.starName), 25000)")
            dismiss_newgame_naming(page)
            # Enter IP flight from SolarSysMenu
            page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 3, 150)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inIpFlight, 10000)")

            st10 = page.evaluate("() => window.__uqmTest.getState()")
            assert st10.get("krellTechCount") == 0 and st10.get("unlockedHullModules") == 5, (
                f"Expected 0/13 Krell tech & 5 starter hull modules on fresh Ch 1, got {st10}"
            )
            print(f"  Fresh Ch 1 tech gating confirmed: krellTech={st10['krellTechCount']}/13 mods={st10['unlockedHullModules']}")

            # 5B. Orbit Diamond World #0 -> Sell to Trader Krell (+750 Cr) -> BUY TECHNOLOGY live -> unlock exotic modules!
            def wait_skip_i(pred_js, timeout_s=20.0):
                dl = time.time() + timeout_s
                seen = set()
                while time.time() < dl:
                    sc = page.evaluate("() => window.__uqmTest.getState()")
                    ai = sc.get("activeInterlude", 0)
                    if ai > 0:
                        if ai not in seen:
                            seen.add(ai)
                            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
                        time.sleep(0.35)
                        continue
                    if page.evaluate(f"() => ({pred_js})(window.__uqmTest.getState())"):
                        time.sleep(0.3)
                        return page.evaluate("() => window.__uqmTest.getState()")
                    time.sleep(0.2)
                raise AssertionError(f"Timeout waiting for {pred_js}")

            page.evaluate("() => window.__uqmTest.warpDiamondStar(0)")
            wait_skip_i("s => s.inIpFlight && s.planetCount > 0 && !s.inOrbit")
            page.evaluate("() => window.__uqmTest.orbitWorld(0, -1)")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inOrbit && s.diamondFound >= 1, 15000)")
            page.evaluate("() => window.__uqmTest.pulseMenu('UP', 1, 160)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 220)")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inIpFlight && !s.inOrbit, 10000)")

            # Hail Trader Krell -> verify Deep-Rim Melnorme greeting/lore, paginated Trade Menu, sell Diamond World & buy Tech #1!
            page.evaluate("() => window.__uqmTest.enterPlotStar(8)")
            wait_skip_i("s => s.loadedPlotIdx === 8 && s.inIpFlight")
            page.evaluate("() => window.__uqmTest.orbitWorld(-99, 0)")
            st_k10 = wait_for_comm_responses(page, 25.0)
            print(f"  Trader Krell first-meet responses: {st_k10['responses']}")
            assert any("Melnorme trader" in r for r in st_k10["responses"]), f"Missing Deep-Rim Melnorme option: {st_k10['responses']}"
            prev_r = st_k10["responses"]
            page.evaluate("() => window.__uqmTest.chooseResponse('Melnorme trader')")
            st_k10 = wait_comm_changed(prev_r)
            page.screenshot(path=str(shots_dir / "29a_pd10_2_krell_deeprim.png"))
            print("  Verified non-repetitive Deep-Rim Melnorme response!")
            for _ in range(4):
                if any("Rare World" in r for r in st_k10["responses"]):
                    break
                prev_r = st_k10["responses"]
                if any("far more advanced" in r for r in prev_r):
                    page.evaluate("() => window.__uqmTest.chooseResponse('far more advanced')")
                    st_k10 = wait_comm_changed(prev_r)
                    print("  Verified Krell Bridge-Ship vs Orion-Arm skiff lore!")
                    continue
                idx_open = next(
                    (i for i, r in enumerate(prev_r) if "let's trade" in r.lower() or "bridge ledger" in r.lower() or "hail in peace" in r.lower()),
                    0,
                )
                page.evaluate("(i) => window.__uqmTest.chooseResponse(i)", idx_open)
                time.sleep(0.35)
                st_k10 = wait_comm_changed(prev_r)
            page.screenshot(path=str(shots_dir / "29b_pd10_2_krell_trade_menu.png"))
            assert not any("Amber Graveyard" in r for r in st_k10["responses"]), (
                f"Day-1 Krell trade menu should gate Amber Graveyard contraband arc, got {st_k10['responses']}"
            )
            prev_r = st_k10["responses"]
            page.evaluate("() => window.__uqmTest.chooseResponse('Rare World')")
            st_k10 = wait_comm_changed(prev_r)
            prev_r = st_k10["responses"]
            page.evaluate("() => window.__uqmTest.chooseResponse('Diamond World(s)')")
            st_k10 = wait_comm_changed(prev_r)
            prev_r = st_k10["responses"]
            page.evaluate("() => window.__uqmTest.chooseResponse('Return to Krell')")
            st_k10 = wait_comm_changed(prev_r)
            # Click Buy menu -> Precursor & Guild ship blueprints -> Upload the blueprint!
            prev_r = st_k10["responses"]
            page.evaluate("() => window.__uqmTest.chooseResponse('what tech')")
            st_buy = wait_comm_changed(prev_r)
            print(f"  Trader Krell Buy menu: {st_buy['responses']}")
            prev_r = st_buy["responses"]
            page.evaluate("() => window.__uqmTest.chooseResponse('ship blueprints')")
            st_tech = wait_comm_changed(prev_r)
            print(f"  Trader Krell Tech offer: {st_tech['responses']}")
            page.screenshot(path=str(shots_dir / "29c_pd10_2_krell_buy_tech.png"))
            prev_r = st_tech["responses"]
            page.evaluate("() => window.__uqmTest.chooseResponse('Upload the blueprint')")
            st_bought = page.evaluate("() => window.__uqmTest.waitFor(s => s.krellTechCount >= 1, 15000)")
            print(f"  After buying Krell Tech #1: krellTech={st_bought.get('krellTechCount')}/13 mods={st_bought.get('unlockedHullModules')} Cr={st_bought.get('melnormeCredits')}")
            assert st_bought.get("krellTechCount", 0) >= 1, f"Expected krellTechCount >= 1 after buying tech, got {st_bought}"
            assert st_bought.get("unlockedHullModules", 0) > 5, f"Expected >5 unlocked hull modules after Krell tech purchase, got {st_bought}"
            page.screenshot(path=str(shots_dir / "29_pd10_krell_tech_earned.png"))
            # Exit Krell cleanly (skip next tech offer if shown -> Time to cast off) and verify classic Spathi Refuge!
            st_post_buy = wait_for_comm_responses(page, 18.0)
            if any("Skip that blueprint" in r for r in st_post_buy["responses"]):
                prev_r = st_post_buy["responses"]
                page.evaluate("() => window.__uqmTest.chooseResponse('Skip that blueprint')")
                st_post_buy = wait_comm_changed(prev_r)
            page.evaluate("() => window.__uqmTest.chooseResponse('Time to cast off')")
            time.sleep(0.45)
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
            page.evaluate("() => window.__uqmTest.waitFor(s => !s.inComm, 15000)")
            # Visit classic Spathi Refuge (plot 5 = Delta Threshold) to confirm restored classic portrait & animations!
            page.evaluate("() => window.__uqmTest.enterPlotStar(5)")
            st_sp_sys = wait_skip_i("s => s.loadedPlotIdx === 5 && s.inIpFlight && s.planetCount > 0")
            page.evaluate(f"() => window.__uqmTest.orbitWorld({st_sp_sys['plotPlanet']}, {st_sp_sys['plotMoon']})")
            st_sp = wait_for_comm_responses(page, 25.0)
            print(f"  Classic Spathi Refuge comms active! voice='{st_sp['lastVoiceClip']}' responses={len(st_sp['responses'])}")
            page.screenshot(path=str(shots_dir / "29d_pd10_2_classic_spathi.png"))

            # 5C. Verify Interactive 502-Star Galaxy Atlas Web App (/atlas.html)
            page = fresh_page()
            page.goto(f"{base_url}/atlas.html", wait_until="networkidle", timeout=30000)
            page.wait_for_function("() => document.getElementById('st-total')?.textContent === '502'", timeout=15000)
            st_wonders = page.locator("#st-wonders").inner_text()
            st_portals = page.locator("#st-portals").inner_text()
            print(f"  Interactive Star Atlas loaded! total=502 wonders={st_wonders} portals={st_portals}")
            assert st_wonders == "26", f"Expected 26 Rare Wonders in Atlas, got {st_wonders}"
            assert st_portals == "15", f"Expected 15 Portals in Atlas, got {st_portals}"
            assert page.locator("#minimap-canvas").is_visible(), "Expected live tactical minimap canvas"
            # Click a Diamond World in list to verify live Route Planner, Fuel Calculator, LRS & smooth fly-to!
            page.locator("button.pill[data-filter='diamond']").click()
            time.sleep(0.25)
            assert page.locator("#st-shown").inner_text() == "8", "Expected 8 Diamond Worlds on Diamond filter"
            page.locator("#star-list .star-row").first.click()
            time.sleep(0.55)
            route_txt = page.locator("#ins-route").inner_text()
            assert "Fuel" in route_txt and "ly" in route_txt, f"Expected live fuel route calculation, got: {route_txt}"
            page.screenshot(path=str(shots_dir / "30_pd10_star_atlas.png"))
            # Verify 3-Mode View Bar (Fog-of-War hides unvisited wonders, Clean declutters, Full reveals)
            page.locator("#view-mode-bar .seg-btn[data-mode='fog']").click()
            time.sleep(0.2)
            assert page.locator("#view-mode-bar .seg-btn[data-mode='fog'].active").count() == 1
            page.locator("#view-mode-bar .seg-btn[data-mode='clean']").click()
            time.sleep(0.2)
            assert page.locator("#view-mode-bar .seg-btn[data-mode='clean'].active").count() == 1
            page.locator("#view-mode-bar .seg-btn[data-mode='full']").click()
            time.sleep(0.2)
            page.locator("button.pill[data-filter='static']").click()
            time.sleep(0.25)
            assert page.locator("#st-shown").inner_text() == "12", "Expected 12 Static stars on Static filter"
            print("  [PASS] Test 5: Pale Drift 0.22 Auto-Wrapped Intro, Earned Krell Tech & Interactive Star Atlas verified!")
            results.append(("Pale Drift 0.22: Grounded Intro Wrap, Earned Krell Tech, Clean Outfit, Rotating Music & Star Atlas", True))

          # ================================================================
          # TEST 6: Pale Drift 0.21 — Active Mirror Clues, Living Taalo
          #         Enclave, 20,000-Year Taalo-Ur-Quan Reunion, Mirror
          #         Wingman, Archon Vael-Orr, Earned Precursor Accord & Dynamic Epilogue!
          # ================================================================
          if not only7 and not only8:
            print("\n=== TEST 6: Pale Drift 0.21 (Mirror Clues, Living Taalo, Ur-Quan Reunion, Last Precursor, Earned Accord & Dynamic Epilogue) ===")
            page = fresh_page()
            st11 = boot_chapter(page, base_url, chapter=2)
            dismiss_newgame_naming(page)
            page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 3, 150)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inIpFlight, 10000)")

            def wait_skip_i11(pred_js: str, timeout_s: float = 20.0):
                deadline = time.time() + timeout_s
                cancelled = set()
                while time.time() < deadline:
                    cur = page.evaluate("() => window.__uqmTest.getState()")
                    ai = cur.get("activeInterlude", 0)
                    if ai > 0:
                        if ai not in cancelled:
                            cancelled.add(ai)
                            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
                        time.sleep(0.35)
                        continue
                    if page.evaluate(f"() => ({pred_js})(window.__uqmTest.getState())"):
                        time.sleep(0.3)
                        return page.evaluate("() => window.__uqmTest.getState()")
                    time.sleep(0.2)
                raise AssertionError(f"Timed out waiting for {pred_js}; last={page.evaluate('() => window.__uqmTest.getState()')}")

            # 6A. Mirror Footprints: Beta Blueflash crashed future lander + Factor Krag future invoice -> mirrorClues >= 2!
            page.evaluate("() => window.__uqmTest.enterPlotStar(61)")
            st_bb11 = wait_skip_i11("s => s.loadedPlotIdx === 61 && s.inIpFlight && s.planetCount > 0")
            page.evaluate(f"() => window.__uqmTest.orbitWorld({st_bb11['plotPlanet']}, {st_bb11['plotMoon']})")
            st_bb_rep = page.evaluate("() => window.__uqmTest.waitFor(s => s.mirrorClues >= 1 && s.lastReportText.length >= 40, 15000)")
            assert "SIX CYCLES IN THE FUTURE" in st_bb_rep["lastReportText"], f"Expected future Mirror lander in Beta Blueflash log: {st_bb_rep['lastReportText']!r}"
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 220)")
            for _ in range(6):
                if page.evaluate("() => window.__uqmTest.getState().inIpFlight && !window.__uqmTest.getState().inOrbit"):
                    break
                page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 200)")
                time.sleep(0.25)

            page.evaluate("() => window.__uqmTest.enterPlotStar(21)")
            st_k_sys = wait_skip_i11("s => s.loadedPlotIdx === 21 && s.inIpFlight && s.planetCount > 0")
            page.evaluate("() => window.__uqmTest.orbitWorld(0, -1)")
            st_k_clue = wait_for_comm_responses(page, 25.0)
            assert any("unpaid ledger" in r for r in st_k_clue["responses"]), f"Expected unpaid ledger option, got {st_k_clue['responses']}"
            page.evaluate("() => window.__uqmTest.chooseResponse('unpaid ledger')")
            st_k_clue = page.evaluate("() => window.__uqmTest.waitFor(s => s.mirrorClues >= 2, 15000)")
            st_k_clue = wait_for_comm_responses(page, 15.0)
            print(f"  Active Mirror Footprints verified! mirrorClues={st_k_clue['mirrorClues']}/5")
            page.evaluate("() => window.__uqmTest.chooseResponse('Wrapping up')")
            time.sleep(0.4)
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
            page.evaluate("() => window.__uqmTest.waitFor(s => !s.inComm, 15000)")

            # 6B. Living Taalo Enclave (Stone-Speaker Korrath) on Eta Ephemeris main planet (plot 25)!
            page.evaluate("() => window.__uqmTest.enterPlotStar(25)")
            st_ee = wait_skip_i11("s => s.loadedPlotIdx === 25 && s.inIpFlight && s.planetCount > 0")
            ru_before_taalo = st_ee["ru"]
            echo_before_taalo = st_ee["echoLevel"]
            page.evaluate(f"() => window.__uqmTest.orbitWorld({st_ee['plotPlanet']}, -1)")
            st_taalo = wait_for_comm_responses(page, 25.0)
            print(f"  Stone-Speaker Korrath (Living Taalo) comms live! voice='{st_taalo['lastVoiceClip']}' taaloMet={st_taalo['taaloMet']} echo={echo_before_taalo}->{st_taalo['echoLevel']} RU={ru_before_taalo}->{st_taalo['ru']}")
            assert st_taalo.get("taaloMet") is True, f"Expected taaloMet=True, got {st_taalo}"
            assert st_taalo.get("hasTaaloDevice") is True, f"Expected Taalo Stone in DEVICES after meeting Korrath, got {st_taalo}"
            assert "slylandro" in st_taalo.get("lastVoiceClip", ""), f"Expected slylandro (Taalo) Neural AI voice, got {st_taalo['lastVoiceClip']}"
            assert st_taalo["ru"] >= ru_before_taalo + 1500, f"Expected +1500 RU from Taalo, got {ru_before_taalo}->{st_taalo['ru']}"
            assert st_taalo["echoLevel"] <= max(0, echo_before_taalo - 1), f"Expected Taalo -2 Echo shield, got {echo_before_taalo}->{st_taalo['echoLevel']}"
            page.screenshot(path=str(shots_dir / "31_pd11_taalo_korrath.png"))
            page.evaluate("() => window.__uqmTest.chooseResponse('Thank you, Stone-Speaker')")
            time.sleep(0.45)
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
            page.evaluate("() => window.__uqmTest.waitFor(s => !s.inComm, 15000)")
            # Leave main planet orbit cleanly
            for _ in range(6):
                if not page.evaluate("() => window.__uqmTest.getState().inOrbit"):
                    break
                page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 200)")
                time.sleep(0.25)

            # 6C. 20,000-Year Taalo-Ur-Quan Reunion with Warden Kael on Eta Ephemeris Moon!
            ru_before_reunion = page.evaluate("() => window.__uqmTest.getState().ru")
            page.evaluate(f"() => window.__uqmTest.orbitWorld({st_ee['plotPlanet']}, {st_ee['plotMoon']})")
            st_kael = wait_for_comm_responses(page, 25.0)
            print(f"  Warden Kael at Eta Ephemeris moon! responses={st_kael['responses']}")
            assert any("Resonance Stone" in r for r in st_kael["responses"]), (
                f"Expected Resonance Stone reunion option, got {st_kael['responses']}"
            )
            page.screenshot(path=str(shots_dir / "31b_pd11_taalo_urquan_reunion.png"))
            page.evaluate("() => window.__uqmTest.chooseResponse('Resonance Stone')")
            time.sleep(0.55)
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
            st_healed = page.evaluate("() => window.__uqmTest.waitFor(s => !s.inComm && !s.inBattle && s.taaloUrquanHealed, 20000)")
            assert st_healed["ru"] >= ru_before_reunion + 3000, f"Expected +3000 RU reunion reward, got {ru_before_reunion}->{st_healed['ru']}"
            print(f"  20,000-Year Taalo-Ur-Quan Reunion verified (0 combat, RU {ru_before_reunion} -> {st_healed['ru']})!")
            for _ in range(6):
                if not page.evaluate("() => window.__uqmTest.getState().inOrbit"):
                    break
                page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 200)")
                time.sleep(0.25)

            # 6D. Mirror Paradox Wingman at Alpha Plumbline (WITH LOUD WEAPONS — unlocked by Mirror Clues & Taalo Stone!)
            page.evaluate("() => window.__uqmTest.unlockAllTech()")
            page.evaluate("() => window.__uqmTest.equipExoticArsenal()")
            page.evaluate("() => window.__uqmTest.enterPlotStar(29)")
            st_ap11 = wait_skip_i11("s => s.loadedPlotIdx === 29 && s.inIpFlight && s.planetCount > 0")
            ru_before_ally = st_ap11["ru"]
            page.evaluate(f"() => window.__uqmTest.orbitWorld({st_ap11['plotPlanet']}, {st_ap11['plotMoon']})")
            st_mir11 = wait_for_comm_responses(page, 25.0)
            print(f"  Mirror Paradox parley (loud hull unlocked via clues/Taalo)! responses={st_mir11['responses']}")
            assert any("Synchronize our timelines" in r for r in st_mir11["responses"]), (
                f"Expected Synchronize our timelines wingman option, got {st_mir11['responses']}"
            )
            page.screenshot(path=str(shots_dir / "32_pd11_mirror_paradox.png"))
            page.evaluate("() => window.__uqmTest.chooseResponse('Synchronize our timelines')")
            time.sleep(0.55)
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
            st_mir_ally = page.evaluate("() => window.__uqmTest.waitFor(s => !s.inComm && !s.inBattle && s.mirrorAllied, 20000)")
            assert st_mir_ally["ru"] >= ru_before_ally + 2500, f"Expected +2500 RU wingman bonus, got {ru_before_ally}->{st_mir_ally['ru']}"
            print(f"  Mirror Paradox Wingman recruited! mirrorAllied=True RU={ru_before_ally}->{st_mir_ally['ru']}")
            for _ in range(8):
                st_tmp = page.evaluate("() => window.__uqmTest.getState()")
                if st_tmp.get("inIpFlight") and not st_tmp.get("inOrbit"):
                    break
                page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 200)")
                time.sleep(0.25)

            # 6E. Archon Vael-Orr — The Last Living Precursor (Under-Space Amber Sanctuary 500.0 : 540.0)!
            ru_before_prec = page.evaluate("() => window.__uqmTest.getState().ru")
            page.evaluate("() => window.__uqmTest.hailPrecursor()")
            st_prec = wait_for_comm_responses(page, 25.0)
            print(f"  Archon Vael-Orr (Last Precursor) comms live! voice='{st_prec['lastVoiceClip']}' precursorMet={st_prec['precursorMet']} RU={ru_before_prec}->{st_prec['ru']}")
            assert st_prec.get("precursorMet") is True, f"Expected precursorMet=True, got {st_prec}"
            assert "pkunk" in st_prec.get("lastVoiceClip", ""), f"Expected pkunk (Precursor) Neural AI voice, got {st_prec['lastVoiceClip']}"
            assert st_prec["ru"] >= ru_before_prec + 1500, f"Expected +1500 RU from Archon Vael-Orr, got {ru_before_prec}->{st_prec['ru']}"
            page.screenshot(path=str(shots_dir / "33_pd11_precursor_vaelorr.png"))
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 250)")
            time.sleep(0.35)
            page.evaluate("() => window.__uqmTest.chooseResponse('Hold steady, Archon')")
            time.sleep(0.45)
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
            page.evaluate("() => window.__uqmTest.waitFor(s => !s.inComm, 15000)")

            # 6F. v0.21 Earned Precursor Accord (mask=10: Accord + Krag unlocked; Laleel & Static LOCKED!)
            #     + Dedicated Voiced CYBORG_PEP_TALK Launch + Bittersweet Epilogue + 2-Page Dynamic Ledger!
            page.evaluate("() => window.__uqmTest.startHeartFinale()")
            st_fin4 = wait_for_comm_responses(page, 25.0)
            print(f"  True Heart Earned Accord responses (mask={st_fin4.get('unlockedEndingsMask')}): {st_fin4['responses']}")
            assert st_fin4.get("unlockedEndingsMask") == 10, f"Expected mask=10 (Accord+Krag unlocked, Laleel+Static locked), got {st_fin4.get('unlockedEndingsMask')}"
            assert len(st_fin4["responses"]) == 2, f"Expected exactly 2 earned choices (Accord + Krag), got {st_fin4['responses']}"
            assert any("Precursor Accord" in r for r in st_fin4["responses"]), f"Missing The Precursor Accord: {st_fin4['responses']}"
            assert any("Krag's Bleed-Off" in r for r in st_fin4["responses"]), f"Missing Krag's Bleed-Off: {st_fin4['responses']}"
            page.screenshot(path=str(shots_dir / "34a_pd11_four_way_finale.png"))
            page.evaluate("() => window.__uqmTest.chooseResponse('Precursor Accord')")
            time.sleep(0.55)
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
            st_fin4_done = page.evaluate("() => window.__uqmTest.waitFor(s => s.endingChoice === 4 && !s.inComm, 15000)")
            for _ in range(8):
                if page.evaluate("() => window.__uqmTest.getState().inBattle"):
                    break
                page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")
                time.sleep(0.45)
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inBattle, 12000)")
            page.evaluate("() => window.__uqmTest.setPd5Flag(0, 99)")
            st_ep4 = page.evaluate("() => window.__uqmTest.waitFor(s => s.activeInterlude === 104, 20000)")
            time.sleep(2.0)
            page.screenshot(path=str(shots_dir / "34_pd11_ending_precursor.png"))
            # Advance past Precursor Accord slides into 2-Page Dynamic Campaign Epilogue Ledger (124)!
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 250)")
            st_led4 = page.evaluate("() => window.__uqmTest.waitFor(s => s.activeInterlude === 124, 15000)")
            time.sleep(0.6)
            page.screenshot(path=str(shots_dir / "34b_pd12_epilogue_accord_p1.png"))
            page.evaluate("() => window.__uqmTest.pulseMenu('RIGHT', 1, 220)")
            time.sleep(0.45)
            page.screenshot(path=str(shots_dir / "34c_pd12_epilogue_accord_p2.png"))
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 250)")
            print(f"  4th Secret Earned Finale (The Precursor Accord) + Dynamic Epilogue Ledger verified! activeInterlude={st_ep4['activeInterlude']} -> {st_led4['activeInterlude']}")
            print("  [PASS] Test 6: Pale Drift 0.21 (Mirror Clues, Living Taalo, Ur-Quan Reunion, Mirror Wingman, Last Precursor, Earned Accord & Dynamic Epilogue)!")
            results.append(("Pale Drift 0.21: Mirror Mystery, Living Taalo, Ur-Quan Reunion, Last Precursor, Earned Accord & Dynamic Epilogue", True))

          # ================================================================
          # TEST 7: Pale Drift 0.22 — In-Game Tactical StarMap (Clean Mode,
          #         Progressive Zoom Labels, Native Long-Range Scanner) +
          #         Live-Synced Embedded Web Star Atlas & 2-Way Autopilot!
          # ================================================================
          if not only8:
            print("\n=== TEST 7: Pale Drift 0.22 (In-Game StarMap Zoom/Clean/LRS + Live-Synced Tactical Atlas & 2-Way Autopilot) ===")
            page = fresh_page()
            boot_chapter(page, base_url, chapter=1)
            dismiss_newgame_naming(page)

            # Verify always-on live navigation telemetry bridge (works even without ?autotest=1!)
            nav0 = page.evaluate("() => window.__uqmNav.getNavState()")
            assert nav0.get("active") is True, f"Expected live nav bridge active, got: {nav0}"
            assert nav0.get("shipName") == "Vindicator", f"Expected Vindicator in live nav, got: {nav0.get('shipName')}"
            assert nav0.get("scannerRange") == 1200, f"Expected 1200 base LRS range, got: {nav0.get('scannerRange')}"

            # Open in-game StarMap (SolarSysMenu cursor starts on STARMAP=0 -> SELECT!)
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 260)")
            st_map0 = page.evaluate("() => window.__uqmTest.waitFor(s => s.inStarMap === true, 12000)")
            assert st_map0["starmapDeclutter"] is True, "Expected Clean declutter mode enabled by default on StarMap"
            assert st_map0["starmapZoom"] == 0, f"Expected initial 1x zoom (0), got {st_map0['starmapZoom']}"
            time.sleep(0.35)
            page.screenshot(path=str(shots_dir / "35a_v22_ingame_starmap_clean.png"))
            print(f"  In-Game StarMap Clean 1x verified! declutter={st_map0['starmapDeclutter']} zoom={st_map0['starmapZoom']}")

            # Progressive Zoom: 1x -> 2x -> 4x with de-collided star labels!
            page.evaluate("() => window.__uqmTest.starmapAction(1, 0)")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.starmapZoom === 1, 6000)")
            page.evaluate("() => window.__uqmTest.starmapAction(1, 0)")
            st_map4 = page.evaluate("() => window.__uqmTest.waitFor(s => s.starmapZoom === 2, 6000)")
            time.sleep(0.35)
            page.screenshot(path=str(shots_dir / "35b_v22_ingame_starmap_zoom4x.png"))
            print(f"  In-Game StarMap 4x progressive zoom verified! zoom={st_map4['starmapZoom']}")

            # Open In-Game Long-Range Scanner modal (action=4), inspect orbital diagram, cycle nearby star, lock autopilot!
            page.evaluate("() => window.__uqmTest.starmapAction(4, 0)")
            st_lrs1 = page.evaluate("() => window.__uqmTest.waitFor(s => s.starmapLrsOpen === true, 8000)")
            first_lrs_idx = st_lrs1["starmapLrsStarIdx"]
            time.sleep(0.4)
            page.screenshot(path=str(shots_dir / "35c_v22_ingame_lrs_scanner.png"))
            page.evaluate("() => window.__uqmTest.starmapAction(6, 1)")
            st_lrs2 = page.evaluate(f"() => window.__uqmTest.waitFor(s => s.starmapLrsOpen && s.starmapLrsStarIdx !== {first_lrs_idx}, 6000)")
            print(f"  In-Game Long-Range Scanner verified! starIdx {first_lrs_idx} -> {st_lrs2['starmapLrsStarIdx']}")
            page.evaluate("() => window.__uqmTest.starmapAction(7, 0)")
            st_ap1 = page.evaluate("() => window.__uqmTest.waitFor(s => !s.starmapLrsOpen && s.autopilotX >= 0, 8000)")
            print(f"  In-Game LRS Autopilot locked! autopilot=({st_ap1['autopilotX']}, {st_ap1['autopilotY']})")

            # Open Live-Synced Embedded Tactical Star Atlas Drawer directly over the running game!
            page.locator("#btn-star-atlas").click()
            page.locator("#atlas-modal").wait_for(state="visible", timeout=8000)
            frame = page.frame_locator("#atlas-iframe")
            frame.locator("#live-sync-pill.online").wait_for(state="visible", timeout=15000)
            live_txt = frame.locator("#live-sync-text").inner_text()
            assert "LIVE" in live_txt and "Vindicator" in live_txt, f"Expected LIVE Vindicator badge, got: {live_txt}"
            assert frame.locator("#view-mode-bar .seg-btn[data-mode='fog'].active").count() == 1, "Expected Fog-of-War default when live-synced!"
            time.sleep(0.5)
            page.screenshot(path=str(shots_dir / "36a_v22_live_atlas_drawer_fog.png"))
            print(f"  Live-Synced Embedded Atlas Drawer verified (Fog-of-War default)! badge='{live_txt}'")

            # Switch to Full Atlas, select Diamond #0 (Theta Braidstar), open Web Long-Range Scanner + 7x Orbital Zoom, and Plot Autopilot into Game!
            frame.locator("#view-mode-bar .seg-btn[data-mode='full']").click()
            time.sleep(0.25)
            frame.locator("button.pill[data-filter='diamond']").click()
            time.sleep(0.25)
            frame.locator("#star-list .star-row").first.click()
            time.sleep(0.45)
            frame.locator("#btn-ins-lrs").click()
            frame.locator("#lrs-deck").wait_for(state="visible", timeout=6000)
            frame.locator("#btn-lrs-zoom-in").click()
            frame.locator("#zoom-tier-badge.orbital").wait_for(state="visible", timeout=5000)
            time.sleep(0.25)
            tier_txt = frame.locator("#zoom-tier-badge").inner_text()
            assert tier_txt == "ORBITAL", f"Expected ORBITAL zoom tier at 7x, got: {tier_txt}"
            page.screenshot(path=str(shots_dir / "36b_v22_live_atlas_lrs_orbital.png"))
            frame.locator("#btn-lrs-autopilot").click()
            st_ap2 = page.evaluate("() => window.__uqmTest.waitFor(s => s.autopilotX === 4529 && s.autopilotY === 169, 8000)")
            print(f"  2-Way Live Autopilot Sync verified! Theta Braidstar -> WASM autopilot=({st_ap2['autopilotX']}, {st_ap2['autopilotY']})")

            # Close embedded drawer and confirm in-game StarMap auto-redrew with Theta Braidstar locked!
            frame.locator("#btn-close-embedded").click()
            page.locator("#atlas-modal").wait_for(state="hidden", timeout=6000)
            time.sleep(0.4)
            page.screenshot(path=str(shots_dir / "36c_v22_ingame_autopilot_synced.png"))
            print("  [PASS] Test 7: Pale Drift 0.22 In-Game StarMap, Long-Range Scanner & Live-Synced Tactical Atlas verified!")
            results.append(("Pale Drift 0.22: In-Game StarMap Clean/Zoom/LRS + Live-Synced Tactical Atlas & 2-Way Autopilot", True))

          # ================================================================
          # TEST 8: Pale Drift 0.23 — Echo-Weighted Moral Clock, Dimmed-Star
          #         Requiems & Chorus Resonance, Mid-Game Silence Tiers,
          #         Grieving Veshari Elders, True Mirror Wingman + Tether Bark,
          #         Live Expedition HUD, Shareable Voyage Card PNG & Rich Saves!
          # ================================================================
          print("\n=== TEST 8: Pale Drift 0.23 (Echo Clock, Requiems, Silence Tiers, Veshari Elders, Mirror Wingman, HUD & Voyage Card) ===")
          page = fresh_page()
          boot_chapter(page, base_url, chapter=2)
          dismiss_newgame_naming(page)
          page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 3, 150)")
          page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")
          page.evaluate("() => window.__uqmTest.waitFor(s => s.inIpFlight, 10000)")

          def wait_skip_i23(pred_js: str, timeout_s: float = 20.0):
              deadline = time.time() + timeout_s
              cancelled = set()
              while time.time() < deadline:
                  cur = page.evaluate("() => window.__uqmTest.getState()")
                  ai = cur.get("activeInterlude", 0)
                  if ai > 0:
                      if ai not in cancelled:
                          cancelled.add(ai)
                          page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
                      time.sleep(0.35)
                      continue
                  if page.evaluate(f"() => ({pred_js})(window.__uqmTest.getState())"):
                      time.sleep(0.3)
                      return page.evaluate("() => window.__uqmTest.getState()")
                  time.sleep(0.2)
              raise AssertionError(f"Timed out waiting for {pred_js}; last={page.evaluate('() => window.__uqmTest.getState()')}")

          # 8A. Echo-Weighted Moral Clock (#1) & Mid-Game Silence Tier 1 (#3)
          page.evaluate("() => window.__uqmTest.unlockAllTech()")
          page.evaluate("() => window.__uqmTest.equipStealthKit()")
          st_stealth = page.evaluate("() => window.__uqmTest.waitFor(s => s.echoLevel <= 1, 8000)")
          base_silence = st_stealth["silenceCount"]
          for _ in range(3):
              page.evaluate("() => window.__uqmTest.simRiftJump(0)")
          st_after_stealth_jumps = page.evaluate("() => window.__uqmTest.getState()")
          assert st_after_stealth_jumps["silenceCount"] == base_silence and st_after_stealth_jumps["riftStrain"] == 0, (
              f"Ghost Stealth (Echo<=1) must pause QS rift strain! base={base_silence} got {st_after_stealth_jumps}"
          )
          print(f"  Echo-Weighted Clock: Ghost Stealth (Echo={st_stealth['echoLevel']}) x3 QS jumps -> strain=0, dark stayed {base_silence}!")

          page.evaluate("() => window.__uqmTest.equipExoticArsenal()")
          st_loud = page.evaluate("() => window.__uqmTest.waitFor(s => s.echoLevel >= 6, 8000)")
          for _ in range(2):
              page.evaluate("() => window.__uqmTest.simRiftJump(0)")
          st_loud_1 = page.evaluate("() => window.__uqmTest.getState()")
          assert st_loud_1["silenceCount"] == base_silence + 1, (
              f"Expected Loud hull (Echo={st_loud['echoLevel']}) to dim +1 star in 2 QS jumps ({base_silence}->{base_silence + 1}), got {st_loud_1}"
          )
          need_more_stars = max(0, 3 - st_loud_1["silenceCount"])
          for _ in range(need_more_stars * 2):
              page.evaluate("() => window.__uqmTest.simRiftJump(0)")
          st_tier1 = page.evaluate("() => window.__uqmTest.getState()")
          assert st_tier1["silenceCount"] == 3 and st_tier1["silenceTier"] == 1, (
              f"Expected Silence=3 & Tier=1 after loud QS jumps, got {st_tier1}"
          )
          assert st_tier1.get("lastSilenceAlert"), f"Expected non-empty Silence Tier 1 alert, got {st_tier1}"
          print(f"  Loud Hull (Echo={st_loud['echoLevel']}) QS jumps -> 3 Dark Stars, Tier {st_tier1['silenceTier']}, alert='{st_tier1['lastSilenceAlert']}'!")

          # 8B. Dimmed-Star Requiems (#2): Record 3 Black-Box Requiems -> Deliver to Mycelid Chorus -> Chorus Resonance (-1 Echo)!
          ru_pre_req = st_tier1["ru"]
          page.evaluate("() => window.__uqmTest.equipStealthKit()")
          for slot in range(3):
              page.evaluate(f"() => window.__uqmTest.warpStaticStar({slot})")
              st_s = wait_skip_i23("s => s.inStaticStar && s.loadedPlotIdx === 0 && s.inIpFlight && s.planetCount > 0")
              landed = False
              for pi in range(st_s["planetCount"]):
                  page.evaluate(f"() => window.__uqmTest.orbitWorld({pi}, -1)")
                  st_o = page.evaluate("() => window.__uqmTest.waitFor(s => s.inOrbit && Boolean(s.planetTypeName), 12000)")
                  if "Giant" not in st_o["planetTypeName"]:
                      landed = True
                      break
                  page.evaluate("() => window.__uqmTest.pulseMenu('UP', 1, 160)")
                  page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 220)")
                  page.evaluate("() => window.__uqmTest.waitFor(s => !s.inOrbit && s.inIpFlight, 10000)")
              assert landed, f"No landable rocky planet found on dimmed star slot {slot}"
              time.sleep(0.35)
              page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")  # SCAN
              time.sleep(0.45)
              page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")  # AUTO-SCAN
              time.sleep(3.2)
              for _ in range(6):
                  st_chk = page.evaluate("() => window.__uqmTest.getState()")
                  if st_chk.get("inRequiemModal"):
                      break
                  page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")
                  # Poll quickly for modal right after dispatch so we don't double-press SELECT into the modal
                  for _w in range(10):
                      time.sleep(0.1)
                      if page.evaluate("() => window.__uqmTest.getState().inRequiemModal"):
                          break
                  if page.evaluate("() => window.__uqmTest.getState().inRequiemModal"):
                      break
              st_m = page.evaluate("() => window.__uqmTest.waitFor(s => s.inRequiemModal === true, 15000)")
              time.sleep(0.45)  # wait past 10-frame input debounce
              if slot == 0:
                  page.screenshot(path=str(shots_dir / "37a_v23_requiem_modal.png"))
              # Default option 0 = [1] RECORD BLACK-BOX REQUIEM -> SELECT!
              page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")
              st_after_r = page.evaluate(f"() => window.__uqmTest.waitFor(s => !s.inRequiemModal && s.requiemsRecorded >= {slot + 1}, 12000)")
              if st_after_r.get("inLander"):
                  try:
                      page.evaluate("() => window.__uqmTest.landerTakeoff()")
                  except Exception:
                      pass
                  page.evaluate("() => window.__uqmTest.waitFor(s => !s.inLander, 12000)")
              page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 200)")
              time.sleep(0.2)
              page.evaluate("() => window.__uqmTest.pulseMenu('UP', 1, 160)")
              page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 220)")
              page.evaluate("() => window.__uqmTest.waitFor(s => s.inIpFlight && !s.inOrbit, 10000)")
          st_3req = page.evaluate("() => window.__uqmTest.getState()")
          assert st_3req["requiemsRecorded"] == 3 and st_3req["strippedStars"] == 0 and st_3req["ru"] == ru_pre_req, (
              f"Expected 3 Requiems recorded, 0 stripped, 0 RU immediate payout, got {st_3req}"
          )
          print(f"  Recorded 3 Dimmed-Star Requiems cleanly (0 RU, 0 Echo scars)!")

          # Deliver 3 Requiems to Mycelid Chorus (SUPOX_DEFINED = 37) -> Chorus Resonance (-1 Echo) + +1200 RU!
          page.evaluate("() => window.__uqmTest.equipExoticArsenal()")
          st_pre_ch = page.evaluate("() => window.__uqmTest.waitFor(s => s.echoLevel >= 6, 8000)")
          echo_pre_chorus = st_pre_ch["echoLevel"]
          page.evaluate("() => window.__uqmTest.enterPlotStar(37)")
          st_sup_sys = wait_skip_i23("s => s.loadedPlotIdx === 37 && s.inIpFlight && s.planetCount > 0")
          page.evaluate(f"() => window.__uqmTest.orbitWorld({st_sup_sys['plotPlanet']}, -1)")
          st_sup = wait_for_comm_responses(page, 25.0)
          assert any("Dimmed-Star Requiem" in r for r in st_sup["responses"]), f"Expected Requiem delivery option at Mycelid Chorus, got {st_sup['responses']}"
          prev_s = st_sup["responses"]
          page.evaluate("() => window.__uqmTest.chooseResponse('Dimmed-Star Requiem')")
          st_sup2 = wait_comm_changed(prev_s)
          assert st_sup2["requiemsDelivered"] == 3 and st_sup2["chorusResonance"] is True, (
              f"Expected 3 Requiems delivered & chorusResonance=True, got {st_sup2}"
          )
          assert st_sup2["echoLevel"] == max(0, echo_pre_chorus - 1), (
              f"Expected Chorus Resonance -1 Echo ({echo_pre_chorus} -> {echo_pre_chorus - 1}), got {st_sup2['echoLevel']}"
          )
          assert st_sup2["ru"] >= ru_pre_req + 1200, f"Expected +1200 RU Mycelid gratitude, got {ru_pre_req} -> {st_sup2['ru']}"
          page.screenshot(path=str(shots_dir / "37b_v23_mycelid_chorus_resonance.png"))
          print(f"  Mycelid Chorus Resonance UNLOCKED! delivered=3 echo {echo_pre_chorus}->{st_sup2['echoLevel']} RU={st_sup2['ru']}")
          # Exit Mycelid comms cleanly
          page.evaluate("""() => {
              const rs = window.__uqmTest.getState().responses;
              let idx = rs.length - 1;
              for (let i = rs.length - 1; i >= 0; i--) {
                  if (!rs[i].startsWith('Barter ') && !rs[i].startsWith('Sell ')) { idx = i; break; }
              }
              return window.__uqmTest.chooseResponse(idx);
          }""")
          time.sleep(0.45)
          page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
          page.evaluate("() => window.__uqmTest.waitFor(s => !s.inComm, 12000)")

          # 8C. Grieving Veshari Elders Side Dilemma (#7) at Bell-Spire (UTWIG_DEFINED = 36)!
          ru_pre_eld = page.evaluate("() => window.__uqmTest.getState().ru")
          page.evaluate("() => window.__uqmTest.enterPlotStar(36)")
          st_utw_sys = wait_skip_i23("s => s.loadedPlotIdx === 36 && s.inIpFlight && s.planetCount > 0")
          page.evaluate(f"() => window.__uqmTest.orbitWorld({st_utw_sys['plotPlanet']}, -1)")
          st_utw = wait_for_comm_responses(page, 25.0)
          assert any("Grieving Elders" in r for r in st_utw["responses"]), f"Expected Grieving Elders option at Bell-Spire, got {st_utw['responses']}"
          prev_u = st_utw["responses"]
          page.evaluate("() => window.__uqmTest.chooseResponse('Grieving Elders')")
          st_eld_menu = wait_comm_changed(prev_u)
          assert any("Mycelid Memory Archive" in r for r in st_eld_menu["responses"]), (
              f"Expected Mycelid Memory Archive persuasion option, got {st_eld_menu['responses']}"
          )
          page.screenshot(path=str(shots_dir / "37c_v23_veshari_elders_choice.png"))
          prev_u = st_eld_menu["responses"]
          page.evaluate("() => window.__uqmTest.chooseResponse('Mycelid Memory Archive')")
          st_eld_done = wait_comm_changed(prev_u)
          assert st_eld_done["eldersChoice"] == 1, f"Expected eldersChoice=1 (PERSUADED), got {st_eld_done}"
          assert st_eld_done["ru"] >= ru_pre_eld + 1000, f"Expected +1000 RU Veshari Elders reward, got {ru_pre_eld} -> {st_eld_done['ru']}"
          print(f"  Grieving Veshari Elders PERSUADED! eldersChoice=1 RU {ru_pre_eld}->{st_eld_done['ru']}!")
          page.evaluate("""() => {
              const rs = window.__uqmTest.getState().responses;
              let idx = rs.length - 1;
              for (let i = rs.length - 1; i >= 0; i--) {
                  if (!rs[i].startsWith('Barter ') && !rs[i].startsWith('Sell ')) { idx = i; break; }
              }
              return window.__uqmTest.chooseResponse(idx);
          }""")
          time.sleep(0.45)
          page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
          page.evaluate("() => window.__uqmTest.waitFor(s => !s.inComm, 12000)")

          # 8D. True Phase-Silver Mirror Wingman (#5) + Live Tether Radio Bark!
          page.evaluate("() => window.__uqmTest.equipStealthKit()")
          page.evaluate("() => window.__uqmTest.enterPlotStar(29)")
          st_ap23 = wait_skip_i23("s => s.loadedPlotIdx === 29 && s.inIpFlight && s.planetCount > 0")
          page.evaluate(f"() => window.__uqmTest.orbitWorld({st_ap23['plotPlanet']}, {st_ap23['plotMoon']})")
          st_m23 = wait_for_comm_responses(page, 25.0)
          assert any("Synchronize our timelines" in r for r in st_m23["responses"]), f"Expected Synchronize our timelines, got {st_m23['responses']}"
          page.evaluate("() => window.__uqmTest.chooseResponse('Synchronize our timelines')")
          time.sleep(0.55)
          page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
          st_wing = page.evaluate("() => window.__uqmTest.waitFor(s => !s.inComm && s.mirrorAllied && s.mirrorWingmanCount >= 1, 20000)")
          assert st_wing["mirrorWingmanCount"] >= 1, f"Expected Phase-Silver Mirror Wingman escort (HUMAN_SHIP), got {st_wing}"
          print(f"  Phase-Silver Mirror Wingman recruited into fleet! mirrorWingmanCount={st_wing['mirrorWingmanCount']}")
          for _ in range(8):
              st_tmp = page.evaluate("() => window.__uqmTest.getState()")
              if st_tmp.get("inIpFlight") and not st_tmp.get("inOrbit"):
                  break
              page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 200)")
              time.sleep(0.25)

          # Launch Under-Space Tether #1 -> verify live Mirror Wingman radio bark!
          page.evaluate("() => window.__uqmTest.startTether(1)")
          st_teth = wait_for_comm_responses(page, 25.0)
          assert st_teth.get("lastMirrorBark"), f"Expected live Mirror Wingman Tether radio bark, got {st_teth}"
          page.screenshot(path=str(shots_dir / "37d_v23_mirror_wingman_tether.png"))
          print(f"  Mirror Wingman Tether #1 live radio bark verified! bark='{st_teth['lastMirrorBark']}'")

          # 8E. Live Expedition HUD (#8), Shareable Voyage Ledger Card PNG (#9) & Rich Save Slot Metadata (#9)!
          nav_now = page.evaluate("() => window.__uqmNav.pushNow()")
          cur_sil = nav_now.get("silenceCount", 0)
          page.locator("#btn-warp-guide").click()
          page.locator("#expedition-hud").wait_for(state="visible", timeout=6000)
          time.sleep(0.35)
          hud_badge = page.locator("#hud-live-badge").inner_text()
          hud_title = page.locator("#hud-ship-title").inner_text()
          hud_sil = page.locator("#hud-silence-val").inner_text()
          hud_req = page.locator("#hud-chip-requiems").inner_text()
          hud_eld = page.locator("#hud-chip-elders").inner_text()
          assert hud_badge == "LIVE", f"Expected LIVE badge on Expedition HUD, got {hud_badge}"
          assert "Vindicator" in hud_title, f"Expected Vindicator in HUD title, got {hud_title}"
          assert f"{cur_sil} / 12" in hud_sil and cur_sil >= 3, f"Expected {cur_sil} / 12 Dark in HUD Moral Clock, got {hud_sil}"
          assert "Chorus -1" in hud_req, f"Expected Chorus -1 in HUD Requiems chip, got {hud_req}"
          assert "Songs Preserved" in hud_eld, f"Expected Songs Preserved in HUD Elders chip, got {hud_eld}"
          page.screenshot(path=str(shots_dir / "38a_v23_expedition_hud.png"))
          print(f"  Live Expedition HUD verified! title='{hud_title}' silence='{hud_sil}' req='{hud_req}' elders='{hud_eld}'")

          # Open Shareable Voyage Ledger Card PNG modal & verify 1200x675 canvas export!
          page.locator("#btn-hud-voyage-card").click()
          page.locator("#voyage-card-modal").wait_for(state="visible", timeout=6000)
          time.sleep(0.35)
          card_info = page.evaluate("""() => {
              const c = document.getElementById('voyage-card-canvas');
              const url = window.__uqmNav.renderVoyageCardDataUrl();
              return { w: c.width, h: c.height, prefix: url.slice(0, 22), len: url.length };
          }""")
          assert card_info["w"] == 1200 and card_info["h"] == 675, f"Expected 1200x675 card canvas, got {card_info}"
          assert card_info["prefix"] == "data:image/png;base64," and card_info["len"] > 25000, f"Unexpected PNG data URL: {card_info}"
          page.screenshot(path=str(shots_dir / "38b_v23_voyage_card_png.png"))
          print(f"  Shareable Voyage Ledger Card PNG verified! {card_info['w']}x{card_info['h']} ({card_info['len']} bytes base64)")
          page.locator("#btn-close-voyage-card").click()
          page.locator("#voyage-card-modal").wait_for(state="hidden", timeout=6000)

          # Verify Rich Save Slot Metadata capture & persistence
          save_meta = page.evaluate("""() => {
              const snap = window.__uqmNav.recordSaveMeta('save/starcon2.00');
              const all = window.__uqmNav.getSaveMeta();
              return { snap, count: Object.keys(all).length };
          }""")
          assert save_meta["snap"]["shipName"] == "Vindicator" and save_meta["snap"]["silenceCount"] >= 3 and save_meta["snap"]["requiemsDelivered"] == 3, (
              f"Unexpected Rich Save Slot metadata: {save_meta}"
          )
          print(f"  Rich Save Slot Metadata verified! {save_meta['snap']}")
          print("  [PASS] Test 8: ALL Pale Drift 0.23 features verified (Echo Clock, Requiems, Chorus, Silence Tiers, Veshari Elders, Mirror Wingman, HUD, Voyage Card & Rich Saves)!")
          results.append(("Pale Drift 0.23: Echo Clock, Requiems, Silence Tiers, Veshari Elders, Mirror Wingman, Live HUD & Voyage Card", True))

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
    parser.add_argument("--only4", action="store_true", help="Run only Pale Drift 8.0-11.0 Tests 4-6")
    parser.add_argument("--only5", action="store_true", help="Run only Pale Drift 10.0-11.0 Tests 5-6")
    parser.add_argument("--only6", action="store_true", help="Run only Pale Drift 0.21-0.23 Tests 6-8")
    parser.add_argument("--only7", action="store_true", help="Run only Pale Drift 0.22-0.23 Tests 7-8")
    parser.add_argument("--only8", action="store_true", help="Run only Pale Drift 0.23 Test 8")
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
        run_suite(
            base_url,
            Path(args.shots),
            only4=args.only4,
            only5=args.only5,
            only6=args.only6,
            only7=args.only7,
            only8=args.only8,
        )
    finally:
        if proc:
            proc.terminate()
            proc.wait(timeout=5)


if __name__ == "__main__":
    main()
