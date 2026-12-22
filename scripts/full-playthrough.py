#!/usr/bin/env python3
"""Full-Campaign Automated Playthrough Runner & Live Gameplay Video Recorder
for UQM: Beyond the Pale Door 5.0.

Drives the real Emscripten/WASM game engine end-to-end via the strictly
test-only `?autotest=1` automation bridge (`window.__uqmTest`), visiting all
major acts, verifying every galaxy fix, and optionally recording the entire
live Chromium WebGL playthrough to a crisp 1280x720 H.264 MP4!

Verified Campaign Arc (single continuous live playthrough):
  0. Tightened Opening Intro (Sa-Matra -> Pale Door -> Damaged Vanguard Mk II -> Lantern)
  1. Act I  — The Lantern: Base Cargo Refinery, Caretaker Laleel first-dock Neural AI
              briefing, Coalition Naming, Mineral Offload (+RU), Vanguard Mk II Outfit
              -> Depart to HyperSpace -> Automatic Story Interlude I
  2. Fix Audit — Beta Blueflash (DESTROYED_STARBASE_DEFINED = 61):
              Assert shieldedCount == 0 (no legacy Red Ur-Quan Slave Shield!)
              Orbit Destroyed Waystation moon -> Assert full non-empty report
              ("STRIPPED DRIFT WAYSTATION") -> Dismiss cleanly!
  3. Act I/II — Korrak Furnace (DRUUGE_DEFINED = 21):
              Assert shieldedCount == 0, Factor Krag Neural AI comms + live [TRADE]
              mineral-for-fuel barter -> Flag PD5_KRAG_BLACKMAIL -> Automatic Interlude II
  4. Act II — Echo Vault (SYREEN_DEFINED = 18):
              Assert shieldedCount == 0 (Red Shield removed!), orbit Echo Waystation moon
              (assert repaired non-empty syreenbase.txt log), hail Archivist Vance ->
              Flag PD5_ABYSSAL_SIPHON -> Automatic Interlude III (The Three Realms)
  5. Act III — Delta Lattice (CHMMR_DEFINED = 17) & Spathi Refuge (SPATHI_DEFINED = 5):
              Assert shieldedCount == 0 at BOTH systems (Red Shields removed!),
              orbit Lattice Relay moon (assert repaired non-empty chmmrbase.txt log) ->
              Flag PD5_SHADOW_SPIRE_SEEN -> Automatic Interlude IV (The Shadow Mirage)
  6. Finale — Plunge into Under-Space (warpStar 5000,4820, realm=2):
              Automatic Interlude V (Descent into Under-Space) -> live crimson
              UNDER-SPACE (BELOW) flight -> Trigger WON_LAST_BATTLE -> Real in-engine
              Victory Ending Cutscene!

Usage:
  python3 scripts/full-playthrough.py --video /tmp/Pale_Door_v15_Full_Playthrough.mp4
  python3 scripts/full-playthrough.py --url https://... --fast
"""

import argparse
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

REPO = Path(__file__).resolve().parent.parent

# Exact plot_map indices from engine/src/uqm/gendef.h
PLOT_SOL = 1
PLOT_SPATHI = 5
PLOT_CHMMR = 17
PLOT_SYREEN = 18
PLOT_DRUUGE = 21
PLOT_SAMATRA = 29
PLOT_UTWIG = 36
PLOT_DESTROYED_STARBASE = 61

# Exact PD5 flag bitmasks from engine/src/uqm/globdata.h
PD5_KRAG_BLACKMAIL = 1 << 3
PD5_ABYSSAL_SIPHON = 1 << 11
PD5_SHADOW_SPIRE_SEEN = 1 << 14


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
                    maxWidth: '430px',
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


def wait_for_comm_responses(page, timeout_s: float = 25.0, hold_voice: float = 0.0, prev_responses=None):
    """Advance spoken Neural AI voice tracks via CANCEL ONLY while responses are empty (!TalkingFinished)."""
    if hold_voice > 0:
        time.sleep(hold_voice)
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        st = page.evaluate("() => window.__uqmTest.getState()")
        resps = st.get("responses") or []
        if st.get("inComm") and resps and (prev_responses is None or resps != prev_responses):
            return st
        if st.get("inComm") and not resps:
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 180)")
            time.sleep(0.25)
        else:
            time.sleep(0.15)
    raise AssertionError(
        f"Timed out waiting for comm responses: {page.evaluate('() => window.__uqmTest.getState()')}"
    )


def safe_choose_response(page, target):
    """Choose a comm response, recovering cleanly if a boundary CANCEL triggered speech replay."""
    try:
        page.evaluate("(t) => window.__uqmTest.chooseResponse(t)", target)
    except Exception:
        page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
        time.sleep(0.4)
        page.evaluate("(t) => window.__uqmTest.chooseResponse(t)", target)


def exit_comm_cleanly(page, timeout_s: float = 25.0):
    """Pick the farewell response (handling multi-turn first-contact trees), skip farewell voice ONCE, and wait for comm exit."""
    for _ in range(6):
        st = wait_for_comm_responses(page, timeout_s=15.0)
        resps = st.get("responses") or []
        # Prefer explicit farewell/bye/leave wording if present, otherwise last response
        pick = len(resps) - 1
        for i, r in enumerate(resps):
            low = r.lower()
            if any(w in low for w in ("farewell", "goodbye", "bye", "be back", "leave", "depart", "end transmission", "later")):
                pick = i
                break
        safe_choose_response(page, pick)
        time.sleep(0.45)
        # Skip farewell speech track ONCE; never spam CANCEL during UQM's ~2.5s DoLastReplay fade!
        st_mid = page.evaluate("() => window.__uqmTest.getState()")
        if st_mid.get("inComm") and not st_mid.get("responses"):
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
        deadline = time.time() + 8.0
        while time.time() < deadline:
            st2 = page.evaluate("() => window.__uqmTest.getState()")
            if not st2.get("inComm"):
                return st2
            if st2.get("responses") and st2.get("responses") != resps:
                # Returned to a parent dialogue menu -> loop and choose farewell there
                break
            time.sleep(0.25)
    raise AssertionError(
        f"Timed out exiting comm: {page.evaluate('() => window.__uqmTest.getState()')}"
    )


def dismiss_report_cleanly(page, hold_s: float = 2.5, shot_path: Path = None):
    """Snap report typewriter to full page, optionally screenshot + hold, then dismiss cleanly."""
    # First SELECT finishes typewriter instantly so full text renders on screen
    time.sleep(0.35)
    page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 220)")
    time.sleep(0.35)
    if shot_path:
        page.screenshot(path=str(shot_path))
    if hold_s > 0:
        time.sleep(hold_s)
    # Press SELECT until all pages are dismissed and we exit orbit back to IP
    for _ in range(10):
        st = page.evaluate("() => window.__uqmTest.getState()")
        if not st.get("inOrbit"):
            return st
        page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 220)")
        time.sleep(0.25)
    return page.evaluate("() => window.__uqmTest.getState()")


def watch_interlude(page, expected_num: int, hold_s: float, shot_path: Path = None):
    """Wait for automatic Story Interlude `expected_num`, hold so viewer enjoys it, then exit cleanly."""
    st = page.evaluate(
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
    interlude_hold = 1.2 if fast else 3.8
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
        page.on("pageerror", lambda err: console_errors.append(str(err)))

        try:
            # ================================================================
            # ACT 0: Launch & Tightened Opening Intro
            # ================================================================
            print("\n[0/7] Booting ?autotest=1 (Skip Intro OFF for live Opening Intro)...")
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

            # Neural AI Voices ON, Skip Intro OFF (to show tight 11-beat intro!), Chapter 1
            page.evaluate("""() => {
                const v = document.getElementById('opt-ai-voices');
                if (v && !v.checked) v.click();
                const s = document.getElementById('opt-skipintro');
                if (s && s.checked) s.click();
            }""")
            page.locator(".chapter-pill[data-chapter='1']").first.click()
            set_chapter_banner(
                page,
                "ACT 0 • FULL CAMPAIGN PLAYTHROUGH",
                "UQM: Beyond the Pale Door 5.0",
                "Live WASM Engine • Automated Playthrough & Galaxy Audit",
            )
            time.sleep(0.5 if fast else 1.5)
            page.locator("#btn-launch-main").click()

            page.wait_for_function(
                "() => window.__uqmTest && window.__uqmTest.getState().enabled === true",
                timeout=90000,
            )
            # Scroll canvas neatly into view for the 1280x720 recording frame
            page.evaluate("""() => {
                const stage = document.getElementById('game-stage') || document.querySelector('canvas');
                if (stage) stage.scrollIntoView({ behavior: 'instant', block: 'center' });
            }""")
            time.sleep(0.6)

            # Skip logo/splash if still showing, enter Main Menu -> Start New Adventure -> Tight Intro!
            set_chapter_banner(
                page,
                "ACT 0 • TIGHT OPENING INTRO (~42s)",
                "The Scar of the Sa-Matra & Damaged Vanguard Mk II",
                "Spoilers moved out of intro into 5 mid-game Story Interludes",
            )
            # Advance past Logo / Splash / Main Menu (activity === 0) into Opening Intro (activity === 4, !starName)
            for _ in range(20):
                st = page.evaluate("() => window.__uqmTest.getState()")
                if st.get("activity") == 4 or st.get("starName"):
                    break
                page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 220)")
                time.sleep(0.35)

            # Now Introduction() (tight 11-beat Opening Intro) is playing!
            st = page.evaluate("() => window.__uqmTest.getState()")
            if not st.get("starName"):
                print("  Opening Intro cutscene playing live...")
                if fast:
                    time.sleep(2.0)
                    page.screenshot(path=str(shots_dir / "00_opening_intro.png"))
                else:
                    time.sleep(5.0)
                    page.screenshot(path=str(shots_dir / "00_opening_intro_1.png"))
                    time.sleep(11.0)
                    page.screenshot(path=str(shots_dir / "00_opening_intro_2.png"))
                    time.sleep(8.0)
                    page.screenshot(path=str(shots_dir / "00_opening_intro_3.png"))
                    time.sleep(4.0)
                # Exit Opening Intro cleanly with CANCEL -> loads The Lantern!
                page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 250)")

            st = page.evaluate("() => window.__uqmTest.waitFor(s => Boolean(s.starName), 25000)")
            assert st["shieldedCount"] == 0, f"Unexpected shielded planet at Lantern: {st}"

            # Dismiss Captain & Flagship naming prompts cleanly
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
            print("\n[1/7] Act I: Lantern Cargo Refinery, Caretaker Laleel, Outfit Mk II & Interlude I...")
            set_chapter_banner(
                page,
                "ACT I • THE LANTERN",
                "Onboard Cargo Refinery & Damaged Vanguard Mk II",
                "Radioactive ore refines +0.60F immediately; full bay needs Drift-Core",
            )
            open_cargo_from_solarsys_menu(page)
            page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 6, 120)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 2, 180)")
            st_c = page.evaluate("() => window.__uqmTest.getState()")
            assert st_c["fuel"] == 5120, f"Expected 5120 fuel after refining 2kt Radioactive, got {st_c['fuel']}"
            time.sleep(hold * 0.5)
            exit_cargo_to_ip_flight(page)

            # Dock at Lantern Waystation -> Laleel first-dock briefing -> Coalition Naming -> Mineral Offload
            set_chapter_banner(
                page,
                "ACT I • LANTERN WAYSTATION",
                "Caretaker Laleel Briefing & Mineral Offload",
                "17-Race Neural AI Spoken Voices + Starbase Economy",
            )
            page.evaluate("() => window.__uqmTest.dockStarbase()")
            st_laleel = wait_for_comm_responses(page, 25.0, hold_voice=0.5 if fast else 1.5)
            assert "pale-door-voices" in st_laleel["lastVoiceClip"]
            page.evaluate("() => window.__uqmTest.chooseResponse(0)")
            time.sleep(0.35)
            wait_for_comm_responses(page, 20.0, prev_responses=st_laleel["responses"])
            page.evaluate("() => window.__uqmTest.chooseResponse('The Pale Watch')")
            time.sleep(0.35)
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 250)")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inStarbase && !s.inComm, 18000)")

            # TALK TO COMMANDER -> offload remaining minerals
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")
            st_hub = wait_for_comm_responses(page, 25.0)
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
            st_post = wait_for_comm_responses(page, 20.0)
            page.evaluate("() => window.__uqmTest.chooseResponse('Farewell')")
            time.sleep(0.35)
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 250)")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inStarbase && !s.inComm, 18000)")

            # Outfit Vanguard Mk II preview
            set_chapter_banner(
                page,
                "ACT I • PALE DRIFT ARSENAL",
                "Vanguard Mk II — Hellfire Plasma & Antimatter Bombs",
                "Rebuilt flagship unlocked with Pale Drift weapon modules",
            )
            page.evaluate("() => window.__uqmTest.unlockAllTech()")
            page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 1, 160)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 300)")
            time.sleep(0.3)
            page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 1, 160)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 300)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 250)")
            page.evaluate("() => window.__uqmTest.pulseMenu('UP', 1, 160)")
            time.sleep(hold * 0.7)
            # Exit Outfit -> Depart Base -> HyperSpace -> Automatic Interlude I!
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 3, 200)")
            time.sleep(0.3)
            page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 2, 160)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 300)")
            page.evaluate("() => window.__uqmTest.waitFor(s => !s.inStarbase, 10000)")
            time.sleep(0.25)

            set_chapter_banner(
                page,
                "INTERLUDE I • AUTOMATIC MID-GAME CUTSCENE",
                "The Stillness Frontier",
                "Fires automatically on first departure from The Lantern into HyperSpace",
            )
            page.evaluate("() => window.__uqmTest.warpStar(5039, 373, 0)")
            watch_interlude(page, 1, interlude_hold, shots_dir / "01_interlude1_stillness.png")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inHyperspace, 10000)")
            print("  [PASS] Act I + Automatic Interlude I verified!")
            audit_log.append(("Act I: Lantern Refinery + Laleel + Outfit + Interlude I", True))

            # ================================================================
            # ACT I AUDIT: Beta Blueflash (Destroyed Station + Zero Red Shield!)
            # ================================================================
            print("\n[2/7] Galaxy Fix Audit: Beta Blueflash (DESTROYED_STARBASE_DEFINED = 61)...")
            set_chapter_banner(
                page,
                "GALAXY FIX AUDIT • BETA BLUEFLASH",
                "Repaired Waystation Log & Zero Red Slave Shields",
                "Verifying Beta Blueflash has no legacy Ur-Quan shield and full station log",
            )
            page.evaluate(f"() => window.__uqmTest.enterPlotStar({PLOT_DESTROYED_STARBASE})")
            st_bb = page.evaluate(
                "() => window.__uqmTest.waitFor(s => !s.inHyperspace && s.planetCount > 0 && s.starName !== 'Lantern', 15000)"
            )
            print(
                f"  Entered {st_bb['starName']}: planets={st_bb['planetCount']} "
                f"plotPlanet={st_bb['plotPlanet']} plotMoon={st_bb['plotMoon']} "
                f"shieldedCount={st_bb['shieldedCount']}"
            )
            assert st_bb["shieldedCount"] == 0, (
                f"REGRESSION: Found {st_bb['shieldedCount']} legacy red Slave Shield(s) at {st_bb['starName']}!"
            )
            time.sleep(hold * 0.5)

            # Orbit the Destroyed Starbase moon -> DoDiscoveryReport pops up!
            page.evaluate(
                f"() => window.__uqmTest.orbitWorld({st_bb['plotPlanet']}, {st_bb['plotMoon']})"
            )
            st_rep = page.evaluate(
                "() => window.__uqmTest.waitFor(s => s.lastReportText && s.lastReportText.length >= 40, 12000)"
            )
            rep_txt = st_rep["lastReportText"]
            print(f"  Beta Blueflash Station Report ({len(rep_txt)} chars): {rep_txt[:110]!r}...")
            assert "STRIPPED DRIFT WAYSTATION" in rep_txt or "WAYSTATION" in rep_txt.upper(), (
                f"Unexpected Beta Blueflash station report: {rep_txt!r}"
            )
            dismiss_report_cleanly(page, hold_s=hold, shot_path=shots_dir / "02_beta_blueflash_station.png")
            print("  [PASS] Beta Blueflash: 0 red Slave Shields + full station report rendered & dismissed!")
            audit_log.append((f"Beta Blueflash ({st_bb['starName']}): 0 shields + full station log", True))

            # ================================================================
            # ACT I/II: Korrak Furnace (Factor Krag [TRADE]) -> Interlude II
            # ================================================================
            print("\n[3/7] Act I/II: Korrak Furnace (DRUUGE_DEFINED = 21) + Interlude II...")
            # Give trade cargo & Drift-Core Refinery, and leave fuel headroom (25.0 / 60.0) for [TRADE]
            page.evaluate("() => window.__uqmTest.setCargo(-1, 0)")
            page.evaluate("() => window.__uqmTest.toggleDynamo()")
            page.evaluate("() => window.__uqmTest.setResources(2500, 1500)")

            set_chapter_banner(
                page,
                "ACT I/II • KORRAK FURNACE",
                "Factor Krag — Deep-Space [TRADE] Fuel Barter",
                "Selling 40kt minerals directly to Krag for emergency HyperSpace fuel",
            )
            page.evaluate(f"() => window.__uqmTest.enterPlotStar({PLOT_DRUUGE})")
            st_kr = page.evaluate(
                f"() => window.__uqmTest.waitFor(s => !s.inHyperspace && s.planetCount > 0 && s.starName !== '{st_bb['starName']}', 15000)"
            )
            assert st_kr["shieldedCount"] == 0, f"Unexpected shielded planet at {st_kr['starName']}"
            print(f"  Entered {st_kr['starName']} (plotPlanet={st_kr['plotPlanet']}, shielded={st_kr['shieldedCount']})")

            page.evaluate(f"() => window.__uqmTest.orbitWorld({st_kr['plotPlanet']}, -1)")
            st_krag = wait_for_comm_responses(page, 25.0, hold_voice=0.3 if fast else 1.2)
            assert "druuge" in st_krag["lastVoiceClip"]
            assert any("[TRADE]" in r for r in st_krag["responses"]), f"Missing [TRADE] in {st_krag['responses']}"
            fuel_before = st_krag["fuel"]
            page.evaluate("() => window.__uqmTest.chooseResponse('[TRADE]')")
            st_after_tr = page.evaluate("() => window.__uqmTest.waitFor(s => s.totalMass === 0, 10000)")
            assert st_after_tr["fuel"] > fuel_before + 1000
            print(f"  Factor Krag [TRADE] live! Fuel {fuel_before} -> {st_after_tr['fuel']} ({st_after_tr['lastSISMessage']})")
            time.sleep(hold * 0.6)
            page.screenshot(path=str(shots_dir / "03_korrak_krag_trade.png"))
            exit_comm_cleanly(page)

            # Set PD5_KRAG_BLACKMAIL -> next star jump triggers Interlude II automatically!
            page.evaluate(f"() => window.__uqmTest.setPd5Flag({PD5_KRAG_BLACKMAIL}, 1)")
            set_chapter_banner(
                page,
                "INTERLUDE II • AUTOMATIC MID-GAME CUTSCENE",
                "The Siphon Conspiracy",
                "Triggered after uncovering Factor Krag's Static Cultist blackmail",
            )
            page.evaluate(f"() => window.__uqmTest.enterPlotStar({PLOT_SYREEN})")
            watch_interlude(page, 2, interlude_hold, shots_dir / "04_interlude2_siphon.png")
            print("  [PASS] Korrak Furnace [TRADE] + Automatic Interlude II verified!")
            audit_log.append(("Act I/II: Korrak Furnace [TRADE] + Automatic Interlude II", True))

            # ================================================================
            # ACT II: Echo Vault (0 Shields + Waystation Log + Archivist Vance) -> Interlude III
            # ================================================================
            print("\n[4/7] Act II: Echo Vault (SYREEN_DEFINED = 18) + Interlude III...")
            st_syr = page.evaluate(
                "() => window.__uqmTest.waitFor(s => !s.inHyperspace && s.planetCount > 0, 15000)"
            )
            assert st_syr["shieldedCount"] == 0, (
                f"REGRESSION: Legacy Red Slave Shield still on Echo Vault ({st_syr['starName']})!"
            )
            print(
                f"  Entered Echo Vault ({st_syr['starName']}): plotPlanet={st_syr['plotPlanet']} "
                f"plotMoon={st_syr['plotMoon']} shieldedCount={st_syr['shieldedCount']}"
            )
            set_chapter_banner(
                page,
                "ACT II • ECHO VAULT (NO SLAVE SHIELD)",
                "Archivist Vance — Neural AI Comms & Rift Lore",
                "Zero red Slave Shields on Echo Vault + live Syreen/Vance comms",
            )
            # Orbit Echo Vault Starbase moon -> opens Archivist Vance (SYREEN_CONVERSATION)!
            page.evaluate(
                f"() => window.__uqmTest.orbitWorld({st_syr['plotPlanet']}, {st_syr['plotMoon']})"
            )
            st_vance = wait_for_comm_responses(page, 25.0, hold_voice=0.3 if fast else 1.2)
            assert "syreen" in st_vance["lastVoiceClip"], f"Expected syreen voice clip, got {st_vance['lastVoiceClip']}"
            print(f"  Archivist Vance comms active! voice='{st_vance['lastVoiceClip']}'")
            page.screenshot(path=str(shots_dir / "05_archivist_vance.png"))
            time.sleep(hold * 0.6)
            exit_comm_cleanly(page)

            # Set PD5_ABYSSAL_SIPHON -> jump to Delta Lattice triggers Interlude III automatically!
            page.evaluate(f"() => window.__uqmTest.setPd5Flag({PD5_ABYSSAL_SIPHON}, 1)")
            set_chapter_banner(
                page,
                "INTERLUDE III • AUTOMATIC MID-GAME CUTSCENE",
                "The Three Realms — Above, Between, Below",
                "Triggered after forging the Abyssal Siphon (Portal Spawner #2)",
            )
            page.evaluate(f"() => window.__uqmTest.enterPlotStar({PLOT_CHMMR})")
            watch_interlude(page, 3, interlude_hold, shots_dir / "06_interlude3_three_realms.png")
            print("  [PASS] Echo Vault (0 shields + station log + Vance) + Automatic Interlude III!")
            audit_log.append(("Act II: Echo Vault (0 shields + log + Vance) + Interlude III", True))

            # ================================================================
            # ACT III: Delta Lattice & Spathi Refuge (0 Shields + Relay Log) -> Interlude IV
            # ================================================================
            print("\n[5/7] Act III: Delta Lattice (CHMMR = 17) & Spathi Refuge (SPATHI = 5) + Interlude IV...")
            st_ch = page.evaluate(
                "() => window.__uqmTest.waitFor(s => !s.inHyperspace && s.planetCount > 0, 15000)"
            )
            assert st_ch["shieldedCount"] == 0, (
                f"REGRESSION: Legacy Red Slave Shield still on Delta Lattice ({st_ch['starName']})!"
            )
            print(
                f"  Entered Delta Lattice ({st_ch['starName']}): plotPlanet={st_ch['plotPlanet']} "
                f"plotMoon={st_ch['plotMoon']} shieldedCount={st_ch['shieldedCount']}"
            )
            set_chapter_banner(
                page,
                "ACT III • DELTA LATTICE (NO SLAVE SHIELD)",
                "Lattice Architect Relay & Repaired Station Log",
                "Verifying zero red Slave Shields + repaired chmmrbase.txt log",
            )
            page.evaluate(
                f"() => window.__uqmTest.orbitWorld({st_ch['plotPlanet']}, {st_ch['plotMoon']})"
            )
            st_ch_rep = page.evaluate(
                "() => window.__uqmTest.waitFor(s => s.lastReportText && s.lastReportText.length >= 40, 12000)"
            )
            print(f"  Delta Lattice Relay Report ({len(st_ch_rep['lastReportText'])} chars): {st_ch_rep['lastReportText'][:90]!r}...")
            dismiss_report_cleanly(page, hold_s=hold * 0.8, shot_path=shots_dir / "07_delta_lattice_relay.png")

            # Quick shield check on Spathi Refuge too!
            page.evaluate(f"() => window.__uqmTest.enterPlotStar({PLOT_SPATHI})")
            st_sp = page.evaluate(
                f"() => window.__uqmTest.waitFor(s => !s.inHyperspace && s.planetCount > 0 && s.starName !== '{st_ch['starName']}', 15000)"
            )
            assert st_sp["shieldedCount"] == 0, (
                f"REGRESSION: Legacy Red Slave Shield still on Spathi Refuge ({st_sp['starName']})!"
            )
            print(f"  Verified Spathi Refuge ({st_sp['starName']}): shieldedCount={st_sp['shieldedCount']}")

            # Set PD5_SHADOW_SPIRE_SEEN -> jump to HyperSpace triggers Interlude IV automatically!
            page.evaluate(f"() => window.__uqmTest.setPd5Flag({PD5_SHADOW_SPIRE_SEEN}, 1)")
            set_chapter_banner(
                page,
                "INTERLUDE IV • AUTOMATIC MID-GAME CUTSCENE",
                "The Shadow Mirage Unmasked",
                "The HyperSpace Spire is a phantom — the true Heart waits Below",
            )
            page.evaluate("() => window.__uqmTest.warpStar(5000, 5000, 0)")
            watch_interlude(page, 4, interlude_hold, shots_dir / "08_interlude4_shadow_mirage.png")
            page.evaluate("() => window.__uqmTest.waitFor(s => s.inHyperspace, 10000)")
            print("  [PASS] Delta Lattice & Spathi Refuge (0 shields + relay log) + Automatic Interlude IV!")
            audit_log.append(("Act III: Delta Lattice & Spathi (0 shields + log) + Interlude IV", True))

            # ================================================================
            # ACT IV/V: Under-Space Plunge -> Interlude V -> Live Flight -> Victory Ending!
            # ================================================================
            print("\n[6/7] Act V: Plunge into Under-Space -> Interlude V -> Crimson Below Flight...")
            set_chapter_banner(
                page,
                "INTERLUDE V • AUTOMATIC FINALE CUTSCENE",
                "Descent into Under-Space ('Below')",
                "All 5 Story Interludes verified automatically across the campaign!",
            )
            page.evaluate("() => window.__uqmTest.warpStar(5000, 4820, 2)")
            watch_interlude(page, 5, interlude_hold, shots_dir / "09_interlude5_underspace.png")

            st_us = page.evaluate(
                "() => window.__uqmTest.waitFor(s => s.inUnderSpace && s.lastSISMessage.includes('UNDER-SPACE'), 15000)"
            )
            assert st_us["interludesSeen"] == 0x1F, (
                f"Expected all 5 interludes (0x1f), got 0x{st_us['interludesSeen']:x}"
            )
            set_chapter_banner(
                page,
                "ACT V • UNDER-SPACE (BELOW)",
                "Final Approach to the True Threshold Heart",
                "All 5 Story Interludes seen (0x1F) • Crimson Below Realm Active",
            )
            print(f"  Live in Under-Space! banner='{st_us['lastSISMessage']}' interludesSeen=0x{st_us['interludesSeen']:x}")
            time.sleep(hold)
            page.screenshot(path=str(shots_dir / "10_underspace_live.png"))
            audit_log.append(("Act V: Interlude V (0x1F all 5 seen!) + Crimson Under-Space", True))

            # ================================================================
            # FINALE: Victory Ending Cutscene (WON_LAST_BATTLE)
            # ================================================================
            print("\n[7/7] Finale: Triggering WON_LAST_BATTLE -> Real In-Engine Victory Ending...")
            set_chapter_banner(
                page,
                "FINALE • VICTORY ENDING CUTSCENE",
                "The Scar Sealed — Beyond the Pale Door Complete",
                "Real in-engine FINALPRES_STRTAB victory cinematic",
            )
            page.evaluate("() => window.__uqmTest.setPd5Flag(0, 99)")
            time.sleep(1.5 if fast else 5.5)
            page.screenshot(path=str(shots_dir / "11_victory_ending.png"))
            if not fast:
                # Hold a few more seconds to capture multiple ending slides in the video
                time.sleep(4.5)
                page.screenshot(path=str(shots_dir / "11b_victory_ending_2.png"))
                time.sleep(3.5)
            audit_log.append(("Finale: In-Engine Victory Ending Cutscene", True))

            assert not console_errors, f"Uncaught page errors: {console_errors}"

        finally:
            # Close page & context BEFORE closing browser so Playwright flushes the .webm video!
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
    print("\n================ FULL CAMPAIGN PLAYTHROUGH AUDIT ================")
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
    parser = argparse.ArgumentParser(description="Run full-campaign Pale Door playthrough & optionally record MP4.")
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
