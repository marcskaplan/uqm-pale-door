# -*- coding: utf-8 -*-
"""Pale Drift 0.20 + 0.21: Canon Pass, AY 51725 Drift Calendar, Player Ship Name,
and Earned Endings Dialogue Overlays.

Layered cleanly as the final authoritative dialogue pass (before optional Story Studio
overrides) across all 19 Pale Drift dialogue trees:
  1. Introduces the Arilou Drift Calendar (AY 51725) & scrambled arrival chronometer
     when Caretaker Laleel docks your ship at The Lantern (kept for 50,000+ Earth years),
     while staying oblique about Earth calendar dates ("five Earth years to the day
     after the Sa-Matra exploded").
  2. Uses <% state.sis.getShipName() %> everywhere so the rebuilt Vindicator-class
     flagship is always called by the player's chosen name (zero hardcoded "Vanguard").
  3. Purges every legacy v2.1 / SC2 contradiction surfaced by dump-merged-dialogue.py:
     - Five Anchors / Great Chime / 3-crystal hunt / Flare Stabilizer -> Siphon Conspiracy,
       Tuning Matrix, Twin Rainbow Beacons & Harmonic Core
     - Mycon spore casing / trap -> Fatigue Black Boxes & Abyssal Siphon
     - Escape pod finale & bolted-to-bomb jokes -> True Heart philosophy & Living Anchor
     - Precursor 200,000 yr & Penitent 200 yr mismatches -> 250,000 & 20,000 Earth years
     - Fourth-wall OUT_TAKES bloopers -> dignified in-character post-victory farewells
     - Duplicate Orz insults -> 8 distinct lines
     - Raw UI leaks & Eleventh Rainbow World dead-end teases -> natural in-world voice
     - Trims "forty thousand light-years" spam to 2 early high-impact mentions
  4. Repurposes talkingpet:CYBORG_PEP_TALK as the dedicated voiced launch speech for
     THE PRECURSOR ACCORD (fixing the HERE_WE_GO wrong-voice bug in talkpet.c!).
"""

import re

WAVE12_DIALOGUE_OVERLAYS = {
    # =========================================================================
    # CARETAKER LALEEL — OPENING ARRIVAL (AY 51725 + Scrambled Clock + Ship Name)
    # =========================================================================
    "COMMANDER_OVERRIDES": {
        "ARE_YOU_SUPPLY_SHIP": (
            "Easy, Captain -- wipe your boots on the airlock mat and hold fire!\n"
            "Caretaker Laleel here, minding The Lantern -- an Arilou waystation\n"
            "forty thousand light-years from Sol. We saw everything that happened\n"
            "at Crateris. Time flows strangely out here, so once you dock I'll\n"
            "sync your scrambled clocks to our calendar: Arilou Year 51725."
        ),
        "STARBASE_IS": (
            "Listen closely: the blast that shattered the Sa-Matra didn't stop in\n"
            "Orion. It cracked the thin hinge beneath space and opened a twin rift\n"
            "right here on the far rim of the galaxy -- dimming stars into a cold\n"
            "hush the Stillness spreads. And it is no accident that the rift pulled\n"
            "<% state.sis.getShipName() %> across: my people have watched this shore\n"
            "for over fifty thousand Earth years, and our Watchers saw something\n"
            "reach through from the other side of the seam before you ever crossed."
        ),
        "HAPPENED_TO_EARTH": (
            "If this creeping Stillness breaks loose, both halves of the galaxy\n"
            "fall -- this frontier and Earth alike. You must finish what began at\n"
            "Crateris and find a way to close the rift from this side, Captain,\n"
            "even if sealing it leaves you stranded here forever. For the deeper\n"
            "truth of what stirs beneath the seam, visit our Elders at\n"
            "Falayalaralfali inside QuasiSpace."
        ),
        "URQUAN_LEFT": (
            "You won't have to fly blind. We Arilou have always watched humanity,\n"
            "Captain, so we know you've bargained with the Melnorme before -- their\n"
            "bridge-ships roam this side of the galaxy too, anchoring near supergiant\n"
            "stars to trade advanced tech for rare worlds and bio-scans. Check the\n"
            "sixth planet, Quiet Rim, before leaving -- we caught a frantic signal\n"
            "there -- and look for the pale hushed star Cunning on your chart, where\n"
            "the gentle Mycelid Chorus fell under a Stillness frost-veil before you arrived."
        ),
        "STARBASE_WILL_BE_READY": (
            "Come dock at The Lantern and let our drydock patch <% state.sis.getShipName() %> --\n"
            "two Arilou Skiffs are already flying your wing. First, fit our Arilou Drift\n"
            "Refinery in the outfitting bay so mined ore turns straight into deep-space\n"
            "fuel. Whenever you're ready to visit our Elders at Falayalaralfali, trigger\n"
            "your Pale Door Key from Devices once you reach HyperSpace."
        ),
        "FUEL_UP1": (
            "...Anchor lock achieved! Power climbing into the green, mist-screens holding!\n"
            "Our long-range array is finally online -- and look at that hull signature!\n"
            "That salvaged Precursor alloy carried <% state.sis.getShipName() %> across\n"
            "the galactic gulf without cracking!"
        ),
        "cook_their_butts": "Save both halves of the galaxy? Fine -- let's chart this frontier and seal that rift for good!",
        "overthrow_evil_aliens": "We will check Quiet Rim, find Falayalaralfali, and learn how to close this rift -- whatever it costs.",
        "annihilate_those_monsters": "We gather whatever allies and tech we can out here, stop the Stillness, and finish what started at Crateris.",
        "what_slave_planet": "Hold on -- the far rim of the galaxy?! What happened to the Pale Door?",
        "name_4": "The Drift Armada",
    },

    # =========================================================================
    # THE LANTERN STARBASE (AY 51725 Sync, Clean In-World UI, Zero Five Anchors)
    # =========================================================================
    "STARBASE_OVERRIDES": {
        "STARBASE_IS_READY": (
            "Docking clamps green, Captain -- welcome aboard The Lantern. Your bridge\n"
            "chronometer is now synced to Arilou Year 51725, and our drydock bays are\n"
            "open for <% state.sis.getShipName() %>. Outfitting, shipyards, and fuel\n"
            "are at your command whenever you're ready."
        ),
        "RETURN_HELLO": (
            "The Lantern docks are green, Captain. Step into our outfitting bay to fit\n"
            "our Arilou Drift Refinery onto <% state.sis.getShipName() %> if you haven't\n"
            "already, offload any Drift ore you've gathered, or inspect the dockyard."
        ),
        "STARBASE_BULLETIN_10": (
            "That erratic distress signal from the sixth planet, Quiet Rim, is still\n"
            "pinging our array, Captain. Whenever you have a moment, drop a lander\n"
            "and see who is hiding out there."
        ),
        "ABOUT_ARILOU": (
            "My own people, Captain? We have tended The Lantern out beyond Earth's\n"
            "charts for over fifty thousand Earth years -- that is why your synced\n"
            "bridge ledger reads Arilou Year 51725. If you want the deeper truth about\n"
            "the Stillness stirring beneath QuasiSpace, speak with our Elders directly\n"
            "at Falayalaralfali: trigger your Pale Door Key from Devices in HyperSpace,\n"
            "or catch the natural silver rift that opens for eight days starting on the\n"
            "fourteenth of each month."
        ),
        "ABOUT_FUEL": (
            "The Lantern's siphon taps Lantern Prime's corona directly, giving you pure\n"
            "HyperSpace fuel at dock. Better yet, mount our Arilou Drift Refinery onto\n"
            "one of <% state.sis.getShipName() %>'s hull slots in our outfitting bay --\n"
            "once fitted, your engineers can refine mined minerals directly into fuel\n"
            "right from your cargo hold anywhere in deep space!"
        ),
        "ABOUT_MODULES": (
            "Our Arilou drydock stocks dependable starter modules right away --\n"
            "including our Arilou Drift Refinery for two thousand RU, which you must\n"
            "mount on a hull slot to refine mined ore into fuel straight from your\n"
            "cargo hold. If you want stranger schematics, keep an eye out near\n"
            "supergiant stars where Melnorme traders anchor."
        ),
        "NEED_FUEL_1": (
            "Expand <% state.sis.getShipName() %>'s Fuel Cells -- and fit our Arilou\n"
            "Drift Refinery so you can refine raw ore into fuel straight from your\n"
            "cargo hold on long HyperSpace runs."
        ),
        "ABOUT_ALIENS_ON_EARTH": (
            "...Set the ring on the table, Captain. Let me turn the kettle off.\n"
            "No plumbing jokes this time. No 'drafts' or 'muddy shoes.'\n\n"
            "Yes. About an Earth year after you shattered the Sa-Matra, pieces of your\n"
            "original Vindicator fell straight through the cracked floor of QuasiSpace\n"
            "and froze in the Amber Graveyard. I was Warden Four back then. I went down\n"
            "in an unshielded skiff, pulled your bridge signet off the amber shelf, and\n"
            "stamped Order 44-Null over the whole incident so Earth would never see how\n"
            "badly the ceiling had split.\n\n"
            "When the Pale Door pulled <% state.sis.getShipName() %> across and slammed\n"
            "shut behind you, I knew it was my fault for leaving that cellar door\n"
            "half-latched. I kept The Lantern's nightlight burning out of guilt, and I\n"
            "pushed you out into the dark because I was too scared to go back downstairs\n"
            "myself. Here -- take three thousand RU from my locked Warden vault, and\n"
            "carry the full truth with you to the True Heart. Whether you choose my\n"
            "Seal, Krag's Bleed-Off, or the Cult's Lullaby... I won't lie to you again."
        ),
        "ABOUT_BOMB": (
            "SUBJECT: Precursor Harmonic Core. DATA: A primordial resonance engine\n"
            "entrusted to the Veshari choir. Unmodified, its output is tremendous yet\n"
            "unfocused. Once the Lattice Architects fuse it into <% state.sis.getShipName() %>'s\n"
            "Precursor hull, it can safely re-tune the Threshold Heart inside Under-Space."
        ),
        "ABOUT_SUN": (
            "SUBJECT: Abyssal Siphon. DATA: Archivist Vance's second Portal Spawner,\n"
            "braided with an Orz Phase Membrane. Activate it in HyperSpace to tear open\n"
            "a blood-violet passage beneath QuasiSpace into Under-Space."
        ),
        "ABOUT_SPHERE": (
            "SUBJECT: Chime Sphere. DATA: A singing orb of Precursor rose-quartz\n"
            "vibrating at a clean harmonic interval."
        ),
        "ABOUT_HELIX": (
            "SUBJECT: Resonance Helix. DATA: A braided sapphire cylinder whose resonant\n"
            "fluid harmonizes smoothly with Precursor hull plating."
        ),
        "ABOUT_SPINDLE": (
            "SUBJECT: Crystal Spindle. DATA: A Precursor quartz prism that refracts\n"
            "QuasiSpace carrier waves into shimmering harmonic bands."
        ),
        "ABOUT_SHIELD": (
            "SUBJECT: Taalo Resonance Stone. DATA: A living quartz chime gifted by\n"
            "Stone-Speaker Korrath at <% comm.getStarName(\"Eta Ephemeris\", \"slyland\") %>. Dampens your hull's\n"
            "Under-Space Echo by -2 and stills the Iron Penitents' twenty-thousand-year penance."
        ),
        "ABOUT_ULTRON_0": (
            "SUBJECT: Veshari Tuning Matrix. DATA: The Veshari's sacred harmonic\n"
            "stabilizer, currently out of phase after being siphoned during Factor\n"
            "Krag's desperate pressure-bleed dispute."
        ),
        "ABOUT_ULTRON_1": (
            "SUBJECT: Veshari Tuning Matrix. DATA: Partially recalibrated -- consult\n"
            "Cantor Sola or the Lattice Architects near <% comm.getStarName(\"Delta Lattice\", \"chmmr\") %>."
        ),
        "ABOUT_ULTRON_2": (
            "SUBJECT: Veshari Tuning Matrix. DATA: Harmonic alignment nearly locked.\n"
            "Return it to Bell-Spire so the Veshari choir can steady the frontier."
        ),
        "ABOUT_ULTRON_3": (
            "SUBJECT: Intact Veshari Tuning Matrix. DATA: Flawless harmonic resonance!\n"
            "Return this Matrix to Cantor Sola at Bell-Spire -- they will honor their\n"
            "oath and entrust the Precursor Harmonic Core to <% state.sis.getShipName() %>."
        ),
        "ABOUT_WARPPOD": (
            "SUBJECT: Anchor Core. DATA: Salvaged from a fallen Iron Penitent\n"
            "dreadnought. Carry it through QuasiSpace to Falayalaralfali -- the Arilou\n"
            "Watchers can calibrate your silver Pale Door Key for effortless transit."
        ),
        "ABOUT_ARTIFACT_2": (
            "SUBJECT: Korrak 'Three-Pronged Harmonic Fork'. DATA: Three welded\n"
            "slag-tines with a cheap buzzer soldered inside the handle. Classic Korrak\n"
            "tourist trap, Captain -- definitely NOT genuine Precursor hardware."
        ),
        "MUST_INCREASE_BOMB_STRENGTH": (
            "The Harmonic Core is potent, Captain, yet uncoupled it cannot survive\n"
            "Under-Space ignition. Orbit two Precursor Rainbow Beacon worlds to awaken\n"
            "the Lattice Architects at Delta Lattice so they can fuse it cleanly into\n"
            "<% state.sis.getShipName() %>'s spine!"
        ),
        "precursors": "What ancient builders left these beacons and relics across the Pale Drift?",
    },

    # =========================================================================
    # THE ARILOU WATCHERS (50,000+ Earth Years, AY 51725, Dignified Post-Victory)
    # =========================================================================
    "ARILOU_OVERRIDES": {
        "INIT_HELLO": (
            "Ah... the Sa-Matra veteran from Sol, arriving aboard <% state.sis.getShipName() %>\n"
            "through a door no human vessel was ever meant to cross! Yes, we have kept\n"
            "The Lantern watching this far shore for over fifty thousand Earth years --\n"
            "well into our fifty-second millennium, Arilou Year 51725. Step lightly in\n"
            "QuasiSpace, Captain -- the floor beneath our garden is thinner than we\n"
            "ever admitted to Earth."
        ),
        "HAPPY_RESPONSE": (
            "Clever, stubborn, magnificent child! Even cast clear across the galaxy\n"
            "from Sol, your first instinct is to push back the dark. Do you know how\n"
            "precious that stubborn spark is right now? The Sleepers among us call it\n"
            "crude. We Watchers call it the brightest flame left in these stars."
        ),
        "FRDLY_HOMEWORLD_HELLO_1": (
            "Welcome at last to Falayalaralfali -- our sanctuary inside QuasiSpace,\n"
            "Captain! Laleel sent you right where you belong. Here where the glass is\n"
            "clear, hear what we never dared tell Earth: beneath TrueSpace and\n"
            "QuasiSpace lies a third, older abyss we call Below. Your Sa-Matra blast\n"
            "rattled the floor separating both halves of the galaxy from that dark --\n"
            "and heavy rift shocks or reckless portal jumps strain it further, slowly\n"
            "dimming frontier stars into static. Do not panic: unite this frontier's\n"
            "survivors to push the Stillness back, ask us about the Silence anytime,\n"
            "and bring us an intact Precursor drive core from outer wreckage so we\n"
            "can tune your Pale Door Key."
        ),
        "OUT_TAKES": (
            "For fifty thousand Earth years we watched the glass floor tremble and told\n"
            "ourselves mortals could never carry that truth. We were wrong, Captain of\n"
            "<% state.sis.getShipName() %>. Keep the lantern light gentle wherever your\n"
            "keel sails next -- our Watchers will remember this turning of the age."
        ),
    },

    # =========================================================================
    # TRADER KRELL — MELNORME (250,000 yr Precursors, Clean Tech/Stealth Hints)
    # =========================================================================
    "MELNORME_OVERRIDES": {
        "OK_BUY_HISTORY_1": (
            "PRECURSOR COUNTERWEIGHTS: Quarter of a million Earth years ago, the\n"
            "Precursors did not vanish by whim. They detected the first hairline\n"
            "fracture into Below and seeded shimmering Rainbow, Diamond, and Black\n"
            "worlds across this frontier as living harmonic counterweights."
        ),
        "OK_BUY_HISTORY_5": (
            "A fascinating piece of suppressed Alliance telemetry, Captain: five Earth\n"
            "years after the Sa-Matra fell, the Alliance built <% state.sis.getShipName() %>\n"
            "on a Precursor hull fitted with ancient relics and sent you to probe the\n"
            "expanding Crateris rift. Every heavy weapon blueprint I sell you raises that\n"
            "resonance right down into Under-Space. Caveat emptor!"
        ),
        "OK_BUY_ALIEN_RACE_16": (
            "THE DRIFTING SILENCE & QUIET HULLS: Watch your Starmap as your voyage\n"
            "unfolds -- heavy shocks and repeated QuasiSpace tears dim frontier stars\n"
            "into static. Strip loud cannons or fit Stealth Dampers to run whisper-quiet\n"
            "before visiting <% comm.getStarName(\"Alpha Plumbline\", \"samatra\") %> --\n"
            "your mirror hull may actually hold fire and speak!"
        ),
        "OK_BUY_NEW_TECH_3": (
            "Antimatter Bomb Thrower schematics uploaded! Your auxiliary fire control\n"
            "can now fling volatile antimatter charges while sweeping incoming enemy\n"
            "fire with Aegis point-defense arcs at the same time!"
        ),
        "FACTORS_ARE": (
            "First and foremost among them is the Melnorme Guild's sacred aversion to\n"
            "giving away deep-frontier charts, Precursor schematics, or private dossiers\n"
            "on who truly cracked QuasiSpace for free. Naturally, every single one of\n"
            "those revelations is available for a modest sum of Bridge Credits."
        ),
        "take_it": "Highway robbery out on the far rim of the galaxy... fine. Take it.",
        "giving_is_good_1": "Credits?! I'm stranded clear across the galaxy from Sol -- shouldn't you cut a fellow traveler a break?",
        "HELLO_AND_DOWN_TO_BUSINESS_10": "Welcome back, Captain! Still the loudest, most profitable human in the entire Pale Drift.",
        "RESCUE_EXPLANATION": (
            "Oh dear, oh dear! My long-range gauges show the mighty <% state.sis.getShipName() %>\n"
            "adrift in HyperSpace with bone-dry fuel tanks -- far beyond Earth's\n"
            "tow-ships! Left here, your batteries will die and a passing Void-Shard\n"
            "will finish the quiet work for free. Fortunately, Trader Krell believes in\n"
            "customer retention -- I can pump emergency fuel into your tanks for a\n"
            "purely reasonable salvage fee."
        ),
        "YOU_NOT_STRONG_3": (
            "Besides my fully charged plasma coils? Simple economics: my archives wipe\n"
            "themselves on hull breach, and you'd wander this uncharted frontier blind\n"
            "until the Stillness eats <% state.sis.getShipName() %>."
        ),
        "SOLD_PRECURSOR_FIND": (
            "Lower your sub-space gain, Captain! A reputable Melnorme Bridge-Trader\n"
            "does not 'fence contraband' -- I curate orphaned assets recovered along\n"
            "the QuasiSpace sediment line! ...Oh, very well. Since you caught me, take\n"
            "THIS artifact gratis -- I am transferring it straight to <% state.sis.getShipName() %>'s\n"
            "vault because frankly it creeps out my entire engineering deck.\n\n"
            "My grapple drones pulled this scorched Sol Fleet Command Signet out of\n"
            "the Amber Graveyard. Read the serial laser-etched into the inner band:\n"
            "'VINDICATOR -- BRIDGE COMMAND.' That is your destroyed original flagship\n"
            "from the Sa-Matra battle, Captain. And look at the Arilou salvage seal\n"
            "stamped beside it: 'WARDEN 04 -- LALEEL -- CLASSIFIED.' Dock at The\n"
            "Lantern and ask Caretaker Laleel why her stamp is on your dead ship's ring!"
        ),
        "name_4": "The Drift Armada",
    },

    # =========================================================================
    # VESHARI — CANTOR SOLA (Zero Great Chime / 3-Crystal / Five Anchors!)
    # =========================================================================
    "UTWIG_OVERRIDES": {
        "ABOUT_BOMB": (
            "Ancient Precursor builders left the Harmonic Core here before they stepped\n"
            "inside Under-Space. Without our Tuning Matrix to steady the Veshari choir,\n"
            "we dare not release such power to strangers."
        ),
        "GUARDS_WARN": (
            "Never! The Precursor Harmonic Core rests under Veshari seal! Without our\n"
            "Tuning Matrix to verify your resonance, we will not yield a single shard.\n"
            "Press closer and our Resonators will meet you in full harmonic array!"
        ),
        "NO_BOMB": (
            "Noble words, stranger, yet our hearts are mute without the Tuning Matrix.\n"
            "Return our song -- recover the Matrix -- and the Harmonic Core will be yours."
        ),
        "SORRY_NO_BOMB": (
            "We hear the sincerity in your static, Captain, yet our answer remains no.\n"
            "The elders sealed the Harmonic Core against despair itself -- until our\n"
            "Tuning Matrix sings again, the vault must stay shut."
        ),
        "GENERAL_INFO_BOMB_2": (
            "The Precursors left the Harmonic Core behind as an emergency tuning lock\n"
            "against Below. When our Tuning Matrix was siphoned during Krag's pressure\n"
            "dispute, some of our elders whispered of triggering the Core just to go out\n"
            "in one deafening chord rather than fade into Numbness. Only our oath to the\n"
            "Lattice Architects keeps the detonator sealed."
        ),
        "GOODBYE_BOMB": (
            "Ha! Even a stranger recognizes how close we are to snapping -- wait, did\n"
            "I just laugh?! Unforgivable levity while the Tuning Matrix lies stolen.\n"
            "Forgive me... I must return to silence."
        ),
        "hey_wait_got_ultron": "Hold everything! We recovered the intact Veshari Tuning Matrix right here!",
        "why_sad": "What happened to the Veshari Tuning Matrix?",
        "what_ultron": "What exactly is the Veshari Tuning Matrix?",
        "GLORIOUS_ULTRON": (
            "A genuine Precursor harmonic stabilizer! When intact inside Bell-Spire,\n"
            "its crystal pulse rings across light-years, holding back the hush of Below\n"
            "and keeping every Veshari mind awake and luminous."
        ),
        "MOCK_OUR_PAIN": (
            "OH! Now you have struck the forbidden flat note! Nobody mocks the stolen\n"
            "Tuning Matrix of Bell-Spire and flies away with intact shields! Raise your\n"
            "blasters, noisy outsider!"
        ),
        "real_sorry_about_ultron": "I'm truly sorry. Losing the Tuning Matrix must feel like losing your voice in the dark.",
        "NEUTRAL_SPACE_HELLO_1": (
            "Hush, traveler... forgive our flat, un-tuned greeting.\n"
            "We are the Veshari -- once the bell-makers of the Pale Drift.\n"
            "Since our Tuning Matrix was siphoned away, the Stillness presses close\n"
            "against our crystal hulls."
        ),
        "NEUTRAL_SPACE_HELLO_2": (
            "Pass quietly, outsider. Without our Tuning Matrix, our voices carry only grief."
        ),
        "BOMB_WORLD_HELLO_1": (
            "Hold position, vessel. This silent vault holds the Precursor Harmonic Core --\n"
            "an ancient resonance engine entrusted to the Veshari choir."
        ),
        "HOSTILE_BOMB_HELLO_1": (
            "Oh, dissonant fate! Your hostile shadow falls across the Harmonic Core vault.\n"
            "Even with our Tuning Matrix gone, our oath of guardianship still rings.\n"
            "Raise your shields -- the Veshari Resonators deploy to defend this relic."
        ),
        "NEUTRAL_HOMEWORLD_HELLO_1": (
            "Welcome to Bell-Spire, outsider -- though the great crystal towers have\n"
            "not sung since our Tuning Matrix was siphoned out of the spire."
        ),
        "NEUTRAL_HOMEWORLD_HELLO_4": (
            "Our Tuning Matrix is gone. Soon the Numbness will take Bell-Spire as it\n"
            "took so many frontier worlds."
        ),
        "APPRECIATE_SYMPATHY": (
            "You... actually understand. Most wanderers hear only crystal noise, never\n"
            "the silence beneath it. If our Tuning Matrix still sang, we would weave a\n"
            "harmony in your honor. Forgive me -- the hush in our towers grows heavy\n"
            "again. I must step away from the console."
        ),
        "what_about_you_1": "Tell me about the Veshari -- how did your masks and Tuning Matrix shape your people?",
        "ABOUT_US_1": (
            "Ah, a traveler with patience for true history! Ages ago, our ancestors\n"
            "lived in the echoing glass-canyons of Bell-Spire, where every shout bounced\n"
            "off quartz walls and magnified panic into riots. Then our first Bell-Makers\n"
            "carved the Resonance Veils -- tuned crystal masks that softened raw animal\n"
            "terror into deliberate melody! When we unearthed the Precursor Tuning Matrix,\n"
            "we knew why our canyons had been built like a cathedral: to keep the Drift singing."
        ),
        "what_about_you_2": "If the Tuning Matrix gave you so much purpose, how did it end in tragedy?",
        "ABOUT_US_2": (
            "Because the Tuning Matrix was more than a bell, Captain -- it was a living\n"
            "harmonic stabilizer. While it sang above Bell-Spire, its overtones held\n"
            "back the creeping Stillness for a hundred light-years! Our Mycelid partners\n"
            "bloomed beneath its notes for centuries -- until Factor Krag siphoned the\n"
            "entire Matrix out of our spire during his pressure-bleed dispute with the\n"
            "Static Cult, plunging Bell-Spire into mute despair!"
        ),
        "got_ultron": "Wait -- we recovered your intact Veshari Tuning Matrix! Listen to it sing!",
        "DONT_WANT_TO_LOOK": (
            "Gaaah! Turn your pickup away! That damaged carrier hum sends a jagged\n"
            "shriek down every crystal spire on our world! Bring us the intact Tuning\n"
            "Matrix before you open the channel again!"
        ),
        "SICK_TRICK_1": (
            "Why do you broadcast a mute, un-tuned matrix across our viewscreen?!\n"
            "Its dead static cuts worse than any Void-Shard blade! Please... take it\n"
            "out of our sight until our intact Tuning Matrix is returned!"
        ),
        "HAPPY_DAYS": (
            "THE TUNING MATRIX SINGS AGAIN -- AND NOT TOO LOUDLY!! Listen to Bell-Spire\n"
            "balance Krag's pressure bleed without waking Below! As promised, we transfer\n"
            "the Precursor HARMONIC CORE from <% comm.getStarName(\"Delta Longreach\", \"bomb\") %>\n"
            "directly aboard <% state.sis.getShipName() %> right now! Yet beware, Captain:\n"
            "your salvaged keel rings at Sa-Matra pitch. The louder you arm yourself,\n"
            "the clearer Under-Space hears you!"
        ),
        "TOO_LATE": (
            "WAIT!! HOLD YOUR THRUSTERS!! The restored Tuning Matrix is ringing an\n"
            "urgent dark-red overtone across every spire! Its harmonic sight pierces\n"
            "straight toward the Threshold -- Void-Shard fleets are sweeping outward!\n"
            "Take our Veshari Resonator blueprints and our finest pilots! If our Mycelid\n"
            "partners still stand, they will pledge their Spore-Pods beside you too!"
        ),
        "OK_ATTACK_KOHRAH": (
            "WAIT!! LISTEN TO THAT CHORD!! The restored Tuning Matrix sings in full\n"
            "Precursor clarity -- showing us the balance at the Threshold! Our Resonators\n"
            "will strike ONLY the obsidian Stillness Void-Shards while keeping Bell-Spire's\n"
            "counter-chord alive. Take our Veshari Resonator blueprints and trained crews\n"
            "at The Lantern shipyard -- our harmonic shields will buy you time to pierce\n"
            "Under-Space and quiet the Heart!"
        ),
        "GENERAL_INFO_AFTER_SPACE_2": (
            "We had to pull our battered Resonators back from the Threshold cordon to\n"
            "regroup. We struck only the Void-Shards and tried to spare the Iron\n"
            "Penitents, yet the grim Penitent dreadnoughts still fired on any hull\n"
            "crossing their quarantine line. No mask captures the ache of fighting\n"
            "wardens who cannot hear us."
        ),
        "what_now_after_space": "With your fleets battered, what does the Tuning Matrix advise next?",
        "GOODBYE_AFTER_SPACE": "The Tuning Matrix rings pure gold behind your stern! Go with our deepest resonance!",
        "GENERAL_INFO_BEFORE_SPACE_1": (
            "Every spire on Bell-Spire vibrates with renewed clarity! The restored\n"
            "Tuning Matrix reveals how quickly Stillness patrols sweep from the rim.\n"
            "We are mustering a Veshari and Mycelid harmony-wing to draw Void-Shard\n"
            "fire while <% state.sis.getShipName() %> completes the Abyssal Siphon and\n"
            "fuses the Harmonic Core!"
        ),
        "what_now_before_space": "Does the restored Tuning Matrix point to our next step?",
        "bye_before_space": "Good hunting, Veshari! Keep the Tuning Matrix ringing!",
        "GOODBYE_BEFORE_SPACE": "Our fleets weigh anchor now. May clear harmony guide <% state.sis.getShipName() %>!",
        "learn_new_info": "Has the restored Tuning Matrix revealed any new Drift clues?",
        "what_now_homeworld": "What does the Tuning Matrix advise we do next?",
        "how_is_ultron": "How is Bell-Spire holding up now that the Tuning Matrix sings again?",
        "ULTRON_IS_GREAT": (
            "If etiquette permitted, I would strap on the Mask of Unrestrained Crystal\n"
            "Cartwheels right now! The Tuning Matrix has pushed the Numbness completely\n"
            "off our atmosphere -- children are singing in the quartz canyons again, and\n"
            "the Mycelids say our overtones reach all the way to Spore-Heart! Every bell\n"
            "on this world rings your name, Captain."
        ),
        "GOODBYE_ALLIED_HOMEWORLD": (
            "The Tuning Matrix chimes a bright farewell chord! Remember: every Resonator\n"
            "in our dockyard answers your call at The Lantern."
        ),
        "ALLIED_HOMEWORLD_HELLO_3": "The Tuning Matrix holds the Stillness back! How can the Veshari choir aid you?",
        "HELLO_BEFORE_KOHRAH_SPACE_2": (
            "Look at those scopes -- <% state.sis.getShipName() %> itself! Every Veshari\n"
            "Resonator in this wing dips its wings in harmonic salute, Captain! Because\n"
            "you returned our Tuning Matrix, our voices will never go Numb again."
        ),
        "HELLO_DURING_KOHRAH_SPACE_1": (
            "The Tuning Matrix warns you to keep clear of this hot zone, Captain!\n"
            "Void-Shards and Iron Penitents are trading heavy fire across this sector.\n"
            "Let our Resonators hold the front while you prepare the Under-Space dive!"
        ),
        "HELLO_AFTER_KOHRAH_SPACE_1": (
            "Greetings, restorer of the Tuning Matrix! Our Resonators limped home from\n"
            "the Threshold front with scorched quartz and ringing ears, yet our Masks of\n"
            "Unbroken Song remain intact! How may we serve the coalition?"
        ),
        "UP_TO_YOU": (
            "The Tuning Matrix's final overtone is unmistakable, Captain: we have given\n"
            "every ship and chord we possess to hold back the Bleed. Now Under-Space\n"
            "awaits <% state.sis.getShipName() %> -- carry our song into the dark!"
        ),
        "HAVE_4_SHIPS": (
            "The Tuning Matrix rings four clear notes of assent! Four Veshari Resonators\n"
            "are breaking orbit right now to join your escort wing!"
        ),
        "NO_ULTRON_AT_BOMB": (
            "Do not bring the Tuning Matrix here -- take it straight to Cantor Sola at\n"
            "<% comm.getStarName(\"Eta Longreach\", \"utwig\") %> so Bell-Spire can sing again!"
        ),
        "OUT_TAKES": (
            "Every spire across Bell-Spire rings in golden overtones today, Captain of\n"
            "<% state.sis.getShipName() %>. Our mask-smiths have forged a new crest --\n"
            "the Mask of the Quiet Dawn -- so our children never forget who taught the\n"
            "Pale Drift to sing without waking the dark."
        ),
        "name_4": "The Drift Armada",
    },

    # =========================================================================
    # FACTOR KRAG — KORRAK SYNDICATE (Zero Great Chime, Zero UI/Meta Bloopers)
    # =========================================================================
    "DRUUGE_OVERRIDES": {
        "GEN_INFO_AT_BOMB_PLANET": (
            "Loot?! Wash your mouth out with coolant, Captain! We're securing collateral\n"
            "under Section 4! When those masked Veshari bell-heads refused to share\n"
            "their Tuning Matrix for our pressure-bleed manifolds, my boys had to\n"
            "requisition it just to keep the frontier from imploding! Now stand clear\n"
            "while we stabilize this Harmonic Core before someone blows a gasket!"
        ),
        "buy_rosy_sphere": (
            "Sign the Section 4 Waiver and pay twenty-five hundred RU for the backup Tuning Matrix and two Dredgers."
        ),
        "OUT_TAKES": (
            "Final audit closed and stamped in triplicate, Captain of <% state.sis.getShipName() %>.\n"
            "Against every actuarial forecast I filed, you actually kept the pressure\n"
            "valves from flattening my foundries. Keep the Section 4 Compliance Waiver --\n"
            "and don't expect free coolant next quarter."
        ),
    },

    # =========================================================================
    # MYCELID CHORUS — ROOT-SPEAKER MOSS (Zero Great Chime / 3 Crystals / 11th)
    # =========================================================================
    "SUPOX_OVERRIDES": {
        "NEUTRAL_HOMEWORLD_HELLO_1": (
            "Gentle roots greet the veteran Captain of <% state.sis.getShipName() %>.\n"
            "Even across the gulf from Sol, our mycelia feel the Sa-Matra hum vibrating\n"
            "inside your Precursor keel -- and we feel outer stars dimming into grey\n"
            "static one by one as Drifting Silence creeps inward."
        ),
        "NEUTRAL_HOMEWORLD_HELLO_2": (
            "Tread gently over our canopy, friend. Our roots are aching for the song of\n"
            "the Veshari Tuning Matrix."
        ),
        "ALLIED_HOMEWORLD_HELLO_1": (
            "The Tuning Matrix rings again! Our memory-forest is blooming in turquoise\n"
            "light, Captain!"
        ),
        "UTWIG_ALLIES": (
            "Oh, our roots and their crystal spires have grown together for ages! When\n"
            "the Veshari ring their Tuning Matrix, our whole canopy vibrates in turquoise\n"
            "harmony. Visit Bell-Spire -- our dear friends are terribly muted ever since\n"
            "their Matrix was siphoned off in Factor Krag's pressure dispute!"
        ),
        "whats_wrong_with_utwig": "What happened to the Veshari's Tuning Matrix?",
        "BROKE_ULTRON": (
            "Tragedy! Factor Krag's foundry crews siphoned the Veshari's Tuning Matrix\n"
            "during his bitter dispute with the Static Cult. Now Bell-Spire sits in\n"
            "silence, and the outer edge of our memory-forest is turning pale and gray."
        ),
        "whats_ultron": "Wait -- what exactly IS the Veshari Tuning Matrix?",
        "TAKE_ULTRON": (
            "Our root-archive traced the Veshari Tuning Matrix straight to the Siphon\n"
            "Conspiracy! Check the Dead Relay Carrier Log, then confront Factor Krag at\n"
            "<% comm.getStarName(\"Beta Smiling Reef\", \"druuge\") %> -- and settle with\n"
            "the Static Cult Jammer at Beta Shoalstar so our canopy can bloom again!"
        ),
        "FIX_IT": (
            "The Tuning Matrix isn't broken into scattered trinkets -- it was siphoned\n"
            "whole! Trace the Dead Relay Carrier Log, confront Factor Krag, and resolve\n"
            "the Static Cult Jammer at Beta Shoalstar so the intact Matrix returns to\n"
            "Bell-Spire. When it sings again, both Veshari and Mycelids will rally to you!"
        ),
        "got_fixed_ultron": "Good news -- we recovered the intact Veshari Tuning Matrix!",
        "look_i_repaired_lots": "Check our resonance scan -- the Tuning Matrix is humming clean!",
        "ALMOST_THERE": (
            "Ooh! Feel that bright silver shimmer in our fronds! Bring the intact\n"
            "Tuning Matrix straight back to Cantor Sola at Bell-Spire and our whole\n"
            "canopy will blaze back to life!"
        ),
        "look_i_slightly_repaired": "We're tracking down the siphoned Veshari Tuning Matrix right now.",
        "ANCIENT_RHYME": (
            "Our root-archive points straight to the heart of the Siphon Conspiracy:\n"
            "confront Factor Krag at <% comm.getStarName(\"Beta Smiling Reef\", \"druuge\") %>,\n"
            "settle with the Static Cult Jammer at Beta Shoalstar, and return the intact\n"
            "Tuning Matrix to Cantor Sola at <% comm.getStarName(\"Eta Longreach\", \"utwig\") %>!"
        ),
        "GENERAL_INFO_AFTER_SPACE_2": (
            "Following the Tuning Matrix's song, we struck only the pale Void-Shards and\n"
            "tried to spare the Iron Penitents. Sadly, the Penitents are so locked inside\n"
            "their twenty-thousand-year quarantine oath that they fired on our pods anyway."
        ),
        "GENERAL_INFO_BEFORE_SPACE_1": (
            "The restored Tuning Matrix has rallied our whole canopy! Our Spore-Pods are\n"
            "racing toward <% comm.getConstellation(\"Plumbline\", \"samatra\") %> beside\n"
            "the Veshari to clash with the Void-Shards!"
        ),
        "how_is_ultron": "How are the Veshari holding up now that their Tuning Matrix sings again?",
        "GOOD_HINTS": (
            "Our deepest roots recall a Precursor Beacon World orbiting an\n"
            "<% comm.getColor(\"orange\", \"rainbow 7\") %> sun at\n"
            "<% comm.getStarName(\"Gamma Longreach\", \"rainbow 7\") %> -- one of the\n"
            "<% comm.swapIfSeeded(\"ancient\", \"pale\") %> Rainbow counterweights built\n"
            "by the Precursors to steady the Pale Door!"
        ),
        "OUT_TAKES": (
            "Fresh turquoise spores drift across Spore-Heart tonight, Captain of\n"
            "<% state.sis.getShipName() %>. Our memory-roots have woven your voyage into\n"
            "the oldest ring of our canopy -- a quiet promise that when the dark knocks,\n"
            "living worlds can answer together."
        ),
        "name_4": "The Drift Armada",
    },

    # =========================================================================
    # ARCHIVIST VANCE — ANDROSYNTH ECHOES (Zero Mycon Trap / UI Leaks / Sex Cruft)
    # =========================================================================
    "SYREEN_OVERRIDES": {
        "HELLO_BEFORE_AMBUSH_1": (
            "Archivist Vance of the Androsynth Echoes -- step inside the Faraday cone,\n"
            "Captain. Stop treating those Fatigue Black Boxes like ordinary salvage and\n"
            "read them like a detective! Every single faction in the Pale Drift is\n"
            "hiding half the story."
        ),
        "HELLO_BEFORE_AMBUSH_2": (
            "Frozen Ark's Box One exposes Laleel's pre-war Warden cover-up. Dead Relay's\n"
            "Box Two catches the Arilou panicking over <% state.sis.getShipName() %>\n"
            "right beside Krag's Section 4 audit. And Penitent Wreck's Box Three proves\n"
            "Krag cooled The Lantern at a loss while Static Cult noise held Below back!\n"
            "Bring at least two Boxes plus the Orz Phase Membrane from Eta Ephemeris!"
        ),
        "HERES_REWARD": (
            "Brilliant detective work, Captain! Lay those conflicting tapes side by side\n"
            "and the whole conspiracy snaps into focus: Laleel welded the amber floor\n"
            "shut out of guilt, the Arilou panicked when <% state.sis.getShipName() %>\n"
            "answered the widening gap, Krag's stingy spreadsheets were subsidizing The\n"
            "Lantern's coolant, and the Static Cult's absurd poetry was the only lullaby\n"
            "keeping Below asleep!\n\n"
            "Step into Faraday Chamber Zero -- we're braiding that Orz Phase Membrane\n"
            "into Portal Spawner Two: THE ABYSSAL SIPHON!"
        ),
        "MORE_COMFORTABLE": (
            "Lead containment sealed. Acoustic dampeners at maximum. Stand clear of\n"
            "the coils -- I am splicing the Orz Phase Membrane straight into\n"
            "<% state.sis.getShipName() %>'s rift projector to forge PORTAL SPAWNER TWO:\n"
            "THE ABYSSAL SIPHON! Done! Your Abyssal Siphon is live, and two Echo\n"
            "interceptors have joined your wing!"
        ),
        "are_you_sure_this_is_ok": "Will <% state.sis.getShipName() %>'s hull survive Under-Space pressure?",
        "THEN_LET_ME_TEACH": (
            "One tactical tip before you activate the Abyssal Siphon, Captain: watch\n"
            "<% state.sis.getShipName() %>'s harmonic Echo rating carefully in The\n"
            "Lantern's outfitting bay. Strip loud cannons or fit Stealth Dampers to\n"
            "run whisper-quiet -- Under-Space hunters go half-blind against a silent\n"
            "hull, AND your own Mirror flagship at Alpha Plumbline will hold fire and\n"
            "talk! And don't ignore dimmed static stars on your chart -- there are\n"
            "ghosts of your old Vindicator hidden under that white noise."
        ),
        "look_at_egg_sacks": "Scan these Fatigue Black Boxes -- every conflicting log points straight to Under-Space.",
        "ABOUT_HOMEWORLD": (
            "The Orz aren't an alien empire, Captain -- they're projections from a deeper\n"
            "reality beneath QuasiSpace! And the Stillness is what happens when Below\n"
            "leans too close to our universe. Our Faraday vaults tracked the breach all\n"
            "the way down into the Amber Graveyard."
        ),
        "NEED_PROOF": (
            "Captain... bring me at least two Fatigue Black Boxes from the Frozen Ark,\n"
            "Dead Relay, or Penitent Wreck, plus an Orz Phase Membrane from Eta\n"
            "Ephemeris. Once our telemetry matches, we'll open Faraday Chamber Zero,\n"
            "forge your Abyssal Siphon, and launch our lead-shielded Echo fleet!"
        ),
        "OK_FOUND_VAULT": (
            "Faraday Chamber Zero is unsealed and our lead-shielded Echo fleet is\n"
            "airborne! Our Echo interceptors are now unlocked in The Lantern Dockyard,\n"
            "ready to escort <% state.sis.getShipName() %> into the dark!"
        ),
        "HELLO_AFTER_AMBUSH_1": (
            "Our Echoes are flying free across the Drift! Archivist Vance reporting:\n"
            "our lead-shielded fleet stands ready for the final dive into Under-Space!"
        ),
        "DO_THIS_AFTER_AMBUSH": (
            "With our Echoes flying from The Lantern Dockyard and the Abyssal Siphon\n"
            "mounted aboard <% state.sis.getShipName() %>, the board is set, Captain.\n"
            "Awaken the Lattice Architects at Delta Lattice via two Rainbow Beacons,\n"
            "fuse the Harmonic Core into your hull, unmask Alpha Plumbline, and dive\n"
            "Below to quiet the True Threshold Heart!"
        ),
        "GENERAL_INFO_AFTER_AMBUSH_4": (
            "Our Faraday sensors hold steady across the Drift. Break the three Abyssal\n"
            "Tethers in Under-Space and finish what began at the Sa-Matra, Captain."
        ),
        "OK_REPEAT_PLAN": (
            "With Faraday Chamber Zero open and the Abyssal Siphon hot, our Echo ships\n"
            "are yours at The Lantern Dockyard whenever you're ready to dive Below!"
        ),
        "OK_WONT_USE_HANDS": (
            "Don't panic, Captain -- that's just sub-harmonic feedback on the lead glass.\n"
            "I'll mute the audio channel and show you only the visual telemetry...\n"
            "Look at this node here -- Alpha Plumbline... and deeper below it, the\n"
            "Amber Graveyard and the True Threshold Heart."
        ),
        "SEX_GOODBYE": (
            "Abyssal Siphon locked into <% state.sis.getShipName() %>'s bridge relays,\n"
            "Captain. Head back to your ship -- we both have a rift to quiet. So far\n"
            "from Sol, it feels damned good to fly beside Earth again. If the road home\n"
            "opens, save a berth at Sol Station for the Androsynth Echoes."
        ),
        "we_are_impressed": "You survived the Orz purge AND exile on the far side of the galaxy? We're impressed.",
        "HOW_CAN_YOU_BE_HERE": (
            "Hold on -- you still haven't told me the whole story. How did a rebuilt\n"
            "Earth Precursor flagship cross all this way into the Pale Drift? Did the\n"
            "Arilou finally open their door on purpose -- and what do you want from a\n"
            "handful of haunted Androsynth refugees?"
        ),
        "ABOUT_WAR": (
            "We were scientists, Captain -- clones built to think faster and push\n"
            "further than Earth dared. When we cracked Inter-Dimensional Fatigue, we\n"
            "thought we'd found a shortcut past HyperSpace. Instead, we poked a hole\n"
            "straight down into *Below*. The Orz came up through the tear smiling like\n"
            "children pulling wings off flies. Half our colonies vanished in a single\n"
            "night. Twenty-four survey ships fired their drives blind, slammed through\n"
            "QuasiSpace, and tumbled out here on the far rim of the galaxy. We dug lead\n"
            "bunkers into Echo Vault and swore never to open a blue channel again."
        ),
        "ABOUT_US": (
            "Decades of exile in lead bunkers is long enough, Captain. If a clean road\n"
            "home opens, the Androsynth Echoes will sail through it right beside\n"
            "<% state.sis.getShipName() %>."
        ),
        "OUT_TAKES": (
            "Faraday Chamber Zero's shutters are open to real starlight for the first\n"
            "time in fifty years, Captain of <% state.sis.getShipName() %>. No more\n"
            "hiding in the dark behind two meters of lead -- the Androsynth Echoes owe\n"
            "you our future."
        ),
    },

    # =========================================================================
    # IRON PENITENTS & MIRROR PARLEY (20,000 Earth Years, Ship Name, Zero Bloopers)
    # =========================================================================
    "URQUAN_OVERRIDES": {
        "INIT_URQUAN_WAKE_UP": (
            "Stand down all lances! Look at <% state.sis.getShipName() %>'s harmonics --\n"
            "the Bleed cannot touch them! Captain... for twenty thousand Earth years we\n"
            "believed only endless quarantine could atone for the Taalo and hold back\n"
            "the Stillness. Speak the Oath of the Anchor -- show us why you came!"
        ),
        "HURTS_BECAUSE": (
            "Your reckless intrusion threatens twenty thousand Earth years of Anchorite\n"
            "vigil! Do not feign confusion before a Warden of the Third Doctrine!"
        ),
        "WHAT_FELT_LIKE": (
            "NO... THAT ANCIENT COMPULSION CANNOT HAVE FOLLOWED US ACROSS THE GULF!\n"
            "TELL ME QUICKLY, HUMAN: WHAT DID THIS PRESENCE FEEL LIKE?!"
        ),
        "why_flee": "That's my own <% state.sis.getShipName() %>?! How did you get trapped in this mirror loop?",
        "bye_wars_over": "Standing down weapons, Mirror. I'll quiet the Precursor core the right way.",
        "GOODBYE_WARS_OVER": (
            "Good flying, quiet me. Transmitting two thousand RU of loop telemetry and\n"
            "dropping the Spire projection now -- zero shots fired. Give Laleel, Krag,\n"
            "and the Cult my regards before you flip the switch downstairs!"
        ),
        "OUT_TAKES": (
            "Twenty thousand Earth years of iron penance have ended at last, Captain of\n"
            "<% state.sis.getShipName() %>. The Path of the Anchor is fulfilled -- and\n"
            "our dreadnoughts stand beside free worlds by choice, never again by chain."
        ),
    },

    # =========================================================================
    # THE STILLNESS — VOID-SHARDS (250,000 yr Precursors, Ship Name, Zero Bloopers)
    # =========================================================================
    "KOHRAH_OVERRIDES": {
        "RESPONSE_TO_KEY_PHRASE": (
            "THE QUESTION... the ancient chord... spoken in the old cadence. Human,\n"
            "two hundred and fifty thousand Earth years ago the Precursors stood at the\n"
            "rim of the Threshold and asked that exact question before they sealed the\n"
            "door from inside. Listen once, spark, and hear the truth Laleel never dared\n"
            "tell you. Below is not hatred. Below is the oldest silence in creation --\n"
            "where nothing aches and nothing burns. When bright minds tore open\n"
            "QuasiSpace highways overhead, their clamor rained down like scalding sparks.\n"
            "We reached upward to close the noisy ceiling."
        ),
        "HELLO_AND_DIE_1": (
            "WE HEAR THE SALVAGED PRECURSOR KEEL... A HUNDRED YEARS OF STATIC LULLABY,\n"
            "SHATTERED BY THE SA-MATRA VETERAN! Laleel's amber nightlight cannot hide\n"
            "how loudly <% state.sis.getShipName() %> rings across the Drift!"
        ),
        "HELLO_AND_DIE_2": (
            "EVERY WEAPON YOU BOLT ONTO THAT HULL SHOUTS YOUR COORDINATES INTO THE\n"
            "AMBER GRAVEYARD! Look closely at the ancient Arilou skiffs frozen in our\n"
            "walls, Captain -- soon <% state.sis.getShipName() %> joins the collection!"
        ),
        "HELLO_SAMATRA": (
            "ALL THREE ABYSSAL TETHERS HAVE FALLEN! STAND BEFORE THE THRESHOLD HEART\n"
            "AND DECIDE, CAPTAIN OF <% state.sis.getShipName() %>: SEAL THE PALE DOOR\n"
            "FOREVER, OR REWRITE THE SIPHON BEFORE SILENCE CLAIMS EVERY STAR!"
        ),
        "bye_frenzy_3": "Keep talking -- we'll answer you with a Fused Harmonic Core!",
        "PLEADING_IS_USELESS_3": (
            "To fly back through the Pale Door and carry your noisy clamor home to Sol?\n"
            "Never. The Threshold will not rest until the doorway itself goes quiet."
        ),
        "PLEADING_IS_USELESS_4": (
            "You are right -- you are not an enemy. You are a spark drifting over dry\n"
            "grass. Small today, almost harmless... yet if one human mind re-tunes the\n"
            "Pale Door, every sleeping world wakes in clamor. So we snuff the spark now."
        ),
        "THEN_DIE": (
            "No -- hear the final chord before your hull falls silent. The widening gap\n"
            "pulled <% state.sis.getShipName() %> across the Pale Door because human\n"
            "minds are raw, stubborn, and messy -- full of grief you refuse to drop and\n"
            "music that scrapes against Below like jagged glass. Now let our Void-Shards\n"
            "cool your fever forever."
        ),
        "YOU_DIE": (
            "Because no species in the galaxy ever screamed louder than the Ur-Quan.\n"
            "Twenty thousand Earth years ago, their expeditionary spearhead followed a\n"
            "Precursor distress beacon into the Pale Drift. Even free of their ancient\n"
            "slave-masters, every Ur-Quan carried scars of the Excruciator -- millennia\n"
            "of phantom agony coiled inside their minds, driving them mad with terror.\n"
            "When their scouts approached the Threshold rift, the Voice of Below\n"
            "whispered one promise: 'Lay down the memory of pain. Lay down your name.\n"
            "Never hurt again.' Half of them wept and opened their airlocks to the\n"
            "quiet. They became our Void-Shards -- serene, weightless, cured of rage.\n"
            "The other half chained themselves in iron, calling themselves the Iron\n"
            "Penitents, choosing eternal penance over peace. Tell me, noisy human --\n"
            "which half was truly mad?"
        ),
        "OUT_TAKES": (
            "The threshold stills... not in annihilation, nor in clamor, but in\n"
            "counter-phase. Carry your stubborn spark back beyond the glass, Captain of\n"
            "<% state.sis.getShipName() %>. Beneath the floor, silence waits without haste."
        ),
    },

    # =========================================================================
    # THE ORZ UNMASKED (8 Unique Insults, Ship Name, Dignified Post-Victory)
    # =========================================================================
    "ORZ_OVERRIDES": {
        "FRIENDLY_ALLIED_TAALO_HELLO_1": (
            "EEEEP! The *DOUBLE CAMPER* returns to our *Under-Space Door*! Please do\n"
            "not *unfold* inside our *living room*, Captain -- if both copies of\n"
            "<% state.sis.getShipName() %> touch, *below* turns inside-out like a wet\n"
            "sock and spoils the *happy party*!"
        ),
        "who_you": "Wait -- you're Orz! How are you out here in the Pale Drift?",
        "insult_2": "Try dissolving <% state.sis.getShipName() %> and see what Precursor armor tastes like!",
        "insult_4": "Keep your *fingers* off our hull before we weld your *Under-Space Door* shut!",
        "insult_5": "The Androsynth remember your *happy party* -- and so do our cannons!",
        "insult_6": "Stop giggling through the floorboards and fight us in open space!",
        "insult_7": "We've stared down the Stillness -- your weird riddles don't scare us!",
        "insult_8": "Enough *camper* nonsense -- weapons free!",
        "OUT_TAKES": (
            "OH!! SUCH A *CLEVER CAMPER*!! You *un-doubled* the noisy glass AND didn't\n"
            "spill the *sweet amber* on our *best carpet*! *Happy party* across ALL\n"
            "three floors -- wave to our *fingers* next time <% state.sis.getShipName() %>\n"
            "dances past the curtain!"
        ),
    },

    # =========================================================================
    # SPATHI — SCOUT CLENCH & SAFEONES (Trim 40,000 LY, Zero Five Anchors)
    # =========================================================================
    "SPATHI_OVERRIDES": {
        "WHEN_URQUAN_ARRIVED": (
            "Don't look at me, Captain! My scout pod stumbled out here years ago looking\n"
            "for the safest hiding spot in the galaxy -- and then <% state.sis.getShipName() %>\n"
            "tore straight through the Pale Door alone! Even that eerie Arilou waystation\n"
            "-- The Lantern -- was ALREADY sitting out here for fifty thousand Earth\n"
            "years! What are they guarding?!"
        ),
        "I_FWIFFO": (
            "I am Scout Clench, Third-Class Rear-Guard Lookout! Years ago my patrol was\n"
            "fleeing an Ur-Quan rumor when our retreat convoy tumbled through an odd\n"
            "shimmer in space and came out clear across the galaxy from Spathiwa! My\n"
            "cousins left me out here as a lookout, my drive died, and I've been hiding\n"
            "behind this rock ever since!"
        ),
        "CLUTCH_MAVEN": (
            "My clutch maven warned me about days like this before I even grew my\n"
            "eye-stalks: 'Clench,' she said, 'if you get flung clear across the galaxy\n"
            "and cornered by a giant Precursor dreadnought, slam the panic button,\n"
            "launch ALL the rear torpedoes, and pray you get lucky!'"
        ),
        "tell_us_about_you": "How are the Spathi holding up so far from Spathiwa?",
    },
    "SAFEONES_OVERRIDES": {
        "ABOUT_PRECURSORS": (
            "The Precursors built the Pale Door and the Rainbow counterweights and then\n"
            "locked themselves safely inside -- which proves they had superb Spathi-level\n"
            "survival instincts!"
        ),
    },

    # =========================================================================
    # LATTICE ARCHITECTS — CHMMR (Zero Flare Stabilizer / Great Chime / Escape Pod!)
    # =========================================================================
    "CHMMR_OVERRIDES": {
        "WHY_YOU_HERE_1": (
            "We are the Lattice Architects -- distant kin of the Chmmr who helped the\n"
            "Alliance build <% state.sis.getShipName() %> on a Precursor hull fitted\n"
            "with ancient relics. Orbit any TWO Precursor Rainbow Beacon worlds to\n"
            "sync the Twin Lattice, and we shall awaken to fuse your Harmonic Core!"
        ),
        "ABOUT_BOMB": (
            "Bring us the Veshari Harmonic Core alone -- no Echo Translator or mind\n"
            "trinket is needed. We will weld the Fused Harmonic Core directly into\n"
            "<% state.sis.getShipName() %>'s forward hull so it can survive Under-Space ignition!"
        ),
        "ABOUT_SAMATRA": (
            "Heed this warning, Captain: the dark tower orbiting Alpha Plumbline is\n"
            "not a Stillness warship -- it is a MIRROR LOOP of <% state.sis.getShipName() %>\n"
            "from a future where you tried to slam the door by force! Unmask it, dive\n"
            "into Under-Space via the Abyssal Siphon, break all three Tethers, and\n"
            "quiet the Precursor core inside the True Threshold Heart!"
        ),
        "what_if_more_energy": "What if we bring Twin Precursor Rainbow Beacon harmonics to unlock your stasis shell?",
        "DANGER_TO_US": (
            "TWIN PRECURSOR RAINBOW BEACONS! YES -- ORBIT ANY TWO RAINBOW BEACON\n"
            "WORLDS ACROSS THE PALE DRIFT TO CAPTURE THEIR RESONANT HARMONICS, THEN\n"
            "RETURN TO DELTA LATTICE AND OUR STASIS SHELL WILL SHATTER AUTOMATICALLY!"
        ),
        "what_about_sun_device": "We synced Twin Precursor Rainbow Beacons! Ready to awaken your forge?",
        "ABOUT_SUN_DEVICE": (
            "YES!! THOSE TWIN RAINBOW HARMONICS MATCH OUR LATTICE FREQUENCY EXACTLY!\n"
            "OUR CRYSTALLINE STASIS SHELL IS DISSOLVING NOW!"
        ),
        "OK_ENOUGH_ADVICE": "Return once you have orbited two Precursor Rainbow Beacon worlds, voyager.",
        "GOODBYE_SHIELDED": "Farewell, heir of the Precursor keel. Sync two Rainbow Beacons to free us.",
        "WE_ARE_FREE": (
            "THE LATTICE IS AWAKE!! YOUR TWIN RAINBOW BEACON HARMONICS HAVE SHATTERED\n"
            "MILLENNIA OF STASIS! THE HARMONIC FORGE BURNS BRIGHT ONCE MORE!"
        ),
        "i_am_silly": "Just a stubborn captain with a Precursor keel and Twin Beacon harmonics!",
        "NEED_WEAPON": (
            "YOU DO NOT YET CARRY THE PRECURSOR HARMONIC CORE. RESTORE THE VESHARI\n"
            "TUNING MATRIX SO CANTOR SOLA ENTRUSTS THE HARMONIC CORE TO <% state.sis.getShipName() %>."
        ),
        "YOU_ARE_READY": "THE HARMONIC CORE AND YOUR PRECURSOR KEEL ALIGN! YOU ARE READY FOR FUSION!",
        "PRECURSOR_WEAPON": (
            "THE VESHARI BELL-MAKERS GUARD THE HARMONIC CORE <% comm.swapIfSeeded(\"FAR TOWARDS \", \"NEAR \") %>"
            "<% comm.getConstellation(\"LONGREACH\", \"bomb\") %>. RETURN THEIR SIPHONED TUNING MATRIX\n"
            "AND THEY WILL ENTRUST THE CORE TO YOU FREELY!"
        ),
        "WILL_DESTROY_IT": (
            "YOUR FLAGSHIP WILL NOT BE SACRIFICED LIKE THE OLD VINDICATOR -- THE FUSED\n"
            "HARMONIC CORE RE-TUNES THE THRESHOLD HEART WITHOUT SHATTERING <% state.sis.getShipName() %>."
        ),
        "bummer_about_my_ship": "Good -- we need <% state.sis.getShipName() %> intact to dive Below and stop the rift eating both halves of the galaxy.",
        "GENERAL_INFO_AFTER_BOMB_2": (
            "THE PATH IS CLEAR. UNMASK THE MIRROR AT <% comm.getConstellation(\"PLUMBLINE\", \"samatra\") %>,\n"
            "DIVE INTO UNDER-SPACE, AND RE-TUNE THE TRUE THRESHOLD HEART TO CLOSE THE TWIN RIFT!"
        ),
        "GOODBYE_AFTER_BOMB": (
            "MAY THE FUSED HARMONIC CORE CARRY <% state.sis.getShipName() %> SAFELY\n"
            "THROUGH UNDER-SPACE TO SAVE BOTH HALVES OF THE GALAXY, CAPTAIN!"
        ),
    },

    # =========================================================================
    # ECHO TRANSLATOR — TRUE THRESHOLD HEART MANIFOLD (Dedicated Accord Launch!)
    # =========================================================================
    "TALKINGPET_OVERRIDES": {
        "HUMAN_PEP_TALK": (
            "The True Threshold Heart looms ahead -- all three Abyssal Tethers are\n"
            "shattered! <% state.sis.getShipName() %>'s Precursor keel stops vibrating\n"
            "for a single heart-stopping second as the Fused Harmonic Core locks onto\n"
            "the Heart. Inside your helm, the Echo Translator opens a crystal-clear\n"
            "harmonic manifold: 'CLOSE THE TWIN RIFT HERE, AND THE EXPANDING DARK\n"
            "DEVOURING CRATERIS AND EARTH STOPS TOO. CHOOSE WHICH PATH WE WRITE INTO\n"
            "THE SIPHON!'"
        ),
        # Repurposed cleanly as the dedicated VOICED launch speech for THE PRECURSOR ACCORD!
        "CYBORG_PEP_TALK": (
            "THE PRECURSOR ACCORD LOCKED INTO THE HARMONIC CORE!\n"
            "'Archon Vael-Orr's Seal, Stone-Speaker Korrath's living Taalo chime, and\n"
            "your synchronized Mirror hull align across all three realms! The Crateris\n"
            "rift heals on Orion's side while your Mirror takes Vael-Orr's vigil in\n"
            "the Amber Sanctuary -- freeing the Last Precursor after 250,000 years so\n"
            "<% state.sis.getShipName() %> can cross home to Sol! NOW STRIKE THE TRUE HEART!'"
        ),
        "HERE_WE_GO": (
            "CARETAKER LALEEL'S SEAL LOCKED INTO THE HARMONIC CORE!\n"
            "'A warden's mercy, Captain -- safe, quiet, and final. When the Heart\n"
            "locks, the twin rift in Crateris and across the Pale Drift slams shut\n"
            "forever and Earth is spared. You will not see Sol again, yet both halves\n"
            "of the galaxy will live. NOW STRIKE THE TRUE HEART!'"
        ),
        "SAVING_MY_POWER": (
            "FACTOR KRAG'S CONTROLLED BLEED-OFF LOCKED INTO THE HARMONIC CORE!\n"
            "'Ha! Leave it to a Korrak accountant to turn the Sa-Matra rift into a\n"
            "toll highway! The expanding dark in Crateris halts cold, the pressure\n"
            "valves hiss, and Krag will charge customs on every asteroid -- yet the\n"
            "Pale Door stays open as a working bridge home to Earth! NOW STRIKE THE HEART!'"
        ),
        "STUPID_FOP": (
            "THE STATIC CULT'S LULLABY LOCKED INTO THE HARMONIC CORE!\n"
            "'Zero triumphalism, zero explosions -- pure gentle snow across all three\n"
            "realms. The Crateris breach stills back in Orion, the Amber Graveyard\n"
            "exhales in peace, and Below goes back to sleep beside a whisper-quiet\n"
            "Pale Door. STRIKE THE HEART!'"
        ),
        "SUGGESTION_2": (
            "Second: chart the QuasiSpace portals, unite the Drift's survivors, and\n"
            "gather the Tuning Matrix, Abyssal Siphon, and Fused Harmonic Core."
        ),
        "SO_WHAT": (
            "Fine, so I polished our PR a little! Would you have carried me aboard if\n"
            "I opened with 'Hello, my ancestors drove the Ur-Quan insane for two\n"
            "thousand years'? Besides, that was ancient history -- today I'm helping\n"
            "you keep the whole Pale Drift from going dark!"
        ),
        "OUT_TAKES": (
            "Well, well -- you actually closed the Threshold Heart without blowing up\n"
            "your flagship OR spacing my brass ring, Captain of <% state.sis.getShipName() %>.\n"
            "Don't get sentimental, though: cargo bay three is still drafty, and I\n"
            "expect a window seat on the next voyage."
        ),
    },

    # =========================================================================
    # THE STATIC CULTISTS (Ship Name, Trim 40,000 LY)
    # =========================================================================
    "UMGAH_OVERRIDES": {
        "we_vindicator": "We're <% state.sis.getShipName() %> from Earth -- the crew that shattered the Sa-Matra.",
        "GOOD_FOR_YOU_2": (
            "Every 'peaceful' Arilou, Chmmr, and human talks too loudly! You think\n"
            "you're rescuing the Drift, yet <% state.sis.getShipName() %> is the loudest\n"
            "lighthouse bell on this side of the galaxy! Listen to our Jammer carrier\n"
            "closely before you fire a single shot!"
        ),
        "WHAT_TPET": (
            "KZZZT-- ...you actually decoded the carrier instead of shooting?! Listen\n"
            "then, Captain, and feel your blood go cold. Our Static is NOT sabotage --\n"
            "IT IS A LULLABY! For a full century, our white-noise chord kept the\n"
            "sleepers in Under-Space dreaming quietly in the amber. IT WORKED! Then YOU\n"
            "tore through the Pale Door aboard <% state.sis.getShipName() %> -- and YOU\n"
            "BROKE THE QUIET!"
        ),
        "POST_ZOMBIE_HWLD_HELLO": (
            "KZZZ--! OUR LULLABY DISH JUST BLEW WIDE OPEN! Fine, loud hero -- the\n"
            "intact Veshari Tuning Matrix just ejected into your tractor beam, and\n"
            "Krag's foundry is off our line! Just remember what our last tape showed\n"
            "before it snapped: our static worked for a hundred years... until\n"
            "<% state.sis.getShipName() %> rang through the Pale Door. Bring that\n"
            "Matrix to Cantor Sola -- and pray your loud hull doesn't wake the amber\n"
            "graveyard!"
        ),
    },

    # =========================================================================
    # DRIFT RELAY DRONES (Zero Five Harmonic Anchors)
    # =========================================================================
    "PROBE_OVERRIDES": {
        "THIS_IS_PROBE_2": (
            "THIS IS RELAY DRONE 2418-B. SEEKING LIVING MINDS STILL AWAKE IN THE DRIFT.\n"
            "ARCHIVE FRAGMENT: 'UNDER-SPACE THRESHOLD HEART BREACH DETECTED.'"
        ),
    },
}

# =============================================================================
# v0.23: Echo-Aware Faction Greetings (driven live by state.pd.getEchoComment)
# =============================================================================
WAVE12_DIALOGUE_OVERLAYS["STARBASE_OVERRIDES"].update({
    "NORMAL_HELLO_A": (
        "Welcome back inside, Captain -- wipe the static off your hull plates.\n"
        "<% state.pd.getEchoComment(\"laleel\") %>"
    ),
    "NORMAL_HELLO_B": (
        "Coffee's lukewarm and the cellar floorboards are creaking, Captain.\n"
        "<% state.pd.getEchoComment(\"laleel\") %>"
    ),
})
WAVE12_DIALOGUE_OVERLAYS["MELNORME_OVERRIDES"].update({
    "HELLO_NOW_DOWN_TO_BUSINESS_2": (
        "Back again, Captain? My Bridge-Ship's vaults are open and my ledgers are freshly balanced.\n"
        "<% state.pd.getEchoComment(\"krell\") %>"
    ),
})
WAVE12_DIALOGUE_OVERLAYS["DRUUGE_OVERRIDES"].update({
    "SUBSEQUENT_SPACE_HELLO": (
        "Korrak Dredger on scope! Got salvage, fuel, or 2,500 RU to trade at Korrak Prime?\n"
        "<% state.pd.getEchoComment(\"krag\") %>"
    ),
})
WAVE12_DIALOGUE_OVERLAYS["UTWIG_OVERRIDES"]["NEUTRAL_HOMEWORLD_HELLO_1"] = (
    WAVE12_DIALOGUE_OVERLAYS["UTWIG_OVERRIDES"]["NEUTRAL_HOMEWORLD_HELLO_1"]
    + "\n<% state.pd.getEchoComment(\"veshari\") %>"
)
WAVE12_DIALOGUE_OVERLAYS["SUPOX_OVERRIDES"]["NEUTRAL_HOMEWORLD_HELLO_1"] = (
    WAVE12_DIALOGUE_OVERLAYS["SUPOX_OVERRIDES"]["NEUTRAL_HOMEWORLD_HELLO_1"]
    + "\n<% state.pd.getEchoComment(\"mycelid\") %>"
)
WAVE12_DIALOGUE_OVERLAYS["ORZ_OVERRIDES"].update({
    "NEUTRAL_SPACE_HELLO_1": (
        "Hello extremely, <% state.sis.getShipName() %>! You make such bright static against the *Quiet*!\n"
        "<% state.pd.getEchoComment(\"orz\") %>"
    ),
})
WAVE12_DIALOGUE_OVERLAYS["UMGAH_OVERRIDES"].update({
    "HWLD_PRE_ZOMBIE_HELLO_1": (
        "KZZZT-WHOA!! Tune the dial, brothers -- a human broke through the Pale Drift fog!\n"
        "<% state.pd.getEchoComment(\"static\") %>"
    ),
})
WAVE12_DIALOGUE_OVERLAYS["URQUAN_OVERRIDES"].update({
    "SUBSEQUENT_HELLO_1": (
        "The Iron Penitents hold the Threshold Watch. State your purpose or yield, human.\n"
        "<% state.pd.getEchoComment(\"penitent\") %>"
    ),
})
WAVE12_DIALOGUE_OVERLAYS["ARILOU_OVERRIDES"].update({
    "FRIENDLY_SPACE_HELLO_1": (
        "Ah, our bright star-farer! Even in the deep Pale Drift your ship hums with stubborn life.\n"
        "<% state.pd.getEchoComment(\"default\") %>"
    ),
})

# =============================================================================
# v0.26: Canon Sweep II — Zero legacy Anchor Proof / Chime Sphere / Stillness Ward /
# fatigue-storm / stranded humans leftovers + Penitent Taalo Stone Blockade Rewrite
# =============================================================================
WAVE12_DIALOGUE_OVERLAYS["COMMANDER_OVERRIDES"].update({
    "THE_WHAT_FROM_WHERE": (
        "Easy, Captain -- <% state.sis.getShipName() %> made it through the Crateris rift in one piece!\n"
        "Dock at The Lantern as soon as you're ready; our Arilou drydock bays will patch your hull\n"
        "and fit our Drift Refinery so mined minerals keep your HyperSpace tanks full."
    ),
    "i_lied": (
        "All right -- we're not an Arilou patrol vessel. Just an Orion flagship dragged through the rift."
    ),
})

WAVE12_DIALOGUE_OVERLAYS["STARBASE_OVERRIDES"].update({
    "STARBASE_BULLETIN_18": (
        "Captain, something eerie just brushed the Lantern's sensor deck.\n"
        "Six of our most sensitive Drift navigators collapsed at the same instant, whispering\n"
        "that another frontier star just went quiet. Watch your rift strain out there."
    ),
    "STARBASE_BULLETIN_28": (
        "Captain, I have verified cargo-dock logs showing crew transfers to the Korrak Syndicate.\n"
        "I don't care how badly we need Precursor salvage -- we do NOT trade living volunteers for ore!\n"
        "The Lantern runs on credits and minerals, never crew."
    ),
    "ABOUT_SPHERE": (
        "SUBJECT: Quartz Tuning Node. DATA: A singing orb of Precursor rose-quartz\n"
        "vibrating at a clean harmonic interval. Valuable to the Veshari for calibrating their Tuning Matrix."
    ),
    "ABOUT_HELIX": (
        "SUBJECT: Harmonic Conduit. DATA: A braided sapphire cylinder whose resonant\n"
        "fluid harmonizes smoothly with Precursor keel alloy."
    ),
    "ABOUT_SPINDLE": (
        "SUBJECT: Phase Prism. DATA: A Precursor quartz prism that refracts\n"
        "QuasiSpace carrier waves into shimmering bands for deep-rim navigation."
    ),
    "ABOUT_ARTIFACT_3": (
        "SUBJECT: Korrak 'Glowing Salvage Rod'.\n"
        "DATA: Emits a dramatic cyan pulse courtesy of two standard lantern cells\n"
        "taped inside a pipe. Pure Korrak Prime tourist junk."
    ),
    "MUST_ELIMINATE_URQUAN_GUARDS": (
        "The Threshold cordon is held by guilt-ridden Iron Penitents who swear no outsider\n"
        "may pass without living proof that the Taalo still endure -- the Taalo Resonance Stone.\n"
        "Without it, you will either have to quiet your hull below Echo 3 and slip past their watch,\n"
        "or fight your way straight through their Anchorite dreadnoughts."
    ),
})

WAVE12_DIALOGUE_OVERLAYS["MELNORME_OVERRIDES"].update({
    "NO_FREE_LUNCH": (
        "Oh, Captain -- I have a ledger here that would make Caretaker Laleel's eyelids twitch!\n"
        "Star coordinates, buried Precursor chassis schematics, and deep-rim survey charts --\n"
        "all yours once you bring fresh bio-data or rare world coordinates to balance the books."
    ),
    "BUY_INFO_INTRO": (
        "My Deep-Rim Directorate archives span centuries of quiet observation across this frontier,\n"
        "and my probe drones have been mapping the Pale Drift long before your rift cracked open.\n"
        "Care to spend some Credits on hard-won intelligence?"
    ),
})

WAVE12_DIALOGUE_OVERLAYS["UTWIG_OVERRIDES"].update({
    "HOPE_KILL_EACH_OTHER": (
        "While our Resonators keep the Stillness Void-Shards tangled with the Iron Penitents,\n"
        "use the breathing room to awaken the Lattice Architects and prepare for the plunge Below!"
    ),
})

WAVE12_DIALOGUE_OVERLAYS["DRUUGE_OVERRIDES"].update({
    "OK_REGULAR_DEAL": (
        "Fair enough, fair enough! No hard feelings on the Korrak trading floor.\n"
        "When you realize you need that Veshari Tuning Matrix node, our smelters never close!"
    ),
    "way": "Deal! Wire the trade balance from our Lantern ledger -- hand over the Tuning Node.",
    "OK_HERES_SPHERE": (
        "BOOM!! Now THAT is how proper business gets done in the Pale Drift!\n"
        "One genuine Precursor Tuning Node, crated in asbestos foam, heading straight to your hold!"
    ),
    "whats_the_sphere_again": "Remind me what makes that Precursor Tuning Node worth the trade.",
    "WE_SELL_FOR_CREW": (
        "For the Precursor Tuning Node we take a clean transfer from your Lantern ledger -- zero crew lost!\n"
        "Bring salvage or credits whenever you want it, Syndicate promise!"
    ),
    "YOUR_LOSS": (
        "Easy, easy! Put the phasers away, Captain -- those old furnace-contract jokes are strictly vintage!\n"
        "Since the Lantern opened trade lanes, we deal strictly in credits and ore."
    ),
    "HAVE_SPHERE": (
        "The genuine Veshari Tuning Node! Singing rose-quartz Precursor crystal!\n"
        "Yours cleanly on the Lantern ledger -- no crew contracts, pure salvage commerce!"
    ),
})

WAVE12_DIALOGUE_OVERLAYS["SYREEN_OVERRIDES"].update({
    "disease": (
        "Careful, Vance -- when the Faraday lamps flicker like that, the whole chamber hums with Under-Space."
    ),
})

WAVE12_DIALOGUE_OVERLAYS["URQUAN_OVERRIDES"].update({
    "SUBSEQUENT_URQUAN_WAKE_UP": (
        "...Again your vessel approaches the Iron Penitent cordon without proof that the Taalo still live!\n"
        "For twenty thousand Earth years we have stood vigil over the Frozen Ark in penance for our kin's\n"
        "greatest sin. Present the Taalo Resonance Stone, withdraw on silent engines -- or answer our lances."
    ),
    "NO_UH_OH": (
        "Is human chatter so careless that it forgets a twenty-thousand-year oath?\n"
        "BRING LIVING PROOF OF THE TAALO -- OR TURN BACK BEFORE OUR ANCHORITES OPEN FIRE!"
    ),
    "NOPE": (
        "A Warden does not lower his lance for empty promises.\n"
        "Show us the Taalo Resonance Stone as living proof our old friends endured --\n"
        "otherwise only silence or battle awaits at this line."
    ),
    "DISOBEDIENCE_PUNISHED": (
        "Your crew shall be spared -- they merely obeyed their helm.\n"
        "Yet a loud warship that forces our cordon without proof of the living Taalo\n"
        "must face the Iron Penitents in combat!"
    ),
    "URQUAN_STORY": (
        "Before the Doctrinal Conflict tore our kin apart in the Orion Arm, our expedition traced a\n"
        "Precursor distress signal across the Pale Door -- carrying twenty thousand years of shame\n"
        "for the Taalo who died shielding us from the Dnyarri. Here we swore the Path of the Anchor:\n"
        "to guard the frozen Threshold against the Stillness until the day we might earn forgiveness."
    ),
})

WAVE12_DIALOGUE_OVERLAYS["ORZ_OVERRIDES"].update({
    "hostile_2": "Cut the gibberish, Orz. Tell us where the Taalo Resonance Stone is or stand aside.",
    "ANGRY_TAALO_HELLO_2": (
        "Again the *silly cows* poking around the *sleeping stone-minds*! No more words -- leave!"
    ),
    "demand_to_land": "Stand aside, Orz -- we're landing on this world to commune with the sleeping Taalo.",
    "FRIENDLY_PLACE": (
        "Down beneath those craters sleeps a living *stone-mind* with a *Taalo Resonance Stone* --\n"
        "built by the old friends who fled *Below* when the heavy doors groaned shut!"
    ),
    "may_we_land": "Would you mind if we sent a lander down to study the Taalo Resonance Stone?",
})

WAVE12_DIALOGUE_OVERLAYS["CHMMR_OVERRIDES"].update({
    "HYBRID_PROCESS": (
        "WE ARE THE LATTICE ARCHITECTS -- ANCIENT CRYSTALLINE CARETAKERS LEFT BEHIND BY THE PRECURSORS\n"
        "TO MAINTAIN THE QUASISPACE BEACONS AND GUIDE WORTHY VESSELS TOWARD UNDER-SPACE."
    ),
    "NEED_DISTRACTION": (
        "HOWEVER, YOU STILL NEED PROTECTION AGAINST THE THRESHOLD CORDON AND BELOW'S WHISPER.\n"
        "OBTAIN THE TAALO RESONANCE STONE AT ETA EPHEMERIS -- OR QUIET YOUR HULL TO SLIP PAST THE WATCH."
    ),
    "PSYCHIC_WEAPONRY": (
        "RECOVER THE TAALO RESONANCE STONE AT <% comm.getStarName(\"Eta Ephemeris\", \"taalo protector\") %> --\n"
        "OR AID ARCHIVIST VANCE AT <% comm.getStarName(\"Threshold Key\", \"syreen\") %> TO FORGE THE ABYSSAL SIPHON."
    ),
})

WAVE12_DIALOGUE_OVERLAYS["TALKINGPET_OVERRIDES"].update({
    "CANT_COMPEL": (
        "WHAT?! My compulsion chord bounced straight off <% state.sis.getShipName() %>'s bridge?!\n"
        "You carry the TAALO RESONANCE STONE -- that stubborn stone-mind shield!!"
    ),
    "LETS_MAKE_A_DEAL": (
        "Ah... greetings again, extraordinarily well-shielded Captain of <% state.sis.getShipName() %>!\n"
        "Since your Taalo Resonance Stone shrugs off my whispers, let us talk trade instead."
    ),
    "COMING_ABOARD": (
        "No tricks, Captain -- your Taalo Resonance Stone makes mind-bending you impossible anyway!\n"
        "What an improbable alliance we are."
    ),
    "TRUST": (
        "Because trust isn't required when our survival is wired to the same hull, Captain!\n"
        "Your Taalo Resonance Stone already shields your bridge -- I'm strictly along to translate."
    ),
    "DONT_KILL": (
        "Wait a second... HAHAHAHA!! Look at your bridge telemetry --\n"
        "YOUR TAALO RESONANCE STONE ISN'T EVEN WIRED INTO YOUR BRIDGE RELAYS YET!!"
    ),
    "GENERAL_INFO_ONBOARD_7": (
        "I am bored out of my faceted core down here. Send two ensigns down without their\n"
        "Taalo Stone dampeners so I can make them juggle wrenches -- no? Spoilsport."
    ),
    "HELLO_AS_DEVICE_1": (
        "Captain, that humming Taalo Resonance Stone on your hull is giving my crystal core a splitting migraine.\n"
        "Turn the dampener down a notch before we talk!"
    ),
})


def normalize_ship_and_captain_refs(text: str) -> str:
    """Replace any lingering hardcoded 'Vanguard' / 'Vanguard Mk II' or 'Captain Reyes'
    references outside <% ... %> Lua calls with <% state.sis.getShipName() %> / Captain.
    """
    parts = re.split(r"(<%.*?%>)", text, flags=re.S)
    out = []
    for part in parts:
        if part.startswith("<%") and part.endswith("%>"):
            out.append(part)
            continue
        p = part
        # Possessives first (avoid "the <% state.sis.getShipName() %>'s" -> clean "<% state.sis.getShipName() %>'s")
        p = re.sub(
            r"\b(?:the|your|our)\s+Vanguard(?:\s+Mk\s*II)?'s\b",
            "<% state.sis.getShipName() %>'s",
            p,
            flags=re.I,
        )
        p = re.sub(
            r"\bVanguard(?:\s+Mk\s*II)?'s\b",
            "<% state.sis.getShipName() %>'s",
            p,
            flags=re.I,
        )
        # Bare or preceded by "the" / "your" -> clean dynamic flagship name
        p = re.sub(
            r"\bthe\s+Vanguard(?:\s+Mk\s*II)?\b",
            "<% state.sis.getShipName() %>",
            p,
            flags=re.I,
        )
        p = re.sub(
            r"\bVanguard(?:\s+Mk\s*II)?\b",
            "<% state.sis.getShipName() %>",
            p,
            flags=re.I,
        )
        # Never hardcode default captain surname "Captain Reyes" in voice/dialogue text
        p = re.sub(r"\bCaptain\s+Reyes\b", "Captain", p)
        p = re.sub(r"\bMirror\s+Reyes\b", "Mirror", p)
        out.append(p)
    return "".join(out)
