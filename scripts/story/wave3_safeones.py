# -*- coding: utf-8 -*-
"""Story Wave 3 (Part 4): 100% bespoke completion for Clench's Spathi Refuge
(safeones, 136 remaining tags) — the hilariously paranoid, triple-bolted Spathi
stowaway bunker hiding in the Pale Drift from the 'Quiet Ones' (Stillness),
including the crucial Mirror Archive key-question hint (GENERAL_INFO_3).
"""

SAFEONES_WAVE3 = {
    "killed_fwiffo": "I'm sorry to tell you this -- Scout Clench didn't make it.",
    "POOR_FWIFFO": "Somehow, Captain, given the Drift's mortality rate for scouts, we are tragically unsurprised.",
    "fwiffo_fine": "Scout Clench? Oh, he's totally fine! Doing great! Couldn't be better!",
    "NOT_LIKELY": (
        "Splendid! Then you won't mind nudging Clench in front of your comm lens for a quick tentacle-wave,\n"
        "will you, Captain?\n"
        "Yes... that's what we thought."
    ),
    "we_attack_again": "Enough hiding behind blast doors -- prepare to fight!",
    "WE_FIGHT_AGAIN": (
        "Again?! This is why we triple-bolted the Refuge! Your loud human belligerence\n"
        "is older than our emergency pantry rations!"
    ),
    "bye_no_ally_offer": "We'll leave you to your bunker for now -- back soon.",
    "GOODBYE_NO_ALLY_OFFER": "Please, take a decade or two! No rush on our account!",
    "bye_angry_spathi": "Clearly you're stressed. We'll back off and give your bunker some air.",
    "GOODBYE_ANGRY_SPATHI": "Amazing how fast our blood pressure drops the instant your thrusters point away!",
    "why_dont_you_do_it": "Why don't you Spathi clear the surface predators yourselves?",
    "WE_WONT_BECAUSE": (
        "Two deeply scientific reasons, Captain!\n"
        "First, we harbor a completely rational terror that the Drift Stalkers will chew us into calamari.\n"
        "Second, on the two occasions brave committee volunteers landed to test that hypothesis,\n"
        "they were immediately chewed into calamari!"
    ),
    "MEAN_GUYS_RETURN": (
        "Sound the Panic Chime!! It's that terrifying Precursor flagship again!\n"
        "Quick, hide the encrustlings behind the lead-lined pickle barrels!"
    ),
    "we_apologize": "Look, we got off on the wrong foot. Let's call a truce and survive the Drift together.",
    "DONT_BELIEVE": (
        "Call me an overly cautious molluscan bureaucrat, Captain, but 'let's be friends'\n"
        "sounds suspiciously like what a Void-Shard says right before turning off the gravity!"
    ),
    "HELLO_AGAIN": (
        "Back ALREADY, Captain?! Our Refuge Risk-Forecasting Committee promised us you wouldn't return\n"
        "for at least thirty quiet cycles! Now half the committee has to forfeit their bunker biscuits.\n"
        "Tell you what: slip quietly back into HyperSpace and we'll pretend this scary visit never happened!"
    ),
    "HATE_YOU_FOREVER": (
        "The Spathi Drift Refuge Council has unanimously passed Emergency Decree 994:\n"
        "your continued proximity is hereby classified as an Existential Hazard! Defense Eluders, scramble!"
    ),
    "WHAT_IS_PASSWORD": "Halt, unidentified Drift vessel! Transmit the Secret Refuge Cypher at once!",
    "WHAT_IS_PASSWORD_AGAIN": "Final warning before we slam the tungsten shutters! What is the Secret Cypher?",
    "we_are_vindicator": "Easy, Spathi! This is <% state.sis.getCaptainName() %>, Captain of the <% state.sis.getShipName() %>. Stand down!",
    "gort_merenga": "Uh... Pale-Door-Open-Sesame?",
    "guph_florp": "Er... Florp-Blurt-Lantern-Tuppa?",
    "pleeese": "How about 'Pleeeeeze don't shoot, we brought snacks'?",
    "wagngl_fthagn": "Wagh-nagl Fthagn?",
    "screw_password": "Forget the secret clubhouse password -- open the channel and talk!",
    "good_password": "Huffi-Muffi-Guffi.",
    "WRONG_PASSWORD": (
        "INCORRECT CYPHER!! Red alert!! Clearly you are a Stillness mimic, a Korrak debt collector,\n"
        "or worse -- a bold adventurer looking for volunteers! Self-defense protocol engaged!"
    ),
    "NO_PASSWORD": (
        "Aha! Trying to charm your way past our triple-locked hatch without the Cypher!\n"
        "Nothing says 'horrible trap' like friendliness in the Pale Drift! Eluders, panic-fire!!"
    ),
    "what_do_i_get": "Before I give you the Cypher, what do I get out of it?",
    "YOU_GET_TO_LIVE": "You get the priceless privilege of not being pelted with panicked BUTT-missiles!",
    "YES_GOOD_PASSWORD": (
        "Gasp! The sacred Spathi Retreat Cypher! We are the Safe Ones -- the Spathi Refuge Council,\n"
        "survivors of the Ultimate Retreat Flotilla that tumbled into this Drift years ago!\n"
        "You won't be fired upon immediately, Captain... YET how did a human pry our old Homeworld Cypher\n"
        "out of a sworn Spathi scout?!"
    ),
    "spathi_on_pluto": "We rescued Scout Clench stranded out on Quiet Rim -- he practically begged to share it!",
    "WHERE_SPATHI": (
        "Wait -- a brand-new Spathi stowaway just arrived from 2159 Sol?! Poor Clench!!\n"
        "Judging by that heroic gleam in your eye, you probably dragged him straight into a Void-Shard nebula!"
    ),
    "hostage": "Scout Clench is safe and sound in our escort bay -- he sends his regards!",
    "GUN_TO_HEAD": (
        "Pffft! Clench would recite the Refuge's Wi-Fi password and his grandmother's kelp recipe\n"
        "if you merely waved a slightly firm cucumber in his direction!"
    ),
    "we_come_in_peace": "Relax, Council -- we're building a peaceful coalition to stop the Stillness.",
    "OF_COURSE": "Naturally. Everyone in the Pale Drift comes 'in peace' right before asking us to fly near Void-Shards.",
    "KILLED_SPATHI": (
        "You ARRIVED talking peace, Captain, yet our telemetry clearly logged your cannons singing\n"
        "against one of our nervous scout Eluders earlier!"
    ),
    "misunderstanding": "Look, that skirmish was a genuine misunderstanding -- itchy trigger fingers in the static.",
    "JUST_MISUNDERSTANDING": (
        "Oh, we completely understand 'misunderstandings', Captain.\n"
        "Let's both pray our orbital defense batteries don't suffer a tragic misunderstanding while you're in range!"
    ),
    "give_us_resources": "Any chance the Refuge could spare some mineral resources for the coalition?",
    "NO_RESOURCES": "No. We are hoarding every pebble for thicker bunker walls.",
    "resources_please": "Now that we're allies, could you spare some minerals for the Vanguard?",
    "SORRY_NO_RESOURCES": "Still no! Courage is yours, Captain; our minerals stay bolted to the floor!",
    "bye_ally": "Stay safe in the Refuge, Council. We'll handle the front lines.",
    "GOODBYE_ALLY": "Safe skies, brave human! Wave from very, VERY far away from our moon!",
    "what_about_hierarchy": "What have your scouts heard about the Iron Penitents and the Stillness?",
    "what_about_history": "How did a whole colony of Spathi end up with a giant territory circle inside the Pale Drift?",
    "what_about_alliance": "What do you know about the other friendly Drift civilizations?",
    "what_about_other": "Heard any strange rumors from the outer stars?",
    "what_about_precursors": "Did your Refuge find any Precursor ruins or Anchors?",
    "enough_info": "That's plenty of Refuge gossip for now.",
    "OK_ENOUGH_INFO": "Wonderful! Talking about scary space monsters gives me heartburn anyway.",
    "ABOUT_HISTORY": (
        "Years before your Vanguard arrived, our Ultimate Retreat Flotilla panicked during the Ur-Quan War,\n"
        "blundered straight into an Arilou QuasiSpace eddy, and tumbled out here in the Pale Drift!\n"
        "When we landed on this lush world below, ten thousand Drift Stalkers immediately decided Spathi taste\n"
        "like buttered pastries -- so we broke every altitude record evacuating onto this barren moon!\n"
        "And that HUGE 'Spathi Refuge' territory circle on your StarMap? Pure theatrical bluffing, Captain!\n"
        "We cranked our orbital warning buoys to 400 percent power so everybody assumes we're a terrifying empire\n"
        "and leaves our bunker strictly alone!"
    ),
    "little_mistake": "Uh... sorry about that little oversight -- we thought we cleared all the surface beasts.",
    "BIG_MISTAKE": (
        "A LITTLE oversight is forgetting to latch the pantry door!\n"
        "Telling terrified Spathi pioneers the planet is safe when hungry Drift Stalkers are still waiting with bibs on\n"
        "is a COLOSSAL, CATASTROPHIC, UNFORGIVABLE oversight!"
    ),
    "bye_before_party": "Alright, we'll go clear out those surface predators and come back.",
    "QUEST_AGAIN": (
        "Ah... the fearless human returns! Listen, if the Iron Penitents or the Stillness spot us chatting,\n"
        "we'll have to weld two more roofs onto this moon -- so unless you're ready to take our surface-clearing test, shoo!"
    ),
    "GOODBYE_BEFORE_PARTY": "Do try not to get eaten down there -- it would ruin our afternoon!",
    "GOOD_START": "Our orbital scopes saw you zapping a few of those monsters! Bravo! Now finish the rest!",
    "something_fishy": "Wait a second -- are you hiding something behind all this bunker talk?",
    "NOTHING_FISHY": (
        "Fishy?! Us?! Perish the thought! Not a single secret shield-generator or escape tunnel anywhere!\n"
        "Totally fishless! Now, shall we discuss literally any other topic?"
    ),
    "surrender": "Drop your bunker shields and surrender to the Lantern Coalition!",
    "NO_SURRENDER": "Beg pardon? Must have some static wax in my audio-pore -- you didn't seriously say 'surrender'?",
    "surrender_or_die": "Stand down or we'll crack your orbital defenses right now!",
    "DEFEND_OURSELVES": "Oh dear, there are SO many gentler ways to chat, yet if you insist on violence... panic stations!!",
    "hand_in_friendship": "Join the Lantern Coalition -- together we can seal the Stillness and keep your Refuge safe!",
    "TOO_AFRAID": (
        "Join an active war against the Stillness?! Are you mad?!\n"
        "If the Void-Shards notice us waving a coalition banner, they'll hush our whole moon before lunch!"
    ),
    "stronger": "Our Precursor flagship and Anchor coalition are stronger than anything in the Drift!",
    "YOURE_NOT": "Wake up from your heroic daydream, Captain! One shiny boat versus the cosmic Bleed?!",
    "yes_we_are": "Look at the Vanguard -- a genuine Precursor starship! Isn't that proof enough?",
    "NO_YOURE_NOT": (
        "Oh, she's a lovely Precursor vessel, truly! One *singular* vessel!\n"
        "Show us ten thousand Precursor ships and we'll happily wave pom-poms from our bunker!"
    ),
    "how_prove": "Fine -- what do I have to do to prove the Vanguard can actually protect you?",
    "BETTER_IDEA": (
        "Hmm... instead of blasting our poor moon, how about a practical bravery test?\n"
        "A charming little surface-pest eradication quest!"
    ),
    "share_info": "Before we do anything else, will you share your Drift intel with us?",
    "NO_INFO": "Not until we're sure you won't get squashed five minutes after leaving orbit!",
    "WE_UNDERSTAND": "See? Even YOU understand sensible caution! That's why we live on this chilly moon!",
    "prove_strength": "Name your test -- we'll do it right now, sight unseen!",
    "YOUR_BEHAVIOR": "Remarkable! Humans truly blur the thin dotted line between heroism and total lunacy!",
    "what_test": "Alright, Council -- what's this bravery test you have in mind?",
    "BEFORE_ACCEPT": (
        "Picture our tragedy, Captain! Below this barren moon spins a warm, gorgeous, sunlit Drift world --\n"
        "perfect for growing kelp-turtlenecks and hiding in cozy valleys!\n"
        "Except the moment our Refuge barge landed, swarms of fanged Drift Stalkers poured out of the brush\n"
        "and chased our entire population straight back into orbit!\n"
        "We've been cramped on this airless rock eating freeze-dried algae ever since."
    ),
    "WIPE_EVIL": "Clear EVERY LAST Drift Stalker off our lush planet below!",
    "think_more": "Let me think it over before committing our landers.",
    "COWARD": "Hey, no judgment! Healthy cowardice is the highest Spathi virtue!",
    "tell_evil": "Tell me more about these Drift Stalkers down on the surface.",
    "i_accept": "Deal! Pack your kelp-sweaters, Council -- we're clearing your planet right now!",
    "AWAIT_RETURN": (
        "Splendid!! We shall watch through high-magnification telescopes from behind three feet of lead\n"
        "while drafting a very touching eulogy just in case!"
    ),
    "talk_test": "Remind me of the details of your surface-clearing test.",
    "already_got_them": "Good news -- we already scanned and cleared every hostile beast down there!",
    "EARLY_BIRD_CHECK": (
        "WHAT?! Truly?! Not a single toothy Stalker left?!\n"
        "Launching a trembling remote probe to verify right now! If you're telling the truth,\n"
        "the Spathi Refuge will owe you a massive, heartfelt, modestly scoped debt of gratitude!"
    ),
    "NOT_SURPRISED": "Haha, we knew it! Nobody sane lands down there voluntarily!",
    "TEST_AGAIN": (
        "Simple: land on our green world below and wipe out EVERY LAST Drift Stalker!\n"
        "Leave even one pair behind and they'll turn our homecoming picnic into a buffet!"
    ),
    "too_dangerous": "On second thought, those Stalkers sound nastier than Void-Shards. Pass.",
    "WE_AGREE": "Wise, prudent, deeply Spathi decision! Don't even think about reconsidering!",
    "HOW_GO_EFFORTS": "How goes your delightfully reckless crusade against the Drift Stalkers below?",
    "killed_them_all_1": "It was rough down there, but every single Drift Stalker is gone.",
    "killed_them_all_2": "All clear! Not a single Stalker left on the entire planet.",
    "WILL_CHECK_1": (
        "Hooray!! Unbolt the landing barges!! We'll send the boldest volunteers --\n"
        "meaning the junior clerks and retired bureaucrats -- down first to test the picnic grass!\n"
        "Swing back in a moment for our eternal gratitude!"
    ),
    "WILL_CHECK_2": (
        "Fool a Spathi once, shame on you; fool a Spathi twice, shame on our terrible memory!\n"
        "Fine -- sending ONE very disposable drone down to double-check!"
    ),
    "zapped_a_few": "We cleared most of them, though a few slipped into the brush.",
    "RETURN_COMPLETE": "Come back when the surface scanner reads ZERO teeth!",
    "MUST_DESTROY_ALL": "You have to clear EVERY LAST ONE quickly -- Drift Stalkers multiply faster than Static Cult rumors!",
    "no_landing": "Honestly, we haven't dropped a lander down there yet.",
    "saw_creatures": "We dropped down, took one look at those teeth, and boosted right back to orbit.",
    "YOU_FORTUNATE": "Smart survival instincts! Still, if you want Spathi Eluders in your fleet, you'll have to finish the sweep!",
    "YOU_LIED_1": (
        "YOU MISSED SOME!! The second our homecoming shuttle popped its hatch,\n"
        "three dozen Stalkers jumped out of the bushes wearing napkins!\n"
        "Our poor junior clerks barely made it back up the ladder! Finish scouring EVERY beast off that world!"
    ),
    "YOU_LIED_2": (
        "TWICE?! You sent our colonists into a Stalker ambush TWICE?!\n"
        "That tears it -- the Spathi Refuge declares permanent, furious, trembling hostility!"
    ),
    "bye_from_party_1": "Enjoy your homecoming festival -- we'll check back later!",
    "bye_from_party_2": "No rush, Council. Enjoy fresh air and we'll talk coalition soon.",
    "bye_from_party_3": "Have fun at the welcome-home party! See you shortly.",
    "GOODBYE_FROM_PARTY": "Bye-bye, heroic bug-zapper! Save some glory for next cycle!",
    "MUST_PARTY_1": (
        "OH JOY!! Fresh sunshine, soft grass, ZERO giant teeth!!\n"
        "You're the greatest hero in Drift history, Captain! Right now the whole Council is dancing\n"
        "the Polka of Un-Eaten Relief -- swing back shortly for coalition business!"
    ),
    "MUST_PARTY_2": (
        "Oh, hi again, Captain! Fabulous timing... our homecoming festival is STILL in full swing!\n"
        "Could you maybe orbit the outer moons for a couple days?"
    ),
    "MUST_PARTY_3": (
        "Hello again, brave human! You hailed right as it was my turn at the Kelp-Punch fountain!\n"
        "Give us just a tiny bit longer to finish unpacking our bunker pillows!"
    ),
    "deals_a_deal": "Hold on -- a deal's a deal! We cleared your planet; now join the coalition!",
    "WAIT_A_WHILE": "Oh, absolutely, definitely! Let's talk fleet commitments right after we finish settling in!",
    "how_long": "And how long is 'settling in' going to take?",
    "TEN_YEARS": "Oh, ten... fifteen cycles, tops! Just long enough for the Stillness to resolve itself!",
    "reneging": "Are you seriously backing out of our deal after we cleared your whole world?",
    "ADULT_VIEW": (
        "Backing out?! Heavens no! We're merely adopting a mature, realistic Drift survival posture!\n"
        "Rushing straight into Void-Shard fire right after unpacking our lawn chairs would be SO impetuous!"
    ),
    "return_beasts": "Funny thing -- our cargo bay kept those Drift Stalkers in stasis. Should we drop them back off?",
    "WHAT_RELATIONSHIP": (
        "NO!! GASP!! Keep those cargo doors SEALED!! (deep quivering sigh)\n"
        "Alright, alright... what exact sort of coalition arrangement did you have in mind?"
    ),
    "minds_and_might": "A noble, equal partnership of minds and courage!",
    "HUH": "Come again? That sounded suspiciously voluntary!",
    "fellowship": "A bright fellowship of free Pale Drift peoples!",
    "WHAT": "Sorry, my cowardly ears didn't quite catch that!",
    "do_as_we_say": "The simple kind where your Eluders show up at the Lantern and follow orders.",
    "DEPART_FOR_EARTH": (
        "OH!! Clear, unambiguous chains of command -- now THAT a Spathi understands!\n"
        "We'll probably regret this every morning, Captain, yet you drive a terrifying bargain.\n"
        "A wing of Spathi Eluders is departing for the Lantern Waystation right now!"
    ),
    "whats_up": "Any fresh intelligence from your Refuge listening posts?",
    "GENERAL_INFO_1": (
        "Well, Captain, our listening array picked up wild bursts from the Static Cultists' relay tower!\n"
        "Normally those antenna-crowned lunatics just broadcast pirate noise to drown out the Bleed,\n"
        "yet lately their frequency turned eerily rhythmic -- almost hypnotic! Something woke up in their tower!"
    ),
    "GENERAL_INFO_2": (
        "Chilling news from the neighboring sectors: our long-range scopes saw strange Orz ships\n"
        "poking around the old Androsynth Exile ruins near Smiling Reef!\n"
        "Nobody knows what those smiling dimensional 'fingers' are really planning -- watch your stern around them!"
    ),
    "GENERAL_INFO_3": (
        "Oh! Wait -- we almost forgot the biggest secret our scouts ever stumbled onto!\n"
        "Before we bolted our hatches, one of our scout Eluders accidentally drifted right up to a Stillness Void-Shard\n"
        "near the Threshold cordon! The pale obsidian ship opened a freezing, serene channel --\n"
        "'WE ARE THE STILLNESS. MEMORY IS PAIN. LET US HUSH YOUR NOISE.' -- you know the chilling speech.\n"
        "Anyway, in a blind panic, our Spathi pilot blurted out:\n"
        "'Hold! What you are doing to us is wrong! Why do you do this thing?'\n"
        "And to everyone's shock, the Void-Shard FROZE DEAD IN SPACE!\n"
        "Its glassy eye flared bright amber and it spoke for ten full minutes about a 'Mirror Archive'\n"
        "and the ancient Precursor horror that broke them!\n"
        "Of course our whole crew was curled inside the escape lockers with earmuffs on so we missed the details --\n"
        "but Captain, if you EVER hail the Stillness directly, ASK THEM THAT EXACT QUESTION!"
    ),
    "GENERAL_INFO_4": (
        "Developments?! Secret bunker plans?! What outrageous slander!\n"
        "We are merely polishing our completely innocent emergency planetary shutters! Nothing to see here!"
    ),
    "GENERAL_INFO_5": "Nothing new on the listening post, Captain -- blissfully quiet, just how we like it!",
    "like_some_info": "Could you share your Refuge notes on the Pale Drift's factions and history?",
    "WHAT_ABOUT": "Certainly -- as long as we can whisper about it safely from inside the bunker!",
}
