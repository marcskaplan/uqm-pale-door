#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Synthesize 10 lush, mathematically seamless looping OGG Vorbis regional themes
for Beyond the Pale Door 5.0 (The Scar of the Sa-Matra):

  6 Dynamic HyperSpace Region Themes (auto-cross-switched as you fly across the Drift!):
    1. hyper-lantern.ogg    — Lantern Twilight Core (warm golden harp, glass pads, luminous drift)
    2. hyper-chime.ogg      — Eastern Chime Reaches (Veshari crystal bells & Mycelid warm marimba)
    3. hyper-korrak.ogg     — Central Foundry Rim (industrial sub-bass pulse, brass stabs, metallic percussion)
    4. hyper-reef.ogg       — Southwest Smiling Reefs (playful eerie polyrhythmic Orz marimba & aquatic glide)
    5. hyper-echo.ogg       — Western Static Frontier (haunting synthwave arpeggio, muted radar pings)
    6. hyper-stillzone.ogg  — Northern Still Zone Dread (icy crystalline dissonances & deep abyssal drone)

  1 Dedicated Under-Space ("Below") Theme:
    7. underspace.ogg       — Under-Space Abyss (bowed sub-octaves, dark cathedral choir, pulsing reality tears)

  3 Regional Solar System / Orbital Themes (mapped across all 18 space.*.music keys via SpaceMusicOK!):
    8. space-sanctuary.ogg  — Peaceful Sanctuary & Beacon Systems (Lantern / Arilou / Veshari / Mycelid / Architects)
    9. space-frontier.ogg   — Uncharted Frontier & Syndicate Systems (Korrak / Echo Vault / Spathi / Melnorme)
   10. space-abyss.ogg      — Quarantine & Breach Systems (Stillness / Iron Penitents / Orz / Static Cultists)

Run with /usr/bin/python3 (uses numpy + ffmpeg libvorbis).
"""

import math
import subprocess
import tempfile
import wave
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
ADDON_BASE = ROOT / "addon-src" / "pale-door" / "base"
MUSIC_DIR = ADDON_BASE / "music"
SR = 22050


def midi_to_hz(m: float) -> float:
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))


def add_wrap(bl: np.ndarray, br: np.ndarray, start_s: float, sig: np.ndarray, pan: float = 0.0, gain: float = 1.0):
    n_tot = len(bl)
    i0 = int(round(start_s * SR)) % n_tot
    n = len(sig)
    gl = gain * math.cos((pan + 1.0) * math.pi * 0.25)
    gr = gain * math.sin((pan + 1.0) * math.pi * 0.25)
    if i0 + n <= n_tot:
        bl[i0:i0 + n] += sig * gl
        br[i0:i0 + n] += sig * gr
    else:
        first = n_tot - i0
        bl[i0:] += sig[:first] * gl
        br[i0:] += sig[:first] * gr
        rem = n - first
        bl[:rem] += sig[first:first + rem] * gl
        br[:rem] += sig[first:first + rem] * gr


def wrap_reverb(bl: np.ndarray, br: np.ndarray, wet: float = 0.32):
    out_l = bl.copy()
    out_r = br.copy()
    for ms, g in [(71, 0.45), (149, 0.30), (263, 0.19), (401, 0.11)]:
        d = int(ms * SR / 1000)
        out_l += np.roll(br, d) * g * wet
        out_r += np.roll(bl, d) * g * wet
    return out_l, out_r


def write_ogg(bl: np.ndarray, br: np.ndarray, out_path: Path, quality: str = "2"):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    peak = max(float(np.max(np.abs(bl))), float(np.max(np.abs(br))), 1e-6)
    scale = min(1.0, 0.86 / peak)
    l16 = np.clip(bl * scale * 32767.0, -32767, 32767).astype(np.int16)
    r16 = np.clip(br * scale * 32767.0, -32767, 32767).astype(np.int16)
    inter = np.empty(len(l16) * 2, dtype=np.int16)
    inter[0::2] = l16
    inter[1::2] = r16
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp_path = Path(tmp.name)
    try:
        with wave.open(str(tmp_path), "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes(inter.tobytes())
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp_path),
             "-c:a", "libvorbis", "-q:a", quality, str(out_path)],
            check=True,
        )
    finally:
        if tmp_path.exists():
            tmp_path.unlink()


def pad(midi: float, dur: float, bright: float = 0.4, choir: bool = False) -> np.ndarray:
    n = max(32, int(round(dur * SR)))
    t = np.arange(n, dtype=np.float32) / SR
    f = midi_to_hz(midi)
    vib = 1.0 + (0.0045 if choir else 0.0025) * np.sin(2 * np.pi * 4.4 * t)
    ph = 2 * np.pi * f * np.cumsum(vib) / SR
    sig = (
        0.52 * np.sin(ph)
        + 0.25 * np.sin(ph * 1.004)
        + 0.25 * np.sin(ph * 0.996)
        + bright * 0.24 * np.sin(2 * ph)
        + bright * 0.12 * np.sin(3 * ph)
    )
    if choir:
        sig += 0.22 * np.sin(0.5 * ph) + 0.14 * np.sin(4 * ph) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.8 * t))
    env = np.ones(n, dtype=np.float32)
    na = max(1, int(min(0.45, dur * 0.30) * SR))
    nr = max(1, int(min(0.55, dur * 0.35) * SR))
    env[:na] = np.linspace(0.0, 1.0, na) ** 1.4
    env[-nr:] *= np.linspace(1.0, 0.0, nr) ** 1.4
    return sig * env * 0.32


def bell(midi: float, dur: float, fm_r: float = 2.0, fm_i: float = 1.6) -> np.ndarray:
    n = max(32, int(round(dur * SR)))
    t = np.arange(n, dtype=np.float32) / SR
    f = midi_to_hz(midi)
    mod = fm_i * np.exp(-t * 4.2) * np.sin(2 * np.pi * f * fm_r * t)
    sig = 0.72 * np.sin(2 * np.pi * f * t + mod) + 0.22 * np.sin(4 * np.pi * f * t) * np.exp(-t * 3.0)
    env = np.exp(-t * (2.8 / max(0.25, dur)))
    na = min(n, max(1, int(0.008 * SR)))
    env[:na] *= np.linspace(0.0, 1.0, na)
    env[-min(n, 64):] *= np.linspace(1.0, 0.0, min(n, 64))
    return sig * env * 0.40


def pluck(midi: float, dur: float, timbre: str = "harp") -> np.ndarray:
    n = max(32, int(round(dur * SR)))
    t = np.arange(n, dtype=np.float32) / SR
    f = midi_to_hz(midi)
    ph = 2 * np.pi * f * t
    if timbre == "marimba":
        sig = np.sin(ph + 0.9 * np.exp(-t * 14.0) * np.sin(3.0 * ph))
        env = np.exp(-t * 6.5)
    elif timbre == "synth":
        sig = np.tanh(1.8 * (0.65 * np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.22 * np.sin(3 * ph)))
        env = np.exp(-t * (3.2 / max(0.18, dur)))
    elif timbre == "bass":
        sig = np.tanh(2.1 * (0.68 * np.sin(ph) + 0.36 * np.sin(2 * ph) + 0.20 * np.sin(0.5 * ph)))
        env = np.exp(-t * (2.6 / max(0.22, dur)))
    else:
        sig = 0.65 * np.sin(ph) + 0.28 * np.sin(2 * ph) * np.exp(-t * 4.5) + 0.14 * np.sin(3 * ph) * np.exp(-t * 8.0)
        env = np.exp(-t * (3.4 / max(0.20, dur)))
    na = min(n, max(1, int(0.006 * SR)))
    env[:na] *= np.linspace(0.0, 1.0, na)
    env[-min(n, 64):] *= np.linspace(1.0, 0.0, min(n, 64))
    return sig * env * 0.42


def kick_or_hit(metal: bool = False) -> np.ndarray:
    dur = 0.28 if metal else 0.20
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    if metal:
        sig = 0.55 * np.sin(2 * np.pi * 240 * t + 3.2 * np.sin(2 * np.pi * 613 * t)) * np.exp(-t * 11.0)
        return sig * 0.36
    freq = 115.0 * np.exp(-t * 18.0) + 38.0
    ph = 2 * np.pi * np.cumsum(freq) / SR
    return np.sin(ph) * np.exp(-t * 12.0) * 0.55


def render_track(slug: str, bpm: float, bars: int, chords: list, melody: list,
                 bass_style: str, lead_style: str, wet: float = 0.34, choir: bool = False,
                 perc: str = "none", fm_ratio: float = 2.0):
    beat = 60.0 / bpm
    bar_s = beat * 4.0
    total_s = bars * bar_s
    n = int(round(total_s * SR))
    bl = np.zeros(n, dtype=np.float32)
    br = np.zeros(n, dtype=np.float32)

    for b_idx in range(bars):
        ch = chords[b_idx % len(chords)]
        t0 = b_idx * bar_s
        # Lush stereo pad chord
        for ci, m in enumerate(ch):
            p = -0.55 + 1.1 * (ci / max(1, len(ch) - 1))
            add_wrap(bl, br, t0, pad(m, bar_s * 1.18, bright=0.45 if not choir else 0.30, choir=choir), pan=p, gain=0.46)
        # Bass foundation
        root = ch[0] - 12
        if bass_style == "pulse8":
            for s in range(8):
                bm = root if (s % 4 != 3) else root + 7
                add_wrap(bl, br, t0 + s * beat * 0.5, pluck(bm, beat * 0.45, "bass"), pan=-0.08 if s % 2 else 0.08, gain=0.44)
        elif bass_style == "pedal":
            add_wrap(bl, br, t0, pad(root, bar_s * 1.12, bright=0.18, choir=choir), pan=0.0, gain=0.62)
        elif bass_style == "walk":
            for s, off in enumerate([0, 7, 5, 10]):
                add_wrap(bl, br, t0 + s * beat, pluck(root + off, beat * 0.85, "bass"), pan=0.0, gain=0.48)
        elif bass_style == "abyss":
            add_wrap(bl, br, t0, pad(root - 5, bar_s * 1.25, bright=0.12, choir=True), pan=-0.15, gain=0.68)
            add_wrap(bl, br, t0 + bar_s * 0.5, pad(root, bar_s * 0.9, bright=0.16, choir=True), pan=0.15, gain=0.52)

        # Percussion / texture
        if perc == "industrial":
            for s in range(4):
                add_wrap(bl, br, t0 + s * beat, kick_or_hit(False), pan=0.0, gain=0.52)
                add_wrap(bl, br, t0 + (s + 0.5) * beat, kick_or_hit(True), pan=0.35 if s % 2 else -0.35, gain=0.34)
        elif perc == "heartbeat":
            add_wrap(bl, br, t0, kick_or_hit(False), pan=0.0, gain=0.50)
            add_wrap(bl, br, t0 + beat * 0.75, kick_or_hit(False), pan=0.0, gain=0.32)
        elif perc == "pulse":
            for s in (0, 2):
                add_wrap(bl, br, t0 + s * beat, kick_or_hit(False), pan=0.0, gain=0.36)

    # Melodic motif layer
    for step_b, m, dur_b, pan, gain in melody:
        if step_b * beat >= total_s:
            continue
        if lead_style == "bell":
            sig = bell(m, dur_b * beat, fm_r=fm_ratio, fm_i=1.7)
        elif lead_style == "ice":
            sig = bell(m, dur_b * beat * 1.3, fm_r=2.756, fm_i=2.3)
        elif lead_style == "marimba":
            sig = pluck(m, dur_b * beat, "marimba")
        elif lead_style == "synth":
            sig = pluck(m, dur_b * beat, "synth")
        else:
            sig = pluck(m, dur_b * beat, "harp")
        add_wrap(bl, br, step_b * beat, sig, pan=pan, gain=gain)

    bl, br = wrap_reverb(bl, br, wet=wet)
    out = MUSIC_DIR / f"{slug}.ogg"
    write_ogg(bl, br, out, quality="2")
    print(f"  [OK] music/{slug}.ogg ({total_s:.1f}s loop, {out.stat().st_size // 1024} KB)")


def main():
    print("Synthesizing 10 Pale Drift 5.0 Regional HyperSpace, Solar System & Under-Space themes...")

    # 1. Lantern Twilight Core (D Dorian hopeful cosmic harp)
    render_track(
        "hyper-lantern", bpm=92, bars=8,
        chords=[[50, 57, 62, 65], [48, 55, 60, 64], [46, 53, 58, 62], [45, 52, 57, 64]],
        melody=[(i * 1.5, [74, 77, 79, 81, 79, 76, 74, 72, 74, 77, 81, 84, 81, 79, 76, 74][i % 16],
                 1.4, -0.4 + 0.8 * ((i % 4) / 3.0), 0.58) for i in range(21)],
        bass_style="pedal", lead_style="harp", wet=0.38
    )

    # 2. Eastern Chime Reaches (A Lydian Veshari bells + warm shimmer)
    render_track(
        "hyper-chime", bpm=86, bars=8,
        chords=[[57, 64, 69, 73], [59, 66, 71, 75], [54, 61, 66, 69], [52, 59, 64, 68]],
        melody=[(i * 1.0, [81, 85, 88, 92, 88, 85, 83, 81, 80, 83, 88, 90, 88, 85, 81, 78][i % 16],
                 1.6, math.sin(i * 0.9) * 0.55, 0.52) for i in range(32)],
        bass_style="pedal", lead_style="bell", wet=0.42, fm_ratio=2.0
    )

    # 3. Central Korrak Foundry Rim (F# Phrygian industrial driving synth-bass)
    render_track(
        "hyper-korrak", bpm=108, bars=8,
        chords=[[42, 49, 54, 57], [43, 50, 55, 58], [40, 47, 52, 55], [42, 49, 54, 61]],
        melody=[(i * 2.0, [66, 67, 66, 64, 69, 67, 66, 61, 66, 70, 69, 67, 66, 64, 62, 61][i % 16],
                 1.2, -0.3 if i % 2 else 0.3, 0.54) for i in range(16)],
        bass_style="pulse8", lead_style="synth", wet=0.22, perc="industrial"
    )

    # 4. Southwest Orz Smiling Reefs (G Mixolydian eerie playful marimba polyrhythm)
    render_track(
        "hyper-reef", bpm=104, bars=8,
        chords=[[55, 62, 67, 71], [53, 60, 65, 69], [58, 65, 70, 74], [55, 62, 65, 71]],
        melody=[(i * 0.75, [79, 83, 81, 86, 84, 79, 77, 81, 83, 86, 89, 86, 83, 79, 81, 74][i % 16],
                 0.65, math.cos(i * 1.1) * 0.6, 0.58) for i in range(42)],
        bass_style="walk", lead_style="marimba", wet=0.34, perc="pulse"
    )

    # 5. Western Echo Static Frontier (E minor haunting synthwave arpeggio)
    render_track(
        "hyper-echo", bpm=96, bars=8,
        chords=[[52, 59, 64, 67], [48, 55, 60, 64], [50, 57, 62, 66], [47, 54, 59, 63]],
        melody=[(i * 0.5, [64, 67, 71, 76, 71, 67, 64, 71, 60, 64, 67, 72, 67, 64, 62, 66][i % 16],
                 0.55, -0.45 + 0.9 * ((i % 6) / 5.0), 0.44) for i in range(64)],
        bass_style="pulse8", lead_style="synth", wet=0.36, perc="pulse"
    )

    # 6. Northern Still Zone Dread (C# minor / tritone icy whisper chimes)
    render_track(
        "hyper-stillzone", bpm=68, bars=8,
        chords=[[49, 55, 61, 64], [48, 54, 60, 63], [46, 52, 58, 61], [49, 56, 61, 67]],
        melody=[(i * 3.0, [73, 79, 72, 67, 75, 73, 70, 66, 73, 78, 72][i % 11],
                 2.8, -0.5 if i % 2 else 0.5, 0.52) for i in range(10)],
        bass_style="pedal", lead_style="ice", wet=0.48, choir=True
    )

    # 7. UNDER-SPACE ("BELOW") — Deep Crimson-Violet Abyssal Cathedral Choir & Fractured Pulses!
    render_track(
        "underspace", bpm=74, bars=8,
        chords=[[38, 44, 50, 53, 59], [36, 42, 48, 51, 57], [37, 43, 49, 52, 58], [38, 45, 50, 56, 62]],
        melody=[(i * 2.0, [62, 68, 65, 74, 71, 68, 62, 60, 63, 69, 66, 75, 72, 69, 65, 61][i % 16],
                 2.2, math.sin(i * 1.3) * 0.65, 0.55) for i in range(16)],
        bass_style="abyss", lead_style="ice", wet=0.52, choir=True, perc="heartbeat"
    )

    # 8. Regional Solar System: Sanctuary & Precursor Beacons (warm serene crystalline orbit)
    render_track(
        "space-sanctuary", bpm=82, bars=8,
        chords=[[53, 60, 65, 69], [55, 62, 67, 71], [57, 64, 69, 72], [52, 59, 64, 67]],
        melody=[(i * 2.0, [77, 81, 84, 86, 84, 81, 79, 76, 81, 84, 88, 86, 84, 79, 77, 74][i % 16],
                 2.0, -0.35 if i % 2 else 0.35, 0.48) for i in range(16)],
        bass_style="pedal", lead_style="bell", wet=0.40, fm_ratio=2.0
    )

    # 9. Regional Solar System: Frontier & Syndicate Worlds (steady exploratory synth-marimba)
    render_track(
        "space-frontier", bpm=90, bars=8,
        chords=[[50, 57, 62, 65], [46, 53, 58, 62], [48, 55, 60, 64], [45, 52, 57, 60]],
        melody=[(i * 1.5, [74, 77, 81, 79, 74, 72, 74, 76, 77, 81, 84, 81, 79, 76, 74, 69][i % 16],
                 1.3, math.sin(i * 0.7) * 0.45, 0.50) for i in range(21)],
        bass_style="walk", lead_style="harp", wet=0.34
    )

    # 10. Regional Solar System: Quarantine & Breach Worlds (tense dark orbital dread)
    render_track(
        "space-abyss", bpm=76, bars=8,
        chords=[[45, 51, 57, 60], [43, 49, 55, 58], [42, 48, 54, 57], [45, 52, 57, 63]],
        melody=[(i * 2.5, [69, 75, 72, 68, 70, 76, 73, 69, 66, 72, 75, 69][i % 12],
                 2.4, -0.45 if i % 2 else 0.45, 0.50) for i in range(12)],
        bass_style="abyss", lead_style="ice", wet=0.46, choir=True, perc="heartbeat"
    )

    print("Done! All 10 Pale Drift 5.0 regional & Under-Space tracks synthesized.")


if __name__ == "__main__":
    main()
