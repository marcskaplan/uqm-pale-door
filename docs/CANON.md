# *UQM: Beyond the Pale Door* — Authoritative Canon Sheet (v0.20+)

This document is the **single source of truth** for story, timeline, factions, relics, and endings. Every dialogue line, cutscene, planetary report, README, and walkthrough MUST agree with this sheet. Enforced automatically by `scripts/dump-merged-dialogue.py`.

---

## 1. Timeline & Calendar (`AY 51725`)

- **No Earth calendar years in-world** (`2155`, `2159` are NEVER used in dialogue, cutscenes, or the ship HUD).
- **Relative to Earth history (oblique):** You crossed the Pale Door **five Earth years to the day after the Sa-Matra exploded** — respecting whatever year a player finished *Star Control II*.
- **Time runs differently in the Pale Drift:** Forty thousand light-years across the rift, Earth chronometers scramble on transit (**`CLK ??·????`** on the ship HUD before docking at The Lantern).
- **The Arilou Drift Calendar (`AY 51725`):** The Arilou Watchers have kept station in the Pale Drift for **over 50,000 Earth years**. When Caretaker Laleel docks your ship at The Lantern, she syncs your chronometer to **Arilou Year `AY 51725`** (HUD format `AY51725·048`, advancing day-by-day to `AY51726·001`, etc.).
- **Precursor timescale:** **250,000 Earth years ago**, the Precursors' QuasiSpace traffic woke the Stillness; they built the **Pale Door** as a lock and stepped into Under-Space as living anchors. *(Never `200,000` or `a million years`.)*
- **Iron Penitent timescale:** **20,000 Earth years ago**, an Ur-Quan fleet — still carrying the Dnyarri/Taalo guilt — followed a Precursor distress beacon into the Drift and swore the Path of the Anchor. *(Never `two centuries`.)*
- **The Concord of Five Lamps (Lost Golden Age):** **~5,000 Earth years ago**, a pan-species trade, song, and star-census compact united the frontier before fracturing in the Tariff Schism. Five seal-rings crown the Lamp One bronze charter, yet only four signatories remain legible (Proto-Veshari, early Korrak guilds, Mycelids, and the Tally) — the fifth signatory was **deliberately chiselled off** (foreshadowing the ancestors of the Hollowed). See [`docs/WORLD.md`](WORLD.md) for the full World Bible, 16 faction sheets, and Relationship Matrix.
- **The First Hush:** **~300 Earth years ago**, the Stillness's last major advance dimmed fourteen outer frontier stars, birthed the Static Cult's White-Noise Lullaby and the Hollowed nomads, and shaped today's Drift borders.

---

## 2. The Flagship & Player Identity

- **Ship Model:** A rebuilt **Vindicator-class Precursor hull**, salvaged from the shattered *Vindicator* wreck and braced with recovered Precursor ribs.
- **Ship Name:** Always the **player's chosen ship name** — `<% state.sis.getShipName() %>` in comm dialogue and `GLOBAL_SIS(ShipName)` in engine strings (defaulting to `Vindicator`, customizable at New Game). Never hardcode `"Vanguard"` or `"Vanguard Mk II"` in dialogue.
  - *Neural Voice TTS rule:* Spoken audio renders `<% state.sis.getShipName() %>` neutrally as `"your flagship"` / `"the flagship"` so subtitles show the exact custom name the player chose without spoken-name mismatches.
- **Why you crossed alone:** You were chosen as captain for your veteran experience against the Ur-Quan and the Sa-Matra when a widening rift opened in the wasteland where the Sa-Matra fell. Your ship was pulled across alone and the Pale Door snapped shut behind you.

---

## 3. Core Cosmology & The Single Twist

| Pillar | Single Canonical Truth |
| :--- | :--- |
| **What the Stillness is** | An ancient, once-dormant intelligence **Below** QuasiSpace. 250,000 Earth years ago, heavy Precursor QuasiSpace traffic rained down like scalding sparks and woke it. It seeks to hush loud minds into mirror-flat silence — and even offers genuine respite to the traumatized Ur-Quan. |
| **The Crateris Twin Rift** | Five Earth years ago, the **Sa-Matra explosion** at Delta Crateris cracked the outer hinge of the Precursors' Pale Door lock and tore twin rifts across 40,000 light-years (one in Crateris, one on the Pale Drift rim). The cold hush spreading from both cracks is **not** created by the bomb — it is the ancient Stillness reaching up through the broken hinge. |
| **Who pulled you through** | **Your future self (the Mirror)** — from a failed timeline where you reached the Heart and chose wrong — reached backward through the broken hinge to pull your ship across for a second chance, while **Archon Vael-Orr's** dying Anchor Lock caught your Precursor-ribbed hull. Arilou Watchers saw something reach across from the far side, without knowing it was you. |
| **The Lantern & Caretaker Laleel** | An Arilou waystation anchored in the Pale Drift for **over 50,000 Earth years** — already here long before you arrived. Laleel's secret guilt (Order `44-Null`, stamped onto your old *Vindicator* bridge signet pulled from the Amber Graveyard): she saw the hinge cracking after the Sa-Matra blast and sealed the report instead of warning Earth. |
| **Trader Krell (Melnorme)** | A **local Deep-Rim Melnorme Directorate** trader (never "stranded"). His Guild spans multiple spiral arms — explained **once** (`KNOW_BECAUSE`). He is strictly a **pure buyer** of rare anomalous world surveys and does not know where or how many exist. |
| **Living Taalo & Eta Ephemeris** | One surviving Taalo Ark sleeps at **Eta Ephemeris**, guarded by guilt-ridden Iron Penitents. There is **one** Taalo relic — the **Taalo Resonance Stone** (no duplicate Stillness Ward / Orz Membrane clutter). |
| **Under-Space & The Tethers** | The Precursors' anchor vault beneath QuasiSpace, where Archon **Vael-Orr** (the Last Living Precursor) is fading into the Amber Graveyard. The three **Silence Tethers** pin the corrupted lock; breaking them opens access to the True Threshold Heart. |
| **Hushed Cunning (Mycelid Chorus)** | **Cunning (`570.8 : 460.4`)**, home of the gentle Mycelid Chorus (`Cunning I`), starts **extinguished beneath a Stillness frost-veil** on Day 1 (black eclipse sun, frozen planet, sensors & landing blocked, no aliens at the planet until unlocked; only lone 1-ship refugee pods drift in HyperSpace without knowing where any resonance artifacts lie). Returning to `Cunning I` with ANY living resonance (Taalo Resonance Stone, restored Veshari Harmonic Chord, decoded Static Cult Lullaby, or 2+ Recorded Requiems) lets your ship shatter the frost-veil, rekindle Cunning's green sun, free and ally the Chorus (`+4` Spore-Pods, `+1,500 RU`, permanent `-1` Echo Canopy Blessing), and unlock Requiem Archiving & Star Relighting. |
| **Single Main Campaign** | **Dead Relay → Krag & Static Cult Lullaby → Veshari Tuning Matrix & Harmonic Core → Lattice Architects (2 Rainbow Beacons) → Vance & Abyssal Siphon (2 Fatigue Black Boxes + Orz Phase Key) → Alpha Plumbline Mirror Reveal → Under-Space Tethers & True Heart.** *(Purged: Five Harmonic Anchors, 3-Crystal Great Chime, Flare Stabilizer, Mycon spore trap, Escape Pod finale, Eleventh Rainbow World tease, "Un-Erased Captain" docstring.)* |

---

## 4. Earned Endings (v0.21)

Every ending requires prior campaign choices and carries a real bittersweet cost:

| Ending | Unlock Requirement | Bittersweet Price |
| :--- | :--- | :--- |
| **Laleel's Seal** | Confronted Laleel with the Vindicator Signet (`PD8_LALEEL_RELIC_SHOWN`) — or fallback if no other philosophy is unlocked | The Pale Door locks permanently; the Drift is safe, yet you and your crew never return to Sol. |
| **Krag's Controlled Bleed-Off** | Recovered the Dead Relay coolant log (`PD5_CLUE_RELAY_LOG`) or struck Krag's deal (`PD5_KRAG_BLACKMAIL`) | Opens a messy, tariffed trade bridge home to Sol, yet the Stillness continues seeping and dimmed frontier stars remain dark. |
| **Static Cult's Lullaby** | Peacefully decoded the Static Cult Jammer (`PD5_JAMMER_DECODED`, tower intact) | Brokers a dreaming truce with Below; the Drift survives, yet only quiet low-Echo vessels may cross HyperSpace. |
| **The Precursor Accord** | **All four:** Met Archon Vael-Orr (`PD11_PRECURSOR_MET`) **+** Healed Iron Penitents with the Taalo Stone (`PD11_TAALO_URQUAN_HEALED`) **+** Synchronized Mirror Wingman (`PD11_MIRROR_ALLIED`) **+** Moral Clock ≤ 6 dimmed stars | **Your Mirror self takes Archon Vael-Orr's place as the living Under-Space Anchor.** Vael-Orr rests, the Pale Door heals cleanly, and YOUR flagship flies home — because a version of you chose to stay behind forever. |

The **Dynamic Epilogue** (`Victory()` in `fmv.c`) renders personalized summary cards after the ending slides reflecting:
1. Your custom flagship name (`GLOBAL_SIS(ShipName)`) and Drift date (`AY 51725+`)
2. Exact Moral Clock outcome (how many stars dimmed and stayed dark vs. spared)
3. The Mirror's fate (Living Anchor sacrifice vs. reconciled vs. lost in the loop)
4. Iron Penitents & Living Taalo reunion status
5. Drift Coalition allies (Veshari, Mycelids, Androsynth Echoes / Vance, Spathi / Clench, Korrak Syndicate, Caretaker Laleel)
6. **v0.28 Echoes of the Frontier:** Archon Vael-Orr's shaped Final Stillness Chord (Remembrance / Apology / Quiet Promise) & Field Engineer Orin's Survey Diaries (Trail 2); Stone-Speaker Korrath's post-Reunion blessing & ancient Ur-Quan duets; The Tally's Concord Transit Beacon rebate; Krag–Cantor Sola Concord Border Truce (Trail 1); Brother Vorn's Penitent Deserter vindication (Trail 3); Hollowed Child's Letters kept in Cunning's Canopy or Vael-Orr's astrolabe (Trail 4); Laleel's gentle Order `44-Null` & Scout Lira acknowledgment (Trail 5); and the fates of **The Hollowed** (hidden / supplied / 42 families evacuated to The Lantern's Bay Four) and **Salvage Captain Rask's Kesh Salvage Clans** (defeated in combat / paid / salvage truce).
7. **v0.28.1 Cryptic & Distinct Voices, Clean StarMap & Rift-Damaged Hull Bays:** All Arilou dialogue — including the first docking with Caretaker Laleel (`commander.txt`, where Laleel explicitly notes the rift cracked all but one spare bay and that The Lantern's cradles can mend them), return Lantern conversations (`starbase.txt`), and Falayalaralfali Elders (`arilou.txt`) — uses classic Star Control II `*...*` emphasis and cryptic detachment rather than tutorial exposition; spoken alien dialogue across all 19 races avoids game-manual mechanics (exact RU numbers, Echo deltas, `(Trail N)` tags, and "Step one / Step two" checklists), keeping numeric feedback strictly on the HUD and Captain's Journal. Coming through the Pale Door rift cracked **11 of the flagship's 12 empty internal module bays** (rendered as fractured Precursor artifact plating), leaving only **1 intact spare bay** ready immediately alongside starter modules; each cracked bay is repaired at The Lantern's Outfit dock for **1,500 RU** before Precursor tech can be mounted there (persisted in Savegame Rev 13). The in-game Star Map displays clean star names only (no quest-lead suffixes); all three pages of the `F`-key Captain's Journal (`1:LOG`, `2:NOTES`, `3:LEADS`) remain blank until entries are actually discovered and support direct Autopilot course plotting on `ENTER` / `SPACE`; and unpurchased Precursor hull blueprints remain sealed/encrypted in the Blueprint Viewer until acquired.
8. **v0.29 Complete Bespoke Script, 100% Interactive Voicing, Archives Reader & Live Hull Cracks:** Closed every remaining vanilla dialogue fallback in Archon Vael-Orr (`pkunk.txt`, 180/180 bespoke) and Stone-Speaker Korrath (`slylandro.txt`, 114/114 bespoke), and synthesized Neural AI voices for all 32 previously silent interactive C `SpliceTrack` lines across `starbas.c`, `urquanc.c`, `utwigc.c`, `melnorm.c`, `druugec.c`, `pkunkc.c`, `blackurc.c`, and `talkpet.c` (zero silent `SpliceTrack(NULL, ...)` calls remain). Commissioning a newly fabricated Precursor hull (*Wraith-Drifter*, *Aegis Bastion*, or *Prism Sovereign*) at The Lantern's drydock spins a fresh intact spine and clears all remaining rift-damaged hull bays; the right-hand SIS mini-ship schematic (`DrawModules()`) renders live crimson/amber fracture ticks across damaged empty bays that clear immediately on repair or hull swap; and the `F`-key Captain's Journal adds a blank-until-discovered **Page 4 (`4:ARCHIVES`)** with a scrollable wrapped Field Log Reader for discovered Lore Trails & Frontier POIs plus `ENTER`/`SPACE` Autopilot plotting.
9. **v0.30 Lantern Prime Procedural Globe Parity, Wonder Surface Storms & Full 5-Episode HD Theater Pass:** Removed all remaining vanilla Sol/Earth globe and HD texture overrides (`EARTH_MASK_ANIM`, `IP_*_MASK_ANIM`, `solTexturesPresent`) so **Lantern Prime** (`SAPPHIRE_WORLD`) and every planet/moon in The Lantern Sanctuary match 1:1 from interplanetary flight through orbit and surface landing in both SD and MegaMod HD. Upgraded **Prism-Diamond Worlds** (prismatic refraction beams, twinkling crystal facets, prism-cyan arcs) and **Obsidian Black Worlds** (pulsing violet-gold Under-Space ground fissures, rising void embers, gravity-rift shockwave rings) with bespoke surface storms and hazard profiles, and recorded a fresh 5-episode `1280×960` 30 FPS MegaMod HD Playthrough Theater series showcasing `v0.30`.



