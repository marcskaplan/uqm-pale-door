# -*- coding: utf-8 -*-
"""Pale Drift 5.0: The Scar of the Sa-Matra — Original Sequel Campaign Overlay.

Rewrites the core campaign arc across all hub & faction dialogues and planetary
discovery logs to match the 100% original 3-Arc + Under-Space ("Below") C-engine
quest graph (zero recycled SC2 Ultron/Mycon-Egg/Sun-Device/Talking-Pet fetch quests):

  PROLOGUE: 2155 Sa-Matra detonation tears a dimensional scar that bleeds open
            The Pale Door over four years, pulling the refitted Vanguard into
            The Pale Drift across Three Realms (TrueSpace, QuasiSpace, Under-Space).

  ARC 1 — The Siphon Conspiracy:
    Dead Relay Carrier Log -> Confront Factor Krag at Korrak Furnace ->
    Two-Path Player Choice:
      (A) Peace Path: Shatter the Static Cultist Hijack Jammer at Beta Orionis
          (unites Veshari + Mycelid Chorus + Korrak Syndicate for free!).
      (B) Mercenary Deal: Buy the intact Veshari Tuning Matrix + 2 Korrak Dredgers
          from Krag for 2,500 RU (loses Mycelid alliance!).
    Deliver Tuning Matrix to Cantor Sola -> Immediate Harmonic Core transfer!

  ARC 2 — The Androsynth Secret & Portal Spawner #2 (Abyssal Siphon):
    Recover 2+ of 3 drifting Fatigue Black Boxes + Silence the Iron Penitent
    Quarantine Patrol locking the Orz's Under-Space Door at Eta Ephemeris ->
    Win Orz Phase Membrane & Orz alliance -> Archivist Vance opens Faraday
    Chamber Zero and FORGES PORTAL SPAWNER #2: THE ABYSSAL SIPHON!

  ARC 3 — Twin Precursor Beacons & The Shadow Spire Twist:
    Orbit any 2 Precursor Rainbow Beacon Worlds to capture Twin Lattice
    Frequencies -> Lattice Architects awaken automatically at Delta Lattice and
    fuse the Harmonic Core -> Visit Alpha Plumbline to discover the HyperSpace
    Spire is ONLY A SHADOW PROJECTION!

  ENDGAME — Inside Under-Space ("Below"):
    Fire Portal Spawner #2 (Abyssal Siphon) in HyperSpace -> Enter crimson-violet
    Under-Space -> Shatter 3 Abyssal Tethers (Alpha, Beta, Gamma) -> Destroy
    THE TRUE THRESHOLD HEART inside Under-Space to seal the Scar of the Sa-Matra!
"""

WAVE5_LANDER_OVERLAYS = {
    "base/lander/energy/urquanbase.txt": [
        (
            "---- TACTICAL SCAN -- SHADOW SPIRE PROJECTION ----\n"
            "ALERT, CAPTAIN! THE TOWER ORBITING ALPHA PLUMBLINE IS NOT SOLID MATTER!\n"
            "AS THE GUARD WING FELL, THE SPIRE PHASE-SHIFTED INTO HOLLOW STATIC.\n"
            "PRECURSOR TELEMETRY CONFIRMS THIS IS ONLY A SHADOW PROJECTION CAST\n"
            "UPWARD FROM THE THIRD SPATIAL LAYER -- UNDER-SPACE (BELOW)!\n\n"
            "THE TRUE THRESHOLD HEART LIES DEEP INSIDE UNDER-SPACE AT 500.0 : 615.0,\n"
            "LOCKED BEHIND THREE ABYSSAL TETHERS (ALPHA, BETA, AND GAMMA).\n\n"
            "ACTION REQUIRED: RETURN TO HYPERSPACE AND ACTIVATE PORTAL SPAWNER 2\n"
            "(THE ABYSSAL SIPHON) FROM YOUR DEVICES MENU TO TEAR OPEN UNDER-SPACE,\n"
            "SHATTER ALL THREE TETHERS, AND DETONATE THE FUSED HARMONIC CORE INSIDE\n"
            "THE TRUE THRESHOLD HEART!"
        ),
        (
            "---- ORBITAL LOG -- SHATTERED VOID-SHARD RELAY ----\n"
            "This obsidian Stillness spire lies broken and cold. Spectral readings\n"
            "confirm it once channeled Under-Space whisper frequencies out into\n"
            "TrueSpace. With the relay dark, normal radio noise returns to orbit."
        ),
    ],
    "base/lander/energy/burvixcaster.txt": [
        (
            "---- ARC 1 CLUE -- KORRAK CARRIER LOG RECOVERED ----\n"
            "Inside this ruined listening relay sits a black-box telemetry ledger\n"
            "bearing Korrak Syndicate freight stamps! Decrypted entries reveal why\n"
            "the Veshari Great Chime failed: Factor Krag did NOT steal it for greed.\n\n"
            "THE STATIC CULTISTS AT BETA ORIONIS BLACKMAILED KRAG WITH A HIJACK\n"
            "JAMMER AIMED AT KORRAK FURNACE, FORCING HIM TO SIPHON THE VESHARI\n"
            "TUNING MATRIX OUT OF BELL-SPIRE.\n\n"
            "NEXT STEP: BRING THIS KORRAK CARRIER LOG TO FACTOR KRAG AT KORRAK\n"
            "FURNACE TO CONFRONT HIM -- AND CHOOSE PEACE OR MERCENARY BARGAIN!\n"
            "BONUS RECOVERY: FATIGUE BLACK BOX DATA PACKET LOGGED FOR ARC 2."
        ),
    ],
    "base/lander/energy/androsynth_ruins.txt": [
        (
            "---- ARC 2 CLUE -- FATIGUE BLACK BOX 1 RECOVERED ----\n"
            "Lead-lined Androsynth bunker console still humming with faint reactor\n"
            "warmth! Its shielded flight recorder preserves the true origin of the\n"
            "Bleed: four years ago, when your flagship detonated the Sa-Matra back\n"
            "in Orion, the blast cracked the dimensional floor between QuasiSpace\n"
            "and a third realm below -- UNDER-SPACE.\n\n"
            "DATA SEALED: BRING 2 OR MORE FATIGUE BLACK BOXES PLUS THE ORZ PHASE\n"
            "MEMBRANE TO ARCHIVIST VANCE AT ECHO VAULT TO FORGE PORTAL SPAWNER 2!"
        ),
        (
            "---- ARC 2 CLUE -- FATIGUE BLACK BOX 2 RECOVERED ----\n"
            "Archivist Vance's encrypted field diary recovered from the outer domes:\n"
            "'We watched the Scar of the Sa-Matra open like a violet cataract forty\n"
            "thousand light-years away. Through that crack came the Stillness.\n"
            "Only a second Portal Spawner -- tuned with an Orz Phase Membrane --\n"
            "can pierce Under-Space without shredding a starship hull.'"
        ),
        (
            "---- ARCHIVIST VANCE -- ECHO VAULT COORDINATES ----\n"
            "'If any human ship crossed the Pale Door after the Sa-Matra nova, find\n"
            "us at Echo Vault in Echohold. Bring at least two Fatigue Black Boxes\n"
            "and an Orz Phase Membrane from Eta Ephemeris, and we will open Faraday\n"
            "Chamber Zero together.'"
        ),
    ],
    "base/lander/energy/urquanwreck.txt": [
        (
            "---- ARC 2 CLUE -- FATIGUE BLACK BOX 3 RECOVERED ----\n"
            "The sundered hull of an Iron Penitent dreadnought that dove too close\n"
            "to an Under-Space rift. Its hardened neutronium black box records:\n"
            "'THE SPIRE AT ALPHA PLUMBLINE IS A MIRAGE. THREE ABYSSAL TETHERS IN\n"
            "UNDER-SPACE ANCHOR THE TRUE THRESHOLD HEART. ONLY AN ABYSSAL SIPHON\n"
            "SHIELDED BY AN ORZ PHASE MEMBRANE CAN REACH BELOW ALIVE.'\n\n"
            "FATIGUE BLACK BOX 3 LOGGED FOR ARCHIVIST VANCE AT ECHO VAULT!"
        ),
        (
            "---- SALVAGE COMPLETE -- ANCHOR CORE SECURED ----\n"
            "Your lander extracts both the Penitent Fatigue Black Box and the intact\n"
            "Anchor Core from the wreck's shielded engineering bay."
        ),
    ],
    "base/lander/energy/taalodevice.txt": [
        (
            "---- ARC 2 KEY -- ORZ PHASE MEMBRANE RECOVERED ----\n"
            "With the Iron Penitent Quarantine Patrol silenced over Eta Ephemeris,\n"
            "the sealed Under-Space Door springs open and yields a shimmering violet\n"
            "ORZ PHASE MEMBRANE! The Orz Unmasked hail your Vanguard in delight and\n"
            "pledge their fleet to your coalition!\n\n"
            "DELIVER THIS PHASE MEMBRANE PLUS 2 FATIGUE BLACK BOXES TO ARCHIVIST\n"
            "VANCE AT ECHO VAULT TO FORGE PORTAL SPAWNER 2 -- THE ABYSSAL SIPHON!"
        ),
    ],
    "base/lander/energy/sundevice.txt": [
        (
            "---- PORTAL SPAWNER 2 -- ABYSSAL SIPHON ----\n"
            "A dual-phase Precursor rift projector braided with an Orz Phase\n"
            "Membrane. Activated from your Devices menu in HyperSpace, it tears\n"
            "open a crimson-violet wormhole directly into UNDER-SPACE (BELOW)!"
        ),
    ],
    "base/lander/energy/chmmrbase.txt": [
        (
            "---- ARC 3 -- TWIN PRECURSOR BEACON LATTICE ----\n"
            "An ancient crystalline orbital dock circling the dormant Lattice\n"
            "Architects. Decoded beacon telemetry confirms their thermal stasis\n"
            "shell is NO LONGER tied to a solar flare engine -- it unlocks the\n"
            "moment any vessel orbits TWO Precursor Rainbow Beacon Worlds to sync\n"
            "the Twin Lattice Frequencies (or arrives with the Harmonic Core)!"
        ),
    ],
}


WAVE5_DIALOGUE_OVERLAYS = {
    "COMMANDER_OVERRIDES": {
        "ARE_YOU_SUPPLY_SHIP": (
            "Easy, Captain -- hold fire! This is Caretaker Laleel aboard The Lantern.\n"
            "Your Vanguard Mk II just tore clean through the Pale Door from forty thousand\n"
            "light-years away! Spatial shear scorched your plating and ripped off nearly\n"
            "every Orion-Arm weapon bay, dynamo, and shield module on the way across."
        ),
        "HAPPENED_TO_EARTH": (
            "Four years ago, in 2155, you sacrificed your original Precursor flagship inside\n"
            "the Ur-Quan Sa-Matra to save Earth -- so Starbase and the Chmmr built this\n"
            "second drydock hull, Vanguard Mk II, to study the anomaly left behind. Nobody\n"
            "knew that blast cracked QuasiSpace down into a third realm: Under-Space."
        ),
        "URQUAN_LEFT": (
            "Your hull frame survived, and our Arilou drydocks can refit Vanguard Mk II with\n"
            "native Pale Drift war-tech -- including Antimatter Bomb Throwers right here in\n"
            "Outfit, plus Hellfire Plasma Cannons and Singularity Lances from Trader Krell.\n"
            "To close the Scar forever, unravel the Siphon Conspiracy, forge the Abyssal\n"
            "Siphon with the Androsynth, and awaken the Lattice Architects via two Beacons!"
        ),
        "STARBASE_WILL_BE_READY": (
            "Dock at The Lantern whenever you need to sell mined minerals, mount Drift-Core\n"
            "Refineries (which turn raw ore directly into fuel in your Cargo hold!), or\n"
            "install Antimatter Bomb Throwers. You can also barter ore for fuel with any\n"
            "friendly Drift ship! Start with Arc 1 at the Dead Relay and Factor Krag!"
        ),
    },
    "STARBASE_OVERRIDES": {
        "BEFORE_WE_GO_ON_1": (
            "Welcome back aboard The Lantern, Captain. Hull scans show Vanguard Mk II's\n"
            "rift-scarred frame holding steady. Sell minerals here, refine Radioactives or\n"
            "Exotics straight into fuel inside MANIFEST -> CARGO, or mount a Drift-Core\n"
            "Refinery to convert all 8 mineral tiers with a 50 percent yield boost!"
        ),
        "BEFORE_WE_GO_ON_2": (
            "ARC 1 -- THE SIPHON CONSPIRACY: Recover the Korrak Carrier Log from the\n"
            "Dead Relay, confront Factor Krag at Korrak Furnace, then choose: break the\n"
            "Static Cultist Hijack Jammer at Beta Orionis (Peace Path: unites Veshari,\n"
            "Mycelids, and Korrak!) OR pay Krag 2,500 RU for the Tuning Matrix."
        ),
        "BEFORE_WE_GO_ON_3": (
            "ARC 2 -- THE ANDROSYNTH SECRET & PORTAL SPAWNER #2: Recover at least two\n"
            "Fatigue Black Boxes from the Frozen Ark, Dead Relay, or Penitent Wreck,\n"
            "and clear the Iron Penitent patrol at Eta Ephemeris for the Orz Phase\n"
            "Membrane. Bring them to Archivist Vance at Echo Vault to forge the Abyssal Siphon!"
        ),
        "BEFORE_WE_GO_ON_4": (
            "ARC 3 -- TWIN BEACONS & THE SHADOW SPIRE: Orbit any TWO Precursor Rainbow\n"
            "Beacon Worlds to awaken the Lattice Architects automatically and fuse your\n"
            "Harmonic Core. Then inspect Alpha Plumbline -- and fire the Abyssal Siphon\n"
            "in HyperSpace to enter Under-Space, shatter 3 Abyssal Tethers, and strike the Heart!"
        ),
        "RETURN_HELLO": (
            "The Lantern docks are green, Captain. Offload minerals here or outfit your\n"
            "battered Vanguard Mk II with Antimatter Bomb Throwers and Drift-Core Refineries.\n"
            "Three realms await -- use your Pale Door Key for QuasiSpace and Vance's\n"
            "Abyssal Siphon to dive straight into crimson Under-Space!"
        ),
    },
    "DRUUGE_OVERRIDES": {
        "INITIAL_TRADE_WORLD_HELLO": (
            "Factor Krag of the Korrak Syndicate, Captain. Put your cannons away.\n"
            "Everyone in the Drift blames me for draining the Veshari Tuning Matrix,\n"
            "yet nobody asks who put a gun to our furnaces. Got salvage or proof?"
        ),
        "SCAN_DRUUGE_CASTER": (
            "By the slag-pits -- that's our stolen Korrak Carrier Log! Fine, Captain,\n"
            "you caught me red-handed. The Static Cultists at Beta Orionis locked a\n"
            "Hijack Jammer onto our foundry network and blackmailed me into siphoning\n"
            "the Veshari Tuning Matrix! Now you have TWO choices: fly to Beta Orionis\n"
            "and smash their 3-drone Jammer to free us ALL (the Veshari, Mycelids, and\n"
            "Korrak will unite behind you!) -- OR buy my spare intact Tuning Matrix plus\n"
            "two Korrak Dredgers right now for 2,500 RU, and let the Mycelids fend for\n"
            "themselves. Your call, Captain!"
        ),
        "buy_rosy_sphere": (
            "Mercenary Deal: Buy the intact Veshari Tuning Matrix + 2 Dredgers (2,500 RU)."
        ),
        "TRADE_FOR_SPHERE": (
            "Smart pragmatism, Captain. Hand over 2,500 RU salvage credit and I'll\n"
            "transfer the intact Veshari Tuning Matrix straight to your hold along\n"
            "with two Korrak Dredgers. No Static Cult dogfight -- though Root-Speaker\n"
            "Moss of the Mycelids won't forgive you for skipping the Jammer."
        ),
        "SPHERE_IS": (
            "It's the complete Veshari Tuning Matrix -- no three-piece scavenger hunt\n"
            "required. Deliver it to Cantor Sola at Bell-Spire and they'll hand over\n"
            "the Harmonic Core on the spot."
        ),
        "BOUGHT_SPHERE": (
            "Pleasure doing mercenary business, Captain! The intact Veshari Tuning\n"
            "Matrix and two Korrak Dredgers are yours. Fly straight to Cantor Sola\n"
            "at Bell-Spire to claim your Harmonic Core!"
        ),
    },
    "UMGAH_OVERRIDES": {
        "UNKNOWN_ZOMBIE_HELLO_1": (
            "KZZZT-- WELCOME TO THE BETA ORIONIS HIJACK RELAY, MEAT-CAPTAIN!\n"
            "Factor Krag danced on our strings and siphoned the Veshari Tuning Matrix\n"
            "straight into our jammer! You want peace for the Drift? Break our three\n"
            "Relay Drones and take the Matrix from our smoking dish!"
        ),
        "UNKNOWN_ZOMBIE_HELLO_2": (
            "STATIC WORSHIPS THE SCAR OF THE SA-MATRA! Our Hijack Jammer keeps the\n"
            "Korrak blackmailed and the Veshari deaf. Fight us if you dare!"
        ),
        "DESTROY_INTERFERER_1": (
            "JAMMER INTERFERENCE DETECTED! LAUNCH ALL THREE RELAY DRONES -- DO NOT\n"
            "LET THE VANGUARD RECOVER THE VESHARI TUNING MATRIX!"
        ),
        "POST_ZOMBIE_HWLD_HELLO": (
            "KZZZ--! OUR HIJACK JAMMER JUST BLEW WIDE OPEN! The intact Veshari Tuning\n"
            "Matrix just ejected straight into your tractor beam, Captain! Factor Krag\n"
            "is free of our blackmail and pledges Korrak support -- now bring the\n"
            "Tuning Matrix to Cantor Sola at Bell-Spire to unite the Veshari AND Mycelids!"
        ),
    },
    "UTWIG_OVERRIDES": {
        "WOULD_BE_HAPPY_BUT": (
            "We grieve, Captain! Someone siphoned our sacred Veshari Tuning Matrix\n"
            "out of Bell-Spire, silencing the counter-chord that holds the Stillness\n"
            "at bay. Trace the Korrak Carrier Log from the Dead Relay and uncover who\n"
            "stole it -- bring back an intact Tuning Matrix and the Harmonic Core is yours!"
        ),
        "ULTRON_BROKE": (
            "Not shattered into three trinkets this time -- our entire Tuning Matrix\n"
            "was siphoned off in one clean heist! Confront Factor Krag with the Dead\n"
            "Relay Carrier Log to learn who forced his hand."
        ),
        "HAPPY_DAYS": (
            "THE TUNING MATRIX SINGS AGAIN!! Listen to Bell-Spire ring across the Drift!\n"
            "As promised, Captain, we are transferring the Precursor HARMONIC CORE\n"
            "from our vault at <% comm.getStarName(\"Zeta Hyades\", \"bomb\") %> directly\n"
            "into your Vanguard right now -- no wasted detours! Our Resonators rally\n"
            "to your banner, and the Stillness recoils from our song!"
        ),
    },
    "SYREEN_OVERRIDES": {
        "HELLO_BEFORE_AMBUSH_1": (
            "Archivist Vance of the Androsynth Echoes. You are looking at the survivors\n"
            "who fled into QuasiSpace before the Orz swallowed our Orion colonies.\n"
            "We saw the Scar of the Sa-Matra tear open from this side -- and we know\n"
            "how to build a SECOND Portal Spawner that can dive into Under-Space."
        ),
        "HELLO_BEFORE_AMBUSH_2": (
            "Bring me at least TWO Fatigue Black Boxes from the Frozen Ark, Dead Relay,\n"
            "or Penitent Wreck, PLUS an Orz Phase Membrane from Eta Ephemeris. Once\n"
            "you have both, I will open Faraday Chamber Zero and forge your Abyssal Siphon!"
        ),
        "whats_my_reward": (
            "We brought the Fatigue Black Boxes and Orz Phase Membrane! Open Faraday Chamber Zero!"
        ),
        "HERES_REWARD": (
            "Every waveform matches, Captain! Two Fatigue Black Boxes and a live Orz\n"
            "Phase Membrane... Step inside Faraday Chamber Zero immediately. I am\n"
            "dropping the viewport shutters so Below cannot observe our frequency."
        ),
        "MORE_COMFORTABLE": (
            "Lead containment sealed. Acoustic dampeners at maximum. Stand clear of\n"
            "the coils -- I am splicing the Orz Phase Membrane straight into your\n"
            "Vanguard's rift projector to forge PORTAL SPAWNER #2: THE ABYSSAL SIPHON!\n"
            "Done! The Abyssal Siphon is now live in your Devices menu, and two Echo\n"
            "interceptors have joined your wing!"
        ),
        "why_lights_off": "Why cut the lights inside Faraday Chamber Zero?",
        "LIGHTS_OFF_BECAUSE": (
            "Because the entities in Under-Space read optical telemetry as easily as\n"
            "hyperwave broadcasts! Inside two meters of dark lead, the Stillness\n"
            "cannot detect us forging a door straight into their sanctuary."
        ),
        "in_the_spirit": "Lock the phase coils -- test the Abyssal Siphon telemetry!",
        "OK_SPIRIT": (
            "Telemetry is green! Whenever you activate the Abyssal Siphon from your\n"
            "Devices menu in HyperSpace, it will rip open a crimson-violet wormhole\n"
            "into Under-Space -- completely separate from your silver QuasiSpace key!"
        ),
        "what_in_mind": "Show me what waits on the far side of Under-Space.",
        "SOMETHING_LIKE_THIS": (
            "Look at the holographic scan: seven crimson nodes suspended beneath\n"
            "reality. Three Abyssal Tethers -- Alpha, Beta, and Gamma -- anchor the\n"
            "True Threshold Heart at 500.0 : 615.0. Shatter all three Tethers first!"
        ),
        "what_happens_if_i_touch_this": "What happens when we fire the Abyssal Siphon in HyperSpace?",
        "THIS_HAPPENS": (
            "A blood-violet rift blooms dead ahead of your prow. Fly straight in to\n"
            "enter Under-Space! To leave, use the central Return Rift at 500.0 : 500.0\n"
            "or fire either Portal Spawner again for an emergency jump back to HyperSpace."
        ),
        "are_you_sure_this_is_ok": "Will the Vanguard's hull survive Under-Space pressure?",
        "YES_SURE": (
            "With the Orz Phase Membrane braided into the Abyssal Siphon, yes! Without\n"
            "it, Under-Space would fold our ship inside out in three seconds. Now we\n"
            "can hunt the Stillness on their own home ground."
        ),
        "boy_they_never_taught": "Star Control never charted a third spatial realm below QuasiSpace.",
        "THEN_LET_ME_TEACH": (
            "TrueSpace is the house, QuasiSpace is the attic, and Under-Space is the\n"
            "cellar whose floor cracked when the Sa-Matra exploded in 2155. Now go\n"
            "orbit two Rainbow Beacons to wake the Lattice Architects, and seal the Scar!"
        ),
        "not_much_more_to_say": "Portal Spawner #2 is hot. Open the blast doors -- we have a Scar to seal.",
    },
    "ORZ_OVERRIDES": {
        "INIT_HELLO": (
            "OH! *Happy campers* from the *bright above*! We are Orz -- and here in\n"
            "the Drift, our *fingers* do not hide! Four years ago, your *big boom*\n"
            "(the Sa-Matra!) cracked the glass between *Above* and *Below* -- Under-Space!"
        ),
        "GENERAL_INFO_ALLY_1": (
            "The *heavy metal Wardens* -- Iron Penitents -- parked a three-ship\n"
            "quarantine patrol over our *Under-Space Door* at Eta Ephemeris! Clear\n"
            "those Wardens and grab our *Orz Phase Membrane* so you can *swim Below*!"
        ),
        "GENERAL_INFO_ALLY_3": (
            "Inside *Under-Space*, watch for our *Smiling Gate* at 562.0 : 548.0!\n"
            "Do not touch the *Big Red Heart* at 500.0 : 615.0 until you break all\n"
            "three *Abyssal Tethers* -- Alpha, Beta, and Gamma!"
        ),
    },
    "CHMMR_OVERRIDES": {
        "WHY_YOU_HERE_1": (
            "We are the Lattice Architects. Our stasis shell responds ONLY to Twin\n"
            "Precursor Beacon Frequencies! Orbit any TWO Precursor Rainbow Beacon\n"
            "Worlds across the Pale Drift to sync the Twin Lattice -- no solar flare\n"
            "engine required -- and we shall awaken to fuse your Harmonic Core!"
        ),
        "ABOUT_BOMB": (
            "Bring us the Veshari Harmonic Core alone -- no Echo Translator or mind\n"
            "trinket is needed. We will weld the Fused Harmonic Core directly into\n"
            "the Vanguard's forward hull so it can survive Under-Space ignition!"
        ),
        "ABOUT_SAMATRA": (
            "Heed this warning, Captain: the dark tower orbiting Alpha Plumbline in\n"
            "HyperSpace is ONLY A SHADOW PROJECTION! Once you unmask it, activate\n"
            "Archivist Vance's Abyssal Siphon (Portal Spawner #2) to enter Under-Space,\n"
            "break the three Abyssal Tethers, and detonate the Core inside the True Heart!"
        ),
        "DEFEAT_LIKE_SO": (
            "Step one: Shatter Abyssal Tethers Alpha (576.0 : 442.0), Beta (424.0 : 448.0),\n"
            "and Gamma (500.0 : 390.0) inside Under-Space. Step two: Fly directly into\n"
            "The True Threshold Heart at 500.0 : 615.0 with your Fused Harmonic Core!"
        ),
    },
    "KOHRAH_OVERRIDES": {
        "HELLO_AND_DIE_1": (
            "WE ARE THE STILLNESS -- BORN FROM THE SCAR OF THE SA-MATRA!\n"
            "When your flagship shattered that Precursor engine in 2155, you tore\n"
            "open our cellar door! Now Under-Space drinks your noisy universe dry."
        ),
        "HELLO_AND_DIE_2": (
            "You dare enter UNDER-SPACE with a stolen Orz Phase Membrane?!\n"
            "Our THREE ABYSSAL TETHERS hold the True Threshold Heart sealed! You\n"
            "will never break Alpha, Beta, and Gamma before silence claims your hull!"
        ),
        "HELLO_AND_DIE_3": (
            "AN ABYSSAL TETHER GUARDIAN STANDS BEFORE YOU! Destroy our Void-Shards\n"
            "if you can -- every Tether you shatter tears the Scar closer to sealing!"
        ),
        "HELLO_SAMATRA": (
            "ALL THREE ABYSSAL TETHERS HAVE FALLEN! THE TRUE THRESHOLD HEART STANDS\n"
            "EXPOSED INSIDE UNDER-SPACE! FACE THE FINAL SILENCE, CAPTAIN OF VANGUARD!"
        ),
    },
}
