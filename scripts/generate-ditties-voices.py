#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Synthesize Pale Drift 4.0 Master Edition Audio:
  Part A — 15 Original Ship Victory Fanfares (base/music/ditty-*.ogg)
           + Seamless Looping Red Alert Klaxon (base/music/redalert.ogg)
  Part B — 17 Faction Harmonic Alien Speech Voices x 3 Expressive Phrase Variants
           (base/comm/voices/voice_<faction>_<0..2>.ogg + voices.snd)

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
VOICE_DIR = ADDON_BASE / "comm" / "voices"
SR = 22050


def midi_to_hz(m: float) -> float:
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))


def write_ogg_stereo(buf_l: np.ndarray, buf_r: np.ndarray, out_path: Path, quality: str = "2"):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    peak = max(float(np.max(np.abs(buf_l))), float(np.max(np.abs(buf_r))), 1e-6)
    scale = min(1.0, 0.88 / peak)
    l16 = np.clip(buf_l * scale * 32767.0, -32767, 32767).astype(np.int16)
    r16 = np.clip(buf_r * scale * 32767.0, -32767, 32767).astype(np.int16)
    interleaved = np.empty(len(l16) * 2, dtype=np.int16)
    interleaved[0::2] = l16
    interleaved[1::2] = r16
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp_path = Path(tmp.name)
    try:
        with wave.open(str(tmp_path), "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes(interleaved.tobytes())
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp_path),
             "-c:a", "libvorbis", "-q:a", quality, str(out_path)],
            check=True,
        )
    finally:
        if tmp_path.exists():
            tmp_path.unlink()


def write_ogg_mono(buf: np.ndarray, out_path: Path, quality: str = "1"):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    peak = max(float(np.max(np.abs(buf))), 1e-6)
    scale = min(1.0, 0.72 / peak)  # slightly gentler so alien voices sit warmly beneath music
    s16 = np.clip(buf * scale * 32767.0, -32767, 32767).astype(np.int16)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp_path = Path(tmp.name)
    try:
        with wave.open(str(tmp_path), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes(s16.tobytes())
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp_path),
             "-c:a", "libvorbis", "-q:a", quality, str(out_path)],
            check=True,
        )
    finally:
        if tmp_path.exists():
            tmp_path.unlink()


def mix_mono_into(dst: np.ndarray, start_s: float, sig: np.ndarray, gain: float = 1.0):
    i0 = int(round(start_s * SR))
    if i0 >= len(dst):
        return
    n = min(len(sig), len(dst) - i0)
    if n > 0:
        dst[i0:i0 + n] += sig[:n] * gain


def mix_stereo(bl: np.ndarray, br: np.ndarray, start_s: float, sig: np.ndarray, pan: float = 0.0, gain: float = 1.0):
    i0 = int(round(start_s * SR))
    if i0 >= len(bl):
        return
    n = min(len(sig), len(bl) - i0)
    if n <= 0:
        return
    gl = gain * math.cos((pan + 1.0) * math.pi * 0.25)
    gr = gain * math.sin((pan + 1.0) * math.pi * 0.25)
    bl[i0:i0 + n] += sig[:n] * gl
    br[i0:i0 + n] += sig[:n] * gr


def tone(midi: float, dur: float, timbre: str = "brass", slide_to: float = None) -> np.ndarray:
    n = max(16, int(round(dur * SR)))
    t = np.arange(n, dtype=np.float32) / SR
    f0 = midi_to_hz(midi)
    if slide_to is not None:
        f1 = midi_to_hz(slide_to)
        freqs = np.linspace(f0, f1, n, dtype=np.float32)
        ph = 2.0 * np.pi * np.cumsum(freqs) / SR
    else:
        ph = 2.0 * np.pi * f0 * t

    if timbre == "brass":
        sig = 0.55 * np.sin(ph) + 0.30 * np.sin(2 * ph) + 0.18 * np.sin(3 * ph) + 0.10 * np.sin(4 * ph)
        env = np.minimum(1.0, t / 0.025) * np.exp(-t * (1.8 / max(0.2, dur)))
    elif timbre == "bell":
        mod = 1.8 * np.exp(-t * 5.0) * np.sin(2.0 * ph)
        sig = 0.72 * np.sin(ph + mod) + 0.24 * np.sin(2.0 * ph) * np.exp(-t * 3.5)
        env = np.minimum(1.0, t / 0.008) * np.exp(-t * (3.2 / max(0.2, dur)))
    elif timbre == "organ":
        sig = 0.50 * np.sin(ph) + 0.28 * np.sin(2 * ph) + 0.20 * np.sin(0.5 * ph) + 0.14 * np.sin(3 * ph)
        env = np.minimum(1.0, t / 0.04) * np.minimum(1.0, (dur - t) / 0.08)
    elif timbre == "wood":
        mod = 1.4 * np.exp(-t * 14.0) * np.sin(3.0 * ph)
        sig = np.sin(ph + mod)
        env = np.minimum(1.0, t / 0.005) * np.exp(-t * 9.0)
    elif timbre == "synth":
        sig = np.tanh(1.6 * (0.65 * np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)))
        env = np.minimum(1.0, t / 0.015) * np.exp(-t * (2.4 / max(0.2, dur)))
    elif timbre == "growl":
        sig = np.tanh(2.4 * (0.6 * np.sin(ph) + 0.4 * np.sin(1.5 * ph) + 0.3 * np.sin(3 * ph)))
        env = np.minimum(1.0, t / 0.015) * np.exp(-t * (2.2 / max(0.2, dur)))
    elif timbre == "chime_ice":
        mod = 2.6 * np.exp(-t * 2.8) * np.sin(2.756 * ph)
        sig = 0.65 * np.sin(ph + mod) + 0.20 * np.sin(0.5 * ph)
        env = np.minimum(1.0, t / 0.05) * np.exp(-t * (2.0 / max(0.3, dur)))
    else:
        sig = np.sin(ph) + 0.25 * np.sin(2 * ph)
        env = np.minimum(1.0, t / 0.01) * np.exp(-t * 4.0)

    fade = min(n, 128)
    env[-fade:] *= np.linspace(1.0, 0.0, fade)
    return sig * env


def add_simple_reverb(bl: np.ndarray, br: np.ndarray, wet: float = 0.22):
    out_l = bl.copy()
    out_r = br.copy()
    for ms, g in [(55, 0.42), (112, 0.28), (185, 0.16)]:
        d = int(ms * SR / 1000)
        if d < len(bl):
            out_l[d:] += br[:-d] * g * wet
            out_r[d:] += bl[:-d] * g * wet
    return out_l, out_r


def build_ditties_and_redalert():
    """Synthesize 15 unique ~2.6s ship victory fanfares + seamless 4.0s music.redalert."""
    print("Synthesizing 15 Pale Drift Ship Victory Fanfares + Red Alert...")

    # (slug, timbre, notes=[(start, midi, dur, pan, gain, slide_to)], chord_notes=[midi...], dur)
    ditties = [
        ("flagship", "brass", [
            (0.00, 62, 0.24, -0.2, 0.7, None), (0.22, 69, 0.24, 0.0, 0.75, None),
            (0.44, 74, 0.30, 0.2, 0.85, None), (0.72, 76, 0.24, 0.1, 0.8, None),
            (0.95, 81, 1.35, 0.0, 0.95, None),
        ], [50, 62, 69, 74], 2.55),
        ("arilou", "bell", [
            (0.00, 76, 0.45, -0.5, 0.65, None), (0.14, 80, 0.45, -0.2, 0.65, None),
            (0.28, 83, 0.45, 0.1, 0.70, None), (0.42, 88, 0.55, 0.4, 0.78, None),
            (0.60, 92, 0.70, 0.0, 0.82, None), (0.85, 95, 1.40, 0.0, 0.85, None),
        ], [64, 71, 76], 2.50),
        ("chmmr", "organ", [
            (0.00, 55, 0.50, -0.3, 0.75, None), (0.35, 62, 0.50, 0.3, 0.75, None),
            (0.70, 67, 0.55, 0.0, 0.85, None), (1.05, 74, 1.35, 0.0, 0.92, None),
        ], [43, 55, 62, 71], 2.65),
        ("druuge", "growl", [
            (0.00, 45, 0.22, -0.3, 0.85, None), (0.20, 45, 0.18, 0.3, 0.80, None),
            (0.38, 48, 0.24, -0.2, 0.85, None), (0.62, 52, 0.26, 0.2, 0.88, None),
            (0.88, 57, 1.25, 0.0, 0.95, None),
        ], [33, 45, 52], 2.40),
        ("kohrah", "chime_ice", [
            (0.00, 61, 0.55, -0.4, 0.72, 60), (0.42, 54, 0.60, 0.4, 0.75, None),
            (0.92, 48, 1.45, 0.0, 0.88, 46),
        ], [36, 42, 54], 2.65),
        ("melnorme", "synth", [
            (0.00, 60, 0.16, -0.3, 0.7, None), (0.15, 63, 0.16, -0.1, 0.72, None),
            (0.30, 66, 0.16, 0.1, 0.74, None), (0.45, 67, 0.20, 0.3, 0.78, None),
            (0.65, 70, 0.20, -0.2, 0.80, None), (0.85, 74, 1.20, 0.0, 0.88, None),
        ], [48, 55, 63, 70], 2.35),
        ("orz", "wood", [
            (0.00, 67, 0.14, -0.4, 0.8, 72), (0.16, 74, 0.14, 0.4, 0.8, 70),
            (0.32, 71, 0.16, -0.3, 0.85, 76), (0.50, 79, 0.22, 0.3, 0.85, 74),
            (0.75, 81, 0.30, 0.0, 0.9, 86), (1.05, 83, 0.90, 0.0, 0.85, None),
        ], [55, 62, 71], 2.25),
        ("slylandro", "bell", [
            (0.00, 72, 0.11, -0.4, 0.75, None), (0.11, 79, 0.11, 0.4, 0.75, None),
            (0.22, 84, 0.11, -0.3, 0.75, None), (0.33, 79, 0.11, 0.3, 0.75, None),
            (0.45, 86, 0.14, 0.0, 0.82, None), (0.60, 91, 0.18, 0.0, 0.85, None),
            (0.80, 96, 1.15, 0.0, 0.82, None),
        ], [60, 67, 72], 2.25),
        ("spathi", "wood", [
            (0.00, 58, 0.13, -0.3, 0.82, None), (0.13, 61, 0.13, 0.3, 0.82, None),
            (0.26, 65, 0.13, -0.3, 0.85, None), (0.39, 61, 0.13, 0.3, 0.80, None),
            (0.52, 70, 0.18, 0.0, 0.88, 65), (0.74, 73, 0.30, 0.0, 0.90, 77),
            (1.10, 53, 0.55, 0.0, 0.85, 48),
        ], [46, 53], 2.15),
        ("supox", "wood", [
            (0.00, 60, 0.20, -0.3, 0.75, None), (0.18, 64, 0.20, 0.0, 0.78, None),
            (0.36, 67, 0.22, 0.3, 0.80, None), (0.58, 72, 0.28, -0.2, 0.85, None),
            (0.86, 76, 1.20, 0.0, 0.88, None),
        ], [48, 55, 64], 2.35),
        ("syreen", "synth", [
            (0.00, 64, 0.26, -0.3, 0.72, None), (0.24, 67, 0.26, 0.3, 0.75, None),
            (0.48, 71, 0.32, -0.1, 0.82, None), (0.80, 76, 1.35, 0.0, 0.90, None),
        ], [52, 59, 64, 71], 2.45),
        ("umgah", "synth", [
            (0.00, 65, 0.18, -0.4, 0.78, 71), (0.20, 72, 0.18, 0.4, 0.78, 66),
            (0.42, 68, 0.22, -0.2, 0.82, 75), (0.68, 77, 0.32, 0.2, 0.85, 70),
            (1.02, 74, 1.00, 0.0, 0.85, 79),
        ], [50, 57, 62], 2.30),
        ("urquan", "brass", [
            (0.00, 50, 0.32, -0.3, 0.85, None), (0.32, 53, 0.32, 0.3, 0.85, None),
            (0.64, 57, 0.38, 0.0, 0.90, None), (1.02, 62, 1.35, 0.0, 0.95, None),
        ], [38, 50, 57, 62], 2.60),
        ("utwig", "bell", [
            (0.00, 69, 0.28, -0.3, 0.75, None), (0.22, 73, 0.28, 0.0, 0.78, None),
            (0.44, 76, 0.34, 0.3, 0.82, None), (0.74, 81, 0.42, -0.1, 0.88, None),
            (1.06, 85, 1.30, 0.0, 0.92, None),
        ], [57, 64, 69, 73], 2.60),
        ("human", "brass", [
            (0.00, 60, 0.20, -0.2, 0.75, None), (0.20, 64, 0.20, 0.0, 0.78, None),
            (0.40, 67, 0.24, 0.2, 0.82, None), (0.64, 72, 0.24, 0.0, 0.85, None),
            (0.88, 76, 1.25, 0.0, 0.92, None),
        ], [48, 55, 60, 67], 2.40),
    ]

    for slug, timbre, notes, chord, dur in ditties:
        n = int(dur * SR)
        bl = np.zeros(n, dtype=np.float32)
        br = np.zeros(n, dtype=np.float32)
        for st, m, nd, pan, g, sl in notes:
            mix_stereo(bl, br, st, tone(m, nd, timbre, sl), pan=pan, gain=g)
        # Warm resolving harmonic chord under the final cadence
        chord_start = notes[-1][0]
        chord_dur = max(0.6, dur - chord_start - 0.08)
        for idx, cm in enumerate(chord):
            pan = -0.35 + 0.7 * (idx / max(1, len(chord) - 1))
            mix_stereo(bl, br, chord_start, tone(cm, chord_dur, "organ"), pan=pan, gain=0.28)
        bl, br = add_simple_reverb(bl, br, wet=0.25)
        out = MUSIC_DIR / f"ditty-{slug}.ogg"
        write_ogg_stereo(bl, br, out, quality="2")
        print(f"  [OK] {out.relative_to(ADDON_BASE)} ({out.stat().st_size // 1024} KB)")

    # Red Alert: 4.0s seamless looping urgent Pale Drift klaxon & sub-bass pulse
    dur = 4.0
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    bl = np.zeros(n, dtype=np.float32)
    br = np.zeros(n, dtype=np.float32)
    # 4 tense 1-second klaxon cycles
    for b in range(4):
        st = b * 1.0
        # Sweeping dual-oscillator alert pulse
        mix_stereo(bl, br, st + 0.00, tone(69, 0.34, "synth", slide_to=63), pan=-0.25, gain=0.72)
        mix_stereo(bl, br, st + 0.02, tone(63, 0.34, "brass", slide_to=57), pan=0.25, gain=0.55)
        # Deep hull sonar thump
        mix_stereo(bl, br, st + 0.00, tone(38, 0.45, "growl"), pan=0.0, gain=0.68)
        mix_stereo(bl, br, st + 0.50, tone(41, 0.35, "growl"), pan=0.0, gain=0.52)
        # Crisp high warning radar ping
        mix_stereo(bl, br, st + 0.50, tone(81, 0.16, "bell"), pan=0.35 if b % 2 else -0.35, gain=0.38)
    # Wrap-around reverb for seamless loop
    out_l = bl.copy()
    out_r = br.copy()
    for ms, g in [(75, 0.30), (160, 0.18)]:
        d = int(ms * SR / 1000)
        out_l += np.roll(br, d) * g
        out_r += np.roll(bl, d) * g
    ra_out = MUSIC_DIR / "redalert.ogg"
    write_ogg_stereo(out_l, out_r, ra_out, quality="2")
    print(f"  [OK] {ra_out.relative_to(ADDON_BASE)} ({ra_out.stat().st_size // 1024} KB)")


def synth_vocal_syllable(f0: float, f1: float, dur: float, style: str, rng: np.random.Generator) -> np.ndarray:
    """Synthesize a single expressive Undertale / Star Fox style alien vocal syllable."""
    n = max(64, int(round(dur * SR)))
    t = np.arange(n, dtype=np.float32) / SR
    # Smooth pitch inflection
    curve = f0 + (f1 - f0) * (0.5 - 0.5 * np.cos(np.pi * t / max(1e-4, dur)))
    if style == "quiver":
        curve = curve * (1.0 + 0.045 * np.sin(2.0 * np.pi * 24.0 * t))
    elif style == "bubble":
        curve = curve * (1.0 + 0.12 * np.sin(2.0 * np.pi * 14.0 * t))
    elif style == "warble":
        curve = curve * (1.0 + 0.03 * np.sin(2.0 * np.pi * 9.5 * t))
    ph = 2.0 * np.pi * np.cumsum(curve) / SR

    if style == "crystal":
        mod = 1.6 * np.exp(-t * 8.0) * np.sin(2.0 * ph)
        sig = 0.70 * np.sin(ph + mod) + 0.28 * np.sin(2.0 * ph) + 0.14 * np.sin(3.0 * ph)
    elif style == "whisper":
        noise = rng.standard_normal(n).astype(np.float32)
        # Band-shaping via sin-modulated breath + glassy ice tone
        sig = 0.48 * np.sin(ph) + 0.25 * np.sin(2.71 * ph) + 0.35 * noise * np.sin(2.0 * np.pi * (f0 * 1.4) * t)
    elif style == "bark":
        sig = np.tanh(2.5 * (0.60 * np.sin(ph) + 0.42 * np.sin(2.0 * ph) + 0.28 * np.sin(3.0 * ph)))
        sig += 0.08 * rng.standard_normal(n).astype(np.float32) * np.exp(-t * 18.0)
    elif style == "radio":
        sig = np.tanh(1.8 * (0.65 * np.sin(ph) + 0.32 * np.sin(2.0 * ph) + 0.18 * np.sin(3.0 * ph)))
        sig += 0.06 * rng.standard_normal(n).astype(np.float32)
    elif style == "wood":
        mod = 1.1 * np.exp(-t * 16.0) * np.sin(2.5 * ph)
        sig = 0.85 * np.sin(ph + mod) + 0.18 * np.sin(2.0 * ph)
    elif style == "beep":
        sig = 0.72 * np.sin(ph) + 0.24 * np.sign(np.sin(ph)) * 0.35
    elif style == "organ":
        sig = 0.50 * np.sin(ph) + 0.30 * np.sin(2.0 * ph) + 0.22 * np.sin(1.5 * ph) + 0.16 * np.sin(0.5 * ph)
    elif style == "static":
        sig = 0.65 * np.sin(ph + 1.2 * np.sin(3.1 * ph)) + 0.18 * rng.standard_normal(n).astype(np.float32)
    else:
        # Warm formant-like vocal tone (harmonic cluster)
        sig = 0.62 * np.sin(ph) + 0.32 * np.sin(2.0 * ph) + 0.16 * np.sin(3.0 * ph) + 0.08 * np.sin(4.0 * ph)

    # Crisp syllable envelope
    atk = min(0.014, dur * 0.22)
    rel = min(0.032, dur * 0.35)
    env = np.ones(n, dtype=np.float32)
    na = max(1, int(atk * SR))
    nr = max(1, int(rel * SR))
    env[:na] = np.linspace(0.0, 1.0, na)
    env[-nr:] *= np.linspace(1.0, 0.0, nr)
    return sig * env


# Ordered list MUST match engine/src/uqm/comm.c faction voice table (indices 0..16)!
FACTION_VOICE_SPECS = [
    # 0: commander (Caretaker Laleel — warm clear harmonic crystal-voice)
    ("commander", "warm",    [64, 67, 69, 71, 67], 0.105, 0.025),
    # 1: starbase (Lantern Operations — warm bell-intercom cadence)
    ("starbase",  "crystal", [62, 67, 69, 74, 69], 0.100, 0.028),
    # 2: arilou (Arilou Watchers — high silver celesta warbles)
    ("arilou",    "warble",  [76, 80, 83, 88, 83, 80], 0.085, 0.020),
    # 3: utwig (Veshari Conclave — radiant singing crystal chimes)
    ("utwig",     "crystal", [69, 73, 76, 81, 76], 0.115, 0.022),
    # 4: supox (Mycelid Chorus — organic woody marimba-flute syllables)
    ("supox",     "wood",    [60, 64, 67, 69, 64, 60], 0.092, 0.024),
    # 5: druuge (Korrak Syndicate — gruff low foundry barks)
    ("druuge",    "bark",    [43, 46, 48, 43, 45], 0.110, 0.032),
    # 6: syreen (Archivist Vance — crisp radio-filtered human cadence)
    ("syreen",    "radio",   [59, 62, 64, 62, 57], 0.095, 0.026),
    # 7: urquan (Iron Penitents — deep solemn baritone brass chants)
    ("urquan",    "organ",   [45, 48, 50, 45], 0.155, 0.035),
    # 8: kohrah (The Stillness — eerie icy breathy whisper-chimes)
    ("kohrah",    "whisper", [54, 53, 48, 47], 0.165, 0.035),
    # 9: chmmr (Lattice Architects — stately resonant crystalline organ)
    ("chmmr",     "organ",   [55, 62, 67, 62], 0.150, 0.030),
    # 10: melnorme (Trader Krell — sly jazzy chromatic merchant glides)
    ("melnorme",  "warm",    [60, 63, 66, 67, 70, 67], 0.088, 0.022),
    # 11: orz (Orz Unmasked — bubbly pitch-bending aquatic chirps)
    ("orz",       "bubble",  [67, 74, 71, 79, 72, 76], 0.082, 0.020),
    # 12: spathi (Scout Clench — fast quivering panicked squeaks)
    ("spathi",    "quiver",  [72, 77, 74, 79, 75, 72, 77], 0.068, 0.018),
    # 13: safeones (Spathi Refuge Council — frantic bureaucratic squawks)
    ("safeones",  "quiver",  [69, 74, 72, 76, 70, 74], 0.075, 0.020),
    # 14: talkpet (Echo Translator — dual-harmonic telepathic bell-trills)
    ("talkpet",   "crystal", [74, 79, 81, 86, 81], 0.095, 0.022),
    # 15: umgah (Static Cultists — mischievously warped pirate-radio sweeps)
    ("umgah",     "static",  [62, 68, 65, 72, 67], 0.090, 0.022),
    # 16: probe (Corrupted Relay Drone — sci-fi telemetry data beeps)
    ("probe",     "beep",    [79, 84, 76, 88, 79, 84], 0.065, 0.024),
]


def build_alien_voices():
    """Synthesize 17 faction voices x 3 expressive phrases = 51 mono OGG clips + voices.snd."""
    print("Synthesizing 17 Faction Harmonic Alien Speech Voices (51 OGG clips)...")
    VOICE_DIR.mkdir(parents=True, exist_ok=True)
    snd_entries = []
    total_bytes = 0

    for f_idx, (slug, style, scale, syl_dur, gap) in enumerate(FACTION_VOICE_SPECS):
        rng = np.random.default_rng(215908 + f_idx * 97)
        for v_idx in range(3):
            # Each variant shifts melodic contour slightly (declarative, inquisitive, emphatic)
            n_syls = 4 + (v_idx % 3)  # 4, 5, or 6 crisp syllables (~0.55s - 0.95s)
            total_dur = n_syls * (syl_dur + gap) + 0.18
            buf = np.zeros(int(round(total_dur * SR)), dtype=np.float32)

            cursor = 0.02
            for s in range(n_syls):
                m0 = scale[(s + v_idx * 2) % len(scale)]
                if v_idx == 1 and s == n_syls - 1:
                    m1 = m0 + 3  # rising question inflection
                elif v_idx == 2 and s == 0:
                    m1 = m0 + 2  # emphatic opening
                else:
                    m1 = m0 + float(rng.choice([-2, -1, 0, 1, 2]))
                d_j = syl_dur * float(rng.uniform(0.85, 1.18))
                syl = synth_vocal_syllable(midi_to_hz(m0), midi_to_hz(m1), d_j, style, rng)
                mix_mono_into(buf, cursor, syl, gain=0.85 if s < n_syls - 1 else 0.78)
                cursor += d_j + gap * float(rng.uniform(0.8, 1.25))

            # Subtle metallic room echo so voices blend naturally into bridge comm audio
            d1 = int(0.048 * SR)
            if d1 < len(buf):
                buf[d1:] += buf[:-d1] * 0.22

            fname = f"voice_{slug}_{v_idx}.ogg"
            out_path = VOICE_DIR / fname
            write_ogg_mono(buf, out_path, quality="1")
            total_bytes += out_path.stat().st_size
            snd_entries.append(fname)

    (VOICE_DIR / "voices.snd").write_text("\n".join(snd_entries) + "\n", encoding="utf-8")
    print(f"  [OK] base/comm/voices/voices.snd ({len(snd_entries)} clips, {total_bytes // 1024} KB total)")


def main():
    build_ditties_and_redalert()
    build_alien_voices()
    print("Done! All Pale Drift 4.0 fanfares, Red Alert, and 17 faction harmonic voices ready.")


if __name__ == "__main__":
    main()
