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
    # Devices (indices 150..177) — Crisp 2-word labels that never overlap 16x16 artifact icons
    150: "Pale Key",
    151: "Echo Link",
    152: "Harmonic Core",
    153: "Abyssal Siphon",
    154: "Quartz Node",
    155: "Echo Helix",
    156: "Phase Prism",
    157: "Tuning Shard",
    158: "Tuning Shard",
    159: "Tuning Shard",
    160: "Tuning Matrix",
    161: "Spore Pod",
    162: "Static Beacon",
    163: "Korrak Log",
    164: "Taalo Stone",
    165: "Hull Blueprints",
    166: "Orz Phase Key",
    167: "Phase Lens",
    168: "Black Box",
    169: "Black Box",
    170: "Black Box",
    171: "Echo Shuttle",
    172: "Drift Sample",
    173: "Vindicator Signet",
    174: "Anchor Core",
    175: "Rift Tuning",
    176: "Rift Coil",
    177: "Mirror Link",
    812: "|-2|FUSED HARMONIC |-1|CORE",
    # Special planet label
    390: "Shadow Spire",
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
    438: "Echo Vault",
    439: "Rift Relay",
    440: "Spire-Home",
    441: "The Source",
    442: "Spathi Refuge",
    443: "Bell-Spire",
    444: "Cunning I",
    445: "Korrak Prime",
    446: "Krell's Depot",
    447: "Echo Vault",
    464: "- Pale Drift Chart -",
    465: "- Pale Drift Constellations -",
    466: "- Drift Homeworlds -",
    467: "- Precursor Beacon Worlds -",
    468: "The Lantern",
    469: "Caretaker Laleel",
    470: "Outfit Flagship",
    471: "Lantern Dockyard",
    472: "Depart Lantern",
    475: "Caretaker Laleel",
    # Brand-new Pale Drift 5.0 Flagship Upgrades (PC Outfit Menu: 480..493)
    480: "Drift Lander",
    481: "Rift Thruster",
    482: "Gyro Vanes",
    483: "Stasis Pod",
    484: "Salvage Bay",
    485: "Fuel Cell",
    486: "Quasi FuelPod",
    487: "Drift Refinery",
    488: "Veshari Core",
    489: "Rift Repeater",
    490: "Singular Lance",
    491: "Hellfire Plasma",
    492: "Phase-Lock AI",
    493: "Antimatter Bomb",
    # Brand-new Pale Drift 5.0 Flagship Upgrades (3DO Outfit Menu: 494..507)
    494: "DRIFT LANDER",
    495: "RIFT THRUSTER",
    496: "|1|GYRO VANES",
    497: "STASIS POD",
    498: "|1|SALVAGE BAY",
    499: "|-1|FUEL CELL",
    500: "|1|QUASI FUELPOD",
    501: "DRIFT REFINERY",
    502: "|-1|VESHARI CORE",
    503: "RIFT REPEATER",
    504: "|-1|SINGULAR LANCE",
    505: "|1|HELLFIRE PLASMA",
    506: "PHASE-LOCK AI",
    507: "ANTIMATTER BOMB",
    # Brand-new Pale Drift 6.0 Exotic Planet Classifications (50 rocky/exotic worlds: 329..378)
    329: "Calcite-Shell",
    330: "Yttrium-Vein",
    331: "Aether-Dense",
    332: "Lanthanum-Crust",
    333: "Precursor-Relic",
    334: "Ammonia-Rime",
    335: "Ferro-Slag",
    336: "Isotope-Scar",
    337: "Pale-Opal",
    338: "Cyan-Mist",
    339: "Vitriol-Sea",
    340: "Caustic-Salt",
    341: "Brine-Glass",
    342: "Spore-Canopy",
    343: "Verdigris-Core",
    344: "Obsidian-Plate",
    345: "Abyssal-Azure",
    346: "Xenon-Haze",
    347: "Luminous-Brine",
    348: "Rift-Chondrite",
    349: "Stillness-Touched",
    350: "Grav-Anvil",
    351: "Rift-Glass",
    352: "Ash-Drift",
    353: "Under-Scar",
    354: "Umbral-Night",
    355: "Ember-Shroud",
    356: "Pale-Crater",
    357: "Gilded-Vein",
    358: "Aether-Bloom",
    359: "Ion-Tempest",
    360: "Deep-Basalt",
    361: "Precursor-Beacon",
    362: "Rift-Shattered",
    363: "Lattice-Sapphire",
    364: "Mycelial-Spore",
    365: "Drift-Monolith",
    366: "Still-Tundra",
    367: "Cinder-Cradle",
    368: "Viridian-Reef",
    369: "Blight-Vapor",
    370: "Flux-Dynamo",
    371: "Pelagic-Drift",
    372: "Resonant-Loam",
    373: "Tar-Abyss",
    374: "Violet-Brine",
    375: "Resin-Haze",
    376: "Crimson-Quartz",
    377: "Furnace-Caldera",
    378: "Rust-Expanse",
    # Brand-new Pale Drift 6.0 Exotic Gas Giants (381..389)
    381: "Azure Aether-Giant",
    382: "Teal Drift-Giant",
    383: "Spore-Cloud Giant",
    384: "Ashen Mist-Giant",
    385: "Amber Furnace-Giant",
    386: "Rift-Vortex Giant",
    387: "Crimson Below-Giant",
    388: "Stillness-Nebula Giant",
    389: "Solar-Corona Giant",
    # Pale Drift Exotic Minerals (replacing classic SC2 fictional ores)
    307: "Rift Singularities",
    312: "Pale-Drift Nodules",
    320: "Threshold Ash",
    321: "Harmonic Helices",
    322: "Stillness Shards",
    # Default flagship / captain naming defaults
    529: "Vindicator",
    530: "Reyes",
    # Flagship Manifest weapon tier labels (615..617)
    615: "rift-arc",
    616: "lance",
    617: "hellfire",
    # Brand-new Pale Drift 6.0 Surface Xenofauna (26 original alien lifeforms: 747..772)
    747: "Lumen-Coral",
    748: "Aether-Frond",
    749: "Spore-Vent",
    750: "Thorn-Lasher",
    751: "Prism-Monolith",
    752: "Phase-Ribbon",
    753: "Glass-Urchin",
    754: "Gloom-Ooze",
    755: "Choral-Jelly",
    756: "Rift-Stalker",
    757: "Static-Swarm",
    758: "Pulse-Hopper",
    759: "Cinder-Mite",
    760: "Shard-Hound",
    761: "Void-Manta",
    762: "Spark-Dart",
    763: "Drift-Moth",
    764: "Mycelid-Squid",
    765: "Ocular-Strider",
    766: "Ash-Fowl",
    767: "Resonance-Vine",
    768: "Lure-Polyp",
    769: "Amber-Cyst",
    770: "Stillness-Wisp",
    771: "Relic-Golem",
    772: "Abyssal-Leviathan",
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
        "The Tally", "The Tally", "Tally",
        "Tally Auditor", "Auditor",
        "TALLY-07", "TALLY-08", "TALLY-09", "TALLY-10", "TALLY-11",
        "TALLY-12", "TALLY-13", "TALLY-14", "TALLY-15", "TALLY-16",
        "TALLY-17", "TALLY-18", "TALLY-19", "TALLY-20", "TALLY-21",
        "TALLY-22",
        "CONCORD", "TALLY",
        "Concord acoustic auditor.\nArc-dampener & auto-pivot.",
    ],
    "base/ships/zoqfotpik/stinger.txt": [
        "The Hollowed", "Hollowed", "Hollowed",
        "Whisper-Skiff", "Whisper",
        "Mara", "Lanth", "Vesper", "Hearth", "Cinder",
        "Barrow", "Moss-4", "Candle", "Sleet", "Rime",
        "Wick", "Shelter", "Glimmer", "Quiet", "Ember",
        "Lamp-V",
        "|-2|HOLLOWED", "|-2|WHISPER",
        "Frosted stealth skiff.\nFlechette spray & thermal lance.",
    ],
    "base/ships/thraddash/torch.txt": [
        "Kesh Clans", "Kesh Clans", "Kesh",
        "Torch-Cutter", "Cutter",
        "Rask", "Spanner", "Weld", "Slag-4", "Goggles",
        "Prybar", "Rivet", "Arc-9", "Bellows", "Cutter",
        "Tongs", "Spark", "Scrap", "Gasket", "Nozzle",
        "Clamp",
        "|-1|KESH CLAN", "|-1|CUTTER",
        "Nimble salvage runner.\nPlasma bolt & torch afterburner.",
    ],
    "base/ships/ilwrath/avenger.txt": [
        "Bell-Exiles", "Bell-Exiles", "Exiles",
        "Null-Chime", "Null-Skiff",
        "Vex", "Clapper", "Shroud", "Dampen", "Vesper-0",
        "Mute", "Counter", "Shadow", "Tarnish", "Bronze",
        "Still-7", "Hush", "Octave", "Nadir", "Cowl",
        "Chime-0",
        "|-1|BELL-EXILE", "|-1|NULL-CHIME",
        "Cloaked counter-bell craft.\nPhase shroud & dampening wave.",
    ],
    "base/ships/yehat/terminator.txt": [
        "Undertow", "Undertow", "Undertow",
        "Arbiter", "Arbiter",
        "Vero", "Bailiff", "Docket", "Writ-7", "Gavel",
        "Eddy-3", "Scale", "Assize", "Brevit", "Quorum",
        "Statute", "Ledger", "Censor", "Vortex", "Bench",
        "Seal-9",
        "|-1|UNDERTOW", "|-1|ARBITER",
        "Dimensional tribunal wing.\nTwin edict bolts & ward shield.",
    ],
}

# Tight Opening Intro (~40s, Captain's POV only, strict chronological order, zero Arilou/Lantern spoilers!)
# Mid- and late-game unreliable reveals trigger dynamically via STORY_INTERLUDES below.
INTRO_TITLE_BEATS = [
    ("THE UR-QUAN MASTERS:\nBEYOND THE PALE DOOR", 2600),
    ("An original sequel on UQM 0.8.5\nAfter the fall of the Sa-Matra", 2800),
    ("Honoring the open-source legacy\nof Fred Ford & Paul Reiche III", 2400),
]

INTRO_SCENES = [
    {
        "frame": 0,  # intro-000.png (Sa-Matra exploding after the Utwig bomb)
        "tfc": "C85818",
        "beats": [
            ("You returned to Earth a hero\nafter shattering the Sa-Matra\nand ending the Ur-Quan war.", 3800),
            ("Yet where the Utwig bomb tore\nthat dreadnought apart, something\nstrange was quietly brewing.", 3800),
        ],
    },
    {
        "frame": 1,  # intro-001.png (Growing pale rift swallowing stars in Crateris)
        "tfc": "5028A8",
        "beats": [
            ("A pale rift was spreading through\nTrueSpace from the Sa-Matra site,\nexpanding in every direction.", 3800),
            ("Delta, Beta, and Gamma Crateris\ndimmed and began dying out, one\nstar after another swallowed dark.", 4000),
        ],
    },
    {
        "frame": 2,  # intro-002.png (Precursor-built flagship approaching the edge of the rift)
        "tfc": "505070",
        "beats": [
            ("With your Ur-Quan war experience,\nthe Alliance chose you to probe\nthe edge of the Crateris anomaly.", 3800),
            ("They built you a Precursor hull\nfitted with every relic and\nartifact the Alliance could gather.", 3800),
        ],
    },
    {
        "frame": 3,  # intro-003.png (Flagship sucked in 5 years to the day, stripped & thrown through)
        "tfc": "7828A8",
        "beats": [
            ("Holding a cautious perimeter,\nyou stayed clear of the core --\nuntil the rift suddenly surged.", 3800),
            ("Five Earth years to the day after\nthe Sa-Matra fell, it dragged you\nin, tore weapons bare, and shut.", 4000),
        ],
    },
]

# Keep flat list helper for any legacy tooling inspecting intro text
INTRO_TFI_REPLACEMENTS = (
    [txt for txt, _ in INTRO_TITLE_BEATS]
    + [txt for sc in INTRO_SCENES for txt, _ in sc["beats"]]
)

# 5 Interspersed Mid-Game Story Cutscenes (triggered automatically as the story unfolds!)
STORY_INTERLUDES = [
    {
        "id": 1,
        "slug": "interlude1",
        "title": "First Jump — Into the Pale Drift",
        "trigger": "First departure from the Lantern system into HyperSpace",
        "wave": "First Jump",
        "image": "/img/cutscene-stillness.jpg",
        "music": "addons/pale-door/base/music/hyper-stillzone.ogg",
        "panels": [
            {
                "frame": 0,  # interlude-000.png (Flagship leaving The Lantern into uncharted HyperSpace)
                "tfc": "801830",
                "heading": "FIRST JUMP:\nINTO THE PALE DRIFT",
                "beats": [
                    ("The Lantern's beacon drops behind\nyou. Ahead stretch five hundred\nstars with none of Earth's maps.", 3800),
                    ("Your Precursor engines thrum\nsteady. Both halves of the galaxy\ndepend on what you uncover here.", 3800),
                ],
            },
            {
                "frame": 1,  # interlude-001.png (Flagship scarred from the rift)
                "tfc": "FCA030",
                "beats": [
                    ("Across the quiet bridge, a faint\nArilou thought brushes your mind\nfrom The Lantern far behind you:", 3800),
                    ("'Remember the oath of the seam,\nCaptain -- close the rift from this\nside, whatever the cost.'", 4000),
                ],
            },
        ],
    },
    {
        "id": 2,
        "slug": "interlude2",
        "title": "The Siphon Conspiracy",
        "trigger": "Uncovering the Dead Relay Audit Log / Factor Krag / Static Cult",
        "wave": "Recovered Audit",
        "image": "/img/cutscene-anchors.jpg",
        "music": "addons/pale-door/base/music/hyper-korrak.ogg",
        "panels": [
            {
                "frame": 2,  # interlude-002.png (Krag Section 4 audit cutout!)
                "tfc": "D07828",
                "heading": "RECOVERED LOG:\nTHE SIPHON CONSPIRACY",
                "beats": [
                    ("You braced for a syndicate plot\ninside the Dead Relay. Instead:\nFactor Krag's frantic audit logs.", 3800),
                    ("Krag is fuming in triplicate\nthat the Static Cult broke\nSection 4 of the Rift Accord...", 3800),
                ],
            },
            {
                "frame": 3,  # interlude-003.png (Static Cult lullaby & dead-silent cutout)
                "tfc": "5070B8",
                "beats": [
                    ("...because halting the Siphon\ncrushes the frontier like a tin.\nThen the tape goes dead silent.", 3800),
                    ("One ping answers from Below.\nThe Cult's static was a century\nlullaby -- until your hull woke it.", 4000),
                ],
            },
        ],
    },
    {
        "id": 3,
        "slug": "interlude3",
        "title": "The Amber Graveyard",
        "trigger": "After visiting the Arilou sanctuary in QuasiSpace or forging the Abyssal Siphon",
        "wave": "Below QuasiSpace",
        "image": "/img/cutscene-intro-realms.jpg",
        "music": "addons/pale-door/base/music/hyper-chime.ogg",
        "panels": [
            {
                "frame": 4,  # interlude-004.png (Amber Graveyard of ancient Arilou skiffs!)
                "tfc": "C88830",
                "heading": "BELOW QUASISPACE:\nTHE THREE REALMS",
                "beats": [
                    ("Piecing together the Arilou\nwarnings and deep-scan traces,\nyou grasp what lies below it.", 3800),
                    ("Under-Space is a graveyard of\nfailed rescues: pre-war craft and\nold Arilou skiffs held in amber.", 4000),
                ],
            },
            {
                "frame": 5,  # interlude-005.png (The Arilou Secret & Three Realms)
                "tfc": "982078",
                "beats": [
                    ("Even the Watchers hid the full\ncost of tearing open portals\nacross the skin of QuasiSpace.", 3800),
                    ("TrueSpace, QuasiSpace, Below --\nthree stacked realms resting on\none trembling glass floor.", 4000),
                ],
            },
        ],
    },
    {
        "id": 4,
        "slug": "interlude4",
        "title": "The Shadow Mirage",
        "trigger": "Unmasking the Shadow Spire at Alpha Plumbline or fusing the Harmonic Core",
        "wave": "Alpha Plumbline",
        "image": "/img/cutscene-threshold.jpg",
        "music": "addons/pale-door/base/music/space-abyss.ogg",
        "panels": [
            {
                "frame": 6,  # interlude-006.png (Mirror-loop Flagship!)
                "tfc": "5890D8",
                "heading": "ALPHA PLUMBLINE:\nTHE SHADOW MIRAGE",
                "beats": [
                    ("When the Spire above Alpha\nPlumbline shatters like shimmer,\nit does not reveal a monster.", 3800),
                    ("It mirrors your own flagship --\nplate for scorched plate, down\nto your Vindicator-class keel.", 3800),
                ],
            },
            {
                "frame": 6,  # Hold the haunting mirror echo!
                "tfc": "A83888",
                "beats": [
                    ("The mirage is a future echo of\nyour own ship, trapped in a loop\nby an earlier version of you...", 3800),
                    ("...who tried to force the Pale\nDoor shut from inside. Force\nfails. Only tuning breaks it.", 4000),
                ],
            },
        ],
    },
    {
        "id": 5,
        "slug": "interlude5",
        "title": "Descent into Under-Space",
        "trigger": "First plunge into Under-Space ('Below')",
        "wave": "Threshold Descent",
        "image": "/img/cutscene-underspace.jpg",
        "music": "addons/pale-door/base/music/underspace.ogg",
        "panels": [
            {
                "frame": 7,  # interlude-007.png (Flagship plunging Below!)
                "tfc": "B82848",
                "heading": "THRESHOLD DESCENT:\nINTO UNDER-SPACE",
                "beats": [
                    ("You are not diving Below to\nblow up another Sa-Matra -- you\nare here to end what it started.", 3800),
                    ("Close the twin rift here, and\nthe expanding dark devouring\nCrateris and Earth dies with it.", 3800),
                ],
            },
            {
                "frame": 8,  # interlude-008.png (Sever vs Rewrite the Siphon)
                "tfc": "FCA030",
                "beats": [
                    ("Break Abyssal Tethers Alpha,\nBeta, and Gamma, then reach the\nHeart at (500.0 : 615.0):", 3800),
                    ("Seal the rift forever, vent the\nSiphon into a bridge home, or\nsing the Cult's quiet truce.", 4000),
                ],
            },
        ],
    },
]

# Ending slideshow TFI replacements (exact 42 TFI blocks in base/cutscene/ending/final.txt)
FINAL_TFI_REPLACEMENTS = [
    "Inside the True Threshold Heart,\nyour Precursor core finally\nfell silent across the seam.",
    "We didn't detonate a second\nSa-Matra. We calmed the bond\nbetween ship, captain, and rift.",
    "For one breathless second, the\namber veins of Under-Space drew\ntight around our keel.",
    "Then the Fused Harmonic Core\nanswered -- braided with Krag's\nbleed-off math and Cult lullaby.",
    "Instead of crushing the frontier\nlike a tin can, all three realms\nexhaled in steady unison.",
    "Across our speakers, Caretaker\nLaleel let out the tiredest laugh\nin fifty thousand Earth years.",
    "'Plumbing holds, Captain.\nThe cellar draft is finally sealed.'",
    "Our flagship rode the calm\nharmonic tide up out of the amber\ngraveyard into TrueSpace...",
    "...passing ancient Arilou skiffs\nand pre-war hulls drifting free\nof gravity at last.",
    "A Veshari Resonator and an\nAndrosynth Echo escorted our\nquiet hull back to Lantern.",
    "Shattering the three Abyssal\nTethers had snapped the causal\nloop at Alpha Plumbline...",
    "...leaving our mirror-echo free\nof the bitter cycle that once\nheld it pinned above the spire.",
    "Across this rim, the Stillness\nhalted -- and far across space,\nthe Crateris rift finally closed.",
    "For the first time since the\nSa-Matra fell, both halves of\nthe galaxy stood safe and quiet.",
    "Even the Static Cult filed a\nthree-page blank commendation\nand mistranslated a victory ode.",
    "The Iron Penitents lowered their\nbronze shields; twenty millennia\nof silent vigil was finally over.",
    "Laleel invited me up to The\nLantern's observation deck,\ncarrying two chipped mugs.",
    "No more lighthouse keeper act.\nNo more hiding behind bad\nplumbing jokes.",
    "She admitted it plainly:\nThe Lantern had never been a\nbeacon to guide lost ships in.",
    "It was a nightlight left burning\nby a retired warden too guilty\nto step away from the switch.",
    "And when the Pale Door pulled\nour Precursor-built hull across,\nshe hired us as exterminators.",
    "I didn't argue. I just watched\nher reach over and gently click\nthe great amber nightlight down.",
    "With the Twin Beacon Lattice and\nChief Vance's Abyssal Siphon\nbalancing Krag's controlled bleed,",
    "the Long Door Home was opening\nwithout waking what sleeps Below.",
    "No tearing holes in QuasiSpace.\nNo new bodies for the amber\ngraveyard downstairs.",
    "A quiet, steady archway bloomed\nin blue-white counter-phase...",
    "...showing the warm, familiar\nconstellations of Sol waiting\nfar across the galactic gulf.",
    "Ships from every corner of the\nDrift formed an uneasy, dryly\npolite honor guard.",
    "Veshari bells, Mycelid spore-pods,\nAndrosynth Faraday cruisers, and\neven a few sheepish Arilou skiffs.",
    "Factor Krag sent a barrel of\nKorrak cider plus an itemized\nSection 4 Compliance Waiver.",
    "The Pale Drift was no longer\na leaking cellar left behind by\nthe Sa-Matra detonation...",
    "...it was a properly vented bridge\nbetween two noisy arms of space.",
    "We lingered at The Lantern long\nenough to patch our flagship's\nscarred Orion-Arm plating...",
    "...while Scout Clench took full\ncredit in seventeen unverified\nSpathi dispatches...",
    "...and Chief Vance unlocked\nFaraday Chamber Zero to starlight\nfor the first time since First Haven.",
    "Finally, we throttled up and\ncrossed the Pale Door homeward\ntoward Earth.",
    "The hull didn't hum once.\nFor the first time since the war,\nthe silence actually felt peaceful.",
    "Wait, Captain -- why is there an\nunread Section 9 addendum taped\nto the airlock from Krag?",
    "And why did Laleel slip a spare\nnightlight bulb into our cargo\nbay before we undocked?",
    "Well... we meant to fly straight\nhome and turn in our keys at\nSol Station...",
    "...until the bridge comm hissed\none single, polite knock from\nsomewhere past the outer rim.",
    "That, my friends, is a draft\nfor another voyage.",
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
        "a QuasiSpace tear. We emerged here on the far side of the galaxy.\n"
        "We learned why the Bleed spared us: we wrapped our minds in static.'",
        "LOG FRAGMENT -- FINAL TRANSMISSION:\n"
        "'If any human ship ever crosses the Pale Door, look for our Echo Vault\n"
        "in the Echohold constellation. Bring resonance shielding. The Stillness\n"
        "is already turning the Arilou quiet.'",
    ],
    "base/lander/energy/excavationsite.txt": [
        "PRECURSOR ANCHOR EXCAVATION:\n"
        "Immense crystalline pylons jut from the bedrock, etched with the same\n"
        "harmonic wave-math built into your salvaged Vindicator-class keel.\n"
        "This site was an ancient Precursor counterweight foundry -- part of\n"
        "the Rainbow, Diamond, and Black beacon network sealing Under-Space.",
    ],
    "base/lander/energy/stele.txt": [
        "IRON PENITENT OATH-STELE:\n"
        "Carved into solid neutronium in archaic Ur-Quan script:\n"
        "'We are neither slavers nor destroyers. We rejected both eternal bondage\n"
        "and the Cleansing. We chose the Third Doctrine: THE PATH OF THE ANCHOR.\n"
        "Until the Bleed is sealed, we hold the Threshold Watch.'",
    ],
    "base/lander/energy/ultron.txt": [
        "THE VESHARI TUNING MATRIX:\n"
        "Nestled inside a crystalline reliquary lies the Veshari's sacred\n"
        "Harmonic Resonator -- the Tuning Matrix. Its counter-frequency once\n"
        "kept Still Zones out of Veshari space until it was siphoned away\n"
        "during the Siphon Conspiracy.",
        "RECOVERED ARTIFACT -- TUNING MATRIX:\n"
        "The intact Tuning Matrix emits a steady musical pulse that clears\n"
        "sensor fog and pushes back the eerie silence of the Pale Drift.",
    ],
    "base/lander/energy/utwigbomb.txt": [
        "HARMONIC CORE VAULT:\n"
        "Resting on suspended magnetic needles is a Precursor Harmonic Core --\n"
        "entrusted to the Veshari choir for millennia. Once fused by the\n"
        "Lattice Architects, it does not merely explode: it re-tunes the\n"
        "Threshold Heart inside Under-Space against the Voice of Below.",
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
        "The Precursors did not vanish by accident: they stepped inside\n"
        "Under-Space 250,000 Earth years ago to lock the Pale Door from within,\n"
        "leaving Rainbow, Diamond, and Black beacons as living counterweights.",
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
        "ABYSSAL SIPHON MODULE:\n"
        "A dual-phase Precursor rift projector braided with an Orz Phase\n"
        "Membrane. Activated from your Devices bay in HyperSpace, it parts\n"
        "the amber floor into Under-Space.",
    ],
    "base/lander/energy/taalodevice.txt": [
        "ORZ PHASE MEMBRANE:\n"
        "A shimmering violet lattice harvested from the Under-Space Door at\n"
        "Eta Ephemeris. Woven into Archivist Vance's Abyssal Siphon, it lets\n"
        "a starship dive beneath QuasiSpace without folding inside out.",
    ],
    "base/lander/energy/sphere.txt": [
        "QUARTZ TUNING NODE DETECTED:\n"
        "A flawless five-centimeter orb of singing rose-quartz, vibrating at\n"
        "a clean Precursor harmonic interval useful for hull calibration.",
        "QUARTZ TUNING NODE SECURED:\n"
        "Lander telemetry confirms the node harmonizes cleanly with your\n"
        "flagship's salvaged Precursor hull plating.",
    ],
    "base/lander/energy/spindle.txt": [
        "PHASE PRISM DETECTED:\n"
        "A spiraling prism of clear Precursor quartz. When held near the hull,\n"
        "it bends faint QuasiSpace light into a spectrum of shimmering bands.",
        "PHASE PRISM SECURED:\n"
        "A rare Precursor phase resonator recovered intact from the ruins.",
    ],
    "base/lander/energy/aquahelix.txt": [
        "HARMONIC CONDUIT RECOVERED:\n"
        "A double-braided cylinder of luminescent sea-blue alloy. Its internal\n"
        "fluid sings softly in harmony with your Precursor keel.",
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
        "Void-Shard to a standstill millennia ago. Its black-box log still plays:\n"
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
from .wave5_scar_of_samatra import WAVE5_LANDER_OVERLAYS
from .wave7_unreliable_narrators import WAVE7_LANDER_OVERLAYS
from .wave8_silent_hull import WAVE8_LANDER_OVERLAYS
from .wave11_mirror_taalo_precursor import WAVE11_LANDER_OVERLAYS
from .wave19_v031_story_coherence import WAVE19_INTERLUDES, WAVE19_LANDER_OVERLAYS

STORY_INTERLUDES[:] = WAVE19_INTERLUDES

LANDER_TEXT_OVERRIDES.update(LANDER_WAVE1_OVERRIDES)
LANDER_TEXT_OVERRIDES.update(WAVE5_LANDER_OVERLAYS)
LANDER_TEXT_OVERRIDES.update(WAVE7_LANDER_OVERLAYS)
LANDER_TEXT_OVERRIDES.update(WAVE8_LANDER_OVERLAYS)
LANDER_TEXT_OVERRIDES.update(WAVE11_LANDER_OVERLAYS)
LANDER_TEXT_OVERRIDES.update(WAVE19_LANDER_OVERLAYS)

