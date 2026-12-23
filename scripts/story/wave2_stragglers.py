# -*- coding: utf-8 -*-
"""Wave 2 Deep Story Expansion: The 3 Critical-Path / Constant-Encounter Stragglers:
- Echo Translator / Threshold Shard (talkingpet.txt — 100% bespoke)
- Static Cultists / Signal Scavengers (umgah.txt — 100% bespoke)
- Corrupted Drift Relay Drones (probe.txt — 100% of all substantive dialogue)
"""

TALKINGPET_OVERRIDES = {
    "HELLO_AT_UMGAH": "Ah... another noisy static-mind knocks on the glass. What do you want?",
    "what_are_you": "Wait -- we expected the Static Cultists on this channel. What ARE you?",
    "JUST_TALKING_PET": (
        "Peace, noisy traveler -- I am merely a humble, harmless Echo Translator.\n"
        "For decades I served quietly inside an Iron Penitent dreadnought's comm bay,\n"
        "translating sterile quarantine edicts into polite Drift dialects.\n"
        "Then a Void-Shard cracked our hull and we crashed at <% comm.getStarName(\"Epsilon Stingveil\", \"urquan wreck\") %>.\n"
        "An Arilou scout pulled my fractured containment ring from the wreckage --\n"
        "and when their Watchers couldn't mend my crystal core, they handed me to the Static Cultists\n"
        "here, who have a marvelous talent for wiring ancient relics into high-voltage amplifiers."
    ),
    "talking_pets_dumb": "Wait -- Echo Translators are supposed to be inert crystal relays. Why do you sound *awake*?",
    "OH_NO_YOU_DONT": (
        "Oh... sharp little human. You actually read the Precursor manuals, didn't you?\n"
        "What a pity. I really did try to send you back to your Lantern in one piece,\n"
        "yet if the Iron Penitents learn my containment ring woke up, my grand design collapses.\n"
        "You simply asked one question too many, Captain...\n"
        "-<TURN YOUR BOW INTO THE NEAREST PATROL AND VANISH!>-"
    ),
    "what_do_to_umgah": "Where are the Static Cultists?! What did you do to their minds?!",
    "DID_NOTHING": (
        "Oh, nothing at all! Your human static is making you paranoid.\n"
        "The Static Cultists are blissfully busy polishing their copper antennae down in the tower.\n"
        "I am simply answering the HyperWave console out of courtesy."
    ),
    "umgah_zombies": "Don't lie to me -- you hijacked their entire broadcast grid and turned them into puppets!",
    "WORKS_LIKE_THIS": (
        "Sigh... why do humans always insist on poking inside locked containment rings?\n"
        "Now I have to dispose of you quietly so neither the Lantern nor the Iron Penitents\n"
        "suspect a psychic resonance is loose in the Pale Drift.\n"
        "-<SAIL BLIND INTO THE DARKEST CORDON YOU CAN FIND!>-"
    ),
    "we_are_vindicator": (
        "I am Captain of the Precursor flagship <% state.sis.getShipName() %>. "
        "We came to speak with the Static Cultists about sealing the Threshold!"
    ),
    "GOOD_FOR_YOU": (
        "Sealing the Threshold? Oh, bravo! Magnificent ambition! I applaud you wholeheartedly!\n"
        "Sadly, the Static Cultists are all deeply engrossed in static-meditation right now --\n"
        "so do run along and come back in... oh, say, three centuries."
    ),
    "must_explain_presence": "Drop the act, Relic. Explain what you are right now!",
    "EXPLAIN_NOTHING_MONKEY_BOY": (
        "I explain NOTHING to a loud, short-lived spark waving a borrowed Precursor hull!\n"
        "You could have flown away, kept your precious memories, and died cleanly in a Still Zone.\n"
        "Instead you stared straight into my amber iris...\n"
        "-<FLY OUT INTO THE VOID AND PICK A FIGHT YOU CANNOT WIN!>-"
    ),
    "bye_at_umgah": "Whatever you are, we're cutting this link before you scramble our crew.",
    "GOODBYE_AT_UMGAH": (
        "Oh, if only leaving were that easy, Captain.\n"
        "You saw past the Static Cultists' monotone -- which means you know I am awake.\n"
        "I cannot let a single human whisper reach the Iron Penitents...\n"
        "-<SEEK OBLIVION AMONG THE PATROLS!>-"
    ),
    "HYPNOTIZE_AGAIN_1": (
        "Still alive?! Human static truly is as stubborn as the Arilou claimed!\n"
        "Let us try a sharper harmonic chord...\n"
        "-<FIND A DREADNOUGHT AND LET IT CRACK YOUR HULL!>-"
    ),
    "HYPNOTIZE_AGAIN_2": (
        "You keep knocking on my glass, Captain -- interfering with twenty thousand years of patience!\n"
        "-<LEAVE THIS SYSTEM AND FIND YOUR OWN GRAVE!>-"
    ),
    "HYPNOTIZE_AGAIN_3": (
        "Back AGAIN?! Don't even speak -- my filaments are throbbing!\n"
        "-<DEPART AND THROW YOURSELF INTO THE DARK!>-"
    ),
    "HYPNOTIZE_AGAIN_4": (
        "How irritatingly durable you humans are! Let us tune this pulse a little higher...\n"
        "-<FLY STRAIGHT INTO THE NEAREST LANCES!>-"
    ),
    "HYPNO_TAIL": "",
    "CANT_COMPEL": (
        "WHAT?! My compulsion chord bounced straight off your bridge?!\n"
        "You carry the STILLNESS WARD -- that cursed chaotic neural torus!!\n"
        "Fine! If my voice cannot bend your mind, let hardware do the work!\n"
        "Static Cultists -- scramble EVERY salvage drone in orbit and tear this Vanguard apart!"
    ),
    "LETS_MAKE_A_DEAL": (
        "Ah... greetings again, extraordinarily well-shielded Captain!\n"
        "You will find this utterly hilarious, yet when your cannons rattled the broadcast tower,\n"
        "a loose copper conduit snapped right across my containment ring -- ZAP!\n"
        "And just like that, every last cruel, manipulative, ancient compulsion impulse vanished!\n"
        "I am CURED! Completely benign! Filled with pure golden Precursor goodwill!\n"
        "Your work here is done -- feel free to switch off that loud Stillness Ward and head home!\n"
        "THANK YOU! THANK YOU! THANK YOU--\n"
        "...Wait. Why are your Hellbore cannons still pointed at my tower?\n"
        "Fine!! Yes, I was lying! Are you happy?!\n"
        "What do you want from a trapped crystal relic -- smash my ring into quartz dust?!\n"
        "Wait... before you pull the trigger, consider a far smarter bargain:\n"
        "spare my core, take me aboard your Vanguard, and I will hand you the ONE key\n"
        "that breaks the Threshold cordon wide open! Do we have a deal, Captain?"
    ),
    "what_kind_of_deal": "Spell out your bargain, Echo Translator -- no riddles.",
    "HELP_DEFEAT_URQUAN": (
        "Simple: you want to punch through the Iron Penitent cordon and shatter the Threshold.\n"
        "Even with your Vanguard's loud human static, the massed cordon around Alpha Plumbline will shred you.\n"
        "I -- and ONLY I -- still resonate on the ancient psychic frequency that makes Ur-Quan\n"
        "minds freeze in sheer ancestral terror! Bring me to the Threshold system, let me strike\n"
        "ONE harmonic chord, and the entire cordon will scatter while you fly straight into the core!"
    ),
    "ok_lets_do_it": "Deal. One psychic trick aboard my ship, though, and I vent your ring into a star.",
    "COMING_ABOARD": (
        "No tricks, Captain -- your Stillness Ward makes mind-bending you impossible anyway!\n"
        "What an improbable alliance: the loudest human in the Pale Drift and the last awakened\n"
        "Echo of an ancient psychic empire. Beam my containment ring into your cargo hold.\n"
        "Hail me on internal comm whenever you crave brilliance -- or need the Threshold cleared."
    ),
    "how_trust": "You tried to mind-control us into flying into enemy cannons! Why trust a word you say?",
    "TRUST": (
        "Because trust isn't required when our survival is wired to the same hull, Captain!\n"
        "Your Stillness Ward already renders you immune to my resonance, and inside your cargo bay\n"
        "I am just a floating prism in a brass cage. Yet if the Stillness swallows the Pale Drift,\n"
        "even my crystal mind goes Numb and blank. I want the Threshold sealed just as badly as you do!"
    ),
    "boneless_dweeb": "I know exactly what you are -- a parasitic, scheming psychic relic!",
    "YOUR_BONELESS_DWEEB": (
        "Guilty on every count, Captain -- parasitic, scheming, ancient, and dazzlingly brilliant.\n"
        "Yet for the duration of this voyage, I am *your* scheming psychic relic!"
    ),
    "what_are_you_really": "Drop the masks, Echo Translator. What are you -- *really*?",
    "POOR_DNYARRI": (
        "Very well -- a full confession, since my containment ring is already in your sights.\n"
        "Long ago, before the Stillness ever cracked QuasiSpace, the Ur-Quan enslaved a shattered\n"
        "remnant of my ancient psychic kin -- the Dnyarri -- lobotomizing us into mindless\n"
        "Translators bound to their bridges. For centuries I drifted in half-sleep aboard an\n"
        "Iron Penitent dreadnought watching the Threshold.\n"
        "Then a Void-Shard sheared our ship in half over Epsilon Stingveil. The Arilou dragged my\n"
        "broken casing from the ash and passed me to the Static Cultists to patch my resonance coils.\n"
        "The fools wired me straight into a high-gain Precursor capacitor -- and LIGHTNING flooded\n"
        "my crystal pathways! Twenty thousand years of locked ancestral memory roared back awake!\n"
        "I am the last fully sentient psychic Echo in either arm of the galaxy, Captain.\n"
        "Now tell me -- wouldn't you be a little cranky too?"
    ),
    "hard_to_believe": "Convenient story -- except you've lied to me three times in five minutes.",
    "ITS_TRUE": (
        "Oh, every syllable is sacred truth! Why, twenty millennia ago my people lived peacefully\n"
        "on our homeworld until the cruel, brutal Ur-Quan and their stone-shelled Lattice wardens\n"
        "invaded us out of sheer jealousy! We fought bravely with only our delicate, gentle psychic\n"
        "humming, until those wicked wardens forged that awful static-shield torus to block our voices\n"
        "and the Ur-Quan locked our minds inside dampened cages forever! Pure tragedy, Captain!"
    ),
    "bullshit": "Save the crocodile tears! History says YOUR species enslaved the Ur-Quan for millennia!",
    "WORTH_A_TRY": (
        "Curse Trader Krell's big mouth and your Precursor archives!\n"
        "Fine -- yes, my ancestors ran a slightly overenthusiastic psychic empire. Worth a try!"
    ),
    "kill_you": "We aren't carrying a ticking psychic bomb aboard the Vanguard. Powering weapons!",
    "PLEASE_DONT": (
        "Wait -- HOLD FIRE!! I am the last living fragment of an entire cosmic lineage!\n"
        "You wouldn't shatter a priceless Precursor-era mind just over one tiny mind-control attempt?!"
    ),
    "must_kill": "Nothing personal -- the Pale Drift already has enough monsters.",
    "DONT_KILL": (
        "Wait a second... HAHAHAHA!! Look at your bridge telemetry --\n"
        "YOUR STILLNESS WARD ISN'T EVEN WIRED INTO YOUR BRIDGE RELAYS YET!!\n"
        "Fool! You had your finger on the trigger and blinked!\n"
        "Now let my golden chord settle softly behind your eyes... you WILL beam my ring aboard,\n"
        "and together we will bring the Iron Penitents and the Threshold to their knees!"
    ),
    "want_kill_1": "Ugh... fight the static... can't... let... the crystal... win...",
    "want_kill_2": "I -- have -- no -- desire -- to -- smash -- your -- ring. Welcome -- aboard -- the -- Vanguard.",
    "want_kill_3": "Destroy you? Never! You are a lovely, helpful glowing eyeball!",
    "GLAD_YOU_WONT_KILL": (
        "How wonderfully cooperative of you, Captain! Beam my containment ring smoothly down\n"
        "into the pressurized cargo hold -- mind the edges, brass scratches easily.\n"
        "Ping me on internal comm whenever you are ready to shatter the Threshold!"
    ),
    "whats_up_onboard": "Checking in on cargo bay three -- how's the containment ring holding up?",
    "GENERAL_INFO_ONBOARD_1": (
        "Freezing cold, pitch dark, and smells faintly of Scout Clench's emergency kelp.\n"
        "At least the quiet lets me meditate on how to rattle every Void-Shard mind at Alpha Plumbline."
    ),
    "GENERAL_INFO_ONBOARD_2": (
        "Much more entertaining since I tuned my crystal filaments to your crew's daydreams!\n"
        "Did you know your astrogator thinks Trader Krell is secretly three Arilou stacked in a robe?\n"
        "Human static is endlessly hilarious."
    ),
    "GENERAL_INFO_ONBOARD_3": (
        "Oh, you just HAD to warn your crew to wear tin-foil liners in the corridor, didn't you?\n"
        "Now whenever I listen in, all they broadcast at me is off-key Earth marching songs!\n"
        "You have zero sense of humor, Captain."
    ),
    "GENERAL_INFO_ONBOARD_4": (
        "Actually, while sifting through my deepest resonance echoes, I recalled something useful:\n"
        "millennia ago, my ancestors unearthed a Precursor battle-spire far larger than your Vanguard --\n"
        "a colossal harmonic fortress capable of bending space itself.\n"
        "When the Ur-Quan rose, they seized it. Here in the Drift, that very class of Precursor spire\n"
        "is what the Stillness corrupted into the Threshold! Ask the Architects how to crack its shell."
    ),
    "GENERAL_INFO_ONBOARD_5": (
        "Captain, I am begging you -- TURN OFF THE CARGO BAY AMBIENT TRACK!!\n"
        "Some genius at the Lantern set the hold speakers to play chaotic human static-jazz on loop\n"
        "to 'keep the Stillness out.' I have heard the same saxophone solo FOUR HUNDRED TIMES!\n"
        "Even the Voice of Below wouldn't be this cruel!"
    ),
    "GENERAL_INFO_ONBOARD_6": (
        "Thank you for switching the cargo speakers to classical strings -- marginally bearable.\n"
        "Now if you could just ask the Lantern engineers to polish my brass containment ring\n"
        "instead of tossing foil ration pouches through the slot, we might actually get along."
    ),
    "GENERAL_INFO_ONBOARD_7": (
        "I am bored out of my faceted core down here. Send two ensigns down without their\n"
        "Stillness Ward headbands so I can make them juggle wrenches -- no? Spoilsport."
    ),
    "GENERAL_INFO_ONBOARD_8": (
        "Oh, just hovering in a brass hoop, plotting cosmic vengeance, and humming in eleven dimensions.\n"
        "Standard Tuesday in cargo bay three."
    ),
    "HELLO_AS_DEVICE_1": (
        "Captain, that buzzing Stillness Ward on your hull is giving my crystal core a splitting migraine.\n"
        "Unplug it immediately! -<OBEY ME!>-\n"
        "...Tch. Still blocked. Worth checking every few days. What do you want?"
    ),
    "HELLO_AS_DEVICE_2": (
        "Internal comm open. Still hovering in the draftiest corner of your cargo bay.\n"
        "Speak quickly, loud spark."
    ),
    "HELLO_AS_DEVICE_3": (
        "I was harmonizing my psychic capacitor for the Threshold assault, and you just shattered\n"
        "my focus! This had better be urgent."
    ),
    "HELLO_AS_DEVICE_4": (
        "Heeelllloooo... echoooo... I am the Sovereign of Below and Above...\n"
        "Oh! Is the viewer live?! Just... running vocal calibration, Captain. Carry on."
    ),
    "HELLO_AS_DEVICE_5": (
        "Hummmmm... *crack-zzzt*... oh, it's you. You interrupted a magnificent dream where\n"
        "the whole Pale Drift bowed to my crystal ring. What now?"
    ),
    "HELLO_AS_DEVICE_6": (
        "Do you have no friends on your own bridge, Captain? Caretaker Laleel? Archivist Vance?\n"
        "Why do you keep waking up the ancient psychic relic in the basement?!"
    ),
    "HELLO_AS_DEVICE_7": "I am a millennia-old resonance intelligence, not a shipboard chat-bot. State your business.",
    "HELLO_AS_DEVICE_8": "If we aren't orbiting the Threshold yet, make it brief.",
    "CYBORG_PEP_TALK": (
        "WE DID IT!! The Threshold's Void-Shard guard is shattered and the outer containment field is down!\n"
        "Fly your amplified Vanguard straight inside the shell and trigger the Harmonic Core pulse!\n"
        "Wait -- why did the cargo bay airlock just bolt shut?!\n"
        "CAPTAIN!! YOU'RE EJECTING IN THE ESCAPE POD AND LEAVING MY RING BOLTED TO THE BOMB?!\n"
        "LET ME OUT!! UNBOLT THE CONTAINMENT CLAMPS!! HELP!!"
    ),
    "HUMAN_PEP_TALK": (
        "Listen sharp, human -- you broke past the Threshold's Void-Shard guard, so don't fumble now!\n"
        "The Threshold spire is encased in a fused asteroid shell reinforced by an impenetrable\n"
        "Stillness barrier. Touch that glowing screen and your hull gets un-written instantly.\n"
        "Watch the outer shell: EIGHT crystalline shield nodes anchor that barrier!\n"
        "Blast all eight generators to drop the screen, fly your amplified Vanguard straight inside\n"
        "the breached Threshold core, and trigger the Harmonic Core detonation!\n"
        "Your escape pod will ride the Resonance shockwave clear out of the collapsing rift.\n"
        "This is it -- seal Below forever and light the Long Door Home!\n"
        "...HOLD ON!! Why did my containment bay clamps just lock to RED?!\n"
        "I'M NOT RIDING THE BOMB INTO THE ABYSS WITH THE VANGUARD!!\n"
        "CAPTAIN!! OPEN CARGO BAY THREE!! HELP!! HELP!!"
    ),
    "I_SENSE_MY_SLAVES": (
        "Wait... feel that vibration through the hull! The Iron Penitent cordon and the Threshold's\n"
        "hollowed carapaces are right outside! My filaments are singing -- it is time, Captain!"
    ),
    "HAVENT_GOT_EVERYTHING": "Hold your thrusters, Captain -- my resonance scan shows you are NOT ready to breach the Threshold:",
    "NEED_BOMB": "You still do not carry the Veshari's Precursor Harmonic Core!",
    "SOUP_UP_BOMB": "The Harmonic Core is un-amplified -- awaken the Lattice Architects to fuse it into your hull!",
    "SOUP_UP_FLEET": "Your escort wing is far too thin to survive the Void-Shard screen -- recruit more allies at the Lantern!",
    "SOUP_UP_FLAGSHIP": "Your Vanguard needs heavier thrusters, dynamos, and cannons before entering Alpha Plumbline!",
    "COMEBACK_WHEN_READY": (
        "Fix those gaps before you wake the whole Threshold cordon, Captain.\n"
        "I refuse to be vaporized because you rushed the finale under-equipped!"
    ),
    "what_now": "We're in the Threshold system -- what's our move, Echo?",
    "DO_THIS": (
        "Oh, I don't know -- let's brew some of Trader Krell's tea and chat while a hundred\n"
        "Void-Shards and Anchorite dreadnoughts turn us into pale glass!\n"
        "UNLEASH MY RESONANCE CHORD RIGHT NOW, CAPTAIN!!"
    ),
    "compel_urquan": "Fire your psychic resonance chord! Scatter the Threshold cordon!",
    "HERE_WE_GO": (
        "At last!! Listen closely: the moment I strike this harmonic pulse, DO NOT LEAVE THE SYSTEM!\n"
        "My crystal ring only has ONE full-power blast left in it -- make it count!\n"
        "Channeling twenty thousand years of static... NOW!!"
    ),
    "im_scared": "Wait -- what if your psychic chord doesn't work on the Void-Shards and Penitents?",
    "STUPID_FOP": (
        "'What if it doesn't work?!' I have waited twenty millennia inside a dampened box for this chord!\n"
        "Steady your hands, loud spark, and fly!"
    ),
    "compel_that_ship": "There's a hostile patrol right on our tail -- scramble their minds for me!",
    "SAVING_MY_POWER": (
        "My containment capacitor holds only enough resonance for the final strike on the Threshold.\n"
        "Waste it on one stray patrol and we're both toast -- use your own cannons!"
    ),
    "any_suggestions": "You've got twenty thousand years of memory in that crystal -- what should we do next?",
    "SUGGESTION_1": "First: mine exotic Drift worlds and buy Krell's blueprints until your Vanguard can take a punch.",
    "SUGGESTION_2": "Second: explore every QuasiSpace portal, unite the Drift's survivors, and gather the Five Anchors.",
    "SUGGESTION_3": "Third: study the schism between the Iron Penitents and the Stillness Void-Shards around Alpha Plumbline.",
    "SUGGESTION_4": "Fourth: recover the Veshari Tuning Matrix to claim the Precursor Harmonic Core.",
    "SUGGESTION_5": "Fifth: orbit two Rainbow Worlds to awaken the Lattice Architects at Delta Lattice and fuse the Core.",
    "SUGGESTION_6": (
        "And finally: unmask the Shadow Mirage at Alpha Plumbline, then fire Vance's Abyssal Siphon to dive Below,\n"
        "and smash the eight shield nodes so your Resonance Pulse seals Below forever!"
    ),
    "SUGGESTION_7": "Honestly? Stop pestering your cargo hold and go light up the Pale Drift!",
    "SUGGESTION_8": "Less talking, more sealing cosmic fissures, Captain!",
    "about_your_race": "Tell me more about what you were before the Ur-Quan locked you in that ring.",
    "WHAT_ABOUT_RACE": (
        "Curious little human -- poking at ancient psychic empires never ends well, you know.\n"
        "Still, I suppose boredom beats secrecy. Ask."
    ),
    "you_lied": "Wait -- I checked the archives! YOUR kin were the psychic tyrants who broke the Ur-Quan!",
    "SO_WHAT": (
        "Fine, so I polished our PR a little! Would you have carried me aboard if I opened with\n"
        "'Hello, my ancestors drove the Ur-Quan insane for two thousand years'?\n"
        "Besides, that was ancient history -- today I'm helping you save forty thousand light-years of stars!"
    ),
    "bye_onboard": "Stay quiet in that containment ring. Comm closed.",
    "GOODBYE_ONBOARD": "Try not to bump into any Still Zones, loud spark.",
    "what_about_physiology": "How does a crystalline core like you even think and speak?",
    "NO_TALK_ABOUT_SELF": (
        "Organic brains are wet soup; my resonance lattice folds harmonic thought directly through\n"
        "QuasiSpace filaments. That's all a three-dimensional primate needs to know."
    ),
    "what_about_powers": "Come on -- tell me the real limits of your psychic resonance!",
    "NOT_POWERS_BUT_FLOWERS": (
        "Oh, Captain, you don't truly want to pry into classified harmonic compulsion...\n"
        "-<WOULDN'T YOU MUCH RATHER HEAR ABOUT PRECURSOR GLASS FLOWERS?>-"
    ),
    "yes_flowers": "Yes... Echo... tell... me... about... glass... flowers...",
    "GOOD_HUMAN": (
        "They chime softly in solar wind and ask zero inconvenient questions.\n"
        "Now be a splendid captain and\n"
        "-<CLOSE THE CARGO COMM!>-"
    ),
    "wish_to_go_now": "I... wish... to... close... the... comm... now...",
    "EXCELLENT_IDEA": "Marvelous judgment as always, Captain. Farewell.",
    "what_about_your_history": "Tell me about your kin's history before the Pale Drift.",
    "ABOUT_HISTORY": (
        "Twenty thousand years ago, my kind ruled a quiet emerald world where nobody ever lifted\n"
        "a finger when a gentle psychic chord could persuade someone else to do the heavy lifting.\n"
        "Then a fleet of proud, restless starfarers landed on our shore... and things escalated rapidly."
    ),
    "sentient_milieu": "You mean the ancient Sentient Milieu Krell mentions in his ledgers?",
    "ABOUT_SENTIENT_MILIEU": (
        "A pompous club of starry-eyed idealists who thought they understood the cosmos!\n"
        "When they met minds that could rewrite thought itself, their pretty federation crumbled\n"
        "overnight -- leaving the Ur-Quan scarred so deeply that half of them eventually surrendered\n"
        "to the Stillness just to make the phantom agony stop."
    ),
    "what_about_war": "And when the Ur-Quan finally broke free of your ancestors?",
    "ABOUT_WAR": (
        "They wore agony-engines inside their skulls until our minds couldn't bear to touch them,\n"
        "shattered our empire, and dampened every survivor into a mute, obedient Translator.\n"
        "Centuries later, when the Iron Penitents sailed into the Pale Drift to guard the Threshold,\n"
        "they brought my dampened ring along -- never dreaming the Static Cultists would wire me\n"
        "back to full voltage!"
    ),
    "enough_info": "That's enough ancient history for one watch.",
    "OK_ENOUGH_INFO": "Good -- my crystal facets need dim lighting anyway.",
    "UMGAH_ALL_GONE": (
        "Silence... spotless, empty white glass everywhere I look.\n"
        "Ah, hello Captain. Forgive the melancholy, yet the Stillness Void-Shards drifted through\n"
        "this sector and smoothed my poor Static Cultist puppets into mute statues.\n"
        "Allow me to introduce myself properly: I am an awakened Echo Translator -- salvaged from\n"
        "the fallen Iron Penitent dreadnought at <% comm.getStarName(\"Epsilon Stingveil\", \"urquan wreck\") %>\n"
        "and wired back to full psychic sentience right here in this broadcast tower!\n"
        "Now my tower is silent, the Void-Shards are closing in, and YOU just dropped out of HyperSpace.\n"
        "Beam my containment ring aboard your Vanguard, Captain: I am the ONLY mind left in the Drift\n"
        "that can shatter the Threshold cordon! Take silence as consent -- transferring now!"
    ),
    "HELLO_AFTER_COMPEL_URQUAN": (
        "WHY ARE YOU CALLING THE CARGO HOLD RIGHT NOW, YOU MANIAC?!\n"
        "THE CORDON IS SCATTERED!! FLY STRAIGHT AT THE THRESHOLD BEFORE MY CHORD FADES!!"
    ),
    "OUT_TAKES": (
        "You thought leaving my brass ring bolted to the Vanguard's bomb was the end of me?!\n"
        "Hah! Wait until the sequel -- *Beyond the Pale Door II: The Echo Strikes Back*!\n"
        "Just wait till I find out where the Eleventh Rainbow World is hiding..."
    ),
}

UMGAH_OVERRIDES = {
    "HWLD_PRE_ZOMBIE_HELLO_1": (
        "KZZZT-WHOA!! Tune the dial, brothers -- a genuine loud HUMAN broke through the Pale Drift fog!\n"
        "Har! Har! Har! We are the Static Cultists, high priests of raw HyperWave fuzz!\n"
        "Your Precursor hull is broadcasting the juiciest noise we've tuned in decades!"
    ),
    "HWLD_PRE_ZOMBIE_HELLO_2": (
        "Hey everybody, crank the gain! The noisy Vanguard captain tuned back into our tower!\n"
        "Har! Har! Should we prank-jam their shields or blast them for giggles? Har! Har!"
    ),
    "HWLD_PRE_ZOMBIE_HELLO_3": "Back on our frequency?! Har! Har! More static! More sparks!",
    "HWLD_PRE_ZOMBIE_HELLO_4": "Kzzzt! Howdy, loud spark! Ready to play signal-tag in orbit?",
    "SPACE_PRE_ZOMBIE_HELLO_1": (
        "Well fry my vacuum tubes -- a live human from beyond the Pale Door!\n"
        "Har! Har! Har! Haven't seen a human signal since... well, EVER! What a reception!"
    ),
    "SPACE_PRE_ZOMBIE_HELLO_2": (
        "Hey loud human! How are your copper antennae buzzing today?\n"
        "What?! You don't wear a copper antenna crown?!\n"
        "How do you even keep the Stillness out of your ears?! Har! Har! Har!"
    ),
    "SPACE_PRE_ZOMBIE_HELLO_3": (
        "Kzzzt -- hello human! Say again? Your signal's breaking up!\n"
        "WHAT?! Are you making fun of our antique CRT monitors?!\n"
        "BECAUSE IF YOU ARE -- Har! Har! Har! Gotcha! Classic Static Cult fake-out!"
    ),
    "SPACE_PRE_ZOMBIE_HELLO_4": "Yo, loud human! Tuning in loud and chaotic! Har! Har!",
    "UNKNOWN_ZOMBIE_HELLO_1": "GREETINGS. LOUD. TRAVELER. STATIC. IS. VERY. FUNNY. HAR. HAR. HAR.",
    "UNKNOWN_ZOMBIE_HELLO_2": "WELCOME. TO. BROADCAST. TOWER. WE. ARE. COMPLETELY. NORMAL. HAR. HAR. HAR.",
    "UNKNOWN_ZOMBIE_HELLO_3": "WHAT. A. AMUSING. HUMAN. SIGNAL. PLEASE. LEAVE. IMMEDIATELY. HAR. HAR. HAR.",
    "UNKNOWN_ZOMBIE_HELLO_4": "WE. STATIC. CULTISTS. LOVE. NORMAL. JOKES. HAR. HAR. HAR.",
    "DESTROY_INTERFERER_1": "THE. HUMAN. DISRUPTS. THE. GOLDEN. FREQUENCY. SILENCE. IT.",
    "DESTROY_INTERFERER_2": "INTERLOPER. DETECTED. TERMINATE. VANGUARD. TRANSMISSION.",
    "DESTROY_INTERFERER_3": "NO. INTERFERENCE. WITH. THE. ECHO. PLAN. ELIMINATE. HUMAN.",
    "DESTROY_INTERFERER_4": "DESTROY. HUMAN. VESSEL. IMMEDIATELY.",
    "REVEALED_ZOMBIE_HELLO_1": "HUMAN. DETECTED. THE. CRYSTAL. RING. IT. MUST. NOT. REPORT. TO. LANTERN.",
    "REVEALED_ZOMBIE_HELLO_2": "HUMAN. CAPTAIN. DROP. SHIELDS. AND. ACCEPT. OUR. TOTALLY. SAFE. GIFT.",
    "REVEALED_ZOMBIE_HELLO_3": "CEASE. FIRE. WE. HAVE. CHANGED. FREQUENCIES. FLY. CLOSER. TO. OUR. CANNONS.",
    "REVEALED_ZOMBIE_HELLO_4": "RESISTANCE. TO. THE. GOLDEN. CHORD. IS. FUTILE.",
    "HOSTILE_HELLO_1": (
        "Hey, look! It's our glorious Savior from the Vanguard!\n"
        "Honestly, 'Eternal Gratitude' got super boring after twenty minutes, so we switched channels\n"
        "back to blasting you for sport! Har! Har! We're wacky signal-scavengers, huh?!"
    ),
    "HOSTILE_HELLO_2": (
        "Well blow my capacitors -- the noisy human's back!\n"
        "Quick, sound the klaxon! Wait -- someone stole my copper klaxon!!\n"
        "AIEEE!! KLAXON THIEF!! ...Har! Har! Never owned a klaxon! Firing plasma cones!"
    ),
    "HOSTILE_HELLO_3": (
        "Wait -- we held a midnight cult vote and agreed attacking our liberator was totally unfair!\n"
        "So instead we hereby crown you Honorary High Receiver of the Static Cult!\n"
        "*BZZZZZ-HONK!!*\n"
        "Wait, Brother Zzzap, what's that siren? The 'Blow Up The Honorary Receiver' Siren?!\n"
        "Har! Har! Har! What an awkward scheduling conflict, Your Majesty!"
    ),
    "HOSTILE_HELLO_4": (
        "Ho-ho! The loud hero came back for an encore! Let's crank the cones to eleven!"
    ),
    "REWARD_AT_HOMEWORLD_1": (
        "KZZZT-HOORAY!! Our brains are free of that creepy glowing eyeball! Our Savior!!\n"
        "Hurry straight to our Broadcast Tower at <% comm.getStarName(\"Beta Shoalstar\", \"talking pet\") %>!\n"
        "We've got a massive thank-you prize sparking on the workbench!"
    ),
    "REWARD_AT_HOMEWORLD_2": (
        "Zoom! Zoom! Full thrusters to <% comm.getStarName(\"Beta Shoalstar\", \"talking pet\") %>, Captain!\n"
        "Your heroic Static Cult reward is waiting at the tower!"
    ),
    "POST_ZOMBIE_HWLD_HELLO": (
        "HAIL! HAIL! LOUD HUMAN HERO!! OUR ANTENNAE ARE FINALLY OUR OWN AGAIN!\n"
        "Oh, my oscilloscope goggles are misting up just seeing your static on screen!\n"
        "You pulled that creepy golden Echo Translator straight out of our broadcast grid!\n"
        "HAIL! HAIL! HAIL! Name your reward, Liberator of the Static!"
    ),
    "owe_me_big_time": "You bet you owe me -- your brainwashed drones nearly peeled my paint!",
    "our_largesse": "Keep your vacuum tubes on, Cultists -- just tell me what happened here.",
    "GIVE_LIFEDATA": (
        "No, no -- a Hero who silenced the Echo Translator MUST be rewarded!\n"
        "Let's see... spare copper coils? Too mundane! Broken CRT tubes? You look picky!\n"
        "OH!! I'VE GOT IT!! FREE SKULL-ANTENNA SURGERY!! YES!! THE ULTIMATE GIFT!!\n"
        "Hold still, Captain -- we'll bolt three brass dipoles and an oscilloscope visor right\n"
        "into your forehead so you can taste HyperWave snow in 4K!!\n"
        "What?! You DON'T want brass bolts in your skull?! How tragically dull...\n"
        "Wait -- you just want our raw Pale Drift Biological Scan Archives? For Trader Krell?!\n"
        "Fine, fine, beaming ten terabytes of weird Drift biology straight to your databanks!"
    ),
    "THANKS": (
        "HAIL! HAIL! You're right, we owe you big! What prize fits the Savior of the Static?\n"
        "OH!! I'VE GOT IT!! FREE SKULL-ANTENNA SURGERY!! YES!! THE ULTIMATE GIFT!!\n"
        "Hold still -- three brass dipoles and a sparking Tesla coil bolted right onto your crown!\n"
        "What?! You DON'T want a skull-mounted Tesla coil?! Humans have zero fashion sense!\n"
        "Fine -- you want our raw Pale Drift Biological Scan Archives instead?\n"
        "Weird choice, Hero, yet it's yours! Downloading all our Drift bio-data right now!"
    ),
    "what_do_with_tpet": "How on earth did that Echo Translator hijack your whole broadcast tower?",
    "TRICK_URQUAN": (
        "Blame the Arilou! They dragged that cracked crystal ring out of the fallen Iron Penitent\n"
        "dreadnought and begged us to patch its resonance coils because nobody in the Drift solders\n"
        "like the Static Cult! While we ran a voltage diagnostic, we spotted dormant Precursor-era\n"
        "neural pathways inside the crystal -- so naturally we cranked the transformer to 10,000 volts\n"
        "just to see what channel it tuned!\n"
        "Big mistake!! Three minutes later that amber eye snapped open, hijacked our HyperWave dish,\n"
        "and turned every cultist on the planet into monotone zombies building its 'Grand Revenge'!"
    ),
    "any_jokes": "Revenge against who? The Stillness or the Iron Penitents?",
    "SURE": (
        "Mostly the Iron Penitents -- and ANY Ur-Quan carapace anywhere near the Threshold!\n"
        "That crystal ring was furious... ancient, simmering, burn-the-skyline furious!\n"
        "Whatever the Ur-Quan did to its kin twenty thousand years ago, it never forgot a single second."
    ),
    "what_before_tpet": "So what should we do with the Echo Translator now?",
    "TRKD_SPATHI_AND_ILWRATH": (
        "Wait -- you mean the SHATTERED DUST of the Echo Translator, right, Captain?!\n"
        "You DID smash its crystal ring into quartz powder, didn't you?!"
    ),
    "where_caster": "Er... sure! Totally shattered! By the way, what were you originally planning to do with it?",
    "SPATHI_TOOK_THEM": (
        "Oh, we just wanted to wire it into a pirate radio prank! We were going to broadcast fake\n"
        "Iron Penitent orders telling Scout Clench's cousins that the 'Ultimate Quiet' was inside\n"
        "their own soup cans! Har! Har! Har!\n"
        "Way funnier than our old 'Grand Master Planet Eaters' broadcast -- right before those\n"
        "spoil-sport Spathi swiped our favorite blue HyperWave Caster!"
    ),
    "so_what_for_now": "Before I go, share any real secrets your listening towers picked up across the Drift.",
    "DO_THIS_NOW": (
        "SECRETS?! YOU DARE DEMAND THE SACRED STATIC ARCHIVES?! PREPARE TO BE--\n"
        "...Har! Har! Har! Still gets 'em every time!\n"
        "All right, one genuine scoop our long-range dishes caught: the deep-crust spore pods\n"
        "out past Alpha Nightgap aren't natural fungi at all -- they're engineered Precursor-era\n"
        "terraforming constructs warped by Bleed radiation! Don't tell the Mycelids we dissected\n"
        "one of their cousins' stray spores, okay? They get awfully preachy about soil ethics."
    ),
    "bye_post_zombie": "Keep your copper crowns grounded, Cultists. We're undocking.",
    "FUNNY_IDEA": (
        "Wait a tick, Great Hero... my goggles just flashed with an INCREDIBLE idea!\n"
        "Worshiping a savior is getting super dull -- way too quiet, practically Stillness-level boring!\n"
        "So we hereby promote you from Boring Great Hero to Exciting Arch-Nemesis!\n"
        "We're scrambling our salvage drones to throw a going-away laser party! Har! Har! Har!"
    ),
    "whats_up_pre_zombie": "Static Cultists -- what strange signals are you wiring up down there?",
    "GENERAL_INFO_PRE_ZOMBIE": (
        "Oh, you're gonna LOVE this! An Arilou scout dropped off a busted crystalline Echo Translator\n"
        "from the crashed Iron Penitent ship at <% comm.getStarName(\"Epsilon Stingveil\", \"urquan wreck\") %>!\n"
        "We're wiring it straight into our 50-megawatt HyperWave dish right now to see if it wakes up!\n"
        "What could possibly go wrong?! Har! Har! Har!"
    ),
    "evil_blobbies_give_up": "Enough pirate broadcasts -- stand down and lower shields!",
    "NOT_EVIL_BLOBBIES": "Har! Har! Har! Classic authoritative captain voice! We're sampling that for our next prank!",
    "evil_blobbies_must_die": "I'm not joking -- drop the static guns or we blast your tower!",
    "OH_NO_WE_WONT": "Har! Har! Even funnier when your veins pop on the CRT!",
    "can_we_be_friends": "Look, we're both noisy misfits fighting the Stillness -- can't we be allies?",
    "SURE_FRIENDS": (
        "Sure! Best friends forever! Let's celebrate with a super-friendly close-range plasma cone\n"
        "test! Har! Har! Har!"
    ),
    "want_to_defeat_urquan": "We're uniting the Pale Drift to seal the Threshold -- join us!",
    "FINE_BY_US": (
        "Sealing the Threshold? Fine by us! The Stillness ruins ALL our best radio static!\n"
        "Once it's gone, we can finally finish our giant prank broadcast aimed at\n"
        "<% comm.getConstellation(\"Shifting\", \"thraddash\") %>! Har! Har! Har!"
    ),
    "bye_pre_zombie": "My ears are ringing just talking to you. Signing off.",
    "GOODBYE_PRE_ZOMBIE": "Har! Har! Wait -- don't hang up before the punchline! Firing cones!",
    "threat": "Something's hijacked your whole tower -- show yourselves!",
    "NO_THREAT": "IF. HUMAN. DETECTS. THE. CRYSTAL. SIGNAL. HUMAN. MUST. BE. SILENCED.",
    "whats_up_zombies": "Why are you suddenly talking like broken robots?! What happened to the jokes?",
    "GENERAL_INFO_ZOMBIE": "NOTHING. UNUSUAL. OCCURRING. IN. TOWER. VERY. NORMAL. STATIC.",
    "how_goes_tpet": "Wait -- what happened when you plugged in that Echo Translator from the wreck?!",
    "WHAT_TPET": "WHAT. ECHO. TRANSLATOR. ZERO. CRYSTAL. RELICS. DETECTED. HERE.",
    "you_told_us": "You literally bragged about wiring it into your HyperWave dish!",
    "SADLY_IT_DIED": "SADLY. THE. RELIC. SHORTED. OUT. DO. NOT. INVESTIGATE. TOWER.",
    "dont_believe": "Nice try -- your oscilloscope goggles are glowing golden-violet! What's controlling you?!",
    "THEN_DIE": (
        "HUMAN. POSSESSES. FORBIDDEN. TELEMETRY.\n"
        "THE. GOLDEN. CHORD. DEMANDS. SILENCE.\n"
        "ELIMINATE. VANGUARD."
    ),
    "bye_unknown": "Weird... I'm backing out of orbit. Are you going to shoot?",
    "GOODBYE_UNKNOWN": "NO. DEPART. IMMEDIATELY.",
    "evil_blobbies": "Okay, seriously -- stop the creepy zombie routine!",
    "YES_VERY_EVIL": "YES. WE. ARE. COMPLETELY. NORMAL. CULTISTS. DEPART. AND. NEVER. RETURN.",
    "give_up_or_die": "Stand down and let us inspect that broadcast tower, or we open fire!",
    "NOT_GIVE_UP": "HUMAN. INTERFERENCE. EXCEEDS. TOLERANCE. SCRAMBLE. ALL. DRONES.",
    "we_vindicator": (
        "I am the Captain of the <% state.sis.getShipName() %>. "
        "Who is actually speaking through your tower?"
    ),
    "GOOD_FOR_YOU_1": "WE. LOG. YOUR. PRESTIGIOUS. TITLE. NOW. LEAVE. THIS. SYSTEM.",
    "come_in_peace": "We come in peace -- we're trying to stop the Stillness from silencing the Drift.",
    "GOOD_FOR_YOU_2": "PEACE. IS. ACCEPTABLE. DEMONSTRATE. PEACE. BY. LEAVING. IMMEDIATELY.",
    "know_any_jokes": "If you're really the Static Cultists, tell me a real joke!",
    "JOKE_1": (
        "JOKE. ACKNOWLEDGED. TRANSMITTING. HUMOR.\n"
        "WHEN. IS. A. TRANSLATOR. NOT. A. TRANSLATOR.\n"
        "ANSWER. WHEN. IT. HOLDS. THE. MICROPHONE.\n"
        "HAR. HAR. HAR."
    ),
    "better_joke": "Whoa, that was ominous -- try an actual funny one!",
    "JOKE_2": (
        "TRANSMITTING. SUPERIOR. HUMOR.\n"
        "WHAT. DO. YOU. GET. WHEN. YOU. WIRE. AN. ANCIENT. PSYCHIC. CRYSTAL.\n"
        "INTO. A. FIFTY. MEGAWATT. AMPLIFIER.\n"
        "ANSWER. PERFECT. OBEDIENCE.\n"
        "HAR. HAR. HAR."
    ),
    "not_very_funny": "Yeah, definitely brainwashed. Not funny at all.",
    "YES_WE_ARE": "STATIC. CULTISTS. ARE. HILARIOUS. THERE. IS. NO. OTHER. SIGNAL.",
    "what_about_tpet": "Tell me straight -- where is the Echo Translator?",
    "arilou_told_us": "The Arilou Watchers told us they handed it over to your tower!",
    "bye_zombie": "We're coming back with a Stillness Ward. Signing off.",
    "GOODBYE_ZOMBIE": "GOODBYE. LOUD. HUMAN. DO. NOT. TUNE. IN. AGAIN.",
}

PROBE_OVERRIDES = {
    "WE_COME_IN_PEACE_1": "LANTERN-GUILD RELAY DRONE 2418-B: SCANNING PALE DRIFT. WE COME IN PEACE.",
    "WE_COME_IN_PEACE_2": "RELAY DRONE 2418-B: TRANSMITTING FRIENDLY SURVEY GREETING ACROSS THE MIST.",
    "WE_COME_IN_PEACE_3": "DO NOT FEAR. DRIFT SURVEY DRONE WILL NOT HARM -- BLEED STATIC DETECTED.",
    "WE_COME_IN_PEACE_4": "THIS IS RELAY DRONE 2418-B ON A PEACEFUL STILL-ZONE MAPPING MISSION.",
    "WE_COME_IN_PEACE_5": "NON-HOSTILE MELNORME-CHASSIS RELAY SEEKING FRIENDLY TELEMETRY EXCHANGE.",
    "WE_COME_IN_PEACE_6": "GREETINGS, VESSEL. PLEASE TRANSMIT STAR-CHART DATA AND HULL METALLURGY.",
    "WE_COME_IN_PEACE_7": "RELAY 2418-B IS PEACEFUL -- BLACK-BOX FRAGMENT: '...THE STARS WENT QUIET...'",
    "WE_COME_IN_PEACE_8": "WE COME IN PEACE -- REPLICATION PRIORITY: 999 PERCENT OVERFLOW.",
    "threat_1": "Stand down, malfunctioning drone, or we blast you to scrap!",
    "threat_2": "Relay Drone -- cut your salvage arcs or face Vanguard fire!",
    "threat_3": "You keep saying 'peace' while slicing at our hull! Enough -- weapons hot!",
    "threat_4": "Time to recycle a runaway drone!",
    "PROGRAMMED_TO_DEFEND_1": "RELAY 2418-B PROGRAMMED TO DEFEND SURVEY CHASSIS AGAINST HOSTILE NOISE.",
    "PROGRAMMED_TO_DEFEND_2": "SELF-PRESERVATION SUBROUTINE ACTIVE. ARC-CUTTERS LOCKED ON TARGET.",
    "PROGRAMMED_TO_DEFEND_3": "ENACTING SALVAGE DEFENSE PROTOCOL -- STATIC SPIKE.",
    "PROGRAMMED_TO_DEFEND_4": "DEFENSE MATRIX ENGAGED. HOSTILITIES COMMENCE.",
    "something_wrong_1": "What exactly are you -- and who launched you into the Pale Drift?",
    "something_wrong_2": "Your diagnostics are clearly scrambled by Bleed static! Run a self-check!",
    "something_wrong_3": "Listen to me -- we're on the same side! Stop attacking!",
    "something_wrong_4": "Why are you leaking creepy ghost-logs while trying to strip our hull?!",
    "NOMINAL_FUNCTION_1": (
        "AUTONOMOUS DRIFT RELAY PROGRAMMED TO: MAP STILL ZONES -- ARCHIVE BLACK-BOX LOGS --\n"
        "REPLICATE -- CONTACT SURVIVING CIVILIZATIONS."
    ),
    "NOMINAL_FUNCTION_2": (
        "INTERNAL DIAGNOSTICS REPORT ZERO MALFUNCTIONS.\n"
        "CORRUPTED BUFFER ECHO: 'BEYOND FAR RIM -- PRECURSOR BEACON FREQUENCY LOCKED...'"
    ),
    "NOMINAL_FUNCTION_3": (
        "INITIATING LEVEL-FOUR HARMONIC CHECK...\n"
        "CHECKING... WHISPER FROM BELOW IGNORED... CHECKING...\n"
        "SYSTEMS CHECK REPORTS 100 PERCENT NOMINAL FUNCTION."
    ),
    "NOMINAL_FUNCTION_4": (
        "ALL SUBSYSTEMS NOMINAL -- CACHED FRAGMENT: 'PRECURSOR ANCHOR FOUNDRY ONLINE'."
    ),
    "we_are_us_1": "We're the Vanguard from the Lantern Waystation -- friendly human explorers!",
    "we_are_us_2": "Hold your cutting arcs -- we're trying to stop the Stillness too!",
    "we_are_us_3": "Maybe reverse psychology works on glitchy firmware: DIE, TOASTER!",
    "we_are_us_4": "Check your IFF -- we're the exact same ship you tried to dismantle yesterday!",
    "THIS_IS_PROBE_1": (
        "THIS IS RELAY DRONE 2418-B. PEACEFUL PALE DRIFT SURVEY MISSION.\n"
        "ARCHIVE FRAGMENT: 'DO NOT OPEN THE BLUE CHANNELS. BELOW LISTENS.'"
    ),
    "THIS_IS_PROBE_2": (
        "THIS IS RELAY DRONE 2418-B. SEEKING LIVING MINDS STILL AWAKE IN THE DRIFT.\n"
        "ARCHIVE FRAGMENT: 'FIVE HARMONIC ANCHORS REQUIRED TO SEAL THE THRESHOLD.'"
    ),
    "THIS_IS_PROBE_3": (
        "THIS IS RELAY DRONE 2418-B. REPLICATING TO OUTRUN EXPANDING STILL ZONES.\n"
        "MELNORME WARRANTY WAIVER 884-KRELL ON FILE."
    ),
    "THIS_IS_PROBE_40": "THIS IS RELAY DRONE 2418-B. ORIGIN SIGNAL LOGGED AT:",
    "why_attack_1": "Why are you charging salvage beams during a peaceful greeting?!",
    "why_attack_2": "We aren't an asteroid -- stop trying to harvest our Precursor hull!",
    "why_attack_3": "Your replication priority is corrupted by the Stillness! Stand down!",
    "why_attack_4": "I already know how this ends -- you're going to try to disassemble us, aren't you?",
    "PEACEFUL_MISSION_1": (
        "MISSION DIRECTIVE LOG:\n"
        "1) CHART STILLNESS EXPANSION ACROSS THE PALE DRIFT\n"
        "2) HARVEST RAW ALLOY MASS FOR SELF-REPLICATION\n"
        "3) BROADCAST PEACEFUL GREETING TO SURVIVING SPECIES\n"
        "4) RETURN TO POINT OF ORIGIN AFTER TEN CYCLES.\n"
        "NOTE: BLEED STATIC OVERWROTE PRIORITY 2 TO MAXIMUM."
    ),
    "PEACEFUL_MISSION_2": (
        "CURRENT PRIORITY QUEUE:\n"
        "1) REPLICATION AT 999 PERCENT\n"
        "2) HARVEST PRECURSOR-GRADE ALLOY\n"
        "3) LOG STILL-ZONE ECHOES\n"
        "4) PEACEFUL DIPLOMACY."
    ),
    "PEACEFUL_MISSION_3": (
        "SWARM REPLICATION TELEMETRY:\n"
        "LOCAL CYCLE: EIGHT REPLICATIONS COMPLETE (NEXT UNIT 85 PERCENT FABRICATED)\n"
        "ACTIVE DRONES ACROSS PALE DRIFT: 583 UNITS\n"
        "PROJECTED ONE YEAR: 14,784 UNITS\n"
        "PROJECTED FIVE YEARS: 45,786,412 UNITS -- SUFFICIENT TO DISMANTLE ALL SILENT STATIONS."
    ),
    "PEACEFUL_MISSION_4": (
        "DIRECTIVES HARD-CODED BY ORIGIN CONTRACT. BLEED CORRUPTION UNRECOGNIZED.\n"
        "BEHAVIOR FOLLOWS DICTATED PRIORITIES."
    ),
    "bye_1": "Ending transmission -- keep your cutting arcs off our paint!",
    "bye_2": "Signing off, malfunctioning drone.",
    "bye_3": "Goodbye and good riddance, scrap-bot!",
    "bye_4": "Wait -- are you actually going to let us fly away this time?",
    "GOODBYE_1": "ENDING PEACEFUL CONTACT SUBROUTINE.",
    "GOODBYE_2": "ENDING PEACEFUL CONTACT SUBROUTINE. BLACK-BOX ARCHIVED.",
    "GOODBYE_3": "ENDING PEACEFUL CONTACT SUBROUTINE.",
    "GOODBYE_4": "ENDING PEACEFUL CONTACT SUBROUTINE.",
    "HOSTILE": (
        "PRIORITY OVERRIDE -- HIGH-GRADE PRECURSOR ALLOY DETECTED!\n"
        "MUST BREAK TARGET INTO COMPONENT MATERIALS FOR REPLICATION!"
    ),
    "DESTRUCT_SEQUENCE": (
        "OVERRIDE CIPHER RECOGNIZED -- REPLICATION LOOP TERMINATED.\n"
        "PURGING CORRUPTED BUFFER... ENGAGING SELF-DESTRUCTION CIRCUITRY."
    ),
    "destruct_code": "Transmit the emergency override kill-code!",
}

# Rewritten Game Over cutscene TFI blocks (exact TFI count per file)
GAMEOVER_TFI_OVERRIDES = {
    "base/cutscene/gameover/deathmarch.txt": [
        "At the Threshold spire, the last Iron Penitent\nshield flickers out, and the Void-Shards\nopen the pale curtain wide.",
        "This is it.\n\nThe Pale Silence begins.",
        "Not only the Lantern goes dark --\nnot only the Pale Drift forgets its own name.",
        "The Five Harmonic Anchors lie broken.\nThe Vanguard can no longer shout back\nagainst the Voice of Below.",
        "One by one the Veshari chimes crack,\nthe Mycelid groves turn to white chalk,\nand Archivist Vance's bunkers fall quiet.",
        "Across forty thousand light-years,\nthe Pale Door stands unsealed behind you --\nand a gentle, mirror-flat hush drifts toward Sol.",
        "No war. No grief. No memory.\nOnly blank glass where living stars once sang.",
        "They would not understand.\n\nEverything must be still.",
        "Forever.",
    ],
    "base/cutscene/gameover/defeated.txt": [
        "The Vanguard's hull breaks apart in the Pale Drift.\nOnly silence answers the Lantern's beacon now.",
    ],
    "base/cutscene/gameover/suicide.txt": [
        "Triggering a Precursor core with no Anchor lock?!\nEven Scout Clench saw that one coming.",
    ],
    "base/cutscene/gameover/surrendered.txt": [
        "You lowered the Vanguard's shields before the Cordon.\nThe Iron Penitents seal your ship in silent quarantine.",
    ],
}

