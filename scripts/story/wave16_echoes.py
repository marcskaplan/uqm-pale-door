# -*- coding: utf-8 -*-
"""Pale Drift v0.28 ("Echoes of the Frontier") — Deepened Endgame Voices,
5 Multi-Planet Lore Trail Payoffs, and Living Frontier Encounters (Hollowed & Kesh).

1. Deepens the 3 thin endgame voices in the .txt comm packs:
   - Archon Vael-Orr (pkunk.txt): ~779w -> ~2,300w+
   - Stone-Speaker Korrath (slylandro.txt): ~843w -> ~1,950w+
   - The Tally (probe.txt): ~785w -> ~1,800w+
2. Supplies every Neural AI voice clip for v0.28 interactive dialogue branches,
   all 5 Lore Trail payoffs, and The Hollowed / Kesh Salvage Clans encounters.
"""

WAVE16_DIALOGUE_OVERLAYS = {
    # =========================================================================
    # 1. ARCHON VAEL-ORR — THE LAST LIVING PRECURSOR (base/comm/pkunk/pkunk.txt)
    # =========================================================================
    "PKUNK_OVERRIDES": {
        "FRIENDLY_HOMEWORLD_HELLO_2": (
            "Your golden keel steadies the dust in my chamber, Captain of <% state.sis.getShipName() %>. "
            "For two hundred and fifty thousand years the only sound down here was amber creaking "
            "against the hinges of the Pale Door and the slow tide of the Stillness breathing under "
            "the floor. Having a living captain drop anchor beside my lantern feels like somebody "
            "finally cracked open a shuttered attic window."
        ),
        "FRIENDLY_HOMEWORLD_HELLO_3": (
            "Even my oldest bronze astrolabe turns faster when <% state.sis.getShipName() %> enters "
            "orbit around the Amber Sanctuary. My engineer Orin used to joke that our starships were "
            "stubborn dogs -- give them a captain who listens instead of barking orders, and they will "
            "walk through pitch-black water without losing the scent of home."
        ),
        "FRIENDLY_HOMEWORLD_HELLO_4": (
            "Welcome back to 500.0 by 540.0, Captain. Up in TrueSpace, empires write myths about the "
            "Precursors in gilded marble; down here in Under-Space, I still remember how Survey Corps 7 "
            "argued over cracked ceramic cups and lukewarm rations while bolting the first counterweights "
            "into the sky. Sit a moment before you steer for the True Threshold Heart."
        ),
        "ABOUT_US": (
            "What were we, truly, before the galaxy turned us into statues? We were builders with "
            "terrible foresight and stubborn consciences. When our deep-bore surveyors pierced beneath "
            "QuasiSpace and woke the Stillness, the High Council debated evacuating to another spiral arm. "
            "Instead, Survey Corps 7 volunteered to stay inside the lock. We planted Rainbow, Diamond, "
            "and Obsidian worlds along the outer shell as harmonic weights, sealed the Pale Door from the "
            "inside, and took turns standing watch until only I remained awake."
        ),
        "OK_ELABORATE_CULTURE": (
            "You ask how I stayed sane across a quarter-million years of amber dusk? I kept small "
            "habits. Every thousand orbits I recalibrated the three counterweights by hand. Every ten "
            "thousand I recited the names of Survey Corps 7 aloud so the Stillness could not peel them "
            "off my tongue -- Orin, Tala, Vesh, Senn, and twenty-eight others who folded into the amber "
            "walls around this sanctuary. Whenever a reckless Arilou skiff drifted too deep and froze "
            "in the Graveyard, I angled my lantern so their hull-plates would catch warm light."
        ),
        "ABOUT_YEHAT": (
            "The Arilou at The Lantern meant well when they claimed the upper threshold fifty thousand "
            "Earth years ago, yet they behaved like caretakers who locked a cellar door and hid the key "
            "from their own apprentices. By contrast, your Living Taalo friends at Eta Ephemeris never "
            "forgot how to listen to living stone. When Stone-Speaker Korrath and Warden Kael's Iron "
            "Penitents lay down twenty thousand years of grief, the resonance reaches all the way down "
            "here -- even the amber walls hum a semitone warmer."
        ),
        "FORTUNE_IS_1": (
            "Before you approach the True Threshold Heart at 500.0 by 615.0, remember what the Stillness "
            "actually fears. It does not fear megaton cannons; loud weapons only help it find your keel "
            "in the dark. It fears stubborn, ordinary remembrance -- a song kept for a darkened world, "
            "a child's folded letter, a debt forgiven across millennia. Carry that weight with you."
        ),
        "FORTUNE_IS_2": (
            "My engineer Orin swore that any species brave enough to rebuild a shattered Precursor keel "
            "after surviving the Sa-Matra would also be foolish enough to knock on our cellar door. "
            "I owe him a mug of warm copper-leaf tea in whatever quiet sky comes next -- he won that bet "
            "by two hundred and fifty thousand years."
        ),
        "FORTUNE_IS_3": (
            "Look closely at the three Abyssal Tethers when you shatter them, Captain. They are not "
            "merely locks -- they are scars where the Stillness pressed its palms against our old "
            "bulkheads. Alpha darts through phase-cracks, Beta drags ships into a cold gravity well, "
            "and Gamma wraps itself in harmonic ice until a twin frequency cracks its shell."
        ),
        "FORTUNE_IS_4": (
            "If you leave me behind under Laleel's Seal, Krag's Bleed-Off, or the Static Lullaby, do "
            "not carry guilt for my sake. I chose this watch willingly. Yet if you bring the united "
            "Accord -- healed Taalo and Ur-Quan, reconciled Mirror wingman, and a frontier still bright "
            "with living voices -- then I will gladly step beside you into ordinary blue starlight again."
        ),
        "GENERAL_INFO_SPACE_1": (
            "Every time a frontier star dims into frost, a faint cold draft slips down the hinge into "
            "my sanctuary. When you record a darkened star's Requiem and carry it to Cunning's Mycelid "
            "Canopy, that draft warms by a single degree. Even down here, kindness leaves a measurable "
            "footprint in the dark."
        ),
        "GENERAL_INFO_SPACE_2": (
            "Have you met the Hollowed hiding inside the dimmed systems, Captain? Or the Kesh salvage "
            "clans picking brass plates off quiet wrecks? Even in the coldest shadows of the Drift, "
            "living folk keep bargaining, whispering, and lighting tiny stoves. That stubbornness is "
            "the only reason the Stillness has never swallowed the whole frontier."
        ),
        "GENERAL_INFO_SPACE_3": (
            "When I first felt <% state.sis.getShipName() %> snap through the Pale Door five Earth years "
            "after the Sa-Matra fell, I feared the outer lock had broken completely. Instead, I watched "
            "you repair friendships we did not even know existed when we closed the Door. You have done "
            "more with one salvaged keel than our High Council managed with a hundred dreadnoughts."
        ),
        "GENERAL_INFO_SPACE_4": (
            "Before you sing the final chord at the True Threshold Heart, tell me what note you want "
            "me to weave into the hinge: a note of remembrance for every darkened world, an honest "
            "apology for the vault my people broke open, or a quiet promise that the living will keep "
            "tending the lamps long after both of us are gone."
        ),
        "WAR_GOES_1": (
            "The Stillness is not an empire with admirals and supply lines, Captain. It is an ancient "
            "appetite for quiet -- the pressure of unremembered space trying to flatten every melody "
            "back into white silence. That is why your Echo matters so deeply: shout at the dark and "
            "it rushes toward your voice; walk gently and it drifts right past your hull."
        ),
        "WAR_GOES_2": (
            "I felt the exact instant your Mirror self tore loose from your wake above Alpha Plumbline. "
            "All your haste, all your terror of failing Earth twice, crystallized into a second keel "
            "six cycles ahead of you. When you lowered your weapons and invited them to fly beside you "
            "as a wingman, you solved a paradox my finest mathematicians declared unsolvable."
        ),
        "WAR_GOES_3": (
            "Even the Veshari Bell-Spire and the Concord of Five Lamps were built on top of our old "
            "survey pylons, though five thousand years of tariffs and liturgy disguised the blueprints. "
            "Every race in the Stillness Frontier is living inside the scaffolding Survey Corps 7 left "
            "behind -- and making it warmer than we ever did."
        ),
        "WAR_GOES_4": (
            "The Amber Graveyard holds ships older than Earth's oceans, frozen mid-turn where they tried "
            "to haul us out. Tell Caretaker Laleel when you return to The Lantern that I bear the Arilou "
            "no anger for sealing the upper hatch. Sometimes the bravest thing a watchman can do is "
            "admit the cellar is too deep to climb alone."
        ),
    },

    # =========================================================================
    # 2. STONE-SPEAKER KORRATH — LIVING TAALO ENCLAVE (base/comm/slylandro/slylandro.txt)
    # =========================================================================
    "SLYLANDRO_OVERRIDES": {
        "HELLO_3": (
            "The deep rock sings today, Captain of <% state.sis.getShipName() %>! Even through ten "
            "kilometers of basalt and crystal, our Enclave heard Warden Kael's Iron Penitents drop "
            "their siege-shields and sound the old green-armored greeting chime. Twenty thousand Earth "
            "years of lonely silence between Taalo and Ur-Quan ended in a single heartbeat!"
        ),
        "HELLO_4": (
            "Our crystal kilns burn gold-green in your honor, friend of stone and starlight. Since the "
            "Reunion, Warden Kael's dreadnoughts have begun relaying our harmonic hymns to every watch "
            "post along the frontier. Come listen with us whenever your keel needs quiet counsel."
        ),
        "TERRIBLY_EXCITING": (
            "Do not marvel that we speak so calmly of twenty millennia, Captain. Silicon memories do not "
            "fray the way wet flesh forgets; we still recall the exact resonance of Ur-Quan hull-plates "
            "warmed by a young sun before the Dnyarri shadow ever fell across the Sentient Milieu. "
            "Holding on to a friend's true name across dark ages is what stone is built to do."
        ),
        "ABOUT_HOME": (
            "Our Frozen Ark at Eta Ephemeris is no palace -- it is the last kiln-ship our elders lifted "
            "before the Milieu burned. We wedged its hull into a basalt mantle beneath a crystalline "
            "refraction dome, slowed our metabolic hum to one breath per season, and waited for a sky "
            "where neither psychic chains nor dimensional frost could reach our children."
        ),
        "ABOUT_CULTURE": (
            "Among the Taalo, a gift is never finished until it is passed onward. When we sang beside "
            "the Precursors quarter of a million years ago, they taught us how to braid harmonic shields "
            "into raw quartz; we taught them how to listen to a planet's mantle before drilling into it. "
            "Had their High Council heeded our patience, perhaps the Stillness beneath QuasiSpace would "
            "still be sleeping."
        ),
        "ALL_WE_KNOW": (
            "Before Archon Vael-Orr sealed the Amber Sanctuary at 500.0 by 540.0, he left one final "
            "tuning crystal with our ancestors and asked us to listen for a salvaged Precursor keel "
            "piloted by mortal hands. For two hundred and fifty thousand years that stone sat cold on "
            "our altar -- until <% state.sis.getShipName() %> dropped out of orbit above Eta Ephemeris "
            "and made every crystal chime in unison."
        ),
        "MET_TAALO_THEY_ARE_FROM": (
            "Yes, the ancient Sentient Milieu -- a hundred worlds of silicon, carbon, and song, where "
            "Ur-Quan scouts once raced Taalo crystal-barges between blue giants for nothing more than "
            "bragging rights and polished geodes. When the Dnyarri broke our brothers' minds, our "
            "last council voted unanimously to forgive the Ur-Quan before the first dreadnought even "
            "opened fire. It has taken twenty thousand years to deliver that letter in person."
        ),
        "VISITORS": (
            "In all our centuries behind the crystal veil, only three outsiders ever lingered at our "
            "horizon: the Orz, who danced playfully around our shield and called us heavy dancers; "
            "a scarred future reflection of <% state.sis.getShipName() %> that wept static and vanished "
            "toward Alpha Plumbline; and now you, carrying warm breath and unbroken resolve."
        ),
        "LONG_AGO": (
            "Five thousand years back, the Concord of Five Lamps mistook the stray hum leaking from "
            "our buried Ark for a natural mineral vein and built their bronze listening beacons to "
            "match its pitch. Even Cantor Sola's Veshari bells ring in a distant cousin of our Taalo "
            "lullaby -- proof that good music outlives every border drawn on a star chart."
        ),
        "OK_EARTH": (
            "Earth! A small blue ocean world whose people stood beside the Ur-Quan's victims, shattered "
            "the Sa-Matra, and still chose mercy when you reached the Stillness Frontier. Tell your "
            "homeworld, when the Pale Door opens cleanly, that the Living Taalo remember the humans "
            "who gave us back our oldest friends."
        ),
        "OK_EXPLORE": (
            "We feel the darkened frontier stars even inside our vault -- twelve cold pinpricks where "
            "sunlight went quiet. Carry our Resonance Stone softly when you visit those hushed worlds, "
            "and if you meet the Hollowed hiding beneath dimmed skies, tell them the stone-speakers "
            "know how hard it is to stay silent just to survive."
        ),
        "MAYBE_INTERESTED": (
            "Take heart, Captain: the Taalo Resonance Stone aboard <% state.sis.getShipName() %> does "
            "more than hush your reactor by two full Echo levels. It carries the signature of a people "
            "who refused to turn bitter in the dark. Against the Stillness -- and against your own "
            "frightened Mirror self -- that calm frequency is stronger than any nova cannon."
        ),
    },

    # =========================================================================
    # 3. THE TALLY — CONCORD ACOUSTIC AUDITORS (base/comm/probe/probe.txt)
    # =========================================================================
    "PROBE_OVERRIDES": {
        "NOMINAL_FUNCTION_3": (
            "CONCORD ARCHIVE FOOTNOTE 118-A: FIVE THOUSAND YEARS AGO, FIVE LAMPS LIT THE OUTER DRIFT "
            "-- BRAIDSTAR, CHIMEHEART, WATCHFIRE, BEACONIS, AND THE CENTRAL ARCHIVE. WHEN THE TARIFF "
            "SCHISM SPLIT THE VESHARI BELL-SPIRE FROM THE KORRAK SYNDICATE, OUR BRASS BEADS REFUSED "
            "TO PICK SIDES AND KEPT AUDITING EVERYBODY EQUALLY."
        ),
        "NOMINAL_FUNCTION_4": (
            "MECHANICAL DIAGNOSTIC COMPLETE: ZERO QUANTUM PRISMS, ZERO PSYCHIC FILTERS, ZERO DRIFT. "
            "FOUR HUNDRED POLISHED BRONZE ABACUS RODS CLICKING AT NINETY-NINE-POINT-NINE-EIGHT PERCENT "
            "ACCURACY -- FOUR HUNDREDTHS OF A PERCENT CLEANER THAN THE LATTICE ARCHITECTS' SPIRE!"
        ),
        "THIS_IS_PROBE_1": (
            "DESIGNATION: TALLY ACOUSTIC AUDITOR, CONCORD OF FIVE LAMPS MARITIME DIVISION. MISSION: "
            "MEASURE REACTOR DECIBELS, COLLECT BRONZE CHARTER STAMPS, AND PREVENT LOUD STARSHIPS FROM "
            "WAKING THE STILLNESS BENEATH QUASISPACE."
        ),
        "THIS_IS_PROBE_2": (
            "PATROL LEDGER UPDATE: OUR BEADS LOGGED KESH SALVAGE RAIDERS STRIPPING BLACK BOXES FROM "
            "DIMMED FRONTIER STARS. AUDIT PENALTY ASSESSED AGAINST SALVAGE CAPTAIN RASK: TWELVE "
            "THOUSAND RU PLUS ONE VERY STERN BRASS CITATION."
        ),
        "THIS_IS_PROBE_3": (
            "SPECIAL CENSUS CATEGORY 'THE HOLLOWED': BORDER FAMILIES WHO POWERED DOWN THEIR REACTORS "
            "DURING THE FIRST HUSH THREE CENTURIES AGO AND SURVIVED INSIDE FROST-DIMMED SYSTEMS. "
            "CONCORD LAW EXEMPTS WHISPERING REFUGEES FROM ALL HARBOR TARIFFS IN PERPETUITY."
        ),
        "PEACEFUL_MISSION_1": (
            "CONCORD TRANSIT BEACON ADVISORY: ANY CAPTAIN WHO RECOVERS ALL FOUR LAMPS OF THE CONCORD "
            "LORE TRAIL OR PRESENTS A VERIFIED BRONZE CHARTER QUALIFIES FOR OUR FIVE-THOUSAND-YEAR "
            "GOOD-CITIZEN REBATE -- ONE THOUSAND TWO HUNDRED RU AND ONE-POINT RIFT-STRAIN RELIEF!"
        ),
        "PROGRAMMED_TO_DEFEND_1": (
            "WARNING: EXCESSIVE PRECURSOR HARMONIC OUTPUT DETECTED! UNLICENSED LOUD HULLS DRAW "
            "STILLNESS HUNTERS INTO TRUE SPACE. LOWER YOUR ECHO TO THREE OR PRESENT CONCORD CREDENTIALS "
            "BEFORE COMPULSORY ACOUSTIC MUFFLING COMMENCES!"
        ),
        "PROGRAMMED_TO_DEFEND_2": (
            "OUR COMPULSORY MUFFLING ARCS ARE CALIBRATED BY FIVE-MILLENNIA CONCORD SAFETY CODES! "
            "RESISTANCE ADDS A SEVENTEEN-PERCENT OBSTRUCTION SURCHARGE TO YOUR HARBOR DOCKET!"
        ),
        "PROGRAMMED_TO_DEFEND_3": (
            "IF YOU HAVE NO CHARTER AND REFUSE THE FOUR-HUNDRED-RU DECIBEL TARIFF, OUR BRASS CHASSIS "
            "IS LEGALLY OBLIGATED TO TRIM YOUR WEAPON CAPACITORS DOWN TO LIBRARY VOLUME!"
        ),
        "PROGRAMMED_TO_DEFEND_4": (
            "NOTE: THE TALLY BEARS ZERO PERSONAL ANIMOSITY TOWARD CAPTAINS FROM BEYOND THE PALE DOOR. "
            "IT IS SIMPLY IMPROPER TO SHOUT IN A LIBRARY WHEN SOMETHING HUNGRY SLEEPS UNDER THE FLOOR."
        ),
        "PEACEFUL_MISSION_2": (
            "CONCORD PUBLIC SERVICE BULLETIN: IF YOU ARE BROKERING PEACE BETWEEN FACTOR KRAG'S "
            "SYNDICATE AND CANTOR SOLA'S BELL-SPIRE, PRESENT ALL FOUR FIVE-LAMP ARCHIVE LOGS TO BOTH "
            "OFFICES. OUR BEADS WOULD LOVE TO CLOSE AUDIT CASE 44-B BEFORE MILLENNIUM SIX!"
        ),
        "PEACEFUL_MISSION_3": (
            "TALLY NAVIGATION TIP: DIMMED STARS ARE NOT EMPTY GRAVES. SOME SHELTER THE HOLLOWED, "
            "OTHERS HIDE KESH SCAVENGER CRUISERS, AND EVERY SINGLE ONE HOLDS A BLACK-BOX REQUIEM "
            "WORTH CARRYING TO CUNNING'S MYCELID CANOPY."
        ),
        "PEACEFUL_MISSION_4": (
            "FUN CONCORD STATISTIC: OVER FIVE THOUSAND YEARS, EXACTLY ONE HUNDRED AND TWELVE CAPTAINS "
            "TRIED TO BRIBE A TALLY AUDITOR WITH SPATHI SNACKS. ALL ONE HUNDRED AND TWELVE RECEIVED "
            "STAMPED RECEIPTS FOR UNSANCTIONED CRUMB EMISSIONS."
        ),
        "GOODBYE_1": (
            "FAIR TRANSIT, AUTHORIZED CAPTAIN! KEEP YOUR REACTOR HUMMING BELOW DECIBEL CEILING THREE "
            "WHEN CROSSING DIMMED SECTORS, AND THE TALLY WILL COUNT YOUR SHIP AMONG THE BRIGHT LAMPS."
        ),
        "GOODBYE_2": (
            "AUDIT DOCKET SEALED IN WARM BRASS! MAY YOUR CHRONOMETERS STAY STEADY AND YOUR CARGO BAYS "
            "NEVER ATTRACT AN UNSCHEDULED STILLNESS HUNTER ALONG THE OUTER RIM."
        ),
        "GOODBYE_3": (
            "CLICKING ABACUS FAREWELL! SHOULD YOU PASS EPSILON MOTESONG, GIVE OUR COUSIN OBELISK A "
            "FRIENDLY TAP -- IT STILL ENJOYS OUTSCORING THE LATTICE ARCHITECTS BY FOUR HUNDREDTHS OF A PERCENT."
        ),
        "GOODBYE_4": (
            "REMEMBER THE FIVE LAMPS, CAPTAIN: EVERY BRIGHT STAR COUNTS, EVERY QUIET GRAVE COUNTS, "
            "AND EVEN A FIVE-THOUSAND-YEAR-OLD AUDITOR APPLAUDS A VESSEL THAT LEAVES THE DRIFT KINDER."
        ),
    },
}

# =============================================================================
# ALL v0.28 INTERACTIVE NEURAL AI VOICE CLIPS (base/comm/pd15/*.ogg)
# Each entry: (voice_race_slug, clip_filename, spoken_text)
# =============================================================================
PD16_INTERACTIVE_CLIPS = [
    # --- Archon Vael-Orr: Surface-World Reflections (3 choices) ---
    (
        "pkunk",
        "vaelorr_refl_open.ogg",
        "Before we weigh ancient locks and hinges, tell me one small, ordinary thing from the bright side of the Pale Door, Captain. Quarter of a million years in amber makes a watchman hungry for living news.",
    ),
    (
        "pkunk",
        "vaelorr_refl_rain.ogg",
        "Warm emerald rain drumming across Cunning's thawed moss-terraces? Oh, Captain -- I had almost forgotten the smell of wet soil after frost breaks! Even the amber walls around this sanctuary seemed to lean closer to hear that. Thank you for bringing weather down into the dark.",
    ),
    (
        "pkunk",
        "vaelorr_refl_music.ogg",
        "Veshari bronze bells answering Mycelid rhymes while Spathi scouts hum nervous marching songs? Haha! Then the Stillness has already lost its dearest argument. No cold quiet can erase a frontier that refuses to stop singing in four different keys at once.",
    ),
    (
        "pkunk",
        "vaelorr_refl_courage.ogg",
        "Ordinary crews patching cracked hulls with salvaged wire, sharing fuel with strangers, and keeping small lamps lit in dimmed space? That is braver than anything our High Council ever carved into marble. Survey Corps 7 would have stood and applauded every soul in this Drift.",
    ),
    # --- Archon Vael-Orr: Shaping the Final Stillness Chord (3 choices) ---
    (
        "pkunk",
        "vaelorr_chord_open.ogg",
        "When we re-seat the hinge at the True Threshold Heart, our two Precursor keels must sing one shared chord into the lock. What final note shall we bind into the Pale Door forever, Captain?",
    ),
    (
        "pkunk",
        "vaelorr_chord_rem.ogg",
        "A Chord of Remembrance -- every dimmed star, every lost skiff in the Amber Graveyard, and every Requiem carried home braided into the hinge so nothing is ever erased again. I will hold that harmony beside your keel when you reach 500.0 by 615.0.",
    ),
    (
        "pkunk",
        "vaelorr_chord_apol.ogg",
        "An honest Chord of Apology -- admitting without pride that our builders dug too deep and left younger peoples to mend the roof. Truth rings cleaner through bronze than boasting ever did. I will sing that confession with you at the Heart.",
    ),
    (
        "pkunk",
        "vaelorr_chord_prom.ogg",
        "A Quiet Promise -- not a grand monument, just a steady vow that the living will tend the lamps and listen before they drill. My engineer Orin would have loved that note most of all. Our hinge is tuned, Captain.",
    ),
    # --- Archon Vael-Orr: Trail 2 Payoff (Precursor Surveyor's Diary / Field Engineer Orin) ---
    (
        "pkunk",
        "vaelorr_trail2_orin.ogg",
        "Wait -- those four logs are Field Engineer Orin's hand! My stubborn, tea-stained chief surveyor hid his diaries across Gamma Aegis, Longreach, Motesong, and Theta Threshold before we stepped down into the amber! He really wrote that he bet me a copper kettle somebody would come knocking... Oh, Captain, take 2,500 RU from my survey vault and my deepest gratitude. You just brought my oldest friend's voice back through two hundred and fifty thousand years.",
    ),
    # --- Archon Vael-Orr: Trail 4 Delivery (Hollowed Child's Letters) ---
    (
        "pkunk",
        "vaelorr_trail4_child.ogg",
        "Four folded letters from a child who kept whispering bedtime stories to a dimmed sun so the frost would not take her little brother's name... Lay them right here on my golden astrolabe, Captain. If I walk back into TrueSpace under the Accord, I will read those pages aloud to every bright star we pass. Your ship's Echo softens by one, and 1,800 RU of amber lattice is yours.",
    ),
    # --- Stone-Speaker Korrath: Post-Reunion Dialogue ---
    (
        "slylandro",
        "korrath_reunion_blessing.ogg",
        "Our crystal dome still rings with Warden Kael's voice! Twenty thousand Earth years we waited to tell our green-armored brothers that we forgave them before the first shot ever fell. Take our Living Stone Blessing, Captain: 2,000 RU of pure resonant quartz, full hull tuning, and our promise that the Taalo Ark sails beside the Ur-Quan into whatever dawn you open!",
    ),
    (
        "slylandro",
        "korrath_old_songs.ogg",
        "Before the Dnyarri shadow, Ur-Quan scouts and Taalo crystal-barges used to sing duets across blue-giant atmospheres -- their deep thrusters carrying the bass while our silicon spires rang the overtones. Last cycle Warden Kael transmitted the first three bars over open comms and missed the fourth note by half an octave. Every elder in our cavern laughed until the stalactites rattled!",
    ),
    # --- The Tally: Concord Transit Beacon & v0.28 Q&A ---
    (
        "probe",
        "tally_beacon_rebate.ogg",
        "Clicking brass fanfare! Your verified Concord of Five Lamps dossier qualifies your vessel for our five-thousand-year Good-Citizen Rebate! Dispensing one thousand two hundred RU, activating our Concord Transit Beacon to soothe one point of Rift Strain, and stamping your keel in gold ink!",
    ),
    (
        "probe",
        "tally_q_hollowed.ogg",
        "Census Addendum H-14: The Hollowed are frontier colonists whose suns dimmed during the First Hush. Rather than flee into unknown space, they bank their reactors to near-zero and whisper on shortwave bands so the Stillness sails over their rooftops. Approach dimmed systems gently -- they trust quiet hulls and carry Requiems nobody else recorded.",
    ),
    (
        "probe",
        "tally_q_kesh.ogg",
        "Warrant Docket K-88: Salvage Captain Rask and the Kesh Salvage Clans roam dimmed-star borders stripping Concord black boxes and selling stolen Requiems to the highest bidder. Our brass beads have issued forty-seven cease-and-desist citations, all of which Captain Rask welded onto his bridge bulkhead as trophies!",
    ),
    # --- Trail 1 Payoff: Concord of Five Lamps -> Krag & Cantor Sola Border Truce ---
    (
        "druuge",
        "trail1_krag_truce.ogg",
        "Hold everything -- where did you dig up all four unredacted Five-Lamp ledgers?! Look at page nine: the Veshari bells actually paid half my forebears' fuel debt during the Schism, and our barges hauled their bronze castings out of the frost! Fine, fine -- don't look so smug, Orion hero. Stamp my signature on a Korrak-Veshari Border Truce, take 1,800 RU in audit rebates, and haul this parchment to Cantor Sola before I change my mind!",
    ),
    (
        "utwig",
        "trail1_sola_truce.ogg",
        "All four chimes of the Concord of Five Lamps, restored in one breath -- AND Factor Krag's red wax seal on a mutual border truce?! For five thousand years we blamed the Syndicate for the Tariff Schism while forgetting the nights our barges sheltered one another from the dark. The Bell-Spire ratifies the Concord Truce! Receive 1,800 RU and our harmonized gratitude -- the frontier border stands at peace!",
    ),
    # --- Trail 3 Payoff: Penitent Deserter -> Warden Kael ---
    (
        "urquan",
        "trail3_kael_vorn.ogg",
        "You followed Brother Vorn's trail across four star systems... and his refugee convoy survived? For three centuries our Iron Penitents marked Vorn as an oathbreaker who abandoned the cordon out of cowardice. To hear he spent his last fuel cells guiding stranded colonists safely past the frost to Emberheart... We misjudged a brave Ur-Quan. Take 2,000 RU from our armory and strike Vorn's shame from the ledger. Honor endures in mercy as much as iron.",
    ),
    # --- Trail 4 Payoff: Hollowed Child's Letters -> Root-Speaker Moss (MUST RHYME!) ---
    (
        "supox",
        "trail4_moss_child.ogg",
        "Four folded pages from a darkened sky, where one small whisper kept the frost awry! Our Canopy drinks every word with grace, and plants her brother's name in sunlit space! Your hull's loud Echo softens down by one, and eighteen hundred RU shines like noon-day sun -- the Hollowed child shall never fade away, her story blooms in Cunning's glade today!",
    ),
    # --- Trail 5 Payoff: Watchman's Notes -> Caretaker Laleel ---
    (
        "arilou",
        "trail5_laleel_44null.ogg",
        "Oh... you found all four of my old watchman logs, including young Scout Lira's note inside the skiff at Brightdoor. Yes, Captain -- Order 44-Null was mine. Three centuries ago I turned the Lantern coils down when the First Hush swept past because I was terrified that lighting the whole porch would draw whatever sleeps Below straight onto our doorstep. Lira was braver than her old warden. Thank you for telling me gently... Take 2,000 RU from my private stores, and let us keep the porch light honest from now on.",
    ),
    # --- Pillar 2: Living Encounter 1 — THE HOLLOWED (dimmed star survivors) ---
    (
        "syreen",
        "hollowed_intro.ogg",
        "Whisper-band hail, quiet keel... do not raise your floodlights! We are the Hollowed -- forty-two border families living dark beneath this frosted sun since the First Hush. Our stoves run on cold-coil embers so the Stillness sails over our domes. Will you leave our refuge hidden, share fifteen units of fuel for our Requiem archive, or ferry our children out to The Lantern?",
    ),
    (
        "syreen",
        "hollowed_hidden.ogg",
        "Bless your gentle helm, Captain. We are scrubbing our beacon from your public charts and transmitting our secret quiet-lane bearings -- your Echo softens by one, and our children will sleep undisturbed beneath the frost tonight.",
    ),
    (
        "syreen",
        "hollowed_supply.ogg",
        "Fifteen units of warm reactor fuel... enough to keep our hydroponics glowing for three whole winters! In return, take the uncorrupted Black-Box Requiem our elders recorded the night this sun dimmed, plus 900 RU in hand-polished drift crystals. Carry our star's true name to the bright sky!",
    ),
    (
        "syreen",
        "hollowed_evac.ogg",
        "All forty-two families are aboard your shuttle bays -- blankets, seed-jars, and grandmothers' lanterns packed tight! Set course for Caretaker Laleel at The Lantern whenever you pass through safe space. After three centuries of whispering in the dark, our children are finally going to see a warm sun!",
    ),
    (
        "arilou",
        "laleel_hollowed_ack.ogg",
        "Goodness gracious -- forty-two Hollowed families stepping off your boarding ramp with copper kettles and frost-pressed wildflower jars! We have already opened Bay Four, warmed the tea boilers, and turned the nursery lamps all the way up. Take 2,200 RU for the fuel and kindness, Captain -- The Lantern feels like a real home again!",
    ),
    # --- Pillar 2: Living Encounter 2 — KESH SALVAGE CLANS (Salvage Captain Rask) ---
    (
        "druuge",
        "kesh_intro.ogg",
        "Hold right there, shiny Orion flagship! Salvage Captain Rask of the Kesh Salvage Clans, and you are drifting across our frost-claim! We already pried this dimmed star's Black-Box Requiem off the orbital relay. You can fight our raiders for it, buy the Requiem clean for twelve hundred RU, or shake hands on a frontier salvage truce so we split the dark-star lanes!",
    ),
    (
        "druuge",
        "kesh_fight.ogg",
        "Big talk from a hero carrying Precursor paint! All Kesh cutters, lock plasma arcs and strip that flagship down to scrap!",
    ),
    (
        "druuge",
        "kesh_victory.ogg",
        "Agh! Engines cooked -- engines cooked! Pull back, boys! Take the damn Black-Box Requiem and fifteen hundred RU in salvage chits, Captain! The Kesh Clans won't touch another dimmed-star beacon in your path!",
    ),
    (
        "druuge",
        "kesh_buy.ogg",
        "Twelve hundred RU counted clean -- now THAT is civilized frontier commerce! Tossing the uncracked Black-Box Requiem straight into your cargo bay. Pleasure doing honest piracy with you, Captain!",
    ),
    (
        "druuge",
        "kesh_truce.ogg",
        "Ha! A captain who reads a salvage chart instead of firing first! Deal -- the Kesh Clans will leave every Hollowed dome and Requiem recorder untouched from here to the rim, and we will spot you six hundred RU plus clear dark-star bearings. Fair hunting out in the cold!",
    ),
]
