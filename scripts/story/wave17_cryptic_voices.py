# -*- coding: utf-8 -*-
"""Pale Drift v0.28.1 — Cryptic & Distinct Voices Overhaul.

Restores classic Star Control II Arilou *asterisk* cadence and playful mystery
across Falayalaralfali & Caretaker Laleel, strips tutorial/game-manual mechanics
("RU", "two full levels", "every fourth rift", "Step one/two", raw checklists)
out of spoken dialogue across all 19 races, fixes 3 discovered script bugs
(Arilou GENERAL_INFO_2 speaker bleed, Korrath URQUAN_NICE_GUYS duplicate sentence,
Vael-Orr stale 4,000 RU reward text), and locks each species to its own voice
and private metaphors.
"""

WAVE17_DIALOGUE_OVERLAYS = {
    # =========================================================================
    # FIRST MEETING WITH THE ARILOU / CARETAKER LALEEL (COMMANDER_OVERRIDES)
    # Classic SC2 Arilou *...* emphasis, cryptic mystery, zero early spoilers,
    # and introduces the rift-damaged flagship module bays.
    # =========================================================================
    "COMMANDER_OVERRIDES": {
        "ARE_YOU_SUPPLY_SHIP": (
            "Oh... easy, little *spark*. Wipe the frost off your hull and hold your fire! "
            "I am Caretaker Laleel, minding The Lantern -- an Arilou porch-light forty thousand "
            "light-years from your Sol. We watched your *falling* from Crateris... and oh, "
            "what the *tear* did to your poor Precursor spine! Nearly every empty bay along your hull "
            "is cracked to slag, save one -- bring salvage to our drydock cradles and we can mend "
            "your ship's broken bays one by one. *Time* runs sideways out past the rim, too, "
            "so once you dock I will coax your scrambled clocks onto our calendar: Arilou Year 51725."
        ),
        "THE_WHAT_FROM_WHERE": (
            "Easy, clever child -- <% state.sis.getShipName() %> slipped through the *tear* alive, "
            "though the crossing cracked nearly every empty bay along your spine. Only one spare bay "
            "still holds a charge; our drydock cradles can mend the rest once you bring us salvage. "
            "Come inside when you are ready."
        ),
        "STARBASE_IS": (
            "Listen *softly*, bright one. What shattered at the Sa-Matra did not stay politely in Orion -- "
            "it cracked the thin *glass* beneath space itself and woke a cold *quiet* on this far rim. "
            "And do not imagine <% state.sis.getShipName() %> stumbled here by accident. "
            "My people have tended this *edge* for fifty thousand of your years... and our Watchers "
            "saw something *below* reach up for that Precursor keel before the *door* ever snapped open."
        ),
        "HAPPENED_TO_EARTH": (
            "If this *hush* slips its latch, neither rim survives -- not these far stars, "
            "and not your bright Earth either. You were pulled across to mend what started at Crateris, "
            "even if shutting the *door* from this side leaves you far from home forever. "
            "Do not ask a tired porch-keeper for every secret, child -- if you want the deeper *truth*, "
            "find our Elders at Falayalaralfali inside the *between*."
        ),
        "URQUAN_LEFT": (
            "You need not wander *entirely* blind. We Arilou have always watched humanity, "
            "so we know you have bargained with the Melnorme before -- their bridge-ships drift near "
            "this rim's supergiant stars too, still hungry for rare worlds and strange life. "
            "And before you leave this system, listen closely to the sixth planet, Quiet Rim... "
            "someone down there is broadcasting in an awful hurry."
        ),
        "BASE_ON_MOON": (
            "A way back across the *seam*... ah, that is the riddle, isn't it? "
            "First, drift out past Lantern Tether -- our little lunar relay. "
            "Since the *door* snapped open, odd whispers have been rattling off its pylon. "
            "Make sure no unwelcome *houseguest* followed your wake, and our drydock cradles are yours."
        ),
        "THATS_IMPOSSIBLE": (
            "A simple patrol near <% comm.getStarName(\"Pilotstar\", \"start colony\") %>? "
            "Oh, how *adorable*! Our Watchers knew that Precursor hull the instant it tumbled "
            "through the *crack* alone... you are the one who broke the Sa-Matra."
        ),
        "ACKNOWLEDGE_SECRET": (
            "Yes... long before the *door* opened, my Elders knew the hum of that Precursor keel "
            "all the way from <% comm.getStarName(\"Pilotstar\", \"start colony\") %> to Sol. "
            "Tell me plainly, little *spark*: will you keep watch with The Lantern?"
        ),
        "THIS_MAY_SEEM_SILLY": (
            "Before I unbolt the outer dock and let you slip into the *quiet* hallways, "
            "my old station ledger asks for a name -- what shall we call this little voyage of yours?"
        ),
        "COOK_BUTTS": (
            "Ha-ha! That stubborn, noisy human grit -- oh, how we *missed* it! "
            "This sleepy side of the galaxy has no idea what just fell through its ceiling."
        ),
        "OVERTHROW_ALIENS": (
            "Patient and watchful. *Good*. Out where the wrong sort of *noise* makes the dark lean closer, "
            "a careful helm keeps both crew and keel whole."
        ),
        "KILL_MONSTERS": (
            "Spoken like the veteran who shattered the Sa-Matra. "
            "Our drydock cradles and repair bays are open to you, clever ward."
        ),
        "STARBASE_WILL_BE_READY": (
            "Come dock inside The Lantern and let our cradles tend <% state.sis.getShipName() %> -- "
            "two Arilou skiffs are already slipping alongside your wing. "
            "Step into Outfit whenever you bring salvage to mend those cracked bays or refit your hull, "
            "and ask about our Drift Refinery before you wander far. Mind the *drafts* out there."
        ),
        "VERY_IMPRESSIVE": (
            "Tidy flying, clever child. Our docking clamps are green and waiting. "
            "Now tell an old watchman -- how do you mean to meet this *quiet* frontier?"
        ),
        "GOOD_LUCK_WITH_BASE": (
            "Step softly out toward Lantern Tether, child. Sometimes a *draft* lets an uninvited "
            "houseguest slip in behind a bright ship."
        ),
        "overthrow_evil_aliens": (
            "We will check Quiet Rim, seek Falayalaralfali, and learn what sleeps behind this rift."
        ),
        "annihilate_those_monsters": (
            "We will gather allies, mend our hull, and finish what started at Crateris."
        ),
        "cook_their_butts": (
            "Both halves of the galaxy on the line? Fine -- let's chart the dark and shut that door."
        ),
    },

    # =========================================================================
    # ARILOU — Classic SC2 *...* emphasis, eerie playfulness, zero hand-holding
    # =========================================================================
    "ARILOU_OVERRIDES": {
        "INIT_HELLO": (
            "Ah... our clever little spark from Sol, slipping aboard <% state.sis.getShipName() %> "
            "through a *door* none of your kind were meant to find! Oh, do not furrow your brow so -- "
            "we have tended this far *edge* for longer than your cities have had walls. "
            "You look half-awake. How *lovely*."
        ),
        "CONFUSED_RESPONSE": (
            "Pull you? Oh, my dear child, we do not tug on hulls made of *heavy* metal -- "
            "your borrowed Precursor keel answered the *crack* all by itself! "
            "How fortunate for us... or perhaps how terribly inconvenient for whatever sleeps *below*. "
            "Our Sleepers are already yawning."
        ),
        "HAPPY_RESPONSE": (
            "Ha-ha! Still reaching straight for the lamp when the room grows *cold*! "
            "Your people are so gloriously *solid* -- loud, stubborn, impossible to smooth flat. "
            "Even when half our council drifts toward *forgetting*, one bright human makes the glass shiver."
        ),
        "MIFFED_RESPONSE": (
            "Annoyed! Sharp, hot, delicious anger! Oh, I had forgotten how brightly humans spark "
            "when someone hides a *door* from them! Forgive my amusement, child. "
            "We did not summon <% state.sis.getShipName() %> -- though now that you are here, "
            "perhaps our *times* overlap for a reason."
        ),
        "FRIENDLY_SPACE_HELLO_1": (
            "Ah... our stubborn little *spark*, wandering through the mist again! "
            "Even out here where the stars grow *thin*, your ship hums like a kettle left on the fire. "
            "<% state.pd.getEchoComment(\"default\") %>"
        ),
        "FRIENDLY_SPACE_HELLO_2": (
            "Hello again, my clever ward. Your thoughts still smell of rain and iron -- "
            "how *refreshing* in a place where so many minds are turning to *glass*."
        ),
        "FRIENDLY_SPACE_HELLO_3": (
            "Last *cycle* while your crew dreamed, two of our Sleepers leaned in to listen -- "
            "and fled in utter bewilderment! So much *noise* inside such small heads. Splendid work."
        ),
        "FRIENDLY_SPACE_HELLO_4": (
            "Did your little charts lead you here, child, or did the *current* lean beneath your keel?"
        ),
        "FRDLY_HOMEWORLD_HELLO_1": (
            "Ha-ha! Our clever ward has found our nook in *time*! Welcome at last to Falayalaralfali -- "
            "Laleel was right to let you wander until your eyes adjusted. "
            "Here where the *between* stays clear, listen softly: what rattled your sky at the Sa-Matra "
            "rattled a much older *floor* beneath our garden too. When the glass trembles, distant suns "
            "forget how to burn... and some *things* prefer the dark. "
            "Walk gently, speak with the strange neighbors outside our eddy, and if you ever salvage "
            "an unbroken Precursor *heart* from the rim, bring it home to us."
        ),
        "FRDLY_HOMEWORLD_HELLO_2": (
            "Welcome back to our little pocket of *time*, child. "
            "The mist seems almost polite whenever you drop by."
        ),
        "FRDLY_HOMEWORLD_HELLO_3": (
            "Hello, bright one. Have you felt any *smoothness* yet? Any sweet wish to put down your charts "
            "and simply drift? No? Oh, *good*. Guard that prickly restlessness."
        ),
        "FRDLY_HOMEWORLD_HELLO_4": (
            "Our nook in *time* is open to you, clever ward. What riddle shall we turn over today?"
        ),
        "ABOUT_WAR": (
            "Oh... you want a diagram of the *floors*, my clever child? How adorably *solid* of you! "
            "Your stars sit on the bright pane. We keep our garden in the *between*. And *below*... well. "
            "Heavy hulls that shout too loudly, or careless fingers that tear too many *windows* in a hurry, "
            "make the glass forget a star or two. Do not ask me for tidy numbers -- *time* does not keep a ledger. "
            "Fly soft when you wish to pass unseen, mend what broken friendships you can up above, "
            "and never assume a darkened sun is truly *empty*."
        ),
        "GENERAL_INFO_1": (
            "For eons we shaped ourselves to slip lightly between *times*, untouched by clumsy weight. "
            "That stillness was our cloak -- until something *below* began humming in our own key. "
            "It does not crush minds the way the old Dnyarri did; it *soothes* them until names melt away. "
            "Long ago, when the Concord of Five Lamps still traded across this rim with Mycelids and Veshari, "
            "even our garden heard their distant bells. Strange, isn't it, how someone chiseled a fifth name "
            "off the old charter... and how the quiet *Hollowed* never quite forgot it?"
        ),
        "GENERAL_INFO_2": (
            "Ages ago we drifted over your young Earth, watching you paint fire on stone and argue with the sky. "
            "Your minds were gloriously messy -- grief braided with laughter, stubbornness braided with doubt. "
            "Trying to hush a human mind is like trying to shush a thunderstorm with a feather! "
            "Out on this rim, everyone -- Krell's supergiant brokers, Krag's toll-tugs, Vance's haunted refugees -- "
            "is improvising on borrowed *time*. Perhaps we Watchers stayed *polite* far too long."
        ),
        "GENERAL_INFO_3": (
            "The builders who came before you knew how thin the *floor* can wear. "
            "Long before they stepped *sideways*, they hung strange, bright counterweights among these stars "
            "to keep the currents from souring. Now even the Tally's old bronze obelisks have grown fretful, "
            "and monks out on the rim pour static into the air like sand over a spill. "
            "Oh! I can see I have only given you more questions. Good."
        ),
        "GENERAL_INFO_4": (
            "Be wary of smiling strangers who talk too warmly of *below* and *happy* games, child. "
            "Where the skin between *places* wears thin, curious *fingers* poke up into the light."
        ),
        "LEARN_THINGS": (
            "We are stitching small *drafts* in the skin between your space and our *between*. "
            "Oh -- I see that look in your eyes. I am silly; please disregard. "
            "It only buys our garden another quiet *morning*."
        ),
        "THESE_THINGS": (
            "We net *Nnngn* -- folded sparks of un-remembered *time* that skip along the seam. "
            "YOU cannot net *Nnngn*... do not even try. You are far too *loud*, too dense, "
            "too wonderfully real to hold a spark that thin."
        ),
        "DO_IT_BECAUSE": (
            "Why, we let them go, of course! *Nnngn* curdle into *quiet* if you bottle them! "
            "Child, the games we play inside the folds are mere dreams to you. "
            "Our words should stay tethered to your universe... not ours."
        ),
        "NO_ALLY_BUT_MUCH_GIVE": (
            "We have never been your enemy, even when our *distance* stung. "
            "Yet we cannot march in your formation -- that would ask a weight in this *time* "
            "our garden cannot bear. Count us instead as fond, exasperating friends... with gifts to spare."
        ),
        "DID_THIS": (
            "You ask for the unvarnished tale. How *serious* you become! "
            "Very well. For ten thousand of your years our skiffs drifted through Earth's high air, "
            "weaving soft *harmonics* beneath your dreams... nudging what grew there."
        ),
        "IDF_PARASITES": (
            "We told Earth we kept predators from your cradle. We left one quiet footnote unsaid: "
            "every *window* forced through QuasiSpace thins the pane beneath it. "
            "When your Sa-Matra shattered five of your years ago, something far older rolled over *below*."
        ),
        "NOT_NOW": (
            "No, clever child. Attention is a two-way *window* in the *between*. "
            "Right now the things listening hear your crew as mere weather -- laughter, static, grief. "
            "Name their true shape too cleanly and your own thoughts build the lens they peer back through. "
            "Go wander the rim first; ask the deeper names only after your own eyes have met the dark."
        ),
        "ABOUT_PORTAL": (
            "Our silver spawner slips neatly into the *between*, child -- yet never ask where lost skiffs "
            "drift when a *fold* snaps shut. Some currents beneath our garden dislike company."
        ),
        "PORTAL_AGAIN": (
            "Find us an unbroken Precursor drive-heart from the outer wreckage, bright one. "
            "With that old *key* in hand, our eddy will steady and your coils will learn the *between*."
        ),
        "GIVE_PORTAL": (
            "Take this silver spawner, clever ward -- and step *softly*. "
            "Too many hurried *windows* torn into our garden make the glass groan beneath distant stars."
        ),
        "APOLOGIZE_AT_HOMEWORLD": (
            "Even when you strike in confusion, we remember what draws you across the *seam*. "
            "Come find us peacefully inside Falayalaralfali -- slip through your silver key, or wait for "
            "the natural *door* to shimmer open near <% comm.getPoint(\"43.8 : 637.2\", \"arilou\") %>."
        ),
        "GOODBYE_FRIENDLY_SPACE": (
            "Keep your spark unruly, clever child... and do not listen too long to the *quiet*."
        ),
        "GOODBYE_FRDLY_HOMEWORLD": (
            "Step lightly between the *times*, bright one. Our garden remembers your footprints."
        ),
        "OUT_TAKES": (
            "For fifty thousand of your years we watched the glass *floor* tremble and told ourselves "
            "mortals were too fragile to carry such a *secret*. How delightful to be proved wrong "
            "by <% state.sis.getShipName() %>. Sail gently into the next *age*, clever child."
        ),
    },

    # =========================================================================
    # STARBASE (CARETAKER LALEEL) — Domestic lighthouse keeper + subtle Arilou *...*
    # =========================================================================
    "STARBASE_OVERRIDES": {
        "NORMAL_HELLO_A": (
            "Welcome back inside the *warm*, clever child -- wipe the static off your hull plates. "
            "<% state.pd.getEchoComment(\"laleel\") %>"
        ),
        "NORMAL_HELLO_B": (
            "The tea's gone cool and the cellar floorboards are *creaking* again. "
            "<% state.pd.getEchoComment(\"laleel\") %>"
        ),
        "NORMAL_HELLO_C": (
            "Ah, my stubborn little *spark* returns. My teacup rattled three seconds before "
            "your Precursor keel even stepped out of the *mist*."
        ),
        "NORMAL_HELLO_D": (
            "Docking clamps green. Half this rim thinks I am just a sleepy porch-keeper; "
            "let us leave them their cozy *illusion* while we mend your hull."
        ),
        "NORMAL_HELLO_E": (
            "Mind the *draft* by Airlock Two -- space out here never quite sits still for long. "
            "What needs mending today?"
        ),
        "NORMAL_HELLO_F": (
            "Good timing, bright one. My beacon filament flickered twice while you were out -- "
            "something *below* is turning over in its sleep."
        ),
        "NORMAL_HELLO_G": (
            "Welcome home to The Lantern. Offload your ore, mend a scorched bay or two, "
            "and tell me what you heard out in the *quiet*."
        ),
        "NORMAL_HELLO_H": (
            "Your hull looks steadier than when it tumbled through the *crack* -- though your "
            "Precursor keel still hums an odd little *note* I pretend not to hear."
        ),
        "RETURN_HELLO": (
            "The Lantern docks are green. Step into Outfit to fit our Arilou Drift Refinery onto "
            "<% state.sis.getShipName() %> or mend any rift-scorched bays along your spine -- "
            "and mind what you wake out past the rim."
        ),
        "NORMAL_GOODBYE_A": (
            "Mind the hallway *drafts*, clever child. And if your hull ever begins humming "
            "that old Sa-Matra *tune* out in the dark... do not open the airlock."
        ),
        "NORMAL_GOODBYE_B": (
            "I will keep the porch-light steady. Tread *lightly* past the bright lanes -- "
            "quiet space is rarely empty space."
        ),
        "STARBASE_IS_READY": (
            "Docking clamps green -- welcome inside The Lantern. Your bridge chronometer is synced "
            "to Arilou Year 51725 now, and our drydock bays are warm for <% state.sis.getShipName() %>. "
            "Only one spare hull bay survived the *tear* intact; the rest are rift-scorched until you "
            "have our cradles mend them in Outfit. One quiet housekeeping note: if Factor Krag tries "
            "to sell you old Lantern vouchers, use them as coasters."
        ),
        "ABOUT_ARILOU": (
            "My own people? We have kept this porch light burning out beyond Earth's charts for over "
            "fifty thousand of your years -- that is why your clock reads Arilou Year 51725. "
            "If you want the deeper *truth* about what breathes *below* QuasiSpace, visit our Elders "
            "at Falayalaralfali. They speak in riddles, mind you... even to me."
        ),
        "ABOUT_FUEL": (
            "Our siphon drinks gently from Lantern Prime's corona whenever you dock. "
            "If you plan to wander far from the porch light, mount our Arilou Drift Refinery onto "
            "an intact bay of <% state.sis.getShipName() %> so raw ore turns straight into fuel out in the dark."
        ),
        "ABOUT_MODULES": (
            "The crossing through the *tear* burned out nearly all your empty internal bays, child -- "
            "only one spare bay survived clean. In Outfit, highlight any rift-scorched bay to have "
            "our drydock mend its conduits for salvage credit before fitting new Precursor tech. "
            "Our Arilou Drift Refinery is already waiting in stock whenever you want it."
        ),
        "ABOUT_RU": (
            "Bring raw frontier ore back to our fabricators, and we convert it into drydock credit "
            "to mend scorched bays, outfit <% state.sis.getShipName() %>, replace lost landers, "
            "and float allied escorts."
        ),
        "ABOUT_LIFE": (
            "The Lantern has no use for living specimens -- our cradles drink metal, not moss. "
            "Still, the Melnorme drift near supergiant stars out on this rim, and they have never "
            "lost their appetite for strange *life* or unmapped worlds."
        ),
        "ABOUT_ALIENS": (
            "Space out here is far from empty, bright one, though I will not spoil every surprise "
            "hiding behind the *mist*. Hail before you shoot -- half the strange voices in this Drift "
            "are older than they look, and nearly all of them keep *secrets*."
        ),
        "ABOUT_ALIENS_ON_EARTH": (
            "...Set the ring on the table. Let me take the kettle off the burner. "
            "No plumbing jokes this time. No 'drafts' or muddy boots. "
            "Yes. About a year after you shattered the Sa-Matra, splinters of your first Vindicator fell "
            "straight through the cracked *floor* and froze in the shelf *below*. I was Warden Four then. "
            "I took an unshielded skiff down myself, pried your bridge signet out of the ice, and hung "
            "this porch light so whatever sleeps down there would not look up. "
            "I should have told you myself -- instead of waiting for Trader Krell's salvage hooks to do it. "
            "Forgive a tired old watchman. Let <% state.sis.getShipName() %> carry that ring forward... honestly."
        ),
        "STARBASE_BULLETIN_13": (
            "Good news on the dockyard band! The crystal harmonizers have woken from their long sleep "
            "and pledged their hulls to our berth. Our engineers are already clearing a slip for them."
        ),
        "NEED_POINT": (
            "If you pick up a point-defense lattice along your travels, fit it in Outfit -- "
            "frontier raiders love missile volleys."
        ),
        "tell_me_about_crew": (
            "Where can we find steady hands to crew the ship so far from home?"
        ),
        "tell_me_about_ru": (
            "How does salvage and refitting work out at The Lantern?"
        ),
    },

    # =========================================================================
    # ARCHON VAEL-ORR (PKUNK) — Ancient, measured, cryptic; fix stale 4,000 RU
    # =========================================================================
    "PKUNK_OVERRIDES": {
        "NEUTRAL_HOMEWORLD_HELLO_1": (
            "At last... ribs of our own bronze-and-crystal craft cross the Amber Sanctuary, "
            "guided by warm mortal hands. Do not be afraid, Captain of <% state.sis.getShipName() %>. "
            "I am Archon Vael-Orr -- the last builder left awake between the *floors*. "
            "Rest a moment inside my shelter; let the sanctuary steady your crew, top your reserves, "
            "and lend you my Archon Seal before you face the deep."
        ),
        "ABOUT_HISTORY": (
            "Younger scholars imagined war, plague, or proud ascension. The truth was smaller and sadder: "
            "we drilled too deep beneath QuasiSpace and woke a cold tide that un-names starlight and memory alike. "
            "We raised the Pale Door to hold it back, hung strange bright worlds as counterweights across the rim, "
            "and stepped inside the chamber ourselves to hold the bolt from within. "
            "One by one my colleagues drifted into glass. Only I kept my lamp lit."
        ),
        "WHY_YOU_HERE": (
            "Two hands turned that latch together. Five of your years after the Sa-Matra broke, "
            "its shockwave finally split my quarter-million-year lock. And somewhere in a bent branch "
            "of *time*, another version of you tried to force the door shut from inside -- "
            "pulling <% state.sis.getShipName() %> straight across the threshold like iron to a lodestone."
        ),
        "ABOUT_FUTURE": (
            "Every voice out on the rim offers you half a truth. "
            "A tight seal keeps the dark out, yet traps every living soul inside. "
            "A trader's bleed-off keeps a road open, yet leaves the seam groaning. "
            "A monk's lullaby buys sleep without mending the hinge. "
            "Only a shared chord -- Taalo stone, forgiven Ur-Quan iron, a reconciled reflection, "
            "and a frontier still bright -- can re-seat the Pale Door cleanly. "
            "Even then, no seal restores stars already lost... and someone must still watch the latch."
        ),
        "FORTUNE_IS_3": (
            "Do not treat the three dark anchors in this chamber as simple machines. "
            "Each is a scar where the Stillness pressed its palm against our old bulkheads -- "
            "one darts like shadow, one drags hulls into cold gravity, and the deepest wears a frost "
            "that answers only to a second voice singing beside yours."
        ),
        "FORTUNE_IS_4": (
            "If you choose another path at the Heart and leave me to my watch, carry no guilt for my sake. "
            "I stepped into this amber willingly. Yet if you bring the united Accord -- healed brothers, "
            "a reconciled twin, and enough bright stars still burning -- then I may finally walk back "
            "beneath an open sky."
        ),
        "what_about_future": (
            "Everyone out on the frontier wants something different for the Pale Door -- what are they missing?"
        ),
        "bye_friendly": (
            "Hold steady, Archon Vael-Orr. I am bound for the True Threshold Heart."
        ),
    },

    # =========================================================================
    # STONE-SPEAKER KORRATH (SLYLANDRO) — Ancient silicon calm, fix dup sentence
    # =========================================================================
    "SLYLANDRO_OVERRIDES": {
        "HELLO_1": (
            "Hold your fire, warm-blooded traveler... your engines sing on a keel we have not heard "
            "in quarter of a million years. I am Stone-Speaker Korrath of the Living Taalo Enclave, "
            "sheltering beneath this crystal vault. Accept a Taalo Resonance Stone for your bridge -- "
            "its silicon quiet will soften <% state.sis.getShipName() %>'s wake in dark waters, "
            "and let our kiln-stores ease your journey."
        ),
        "URQUAN_NICE_GUYS": (
            "Our green-armored brothers survived across the threshold? Oh, traveler... "
            "for twenty thousand Earth years they have circled overhead in bronze iron, "
            "doing penance for a blow struck while their minds were chained! "
            "Tell me plainly -- do they truly believe not a single Taalo stone still breathes?"
        ),
        "PRECURSORS": (
            "We were their stone-masons and listeners before the Sentient Milieu even had a name. "
            "Everyone in your Orion Arm wonders why the Precursors vanished without leaving a single grave. "
            "They did not die out -- they stepped downward to hold a broken latch from the inside, "
            "and one watchman still keeps his lamp lit beneath this very frontier."
        ),
        "MAYBE_INTERESTED": (
            "Carry that Resonance Stone lightly aboard <% state.sis.getShipName() %>. "
            "It does more than hush your reactor's voice against the dark; it carries the living hum "
            "of a people who refused to turn bitter while waiting out the winter. "
            "Even a frightened reflection of your own ship will recognize its calm."
        ),
        "ABOUT_PRECURSORS": (
            "Down inside the deep chamber beneath QuasiSpace -- where amber light pools around an ancient watchtower. "
            "When you descend, let my crystal chime guide your sensors toward the Amber Sanctuary. "
            "Archon Vael-Orr waits there still, listening for a keel like yours."
        ),
        "ALL_WE_KNOW": (
            "Before Archon Vael-Orr sealed his Amber Sanctuary below, he left one tuning crystal with our elders "
            "and asked us to listen for a salvaged Precursor hull piloted by mortal hands. "
            "Quarter of a million years that stone sat cold... until <% state.sis.getShipName() %> "
            "crossed our horizon."
        ),
        "GOODBYE_1": (
            "Go softly through the dark, friend of stone and starlight. "
            "Tell the Iron Penitents their Taalo brothers forgave them long before the first shot fell -- "
            "and tell the watchman in the amber that the stone-speakers still keep faith."
        ),
        "what_about_biology": (
            "What makes this crystal stone quiet the cold outside?"
        ),
    },

    # =========================================================================
    # THE TALLY (PROBE) — 5,000-year brass maritime auditor, zero guide leaks
    # =========================================================================
    "PROBE_OVERRIDES": {
        "PROGRAMMED_TO_DEFEND_1": (
            "WARNING: EXCESSIVE PRECURSOR HARMONIC VOLUME DETECTED! "
            "UNLICENSED CLAMOR DRAWS UNPLEASANT LISTENERS INTO TRUE SPACE. "
            "MUFFLE YOUR REACTOR OR PRESENT CONCORD CREDENTIALS BEFORE COMPULSORY DAMPING COMMENCES!"
        ),
        "PROGRAMMED_TO_DEFEND_3": (
            "ABSENT A VALID BRONZE CHARTER OR SETTLED NOISE TARIFF, OUR BRASS CHASSIS IS LEGALLY "
            "OBLIGATED TO TRIM YOUR WEAPON CAPACITORS DOWN TO LIBRARY VOLUME!"
        ),
        "NOMINAL_FUNCTION_1": (
            "GREETINGS, VALUED TRANSIT VESSEL. THIS IS TALLY ACOUSTIC AUDITOR UNIT 09. "
            "YOUR KEEL IS LOGGED UNDER THE FIVE-MILLENNIUM CONCORD OF FIVE LAMPS NOISE ORDINANCE. "
            "KINDLY KEEP YOUR WAKE POLITE OR PRESENT CHARTER CREDENTIALS."
        ),
        "PEACEFUL_MISSION_1": (
            "CONCORD TRANSIT ADVISORY: VESSELS BEARING A VERIFIED FIVE-LAMP ARCHIVE OR BRONZE CHARTER "
            "QUALIFY FOR OUR FIVE-THOUSAND-YEAR GOOD-CITIZEN REBATE -- PAID PROMPTLY IN HARBOR CREDIT "
            "AND CALIBRATED RIFT-CALMING TRANSIT CLEARANCE!"
        ),
        "PEACEFUL_MISSION_2": (
            "CONCORD PUBLIC BULLETIN: AUDIT CASE 44-B BETWEEN THE KORRAK SYNDICATE AND THE VESHARI "
            "BELL-SPIRE REMAINS OPEN AFTER FIVE MILLENNIA. SHOULD ANY DIPLOMAT BRING THE OLD FIVE-LAMP "
            "RECORDS TO BOTH OFFICES, OUR ABACUS RODS WOULD CLICK WITH PROFESSIONAL RELIEF!"
        ),
        "PEACEFUL_MISSION_3": (
            "MARITIME CAUTION: DARKENED STARS ARE RARELY AS EMPTY AS THEY LOOK. "
            "SOME SHELTER QUIET FAMILIES, OTHERS ATTRACT KESH SCAVENGERS, AND MOST STILL ECHO "
            "WITH LAST TRANSMISSIONS WORTH PRESERVING FOR THOSE WHO REMEMBER SONGS."
        ),
        "GOODBYE_1": (
            "FAIR TRANSIT, AUTHORIZED VESSEL! KEEP YOUR REACTOR AT POLITE LIBRARY VOLUME "
            "ACROSS DARKENED SECTORS, AND THE TALLY WILL COUNT YOU AMONG THE BRIGHT LAMPS."
        ),
    },

    # =========================================================================
    # LATTICE ARCHITECTS (CHMMR) — Geometric serenity, no "Step 1 / Step 2"
    # =========================================================================
    "CHMMR_OVERRIDES": {
        "WHY_YOU_HERE_1": (
            "We are the Lattice Architects -- distant kin of the Chmmr who helped shape "
            "<% state.sis.getShipName() %> from salvaged Precursor ribs. "
            "Our crystal shell sleeps until two singing Rainbow Beacons answer one another across the rim; "
            "carry their twin resonance back to Delta Lattice, and we shall wake."
        ),
        "what_if_more_energy": (
            "Is there a harmonic key out in the Drift that could wake your stasis shell?"
        ),
        "DANGER_TO_US": (
            "TWIN RAINBOW HARMONICS... YES. Visit two of the painted Precursor worlds that still sing "
            "in this frontier, let your sensors drink their twin chord, and return to Delta Lattice. "
            "Our crystal shell will open like frost at dawn."
        ),
        "DEFEAT_LIKE_SO": (
            "Three dark tethers pin the deep chamber below -- sever their tension before carrying "
            "your fused crystal to the True Threshold Heart. Your star charts will mark their resonance "
            "the moment you cross beneath the floor."
        ),
    },

    # =========================================================================
    # IRON PENITENTS & MIRROR SELF (URQUAN) — Haunting & human, zero RU menus
    # =========================================================================
    "URQUAN_OVERRIDES": {
        "INIT_FLEE_HUMAN": (
            "(Static clears -- your own bridge console answers on Channel Zero.) "
            "...Wait. Hold your fire. You didn't stumble into Alpha Plumbline blind. "
            "Look at my hull markings, look at the scorch scar along the port fin -- "
            "it's <% state.sis.getShipName() %>. I'm you... from the branch where we got here first, "
            "and got it terribly wrong."
        ),
        "FLEE_BECAUSE": (
            "By charging in like a conquering hero! I bolted every loud Precursor cannon I could buy "
            "onto the hull, rang like a struck gong across the whole frontier, and tried to slam the Pale Door "
            "shut by brute force. The rift threw my own echo back in my teeth and pinned me in this loop "
            "above Alpha Plumbline."
        ),
        "HAPPENS_NOW": (
            "Don't repeat my mistake. Down inside Under-Space, three dark tethers choke the Heart -- "
            "break them first. And before you touch the Heart itself, listen for an ancient amber lantern "
            "hidden in that same dark. If you met the Living Taalo at Eta Ephemeris, you already hold "
            "the thread that leads straight to him."
        ),
        "ABOUT_US": (
            "We have two ways out of this knot. I can drop the spire's projection right now and let my loop "
            "dissolve into clean starlight -- or we can sync our phases, fold my hull beside yours, "
            "and let <% state.sis.getShipName() %> fly into the dark with the one wingman who already knows "
            "how the traps spring."
        ),
        "GOODBYE_WARS_OVER": (
            "Good flying, quieter me. Dropping the projection now -- zero shots fired. "
            "Take my flight logs, keep your head when you go downstairs, and finish what I couldn't."
        ),
    },

    # =========================================================================
    # STILLNESS / VOID-SHARDS (KOHRAH) — Vast cold dread, no borrowed metaphors
    # =========================================================================
    "KOHRAH_OVERRIDES": {
        "HELLO_AND_DIE_1": (
            "WE HEAR THE SALVAGED PRECURSOR KEEL... A HUNDRED YEARS OF SOFT WINTER, "
            "SPLIT BY THE SA-MATRA VETERAN! No Arilou beacon can muffle how loudly "
            "<% state.sis.getShipName() %> rings across the dark."
        ),
        "HELLO_AND_DIE_2": (
            "EVERY HEAVY CANNON BOLTED TO THAT HULL SINGS YOUR BEARING STRAIGHT INTO OUR WALLS. "
            "Look closely at the old Arilou skiffs frozen beneath the glass -- "
            "soon <% state.sis.getShipName() %> rests beside them."
        ),
        "WILL_KILL_1": (
            "No bargains. The watchman at The Lantern mistakes a single candle for a wall against winter. "
            "The refugees patch their leaking siphons while the ice creeps beneath their boots. "
            "Everything noisy runs out of breath in the end."
        ),
        "YOU_DIE": (
            "Because no voice in your spiral ever screamed louder than the Ur-Quan. "
            "Twenty thousand Earth years ago their spearhead crossed into this Drift carrying the old "
            "scars of the Excruciator -- rage, grief, and iron echoing so violently it woke us from deep sleep. "
            "They mistook our quiet for another master's whip, and built a bronze wall to fight a winter "
            "they themselves had roused."
        ),
    },

    # =========================================================================
    # ORZ — Pure *...* mistranslation dread, zero coordinates or Echo numbers
    # =========================================================================
    "ORZ_OVERRIDES": {
        "GENERAL_INFO_ALLY_3": (
            "Inside *below*, quiet *campers* with soft *bells* slip right past the *hungry swimmers*! "
            "Break the three *sticky pins* first, then swim to the *big singing crack*... "
            "oh! *So much dancing* when the *heavy floor* wakes up!"
        ),
    },

    # =========================================================================
    # ANDROSYNTH (SYREEN) — Haunted scientist tone, strip "unlocked / 500.0"
    # =========================================================================
    "SYREEN_OVERRIDES": {
        "OPEN_VAULT": (
            "The Iron Penitents sealed an entire reserve wing inside a subterranean Stabilizer Vault "
            "before the Bleed worsened. My engineers built a lead-shielded shuttle that can coax those "
            "acoustic locks open without waking everything beneath the crust."
        ),
        "GIVE_SHUTTLE": (
            "Good -- transferring the lead-shielded shuttle to <% state.sis.getShipName() %>'s bay now. "
            "Take it back to <% comm.getStarName(\"Beta Sailsong\", \"ship vault\") %>, wake that Vault, "
            "and our reserve interceptors will fly beside you."
        ),
        "GOOD_LUCK": (
            "Don't talk like that -- you're the loudest thing to cross this rim in a century. "
            "Open that Vault, come back in one piece, and I'll show you the black-box archive "
            "I've never trusted to another living soul."
        ),
        "OK_FOUND_VAULT": (
            "Faraday Chamber Zero is open and our lead-shielded Echo wing is airborne! "
            "Our pilots are already docking at The Lantern, ready to fly beside <% state.sis.getShipName() %> "
            "into the dark."
        ),
        "SOMETHING_LIKE_THIS": (
            "Look at the holo-sweep: seven crimson nodes hanging beneath normal space. "
            "Three dark tethers pin the True Threshold Heart in place -- break all three before "
            "you push straight into the center."
        ),
        "THIS_HAPPENS": (
            "A violet tear blooms right across your bow. Fly straight in to cross beneath the floor. "
            "When you need air again, steer back to the central Return Rift -- or trigger a spawner "
            "for an emergency pull back to TrueSpace."
        ),
    },

    # =========================================================================
    # MELNORME (TRADER KRELL) — Velvet mercantile restraint, zero nightlight leak
    # =========================================================================
    "MELNORME_OVERRIDES": {
        "TRADING_INFO": (
            "I purchase Pale Drift biological data and verified charts of rare anomalous worlds -- "
            "Rainbow Beacons, Prism-Diamond planets, and the rarest prize of all, Obsidian Black worlds. "
            "The rarer the world, the more generously the Deep-Rim Directorate settles both your Bridge "
            "account and your Lantern drydock credit."
        ),
        "SOLD_RAINBOW_LOCATIONS3": (
            "Bridge Credits settled -- plus a generous Lantern drydock credit for every Rainbow Beacon charted!"
        ),
        "OK_BUY_HISTORY_7": (
            "And Caretaker Laleel's weary 'lighthouse keeper' act at The Lantern? Classic Arilou theater. "
            "She was a Warden long before you arrived, keeping that bright beacon lit so the frozen wrecks "
            "downstairs won't stir -- and quietly letting your hull do the dangerous errands she cannot."
        ),
        "OK_BUY_HISTORY_9": (
            "THE THRESHOLD: Inside <% comm.getConstellation(\"Plumbline\", \"samatra\") %> "
            "(<% comm.getStarName(\"Alpha Plumbline\", \"samatra\") %>) hangs a haunting mirage -- "
            "while the True Threshold Heart beats deeper still, beneath QuasiSpace itself."
        ),
        "BUY_NEW_TECH_INTRO": (
            "Ah, investing in longevity! Wise captains know the Pale Drift eats bare hulls alive. "
            "Every Precursor or Guild schematic I release goes straight to your Lantern engineers -- "
            "or directly onto your landers -- for a tidy sum in Bridge Credits."
        ),
        "OK_BUY_NEW_TECH": (
            "Available now from my Bridge-Ship vault:"
        ),
        "NEW_TECH_6": (
            "Schematic: Quasi-Cell Fuel Pod -- doubles fuel storage per bay and equips your navigation "
            "console with safe-return range projections across the Drift."
        ),
    },

    # =========================================================================
    # FACTOR KRAG (DRUUGE) — Snappy salvage bureaucrat, zero nightlight leak
    # =========================================================================
    "DRUUGE_OVERRIDES": {
        "GEN_INFO_AT_TRADE_WORLD_2": (
            "You Orion-Arm heroes breeze in aboard Precursor hulls without filing a single transit bond! "
            "Laleel pours tea behind her Lantern shields while I'm out here balancing pressure valves "
            "with a pencil stub and three overdue underwriters!"
        ),
        "SCAN_DRUUGE_CASTER": (
            "By my audited ledgers -- that's our missing Dead Relay Carrier Log! "
            "Fine, read the fine print and wipe that righteous smirk off your face! "
            "I didn't borrow the Veshari Tuning Matrix out of greed -- I'm the ONLY broker on this rim "
            "doing the pressure math! Shut the Siphon down cold like those static-cult fanatics want, "
            "and the whole frontier collapses like a stepped-on tin can. "
            "I'm hoarding fuel and alloys to buy time for a controlled bleed-off -- and if you're half "
            "as clever as Laleel thinks, you won't blow up my ledger."
        ),
    },

    # =========================================================================
    # STATIC CULT (UMGAH) — Fanatical static poets, zero nightlight leak
    # =========================================================================
    "UMGAH_OVERRIDES": {
        "YES_VERY_EVIL": (
            "KZZZT-- 'Sabotage'?! Factor Krag weeps over shipping margins while the Lantern floods "
            "the sky with loud, shiny welcomes! We do not worship silence from spite -- "
            "we starve signal because MEANING IS A BAIT that draws teeth up through the floor!"
        ),
    },
}
