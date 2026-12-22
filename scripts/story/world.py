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
    # Devices (indices 150..177) — Pale Drift 5.0: The Scar of the Sa-Matra
    150: "Pale Door Key",
    151: "Echo Translator",
    152: "Harmonic Core",
    153: "Abyssal Siphon",
    154: "Chime Sphere",
    155: "Resonance Helix",
    156: "Crystal Spindle",
    157: "Tuning Fragment",
    158: "Tuning Fragment",
    159: "Tuning Fragment",
    160: "Veshari Tuning Matrix",
    161: "Spore Pod",
    162: "Static Beacon",
    163: "Korrak Carrier Log",
    164: "Anchor Log I",
    165: "Anchor Log II",
    166: "Anchor Log III",
    167: "Orz Phase Membrane",
    168: "Fatigue Black Box",
    169: "Fatigue Black Box",
    170: "Fatigue Black Box",
    171: "Echo Shuttle",
    172: "Drift Specimen",
    173: "Override Cipher",
    174: "Anchor Core",
    175: "Precursor Tuning",
    176: "Rift Filament",
    177: "Rift Relay",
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
    438: "New Sol",
    439: "Rift Relay",
    440: "Spire-Home",
    441: "The Source",
    442: "Spathi Refuge",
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
    529: "Vanguard II",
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

# Tight Opening Intro (~44s, 11 crisp TFI beats — personal hook, zero late-game spoilers!)
# Mid- and late-game unreliable reveals trigger dynamically via STORY_INTERLUDES below.
INTRO_TITLE_BEATS = [
    ("THE UR-QUAN MASTERS:\nBEYOND THE PALE DOOR", 2600),
    ("Pale Drift 8.0 -- Silent Hull, Loud Ghosts\nAn original sequel on UQM MegaMod 0.8.5", 2800),
    ("Honoring the open-source legacy\nof Fred Ford & Paul Reiche III", 2400),
]

INTRO_SCENES = [
    {
        "frame": 0,  # intro-001.png (2155 Sa-Matra Nova)
        "tfc": "1018BC",
        "beats": [
            ("Year 2155. When your Vindicator\nshattered the Sa-Matra, an impossible\necho clung to your neural signature.", 3800),
            ("You are the Un-Erased: the only\nliving mind permanently out of phase\nwith normal space.", 3600),
        ],
    },
    {
        "frame": 1,  # intro-002.png (2159 The Pale Door snaps onto Vanguard Mk II)
        "tfc": "505070",
        "beats": [
            ("In Vela, Earth and the Chmmr did not\nbuild a monument -- they built a\ntuning fork: VANGUARD MK II.", 3800),
            ("In 2159, the rift did not grab you\nby accident. It snapped onto your\nfrequency like a magnet.", 3800),
        ],
    },
    {
        "frame": 2,  # intro-003.png (Rift-damaged Vanguard Mk II)
        "tfc": "7828A8",
        "beats": [
            ("The Arilou Waystation dragged into\nyour wake wasn't unlucky -- it was\ntrying to intercept you first.", 3800),
            ("Spatial shear tore your Orion-Arm\nweapons bare, hurling your scarred\nhull forty thousand light-years.", 3600),
        ],
    },
    {
        "frame": 3,  # intro-004.png (The Lantern nightlight)
        "tfc": "FCA030",
        "beats": [
            ("Only one warm, amber nightlight\nshone in the uncharted dark ahead:\nTHE LANTERN.", 3600),
            ("Dock with its tired keeper. Rebuild\nthe tuning fork. And learn why\nsomething downstairs knows your pitch.", 3800),
        ],
    },
]

# Keep flat list helper for any legacy tooling inspecting intro text
INTRO_TFI_REPLACEMENTS = (
    [txt for txt, _ in INTRO_TITLE_BEATS]
    + [txt for sc in INTRO_SCENES for txt, _ in sc["beats"]]
)

# 5 Interspersed Mid-Game Story Interludes — Unreliable Reveals (triggered automatically!)
STORY_INTERLUDES = [
    {
        "id": 1,
        "slug": "interlude1",
        "title": "Act I — The Stillness Frontier",
        "trigger": "First departure from The Lantern into HyperSpace",
        "wave": "Unreliable Reveal I",
        "image": "/img/cutscene-stillness.jpg",
        "music": "addons/pale-door/base/music/hyper-stillzone.ogg",
        "panels": [
            {
                "frame": 0,  # interlude-000.png (Stillness Frontier)
                "tfc": "801830",
                "heading": "INTERLUDE I: THE STILLNESS FRONTIER",
                "beats": [
                    ("As The Lantern shrinks astern, its\nwarm golden light stops looking like\na lighthouse -- and feels like a ward.", 3800),
                    ("Along the rim, minor frontier stars\nare dimming into grey static -- one\nby one, every time the Drift wakes.", 3800),
                ],
            },
            {
                "frame": 1,  # interlude-001.png (Scarred Vanguard humming 2155 pitch)
                "tfc": "FCA030",
                "beats": [
                    ("Right before the airlock sealed,\nCaretaker Laleel lowered her mug\nand whispered one strange warning:", 3800),
                    ("'If you hear the hull humming the\ntune you heard in 2155, Captain...\ndo not open the airlock.'", 4000),
                ],
            },
        ],
    },
    {
        "id": 2,
        "slug": "interlude2",
        "title": "Act II — The Siphon Conspiracy",
        "trigger": "Uncovering the Dead Relay Audit Log / Factor Krag / Static Cult",
        "wave": "Unreliable Reveal II",
        "image": "/img/cutscene-anchors.jpg",
        "music": "addons/pale-door/base/music/hyper-korrak.ogg",
        "panels": [
            {
                "frame": 2,  # interlude-002.png (Krag Section 4 audit cutout!)
                "tfc": "D07828",
                "heading": "INTERLUDE II: THE SIPHON CONSPIRACY",
                "beats": [
                    ("You expected a sinister syndicate\nmastermind inside the Dead Relay.\nInstead: Factor Krag's audit memos.", 3800),
                    ("Krag is screaming in triplicate that\nthe Static Cult 'violated Section 4\nof the Rift Maintenance Accord'...", 3800),
                ],
            },
            {
                "frame": 3,  # interlude-003.png (Static Cult lullaby & dead-silent cutout)
                "tfc": "5070B8",
                "beats": [
                    ("...because shutting off the Siphon\ncollapses the frontier like a tin can.\nThen the audio cuts dead-silent.", 3800),
                    ("One ping returns from Below. The\nCult's static was a century-long\nlullaby -- until YOUR echo broke it.", 4000),
                ],
            },
        ],
    },
    {
        "id": 3,
        "slug": "interlude3",
        "title": "Act II Climax — The Amber Graveyard",
        "trigger": "First breach of QuasiSpace or forging Portal Spawner #2 (Abyssal Siphon)",
        "wave": "Unreliable Reveal III",
        "image": "/img/cutscene-intro-realms.jpg",
        "music": "addons/pale-door/base/music/hyper-chime.ogg",
        "panels": [
            {
                "frame": 4,  # interlude-004.png (Amber Graveyard of ancient Arilou skiffs!)
                "tfc": "C88830",
                "heading": "INTERLUDE III: THE THREE REALMS",
                "beats": [
                    ("Through the cracked floor of silver\nQuasiSpace, Under-Space is not merely\na crimson battlefield --", 3800),
                    ("It is a graveyard of failed rescues:\npre-2155 ships and ancient Arilou\nskiffs frozen in amber-like gravity.", 4000),
                ],
            },
            {
                "frame": 5,  # interlude-005.png (The Arilou Lie & Three Realms)
                "tfc": "982078",
                "beats": [
                    ("The Arilou weren't just aloof\nbenefactors. They have been lying to\nEarth about every hole torn in space.", 3800),
                    ("TrueSpace, QuasiSpace, and Below --\nand every jump you make rattles the\namber ceiling holding them apart.", 4000),
                ],
            },
        ],
    },
    {
        "id": 4,
        "slug": "interlude4",
        "title": "Act III — The Shadow Mirage",
        "trigger": "Unmasking the Shadow Spire at Alpha Plumbline or fusing the Harmonic Core",
        "wave": "Unreliable Reveal IV",
        "image": "/img/cutscene-threshold.jpg",
        "music": "addons/pale-door/base/music/space-abyss.ogg",
        "panels": [
            {
                "frame": 6,  # interlude-006.png (Mirror-loop Vanguard Mk II!)
                "tfc": "5890D8",
                "heading": "INTERLUDE IV: THE SHADOW MIRAGE",
                "beats": [
                    ("When the dark Spire above Alpha\nPlumbline shatters like heat shimmer,\nit does not reveal a monster.", 3800),
                    ("It mirrors VANGUARD MK II -- plate\nfor scorched plate, down to your own\nhull number and 2155 pitch.", 3800),
                ],
            },
            {
                "frame": 6,  # Hold the haunting mirror echo!
                "tfc": "A83888",
                "beats": [
                    ("The mirage is a future echo of your\nown ship, trapped in a closed loop\nby an earlier Captain Reyes...", 3800),
                    ("...who tried to slam the Pale Door\nshut from the inside. Force won't\nbreak this loop. Only tuning will.", 4000),
                ],
            },
        ],
    },
    {
        "id": 5,
        "slug": "interlude5",
        "title": "Finale — Turn Off the Tuning Fork",
        "trigger": "First plunge into Under-Space ('Below')",
        "wave": "Unreliable Reveal V",
        "image": "/img/cutscene-underspace.jpg",
        "music": "addons/pale-door/base/music/underspace.ogg",
        "panels": [
            {
                "frame": 7,  # interlude-007.png (Vanguard Mk II Tuning Fork plunging Below!)
                "tfc": "B82848",
                "heading": "INTERLUDE V: DESCENT INTO UNDER-SPACE",
                "beats": [
                    ("You are not diving Below to blow up\na bigger Sa-Matra. Your entire hull\nrings like a silver tuning fork.", 3800),
                    ("Every upgrade bolted onto Vanguard\nMk II made you stronger -- and louder\nto the sleepers trapped in amber.", 3800),
                ],
            },
            {
                "frame": 8,  # interlude-008.png (Sever vs Rewrite the Siphon)
                "tfc": "FCA030",
                "beats": [
                    ("Shatter Abyssal Tethers Alpha, Beta,\nand Gamma, then reach the Threshold\nHeart at (500.0 : 615.0) to choose:", 3800),
                    ("Sever your 2155 echo forever -- or\nrewrite the Siphon's bleed-off to\nbridge all three realms back home.", 4000),
                ],
            },
        ],
    },
]

# Ending slideshow TFI replacements (exact 42 TFI blocks in base/cutscene/ending/final.txt)
FINAL_TFI_REPLACEMENTS = [
    "Inside the True Threshold Heart,\nVanguard Mk II stopped screaming\nat 2155 pitch.",
    "We didn't detonate a second\nSa-Matra. We finally turned off\nthe tuning fork.",
    "For one breathless second, the\namber veins of Under-Space drew\ntight around our keel.",
    "Then the Fused Harmonic Core\nanswered -- braided with Krag's\nbleed-off math and Cult lullaby.",
    "Instead of collapsing the frontier\nlike a crushed tin can, the three\nrealms exhaled in unison.",
    "Across our speakers, Caretaker\nLaleel let out the tiredest laugh\nin forty thousand light-years.",
    "'Plumbing holds, Captain Reyes.\nThe cellar draft is finally sealed.'",
    "Our escape pod rode the calm\nharmonic tide up out of the amber\ngraveyard into TrueSpace...",
    "...passing ancient Arilou skiffs\nand pre-war hulls drifting free\nof gravity at last.",
    "A Veshari Resonator and an\nAndrosynth Echo hauled our\nsilent hull back to Lantern.",
    "Shattering the three Abyssal\nTethers had snapped the causal\nloop at Alpha Plumbline...",
    "...and the mirror-echo of our\nown future Vanguard dissolved\ninto harmless starlight.",
    "Across the rim, the twelve\nfrontier stars dimmed by Drifting\nSilence flickered back to gold.",
    "For the first time since 2155,\nmy neural scans came back clean:\nnormal phase. No residual hum.",
    "Even the Static Cult filed a\nthree-page blank commendation\nand mistranslated a victory ode.",
    "The Iron Penitents lowered their\nbronze shields; their two-century\nOath of the Anchor was over.",
    "Laleel invited me up to The\nLantern's observation deck,\ncarrying two chipped mugs.",
    "No more lighthouse keeper act.\nNo more hiding behind bad\nplumbing jokes.",
    "She admitted it plainly:\nThe Lantern had never been a\nbeacon to guide lost ships in.",
    "It was a nightlight left burning\nby a retired warden too guilty\nto step away from the switch.",
    "And when the Pale Door snapped\nonto my 2155 signature, she had\nhired me as an exterminator.",
    "I didn't argue. I just watched\nher reach over and gently click\nthe great amber nightlight down.",
    "With the Twin Beacon Lattice and\nArchivist Vance's Abyssal Siphon\nbalancing Krag's controlled bleed,",
    "the Long Door Home was opening\nwithout waking what sleeps Below.",
    "No tearing holes in QuasiSpace.\nNo new bodies for the amber\ngraveyard downstairs.",
    "A quiet, steady archway bloomed\nin blue-white counter-phase...",
    "...showing the warm, familiar\nconstellations of Sol waiting\nforty thousand light-years home.",
    "Ships from every corner of the\nDrift formed an uneasy, dryly\npolite honor guard.",
    "Veshari bells, Mycelid spore-pods,\nAndrosynth Faraday cruisers, and\neven a few sheepish Arilou skiffs.",
    "Factor Krag sent a barrel of\nKorrak cider plus an itemized\nSection 4 Compliance Waiver.",
    "The Pale Drift was no longer\na leaking cellar left behind by\nthe 2155 Sa-Matra detonation...",
    "...it was a properly vented bridge\nbetween two noisy arms of space.",
    "We lingered at The Lantern long\nenough to patch Vanguard Mk II's\nscarred Orion plating...",
    "...while Scout Clench took full\ncredit in seventeen unverified\nSpathi dispatches...",
    "...and Archivist Vance unlocked\nFaraday Chamber Zero to sunlight\nfor the first time in fifty years.",
    "Finally, we throttled up and\ncrossed the Pale Door homeward\ntoward Earth.",
    "The hull didn't hum once.\nFor the first time in four years,\nthe silence actually felt peaceful.",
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
from .wave5_scar_of_samatra import WAVE5_LANDER_OVERLAYS
from .wave7_unreliable_narrators import WAVE7_LANDER_OVERLAYS
from .wave8_silent_hull import WAVE8_LANDER_OVERLAYS

LANDER_TEXT_OVERRIDES.update(LANDER_WAVE1_OVERRIDES)
LANDER_TEXT_OVERRIDES.update(WAVE5_LANDER_OVERLAYS)
LANDER_TEXT_OVERRIDES.update(WAVE7_LANDER_OVERLAYS)
LANDER_TEXT_OVERRIDES.update(WAVE8_LANDER_OVERLAYS)

