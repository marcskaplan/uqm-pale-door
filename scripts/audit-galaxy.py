#!/usr/bin/env python3
"""Exhaustive 70-Plot-System Live WASM Galaxy Auditor for UQM: Beyond the Pale Door.

Jumps through EVERY plot star system in engine/src/uqm/gendef.h (indices 1..69),
orbits each system's plotPlanet and plotMoon (when present), and records:
  - Star name, planet count, shieldedCount (must be 0!)
  - Orbital comms (commRace, voice clip, first response lines, vanilla-race leak check)
  - Orbital discovery reports (length, snippet, empty/corrupt check, vanilla-term check)
  - Any page/runtime errors or hangs!

Writes a machine-readable JSON audit report to /tmp/uqm-galaxy-audit.json and prints
an actionable defect summary so autonomous fix loops can drive defects to 0.
"""

import argparse
import json
import os
import re
import subprocess
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

REPO = Path(__file__).resolve().parent.parent

# Known Pale Drift commRace enum values (from engine/src/uqm/commglue.h)
# Any comm trigger whose voice clip does NOT contain "pale-door-voices" is flagged!
VANILLA_LEAK_TERMS = [
    "earthling", "syreen", "chmmr", "ilwrath", "mycon", "pkunk", "shofixti",
    "thraddash", "vux", "yehat", "zoq-fot-pik", "slylandro", "chenjesu",
    "mmrnmhrm", "utwig", "druuge", "supox", "umgah", "kohr-ah", "kzer-za",
    "commander hayes", "slave shield", "sun device", "ultron", "aqua helix",
]


def parse_gendef_plots():
    src = (REPO / "engine/src/uqm/gendef.h").read_text()
    m = re.search(r"enum\s*\{(.*?)\};", src, re.S)
    idx = 0
    plots = []
    for line in m.group(1).splitlines():
        line = line.split("//")[0].strip()
        if not line:
            continue
        if "NUM_PLOTS" in line:
            break
        if "=" in line:
            name, val = [x.strip() for x in line.rstrip(",").split("=")]
            idx = int(val)
        else:
            name = line.rstrip(",").strip()
        plots.append((idx, name))
        idx += 1
    return plots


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
    raise RuntimeError(f"server.mjs on :{port} did not become ready")


def fast_leave_orbit(page, plot_idx: int, in_comm: bool = False, had_report: bool = False):
    """Leave PlanetOrbitMenu / discovery report / encounter / comm cleanly and return to IP flight."""
    if had_report:
        for _ in range(10):
            st = page.evaluate("() => window.__uqmTest.getState()")
            if st.get("inIpFlight") and not st.get("inOrbit"):
                return
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 100)")
            time.sleep(0.14)

    if in_comm:
        page.evaluate(f"() => window.__uqmTest.enterPlotStar({plot_idx})")
        for _ in range(25):
            time.sleep(0.12)
            st = page.evaluate("() => window.__uqmTest.getState()")
            if st.get("inIpFlight") and not st.get("inComm") and not st.get("inOrbit") and not st.get("inEncounter"):
                return
        return

    st = page.evaluate("() => window.__uqmTest.getState()")
    if st.get("inOrbit") and not st.get("inComm") and not st.get("inEncounter"):
        # Inside PlanetOrbitMenu (cursor starts at SCAN=0). UP wraps to LEAVE ORBIT=5.
        page.evaluate("() => window.__uqmTest.pulseMenu('UP', 1, 100)")
        time.sleep(0.10)
        page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 120)")
        for _ in range(20):
            time.sleep(0.10)
            st = page.evaluate("() => window.__uqmTest.getState()")
            if st.get("inIpFlight") and not st.get("inOrbit") and not st.get("inComm"):
                return

    st = page.evaluate("() => window.__uqmTest.getState()")
    if not st.get("inIpFlight") or st.get("inOrbit") or st.get("inComm") or st.get("inEncounter"):
        page.evaluate(f"() => window.__uqmTest.enterPlotStar({plot_idx})")
        for _ in range(25):
            time.sleep(0.12)
            st = page.evaluate("() => window.__uqmTest.getState()")
            if st.get("inIpFlight") and not st.get("inOrbit") and not st.get("inComm") and not st.get("inEncounter"):
                return


MOON_PLOT_NAMES = {
    "SPATHI_DEFINED", "CHMMR_DEFINED", "SYREEN_DEFINED", "BURVIXESE_DEFINED",
    "BOMB_DEFINED", "TAALO_PROTECTOR_DEFINED", "SHIP_VAULT_DEFINED",
    "SAMATRA_DEFINED", "DESTROYED_STARBASE_DEFINED", "ZOQ_COLONY2_DEFINED",
    "MELNORME1_DEFINED", "MELNORME7_DEFINED",
}


def probe_orbit(page, plot_idx: int, planet_idx: int, moon_idx: int):
    """Orbit (planet_idx, moon_idx), auto-HAIL hostile encounters, inspect comm/report/orbit, then return."""
    prev_rep = page.evaluate("() => window.__uqmTest.getState().lastReportText || ''")
    prev_voice = page.evaluate("() => window.__uqmTest.getState().lastVoiceClip || ''")
    try:
        page.evaluate(f"() => window.__uqmTest.orbitWorld({planet_idx}, {moon_idx})")
    except Exception as exc:
        return {"target": f"P{planet_idx}" + (f"M{moon_idx}" if moon_idx >= 0 else ""),
                "planetType": "", "inComm": False, "commRace": -1, "voice": "", "responses": [],
                "report": "", "inOrbit": False, "defects": [f"ORBIT_TIMEOUT({exc})"]}

    # Wait up to 4.0s for EnterPlanetOrbit to reach Encounter (HAIL/ATTACK), Comm, Report, or PlanetOrbitMenu
    st = {}
    orbit_seen_at = None
    last_hail_at = 0.0
    deadline = time.time() + 4.0
    while time.time() < deadline:
        st = page.evaluate("() => window.__uqmTest.getState()")
        rep_now = st.get("lastReportText", "")
        if st.get("inComm"):
            break
        if st.get("inEncounter"):
            orbit_seen_at = None
            if time.time() - last_hail_at >= 0.45:
                last_hail_at = time.time()
                page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 160)")
                deadline = max(deadline, time.time() + 3.0)
            time.sleep(0.15)
            continue
        if rep_now and rep_now != prev_rep:
            break
        if st.get("inOrbit") and not st.get("inEncounter") and st.get("planetTypeName"):
            if orbit_seen_at is None:
                orbit_seen_at = time.time()
            elif time.time() - orbit_seen_at >= 1.25:
                break
        time.sleep(0.10)

    outcome = {
        "target": f"P{planet_idx}" + (f"M{moon_idx}" if moon_idx >= 0 else ""),
        "planetType": st.get("planetTypeName", ""),
        "inComm": st.get("inComm", False),
        "commRace": st.get("commRace", -1),
        "voice": "",
        "responses": [],
        "report": "",
        "inOrbit": st.get("inOrbit", False),
        "defects": [],
    }

    if st.get("inComm"):
        for _ in range(14):
            st = page.evaluate("() => window.__uqmTest.getState()")
            if st.get("lastVoiceClip") and st["lastVoiceClip"] != prev_voice:
                outcome["voice"] = st["lastVoiceClip"]
            if st.get("responses"):
                outcome["responses"] = st["responses"]
                break
            if not st.get("inComm"):
                break
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 160)")
            time.sleep(0.18)
        if not outcome["voice"]:
            outcome["voice"] = st.get("lastVoiceClip", "")
        if "pale-door-voices" not in outcome["voice"]:
            outcome["defects"].append(f"NON_PALE_DOOR_VOICE_OR_VANILLA_RACE(commRace={outcome['commRace']}, voice={outcome['voice']!r})")
        for r in outcome["responses"]:
            low = r.lower()
            for term in VANILLA_LEAK_TERMS:
                if term in low:
                    outcome["defects"].append(f"VANILLA_TERM_IN_RESP({term!r} in {r!r})")
    else:
        rep = st.get("lastReportText", "")
        if rep and rep != prev_rep:
            outcome["report"] = rep
            if len(rep.strip()) < 40:
                outcome["defects"].append(f"SHORT_REPORT({len(rep)} chars: {rep!r})")
            low = rep.lower()
            for term in VANILLA_LEAK_TERMS:
                if term in low:
                    outcome["defects"].append(f"VANILLA_TERM_IN_REPORT({term!r})")

    fast_leave_orbit(page, plot_idx, in_comm=bool(outcome["inComm"]), had_report=bool(outcome["report"]))
    return outcome


def run_audit(base_url: str, out_json: Path, limit_plots=None):
    plots = [(i, n) for (i, n) in parse_gendef_plots() if i >= 1]
    if limit_plots:
        plots = plots[:limit_plots]

    records = []
    defects_all = []

    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path="/usr/bin/google-chrome",
            headless=True,
            args=[
                "--no-sandbox", "--disable-setuid-sandbox",
                "--autoplay-policy=no-user-gesture-required",
                "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
            ],
        )
        context = browser.new_context(viewport={"width": 1280, "height": 720})
        page = context.new_page()
        page_errors = []
        page.on("pageerror", lambda err: page_errors.append(str(err)))

        try:
            sep = "&" if "?" in base_url else "?"
            page.goto(f"{base_url}{sep}autotest=1", wait_until="domcontentloaded", timeout=60000)
            page.evaluate("""async () => {
                if ('serviceWorker' in navigator) {
                    const regs = await navigator.serviceWorker.getRegistrations();
                    for (const r of regs) await r.unregister();
                }
            }""")
            page.wait_for_selector("#btn-launch-main", timeout=20000)
            page.wait_for_function("() => document.getElementById('status-chip')?.dataset.state === 'ready'", timeout=20000)
            page.evaluate("""() => {
                const v = document.getElementById('opt-ai-voices');
                if (v && !v.checked) v.click();
                const s = document.getElementById('opt-skipintro');
                if (s && !s.checked) s.click();
            }""")
            page.locator(".chapter-pill[data-chapter='1']").first.click()
            page.locator("#btn-launch-main").click()
            page.wait_for_function("() => window.__uqmTest && window.__uqmTest.getState().enabled === true", timeout=90000)
            time.sleep(0.8)
            for _ in range(12):
                st = page.evaluate("() => window.__uqmTest.getState()")
                if st.get("starName"):
                    break
                try:
                    page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 220)")
                except Exception:
                    time.sleep(0.5)
                time.sleep(0.35)
            page.evaluate("() => window.__uqmTest.waitFor(s => Boolean(s.starName), 20000)")
            time.sleep(0.4)
            for _ in range(6):
                st = page.evaluate("() => window.__uqmTest.getState()")
                if st.get("lastStatusMessage") != "Enter a name":
                    break
                page.keyboard.press("Escape")
                time.sleep(0.25)
            page.evaluate("() => window.__uqmTest.setPd5Flag(0x1F << 21, 1)")
            page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 3, 120)")
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 180)")
            time.sleep(0.25)

            print(f"\nAuditing {len(plots) - 1} plot star systems live in WASM...", flush=True)
            for idx, name in plots:
                if idx == 1:
                    continue
                try:
                    page.evaluate(f"() => window.__uqmTest.enterPlotStar({idx})")
                    # Wait cleanly until Starcon2Main finishes entering the exact target plotIdx IP flight!
                    st = {}
                    deadline = time.time() + 6.0
                    while time.time() < deadline:
                        time.sleep(0.10)
                        st = page.evaluate("() => window.__uqmTest.getState()")
                        if st.get("activeInterlude", 0) > 0:
                            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 160)")
                            continue
                        if (st.get("loadedPlotIdx") == idx and st.get("inIpFlight")
                                and not st.get("inHyperspace") and not st.get("inOrbit")
                                and not st.get("inComm") and not st.get("inEncounter")
                                and st.get("planetCount", 0) > 0):
                            break

                    rec = {
                        "plotIdx": idx,
                        "plotName": name,
                        "starName": st.get("starName", ""),
                        "coords": [st.get("starX", 0), st.get("starY", 0)],
                        "planetCount": st.get("planetCount", 0),
                        "plotPlanet": st.get("plotPlanet", 0),
                        "plotMoon": st.get("plotMoon", 0),
                        "shieldedCount": st.get("shieldedCount", 0),
                        "probes": [],
                        "defects": [],
                    }
                    if rec["shieldedCount"] > 0:
                        rec["defects"].append(f"RED_SLAVE_SHIELD(count={rec['shieldedCount']})")

                    if rec["planetCount"] > 0:
                        p_out = probe_orbit(page, idx, rec["plotPlanet"], -1)
                        rec["probes"].append(p_out)
                        rec["defects"].extend(p_out["defects"])
                        if name in MOON_PLOT_NAMES and rec["plotMoon"] >= 0:
                            st_now = page.evaluate("() => window.__uqmTest.getState()")
                            if not st_now.get("inIpFlight") or st_now.get("inOrbit") or st_now.get("inComm") or st_now.get("inEncounter"):
                                page.evaluate(f"() => window.__uqmTest.enterPlotStar({idx})")
                                for _ in range(30):
                                    time.sleep(0.12)
                                    st_now = page.evaluate("() => window.__uqmTest.getState()")
                                    if st_now.get("loadedPlotIdx") == idx and st_now.get("inIpFlight"):
                                        break
                            m_out = probe_orbit(page, idx, rec["plotPlanet"], rec["plotMoon"])
                            rec["probes"].append(m_out)
                            rec["defects"].extend(m_out["defects"])

                    records.append(rec)
                    status = "DEFECT" if rec["defects"] else "OK"
                    summary_bits = []
                    for pr in rec["probes"]:
                        pt = f"[{pr['planetType']}]" if pr.get("planetType") else ""
                        if pr["inComm"]:
                            summary_bits.append(f"{pr['target']}{pt}:COMM(race={pr['commRace']},voice={Path(pr['voice']).name if pr['voice'] else 'NONE'})")
                        elif pr["report"]:
                            summary_bits.append(f"{pr['target']}{pt}:REPORT({len(pr['report'])}c)")
                        elif pt:
                            summary_bits.append(f"{pr['target']}{pt}:orbit")
                    print(f"  [{status:6s}] #{idx:2d} {name:26s} | {rec['starName']:22s} | sh={rec['shieldedCount']} | {', '.join(summary_bits) or 'normal-orbit'}", flush=True)
                    if rec["defects"]:
                        for d in rec["defects"]:
                            print(f"           -> {d}", flush=True)
                            defects_all.append((idx, name, rec["starName"], d))
                    out_json.write_text(json.dumps({"records": records, "defects": defects_all}, indent=2))
                except Exception as exc:
                    print(f"  [ERROR ] #{idx:2d} {name}: {exc}", flush=True)
                    defects_all.append((idx, name, "", f"EXCEPTION: {exc}"))
                    # Try to recover via enterPlotStar on next iteration instead of aborting!
                    continue

            if page_errors:
                for e in page_errors:
                    defects_all.append((-1, "PAGE_ERROR", "", e))
        finally:
            context.close()
            browser.close()

    out_json.write_text(json.dumps({"records": records, "defects": defects_all}, indent=2))
    print(f"\n================ 70-SYSTEM GALAXY AUDIT SUMMARY ================")
    print(f"  Systems audited: {len(records)}")
    print(f"  Total defects:   {len(defects_all)}")
    print(f"  Full JSON:       {out_json}")
    print(f"================================================================")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="")
    parser.add_argument("--port", type=int, default=8092)
    parser.add_argument("--out", default="/tmp/uqm-galaxy-audit.json")
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()

    proc = None
    try:
        if args.url:
            base_url = args.url.rstrip("/")
        else:
            env = os.environ.copy()
            env["PORT"] = str(args.port)
            proc = subprocess.Popen(["node", "server.mjs"], cwd=str(REPO), env=env,
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            wait_server(args.port)
            base_url = f"http://127.0.0.1:{args.port}"
        run_audit(base_url, Path(args.out), limit_plots=args.limit or None)
    finally:
        if proc:
            proc.terminate()
            try:
                proc.wait(timeout=3)
            except Exception:
                proc.kill()


if __name__ == "__main__":
    main()
