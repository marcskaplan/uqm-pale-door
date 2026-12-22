# -*- coding: utf-8 -*-
"""Pale Drift 8.0: Silent Hull, Loud Ghosts — Conflicting Witness Logs, Low-Echo Mirror Parley,
Orz 'Double Camper', Trader Krell's Amber Contraband, Secret Laleel Confession, and
3 Faction-Shaped Finale Epilogues.
"""

# =============================================================================
# 1. CONFLICTING WITNESS LOGS (ARC 2 DETECTIVE WORK) + STEALTH & DOUBLE CAMPER
# =============================================================================
WAVE8_LANDER_OVERLAYS = {
    "base/lander/energy/androsynth_ruins.txt": [
        (
            "---- WITNESS LOG A -- WARDEN FILE 44-NULL (2138) ----\n"
            "FATIGUE BLACK BOX 1 RECOVERED! Lead-lined Faraday drive from the\n"
            "Frozen Ark contradicts Caretaker Laleel's gentle lighthouse story:\n"
            "'ARILOU WARDEN ORDER 44-NULL (YEAR 2138). SIGNED: WARDEN LALEEL.\n"
            "THREE EXPLORER SKIFFS BREACHED THE AMBER CEILING. RESCUE ABORTED.\n"
            "WELD BULKHEADS SHUT AND LEAVE THE NIGHTLIGHT AT MAXIMUM OUTPUT.'\n\n"
            "Laleel didn't retire out of exhaustion -- she locked crews inside\n"
            "the Amber Graveyard to keep Below asleep! Cross-check with Boxes 2\n"
            "and 3, then bring your evidence to Archivist Vance at Echo Vault!"
        ),
        (
            "---- WITNESS LOG A2 -- VELA DRYDOCK INTERCEPT ----\n"
            "Encrypted Androsynth telemetry piggybacked on Warden 44-Null:\n"
            "'Why did the Arilou panic in 2155? Because Captain Reyes survived\n"
            "the Sa-Matra detonation out of phase. Vela built Vanguard Mk II as\n"
            "a tuning fork -- and Laleel waited by the cellar door with a net.'"
        ),
        (
            "---- ARCHIVIST VANCE -- DETECTIVE BOARD CALLOUT ----\n"
            "'Do NOT trust any single narrator out here, Captain. Pull at least\n"
            "TWO conflicting Fatigue Black Boxes (Frozen Ark, Dead Relay, or\n"
            "Penitent Wreck) plus an Orz Phase Membrane from Eta Ephemeris,\n"
            "and bring them to Echo Vault so we can cross-examine the whole lie.'"
        ),
    ],
    "base/lander/energy/burvixcaster.txt": [
        (
            "---- WITNESS LOG B -- ARILOU 2155 PANIC & SECTION 4 ----\n"
            "FATIGUE BLACK BOX 2 RECOVERED! Two clashing feeds share this tape:\n"
            "FEED 1 (ARILOU EMERGENCY DISPATCH, 2155): 'CRITICAL BREACH! HUMAN\n"
            "SUBJECT REYES REMAINED UN-ERASED AFTER SA-MATRA NOVA! QUASISPACE\n"
            "FLOOR CRACKING! INTERCEPT MK II BEFORE IT RINGS DOWNSTAIRS!'\n\n"
            "FEED 2 (KRAG AUDIT MEMO 99-B): 'THE STATIC CULT VIOLATED SECTION 4\n"
            "OF THE RIFT MAINTENANCE ACCORD! SHUTTING OFF THE SIPHON ABRUPTLY\n"
            "CRUSHES THE FRONTIER LIKE A TIN CAN!'\n"
            "[4.2 SECONDS DEAD SILENCE -- THEN A PING FROM BELOW MATCHES YOU.]"
        ),
    ],
    "base/lander/energy/urquanwreck.txt": [
        (
            "---- WITNESS LOG C -- PENITENT CROSS-EXAMINATION ----\n"
            "FATIGUE BLACK BOX 3 RECOVERED! This neutronium flight recorder\n"
            "contradicts BOTH Laleel's accusations and Vance's cynicism:\n"
            "'TIMESTAMP 2158: KORRAK BARGE SECRETLY VENTED 400 TONS OF COOLANT\n"
            "AT A LOSS TO KEEP THE LANTERN NIGHTLIGHT FROM CRACKING. FACTOR\n"
            "KRAG FILED IT AS SPOILED INVENTORY SO NO ONE WOULD CALL HIM KIND.\n"
            "SECOND ENTRY: STATIC CULT WHITE NOISE LITERALLY FORCED BACK SIX\n"
            "UNDER-SPACE TENDRILS FROM OUR HULL. THEIR LULLABY IS REAL.'\n\n"
            "Bring 2+ conflicting Black Boxes + Orz Membrane to Archivist Vance!"
        ),
        (
            "---- SALVAGE COMPLETE -- ANCHOR CORE & WITNESS LOG C ----\n"
            "Your lander extracts both the Penitent Cross-Examination Black Box\n"
            "and the intact Anchor Core. Nobody in the Drift is purely guilty\n"
            "or purely innocent -- and every faction's philosophy will matter."
        ),
    ],
    "base/lander/energy/urquanbase.txt": [
        (
            "---- SHADOW MIRAGE UNMASKED -- MIRROR VANGUARD MK II ----\n"
            "THE DARK SPIRE AT ALPHA PLUMBLINE JUST SHATTERED LIKE HEAT SHIMMER\n"
            "-- REVEALING A FUTURE ECHO OF YOUR OWN VANGUARD MK II TRAPPED IN A\n"
            "CAUSAL LOOP FROM TRYING TO FORCE THE PALE DOOR SHUT FROM INSIDE!\n\n"
            "STEALTH NOTE: ENTERING ALPHA PLUMBLINE WITH ECHO 3 OR LOWER (STRIP\n"
            "LOUD WEAPONS OR MOUNT STEALTH DAMPERS AT THE LANTERN) CALMS YOUR\n"
            "MIRROR SELF FOR PEACEFUL DIALOGUE AND +2,000 RU WITHOUT COMBAT!\n\n"
            "NOW ACTIVATE PORTAL SPAWNER 2 (ABYSSAL SIPHON) IN HYPERSPACE, BREAK\n"
            "TETHERS ALPHA-BETA-GAMMA, AND CHOOSE YOUR PHILOSOPHY AT THE HEART!"
        ),
        (
            "---- ORBITAL LOG -- STILL MIRROR RELAY ----\n"
            "The obsidian lattice around Alpha Plumbline hums softly in neutral\n"
            "phase. Your future echo no longer fights the Pale Door -- it waits\n"
            "to see whose philosophy you choose inside the True Threshold Heart."
        ),
    ],
    "base/lander/energy/taalodevice.txt": [
        (
            "---- ORZ PHASE MEMBRANE & THE 'DOUBLE CAMPER' ----\n"
            "The Iron Penitent Quarantine Patrol is cleared and the violet ORZ\n"
            "PHASE MEMBRANE rises from the Under-Space Door! The Orz are in\n"
            "hilarious cosmic panic over your 2155 signature -- calling your\n"
            "Mirror Vanguard Mk II a forbidden *DOUBLE CAMPER* who broke every\n"
            "safety rule of *BELOW*!\n\n"
            "DELIVER THIS MEMBRANE + 2 CONFLICTING BLACK BOXES TO ARCHIVIST\n"
            "VANCE AT ECHO VAULT TO FORGE PORTAL SPAWNER 2 (ABYSSAL SIPHON)!"
        ),
    ],
}


# =============================================================================
# 2. PALE DRIFT 8.0 DIALOGUE OVERLAYS (EXACT VERIFIED TAGS & LUA CALLS)
# =============================================================================
WAVE8_DIALOGUE_OVERLAYS = {
    # -------------------------------------------------------------------------
    # ALPHA PLUMBLINE LOW-ECHO STEALTH PARLEY (MIRROR VANGUARD MK II)
    # Triggered when Echo <= 3 (Stealth Hull) approaching Alpha Plumbline!
    # -------------------------------------------------------------------------
    "URQUAN_OVERRIDES": {
        "INIT_FLEE_HUMAN": (
            "[STATIC CLEARS -- YOUR OWN BRIDGE CONSOLE ANSWERS ON CHANNEL ZERO]\n"
            "...Wait. Hold weapons. Your Echo gauge is below three. You actually\n"
            "stripped the loud cannons off Vanguard Mk II before coming here?!\n"
            "Look at your hull monitor, Captain Reyes. I'm not a Stillness warden.\n"
            "I'm YOU -- six months downstream, trapped in the Alpha Plumbline loop.\n"
            "Every time I showed up guns blazing at Echo ten, my own tuning fork\n"
            "triggered a reflex firefight. Thank god one version of us finally\n"
            "learned how to walk into a dark room quietly."
        ),
        "why_flee": "[STEALTH PARLEY] You're my future Vanguard Mk II?! How did you get trapped in this mirror loop?",
        "FLEE_BECAUSE": (
            "By acting like an Orion-Arm action hero! I bolted Hellfire Plasma and\n"
            "Antimatter Bombs onto every bay, rang at Echo ten across the Drift,\n"
            "and tried to slam the Pale Door shut from the inside by brute force.\n"
            "The rift bounced my own 2155 resonance right back at me and pinned\n"
            "our hull in amber phase above Alpha Plumbline. Because you came in\n"
            "silent -- Echo three or lower -- the loop can finally let go."
        ),
        "what_happens_now": "How do I break the loop permanently when I dive into Under-Space?",
        "HAPPENS_NOW": (
            "Keep your stealth baffles handy for the dive, Captain -- hunters\n"
            "Below go half-blind when your Echo stays at three or under! Shatter\n"
            "Abyssal Tethers Alpha, Beta, and Gamma, then fly to the True Heart\n"
            "at 500.0 : 615.0. Don't just detonate the Harmonic Core -- you'll\n"
            "choose HOW to turn off the tuning fork: Laleel's airtight Seal,\n"
            "Krag's messy Bleed-Off trade bridge, or the Static Cult's Lullaby."
        ),
        "what_about_you": "What happens to you -- my mirror hull -- once I leave Alpha Plumbline?",
        "ABOUT_US": (
            "I transfer 2,000 RU of salvaged loop telemetry to your ledger, drop\n"
            "the Shadow Spire's jamming shroud, and fade back into clean starlight.\n"
            "Oh -- and if Trader Krell tries to sell you a scorched 2155 Vindicator\n"
            "signet ring he fished out of the Amber Graveyard, BUY IT and show it\n"
            "to Caretaker Laleel. You deserve to hear her drop the plumbing jokes."
        ),
        "bye_wars_over": "Standing down weapons, Mirror Reyes. I'll turn off the tuning fork the right way.",
        "GOODBYE_WARS_OVER": (
            "Good flying, quiet me. Transmitting +2,000 RU and dropping the Spire\n"
            "projection now -- zero shots fired. Give Laleel, Krag, and the Cult\n"
            "my regards before you flip the switch downstairs!"
        ),
    },

    # -------------------------------------------------------------------------
    # ORZ & THE "DOUBLE CAMPER" (Hilarious Cosmic Dread at Eta Ephemeris)
    # -------------------------------------------------------------------------
    "ORZ_OVERRIDES": {
        "INIT_HELLO": (
            "OH!! NO NO NO -- *SQUEAK!* DO NOT POKE THE *GLASS* SO LOUDLY!\n"
            "Wait... sniff-sniff... why are there TWO of your *funny 2155 smell*\n"
            "wearing the SAME *silver camper*?! One loud *camper* here, and one\n"
            "*folded camper* stuck sideways at Alpha Plumbline! You are a forbidden\n"
            "*DOUBLE CAMPER*!! That violates TWELVE fire codes of *BELOW*!!"
        ),
        "FRIENDLY_ALLIED_TAALO_HELLO_1": (
            "EEEEP! The *DOUBLE CAMPER* returns to our *Under-Space Door*! Please\n"
            "do not *unfold* inside our *living room*, Captain Reyes -- if both\n"
            "of your *Vanguard campers* touch, *below* turns inside-out like a wet\n"
            "sock and spoils the *happy party*!"
        ),
        "FRIENDLY_EXPLANATION": (
            "Let Orz explain with *small nervous fingers*! Normal *campers* only\n"
            "exist ONCE in *above space*! When you blew up the *big spiky toy*\n"
            "in 2155, your brain stayed *sideways*, and now a *FOLDED CAMPER* copy\n"
            "of your own ship is rattling Alpha Plumbline! Even the *sleepy teeth*\n"
            "in the *amber museum* think a *double camper* is VERY RUDE!"
        ),
        "SURE_LAND": (
            "YES YES, take our *Orz Phase Membrane* from Eta Ephemeris and GO!\n"
            "Fold it into Archivist Vance's *Siphon*, dive into *Under-Space*,\n"
            "and please *un-double* your loud *folded camper* before the *Quiet\n"
            "Neighbor* files a noise complaint with *below*! Tip: if you strap\n"
            "quiet *Stealth Dampers* to your hull, the *below hunters* can barely\n"
            "smell a *double camper* at all!"
        ),
        "GENERAL_INFO_ALLY_1": (
            "Clear those *clanking Iron Penitents* off our *Under-Space Door* at\n"
            "Eta Ephemeris to grab our *Orz Phase Membrane*! Just don't let your\n"
            "*double camper* bounce through *QuasiSpace* too much -- every jump\n"
            "dims another frontier star into *[STATIC]* where your old 2155\n"
            "*broken camper* still whispers on the radio!"
        ),
        "GENERAL_INFO_ALLY_2": (
            "Our *Phase Membrane* waits by the *Under-Space Door* near\n"
            "<% comm.getPoint(\"372.1, 261.9\", \"taalo protector\") %> -- and\n"
            "listen, *folded camper*: Trader Krell has been fishing shiny trash\n"
            "right out of the *amber museum*! Even the *Orz* don't steal from\n"
            "a *double camper's* old 2155 wreck!"
        ),
        "GENERAL_INFO_ALLY_3": (
            "Inside *Under-Space*, sail quietly if your *Echo* is three or less\n"
            "-- the *below sharks* drift right past a *quiet camper*! Shatter\n"
            "Abyssal Tethers Alpha, Beta, and Gamma, then reach the *True Heart*\n"
            "at 500.0 : 615.0 to choose which *song* ends the *double camper*!"
        ),
        "GENERAL_INFO_ALLY_4": (
            "Hee-hee! If you strip off the *boomy guns* and visit your own\n"
            "*folded camper* at Alpha Plumbline with a *quiet hull*, it won't\n"
            "even shoot you! Two *campers* having polite tea -- very illegal\n"
            "in *below*, VERY funny to watch!"
        ),
    },

    # -------------------------------------------------------------------------
    # TRADER KRELL'S AMBER GRAVEYARD CONTRABAND SIDE-ARC
    # -------------------------------------------------------------------------
    "MELNORME_OVERRIDES": {
        "sell_precursor_find": "[CONTRABAND] Wait, Krell -- rumors say you're fencing salvage pulled from the Amber Graveyard.",
        "SOLD_PRECURSOR_FIND": (
            "Lower your sub-space gain, Captain Reyes! A reputable Melnorme\n"
            "Bridge-Trader does not 'fence contraband' -- I curate orphaned assets\n"
            "recovered along the QuasiSpace sediment line! ...Oh, very well.\n"
            "Since you caught me, take THIS piece gratis -- plus 1,000 RU as a\n"
            "professional discretion rebate -- because frankly it creeps out my\n"
            "entire engineering deck.\n\n"
            "My grapple drones pulled this scorched Sol Fleet Command Signet out\n"
            "of the Amber Graveyard last month. Read the serial laser-etched into\n"
            "the inner band: 'VINDICATOR -- BRIDGE COMMAND -- 2155.' That's YOUR\n"
            "destroyed original flagship, Captain. And look at the Arilou salvage\n"
            "seal stamped right beside it: 'WARDEN 04 -- LALEEL -- CLASSIFIED.'\n"
            "Dock at The Lantern and ask Caretaker Laleel why her stamp is on\n"
            "your dead ship's ring!"
        ),
    },

    # -------------------------------------------------------------------------
    # CARETAKER LALEEL: SECRET 2155 RELIC CONFRONTATION + 33-MODULE BRIEFING
    # -------------------------------------------------------------------------
    "STARBASE_OVERRIDES": {
        "aliens_on_earth": "[SHOW 2155 VINDICATOR SIGNET] Krell fished my old 2155 bridge ring out of the Amber Graveyard -- stamped 'WARDEN 04: LALEEL'. Talk.",
        "ABOUT_ALIENS_ON_EARTH": (
            "...Set the ring on the table, Captain Reyes. Let me turn the kettle\n"
            "off. No plumbing jokes this time. No 'drafts' or 'muddy shoes.'\n\n"
            "Yes. In 2156 -- a year after you shattered the Sa-Matra -- pieces of\n"
            "your original Vindicator fell straight through the cracked floor of\n"
            "QuasiSpace and froze in the Amber Graveyard. I was Warden Four back\n"
            "then. I went down in an unshielded skiff, pulled your bridge signet\n"
            "off the amber shelf, and stamped Order 44-Null over the whole incident\n"
            "so Earth would never see how badly the ceiling had split.\n\n"
            "When the Pale Door snapped onto your Vanguard Mk II in 2159, I knew\n"
            "it was my fault for leaving that cellar door half-latched. I kept\n"
            "The Lantern's nightlight burning out of guilt, and I pushed you out\n"
            "into the dark because I was too scared to go back downstairs myself.\n"
            "Here -- take 3,000 RU from my locked Warden vault, and take the full\n"
            "truth with you to the True Heart. Whether you choose my Seal, Krag's\n"
            "Bleed-Off, or the Cult's Lullaby... I won't lie to you again."
        ),
        "ABOUT_MODULES": (
            "Good news from drydock, Captain: we tripled your refit catalog to\n"
            "THIRTY-THREE hull modules! Alongside Hellfire Plasma and Antimatter\n"
            "Bombs, you can cycle right through Phase Needles, Echo Beams, Ion\n"
            "Disruptors, Graviton Flak, Void Torpedoes, Chmmr Prism Lances,\n"
            "Abyssal Maws, Phase Cloaks, EMP Novas, Drone Bays, and Cryo-Pods!\n"
            "Even better -- bolt on Acoustic Baffles, Faraday Shrouds, or Null-\n"
            "Echo Skin to DROP your Sa-Matra Echo to 3 or lower. A silent hull\n"
            "slips past Under-Space hunters and calms Alpha Plumbline peacefully!"
        ),
        "RETURN_HELLO": (
            "The Lantern docks are green, Captain. Check OUTFIT VANGUARD to browse\n"
            "all 33 Pale Drift hull modules -- go loud with exotic heavy weapons,\n"
            "or strip down and mount Stealth Dampers (Echo 3 or lower) to slip\n"
            "past Under-Space hunters and parley calmly at Alpha Plumbline. And\n"
            "if a frontier star dims to [STATIC], try visiting it -- your 2155\n"
            "Vindicator still leaves ghosts on those dead frequencies."
        ),
    },

    # -------------------------------------------------------------------------
    # ARCHIVIST VANCE: DETECTIVE SYNTHESIS OF THE 3 CONFLICTING BLACK BOXES
    # -------------------------------------------------------------------------
    "SYREEN_OVERRIDES": {
        "HELLO_BEFORE_AMBUSH_1": (
            "Archivist Vance of the Androsynth Echoes -- step inside the Faraday\n"
            "cone, Captain Reyes. Stop treating those Fatigue Black Boxes like\n"
            "ordinary salvage and read them like a detective! Every single faction\n"
            "in the Pale Drift is hiding half the story."
        ),
        "HELLO_BEFORE_AMBUSH_2": (
            "Frozen Ark's Box #1 exposes Laleel's 2138 Warden cover-up. Dead\n"
            "Relay's Box #2 catches the Arilou panicking over your 2155 Un-Erased\n"
            "echo right beside Krag's Section 4 audit. And Penitent Wreck's Box #3\n"
            "proves Krag secretly cooled The Lantern at a loss while Static Cult\n"
            "noise held Under-Space back! Bring me 2+ Boxes + the Orz Membrane!"
        ),
        "whats_my_reward": "[SYNTHESIZE EVIDENCE] We cross-checked the conflicting Black Boxes and brought the Orz Phase Membrane -- open Faraday Chamber Zero!",
        "HERES_REWARD": (
            "Brilliant detective work, Captain Reyes! Lay those conflicting tapes\n"
            "side by side and the whole conspiracy snaps into focus: Laleel welded\n"
            "the amber floor shut out of guilt, the Arilou panicked when your 2155\n"
            "signature stayed Un-Erased, Krag's stingy spreadsheets were actually\n"
            "subsidizing The Lantern's coolant, and the Static Cult's absurd poetry\n"
            "was the only lullaby keeping Under-Space asleep!\n\n"
            "Step into Faraday Chamber Zero -- we're braiding that Orz Phase\n"
            "Membrane into Portal Spawner #2: THE ABYSSAL SIPHON!"
        ),
        "THEN_LET_ME_TEACH": (
            "One tactical tip before you activate the Abyssal Siphon, Captain:\n"
            "look closely at your Echo rating in OUTFIT VANGUARD. If you strip\n"
            "loud cannons or install Stealth Dampers to hit Echo 3 or lower,\n"
            "Under-Space hunters lose lock past 150 units -- AND your own Mirror\n"
            "Vanguard at Alpha Plumbline will actually talk instead of shooting!\n"
            "And don't ignore dimmed [STATIC] stars on your chart -- there's real\n"
            "2155 salvage hidden under that white noise."
        ),
    },

    # -------------------------------------------------------------------------
    # TRUE THRESHOLD HEART: 3-WAY FACTION PHILOSOPHY CHOICE!
    # -------------------------------------------------------------------------
    "TALKINGPET_OVERRIDES": {
        "HUMAN_PEP_TALK": (
            "[THE TRUE THRESHOLD HEART LOOMS AHEAD -- ALL THREE TETHERS SHATTERED!]\n"
            "Your Vanguard Mk II's hull stops vibrating at 2155 pitch for a single\n"
            "heart-stopping second as the Fused Harmonic Core locks onto the Heart.\n"
            "Inside your helm, the Echo Translator opens a crystal-clear harmonic\n"
            "manifold: 'THREE FACTIONS TAUGHT YOU HOW THIS CELLAR WORKS, UN-ERASED\n"
            "CAPTAIN. BEFORE WE ENGAGE THE HEART AND TURN OFF THE TUNING FORK,\n"
            "CHOOSE WHOSE PHILOSOPHY WE WRITE INTO THE SIPHON!'"
        ),
        "compel_urquan": "[LALEEL'S SEAL] Lock the Pale Door permanently -- seal Under-Space airtight so the Drift stays safe forever, even if we stay trapped here.",
        "HERE_WE_GO": (
            "CARETAKER LALEEL'S SEAL LOCKED INTO THE HARMONIC CORE!\n"
            "'A warden's mercy, Captain Reyes -- safe, quiet, and final. When the\n"
            "Heart breaks, the Pale Door slams shut forever and The Lantern can\n"
            "finally dim its nightlight. You will not see Sol again, but nothing\n"
            "from Below will ever climb the stairs. NOW STRIKE THE TRUE HEART!'"
        ),
        "compel_that_ship": "[KRAG'S BLEED-OFF] Vent the Siphon under Section 4 pressure math -- messy, loud, and tariff-ridden, but it stabilizes a permanent trade bridge home to Sol!",
        "SAVING_MY_POWER": (
            "FACTOR KRAG'S CONTROLLED BLEED-OFF LOCKED INTO THE HARMONIC CORE!\n"
            "'Ha! Leave it to a Korrak accountant to turn a cosmic rift into a\n"
            "toll highway! The pressure valves will hiss, the paperwork will be\n"
            "interminable, and Krag will charge customs on every asteroid -- but\n"
            "the Pale Door stays open as a working bridge home to Earth!\n"
            "NOW STRIKE THE TRUE HEART AND OPEN THE LANE!'"
        ),
        "im_scared": "[STATIC CULT'S LULLABY] Tune the Heart to the Cult's white-noise chord -- sever your 2155 echo and broker a quiet, dreaming truce with Below!",
        "STUPID_FOP": (
            "THE STATIC CULT'S LULLABY LOCKED INTO THE HARMONIC CORE!\n"
            "'Zero triumphalism, zero explosions -- pure gentle snow across all\n"
            "three realms. Your 2155 echo dissolves into harmless counter-phase,\n"
            "the Amber Graveyard exhales in peace, and Below goes back to sleep\n"
            "beside a whisper-quiet Pale Door. NOW STRIKE THE TRUE HEART!'"
        ),
    },
}


# =============================================================================
# 3. THREE FACTION-SHAPED FINALE EPILOGUES (epilogues.ani frames 0..5)
# =============================================================================
FACTION_EPILOGUES = [
    {
        "slug": "ending_laleel",
        "title": "Epilogue I — Laleel's Seal (Safe, Trapped)",
        "wave": "Pale Drift 8.0 · Ending A",
        "image": "/img/ending-laleel.jpg",
        "music": "addons/pale-door/base/music/space-sanctuary.ogg",
        "panels": [
            {
                "frame": 3,  # epilogue-003.png (Turning off the Tuning Fork)
                "tfc": "FCA030",
                "heading": "EPILOGUE I: LALEEL'S SEAL",
                "beats": [
                    ("Inside the True Threshold Heart,\nyou chose Caretaker Laleel's path:\nclose the cellar door for good.", 3800),
                    ("The Fused Harmonic Core collapsed\nyour 2155 tuning-fork pitch into\nan unbreakable amber-gold lock.", 3800),
                ],
            },
            {
                "frame": 0,  # epilogue-000.png (Laleel's Seal bespoke painting!)
                "tfc": "D89838",
                "beats": [
                    ("The Pale Door sealed shut behind\nyou -- cutting off the road back\nto Sol, forty thousand LY away.", 4000),
                    ("For the first time in two hundred\nyears, Caretaker Laleel clicked\nThe Lantern's nightlight off.", 4000),
                    ("'No more drafts, Captain Reyes.'\nAcross the Drift, every [STATIC]\nstar flared back to warm gold.", 4000),
                ],
            },
            {
                "frame": 4,  # epilogue-004.png (Coalition Fleet)
                "tfc": "60B8C8",
                "beats": [
                    ("You never saw Earth again -- yet\nVeshari bells, Mycelid roots, and\nVance's Echoes grew a new home.", 4000),
                    ("A safe, quiet sanctuary sealed\nforever from Below... with two\nchipped tea mugs on the bridge.", 4200),
                ],
            },
        ],
    },
    {
        "slug": "ending_krag",
        "title": "Epilogue II — Krag's Controlled Bleed-Off (Open Trade Route Home)",
        "wave": "Pale Drift 8.0 · Ending B",
        "image": "/img/ending-krag.jpg",
        "music": "addons/pale-door/base/cutscene/ending/victoryf.ogg",
        "panels": [
            {
                "frame": 3,  # epilogue-003.png (Tuning Fork rewriting the Siphon)
                "tfc": "E87828",
                "heading": "EPILOGUE II: KRAG'S BLEED-OFF",
                "beats": [
                    ("Inside the True Threshold Heart,\nyou trusted Factor Krag's frantic\nSection 4 pressure spreadsheets.", 3800),
                    ("Instead of slamming the rift shut,\nyou rewrote the Abyssal Siphon as\na permanent vented highway.", 3800),
                ],
            },
            {
                "frame": 1,  # epilogue-001.png (Krag's Bleed-Off bespoke painting!)
                "tfc": "E06820",
                "beats": [
                    ("It was loud. It was messy. Three\npressure valves blew sparks across\nQuasiSpace -- AND IT HELD.", 4000),
                    ("Within a month, Korrak barges,\nEarth freighters, and Veshari\nbells queued at Toll Gate One.", 4000),
                    ("Krag sent you a barrel of foundry\ncider, a Section 4 Compliance\nWaiver, and an invoice for fuel.", 4000),
                ],
            },
            {
                "frame": 4,  # epilogue-004.png (Coalition Crossing Home)
                "tfc": "50A8E8",
                "beats": [
                    ("Your 2155 echo vanished, the\nAmber Graveyard stabilized, and\nVanguard Mk II flew home to Sol!", 4000),
                    ("Not a spotless miracle -- just a\nworking, tariff-laden bridge kept\nrunning by stubborn engineers.", 4200),
                ],
            },
        ],
    },
    {
        "slug": "ending_static",
        "title": "Epilogue III — The Static Cult's Lullaby (Quiet Truce Below)",
        "wave": "Pale Drift 8.0 · Ending C",
        "image": "/img/ending-static.jpg",
        "music": "addons/pale-door/base/music/space-abyss.ogg",
        "panels": [
            {
                "frame": 5,  # epilogue-005.png (Amber Graveyard at Rest)
                "tfc": "7860C8",
                "heading": "EPILOGUE III: THE LULLABY TRUCE",
                "beats": [
                    ("Inside the True Threshold Heart,\nyou chose neither blast nor wall\n-- you chose the Cult's lullaby.", 3800),
                    ("Your Fused Harmonic Core braided\nsoft white noise through all three\nrealms, erasing your 2155 pitch.", 3800),
                ],
            },
            {
                "frame": 2,  # epilogue-002.png (Static Cult's Lullaby bespoke painting!)
                "tfc": "70A8E8",
                "beats": [
                    ("Down in the Amber Graveyard, the\nancient Arilou skiffs and sleepers\nof Below exhaled into calm rest.", 4000),
                    ("The Pale Door neither slammed nor\nroared -- it stayed gently ajar,\nopen only to whisper-quiet hulls.", 4000),
                    ("The Static Cult filed a 30-page\nblank commendation and butchered\na sonnet in Captain Reyes's honor.", 4000),
                ],
            },
            {
                "frame": 4,  # epilogue-004.png (Coalition Quiet Voyage)
                "tfc": "80B0C0",
                "beats": [
                    ("Even the Orz stopped complaining\nabout forbidden *double campers*,\nand all twelve [STATIC] stars woke.", 4000),
                    ("When Vanguard Mk II drifted back\ntoward Sol on silent baffles, the\nquiet below finally felt like peace.", 4200),
                ],
            },
        ],
    },
]
