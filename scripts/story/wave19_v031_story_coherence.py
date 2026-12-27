# -*- coding: utf-8 -*-
"""Pale Drift v0.31 — Story Coherence, Mystery Pacing, Arch-Scrambler Null-Nine & True Heart Parley.

Unifies Beginning -> Middle -> End across all 19 Pale Drift factions, 5 Story Interludes,
and planetary discovery logs:

1. Beginning & Interludes (Pillar 1):
   - Eliminates Caretaker Laleel's early personality/hull-crack contradictions in commander.txt,
     keeping her 100% in her wry, cryptic 50,000-year Arilou porch-keeper voice (*...*).
   - Strengthens STARBASE_IS_READY & MUST_DEFEAT in starbase.txt so Laleel organically gives the
     Captain three non-spoilery Act I bearings (Quiet Rim flutter on Planet VI, Melnorme traders
     at supergiants, and the Watchers' nook in QuasiSpace).
   - Rewrites all 5 Story Interludes (WAVE19_INTERLUDES) for authentic voice, three-century
     First-Hush canon, zero premature spoilers, and inclusion of Archon Vael-Orr & all 4 endings.

2. Middle Act Q&A Coherence & Ghost-Plot Removal (Pillar 2):
   - Repairs every non-sequitur Q&A branch in Lattice Architects (chmmr.txt) and Iron Penitents
     (urquan.txt) so every player question receives a direct answer first while preserving
     all World Bible cross-faction links.
   - Fixes Iron Penitent INIT_HELLO timescale ('Twenty thousand Earth years ago', never 'Centuries ago').
   - Rewrites Chief Vance (syreen.txt) into a pure First-Hush & Abyssal Siphon black-box
     investigation — purging leftover SC2 Mycon/volcano cruft and removing greeting/Mirror spoilers.
   - Unifies Eta Ephemeris around the Iron Penitent Cordon + Living Taalo Enclave (Stone-Speaker
     Korrath & Taalo-Precursor Phase Lens), while Alpha Ephemeris's Orz grant the Orz Phase Key
     and keep their *double camper* comedy without spoiling Alpha Plumbline.
   - Features Arch-Scrambler Null-Nine at the Beta Shoalstar Static Cult Abbey (umgah.txt) and
     retires vestigial 'Echo Translator' Dnyarri mind-control holdovers.
   - Replaces ALL-CAPS meta tutorial planetary surface reports with immersive shipboard logs.

3. Climax & True Threshold Heart Parley (Pillar 3):
   - Connects Alpha Plumbline directly to Under-Space: your Mirror explains why Alpha Plumbline
     anchors the upper Pale Door hinge and transmits the Under-Space bearing (500.0 : 540.0)
     to Archon Vael-Orr's Amber Sanctuary.
   - Re-casts the True Threshold Heart encounter (talkingpet.txt + PD19_INTERACTIVE_CLIPS) into
     a face-to-face final philosophical confrontation with The Voice of the Stillness, reacting
     dynamically to your Moral Clock, Echo, Requiems, Mirror, and Vael-Orr before you choose
     your ending.

4. Terminological Polish (Pillar 4):
   - Sweeps remaining Wave 1-5 'the Bleed', 'Mk II hull', 'century of quiet', and 'Phase Membrane'
     references across all comm & lander files while preserving 100% of <% ... %> Lua calls.
"""
from __future__ import annotations

WAVE19_INTERLUDES = [
    {
        "id": 1,
        "slug": "interlude1",
        "title": "First Jump — Into the Pale Drift",
        "trigger": "First departure from the Lantern system into HyperSpace",
        "wave": "First Jump",
        "image": "/img/cutscene-stillness.jpg",
        "music": "addons/pale-door/base/music/hyper-stillzone.ogg",
        "panels": [
            {
                "frame": 0,
                "tfc": "801830",
                "heading": "FIRST JUMP:\nINTO THE PALE DRIFT",
                "beats": [
                    ("The Lantern's porch-light drops\nbehind you. Ahead lie five hundred\nstars with none of Earth's charts.", 3800),
                    ("Eleven cracked bays line your\nPrecursor spine, yet your keel\nhums steady against the dark.", 3800),
                ],
            },
            {
                "frame": 1,
                "tfc": "FCA030",
                "beats": [
                    ("Across the quiet bridge, Laleel's\nfaint *thought* brushes your mind\nfrom The Lantern far astern:", 3800),
                    ("'Tread *softly* past the lamp,\nlittle spark -- what tore at the\nSa-Matra listens on both shores.'", 4000),
                ],
            },
        ],
    },
    {
        "id": 2,
        "slug": "interlude2",
        "title": "The Siphon Conspiracy",
        "trigger": "Uncovering the Siphon dispute (Dead Relay, Factor Krag, or Static Cult Abbey)",
        "wave": "Recovered Audit",
        "image": "/img/cutscene-anchors.jpg",
        "music": "addons/pale-door/base/music/hyper-korrak.ogg",
        "panels": [
            {
                "frame": 2,
                "tfc": "D07828",
                "heading": "THE SIPHON DISPUTE:\nPRESSURE AND STATIC",
                "beats": [
                    ("No simple villain runs this rim.\nFactor Krag's frantic Section 4\nledgers tell a starker truth:", 3800),
                    ("Shutting Krag's pressure siphon\ncold would crush forty frontier\nstars under dimensional shear...", 3800),
                ],
            },
            {
                "frame": 3,
                "tfc": "5070B8",
                "beats": [
                    ("...while the Static Cult's white\nnoise was never madness -- it hid\nliving minds from hungry ears.", 3800),
                    ("One cold ping answers from Below.\nThree centuries of fragile hush\n-- cracked wide by the Sa-Matra.", 4000),
                ],
            },
        ],
    },
    {
        "id": 3,
        "slug": "interlude3",
        "title": "The Amber Graveyard",
        "trigger": "After visiting the Arilou sanctuary in QuasiSpace or forging the Abyssal Siphon",
        "wave": "Below QuasiSpace",
        "image": "/img/cutscene-intro-realms.jpg",
        "music": "addons/pale-door/base/music/hyper-chime.ogg",
        "panels": [
            {
                "frame": 4,
                "tfc": "C88830",
                "heading": "BELOW QUASISPACE:\nTHE THREE REALMS",
                "beats": [
                    ("Piecing together the Watchers'\nriddles and deep-phase telemetry,\nyou see what lies beneath the mist.", 3800),
                    ("Under-Space is an amber vault of\nlost rescues: ancient hulls and\nWatch-skiffs frozen mid-prayer.", 4000),
                ],
            },
            {
                "frame": 5,
                "tfc": "982078",
                "beats": [
                    ("Even the Arilou hid the true cost\nof cutting bright shortcuts across\nthe thin floor of QuasiSpace.", 3800),
                    ("TrueSpace, QuasiSpace, Below --\nthree stacked realms resting upon\none cracked Precursor hinge.", 4000),
                ],
            },
        ],
    },
    {
        "id": 4,
        "slug": "interlude4",
        "title": "The Shadow Mirage",
        "trigger": "Unmasking the Shadow Spire at Alpha Plumbline",
        "wave": "Alpha Plumbline",
        "image": "/img/cutscene-threshold.jpg",
        "music": "addons/pale-door/base/music/space-abyss.ogg",
        "panels": [
            {
                "frame": 6,
                "tfc": "5890D8",
                "heading": "ALPHA PLUMBLINE:\nTHE MIRROR KEEL",
                "beats": [
                    ("When the dark spire above Alpha\nPlumbline parts like cold mist,\nit does not reveal a monster.", 3800),
                    ("It reveals your own flagship --\nplate for scorched plate, down\nto your Precursor-ribbed keel.", 3800),
                ],
            },
            {
                "frame": 6,
                "tfc": "A83888",
                "beats": [
                    ("A future iteration of you rushed\nthe Heart by brute force, failed,\nand reached back across the rift...", 3800),
                    ("...pulling you across for one\nsecond chance -- toward the last\nPrecursor waiting down in amber.", 4000),
                ],
            },
        ],
    },
    {
        "id": 5,
        "slug": "interlude5",
        "title": "Descent into Under-Space",
        "trigger": "First plunge into Under-Space ('Below')",
        "wave": "Threshold Descent",
        "image": "/img/cutscene-underspace.jpg",
        "music": "addons/pale-door/base/music/underspace.ogg",
        "panels": [
            {
                "frame": 7,
                "tfc": "B82848",
                "heading": "THRESHOLD DESCENT:\nINTO UNDER-SPACE",
                "beats": [
                    ("You do not dive Below to detonate\na second Sa-Matra -- you dive to\nheal the hinge the first one tore.", 3800),
                    ("Quiet the breach down here, and\nthe expanding dark devouring\nCrateris and Sol halts with it.", 3800),
                ],
            },
            {
                "frame": 8,
                "tfc": "FCA030",
                "beats": [
                    ("Seek the sanctuary deep in amber,\nsever the three Abyssal Tethers,\nand face the Voice in the Heart --", 3800),
                    ("where every bond, song, and mercy\nyou carried across the Pale Drift\nwill shape how both skies heal.", 4000),
                ],
            },
        ],
    },
]


WAVE19_LANDER_OVERLAYS: dict[str, list[str]] = {
    "base/lander/energy/androsynth_ruins.txt": [
        "FATIGUE BLACK BOX 1 -- WARDEN ORDER 44-NULL:\n"
        "Buried inside a lead-lined Androsynth listening post lies an intercepted\n"
        "Arilou Watch dispatch stamped Warden 04 (Caretaker Laleel): 'THE CRATERIS\n"
        "DETONATION CRACKED THE OUTER HINGE. SEAL ALL WARNINGS UNDER ORDER 44-NULL.\n"
        "A LOUD EVACUATION WILL ONLY WAKE MORE OF BELOW.'",
        "PIGGYBACKED FARADAY TELEMETRY:\n"
        "'Five Earth years after the Sa-Matra fell, the Alliance sent a veteran\n"
        "captain in a Precursor-ribbed hull to survey Crateris -- straight into a\n"
        "seam that was already reaching back from this side of the Door.'",
        "CHIEF VANCE MARGIN NOTE:\n"
        "'Never trust a single witness in the Pale Drift. Cross-check at least two\n"
        "Fatigue Black Boxes from the rim wrecks and bring a dimensional phase key\n"
        "to Echo Vault so Faraday Chamber Zero can test the whole truth.'",
    ],
    "base/lander/energy/burvixcaster.txt": [
        "FATIGUE BLACK BOX 2 -- DEAD RELAY DUAL RECORDING:\n"
        "Two clashing feeds share this scorched neutronium spool. Feed One (Arilou\n"
        "Watch): 'THE SA-MATRA SHOCK FRACTURED THE QUASISPACE FLOOR. HOLD THE\n"
        "LANTERN NIGHTLIGHT STEADY -- SOMETHING BELOW JUST REACHED BACK THROUGH!'\n\n"
        "Feed Two (Factor Krag Audit Memo 99-B): 'STATIC CULT MONKS CHOKED OUR\n"
        "RELAYS IN VIOLATION OF SECTION 4! ABRUPT SIPHON SHUTDOWN IMPLODES FORTY\n"
        "SYSTEMS!' Four seconds of dead silence follow -- then a cold ping below.",
    ],
    "base/lander/energy/urquanwreck.txt": [
        "FATIGUE BLACK BOX 3 -- PENITENT DREADNOUGHT RECORDER:\n"
        "This heavy flight recorder undercuts every tidy rumor on the rim: 'LOG\n"
        "ENTRY: A KORRAK FUEL BARGE QUIETLY VENTED FOUR HUNDRED TONS OF COOLANT AT\n"
        "A LOSS TO STEADY THE LANTERN TETHER; KRAG LOGGED IT AS SPOILED CARGO.\n"
        "SECOND ENTRY: STATIC CULT WHITE NOISE TURNED SIX VOID-SHARD TENDRILS BACK\n"
        "FROM OUR HULL. THEIR LULLABY ACTUALLY WORKS.'",
        "ANCHOR CORE & RECORDER SECURED:\n"
        "Your lander hoists both the intact Precursor-forged Anchor Core and the\n"
        "neutronium flight recorder aboard. Chief Vance at Echo Vault will want to\n"
        "cross-check this flight recorder, while Falayalaralfali seeks the Core.",
    ],
    "base/lander/energy/taalodevice.txt": [
        "TAALO-PRECURSOR PHASE LENS:\n"
        "Beneath the cleared Iron Penitent watch-moon rests a faceted basalt-crystal\n"
        "Phase Lens left behind twenty millennia ago when the Living Taalo Ark\n"
        "slipped into Eta Ephemeris. Serving alongside Korrath's Resonance Stone\n"
        "or the Orz Phase Key, it gives Chief Vance a clean phase anchor for Below.",
    ],
    "base/lander/energy/sundevice.txt": [
        "ABYSSAL SIPHON PROJECTOR:\n"
        "A dual-phase Precursor rift projector braided with living phase-lattice\n"
        "inside Faraday Chamber Zero. Triggered in HyperSpace, it parts the amber\n"
        "floor into Under-Space -- though careless loud transits strain the seam.",
    ],
    "base/lander/energy/chmmrbase.txt": [
        "DELTA LATTICE ORBITAL CRADLE:\n"
        "Crystalline relays ring the sleeping Lattice Architects below. Engraved\n"
        "harmonic proofs show their stasis shell responds only to a twin Precursor\n"
        "Rainbow Beacon chord carried on an active Precursor keel.",
    ],
    "base/lander/energy/chmmrhome.txt": [
        "SURFACE LOG -- SILENT FORGE:\n"
        "The crystalline forge below stands cold under frost-glass -- the creeping\n"
        "Stillness reached this lattice before the hinge could heal. Only the\n"
        "Conduits already stationed at The Lantern remain awake beside us.",
    ],
    "base/lander/energy/urquanbase.txt": [
        "ALPHA PLUMBLINE -- UPPER HINGE SPIRE:\n"
        "The dark spire above Alpha Plumbline dissolves like cold mist, exposing\n"
        "the TrueSpace anchor-head of the Pale Door hinge -- and the phase-locked\n"
        "wake of your own future flagship looping in remorse above the scar.\n\n"
        "Decoded phase vectors point straight beneath the floor to Archon Vael-Orr's\n"
        "Amber Sanctuary at 500.0 : 540.0 and the three Abyssal Tethers guarding\n"
        "the True Threshold Heart.",
        "ALPHA PLUMBLINE -- PHASE ANCHOR CALM:\n"
        "The obsidian spire hums in steady counter-phase above the hinge. Your\n"
        "synchronized reflection no longer fights the lock by brute force -- the\n"
        "bearing into Under-Space lies open below.",
    ],
    "base/lander/energy/motherark.txt": [
        "ANDROSYNTH ECHO ARK:\n"
        "A colossal lead-clad sleeper vessel wedged into the canyon floor.\n"
        "Thousands of preserved Androsynth consciousness-cores wait inside,\n"
        "shielded from the Stillness by humming Faraday cages.",
        "ARK NAVIGATION LOG:\n"
        "'Only an Echo Shuttle crewed from Chief Vance's Faraday domes can wake\n"
        "the sleeper cores softly enough to escape the ears of Below.'",
    ],
    "base/lander/energy/stele.txt": [
        "IRON PENITENT OATH-STELE:\n"
        "Carved into solid neutronium in archaic Ur-Quan script:\n"
        "'We are neither slavers nor destroyers. Twenty thousand years ago we laid\n"
        "down conquest and swore the Third Doctrine: THE PATH OF THE ANCHOR.\n"
        "Until the Taalo forgive us and the hush recedes, we hold this watch.'",
    ],
    "base/lander/energy/syreenvault.txt": [
        "IRON PENITENT STABILIZER VAULT:\n"
        "Massive blast doors stamped with the crossed-anchor sigil of the Third\n"
        "Doctrine seal this subterranean hangar. Inside wait reserve cruisers\n"
        "and a harmonic stabilizer matrix.",
        "VAULT ACCESS DENIED:\n"
        "The bronze seals ignore weapon fire. Only Chief Vance's Faraday shuttle\n"
        "cipher -- or an accepted Oath of the Anchor -- can part these doors.",
        "VAULT UNSEALED:\n"
        "The bronze doors part with a deep resonant chime. Reserve reactors warm\n"
        "to pale cyan light, ready to stand watch against the creeping frost.",
    ],
}


WAVE19_DIALOGUE_OVERLAYS: dict[str, dict[str, str]] = {
    # =========================================================================
    # 1. CARETAKER LALEEL — OPENING ARRIVAL (commander.txt)
    # =========================================================================
    "COMMANDER_OVERRIDES": {
        "ABOUT_TIME": (
            "Ah... gently with the thrusters, little *spark*. Our coronal siphon was growing "
            "thin against the *draft*. Let our cradles draw those radioactive isotopes in "
            "before the porch-light dims."
        ),
        "MESSAGE_GARBLED_1": (
            "Say again, bright one -- drift *static* clipped your voice across the mist."
        ),
        "MESSAGE_GARBLED_2": (
            "Still ghosting across the *seam*, Captain. Narrow your beam and try once more."
        ),
        "FUEL_UP0": (
            "Drawing your isotope canisters into The Lantern's siphon coils now... easy, easy..."
        ),
        "FUEL_UP1": (
            "...Siphon steady, porch-light warm in the *amber* band. Look at <% state.sis.getShipName() %> "
            "on my scopes: eleven internal bays fractured to slag by the *tear*, yet those old Precursor "
            "ribs still carried your bridge across intact. Come inside -- we have clocks to mend."
        ),
        "WHAT_KIND_OF_IDIOT": (
            "Hm? Your hold has no radioactives yet, child. Skim the hot inner worlds of this "
            "Lantern sky first so our coronal tether stays steady against the *draft*."
        ),
        "DONT_KNOW_WHO_YOU_ARE": (
            "This old porch-light has burned for fifty thousand *years* without losing a guest "
            "on the doorstep, Captain. Gather a little radioactive ore from the inner worlds "
            "of Lantern and bring your cracked hull home to the dock."
        ),
        "OK_THE_NAME_IS_EMPIRE": (
            "The Drift Armada! Bold, *noisy*, and impossible to forget. That will certainly turn "
            "heads out here."
        ),
    },

    # =========================================================================
    # 2. CARETAKER LALEEL — INSIDE THE LANTERN (starbase.txt)
    # =========================================================================
    "STARBASE_OVERRIDES": {
        "STARBASE_IS_READY": (
            "Docking clamps green -- welcome inside The Lantern. Your bridge chronometer is synced "
            "to Arilou Year 51725 now, and our cradles are warm for <% state.sis.getShipName() %>. "
            "Only one spare hull bay survived the *tear* uncracked; in Outfit we can fit our Arilou "
            "Drift Refinery or mend scorched bays one by one as you bring salvage.\n\n"
            "When you undock, three quiet threads await: a timid little *flutter* hiding on Planet VI "
            "at the rim of this very system, Melnorme trading ships anchored around *supergiant* suns "
            "who barter rim charts for strange life, and our Watchers' nook inside *QuasiSpace* when "
            "you are ready to hear why your home sky and this Drift ache together."
        ),
        "MUST_DEFEAT": (
            "What dims the stars around the Sa-Matra scar and freezes suns like *Cunning* out here is no empire "
            "you can simply outgun, bright one. Both wounds bleed from the same cracked *hinge* "
            "beneath QuasiSpace. Check the nervous signal on Quiet Rim before leaving this sky, "
            "trade with the Melnorme at supergiants, and seek Falayalaralfali in QuasiSpace -- "
            "each neighbor out in the mist holds a piece of how to close the Door."
        ),
        "URQUAN_STARTED_WAR": (
            "Three centuries before your crossing, child, fourteen outer frontier suns went *quiet* "
            "in a single winter -- we call that season the First Hush. Radio lanes cooled, beacons "
            "dimmed, and the survivors learned either to whisper behind white noise or ring bronze "
            "bells against the frost."
        ),
        "STARBASE_BULLETIN_16": (
            "A small housekeeping note, Captain: ancient bronze-and-slate Tally auditors from the "
            "fallen Concord of Five Lamps still roam the outer lanes measuring reactor *noise*. "
            "Fly softly or carry an old Five-Lamp charter, and their abacus rods stay polite."
        ),
        "STARBASE_BULLETIN_22": (
            "A cold *draft* just brushed my outer buoys, Captain. Void-Shard silhouettes were sighted "
            "drifting near <% comm.getConstellation(\"Lanthorn\", \"zoqfot\") %>. Do not linger "
            "with loud engines where the stars look thin."
        ),
        "ABOUT_TALKPET": (
            "SUBJECT: White-Noise Lullaby. DATA: An eerie broadband static hymn maintained for three "
            "centuries by Arch-Scrambler Null-Nine's monks at Beta Shoalstar -- unsightly to clean "
            "instruments, yet remarkably soothing to whatever listens *below*."
        ),
        "ABOUT_SUN": (
            "SUBJECT: Abyssal Siphon. DATA: Chief Researcher Vance's dual-phase Under-Space projector "
            "at Echo Vault, braided with a living phase key. Triggered in HyperSpace, it parts the "
            "amber floor beneath QuasiSpace."
        ),
        "ABOUT_ULTRON_0": (
            "SUBJECT: Veshari Tuning Matrix. DATA: Cantor Sola's sacred harmonic stabilizer from "
            "Eta Longreach, requisitioned during Factor Krag's pressure-bleed dispute and currently "
            "locked inside the Static Cult's broadcast abbey at Beta Shoalstar."
        ),
        "GO_DESTROY_SAMATRA": (
            "Every harmonic thread is gathered, bright one. Face the phase shadow waiting at "
            "Alpha Plumbline, slip beneath the floor into *Under-Space*, and decide how the Pale Door "
            "shall finally close."
        ),
        "old_races": "What happened to the civilizations that flourished here before the First Hush?",
        "what_was_war_like": "What happened when the Drift's peoples tried to resist the creeping Stillness?",
    },

    # =========================================================================
    # 3. ARILOU WATCHERS — QUASISPACE (arilou.txt)
    # =========================================================================
    "ARILOU_OVERRIDES": {
        "UMGAH_UNDER_COMPULSION": (
            "Our scouts hear curtains of *white snow* hissing near "
            "<% comm.getStarName(\"Beta Shoalstar\", \"talking pet\") %>. "
            "Frightened mortals hide beneath that *hiss* so the *downstairs* cannot count their heartbeats."
        ),
        "CLEVER_HUMAN": (
            "Magnificent! Un-dimmed *Precursor* alloy -- still humming with old *hinge* memory! "
            "Our *eddy* steadies already, bright spark. Hold still while our looms attune your coils "
            "to the *between*..."
        ),
        "GOT_PART_YET_1": (
            "Have you recovered an intact *Precursor* drive core from the outer rim wreckage, Captain? "
            "Bring it here through *QuasiSpace* and our looms can steady our eddy and tune your *key*."
        ),
        "tell_arilou_about_tpet": (
            "We visited Beta Shoalstar -- Arch-Scrambler Null-Nine's Static Cultists are blanketing whole sectors in white noise!"
        ),
        "BAD_NEWS_ABOUT_TPET": (
            "Ah, yes... Null-Nine's noisy little *lullaby* monks! When fourteen outer suns cooled "
            "during the First Hush three centuries ago, those frightened mortals noticed that "
            "un-indexed static tasted like chalk to whatever listens *below*. Clumsy, terrible "
            "poets -- yet their snow blanket kept their roofs warm."
        ),
        "what_do_about_tpet": (
            "Should we silence their jammer dish or decode their White-Noise Lullaby?"
        ),
        "DANGEROUS_BUT_USEFUL": (
            "Shattering a frightened neighbor's roof rarely improves the *weather*, clever child. "
            "Listen beneath their static before you reach for a cannon -- even a scrambled hymn "
            "can teach a loud Precursor keel how to walk *lightly* across thin glass."
        ),
        "what_about_tpet": "What do the Watchers make of the Static Cult's jammer abbey at Beta Shoalstar?",
        "ABOUT_TPET": (
            "Out past <% comm.getStarName(\"Epsilon Stingveil\", \"urquan wreck\") %> and Beta Shoalstar, "
            "younger crews salvage fallen hulls and hide behind curtains of *snow*. Listen to what "
            "their black boxes recorded before judging who kept this rim alive."
        ),
        "bye_friendly_homeworld": "We will mend what cracked at the Sa-Matra scar, Watchers. Farewell.",
    },

    # =========================================================================
    # 4. LATTICE ARCHITECTS — DIRECT Q&A COHERENCE & ZERO SPOILERS (chmmr.txt)
    # =========================================================================
    "CHMMR_OVERRIDES": {
        "need_help": "The Stillness is swallowing the Pale Drift! We need your help to heal the Pale Door!",
        "serious_1": "Frontier stars are dimming into frost. We need your Forge to fuse the Harmonic Core!",
        "HYBRID_PROCESS": (
            "I am Facet-Overseer Septem of the Lattice Architects -- crystalline thinkers grown from "
            "an ancient Precursor survey-foundry here at Delta Lattice. When the First Hush dimmed "
            "fourteen outer suns three centuries ago, we sealed our world inside this refractive "
            "stasis shell so the Stillness could not drink our matrices. The Static Cult foolishly "
            "imagines our beacons are loud mathematical operas, though Factor Krag's roaring cargo "
            "transponders give those monks half an excuse."
        ),
        "CANT_HELP": (
            "While this stasis shell encloses our planetary forge, we cannot project a single "
            "harmonic conduit beyond orbit to assist you, Captain. Even our orderly trade with "
            "Trader Krell's Melnorme Directorate runs strictly by tight-beam ledger, while the Orz "
            "remain an intolerable geometric nuisance -- folding nearby QuasiSpace corridors into "
            "non-Euclidean knots that blind our outer arrays."
        ),
        "LONG_TIME": (
            "Dissolving a planetary crystal shell from within takes centuries of low-wattage thermal "
            "trickle -- unless an active Precursor keel brings an external twin-beacon key. Even "
            "Scout Clench's panicked Spathi telemetry at Quiet Rim proved how violently uncalibrated "
            "seams crack starship spines; our Pure Geometers refuse to drop this barrier one "
            "microsecond early without clean harmonic lock."
        ),
        "what_about_tpet": (
            "We met Arch-Scrambler Null-Nine's Static Cultists broadcasting their White-Noise Lullaby."
        ),
        "SCARY_BUT_USEFUL": (
            "BROADBAND WHITE NOISE IS MATHEMATICALLY INELEGANT, CAPTAIN -- LIKE POURING GRAVEL INTO "
            "A CHRONOMETER. YET OUR EMPIRICAL MODELS CONFIRM NULL-NINE'S LULLABY GENUINELY MASKS "
            "COHERENT THOUGHT FROM BELOW. PRESERVING THEIR FREQUENCY MAY OPEN A QUIET OPTION INSIDE "
            "THE HEART WHERE RAW FORCE FAILS."
        ),
        "ABOUT_BOMB": (
            "Bring us the Veshari Harmonic Core from Bell-Spire. Once our stasis shell opens, our "
            "forge will weld the Fused Harmonic Core directly into <% state.sis.getShipName() %>'s "
            "forward spine -- preserving your landers, cargo bays, and aft Precursor modules intact!"
        ),
        "ABOUT_SAMATRA": (
            "Heed our deepest crystal reading, Captain: the dark spire orbiting Alpha Plumbline is "
            "not an ordinary Void-Shard citadel. It sits directly over the TrueSpace anchor-head of "
            "the Pale Door hinge, and its phase signature echoes <% state.sis.getShipName() %>'s own "
            "keel like a doubled reflection! Approach Alpha Plumbline carefully to resolve that "
            "anomaly before diving into Under-Space."
        ),
        "GENERAL_INFO_AFTER_BOMB_2": (
            "THE FUSED HARMONIC CORE IS LOCKED. INVESTIGATE THE PHASE SPIRE AT "
            "<% comm.getConstellation(\"PLUMBLINE\", \"samatra\") %> TO FIX YOUR UNDER-SPACE BEARING, "
            "DESCEND VIA CHIEF VANCE'S ABYSSAL SIPHON, AND RE-TUNE THE TRUE THRESHOLD HEART!"
        ),
        "DO_AFTER_BOMB": (
            "STEER FOR ALPHA PLUMBLINE ABOVE THE HINGE, THEN ACTIVATE YOUR ABYSSAL SIPHON IN "
            "HYPERSPACE TO ENTER UNDER-SPACE, SEVER THE THREE TETHERS, AND QUIET THE HEART!"
        ),
    },

    # =========================================================================
    # 5. IRON PENITENTS & MIRROR PARLEY — 20,000-YR CANON & Q&A FIX (urquan.txt)
    # =========================================================================
    "URQUAN_OVERRIDES": {
        "INIT_HELLO": (
            "Halt, small vessel! You cross the bronze cordon of the Iron Penitents! "
            "We are Ur-Quan -- yet neither Kzer-Za conquerors nor Kohr-Ah exterminators. "
            "Twenty thousand Earth years ago we followed a Precursor distress beacon into this Drift, "
            "carrying the scar of Dnyarri chains and the memory of our lost Taalo friends, and swore "
            "a Third Doctrine: THE PATH OF THE ANCHOR. Until the Stillness recedes, none trespass our watch!"
        ),
        "INIT_URQUAN_WAKE_UP": (
            "Stand down all lances! Look at <% state.sis.getShipName() %>'s thruster wake -- "
            "your bridge just snapped out of a deep-band frost trance right across our bow! "
            "For twenty thousand Earth years we have guarded Eta Ephemeris against every undertow "
            "of Below. Report your mind's condition at once, Captain!"
        ),
        "YOU_ARE_HERE": (
            "You drifted dark across the Bronze Cordon of Eta Ephemeris with your helm locked on "
            "dead-band autopilot. Twenty thousand Earth years ago our forebears swore the Path of "
            "the Anchor over these stars to mourn the Taalo who shielded our minds from Dnyarri "
            "slavery. State your species, why your sensors were blank, and your preferred apology."
        ),
        "HURTS_BECAUSE": (
            "Your skull aches because an unshielded sub-harmonic undertow brushed your bridge "
            "conduits while you crossed the outer fog. My own younger captains -- the Quiet-Tempted -- "
            "suffer that same ringing pull when they listen too long to the Stillness whispering "
            "painless forgiveness on dead channels, just as the Dnyarri once hijacked our wills. "
            "An Oath-Keeper endures the ache rather than surrender memory."
        ),
        "ABOUT_2_WEEKS": (
            "Your chronometer skipped fourteen days because your flagship coasted in silent phase-lag "
            "through an outer frost eddy before our picket dreadnoughts grappled your wake! Three "
            "hundred years ago during the First Hush, fourteen suns went dark under that exact "
            "temporal chill -- one of my own juniors broke ranks to tow three Choir-Refugee barges "
            "out of the lag, and I quietly buried his court-martial beneath basalt surveys."
        ),
        "compulsion": "Wait... an eerie sub-harmonic whisper pulled our helm straight through the frost!",
        "WHAT_COMPULSION": (
            "Sub-harmonic frost-pull?! Do not speak lightly of mind-undertows before an Ur-Quan "
            "bridge, human! The Veshari Cantors already slander our dreadnoughts as melted Five-Lamp "
            "bell-towers, and Factor Krag's Korrak tugs reek of old Druuge profiteers -- yet if "
            "Below is projecting active sleep-currents across the outer lanes, every sentinel on "
            "this cordon must know what brushed your helm!"
        ),
        "wascally_little_guy": "It felt like a cold amber current leaking up from beneath QuasiSpace itself!",
        "WHAT_IT_LOOK_LIKE": "DESCRIBE THE SIGNAL! EVERY HARMONIC!",
        "terran_amphibian": "Like mirror-flat glass humming a painless lullaby across every dead channel.",
        "talking_pet_on_steroids": "Like an undertow promising all grief stops the moment we cut our engines.",
        "WHAT_FELT_LIKE": (
            "An alien hush tugging at your own hands... I press a sliver of Eta Ephemeris basalt "
            "inside my gauntlet whenever that memory stirs. Remembering Dnyarri compulsion is why "
            "we refused both Kzer-Za chains and Kohr-Ah slaughter to stand this twenty-thousand-year "
            "watch. Tell me how that undertow touched your crew!"
        ),
        "STUPID_DEVIL": (
            "A current wearing your own command tone is no superstition -- even Scout Clench at "
            "Quiet Rim, who transmits ten pages of panicked excuses whenever our running lamps "
            "blink, knows the difference between fear and phase-lagged thrusters. Speak plainly: "
            "what did that frost-undertow feel like inside your bridge?"
        ),
        "NO_UH_OH": (
            "Save the sheepish routine for Caretaker Laleel at The Lantern, Captain. We watched "
            "Arilou skiffs slipping through QuasiSpace seams millennia before the Concord of Five "
            "Lamps lit its first tower, yet Laleel never warned our cordon when the outer Pale Door "
            "hinge cracked. Turn your prow clear of our perimeter unless you carry living Taalo proof!"
        ),
        "NO_STOP_MEETING": (
            "You sound as cavalier as Trader Krell offering us a three-percent discount on hull "
            "polish in exchange for our sacred Eta Ephemeris charts! An Iron Penitent cordon is "
            "not a supergiant bazaar. Withdraw unless you bear the Taalo Resonance Stone!"
        ),
        "BAD_NEWS": (
            "An active Stillness sleep-current rising across the outer lanes while our cordon stands "
            "watch?! That is the coldest omen since the First Hush! Human -- you have done the Iron "
            "Penitents a grave service by reporting this undertow. Clear our perimeter at once while "
            "we double the bronze watch!"
        ),
        "CAUGHT_YA": (
            "SO -- WE TRACED YOUR HYPERWAVE WAKE BACK TO THIS OUTER RELAY! "
            "Unshielded high-gain beacons draw Void-Shard packs straight toward our quarantine line. "
            "Stand down and submit to Anchorite inspection!"
        ),
        "SEND_MESSAGE": (
            "AUTOMATED IRON PENITENT CORDON BEACON -- RECORDED EDICT:\n"
            "Attention, unidentified vessel! You are approaching a quarantined Pale Drift boundary. "
            "High-decibel Precursor emissions risk drawing Stillness Void-Shards from Below. "
            "Present living Taalo resonance, drop your reactor Echo, or depart immediately."
        ),
        "BAD_CHOICE": (
            "Then you share the loud folly that woke the frost Below. Our Anchorite lances and "
            "fighter-drones will enforce the quarantine!"
        ),
        "GENERAL_INFO_1": (
            "The obsidian Void-Shards are no kin to our Third Doctrine -- they are cold vessels "
            "shaped by the Stillness Below to hush every loud mind into glass."
        ),
        "GENERAL_INFO_2": (
            "Hold low reactor harmonics along our perimeter, Captain. Loud Precursor drives draw "
            "cold eyes from Below."
        ),
        "GENERAL_INFO_3": (
            "One of our sister dreadnoughts fell fighting a Void-Shard out near Epsilon Stingveil "
            "-- tread respectfully if your surveys cross her hull."
        ),
        "GENERAL_INFO_4": (
            "Twenty thousand Earth years we have stood this bronze watch over Eta Ephemeris. "
            "Only living Taalo harmony can lift our quarantine."
        ),
        "HAPPENS_NOW": (
            "Alpha Plumbline sits directly above the Pale Door's upper hinge -- that's why my failed "
            "jump snapped me back here! When you dive into Under-Space via Vance's Abyssal Siphon, "
            "don't charge the Heart blind like I did. Steer first to 500.0 by 540.0 in Under-Space: "
            "an Amber Sanctuary still burns there where Archon Vael-Orr -- the last living Precursor -- "
            "holds the dying latch! Speak with him, sever the three Abyssal Tethers, and you can "
            "heal what I broke."
        ),
    },

    # =========================================================================
    # 6. CHIEF VANCE — PURE SIPHON & FIRST-HUSH DETECTIVE ARC (syreen.txt)
    # =========================================================================
    "SYREEN_OVERRIDES": {
        "HELLO_BEFORE_AMBUSH_1": (
            "Chief Researcher Vance of the Androsynth Echoes -- step inside the Faraday cone and "
            "cut your high-band emitters, Captain. Out here in the Pale Drift, an unshielded "
            "Precursor keel rings like a struck bell over thin ice."
        ),
        "HELLO_BEFORE_AMBUSH_2": (
            "Welcome back to Echo Vault, Captain. Two meters of depleted lead overhead, Professor "
            "Halvorsen's phase-leak off Bay Four holding steady, and our flight-recorder bays open "
            "if you have recovered fresh black boxes from the outer wrecks."
        ),
        "HELLO_BEFORE_AMBUSH_4": (
            "An Orion-Arm transponder clear across the galaxy from Sol... pinch me, Captain, "
            "before I assume the outer frost is hallucinating."
        ),
        "know_about_deep_children": (
            "Vance, what have Echo Vault's black-box decoders uncovered about the First Hush and the Siphon?"
        ),
        "WHAT_ABOUT_DEEP_CHILDREN": (
            "More than Caretaker Laleel ever printed in her Lantern welcome notes, Captain. During "
            "the First Hush three centuries ago, our crews salvaged a black box from a crashed "
            "Arilou watch-skiff near Brightdoor. Its logs proved the Watchers knew what slept "
            "beneath QuasiSpace all along -- and proved they detected the First-Hush surge weeks "
            "early yet chose NOT to warn fourteen frontier stars, terrified a noisy evacuation "
            "would wake even more of Below."
        ),
        "DONT_KNOW_HOW": (
            "We called our first colony First Haven -- a temperate ocean world three jumps out. "
            "For twelve years our exiled Androsynth researchers rebuilt under an open sky and "
            "believed we had finally outrun our ghosts. Then the First Hush rolled up from beneath "
            "QuasiSpace: the sun dimmed to dull ash in an afternoon, the oceans flash-froze around "
            "our piers, and only our orbital survey crews and lead-clad sleeper Ark escaped to Echo Vault."
        ),
        "MUST_ACT": (
            "Our Faraday analyzer confirmed it, Captain: those black-box shear curves match First "
            "Haven's final telemetry one hundred percent. Three centuries hiding inside lead domes "
            "taught us one bitter lesson -- locking the hatch alone will not stop Below! You want "
            "the Androsynth Echoes in your Lantern Accord? Unseal the Penitent Stabilizer Vault at "
            "Beta Sailsong and our Faraday wing flies with you!"
        ),
        "mycons_involved": (
            "If the Watchers hid the First Hush, who is actually keeping the outer pressure stable now?"
        ),
        "WHAT_PROOF": (
            "Hold on -- carefully with that question, Captain. Every faction on this rim spins its "
            "own alibi: Laleel calls The Lantern a quaint porch-light, Factor Krag swears his "
            "Section 4 tariffs pay for Siphon coolant, and Null-Nine's Static Cult jams every "
            "clean channel. Before I risk twelve thousand Androsynth lives opening Faraday Chamber "
            "Zero to forge an Under-Space projector, I need cross-checked physical black-box proof."
        ),
        "have_no_proof": (
            "Not all of the flight logs yet -- tell me exactly what Echo Vault needs to forge the Siphon."
        ),
        "NEED_PROOF": (
            "Pull at least two conflicting Fatigue Black Boxes from the old rim wrecks -- the Dead "
            "Relay at Gamma Tidepool, the Penitent Wreck at Epsilon Stingveil, or our old outer "
            "bunker logs -- so we can cross-examine every faction's lie. Pair those with a living "
            "dimensional phase-anchor: either an Orz Phase Key from Alpha Ephemeris, the Taalo "
            "Resonance Stone, or the Phase Lens at Eta Ephemeris. Bring them here and Chamber Zero opens!"
        ),
        "have_proof": (
            "Chief Vance -- I recovered conflicting Fatigue Black Boxes from the frontier wrecks."
        ),
        "SEE_PROOF": (
            "Feed the flight-recorder spools straight into the Faraday analyzer, Captain!"
        ),
        "look_at_egg_sacks": (
            "Run the cross-check -- Laleel's Order 44-Null, Krag's coolant ledger, and the Below ping!"
        ),
        "HORRIBLE_TRUTH": (
            "My God... look at the phase-timestamps when you lay these spools side by side! Laleel "
            "sealed Order 44-Null out of terror, Factor Krag secretly vented four hundred tons of "
            "coolant at a loss to keep The Lantern from cracking, and the Static Cult's absurd "
            "white-noise poetry genuinely pushed back Under-Space tendrils! Every single rival "
            "has been holding up one corner of a collapsing sky!"
        ),
        "MATES_KILLED": (
            "Twenty-four Androsynth ships made the blind jump when the Orz poured into our Orion "
            "colonies; fewer than twelve thousand of us survived the First Hush at First Haven. "
            "Thousands more still sleep inside our lead-clad Echo Ark, waiting until the Stillness "
            "is halted and we can open the domes to real starlight again."
        ),
        "OPEN_VAULT": (
            "The Iron Penitents sealed a reserve stabilizer wing inside a subterranean hangar at "
            "Beta Sailsong before the First Hush deepened. My engineers built a Faraday shuttle "
            "cipher that can part those bronze locks without waking Below."
        ),
        "whats_my_reward": (
            "We have two cross-checked Black Boxes and a dimensional phase key -- unseal Faraday Chamber Zero!"
        ),
        "HERES_REWARD": (
            "Cleanest detective work I've seen in three centuries of Echo Vault logs, Captain! With "
            "those conflicting flight logs reconciled, the Siphon pressure math finally balances: "
            "Laleel's guilty silence, Krag's hidden coolant runs, and Null-Nine's three-century "
            "lullaby all point straight beneath QuasiSpace. Step into Faraday Chamber Zero -- we're "
            "braiding your phase key into the Abyssal Siphon!"
        ),
        "MORE_COMFORTABLE": (
            "Lead shutters locked. Acoustic baffles green. Stand clear of the primary ring -- I am "
            "braiding your dimensional phase key directly into <% state.sis.getShipName() %>'s rift "
            "projector to forge THE ABYSSAL SIPHON! Coils locked! Your Under-Space projector is "
            "online in Devices, and two lead-shielded Echo interceptors have joined your wing!"
        ),
        "YES_SURE": (
            "With a calibrated phase key braided into the Abyssal Siphon, yes! Without it, "
            "Under-Space shear would fold a mortal hull inside out in three seconds. Now you can "
            "descend beneath QuasiSpace and mend the hinge at its root."
        ),
        "THEN_LET_ME_TEACH": (
            "One physicist's warning before you dive, Captain: Under-Space hunts by reactor "
            "volume. Watch <% state.sis.getShipName() %>'s Echo profile whenever you refit -- "
            "heavy weapons ring through the amber floor like sonar, while a dampened, low-Echo "
            "hull slips past hunters unseen and lets anomalous contacts parley instead of firing. "
            "And if a frontier star dims to static, orbit its worlds -- faint black-box Requiems "
            "linger in the frost before scavengers strip them bare."
        ),
        "not_much_more_to_say": (
            "The Abyssal Siphon is hot. Open the blast doors -- we have a hinge to mend."
        ),
    },

    # =========================================================================
    # 7. THE ORZ — ALPHA EPHEMERIS PHASE KEY & ZERO PLUMBLINE SPOILERS (orz.txt)
    # =========================================================================
    "ORZ_OVERRIDES": {
        "INIT_HELLO": (
            "OH!! NO NO NO -- *SQUEAK!* DO NOT POKE THE *GLASS* SO LOUDLY! Wait... sniff-sniff... "
            "why are there TWO of your *funny Sa-Matra smell* wearing the SAME *silver camper*?! "
            "One loud *camper* right here, and one *folded camper* hiding out in the *cold dark*! "
            "You are a forbidden *DOUBLE CAMPER*!! That violates TWELVE folding rules of *BELOW*!!"
        ),
        "why_here": "Are the Orz behind the dimming stars and the creeping Stillness?!",
        "NEUTRAL_SPACE_HELLO_3": (
            "So much *bright static*! Let's play *happy games* before the *Quiet Neighbor* shushes the room!"
        ),
        "OK_TALK_ALLIANCE": (
            "Splendid *combinations*!! Orz have been *wiggling* for *alliance* time! Our Nemesis "
            "*fingers* will dance beside *<% state.sis.getShipName() %>* -- and catch our slippery "
            "purple *Orz Phase Key* whenever you need to unlock the *downstairs* door into *Below*!"
        ),
        "ALLIED_SPACE_HELLO_1": (
            "Oh! Hello *shiny camper*! Back for more *dancing* in *heavy space*? Keep your *hat* "
            "straight and watch out for cold *puddles* from *Below*!"
        ),
        "GENERAL_INFO_ALLY_1": (
            "Hold onto the *Orz Phase Key* we tucked into your *Devices* pocket, *double camper*! "
            "Echo Vault's *Faraday projector* needs a *slippery key* like ours -- or old *Taalo "
            "singing stone* from Eta Ephemeris -- to open a *purple door* into *Below* without squishing!"
        ),
        "GENERAL_INFO_ALLY_2": (
            "Over near <% comm.getPoint(\"174.0, 042.3\", \"taalo protector\") %> at Eta Ephemeris, "
            "*clanking bronze Ur-Quan* guard a *sleeping stone song* from twenty thousand *pieces* "
            "ago -- AND listen, *folded camper*: Trader Krell has been fishing shiny trash out of "
            "the *amber museum* from an old *Vindicator* bridge!"
        ),
        "GENERAL_INFO_ALLY_3": (
            "Down inside *Below*, quiet *campers* with soft *engines* slip right past the *hungry "
            "swimmers*! Unpin the three *sticky tethers* first, check the *golden lamp* in the "
            "middle, and then swim to the *big singing Heart*!"
        ),
        "GENERAL_INFO_ALLY_4": (
            "Hee-hee! Five little *footprints* your *folded camper* dropped across the Drift like "
            "crumbs! Keep your *boomy guns* quiet when you chase your own *smell* toward the "
            "*deep spire* -- loud *campers* only scare themselves into *loops*!"
        ),
        "SURE_LAND": (
            "YES YES, carry our *Orz Phase Key* to Echo Vault's *Siphon*, dive into *Under-Space*, "
            "and please *un-double* your *folded camper* before the *Quiet Neighbor* files a noise "
            "complaint downstairs!"
        ),
    },

    # =========================================================================
    # 8. TRADER KRELL — UNIFIED ETA EPHEMERIS & TALLY DOSSIERS (melnorme.txt)
    # =========================================================================
    "MELNORME_OVERRIDES": {
        "CHARITY": (
            "My scanners show your hull is stripped bare -- nothing left even worth salvaging. "
            "Very well: I am pumping emergency fuel gratis. Do NOT insult me by calling it charity! "
            "Consider it a long-term venture investment in keeping our sharpest deep-rim customer alive."
        ),
        "SOLD_RAINBOW_LOCATIONS3": (
            " in Bridge Credits -- plus a generous Lantern drydock credit for every Rainbow Beacon charted!"
        ),
        "OK_BUY_EVENT_2": (
            "UPPER HINGE INTEL -- ALPHA PLUMBLINE: Deep-rim phase scopes place the upper anchor-head "
            "of the Pale Door hinge at <% comm.getStarName(\"Alpha Plumbline\", \"samatra\") %> inside "
            "<% comm.getConstellation(\"Plumbline\", \"samatra\") %>. Yet the dark spire orbiting "
            "there reads like a phase reflection cast up from Under-Space itself!"
        ),
        "OK_BUY_EVENT_3": (
            "LULLABY & PHASE KEY INTEL: Arch-Scrambler Null-Nine's Static Cult broadcasts its "
            "White-Noise Lullaby from <% comm.getStarName(\"Beta Shoalstar\", \"talking pet\") %>. "
            "Meanwhile, an Under-Space phase anchor can be earned either from the Orz at Alpha "
            "Ephemeris or beyond the Iron Penitent cordon at <% comm.getStarName(\"Eta Ephemeris\", \"taalo protector\") %>!"
        ),
        "OK_BUY_EVENT_8": (
            "ANDROSYNTH ECHOES & ABYSSAL SIPHON: Visit Chief Researcher Vance at "
            "<% comm.getStarName(\"Threshold Key\", \"syreen\") %> and check the Penitent Vault at "
            "<% comm.getStarName(\"Beta Sailsong\", \"ship vault\") %>. Bring Vance two cross-checked "
            "Fatigue Black Boxes plus an Orz Phase Key or Taalo Resonance Stone to forge the Abyssal Siphon!"
        ),
        "OK_BUY_ALIEN_RACE_12": (
            "THE BRONZE CORDON & SLEEPING ARK: Over at <% comm.getStarName(\"Eta Ephemeris\", \"taalo protector\") %>, "
            "Warden Kael's Iron Penitents have kept a twenty-thousand-year quarantine over a shielded "
            "crystalline Ark. Rumor whispers that living Taalo stone-singers still dream beneath "
            "their dreadnoughts -- holding the only song that can absolve Ur-Quan penance!"
        ),
        "OK_BUY_ALIEN_RACE_13": (
            "THE TALLY ACOUSTIC AUDITORS: Five-thousand-year-old brass-and-slate census automata "
            "built by the fallen Concord of Five Lamps! Still roaming the lanes from obelisks near "
            "<% comm.getStarName(\"Beta Blueflash\", \"destroyed starbase\") %> and Epsilon Motesong, "
            "they audit starship reactor decibels so loud hulls don't wake Below -- pass free on a "
            "quiet hull or show them the original Bronze Charter from Gamma Braidstar I!"
        ),
        "OK_BUY_ALIEN_RACE_15": (
            "ANDROSYNTH ECHOES: Faraday-shielded Orion survivors led by Chief Vance at "
            "<% comm.getStarName(\"Threshold Key\", \"syreen\") %>. Bring her two conflicting "
            "Fatigue Black Boxes plus an Orz Phase Key or Taalo Stone so Faraday Chamber Zero can "
            "forge your Under-Space Abyssal Siphon!"
        ),
        "OK_BUY_ALIEN_RACE_16": (
            "DRIFTING SILENCE & QUIET KEELS: Heavy shocks and reckless rift jumps advance the frost "
            "across frontier stars. Dampen your reactor Echo before approaching the phase anomaly at "
            "<% comm.getStarName(\"Alpha Plumbline\", \"samatra\") %> -- whatever circles that spire "
            "matches your own Precursor harmonics and only listens when you arrive quiet!"
        ),
        "OK_BUY_HISTORY_3": (
            "THE IRON PENITENTS: Twenty thousand Earth years ago, an Ur-Quan fleet still raw from "
            "Dnyarri slavery and the loss of the Taalo followed a Precursor beacon into the Pale "
            "Drift and swore a Third Doctrine: the Path of the Anchor."
        ),
        "OK_BUY_HISTORY_4": (
            "ETA EPHEMERIS & ALPHA EPHEMERIS: Two neighboring Ephemeris stars hold twin keys to the "
            "deep: at <% comm.getStarName(\"Eta Ephemeris\", \"taalo protector\") %>, Iron Penitents "
            "guard the sleeping Taalo Resonance Stone and Phase Lens; at Alpha Ephemeris, the Orz "
            "poke their fingers up from Below with a slippery Phase Key of their own!"
        ),
    },

    # =========================================================================
    # 9. STATIC CULT & ARCH-SCRAMBLER NULL-NINE (umgah.txt)
    # =========================================================================
    "UMGAH_OVERRIDES": {
        "UNKNOWN_ZOMBIE_HELLO_1": (
            "KZZZT-- HUSH, NOISY ORION-ARM PARASITE! I am Arch-Scrambler Null-Nine of the Beta "
            "Shoalstar Jammer Abbey, and you are broadcasting coherent grammar twelve decibels over "
            "legal snow! Submit three blank forms, misfile a verb, and lower your reactor voice!"
        ),
        "UNKNOWN_ZOMBIE_HELLO_2": (
            "SHHH--! Earth, Arilou, Lattice Architects -- all of you chatter like starving crows "
            "over an open cellar grate! Meaning is a parasite, Captain. That is why our holy dishes "
            "flood the Pale Drift with blessed, un-indexed snow."
        ),
        "UNKNOWN_ZOMBIE_HELLO_3": (
            "KZZZT-- STOP TRANSMITTING CLEAN SYNTAX! Every crisp sentence beamed across HyperSpace "
            "rings like brass chimes on the ceiling of Below! Muffle that salvaged Precursor hull "
            "or taste our squelch cones!"
        ),
        "GOOD_FOR_YOU_2": (
            "Every 'peaceful' Arilou, Lattice Architect, and human talks too loudly! You think you "
            "are rescuing the Drift, yet <% state.sis.getShipName() %> is the loudest lighthouse "
            "bell on this side of the galaxy! Listen to our Jammer carrier closely before you fire!"
        ),
        "POST_ZOMBIE_HWLD_HELLO": (
            "KZZZ--! Hear our carrier clearly now, Captain: the Veshari Tuning Matrix is yours, and "
            "Factor Krag's foundry pressure stays balanced on our sub-band! Remember what our oldest "
            "tape recorded three centuries ago when the First Hush dimmed fourteen suns: soft snow "
            "kept this rim alive long before <% state.sis.getShipName() %> crossed the Pale Door. "
            "Trader Krell calls us a tax front and Cantor Sola calls us vandals -- let them talk, "
            "so long as they talk softly!"
        ),
        "DESTROY_INTERFERER_2": (
            "STOP SHOOTING THE NOISE BLANKET, LOUD HUMAN! YOUR SA-MATRA ECHO IS SHATTERING THREE "
            "CENTURIES OF FRAGILE QUIET!"
        ),
        "what_about_tpet": (
            "Arch-Scrambler Null-Nine -- your static isn't gibberish at all! It's a deliberate three-century lullaby hiding the Drift from Below!"
        ),
        "WHAT_TPET": (
            "KZZZT-- ...wait. Hold the squelch dishes, brothers! Did an Orion-Arm captain actually "
            "DECODE the carrier wave instead of firing plasma at our roof?! Three hundred years "
            "since the First Hush dimmed fourteen suns, and you are the first outsider to hear our "
            "fear beneath the hiss! There once was a captain from Sol, who didn't blow holes in our "
            "wall... ahem. Forgive the limerick. Nervous habit."
        ),
        "arilou_told_us": (
            "Return Cantor Sola's Veshari Tuning Matrix peacefully, Null-Nine, and I'll carry your Lullaby chord when I face Below."
        ),
        "THEN_DIE": (
            "KZZZT-- ...well fry my filaments. An Orion-Arm hero who listens before shooting! "
            "Take the intact Veshari Tuning Matrix with our blessing, Captain -- zero blood spilled, "
            "tower intact! We'll braid a soft white-noise sub-carrier into Krag's Section 4 valves "
            "so the rim won't implode. And if you reach the True Heart Below... remember that a "
            "gentle lullaby can hush a wound that cannons only widen!"
        ),
        "how_goes_tpet": (
            "Null-Nine -- why lock Cantor Sola's Veshari Tuning Matrix inside your Jammer dish?"
        ),
        "SADLY_IT_DIED": (
            "Because Bell-Spire rings that bronze Matrix at cathedral volume while Factor Krag "
            "blasts forty-decibel tariff dockets! Together they were rattling the floorboards over "
            "Below! Only our broadband snow muffled the overtones!"
        ),
        "GIVE_LIFEDATA": (
            "A captain who spared the Beta Shoalstar Jammer Abbey deserves Arch-Scrambler Null-Nine's "
            "finest honor! First prize: a terrible limerick about Factor Krag's overdue laundry "
            "tariffs! Second prize: ten terabytes of un-indexed Pale Drift biological survey tapes "
            "for Trader Krell's supergiant ledger! Beaming the bio-archives straight to your hold "
            "-- and keeping the copper foil hat warm for your next visit!"
        ),
        "what_do_with_tpet": (
            "How did the Static Cult discover the White-Noise Lullaby during the First Hush?"
        ),
        "TRICK_URQUAN": (
            "Three centuries ago, when fourteen bright systems went mute in a single winter, "
            "every fleet that broadcast clear distress calls vanished next. Our abbey's founder "
            "accidentally spilled hot soup across a relay board, flooding the sector with un-indexed "
            "static -- and the frost sailed right past our moon! Since then we misfile tax forms, "
            "butcher sonnets, and keep the Drift tucked under soft white snow."
        ),
        "what_before_tpet": (
            "Now that the Tuning Matrix is heading back to Bell-Spire, will your Lullaby hold?"
        ),
        "TRKD_SPATHI_AND_ILWRATH": (
            "So long as our Beta Shoalstar dish stands intact, our Soft-Lullaby Monks will keep "
            "humming gentle snow across the outer bands -- even if Scout Clench complains our test "
            "patterns sound like ghosts under his bunk!"
        ),
        "DO_THIS_NOW": (
            "One whispered tip from our deepest listening dishes, Captain: out in the frost-dimmed "
            "systems live the Hollowed -- border families from the First Hush who dimmed their own "
            "lamps to survive. Treat their quiet signals gently, and watch your reactor Echo whenever "
            "you cross near Alpha Plumbline or the deep seams!"
        ),
        "GENERAL_INFO_PRE_ZOMBIE": (
            "Arch-Scrambler Null-Nine's dishes are catching weird triple-echoes off the wreck at "
            "<% comm.getStarName(\"Epsilon Stingveil\", \"urquan wreck\") %> -- even an old Penitent "
            "black box out there logged our white noise turning back six Void-Shard tendrils! "
            "Proof that bad limericks save starships! Har! Har!"
        ),
    },

    # =========================================================================
    # 10. STONE-SPEAKER KORRATH, ARCHON VAEL-ORR & MYCELID RHYMES (slylandro, pkunk, supox, spathi)
    # =========================================================================
    "SLYLANDRO_OVERRIDES": {
        "what_about_history": (
            "How has your Enclave endured the Stillness -- and the Orz next door at Alpha Ephemeris?"
        ),
        "ABOUT_HISTORY": (
            "Over at Alpha Ephemeris the Orz call us *heavy dancers* and politely leave our basalt "
            "cavern untouched -- they know our deep hum steadies the local seam. As for the upper "
            "hinge: we have felt a troubled, out-of-phase shadow matching <% state.sis.getShipName() %>'s "
            "own keel circling Alpha Plumbline. With our Resonance Stone aboard, whatever haunts "
            "that spire will feel our calm and pause to listen."
        ),
        "ABOUT_BIOLOGY": (
            "Our thoughts move through crystalline silicon rather than wet nerves, so psychic "
            "snare and cold hush slide off us like rain off warm basalt. Your Taalo Resonance "
            "Stone wraps <% state.sis.getShipName() %>'s Precursor spine in that same quiet "
            "geometry -- muffling your wake against hunters Below and steadying any fractured "
            "echo you meet along the hinge."
        ),
        "ABOUT_REP": (
            "Because the Five-Lamp founders still remembered the ancient Precursor hinge-warnings "
            "-- and three centuries ago, the First Hush proved them right. Loud pride wakes the "
            "cold from below."
        ),
        "bye": (
            "Thank you, Stone-Speaker Korrath. We will carry your living chime to Warden Kael and guard the hinge."
        ),
        "GOODBYE_1": (
            "Go softly through the dark, friend of stone and starlight. Tell the Iron Penitents "
            "their Taalo brothers forgave them long before the first tear fell -- and carry warm "
            "basalt wherever your road leads down."
        ),
        "GOODBYE_2": (
            "Our crystal harmony hums in your wake, Captain. Carry our peace to the Ur-Quan "
            "overhead and hold steady against the frost."
        ),
    },
    "PKUNK_OVERRIDES": {
        "ABOUT_CULTURE": (
            "The Taalo were our dearest pupils -- their silicon minds helped us calibrate the "
            "first harmonic shields, and if any spark of their enclave still dreams beneath Eta "
            "Ephemeris, that warms a heart that has waited quarter of a million years. The Arilou "
            "found our outer QuasiSpace nurseries over fifty thousand Earth years ago and appointed "
            "themselves wardens at The Lantern without reading the lower blueprints. As for the "
            "Orz? Joyful fingers poking up from somewhere even older than us!"
        ),
        "elaborate_culture": (
            "How did you endure two hundred and fifty thousand years alone in this Amber Sanctuary?"
        ),
    },
    "SUPOX_OVERRIDES": {
        "OUR_SHIP": (
            "Our Spore-Pods are grown, never riveted cold -- which baffles each clerk Factor Krag's ledgers hold!\n"
            "Yet whisper this low, do not tell Smiling Reef: our root-archive shelters an old tale of grief --\n"
            "when the Tariff Schism broke Five Lamps apart, two Korrak tugs carried warm sap in their heart,\n"
            "and quietly towed three young seed-ships from doom! Neither Krag nor our elders admit that in bloom."
        ),
        "HIDEOUS_MONSTERS": (
            "Gasp! Salad-crunching hull-beasts, bold and rude! Nobody jokes that the Chorus is food!\n"
            "Thorns to the fore where our wild tendrils swing -- taste bitter bark from our Mycelid wing!"
        ),
        "HELLO_BEFORE_KOHRAH_SPACE_1": (
            "Hail, faithful friend, where the star-currents run! Our Spore-Pods unfurl till the long watch is done!"
        ),
        "HELLO_AFTER_KOHRAH_SPACE_2": (
            "Bright greetings again to <% state.sis.getShipName() %>'s crew! Where cold embers faded, fresh blossoms break through!"
        ),
        "HAVE_4_SHIPS": (
            "Our canopy answers in rhyming accord -- four living green Spore-Pods now muster aboard!"
        ),
    },
    "SPATHI_OVERRIDES": {
        "ABOUT_OTHER_RACES": (
            "I'm hiding under three meters of regolith, Captain -- I don't go knocking on strange "
            "airlocks! All my long-range receivers catch are creepy white-noise bursts across the "
            "rim, deep bronze chimes way off in the dark, and Melnorme trade beacons winking around "
            "supergiant stars. Beyond that? Stay under a blanket!"
        ),
    },

    # =========================================================================
    # 11. REMAINING 'THE BLEED' & GHOST-PLOT SWEEPS (druuge, utwig, kohrah, probe, safeones)
    # =========================================================================
    "DRUUGE_OVERRIDES": {
        "whats_up_in_space": "Tell me about the Korrak Syndicate -- how do you stay profitable out past the Stillness?",
    },
    "UTWIG_OVERRIDES": {
        "may_we_have_bomb": "We need the Harmonic Core to heal the Pale Door hinge Below!",
        "GOODBYE_NEUTRAL": "May your hull hold its true pitch against the creeping frost, Captain. Farewell.",
        "bye_neutral": "We will leave Bell-Spire in peace for now -- and search for your lost Tuning Matrix.",
        "SICK_TRICK_2": (
            "AAAHHH!! Spare us! Without our Veshari Tuning Matrix restored from the outer static, "
            "our bell-towers ring flat against the frost! Recover the intact Tuning Matrix first!"
        ),
        "ABOUT_URQUAN_1": (
            "Grim, bronze-armored wardens who took up watch over Eta Ephemeris twenty millennia ago. "
            "They follow the Path of the Anchor -- they do not hate us, yet they let no loud vessel "
            "cross their quarantine cordon."
        ),
        "BATTLE_HAPPENS_1": (
            "Right this moment, Veshari Resonators and Mycelid Spore-Pods are trading chords with "
            "the Void-Shards! The Stillness is pressing the outer perimeter back toward the inner "
            "stars; we strike only the obsidian shards, straining every crystal shield to keep the "
            "frost from swallowing the Drift!"
        ),
        "UP_TO_YOU": (
            "The Tuning Matrix's final overtone is unmistakable, Captain: our choirs have given "
            "every ship and chord we possess to hold back the Stillness. Now Under-Space awaits "
            "<% state.sis.getShipName() %> -- carry our song into the dark!"
        ),
    },
    "KOHRAH_OVERRIDES": {
        "SENSE_EVIL": (
            "You carry an old acoustic shard upon your bridge, Captain. Put it down gently -- there "
            "is no separate mind left here for any relic to bend."
        ),
        "HELLO_AND_DIE_1": (
            "We hear the salvaged Precursor keel. Three centuries of soft winter, split wide by the "
            "Sa-Matra spark. No Arilou porch-lamp can muffle how brightly "
            "<% state.sis.getShipName() %> rings across our ceiling."
        ),
        "HELLO_AND_DIE_2": (
            "Every heavy weapon bolted to that hull sings your bearing straight down through the "
            "glass. Look closely at the old Arilou skiffs resting in the amber below -- soon "
            "<% state.sis.getShipName() %> will rest beside them."
        ),
        "HELLO_SAMATRA": (
            "All three Abyssal Tethers have parted. Stand before the True Threshold Heart and "
            "choose your final chord, Captain of <% state.sis.getShipName() %> -- mend the hinge "
            "above our sleep, or sink into the quiet with us."
        ),
        "WE_WERE_SLAVES": (
            "We do not destroy, Captain -- we soothe. Consciousness is a bright fever burning "
            "across the dark, full of war, fear, and longing. When Below drinks that noise, every "
            "troubled sky becomes glass-calm."
        ),
        "please_dont_kill_3": "Halt your Void-Shards! Pull back Below before every star goes dark!",
        "WILL_KILL_4": (
            "Only one peace exists: extinguish every porch-lamp, mute every bronze bell, lay down "
            "every loud name and memory across both arms -- including your own. Then the Stillness "
            "sleeps again. No spark ever accepts. So our frost continues."
        ),
    },
    "PROBE_OVERRIDES": {
        "something_wrong_2": "Your diagnostics are scrambled by frontier frost! Run a self-check!",
    },
    "SAFEONES_OVERRIDES": {
        "YOURE_NOT": "Wake up from your heroic daydream, Captain! One scorched ship versus the creeping Stillness?!",
        "ABOUT_HIERARCHY": (
            "The Iron Penitents out at Eta Ephemeris are huge and terrifying, though weirdly polite "
            "compared to the old Orion Ur-Quan. Still, we prefer admiring them from three sectors away!"
        ),
        "GENERAL_INFO_1": (
            "Well, Captain, our deep-bunker antennas picked up wild static bursts from Beta Shoalstar! "
            "Arch-Scrambler Null-Nine's monks have been cranking their White-Noise Lullaby dishes to "
            "maximum ever since your Precursor keel tumbled through the Door -- they're terrified "
            "noisy newcomers will wake Below!"
        ),
    },

    # =========================================================================
    # 12. TRUE THRESHOLD HEART — FINAL PARLEY WITH THE VOICE OF THE STILLNESS (talkingpet.txt)
    # =========================================================================
    "TALKINGPET_OVERRIDES": {
        "HUMAN_PEP_TALK": (
            "So... the restless spark from beyond the Crateris scar reaches our True Threshold Heart "
            "at last. All three Abyssal Tethers lie severed; <% state.sis.getShipName() %>'s Fused "
            "Harmonic Core hums against our bare glass. Listen softly before you strike, Captain -- "
            "for a quarter-million years your Precursor forebears rained scalding fire through our "
            "roof, and five Earth years ago your Sa-Matra tore the hinge anew. Tell us... how will "
            "one brief mortal bridge answer the quiet of eternity?"
        ),
        "CYBORG_PEP_TALK": (
            "THE PRECURSOR ACCORD RESONATES ACROSS ALL THREE REALMS! Archon Vael-Orr's ancient seal, "
            "Stone-Speaker Korrath's living Taalo bass-note, forgiven Ur-Quan bronze, and your own "
            "synchronized Mirror hull lock into one unbroken chord! Even the Voice of Below exhales "
            "in wonder as your Mirror glides toward the Amber Sanctuary to take Vael-Orr's watch -- "
            "healing the Crateris rift and opening the clean road home to Sol!"
        ),
        "compel_urquan": (
            "Caretaker Laleel's Seal -- lock the Pale Door permanently in amber peace, even if we never see Sol again."
        ),
        "HERE_WE_GO": (
            "LALEEL'S SEAL ENGAGES INSIDE THE HEART! 'So you choose the porch-keeper's mercy -- a "
            "door bolted honestly from within.' Your Fused Harmonic Core folds the twin Crateris "
            "tear into permanent amber lock: Earth is spared, the Stillness settles back beneath "
            "unbroken glass, and <% state.sis.getShipName() %> claims the quiet Drift as home!"
        ),
        "compel_that_ship": (
            "Factor Krag's Controlled Bleed-Off -- vent the seam under Section 4 math into a stabilized trade bridge home!"
        ),
        "SAVING_MY_POWER": (
            "KRAG'S CONTROLLED BLEED-OFF LOCKS INTO THE MANIFOLD! 'An engineer's noisy compromise "
            "-- pressure vented rather than healed...' Sparks fly across QuasiSpace as Section 4 "
            "baffles catch the twin Crateris surge, halting the dark in Orion and bracing the Pale "
            "Door open as a loud, working bridge back to Sol!"
        ),
        "im_scared": (
            "Static Cult's Lullaby -- braid Null-Nine's white-noise chord through the Heart for a dreaming truce with Below!"
        ),
        "STUPID_FOP": (
            "THE WHITE-NOISE LULLABY WASHES SOFTLY THROUGH THE HEART! 'Ah... soft snow over the "
            "scalding lamps at last...' Neither blast nor iron wall -- gentle broadband hush "
            "blankets all three realms. Below curls back into painless dream, Crateris stops "
            "dimming, and quiet ships drift safely homeward!"
        ),
        # Clean non-Dnyarri Resonance Archive fallbacks for Story Reader completeness
        "HELLO_AT_UMGAH": (
            "Beneath the static snow of the outer rim, a hairline resonance from the Threshold "
            "Heart murmurs through the glass. Why do brief warm minds cling so fiercely to noise?"
        ),
        "JUST_TALKING_PET": (
            "This crystalline node is an ancient Precursor Threshold listener pulled from the wreck "
            "at <% comm.getStarName(\"Epsilon Stingveil\", \"urquan wreck\") %> -- an acoustic "
            "mirror built to measure the sleep of Below before the Pale Door closed."
        ),
        "talking_pets_dumb": "Why does an ancient Precursor acoustic node speak with the voice of Below?",
        "LETS_MAKE_A_DEAL": (
            "You carry the Taalo Resonance Stone aboard <% state.sis.getShipName() %> -- the one "
            "warm basalt harmony our frost could never smooth flat. Speak with us before the end."
        ),
        "what_kind_of_deal": "What truth is hidden inside this Precursor listener -- no riddles?",
        "HELP_DEFEAT_URQUAN": (
            "No weapon breaks the True Threshold Heart, Captain. Brute force at Alpha Plumbline "
            "only traps proud ships in their own reflection. Carry living harmony Below -- mend "
            "the twenty-thousand-year grief of Eta Ephemeris, listen to the last keeper in amber, "
            "and the hinge itself will yield."
        ),
        "what_are_you_really": "What is speaking through this crystal -- the Precursors, or the Stillness itself?",
        "POOR_DNYARRI": (
            "Both an echo of the builders' lock and a breath from beneath it. Quarter of a million "
            "years ago, Precursor QuasiSpace engines rained white-hot sparks across our dark sea "
            "until we woke in pain. Archon Vael-Orr stayed behind in amber to hold the ceiling "
            "between us -- until your Sa-Matra cracked his latch across the gulf."
        ),
        "HELLO_AS_DEVICE_1": (
            "The Taalo Resonance Stone on your bridge hums like sun-warmed rock against cold glass, "
            "Captain. Carry it gently toward Under-Space."
        ),
        "I_SENSE_MY_SLAVES": (
            "The upper hinge at Alpha Plumbline trembles directly ahead -- your own doubled wake "
            "circles the spire above the seam."
        ),
        "UMGAH_ALL_GONE": (
            "Frost-glass covers the silent dish where outer monks once broadcast snow. Only a "
            "resonant shard from <% comm.getStarName(\"Epsilon Stingveil\", \"urquan wreck\") %> "
            "still hums aboard <% state.sis.getShipName() %>, pointing down toward the True Heart."
        ),
    },
}

# Bespoke Neural AI interactive C voice clips for v0.31 Climax, Phase Key & Audit Re-Sync!
PD19_INTERACTIVE_CLIPS: list[tuple[str, str, str]] = [
    (
        "kohrah",
        "pd19_heart_merciful.ogg",
        "We watched your wake across the upper sky, Captain. You freed frozen Cunning, carried the Requiems of darkened worlds so their names would not vanish, and walked softer than the builders of old. Tell us honestly: when every bright star burns toward grief, why refuse painless rest?",
    ),
    (
        "kohrah",
        "pd19_heart_strained.ogg",
        "Already frontier suns have slipped beneath our cool glass while your engines searched for answers. Your Precursor ribs groan under the memory of two wars. Lay down the noise here, and neither Crateris nor this Drift need ache again.",
    ),
    (
        "kohrah",
        "pd19_heart_bleak.ogg",
        "Look behind your wake, loud Captain -- darkened suns and stripped ruins mark the price of your haste. Is your shouting galaxy truly kinder than our mirror-flat sleep? Choose your final chord if you dare.",
    ),
    (
        "kohrah",
        "pd19_heart_question_reply.ogg",
        "Because your kind builds highways through our dreams. Every unmanaged rift, every super-weapon, every screaming beacon pours fire through the thin floor into our quiet dark. We keep the last songs of the fourteen First-Hush suns pressed gently inside our silence -- not out of hatred, Captain, only to stop the burning. Show us a lock that holds without scalding us, and we will close our eyes.",
    ),
    (
        "orz",
        "pd19_orz_phase_key.ogg",
        "Ooh! Catch this slippery purple Orz Phase Key, shiny camper! Tucked safe into your bridge pocket so grumpy Vance can open the downstairs door into Below!",
    ),
    (
        "pkunk",
        "pd19_vaelorr_mirror_hint.ogg",
        "One gentle warning before you approach the True Heart, Captain: my amber astrolabe still feels a phase-locked echo of your own keel circling Alpha Plumbline up in TrueSpace. Until you reconcile with that reflection above the hinge, no living hand can take my Anchor watch for the Precursor Accord.",
    ),
    (
        "starbase",
        "trail5_laleel_44null.ogg",
        "Oh... you found all four watchman logs, even young Scout Lira's fresh note inside that three-century skiff at Brightdoor. Yes -- Order 44-Null was *mine*. Five Earth years ago, when your Sa-Matra blast cracked the outer *hinge*, I sealed the warning instead of waking Earth, terrified a loud evacuation would draw what sleeps *below* straight through both skies. Lira was braver than her old warden. Let my private stores ease your hull, bright one -- our porch-light stays *honest* from here on.",
    ),
    (
        "urquan",
        "pd18_kael_taalo_reunion.ogg",
        "Living... Taalo?! Twenty thousand years of penance for slaying our only friends -- and they survived behind the Frozen Ark! Our quarantine ends today. Two Anchorite dreadnoughts join your fleet, and our vault tribute is yours. Tell Stone-Speaker Korrath the Ur-Quan remember their songs!",
    ),
    (
        "urquan",
        "pd18_kael_blockade_hostile.ogg",
        "Foolish human -- your flagship roars across our scopes! Without living proof that the Taalo endure, or a hushed low-Echo hull, none pass our cordon alive!",
    ),
    (
        "urquan",
        "pd19_kael_allied_hello.ogg",
        "Living Taalo harmony still rings across our bronze decks, Captain! Our Anchorite dreadnoughts stand beside your flagship whenever you call.",
    ),
]
