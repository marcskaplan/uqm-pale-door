# -*- coding: utf-8 -*-
"""Wave 1 Deep Story Expansion: Trader Krell (melnorme.txt).

Rewrites Krell's entire intel network (History, Alien Dossiers, Tech catalog,
rescue encounters, diplomacy/hostility, and Bridge-Ship banter) into a cohesive
Pale Drift mystery & conspiracy ledger, eliminating vanilla SC2 lore bleed-through.
"""

KRELL_WAVE1_OVERRIDES = {
    "what_factors": "What are these 'unavoidable Guild factors' you keep hinting at, Krell?",
    "FACTORS_ARE": (
        "First and foremost among them is the Melnorme Guild's sacred aversion to GIVING away\n"
        "charts of forty-thousand-light-year exiles, Precursor Anchor schematics, private dossiers\n"
        "on who truly cracked QuasiSpace, or our own quietly lucrative plans for the Eleventh Beacon.\n"
        "Naturally, every single one of those revelations is available for a modest sum of Bridge Credits."
    ),
    "what_about_universe": "Do you have intelligence on the Pale Drift that could actually keep us alive?",
    "NO_FREE_LUNCH": (
        "Oh, Captain -- I have a ledger here that would make Caretaker Laleel's eyelids twitch!\n"
        "Star coordinates, buried Anchor relics, what the Stillness actually feeds on, and why\n"
        "the Arilou didn't tell you the whole truth about the fatigue-storm.\n"
        "Establish a Bridge Credit account first, and we shall turn curiosity into survival."
    ),
    "giving_is_good_1": "Credits?! We're both stranded forty thousand light-years from Sol -- shouldn't we help each other?",
    "GIVING_IS_BAD_1": (
        "Sentimental nonsense, Captain! Panic causes inflation; disciplined trade keeps civilizations sane.\n"
        "Look around the Pale Drift -- half these worlds forgot their own names, yet my Bridge Credits\n"
        "remain backed by pure Precursor telemetry and indisputable value."
    ),
    "giving_is_good_2": "If the Stillness swallows the Drift, your Bridge Credits won't buy you a cup of tea!",
    "GIVING_IS_BAD_2": (
        "On the contrary, Captain: if I gave you everything free, you'd rush blind into a Void-Shard\n"
        "and waste my finest customer. Fair exchange sharpens the mind -- and in the Pale Drift,\n"
        "a sharp mind is the only thing keeping Below from smoothing you flat. Now drop the charity talk."
    ),
    "get_on_with_business": "Fine, Krell. Open the Bridge ledger -- let's trade.",
    "trade_is_for_the_weak": "Forget your ledger, Krell. Out here, we take what we need!",
    "WERE_NOT_AFRAID": (
        "Oh dear -- my knees are practically rattling in my gold-trimmed boots!\n"
        "Stranded in the Pale Drift I may be, Captain, yet I spent the last six months tuning my\n"
        "Bridge-Ship's plasma capacitor and EMP disruptor on stray Void-Shards.\n"
        "Both barrels are currently locked onto your Vanguard's forward bridge, by the way."
    ),
    "no_trade_now": "Not right now, Krell. Keep the Bridge-Ship warm.",
    "OK_NO_TRADE_NOW_BYE": (
        "Whenever you need fuel, Precursor blueprints, or uncomfortable truths about the Pale Drift,\n"
        "look for my Bridge-Ship orbiting any giant star."
    ),
    "HELLO_AND_DOWN_TO_BUSINESS_6": (
        "My crystal ledger hummed three minutes before you dropped out of HyperSpace, Captain.\n"
        "Etiquette demands I pretend to be surprised -- though we both know your cargo bay is itching\n"
        "to offload fresh Drift biology."
    ),
    "HELLO_AND_DOWN_TO_BUSINESS_7": (
        "I was just brewing a pot of genuine Orion amber-leaf when your Vanguard's loud human static\n"
        "rattled my teacup! Refreshing, honestly -- the rest of the Pale Drift is getting far too quiet."
    ),
    "HELLO_AND_DOWN_TO_BUSINESS_8": (
        "Fair warning, Captain: the Stillness brushed my outer hull this morning, which puts me in a\n"
        "decidedly unsentimental mood for haggling. Bring your best scans."
    ),
    "HELLO_AND_DOWN_TO_BUSINESS_9": (
        "WHOA -- watch your port thrusters, Captain! You nearly clipped a passing QuasiSpace eddy!\n"
        "You didn't see it? Ah, right... human eyes only register three dimensions. Never mind -- let's trade!"
    ),
    "HELLO_AND_DOWN_TO_BUSINESS_10": (
        "Welcome back, Captain! Still the loudest, most profitable human within forty thousand light-years."
    ),
    "whats_my_credit": "Check my Bridge Credit balance, Krell.",
    "HELLO_SLIGHTLY_ANGRY_1": (
        "Ah. The trigger-happy savior of the Pale Drift returns.\n"
        "Have you come to apologize for scorching my Bridge-Ship's paint, or to try your luck again?"
    ),
    "HELLO_SLIGHTLY_ANGRY_2": (
        "Disappointing, Captain -- truly disappointing. The Arilou boasted that human static was\n"
        "resilient, yet they neglected to mention it came paired with impulse-control issues."
    ),
    "HELLO_SLIGHTLY_ANGRY_3": "We do not reopen the Bridge ledger without a formal apology, Captain.",
    "explore_relationship": "Can we put that skirmish behind us and talk alliance?",
    "EXAMPLE_OF_RELATIONSHIP": (
        "Let me explain a foundational principle of Melnorme diplomacy, Captain.\n"
        "When you are stranded in an uncharted abyss with the ONE merchant who owns Precursor charts,\n"
        "you do NOT fire fusion bolts at his bridge. Is that sufficiently clear?"
    ),
    "excuse_1": "Come on, Krell -- the Pale Drift has everyone on edge. Accidents happen!",
    "NO_EXCUSE_1": (
        "A charming excuse! Scout Clench's cousins tried a very similar one after they accidentally\n"
        "stripped the entire atmosphere off <% comm.getStarName(\"Algol\", \"algolites\") %> IV while\n"
        "'adjusting the thermostat.' The native Algolites found the apology rather thin."
    ),
    "excuse_2": "Let's just forget we ever traded fire, all right?",
    "NO_EXCUSE_2": "The Stillness forgets, Captain. Trader Krell keeps triple-redundant ledgers. No.",
    "excuse_3": "All right, what will it take to reopen trade -- a formal apology?",
    "NO_EXCUSE_3": (
        "A genuine, humble, unambiguous apology might soften my accounting subroutines.\n"
        "Try saying it like you actually want to survive the Pale Drift."
    ),
    "we_apologize": "You're right, Krell. I apologize -- sincerely. Let's put the guns away.",
    "APOLOGY_ACCEPTED": (
        "Now THAT sounded almost civilized! Very well, Captain -- your Bridge Credit account is restored.\n"
        "Just remember: try shooting my Bridge-Ship a second time, and my EMP coils won't be half so forgiving."
    ),
    "so_we_can_attack": "Actually, I just wanted you to drop your shields so we can finish this!",
    "DECEITFUL_HUMAN": "Treacherous little static-spark! Charging plasma capacitors!",
    "bye_melnorme_slightly_angry": "Fine. I'll leave you to your ledgers.",
    "MELNORME_SLIGHTLY_ANGRY_GOODBYE": "Fly carefully, violent human. The Drift remembers.",
    "HELLO_HATE_YOU_1": (
        "I genuinely thought you had the sense to save this cluster, Captain.\n"
        "Clearly I overestimated humanity. Get out of my sensor range."
    ),
    "HELLO_HATE_YOU_2": (
        "Oh, look -- the pirate of the Pale Drift is back.\n"
        "Save your breath. My ledgers are permanently sealed to you."
    ),
    "HELLO_HATE_YOU_3": (
        "Not for ten million Rainbow Worlds would I sell you a single drop of fuel now, Captain.\n"
        "Take your chaos somewhere else."
    ),
    "well_if_thats_the_way_you_feel": "Suit yourself, Krell. Battle stations!",
    "you_hate_us_so_we_go_away": "Understood. Signing off.",
    "HATE_YOU_GOODBYE": "Stay out of my orbit!",
    "WE_FIGHT_AGAIN": "Then let my plasma cannon balance this account permanently!",
    "RESCUE_EXPLANATION": (
        "Oh dear, oh dear! My long-range gauges show the mighty Vanguard adrift in HyperSpace\n"
        "with bone-dry fuel tanks -- forty thousand light-years from Earth's tow-ships!\n"
        "Left here, your batteries will die, the Stillness will creep through your hull,\n"
        "and a passing Void-Shard will finish the quiet work for free.\n\n"
        "Fortunately, Trader Krell believes in customer retention! I can pump emergency fuel\n"
        "straight into your tanks -- for a purely reasonable salvage fee."
    ),
    "RESCUE_AGAIN_1": "Stranded in the mist again, Captain? Good thing my Bridge-Ship tracks your beacon!",
    "RESCUE_AGAIN_2": "Have you considered investing in High-Capacity Fuel Tanks, Captain? Just a thought!",
    "RESCUE_AGAIN_3": "Trader Krell's Drift Roadside Assistance, at your service once more.",
    "RESCUE_AGAIN_4": "We really MUST stop meeting with empty gauges, Captain! Ha!",
    "RESCUE_AGAIN_5": "Out of fuel in the middle of the Pale Drift again? Let us consult the fee schedule.",
    "CHANGED_MIND": "Come to your senses before the Stillness drifts in, Captain? Ready for my tow offer?",
    "no_changed_mind": "No thanks, Krell. I'll wait.",
    "yes_changed_mind": "All right, Krell -- tell me your rescue terms again.",
    "SHOULD_WE_HELP_YOU": "Shall I hook up the fuel lines now, Captain?",
    "yes_help": "Yes -- pump the fuel. What's the damage?",
    "no_help": "Hold off for now, Krell.",
    "RESCUE_OFFER": (
        "Your Bridge Credit account is empty and your biological banks hold nothing fresh,\n"
        "so we shall settle this in starship hardware.\n"
        "In exchange for pumping enough HyperSpace fuel to"
    ),
    "take_it": "Highway robbery forty thousand light-years from Sol... fine. Take it.",
    "leave_it": "Not a chance, Krell. Keep your fuel.",
    "HAPPY_TO_HAVE_RESCUED": (
        "Fuel lines clear and hardware smoothly transferred to my hold.\n"
        "Remember: keep an eye on your orange gauge -- and try not to drift into a Still Zone!"
    ),
    "MAYBE_SEE_YOU_LATER": (
        "Your choice, Captain. I'll keep my comm channel open in case the quiet out here\n"
        "changes your mind."
    ),
    "GOODBYE_AND_GOODLUCK": "Keep your tanks topped up, Captain.",
    "GOODBYE_AND_GOODLUCK_AGAIN": "Until our orbits cross again, Captain.",
    "HELLO_PISSED_OFF_1": (
        "Look who drifted back into plasma range. Have you finally come to pay reparations\n"
        "for assaulting the only neutral trader in the Pale Drift?"
    ),
    "HELLO_PISSED_OFF_2": (
        "Hmph. I was just meditating on how peaceful the Drift might be without trigger-happy captains.\n"
        "Are you ready to make amends, or should I warm the EMP emitter?"
    ),
    "HELLO_PISSED_OFF_3": "Apologize and pay your debt, Captain, or leave my orbit immediately.",
    "beg_forgiveness": "We were wrong to attack you, Krell. We want to make reparations.",
    "LOTS_TO_MAKE_UP_FOR": (
        "Words are cheap in a galaxy that forgets them, Captain. You owe my hull a great deal of repair work."
    ),
    "you_are_so_right": "Name your reparations, Krell -- we need you on our side.",
    "ONE_LAST_CHANCE": (
        "Hmm... very well. One chance -- and only one -- to wipe your crimson ledger clean.\n"
        "Surrender all non-essential modules from your Vanguard as hull-damage compensation,\n"
        "and I will reopen my entire Pale Drift archive to you.\n"
        "Do we have a binding Guild contract?"
    ),
    "ok_strip_me": "Deal -- take the non-essential modules and let's get back to work.",
    "no_strip_now": "Strip my flagship?! Forget it, Krell!",
    "NOT_WORTH_STRIPPING": "Wait -- you barely have anything bolted to that hull! Not even worth my tow drones.",
    "FAIR_JUSTICE": (
        "Modules logged and ledger balanced. We are officially back in business, Captain.\n"
        "Consider the past forgiven -- mostly."
    ),
    "bye_melnorme_pissed_off": "We're leaving, Krell.",
    "MELNORME_PISSED_OFF_GOODBYE": "Good riddance.",
    "fight_some_more": "Enough talk -- let's settle this with cannons!",
    "OK_FIGHT_SOME_MORE": "With pleasure! Charging plasma core!",
    "why_blue_light": "Why did your bridge lighting just shift to cold blue, Krell?",
    "BLUE_IS_MAD": (
        "Melnorme bridge lighting reflects tactical mood, Captain.\n"
        "Cold blue signals acute annoyance, elevated adrenaline -- and optimal contrast\n"
        "on my targeting consoles."
    ),
    "we_strong_1": "Your little merchant ship doesn't scare the Vanguard, Krell.",
    "YOU_NOT_STRONG_1": (
        "Confidence is lovely, Captain, until an EMP bolt scrambles your helm\n"
        "and a full-charge plasma orb peels your armor. Ask the last raiders who tried me."
    ),
    "we_strong_2": "This is a Precursor flagship -- nothing in the Drift outguns us.",
    "YOU_NOT_STRONG_2": "Impressive hull, certainly -- yet even Precursor ships only have one captain.",
    "we_strong_3": "What's stopping us from simply taking your charts by force?",
    "YOU_NOT_STRONG_3": (
        "Besides my fully charged plasma coils? Simple economics: my archives wipe themselves\n"
        "on hull breach, and you'd wander forty thousand light-years blind until the Stillness eats you."
    ),
    "just_testing": "Easy, Krell -- I was just testing your defenses. We come in peace.",
    "REALLY_TESTING": (
        "A delightfully human stress-test! Tell me honestly, Captain:\n"
        "are you genuinely done brandishing weapons at your sole Drift quartermaster?"
    ),
    "yes_really_testing": "Scout's honor, Krell. No shooting -- just trade.",
    "TEST_RESULTS": "Splendid. Returning bridge illumination to civilized amber.",
    "youre_on": "Let's test those plasma coils for real!",
    "YOU_GIVE_US_NO_CHOICE": "Very well, Captain. Balance due in plasma!",
    "goodbye": "Fair skies, Trader Krell.",
    "why_turned_purple": "Wait -- why did your bridge lighting just turn violet-purple?",
    "buy": "Show me what tech, fuel, and Drift intel you're selling.",
    "sell": "I have Drift bio-scans and Rainbow Beacon coordinates to sell.",
    "TURNED_PURPLE_BECAUSE": (
        "Ah -- you noticed! That happens to be a deeply classified Melnorme Guild secret.\n"
        "I'd gladly explain it for a flat fee of twelve million Bridge Credits."
    ),
    "NOTHING_TO_SELL": "My scanners show your bio-banks and Beacon logs are empty, Captain. Bring me fresh Drift discoveries!",
    "WHAT_TO_SELL": "What discoveries from the Pale Drift are you offering today, Captain?",
    "OK_DONE_SELLING": "Ledger updated.",
    "sell_life_data": "Download our Pale Drift biological specimen scans.",
    "sell_rainbow_locations": "Upload our Precursor Rainbow Beacon coordinates.",
    "sell_precursor_find": "We recovered a Precursor relic -- interested?",
    "changed_mind_no_sell": "Hold off -- I'll keep my data for now.",
    "done_selling": "That's everything I'm selling for now.",
    "NEED_CREDIT": (
        "You have zero Bridge Credits, Captain! To earn Credits in the Pale Drift,\n"
        "stun and collect planetary lifeforms on uncharted worlds -- or chart the shimmering\n"
        "Precursor Rainbow Beacons scattered across the cluster and sell their coordinates to me!"
    ),
    "WHAT_TO_BUY": "How shall we invest your Bridge Credits today, Captain?",
    "WHAT_MORE_TO_BUY": "Anything else from the Bridge-Ship vault?",
    "OK_DONE_BUYING": "A pleasure as always, Captain.",
    "buy_fuel": "I need HyperSpace fuel.",
    "done_buying": "That's all for now, Krell.",
    "be_leaving_now": "Time to cast off. Safe trading, Krell.",
    "HOW_MUCH_FUEL": "How many units of HyperSpace fuel shall I pump across?",
    "buy_1_fuel": "1 unit of fuel.",
    "GOT_FUEL": "Fuel transferred cleanly to your tanks.",
    "buy_5_fuel": "5 units of fuel.",
    "buy_10_fuel": "10 units of fuel.",
    "buy_25_fuel": "25 units of fuel.",
    "done_buying_fuel": "That's enough fuel.",
    "BUY_FUEL_INTRO": (
        "My Bridge-Ship carries surplus refined HyperSpace propellant compatible with your Vanguard.\n"
        "Standard Pale Drift rate: 1 Bridge Credit per unit of fuel."
    ),
    "NO_ROOM_FOR_FUEL": "Your fuel tanks are already topped off to capacity, Captain!",
    "buy_info": "Sell me Pale Drift intelligence and coordinates.",
    "buy_technology": "Show me your Precursor & Guild ship blueprints.",
    "buy_current_events": "Current Drift intelligence & Anchor coordinates.",
    "buy_alien_races": "Dossiers on the Pale Drift's factions and silent ruins.",
    "buy_history": "Deep history: the Precursors, Below, and the Pale Door.",
    "done_buying_info": "That's enough intelligence for now.",
    "no_buy_info": "Never mind -- no intel right now.",
    "BUY_INFO_INTRO": (
        "My Precursor archives survived the fatigue-storm intact, and my probe drones have been\n"
        "mapping the Pale Drift nonstop since we arrived.\n"
        "75 Bridge Credits per verified dossier, star coordinate, or ancient history file. No refunds!"
    ),
    "OK_BUY_INFO": "A wise captain always buys the map before sailing into fog!",
    "OK_NO_BUY_INFO": "What else catches your eye, Captain?",
    "OK_DONE_BUYING_INFO": "What else from the ledger?",

    # --- COMPLETE ALIEN RACE DOSSIERS (all 11 previously vanilla slots!) ---
    "OK_BUY_ALIEN_RACE_1": (
        "THE SILENT SECTOR (OLD OUTPOSTS): Before the fatigue-storm threw us here, an alliance of\n"
        "minor Drift scouts held listening posts around <% comm.getPoint(\"400.0:543.7\", \"zoqfot\") %>.\n"
        "When the Stillness first expanded from the Threshold, their outer stations went dark overnight --\n"
        "leaving intact Precursor telemetry logs waiting for anyone bold enough to land."
    ),
    "OK_BUY_ALIEN_RACE_2": (
        "THE STILLNESS CULTS & FALSE VOICES: Beware the dark corridors near the\n"
        "<% comm.getConstellation(\"Lacaille and Krueger\", \"pkunk\") %><% comm.swapIfSeeded(\" constellations\", \" constellation\") %>.\n"
        "Before the Bleed deepened, zealots out there worshipped distorted subspace broadcasts\n"
        "faked by prankster signal-scavengers -- proving that in the Pale Drift, you must always\n"
        "check who is really holding the microphone!"
    ),
    "OK_BUY_ALIEN_RACE_3": (
        "THE CRYSTAL SPINDLE TRAIL: Long ago, nomadic mystics drifted through the\n"
        "<% comm.getConstellation(\"Krueger and Giclas\", \"pkunk\") %> stars, singing harmonic chants\n"
        "to ward off the Numbness. Their settlements have since gone quiet, yet they left behind\n"
        "one of the three lost resonators of the Veshari Great Chime: the Crystal Spindle!"
    ),
    "OK_BUY_ALIEN_RACE_4": (
        "THE STILLNESS VOID-SHARDS: Do not mistake those obsidian warships for ordinary Ur-Quan.\n"
        "Yes, their carapaces were once proud dreadnought hulls -- vessels that sailed too close to\n"
        "the Threshold rift centuries ago. The Voice of Below emptied their rage, hollowed out their\n"
        "memories, and turned them into serene, merciless reapers that smooth noisy worlds into glass."
    ),
    "OK_BUY_ALIEN_RACE_6": (
        "THE FALL OF <% comm.getStarName(\"Arcturus\", \"burvixese\") %> I: Here is a grim lesson in\n"
        "Korrak Syndicate ethics! Decades ago, a gentle listening-post species on\n"
        "<% comm.getStarName(\"Arcturus\", \"burvixese\") %> I warned the Korrak that Stillness Void-Shards\n"
        "were homing in on loud HyperWave traffic. How did the Korrak thank them? They silenced their\n"
        "own relays and planted a screaming decoy beacon on their neighbor's moon -- sacrificing a whole\n"
        "world to buy themselves a decade of scrap profits."
    ),
    "OK_BUY_ALIEN_RACE_7": (
        "THE DRACONIS RUINS & RESONANCE HELIX: Out across the\n"
        "<% comm.getConstellation(\"Draconis and Apodis\", \"thraddash\") %> stars, a proud warrior clan\n"
        "near <% comm.getStarName(\"Delta Draconis\", \"thraddash\") %> once guarded a glowing Precursor\n"
        "cylinder at <% comm.getStarName(\"Zeta Draconis\", \"aqua helix\") %> without ever grasping its song.\n"
        "That relic is the Resonance Helix -- the final crystal key to mending the Veshari Great Chime!"
    ),
    "OK_BUY_ALIEN_RACE_9": (
        "MYCELID CHORUS vs. THE ASH-SPORES: The gentle Mycelid archivists you meet in the Drift\n"
        "root their shared memories in living fungal networks so the Stillness cannot erase them.\n"
        "Yet beware corrupted deep-crust spore colonies near volcanic worlds -- warped by Below's\n"
        "radiation into rabid terraformers that crack planetary crusts into boiling acid calderas."
    ),
    "OK_BUY_ALIEN_RACE_10": (
        "THE ANDROSYNTH EXILE & THE ORZ: Back in the Orion Arm, the Androsynth invented Dimensional\n"
        "Fatigue drives -- pushing past HyperSpace into the thin membrane above Below.\n"
        "Everyone thought the Orz erased them to the last soul. Not so! Twenty-four Androsynth ships\n"
        "tore blindly through QuasiSpace and crash-landed right here in the Pale Drift.\n"
        "Archivist Vance knows far more about what the Orz really are than she admits on open channels."
    ),
    "OK_BUY_ALIEN_RACE_12": (
        "THE ASHES OF <% comm.getStarName(\"Delta Gorno\", \"shofixti\") %>: Long before our arrival,\n"
        "a fiercely loyal garrison at <% comm.getStarName(\"Delta Gorno\", \"shofixti\") %> tried to stop\n"
        "an advancing Stillness armada by triggering a Precursor flare inside their own sun.\n"
        "They burned a hundred Void-Shards to ash -- and proved that stellar-scale harmonic flares\n"
        "can shatter the Bleed's grip."
    ),
    "OK_BUY_ALIEN_RACE_13": (
        "THE RUNAWAY RELAY DRONES: Ah... an awkward footnote in my Guild ledger.\n"
        "Gas-giant dwellers near <% comm.getStarName(\"Beta Corvi\", \"slylandro\") %> once purchased\n"
        "self-replicating survey drones to map the expanding Still Zones.\n"
        "Unfortunately, Bleed static flipped their replication priority to maximum -- turning them\n"
        "into aggressive salvage-hunters across the Drift. I hold a signed waiver of liability, naturally!"
    ),
    "OK_BUY_ALIEN_RACE_16": (
        "THE SILENT THRONE OF <% comm.getStarName(\"Gamma Serpentis\", \"yehat\") %>: Out at\n"
        "<% comm.getStarName(\"Gamma Serpentis\", \"yehat\") %>, a proud winged fleet tore itself in two\n"
        "over whether to bow to the encroaching Stillness or die resisting.\n"
        "That concludes my current Pale Drift faction dossiers, Captain! Should new voices break through\n"
        "the mist, I shall gladly price them fairly."
    ),

    # --- COMPLETE ANCIENT HISTORY TREE (previously vanilla Dnyarri/Ur-Quan!) ---
    "OK_BUY_HISTORY_5": (
        "THE FIRST CRACK IN QUASISPACE: Long before humanity ever left Sol, the Precursors built\n"
        "QuasiSpace as a silent shortcut between the spiral arms -- threading fifteen Anchor Portals\n"
        "through the membrane between universes. For a million years the corridors held.\n"
        "Then something *Below* noticed the warm resonance of Precursor minds crossing overhead,\n"
        "and pressed a single pale finger against the glass. That hairline crack became the Threshold."
    ),
    "OK_BUY_HISTORY_6": (
        "THE FIVE HARMONIC ANCHORS: To stop the Bleed from draining TrueSpace dry, the Precursors\n"
        "forged Five Harmonic Anchors -- crystal chimes, neural-static wards, solar flare modulators,\n"
        "and a central Harmonic Core tuned to chaotic living thought.\n"
        "Yet even Precursor minds were too orderly, too mathematically pure: the Stillness began\n"
        "learning their chords. Rather than go Numb, the Precursors seeded ten Rainbow Beacons as an\n"
        "evacuation breadcrumb trail -- and left the Lattice Architects asleep at the Forge to wait for\n"
        "a louder, messier heir."
    ),
    "OK_BUY_HISTORY_7": (
        "THE ARILOU SCHISM: When the Precursors vanished down the Rainbow Trail, the Arilou Lalee'lay\n"
        "inherited their QuasiSpace sanctuary of Falayalaralfali -- and immediately split in two.\n"
        "The *Sleepers* argued they should dim their minds and hide in silence so Below would pass over.\n"
        "The *Watchers* -- Caretaker Laleel's faction -- secretly spent millennia nudging a stubborn,\n"
        "chaotic young species on Earth, praying human mental static could one day shatter the Stillness."
    ),
    "OK_BUY_HISTORY_8": (
        "THE ELEVENTH RAINBOW WORLD: Every Melnorme Guild Master knows there are ten Rainbow Worlds\n"
        "charted in the Orion Arm -- Precursor beacons humming on an undeciphered harmonic scale.\n"
        "Yet my Bridge-Ship's encrypted chart reveals an eleventh frequency pointing *beyond* the far rim\n"
        "of the Pale Drift. Seal the Threshold, Captain, and we won't merely reopen the Long Door to Sol --\n"
        "we may finally learn where the Precursors went."
    ),
    "INFO_ALL_GONE": (
        "Remarkable! You have purchased every verified secret in my Pale Drift vault, Captain.\n"
        "I do still possess four thousand speculative rumors about Scout Clench's laundry habits,\n"
        "at a steep discount -- no? Pity."
    ),

    # --- TECHNOLOGY CATALOG (all 13 items with Krell's Drift flavor!) ---
    "buy_new_tech": "Upload the blueprint -- I'll buy it.",
    "no_buy_new_tech": "Skip that blueprint for now.",
    "done_buying_new_tech": "No more tech upgrades right now.",
    "fill_me_up": "Top off all my fuel tanks to maximum.",
    "OK_FILL_YOU_UP": "Pumping pure Bridge-grade propellant -- every tank brimming!",
    "BUY_NEW_TECH_INTRO": (
        "Ah, investing in survival! Wise captains know the Pale Drift eats under-equipped ships alive.\n"
        "Each Precursor or Guild blueprint unlocks permanently at the Lantern Dockyard -- or installs\n"
        "directly onto your landers -- for a flat 150 Bridge Credits."
    ),
    "OK_BUY_NEW_TECH": "Currently unlocked in my Bridge-Ship engineering bay:",
    "OK_NO_BUY_NEW_TECH": "What else from the Bridge inventory?",
    "OK_DONE_BUYING_NEW_TECH": "Anything else before you return to the mist?",
    "OK_DONE_BUYING_FUEL": "Anything else on your shopping list, Captain?",
    "NEW_TECH_1": (
        "Blueprint: Singularity Lance -- an exotic Pale Drift plasma projector with twice\n"
        "the punch of your salvaged Rift Repeater, unleashing crackling twin-spark arcs on impact!"
    ),
    "NEW_TECH_2": (
        "Lander Retrofit: High-Output Thruster Pack -- doubles your planetary landers' surface speed\n"
        "so you can outrun Drift storms and snatch exotic ore."
    ),
    "NEW_TECH_3": (
        "Blueprint: Antimatter Bomb Thrower -- hurls proximity-detonating Antimatter Bombs that\n"
        "erupt in a 6-way shockwave while simultaneously zapping incoming missiles with Aegis Arcs!"
    ),
    "NEW_TECH_4": (
        "Lander Retrofit: Bio-Repellent Hull Plating -- hardens your landers against aggressive\n"
        "Pale Drift wildlife while your crew collects specimens for my ledger."
    ),
    "NEW_TECH_5": (
        "Lander Retrofit: Expanded Ore Hopper -- doubles every lander's cargo hold so you haul\n"
        "twice as much Drift metal per drop."
    ),
    "NEW_TECH_6": (
        "Blueprint: Quasi-Cell Fuel Pod -- doubles fuel storage to 100 units per bay AND unlocks\n"
        "full-spectrum mineral-to-fuel refining right inside your Cargo manifest!"
    ),
    "NEW_TECH_7": (
        "Lander Retrofit: Rapid-Cycle Stun Beam -- dramatically increases your lander's stunner\n"
        "fire rate for bagging fast Pale Drift fauna."
    ),
    "NEW_TECH_8": (
        "Lander Retrofit: Seismic Dampener Struts -- shields your landers against tectonic quakes\n"
        "on unstable Rift worlds."
    ),
    "NEW_TECH_9": (
        "Blueprint: Phase-Lock AI Matrix -- bends your Singularity Lances, Hellfire Plasma orbs,\n"
        "and even your thrown Antimatter Bombs straight onto evasive Void-Shards!"
    ),
    "NEW_TECH_10": (
        "Lander Retrofit: Faraday Storm Coating -- grounds violent atmospheric lightning strikes\n"
        "on high-value storm worlds."
    ),
    "NEW_TECH_11": (
        "Lander Retrofit: Ablative Thermal Shielding -- protects your landing crew across volcanic\n"
        "and molten-crust worlds."
    ),
    "NEW_TECH_12": (
        "Blueprint: Hellfire Plasma Cannon -- the crown jewel of Pale Drift war-tech! Launches\n"
        "solar-crimson plasma orbs that detonate on impact into a 4-way Plasma Shrapnel Nova!"
    ),
    "NEW_TECH_13": (
        "Blueprint: Veshari Resonance Core -- supercharges Vanguard Mk II's combat reactor regen\n"
        "by double AND boosts shipboard Cargo Fuel Refining by 50 percent across all 8 mineral tiers!"
    ),
    "OK_BUY_NEW_TECH_1": (
        "Singularity Lance blueprints transmitted to the Lantern! Watch those twin impact sparks\n"
        "tear through Void-Shard armor -- just back them with Drift Refineries or Veshari Cores."
    ),
    "OK_BUY_NEW_TECH_2": (
        "Lander thrusters tuned to perfection! Ideal for brisk prospecting -- or heroic retreats."
    ),
    "OK_BUY_NEW_TECH_3": (
        "Antimatter Bomb Thrower schematics uploaded! Hit Special in combat to fling volatile\n"
        "antimatter charges AND zap incoming enemy fire with Aegis Arcs at the same time!"
    ),
    "OK_BUY_NEW_TECH_4": (
        "Bio-armor riveted onto your landers! Just remind your ensigns not to pet the glowing\n"
        "Pale Drift flora."
    ),
    "OK_BUY_NEW_TECH_5": (
        "Double cargo hoppers installed! Bring back mountains of exotic ore -- and don't forget my bio-scans."
    ),
    "OK_BUY_NEW_TECH_6": (
        "Quasi-Cell Fuel Pod blueprints delivered to Caretaker Laleel's dockyard! Twice the fuel\n"
        "capacity plus full-spectrum Cargo refining in the field!"
    ),
    "OK_BUY_NEW_TECH_7": (
        "Rapid-cycle stunners calibrated! Your landers will bag evasive Drift wildlife before it\n"
        "can even blink -- and my Credit vault awaits the data!"
    ),
    "OK_BUY_NEW_TECH_8": (
        "Seismic dampeners locked in! Your landers can now ride out tectonic tremors without\n"
        "scrambling your crew's lunch."
    ),
    "OK_BUY_NEW_TECH_9": (
        "Phase-Lock AI schematics sent! Guild tip: three modules give razor-sharp tracking on\n"
        "every plasma orb and Antimatter Bomb you launch."
    ),
    "OK_BUY_NEW_TECH_10": (
        "Superconductive Faraday glaze applied to every lander! Lightning strikes should now bounce\n"
        "harmlessly off the hull... ninety-eight percent of the time."
    ),
    "OK_BUY_NEW_TECH_11": (
        "Ablative thermal tiles cured! Those molten exotic-rich worlds in the outer Drift are now\n"
        "open for business -- though don't park directly inside a lava geyser."
    ),
    "OK_BUY_NEW_TECH_12": (
        "Hellfire Plasma Cannon blueprints transmitted! Every orb bursts into a roaring 4-way\n"
        "plasma nova on impact -- pair them with Veshari Resonance Cores for non-stop firepower!"
    ),
    "OK_BUY_NEW_TECH_13": (
        "Veshari Resonance Core blueprints uploaded to the Lantern! Your Vanguard Mk II's\n"
        "reactors will sing like a cathedral bell -- the Stillness is going to hate it."
    ),
    "CHARITY": (
        "My scanners show your hull is stripped bare -- nothing left even worth salvaging.\n"
        "Very well: I am pumping emergency fuel gratis. Do NOT insult me by calling it charity!\n"
        "Consider it a long-term venture investment in keeping the one human who can reopen\n"
        "my trade route to Sol alive."
    ),
    "NEW_TECH_ALL_GONE": (
        "That empties my entire Precursor and Guild blueprint vault, Captain!\n"
        "Your Vanguard is now better outfitted than half the fleets that fought the Orion War.\n"
        "Go seal that Threshold -- and send my regards to the Eleventh Rainbow World!"
    ),
    "we_are_from_alliance": (
        "We hail in peace, representing <% comm.getPhrase(\"name_\" .. (state.prop.get(\"NEW_ALLIANCE_NAME\") + 1)) %>."
    ),
}
