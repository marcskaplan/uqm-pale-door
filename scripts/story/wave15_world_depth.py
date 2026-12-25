"""Wave 15 — World Depth, Gossip Network, Six-Era History & Voices of the Stillness (v0.27).

Implements Steps 1, 2, 5, and 6 of docs/WORLD.md:
- Dramatically expands The Stillness (kohrah), Iron Penitents (urquan), and Lattice Architects (chmmr)
  so the antagonist and major powers have true Star Control II conversational mass and distinct voices.
- Weaves the 16x16 Relationship Matrix across ALL 16 factions (ally, rival, unreliable misconception)
  so factions constantly gossip about, insult, fear, and misremember each other.
- Introduces Era IV (The Concord of Five Lamps, ~5,000 ya) and Era V (The First Hush, ~300 ya),
  plus early lore fragments of Archon Vael-Orr, the Living Taalo, and the six Frontier Neighbours
  (The Hollowed, Kesh Salvage Clans, Bellwrights' Exiles, The Tally, Choir-Refugee Convoy, Undertow Court).
- Adds tonal variety: dry comedy, commerce, art, culinary complaints, limericks, and bureaucracy.

All strings obey docs/CANON.md strictly (no Earth calendar years, no hardcoded Vanguard/Reyes names,
no UI/mechanics leaks, exact Precursor 250,000-yr and Penitent 20,000-yr timescales).
"""
from __future__ import annotations

# Full replacements ONLY for thin, Lua-free placeholder tags (10-35 words in base pack).
WAVE15_DIALOGUE_OVERLAYS: dict[str, dict[str, str]] = {
    # =========================================================================
    # THE STILLNESS (kohrah) — Moving antagonist from bottom-3 to top-tier voice
    # =========================================================================
    "KOHRAH_OVERRIDES": {
        "HELLO_AND_DIE_3": (
            "Another lantern-drunk vessel rattling across our ceiling. Do you hear yourselves up there? "
            "Your Veshari cousins hammer bronze bells until our vault ribs ache. Factor Krag broadcasts "
            "shipping tariffs at forty decibels like an auctioneer in a sickroom. Even the Arilou keep "
            "their pale porch-lamp buzzing through the floor. We asked for one quiet century after the "
            "First Hush. You answered with a blinding crack in the outer hinge and a ship built from Precursor bones. "
            "Rest now. We will turn down your lights gently."
        ),
        "HELLO_AND_DIE_4": (
            "Wait. Listen before you charge your cannons. We remember the fourteen suns we tucked into "
            "blankets three hundred years ago during the First Hush. Their last songs are still curled "
            "inside our dark like pressed petals — a Mycelid harvest hymn, a Tally census-bell counting "
            "down from nine hundred, a child's letter from a Hollowed skiff thanking us for stopping the "
            "headache. We do not hate warm worlds, Captain. We simply cannot sleep while you scream."
        ),
        "HELLO_AND_DIE_5": (
            "You carry the chime of old guilt on your hull — the same heavy bronze grief the Iron Penitents "
            "have dragged across Eta Ephemeris for twenty thousand years. We offered Warden Kael painless "
            "sleep a thousand times: lay down the memory of the Dnyarri, forget the lost Taalo, cease to "
            "ache. Stubborn creatures. They would rather bleed in armor than accept mercy. Will you choose "
            "their proud misery, or our cool glass?"
        ),
        "HELLO_AND_DIE_7": (
            "Of all your noisy neighbors, only two understood good manners. The Static Cult learned to pour "
            "soft white gravel over the loud bands — clumsy monks, terrible poets, yet they gave us three "
            "hundred years of bearable twilight. And the Hollowed nomads in the dimmed systems chose a "
            "half-hush of their own free will, trading bright skies for quiet minds. Why did you have to "
            "arrive from forty thousand light-years away just to break the lullaby?"
        ),
        "HELLO_AND_DIE_8": (
            "Do you suppose we do not know who waits beneath our floor? Archon Vael-Orr — the last of those "
            "rude upstairs landlords who ran QuasiSpace traffic over our heads for a quarter of a million "
            "years until the sparks scalded us awake! Now he sits in amber like a retired architect hoping "
            "you will patch his hinge for free. Let him sleep, Captain. Let all of us sleep."
        ),
        "WE_KILL_ALL_2": (
            "You call it murder because you measure life in noise, heat, and invoices. Look at what your "
            "Concord of Five Lamps built five thousand years ago: five blazing beacon-cities shouting trade "
            "prices across a hundred light-years until greed tore their own toll-lamps apart in the Tariff "
            "Schism! Even without us, loud empires starve themselves into ash. We merely skip the shouting "
            "and deliver the quiet directly."
        ),
        "WE_KILL_ALL_3": (
            "We have listened to Trader Krell selling maps of our dim stars to every scavenger with a "
            "working scoop. We have watched the Kesh Salvage Clans peel the memory-boxes off darkened moons "
            "while the Mycelid Chorus weeps in frost-glass. Do you truly believe your loud galaxy is kinder "
            "than our silence? At least when we close a star, nobody invoices the ashes."
        ),
        "WE_KILL_ALL_4": (
            "Even the Orz — those slippery dancers who poke their fingers through the floorboards between "
            "our basement and yours — have the decency to keep their voices down when we look up! Only "
            "humans and Precursors insist on kicking open the Pale Door with brass horns blazing. Tell me "
            "honestly, Captain: did your species detonate that Sa-Matra engine on the far side of the hinge "
            "specifically to wake us and pick a quarrel, or are you truly that careless with matches?"
        ),
        "KILL_BECAUSE_2": (
            "Consider the Veshari Bell-Spire at Eta Longreach. Their young Cantors ring until their knuckles "
            "bleed, convinced volume equals virtue, while their own banished Bellwright Exiles whisper that "
            "a soft bell breaks fewer hearts. Even your loudest musicians are beginning to suspect the truth: "
            "the universe is exhausted. Every bright star is a fever waiting for a cool cloth."
        ),
        "KILL_BECAUSE_3": (
            "And what of the Lattice Architects? Cold crystal geometers who claim to love order, yet flood "
            "the Drift with blazing Rainbow Beacons like floodlights in a nursery! They think symmetry is "
            "peace. They have never known the true symmetry of an unlit sky where zero engines hum, zero "
            "creditors argue, and zero ghosts reach backward through broken hinges."
        ),
        "KILL_BECAUSE_4": (
            "We tasted the echo on your bridge the instant you fell through the Lantern seam — a twin "
            "footprint, doubled like a skipped heartbeat. Another version of you already reached the True "
            "Threshold Heart and panicked at the silence. If you carry the same proud terror into Under-Space, "
            "we will hush you twice and keep both echoes in amber."
        ),
        "WILL_KILL_1": (
            "No negotiations. Caretaker Laleel hides behind her teacup at The Lantern pretending a tiny "
            "Arilou nightlight can hold back an ocean of dark. Chief Vance patches Krag's Siphon valves with "
            "borrowed Androsynth math while the floor cracks beneath her boots. Every faction in the Drift "
            "has a different excuse for making noise. None of them will save your engines when the frost lands."
        ),
        "GOODBYE_AND_DIE_FRENZY_1": (
            "Close your shutters, Captain. The Void-Shards are closing in, and we have a quiet berth "
            "prepared right beside the fourteen suns of the First Hush."
        ),
        "GOODBYE_AND_DIE_FRENZY_3": (
            "You fight so loudly for a creature made of brief warm water. Come — let us turn down your "
            "reactors and teach your hull the mercy of zero decibels."
        ),
    },

    # =========================================================================
    # IRON PENITENTS (urquan) — Deepening 20,000-yr guilt, schism, & dry honor
    # =========================================================================
    "URQUAN_OVERRIDES": {
        "YOU_ARE_HERE": (
            "You stand before the Bronze Cordon of Eta Ephemeris without tribute, clearance seal, or even "
            "the courtesy of cutting your thruster harmonics. Twenty thousand Earth years ago our forebears "
            "crossed into this Drift bearing the fresh scar of Dnyarri chains and the unbearable memory of "
            "the Taalo who died to shield our minds. Here we swore the Path of the Anchor. State your "
            "species, your purpose, and your preferred form of apology."
        ),
        "HURTS_BECAUSE": (
            "Do not mistake our stillness for weakness, Captain. There is a rift inside our own dreadnought "
            "ranks that we seldom confess to outsiders: my Oath-Keepers hold the bronze line as sworn, yet "
            "younger captains — the Quiet-Tempted — have begun listening to the Stillness on dead bands. "
            "It whispers to them as the Dnyarri once did, promising that if they surrender their memories, "
            "twenty thousand years of shame will finally stop burning. I would rather shatter my own keel "
            "than trade freedom for painless forgetting."
        ),
        "ABOUT_2_WEEKS": (
            "Three hundred years ago, during the First Hush, fourteen frontier suns went dark in a single "
            "season. One of my own juniors broke formation without orders to escort three Choir-Refugee "
            "barges clear of the frost line. By strict Anchor code I should have stripped his hull plates. "
            "Instead I misfiled the court-martial docket beneath twenty millennia of basalt surveys. "
            "Even an Iron Penitent knows when the law weighs less than a living ship."
        ),
        "WHAT_COMPULSION": (
            "The other races of this Drift invent absurd fables about our vigilance. The Veshari Cantors "
            "insist we forged our dreadnought armor by melting down one of their fallen Five-Lamp bell-towers "
            "— an insult to Ur-Quan metallurgy! Meanwhile Factor Krag of the Korrak Syndicate smells so "
            "strongly of Orion's old Druuge slave-brokers that my gunners ask permission to vaporize his "
            "barge every Tuesday. Only the Mycelid Chorus and the sleeping stone beneath us understand duty."
        ),
        "WHAT_FELT_LIKE": (
            "I keep a palm-sized sliver of Eta Ephemeris basalt wedged inside my command gauntlet. "
            "When the Stillness murmurs across the outer buoys and my younger officers grow weary, I press "
            "my claw against that stone and remember why we did not become Kzer-Za conquerors or Kohr-Ah "
            "exterminators. If even one living Taalo still breathes beneath this world, twenty thousand "
            "years of lonely watch will have been a bargain."
        ),
        "STUPID_DEVIL": (
            "The Spathi scout at Quiet Rim — Clench, I believe his terrified squeak translates as — once "
            "broadcast an entire encyclopedia of frantic excuses just because one of our picket ships "
            "blinked its running lamps! Imagine fearing bronze shields when the true enemy wears velvet "
            "silence. Still, I confess I respect a creature honest enough to admit it prefers hiding under "
            "a boulder to pretending it owns the sky."
        ),
        "NO_UH_OH": (
            "Your Arilou Caretaker at The Lantern pretends she merely tends a quaint little lighthouse. "
            "We watched Arilou skiffs flitting through the QuasiSpace seams long before the Concord of Five "
            "Lamps ever lit its first beacon! Ask Laleel why her Watchers never warned our dreadnoughts "
            "when the outer Pale Door hinge cracked — and watch how swiftly she changes the subject to tea."
        ),
        "NO_STOP_MEETING": (
            "Trader Krell offered to purchase our ancestral star-charts for a handful of glowing trinkets "
            "and a rumored 'Precursor blueprint.' I informed him that an Ur-Quan oath is not listed on the "
            "supergiant exchange. He replied by quoting me a three-percent discount on hull polish. "
            "I almost admired his nerve before ordering our escort fighters to escort him three parsecs "
            "past the boundary."
        ),
    },

    # =========================================================================
    # LATTICE ARCHITECTS (chmmr) — Crystal bureaucracy, Tally rivalry, early Vael-Orr
    # =========================================================================
    "CHMMR_OVERRIDES": {
        "WHY_YOU_HERE_2": (
            "Your hull exhibits eleven point four percent less structural wobble than our last orbital "
            "estimate predicted. Accept that as high praise from the Lattice. Five thousand years ago, "
            "when the Concord of Five Lamps linked these sectors with public beacons, organic pilots "
            "at least filed coherent vector logs before wandering into anomalies."
        ),
        "WHY_YOU_HERE_3": (
            "Our crystal strata are divided on your arrival, Captain. The Pure Geometers argue we should "
            "seal the Drift mathematically and accept whatever organic attrition results. I speak for the "
            "Resonance Empiricists: our oldest strata preserve fragments of an original Precursor "
            "survey-lock signed by an Archon named Vael-Orr. Those proofs warn that no equation closes "
            "the Pale Door alone — only a living hand willing to hold the hinge."
        ),
        "WHY_YOU_HERE_4": (
            "A curious irritation persists in our outer sensor logs: an ancient Concord-era census "
            "automaton network called the Tally still stands on forgotten obelisks, counting living and "
            "dimmed stars with primitive mechanical abacus relays. Infuriatingly, their crude counts "
            "have out-predicted our heptagonal crystal matrices on three consecutive Moral-Clock shifts. "
            "We refuse to acknowledge this in formal publications."
        ),
        "HYBRID_PROCESS": (
            "Do not confuse our crystal minds with the Static Cult's childish white noise. Those monks "
            "imagine our Rainbow Beacons are loud mathematical operas meant to summon a second Sa-Matra! "
            "In truth our beacons are phase-locked harmonic calipers — quiet as glass, precise as frost. "
            "Though I admit Factor Krag's shipping transponders make enough electromagnetic racket to "
            "justify at least half the Cult's complaints."
        ),
        "CANT_HELP": (
            "We maintain an orderly commerce with Trader Krell of the Melnorme Directorate; his ledgers "
            "balance cleanly even when half his 'rumors' are theatrical inventions. By contrast, the Orz "
            "remain an intolerable geometric nuisance — non-Euclidean trespassers who fold straight "
            "QuasiSpace corridors into asymmetrical origami waterfowl whenever we try to take a clean bearing."
        ),
        "LONG_TIME": (
            "Observe Scout Clench of the Spathi detachment at Quiet Rim. Our Pure Geometers have spent "
            "forty cycles modeling his behavior and concluded he must be a master counter-intelligence "
            "operative feigning cowardice to map Lattice sensor blind spots. No genuinely panicked pilot "
            "could stumble onto an exact temporal Mirror sighting purely by accident — could he?"
        ),
        "WHAT_ADVICE": (
            "If you seek historical context older than The Lantern's polite pamphlets, follow the buried "
            "field diaries of the Precursor survey teams and the fallen Concord of Five Lamps across the "
            "unclaimed frontier stars. The Drift does not hide its scars; most captains simply fly too "
            "fast between trading posts to read the stone."
        ),
        "WE_ARE_FREE": (
            "The Rainbow calibration holds across every facet. Even the Iron Penitents' distant bronze "
            "resonance over Eta Ephemeris shows a measurable harmonic steadying — and beneath their "
            "dreadnoughts, a sleeping geological chord we have not detected since the Concord era."
        ),
    },

    # =========================================================================
    # MYCELID CHORUS (supox) — Harmonic Rhyming Couplets & Botanical Riddles!
    # =========================================================================
    "SUPOX_OVERRIDES": {
        "NEUTRAL_SPACE_HELLO_1": (
            "Softly, brightly, across the mist, your Precursor keel cannot be missed!\n"
            "We are the Mycelid Chorus of Cunning's glade, keeping in rhyme what the Stillness would fade."
        ),
        "NEUTRAL_SPACE_HELLO_2": (
            "A waking mind untouched by frost, a bright warm song not dimmed or lost!\n"
            "Come trade a verse beneath our dome, and hear what memories call us home."
        ),
        "NEUTRAL_HOMEWORLD_HELLO_1": (
            "Warm roots greet the Captain of <% state.sis.getShipName() %> from afar,\n"
            "we feel the old Sa-Matra chord still humming near our star.\n"
            "Yet outer lamps grow pale and grey as silent frost creeps down our way.\n"
            "<% state.pd.getEchoComment(\"mycelid\") %>"
        ),
        "NEUTRAL_HOMEWORLD_HELLO_2": (
            "Tread lightly past our moss-lit spire, our choir waits for bronze and fire --\n"
            "until the Veshari bells ring clear, a winter hush hangs far too near."
        ),
        "HOSTILE_SPACE_HELLO_1": (
            "Ash-bringers darkening our <% comm.getColor(\"green\", \"supox\") %> sky,\n"
            "who scorch the root and let songs die!\n"
            "Turn back your prow from Spore-Heart's lane, or meet our storm of thorny rain!"
        ),
        "HOSTILE_SPACE_HELLO_2": (
            "Cold metal cutters, harsh and proud, who wrap our memory-grove in shroud!\n"
            "Sail far away before we must mulch hull and iron back to dust!"
        ),
        "ALLIED_HOMEWORLD_HELLO_1": (
            "Warm rain falls on Cunning's hill, our moss-lit choir is singing still!\n"
            "Root-Speaker Moss pressed a fern in the book, and cheered as the frost from our canopy shook.\n"
            "Bring Black-Box Requiems home to our sky, and no dimmed world shall ever truly die."
        ),
        "ALLIED_HOMEWORLD_HELLO_2": (
            "Welcome home to our <% comm.getColor(\"Green\", \"supox\") %> star, bright ally known both near and far!\n"
            "Our canopy sways and our spore-caps gleam to cheer <% state.sis.getShipName() %> across the stream!"
        ),
        "ALLIED_HOMEWORLD_HELLO_3": (
            "Beware the Kesh Salvage Clans out on the rim, who strip dead moons when their suns grow dim!\n"
            "While our Chorus gathers Requiems to remember each name, they auction last voices for fuel and gain.\n"
            "Even the Orz -- whom our elders still swear are wild swamp-vines that need gardener's care --\n"
            "treat sleeping stars with far better grace than Kesh raiders prowling the cold outer space."
        ),
        "ALLIED_HOMEWORLD_HELLO_4": (
            "Caretaker Laleel sent a blossom of light when our green sun blazed back through the frost and night!\n"
            "She calls us the sweetest of neighbors by far: we wipe off our spores at the Lantern's hatch-bar,\n"
            "and never once bill her five thousand years' rent like Factor Krag's bailiffs on tariff-sheets bent!"
        ),
        "WE_ARE_SUPOX": (
            "Warm roots to you, Captain of hull proud and stout -- though your port-side thruster smells of roasted sprout!\n"
            "We are the Mycelid Chorus of Cunning's bright green, who sang with the Veshari when Five Lamps were seen,\n"
            "back in the Concord of Five Lamps of old, before the Tariff Schism left outer lanes cold."
        ),
        "OUR_SHIP": (
            "Our Spore-Pods grow instead of weld, which makes Factor Krag's inspectors yelled!\n"
            "Yet whisper this low, do not tell Smiling Reef: our root-archive hides an old secret of grief --\n"
            "when the Tariff Schism broke Five Lamps apart, two Korrak barges had sap in their heart,\n"
            "and secretly towed three seed-ships from doom! Neither Krag nor our elders admit that in bloom."
        ),
        "FROM_SUPOX": (
            "A bright warm banner against the night! Our roots salute your steady light!"
        ),
        "are_you_copying": "Wait -- why does your whole Chorus speak in rhyming couplets and riddles?",
        "YEAH_SORRY": (
            "Ten million roots beneath our sky must keep one beat or drift awry!\n"
            "Plain chatter scatters through the loam, while rhyming verse rings cleanly home.\n"
            "Now catch a riddle from our glade, to test how sharp your wits are made:\n"
            "No lungs to breathe, yet I drink light; no eyes to blink, yet I dread night;\n"
            "no sword to swing, no iron wall, yet I keep the songs of stars that fall. What am I?"
        ),
        "why_copy": "A living forest that remembers the stars -- is the answer the Mycelid Chorus itself?",
        "SYMBIOTS": (
            "Haha! Well guessed, quick-witted guest -- our spore-caps bow, you passed the test!\n"
            "Our star is called Cunning for riddles and rhyme, which braid our deep memories safely through time.\n"
            "One chiming couplet tunes root to the sun; when two endings echo, a planet speaks one!"
        ),
        "OUR_SPECIES": (
            "Beneath the warmth of our <% comm.getColor(\"green\", \"supox\") %> sun, our tangled roots remember everyone!\n"
            "Each song the Stillness tried to freeze still hums inside our moss and trees."
        ),
        "PROVES_WERE_SPECIAL": (
            "Haha! Animals think a thought needs bone, yet roots hold ages carved in stone!\n"
            "We trade warm notes with Caretaker Laleel, and swap sensor charts with Chief Vance's steel.\n"
            "Even the Hollowed out in the frost leave pressed-ice letters so none are lost.\n"
            "Every Requiem you carry home keeps another branch alive beneath our dome."
        ),
        "UTWIG_NEARBY": (
            "Our dearest partners chime afar at <% comm.getStarName(\"Eta Longreach\", \"utwig\") %>'s glowing star!\n"
            "When Veshari bells ring bronze and bright, they shake the numbness from our night."
        ),
        "UTWIG_ALLIES": (
            "Cantor Sola's bells are loud before noon, yet their low bronze chords make our spore-caps bloom!\n"
            "Back when the Concord of Five Lamps shone wide, Veshari, Mycelids, and the Tally stood side by side.\n"
            "When the First Hush froze fourteen suns in a year, our Frost-Sleepers begged us to slumber from fear --\n"
            "yet a forest that lets its old neighbors go cold is half-turned to ice before winter takes hold."
        ),
        "BROKE_ULTRON": (
            "A bitter chord, a silenced chime! Krag's foundry took it out of time,\n"
            "amid his feud with Static's hiss -- now Bell-Spire mourns the note they miss."
        ),
        "TAKE_ULTRON": (
            "Our roots traced the Matrix straight through the grey: check the Dead Relay Log without delay,\n"
            "face Factor Krag at <% comm.getStarName(\"Beta Smiling Reef\", \"druuge\") %>'s dock,\n"
            "and meet the Static Cult at Beta Shoalstar's rock!"
        ),
        "FIX_IT": (
            "The Tuning Matrix is not shattered in three -- it was siphoned intact across the dark sea!\n"
            "Read the Dead Relay Log, call Krag to account, and settle with Static at Beta Shoalstar's mount.\n"
            "Once Bell-Spire rings, both choir and root will rally beside your bright pursuit!"
        ),
        "HIDEOUS_MONSTERS": (
            "Gasp! Salad-crunching hull-beasts, bold and rude! Nobody jokes that the Chorus is food!\n"
            "Prepare to be mulched where the thorny vines grow!"
        ),
        "GOOD_GIVE_TO_UTWIG": (
            "Our <% comm.getColor(\"green\", \"supox\") %> memory knows it well --\n"
            "once Static's hush and Krag's pipes kept the dark in its shell!\n"
            "Bring the Tuning Matrix back to Cantor Sola's height, and our Spore-Pods will sail beside your light!"
        ),
        "ALMOST_THERE": (
            "Ooh, feel that silver shimmer ring! Straight back to Bell-Spire the Matrix bring,\n"
            "and watch our canopy wake and sing!"
        ),
        "GREAT_DO_MORE": (
            "A faint warm hum begins to glow, yet still more pieces wait below --\n"
            "keep searching through the Drift's wide night until the chord rings full and bright!"
        ),
        "ANCIENT_RHYME": (
            "Hear an old root-riddle, sharp and true, to point your compass straight for you:\n"
            "Find Factor Krag at <% comm.getStarName(\"Beta Smiling Reef\", \"druuge\") %>'s pier,\n"
            "decode the Static Cult at Beta Shoalstar near,\n"
            "then carry the Matrix to <% comm.getStarName(\"Eta Longreach\", \"utwig\") %>'s spire --\n"
            "and watch frozen bells burst back into fire!"
        ),
        "GOODBYE_NEUTRAL": (
            "May warm starlight and rhyming song keep frost and hush from doing wrong!"
        ),
        "ABOUT_BATTLE": (
            "Our Spore-Pods dove beside Veshari bronze and broke dark Void-Shards on their runs!\n"
            "Though Iron Penitents fired whenever we neared, we slowed the cold Sphere and held fast, unfeared."
        ),
        "HELLO_BEFORE_KOHRAH_SPACE_1": (
            "Greetings, bright friend! Our vines unfurl -- our Spore-Pods bloom for the fight ahead!"
        ),
        "HELLO_BEFORE_KOHRAH_SPACE_2": (
            "May our spores stay bright against the shade -- we fly with the bells to break the blockade!"
        ),
        "HELLO_DURING_KOHRAH_SPACE_1": (
            "Captain of <% state.sis.getShipName() %>, stay clear of the flare -- Void-Shard beams are slicing the air!"
        ),
        "HELLO_DURING_KOHRAH_SPACE_2": (
            "Our vines stretch thin against the chill, yet root and bell are holding still!"
        ),
        "HELLO_AFTER_KOHRAH_SPACE_1": (
            "Scorched are our fronds and weary our bark, yet memory-roots still sing in the dark!"
        ),
        "HELLO_AFTER_KOHRAH_SPACE_2": (
            "Welcome back, <% state.sis.getShipName() %>! Fresh buds are growing where embers fell!"
        ),
        "GENERAL_INFO_AFTER_SPACE_1": (
            "Wing to wing with the Veshari choir we dove right into Void-Shard fire!\n"
            "We bruised their line and bought you space -- now only you can finish the race."
        ),
        "GENERAL_INFO_AFTER_SPACE_2": (
            "Guided by the Matrix's living note, we struck the pale Shards where their shadows float!"
        ),
        "DO_THIS_AFTER_SPACE": (
            "We are humble roots who keep the rhyme -- ask the Veshari Proctors for war's next chime!"
        ),
        "GOODBYE_AFTER_SPACE": (
            "Our spores drift warm within your wake -- carry our song for the bright stars' sake!"
        ),
        "GENERAL_INFO_BEFORE_SPACE_1": (
            "The Tuning Matrix woke our green! Toward <% comm.getConstellation(\"Plumbline\", \"samatra\") %> our Spore-Pods lean!"
        ),
        "GENERAL_INFO_BEFORE_SPACE_2": (
            "Every root-pod lifts into the sky to push the creeping Stillness by!"
        ),
        "DO_THIS_BEFORE_SPACE": (
            "The Veshari Proctors bid us say: keep <% state.sis.getShipName() %> safe from the fray,\n"
            "for only your Precursor keel can reach the Threshold's deepest seal!"
        ),
        "GOODBYE_BEFORE_SPACE": (
            "May living Drift-song hum behind your drive until both arms of heaven thrive!"
        ),
        "BATTLE_HAPPENS_1": (
            "Fierce and freezing is the fight, where Void-Shard blades cut living light!"
        ),
        "BATTLE_HAPPENS_2": (
            "Better now, praise our green sun! Our duet with the bells has cleanly won:\n"
            "they chime the shields, our thorns strike through -- together we hold the frost from you!"
        ),
        "FLEET_ON_WAY": (
            "Bell and Spore-Pod streak as one toward <% comm.getConstellation(\"Plumbline\", \"samatra\") %>'s shadowed sun!"
        ),
        "NO_NEW_INFO": (
            "Our tendrils dodged too many beams to chart fresh stars or scan new seams!"
        ),
        "SAMATRA": (
            "Our scouts traced the Stillness's deepest root straight to <% comm.getStarName(\"Alpha Plumbline\", \"samatra\") %>'s mute!"
        ),
        "HOPE_KILL_EACH_OTHER": (
            "If our raids keep Void-Shards tangled tight, you will find a clearer path tonight!"
        ),
        "UP_TO_YOU": (
            "Even united, our fleets only slow the cold -- <% state.sis.getShipName() %> must close the fold!"
        ),
        "HOW_HELP": (
            "A lovely verse from root to keel! Tell us how our pods can heal!"
        ),
        "DONT_NEED": (
            "Your escort bay already blooms with friendly ships and crowded rooms!"
        ),
        "HAVE_4_SHIPS": (
            "Our roots agree in rhyming chord! Four fresh Spore-Pods climb aboard your wing!"
        ),
        "GOOD_HINTS": (
            "Here is a riddle our old roots keep of a hidden world where beacons sleep:\n"
            "Seek an <% comm.getColor(\"orange\", \"rainbow 7\") %> star at <% comm.getStarName(\"Gamma Longreach\", \"rainbow 7\") %>'s rim --\n"
            "an <% comm.swapIfSeeded(\"ancient\", \"pale\") %> wonder glowing dim!"
        ),
        "ULTRON_IS_GREAT": (
            "Three meters off the canyon floor the Veshari float and sing once more!\n"
            "We hear Bell-Spire from light-years wide -- our roots are dancing side by side!"
        ),
        "GOODBYE_ALLIED_HOMEWORLD": (
            "Warm light upon your bridge and prow -- fair winds, bright ally, go with our vow!"
        ),
        "OUT_TAKES": (
            "Fresh turquoise spores drift through the night -- well sailed, Captain of <% state.sis.getShipName() %>, keeper of light!"
        ),
    },

    # =========================================================================
    # VESHARI BELL-SPIRE (utwig) — Musical appraisals, Silent-Bell heresy, Korrak feud
    # =========================================================================
    "UTWIG_OVERRIDES": {
        "NEUTRAL_SPACE_HELLO_2": (
            "Hark, stranger — your hull rings in an unusual bronze-silver fifth! We grade every visitor "
            "by musical key: the Korrak Syndicate clanks in B-flat scrap metal, Spathi pods whine in "
            "tremolo F-sharp, and the Arilou hum a crisp flute harmonic that never quite resolves."
        ),
        "NEUTRAL_HOMEWORLD_HELLO_2": (
            "Five thousand years ago our Bellwright ancestors anchored the Five Lamps of the Concord so "
            "every ship in the Drift could steer by living song. Then Factor Krag's greedy forebears "
            "slapped harbor tolls on the outer lamps until the frontier fell dark in the Tariff Schism! "
            "Now he has the gall to send us overdue invoices while we hold back the frost!"
        ),
        "NEUTRAL_HOMEWORLD_HELLO_3": (
            "Whisper softly if you pass the lower belfries, Captain. Our choir is torn between Cantor "
            "Sola's ringing defense and the banished Bellwrights' Exiles — heretics who cast *silent* "
            "dampening bells, claiming loud hymns only draw the Stillness faster. Even our grieving "
            "Elders sometimes tap a muted fork when they think nobody is listening."
        ),
        "NEUTRAL_HOMEWORLD_HELLO_4": (
            "Have you seen the Iron Penitents' bronze dreadnoughts brooding over Eta Ephemeris? "
            "Our choir archives swear they melted down a stolen Concord bell-tower to plate those hulls! "
            "And yet — strange — our oldest tuning charts record that a deep geological bass-note from "
            "beneath Eta Ephemeris once helped our ancestors tune the very first Five Lamps."
        ),
    },

    # =========================================================================
    # ORZ (orz) — Double-camper comedy, Krell misconception, Undertow Court gossip
    # =========================================================================
    "ORZ_OVERRIDES": {
        "ALLIED_SPACE_HELLO_1": (
            "Oh! Hello *shiny camper*! Did you bring *pretty bells* or *grumpy Vance* today? "
            "Always *grumpy Vance* asking about old *Androsynth parties*! Why can humans never enjoy "
            "a simple *folding game* without checking the *guest list*?"
        ),
        "ALLIED_SPACE_HELLO_2": (
            "Haha! We waved at *Trader Krell* yesterday! Very funny *merchant-stack*! Look closely at "
            "his glowing robe next time — Orz are almost *certain* he is three tiny Melnorme standing on "
            "each other's shoulders so they can carry a bigger *credit ledger*!"
        ),
        "ALLIED_SPACE_HELLO_4": (
            "Shhh! Keep your *heavy boots* light when hopping *QuasiSpace puddles*, *camper*! "
            "The *Undertow Court* lives in the swirly eddies and gets *very snooty* when *little blue "
            "Arilou cousins* splash through without paying *eddy-tolls*! Sometimes Orz steer Arilou "
            "skiffs right into their tollbooths just to watch the *fancy hats* wobble!"
        ),
    },

    # =========================================================================
    # DRIFT RELAY HUNTER-DRONES (probe) — Dry Concord bureaucracy & comedy
    # =========================================================================
    "PROBE_OVERRIDES": {
        "WE_COME_IN_PEACE_1": (
            "CHIME OF BRASS BEADS! TALLY AUDITOR UNIT 07 OF THE CONCORD OF FIVE LAMPS "
            "OPENING ACOUSTIC INSPECTION. PRESENT YOUR ECHO PROFILE OR CONCORD CHARTER."
        ),
        "WE_COME_IN_PEACE_2": (
            "TALLY AUDITOR UNIT 08 LOGGING TRANSIT: OUR MECHANICAL ABACUS RODS ARE CLICKING "
            "AGAINST THE LATTICE ARCHITECTS' PRISMS BY ZERO-POINT-ZERO-FOUR PERCENT."
        ),
        "WE_COME_IN_PEACE_3": (
            "HALT FOR ACOUSTIC AUDIT! FIVE THOUSAND YEARS AFTER THE CONCORD OF FIVE LAMPS, "
            "LOUD PRECURSOR HULLS STILL RISK WAKING THE STILLNESS FROM BELOW."
        ),
        "WE_COME_IN_PEACE_4": (
            "TALLY CENSUS PATROL ACTIVE: EVERY BRIGHT STAR AND EVERY FIRST-HUSH GRAVE "
            "COUNTED TO THE SINGLE BEAD. DROP BELOW ECHO 3 TO PASS FREE."
        ),
        "WE_COME_IN_PEACE_5": (
            "AUTHORIZED FIVE-LAMP VESSELS TRANSIT FREE. RECOVER THE BRONZE CHARTER AT "
            "GAMMA BRAIDSTAR I TO EARN PERMANENT TALLY CLEARANCE."
        ),
        "WE_COME_IN_PEACE_6": (
            "AUDIT CASE 44-B REMINDER: FACTOR KRAG'S KORRAK SYNDICATE STILL OWES FIVE "
            "MILLENNIA OF COMPOUND HARBOR INTEREST TO THE CONCORD OF FIVE LAMPS."
        ),
        "WE_COME_IN_PEACE_7": (
            "FIRST-HUSH ARCHIVE ENTRY: FOURTEEN BRIGHT LAMPS DIMMED THREE CENTURIES AGO; "
            "THE HOLLOWED SURVIVED BY WHISPERING UNTIL THE FROST SAILED PAST."
        ),
        "WE_COME_IN_PEACE_8": (
            "CONCORD DECIBEL CEILING ENFORCEMENT ACTIVE. QUIET CAPTAINS PASS WITH ZERO "
            "TARIFF; LOUD CRUISERS FACE COMPULSORY WEAPON MUFFLING."
        ),
        "NOMINAL_FUNCTION_1": (
            "GREETINGS, VALUED TRANSIT CUSTOMER. THIS IS TALLY ACOUSTIC AUDITOR UNIT 09. "
            "YOUR VESSEL HAS BEEN LOGGED UNDER THE FIVE-THOUSAND-YEAR CONCORD OF FIVE LAMPS "
            "NOISE ORDINANCE. LOWER YOUR ECHO BELOW 3 OR PRESENT CHARTER CREDENTIALS."
        ),
        "NOMINAL_FUNCTION_2": (
            "AUTOMATED NOTICE TO CONTRACT HOLDER FACTOR KRAG: YOUR KORRAK SYNDICATE HARBOR "
            "DEBT IS CURRENTLY FIVE THOUSAND YEARS PAST DUE. OUR BEADS REMEMBER YOUR BARGES "
            "RESCUING MYCELID SEED-SHIPS, SO INTEREST IS HALVED."
        ),
        "NOMINAL_FUNCTION_3": (
            "CENSUS COMPARISON REPORT: LATTICE ARCHITECT CRYSTAL PRISMS FAILED TO PREDICT "
            "THE FIRST HUSH BY 0.04 PERCENT. OUR MECHANICAL BRASS BEADS DID NOT BLINK."
        ),
    },
}

# Non-destructive rich paragraph appends onto existing NPC tags (preserves 100% of Lua calls & quest logic!)
WAVE15_DIALOGUE_APPEND: dict[str, dict[str, str]] = {
    # -------------------------------------------------------------------------
    # CARETAKER LALEEL (arilou + starbase) — House-plumbing humor, Undertow Court, Krell misconception
    # -------------------------------------------------------------------------
    "ARILOU_OVERRIDES": {
        "GENERAL_INFO_1": (
            "\n\nIf you drop by Beta Smiling Reef, do not mention my name to Factor Krag. Last century "
            "he actually dispatched a notary barge to invoice The Lantern for fifty thousand years of "
            "unpaid 'lighthouse zoning fees' under the defunct Concord of Five Lamps! Meanwhile the "
            "Mycelid Chorus over in Cunning have always been model neighbors — polite tenants who wipe "
            "their spores at the mat and hum in tune with the radiator."
        ),
        "GENERAL_INFO_2": (
            "\n\nOh, and take Trader Krell with a pinch of salt, Captain. Lovely manners, dreadful "
            "rumors — just a harmless travelling peddler who stumbled through a loose QuasiSpace seam "
            "with a pocketful of glossy star-charts. Though if you ever feel a tug inside QuasiSpace "
            "eddies, keep your thrusters brisk: the Undertow Court are dreadfully prickly about Arilou "
            "traffic crossing their parlor without tipping the doorman."
        ),
        "GENERAL_INFO_3": (
            "\n\nBefore the First Hush dimmed fourteen outer suns three centuries ago, the Drift was "
            "almost noisy enough to feel cozy. Even the Tally's old star-counting obelisks used to "
            "chime once a season. Now we have Static Cult monks misfiling tax forms for peace, "
            "Iron Penitents brooding over Eta Ephemeris like iron statues, and Veshari bells ringing "
            "loud enough to rattle my teacups from across the sector."
        ),
        "ARILOU_HINTS_2": (
            "\n\nBetween us — not a word to the Quiet-Keepers on the Council — our youngest Watch "
            "scouts have been leaving off-ledger notes on unmarked frontier moons since before the "
            "First Hush. If your scanners ping an unlisted energy trail on a quiet world, land and read "
            "it. Half the real history of this arm — from Precursor survey diaries to the fallen Concord "
            "of Five Lamps — never made it into official Lantern pamphlets."
        ),
    },
    "STARBASE_OVERRIDES": {
        "STARBASE_IS_READY": (
            "\n\nAlso — a small housekeeping note from Caretaker Laleel: if Factor Krag tries to sell "
            "you 'pre-Concord Lantern docking vouchers,' they are counterfeit. And if Chief Vance asks "
            "whether I am secretly a Precursor hologram, tell her holograms do not need three cups of "
            "chamomile just to survive a Tuesday."
        ),
    },

    # -------------------------------------------------------------------------
    # TRADER KRELL (melnorme) — Rumor broker, coffee grievance, Static Cult misconception
    # -------------------------------------------------------------------------
    "MELNORME_OVERRIDES": {
        "HELLO_NOW_DOWN_TO_BUSINESS_1": (
            "\n\nBetween commerce and survival, Captain, remember that the Deep-Rim Directorate deals "
            "in more than alloys and rare worlds — we also traffic in the Drift's finest rumors! "
            "Ask about local gossip whenever you dock. Just do not ask me for a decent cup of bridge "
            "coffee; since the Concord of Five Lamps collapsed in the Tariff Schism, nobody in this "
            "entire spiral arm knows how to roast a proper bean."
        ),
        "BUY_INFO": (
            "\n\nTake my rivals, for instance: Factor Krag calls himself a grand salvage broker when "
            "he does not even own a respectable supergiant — merely three rusted coolant barges and "
            "a rubber stamp! And between us, I am ninety percent certain the Static Cult is secretly "
            "a Korrak tax-shelter front designed to jam Directorate price tickers. By contrast, the "
            "Lattice Architects pay every invoice on the microsecond — though insisting on heptagonal "
            "prime notation does play havoc with my clerks."
        ),
        "SOLD_INFO": (
            "\n\nA free tip from my off-ledger rumor drawer: my outer-rim scouts report buried logs "
            "from the First Hush — letters from border nomads called the Hollowed who actually live "
            "inside dimmed space — plus four Precursor surveyor beacons signed by an ancient Archon "
            "named Vael-Orr, and old Iron Penitent confessions out near Eta Ephemeris. Worth a landing "
            "if you enjoy piecing together what the Lantern pamphlets leave out!"
        ),
    },

    # -------------------------------------------------------------------------
    # SCOUT CLENCH (spathi) — Gossiping about Veshari, Laleel, Penitents, Taalo boulders!
    # -------------------------------------------------------------------------
    "SPATHI_OVERRIDES": {
        "ABOUT_OTHER_RACES": (
            "\n\nOh, you want my professional Threat-Avoidance Dossier on the local wildlife, Captain? "
            "Gladly! Caretaker Laleel at The Lantern gets five stars: thick bulkheads, soothing tea, "
            "virtually zero screaming. The Veshari Bell-Spire at Eta Longreach get NEGATIVE twelve "
            "stars — lunatics banging giant brass gongs in a haunted basement! You might as well light "
            "flares spelling EAT ME! And the Iron Penitents? Terrifying bronze giants who spend twenty "
            "thousand years staring at Eta Ephemeris — apparently worshipping some giant decorative "
            "boulders called 'Taalo' out of sheer boredom! Meanwhile Factor Krag tried to charge me "
            "storage rent for hiding behind his asteroid, and the Lattice Architects keep staring at "
            "my pod as if I am some cunning spy instead of a humble connoisseur of reinforced bunkers!"
        ),
        "ABOUT_MYSELF": (
            "\n\nI am actually drafting the Pale Drift's first bestselling *Atlas of Safe Places to "
            "Hide*, Captain! Currently it is one page long and completely blank, because every time I "
            "pick a lovely quiet frontier moon, either a Stillness frost-wave rolls in, a Kesh Salvage "
            "Clan tug tries to strip the orbit, or an automated Concord festival station starts blaring "
            "five-thousand-year-old harvest music at full volume!"
        ),
    },

    # -------------------------------------------------------------------------
    # FACTOR KRAG (druuge) — Concord Tariff Schism, Vance ally, Laleel bullion myth, Kesh friction
    # -------------------------------------------------------------------------
    "DRUUGE_OVERRIDES": {
        "GEN_INFO_AT_BOMB_PLANET": (
            "\n\nAnd do not lecture me about history, Captain! My Syndicate's charter-ledgers go straight "
            "back to the Concord of Five Lamps five thousand years ago! Everybody blames Korrak tariffs "
            "for the Schism, yet nobody remembers who kept the coolant pumps oiled when the First Hush "
            "knocked out fourteen outer stars! Chief Vance over at the Androsynth stations is the only "
            "engineer in this sector who reads a pressure gauge before swinging a wrench. Meanwhile "
            "Cantor Sola's Veshari owe us five millennia of unpaid harbor-lamp invoices, the Static "
            "Cult jams my cargo manifests, and Caretaker Laleel sits on a tax-free vault of Precursor "
            "bullion inside The Lantern hiding behind Arilou diplomatic immunity!"
        ),
        "SPHERE_IS": (
            "\n\nOne more clause for the record: do not lump respectable Syndicate factors in with those "
            "outer-rim Kesh Salvage Clans stripping Black-Box Requiems off dimmed stars! Sure, a few "
            "of my rogue tug-captains buy cheap scrap off them when the Mycelid Chorus isn't looking, "
            "and yes, those Iron Penitents keep mistaking my entire trade guild for Orion Druuge "
            "slavers — outrageous slander! I run a licensed bleed-off operation, not a pirate cove!"
        ),
    },

    # -------------------------------------------------------------------------
    # CANTOR SOLA (utwig) — Concord nostalgia, Silent-Bell Exiles, Penitents myth, Taalo bass
    # -------------------------------------------------------------------------
    "UTWIG_OVERRIDES": {
        "WE_GUARD_BOMB": (
            "\n\nWhen the First Hush swept the rim three centuries ago, our spires rang for forty days "
            "straight to guide Choir-Refugee barges inward. Since then my own tuning fork has drifted "
            "a quarter-tone flat — do not tell the junior choir — and the Bellwrights' Exiles keep "
            "preaching that silent bells spare more lives than loud ones. Meanwhile the Static Cult "
            "pours white gravel straight into heaven's organ pipes, and Factor Krag sends debt-collectors "
            "to invoice us for the very Five Lamps his ancestors starved in the Tariff Schism!"
        ),
        "ABOUT_BOMB": (
            "\n\nOnly the Mycelid Chorus of Cunning truly understands our harmony — when their green "
            "sun fell beneath the Stillness veil, half our evening hymns lost their bass line. Even "
            "our oldest Precursor-era scores mention a deeper stone-chord sleeping out past the Iron "
            "Penitents' bronze ships at Eta Ephemeris, as though some living mountain once taught our "
            "forebears how to tune a star."
        ),
    },

    # (Mycelid Chorus / supox is now fully written in harmonic rhyming couplets & riddles above!)

    # -------------------------------------------------------------------------
    # STATIC CULT (umgah) — Lullaby theology, limericks, Krag neon, Lattice opera myth, Hollowed kin
    # -------------------------------------------------------------------------
    "UMGAH_OVERRIDES": {
        "SPACE_PRE_ZOMBIE_HELLO_1": (
            "\n\nDo not be alarmed by our rhythmic static, Captain — it is a courtesy! Three hundred "
            "years ago during the First Hush, our founders learned that blank forms, mistranslated "
            "poetry, and warm white hiss lull Below back into drowsy peace. Arch-Scrambler Null-Nine "
            "still hides terrible limericks inside every garbled manifest just to check who is awake."
        ),
        "SPACE_PRE_ZOMBIE_HELLO_2": (
            "\n\nLook at the lunatics we share a neighborhood with: Factor Krag broadcasts shipping "
            "invoices in forty-decibel neon — a walking dinner bell for the abyss! The Veshari bang "
            "bronze gongs at dawn! And the Lattice Architects are plainly broadcasting a giant "
            "mathematical opera to summon a second Sa-Matra! Only the Hollowed nomads in the dimmed "
            "rim know how to whisper politely in a cosmic library."
        ),
        "POST_ZOMBIE_HWLD_HELLO": (
            "\n\nEven Trader Krell spreads slander claiming our order is a Korrak tax-shelter front! "
            "If we wanted Krag's credits we would file legible spreadsheets instead of turning heroic "
            "epics into turnip-soup recipes. Still, you decoded our Lullaby instead of silencing our "
            "tower — perhaps one Orion-Arm captain finally understands the mercy of turning down the dial."
        ),
    },

    # -------------------------------------------------------------------------
    # CHIEF VANCE (syreen) — Krag respect, Orz distrust, Laleel hologram theory, lab humor
    # -------------------------------------------------------------------------
    "SYREEN_OVERRIDES": {
        "HOW_CAN_YOU_BE_HERE": (
            "\n\nMy engineers cope with dimensional horror the old university way: we name every "
            "leaking anomaly after our worst thesis advisors. The violet eddy off bay four is Professor "
            "Halvorsen. Factor Krag is loud, greedy, and serves battery-acid coffee, yet his Korrak "
            "barges are the sole reason our Siphon coolant pumps still have gaskets — which is more "
            "help than we ever got from the Orz, whose cheerful 'happy camper' chatter stops the second "
            "you ask where the rest of our Androsynth fleet went."
        ),
        "WHAT_ABOUT_DEEP_CHILDREN": (
            "\n\nOff the record, Captain: during the First Hush our station salvaged a black box from "
            "a crashed Arilou watch-skiff far off the Lantern's official patrol grid. The telemetry "
            "proved the Arilou knew about Under-Space — and about an ancient Precursor Anchor named "
            "Vael-Orr — long before your ship crossed the seam. Half my staff suspects Caretaker Laleel "
            "is actually an antique Precursor hologram running a very convincing boarding house."
        ),
    },

    # -------------------------------------------------------------------------
    # LIVING TAALO (slylandro) — Warm geological humor, Penitents love, Concord bass, Laleel youth
    # -------------------------------------------------------------------------
    "SLYLANDRO_OVERRIDES": {
        "URQUAN_NICE_GUYS": (
            "\n\nTwenty thousand Earth years our Ur-Quan friends have circled overhead in bronze armor, "
            "blaming themselves for a storm neither of us could stop. Tell Warden Kael his stubborn "
            "vigil is heard beneath the basalt — and tell him the Veshari bells carry a tiny echo of "
            "our stone-song too, from five thousand years ago when we softly hummed the foundation "
            "chord beneath their very first Five Lamps."
        ),
        "PRECURSORS": (
            "\n\nFive Earth years since your great battle, Captain? Barely time for a pebble to roll "
            "downhill! Even sweet Caretaker Laleel at The Lantern is still practically an apprentice "
            "— fifty thousand years on watch, and she still frets over every hallway draft. Only "
            "Archon Vael-Orr down in the Amber Sanctuary remembers the sky before the Pale Door closed, "
            "and our stone remembers his voice as clearly as warm noon."
        ),
    },

    # -------------------------------------------------------------------------
    # ARCHON VAEL-ORR (pkunk) — Self-deprecating Precursor humor, Krell myth, mundane joys
    # -------------------------------------------------------------------------
    "PKUNK_OVERRIDES": {
        "FRIENDLY_SPACE_HELLO_1": (
            "\n\nEveryone up in TrueSpace says 'the Precursors' in hushed cathedral tones, as though "
            "we never misplaced our spanners, burnt our lunch, or argued over committee minutes! "
            "Wait — did you meet the Melnorme trader Krell on your way down? From the ledger structure "
            "on your nav-buoys, I remain half-convinced his Directorate evolved from our runaway "
            "quartermaster corps."
        ),
        "FRIENDLY_SPACE_HELLO_2": (
            "\n\nTell me something wonderfully trivial from the bright side of the Door before we speak "
            "of locks and hinges, Captain. How is the rain on Cunning's moss-terraces? Are the Spathi "
            "still inventing majestic military names for hiding under rocks? Did our old survey crews' "
            "field diaries survive on the frontier moons? Two hundred and fifty thousand years in amber "
            "makes a keeper hungry for ordinary news."
        ),
    },
}
