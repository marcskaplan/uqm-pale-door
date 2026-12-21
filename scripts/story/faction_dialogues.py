# -*- coding: utf-8 -*-
"""Faction dialogue overrides for Beyond the Pale Door:
- utwig.txt    -> The Veshari (Crystalline Bell-Makers, Great Chime & Harmonic Core)
- druuge.txt   -> The Korrak Syndicate (Scrap-Lords hoarding Precursor salvage)
- supox.txt    -> The Mycelid Chorus (Fungal Archivists & root-memory symphony)
- syreen.txt   -> Archivist Vance & The Androsynth Echoes (Lead bunkers & Echo Shuttle)
- urquan.txt   -> The Iron Penitents (Ur-Quan splinter of the Third Doctrine: Path of the Anchor)
- kohrah.txt   -> The Stillness / Voice of Below (Serene cosmic erasure at the Threshold)
- orz.txt      -> Orz Unmasked (Fingers of Below at the Smiling Reef)
- spathi.txt   -> Scout Clench (Spathi stowaway comic relief & Refuge arc)
- safeones.txt -> Clench's Refuge Council
"""

UTWIG_OVERRIDES = {
    "NEUTRAL_SPACE_HELLO_1": (
        "Hush, traveler... forgive our flat, un-tuned greeting.\n"
        "We are the Veshari -- once the bell-makers of the Pale Drift.\n"
        "Since our Great Chime cracked, the Stillness presses close against our crystal hulls."
    ),
    "NEUTRAL_SPACE_HELLO_2": "Pass quietly, outsider. Without the Great Chime, our voices carry only grief.",
    "HOSTILE_SPACE_HELLO_1": (
        "Your dissonance cuts like shattered quartz!\n"
        "Even muted by grief, the Veshari Resonators will not let you mock our silence!"
    ),
    "HOSTILE_SPACE_HELLO_2": "You intrude upon a fractured choir. Prepare to meet our harmonic shields!",
    "BOMB_WORLD_HELLO_1": (
        "Hold position, vessel. This silent vault holds the Precursor Harmonic Core --\n"
        "one of the Five Anchors entrusted to the Veshari choir."
    ),
    "BOMB_WORLD_HELLO_2": (
        "We stand vigil over the Harmonic Core even as our own spirits dim.\n"
        "Speak softly, outsider, and state your business."
    ),
    "NEUTRAL_HOMEWORLD_HELLO_1": (
        "Welcome to Bell-Spire, outsider -- though the great crystal towers have not sung\n"
        "since the Korrak Syndicate shattered our Great Chime."
    ),
    "NEUTRAL_HOMEWORLD_HELLO_2": "The Stillness creeps closer every cycle. Without our Chime, we can only wait in silence.",
    "NEUTRAL_HOMEWORLD_HELLO_3": "You carry a strange, noisy vibration in your ship, traveler. Almost... like music.",
    "NEUTRAL_HOMEWORLD_HELLO_4": "Our Great Chime is broken. Soon the Numbness will take Bell-Spire as it took so many worlds.",
    "why_you_here": "Why are Veshari Resonators guarding this barren world?",
    "WE_GUARD_BOMB": (
        "Beneath this crust rests a Precursor Harmonic Core -- an engine capable of sealing\n"
        "a Still Zone tear or shattering a moon. We swore to guard it until the Drift sings again."
    ),
    "what_about_bomb": "Tell us about the Precursor Harmonic Core.",
    "ABOUT_BOMB": (
        "Ancient Precursor builders left the Harmonic Core here before they walked the Rainbow Trail.\n"
        "Without our Great Chime to rally the Veshari choir, we dare not release such power to strangers."
    ),
    "may_we_have_bomb": "We need the Harmonic Core to seal the Bleed at the Threshold!",
    "NO_BOMB": (
        "Noble words, stranger, yet our hearts are mute without the Great Chime.\n"
        "Return our song -- restore the Chime -- and the Harmonic Core will be yours."
    ),
    "we_are_vindicator": (
        "I am Captain <% state.sis.getCaptainName() %> of <% comm.getPhrase(\"name_\" .. (state.prop.get(\"NEW_ALLIANCE_NAME\") + 1)) %>. "
        "We came through the Pale Door to stop the Stillness."
    ),
    "WOULD_BE_HAPPY_BUT": (
        "Your voice crackles with living static! In brighter ages we would have rung every spire in welcome.\n"
        "Alas... our Great Chime lies broken, and despair has hollowed out our choir."
    ),
    "why_sad": "What happened to the Veshari Great Chime?",
    "ULTRON_BROKE": (
        "The Korrak scrap-lords tricked us in trade and pried three resonant crystals from our Great Chime!\n"
        "Our partners -- the Mycelid Chorus at <% comm.getStarName(\"Beta Librae\", \"supox\") %> -- rescued the cracked husk\n"
        "and remember where all three missing crystals now lie. Speak with them, Captain!"
    ),
    "what_ultron": "What exactly is the Great Chime?",
    "GLORIOUS_ULTRON": (
        "One of the Five Harmonic Anchors! When intact, its crystal pulse rings across light-years,\n"
        "shattering the hush of Below and keeping every Veshari mind awake and luminous."
    ),
    "what_about_you_3": "Who are your closest allies in the Pale Drift?",
    "ABOUT_US_3": (
        "The Mycelid Chorus at <% comm.getStarName(\"Beta Librae\", \"supox\") %> are our oldest partners --\n"
        "their roots remember the songs our bells ring! And our sacred Harmonic Core rests at "
        "<% comm.getStarName(\"Zeta Hyades\", \"bomb\") %>."
    ),
    "what_about_urquan_1": "What do you know about the Iron Penitents?",
    "ABOUT_URQUAN_1": (
        "Grim, armored wardens who arrived from afar and took up watch near "
        "<% comm.getConstellation(\"Arcturus\", \"burvixese\") %>. They follow the Path of the Anchor --\n"
        "they do not hate us, yet they trust no one until the Threshold is sealed."
    ),
    "what_about_urquan_2": "What do you know about the Stillness and the Threshold?",
    "ABOUT_URQUAN_2": (
        "Void-Shards gather like icicles around <% comm.getConstellation(\"Crateris\", \"samatra\") %>.\n"
        "Wherever their hush spreads, stars grow dim and people forget their own children's names."
    ),
    "got_ultron": "Wait -- we found and restored your Great Chime! Listen to it sing!",
    "hey_wait_got_ultron": "Hold everything! We have the restored Veshari Great Chime right here!",
    "HAPPY_DAYS": (
        "OH!! DO YOU HEAR THAT OVERTONE?!\n"
        "THE GREAT CHIME LIVES!! Every crystal spire on Bell-Spire is ringing in pure gold!\n"
        "The Stillness Sphere is retreating! Captain, claim the Precursor Harmonic Core at "
        "<% comm.getStarName(\"Zeta Hyades\", \"bomb\") %> with our eternal blessing --\n"
        "then carry it to the Lattice Architects at <% comm.getStarName(\"Procyon\", \"chmmr\") %> for final fusion!"
    ),
    "ALLIED_HOMEWORLD_HELLO_1": "Bell-Spire rings in glory! Welcome back, harmonic savior of the Veshari!",
    "ALLIED_HOMEWORLD_HELLO_2": "Our crystal towers sing your name across the Pale Drift, Captain!",
    "ALLIED_HOMEWORLD_HELLO_3": "The Great Chime holds the Stillness back! How can the Veshari choir aid you?",
    "ALLIED_HOMEWORLD_HELLO_4": "Resonance and light to you, Captain of the Vanguard!",
    "DO_THIS_BEFORE_SPACE": (
        "Claim the Harmonic Core from <% comm.getStarName(\"Zeta Hyades\", \"bomb\") %> while our Resonators\n"
        "and the Mycelid Chorus strike the Void-Shard patrols guarding the Threshold!"
    ),
    "FLEET_ON_WAY": (
        "Our Veshari Resonators are already sweeping toward <% comm.getConstellation(\"Horologii\", \"samatra\") %>\n"
        "to lure the Void-Shards away from the Threshold!"
    ),
    "SAMATRA": (
        "Our scouts confirm the Threshold rift pulses at <% comm.getStarName(\"Delta Crateris\", \"samatra\") %>\n"
        "in the heart of <% comm.getConstellation(\"Crateris\", \"samatra\") %>. Strike true with the Harmonic Core!"
    ),
    "NO_ULTRON_AT_BOMB": (
        "Do not bring the Great Chime here -- take it straight to our elders at "
        "<% comm.getStarName(\"Beta Aquarii\", \"utwig\") %> so Bell-Spire can sing again!"
    ),
    "name_1": "The Pale Watch",
    "name_2": "The Lantern Accord",
    "name_3": "The Resonance Fleet",
    "name_4": "The Drift of <% state.sis.getCaptainName() %>",
}

DRUUGE_OVERRIDES = {
    "INIT_SPACE_HELLO": (
        "Oi! Hold your thrusters, shiny hull! That's Precursor alloy you're flying!\n"
        "We are the Korrak Syndicate -- sovereign scrap-lords of the Pale Drift!\n"
        "If you want rare Precursor salvage, haul your cargo down to our smelter-hub at "
        "<% comm.getStarName(\"Zeta Persei\", \"druuge\") %>!"
    ),
    "SUBSEQUENT_SPACE_HELLO": "Korrak Dredger on scope! Got salvage, fuel, or 2,500 RU to trade at Korrak Prime?",
    "INITIAL_TRADE_WORLD_HELLO": (
        "Welcome to Korrak Prime -- loudest furnace in the Pale Drift!\n"
        "You know why the Stillness hasn't turned the Korrak Syndicate Numb, Captain?\n"
        "Because nothing stays quiet when forty thousand blast-furnaces and debt-auctions are roaring!\n"
        "We hoard the finest Precursor scrap in the cluster -- including the Veshari's Chime Sphere (2,500 RU).\n"
        "Care to make a deal?"
    ),
    "SSQ_TRADE_WORLD_HELLO_1": "Back at the Korrak Trade Spire! Every relic has a price -- what are you spending?",
    "SSQ_TRADE_WORLD_HELLO_2": "The smelters never sleep, Captain. Ready to trade salvage for Precursor hardware?",
    "SSQ_TRADE_WORLD_HELLO_3": "Mind the slag-vents and open your cargo manifest, Captain!",
    "SSQ_TRADE_WORLD_HELLO_4": "Korrak Syndicate Trading Floor open! No Stillness allowed on the docks!",
    "TRADE_FOR_SPHERE": (
        "Aha! Eyeing that singing rose-quartz Chime Sphere we liberated from the Veshari, are you?\n"
        "No need to sell your own crew, Captain -- the Korrak Syndicate respects clean metal!\n"
        "Pay us 2,500 Resource Units in refined salvage and the Chime Sphere is yours on the spot!"
    ),
    "WE_SELL_FOR_CREW": (
        "For the Chime Sphere we take 2,500 RU straight from your Lantern ledger -- zero crew lost!\n"
        "For extra Dredger hulls or furnace fuel, we still trade for tough hands if your RU bin is dry."
    ),
    "SPHERE_IS": (
        "A flawless Precursor Chime Sphere -- humming right at the frequency the Veshari weep for.\n"
        "2,500 RU and it rides out in your Vanguard's hold."
    ),
    "GEN_INFO_AT_TRADE_WORLD_1": (
        "Word on the scrap-lanes: the Stillness is swallowing the outer constellations one by one.\n"
        "Makes Precursor Anchors worth triple what they were last season!"
    ),
    "GEN_INFO_AT_TRADE_WORLD_2": (
        "The Veshari bell-makers went completely silent after we stripped their Great Chime.\n"
        "Heard the other two crystals drifted to silent ruins at <% comm.getStarName(\"Gamma Krueger\", \"pkunk\") %>\n"
        "and <% comm.getStarName(\"Zeta Draconis\", \"aqua helix\") %>!"
    ),
    "GEN_INFO_AT_TRADE_WORLD_3": (
        "Don't bother trying to rob the Iron Penitents -- their Anchorite dreadnoughts shoot first,\n"
        "though rumor says they honor anyone carrying a true Precursor Anchor relic!"
    ),
    "GEN_INFO_AT_TRADE_WORLD_4": (
        "Heard a rumor about surviving humans -- 'Androsynth Echoes' -- hiding in lead bunkers\n"
        "at <% comm.getStarName(\"Betelgeuse\", \"syreen\") %>! Secrets like theirs fetch a fortune!"
    ),
    "INIT_BOMB_WORLD_HELLO": (
        "Back off, shiny ship! The Veshari dropped their guard, so this Precursor Harmonic Core\n"
        "belongs to the Korrak Syndicate now! Finders keepers!"
    ),
    "NOT_GET_BOMB": "Hand over a genuine Precursor Harmonic Core for free? You must think we've gone Numb!",
    "FIGHT_FOR_BOMB": "Then let our Dredgers pry it out of your wreckage!",
    "buy_druuge_ship": "Sell us a Korrak Dredger.",
    "buy_rosy_sphere": "We want to buy the Veshari Chime Sphere (2,500 RU).",
}

SUPOX_OVERRIDES = {
    "NEUTRAL_SPACE_HELLO_1": (
        "Softly, brightly! Our spore-fronds sense your Precursor hull vibrating across the mist!\n"
        "We are the Mycelid Chorus -- the fungal archivists of the Pale Drift."
    ),
    "NEUTRAL_SPACE_HELLO_2": (
        "A living mind un-touched by the Numbness! How rare, how loud, how fragrant with memory!"
    ),
    "NEUTRAL_HOMEWORLD_HELLO_1": (
        "Welcome to Spore-Heart, star-traveler! Our memory-forest remembers ten thousand seasons\n"
        "of the Pale Drift -- though the Bleed is poisoning our outer roots."
    ),
    "NEUTRAL_HOMEWORLD_HELLO_2": (
        "Tread gently over our canopy, friend. Our roots are aching for the song of the Veshari Great Chime."
    ),
    "ALLIED_HOMEWORLD_HELLO_1": "The Great Chime rings again! Our memory-forest is blooming in turquoise light, Captain!",
    "ALLIED_HOMEWORLD_HELLO_2": (
        "Welcome home to our <% comm.getColor(\"Green\", \"supox\") %> star, bright ally! The Chorus sings for the Vanguard!"
    ),
    "ALLIED_HOMEWORLD_HELLO_3": "Every spore in our archive carries your story now, Captain -- the Stillness can never erase you!",
    "ALLIED_HOMEWORLD_HELLO_4": "Our agile Spore-Pods stand ready to dart through the Void-Shards at your command!",
    "i_am": "I am Captain <% state.sis.getCaptainName() %>.",
    "WE_ARE_SUPOX": "And we are the Mycelid Chorus -- ten million root-minds speaking as one!",
    "my_ship": "We sail aboard the Precursor flagship <% state.sis.getShipName() %>.",
    "OUR_SHIP": "Our living Spore-Pods grew from the same ancient roots that watched the Precursors depart!",
    "from_alliance": "We represent <% comm.getPhrase(\"name_\" .. (state.prop.get(\"NEW_ALLIANCE_NAME\") + 1)) %>.",
    "FROM_SUPOX": "A bright banner against the quiet dark! We welcome your accord!",
    "tell_us_of_your_species": "Tell us about the Mycelid Chorus and your memory-forest.",
    "OUR_SPECIES": (
        "Beneath the canopy of our <% comm.getColor(\"green\", \"supox\") %> sun, our mycelium stores\n"
        "the living memories of every extinct race the Stillness erased. As long as our roots breathe,\n"
        "the Pale Drift is not truly forgotten."
    ),
    "UTWIG_NEARBY": (
        "Our dearest partners are the Veshari bell-makers at <% comm.getStarName(\"Beta Aquarii\", \"utwig\") %>!\n"
        "Their crystal bells vibrate through our soil, keeping the Numbness out of our spore-beds."
    ),
    "BROKE_ULTRON": (
        "Tragedy! The Korrak scrap-lords broke the Veshari's Great Chime and scattered its three crystals.\n"
        "Now the Veshari sit in silence, and the outer edge of our memory-forest is turning pale and gray."
    ),
    "TAKE_ULTRON": (
        "We rescued the cracked husk of the Great Chime from the ashes! Please -- take it, Captain!\n"
        "Our root-archive tracked all three missing crystals across the Pale Drift:\n"
        "1) Chime Sphere: Korrak Prime at <% comm.getStarName(\"Zeta Persei\", \"druuge\") %> (2,500 RU).\n"
        "2) Crystal Spindle: Silent ruins at <% comm.getStarName(\"Gamma Krueger\", \"pkunk\") %>.\n"
        "3) Resonance Helix: Unguarded ruins at <% comm.getStarName(\"Zeta Draconis\", \"aqua helix\") %>."
    ),
    "ANCIENT_RHYME": (
        "Our root-archive remembers the exact coordinates for the three Great Chime crystals:\n"
        "A Chime Sphere sold at <% comm.getStarName(\"Zeta Persei\", \"druuge\") %> (Korrak Prime, 2,500 RU),\n"
        "A Crystal Spindle in silent ruins at <% comm.getStarName(\"Gamma Krueger\", \"pkunk\") %>,\n"
        "A Resonance Helix waiting at <% comm.getStarName(\"Zeta Draconis\", \"aqua helix\") %> --\n"
        "Unite all three and bring the restored Chime to the Veshari at <% comm.getStarName(\"Beta Aquarii\", \"utwig\") %>!"
    ),
    "GOOD_GIVE_TO_UTWIG": (
        "OH! Listen to the soil hum beneath our <% comm.getColor(\"green\", \"supox\") %> star!\n"
        "The Great Chime is whole! Hurry -- carry it to the Veshari elders at <% comm.getStarName(\"Beta Aquarii\", \"utwig\") %>!"
    ),
    "GOOD_HINTS": (
        "Our deepest roots recall a Precursor Beacon World orbiting an <% comm.getColor(\"orange\", \"rainbow 7\") %> sun\n"
        "at <% comm.getStarName(\"Beta Leporis\", \"rainbow 7\") %> -- one stepping-stone on the "
        "<% comm.swapIfSeeded(\"long\", \"pale\") %> evacuation trail toward the Eleventh Rainbow World!"
    ),
    "SAMATRA": (
        "Our Spore-Pods traced the Bleed's deepest taproot directly to <% comm.getStarName(\"the Crateris stars\", \"samatra\") %>.\n"
        "That is where the Threshold waits!"
    ),
    "name_1": "The Pale Watch",
    "name_2": "The Lantern Accord",
    "name_3": "The Resonance Fleet",
    "name_4": "The Drift of <% state.sis.getCaptainName() %>",
}

SYREEN_OVERRIDES = {
    "HELLO_BEFORE_AMBUSH_1": (
        "Hold fire! Scan that hull signature -- that's a human-crewed Precursor starship!\n"
        "Captain, this is Archivist Vance of the Androsynth Echoes, transmitting from Echo Vault.\n"
        "I never thought we would hear another voice from Sol after forty thousand light-years of exile."
    ),
    "HELLO_BEFORE_AMBUSH_2": (
        "Archivist Vance here, on shielded lead-band frequency. Keep your subspace transmitters low --\n"
        "Below listens when minds get too curious."
    ),
    "HELLO_BEFORE_AMBUSH_3": "Welcome to Echo Vault, Captain. Every dome here is wrapped in six feet of lead to block the Stillness.",
    "HELLO_BEFORE_AMBUSH_4": "Human signals in the Pale Drift... pinch me, Captain, before I think the Bleed is hallucinating.",
    "we_are_vindicator": (
        "I am Captain <% state.sis.getCaptainName() %> of the <% state.sis.getShipName() %>. "
        "We thought the Androsynth perished when the Orz appeared!"
    ),
    "WELCOME_VINDICATOR": (
        "Most of our colonies back in Orion did, Captain <% state.sis.getCaptainName() %>.\n"
        "When our dimensional drives tore the veil open, the Orz -- the fingers of Below -- poured through.\n"
        "Twenty-four of our ships made a blind emergency jump through QuasiSpace and crash-landed here\n"
        "in the Pale Drift. Seeing the <% state.sis.getShipName() %> alive gives us hope for the first time in decades."
    ),
    "what_about_homeworld": "What did you learn about the Orz and the Voice of Below?",
    "ABOUT_HOMEWORLD": (
        "The Orz aren't an alien empire, Captain -- they're projections from a deeper reality Below QuasiSpace!\n"
        "And the Stillness is what happens when Below leans too close to our universe.\n"
        "We tracked its fungal resonance signatures back toward <% comm.getStarName(\"Beta Copernicus\", \"egg case 0\") %>."
    ),
    "what_doing_here": "How have the Androsynth Echoes survived the Stillness so long?",
    "OUR_NEW_WORLD": (
        "Lead bunkers, white-noise generators, and stubborn human curiosity.\n"
        "We also discovered the Iron Penitents' hidden Stabilizer Vault -- packed with Anchor-grade warships\n"
        "that can help break the Void-Shard blockade at the Threshold."
    ),
    "OPEN_VAULT": (
        "The Iron Penitents sealed an entire reserve fleet inside a subterranean Stabilizer Vault\n"
        "before the Bleed escalated. Our engineers built a lead-shielded Echo Shuttle capable of\n"
        "unlocking the vault's acoustic seals without alerting the Stillness!"
    ),
    "DONT_KNOW_WHERE": (
        "Our long-range scans pinpointed the Iron Penitent Stabilizer Vault orbiting a <% comm.getColor(\"either red or orange\", \"ship vault\") %> star\n"
        "at <% comm.getStarName(\"Epsilon Camelopardalis\", \"ship vault\") %>!\n"
        "Fly there to verify the seal, report back to me, and I will hand over the Echo Shuttle immediately."
    ),
    "been_there": "We already found the Iron Penitent Stabilizer Vault at <% comm.getStarName(\"Epsilon Camelopardalis\", \"ship vault\") %>!",
    "found_vault": "We located the Stabilizer Vault at <% comm.getStarName(\"Epsilon Camelopardalis\", \"ship vault\") %>!",
    "GIVE_SHUTTLE": (
        "Outstanding! Transferring the lead-shielded Echo Shuttle to your Vanguard's hangar now.\n"
        "Fly straight back to <% comm.getStarName(\"Epsilon Camelopardalis\", \"ship vault\") %>, unlock the Stabilizer Vault,\n"
        "and our Echo fleet will immediately join the Lantern Accord and push back the Stillness Sphere!"
    ),
    "OK_FOUND_VAULT": (
        "The Stabilizer Vault is unsealed and our lead-shielded Echo fleet is airborne!\n"
        "You can feel the Stillness retreating from <% comm.getStarName(\"Organon\", \"mycon trap\") %> already --\n"
        "our patrols around <% comm.getStarName(\"Organon\", \"mycon trap\") %> are locked in, and Echo craft are now unlocked in the Lantern Dockyard!"
    ),
    "HELLO_AFTER_AMBUSH_1": (
        "Our Echoes are flying free across the Drift -- even past <% comm.getStarName(\"Organon\", \"mycon trap\") %>!\n"
        "Archivist Vance reporting: our lead-shielded fleet stands ready for the final push to the Threshold!"
    ),
    "HELLO_AFTER_AMBUSH_2": "Archivist Vance standing by, Captain. Our lead-shielded Echoes have your flank.",
    "HELLO_AFTER_AMBUSH_3": "Together we'll prove to the Voice of Below that humanity refuses to go quiet!",
    "HELLO_AFTER_AMBUSH_4": "Echo Vault sensors are locked onto the Threshold. Ready when you are, Captain!",
    "GENERAL_INFO_AFTER_AMBUSH_2": (
        "Long-range arrays show heavy Void-Shard density shifting near <% comm.getConstellation(\"Horologii\", \"samatra\") %>.\n"
        "The Threshold is right behind that screen at <% comm.getStarName(\"Delta Crateris\", \"samatra\") %>."
    ),
    "OK_HINT": (
        "Check the <% comm.getColor(\"red or maybe orange\", \"ship vault\") %> star <% comm.getStarName(\"Epsilon Camelopardalis\", \"ship vault\") %>\n"
        "for the Iron Penitent Stabilizer Vault -- there is a QuasiSpace portal right nearby!"
    ),
    "OK_REPEAT_PLAN": (
        "With the Stabilizer Vault open and our patrols guarding <% comm.getStarName(\"Organon\", \"mycon trap\") %>,\n"
        "our Echo ships are yours at the Lantern Dockyard whenever you're ready for the Threshold!"
    ),
    "what_about_us": "Archivist Vance -- once we seal the Threshold, will the Androsynth Echoes come home to Earth?",
    "ABOUT_US": (
        "Forty thousand light-years of exile is long enough, Captain.\n"
        "When the Long Door Home opens, the Androsynth Echoes will sail through it right beside the Vanguard."
    ),
}

URQUAN_OVERRIDES = {
    "INIT_HELLO": (
        "Halt, small vessel! You cross the perimeter of the Iron Penitents!\n"
        "We are Ur-Quan -- yet neither Kzer-Za slavers nor Kohr-Ah destroyers.\n"
        "Centuries ago we followed a Precursor warning into this Drift and swore a Third Doctrine:\n"
        "THE PATH OF THE ANCHOR. Until the Bleed is sealed, none shall disturb our watch!"
    ),
    "SUBSEQUENT_HELLO_1": "The Iron Penitents hold the Threshold Watch. State your purpose or yield, human.",
    "SUBSEQUENT_HELLO_2": "Our Anchorite dreadnoughts endure so the Stillness does not consume the stars. Stand aside.",
    "SUBSEQUENT_HELLO_3": "You carry a Precursor hull, yet your crew is fragile. Do not interfere with our penance.",
    "SUBSEQUENT_HELLO_4": "The Path of the Anchor demands absolute vigilance. Withdraw from our cordon!",
    "HELLO_SAMATRA": (
        "You dare approach the Threshold itself?!\n"
        "Even knowing the Voice of Below sleeps behind this rift, you bring a Precursor flagship here?\n"
        "Stand down or be broken upon the Anchorite line!"
    ),
    "SENSE_EVIL": (
        "WAIT!! That harmonic signature -- you carry true Precursor Anchor resonance!!\n"
        "Hold fire... my carapace rings clear... speak, Precursor heir!"
    ),
    "INIT_URQUAN_WAKE_UP": (
        "Stand down all lances! Look at that vessel's Anchor harmonics -- the Bleed cannot touch them!\n"
        "Captain... for two centuries we believed only endless quarantine could hold back the Stillness.\n"
        "Speak the Oath of the Anchor -- show us you truly came to seal the Threshold!"
    ),
    "URQUAN_STORY": (
        "Before the Doctrinal Conflict tore our kin apart in the Orion Arm, our expedition traced a\n"
        "Precursor distress signal across QuasiSpace into the Pale Drift.\n"
        "We vowed never to enslave and never to cleanse -- only to anchor the breach until a worthy\n"
        "Precursor heir arrived with the Harmonic Anchors!\n"
        "You have proven your Oath! Our Anchorite dreadnoughts stand down from the Threshold cordon\n"
        "and pledge our shipyard schematics to your Lantern Accord!"
    ),
    "key_phrase": "By the Oath of the Anchor -- we carry the Precursor relics to seal the Threshold together!",
    "you_must_surrender": "Lower your shields, Penitents -- we are here to seal the Threshold together!",
    "NOPE": "A Warden does not lay down his lance on empty words. Bring proof of the Anchors (Stillness Ward, Vault Seal, or Harmonic Core)!",
    "GENERAL_INFO_1": (
        "The Void-Shards of the Stillness are no longer Ur-Quan -- their minds were hollowed out by the Bleed\n"
        "and remade into silent heralds of Below."
    ),
    "GENERAL_INFO_2": (
        "Guard the Harmonic Core well, Captain. Only the Lattice Architects can fuse it into your Precursor hull."
    ),
    "GENERAL_INFO_3": (
        "Our fallen sister-ship left an intact Anchor Core in the Drift -- deliver it through QuasiSpace to the Arilou Watchers!"
    ),
    "GENERAL_INFO_4": (
        "Should you break the Threshold, human, our long vigil will end -- and the Iron Penitents will know peace."
    ),
    "GOODBYE_WARS_OVER": (
        "The Anchorite cordon is lifted! Sail to the Threshold, Precursor heir -- the Iron Penitents salute you!"
    ),
}

KOHRAH_OVERRIDES = {
    "HELLO_AND_DIE_1": (
        "Hush, noisy spark. Why do you carry so much grief, memory, and clamor across forty thousand light-years?\n"
        "We are the Stillness -- the Voice of Below. Lay down your thoughts, and rest in mirror-flat quiet."
    ),
    "HELLO_AND_DIE_2": (
        "Static. Clatter. Endless human questioning. How exhausting it must be to remain awake.\n"
        "Our Void-Shards will gently un-write your hull from memory."
    ),
    "HELLO_AND_DIE_3": (
        "The Arilou Sleepers already understand. The Precursors fled when they heard our lullaby.\n"
        "Soon your Lantern will dim, and the Pale Drift will be perfectly serene."
    ),
    "HELLO_AND_DIE_4": (
        "Do not struggle against the Bleed, Captain. Forgetting is not pain -- forgetting is peace."
    ),
    "HELLO_AND_DIE_5": "Every star you chart only delays the quiet. Let our hush-nova silence your engines.",
    "HELLO_AND_DIE_6": "Your Vanguard hums with old Precursor defiance. We erased their cities; we shall smooth your hull too.",
    "HELLO_AND_DIE_7": "Why fight to reopen a Long Door Home when silence waits right here?",
    "HELLO_AND_DIE_8": "Step into the Still Zone, small noise. You will not even miss your name.",
    "HELLO_SAMATRA": (
        "SO... THE LOUDEST SPARK IN THE GALAXY REACHES THE THRESHOLD ITSELF.\n"
        "You carry the Five Harmonic Anchors -- crystal song, stubborn memory, human static.\n"
        "Come then! Let us see whether your little chorus can drown out the Voice of Below!"
    ),
    "SENSE_EVIL": (
        "A psychic echo?! Useless! You cannot compel the Stillness -- there is no mind left here to bend!"
    ),
    "why_do_you_destroy": "Why are you turning entire civilizations Numb across the Pale Drift?",
    "WE_WERE_SLAVES": (
        "We do not destroy -- we soothe! Consciousness is a fever that burns across the void,\n"
        "filled with war, fear, and longing. When Below drinks that noise, every world becomes glass-calm."
    ),
    "relationship_with_urquan": "What did you do to the Ur-Quan whose hulls you fly?",
    "WE_ARE_URQUAN_TOO": (
        "These black carapaces once belonged to proud hunters who sailed too close to the Threshold.\n"
        "We lifted their burden of rage and filled their empty shells with serene silence."
    ),
    "what_about_culture": "Is anything left alive inside the Still Zones?",
    "BONE_GARDENS": (
        "Cities of unbroken glass, libraries with blank white pages, crews smiling in motionless orbit.\n"
        "No sorrow. No curiosity. No noise. Perfection."
    ),
    "GOODBYE_AND_DIE": "Be still now, noisy spark.",
    "GAME_OVER_DUDE": (
        "The Lantern has gone dark. The Pale Drift is quiet at last -- and through the open Door,\n"
        "a gentle hush begins to drift toward Sol..."
    ),
}

ORZ_OVERRIDES = {
    "INIT_HELLO": (
        "Oh! Oh! So *bright*!! New *campers* fell right through the *Pale Ceiling*!\n"
        "Happy day! We are *Orz*! Look how loud your *fuzzy thoughts* dance above *Below*!"
    ),
    "who_you": "Wait -- you're Orz! How are you forty thousand light-years out in the Pale Drift?",
    "WE_ARE_ORZ": (
        "Silly *camper*! Distance is only for *flat* things up in *Heavy Space*!\n"
        "Down *Below*, everything touches! We poke our *fingers* up at the Smiling Reef and wave!"
    ),
    "why_here": "Are the Orz causing the Still Zones and the Bleed?!",
    "HERE_BECAUSE": (
        "Oh no, no! *Stillness* is the *Quiet Neighbor* down *Below* -- very rude, eats all the *party*!\n"
        "Orz like *dancing* and *noisy campers*! If *Quiet Neighbor* makes the Drift *flat*, nobody plays!"
    ),
    "ALLIED_SPACE_HELLO_1": "Hello *loud friend*! Still making *glorious static* against the *Quiet Neighbor*?",
    "ALLIED_SPACE_HELLO_2": "Happy *dancing* in the Pale Drift! Let us *poke* some *Void-Shards* together!",
    "ALLIED_SPACE_HELLO_3": "Your *Vanguard* hums like a *bright bell*! Even *Below* can hear it!",
    "ALLIED_SPACE_HELLO_4": "Watch out for *Still Zones*, silly friend -- too *flat*, not enough *party*!",
    "GENERAL_INFO_ALLY_1": (
        "The *Arilou* built tiny windows in *QuasiSpace* so *Quiet Neighbor* wouldn't notice.\n"
        "Oops! Window cracked! Now *Stillness* leaks out!"
    ),
    "GENERAL_INFO_ALLY_2": (
        "Listen closely, *noisy friend*! At <% comm.getPoint(\"372.1, 261.9\", \"taalo protector\") %>\n"
        "sits a *Stillness Ward* -- makes *campers* too loud for *Quiet Neighbor* to hush!"
    ),
    "GENERAL_INFO_ALLY_3": (
        "Look out for *Androsynth* hiding in *heavy boxes*! They were very rude to us earlier,\n"
        "always tearing *holes* without knocking!"
    ),
    "GENERAL_INFO_ALLY_4": (
        "When you shut the *Threshold*, *Quiet Neighbor* goes back to sleep -- and *Orz* keep dancing!"
    ),
    "where_androsyn": "We found surviving Androsynth Echoes in the Drift! What really happened to them?",
    "DISEMBLE_ABOUT_ANDROSYN": (
        "Oh... *those* campers! They played with *thin doors* and fell *Below* without *boots*!\n"
        "Let us not talk about *spilled soup*, happy friend -- talk about *dancing* instead!"
    ),
    "must_know_about_androsyn": "Stop dodging! Your translator is glitching -- tell us the truth about Below!",
    "KNOW_TOO_MUCH": (
        "*STATIC* -- *NOT* polite! *Do not look down the well, camper!!*\n"
        "If you *stare* into *Below*, *Below* stares *RIGHT BACK*! Party is *OVER*!"
    ),
    "we_are_vindicator": (
        "I am Captain <% state.sis.getCaptainName() %> of the <% state.sis.getShipName() %>, "
        "seeking allies against the Stillness."
    ),
    "ANGRY_PLACE": (
        "This reef belongs to *Orz*! Go away to <% comm.getStarName(\"Gamma Vulpeculae\", \"orz\") %>\n"
        "before we *pinch* your hull!"
    ),
    "CANT_ALLY_HERE": (
        "Too busy *holding the floor* here! Visit our *Smiling Reef* at "
        "<% comm.getPoint(\"371.3, 253.7\", \"orz\") %> to talk *party*!"
    ),
}

SPATHI_OVERRIDES = {
    "SORRY_ABOUT_THAT": (
        "YIKES!! Don't shoot!! Please don't shoot, Captain!!\n"
        "It's me -- Scout Clench!! I accidentally stowed away in your wake during the 2159 fatigue-storm!\n"
        "My navigation console blew out and threw my pod straight into Quiet Rim -- wait, my long-range\n"
        "panic-beacon just picked up an OLDER lost Spathi colony hiding around <% comm.getPoint(\"241.6, 368.7\", \"spathi\") %>!"
    ),
    "identify": "Hold on -- who are you and how did a Spathi get into the Pale Drift?!",
    "I_FWIFFO": (
        "I am Scout Clench, Third-Class Rear-Guard Lookout! I was merely inspecting your landing bay\n"
        "for safety hazards back near Sol when the Arilou opened that glowing Pale Door and SUCKED US ALL IN!\n"
        "Forty thousand light-years from Spathiwa -- though apparently our missing Ultimate Retreat Flotilla\n"
        "got pulled into this exact cluster years ago and already built a triple-bolted moon bunker!"
    ),
    "ABOUT_OTHER_RACES": (
        "This whole Pale Drift is a nightmare! Giant crystal bells, angry scrap-lords, whispering darkness,\n"
        "and rumor has it lead-bunker humans hiding out past <% comm.getConstellation(\"BugSquirt\", \"syreen\") %>!\n"
        "I just want to curl up in a cargo bay with twelve locking bulkheads!"
    ),
    "COORDINATES_ARE": (
        "Look for a cozy <% comm.getColor(\"orange\", \"spathi\") %> star where our vanished Ultimate Retreat Flotilla dug a bunker!"
    ),
    "FAKE_COORDINATES": (
        "Er... definitely check <% comm.getPoint(\"(570.4, 979.5)\", \"vux beast\") %>! Totally safe! No monsters at all!"
    ),
    "WILL_JOIN": (
        "Wait -- you'll let me fly behind your big armored Precursor hull where the Stillness can't reach me?!\n"
        "DEAL!! Scout Clench reporting for ultra-cautious escort duty, Captain!"
    ),
    "GENERAL_INFO_SPACE_2": (
        "Psst! My long-range coward-sensors picked up the natural Arilou Pale Door "
        "<% comm.swapIfSeeded(\"between the \", \"by the \") %>"
        "<% comm.getConstellation(\"Circini and Chandrasekhar\", \"arilou\") %>"
        "<% comm.swapIfSeeded(\" star clusters\", \" star system\") %>!\n"
        "Opens for 8 whole days every month starting the 14th -- or just fire your Pale Door Key!"
    ),
    "OK_WE_FIGHT_AT_PLUTO": (
        "AAAH!! Fine! If you must know, my vanished cousins hid near an <% comm.getColor(\"Orange\", \"spathi\") %> star! Now let me run away!"
    ),
}

SAFEONES_OVERRIDES = {
    "HELLO_ALLIES_1": (
        "Welcome back to Spathi Refuge, Captain! Our bunker doors are triple-bolted and our bluffing buoys are humming!"
    ),
    "HELLO_ALLIES_2": (
        "Greetings from the High Spathi Drift-Refuge Council! Please keep your voice down so Below doesn't hear us!"
    ),
    "HELLO_ALLIES_3": "Hello Captain! Have you sealed the Pale Drift yet so our whole Retreat Flotilla can go home to Spathiwa?",
    "ABOUT_HIERARCHY": (
        "The Iron Penitents near <% comm.getConstellation(\"Draconis\", \"thraddash\") %> are big and scary,\n"
        "though oddly polite compared to the old Ur-Quan. Still, we prefer watching them from three sectors away!"
    ),
    "ABOUT_ALLIANCE": (
        "We heard brave little scouts near <% comm.getConstellation(\"Tucanae\", \"zoqfot\") %> and a monument at "
        "<% comm.getStarName(\"Beta Herculis\", \"spathi monument\") %>. Too heroic for our tastes!"
    ),
    "ABOUT_OTHER": (
        "Stay away from <% comm.getConstellation(\"Orionis\", \"talking pet\") %> -- there's a spooky signal\n"
        "coming out of there that gives every Spathi a migraine!"
    ),
    "ABOUT_PRECURSORS": (
        "Precursors built the Five Harmonic Anchors and then left through the Rainbow Worlds --\n"
        "which proves they had superb Spathi-level survival instincts!"
    ),
}

CHMMR_OVERRIDES = {
    "WHY_YOU_HERE_1": (
        "resonance detected... vessel of precursor alloy... why do you wake the dormant lattice?"
    ),
    "WHY_YOU_HERE_2": "our crystalline matrices are locked in deep stasis... speak briefly, voyager.",
    "WHY_YOU_HERE_3": "the stillness presses against our stasis-shell... what do you seek?",
    "WHY_YOU_HERE_4": "our focus is stretched thin holding the forge quiet... state your need.",
    "find_out_whats_up": "Who are you? Why is this whole world sealed inside a crystalline stasis shell?",
    "HYBRID_PROCESS": (
        "we are the lattice architects -- ancient crystalline caretakers left behind by the precursors\n"
        "to maintain the harmonic anchors of the pale drift.\n"
        "when the stillness first cracked quasi-space, we sealed our forge in thermal stasis to survive."
    ),
    "need_help": "The Bleed is swallowing the Pale Drift! We need your help to seal the Threshold!",
    "CANT_HELP": (
        "our stasis lattice cannot unlock on its own for another century.\n"
        "without a tremendous burst of precursor solar harmonics, we remain bound beneath this shell."
    ),
    "why_no_help": "Why can't you wake up right now?!",
    "LONG_TIME": (
        "re-igniting a precursor harmonic forge requires stellar-scale flare energy.\n"
        "until our core reaches resonance, we can only offer counsel through the shell."
    ),
    "what_if_more_energy": "What if we brought a Precursor Flare Stabilizer to flood your stasis shell with energy?",
    "DANGER_TO_US": (
        "a precursor flare stabilizer! yes -- activating one in orbit above our forge would shatter\n"
        "the stasis shell instantly and bring the lattice architects back to full harmonic power!\n"
        "deliver the anchor core from <% comm.getStarName(\"Alpha Pavonis\", \"urquan wreck\") %> to the arilou watchers\n"
        "at falayalaralfali inside quasispace and they will entrust you with the flare stabilizer."
    ),
    "need_advice": "Give us your counsel on sealing the Threshold and stopping the Stillness.",
    "WHAT_ADVICE": "our ancient archives are open to you, precursor heir... ask what you will.",
    "how_defeat_urquan": "How can we seal the Threshold and push back the Voice of Below?",
    "DEFEAT_LIKE_SO": (
        "to collapse the threshold tear permanently, you must acquire the precursor harmonic core\n"
        "guarded by the veshari bell-makers, bring it to us once we are awakened so we can fuse it\n"
        "into your flagship's spine, and secure passage past the iron penitent cordon."
    ),
    "what_about_bomb": "We have the Precursor Harmonic Core from the Veshari! Can it seal the Threshold?",
    "ABOUT_BOMB": (
        "on its own, the harmonic core lacks directional focus.\n"
        "awaken our forge with the flare stabilizer and we will fuse crystal amplifiers directly into your hull!"
    ),
    "what_about_sun_device": "The Arilou Watchers gave us this Flare Stabilizer! Is this what unlocks your forge?",
    "ABOUT_SUN_DEVICE": (
        "yes!! that is a genuine precursor flare stabilizer!\n"
        "activate it from your devices menu right here in orbit above our shell and we shall awaken!"
    ),
    "what_about_samatra": "What do the Precursor archives say about the Threshold itself?",
    "ABOUT_SAMATRA": (
        "the threshold is the deepest scar between heavy space and below.\n"
        "void-shards guard its rim, and the iron penitents maintain a desperate quarantine around it."
    ),
    "enough_advice": "Thank you, Lattice Architects. That is enough counsel for now.",
    "OK_ENOUGH_ADVICE": "return with the flare stabilizer, voyager. the pale drift awaits your song.",
    "bye_shielded": "Rest well behind your crystal shell. We will awaken you soon.",
    "GOODBYE_SHIELDED": "farewell, noisy heir of the precursors. bring the flare stabilizer to free us.",
    "WE_ARE_FREE": (
        "THE LATTICE IS AWAKE!!\n"
        "YOUR FLARE STABILIZER HAS SHATTERED TEN THOUSAND YEARS OF STASIS!\n"
        "THE HARMONIC FORGE BURNS BRIGHT ONCE MORE!"
    ),
    "WHO_ARE_YOU": "SPEAK YOUR NAME, HEIR WHO WOKE THE LATTICE!",
    "i_am_captain": "I am Captain <% state.sis.getCaptainName() %> of the Precursor flagship <% state.sis.getShipName() %>.",
    "i_am_savior": "We are the Lantern Accord -- come through the Pale Door to seal the Threshold!",
    "i_am_silly": "Just a noisy human with a Flare Stabilizer and a lot of QuasiSpace fuel!",
    "WHY_HAVE_YOU_FREED_US": "TELL US -- HOW FAR HAS THE STILLNESS SPREAD ACROSS THE PALE DRIFT?",
    "serious_1": "The Bleed is swallowing the cluster. We need your Forge to amplify the Harmonic Core!",
    "serious_2": "Together we can seal the Threshold and reopen the Long Door Home to Sol!",
    "silly": "Everything was getting way too quiet out here, so we figured we'd wake the neighbors!",
    "WILL_HELP_ANALYZE_LOGS": (
        "YOUR STATIC BURNS LIKE A NEWBORN STAR, CAPTAIN.\n"
        "WE HAVE SCANNED YOUR SHIP'S PRECURSOR MEMORY CORE AND ASSESSED YOUR READINESS..."
    ),
    "YOU_KNOW_SAMATRA": (
        "YOUR CHARTS ALREADY PINPOINT THE THRESHOLD RIFT AT <% comm.getStarName(\"DELTA CRATERIS\", \"samatra\") %>."
    ),
    "DONT_KNOW_ABOUT_SAMATRA": (
        "WE HAVE UPLOADED THE EXACT COORDINATES OF THE THRESHOLD TO YOUR NAV-COMPUTER."
    ),
    "NEED_DISTRACTION": (
        "HOWEVER, YOU STILL NEED PROTECTION AGAINST THE THRESHOLD CORDON AND BELOW'S WHISPER.\n"
        "OBTAIN THE STILLNESS WARD -- OR SWEAR THE OATH OF THE ANCHOR WITH THE IRON PENITENTS!"
    ),
    "HAVE_TALKING_PET": (
        "EXCELLENT: YOUR ANCHOR RESONANCE AND WARDING WILL CLEAR THE IRON PENITENT CORDON!"
    ),
    "NEED_WEAPON": (
        "YOU DO NOT YET CARRY THE PRECURSOR HARMONIC CORE.\n"
        "RESTORE THE VESHARI GREAT CHIME SO THEY ENTRUST THE HARMONIC CORE TO YOUR FLAGSHIP."
    ),
    "HAVE_BOMB": (
        "YOU CARRY THE PRECURSOR HARMONIC CORE! ITS RESONANCE IS MAGNIFICENT --\n"
        "AND OUR FORGE CAN NOW FUSE IT DIRECTLY INTO YOUR VANGUARD'S SPINE!"
    ),
    "RETURN_WHEN_READY": "RETURN TO THE LATTICE FORGE AS SOON AS BOTH ANCHOR REQUIREMENTS ARE MET!",
    "YOU_ARE_READY": "ALL FIVE HARMONIC ANCHORS ALIGN! YOU ARE READY FOR THE FINAL FUSION!",
    "further_assistance": "Can the Lattice Architects offer any further aid right now?",
    "NO_FURTHER_ASSISTANCE": "GATHER THE HARMONIC CORE AND ANCHOR WARDING FIRST -- THEN WE SHALL FUSE YOUR FLAGSHIP!",
    "tech_help": "Can you share your crystalline ship schematics with our Lantern Dockyard?",
    "USE_OUR_SHIPS_BEFORE": (
        "GLADLY! WE TRANSMIT THE SCHEMATICS FOR OUR ARCHITECT CONDUIT SENTINELS TO THE LANTERN.\n"
        "THEIR TWIN HARMONIC BEAMS WILL SHRED STILLNESS VOID-SHARDS!"
    ),
    "where_weapon": "Where can we find the Precursor Harmonic Core?",
    "PRECURSOR_WEAPON": (
        "THE VESHARI BELL-MAKERS GUARD THE HARMONIC CORE <% comm.swapIfSeeded(\"FAR TOWARDS \", \"NEAR \") %>"
        "<% comm.getConstellation(\"THE CORE\", \"bomb\") %>. MEND THEIR GREAT CHIME AND THEY WILL GIVE IT FREELY!"
    ),
    "where_distraction": "How do we clear the Iron Penitents and survive the Threshold's whisper?",
    "PSYCHIC_WEAPONRY": (
        "RECOVER THE STILLNESS WARD AT <% comm.getStarName(\"Delta Vulpeculae\", \"taalo protector\") %> --\n"
        "OR AID ARCHIVIST VANCE AT <% comm.getStarName(\"Betelgeuse\", \"syreen\") %> TO UNSEAL THE STABILIZER VAULT --\n"
        "THEN SWEAR THE OATH OF THE ANCHOR WITH ANY IRON PENITENT PATROL!"
    ),
    "what_now": "What happens when you fuse the Harmonic Core into the Vanguard?",
    "WE_WILL_IMPROVE_BOMB": (
        "YOUR VANGUARD IS READY FOR FINAL HARMONIC FUSION!\n"
        "WE WILL WIRE TEN CRYSTAL AMPLIFIER ARRAYS DIRECTLY AROUND THE HARMONIC CORE AND MAX YOUR DRIVES!"
    ),
    "MODIFY_VESSEL": (
        "OUR FORGE WILL REPLACE YOUR FORWARD MODULES WITH THE AMPLIFIED HARMONIC CORE,\n"
        "PUSHING THE STILLNESS SPHERE BACK AND TURNING YOUR FLAGSHIP INTO A THRESHOLD-SEALING LANCE!"
    ),
    "wont_hurt_my_ship": "Wait -- when we detonate the Resonance Pulse inside the Threshold, will the Vanguard survive?",
    "WILL_DESTROY_IT": "THE FLAGSHIP'S HULL WILL BE CONSUMED BY THE PULSE -- YET YOUR ESCAPE POD WILL RIDE THE WAVE HOME.",
    "bummer_about_my_ship": "That's a steep price for our old Precursor flagship... no way around it?",
    "DEAD_SILENCE": "ONLY A FULL PRECURSOR FRAME CAN CARRY A RESONANCE PULSE STRONG ENOUGH TO SEAL BELOW FOREVER.",
    "other_assistance": "Will your Architect Conduits join us at the Lantern Dockyard for the final assault?",
    "USE_OUR_SHIPS_AFTER": (
        "OUR ARCHITECT CONDUIT SCHEMATICS ARE TRANSMITTED TO THE LANTERN DOCKYARD.\n"
        "BUILD A WING OF CONDUITS TO ESCORT YOUR AMPLIFIED VANGUARD TO THE THRESHOLD!"
    ),
    "proceed": "Fuse the Harmonic Core into the Vanguard. Let's seal the Pale Drift forever!",
    "TAKE_2_WEEKS": (
        "THE HARMONIC FUSION IS COMPLETE! THE STILLNESS SPHERE IS ALREADY RETREATING!\n"
        "SAIL TO THE THRESHOLD, CAPTAIN, AND LIGHT THE LONG DOOR HOME!"
    ),
    "HELLO_AFTER_BOMB_1": "GREETINGS, HARMONIC CHAMPION. YOUR AMPLIFIED VANGUARD HUMS LIKE A SUN.",
    "HELLO_AFTER_BOMB_2": "THE LATTICE ARCHITECTS STAND WITH YOU, CAPTAIN. HOW MAY WE ASSIST?",
    "whats_up_after_bomb": "Do your sensors detect any final shift around the Threshold?",
    "GENERAL_INFO_AFTER_BOMB_1": (
        "THE STILLNESS IS CONCENTRATING ITS LAST VOID-SHARDS <% comm.swapIfSeeded(\"IN\", \"NEAR\") %> "
        "<% comm.getConstellation(\"CRATERIS\", \"samatra\") %>. STRIKE BEFORE IT RECOVERS!"
    ),
    "GENERAL_INFO_AFTER_BOMB_2": (
        "THE PATH IS CLEAR. FLY DIRECTLY TO THE <% comm.getConstellation(\"CRATERIS\", \"samatra\") %> SYSTEM\n"
        "AND DETONATE THE HARMONIC CORE INSIDE THE THRESHOLD!"
    ),
    "what_do_after_bomb": "What is our final step now?",
    "DO_AFTER_BOMB": (
        "USE YOUR PALE DOOR KEY TO JUMP THROUGH QUASISPACE RIGHT TO THE THRESHOLD PORTAL,\n"
        "BREAK THE VOID-SHARD GUARD, AND SEAL THE VOICE OF BELOW FOREVER!"
    ),
    "bye_after_bomb": "Next stop: the Threshold. Wish us luck, Architects.",
    "GOODBYE_AFTER_BOMB": "MAY THE FIVE HARMONIC ANCHORS SING YOUR WAY BACK TO SOL, CAPTAIN!",
    "bye": "We will return once we have the remaining Anchors.",
    "GOODBYE": "THE LATTICE FORGE BURNS READY FOR YOUR RETURN.",
    "perhaps_not_install": "Hold off on fusing the Core for a moment -- I want to finish a few Drift errands first.",
    "YES": "UNDERSTOOD. RETURN WHENEVER YOU ARE READY FOR THE FINAL FUSION.",
}

# Master map from UQM zip path -> override dict
DIALOGUE_OVERRIDE_MAP = {
    "base/comm/commander/commander.txt": "COMMANDER_OVERRIDES",
    "base/comm/starbase/starbase.txt": "STARBASE_OVERRIDES",
    "base/comm/arilou/arilou.txt": "ARILOU_OVERRIDES",
    "base/comm/melnorme/melnorme.txt": "MELNORME_OVERRIDES",
    "base/comm/utwig/utwig.txt": "UTWIG_OVERRIDES",
    "base/comm/druuge/druuge.txt": "DRUUGE_OVERRIDES",
    "base/comm/supox/supox.txt": "SUPOX_OVERRIDES",
    "base/comm/syreen/syreen.txt": "SYREEN_OVERRIDES",
    "base/comm/urquan/urquan.txt": "URQUAN_OVERRIDES",
    "base/comm/kohrah/kohrah.txt": "KOHRAH_OVERRIDES",
    "base/comm/orz/orz.txt": "ORZ_OVERRIDES",
    "base/comm/spathi/spathi.txt": "SPATHI_OVERRIDES",
    "base/comm/safeones/safeones.txt": "SAFEONES_OVERRIDES",
    "base/comm/chmmr/chmmr.txt": "CHMMR_OVERRIDES",
    "base/comm/talkingpet/talkingpet.txt": "TALKINGPET_OVERRIDES",
    "base/comm/umgah/umgah.txt": "UMGAH_OVERRIDES",
    "base/comm/probe/probe.txt": "PROBE_OVERRIDES",
}

from .wave1_stillness_penitents import KOHRAH_WAVE1_OVERRIDES, URQUAN_WAVE1_OVERRIDES
from .wave1_vance_clench_laleel import SYREEN_WAVE1_OVERRIDES, SPATHI_WAVE1_OVERRIDES
from .wave2_stragglers import TALKINGPET_OVERRIDES, UMGAH_OVERRIDES, PROBE_OVERRIDES
from .wave3_arilou_chmmr import CHMMR_WAVE3
from .wave3_chime_trio import UTWIG_WAVE3, SUPOX_WAVE3, DRUUGE_WAVE3
from .wave3_orz_starbase import ORZ_WAVE3
from .wave3_safeones import SAFEONES_WAVE3

KOHRAH_OVERRIDES.update(KOHRAH_WAVE1_OVERRIDES)
URQUAN_OVERRIDES.update(URQUAN_WAVE1_OVERRIDES)
SYREEN_OVERRIDES.update(SYREEN_WAVE1_OVERRIDES)
SPATHI_OVERRIDES.update(SPATHI_WAVE1_OVERRIDES)
CHMMR_OVERRIDES.update(CHMMR_WAVE3)
UTWIG_OVERRIDES.update(UTWIG_WAVE3)
SUPOX_OVERRIDES.update(SUPOX_WAVE3)
DRUUGE_OVERRIDES.update(DRUUGE_WAVE3)
ORZ_OVERRIDES.update(ORZ_WAVE3)
SAFEONES_OVERRIDES.update(SAFEONES_WAVE3)

