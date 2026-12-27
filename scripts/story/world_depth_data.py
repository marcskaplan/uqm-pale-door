"""Pale Drift v0.27 — Single Source of Truth for Interactive Gossip, Krell's Rumor Market,
5 Multi-Planet Lore Trails (20 logs), 36 Authored Frontier POIs, and 14 Rich Biome Reports.

Consumed by:
  1. scripts/dump-merged-dialogue.py --strict  (canon-linted alongside all comm files!)
  2. scripts/generate_pd15_world_data.py       (emits engine/src/uqm/pd15_world_data.inc)
  3. scripts/generate-galaxy-atlas.py          (badges all 56 authored stars in public/atlas-data.json)
"""
from __future__ import annotations

# =============================================================================
# 1A. PER-FACTION GOSSIP OPENERS (14 Distinct In-Voice Openings -> gossip_open_<fac>.ogg)
# =============================================================================
FACTION_GOSSIP_OPENERS: dict[str, str] = {
    "arilou": (
        "Fifty thousand Earth revolutions above the *between* teaches our Council how every younger "
        "spark walks the *hallway*, Captain. Ask which neighbor troubles your wake."
    ),
    "melnorme": (
        "A wise captain prices the neighbors before plotting a route. Ask freely, Captain -- "
        "Directorate intelligence on the Drift's powers is complimentary while we trade."
    ),
    "spathi": (
        "You want my Threat-Avoidance Dossier on everyone out here? Keep your voice down, lock "
        "the hatch, and pick a suspect, Captain -- I have ranked them all from mildly alarming to existential."
    ),
    "druuge": (
        "Every faction in this sector owes me a tariff, a coolant gasket, or an apology. "
        "Pick whichever headache you want audited first, Captain."
    ),
    "utwig": (
        "Every people in the Drift carries a key and a wound, Captain. Name the neighbor you "
        "wish our choir to weigh, and we shall answer truthfully."
    ),
    "supox": (
        "Ask of the neighbors who share our wide night, who sings in the frost and who shelters "
        "the light. Name any banner that sails through the grey, and our roots shall reply in our rhyming old way."
    ),
    "umgah": (
        "Lower your gain before we speak names, Captain. Names carry signal, and signal travels "
        "downward -- yet if you must know who is shouting loudest in this arm, ask softly."
    ),
    "chmmr": (
        "Specify the regional faction or historical anomaly you wish to query. Our crystal strata "
        "maintain current behavioral probability models for all neighboring polities."
    ),
    "syreen": (
        "Sure, let us compare notes on the neighborhood before the next coolant line blows. "
        "Which local power are we trying not to get killed by today, Captain?"
    ),
    "urquan": (
        "An Iron Penitent does not trade in idle gossip. Yet if knowledge of the Drift's powers "
        "serves the watch over Eta Ephemeris, state your inquiry plainly."
    ),
    "kohrah": (
        "You wish to know how the loud children upstairs appear from beneath the glass. Ask calmly, "
        "Captain. We have listened to all of them for a very long time."
    ),
    "orz": (
        "Ooh, *story time* about the other *campers* in *light space*! Orz love *watching* who "
        "splashes the *puddles*! Ask which *neighbor* you want to *poke*!"
    ),
    "slylandro": (
        "Stone listens for ages without hurrying, Captain. Ask of any people walking beneath these "
        "stars, and I will tell how their footsteps feel through the basalt."
    ),
    "pkunk": (
        "Two hundred and fifty thousand years in amber leaves one curious about the living sky "
        "above. Ask what I make of the peoples who inherited our hinge, Captain."
    ),
}

# =============================================================================
# 1B. ONCE-ONLY PER-FACTION REACTIVE GREETINGS (21 Unique Voiced Lines -> react_NN.ogg)
#     Each (id, faction_slug, text) maps 1:1 to bit `id` in persistent PD15_REACT_FLAGS.
# =============================================================================
REACTIVE_GREETINGS: list[tuple[int, str, str]] = [
    (0, "orz",
     "WHOA! *DOUBLE CAMPER* right outside the window! Two shiny hats on one head! "
     "Please park your *folded twin* outside before the *party* pinches!"),
    (1, "arilou",
     "Two identical *silhouettes* shimmer across our QuasiSpace *eddy*, bright spark. "
     "Two threads pulled through one needle rarely hum in *harmony* -- walk lightly."),
    (2, "kohrah",
     "You brought your own echo beside you on your wing. Two lanterns singing in unison. "
     "We will turn both of them down together when the time comes."),
    (3, "druuge",
     "Hold every turret -- are those Iron Penitent escort transponders on your tail? Tell Warden "
     "Kael for the hundredth time that I am NOT an Orion Druuge slaver. My invoices are bonded and legal."),
    (4, "spathi",
     "AAAAAH! YOU BROUGHT IRON PENITENT DREADNOUGHTS?! I am officially relocating to the "
     "sub-basement of my bunker -- do not let them look at my hull!"),
    (5, "utwig",
     "The bronze Dreadnoughts of Eta Ephemeris sail in quiet chord beside you. Perhaps our choir "
     "archives truly misjudged the Iron Penitents all these millennia."),
    (6, "utwig",
     "Our northern spires caught the resonance the instant Cunning's ice cracked. The Mycelid "
     "bass-line has returned to our evening hymns, Captain. Our choir is in your debt."),
    (7, "arilou",
     "Cunning's green *spark* burns across our looms once more, Captain. Even our oldest "
     "Quiet-Keepers leaned closer when that frozen sky remembered how to *sing*."),
    (8, "syreen",
     "My telemetry techs just popped the emergency coolant cider -- Cunning's thermal signature "
     "jumped two hundred Kelvin in ten seconds. Nice work thawing out the neighbors, Captain."),
    (9, "utwig",
     "Our border pickets report you struck a salvage bargain with Factor Krag while our Tuning "
     "Matrix still lies silent. Korrak tugs have grown brazen along our outer bells since."),
    (10, "druuge",
     "Half my outer coolant barges are dodging Veshari picket bells because nobody has settled "
     "their Tuning Matrix mess yet. Do you have any idea what that does to my hull premiums?"),
    (11, "arilou",
     "Three more outer *lamps* slipped beneath the *frost* across TrueSpace, bright one. "
     "The Choir-Refugee Convoy crowds inward toward The Lantern; the *hallway* narrows."),
    (12, "melnorme",
     "Grave ledger updates from the rim, Captain: three more outer colonies ceased broadcasting "
     "overnight, and Choir-Refugee freighters are jamming every supergiant lane."),
    (13, "supox",
     "Three more outer lanterns faded into frost tonight, and refugee ships crowd inward seeking warmth and light. "
     "Their crews clutch half-remembered songs beside our greening dome, so winter cannot steal their names before they find a home."),
    (14, "arilou",
     "The Choir-Refugee Convoy just crossed Caretaker Laleel's inner *lamp-line* ahead of the "
     "frost. Our Watchers yield spare berths, though no single *porch* can shelter an entire arm."),
    (15, "druuge",
     "Choir-Refugee barges are piling into every inner lane ahead of the frost, Captain. Half of "
     "them have no docking permits -- and for once I told my clerks to waive the harbor fee."),
    (16, "utwig",
     "Long-range bells just relayed the Choir-Refugee Convoy fleeing inward from the dark rim. "
     "Our spires are ringing low guide-tones to bring their stragglers home."),
    (17, "kohrah",
     "You carry Black-Box Requiems from our quieted stars. Why wake sleeping songs when cool "
     "glass already gave them rest?"),
    (18, "supox",
     "Bright songs hum within your hold, Requiem voices brave and bold. Bring them home to "
     "Cunning's glade, so no lost world shall ever fade."),
    (19, "urquan",
     "Your hull enters our perimeter almost unheard -- low Echo, disciplined drive. An Iron "
     "Penitent respects quiet resolve over bluster."),
    (20, "umgah",
     "Please -- throttle down your reactor harmonics, Captain. You are ringing at eight-plus "
     "decibels. Even our thickest white noise cannot hide a beacon that bright from Below."),
]

# =============================================================================
# 1C. INTERACTIVE FACTION GOSSIP MENUS (14 Factions x 4 Topics = 56 Speeches)
#    Non-linear knowledge-gated schema:
#      (faction_id, topic_idx 0..3, hard_req, known_mask, grants_mask,
#       open_label, known_label, npc_reply)
#    - hard_req: pipe-separated PD15_KNOW_* tokens ("" = always available via blind open_label).
#                If non-empty, hidden until Captain has met or heard about at least one listed topic!
#    - known_mask: once Captain knows any bit here, button upgrades from open_label -> known_label.
#    - grants_mask: knowledge bits learned automatically by hearing this NPC's reply.
#    Topics per docs/WORLD.md: 0=Ally, 1=Rival, 2=Unreliable Misconception, 3=Ancient/Frontier Rumor
# =============================================================================
FACTION_GOSSIP: list[tuple[str, int, str, str, str, str, str, str]] = [
    # 0: FALAYALARALFALI WATCHERS (arilou) — plural cryptic QuasiSpace Watcher register with *emphasis*
    ("arilou", 0, "", "SUPOX", "SUPOX|KOHRAH",
     "Which peoples in the Drift walk gently above the seam?",
     "How do the Watchers regard the Mycelid Chorus?",
     "The gentlest *gardeners* in forty thousand light-years, Captain. The Mycelid Chorus hum in "
     "*harmony* with Caretaker Laleel's Lantern conduits and never bruise a star for coin. "
     "When Cunning froze beneath the *below-frost*, half our Quiet-Keepers lost their calm."),
    ("arilou", 1, "", "DRUUGE", "DRUUGE|CONCORD",
     "Who disturbs the Watchers' peace along the TrueSpace lanes?",
     "What is your Council's grievance with Factor Krag?",
     "Factor Krag. Last century that loud *furnace-broker* dispatched a tugboat to invoice "
     "Caretaker Laleel for fifty thousand years of unpaid lighthouse tariffs under the dead "
     "Concord of Five Lamps -- though that Concord stood only six centuries. Laleel poured his "
     "bailiff *chamomile* until he forgot which millennium he served."),
    ("arilou", 2, "", "MELNORME", "MELNORME",
     "Are there any traders or brokers worth meeting in TrueSpace?",
     "What does your Council make of Trader Krell?",
     "Trader Krell? A polite little *peddler* who must have slipped through a loose QuasiSpace "
     "*seam* with a satchel of bright charts. Harmless enough -- though even our elders wonder "
     "how a lone shopkeeper collects *bridge* relics that never crossed The Lantern."),
    ("arilou", 3, "", "FIRST_HUSH", "FIRST_HUSH|ARILOU",
     "Are there older secrets in the Drift than official charts show?",
     "What off-ledger notes did young Watch scouts hide after the First Hush?",
     "Speak *softly* -- our Quiet-Keepers frown upon loose threads. Younger Arilou scouts hid "
     "off-ledger notes on unmarked moons beginning at Epsilon Braidstar (487.2, 40.8). And when "
     "QuasiSpace *currents* tug your keel, blame the Undertow Court: proud *eddy-lords* who have "
     "resented our shortcuts since the First Hush."),

    # 1: TRADER KRELL (melnorme)
    ("melnorme", 0, "", "CHMMR", "CHMMR",
     "Which clients out here actually pay their bills on time?",
     "How do the Lattice Architects treat Directorate traders?",
     "Ah, the Lattice Architects. My favorite clients in the entire Drift. Zero haggling, immaculate "
     "payment on the microsecond -- though insisting every receipt be etched in heptagonal prime "
     "notation does give my junior accountants migraines."),
    ("melnorme", 1, "", "DRUUGE", "DRUUGE|KESH|SUPOX",
     "Who is your biggest competitor along the trade lanes?",
     "Why the rivalry with Factor Krag's Korrak Syndicate?",
     "Krag calls himself a grand salvage broker when he does not even own a proper supergiant -- just "
     "three rusted fuel barges and a rubber stamp. Even worse, his rogue outer-rim captains quietly "
     "buy looted Black-Box Requiems from the Kesh Salvage Clans whenever the Mycelids look away."),
    ("melnorme", 2, "UMGAH", "UMGAH", "UMGAH|DRUUGE",
     "What is your honest assessment of the Static Cult?",
     "What is your honest assessment of the Static Cult?",
     "Mark my ledger, Captain: the Static Cult's 'holy white noise' is ninety percent theater. "
     "My analysts are convinced they are a Korrak tax-shelter front designed specifically to jam "
     "Directorate price tickers across the rim. Nobody files blank tax forms out of pure piety."),
    ("melnorme", 3, "", "CONCORD", "CONCORD",
     "Was there ever a peaceful trade era out here before the Drift went dark?",
     "Do you remember the Concord of Five Lamps?",
     "Before the Tariff Schism shattered it five thousand years ago, the Concord of Five Lamps was "
     "a golden age of trade, song, and decent bridge coffee. Look at Gamma Braidstar (492.3, 29.4) "
     "if you want to trace how greed starved the outer lamps -- and tell me if you find a working "
     "espresso roaster while you are down there."),

    # 2: SCOUT CLENCH (spathi)
    ("spathi", 0, "", "ARILOU", "ARILOU",
     "Who in the Drift do you actually trust?",
     "Who in the Drift do you actually trust?",
     "Caretaker Laleel at The Lantern, hands down. Thick triple-plated bulkheads, soothing herbal tea, "
     "zero surprise boarding parties! If I could weld my scouting pod directly onto her pantry hull "
     "and declare it an independent protectorate, I would retire tomorrow."),
    ("spathi", 1, "", "UTWIG", "UTWIG",
     "Which local power out here scares you the most?",
     "Why do the Veshari Bell-Spire terrify you so much?",
     "ARE YOU KIDDING ME, CAPTAIN?! We are trapped in a haunted dark attic full of frost-monsters "
     "that hunt noise, and the Veshari response is to build three-mile-tall brass gongs and whack "
     "them with hammers! They might as well broadcast free dinner coupons to Below."),
    ("spathi", 2, "URQUAN|TAALO", "TAALO", "URQUAN|TAALO|DRUUGE",
     "Have you heard any rumors about what the Iron Penitents are guarding?",
     "Have you heard anything about the Living Taalo at Eta Ephemeris?",
     "Oh, those! I intercepted a Korrak tavern rumor saying the Iron Penitents have spent twenty "
     "thousand years bowing to a pile of giant decorative boulders called 'Taalo' because they got "
     "bored waiting for a war. Honestly, worshipping rocks sounds much safer than ringing bells."),
    ("spathi", 3, "", "CONCORD", "CONCORD",
     "Have you found any safe hiding spots in this part of space?",
     "What happened to your Atlas of Safe Places to Hide?",
     "Still one page long and completely blank, Captain. Last week I tried hiding at Alpha Aegis "
     "(501.4, 58.4), and an automated five-thousand-year-old Concord station blasted harvest-festival "
     "polkas at maximum gain! Nothing in this Drift knows how to shut up except the scary things."),

    # 3: FACTOR KRAG (druuge)
    ("druuge", 0, "", "SYREEN", "SYREEN",
     "Which faction here actually respects an honest contract?",
     "Which faction here actually respects an honest contract?",
     "Chief Vance over at the Androsynth Echo stations. Loud mouth, dreadful university jokes, "
     "and the ONLY engineer in this sector who checks a Siphon pressure gauge before swinging a "
     "wrench. Without her gaskets and my bleed-off math, half the Drift would have imploded by now."),
    ("druuge", 1, "", "UTWIG", "UTWIG|CONCORD",
     "Who is your biggest headache along the trade lanes?",
     "Why are you and Cantor Sola always at each other's throats?",
     "Five thousand years of unpaid Five-Lamp harbor invoices, Captain. Her Veshari ancestors took "
     "our Syndicate's fuel credit, lost the outer lamps in the Tariff Schism, and now pay us in "
     "'resonant gratitude.' Try feeding a coolant crew on resonant gratitude and see how fast they strike."),
    ("druuge", 2, "ARILOU", "ARILOU", "ARILOU|PRECURSOR",
     "What is your theory about Caretaker Laleel and The Lantern?",
     "What is your theory about Caretaker Laleel and The Lantern?",
     "Wake up and read the tonnage, Captain. An Arilou waystation sitting tax-free over the prime "
     "rift seam for fifty thousand years? Laleel is sitting on an entire vault of Precursor bullion "
     "in that lighthouse and hiding behind 'celestial caretaker' diplomatic immunity."),
    ("druuge", 3, "FIRST_HUSH|KESH|URQUAN", "KESH|FIRST_HUSH", "FIRST_HUSH|KESH|URQUAN",
     "What do you know about the raiders prowling the darkened stars?",
     "What do you know about the Kesh Salvage Clans and the First Hush?",
     "Three centuries ago the First Hush dimmed fourteen outer suns and wrecked my best shipping lanes. "
     "Now the Kesh Salvage Clans prowl those dark systems stripping Requiem black boxes off dead moons. "
     "Listen -- I run a licensed bleed-off cartel, NOT a grave-robbing ring, no matter what those "
     "bronze-plated Iron Penitents think."),

    # 4: CANTOR SOLA / VESHARI (utwig)
    ("utwig", 0, "", "SUPOX", "SUPOX|CONCORD",
     "Who in the Drift shares your choir's bond?",
     "Tell me about your bond with the Mycelid Chorus.",
     "The Mycelids of Cunning were our oldest duet partners back when the Five Lamps still blazed. "
     "They sang the deep root-bass while our bronze spires carried the treble across the rim. "
     "When Cunning fell beneath the Stillness frost-veil, half our choir wept into their tuning forks."),
    ("utwig", 1, "", "UMGAH", "UMGAH|FIRST_HUSH",
     "Who out here tries to silence your bells?",
     "Why do the Static Cult anger your choir so deeply?",
     "Vandals pouring white gravel straight into heaven's organ pipes. They call it a 'lullaby' "
     "born in the First Hush, yet every song they scramble is another memory surrendered to frost. "
     "Though I confess... our own banished Bellwright Exiles whisper similar heresies about silent bells."),
    ("utwig", 2, "URQUAN|TAALO", "URQUAN", "URQUAN|TAALO|CONCORD",
     "What do your choir archives say about the Iron Penitents?",
     "What do your choir archives say about the Iron Penitents?",
     "Dark iron giants brooding over Eta Ephemeris. Our senior Cantors swear they stripped the bronze "
     "from a fallen Concord bell-tower to plate those dreadnought hulls. Yet strangely, our oldest "
     "hymnals say a deep living stone beneath their blockade once taught our founders how to tune a star."),
    ("utwig", 3, "", "CONCORD", "CONCORD|DRUUGE|TALLY",
     "What came before this silence -- was there an older age in the Drift?",
     "Did anything survive from the Concord of Five Lamps?",
     "Ruins and echoes, Captain. Five thousand years ago five great harmonic lamps lit the Drift from "
     "Gamma Braidstar (492.3, 29.4) to Chimeheart (685.8, 57.7) until Korrak harbor tariffs starved "
     "the outer choirs. Sometimes our long-range ears still catch a Tally census-obelisk chiming "
     "the count of living suns."),

    # 5: ROOT-SPEAKER MOSS / MYCELIDS (supox)
    ("supox", 0, "", "UTWIG|ARILOU", "UTWIG|ARILOU|SYREEN",
     "Who among the Drift's peoples have been kind to your Chorus?",
     "How do your roots remember the Veshari and Caretaker Laleel?",
     "Cantor Sola's bells are loud before noon, yet their low bronze chords make our spore-caps bloom. "
     "And Caretaker Laleel leaves fresh rain on her sill -- though keep it a secret, or Laleel will chill, "
     "that our tendrils trade midnight lab-gossip with Chief Vance upon the far hill."),
    ("supox", 1, "", "KESH", "KESH",
     "Who threatens the darkened stars besides the Stillness?",
     "What can you tell me about the Kesh Salvage Clans?",
     "The Kesh Salvage Clans prowl where outer suns dim, stripping Requiems off moons at the frost-covered rim. "
     "Our Chorus keeps voices so dead worlds stay whole; the Kesh peel their bark just to fill a fuel bowl."),
    ("supox", 2, "ORZ", "ORZ", "ORZ",
     "What does the Chorus make of the Orz?",
     "What does the Chorus make of the Orz?",
     "What wild noisy tendrils poke in through our wall! Our botanist elders have studied them all, "
     "and swear that the Orz are just swamp-vines unpruned, splashing through space slightly over-attuned. "
     "Just give them a trellis and never ask where their roots disappear in the greenhouse air."),
    ("supox", 3, "", "CONCORD", "CONCORD|DRUUGE",
     "Does your root-archive hold any forgotten secret about the Drift's past?",
     "Does your root-archive hold any secret about the Concord of Five Lamps?",
     "Here is a secret kept buried below from the Tariff Schism five millennia ago: "
     "two Korrak Syndicate barges broke their own guild's command, and towed three seed-ships from a dying sun's sand. "
     "Even tight-fisted ledger-lords carry warm sap when winter closes its merciless trap."),

    # 6: STATIC CULT (umgah) — fragile, frightened sincerity beneath the jokes
    ("umgah", 0, "", "FIRST_HUSH", "FIRST_HUSH",
     "Is there anyone in the Drift whose quiet you admire?",
     "Tell me more about the Hollowed who survived the First Hush.",
     "The Hollowed, Captain. Border families who survived the First Hush three centuries ago by choosing "
     "partial Stillness instead of shouting at the dark. Check Beta Braidstar (491.1, 18.0) if you "
     "ever want to read a Hollowed child's letters. We tell jokes about paperwork so our hands stop "
     "shaking, yet the Hollowed actually paid the full price of quiet."),
    ("umgah", 1, "", "DRUUGE", "DRUUGE",
     "Whose broadcasts annoy your order the most?",
     "Why do you jam Factor Krag's shipping lanes relentlessly?",
     "Because the man broadcasts overdue fuel invoices in forty-decibel neon -- a dinner bell rung "
     "right over the cellar hatch. Every time we scramble his manifests into nonsense, we buy the "
     "frontier another quiet night. If Arch-Scrambler Null-Nine sneaks a bad limerick into the hiss, "
     "well, fear is easier to bear when you can laugh at it."),
    ("umgah", 2, "CHMMR", "CHMMR", "CHMMR",
     "What are the Lattice Architects really building with their Beacons?",
     "What are the Lattice Architects really building with their Beacons?",
     "Do not trust their smooth crystal geometry, Captain. Our scramblers are convinced the Lattice "
     "are wiring this arm into a giant mathematical opera meant to summon a second Sa-Matra. "
     "Our white noise is the only blanket keeping those tuning prisms from waking what sleeps Below."),
    ("umgah", 3, "", "FIRST_HUSH", "FIRST_HUSH",
     "How did your white-noise Lullaby begin?",
     "How did your Lullaby begin during the First Hush?",
     "In the terror of the First Hush, three hundred years ago, when fourteen bright rim stars winked "
     "out in a single season. Loud fleets fired everything they had and vanished; one terrified clerk "
     "accidentally jammed his own SOS with white noise and blank tax forms -- and the frost sailed "
     "right past his hull. We have been whispering ever since."),

    # 7: LATTICE ARCHITECTS (chmmr)
    ("chmmr", 0, "", "MELNORME", "MELNORME|PRECURSOR",
     "Which organic faction meets Lattice standards of reliability?",
     "How do you rate Trader Krell and his Directorate?",
     "Trader Krell of the Melnorme Directorate maintains balanced books across nine supergiants -- "
     "a rare mathematical virtue, even if his rumor ledger contains forty-two percent theatrical "
     "fiction. Beyond the Directorate, only the ancient Precursor hinge-proofs etched into our "
     "deepest crystal strata achieve zero rounding error."),
    ("chmmr", 1, "ORZ", "ORZ", "ORZ",
     "Why do the Orz provoke such alarm in your crystal array?",
     "Why do the Orz provoke such alarm in your crystal array?",
     "Non-Euclidean trespassers. Whenever our surveyors plot a clean geodesic through QuasiSpace, "
     "an Orz 'finger' folds the corridor into an asymmetrical origami duck. You cannot calibrate a "
     "three-realm hinge while an uninvited guest rearranges your axes for sport."),
    ("chmmr", 2, "SPATHI", "SPATHI", "SPATHI|MIRROR",
     "What did your analysts conclude about Scout Clench at Quiet Rim?",
     "What did your analysts conclude about Scout Clench at Quiet Rim?",
     "Fascinating anomaly. After forty modeling cycles, our Pure Geometers concluded that 'Scout "
     "Clench' must be an elite Spathi counter-intelligence mastermind feigning hysterical cowardice "
     "to map Lattice blind spots. How else could a terrified scout log an out-of-phase Mirror hull?"),
    ("chmmr", 3, "", "PRECURSOR|TALLY", "PRECURSOR|TALLY|CONCORD",
     "Have your strata detected older Precursor records on the frontier?",
     "What do your strata say about the Precursor survey beacons and The Tally?",
     "Affirmative. Four buried Precursor survey beacons -- beginning right near The Lantern at "
     "Gamma Aegis (516.0, 28.0) -- preserve field notes from the original hinge builders two "
     "hundred and fifty thousand years ago. Also beware the Tally's primitive Concord census obelisks: "
     "their crude abacus math keeps out-predicting our prisms, which is statistically unacceptable."),

    # 8: CHIEF VANCE / ANDROSYNTH ECHOES (syreen) — exhausted, defensive irony + strengthened Arilou secret
    ("syreen", 0, "", "DRUUGE", "DRUUGE|FIRST_HUSH",
     "Who out here actually helps keep your stations running?",
     "How do you tolerate partnering with Factor Krag?",
     "Because Factor Krag is the only broker in this arm whose fuel gaskets actually hold vacuum. "
     "Sure, he serves battery-acid coffee and bills us for oxygen breathed during meetings, yet when "
     "the outer pressure siphon spiked during the First Hush, Krag's barges showed up with coolant "
     "while everyone else sent prayers."),
    ("syreen", 1, "ORZ", "ORZ", "ORZ",
     "Why do you warn every captain away from the Orz?",
     "Why do you warn every captain away from the Orz?",
     "Listen past the bouncy 'happy camper' translation, Captain. Our Androsynth forebears slipped "
     "into this Drift trying to outrun what happened in Orion space when our labs poked the fold too "
     "hard. Watch how fast the Orz's grin freezes if you ask where the rest of our fleet went."),
    ("syreen", 2, "ARILOU", "ARILOU", "ARILOU|PRECURSOR|FIRST_HUSH",
     "What do your researchers suspect about Caretaker Laleel?",
     "What do your researchers suspect about Caretaker Laleel?",
     "Off the record? Half my lab jokes Caretaker Laleel is an antique Precursor hologram running "
     "a boarding-house disguise at The Lantern. The part we do not joke about sits in our vault: "
     "a black box pulled from a crashed Arilou watch-skiff during the First Hush. Its logs prove "
     "the Watchers detected the surge early -- and deliberately chose not to warn those fourteen "
     "frontier stars, for fear a loud evacuation would wake even more of Below."),
    ("syreen", 3, "", "FIRST_HUSH", "FIRST_HUSH",
     "What happened to the outer colonies when the stars first dimmed?",
     "What happened to the outer colonies when the First Hush struck?",
     "Fourteen systems froze so fast their distress beacons are still looping three hundred years "
     "later. Some colonists fled inward as the Choir-Refugee Convoy; others stayed behind and adapted "
     "into the Hollowed. And we name every weird frontier leak after our worst thesis advisors just "
     "to keep from losing our minds."),

    # 9: WARDEN KAEL / IRON PENITENTS (urquan) — austere grief
    ("urquan", 0, "", "TAALO", "TAALO",
     "Why do the Iron Penitents guard this sector with such devotion?",
     "Why do the Iron Penitents guard Eta Ephemeris with such devotion?",
     "Because twenty thousand Earth years ago, when Dnyarri chains still burned in our blood, only "
     "the Taalo stood between Ur-Quan minds and madness. When our forebears followed a Precursor "
     "distress beacon into this Drift and sensed a sleeping Taalo chord beneath Eta Ephemeris, we "
     "swore the Path of the Anchor until the stars grow cold."),
    ("urquan", 1, "", "DRUUGE", "KOHRAH|DRUUGE",
     "Who in this Drift do the Iron Penitents count as enemies?",
     "What is your quarrel with the Stillness and the Korrak Syndicate?",
     "The Stillness offers the same poison the Dnyarri offered: cease hurting by ceasing to be yourself. "
     "Never again. As for Factor Krag's Korrak Syndicate -- greedy merchants smelling unmistakably of "
     "Orion's old Druuge slave-brokers. My gunners request leave to clear Beta Smiling Reef every cycle."),
    ("urquan", 2, "DRUUGE", "DRUUGE", "DRUUGE",
     "Wait -- you think the Korrak Syndicate are Orion Druuge?",
     "Wait -- you think the Korrak Syndicate are Orion Druuge?",
     "Look at their scarred hulls, their furnace-red ledgers, and their habit of pricing living crews "
     "like spare ore. Whether they crawled through an older rift or sprouted from the same rotten "
     "seed, no Korrak barge will ever dock within ten parsecs of Eta Ephemeris while my shields stand."),
    ("urquan", 3, "FIRST_HUSH", "FIRST_HUSH", "FIRST_HUSH",
     "Was there really a Penitent deserter during the First Hush?",
     "Was there really a Penitent deserter during the First Hush?",
     "Who spoke of that? ...Lower your voice, Captain. Three hundred years ago a junior captain broke "
     "formation to escort three Choir-Refugee barges clear of the frost line. His hidden confession "
     "trail begins at Delta Aegis (533.8, 35.5). I buried his court-martial docket myself. Some oaths "
     "are kept better by mercy than by bronze."),

    # 10: THE STILLNESS (kohrah) — chilling, uncanny courtesy; ZERO exclamation marks, never jokes
    ("kohrah", 0, "", "UMGAH|FIRST_HUSH", "UMGAH|FIRST_HUSH",
     "Are there any mortals in the Drift you actually spare?",
     "Why do you spare the Static Cult and the Hollowed?",
     "Two quiet tribes earned our gentleness. The Static Cult turned down the bright bands for three "
     "centuries with clumsy static and crooked verse. And the Hollowed nomads living inside our "
     "dimmed First-Hush stars accepted cool twilight willingly. They understood that a muted lamp "
     "burns longer than a screaming forge."),
    ("kohrah", 1, "", "UTWIG|PRECURSOR", "UTWIG|PRECURSOR",
     "Why do the noisy peoples of this Drift provoke your wrath?",
     "Why do the Veshari and the Precursor builders provoke your wrath?",
     "Imagine trying to rest while upstairs landlords drop scalding QuasiSpace sparks onto your roof "
     "for two hundred and fifty thousand years. That was the Precursor traffic. Now the Veshari "
     "hammer bronze bells over Eta Longreach without pause. Even an abyss eventually rises to "
     "turn off the noise."),
    ("kohrah", 2, "", "", "",
     "Why do you blame Earth for the rift that opened here?",
     "Why do you blame Earth for the rift that opened here?",
     "Do not misunderstand our inquiry, Captain. We do not speak in anger. Your young Orion species "
     "detonated an ancient Precursor star-breaker directly atop the Pale Door's outer hinge, tearing "
     "a silver window forty thousand light-years wide into our vault. It seemed only courteous to "
     "assume a civilization capable of such a knock wished to be answered. Were you truly unaware of "
     "what lay beneath the lock?"),
    ("kohrah", 3, "", "FIRST_HUSH", "FIRST_HUSH|SUPOX|TALLY",
     "What happened to the stars you dimmed long before I arrived?",
     "What happened to the fourteen stars dimmed in the First Hush?",
     "We did not erase them; we tucked them beneath cool glass. Their last radio songs still drift "
     "inside our vault like pressed flowers -- Mycelid hymns, Tally census counts, a child's farewell "
     "letter. Whenever your loud cruisers shatter another calm sky, we listen to those fourteen quiet "
     "echoes and remember how peaceful the galaxy could be."),

    # 11: THE ORZ (orz)
    ("orz", 0, "", "ARILOU", "ARILOU",
     "Do the Orz have any friends in the Drift?",
     "Do the Orz have any friends in the Drift?",
     "Oh yes! *Little blue Arilou cousins* at the pretty *nightlight*! We wave at *Caretaker Laleel* "
     "through the *QuasiSpace puddle* whenever we pass! She pretends not to see our *fingers* and closes "
     "the curtains, which makes the *game* even funnier!"),
    ("orz", 1, "SYREEN", "SYREEN", "SYREEN",
     "Why does Chief Vance get so angry whenever Orz are mentioned?",
     "Why does Chief Vance get so angry whenever Orz are mentioned?",
     "So *grumpy*! Always asking *where did the other Androsynth campers go* and *why is the floor "
     "so sticky*! Honestly, Captain, one tiny *party* spills over the edge of *heavy space* and humans "
     "hold a grudge for centuries!"),
    ("orz", 2, "MELNORME", "MELNORME", "MELNORME",
     "What do you think of Trader Krell at the supergiants?",
     "What do you think of Trader Krell at the supergiants?",
     "Haha! *Very suspicious robe*! Look at how wide his shoulders are and how fast he counts credits! "
     "Orz are ninety-nine percent certain *Trader Krell* is actually three tiny Melnorme stacked on "
     "top of each other inside one glowing coat!"),
    ("orz", 3, "MIRROR", "MIRROR", "MIRROR",
     "Why did you react so strangely to my ship's echo?",
     "Why did you freak out about my 'double camper' echo?",
     "Because *two hats on one head* pinches *Below*! Your *other self* already squeezed backward "
     "through the *hinge* and left shiny footprints everywhere -- even past the snooty *Undertow "
     "Court* toll-eddies in QuasiSpace! Never fold a camper twice without reading the *party rules*!"),

    # 12: LIVING TAALO / STONE-SPEAKER KORRATH (slylandro) — warmth & geological patience
    ("slylandro", 0, "", "URQUAN", "URQUAN",
     "How do the Living Taalo feel about the ships guarding your orbit?",
     "How do the Living Taalo feel about the Iron Penitents overhead?",
     "Deepest warmth, Captain. For twenty thousand Earth years our stubborn Ur-Quan friends have stood "
     "in bronze rain guarding our sleep, believing we blamed them for Dnyarri cruelty. Tell Warden "
     "Kael to lower his shield -- no stone ever held a grudge against the hand forced to strike it."),
    ("slylandro", 1, "", "KOHRAH", "KOHRAH",
     "Why do you oppose the Stillness's offer of rest?",
     "Why do you oppose the Stillness's offer of rest?",
     "Because the Stillness confuses numbness with peace. True rest is warm basalt cooling after a "
     "bright afternoon, surrounded by singing neighbors. Frost that erases memory is not sleep -- "
     "it is a locked cellar with no dawn."),
    ("slylandro", 2, "ARILOU", "ARILOU", "ARILOU",
     "Have you ever met Caretaker Laleel of The Lantern?",
     "Have you ever met Caretaker Laleel of The Lantern?",
     "Such an earnest young apprentice. Only fifty thousand Earth years on watch, and she still darts "
     "around patching spatial drafts with her sleeves rolled up. When she is a little older she will "
     "learn that even a leaky lighthouse needs open windows now and then."),
    ("slylandro", 3, "CONCORD|UTWIG", "CONCORD", "CONCORD|UTWIG",
     "Did the Taalo ever help the peoples of this Drift in the past?",
     "Did the Taalo really help the Concord of Five Lamps?",
     "Our Ark's dreaming hum leaked through the basalt beneath Eta Ephemeris five thousand years ago "
     "while young Veshari bell-makers struggled to tune their Five Lamps. They tuned their bronze to "
     "our sleeping chord without ever knowing a living mountain was humming beneath their feet."),

    # 13: ARCHON VAEL-ORR / LAST PRECURSOR (pkunk) — austere, gentle, quarter-million-year cadence
    ("pkunk", 0, "TAALO|MIRROR", "TAALO|MIRROR", "TAALO|MIRROR",
     "Who up in TrueSpace still carries the old Precursor harmony?",
     "Who up in TrueSpace still carries the old Precursor harmony?",
     "Old Taalo stone-singers beneath Eta Ephemeris kept our bass-note long after our cities turned "
     "to starlight -- and any fractured Mirror along the upper hinge that chooses harmony over force "
     "carries the exact chord needed to finish our watch."),
    ("pkunk", 1, "", "KOHRAH", "KOHRAH",
     "Do you hate the Stillness after 250,000 years in amber?",
     "Do you hate the Stillness after 250,000 years in amber?",
     "Hate? No, Captain. We Precursors were arrogant upstairs tenants who ran heavy QuasiSpace engines "
     "over a sleeping neighbor's roof until the sparks scalded it awake. The Pale Door was our apology "
     "as much as our lock. We owe the Stillness peace -- not annihilation."),
    ("pkunk", 2, "MELNORME", "MELNORME", "MELNORME",
     "What did you think when you saw Trader Krell's Melnorme beacons?",
     "What did you think when you saw Trader Krell's Melnorme beacons?",
     "I actually laughed out loud for the first time since our Taalo pupils fell asleep. Look at "
     "their double-entry star-charts and supergiant depots -- I remain half-convinced the Melnorme "
     "Directorate evolved from our own runaway Precursor quartermaster guild."),
    ("pkunk", 3, "", "PRECURSOR", "PRECURSOR",
     "Did your ancient Precursor survey crews leave records in TrueSpace?",
     "Did your ancient Precursor survey crews leave records in TrueSpace?",
     "Four field diaries buried across the rim, beginning near The Lantern at Gamma Aegis (516.0, 28.0). "
     "My engineers argued constantly over lunch rations while mapping the first amber cracks -- read "
     "them if you ever tire of mortals pretending Precursors were flawless marble statues."),
]

# =============================================================================
# 2. TRADER KRELL'S 12-ITEM RUMOR MARKET (melnorm.c)
#    (id, title, poi_id_for_delayed_payoff (-1 if none), grants_mask, rumor_text, visited_payoff_text)
#    Titles are clean in-world rumor drawer labels (no meta-tags like True Lead / Unreliable!).
#    Hearing a rumor naturally unlocks the named factions/history in PD15_KNOW_*.
# =============================================================================
KRELL_RUMORS: list[tuple[int, str, int, str, str, str]] = [
    (0, "The Five-Lamp Ledger", 0, "CONCORD|DRUUGE|UTWIG",
     "LEDGER WHISPER: Five thousand years ago the Concord of Five Lamps collapsed in the Tariff "
     "Schism. My cartographers spotted the opening bronze charter-pillar at Gamma Braidstar "
     "(492.3, 29.4, Planet I). Land there if you want the real story behind Krag and Sola's feud!",
     "Ah -- you ACTUALLY landed at Gamma Braidstar and read the First Lamp charter! Told you my "
     "rumor drawer pays dividends! Follow its next coordinate to Chimeheart (685.8, 57.7) to finish the trail."),

    (1, "An Ancient Survey Beacon", 1, "PRECURSOR|CHMMR",
     "HOT ARCHAEOLOGY TIP: Long before The Lantern ever blinked on, an ancient Precursor "
     "survey team buried field diaries on four rim moons. Beacon One still pings softly at Gamma Aegis "
     "(516.0, 28.0, Planet I) -- practically in Caretaker Laleel's front yard!",
     "You found the Gamma Aegis Precursor diary! Incredible! Wait until you tell the Lattice "
     "Architects that Survey Corps 7 complained about burnt lunch rations in the middle of building the Pale Door!"),

    (2, "The Empty Festival Station", 3, "CONCORD",
     "CURIOUS FREIGHT REPORT: Three trading barges swerved away from Alpha Aegis (501.4, 58.4, "
     "Planet I) after an automated five-thousand-year-old Concord station kept broadcasting cheerful "
     "harvest-festival invitations to an empty moon. Go see if they still serve complimentary cider!",
     "Ha! You actually attended the Alpha Aegis Harvest Festival for zero living guests! Did the "
     "greeting drone award you the Blue Ribbon for 'Best Turnip in Absentia' too?"),

    (3, "White-Noise Market Manipulation", -1, "UMGAH|DRUUGE",
     "CONFIDENTIAL MARKET ANALYSIS: Do not believe a word of the Static Cult's 'holy lullaby' "
     "nonsense! My accountants ran the frequencies: they are clearly a Korrak shell company hired by "
     "Factor Krag to scramble Directorate price tickers so he can overcharge for fuel! Trust me!",
     ""),

    (4, "Letters from a Dimmed Star", 4, "FIRST_HUSH",
     "EERIE RIM WHISPER: People think dimmed stars are empty graves, Captain. Not quite. Border "
     "nomads called the Hollowed survived the First Hush by accepting half-silence -- and left "
     "sealed crystal letters starting at Beta Braidstar (491.1, 18.0, Planet I).",
     "You read the Hollowed child's first letter at Beta Braidstar... Even an old credit-counter "
     "like me goes quiet thinking about those families choosing twilight so their kids could live."),

    (5, "A Whisper from Eta Ephemeris", 5, "URQUAN|FIRST_HUSH",
     "WHISPERED NEAR ETA EPHEMERIS: Every captain thinks Iron Penitents never break ranks. False! "
     "During the First Hush, a bronze-shield officer smuggled Choir-Refugees past the cordon and hid "
     "his confession log at Delta Aegis (533.8, 35.5, Planet II). Worth triple its weight in gossip!",
     "You uncovered the Penitent Deserter's first cache at Delta Aegis! Whatever you do, do not "
     "wave that log at Warden Kael unless you want to see a 20,000-year-old Ur-Quan blush under his armor."),

    (6, "Off-Ledger Lantern Notes", 2, "ARILOU|FIRST_HUSH",
     "LANTERN BACK-CHANNEL: Caretaker Laleel edits The Lantern's official pamphlets with a heavy pen, "
     "yet younger Arilou Watch scouts stashed honest field notes starting right next door at Epsilon "
     "Braidstar (487.2, 40.8, Planet II). Rumor says they mention the Undertow Court!",
     "So the Watchman's Off-Ledger Notes at Epsilon Braidstar really ARE real! Wait till Laleel "
     "realizes her junior scouts left unredacted drafts right down the block!"),

    (7, "The Quiet Rim Kelp Speculation", -1, "SPATHI|DRUUGE",
     "DEEP-RIM SCANDAL: Do not let that trembling Spathi on Quiet Rim fool you! My dockhands swear "
     "Scout Clench is secretly cornering the Drift's dried-kelp futures market from his bunker and "
     "plotting a hostile takeover of Beta Smiling Reef! Never underestimate a mollusk with a calculator!",
     ""),

    (8, "The Census Machine at Epsilon Motesong", 6, "TALLY|CHMMR|CONCORD",
     "STRANGE MACHINE SIGHTING: Out at Epsilon Motesong (26.5, 15.6, Planet I), an ancient Concord "
     "counting automaton from 'The Tally' still stands clicking mechanical beads for every living and "
     "dimmed star in the galaxy. The Lattice Architects are FURIOUS because its math beats theirs!",
     "You visited the Tally Obelisk at Epsilon Motesong! Did it hand you a stamped census ticket "
     "marking humanity as 'One Highly Improbable Latecomer'?"),

    (9, "A Downed Watch-Skiff", 9, "ARILOU|SYREEN|FIRST_HUSH",
     "SALVAGE RUMOR: Near Brightdoor (180.6, 150.7, Planet I), a First-Hush storm knocked an unmarked "
     "Arilou watch-skiff onto the resin flats. Chief Vance swears its flight recorder holds proof the "
     "Watchers saw the First Hush coming -- and kept the warning sealed.",
     "You found the crashed Arilou skiff at Brightdoor. No wonder Laleel pours three pots of chamomile "
     "a day trying to outrun what her Council left unwarned."),

    (10, "The Zero-Decibel Wedding", 19, "UTWIG",
     "POETIC DRIFT TALE: Freighters passing Tailwake (218.7, 8.3, Planet I) report finding an intact "
     "circle of Bellwright Exile crystal chimes set up for a zero-decibel wedding on the brine shore -- "
     "vows written in light pulses instead of speech so the Stillness wouldn't interrupt the toast.",
     "You saw the Silent Wedding Procession at Tailwake! Proof that even on the edge of the abyss, "
     "people still find time to fall in love and argue over seating charts."),

    (11, "Pre-Schism Dark Roast", 55, "CONCORD|KESH",
     "DIRECTORATE GRIEVANCE: Five hundred and two stars, nineteen talking species, ancient Precursor "
     "locks -- and NOT ONE decent coffee roaster since the Concord of Five Lamps fell! Rumor says "
     "a sealed barrel of pre-Schism dark roast sits in the Kesh depot at Zeta Scrapreach (946.9, 280.6). "
     "If you find it, I will pay you a Directorate finder's bonus!",
     "WAIT -- IS THAT A GENUINE CONCORD DARK-ROAST STAMP FROM ZETA SCRAPREACH?! Even if five thousand "
     "years turned the beans to fossil dust, a Melnorme honors his ledger: accept this finder's bonus "
     "with my deepest caffeinated gratitude!"),
]

# =============================================================================
# 3. 56 AUTHORED FRONTIER SITES (20 Lore Trail Chapters + 36 One-Off POIs)
#    Exact Seed-215908 non-plot, non-wonder, non-dimmed stars!
#    Format: (id, ux10, uy10, planet_idx, star_name, kind, trail_id, chapter, title, report_text, ru_bonus)
#    kind: 1 = Lore Trail (trails 1..5), 2 = One-Off Frontier POI
# =============================================================================
FRONTIER_SITES: list[tuple[int, int, int, int, str, int, int, int, str, str, int]] = [
    # --- TRAIL 1: THE FALL OF THE CONCORD OF FIVE LAMPS (~5,000 ya, 4 chapters) ---
    (0, 4923, 294, 0, "Gamma Braidstar", 1, 1, 1,
     "CONCORD OF FIVE LAMPS I: THE BRONZE CHARTER",
     "CONCORD OF FIVE LAMPS -- CHAPTER 1 OF 4\n"
     "LOCATION: GAMMA BRAIDSTAR I (LAMP ONE)\n\n"
     "BENEATH CYAN MIST STANDS A CARVED BRONZE PILLAR DATED FIVE THOUSAND YEARS AGO.\n"
     "FIVE SEAL-RINGS CROWN THE STONE, YET ONLY FOUR SIGNATORIES REMAIN LEGIBLE:\n"
     "PROTO-VESHARI BELLWRIGHTS, KORRAK CHARTER-MASTERS, MYCELID SPORE-SINGERS, AND\n"
     "THE TALLY CENSUS-CLERKS. THE FIFTH NAME HAS BEEN DELIBERATELY CHISELLED AWAY.\n\n"
     "'BY FIVE LAMPS WE LIGHT THE DRIFT -- FREE SONG, FAIR TOLLS, SHARED CHARTS.'\n"
     "A SCRATCHED MARGIN NOTE POINTS EAST: 'SECOND LAMP LEDGER AT CHIMEHEART (685.8, 57.7).'",
     200),
    (43, 6858, 577, 0, "Chimeheart", 1, 1, 2,
     "CONCORD OF FIVE LAMPS II: THE TARIFF SCHISM",
     "CONCORD OF FIVE LAMPS -- CHAPTER 2 OF 4\n"
     "LOCATION: CHIMEHEART I (LAMP TWO)\n\n"
     "SHATTERED HARBOR-BELLS RING SOFTLY IN THE BRINE WIND BESIDE AN ANCIENT KORRAK TOLLBOOTH.\n"
     "CARVED MINUTES REVEAL HOW THE GOLDEN AGE CRACKED: CORE GUILD-LORDS DOUBLED FUEL TARIFFS\n"
     "ON OUTER RESONANCE LAMPS, AND VESHARI CANTORS ANSWERED BY MUTING HARBOR GUIDE-TONES.\n\n"
     "AT THE BOTTOM OF THE LEDGER: 'EMERGENCY SEED-BARGE LOG AT WATCHFIRE (737.5, 356.2).'",
     250),
    (46, 7375, 3562, 0, "Watchfire", 1, 1, 3,
     "CONCORD OF FIVE LAMPS III: THE SECRET RESCUE",
     "CONCORD OF FIVE LAMPS -- CHAPTER 3 OF 4\n"
     "LOCATION: WATCHFIRE I (LAMP THREE)\n\n"
     "HALF-BURIED UNDER SPORE-CANOPY ROOTS LIES ONE OF TWO KORRAK BARGES THAT BROKE\n"
     "THE EMBARGO -- A RUSTED FUEL HULL WELDED TO A MYCELID SEED-ARK. ITS BLACK BOX\n"
     "PLAYS A WHISPERED CAPTAIN'S LOG: 'GUILD ORDERED US TO LET LAMP THREE STARVE.\n"
     "SCREW THE BOARD -- WE ARE TOWING THE MYCELID SPROUTS OUT BEFORE THE SUN COOLS.\n"
     "TELL NOBODY AT SMILING REEF.'\n\n"
     "FINAL BEACON COORDINATE: 'LAMP FIVE MEMORIAL AT BEACONIS (437.5, 856.2).'",
     250),
    (41, 4375, 8562, 0, "Beaconis", 1, 1, 4,
     "CONCORD OF FIVE LAMPS IV: THE LAST TOAST",
     "CONCORD OF FIVE LAMPS -- CHAPTER 4 OF 4 (COMPLETE!)\n"
     "LOCATION: BEACONIS I (LAMP FIVE)\n\n"
     "A GLASS AMPHITHEATER FACES THE ABYSSAL SEA. FIVE UNLIT LANTERNS CIRCLE A SINGLE\n"
     "INSCRIPTION ETCHED BY A TALLY ARCHIVIST AS THE CONCORD DISSOLVED:\n"
     "'WE DID NOT FALL TO THE STILLNESS. WE FELL BECAUSE WE STOPPED ANSWERING EACH OTHER'S\n"
     "HAILS OVER THREE PERCENT INTEREST. WHICHEVER CAPTAIN RELIGHTS THIS DRIFT --\n"
     "REMEMBER THAT A CHORD NEEDS MORE THAN ONE BELL.' (+400 RU ARCHIVE BONUS!)",
     400),

    # --- TRAIL 2: PRECURSOR SURVEYOR'S DIARY (~250,000 ya, 4 chapters) ---
    (1, 5160, 280, 0, "Gamma Aegis", 1, 2, 1,
     "PRECURSOR SURVEYOR'S DIARY I: SPARKS ON THE CEILING",
     "PRECURSOR SURVEYOR'S DIARY -- ENTRY 1 OF 4\n"
     "LOCATION: GAMMA AEGIS I (~250,000 EARTH YEARS AGO)\n\n"
     "A VITRIFIED QUARTZ DATA-SLAB HUMS AT YOUR PRECURSOR KEEL'S EXACT FREQUENCY.\n"
     "'FIELD ENGINEER ORIN, SURVEY CORPS 7. ARCHON VAEL-ORR TOLD HIGH COUNCIL OUR HEAVY\n"
     "QUASISPACE FREIGHT LANES WERE RAINING SCALDING SPARKS INTO THE LAYER BELOW.\n"
     "COUNCIL VOTED TO FORM A SUBCOMMITTEE AND BURNT OUR LUNCH RATIONS AGAIN.\n"
     "SOMETHING DOWN THERE JUST BLINKED BACK.'\n\n"
     "NEXT SURVEY MARKER: EPSILON LONGREACH (593.7, 393.7).",
     200),
    (36, 5937, 3937, 0, "Epsilon Longreach", 1, 2, 2,
     "PRECURSOR SURVEYOR'S DIARY II: THE HINGE BLUEPRINT",
     "PRECURSOR SURVEYOR'S DIARY -- ENTRY 2 OF 4\n"
     "LOCATION: EPSILON LONGREACH I\n\n"
     "EMBEDDED IN PRECURSOR RELIC BASALT, AN ENGRAVED DIAGRAM SHOWS THREE REALMS STACKED\n"
     "LIKE GLASS PLATES: TRUESPACE, QUASISPACE, AND UNDER-SPACE.\n"
     "'IT IS NOT A MONSTER -- IT IS A SLEEPER WE SCALDED AWAKE. VAEL-ORR DREW THE PALE DOOR\n"
     "NOT AS A PRISON, BUT AS A MUFFLER SO BOTH FLOORS COULD BREATHE. ONLY ONE CATCH:\n"
     "THE HINGE CANNOT STAY SHUT WITHOUT A LIVING ANCHOR.'\n\n"
     "NEXT SURVEY MARKER: EPSILON MOTESONG (26.5, 15.6).",
     250),
    (6, 265, 156, 0, "Epsilon Motesong", 1, 2, 3,
     "PRECURSOR SURVEYOR'S DIARY III: THE QUARTERMASTER JOKE",
     "PRECURSOR SURVEYOR'S DIARY -- ENTRY 3 OF 4\n"
     "LOCATION: EPSILON MOTESONG I\n\n"
     "BESIDE A TALLY CENSUS PILLAR SITS ENGINEER ORIN'S THIRD FIELD CAPSULE:\n"
     "'TODAY WE BURIED THREE SPARE HULL-RIBS FOR WHATEVER YOUNG SPECIES INHERITS THESE STARS.\n"
     "VAEL-ORR INSISTED ON STEPPING INTO THE AMBER WATCH HIMSELF SO HIS CREW COULD GO HOME.\n"
     "HE TOLD US NOT TO LET MORTALS TURN US INTO MARBLE STATUES -- TELL THEM WE LOST OUR\n"
     "WRENCHES AND ARGUED OVER RATIONS JUST LIKE EVERYBODY ELSE.'\n\n"
     "FINAL SURVEY MARKER: THETA THRESHOLD (621.5, 625.5).",
     250),
    (48, 6215, 6255, 0, "Theta Threshold", 1, 2, 4,
     "PRECURSOR SURVEYOR'S DIARY IV: NOTE TO THE SECOND CAPTAIN",
     "PRECURSOR SURVEYOR'S DIARY -- ENTRY 4 OF 4 (COMPLETE!)\n"
     "LOCATION: THETA THRESHOLD I\n\n"
     "THE FINAL QUARTZ SLAB SPEAKS IN ARCHON VAEL-ORR'S OWN HAND:\n"
     "'IF THIS SEAL CRACKS A QUARTER-MILLION YEARS FROM NOW, DO NOT BRING A BIGGER BOMB.\n"
     "BRING STONE THAT REMEMBERS FRIENDSHIP, A VOICE THAT HEARD THE DARK WITHOUT HATING IT,\n"
     "AND ONE CAPTAIN WILLING TO SHARE THE WATCH. TELL ME WHAT RAIN SMELLS LIKE WHEN YOU\n"
     "REACH THE AMBER SANCTUARY.' (+400 RU PRECURSOR ARCHIVE BONUS!)",
     400),

    # --- TRAIL 3: PENITENT DESERTER'S CONFESSION (~20,000 ya & ~300 ya, 4 chapters) ---
    (5, 5338, 355, 1, "Delta Aegis", 1, 3, 1,
     "PENITENT DESERTER I: THE BRONZE OATH",
     "PENITENT DESERTER'S CONFESSION -- PART 1 OF 4\n"
     "LOCATION: DELTA AEGIS II\n\n"
     "A DENTED UR-QUAN BRONZE PAULDRON PINNED TO FERRO-SLAG HOLDS AN ENCRYPTED VOICE-SLIVER:\n"
     "'I WAS LANCE-CAPTAIN VORN OF WARDEN KAEL'S SIXTH PICKET. FOR TWENTY THOUSAND YEARS OUR\n"
     "FLEET KEPT THE PATH OF THE ANCHOR OVER ETA EPHEMERIS, LISTENING TO THE SILENT BASALT\n"
     "AND PRAYING THE TAALO HAD NOT ALL DIED IN ORION SPACE.'\n\n"
     "NEXT CACHE: ALPHA BOWSTRING (683.3, 200.0).",
     200),
    (44, 6833, 2000, 0, "Alpha Bowstring", 1, 3, 2,
     "PENITENT DESERTER II: THE FIRST HUSH CHOICE",
     "PENITENT DESERTER'S CONFESSION -- PART 2 OF 4\n"
     "LOCATION: ALPHA BOWSTRING I\n\n"
     "SCRATCHED INTO OBSIDIAN PLATE BESIDE THREE EMPTY REFUGEE FUEL PODS:\n"
     "'THREE CENTURIES AGO THE FIRST HUSH TOOK FOURTEEN RIM STARS IN ONE SEASON. THREE\n"
     "CHOIR-REFUGEE BARGES DRIFTED INTO OUR EXCLUSION ZONE BEGGING SHELTER. STRICT ANCHOR\n"
     "PROTOCOL REQUIRED TURNING THEM BACK INTO THE FROST. MY CREW VOTED IN SILENCE AND\n"
     "OPENED OUR SHIELD-CORRIDOR ANYWAY.'\n\n"
     "NEXT CACHE: BETA DRIFTWAKE (808.0, 201.1).",
     250),
    (54, 8080, 2011, 1, "Beta Driftwake", 1, 3, 3,
     "PENITENT DESERTER III: THE VOICE IN THE BASALT",
     "PENITENT DESERTER'S CONFESSION -- PART 3 OF 4\n"
     "LOCATION: BETA DRIFTWAKE II\n\n"
     "DEEP BASALT RESONATES WITH A WARM HARMONIC HUM AROUND VORN'S THIRD LOG:\n"
     "'THE NIGHT WE SMUGGLED THOSE REFUGEES PAST THE CORDON, OUR SENSORS CAUGHT A SINGLE\n"
     "DEEP CHORD RISING FROM BENEATH ETA EPHEMERIS -- NOT AN ECHO, NOT A MACHINE. WARM\n"
     "LIVING STONE, SINGING APPROVAL. THE TAALO ARE ALIVE DOWN THERE, CAPTAIN.'\n\n"
     "FINAL CACHE: EMBERHEART (647.9, 754.1).",
     250),
    (49, 6479, 7541, 0, "Emberheart", 1, 3, 4,
     "PENITENT DESERTER IV: KAEL'S MERCY",
     "PENITENT DESERTER'S CONFESSION -- PART 4 OF 4 (COMPLETE!)\n"
     "LOCATION: EMBERHEART I\n\n"
     "THE FINAL BRONZE SLIVER CARRIES TWO SIGNATURES -- LANCE-CAPTAIN VORN AND WARDEN KAEL:\n"
     "'I RETURNED TO FACE COURT-MARTIAL. WARDEN KAEL READ MY LOG, TAPPED THE BASALT CHIP IN\n"
     "HIS GAUNTLET, AND BURIED THE CHARGES UNDER TWENTY MILLENNIA OF SURVEY FILES. IF ANY\n"
     "OUTSIDER EVER BRINGS LIVING TAALO PROOF TO KAEL, TELL HIM VORN'S REFUGEES MADE IT HOME.'\n"
     "(+400 RU PENITENT HONOR BONUS!)",
     400),

    # --- TRAIL 4: A HOLLOWED CHILD'S LETTERS (~300 ya First Hush, 4 chapters) ---
    (4, 4911, 180, 0, "Beta Braidstar", 1, 4, 1,
     "HOLLOWED CHILD'S LETTERS I: TURNING DOWN THE LAMPS",
     "A HOLLOWED CHILD'S LETTERS -- LETTER 1 OF 4\n"
     "LOCATION: BETA BRAIDSTAR I (~300 YEARS AGO, THE FIRST HUSH)\n\n"
     "TUCKED INSIDE A CRIMSON-QUARTZ CAIRN SITS A TINY HAND-SCRAWLED CRYSTAL DISC:\n"
     "'DEAR GRANDMOTHER AT CUNNING: OUR SUN STARTED GOING PURPLE ON THE THIRD WATCH. THE\n"
     "GROWN-UPS SAID WE COULD RUN ON HALF A TANK OR LEARN TO SPEAK IN WHISPERS LIKE THE FROST\n"
     "LIKES. MAMA PAINTED OVER OUR ENGINE LIGHTS SO WE LOOK LIKE A SLEEPING ROCK.'\n\n"
     "NEXT LETTER DRIFTED TOWARD: BETA GLIDERIM (114.0, 184.7).",
     200),
    (10, 1140, 1847, 0, "Beta Gliderim", 1, 4, 2,
     "HOLLOWED CHILD'S LETTERS II: HOW TO WALK IN FROST",
     "A HOLLOWED CHILD'S LETTERS -- LETTER 2 OF 4\n"
     "LOCATION: BETA GLIDERIM I\n\n"
     "FOUND INSIDE A STILL-TUNDRA SHELTER RINGED WITH TINY UNLIT LANTERNS:\n"
     "'DEAR GRANDMOTHER: THE STILLNESS CAME RIGHT OVER OUR RIDGE LAST NIGHT. IT DID NOT SHOUT\n"
     "OR BURN US -- IT FELT LIKE COLD VELVET CHECKING IF OUR HEADS WERE HURTING. WHEN WE\n"
     "KEPT OUR MINDS HUSHED AND SHARED ONE SMALL THOUGHT AT A TIME, IT PASSED US BY.\n"
     "THE OTHERS CALL US THE HOLLOWED NOW. WE ARE NOT DEAD. WE ARE JUST QUIET.'\n\n"
     "NEXT LETTER: GAMMA QUIVER (15.2, 590.0).",
     250),
    (14, 152, 5900, 1, "Gamma Quiver", 1, 4, 3,
     "HOLLOWED CHILD'S LETTERS III: THE SCAVENGERS",
     "A HOLLOWED CHILD'S LETTERS -- LETTER 3 OF 4\n"
     "LOCATION: GAMMA QUIVER II\n\n"
     "CHISELED BESIDE SCORCHED SALVAGE-CLAW TRACKS ON CRIMSON QUARTZ:\n"
     "'DEAR GRANDMOTHER: KESH SALVAGE CLAN BARGES LANDED IN THE DARK AND STOLE OUR VILLAGE\n"
     "MEMORY-BOX WHILE WE WERE SLEEPING. THEY THINK BECAUSE WE WHISPER WE CANNOT WEEP.\n"
     "ONE STATIC CULT MONK GAVE ME A SCRAMBLED RHYME BOOK TO CHEER ME UP. IT MADE NO\n"
     "SENSE AT ALL, WHICH MADE PAPA LAUGH FOR THE FIRST TIME IN A YEAR.'\n\n"
     "FINAL LETTER: EPSILON FARSIGHT (532.9, 953.8).",
     250),
    (42, 5329, 9538, 0, "Epsilon Farsight", 1, 4, 4,
     "HOLLOWED CHILD'S LETTERS IV: IF THE SUN COMES BACK",
     "A HOLLOWED CHILD'S LETTERS -- LETTER 4 OF 4 (COMPLETE!)\n"
     "LOCATION: EPSILON FARSIGHT I\n\n"
     "THE FOURTH CRYSTAL DISC RESTS ON AN AMMONIA-RIME HILL FACING THE CORE:\n"
     "'DEAR WHOEVER FINDS THIS: I AM GROWN NOW. SOME OF US STILL SAIL THE DIMMED STARS AS\n"
     "THE HOLLOWED, KEEPING THE LAMPS LOW SO BELOW STAYS GENTLE. DO NOT PITY US AND DO NOT\n"
     "FORGET US. IF SOME BRIGHT CAPTAIN EVER HEALS THE DOOR, RING ONE SOFT BELL -- NOT TOO\n"
     "LOUD -- SO WE KNOW IT IS SAFE TO OPEN THE SHUTTERS.' (+400 RU MEMORY BONUS!)",
     400),

    # --- TRAIL 5: WATCHMAN'S OFF-LEDGER NOTES (Arilou Watch, 4 chapters) ---
    (2, 4872, 408, 1, "Epsilon Braidstar", 1, 5, 1,
     "WATCHMAN'S NOTES I: THE DRAFT IN THE CELLAR",
     "WATCHMAN'S OFF-LEDGER NOTES -- ENTRY 1 OF 4\n"
     "LOCATION: EPSILON BRAIDSTAR II\n\n"
     "AN UNMARKED ARILOU SILVER BEACON BLINKS BEHIND A FERRO-SLAG RIDGE:\n"
     "'SCOUT LIRA, WINDOW-OPENER FACTION. WARDEN 04 (LALEEL) FORBADE US FROM SHARING QUASISPACE\n"
     "PLUMBING CHARTS WITH DRIFT LOCALS. SHE SAYS MORTALS PANIC WHEN THEY LEARN THE LANTERN\n"
     "IS A NIGHTLIGHT OVER A SLEEPING CELLAR. I SAY THEY DESERVE TO KNOW WHY THE FLOOR CREAKS.'\n\n"
     "NEXT DEAD-DROP: GAMMA ASTROLABE (487.5, 114.5).",
     200),
    (34, 4875, 1145, 0, "Gamma Astrolabe", 1, 5, 2,
     "WATCHMAN'S NOTES II: THE UNDERTOW TOLL",
     "WATCHMAN'S OFF-LEDGER NOTES -- ENTRY 2 OF 4\n"
     "LOCATION: GAMMA ASTROLABE I\n\n"
     "A CRATER-HIDDEN ARILOU LOG PLAYS OVER SOFT FLUTE STATIC:\n"
     "'ANOTHER SKIFF DELAYED THREE DAYS INSIDE QUASISPACE BY THE UNDERTOW COURT. THOSE PRICKLY\n"
     "EDDY-ARISTOCRATS CLAIM EVERY PORTAL JUMP RIPPLES THEIR PARLOR CARPETS AND DEMAND PAYMENT\n"
     "IN STARLIGHT -- WHILE THE ORZ DELIBERATELY STEER US INTO THEIR TOLLBOOTHS FOR SPORT.'\n\n"
     "NEXT DEAD-DROP: BRIGHTDOOR (180.6, 150.7).",
     250),
    (9, 1806, 1507, 0, "Brightdoor", 1, 5, 3,
     "WATCHMAN'S NOTES III: THE CRASHED ARILOU SKIFF",
     "WATCHMAN'S OFF-LEDGER NOTES -- ENTRY 3 OF 4\n"
     "LOCATION: BRIGHTDOOR I (CRASHED ARILOU SKIFF)\n\n"
     "A 300-YEAR-OLD ARILOU SKIFF LIES HALF-SUBMERGED IN GOLDEN RESIN HAZE -- ITS FIRST-HUSH\n"
     "BLACK BOX CRACKED OPEN LONG AGO BY CHIEF VANCE'S TEAM:\n"
     "'COUNCIL DETECTED THE FIRST-HUSH SURGE WEEKS EARLY AND CHOSE NOT TO WARN THOSE FOURTEEN\n"
     "OUTER STARS, FEARING A LOUD EVACUATION WOULD WAKE MORE OF BELOW.'\n\n"
     "TAPED TO THE HULL IS A FRESH NOTE LEFT FIVE EARTH YEARS AGO BY YOUNG SCOUT LIRA:\n"
     "'OUR CRATERIS MONITOR JUST SPIKED AGAIN, AND WARDEN 04 STAMPED IT ORDER 44-NULL.'\n\n"
     "FINAL DEAD-DROP: ALPHA MIRRORGAP (14.6, 95.5).",
     250),
    (8, 146, 955, 1, "Alpha Mirrorgap", 1, 5, 4,
     "WATCHMAN'S NOTES IV: TWO SHIPS ON THE RADAR",
     "WATCHMAN'S OFF-LEDGER NOTES -- ENTRY 4 OF 4 (COMPLETE!)\n"
     "LOCATION: ALPHA MIRRORGAP II\n\n"
     "SCOUT LIRA'S FINAL RECORDING GLOWS AGAINST THE LANTHANUM CRUST:\n"
     "'WE SAW A REBUILT PRECURSOR-RIBBED SHIP CROSS THE SEAM TWICE -- ONCE GOING FORWARD,\n"
     "AND ONCE REACHING BACKWARD THROUGH THE CRACK TOWARD ALPHA PLUMBLINE. LALEEL DID NOT\n"
     "CONCEAL ORDER 44-NULL OUT OF MALICE; SHE WAS TERRIFIED OF WATCHING ANOTHER FRIEND\n"
     "VANISH INTO THE AMBER. FORGIVE AN EXHAUSTED LIGHTHOUSE KEEPER IF YOU CAN.' (+400 RU!)",
     400),

    # --- 36 AUTHORED ONE-OFF FRONTIER POINTS OF INTEREST (Derelicts, Monuments, Oddities, Comedy, History!) ---
    (3, 5014, 584, 0, "Alpha Aegis", 2, 0, 0,
     "THE EMPTY HARVEST-FESTIVAL STATION",
     "FRONTIER ODDITY: AUTOMATED CONCORD FESTIVAL STATION\n"
     "LOCATION: ALPHA AEGIS I\n\n"
     "A FIVE-THOUSAND-YEAR-OLD CONCORD PAVILION STILL SPINS STREAMERS AND PLAYS CHEERFUL\n"
     "HARVEST POLKAS FOR ZERO LIVING GUESTS. A POLITE GREETING DRONE PINS A TARNISHED BLUE\n"
     "RIBBON TO YOUR LANDER READING: 'FIRST PRIZE -- BEST TURNIP IN ABSENTIA.'\n"
     "YOUR CREW RECOVERS 180 RU OF ANCIENT FESTIVAL PRIZE-COINS.", 180),

    (7, 304, 477, 1, "Alpha Motesong", 2, 0, 0,
     "THE TALLY CENSUS OBELISK #007",
     "FRONTIER SITE: THE TALLY CENSUS OBELISK\n"
     "LOCATION: ALPHA MOTESONG II\n\n"
     "A CLICKING BRASS-AND-SLATE AUTOMATON OF THE TALLY COUNTS STARS ON MECHANICAL ABACUS RODS.\n"
     "IT STAMPS YOUR LANDER WITH A RECEIPT: 'SPECIES COUNT: +1 IMPROBABLE LATECOMER.\n"
     "NOTE TO LATTICE ARCHITECTS: OUR BEADS STILL BEAT YOUR PRISMS BY 0.04 PERCENT.' (+160 RU)", 160),

    (11, 384, 2900, 1, "Gamma Herdsman", 2, 0, 0,
     "BELLWRIGHTS' EXILE SILENT CHAPEL",
     "FRONTIER SITE: BELLWRIGHTS' EXILE SANCTUARY\n"
     "LOCATION: GAMMA HERDSMAN II\n\n"
     "SEVEN CAST-IRON BELLS HANG WITHOUT CLAPPERS IN AN AETHER-BLOOM GROVE. A PLAQUE FROM\n"
     "BANISHED VESHARI HERETICS READS: 'A SOFT BELL HEALS MORE THAN A SHOUTING TOWER.\n"
     "TELL CANTOR SOLA HER FORK IS FLAT ONLY BECAUSE SHE LISTENS WITH FEAR.' (+200 RU)", 200),

    (12, 90, 3614, 0, "Zeta Anvilhorn", 2, 0, 0,
     "KORRAK DEBT-COLLECTOR WRECK",
     "FRONTIER DERELICT: KORRAK NOTARY BARGE 'LATE FEE IV'\n"
     "LOCATION: ZETA ANVILHORN I\n\n"
     "WRECKED ON CALCITE SHELL AFTER TRYING TO DELIVER AN OVERDUE FIVE-LAMP BILL TO AN\n"
     "EMPTY STAR. THE CAPTAIN'S LAST ENTRY: 'FACTOR KRAG SAID COLLECT FROM THE CRATER OR\n"
     "DOCK MY PAY. CRATER REFUSED TO SIGN.' SALVAGED 220 RU FROM THE PETTY-CASH SAFE.", 220),

    (13, 291, 4104, 1, "Beta Farlens", 2, 0, 0,
     "STATIC CULT LIMERICK MONOLITH",
     "FRONTIER ODDITY: ARCH-SCRAMBLER NULL-NINE'S SHRINE\n"
     "LOCATION: BETA FARLENS II\n\n"
     "A BROADCAST TOWER HUMMING PURE XENON-BAND STATIC PLAYS ONE LOOPING TRANSMISSION:\n"
     "'THERE ONCE WAS A CAPTAIN FROM SOL / WHO SHOOK UP THE CEILING AND WALL / WE FILED\n"
     "THEIR FORMS / TO QUIET THE STORMS / AND TURNED THEIR GRAND EPIC TO BROTH.' (+150 RU)", 150),

    (15, 750, 6458, 0, "Alpha Falayward", 2, 0, 0,
     "CHOIR-REFUGEE WAY-CAIRN",
     "FRONTIER MONUMENT: CHOIR-REFUGEE CONVOY MARKER\n"
     "LOCATION: ALPHA FALAYWARD I\n\n"
     "PAINTED ON A CYAN-MIST RIDGE IN GLOWING SPORE-CHALK: 'CONVOY THREE PASSED HERE\n"
     "HEADING COREWARD AHEAD OF THE FROST. LEFT FORTY CRATES OF WATER AND ONE WORKING\n"
     "COMPASS FOR WHOEVER FOLLOWS.' (+190 RU OF SALVAGED EMERGENCY SUPPLIES)", 190),

    (16, 375, 6716, 0, "Beta Singularis", 2, 0, 0,
     "KESH SALVAGE CLAN BLACK-BOX STASH",
     "FRONTIER SITE: KESH SALVAGE CACHE\n"
     "LOCATION: BETA SINGULARIS I\n\n"
     "HIDDEN UNDER BLIGHT-VAPOR TARPS SIT CRATES OF STRIPPED STAR-BEACONS TAGGED FOR\n"
     "BLACK-MARKET AUCTION. A GRAFFITI SIGN WARNS: 'KESH CLAN PROPERTY -- MYCELID\n"
     "PREACHERS KEEP OUT.' YOUR CREW LIBERATES THE MEMORY CORES AND 240 RU OF REFINED ORE.", 240),

    (17, 562, 8000, 0, "Alpha Opalcrest", 2, 0, 0,
     "THE QUIETING OF BARGE KESH-SEVEN",
     "FRONTIER DERELICT: ABANDONED KESH SALVAGE BARGE\n"
     "LOCATION: ALPHA OPALCREST I\n\n"
     "A KESH CLAN STRIP-MINER SITS INTACT ON THE PALE OPAL FLATS, ITS REACTOR SHUT DOWN BY\n"
     "HAND. THE BRIDGE LOG GROWS SHORTER EACH DAY AFTER THEY OPENED A FIRST-HUSH BLACK BOX:\n"
     "'DAY 4: CUT THE FLOODLIGHTS. TOO LOUD.' 'DAY 9: TURNED OFF THE RADIO. THE HEADACHE\n"
     "STOPPED.' 'DAY 14: LEAVING THE CRATES UNTOUCHED. WE ARE GOING TO WALK QUIET.'\n"
     "THE FINAL TWELVE ENTRIES ARE COMPLETELY BLANK. (+175 RU INTACT SALVAGE)", 175),

    (18, 104, 9125, 1, "Epsilon Rookspire", 2, 0, 0,
     "ANDROSYNTH THESIS-ADVISOR BEACON",
     "FRONTIER SITE: LAB BUOY 'PROFESSOR HALVORSEN II'\n"
     "LOCATION: EPSILON ROOKSPIRE II\n\n"
     "AN OLD ANDROSYNTH PHASE-BUOY LEFT BY CHIEF VANCE'S GRADUATE TEAM STILL LOGS MINOR\n"
     "QUASISPACE LEAKS WITH SARCASTIC FOOTNOTES: 'ANOMALY STABLE. STILL LESS TOXIC THAN\n"
     "COMMITTEE REVIEW.' RECOVERED 210 RU IN PRECISION SENSOR CRYSTALS.", 210),

    (19, 2187, 83, 0, "Tailwake", 2, 0, 0,
     "THE SILENT WEDDING PROCESSION",
     "FRONTIER MONUMENT: ZERO-DECIBEL WEDDING RING\n"
     "LOCATION: TAILWAKE I\n\n"
     "TWENTY-FOUR CRYSTAL LANTERNS FORM AN AISLE BESIDE THE LUMINOUS BRINE SEA. AN ETCHED\n"
     "GLASS PLATE RECORDS TWO HOLLOWED AND BELLWRIGHT NAMES WED SOLELY IN PULSED STARLIGHT\n"
     "SO BELOW WOULD NOT INTERRUPT THEIR VOWS. YOUR CREW LEAVES A SALUTE. (+160 RU)", 160),

    (20, 2589, 741, 0, "Beta Glasshaven", 2, 0, 0,
     "SPATHI 'FORTRESS OF ETERNAL SAFETY'",
     "FRONTIER ODDITY: ABANDONED SPATHI BUNKER\n"
     "LOCATION: BETA GLASSHAVEN I\n\n"
     "A SIX-INCH-THICK TITANIUM HATCH BEARS SCOUT CLENCH'S NEAT CALLIGRAPHY: 'SAFE PLACE\n"
     "#1 -- ABANDONED AFTER A RUST-PEBBLE ROLLED DOWNHILL AND SOUNDED SUSPICIOUSLY LIKE\n"
     "AN UR-QUAN FOOTSTEP.' INSIDE: THREE CANS OF EMERGENCY KELP AND 150 RU.", 150),

    (21, 2791, 1895, 0, "Gamma Winkstar", 2, 0, 0,
     "PENITENT MEDITATION CAIRN",
     "FRONTIER MONUMENT: BASALT PRAYER-STACK\n"
     "LOCATION: GAMMA WINKSTAR I\n\n"
     "A TOWER OF BALANCED DARK STONES BUILT BY AN IRON PENITENT SCOUT WHO NEVER SPOKE\n"
     "A WORD DURING A CENTURY ON PICKET DUTY. AT ITS BASE: 'WE REMEMBER THE TAALO NOT\n"
     "BECAUSE WE MUST, BUT BECAUSE FORGETTING WOULD FINISH THE DNYARRI'S WORK.' (+200 RU)", 200),

    (22, 2402, 2309, 0, "Beta Fossilrim", 2, 0, 0,
     "PRE-CONCORD SEA-GLASS OBSERVATORY",
     "FRONTIER RUIN: FOSSILRIM DOME\n"
     "LOCATION: BETA FOSSILRIM I\n\n"
     "BENEATH BRINE-GLASS ARCHES, ANCIENT STAR-MAPS PREDATING EVEN THE CONCORD MARK\n"
     "FOURTEEN OUTER STARS THAT LATER WENT DARK IN THE FIRST HUSH -- PROVING THOSE SUNS\n"
     "ONCE SHELTERED BUSY FISHING COLONIES. (+220 RU CHART BOUNTY)", 220),

    (23, 3608, 2637, 0, "Zeta Smiling Reef", 2, 0, 0,
     "KORRAK UNION STRIKE BANNER",
     "FRONTIER ODDITY: SMILING REEF BARGE MUTINY\n"
     "LOCATION: ZETA SMILING REEF I\n\n"
     "NAILED TO A GIANT SPORE-TRUNK: 'SYNDICATE BARGE CREW 19 HEREBY STRIKES FOR WARM\n"
     "GALLEY RATIONS AND HAZARD PAY AGAINST DIMMED-STAR GHOSTS. FACTOR KRAG'S RESPONSE:\n"
     "STRIKE DENIED UNDER SECTION 4, SUBSECTION F.' (+185 RU)", 185),

    (24, 2727, 2951, 1, "Epsilon Lanthorn", 2, 0, 0,
     "DRIFTING ORZ 'PARTY SIGNPOST'",
     "FRONTIER ODDITY: FOLDED BUOY\n"
     "LOCATION: EPSILON LANTHORN II\n\n"
     "A NAVIGATION BUOY TWISTED IMPOSSIBLY INSIDE-OUT WITHOUT CRACKING ITS PAINT DISPLAYS\n"
     "A CHEERFUL CARVING: 'LEFT FOR *HEAVY SPACE* -- RIGHT FOR *SMELLY LAMPS* -- DO NOT\n"
     "FEED THE *UNDERTOW COURT*.' (+190 RU EXOTIC ALLOY)", 190),

    (25, 3000, 3500, 0, "Alpha Lifespore", 2, 0, 0,
     "MYCELID SEED-VAULT BETA",
     "FRONTIER SITE: DORMANT SPORE-BANK\n"
     "LOCATION: ALPHA LIFESPORE I\n\n"
     "SEALED INSIDE A THERMAL TAR-VENT CAPSULE WAIT TEN THOUSAND DORMANT CUNNING FERN\n"
     "SPORES STORED BEFORE THE FIRST HUSH SO EVEN IF CUNNING I FROZE, GREEN LIFE COULD\n"
     "BLOOM AGAIN. YOUR SCIENCE OFFICER LOGS THE VAULT. (+210 RU)", 210),

    (26, 3038, 4083, 0, "Gamma Deepcurrent", 2, 0, 0,
     "LATTICE GEOMETRY DUEL SITE",
     "FRONTIER ODDITY: HEPTAGONAL PROOF-FIELD\n"
     "LOCATION: GAMMA DEEPCURRENT I\n\n"
     "ACROSS THREE MILES OF BRINE-GLASS, TWO LATTICE ARCHITECT FACTIONS CARVED COMPETING\n"
     "SYMMETRY PROOFS WITH ORBITAL LASERS -- ONLY FOR A TALLY DRONE TO SCRATCH 'BOTH\n"
     "WRONG BY ONE STAR' IN THE MARGIN. (+230 RU CRYSTAL SCRAP)", 230),

    (27, 3994, 5185, 0, "Epsilon Throneward", 2, 0, 0,
     "THE FROST-PRESSED ORCHESTRA",
     "FRONTIER MONUMENT: VESHARI FIELD QUARTET\n"
     "LOCATION: EPSILON THRONEWARD I\n\n"
     "FOUR BRONZE HAND-BELLS STAND UPRIGHT IN STILL-TUNDRA ICE WHERE A FIRST-HUSH EVACUATION\n"
     "QUARTET PLAYED UNTIL THE LAST REFUGEE SHUTTLE LIFTED OFF. EVEN WITHOUT WIND, THE\n"
     "BELLS HUM SOFTLY WHEN YOUR LANDER APPROACHES. (+220 RU)", 220),

    (28, 3750, 5833, 0, "Alpha Crownveil", 2, 0, 0,
     "PRECURSOR LOST-WRENCH MONUMENT",
     "FRONTIER ODDITY: ENGINEER'S TOOLBOX\n"
     "LOCATION: ALPHA CROWNVEIL I\n\n"
     "AN INDESTRUCTIBLE QUARTER-MILLION-YEAR-OLD PRECURSOR SPANNER WEDGED IN VERDIGRIS\n"
     "ROCK BEARS A LASER-ETCHED LABEL: 'PROPERTY OF SURVEY CORPS 7 -- DO NOT BORROW\n"
     "WITHOUT SIGNING OUT, VAEL-ORR!' (+250 RU PRECURSOR ALLOY)", 250),

    (29, 3875, 7187, 0, "Alpha Spirehorn", 2, 0, 0,
     "CHORUS ECHO-CANOPY",
     "FRONTIER SITE: SINGING FOREST\n"
     "LOCATION: ALPHA SPIREHORN I\n\n"
     "HOLLOW SPORE-TREES HERE RECORD PASSING RADIO HAILS IN THEIR SAP RINGS. TOUCHING\n"
     "THE BARK REPLAYS FRAGMENTS OF FIVE THOUSAND YEARS OF DRIFT TRAFFIC -- MERCHANTS,\n"
     "LOVERS, POETS, AND ONE VERY LOST SPATHI ASKING FOR DIRECTIONS. (+195 RU)", 195),

    (30, 2535, 8358, 1, "Delta Wyrmdrift", 2, 0, 0,
     "THE UNDERTOW TOLL RECEIPT",
     "FRONTIER ODDITY: QUASISPACE CUSTOMS STONE\n"
     "LOCATION: DELTA WYRMDRIFT II\n\n"
     "AN IRIDESCENT SLIP OF PHASE-CRYSTAL ISSUED BY THE UNDERTOW COURT READS: 'ONE ARILOU\n"
     "SKIFF ASSESSED FOURTEEN LUMENS FOR SPLASHING EDDY SEVEN. UNPAID BALANCE TRANSFERRED\n"
     "TO NEXT PASSING ORION-ARM VESSEL.' (+180 RU)", 180),

    (31, 2588, 8653, 0, "Xi Wyrmdrift", 2, 0, 0,
     "THE RESONANT LOAM AMPHITHEATER",
     "FRONTIER SITE: CONCORD POETRY RING\n"
     "LOCATION: XI WYRMDRIFT I\n\n"
     "FIVE SPECIES ONCE MET ON THIS RESONANT SOIL EVERY TEN YEARS FOR AN UNARMED SONG\n"
     "CONTEST. THE FINAL WINNER'S PLAQUE GOES TO A MYCELID-VESHARI DUET TITLED 'HOW TO\n"
     "OUT-SING A TARIFF AUDITOR.' (+200 RU)", 200),

    (32, 2687, 9000, 0, "Alpha Vesperis", 2, 0, 0,
     "STILLNESS PRESSED-FLOWER VAULT",
     "FRONTIER SITE: QUIET ARCHIVE\n"
     "LOCATION: ALPHA VESPERIS I\n\n"
     "ON RIFT-CHONDRITE ROCK, A CIRCLE OF FROST-GLASS PLAYS BACK THREE SECONDS OF WARM\n"
     "LAUGHTER FROM A STAR DIMMED THREE HUNDRED YEARS AGO -- PROOF THAT EVEN THE STILLNESS\n"
     "NEVER TRULY ERASES WHAT IT PUTS TO SLEEP. (+240 RU)", 240),

    (33, 4747, 221, 0, "Delta Braidstar", 2, 0, 0,
     "LANTERN TEA-CACHE #04",
     "FRONTIER ODDITY: CARETAKER LALEEL'S PRIVATE STASH\n"
     "LOCATION: DELTA BRAIDSTAR I\n\n"
     "BURIED UNDER AETHER-DENSE MOSS SITS AN ARILOU THERMOS SEALED WITH WARDEN 04'S WAX:\n"
     "'EMERGENCY CHAMOMILE RESERVE IN CASE FACTOR KRAG VISITS THE LANTERN AGAIN. DO NOT\n"
     "TELL THE HIGH WATCH.' YOUR CREW LEAVES A THANK-YOU NOTE. (+165 RU)", 165),

    (35, 4221, 1986, 0, "Alpha Blueflash", 2, 0, 0,
     "THE TWIN-WAKE CHRONOMETER",
     "FRONTIER SITE: PHASE-SLIPPED CLOCK\n"
     "LOCATION: ALPHA BLUEFLASH I\n\n"
     "A SALVAGED BRIDGE CHRONOMETER ON THE ISOTOPE SCAR RUNS BACKWARD BY EXACTLY FIVE\n"
     "EARTH YEARS -- DROPPED BY YOUR MIRROR SELF DURING THEIR FIRST PASS NEAR BETA\n"
     "BLUEFLASH. ITS CASING IS WARM TO THE TOUCH. (+230 RU)", 230),

    (37, 4083, 5513, 0, "Gamma Reedlight", 2, 0, 0,
     "KESH SALVAGE BARGE GRAVEYARD",
     "FRONTIER DERELICT: OVERLOADED STRIP-MINER\n"
     "LOCATION: GAMMA REEDLIGHT I\n\n"
     "A KESH CLAN SCAVENGER HULL CRASHED AFTER LOADING TOO MANY STOLEN CONCORD BEACONS.\n"
     "ITS CARGO MANIFEST LISTS TWELVE BUYERS ACROSS SMILING REEF AND ONE ANGRY MYCELID\n"
     "BOUNTY NOTICE. (+260 RU RECOVERED SALVAGE)", 260),

    (38, 5583, 6291, 0, "Alpha Crossway", 2, 0, 0,
     "THE FIVE-LAMP MILEPOST",
     "FRONTIER MONUMENT: GALACTIC CROSSROADS\n"
     "LOCATION: ALPHA CROSSWAY I\n\n"
     "A TALL CALCITE SIGNPOST POINTS IN FIVE DIRECTIONS WITH FADING ARROWS: 'LANTERN\n"
     "SOUTH, SMILING REEF WEST, LONGREACH EAST, CUNNING NORTH, AND ETA EPHEMERIS --\n"
     "PACK A SHIELD.' (+190 RU)", 190),

    (39, 4895, 7041, 0, "Gamma Shifting", 2, 0, 0,
     "STATIC CULT FIRST-HUSH LISTENING POST",
     "FRONTIER SITE: SILENT VIGIL RELAY\n"
     "LOCATION: GAMMA SHIFTING I\n\n"
     "A CRACKED WHITE-NOISE TRANSMITTER STILL BROADCASTS A GENTLE HISS OVER FOURTEEN\n"
     "UNMARKED MEMORIAL STONES. THE FOUNDING MONK'S LOG READS: 'PEOPLE LAUGH AT OUR\n"
     "BLANK FORMS AND GARBLED VERSE. LET THEM LAUGH. WHILE THEY LAUGH, THEY ARE NOT\n"
     "SCREAMING INTO THE DARK, AND THE FROST SLEEPS ONE MORE NIGHT.' (+170 RU)", 170),

    (40, 4958, 7791, 0, "Alpha Twinwake", 2, 0, 0,
     "TWO-SIDED DISTRESS BEACON",
     "FRONTIER SITE: ECHOING SOS BUOY\n"
     "LOCATION: ALPHA TWINWAKE I\n\n"
     "THIS XENON-HAZE BEACON BROADCASTS TWO OVERLAPPING VOICES -- ONE FROM THE FIRST HUSH\n"
     "BEGGING FOR HELP, AND ONE FROM AN IRON PENITENT PICKET ANSWERING: 'HOLD STEADY,\n"
     "LITTLE BARGE. OUR SHIELDS ARE INBOUND.' (+210 RU)", 210),

    (45, 6500, 2458, 0, "Zeta Kestrel", 2, 0, 0,
     "TAALO SONG-STONE FRAGMENT",
     "FRONTIER SITE: RESONANT BASALT SPLINTER\n"
     "LOCATION: ZETA KESTREL I\n\n"
     "A SINGLE PALM-SIZED CHIP OF ETA EPHEMERIS BASALT RESTS ON OBSIDIAN PLATE, STILL\n"
     "VIBRATING AT THE EXACT WARM CHORD THAT CALMS UR-QUAN MINDS. SOMEBODY CARRIED THIS\n"
     "FAR ACROSS THE RIM AS A GOOD-LUCK CHARM. (+240 RU)", 240),

    (47, 6270, 5479, 0, "Beta Curvelens", 2, 0, 0,
     "ANDROSYNTH PHASE-MIRROR LAB",
     "FRONTIER RUIN: CURVELENS OBSERVATORY\n"
     "LOCATION: BETA CURVELENS I\n\n"
     "A FLOODED VIOLET-BRINE DOME WHERE EARLY ANDROSYNTH EXILES TRIED TO PHOTOGRAPH\n"
     "QUASISPACE WITHOUT WAKING THE ORZ. THE FINAL PHOTO SHOWS AN ORZ FINGER GIVING\n"
     "THE CAMERA TWO CHEERFUL THUMBS UP. (+215 RU)", 215),

    (50, 7083, 7993, 0, "Iota Pendulum", 2, 0, 0,
     "THE TALLY CENSUS OBELISK #412",
     "FRONTIER SITE: OUTER-RIM CENSUS ENGINE\n"
     "LOCATION: IOTA PENDULUM I\n\n"
     "STILL TICKING STEADILY OVER A TAR-ABYSS CRATER, THIS TALLY OBELISK DISPLAYS TWO\n"
     "NUMBERS: 'STARS SINGING: 488. STARS REMEMBERED: 14. ACCURACY MARGIN: SUPERIOR TO\n"
     "LATTICE CRYSTALS SINCE CONCORD YEAR ONE.' (+220 RU)", 220),

    (51, 7414, 9124, 0, "Beta Fulcrum", 2, 0, 0,
     "HOLLOWED LANTERN-CAIRN",
     "FRONTIER MONUMENT: HALF-LIT BEACON\n"
     "LOCATION: BETA FULCRUM I\n\n"
     "A RING OF SHADED GLASS HOODS BUILT BY HOLLOWED NOMADS TO LET SHIPS NAVIGATE AT ONE\n"
     "PERCENT BRIGHTNESS WITHOUT WAKING VOID-SHARDS. INSIDE: A MAP OF SAFE QUIET LANES\n"
     "AND 200 RU OF REFINED EMBER-ORE.", 200),

    (52, 9708, 250, 0, "Twinmote", 2, 0, 0,
     "EDGE-OF-THE-DRIFT BAR & FUEL POST",
     "FRONTIER ODDITY: 'THE LAST LAMP' OUTPOST\n"
     "LOCATION: TWINMOTE I (FAR RIM)\n\n"
     "AN ABANDONED CONCORD WAYSTATION AT THE EXTREME EASTERN RIM STILL KEEPS A NEON SIGN\n"
     "BLINKING OVER LUMINOUS BRINE: 'LAST FUEL FOR FORTY THOUSAND LIGHT-YEARS -- NO\n"
     "KORRAK VOUCHERS ACCEPTED.' (+250 RU REGISTER SALVAGE)", 250),

    (53, 9469, 1548, 0, "Beta Loomspire", 2, 0, 0,
     "PRECURSOR AMBER TEST-CELL",
     "FRONTIER SITE: QUARTZ SUSPENSION CHAMBER\n"
     "LOCATION: BETA LOOMSPIRE I\n\n"
     "AN EMPTY QUARTER-MILLION-YEAR-OLD AMBER CAPSULE BUILT TO TEST WHETHER A LIVING MIND\n"
     "COULD ENDURE THE UNDER-SPACE ANCHOR WATCH. SCRATCHED ON THE GLASS IN VAEL-ORR'S\n"
     "HAND: 'IT WORKS. NOW FIND SOMEONE STUBBORN ENOUGH TO STEP INSIDE.' (+275 RU)", 275),

    (55, 9469, 2806, 0, "Zeta Scrapreach", 2, 0, 0,
     "KESH SALVAGE DEPOT & THE COFFEE BARREL",
     "FRONTIER SITE: KESH FREEPORT CACHE\n"
     "LOCATION: ZETA SCRAPREACH I\n\n"
     "AMID STACKED SALVAGE PLATING AND STOLEN CONCORD NAMEPLATES SITS AN UNOPENED LEAD\n"
     "KEG MARKED 'PRE-SCHISM DARK ROAST -- PROPERTY OF FIVE-LAMP HARBOR GUILD.'\n"
     "TRADER KRELL WAS NOT JOKING ABOUT THE COFFEE! (+300 RU CONTRABAND BONUS!)", 300),
]

# =============================================================================
# 4. 14 RICH FRONTIER BIOME SURFACE REPORTS & UNIQUE XENOFAUNA BLURBS
#    Triggered when surveying Rich Frontier worlds so procedural systems feel authored!
# =============================================================================
BIOME_SURVEYS: list[tuple[str, str, str]] = [
    ("Spore-Canopy",
     "TOWERING LUMINESCENT FUNGAL FRONDS FILTER THE STARLIGHT INTO EMERALD TWILIGHT. "
     "MYCELID BOTANISTS CALL THESE CANOPIES 'SINGING ROOFS' BECAUSE WIND THROUGH THE CAPS HUMS IN MINOR FIFTHS.",
     "NATIVE XENOFAUNA: DRIFT-LANTERN MOTHS THAT STORE RADIO ECHOES IN THEIR WING SCALES."),

    ("Rift-Glass",
     "MIRROR-FLAT SHEETS OF VITRIFIED SILICATE REFLECT BOTH TRUESPACE STARS AND FAINT VIOLET "
     "QUASISPACE RIPPLES. LANDER TREADS CHIME LIKE CRYSTAL BOWLS ACROSS THE GLASS FLATS.",
     "NATIVE XENOFAUNA: PRISM-CRABS WHOSE TRANSLUCENT SHELLS REFRACT LASER SCANS INTO RAINBOW ARCS."),

    ("Resonant-Loam",
     "DEEP IRON-RICH SOIL VIBRATES GENTLY BENEATH THE LANDER'S FOOTING, PRESERVING ACOUSTIC "
     "MEMORY FROM THE CONCORD OF FIVE LAMPS ERA. VESHARI BELL-MAKERS PRIZE THIS CLAY FOR MOULDS.",
     "NATIVE XENOFAUNA: CHIME-WORMS THAT BURROW IN SYNCHRONIZED RHYTHM TO WARD OFF SEISMIC PREDATORS."),

    ("Luminous-Brine",
     "SHALLOW BIOLUMINESCENT SEAS GLOW TEAL ALONG SALT-CRUSTED SHORES. EARLY FIVE-LAMP MERCHANTS "
     "NAVIGATED THESE COASTS AT NIGHT WITHOUT RUNNING LIGHTS.",
     "NATIVE XENOFAUNA: PHOSPHOR-RAYS THAT HERD MINERAL PLANKTON INTO GEOMETRIC SPIRALS."),

    ("Pelagic-Drift",
     "ENDLESS ARCHIPELAGOS OF FLOATING PUMICE RAFTS DRIFT ACROSS A DEEP OCEAN WORLD. "
     "CHOIR-REFUGEE SCOUTS ONCE CACHED FRESH WATER ON THESE MOVING ISLANDS.",
     "NATIVE XENOFAUNA: KELP-GLIDERS -- SCOUT CLENCH CLAIMS THEY ARE DELICIOUS, THOUGH NOBODY ELSE AGREES."),

    ("Abyssal-Azure",
     "HIGH-PRESSURE SAPPHIRE TRENCHES AND RAZOR-SHARP CORAL SPIRES DOMINATE THIS WORLD. "
     "HYDRO-VENTS VENT RARE EXOTIC ELEMENTS PRIZED BY FACTOR KRAG'S SHIPYARDS.",
     "NATIVE XENOFAUNA: DEPTH-BELLS -- BIOLOGICAL SONAR MEDUSAE THAT SING CLEAR ACROSS FIVE HUNDRED KILOMETERS."),

    ("Precursor-Relic",
     "WEATHERED QUARTER-MILLION-YEAR-OLD GEOMETRIC TERRACES PEEK THROUGH NATIVE BEDROCK. "
     "YOUR SHIP'S PRECURSOR RIBS RESONATE SOFTLY WHENEVER THE LANDER TOUCHES DOWN.",
     "NATIVE XENOFAUNA: AMBER-BEETLES THAT NEST EXCLUSIVELY INSIDE ANCIENT PRECURSOR HEAT-SINKS."),

    ("Mycelial-Spore",
     "SOFT PURPLE MYCELIUM CARPETS EVERY VALLEY IN AN INTERLOCKING NEURAL MAT RELATED TO "
     "CUNNING'S ANCIENT CHORUS. WALKING HERE FEELS LIKE STEPPING ON WARM VELVET.",
     "NATIVE XENOFAUNA: SPORE-HOPPERS THAT CARRY POLLEN AND TINY ELECTROSTATIC MESSAGES BETWEEN GROVES."),

    ("Stillness-Touched",
     "UNNATURAL FROST-GLASS VEINS STREAK THE CONTINENTS -- SCARS LEFT BY A BRUSH WITH THE "
     "FIRST HUSH THREE CENTURIES AGO. RADIO STATIC DROPS TO ZERO INSIDE THE CRATERS.",
     "NATIVE XENOFAUNA: HUSH-LICHEN THAT THRIVES IN TOTAL SILENCE AND CLOSES ITS PETALS AT ENGINE NOISE."),

    ("Crimson-Quartz",
     "CATHEDRAL-SIZED RUBY QUARTZ SPIRES AMPLIFY SOLAR WIND INTO EERIE AEOLIAN CHORDS. "
     "HOLLOWED NOMADS SOMETIMES CARVE SHELTER ALCOVES DEEP INSIDE THE CRYSTAL ROOTS.",
     "NATIVE XENOFAUNA: QUARTZ-GECKOS WITH SILICON SCALES THAT SPARK WHEN STARTLED."),

    ("Lattice-Sapphire",
     "HEXAGONAL BLUE CRYSTAL BASINS FORM NATURAL OPTICAL LENSES VISIBLE FROM HIGH ORBIT. "
     "LATTICE ARCHITECT SURVEYORS GRADE THESE WORLDS AS PRIME CALIBRATION SITES.",
     "NATIVE XENOFAUNA: FACET-STRIDERS THAT SKATE ACROSS CRYSTAL FLATS ON MAGNETIC LEGS."),

    ("Gilded-Vein",
     "EXPOSED BANDS OF HEAVY NOBLE METALS GLITTER ACROSS CANYON WALLS LIKE FORGED RIBBONS. "
     "KORRAK CLAIM-JUMPERS AND KESH SCAVENGERS CONSTANTLY BICKER OVER MINING RIGHTS HERE.",
     "NATIVE XENOFAUNA: ORE-MOLES WHOSE TUNGSTEN-TIPPED CLAWS CARVE NEAT HEXAGONAL TUNNELS."),

    ("Pale-Opal",
     "MILKY OPALESCENT PLAINS SHIFT COLOR FROM SILVER TO ROSE AS THE STAR CROSSES THE SKY. "
     "CONCORD POETS CALLED THESE WORLDS 'LANTERN MIRRORS.'",
     "NATIVE XENOFAUNA: OPAL-MANTISES THAT CAMOUFLAGE SO COMPLETELY ONLY BIO-SCANNERS SPOT THEM."),

    ("Ammonia-Rime",
     "CRISP FROZEN AMMONIA CRUSTS CRACKLE UNDER LOW-ANGLE STARLIGHT. DESPITE THE BITTER COLD, "
     "SUB-SURFACE THERMAL POCKETS SHELTER HARDY EXTREMOPHILE ECOSYSTEMS.",
     "NATIVE XENOFAUNA: RIME-SKATERS THAT HARVEST STATIC CHARGE FROM BLOWING ICE CRYSTALS."),
]
