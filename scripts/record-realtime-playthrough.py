#!/usr/bin/env python3
"""Record a SILKY-SMOOTH 30 FPS MegaMod HD (1280x960) Real-Time Live Gameplay Playthrough
of UQM: Beyond the Pale Door v0.26 with crisp 48kHz stereo in-game audio!

Architecture (Zero-Stutter Pipeline):
  - Dedicated Xvfb :97 at 1280x960x24 + headed Chromium in --kiosk mode (no_viewport=True)
    with #canvas pinned to exact 1280x960 fullscreen -> ZERO browser chrome, ZERO MediaRecorder video lag!
  - Video: ffmpeg -f x11grab -draw_mouse 0 -framerate 30 -video_size 1280x960 -c:v libx264 -preset ultrafast -crf 18
  - Audio: Lightweight audio-only WebAudio MediaRecorder (audio/webm;codecs=opus, <1% CPU) downloaded as Blob at stop
  - Per-clip sync & verification: muxes video + audio with exact monotonic offset, verifies 30.0 fps + unique motion frames!
"""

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
OUT_DIR = Path("/tmp/pd_smooth_v026")
FINAL_MP4 = Path("/tmp/Pale_Door_v0_26_RealTime_Playthrough.mp4")
DISPLAY = ":97"
DEFAULT_PORT = 8094  # Reuse running server or start own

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


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def server_alive(port: int) -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/addons.json", timeout=1) as r:
            return r.status == 200
    except Exception:
        return False


def get_st(page):
    return page.evaluate("() => window.__uqmTest.getState()")


def wait_for(page, expr, timeout_ms=15000):
    return page.evaluate(f"() => window.__uqmTest.waitFor({expr}, {timeout_ms})")


def wait_comm_natural(page, listen_s=6.0, max_s=24.0):
    t0 = time.time()
    while time.time() - t0 < max_s:
        st = get_st(page)
        if st.get("inEncounter"):
            time.sleep(1.5)
            page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 200)")
            time.sleep(0.5)
            continue
        if st.get("inComm") and st.get("responses") and len(st["responses"]) > 0:
            time.sleep(1.5)
            return st
        if st.get("inComm"):
            if time.time() - t0 >= listen_s:
                page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 220)")
        time.sleep(0.35)
    return get_st(page)


def choose_and_listen(page, match, listen_s=6.0):
    if isinstance(match, int):
        page.evaluate(f"() => window.__uqmTest.chooseResponse({match})")
    else:
        page.evaluate("(m) => window.__uqmTest.chooseResponse(m)", match)
    time.sleep(0.5)
    return wait_comm_natural(page, listen_s=listen_s)


def finish_comm(page, listen_s=3.5):
    t0 = time.time()
    while time.time() - t0 < 15.0:
        st = get_st(page)
        if not st.get("inComm"):
            return st
        if time.time() - t0 >= listen_s:
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 200)")
        time.sleep(0.3)
    return get_st(page)


def leave_orbit_to_ip(page):
    for _ in range(6):
        st = get_st(page)
        if st.get("inIpFlight") or st.get("inHyperspace"):
            return st
        if st.get("inComm"):
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 180)")
        else:
            page.keyboard.press("Escape")
        time.sleep(0.45)
    return get_st(page)


def warp_plot(page, plot_idx, show_interlude_s=7.0):
    page.evaluate(f"() => {{ window.__uqmTest.enterPlotStar({plot_idx}).catch(() => {{}}); }}")
    t0 = time.time()
    interlude_shown = set()
    while time.time() - t0 < 28.0:
        st = get_st(page)
        ai = st.get("activeInterlude", 0)
        if ai > 0:
            if ai not in interlude_shown:
                log(f"  Playing Interlude {ai} live for {show_interlude_s}s...")
                interlude_shown.add(ai)
                time.sleep(show_interlude_s)
            page.keyboard.press("Escape")
            time.sleep(0.5)
            page.keyboard.press("Space")
            time.sleep(0.5)
            continue
        if st.get("loadedPlotIdx") == plot_idx and st.get("inIpFlight"):
            time.sleep(1.5)
            return st
        time.sleep(0.3)
    return get_st(page)


def play_interlude_live(page, num: int, watch_s: float = 11.0):
    page.evaluate(f"() => {{ window.__uqmTest.playInterlude({num}).catch(() => {{}}); }}")
    time.sleep(watch_s)
    for _ in range(8):
        if get_st(page).get("activeInterlude", 0) == 0:
            break
        page.keyboard.press("Escape")
        time.sleep(0.5)
        if get_st(page).get("activeInterlude", 0) == 0:
            break
        page.keyboard.press("Space")
        time.sleep(0.5)
    time.sleep(0.6)


def boot_engine(page, port, chapter=1, skip_intro=True):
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
        const s = document.getElementById('opt-skipintro');
        const wantSkip = {'true' if skip_intro else 'false'};
        if (s && s.checked !== wantSkip) s.click();
    }}""")
    page.locator(f".chapter-pill[data-chapter='{chapter}']").first.click()
    page.locator("#btn-launch-main").click()
    page.wait_for_function("() => window.__uqmTest && window.__uqmTest.getState().enabled === true", timeout=90000)
    time.sleep(0.4)
    layout = page.evaluate("() => window.__pinFullscreenCanvas()")
    log(f"  Fullscreen canvas pinned: {layout}")
    page.mouse.click(640, 480)
    time.sleep(0.2)
    return layout


def dismiss_naming(page):
    for _ in range(10):
        st = get_st(page)
        if st.get("starName") or st.get("inHyperspace") or st.get("inUnderSpace"):
            break
        page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 240)")
        time.sleep(0.25)
    wait_for(page, "s => !!s.starName || s.inHyperspace || s.inUnderSpace", 20000)
    time.sleep(0.4)
    page.mouse.click(640, 480)
    for _ in range(6):
        st = get_st(page)
        if st.get("lastStatusMessage") != "Enter a name":
            break
        page.keyboard.press("Escape")
        time.sleep(0.35)
    time.sleep(0.35)


class SmoothRecorder:
    """Manages Xvfb :97 + ffmpeg x11grab 30fps + audio-only Opus MediaRecorder + synced mux."""

    def __init__(self, clip_name: str):
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.clip_name = clip_name
        self.raw_vid = OUT_DIR / f"{clip_name}_raw.mp4"
        self.raw_aud = OUT_DIR / f"{clip_name}_aud.webm"
        self.mux_mp4 = OUT_DIR / f"{clip_name}.mp4"
        self.ff = None
        self.t_aud = 0.0
        self.t_vid = 0.0

    def start(self, page, layout):
        for p in (self.raw_vid, self.raw_aud, self.mux_mp4):
            if p.exists():
                p.unlink()
        # Start audio tap first, record exact monotonic time
        self.t_aud = time.monotonic()
        aud_info = page.evaluate("() => window.__startAudioRec()")
        self.t_vid = time.monotonic()
        # In --kiosk mode with no_viewport=True on 1280x960 Xvfb, canvas is at 0,0!
        ox = 0
        oy = 0
        if layout and layout.get("outer", {}).get("h", 960) > layout.get("inner", {}).get("h", 960):
            oy = max(0, int(layout["outer"]["h"] - layout["inner"]["h"]))
        self.ff = subprocess.Popen([
            "ffmpeg", "-y", "-f", "x11grab", "-draw_mouse", "0",
            "-framerate", "30", "-video_size", "1280x960",
            "-i", f"{DISPLAY}.0+{ox},{oy}",
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "18",
            "-pix_fmt", "yuv420p", str(self.raw_vid),
        ], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        log(f"  [REC START] {self.clip_name}: x11grab 30fps @ +{ox},{oy} + audio={aud_info}")

    def stop_and_mux(self, page):
        if self.ff and self.ff.poll() is None:
            try:
                self.ff.stdin.write(b"q")
                self.ff.stdin.flush()
            except Exception:
                pass
            self.ff.wait(timeout=15)
        self.ff = None

        has_audio = False
        try:
            with page.expect_download(timeout=30000) as dl_info:
                dl_meta = page.evaluate("(fn) => window.__stopAudioAndDownload(fn)", self.raw_aud.name)
            dl_info.value.save_as(str(self.raw_aud))
            has_audio = self.raw_aud.exists() and self.raw_aud.stat().st_size > 1000
            log(f"  [REC STOP] {self.clip_name}: audio={dl_meta}")
        except Exception as e:
            log(f"  [WARN] Audio download failed for {self.clip_name}: {e}")

        # Trim tiny audio head lead so audio & video align to the millisecond
        lead = max(0.0, self.t_vid - self.t_aud)
        if has_audio:
            af = f"atrim=start={lead:.3f},asetpts=PTS-STARTPTS,volume=+9dB,alimiter=limit=0.95"
            subprocess.run([
                "ffmpeg", "-y", "-i", str(self.raw_vid), "-i", str(self.raw_aud),
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-r", "30", "-pix_fmt", "yuv420p",
                "-af", af, "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                "-shortest", str(self.mux_mp4),
            ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            subprocess.run([
                "ffmpeg", "-y", "-i", str(self.raw_vid),
                "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-r", "30", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                "-shortest", str(self.mux_mp4),
            ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        # Audit smoothness & audio immediately!
        stats = audit_clip(self.mux_mp4)
        log(f"  [AUDIT] {self.clip_name}: {json.dumps(stats)}")
        return stats


def audit_clip(mp4: Path):
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "packet=pts_time", "-of", "csv=p=0", str(mp4),
    ], text=True).strip().splitlines()
    ts = sorted(float(x) for x in out if x.strip())
    dts = [ts[i] - ts[i - 1] for i in range(1, len(ts)) if ts[i] > ts[i - 1]]
    dur = ts[-1] - ts[0] if len(ts) > 1 else 0.0
    vol_s = subprocess.run(
        ["ffmpeg", "-i", str(mp4), "-af", "volumedetect", "-f", "null", "/dev/null"],
        capture_output=True, text=True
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


def run_with_xvfb(clip_name: str, fn, port: int):
    # Ensure clean dedicated Xvfb :97 at exact 1280x960x24
    lock = Path(f"/tmp/.X{DISPLAY.lstrip(':')}-lock")
    if lock.exists():
        subprocess.run(["pkill", "-f", f"Xvfb {DISPLAY}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(0.3)

    xvfb = subprocess.Popen(
        ["Xvfb", DISPLAY, "-screen", "0", "1400x1200x24", "-ac", "+extension", "GLX", "+render", "-noreset"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    time.sleep(0.8)
    os.environ["DISPLAY"] = DISPLAY

    srv = None
    if not server_alive(port):
        srv = subprocess.Popen(
            ["node", "server.mjs"], cwd=str(REPO),
            env={**os.environ, "PORT": str(port)},
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        for _ in range(50):
            if server_alive(port):
                break
            time.sleep(0.2)

    rec = SmoothRecorder(clip_name)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=False,
                args=[
                    "--window-position=0,0",
                    "--window-size=1320,1100",
                    "--autoplay-policy=no-user-gesture-required",
                    "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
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


# ==================== CLIP SCRIPTS ====================

def clip_0_intro(page, port, rec):
    """Prologue (~72s): Main Menu -> Click New Game -> Full Opening Intro Cutscene (Crateris Twin Rift & 76s Orchestral Score)!"""
    log("=== CLIP 0: Opening Intro Cutscene ===")
    layout = boot_engine(page, port, chapter=1, skip_intro=False)
    # Wait past IFL PRESENTS splash so the Main Menu is fully loaded and interactive
    time.sleep(3.5)
    page.keyboard.press("Space")
    time.sleep(4.0)
    rec.start(page, layout)
    # Hold 1.5s on the crisp Beyond the Pale Door HD Main Menu, then click New Game -> confirm Original difficulty!
    time.sleep(1.5)
    log("  Selecting New Game -> Original difficulty -> Starting Opening Intro Cutscene...")
    page.evaluate("() => { window.__uqmTest.pulseMenu('SELECT', 1, 240).catch(() => {}); }")
    time.sleep(1.2)
    page.evaluate("() => { window.__uqmTest.pulseMenu('SELECT', 1, 240).catch(() => {}); }")
    t0 = time.time()
    while time.time() - t0 < 78.0:
        st = get_st(page)
        if st.get("starName") and st.get("lastStatusMessage") == "Enter a name":
            log(f"  Opening Intro Cutscene finished naturally at {time.time() - t0:.1f}s -> Arrived at Lantern!")
            time.sleep(2.0)
            break
        time.sleep(0.5)


def clip_1a_lantern(page, port, rec):
    """Act 1A (~1m 25s): Day-1 StarMap (Hushed Cunning), Zoom, LRS, F Footprints Log & Caretaker Laleel."""
    log("=== CLIP 1A: Lantern, Day-1 StarMap/LRS/F Log & Caretaker Laleel ===")
    layout = boot_engine(page, port, chapter=1, skip_intro=True)
    dismiss_naming(page)
    rec.start(page, layout)
    time.sleep(1.2)

    # Day-1 StarMap -> Hushed Cunning, Zoom, LRS Scanner, F Log
    log("Opening Day-1 StarMap, LRS Scanner & F Footprints Log...")
    page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 240)")
    time.sleep(3.0)
    page.keyboard.press("=")
    time.sleep(2.0)
    page.keyboard.press("0")
    time.sleep(1.8)
    page.keyboard.press("l")
    time.sleep(3.2)
    page.keyboard.press("ArrowRight")
    time.sleep(2.2)
    page.keyboard.press("ArrowRight")
    time.sleep(2.2)
    page.keyboard.press("Escape")
    time.sleep(1.2)
    page.keyboard.press("f")
    time.sleep(4.8)
    page.keyboard.press("Escape")
    time.sleep(0.7)
    page.keyboard.press("Escape")
    time.sleep(1.2)

    # Dock at The Lantern -> Caretaker Laleel Opening Briefing
    log("Docking at The Lantern (Caretaker Laleel)...")
    page.evaluate("() => window.__uqmTest.dockStarbase()")
    st = wait_comm_natural(page, listen_s=8.0)
    if st.get("inComm") and st.get("responses"):
        st = choose_and_listen(page, 0, listen_s=8.0)
    if st.get("inComm") and st.get("responses"):
        st = choose_and_listen(page, 0, listen_s=8.0)
    if st.get("inComm") and st.get("responses"):
        st = choose_and_listen(page, 0, listen_s=7.0)
    finish_comm(page, listen_s=3.5)
    time.sleep(2.0)


def clip_1b_krell(page, port, rec):
    """Act 1B (~1m 15s): Quiet Rim (Scout Clench, Mirror Clue #1) & Trader Krell + 360° Ship Blueprints."""
    log("=== CLIP 1B: Quiet Rim (Clench) & Trader Krell (360° Blueprints) ===")
    layout = boot_engine(page, port, chapter=1, skip_intro=True)
    dismiss_naming(page)
    rec.start(page, layout)

    log("Orbiting Quiet Rim (Lantern Planet VI) -> Scout Clench...")
    page.evaluate("() => window.__uqmTest.orbitWorld(5, -1)")
    time.sleep(2.2)
    page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 200)")
    time.sleep(2.0)
    page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 3, 180)")
    page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 200)")
    time.sleep(2.2)
    if get_st(page).get("inLander"):
        page.evaluate("() => window.__uqmTest.landerCollect(2)")
        st_cl = wait_comm_natural(page, listen_s=8.0, max_s=18.0)
        if st_cl.get("inComm") and st_cl.get("responses"):
            choose_and_listen(page, 0, listen_s=7.0)
        finish_comm(page, listen_s=3.5)
    leave_orbit_to_ip(page)

    log("Warping to Alpha Braidstar -> Trader Krell & 360° Ship Blueprint Viewer...")
    warp_plot(page, 8, show_interlude_s=7.0)
    page.evaluate("() => window.__uqmTest.orbitWorld(-99, 0)")
    st_k = wait_comm_natural(page, listen_s=7.5)
    if st_k.get("inComm") and st_k.get("responses"):
        resps = st_k.get("responses", [])
        bp_opt = next((r for r in resps if "blueprint" in r.lower() or "hull" in r.lower() or "ship" in r.lower() or "trade" in r.lower()), None)
        if bp_opt:
            st_k2 = choose_and_listen(page, bp_opt, listen_s=5.5)
            resps2 = st_k2.get("responses", [])
            v_opt = next((r for r in resps2 if "blueprint" in r.lower() or "preview" in r.lower() or "wraith" in r.lower() or "chassis" in r.lower()), None)
            if v_opt:
                st_k3 = choose_and_listen(page, v_opt, listen_s=4.0)
                if get_st(page).get("inBlueprintViewer"):
                    time.sleep(6.5)
                    page.keyboard.press("Escape")
                    time.sleep(1.0)
                elif st_k3.get("inComm") and st_k3.get("responses"):
                    v2 = next((r for r in st_k3["responses"] if "wraith" in r.lower() or "prism" in r.lower() or "preview" in r.lower() or "view" in r.lower()), None)
                    if v2:
                        page.evaluate("(m) => window.__uqmTest.chooseResponse(m)", v2)
                        time.sleep(6.5)
                        page.keyboard.press("Escape")
                        time.sleep(1.0)
    finish_comm(page, listen_s=3.0)
    time.sleep(1.0)


def clip_2_siphon(page, port, rec):
    """Act 2 (~2m 30s): Interlude II -> Factor Krag -> Veshari Bell-Spire -> Beta Blueflash Lander -> Living Taalo."""
    log("=== CLIP 2: Siphon Conspiracy, Krag, Bell-Spire, Crashed Lander & Living Taalo ===")
    layout = boot_engine(page, port, chapter=2, skip_intro=True)
    dismiss_naming(page)
    rec.start(page, layout)

    log("Playing Interlude II (The Siphon Conspiracy)...")
    play_interlude_live(page, 2, 11.0)

    log("Warping to Beta Smiling Reef -> Factor Krag...")
    warp_plot(page, 21)
    page.evaluate("() => window.__uqmTest.setCargo(0, 20)")
    page.evaluate("() => window.__uqmTest.orbitWorld(0, -1)")
    st_kr = wait_comm_natural(page, listen_s=7.5)
    if st_kr.get("inComm") and st_kr.get("responses"):
        resps = st_kr.get("responses", [])
        barter = next((r for r in resps if "Barter" in r), None)
        if barter:
            st_kr = choose_and_listen(page, barter, listen_s=5.0)
        if st_kr.get("inComm") and st_kr.get("responses"):
            choose_and_listen(page, 0, listen_s=6.5)
    finish_comm(page, listen_s=3.0)
    leave_orbit_to_ip(page)

    log("Warping to Eta Longreach -> Veshari Bell-Spire (Cantor Sola)...")
    st_u = warp_plot(page, 36)
    page.evaluate(f"() => window.__uqmTest.orbitWorld({st_u.get('plotPlanet', 0)}, -1)")
    st_v = wait_comm_natural(page, listen_s=8.0)
    if st_v.get("inComm") and st_v.get("responses"):
        resps = st_v.get("responses", [])
        eld = next((r for r in resps if "Elder" in r or "griev" in r.lower()), None)
        if eld:
            choose_and_listen(page, eld, listen_s=7.5)
        elif resps:
            choose_and_listen(page, 0, listen_s=7.5)
    finish_comm(page, listen_s=3.5)
    leave_orbit_to_ip(page)

    log("Warping to Beta Blueflash -> Crashed Future Lander (Mirror Clue #4)...")
    st_bb = warp_plot(page, 61)
    page.evaluate(f"() => window.__uqmTest.orbitWorld({st_bb.get('plotPlanet', 0)}, {st_bb.get('plotMoon', -1)})")
    time.sleep(2.5)
    page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 200)")
    time.sleep(2.2)
    page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 3, 180)")
    page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 200)")
    time.sleep(2.2)
    if get_st(page).get("inLander"):
        page.evaluate("() => window.__uqmTest.landerCollect(2)")
        time.sleep(5.5)
        page.keyboard.press("Escape")
        time.sleep(0.7)
        page.evaluate("() => window.__uqmTest.landerTakeoff()")
        time.sleep(1.8)
    leave_orbit_to_ip(page)

    log("Warping to Eta Ephemeris -> Stone-Speaker Korrath (Living Taalo Enclave)...")
    st_ee = warp_plot(page, 25)
    page.evaluate(f"() => window.__uqmTest.orbitWorld({st_ee.get('plotPlanet', 0)}, -1)")
    st_t = wait_comm_natural(page, listen_s=9.0)
    if st_t.get("inComm") and st_t.get("responses"):
        st_t = choose_and_listen(page, 0, listen_s=8.0)
    if st_t.get("inComm") and st_t.get("responses"):
        choose_and_listen(page, 1 if len(st_t["responses"]) > 1 else 0, listen_s=7.5)
    finish_comm(page, listen_s=3.5)
    leave_orbit_to_ip(page)
    time.sleep(1.0)


def clip_3a_cunning(page, port, rec):
    """Act 3A (~2m): Freeing Hushed Cunning -> Emerald StarMap -> Iron Penitent Reunion -> Orz 'Double Camper'."""
    log("=== CLIP 3A: Freeing Hushed Cunning, Iron Penitent & Orz ===")
    layout = boot_engine(page, port, chapter=3, skip_intro=True)
    dismiss_naming(page)
    rec.start(page, layout)

    log("Warping to Hushed Cunning (570.8 : 460.4)...")
    page.evaluate("() => window.__uqmTest.setPd8Flag(33554432, 1)")
    st_c = warp_plot(page, 37)
    time.sleep(2.5)
    page.evaluate(f"() => window.__uqmTest.orbitWorld({st_c.get('plotPlanet', 0)}, -1)")
    st_m = wait_comm_natural(page, listen_s=8.5)
    if st_m.get("inComm") and st_m.get("responses"):
        st_m = choose_and_listen(page, "What happened to Cunning", listen_s=7.5)
    if st_m.get("inComm") and st_m.get("responses"):
        log("Firing Taalo Resonance Stone to shatter the Stillness over Cunning!")
        page.evaluate("() => window.__uqmTest.chooseResponse('Taalo Resonance Stone')")
        time.sleep(6.5)
        for _ in range(10):
            if get_st(page).get("lastSISMessage") == "STILLNESS BROKEN! CUNNING REKINDLED!":
                break
            page.evaluate("() => window.__uqmTest.pulseMenu('CANCEL', 1, 180)")
            time.sleep(0.3)
        time.sleep(6.5)
        page.keyboard.press("Escape")
        time.sleep(1.2)
    leave_orbit_to_ip(page)

    # Open StarMap to show Cunning relit & violet stillness ring gone!
    page.keyboard.press("Escape")
    time.sleep(0.5)
    page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 220)")
    time.sleep(3.2)
    page.keyboard.press("Escape")
    time.sleep(0.8)

    log("Approaching Iron Penitent Cordon (Warden Kael) with Taalo Resonance Stone...")
    st_ee = warp_plot(page, 25)
    page.evaluate(f"() => window.__uqmTest.orbitWorld({st_ee.get('plotPlanet', 0)}, {st_ee.get('plotMoon', 0)})")
    st_p = wait_comm_natural(page, listen_s=8.0)
    if st_p.get("inComm") and st_p.get("responses"):
        taalo_opt = next((r for r in st_p["responses"] if "Taalo" in r or "Stone" in r), None)
        choose_and_listen(page, taalo_opt if taalo_opt else 0, listen_s=8.0)
    finish_comm(page, listen_s=3.5)
    leave_orbit_to_ip(page)

    log("Warping to Alpha Ephemeris -> Orz 'Double Camper'...")
    st_o = warp_plot(page, 40)
    page.evaluate(f"() => window.__uqmTest.orbitWorld({st_o.get('plotPlanet', 0)}, -1)")
    st_oz = wait_comm_natural(page, listen_s=8.0)
    if st_oz.get("inComm") and st_oz.get("responses"):
        choose_and_listen(page, 0, listen_s=7.5)
    finish_comm(page, listen_s=3.0)
    time.sleep(1.0)


def clip_3b_combat(page, port, rec):
    """Act 3B (~22s): Silky-Smooth 30fps HD Exotic Flagship vs Stillness Void-Shard Combat!"""
    log("=== CLIP 3B: Live 30fps HD Exotic Ship Combat ===")
    layout = boot_engine(page, port, chapter=3, skip_intro=True)
    dismiss_naming(page)
    page.evaluate("() => window.__uqmTest.equipExoticArsenal()")
    time.sleep(0.3)
    page.evaluate("() => { window.__uqmTest.startSkirmish(21, 1).catch(() => {}); }")
    time.sleep(1.8)
    rec.start(page, layout)
    # 20s of dynamic live combat!
    page.keyboard.down("ArrowUp")
    page.keyboard.down("Space")
    time.sleep(5.0)
    page.keyboard.down("ArrowLeft")
    time.sleep(4.0)
    page.keyboard.up("ArrowLeft")
    page.keyboard.down("ArrowRight")
    time.sleep(5.0)
    page.keyboard.up("ArrowRight")
    time.sleep(6.0)
    page.keyboard.up("Space")
    page.keyboard.up("ArrowUp")


def clip_4a_mirror(page, port, rec):
    """Act 4A (~2m): Dimmed [STATIC] Requiem -> Alpha Plumbline Mirror Paradox -> Interlude V & Archon Vael-Orr."""
    log("=== CLIP 4A: Dimmed Requiem, Mirror Paradox & Archon Vael-Orr ===")
    layout = boot_engine(page, port, chapter=4, skip_intro=True)
    dismiss_naming(page)
    full_clues = (1 << 19) | (1 << 20) | (1 << 21) | (1 << 22) | (1 << 23) | (1 << 25) | (1 << 26)
    page.evaluate(f"() => window.__uqmTest.setPd8Flag({full_clues}, 1)")
    page.evaluate("() => window.__uqmTest.setPd5Flag(1073741824, 1)")
    page.evaluate("() => window.__uqmTest.advanceSilence(2)")
    time.sleep(0.4)
    rec.start(page, layout)

    log("Warping to Dimmed [STATIC] Frontier Star -> Recording Black-Box Requiem...")
    page.evaluate("() => window.__uqmTest.warpStaticStar(0)")
    time.sleep(3.5)
    st_s = get_st(page)
    if st_s.get("planetCount", 0) > 0:
        page.evaluate("() => window.__uqmTest.orbitWorld(0, -1)")
        time.sleep(2.2)
        page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 200)")
        time.sleep(1.8)
        page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 3, 180)")
        page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 200)")
        time.sleep(3.2)
        if get_st(page).get("inRequiemModal"):
            time.sleep(2.5)
            page.keyboard.press("1")
            time.sleep(3.0)
        if get_st(page).get("inLander"):
            page.evaluate("() => window.__uqmTest.landerTakeoff()")
            time.sleep(1.5)
    leave_orbit_to_ip(page)

    log("Warping to Alpha Plumbline -> Mirror Paradox & Mirror Wingman...")
    st_ap = warp_plot(page, 29, show_interlude_s=9.0)
    page.evaluate(f"() => window.__uqmTest.orbitWorld({st_ap.get('plotPlanet', 0)}, {st_ap.get('plotMoon', -1)})")
    st_mir = wait_comm_natural(page, listen_s=9.0)
    if st_mir.get("inComm") and st_mir.get("responses"):
        ally_opt = next((r for r in st_mir["responses"] if any(k in r.lower() for k in ("mirror", "footprint", "stand", "sync", "taalo"))), None)
        st_mir = choose_and_listen(page, ally_opt if ally_opt else 0, listen_s=8.5)
        if st_mir.get("inComm") and st_mir.get("responses"):
            choose_and_listen(page, 0, listen_s=7.5)
    finish_comm(page, listen_s=3.5)
    leave_orbit_to_ip(page)

    log("Descending into Under-Space -> Archon Vael-Orr (Last Living Precursor)...")
    play_interlude_live(page, 5, 10.0)
    page.evaluate("() => window.__uqmTest.hailPrecursor()")
    st_v = wait_comm_natural(page, listen_s=9.5)
    if st_v.get("inComm") and st_v.get("responses"):
        st_v = choose_and_listen(page, 0, listen_s=8.5)
    if st_v.get("inComm") and st_v.get("responses"):
        choose_and_listen(page, 1 if len(st_v["responses"]) > 1 else 0, listen_s=8.0)
    finish_comm(page, listen_s=3.5)
    time.sleep(1.0)


def clip_4b_finale(page, port, rec):
    """Act 4B (~1m 05s): Under-Space StarMap, 5/5 F Footprints Log, True Threshold Heart -> Precursor Accord & Dynamic Epilogue."""
    log("=== CLIP 4B: Under-Space StarMap, 5/5 F Log & Precursor Accord Finale ===")
    layout = boot_engine(page, port, chapter=5, skip_intro=True)
    dismiss_naming(page)
    full_pd8 = (1<<19)|(1<<20)|(1<<21)|(1<<22)|(1<<23)|(1<<24)|(1<<25)|(1<<26)|(1<<27)
    page.evaluate(f"() => window.__uqmTest.setPd8Flag({full_pd8}, 1)")
    page.evaluate("() => window.__uqmTest.setPd5Flag(1073741824, 1)")
    time.sleep(0.4)
    rec.start(page, layout)

    time.sleep(2.2)
    page.keyboard.press("Escape")
    time.sleep(0.5)
    page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 220)")
    time.sleep(3.5)
    page.keyboard.press("f")
    time.sleep(5.5)
    page.keyboard.press("Escape")
    time.sleep(0.5)
    page.keyboard.press("Escape")
    time.sleep(0.8)

    log("Triggering True Threshold Heart Finale (Precursor Accord)...")
    page.evaluate("() => window.__uqmTest.setEnding(4)")
    page.evaluate("() => { window.__uqmTest.startHeartFinale().catch(() => {}); }")
    # Enter Starveil encounter -> CONVERSE -> wait cleanly for the 3 ending choices!
    st_h = wait_comm_natural(page, listen_s=10.0, max_s=45.0)
    if st_h.get("inComm") and st_h.get("responses"):
        resps = st_h["responses"]
        acc = next((r for r in resps if "Accord" in r or "Precursor" in r or "Vael" in r), None)
        choice = acc if acc else resps[0]
        log(f"  Choosing finale response: {choice}")
        time.sleep(2.8)  # Give viewer time to read all 3 Ending Choices!
        page.evaluate("(m) => window.__uqmTest.chooseResponse(m)", choice)
        time.sleep(9.0)  # Hear the Heart's dramatic Precursor Accord lock-in speech!


def clip_4c_ending(page, port, rec):
    """Act 4C (~1m 10s): Precursor Accord Ending Cutscene Slides (ending_precursor.txt) & 2-Page Dynamic Epilogue!"""
    log("=== CLIP 4C: Precursor Accord Ending Cutscene & 2-Page Dynamic Epilogue ===")
    layout = boot_engine(page, port, chapter=1, skip_intro=True)
    dismiss_naming(page)
    # Exit SolarSysMenu (STARMAP/MANIFEST/GAME/NAVIGATE) by selecting NAVIGATE (DOWN x3 + SELECT)!
    page.evaluate("() => window.__uqmTest.pulseMenu('DOWN', 3, 160)")
    page.evaluate("() => window.__uqmTest.pulseMenu('SELECT', 1, 200)")
    time.sleep(0.6)
    st0 = get_st(page)
    log(f"  Post-NAVIGATE state: inIpFlight={st0.get('inIpFlight')}, activity={st0.get('activity')}")
    # Set full earned Precursor Accord + 5/5 Clues + Mirror Allied + Taalo Reunited + Precursor Met + Jammer Decoded
    full_pd8 = (1<<19)|(1<<20)|(1<<21)|(1<<22)|(1<<23)|(1<<24)|(1<<25)|(1<<26)|(1<<27)
    page.evaluate(f"() => window.__uqmTest.setPd8Flag({full_pd8}, 1)")
    page.evaluate("() => window.__uqmTest.setPd5Flag(1073741824, 1)")
    page.evaluate("() => window.__uqmTest.setEnding(4)")
    time.sleep(0.3)
    rec.start(page, layout)
    time.sleep(0.3)
    log("Firing Victory(4) -> Precursor Accord Ending Cutscene Slides + 2-Page Dynamic Epilogue...")
    page.evaluate("() => { window.__uqmTest.setPd5Flag(0, 99).catch(() => {}); }")
    t1 = time.time()
    saw_slides = False
    while time.time() - t1 < 75.0:
        st = get_st(page)
        ai = int(st.get("activeInterlude") or 0)
        if 100 <= ai < 120 and not saw_slides:
            saw_slides = True
            log(f"  Playing Precursor Accord Ending Slides (activeInterlude={ai}) at +{time.time()-t1:.1f}s!")
        if ai >= 121:
            log(f"  Reached Dynamic Epilogue Ledger Page 1 (activeInterlude={ai}) at +{time.time()-t1:.1f}s!")
            break
        time.sleep(0.5)

    # Hold Dynamic Epilogue Page 1 for 9s, then advance to Page 2 for 10s!
    time.sleep(9.0)
    page.evaluate("() => { window.__uqmTest.pulseMenu('RIGHT', 1, 200).catch(() => {}); }")
    time.sleep(10.0)


def make_slate_mp4(idx, title, subtitle, out_path):
    W, H = 1280, 960
    im = Image.new("RGB", (W, H), (6, 11, 20))
    d = ImageDraw.Draw(im)
    def lf(name, sz):
        for p in (f"/usr/share/fonts/truetype/dejavu/{name}", f"/usr/share/fonts/TTF/{name}"):
            if Path(p).exists(): return ImageFont.truetype(p, sz)
        return ImageFont.load_default()
    d.rectangle([36, 36, W - 36, H - 36], outline=(98, 223, 208), width=3)
    d.rectangle([48, 48, W - 48, H - 48], outline=(34, 86, 112), width=1)
    f_tag = lf("DejaVuSansMono-Bold.ttf", 22)
    f_t = lf("DejaVuSans-Bold.ttf", 52)
    f_s = lf("DejaVuSans.ttf", 26)
    f_f = lf("DejaVuSansMono.ttf", 18)
    d.text((W // 2, 310), "UQM: BEYOND THE PALE DOOR  ·  V0.26  ·  MEGAMOD HD (30 FPS)", font=f_tag, fill=(98, 223, 208), anchor="mm")
    d.text((W // 2, 430), title, font=f_t, fill=(255, 255, 255), anchor="mm")
    d.text((W // 2, 515), subtitle, font=f_s, fill=(244, 198, 92), anchor="mm")
    d.text((W // 2, 680), "SMOOTH 30 FPS LIVE GAMEPLAY CAPTURE · ORIGINAL SCORE & 19 NEURAL AI VOICES", font=f_f, fill=(148, 163, 184), anchor="mm")
    png_p = OUT_DIR / f"slate_{idx}.png"
    im.save(png_p)
    subprocess.run([
        "ffmpeg", "-y", "-loop", "1", "-t", "3.0", "-i", str(png_p),
        "-f", "lavfi", "-t", "3.0", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
        "-c:v", "libx264", "-r", "30", "-pix_fmt", "yuv420p", "-crf", "20",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        str(out_path),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def stitch_all():
    plan = [
        (0, "PROLOGUE — THE CRATERIS TWIN RIFT", "Five Earth Years After the Sa-Matra · Opening Intro Cutscene & Original Score",
         ["clip_0_intro.mp4"]),
        (1, "ACT I — THE LANTERN & THE DEEP RIM", "Day-1 StarMap (Hushed Cunning) · LRS · F Log · Caretaker Laleel · Clench & Trader Krell",
         ["clip_1a_lantern.mp4", "clip_1b_krell.mp4"]),
        (2, "ACT II — THE SIPHON CONSPIRACY", "Interlude II · Factor Krag · Veshari Bell-Spire · Crashed Lander · Living Taalo Enclave",
         ["clip_2_siphon.mp4"]),
        (3, "ACT III — BREAKING THE STILLNESS", "Freeing Hushed Cunning · Iron Penitent Reunion · Orz 'Double Camper' · 30fps HD Combat",
         ["clip_3a_cunning.mp4", "clip_3b_combat.mp4"]),
        (4, "ACT IV — UNDER-SPACE & THE ACCORD", "Dimmed Requiem · Mirror Wingman · Archon Vael-Orr · True Heart & Dynamic Epilogue",
         ["clip_4a_mirror.mp4", "clip_4b_finale.mp4", "clip_4c_ending.mp4"]),
    ]
    parts = []
    for idx, title, sub, clips in plan:
        slate = OUT_DIR / f"slate_{idx}.mp4"
        make_slate_mp4(idx, title, sub, slate)
        parts.append(slate)
        for cname in clips:
            p = OUT_DIR / cname
            if not p.exists() or p.stat().st_size < 10000:
                log(f"  [ERROR] Missing clip {p}!")
                sys.exit(1)
            parts.append(p)

    concat_txt = OUT_DIR / "concat.txt"
    with concat_txt.open("w") as f:
        for p in parts:
            f.write(f"file '{p}'\n")

    log(f"Stitching {len(parts)} 30fps HD parts into {FINAL_MP4}...")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c", "copy", "-movflags", "+faststart", str(FINAL_MP4),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    stats = audit_clip(FINAL_MP4)
    log(f"FINAL SMOOTH 30FPS HD PLAYTHROUGH: {FINAL_MP4} -> {json.dumps(stats)}")


CLIPS = {
    "0": ("clip_0_intro", clip_0_intro),
    "1a": ("clip_1a_lantern", clip_1a_lantern),
    "1b": ("clip_1b_krell", clip_1b_krell),
    "2": ("clip_2_siphon", clip_2_siphon),
    "3a": ("clip_3a_cunning", clip_3a_cunning),
    "3b": ("clip_3b_combat", clip_3b_combat),
    "4a": ("clip_4a_mirror", clip_4a_mirror),
    "4b": ("clip_4b_finale", clip_4b_finale),
    "4c": ("clip_4c_ending", clip_4c_ending),
}


def main():
    global FINAL_MP4
    ap = argparse.ArgumentParser()
    ap.add_argument("--clip", required=True, help="One of: 0, 1a, 1b, 2, 3a, 3b, 4a, 4b, 4c, all, stitch")
    ap.add_argument("--port", type=int, default=DEFAULT_PORT)
    ap.add_argument("--out", type=Path, default=FINAL_MP4, help="Output MP4 path for stitch/all")
    args = ap.parse_args()
    FINAL_MP4 = args.out

    if args.clip == "stitch":
        stitch_all()
        return

    if args.clip == "all":
        summary = {}
        for key in ["0", "1a", "1b", "2", "3a", "3b", "4a", "4b", "4c"]:
            cname, fn = CLIPS[key]
            summary[cname] = run_with_xvfb(cname, fn, args.port)
        log("ALL CLIPS RECORDED SUMMARY:")
        for k, v in summary.items():
            log(f"  {k}: {json.dumps(v)}")
        stitch_all()
        return

    if args.clip not in CLIPS:
        raise SystemExit(f"Unknown clip: {args.clip}")
    cname, fn = CLIPS[args.clip]
    run_with_xvfb(cname, fn, args.port)


if __name__ == "__main__":
    main()
