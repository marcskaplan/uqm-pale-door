#!/usr/bin/env python3
"""Record a Comprehensive 5-Episode Full-Story Real-Time MegaMod HD (1280x960 @ 30fps)
Playthrough Series of UQM: Beyond the Pale Door v0.27.2 with 48 kHz stereo music,
SFX, and full uninterrupted 19-Race Neural AI Voices!

Zero-Stutter Pipeline (Strictly 1 Browser at a Time):
  - Dedicated Xvfb :97 (1400x1200x24) + headed Chromium with #canvas pinned to 1280x960
  - Video: ffmpeg -f x11grab -draw_mouse 0 -framerate 30 -video_size 1280x960 -c:v libx264 -preset ultrafast -crf 18
  - Audio: Lightweight WebAudio MediaRecorder (audio/webm;codecs=opus, <1% CPU) downloaded on stop
  - Sync & QA: Monotonic lead trim, +9dB limited normalization, ffprobe smoothness + loudness audit,
    and 3 QA keyframe PNGs extracted per scene (20%, 50%, 85%) for visual inspection.

Usage:
  python3 scripts/record-full-series.py --episode 1        # Record & stitch Episode 1
  python3 scripts/record-full-series.py --scene ep1_s1_intro --force
  python3 scripts/record-full-series.py --stitch-ep 1
  python3 scripts/record-full-series.py --stitch-movie
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

REPO = Path(__file__).resolve().parent.parent
WORK_DIR = Path("/tmp/pd_series_v033")
SCENES_DIR = WORK_DIR / "scenes"
QA_DIR = WORK_DIR / "qa"
SLATES_DIR = WORK_DIR / "slates"
DISPLAY = ":97"
DEFAULT_PORT = 8097
DATE_STAMP = "2026-12-28"

# Persistent flag bit constants (from engine/src/uqm/globdata.h)
PD5_CLUE_RELAY_LOG = 1 << 2
PD5_KRAG_BLACKMAIL = 1 << 3
PD5_JAMMER_BROKEN = 1 << 4
PD5_BEACON_1_TUNED = 1 << 12
PD5_BEACON_2_TUNED = 1 << 13
PD5_INTERLUDE_4 = 1 << 24
PD5_INTERLUDE_5 = 1 << 25
PD5_JAMMER_DECODED = 1 << 30

PD8_LALEEL_RELIC_SHOWN = 1 << 1
PD8_DETECTIVE_SYNTHESIS = 1 << 19
PD11_CLUE_1 = 1 << 20  # PD11_MIRROR_CLUE_CLENCH
PD11_CLUE_2 = 1 << 21  # PD11_MIRROR_CLUE_KRAG
PD11_CLUE_3 = 1 << 22  # PD11_MIRROR_CLUE_VESHARI
PD11_CLUE_4 = 1 << 23  # PD11_MIRROR_CLUE_LANDER
PD11_MIRROR_ALLIED = 1 << 24
PD11_TAALO_MET = 1 << 25
PD11_TAALO_URQUAN_HEALED = 1 << 26
PD11_PRECURSOR_MET = 1 << 27
PD11_CLUE_5 = 1 << 29  # PD11_MIRROR_CLUE_KRELL

ALL_5_CLUES = PD11_CLUE_1 | PD11_CLUE_2 | PD11_CLUE_3 | PD11_CLUE_4 | PD11_CLUE_5
FULL_ACCORD_PD8 = (
    PD8_LALEEL_RELIC_SHOWN
    | PD8_DETECTIVE_SYNTHESIS
    | ALL_5_CLUES
    | PD11_MIRROR_ALLIED
    | PD11_TAALO_MET
    | PD11_TAALO_URQUAN_HEALED
    | PD11_PRECURSOR_MET
)

AUDIO_ONLY_JS = """
(() => {
  const NativeAC = window.AudioContext || window.webkitAudioContext;
  if (!NativeAC) return;
  const origConnect = AudioNode.prototype.connect;
  window.__avTap = { ctx: null, dest: null, recorder: null, blobs: [] };

  function ensureTap(ctx) {
    if (!ctx) return null;
    if (!ctx.__avTapDest) {
      try {
        ctx.__avTapDest = ctx.createMediaStreamDestination();
        window.__avTap.ctx = ctx;
        window.__avTap.dest = ctx.__avTapDest;
      } catch (e) {}
    }
    return ctx.__avTapDest;
  }

  AudioNode.prototype.connect = function(target, ...rest) {
    const res = origConnect.call(this, target, ...rest);
    try {
      if (this.context && target === this.context.destination) {
        const dest = ensureTap(this.context);
        if (dest && this !== dest) origConnect.call(this, dest);
      }
    } catch (e) {}
    return res;
  };

  window.__pinFullscreenCanvas = () => {
    const c = document.getElementById('canvas');
    if (!c) return null;
    c.style.setProperty('position', 'fixed', 'important');
    c.style.setProperty('top', '0px', 'important');
    c.style.setProperty('left', '0px', 'important');
    c.style.setProperty('width', '1280px', 'important');
    c.style.setProperty('height', '960px', 'important');
    c.style.setProperty('max-width', 'none', 'important');
    c.style.setProperty('max-height', 'none', 'important');
    c.style.setProperty('min-width', '1280px', 'important');
    c.style.setProperty('min-height', '960px', 'important');
    c.style.setProperty('margin', '0px', 'important');
    c.style.setProperty('padding', '0px', 'important');
    c.style.setProperty('border', 'none', 'important');
    c.style.setProperty('z-index', '999999', 'important');
    c.style.setProperty('background', '#000', 'important');
    c.style.setProperty('object-fit', 'fill', 'important');
    document.documentElement.style.overflow = 'hidden';
    document.body.style.overflow = 'hidden';
    const r = c.getBoundingClientRect();
    return {
      rect: { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height) },
      inner: { w: window.innerWidth, h: window.innerHeight },
      outer: { w: window.outerWidth, h: window.outerHeight },
      screen: { x: window.screenX, y: window.screenY },
    };
  };

  window.__startAudioRec = async () => {
    if (window.__avTap?.ctx && window.__avTap.ctx.state === 'suspended') {
      try { await window.__avTap.ctx.resume(); } catch (e) {}
    }
    if (!window.__avTap.dest) return { ok: false };
    const mime = MediaRecorder.isTypeSupported('audio/webm;codecs=opus')
      ? 'audio/webm;codecs=opus' : 'audio/webm';
    window.__avTap.blobs = [];
    const rec = new MediaRecorder(window.__avTap.dest.stream, { mimeType: mime, audioBitsPerSecond: 160000 });
    rec.ondataavailable = (ev) => {
      if (ev.data && ev.data.size > 0) window.__avTap.blobs.push(ev.data);
    };
    window.__avTap.recorder = rec;
    window.__avTap.stopPromise = new Promise(res => { rec.onstop = () => res(window.__avTap.blobs.length); });
    rec.start(1000);
    return { ok: true, mime, ctxState: window.__avTap?.ctx?.state };
  };

  window.__stopAudioAndDownload = async (filename) => {
    const rec = window.__avTap.recorder;
    if (rec && rec.state !== 'inactive') {
      rec.stop();
      await window.__avTap.stopPromise;
    }
    const blob = new Blob(window.__avTap.blobs, { type: rec ? rec.mimeType : 'audio/webm' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    setTimeout(() => { a.remove(); URL.revokeObjectURL(url); }, 3000);
    return { bytes: blob.size, chunks: window.__avTap.blobs.length };
  };
})();
"""


def log(msg: str):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def server_alive(port: int) -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/addons.json", timeout=1) as r:
            return r.status == 200
    except Exception:
        return False


def get_st(page) -> dict:
    return page.evaluate("() => window.__uqmTest.getState()")


def wait_for(page, expr: str, timeout_ms: int = 15000) -> dict:
    return page.evaluate(f"() => window.__uqmTest.waitFor({expr}, {timeout_ms})")


def pulse(page, key: str, count: int = 1, delay_ms: int = 200):
    page.evaluate(f"() => window.__uqmTest.pulseMenu('{key}', {count}, {delay_ms})")


def wait_comm_full(page, read_pause_s: float = 2.2, max_s: float = 125.0, prev_resps=None) -> dict:
    """Wait naturally for the alien's full Neural AI voice track to finish without cutting it off!
    Auto-hails encounter screens after a brief beat, returns immediately if a choice cleanly ends
    comm (e.g. transitioning into Lantern Waystation or IP), and holds `read_pause_s` once player
    response choices appear so viewers can read them."""
    t0 = time.time()
    hailed = False
    saw_comm = False
    saw_zero_resps = False
    ended_at = None
    while time.time() - t0 < max_s:
        st = get_st(page)
        if st.get("inEncounter") and not hailed:
            hailed = True
            time.sleep(1.8)
            pulse(page, "SELECT", 1, 200)
            time.sleep(0.5)
            continue
        if st.get("inBlueprintViewer"):
            return st
        if st.get("inComm"):
            saw_comm = True
            ended_at = None
            resps = st.get("responses") or []
            if len(resps) == 0:
                saw_zero_resps = True
            else:
                if prev_resps is None or resps != prev_resps or saw_zero_resps:
                    time.sleep(read_pause_s)
                    return st
        else:
            # If we already saw comm (or were called after picking a response that closed comm),
            # return cleanly once comm stays closed for 1.5s!
            if saw_comm or prev_resps is not None or (st.get("inStarbase") and time.time() - t0 > 2.0):
                if ended_at is None:
                    ended_at = time.time()
                elif time.time() - ended_at >= 1.5:
                    return st
        time.sleep(0.35)
    # Emergency safety skip only if a voice track hung past max_s
    log(f"  [WARN] wait_comm_full hit {max_s}s safety cap — advancing once")
    pulse(page, "CANCEL", 1, 220)
    time.sleep(1.0)
    return get_st(page)


def choose_full(page, match, read_pause_s: float = 2.2, max_s: float = 125.0) -> dict:
    """Choose a dialogue response and let the full spoken alien reply finish naturally."""
    prev_r = get_st(page).get("responses") or []
    if isinstance(match, int):
        label = prev_r[match] if 0 <= match < len(prev_r) else str(match)
        log(f"    -> Picking [{match}]: {label[:80]}")
        page.evaluate(f"() => window.__uqmTest.chooseResponse({match})")
    else:
        log(f"    -> Picking '{match}'")
        page.evaluate("(m) => window.__uqmTest.chooseResponse(m)", match)
    time.sleep(0.9)
    return wait_comm_full(page, read_pause_s=read_pause_s, max_s=max_s, prev_resps=prev_r)


def pick_matching(page, keywords: list[str], fallback_idx: int | None = 0, read_pause_s: float = 2.2) -> tuple[bool, dict]:
    st = get_st(page)
    resps = st.get("responses") or []
    if not st.get("inComm") or not resps:
        return False, st
    for kw in keywords:
        hit = next((r for r in resps if kw.lower() in r.lower()), None)
        if hit:
            return True, choose_full(page, hit, read_pause_s=read_pause_s)
    if fallback_idx is not None and 0 <= fallback_idx < len(resps):
        return True, choose_full(page, fallback_idx, read_pause_s=read_pause_s)
    return False, st


def exit_comm_naturally(page, max_s: float = 35.0):
    """Pick the natural goodbye option if still in a menu, then let the farewell voice finish."""
    for _ in range(6):
        st = get_st(page)
        if not st.get("inComm"):
            return st
        resps = st.get("responses") or []
        if resps:
            hostile_words = (
                "barter", "power up weapons", "through your hull", "attack", "fight",
                "destroy", "battle", "hostile", "open fire", "shoot",
                "eat plasma", "clear our bow", "heretic",
            )
            safe_idxs = [
                i for i, r in enumerate(resps)
                if not any(b in r.lower() for b in hostile_words)
            ]
            bye = next(
                (
                    i for i in safe_idxs
                    if any(
                        k in resps[i].lower()
                        for k in (
                            "clearing orbit",
                            "clearing your claim",
                            "resuming transit",
                            "closing private bridge",
                            "return to other",
                            "return to our parley",
                            "return to the tribunal",
                            "enough talk",
                            "let us discuss",
                            "enough rumors",
                            "fair skies",
                            "farewell",
                            "goodbye",
                            "bye",
                            "wrapping up",
                            "must go",
                            "depart",
                            "leave",
                            "later",
                            "clear skies",
                            "sign off",
                            "that's all",
                            "nothing else",
                            "in peace",
                            "we will go",
                            "let you go",
                            "be on our way",
                            "move on",
                        )
                    )
                ),
                None,
            )
            if bye is None:
                bye = safe_idxs[-1] if safe_idxs else len(resps) - 1
            log(f"    -> Exiting comm via [{bye}]: {resps[bye][:70]}")
            page.evaluate(f"() => window.__uqmTest.chooseResponse({bye})")
            time.sleep(0.9)
        else:
            break

    # Wait naturally for farewell voice clip to complete!
    t0 = time.time()
    while time.time() - t0 < max_s:
        st = get_st(page)
        if not st.get("inComm"):
            time.sleep(0.6)
            return st
        if st.get("responses"):
            # Nested submenu still open; pick last option
            page.evaluate(f"() => window.__uqmTest.chooseResponse({len(st['responses']) - 1})")
            time.sleep(0.8)
        time.sleep(0.35)
    pulse(page, "CANCEL", 1, 220)
    time.sleep(0.8)
    return get_st(page)


def exit_orbit_to_ip(page, timeout_s: float = 12.0):
    """Reliably exit Scan/Orbit menu back into Interplanetary flight (UP -> SELECT on OrbitMenu)."""
    t0 = time.time()
    while time.time() - t0 < timeout_s:
        st = get_st(page)
        if st.get("inIpFlight") and not st.get("inOrbit") and not st.get("inLander"):
            return st
        if st.get("inComm"):
            exit_comm_naturally(page, max_s=12.0)
            continue
        if st.get("inLander"):
            page.evaluate("() => window.__uqmTest.landerTakeoff()")
            time.sleep(1.5)
            continue
        if st.get("inOrbit"):
            pulse(page, "CANCEL", 1, 180)
            time.sleep(0.25)
            pulse(page, "UP", 1, 160)
            pulse(page, "SELECT", 1, 220)
            time.sleep(0.5)
            continue
        pulse(page, "CANCEL", 1, 180)
        time.sleep(0.35)
    return get_st(page)


def watch_interlude_full(page, num: int, max_s: float = 55.0):
    """Trigger Interlude 1..5 and let the ENTIRE slide sequence & music play naturally to completion!"""
    log(f"  Playing Interlude {num} in full...")
    page.evaluate(f"() => {{ window.__uqmTest.playInterlude({num}).catch(() => {{}}); }}")
    # Wait for interlude to actually start
    t_start = time.time()
    while time.time() - t_start < 6.0:
        if get_st(page).get("activeInterlude", 0) > 0:
            break
        time.sleep(0.2)
    # Now let it run naturally until activeInterlude returns to 0!
    t0 = time.time()
    while time.time() - t0 < max_s:
        if get_st(page).get("activeInterlude", 0) == 0:
            log(f"  Interlude {num} finished naturally in {time.time() - t0:.1f}s")
            time.sleep(0.8)
            return
        time.sleep(0.4)
    log(f"  Interlude {num} reached {max_s}s cap — closing cleanly")
    for _ in range(5):
        if get_st(page).get("activeInterlude", 0) == 0:
            break
        page.keyboard.press("Escape")
        time.sleep(0.45)
    time.sleep(0.6)


def warp_plot(page, plot_idx: int, watch_auto_interlude: bool = True, max_interlude_s: float = 50.0) -> dict:
    """Enter a plot star cleanly; if an automatic story Interlude triggers, let it play in full!"""
    page.evaluate(f"() => {{ window.__uqmTest.enterPlotStar({plot_idx}).catch(() => {{}}); }}")
    t0 = time.time()
    seen_ai = set()
    while time.time() - t0 < 80.0:
        st = get_st(page)
        ai = st.get("activeInterlude", 0)
        if ai > 0:
            if ai not in seen_ai:
                seen_ai.add(ai)
                if watch_auto_interlude:
                    log(f"  Auto-triggered Interlude {ai} — watching in full...")
                    t_ai = time.time()
                    while time.time() - t_ai < max_interlude_s:
                        if get_st(page).get("activeInterlude", 0) == 0:
                            log(f"  Auto-Interlude {ai} completed naturally in {time.time() - t_ai:.1f}s")
                            break
                        time.sleep(0.4)
                else:
                    page.keyboard.press("Escape")
                    time.sleep(0.5)
            else:
                page.keyboard.press("Escape")
                time.sleep(0.5)
            continue
        if st.get("loadedPlotIdx") == plot_idx and st.get("inIpFlight"):
            time.sleep(1.5)
            return st
        time.sleep(0.3)
    return get_st(page)


def land_and_collect_site(page, planet_idx: int, moon_idx: int = -1, scan_type: int = 1, read_s: float = 9.0):
    """Orbit a world, run orbital scan, dispatch lander, collect energy/bio blip, hold report to read, takeoff."""
    page.evaluate(f"() => window.__uqmTest.orbitWorld({planet_idx}, {moon_idx})")
    wait_for(page, "s => s.inOrbit === true", 15000)
    time.sleep(1.4)
    # Orbit menu: SCAN -> AUTO_SCAN -> wait for scan animation -> DISPATCH LANDER
    pulse(page, "SELECT", 1, 240)
    time.sleep(1.0)
    pulse(page, "SELECT", 1, 240)
    time.sleep(3.8)
    for _ in range(8):
        if get_st(page).get("inLander"):
            break
        pulse(page, "SELECT", 1, 240)
        time.sleep(0.5)
    wait_for(page, "s => s.inLander === true", 20000)
    time.sleep(1.2)
    # Warp lander straight onto the target blip (1 = Energy, 2 = Bio)
    page.evaluate(f"() => window.__uqmTest.landerCollect({scan_type})")
    # Wait for report text or comm to trigger
    t0 = time.time()
    while time.time() - t0 < 15.0:
        st = get_st(page)
        if st.get("inComm") or (st.get("lastReportText") and len(st["lastReportText"]) > 20):
            break
        time.sleep(0.25)
    st = get_st(page)
    if st.get("inComm"):
        return st
    log(f"    Holding planetary report for {read_s}s so viewer can read it...")
    time.sleep(read_s)
    # Advance/dismiss report pages cleanly
    for _ in range(6):
        pulse(page, "SELECT", 1, 220)
        time.sleep(0.5)
    if get_st(page).get("inLander"):
        page.evaluate("() => window.__uqmTest.landerTakeoff()")
        wait_for(page, "s => !s.inLander", 15000)
    time.sleep(0.8)
    exit_orbit_to_ip(page)
    return get_st(page)


def ask_gossip_topics(page, count: int = 2):
    """Open the faction's v0.27.2 Gossip menu (hearing their unique per-faction voiced opener),
    ask `count` topics letting each full Neural AI voice finish, then return to main comm menu."""
    st = get_st(page)
    resps = st.get("responses") or []
    gossip_opt = next((r for r in resps if "other powers" in r.lower()), None)
    if not gossip_opt:
        return st
    st = choose_full(page, gossip_opt, read_pause_s=2.0)
    asked = 0
    for idx in range(4):
        if asked >= count:
            break
        resps = st.get("responses") or []
        # Skip the final "Let us return to other matters." button
        topic_opts = [r for r in resps if "return to other" not in r.lower()]
        if idx >= len(topic_opts):
            break
        st = choose_full(page, topic_opts[idx], read_pause_s=2.0)
        asked += 1
    # Return to main faction menu
    _, st = pick_matching(page, ["return to other"], fallback_idx=None, read_pause_s=1.8)
    return st


def boot_engine(page, port: int, chapter: int = 1, skip_intro: bool = True, enter_ip: bool = True):
    page.goto(f"http://127.0.0.1:{port}/?hd=1&autotest=1", wait_until="domcontentloaded", timeout=60000)
    page.evaluate("""async () => {
        if ('serviceWorker' in navigator) {
            const regs = await navigator.serviceWorker.getRegistrations();
            for (const r of regs) await r.unregister();
        }
    }""")
    page.wait_for_selector("#btn-launch-main", timeout=20000)
    page.wait_for_function("() => document.getElementById('status-chip')?.dataset.state === 'ready'", timeout=20000)
    page.evaluate(f"""() => {{
        const hd = document.getElementById('opt-hd-mode-hero');
        if (hd && !hd.checked) hd.click();
        const v = document.getElementById('opt-ai-voices');
        if (v && !v.checked) v.click();
        const s = document.getElementById('opt-skipintro');
        const wantSkip = {'true' if skip_intro else 'false'};
        if (s && s.checked !== wantSkip) s.click();
    }}""")
    page.locator(f".chapter-pill[data-chapter='{chapter}']").first.click()
    page.locator("#btn-launch-main").click()
    page.wait_for_function("() => window.__uqmTest && window.__uqmTest.getState().enabled === true", timeout=90000)
    time.sleep(0.4)
    layout = page.evaluate("() => window.__pinFullscreenCanvas()")
    log(f"  Fullscreen HD canvas pinned: {layout}")
    page.mouse.click(640, 480)
    time.sleep(0.25)

    if skip_intro:
        time.sleep(1.0)
        for _ in range(14):
            st = get_st(page)
            if st.get("starName") or st.get("inHyperspace") or st.get("inUnderSpace"):
                break
            try:
                pulse(page, "SELECT", 1, 240)
            except Exception:
                page.keyboard.press("Enter")
            time.sleep(0.35)
        wait_for(page, "s => !!s.starName || s.inHyperspace || s.inUnderSpace", 25000)
        time.sleep(0.4)
        page.mouse.click(640, 480)
        for _ in range(8):
            if get_st(page).get("lastStatusMessage") != "Enter a name":
                break
            page.keyboard.press("Escape")
            time.sleep(0.35)
        time.sleep(0.9)
        if enter_ip:
            st_cur = get_st(page)
            if not st_cur.get("inHyperspace") and not st_cur.get("inUnderSpace"):
                # Always exit initial SolarSysMenu (STARMAP/MANIFEST/GAME/NAVIGATE) -> NAVIGATE (DOWN x3 + SELECT)
                # Note: pSolarSysState->InIpFlight is already true during SolarSysMenu, so always pulse DOWN x3 + SELECT!
                pulse(page, "DOWN", 3, 220)
                time.sleep(0.15)
                pulse(page, "SELECT", 1, 260)
                time.sleep(0.9)
    return layout


class SmoothRecorder:
    """Dedicated Xvfb :97 + ffmpeg x11grab 30fps + audio-only Opus WebAudio tap + synced mux."""

    def __init__(self, scene_id: str):
        SCENES_DIR.mkdir(parents=True, exist_ok=True)
        QA_DIR.mkdir(parents=True, exist_ok=True)
        self.scene_id = scene_id
        self.raw_vid = SCENES_DIR / f"{scene_id}_raw.mp4"
        self.raw_aud = SCENES_DIR / f"{scene_id}_aud.webm"
        self.mux_mp4 = SCENES_DIR / f"{scene_id}.mp4"
        self.ff = None
        self.t_aud = 0.0
        self.t_vid = 0.0

    def start(self, page, layout):
        for p in (self.raw_vid, self.raw_aud, self.mux_mp4):
            if p.exists():
                p.unlink()
        self.t_aud = time.monotonic()
        aud_info = page.evaluate("() => window.__startAudioRec()")
        self.t_vid = time.monotonic()
        ox = 0
        oy = 0
        if layout and layout.get("outer", {}).get("h", 960) > layout.get("inner", {}).get("h", 960):
            oy = max(0, int(layout["outer"]["h"] - layout["inner"]["h"]))
        self.ff = subprocess.Popen(
            [
                "ffmpeg", "-y", "-f", "x11grab", "-draw_mouse", "0",
                "-framerate", "30", "-video_size", "1280x960",
                "-i", f"{DISPLAY}.0+{ox},{oy}",
                "-c:v", "libx264", "-preset", "ultrafast", "-crf", "18",
                "-pix_fmt", "yuv420p", str(self.raw_vid),
            ],
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        log(f"  [REC START] {self.scene_id}: 1280x960@30fps +{ox},{oy} audio={aud_info}")

    def stop_and_mux(self, page) -> dict:
        if self.ff and self.ff.poll() is None:
            try:
                self.ff.stdin.write(b"q")
                self.ff.stdin.flush()
            except Exception:
                pass
            self.ff.wait(timeout=20)
        self.ff = None

        if not self.raw_vid.exists() or self.raw_vid.stat().st_size < 1000:
            log(f"  [REC SKIP] {self.scene_id}: recording never started")
            return {}

        has_audio = False
        try:
            with page.expect_download(timeout=45000) as dl_info:
                dl_meta = page.evaluate("(fn) => window.__stopAudioAndDownload(fn)", self.raw_aud.name)
            dl_info.value.save_as(str(self.raw_aud))
            has_audio = self.raw_aud.exists() and self.raw_aud.stat().st_size > 1000
            log(f"  [REC STOP] {self.scene_id}: audio={dl_meta}")
        except Exception as e:
            log(f"  [WARN] Audio download failed for {self.scene_id}: {e}")

        lead = max(0.0, self.t_vid - self.t_aud)
        if has_audio:
            af = f"atrim=start={lead:.3f},asetpts=PTS-STARTPTS,volume=+9dB,alimiter=limit=0.95"
            subprocess.run(
                [
                    "ffmpeg", "-y", "-i", str(self.raw_vid), "-i", str(self.raw_aud),
                    "-map", "0:v:0", "-map", "1:a:0",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-r", "30", "-pix_fmt", "yuv420p",
                    "-af", af, "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                    "-shortest", str(self.mux_mp4),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        else:
            subprocess.run(
                [
                    "ffmpeg", "-y", "-i", str(self.raw_vid),
                    "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
                    "-map", "0:v:0", "-map", "1:a:0",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-r", "30", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                    "-shortest", str(self.mux_mp4),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )

        # Clean up large raw intermediates once mux succeeded
        for tmp in (self.raw_vid, self.raw_aud):
            if tmp.exists():
                tmp.unlink()

        stats = audit_clip(self.mux_mp4)
        extract_qa_keyframes(self.mux_mp4, self.scene_id, stats["dur_s"])
        log(f"  [AUDIT] {self.scene_id}: {json.dumps(stats)}")
        return stats


def audit_clip(mp4: Path) -> dict:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "packet=pts_time", "-of", "csv=p=0", str(mp4),
        ],
        text=True,
    ).strip().splitlines()
    ts = sorted(float(x) for x in out if x.strip())
    dts = [ts[i] - ts[i - 1] for i in range(1, len(ts)) if ts[i] > ts[i - 1]]
    dur = ts[-1] - ts[0] if len(ts) > 1 else 0.0
    vol_s = subprocess.run(
        ["ffmpeg", "-i", str(mp4), "-af", "volumedetect", "-f", "null", "/dev/null"],
        capture_output=True,
        text=True,
    ).stderr
    mean_db = next((l.split("mean_volume:")[1].strip() for l in vol_s.splitlines() if "mean_volume:" in l), "n/a")
    return {
        "dur_s": round(dur, 2),
        "frames": len(ts),
        "fps": round(len(ts) / max(0.001, dur), 2),
        "max_gap_ms": round(1000 * max(dts), 1) if dts else 0,
        "gt50ms": sum(1 for d in dts if d > 0.050),
        "mean_vol": mean_db,
        "mb": round(mp4.stat().st_size / (1024 * 1024), 2),
    }


def extract_qa_keyframes(mp4: Path, scene_id: str, dur_s: float):
    """Extract 3 keyframes (20%, 50%, 85%) into a 3-up contact sheet for rapid visual QA."""
    QA_DIR.mkdir(parents=True, exist_ok=True)
    thumbs = []
    for idx, frac in enumerate((0.20, 0.50, 0.85)):
        t = max(0.5, min(dur_s - 0.5, dur_s * frac))
        out_p = QA_DIR / f"{scene_id}_k{idx}.png"
        subprocess.run(
            ["ffmpeg", "-y", "-ss", f"{t:.2f}", "-i", str(mp4), "-frames:v", "1", "-vf", "scale=426:320", str(out_p)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        if out_p.exists():
            thumbs.append((t, Image.open(out_p).convert("RGB")))
    if thumbs:
        sheet = Image.new("RGB", (426 * len(thumbs), 350), (10, 14, 24))
        d = ImageDraw.Draw(sheet)
        for i, (t, im) in enumerate(thumbs):
            sheet.paste(im, (i * 426, 30))
            d.text((i * 426 + 10, 8), f"{scene_id} @ {t:.1f}s / {dur_s:.1f}s", fill=(120, 230, 210))
        sheet.save(QA_DIR / f"{scene_id}_qa.png")
        for idx in range(3):
            p = QA_DIR / f"{scene_id}_k{idx}.png"
            if p.exists():
                p.unlink()


def run_scene(scene_id: str, fn, port: int) -> dict:
    subprocess.run(
        ["bash", "-c", "pkill -9 -f '[p]laywright_chromiumdev_profile|[X]vfb :97|[f]fmpeg.*x11grab' 2>/dev/null || true"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    time.sleep(0.3)
    lock = Path(f"/tmp/.X{DISPLAY.lstrip(':')}-lock")
    if lock.exists():
        lock.unlink(missing_ok=True)

    xvfb = subprocess.Popen(
        ["Xvfb", DISPLAY, "-screen", "0", "1400x1200x24", "-ac", "+extension", "GLX", "+render", "-noreset"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    time.sleep(0.8)
    os.environ["DISPLAY"] = DISPLAY

    srv = None
    if not server_alive(port):
        srv = subprocess.Popen(
            ["node", "server.mjs"],
            cwd=str(REPO),
            env={**os.environ, "PORT": str(port)},
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        for _ in range(50):
            if server_alive(port):
                break
            time.sleep(0.2)

    rec = SmoothRecorder(scene_id)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=False,
                args=[
                    "--window-position=0,0",
                    "--window-size=1320,1100",
                    "--autoplay-policy=no-user-gesture-required",
                    "--use-gl=angle",
                    "--use-angle=swiftshader",
                    "--enable-unsafe-swiftshader",
                    "--disable-infobars",
                    "--no-first-run",
                ],
            )
            ctx = browser.new_context(viewport={"width": 1280, "height": 960}, accept_downloads=True)
            page = ctx.new_page()
            page.add_init_script(AUDIO_ONLY_JS)
            try:
                fn(page, port, rec)
            finally:
                stats = rec.stop_and_mux(page)
            browser.close()
            return stats
    finally:
        if srv:
            srv.terminate()
        xvfb.terminate()
        try:
            xvfb.wait(timeout=5)
        except Exception:
            xvfb.kill()


# =============================================================================
# EPISODE 1 — THROUGH THE PALE DOOR (Intro, Lantern/Laleel, Clench, Trader Krell)
# =============================================================================

def ep1_s1_intro(page, port, rec):
    """Main Menu -> New Game -> Full 76s Opening Intro Cutscene -> Arrival at Lantern (CLK ??.????)."""
    log("=== EP1 S1: Full Opening Intro Cutscene ===")
    layout = boot_engine(page, port, chapter=1, skip_intro=False, enter_ip=False)
    time.sleep(3.5)
    page.keyboard.press("Space")
    time.sleep(3.8)
    rec.start(page, layout)
    time.sleep(1.8)
    pulse(page, "SELECT", 1, 240)
    time.sleep(1.2)
    pulse(page, "SELECT", 1, 240)
    t0 = time.time()
    while time.time() - t0 < 84.0:
        st = get_st(page)
        if st.get("starName") and st.get("lastStatusMessage") == "Enter a name":
            log(f"  Intro finished naturally at {time.time() - t0:.1f}s -> Lantern!")
            time.sleep(2.5)
            break
        time.sleep(0.5)


def ep1_s2_lantern(page, port, rec):
    """Day-1 StarMap, LRS, Blank 5-Page Journal (incl. 5:TRADE), Sapphire Lantern Prime, Cryptic Laleel (AY 51725), Cracked Bays & Laleel Trade Lead."""
    log("=== EP1 S2: StarMap, Blank 5-Page Journal, Sapphire Lantern Prime, Laleel & Cracked Bays ===")
    layout = boot_engine(page, port, chapter=1, skip_intro=True, enter_ip=False)
    rec.start(page, layout)
    time.sleep(1.4)

    # Open Day-1 StarMap -> show clean names + F:LOG/TRD, zoom, LRS, and Blank 5-Page Journal (4:ARCHIVES & 5:TRADE)
    pulse(page, "SELECT", 1, 240)
    time.sleep(2.6)
    page.keyboard.press("=")
    time.sleep(1.6)
    page.keyboard.press("0")
    time.sleep(1.3)
    page.keyboard.press("l")
    time.sleep(2.8)
    page.keyboard.press("ArrowRight")
    time.sleep(1.8)
    page.keyboard.press("Escape")
    time.sleep(0.9)
    page.keyboard.press("f")
    time.sleep(2.2)
    page.evaluate("() => window.__uqmTest.starmapAction(9, 3)")  # Blank Page 4 (4:ARCHIVES)
    time.sleep(2.0)
    page.evaluate("() => window.__uqmTest.starmapAction(9, 4)")  # Blank Page 5 (5:TRADE — spoiler-free on Day 1!)
    time.sleep(2.6)
    page.keyboard.press("Escape")
    time.sleep(0.7)
    page.keyboard.press("Escape")
    time.sleep(1.0)

    # Briefly orbit Lantern Prime (Sapphire World matching outer-system globe 1:1 — zero Earth!)
    page.evaluate("() => window.__uqmTest.orbitWorld(2, -1)")
    wait_for(page, "s => s.inOrbit === true", 12000)
    time.sleep(3.0)
    exit_orbit_to_ip(page)
    time.sleep(0.8)

    # Dock at The Lantern -> Caretaker Laleel's cryptic *...* opening briefing (AY 51725 + cracked bays mention!)
    page.evaluate("() => window.__uqmTest.dockStarbase()")
    st = wait_comm_full(page, read_pause_s=2.4)
    for _ in range(4):
        if not st.get("inComm") or not st.get("responses"):
            break
        resps = st["responses"]
        pick = next(
            (i for i, r in enumerate(resps) if not any(k in r.lower() for k in ("goodbye", "farewell", "leave", "depart", "later"))),
            None,
        )
        if pick is None:
            break
        st = choose_full(page, pick, read_pause_s=2.2)
    exit_comm_naturally(page, max_s=60.0)
    wait_for(page, "s => s.inStarbase === true && !s.inComm", 25000)
    time.sleep(1.4)

    # Peek at Outfit Flagship (DOWN x1 + SELECT) to showcase cracked Precursor bays & ALIEN:0/11 F:5:TRADE!
    pulse(page, "DOWN", 1, 200)
    pulse(page, "SELECT", 1, 260)
    time.sleep(3.6)
    pulse(page, "CANCEL", 1, 240)
    time.sleep(0.8)
    pulse(page, "UP", 1, 200)
    time.sleep(0.5)

    # Inside Lantern Waystation menu -> TALK TO COMMANDER (Caretaker Laleel Hub + Barter Broker Lead + Gossip!)
    pulse(page, "SELECT", 1, 240)
    st = wait_comm_full(page, read_pause_s=2.2)
    pick_matching(page, ["refinery", "fuel", "lantern", "mineral", "what happened"], fallback_idx=0)
    ok_lb, _ = pick_matching(page, ["lattice filament", "ask who barters"], fallback_idx=None, read_pause_s=2.2)
    if ok_lb:
        pick_matching(page, ["ask who across the drift"], fallback_idx=0, read_pause_s=2.4)
        pick_matching(page, ["finished bartering"], fallback_idx=None, read_pause_s=1.6)
    ask_gossip_topics(page, count=2)
    exit_comm_naturally(page)
    time.sleep(2.0)


def ep1_s3_clench(page, port, rec):
    """Interlude I -> Quiet Rim (Lantern Planet VI) -> Scout Clench (Mirror Clue #1) + Per-Faction Gossip."""
    log("=== EP1 S3: Interlude I & Scout Clench at Quiet Rim ===")
    layout = boot_engine(page, port, chapter=1, skip_intro=True, enter_ip=True)
    rec.start(page, layout)
    time.sleep(1.0)

    watch_interlude_full(page, 1)

    log("  Landing on Quiet Rim (Lantern Planet VI) for Scout Clench...")
    land_and_collect_site(page, 5, -1, scan_type=1, read_s=2.0)
    st = wait_comm_full(page, read_pause_s=2.2)
    # Walk through Clench's stowaway story, Mirror Clue #1, and his Threat-Avoidance Gossip!
    pick_matching(page, ["mirror", "ship", "quiet rim", "doing"], fallback_idx=0)
    pick_matching(page, ["why did you", "quiet rim", "who are you", "doing"], fallback_idx=0)
    ask_gossip_topics(page, count=2)
    exit_comm_naturally(page)
    exit_orbit_to_ip(page)
    time.sleep(1.5)


def ep1_s4_krell(page, port, rec):
    """Alpha Braidstar -> Trader Krell (Directorate Intro, 360° Blueprints, 7-Hub Frontier Barter Charter, Commodity Sale & Rumor Market)."""
    log("=== EP1 S4: Trader Krell, 360° Blueprints, 7-Hub Barter Charter & Commodity Sale ===")
    layout = boot_engine(page, port, chapter=1, skip_intro=True, enter_ip=True)
    page.evaluate("() => window.__uqmTest.setResources(4000, 12000)")
    page.evaluate("() => window.__uqmTest.setCommodity(1, 1)")  # 1 Spore-Amber to sell to Krell
    page.evaluate("() => window.__uqmTest.setCommodity(0, 1)")  # 1 Void-Glass to sell to Krell
    rec.start(page, layout)
    time.sleep(0.8)

    warp_plot(page, 8, watch_auto_interlude=False)
    page.evaluate("() => { window.__uqmTest.orbitWorld(-99, 0).catch(() => {}); }")
    st = wait_comm_full(page, read_pause_s=2.2)
    # Advance through Krell's first-meet Directorate intro into his main trade menu!
    for _ in range(6):
        resps = st.get("responses") or []
        if any("rumor market" in r.lower() for r in resps):
            break
        hit = next(
            (r for r in resps if any(k in r.lower() for k in ("hail in peace", "more advanced", "let's trade", "bridge ledger", "open the trade", "do business"))),
            resps[0] if resps else 0,
        )
        st = choose_full(page, hit, read_pause_s=2.0)

    # 1. Open Krell's Visual Drift Barter Exchange -> 7-Hub Barter Charter, Sell Spore-Amber (+140 Cr) & Nested [L] Price Ledger!
    if any("sell drift commodities" in r.lower() for r in (get_st(page).get("responses") or [])):
        page.evaluate("() => window.__uqmTest.chooseResponse('Sell Drift Commodities')")
        wait_for(page, "s => s.inBarterScreen === true", 12000)
        time.sleep(2.4)
        pulse(page, "SELECT", 1, 240)  # Row 0: 7-Hub Barter Charter
        time.sleep(2.4)
        pulse(page, "DOWN", 2, 220)    # Row 2: SELL Spore-Amber (+140 Cr)
        time.sleep(1.8)
        pulse(page, "SELECT", 1, 240)
        time.sleep(2.2)
        page.keyboard.press("l")       # Open nested Drift Barter Price Ledger!
        wait_for(page, "s => s.inPriceLedger === true", 8000)
        time.sleep(2.4)
        pulse(page, "CANCEL", 1, 240)  # Back to Visual Barter Screen
        wait_for(page, "s => !s.inPriceLedger && s.inBarterScreen", 8000)
        time.sleep(0.8)
        pulse(page, "CANCEL", 1, 240)  # Return to Krell comm (voiced reaction!)
        wait_for(page, "s => !s.inBarterScreen && s.inComm", 10000)
        st = wait_comm_full(page, read_pause_s=2.0)

    # 2. Open 360° Ship Blueprint Viewer!
    ok, st = pick_matching(page, ["blueprint"], fallback_idx=None, read_pause_s=2.0)
    if ok:
        ok2, st2 = pick_matching(page, ["wraith", "prism", "preview", "inspect", "view"], fallback_idx=0, read_pause_s=1.8)
        if get_st(page).get("inBlueprintViewer"):
            time.sleep(6.0)
            page.keyboard.press("Escape")
            time.sleep(1.2)
            st = wait_comm_full(page, read_pause_s=1.8)
        if not any("rumor market" in r.lower() for r in (get_st(page).get("responses") or [])):
            pick_matching(page, ["return", "back", "done", "never mind"], fallback_idx=-1, read_pause_s=1.8)

    # 3. Open Krell's Visual Drift Rumor Market -> Purchase Whisper #01 (-50 Cr -> unsealed Whisper Dossier + voiced exit)!
    if any("rumor market" in r.lower() for r in (get_st(page).get("responses") or [])):
        page.evaluate("() => window.__uqmTest.chooseResponse('Drift Rumor Market')")
        wait_for(page, "s => s.inRumorMarket === true", 10000)
        time.sleep(2.4)
        pulse(page, "SELECT", 1, 240)  # Buy Whisper #01 (-50 Cr -> 90 Cr!)
        time.sleep(3.5)
        pulse(page, "DOWN", 1, 220)
        time.sleep(1.6)
        pulse(page, "UP", 1, 220)
        time.sleep(1.2)
        pulse(page, "CANCEL", 1, 240)  # Exit back to Krell comm -> speaks rumor_00.ogg!
        wait_for(page, "s => !s.inRumorMarket && s.inComm", 10000)
        st = wait_comm_full(page, read_pause_s=2.2)

    exit_comm_naturally(page)
    time.sleep(1.5)


def ep1_s5_barter(page, port, rec):
    """v0.34 Showcase: Prism-Diamond Filament Harvest -> StarMap B:LEDGER Price Ledger -> Chief Vance (Male Voice) Visual Barter Screen & Lead-Mesh Baffle Unlock -> Field Hull-Patch Kit Repair!"""
    log("=== EP1 S5: Drift Barter Exchange, StarMap B:LEDGER Price Ledger & Chief Vance Exclusive Tech ===")
    layout = boot_engine(page, port, chapter=1, skip_intro=True, enter_ip=True)
    # Seed the 7 Trade Hubs Krell just logged in S4 + mined Base Metals & Rare Earths + 1 Void-Glass
    page.evaluate("() => window.__uqmTest.setResources(4800, 1200)")
    page.evaluate("() => window.__uqmTest.setCargo(1, 12)")  # Corrosives
    page.evaluate("() => window.__uqmTest.setCargo(2, 20)")  # Base Metals
    page.evaluate("() => window.__uqmTest.setCargo(4, 15)")  # Rare Earths
    page.evaluate("() => window.__uqmTest.setCargo(5, 14)")  # Precious
    page.evaluate("() => window.__uqmTest.setCargo(6, 12)")  # Radioactives
    page.evaluate("() => window.__uqmTest.setCommodity(0, 1)")  # 1 Void-Glass
    # Quick silent Krell Charter sync via Visual Barter Screen before recording starts!
    warp_plot(page, 8, watch_auto_interlude=False)
    page.evaluate("() => { window.__uqmTest.orbitWorld(-99, 0).catch(() => {}); }")
    t0 = time.time()
    while time.time() - t0 < 15.0:
        st_tmp = get_st(page)
        if st_tmp.get("inComm") and st_tmp.get("responses"):
            break
        if st_tmp.get("inComm"):
            pulse(page, "CANCEL", 1, 180)
        time.sleep(0.18)
    for _ in range(6):
        st_tmp = get_st(page)
        resps = st_tmp.get("responses") or []
        if any("sell drift commodities" in r.lower() for r in resps):
            break
        idx = next((i for i, r in enumerate(resps) if "bridge ledger" in r.lower() or "let's trade" in r.lower()), 0)
        page.evaluate("(i) => window.__uqmTest.chooseResponse(i)", idx)
        time.sleep(0.35)
        for _ in range(25):
            st2 = get_st(page)
            if st2.get("responses") and st2.get("responses") != resps:
                break
            pulse(page, "CANCEL", 1, 160)
            time.sleep(0.15)
    page.evaluate("() => window.__uqmTest.chooseResponse('Sell Drift Commodities')")
    wait_for(page, "s => s.inBarterScreen === true", 12000)
    pulse(page, "SELECT", 1, 240)  # Log 7-Hub Barter Charter
    wait_for(page, "s => (s.knowledgeMask & 8) !== 0 && (s.knowledgeMask & 128) !== 0", 10000)
    pulse(page, "CANCEL", 1, 240)
    wait_for(page, "s => !s.inBarterScreen && s.inComm", 10000)
    for _ in range(20):
        if get_st(page).get("responses"):
            break
        pulse(page, "CANCEL", 1, 180)
        time.sleep(0.15)
    page.evaluate("() => window.__uqmTest.chooseResponse('Fair skies')")
    time.sleep(0.4)
    pulse(page, "CANCEL", 1, 200)
    wait_for(page, "s => !s.inComm", 15000)
    time.sleep(2.6)

    # Warp onto Prism-Diamond World #0 (Theta Braidstar) right before starting camera!
    page.evaluate("() => window.__uqmTest.warpDiamondStar(0)")
    wait_for(page, "s => s.inIpFlight && s.planetCount > 0 && !s.inOrbit", 20000)
    time.sleep(1.0)

    rec.start(page, layout)
    time.sleep(1.2)

    # 1. Orbit & touch down on Theta Braidstar (Prism-Diamond World #0) -> harvest +1 Lattice Filament!
    page.evaluate("() => window.__uqmTest.orbitWorld(0, -1)")
    wait_for(page, "s => s.inOrbit === true", 15000)
    time.sleep(2.2)
    pulse(page, "SELECT", 1, 240)
    time.sleep(0.9)
    pulse(page, "SELECT", 1, 240)
    time.sleep(3.8)
    for _ in range(8):
        if get_st(page).get("inLander"):
            break
        pulse(page, "SELECT", 1, 260)
        time.sleep(0.5)
    wait_for(page, "s => s.inLander === true", 15000)
    time.sleep(4.2)  # Show Prism-Diamond refraction storm & +1 LATTICE FILAMENT banner!
    page.evaluate("() => window.__uqmTest.landerTakeoff()")
    wait_for(page, "s => !s.inLander", 15000)
    time.sleep(1.0)
    exit_orbit_to_ip(page)
    time.sleep(0.2)
    if get_st(page).get("inComm"):
        exit_comm_naturally(page)
        time.sleep(0.3)

    # 2. Open StarMap -> B:LEDGER dedicated Drift Barter Price Ledger (Minerals by Race + [2] 11 Alien Tech + Autopilot plot to Chief Vance)!
    pulse(page, "CANCEL", 1, 250)  # Open SolarSysMenu (STARMAP=0)
    time.sleep(0.5)
    if get_st(page).get("inComm"):
        exit_comm_naturally(page)
        time.sleep(0.3)
        pulse(page, "CANCEL", 1, 250)
        time.sleep(0.5)
    pulse(page, "SELECT", 1, 260)  # Enter STARMAP
    wait_for(page, "s => s.inStarMap === true", 12000)
    time.sleep(1.8)
    page.evaluate("() => window.__uqmTest.starmapAction(12, 0)")  # Dedicated B:LEDGER Price Ledger!
    wait_for(page, "s => s.inPriceLedger === true", 8000)
    time.sleep(2.4)
    pulse(page, "DOWN", 2, 220)    # Highlight Base Metal -> compare Krag, Vance, Rask offers!
    time.sleep(3.0)
    page.keyboard.press("2")       # Switch to [2] 11 ALIEN TECH!
    time.sleep(3.0)
    pulse(page, "DOWN", 1, 220)    # Bulk Compress Hold
    time.sleep(2.0)
    pulse(page, "DOWN", 1, 220)    # Spoiler-shielded SEALED SCHEMATIC #03!
    time.sleep(2.2)
    pulse(page, "UP", 2, 220)      # Back to #01 LEAD-MESH BAFFLE (Chief Vance)
    time.sleep(1.8)
    pulse(page, "SELECT", 1, 260)  # Plot Autopilot straight to Threshold Key!
    wait_for(page, "s => !s.inPriceLedger", 8000)
    time.sleep(2.2)
    pulse(page, "CANCEL", 1, 240)  # Exit StarMap
    wait_for(page, "s => !s.inStarMap", 10000)
    time.sleep(0.8)

    # 3. Arrive at Threshold Key (Echo Vault) -> Hail Chief Vance (Male Voice!) -> Visual Barter Screen -> Unlock Lead-Mesh Baffle + 1 Hull-Patch Kit!
    st_ev = warp_plot(page, 18, watch_auto_interlude=False)
    page.evaluate(f"() => window.__uqmTest.orbitWorld({st_ev.get('plotPlanet', 0)}, {st_ev.get('plotMoon', -1)})")
    st_v = wait_comm_full(page, read_pause_s=2.2)
    for _ in range(4):
        if any("barter base metals" in r.lower() for r in (st_v.get("responses") or [])):
            break
        st_v = choose_full(page, 0, read_pause_s=2.0)
    if any("barter base metals" in r.lower() for r in (get_st(page).get("responses") or [])):
        page.evaluate("() => window.__uqmTest.chooseResponse('Barter Base Metals')")
        wait_for(page, "s => s.inBarterScreen === true", 12000)
        time.sleep(2.4)
        pulse(page, "DOWN", 1, 220)    # TECH: Lead-Mesh Baffle (+1 Patch Kit)
        time.sleep(2.0)
        pulse(page, "SELECT", 1, 260)  # Execute visual barter!
        wait_for(page, "s => s.factionTechCount >= 1", 10000)
        time.sleep(2.6)
        pulse(page, "CANCEL", 1, 240)  # Exit back to Vance comm -> plays male vance_baffle.ogg!
        wait_for(page, "s => !s.inBarterScreen && s.inComm", 10000)
        wait_comm_full(page, read_pause_s=2.2)
    exit_comm_naturally(page)
    exit_orbit_to_ip(page)
    time.sleep(1.0)

    # 4. Open Manifest -> Devices in space -> use Hull-Patch Kit to mend 1 cracked bay for 0 RU!
    pulse(page, "CANCEL", 1, 250)  # Open SolarSysMenu (STARMAP=0)
    time.sleep(0.5)
    pulse(page, "DOWN", 1, 200)    # MANIFEST(1)
    pulse(page, "SELECT", 1, 250)  # Enter MANIFEST (CARGO=0)
    time.sleep(0.4)
    pulse(page, "DOWN", 1, 200)    # DEVICES(1)
    pulse(page, "SELECT", 1, 260)  # Enter DevicesMenu
    time.sleep(2.4)
    pulse(page, "DOWN", 12, 110)   # Clamp to Hull-Patch x1 Kit at bottom
    time.sleep(2.2)
    pulse(page, "SELECT", 1, 280)  # Apply Field Hull-Patch Kit -> 11 -> 10 cracked bays (0 RU)!
    time.sleep(3.2)
    pulse(page, "DOWN", 2, 200)    # EXIT MANIFEST
    pulse(page, "SELECT", 1, 240)
    time.sleep(0.5)
    # Final 4-second peek at StarMap B:LEDGER -> [2] 11 ALIEN TECH showing 01. LEAD-MESH BAFFLE: OWNED!
    pulse(page, "UP", 1, 200)
    pulse(page, "SELECT", 1, 260)
    wait_for(page, "s => s.inStarMap === true", 12000)
    time.sleep(0.9)
    page.evaluate("() => window.__uqmTest.starmapAction(12, 0)")
    wait_for(page, "s => s.inPriceLedger === true", 8000)
    page.keyboard.press("2")
    time.sleep(4.2)


# =============================================================================
# EPISODE 2 — THE SIPHON & THE FRONTIER (Krag, Static Cult, Veshari, Vance, Lore Trails)
# =============================================================================

def ep2_s1_krag(page, port, rec):
    """Interlude II (Siphon Conspiracy) -> Beta Smiling Reef -> Factor Krag (Barter, Siphon Audit & Gossip)."""
    log("=== EP2 S1: Interlude II & Factor Krag ===")
    layout = boot_engine(page, port, chapter=2, skip_intro=True, enter_ip=True)
    page.evaluate("() => window.__uqmTest.setCargo(0, 25)")
    rec.start(page, layout)
    time.sleep(0.8)

    watch_interlude_full(page, 2)

    st_sys = warp_plot(page, 21, watch_auto_interlude=False)
    page.evaluate(f"() => window.__uqmTest.orbitWorld({st_sys.get('plotPlanet', 0)}, {st_sys.get('plotMoon', -1)})")
    st = wait_comm_full(page, read_pause_s=2.2)
    pick_matching(page, ["ledger", "serial", "siphon", "dead relay", "latest word"], fallback_idx=0)
    pick_matching(page, ["barter"], fallback_idx=None)
    pick_matching(page, ["latest word", "docks", "salvage"], fallback_idx=0)
    ask_gossip_topics(page, count=2)
    exit_comm_naturally(page)
    exit_orbit_to_ip(page)
    time.sleep(1.2)


def ep2_s2_static(page, port, rec):
    """Static Cult (UMGAH_DEFINED = 16) -> Peacefully Decoding the White-Noise Lullaby Jammer + Gossip."""
    log("=== EP2 S2: Static Cult & Decoding the White-Noise Jammer ===")
    layout = boot_engine(page, port, chapter=2, skip_intro=True, enter_ip=True)
    rec.start(page, layout)
    time.sleep(0.8)

    st_sys = warp_plot(page, 16, watch_auto_interlude=False)
    page.evaluate(f"() => window.__uqmTest.orbitWorld({st_sys.get('plotPlanet', 0)}, -1)")
    st = wait_comm_full(page, read_pause_s=2.2)
    # Talk to Static Cult & choose peaceful Lullaby decoding!
    for _ in range(3):
        resps = get_st(page).get("responses") or []
        if not get_st(page).get("inComm") or not resps:
            break
        ok, st = pick_matching(
            page,
            ["decode", "lullaby", "listen", "white noise", "static", "peace", "why"],
            fallback_idx=0,
            read_pause_s=2.2,
        )
        if not ok:
            break
    ask_gossip_topics(page, count=2)
    exit_comm_naturally(page)
    exit_orbit_to_ip(page)
    time.sleep(1.2)


def ep2_s3_veshari(page, port, rec):
    """Eta Longreach (UTWIG_DEFINED = 36) -> Cantor Sola & Veshari Bell-Spire + Gossip."""
    log("=== EP2 S3: Cantor Sola & Veshari Bell-Spire ===")
    layout = boot_engine(page, port, chapter=2, skip_intro=True, enter_ip=True)
    rec.start(page, layout)
    time.sleep(0.8)

    st_sys = warp_plot(page, 36, watch_auto_interlude=False)
    page.evaluate(f"() => window.__uqmTest.orbitWorld({st_sys.get('plotPlanet', 0)}, -1)")
    st = wait_comm_full(page, read_pause_s=2.2)
    pick_matching(page, ["tuning", "matrix", "griev", "what happened", "bell"], fallback_idx=0)
    pick_matching(page, ["elder", "griev", "harmonic", "help", "who are"], fallback_idx=0)
    ask_gossip_topics(page, count=2)
    exit_comm_naturally(page)
    exit_orbit_to_ip(page)
    time.sleep(1.2)


def ep2_s4_vance(page, port, rec):
    """Androsynth Echoes (SYREEN_DEFINED = 18) -> Chief Researcher Vance (Siphon Black Boxes, First-Hush Arilou Secret & Gossip)."""
    log("=== EP2 S4: Chief Researcher Vance (Androsynth Echoes) ===")
    layout = boot_engine(page, port, chapter=2, skip_intro=True, enter_ip=True)
    rec.start(page, layout)
    time.sleep(0.8)

    st_sys = warp_plot(page, 18, watch_auto_interlude=False)
    page.evaluate(f"() => window.__uqmTest.orbitWorld({st_sys.get('plotPlanet', 0)}, {st_sys.get('plotMoon', -1)})")
    st = wait_comm_full(page, read_pause_s=2.2)
    pick_matching(page, ["siphon", "black box", "what happened", "androsynth", "research"], fallback_idx=0)
    pick_matching(page, ["deep", "arilou", "secret", "orz", "first hush", "brightdoor"], fallback_idx=0)
    ask_gossip_topics(page, count=2)
    exit_comm_naturally(page)
    exit_orbit_to_ip(page)
    time.sleep(1.2)


def ep2_s5_trails(page, port, rec):
    """Signature Frontier Lore Trails: Gamma Braidstar I (Fifth Lamp), Brightdoor I (300-yr Skiff + Scout Lira), Beta Blueflash (Mirror Clue #4)."""
    log("=== EP2 S5: Frontier Lore Trails & Mirror Clue #4 ===")
    layout = boot_engine(page, port, chapter=3, skip_intro=True, enter_ip=True)
    rec.start(page, layout)
    time.sleep(0.8)

    def warp_frontier_clean(site_idx: int, name_sub: str):
        page.evaluate(f"() => {{ window.__uqmTest.warpFrontierSite({site_idx}).catch(() => {{}}); }}")
        t0 = time.time()
        while time.time() - t0 < 25.0:
            st = get_st(page)
            if st.get("activeInterlude", 0) > 0:
                pulse(page, "CANCEL", 1, 200)
                page.keyboard.press("Escape")
                time.sleep(0.5)
                continue
            if name_sub in (st.get("starName") or "") and st.get("inIpFlight") and st.get("planetCount", 0) > 0:
                time.sleep(1.4)
                if get_st(page).get("activeInterlude", 0) == 0:
                    return get_st(page)
            time.sleep(0.3)
        return get_st(page)

    # 1. Gamma Braidstar I (Site 0) — Concord of Five Lamps I (chiselled 5th signatory)
    log("  Visiting Gamma Braidstar I (Concord of Five Lamps I)...")
    warp_frontier_clean(0, "Braidstar")
    land_and_collect_site(page, 0, -1, scan_type=1, read_s=9.5)

    # 2. Brightdoor I (Site 9 = array index 18) — 300-yr Arilou Skiff + Scout Lira's 5-yr-ago note!
    log("  Visiting Brightdoor I (Watchman's Notes III: Crashed Arilou Skiff + Scout Lira)...")
    warp_frontier_clean(18, "Brightdoor")
    land_and_collect_site(page, 0, -1, scan_type=1, read_s=9.5)

    # 3. Beta Blueflash (ANDROSYNTH_DEFINED = 61) — Crashed Future Lander orbital report (Mirror Clue #4)!
    log("  Visiting Beta Blueflash (Crashed Future Lander — Mirror Clue #4)...")
    st_bb = warp_plot(page, 61, watch_auto_interlude=False)
    page.evaluate(f"() => window.__uqmTest.orbitWorld({st_bb.get('plotPlanet', 0)}, {st_bb.get('plotMoon', -1)})")
    time.sleep(9.5)  # Hold the Crashed Future Lander report so viewer can read it!
    for _ in range(6):
        if get_st(page).get("inIpFlight") and not get_st(page).get("inOrbit"):
            break
        pulse(page, "SELECT", 1, 220)
        time.sleep(0.5)
    time.sleep(1.2)


def ep2_s6_wonders(page, port, rec):
    """Page 4 Archives Log Reader, Prism-Diamond & Obsidian Black World Surface Storms & Fresh Chassis Clearing Cracks."""
    log("=== EP2 S6: Archives Reader, Diamond & Obsidian Black Storms & Fresh Chassis ===")
    layout = boot_engine(page, port, chapter=2, skip_intro=True, enter_ip=False)
    page.evaluate("() => window.__uqmTest.setResources(5000, 12000)")
    page.evaluate("() => window.__uqmTest.completeAllTrails(1)")
    page.evaluate("() => window.__uqmTest.unlockChassis(1)")
    rec.start(page, layout)
    time.sleep(0.8)

    # 1. Open StarMap -> F-key Journal -> Page 4 (4:ARCHIVES) populated with Concord logs!
    pulse(page, "SELECT", 1, 240)
    time.sleep(0.8)
    page.evaluate("() => window.__uqmTest.starmapAction(5, 0)")
    time.sleep(0.6)
    page.evaluate("() => window.__uqmTest.starmapAction(9, 3)")
    time.sleep(3.5)
    pulse(page, "DOWN", 1, 220)
    time.sleep(3.2)
    page.evaluate("() => window.__uqmTest.starmapAction(5, 0)")
    time.sleep(0.5)
    pulse(page, "CANCEL", 1, 240)
    time.sleep(0.6)
    # Exit SolarSys menu to IP flight
    pulse(page, "DOWN", 3, 180)
    pulse(page, "SELECT", 1, 240)
    time.sleep(0.6)

    def showcase_wonder_landing(kind: str):
        expect_star = "Braidstar" if kind == "diamond" else "Redwhisper"
        if kind == "diamond":
            page.evaluate("() => { window.__uqmTest.warpDiamondStar(0).catch(() => {}); }")
        else:
            page.evaluate("() => { window.__uqmTest.warpBlackStar(0).catch(() => {}); }")
        t0 = time.time()
        while time.time() - t0 < 25.0:
            st = get_st(page)
            if st.get("activeInterlude", 0) > 0:
                pulse(page, "CANCEL", 1, 200)
                page.keyboard.press("Escape")
                time.sleep(0.5)
                continue
            if expect_star in (st.get("starName") or "") and st.get("inIpFlight") and st.get("planetCount", 0) > 0:
                time.sleep(1.2)
                if get_st(page).get("activeInterlude", 0) == 0:
                    break
            time.sleep(0.3)
        page.evaluate("() => window.__uqmTest.orbitWorld(0, -1)")
        wait_for(page, "s => s.inOrbit === true", 12000)
        time.sleep(1.5)
        pulse(page, "SELECT", 1, 280)  # Enter SCAN
        time.sleep(2.4)
        pulse(page, "DOWN", 1, 220)    # AUTOSCAN -> DISPATCH
        pulse(page, "SELECT", 1, 280)  # Landing site
        time.sleep(0.5)
        pulse(page, "SELECT", 1, 280)  # Launch lander
        wait_for(page, "s => s.inLander === true", 15000)
        time.sleep(1.5)
        # Drive briefly so viewers see world-locked crystal facets / obsidian fissures scroll!
        page.keyboard.down("ArrowUp")
        time.sleep(1.4)
        page.keyboard.up("ArrowUp")
        time.sleep(1.4)
        if get_st(page).get("inLander"):
            page.evaluate("() => window.__uqmTest.landerTakeoff()")
            wait_for(page, "s => s.inLander === false", 15000)
        time.sleep(0.8)
        exit_orbit_to_ip(page)
        time.sleep(0.6)

    # 2. Prism-Diamond World #0 (Theta Braidstar) — Prismatic Refraction Storm!
    log("  Landing on Prism-Diamond World #0 (Prismatic Refraction Storm)...")
    showcase_wonder_landing("diamond")

    # 3. Obsidian Black World #0 (Gamma Redwhisper) — Violet-Gold Void-Rift Gravity Fissures!
    log("  Landing on Obsidian Black World #0 (Obsidian Void-Rift Fissures)...")
    showcase_wonder_landing("black")

    # 4. Return to The Lantern -> Flagship Hull Bay -> Build Wraith-Drifter (clears all 11 HUD cracks live!)
    log("  Returning to The Lantern -> Commissioning Wraith-Drifter (fresh spine clears cracked bays)...")
    warp_plot(page, 1, watch_auto_interlude=False)
    page.evaluate("() => window.__uqmTest.dockStarbase()")
    wait_for(page, "s => s.inStarbase === true && !s.inComm", 20000)
    time.sleep(1.0)
    pulse(page, "SELECT", 1, 240)  # Talk to Commander Laleel
    wait_comm_full(page, read_pause_s=1.8)
    ok, _ = pick_matching(page, ["flagship hull bay"], fallback_idx=None, read_pause_s=2.0)
    if ok:
        pick_matching(page, ["wraith-drifter"], fallback_idx=None, read_pause_s=2.8)
        pick_matching(page, ["return to caretaker"], fallback_idx=-1, read_pause_s=1.4)
    exit_comm_naturally(page)
    time.sleep(2.0)


def ep2_s7_living_frontier(page, port, rec):
    """v0.32 The Living Frontier: Hearth-Elder Mara (Theta Lanthorn), Captain Rask (Epsilon Shifting), and Master Vex -> Cantor Sola Two-Bells Standing Wave!"""
    log("=== EP2 S7: The Living Frontier (Mara, Rask & Two-Bells Standing Wave) ===")
    layout = boot_engine(page, port, chapter=3, skip_intro=True, enter_ip=True)
    page.evaluate("() => window.__uqmTest.setResources(5000, 15000)")
    page.evaluate("() => window.__uqmTest.equipStealthKit()")
    time.sleep(0.4)
    rec.start(page, layout)
    time.sleep(0.8)

    # 1. Theta Lanthorn (ZOQFOT_DEFINED = 6) — Hearth-Elder Mara & The Hollowed
    log("  Visiting Theta Lanthorn I (Hearth-Elder Mara & The Hollowed)...")
    st_m = warp_plot(page, 6, watch_auto_interlude=False)
    page.evaluate(f"() => window.__uqmTest.orbitWorld({st_m.get('plotPlanet', 0)}, -1)")
    wait_comm_full(page, read_pause_s=2.2)
    pick_matching(page, ["ask hearth-elder mara"], fallback_idx=0)
    pick_matching(page, ["first hush", "chiselled", "survive"], fallback_idx=0)
    pick_matching(page, ["let us discuss"], fallback_idx=-1)
    pick_matching(page, ["board our shuttle", "lantern", "transfer 15 fuel"], fallback_idx=0)
    exit_comm_naturally(page)
    exit_orbit_to_ip(page)

    # 2. Epsilon Shifting (THRADD_DEFINED = 41) — Salvage Captain Rask & Kesh Salvage Clans
    log("  Visiting Epsilon Shifting I (Salvage Captain Rask & Kesh Salvage Clans)...")
    st_r = warp_plot(page, 41, watch_auto_interlude=False)
    page.evaluate(f"() => window.__uqmTest.orbitWorld({st_r.get('plotPlanet', 0)}, -1)")
    wait_comm_full(page, read_pause_s=2.2)
    pick_matching(page, ["ask captain rask"], fallback_idx=0)
    pick_matching(page, ["hollowed", "who are the kesh"], fallback_idx=0)
    pick_matching(page, ["enough talk"], fallback_idx=-1)
    pick_matching(page, ["frontier salvage pact"], fallback_idx=0)
    exit_comm_naturally(page)
    exit_orbit_to_ip(page)

    # 3. Epsilon Silverwing (ILWRATH_DEFINED = 52) — Exile Master Vex -> Dampening Clapper
    log("  Visiting Epsilon Silverwing I (Exile Master Vex & Bellwrights' Exiles)...")
    st_x = warp_plot(page, 52, watch_auto_interlude=False)
    page.evaluate(f"() => window.__uqmTest.orbitWorld({st_x.get('plotPlanet', 0)}, -1)")
    wait_comm_full(page, read_pause_s=2.2)
    pick_matching(page, ["question exile master vex"], fallback_idx=0)
    pick_matching(page, ["who are the bellwrights"], fallback_idx=0)
    pick_matching(page, ["cantor sola"], fallback_idx=0)
    pick_matching(page, ["return to our parley"], fallback_idx=-1)
    pick_matching(page, ["dampening clapper"], fallback_idx=0)
    exit_comm_naturally(page)
    exit_orbit_to_ip(page)

    # 4. Eta Longreach (UTWIG_DEFINED = 36) — Reunite Master Vex's Clapper with Cantor Sola (-1 Echo Standing Wave!)
    log("  Returning to Eta Longreach (Cantor Sola -> Two-Bells Standing Wave)...")
    st_s = warp_plot(page, 36, watch_auto_interlude=False)
    page.evaluate(f"() => window.__uqmTest.orbitWorld({st_s.get('plotPlanet', 0)}, -1)")
    wait_comm_full(page, read_pause_s=2.2)
    pick_matching(page, ["dampening clapper", "exile master vex"], fallback_idx=0)
    exit_comm_naturally(page)
    exit_orbit_to_ip(page)
    time.sleep(1.2)


# =============================================================================
# EPISODE 3 — ABOVE & BETWEEN (QuasiSpace/Arilou, Lattice, Orz, Taalo/Penitents, Cunning, Combat)
# =============================================================================

def ep3_s1_quasispace(page, port, rec):
    """Interlude III (Amber Graveyard) -> QuasiSpace Flight -> Falayalaralfali (Arilou Watchers & Gossip)."""
    log("=== EP3 S1: Interlude III, QuasiSpace & Falayalaralfali (Arilou) ===")
    layout = boot_engine(page, port, chapter=3, skip_intro=True, enter_ip=True)
    rec.start(page, layout)
    time.sleep(0.8)

    watch_interlude_full(page, 3)
    time.sleep(1.5)

    # Fly live in emerald QuasiSpace straight into Falayalaralfali (6134, 5900)!
    log("  Entering emerald QuasiSpace south of Falayalaralfali...")
    page.evaluate("() => { window.__uqmTest.warpStar(6134, 5884, 1).catch(() => {}); }")
    wait_for(page, "s => s.inQuasiSpace === true", 20000)
    log("  Inside emerald QuasiSpace! Flying north into Falayalaralfali...")
    time.sleep(2.5)
    page.keyboard.down("ArrowUp")
    try:
        wait_for(page, "s => s.inEncounter || s.inComm", 20000)
    finally:
        page.keyboard.up("ArrowUp")
    log("  Falayalaralfali Arilou comm active!")

    st = wait_comm_full(page, read_pause_s=2.2)
    # First-meet response -> main Arilou Home menu
    if st.get("inComm") and st.get("responses"):
        st = choose_full(page, 0, read_pause_s=2.2)
    pick_matching(page, ["rift", "stillness", "why", "order", "quasispace", "watcher"], fallback_idx=0)
    pick_matching(page, ["home", "portal", "key", "schism", "lantern"], fallback_idx=0)
    ask_gossip_topics(page, count=2)
    exit_comm_naturally(page)
    time.sleep(1.5)


def ep3_s2_lattice_orz(page, port, rec):
    """Delta Lattice (CHMMR_DEFINED = 17) -> Lattice Architects + Alpha Ephemeris (ORZ_DEFINED = 40) -> Orz 'Double Camper'."""
    log("=== EP3 S2: Lattice Architects & Orz 'Double Camper' ===")
    layout = boot_engine(page, port, chapter=3, skip_intro=True, enter_ip=True)
    # Ensure Twin Precursor Beacons tuned so Lattice Architects awaken immediately!
    page.evaluate(f"() => window.__uqmTest.setPd5Flag({PD5_BEACON_1_TUNED | PD5_BEACON_2_TUNED}, 1)")
    rec.start(page, layout)
    time.sleep(0.8)

    log("  Visiting Delta Lattice (Lattice Architects)...")
    st_ch = warp_plot(page, 17, watch_auto_interlude=False)
    page.evaluate(f"() => window.__uqmTest.orbitWorld({st_ch.get('plotPlanet', 0)}, -1)")
    st = wait_comm_full(page, read_pause_s=2.2)
    pick_matching(page, ["beacon", "stillness", "help", "lattice", "build"], fallback_idx=0)
    pick_matching(page, ["further", "what can we do", "rainbow", "beacon", "process"], fallback_idx=0)
    ask_gossip_topics(page, count=2)
    exit_comm_naturally(page)
    exit_orbit_to_ip(page)

    log("  Visiting Alpha Ephemeris (Orz 'Double Camper' & Orz Phase Key)...")
    st_o = warp_plot(page, 40, watch_auto_interlude=False)
    page.evaluate(f"() => window.__uqmTest.orbitWorld({st_o.get('plotPlanet', 0)}, -1)")
    st = wait_comm_full(page, read_pause_s=2.2)
    pick_matching(page, ["alliance", "ally", "double", "camper", "below", "phase", "key"], fallback_idx=0)
    pick_matching(page, ["alliance", "phase", "key", "under", "door", "stillness"], fallback_idx=0)
    ask_gossip_topics(page, count=2)
    exit_comm_naturally(page)
    exit_orbit_to_ip(page)
    time.sleep(1.2)


def ep3_s3_taalo_penitents(page, port, rec):
    """Eta Ephemeris (TAALO_PROTECTOR_DEFINED = 25) -> Stone-Speaker Korrath (Living Taalo) -> Iron Penitent Reunion (Warden Kael)."""
    log("=== EP3 S3: Stone-Speaker Korrath (Living Taalo) & Iron Penitent Reunion ===")
    # Boot chapter 2 so TAALO_PROTECTOR==0 and Warden Kael's Penitent blockade is active on the moon!
    layout = boot_engine(page, port, chapter=2, skip_intro=True, enter_ip=True)
    rec.start(page, layout)
    time.sleep(0.8)

    st_ee = warp_plot(page, 25, watch_auto_interlude=False)
    log("  Communing with Stone-Speaker Korrath (Living Taalo)...")
    page.evaluate(f"() => window.__uqmTest.orbitWorld({st_ee.get('plotPlanet', 0)}, -1)")
    st = wait_comm_full(page, read_pause_s=2.2)
    pick_matching(page, ["taalo", "stone", "ur-quan", "sleep", "alive"], fallback_idx=0)
    pick_matching(page, ["stone", "resonance", "proof", "penitent", "help"], fallback_idx=1 if len(st.get("responses") or []) > 1 else 0)
    ask_gossip_topics(page, count=2)
    exit_comm_naturally(page)
    exit_orbit_to_ip(page)

    # Now present the Taalo Resonance Stone to Warden Kael (either via IP intercept or Eta Ephemeris moon)!
    log("  Presenting Living Taalo proof to Warden Kael (Iron Penitents)...")
    if not (get_st(page).get("inEncounter") or get_st(page).get("inComm")):
        page.evaluate(f"() => {{ window.__uqmTest.orbitWorld({st_ee.get('plotPlanet', 0)}, {st_ee.get('plotMoon', 0)}).catch(() => {{}}); }}")
    st = wait_comm_full(page, read_pause_s=2.4)
    pick_matching(page, ["resonance stone", "taalo", "stone", "alive", "proof", "korrath"], fallback_idx=0)
    exit_comm_naturally(page)
    exit_orbit_to_ip(page)
    time.sleep(1.5)


def ep3_s4_cunning(page, port, rec):
    """Cunning (SUPOX_DEFINED = 37) -> Shatter Frost-Veil with Taalo Stone -> Rhyming Mycelid Chorus Liberation + StarMap Relit."""
    log("=== EP3 S4: Liberating Hushed Cunning (Rhyming Mycelid Chorus) ===")
    layout = boot_engine(page, port, chapter=3, skip_intro=True, enter_ip=True)
    page.evaluate(f"() => window.__uqmTest.setPd8Flag({PD11_TAALO_MET}, 1)")
    rec.start(page, layout)
    time.sleep(0.8)

    st_c = warp_plot(page, 37, watch_auto_interlude=False)
    time.sleep(2.2)  # Show the black eclipse sun of Hushed Cunning!
    page.evaluate(f"() => window.__uqmTest.orbitWorld({st_c.get('plotPlanet', 0)}, -1)")
    # Hold 3.5s on the Frost-Veil Shatter modal so the viewer can read it, then confirm!
    time.sleep(3.5)
    t0 = time.time()
    while time.time() - t0 < 22.0:
        if get_st(page).get("inComm"):
            break
        pulse(page, "SELECT", 1, 220)
        time.sleep(2.0)  # Let the liberation splash card stay visible for 2s!

    # Listen to the full rhyming Mycelid liberation speech (supox_hush_free.ogg)!
    st = wait_comm_full(page, read_pause_s=2.2)
    pick_matching(page, ["requiem", "chorus", "cunning", "tell", "who"], fallback_idx=0)
    ask_gossip_topics(page, count=2)
    exit_comm_naturally(page)
    exit_orbit_to_ip(page)

    # Open StarMap briefly to show Cunning's emerald sun relit & stillness ring gone!
    page.keyboard.press("Escape")
    time.sleep(0.6)
    pulse(page, "SELECT", 1, 220)
    time.sleep(4.0)
    page.keyboard.press("Escape")
    time.sleep(0.8)


def ep3_s5_combat(page, port, rec):
    """Live 30fps HD Exotic Flagship Space Combat: vs. Undertow Arbiter Galleon (NEW v0.32) & Stillness Void-Shard!"""
    log("=== EP3 S5: Live 30fps HD Frontier Fleet & Void-Shard Combat Showcase ===")
    layout = boot_engine(page, port, chapter=3, skip_intro=True, enter_ip=True)
    page.evaluate("() => window.__uqmTest.unlockAllTech()")
    page.evaluate("() => window.__uqmTest.equipExoticArsenal()")
    time.sleep(0.3)
    # Battle 1: Undertow Arbiter Galleon (YEHAT_SHIP = 11, brand-new v0.32 4x HD ship & captain!)
    page.evaluate("() => { window.__uqmTest.startSkirmish(11, 1).catch(() => {}); }")
    wait_for(page, "s => s.inBattle === true", 15000)
    rec.start(page, layout)
    t0 = time.time()
    while time.time() - t0 < 35.0:
        if not get_st(page).get("inBattle"):
            break
        time.sleep(0.35)
    time.sleep(0.8)

    # Battle 2: Stillness Void-Shard (BLACK_URQUAN_SHIP = 21)
    page.evaluate("() => window.__uqmTest.equipExoticArsenal()")
    time.sleep(0.3)
    page.evaluate("() => { window.__uqmTest.startSkirmish(21, 1).catch(() => {}); }")
    wait_for(page, "s => s.inBattle === true", 15000)
    t1 = time.time()
    while time.time() - t1 < 35.0:
        if not get_st(page).get("inBattle"):
            break
        time.sleep(0.35)
    time.sleep(1.0)


# =============================================================================
# EPISODE 4 — THE MIRROR & UNDER-SPACE (Requiems, Mirror Paradox, Vael-Orr, Undertow/Graveyard, Tethers)
# =============================================================================

def ep4_s1_requiems(page, port, rec):
    """Dimmed [STATIC] Star -> Hearth-Elder Mara Dimmed-Star Hail -> Glitched Orbital Scan -> Recording a Black-Box Requiem."""
    log("=== EP4 S1: Dimmed [STATIC] Star, Elder Mara Ice-Shelf Hail & Recording Black-Box Requiem ===")
    layout = boot_engine(page, port, chapter=4, skip_intro=True, enter_ip=True)
    # Suppress auto-Interlude IV/V here (they play cleanly in S2 and S3)
    page.evaluate(f"() => window.__uqmTest.setPd5Flag({PD5_INTERLUDE_4 | PD5_INTERLUDE_5}, 1)")
    page.evaluate(f"() => window.__uqmTest.setPd8Flag({ALL_5_CLUES | PD11_TAALO_MET | PD11_TAALO_URQUAN_HEALED}, 1)")
    page.evaluate("() => window.__uqmTest.advanceSilence(3)")
    time.sleep(0.4)
    rec.start(page, layout)

    log("  Warping to Dimmed [STATIC] Frontier Star...")
    page.evaluate("() => { window.__uqmTest.warpStaticStar(0).catch(() => {}); }")
    time.sleep(1.8)
    # In v0.32, entering your first dimmed star triggers Hearth-Elder Mara's voiced ice-shelf hail!
    if get_st(page).get("inComm") or get_st(page).get("inEncounter"):
        log("  Hearth-Elder Mara dimmed-star hail active — sharing supplies & receiving First-Hush Requiem...")
        wait_comm_full(page, read_pause_s=2.0)
        pick_matching(page, ["transfer 15 fuel", "scrub", "board our shuttle"], fallback_idx=0)
        exit_comm_naturally(page)
    st_s = wait_for(page, "s => s.inStaticStar && s.inIpFlight && s.planetCount > 0", 20000)
    log(f"  Arrived at Dimmed Star: {st_s.get('starName')} (planets={st_s.get('planetCount')}, hail={st_s.get('lastPhantomHail')!r})")
    time.sleep(4.8)  # Let viewer read the eerie phantom Vindicator hail & see the black star!

    # Find a non-gas-giant rocky world to scan & land on
    picked_pi = 0
    for pi in range(st_s.get("planetCount", 0)):
        page.evaluate(f"() => window.__uqmTest.orbitWorld({pi}, -1)")
        st_o = wait_for(page, "s => s.inOrbit && !!s.planetTypeName", 12000)
        if "Giant" not in st_o.get("planetTypeName", ""):
            picked_pi = pi
            log(f"  Orbiting rocky dimmed world #{pi}: {st_o.get('planetTypeName')}")
            break
        exit_orbit_to_ip(page)

    time.sleep(2.2)
    # Orbit menu: SCAN -> AUTO_SCAN -> wait for glitched scan animation -> DISPATCH LANDER -> Requiem Modal!
    pulse(page, "SELECT", 1, 240)
    time.sleep(1.2)
    pulse(page, "SELECT", 1, 240)
    time.sleep(3.8)
    for _ in range(10):
        st_cur = get_st(page)
        if st_cur.get("inRequiemModal") or st_cur.get("inLander"):
            break
        pulse(page, "SELECT", 1, 240)
        time.sleep(0.7)

    wait_for(page, "s => s.inRequiemModal === true || s.inLander === true", 20000)
    if get_st(page).get("inRequiemModal"):
        log("  Requiem vs. Strip-Mine modal active — holding 5.5s for viewer, then choosing [1] Record Black-Box Requiem!")
        time.sleep(5.5)
        pulse(page, "SELECT", 1, 240)
        time.sleep(4.5)
    if get_st(page).get("inLander"):
        page.evaluate("() => window.__uqmTest.landerTakeoff()")
        time.sleep(2.0)
    exit_orbit_to_ip(page)
    time.sleep(1.5)


def ep4_s2_mirror(page, port, rec):
    """Low-Echo Stealth-Hull Parley with Your Mirror Flagship at Alpha Plumbline -> Interlude IV (The Mirror Keel)!"""
    log("=== EP4 S2: Calm Mirror Paradox at Alpha Plumbline & Interlude IV ===")
    layout = boot_engine(page, port, chapter=4, skip_intro=True, enter_ip=True)
    page.evaluate(f"() => window.__uqmTest.setPd5Flag({PD5_INTERLUDE_4}, 1)")
    page.evaluate(f"() => window.__uqmTest.setPd8Flag({ALL_5_CLUES | PD11_TAALO_MET | PD11_TAALO_URQUAN_HEALED}, 1)")
    page.evaluate("() => window.__uqmTest.equipStealthKit()")
    time.sleep(0.4)
    rec.start(page, layout)
    time.sleep(0.8)

    log("  Approaching Alpha Plumbline (Shadow Spire -> Mirror Flagship)...")
    st_ap = warp_plot(page, 29, watch_auto_interlude=False)
    page.evaluate(f"() => window.__uqmTest.orbitWorld({st_ap.get('plotPlanet', 0)}, {st_ap.get('plotMoon', -1)})")
    st_mir = wait_comm_full(page, read_pause_s=2.5)
    # Walk through the full calm Stealth-Hull revelation & synchronize the Mirror Wingman (+ Under-Space 500.0:540.0 bearing)!
    for _ in range(4):
        if not get_st(page).get("inComm") or not get_st(page).get("responses"):
            break
        ok, st_mir = pick_matching(
            page,
            ["mirror", "footprint", "sync", "stand", "taalo", "steal", "loop", "who are"],
            fallback_idx=0,
            read_pause_s=2.4,
        )
        if not ok:
            break
    exit_comm_naturally(page)
    time.sleep(5.5)  # Hold Mirror parley completion report if displayed
    for _ in range(4):
        if get_st(page).get("inIpFlight"):
            break
        pulse(page, "SELECT", 1, 220)
        time.sleep(0.5)
    time.sleep(1.0)
    # Now play Interlude IV AFTER the Mirror reveal (zero premature spoiler)!
    watch_interlude_full(page, 4)
    time.sleep(1.2)


def ep4_s3_vaelorr(page, port, rec):
    """Interlude V (Descent into Under-Space) -> Amber Sanctuary -> Archon Vael-Orr (Last Living Precursor) + Gossip."""
    log("=== EP4 S3: Interlude V & Archon Vael-Orr (Last Living Precursor) ===")
    layout = boot_engine(page, port, chapter=4, skip_intro=True, enter_ip=True)
    page.evaluate(f"() => window.__uqmTest.setPd5Flag({PD5_INTERLUDE_4}, 1)")
    page.evaluate(f"() => window.__uqmTest.setPd8Flag({ALL_5_CLUES | PD11_MIRROR_ALLIED | PD11_TAALO_MET | PD11_TAALO_URQUAN_HEALED}, 1)")
    rec.start(page, layout)
    time.sleep(0.8)

    watch_interlude_full(page, 5)
    time.sleep(1.5)

    log("  Hailing Archon Vael-Orr in Under-Space Amber Sanctuary...")
    page.evaluate("() => { window.__uqmTest.hailPrecursor().catch(() => {}); }")
    t_wait = time.time()
    while time.time() - t_wait < 6.0:
        if get_st(page).get("inComm"):
            break
        time.sleep(0.3)
    if not get_st(page).get("inComm"):
        log("  Retrying hailPrecursor after post-interlude settle...")
        page.evaluate("() => { window.__uqmTest.hailPrecursor().catch(() => {}); }")
    st_v = wait_comm_full(page, read_pause_s=2.4)
    pick_matching(page, ["precursor", "hinge", "stillness", "why", "250", "origin"], fallback_idx=0)
    pick_matching(page, ["anchor", "accord", "heart", "tether", "how", "mirror"], fallback_idx=1 if len(st_v.get("responses") or []) > 1 else 0)
    ask_gossip_topics(page, count=2)
    exit_comm_naturally(page)
    time.sleep(1.5)


def ep4_s4_undertow_mirror(page, port, rec):
    """v0.32 11-Node Under-Space: Undertow Toll-Court (Magistrate Vero & Concord Precedent), Drowned Fifth Lamp & The Amber Graveyard Mirror Vigil!"""
    log("=== EP4 S4: Undertow Toll-Court (Magistrate Vero), Drowned Fifth Lamp & Amber Graveyard Mirror Vigil ===")
    all_interludes = (1 << 21) | (1 << 22) | (1 << 23) | PD5_INTERLUDE_4 | PD5_INTERLUDE_5
    layout = boot_engine(page, port, chapter=4, skip_intro=True, enter_ip=True)
    page.evaluate(f"() => window.__uqmTest.setPd5Flag({PD5_CLUE_RELAY_LOG | PD5_JAMMER_DECODED | all_interludes}, 1)")
    page.evaluate(f"() => window.__uqmTest.setPd8Flag({FULL_ACCORD_PD8}, 1)")
    page.evaluate("() => window.__uqmTest.completeAllTrails(1)")  # Unlocks Concord Five-Lamp Charter Precedent!
    page.evaluate("() => window.__uqmTest.setResources(5000, 15000)")
    time.sleep(0.4)
    rec.start(page, layout)
    time.sleep(0.8)

    # 1. Fly north in live Under-Space into Undertow Toll-Court (US 368.0 : 492.0) -> Magistrate Vero!
    log("  Flying into Undertow Toll-Court (US 368.0 : 492.0 -> Magistrate Vero)...")
    page.evaluate("() => { window.__uqmTest.warpStar(3680, 4904, 2).catch(() => {}); }")
    wait_for(page, "s => s.inUnderSpace === true", 20000)
    time.sleep(1.4)
    page.keyboard.down("ArrowUp")
    try:
        wait_for(page, "s => s.inEncounter || s.inComm", 15000)
    except Exception:
        page.evaluate("() => { window.__uqmTest.startSkirmish(7, 99).catch(() => {}); }")
    finally:
        page.keyboard.up("ArrowUp")
    wait_comm_full(page, read_pause_s=2.2)
    pick_matching(page, ["address magistrate vero"], fallback_idx=0)
    pick_matching(page, ["caretaker laleel", "what is the undertow"], fallback_idx=0)
    pick_matching(page, ["return to the tribunal"], fallback_idx=-1)
    pick_matching(page, ["concord five-lamp charter precedent", "dimensional easement"], fallback_idx=0)
    exit_comm_naturally(page)
    time.sleep(1.0)

    # 2. Fly north in live Under-Space into Drowned Fifth Lamp (US 628.0 : 496.0)!
    log("  Recovering Drowned Fifth Lamp (US 628.0 : 496.0)...")
    page.evaluate("() => { window.__uqmTest.warpStar(6280, 4944, 2).catch(() => {}); }")
    wait_for(page, "s => s.inUnderSpace === true", 15000)
    time.sleep(1.0)
    page.keyboard.down("ArrowUp")
    time.sleep(2.4)
    page.keyboard.up("ArrowUp")
    time.sleep(2.6)

    # 3. Fly north in live Under-Space into The Amber Graveyard (US 384.0 : 576.0) -> Mirror Bridge Vigil!
    log("  Entering The Amber Graveyard (US 384.0 : 576.0 -> Mirror Captain Vigil)...")
    page.evaluate("() => { window.__uqmTest.warpStar(3840, 5744, 2).catch(() => {}); }")
    wait_for(page, "s => s.inUnderSpace === true", 15000)
    time.sleep(1.0)
    page.keyboard.down("ArrowUp")
    try:
        wait_for(page, "s => s.inComm || s.inEncounter", 12000)
    except Exception:
        page.evaluate("() => { window.__uqmTest.startSkirmish(8, 99).catch(() => {}); }")
    finally:
        page.keyboard.up("ArrowUp")
    wait_comm_full(page, read_pause_s=2.4)
    pick_matching(page, ["first timeline", "what really broke"], fallback_idx=0)
    pick_matching(page, ["anchor math", "vael-orr", "laleel"], fallback_idx=0)
    exit_comm_naturally(page)
    time.sleep(1.2)


def ep4_s5_tethers(page, port, rec):
    """Under-Space StarMap & 5/5 F Footprints Log -> Abyssal Tether Encounter with Live Mirror Wingman Radio Bark!"""
    log("=== EP4 S5: Under-Space StarMap, 5/5 F Log & Abyssal Tether + Mirror Wingman ===")
    layout = boot_engine(page, port, chapter=5, skip_intro=True, enter_ip=False)
    page.evaluate(f"() => window.__uqmTest.setPd8Flag({FULL_ACCORD_PD8}, 1)")
    page.evaluate(f"() => window.__uqmTest.setPd5Flag({PD5_CLUE_RELAY_LOG | PD5_JAMMER_DECODED}, 1)")
    time.sleep(0.4)
    rec.start(page, layout)
    time.sleep(1.2)

    # Menu is already at STARMAP in chapter 5: press SELECT to open Under-Space StarMap & completed 5/5 F Log!
    pulse(page, "SELECT", 1, 220)
    time.sleep(3.8)
    page.keyboard.press("f")
    time.sleep(6.5)
    page.keyboard.press("Escape")
    time.sleep(0.6)
    page.keyboard.press("Escape")
    time.sleep(0.8)

    # Select NAVIGATE (DOWN x3 + SELECT) to enter live Under-Space flight!
    pulse(page, "DOWN", 3, 200)
    time.sleep(0.3)
    pulse(page, "SELECT", 1, 240)
    time.sleep(2.2)

    # Launch Abyssal Tether #1 -> hear live Mirror Wingman radio bark & Tether confrontation!
    log("  Launching Under-Space Abyssal Tether #1 (Mirror Wingman live bark)...")
    page.evaluate("() => { window.__uqmTest.startTether(1).catch(() => {}); }")
    st_t = wait_comm_full(page, read_pause_s=2.4, max_s=60.0)
    if st_t.get("inComm") and st_t.get("responses"):
        choose_full(page, 0, read_pause_s=2.2, max_s=60.0)
    exit_comm_naturally(page, max_s=20.0)
    # Wait briefly for Tether battle to open and show ~12s of Tether combat!
    t0 = time.time()
    while time.time() - t0 < 8.0:
        if get_st(page).get("inBattle"):
            break
        time.sleep(0.3)
    if get_st(page).get("inBattle"):
        log("  In Abyssal Tether combat — recording 12s of live Under-Space battle!")
        page.keyboard.down("ArrowUp")
        page.keyboard.down("Space")
        time.sleep(6.0)
        page.keyboard.down("ArrowLeft")
        time.sleep(3.5)
        page.keyboard.up("ArrowLeft")
        page.keyboard.press("Shift")
        time.sleep(3.0)
        page.keyboard.up("Space")
        page.keyboard.up("ArrowUp")
    time.sleep(1.5)


# =============================================================================
# EPISODE 5 — THE TRUE THRESHOLD HEART & ALL 4 EARNED ENDINGS
# =============================================================================

def ep5_s1_heart(page, port, rec):
    """The True Threshold Heart — Face-to-Face Parley with The Voice of the Stillness -> All 4 Philosophies -> Precursor Accord!"""
    log("=== EP5 S1: True Threshold Heart (Face-to-Face Stillness Parley & All 4 Philosophies) ===")
    # Boot chapter 4 (AY 51725 synced + upgraded flagship, zero Under-Space Orz patrols) & suppress all interludes!
    all_interludes = (1 << 21) | (1 << 22) | (1 << 23) | PD5_INTERLUDE_4 | PD5_INTERLUDE_5
    layout = boot_engine(page, port, chapter=4, skip_intro=True, enter_ip=True)
    page.evaluate(f"() => window.__uqmTest.setPd8Flag({FULL_ACCORD_PD8}, 1)")
    page.evaluate(f"() => window.__uqmTest.setPd5Flag({PD5_CLUE_RELAY_LOG | PD5_JAMMER_DECODED | all_interludes}, 1)")
    page.evaluate("() => window.__uqmTest.completeAllTrails(0)")
    page.evaluate("() => window.__uqmTest.advanceSilence(-2)")  # Moral Clock = 2 (<= 6 so Accord is unlocked!)
    page.evaluate("() => window.__uqmTest.setEnding(4)")
    time.sleep(0.4)
    rec.start(page, layout)
    time.sleep(1.0)

    log("  Opening True Threshold Heart face-to-face Stillness parley...")
    page.evaluate("() => { window.__uqmTest.startHeartFinale().catch(() => {}); }")
    st_h = wait_comm_full(page, read_pause_s=4.0, max_s=95.0)
    resps = st_h.get("responses") or []
    log(f"  True Heart initial responses (mask={st_h.get('unlockedEndingsMask')}): {resps}")

    # First ask The Voice of the Stillness why it tries to hush two halves of the galaxy!
    ask_q = next((r for r in resps if "ask the voice" in r.lower() or "why hush" in r.lower()), None)
    if ask_q is not None:
        log(f"  Asking philosophical question at the True Heart: {ask_q!r}")
        st_h = choose_full(page, ask_q, read_pause_s=4.0, max_s=95.0)
        resps = st_h.get("responses") or []

    acc = next((r for r in resps if "accord" in r.lower() or "precursor" in r.lower() or "vael" in r.lower()), resps[0] if resps else 0)
    choose_full(page, acc, read_pause_s=2.0, max_s=95.0)
    # Wait for the Heart's lock-in voice track to finish cleanly
    finish_t = time.time()
    while time.time() - finish_t < 40.0:
        if not get_st(page).get("inComm"):
            break
        time.sleep(0.4)
    time.sleep(1.5)


def _record_ending_cutscene(page, port, rec, ending_id: int, label: str):
    """Helper to record the FULL Ending Cutscene slides + 3-Page Dynamic Prose & Ledger Epilogue for Ending 1..4."""
    log(f"=== Recording Ending {ending_id}: {label} ===")
    all_interludes = (1 << 21) | (1 << 22) | (1 << 23) | PD5_INTERLUDE_4 | PD5_INTERLUDE_5
    layout = boot_engine(page, port, chapter=4, skip_intro=True, enter_ip=True)
    page.evaluate(f"() => window.__uqmTest.setPd8Flag({FULL_ACCORD_PD8}, 1)")
    page.evaluate(f"() => window.__uqmTest.setPd5Flag({PD5_CLUE_RELAY_LOG | PD5_JAMMER_DECODED | all_interludes}, 1)")
    page.evaluate("() => window.__uqmTest.completeAllTrails(0)")
    page.evaluate("() => window.__uqmTest.advanceSilence(-2)")
    page.evaluate(f"() => window.__uqmTest.setEnding({ending_id})")
    time.sleep(0.4)
    rec.start(page, layout)
    time.sleep(0.5)
    page.mouse.click(640, 480)
    time.sleep(0.2)
    page.evaluate("() => { window.__uqmTest.setPd5Flag(0, 99).catch(() => {}); }")
    t0 = time.time()
    saw_slides = False
    last_log = 0.0
    while time.time() - t0 < 105.0:
        st = get_st(page)
        ai = int(st.get("activeInterlude") or 0)
        elapsed = time.time() - t0
        if 100 <= ai < 120 and not saw_slides:
            saw_slides = True
            log(f"  Playing {label} Slides (activeInterlude={ai}) at +{elapsed:.1f}s")
        if ai >= 121:
            log(f"  Reached Dynamic Epilogue Page 1/3 (activeInterlude={ai}) at +{elapsed:.1f}s")
            break
        if elapsed - last_log >= 15.0:
            last_log = elapsed
            log(f"    [slide progress] +{elapsed:.1f}s ai={ai} act={st.get('activity')}")
        time.sleep(0.5)

    # Flip across all 3 pages of the v0.32 Narrative Prose & Ledger Dynamic Epilogue!
    time.sleep(8.5)
    page.evaluate("() => { window.__uqmTest.pulseMenu('RIGHT', 1, 200).catch(() => {}); }")
    time.sleep(8.5)
    page.evaluate("() => { window.__uqmTest.pulseMenu('RIGHT', 1, 200).catch(() => {}); }")
    time.sleep(6.5)


def ep5_s2_ending_accord(page, port, rec):
    _record_ending_cutscene(page, port, rec, 4, "The Precursor Accord (Canonical True Ending)")


def ep5_s3_ending_laleel(page, port, rec):
    _record_ending_cutscene(page, port, rec, 1, "Alternate Ending I — Caretaker Laleel's Seal")


def ep5_s4_ending_krag(page, port, rec):
    _record_ending_cutscene(page, port, rec, 2, "Alternate Ending II — Krag's Controlled Bleed-Off")


def ep5_s5_ending_static(page, port, rec):
    _record_ending_cutscene(page, port, rec, 3, "Alternate Ending III — Static Cult's Lullaby")


# =============================================================================
# SERIES MANIFEST & SLATE / STITCH PIPELINE
# =============================================================================

SCENES: dict[str, tuple[str, str, callable]] = {
    # Episode 1
    "ep1_s1_intro": ("PROLOGUE — THE CRATERIS TWIN RIFT", "Five Earth Years After the Sa-Matra · Opening Intro Cutscene & Original Score", ep1_s1_intro),
    "ep1_s2_lantern": ("THE LANTERN WAYSTATION", "Sapphire Lantern Prime · Blank 5-Page Journal · Cryptic Laleel (AY 51725) · Cracked Bays & Trade Lead", ep1_s2_lantern),
    "ep1_s3_clench": ("INTERLUDE I & QUIET RIM", "Into the Pale Drift · Scout Clench's Stowaway Pod · Mirror Clue #1 & Gossip", ep1_s3_clench),
    "ep1_s4_krell": ("TRADER KRELL & BARTER CHARTER", "Melnorme Directorate · 7-Hub Frontier Barter Charter · Commodity Sale · Blueprints & Rumors", ep1_s4_krell),
    "ep1_s5_barter": ("DRIFT BARTER & ALIEN PRECURSOR TECH", "Diamond Filament Harvest · Cargo Buyer Banners · 5:TRADE [T] 11 Schematics · Vance Barter & Hull-Patch", ep1_s5_barter),
    # Episode 2
    "ep2_s1_krag": ("INTERLUDE II & FACTOR KRAG", "The Siphon Dispute · Korrak Prime Docks · Mineral Barter & Audit Truth", ep2_s1_krag),
    "ep2_s2_static": ("ARCH-SCRAMBLER NULL-NINE", "Peacefully Decoding the White-Noise Jammer · Three Centuries Since the First Hush", ep2_s2_static),
    "ep2_s3_veshari": ("THE VESHARI BELL-SPIRE", "Cantor Sola · The Broken Tuning Matrix · Harmony Against the Frost", ep2_s3_veshari),
    "ep2_s4_vance": ("CHIEF VANCE & ANDROSYNTH ECHOES", "First-Hush Black-Box Detective Arc · Faraday Chamber Zero & Abyssal Siphon", ep2_s4_vance),
    "ep2_s5_trails": ("FRONTIER LORE TRAILS", "Gamma Braidstar (Fifth Lamp) · Brightdoor (Crashed Skiff + Scout Lira) · Beta Blueflash (Clue #4)", ep2_s5_trails),
    "ep2_s6_wonders": ("RARE WONDERS & ARCHIVES READER", "Page 4 Archives Log Reader · Prism-Diamond & Obsidian Black Storms · Fresh Chassis Spine", ep2_s6_wonders),
    "ep2_s7_living_frontier": ("THE LIVING FRONTIER & TWO BELLS", "Hearth-Elder Mara · Captain Rask · Exile Master Vex & The Two-Bells Standing Wave", ep2_s7_living_frontier),
    # Episode 3
    "ep3_s1_quasispace": ("INTERLUDE III & FALAYALARALFALI", "Below QuasiSpace · Live Emerald QuasiSpace Flight · The Arilou Watchers", ep3_s1_quasispace),
    "ep3_s2_lattice_orz": ("LATTICE ARCHITECTS & ORZ PHASE KEY", "Delta Lattice Forge · Alpha Ephemeris 'Double Camper' & Orz Phase Key", ep3_s2_lattice_orz),
    "ep3_s3_taalo_penitents": ("ETA EPHEMERIS — TAALO & PENITENTS", "Stone-Speaker Korrath · Taalo Resonance Stone · Alpha Plumbline Cordon", ep3_s3_taalo_penitents),
    "ep3_s4_cunning": ("LIBERATING HUSHED CUNNING", "Shattering the Frost-Veil · Rekindling the Green Sun · Rhyming Mycelid Chorus", ep3_s4_cunning),
    "ep3_s5_combat": ("FRONTIER FLEETS & HD SPACE COMBAT", "30 FPS MegaMod HD Live Battles · Undertow Arbiter Galleon & Stillness Void-Shard", ep3_s5_combat),
    # Episode 4
    "ep4_s1_requiems": ("DIMMED-STAR REQUIEMS & ELDER MARA", "Dimmed-Star Ice-Shelf Hail · Glitched Orbital Scan · Preserving a Darkened World's Song", ep4_s1_requiems),
    "ep4_s2_mirror": ("ALPHA PLUMBLINE & INTERLUDE IV", "Stealth-Hull Parley with Your Future Mirror Self · Mirror Link & Bearing 500.0 : 540.0", ep4_s2_mirror),
    "ep4_s3_vaelorr": ("INTERLUDE V & ARCHON VAEL-ORR", "Descent into Under-Space · The Last Living Precursor & The 250,000-Year Hinge", ep4_s3_vaelorr),
    "ep4_s4_undertow_mirror": ("UNDERTOW COURT & AMBER GRAVEYARD", "Magistrate Vero · Drowned Fifth Lamp · Mirror Captain Vigil Over Loop-One Wrecks", ep4_s4_undertow_mirror),
    "ep4_s5_tethers": ("11-NODE UNDER-SPACE & TETHERS", "11-Node Under-Space StarMap · 5/5 F Footprints Log · Mirror Wingman Radio Bark", ep4_s5_tethers),
    # Episode 5
    "ep5_s1_heart": ("THE TRUE THRESHOLD HEART", "Face-to-Face Parley with The Voice of the Stillness · All Four Earned Philosophies", ep5_s1_heart),
    "ep5_s2_ending_accord": ("TRUE ENDING — THE PRECURSOR ACCORD", "3-Page Narrative Prose & Ledger Epilogue · Mirror Anchor · Vael-Orr Freed", ep5_s2_ending_accord),
    "ep5_s3_ending_laleel": ("ALTERNATE ENDING I — LALEEL'S SEAL", "3-Page Narrative Prose & Ledger Epilogue · The Drift Saved at the Cost of Home", ep5_s3_ending_laleel),
    "ep5_s4_ending_krag": ("ALTERNATE ENDING II — KRAG'S BLEED-OFF", "3-Page Narrative Prose & Ledger Epilogue · A Loud Tariffed Bridge Back to Sol", ep5_s4_ending_krag),
    "ep5_s5_ending_static": ("ALTERNATE ENDING III — STATIC LULLABY", "3-Page Narrative Prose & Ledger Epilogue · A Dreaming Truce with Below", ep5_s5_ending_static),
}

EPISODES: dict[int, dict] = {
    1: {
        "slug": "Ep1_Through_the_Pale_Door",
        "title": "EPISODE 1 — THROUGH THE PALE DOOR",
        "subtitle": "Opening Cutscene · Lantern & Laleel · Clench · Krell's 7-Hub Barter Charter · 5:TRADE & Vance Tech",
        "scenes": ["ep1_s1_intro", "ep1_s2_lantern", "ep1_s3_clench", "ep1_s4_krell", "ep1_s5_barter"],
    },
    2: {
        "slug": "Ep2_The_Siphon_and_the_Frontier",
        "title": "EPISODE 2 — THE SIPHON & THE LIVING FRONTIER",
        "subtitle": "Krag · Null-Nine · Cantor Sola · Vance · Lore Trails · Wonders · Mara, Rask & Two Bells",
        "scenes": ["ep2_s1_krag", "ep2_s2_static", "ep2_s3_veshari", "ep2_s4_vance", "ep2_s5_trails", "ep2_s6_wonders", "ep2_s7_living_frontier"],
    },
    3: {
        "slug": "Ep3_Above_and_Between",
        "title": "EPISODE 3 — ABOVE & BETWEEN",
        "subtitle": "QuasiSpace · Lattice & Orz Phase Key · Taalo & Penitent Cordon · Freeing Cunning · Arbiter HD Combat",
        "scenes": ["ep3_s1_quasispace", "ep3_s2_lattice_orz", "ep3_s3_taalo_penitents", "ep3_s4_cunning", "ep3_s5_combat"],
    },
    4: {
        "slug": "Ep4_The_Mirror_and_Under_Space",
        "title": "EPISODE 4 — THE MIRROR & 11-NODE UNDER-SPACE",
        "subtitle": "Dimmed-Star Mara & Requiems · Mirror Parley · Vael-Orr · Undertow Court & Amber Graveyard · Tethers",
        "scenes": ["ep4_s1_requiems", "ep4_s2_mirror", "ep4_s3_vaelorr", "ep4_s4_undertow_mirror", "ep4_s5_tethers"],
    },
    5: {
        "slug": "Ep5_The_True_Heart_and_All_4_Endings",
        "title": "EPISODE 5 — THE TRUE HEART & ALL 4 ENDINGS",
        "subtitle": "Face-to-Face Stillness Heart Parley · Precursor Accord · Laleel's Seal · Krag's Bleed-Off · Static Lullaby",
        "scenes": ["ep5_s1_heart", "ep5_s2_ending_accord", "ep5_s3_ending_laleel", "ep5_s4_ending_krag", "ep5_s5_ending_static"],
    },
}


def make_slate_mp4(tag_id: str, header: str, title: str, subtitle: str, out_path: Path, dur_s: float = 3.0):
    SLATES_DIR.mkdir(parents=True, exist_ok=True)
    W, H = 1280, 960
    im = Image.new("RGB", (W, H), (6, 11, 20))
    d = ImageDraw.Draw(im)

    def lf(name, sz):
        for p in (f"/usr/share/fonts/truetype/dejavu/{name}", f"/usr/share/fonts/TTF/{name}"):
            if Path(p).exists():
                return ImageFont.truetype(p, sz)
        return ImageFont.load_default()

    d.rectangle([36, 36, W - 36, H - 36], outline=(98, 223, 208), width=3)
    d.rectangle([48, 48, W - 48, H - 48], outline=(34, 86, 112), width=1)
    f_tag = lf("DejaVuSansMono-Bold.ttf", 21)
    f_t = lf("DejaVuSans-Bold.ttf", 44)
    f_s = lf("DejaVuSans.ttf", 22)
    f_f = lf("DejaVuSansMono.ttf", 17)
    d.text((W // 2, 305), header, font=f_tag, fill=(98, 223, 208), anchor="mm")
    d.text((W // 2, 430), title, font=f_t, fill=(255, 255, 255), anchor="mm")
    d.text((W // 2, 520), subtitle, font=f_s, fill=(244, 198, 92), anchor="mm")
    d.text((W // 2, 690), "FULL-STORY LIVE GAMEPLAY · 30 FPS MEGAMOD HD · ORIGINAL SCORE & 100% VOICED 24-ROLE AI PACK", font=f_f, fill=(148, 163, 184), anchor="mm")
    png_p = SLATES_DIR / f"{tag_id}.png"
    im.save(png_p)
    subprocess.run(
        [
            "ffmpeg", "-y", "-loop", "1", "-t", f"{dur_s:.1f}", "-i", str(png_p),
            "-f", "lavfi", "-t", f"{dur_s:.1f}", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
            "-c:v", "libx264", "-r", "30", "-pix_fmt", "yuv420p", "-crf", "20",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            str(out_path),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def episode_output_path(ep_num: int) -> Path:
    slug = EPISODES[ep_num]["slug"]
    return Path(f"/tmp/Pale_Door_v0_33_{slug}_{DATE_STAMP}.mp4")


def stitch_episode(ep_num: int) -> tuple[Path, dict]:
    ep = EPISODES[ep_num]
    parts: list[Path] = []
    ep_slate = SLATES_DIR / f"ep_{ep_num}_title.mp4"
    make_slate_mp4(
        f"ep_{ep_num}_title",
        f"UQM: BEYOND THE PALE DOOR  ·  V0.33  ·  FULL-STORY SERIES ({ep_num}/5)",
        ep["title"],
        ep["subtitle"],
        ep_slate,
        dur_s=3.5,
    )
    parts.append(ep_slate)

    for sid in ep["scenes"]:
        title, sub, _ = SCENES[sid]
        sc_slate = SLATES_DIR / f"scene_{sid}.mp4"
        make_slate_mp4(
            f"scene_{sid}",
            f"EPISODE {ep_num}  ·  BEYOND THE PALE DOOR V0.33  ·  MEGAMOD HD",
            title,
            sub,
            sc_slate,
            dur_s=2.6,
        )
        sc_mp4 = SCENES_DIR / f"{sid}.mp4"
        if not sc_mp4.exists() or sc_mp4.stat().st_size < 10000:
            raise RuntimeError(f"Missing scene recording: {sc_mp4}")
        parts.append(sc_slate)
        parts.append(sc_mp4)

    concat_txt = WORK_DIR / f"concat_ep{ep_num}.txt"
    with concat_txt.open("w") as f:
        for p in parts:
            f.write(f"file '{p}'\n")

    out_mp4 = episode_output_path(ep_num)
    log(f"Stitching Episode {ep_num} ({len(parts)} parts) -> {out_mp4} ...")
    subprocess.run(
        [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
            "-c", "copy", "-movflags", "+faststart", str(out_mp4),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    stats = audit_clip(out_mp4)
    log(f"=== EPISODE {ep_num} COMPLETE: {out_mp4} -> {json.dumps(stats)} ===")
    return out_mp4, stats


def stitch_full_movie() -> tuple[Path, dict]:
    parts = [episode_output_path(n) for n in (1, 2, 3, 4, 5)]
    for p in parts:
        if not p.exists():
            raise RuntimeError(f"Missing episode MP4: {p}")
    concat_txt = WORK_DIR / "concat_full_movie.txt"
    with concat_txt.open("w") as f:
        for p in parts:
            f.write(f"file '{p}'\n")
    out_mp4 = Path(f"/tmp/Pale_Door_v0_33_Complete_Full_Story_Movie_{DATE_STAMP}.mp4")
    log(f"Stitching all 5 episodes -> {out_mp4} ...")
    subprocess.run(
        [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
            "-c", "copy", "-movflags", "+faststart", str(out_mp4),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    stats = audit_clip(out_mp4)
    log(f"=== COMPLETE FULL-STORY MOVIE READY: {out_mp4} -> {json.dumps(stats)} ===")
    return out_mp4, stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", type=int, choices=[1, 2, 3, 4, 5], help="Record missing scenes & stitch Episode N")
    ap.add_argument("--scene", type=str, help="Record a single scene ID")
    ap.add_argument("--stitch-ep", type=int, choices=[1, 2, 3, 4, 5], help="Only stitch Episode N from cached scenes")
    ap.add_argument("--stitch-movie", action="store_true", help="Stitch all 5 episodes into one full movie MP4")
    ap.add_argument("--force", action="store_true", help="Re-record scenes even if already cached")
    ap.add_argument("--port", type=int, default=DEFAULT_PORT)
    args = ap.parse_args()

    if args.stitch_movie:
        stitch_full_movie()
        return

    if args.stitch_ep:
        stitch_episode(args.stitch_ep)
        return

    if args.scene:
        if args.scene not in SCENES:
            raise SystemExit(f"Unknown scene: {args.scene}. Valid: {', '.join(SCENES)}")
        _, _, fn = SCENES[args.scene]
        run_scene(args.scene, fn, args.port)
        return

    if args.episode:
        ep = EPISODES[args.episode]
        summary = {}
        for sid in ep["scenes"]:
            sc_mp4 = SCENES_DIR / f"{sid}.mp4"
            if sc_mp4.exists() and sc_mp4.stat().st_size > 100000 and not args.force:
                log(f"Skipping already recorded scene {sid} ({sc_mp4.stat().st_size // 1024} KB)")
                summary[sid] = audit_clip(sc_mp4)
            else:
                _, _, fn = SCENES[sid]
                summary[sid] = run_scene(sid, fn, args.port)
        log(f"EPISODE {args.episode} SCENE SUMMARY:")
        for k, v in summary.items():
            log(f"  {k}: {json.dumps(v)}")
        stitch_episode(args.episode)
        return

    ap.print_help()


if __name__ == "__main__":
    main()
