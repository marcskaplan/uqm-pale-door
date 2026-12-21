# -*- coding: utf-8 -*-
"""World, star map, device, ship, cutscene, and lander lore overrides for
The Ur-Quan Masters: Beyond the Pale Door (The Pale Drift).
"""

# 131 constellation/star group renames matching indices 0..130 of base/gamestrings.txt
# (Index 128 is Sol -> Lantern!)
CONSTELLATION_RENAMES = {
    "Vega": "Starveil",
    "Antliae": "Vesperis",
    "Apodis": "Ashveil",
    "Aquarii": "Chimeward",
    "Aquilae": "Cinderwing",
    "Arae": "Auralis",
    "Arietis": "Loomspire",
    "Aurigae": "Driftwake",
    "Trianguli": "Trivector",
    "Caeli": "Glasshaven",
    "Camelopardalis": "Longreach",
    "Cancri": "Tidepool",
    "Brahe": "Kestrel",
    "Kepler": "Alabaster",
    "Copernicus": "Helioshard",
    "Capricorni": "Galehorn",
    "Carinae": "Keelstar",
    "Cassiopeiae": "Throneward",
    "Tucanae": "Reedlight",
    "Cephei": "Crownveil",
    "Ceti": "Deepcurrent",
    "Crateris": "Threshold",
    "Circini": "Compass",
    "Columbae": "Falayward",
    "Chandrasekhar": "Singularis",
    "Sagittae": "Quiver",
    "Cygnus": "Silverwing",
    "Corvi": "Rookspire",
    "Chamaeleonis": "Shifting",
    "Equulei": "Foaldrift",
    "Delphini": "Eddyline",
    "Doradus": "Giltfin",
    "Monocerotis": "Spirehorn",
    "Crucis": "Crossway",
    "Eridani": "Riverglass",
    "Fornacis": "Kilnlight",
    "Geminorum": "Twinwake",
    "Altair": "Highwatch",
    "Antares": "Emberheart",
    "Horologii": "Pendulum",
    "Hydrae": "Coilreach",
    "Andromedae": "Chainbreak",
    "Groombridge": "Waystone",
    "Lacertae": "Scalebright",
    "Leonis": "Sunmane",
    "Hyades": "Veshara",
    "Leporis": "Swiftfoot",
    "Librae": "Fulcrum",
    "Lipi": "Wispfold",
    "Lyncis": "Farsight",
    "Fomalhaut": "Beaconis",
    "Menkar": "Jawdeep",
    "Microscopii": "Lensing",
    "Draconis": "Wyrmdrift",
    "Orionis": "Anchorhead",
    "Normae": "Plumbline",
    "Octantis": "Sextant",
    "Ophiuchi": "Coilsong",
    "Muscae": "Glimmerfly",
    "Pavonis": "Opalcrest",
    "Pegasi": "Riftwing",
    "Persei": "Scrapreach",
    "Phoenicis": "Ashbloom",
    "Pictoris": "Prismis",
    "Piscium": "Shoalstar",
    "Hyginus": "Trenchlight",
    "Puppis": "Sternwake",
    "Pyxidis": "Lodestar",
    "Reticuli": "Lattice",
    "Arianni": "Threadspin",
    "Sagittarii": "Bowstring",
    "Scorpii": "Stingveil",
    "Sculptoris": "Chisel",
    "Scuti": "Aegis",
    "Serpentis": "Braidstar",
    "Sextantis": "Astrolabe",
    "Tauri": "Anvilhorn",
    "Telescopii": "Farlens",
    "Bootis": "Herdsman",
    "Olber": "Nightgap",
    "Centauri": "Paleridge",
    "Ptolemae": "Ephemeris",
    "Gorno": "Cinderfall",
    "Velorum": "Sailsong",
    "Virginis": "Sporevale",
    "Volantis": "Gliderim",
    "Vulpeculae": "Smiling Reef",
    "Lalande": "Mistport",
    "Luyten": "Redwhisper",
    "Indi": "Ochre",
    "Lacaille": "Mirrorgap",
    "Giclas": "Shale",
    "Krueger": "Motesong",
    "Lyrae": "Bellstring",
    "Wolf": "Houndstar",
    "Saurus": "Fossilrim",
    "Raynet": "Weavepoint",
    "Zeeman": "Splitline",
    "Vela": "Palewake",
    "Mira": "Pulseheart",
    "Cerenkov": "Blueflash",
    "Mersenne": "Primestar",
    "Maksutov": "Curvelens",
    "Klystron": "Resonance",
    "Metis": "Cunning",
    "Mensae": "Tabletop",
    "Illuminati": "Lanthorn",
    "Vitalis": "Lifespore",
    "Herculis": "Pillar",
    "Gruis": "Cranewing",
    "Squidi": "Inkwell",
    "Almagest": "Codex",
    "Alcor": "Twinmote",
    "Algol": "Winkstar",
    "Betelgeuse": "Echohold",
    "Aldebaran": "Watchfire",
    "Achernar": "Endstream",
    "Procyon": "Threshold Key",
    "Rigel": "Frostpoint",
    "Bellatrix": "Ironvow",
    "Mizar": "Saddlelight",
    "Hyperion": "Highdrift",
    "Regulus": "Crownpoint",
    "Organon": "Chimeheart",
    "Pollux": "Mirrorborn",
    "Capella": "Hearthstar",
    "Deneb": "Tailwake",
    "Canopus": "Pilotstar",
    "Sirius": "Brightdoor",
    "Sol": "Lantern",
    "Arcturus": "Keeper",
    "Lentilis": "Grainlight",
}

# Specific index overrides in base/gamestrings.txt (verified against 813-entry mm-0.8.5-content.uqm)
GAMESTRINGS_INDEX_OVERRIDES = {
    # QuasiSpace portal exit descriptions (indices 133..147)
    133: "To 409.1 : 774.8 (Near Wyrmdrift)",
    134: "To 318.4 : 490.6 (Near Throneward)",
    135: "To 921.1 : 610.4 (Near Keeper)",
    136: "To 567.3 : 120.7 (Near Chisel)",
    137: "To 191.0 : 92.6 (Near Paleridge)",
    138: "To 860.7 : 15.1 (Near Trivector)",
    139: "To 5.0 : 164.7 (Near Nightgap)",
    140: "To 611.7 : 413.1 (Near Cunning)",
    141: "To 565.8 : 971.2 (Near Farsight)",
    142: "To 230.2 : 398.8 (Near Cranewing)",
    143: "To 11.2 : 940.9 (Near Starveil)",
    144: "To 775.2 : 890.6 (Near Fulcrum)",
    145: "To 36.8 : 633.2 (Near Compass)",
    146: "To 973.5 : 315.3 (Near Scrapreach)",
    147: "To 585.0 : 621.3 (Near Threshold)",
    # Devices (indices 150..177)
    150: "Pale Door Key",
    151: "Echo Translator",
    152: "Harmonic Core",
    153: "Flare Stabilizer",
    154: "Chime Sphere",
    155: "Resonance Helix",
    156: "Crystal Spindle",
    157: "Cracked Chime",
    158: "Cracked Chime",
    159: "Cracked Chime",
    160: "Great Chime",
    161: "Spore Pod",
    162: "Static Beacon",
    163: "Signal Relay",
    164: "Anchor Log I",
    165: "Anchor Log II",
    166: "Anchor Log III",
    167: "Stillness Ward",
    168: "Memory Spore",
    169: "Memory Spore",
    170: "Memory Spore",
    171: "Echo Shuttle",
    172: "Drift Specimen",
    173: "Override Cipher",
    174: "Anchor Core",
    175: "Precursor Tuning",
    176: "Rift Filament",
    177: "Rift Relay",
    # Special planet label
    390: "The Threshold",
    # Lantern system planets & moons (indices 405..420, matching gensol.c 6-planet order)
    405: "Shards of Falay",
    406: "Beacon Hollow",
    407: "Lantern Prime",
    408: "Drifter's Veil",
    409: "Still Deep",
    410: "Quiet Rim",
    411: "Jade Eddy",
    412: "Amber Ring",
    413: "Ember Rim",
    414: "Lantern Tether",
    415: "Wisp I",
    416: "Wisp II",
    417: "Wisp III",
    418: "Wisp IV",
    419: "Glass Moon",
    420: "Pale Moon",
    # Key story locations & UI strings (indices 437..475)
    437: "The Threshold",
    438: "New Sol",
    439: "Rift Relay",
    440: "Spire-Home",
    441: "The Source",
    442: "Clench's Refuge",
    443: "Bell-Spire",
    444: "Spore-Heart",
    445: "Korrak Prime",
    446: "Krell's Depot",
    447: "Echo Vault",
    464: "- Pale Drift Chart 2159 -",
    465: "- Pale Drift Constellations -",
    466: "- Drift Homeworlds -",
    467: "- Precursor Beacon Worlds -",
    468: "The Lantern",
    469: "Caretaker Laleel",
    470: "Outfit Vanguard",
    471: "Lantern Dockyard",
    472: "Depart Lantern",
    475: "Caretaker Laleel",
}

# Reimagined Ship & Faction Name Tables (preserving exact entry counts!)
SHIP_TEXT_OVERRIDES = {
    "base/ships/utwig/jugger.txt": [
        "Veshari", "Veshari", "Veshari",
        "Resonator", "Resonator",
        "Cantor", "Tollis", "Chime-I", "Vesper", "Bellsong",
        "Overtone", "Soli", "Dorian", "Peal", "Aurelia",
        "Hush", "Klang", "Vela", "Tonal", "Cadence",
        "Choral", "Lumen",
        "|-2|VESHARI", "|-2|RESONATOR",
        "Crystal bell-craft.\nLong-chord beams & hum-shield.",
    ],
    "base/ships/druuge/mauler.txt": [
        "Korrak", "Korrak", "Korrak",
        "Dredger", "Dredger",
        "Rivet", "Slag", "Grinder", "Tallow", "Cinder",
        "Krag", "Vex", "Scrap-9", "Barge", "Grit",
        "Smelt", "Tongs", "Bellows", "Clinker", "Rust",
        "Hulk",
        "|-2|KORRAK", "|-2|DREDGER",
        "Armored foundry-barge.\nSlag-shrapnel recoil cannon.",
    ],
    "base/ships/supox/blade.txt": [
        "Mycelid", "Mycelid", "Mycelid",
        "Spore-Pod", "Spore-Pod",
        "Hypha", "Lichen", "Cap-IV", "Marrow", "Pollen",
        "Bloom", "Tendril", "Rhizome", "Canopy", "Frond",
        "Loom", "Bramble", "Nectar", "Grove", "Chorus",
        "Thallus",
        "|-2|MYCELID", "|-2|SPORE-POD",
        "Fungal manta-craft.\nTwin bio-spores & drift-jets.",
    ],
    "base/ships/syreen/penetrator.txt": [
        "Androsynth", "Androsynth", "Androsynth",
        "Echo", "Echo",
        "Vance", "Keller", "Nadia", "Tark", "Sora",
        "Linden", "Corin", "Hal", "Maren", "Dax",
        "Juno", "Bram", "Tessa", "Orin", "Lyra",
        "Echo-7",
        "ANDROSYNTH", "ECHO",
        "Lead-shielded interceptor.\nTwin stilettos & echo pulse.",
    ],
    "base/ships/urquan/dreadnought.txt": [
        "Penitent", "Penitent", "Penitent",
        "Anchorite", "Anchor.",
        "Warden 9", "Warden 42", "Warden 88", "Warden 15", "Warden 43",
        "Warden 71", "Warden 66", "Warden 18", "Warden 23", "Warden 89",
        "Warden 3", "Warden 47", "Warden 10", "Warden 78", "Warden 52",
        "Warden 21",
        "PENITENT", "ANCHOR.",
        "Oathbound iron-gold cruiser.\nTwin lances & 3-drone wing.",
    ],
    "base/ships/kohrah/marauder.txt": [
        "Stillness", "Stillness", "Stillness",
        "Void-Shard", "V-Shard",
        "Null 11", "Null 17", "Null 37", "Null 23", "Null 7",
        "Null 13", "Null 19", "Null 29", "Null 31", "Null 41",
        "Null 43", "Null 3", "Null 5", "Null 47", "Null 53",
        "Null 83",
        "STILLNESS", "V-SHARD",
        "Obsidian herald of Below.\nPlasma-burst saws & hush-nova.",
    ],
    "base/ships/chmmr/avatar.txt": [
        "Architect", "Architect", "Architect",
        "Conduit", "Conduit",
        "Prism-I", "Vector", "Octave", "Lattice", "Axiom",
        "Facet", "Chime-IX", "Node-4", "Harmonic", "Spire",
        "Quartz", "Helios", "Crystalline", "Aegis", "Vertex",
        "Chorus",
        "|-1|ARCHITECT", "|-1|CONDUIT",
        "Diamond lattice sentinel.\nPrism beam & 4 zap-nodes.",
    ],
    "base/ships/umgah/drone.txt": [
        "Static Cult", "Static Cult", "Cult",
        "Broadcaster", "Broadcast.",
        "Carrier-1", "Hiss", "Crackle", "Vox-7", "Tuner",
        "Relay-B", "Squelch", "Subband", "Aether", "Buzz",
        "Noise-9", "Antenna", "Chirp", "Pulse", "Static",
        "Feedback",
        "|-2|STATIC", "|-2|DRONE",
        "Signal dish-craft. Jagged\nstatic cone & phase-blink.",
    ],
    "base/ships/slylandro/probe.txt": [
        "Drift Relay", "Drift Relay", "Relay",
        "Relay Drone", "Drone",
        "BEACON-01", "BEACON-02", "BEACON-03", "BEACON-04", "BEACON-05",
        "BEACON-06", "BEACON-07", "BEACON-08", "BEACON-09", "BEACON-10",
        "BEACON-11", "BEACON-12", "BEACON-13", "BEACON-14", "BEACON-15",
        "BEACON-16",
        "DRIFT", "RELAY",
        "Hexagonal survey beacon.\nArc-lightning & auto-pivot.",
    ],
}

# Intro slideshow TFI replacements (exact 32 TFI blocks in base/cutscene/intro/intro.txt)
INTRO_TFI_REPLACEMENTS = [
    "THE UR-QUAN MASTERS:\nBEYOND THE PALE DOOR",
    "An original total-conversion story\nbuilt on UQM MegaMod 0.8.5",
    "Based on the open-source legacy\nof Fred Ford & Paul Reiche III",
    "Four years after the fall\nof the Sa-Matra...",
    "Year 2159. Peace held across\nthe Orion Arm...",
    "Until the Arilou Lalee'lay sent\na desperate, midnight summons.",
    "Falayalaralfali was slipping\nout of its TrueSpace eddy.",
    "Something from Below was pulling\ntheir sanctuary into darkness.",
    "Your Precursor flagship answered\nthe call through the Pale Door...",
    "Alongside an Arilou Waystation,\na Melnorme Bridge-Trader...",
    "...and one terrified Spathi\nstowaway.",
    "Halfway through QuasiSpace,\na catastrophic fatigue-storm struck.",
    "The corridors of reality tore\nopen like wet paper...",
    "...flinging your ships forty\nthousand light-years from Sol.",
    "No star charts matched.\nNo Earth beacons answered.",
    "Only a pale, mist-wrapped cluster\nof unknown suns lay ahead.",
    "Caretaker Laleel named this\nuncharted exile: The Pale Drift.",
    "Here, vast Still Zones spread\nquietly between the stars...",
    "Where whole civilizations go\nNumb -- losing memory and will.",
    "And here, the Arilou whispered\na confession centuries old...",
    "They had not called you by\naccident.",
    "They brought humanity through\nthe Pale Door for one reason:",
    "Human minds carry a fierce,\nchaotic static the Stillness\ncannot erase.",
    "Now the Lantern Waystation\norbits a lonely yellow star.",
    "Your flagship, the Vanguard,\nstands fueled and ready.",
    "To seal the Bleed -- and reopen\nthe Long Door Home --",
    "You must recover the Five\nHarmonic Anchors across the Drift.",
    "Unite crystal bell-makers, scrap\nlords, fungal archivists, and\nforgotten Ur-Quan Penitents...",
    "Uncover the surviving Androsynth\nhiding in lead-lined bunkers...",
    "Trace the Precursor evacuation\ntrail toward an Eleventh Rainbow World...",
    "Confront the Voice of Below\nat the Threshold itself...",
    "And light the Pale Drift before\nthe galaxy forgets its own name.",
]

# Ending slideshow TFI replacements (exact 42 TFI blocks in base/cutscene/ending/final.txt)
FINAL_TFI_REPLACEMENTS = [
    "When the Resonance Pulse cleared,\na silver light filled the bridge.",
    "I thought the Threshold had\ntaken us at last.",
    "Then the hull groaned back to\nlife, humming with crystal song.",
    "...and Caretaker Laleel's voice\ncrackled over the comm.",
    "For the first time in millennia,\nan Arilou was laughing out loud.",
    "Tell the crew to hold on,\nshe said -- the Anchor held!",
    "Our escape pod had ridden the\nharmonic shockwave clean out of\nthe collapsing Still Zone.",
    "We had been adrift in the\nPale Wake for six quiet days...",
    "...before a Veshari Resonator\nand an Androsynth Echo hauled\nus home.",
    "The collapse of the Threshold\nspire had shattered the Bleed...",
    "...sealing the tear where the\nVoice of Below drank the stars.",
    "Across forty thousand light-years,\nthe expanding Still Zones halted.",
    "...and the Numbness lifted from\nFalayalaralfali like morning fog.",
    "Even the Iron Penitents lowered\ntheir shields in silent salute.",
    "Their two-century Path of the\nAnchor was finally fulfilled.",
    "Laleel asked me to step onto\nthe Lantern's observation deck.",
    "There was something burning in\nthe void she wanted me to see.",
    "I pulled myself up from Sick Bay\nand looked through the viewport.",
    "...beyond the docking rings of\nthe Lantern Waystation...",
    "Where the dark rift had throbbed\nfor a thousand empty centuries...",
    "Laleel smiled and told me the\nFive Harmonic Anchors were\nsinging in perfect unison.",
    "With the Precursor Core and the\nMycelid star-maps aligned,",
    "the Long Door Home was opening\nat last.",
    "With a flare of incandescent\nblue-white QuasiSpace fire...",
    "...a stable, shimmering archway\nbloomed between the stars.",
    "...and through it shone the warm,\nfamiliar constellations of Sol.",
    "As we watched, ships from every\ncorner of the Drift gathered.",
    "Veshari bells, Korrak barges,\nMycelid pods, and Androsynth\nsurvivors stood side by side.",
    "The Pale Drift was no longer\na graveyard of forgotten worlds...",
    "...it was a bridge between two\narms of the living galaxy.",
    "We stayed at Lantern Prime long\nenough to refit the Vanguard...",
    "...and share one last mug of\nKrell's overpriced Bridge tea...",
    "...while Archivist Vance logged\nthe final Echoes of exile.",
    "...until the day we crossed the\nPale Door back toward Earth.",
    "I will never forget that bright\narchway against the dark.",
    "Wait, Captain -- what happened\nto the Eleventh Rainbow World?",
    "Yeah! Did the Precursors really\nleave a trail past the Drift?",
    "And what did Scout Clench do\nwhen he saw Earth again?",
    "Well... we meant to fly straight\nhome to Sol Station...",
    "...but Krell's beacon chart lit\nup with one last signal beyond\nthe far rim...",
    "...calling out from a star\nno human chart had ever named.",
    "That, my friends, is a voyage\nfor another star-chart.",
]

# Planetary Discovery Logs (base/lander/energy/*.txt) - exact entry count per file!
LANDER_TEXT_OVERRIDES = {
    "base/lander/energy/androsynth_ruins.txt": [
        "LOG FRAGMENT -- ANDROSYNTH ECHO BUNKER 01:\n"
        "Lead-lined domes half-buried in ash. Unlike the dead ruins back in Orion,\n"
        "these consoles still hum with warm reactor power. A scratched warning reads:\n"
        "'DO NOT OPEN THE BLUE CHANNELS. BELOW LISTENS THROUGH CURIOSITY.'",
        "LOG FRAGMENT -- ARCHIVIST VANCE'S RECORD:\n"
        "'When the Orz came for our colonies, twenty-four ships jumped blindly into\n"
        "a QuasiSpace tear. We emerged here, forty thousand light-years from Sol.\n"
        "We learned why the Bleed spared us: we wrapped our minds in static.'",
        "LOG FRAGMENT -- FINAL TRANSMISSION:\n"
        "'If any human ship ever crosses the Pale Door, look for our Echo Vault\n"
        "in the Echohold constellation. Bring resonance shielding. The Stillness\n"
        "is already turning the Arilou quiet.'",
    ],
    "base/lander/energy/excavationsite.txt": [
        "PRECURSOR ANCHOR EXCAVATION:\n"
        "Immense crystalline pylons jut from the bedrock, etched with the same\n"
        "harmonic wave-math found aboard the Vanguard. This site was an ancient\n"
        "Anchor Foundry -- part of a Precursor evacuation ring leading past\n"
        "the Pale Drift toward an uncharted Eleventh Rainbow World.",
    ],
    "base/lander/energy/stele.txt": [
        "IRON PENITENT OATH-STELE:\n"
        "Carved into solid neutronium in archaic Ur-Quan script:\n"
        "'We are neither Kzer-Za nor Kohr-Ah. We rejected both the Slave Shield\n"
        "and the Eternal Cleansing. We chose the Third Doctrine: THE PATH OF\n"
        "THE ANCHOR. Until the Bleed is sealed, we hold the Threshold Watch.'",
    ],
    "base/lander/energy/ultron.txt": [
        "THE CRACKED GREAT CHIME:\n"
        "Nestled inside a shattered glass reliquary lies the Veshari's sacred\n"
        "Harmonic Resonator -- the Great Chime. Its crystal lattice is fractured,\n"
        "silencing the counter-frequency that once kept Still Zones out of\n"
        "Veshari space. With three matching crystal components, it can sing again.",
        "RECOVERED ARTIFACT -- CRACKED CHIME:\n"
        "Even broken, the Great Chime emits a faint musical pulse that clears\n"
        "sensor fog and pushes back the eerie silence of the Pale Drift.",
    ],
    "base/lander/energy/utwigbomb.txt": [
        "HARMONIC CORE VAULT:\n"
        "Resting on suspended magnetic needles is a Precursor Harmonic Core --\n"
        "the centerpiece of the Five Anchors. Calibrated to resonant frequencies,\n"
        "it does not merely explode: it collapses a Still Zone tear from within\n"
        "and seals the Threshold against the Voice of Below.",
    ],
    "base/lander/energy/moonbase.txt": [
        "LANTERN TETHER -- RIFT RELAY:\n"
        "An automated Arilou-Precursor signal pylon anchored to Lantern Tether.\n"
        "Its diagnostic screen blinks steady pale green: 'WAYSTATION TETHER\n"
        "ONLINE. QUASISPACE DRIFT FACTOR: 40,118 LY. STILLNESS MARGIN: STABLE.'\n"
        "No hostile forces remain here -- only the hum of the Pale Door beacon.",
    ],
    "base/lander/energy/precursorbase.txt": [
        "PRECURSOR WAYFARER ARCHIVE:\n"
        "Rows of dormant star-charts illuminate as your lander approaches.\n"
        "The Precursors did not vanish by accident: they retreated through a\n"
        "chain of Rainbow Beacons when the first Stillness fissure cracked open\n"
        "deep below QuasiSpace. The Vanguard's hull shares their anchor-alloy.",
    ],
    "base/lander/energy/motherark.txt": [
        "ANDROSYNTH ECHO ARK:\n"
        "A colossal lead-clad sleeper vessel wedged into the canyon floor.\n"
        "Thousands of preserved Androsynth consciousness-cores wait inside,\n"
        "shielded from the Bleed by humming magnetic cages.",
        "ARK NAVIGATION LOG:\n"
        "'Only an Echo Shuttle piloted by Archivist Vance's crew can wake the\n"
        "dormant cores safely without drawing the attention of the Stillness.'",
    ],
    "base/lander/energy/sundevice.txt": [
        "FLARE STABILIZER RECOVERED:\n"
        "A Precursor solar-modulation engine capable of bending coronal plasma\n"
        "into a blinding harmonic flare. In the Pale Drift, such bursts shatter\n"
        "the sensory hush of Stillness patrols and awaken dormant Mycelid groves.",
    ],
    "base/lander/energy/taalodevice.txt": [
        "STILLNESS WARD RECOVERED:\n"
        "Built by an extinct Drift civilization that resisted the Numbness for\n"
        "three thousand years. Its spinning torus projects chaotic neural static\n"
        "across a starship's hull, rendering the crew immune to Below's whisper.",
    ],
    "base/lander/energy/sphere.txt": [
        "CHIME SPHERE DETECTED:\n"
        "A flawless five-centimeter orb of singing rose-quartz, vibrating at\n"
        "precisely the harmonic interval missing from the Veshari Great Chime.",
        "CHIME SPHERE SECURED:\n"
        "Lander telemetry confirms the sphere harmonizes cleanly with the\n"
        "Vanguard's Precursor hull plating.",
    ],
    "base/lander/energy/spindle.txt": [
        "CRYSTAL SPINDLE DETECTED:\n"
        "A spiraling prism of clear Precursor quartz. When held near the hull,\n"
        "it bends faint QuasiSpace light into a spectrum of eleven bands.",
        "CRYSTAL SPINDLE SECURED:\n"
        "One of the three lost resonators needed to mend the Veshari Great Chime.",
    ],
    "base/lander/energy/aquahelix.txt": [
        "RESONANCE HELIX RECOVERED:\n"
        "A double-braided cylinder of luminescent sea-blue alloy. Its internal\n"
        "fluid sings softly in response to human brainwaves -- the final key to\n"
        "restoring the Veshari Great Chime.",
    ],
    "base/lander/energy/syreenvault.txt": [
        "IRON PENITENT STABILIZER VAULT:\n"
        "Massive blast doors stamped with the crossed-anchor sigil of the Third\n"
        "Doctrine seal this subterranean hangar. Inside wait dozens of pristine\n"
        "warships and the Anchor Stabilizer Matrix.",
        "VAULT ACCESS DENIED:\n"
        "The Warden seals will not yield to brute force. Only the Androsynth\n"
        "Echo Shuttle -- or an Oath of the Anchor -- can unlock the bay.",
        "VAULT UNSEALED:\n"
        "The blast doors part with a deep resonant chime. The dormant fleet's\n"
        "reactors ignite in pale cyan light, ready to stand against the Bleed!",
    ],
    "base/lander/energy/urquanwreck.txt": [
        "PENITENT ANCHORITE WRECKAGE:\n"
        "The sundered hull of an Iron Penitent dreadnought that fought a Stillness\n"
        "Void-Shard to a standstill centuries ago. Its black-box log still plays:\n"
        "'THE ANCHOR CORE SURVIVED. DELIVER IT TO THE LANTERN OR THE THRESHOLD.'",
        "ANCHOR CORE SALVAGED:\n"
        "Your lander extracts the intact Precursor-forged Anchor Core from the\n"
        "wreck's shielded engineering bay.",
    ],
    "base/lander/energy/ruins.txt": [
        "PALE DRIFT RUINS:\n"
        "Weathered spires of pale glass stand silent beneath an alien sky.\n"
        "There are no scorch marks, no signs of war -- only tables set for meals\n"
        "no one finished when the Stillness drifted through and took their names.",
    ],
}

from .wave1_landers import LANDER_WAVE1_OVERRIDES
from .wave2_stragglers import GAMEOVER_TFI_OVERRIDES

LANDER_TEXT_OVERRIDES.update(LANDER_WAVE1_OVERRIDES)

