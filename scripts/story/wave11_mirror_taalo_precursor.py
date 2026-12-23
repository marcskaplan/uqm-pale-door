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
        "dampens <% state.sis.getShipName() %>'s Echo by two full levels, hides you from\n"
        "hunters Below, and grants 1,500 RU of pure crystal resonance to steady your voyage!"
    ),
    "HELLO_2": (
        "Welcome back beneath the crystal shield, Captain of <% state.sis.getShipName() %>.\n"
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
        "were chained! Twenty thousand Earth years is far too long for a loyal friend to wear\n"
        "sackcloth iron. Tell me: do they believe not one Taalo stone still breathes?"
    ),
    "not_same_urquan": "They swear no Taalo lived -- and they cordon the Drift to stop anyone from waking another horror.",
    "PERSONALITY_CHANGE": (
        "Then carry our Taalo Resonance Stone directly to Warden Kael of the Iron\n"
        "Penitents! Hold it to your hail emitter when their Dreadnought intercepts you.\n"
        "No psychic mimic can counterfeit living Taalo silicon harmonics -- the moment\n"
        "Warden Kael hears our true chime, twenty thousand Earth years of grief will shatter,\n"
        "their quarantine will lift, and Ur-Quan steel will stand at Earth's side again!"
    ),
    "who_else": "You recognized <% state.sis.getShipName() %>'s salvaged Precursor keel! Did the Taalo actually know the Precursors?",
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
        "inside. Only the Archon knows how to re-seat the Pale Door cleanly -- though\n"
        "no ancient seal ever changes hands without a price."
    ),
    "what_about_history": "How has your Enclave stayed hidden from the Stillness and the Orz right here at Eta Ephemeris?",
    "ABOUT_HISTORY": (
        "The Orz call us *heavy dancers* and politely leave our crystal cavern untouched\n"
        "-- they know our shield keeps the rift seam from fraying under their boots.\n"
        "As for the Stillness: we have watched a future echo of <% state.sis.getShipName() %>\n"
        "flash past our sensors out of phase, screaming into Alpha Plumbline.\n"
        "With our Resonance Stone aboard, your Mirror self will finally pause and listen."
    ),
    "what_about_biology": "How does this Taalo Resonance Stone lower our Echo and shield against the Stillness?",
    "ABOUT_BIOLOGY": (
        "Our thoughts move through crystalline silicon rather than wet nerves, so\n"
        "psychic compulsion and dimensional erasure slide off us like rain off basalt.\n"
        "Your Resonance Stone wraps <% state.sis.getShipName() %>'s Precursor core in that same\n"
        "quiet geometry -- cutting two points off your Echo permanently, softening\n"
        "Under-Space hunts, and unlocking calm parley with your own Mirror hull."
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
        "piloted by steady mortal hands! Be not afraid, Captain of <% state.sis.getShipName() %>.\n"
        "I am Archon Vael-Orr -- the last living Precursor left awake between the realms.\n"
        "Receive the Archon Seal, full crew restoration, full fuel tanks, and 4,000 RU\n"
        "of refined Star-Core lattice! If you have healed the Taalo-Ur-Quan wound, made\n"
        "peace with your Mirror self, and kept the Drift from total silence, you may\n"
        "invoke THE PRECURSOR ACCORD at the True Threshold Heart at 500.0 by 615.0."
    ),
    "FRIENDLY_HOMEWORLD_HELLO_1": (
        "The golden astrolabe turns calmly around <% state.sis.getShipName() %>, Captain.\n"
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
        "from within. One by one, my kin froze into the amber walls of the Graveyard\n"
        "all around you -- beside every Arilou rescue skiff that strayed too low --\n"
        "leaving only me still awake."
    ),
    "we_are_vindicator": "Why did the widening gap pull <% state.sis.getShipName() %> -- and me specifically -- through the Pale Door?",
    "WHY_YOU_HERE": (
        "Two hands turned that latch together, Captain. Five Earth years to the day after\n"
        "you shattered the Sa-Matra, its shockwave finally cracked my two-hundred-and-fifty-\n"
        "millennium hinge. In a desperate future branch, your own Mirror self tried to yank\n"
        "the Pale Door shut from inside, tearing a resonant snap backward across space.\n"
        "When Earth and the Chmmr rebuilt <% state.sis.getShipName() %> from salvaged Vindicator\n"
        "and Precursor ribs, my failing Anchor Lock caught that resonance for eleven\n"
        "heartbeats -- pulling the one captain proven against oblivion across, then slamming\n"
        "the outer gate shut before the Stillness could flood Sol."
    ),
    "what_about_culture": "What was your connection to the Taalo, the Arilou, and the Orz?",
    "ABOUT_CULTURE": (
        "The Taalo were our dearest pupils -- their silicon minds helped us calibrate\n"
        "the first harmonic shields, and hearing that Korrath's enclave still breathes\n"
        "at Eta Ephemeris warms a heart that has waited quarter of a million years.\n"
        "The Arilou found our outer QuasiSpace nurseries over fifty thousand Earth years\n"
        "ago and appointed themselves wardens at The Lantern without ever reading the lower\n"
        "blueprints. As for the Orz? They are joyful fingers poking through the floorboards\n"
        "from somewhere even older than us!"
    ),
    "what_about_future": "How does THE PRECURSOR ACCORD differ from Laleel's Seal, Krag's Bleed-Off, or the Static Lullaby?",
    "ABOUT_FUTURE": (
        "Laleel's Seal locks every survivor inside the Drift forever. Krag's Bleed-Off\n"
        "keeps a trade road open, yet leaves the seam groaning under tariffed pressure.\n"
        "The Static Cult's Lullaby buys quiet truce without healing the broken hinge.\n"
        "THE PRECURSOR ACCORD re-seats the lock cleanly and opens a serene silver highway\n"
        "home to Sol -- yet even my Seal cannot erase the stars already lost to Drifting\n"
        "Silence, and the hinge still demands ONE willing Precursor keel to stay behind\n"
        "in the Amber Sanctuary as its living anchor."
    ),
    "we_here_to_help": "Wait -- what happens to my Mirror self looping above Alpha Plumbline under the Accord?",
    "NEED_HELP": (
        "That temporal echo was shed the instant <% state.sis.getShipName() %> snapped through\n"
        "the Pale Door -- every reckless instinct you outgrew, trapped six months out of\n"
        "phase. Because you reconciled with your Mirror self instead of destroying them,\n"
        "two versions of your Vindicator-class keel now exist where time allows only one.\n"
        "Under the Precursor Accord, your Mirror self can take my vigil as the new living\n"
        "anchor -- healing their paradox forever so YOUR ship may cross home to Sol!"
    ),
    "we_need_help": "If my Mirror takes the watch under the Accord, what happens to you, Archon Vael-Orr?",
    "GIVE_HELP": (
        "Then for the first time in two hundred and fifty thousand years, my vigil ends.\n"
        "Your Mirror self -- already unbound from normal time -- will hold the calm hinge\n"
        "alongside the Rainbow, Diamond, and Black beacons and the Drift's united peoples.\n"
        "I will finally step out of the Amber Sanctuary beside <% state.sis.getShipName() %>,\n"
        "the Living Taalo Ark, and the healed Ur-Quan, and see ordinary blue starlight again."
    ),
    "bye_friendly": "Hold steady, Archon Vael-Orr. I am flying to 500.0 by 615.0 to speak THE PRECURSOR ACCORD!",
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
            "serial number, stamped SIX CYCLES IN THE FUTURE! Its recovered black\n"
            "box plays a ragged recording in your own voice:\n\n"
            "'IF YOU ARE HEARING THIS, DO NOT RUSH ALPHA PLUMBLINE BLIND! TRACK\n"
            "OUR OWN TEMPORAL FOOTPRINTS FIRST -- AND FLY TO ETA EPHEMERIS AT\n"
            "174.0 BY 42.3! BEHIND THE CRYSTAL SHIELD, LIVING TAALO SURVIVE, AND\n"
            "THEY KNOW WHERE THE LAST PRECURSOR WAITS INSIDE UNDER-SPACE!'"
        ),
        (
            "ABANDONED DRIFT HULK:\n"
            "Another abandoned Pale Drift station picked clean down to the framing.\n"
            "Welded to the airlock sits a familiar brass Vindicator-class service\n"
            "tag stamped six cycles ahead of your ship's chronometer -- another\n"
            "breadcrumb left by your own future Mirror hull!"
        ),
    ],
}

# =============================================================================
# 4. DIALOGUE OVERLAYS (Mirror Parley & Precursor Accord Updates)
# =============================================================================
WAVE11_DIALOGUE_OVERLAYS = {
    "URQUAN_OVERRIDES": {
        "INIT_FLEE_HUMAN": (
            "(Static clears -- your own bridge console answers on Channel Zero.)\n"
            "...Wait. Hold weapons! You didn't stumble into Alpha Plumbline blind.\n"
            "Whether you slipped past my sensors on low Echo, traced my footprints\n"
            "across the Drift, or brought the living Taalo Resonance Stone from Eta\n"
            "Ephemeris -- thank god one version of us finally listened instead of\n"
            "firing! Look at your hull monitor, Captain. That's <% state.sis.getShipName() %>\n"
            "six cycles out of phase -- the timeline branch you refused to become."
        ),
        "HAPPENS_NOW": (
            "Shatter Abyssal Tethers Alpha, Beta, and Gamma inside Under-Space, then\n"
            "fly to the True Threshold Heart at 500.0 by 615.0. And listen closely:\n"
            "if you visited Stone-Speaker Korrath at Eta Ephemeris, steer to Under-Space\n"
            "500.0 by 540.0 first! Archon Vael-Orr waits in the Amber Sanctuary with a\n"
            "fourth path -- THE PRECURSOR ACCORD. If the hinge still needs a living\n"
            "anchor so you can fly home... well, I'm already out of phase with time."
        ),
        "ABOUT_US": (
            "I can either drop the Spire projection cleanly and dissolve into starlight\n"
            "with 2,000 RU of loop telemetry -- OR synchronize our timelines right now\n"
            "so I align our phases, transfer 2,500 RU, and fly on <% state.sis.getShipName() %>'s\n"
            "wing all the way into Under-Space. If Vael-Orr needs someone to take the\n"
            "Anchor Watch at the end, I'll take it gladly."
        ),
    },
    "STARBASE_OVERRIDES": {
        "ABOUT_PRECURSORS": (
            "Quarter of a million years ago, the Precursors left strange relics\n"
            "and resonant worlds scattered across this frontier before vanishing\n"
            "without a single grave. Your own salvaged hull carries their alloy,\n"
            "Captain -- whatever they sealed out here, nobody has finished reading\n"
            "their work yet."
        ),
        "ABOUT_OLD_RACES": (
            "Older empires than humanity once wandered these lanes -- some vanished\n"
            "twenty millennia ago, leaving only legends and faint echoes behind\n"
            "sealed skies. Out here on the Drift, Captain, never assume a race is\n"
            "truly gone just because Orion's history books closed their chapter."
        ),
    },
}

# =============================================================================
# 5. 4TH SECRET TRUE FINALE — THE PRECURSOR ACCORD (ending_precursor.txt)
#    Bittersweet Cost: Your synchronized Mirror self stays behind in Under-Space
#    as the new living Anchor in Vael-Orr's place so YOUR flagship flies home!
# =============================================================================
PRECURSOR_ACCORD_EPILOGUE = {
    "slug": "ending_precursor",
    "title": "The Precursor Accord — The Living Anchor",
    "wave": "Secret Ending: The Precursor Accord",
    "image": "/img/ending-precursor.jpg",
    "music": "addons/pale-door/base/cutscene/ending/victoryf.ogg",
    "panels": [
        {
            "frame": 6,  # epilogue-006.png (Precursor Accord bespoke painting!)
            "tfc": "F0C048",
            "heading": "THE PRECURSOR ACCORD:\nTHE LIVING ANCHOR",
            "beats": [
                ("Inside the True Threshold Heart,\nyou laid Archon Vael-Orr's seal\nagainst your Precursor keel.", 3900),
                ("Across the Stillness Frontier,\nevery Rainbow, Diamond, and Black\nworld answered in one deep chord.", 3900),
                ("Then your Mirror flagship broke\nformation and slipped into the\nAmber Sanctuary to take the watch.", 4100),
            ],
        },
        {
            "frame": 7,  # epilogue-007.png (Precursor Accord Dawn Pan!)
            "tfc": "58D0E8",
            "beats": [
                ("'One of us was born out of time,'\nyour Mirror smiled on Channel Zero.\n'Go home to Sol. I'll hold the hinge.'", 4100),
                ("Freed after 250,000 years, Archon\nVael-Orr stepped into starlight\nbeside the Living Taalo Ark...", 4000),
                ("...while weeping Ur-Quan Wardens\nlowered their bronze shields and\nLaleel clicked her nightlight off.", 4000),
            ],
        },
        {
            "frame": 4,  # epilogue-004.png (Coalition Fleet Crossing Home)
            "tfc": "E8D888",
            "beats": [
                ("No more frontier stars would dim.\nThrough a calm silver highway,\nthe united fleet turned toward Sol.", 4000),
                ("Behind you in amber peace, your\nother self kept the quiet vigil --\nwhile you crossed Beyond the Pale Door.", 4400),
            ],
        },
    ],
}

