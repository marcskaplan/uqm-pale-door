# -*- coding: utf-8 -*-
"""Pale Drift 11.0: The Mirror, the Taalo & the Last Precursor

1. Active Mirror Vanguard Mystery (5 campaign footprints + dynamic rejected-branch
   parley at Alpha Plumbline + [RESOLVE PARADOX] Wingman recruitment).
2. Living Taalo Enclave — Stone-Speaker Korrath behind the crystal shield on the
   Frozen Ark at Eta Ephemeris (174.0 : 42.3) -> Taalo Resonance Stone (-2 Echo)
   + 20,000-Year Taalo-Ur-Quan Reunion with Warden Kael!
3. Real Living Precursor — Archon Vael-Orr, The Last Builder inside Under-Space
   at Node 7: Amber Sanctuary (500.0 : 540.0) -> answers why the Precursors
   vanished 250,000 years ago and unlocks the 4th Secret True Finale:
   [THE PRECURSOR ACCORD] (ending_precursor.txt)!
"""

# =============================================================================
# 1. STONE-SPEAKER KORRATH — LIVING TAALO ENCLAVE (base/comm/slylandro/slylandro.txt)
# =============================================================================
SLYLANDRO_OVERRIDES = {
    "HELLO_1": (
        "Hold fire, warm-blooded traveler... your engines sing on a keel we have not\n"
        "heard in two hundred and fifty millennia! I am Stone-Speaker Korrath of the\n"
        "Living Taalo Enclave, sheltering beneath this crystalline vault at Eta Ephemeris.\n"
        "Take this Taalo Resonance Stone into your bridge console: its silicon lattice\n"
        "dampens your hull's Echo by two full levels, hides you from hunters Below,\n"
        "and grants 1,500 RU of pure crystal resonance to steady your voyage!"
    ),
    "HELLO_2": (
        "Welcome back beneath the crystal shield, Captain of the Vanguard.\n"
        "Our silicon spires hum warmly beside your Precursor keel. What memory\n"
        "from the old galaxy or the Stillness Frontier shall we weigh together?"
    ),
    "who_are_you": "Living Taalo?! Every record in Earth's archives says the Taalo perished twenty thousand years ago!",
    "WE_ARE_SLY": (
        "Most of our stone-cities did fall when the psychic Dnyarri enslaved our oldest\n"
        "friends, the Ur-Quan, and forced them to shatter our worlds. We bore the Ur-Quan\n"
        "no hatred -- we felt them weeping behind their own guns! A single Taalo Ark\n"
        "slipped through a hairline shimmer here at Eta Ephemeris and raised our last\n"
        "crystalline shield so one living fragment of our people might endure."
    ),
    "we_fight_urquan": "The Ur-Quan are here too! Warden Kael's Iron Penitents guard the Drift in endless penance for your fall!",
    "URQUAN_NICE_GUYS": (
        "Our green-armored brothers survived across the threshold?! Oh, Captain --\n"
        "their dreadnoughts still grieve for an atrocity committed while their minds\n"
        "were chained! Twenty thousand years is far too long for a loyal friend to wear\n"
        "sackcloth iron. Tell me: do they believe not one Taalo stone still breathes?"
    ),
    "not_same_urquan": "They swear no Taalo lived -- and they cordon the Drift to stop anyone from waking another horror.",
    "PERSONALITY_CHANGE": (
        "Then carry our Taalo Resonance Stone directly to Warden Kael of the Iron\n"
        "Penitents! Hold it to your hail emitter when their Dreadnought intercepts you.\n"
        "No psychic mimic can counterfeit living Taalo silicon harmonics -- the moment\n"
        "Warden Kael hears our true chime, twenty thousand years of grief will shatter,\n"
        "their quarantine will lift, and Ur-Quan steel will stand at Earth's side again!"
    ),
    "who_else": "You recognized our ship's salvaged Precursor keel! Did the Taalo actually know the Precursors?",
    "PRECURSORS": (
        "We were their stone-masons and harmonic listeners before the Sentient Milieu\n"
        "even had a name! Everyone in the Orion Arm wonders why the Precursors vanished\n"
        "quarter of a million years ago without leaving a single grave behind.\n"
        "They did not die out, Captain -- and one of them is still awake right beneath us."
    ),
    "precursors_yow": "Wait -- ONE LIVING PRECURSOR is still alive?! Where?!",
    "ABOUT_PRECURSORS": (
        "Inside Under-Space itself! When you pierce the abyss with Portal Spawner Two,\n"
        "steer directly to coordinates 500.0 by 540.0 -- the Amber Sanctuary! There waits\n"
        "Archon Vael-Orr, the Last Builder, holding the ancient lock together from the\n"
        "inside. Only the Archon knows how to close the Pale Door cleanly without\n"
        "trapping the Stillness Frontier or tearing open the galaxy behind you!"
    ),
    "what_about_history": "How has your Enclave stayed hidden from the Stillness and the Orz right here at Eta Ephemeris?",
    "ABOUT_HISTORY": (
        "The Orz call us *heavy dancers* and politely leave our crystal cavern untouched\n"
        "-- they know our shield keeps the rift seam from fraying under their boots.\n"
        "As for the Stillness: we have watched another version of YOUR Vanguard Mk II\n"
        "flash past our sensors months out of phase, screaming into Alpha Plumbline.\n"
        "With our Resonance Stone aboard, your Mirror Self will finally pause and listen."
    ),
    "what_about_biology": "How does this Taalo Resonance Stone lower our Echo and shield against the Stillness?",
    "ABOUT_BIOLOGY": (
        "Our thoughts move through crystalline silicon rather than wet nerves, so\n"
        "psychic compulsion and dimensional erasure slide off us like rain off basalt.\n"
        "Your Resonance Stone wraps your salvaged Precursor core in that same quiet\n"
        "geometry -- cutting two points off your Echo signature permanently, softening\n"
        "Under-Space hunts, and unlocking calm parley with your own Mirror Vanguard."
    ),
    "bye": "Thank you, Stone-Speaker Korrath. We will bring your chime to Warden Kael -- and seek the Last Precursor!",
    "GOODBYE_1": (
        "Go softly through the dark, friend of stone and starlight! Tell the Iron\n"
        "Penitents their Taalo brothers forgive them completely -- and tell Archon\n"
        "Vael-Orr at 500.0 by 540.0 that the last stone-speakers still keep the watch."
    ),
    "GOODBYE_2": (
        "Our crystal shield hums in your wake, Captain. Carry our peace to the Ur-Quan\n"
        "and to the Amber Sanctuary below."
    ),
}

# =============================================================================
# 2. ARCHON VAEL-ORR — THE LAST LIVING PRECURSOR (base/comm/pkunk/pkunk.txt)
# =============================================================================
PKUNK_OVERRIDES = {
    "NEUTRAL_HOMEWORLD_HELLO_1": (
        "At last... a keel of our own bronze-and-crystal ribs crosses the Amber Sanctuary,\n"
        "piloted by steady mortal hands! Be not afraid, Captain of the Vanguard Mk II.\n"
        "I am Archon Vael-Orr -- the last living Precursor left awake between the realms.\n"
        "Receive the Archon Seal, full crew restoration, full fuel tanks, and 4,000 RU\n"
        "of refined Star-Core lattice! At the True Threshold Heart at 500.0 by 615.0,\n"
        "you may now invoke THE PRECURSOR ACCORD -- the true healing we built this lock for."
    ),
    "FRIENDLY_HOMEWORLD_HELLO_1": (
        "The golden astrolabe turns calmly around your hull, Captain.\n"
        "My amber lantern still burns at 500.0 by 540.0. Ask whatever you wish\n"
        "before you carry the Precursor Accord to the True Threshold Heart."
    ),
    "what_about_history": "The entire galaxy has wondered for 250,000 years -- WHY did the Precursors vanish?",
    "ABOUT_HISTORY": (
        "Scholars imagined war, plague, or arrogant transcendence. The truth was humbler:\n"
        "we dug too deep beneath QuasiSpace and woke the Stillness -- an ancient entropy\n"
        "tide that dissolves memory and starlight alike. We forged the Pale Door to hold\n"
        "it back, tuned the Rainbow, Diamond, and Black worlds as living counterweights,\n"
        "and stepped inside Under-Space ourselves as volunteer anchors to lock the bolt\n"
        "from within. One by one, my kin faded into amber stone... leaving only me."
    ),
    "we_are_vindicator": "Why did the widening gap pull Vanguard Mk II -- and me specifically -- through the Pale Door?",
    "WHY_YOU_HERE": (
        "When you destroyed the Sa-Matra in 2155, its detonation cracked the outer hinge\n"
        "of my two-hundred-and-fifty-millennium seal. Earth and the Chmmr rebuilt your\n"
        "flagship from our own salvaged Precursor hull ribs, and placed at its helm the\n"
        "one mortal commander who had already refused to surrender free worlds to oblivion.\n"
        "I held the Pale Door open for eleven heartbeats so your keel could reach me,\n"
        "then closed the outer latch behind you before the Stillness could flood Sol."
    ),
    "what_about_culture": "What was your connection to the Taalo, the Arilou, and the Orz?",
    "ABOUT_CULTURE": (
        "The Taalo were our dearest pupils -- their silicon minds helped us calibrate\n"
        "the first harmonic shields, and hearing that Korrath's enclave still breathes\n"
        "at Eta Ephemeris warms a heart that has waited quarter of a million years.\n"
        "The Arilou found our outer QuasiSpace nurseries and appointed themselves wardens\n"
        "without ever reading the lower blueprints. As for the Orz? They are joyful\n"
        "fingers poking through the floorboards from somewhere even older than us!"
    ),
    "what_about_future": "How does THE PRECURSOR ACCORD differ from Laleel's Seal, Krag's Bleed-Off, or the Static Lullaby?",
    "ABOUT_FUTURE": (
        "Caretaker Laleel's Seal locks every survivor inside the Drift forever. Factor\n"
        "Krag's Bleed-Off keeps the road home open, yet leaves the seam groaning under\n"
        "constant pressure. The Static Cult's Lullaby buys quiet truce without healing\n"
        "the broken hinge. Only THE PRECURSOR ACCORD uses my Archon key together with\n"
        "your salvaged Precursor keel to re-seat the lock permanently -- quieting Below,\n"
        "restoring every dimmed star, and opening a clean, painless gateway home to Sol!"
    ),
    "we_here_to_help": "Wait -- what happened to the Mirror Vanguard Mk II looping above Alpha Plumbline?",
    "NEED_HELP": (
        "A temporal echo shed the instant your Precursor keel snapped through the Pale\n"
        "Door! Every doubt you rejected -- charging in loud without wisdom, or hiding\n"
        "in bitter isolation -- crystallized into that alternate Vanguard six months out\n"
        "of phase. If you brought your Mirror Clues, Stealth baffles, or the Taalo Stone\n"
        "and resolved the paradox peacefully, your other self now flies beside you to\n"
        "guard your flank all the way into the True Threshold Heart!"
    ),
    "we_need_help": "If I speak the Precursor Accord at the Heart, what happens to you, Archon Vael-Orr?",
    "GIVE_HELP": (
        "Then for the first time in two hundred and fifty thousand years, my watch ends.\n"
        "The lock will no longer need a living Precursor nailed to its hinge -- the\n"
        "Rainbow, Diamond, and Black beacons and the Drift's own united peoples will hold\n"
        "the balance effortlessly. I will step back through the open silver gate beside\n"
        "your flagship and the Taalo Ark, and see ordinary blue starlight once again."
    ),
    "bye_friendly": "Hold steady, Archon Vael-Orr. I am flying to 500.0 by 615.0 to invoke THE PRECURSOR ACCORD!",
    "GOODBYE_FRIENDLY": (
        "Fly true, Heir of the Precursor Keel! Break any remaining Abyssal Tethers,\n"
        "enter the True Threshold Heart at 500.0 by 615.0, and speak THE PRECURSOR ACCORD.\n"
        "At last, the long night between the realms is almost over!"
    ),
}

# =============================================================================
# 3. BETA BLUEFLASH CRASHED MIRROR LANDER LOG (keeps 'STRIPPED DRIFT WAYSTATION')
# =============================================================================
WAVE11_LANDER_OVERLAYS = {
    "base/lander/energy/destroyedbase.txt": [
        (
            "STRIPPED DRIFT WAYSTATION:\n"
            "This Pale Drift waystation is a hollow shell -- AND beside its broken\n"
            "docking arm lies a charred human Drift Lander bearing YOUR OWN hull\n"
            "serial number, stamped SIX MONTHS IN THE FUTURE! Its recovered black\n"
            "box plays a ragged recording in your own voice:\n\n"
            "'IF YOU ARE HEARING THIS, DO NOT RUSH ALPHA PLUMBLINE BLIND! TRACK\n"
            "OUR OWN TEMPORAL FOOTPRINTS FIRST -- AND FLY TO ETA EPHEMERIS AT\n"
            "174.0 BY 42.3! BEHIND THE CRYSTAL SHIELD, LIVING TAALO SURVIVE, AND\n"
            "THEY KNOW WHERE THE LAST PRECURSOR WAITS INSIDE UNDER-SPACE!'"
        ),
        (
            "ABANDONED DRIFT HULK:\n"
            "Another abandoned Pale Drift station picked clean down to the framing.\n"
            "Welded to the airlock sits a familiar brass Vanguard service tag dated\n"
            "six months ahead of your ship's chronometer -- another breadcrumb left\n"
            "by your own future Mirror hull!"
        ),
    ],
}

# =============================================================================
# 4. DIALOGUE OVERLAYS (Mirror Vanguard Parley & Precursor Accord Updates)
# =============================================================================
WAVE11_DIALOGUE_OVERLAYS = {
    "URQUAN_OVERRIDES": {
        "INIT_FLEE_HUMAN": (
            "(Static clears -- your own bridge console answers on Channel Zero.)\n"
            "...Wait. Hold weapons! You didn't stumble into Alpha Plumbline blind.\n"
            "Whether you slipped past my sensors on low Echo, traced my footprints\n"
            "across the Drift, or brought the living Taalo Resonance Stone from Eta\n"
            "Ephemeris -- thank god one version of us finally listened instead of\n"
            "firing! Look at your hull monitor, Captain. I'm YOU -- six months out\n"
            "of phase, the timeline branch you refused to become."
        ),
        "HAPPENS_NOW": (
            "Shatter Abyssal Tethers Alpha, Beta, and Gamma inside Under-Space, then\n"
            "fly to the True Threshold Heart at 500.0 by 615.0. And listen closely:\n"
            "if you visited Stone-Speaker Korrath at Eta Ephemeris, check Under-Space\n"
            "coordinates 500.0 by 540.0 first! The Last Living Precursor waits in the\n"
            "Amber Sanctuary with a fourth path -- THE PRECURSOR ACCORD -- that heals\n"
            "the Pale Door without sacrificing either realm!"
        ),
        "ABOUT_US": (
            "I can either drop the Spire projection cleanly and dissolve into starlight\n"
            "with +2,000 RU of loop telemetry -- OR select RESOLVE PARADOX right now\n"
            "and I will synchronize our phases, transfer +2,500 RU, and lock onto your\n"
            "wing as an allied Under-Space Escort all the way to the True Heart!"
        ),
    },
    "STARBASE_OVERRIDES": {
        "ABOUT_PRECURSORS": (
            "The Precursors built this whole threshold a quarter million years ago --\n"
            "and they tuned the Rainbow, Diamond, and Black worlds like clockwork\n"
            "counterweights. Trader Krell near <% comm.getStarName(\"Alpha Braidstar\", \"melnorme 1\") %>\n"
            "still pays top credits for those beacon surveys, yet nobody ever found\n"
            "a single Precursor grave -- because my deepest sensors swear one ancient\n"
            "lantern still flickers inside Under-Space near 500.0 by 540.0."
        ),
        "ABOUT_OLD_RACES": (
            "The Taalo were thought extinct twenty thousand years ago -- yet faint\n"
            "silicon harmonics still echo behind a crystal shield at <% comm.getStarName(\"Eta Ephemeris\", \"taalo protector\") %>\n"
            "(174.0 : 42.3). Even stranger: Scout Clench, Factor Krag, Cantor Sola,\n"
            "Trader Krell, and Beta Blueflash all report sightings of a SECOND Vanguard\n"
            "Mk II matching YOUR serial number -- six months out of phase! Trace those\n"
            "Mirror clues before confronting Alpha Plumbline."
        ),
    },
}

# =============================================================================
# 5. 4TH SECRET TRUE FINALE — THE PRECURSOR ACCORD (ending_precursor.txt)
# =============================================================================
PRECURSOR_ACCORD_EPILOGUE = {
    "slug": "ending_precursor",
    "title": "The Precursor Accord — Dawn Across Two Realms",
    "wave": "Secret Ending: The Precursor Accord",
    "image": "/img/ending-precursor.jpg",
    "music": "addons/pale-door/base/cutscene/ending/victoryf.ogg",
    "panels": [
        {
            "frame": 6,  # epilogue-006.png (Precursor Accord bespoke painting!)
            "tfc": "F0C048",
            "heading": "THE PRECURSOR ACCORD:\nTWO REALMS HEALED",
            "beats": [
                ("Inside the True Threshold Heart,\nyou laid Archon Vael-Orr's seal\nagainst your Precursor keel.", 3900),
                ("Across the Stillness Frontier,\nevery Rainbow, Diamond, and Black\nworld sang in a single chord.", 3900),
                ("The 250,000-year crack sealed\nwithout blast or wall -- quieting\nBelow into effortless slumber.", 4000),
            ],
        },
        {
            "frame": 7,  # epilogue-007.png (Precursor Accord Dawn Pan!)
            "tfc": "58D0E8",
            "beats": [
                ("Out of the Amber Sanctuary stepped\nArchon Vael-Orr, the Last Builder,\nfree at last from an eternal watch.", 4000),
                ("Beside your Vanguard sailed the\nLiving Taalo Ark -- welcomed home\nby weeping Ur-Quan Dreadnoughts.", 4000),
                ("Caretaker Laleel switched off her\nnightlight; even Factor Krag waived\nthe toll for two whole weeks.", 4000),
            ],
        },
        {
            "frame": 4,  # epilogue-004.png (Coalition Fleet Crossing Home)
            "tfc": "E8D888",
            "beats": [
                ("Through a serene silver highway\nopened cleanly by the Accord,\nthe united fleet turned toward Sol.", 4000),
                ("Earth, the Taalo, the Ur-Quan,\nand the Last Precursor crossed\ninto dawn -- Beyond the Pale Door.", 4400),
            ],
        },
    ],
}
