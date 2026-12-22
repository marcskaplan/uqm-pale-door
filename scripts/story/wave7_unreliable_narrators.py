# -*- coding: utf-8 -*-
"""Pale Drift 7.0: The Un-Erased Captain — Unreliable Narrators, Alien Psychology & Moral Clock.

Layered cleanly atop Wave 5 across planetary discovery logs and core/supporting cast dialogues:
  1. Personalized Hook ("The Un-Erased Captain" & Vanguard Mk II Tuning Fork):
     - In 2155, shattering the Sa-Matra imprinted an impossible neural echo on Captain Reyes —
       making you the only living mind permanently out of phase with normal space.
     - Earth & Chmmr built Vanguard Mk II in Vela not as a monument, but as a TUNING FORK
       stabilized biologically by your brain.
     - In 2159, the Pale Door snapped onto you like a magnet; the Arilou Waystation dragged
       into your wake wasn't unlucky — it was trying to intercept you first.
  2. Deepened Core Cast (Alien Psychology, Dry SC2 Humor & Unreliable Twists):
     - Caretaker Laleel: treats space like an old house with bad plumbing ("drafts",
       "houseguests who don't take their shoes off"). Twist: retired warden keeping The Lantern
       lit as a NIGHTLIGHT so Under-Space won't look up — quietly using you as an exterminator.
     - Factor Krag: middle-management compliance fury ("Section 4 of the Rift Maintenance Accord",
       Q3 shipping variance, voided underwriting). Twist: he's the ONLY guy keeping the lights on,
       hoarding fuel/minerals for a controlled pressure bleed-off so the frontier doesn't crush
       like a tin can, deeply resentful of a "fancy Orion-Arm hero" wrecking his spreadsheets.
     - The Static Cult: believes MEANING IS A PARASITE; Earth, Arilou & Chmmr are recklessly
       "noisy" civilizations whose chatter lures predators from Below. Their sacraments:
       deliberately mistranslating famous poems and filing blank paperwork to starve signal.
       Twist: their Static is a LULLABY that worked for a century — until YOUR loud Vanguard Mk II
       and 2155 Sa-Matra echo broke the quiet! (Includes playable Decode-the-Jammer branch!)
     - Arilou / Vance / Sola / Moss / Orz / Lattice Architects / Stillness / Clench / Krell:
       cohesive threads tying together the Amber Graveyard of failed Arilou rescues, the Mirror
       Vanguard Mk II causal loop at Alpha Plumbline, Drifting Silence, and double-edged Echo upgrades.
"""

WAVE7_LANDER_OVERLAYS = {
    "base/lander/energy/burvixcaster.txt": [
        (
            "---- DEAD RELAY CARRIER LOG -- SECTION 4 AUDIT MEMO ----\n"
            "You braced for a sinister syndicate confession. Instead, the black box\n"
            "spits out Factor Krag's furious, passive-aggressive compliance logs:\n"
            "'MEMO 99-B: THE STATIC CULT HAS VIOLATED SECTION 4 OF THE RIFT\n"
            "MAINTENANCE ACCORD! IF THOSE POEM-MANGLING LUNATICS SHUT OFF THE\n"
            "SIPHON ABRUPTLY, PRESSURE DIFFERENTIAL CRUSHES THE FRONTIER LIKE A\n"
            "TIN CAN AND VOIDS MY FOUNDRY UNDERWRITING! I AM HOARDING FUEL FOR A\n"
            "CONTROLLED BLEED-OFF -- DO NOT SEND SOME FANCY ORION-ARM HERO TO...'\n\n"
            "[SIGNAL CUTOUT -- 4.2 SECONDS OF DEAD SILENCE]\n"
            "At timestamp 04:19, an unknown ping answers from BELOW -- matching\n"
            "your 2155 Sa-Matra neural pitch. Confront Krag at Korrak Furnace or\n"
            "decode the Static Cult Jammer at Beta Orionis! (Fatigue Box logged.)"
        ),
    ],
    "base/lander/energy/urquanbase.txt": [
        (
            "---- TACTICAL SCAN -- THE SHADOW MIRAGE UNMASKED ----\n"
            "ALERT, CAPTAIN! THE DARK SPIRE ABOVE ALPHA PLUMBLINE JUST SHATTERED\n"
            "LIKE HEAT SHIMMER -- AND IT IS NOT A STILLNESS MONSTER!\n"
            "THE PROJECTION MIRRORS VANGUARD MK II PLATE FOR SCORCHED PLATE,\n"
            "RIGHT DOWN TO YOUR OWN HULL SERIAL AND 2155 NEURAL RESONANCE!\n\n"
            "CHRONO-TELEMETRY CONFIRMS THIS IS A FUTURE ECHO OF YOUR OWN SHIP,\n"
            "TRAPPED IN A CAUSAL LOOP BECAUSE AN EARLIER CAPTAIN REYES TRIED TO\n"
            "FORCE THE PALE DOOR SHUT FROM THE INSIDE.\n\n"
            "FORCE WON'T BREAK THIS LOOP. RETURN TO HYPERSPACE, FIRE THE ABYSSAL\n"
            "SIPHON (PORTAL SPAWNER 2), SHATTER TETHERS ALPHA/BETA/GAMMA, AND\n"
            "REACH THE HEART AT 500.0 : 615.0 TO TURN OFF THE TUNING FORK!"
        ),
        (
            "---- ORBITAL LOG -- SILENT MIRROR RELAY ----\n"
            "The obsidian lattice around Alpha Plumbline stands cold and cracked.\n"
            "Its residual carrier wave still whispers one half-second of your own\n"
            "bridge telemetry from a future that no longer has to happen."
        ),
    ],
    "base/lander/energy/androsynth_ruins.txt": [
        (
            "---- FATIGUE BLACK BOX 1 -- THE UN-ERASED SIGNATURE ----\n"
            "Lead-lined Androsynth bunker console humming at low standby power.\n"
            "Its shielded harmonic sweep logs the 2155 Sa-Matra detonation --\n"
            "and flags one impossible survivor whose neural frequency stayed\n"
            "permanently out of phase with normal space: YOU.\n\n"
            "'Vela drydock did not build Vanguard Mk II as a trophy,' the log\n"
            "reads. 'They built a tuning fork. Bring 2+ Fatigue Black Boxes and\n"
            "an Orz Phase Membrane to Archivist Vance at Echo Vault!'"
        ),
        (
            "---- FATIGUE BLACK BOX 2 -- THE AMBER GRAVEYARD ----\n"
            "Archivist Vance's encrypted field diary from Faraday Survey Four:\n"
            "'The Arilou lied to Earth. Under-Space isn't an empty red cellar --\n"
            "it's a graveyard of failed rescues. We photographed pre-2155 human\n"
            "probes and ancient Arilou skiffs frozen in amber gravity below\n"
            "QuasiSpace. Every portal jump weakens the floor keeping them down.'"
        ),
        (
            "---- ARCHIVIST VANCE -- ECHO VAULT COORDINATES ----\n"
            "'If the Un-Erased Captain crossed the Pale Door after 2155, bring\n"
            "your tuning fork quietly to Echo Vault in Echohold. Bring two\n"
            "Fatigue Black Boxes and an Orz Phase Membrane from Eta Ephemeris,\n"
            "and keep your loud weapons powered down until the lead doors lock.'"
        ),
    ],
    "base/lander/energy/urquanwreck.txt": [
        (
            "---- FATIGUE BLACK BOX 3 -- PENITENT AMBER LOG ----\n"
            "The sundered hull of an Iron Penitent dreadnought that dove too\n"
            "close to an Under-Space seam. Its neutronium flight recorder reads:\n"
            "'WE SAW ANCIENT ARILOU SKIFFS TRAPPED IN AMBER GRAVITY BELOW.\n"
            "THE SPIRE AT ALPHA PLUMBLINE IS A TEMPORAL MIRROR OF THE HUMAN\n"
            "TUNING FORK. THREE ABYSSAL TETHERS PIN THE TRUE HEART OPEN.\n"
            "ONLY AN ABYSSAL SIPHON BRAIDED WITH ORZ MEMBRANE REACHES BELOW.'\n\n"
            "FATIGUE BLACK BOX 3 LOGGED FOR ARCHIVIST VANCE AT ECHO VAULT!"
        ),
        (
            "---- SALVAGE COMPLETE -- ANCHOR CORE SECURED ----\n"
            "Your lander extracts both the Penitent Amber Log and the intact\n"
            "Anchor Core from the wreck's lead-baffled engineering bay."
        ),
    ],
    "base/lander/energy/taalodevice.txt": [
        (
            "---- ARC 2 KEY -- ORZ PHASE MEMBRANE RECOVERED ----\n"
            "With the Iron Penitent Quarantine Patrol silenced over Eta\n"
            "Ephemeris, the sealed Under-Space Door parts and yields a violet\n"
            "ORZ PHASE MEMBRANE! The Orz Unmasked hail your Vanguard in glee\n"
            "and whisper about the *amber museum* waiting downstairs.\n\n"
            "DELIVER THIS MEMBRANE PLUS 2 FATIGUE BLACK BOXES TO ARCHIVIST\n"
            "VANCE AT ECHO VAULT TO FORGE PORTAL SPAWNER 2 -- ABYSSAL SIPHON!"
        ),
    ],
    "base/lander/energy/sundevice.txt": [
        (
            "---- PORTAL SPAWNER 2 -- THE ABYSSAL SIPHON ----\n"
            "A dual-phase Precursor rift projector braided with an Orz Phase\n"
            "Membrane. Activated from your Devices menu in HyperSpace, it parts\n"
            "the amber floor into UNDER-SPACE (BELOW). Warning: every rift jump\n"
            "advances Drifting Silence along the frontier stars!"
        ),
    ],
    "base/lander/energy/chmmrbase.txt": [
        (
            "---- ARC 3 -- TWIN PRECURSOR BEACON LATTICE ----\n"
            "Crystalline orbital cradle around the dormant Lattice Architects.\n"
            "Decoded telemetry confirms the Chmmr in Vela designed Vanguard Mk II\n"
            "as a harmonic tuning fork for your 2155 neural pitch. Orbit any TWO\n"
            "Precursor Rainbow Beacon Worlds to sync the Twin Lattice -- no solar\n"
            "flare engine needed -- and wake the Architects to fuse the Core!"
        ),
    ],
}


WAVE7_DIALOGUE_OVERLAYS = {
    # =========================================================================
    # CARETAKER LALEEL (Opening & Starbase Hub)
    # Surface: Exhausted lighthouse keeper.
    # Psychology: Space is a house with bad plumbing ("drafts", "shoes off").
    # Twist: Retired warden keeping a NIGHTLIGHT lit so Below won't look up —
    #        quietly hiring the Un-Erased Captain as an exterminator.
    # =========================================================================
    "COMMANDER_OVERRIDES": {
        "ARE_YOU_SUPPLY_SHIP": (
            "Easy, Captain -- wipe your boots on the airlock mat and hold fire!\n"
            "Caretaker Laleel here, minding The Lantern. You just rattled every pipe\n"
            "in the sector tearing through that draft from forty thousand light-years\n"
            "away. Spatial shear peeled your Orion-Arm weapons clean off the ribs."
        ),
        "HAPPENED_TO_EARTH": (
            "Don't play modest with an old housekeeper, Captain. When you shattered\n"
            "the Sa-Matra back in 2155, a sliver of that blast stayed stuck behind\n"
            "your ears -- permanently out of phase with normal space. Earth and the\n"
            "Chmmr didn't build Vanguard Mk II as a monument in Vela; they built a\n"
            "tuning fork, and your skull is the biological key stabilizing its drive."
        ),
        "URQUAN_LEFT": (
            "In 2159, the Pale Door didn't grab you by bad luck -- it snapped onto\n"
            "your 2155 pitch like a magnet the second you lit the drive. Our Arilou\n"
            "Waystation wasn't caught by accident either; we tried to intercept you\n"
            "before you crossed the cellar threshold, and got dragged right in with\n"
            "you. Now we've got drafts in the ceiling and houseguests who refuse to\n"
            "take their shoes off."
        ),
        "STARBASE_WILL_BE_READY": (
            "Come dock at The Lantern, have a mug of warm tea, and let me patch the\n"
            "plumbing on your Mk II hull. You can sell mined ore here, refine fuel\n"
            "inside MANIFEST -> CARGO, or bolt on loud Drift weapons -- though fair\n"
            "warning: the louder you outfit that tuning fork, the easier it is for\n"
            "downstairs to hear you. Start with the Dead Relay and Factor Krag."
        ),
        "THIS_MAY_SEEM_SILLY": (
            "Before I hand you the frontier charts and turn you loose on the dark\n"
            "hallways, Captain, my filing cabinet needs a name for whatever little\n"
            "exterminator crew -- ah, coalition -- you're putting together out here."
        ),
    },
    "STARBASE_OVERRIDES": {
        "STARBASE_IS_READY": (
            "Docking clamps green, Captain. Welcome to The Lantern -- just a tired\n"
            "old lighthouse keeping the hallway lit so the cellar drafts stay put.\n"
            "I've credited 2,500 RU from our maintenance tin. Remember: every big\n"
            "Pale Drift upgrade makes Vanguard Mk II stronger -- and louder to Below."
        ),
        "NORMAL_HELLO_A": (
            "Welcome back inside, Captain -- wipe the static off your hull plates.\n"
            "The frontier pipes are groaning again and two more minor stars blinked."
        ),
        "NORMAL_HELLO_B": (
            "Coffee's lukewarm and the cellar floorboards are creaking, Captain.\n"
            "Please tell me you didn't poke any dark corners without caulking first."
        ),
        "NORMAL_HELLO_C": (
            "Ah, my favorite walking tuning fork returns. My teacup actually\n"
            "rattled on the console three seconds before your ship dropped from warp."
        ),
        "NORMAL_HELLO_D": (
            "Docking bay's open, Captain. Half the Drift thinks I'm just an eccentric\n"
            "lighthouse keeper; let's keep it that way while we patch your keel."
        ),
        "NORMAL_HELLO_E": (
            "Mind the draft by Airlock Two, Captain -- another QuasiSpace houseguest\n"
            "passed through without taking their shoes off. What do you need refitted?"
        ),
        "NORMAL_HELLO_F": (
            "Good timing, Captain. My nightlight filament flickered twice while you\n"
            "were out. Your 2155 resonance is carrying farther every week."
        ),
        "NORMAL_HELLO_G": (
            "Welcome home to The Lantern, Captain. Sell your ore, tune your bays,\n"
            "and tell me what's knocking beneath the floorboards this time."
        ),
        "NORMAL_HELLO_H": (
            "Hull looks cleaner than when you tumbled through the draft, Captain --\n"
            "though your reactor's humming a familiar 2155 note I'd rather not hear."
        ),
        "RETURN_HELLO": (
            "The Lantern docks are green, Captain. Keep your boots dry and watch\n"
            "your Echo meter: every Hellfire cannon or Antimatter thrower you bolt\n"
            "onto Vanguard Mk II rings right down into Under-Space. Offload ore,\n"
            "refine fuel in CARGO, or check your Arc briefings whenever you're ready."
        ),
        "BEFORE_WE_GO_ON_1": (
            "Housekeeping note on your hull, Captain: Vanguard Mk II is an acoustic\n"
            "tuning fork keyed to your 2155 neural echo. Sell minerals here, refine\n"
            "fuel directly inside MANIFEST -> CARGO, or mount Drift-Core Refineries.\n"
            "Just know upgrades are a double-edged sword: stronger means LOUDER."
        ),
        "BEFORE_WE_GO_ON_2": (
            "ARC 1 -- THE SIPHON CONSPIRACY: Pull the Dead Relay audit log and talk\n"
            "to Factor Krag at Korrak Furnace. Don't assume he's the villain -- his\n"
            "spreadsheets might be the only valve keeping this frontier pressurized!\n"
            "Then visit the Static Cult at Beta Orionis: smash OR decode their Jammer."
        ),
        "BEFORE_WE_GO_ON_3": (
            "ARC 2 -- THE AMBER GRAVEYARD & ABYSSAL SIPHON: Gather two Fatigue Black\n"
            "Boxes (Frozen Ark, Dead Relay, or Penitent Wreck) plus an Orz Phase\n"
            "Membrane from Eta Ephemeris. Archivist Vance at Echo Vault can forge\n"
            "Portal Spawner #2 -- though every QuasiSpace jump dims another frontier star."
        ),
        "BEFORE_WE_GO_ON_4": (
            "ARC 3 -- THE MIRROR LOOP & TUNING FORK: Orbit two Rainbow Beacons to\n"
            "wake the Lattice Architects and fuse your Harmonic Core. Inspect Alpha\n"
            "Plumbline to unmask the Shadow Mirage -- then descend into Under-Space\n"
            "to break 3 Abyssal Tethers and finally turn off the tuning fork."
        ),
        "ABOUT_ARILOU": (
            "You're sharper than the average Orion-Arm hero, Captain, so I'll stop\n"
            "pretending. I am not just a stranded lighthouse keeper. I am a retired\n"
            "Arilou warden. The Lantern was never a beacon to guide lost ships in --\n"
            "it is a nightlight kept burning so the thing down in Under-Space won't\n"
            "look up. My conscience won't let me leave the switch... so yes, I patched\n"
            "your tuning fork and sent you out as my exterminator. Forgive an old soul."
        ),
        "ABOUT_MODULES": (
            "Our drydock fits genuine Pale Drift war-tech -- Antimatter Bomb Throwers,\n"
            "Drift-Core Refineries, and Krell's Hellfire Plasma or Singularity Lances.\n"
            "Fair warning, Captain: your Mk II hull resonates with every high-output\n"
            "coil you bolt on. Stronger firepower makes Under-Space hear you coming."
        ),
        "ABOUT_UMGAH": (
            "Ah, the Static Cultists -- dreadful houseguests, forever jamming my\n"
            "porch radio with white noise and blank requisition forms. They claim\n"
            "meaning is a parasite and loud species invite cellar-dwellers upstairs.\n"
            "Before you blast their Jammer at Beta Orionis, try decoding its carrier."
        ),
        "ABOUT_PRECURSORS": (
            "Between you and me, Captain, the Precursors and my own Arilou elders\n"
            "treated space like cheap drywall -- punching QuasiSpace shortcuts and\n"
            "sweeping failed rescues under the amber floorboards downstairs. Watch\n"
            "your Starmap: every milestone or QuasiSpace jump lets Drifting Silence\n"
            "dim another minor frontier star into grey static. Ask Trader Krell near\n"
            "<% comm.getStarName(\"Alpha Centauri\", \"melnorme 1\") %> for the receipts."
        ),
        "NORMAL_GOODBYE_A": (
            "Mind the hallway drafts, Captain. And if the hull starts humming 2155\n"
            "pitch out past the rim... please do not open the airlock."
        ),
        "NORMAL_GOODBYE_B": (
            "I'll keep the nightlight burning, Captain Reyes. Try not to wake the\n"
            "cellar with those new cannons unless you plan on finishing the job."
        ),
    },

    # =========================================================================
    # THE ARILOU WATCHERS (Unreliable Benefactors — The Amber Graveyard Lie)
    # =========================================================================
    "ARILOU_OVERRIDES": {
        "INIT_HELLO": (
            "Ah... the Un-Erased child from Sol, ringing like silver glass in our\n"
            "corridors! We tried to snag your Vanguard Mk II before the Pale Door\n"
            "bit down in 2159, truly we did. Please -- step lightly in QuasiSpace;\n"
            "the floor beneath our garden is thinner than we ever told Earth."
        ),
        "ABOUT_PORTAL": (
            "Our silver Portal Spawner opens clean doors into QuasiSpace -- yet do\n"
            "not linger near <% comm.getStarName(\"Alpha Pavonis\", \"urquan wreck\") %>\n"
            "or ask why old Arilou skiffs vanish when a portal collapses. Some\n"
            "failed rescues belong sealed in amber, far below human sight."
        ),
        "IDF_PARASITES": (
            "For millennia we told Earth we guarded you from predators in the dark.\n"
            "We omitted one ledger entry: every shortcut we tore through QuasiSpace\n"
            "cracked the ceiling over Under-Space. Ancient Arilou vessels are still\n"
            "suspended down there in amber gravity -- and your 2155 Sa-Matra blast\n"
            "shattered the last pane of glass holding them quiet."
        ),
        "HAD_OUR_REASONS": (
            "Would humanity have kept its sanity if we admitted our own skiffs rot\n"
            "in an amber graveyard directly beneath QuasiSpace? Laleel chose exile\n"
            "at The Lantern to tend the nightlight. We chose silence -- until your\n"
            "loud little tuning fork dragged every skeleton out of the cellar."
        ),
        "GIVE_PORTAL": (
            "Take this silver Portal Spawner, Un-Erased Captain -- and know the\n"
            "price we hid from Sol. Every jump you abuse through QuasiSpace shakes\n"
            "the amber ceiling and dims another frontier star into static."
        ),
    },

    # =========================================================================
    # FACTOR KRAG (Korrak Syndicate)
    # Surface: Greedy bureaucratic salvage broker obsessed with forms & tariffs.
    # Psychology: Middle-management annoyance at the apocalypse (Q3 margins,
    #             Section 4 of the Rift Maintenance Accord, voided underwriting).
    # Twist: He's the ONLY guy keeping the lights on — hoarding resources for a
    #        controlled pressure bleed-off so the frontier doesn't crush like a
    #        tin can, resentful of a "fancy Orion-Arm hero" breaking his spreadsheets!
    # =========================================================================
    "DRUUGE_OVERRIDES": {
        "INITIAL_TRADE_WORLD_HELLO": (
            "Factor Krag, Korrak Foundry Compliance & Salvage, Captain. Stow your\n"
            "heroic posture and show me a Form 14-C Docking Variance! Do you have\n"
            "any idea what your little dimensional rift did to my Q3 shipping\n"
            "margins?! My foundry insurance is void, the Veshari are weeping on\n"
            "channel four, and now a fancy Orion-Arm hero shows up without an appointment!"
        ),
        "SSQ_TRADE_WORLD_HELLO_1": (
            "Back again, Captain Reyes? Please tell me you brought signed customs\n"
            "manifests -- or at least enough ore to balance my pressure-bleed ledger."
        ),
        "SSQ_TRADE_WORLD_HELLO_2": (
            "Oh, wonderful -- the Un-Erased celebrity himself! Try not to hum at\n"
            "2155 pitch near my smelting scales; it throws off the tare weight."
        ),
        "SSQ_TRADE_WORLD_HELLO_3": (
            "Factor Krag speaking. Before you lecture me about cosmic horror, kindly\n"
            "note that cosmic horror is NOT a covered peril under Section 4 of our\n"
            "Rift Maintenance Accord. State your trade or file in triplicate."
        ),
        "SSQ_TRADE_WORLD_HELLO_4": (
            "You're either here to barter minerals for fuel or to wreck another\n"
            "spreadsheet, Captain. Let's make it quick -- my pressure valves are redlining."
        ),
        "SCAN_DRUUGE_CASTER": (
            "By my audited ledgers -- that's our missing Dead Relay Carrier Log!\n"
            "Fine, Captain, read the fine print and wipe that smug Orion-Arm smirk\n"
            "off your face! I didn't siphon the Veshari Tuning Matrix out of greed --\n"
            "I'm the ONLY idiot in this entire sector keeping the lights on! The\n"
            "Static Cult wants to yank the Siphon plug out of religious zeal, which\n"
            "violates Section 4 of the Rift Maintenance Accord and will implode the\n"
            "Stillness Frontier like a crushed tin can! I've been hoarding fuel and\n"
            "minerals to fund a controlled pressure bleed-off! Now you can fly to\n"
            "Beta Orionis and settle with the Cult (smash OR decode their Jammer so\n"
            "Veshari, Mycelids, and Korrak share the load) -- OR pay 2,500 RU for my\n"
            "backup Tuning Matrix plus two Dredgers so my books don't bleed red!"
        ),
        "GEN_INFO_AT_TRADE_WORLD_1": (
            "Everyone calls me a greedy scrap-lord because I charge tariffs and\n"
            "hoard fuel! Nobody asks who pays the coolant bills on a controlled\n"
            "harmonic bleed-off! If the Siphon stops cold, pressure differential\n"
            "flattens forty star systems -- and guess whose policy doesn't cover\n"
            "'catastrophic cellar implosion'? Mine!"
        ),
        "GEN_INFO_AT_TRADE_WORLD_2": (
            "You fancy Orion-Arm heroes fly in here waving Precursor tuning forks,\n"
            "never filing an impact assessment! Caretaker Laleel sits under her cozy\n"
            "amber nightlight sipping tea while I'm stuck auditing pressure valves\n"
            "with a pencil stub and three overworked smelter clerks!"
        ),
        "GEN_INFO_AT_TRADE_WORLD_3": (
            "The Static Cult at Beta Orionis kept spamming our compliance queue\n"
            "with blank paperwork and butchered sonnets to starve the Siphon of\n"
            "meaning. Frankly, their blank forms passed audit better than half my\n"
            "subcontractors -- right up until something Below answered our ping."
        ),
        "GEN_INFO_AT_TRADE_WORLD_4": (
            "Look, Captain: whether you decode those Cultists' lullaby at Beta\n"
            "Orionis or buy my backup Tuning Matrix for 2,500 RU, promise me ONE\n"
            "thing when you dive Below: bleed the Siphon gradually! Don't blow up\n"
            "another Sa-Matra and wreck my Q4 forecast!"
        ),
        "buy_rosy_sphere": (
            "Sign the Section 4 Waiver: Buy backup Tuning Matrix + 2 Dredgers (2,500 RU)."
        ),
        "TRADE_FOR_SPHERE": (
            "Finally, an Orion-Arm captain who respects a balanced ledger! Remit\n"
            "2,500 RU to cover my bleed-off escrow and I'll transfer the intact\n"
            "Veshari Tuning Matrix plus two Korrak Dredgers right now -- zero Cult\n"
            "dogfight, though Root-Speaker Moss will be furious we skipped Beta Orionis."
        ),
        "SPHERE_IS": (
            "It's the complete Veshari Tuning Matrix -- insured, calibrated, and\n"
            "tagged Form 7-A. Hand it to Cantor Sola at Bell-Spire and they'll hand\n"
            "over the Harmonic Core before you can say 'underwriting surcharge.'"
        ),
        "BOUGHT_SPHERE": (
            "Escrow cleared and stamped in triplicate! The intact Veshari Tuning\n"
            "Matrix and two Korrak Dredgers are yours, Captain. Deliver it to Cantor\n"
            "Sola -- and for mercy's sake, keep my spreadsheets intact down Below!"
        ),
        "BYE_FROM_TRADE_WORLD_1": (
            "Clear lanes, Captain Reyes -- and if you wake anything downstairs,\n"
            "kindly file a Section 4 Variance before it eats my shipping lanes!"
        ),
        "BYE_FROM_TRADE_WORLD_2": (
            "Safe burn, Orion-Arm hero. Remember: controlled bleed-off, NOT giant\n"
            "explosions! My insurer won't cover a second Sa-Matra!"
        ),
    },

    # =========================================================================
    # THE STATIC CULTISTS (Beta Orionis Jammer)
    # Surface: White-noise fanatics sabotaging HyperSpace comms & The Lantern.
    # Psychology: MEANING IS A PARASITE! Earth, Arilou & Chmmr are "noisy"
    #             civilizations whose chatter attracts predators from Below.
    #             Sacraments: deliberately mistranslating poems & filing blank paperwork.
    # Twist: Their Static is actually a LULLABY that worked for a century —
    #        YOU, with your loud Vanguard Mk II & 2155 Sa-Matra echo, broke the quiet!
    #        (Playable Decode-the-Jammer path via `what_about_tpet` -> `arilou_told_us`!)
    # =========================================================================
    "UMGAH_OVERRIDES": {
        "UNKNOWN_ZOMBIE_HELLO_1": (
            "KZZZT-- HUSH, NOISY ORION-ARM PARASITE! YOU ARE BROADCASTING MEANING\n"
            "AT TWELVE DECIBELS OVER LEGAL STATIC! Welcome to the Beta Orionis\n"
            "Jammer Abbey. Please submit three blank forms and forget a noun."
        ),
        "UNKNOWN_ZOMBIE_HELLO_2": (
            "SHHH--! Earth, Arilou, Chmmr -- all of you chatter like starving crows\n"
            "over an open cellar grate! Meaning is a parasite, Captain. That is why\n"
            "our holy dishes flood the Pale Drift with blessed, un-indexed snow."
        ),
        "UNKNOWN_ZOMBIE_HELLO_3": (
            "KZZZT-- STOP TRANSMITTING GRAMMAR! Every clean sentence you beam through\n"
            "HyperSpace rings like a dinner bell downstairs! Turn off your loud\n"
            "Mk II hull or taste our squelch cones!"
        ),
        "UNKNOWN_ZOMBIE_HELLO_4": (
            "BLANK FORMS FILED. SONNETS MISTRANSLATED. SIGNAL STARVED.\n"
            "Why does your human brain hum with a 2155 melody, loud stranger?!"
        ),
        "evil_blobbies": "You're sabotaging The Lantern and violating Krag's Section 4 Accord -- shut the Jammer down!",
        "YES_VERY_EVIL": (
            "KZZZT-- 'Sabotage'?! Factor Krag cries about shipping margins while\n"
            "Care-taker Laleel leaves a glaring nightlight on in the kitchen! We do\n"
            "not worship silence from malice -- we starve meaning because MEANING IS\n"
            "A PARASITE that leads teeth up from Under-Space!"
        ),
        "give_up_or_die": "Enough static sermons -- we're taking the Veshari Tuning Matrix by force!",
        "NOT_GIVE_UP": (
            "LOUD HERO CHOOSES VIOLENCE! SCRAMBLE ALL THREE RELAY DRONES -- DROWN\n"
            "THE TUNING FORK IN WHITE NOISE BEFORE IT WAKES THE WHOLE CELLAR!"
        ),
        "we_vindicator": "We're Vanguard Mk II from Earth -- the crew that shattered the Sa-Matra in 2155.",
        "GOOD_FOR_YOU_1": (
            "KZZZT-- *GASP!* TURN DOWN THE GAIN! IT'S THE UN-ERASED!! You blew up\n"
            "the Sa-Matra in 2155 and walked away ringing like a cathedral tuning\n"
            "fork! Every word out of your hull is practically screaming your address\n"
            "down into the amber graveyard!"
        ),
        "come_in_peace": "We came to fix the Pale Door, not pick a fight with radio monks.",
        "GOOD_FOR_YOU_2": (
            "Every 'peaceful' Arilou, Chmmr, and human talks too loudly! You think\n"
            "you're rescuing the Drift, yet your upgraded Mk II ship is the loudest\n"
            "lighthouse bell in forty thousand light-years! Listen to our Jammer\n"
            "carrier closely before you fire a single shot!"
        ),
        "know_any_jokes": "Wait -- why are you broadcasting badly mistranslated poems and blank forms?",
        "JOKE_1": (
            "IT IS OUR HIGHEST SACRAMENT, LOUD CAPTAIN! Observe this Orion poem we\n"
            "sanctified today: 'Shall I compare thee to a summer's day' becomes\n"
            "'Should I invoice turnips beside an administrative Tuesday.' Zero\n"
            "meaning! Pure nutrient-free static so Below starves and sleeps!"
        ),
        "better_joke": "And the mountains of completely blank paperwork you keep sending Krag?",
        "JOKE_2": (
            "FOUR THOUSAND UNFILLED SECTION 4 ANNEXES A WEEK! Krag thinks we're\n"
            "protesting his tariffs -- ha! Every blank sheet dilutes the universe's\n"
            "signal-to-noise ratio by point-zero-two percent! Bureaucracy is our\n"
            "finest noise blanket!"
        ),
        "not_very_funny": "You're genuinely trying to put a cosmic predator to sleep with bad poetry?",
        "YES_WE_ARE": (
            "MOCK US ALL YOU LIKE, UN-ERASED! Run a harmonic Fourier decode on our\n"
            "Jammer signal right now and see who's laughing when you hear what's\n"
            "buried underneath the hiss!"
        ),
        "what_about_tpet": "[DECODE JAMMER] Wait -- run a Fourier pass on your white noise. That isn't random static...",
        "WHAT_TPET": (
            "KZZZT-- ...you actually decoded the carrier instead of shooting?!\n"
            "Listen then, Un-Erased, and feel your blood go cold. Our Static is NOT\n"
            "sabotage -- IT IS A LULLABY! For a full century, our white-noise chord\n"
            "kept the sleepers in Under-Space dreaming quietly in the amber. IT\n"
            "WORKED! Then YOU tore through the Pale Door with your loud Vanguard\n"
            "Mk II and your 2155 Sa-Matra echo -- and YOU BROKE THE QUIET!"
        ),
        "arilou_told_us": "[PEACEFUL DECODE] Keep your lullaby carrier running! Share the Tuning Matrix so we can bleed the Siphon safely with Krag.",
        "THEN_DIE": (
            "KZZZT-- ...well fry our filaments. An Orion-Arm hero who actually\n"
            "LISTENS instead of blowing up the radio tower! Take the Veshari Tuning\n"
            "Matrix then, Un-Erased -- no blood spilled. We'll fold our lullaby\n"
            "sub-carrier into Krag's Section 4 bleed-off so the frontier won't crush.\n"
            "Just promise us one thing when you go Below: TURN OFF YOUR TUNING FORK\n"
            "before your own echo wakes everything our century of static lulled!"
        ),
        "DESTROY_INTERFERER_1": (
            "NOISY TUNING FORK ATTACKING THE LULLABY DISH! SCRAMBLE ALL THREE\n"
            "RELAY DRONES -- PROTECT THE STATIC BEFORE BELOW HEARS US!"
        ),
        "DESTROY_INTERFERER_2": (
            "STOP SHOOTING THE NOISE BLANKET, LOUD HUMAN! YOUR 2155 ECHO IS\n"
            "SHATTERING A CENTURY OF QUIET!"
        ),
        "POST_ZOMBIE_HWLD_HELLO": (
            "KZZZ--! OUR LULLABY DISH JUST BLEW WIDE OPEN! Fine, loud hero -- the\n"
            "intact Veshari Tuning Matrix just ejected into your tractor beam, and\n"
            "Krag's foundry is off our line! Just remember what our last tape showed\n"
            "before it snapped: our static worked for a hundred years... until YOUR\n"
            "Vanguard Mk II rang through the Pale Door. Bring that Matrix to Cantor\n"
            "Sola -- and pray your loud hull doesn't wake the amber graveyard!"
        ),
        "bye_zombie": "We'll hold fire while we analyze your signal. Clear channel.",
        "GOODBYE_ZOMBIE": (
            "SHHH-- CLOSE THE CHANNEL GENTLY! AND STOP HUMMING AT 2155 PITCH!"
        ),
    },

    # =========================================================================
    # SUPPORTING CAST COHESION (Vance, Sola, Moss, Orz, Architects, Stillness, Clench, Krell)
    # =========================================================================
    "SYREEN_OVERRIDES": {
        "HELLO_BEFORE_AMBUSH_1": (
            "Archivist Vance of the Androsynth Echoes -- and yes, I know who you are,\n"
            "Captain Reyes. Our Faraday gauges spiked the instant the Un-Erased\n"
            "crossed the Pale Door. Earth and Chmmr built Vanguard Mk II as a tuning\n"
            "fork for your 2155 Sa-Matra signature, and the Arilou never told you\n"
            "what really fills the amber graveyard underneath QuasiSpace."
        ),
        "HELLO_BEFORE_AMBUSH_2": (
            "Bring me at least TWO Fatigue Black Boxes (Frozen Ark, Dead Relay, or\n"
            "Penitent Wreck) plus an Orz Phase Membrane from Eta Ephemeris. Inside\n"
            "Faraday Chamber Zero we'll forge Portal Spawner #2 -- the Abyssal Siphon\n"
            "-- so you can dive Below and turn off your tuning fork yourself."
        ),
        "THEN_LET_ME_TEACH": (
            "Laleel calls space a house with bad plumbing; I call it a crime scene.\n"
            "TrueSpace is the living room, QuasiSpace is the crawlspace, and\n"
            "Under-Space is the amber graveyard where the Arilou buried a century of\n"
            "failed rescues. Orbit two Rainbow Beacons, unmask Alpha Plumbline, and\n"
            "watch your Starmap as Drifting Silence dims the frontier stars."
        ),
    },
    "UTWIG_OVERRIDES": {
        "WOULD_BE_HAPPY_BUT": (
            "We grieve, Un-Erased Captain! Factor Krag siphoned our Veshari Tuning\n"
            "Matrix to balance his frantic pressure-bleed spreadsheets, and the\n"
            "Static Cult locked it inside their lullaby jammer at Beta Orionis!\n"
            "Check the Dead Relay audit log, settle with Krag or decode the Cult's\n"
            "static -- return our intact Tuning Matrix and the Harmonic Core is yours!"
        ),
        "HAPPY_DAYS": (
            "THE TUNING MATRIX SINGS AGAIN -- AND NOT TOO LOUDLY!! Listen to\n"
            "Bell-Spire balance Krag's pressure bleed without waking Below! As\n"
            "promised, we transfer the Precursor HARMONIC CORE from\n"
            "<% comm.getStarName(\"Zeta Hyades\", \"bomb\") %> directly aboard your\n"
            "Vanguard Mk II right now! Yet beware, Captain: your own hull rings at\n"
            "2155 pitch. The stronger you grow, the clearer Under-Space hears you!"
        ),
    },
    "SUPOX_OVERRIDES": {
        "NEUTRAL_HOMEWORLD_HELLO_1": (
            "Gentle roots greet the Un-Erased Captain of Vanguard Mk II. Even across\n"
            "forty thousand light-years, our mycelia feel the 2155 hum vibrating\n"
            "inside your keel -- and we feel the frontier stars dimming into grey\n"
            "static one by one as Drifting Silence creeps inward."
        ),
        "GOOD_GIVE_TO_UTWIG": (
            "Our <% comm.getColor(\"green\", \"supox\") %> spore-memory remembers when\n"
            "the Static Cult's white noise actually lulled Below to sleep, and when\n"
            "Krag's pipes kept the pressure steady! Return the Veshari Tuning Matrix\n"
            "to Cantor Sola -- whether by peaceful decode or steel -- and we will\n"
            "anchor our roots beside you!"
        ),
    },
    "ORZ_OVERRIDES": {
        "INIT_HELLO": (
            "OH!! The *ringing bell* from 2155! Look how *bright* your brain hums,\n"
            "Captain Reyes! The Arilou tried to grab your *tuning fork* before you\n"
            "slipped into the *Pale Door* -- how funny! Down in *Under-Space*, old\n"
            "Arilou *saucers* are stuck in *sweet amber* like sleepy bugs!"
        ),
        "GENERAL_INFO_ALLY_1": (
            "Clear those *clanking Iron Penitents* off our *Under-Space Door* at\n"
            "Eta Ephemeris to take our *Orz Phase Membrane*! Just don't bounce too\n"
            "many times through *QuasiSpace* -- every jump shakes the *amber glass*\n"
            "and snuffs another little frontier star into *grey static*!"
        ),
        "GENERAL_INFO_ALLY_3": (
            "Inside *Under-Space*, sail past the *amber museum* of old failed\n"
            "rescues! Break all three *Abyssal Tethers* -- Alpha, Beta, Gamma --\n"
            "before you reach the *Heart* at 500.0 : 615.0 to switch off your *fork*!"
        ),
    },
    "CHMMR_OVERRIDES": {
        "WHY_YOU_HERE_1": (
            "We are the Lattice Architects -- distant kin of the Chmmr who helped\n"
            "Earth forge Vanguard Mk II in Vela as a neural tuning fork for your\n"
            "2155 echo. Orbit any TWO Precursor Rainbow Beacon Worlds to sync the\n"
            "Twin Lattice, and we shall awaken to fuse your Harmonic Core!"
        ),
        "ABOUT_SAMATRA": (
            "Heed this warning, Captain Reyes: the dark tower orbiting Alpha\n"
            "Plumbline is not a Stillness warship -- it is a MIRROR LOOP of your\n"
            "own Vanguard Mk II from a future where you tried to slam the door by\n"
            "force! Unmask it, dive into Under-Space via the Abyssal Siphon, break\n"
            "all three Tethers, and turn off the tuning fork inside the True Heart!"
        ),
    },
    "KOHRAH_OVERRIDES": {
        "HELLO_AND_DIE_1": (
            "WE HEAR THE 2155 TUNING FORK... A HUNDRED YEARS OF STATIC LULLABY,\n"
            "SHATTERED BY ONE UN-ERASED HUMAN MIND! Laleel's little amber nightlight\n"
            "cannot hide how loudly your Vanguard Mk II rings across the Drift!"
        ),
        "HELLO_AND_DIE_2": (
            "EVERY WEAPON YOU BOLT ONTO THAT HULL SHOUTS YOUR COORDINATES INTO THE\n"
            "AMBER GRAVEYARD! Look closely at the ancient Arilou skiffs frozen in\n"
            "our walls, Captain Reyes -- soon Vanguard Mk II joins the collection!"
        ),
        "HELLO_SAMATRA": (
            "ALL THREE ABYSSAL TETHERS HAVE FALLEN! STAND BEFORE THE THRESHOLD HEART\n"
            "AND DECIDE, UN-ERASED: SEVER YOUR 2155 ECHO FOREVER, OR REWRITE THE\n"
            "SIPHON BEFORE THE SILENCE CLAIMS EVERY STAR ON YOUR CHART!"
        ),
    },
    "SPATHI_OVERRIDES": {
        "WHEN_URQUAN_ARRIVED": (
            "Don't look at me, Captain! I was peacefully hiding in a supply locker\n"
            "near Vela when your brand-new 'tuning fork' Vanguard lit its engines\n"
            "and got yanked sideways through the Pale Door like a ferrous spoon!\n"
            "Even Laleel's Arilou Waystation tried to tackle you and got sucked in!\n"
            "Do you have ANY idea how loud your brain hums on Spathi panic sensors?!"
        ),
    },
    "MELNORME_OVERRIDES": {
        "OK_BUY_HISTORY_5": (
            "A fascinating piece of suppressed Vela telemetry, Captain: after 2155,\n"
            "every medical scan showed an impossible phase-echo clinging to your\n"
            "neural signature. Earth and the Chmmr built Vanguard Mk II around YOU\n"
            "as a living tuning fork -- and every high-grade weapon I sell you\n"
            "amplifies that hum right down into Under-Space. Caveat emptor!"
        ),
        "OK_BUY_HISTORY_6": (
            "You think Factor Krag is a cartoon villain? Ha! His Section 4 Rift\n"
            "Maintenance spreadsheets are the only engineering keeping the Siphon\n"
            "from collapsing the Stillness Frontier like an empty soup tin. And the\n"
            "Static Cult's butchered poetry? A century-old lullaby your loud hull\n"
            "just accidentally interrupted!"
        ),
        "OK_BUY_HISTORY_7": (
            "And as for Caretaker Laleel's charming 'lighthouse keeper' routine at\n"
            "The Lantern? Pure Arilou misdirection, Captain. She's a retired warden\n"
            "leaving a nightlight on so the amber graveyard downstairs won't look\n"
            "up -- and she's using your tuning fork as a discount exterminator!"
        ),
    },
}
