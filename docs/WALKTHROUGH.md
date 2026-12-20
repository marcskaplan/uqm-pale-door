# Beyond the Pale Door 2.1 — Campaign Flowchart & Walkthrough Guide

> [!TIP]
> **Start a New Game** after deploying v2.1 to `uqm-web-new.web.app`. All 14 removed classic SC2 races are now marked extinct (`DEAD_GUY`), so every old homeworld (such as the Crystal Spindle Ruins at `Beta Coilreach` and the Resonance Helix Spire at `Iota Shifting`) renders as silent Stillness-claimed Pale Drift ruins instead of spawning classic SC2 aliens.
>
> All exact star names and coordinates below are computed directly from the game's default Pale Drift seed (**Seed `215908`**). Every in-game NPC now speaks these exact star names dynamically so you can also follow the story purely through dialogue!

---

## 1. Graphical Quest & Clue Flowchart

```mermaid
flowchart TD
    START["START: Lantern System (503.9 : 37.3)<br/>Dock at The Lantern (Planet 3, Moon 0)"]
    LALEEL["Caretaker Laleel Briefing<br/>• Day-1 Pale Door Key (3 fuel/jump)<br/>• 2 Arilou Skiffs + 4,000 RU<br/>• Leads: QuasiSpace, Krell, Mycelids, Veshari"]

    OPT_CLENCH["Optional: Quiet Rim (Planet 6)<br/>Recruit Scout Clench (safe landing)"]
    OPT_KRELL["Optional Hub: Trader Krell (Melnorme)<br/>Alpha Braidstar (486.1 : 26.2)<br/>Sell Bio + Rainbow Beacons for Tech & Intel"]

    START --> LALEEL
    LALEEL -.-> OPT_CLENCH
    LALEEL -.-> OPT_KRELL

    %% Anchor 1: Arilou & QuasiSpace Upgrade
    A1_STEP1["ANCHOR 1: Jump via Pale Door Key<br/>Visit Arilou Watchers at Falayalaralfali<br/>QuasiSpace (613.4 : 590.0)"]
    A1_STEP2["Clue: Fallen Penitent Wreck<br/>Epsilon Stingveil (629.1 : 220.8)<br/>QS Exit 496.0:468.0 -> Salvage Anchor Core"]
    A1_REWARD["Return Anchor Core to Falayalaralfali<br/>• Pale Door Key upgraded: 1 FUEL/jump<br/>• Receive FLARE STABILIZER<br/>• Clue: Lattice Forge at Delta Lattice<br/>• Stillness Sphere shrinks (-45)"]

    LALEEL --> A1_STEP1 --> A1_STEP2 --> A1_REWARD

    %% Anchor 2: Stillness Ward
    A2_STEP1["ANCHOR 2: Orz Unmasked (Smiling Reef)<br/>Alpha Ephemeris (200.4 : 44.1)<br/>QS Exit 450.0:520.0 -> Be polite!"]
    A2_REWARD["Clue: Stillness Ward Moon<br/>Eta Ephemeris (174.0 : 42.3)<br/>QS Exit 452.0:474.0 -> Pick up STILLNESS WARD<br/>• Stillness Sphere shrinks (-30)<br/>• Counts as Anchor Proof"]

    LALEEL --> A2_STEP1 --> A2_REWARD

    %% Anchor 3: Androsynth Echoes & Stabilizer Vault
    A3_STEP1["ANCHOR 3: Archivist Vance (Echo Vault)<br/>Threshold Key (74.2 : 226.8)<br/>QS Exit 488.0:482.0"]
    A3_STEP2["Clue: Iron Penitent Stabilizer Vault<br/>Beta Sailsong (92.6 : 397.2)<br/>QS Exit 524.0:468.0 -> Verify Vault"]
    A3_REWARD["Return to Vance -> Get ECHO SHUTTLE<br/>Unlock Vault at Beta Sailsong<br/>• Allies Androsynth Echoes immediately<br/>• Stillness Sphere shrinks (-40)<br/>• Counts as Anchor Proof"]

    LALEEL --> A3_STEP1 --> A3_STEP2 --> A3_REWARD

    %% Anchor 4: Great Chime & Harmonic Core
    A4_STEP1["ANCHOR 4: Mycelid Chorus (Spore-Heart)<br/>Cunning (570.8 : 460.4)<br/>QS Exit 528.0:506.0 -> Get Cracked Chime<br/>& exact clues to all 3 crystals"]
    A4_P1["1. Chime Sphere (2,500 RU, no slavery)<br/>Korrak Prime: Beta Smiling Reef (364.1 : 251.2)<br/>QS Exit 530.0:528.0"]
    A4_P2["2. Crystal Spindle (Silent Ruins)<br/>Beta Coilreach (781.2 : 656.2)<br/>QS Exit 548.0:542.0"]
    A4_P3["3. Resonance Helix (Unguarded Ruins)<br/>Iota Shifting (514.5 : 687.5)<br/>QS Exit 498.0:544.0"]
    A4_VESHARI["Return Restored GREAT CHIME to Veshari<br/>Eta Longreach (620.8 : 422.9)<br/>QS Exit 472.0:506.0<br/>• Allies Veshari + Mycelids<br/>• Stillness Sphere shrinks (-45)"]
    A4_CORE["Claim HARMONIC CORE<br/>Delta Longreach (627.0 : 383.3)<br/>QS Exit 480.0:530.0"]

    LALEEL --> A4_STEP1
    A4_STEP1 --> A4_P1 --> A4_VESHARI
    A4_STEP1 --> A4_P2 --> A4_VESHARI
    A4_STEP1 --> A4_P3 --> A4_VESHARI
    A4_VESHARI --> A4_CORE

    %% Anchor 5: Lattice Architects & Iron Penitents Oath
    A5_ARCH["ANCHOR 5A: Awaken Lattice Architects<br/>Delta Lattice (725.0 : 458.3)<br/>QS Exit 476.0:468.0<br/>Activate FLARE STABILIZER in orbit!<br/>• Unlocks Architect Conduits"]
    A5_OATH["ANCHOR 5B: Oath of the Anchor<br/>Hail any Iron Penitent patrol<br/>Near Beta Galehorn (303.5 : 517.8)<br/>Speak Oath while holding Anchor Proof<br/>• Allies Iron Penitents + lifts cordon<br/>• Stillness Sphere shrinks (-40)"]

    A1_REWARD --> A5_ARCH
    A2_REWARD --> A5_OATH
    A3_REWARD --> A5_OATH
    A4_CORE --> A5_OATH

    %% Final Fusion & Climax
    FUSION["FINAL FUSION at Delta Lattice<br/>Bring HARMONIC CORE + Ward or Oath<br/>• Architects fuse Core into Vanguard<br/>• Max Drives/Jets + Stillness shrinks (-50)"]
    FINAL["FINAL BATTLE: THE THRESHOLD<br/>Alpha Plumbline (142.5 : 540.4)<br/>QS Exit 508.0:454.0<br/>Break Void-Shard Guard -> Seal Below<br/>Reopen the Long Door Home!"]

    A5_ARCH --> FUSION
    A4_CORE --> FUSION
    A5_OATH --> FUSION
    FUSION --> FINAL
```

---

## 2. How the In-Game Clue Chain Flows (No Guessing Required!)

Every step now hands you the next exact star name directly in dialogue:

1. **Caretaker Laleel (`The Lantern`)** starts you off with your **Day-1 Pale Door Key** and gives you your first 4 leads: **Falayalaralfali** (inside QuasiSpace), **Trader Krell** (`Alpha Braidstar`), the **Mycelid Chorus** (`Cunning`), and the **Veshari** (`Eta Longreach`). Asking her *"Intelligence Briefing"* or *"What should our next move be?"* also points to **Archivist Vance** (`Threshold Key`), the **Stillness Ward** (`Eta Ephemeris`), and the **Lattice Forge** (`Delta Lattice`).
2. **Arilou Watchers (`Falayalaralfali`)** send you to the **Fallen Penitent Wreck** (`Epsilon Stingveil`) for the **Anchor Core**. When you return it, they upgrade your Pale Door Key to **1 fuel/jump**, give you the **Flare Stabilizer**, and tell you to use it at **`Delta Lattice`**.
3. **Mycelid Chorus (`Cunning`)** give you the **Cracked Chime** and recite the exact star names of all three missing crystals: **Korrak Prime** (`Beta Smiling Reef` — 2,500 RU), **Crystal Spindle Ruins** (`Beta Coilreach`), and **Resonance Helix Spire** (`Iota Shifting`), plus tell you to bring the mended Chime to the **Veshari** (`Eta Longreach`).
4. **Veshari (`Eta Longreach`)** unlock the **Harmonic Core** at **`Delta Longreach`** and point you directly to **`Delta Lattice`** for final fusion.
5. **Archivist Vance (`Threshold Key`)** gives you the exact star of the **Stabilizer Vault** (`Beta Sailsong`), hands over the **Echo Shuttle**, and unlocks her fleet immediately upon opening the vault.
6. **Trader Krell (`Alpha Braidstar`)** sells 8 Event Intel entries—every single one now points cleanly to an active Pale Drift 2.1 Anchor with zero classic SC2 dead ends!

---

## 3. Step-by-Step Playtest Walkthrough (Recommended Order)

### Phase 1 — Setup in Lantern System (`503.9 : 37.3`)
1. **Dock at The Lantern** (Planet 3 *Lantern Prime* → Moon 0).
   - **Check:** Caretaker Laleel's portrait and full spoken subtitle dialogue render cleanly; after naming your coalition you enter the custom **Arilou Lantern Waystation** menu immediately.
   - **Check:** Press `Esc` → **Devices** in space to confirm **Pale Door Key** is installed on Day 1, and confirm **2 Arilou Skiff escorts** on the right HUD.
2. **Recruit Scout Clench (Optional):** Land on **Planet 6 (*Quiet Rim*)** to meet Clench safely (0 crew lost).
3. **Mine / Refit:** Mine **Planet 1 (*Shards of Falay*)** if you want extra RU right away (you start with 4,000 RU, already enough for Korrak's 2,500 RU Chime Sphere!).
4. **Visit Trader Krell (Optional Early Tech):** Fly next door to **`Alpha Braidstar` (`486.1 : 26.2`)** to sell bio-scans or Rainbow World coordinates for **Bridge Credits** (buy Hull/Fuel/Bio-scanner upgrades or Drift Intel).

---

### Phase 2 — Anchor 1: QuasiSpace Upgrade & Flare Stabilizer *(Do First!)*
> [!IMPORTANT]
> Doing Anchor 1 first drops your **Pale Door Key** fuel cost from **3 fuel → 1 fuel per jump**, turning the entire 15-portal QuasiSpace web into an almost free instant fast-travel network for the rest of the game!

1. In HyperSpace, open `Esc` → **Devices** → **Pale Door Key** (**3 fuel**) to enter QuasiSpace at `500.0 : 500.0`.
2. Fly northeast to **Falayalaralfali (`613.4 : 590.0`)** and talk to the **Arilou Watchers** (ask about upgrading your Pale Door Key → they point you to `Epsilon Stingveil`).
3. Exit QuasiSpace via **Portal `496.0 : 468.0`** → emerges at `627.8 : 214.8`, right next to **`Epsilon Stingveil` (`629.1 : 220.8`)**.
4. Enter `Epsilon Stingveil`, scan for the energy signal on the wreck planet, and land to salvage the **Anchor Core**.
5. Fire the **Pale Door Key** back into QuasiSpace and return to **Falayalaralfali (`613.4 : 590.0`)**.
6. **Verify:**
   - Pale Door Key now costs only **1 fuel** per jump!
   - **Flare Stabilizer** appears in your **Devices** menu!
   - Open StarMap → the **Stillness Sphere** visibly shrinks!

---

### Phase 3 — Anchor 2: Orz Unmasked & The Stillness Ward
1. Jump into QuasiSpace (1 fuel) and take **Portal `450.0 : 520.0`** → emerges near **`Alpha Ephemeris` (`200.4 : 44.1`)** (*Smiling Reef*).
2. Hail **Orz Unmasked**, stay friendly (do **not** press them aggressively about the Androsynth / Below!), and ally with them.
3. Fly short distance west to **`Eta Ephemeris` (`174.0 : 42.3`)** (or take QS Portal `452.0 : 474.0`).
4. Scan for the energy blip on the protected moon and land to pick up the **Stillness Ward**.
5. **Verify:** Stillness Ward is in Devices, Stillness Sphere shrinks, and you now hold **Anchor Proof**!

---

### Phase 4 — Anchor 3: Androsynth Echoes & Stabilizer Vault
1. Jump into QuasiSpace (1 fuel) and take **Portal `488.0 : 482.0`** → emerges right next to **`Threshold Key` (`74.2 : 226.8`)** (*Echo Vault*).
2. Speak with **Archivist Vance** → ask about the Stabilizer Vault → she points you to **`Beta Sailsong` (`92.6 : 397.2`)**.
3. Jump via QuasiSpace **Portal `524.0 : 468.0`** → emerges right next to **`Beta Sailsong` (`92.6 : 397.2`)**. Orbit the vault world and land once to log the sealed bay.
4. Jump back to **`Threshold Key`** (QS Portal `488.0 : 482.0`), tell Vance you verified the vault, and receive the **Echo Shuttle**.
5. Return to **`Beta Sailsong`**, land on the vault planet to unseal it!
6. **Verify:** Androsynth Echoes immediately ally (no Mycon trap!), Echo craft unlock at **The Lantern**, and the Stillness Sphere shrinks!

---

### Phase 5 — Anchor 4: The Great Chime & Precursor Harmonic Core
1. **Get the Cracked Chime:** Jump via QS **Portal `528.0 : 506.0`** → **`Cunning` (`570.8 : 460.4`)** (*Spore-Heart*). Talk to the **Mycelid Chorus** → receive the **Cracked Chime** and the exact coordinates of all 3 crystals.
2. **Crystal 1 — Chime Sphere (`2,500 RU`):**
   - Jump via QS **Portal `530.0 : 528.0`** → **`Beta Smiling Reef` (`364.1 : 251.2`)** (*Korrak Prime*).
   - Hail the **Korrak Syndicate** and choose *"We want to buy the Veshari Chime Sphere (2,500 RU)"*.
   - **Verify:** Costs **2,500 RU** with **zero crew lost**!
3. **Crystal 2 — Crystal Spindle *(Verify v2.1 Fix!)*:**
   - Jump via QS **Portal `548.0 : 542.0`** → **`Beta Coilreach` (`781.2 : 656.2`)** (*Crystal Spindle Ruins*).
   - **Verify:** **NO classic Pkunk appear!** Orbit the planet, scan the ruins, and land to pick up the **Crystal Spindle** cleanly.
4. **Crystal 3 — Resonance Helix:**
   - Jump via QS **Portal `498.0 : 544.0`** → **`Iota Shifting` (`514.5 : 687.5`)** (*Resonance Helix Spire*).
   - **Verify:** **NO classic Thraddash appear!** Land and pick up the **Resonance Helix**. *(Your Cracked Chime automatically assembles into the restored **Great Chime**!)*
5. **Restore the Veshari:**
   - Jump via QS **Portal `472.0 : 506.0`** → **`Eta Longreach` (`620.8 : 422.9`)** (*Bell-Spire*).
   - Present the restored **Great Chime** to the **Veshari** → rallies both Veshari & Mycelids and shrinks the Stillness Sphere!
6. **Claim the Harmonic Core:**
   - Fly just north (or QS Portal `480.0 : 530.0`) to **`Delta Longreach` (`627.0 : 383.3`)**, land on the vault moon, and pick up the **Harmonic Core**!

---

### Phase 6 — Anchor 5: Lattice Architects & Oath of the Anchor
1. **Awaken the Lattice Architects:**
   - Jump via QS **Portal `476.0 : 468.0`** → **`Delta Lattice` (`725.0 : 458.3`)**.
   - **Verify:** No classic Ilwrath ambush! Orbit the shielded crystal world → open `Esc` → **Devices** → activate **Flare Stabilizer**!
   - Talk to the awakened **Lattice Architects** and ask for their ship schematics to unlock **Architect Conduits** at **The Lantern**!
2. **Swear the Oath of the Anchor (Iron Penitents):**
   - Fly into Iron Penitent space near **`Beta Galehorn` (`303.5 : 517.8`)** while carrying your Anchor Proof (**Stillness Ward**, unlocked **Stabilizer Vault**, or **Harmonic Core**).
   - Hail any **Iron Penitent** patrol and select *"By the Oath of the Anchor -- we carry the Precursor relics to seal the Threshold together!"*
   - **Verify:** Iron Penitents peaceably ally with you, unlock **Penitent Anchorites** at The Lantern, lift their Threshold cordon (no Dnyarri needed!), and shrink the Stillness Sphere!

---

### Phase 7 — Final Fusion & Sealing The Threshold
1. **Fuse the Harmonic Core:** Return to **`Delta Lattice` (`725.0 : 458.3`)** (QS Portal `476.0 : 468.0`). Because you hold both the **Harmonic Core** AND the **Stillness Ward / Iron Penitents' Oath**, the Lattice Architects fuse 10 crystal amplifiers around the Core onto your Vanguard, max out your drives/jets, and shrink the Stillness Sphere one final time!
2. **Build Your Final Wing:** Jump home via QS **Portal `456.0 : 456.0`** → **`Lantern` (`503.9 : 37.3`)** → dock at **The Lantern** and build an escort wing of **Architect Conduits**, **Penitent Anchorites**, **Veshari Resonators**, and **Androsynth Echoes**.
3. **Final Assault at The Threshold:**
   - Jump via QS **Portal `508.0 : 454.0`** → emerges right next to **`Alpha Plumbline` (`142.5 : 540.4`)** (*The Threshold*).
   - Break through the **Stillness Void-Shard** guard fleet, storm the Threshold spire, and detonate the amplified Harmonic Core to seal the Voice of Below and trigger the **Beyond the Pale Door** ending!

---

## 4. Quick-Reference Atlas (Seed `215908`)

### All 15 QuasiSpace Portals (`QuasiSpace Coords → HyperSpace Exit`)

| # | QuasiSpace Vortex | HyperSpace Exit | Nearest Pale Drift Target |
| :-: | :--- | :--- | :--- |
| 0 | `472.0 : 452.0` | `74.4 : 36.4` | **Gamma Shale** (`80.3 : 33.7` — Alternate Flare Beacon) |
| 1 | `508.0 : 454.0` | `136.7 : 542.9` | **Alpha Plumbline** (`142.5 : 540.4` — **The Threshold**) |
| 2 | `456.0 : 456.0` | `504.0 : 33.8` | **Lantern** (`503.9 : 37.3` — **Home Waystation**) |
| 3 | `476.0 : 468.0` | `727.8 : 462.5` | **Delta Lattice** (`725.0 : 458.3` — **Lattice Architects**) |
| 4 | `496.0 : 468.0` | `627.8 : 214.8` | **Epsilon Stingveil** (`629.1 : 220.8` — **Anchor Core Wreck**) |
| 5 | `524.0 : 468.0` | `90.0 : 402.0` | **Beta Sailsong** (`92.6 : 397.2` — **Stabilizer Vault**) |
| 6 | `452.0 : 474.0` | `168.1 : 39.8` | **Eta Ephemeris** (`174.0 : 42.3` — **Stillness Ward**) |
| 7 | `488.0 : 482.0` | `70.3 : 229.2` | **Threshold Key** (`74.2 : 226.8` — **Androsynth Echo Vault**) |
| 8 | `472.0 : 506.0` | `615.7 : 419.7` | **Eta Longreach** (`620.8 : 422.9` — **Veshari Bell-Spire**) |
| 9 | `528.0 : 506.0` | `566.1 : 460.4` | **Cunning** (`570.8 : 460.4` — **Mycelid Spore-Heart**) |
| 10 | `450.0 : 520.0` | `195.5 : 39.4` | **Alpha Ephemeris** (`200.4 : 44.1` — **Orz Smiling Reef**) |
| 11 | `530.0 : 528.0` | `360.9 : 246.5` | **Beta Smiling Reef** (`364.1 : 251.2` — **Korrak Prime**) |
| 12 | `480.0 : 530.0` | `630.8 : 378.9` | **Delta Longreach** (`627.0 : 383.3` — **Harmonic Core Vault**) |
| 13 | `548.0 : 542.0` | `780.3 : 659.4` | **Beta Coilreach** (`781.2 : 656.2` — **Crystal Spindle Ruins**) |
| 14 | `498.0 : 544.0` | `511.3 : 687.3` | **Iota Shifting** (`514.5 : 687.5` — **Resonance Helix Spire**) |
| ★ | `613.4 : 590.0` | *(Inside QuasiSpace)* | **Falayalaralfali** — **Arilou Watchers Sanctuary** |

### Precursor Rainbow Beacons *(Bonus Bridge Credits from Trader Krell!)*
Just enter any of these systems to log a Rainbow World and sell its coordinates to **Trader Krell** at `Alpha Braidstar` (`486.1 : 26.2`) for **500 Bridge Credits each**:
- `Delta Cinderfall` (`290.8 : 26.9`) • `Highdrift` (`656.2 : 127.0`) • `Gamma Longreach` (`612.5 : 393.7`) • `Zeta Cranewing` (`258.3 : 375.0`) • `Theta Shifting` (`514.5 : 695.8`) • `Gamma Falayward` (`72.9 : 620.8`) • `Zeta Farlens` (`16.7 : 287.5`) • `Mu Wyrmdrift` (`231.0 : 870.2`) • `Beta Scalebright` (`822.9 : 804.1`) • `Codex` (`990.9 : 235.9`)
