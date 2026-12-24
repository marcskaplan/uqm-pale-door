# The Ur-Quan Masters: Beyond the Pale Door (`v0.23` Alpha/Beta)

An **unofficial, non-commercial fan-made total conversion** built on **UQM MegaMod 0.8.5 WebAssembly** — playable directly in any modern browser with offline PWA support, **19 Neural AI voices**, **23 rotating ambient tracks**, an **Echo-Weighted Moral Clock & Requiem System**, a **Live-Synced Tactical StarMap & Expedition HUD**, **Shareable Voyage Ledger Cards**, and zero backend required.

- **Play Online:** https://uqm-web-new.web.app
- **Interactive 502-Star Galaxy Atlas:** https://uqm-web-new.web.app/atlas.html
- **Walkthrough & Exact Seed `215908` Coordinates:** [`WALKTHROUGH.md`](WALKTHROUGH.md)
- **Authoritative Lore Bible (`v0.20+`):** [`docs/CANON.md`](docs/CANON.md)
- **Visual Story Editor:** [`studio/Pale_Door_Story_Studio.html`](studio/Pale_Door_Story_Studio.html)

---

## Story & Engine Overhaul (`v0.20` Canon + `v0.21` Endings + `v0.22` StarMap + `v0.23` Silence & Echo)

**Five Earth years to the day after the Sa-Matra exploded**, the old battleground remains a dead wasteland with a slowly widening silver spatial gap. Earth and the Chmmr salvaged the ruined original *Vindicator* wreck, fused it with Precursor alloy into a new **Vindicator-class flagship** (named by the player), and sent its war-tested veteran captain to investigate. Something between captain and Precursor keel answered the rift — pulling your flagship across **alone**, slamming the Pale Door shut behind you, shearing your weapons bare, and scrambling your ship's clocks (`CLK ??·????`).

Waiting on the far side of the galaxy is **The Lantern** — an ancient Arilou lighthouse stationed out in the **Pale Drift** for **over 50,000 Earth years** (`Arilou Year AY 51725`).

### Key Features Over Classic UQM
- **Echo-Weighted Moral Clock, Dimmed-Star Requiems & Mid-Game Silence Tiers (`v0.23`):** Your hull's **Sa-Matra Echo (`0–10`)** directly drives how fast QuasiSpace/Under-Space jumps strain the frontier (**Ghost Stealth `Echo <= 1`** pauses QuasiSpace strain; loud hulls accelerate dimming!). Landing on dimmed `[STATIC]` stars offers an interactive choice: **Record Black-Box Requiem** (deliver `3+` to the Mycelid Chorus for permanent **`-1` Echo Chorus Resonance**) or **Strip-Mine Wreckage** (`+1,200 RU` + `5` Exotics at the cost of a permanent `+1` Echo hull scar). Reaching `3 / 6 / 9` dark stars escalates bridge alerts, shifts exploration music darker, and triggers reactive Laleel & Krell warnings — while 9 Drift factions dynamically react to your live Echo level in Lua!
- **True Phase-Silver Mirror Wingman & Grieving Veshari Elders (`v0.23`):** Synchronizing with your out-of-phase Mirror at Alpha Plumbline recruits a custom **Phase-Silver Mirror Flagship Wingman** (distinct from classic Super Melee Earthling Cruiser) that flies alongside you in Under-Space Tether battles with live `[WINGMAN COMMS]` radio break-ins. At Bell-Spire, confront a new side dilemma with the **Grieving Veshari Elders** — persuade them via the Mycelid Memory Archive or respect their quiet hush, shaping the Dynamic Epilogue Ledger.
- **Live Expedition HUD, Shareable Voyage Ledger Card (PNG) & Rich Save Slots (`v0.23`):** Open **`Expedition HUD`** in the top bar for live Echo, Moral Clock, Silence Tier, Requiems, Active Leads, and Earned Endings; click **`Voyage Card`** (or the Epilogue toast) to download a **1200×675 PNG Campaign Chronicle**; and inspect rich ship/date/Silence/Echo badges on every browser save slot.
- **Tactical StarMap, Native Long-Range Scanner & Live-Synced Star Atlas (`v0.22`):** Decluttered Clean grid mode (`C`/`G`), intuitive `+`/`-`/`0` progressive zoom with de-collided star labels, an interactive **in-game Long-Range Scanner (`L`/`Home`)** showing orbital diagrams, planet classes, fuel reach, and nearby-star cycling, plus a 2-way **Live-Synced Star Atlas Drawer** (`Star Atlas` topbar button) with **Fog-of-War / Clean / Full Atlas** modes, 3-tier semantic zoom (Galaxy → Sector → animated **Orbital System View**), interactive Radar Scope, and 1-click **Plot Autopilot in Game**.
- **Arilou Drift Calendar (`AY 51725`) & Custom Ship Name:** Clocks arrive scrambled (`CLK ??·????`) until Caretaker Laleel syncs your bridge to `AY51725·...` at The Lantern. Dialogue, combat banners, and the epilogue dynamically use your chosen flagship name (`<% state.sis.getShipName() %>`).
- **Three Realms — TrueSpace, QuasiSpace & Under-Space ("Below"):** Carry **two distinct Portal Spawners** — the silver **Pale Door Key** (QuasiSpace) and Archivist Vance's **Abyssal Siphon** (blood-violet Under-Space, housing 3 Abyssal Tethers, the Amber Sanctuary, and the True Threshold Heart).
- **33 Flagship Modules (3× Arsenal), 4 Swappable Chassis & Precursor Astrolabe:** Fit the Arilou **Drift Refinery** to refine ore into fuel in deep space, earn 13 tech tiers from **Trader Krell** by surveying **26 Rare Worlds** (10 Rainbow, 8 Prism-Diamond, 8 Obsidian Black), inspect & build 4 chassis (*Vindicator-Class*, *Wraith-Drifter*, *Aegis Bastion*, *Prism Sovereign*), and expand your Long-Range Scanner (`120 / 180 / 240 ly`) via the **Precursor Astrolabe**.
- **Unreliable Narrators, Active Mirror Mystery, Living Taalo & Last Precursor:** Cross-examine conflicting Fatigue Black Boxes, trace 5 temporal footprints of your out-of-phase **Mirror self**, discover **Stone-Speaker Korrath** (Living Taalo Enclave at Eta Ephemeris) to heal the 20,000-year Ur-Quan wound, and meet **Archon Vael-Orr, the Last Living Precursor**, inside Under-Space.
- **Moral Clock, Earned Ending Gating & Dynamic Flag-Driven Epilogue:** Every ending at the True Threshold Heart (*Laleel's Seal*, *Krag's Bleed-Off*, *Static Cult's Lullaby*, and the bittersweet *Precursor Accord*) is **genuinely earned** through your investigation and Moral Clock restraint, followed by a 2-page **Dynamic Campaign Chronicle** reflecting your ship name, `AY 51725+`, exact dimmed-star toll, Mirror's fate, Veshari Elders, Requiems, and Drift Coalition allies.

---

## Repository Layout

```text
uqm-pale-door/
├── engine/                     # Modified UQM MegaMod 0.8.5 C source (Emscripten 3.1.74 WASM)
├── docs/
│   └── CANON.md                # Authoritative v0.20+ lore, timeline & ending-gate bible
├── WALKTHROUGH.md              # Complete v0.23 walkthrough & Seed 215908 coordinate tables
├── scripts/
│   ├── build-addon.py          # Builds public/assets/pale-door.uqm + strict Lua/lore/RMP checks
│   ├── dump-merged-dialogue.py # Merges all dialogue overlays & runs v0.20 Canon Pass linter
│   ├── generate-neural-voices.py # Synthesizes 19-race Neural AI voice pack (pale-door-voices.uqm)
│   ├── test-gameflow.py        # Solo headless Playwright 8-test end-to-end campaign & HUD verification
│   ├── apply-studio-patch.py   # Imports JSON patches & portraits from Pale Door Story Studio
│   └── story/                  # Modular story & dialogue overlay layers (through wave12_canon_pass)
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
