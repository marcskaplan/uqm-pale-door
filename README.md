# The Ur-Quan Masters: Beyond the Pale Door (`v0.32` Alpha/Beta)

An **unofficial, non-commercial fan-made total conversion** built on **UQM MegaMod 0.8.5 WebAssembly** — playable directly in any modern browser with offline PWA support, **1-click MegaMod HD (`1280×960`)**, **24 Neural AI voices (1,807 clips, 100% voiced interactive dialogue)**, **14 custom 16-rotation combat ships**, **11-node Under-Space**, **36-track Soundtrack Jukebox**, an **Echo-Weighted Moral Clock & Requiem System**, **5 Multi-Star Lore Trails & 36 Frontier POIs**, a **4-Page Blank-Until-Discovered Captain's Journal**, **Playthrough Theater**, and zero backend required.

- **Play Online (MegaMod HD 1280×960):** https://uqm-web-new.web.app/?hd=1
- **Play Online (Standard SD):** https://uqm-web-new.web.app
- **Interactive 502-Star Galaxy Atlas:** https://uqm-web-new.web.app/atlas.html
- **Playthrough Theater (5-Episode Full HD Campaign):** https://uqm-web-new.web.app/watch.html
- **Walkthrough & Exact Seed `215908` Coordinates:** [`WALKTHROUGH.md`](WALKTHROUGH.md)
- **Authoritative Lore Bible (`v0.20–v0.32`):** [`docs/CANON.md`](docs/CANON.md)
- **Visual Story Editor:** [`studio/Pale_Door_Story_Studio.html`](studio/Pale_Door_Story_Studio.html)

---

## Story & Engine Overhaul (`v0.20` Canon → `v0.32` The Living Frontier & The Undertow)

**Five Earth years to the day after the Sa-Matra exploded**, the old battleground remains a dead wasteland with a slowly widening silver spatial gap. Earth and the Chmmr salvaged the ruined original *Vindicator* wreck, fused it with Precursor alloy into a new **Vindicator-class flagship** (named by the player), and sent its war-tested veteran captain to investigate. Something between captain and Precursor keel answered the rift — pulling your flagship across **alone**, slamming the Pale Door shut behind you, shearing your weapons bare, cracking 11 of your 12 spare internal hull bays, and scrambling your ship's clocks (`CLK ??·????`).

Waiting on the far side of the galaxy is **The Lantern** — an ancient Arilou lighthouse stationed out in the **Pale Drift** for **over 50,000 Earth years** (`Arilou Year AY 51725`).

### Key Features Over Classic UQM
- **The Living Frontier & The Undertow (`v0.32`):** Adds **5 brand-new animated & Neural-AI-voiced comm encounters** (**Hearth-Elder Mara & The Hollowed** at `Theta Lanthorn 201.1 : 304.3` & dimmed stars + the **Drowned Fifth Lamp** at `US 628.0 : 496.0`; **Salvage Captain Rask & The Kesh Salvage Clans** at `Epsilon Shifting 487.9 : 720.1`; **Exile Master Vex & The Bellwrights' Exiles** at `Epsilon Silverwing 025.0 : 458.3` + the `-1` Echo **Two-Bells Standing Wave** with Cantor Sola; **Magistrate Vero & The Undertow Court** at `US 368.0 : 492.0` holding Laleel's subpoenaed Watch-Ledger; and **The Mirror Captain Bridge Channel** via your **`Mirror Link`** transceiver, `The Amber Graveyard US 384.0 : 576.0`, and pre-Heart farewell), **4 new bespoke combat ships & captains** (*Whisper-Skiff*, *Torch-Cutter*, *Null-Chime Skiff*, *Arbiter Galleon*), an **11-node Under-Space**, and the **Mid-Game Second Hush Surge & Open-Lantern Coalition Summit** (mending 2 cracked Precursor bays!).
- **Beginning-to-End Story Coherence, Face-to-Face Stillness Heart Parley & 3-Page Prose Epilogues (`v0.31`):** Seamless narrative arc from Caretaker Laleel's organic Act I compass and spoiler-gated Story Interludes through Chief Vance's First-Hush Black-Box detective mystery, the Orz Phase Key at Alpha Ephemeris, Arch-Scrambler Null-Nine's 300-year White-Noise Lullaby, unified Living Taalo & Iron Penitent vigil at Eta Ephemeris (`174.0 : 042.3`), causal Alpha Plumbline → Under-Space transition, a face-to-face philosophical parley with **The Voice of the Stillness** inside the True Threshold Heart, and a **3-Page Dynamic Epilogue** (2 wrapped narrative prose pages + Voyage Ledger).
- **1:1 Lantern Prime Procedural Globe & Wonder World Surface Storms (`v0.30`):** All 9 Lantern system worlds and moons — including crystalline **Lantern Prime** (`Sapphire World`) — render their true procedural globes from interplanetary approach through orbital scan and surface landing in both SD and MegaMod HD (no residual Earth globe). Landing on **Prism-Diamond Worlds** unleashes twinkling crystal facets and sweeping cyan/sapphire/magenta prismatic refraction storms, while **Obsidian Black Worlds** surge with pulsing violet-gold gravity fissures, anti-gravity embers, and expanding shockwave rings.
- **100% Bespoke Pale Drift Script & 100% Voiced Interactive Dialogue (`v0.29`):** Every reachable alien conversation across all 19 voices — including Archon Vael-Orr (180/180 bespoke) and Stone-Speaker Korrath (114/114 bespoke) — is custom-written for the Pale Drift, with classic `*...*` cryptic Arilou cadence and zero silent interactive C `SpliceTrack` lines.
- **Rift-Damaged Hull Bays, Live Mini-Ship HUD Cracks & Fresh Chassis Spines (`v0.28.1–v0.29`):** Crossing the Pale Door fractures 11 of your 12 spare internal module bays — visibly rendered both as cracked Precursor artifact plating in Outfit (`1,500 RU` per bay repair) and as live crimson/amber fracture ticks on your right-hand SIS mini-ship schematic. Commissioning a newly fabricated Precursor chassis (*Wraith-Drifter*, *Aegis Bastion*, or *Prism Sovereign*) at The Lantern spins a fresh intact spine and clears all remaining cracks immediately; unpurchased hull blueprints remain sealed until acquired.
- **4-Page Blank-Until-Discovered Captain's Journal (`F` on StarMap, `v0.28.1–v0.29`):** Clean StarMap labels without quest clutter, paired with a spoiler-free 4-page Captain's Journal (**`1:LOG`** Mirror Footprints, **`2:NOTES`** Field Notes, **`3:LEADS`** Alien Leads, and **`4:ARCHIVES`** scrollable wrapped Field Log Reader for discovered Lore Trails & Frontier POIs) with direct **`ENTER`/`SPACE` Autopilot plotting**.
- **Living Frontier: 5 Lore Trails, 36 POIs, The Hollowed & Kesh Salvage Clans (`v0.27–v0.28`):** Uncover five multi-star investigative Lore Trails (*Concord of Five Lamps*, *Field Engineer Orin's Precursor Survey Diaries*, *Penitent Deserter Brother Vorn*, *Hollowed Child's Letters*, *Watchman's Notes & Scout Lira*) with faction payoffs and epilogue slides, rescue 42 **Hollowed** refugee families from a dimmed star, deal with **Captain Rask's Kesh Salvage Clans**, unlock persistent **Voyage Milestones**, and stream all 36 game tracks directly in the **Soundtrack Jukebox**.
- **MegaMod HD (`1280×960`), Spoiler-Free Planetary Anomaly LRS & Hushed Cunning (`v0.24–v0.26`):** Toggle 1-click MegaMod HD mode with a 76-second intro score, sweep neighboring stars for **"Planetary Anomaly Detected"** and bio-signatures via the in-game **Long-Range Scanner (`L`/`Home`)**, shatter the frost-veil freezing the rhyming **Mycelid Chorus** at `Cunning (570.8 : 460.4)`, and hear **The Stillness** speak directly at `3 / 6 / 9` dimmed stars.
- **Echo-Weighted Moral Clock, Dimmed-Star Requiems & Mid-Game Silence Tiers (`v0.23–v0.26`):** Your hull's **Sa-Matra Echo (`0–10`)** drives QuasiSpace Rift Strain (`x/8`). Landing on dimmed stars lets you **Record a Black-Box Requiem** (3 Requiems unlock permanent `-1` Echo Chorus Resonance + relight 1 dimmed star, naming every Requiem world in the Epilogue) or **Strip-Mine Wreckage** (`+1,200 RU` + `5` Exotics for a `+1` Echo hull scar).
- **Three Realms, 33 Flagship Modules, 26 Rare Worlds & 4 Earned Endings (`v0.20–v0.29`):** Carry two distinct Portal Spawners (QuasiSpace + crimson-violet Under-Space), fit the Arilou **Drift Refinery** for deep-space ore-to-fuel, survey **26 Rare Worlds** (10 Rainbow, 8 Diamond, 8 Black) for **Trader Krell** (pure buyer) to unlock 13 tech tiers, recruit your **Phase-Silver Mirror Wingman**, reunite **Stone-Speaker Korrath** (Living Taalo) with the **Iron Penitents**, meet **Archon Vael-Orr** (Last Living Precursor), and earn one of **4 gated endings** (*Laleel's Seal*, *Krag's Bleed-Off*, *Static Cult's Lullaby*, or *The Precursor Accord*) with a **Dynamic Epilogue** and **Shareable Voyage Ledger Card (PNG)**.

---

## Repository Layout

```text
uqm-pale-door/
├── engine/                     # Modified UQM MegaMod 0.8.5 C source (Emscripten 3.1.74 WASM)
├── docs/
│   ├── CANON.md                # Authoritative v0.20–v0.29 lore, timeline & ending-gate bible
│   └── WORLD.md                # World Bible, 16 faction sheets & relationship matrix
├── WALKTHROUGH.md              # Complete v0.29 walkthrough & Seed 215908 coordinate tables
├── scripts/
│   ├── build-addon.py          # Builds public/assets/pale-door.uqm + strict Lua/lore/RMP checks
│   ├── dump-merged-dialogue.py # Merges all dialogue overlays & runs Canon Pass linter
│   ├── generate-neural-voices.py # Synthesizes 19-race Neural AI voice pack (pale-door-voices.uqm)
│   ├── test-gameflow.py        # Solo headless Playwright end-to-end campaign & HUD verification
│   ├── apply-studio-patch.py   # Imports JSON patches & portraits from Pale Door Story Studio
│   └── story/                  # Modular story & dialogue overlay layers (through wave18_v029_polish)
├── addon-src/pale-door/        # Custom artwork (.png/.ani), rewritten texts, music & pale-door.rmp
├── studio/
│   └── Pale_Door_Story_Studio.html  # Visual drag-and-drop scene/portrait/dialogue editor
├── public/                     # Web app, Live-Synced Star Atlas (/atlas.html), PWA SW, WASM & packs
├── server.mjs                  # Local COOP/COEP dev server (required for SharedArrayBuffer)
├── firebase.json               # Firebase Hosting COOP/COEP + cache headers
├── LICENSE                     # GNU General Public License v2 (Engine source code)
└── COPYING-UQM                 # Toys for Bob CC BY-NC-SA 2.5 content license & UQM terms
```

---

## Building From Source

### 1. Validate Canon & Rebuild `pale-door.uqm`
```bash
python3 scripts/dump-merged-dialogue.py --strict
python3 scripts/build-addon.py
```
`build-addon.py` automatically downloads and caches `public/assets/mm-0.8.5-content.uqm` if missing.

### 2. Compile the WebAssembly Engine (Emscripten `3.1.74`)
> **Important:** Use **Emscripten `3.1.74`** (newer 5.x–7.x builds regress `-pthread` + `-sASYNCIFY` locking in Super Melee).
```bash
source /path/to/emsdk/emsdk_env.sh
export EMSCRIPTEN=1
cd engine
./build.sh uqm -j$(nproc)
cp UrQuanMasters.js UrQuanMasters.wasm ../public/wasm/
```

### 3. Preview Locally & Run End-to-End Tests
```bash
PORT=8081 node server.mjs
python3 -u scripts/test-gameflow.py --port 8089 --shots /tmp/uqm-e2e
```

---

## Credits & Open-Source Licensing

- **Original Game & Universe:** Based on *The Ur-Quan Masters*, originally created by **Fred Ford & Paul Reiche III** (Toys for Bob, Inc.), released as open source in 2002.
- **Engine Base:** Built on **UQM MegaMod 0.8.5** ([JHGuitarFreak/UQM-MegaMod](https://github.com/JHGuitarFreak/UQM-MegaMod)) and the open-source UQM community.
- **Engine Source Code License:** Licensed under the **GNU General Public License v2.0 or later** — see [`LICENSE`](LICENSE).
- **Game Content & Derivative Mod Assets:** Original UQM assets and derivative `pale-door.uqm` pack content are licensed under **Creative Commons Attribution-NonCommercial-ShareAlike 2.5 (CC BY-NC-SA 2.5)** — see [`COPYING-UQM`](COPYING-UQM). Strictly non-commercial fan project; not affiliated with or endorsed by Toys for Bob, Inc. or Stardock.
