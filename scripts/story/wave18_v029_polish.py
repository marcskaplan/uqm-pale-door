# -*- coding: utf-8 -*-
"""Pale Drift v0.29 — Full Bespoke Coverage (Vael-Orr & Korrath) + Complete Interactive Voicing.

Closes every remaining vanilla fallback key in base/comm/pkunk/pkunk.txt (Archon Vael-Orr,
Last Living Precursor) and base/comm/slylandro/slylandro.txt (Stone-Speaker Korrath, Living
Taalo Enclave), bringing all 19 Pale Drift factions to 100% bespoke Pale Drift lore with zero
vanilla SC2 race/world bleed.

Also supplies 32 Neural AI voice clips (PD18_INTERACTIVE_CLIPS) replacing every remaining
silent SpliceTrack(NULL, ...) call across melnorm.c, utwigc.c, urquanc.c, starbas.c,
druugec.c, pkunkc.c, talkpet.c, and blackurc.c.
"""

WAVE18_DIALOGUE_OVERLAYS = {
    # =========================================================================
    # 1. ARCHON VAEL-ORR (LAST LIVING PRECURSOR) — Remaining 146 PKUNK keys
    # =========================================================================
    "PKUNK_OVERRIDES": {
        "GIVE_SPINDLE": (
            "Take this Amber Harmonic Spindle from my sanctuary's outer ring. Its crystal lattice "
            "remembers how our vaults once braided light into solid stone -- carry it gently through "
            "the cold below."
        ),
        "name_1": "We hail as keepers of the Pale Watch.",
        "name_2": "We hail under the banner of the Lantern Accord.",
        "name_3": "We fly for the Resonance Fleet of the Drift.",
        "name_40": "We are the Drift Armada, come to seal the hinge.",
        "name_41": "We carry the name of Earth and the far rim together.",
        "NEUTRAL_SPACE_HELLO_1": (
            "A mortal hull drifting between amber currents... steady your helm, traveler. "
            "I am Archon Vael-Orr's resonance projection, watching from the quiet vault."
        ),
        "NEUTRAL_SPACE_HELLO_2": (
            "Hold your weapons, bright voyager. Not every voice inside the deep dark seeks "
            "to silence your bridge."
        ),
        "NEUTRAL_SPACE_HELLO_3": (
            "Your Precursor ribs ring softly against the amber tide. Speak, while the current "
            "holds clear between us."
        ),
        "NEUTRAL_SPACE_HELLO_4": (
            "Two hundred and fifty thousand years of quiet, and now a mortal captain crosses "
            "my threshold. What brings you into the deep?"
        ),
        "FRIENDLY_SPACE_HELLO_1": (
            "Peace to your bridge, Captain of <% state.sis.getShipName() %>. My sanctuary's "
            "chimes answer your keel like an old friend returning from a long watch."
        ),
        "FRIENDLY_SPACE_HELLO_2": (
            "The Amber Sanctuary steadies whenever your flagship glides nearby. May your "
            "engines burn warm and soft."
        ),
        "FRIENDLY_SPACE_HELLO_3": (
            "Your crew's heartbeat carries further than you realize down here, Captain. "
            "Even the oldest anchor-stones wake to listen."
        ),
        "FRIENDLY_SPACE_HELLO_4": (
            "Well met across the silent lanes, friend. Have the outer stars held their light?"
        ),
        "FRIENDLY_SPACE_HELLO_5": (
            "I hear the Taalo's old song echoing faintly in your wake, Captain. Carry it "
            "steadily toward the True Heart."
        ),
        "FRIENDLY_SPACE_HELLO_6": (
            "Every time <% state.sis.getShipName() %> passes cleanly through the gloom, "
            "the Pale Door trembles a little less."
        ),
        "FRIENDLY_SPACE_HELLO_7": (
            "Greetings from the last Precursor watch, traveler. My lamps remain lit for you."
        ),
        "FRIENDLY_SPACE_HELLO_8": (
            "Walk gently between the tethers, Captain. The Stillness listens to anger far "
            "sooner than it listens to resolve."
        ),
        "NEUTRAL_HOMEWORLD_HELLO_2": (
            "You return to the Amber Sanctuary, Captain. My stone seat grows heavier each cycle, "
            "yet your voice keeps the lamp burning."
        ),
        "NEUTRAL_HOMEWORLD_HELLO_3": (
            "Enter the calm eddy of the Sanctuary, traveler. Here the hush cannot reach your hull."
        ),
        "NEUTRAL_HOMEWORLD_HELLO_4": (
            "The astrolabe above my dais turned before your arrival. Speak freely, mortal captain."
        ),
        "FRIENDLY_HOMEWORLD_HELLO_5": (
            "Welcome back to the Amber Sanctuary, friend. Rest your hull in our golden wake "
            "for as long as the frontier allows."
        ),
        "FRIENDLY_HOMEWORLD_HELLO_6": (
            "My brothers' empty seats shine brighter whenever you dock here, Captain. "
            "What news do you carry from the upper sky?"
        ),
        "FRIENDLY_HOMEWORLD_HELLO_7": (
            "The Precursor Accord lives not in marble tablets, but in the patience you have "
            "shown across this rim. Speak, friend."
        ),
        "FRIENDLY_HOMEWORLD_HELLO_8": (
            "Even down in the deepest quiet, the melody of your voyage reaches my sanctuary. "
            "How may the last Archon counsel you?"
        ),
        "whats_up_neutral": "What stirs inside Under-Space right now, Archon?",
        "GENERAL_INFO_NEUTRAL_1": (
            "Three corrupted tethers still pin the outer hinge of the Pale Door. Until their "
            "static loops are unwound, no bridge between realms can hold true."
        ),
        "GENERAL_INFO_NEUTRAL_2": (
            "When my people built the first QuasiSpace lanes quarter of a million years ago, "
            "we mistook the Stillness beneath for empty slate. We learned too late that every "
            "crossing fell like sparks upon a sleeping giant."
        ),
        "GENERAL_INFO_NEUTRAL_3": (
            "Listen carefully to the younger peoples above us -- the bell-makers, the brokers, "
            "the stone-speakers, even the frightened wardens. Each holds a shard of what "
            "my Council failed to finish."
        ),
        "GENERAL_INFO_NEUTRAL_4": (
            "Do not rush blindly toward the True Heart with every cannon blazing. The Stillness "
            "feeds on panic; calm hulls slip where war fleets shatter."
        ),
        "good_reason_1": "The living stars above still need your watch, Archon.",
        "WE_GO_HOME_1": (
            "Then I will hold the Amber Sanctuary steady a little longer, Captain -- until "
            "a worthy anchor steps forward to take my lantern."
        ),
        "good_reason_2": "A unified Drift can heal the Pale Door without losing anyone else.",
        "WE_GO_HOME_2": (
            "Your faith warms an old stone heart. Keep gathering those who remember how "
            "to mend rather than break, and I will keep the sanctuary open."
        ),
        "bad_reason_1": "Abandon the Sanctuary and let the rift sort itself out.",
        "NO_GO_HOME_1": (
            "If I release this anchor before the hinge is sealed, the pressure beneath "
            "QuasiSpace will swallow both halves of the galaxy in a single breath. I cannot leave."
        ),
        "bad_reason_2": "We only need Precursor weapons, not ancient sermons.",
        "NO_GO_HOME_2": (
            "Weapons shattered the Sa-Matra and cracked our lock in the first place, Captain. "
            "I will not trade my post for another volley of blind fire."
        ),
        "SENSE_KOHRAH_VICTORY": (
            "I feel the cold tightening around the outer stars... too many suns have already "
            "dropped into hush. Hurry, Captain, before the last lantern flickers out."
        ),
        "SPIRITUAL_PROBLEMS_1": (
            "Forgive the tremor in my voice -- holding a hinge closed for a quarter-million "
            "years wears down even a Precursor frame."
        ),
        "SPIRITUAL_PROBLEMS_2": (
            "Sometimes I forget the names of the twin moons where I was born... yet I still "
            "remember the exact pitch of the day the Stillness first opened its eyes."
        ),
        "SPIRITUAL_PROBLEMS_3": (
            "Do not pity my long vigil, traveler. An anchor does not complain of the tide; "
            "it waits for the harbor to be safe."
        ),
        "SPIRITUAL_PROBLEMS_4": (
            "My kin stepped into the amber stillness one by one to buy the galaxy time. "
            "Only my lantern remains lit -- and it dims a little more each season."
        ),
        "HATE_YOU_FOREVER_1": (
            "You struck a sanctuary that offered only shelter. Leave this amber eddy before "
            "my defense spires finish their charge."
        ),
        "HATE_YOU_FOREVER_2": (
            "Violence down here wakes what sleeps below. I will not open my vault to raiders."
        ),
        "HATE_YOU_FOREVER_3": (
            "Even a weary Archon remembers how to guard the Anchor Lock. Turn your prow away."
        ),
        "HATE_YOU_FOREVER_4": (
            "You chose ruin over accord. My sanctuary's doors are sealed against you."
        ),
        "MIGRATING_SPACE_1": (
            "My resonance drones are shifting anchor pylons along the outer amber ring "
            "to steady the hinge."
        ),
        "MIGRATING_SPACE_2": (
            "The currents of Under-Space bend toward the True Heart; follow the golden wake."
        ),
        "MIGRATING_SPACE_3": (
            "An old Precursor relay hums beside your prow -- keep your hull steady in the drift."
        ),
        "MIGRATING_SPACE_4": (
            "Do not mistake these amber lanterns for weapons, Captain; they are buoys marking "
            "safe water above the abyss."
        ),
        "MIGRATING_SPACE_5": (
            "Quarter of a million years of stone and wire, still keeping watch over mortal skies."
        ),
        "MIGRATING_SPACE_6": (
            "Every star spared above adds another breath of warmth to this cold vault."
        ),
        "MIGRATING_SPACE_7": (
            "My watch-buoys report strange echoes near Alpha Plumbline -- tread softly there."
        ),
        "MIGRATING_SPACE_8": (
            "Hold true to your course, Captain. The Pale Door waits at the end of the amber lane."
        ),
        "die_idiot_fools": "Enough riddles -- surrender your Precursor vault or fight!",
        "VERY_WELL": (
            "If you insist on testing a quarter-million-year-old shield with mortal fire, "
            "then brace your bridge."
        ),
        "why_insults": "Why did your outer defenses snap at our sensors?",
        "RELEASE_TENSION": (
            "Forgive the harsh chime, traveler. When a loud hull drops suddenly into Under-Space, "
            "my ancient wards hiss like startled lamps before recognizing a friend."
        ),
        "what_about_you_angry": "Who are you to lecture us from a graveyard?",
        "ABOUT_US_ANGRY": (
            "I am the last Precursor who stayed behind so younger civilizations could inherit "
            "a quiet sky. Speak with respect, or leave my sanctuary."
        ),
        "what_about_you": "Tell me about the Precursors who built the Pale Door.",
        "should_be_friends": "Let us put weapons aside and work together, Archon.",
        "YES_FRIENDS": (
            "Gladly, Captain. Harmony was always our finest instrument -- far stronger than "
            "any lance."
        ),
        "try_to_be_nicer": "My apologies, Archon -- the Drift has put our whole crew on edge.",
        "CANT_ASK_FOR_MORE": (
            "No apology is needed, traveler. Crossing a broken hinge would rattle any mortal "
            "crew. Peace stands restored between us."
        ),
        "VISIT_OUR_HOMEWORLD": (
            "Seek my Amber Sanctuary deeper inside Under-Space whenever you need counsel or "
            "a steady dock."
        ),
        "CAN_BE_FRIENDS": (
            "Then let our channels stay clear, Captain. The frontier needs allies more than ghosts."
        ),
        "bye_angry": "We are breaking off contact.",
        "GOODBYE_ANGRY": "Go in silence, then -- and pray the hush does not follow your wake.",
        "we_conquer": "We came through the rift to claim Precursor dominion over this frontier.",
        "WHY_CONQUER": (
            "Dominion over dimming stars and weeping glass? Look around this graveyard, traveler, "
            "and tell me what crown survives the Stillness."
        ),
        "conquer_because_1": "Only iron command can force these scattered factions to unite.",
        "NOT_CONQUER_1": (
            "The Ur-Quan tried iron command for twenty millennia, and it left them chained "
            "to grief. Alliance freely chosen outlasts every empire."
        ),
        "conquer_because_2": "Strength is the only language the Stillness respects.",
        "NOT_CONQUER_2": (
            "No -- strength is the loudest bell you can ring in the dark. The Stillness answers "
            "fury with an even colder mirror."
        ),
        "must_conquer": "Still, someone must rule the Pale Door once we seize it.",
        "BAD_IDEA": (
            "To rule a lock is to become its prisoner, Captain. I have worn that chain for "
            "two hundred and fifty thousand years; do not covet it."
        ),
        "no_conquest": "You are right -- we are here to save both rims, not rule them.",
        "GOOD_IDEA": (
            "Spoken with a clear heart. That alone sets you apart from every empire that "
            "burned out before your species ever built a ship."
        ),
        "exploring_universe": "We are charting this frontier to find a way to close the rift.",
        "SENSE_DEEPER_CONFLICT": (
            "I hear more than curiosity in your voice, Captain -- there is an echo clinging "
            "to your hull, as if another version of you already walked these lanes and wept."
        ),
        "fun_cruise": "Just taking a quiet sightseeing cruise on the far side of the galaxy.",
        "REPRESS": (
            "Ha... mortal humor, even inside the Amber Graveyard! My elders would have adored "
            "your nerve. Keep that spark -- the hush hates laughter."
        ),
        "why_ilwrath_fight": "Why do the Void-Shards hunt every ship that enters Under-Space?",
        "ILWRATH_FIGHT_BECAUSE": (
            "The Void-Shards are not soldiers of a rival nation; they are splinters of the "
            "Stillness itself, drawn upward wherever loud engines crack the calm."
        ),
        "when_fight_start": "When did the Stillness first wake beneath QuasiSpace?",
        "FIGHT_START_WHEN": (
            "Two hundred and fifty thousand of your years ago, at the height of our Precursor "
            "transit era. Our ships sang so loudly through the between-space that we scorched "
            "the roof of the world below."
        ),
        "how_goes_fight": "How long can your Anchor Lock hold without help?",
        "FIGHT_GOES": (
            "Not many cycles more. The Sa-Matra detonation cracked the outer hinge five of "
            "your years ago, and since that day the frost has crept closer with every jump."
        ),
        "how_goes_war": "How is the struggle against the Stillness faring across the rim?",
        "how_stop_fight": "How do we permanently mend the Pale Door without losing our crew?",
        "STOP_FIGHT_LIKE_SO": (
            "To heal the hinge cleanly requires four harmonies aligned as one: my Precursor "
            "Seal, the twenty-thousand-year wound between Taalo and Ur-Quan mended, your own "
            "Mirror reconciled, and the frontier's stars kept mostly bright."
        ),
        "enough_ilwrath": "I understand the Stillness now. Let us speak of other things.",
        "OK_ENOUGH_ILWRATH": "Very well, Captain. Ask whatever else weighs upon your helm.",
        "what_about_yehat": "What happened to the rest of the Precursor High Council?",
        "elaborate_culture": "Tell me more about how the Precursors and Taalo worked together.",
        "enough_about_you": "Thank you for sharing the Precursor chronicle, Archon.",
        "OK_ENOUGH_ABOUT_US": (
            "Memory is lighter when shared with living minds. What else do you seek?"
        ),
        "where_fleet_1": "Where are the other ships trapped in the Amber Graveyard from?",
        "where_fleet_2": "Have any other explorers ever reached your Amber Sanctuary?",
        "where_fleet_3": "Can the amber-trapped ships around your sanctuary be freed?",
        "MIGRATING_HOMEWORLD_1": (
            "Those silhouettes belong to ancient Arilou scouts, lost Precursor survey hulls, "
            "and a handful of bold wanderers caught when the first lock slammed shut."
        ),
        "MIGRATING_HOMEWORLD_2": (
            "Only one mortal ship reached this threshold before you -- a scarred twin of "
            "your own vessel, desperate and frantic, who fled backward into the hinge."
        ),
        "MIGRATING_HOMEWORLD_3": (
            "Their crews slept long ago, Captain. Yet if the Pale Door heals cleanly, the "
            "amber tide will soften and return their silence to peace."
        ),
        "RETURNING_FROM_YEHAT_1": (
            "My watch-lanterns report that the outer frontier is stirring -- old rivals are "
            "finally speaking again."
        ),
        "RETURNING_FROM_YEHAT_2": (
            "Word of your voyage travels faster than any courier buoy, Captain."
        ),
        "am_worried_1": "I worry we will not reach the True Heart before too many stars go dark.",
        "am_worried_2": "I worry my crew will be trapped on this side of the rift forever.",
        "am_worried_3": "I worry the Mirror self will refuse to trust us at the end.",
        "DONT_WORRY_1": (
            "Keep your hull quiet when crossing rifts, and steady the frontier's allies. "
            "Time bends generously for captains who refuse to panic."
        ),
        "DONT_WORRY_2": (
            "The Precursor Accord was written precisely so a mortal crew might sail home "
            "without abandoning the far rim to the dark."
        ),
        "DONT_WORRY_3": (
            "Your Mirror pulled you across the Pale Door out of love for what "
            "was lost. Show them your footprints, and they will hear you."
        ),
        "form_alliance": "Will you lend your sanctuary's resonance to our coalition?",
        "GO_TO_HOMEWORLD": (
            "Dock at my Amber Sanctuary deeper inside Under-Space, Captain -- there I can "
            "attune your keel directly to the Archon Seal."
        ),
        "can_you_help": "Can you repair our hull or stabilize our drive out here?",
        "GO_TO_HOMEWORLD_AGAIN": (
            "Bring your vessel into the Amber Sanctuary's calm basin; my cradles can steady "
            "your systems far from the Void-Shards."
        ),
        "hostile_greeting": "Step aside, ancient relic -- our weapons are armed!",
        "DONT_BE_HOSTILE": (
            "Lower your lances, young captain. I have watched empires rise and turn to dust; "
            "raising your voice inside Under-Space only summons the dark."
        ),
        "obey": "Submit to our command and hand over the Precursor keys!",
        "NO_OBEY": (
            "No mortal commands an Archon of the Anchor Watch. Speak as an equal, or drift elsewhere."
        ),
        "neutral_bye_space": "Farewell for now, Archon Vael-Orr.",
        "NEUTRAL_GOODBYE_SPACE": "May bright stars guide your keel, traveler.",
        "SHIP_GIFT": (
            "Take one of my golden resonance escorts into your wing, Captain -- its chime "
            "will shield your flank against the cold."
        ),
        "NO_ROOM": (
            "Your escort wing is already full, Captain. Keep the sky clear and return "
            "whenever you need a lantern at your side."
        ),
        "friendly_bye_space": "Keep the sanctuary bright, Archon. We will return soon.",
        "FRIENDLY_GOODBYE_SPACE": (
            "Fair winds across the quiet dark, friend. My lamps remain lit for you."
        ),
        "ALMOST_ALLIANCE": (
            "Your heart is steady, Captain, and the Accord grows closer with every ally "
            "you mend. Finish gathering the lost harmonies and meet me at the True Heart."
        ),
        "INIT_NO_ROOM": (
            "Your fleet already sails full-handed, traveler. Carry my blessing in place "
            "of another escort."
        ),
        "INIT_SHIP_GIFT": (
            "Accept a resonant guide-craft from my sanctuary's outer ring to fly beside "
            "your flagship."
        ),
        "suit_yourself": "Very well, Archon -- keep your watch in peace.",
        "GOODBYE_MIGRATION": "Until the hinge closes true, Captain. Sail gently.",
        "what_about_ilwrath": "Tell me about the shadows hunting beneath QuasiSpace.",
        "ABOUT_ILWRATH": (
            "They are Void-Shards -- cold echoes shed by the Stillness whenever loud drives "
            "bruise the barrier. Fight them if you must, yet remember that quiet hulls draw "
            "far fewer blades."
        ),
        "whats_up_space": "What do your amber buoys detect across Under-Space?",
        "SHIPS_AT_HOME": (
            "My sanctuary's outer rings remain whole, waiting for you to break the three "
            "corrupted tethers and open the path to the True Heart."
        ),
        "GENERAL_INFO_SPACE_5": (
            "If you find Field Engineer Orin's Precursor Survey Diaries scattered on the "
            "frontier, bring their memory back to my sanctuary -- I would gladly hear my "
            "old friend's voice once more."
        ),
        "GENERAL_INFO_SPACE_6": (
            "The Arilou at The Lantern kept our porch light burning for fifty thousand years "
            "without ever asking for praise. Be gentle with Caretaker Laleel when you learn "
            "her secret."
        ),
        "GENERAL_INFO_SPACE_7": (
            "Stone-Speaker Korrath's Frozen Ark at Eta Ephemeris carries the last Taalo "
            "chime we forged together. If the Iron Penitents see living stone again, twenty "
            "millennia of sorrow will finally thaw."
        ),
        "GENERAL_INFO_SPACE_8": (
            "Do not fear the Mirror waiting at Alpha Plumbline. It is not a monster -- it is "
            "your own courage, terrified of failing a second time."
        ),
        "tell_my_fortune": "Read the resonance of our voyage, Archon -- what lies ahead?",
        "FORTUNE_IS_5": (
            "I hear bronze bells mending an ancient tariff feud... and two old enemies "
            "lowering their shields beneath a thawing green sun."
        ),
        "FORTUNE_IS_6": (
            "I see a doorway of silver glass closing without a sound, and a lone twin "
            "smiling as a mortal flagship sails back toward Orion."
        ),
        "FORTUNE_IS_7": (
            "I hear children's lanterns glowing inside a warm station bay, where once "
            "only frost and silence kept the watch."
        ),
        "FORTUNE_IS_8": (
            "The future is never carved in granite, Captain -- not even by Precursors. "
            "Every kindness you spare on this rim rewrites the chord at the Heart."
        ),
        "OUT_TAKES": (
            "Even an Archon of two hundred and fifty millennia occasionally clears his throat "
            "when the amber dust settles in the astrolabe."
        ),
    },

    # =========================================================================
    # 2. STONE-SPEAKER KORRATH (LIVING TAALO ENCLAVE) — Remaining 83 SLYLANDRO keys
    # =========================================================================
    "SLYLANDRO_OVERRIDES": {
        "RECALL_PROGRAM_1": (
            "Wait -- let me hum the old Concord quiet-tone into your array. If any Tally "
            "auditor drones mistake your hull for a trespasser, that cadence calms their brass gears."
        ),
        "we_are_us": "We are explorers from Earth, stranded across the Pale Door.",
        "happy_to_tell_more": "Gladly -- ask whatever you wish about our homeworld.",
        "TELL_MORE": (
            "A blue ocean world forty millennia removed from our kiln-ship's sleep... "
            "tell this old stone-speaker how your people found their way into the stars."
        ),
        "would_you_like_to_know_more": "Would you like to hear more of our voyage from Sol?",
        "YES_TELL_MORE": (
            "Yes! Silicon minds savor every fresh cadence -- especially from allies who "
            "stood beside the victims of the Dnyarri shadow."
        ),
        "we_come_from_earth": "We come from Earth -- a small green-and-blue world in the Orion Arm.",
        "we_explore": "We came to stop the spreading cold that began after the Sa-Matra fell.",
        "we_gather": "We are gathering allies and lost harmonies to heal the Pale Door.",
        "enough_about_me": "Enough about us -- I have questions for the Living Taalo.",
        "OK_ENOUGH_YOU": (
            "Fair trade, bright traveler. Ask what you will of our Frozen Ark and the old ages."
        ),
        "what_other_visitors": "Who else has ever visited Eta Ephemeris?",
        "any_other_visitors": "Did any other factions pass near your crystal dome?",
        "what_about_sentient_milieu": "Tell me about the ancient Sentient Milieu and the Ur-Quan.",
        "must_know_more": "Tell me everything you remember about the old friendship with the Ur-Quan.",
        "like_more_about_you": "Tell me more about the Living Taalo Enclave.",
        "SURE_KNOW_WHAT": (
            "Our stone memory runs deep, Captain. Which stratum of our chronicle shall I chime?"
        ),
        "what_about_home": "How has your Frozen Ark survived beneath Eta Ephemeris?",
        "what_about_culture": "How do the Taalo preserve memory across twenty thousand years?",
        "enough_info": "Thank you for sharing the Taalo chronicle, Stone-Speaker.",
        "OK_ENOUGH_INFO": (
            "Our crystals stay warm whenever someone listens. What else shall we discuss?"
        ),
        "where_are_you": "Where exactly is your Enclave hidden on this world?",
        "DOWN_HERE": (
            "Three kilometers beneath the basalt crust, cradled inside a quartz refraction vault. "
            "Your sensors see only barren frost until our shield opens its petals."
        ),
        "thats_impossible_1": "How can silicon life survive sealed underground for twenty millennia?",
        "NO_ITS_NOT_1": (
            "Patience is natural to granite, Captain. We slow our mineral pulse to one breath "
            "per orbital winter and dream in crystal resonance."
        ),
        "thats_impossible_2": "And the Iron Penitents outside never realized you were alive?",
        "NO_ITS_NOT_2": (
            "Their dreadnoughts grieve too loudly to hear a whisper beneath three kilometers "
            "of stone. They stood guard over what they believed was a tomb -- never dreaming "
            "it was a cradle."
        ),
        "what_are_probes": "What are those brass acoustic drones patrolling the outer Drift?",
        "PROBES_ARE": (
            "Those are the Tally -- bronze abacus-machines built five thousand years ago "
            "during the Concord of Five Lamps to audit reactor noise and keep the sky calm."
        ),
        "know_more_probe": "Tell me more about the Tally auditors.",
        "OK_WHAT_MORE_PROBE": (
            "Their ticking brass rods have outlasted the very Concord that minted them. "
            "What do you wish to know?"
        ),
        "where_probes_from": "Who built the Tally's bronze audit fleet?",
        "PROBES_FROM_MELNORME": (
            "The Five-Lamp guildwrights forged their frames from Korrak brass and Veshari "
            "tuning quartz, with a few Melnorme navigation lenses traded in on credit."
        ),
        "why_sell": "Why did the Concord leave automated auditors running after it fractured?",
        "SELL_FOR_INFO": (
            "Because when the Tariff Schism broke the Five Lamps apart, nobody could agree "
            "on who owned the off-switch -- so the Tally simply kept auditing everyone forever."
        ),
        "how_long_ago": "How long ago did the Concord of Five Lamps fall?",
        "FIFTY_THOUSAND_ROTATIONS": (
            "Roughly five thousand of your Earth years ago -- a brief afternoon to our stones, "
            "yet an entire lost golden age to the shorter-lived peoples of the Drift."
        ),
        "whats_probes_mission": "What is the Tally's exact directive?",
        "SEEK_OUT_NEW_LIFE": (
            "To measure starship decibels, collect harbor charters, and hush any loud reactor "
            "that might wake the Stillness beneath QuasiSpace."
        ),
        "if_only_one": "How are there still so many Tally auditors after five millennia?",
        "THEY_REPLICATE": (
            "Whenever an auditor collects enough scrap brass from derelict buoys, its foundry "
            "bays stamp out a fresh clerk -- complete with identical stamped ledgers."
        ),
        "enough_probe": "That explains the Tally auditors. Let us speak of other matters.",
        "OK_ENOUGH_PROBE": "As you wish, Captain. May your bridge stay quieter than their abacus.",
        "why_probe_always_attack": "Why do the Tally drones open fire on loud ships?",
        "ONLY_DEFEND": (
            "To their brass logic, an unchartered high-Echo hull is an acoustic hazard "
            "threatening every neighbor on the rim -- so they apply compulsory muffling."
        ),
        "talk_more_probe_attack": "Tell me more about how their acoustic enforcement works.",
        "NO_PROBLEM_BUT_SURE": (
            "Listen closely, then -- our stones have overheard their broadcast protocols "
            "for five thousand years."
        ),
        "tell_me_about_basics": "What are the Tally's core charter rules?",
        "BASIC_COMMANDS": (
            "Three simple statutes: measure every vessel's harmonic echo, honor valid Five-Lamp "
            "charters, and protect dimmed-star refugees from harbor tariffs."
        ),
        "tell_basics_again": "Repeat those three Concord statutes for our log.",
        "OK_BASICS_AGAIN": (
            "Measure harmonic echo, honor verified Concord charters, and shield the Hollowed "
            "from predatory tolls -- simple bronze law, stubbornly kept."
        ),
        "what_effect": "How does our ship's Echo change how the Tally treats us?",
        "AFFECTS_BEHAVIOR": (
            "Sail softly with a hushed reactor and their auditors wave you past with a polite "
            "bell; roar in with heavy weapons and they draw up an immediate citation."
        ),
        "how_does_probe_defend": "Why do their arcs feel like tuning forks rather than plasma?",
        "ONLY_SELF_DEFENSE": (
            "Their emitters were designed to damp resonant hulls, not shatter cities -- though "
            "a stubborn brass clerk can still scorch an unprepared cruiser."
        ),
        "combat_behavior": "Are their brass chassis dangerous in a real skirmish?",
        "MISSILE_BATTERIES": (
            "Their shock-arcs strike swiftly at close range, Captain, so keep clear of their "
            "reach or present a Concord charter instead of trading broadsides."
        ),
        "what_missile_batteries": "Even an auditor carries heavy discharge coils?",
        "LIGHTNING_ONLY_FOR_HARVESTING": (
            "Originally those arcs cracked asteroid ore to forge new brass beads -- the "
            "clerks simply discovered the same bolt works remarkably well on noisy smugglers."
        ),
        "tell_me_about_rep_1": "Why are they so obsessed with keeping the frontier quiet?",
        "ABOUT_REP": (
            "Because the Five-Lamp founders remembered the First Hush -- and before that, "
            "the Precursor warnings. Noise attracts the cold from below."
        ),
        "what_set_priority": "What takes highest priority in the Tally's ancient ledger?",
        "MAXIMUM": (
            "Preserving the starlight census! Every time a frontier sun dims, every Tally "
            "abacus across the Drift rings a mournful brass note in unison."
        ),
        "enough_problem": "We know enough about the Tally's quirks now.",
        "OK_ENOUGH_PROBLEM": "Wise to keep their bronze ledger on your good side, Captain.",
        "probe_has_bug": "It sounds like the Tally's logic has drifted over five millennia.",
        "NO_IT_DOESNT": (
            "Perhaps a little stiff in the joints -- yet their hearts of brass are kinder "
            "than most empires I have watched pass overhead."
        ),
        "tell_me_about_attack": "Still, fining explorers with lightning seems extreme.",
        "ATTACK_NO_PROBLEM": (
            "Carry our Taalo Resonance Stone aboard your ship, Captain -- its calm harmony "
            "hushes your hull so even the strictest auditor nods in approval."
        ),
        "tell_me_about_rep_2": "Do the Tally know about the Hollowed and the Kesh raiders?",
        "REP_NO_PROBLEM": (
            "They exempt the Hollowed from every fee and issue endless brass warrants against "
            "Salvage Captain Rask -- though Rask mostly welds their citations to his hull."
        ),
        "what_about_rep_priorities": "Could the Tally ever ally with the Drift Coalition?",
        "MAXIMUM_SO_WHAT": (
            "Recover the four lost charters of the Concord of Five Lamps, and their clerks "
            "will honor your flagship as a lawful envoy of the old Compact."
        ),
        "think_about_rep_priorities": "So the Five-Lamp charters still carry real authority?",
        "UH_OH": (
            "More than Korrak Factor Krag cares to admit! Five thousand years of unbroken "
            "accounting is a formidable shield."
        ),
        "hunt_them_down": "Should we dismantle the Tally auditors before they cause trouble?",
        "GROW_TOO_FAST": (
            "No, Captain -- save your fire for the Void-Shards below. The Tally are quirky "
            "neighbors, not enemies of the light."
        ),
        "sue_melnorme": "Maybe we should ask Trader Krell to audit the Tally back.",
        "SIGNED_WAIVER": (
            "Ha! Even the Deep-Rim Melnorme Directorate pays their harbor stamps on time "
            "rather than argue decimal places with four hundred bronze abacus rods."
        ),
        "recall_signal": "Is there a Concord pass-phrase that calms them peacefully?",
        "NOT_THIS_MODEL": (
            "Only a quiet hull or a restored Five-Lamp charter -- bronze clerks respect "
            "both silence and properly stamped paperwork."
        ),
        "mega_self_destruct": "Could we broadcast a harmonic pulse to shut the auditors down?",
        "WHY_YES_THERE_IS": (
            "We could hum a dampening chord, Captain, yet I urge you not to silence the "
            "last honest census-keepers of the old Concord. Let them count the stars we save."
        ),
    },
}

# =============================================================================
# 32 NEURAL AI VOICE CLIPS FOR EVERY REMAINING DYNAMIC SpliceTrack(NULL, ...) IN C
# Compiled into addons/pale-door-voices/base/comm/pd15/<clip_name>
# =============================================================================
PD18_INTERACTIVE_CLIPS = [
    # --- blackurc.c (1): Mirror Wingman radio break-in in Under-Space ---
    (
        "syreen",
        "pd18_mirror_wingman.ogg",
        "Phase-lock steady on your flank, Captain! Keep the Void-Shards off our starboard ribs -- we are breaking this tether together!",
    ),
    # --- talkpet.c (1): True Heart Precursor Accord unaligned advisory ---
    (
        "chmmr",
        "pd18_accord_unaligned.ogg",
        "Archon Vael-Orr's Precursor Accord remains unaligned. Its harmony requires Taalo and Ur-Quan reconciled, a synchronized Mirror anchor, and the frontier's starlight largely preserved.",
    ),
    # --- utwigc.c (5): Cantor Sola Cunning callout, Veshari Elders (3), Mirror Clue ---
    (
        "utwig",
        "pd18_sola_cunning.ogg",
        "Now that our Harmonic Core rings true, carry this chord straight to Cunning! Our oldest partners -- the Mycelid Chorus -- froze under the Stillness before you arrived. Shatter the frost-veil over their world and bring their green sun back!",
    ),
    (
        "utwig",
        "pd18_elders_persuaded.ogg",
        "One by one, our Grieving Elders lift their quartz masks. If the roots remember our dead, we can bear the ache one more cycle. Bell-Spire stands united -- our treasury and Resonator escorts pledge to your flagship!",
    ),
    (
        "utwig",
        "pd18_elders_respected.ogg",
        "Thank you, Captain -- no hero ever asked whether we were tired. Half of Bell-Spire lowers its chimes into voluntary serenity; may our quiet blessing soften your passage through the Drift.",
    ),
    (
        "utwig",
        "pd18_elders_dilemma.ogg",
        "Not every Veshari wants to keep ringing, Captain. Our Grieving Elders have watched frontier suns go dark and lost generations to the Stillness. They whisper that painless silence is mercy -- and they want to mute the outer towers forever.",
    ),
    (
        "utwig",
        "pd18_sola_mirror_clue.ogg",
        "Our highest spire still trembles from a louder twin of your flagship that arrived out of phase! She tried to seize our Core by force, cracked our north chime, and fled toward Eta Ephemeris whispering of living stone.",
    ),
    # --- druugec.c (1): Factor Krag Mirror Clue (Future Invoice) ---
    (
        "druuge",
        "pd18_krag_mirror_clue.ogg",
        "Look at the timestamp, Orion hero! A Section Four Emergency Coolant Voucher signed with your exact flagship biometrics -- dated three weeks from now! Your other self stormed in here half-melted, yelled about a Precursor alive inside Under-Space, and skipped the late fee!",
    ),
    # --- pkunkc.c (1): Archon Vael-Orr Accord threads summary ---
    (
        "pkunk",
        "pd18_vaelorr_threads.ogg",
        "Look to the three threads of the Accord, Captain: the living stone of the Taalo, the ancient Ur-Quan grief healed, and your own Mirror reconciled in peace.",
    ),
    # --- starbas.c (4): Laleel Silence Warning + Hull Bay inspect / build / overview ---
    (
        "arilou",
        "pd18_laleel_silence_warn.ogg",
        "Look out our viewport, little *spark* -- frontier suns are already folding into *hush*! Our Lantern coils flicker harder every time a loud hull tears the *between*. Quiet your cannons or seek the Mycelid Chorus if you mean to keep the stars bright.",
    ),
    (
        "arilou",
        "pd18_laleel_hull_inspect.ogg",
        "Any decoded hull blueprints in your archive are ready on our drydock cradles, Captain. Choose a design whenever you wish our builders to spin a fresh frame.",
    ),
    (
        "arilou",
        "pd18_laleel_hull_built.ogg",
        "Lantern drydock fabrication complete! Your modules, cargo, and crew are commissioned aboard the fresh Precursor spine -- and every internal bay is spun whole and clear of rift cracks!",
    ),
    (
        "arilou",
        "pd18_laleel_hull_menu.ogg",
        "Welcome to The Lantern's Flagship Hull Bay, bright one. Acquire encrypted Precursor hull blueprints out in the Drift, and our cradles can fabricate and commission them right here.",
    ),
    # --- urquanc.c (5): Warden Kael Taalo Reunion / Stealth Slip / Detected + Mirror Sync / Echo ---
    (
        "urquan",
        "pd18_kael_taalo_reunion.ogg",
        "Living... Taalo?! Twenty thousand years of penance for slaying our only friends -- and they survived behind the Frozen Ark! Our quarantine ends today. Two Anchorite dreadnoughts join your fleet, and our armory vault is yours. Tell Stone-Speaker Korrath the Ur-Quan remember their songs!",
    ),
    (
        "urquan",
        "pd18_kael_stealth_slip.ogg",
        "Hold weapons, Anchorites. Our lances register only cold drift-slag -- no loud drive dares cross the cordon. Stand down.",
    ),
    (
        "urquan",
        "pd18_kael_blockade_hostile.ogg",
        "Foolish human -- your flagship roars across our scopes! Without living proof that the Taalo endure, or a hull hushed to near silence, none pass our cordon alive!",
    ),
    (
        "syreen",
        "pd18_mirror_sync.ogg",
        "You followed the clues across the Drift and refused to repeat my mistake! Synchronizing phase clocks now -- my phase-silver Mirror flagship is locking onto your wing for the plunge into Under-Space!",
    ),
    (
        "syreen",
        "pd18_mirror_echo_comment.ogg",
        "Listen closely to your own hull's resonance before you dive into Under-Space. The louder your flagship rings, the faster the Stillness locks onto your bridge -- walk a wiser line than I did.",
    ),
    # --- melnorm.c (14): Tech unlock/preview, Diamond/Black sales, Credit exchange, Ledger, Chassis Bay, Signet, Silence ---
    (
        "melnorme",
        "pd18_krell_tech_unlocked.ogg",
        "Excellent purchase, Captain! Those newly licensed Precursor schematics are wired straight to The Lantern's Outfit cradles.",
    ),
    (
        "melnorme",
        "pd18_krell_tech_preview.ogg",
        "Here is the next tier of Deep-Rim technology available in our Guild manifest whenever your credit ledger is ready.",
    ),
    (
        "melnorme",
        "pd18_krell_diamond_sold.ogg",
        "Splendid! Your Prism-Diamond World telemetry is verified by our Directorate -- Guild Credits and Lantern resource units have been wired straight to your account!",
    ),
    (
        "melnorme",
        "pd18_krell_black_sold.ogg",
        "Extraordinary! An authentic Obsidian Black World survey -- our scholars will study these gravity bands for decades! Full Guild Credits and Lantern funds are wired to your flagship!",
    ),
    (
        "melnorme",
        "pd18_krell_exchange_500.ogg",
        "Five hundred Guild Credits converted cleanly into Lantern dockyard funds. Pleasure balancing ledgers with you, Captain!",
    ),
    (
        "melnorme",
        "pd18_krell_exchange_100.ogg",
        "One hundred Guild Credits converted cleanly into Lantern dockyard funds. Spend them wisely on those cracked hull bays!",
    ),
    (
        "melnorme",
        "pd18_krell_wonder_ledger.ogg",
        "Here is your current Rare World Survey Ledger and Credit Exchange balance, Captain. Bring back any Rainbow, Diamond, or Black worlds you uncover out in the uncharted dark.",
    ),
    (
        "melnorme",
        "pd18_krell_bp_inspect.ogg",
        "Any hull schematics you own are decoded in your archive, Captain. Unacquired designs remain sealed until you buy or recover them.",
    ),
    (
        "melnorme",
        "pd18_krell_bp_bought_cr.ogg",
        "Wraith-Drifter Blueprint acquired on Guild Credit and decoded in your archive! Dock at The Lantern's Flagship Hull Bay to fabricate and commission it.",
    ),
    (
        "melnorme",
        "pd18_krell_bp_bought_ru.ogg",
        "Wraith-Drifter Blueprint acquired and decoded in your archive! Dock at The Lantern's Flagship Hull Bay to fabricate and commission it.",
    ),
    (
        "melnorme",
        "pd18_krell_bp_need_funds.ogg",
        "Alas, Captain, your balance falls short for that sealed stealth hull blueprint. Survey a few more anomalous worlds and return when ready.",
    ),
    (
        "melnorme",
        "pd18_krell_bp_menu.ogg",
        "Welcome to my Ship Blueprint manifest, Captain. Unpurchased hull schematics remain encrypted until acquired; once decoded, dock at The Lantern to build them.",
    ),
    (
        "melnorme",
        "pd18_krell_signet_clue.ogg",
        "Stranger still -- my Deep-Rim ledgers already show a duplicate account under your exact flagship transponder, purchasing frontier charts weeks ahead of schedule!",
    ),
    (
        "melnorme",
        "pd18_krell_silence_warn.ogg",
        "By the way, Captain -- frontier trade buoys just flatlined into static on my Bridge ledger. Loud hulls tear QuasiSpace twice as fast, and dead stars are terribly bad for commerce.",
    ),
]
