#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Synthesize original, lush, mathematically seamless looping OGG Vorbis
soundtrack themes for UQM: Beyond the Pale Door (23 distinct tracks covering
title, HyperSpace, QuasiSpace, Lantern Waystation, Orbit, Combat, all 15
major comm factions, and Intro / Victory / Pale Silence cutscenes).

Uses /usr/bin/python3 (numpy) + ffmpeg (libvorbis).
"""

import math
import subprocess
import tempfile
import wave
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
ADDON_BASE = ROOT / "addon-src" / "pale-door" / "base"
SR = 22050


def midi_to_hz(m: float) -> float:
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))


def add_note_wrap(buf_l: np.ndarray, buf_r: np.ndarray, start_s: float, sig: np.ndarray, pan: float = 0.0, gain: float = 1.0):
    """Mix a mono note signal into stereo buffers with wrap-around looping."""
    n_total = len(buf_l)
    i0 = int(round(start_s * SR)) % n_total
    n = len(sig)
    gl = gain * math.cos((pan + 1.0) * math.pi * 0.25)
    gr = gain * math.sin((pan + 1.0) * math.pi * 0.25)
    if i0 + n <= n_total:
        buf_l[i0:i0 + n] += sig * gl
        buf_r[i0:i0 + n] += sig * gr
    else:
        first = n_total - i0
        buf_l[i0:] += sig[:first] * gl
        buf_r[i0:] += sig[:first] * gr
        rem = n - first
        buf_l[:rem] += sig[first:] * gl
        buf_r[:rem] += sig[first:] * gr


def synth_pad(midi: float, dur: float, brightness: float = 0.45) -> np.ndarray:
    """Warm detuned analog synth pad with soft attack/release and subtle vibrato."""
    n = max(16, int(round(dur * SR)))
    t = np.arange(n, dtype=np.float32) / SR
    f = midi_to_hz(midi)
    vib = 1.0 + 0.0028 * np.sin(2 * np.pi * 4.2 * t)
    ph1 = 2 * np.pi * f * np.cumsum(vib) / SR
    ph2 = 2 * np.pi * (f * 1.004) * t
    ph3 = 2 * np.pi * (f * 0.996) * t
    sig = (
        0.55 * np.sin(ph1)
        + 0.25 * np.sin(ph2)
        + 0.25 * np.sin(ph3)
        + brightness * 0.24 * np.sin(2.0 * ph1)
        + brightness * 0.10 * np.sin(3.0 * ph1)
        + 0.16 * np.sin(0.5 * ph1)
    )
    atk = min(0.35, dur * 0.28)
    rel = min(0.45, dur * 0.35)
    env = np.ones(n, dtype=np.float32)
    na = max(1, int(atk * SR))
    nr = max(1, int(rel * SR))
    env[:na] = np.linspace(0.0, 1.0, na) ** 1.4
    env[-nr:] *= np.linspace(1.0, 0.0, nr) ** 1.4
    return sig * env * 0.34


def synth_bell(midi: float, dur: float, fm_ratio: float = 2.0, fm_idx: float = 1.6) -> np.ndarray:
    """Crystalline FM chime / Precursor bell."""
    n = max(16, int(round(dur * SR)))
    t = np.arange(n, dtype=np.float32) / SR
    f = midi_to_hz(midi)
    mod_env = np.exp(-t * 4.5) * fm_idx
    mod = mod_env * np.sin(2 * np.pi * f * fm_ratio * t)
    sig = (
        0.72 * np.sin(2 * np.pi * f * t + mod)
        + 0.22 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t * 3.2)
        + 0.10 * np.sin(2 * np.pi * f * 3.0 * t) * np.exp(-t * 5.0)
    )
    env = np.exp(-t * (2.6 / max(0.35, dur)))
    na = min(n, max(1, int(0.008 * SR)))
    env[:na] *= np.linspace(0.0, 1.0, na)
    env[-min(n, 64):] *= np.linspace(1.0, 0.0, min(n, 64))
    return sig * env * 0.42


def synth_bass(midi: float, dur: float, punch: float = 0.65) -> np.ndarray:
    """Warm punchy retro-sci-fi analog bass."""
    n = max(16, int(round(dur * SR)))
    t = np.arange(n, dtype=np.float32) / SR
    f = midi_to_hz(midi)
    filt = np.exp(-t * 8.0) * punch
    sig = (
        0.72 * np.sin(2 * np.pi * f * t)
        + (0.28 + 0.30 * filt) * np.sin(2 * np.pi * 2 * f * t)
        + (0.10 + 0.22 * filt) * np.sin(2 * np.pi * 3 * f * t)
        + 0.12 * filt * np.sin(2 * np.pi * 4 * f * t)
    )
    env = np.exp(-t * (1.8 / max(0.2, dur)))
    na = min(n, max(1, int(0.006 * SR)))
    nr = min(n, max(1, int(0.03 * SR)))
    env[:na] *= np.linspace(0.0, 1.0, na)
    env[-nr:] *= np.linspace(1.0, 0.0, nr)
    return sig * env * 0.48


def synth_lead(midi: float, dur: float, timbre: str = "warm") -> np.ndarray:
    """Expressive melodic synth lead (warm / glass / brass / pluck)."""
    n = max(16, int(round(dur * SR)))
    t = np.arange(n, dtype=np.float32) / SR
    f = midi_to_hz(midi)
    vib_amt = np.clip((t - 0.10) * 3.5, 0.0, 1.0) * 0.0055
    phase = 2 * np.pi * f * np.cumsum(1.0 + vib_amt * np.sin(2 * np.pi * 5.2 * t)) / SR
    if timbre == "brass":
        sig = 0.55 * np.sin(phase) + 0.30 * np.sin(2 * phase) + 0.18 * np.sin(3 * phase) + 0.10 * np.sin(4 * phase)
        atk = 0.06
    elif timbre == "glass":
        sig = 0.65 * np.sin(phase) + 0.25 * np.sin(2 * phase) * np.exp(-t * 2.0) + 0.16 * np.sin(4 * phase) * np.exp(-t * 4.0)
        atk = 0.015
    elif timbre == "pluck":
        sig = 0.68 * np.sin(phase) + 0.32 * np.sin(2 * phase) * np.exp(-t * 7.0) + 0.16 * np.sin(3 * phase) * np.exp(-t * 10.0)
        atk = 0.004
    else:
        sig = 0.64 * np.sin(phase) + 0.24 * np.sin(2 * phase) + 0.10 * np.sin(3 * phase)
        atk = 0.035

    env = np.ones(n, dtype=np.float32)
    if timbre == "pluck":
        env = np.exp(-t * (3.6 / max(0.15, dur)))
    else:
        env = np.exp(-t * 0.85)
    na = min(n, max(1, int(atk * SR)))
    nr = min(n, max(1, int(min(0.08, dur * 0.25) * SR)))
    env[:na] *= np.linspace(0.0, 1.0, na)
    env[-nr:] *= np.linspace(1.0, 0.0, nr)
    return sig * env * 0.38


def synth_kick() -> np.ndarray:
    n = int(0.18 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    f = 46.0 + 115.0 * np.exp(-t * 32.0)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 16.0) * 0.68


def synth_snare(seed: int = 1) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(0.14 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    noise = rng.standard_normal(n).astype(np.float32)
    tone = np.sin(2 * np.pi * 195.0 * t) * np.exp(-t * 24.0)
    return (noise * 0.42 * np.exp(-t * 22.0) + tone * 0.35) * 0.55


def synth_hat(seed: int = 2) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(0.045 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    noise = rng.standard_normal(n).astype(np.float32)
    # High-pass difference for crisp shimmer
    hp = np.diff(noise, prepend=0.0)
    return hp * np.exp(-t * 75.0) * 0.22


def synth_anvil() -> np.ndarray:
    """Metallic foundry clang for Korrak Prime."""
    n = int(0.28 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    sig = (
        0.5 * np.sin(2 * np.pi * 412.0 * t)
        + 0.35 * np.sin(2 * np.pi * 689.0 * t)
        + 0.25 * np.sin(2 * np.pi * 1147.0 * t)
        + 0.18 * np.sin(2 * np.pi * 1831.0 * t)
    )
    return sig * np.exp(-t * 11.5) * 0.38


def apply_wrap_reverb(buf_l: np.ndarray, buf_r: np.ndarray, mix: float = 0.32):
    """Lush ping-pong stereo delay/reverb with modulo wrap for click-free loops."""
    n = len(buf_l)
    wet_l = np.zeros(n, dtype=np.float32)
    wet_r = np.zeros(n, dtype=np.float32)
    taps = [
        (0.11, 0.36, 0.16),
        (0.19, 0.18, 0.32),
        (0.29, 0.26, 0.14),
        (0.41, 0.12, 0.24),
        (0.57, 0.16, 0.10),
        (0.73, 0.08, 0.14),
    ]
    for d_s, gl, gr in taps:
        shift = int(round(d_s * SR)) % n
        wet_l += np.roll(buf_l, shift) * gl + np.roll(buf_r, shift) * (gr * 0.45)
        wet_r += np.roll(buf_r, shift) * gr + np.roll(buf_l, shift) * (gl * 0.45)
    out_l = buf_l * (1.0 - mix * 0.35) + wet_l * mix
    out_r = buf_r * (1.0 - mix * 0.35) + wet_r * mix
    # Soft analog saturation & normalize
    peak = max(float(np.max(np.abs(out_l))), float(np.max(np.abs(out_r))), 1e-5)
    scale = min(1.35, 0.92 / peak)
    out_l = np.tanh(out_l * scale) * 0.88
    out_r = np.tanh(out_r * scale) * 0.88
    return out_l, out_r


def save_ogg(rel_path: str, buf_l: np.ndarray, buf_r: np.ndarray, quality: float = 2.0):
    dst = ADDON_BASE / rel_path
    dst.parent.mkdir(parents=True, exist_ok=True)
    stereo = np.empty((len(buf_l) * 2,), dtype=np.int16)
    stereo[0::2] = np.clip(buf_l * 32767.0, -32767, 32767).astype(np.int16)
    stereo[1::2] = np.clip(buf_r * 32767.0, -32767, 32767).astype(np.int16)
    with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
        with wave.open(tmp.name, "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes(stereo.tobytes())
        cmd = [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", tmp.name,
            "-c:a", "libvorbis", "-q:a", str(quality),
            str(dst),
        ]
        subprocess.run(cmd, check=True)
    kb = dst.stat().st_size / 1024.0
    print(f"  [OK] {rel_path:42s} ({len(buf_l)/SR:4.1f}s loop, {kb:5.1f} KB)")


def compose_track(
    rel_path: str,
    bpm: float,
    bars: int,
    chords: list,
    bass_pattern: list,
    arp_pattern: list,
    melody: list,
    timbre: str = "warm",
    drum_mode: str = "none",
    reverb_mix: float = 0.34,
    pad_bright: float = 0.42,
    bell_ratio: float = 2.0,
    pad_gain: float = 0.62,
):
    """Compose a full multi-track stereo seamless loop from musical score specs."""
    beat_s = 60.0 / bpm
    bar_s = beat_s * 4.0
    total_s = bar_s * bars
    n_samples = int(round(total_s * SR))
    buf_l = np.zeros(n_samples, dtype=np.float32)
    buf_r = np.zeros(n_samples, dtype=np.float32)

    # 1. Lush stereo chords
    for bar_i in range(bars):
        chord = chords[bar_i % len(chords)]
        t0 = bar_i * bar_s
        for idx, note in enumerate(chord):
            pan = -0.45 + 0.9 * (idx / max(1, len(chord) - 1))
            add_note_wrap(buf_l, buf_r, t0, synth_pad(note, bar_s * 1.06, pad_bright), pan=pan, gain=pad_gain / max(1, len(chord) * 0.55))

    # 2. Pulsing synth bass
    if bass_pattern:
        step_s = beat_s * 0.5
        total_steps = int(bars * 8)
        for s_i in range(total_steps):
            val = bass_pattern[s_i % len(bass_pattern)]
            if val is None:
                continue
            bar_i = s_i // 8
            root = chords[bar_i % len(chords)][0] - 12
            note = root + val
            add_note_wrap(buf_l, buf_r, s_i * step_s, synth_bass(note, step_s * 0.92), pan=-0.08, gain=0.68)

    # 3. Crystalline arpeggio / chime texture
    if arp_pattern:
        step_s = beat_s * 0.5
        total_steps = int(bars * 8)
        for s_i in range(total_steps):
            val = arp_pattern[s_i % len(arp_pattern)]
            if val is None:
                continue
            bar_i = s_i // 8
            chord = chords[bar_i % len(chords)]
            note = chord[val % len(chord)] + (12 if val >= len(chord) else 0)
            pan = 0.42 * math.sin(s_i * 0.85)
            add_note_wrap(buf_l, buf_r, s_i * step_s, synth_bell(note, step_s * 1.6, fm_ratio=bell_ratio), pan=pan, gain=0.38)

    # 4. Expressive melody line: list of (beat_pos, midi_note, dur_beats)
    for b_pos, midi, d_beats in melody:
        if b_pos >= bars * 4:
            continue
        t0 = b_pos * beat_s
        dur = d_beats * beat_s
        if timbre == "bell":
            sig = synth_bell(midi, dur * 1.2, fm_ratio=bell_ratio, fm_idx=1.8)
        else:
            sig = synth_lead(midi, dur * 0.96, timbre=timbre)
        add_note_wrap(buf_l, buf_r, t0, sig, pan=0.14, gain=0.62)

    # 5. Percussion layer
    if drum_mode != "none":
        kick = synth_kick()
        snare = synth_snare()
        hat = synth_hat()
        anvil = synth_anvil()
        for bar_i in range(bars):
            for step in range(8):
                t0 = bar_i * bar_s + step * (beat_s * 0.5)
                if drum_mode == "battle":
                    if step in (0, 3, 4):
                        add_note_wrap(buf_l, buf_r, t0, kick, pan=0.0, gain=0.62)
                    if step in (2, 6):
                        add_note_wrap(buf_l, buf_r, t0, snare, pan=0.05, gain=0.52)
                    add_note_wrap(buf_l, buf_r, t0, hat, pan=-0.22 if step % 2 == 0 else 0.22, gain=0.36)
                elif drum_mode == "foundry":
                    if step in (0, 4):
                        add_note_wrap(buf_l, buf_r, t0, kick, pan=0.0, gain=0.65)
                    if step in (2, 6):
                        add_note_wrap(buf_l, buf_r, t0, anvil, pan=0.25 if step == 2 else -0.25, gain=0.55)
                    if step in (1, 3, 5, 7):
                        add_note_wrap(buf_l, buf_r, t0, hat, pan=0.0, gain=0.28)
                elif drum_mode == "march":
                    if step in (0, 4):
                        add_note_wrap(buf_l, buf_r, t0, kick, pan=0.0, gain=0.58)
                    if step == 6:
                        add_note_wrap(buf_l, buf_r, t0, snare, pan=0.0, gain=0.35)
                elif drum_mode == "static":
                    if step in (0, 5):
                        add_note_wrap(buf_l, buf_r, t0, kick, pan=0.0, gain=0.45)
                    if step in (2, 3, 6):
                        add_note_wrap(buf_l, buf_r, t0, hat, pan=0.35 if step % 2 else -0.35, gain=0.42)

    out_l, out_r = apply_wrap_reverb(buf_l, buf_r, mix=reverb_mix)
    save_ogg(rel_path, out_l, out_r)


def build_all_soundtrack():
    print("Composing 23 original Pale Drift OGG Vorbis soundtrack themes...")

    # 1. Main Menu Overture — Beyond the Pale Door (D Dorian, 96 BPM, 8 bars = 20s)
    compose_track(
        "ui/mainmenu1.ogg", bpm=96, bars=8,
        chords=[[50, 57, 62, 65], [48, 55, 60, 64], [46, 53, 58, 62], [45, 52, 57, 64],
                [50, 57, 62, 65], [53, 60, 65, 69], [55, 62, 67, 71], [57, 64, 69, 73]],
        bass_pattern=[0, None, 0, 7, 0, None, 5, None],
        arp_pattern=[0, 1, 2, 3, 4, 3, 2, 1],
        melody=[
            (0, 74, 1.5), (1.5, 76, 0.5), (2, 77, 2.0),
            (4, 76, 1.5), (5.5, 74, 0.5), (6, 72, 2.0),
            (8, 70, 1.5), (9.5, 72, 0.5), (10, 74, 2.0),
            (12, 76, 3.0), (15, 74, 1.0),
            (16, 77, 1.5), (17.5, 79, 0.5), (18, 81, 2.0),
            (20, 79, 1.5), (21.5, 77, 0.5), (22, 76, 2.0),
            (24, 79, 2.0), (26, 77, 1.0), (27, 76, 1.0),
            (28, 74, 3.5),
        ],
        timbre="warm", drum_mode="none", reverb_mix=0.40, pad_bright=0.50,
    )

    # 2. HyperSpace — Sailing the Pale Drift (E minor, 112 BPM, 8 bars)
    compose_track(
        "nav/hyper.ogg", bpm=112, bars=8,
        chords=[[52, 59, 64, 67], [48, 55, 60, 64], [50, 57, 62, 66], [47, 54, 59, 66],
                [52, 59, 64, 67], [55, 62, 67, 71], [50, 57, 62, 66], [52, 59, 64, 71]],
        bass_pattern=[0, 0, 7, 0, 12, 0, 7, 5],
        arp_pattern=[0, 2, 3, 2, 1, 2, 4, 3],
        melody=[
            (0, 76, 2.0), (2, 79, 1.0), (3, 78, 1.0),
            (4, 76, 2.5), (6.5, 74, 1.5),
            (8, 74, 2.0), (10, 76, 1.0), (11, 78, 1.0),
            (12, 71, 3.0),
            (16, 76, 1.5), (17.5, 78, 0.5), (18, 79, 2.0),
            (20, 83, 2.0), (22, 81, 2.0),
            (24, 78, 2.0), (26, 76, 1.0), (27, 74, 1.0),
            (28, 76, 3.5),
        ],
        timbre="glass", drum_mode="none", reverb_mix=0.42, pad_bright=0.45,
    )

    # 3. QuasiSpace — Inside the Eddy (F# Lydian, 76 BPM, 6 bars)
    compose_track(
        "nav/quasispace.ogg", bpm=76, bars=6,
        chords=[[54, 61, 66, 70], [56, 63, 68, 71], [54, 60, 66, 70], [51, 58, 63, 68],
                [54, 61, 66, 73], [56, 61, 68, 72]],
        bass_pattern=[0, None, None, None, 7, None, None, None],
        arp_pattern=[3, None, 1, 4, None, 2, 0, None],
        melody=[
            (1, 78, 2.5), (5, 80, 2.5), (9, 82, 2.0), (11, 80, 1.5),
            (14, 75, 2.5), (18, 82, 2.0), (21, 78, 2.5),
        ],
        timbre="bell", drum_mode="none", reverb_mix=0.52, pad_bright=0.35, bell_ratio=3.0,
    )

    # 4. Lantern Waystation — Sanctuary Theme (A major, 92 BPM, 8 bars)
    compose_track(
        "ui/starbase.ogg", bpm=92, bars=8,
        chords=[[57, 61, 64, 69], [54, 57, 61, 66], [50, 57, 62, 66], [52, 56, 59, 64],
                [57, 61, 64, 69], [50, 54, 57, 62], [54, 57, 61, 64], [52, 56, 59, 68]],
        bass_pattern=[0, None, 7, None, 0, None, 5, None],
        arp_pattern=[0, 1, 2, 3, 2, 1, 3, 2],
        melody=[
            (0, 76, 1.5), (1.5, 73, 0.5), (2, 76, 2.0),
            (4, 78, 2.0), (6, 76, 2.0),
            (8, 74, 1.5), (9.5, 73, 0.5), (10, 71, 2.0),
            (12, 76, 3.0),
            (16, 81, 1.5), (17.5, 78, 0.5), (18, 76, 2.0),
            (20, 74, 2.0), (22, 73, 2.0),
            (24, 71, 1.5), (25.5, 73, 0.5), (26, 76, 2.0),
            (28, 73, 3.5),
        ],
        timbre="warm", drum_mode="none", reverb_mix=0.38, pad_bright=0.48,
    )

    # 5. Orbit & Solar Space — Uncharted Drift Worlds (C Dorian, 84 BPM, 6 bars)
    compose_track(
        "nav/orbit.ogg", bpm=84, bars=6,
        chords=[[48, 55, 60, 63], [53, 57, 60, 65], [46, 53, 58, 62], [48, 55, 60, 67],
                [51, 55, 58, 63], [50, 55, 59, 62]],
        bass_pattern=[0, None, None, 7, None, None, 0, None],
        arp_pattern=[0, None, 2, None, 3, 1, None, 2],
        melody=[
            (0, 72, 2.0), (2.5, 75, 1.5), (4, 77, 2.5),
            (8, 74, 2.0), (10, 72, 2.0), (12, 79, 3.0),
            (16, 75, 2.0), (18, 74, 2.0), (20, 72, 3.0),
        ],
        timbre="glass", drum_mode="none", reverb_mix=0.46, pad_bright=0.38,
    )

    # 6. Combat & Super Melee — Clash at the Cordon (D Phrygian, 136 BPM, 8 bars)
    compose_track(
        "battle/battle.ogg", bpm=136, bars=8,
        chords=[[50, 57, 62, 65], [51, 58, 63, 67], [48, 55, 60, 63], [50, 57, 62, 65],
                [50, 57, 62, 65], [53, 60, 65, 68], [51, 58, 63, 67], [45, 52, 57, 64]],
        bass_pattern=[0, 0, 12, 0, 7, 0, 10, 7],
        arp_pattern=[0, 1, 2, 3, 0, 2, 3, 1],
        melody=[
            (0, 74, 1.0), (1, 75, 0.5), (1.5, 74, 0.5), (2, 77, 1.0), (3, 74, 1.0),
            (4, 79, 1.5), (5.5, 77, 0.5), (6, 75, 2.0),
            (8, 72, 1.0), (9, 74, 0.5), (9.5, 75, 0.5), (10, 74, 1.0), (11, 70, 1.0),
            (12, 74, 3.0),
            (16, 81, 1.0), (17, 79, 1.0), (18, 77, 1.0), (19, 75, 1.0),
            (20, 77, 2.0), (22, 80, 2.0),
            (24, 79, 1.5), (25.5, 77, 0.5), (26, 75, 1.0), (27, 74, 1.0),
            (28, 76, 3.0),
        ],
        timbre="brass", drum_mode="battle", reverb_mix=0.26, pad_bright=0.58,
    )

    # 7. Arilou Watchers (B Lydian, 88 BPM)
    compose_track(
        "comm/arilou/arilou.ogg", bpm=88, bars=6,
        chords=[[59, 63, 66, 71], [61, 65, 68, 73], [59, 63, 66, 71], [56, 61, 64, 68],
                [59, 63, 66, 73], [61, 66, 70, 73]],
        bass_pattern=[0, None, None, None, 7, None, None, None],
        arp_pattern=[0, 2, 3, 4, 3, 2, 1, 3],
        melody=[(0, 83, 2.0), (2, 85, 2.0), (4, 87, 3.0), (8, 83, 2.0), (10, 81, 2.0), (12, 80, 3.0), (16, 85, 2.0), (18, 83, 2.0), (20, 82, 3.0)],
        timbre="bell", reverb_mix=0.48, bell_ratio=2.5,
    )

    # 8. Trader Krell / Melnorme (G Mixolydian, 108 BPM — playful sleuth merchant)
    compose_track(
        "comm/melnorme/melnorme.ogg", bpm=108, bars=6,
        chords=[[55, 59, 62, 65], [53, 57, 60, 64], [55, 59, 62, 67], [50, 54, 57, 62],
                [55, 59, 62, 65], [53, 57, 60, 62]],
        bass_pattern=[0, None, 7, 5, 0, None, 10, 7],
        arp_pattern=[0, None, 2, 1, None, 3, 2, None],
        melody=[(0, 79, 1.0), (1, 77, 0.5), (1.5, 76, 0.5), (2, 74, 1.5), (4, 77, 1.0), (5, 76, 1.0), (6, 72, 2.0),
                (8, 79, 1.0), (9, 81, 1.0), (10, 79, 1.0), (11, 77, 1.0), (12, 74, 3.0),
                (16, 79, 1.5), (17.5, 77, 0.5), (18, 74, 2.0), (20, 72, 2.0), (22, 74, 2.0)],
        timbre="pluck", reverb_mix=0.30,
    )

    # 9. Veshari Bell-Makers / Utwig (Eb major/minor, 90 BPM — crystalline bells)
    compose_track(
        "comm/utwig/utwig.ogg", bpm=90, bars=6,
        chords=[[51, 55, 58, 63], [48, 51, 55, 60], [56, 60, 63, 68], [58, 62, 65, 70],
                [51, 55, 58, 63], [53, 56, 60, 65]],
        bass_pattern=[0, None, None, 7, 0, None, None, None],
        arp_pattern=[0, 2, 3, 1, 4, 2, 3, 0],
        melody=[(0, 75, 2.0), (2, 79, 2.0), (4, 72, 3.0), (8, 80, 1.5), (9.5, 79, 0.5), (10, 77, 2.0),
                (12, 74, 3.0), (16, 75, 2.0), (18, 77, 2.0), (20, 79, 3.5)],
        timbre="bell", reverb_mix=0.50, bell_ratio=2.0,
    )

    # 10. Korrak Syndicate / Druuge (C minor, 116 BPM — industrial foundry groove)
    compose_track(
        "comm/druuge/druuge.ogg", bpm=116, bars=6,
        chords=[[48, 55, 60, 63], [46, 53, 58, 62], [44, 51, 56, 60], [43, 50, 55, 59],
                [48, 55, 60, 63], [46, 53, 58, 60]],
        bass_pattern=[0, 0, 3, 0, 7, 0, 10, 7],
        arp_pattern=[],
        melody=[(0, 60, 1.0), (1, 63, 1.0), (2, 67, 1.5), (4, 65, 1.0), (5, 63, 1.0), (6, 62, 1.5),
                (8, 60, 1.0), (9, 56, 1.0), (10, 58, 2.0), (12, 55, 3.0),
                (16, 67, 1.5), (17.5, 65, 0.5), (18, 63, 2.0), (20, 62, 2.0), (22, 60, 2.0)],
        timbre="brass", drum_mode="foundry", reverb_mix=0.25, pad_bright=0.60,
    )

    # 11. Mycelid Chorus / Supox (G major pentatonic, 100 BPM — organic glowing forest)
    compose_track(
        "comm/supox/supox.ogg", bpm=100, bars=6,
        chords=[[55, 59, 62, 67], [52, 55, 59, 64], [48, 52, 55, 60], [50, 54, 57, 62],
                [55, 59, 62, 67], [50, 55, 59, 62]],
        bass_pattern=[0, None, 7, None, 0, None, 5, None],
        arp_pattern=[0, 1, 3, 2, 1, 3, 2, 0],
        melody=[(0, 79, 1.0), (1, 81, 1.0), (2, 83, 2.0), (4, 79, 1.5), (5.5, 76, 0.5), (6, 74, 2.0),
                (8, 76, 2.0), (10, 79, 2.0), (12, 74, 3.0), (16, 79, 1.5), (17.5, 76, 0.5), (18, 74, 2.0), (20, 79, 3.5)],
        timbre="pluck", reverb_mix=0.40,
    )

    # 12. Archivist Vance & Echoes / Syreen (A minor, 80 BPM — poignant Faraday Chamber)
    compose_track(
        "comm/syreen/syreen.ogg", bpm=80, bars=6,
        chords=[[57, 60, 64, 69], [53, 57, 60, 65], [50, 53, 57, 62], [52, 56, 59, 64],
                [57, 60, 64, 67], [53, 57, 60, 64]],
        bass_pattern=[0, None, None, None, 7, None, None, None],
        arp_pattern=[0, 1, 2, None, 3, 2, 1, None],
        melody=[(0, 76, 2.5), (2.5, 72, 1.5), (4, 74, 2.0), (6, 72, 2.0),
                (8, 69, 2.5), (10.5, 71, 1.5), (12, 76, 3.0),
                (16, 79, 2.0), (18, 76, 2.0), (20, 72, 3.5)],
        timbre="warm", reverb_mix=0.46, pad_bright=0.36,
    )

    # 13. Iron Penitents / Ur-Quan (C# minor, 78 BPM — solemn Third Doctrine liturgy)
    compose_track(
        "comm/urquan/urquan.ogg", bpm=78, bars=6,
        chords=[[49, 56, 61, 64], [45, 52, 57, 61], [47, 54, 59, 63], [44, 51, 56, 60],
                [49, 56, 61, 64], [44, 51, 56, 61]],
        bass_pattern=[0, None, None, 0, 7, None, None, None],
        arp_pattern=[],
        melody=[(0, 61, 2.0), (2, 64, 2.0), (4, 69, 3.0), (8, 66, 2.0), (10, 64, 2.0),
                (12, 63, 3.0), (16, 68, 2.0), (18, 64, 2.0), (20, 61, 3.5)],
        timbre="brass", drum_mode="march", reverb_mix=0.42, pad_bright=0.52,
    )

    # 14. The Stillness / Kohr-Ah (F Phrygian, 66 BPM — icy haunting glass expanse)
    compose_track(
        "comm/kohrah/kohrah.ogg", bpm=66, bars=6,
        chords=[[41, 48, 53, 56], [42, 49, 54, 58], [41, 48, 53, 57], [40, 47, 52, 56],
                [41, 48, 53, 56], [39, 46, 51, 55]],
        bass_pattern=[0, None, None, None, None, None, 7, None],
        arp_pattern=[3, None, None, 1, None, None, 2, None],
        melody=[(1, 77, 3.0), (5, 73, 3.0), (9, 72, 3.0), (13, 68, 3.0), (17, 73, 2.5), (20, 72, 3.5)],
        timbre="glass", reverb_mix=0.56, pad_bright=0.25, bell_ratio=3.5,
    )

    # 15. Orz Unmasked (C Lydian Dominant, 124 BPM — quirky eccentric bounce)
    compose_track(
        "comm/orz/orz.ogg", bpm=124, bars=6,
        chords=[[48, 54, 58, 64], [50, 56, 60, 66], [48, 54, 58, 62], [52, 58, 62, 68],
                [48, 54, 58, 64], [46, 52, 58, 62]],
        bass_pattern=[0, None, 6, None, 10, 6, 0, None],
        arp_pattern=[0, 3, 1, 2, 4, 1, 3, 0],
        melody=[(0, 72, 0.5), (1, 78, 0.5), (2, 76, 1.0), (3, 70, 0.5),
                (4, 74, 1.0), (6, 80, 1.0), (8, 78, 0.5), (9, 72, 0.5), (10, 76, 1.5),
                (12, 82, 1.0), (14, 76, 1.5), (16, 78, 0.5), (17, 74, 0.5), (18, 72, 2.0), (21, 78, 2.0)],
        timbre="pluck", reverb_mix=0.34, bell_ratio=2.75,
    )

    # 16. Scout Clench / Spathi (A minor, 126 BPM — nervous tiptoeing comedy)
    compose_track(
        "comm/spathi/spathi.ogg", bpm=126, bars=6,
        chords=[[57, 60, 64], [56, 59, 64], [55, 59, 62], [53, 57, 60], [57, 60, 64], [52, 56, 59]],
        bass_pattern=[0, None, 3, None, 7, None, 5, 3],
        arp_pattern=[0, None, 2, None, 1, None, 2, None],
        melody=[(0, 76, 0.5), (0.5, 77, 0.5), (1, 76, 0.5), (2, 72, 0.5), (3, 69, 0.5),
                (4, 76, 0.5), (4.5, 77, 0.5), (5, 76, 0.5), (6, 71, 1.0),
                (8, 74, 0.5), (9, 76, 0.5), (10, 72, 1.0), (12, 69, 0.5), (13, 72, 0.5), (14, 76, 1.0),
                (16, 81, 0.5), (17, 79, 0.5), (18, 76, 1.0), (20, 75, 0.5), (21, 76, 1.5)],
        timbre="pluck", reverb_mix=0.22, pad_gain=0.35,
    )

    # 17. Lattice Architects / Chmmr (E major, 86 BPM — monumental radiant crystal choir)
    compose_track(
        "comm/chmmr/chmmr.ogg", bpm=86, bars=6,
        chords=[[52, 56, 59, 64], [57, 61, 64, 69], [59, 63, 66, 71], [52, 56, 59, 68],
                [56, 59, 63, 68], [59, 63, 66, 71]],
        bass_pattern=[0, None, None, None, 7, None, None, None],
        arp_pattern=[0, 1, 2, 3, 4, 3, 2, 1],
        melody=[(0, 76, 2.0), (2, 80, 2.0), (4, 81, 2.5), (6.5, 80, 1.5),
                (8, 78, 2.0), (10, 76, 2.0), (12, 83, 3.0), (16, 80, 2.0), (18, 78, 2.0), (20, 76, 3.5)],
        timbre="bell", reverb_mix=0.48, pad_bright=0.55,
    )

    # 18. Echo Translator / Talking Pet (F# minor, 94 BPM — hypnotic psychic spiral)
    compose_track(
        "comm/talkingpet/talkingpet.ogg", bpm=94, bars=6,
        chords=[[54, 57, 61, 66], [53, 57, 61, 65], [52, 56, 59, 64], [54, 57, 61, 68],
                [50, 54, 57, 62], [49, 53, 56, 61]],
        bass_pattern=[0, None, 7, None, 0, None, 3, None],
        arp_pattern=[0, 2, 1, 3, 2, 4, 3, 1],
        melody=[(0, 78, 1.5), (1.5, 80, 0.5), (2, 77, 2.0), (4, 76, 2.0), (6, 73, 2.0),
                (8, 78, 1.5), (9.5, 81, 0.5), (10, 80, 2.0), (12, 78, 3.0),
                (16, 74, 2.0), (18, 73, 2.0), (20, 77, 3.0)],
        timbre="glass", reverb_mix=0.50, bell_ratio=2.5,
    )

    # 19. Static Cultists / Umgah (Bb minor, 118 BPM — jittery broadcast tower)
    compose_track(
        "comm/umgah/umgah.ogg", bpm=118, bars=6,
        chords=[[46, 53, 58, 61], [49, 56, 61, 64], [44, 51, 56, 60], [46, 53, 58, 61],
                [51, 58, 63, 66], [48, 53, 58, 61]],
        bass_pattern=[0, 0, None, 7, 0, 10, None, 7],
        arp_pattern=[0, None, 3, 1, None, 2, 0, 3],
        melody=[(0, 70, 0.5), (1, 73, 1.0), (2.5, 70, 0.5), (4, 75, 1.0), (6, 73, 1.5),
                (8, 72, 1.0), (10, 70, 1.5), (12, 77, 1.0), (14, 75, 1.5),
                (16, 73, 1.0), (18, 70, 2.0), (21, 73, 2.0)],
        timbre="pluck", drum_mode="static", reverb_mix=0.30,
    )

    # 20. Corrupted Relay Drone / Probe (D minor, 120 BPM — glitchy Precursor telemetry)
    compose_track(
        "comm/probe/probe.ogg", bpm=120, bars=6,
        chords=[[50, 57, 62, 65], [50, 56, 62, 65], [48, 55, 60, 64], [45, 52, 57, 62],
                [50, 57, 62, 65], [46, 53, 58, 62]],
        bass_pattern=[0, None, 0, 7, 0, None, 12, 7],
        arp_pattern=[0, 3, 2, 1, 0, 4, 2, 3],
        melody=[(0, 86, 0.5), (1.5, 81, 0.5), (2, 77, 1.0), (4, 80, 0.5), (5.5, 77, 0.5), (6, 74, 1.0),
                (8, 84, 0.5), (9.5, 79, 0.5), (10, 76, 1.5), (12, 81, 2.0),
                (16, 86, 0.5), (17, 81, 0.5), (18, 77, 1.5), (20, 74, 2.5)],
        timbre="bell", drum_mode="static", reverb_mix=0.35, bell_ratio=3.0,
    )

    # 21. Cutscene Intro — Beyond the Pale Door Crawl (D Dorian, 88 BPM, 28 bars = 76.4s)
    # 4-movement arc: Title & Sa-Matra Victory -> Crateris Rift Dread -> Precursor Flagship -> Rift Surge Climax
    compose_track(
        "cutscene/intro/introx.ogg", bpm=88, bars=28,
        chords=[
            # Movement I (bars 0..7): Title & Return Home After Sa-Matra
            [50, 57, 62, 65], [48, 55, 60, 64], [46, 53, 58, 62], [45, 52, 57, 64],
            [50, 57, 62, 65], [53, 60, 65, 69], [55, 62, 67, 71], [57, 64, 69, 73],
            # Movement II (bars 8..15): Expanding Crateris Rift & Dimming Stars
            [50, 57, 62, 65], [51, 58, 63, 67], [48, 55, 60, 63], [46, 53, 58, 62],
            [45, 52, 57, 60], [43, 50, 55, 58], [46, 53, 58, 62], [45, 52, 57, 64],
            # Movement III (bars 16..21): Alliance Precursor Flagship Commission
            [50, 57, 62, 69], [53, 60, 65, 69], [55, 62, 67, 71], [57, 64, 69, 73],
            [58, 65, 70, 74], [60, 67, 72, 76],
            # Movement IV (bars 22..27): Rift Surge Climax & Resolution
            [62, 69, 74, 77], [60, 67, 72, 76], [58, 65, 70, 74], [57, 64, 69, 73],
            [50, 57, 62, 69], [45, 52, 57, 64],
        ],
        bass_pattern=[0, None, 0, None, 7, None, 5, None],
        arp_pattern=[0, 1, 2, 3, 4, 3, 2, 1],
        melody=[
            # Movement I (beats 0..31)
            (0, 74, 2.0), (2, 77, 2.0), (4, 76, 2.0), (6, 72, 2.0),
            (8, 70, 2.0), (10, 74, 2.0), (12, 76, 3.5),
            (16, 77, 2.0), (18, 81, 2.0), (20, 79, 2.0), (22, 77, 2.0),
            (24, 79, 2.0), (26, 81, 2.0), (28, 83, 3.5),
            # Movement II (beats 32..63): Eerie Crateris tension
            (32, 74, 2.5), (34.5, 72, 1.5), (36, 75, 2.0), (38, 74, 2.0),
            (40, 72, 2.0), (42, 70, 2.0), (44, 69, 3.5),
            (48, 69, 2.0), (50, 72, 2.0), (52, 70, 2.0), (54, 67, 2.0),
            (56, 70, 2.0), (58, 74, 2.0), (60, 76, 3.5),
            # Movement III (beats 64..87): Alliance Precursor flagship rises
            (64, 74, 1.5), (65.5, 77, 0.5), (66, 81, 2.0), (68, 77, 2.0), (70, 81, 2.0),
            (72, 79, 2.0), (74, 83, 2.0), (76, 81, 2.0), (78, 85, 2.0),
            (80, 82, 2.0), (82, 86, 2.0), (84, 84, 2.0), (86, 88, 2.0),
            # Movement IV (beats 88..111): Rift surge & haunting resolve
            (88, 86, 2.5), (90.5, 89, 1.5), (92, 88, 2.0), (94, 84, 2.0),
            (96, 82, 2.0), (98, 86, 2.0), (100, 85, 3.5),
            (104, 86, 2.5), (106.5, 81, 1.5), (108, 76, 3.5),
        ],
        timbre="warm", drum_mode="march", reverb_mix=0.44, pad_bright=0.52,
    )

    # 22. Cutscene Victory — The Long Door Home (D major, 92 BPM, 8 bars = 20.9s)
    compose_track(
        "cutscene/ending/victoryf.ogg", bpm=92, bars=8,
        chords=[[50, 54, 57, 62], [55, 59, 62, 67], [57, 61, 64, 69], [50, 54, 57, 66],
                [59, 62, 66, 71], [55, 59, 62, 67], [57, 61, 64, 69], [50, 54, 57, 69]],
        bass_pattern=[0, None, 7, None, 0, None, 7, 12],
        arp_pattern=[0, 1, 2, 3, 4, 3, 2, 1],
        melody=[
            (0, 74, 1.5), (1.5, 76, 0.5), (2, 78, 2.0),
            (4, 79, 2.0), (6, 78, 2.0),
            (8, 81, 2.0), (10, 79, 1.0), (11, 78, 1.0),
            (12, 74, 3.5),
            (16, 83, 2.0), (18, 81, 2.0),
            (20, 79, 2.0), (22, 78, 2.0),
            (24, 76, 1.5), (25.5, 78, 0.5), (26, 81, 2.0),
            (28, 86, 3.5),
        ],
        timbre="brass", drum_mode="none", reverb_mix=0.44, pad_bright=0.55,
    )

    # 23. Cutscene Game Over — The Pale Silence (C minor / Phrygian requiem, 64 BPM, 6 bars = 22.5s)
    compose_track(
        "cutscene/gameover/deathmarch.ogg", bpm=64, bars=6,
        chords=[[48, 55, 60, 63], [44, 51, 56, 60], [43, 50, 55, 58], [41, 48, 53, 56],
                [44, 51, 56, 60], [43, 48, 55, 59]],
        bass_pattern=[0, None, None, None, None, None, None, None],
        arp_pattern=[3, None, None, None, 2, None, None, None],
        melody=[
            (0, 72, 3.0), (4, 68, 3.0), (8, 67, 3.0), (12, 65, 3.0),
            (16, 63, 2.5), (18.5, 62, 1.5), (20, 60, 3.8),
        ],
        timbre="glass", drum_mode="none", reverb_mix=0.58, pad_bright=0.22, bell_ratio=3.5,
    )


if __name__ == "__main__":
    build_all_soundtrack()
