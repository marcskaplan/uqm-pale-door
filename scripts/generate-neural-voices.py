#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate public/assets/pale-door-voices.uqm — Full Neural AI Spoken Voice Pack
for all 17 Pale Drift factions in UQM: Beyond the Pale Door.

Features:
- 17 distinct Microsoft Neural AI voice actors (US, UK, IE, AU, NZ, ZA, IN, NG, KE, SG, PH, CA)
- Bespoke ffmpeg alien acoustic DSP chain per faction (crystalline chime chorus,
  smelter overdrive, fungal harmony, Faraday lead-bunker radio, iron cathedral bass,
  abyssal void-choir pitch drop, dimensional vibrato, static radio distortion, etc.)
- Clean spoken-English preprocessing for Lua <% ... %> calls & Orz *emphasis* / $ markers
- Exact ffprobe-measured per-line UQM .ts subtitle synchronization files so multi-page
  subtitles flip in lip-synced lockstep with spoken audio
- Hash-indexed local cache (.cache/pale-door-voices/) so re-runs only synthesize changed lines
- Packs OGG tracks with ZIP_STORED for instant zero-CPU seeking in WebAssembly UIO!
"""

import argparse
import asyncio
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path

import edge_tts

ROOT = Path(__file__).resolve().parent.parent
COMM_SRC_DIR = ROOT / "addon-src" / "pale-door" / "base" / "comm"
CACHE_DIR = ROOT / ".cache" / "pale-door-voices"
OUT_UQM = ROOT / "public" / "assets" / "pale-door-voices.uqm"

TAG_RE = re.compile(r"^#\(([^)]*)\)([^\n]*)\n(.*?)(?=^#\(|\Z)", re.M | re.S)
LUA_RE = re.compile(r"<%(.*?)%>", re.S)

# All 17 Pale Drift factions — distinct neural actor + rate/pitch + alien acoustic DSP chain
# Every filter chain ends cleanly with loudness leveling & limiter so speech is crisp over music.
VOICE_CAST = {
    "commander": {
        "label": "Caretaker Laleel (Intro)",
        "voice": "en-IE-EmilyNeural",
        "rate": "+0%",
        "pitch": "+4Hz",
        "af": "highpass=f=110,treble=g=2.5:f=3600,aecho=0.85:0.7:42|84:0.20|0.10,dynaudnorm=f=120:g=9:m=6,alimiter=limit=0.92",
    },
    "starbase": {
        "label": "Caretaker Laleel (Lantern Hub)",
        "voice": "en-IE-EmilyNeural",
        "rate": "+0%",
        "pitch": "+4Hz",
        "af": "highpass=f=120,treble=g=2.0:f=3400,aecho=0.85:0.65:34:0.16,dynaudnorm=f=120:g=9:m=6,alimiter=limit=0.92",
    },
    "arilou": {
        "label": "The Arilou Watchers",
        "voice": "en-GB-HollieNeural",
        "rate": "-5%",
        "pitch": "+12Hz",
        "af": "highpass=f=140,chorus=0.75:0.85:32|52:0.32|0.24:0.30|0.40:1.6|2.0,aecho=0.82:0.75:65|130:0.25|0.12,dynaudnorm=f=120:g=9:m=6,alimiter=limit=0.92",
    },
    "melnorme": {
        "label": "Trader Krell (Bridge-Ship)",
        "voice": "en-GB-OliverNeural",
        "rate": "+2%",
        "pitch": "-4Hz",
        "af": "highpass=f=90,equalizer=f=2200:width_type=q:w=1.2:g=2.5,aecho=0.9:0.5:22:0.10,dynaudnorm=f=120:g=9:m=6,alimiter=limit=0.92",
    },
    "spathi": {
        "label": "Scout Clench (Stowaway)",
        "voice": "en-US-RogerNeural",
        "rate": "+16%",
        "pitch": "+22Hz",
        "af": "highpass=f=210,lowpass=f=5400,equalizer=f=2800:width_type=q:w=1.5:g=3,dynaudnorm=f=120:g=9:m=6,alimiter=limit=0.92",
    },
    "safeones": {
        "label": "Spathi Refuge Council",
        "voice": "en-CA-LiamNeural",
        "rate": "+12%",
        "pitch": "+16Hz",
        "af": "highpass=f=190,lowpass=f=5000,aecho=0.85:0.6:28:0.20,dynaudnorm=f=120:g=9:m=6,alimiter=limit=0.92",
    },
    "utwig": {
        "label": "Cantor Sola (The Veshari)",
        "voice": "en-ZA-LeahNeural",
        "rate": "-4%",
        "pitch": "+6Hz",
        "af": "highpass=f=130,flanger=delay=4:depth=1.6:regen=22:speed=0.6,aecho=0.82:0.78:55|110:0.28|0.14,dynaudnorm=f=120:g=9:m=6,alimiter=limit=0.92",
    },
    "druuge": {
        "label": "Factor Krag (Korrak Syndicate)",
        "voice": "en-GB-RyanNeural",
        "rate": "-4%",
        "pitch": "-22Hz",
        "af": "bass=g=5.5:f=145,acrusher=level_in=1.15:bits=11:mix=0.22,aecho=0.85:0.6:26:0.18,dynaudnorm=f=120:g=9:m=6,alimiter=limit=0.95",
    },
    "supox": {
        "label": "Root-Speaker Moss (Mycelid Chorus)",
        "voice": "en-IN-NeerjaExpressiveNeural",
        "rate": "-7%",
        "pitch": "-10Hz",
        "af": "bass=g=3:f=180,chorus=0.7:0.85:42|72:0.38|0.28:0.25|0.35:1.8|1.4,aecho=0.85:0.7:50:0.18,dynaudnorm=f=120:g=9:m=6,alimiter=limit=0.92",
    },
    "syreen": {
        "label": "Chief Vance (Androsynth Echoes)",
        "voice": "en-US-EricNeural",
        "rate": "+0%",
        "pitch": "-6Hz",
        "af": "highpass=f=160,lowpass=f=5000,aecho=0.88:0.5:20:0.14,dynaudnorm=f=120:g=9:m=6,alimiter=limit=0.94",
    },
    "chmmr": {
        "label": "The Lattice Architects",
        "voice": "en-NG-AbeoNeural",
        "rate": "-9%",
        "pitch": "-14Hz",
        "af": "chorus=0.72:0.88:28|48:0.40|0.32:0.35|0.45:1.9|2.3,aecho=0.84:0.8:75|150:0.30|0.16,dynaudnorm=f=120:g=9:m=6,alimiter=limit=0.94",
    },
    "urquan": {
        "label": "Warden Kael (Iron Penitents)",
        "voice": "en-US-ChristopherNeural",
        "rate": "-11%",
        "pitch": "-30Hz",
        "af": "bass=g=7:f=115,aecho=0.85:0.78:50|105:0.32|0.18,dynaudnorm=f=120:g=9:m=6,alimiter=limit=0.95",
    },
    "kohrah": {
        "label": "The Stillness (Voice of Below)",
        "voice": "en-KE-ChilembaNeural",
        "rate": "-14%",
        "pitch": "-34Hz",
        "af": "asetrate=22050*0.90,aresample=22050,bass=g=6:f=100,chorus=0.65:0.88:55|90:0.42|0.34:0.25|0.30:1.9|2.4,aecho=0.85:0.85:88|176:0.36|0.20,dynaudnorm=f=120:g=9:m=6,alimiter=limit=0.95",
    },
    "orz": {
        "label": "The Orz (Alpha Ephemeris)",
        "voice": "en-NZ-MitchellNeural",
        "rate": "+6%",
        "pitch": "+8Hz",
        "af": "vibrato=f=6.2:d=0.30,chorus=0.72:0.85:24|42:0.36|0.28:0.55|0.75:1.5|1.9,dynaudnorm=f=120:g=9:m=6,alimiter=limit=0.92",
    },
    "talkingpet": {
        "label": "Voice of the Stillness (True Heart)",
        "voice": "en-SG-LunaNeural",
        "rate": "-5%",
        "pitch": "+10Hz",
        "af": "flanger=delay=5.5:depth=2.2:regen=26:speed=0.85,aecho=0.82:0.82:78|156:0.34|0.18,dynaudnorm=f=120:g=9:m=6,alimiter=limit=0.92",
    },
    "umgah": {
        "label": "Arch-Scrambler Null-Nine (Static Cult)",
        "voice": "en-PH-JamesNeural",
        "rate": "+10%",
        "pitch": "+14Hz",
        "af": "highpass=f=300,lowpass=f=3600,acrusher=bits=8:mix=0.28,tremolo=f=13:d=0.22,dynaudnorm=f=120:g=9:m=6,alimiter=limit=0.94",
    },
    "probe": {
        "label": "Tally-Keeper 09 (The Tally)",
        "voice": "en-US-SteffanNeural",
        "rate": "+8%",
        "pitch": "-8Hz",
        "af": "highpass=f=280,lowpass=f=3400,flanger=delay=3:depth=2.0:regen=40:speed=2.4,acrusher=bits=9:mix=0.24,loudnorm=I=-15.5:TP=-1.5:LRA=11",
    },
    "slylandro": {
        "label": "Stone-Speaker Korrath (Living Taalo)",
        "voice": "en-ZA-LukeNeural",
        "rate": "-10%",
        "pitch": "-18Hz",
        "af": "bass=g=4.5:f=140,chorus=0.72:0.86:34|58:0.34|0.26:0.25|0.35:1.6|2.0,aecho=0.84:0.78:60|120:0.28|0.14,dynaudnorm=f=120:g=9:m=6,alimiter=limit=0.94",
    },
    "pkunk": {
        "label": "Archon Vael-Orr (Last Precursor)",
        "voice": "en-US-AndrewMultilingualNeural",
        "rate": "-12%",
        "pitch": "-24Hz",
        "af": "bass=g=5.5:f=120,treble=g=2.0:f=3200,chorus=0.68:0.88:44|76:0.38|0.30:0.22|0.28:1.8|2.2,aecho=0.84:0.82:85|170:0.34|0.18,dynaudnorm=f=120:g=9:m=6,alimiter=limit=0.94",
    },
    "zoqfotpik": {
        "label": "Hearth-Elder Mara (The Hollowed)",
        "voice": "en-GB-SoniaNeural",
        "rate": "-9%",
        "pitch": "-5Hz",
        "af": "highpass=f=110,lowpass=f=5200,aecho=0.88:0.65:38:0.18,dynaudnorm=f=120:g=9:m=6,alimiter=limit=0.93",
    },
    "thraddash": {
        "label": "Salvage Captain Rask (Kesh Salvage Clans)",
        "voice": "en-AU-WilliamNeural",
        "rate": "+7%",
        "pitch": "+3Hz",
        "af": "highpass=f=170,lowpass=f=4800,equalizer=f=2400:width_type=q:w=1.3:g=2.5,aecho=0.88:0.55:24:0.14,dynaudnorm=f=120:g=9:m=6,alimiter=limit=0.94",
    },
    "ilwrath": {
        "label": "Exile Master Vex (Bellwrights' Exiles)",
        "voice": "en-GB-ThomasNeural",
        "rate": "-10%",
        "pitch": "-16Hz",
        "af": "bass=g=4.0:f=135,flanger=delay=4.5:depth=1.5:regen=20:speed=0.5,aecho=0.84:0.78:62|124:0.26|0.13,dynaudnorm=f=120:g=9:m=6,alimiter=limit=0.94",
    },
    "yehat": {
        "label": "Magistrate Vero (The Undertow Court)",
        "voice": "en-GB-LibbyNeural",
        "rate": "-3%",
        "pitch": "+5Hz",
        "af": "highpass=f=125,chorus=0.74:0.86:26|46:0.28|0.20:0.30|0.38:1.5|1.8,aecho=0.84:0.74:54|108:0.24|0.12,dynaudnorm=f=120:g=9:m=6,alimiter=limit=0.93",
    },
    "shofixti": {
        "label": "The Mirror Captain (Phase-Silver Bridge)",
        "voice": "en-US-BrianNeural",
        "rate": "-5%",
        "pitch": "-6Hz",
        "af": "highpass=f=135,lowpass=f=5400,flanger=delay=3.2:depth=1.2:regen=18:speed=0.7,aecho=0.86:0.68:36|72:0.20|0.10,dynaudnorm=f=120:g=9:m=6,alimiter=limit=0.94",
    },
}

# Canonical Seed 215908 star-name & constellation maps loaded dynamically from atlas-data.json
def _load_seed_star_maps() -> tuple[dict[str, str], dict[str, str]]:
    star_map: dict[str, str] = {
        "arilou": "Falayward",
        "druuge": "Beta Smiling Reef",
        "utwig": "Eta Longreach",
        "bomb": "Delta Longreach",
        "supox": "Cunning",
        "syreen": "Threshold Key",
        "ship vault": "Beta Sailsong",
        "orz": "Alpha Ephemeris",
        "taalo protector": "Eta Ephemeris",
        "chmmr": "Delta Lattice",
        "samatra": "Alpha Plumbline",
        "urquan wreck": "Epsilon Stingveil",
        "spathi": "Delta Threshold",
        "talking pet": "Beta Shoalstar",
        "burvixese": "Gamma Tidepool",
        "destroyed starbase": "Beta Blueflash",
        "start colony": "Pilotstar",
        "melnorme 1": "Alpha Braidstar",
        "shofixti": "Iota Wyrmdrift",
        "maidens": "Gamma Helioshard",
        "slylandro": "Epsilon Silverwing",
        "egg case 0": "Theta Shale",
        "mycon trap": "Alpha Nightgap",
    }
    const_map: dict[str, str] = {k: v.split()[-1] for k, v in star_map.items()}
    try:
        gh_path = ROOT / "engine" / "src" / "uqm" / "gendef.h"
        sc_path = ROOT / "engine" / "src" / "uqm" / "starmap.c"
        at_path = ROOT / "public" / "atlas-data.json"
        if gh_path.exists() and sc_path.exists() and at_path.exists():
            gh = gh_path.read_text(encoding="utf-8", errors="replace")
            m = re.search(r"SOL_DEFINED.*?NUM_PLOTS", gh, re.S)
            if m:
                enums: dict[str, int] = {}
                val = 1
                for line in m.group(0).splitlines():
                    line = re.sub(r"//.*", "", line).strip().rstrip(",")
                    if not line or line.startswith("/*") or line.startswith("*"):
                        continue
                    if "=" in line:
                        k, v = [x.strip() for x in line.split("=", 1)]
                        if v.isdigit():
                            val = int(v)
                        enums[k] = val
                    elif re.match(r"^[A-Z0-9_]+$", line):
                        enums[line] = val
                    else:
                        continue
                    val += 1
                atlas = json.loads(at_path.read_text(encoding="utf-8"))
                by_plot = {s["plot"]: s["name"] for s in atlas["stars"] if s.get("plot", 0) > 0}
                sc = sc_path.read_text(encoding="utf-8", errors="replace")
                for m2 in re.finditer(r'\{"([^"]+)",\s*([A-Z0-9_]+)\}', sc):
                    pname, ename = m2.group(1), m2.group(2)
                    pid = enums.get(ename, -1)
                    if pid in by_plot:
                        sname = by_plot[pid]
                        star_map[pname] = sname
                        const_map[pname] = sname.split()[-1]
    except Exception:
        pass
    return star_map, const_map


SEED_STAR_SPEECH, SEED_CONST_SPEECH = _load_seed_star_maps()


def clean_text_for_tts(raw_body: str, race: str) -> str:
    """Turn UQM dialogue text (with Lua <%...%>, Orz *emphasis* / $, -- dashes)
    into smooth, expressive English for neural TTS synthesis.
    """
    # Pre-normalize 'the <% state.sis.getShipName() %>' / 'your <% state.sis.getShipName() %>' so TTS speaks naturally
    raw_body = re.sub(
        r"\b(the|your|my|this)\s+<%[^%]*getShipName\s*\(\s*\)[^%]*%>",
        lambda m: f"{'my' if m.group(1).lower() == 'my' else 'your'} flagship",
        raw_body,
        flags=re.I,
    )

    def repl_lua(m):
        expr = m.group(1).strip()
        if "getCaptainName" in expr:
            return "Captain"
        if "getShipName" in expr:
            return "your flagship"
        if "NEW_ALLIANCE_NAME" in expr:
            return "the Lantern Accord"
        q = re.findall(r'"([^"]+)"', expr)
        if "swapIfSeeded" in expr and len(q) >= 2:
            return q[1]
        if "getPoint" in expr:
            if len(q) >= 2 and q[1] in SEED_STAR_SPEECH:
                return f"near {SEED_STAR_SPEECH[q[1]]}"
            return "those star-chart coordinates"
        if "getConstellation" in expr and len(q) >= 2 and q[1] in SEED_CONST_SPEECH:
            return SEED_CONST_SPEECH[q[1]]
        if len(q) >= 2 and q[1] in SEED_STAR_SPEECH:
            return SEED_STAR_SPEECH[q[1]]
        if q:
            return q[0]
        return "your destination"

    text = LUA_RE.sub(repl_lua, raw_body)

    # Strip Orz $ markers & *word* asterisks (keep spoken words intact!)
    text = text.replace("$", "")
    text = re.sub(r"\*([^*]+)\*", r"\1", text)

    # Clean formatting artifacts
    text = text.replace("\r\n", "\n")
    text = re.sub(r"\n+", " ", text)
    text = text.replace("KZZZT--", "Kzzzt, ")
    text = text.replace("KZZZ--", "Kzzz, ")
    text = text.replace("--", ", ")
    text = text.replace("...", ", ")
    text = text.replace("..", ", ")
    # Expand common abbreviations cleanly
    text = re.sub(r"\bRU\b", "R U", text)
    text = re.sub(r"\bLY\b", "light-years", text)
    text = re.sub(r"\bQS\b", "QuasiSpace", text)
    text = re.sub(r"(\d+)\.(\d+)\s*:\s*(\d+)\.(\d+)", r"\1 point \2 by \3 point \4", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def split_uqm_pages(raw_body: str) -> list[str]:
    """Mirror UQM's SplitSubPages() line splitting so .ts timestamps match 1-to-1!"""
    # UQM SplitSubPages splits on any \r or \n and skips consecutive \r\n
    return [ln for ln in re.split(r"[\r\n]+", raw_body.strip()) if ln.strip()]


def probe_duration_ms(ogg_path: Path) -> int:
    res = subprocess.run(
        [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(ogg_path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    dur_sec = float(res.stdout.strip() or "0.5")
    return max(200, int(round(dur_sec * 1000.0)))


def make_silence_ogg(out_ogg: Path, dur_sec: float = 0.25):
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-f", "lavfi", "-i", f"anullsrc=r=22050:cl=mono",
            "-t", f"{dur_sec:.2f}",
            "-c:a", "libvorbis", "-q:a", "0",
            str(out_ogg),
        ],
        check=True,
    )


async def synth_one_clip(
    sem: asyncio.Semaphore,
    race: str,
    clip_name: str,
    spoken_text: str,
    spec: dict,
    out_ogg: Path,
    meta_path: Path,
    stats: dict,
):
    digest = hashlib.sha256(
        json.dumps(
            {
                "v": 1,
                "voice": spec["voice"],
                "rate": spec["rate"],
                "pitch": spec["pitch"],
                "af": spec["af"],
                "text": spoken_text,
            },
            sort_keys=True,
        ).encode("utf-8")
    ).hexdigest()[:16]

    if out_ogg.exists() and meta_path.exists():
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            if meta.get("hash") == digest and meta.get("dur_ms", 0) > 0:
                stats["cached"] += 1
                return meta["dur_ms"]
        except Exception:
            pass

    out_ogg.parent.mkdir(parents=True, exist_ok=True)

    # Empty, punctuation-only, or UQM null.ogg placeholder track -> short silent OGG
    if clip_name == "null.ogg" or not re.search(r"[A-Za-z0-9]", spoken_text):
        await asyncio.to_thread(make_silence_ogg, out_ogg, 0.15)
        dur_ms = 150
        meta_path.write_text(json.dumps({"hash": digest, "dur_ms": dur_ms}), encoding="utf-8")
        stats["synthesized"] += 1
        return dur_ms

    async with sem:
        last_err = None
        for attempt in range(5):
            tmp_mp3 = out_ogg.with_suffix(f".{os.getpid()}.{id(spoken_text)}.tmp{attempt}.mp3")
            tmp_ogg = out_ogg.with_suffix(f".{os.getpid()}.{id(spoken_text)}.tmp{attempt}.ogg")
            try:
                comm = edge_tts.Communicate(
                    spoken_text,
                    voice=spec["voice"],
                    rate=spec["rate"],
                    pitch=spec["pitch"],
                )
                await comm.save(str(tmp_mp3))
                if not tmp_mp3.exists() or tmp_mp3.stat().st_size < 100:
                    raise RuntimeError("Empty MP3 output from edge-tts")

                def encode_ogg():
                    cmd = [
                        "ffmpeg", "-y", "-v", "error",
                        "-i", str(tmp_mp3),
                        "-ac", "1", "-ar", "16000",
                        "-af", spec["af"],
                        "-c:a", "libvorbis", "-b:a", "20k",
                        str(tmp_ogg),
                    ]
                    subprocess.run(cmd, check=True)
                    return probe_duration_ms(tmp_ogg)

                dur_ms = await asyncio.to_thread(encode_ogg)
                tmp_ogg.replace(out_ogg)
                if tmp_mp3.exists():
                    tmp_mp3.unlink()
                meta_path.write_text(json.dumps({"hash": digest, "dur_ms": dur_ms}), encoding="utf-8")
                stats["synthesized"] += 1
                done = stats["synthesized"] + stats["cached"]
                if done % 50 == 0 or done == stats["total"]:
                    elapsed = time.time() - stats["t0"]
                    rate_s = done / max(0.1, elapsed)
                    print(
                        f"  [{done:4d}/{stats['total']}] ({done * 100 / stats['total']:5.1f}%) "
                        f"synth={stats['synthesized']} cached={stats['cached']} "
                        f"({rate_s:.1f} clips/s, {elapsed:.0f}s elapsed) last={race}/{clip_name}",
                        flush=True,
                    )
                return dur_ms
            except Exception as exc:
                last_err = exc
                for p in (tmp_mp3, tmp_ogg):
                    if p.exists():
                        p.unlink(missing_ok=True)
                await asyncio.sleep(1.0 * (attempt + 1))

        raise RuntimeError(f"Failed to synthesize {race}/{clip_name} ({spoken_text[:60]!r}): {last_err}")


def compute_page_timestamps(pages: list[str], total_dur_ms: int) -> list[int]:
    """Compute N-1 millisecond page split durations summing strictly < total_dur_ms."""
    n = len(pages)
    if n <= 1:
        return []
    weights = [max(4, len(p)) for p in pages]
    w_sum = sum(weights)
    # Reserve at least 250ms for the final page so decoder never overshoots EOF
    usable = max(n * 250, total_dur_ms - 180)
    raw_durs = [max(220, int(round(usable * w / w_sum))) for w in weights[:-1]]
    # Ensure sum(raw_durs) leaves at least 200ms for final page
    max_prefix = max(100, total_dur_ms - 200)
    cur_sum = sum(raw_durs)
    if cur_sum > max_prefix:
        scale = max_prefix / float(cur_sum)
        raw_durs = [max(100, int(d * scale)) for d in raw_durs]
    return raw_durs


async def build_all_voices(races_filter: list[str] | None, concurrency: int):
    races = races_filter if races_filter else sorted(VOICE_CAST.keys())
    tasks = []
    race_entries = {}
    unique_clips = []
    seen_clip_keys = set()

    for race in races:
        txt_path = COMM_SRC_DIR / race / f"{race}.txt"
        if not txt_path.exists():
            if races_filter:
                raise FileNotFoundError(f"Missing dialogue file: {txt_path}")
            continue
        raw = txt_path.read_text(encoding="utf-8")
        entries = []
        for m in TAG_RE.finditer(raw):
            tag = m.group(1).strip()
            extra = m.group(2).strip()
            body = m.group(3).strip("\n")
            clip = extra if extra.endswith(".ogg") else None
            entries.append((tag, clip, body))
            if clip and (race, clip) not in seen_clip_keys:
                seen_clip_keys.add((race, clip))
                unique_clips.append((race, tag, clip, body))
        race_entries[race] = entries

    # Also synthesize ALL Pale Drift v0.27+ interactive clips into base/comm/pd15/ and base/comm/pd20/!
    pd15_clips: list[tuple[str, str, str]] = []  # (voice_race, clip_filename, text)
    pd20_clips: list[tuple[str, str, str]] = []  # (voice_race, clip_filename, text)
    if not races_filter:
        sys.path.insert(0, str(ROOT / "scripts"))
        from story import world_depth_data as wd

        for fac_slug, open_txt in wd.FACTION_GOSSIP_OPENERS.items():
            pd15_clips.append((
                fac_slug,
                f"gossip_open_{fac_slug}.ogg",
                open_txt,
            ))
        for rid, fac_slug, rtxt in wd.REACTIVE_GREETINGS:
            pd15_clips.append((fac_slug, f"react_{rid:02d}.ogg", rtxt))
        for fac_slug, tidx, _, _, _, _, _, reply in wd.FACTION_GOSSIP:
            pd15_clips.append((fac_slug, f"gossip_{fac_slug}_{tidx}.ogg", reply))

        pd15_clips.append((
            "melnorme", "rumor_open.ogg",
            "Welcome to the Deep-Rim Rumor Market, Captain! Twelve choice whispers from across the Drift -- some dead accurate with star coordinates, some gloriously unreliable, and a few worth revisiting after you see the site for yourself!",
        ))
        pd15_clips.append((
            "melnorme", "rumor_more.ogg",
            "Turning the page of the off-ledger rumor drawer... fresh whispers from across the five hundred stars!",
        ))
        for rid, _, _, _, rtxt, ptxt in wd.KRELL_RUMORS:
            pd15_clips.append(("melnorme", f"rumor_{rid:02d}.ogg", rtxt))
            if ptxt:
                pd15_clips.append(("melnorme", f"payoff_{rid:02d}.ogg", ptxt))

        # The Tally Acoustic Auditors (probe voice)
        tally_lines = {
            "tally_intro_perm.ogg": "Chime of brass beads! Tally Auditor Unit salutes an Authorized Five-Lamp Vessel! How may the Concord ledger assist you, Captain?",
            "tally_intro_quiet.ogg": "Hail, quiet traveler! This is a Tally Acoustic Auditor of the Concord of Five Lamps. Our mechanical beads clock your ship at a whisper-clean Echo well below our noise limit! You are cleared for peaceful transit, or you may consult our archive.",
            "tally_intro_loud.ogg": "HALT FOR ACOUSTIC AUDIT! Tally Auditor of the Concord of Five Lamps scanning your vessel! Your salvaged Precursor drive is broadcasting loud harmonics while frontier stars dim into silence! Present Concord Charter credentials, pay the 400 RU Decibel Tariff, or lower your shields for compulsory weapon muffling!",
            "tally_qopen.ogg": "Concord Archive Query open. Our mechanical abacus rods are clicking at maximum accuracy -- state your inquiry, Captain.",
            "tally_q0.ogg": "Five thousand years ago the Concord of Five Lamps forged our brass-and-slate chassis to keep harbor tolls honest and stop loud cruisers from waking whatever sleeps Below. Even after the Tariff Schism broke the Concord, our charter never expired! Land at Lamp One on Gamma Braidstar I (492.3, 29.4) to recover the original Bronze Charter -- show us any Lore Trail record and we grant permanent Five-Lamp clearance!",
            "tally_q1.ogg": "Haha! Those pompous crystal-prisms at the Lattice spire run twenty-million-facet geodesic arrays to forecast star-dimming -- and our clicking mechanical abacus beads STILL beat their error margin by zero-point-zero-four percent! You can inspect our cousin obelisk at Epsilon Motesong I (26.5, 15.6) if you enjoy watching geometers weep.",
            "tally_q2.ogg": "Audit Case 44-B: the Korrak Syndicate office -- contract-holder of record, currently designated Factor Krag -- still owes five thousand years of compound late fees on three Lamp-Two fuel charters. Whenever we hail Beta Smiling Reef, the current incumbent forwards our invoice straight to the Static Cult's white-noise shredder. Yet our unredacted beads remember two Korrak fuel barges quietly rescuing Mycelid seed-ships during the Schism, so we only charge the office half interest.",
            "tally_q3.ogg": "Three centuries ago fourteen outer suns dimmed in a single season. Our beads ticked down fourteen bright lamps and clicked up fourteen cold ones -- plus one stubborn new category we label 'The Hollowed': border families who dimmed their own engines and whispered until the frost sailed past. We keep counting so nobody forgets who stayed behind.",
            "tally_stealth.ogg": "Telemetry verified! Exemplary whisper-hull discipline beneath Concord Decibel Ceiling 3! No acoustic tariff applies. Tip from our census beads: check Alpha Aegis I (501.4, 58.4) for an automated Five-Lamp pavilion that still thinks the harvest festival is underway!",
            "tally_charter.ogg": "Clicking brass confirmation! Your recovered Concord archive logs match our 5,000-year-old master ledger! Stamping your ship with PERMANENT Authorized Five-Lamp Vessel clearance across all Tally patrol sectors -- no future acoustic tariff will ever apply!",
            "tally_tariff.ogg": "Four hundred RU Acoustic Decibel Tariff received and stamped on brass receipt 5091-C! You are cleared for transit through this sector. Hint: drop your hull to Echo 3 or recover the Bronze Charter at Gamma Braidstar I (492.3, 29.4) to pass future audits for free!",
            "tally_exit_peace.ogg": "Audit docket closed. Keep your reactor harmonics gentle and remember: the Tally counts every bright sun and every quiet grave. Fair transit across the Five-Lamp lanes, Captain.",
            "tally_exit_fight.ogg": "Audit violation logged! Unlicensed high-decibel Precursor emissions attract the Stillness from Below. Compulsory acoustic muffling initiated -- hold still while we trim your weapon harmonics!",
        }
        for cname, ctxt in tally_lines.items():
            pd15_clips.append(("probe", cname, ctxt))

        # Spathi Mirror Clue & Hushed Spore-Heart (rhyming Mycelids)
        pd15_clips.append((
            "spathi", "spathi_mirror.ogg",
            "Wait -- you're saying that WASN'T you?! Twenty minutes ago a scorched-black flagship rocketed past Quiet Rim yelling into a dead channel! Same Vindicator-class hull, same Orion stripes -- except she was running BACKWARD from Alpha Plumbline! Check your logs, Captain!",
        ))
        supox_hush = {
            "supox_hush_free.ogg": "Green light, green light across our sky! You broke the ice and heard our cry, brave Captain! Cunning's black sun blazes emerald once more, and our Chorus wakes beneath the thaw! Four Spore-Pods, fifteen hundred RU, and our Canopy Blessing belong to you -- bring darkened stars' last songs home to our glade, so no lost world shall ever fade!",
            "supox_refugee_plea.ogg": "Lone pods adrift from Cunning's shore, where green light shines on leaf no more! Black frost seals tight our frozen ground -- till some warm living chord is found, though where such music hides away, poor scattered spores can never say!",
            "supox_req_relit.ogg": "Our roots drink deep the last sweet chime of those quiet worlds across all time! Green-gold light leaps through the dark -- one hushed sun wakes from your spark!",
            "supox_req_res.ogg": "Through living loam the songs now twine of those dark stars in canopy shine! Around your flagship our soft spores weave, so quiet stars no longer grieve!",
            "supox_req_add.ogg": "Root-Speaker Moss bows low in grace and tucks that song in warm green space! Bring more sweet hymns from stars gone cold, and one dark sun shall wake in gold!",
        }
        for cname, ctxt in supox_hush.items():
            pd15_clips.append(("supox", cname, ctxt))

        # Pale Drift v0.28: Vael-Orr reflections/chord, Korrath post-Reunion, Tally beacon/Q&A,
        # all 5 Lore Trail payoffs, and The Hollowed & Kesh Salvage living encounters!
        from story import wave16_echoes as w16
        for voice_race, cname, ctxt in w16.PD16_INTERACTIVE_CLIPS:
            pd15_clips.append((voice_race, cname, ctxt))

        # Pale Drift v0.29: Voice all 32 remaining dynamic C SpliceTrack blocks!
        from story import wave18_v029_polish as w18
        for voice_race, cname, ctxt in w18.PD18_INTERACTIVE_CLIPS:
            pd15_clips.append((voice_race, cname, ctxt))

        # Pale Drift v0.31: Voice of the Stillness True Heart parley, Orz Phase Key & Vael-Orr Mirror warning!
        from story import wave19_v031_story_coherence as w19
        for voice_race, cname, ctxt in w19.PD19_INTERACTIVE_CLIPS:
            pd15_clips.append((voice_race, cname, ctxt))

        # Pale Drift v0.32: 5 full new voiced comm drivers (Mara, Rask, Vex, Vero, Mirror Bridge) + Summit/Two-Bells!
        from story import wave20_v032_living_frontier as w20
        for voice_race, cname, ctxt in w20.PD20_PD15_UPDATES:
            pd15_clips.append((voice_race, cname, ctxt))
        pd20_clips = list(w20.PD20_INTERACTIVE_CLIPS)

        # Pale Drift v0.33: 14-Hub Drift Barter Network & 11 Faction-Exclusive Precursor Schematics!
        from story import wave21_v033_barter as w21
        pd21_clips = list(w21.PD21_INTERACTIVE_CLIPS)

        # Deduplicate by clip filename so newer wave overrides cleanly supersede earlier waves!
        pd15_by_name = {cname: (vr, cname, ctxt) for vr, cname, ctxt in pd15_clips}
        pd15_clips = list(pd15_by_name.values())
    else:
        pd21_clips = []

    total_clips = len(unique_clips) + len(pd15_clips) + len(pd20_clips) + len(pd21_clips)
    print(
        f"Synthesizing Neural AI Voices for {len(VOICE_CAST)} Pale Drift voices "
        f"({len(unique_clips)} comm + {len(pd15_clips)} pd15 + {len(pd20_clips)} pd20 + {len(pd21_clips)} pd21 = {total_clips} clips, concurrency={concurrency})...",
        flush=True,
    )
    sem = asyncio.Semaphore(concurrency)
    stats = {"synthesized": 0, "cached": 0, "total": total_clips, "t0": time.time()}

    clip_durs = {}

    async def run_clip(race, tag, clip, body):
        spec = VOICE_CAST[race]
        spoken = clean_text_for_tts(body, race)
        out_ogg = CACHE_DIR / race / clip
        meta_path = CACHE_DIR / race / f"{clip}.json"
        dur_ms = await synth_one_clip(sem, race, clip, spoken, spec, out_ogg, meta_path, stats)
        clip_durs[(race, clip)] = dur_ms

    async def run_pd15_clip(voice_race, clip, body):
        spec = VOICE_CAST[voice_race]
        spoken = clean_text_for_tts(body, voice_race)
        out_ogg = CACHE_DIR / "pd15" / clip
        meta_path = CACHE_DIR / "pd15" / f"{clip}.json"
        await synth_one_clip(sem, f"pd15/{voice_race}", clip, spoken, spec, out_ogg, meta_path, stats)

    async def run_pd20_clip(voice_race, clip, body):
        spec = VOICE_CAST[voice_race]
        spoken = clean_text_for_tts(body, voice_race)
        out_ogg = CACHE_DIR / "pd20" / clip
        meta_path = CACHE_DIR / "pd20" / f"{clip}.json"
        await synth_one_clip(sem, f"pd20/{voice_race}", clip, spoken, spec, out_ogg, meta_path, stats)

    async def run_pd21_clip(voice_race, clip, body):
        spec = VOICE_CAST[voice_race]
        spoken = clean_text_for_tts(body, voice_race)
        out_ogg = CACHE_DIR / "pd21" / clip
        meta_path = CACHE_DIR / "pd21" / f"{clip}.json"
        await synth_one_clip(sem, f"pd21/{voice_race}", clip, spoken, spec, out_ogg, meta_path, stats)

    for race, tag, clip, body in unique_clips:
        tasks.append(asyncio.create_task(run_clip(race, tag, clip, body)))
    for voice_race, clip, body in pd15_clips:
        tasks.append(asyncio.create_task(run_pd15_clip(voice_race, clip, body)))
    for voice_race, clip, body in pd20_clips:
        tasks.append(asyncio.create_task(run_pd20_clip(voice_race, clip, body)))
    for voice_race, clip, body in pd21_clips:
        tasks.append(asyncio.create_task(run_pd21_clip(voice_race, clip, body)))

    await asyncio.gather(*tasks)

    elapsed = time.time() - stats["t0"]
    print(
        f"\nVoice synthesis complete in {elapsed:.1f}s "
        f"(synthesized={stats['synthesized']}, cached={stats['cached']}).",
        flush=True,
    )

    # Generate exact .ts subtitle sync files + pale-door-voices.rmp + pack .uqm!
    rmp_lines = [
        "# Beyond the Pale Door v0.33 — Neural AI Spoken Voice Pack (22 Voice Actors + PD15/PD20/PD21 Interactive)",
        "# Maps every Pale Drift dialogue tree to its bespoke neural OGG voice clips & .ts timestamps",
        "",
    ]

    OUT_UQM.parent.mkdir(parents=True, exist_ok=True)
    tmp_uqm = OUT_UQM.with_suffix(".uqm.tmp")
    ogg_count = 0
    ogg_bytes = 0

    def writestr_reg(zout_handle, arcname: str, data: bytes):
        zi = zipfile.ZipInfo(arcname)
        zi.compress_type = zipfile.ZIP_DEFLATED
        zi.create_system = 3  # Unix
        zi.external_attr = 0o100644 << 16  # S_IFREG | 0644 (required by UQM UIO!)
        zout_handle.writestr(zi, data)

    with zipfile.ZipFile(tmp_uqm, "w") as zout:
        for race in sorted(VOICE_CAST.keys()):
            if race not in race_entries:
                continue
            entries = race_entries[race]
            ts_lines = []
            for tag, clip, body in entries:
                if clip and (race, clip) in clip_durs:
                    pages = split_uqm_pages(body)
                    durs = compute_page_timestamps(pages, clip_durs[(race, clip)])
                    if durs:
                        ts_lines.append(f"#({tag}) " + ",".join(str(d) for d in durs))
                    else:
                        ts_lines.append(f"#({tag})")
                else:
                    ts_lines.append(f"#({tag})")

            ts_text = "\n".join(ts_lines) + "\n"
            ts_arc = f"pale-door-voices/base/comm/{race}/{race}.ts"
            writestr_reg(zout, ts_arc, ts_text.encode("utf-8"))

            # Write every OGG clip with ZIP_STORED for instant zero-CPU seek in WASM UIO!
            seen_clips = set()
            for tag, clip, _body in entries:
                if not clip or clip in seen_clips:
                    continue
                seen_clips.add(clip)
                ogg_path = CACHE_DIR / race / clip
                assert ogg_path.exists(), f"Missing synthesized OGG: {ogg_path}"
                ogg_arc = f"pale-door-voices/base/comm/{race}/{clip}"
                zout.write(ogg_path, ogg_arc, compress_type=zipfile.ZIP_STORED)
                ogg_count += 1
                ogg_bytes += ogg_path.stat().st_size

            rmp_lines.append(
                f"comm.{race}.dialogue = CONVERSATION:"
                f"addons/pale-door/base/comm/{race}/{race}.txt:"
                f"addons/pale-door-voices/base/comm/{race}/:"
                f"addons/pale-door-voices/base/comm/{race}/{race}.ts"
            )

        # Pack all PD15 interactive voice clips
        for _vr, clip, _body in pd15_clips:
            ogg_path = CACHE_DIR / "pd15" / clip
            assert ogg_path.exists(), f"Missing synthesized PD15 OGG: {ogg_path}"
            ogg_arc = f"pale-door-voices/base/comm/pd15/{clip}"
            zout.write(ogg_path, ogg_arc, compress_type=zipfile.ZIP_STORED)
            ogg_count += 1
            ogg_bytes += ogg_path.stat().st_size

        # Pack all PD20 (v0.32 Living Frontier & Undertow) interactive voice clips
        for _vr, clip, _body in pd20_clips:
            ogg_path = CACHE_DIR / "pd20" / clip
            assert ogg_path.exists(), f"Missing synthesized PD20 OGG: {ogg_path}"
            ogg_arc = f"pale-door-voices/base/comm/pd20/{clip}"
            zout.write(ogg_path, ogg_arc, compress_type=zipfile.ZIP_STORED)
            ogg_count += 1
            ogg_bytes += ogg_path.stat().st_size

        # Pack all PD21 (v0.33 Drift Barter Network & Faction-Exclusive Tech) interactive voice clips
        for _vr, clip, _body in pd21_clips:
            ogg_path = CACHE_DIR / "pd21" / clip
            assert ogg_path.exists(), f"Missing synthesized PD21 OGG: {ogg_path}"
            ogg_arc = f"pale-door-voices/base/comm/pd21/{clip}"
            zout.write(ogg_path, ogg_arc, compress_type=zipfile.ZIP_STORED)
            ogg_count += 1
            ogg_bytes += ogg_path.stat().st_size

        rmp_text = "\n".join(rmp_lines) + "\n"
        writestr_reg(
            zout,
            "pale-door-voices/pale-door-voices.rmp",
            rmp_text.encode("utf-8"),
        )

    tmp_uqm.replace(OUT_UQM)
    size_mb = OUT_UQM.stat().st_size / (1024.0 * 1024.0)
    print(
        f"[OK] Built {OUT_UQM.relative_to(ROOT)} "
        f"({ogg_count} OGG clips across {len(VOICE_CAST)} voices, {size_mb:.2f} MB)!"
    )


def main():
    parser = argparse.ArgumentParser(description="Build Pale Drift 5.0 Neural AI Voice Pack (.uqm)")
    parser.add_argument("--races", nargs="*", help="Optional subset of races to build")
    parser.add_argument("--concurrency", type=int, default=14, help="Concurrent TTS workers")
    args = parser.parse_args()
    asyncio.run(build_all_voices(args.races, args.concurrency))


if __name__ == "__main__":
    main()
