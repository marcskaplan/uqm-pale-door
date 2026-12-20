# -*- coding: utf-8 -*-
"""Wave 1 Deep Story Expansion: All 17 Remaining Planetary Discovery Logs.

Completes 100% (33/33) bespoke Pale Drift coverage for base/lander/*.txt,
turning every ruin, wreck, relay, and orbital station into an interconnected
trail of black-box recordings, conflicting eyewitness logs, and Precursor clues.
"""

LANDER_WAVE1_OVERRIDES = {
    "base/lander/bio/vuxbeast.txt": [
        (
            "---- FIELD CONTAINMENT LOG ----\n"
            "We finally stunned the Pale Drift apex predator prowling the outer ridge!\n"
            "Twelve full stun-battery discharges barely slowed its armored hide before\n"
            "magnetic restraints locked around its mandibles. Even sedated, its neural\n"
            "patterns are violently chaotic -- completely untouched by Stillness hush.\n"
            "Trader Krell or the outer collectors will pay a fortune for this specimen.\n"
            "Returning to the Vanguard before it chews through the cargo bay."
        ),
        (
            "---- FIELD CONTAINMENT LOG ----\n"
            "Second capture confirmed -- our lander stunners were calibrated much better\n"
            "this time, though the beast seemed oddly distracted chewing on salvage\n"
            "from an old Drift patrol vessel. Magnetic cage sealed tight; requesting\n"
            "immediate transfer out of our hangar bay, Captain!"
        ),
    ],
    "base/lander/energy/algoliteruins.txt": [
        (
            "---- DRIFT SURVEY LOG -- ALGOLITE SILENT RUINS ----\n"
            "We found crystalline domes belonging to an extinct Drift people called the\n"
            "Algolites -- standing intact on an airless rock. Their last archived record\n"
            "stops abruptly the day a panicked Spathi scout fleet landed to 'recalibrate\n"
            "the planetary thermostat' against approaching Still Zones. Their weather\n"
            "engines malfunctioned, venting the entire atmosphere in six hours.\n"
            "Note: Trader Krell still uses this disaster as a punchline."
        ),
    ],
    "base/lander/energy/burvixcaster.txt": [
        (
            "---- SALVAGE LOG -- KORRAK DECOY BEACON ----\n"
            "A jury-rigged HyperWave amplifier bolted directly into this moon's bedrock,\n"
            "stamped with Korrak Syndicate smelter serial numbers! Its transmitter has\n"
            "been screaming high-band static straight toward the Threshold -- deliberately\n"
            "drawing Void-Shard patrols away from Korrak Prime and onto the innocent\n"
            "world below. We dismantled the HyperWave Caster and brought it aboard."
        ),
    ],
    "base/lander/energy/burvixeseruins.txt": [
        (
            "---- BLACK-BOX LOG -- SILENCED LISTENING POST ----\n"
            "Ghost-quiet glass spires and fused sensor dishes. These ruins belonged to\n"
            "a peaceful listening-post race who once warned the Korrak Syndicate that\n"
            "Stillness Void-Shards tracked loud HyperWave relays. Their final log reads:\n"
            "'THE KORRAK PLANTED A SCREAMING BEACON ON OUR MOON. VOID-SHARDS IN ORBIT.\n"
            "NO WEAPONS FIRED... ONLY A PALE HUSH FALLING THROUGH THE CEILING...'"
        ),
    ],
    "base/lander/energy/chmmrbase.txt": [
        (
            "---- ORBITAL LOG -- LATTICE ARCHITECT RELAY ----\n"
            "An ancient Precursor-crystal orbital dock silently circling the stasis-locked\n"
            "Forge below. Automated crystalline drones still maintain the hull, blocking\n"
            "salvage attempts. Decoded station logs reveal the Lattice Architects sealed\n"
            "themselves beneath a thermal stasis shell ten millennia ago -- waiting for\n"
            "a vessel carrying genuine Precursor alloy and a solar Flare Stabilizer."
        ),
    ],
    "base/lander/energy/chmmrhome.txt": [
        (
            "---- SURFACE LOG -- SILENT FORGE ----\n"
            "The crystalline Forge below stands shattered and cold -- the Bleed claimed\n"
            "this lattice before we could seal the Threshold. Only whatever Architects\n"
            "already rallied to the Lantern Dockyard remain to fight beside us."
        ),
    ],
    "base/lander/energy/destroyedbase.txt": [
        (
            "---- ORBITAL FORENSICS -- STRIPPED WAYSTATION ----\n"
            "This Drift waystation is a hollow shell. Its reactor ran dry years ago and\n"
            "its escape pods vanished into the mist. Stranger still: every alloy rib and\n"
            "conduit has been cleanly arc-cut and stripped down to bare bulkheads.\n"
            "High-voltage scoring across the airlocks matches runaway Relay Drones\n"
            "harvesting raw mass across the silent rim."
        ),
        (
            "---- ORBITAL FORENSICS -- SILENT HULK ----\n"
            "Another abandoned Pale Drift station picked clean down to the framing.\n"
            "No bodies, no distress logs -- only arc-welder scorch marks left behind\n"
            "by self-replicating salvage drones feeding on dead metal."
        ),
    ],
    "base/lander/energy/earthbase.txt": [
        (
            "---- AUTOMATED LANTERN PERIMETER WARNING ----\n"
            "Unidentified vessel: you are entering Lantern Prime quarantine airspace.\n"
            "Transmit your Vanguard harmonic cipher immediately or clear the Waystation\n"
            "tether before automated defenses lock on."
        ),
    ],
    "base/lander/energy/eggcase.txt": [
        (
            "---- SURFACE SAMPLE -- DEEP-CRUST SPORE CASING ----\n"
            "Wedged beside a roaring sulfuric caldera lies a charred, diamond-hard shell\n"
            "woven from engineered fungal filaments -- impervious to atmospheric entry\n"
            "and mantle magma alike. Isotope readings match the cataclysmic crust fracture\n"
            "that destroyed the Androsynth's First Haven! Archivist Vance at Echo Vault\n"
            "needs to see this physical proof immediately."
        ),
    ],
    "base/lander/energy/fwiffo.txt": [
        (
            "!!!! LANDER MAYDAY -- QUIET RIM SURFACE !!!!\n"
            "Captain! A camouflaged Spathi Eluder pod just popped out from behind a ridge\n"
            "on Quiet Rim and opened fire in sheer panic! Whoever is inside is screaming\n"
            "'DON'T ERASE MY NAME, VOID-SHARD!!' over every open radio band!\n"
            "Our stunner bounced off their hull -- emergency launch initiated!"
        ),
    ],
    "base/lander/energy/maidens.txt": [
        (
            "---- SURFACE RESCUE LOG -- STASIS CRYOPODS ----\n"
            "Inside a heavily shielded menagerie vault we discovered intact stasis\n"
            "cryopods preserving a dozen surviving scouts from the vanished Delta Gorno\n"
            "garrison -- shielded from both the Stillness and the supernova that claimed\n"
            "their star! Cryopods loaded carefully aboard the lander."
        ),
    ],
    "base/lander/energy/shofixtibase.txt": [
        (
            "---- OUTPOST LOG -- REKINDLED GARRISON ----\n"
            "The rescued Drift scouts have reactivated this orbital slipway to assemble\n"
            "nimble interceptor craft for the assault on the Threshold! Limited hull\n"
            "alloys restrict them to maintaining two escorts in your wing at a time."
        ),
        (
            "---- OUTPOST LOG -- REKINDLED GARRISON ----\n"
            "The orbital slipway stands ready to launch fresh escort craft, Captain,\n"
            "though your Vanguard's escort wing is currently at full capacity.\n"
            "Return whenever you have an open bay."
        ),
        (
            "---- OUTPOST LOG -- REKINDLED GARRISON ----\n"
            "Transferring fresh escort interceptors into your open wing slots now!\n"
            "Their engineers remind us that scarce Drift alloys limit them to two\n"
            "active escorts in your fleet at any one time."
        ),
    ],
    "base/lander/energy/spathimonument.txt": [
        (
            "---- SURFACE LOG -- ANCIENT ACCORD MONUMENT ----\n"
            "Standing alone on an empty plateau is a weathered plinth etched in archaic\n"
            "Drift glyphs beside a surprisingly recent brass Spathi plaque:\n"
            "'DEDICATED TO PEACEFUL MUTUAL NON-AGGRESSION AND ALSO PLEASE DO NOT LOOK\n"
            "UNDER THIS ROCK FOR HIDING STOWAWAYS.' Returning to the lander."
        ),
    ],
    "base/lander/energy/syreenbase.txt": [
        (
            "---- ORBITAL LOG -- SHATTERED ECHO OUTPOST ----\n"
            "Lead-lined bulkheads sheared apart by Void-Shard plasma fire -- Echo Vault's\n"
            "orbital relay is gone. Yet telemetry shows several lead-clad emergency pods\n"
            "launched into deep silence seconds before hull breach. If anyone knows how\n"
            "to survive in the dark, it's Archivist Vance's people."
        ),
    ],
    "base/lander/energy/umgahcaster.txt": [
        (
            "---- SURFACE LOG -- CLENCH'S REFUGE NOTE & HYPERWAVE CASTER ----\n"
            "Captain! Beside a giant humming blue HyperWave Caster we found a waterproof\n"
            "note taped squarely to the chassis by the Spathi Drift-Refuge Council:\n\n"
            "  DEAR LOUD HUMANS OF THE VANGUARD,\n"
            "  THANK YOU FOR SHOWING US HOW ANCHOR SHIELDS WORK! WE REPLICATED ONE\n"
            "  AND BOLTED OUR ENTIRE PLANET BEHIND TWELVE LAYERS OF IMPENETRABLE\n"
            "  STASIS GLASS SO THE STILLNESS CAN NEVER FIND US!\n"
            "  SADLY THIS MEANS WE CANNOT SEND ANY MORE ESCORTS. GOOD LUCK SEALING\n"
            "  THE THRESHOLD! WE WILL CHEER VERY QUIETLY FROM UNDER OUR BLANKETS!\n"
            "  P.S. THIS BLUE MACHINE IS THE STATIC-CULT CASTER THAT KEPT PRANK-CALLING\n"
            "  US WITH FAKE VOICES FROM BELOW. PLEASE TAKE IT FAR AWAY FROM US!\n"
            "                          -- THE HIGH SPATHI REFUGE COUNCIL"
        ),
        (
            "---- SURFACE LOG -- ABANDONED HYPERWAVE CASTER ----\n"
            "We recovered a high-output blue HyperWave Caster bolted to a tripod,\n"
            "with a hastily scribbled Spathi note taped to its housing:\n\n"
            "  THIS IS THE STATIC-CULT CASTER THAT KEPT BROADCASTING FAKE MONSTER\n"
            "  VOICES ACROSS THE DRIFT. WE ARE HIDING BEHIND OUR SHIELD NOW.\n"
            "  FINDERS KEEPERS!"
        ),
    ],
    "base/lander/energy/urquanbase.txt": [
        (
            "---- ORBITAL LOG -- FALLEN ANCHORITE BASTION ----\n"
            "This Iron Penitent watch-station has been shattered in orbit -- its bronze\n"
            "anchor seals snapped clean through. The Threshold cordon is weakening."
        ),
        (
            "---- ORBITAL LOG -- SHATTERED VOID-SHARD RELAY ----\n"
            "The obsidian Stillness spire orbiting this world lies broken and dark.\n"
            "For the first time in centuries, the planetary airwaves carry noise again."
        ),
    ],
    "base/lander/energy/zfpcolony.txt": [
        (
            "---- SURFACE LOG -- SILENT OUTER OUTPOST ----\n"
            "Abandoned listening-post domes from an early Drift scout coalition.\n"
            "Unlike worlds bombed in war, every console sits powered down in perfect\n"
            "order, with one last entry left blinking on a screen:\n"
            "'THE STARS PAST CRATERIS STOPPED ANSWERING. TODAY WE FORGOT WHAT WE WERE\n"
            "LISTENING FOR. SHUTTING DOWN RECEIVERS.'"
        ),
    ],
}
