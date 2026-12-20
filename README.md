# The Ur-Quan Masters: Beyond the Pale Door

An **unofficial, non-commercial fan-made total conversion** built on **UQM MegaMod 0.8.5 WebAssembly** — playable right in any modern browser with offline PWA support and zero server backend.

- **Play Online:** https://uqm-web-new.web.app
- **Source Code:** https://github.com/marcskaplan/uqm-pale-door
- **Walkthrough & Flowchart:** [`docs/WALKTHROUGH.md`](docs/WALKTHROUGH.md)
- **Visual Story Editor:** [`studio/Pale_Door_Story_Studio.html`](studio/Pale_Door_Story_Studio.html)

---

## Story & Engine Overhaul (v2.1)

Four years after the fall of the Sa-Matra (Year 2159), an Arilou summons and a QuasiSpace fatigue-storm fling your Precursor flagship *Vanguard* and the **Lantern Waystation** forty thousand light-years from Sol into an uncharted cluster called **The Pale Drift**, where **The Stillness (Voice of Below)** turns entire civilizations *Numb*.

### Key Changes Over Classic UQM
- **Alien Home Sanctuary (`gensol.c`, `starbase.c`):** Sol, Earth, the Red Slave Shield, and Earth Starbase are replaced with the 6-world **Lantern Sanctuary** (*Shards of Falay*, *Beacon Hollow*, sapphire **Lantern Prime**, *Drifter's Veil*, *Still Deep*, *Quiet Rim*) and custom **Arilou Lantern Waystation** artwork.
- **QuasiSpace Core Highway (`starmap.c`, `devices.c`, `globdata.c`, `gameev.c`):** Start on Day 1 with the **Pale Door Key** (**3 fuel/jump**, upgraded to **1 fuel/jump** at Falayalaralfali), **2 Arilou Skiff escorts**, **15 QuasiSpace portals** anchored beside every major Pale Drift hub & Anchor landmark, and an **8-day/month** natural Pale Door window.
- **Pure 11-Faction Pale Drift Cast (`globdata.c`, `build.c`):** All 14 unused classic SC2 races are marked extinct (`DEAD_GUY`) and converted into silent Stillness-claimed ruins. Every active faction has bespoke 4-frame artwork and tightened dynamic `<% comm.getStarName(...) %>` clues.
- **5 Reworked Harmonic Anchor Quests & Expanding Still Zone:**
  - The **Stillness Sphere** actively expands on the StarMap and visibly shrinks (`PushBackStillness`) each time you restore an Anchor.
  - Non-slavery **2,500 RU** Chime Sphere purchase on Korrak Prime (`druugec.c`).
  - Direct **Stabilizer Vault / Echo Shuttle** quest with Archivist Vance (`syreenc.c`, `genvault.c`).
  - **Flare Stabilizer** reward from the Arilou Watchers in QuasiSpace (`arilouc.c`) to awaken the **Lattice Architects** (`genchmmr.c`, `chmmrc.c`).
  - Honorable **Oath of the Anchor** alliance with the **Iron Penitents** (`urquanc.c`)—no Dnyarri mind-control required.

---

## Repository Layout

```text
uqm-pale-door/
├── engine/                 # Modified UQM MegaMod 0.8.5 C source (Emscripten/WASM + Pale Door rework)
├── patches/
│   └── pale-door-engine.patch  # Clean unified diff against upstream UQM MegaMod 0.8.5
├── scripts/
│   ├── build-addon.py      # Builds public/assets/pale-door.uqm with strict tag/Lua/subtitle checks
│   ├── apply-studio-patch.py   # Imports JSON patches & dragged portraits from Pale Door Story Studio
│   ├── deploy-firebase.sh  # Firebase Hosting helper
│   └── story/              # Rewritten world, hub, and faction story modules
├── addon-src/pale-door/    # Custom artwork (.png/.ani), rewritten texts, and pale-door.rmp
├── studio/
│   └── Pale_Door_Story_Studio.html  # Visual drag-and-drop scene/portrait/dialogue editor
├── docs/
│   └── WALKTHROUGH.md      # Complete Seed 215908 walkthrough & Mermaid flowchart
├── public/                 # Static web app, PWA service worker, compiled WASM & pale-door.uqm
├── server.mjs              # Local COOP/COEP dev server (dual-stack)
├── firebase.json           # Firebase Hosting COOP/COEP + cache configuration
├── LICENSE                 # GNU General Public License v2 (Engine source code)
└── COPYING-UQM             # Toys for Bob CC BY-NC-SA 2.5 content license & UQM terms
```

---

## Building From Source

### 1. Obtain the Base UQM Content Archive
Place `mm-0.8.5-content.uqm` from the official [UQM MegaMod 0.8.5 release](https://sourceforge.net/projects/uqm-mods/files/MegaMod/) at `public/assets/mm-0.8.5-content.uqm`.

### 2. Rebuild the Story & Art Override Pack (`pale-door.uqm`)
```bash
python3 scripts/build-addon.py
```

Or edit scenes/dialogue/portraits visually in `studio/Pale_Door_Story_Studio.html`, export `pale-door-story-patch.json`, and apply it in one command:
```bash
python3 scripts/apply-studio-patch.py pale-door-story-patch.json
```

### 3. Compile the WebAssembly Engine (Emscripten)
```bash
source /path/to/emsdk/emsdk_env.sh
cd engine
./build.sh uqm -j2
cp UrQuanMasters.js UrQuanMasters.wasm ../public/wasm/
```

### 4. Run Locally or Deploy to Firebase Hosting
```bash
# Local dev server (serves required COOP/COEP headers for SharedArrayBuffer)
PORT=8081 node server.mjs

# Deploy static public/ folder to Firebase Hosting
npx firebase-tools deploy --only hosting --project <your-project-id>
```

---

## Credits & Open-Source Licensing

- **Original Game & Universe:** Based on *The Ur-Quan Masters*, originally created by **Fred Ford & Paul Reiche III** (Toys for Bob, Inc.), released as open source in 2002.
- **Engine Base:** Built on **UQM MegaMod 0.8.5** ([JHGuitarFreak/UQM-MegaMod](https://github.com/JHGuitarFreak/UQM-MegaMod)) and the open-source UQM community.
- **Engine Source Code License:** Licensed under the **GNU General Public License v2.0 or later** — see [`LICENSE`](LICENSE).
- **Game Content & Derivative Mod Assets:** Original UQM assets and derivative `pale-door.uqm` pack content are licensed under **Creative Commons Attribution-NonCommercial-ShareAlike 2.5 (CC BY-NC-SA 2.5)** — see [`COPYING-UQM`](COPYING-UQM). Strictly non-commercial fan project; not affiliated with or endorsed by Toys for Bob, Inc. or Stardock.
