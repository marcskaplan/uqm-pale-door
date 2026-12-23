# -*- coding: utf-8 -*-
"""Hub & core expedition dialogue overrides for Beyond the Pale Door:
- commander.txt: Caretaker Laleel's opening Lantern briefing & Drift Alliance naming
- starbase.txt:  Caretaker Laleel's Lantern Waystation Hub, mission status, encyclopedia & device analysis
- arilou.txt:    The Arilou Schism (Watchers vs. Sleepers), the Numbness confession & Pale Door Key
- melnorme.txt:  Trader Krell (stranded Melnorme Bridge-Trader), Bridge Credits & 11th Rainbow World lore
"""

COMMANDER_OVERRIDES = {
    "ARE_YOU_SUPPLY_SHIP": (
        "Easy, Captain -- hold your thrusters steady! You made it through the rift!\n"
        "I am Caretaker Laleel, keeper of The Lantern -- an ancient Arilou waystation\n"
        "stationed on this far edge of space long before Earth ever built starships.\n"
        "Sensors confirm you crossed alone, forty thousand light-years from Sol,\n"
        "into an uncharted star cluster we call the Pale Drift."
    ),
    "STARBASE_IS": (
        "This Arilou Waystation -- The Lantern -- has orbited Lantern Prime for centuries,\n"
        "keeping watch on this side of the Pale Door for reasons my elders prefer to keep\n"
        "quiet. Only your Precursor-rebuilt flagship came through the rift!\n"
        "Before you depart, open OUTFIT VANGUARD and install our Arilou DRIFT REFINERY\n"
        "so your cargo bay can refine mined minerals into HyperSpace fuel anywhere!\n"
        "Two Arilou Skiffs are already flying your wing."
    ),
    "HAPPENED_TO_EARTH": (
        "I know your hull, Captain -- and your record against the Ur-Quan and Sa-Matra.\n"
        "After that blast left a widening rift in empty space, Earth salvaged your old\n"
        "Precursor flagship wreck to build Vanguard Mk II -- and sent you to investigate."
    ),
    "URQUAN_LEFT": (
        "Something about your ship answered the rift, pulled Vanguard Mk II through alone,\n"
        "and closed behind you. Before you venture far, equip our Arilou DRIFT REFINERY\n"
        "so your cargo bay can refine mined ore into fuel. And keep an eye out around\n"
        "supergiant stars -- Melnorme traders still wander this part of space."
    ),
    "cook_their_butts": (
        "Forty thousand light-years from home? Fine -- let's chart this frontier and blast our own way back!"
    ),
    "overthrow_evil_aliens": (
        "We will keep our eyes open, chart these stars carefully, and find a way back to Sol."
    ),
    "annihilate_those_monsters": (
        "We gather whatever allies and tech we can out here, build a strong fleet, and fight our way home."
    ),
    "COOK_BUTTS": (
        "Ha! That right there -- that reckless human grit -- is exactly what this quiet frontier needs!\n"
        "This side of space has no idea what just fell through its ceiling."
    ),
    "OVERTHROW_ALIENS": (
        "Cunning and patient. Good. Out here, where the wrong kind of noise draws unwelcome attention,\n"
        "a careful Captain charts every lane and keeps both crew and ship intact."
    ),
    "KILL_MONSTERS": (
        "Spoken like the veteran who broke the Sa-Matra. The Lantern's dockyards and refit bays are yours, Captain."
    ),
    "THIS_MAY_SEEM_SILLY": (
        "Before you cast off into the Pale Drift, Captain, our station registry needs a name\n"
        "for your expedition flag. What shall we call this venture beyond the Pale Door?"
    ),
    "name_1": "The Pale Watch!",
    "name_2": "The Lantern Accord!",
    "name_3": "The Resonance Fleet!",
    "name_4": "The Drift Vanguard!",
    "OK_THE_NAFS": (
        "The Pale Watch. A steady flame in an uncharted dark. I like the sound of that, Captain."
    ),
    "OK_THE_CAN": (
        "The Lantern Accord. A welcoming name for travelers lost on this side of the rift. Well chosen."
    ),
    "OK_THE_UFW": (
        "The Resonance Fleet. Let's hope the neighbors appreciate a bold tune when you hail them!"
    ),
    "OK_THE_NAME_IS_EMPIRE": (
        "The Drift Vanguard! Bold, noisy, and impossible to forget. That will certainly turn heads out here."
    ),
    "STARBASE_WILL_BE_READY": (
        "The Lantern's shipyard, outfitters, and mineral smelters are open now -- no need to redock!\n"
        "First, open OUTFIT VANGUARD and install our Arilou DRIFT REFINERY onto a hull slot so your\n"
        "cargo bay can refine mined minerals straight into HyperSpace fuel inside MANIFEST -> CARGO!"
    ),
    "VERY_IMPRESSIVE": (
        "Magnificent flying, Captain! The Lantern's docking array is locked in and ready.\n"
        "Now tell me -- how do you plan to tackle this uncharted frontier?"
    ),
    "goodbye_commander": "Farewell, Caretaker Laleel.",
}

STARBASE_OVERRIDES = {
    "BEFORE_WE_GO_ON_1": "Captain, the Lantern's listening array caught something urgent while you were out.",
    "BEFORE_WE_GO_ON_2": "Hold a moment, Captain -- a new signal just broke through the Pale Drift static.",
    "BEFORE_WE_GO_ON_3": "Before you refit, Captain, there is a Drift bulletin you need to hear.",
    "BEFORE_WE_GO_ON_4": "Wait a second, Captain. The Lantern's harmonic sensors logged a new development.",
    "BEFORE_WE_GO_ON_5": "I have fresh intelligence from the outer Drift, Captain.",
    "BEFORE_WE_GO_ON_6": "Our Arilou scouts just transmitted a priority report to the Lantern.",
    "BEFORE_WE_GO_ON_7": "I know your holds are humming, Captain, but listen to this first.",
    "NORMAL_HELLO_A": "Welcome back to the Lantern, Captain. Your static is still bright.",
    "NORMAL_HELLO_B": "Greetings, Captain. The Lantern's cradles are ready.",
    "NORMAL_HELLO_C": "Always a relief to see your hull clear the mist, Captain.",
    "NORMAL_HELLO_D": "Ah, Captain -- still remembering your own bearings? Splendid.",
    "NORMAL_HELLO_E": "Hello, Captain. The Drift grew a little quieter while you were gone.",
    "NORMAL_HELLO_F": "The Lantern of Falayalaralfali stands at your service, Captain.",
    "NORMAL_HELLO_G": "Good to see you in one piece, Captain.",
    "NORMAL_HELLO_H": "May the Resonance hold strong, Captain.",
    "RETURN_HELLO": "Yes, Captain? What does the Vanguard need?",
    "NORMAL_GOODBYE_A": "Keep your hull singing, Captain.",
    "NORMAL_GOODBYE_B": "Bring back plenty of Drift ore, Captain.",
    "NORMAL_GOODBYE_C": "Return before the mist thickens, Captain.",
    "NORMAL_GOODBYE_D": "Fair winds through the Pale Drift, Captain.",
    "NORMAL_GOODBYE_E": "Keep your sensors wide open out past the outer rim, Captain.",
    "NORMAL_GOODBYE_F": "The Lantern's beacon will stay lit for you, Captain.",
    "NORMAL_GOODBYE_G": "Bring back a few good stories from the outer stars, Captain.",
    "NORMAL_GOODBYE_H": "Watch the horizon, Captain.",
    "LIGHT_LOAD_A": "Every ton of Drift ore helps rebuild the Vanguard, Captain.",
    "LIGHT_LOAD_B": "A modest haul this run, Captain, but the smelters welcome it.",
    "LIGHT_LOAD_C0": "Another light load, Captain.",
    "LIGHT_LOAD_C1": "Still, every crystal shard keeps the Lantern's tether burning.",
    "LIGHT_LOAD_D": "Only a handful of ore, Captain? The deeper systems hold richer veins.",
    "LIGHT_LOAD_E": "Small cargo today, Captain. Try the molten and emerald worlds out past Lantern Point.",
    "LIGHT_LOAD_F": "Not much in the bays this trip, Captain. Better hunting on the next jump.",
    "LIGHT_LOAD_G": "A slim harvest, Captain, yet every unit counts.",
    "MEDIUM_LOAD_A": "Solid mining work, Captain.",
    "MEDIUM_LOAD_B": "Well done, Captain -- the Lantern fabricators are humming.",
    "MEDIUM_LOAD_C": "Much appreciated, Captain.",
    "MEDIUM_LOAD_D": "Keep that ore flowing, Captain.",
    "MEDIUM_LOAD_E": "A respectable haul, Captain. Just imagine what an extra cargo bay would bring.",
    "MEDIUM_LOAD_F": "Good work, Captain -- we will convert every gram into flagship upgrades.",
    "MEDIUM_LOAD_G": "A fair Drift harvest, Captain.",
    "HEAVY_LOAD_A": "Magnificent haul, Captain! The Lantern shines brighter already!",
    "HEAVY_LOAD_B": "Now THAT is what I call a mother lode, Captain!",
    "HEAVY_LOAD_C": "Extraordinary work, Captain!",
    "HEAVY_LOAD_D": "Whoa, Captain -- your cargo bays are practically singing under that weight!",
    "HEAVY_LOAD_E": "Keep bringing hauls like this, Captain, and the Vanguard will outshine anything in the Drift!",
    "HEAVY_LOAD_F": "Superb piloting and prospecting, Captain.",
    "HEAVY_LOAD_G": "Pure starship alloy, Captain! Let us turn this ore into hull steel.",
    "STARBASE_IS_READY": (
        "The Lantern's Precursor cradles are completely calibrated to the <% state.sis.getShipName() %>.\n"
        "Open OUTFIT VANGUARD to equip our Arilou DRIFT REFINERY so your cargo bay can refine\n"
        "minerals into fuel in deep space, commission escorts, or offload ore for RU anytime."
    ),
    "WHAT_KIND_OF_INFO": "Certainly, Captain. What corner of the Pale Drift shall we examine?",
    "WHICH_FUNCTION": "The Lantern can refit the Vanguard (including our Arilou Drift Refinery), build allied escorts, replenish fuel and crew, and analyze relics you recover.",
    "WHICH_HISTORY": "What part of the frontier's history -- or The Lantern's vigil -- do you want to review?",
    "WHICH_MISSION": "What part of your expedition across this frontier shall we discuss?",
    "OK_NO_NEED_INFO": "Understood, Captain. Anything else before you undock?",
    "ABOUT_FUEL": (
        "The Lantern's siphon taps Lantern Prime's corona directly, providing pure HyperSpace fuel.\n"
        "Even better: open OUTFIT VANGUARD and install our Arilou DRIFT REFINERY (2,000 RU) onto\n"
        "a hull slot! Once equipped, open MANIFEST -> CARGO anywhere in deep space to convert\n"
        "mined minerals straight into HyperSpace fuel -- without it fitted, ore cannot be refined!"
    ),
    "ABOUT_MODULES": (
        "Your Precursor flagship is modular by design. Our Arilou drydock starts with thrusters,\n"
        "turning jets, cargo bays, crew pods, fuel tanks, Rift Repeaters, and our signature\n"
        "DRIFT REFINERY (required to refine mined elements into fuel inside MANIFEST -> CARGO!).\n"
        "If you want stranger blueprints, watch for Melnorme vessels around supergiant stars."
    ),
    "ABOUT_CREW": (
        "Dedicated Arilou technicians and rescued Drift spacers are stationed aboard The Lantern,\n"
        "ready to crew the <% state.sis.getShipName() %> and your escort wing.\n"
        "Keep every crew member alive, Captain -- this frontier is long and unforgiving."
    ),
    "ABOUT_SHIPS": (
        "Our automated dockyard can construct any allied escort hull once a civilization agrees\n"
        "to share its schematics. For now you have two Arilou Skiffs flying your wing --\n"
        "earn friends out in the Drift and our slipways will expand."
    ),
    "ABOUT_RU": (
        "Every ton of ore you offload here is converted into Resource Units (RU) inside the Lantern's fabricators.\n"
        "Use RU to outfit the Vanguard, replace lost landers, buy fuel, and build escort ships."
    ),
    "ABOUT_MINERALS": (
        "Radioactives and Exotic minerals yield the highest RU per ton -- look for hot inner worlds,\n"
        "tectonic crusts, and shimmering emerald or sapphire worlds out in the Drift.\n"
        "Be careful of lightning storms, quakes, and corrosive atmospheres when landing."
    ),
    "ABOUT_LIFE": (
        "The Lantern doesn't pay RU for biological specimens -- we need metals for the shipyard.\n"
        "Still, the Melnorme are known to wander this region and anchor near supergiant stars.\n"
        "If they haven't changed their habits, they'll gladly barter for strange lifeform scans."
    ),
    "GET_MINERALS": (
        "Mine nearby mineral-rich worlds first to upgrade your Vanguard's thrusters, fuel tanks, and cargo bays.\n"
        "A fast ship with deep fuel reserves can explore the entire frontier without ever getting stranded."
    ),
    "ABOUT_ALIENS": (
        "Space out here isn't empty, Captain, though I won't pretend I know everyone who is still\n"
        "awake behind the mist. Speak first whenever an unfamiliar ship hails you -- every survivor\n"
        "out in this Drift has their own story and their own scars."
    ),
    "MUST_DEFEAT": (
        "Whatever is creeping across these outer stars isn't an ordinary empire you can simply outshoot.\n"
        "Stars are dimming, old signals are going quiet, and the gap that swallowed your ship slammed shut.\n"
        "Explore the rim, gather allies, and piece together what lies behind the Pale Door."
    ),
    "DEFEAT_LIKE_SO": (
        "Three things keep a captain alive out here: a well-refitted flagship, trustworthy allies\n"
        "among whoever still sails these stars, and patience enough to follow the trail of clues\n"
        "left behind by older travelers."
    ),
    "FIND_URQUAN": (
        "Long-range sensors can't pierce the deep rim clearly anymore, Captain.\n"
        "Chart the neighboring constellations yourself -- and if you cross paths with Melnorme\n"
        "traders near supergiant stars, they sometimes sell rumors and star charts."
    ),
    "FIGHT_URQUAN": (
        "Hostile vessels out on the outer rim hit far harder than anything in a quiet core system.\n"
        "Never charge blindly into unknown territory in a bare hull: invest in thrusters,\n"
        "point-defense, and agile escort ships first."
    ),
    "ALLY_LIKE_SO": (
        "Start close to home, Captain: survey the neighboring constellations, check out strange\n"
        "distress signals, and keep an eye out near supergiant stars where Melnorme traders drift.\n"
        "One lead out here always seems to point to the next."
    ),
    "STRONG_LIKE_SO": (
        "Mine rich worlds for RU to refit your drives, tanks, and Drift Refinery here at The Lantern,\n"
        "and watch for Melnorme vessels near supergiant stars if you're looking for stranger\n"
        "blueprints or deep-space intelligence."
    ),
    "ABOUT_OTHER": (
        "The star-lanes beyond this system are largely uncharted to our sensors now -- whole\n"
        "sectors have gone eerily quiet over the centuries. I do know the Melnorme still roam\n"
        "out here, usually anchoring near supergiant stars to trade. Beyond that, Captain,\n"
        "you'll have to see the frontier with your own eyes."
    ),
    "ABOUT_SHOFIXTI": (
        "The Veshari bell-makers! Crystalline artisans who answer the silence with resonant music.\n"
        "If you've met them, Captain, listen carefully to what they've lost -- their craft\n"
        "runs deeper than simple ornament."
    ),
    "ABOUT_YEHAT": (
        "The Iron Penitents -- Ur-Quan who wandered far from the old Orion doctrines.\n"
        "They guard these outer lanes like grim wardens. Tread respectfully around their dreadnoughts;\n"
        "not every battle out here is won with cannons."
    ),
    "ABOUT_ARILOU": (
        "My own people, Captain? We've tended quiet waystations out beyond charted star-lanes\n"
        "for longer than Earth has had written history. Why we built The Lantern out here is an\n"
        "old council matter my elders prefer left undisturbed."
    ),
    "ABOUT_CHENJESU": (
        "The Lattice Architects! Ancient crystalline builders whose starcraft share deep kinship\n"
        "with your salvaged Precursor hull. If you have stirred their forge, Captain, their\n"
        "counsel will be priceless."
    ),
    "ABOUT_MMRNMHRM": (
        "The Mycelid Chorus -- a living fungal network that remembers what other starfarers forget.\n"
        "They are quiet neighbors, yet they pay close attention to anyone singing out in the Drift."
    ),
    "ABOUT_SYREEN": (
        "Archivist Vance and the Androsynth Echoes -- survivors who fled Orion's dark years\n"
        "through dimensional doors and hid behind lead walls. They keep meticulous logs;\n"
        "if anyone has been tracking anomalies out here, it's Vance."
    ),
    "ABOUT_URQUAN": (
        "The Iron Penitents -- a splinter of the Ur-Quan who left Orion long ago to keep watch\n"
        "out here. They are fierce and deeply suspicious, yet unlike the old Hierarchy, they\n"
        "answer to a solemn oath of their own."
    ),
    "ABOUT_MYCON": (
        "Those silent silver-black craft you encountered... we call what drives them the Stillness.\n"
        "They don't conquer empires; they hush them until nobody remembers why they built starships.\n"
        "Stay sharp whenever their vessels appear on your scopes."
    ),
    "ABOUT_SPATHI": (
        "Ah, Scout Clench and his nervous cousins! Somehow a stray Spathi retreat convoy tumbled\n"
        "out to this side of space years ago and immediately looked for the deepest bunker they\n"
        "could find. Jumpy as ever, yet handy in a pinch if you keep them behind your shields."
    ),
    "ABOUT_UMGAH": (
        "Dreadful neighbors, those Static Cultists -- forever flooding the outer channels with\n"
        "white noise and blank paperwork. They claim loud transmissions invite predators from\n"
        "the dark. Still, their static sounded oddly structured to my old ears."
    ),
    "ABOUT_ANDROSYNTH": (
        "Years ago back in Orion, the Androsynth vanished overnight after experimenting with\n"
        "dimensional drives. Finding surviving Echoes out here proves some of them slipped\n"
        "across the border alive."
    ),
    "ABOUT_VUX": (
        "The Korrak Syndicate -- loud, grasping salvage brokers who treat the end of the universe\n"
        "like a warehouse clearance sale. Don't trust their novelty trinkets, Captain, though\n"
        "their ledgers sometimes hide more truth than their sales pitch."
    ),
    "ABOUT_ILWRATH": (
        "The Orz... keep your hull seals tight around them, Captain. They smile and speak in\n"
        "riddles about 'happy campers' and 'below,' yet even my Arilou elders grow uneasy\n"
        "whenever their vessels surface nearby."
    ),
    "ABOUT_PRECURSORS": (
        "Quarter of a million years ago, the Precursors left strange relics and resonant worlds\n"
        "scattered across this frontier before vanishing without a trace. Your own salvaged hull\n"
        "carries their metal -- whatever they built out here is still waiting to be understood."
    ),
    "ABOUT_OLD_RACES": (
        "Older civilizations than humanity once wandered these lanes -- some vanished twenty\n"
        "millennia ago, leaving only legends behind sealed skies. Out here on the Drift, Captain,\n"
        "never assume a vanished people is truly gone."
    ),
    "ABOUT_ALIENS_ON_EARTH": (
        "For ten thousand years, the Arilou slipped into human skies in silver skiffs -- nudging your curiosity,\n"
        "preserving that wild creative static in your minds. We always feared the day Below would wake.\n"
        "Now that day has come."
    ),
    "URQUAN_STARTED_WAR": (
        "Long before your ship ever crossed the gap, Captain, whole outer star-lanes began\n"
        "growing strangely quiet -- radio traffic fading, colonies forgetting why they built\n"
        "starships at all. We started calling it the Bleed."
    ),
    "WAR_WAS_LIKE_SO": (
        "A few stubborn species tried to hold the rim back by force, walling off dead sectors\n"
        "and posting quarantine patrols. Yet guns alone never seemed to slow the creeping hush."
    ),
    "LOST_WAR_BECAUSE": (
        "One by one, old alliances fractured and retreated behind shields, radio silence, or\n"
        "hidden bunkers. By the time your Precursor-rebuilt hull tore through the gap,\n"
        "most of this frontier had stopped talking to its neighbors altogether."
    ),
    "AFTER_WAR": (
        "Now The Lantern sits here as one small light on a very dark shore, Captain.\n"
        "If there is a way to steady this frontier and reopen a path back to Sol, it starts\n"
        "with exploring what's still alive out there."
    ),
    "STARBASE_BULLETIN_1": (
        "Captain! Scout Clench's Spathi crew has docked a trembling liaison pod at the Lantern.\n"
        "They insist they are 'bravely providing rear-echelon support' -- and their Eluder schematics are now in our Dockyard."
    ),
    "STARBASE_BULLETIN_2": (
        "Wonderful news, Captain! Archivist Vance's Androsynth Echoes have synced their lead-shielded navigation grids\n"
        "with the Lantern. Their Echo craft can now be built in our Dockyard!"
    ),
    "STARBASE_BULLETIN_3": (
        "The Mycelid Chorus has rooted a living spore-relay into our hydroponics bay, Captain!\n"
        "They are delighted by the Vanguard's resonance, and their agile Spore-Pods are ready for construction."
    ),
    "STARBASE_BULLETIN_4": (
        "A choir of Veshari bell-makers arrived at the Lantern this morning, singing crystal harmonics across the hull!\n"
        "Our Dockyard can now fabricate Veshari Resonators whenever you need them."
    ),
    "STARBASE_BULLETIN_5": (
        "Captain, strange 'Orz' vessels have begun orbiting the outer beacon, transmitting cheerful gibberish\n"
        "about 'happy campers' and 'dancing above Below.' Keep your shields tuned around them."
    ),
    "STARBASE_BULLETIN_6": (
        "More Arilou Watchers have broken ranks with the Sleepers and joined the Lantern!\n"
        "Our Skiff bays are fully stocked and ready to fly at your wing, Captain."
    ),
    "STARBASE_BULLETIN_7": (
        "Priority distress signal! An allied outpost at <% comm.getStarName(\"Theta Lanthorn\", \"zoqfot\") %>\n"
        "reports encroaching Stillness raiders and requests immediate Vanguard assistance!"
    ),
    "STARBASE_BULLETIN_8": (
        "Our passive dishes caught a familiar Melnorme commercial transponder flickering near\n"
        "a supergiant star out on the rim. If you've collected biological scans or strange data,\n"
        "their trading ships are usually worth a visit."
    ),
    "STARBASE_BULLETIN_9": (
        "Another faint Melnorme trade beacon drifted across our outer receivers near a supergiant\n"
        "star, Captain. They're still out there if you need supplies or unfamiliar technology."
    ),
    "STARBASE_BULLETIN_10": (
        "Our local array caught a faint, erratic distress ping coming from the outermost planet\n"
        "of this very system -- Quiet Rim. Might be a malfunctioning buoy, or someone hiding out there."
    ),
    "STARBASE_BULLETIN_11": (
        "Captain, Scout Clench's Spathi flotilla just panicked at a passing shadow and bolted for their bunker!\n"
        "Typical Spathi nerves... they may need a stern pep-talk if we want their ships back."
    ),
    "STARBASE_BULLETIN_12": (
        "Our passive listening array picked up an unverified radio carrier drifting in from the\n"
        "outer rim -- too faint to decode, yet unmistakably artificial."
    ),
    "STARBASE_BULLETIN_13": (
        "A historic breakthrough, Captain! The crystal harmonizers have joined our alliance.\n"
        "Their heavy vessels are now unlocked in the Lantern Dockyard -- and they can amplify our Harmonic Core!"
    ),
    "STARBASE_BULLETIN_14": (
        "The lost scouts have rallied to our banner! Their nimble interceptors are now available in the Lantern Dockyard."
    ),
    "STARBASE_BULLETIN_15": (
        "Our QuasiSpace sensors logged a shimmering ripple near <% comm.getPoint(\"100:50\", \"pkunk\") %>.\n"
        "Another Drift faction appears to be migrating across the Pale Wake."
    ),
    "STARBASE_BULLETIN_16": (
        "Captain, our sensors spotted an erratic Precursor survey drone tumbling along the outer shipping lanes.\n"
        "Its memory core may be corrupted by the Bleed -- watch out if it starts self-replicating!"
    ),
    "STARBASE_BULLETIN_19": (
        "It is done, Captain! The Harmonic Core has been fused into the Vanguard's weapon spine!\n"
        "At full resonance, it will shatter the Threshold and seal the Voice of Below forever!"
    ),
    "STARBASE_BULLETIN_22": (
        "Somber news, Captain. Stillness patrols have overrun the border near <% comm.getConstellation(\"Lanthorn\", \"zoqfot\") %>.\n"
        "Time is running short before the Bleed reaches Lantern Point."
    ),
    "ABOUT_PORTAL": (
        "SUBJECT: Pale Door Key (QuasiSpace Spawner). DATA: Installed on your Vanguard by Caretaker Laleel.\n"
        "Activate it from Devices in HyperSpace for just 3 fuel to slip into QuasiSpace and ride the 15-portal web\n"
        "across the Pale Drift! Deliver an Anchor Core to Falayalaralfali to tune it down to 1 fuel per jump."
    ),
    "ABOUT_TALKPET": (
        "SUBJECT: Echo Translator. DATA: A rare telepathic amplifier capable of piercing the Stillness's hush\n"
        "and speaking directly to the Iron Penitents' command cortex without triggering their defensive wards."
    ),
    "ABOUT_BOMB": (
        "SUBJECT: Precursor Harmonic Core. DATA: One of the Five Harmonic Anchors! Unmodified, its output is\n"
        "tremendous yet unfocused. Once coupled to the Vanguard's Precursor hull by the Lattice Architects,\n"
        "it can collapse the Threshold tear itself."
    ),
    "ABOUT_SUN": (
        "SUBJECT: Flare Stabilizer. DATA: A Precursor solar-modulation engine granted by the Arilou Watchers.\n"
        "Use it at the Lattice Forge to awaken the dormant Lattice Architects so they can amplify the Harmonic Core!"
    ),
    "ABOUT_SPHERE": (
        "SUBJECT: Chime Sphere. DATA: A singing sphere of rose-quartz vibrating at the exact pitch needed\n"
        "to mend the Veshari's cracked Great Chime."
    ),
    "ABOUT_HELIX": (
        "SUBJECT: Resonance Helix. DATA: A braided sapphire cylinder whose resonant fluid harmonizes with\n"
        "the Veshari Great Chime."
    ),
    "ABOUT_SPINDLE": (
        "SUBJECT: Crystal Spindle. DATA: A Precursor prism that splits QuasiSpace light into eleven bands.\n"
        "Fits directly into the central socket of the Veshari Great Chime."
    ),
    "ABOUT_ULTRON_0": (
        "SUBJECT: Cracked Great Chime. DATA: The Veshari's sacred Harmonic Anchor, fractured into silence.\n"
        "Three missing crystal components -- Sphere, Helix, and Spindle -- are required to restore its song."
    ),
    "ABOUT_ULTRON_1": (
        "SUBJECT: Great Chime (Partially Restored). DATA: One resonant crystal is seated! Seek the remaining\n"
        "components -- or consult the Lattice Architects near <% comm.getStarName(\"Delta Lattice\", \"chmmr\") %>."
    ),
    "ABOUT_ULTRON_2": (
        "SUBJECT: Great Chime (Nearly Complete). DATA: Two crystals are singing in unison. Only one final\n"
        "Precursor component remains to make the Great Chime whole!"
    ),
    "ABOUT_ULTRON_3": (
        "SUBJECT: Restored Great Chime. DATA: Flawless harmonic resonance! Return this Anchor to the Veshari\n"
        "bell-makers -- their song will break their despair and visibly push back the Stillness Sphere!"
    ),
    "ABOUT_SHIELD": (
        "SUBJECT: Stillness Ward. DATA: An ancient neural-static torus that shields your crew's minds from\n"
        "Below's whisper -- and proves your Anchor oath to the Iron Penitents and Lattice Architects."
    ),
    "ABOUT_SHUTTLE": (
        "SUBJECT: Androsynth Echo Shuttle. DATA: A lead-shielded rescue craft built by Archivist Vance's crew\n"
        "to unseal the Iron Penitent Stabilizer Vault without waking the Stillness."
    ),
    "ABOUT_WARPPOD": (
        "SUBJECT: Anchor Core. DATA: Salvaged from a fallen Penitent Anchorite dreadnought. Carry it through\n"
        "QuasiSpace to Falayalaralfali -- the Arilou Watchers will tune your Pale Door Key to 1 fuel per jump\n"
        "and grant you the Precursor Flare Stabilizer!"
    ),
    "GO_LEARN_ABOUT_URQUAN": (
        "Keep charting the rim, speaking with every species you encounter, and watching for\n"
        "Melnorme traders near supergiant stars if you need deeper leads."
    ),
    "KNOW_ABOUT_SAMATRA": (
        "You have located the Threshold -- the great rift where the Voice of Below bleeds into the Pale Drift!"
    ),
    "GOT_BOMB": "You have secured the Precursor Harmonic Core from the Veshari!",
    "FIND_WAY_TO_DESTROY_SAMATRA": (
        "We need a Harmonic Core strong enough to collapse the Threshold tear from the inside."
    ),
    "MUST_INCREASE_BOMB_STRENGTH": (
        "The Harmonic Core is potent, Captain, yet uncoupled it cannot seal a fissure as vast as the Threshold.\n"
        "Awaken the Lattice Architects with the Flare Stabilizer and let them fuse it into the Vanguard's spine!"
    ),
    "MUST_ELIMINATE_URQUAN_GUARDS": (
        "The Threshold is ringed by Stillness Void-Shards and wary Iron Penitents.\n"
        "Present an Anchor relic (Stillness Ward, Vault Seal, or Harmonic Core) to swear the Oath of the Anchor\n"
        "with the Iron Penitents so they stand down their cordon!"
    ),
    "CHMMR_IMPROVED_BOMB": (
        "Your Vanguard now carries the amplified Harmonic Core -- ready to sing the Threshold shut!"
    ),
    "GO_DESTROY_SAMATRA": (
        "Everything is in place, Captain! Fly to the Threshold, punch through the Void-Shards,\n"
        "and seal the Bleed before the Pale Drift goes silent forever!"
    ),
    "have_minerals": "Laleel, we have Drift minerals ready to offload.",
    "goodbye_commander": "Farewell, Caretaker Laleel.",
    "repeat_bulletins": "Laleel, could you repeat the latest Pale Drift bulletins?",
    "need_info": "I need an intelligence briefing on the Pale Drift.",
    "starbase_functions": "Explain the Lantern Waystation's facilities.",
    "history": "Tell me about the history of the Pale Drift and its factions.",
    "our_mission": "Advise me on surviving the Drift and getting home.",
    "what_about_urquan": "What is causing stars to go quiet out here?",
    "how_defeat": "How do we even survive out on this frontier?",
    "how_find_urquan": "Where should we start exploring first?",
    "how_fight_urquan": "How should we prepare for hostile ships out here?",
    "the_war": "Tell me how this region grew so quiet.",
    "what_about_alliance": "The Arilou & Allied Contacts.",
    "what_about_hierarchy": "Other Encountered Factions.",
    "syreen": "The Androsynth Echoes (Archivist Vance).",
    "urquan": "The Iron Penitents.",
    "spathi": "Scout Clench & the Spathi.",
    "new_devices": "Can the Lantern's scholars analyze the relics we found?",
    "what_do_now": "Laleel, what should our next move in the Pale Drift be?",
}

ARILOU_OVERRIDES = {
    "INIT_HELLO": (
        "Ah... our noisy, shining human has crossed the mist at last!\n"
        "We are the Arilou Watchers of Falayalaralfali.\n"
        "Do you feel it, Captain? The quiet tugging at the edges of your thoughts?\n"
        "No? Wonderful. Your mind still crackles like summer lightning."
    ),
    "confused_by_hello": "Why did the Pale Door pull our ship out here into this uncharted frontier?",
    "CONFUSED_RESPONSE": (
        "We did not pull your hull, bright child -- your salvaged Precursor keel answered the crack\n"
        "all on its own! Yet perhaps chance wears a kindly mask: Falayalaralfali is slipping,\n"
        "half our council sits dreaming in silence, and only a mind as stubbornly loud as yours\n"
        "can walk through the mist without forgetting its own name."
    ),
    "happy_by_hello": "Arilou! Something is wrong out on this frontier -- we want to find out what and get home.",
    "HAPPY_RESPONSE": (
        "Clever, stubborn, magnificent child!\n"
        "Even flung forty thousand light-years from Sol, your first instinct is to push back the dark.\n"
        "Do you know how precious that stubborn static is right now? The Sleepers among us\n"
        "call it crude. We Watchers call it the brightest flame left in these stars."
    ),
    "miffed_by_hello": "Why did the Arilou hide The Lantern way out here beyond the Pale Door without telling Earth?",
    "MIFFED_RESPONSE": (
        "Anger! Sharp, bright, glorious anger! Oh, how we missed talking to humans!\n"
        "Forgive my delight, Captain. We did not pull you through the gap -- your\n"
        "Precursor-rebuilt flagship answered it alone. We kept The Lantern hidden\n"
        "on this shore for centuries because if Falayalaralfali falls to the quiet,\n"
        "the crack will follow our old corridors straight back to Earth."
    ),
    "FRIENDLY_SPACE_HELLO_1": (
        "Ah, our bright star-farer! Even in the deep Pale Drift your ship hums with stubborn life.\n"
        "Step gently whenever you pass between stars, Captain."
    ),
    "FRIENDLY_SPACE_HELLO_2": (
        "Hello again, clever child. Your curiosity cuts right through the mist\n"
        "like a silver prow through still water."
    ),
    "FRIENDLY_SPACE_HELLO_3": (
        "Last night while your crew dreamed, the Sleepers tried to listen -- and your dreams\n"
        "were so loud and contradictory they fled in confusion! Splendid work, Captain."
    ),
    "FRIENDLY_SPACE_HELLO_4": "Did your charts bring you to us, Captain, or did the wind lean your way?",
    "FRDLY_HOMEWORLD_HELLO_1": (
        "Welcome at last to Falayalaralfali -- our sanctuary inside QuasiSpace, Captain!\n"
        "Out in TrueSpace you saw only mystery, so hear the truth here where the glass is clear:\n"
        "we built The Lantern centuries ago to watch a thin seam separating TrueSpace, QuasiSpace,\n"
        "and a deeper abyss Below. Five years ago, when you shattered the Sa-Matra, that shockwave\n"
        "rattled the floor beneath us -- and your salvaged Precursor hull answered the crack.\n"
        "Watch your Starmap slowly over time: heavy rift shocks and repeated QuasiSpace tears\n"
        "dim distant frontier stars into static -- a creeping pressure we call the Drifting Silence.\n"
        "It moves slowly, Captain, so do not panic: use portals thoughtfully, unite frontier allies\n"
        "to push the Stillness back, and ask us about the Silence anytime. And if you recover an\n"
        "intact Precursor drive core from outer wreckage, bring it here so we can tune your keys."
    ),
    "FRDLY_HOMEWORLD_HELLO_2": (
        "Welcome back to Falayalaralfali, Captain. Every time you visit, the hush recedes a little further."
    ),
    "FRDLY_HOMEWORLD_HELLO_3": (
        "Hello, bright one. Have you felt any Numbness yet? Any urge to stop asking questions?\n"
        "No? Good. Guard that restlessness with your life."
    ),
    "FRDLY_HOMEWORLD_HELLO_4": "The Arilou Watchers stand with you, Captain. How may we aid you?",
    "whats_up_1": "Tell me about the Arilou Schism -- Watchers versus Sleepers.",
    "whats_up_2": "Why does this creeping silence affect your people so deeply while sparing humans?",
    "GENERAL_INFO_1": (
        "For eons we shaped ourselves to glide silently between realities, free of clumsy instincts.\n"
        "That serenity was our shield -- until something below began humming through the cracks.\n"
        "It does not smash minds like the Dnyarri; it soothes them until memory and purpose dissolve.\n"
        "Our Sleepers welcome the hush. We Watchers refuse to forget who we are."
    ),
    "GENERAL_INFO_2": (
        "Millennia ago we watched humanity paint fire on cave walls, argue over stars, and build impossible dreams.\n"
        "Your thoughts are messy, emotional, contradictory -- pure cognitive static!\n"
        "Trying to hush a human mind is like trying to silence a thunderstorm with a whisper."
    ),
    "GENERAL_INFO_3": (
        "The Precursors knew how fragile the floor between spaces can be, Captain.\n"
        "Long before they vanished, they placed quiet counterweights across this rim to keep\n"
        "the currents steady. Now those currents are fraying."
    ),
    "GENERAL_INFO_4": (
        "Be wary of smiling strangers who speak of 'below' and 'happy campers,' Captain.\n"
        "Where the skin between spaces grows thin, strange fingers poke up into the light."
    ),
    "why_you_here": "Why do Arilou skiffs keep patrolling this edge of the Pale Drift?",
    "LEARN_THINGS": (
        "We are stitching tears in the skin between HyperSpace and QuasiSpace.\n"
        "Every eddy we steady buys Falayalaralfali -- and The Lantern -- another month of quiet sleep."
    ),
    "give_me_info_1": "Can the Arilou Watchers help us navigate this frontier safely?",
    "ARILOU_HINTS_1": (
        "Walk softly through QuasiSpace, bright child -- our eddies touch many distant corners\n"
        "of this rim, yet tearing portals over and over slowly strains the floor beneath us.\n"
        "Visit our sanctuary here at Falayalaralfali whenever you need counsel."
    ),
    "give_me_info_2": "What can you tell us about anyone else living out on this frontier?",
    "ARILOU_HINTS_2": (
        "We do not meddle in the ledgers of younger travelers, Captain -- though if you seek\n"
        "worldly charts or unfamiliar hardware, the Melnorme still anchor their trading vessels\n"
        "around supergiant stars out this way."
    ),
    "ARILOU_HINTS_3": (
        "Not every armored shadow patrolling these lanes is the enemy you fought in Orion.\n"
        "Listen before you fire, Captain -- old oaths carry long memories out here."
    ),
    "ARILOU_HINTS_4": (
        "Some survivors hid behind crystal song, others behind thick lead walls, and others\n"
        "behind clouds of noise. You will recognize them when your path crosses theirs."
    ),
    "GOT_PART_YET_1": (
        "Have you recovered an intact Precursor drive core from the outer rim wreckage, Captain?\n"
        "Bring it here through QuasiSpace and our looms can steady our eddy and tune your key."
    ),
    "GOT_PART_YET_2": (
        "Our Watchers have the QuasiSpace looms ready, Captain. Have you found an intact core yet?"
    ),
    "ABOUT_WAR": (
        "Three realities stack here like thin glass, Captain: TrueSpace above, our QuasiSpace\n"
        "sanctuary in the middle, and a dark pressure we call Below underneath.\n"
        "The Drifting Silence is what happens when that glass shudders -- major upheavals across\n"
        "the frontier, or every fourth rift torn into QuasiSpace, slowly dims another outer star\n"
        "into static while the Stillness sphere inches outward.\n"
        "Your salvaged Precursor hull also sings louder as you bolt on heavy exotic cannons,\n"
        "raising your Echo signature so hunters below notice you sooner. Yet you are far from\n"
        "helpless: fly a quieter loadout when you want stealth, use QuasiSpace portals sparingly,\n"
        "and win major allies to visibly push the Stillness back. Even dimmed static stars are\n"
        "worth visiting -- phantom echoes from your old Vindicator still bleed through their dark."
    ),
    "ABOUT_URQUAN": (
        "Grim, armored hulls patrol parts of this rim under an ancient vigil of their own.\n"
        "Speak carefully if your prow meets theirs -- and keep watch for what waits past their cordon."
    ),
    "UMGAH_UNDER_COMPULSION": (
        "Our scouts detected an eerie psychic resonance echoing near <% comm.getStarName(\"Beta Shoalstar\", \"talking pet\") %>.\n"
        "Something old is riding that static carrier."
    ),
    "GO_FIND_OUT": (
        "Tread carefully around <% comm.getStarName(\"Beta Shoalstar\", \"talking pet\") %>, Captain --\n"
        "not every noisy broadcast out on this rim is as mindless as it sounds."
    ),
    "ABOUT_PORTAL": (
        "Our silver Portal Spawner slips cleanly into QuasiSpace, Captain -- yet do not ask where\n"
        "lost skiffs drift when a fold collapses. Some currents beneath our garden are best left\n"
        "undisturbed."
    ),
    "ABOUT_TPET": (
        "Older psychic relics still slumber in the wreckage of this rim, Captain.\n"
        "Never wake a sleeping voice unless you are certain whose mind holds the leash."
    ),
    "PORTAL_AGAIN": (
        "Bring us an intact Precursor Anchor Core from the wreckage of the rim, Captain,\n"
        "and we Watchers will steady our eddy and tune your QuasiSpace key."
    ),
    "got_it": "We salvaged the intact Anchor Core from the Penitent dreadnought wreck!",
    "CLEVER_HUMAN": (
        "Magnificent! Look at that un-dimmed Precursor alloy -- still thrumming with Anchor resonance!\n"
        "The Sleepers are waking up already! Hold steady while we anchor Falayalaralfali and tune your coils..."
    ),
    "GIVE_PORTAL": (
        "It is done! Falayalaralfali is anchored -- the Stillness Sphere is shrinking already!\n"
        "Your Pale Door Key now opens QuasiSpace for just 1 FUEL per jump, AND we have mounted our\n"
        "Precursor Flare Stabilizer in your Devices bay! Fly to the Lattice Forge at <% comm.getStarName(\"Delta Lattice\", \"chmmr\") %>\n"
        "and activate the Flare Stabilizer in orbit to awaken the Lattice Architects!"
    ),
    "APOLOGIZE_AT_HOMEWORLD": (
        "Even when you strike in confusion, we remember what draws you across the Drift.\n"
        "Come speak with us peacefully at Falayalaralfali -- enter through your Pale Door Key or the natural\n"
        "Pale Door at <% comm.getPoint(\"43.8 : 637.2\", \"arilou\") %> (open 8 days every month starting the 14th!)."
    ),
    "bye_friendly_space": "Stay awake, Watchers. Farewell.",
    "GOODBYE_FRIENDLY_SPACE": "Keep your static fierce, bright child.",
    "bye_friendly_homeworld": "We will seal the Bleed, Watchers. Farewell.",
    "GOODBYE_FRDLY_HOMEWORLD": "May the Lantern guide you through the mist, Captain.",
}

MELNORME_OVERRIDES = {
    "HELLO_NOW_DOWN_TO_BUSINESS_1": (
        "Ah! The lone human vessel that just crossed the Pale Door!\n"
        "I am Trader Krell, Senior Bridge-Trader of the Melnorme Guild's Deep-Rim Branch.\n"
        "Notice my sleeker Bridge-Ship and advanced optics? Our Guild spans vast stretches of the galaxy --\n"
        "the modest trading skiffs Earth met in Orion were merely a frontier outpost.\n"
        "Now, forty thousand light-years from Sol, shall we talk Bridge Credits?"
    ),
    "HELLO_NOW_DOWN_TO_BUSINESS_2": (
        "Greetings, Captain of the Vanguard! Trader Krell of the Deep-Rim Melnorme Directorate.\n"
        "Our Guild is far larger and more widely traveled than humanity ever saw near Sol --\n"
        "and out here in the Pale Drift, information remains the finest currency in any galaxy.\n"
        "Care to inspect my Bridge-Ship inventory?"
    ),
    "HELLO_NOW_DOWN_TO_BUSINESS_3": (
        "Well met beyond the Pale Door! Trader Krell here -- Senior Deep-Rim Melnorme franchise.\n"
        "Our vessels out here carry far more advanced Precursor archives than our Orion-Arm cousins!\n"
        "Bring me biological scans or Rare World coordinates, and I will unlock exotic tech blueprints\n"
        "and exact star coordinates across the entire Pale Drift!"
    ),
    "KNOW_OF_YOU": (
        "Of course I recognize a Precursor cruiser! The Melnorme are a vast galaxy-spanning race\n"
        "spread across multiple spiral arms, far beyond the frontier traders Earth met during the war.\n"
        "My Deep-Rim Directorate Bridge-Ship carries upgraded optics and long-range sensors --\n"
        "and watching your rebuilt Vanguard tear through the Pale Door alone was unforgettable!"
    ),
    "how_know": "You're Melnorme -- yet your Bridge-Ship and gear look far more advanced than in Orion!",
    "KNOW_BECAUSE": (
        "Sharp eyes, Captain! Humanity only ever encountered our modest Orion-Arm trading skiffs.\n"
        "The Melnorme Trader Guild spans tens of thousands of light-years across the galaxy,\n"
        "and our Deep-Rim Directorate mapped these QuasiSpace spurs long before your rift opened.\n"
        "Out here we fly next-generation Bridge-Ships -- and stock far rarer Precursor blueprints!"
    ),
    "what_about_yourselves": "How far does the Melnorme Guild reach -- and what do you know about the Drift?",
    "NO_TALK_ABOUT_OURSELVES": (
        "Our Guild spreads across spiral arms Earth never charted, Captain -- trade routes older\n"
        "than human spaceflight! Most Deep-Rim Guild secrets cost Bridge Credits, of course,\n"
        "yet I will tell you one thing gratis: our senior archivists have whispered for centuries\n"
        "about ten Rainbow Beacons leading past this cluster to an Eleventh Beacon!"
    ),
    "HELLO_AND_DOWN_TO_BUSINESS_1": "Welcome back to Krell's Bridge-Ship! Ready to trade Drift data for Precursor tech?",
    "HELLO_AND_DOWN_TO_BUSINESS_2": "Ah, my favorite noisy customer! The Stillness hasn't dulled your appetite for bargains, I hope?",
    "HELLO_AND_DOWN_TO_BUSINESS_3": "Greetings, Captain! Fresh Pale Drift charts and rare Anchor telemetry await.",
    "HELLO_AND_DOWN_TO_BUSINESS_4": "Trader Krell at your service! Still collecting biological scans and Rare World coordinates?",
    "HELLO_AND_DOWN_TO_BUSINESS_5": "Well met in the mist, Captain! Let us balance our Bridge Credit ledgers.",
    "TRADING_INFO": (
        "I buy Pale Drift bio-scans plus all twenty-six rare survey worlds!\n"
        "Ten Rainbow Beacons pay +500 Credits and +2,500 Lantern RU each.\n"
        "Eight Prism-Diamond Worlds pay +750 Credits and +4,000 RU each.\n"
        "Eight Obsidian Black Worlds pay +1,000 Credits and +5,500 RU each.\n"
        "Open Rare Worlds for clues and RU exchange -- or Ship Blueprints to browse hull designs!"
    ),
    "BUY_OR_SELL": "Shall we buy upgrades and Drift intelligence, or sell your latest discoveries?",
    "FRIENDLY_GOODBYE": "Safe jumps through the Pale Drift, Captain -- and keep an eye out for that Eleventh Rainbow World!",
    "name_1": "The Pale Watch",
    "name_2": "The Lantern Accord",
    "name_3": "The Resonance Fleet",
    "name_4": "The Drift Vanguard",
    "OK_BUY_EVENT_1": (
        "SIPHON INTEL -- THE DEAD RELAY: Before judging Factor Krag at <% comm.getStarName(\"Beta Smiling Reef\", \"druuge\") %>,\n"
        "land on the ruined listening relay at <% comm.getStarName(\"Gamma Tidepool\", \"burvixese\") %>.\n"
        "Its black-box carrier log exposes why the Veshari Tuning Matrix was siphoned -- and who forced Krag's hand!"
    ),
    "OK_BUY_EVENT_2": (
        "THRESHOLD INTEL -- ALPHA PLUMBLINE: The visible spire of the Bleed\n"
        "looms at <% comm.getStarName(\"Alpha Plumbline\", \"samatra\") %> inside <% comm.getConstellation(\"Plumbline\", \"samatra\") %>.\n"
        "Yet my Deep-Rim sensors read it as a hollow projection cast up from Under-Space itself!"
    ),
    "OK_BUY_EVENT_3": (
        "WARD & MEMBRANE INTEL: The Static Cult runs its Hijack Jammer from <% comm.getStarName(\"Beta Shoalstar\", \"talking pet\") %>.\n"
        "Meanwhile, over at <% comm.getStarName(\"Eta Ephemeris\", \"taalo protector\") %>, an Iron Penitent patrol guards an Orz door\n"
        "holding the Phase Membrane Archivist Vance needs to forge your second Portal Spawner!"
    ),
    "OK_BUY_EVENT_4": (
        "QUASISPACE HIGHWAY: You already carry the prototype Pale Door Key (3 fuel per jump)!\n"
        "Jump into QuasiSpace to visit Falayalaralfali -- or use the natural Pale Door\n"
        "near <% comm.getConstellation(\"Falayward\", \"arilou\") %> (open 8 days every month starting the 14th)!"
    ),
    "OK_BUY_EVENT_5": (
        "BLACK BOX & ANCHOR CORE: A fallen Iron Penitent dreadnought at <% comm.getStarName(\"Epsilon Stingveil\", \"urquan wreck\") %>\n"
        "holds BOTH a Fatigue Black Box for Archivist Vance AND an intact Precursor Anchor Core.\n"
        "Deliver the Anchor Core to Falayalaralfali to cut Pale Door Key jumps down to 1 fuel!"
    ),
    "OK_BUY_EVENT_6": (
        "LATTICE ARCHITECTS: Dormant crystalline Precursor caretakers wait in orbit at <% comm.getStarName(\"Delta Lattice\", \"chmmr\") %>.\n"
        "Orbit any TWO Precursor Rainbow Worlds across the Drift to capture Twin Lattice Frequencies --\n"
        "that signal wakes the Architects automatically so they can fuse your Harmonic Core!"
    ),
    "OK_BUY_EVENT_7": (
        "VESHARI TUNING MATRIX & CORE: Check the Dead Relay at <% comm.getStarName(\"Gamma Tidepool\", \"burvixese\") %>,\n"
        "confront Factor Krag at <% comm.getStarName(\"Beta Smiling Reef\", \"druuge\") %>, then settle with the Static Cult\n"
        "at <% comm.getStarName(\"Beta Shoalstar\", \"talking pet\") %> -- or deal with Krag directly.\n"
        "Return the Tuning Matrix to <% comm.getConstellation(\"Longreach\", \"utwig\") %> to claim the Harmonic Core at <% comm.getStarName(\"Delta Longreach\", \"bomb\") %>!"
    ),
    "OK_BUY_EVENT_8": (
        "ANDROSYNTH ECHOES & ABYSSAL SIPHON: Visit Archivist Vance at <% comm.getStarName(\"Threshold Key\", \"syreen\") %>\n"
        "and inspect the Frozen Ark at <% comm.getStarName(\"Eta Ephemeris\", \"taalo protector\") %> plus Echo Vault at <% comm.getStarName(\"Beta Sailsong\", \"ship vault\") %>.\n"
        "Bring Vance 2 Fatigue Black Boxes and the Orz Phase Membrane to forge the Abyssal Siphon!"
    ),
    "OK_BUY_ALIEN_RACE_5": (
        "KORRAK SYNDICATE: Bureaucratic smelter-brokers at <% comm.getStarName(\"Beta Smiling Reef\", \"druuge\") %>.\n"
        "Factor Krag hoards fuel and quotes Section 4 tariffs -- yet his ledgers may be the only valve\n"
        "keeping the Stillness Frontier from collapsing under Siphon pressure!"
    ),
    "OK_BUY_ALIEN_RACE_8": (
        "LATTICE ARCHITECTS: Dormant crystalline Precursor caretakers at <% comm.getStarName(\"Delta Lattice\", \"chmmr\") %>.\n"
        "Sync two Rainbow Beacon Worlds to wake them and fuse the Harmonic Core onto your flagship!"
    ),
    "OK_BUY_ALIEN_RACE_11": (
        "ARILOU WATCHERS: Their sanctuary Falayalaralfali sits inside QuasiSpace, reachable via your Pale Door Key\n"
        "or the monthly rift near <% comm.getConstellation(\"Falayward\", \"arilou\") %>.\n"
        "Bring them the Anchor Core from <% comm.getStarName(\"Epsilon Stingveil\", \"urquan wreck\") %> for 1-fuel jumps!"
    ),
    "OK_BUY_ALIEN_RACE_14": (
        "SPATHI REFUGE: An older Spathi Retreat Flotilla slipped through a shimmer years ago and dug bunkers\n"
        "near <% comm.getStarName(\"Delta Threshold\", \"spathi\") %> -- posting poor Scout Clench on Quiet Rim as their lookout!"
    ),
    "OK_BUY_ALIEN_RACE_15": (
        "ANDROSYNTH ECHOES: Survivors led by Archivist Vance at <% comm.getStarName(\"Threshold Key\", \"syreen\") %>.\n"
        "Bring her two Fatigue Black Boxes and an Orz Phase Membrane so she can open Faraday Chamber Zero\n"
        "and braid Portal Spawner #2 -- the Abyssal Siphon!"
    ),
    "OK_BUY_HISTORY_1": (
        "PRECURSOR EVACUATION TRAIL: Two hundred thousand years ago, the Precursors did not vanish by whim.\n"
        "They detected the first hairline fracture into Below and seeded ten Rainbow Beacons across space --\n"
        "leading outward toward an Eleventh Rainbow World beyond the Pale Drift."
    ),
    "OK_BUY_HISTORY_2": (
        "THE VOICE OF BELOW: Unlike conquering empires, the Stillness does not want territory or slaves.\n"
        "It drinks cognitive dissonance -- curiosity, grief, ambition, art -- smoothing living stars into\n"
        "mirror-flat silence."
    ),
    "OK_BUY_HISTORY_3": (
        "THE IRON PENITENTS: Long before the Ur-Quan fractured into Kzer-Za and Kohr-Ah back in Orion,\n"
        "one expeditionary fleet followed a Precursor distress beacon into the Pale Drift.\n"
        "Witnessing the Bleed, they swore a Third Doctrine: the Path of the Anchor."
    ),
    "OK_BUY_HISTORY_4": (
        "THE UNDER-SPACE DOOR: Over at <% comm.getStarName(\"Eta Ephemeris\", \"taalo protector\") %>,\n"
        "Iron Penitents quarantine an ancient rift seam where the Orz slip upward from Below.\n"
        "Clear that patrol and the Orz will grant you the Phase Membrane needed to survive Under-Space!"
    ),
    "OK_BUY_HISTORY_9": (
        "THE THRESHOLD: Inside <% comm.getConstellation(\"Plumbline\", \"samatra\") %> (<% comm.getStarName(\"Alpha Plumbline\", \"samatra\") %>)\n"
        "hangs the Shadow Mirage -- while the True Threshold Heart waits deep inside Under-Space at 500.0 : 615.0!"
    ),
}

from .wave1_krell import KRELL_WAVE1_OVERRIDES
from .wave1_vance_clench_laleel import COMMANDER_WAVE1_OVERRIDES
from .wave3_arilou_chmmr import ARILOU_WAVE3
from .wave3_orz_starbase import STARBASE_WAVE3

MELNORME_OVERRIDES.update(KRELL_WAVE1_OVERRIDES)
COMMANDER_OVERRIDES.update(COMMANDER_WAVE1_OVERRIDES)
ARILOU_OVERRIDES.update(ARILOU_WAVE3)
STARBASE_OVERRIDES.update(STARBASE_WAVE3)

