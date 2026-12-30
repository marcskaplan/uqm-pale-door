/*
 *  Pale Drift v0.33 ("The Drift Barter Network & Faction-Exclusive Precursor Tech")
 */

#include "pd21_barter.h"

#include "colors.h"
#include "controls.h"
#include "gendef.h"
#include "globdata.h"
#include "options.h"
#include "pd8_modules.h"
#include "pd15_world_depth.h"
#include "setup.h"
#include "sis.h"
#include "sounds.h"
#include "starmap.h"
#include "units.h"
#include "planets/planets.h"
#include "planets/scan.h"
#include "libs/graphics/gfx_common.h"
#include "libs/inplib.h"
#include "libs/timelib.h"
#include "libs/log.h"

#include <stddef.h>
#include <stdio.h>
#include <string.h>

/* Bit layout inside PD21_TRADE_INV (32 bits):
 *   0..4   (5 bits): Void-Glass (0..31)
 *   5..9   (5 bits): Spore-Amber (0..31)
 *  10..14  (5 bits): Bell-Bronze (0..31)
 *  15..19  (5 bits): Lattice Filament (0..31)
 *  20..24  (5 bits): Hull-Patch Kit (0..31)
 *  25      (1 bit) : Under-Space Drowned Fifth Lamp (+1 Lattice Filament)
 *  26      (1 bit) : Under-Space Amber Graveyard (+1 Lattice Filament +1 Void-Glass)
 *  27..29  (3 bits): Dimmed [STATIC] Star Void-Glass drop count (0..6)
 *
 * Bit layout inside PD21_FACTION_TECH (32 bits):
 *   0..10  (11 bits): 11 Faction-Exclusive Precursor & Alien Schematics
 *  11..18  (8 bits) : Prism-Diamond World surface Lattice Filament drops (slots 0..7)
 *  19..26  (8 bits) : Obsidian Black World surface Void-Glass drops (slots 0..7)
 *  27..29  (3 bits) : Harmonic Lantern Relays held (0..7)
 */

#define PD21_INV_ARCHIVE_WEST_BIT  (1u << 25)
#define PD21_INV_ARCHIVE_EAST_BIT  (1u << 26)
#define PD21_INV_DIM_GLASS_SHIFT   27u
#define PD21_INV_DIM_GLASS_MASK    (7u << PD21_INV_DIM_GLASS_SHIFT)

#define PD21_DIAMOND_DROP_SHIFT    11u
#define PD21_BLACK_DROP_SHIFT      19u
#define PD21_RELAY_SHIFT           27u
#define PD21_RELAY_MASK            (0x7u << PD21_RELAY_SHIFT)
#define PD21_RELAY_MAX_STACK       7

int
PD21_GetCommodity (PD21_CommodityId id)
{
	DWORD raw;
	unsigned shift;
	if ((int)id < 0 || id >= PD21_COM_COUNT)
		return 0;
	if (id == PD21_COM_LANTERN_RELAY)
		return (int)(((DWORD)GET_GAME_STATE (PD21_FACTION_TECH) & PD21_RELAY_MASK) >> PD21_RELAY_SHIFT);
	raw = (DWORD)GET_GAME_STATE (PD21_TRADE_INV);
	shift = (unsigned)id * 5u;
	return (int)((raw >> shift) & 0x1Fu);
}

void
PD21_SetCommodity (PD21_CommodityId id, int count)
{
	DWORD raw, mask;
	unsigned shift;
	if ((int)id < 0 || id >= PD21_COM_COUNT)
		return;
	if (id == PD21_COM_LANTERN_RELAY)
	{
		if (count < 0)
			count = 0;
		else if (count > PD21_RELAY_MAX_STACK)
			count = PD21_RELAY_MAX_STACK;
		raw = (DWORD)GET_GAME_STATE (PD21_FACTION_TECH);
		raw = (raw & ~PD21_RELAY_MASK) | (((DWORD)count & 0x7u) << PD21_RELAY_SHIFT);
		SET_GAME_STATE (PD21_FACTION_TECH, raw);
		return;
	}
	if (count < 0)
		count = 0;
	else if (count > PD21_COM_MAX_STACK)
		count = PD21_COM_MAX_STACK;
	shift = (unsigned)id * 5u;
	mask = 0x1Fu << shift;
	raw = (DWORD)GET_GAME_STATE (PD21_TRADE_INV);
	raw = (raw & ~mask) | (((DWORD)count & 0x1Fu) << shift);
	SET_GAME_STATE (PD21_TRADE_INV, raw);
}

int
PD21_AddCommodity (PD21_CommodityId id, int delta)
{
	int cur = PD21_GetCommodity (id);
	int maxStack = (id == PD21_COM_LANTERN_RELAY) ? PD21_RELAY_MAX_STACK : PD21_COM_MAX_STACK;
	int next = cur + delta;
	if (next < 0)
		next = 0;
	else if (next > maxStack)
		next = maxStack;
	PD21_SetCommodity (id, next);
	return next - cur;
}

int
PD21_GetTotalCommoditiesHeld (void)
{
	int i, total = 0;
	for (i = 0; i < (int)PD21_COM_COUNT; ++i)
		total += PD21_GetCommodity ((PD21_CommodityId)i);
	return total;
}

const char *
PD21_GetCommodityName (PD21_CommodityId id)
{
	switch (id)
	{
		case PD21_COM_VOID_GLASS:       return "Void-Glass";
		case PD21_COM_SPORE_AMBER:      return "Spore-Amber";
		case PD21_COM_BELL_BRONZE:      return "Bell-Bronze";
		case PD21_COM_LATTICE_FILAMENT: return "Lattice Filament";
		case PD21_COM_HULL_PATCH:       return "Hull-Patch Kit";
		case PD21_COM_LANTERN_RELAY:    return "Lantern Relay";
		default:                        return "Unknown";
	}
}

const char *
PD21_GetCommodityShortName (PD21_CommodityId id)
{
	switch (id)
	{
		case PD21_COM_VOID_GLASS:       return "Void-Glass";
		case PD21_COM_SPORE_AMBER:      return "Spore-Amber";
		case PD21_COM_BELL_BRONZE:      return "Bell-Bronze";
		case PD21_COM_LATTICE_FILAMENT: return "Filament";
		case PD21_COM_HULL_PATCH:       return "Patch Kit";
		case PD21_COM_LANTERN_RELAY:    return "Relay";
		default:                        return "Unknown";
	}
}

BOOLEAN
PD21_HasElement (int elemCategory, int amount)
{
	if (amount <= 0)
		return TRUE;
	if (elemCategory < 0 || elemCategory >= NUM_ELEMENT_CATEGORIES)
		return FALSE;
	return ((int)GLOBAL_SIS (ElementAmounts[elemCategory]) >= amount) ? TRUE : FALSE;
}

BOOLEAN
PD21_HasElements2 (int elemA, int amtA, int elemB, int amtB)
{
	if (amtB <= 0 || elemB < 0)
		return PD21_HasElement (elemA, amtA);
	if (elemA == elemB)
		return PD21_HasElement (elemA, amtA + amtB);
	return (PD21_HasElement (elemA, amtA) && PD21_HasElement (elemB, amtB)) ? TRUE : FALSE;
}

BOOLEAN
PD21_SpendElements2 (int elemA, int amtA, int elemB, int amtB)
{
	int i;
	COUNT total = 0;

	if (!PD21_HasElements2 (elemA, amtA, elemB, amtB))
		return FALSE;

	if (amtA > 0 && elemA >= 0 && elemA < NUM_ELEMENT_CATEGORIES)
		GLOBAL_SIS (ElementAmounts[elemA]) -= (COUNT)amtA;
	if (amtB > 0 && elemB >= 0 && elemB < NUM_ELEMENT_CATEGORIES)
		GLOBAL_SIS (ElementAmounts[elemB]) -= (COUNT)amtB;

	for (i = 0; i < NUM_ELEMENT_CATEGORIES; ++i)
		total += GLOBAL_SIS (ElementAmounts[i]);
	GLOBAL_SIS (TotalElementMass) = total;

	if (FlagStatFrame)
		DrawStorageBays (FALSE);
	return TRUE;
}

int
PD21_AddElements (int elemCategory, int amount)
{
	COUNT cap, used, room, add;
	int i;
	COUNT total = 0;

	if (amount <= 0 || elemCategory < 0 || elemCategory >= NUM_ELEMENT_CATEGORIES)
		return 0;

	cap = GetStorageBayCapacity ();
	used = GLOBAL_SIS (TotalElementMass);
	if (used >= cap)
		return 0;
	room = cap - used;
	add = ((COUNT)amount > room) ? room : (COUNT)amount;
	GLOBAL_SIS (ElementAmounts[elemCategory]) += add;

	for (i = 0; i < NUM_ELEMENT_CATEGORIES; ++i)
		total += GLOBAL_SIS (ElementAmounts[i]);
	GLOBAL_SIS (TotalElementMass) = total;

	if (FlagStatFrame)
		DrawStorageBays (FALSE);
	return (int)add;
}

int
PD21_AddFuelUnits (int wholeUnits)
{
	DWORD cap, cur, deltaScaled, actualAdded;
	if (wholeUnits <= 0)
		return 0;
	cap = GetFuelTankCapacity ();
	cur = GLOBAL_SIS (FuelOnBoard);
	if (cur >= cap)
		return 0;
	deltaScaled = (DWORD)wholeUnits * FUEL_TANK_SCALE;
	if (cur + deltaScaled > cap)
		actualAdded = cap - cur;
	else
		actualAdded = deltaScaled;

	if (FlagStatFrame)
		DeltaSISGauges (0, (SIZE)actualAdded, 0);
	else
		GLOBAL_SIS (FuelOnBoard) = cur + actualAdded;

	return (int)(actualAdded / FUEL_TANK_SCALE);
}

int
PD21_RepairDamagedBays (int maxBays)
{
	DWORD mask = PD16_GET_DAMAGED_SLOTS ();
	int repaired = 0;
	COUNT slot;

	if (maxBays <= 0 || mask == 0u)
		return 0;

	/* Prefer repairing general interior bays first (3..12), then weapon hardpoints (13, 0),
	 * so players immediately gain versatile utility/reactor/stealth slots too. */
	for (slot = 3; slot <= 12 && repaired < maxBays; ++slot)
	{
		if (mask & (1u << slot))
		{
			mask &= ~(1u << slot);
			++repaired;
		}
	}
	for (slot = 0; slot < NUM_MODULE_SLOTS && repaired < maxBays; ++slot)
	{
		if (mask & (1u << slot))
		{
			mask &= ~(1u << slot);
			++repaired;
		}
	}

	if (repaired > 0)
	{
		PD16_SET_DAMAGED_SLOTS (mask);
		if (FlagStatFrame)
			DeltaSISGauges (UNDEFINED_DELTA, UNDEFINED_DELTA, UNDEFINED_DELTA);
	}
	return repaired;
}

DWORD
PD21_GetFactionTechBitForModule (BYTE modId)
{
	switch (modId)
	{
		case PD8_STEALTH_BAFFLE:    return PD21_FTECH_BAFFLE;
		case PD8_UTIL_ORE_COMPRESS: return PD21_FTECH_COMPRESS;
		case PD8_UTIL_BIO_CRYO:     return PD21_FTECH_CRYO;
		case PD8_WEAP_STATIC_WEB:   return PD21_FTECH_LULLABY_GUN;
		case PD8_STEALTH_LULLABY:   return PD21_FTECH_LULLABY_COIL;
		case PD8_SPEC_PHASE_CLOAK:  return PD21_FTECH_PHASE_CLOAK;
		case PD8_WEAP_ECHO_BEAM:    return PD21_FTECH_ECHO_BEAM;
		case PD8_STEALTH_NULL_SKIN: return PD21_FTECH_ORZ_SKIN;
		case PD8_WEAP_CHMMR_LANCE:  return PD21_FTECH_PRISM_RAY;
		case PD8_UTIL_AMBER_CORE:   return PD21_FTECH_AMBER_CORE;
		case PD8_WEAP_ABYSSAL_MAW:  return PD21_FTECH_ABYSSAL_MAW;
		default:                    return 0u;
	}
}

BOOLEAN
PD21_IsFactionExclusiveModule (BYTE modId)
{
	return (PD21_GetFactionTechBitForModule (modId) != 0u) ? TRUE : FALSE;
}

DWORD
PD21_GetEffectiveFactionTechMask (void)
{
	DWORD mask = ((DWORD)GET_GAME_STATE (PD21_FACTION_TECH)) & PD21_FTECH_ALL_MASK;

	/* Retroactively honor signature narrative unlocks so story milestones grant their schematic */
	if (PD5_HAS (PD5_JAMMER_DECODED))
		mask |= PD21_FTECH_LULLABY_GUN;
	if ((GET_GAME_STATE (PD14_FLAGS) & PD20_TWO_BELLS_CHORD) != 0u)
		mask |= (PD21_FTECH_PHASE_CLOAK | PD21_FTECH_ECHO_BEAM);
	if (PD8_HAS (PD11_PRECURSOR_MET))
		mask |= PD21_FTECH_AMBER_CORE;

	return mask & PD21_FTECH_ALL_MASK;
}

BOOLEAN
PD21_IsFactionTechUnlocked (BYTE modId)
{
	DWORD bit = PD21_GetFactionTechBitForModule (modId);
	if (bit == 0u)
		return FALSE;
	return ((PD21_GetEffectiveFactionTechMask () & bit) != 0u) ? TRUE : FALSE;
}

BOOLEAN
PD21_UnlockFactionTech (BYTE modId)
{
	DWORD bit = PD21_GetFactionTechBitForModule (modId);
	DWORD cur;
	BOOLEAN wasUnlocked;

	if (bit == 0u)
		return FALSE;
	wasUnlocked = PD21_IsFactionTechUnlocked (modId);
	cur = (DWORD)GET_GAME_STATE (PD21_FACTION_TECH);
	SET_GAME_STATE (PD21_FACTION_TECH, cur | bit);
	if (!wasUnlocked)
	{
		log_add (log_Info, "Pale Drift v0.33: Unlocked Faction-Exclusive Schematic '%s'!",
				PD8_GetModuleName (modId));
		return TRUE;
	}
	return FALSE;
}

void
PD21_UnlockAllFactionTech (void)
{
	DWORD cur = (DWORD)GET_GAME_STATE (PD21_FACTION_TECH);
	SET_GAME_STATE (PD21_FACTION_TECH, cur | PD21_FTECH_ALL_MASK);
}

int
PD21_GetUnlockedFactionTechCount (void)
{
	DWORD m = PD21_GetEffectiveFactionTechMask ();
	int n = 0;
	while (m)
	{
		n += (int)(m & 1u);
		m >>= 1;
	}
	return n;
}

const char *
PD21_GetModuleSourceHint (BYTE modId)
{
	switch (modId)
	{
		case PD8_STEALTH_BAFFLE:    return "Chief Vance (Echo Vault)";
		case PD8_UTIL_ORE_COMPRESS: return "Capt. Rask or Factor Krag";
		case PD8_UTIL_BIO_CRYO:     return "Mycelid Chorus or Elder Mara";
		case PD8_WEAP_STATIC_WEB:   return "Null-Nine or Exile Master Vex";
		case PD8_STEALTH_LULLABY:   return "Null-Nine or Exile Master Vex";
		case PD8_SPEC_PHASE_CLOAK:  return "Exile Master Vex (Bellwrights)";
		case PD8_WEAP_ECHO_BEAM:    return "Cantor Sola (Chimekeepers)";
		case PD8_STEALTH_NULL_SKIN: return "The Orz (*Folding* Barter)";
		case PD8_WEAP_CHMMR_LANCE:  return "Lattice Architects";
		case PD8_UTIL_AMBER_CORE:   return "Archon Vael-Orr or Architects";
		case PD8_WEAP_ABYSSAL_MAW:  return "Magistrate Vero or Factor Krag";
		default:                    return "Trader Krell (Melnorme)";
	}
}

BOOLEAN
PD21_TryHarvestDiamondWorld (int diamondSlot)
{
	DWORD cur, bit;
	if (diamondSlot < 0 || diamondSlot >= 8)
		return FALSE;
	cur = (DWORD)GET_GAME_STATE (PD21_FACTION_TECH);
	bit = 1u << (PD21_DIAMOND_DROP_SHIFT + (unsigned)diamondSlot);
	if (cur & bit)
		return FALSE;
	SET_GAME_STATE (PD21_FACTION_TECH, cur | bit);
	PD21_AddCommodity (PD21_COM_LATTICE_FILAMENT, 1);
	return TRUE;
}

BOOLEAN
PD21_TryHarvestBlackWorld (int blackSlot)
{
	DWORD cur, bit;
	if (blackSlot < 0 || blackSlot >= 8)
		return FALSE;
	cur = (DWORD)GET_GAME_STATE (PD21_FACTION_TECH);
	bit = 1u << (PD21_BLACK_DROP_SHIFT + (unsigned)blackSlot);
	if (cur & bit)
		return FALSE;
	SET_GAME_STATE (PD21_FACTION_TECH, cur | bit);
	PD21_AddCommodity (PD21_COM_VOID_GLASS, 1);
	return TRUE;
}

BOOLEAN
PD21_TryHarvestDimmedStarGlass (void)
{
	DWORD raw = (DWORD)GET_GAME_STATE (PD21_TRADE_INV);
	unsigned cnt = (unsigned)((raw & PD21_INV_DIM_GLASS_MASK) >> PD21_INV_DIM_GLASS_SHIFT);
	if (cnt >= 6u)
		return FALSE;
	++cnt;
	raw = (raw & ~PD21_INV_DIM_GLASS_MASK) | ((DWORD)(cnt & 7u) << PD21_INV_DIM_GLASS_SHIFT);
	SET_GAME_STATE (PD21_TRADE_INV, raw);
	PD21_AddCommodity (PD21_COM_VOID_GLASS, 1);
	return TRUE;
}

BOOLEAN
PD21_TryHarvestUnderSpaceArchive (int archiveIdx)
{
	DWORD raw = (DWORD)GET_GAME_STATE (PD21_TRADE_INV);
	DWORD bit = (archiveIdx == 0) ? PD21_INV_ARCHIVE_WEST_BIT : PD21_INV_ARCHIVE_EAST_BIT;
	if (archiveIdx < 0 || archiveIdx > 1)
		return FALSE;
	if (raw & bit)
		return FALSE;
	SET_GAME_STATE (PD21_TRADE_INV, raw | bit);
	PD21_AddCommodity (PD21_COM_LATTICE_FILAMENT, 1);
	return TRUE;
}

/* ==================== VOICED 14-HUB BARTER & EXCLUSIVE PRECURSOR TECH SUBMENUS ==================== */

typedef struct
{
	PD21_HubId hub;
	unsigned int knowGrant;
	const char *entryPrompt;
	const char *openClip;
	const char *openText;
	const char *shortClip;
	const char *shortText;
} PD21_HubDef;

typedef struct
{
	PD21_HubId hub;
	int slotIdx;          /* 0..4 within hub */
	int costElemA;        /* -1 if none */
	int costAmtA;
	int costElemB;        /* -1 if none */
	int costAmtB;
	int costComA;         /* -1 if none, else PD21_CommodityId */
	int costComAmtA;
	int costComB;         /* -1 if none, else PD21_CommodityId */
	int costComAmtB;
	int rewardCom;        /* -1 if none, else PD21_CommodityId */
	int rewardComAmt;
	int rewardElem;       /* -1 if none, else element category */
	int rewardElemAmt;
	int rewardFuel;       /* whole fuel units */
	int rewardRU;         /* Lantern RU */
	int rewardCredits;    /* Melnorme Guild Credits */
	int repairBays;       /* cracked bays repaired immediately */
	BYTE unlockModA;      /* 0 if none, else PD8_* module schematic */
	BYTE unlockModB;      /* 0 if none, else secondary PD8_* schematic */
	BOOLEAN hideWhenUnlocked; /* TRUE -> hide deal once unlockModA (& B) unlocked */
	unsigned int reqKnow; /* non-zero -> require PD15_HasKnowledge(reqKnow) */
	const char *optionLabel;
	const char *sisBanner;
	const char *doneClip;
	const char *doneText;
} PD21_DealDef;

static const PD21_HubDef g_pd21_hubs[PD21_HUB_COUNT] =
{
	{
		PD21_HUB_LALEEL, PD15_KNOW_ARILOU,
		"Present Lattice Filament / Void-Glass or ask who barters *Precursor* tech...",
		"addons/pale-door-voices/base/comm/pd21/laleel_open.ogg",
		"*Lattice Filament* remembers the *shape* of unbroken ribs, Captain, and *Void-Glass* binds clean when woven with rare earths. Show me what you gleaned beyond our *lamp*.",
		"addons/pale-door-voices/base/comm/pd21/laleel_short.ogg",
		"Your hold lacks the *resonant* shards that mend requires, Captain. Glean *Prism-Diamond* or *Obsidian* worlds, or barter along the *Drift*."
	},
	{
		PD21_HUB_KRAG, PD15_KNOW_DRUUGE,
		"Barter elements & Void-Glass for Fuel, Patch Kits, and Korrak Tech...",
		"addons/pale-door-voices/base/comm/pd21/krag_open.ogg",
		"Step up to the Korrak slag-scales, Captain! Raw metals, hot isotopes, and black rift-glass fetch real furnace value here -- no guild middlemen skimming the pour!",
		"addons/pale-door-voices/base/comm/pd21/krag_short.ogg",
		"Bah! My smelter hoppers don't run on IOUs, Captain! Mine the tonnage or pry some Void-Glass off an obsidian crust and come back heavy!"
	},
	{
		PD21_HUB_RASK, PD15_KNOW_KESH,
		"Barter Corrosives & Base Metals for Void-Glass, Exotics, and Kesh Tech...",
		"addons/pale-door-voices/base/comm/pd21/rask_open.ogg",
		"Pop your cargo hatches, Captain! Kesh Torch-Cutters burn through acid flux and base hull-plate by the barge-load, and we pay in genuine rift Void-Glass and heavy cargo schematics!",
		"addons/pale-door-voices/base/comm/pd21/rask_short.ogg",
		"Hold your plasma torch, friend -- your bins are shy of the tonnage we need! Scrape a corrosive moon or two and swing back by Epsilon Shifting!"
	},
	{
		PD21_HUB_MYCELID, PD15_KNOW_SUPOX,
		"Barter Noble Gases & Common ore for Spore-Amber and Mycelid Tech...",
		"addons/pale-door-voices/base/comm/pd21/mycelid_open.ogg",
		"Bring noble breath and common clay to feed our canopy today; we trade warm amber from our bole and hush-pod berths to keep you whole.",
		"addons/pale-door-voices/base/comm/pd21/mycelid_short.ogg",
		"Your cargo hold is light and bare of gases sweet and minerals fair; go glean the stars and come again when fuller bins reward your pain."
	},
	{
		PD21_HUB_MARA, PD15_KNOW_HOLLOWED,
		"Barter Spore-Amber & Noble Gases for Patch Kits and Hollowed Cryo-Tech...",
		"addons/pale-door-voices/base/comm/pd21/mara_open.ogg",
		"Welcome to our warm hearth, Captain. Living Spore-Amber seals our frost-cracked shelter domes better than any steel, and our engineers gladly share our quiet life-support craft in return.",
		"addons/pale-door-voices/base/comm/pd21/mara_short.ogg",
		"We wish we could trade on goodwill alone, Captain, yet our dome heaters need those exact supplies first. Check with the Mycelid canopy or nearby gas moons and return safe."
	},
	{
		PD21_HUB_SOLA, PD15_KNOW_UTWIG,
		"Barter Precious & Rare Earths for Bell-Bronze and Chimekeeper Beam Tech...",
		"addons/pale-door-voices/base/comm/pd21/sola_open.ogg",
		"Our Chimeheart bell-foundries alloy precious silver-gold with rare-earth lanthanides to cast counter-phase Bell-Bronze, Captain -- the same harmonic metal that focuses our Concord beam lances.",
		"addons/pale-door-voices/base/comm/pd21/sola_short.ogg",
		"An off-measure alloy cracks on the very first strike, Captain. Bring the full weight of precious metals and rare earths so our founders may pour true."
	},
	{
		PD21_HUB_VEX, PD15_KNOW_EXILES,
		"Barter Precious, Corrosives & Bell-Bronze for Bellwright Cloak Tech...",
		"addons/pale-door-voices/base/comm/pd21/vex_open.ogg",
		"Speak softly beside the muffled kilns, Captain. With precious ore and acid etchants we quench dead-tone Bell-Bronze -- and fold phase-cloaks that slip past Below unheard.",
		"addons/pale-door-voices/base/comm/pd21/vex_short.ogg",
		"Not enough metal on the anvil, Captain. Bring the exact alloy or Bell-Bronze ingot, and my apprentices will quench the schematic in silence."
	},
	{
		PD21_HUB_NULLNINE, PD15_KNOW_UMGAH,
		"Barter Radioactives & Corrosives for Static Lullaby Stealth Tech...",
		"addons/pale-door-voices/base/comm/pd21/nullnine_open.ogg",
		"Shhh... hear the warm hiss between channels, loud-ship? Feed our white-noise emitters hot isotopes and corrosive salts, and we will share the coils that hush a screaming keel.",
		"addons/pale-door-voices/base/comm/pd21/nullnine_short.ogg",
		"Static thin... batteries cold... bring more radioactive rods and biting corrosives before the quiet below hears you breathing!"
	},
	{
		PD21_HUB_VANCE, PD15_KNOW_SYREEN,
		"Barter Base Metals, Rare Earths & Void-Glass for Vance's Faraday Tech...",
		"addons/pale-door-voices/base/comm/pd21/vance_open.ogg",
		"Glad you asked, Captain. Our Alliance lab benches here at Echo Vault can laminate Void-Glass into field hull patches -- or wire you my custom Faraday Lead-Mesh Baffle schematic.",
		"addons/pale-door-voices/base/comm/pd21/vance_short.ogg",
		"Short on lab stock, Captain. Bring fifteen Base Metals and ten Rare Earths -- or Void-Glass with Rare Earths for a field patch -- and my team will fabricate it on the spot."
	},
	{
		PD21_HUB_ORZ, PD15_KNOW_ORZ,
		"Barter Spore-Amber & Exotics with the Orz for *Fold-Skin* Tech...",
		"addons/pale-door-voices/base/comm/pd21/orz_open.ogg",
		"Oh *campers*! Do you carry *sweet sticky jelly* from the singing mushrooms? Orz love *squeezing* Spore-Amber into *smooth skin* so *heavy* ships *fold* sideways without *noise*!",
		"addons/pale-door-voices/base/comm/pd21/orz_short.ogg",
		"So *sad*! Your pockets are *dry* without enough *sweet jelly* or sparkly *exotics*! Visit the *rhyming* garden first, then *dance* back here!"
	},
	{
		PD21_HUB_ARCHITECTS, PD15_KNOW_CHMMR,
		"Barter Exotics, Radioactives & Lattice Filament for Architect Precursor Tech...",
		"addons/pale-door-voices/base/comm/pd21/arch_open.ogg",
		"Our crystalline synthesis matrices resonate with your Precursor keel, Captain. Present Exotic lattices and Radioactive seed-cores to draw pure Lattice Filament -- or unlock our Architect beam and zero-point schematics.",
		"addons/pale-door-voices/base/comm/pd21/arch_short.ogg",
		"Insufficient harmonic mass in your cargo manifold, Captain. Gather Lattice Filament from Prism-Diamond worlds or bring the required Exotic and Radioactive elements."
	},
	{
		PD21_HUB_VERO, PD15_KNOW_UNDERTOW,
		"Petition Undertow Impound Locker: Barter Bell-Bronze & Void-Glass for Contraband Tech...",
		"addons/pale-door-voices/base/comm/pd21/vero_open.ogg",
		"Ah, petitioning the Undertow Bench's seized-property bailiwick, Captain? Under Maritime Forfeiture Statute Twelve, unredeemed Precursor contraband may be released upon tender of certified Drift alloys.",
		"addons/pale-door-voices/base/comm/pd21/vero_short.ogg",
		"Objection sustained against an empty purse, Captain! The Clerk requires certified Bell-Bronze and Void-Glass before unsealing an impound locker."
	},
	{
		PD21_HUB_VAELORR, PD15_KNOW_PRECURSOR,
		"Entrust Lattice Filament to Archon Vael-Orr's Precursor Loom...",
		"addons/pale-door-voices/base/comm/pd21/vaelorr_open.ogg",
		"My sanctuary's golden astrolabe already sang our Amber Zero-Point Core schematic into your Precursor computer, Captain. If you carry spare Lattice Filament, I can weave field repair plates and fuel for your climb toward the Heart.",
		"addons/pale-door-voices/base/comm/pd21/vaelorr_short.ogg",
		"You hold no spare Lattice Filament right now, Captain -- keep your strength for the Tethers and the True Heart ahead."
	},
	{
		PD21_HUB_KRELL, PD15_KNOW_MELNORME,
		"Sell Drift Commodities & Ask Krell Who Barters Alien Schematics...",
		"addons/pale-door-voices/base/comm/pd21/krell_open.ogg",
		"Ah, exotic Drift commodities! While certain stubborn frontier factions hoard their bespoke hull schematics for private barter, the Melnorme Directorate pays generous Guild Credits for every unit of Void-Glass, Spore-Amber, Bell-Bronze, or Lattice Filament you care to part with!",
		"addons/pale-door-voices/base/comm/pd21/krell_short.ogg",
		"Alas, Captain, your Devices manifest holds none of that commodity at present. Harvest a Rare World or barter along the frontier, and my credit ledger is always open."
	}
};

static const PD21_DealDef g_pd21_deals[] =
{
	/* ---- Caretaker Laleel (The Lantern) ---- */
	{
		PD21_HUB_LALEEL, 0,
		-1, 0, -1, 0,
		PD21_COM_LATTICE_FILAMENT, 1, -1, 0,
		-1, 0, -1, 0, 0, 0, 0, 2,
		0, 0, FALSE, 0u,
		"Present 1 Lattice Filament to mend 2 cracked Precursor hull bays (0 RU).",
		"LALEEL MENDED 2 CRACKED BAYS!",
		"addons/pale-door-voices/base/comm/pd21/laleel_mend2.ogg",
		"Watch how the *phase-crystal* drinks the fracture line... *Two* shattered Precursor bays are whole again, Captain, without a single scrap of *ore* spent."
	},
	{
		PD21_HUB_LALEEL, 1,
		RARE_EARTH, 10, -1, 0,
		PD21_COM_VOID_GLASS, 1, -1, 0,
		PD21_COM_HULL_PATCH, 1, -1, 0, 15, 0, 0, 0,
		0, 0, FALSE, 0u,
		"Weave 1 Void-Glass + 10 Rare Earths into +1 Hull-Patch Kit & +15 Fuel.",
		"+1 HULL-PATCH KIT +15 FUEL!",
		"addons/pale-door-voices/base/comm/pd21/laleel_patch.ogg",
		"*Vitrified* rift-slag braided through rare-earth mesh -- stow this *Hull-Patch Kit* in your Devices bay, and you can mend a cracked rib anywhere in the *dark*."
	},
	{
		PD21_HUB_LALEEL, 2,
		-1, 0, -1, 0,
		PD21_COM_LATTICE_FILAMENT, 1, PD21_COM_BELL_BRONZE, 1,
		PD21_COM_LANTERN_RELAY, 1, -1, 0, 0, 0, 0, 0,
		0, 0, FALSE, 0u,
		"Forge 1 Lattice Filament + 1 Bell-Bronze into +1 Harmonic Lantern Relay.",
		"FORGED +1 HARMONIC LANTERN RELAY!",
		"addons/pale-door-voices/base/comm/pd21/laleel_relay.ogg",
		"Set this *Harmonic Lantern Relay* inside a hushed system's *Devices* bay, Captain -- its *bell-bronze* chime and *lattice* prism will kindle one dimmed sun back to life."
	},

	/* ---- Factor Krag (Korrak Furnace) ---- */
	{
		PD21_HUB_KRAG, 0,
		BASE_METAL, 20, RADIOACTIVE, 10,
		-1, 0, -1, 0,
		-1, 0, -1, 0, 35, 250, 0, 0,
		0, 0, FALSE, 0u,
		"Smelt 20 Base Metals + 10 Radioactives for +35 Fuel & +250 RU.",
		"SMELTED: +35 FUEL & +250 RU!",
		"addons/pale-door-voices/base/comm/pd21/krag_smelt.ogg",
		"Ha! Heavy base-iron and hot rods straight into Kiln Four! Thirty-five units of high-grade Korrak drive fuel and two-hundred-fifty RU stamped clean!"
	},
	{
		PD21_HUB_KRAG, 1,
		-1, 0, -1, 0,
		PD21_COM_VOID_GLASS, 1, -1, 0,
		PD21_COM_HULL_PATCH, 1, -1, 0, 20, 0, 0, 0,
		0, 0, FALSE, 0u,
		"Trade 1 Void-Glass for +1 Field Hull-Patch Kit & +20 Fuel.",
		"+1 HULL-PATCH KIT & +20 FUEL!",
		"addons/pale-door-voices/base/comm/pd21/krag_patch.ogg",
		"Prime rift-vitrified Void-Glass! My armourers press this into a portable Precursor Hull-Patch Kit -- invoke it from your Devices manifest to weld a cracked bay in deep space!"
	},
	{
		PD21_HUB_KRAG, 2,
		BASE_METAL, 25, RADIOACTIVE, 15,
		-1, 0, -1, 0,
		PD21_COM_HULL_PATCH, 1, -1, 0, 0, 0, 0, 0,
		PD8_UTIL_ORE_COMPRESS, 0, TRUE, 0u,
		"Unlock Bulk Compress Hold Schematic (-25 Base Metals -15 Radioactives, +Tech & +1 Patch Kit).",
		"UNLOCKED: BULK COMPRESS HOLD!",
		"addons/pale-door-voices/base/comm/pd21/krag_compress.ogg",
		"Done! Korrak's Bulk Compress Hold schematic is wired to your Precursor drydock -- a thousand kilotons of silent ore storage with a built-in fuel refinery, plus a Hull-Patch Kit on the house!"
	},
	{
		PD21_HUB_KRAG, 3,
		-1, 0, -1, 0,
		PD21_COM_BELL_BRONZE, 1, PD21_COM_VOID_GLASS, 1,
		-1, 0, -1, 0, 0, 0, 0, 0,
		PD8_WEAP_ABYSSAL_MAW, 0, TRUE, PD15_KNOW_UNDERTOW,
		"Fence Undertow Contraband: Abyssal Rift Cannon Schematic (-1 Bell-Bronze -1 Void-Glass).",
		"UNLOCKED: ABYSSAL RIFT CANNON!",
		"addons/pale-door-voices/base/comm/pd21/krag_abyssal.ogg",
		"Heh -- straight out of Magistrate Vero's seized Undertow vault! With Bell-Bronze to brace the breech and Void-Glass to focus the tear, the Abyssal Rift Cannon schematic is yours!"
	},

	/* ---- Captain Rask (Kesh Salvage Clans) ---- */
	{
		PD21_HUB_RASK, 0,
		CORROSIVE, 25, COMMON, 15,
		-1, 0, -1, 0,
		PD21_COM_VOID_GLASS, 1, -1, 0, 15, 0, 0, 0,
		0, 0, FALSE, 0u,
		"Barter 25 Corrosives + 15 Common for +1 Void-Glass & +15 Fuel.",
		"+1 VOID-GLASS & +15 FUEL!",
		"addons/pale-door-voices/base/comm/pd21/rask_glass.ogg",
		"Sharp acid flux to clean our cutting nozzles! Catch this slab of genuine Rift Void-Glass we pried off a dead hull, plus fifteen fuel from our tender!"
	},
	{
		PD21_HUB_RASK, 1,
		BASE_METAL, 30, -1, 0,
		-1, 0, -1, 0,
		-1, 0, EXOTIC, 8, 20, 0, 0, 0,
		0, 0, FALSE, 0u,
		"Barter 30 Base Metals for +8 Exotics & +20 Fuel.",
		"+8 EXOTICS & +20 FUEL!",
		"addons/pale-door-voices/base/comm/pd21/rask_exotics.ogg",
		"Solid structural iron for patching Kesh barges! Take eight kilotons of pure Exotic core-crystal and twenty fuel straight into your tanks!"
	},
	{
		PD21_HUB_RASK, 2,
		CORROSIVE, 25, BASE_METAL, 20,
		-1, 0, -1, 0,
		PD21_COM_HULL_PATCH, 1, -1, 0, 0, 0, 0, 0,
		PD8_UTIL_ORE_COMPRESS, 0, TRUE, 0u,
		"Unlock Bulk Compress Hold Schematic (-25 Corrosives -20 Base Metals, +Tech & +1 Patch Kit).",
		"UNLOCKED: BULK COMPRESS HOLD!",
		"addons/pale-door-voices/base/comm/pd21/rask_compress.ogg",
		"Every master scavenger swears by this rig! Transmitting our Kesh Bulk Compress Hold schematic -- one thousand kilotons of zero-echo ore capacity and an inline fuel refinery, plus a Hull-Patch Kit!"
	},

	/* ---- Mycelid Chorus (Cunning — 100% Rhyming Couplets!) ---- */
	{
		PD21_HUB_MYCELID, 0,
		NOBLE, 15, COMMON, 20,
		-1, 0, -1, 0,
		PD21_COM_SPORE_AMBER, 1, -1, 0, 20, 0, 0, 0,
		0, 0, FALSE, 0u,
		"Offer 15 Noble Gases + 20 Common for +1 Spore-Amber & +20 Fuel.",
		"+1 SPORE-AMBER & +20 FUEL!",
		"addons/pale-door-voices/base/comm/pd21/mycelid_amber.ogg",
		"Sweet noble mist and earthen stone now turn to golden resin grown; take Spore-Amber and fuel beside, to warm your keel across the tide!"
	},
	{
		PD21_HUB_MYCELID, 1,
		CORROSIVE, 15, COMMON, 15,
		-1, 0, -1, 0,
		-1, 0, EXOTIC, 6, 25, 0, 0, 0,
		0, 0, FALSE, 0u,
		"Offer 15 Corrosives + 15 Common for +6 Exotics & +25 Fuel.",
		"+6 EXOTICS & +25 FUEL!",
		"addons/pale-door-voices/base/comm/pd21/mycelid_exotics.ogg",
		"Sharp acid salts and common ore feed hungry roots beneath our floor; six Exotic blooms we press to thee, with twenty-five bright fuel set free!"
	},
	{
		PD21_HUB_MYCELID, 2,
		NOBLE, 20, COMMON, 20,
		-1, 0, -1, 0,
		PD21_COM_SPORE_AMBER, 1, -1, 0, 0, 0, 0, 0,
		PD8_UTIL_BIO_CRYO, 0, TRUE, 0u,
		"Unlock Xenobiology Cryo-Pod Schematic (-20 Noble Gases -20 Common, +Tech & +1 Amber).",
		"UNLOCKED: XENOBIOLOGY CRYO-POD!",
		"addons/pale-door-voices/base/comm/pd21/mycelid_cryo.ogg",
		"Our silent spore-pod blueprint wakes where zero echo breathes or shakes; build seventy-five calm berths at home, and carry amber as you roam!"
	},

	/* ---- Hearth-Elder Mara (The Hollowed) ---- */
	{
		PD21_HUB_MARA, 0,
		-1, 0, -1, 0,
		PD21_COM_SPORE_AMBER, 1, -1, 0,
		PD21_COM_HULL_PATCH, 1, -1, 0, 25, 0, 0, 0,
		0, 0, FALSE, 0u,
		"Trade 1 Spore-Amber for +1 Field Hull-Patch Kit & +25 Fuel.",
		"+1 HULL-PATCH KIT & +25 FUEL!",
		"addons/pale-door-voices/base/comm/pd21/mara_patch.ogg",
		"Bless you -- one jar of warm Mycelid Spore-Amber seals three nursery domes against the frost! Take one of our Precursor Hull-Patch Kits and twenty-five fuel from our reserve."
	},
	{
		PD21_HUB_MARA, 1,
		NOBLE, 15, RADIOACTIVE, 10,
		-1, 0, -1, 0,
		-1, 0, -1, 0, 30, 200, 0, 0,
		0, 0, FALSE, 0u,
		"Supply 15 Noble Gases + 10 Radioactives for +30 Fuel & +200 RU.",
		"+30 FUEL & +200 RU!",
		"addons/pale-door-voices/base/comm/pd21/mara_fuel.ogg",
		"Clean noble gas for our breathing scrubbers and warm isotopes for the hearth-cores! Please take thirty fuel units and two hundred salvage scrip with our gratitude."
	},
	{
		PD21_HUB_MARA, 2,
		NOBLE, 10, -1, 0,
		PD21_COM_SPORE_AMBER, 1, -1, 0,
		PD21_COM_HULL_PATCH, 1, -1, 0, 0, 0, 0, 0,
		PD8_UTIL_BIO_CRYO, 0, TRUE, 0u,
		"Unlock Xenobiology Cryo-Pod Schematic (-1 Spore-Amber -10 Noble Gases, +Tech & +1 Patch Kit).",
		"UNLOCKED: XENOBIOLOGY CRYO-POD!",
		"addons/pale-door-voices/base/comm/pd21/mara_cryo.ogg",
		"This is how forty-two Hollowed families survived beneath dead suns without waking the Stillness. Transmitting our zero-echo Xenobiology Cryo-Pod schematic and a Hull-Patch Kit!"
	},

	/* ---- Cantor Sola (Chimekeepers) ---- */
	{
		PD21_HUB_SOLA, 0,
		PRECIOUS, 12, RARE_EARTH, 12,
		-1, 0, -1, 0,
		PD21_COM_BELL_BRONZE, 1, -1, 0, 20, 0, 0, 0,
		0, 0, FALSE, 0u,
		"Cast 12 Precious + 12 Rare Earths into +1 Bell-Bronze & +20 Fuel.",
		"+1 BELL-BRONZE & +20 FUEL!",
		"addons/pale-door-voices/base/comm/pd21/sola_bronze.ogg",
		"Hear that pure fifth harmonic ring as the ingot cools! One bar of counter-phase Bell-Bronze and twenty units of refined fuel are stowed aboard your flagship."
	},
	{
		PD21_HUB_SOLA, 1,
		PRECIOUS, 20, RARE_EARTH, 15,
		-1, 0, -1, 0,
		-1, 0, -1, 0, 20, 0, 0, 0,
		PD8_WEAP_ECHO_BEAM, 0, TRUE, 0u,
		"Unlock Rift Harmonic Beam Schematic (-20 Precious -15 Rare Earths, +Tech & +20 Fuel).",
		"UNLOCKED: RIFT HARMONIC BEAM!",
		"addons/pale-door-voices/base/comm/pd21/sola_beam.ogg",
		"No Melnorme broker has ever held this Chimekeeper score. We transmit the Rift Harmonic Beam schematic to your Lantern drydock -- an instant hitscan harmonic laser tuned to shatter Abyssal hulls!"
	},
	{
		PD21_HUB_SOLA, 2,
		-1, 0, -1, 0,
		PD21_COM_BELL_BRONZE, 1, PD21_COM_LATTICE_FILAMENT, 1,
		PD21_COM_LANTERN_RELAY, 1, -1, 0, 0, 0, 0, 0,
		0, 0, FALSE, 0u,
		"Tune 1 Bell-Bronze + 1 Lattice Filament into +1 Harmonic Lantern Relay.",
		"FORGED +1 HARMONIC LANTERN RELAY!",
		"addons/pale-door-voices/base/comm/pd21/sola_relay.ogg",
		"One Harmonic Lantern Relay cast and tuned to the old Chimeheart fifth! Carry it into a darkened star, sound it from your Devices bay, and push the Stillness back!"
	},

	/* ---- Exile Master Vex (Silent Bellwrights) ---- */
	{
		PD21_HUB_VEX, 0,
		PRECIOUS, 12, CORROSIVE, 10,
		-1, 0, -1, 0,
		PD21_COM_BELL_BRONZE, 1, -1, 0, 20, 0, 0, 0,
		0, 0, FALSE, 0u,
		"Quench 12 Precious + 10 Corrosives into +1 Bell-Bronze & +20 Fuel.",
		"+1 BELL-BRONZE & +20 FUEL!",
		"addons/pale-door-voices/base/comm/pd21/vex_bronze.ogg",
		"Acid-quenched at the nodal zero so not a tremor leaks into Below. One Bell-Bronze ingot and twenty silent fuel transferred to your keel."
	},
	{
		PD21_HUB_VEX, 1,
		-1, 0, -1, 0,
		PD21_COM_BELL_BRONZE, 1, -1, 0,
		PD21_COM_HULL_PATCH, 1, -1, 0, 0, 0, 0, 0,
		PD8_SPEC_PHASE_CLOAK, 0, TRUE, 0u,
		"Unlock Lullaby Cloak Field Schematic (-1 Bell-Bronze, +Tech & +1 Hull-Patch Kit).",
		"UNLOCKED: LULLABY CLOAK FIELD!",
		"addons/pale-door-voices/base/comm/pd21/vex_cloak.ogg",
		"Our Silent Bellwrights' finest secret: the Lullaby Cloak Field schematic, cutting hull Echo by two while phasing your ship through incoming fire, plus a field Hull-Patch Kit."
	},
	{
		PD21_HUB_VEX, 2,
		-1, 0, -1, 0,
		PD21_COM_BELL_BRONZE, 1, PD21_COM_VOID_GLASS, 1,
		-1, 0, -1, 0, 0, 0, 0, 0,
		PD8_WEAP_STATIC_WEB, PD8_STEALTH_LULLABY, TRUE, 0u,
		"Reconstruct Static Lullaby Gun & Lullaby Coil Schematics (-1 Bell-Bronze -1 Void-Glass).",
		"UNLOCKED: LULLABY GUN & COIL!",
		"addons/pale-door-voices/base/comm/pd21/vex_lullaby_pair.ogg",
		"Null-Nine copied their white-noise coils from my early dampening sketches anyway. With Bell-Bronze and Void-Glass, both the Static Lullaby Gun and deep-hush Lullaby Coil schematics are yours!"
	},

	/* ---- Arch-Scrambler Null-Nine (Static Cult) ---- */
	{
		PD21_HUB_NULLNINE, 0,
		RADIOACTIVE, 12, CORROSIVE, 12,
		-1, 0, -1, 0,
		PD21_COM_VOID_GLASS, 1, -1, 0, 25, 0, 0, 0,
		PD8_WEAP_STATIC_WEB, 0, FALSE, 0u,
		"Feed Emitters 12 Radioactives + 12 Corrosives (+1 Void-Glass, +25 Fuel & Lullaby Gun).",
		"+1 VOID-GLASS +25F & LULLABY GUN!",
		"addons/pale-door-voices/base/comm/pd21/nullnine_gun.ogg",
		"Mmm, warm white-noise static purring again! Take this black Void-Glass shard, twenty-five fuel, and our Static Lullaby Gun schematic -- every shot actually lowers your hull Echo!"
	},
	{
		PD21_HUB_NULLNINE, 1,
		RADIOACTIVE, 15, CORROSIVE, 15,
		-1, 0, -1, 0,
		-1, 0, -1, 0, 20, 0, 0, 0,
		PD8_STEALTH_LULLABY, 0, TRUE, 0u,
		"Unlock Static Lullaby Coil Schematic (-15 Radioactives -15 Corrosives, -3 Echo Tech & +20F).",
		"UNLOCKED: STATIC LULLABY COIL!",
		"addons/pale-door-voices/base/comm/pd21/nullnine_coil.ogg",
		"Blessed hush! Wiring our deepest Static Lullaby Coil schematic straight into your Precursor computer -- minus three Echo across every jump, wrapped in velvet white noise!"
	},

	/* ---- Chief Researcher Vance (Echo Vault) ---- */
	{
		PD21_HUB_VANCE, 0,
		RARE_EARTH, 10, -1, 0,
		PD21_COM_VOID_GLASS, 1, -1, 0,
		PD21_COM_HULL_PATCH, 1, -1, 0, 25, 0, 0, 0,
		0, 0, FALSE, 0u,
		"Laminate 1 Void-Glass + 10 Rare Earths into +1 Hull-Patch Kit & +25 Fuel.",
		"+1 HULL-PATCH KIT & +25 FUEL!",
		"addons/pale-door-voices/base/comm/pd21/vance_patch.ogg",
		"Clean Faraday bond! Stow this Hull-Patch Kit in your Devices bay -- one click mends a rift-cracked module slot anywhere in deep space, plus twenty-five fuel from Vault reserves."
	},
	{
		PD21_HUB_VANCE, 1,
		BASE_METAL, 15, RARE_EARTH, 10,
		-1, 0, -1, 0,
		PD21_COM_HULL_PATCH, 1, -1, 0, 0, 0, 0, 0,
		PD8_STEALTH_BAFFLE, 0, TRUE, 0u,
		"Unlock Vance's Lead-Mesh Baffle Schematic (-15 Base Metals -10 Rare Earths, +Tech & +1 Kit).",
		"UNLOCKED: LEAD-MESH BAFFLE!",
		"addons/pale-door-voices/base/comm/pd21/vance_baffle.ogg",
		"Trader Krell begged to buy exclusive rights to this Faraday weave and I turned him flat down. My Lead-Mesh Baffle schematic is unlocked for your drydock -- minus two hull Echo, plus a spare Hull-Patch Kit!"
	},

	/* ---- The Orz (Smiling Reef) ---- */
	{
		PD21_HUB_ORZ, 0,
		-1, 0, -1, 0,
		PD21_COM_SPORE_AMBER, 1, -1, 0,
		-1, 0, EXOTIC, 8, 35, 0, 0, 0,
		0, 0, FALSE, 0u,
		"Share 1 Spore-Amber with the Orz for +8 Exotics & +35 Fuel.",
		"+8 EXOTICS & +35 FUEL!",
		"addons/pale-door-voices/base/comm/pd21/orz_jelly.ogg",
		"*Yummy*! Such *warm* golden *jelly* from above! Catch eight shiny *exotics* and thirty-five *juicy* fuel bubbles for your *camping* tank!"
	},
	{
		PD21_HUB_ORZ, 1,
		EXOTIC, 10, -1, 0,
		PD21_COM_SPORE_AMBER, 1, -1, 0,
		-1, 0, -1, 0, 30, 0, 0, 0,
		PD8_STEALTH_NULL_SKIN, 0, TRUE, 0u,
		"Unlock Orz Fold-Skin Hull Schematic (-1 Spore-Amber -10 Exotics, -3 Echo Tech & +30 Fuel).",
		"UNLOCKED: ORZ FOLD-SKIN HULL!",
		"addons/pale-door-voices/base/comm/pd21/orz_foldskin.ogg",
		"*Surprise*! Orz teach your big metal coat how to *slip* between *fingers*! Orz Fold-Skin Hull pattern is *jumping* in your ship brain now -- minus three *loudness* and extra *twirling*!"
	},

	/* ---- Lattice Architects (Lattice Well) ---- */
	{
		PD21_HUB_ARCHITECTS, 0,
		EXOTIC, 15, RADIOACTIVE, 10,
		-1, 0, -1, 0,
		PD21_COM_LATTICE_FILAMENT, 1, -1, 0, 20, 0, 0, 0,
		0, 0, FALSE, 0u,
		"Synthesize 15 Exotics + 10 Radioactives into +1 Lattice Filament & +20 Fuel.",
		"+1 LATTICE FILAMENT & +20 FUEL!",
		"addons/pale-door-voices/base/comm/pd21/arch_filament.ogg",
		"Harmonic crystallization complete. One Precursor Lattice Filament and twenty fuel units have been aligned into your vessel's hold."
	},
	{
		PD21_HUB_ARCHITECTS, 1,
		-1, 0, -1, 0,
		PD21_COM_LATTICE_FILAMENT, 1, -1, 0,
		PD21_COM_HULL_PATCH, 1, -1, 0, 0, 0, 0, 0,
		PD8_WEAP_CHMMR_LANCE, 0, TRUE, 0u,
		"Unlock Lattice Prism Ray Schematic (-1 Lattice Filament, +Tech & +1 Hull-Patch Kit).",
		"UNLOCKED: LATTICE PRISM RAY!",
		"addons/pale-door-voices/base/comm/pd21/arch_prismray.ogg",
		"Refraction geometry verified. The Lattice Prism Ray -- our dual-harmonic hitscan beam and twin plasma-bolt projector -- is now unlocked for fabrication at The Lantern, along with one Hull-Patch Kit."
	},
	{
		PD21_HUB_ARCHITECTS, 2,
		-1, 0, -1, 0,
		PD21_COM_LATTICE_FILAMENT, 1, PD21_COM_SPORE_AMBER, 1,
		-1, 0, -1, 0, 25, 0, 0, 0,
		PD8_UTIL_AMBER_CORE, 0, TRUE, 0u,
		"Unlock Amber Zero-Point Core Schematic (-1 Lattice Filament -1 Spore-Amber, +Tech & +25F).",
		"UNLOCKED: AMBER ZERO-POINT CORE!",
		"addons/pale-door-voices/base/comm/pd21/arch_ambercore.ogg",
		"Remarkable -- living Spore-Amber stabilizes the Precursor zero-point lattice without Under-Space shear. The Amber Zero-Point Core reactor and inline refinery schematic is now unlocked!"
	},

	/* ---- Magistrate Vero (Undertow Court) ---- */
	{
		PD21_HUB_VERO, 0,
		-1, 0, -1, 0,
		PD21_COM_VOID_GLASS, 1, -1, 0,
		PD21_COM_HULL_PATCH, 1, -1, 0, 25, 0, 0, 0,
		0, 0, FALSE, 0u,
		"Redeem 1 Void-Glass for +1 Seized Precursor Hull-Patch Kit & +25 Fuel.",
		"+1 HULL-PATCH KIT & +25 FUEL!",
		"addons/pale-door-voices/base/comm/pd21/vero_patch.ogg",
		"Impound tag counter-signed! One military-grade Precursor Hull-Patch Kit and twenty-five fuel released from bailiff custody into your manifest."
	},
	{
		PD21_HUB_VERO, 1,
		-1, 0, -1, 0,
		PD21_COM_BELL_BRONZE, 1, PD21_COM_VOID_GLASS, 1,
		PD21_COM_LATTICE_FILAMENT, 1, -1, 0, 0, 0, 0, 0,
		PD8_WEAP_ABYSSAL_MAW, 0, TRUE, 0u,
		"Unseal Impounded Abyssal Rift Cannon Schematic (-1 Bell-Bronze -1 Void-Glass, +Tech & +1 Filament).",
		"UNLOCKED: ABYSSAL RIFT CANNON!",
		"addons/pale-door-voices/base/comm/pd21/vero_abyssal.ogg",
		"We confiscated that terrifying ordnance from a rogue Loop-One salvage galleon! Let the record show you posted full Bell-Bronze and Void-Glass bond: the eight-way Abyssal Rift Cannon schematic and a bonus Lattice Filament are yours!"
	},

	/* ---- Archon Vael-Orr (Under-Space Amber Sanctuary) ---- */
	{
		PD21_HUB_VAELORR, 0,
		-1, 0, -1, 0,
		PD21_COM_LATTICE_FILAMENT, 1, -1, 0,
		PD21_COM_HULL_PATCH, 2, -1, 0, 40, 0, 0, 0,
		0, 0, FALSE, 0u,
		"Entrust 1 Lattice Filament for +2 Precursor Hull-Patch Kits & +40 Fuel.",
		"+2 HULL-PATCH KITS & +40 FUEL!",
		"addons/pale-door-voices/base/comm/pd21/vaelorr_kits.ogg",
		"Spun on an authentic Precursor loom -- two field Hull-Patch Kits and forty units of amber-stabilized drive fuel to mend your flagship before the Threshold Heart."
	},

	/* ---- Trader Krell (Melnorme Guild — Pure Commodity Consumer) ---- */
	{
		PD21_HUB_KRELL, 0,
		-1, 0, -1, 0,
		PD21_COM_VOID_GLASS, 1, -1, 0,
		-1, 0, -1, 0, 0, 0, 150, 0,
		0, 0, FALSE, 0u,
		"Sell 1 Void-Glass to Trader Krell for +150 Guild Credits.",
		"SOLD VOID-GLASS: +150 CREDITS!",
		"addons/pale-door-voices/base/comm/pd21/krell_glass.ogg",
		"Splendid luster on that rift-vitrified Void-Glass! One hundred and fifty Melnorme Guild Credits added directly to your account."
	},
	{
		PD21_HUB_KRELL, 1,
		-1, 0, -1, 0,
		PD21_COM_SPORE_AMBER, 1, -1, 0,
		-1, 0, -1, 0, 0, 0, 140, 0,
		0, 0, FALSE, 0u,
		"Sell 1 Spore-Amber to Trader Krell for +140 Guild Credits.",
		"SOLD SPORE-AMBER: +140 CREDITS!",
		"addons/pale-door-voices/base/comm/pd21/krell_amber.ogg",
		"Warm, bioluminescent Mycelid Spore-Amber -- our Directorate collectors adore these! One hundred and forty Guild Credits wired immediately."
	},
	{
		PD21_HUB_KRELL, 2,
		-1, 0, -1, 0,
		PD21_COM_BELL_BRONZE, 1, -1, 0,
		-1, 0, -1, 0, 0, 0, 160, 0,
		0, 0, FALSE, 0u,
		"Sell 1 Bell-Bronze to Trader Krell for +160 Guild Credits.",
		"SOLD BELL-BRONZE: +160 CREDITS!",
		"addons/pale-door-voices/base/comm/pd21/krell_bronze.ogg",
		"Listen to that counter-phase resonance! One hundred and sixty Melnorme Guild Credits credited for your Bell-Bronze ingot."
	},
	{
		PD21_HUB_KRELL, 3,
		-1, 0, -1, 0,
		PD21_COM_LATTICE_FILAMENT, 1, -1, 0,
		-1, 0, -1, 0, 0, 0, 240, 0,
		0, 0, FALSE, 0u,
		"Sell 1 Lattice Filament to Trader Krell for +240 Guild Credits.",
		"SOLD FILAMENT: +240 CREDITS!",
		"addons/pale-door-voices/base/comm/pd21/krell_filament.ogg",
		"Genuine Precursor Lattice Filament -- exquisite! Two hundred and forty Melnorme Guild Credits deposited onto your ledger."
	}
};

#define PD21_DEAL_COUNT ((int)(sizeof (g_pd21_deals) / sizeof (g_pd21_deals[0])))

static PD21_HubId g_pd21_active_hub = PD21_HUB_KRAG;
static RESPONSE_FUNC g_pd21_return_func = NULL;

static BOOLEAN
pd21_is_deal_visible (const PD21_DealDef *d)
{
	if (!d)
		return FALSE;
	if (d->reqKnow != 0u && !PD15_HasKnowledge (d->reqKnow))
		return FALSE;
	if (d->repairBays > 0 && PD16_GetDamagedSlotCount () <= 0)
		return FALSE;
	if (d->hideWhenUnlocked && d->unlockModA != 0)
	{
		BOOLEAN aOk = PD21_IsFactionTechUnlocked (d->unlockModA);
		BOOLEAN bOk = (d->unlockModB == 0) ? TRUE : PD21_IsFactionTechUnlocked (d->unlockModB);
		if (aOk && bOk)
			return FALSE;
	}
	return TRUE;
}

static BOOLEAN
pd21_can_afford_deal (const PD21_DealDef *d)
{
	if (!PD21_HasElements2 (d->costElemA, d->costAmtA, d->costElemB, d->costAmtB))
		return FALSE;
	if (d->costComA >= 0 && PD21_GetCommodity ((PD21_CommodityId)d->costComA) < d->costComAmtA)
		return FALSE;
	if (d->costComB >= 0)
	{
		int needB = d->costComAmtB;
		if (d->costComB == d->costComA)
			needB += d->costComAmtA;
		if (PD21_GetCommodity ((PD21_CommodityId)d->costComB) < needB)
			return FALSE;
	}
	return TRUE;
}

static void
pd21_add_melnorme_credits (int deltaCredits)
{
	DWORD cur = (DWORD)MAKE_WORD (
			GET_GAME_STATE (MELNORME_CREDIT0),
			GET_GAME_STATE (MELNORME_CREDIT1));
	if (deltaCredits > 0)
	{
		cur += (DWORD)deltaCredits;
		if (cur > 0xFFFFu)
			cur = 0xFFFFu;
	}
	SET_GAME_STATE (MELNORME_CREDIT0, LOBYTE ((UWORD)cur));
	SET_GAME_STATE (MELNORME_CREDIT1, HIBYTE ((UWORD)cur));
	DrawStatusMessage (NULL);
}

#define PD21_R_BARTER_DIR ((RESPONSE_REF)0x791E)

static BOOLEAN g_pd21_in_barter_screen = FALSE;
static BOOLEAN g_pd21_in_price_ledger = FALSE;

BOOLEAN
PD21_IsInBarterScreen (void)
{
	return g_pd21_in_barter_screen;
}

BOOLEAN
PD21_IsInPriceLedger (void)
{
	return g_pd21_in_price_ledger;
}

static const char *const g_pd21_elem_names[NUM_ELEMENT_CATEGORIES] =
{
	"Common", "Corrosive", "Base Metal", "Noble Gas",
	"Rare Earth", "Precious", "Radioactive", "Exotic"
};

static const char *const g_pd21_elem_short[NUM_ELEMENT_CATEGORIES] =
{
	"CMN", "COR", "BAS", "NBL", "RAR", "PRC", "RAD", "EXO"
};

static const char *const g_pd21_hub_titles[PD21_HUB_COUNT] =
{
	"CARETAKER LALEEL — THE LANTERN",
	"FACTOR KRAG — KORRAK FURNACE",
	"CAPT. RASK — KESH SALVAGE CLANS",
	"MYCELID CHORUS — CUNNING",
	"ELDER MARA — THE HOLLOWED",
	"CANTOR SOLA — CHIMEHEART SPIRE",
	"EXILE MASTER VEX — BELLWRIGHTS",
	"NULL-NINE — STATIC CULT",
	"CHIEF VANCE — ECHO VAULT",
	"THE ORZ — ALPHA EPHEMERIS",
	"LATTICE ARCHITECTS — ALPHA PAVONIS",
	"MAGISTRATE VERO — UNDERTOW COURT",
	"ARCHON VAEL-ORR — AMBER SANCTUARY",
	"TRADER KRELL — MELNORME GUILD"
};

static const char *const g_pd21_hub_short[PD21_HUB_COUNT] =
{
	"Caretaker Laleel (The Lantern)",
	"Factor Krag (Korrak Furnace)",
	"Capt. Rask (Epsilon Shifting)",
	"Mycelid Chorus (Cunning)",
	"Elder Mara (Theta Lanthorn)",
	"Cantor Sola (Eta Longreach)",
	"Master Vex (Eps. Silverwing)",
	"Null-Nine (Beta Shoalstar)",
	"Chief Vance (Echo Vault)",
	"The Orz (Alpha Ephemeris)",
	"Architects (Alpha Pavonis)",
	"Magistrate Vero (Undertow)",
	"Archon Vael-Orr (Under-Space)",
	"Trader Krell (Melnorme Guild)"
};

static const int g_pd21_hub_plot[PD21_HUB_COUNT] =
{
	SOL_DEFINED, DRUUGE_DEFINED, THRADD_DEFINED, SUPOX_DEFINED,
	ZOQFOT_DEFINED, UTWIG_DEFINED, ILWRATH_DEFINED, UMGAH_DEFINED,
	SYREEN_DEFINED, ORZ_DEFINED, CHMMR_DEFINED, YEHAT_DEFINED,
	-1, MELNORME1_DEFINED
};

static BYTE
pd21_commodity_icon_idx (PD21_CommodityId id)
{
	switch (id)
	{
		case PD21_COM_VOID_GLASS:       return GLOWING_ROD_DEVICE;
		case PD21_COM_SPORE_AMBER:      return ROSY_SPHERE_DEVICE;
		case PD21_COM_BELL_BRONZE:      return AQUA_HELIX_DEVICE;
		case PD21_COM_LATTICE_FILAMENT: return CLEAR_SPINDLE_DEVICE;
		case PD21_COM_HULL_PATCH:       return TAALO_PROTECTOR_DEVICE;
		case PD21_COM_LANTERN_RELAY:    return SUN_DEVICE;
		default:                        return GLOWING_ROD_DEVICE;
	}
}

static void
pd21_draw_outline (const RECT *r, Color c)
{
	RECT edge;
	if (!r || r->extent.width <= 0 || r->extent.height <= 0)
		return;
	SetContextForeGroundColor (c);
	/* Top */
	edge.corner.x = r->corner.x;
	edge.corner.y = r->corner.y;
	edge.extent.width = r->extent.width;
	edge.extent.height = RES_SCALE (1);
	DrawFilledRectangle (&edge);
	/* Bottom */
	edge.corner.y = r->corner.y + r->extent.height - RES_SCALE (1);
	DrawFilledRectangle (&edge);
	/* Left */
	edge.corner.y = r->corner.y;
	edge.extent.width = RES_SCALE (1);
	edge.extent.height = r->extent.height;
	DrawFilledRectangle (&edge);
	/* Right */
	edge.corner.x = r->corner.x + r->extent.width - RES_SCALE (1);
	DrawFilledRectangle (&edge);
}

static void
pd21_format_deal_give (const PD21_DealDef *d, char *buf, size_t sz)
{
	char tmp[96] = "";
	size_t len = 0;

	if (!d || !buf || sz == 0)
		return;

	if (d->costComA >= 0 && d->costComAmtA > 0)
	{
		len += (size_t)snprintf (tmp + len, sizeof tmp - len, "%d %s",
				d->costComAmtA, PD21_GetCommodityShortName ((PD21_CommodityId)d->costComA));
	}
	if (d->costComB >= 0 && d->costComAmtB > 0)
	{
		len += (size_t)snprintf (tmp + len, sizeof tmp - len, "%s%d %s",
				len > 0 ? " + " : "",
				d->costComAmtB, PD21_GetCommodityShortName ((PD21_CommodityId)d->costComB));
	}
	if (d->costElemA >= 0 && d->costAmtA > 0)
	{
		len += (size_t)snprintf (tmp + len, sizeof tmp - len, "%s%d %s",
				len > 0 ? " + " : "",
				d->costAmtA, g_pd21_elem_names[d->costElemA]);
	}
	if (d->costElemB >= 0 && d->costAmtB > 0)
	{
		len += (size_t)snprintf (tmp + len, sizeof tmp - len, "%s%d %s",
				len > 0 ? " + " : "",
				d->costAmtB, g_pd21_elem_names[d->costElemB]);
	}
	snprintf (buf, sz, "%s", len > 0 ? tmp : "Free Charter");
}

static void
pd21_format_deal_get (const PD21_DealDef *d, char *buf, size_t sz)
{
	char tmp[112] = "";
	size_t len = 0;

	if (!d || !buf || sz == 0)
		return;

	if (d->unlockModA != 0)
	{
		const char *nm = PD8_GetModuleName (d->unlockModA);
		len += (size_t)snprintf (tmp + len, sizeof tmp - len, "%s",
				nm ? nm : "Alien Tech");
	}
	if (d->unlockModB != 0)
	{
		const char *nm = PD8_GetModuleName (d->unlockModB);
		len += (size_t)snprintf (tmp + len, sizeof tmp - len, "%s%s",
				len > 0 ? " + " : "", nm ? nm : "Tech");
	}
	if (d->repairBays > 0)
	{
		len += (size_t)snprintf (tmp + len, sizeof tmp - len, "%sMend %d Bay%s",
				len > 0 ? " + " : "", d->repairBays, d->repairBays == 1 ? "" : "s");
	}
	if (d->rewardCom >= 0 && d->rewardComAmt > 0)
	{
		len += (size_t)snprintf (tmp + len, sizeof tmp - len, "%s+%d %s",
				len > 0 ? " + " : "",
				d->rewardComAmt, PD21_GetCommodityShortName ((PD21_CommodityId)d->rewardCom));
	}
	if (d->rewardElem >= 0 && d->rewardElemAmt > 0)
	{
		len += (size_t)snprintf (tmp + len, sizeof tmp - len, "%s+%d %s",
				len > 0 ? " + " : "",
				d->rewardElemAmt, g_pd21_elem_names[d->rewardElem]);
	}
	if (d->rewardFuel > 0)
	{
		len += (size_t)snprintf (tmp + len, sizeof tmp - len, "%s+%d Fuel",
				len > 0 ? " + " : "", d->rewardFuel);
	}
	if (d->rewardRU > 0)
	{
		len += (size_t)snprintf (tmp + len, sizeof tmp - len, "%s+%d RU",
				len > 0 ? " + " : "", d->rewardRU);
	}
	if (d->rewardCredits > 0)
	{
		len += (size_t)snprintf (tmp + len, sizeof tmp - len, "%s+%d Cr",
				len > 0 ? " + " : "", d->rewardCredits);
	}
	snprintf (buf, sz, "%s", len > 0 ? tmp : "Trade Offer");
}

static void
pd21_format_deal_title (const PD21_DealDef *d, char *buf, size_t sz)
{
	if (!d || !buf || sz == 0)
		return;
	if (d->unlockModA != 0 && d->unlockModB != 0)
		snprintf (buf, sz, "UNLOCK: LULLABY GUN + COIL");
	else if (d->unlockModA != 0)
		snprintf (buf, sz, "TECH: %.24s", PD8_GetModuleName (d->unlockModA));
	else if (d->repairBays > 0)
		snprintf (buf, sz, "MEND %d CRACKED HULL BAYS", d->repairBays);
	else if (d->rewardCredits > 0 && d->costComA >= 0)
		snprintf (buf, sz, "SELL %s",
				PD21_GetCommodityName ((PD21_CommodityId)d->costComA));
	else if (d->rewardCom >= 0)
		snprintf (buf, sz, "FORGE +%d %s",
				d->rewardComAmt, PD21_GetCommodityName ((PD21_CommodityId)d->rewardCom));
	else if (d->rewardElem >= 0)
		snprintf (buf, sz, "EXCHANGE +%d %s",
				d->rewardElemAmt, g_pd21_elem_names[d->rewardElem]);
	else
		snprintf (buf, sz, "FUEL & SUPPLY BARTER");
}

static BOOLEAN
pd21_execute_deal (const PD21_DealDef *picked)
{
	if (!picked || !pd21_is_deal_visible (picked) || !pd21_can_afford_deal (picked))
		return FALSE;

	PD21_SpendElements2 (picked->costElemA, picked->costAmtA,
			picked->costElemB, picked->costAmtB);
	if (picked->costComA >= 0)
		PD21_AddCommodity ((PD21_CommodityId)picked->costComA, -picked->costComAmtA);
	if (picked->costComB >= 0)
		PD21_AddCommodity ((PD21_CommodityId)picked->costComB, -picked->costComAmtB);

	if (picked->rewardCom >= 0 && picked->rewardComAmt > 0)
		PD21_AddCommodity ((PD21_CommodityId)picked->rewardCom, picked->rewardComAmt);
	if (picked->rewardElem >= 0 && picked->rewardElemAmt > 0)
		PD21_AddElements (picked->rewardElem, picked->rewardElemAmt);
	if (picked->rewardFuel > 0)
		PD21_AddFuelUnits (picked->rewardFuel);
	if (picked->rewardRU > 0)
	{
		if (FlagStatFrame)
			DeltaSISGauges (0, 0, picked->rewardRU);
		else
			GLOBAL_SIS (ResUnits) += (DWORD)picked->rewardRU;
	}
	if (picked->rewardCredits > 0)
		pd21_add_melnorme_credits (picked->rewardCredits);
	if (picked->repairBays > 0)
		PD21_RepairDamagedBays (picked->repairBays);
	if (picked->unlockModA != 0)
		PD21_UnlockFactionTech (picked->unlockModA);
	if (picked->unlockModB != 0)
		PD21_UnlockFactionTech (picked->unlockModB);

	return TRUE;
}

typedef struct PD21BarterUIState
{
	BOOLEAN (*InputFunc) (struct PD21BarterUIState *pBS);
	PD21_HubId hub;
	int selIdx;
	int itemCount;
	/* itemDealIdx[k] == -1 means Broker Charter row; >=0 is index into g_pd21_deals[] */
	int itemDealIdx[8];
	char statusBanner[96];
	BOOLEAN statusOk;
	const char *lastVoiceClip;
	const char *lastVoiceText;
	BOOLEAN didAction;
} PD21BarterUIState;

static void
pd21_barter_rebuild_list (PD21BarterUIState *pBS)
{
	int i;
	pBS->itemCount = 0;

	if (pBS->hub == PD21_HUB_LALEEL || pBS->hub == PD21_HUB_KRELL)
		pBS->itemDealIdx[pBS->itemCount++] = -1; /* Broker Charter row */

	for (i = 0; i < PD21_DEAL_COUNT && pBS->itemCount < 8; ++i)
	{
		if (g_pd21_deals[i].hub == pBS->hub && pd21_is_deal_visible (&g_pd21_deals[i]))
			pBS->itemDealIdx[pBS->itemCount++] = i;
	}

	if (pBS->itemCount <= 0)
		pBS->selIdx = 0;
	else if (pBS->selIdx >= pBS->itemCount)
		pBS->selIdx = pBS->itemCount - 1;
	else if (pBS->selIdx < 0)
		pBS->selIdx = 0;
}

static void
pd21_barter_render (PD21BarterUIState *pBS)
{
	RECT box;
	TEXT t;
	STAMP s;
	char buf[96];
	int i, maxVis = 4, startIdx = 0;
	const PD21_DealDef *selDeal = NULL;
	DWORD melCr = (DWORD)MAKE_WORD (
			GET_GAME_STATE (MELNORME_CREDIT0),
			GET_GAME_STATE (MELNORME_CREDIT1));
	DWORD fuelWhole = GLOBAL_SIS (FuelOnBoard) / FUEL_TANK_SCALE;
	DWORD fuelCap = GetFuelTankCapacity () / FUEL_TANK_SCALE;

	if (pBS->itemCount > 0 && pBS->itemDealIdx[pBS->selIdx] >= 0)
		selDeal = &g_pd21_deals[pBS->itemDealIdx[pBS->selIdx]];

	SetContext (ScreenContext);
	BatchGraphics ();

	/* Full-screen dark slate backdrop */
	box.corner.x = 0; box.corner.y = 0;
	box.extent.width = SCREEN_WIDTH;
	box.extent.height = SCREEN_HEIGHT;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x04, 0x09, 0x15, 0xFF));
	DrawFilledRectangle (&box);
	pd21_draw_outline (&box, BUILD_COLOR_RGBA (0x2A, 0x7A, 0x9C, 0xFF));

	/* Header Bar */
	box.corner.x = RES_SCALE (4); box.corner.y = RES_SCALE (4);
	box.extent.width = SCREEN_WIDTH - RES_SCALE (8);
	box.extent.height = RES_SCALE (24);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x09, 0x16, 0x2B, 0xFF));
	DrawFilledRectangle (&box);
	pd21_draw_outline (&box, BUILD_COLOR_RGBA (0x38, 0x98, 0xB8, 0xFF));

	SetContextFont (TinyFontBold);
	t.align = ALIGN_LEFT;
	t.baseline.x = RES_SCALE (10);
	t.baseline.y = RES_SCALE (13);
	t.CharCount = (COUNT)~0;
	t.pStr = g_pd21_hub_titles[pBS->hub];
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x5E, 0xEA, 0xD4, 0xFF));
	font_DrawText (&t);

	SetContextFont (TinyFont);
	t.align = ALIGN_RIGHT;
	t.baseline.x = SCREEN_WIDTH - RES_SCALE (10);
	snprintf (buf, sizeof buf, "ALIEN TECH: %d/%d",
			PD21_GetUnlockedFactionTechCount (), PD21_FTECH_TOTAL);
	t.pStr = buf;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF));
	font_DrawText (&t);

	/* Sub-header Telemetry Strip */
	t.align = ALIGN_LEFT;
	t.baseline.x = RES_SCALE (10);
	t.baseline.y = RES_SCALE (23);
	if (pBS->hub == PD21_HUB_KRELL)
		snprintf (buf, sizeof buf, "DRIFT EXCHANGE  |  CREDITS: %u Cr  |  RU: %u  |  FUEL: %u/%u",
				(unsigned)melCr, (unsigned)GLOBAL_SIS (ResUnits),
				(unsigned)fuelWhole, (unsigned)fuelCap);
	else
		snprintf (buf, sizeof buf, "DRIFT EXCHANGE  |  RU: %u  |  FUEL: %u/%u  |  CRACKED BAYS: %d",
				(unsigned)GLOBAL_SIS (ResUnits),
				(unsigned)fuelWhole, (unsigned)fuelCap,
				PD16_GetDamagedSlotCount ());
	t.pStr = buf;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
	font_DrawText (&t);

	/* ---- LEFT COLUMN: AVAILABLE BARTER CONTRACTS ---- */
	if (pBS->selIdx >= maxVis)
		startIdx = pBS->selIdx - maxVis + 1;

	for (i = 0; i < maxVis && (startIdx + i) < pBS->itemCount; ++i)
	{
		int idx = startIdx + i;
		int dIdx = pBS->itemDealIdx[idx];
		BOOLEAN isSel = (idx == pBS->selIdx);
		COORD cy = RES_SCALE (32 + i * 36);

		box.corner.x = RES_SCALE (5);
		box.corner.y = cy;
		box.extent.width = RES_SCALE (182);
		box.extent.height = RES_SCALE (34);
		SetContextForeGroundColor (isSel
				? BUILD_COLOR_RGBA (0x12, 0x26, 0x40, 0xFF)
				: BUILD_COLOR_RGBA (0x08, 0x12, 0x24, 0xFF));
		DrawFilledRectangle (&box);
		pd21_draw_outline (&box, isSel
				? BUILD_COLOR_RGBA (0x5E, 0xEA, 0xD4, 0xFF)
				: BUILD_COLOR_RGBA (0x1E, 0x3A, 0x5C, 0xFF));

		if (dIdx < 0)
		{
			/* Broker Charter Row */
			SetContextFont (TinyFontBold);
			t.align = ALIGN_LEFT;
			t.baseline.x = RES_SCALE (10);
			t.baseline.y = cy + RES_SCALE (9);
			t.pStr = (pBS->hub == PD21_HUB_KRELL)
					? (isSel ? "> 7-HUB BARTER CHARTER" : "  7-HUB BARTER CHARTER")
					: (isSel ? "> ASK WHO BARTERS TECH" : "  ASK WHO BARTERS TECH");
			SetContextForeGroundColor (isSel
					? BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF)
					: BUILD_COLOR_RGBA (0x67, 0xE8, 0xF9, 0xFF));
			font_DrawText (&t);

			SetContextFont (TinyFont);
			t.align = ALIGN_RIGHT;
			t.baseline.x = RES_SCALE (183);
			t.pStr = "INFO";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x38, 0xBD, 0xF8, 0xFF));
			font_DrawText (&t);

			t.align = ALIGN_LEFT;
			t.baseline.x = RES_SCALE (10);
			t.baseline.y = cy + RES_SCALE (20);
			t.pStr = (pBS->hub == PD21_HUB_KRELL)
					? "Logs 7 surface trade hubs into your"
					: "Points to Alpha Braidstar Melnorme";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
			font_DrawText (&t);

			t.baseline.y = cy + RES_SCALE (29);
			t.pStr = (pBS->hub == PD21_HUB_KRELL)
					? "Barter Price Ledger (Free, Voiced)"
					: "broker & logs Lantern in Ledger";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xE2, 0xE8, 0xF0, 0xFF));
			font_DrawText (&t);
		}
		else
		{
			const PD21_DealDef *d = &g_pd21_deals[dIdx];
			BOOLEAN ready = pd21_can_afford_deal (d);
			char titleBuf[44], giveBuf[64], getBuf[64];

			pd21_format_deal_title (d, titleBuf, sizeof titleBuf);
			pd21_format_deal_give (d, giveBuf, sizeof giveBuf);
			pd21_format_deal_get (d, getBuf, sizeof getBuf);

			SetContextFont (TinyFontBold);
			t.align = ALIGN_LEFT;
			t.baseline.x = RES_SCALE (10);
			t.baseline.y = cy + RES_SCALE (9);
			snprintf (buf, sizeof buf, "%s%.23s", isSel ? "> " : "  ", titleBuf);
			t.pStr = buf;
			SetContextForeGroundColor (isSel
					? BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF)
					: (ready
							? BUILD_COLOR_RGBA (0x67, 0xE8, 0xF9, 0xFF)
							: BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF)));
			font_DrawText (&t);

			SetContextFont (TinyFont);
			t.align = ALIGN_RIGHT;
			t.baseline.x = RES_SCALE (183);
			t.pStr = ready ? "READY" : "SHORT";
			SetContextForeGroundColor (ready
					? BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF)
					: BUILD_COLOR_RGBA (0xFB, 0x71, 0x85, 0xFF));
			font_DrawText (&t);

			t.align = ALIGN_LEFT;
			t.baseline.x = RES_SCALE (10);
			t.baseline.y = cy + RES_SCALE (20);
			snprintf (buf, sizeof buf, "GIVE: %.33s", giveBuf);
			t.pStr = buf;
			SetContextForeGroundColor (ready
					? BUILD_COLOR_RGBA (0xCB, 0xD5, 0xE1, 0xFF)
					: BUILD_COLOR_RGBA (0xF8, 0x71, 0x71, 0xFF));
			font_DrawText (&t);

			t.baseline.y = cy + RES_SCALE (29);
			snprintf (buf, sizeof buf, "GET:  %.33s", getBuf);
			t.pStr = buf;
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF));
			font_DrawText (&t);
		}
	}

	if (pBS->itemCount == 0)
	{
		SetContextFont (TinyFont);
		t.align = ALIGN_CENTER;
		t.baseline.x = RES_SCALE (96);
		t.baseline.y = RES_SCALE (96);
		t.pStr = "ALL SCHEMATICS UNLOCKED HERE!";
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF));
		font_DrawText (&t);
	}

	/* ---- RIGHT COLUMN TOP: LIVE CARGO HOLD & COMMODITIES (WITH REAL ICONS) ---- */
	box.corner.x = RES_SCALE (191);
	box.corner.y = RES_SCALE (32);
	box.extent.width = SCREEN_WIDTH - RES_SCALE (196);
	box.extent.height = RES_SCALE (92);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x07, 0x10, 0x20, 0xFF));
	DrawFilledRectangle (&box);
	pd21_draw_outline (&box, BUILD_COLOR_RGBA (0x1E, 0x4D, 0x6B, 0xFF));

	SetContextFont (TinyFontBold);
	t.align = ALIGN_LEFT;
	t.baseline.x = RES_SCALE (196);
	t.baseline.y = RES_SCALE (41);
	t.pStr = "CARGO & DRIFT HOLD";
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x5E, 0xEA, 0xD4, 0xFF));
	font_DrawText (&t);

	/* 8 Mineral Elements in a crisp 2-col x 4-row icon grid */
	SetContextFont (TinyFont);
	for (i = 0; i < NUM_ELEMENT_CATEGORIES; ++i)
	{
		int col = i / 4;
		int row = i % 4;
		COORD ix = RES_SCALE (197 + col * 60);
		COORD iy = RES_SCALE (46 + row * 12);
		BOOLEAN needed = (selDeal && (selDeal->costElemA == i || selDeal->costElemB == i));
		int needAmt = 0;
		int haveAmt = (int)GLOBAL_SIS (ElementAmounts[i]);

		if (selDeal && selDeal->costElemA == i) needAmt += selDeal->costAmtA;
		if (selDeal && selDeal->costElemB == i) needAmt += selDeal->costAmtB;

		if (MiscDataFrame)
		{
			s.origin.x = ix + RES_SCALE (4);
			s.origin.y = iy + RES_SCALE (4);
			s.frame = SetAbsFrameIndex (MiscDataFrame,
					(NUM_SCANDOT_TRANSITIONS * 2) + 3 + i * 5);
			DrawStamp (&s);
		}

		t.align = ALIGN_LEFT;
		t.baseline.x = ix + RES_SCALE (11);
		t.baseline.y = iy + RES_SCALE (7);
		if (needed)
			snprintf (buf, sizeof buf, "%s %d/%d", g_pd21_elem_short[i], haveAmt, needAmt);
		else
			snprintf (buf, sizeof buf, "%s %d", g_pd21_elem_short[i], haveAmt);
		t.pStr = buf;
		SetContextForeGroundColor (needed
				? (haveAmt >= needAmt
						? BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF)
						: BUILD_COLOR_RGBA (0xFB, 0x71, 0x85, 0xFF))
				: (haveAmt > 0
						? BUILD_COLOR_RGBA (0xE2, 0xE8, 0xF0, 0xFF)
						: BUILD_COLOR_RGBA (0x64, 0x74, 0x8B, 0xFF)));
		font_DrawText (&t);
	}

	/* Divider line between Minerals & Drift Commodities */
	box.corner.x = RES_SCALE (195);
	box.corner.y = RES_SCALE (95);
	box.extent.width = SCREEN_WIDTH - RES_SCALE (204);
	box.extent.height = RES_SCALE (1);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x1E, 0x4D, 0x6B, 0xFF));
	DrawFilledRectangle (&box);

	/* 6 Drift Commodities, Hull-Patch Kits & Lantern Relays (3x2 grid) */
	for (i = 0; i < PD21_COM_COUNT; ++i)
	{
		static const char *const cTag[PD21_COM_COUNT] = { "GLS", "AMB", "BRZ", "FIL", "KIT", "RLY" };
		int col = i % 3;
		int row = i / 3;
		COORD cx = RES_SCALE (196 + col * 40);
		COORD cy = RES_SCALE (100 + row * 12);
		int qty = PD21_GetCommodity ((PD21_CommodityId)i);
		BOOLEAN needed = (selDeal && (selDeal->costComA == i || selDeal->costComB == i));

		t.align = ALIGN_LEFT;
		t.baseline.x = cx;
		t.baseline.y = cy + RES_SCALE (7);
		snprintf (buf, sizeof buf, "%s:%d", cTag[i], qty);
		t.pStr = buf;
		SetContextForeGroundColor (needed
				? (qty > 0
						? BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF)
						: BUILD_COLOR_RGBA (0xFB, 0x71, 0x85, 0xFF))
				: (qty > 0
						? BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF)
						: BUILD_COLOR_RGBA (0x64, 0x74, 0x8B, 0xFF)));
		font_DrawText (&t);
	}

	/* ---- RIGHT COLUMN BOTTOM: DEAL INSPECTOR ---- */
	box.corner.x = RES_SCALE (191);
	box.corner.y = RES_SCALE (128);
	box.extent.width = SCREEN_WIDTH - RES_SCALE (196);
	box.extent.height = RES_SCALE (46);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x08, 0x13, 0x26, 0xFF));
	DrawFilledRectangle (&box);
	pd21_draw_outline (&box, BUILD_COLOR_RGBA (0x2A, 0x6F, 0x8F, 0xFF));

	SetContextFont (TinyFontBold);
	t.align = ALIGN_LEFT;
	t.baseline.x = RES_SCALE (196);
	t.baseline.y = RES_SCALE (137);
	t.pStr = "CONTRACT DETAILS";
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF));
	font_DrawText (&t);

	SetContextFont (TinyFont);
	t.baseline.y = RES_SCALE (148);
	if (selDeal && selDeal->unlockModA != 0)
	{
		t.pStr = "Exclusive Alien Schematic!";
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF));
		font_DrawText (&t);
		t.baseline.y = RES_SCALE (158);
		t.pStr = "Not sold by Melnorme Guild.";
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0xCB, 0xD5, 0xE1, 0xFF));
		font_DrawText (&t);
		t.baseline.y = RES_SCALE (168);
		t.pStr = "Mount at Lantern Outfit Dock.";
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
		font_DrawText (&t);
	}
	else if (selDeal && selDeal->repairBays > 0)
	{
		t.pStr = "Mends cracked Precursor bays";
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF));
		font_DrawText (&t);
		t.baseline.y = RES_SCALE (158);
		t.pStr = "immediately for 0 RU!";
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0xCB, 0xD5, 0xE1, 0xFF));
		font_DrawText (&t);
	}
	else if (selDeal && selDeal->rewardCom == PD21_COM_LANTERN_RELAY)
	{
		t.pStr = "Relights 1 dimmed [STATIC] star!";
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF));
		font_DrawText (&t);
		t.baseline.y = RES_SCALE (158);
		t.pStr = "Deploy inside a dark star from";
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0xCB, 0xD5, 0xE1, 0xFF));
		font_DrawText (&t);
		t.baseline.y = RES_SCALE (168);
		t.pStr = "Manifest -> Devices (-1 Dark).";
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
		font_DrawText (&t);
	}
	else if (selDeal)
	{
		t.pStr = "Direct hull-to-hull barter.";
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x7D, 0xD3, 0xFC, 0xFF));
		font_DrawText (&t);
		t.baseline.y = RES_SCALE (158);
		t.pStr = "Commodities appear in";
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0xCB, 0xD5, 0xE1, 0xFF));
		font_DrawText (&t);
		t.baseline.y = RES_SCALE (168);
		t.pStr = "Manifest -> Devices.";
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
		font_DrawText (&t);
	}
	else
	{
		t.pStr = "Logs active Drift trade hubs";
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x7D, 0xD3, 0xFC, 0xFF));
		font_DrawText (&t);
		t.baseline.y = RES_SCALE (158);
		t.pStr = "into your Barter Ledger so";
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0xCB, 0xD5, 0xE1, 0xFF));
		font_DrawText (&t);
		t.baseline.y = RES_SCALE (168);
		t.pStr = "you know who buys what!";
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
		font_DrawText (&t);
	}

	/* ---- BOTTOM STATUS BANNER ---- */
	box.corner.x = RES_SCALE (5);
	box.corner.y = RES_SCALE (178);
	box.extent.width = SCREEN_WIDTH - RES_SCALE (10);
	box.extent.height = RES_SCALE (20);
	SetContextForeGroundColor (pBS->statusOk
			? BUILD_COLOR_RGBA (0x0A, 0x24, 0x1E, 0xFF)
			: BUILD_COLOR_RGBA (0x0A, 0x14, 0x26, 0xFF));
	DrawFilledRectangle (&box);
	pd21_draw_outline (&box, pBS->statusOk
			? BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF)
			: BUILD_COLOR_RGBA (0x1E, 0x4D, 0x6B, 0xFF));

	SetContextFont (TinyFont);
	t.align = ALIGN_CENTER;
	t.baseline.x = SCREEN_WIDTH / 2;
	t.baseline.y = RES_SCALE (191);
	t.pStr = pBS->statusBanner[0] ? pBS->statusBanner : "SELECT A BARTER CONTRACT AND PRESS ENTER";
	SetContextForeGroundColor (pBS->statusOk
			? BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF)
			: BUILD_COLOR_RGBA (0xE2, 0xE8, 0xF0, 0xFF));
	font_DrawText (&t);

	/* ---- BOTTOM CONTROLS FOOTER ---- */
	box.corner.x = RES_SCALE (5);
	box.corner.y = RES_SCALE (202);
	box.extent.width = SCREEN_WIDTH - RES_SCALE (10);
	box.extent.height = RES_SCALE (32);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x07, 0x10, 0x20, 0xFF));
	DrawFilledRectangle (&box);
	pd21_draw_outline (&box, BUILD_COLOR_RGBA (0x1E, 0x4D, 0x6B, 0xFF));

	SetContextFont (TinyFont);
	t.align = ALIGN_CENTER;
	t.baseline.x = SCREEN_WIDTH / 2;
	t.baseline.y = RES_SCALE (214);
	if (pBS->itemCount > maxVis)
	{
		const char *hint = (startIdx + maxVis < pBS->itemCount)
				? "MORE BELOW"
				: "MORE ABOVE";
		snprintf (buf, sizeof buf, "DEAL %d/%d (%s)  |  UP/DN: SCROLL  |  ENTER: TRADE",
				pBS->selIdx + 1, pBS->itemCount, hint);
		t.pStr = buf;
	}
	else
	{
		t.pStr = "UP / DOWN: SELECT DEAL   |   ENTER / SPACE: EXECUTE TRADE";
	}
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x7D, 0xD3, 0xFC, 0xFF));
	font_DrawText (&t);

	t.baseline.y = RES_SCALE (226);
	t.pStr = "L: OPEN BARTER PRICE LEDGER   |   ESC: RETURN TO COMM";
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
	font_DrawText (&t);

	UnbatchGraphics ();
}

static BOOLEAN
pd21_barter_do_input (PD21BarterUIState *pBS)
{
	UniChar ch;
	BOOLEAN dirty = FALSE;
	BOOLEAN doExec = FALSE;
	BOOLEAN doLedger = FALSE;

	if (GLOBAL (CurrentActivity) & (CHECK_ABORT | CHECK_LOAD))
		return FALSE;

	if (PulsedInputState.menu[KEY_MENU_CANCEL])
	{
		PlayMenuSound (MENU_SOUND_CANCEL);
		return FALSE;
	}

	if (pBS->itemCount > 0 && PulsedInputState.menu[KEY_MENU_UP])
	{
		pBS->selIdx = (pBS->selIdx + pBS->itemCount - 1) % pBS->itemCount;
		PlayMenuSound (MENU_SOUND_MOVE);
		dirty = TRUE;
	}
	else if (pBS->itemCount > 0 && PulsedInputState.menu[KEY_MENU_DOWN])
	{
		pBS->selIdx = (pBS->selIdx + 1) % pBS->itemCount;
		PlayMenuSound (MENU_SOUND_MOVE);
		dirty = TRUE;
	}

	if (PulsedInputState.menu[KEY_MENU_SELECT])
		doExec = TRUE;

	while ((ch = GetNextCharacter ()) != 0)
	{
		if (ch == 'l' || ch == 'L' || ch == 'b' || ch == 'B')
			doLedger = TRUE;
		else if (ch == 27)
		{
			PlayMenuSound (MENU_SOUND_CANCEL);
			return FALSE;
		}
		else if (ch == '\r' || ch == '\n' || ch == ' ')
			doExec = TRUE;
	}

	if (doLedger)
	{
		PD21_ShowPriceLedgerScreen (FALSE, NULL, NULL);
		dirty = TRUE;
	}
	else if (doExec && pBS->itemCount > 0)
	{
		int dIdx = pBS->itemDealIdx[pBS->selIdx];
		if (dIdx < 0)
		{
			if (pBS->hub == PD21_HUB_LALEEL)
			{
				PD15_GrantKnowledge (PD15_KNOW_ARILOU | PD15_KNOW_MELNORME);
				PD15_ScanAndPinLeads ("Alpha Braidstar (486.1, 26.2)", "Caretaker Laleel");
				PlayMenuSound (MENU_SOUND_SUCCESS);
				snprintf (pBS->statusBanner, sizeof pBS->statusBanner,
						"ALPHA BRAIDSTAR BROKER LOGGED! PRESS [L] FOR LEDGER");
				pBS->statusOk = TRUE;
				pBS->lastVoiceClip = "addons/pale-door-voices/base/comm/pd21/laleel_directory.ogg";
				pBS->lastVoiceText = "Our *Lantern* looms weave *Lattice Filaments* and *Void-Glass*, Captain, while eleven *Precursor* and frontier schematics rest in *stubborn* alien hands. Hail the *Melnorme* broker near *Alpha Braidstar* for his trade charter -- and open your *Barter Ledger* as each power answers.";
				pBS->didAction = TRUE;
			}
			else if (pBS->hub == PD21_HUB_KRELL)
			{
				PD15_GrantKnowledge (PD15_KNOW_MELNORME
						| PD15_KNOW_DRUUGE
						| PD15_KNOW_SYREEN
						| PD15_KNOW_UTWIG
						| PD15_KNOW_KESH
						| PD15_KNOW_UMGAH
						| PD15_KNOW_CHMMR
						| PD15_KNOW_ORZ);
				PlayMenuSound (MENU_SOUND_SUCCESS);
				snprintf (pBS->statusBanner, sizeof pBS->statusBanner,
						"7 TRADE HUBS LOGGED! PRESS [L] OR STARMAP [B] FOR LEDGER");
				pBS->statusOk = TRUE;
				pBS->lastVoiceClip = "addons/pale-door-voices/base/comm/pd21/krell_directory.ogg";
				pBS->lastVoiceText = "Ah, the holdouts hoarding schematics outside my Directorate! Factor Krag smelts Base Metals and Radioactives; Chief Vance wires Base Metals and Rare Earths into Faraday Baffles; Cantor Sola casts Precious metals into Bell-Bronze; Captain Rask trades Corrosives for Void-Glass; Null-Nine feeds Radioactives into Lullaby Coils; the Lattice Architects draw Exotics into Prism Rays; and the Orz fold Spore-Amber! I have logged all seven hubs into your Barter Ledger.";
				pBS->didAction = TRUE;
			}
			dirty = TRUE;
		}
		else
		{
			const PD21_DealDef *picked = &g_pd21_deals[dIdx];
			if (pd21_execute_deal (picked))
			{
				PlayMenuSound (MENU_SOUND_SUCCESS);
				snprintf (pBS->statusBanner, sizeof pBS->statusBanner,
						"DONE: %.50s", picked->sisBanner ? picked->sisBanner : "TRADE COMPLETE!");
				if (picked->sisBanner)
					DrawSISMessage (picked->sisBanner);
				pBS->statusOk = TRUE;
				pBS->lastVoiceClip = picked->doneClip;
				pBS->lastVoiceText = picked->doneText;
				pBS->didAction = TRUE;
				pd21_barter_rebuild_list (pBS);
			}
			else
			{
				PlayMenuSound (MENU_SOUND_FAILURE);
				snprintf (pBS->statusBanner, sizeof pBS->statusBanner,
						"INSUFFICIENT CARGO OR COMMODITIES FOR THIS DEAL");
				pBS->statusOk = FALSE;
			}
			dirty = TRUE;
		}
	}

	if (dirty)
		pd21_barter_render (pBS);

	SleepThread (ONE_SECOND / 30);
	return TRUE;
}

void
PD21_ShowBarterScreen (PD21_HubId hub)
{
	CONTEXT OldContext;
	RECT old_r;
	PD21BarterUIState bs;
	const PD21_HubDef *hd;

	if ((int)hub < 0 || hub >= PD21_HUB_COUNT)
		return;

	hd = &g_pd21_hubs[hub];
	if (hd->knowGrant != 0u)
		PD15_GrantKnowledge (hd->knowGrant);

	memset (&bs, 0, sizeof bs);
	bs.InputFunc = pd21_barter_do_input;
	bs.hub = hub;
	bs.lastVoiceClip = hd->openClip;
	bs.lastVoiceText = hd->openText;
	pd21_barter_rebuild_list (&bs);

	OldContext = SetContext (ScreenContext);
	GetContextClipRect (&old_r);
	SetContextClipRect (NULL);
	LoadIntoExtraScreen (NULL);

	g_pd21_in_barter_screen = TRUE;
	EnterCharacterMode ();
	FlushInput ();
	while (GetNextCharacter () != 0) {}
	pd21_barter_render (&bs);
	SetMenuSounds (MENU_SOUND_NONE, MENU_SOUND_NONE);
	DoInput (&bs, TRUE);
	ExitCharacterMode ();
	g_pd21_in_barter_screen = FALSE;

	DrawFromExtraScreen (NULL);
	SetContextClipRect (&old_r);
	SetContext (OldContext);
	FlushInput ();
	while (GetNextCharacter () != 0) {}

	/* Speak the voiced reaction back on the alien comm screen cleanly! */
	if (bs.lastVoiceClip && bs.lastVoiceText)
		PD15_SpeakTrack (bs.lastVoiceClip, bs.lastVoiceText);
}

static void
pd21_barter_menu_cb (RESPONSE_REF R)
{
	if ((int)g_pd21_active_hub < 0 || g_pd21_active_hub >= PD21_HUB_COUNT)
		return;

	if (R == PD21_R_BARTER_OPEN)
	{
		PD21_ShowBarterScreen (g_pd21_active_hub);
	}

	if (g_pd21_return_func)
		g_pd21_return_func (PD21_R_BARTER_BACK);
}

void
PD21_OfferBarterMenu (PD21_HubId hub, RESPONSE_FUNC returnFunc)
{
	static char s_open_lbl[128];
	int i;
	BOOLEAN anyVisible = FALSE;

	if ((int)hub < 0 || hub >= PD21_HUB_COUNT || !returnFunc)
		return;

	for (i = 0; i < PD21_DEAL_COUNT; ++i)
	{
		if (g_pd21_deals[i].hub == hub && pd21_is_deal_visible (&g_pd21_deals[i]))
		{
			anyVisible = TRUE;
			break;
		}
	}
	if (!anyVisible && hub != PD21_HUB_LALEEL && hub != PD21_HUB_KRELL)
		return;

	if (g_pd21_hubs[hub].knowGrant != 0u)
		PD15_GrantKnowledge (g_pd21_hubs[hub].knowGrant);

	g_pd21_active_hub = hub;
	g_pd21_return_func = returnFunc;
	snprintf (s_open_lbl, sizeof s_open_lbl, "%s", g_pd21_hubs[hub].entryPrompt);
	DoResponsePhrase (PD21_R_BARTER_OPEN, pd21_barter_menu_cb, s_open_lbl);
}

/* ==================== DEDICATED SEPARATE DRIFT BARTER PRICE LEDGER SCREEN ==================== */

typedef struct PD21LedgerUIState
{
	BOOLEAN (*InputFunc) (struct PD21LedgerUIState *pLS);
	int tab;       /* 0 = Minerals & Commodities (12 items), 1 = 11 Alien Schematics */
	int itemSel;   /* 0..11 on tab 0 (0..7 minerals, 8..11 commodities); 0..10 on tab 1 */
	int buyerSel;  /* selected buyer card on right side for tab 0 */
	BOOLEAN allowPlot;
	BOOLEAN plotted;
	int plotUx10;
	int plotUy10;
} PD21LedgerUIState;

static int
pd21_ledger_collect_deals_for_item (int itemIdx, int *outDeals, int maxOut)
{
	int i, n = 0;
	BOOLEAN isCom = (itemIdx >= NUM_ELEMENT_CATEGORIES);
	int targetId = isCom ? (itemIdx - NUM_ELEMENT_CATEGORIES) : itemIdx;

	for (i = 0; i < PD21_DEAL_COUNT && n < maxOut; ++i)
	{
		const PD21_DealDef *d = &g_pd21_deals[i];
		const PD21_HubDef *hd = &g_pd21_hubs[d->hub];
		BOOLEAN matches = FALSE;

		if (hd->knowGrant != 0u && !PD15_HasKnowledge (hd->knowGrant))
			continue;
		if (d->reqKnow != 0u && !PD15_HasKnowledge (d->reqKnow))
			continue;

		if (isCom)
			matches = (d->costComA == targetId || d->costComB == targetId);
		else
			matches = (d->costElemA == targetId || d->costElemB == targetId);

		if (matches)
			outDeals[n++] = i;
	}
	return n;
}

static void
pd21_ledger_render (PD21LedgerUIState *pLS)
{
	RECT box;
	TEXT t;
	STAMP s;
	char buf[96];
	int i;

	SetContext (ScreenContext);
	BatchGraphics ();

	box.corner.x = 0; box.corner.y = 0;
	box.extent.width = SCREEN_WIDTH;
	box.extent.height = SCREEN_HEIGHT;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x04, 0x09, 0x15, 0xFF));
	DrawFilledRectangle (&box);
	pd21_draw_outline (&box, BUILD_COLOR_RGBA (0x2A, 0x7A, 0x9C, 0xFF));

	/* Header */
	box.corner.x = RES_SCALE (4); box.corner.y = RES_SCALE (4);
	box.extent.width = SCREEN_WIDTH - RES_SCALE (8);
	box.extent.height = RES_SCALE (24);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x09, 0x16, 0x2B, 0xFF));
	DrawFilledRectangle (&box);
	pd21_draw_outline (&box, BUILD_COLOR_RGBA (0x38, 0x98, 0xB8, 0xFF));

	SetContextFont (TinyFontBold);
	t.align = ALIGN_LEFT;
	t.baseline.x = RES_SCALE (10);
	t.baseline.y = RES_SCALE (13);
	t.CharCount = (COUNT)~0;
	t.pStr = "DRIFT BARTER PRICE LEDGER";
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x5E, 0xEA, 0xD4, 0xFF));
	font_DrawText (&t);

	SetContextFont (TinyFont);
	t.align = ALIGN_RIGHT;
	t.baseline.x = SCREEN_WIDTH - RES_SCALE (10);
	snprintf (buf, sizeof buf, "ALIEN TECH: %d/%d",
			PD21_GetUnlockedFactionTechCount (), PD21_FTECH_TOTAL);
	t.pStr = buf;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF));
	font_DrawText (&t);

	/* Tabs inside header */
	t.align = ALIGN_LEFT;
	t.baseline.x = RES_SCALE (10);
	t.baseline.y = RES_SCALE (23);
	t.pStr = "[1] MINERALS & COMMODITIES (PRICES BY RACE)";
	SetContextForeGroundColor (pLS->tab == 0
			? BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF)
			: BUILD_COLOR_RGBA (0x64, 0x74, 0x8B, 0xFF));
	font_DrawText (&t);

	t.align = ALIGN_RIGHT;
	t.baseline.x = SCREEN_WIDTH - RES_SCALE (10);
	t.pStr = "[2] 11 ALIEN TECH";
	SetContextForeGroundColor (pLS->tab == 1
			? BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF)
			: BUILD_COLOR_RGBA (0x64, 0x74, 0x8B, 0xFF));
	font_DrawText (&t);

	if (pLS->tab == 0)
	{
		/* TAB 0: Left list of 8 Minerals + 4 Commodities; Right panel shows every discovered race's exact barter price! */
		int deals[16];
		int dealCount = pd21_ledger_collect_deals_for_item (pLS->itemSel, deals, 16);
		BOOLEAN isCom = (pLS->itemSel >= NUM_ELEMENT_CATEGORIES);
		int subId = isCom ? (pLS->itemSel - NUM_ELEMENT_CATEGORIES) : pLS->itemSel;

		if (pLS->buyerSel >= dealCount)
			pLS->buyerSel = (dealCount > 0) ? (dealCount - 1) : 0;
		if (pLS->buyerSel < 0)
			pLS->buyerSel = 0;

		/* Left List Box */
		box.corner.x = RES_SCALE (5); box.corner.y = RES_SCALE (32);
		box.extent.width = RES_SCALE (118);
		box.extent.height = RES_SCALE (172);
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x07, 0x10, 0x20, 0xFF));
		DrawFilledRectangle (&box);
		pd21_draw_outline (&box, BUILD_COLOR_RGBA (0x1E, 0x4D, 0x6B, 0xFF));

		for (i = 0; i < 12; ++i)
		{
			BOOLEAN sel = (i == pLS->itemSel);
			COORD ry = RES_SCALE (35 + i * 14);

			if (sel)
			{
				box.corner.x = RES_SCALE (7); box.corner.y = ry;
				box.extent.width = RES_SCALE (114);
				box.extent.height = RES_SCALE (13);
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0x14, 0x2B, 0x46, 0xFF));
				DrawFilledRectangle (&box);
			}

			if (MiscDataFrame)
			{
				s.origin.x = RES_SCALE (13);
				s.origin.y = ry + RES_SCALE (6);
				if (i < NUM_ELEMENT_CATEGORIES)
					s.frame = SetAbsFrameIndex (MiscDataFrame,
							(NUM_SCANDOT_TRANSITIONS * 2) + 3 + i * 5);
				else
					s.frame = SetAbsFrameIndex (MiscDataFrame,
							pd21_commodity_icon_idx ((PD21_CommodityId)(i - NUM_ELEMENT_CATEGORIES)));
				DrawStamp (&s);
			}

			SetContextFont (sel ? TinyFontBold : TinyFont);
			t.align = ALIGN_LEFT;
			t.baseline.x = RES_SCALE (20);
			t.baseline.y = ry + RES_SCALE (9);
			if (i < NUM_ELEMENT_CATEGORIES)
				t.pStr = g_pd21_elem_names[i];
			else
				t.pStr = PD21_GetCommodityShortName ((PD21_CommodityId)(i - NUM_ELEMENT_CATEGORIES));
			SetContextForeGroundColor (sel
					? BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF)
					: (i < NUM_ELEMENT_CATEGORIES
							? BUILD_COLOR_RGBA (0xCB, 0xD5, 0xE1, 0xFF)
							: BUILD_COLOR_RGBA (0x67, 0xE8, 0xF9, 0xFF)));
			font_DrawText (&t);

			SetContextFont (TinyFont);
			t.align = ALIGN_RIGHT;
			t.baseline.x = RES_SCALE (119);
			if (i < NUM_ELEMENT_CATEGORIES)
				snprintf (buf, sizeof buf, "%u", (unsigned)GLOBAL_SIS (ElementAmounts[i]));
			else
				snprintf (buf, sizeof buf, "x%d", PD21_GetCommodity ((PD21_CommodityId)(i - NUM_ELEMENT_CATEGORIES)));
			t.pStr = buf;
			SetContextForeGroundColor (sel
					? BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF)
					: BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
			font_DrawText (&t);
		}

		/* Right Detail Panel */
		box.corner.x = RES_SCALE (127); box.corner.y = RES_SCALE (32);
		box.extent.width = SCREEN_WIDTH - RES_SCALE (132);
		box.extent.height = RES_SCALE (26);
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x08, 0x16, 0x26, 0xFF));
		DrawFilledRectangle (&box);
		pd21_draw_outline (&box, BUILD_COLOR_RGBA (0x2A, 0x6F, 0x8F, 0xFF));

		SetContextFont (TinyFontBold);
		t.align = ALIGN_LEFT;
		t.baseline.x = RES_SCALE (132);
		t.baseline.y = RES_SCALE (41);
		t.pStr = isCom
				? PD21_GetCommodityName ((PD21_CommodityId)subId)
				: g_pd21_elem_names[subId];
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF));
		font_DrawText (&t);

		SetContextFont (TinyFont);
		t.align = ALIGN_RIGHT;
		t.baseline.x = SCREEN_WIDTH - RES_SCALE (10);
		if (isCom)
			snprintf (buf, sizeof buf, "HOLD: x%d", PD21_GetCommodity ((PD21_CommodityId)subId));
		else
			snprintf (buf, sizeof buf, "HOLD: %u kt  |  LANTERN: %u RU",
					(unsigned)GLOBAL_SIS (ElementAmounts[subId]),
					(unsigned)GLOBAL (ElementWorth[subId]));
		t.pStr = buf;
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x5E, 0xEA, 0xD4, 0xFF));
		font_DrawText (&t);

		t.align = ALIGN_LEFT;
		t.baseline.x = RES_SCALE (132);
		t.baseline.y = RES_SCALE (53);
		snprintf (buf, sizeof buf, "KNOWN ALIEN BARTER OFFERS (%d FOUND)", dealCount);
		t.pStr = buf;
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
		font_DrawText (&t);

		if (dealCount == 0)
		{
			box.corner.x = RES_SCALE (127); box.corner.y = RES_SCALE (62);
			box.extent.width = SCREEN_WIDTH - RES_SCALE (132);
			box.extent.height = RES_SCALE (142);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x07, 0x10, 0x20, 0xFF));
			DrawFilledRectangle (&box);
			pd21_draw_outline (&box, BUILD_COLOR_RGBA (0x1E, 0x3A, 0x5C, 0xFF));

			SetContextFont (TinyFont);
			t.align = ALIGN_CENTER;
			t.baseline.x = RES_SCALE (127) + (SCREEN_WIDTH - RES_SCALE (132)) / 2;
			t.baseline.y = RES_SCALE (112);
			t.pStr = "No discovered buyers logged yet.";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
			font_DrawText (&t);

			t.baseline.y = RES_SCALE (126);
			t.pStr = "Hail Trader Krell for his 7-Hub Charter";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x67, 0xE8, 0xF9, 0xFF));
			font_DrawText (&t);

			t.baseline.y = RES_SCALE (138);
			t.pStr = "or meet frontier races to log prices.";
			font_DrawText (&t);
		}
		else
		{
			int maxCards = 4;
			int startCard = (pLS->buyerSel >= maxCards) ? (pLS->buyerSel - maxCards + 1) : 0;
			for (i = 0; i < maxCards && (startCard + i) < dealCount; ++i)
			{
				int bIdx = startCard + i;
				const PD21_DealDef *d = &g_pd21_deals[deals[bIdx]];
				BOOLEAN selB = (bIdx == pLS->buyerSel);
				BOOLEAN ready = pd21_can_afford_deal (d);
				BOOLEAN unlocked = (d->unlockModA != 0 && PD21_IsFactionTechUnlocked (d->unlockModA));
				char giveBuf[64], getBuf[64];
				COORD cy = RES_SCALE (62 + i * 36);

				pd21_format_deal_give (d, giveBuf, sizeof giveBuf);
				pd21_format_deal_get (d, getBuf, sizeof getBuf);

				box.corner.x = RES_SCALE (127); box.corner.y = cy;
				box.extent.width = SCREEN_WIDTH - RES_SCALE (132);
				box.extent.height = RES_SCALE (34);
				SetContextForeGroundColor (selB
						? BUILD_COLOR_RGBA (0x12, 0x26, 0x40, 0xFF)
						: BUILD_COLOR_RGBA (0x08, 0x12, 0x24, 0xFF));
				DrawFilledRectangle (&box);
				pd21_draw_outline (&box, selB
						? BUILD_COLOR_RGBA (0x5E, 0xEA, 0xD4, 0xFF)
						: BUILD_COLOR_RGBA (0x1E, 0x3A, 0x5C, 0xFF));

				SetContextFont (TinyFontBold);
				t.align = ALIGN_LEFT;
				t.baseline.x = RES_SCALE (132);
				t.baseline.y = cy + RES_SCALE (9);
				snprintf (buf, sizeof buf, "%s%.21s", selB ? "> " : "  ", g_pd21_hub_short[d->hub]);
				t.pStr = buf;
				SetContextForeGroundColor (selB
						? BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF)
						: BUILD_COLOR_RGBA (0x67, 0xE8, 0xF9, 0xFF));
				font_DrawText (&t);

				SetContextFont (TinyFont);
				t.align = ALIGN_RIGHT;
				t.baseline.x = SCREEN_WIDTH - RES_SCALE (10);
				t.pStr = unlocked ? "OWNED" : (ready ? "READY" : "NEED");
				SetContextForeGroundColor (unlocked || ready
						? BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF)
						: BUILD_COLOR_RGBA (0xFB, 0xBF, 0x24, 0xFF));
				font_DrawText (&t);

				t.align = ALIGN_LEFT;
				t.baseline.x = RES_SCALE (132);
				t.baseline.y = cy + RES_SCALE (20);
				snprintf (buf, sizeof buf, "PAY: %.30s", giveBuf);
				t.pStr = buf;
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
				font_DrawText (&t);

				t.baseline.y = cy + RES_SCALE (29);
				snprintf (buf, sizeof buf, "GET: %.30s", getBuf);
				t.pStr = buf;
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0xE2, 0xE8, 0xF0, 0xFF));
				font_DrawText (&t);
			}
		}
	}
	else
	{
		/* TAB 1: Full-screen 11 Alien & Precursor Schematics Directory (5 visible cards) */
		int catCount = PD21_GetSchematicCatalogCount ();
		int maxVis = 4;
		int startIdx = (pLS->itemSel >= maxVis) ? (pLS->itemSel - maxVis + 1) : 0;

		for (i = 0; i < maxVis && (startIdx + i) < catCount; ++i)
		{
			int cIdx = startIdx + i;
			const PD21_SchematicCatalogRow *cr = PD21_GetSchematicCatalogRow (cIdx);
			BOOLEAN sel = (cIdx == pLS->itemSel);
			BOOLEAN owned = cr ? PD21_IsFactionTechUnlocked (cr->modId) : FALSE;
			BOOLEAN knowPri = (cr && cr->knowPrimary != 0u && PD15_HasKnowledge (cr->knowPrimary));
			BOOLEAN knowFb = (cr && cr->knowFallback != 0u && PD15_HasKnowledge (cr->knowFallback));
			BOOLEAN revealed = (owned || knowPri || knowFb);
			COORD cy = RES_SCALE (34 + i * 42);

			if (!cr)
				continue;

			box.corner.x = RES_SCALE (6); box.corner.y = cy;
			box.extent.width = SCREEN_WIDTH - RES_SCALE (12);
			box.extent.height = RES_SCALE (39);
			SetContextForeGroundColor (sel
					? BUILD_COLOR_RGBA (0x12, 0x26, 0x40, 0xFF)
					: BUILD_COLOR_RGBA (0x08, 0x12, 0x24, 0xFF));
			DrawFilledRectangle (&box);
			pd21_draw_outline (&box, sel
					? BUILD_COLOR_RGBA (0x5E, 0xEA, 0xD4, 0xFF)
					: BUILD_COLOR_RGBA (0x1E, 0x3A, 0x5C, 0xFF));

			SetContextFont (TinyFontBold);
			t.align = ALIGN_LEFT;
			t.baseline.x = RES_SCALE (12);
			t.baseline.y = cy + RES_SCALE (10);
			if (revealed)
				snprintf (buf, sizeof buf, "%s%02d. %s", sel ? "> " : "  ", cIdx + 1, cr->modName);
			else
				snprintf (buf, sizeof buf, "%s%02d. SEALED ALIEN SCHEMATIC", sel ? "> " : "  ", cIdx + 1);
			t.pStr = buf;
			SetContextForeGroundColor (sel
					? BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF)
					: (revealed
							? BUILD_COLOR_RGBA (0x67, 0xE8, 0xF9, 0xFF)
							: BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF)));
			font_DrawText (&t);

			SetContextFont (TinyFont);
			t.align = ALIGN_RIGHT;
			t.baseline.x = SCREEN_WIDTH - RES_SCALE (12);
			t.pStr = owned ? "OWNED" : (revealed ? "KNOWN" : "SEALED");
			SetContextForeGroundColor (owned
					? BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF)
					: (revealed
							? BUILD_COLOR_RGBA (0x7D, 0xD3, 0xFC, 0xFF)
							: BUILD_COLOR_RGBA (0x64, 0x74, 0x8B, 0xFF)));
			font_DrawText (&t);

			t.align = ALIGN_LEFT;
			t.baseline.x = RES_SCALE (12);
			t.baseline.y = cy + RES_SCALE (22);
			snprintf (buf, sizeof buf, "%s: %s",
					revealed ? "SPEC" : "CLASS",
					revealed ? cr->effectSummary : cr->sealedCategory);
			t.pStr = buf;
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
			font_DrawText (&t);

			t.baseline.y = cy + RES_SCALE (33);
			if (knowPri || owned)
				snprintf (buf, sizeof buf, "SELLER: %s", cr->primarySellerSummary);
			else if (knowFb && cr->fallbackSellerSummary)
				snprintf (buf, sizeof buf, "SELLER: %s", cr->fallbackSellerSummary);
			else
				snprintf (buf, sizeof buf, "LEAD:   Ask Trader Krell for his 7-Hub Barter Charter");
			t.pStr = buf;
			SetContextForeGroundColor (revealed
					? BUILD_COLOR_RGBA (0xE2, 0xE8, 0xF0, 0xFF)
					: BUILD_COLOR_RGBA (0x64, 0x74, 0x8B, 0xFF));
			font_DrawText (&t);
		}
	}

	/* Footer Controls */
	box.corner.x = RES_SCALE (5); box.corner.y = RES_SCALE (208);
	box.extent.width = SCREEN_WIDTH - RES_SCALE (10);
	box.extent.height = RES_SCALE (26);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x07, 0x10, 0x20, 0xFF));
	DrawFilledRectangle (&box);
	pd21_draw_outline (&box, BUILD_COLOR_RGBA (0x1E, 0x4D, 0x6B, 0xFF));

	SetContextFont (TinyFont);
	t.align = ALIGN_CENTER;
	t.baseline.x = SCREEN_WIDTH / 2;
	t.baseline.y = RES_SCALE (218);
	if (pLS->tab == 0)
	{
		t.pStr = "UP/DOWN: MINERAL  |  LEFT/RIGHT: BUYER  |  TAB/1/2: 11 TECH";
	}
	else
	{
		snprintf (buf, sizeof buf, "SCHEMATIC %d/%d  |  UP/DN: SCROLL  |  TAB/1/2: MINERALS",
				pLS->itemSel + 1, PD21_GetSchematicCatalogCount ());
		t.pStr = buf;
	}
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x7D, 0xD3, 0xFC, 0xFF));
	font_DrawText (&t);

	t.baseline.y = RES_SCALE (229);
	t.pStr = pLS->allowPlot
			? "ENTER / SPACE: PLOT AUTOPILOT TO SELLER   |   ESC / B: CLOSE"
			: "ESC / B / L: RETURN TO BARTER EXCHANGE";
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
	font_DrawText (&t);

	UnbatchGraphics ();
}

static BOOLEAN
pd21_ledger_do_input (PD21LedgerUIState *pLS)
{
	UniChar ch;
	BOOLEAN dirty = FALSE;
	BOOLEAN doPlot = FALSE;
	int maxItems = (pLS->tab == 0) ? 12 : PD21_GetSchematicCatalogCount ();

	if (GLOBAL (CurrentActivity) & (CHECK_ABORT | CHECK_LOAD))
		return FALSE;

	if (PulsedInputState.menu[KEY_MENU_CANCEL])
	{
		PlayMenuSound (MENU_SOUND_CANCEL);
		return FALSE;
	}

	if (PulsedInputState.menu[KEY_MENU_UP])
	{
		pLS->itemSel = (pLS->itemSel + maxItems - 1) % maxItems;
		pLS->buyerSel = 0;
		PlayMenuSound (MENU_SOUND_MOVE);
		dirty = TRUE;
	}
	else if (PulsedInputState.menu[KEY_MENU_DOWN])
	{
		pLS->itemSel = (pLS->itemSel + 1) % maxItems;
		pLS->buyerSel = 0;
		PlayMenuSound (MENU_SOUND_MOVE);
		dirty = TRUE;
	}
	else if (pLS->tab == 0 && PulsedInputState.menu[KEY_MENU_LEFT])
	{
		int deals[16];
		int n = pd21_ledger_collect_deals_for_item (pLS->itemSel, deals, 16);
		if (n > 0)
		{
			pLS->buyerSel = (pLS->buyerSel + n - 1) % n;
			PlayMenuSound (MENU_SOUND_MOVE);
			dirty = TRUE;
		}
	}
	else if (pLS->tab == 0 && PulsedInputState.menu[KEY_MENU_RIGHT])
	{
		int deals[16];
		int n = pd21_ledger_collect_deals_for_item (pLS->itemSel, deals, 16);
		if (n > 0)
		{
			pLS->buyerSel = (pLS->buyerSel + 1) % n;
			PlayMenuSound (MENU_SOUND_MOVE);
			dirty = TRUE;
		}
	}

	if (PulsedInputState.menu[KEY_MENU_SELECT])
		doPlot = TRUE;

	while ((ch = GetNextCharacter ()) != 0)
	{
		if (ch == '\t')
		{
			pLS->tab = 1 - pLS->tab;
			pLS->itemSel = 0;
			pLS->buyerSel = 0;
			PlayMenuSound (MENU_SOUND_MOVE);
			dirty = TRUE;
		}
		else if (ch == '1')
		{
			pLS->tab = 0; pLS->itemSel = 0; pLS->buyerSel = 0;
			PlayMenuSound (MENU_SOUND_MOVE);
			dirty = TRUE;
		}
		else if (ch == '2')
		{
			pLS->tab = 1; pLS->itemSel = 0; pLS->buyerSel = 0;
			PlayMenuSound (MENU_SOUND_MOVE);
			dirty = TRUE;
		}
		else if (ch == 'b' || ch == 'B' || ch == 'l' || ch == 'L' || ch == 27)
		{
			PlayMenuSound (MENU_SOUND_CANCEL);
			return FALSE;
		}
		else if (ch == '\r' || ch == '\n' || ch == ' ')
			doPlot = TRUE;
	}

	if (doPlot && pLS->allowPlot)
	{
		int targetPlot = -1;
		if (pLS->tab == 0)
		{
			int deals[16];
			int n = pd21_ledger_collect_deals_for_item (pLS->itemSel, deals, 16);
			if (n > 0 && pLS->buyerSel < n)
				targetPlot = g_pd21_hub_plot[g_pd21_deals[deals[pLS->buyerSel]].hub];
		}
		else
		{
			const PD21_SchematicCatalogRow *cr = PD21_GetSchematicCatalogRow (pLS->itemSel);
			if (cr)
			{
				if (cr->knowPrimary != 0u && PD15_HasKnowledge (cr->knowPrimary) && cr->plotPrimary >= 0)
					targetPlot = cr->plotPrimary;
				else if (cr->knowFallback != 0u && PD15_HasKnowledge (cr->knowFallback) && cr->plotFallback >= 0)
					targetPlot = cr->plotFallback;
			}
		}
		if (targetPlot >= 0)
		{
			POINT pt = plot_map[targetPlot].star_pt;
			pLS->plotted = TRUE;
			pLS->plotUx10 = pt.x;
			pLS->plotUy10 = pt.y;
			PlayMenuSound (MENU_SOUND_SUCCESS);
			return FALSE;
		}
		else
		{
			PlayMenuSound (MENU_SOUND_FAILURE);
		}
	}

	if (dirty)
		pd21_ledger_render (pLS);

	SleepThread (ONE_SECOND / 30);
	return TRUE;
}

BOOLEAN
PD21_ShowPriceLedgerScreen (BOOLEAN allowPlot, int *outPlotUx10, int *outPlotUy10)
{
	CONTEXT OldContext;
	RECT old_r;
	PD21LedgerUIState ls;

	memset (&ls, 0, sizeof ls);
	ls.InputFunc = pd21_ledger_do_input;
	ls.allowPlot = allowPlot;

	OldContext = SetContext (ScreenContext);
	GetContextClipRect (&old_r);
	SetContextClipRect (NULL);
	if (!g_pd21_in_barter_screen)
		LoadIntoExtraScreen (NULL);

	g_pd21_in_price_ledger = TRUE;
	FlushInput ();
	while (GetNextCharacter () != 0) {}
	pd21_ledger_render (&ls);
	SetMenuSounds (MENU_SOUND_NONE, MENU_SOUND_NONE);
	DoInput (&ls, TRUE);
	g_pd21_in_price_ledger = FALSE;

	if (!g_pd21_in_barter_screen)
		DrawFromExtraScreen (NULL);
	SetContextClipRect (&old_r);
	SetContext (OldContext);
	FlushInput ();
	while (GetNextCharacter () != 0) {}

	if (ls.plotted)
	{
		if (outPlotUx10) *outPlotUx10 = ls.plotUx10;
		if (outPlotUy10) *outPlotUy10 = ls.plotUy10;
		return TRUE;
	}
	return FALSE;
}

/* ==================== 5:TRADE CAPTAIN'S JOURNAL DIRECTORY & 11-SCHEMATIC CATALOG ==================== */

static const PD21_JournalTradeRow g_pd21_journal_rows[] =
{
	{
		"CARETAKER LALEEL (LANTERN)",
		PD15_KNOW_ARILOU, SOL_DEFINED, 5000, 5000,
		0, 0,
		"1 Lattice Fil. / 1 Void-Glass + 10 Rare",
		"Mend 2 Bays (0 RU) / +1 Hull-Patch Kit"
	},
	{
		"CHIEF VANCE (ECHO VAULT)",
		PD15_KNOW_SYREEN, SYREEN_DEFINED, -1, -1,
		PD8_STEALTH_BAFFLE, 0,
		"15 Base + 10 Rare / 1 Void-Glass",
		"Lead-Mesh Baffle (-2 Echo), +1 Patch Kit"
	},
	{
		"FACTOR KRAG (KORRAK FURNACE)",
		PD15_KNOW_DRUUGE, DRUUGE_DEFINED, -1, -1,
		PD8_UTIL_ORE_COMPRESS, 0,
		"20-25 Base + 10-15 Rad. / 1 Void-Glass",
		"Bulk Compress Hold, +1 Patch Kit, +35F"
	},
	{
		"CAPT. RASK (EPS. SHIFTING)",
		PD15_KNOW_KESH, THRADD_DEFINED, -1, -1,
		PD8_UTIL_ORE_COMPRESS, 0,
		"25 Corrosives + 15 Common / 30 Base",
		"+1 Void-Glass, +8 Exotics, Compress Hold"
	},
	{
		"MYCELID CHORUS (CUNNING)",
		PD15_KNOW_SUPOX, SUPOX_DEFINED, -1, -1,
		PD8_UTIL_BIO_CRYO, 0,
		"15-20 Noble + 20 Common / 15 Corrosive",
		"+1 Spore-Amber, Xenobiology Cryo-Pod"
	},
	{
		"ELDER MARA (THETA LANTHORN)",
		PD15_KNOW_HOLLOWED, ZOQFOT_DEFINED, -1, -1,
		PD8_UTIL_BIO_CRYO, 0,
		"1 Spore-Amber / 15 Noble + 10 Radioact.",
		"+1 Patch Kit, Xenobiology Cryo-Pod, +30F"
	},
	{
		"CANTOR SOLA (ETA LONGREACH)",
		PD15_KNOW_UTWIG, UTWIG_DEFINED, -1, -1,
		PD8_WEAP_ECHO_BEAM, 0,
		"12-20 Precious + 12-15 Rare Earths",
		"+1 Bell-Bronze, Rift Harmonic Beam"
	},
	{
		"MASTER VEX (EPS. SILVERWING)",
		PD15_KNOW_EXILES, ILWRATH_DEFINED, -1, -1,
		PD8_SPEC_PHASE_CLOAK, 0,
		"12 Precious + 10 Corrosive / 1 Bronze",
		"+1 Bell-Bronze, Lullaby Cloak (-2 Echo)"
	},
	{
		"NULL-NINE (BETA SHOALSTAR)",
		PD15_KNOW_UMGAH, UMGAH_DEFINED, -1, -1,
		PD8_WEAP_STATIC_WEB, PD8_STEALTH_LULLABY,
		"12-15 Radioactives + 12-15 Corrosives",
		"Static Lullaby Gun & Coil, +1 Void-Glass"
	},
	{
		"THE ORZ (ALPHA EPHEMERIS)",
		PD15_KNOW_ORZ, ORZ_DEFINED, -1, -1,
		PD8_STEALTH_NULL_SKIN, 0,
		"1 Spore-Amber + 10 Exotics",
		"Orz Fold-Skin Hull (-3 Echo), +8 Exotics"
	},
	{
		"ARCHITECTS (ALPHA PAVONIS)",
		PD15_KNOW_CHMMR, CHMMR_DEFINED, -1, -1,
		PD8_WEAP_CHMMR_LANCE, PD8_UTIL_AMBER_CORE,
		"15 Exotics + 10 Rad. / 1 Lattice Fil.",
		"+1 Lattice Fil., Prism Ray & Amber Core"
	},
	{
		"MAGISTRATE VERO (UNDERTOW)",
		PD15_KNOW_UNDERTOW, YEHAT_DEFINED, -1, -1,
		PD8_WEAP_ABYSSAL_MAW, 0,
		"1 Bell-Bronze + 1 Void-Glass",
		"Abyssal Rift Cannon (8-Way), +1 Kit"
	},
	{
		"VAEL-ORR (AMBER SANCTUARY)",
		PD15_KNOW_PRECURSOR, -1, -1, -1,
		PD8_UTIL_AMBER_CORE, 0,
		"Parley Below / 1 Lattice Filament",
		"Amber Zero-Point Core, +2 Hull-Patch Kits"
	},
	{
		"TRADER KRELL (MELNORME)",
		PD15_KNOW_MELNORME, MELNORME1_DEFINED, -1, -1,
		0, 0,
		"Buys Surplus Glass, Amber, Bronze, Fil.",
		"+140..+240 Guild Credits (13 Tech Tiers)"
	}
};

static const PD21_SchematicCatalogRow g_pd21_schematic_catalog[PD21_FTECH_TOTAL] =
{
	{
		PD8_STEALTH_BAFFLE,
		"LEAD-MESH BAFFLE",
		"Stealth & Acoustic Dampening Bay",
		"-2 Hull Echo + Faraday Sensor Shield",
		PD15_KNOW_SYREEN, SYREEN_DEFINED,
		"Chief Vance: 15 Base + 10 Rare Earths",
		0u, -1, NULL
	},
	{
		PD8_UTIL_ORE_COMPRESS,
		"BULK COMPRESS HOLD",
		"Heavy Cargo & Inline Refinery Bay",
		"+1000 kT Hold + Inline Mineral Refinery",
		PD15_KNOW_KESH, THRADD_DEFINED,
		"Capt. Rask: 30 Base / Salvage Pact",
		PD15_KNOW_DRUUGE, DRUUGE_DEFINED,
		"Factor Krag: 25 Base + 15 Radioactives"
	},
	{
		PD8_UTIL_BIO_CRYO,
		"XENOBIOLOGY CRYO-POD",
		"Crew & Bio-Preservation Module",
		"+75 Crew Pod + Bio Hazard Protection",
		PD15_KNOW_SUPOX, SUPOX_DEFINED,
		"Mycelids (Cunning): 15 Noble + 15 Corr.",
		PD15_KNOW_HOLLOWED, ZOQFOT_DEFINED,
		"Elder Mara: 15 Noble + 10 Radioactives"
	},
	{
		PD8_WEAP_STATIC_WEB,
		"STATIC LULLABY GUN",
		"Acoustic Suppression Weapon Bay",
		"Low-Echo Arc Cannon (-1 Echo)",
		PD15_KNOW_UMGAH, UMGAH_DEFINED,
		"Null-Nine: 12 Rad. + 12 Corr. / Jammer",
		PD15_KNOW_EXILES, ILWRATH_DEFINED,
		"Master Vex: 1 Bell-Bronze + 10 Rare"
	},
	{
		PD8_STEALTH_LULLABY,
		"STATIC LULLABY COIL",
		"Deep-Hush Acoustic Stealth Bay",
		"-3 Hull Echo White-Noise Emitter",
		PD15_KNOW_UMGAH, UMGAH_DEFINED,
		"Null-Nine: 15 Rad. + 15 Corrosives",
		PD15_KNOW_EXILES, ILWRATH_DEFINED,
		"Master Vex: 1 Bell-Bronze + 10 Rare"
	},
	{
		PD8_SPEC_PHASE_CLOAK,
		"LULLABY CLOAK FIELD",
		"Phase-Inverted Cloaking Module",
		"-2 Hull Echo + Active Phase Cloak",
		PD15_KNOW_EXILES, ILWRATH_DEFINED,
		"Master Vex: 1 Bell-Bronze + 10 Precious",
		PD15_KNOW_UTWIG, UTWIG_DEFINED,
		"Cantor Sola: Reconcile Two-Bells Wave"
	},
	{
		PD8_WEAP_ECHO_BEAM,
		"RIFT HARMONIC BEAM",
		"Harmonic Lance Weapon Module",
		"Long-Range Counter-Phase Hitscan Beam",
		PD15_KNOW_UTWIG, UTWIG_DEFINED,
		"Cantor Sola: 20 Precious + 15 Rare",
		0u, -1, NULL
	},
	{
		PD8_STEALTH_NULL_SKIN,
		"ORZ FOLD-SKIN HULL",
		"Heavy-Space Folding Armor Bay",
		"-3 Hull Echo + Lateral Thruster Boost",
		PD15_KNOW_ORZ, ORZ_DEFINED,
		"The Orz: 1 Spore-Amber + 10 Exotics",
		0u, -1, NULL
	},
	{
		PD8_WEAP_CHMMR_LANCE,
		"LATTICE PRISM RAY",
		"Precursor Crystal Lance Weapon",
		"High-Output Prismatic Heavy Laser",
		PD15_KNOW_CHMMR, CHMMR_DEFINED,
		"Architects: 1 Lattice Fil. + 12 Exotics",
		0u, -1, NULL
	},
	{
		PD8_UTIL_AMBER_CORE,
		"AMBER ZERO-POINT CORE",
		"Precursor Reactor & Refinery Core",
		"2x Battery Regen + Full Drift Refinery",
		PD15_KNOW_PRECURSOR, -1,
		"Archon Vael-Orr (Under-Space Parley)",
		PD15_KNOW_CHMMR, CHMMR_DEFINED,
		"Architects: 1 Filament + 1 Spore-Amber"
	},
	{
		PD8_WEAP_ABYSSAL_MAW,
		"ABYSSAL RIFT CANNON",
		"Heavy Under-Space Superweapon",
		"8-Way Abyssal Plasma Burst Ordnance",
		PD15_KNOW_UNDERTOW, YEHAT_DEFINED,
		"Magistrate Vero: 1 Bronze + 1 Void-Glass",
		PD15_KNOW_DRUUGE, DRUUGE_DEFINED,
		"Factor Krag: 2 Void-Glass + 15 Rad."
	}
};

int
PD21_GetJournalTradeRowCount (void)
{
	return (int)(sizeof (g_pd21_journal_rows) / sizeof (g_pd21_journal_rows[0]));
}

const PD21_JournalTradeRow *
PD21_GetJournalTradeRow (int idx)
{
	if (idx < 0 || idx >= PD21_GetJournalTradeRowCount ())
		return NULL;
	return &g_pd21_journal_rows[idx];
}

int
PD21_GetSchematicCatalogCount (void)
{
	return PD21_FTECH_TOTAL;
}

const PD21_SchematicCatalogRow *
PD21_GetSchematicCatalogRow (int idx)
{
	if (idx < 0 || idx >= PD21_FTECH_TOTAL)
		return NULL;
	return &g_pd21_schematic_catalog[idx];
}

static void
pd21_append_known_buyer (char *dst, size_t dstSz, int *count,
		unsigned int knowBit, const char *shortTag)
{
	size_t curLen;
	if (!dst || dstSz == 0 || !shortTag)
		return;
	if (knowBit != 0u && !PD15_HasKnowledge (knowBit))
		return;
	curLen = strlen (dst);
	if (*count > 0)
	{
		if (curLen + 1 + strlen (shortTag) + 1 >= dstSz)
			return;
		snprintf (dst + curLen, dstSz - curLen, "/%s", shortTag);
	}
	else
	{
		if (curLen + strlen (shortTag) + 1 >= dstSz)
			return;
		snprintf (dst + curLen, dstSz - curLen, "%s", shortTag);
	}
	++(*count);
}

void
PD21_FormatCommodityBuyers (PD21_CommodityId com, char *outBuf, size_t outSz)
{
	char buyers[40] = "";
	int n = 0;

	if (!outBuf || outSz == 0)
		return;

	switch (com)
	{
		case PD21_COM_VOID_GLASS:
			pd21_append_known_buyer (buyers, sizeof buyers, &n, PD15_KNOW_ARILOU, "LALEEL");
			pd21_append_known_buyer (buyers, sizeof buyers, &n, PD15_KNOW_SYREEN, "VANCE");
			pd21_append_known_buyer (buyers, sizeof buyers, &n, PD15_KNOW_DRUUGE, "KRAG");
			pd21_append_known_buyer (buyers, sizeof buyers, &n, PD15_KNOW_UNDERTOW, "VERO");
			pd21_append_known_buyer (buyers, sizeof buyers, &n, PD15_KNOW_MELNORME, "KRELL");
			if (n > 0)
				snprintf (outBuf, outSz, "VOID-GLASS: %.23s (MAP:B)", buyers);
			else
				snprintf (outBuf, outSz, "VOID-GLASS: BARTER (STARMAP:B)");
			break;
		case PD21_COM_SPORE_AMBER:
			pd21_append_known_buyer (buyers, sizeof buyers, &n, PD15_KNOW_ORZ, "ORZ");
			pd21_append_known_buyer (buyers, sizeof buyers, &n, PD15_KNOW_HOLLOWED, "MARA");
			pd21_append_known_buyer (buyers, sizeof buyers, &n, PD15_KNOW_CHMMR, "ARCH");
			pd21_append_known_buyer (buyers, sizeof buyers, &n, PD15_KNOW_MELNORME, "KRELL");
			if (n > 0)
				snprintf (outBuf, outSz, "SPORE-AMBER: %.22s (MAP:B)", buyers);
			else
				snprintf (outBuf, outSz, "SPORE-AMBER: BARTER (STARMAP:B)");
			break;
		case PD21_COM_BELL_BRONZE:
			pd21_append_known_buyer (buyers, sizeof buyers, &n, PD15_KNOW_EXILES, "VEX");
			pd21_append_known_buyer (buyers, sizeof buyers, &n, PD15_KNOW_UNDERTOW, "VERO");
			pd21_append_known_buyer (buyers, sizeof buyers, &n, PD15_KNOW_MELNORME, "KRELL");
			if (n > 0)
				snprintf (outBuf, outSz, "BELL-BRONZE: %.22s (MAP:B)", buyers);
			else
				snprintf (outBuf, outSz, "BELL-BRONZE: BARTER (STARMAP:B)");
			break;
		case PD21_COM_LATTICE_FILAMENT:
			pd21_append_known_buyer (buyers, sizeof buyers, &n, PD15_KNOW_ARILOU, "LALEEL(2 BAYS)");
			pd21_append_known_buyer (buyers, sizeof buyers, &n, PD15_KNOW_CHMMR, "ARCH");
			pd21_append_known_buyer (buyers, sizeof buyers, &n, PD15_KNOW_PRECURSOR, "VAEL-ORR");
			pd21_append_known_buyer (buyers, sizeof buyers, &n, PD15_KNOW_MELNORME, "KRELL");
			if (n > 0)
				snprintf (outBuf, outSz, "FILAMENT: %.25s (MAP:B)", buyers);
			else
				snprintf (outBuf, outSz, "FILAMENT: LALEEL / BARTER (MAP:B)");
			break;
		default:
			snprintf (outBuf, outSz, "DRIFT COMMODITY (STARMAP:B LEDGER)");
			break;
	}
}
