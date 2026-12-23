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
        "quiet. Only your Precursor-rebuilt flagship came through the 2159 rift!\n"
        "Before you depart, open OUTFIT VANGUARD and install our Arilou DRIFT REFINERY\n"
        "so your cargo bay can refine mined minerals into HyperSpace fuel anywhere!\n"
        "Two Arilou Skiffs are already flying your wing."
    ),
    "HAPPENED_TO_EARTH": (
        "I know your ship, Captain -- and your record against the Ur-Quan and Sa-Matra.\n"
        "Something ancient -- something we call the Stillness, the Voice of Below -- is bleeding into QuasiSpace.\n"
        "Watch the dark Stillness Sphere expanding on your StarMap: whole civilizations inside it go Numb,\n"
        "losing memory and will. Every Harmonic Anchor you restore physically pushes the Stillness back!"
    ),
    "URQUAN_LEFT": (
        "To seal the Bleed -- and reopen the Long Door Home to Sol -- follow three clear opening leads:\n"
        "1) Equip our Arilou DRIFT REFINERY in OUTFIT VANGUARD so you can refine ore into fuel in deep space.\n"
        "2) Trade wildlife scans & Rare Worlds with Trader Krell at <% comm.getStarName(\"Alpha Braidstar\", \"melnorme 1\") %> for tech blueprints.\n"
        "3) Seek the Mycelid Chorus at <% comm.getStarName(\"Cunning\", \"supox\") %> and the Veshari at <% comm.getStarName(\"Eta Longreach\", \"utwig\") %>\n"
        "to begin restoring the Five Harmonic Anchors! Tell me, Captain -- how do we answer this darkness?"
    ),
    "cook_their_butts": (
        "Forty thousand light-years from home? Fine -- let's light up the Drift and kick the Stillness back Below!"
    ),
    "overthrow_evil_aliens": (
        "We will outthink the Bleed, Laleel. Ride QuasiSpace, gather the Five Anchors, and learn every secret this Drift hides."
    ),
    "annihilate_those_monsters": (
        "We unite the lost races of the Pale Drift, forge a fleet worthy of the Precursors, and seal the Threshold for good."
    ),
    "COOK_BUTTS": (
        "Ha! That right there -- that reckless human grit -- is exactly what this quiet frontier needs!\n"
        "The Stillness has no idea what just fell through its ceiling."
    ),
    "OVERTHROW_ALIENS": (
        "Cunning and patient. Good. In a region where curiosity itself can attract the Voice of Below,\n"
        "a careful Captain uses QuasiSpace wisely and keeps both crew and mind intact."
    ),
    "KILL_MONSTERS": (
        "Spoken like the veteran who broke the Sa-Matra. The Lantern's dockyards and refit bays are yours, Captain."
    ),
    "THIS_MAY_SEEM_SILLY": (
        "Before you cast off into the Pale Drift, Captain, our beacon needs a banner to broadcast\n"
        "to every survivor, trader, and splinter-fleet listening in the dark.\n"
        "What shall we name this new coalition beyond the Pale Door?"
    ),
    "name_1": "The Pale Watch!",
    "name_2": "The Lantern Accord!",
    "name_3": "The Resonance Fleet!",
    "name_4": "The Drift Vanguard!",
    "OK_THE_NAFS": (
        "The Pale Watch. A steady flame against the Numbness. I like the sound of that, Captain."
    ),
    "OK_THE_CAN": (
        "The Lantern Accord. A beacon for every civilization stranded in the quiet dark. Well chosen."
    ),
    "OK_THE_UFW": (
        "The Resonance Fleet. Let the Voice of Below hear us singing all the way to the Threshold!"
    ),
    "OK_THE_NAME_IS_EMPIRE": (
        "The Drift Vanguard! Bold, noisy, and impossible to forget. That will certainly rattle the Stillness."
    ),
    "STARBASE_WILL_BE_READY": (
        "The Lantern's shipyard, outfitters, and mineral smelters are open now -- no need to redock!\n"
        "First, open OUTFIT VANGUARD and install our Arilou DRIFT REFINERY onto a hull slot so your\n"
        "cargo bay can refine mined minerals straight into HyperSpace fuel inside MANIFEST -> CARGO!"
    ),
    "VERY_IMPRESSIVE": (
        "Magnificent flying, Captain! The Lantern's harmonic array is locked in and ready.\n"
        "Now tell me -- how do we take the fight to the Stillness?"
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
    "NORMAL_GOODBYE_E": "Try not to stare too long into the Still Zones, Captain.",
    "NORMAL_GOODBYE_F": "The Lantern's beacon will stay lit for you, Captain.",
    "NORMAL_GOODBYE_G": "Give the Voice of Below something noisy to chew on, Captain.",
    "NORMAL_GOODBYE_H": "Watch the horizon, Captain.",
    "LIGHT_LOAD_A": "Every ton of Drift ore strengthens the Vanguard against the Bleed, Captain.",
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
    "MEDIUM_LOAD_F": "Good work, Captain -- we will convert every gram into Anchor-grade upgrades.",
    "MEDIUM_LOAD_G": "A fair Drift harvest, Captain.",
    "HEAVY_LOAD_A": "Magnificent haul, Captain! The Lantern shines brighter already!",
    "HEAVY_LOAD_B": "Now THAT is what I call a mother lode, Captain!",
    "HEAVY_LOAD_C": "Extraordinary work, Captain!",
    "HEAVY_LOAD_D": "Whoa, Captain -- your cargo bays are practically singing under that weight!",
    "HEAVY_LOAD_E": "Keep bringing hauls like this, Captain, and the Vanguard will outshine any Void-Shard!",
    "HEAVY_LOAD_F": "Superb piloting and prospecting, Captain.",
    "HEAVY_LOAD_G": "Pure Resonance fuel, Captain! Let us turn this ore into starship steel.",
    "STARBASE_IS_READY": (
        "The Lantern's Precursor cradles are completely calibrated to the <% state.sis.getShipName() %>.\n"
        "Open OUTFIT VANGUARD to equip our Arilou DRIFT REFINERY so your cargo bay can refine\n"
        "minerals into fuel in deep space, commission escorts, or offload ore for RU anytime."
    ),
    "WHAT_KIND_OF_INFO": "Certainly, Captain. What corner of the Pale Drift shall we examine?",
    "WHICH_FUNCTION": "The Lantern can refit the Vanguard (including our Arilou Drift Refinery), build allied escorts, replenish fuel and crew, and analyze Precursor Anchors.",
    "WHICH_HISTORY": "What part of the Drift's history -- or The Lantern's vigil -- do you want to review?",
    "WHICH_MISSION": "What aspect of sealing the Bleed and reopening the Long Door Home shall we discuss?",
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
        "Trade bio-data and Rare Worlds with Trader Krell to unlock all 33 Pale Drift modules!"
    ),
    "ABOUT_CREW": (
        "Dedicated Arilou technicians and rescued Drift spacers are stationed aboard The Lantern,\n"
        "ready to crew the <% state.sis.getShipName() %> and your escort wing.\n"
        "Remember: every crew member you bring home alive adds stubborn willpower against the Numbness."
    ),
    "ABOUT_SHIPS": (
        "Our automated Precursor dockyard can construct any allied ship class once that faction shares its schematics.\n"
        "You already have Arilou Skiffs unlocked; winning over the Veshari, Mycelids, Androsynth Echoes,\n"
        "and Iron Penitents will give you a fleet capable of storming the Threshold itself."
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
        "HOWEVER, Trader Krell's Melnorme Bridge-Ship pays handsomely in Bridge Credits for Pale Drift lifeform data\n"
        "and Precursor Beacon (Rainbow World) coordinates!"
    ),
    "GET_MINERALS": (
        "Mine nearby mineral-rich worlds first to upgrade your Vanguard's thrusters, fuel tanks, and cargo bays.\n"
        "A fast ship with deep fuel reserves can explore the entire Pale Drift without ever getting stranded."
    ),
    "ABOUT_ALIENS": (
        "Every civilization in the Pale Drift has survived the Stillness in a different way.\n"
        "The Veshari use crystal song; the Korrak hoard scrap; the Mycelids root their memories in soil;\n"
        "the Androsynth Echoes hide in lead bunkers; and the Iron Penitents keep an eternal vigil.\n"
        "Speak first whenever you can -- diplomacy unlocks the Harmonic Anchors."
    ),
    "MUST_DEFEAT": (
        "We cannot simply outshoot the Voice of Below, Captain. The Stillness is a fissure in reality itself.\n"
        "To seal the Bleed and reopen the Long Door Home, we must recover the Five Harmonic Anchors,\n"
        "forge a resonant counter-charge around the Harmonic Core, break through the Void-Shard guards,\n"
        "and detonate the Resonance Pulse inside the Threshold itself."
    ),
    "DEFEAT_LIKE_SO": (
        "Three pillars will win this campaign: first, an upgraded Vanguard with maxed thrusters, dynamos, and weapons;\n"
        "second, an alliance of Drift factions to unlock the Five Harmonic Anchors;\n"
        "and third, the amplified Harmonic Core to collapse the Threshold tear for good."
    ),
    "FIND_URQUAN": (
        "The Iron Penitents and Stillness Void-Shards both patrol near the Threshold.\n"
        "Trader Krell's Melnorme intelligence network and the Arilou Watchers can pinpoint their constellations."
    ),
    "FIGHT_URQUAN": (
        "Stillness Void-Shards are terrifyingly fast and unleash an expanding hush-nova up close.\n"
        "Never brawl one head-on in an un-upgraded hull: invest in thrusters, point-defense lasers,\n"
        "and agile allied escorts like Veshari Resonators or Arilou Skiffs."
    ),
    "ALLY_LIKE_SO": (
        "Follow our five Anchor trails in order:\n"
        "1) Fire your Pale Door Key into QuasiSpace to visit the Arilou Watchers at Falayalaralfali.\n"
        "2) Meet the Mycelids at <% comm.getStarName(\"Cunning\", \"supox\") %> & Veshari at <% comm.getStarName(\"Eta Longreach\", \"utwig\") %>.\n"
        "3) Aid Archivist Vance's Androsynth Echoes at <% comm.getStarName(\"Threshold Key\", \"syreen\") %> and visit Trader Krell at <% comm.getStarName(\"Alpha Braidstar\", \"melnorme 1\") %>!"
    ),
    "STRONG_LIKE_SO": (
        "Mine exotic worlds for RU, trade bio-scans to Trader Krell at <% comm.getStarName(\"Alpha Braidstar\", \"melnorme 1\") %> for Precursor hull tech,\n"
        "and unlock allied shipyards by helping the factions of the Pale Drift."
    ),
    "ABOUT_OTHER": (
        "Several outer constellations near <% comm.getConstellation(\"Coilreach\", \"pkunk\") %>, "
        "<% comm.swapIfSeeded(\"directly coreward \", \"near the \") %>"
        "<% comm.getConstellation(\"Lanthorn\", \"zoqfot\") %>"
        "<% comm.swapIfSeeded(\" Lattice\", \" constellation\") %>, and "
        "<% comm.getConstellation(\"Shifting\", \"thraddash\") %> went completely quiet before we arrived.\n"
        "Their worlds now hold only silent Precursor ruins -- including the Crystal Spindle at <% comm.getStarName(\"Beta Coilreach\", \"pkunk\") %>\n"
        "and the Resonance Helix at <% comm.getStarName(\"Iota Shifting\", \"aqua helix\") %>!"
    ),
    "ABOUT_SHOFIXTI": (
        "The old outpost near <% comm.getStarName(\"Iota Wyrmdrift\", \"shofixti\") %> fell silent to the Bleed long ago.\n"
        "Focus on our living allies across the Pale Drift instead, Captain."
    ),
    "ABOUT_YEHAT": (
        "Those ancient star-lanes fell silent before the fatigue-storm. Only empty ruins remain out there now."
    ),
    "ABOUT_ARILOU": (
        "My own people, Captain -- and I will not lie to you about us.\n"
        "Fire your Pale Door Key in HyperSpace to visit Falayalaralfali inside QuasiSpace.\n"
        "Bring them the Anchor Core from <% comm.getStarName(\"Epsilon Stingveil\", \"urquan wreck\") %> to cut your Key cost to 1 fuel\n"
        "and claim the Precursor Flare Stabilizer!"
    ),
    "ABOUT_CHENJESU": (
        "In the Pale Drift, the ancient crystalline Lattice Architects sleep in stasis at <% comm.getStarName(\"Delta Lattice\", \"chmmr\") %>.\n"
        "Activate the Arilou's Flare Stabilizer in orbit there to awaken them and fuse the Harmonic Core!"
    ),
    "ABOUT_MMRNMHRM": (
        "The Lattice Architects at <% comm.getStarName(\"Delta Lattice\", \"chmmr\") %> build heavy Conduit sentinels\n"
        "whose Precursor crystal-matrix shares deep roots with your own Vanguard."
    ),
    "ABOUT_SYREEN": (
        "Archivist Vance and the Androsynth Echoes hide in lead-lined bunkers at <% comm.getStarName(\"Threshold Key\", \"syreen\") %>!\n"
        "They escaped the Orz purge through QuasiSpace and hold the Echo Shuttle needed to unlock the Stabilizer Vault\n"
        "at <% comm.getStarName(\"Beta Sailsong\", \"ship vault\") %>!"
    ),
    "ABOUT_URQUAN": (
        "The Iron Penitents! A lost Ur-Quan splinter who swore a Third Doctrine: the Path of the Anchor.\n"
        "Bring them Anchor proof (the Stillness Ward, unlocked Stabilizer Vault, or Harmonic Core) and speak\n"
        "the Oath of the Anchor -- they will ally with you and lift their cordon around the Threshold!"
    ),
    "ABOUT_MYCON": (
        "Those volcanic systems fell silent to the Bleed long ago -- only unguarded Precursor relics remain."
    ),
    "ABOUT_SPATHI": (
        "Scout Clench's lookout pod crashed out on Quiet Rim (Planet 6 in this very Lantern system)!\n"
        "Pick him up safely whenever you're ready for a nervous extra escort."
    ),
    "ABOUT_UMGAH": (
        "That distant sector went silent under the Stillness long ago -- only quiet glass ruins remain there."
    ),
    "ABOUT_ANDROSYNTH": (
        "Back in Orion, the Androsynth vanished overnight when their dimensional drives drew the Orz.\n"
        "Check the ruins near <% comm.getStarName(\"Gamma Ephemeris\", \"androsynth\") %> -- or fly straight to\n"
        "Archivist Vance's surviving Echo Vault at <% comm.getStarName(\"Threshold Key\", \"syreen\") %>!"
    ),
    "ABOUT_VUX": (
        "Only silent, Numb ruins remain in those outer lanes. Focus on the living Drift factions instead."
    ),
    "ABOUT_ILWRATH": (
        "The raiders who once prowled near the Lattice Forge are long gone -- the Forge at <% comm.getStarName(\"Delta Lattice\", \"chmmr\") %> is clear."
    ),
    "ABOUT_PRECURSORS": (
        "Two hundred thousand years ago, the Precursors built ten Rainbow Beacons and Five Harmonic Anchors\n"
        "to hold back the Stillness. Trader Krell at <% comm.getStarName(\"Alpha Braidstar\", \"melnorme 1\") %>\n"
        "pays handsomely for Rainbow World coordinates and sells exact Drift intelligence!"
    ),
    "ABOUT_OLD_RACES": (
        "Before the Drift fell quiet, an elder race near <% comm.getConstellation(\"Ephemeris\", \"taalo protector\") %>\n"
        "forged the Stillness Ward -- visit the Orz at <% comm.getStarName(\"Alpha Ephemeris\", \"orz\") %> or check\n"
        "<% comm.getStarName(\"Eta Ephemeris\", \"taalo protector\") %> to recover it!"
    ),
    "ABOUT_ALIENS_ON_EARTH": (
        "For ten thousand years, the Arilou slipped into human skies in silver skiffs -- nudging your curiosity,\n"
        "preserving that wild creative static in your minds. We always feared the day Below would wake.\n"
        "Now that day has come."
    ),
    "URQUAN_STARTED_WAR": (
        "The Bleed began long before our fatigue-storm. Centuries ago, a fissure opened near\n"
        "<% comm.getConstellation(\"Shoalstar\", \"talking pet\") %>, leaking a cold silence across the outer Drift.\n"
        "One by one, starfaring cultures forgot why they built starships."
    ),
    "WAR_WAS_LIKE_SO": (
        "The Iron Penitents fought a desperate holding action across <% comm.getConstellation(\"Alabaster\", \"vux\") %>\n"
        "and <% comm.getConstellation(\"Shale\", \"mycon\") %>, trying to wall off the expanding Still Zones.\n"
        "Without the Five Harmonic Anchors, even their Anchorite dreadnoughts could only slow the tide."
    ),
    "LOST_WAR_BECAUSE": (
        "When the Veshari's Great Chime cracked and the signals from <% comm.getStarName(\"Pilotstar\", \"start colony\") %>\n"
        "and <% comm.getStarName(\"Delta Lattice\", \"chmmr\") %> went dark, Falayalaralfali itself began slipping out of QuasiSpace.\n"
        "That is when the Arilou Watchers opened the Pale Door and called your flagship."
    ),
    "AFTER_WAR": (
        "Now all of us -- human, Arilou, Melnorme, and Drift survivor alike -- share one fragile harbor: the Lantern.\n"
        "Either we light the Five Harmonic Anchors and seal the Threshold, or the Pale Drift claims us too."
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
        "Trader Krell's Melnorme Bridge-Ship has broadcast a commercial beacon from\n"
        "<% comm.getStarName(\"Alpha Braidstar\", \"melnorme 1\") %>. He says he survived the fatigue-storm\n"
        "with his entire cargo of Precursor tech intact -- and is eager to trade for Drift bio-data!"
    ),
    "STARBASE_BULLETIN_9": (
        "Trader Krell checked in again on the Lantern frequency, Captain. He says he has fresh Pale Drift charts\n"
        "and Precursor upgrades waiting whenever you have Bridge Credits to spend."
    ),
    "STARBASE_BULLETIN_10": (
        "Our deep-space array detected a faint Rift Relay ping echoing from Jade Eddy in this very system.\n"
        "Nothing hostile -- just the Lantern's outer harmonic buoys stabilizing."
    ),
    "STARBASE_BULLETIN_11": (
        "Captain, Scout Clench's Spathi flotilla just panicked at a passing shadow and bolted for their bunker!\n"
        "Typical Spathi nerves... they may need a stern pep-talk if we want their ships back."
    ),
    "STARBASE_BULLETIN_12": (
        "We are receiving a broad-beam harmonic transmission from the direction of <% comm.getStarName(\"Epsilon Chisel\", \"zoq scout\") %>.\n"
        "Someone out there is answering the Lantern Accord's call!"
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
        "We must uncover how the Voice of Below anchors the Still Zones -- seek out the Androsynth Echoes,\n"
        "the Veshari bell-makers, and Trader Krell's Melnorme archives."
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
    "our_mission": "Advise me on sealing the Bleed and getting home.",
    "what_about_urquan": "How do we deal with the Stillness and the Iron Penitents?",
    "how_defeat": "What is our full plan to seal the Threshold?",
    "how_find_urquan": "Where do we find the Threshold and the Anchors?",
    "how_fight_urquan": "How should we fight Stillness Void-Shards?",
    "the_war": "Tell me how the Bleed began.",
    "what_about_alliance": "Drift Allies & Arilou Watchers.",
    "what_about_hierarchy": "The Penitents, Stillness & Outer Enclaves.",
    "syreen": "The Androsynth Echoes (Archivist Vance).",
    "urquan": "The Iron Penitents (Third Doctrine).",
    "spathi": "Scout Clench & the Spathi Refuge.",
    "new_devices": "Can the Lantern's scholars analyze the Anchors and relics we found?",
    "what_do_now": "Laleel, what should our next move in the Pale Drift be?",
}

ARILOU_OVERRIDES = {
    "INIT_HELLO": (
        "Ah... our noisy, shining human has crossed the mist at last!\n"
        "We are the Arilou Watchers of Falayalaralfali.\n"
        "Do you feel it, Captain? The quiet tugging at the edges of your thoughts?\n"
        "No? Wonderful. Your mind still crackles like summer lightning."
    ),
    "confused_by_hello": "Wait -- Caretaker Laleel said you summoned us on purpose. Why did you pull us into the Pale Drift?",
    "CONFUSED_RESPONSE": (
        "Because Falayalaralfali is slipping, child, and we are forgetting how to care!\n"
        "For ten thousand of your years we hid humanity behind the curtain of the stars,\n"
        "keeping you safe from the things that swim Below QuasiSpace.\n"
        "Now the Stillness has found our eddy. Half of our council -- the Sleepers --\n"
        "already sit smiling in silence. Only we Watchers remembered to open the Pale Door\n"
        "and summon the loudest minds in the galaxy: yours."
    ),
    "happy_by_hello": "Arilou! Laleel told us the Bleed is hitting Falayalaralfali. We are here to help you stop it!",
    "HAPPY_RESPONSE": (
        "Clever, stubborn, magnificent child!\n"
        "Even flung forty thousand light-years from Sol, your first instinct is to fight the dark.\n"
        "Do you know how precious that stubborn static is right now? The Sleepers among us\n"
        "call it crude. We Watchers call it the only anchor left that can hold reality upright."
    ),
    "miffed_by_hello": "Why did the Arilou hide The Lantern way out here beyond the Pale Door without telling Earth?",
    "MIFFED_RESPONSE": (
        "Anger! Sharp, bright, glorious anger! Oh, how we missed talking to humans!\n"
        "Forgive my delight, Captain. We did not pull you through the gap -- your\n"
        "Precursor-rebuilt flagship answered it alone. We kept The Lantern hidden\n"
        "on this shore for centuries because if Falayalaralfali falls to the Stillness,\n"
        "the Bleed will follow our old corridors straight back to Earth. Saving the Drift saves Sol."
    ),
    "FRIENDLY_SPACE_HELLO_1": (
        "Ah, our bright star-farer! Even in the deep Pale Drift your ship hums with stubborn life.\n"
        "Tell us -- has your prototype Pale Door Key carried you smoothly across our 15 QuasiSpace portals?"
    ),
    "FRIENDLY_SPACE_HELLO_2": (
        "Hello again, clever child. Your curiosity cuts right through the Stillness fog\n"
        "like a silver prow through still water."
    ),
    "FRIENDLY_SPACE_HELLO_3": (
        "Last night while your crew dreamed, the Sleepers tried to listen -- and your dreams\n"
        "were so loud and contradictory they fled in confusion! Splendid work, Captain."
    ),
    "FRIENDLY_SPACE_HELLO_4": "Did your charts bring you to us, Captain, or did the Pale Door lean your way?",
    "FRDLY_HOMEWORLD_HELLO_1": (
        "Welcome to Falayalaralfali -- our TrueSpace sanctuary deep inside QuasiSpace!\n"
        "Notice how our eddy shimmers pale around the edges? That is the Bleed.\n"
        "Bring us an intact Precursor Anchor Core and we will stabilize our eddy, tune your Pale Door Key\n"
        "down to 1 fuel per jump, and entrust you with our Precursor Flare Stabilizer!"
    ),
    "FRDLY_HOMEWORLD_HELLO_2": (
        "Welcome back to Falayalaralfali, Captain. Every time you visit, the Numbness recedes a little further."
    ),
    "FRDLY_HOMEWORLD_HELLO_3": (
        "Hello, bright one. Have you felt any Numbness yet? Any urge to stop asking questions?\n"
        "No? Good. Guard that restlessness with your life."
    ),
    "FRDLY_HOMEWORLD_HELLO_4": "The Arilou Watchers stand with the Lantern Accord. How may we aid you, Captain?",
    "whats_up_1": "Tell me the truth about the Arilou Schism -- Watchers versus Sleepers.",
    "whats_up_2": "Why does the Stillness affect your people so deeply while sparing humans?",
    "GENERAL_INFO_1": (
        "For eons we shaped ourselves to glide silently between realities, free of clumsy instincts.\n"
        "That serenity was our shield -- until the Voice of Below began humming through the cracks.\n"
        "It does not smash minds like the Dnyarri; it soothes them until memory and purpose dissolve.\n"
        "Our Sleepers welcome the hush. We Watchers refuse to forget who we are."
    ),
    "GENERAL_INFO_2": (
        "Millennia ago we watched humanity paint fire on cave walls, argue over stars, and build impossible dreams.\n"
        "Your thoughts are messy, emotional, contradictory -- pure cognitive static!\n"
        "To the Stillness, trying to quiet a human mind is like trying to silence a thunderstorm with a whisper."
    ),
    "GENERAL_INFO_3": (
        "The Precursors knew this secret too. Before they vanished beyond the Eleventh Rainbow World,\n"
        "they forged the Five Harmonic Anchors to keep QuasiSpace singing.\n"
        "We anchored all 15 QuasiSpace vortices near the great hubs and Anchor worlds of the Drift for you."
    ),
    "GENERAL_INFO_4": (
        "Beware the Orz you meet at the Smiling Reef, Captain. They are not the Stillness itself --\n"
        "they are the fingers of what lives Below, poking up into our light where the barrier has grown thin."
    ),
    "why_you_here": "Why do Arilou skiffs keep patrolling this edge of the Pale Drift?",
    "LEARN_THINGS": (
        "We are stitching tears in the skin between HyperSpace and QuasiSpace.\n"
        "Every fatigue-eddy we stabilize buys Falayalaralfali -- and the Lantern -- another month of life."
    ),
    "give_me_info_1": "Can the Arilou Watchers upgrade our Pale Door Key and help us reach the Threshold?",
    "ARILOU_HINTS_1": (
        "Caretaker Laleel gave you our prototype Pale Door Key -- 3 fuel per jump into QuasiSpace.\n"
        "Bring us an intact Precursor Anchor Core at Falayalaralfali and we will tune your Key down\n"
        "to a single unit of fuel per jump AND hand over our Precursor Flare Stabilizer!"
    ),
    "give_me_info_2": "What else can you tell us about the other races in the Pale Drift?",
    "ARILOU_HINTS_2": (
        "Seek the Mycelid Chorus at <% comm.getStarName(\"Cunning\", \"supox\") %> for the Cracked Chime\n"
        "and mend it for the Veshari bell-makers at <% comm.getStarName(\"Eta Longreach\", \"utwig\") %>."
    ),
    "ARILOU_HINTS_3": (
        "Do not confuse the Iron Penitents with the old Ur-Quan masters of Orion.\n"
        "Show them Anchor proof (Stillness Ward, Vault Seal, or Harmonic Core) and swear the Oath of the Anchor!"
    ),
    "ARILOU_HINTS_4": (
        "Seek Archivist Vance's Androsynth Echoes at <% comm.getStarName(\"Threshold Key\", \"syreen\") %>,\n"
        "and check the Smiling Reef at <% comm.getStarName(\"Alpha Ephemeris\", \"orz\") %> for news of the Stillness Ward."
    ),
    "GOT_PART_YET_1": (
        "Have you recovered the Anchor Core from the fallen Penitent dreadnought at <% comm.getStarName(\"Epsilon Stingveil\", \"urquan wreck\") %>?\n"
        "Bring it through QuasiSpace to Falayalaralfali and we will tune your Key and grant the Flare Stabilizer!"
    ),
    "GOT_PART_YET_2": (
        "Our Watchers have the QuasiSpace looms ready, Captain. Do you have the Anchor Core from <% comm.getStarName(\"Epsilon Stingveil\", \"urquan wreck\") %>?"
    ),
    "ABOUT_WAR": (
        "While you fought for Sol, the first Still Zones were already dimming stars near "
        "<% comm.getStarName(\"Iota Wyrmdrift\", \"shofixti\") %>. When the fatigue-storm struck,\n"
        "we seized the only moment we had to pull your Precursor flagship through the Door."
    ),
    "ABOUT_URQUAN": (
        "The Iron Penitents guard the old vaults near <% comm.getStarName(\"Threshold Key\", \"syreen\") %> "
        "and patrol the edge of the Threshold. Their fallen dreadnought at <% comm.getStarName(\"Epsilon Stingveil\", \"urquan wreck\") %> holds an intact Anchor Core."
    ),
    "UMGAH_UNDER_COMPULSION": (
        "Our scouts detected an eerie Stillness echo pulsing near <% comm.getStarName(\"Beta Shoalstar\", \"talking pet\") %>,\n"
        "though only silent glass ruins remain there now."
    ),
    "GO_FIND_OUT": (
        "Do not waste fuel chasing static ghosts near <% comm.getStarName(\"Beta Shoalstar\", \"talking pet\") %>, Captain!\n"
        "Focus on the Harmonic Anchors and Vance's Abyssal Siphon -- every step weakens the Bleed!"
    ),
    "ABOUT_PORTAL": (
        "Your prototype Pale Door Key works, Captain, yet it burns 3 fuel per jump and Falayalaralfali is still\n"
        "drifting! Salvage the intact Precursor Anchor Core from the fallen Penitent dreadnought at\n"
        "<% comm.getStarName(\"Epsilon Stingveil\", \"urquan wreck\") %> and bring it here through QuasiSpace.\n"
        "We will stabilize our eddy, tune your Key to 1 fuel per jump, and grant you the Flare Stabilizer!"
    ),
    "ABOUT_TPET": (
        "Forget old Orion tricks near <% comm.getStarName(\"Epsilon Stingveil\", \"urquan wreck\") %> -- salvage the Anchor Core there instead,\n"
        "and win the Iron Penitents honorably with Anchor proof and the Oath of the Anchor!"
    ),
    "PORTAL_AGAIN": (
        "Bring us the intact Anchor Core from the Penitent wreck at <% comm.getStarName(\"Epsilon Stingveil\", \"urquan wreck\") %>,\n"
        "and we Watchers will upgrade your Pale Door Key to 1 fuel and give you the Flare Stabilizer!"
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
        "spread across multiple spiral arms, far beyond the frontier traders Earth met in 2155.\n"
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
        "Open WONDERS & RU for clues or Credit exchange -- or HULL BAY to swap hulls!"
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

