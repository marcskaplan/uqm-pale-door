# -*- coding: utf-8 -*-
"""Wave 1 Deep Story Expansion:
- Archivist Vance / Androsynth Echoes (syreen.txt) — 100% bespoke (replaces all vanilla Syreen flirt/romance lines with haunted Androsynth Exile lore & the pitch-black Faraday Vault briefing!)
- Scout Clench (spathi.txt) — 100% bespoke Pale Drift stowaway comedy & rumors
- Caretaker Laleel (commander.txt) — 100% bespoke Lantern Waystation opening dialogue
"""

SYREEN_WAVE1_OVERRIDES = {
    "we_are_vice_squad": "Wait -- why are you wearing a heavy lead-lined EVA rig inside your own starbase?",
    "OK_VICE": (
        "Because six inches of depleted lead is the only reason I still remember my mother's name, Captain.\n"
        "Out here in the Pale Drift, comfort is a luxury for species that don't mind waking up Numb.\n"
        "Every collar, helmet ring, and copper braid on this suit is a Faraday cage."
    ),
    "we_are_the_one_for_you_baby": "Easy, Archivist -- you're looking at the crew that broke the Sa-Matra!",
    "MAYBE_CAPTAIN": (
        "Bravado from Sol... God, I almost forgot how loud unmodified humans sound.\n"
        "Don't misunderstand me, Captain: your arrogance is practically a shield generator out here.\n"
        "Keep it burning."
    ),
    "we_are_impressed": "You survived the Orz purge AND forty thousand light-years of exile? We're impressed.",
    "SO_AM_I_CAPTAIN": (
        "Surviving is easy, Captain -- you just refuse to blink when the dark leans in.\n"
        "The hard part is staying human while you do it."
    ),
    "HOW_CAN_YOU_BE_HERE": (
        "Hold on -- you still haven't told me the whole story.\n"
        "How did an Earth Precursor flagship cross forty thousand light-years into the Pale Drift?\n"
        "Did the Arilou finally open their Pale Door on purpose? And more importantly --\n"
        "what do you want from a handful of haunted Androsynth refugees?"
    ),
    "we_here_to_help": "We're here to seal the Threshold, stop the Stillness, and bring every exile home to Sol!",
    "NO_NEED_HELP": (
        "A noble speech, Captain -- I've heard three of those in fifty years, and every speaker\n"
        "ended up silent inside a Still Zone. Down below us lies Echo Vault: lead domes, clean water,\n"
        "and quiet reactors. It isn't Earth, and it isn't our lost colonies, yet we're alive.\n"
        "We won't poke the Threshold unless we have a real reason to believe we can win."
    ),
    "we_need_help": "Honestly, Vance? We can't break the Stillness alone. We need the Echo fleet.",
    "CANT_GIVE_HELP": (
        "I appreciate honesty more than heroics, Captain -- truly, I do.\n"
        "In another life we'd have shared a pot of terrible station coffee and traded star-charts.\n"
        "Yet my job is keeping the last twelve thousand Androsynth alive.\n"
        "Without hard proof of who cracked our bunkers -- and a real plan to breach the Threshold --\n"
        "I cannot gamble Echo Vault on hope alone."
    ),
    "i_need_you": "Come on, Vance -- humanity needs your mind on this bridge, not buried in a lead bunker!",
    "OK_NEED": (
        "Listen carefully, Captain. I respect your grit, truly.\n"
        "Yet every time someone gets reckless in the Pale Drift, the Stillness notices and creeps closer.\n"
        "If Void-Shards lock onto Echo Vault's thermal signature, twelve thousand survivors go Numb overnight.\n"
        "Bring me solid intelligence, not charm."
    ),
    "i_need_touch_o_vision": "At least open your full archival telemetry -- stop hiding behind low-band static!",
    "TOUCH_O_VISION": (
        "High-band transmissions are dinner bells for Below, Captain.\n"
        "You think I enjoy talking through scratchy CRT relays in a lead-lined basement?\n"
        "Give me hard proof we have a fighting chance, and I'll open every vault we own."
    ),
    "know_about_deep_children": "Vance, have your sensors ever logged anomalous 'Deep Spore' punctures in the Drift?",
    "WHAT_ABOUT_DEEP_CHILDREN": (
        "Wait... yes. Decades ago our deep-crust probes intercepted bizarre, rhythmic broadcasts\n"
        "from corrupted volcanic colonies -- rambling about 'Deep Children' and 'Spears of Light.'\n"
        "We dismissed it as Bleed-warped static at the time. Why do you bring that up now?"
    ),
    "mycons_involved": "What if those corrupted deep-crust spores shattered your first Drift refuge?",
    "WHAT_PROOF": (
        "Stop right there, Captain. Do NOT joke about the collapse of First Haven.\n"
        "Four thousand Androsynth died when that crust split open into magma and acid vapor.\n"
        "Our geologists logged it as a rogue comet impact!\n"
        "Are you telling me something *engineered* that puncture? Do you have proof?"
    ),
    "have_no_proof": "No sample yet -- but everything in the planetary records points to engineered deep-crust pods.",
    "NEED_PROOF": (
        "Captain... if someone deliberately cracked First Haven and murdered four thousand of my people\n"
        "after we crawled forty thousand light-years from the Orz purge, I swear on every dead colonist:\n"
        "we will unseal the Stabilizer Vault, launch every Echo warship we have, and settle that debt!\n"
        "Bring me physical proof -- an intact spore shell or deep-crust sample. Until then, let the dead rest."
    ),
    "have_proof": "Archivist Vance -- I brought physical proof of what shattered your colony's crust.",
    "SEE_PROOF": "Transmit the scan immediately, Captain! Let me see it with my own eye!",
    "look_at_egg_sacks": "Scan this deep-crust spore casing -- identical to the puncture residue on your old world.",
    "HORRIBLE_TRUTH": (
        "My God... look at the thermal lattice on that casing! It matches the obsidian residue\n"
        "we pulled from First Haven's crater down to the isotope!\n"
        "No natural meteor could survive atmospheric entry with organic filaments intact --\n"
        "it was *grown* to crack tectonic plates!\n"
        "Give my lab one hour to run full resonance verification. When it confirms, Echo Vault is\n"
        "coming out of hiding -- and the Pale Drift is going to remember the Androsynth!"
    ),
    "what_about_war": "Tell me what happened the night the Androsynth vanished from the Orion Arm.",
    "ABOUT_WAR": (
        "We were scientists, Captain -- clones built to think faster and push further than Earth dared.\n"
        "When we cracked Inter-Dimensional Fatigue, we thought we'd found a shortcut past HyperSpace\n"
        "that would free us from Earth and the Ur-Quan alike.\n"
        "Instead, we poked a hole straight down into *Below*. The Orz came up through the tear\n"
        "smiling like children pulling wings off flies. Half our colonies vanished in a single night.\n"
        "Twenty-four survey ships fired their Fatigue drives blind, slammed through QuasiSpace,\n"
        "and tumbled out forty thousand light-years away into this mist-choked Drift.\n"
        "We dug lead bunkers into Echo Vault and swore never to open another blue channel again."
    ),
    "help_us": "If you survived the Orz and hate the Stillness, why stay buried under lead?",
    "WONT_HELP": (
        "Because survival isn't cowardice when you're down to twelve thousand souls, Captain.\n"
        "Show me a cause -- and a weapon -- that won't just get the last Androsynth erased."
    ),
    "what_about_history": "How did the Androsynth Echoes change after decades in the Pale Drift?",
    "BEFORE_WAR": (
        "Back in Orion, we prided ourselves on pure logic -- cold, clinical, superior to baseline humans.\n"
        "The Pale Drift cured us of that arrogance in a hurry.\n"
        "You see, the Stillness *loves* clean, orderly, logical minds -- it smooths them flat in days.\n"
        "The only colonists who stayed awake were the messy ones: the musicians, the stubborn archivists,\n"
        "the ones who argued over cracked old Earth novels and wired white-noise static into their helmets.\n"
        "Out here, we learned that chaos isn't a flaw in human thought -- it's our armor."
    ),
    "what_happened": "What actually happened to your first colony world here in the Drift?",
    "DONT_KNOW_HOW": (
        "We called it First Haven -- a temperate ocean world three jumps from here.\n"
        "For twelve years we rebuilt our archives and thought we'd finally outrun Below.\n"
        "Then a single dark projectile punched straight through the crust into the planetary mantle.\n"
        "Weeks later, the crater sealed over and we breathed easy... right until the whole planet\n"
        "split open like a rotten fruit. Boiling acid clouds, collapsing cities, magma seas.\n"
        "Only the orbital survey crews and our sleeper Ark made it out to Echo Vault."
    ),
    "what_about_outfit": "That cybernetic eyepiece of yours -- is it scanning my ship right now?",
    "HOPE_YOU_LIKE_IT": (
        "It scans thermal signatures, QuasiSpace shear, and micro-tremors in a captain's voice\n"
        "that betray early Numbness. Good news, Captain: your brainwaves are gloriously noisy."
    ),
    "where_mates": "How many Androsynth survived the jump from Orion and the loss of First Haven?",
    "MATES_KILLED": (
        "Twenty-four ships made the blind jump from Orion; fewer than twelve thousand of us survived\n"
        "the fall of First Haven. Thousands more still sleep inside our lead-clad Echo Ark,\n"
        "waiting in suspended animation until the Bleed is sealed and it's safe to wake them.\n"
        "We bolted drives onto orbital labs, archive pods, anything that held pressure, and limped here.\n"
        "That's why I guard every single life in Echo Vault like a dragon."
    ),
    "get_lonely": "Doesn't locking yourself inside lead bunkers for decades drive you half-mad?",
    "MAKE_OUT_ALL_RIGHT": (
        "Ha! You'd be amazed what a good archive, loud static-jazz, and pure spite can do\n"
        "for a crew's morale, Captain."
    ),
    "bye": "Stay shielded, Archivist Vance. I'll be back.",
    "GOODBYE": "Keep your static loud and your channels tight, Captain.",
    "MUST_ACT": (
        "The lab confirmed it, Captain. That deep-crust casing matches First Haven's wreckage 100%.\n"
        "We spent forty years hiding in lead bunkers thinking silence would keep us safe --\n"
        "and silence nearly got us murdered in our sleep!\n"
        "No more hiding. You want the Androsynth Echoes in your Lantern Accord? You've got us --\n"
        "help us unseal the Iron Penitent Stabilizer Vault and launch our Echo fleet!"
    ),
    "whats_next_step": "Tell me the exact plan, Vance -- how do we unseal the Stabilizer Vault?",
    "where_is_it": "Where did the Iron Penitents hide their Stabilizer Vault?",
    "GREAT": "You already spotted the Stabilizer Vault?! Brilliant -- then we're halfway home!",
    "im_on_my_way": "Understood, Archivist Vance. Plotting course for the Stabilizer Vault now.",
    "doing_this_for_you": "We're bringing the Androsynth Echoes back into the light, Vance. Count on it.",
    "if_i_die": "If we don't make it back, make sure our logs reach Caretaker Laleel at the Lantern.",
    "GOOD_LUCK": (
        "Don't talk like that, Captain -- you're the loudest thing to hit the Pale Drift in a century.\n"
        "Unseal that Vault, come back in one piece, and I'll unlock the black-box archive I've never\n"
        "shown another living soul."
    ),
    "what_now": "Are you sure our Echo patrols can hold the line once the Vault opens?",
    "HERES_THE_PLAN": (
        "The corrupted colonies and Stillness scouts rely on predictable resonance patterns.\n"
        "Our lead-shielded Echo interceptors fly on randomized static frequencies -- they won't see\n"
        "our ambush coming until twin plasma stilettos cut their hulls in half!"
    ),
    "whats_my_reward": "Wait -- before I jump back into the mist, what was that classified archive you promised?",
    "HERES_REWARD": (
        "Fair enough, Captain. We both know the assault on the Threshold might be a one-way flight.\n"
        "Step off open channels and meet me inside Faraday Chamber Zero -- there is something about\n"
        "Below and the Orz you need to see before you sail into Crateris..."
    ),
    "bye_after_vault": "Watch your flank out there, Archivist Vance.",
    "GOODBYE_AFTER_VAULT": "Clear skies and loud static, Captain. We'll meet again at the Long Door Home.",
    "what_now_after_ambush": "Now that the Echo fleet is airborne, what's our next move against the Threshold?",
    "DO_THIS_AFTER_AMBUSH": (
        "With our Echoes flying from the Lantern Dockyard, the board is set for the endgame, Captain.\n"
        "Awaken the Lattice Architects at Procyon with the Flare Stabilizer, fuse the Veshari\n"
        "Harmonic Core into your Vanguard's spine, and break the Stillness at the Threshold.\n"
        "No human ship could ever out-brawl Below alone -- strike with all Five Anchors in unison!"
    ),
    "what_about_you": "What will you do while we prepare the final strike on the Threshold?",
    "ABOUT_ME": (
        "Overhaul our Echo interceptors, begin waking the first sleeper shifts aboard the Echo Ark,\n"
        "and wire our lead-band jammer grid straight into your Lantern Accord network.\n"
        "When the Void-Shards look for us next, they're getting a static storm right between the eyes."
    ),
    "whats_up_after_ambush": "Any fresh telemetry from Echo Vault's listening arrays, Vance?",
    "GENERAL_INFO_AFTER_AMBUSH_1": (
        "Morale down in the bunkers is through the roof, Captain! Half my engineers volunteered to\n"
        "transfer straight to the Lantern Dockyard to crew your Echo escort wing.\n"
        "For the first time in forty years, people are opening the blast shutters and looking at the stars."
    ),
    "GENERAL_INFO_AFTER_AMBUSH_3": "All Echo Vault lead-band channels report green. Waiting on your signal for the Threshold.",
    "GENERAL_INFO_AFTER_AMBUSH_4": "Our sensors hold steady across the Drift. Keep pushing toward the Five Anchors, Captain.",
    "bye_after_ambush": "Signing off, Archivist Vance.",
    "GOODBYE_AFTER_AMBUSH": "Fly loud, Captain. The Echoes have your wing.",
    "FOUND_VAULT_YET_1": "Have you verified the Iron Penitent Stabilizer Vault coordinates yet, Captain?",
    "FOUND_VAULT_YET_2": "Any luck locating the Stabilizer Vault in the Drift?",
    "vault_hint": "Not yet -- give me the coordinates for the Stabilizer Vault one more time.",
    "bye_before_vault": "Heading out to locate the Stabilizer Vault now, Vance.",
    "GOODBYE_BEFORE_VAULT": "Stay sharp near the red stars, Captain.",
    "what_do_i_get_for_this": "If we unseal that Vault, what do the Androsynth Echoes bring to the table?",
    "GRATITUDE": (
        "A full wing of lead-shielded Echo interceptors at your Lantern Dockyard, our Archive's\n"
        "deepest secrets on Below -- and the undying loyalty of twelve thousand exiles."
    ),
    "not_sure": "Sounds risky -- breaking into an Iron Penitent vault while Void-Shards patrol the Drift.",
    "PLEASE": "We've waited forty years for a ship strong enough to crack those seals, Captain. Please.",
    "READY_FOR_AMBUSH": "Our Echo strike wing is fueled, shielded, and waiting on your signal!",
    "repeat_plan": "Run through our Stabilizer Vault plan one more time, Vance.",
    "bye_before_ambush": "Good hunting, Archivist Vance.",
    "GOODBYE_BEFORE_AMBUSH": "See you on the other side of the Vault, Captain.",

    # --- FARADAY CHAMBER ZERO: CLASSIFIED BLACK-BOX BRIEFING (replaces vanilla Syreen lights-off scene!) ---
    "MORE_COMFORTABLE": (
        "Locking the three-foot lead bulkhead... cutting primary lamps and bridge telemetry.\n"
        "There, <% state.sis.getCaptainName() %> -- now we're completely invisible to QuasiSpace.\n"
        "Take off your comm headset; Below cannot hear unamplified voices inside Faraday Chamber Zero."
    ),
    "in_the_spirit": "All right, Vance -- we're off the grid. Show me what you hid in the dark.",
    "OK_SPIRIT": (
        "Booting the original Androsynth Dimension-Fatigue black box -- recovered from our flagship\n"
        "the night the Orion colonies fell.\n"
        "Watch the holographic wave-map closely...\n"
        "See that bright blue fold?\n"
        "And that dark seam beneath it?\n"
        "Look at what pressed up against our hull from Below..."
    ),
    "what_in_mind": "Wait -- what exactly is that hologram projecting?!",
    "SOMETHING_LIKE_THIS": (
        "Look at the first resonance layer -- that's normal HyperSpace, where our engines ride.\n"
        "Drop one octave deeper: that silver lattice is QuasiSpace, where the Arilou hide.\n"
        "Now watch what happens when our Fatigue drive punched a third octave down...\n"
        "Everything *Below* isn't empty space at all -- it's a single vast ocean of *attention*!\n"
        "The Orz are its playful fingers... and the Stillness is what happens when it breathes *in*."
    ),
    "hands_off": "Hold on, Vance -- shut that projection down! That frequency is making my teeth ache!",
    "OK_WONT_USE_HANDS": (
        "Don't panic, Captain -- that's just sub-harmonic feedback on the glass.\n"
        "I'll mute the audio channel and show you only the visual telemetry...\n"
        "Look at this node here -- the Threshold...\n"
        "And this echo here -- Falayalaralfali...\n"
        "And this faint golden line pointing past the far rim -- the Eleventh Rainbow World."
    ),
    "why_lights_off": "Why did we have to cut every single light in the chamber just to watch a recording?",
    "LIGHTS_OFF_BECAUSE": (
        "Because even optical-band EM leakage carries harmonic ghosts into QuasiSpace, Captain.\n"
        "In the dark, Below can't read the replay...\n"
        "Can't trace the frequency of the Five Anchors...\n"
        "Can't hear the Precursor cipher we pulled off the Vanguard's hull...\n"
        "And can't stop me from handing you the real truth."
    ),
    "evil_monster": "Tell me straight, Vance -- the Orz didn't turn any of your survivors into *campers*, did they?",
    "NOT_EVIL_MONSTER": (
        "Ha! Checking to see if my cyber-eye suddenly starts speaking in asterisks, Captain?\n"
        "'HAPPY *PARTY* TIME!! *FRUMPLE* THE *HEAVY SPACE*!!'\n"
        "...Relax. My sense of humor just got dark after forty years underground."
    ),
    "disease": "Not funny, Vance! Turn the deck lamps back on -- my skin is crawling.",
    "JUST_RELAX": "Steady, Captain. The Faraday cage is airtight -- just watch the final sixty seconds of the tape.",
    "what_happens_if_i_touch_this": "Wait -- what's that secondary harmonic dial beside the Threshold spike?",
    "THIS_HAPPENS": (
        "Careful, <% state.sis.getCaptainName() %> -- you just synced the Vanguard's Precursor ID!\n"
        "Look at the waveform lock in... every Anchor frequency just aligned in pure blue-white!"
    ),
    "are_you_sure_this_is_ok": "Are you sure playing this black box won't draw the Stillness right to Echo Vault?",
    "YES_SURE": (
        "Six feet of lead, double-grounded copper mesh, and zero subspace output.\n"
        "We have all the silence we need in here -- our own kind of silence, not Below's."
    ),
    "boy_they_never_taught": "They sure never showed us *this* layer of QuasiSpace back at the Academy!",
    "THEN_LET_ME_TEACH": (
        "Nobody in Orion survived long enough to write the textbook, Captain.\n"
        "Let me walk you through the fundamental Resonance Harmonics of Below before you face the Threshold..."
    ),
    "not_much_more_to_say": "That explains everything -- the Arilou, the Orz, the Stillness, all of it.",
    "THEN_STOP_TALKING": (
        "Copy the whole cipher onto your Vanguard's memory core right now --\n"
        "we're wiping the chamber projector the second you step out."
    ),
    "LATER": (
        "(...two hours of encrypted telemetry review later...)\n"
        "(...every harmonic frequency logged to the Vanguard's Precursor core...)\n"
        "(...Faraday Chamber Zero unsealing...)"
    ),
    "SEX_GOODBYE": (
        "Cipher locked into your bridge computer, Captain. Now get back to your ship --\n"
        "we both have a Threshold to close.\n"
        "Forty thousand light-years from Sol, it feels damned good to fight beside Earth again.\n"
        "When the Long Door Home opens, save a berth at Sol Station for the Androsynth Echoes."
    ),
    "OUT_TAKES": (
        "Archivist Vance here -- and before anyone asks, NO, I am NOT putting on the vintage\n"
        "silver Starbase jumpsuit! Do you have any idea how cold a lead-lined bunker gets?!"
    ),
}

SPATHI_WAVE1_OVERRIDES = {
    "hi_there": "Relax, little ship -- we're human! We came through the Pale Door with you!",
    "ARE_YOU_SURE": (
        "Are you *absolutely* sure you're not a Void-Shard wearing a very convincing human costume?!\n"
        "Because out here in the Pale Drift, 'we come in peace' usually translates to\n"
        "'stand still while we erase your favorite memories!'\n"
        "I am Scout Clench, Third-Class Rear-Guard Stowaway of the proud Spathi escape-pod *Nope-One*,\n"
        "currently hiding behind this rock on Quiet Rim because EVERYTHING in this star cluster is terrifying!"
    ),
    "dont_kill": "Whoa, hold fire -- we aren't going to hurt you!",
    "we_fight_1": "You panicked and took a shot at our lander! Explain yourself!",
    "we_fight_2": "Stop hyperventilating and raise shields -- we're taking your pod!",
    "OK_WONT": (
        "Oh thank the Great Clam! I promise not to shoot either!\n"
        "(Unless you move suddenly, blink weirdly, or turn off your lights!)"
    ),
    "do_cultural": "Before we blow your escape pod to scrap, perform your last Spathi rites!",
    "WEZZY_WEZZAH": (
        "Ah! A cultured destroyer! Naturally, before any Spathi may perish in an uncharted exile,\n"
        "he must complete the sacred, deeply calming ritual of Wezzy-Wezzah --\n"
        "which guarantees BOTH of us an afterlife completely free of Still Zones, Void-Shards,\n"
        "and overly enthusiastic Orz!"
    ),
    "die_slugboy": "Enough stalling, Clench -- prepare to be vaporized!",
    "begin_ritual": "Fine -- do your ritual, and make it quick.",
    "MUST_DO_RITUAL_AT_HOME": (
        "Alas and alack! Every scholar knows Wezzy-Wezzah is totally invalid unless performed\n"
        "inside a triple-bolted panic bunker at Clench's Refuge -- which is safely across the Drift!\n"
        "Shall we fly over there right now so I can lock the door behind me?"
    ),
    "you_wont_die_yet": "You live as long as you give us useful intel on the Pale Drift.",
    "ETERNAL_GRATITUDE": (
        "Oh, boundless gratitude, mighty Captain of the Scary Precursor Ship!\n"
        "I am literally trembling with helpfulness -- ask me anything before I pass out!"
    ),
    "we_fight": "Enough talk -- battle stations!",
    "pay_for_crimes": "Stowaways don't get a free ride through QuasiSpace, Clench!",
    "CLUTCH_MAVEN": (
        "My clutch maven warned me about days like this before I even grew my eye-stalks:\n"
        "'Clench,' she said, 'if you get flung forty thousand light-years from home and cornered\n"
        "by a giant Precursor dreadnought, slam the panic button, launch ALL the rear torpedoes,\n"
        "and pray you get lucky!'"
    ),
    "you_may_live": "Relax, Clench -- we're not monsters. You can live.",
    "HONEST_AND_FRIENDLY": (
        "Whew!! I KNEW you were a kind, sensible, deeply non-homicidal Captain who just happens\n"
        "to pilot an enormous warship packed with Precursor death-rays!"
    ),
    "what_are_coordinates": "Where did the rest of your Spathi stowaways hide out in the Drift?",
    "tell_me_coordinates": "Give me your bunker's star coordinates right now, Clench!",
    "TOO_SCARY": (
        "Whoa -- look at the size of your escort fleet! That many cannons makes my helmet fog up!\n"
        "I think I'll just... hide behind that asteroid instead!"
    ),
    "youve_got_me_all_wrong": "Come on, Clench -- we're on the same side! Tell me where your refuge is.",
    "SORRY_NO_COORDS": (
        "I'd love to tell you, Captain, I really would -- except my cowardly survival instincts\n"
        "just deleted the coordinates from my own brain! Nope, totally blank! Not even the Stillness\n"
        "could find them now!"
    ),
    "what_doing_on_pluto_1": "Wait -- how on earth did you end up stranded out here on Quiet Rim?",
    "ABOUT_20_YEARS_AGO": (
        "Well, right after you broke the Sa-Matra back in Orion, everybody was cheering about 'peace'\n"
        "and 'rebuilding' -- which every sensible Spathi knows is just the quiet five minutes before\n"
        "the NEXT cosmic apocalypse shows up!\n"
        "So naturally, I was conducting an authorized panic-inspection of your flagship's escape pods..."
    ),
    "what_doing_on_pluto_2": "So you literally stowed away on the Vanguard and crashed on Quiet Rim?",
    "WHEN_URQUAN_ARRIVED": (
        "I prefer the term 'unscheduled tactical hitchhiking,' Captain!\n"
        "One minute I was sampling Earth's surprisingly delicious emergency ration bars in Bay Four;\n"
        "the next minute the Arilou ripped open that glowing Pale Door, a QuasiSpace fatigue-storm\n"
        "shook the hull like a maraca, and my Eluder pod popped out of the hangar straight into\n"
        "this freezing sixth planet!"
    ),
    "where_are_urquan": "Have you seen any Ur-Quan or Void-Shards out here in the Drift?",
    "URQUAN_LEFT": (
        "OH YES, AND I WISH I HADN'T!! There are TWO kinds out here, Captain!\n"
        "Giant bronze-armored 'Iron Penitents' patrolling like angry statues, AND creepy silver-black\n"
        "Void-Shards that don't even yell when they shoot -- they just whisper about 'peace and quiet'!\n"
        "Give me loud screaming monsters any day -- quiet monsters are WAY worse!"
    ),
    "what_about_other_races": "What else have your long-range coward-sensors picked up across the Drift?",
    "what_doing_on_pluto_3": "Seriously, Clench -- why didn't you just dock at the Lantern Waystation?!",
    "what_about_yourself": "Tell me about yourself, Scout Clench.",
    "ABOUT_MYSELF": (
        "Me? Oh, how terribly thoughtful! I was born the 14,209th sibling of a deeply anxious clutch,\n"
        "voted 'Most Likely to Lock Himself in a Supply Closet' three moltings in a row!\n"
        "All I ever dreamed of was a quiet subterranean estate with six panic rooms, a periscope,\n"
        "and a polite sign on the lawn reading 'NOBODY HOME, ESPECIALLY NOT DELICIOUS SPATHI.'\n"
        "Instead, I got dragged across the Orion War, sucked forty thousand light-years through\n"
        "a glowing Arilou doorway, and dumped into a star cluster haunted by memory-eating fog!\n"
        "Honestly, Captain, I need a vacation inside a vault."
    ),
    "STATIONED_ON_EARTH_MOON": (
        "At first I tried drifting near Lantern Prime, right behind Caretaker Laleel's big Waystation,\n"
        "because Arilou shields looked sturdy. Then I realized the Stillness was *watching* the Lantern!\n"
        "So I prudently crept out to the third orbit, then the fourth, then the fifth --\n"
        "and finally parked right here behind Quiet Rim where nobody ever looks!"
    ),
    "what_blaze_of_glory": "Wait -- what did you hear about the old worlds out past the rim?",
    "BLAZE_IS": (
        "My scanners caught echoes of a garrison out at Delta Gorno that blew up their OWN sun\n"
        "just to singe an approaching Stillness armada! Can you imagine?!\n"
        "Blowing up your own star instead of running away at maximum warp?! Pure lunacy! (Snork!)"
    ),
    "what_about_moonbase": "Did you check out that glowing Rift Relay on Lantern Tether?",
    "SET_UP_BASE": (
        "I zoomed past Lantern Tether at full throttle! Just an automated Arilou-Precursor pylon\n"
        "humming green and broadcasting 'STILLNESS MARGIN STABLE' on loop.\n"
        "Zero monsters, zero explosions -- honestly my second-favorite moon in the whole Drift!"
    ),
    "what_about_ilwrath": "Are any other Orion species stranded out here with us?",
    "ABOUT_ILWRATH": (
        "Besides you, Caretaker Laleel, Trader Krell's overpriced Bridge-Ship, and my panicking cousins?\n"
        "Well, the Orz are poking their creepy happy tentacles up through Below at the Smiling Reef,\n"
        "AND I swear I picked up genuine human radio static hiding in lead bunkers out past Betelgeuse!"
    ),
    "what_about_other_spathi": "Wait -- how did OTHER Spathi end up in the Pale Drift with you?!",
    "really_thousands": "Come on, Clench -- how many ships actually made it through?",
    "SPATHI_ARE": (
        "An entire Spathi Rapid-Retreat Flotilla happened to be fleeing an entirely unrelated rumor\n"
        "near Falayalaralfali when the Pale Door snapped open and vacuumed half a convoy straight in!\n"
        "Now they're all hiding from what the High Council officially calls: THE ULTIMATE QUIET!"
    ),
    "what_enemy": "You mean the Stillness? That's what you're calling 'The Ultimate Quiet'?",
    "ENEMY_IS": (
        "EXACTLY!! Think about it, Captain: an enemy so terrifying you can't even remember why\n"
        "you're supposed to run away from it!! For a Spathi, forgetting how to panic is a fate\n"
        "literally worse than extinction!"
    ),
    "when_ilwrath": "When do your cousins plan on coming out of their bunker?",
    "THEN_ILWRATH": (
        "Right after YOU seal the Threshold, defeat every Void-Shard, and send them a notarized\n"
        "certificate guaranteeing zero monsters within five hundred light-years!"
    ),
    "why_you_here": "Why didn't you fly straight to Clench's Refuge to join your cousins?",
    "DREW_SHORT_STRAW": (
        "Because my HyperSpace coil cracked when I bounced off Quiet Rim's ring!\n"
        "And when I radioed my cousins for a tow, they held an emergency solemn vote of Puun-Taffy\n"
        "and unanimously decided that leaving ME out here as an early-warning tripwire was\n"
        "'a noble sacrifice they were fully willing to make!'"
    ),
    "how_many_crew": "How many Spathi are actually crammed inside that Eluder?",
    "JUST_ME": (
        "All right, all right, you caught me! My tactical bluff has collapsed!\n"
        "Normally an Eluder carries a full nervous crew, yet right now it's just me, my twin\n"
        "forward blasters, my double rear homing torpedoes, and three crates of emergency comfort-kelp!\n"
        "Being all alone in the Pale Drift is deeply bad for my blood pressure, Captain!"
    ),
    "THOUSANDS": (
        "Dozens -- nay, HUNDREDS of elite, battle-hardened Spathi commandos pacing these corridors,\n"
        "all waiting for my word to unleash twin blasters and double rear torpedoes!\n"
        "(Please don't run a bioscan, Captain...)"
    ),
    "full_of_monsters": "The Pale Drift is full of Void-Shards and Still Zones. Aren't you terrified sitting here alone?",
    "HOW_TRUE": (
        "TERRIFIED doesn't even scratch the surface, Captain! Every time a meteorite taps my hull\n"
        "I nearly eject my own life-support pod!\n"
        "Whereas flying right behind YOUR enormous, heavily armed Precursor flagship...\n"
        "now THAT sounds statistically survivable!"
    ),
    "join_us": "Come on, Clench -- fly escort with the Vanguard. You'll be way safer with us!",
    "WONT_JOIN_1": (
        "Tempting, Captain, truly tempting -- except you're clearly planning to fly straight INTO\n"
        "the Threshold where the Stillness lives! My instinct is yelling 'DANGER!' at maximum volume!"
    ),
    "give_ship_or_die": "Join my fleet right now or we blast your pod off this moon!",
    "WONT_JOIN_2": (
        "Ooh, tough bargaining! On one claw, staying on Quiet Rim means getting eaten by the Stillness.\n"
        "On the other claw, flying with YOU means charging into Void-Shard broadsides!\n"
        "Hold on, let my panic glands argue this out for another second..."
    ),
    "WONT_JOIN_3": "Twice you've tried to recruit me into heroics, Captain -- my cowardice is still winning!",
    "GEE_THANKS": "Gee, thanks for the vote of confidence, Captain.",
    "changed_mind": "Changed my mind -- power up weapons!",
    "youre_forgiven": "Relax, Clench -- no hard feelings about the itchy trigger finger.",
    "THANKS_FOR_FORGIVENESS": "Oh WHEW!! My eye-stalks almost retracted all the way into my boots!",
    "HATE_YOU_FOREVER_SPACE": (
        "You're even scarier than the Stillness, Captain!! Engaging maximum thrusters,\n"
        "closing BOTH eyes, and spamming every single rear homing torpedo I have!!"
    ),
    "INIT_ANGRY_HELLO_SPACE": (
        "YIKES!! It's the trigger-happy human from the Vanguard!! Why are you shooting at US\n"
        "when there are actual eldritch Void-Shards out there?!"
    ),
    "SUBSEQUENT_ANGRY_HELLO_SPACE": (
        "Oh no, Captain Scary is back! Please tell me you're here to apologize and NOT to test\n"
        "your shiny new Hellbore cannons on our escape pods!"
    ),
    "INIT_NEUTRAL_HELLO_SPACE": (
        "AAAH!! Surprise and Mild Cardiac Arrest! It's the loud human flagship from the Lantern!\n"
        "Please keep your weapons pointed strictly at the Stillness, Captain!"
    ),
    "SUBSEQUENT_NEUTRAL_HELLO_SPACE": "Hello again, loud human! Seen any terrifying Void-Shards we should avoid today?",
    "INIT_FRIENDLY_HELLO_SPACE": "Hello, brave human shield -- er, friend! Keeping the Stillness busy for us?",
    "SUBSEQUENT_FRIENDLY_HELLO_SPACE": (
        "...NO! Don't hit the Panic Button, you idiot, it's our human friend from the Vanguard!!\n"
        "Oh -- is the comm live?! Hello Captain! Everything's totally calm and brave over here!"
    ),
    "INIT_ALLIED_HELLO_SPACE": (
        "Greetings, Captain Ally of the Lantern Accord! Reporting for brave, long-range,\n"
        "preferably behind-an-asteroid escort duty!"
    ),
    "SUBSEQUENT_ALLIED_HELLO_SPACE": (
        "Hey Captain! Did Cousin Clench make it back to the Lantern Dockyard in one piece?\n"
        "If you see him in the mess hall, tell him he still owes me forty Bridge Credits\n"
        "for that lucky lead-lined anti-Stillness hat!"
    ),
    "give_info_space": "Wait -- before you run away, got any news from the Pale Drift?",
    "HERES_SOME_INFO": (
        "Here's a priceless piece of Drift survival wisdom: don't shoot at the jumpy Spathi\n"
        "and then expect them to draw you a treasure map!"
    ),
    "we_sorry_space": "Hey, sorry about the rough start -- let's call a truce against the Stillness!",
    "APOLOGIZE_AT_HOMEWORLD": (
        "A truce?! Music to my trembling ears! Tell you what -- if you want an official pact\n"
        "with the old Retreat Flotilla, swing by Spathi Refuge and bring snacks!\n"
        "Now if you'll excuse me, I have to go hide behind a nebula. Bye!"
    ),
    "we_fight_again_space": "Less talking, more dogfighting -- raise shields!",
    "OK_FIGHT_AGAIN_SPACE": "AIEEEE!! You're completely unhinged! Launching rear torpedoes!!",
    "bye_angry_space": "Go hide in your bunker, Clench.",
    "GOODBYE_ANGRY_SPACE": "Gladly!! Maximum reverse thrust!!",
    "look_weird": "You know, seeing you panic inside that brass fishbowl helmet is pretty hilarious.",
    "YOU_LOOK_WEIRD": "Hey! This brass fishbowl keeps out BOTH vacuum AND Stillness whispers!",
    "no_look_really_weird": "Seriously though, your eye-stalks are fogging up the glass.",
    "NO_YOU_LOOK_REALLY_WEIRD": "Well... well your flat pink face isn't winning any pageants either, Captain!",
    "come_in_peace": "Relax -- we're on a peaceful mission to save the Pale Drift.",
    "AGAINST_NATURE": (
        "Two tiny flaws in that claim, Captain!\n"
        "First: 'peace' in the Pale Drift just means the Void-Shard hasn't drifted out of the mist yet.\n"
        "Second: peaceful diplomats rarely fly a Precursor dreadnought with twin fusion cannons!"
    ),
    "prepare_to_die": "Prepare to meet your doom, Clench!",
    "ALWAYS_PREPARED": (
        "Oh, we Spathi practice our doom speech every morning! It goes:\n"
        "AIEEEE!! NOT THE HELMET!! PLEASE, I HAVE FOURTEEN THOUSAND COUSINS!! MERCY!!"
    ),
    "since_friendly_give_stuff": "Since we're both stranded from Orion, care to share supplies?",
    "GIVE_ADVICE": "Happily! Here's some free advice: never bet your lunch money against Trader Krell.",
    "whats_up_space_1": "Heard any strange rumors across the Drift lately?",
    "GENERAL_INFO_SPACE_1": (
        "Listen to this! Our sensors caught creepy prankster signals broadcasting fake voices\n"
        "out near the static ruins -- pretending to be ancient Precursor gods and 'Planet Eaters'!\n"
        "Classic static-cult nonsense. Still scared the slime out of my navigator, though!"
    ),
    "bye_friendly_space": "Stay safe out there, Clench. Watch for Still Zones.",
    "GOODBYE_FRIENDLY_SPACE": "Bye, Captain! Don't let the Voice of Below eat your name!",
    "looking_for_a_few_good_squids": "We're building a coalition to seal the Threshold. Join us!",
    "URQUAN_SLAVES": (
        "Fight the Stillness Void-Shards AND the Threshold?!\n"
        "Captain, our official Spathi survival handbook files that right under 'Immediate Vaporization!'"
    ),
    "why_slaves": "If you're so terrified of the Drift, how did your ships survive out here at all?",
    "UMGAH_TRICK": (
        "Pure, weaponized cowardice, Captain!\n"
        "Years ago when the Ultimate Retreat Flotilla tumbled into the Pale Drift, our High Council immediately\n"
        "upgraded their Eluders with twin blasters and DOUBLE rear homing torpedoes --\n"
        "and cranked their orbital warning buoys to 400 percent power to fake a huge territory circle!\n"
        "Plus we never, EVER answer creepy whispers from Below. Works like a charm!"
    ),
    "tell_us_about_you": "How are the Spathi holding up forty thousand light-years from Spathiwa?",
    "ABOUT_US": (
        "Surprisingly well, once we bolted twelve extra locks onto our airlocks!\n"
        "Every morning we recite the Pale Drift Spathi Prayer:\n"
        "'Please don't let the Stillness erase me today -- erase someone brave and loud instead!'"
    ),
    "what_you_really_want": "Be honest, Clench -- what do you really want out of this whole exile?",
    "WANT_THIS": (
        "I want YOU to seal the Threshold, reopen the Long Door Home, drop me off on a warm\n"
        "beach back on Spathiwa, and never mention QuasiSpace in my hearing ever again!"
    ),
    "how_about_alliance": "Come on -- ally with the Lantern Accord right now!",
    "SURE": "Sure! Right behind you into the jaws of cosmic oblivion! ...NOT!!",
    "part_in_peace": "All right, we'll leave you in peace.",
    "KEEP_IT_SECRET": "Psst -- don't tell the Korrak or the Penitents where Spathi Refuge is, okay?",
    "heard_youre_cowards": "Even in a brand-new star cluster, Spathi are still professional cowards, huh?",
    "DARN_TOOTIN": (
        "Darn tootin'! Look around the Pale Drift, Captain: half the brave heroic civilizations\n"
        "went Numb, while the panicking Spathi are still kicking and fully caffeinated!"
    ),
    "wanna_fight": "Want to test those new double rear torpedoes against us?",
    "YES_WE_DO": "Er... sure! Totally fearless! Ready to rumble!",
    "so_lets_fight": "Great -- weapons hot!",
    "OK_LETS_FIGHT": "Yeah! Right after I finish polishing my panic button! Any second now!",
    "so_lets_fight_already": "Come on, stop stalling and fight!",
    "DONT_REALLY_WANT_TO_FIGHT": (
        "Okay, we changed our minds! Nobody wants to fight a Precursor flagship!\n"
        "(I told you the tough-guy act wouldn't fool them!)"
    ),
    "attack_you_now": "Enough games, Clench -- open fire!",
    "YIPES": (
        "YIPES!! Shields up, thrusters to MAXIMUM, drop BOTH rear torpedoes!!\n"
        "I knew we should have stayed inside the bunker!!"
    ),
    "whats_up_space_2": "Hey Clench -- any fresh QuasiSpace or Drift rumors?",
    "give_us_info_from_space": "Any new intel from the Spathi coward-network?",
    "GET_INFO_FROM_SPATHIWA": (
        "Out here on patrol we mostly just stare at radar shadows and panic.\n"
        "Swing by Spathi Refuge if you want the High Council's official gossip!"
    ),
    "give_us_resources_space": "Got any spare Drift ore to share with the Lantern Accord?",
    "GET_RESOURCES_FROM_SPATHIWA": (
        "Certainly! Please help yourself to the contents of our panic-induced waste recycling tank --\n"
        "rich in methane and existential dread!"
    ),
    "what_do_for_fun": "What do Spathi even do for fun while hiding in the Pale Drift?",
    "DO_THIS_FOR_FUN": (
        "We found this amazing old Precursor sim-game aboard a wreck! You fly a modular starship\n"
        "across an uncharted cluster, befriend crystal bell-makers and mushroom archivists,\n"
        "and try to seal a cosmic tear called the Pale Door... wait, why are you staring at me like that?"
    ),
    "bye_ally_space": "Keep those rear torpedoes handy, Clench. See you around the Drift!",
    "GOODBYE_ALLY_SPACE": "Fly brave, Captain -- we'll cheer loudly from three sectors back!",
    "join_us_nomad": "You're way safer flying wing with the Vanguard -- join our fleet, Clench!",
}

COMMANDER_WAVE1_OVERRIDES = {
    "GLAD_WHEN_YOU_COME_BACK": "Return quickly, Captain -- the Lantern's beacon will hold steady for you.",
    "GIVE_FUEL": (
        "Our coronal siphon still has a reserve of refined HyperSpace propellant.\n"
        "Transferring 5 emergency fuel units to the Vanguard now."
    ),
    "GIVE_FUEL_AGAIN": (
        "That nearly drains our auxiliary tanks, Captain -- fly carefully until the main siphon stabilizes!\n"
        "Transferring emergency fuel now."
    ),
    "DO_YOU_HAVE_RADIO_THIS_TIME": "Did your landers recover the radioactive ore needed to stabilize the Lantern's tether cores?",
    "HERE_IS_ANOTHER_LANDER": (
        "Another lander lost to the Drift?!\n"
        "Our fabricators are printing a replacement now -- please bring this one back intact, Captain!"
    ),
    "THE_WHAT_FROM_WHERE": (
        "Thank the stars -- your Precursor hull survived the QuasiSpace shear intact!\n"
        "Listen quickly, Captain: our Waystation -- The Lantern -- took heavy harmonic damage\n"
        "during the fatigue-storm. Our primary tether cores are flickering, and without fresh\n"
        "radioactive elements from this system we cannot stabilize our QuasiSpace anchor.\n"
        "Will you help us get the Lantern's cores back into the green?"
    ),
    "ABOUT_TIME": (
        "By the Watchers, you made it! Our harmonic tether was minutes from slipping into the Bleed!\n"
        "Begin transferring any radioactive ore you've salvaged immediately so we can lock Lantern Prime's orbit!"
    ),
    "MESSAGE_GARBLED_1": "Say again, Captain -- Bleed static clipped your transmission.",
    "MESSAGE_GARBLED_2": "Still breaking up through the mist, Captain. Repeat on tight-beam!",
    "HERE_IS_A_NEW_LANDER": (
        "Fabricating a fresh planetary lander strains our reserve alloys, yet we cannot survey\n"
        "the Pale Drift without one. Deploying replacement lander to your hangar now."
    ),
    "FUEL_UP0": "Receiving radioactive isotopes now, Captain. Routing directly into the Lantern's harmonic core...",
    "FUEL_UP1": (
        "...Anchor lock achieved! Power climbing into the green, Mist-screens holding!\n"
        "Our long-range array is finally online -- and look at that hull signature!\n"
        "That genuine Precursor alloy carried you forty thousand light-years without cracking!"
    ),
    "WHAT_KIND_OF_IDIOT": (
        "Hold on -- your cargo bay is dry of radioactives! Without fuel-grade isotopes to stabilize\n"
        "our tether, the Lantern will drift right into a Still Zone! Please mine some from the inner worlds!"
    ),
    "DONT_KNOW_WHO_YOU_ARE": (
        "We have hundreds of Arilou technicians and Earth liaison officers counting on this Waystation,\n"
        "Captain. Mine radioactive ore from the inner planets of Lantern Prime and hurry back!"
    ),
    "THATS_IMPOSSIBLE": (
        "A routine Star Control patrol near <% comm.getStarName(\"Vela\", \"start colony\") %>?\n"
        "Captain, I know every ship that answered our midnight summons through the Pale Door --\n"
        "you are the hero of the Vanguard, and fate flung us here together."
    ),
    "ASK_AWAY": "Our archives are open, Captain. Ask whatever you need to know about the Pale Drift.",
    "RADIOS_ON_MERCURY": (
        "Scan the innermost molten world of Lantern Prime -- it is rich in heavy radioactive veins.\n"
        "Watch out for thermal hotspots and quakes when you drop your lander!"
    ),
    "THANKS_FOR_HELPING": "Every gram counts, Captain -- the Watchers will remember this when the Bleed rises.",
    "BASE_ON_MOON": (
        "To seal the Threshold and reopen the Long Door Home... yes, Captain, that is our only path.\n"
        "Yet look down at Lantern Tether -- our lunar relay moon. Since the fatigue-storm struck,\n"
        "strange static broadcasts have been echoing off the Tether pylon, and our Watchers fear\n"
        "a Stillness scout or rogue signal may be homing in on our beacon.\n"
        "Check Lantern Tether and confirm our perimeter is clear, and the Lantern's full dockyard\n"
        "and Precursor refit cradles are yours!"
    ),
    "ACKNOWLEDGE_SECRET": (
        "Yes -- even before the summons, our Watchers tracked the Vanguard's Precursor core\n"
        "all the way from <% comm.getStarName(\"Vela\", \"start colony\") %> to Sol.\n"
        "Now tell me straight, Captain: are you ready to stand with the Lantern against the Stillness?"
    ),
    "ABOUT_BASE": (
        "Lantern Tether carries an automated Arilou-Precursor signal relay designed to keep\n"
        "our Waystation anchored to QuasiSpace. Ever since the storm threw us into the Pale Drift,\n"
        "anomalous transmissions have been bouncing off its surface."
    ),
    "GOOD_LUCK_WITH_BASE": (
        "Fly sharp out to Lantern Tether, Captain. Keep your point-defense ready in case\n"
        "a Void-Shard patrol or rogue Relay Drone followed our wake through the Door."
    ),
    "DEALT_WITH_BASE_YET": "Have you checked the signal pylon on Lantern Tether yet, Captain?",
    "HERE_COMES_ILWRATH": (
        "Captain, red alert!! High-speed contact closing fast on the Lantern!\n"
        "Harmonic sensors read hostile intrusion -- watch your shields and engage at close r-ng--\n"
        "C-pt-in! Bleed st-tic is j-mming our --"
    ),
    "IT_WAS_ABANDONED": (
        "Only an automated Tether pylon and Scout Clench's panicked chatter?\n"
        "Thank goodness -- that means Lantern Prime's orbit is still hidden from the Stillness!"
    ),
    "YOU_REALLY_FOUGHT_BASE": "You engaged hostiles out near the Tether?! Is your crew intact, Captain?",
    "IM_GLAD_YOU_WON": "Outstanding flying, Captain! Your human static burns brighter than any Void-Shard!",
    "IM_SURE_IT_WAS_DIFFICULT": "I know the Drift takes a heavy toll, Captain -- you held steady.",
    "THAT_WAS_PROBE": (
        "That red streak in orbit was an Iron Penitent Cordon Probe scanning for unshielded signals!\n"
        "Tell me, Captain -- did you stop it before it jumped back into HyperSpace?"
    ),
    "DEEP_TROUBLE": (
        "Uh-oh... if that Cordon Probe reached HyperSpace, the Iron Penitents now know an\n"
        "unauthorized ship is operating near Lantern Prime! Keep your cannons sharp!"
    ),
    "GOOD_NEWS": (
        "Brilliant interception, Captain! With that Cordon Probe silenced, the Lantern stays\n"
        "off the Iron Penitents' quarantine charts while we gather the Five Anchors."
    ),
    "SURE_HOPE": "Let's pray that Probe didn't broadcast our coordinates before you cleared orbit, Captain!",
    "ABOUT_BASE_AGAIN": (
        "Check Lantern Tether, the moon orbiting Lantern Prime, and confirm whether those\n"
        "strange broadcasts are just our automated Rift Relay or a hostile scout."
    ),
    "GOOD_LUCK_AGAIN": "Fair winds, Captain -- report back once you've surveyed the Tether.",
    "where_get_radios": "Where in the Lantern system can we mine radioactive ore quickly?",
    "well_go_get_them_now": "Understood, Laleel -- we're dropping landers for radioactives now.",
    "we_will_transfer_now": "Transferring the radioactive ore to the Lantern's cores now.",
    "what_will_you_give_us": "Once we stabilize the Lantern, what support can you offer the Vanguard?",
    "before_radios_we_need_info": "Before we start mining, tell me exactly where the storm threw us.",
    "no_but_well_help": "This is the Precursor flagship <% state.sis.getShipName() %> -- and we're here to help!",
    "yes_this_is_supply_ship": "Consider us your emergency relief crew, Laleel -- what do you need?",
    "what_slave_planet": "Hold on -- forty thousand light-years from Sol?! What happened to the Pale Door?",
    "i_lied": "All right, we're not an official Arilou supply ship -- just stranded humans trying to get home.",
    "plumb_out": "Bad news -- our holds are empty of radioactives right now.",
    "we_are_vindicator": (
        "I am Captain <% state.sis.getCaptainName() %> of the <% state.sis.getShipName() %> -- "
        "we answered your summons after our voyage from <% comm.getStarName(\"Vela\", \"start colony\") %>."
    ),
    "first_give_info": "I need a full briefing on the Pale Drift first, Laleel.",
    "we_must_go_now": "We're undocking now -- we'll check back in shortly.",
    "where_can_i_get_radios": "Which world in this system holds radioactive veins?",
    "ok_i_will_get_radios": "Copy that -- heading to the inner planet for radioactives now.",
    "whats_this_starbase": "What is this Waystation -- and who else came through the Pale Door with us?",
    "what_about_earth": "Wait -- why did the Arilou really bring humanity through the Pale Door?",
    "where_are_urquan": "Where do we even start looking for a way to seal the Bleed and get home?",
    "our_mission_was_secret": "Our link to the Precursor flagship was never ordinary, Laleel.",
    "we_are_here_to_help": "We brought our Precursor flagship to seal the Bleed and reopen the Long Door Home.",
    "tell_me_about_base": "What are you picking up from Lantern Tether?",
    "we_will_take_care_of_base": "We'll fly out to Lantern Tether and check the relay now.",
    "tell_me_again": "Remind me what we're looking for on Lantern Tether.",
    "base_was_abandoned": "Just our automated Rift Relay humming green -- no hostiles on the Tether.",
    "we_fought_them": "We swept the Tether perimeter and cleared the threat, Laleel!",
    "oh_yes_big_fight": "Oh, plenty of sparks out there -- nothing the Vanguard couldn't handle.",
    "i_lied_it_was_abandoned": "Okay, truth: it was just an automated beacon and a panicked Spathi stowaway.",
    "i_cant_talk_about_it": "Let's just say the Pale Drift is weirder than we expected and leave it there.",
    "i_lost_my_lander": "We lost our planetary lander out in the Drift -- can the Lantern fabricate another?",
    "i_lost_another_lander": "Er... we lost another lander, Laleel. Can you spare one more?",
    "need_fuel_mercury": "We're running too dry on fuel to reach the inner planet -- spare a splash?",
    "need_fuel_luna": "We need a few units of fuel to swing out to Lantern Tether.",
    "need_fuel_again": "Fuel burns fast in the Pale Drift -- could you top us up once more?",
    "what_was_red_thing": "Laleel, what was that fast crimson probe orbiting Lantern Prime?",
    "it_went_away": "It broadcast a Third Doctrine quarantine warning and jumped to HyperSpace.",
    "we_destroyed_it": "Don't worry -- we intercepted and destroyed the probe before it jumped!",
    "what_probe": "Never mind -- must have been a QuasiSpace sensor ghost.",
    "take_care_of_base_again": "Heading back out to secure the Tether perimeter now, Laleel.",
}
