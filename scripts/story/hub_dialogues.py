# -*- coding: utf-8 -*-
"""Hub & core expedition dialogue overrides for Beyond the Pale Door:
- commander.txt: Caretaker Laleel's opening Lantern briefing & Drift Alliance naming
- starbase.txt:  Caretaker Laleel's Lantern Waystation Hub, mission status, encyclopedia & device analysis
- arilou.txt:    The Arilou Schism (Watchers vs. Sleepers), the Numbness confession & Pale Door Key
- melnorme.txt:  Trader Krell (stranded Melnorme Bridge-Trader), Bridge Credits & 11th Rainbow World lore
"""

COMMANDER_OVERRIDES = {
    "ARE_YOU_SUPPLY_SHIP": (
        "Easy, Captain -- hold your thrusters steady! You made it through the fatigue-storm!\n"
        "I am Caretaker Laleel, keeper of the Lantern of Falayalaralfali.\n"
        "Our QuasiSpace tether snapped mid-transit when the storm hit.\n"
        "Sensors confirm we are no longer anywhere near the Orion Arm.\n"
        "We have been flung forty thousand light-years from Sol into an uncharted star cluster."
    ),
    "STARBASE_IS": (
        "This Arilou Waystation -- The Lantern -- orbits the sapphire sanctuary world Lantern Prime.\n"
        "We pulled it through the Pale Door alongside your Precursor flagship, Trader Krell's Bridge-Ship,\n"
        "and one terrified Spathi stowaway who crash-landed out on Quiet Rim (the sixth planet).\n"
        "I have already installed a prototype Pale Door Key in your Devices bay -- activate it in HyperSpace\n"
        "for just 3 fuel to slip directly into QuasiSpace and ride our 15-portal web across the Pale Drift!\n"
        "Two Arilou Skiffs are already flying your wing."
    ),
    "HAPPENED_TO_EARTH": (
        "I must be honest with you, Captain. Our summons was no accident, and the storm was no mere fluke.\n"
        "Something ancient -- something we call the Stillness, the Voice of Below -- is bleeding into QuasiSpace.\n"
        "Watch the dark Stillness Sphere expanding on your StarMap: whole civilizations inside it go Numb,\n"
        "losing memory and will. Every Harmonic Anchor you restore physically pushes the Stillness back!\n"
        "We brought humanity here because human minds carry a fierce, noisy static Below cannot erase."
    ),
    "URQUAN_LEFT": (
        "To seal the Bleed -- and reopen the Long Door Home to Sol -- follow three clear opening leads:\n"
        "1) Fire your Pale Door Key in HyperSpace (3 fuel) to visit the Arilou Watchers at Falayalaralfali in QuasiSpace.\n"
        "2) Trade wildlife scans with Trader Krell at <% comm.getStarName(\"Alpha Centauri\", \"melnorme 1\") %> for tech and Drift charts.\n"
        "3) Seek the Mycelid Chorus at <% comm.getStarName(\"Beta Librae\", \"supox\") %> and the Veshari at <% comm.getStarName(\"Beta Aquarii\", \"utwig\") %>\n"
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
        "Ha! That right there -- that reckless human static -- is exactly why the Watchers bet everything on you!\n"
        "The Stillness has no idea what just fell through its ceiling."
    ),
    "OVERTHROW_ALIENS": (
        "Cunning and patient. Good. In a region where curiosity itself can attract the Voice of Below,\n"
        "a careful Captain uses QuasiSpace wisely and keeps both crew and mind intact."
    ),
    "KILL_MONSTERS": (
        "Spoken like the hero who broke the Sa-Matra. The Lantern's dockyards and refit bays are yours, Captain."
    ),
    "THIS_MAY_SEEM_SILLY": (
        "Before you cast off into the Pale Drift, Captain, our beacon needs a banner to broadcast\n"
        "to every survivor, trader, and splinter-fleet listening in the dark.\n"
        "What shall we name this new coalition beyond the Pale Door?"
    ),
    "name_1": "The Pale Watch!",
    "name_2": "The Lantern Accord!",
    "name_3": "The Resonance Fleet!",
    "name_4": "The Drift of <% state.sis.getCaptainName() %>!",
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
        "The Drift of <% state.sis.getCaptainName() %>! Bold, noisy, and impossible to forget. That will certainly rattle the Stillness."
    ),
    "STARBASE_WILL_BE_READY": (
        "The Lantern's shipyard, outfitters, and mineral smelters are open now -- no need to redock!\n"
        "Remember: open Devices in HyperSpace to fire your Pale Door Key into QuasiSpace anytime (3 fuel),\n"
        "or check the 15 anchored portals on your chart. Return anytime to sell ore or refit the Vanguard!"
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
    "NORMAL_HELLO_A": "Welcome back to the Lantern, Captain <% state.sis.getCaptainName() %>. Your static is still bright.",
    "NORMAL_HELLO_B": "Greetings, Captain <% state.sis.getCaptainName() %>. The Lantern's cradles are ready.",
    "NORMAL_HELLO_C": "Always a relief to see your hull clear the mist, Captain <% state.sis.getCaptainName() %>.",
    "NORMAL_HELLO_D": "Ah, Captain <% state.sis.getCaptainName() %> -- still remembering your own name? Splendid.",
    "NORMAL_HELLO_E": "Hello, Captain <% state.sis.getCaptainName() %>. The Drift grew a little quieter while you were gone.",
    "NORMAL_HELLO_F": "The Lantern of Falayalaralfali stands at your service, Captain <% state.sis.getCaptainName() %>.",
    "NORMAL_HELLO_G": "Good to see you in one piece, Captain <% state.sis.getCaptainName() %>.",
    "NORMAL_HELLO_H": "May the Resonance hold strong, Captain <% state.sis.getCaptainName() %>.",
    "RETURN_HELLO": "Yes, Captain? What does the Vanguard need?",
    "NORMAL_GOODBYE_A": "Keep your hull singing, Captain <% state.sis.getCaptainName() %>.",
    "NORMAL_GOODBYE_B": "Bring back plenty of Drift ore, Captain <% state.sis.getCaptainName() %>.",
    "NORMAL_GOODBYE_C": "Return before the mist thickens, Captain <% state.sis.getCaptainName() %>.",
    "NORMAL_GOODBYE_D": "Fair winds through the Pale Drift, Captain <% state.sis.getCaptainName() %>.",
    "NORMAL_GOODBYE_E": "Try not to stare too long into the Still Zones, Captain <% state.sis.getCaptainName() %>.",
    "NORMAL_GOODBYE_F": "The Lantern's beacon will stay lit for you, Captain <% state.sis.getCaptainName() %>.",
    "NORMAL_GOODBYE_G": "Give the Voice of Below something noisy to chew on, Captain <% state.sis.getCaptainName() %>.",
    "NORMAL_GOODBYE_H": "Watch the horizon, Captain <% state.sis.getCaptainName() %>.",
    "LIGHT_LOAD_A": "Every ton of Drift ore strengthens the Vanguard against the Bleed, Captain <% state.sis.getCaptainName() %>.",
    "LIGHT_LOAD_B": "A modest haul this run, Captain <% state.sis.getCaptainName() %>, but the smelters welcome it.",
    "LIGHT_LOAD_C0": "Another light load, Captain <% state.sis.getCaptainName() %>.",
    "LIGHT_LOAD_C1": "Still, every crystal shard keeps the Lantern's tether burning.",
    "LIGHT_LOAD_D": "Only a handful of ore, Captain <% state.sis.getCaptainName() %>? The deeper systems hold richer veins.",
    "LIGHT_LOAD_E": "Small cargo today, Captain <% state.sis.getCaptainName() %>. Try the molten and emerald worlds out past Lantern Point.",
    "LIGHT_LOAD_F": "Not much in the bays this trip, Captain <% state.sis.getCaptainName() %>. Better hunting on the next jump.",
    "LIGHT_LOAD_G": "A slim harvest, Captain <% state.sis.getCaptainName() %>, yet every unit counts.",
    "MEDIUM_LOAD_A": "Solid mining work, Captain <% state.sis.getCaptainName() %>.",
    "MEDIUM_LOAD_B": "Well done, Captain <% state.sis.getCaptainName() %> -- the Lantern fabricators are humming.",
    "MEDIUM_LOAD_C": "Much appreciated, Captain <% state.sis.getCaptainName() %>.",
    "MEDIUM_LOAD_D": "Keep that ore flowing, Captain <% state.sis.getCaptainName() %>.",
    "MEDIUM_LOAD_E": "A respectable haul, Captain <% state.sis.getCaptainName() %>. Just imagine what an extra cargo bay would bring.",
    "MEDIUM_LOAD_F": "Good work, Captain <% state.sis.getCaptainName() %> -- we will convert every gram into Anchor-grade upgrades.",
    "MEDIUM_LOAD_G": "A fair Drift harvest, Captain <% state.sis.getCaptainName() %>.",
    "HEAVY_LOAD_A": "Magnificent haul, Captain <% state.sis.getCaptainName() %>! The Lantern shines brighter already!",
    "HEAVY_LOAD_B": "Now THAT is what I call a mother lode, Captain <% state.sis.getCaptainName() %>!",
    "HEAVY_LOAD_C": "Extraordinary work, Captain <% state.sis.getCaptainName() %>!",
    "HEAVY_LOAD_D": "Whoa, <% state.sis.getCaptainName() %> -- your cargo bays are practically singing under that weight!",
    "HEAVY_LOAD_E": "Keep bringing hauls like this, <% state.sis.getCaptainName() %>, and the Vanguard will outshine any Void-Shard!",
    "HEAVY_LOAD_F": "Superb piloting and prospecting, Captain <% state.sis.getCaptainName() %>.",
    "HEAVY_LOAD_G": "Pure Resonance fuel, Captain <% state.sis.getCaptainName() %>! Let us turn this ore into starship steel.",
    "STARBASE_IS_READY": (
        "The Lantern's Precursor cradles are completely calibrated to the <% state.sis.getShipName() %>.\n"
        "You can now refit the <% state.sis.getShipName() %>, commission allied Drift escorts in the Lantern Dockyard,\n"
        "and offload minerals for Resource Units whenever you return."
    ),
    "WHAT_KIND_OF_INFO": "Certainly, Captain. What corner of the Pale Drift shall we examine?",
    "WHICH_FUNCTION": "The Lantern can refit the Vanguard, build allied escorts, replenish fuel and crew, and analyze Precursor Anchors.",
    "WHICH_HISTORY": "What part of the Drift's history -- or our exile from Sol -- do you want to review?",
    "WHICH_MISSION": "What aspect of sealing the Bleed and reopening the Long Door Home shall we discuss?",
    "OK_NO_NEED_INFO": "Understood, Captain. Anything else before you undock?",
    "ABOUT_FUEL": (
        "The Lantern's siphon taps Lantern Prime's corona directly, providing pure HyperSpace fuel.\n"
        "Always check your orange fuel gauge before crossing wide gaps in the Pale Drift.\n"
        "If you ever run dry deep in the cluster, Trader Krell's Melnorme Bridge-Ship can sell emergency fuel."
    ),
    "ABOUT_MODULES": (
        "Your Precursor flagship is modular by design. At the Lantern we can fit fusion thrusters,\n"
        "turning jets, cargo bays, crew pods, fuel tanks, dynamos, point-defense lasers, and heavy cannons.\n"
        "Upgrading your thrusters and dynamos early will save your skin against Stillness patrols."
    ),
    "ABOUT_CREW": (
        "Several hundred volunteer Earth officers, Arilou technicians, and rescued Drift spacers\n"
        "are stationed aboard the Lantern, ready to crew the <% state.sis.getShipName() %> and your escort wing.\n"
        "Remember: each crew member you bring home alive adds human static against the Numbness."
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
        "2) Meet the Mycelids at <% comm.getStarName(\"Beta Librae\", \"supox\") %> & Veshari at <% comm.getStarName(\"Beta Aquarii\", \"utwig\") %>.\n"
        "3) Aid Archivist Vance's Androsynth Echoes at <% comm.getStarName(\"Betelgeuse\", \"syreen\") %> and visit Trader Krell at <% comm.getStarName(\"Alpha Centauri\", \"melnorme 1\") %>!"
    ),
    "STRONG_LIKE_SO": (
        "Mine exotic worlds for RU, trade bio-scans to Trader Krell at <% comm.getStarName(\"Alpha Centauri\", \"melnorme 1\") %> for Precursor hull tech,\n"
        "and unlock allied shipyards by helping the factions of the Pale Drift."
    ),
    "ABOUT_OTHER": (
        "Several outer constellations near <% comm.getConstellation(\"Giclas\", \"pkunk\") %>, "
        "<% comm.swapIfSeeded(\"directly coreward \", \"near the \") %>"
        "<% comm.getConstellation(\"from\", \"zoqfot\") %>"
        "<% comm.swapIfSeeded(\" Procyon\", \" constellation\") %>, and "
        "<% comm.getConstellation(\"Draconis\", \"thraddash\") %> went completely quiet before we arrived.\n"
        "Their worlds now hold only silent Precursor ruins -- including the Crystal Spindle at <% comm.getStarName(\"Gamma Krueger\", \"pkunk\") %>\n"
        "and the Resonance Helix at <% comm.getStarName(\"Zeta Draconis\", \"aqua helix\") %>!"
    ),
    "ABOUT_SHOFIXTI": (
        "The old outpost near <% comm.getStarName(\"Delta Gorno\", \"shofixti\") %> fell silent to the Bleed long ago.\n"
        "Focus on our living allies across the Pale Drift instead, Captain."
    ),
    "ABOUT_YEHAT": (
        "Those ancient star-lanes fell silent before the fatigue-storm. Only empty ruins remain out there now."
    ),
    "ABOUT_ARILOU": (
        "My own people, Captain -- and I will not lie to you about us.\n"
        "Fire your Pale Door Key in HyperSpace to visit Falayalaralfali inside QuasiSpace.\n"
        "Bring them the Anchor Core from <% comm.getStarName(\"Alpha Pavonis\", \"urquan wreck\") %> to cut your Key cost to 1 fuel\n"
        "and claim the Precursor Flare Stabilizer!"
    ),
    "ABOUT_CHENJESU": (
        "In the Pale Drift, the ancient crystalline Lattice Architects sleep in stasis at <% comm.getStarName(\"Procyon\", \"chmmr\") %>.\n"
        "Activate the Arilou's Flare Stabilizer in orbit there to awaken them and fuse the Harmonic Core!"
    ),
    "ABOUT_MMRNMHRM": (
        "The Lattice Architects at <% comm.getStarName(\"Procyon\", \"chmmr\") %> build heavy Conduit sentinels\n"
        "whose Precursor crystal-matrix shares deep roots with your own Vanguard."
    ),
    "ABOUT_SYREEN": (
        "Archivist Vance and the Androsynth Echoes hide in lead-lined bunkers at <% comm.getStarName(\"Betelgeuse\", \"syreen\") %>!\n"
        "They escaped the Orz purge through QuasiSpace and hold the Echo Shuttle needed to unlock the Stabilizer Vault\n"
        "at <% comm.getStarName(\"Epsilon Camelopardalis\", \"ship vault\") %>!"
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
        "Scout Clench's stowaway pod crashed out on Quiet Rim (Planet 6 in this very Lantern system)!\n"
        "Pick him up safely whenever you're ready for a nervous extra escort."
    ),
    "ABOUT_UMGAH": (
        "That distant sector went silent under the Stillness long ago -- only quiet glass ruins remain there."
    ),
    "ABOUT_ANDROSYNTH": (
        "Back in Orion, the Androsynth vanished overnight when their dimensional drives drew the Orz.\n"
        "Check the ruins near <% comm.getStarName(\"Eta Vulpeculae\", \"androsynth\") %> -- or fly straight to\n"
        "Archivist Vance's surviving Echo Vault at <% comm.getStarName(\"Betelgeuse\", \"syreen\") %>!"
    ),
    "ABOUT_VUX": (
        "Only silent, Numb ruins remain in those outer lanes. Focus on the living Drift factions instead."
    ),
    "ABOUT_ILWRATH": (
        "The raiders who once prowled near the Lattice Forge are long gone -- the Forge at <% comm.getStarName(\"Procyon\", \"chmmr\") %> is clear."
    ),
    "ABOUT_PRECURSORS": (
        "Two hundred thousand years ago, the Precursors built ten Rainbow Beacons and Five Harmonic Anchors\n"
        "to hold back the Stillness. Trader Krell at <% comm.getStarName(\"Alpha Centauri\", \"melnorme 1\") %>\n"
        "pays handsomely for Rainbow World coordinates and sells exact Drift intelligence!"
    ),
    "ABOUT_OLD_RACES": (
        "Before the Drift fell quiet, an elder race near <% comm.getConstellation(\"Vulpeculae\", \"taalo protector\") %>\n"
        "forged the Stillness Ward -- visit the Orz at <% comm.getStarName(\"Gamma Vulpeculae\", \"orz\") %> or check\n"
        "<% comm.getStarName(\"Delta Vulpeculae\", \"taalo protector\") %> to recover it!"
    ),
    "ABOUT_ALIENS_ON_EARTH": (
        "For ten thousand years, the Arilou slipped into human skies in silver skiffs -- nudging your curiosity,\n"
        "preserving that wild creative static in your minds. We always feared the day Below would wake.\n"
        "Now that day has come."
    ),
    "URQUAN_STARTED_WAR": (
        "The Bleed began long before our fatigue-storm. Centuries ago, a fissure opened near\n"
        "<% comm.getConstellation(\"Orionis\", \"talking pet\") %>, leaking a cold silence across the outer Drift.\n"
        "One by one, starfaring cultures forgot why they built starships."
    ),
    "WAR_WAS_LIKE_SO": (
        "The Iron Penitents fought a desperate holding action across <% comm.getConstellation(\"Luyten\", \"vux\") %>\n"
        "and <% comm.getConstellation(\"Brahe\", \"mycon\") %>, trying to wall off the expanding Still Zones.\n"
        "Without the Five Harmonic Anchors, even their Anchorite dreadnoughts could only slow the tide."
    ),
    "LOST_WAR_BECAUSE": (
        "When the Veshari's Great Chime cracked and the signals from <% comm.getStarName(\"Vela\", \"start colony\") %>\n"
        "and <% comm.getStarName(\"Procyon\", \"chmmr\") %> went dark, Falayalaralfali itself began slipping out of QuasiSpace.\n"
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
        "Priority distress signal! An allied outpost at <% comm.getStarName(\"Alpha Tucanae\", \"zoqfot\") %>\n"
        "reports encroaching Stillness raiders and requests immediate Vanguard assistance!"
    ),
    "STARBASE_BULLETIN_8": (
        "Trader Krell's Melnorme Bridge-Ship has broadcast a commercial beacon from\n"
        "<% comm.getStarName(\"Alpha Centauri\", \"melnorme 1\") %>. He says he survived the fatigue-storm\n"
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
        "We are receiving a broad-beam harmonic transmission from the direction of <% comm.getStarName(\"Rigel\", \"zoq scout\") %>.\n"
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
        "Somber news, Captain. Stillness patrols have overrun the border near <% comm.getConstellation(\"Tucanae\", \"zoqfot\") %>.\n"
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
        "components -- or consult the Lattice Architects near <% comm.getStarName(\"Procyon\", \"chmmr\") %>."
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
    "spathi": "Scout Clench & the Spathi Stowaways.",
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
    "miffed_by_hello": "You dragged my flagship 40,000 light-years from Earth without asking! Explain yourselves!",
    "MIFFED_RESPONSE": (
        "Anger! Sharp, bright, glorious anger! Oh, how we missed talking to humans!\n"
        "Forgive my delight, Captain. When half your own people are slipping into the Numbness,\n"
        "righteous fury feels like warm sunlight.\n"
        "Yes, we pulled you through the fatigue-storm. If Falayalaralfali falls to the Stillness,\n"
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
        "Seek the Mycelid Chorus at <% comm.getStarName(\"Beta Librae\", \"supox\") %> for the Cracked Chime\n"
        "and mend it for the Veshari bell-makers at <% comm.getStarName(\"Beta Aquarii\", \"utwig\") %>."
    ),
    "ARILOU_HINTS_3": (
        "Do not confuse the Iron Penitents with the old Ur-Quan masters of Orion.\n"
        "Show them Anchor proof (Stillness Ward, Vault Seal, or Harmonic Core) and swear the Oath of the Anchor!"
    ),
    "ARILOU_HINTS_4": (
        "Seek Archivist Vance's Androsynth Echoes at <% comm.getStarName(\"Betelgeuse\", \"syreen\") %>,\n"
        "and check the Smiling Reef at <% comm.getStarName(\"Gamma Vulpeculae\", \"orz\") %> for news of the Stillness Ward."
    ),
    "GOT_PART_YET_1": (
        "Have you recovered the Anchor Core from the fallen Penitent dreadnought at <% comm.getStarName(\"Alpha Pavonis\", \"urquan wreck\") %>?\n"
        "Bring it through QuasiSpace to Falayalaralfali and we will tune your Key and grant the Flare Stabilizer!"
    ),
    "GOT_PART_YET_2": (
        "Our Watchers have the QuasiSpace looms ready, Captain. Do you have the Anchor Core from <% comm.getStarName(\"Alpha Pavonis\", \"urquan wreck\") %>?"
    ),
    "ABOUT_WAR": (
        "While you fought for Sol, the first Still Zones were already dimming stars near "
        "<% comm.getStarName(\"Delta Gorno\", \"shofixti\") %>. When the fatigue-storm struck,\n"
        "we seized the only moment we had to pull your Precursor flagship through the Door."
    ),
    "ABOUT_URQUAN": (
        "The Iron Penitents guard the old vaults near <% comm.getStarName(\"Betelgeuse\", \"syreen\") %> "
        "and patrol the edge of the Threshold. Their fallen dreadnought at <% comm.getStarName(\"Alpha Pavonis\", \"urquan wreck\") %> holds an intact Anchor Core."
    ),
    "UMGAH_UNDER_COMPULSION": (
        "Our scouts detected an eerie Stillness echo pulsing near <% comm.getStarName(\"Beta Orionis\", \"talking pet\") %>,\n"
        "though only silent glass ruins remain there now."
    ),
    "GO_FIND_OUT": (
        "Do not waste fuel on dead ruins near <% comm.getStarName(\"Beta Orionis\", \"talking pet\") %>, Captain!\n"
        "Focus on the Five Harmonic Anchors -- every Anchor restored physically shrinks the Bleed!"
    ),
    "ABOUT_PORTAL": (
        "Your prototype Pale Door Key works, Captain, yet it burns 3 fuel per jump and Falayalaralfali is still\n"
        "drifting! Salvage the intact Precursor Anchor Core from the fallen Penitent dreadnought at\n"
        "<% comm.getStarName(\"Alpha Pavonis\", \"urquan wreck\") %> and bring it here through QuasiSpace.\n"
        "We will stabilize our eddy, tune your Key to 1 fuel per jump, and grant you the Flare Stabilizer!"
    ),
    "ABOUT_TPET": (
        "Forget old Orion tricks near <% comm.getStarName(\"Alpha Pavonis\", \"urquan wreck\") %> -- salvage the Anchor Core there instead,\n"
        "and win the Iron Penitents honorably with Anchor proof and the Oath of the Anchor!"
    ),
    "PORTAL_AGAIN": (
        "Bring us the intact Anchor Core from the Penitent wreck at <% comm.getStarName(\"Alpha Pavonis\", \"urquan wreck\") %>,\n"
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
        "Precursor Flare Stabilizer in your Devices bay! Fly to the Lattice Forge at <% comm.getStarName(\"Procyon\", \"chmmr\") %>\n"
        "and activate the Flare Stabilizer in orbit to awaken the Lattice Architects!"
    ),
    "APOLOGIZE_AT_HOMEWORLD": (
        "Even when you strike in confusion, we remember why we brought you here.\n"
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
        "Ah! Another survivor of that appalling QuasiSpace fatigue-storm!\n"
        "I am Trader Krell, Bridge-Trader of the Melnorme Guild -- currently forty thousand light-years\n"
        "off my scheduled trade route, yet remarkably well-stocked!\n"
        "Let us not waste precious fuel on shock: shall we talk Bridge Credits?"
    ),
    "HELLO_NOW_DOWN_TO_BUSINESS_2": (
        "Greetings, Captain of the Vanguard! Trader Krell at your service.\n"
        "Stranded in the Pale Drift we may be, yet information remains the finest currency in any galaxy.\n"
        "Care to inspect my Bridge-Ship inventory?"
    ),
    "HELLO_NOW_DOWN_TO_BUSINESS_3": (
        "Well met beyond the Pale Door! Trader Krell here -- sole Melnorme franchise in the Pale Drift.\n"
        "Bring me biological scans or Precursor Beacon World coordinates, and I will sell you\n"
        "the exact coordinates of every Harmonic Anchor in the cluster!"
    ),
    "KNOW_OF_YOU": (
        "Of course I know your flagship! My Bridge-Ship was riding the same Arilou corridor when the\n"
        "fatigue-storm tore the veil open. Watching your Precursor hull surf a QuasiSpace collapse\n"
        "was terrifying -- and extraordinarily profitable to log!"
    ),
    "how_know": "Wait -- you got pulled through the Pale Door with us, Trader Krell?",
    "KNOW_BECAUSE": (
        "Pulled, tossed, and spun like a coin! One second I was trading near Sol; the next,\n"
        "my star-charts were blank and my sensors were screaming about expanding Still Zones.\n"
        "Thankfully, my Precursor archives stayed intact -- and they recognize this cluster!"
    ),
    "what_about_yourselves": "What does the Melnorme Guild know about the Pale Drift?",
    "NO_TALK_ABOUT_OURSELVES": (
        "Trade secrets are never free, Captain -- even in exile!\n"
        "Still, I will tell you one thing gratis: the Melnorme have whispered for centuries about a\n"
        "lost Precursor evacuation trail leading past ten Rainbow Worlds to an Eleventh Beacon.\n"
        "We just landed right in its backyard."
    ),
    "HELLO_AND_DOWN_TO_BUSINESS_1": "Welcome back to Krell's Bridge-Ship! Ready to trade Drift data for Precursor tech?",
    "HELLO_AND_DOWN_TO_BUSINESS_2": "Ah, my favorite noisy customer! The Stillness hasn't dulled your appetite for bargains, I hope?",
    "HELLO_AND_DOWN_TO_BUSINESS_3": "Greetings, Captain! Fresh Pale Drift charts and rare Anchor telemetry await.",
    "HELLO_AND_DOWN_TO_BUSINESS_4": "Trader Krell at your service! Still collecting biological scans and Rainbow Beacon coordinates?",
    "HELLO_AND_DOWN_TO_BUSINESS_5": "Well met in the mist, Captain! Let us balance our Bridge Credit ledgers.",
    "TRADING_INFO": (
        "I buy Pale Drift lifeform scans and Precursor Beacon (Rainbow World) coordinates for Bridge Credits.\n"
        "Spend your Credits on emergency fuel, Precursor flagship upgrades, or exact star coordinates\n"
        "for all Five Harmonic Anchors, the Lattice Architects, and the Threshold!"
    ),
    "BUY_OR_SELL": "Shall we buy upgrades and Drift intelligence, or sell your latest discoveries?",
    "FRIENDLY_GOODBYE": "Safe jumps through the Pale Drift, Captain -- and keep an eye out for that Eleventh Rainbow World!",
    "name_1": "The Pale Watch",
    "name_2": "The Lantern Accord",
    "name_3": "The Resonance Fleet",
    "name_4": "The Drift of <% state.sis.getCaptainName() %>",
    "OK_BUY_EVENT_1": (
        "ANCHOR INTEL -- GREAT CHIME CRYSTALS: While <% comm.getStarName(\"Delta Gorno\", \"shofixti\") %> and "
        "<% comm.getStarName(\"Alpha Cerenkov\", \"maidens\") %> went silent under the Stillness,\n"
        "two missing Great Chime crystals lie unguarded in silent ruins at <% comm.getStarName(\"Gamma Krueger\", \"pkunk\") %> (Crystal Spindle)\n"
        "and <% comm.getStarName(\"Zeta Draconis\", \"aqua helix\") %> (Resonance Helix) -- both near QuasiSpace portals!"
    ),
    "OK_BUY_EVENT_2": (
        "ANCHOR INTEL -- THE THRESHOLD: The epicentre of the Bleed -- THE THRESHOLD --\n"
        "is anchored at <% comm.getStarName(\"Delta Crateris\", \"samatra\") %> inside the <% comm.getConstellation(\"Crateris\", \"samatra\") %> constellation.\n"
        "Do not assault it without the amplified Harmonic Core and the Iron Penitents' Oath!"
    ),
    "OK_BUY_EVENT_3": (
        "ANCHOR INTEL -- STILLNESS WARD & OATH: Forget the dead ruins at <% comm.getConstellation(\"Orionis\", \"talking pet\") %>.\n"
        "Recover the Stillness Ward at <% comm.getStarName(\"Delta Vulpeculae\", \"taalo protector\") %> (near the Smiling Reef)\n"
        "and present Anchor proof to any Iron Penitent patrol to swear the Oath of the Anchor!"
    ),
    "OK_BUY_EVENT_4": (
        "ANCHOR INTEL -- QUASISPACE HIGHWAY: You already carry the prototype Pale Door Key (3 fuel/jump)!\n"
        "Jump straight into QuasiSpace to visit Falayalaralfali -- or use the natural Pale Door "
        "<% comm.swapIfSeeded(\"between the \", \"near the \") %>"
        "<% comm.getConstellation(\"Chandrasekhar and Columbae\", \"arilou\") %>"
        "<% comm.swapIfSeeded(\" constellations\", \" constellation\") %> (open 8 days monthly starting the 14th)!"
    ),
    "OK_BUY_EVENT_5": (
        "ANCHOR INTEL -- ANCHOR CORE & FLARE STABILIZER: A fallen Penitent dreadnought at "
        "<% comm.getStarName(\"Alpha Pavonis\", \"urquan wreck\") %> holds an intact Anchor Core.\n"
        "Deliver it through QuasiSpace to Falayalaralfali to cut Pale Door Key jumps to 1 fuel AND gain the Flare Stabilizer!"
    ),
    "OK_BUY_EVENT_6": (
        "ANCHOR INTEL -- LATTICE ARCHITECTS: While <% comm.getStarName(\"Beta Corvi\", \"slylandro\") %> fell silent,\n"
        "the Precursor Lattice Architects wait in stasis at <% comm.getStarName(\"Procyon\", \"chmmr\") %>.\n"
        "Activate the Arilou's Flare Stabilizer in orbit there to wake them and fuse the Harmonic Core!"
    ),
    "OK_BUY_EVENT_7": (
        "ANCHOR INTEL -- GREAT CHIME & HARMONIC CORE: Get the Cracked Chime from the Mycelids at <% comm.getStarName(\"Beta Librae\", \"supox\") %>,\n"
        "buy the Chime Sphere on Korrak Prime in <% comm.swapIfSeeded(\"Algol, Almagest, and the \", \"the \") %>"
        "<% comm.getConstellation(\"Persei\", \"druuge\") %> (<% comm.getStarName(\"Zeta Persei\", \"druuge\") %>, 2,500 RU), collect Spindle & Helix,\n"
        "then bring the restored Chime to <% comm.getConstellation(\"Aquarii\", \"utwig\") %> to unlock the Harmonic Core at <% comm.getStarName(\"Zeta Hyades\", \"bomb\") %>!"
    ),
    "OK_BUY_EVENT_8": (
        "ANCHOR INTEL -- ANDROSYNTH ECHOES & VAULT: Visit Archivist Vance at <% comm.getStarName(\"Betelgeuse\", \"syreen\") %>,\n"
        "verify the Iron Penitent Stabilizer Vault at <% comm.getStarName(\"Epsilon Camelopardalis\", \"ship vault\") %>,\n"
        "and return with her Echo Shuttle to unseal it -- while the Veshari at <% comm.getConstellation(\"Aquarii\", \"utwig\") %> rally your fleet!"
    ),
    "OK_BUY_ALIEN_RACE_5": (
        "KORRAK SYNDICATE: Loud scrap-lords at <% comm.getStarName(\"Zeta Persei\", \"druuge\") %>.\n"
        "They hold the Veshari Chime Sphere and will sell it cleanly for 2,500 RU -- zero crew lost!"
    ),
    "OK_BUY_ALIEN_RACE_8": (
        "LATTICE ARCHITECTS: Dormant crystalline Precursor caretakers at <% comm.getStarName(\"Procyon\", \"chmmr\") %>.\n"
        "Awaken them with the Arilou's Flare Stabilizer so they can fuse the Harmonic Core into your Vanguard!"
    ),
    "OK_BUY_ALIEN_RACE_11": (
        "ARILOU WATCHERS: Their TrueSpace sanctuary Falayalaralfali lies inside QuasiSpace (natural door near "
        "<% comm.getConstellation(\"Columbae\", \"arilou\") %>).\n"
        "Bring them the Anchor Core from <% comm.getStarName(\"Alpha Pavonis\", \"urquan wreck\") %> for 1-fuel jumps and the Flare Stabilizer!"
    ),
    "OK_BUY_ALIEN_RACE_14": (
        "SPATHI REFUGE: An older Spathi Retreat Flotilla holed up on a moon near "
        "<% comm.getStarName(\"Epsilon Gruis\", \"spathi\") %>, broadcasting fake max-power warning buoys -- "
        "and brand-new 2159 stowaway Scout Clench crashed on Quiet Rim!"
    ),
    "OK_BUY_ALIEN_RACE_15": (
        "ANDROSYNTH ECHOES: Survivors led by Archivist Vance at <% comm.getStarName(\"Betelgeuse\", \"syreen\") %>.\n"
        "They hold the Echo Shuttle to unseal the Stabilizer Vault at <% comm.getStarName(\"Epsilon Camelopardalis\", \"ship vault\") %>!"
    ),
    "OK_BUY_HISTORY_1": (
        "PRECURSOR EVACUATION TRAIL: Two hundred thousand years ago, the Precursors did not vanish by whim.\n"
        "They detected the first hairline fracture into Below and seeded ten Rainbow Beacons across our arm --\n"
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
        "THE STILLNESS WARD: An extinct Drift civilization at <% comm.getStarName(\"Delta Vulpeculae\", \"taalo protector\") %>\n"
        "crafted a neural-static torus that renders starship crews immune to Below's mental hush --\n"
        "and proves your Oath to the Iron Penitents and Lattice Architects!"
    ),
    "OK_BUY_HISTORY_9": (
        "THE THRESHOLD: Inside <% comm.getConstellation(\"Crateris\", \"samatra\") %> (<% comm.getStarName(\"Delta Crateris\", \"samatra\") %>)\n"
        "lies the corrupted containment spire. Unite the Five Anchors and fuse the Harmonic Core to seal Below forever!"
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

