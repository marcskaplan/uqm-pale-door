#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Synthesize 11 lush, varied, mathematically seamless looping OGG Vorbis tracks
for Pale Drift 10.0's Automatic Ambient/Explore/Orbit Music Rotation:

  4 Roaming HyperSpace Suites (rotating with the 6 regional HyperSpace themes -> 10 total!):
    1. hyper-drift-a.ogg    — Astral Drift (C Lydian warm glass Rhodes & shimmering celesta)
    2. hyper-drift-b.ogg    — Silver Meridian (F# Minor synthwave pulse & airy harmonic lead)
    3. hyper-drift-c.ogg    — Lantern Horizon (G Mixolydian buoyant cosmic harp & brass swells)
    4. hyper-drift-d.ogg    — Deep Cartographer (Bb Dorian contemplative low strings & glass chimes)

  3 Solar System / Interplanetary Exploration Suites (rotating with sanctuary/frontier/abyss -> 6 total!):
    5. space-wonder.ogg     — Starlight Cartography (D Major luminous crystalline survey bells & harp)
    6. space-nebula.ogg     — Amber Dust (Eb Lydian warm slow-breathing analog nebula drift)
    7. space-relic.ogg      — Precursor Ruins (E Phrygian ancient modal marimba & brass swells)

  3 Dedicated Planet Orbit / Survey Suites (mapped to music.orbit1..5 + auto-rotating in orbit!):
    8. orbit-prism.ogg      — Prism Horizon (A Major sparkling diamond arpeggio & chime shimmer)
    9. orbit-obsidian.ogg   — Obsidian Tide (C Minor deep resonant pulse & moody analog lead)
   10. orbit-frontier.ogg   — Wild Frontier (F Lydian adventurous explorer marimba & warm strings)

  1 Alternate Under-Space Theme (rotating with underspace.ogg -> 2 total!):
   11. underspace-2.ogg     — The Amber Graveyard (D Minor cathedral choir, sub-octaves & glass pings)

Run with python3 (uses numpy + ffmpeg libvorbis).
"""

import math
import subprocess
import tempfile
import wave
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
MUSIC_DIR = ROOT / "addon-src" / "pale-door" / "base" / "music"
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


def wrap_reverb(bl: np.ndarray, br: np.ndarray, wet: float = 0.36):
    out_l = bl.copy()
    out_r = br.copy()
    for ms, g in [(67, 0.44), (137, 0.31), (251, 0.20), (389, 0.12), (547, 0.07)]:
        d = int(ms * SR / 1000)
        out_l += np.roll(br, d) * g * wet
        out_r += np.roll(bl, d) * g * wet
    return out_l, out_r


def write_ogg(bl: np.ndarray, br: np.ndarray, out_path: Path, quality: str = "2"):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    peak = max(float(np.max(np.abs(bl))), float(np.max(np.abs(br))), 1e-6)
    scale = min(1.0, 0.85 / peak)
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


def pad(midi: float, dur: float, bright: float = 0.42, style: str = "warm") -> np.ndarray:
    n = max(32, int(round(dur * SR)))
    t = np.arange(n, dtype=np.float32) / SR
    f = midi_to_hz(midi)
    vib_depth = 0.0045 if style == "choir" else (0.0032 if style == "strings" else 0.0020)
    vib_rate = 4.8 if style == "strings" else 3.6
    vib = 1.0 + vib_depth * np.sin(2 * np.pi * vib_rate * t)
    ph = 2 * np.pi * f * np.cumsum(vib) / SR
    if style == "brass":
        swell = 0.45 + 0.55 * np.sin(np.pi * np.clip(t / max(0.2, dur), 0.0, 1.0))
        sig = np.tanh(1.6 * (0.55 * np.sin(ph) + 0.35 * np.sin(2 * ph) * swell + 0.22 * np.sin(3 * ph) * swell))
    elif style == "choir":
        sig = (0.48 * np.sin(ph) + 0.24 * np.sin(0.5 * ph) + 0.22 * np.sin(ph * 1.005)
               + 0.20 * np.sin(2 * ph) + 0.14 * np.sin(4 * ph) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * t)))
    elif style == "strings":
        sig = (0.46 * np.sin(ph) + 0.26 * np.sin(ph * 1.006) + 0.26 * np.sin(ph * 0.994)
               + 0.20 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph) + 0.07 * np.sin(4 * ph))
    else:
        sig = (0.52 * np.sin(ph) + 0.24 * np.sin(ph * 1.003) + 0.24 * np.sin(ph * 0.997)
               + bright * 0.24 * np.sin(2 * ph) + bright * 0.10 * np.sin(3 * ph))
    env = np.ones(n, dtype=np.float32)
    na = max(1, int(min(0.55, dur * 0.32) * SR))
    nr = max(1, int(min(0.65, dur * 0.36) * SR))
    env[:na] = np.linspace(0.0, 1.0, na) ** 1.35
    env[-nr:] *= np.linspace(1.0, 0.0, nr) ** 1.35
    return sig * env * 0.30


def voice(midi: float, dur: float, timbre: str = "rhodes") -> np.ndarray:
    n = max(32, int(round(dur * SR)))
    t = np.arange(n, dtype=np.float32) / SR
    f = midi_to_hz(midi)
    ph = 2 * np.pi * f * t
    if timbre == "rhodes":
        tine = 0.28 * np.sin(7.0 * ph) * np.exp(-t * 15.0)
        sig = 0.72 * np.sin(ph) + 0.24 * np.sin(2 * ph) * np.exp(-t * 3.5) + tine
        env = np.exp(-t * (2.2 / max(0.25, dur)))
    elif timbre == "celesta":
        mod = 1.4 * np.exp(-t * 5.0) * np.sin(2.0 * ph)
        sig = 0.76 * np.sin(ph + mod) + 0.20 * np.sin(3.0 * ph) * np.exp(-t * 4.5)
        env = np.exp(-t * (3.1 / max(0.25, dur)))
    elif timbre == "flute":
        vib = 1.0 + 0.005 * np.sin(2 * np.pi * 5.2 * t) * np.clip(t * 2.5, 0.0, 1.0)
        fph = 2 * np.pi * f * np.cumsum(vib) / SR
        sig = 0.75 * np.sin(fph) + 0.18 * np.sin(2 * fph) + 0.06 * np.sin(3 * fph)
        env = np.ones(n, dtype=np.float32)
        na = max(1, int(min(0.14, dur * 0.25) * SR))
        nr = max(1, int(min(0.22, dur * 0.35) * SR))
        env[:na] = np.linspace(0.0, 1.0, na)
        env[-nr:] *= np.linspace(1.0, 0.0, nr)
        return sig * env * 0.34
    elif timbre == "marimba":
        sig = np.sin(ph + 0.85 * np.exp(-t * 14.0) * np.sin(3.0 * ph)) + 0.18 * np.sin(4.0 * ph) * np.exp(-t * 18.0)
        env = np.exp(-t * 5.8)
    elif timbre == "harp":
        sig = 0.65 * np.sin(ph) + 0.28 * np.sin(2 * ph) * np.exp(-t * 4.0) + 0.15 * np.sin(3 * ph) * np.exp(-t * 7.5)
        env = np.exp(-t * (2.8 / max(0.22, dur)))
    elif timbre == "synth":
        sig = np.tanh(1.7 * (0.62 * np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.22 * np.sin(3 * ph)))
        env = np.exp(-t * (2.6 / max(0.20, dur)))
    elif timbre == "glass":
        mod = 2.1 * np.exp(-t * 3.8) * np.sin(2.756 * ph)
        sig = 0.70 * np.sin(ph + mod) + 0.24 * np.sin(2 * ph) * np.exp(-t * 2.8)
        env = np.exp(-t * (2.1 / max(0.30, dur)))
    else:  # bass
        sig = np.tanh(1.9 * (0.70 * np.sin(ph) + 0.32 * np.sin(2 * ph) + 0.20 * np.sin(0.5 * ph)))
        env = np.exp(-t * (2.3 / max(0.22, dur)))
    na = min(n, max(1, int(0.007 * SR)))
    env[:na] *= np.linspace(0.0, 1.0, na)
    env[-min(n, 64):] *= np.linspace(1.0, 0.0, min(n, 64))
    return sig * env * 0.40


def perc_hit(kind: str = "soft") -> np.ndarray:
    dur = 0.26 if kind == "timpani" else 0.16
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    if kind == "timpani":
        freq = 128.0 * np.exp(-t * 8.0) + 65.0
        ph = 2 * np.pi * np.cumsum(freq) / SR
        return np.sin(ph) * np.exp(-t * 7.5) * 0.48
    if kind == "shaker":
        rng = np.random.default_rng(42)
        noise = rng.standard_normal(n).astype(np.float32)
        return noise * np.exp(-t * 28.0) * 0.14
    freq = 105.0 * np.exp(-t * 16.0) + 42.0
    ph = 2 * np.pi * np.cumsum(freq) / SR
    return np.sin(ph) * np.exp(-t * 13.0) * 0.46


def render_suite(slug: str, bpm: float, bars: int, chords: list, melody: list,
                 pad_style: str = "warm", bass_style: str = "pedal",
                 lead_style: str = "rhodes", arp_style: str = None,
                 perc: str = "none", wet: float = 0.36):
    beat = 60.0 / bpm
    bar_s = beat * 4.0
    total_s = bars * bar_s
    n = int(round(total_s * SR))
    bl = np.zeros(n, dtype=np.float32)
    br = np.zeros(n, dtype=np.float32)

    for b_idx in range(bars):
        ch = chords[b_idx % len(chords)]
        t0 = b_idx * bar_s
        for ci, m in enumerate(ch):
            p = -0.58 + 1.16 * (ci / max(1, len(ch) - 1))
            add_wrap(bl, br, t0, pad(m, bar_s * 1.22, style=pad_style), pan=p, gain=0.45)

        root = ch[0] - 12
        if bass_style == "pedal":
            add_wrap(bl, br, t0, pad(root, bar_s * 1.16, bright=0.16, style=pad_style), pan=0.0, gain=0.60)
        elif bass_style == "pulse8":
            for s in range(8):
                bm = root if (s % 4 != 3) else root + 7
                add_wrap(bl, br, t0 + s * beat * 0.5, voice(bm, beat * 0.48, "bass"),
                         pan=-0.10 if s % 2 else 0.10, gain=0.42)
        elif bass_style == "octaves":
            for s, off in enumerate([0, 12, 7, 12]):
                add_wrap(bl, br, t0 + s * beat, voice(root + off, beat * 0.85, "bass"), pan=0.0, gain=0.46)
        elif bass_style == "abyss":
            add_wrap(bl, br, t0, pad(root - 5, bar_s * 1.30, bright=0.12, style="choir"), pan=-0.18, gain=0.68)
            add_wrap(bl, br, t0 + bar_s * 0.5, pad(root, bar_s * 0.95, bright=0.14, style="choir"), pan=0.18, gain=0.52)

        if arp_style:
            for s in range(8):
                note = ch[s % len(ch)] + (12 if s >= 4 else 0)
                pan = -0.45 + 0.90 * ((s % 4) / 3.0)
                add_wrap(bl, br, t0 + s * beat * 0.5, voice(note, beat * 0.72, arp_style), pan=pan, gain=0.28)

        if perc == "pulse":
            for s in (0, 2):
                add_wrap(bl, br, t0 + s * beat, perc_hit("soft"), pan=0.0, gain=0.34)
            for s in (1, 3):
                add_wrap(bl, br, t0 + s * beat, perc_hit("shaker"), pan=0.28 if s == 1 else -0.28, gain=0.22)
        elif perc == "timpani":
            add_wrap(bl, br, t0, perc_hit("timpani"), pan=-0.12, gain=0.42)
            if b_idx % 2 == 1:
                add_wrap(bl, br, t0 + beat * 2.5, perc_hit("timpani"), pan=0.16, gain=0.32)
        elif perc == "heartbeat":
            add_wrap(bl, br, t0, perc_hit("soft"), pan=0.0, gain=0.46)
            add_wrap(bl, br, t0 + beat * 0.75, perc_hit("soft"), pan=0.0, gain=0.28)

    for step_b, m, dur_b, pan, gain in melody:
        if step_b * beat >= total_s:
            continue
        add_wrap(bl, br, step_b * beat, voice(m, dur_b * beat, lead_style), pan=pan, gain=gain)

    bl, br = wrap_reverb(bl, br, wet=wet)
    out = MUSIC_DIR / f"{slug}.ogg"
    write_ogg(bl, br, out, quality="2")
    print(f"  [OK] music/{slug}.ogg ({total_s:.1f}s loop, {out.stat().st_size // 1024} KB)")


def main():
    print("Synthesizing 11 Pale Drift 10.0 Rotating Ambient / Explore / Orbit / Under-Space suites...")

    # 1. hyper-drift-a: Astral Drift (C Lydian warm Rhodes & shimmering celesta)
    render_suite(
        "hyper-drift-a", bpm=84, bars=8,
        chords=[[48, 55, 60, 64, 66], [50, 57, 62, 66], [45, 52, 57, 60, 64], [43, 50, 55, 59, 62]],
        melody=[(i * 2.0, [72, 76, 78, 79, 76, 74, 72, 71, 74, 79, 81, 79, 76, 74, 71, 72][i % 16],
                 1.9, -0.35 + 0.7 * ((i % 4) / 3.0), 0.54) for i in range(16)],
        pad_style="warm", bass_style="pedal", lead_style="rhodes", arp_style="celesta", wet=0.40
    )

    # 2. hyper-drift-b: Silver Meridian (F# Minor synthwave pulse & airy flute)
    render_suite(
        "hyper-drift-b", bpm=98, bars=8,
        chords=[[54, 57, 61, 66], [52, 56, 59, 64], [50, 54, 57, 61], [49, 52, 56, 61]],
        melody=[(i * 1.5, [78, 81, 80, 76, 78, 73, 74, 76, 78, 83, 81, 80, 76, 74, 73, 76][i % 16],
                 1.45, -0.25 if i % 2 else 0.25, 0.56) for i in range(21)],
        pad_style="strings", bass_style="pulse8", lead_style="flute", arp_style="synth", perc="pulse", wet=0.34
    )

    # 3. hyper-drift-c: Lantern Horizon (G Mixolydian buoyant harp & brass swell)
    render_suite(
        "hyper-drift-c", bpm=94, bars=8,
        chords=[[55, 59, 62, 65], [53, 57, 60, 65], [52, 55, 59, 62], [50, 55, 57, 62]],
        melody=[(i * 1.0, [79, 81, 83, 86, 84, 83, 81, 79, 77, 79, 81, 84, 83, 81, 79, 74][i % 16],
                 1.1, -0.45 + 0.9 * ((i % 5) / 4.0), 0.50) for i in range(32)],
        pad_style="brass", bass_style="octaves", lead_style="harp", perc="timpani", wet=0.36
    )

    # 4. hyper-drift-d: Deep Cartographer (Bb Dorian strings & sparse glass chimes)
    render_suite(
        "hyper-drift-d", bpm=76, bars=8,
        chords=[[46, 53, 58, 61], [48, 55, 60, 63], [44, 51, 56, 60], [46, 51, 55, 61]],
        melody=[(i * 2.5, [70, 73, 75, 77, 75, 72, 70, 68, 73, 77, 79, 77, 75][i % 13],
                 2.4, -0.5 + 1.0 * ((i % 3) / 2.0), 0.56) for i in range(12)],
        pad_style="strings", bass_style="pedal", lead_style="glass", wet=0.44
    )

    # 5. space-wonder: Starlight Cartography (D Major luminous bells & floating harp)
    render_suite(
        "space-wonder", bpm=88, bars=8,
        chords=[[50, 57, 62, 66], [52, 59, 64, 67], [47, 54, 59, 62], [45, 52, 57, 61]],
        melody=[(i * 1.5, [74, 78, 81, 86, 85, 81, 78, 76, 74, 79, 83, 81, 78, 76, 73, 74][i % 16],
                 1.5, -0.35 + 0.7 * ((i % 4) / 3.0), 0.52) for i in range(21)],
        pad_style="warm", bass_style="pedal", lead_style="celesta", arp_style="harp", wet=0.40
    )

    # 6. space-nebula: Amber Dust (Eb Lydian slow analog nebula drift)
    render_suite(
        "space-nebula", bpm=72, bars=8,
        chords=[[51, 58, 63, 67], [53, 60, 65, 69], [48, 55, 60, 63], [46, 53, 58, 62]],
        melody=[(i * 2.0, [75, 79, 81, 82, 79, 77, 75, 74, 79, 82, 84, 82, 79, 77, 74, 75][i % 16],
                 2.1, -0.4 if i % 2 else 0.4, 0.50) for i in range(16)],
        pad_style="warm", bass_style="pedal", lead_style="rhodes", wet=0.46
    )

    # 7. space-relic: Precursor Ruins (E Phrygian ancient marimba & brass swells)
    render_suite(
        "space-relic", bpm=82, bars=8,
        chords=[[52, 55, 59, 64], [53, 57, 60, 64], [50, 53, 57, 62], [52, 55, 59, 62]],
        melody=[(i * 1.0, [76, 77, 79, 83, 79, 77, 76, 74, 72, 74, 76, 79, 77, 76, 74, 76][i % 16],
                 0.9, -0.45 + 0.9 * ((i % 4) / 3.0), 0.48) for i in range(32)],
        pad_style="brass", bass_style="octaves", lead_style="marimba", perc="timpani", wet=0.38
    )

    # 8. orbit-prism: Prism Horizon (A Major sparkling diamond arpeggio & glass shimmer)
    render_suite(
        "orbit-prism", bpm=90, bars=8,
        chords=[[57, 61, 64, 68], [54, 57, 61, 64], [50, 54, 57, 61], [52, 56, 59, 64]],
        melody=[(i * 1.5, [81, 85, 88, 92, 88, 85, 83, 81, 78, 81, 85, 88, 86, 85, 83, 81][i % 16],
                 1.4, -0.5 + 1.0 * ((i % 5) / 4.0), 0.52) for i in range(21)],
        pad_style="warm", bass_style="pedal", lead_style="glass", arp_style="celesta", wet=0.42
    )

    # 9. orbit-obsidian: Obsidian Tide (C Minor moody analog pulse & resonant melody)
    render_suite(
        "orbit-obsidian", bpm=78, bars=8,
        chords=[[48, 51, 55, 60], [44, 48, 51, 55], [46, 50, 53, 58], [43, 47, 50, 55]],
        melody=[(i * 2.0, [72, 75, 74, 70, 72, 67, 68, 70, 72, 79, 77, 75, 74, 72, 70, 72][i % 16],
                 1.9, -0.3 if i % 2 else 0.3, 0.54) for i in range(16)],
        pad_style="strings", bass_style="pulse8", lead_style="synth", perc="heartbeat", wet=0.40
    )

    # 10. orbit-frontier: Wild Frontier (F Lydian adventurous explorer marimba & flute)
    render_suite(
        "orbit-frontier", bpm=96, bars=8,
        chords=[[53, 57, 60, 64], [55, 59, 62, 67], [50, 53, 57, 60], [48, 52, 55, 60]],
        melody=[(i * 1.5, [77, 81, 83, 84, 81, 79, 77, 76, 79, 84, 86, 84, 81, 79, 76, 77][i % 16],
                 1.4, -0.35 + 0.7 * ((i % 4) / 3.0), 0.52) for i in range(21)],
        pad_style="strings", bass_style="octaves", lead_style="flute", arp_style="marimba", perc="pulse", wet=0.34
    )

    # 11. underspace-2: The Amber Graveyard (D Minor dark cathedral choir & haunted glass)
    render_suite(
        "underspace-2", bpm=66, bars=8,
        chords=[[50, 53, 57, 62], [46, 50, 53, 57], [48, 51, 55, 60], [45, 49, 52, 57]],
        melody=[(i * 2.5, [74, 77, 76, 72, 74, 69, 70, 72, 74, 81, 79, 77, 76][i % 13],
                 2.6, -0.45 if i % 2 else 0.45, 0.50) for i in range(12)],
        pad_style="choir", bass_style="abyss", lead_style="glass", perc="heartbeat", wet=0.48
    )

    print("All 11 Pale Drift 10.0 music tracks synthesized cleanly!")


if __name__ == "__main__":
    main()
