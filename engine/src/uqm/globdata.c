//Copyright Paul Reiche, Fred Ford. 1992-2002

/*
 *  This program is free software; you can redistribute it and/or modify
 *  it under the terms of the GNU General Public License as published by
 *  the Free Software Foundation; either version 2 of the License, or
 *  (at your option) any later version.
 *
 *  This program is distributed in the hope that it will be useful,
 *  but WITHOUT ANY WARRANTY; without even the implied warranty of
 *  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 *  GNU General Public License for more details.
 *
 *  You should have received a copy of the GNU General Public License
 *  along with this program; if not, write to the Free Software
 *  Foundation, Inc., 59 Temple Place - Suite 330, Boston, MA 02111-1307, USA.
 */

#include "globdata.h"

#include "coderes.h"
#include "controls.h"
#include "encount.h"
#include "sis.h"
#include "starmap.h"
#include "master.h"
#include "setup.h"
#include "units.h"
#include "hyper.h"
#include "resinst.h"
#include "nameref.h"
#include "build.h"
#include "state.h"
#include "grpinfo.h"
#include "gamestr.h"
#include "libs/scriptlib.h"
#include "libs/log.h"
#include "options.h"
#include <assert.h>
#include <stdlib.h>
#include "uqmdebug.h"
#include "planets/lander.h"
#include "comm.h"
#include "gameopt.h"
#include "sounds.h"
#include "libs/reslib.h"
#include "pd5_testbridge.h"
#include "pd8_modules.h"
#include "pd15_world_depth.h"
#include "pd21_barter.h"

#include <time.h>//required to use 'srand(time(NULL))'

#define OOPS_ALL 0 // Set a plot ID to stamp it to all empty starsystems
static void CreateRadar (void);
extern void PushBackStillness (SIZE amount);

CONTEXT RadarContext;
FRAME PlayFrame;

GLOBDATA GlobData;


// Pre: 0 <= bits <= 32
// This function is necessary because expressions such as '(1 << bits) - 1'
// or '~(~0 << bits)' may shift by 32 bits, which is undefined (for 32 bits
// integers). This is not a hypothetical issue; 'uint8_t numBits = 32;
// printf("%u\n", (1 << numBits));' will return 1 on x86 when compiled with
// gcc (4.4.3).
static inline DWORD
bitmask32 (BYTE bits)
{
	return (bits >= 32) ? 0xffffffff : ((1U << bits) - 1);
}

// Pre: 0 <= bits <= 32
// This function is necessary because shifting by 32 bits is undefined (for
// 32 bits integers). This is not a hypothetical issue; 'uint8_t numBits =
// 32; printf("%u\n", (1 << numBits));' will return 1 on x86 when compiled
// with gcc (4.4.3).
static inline DWORD
shl32 (DWORD value, BYTE shift)
{
	return (shift >= 32) ? 0 : (value << shift);
}

// Returns the total number of bits which are needed to store a game state
// according to 'bm'.
size_t
totalBitsForGameState (const GameStateBitMap *bm, int rev)
{
	size_t totalBits = 0;
	const GameStateBitMap *bmPtr;

	for (bmPtr = bm; bmPtr; bmPtr++)
	{
		if (bmPtr->name != NULL)
			totalBits += bmPtr->numBits;
		else if (bmPtr->numBits == 0)
			break;
		else if (rev >= 0 && bmPtr->numBits > rev)
			break;
	}

	return totalBits;
}

// Returns the game state revision number that requires the specified
// number of 'bytes' according to 'bm', or -1 if no match
int
getGameStateRevByBytes (const GameStateBitMap *bm, int bytes)
{
	int rev = 0;
	size_t totalBits = 0;
	const GameStateBitMap *bmPtr;

	for (bmPtr = bm; bmPtr; bmPtr++)
	{
		if (bmPtr->name != NULL)
			totalBits += bmPtr->numBits;
		else if (bmPtr->numBits == 0)
			break;
		else if ((int)((totalBits + 7) >> 3) >= bytes)
			break;
		else
			rev = bmPtr->numBits;
	}

	if ((int)((totalBits + 7) >> 3) != bytes)
		rev = -1;

	return rev;
}

// Write 'valueBitCount' bits from 'value' into the buffer pointed to
// by '*bufPtrPtr'.
// '*restBitsPtr' is used to store the bits in which do not make up
// a byte yet. The number of bits stored is kept in '*restBitCount'.
static inline void
serialiseBits (BYTE **bufPtrPtr, DWORD *restBitsPtr, size_t *restBitCount,
		BYTE value, size_t valueBitCount)
{
	BYTE valueBitMask;

	assert (*restBitCount < 8);
	assert (valueBitCount <= 8);

	valueBitMask = (1 << valueBitCount) - 1;

	// Add the bits from 'value' to the working 'buffer' (*restBits).
	*restBitsPtr |= (value & valueBitMask) << *restBitCount;
	*restBitCount += valueBitCount;

	// Write out restBits (possibly partialy), if we have enough bits to
	// make a byte.
	if (*restBitCount >= 8)
	{
		**bufPtrPtr = *restBitsPtr & 0xff;
		*restBitsPtr >>= 8;
		(*bufPtrPtr)++;
		*restBitCount -= 8;
	}
}

// Serialise the current game state into a newly allocated buffer,
// according to the GameStateBitMap 'bm'.
// Only the (integer) values from 'bm' are saved, in the specified order.
// This function fills in '*buf' with the newly allocated buffer, and
// '*numBytes' with its size. The caller becomes the owner of '*buf' and
// is responsible for freeing it.
BOOLEAN
serialiseGameState (const GameStateBitMap *bm, BYTE **buf,
		size_t *numBytes)
{
	size_t totalBits;
	size_t totalBytes;
	const GameStateBitMap *bmPtr;
	BYTE *result;
	BYTE *bufPtr;

	DWORD restBits = 0;
			// Bits which have not yet been stored because they did not
			// form an entire byte.
	size_t restBitCount = 0;

	// Determine the total number of bits/bytes required.
	totalBits = totalBitsForGameState (bm, -1);
	totalBytes = (totalBits + 7) / 8;

	// Allocate memory for the serialised data.
	result = HMalloc (totalBytes);
	if (result == NULL)
		return FALSE;

	bufPtr = result;
	for (bmPtr = bm; bmPtr; bmPtr++)
	{
		if (bmPtr->name != NULL)
		{
			DWORD value = getGameStateUint (bmPtr->name);
			BYTE numBits = bmPtr->numBits;

#ifdef STATE_DEBUG
			log_add (log_Debug, "Saving: GameState[\'%s\'] = %u",
					bmPtr->name, value);
#endif  /* STATE_DEBUG */

			if (value > bitmask32(numBits))
			{
				log_add (log_Error, "Warning: serialiseGameState(): the "
						"value of the property '%s' (%u) does not fit in "
						"the reserved number of bits (%d).",
						bmPtr->name, value, numBits);
			}

			// Store multi-byte values with the least significant byte 1st.
			while (numBits >= 8)
			{
				serialiseBits (&bufPtr, &restBits, &restBitCount,
						value & 0xff, 8);
				value >>= 8;
				numBits -= 8;
			}
			if (numBits > 0)
				serialiseBits (&bufPtr, &restBits, &restBitCount, value,
						numBits);
		}
		else if (bmPtr->numBits == 0)
			break;
	}

	// Pad the end up to a byte.
	if (restBitCount > 0)
		serialiseBits (&bufPtr, &restBits, &restBitCount, 0,
				8 - restBitCount);

	*buf = result;
	*numBytes = totalBytes;
	return TRUE;
}

// Read 'numBits' bits from '*bytePtr', starting at the bit offset
// '*bitPtr'. The result is returned.
// '*bitPtr' and '*bytePtr' are updated by this function.
static inline DWORD
deserialiseBits (const BYTE **bytePtr, BYTE *bitPtr, size_t numBits)
{
	assert (*bitPtr < 8);
	assert (numBits <= 8);

	if (numBits <= (size_t) (8 - *bitPtr))
	{
		// Can get the entire value from one byte.
		// We want bits *bitPtr through (excluding) *bitPtr+numBits
		DWORD result =
				((*bytePtr)[0] >> *bitPtr) & bitmask32((BYTE)numBits);

		// Update the pointers.
		if (numBits == (size_t) (8 - *bitPtr))
		{
			// The entire (rest of the) byte is read. Go to the next byte.
			(*bytePtr)++;
			*bitPtr = 0;
		}
		else
		{
			// There are still unread bits in the byte.
			*bitPtr += (BYTE)numBits;
		}
		return result;
	}
	else
	{
		// The result comes from two bytes.
		// We get the *bitPtr most significant bits from [0], as the least
		// significant bits of the result, and the (numBits - *bitPtr)
		// least significant bits from [1], as the most significant bits of
		// the result.
		DWORD result = (((*bytePtr)[0] >> *bitPtr)
				| ((*bytePtr)[1] << (8 - *bitPtr))) &
				bitmask32((BYTE)numBits);
		(*bytePtr)++;
		*bitPtr += (BYTE)numBits - 8;
		return result;
	}
}

// Deserialise the current game state from the bit array in 'buf', which
// has size 'numBytes', according to the GameStateBitMap 'bm'.
BOOLEAN
deserialiseGameState (const GameStateBitMap *bm,
		const BYTE *buf, size_t numBytes, int rev)
{
	size_t totalBits;
	const GameStateBitMap *bmPtr;

	const BYTE *bytePtr = buf;
	BYTE bitPtr = 0;
			// Number of bits already processed from the byte pointed at by
			// bytePtr.
	BOOLEAN matchRev = TRUE;

	// Sanity check: determine the number of bits required, and check
	// whether 'numBytes' is large enough.
	totalBits = totalBitsForGameState (bm, rev);
	if (numBytes * 8 < totalBits)
	{
		log_add (log_Error, "Warning: deserialiseGameState(): Corrupt "
				"save game: state: less bytes available than expected.");
		return FALSE;
	}

	for (bmPtr = bm; bmPtr; bmPtr++)
	{
		if (bmPtr->name != NULL)
		{
			DWORD value = 0;
			BYTE numBits = bmPtr->numBits;
			BYTE bitsLeft = numBits;

			if (matchRev)
			{
				// Multi-byte values are stored with the least significant
				// byte first.
				while (bitsLeft >= 8)
				{
					DWORD bits = deserialiseBits (&bytePtr, &bitPtr, 8);
					value |= shl32 (bits, numBits - bitsLeft);
					bitsLeft -= 8;
				}
				if (bitsLeft > 0)
				{
					value |= shl32 (
							deserialiseBits (&bytePtr, &bitPtr, bitsLeft),
							numBits - bitsLeft);
				}
	
#ifdef STATE_DEBUG
				log_add (log_Debug, "Loading: GameState[\'%s\'] = %u",
						bmPtr->name, value);
#endif  /* STATE_DEBUG */
			}

			setGameStateUint (bmPtr->name, value);
		}
		else if (bmPtr->numBits == 0)
			break;
		else if (bmPtr->numBits > rev)
			matchRev = FALSE;
	}
#ifdef STATE_DEBUG
	fflush (stderr);
#endif  /* STATE_DEBUG */

	return TRUE;
}

static void
CreateRadar (void)
{
	if (RadarContext == 0)
	{
		RECT r;
		CONTEXT OldContext;

		RadarContext = CreateContext ("RadarContext");
		OldContext = SetContext (RadarContext);
		SetContextFGFrame (Screen);
		r.corner.x = RADAR_X;
		r.corner.y = RADAR_Y;
		r.extent.width = RADAR_WIDTH;
		r.extent.height = RADAR_HEIGHT;
		SetContextClipRect (&r);
		SetContext (OldContext);
	}
}

BOOLEAN
LoadSC2Data (void)
{
	if (FlagStatFrame == 0)
	{
		FlagStatFrame = CaptureDrawable (
				LoadGraphic (FLAGSTAT_MASK_PMAP_ANIM));
		if (FlagStatFrame == NULL)
			return FALSE;

		MiscDataFrame = CaptureDrawable (
				LoadGraphic (MISCDATA_MASK_PMAP_ANIM));
		if (MiscDataFrame == NULL)
			return FALSE;

		visitedStarsFrame = CaptureDrawable (
				LoadGraphic (VISITED_STARS_ANIM));
		if (visitedStarsFrame == NULL)
			return FALSE;

		FontGradFrame = CaptureDrawable (
				LoadGraphic (FONTGRAD_PMAP_ANIM));
	}

	CreateRadar ();

	if (inHQSpace())
	{
		GLOBAL (ShipStamp.origin.x) =
				GLOBAL (ShipStamp.origin.y) = -1;
	}

	return TRUE;
}

static void
copyFleetInfo (FLEET_INFO *dst, SHIP_INFO *src, FLEET_STUFF *fleet)
{
	// other leading fields are irrelevant
	dst->crew_level = src->crew_level;
	dst->max_crew = src->max_crew;
	dst->max_energy = src->max_energy;

	dst->shipIdStr = src->idStr;
	dst->race_strings = src->race_strings;
	dst->icons = src->icons;
	dst->melee_icon = src->melee_icon;

	dst->actual_strength = fleet->strength;
	dst->known_loc = fleet->known_loc;
}

void
LoadFleetInfo (void)
{ 		/* Yehat Rebels and Ur-Quan probe */
	COUNT num_ships = LAST_MELEE_ID - ARILOU_ID + 1 + 2;
	InitQueue (&GLOBAL (avail_race_q), num_ships, sizeof (FLEET_INFO));
	SPECIES_ID ship_ref = ARILOU_ID - 1;
	for (int i = 0; i < num_ships; ++i)
	{
		HFLEETINFO hFleet;
		FLEET_INFO *FleetPtr;

		if (i < num_ships - 2)
			ship_ref++;
		else if (i == num_ships - 2)
			ship_ref = YEHAT_ID;
		else  /* (i == num_ships - 1) */
			ship_ref = UR_QUAN_PROBE_ID;

		hFleet = AllocLink (&GLOBAL (avail_race_q));
		if (!hFleet)
			continue;
		FleetPtr = LockFleetInfo (&GLOBAL (avail_race_q), hFleet);
		FleetPtr->SpeciesID = ship_ref;

		if (i < num_ships - 1)
		{
			HMASTERSHIP hMasterShip;
			MASTER_SHIP_INFO *MasterPtr;

			hMasterShip = FindMasterShip (ship_ref);
			MasterPtr = LockMasterShip (&master_q, hMasterShip);
			// Grab a copy of loaded icons and strings (not owned)
			copyFleetInfo (FleetPtr, &MasterPtr->ShipInfo,
					&MasterPtr->Fleet);
			UnlockMasterShip (&master_q, hMasterShip);
			// If the game is seeded, move the fleet to starting position
			SeedFleet (FleetPtr, plot_map);
			// Rebel special case
			if (i == YEHAT_REBEL_SHIP)
				FleetPtr->actual_strength = 0;

			/* Beyond the Pale Door: Purge all classic SC2 races outside our
			 * curated 10-faction Pale Drift cast so zero stray SC2 aliens appear
			 * in HyperSpace OR on their old homeworlds (allied_state = DEAD_GUY). */
			switch (i)
			{
				case SHOFIXTI_SHIP:
				case YEHAT_REBEL_SHIP:
				case PKUNK_SHIP:
				case VUX_SHIP:
				case MYCON_SHIP:
				case CHENJESU_SHIP:
				case MMRNMHRM_SHIP:
				case ANDROSYNTH_SHIP:
					FleetPtr->actual_strength = 0;
					FleetPtr->allied_state = DEAD_GUY;
					break;
				case ZOQFOTPIK_SHIP: /* v0.32: The Hollowed (Theta Lanthorn Fifth-Lamp Refuge) */
					FleetPtr->actual_strength = 95;
					FleetPtr->allied_state = GOOD_GUY;
					break;
				case THRADDASH_SHIP: /* v0.32: Kesh Salvage Clans (Epsilon Shifting Raider Sphere) */
					FleetPtr->actual_strength = 175;
					FleetPtr->allied_state = BAD_GUY;
					break;
				case ILWRATH_SHIP: /* v0.32: Bellwrights' Exiles (Epsilon Silverwing Cloaked Sphere) */
					FleetPtr->actual_strength = 180;
					FleetPtr->allied_state = BAD_GUY;
					break;
				case YEHAT_SHIP: /* v0.32: The Undertow Court (Under-Space Arbiter Galleons) */
					FleetPtr->actual_strength = 0;
					FleetPtr->allied_state = BAD_GUY;
					break;
				case SLYLANDRO_SHIP: /* Pale Drift 11.2: Runaway Drift Relay Hunter-Drones */
					FleetPtr->actual_strength = INFINITE_RADIUS;
					FleetPtr->allied_state = BAD_GUY;
					break;
				case UMGAH_SHIP: /* Static Cult Raiders: wide frontier raiding zone */
					FleetPtr->actual_strength = 185;
					FleetPtr->allied_state = BAD_GUY;
					break;
				case DRUUGE_SHIP: /* Korrak Syndicate Claim-Jumpers */
					FleetPtr->actual_strength = 190;
					FleetPtr->allied_state = BAD_GUY;
					break;
				case BLACK_URQUAN_SHIP: /* The Stillness Void-Shards: expanding Still Zone */
					FleetPtr->actual_strength = 290;
					FleetPtr->allied_state = BAD_GUY;
					break;
				case URQUAN_SHIP: /* The Iron Penitents */
					FleetPtr->actual_strength = 265;
					FleetPtr->allied_state = BAD_GUY;
					break;
				case CHMMR_SHIP: /* Lattice Architects */
					FleetPtr->actual_strength = 140;
					FleetPtr->allied_state = BAD_GUY;
					break;
				default:
					FleetPtr->allied_state = BAD_GUY;
					break;
			}
		}
		else
		{
			// Ur-Quan probe (unused in Pale Door)
			RACE_DESC *RDPtr = load_ship (FleetPtr->SpeciesID,
					FALSE);
			if (RDPtr)
			{	// Grab a copy of loaded icons and strings
				copyFleetInfo (FleetPtr, &RDPtr->ship_info,
						&RDPtr->fleet);
				// avail_race_q owns these resources now
				free_ship (RDPtr, FALSE, FALSE);
			}
			FleetPtr->actual_strength = 0;
			FleetPtr->allied_state = DEAD_GUY;
		}

		FleetPtr->known_strength = 0;
		FleetPtr->loc = FleetPtr->known_loc;
		FleetPtr->growth = 0;
		FleetPtr->growth_fract = (i == BLACK_URQUAN_SHIP) ? 12 : 0;
		FleetPtr->growth_err_term = 255 >> 1;
		FleetPtr->days_left = 0;
		FleetPtr->func_index = ~0;
		FleetPtr->can_build = FALSE;
		if (optUnlockShips && i < LAST_MELEE_ID)
			FleetPtr->can_build = TRUE;

		UnlockFleetInfo (&GLOBAL (avail_race_q), hFleet);
		PutQueue (&GLOBAL (avail_race_q), hFleet);
	}
}

BOOLEAN
InitGameStructures (void)
{
	COUNT i;

	InitGlobData ();
	PD15_ResetSessionCounters ();
	/* Beyond the Pale Door: always lock deterministic Seed 215908 (OPTVAL_STAR)
	 * so Lantern always spawns at (503.9 : 37.3) matching the Star Atlas across
	 * every browser, build, and difficulty (never overridden by stale megamod.cfg
	 * or Hard-mode random seed). */
	optSeedType = OPTVAL_STAR;
	optCustomSeed = 215908;
	SET_GAME_STATE (SEED_TYPE, optSeedType);
	GLOBAL_SIS (Difficulty) = optDifficulty;
	GLOBAL_SIS (Extended) = optExtended;
	GLOBAL_SIS (Nomad) = optNomad;
	GLOBAL_SIS (Seed) = optCustomSeed;
	GLOBAL_SIS (ShipSeed) = (optShipSeed ? 1 : 0);
#ifdef DEBUG_STARSEED
	fprintf (stderr, "Starting a NEW game with seed type %d, %s\n",
			optSeedType,
			(optSeedType == 0) ? "Default Game Mode (no seeding)" :
			(optSeedType == 1) ? "Seed Planets (SysGenRNG only)" :
			(optSeedType == 2) ? "MRQ (Melnorme, Rainbow, and Quasispace)" :
			(optSeedType == 3) ? "Seed Plot (Starseed)" : "UNKNOWN");
#endif
	// During NEW game we want to time more aggressively and reseed
	// if it takes too long to create a map with a seed.
	// The new seed will be saved to SIS and optCustomSeed
	// If non-starseed, this will give us a default plot map,
	// so we still need this.
	if (!InitStarseed (TRUE))
		return (FALSE);
	GLOBAL_SIS (Seed) = optCustomSeed;	// In case Starseed rolls the seed

	PlayFrame = CaptureDrawable (LoadGraphic (PLAYMENU_ANIM));

	// Load ships based on current seed settings
	ReloadMasterShipList (NULL);
	LoadFleetInfo ();

	InitSISContexts ();
	LoadSC2Data ();

	InitPlanetInfo ();
	InitGroupInfo (TRUE);

	GLOBAL (glob_flags) = NUM_READ_SPEEDS >> 1;
	
	GLOBAL (ElementWorth[COMMON]) = 1;
	GLOBAL_SIS (ElementAmounts[COMMON]) = 0;
	GLOBAL (ElementWorth[CORROSIVE]) = 1;
	GLOBAL_SIS (ElementAmounts[CORROSIVE]) = 0;
	GLOBAL (ElementWorth[BASE_METAL]) = 2;
	GLOBAL_SIS (ElementAmounts[BASE_METAL]) = 0;
	GLOBAL (ElementWorth[NOBLE]) = 2;
	GLOBAL_SIS (ElementAmounts[NOBLE]) = 0;
	GLOBAL (ElementWorth[RARE_EARTH]) = 3;
	GLOBAL_SIS (ElementAmounts[RARE_EARTH]) = 0;
	GLOBAL (ElementWorth[PRECIOUS]) = 4;
	GLOBAL_SIS (ElementAmounts[PRECIOUS]) = 0;
	GLOBAL (ElementWorth[RADIOACTIVE]) = 5;
	GLOBAL_SIS (ElementAmounts[RADIOACTIVE]) = 0;
	GLOBAL (ElementWorth[EXOTIC]) = 10;
	GLOBAL_SIS (ElementAmounts[EXOTIC]) = 0;

	switch (DIFFICULTY)
	{
		int i;
		case EASY:
			for (i = 0; i < NUM_ELEMENT_CATEGORIES; i++) {
				GLOBAL (ElementWorth[i]) = (GLOBAL (ElementWorth[i]) * 3 + 1) / 2;
			}
			break;
		case HARD:
			GLOBAL (ElementWorth[EXOTIC]) = 8;
			SET_GAME_STATE (CREW_PURCHASED0, LOBYTE (100));
			SET_GAME_STATE (CREW_PURCHASED1, HIBYTE (100));
			break;
	}

	for (i = 0; i < NUM_DRIVE_SLOTS; ++i)
		GLOBAL_SIS (DriveSlots[i]) = EMPTY_SLOT + 0;
	GLOBAL_SIS (DriveSlots[4]) =
			GLOBAL_SIS (DriveSlots[5]) =
			GLOBAL_SIS (DriveSlots[6]) =
			GLOBAL_SIS (DriveSlots[7]) = FUSION_THRUSTER;
	for (i = 0; i < NUM_JET_SLOTS; ++i)
		GLOBAL_SIS (JetSlots[i]) = EMPTY_SLOT + 1;
	GLOBAL_SIS (JetSlots[0]) =
			GLOBAL_SIS (JetSlots[1]) =
			GLOBAL_SIS (JetSlots[6]) =
			GLOBAL_SIS (JetSlots[7]) = TURNING_JETS;
	for (i = 0; i < NUM_MODULE_SLOTS; ++i)
		GLOBAL_SIS (ModuleSlots[i]) = EMPTY_SLOT + 2;
	GLOBAL_SIS (ModuleSlots[15]) = GUN_WEAPON;
	GLOBAL_SIS (ModuleSlots[2]) = CREW_POD;
	GLOBAL_SIS (CrewEnlisted) = CREW_POD_CAPACITY;
	GLOBAL_SIS (ModuleSlots[8]) = STORAGE_BAY;
	GLOBAL_SIS (ModuleSlots[1]) = FUEL_TANK;
	GLOBAL_SIS (FuelOnBoard) = 50 * FUEL_TANK_SCALE;
	/* Pale Drift v0.28.1: Crossing the Pale Door rift scorched 11 of 12 empty
	 * internal bays, leaving only 1 intact spare bay (slot 14). Each damaged
	 * bay can be repaired at The Lantern Outfit dock for 1,500 RU. */
	PD16_SET_DAMAGED_SLOTS (PD16_DEFAULT_DAMAGED_SLOTS);

	/* Initial Pale Drift debris survey sample recovered across the Pale Door:
	 * lets players test Caretaker Laleel's Lantern mineral offload or the
	 * shipboard Cargo Fuel Refinery right from minute 1. */
	GLOBAL_SIS (ElementAmounts[COMMON]) = 5;
	GLOBAL_SIS (ElementAmounts[PRECIOUS]) = 5;
	GLOBAL_SIS (ElementAmounts[RADIOACTIVE]) = 5;
	GLOBAL_SIS (TotalElementMass) = 15;

	/* Beyond the Pale Door: skip vanilla Sol tutorial gates AND start with the
	 * Arilou Pale Door Key (QuasiSpace Portal Spawner) already mounted on Vanguard! */
	SET_GAME_STATE (PROBE_MESSAGE_DELIVERED, 1);
	SET_GAME_STATE (RADIOACTIVES_PROVIDED, 1);
	SET_GAME_STATE (MOONBASE_DESTROYED, 1);
	SET_GAME_STATE (ARILOU_VISITS, 0);
	SET_GAME_STATE (PORTAL_SPAWNER, 1);
	SET_GAME_STATE (PORTAL_SPAWNER_ON_SHIP, 1);
	/* Pale Drift 11.2: Activate Runaway Relay Hunter-Drones across deep Drift space */
	SET_GAME_STATE (SLYLANDRO_MULTIPLIER, 1);

	loadGameCheats ();
	pd5_test_init ();

	InitQueue (&GLOBAL (stowed_ship_q),
			MAX_STOWED_SHIPS, sizeof (SHIP_FRAGMENT));
	InitQueue (&GLOBAL (built_ship_q),
			MAX_BUILT_SHIPS, sizeof (SHIP_FRAGMENT));
	InitQueue (&GLOBAL (npc_built_ship_q), MAX_SHIPS_PER_SIDE,
			sizeof (SHIP_FRAGMENT));
	InitQueue (&GLOBAL (ip_group_q), MAX_BATTLE_GROUPS,
			sizeof (IP_GROUP));
	InitQueue (&GLOBAL (encounter_q), MAX_ENCOUNTERS, sizeof (ENCOUNTER));

	GLOBAL (CurrentActivity) = IN_INTERPLANETARY | START_INTERPLANETARY;

	GLOBAL_SIS (ResUnits) = IF_EASY(500, 800);
	GLOBAL (CrewCost) = 3;
	GLOBAL (FuelCost) = FUEL_COST_RU;
	GLOBAL (ModuleCost[PLANET_LANDER]) = 500 / MODULE_COST_SCALE;
	GLOBAL (ModuleCost[FUSION_THRUSTER]) = 500 / MODULE_COST_SCALE;
	GLOBAL (ModuleCost[TURNING_JETS]) = 500 / MODULE_COST_SCALE;
	GLOBAL (ModuleCost[CREW_POD]) = 2000 / MODULE_COST_SCALE;
	GLOBAL (ModuleCost[STORAGE_BAY]) = 750 / MODULE_COST_SCALE;
	GLOBAL (ModuleCost[FUEL_TANK]) = 500 / MODULE_COST_SCALE;
	GLOBAL (ModuleCost[DYNAMO_UNIT]) = 2000 / MODULE_COST_SCALE;
	GLOBAL (ModuleCost[GUN_WEAPON]) = 2000 / MODULE_COST_SCALE;
	/* Pale Drift 10.0: Start on basic Lantern salvage; earn exotic tech by trading with Trader Krell! */

	GLOBAL_SIS (NumLanders) = 2;

	utf8StringCopy (GLOBAL_SIS (ShipName),
			sizeof (GLOBAL_SIS (ShipName)),
			"Vindicator");
	utf8StringCopy (GLOBAL_SIS (CommanderName),
			sizeof (GLOBAL_SIS (CommanderName)),
			"Reyes");

	/* Start allied with the Arilou Watchers (2 Arilou Skiff escorts) */
	SetRaceAllied (ARILOU_SHIP, TRUE);
	AddEscortShips (ARILOU_SHIP, 2);

	/* Pale Drift 11.1: Uncharted Frontier — zero alien territory circles appear
	 * on the starmap at expedition start. Each species' sphere reveals naturally
	 * via StartSphereTracking() only after you actually encounter them or learn
	 * of their borders! */

	GLOBAL_SIS (log_x) = UNIVERSE_TO_LOGX (plot_map[SOL_DEFINED].star_pt.x);
	GLOBAL_SIS (log_y) = UNIVERSE_TO_LOGY (plot_map[SOL_DEFINED].star_pt.y);
	CurStarDescPtr = 0;
	GLOBAL (autopilot.x) = ~0;
	GLOBAL (autopilot.y) = ~0;

	/* Beyond the Pale Door 5.0: Static Cultist Hijack Jammer starts active at Beta Orionis */
	SET_GAME_STATE (UMGAH_ZOMBIE_BLOBBIES, 1);

	/* Beyond the Pale Door 5.0: Native Chapter Select (Acts 1-5) via cheats.cfg */
	if (res_IsInteger ("cheat.paleDoorChapter"))
	{
		int chap = res_GetInteger ("cheat.paleDoorChapter");
		int k;
		if (chap >= 2 && chap <= 5)
		{
			log_add (log_Info, "Pale Door 5.0: Initializing Chapter %d preset", chap);
			SET_GAME_STATE (STARBASE_AVAILABLE, 1);
			SET_GAME_STATE (STARBASE_VISITS, 1);

			/* Stage Trader Krell Tech Blueprints cleanly across Chapters 2..5 */
			GLOBAL (ModuleCost[BLASTER_WEAPON]) = 4000 / MODULE_COST_SCALE;
			SET_GAME_STATE (IMPROVED_LANDER_SPEED, 1);
			GLOBAL (ModuleCost[ANTIMISSILE_DEFENSE]) = 4000 / MODULE_COST_SCALE;
			if (chap >= 3)
			{
				GLOBAL (ModuleCost[HIGHEFF_FUELSYS]) = 1000 / MODULE_COST_SCALE;
				GLOBAL (ModuleCost[TRACKING_SYSTEM]) = 5000 / MODULE_COST_SCALE;
				SET_GAME_STATE (IMPROVED_LANDER_CARGO, 1);
				SET_GAME_STATE (IMPROVED_LANDER_SHOT, 1);
				SET_GAME_STATE (LANDER_SHIELDS,
						(1 << BIOLOGICAL_DISASTER) | (1 << EARTHQUAKE_DISASTER));
			}
			if (chap >= 4)
			{
				PD8_UnlockAllKrellTech ();
				PD21_UnlockAllFactionTech ();
			}

			if (chap == 2)
			{
				/* Ch 2: The Siphon Conspiracy — arrive at Korrak Furnace with Carrier Log to confront Krag! */
				for (k = 2; k < 8; ++k) GLOBAL_SIS (DriveSlots[k]) = FUSION_THRUSTER;
				for (k = 0; k < 6; ++k) GLOBAL_SIS (JetSlots[k]) = TURNING_JETS;
				GLOBAL_SIS (ModuleSlots[1]) = FUEL_TANK;
				GLOBAL_SIS (ModuleSlots[3]) = FUEL_TANK;
				GLOBAL_SIS (ModuleSlots[2]) = CREW_POD;
				GLOBAL_SIS (ModuleSlots[4]) = CREW_POD;
				GLOBAL_SIS (ModuleSlots[8]) = STORAGE_BAY;
				GLOBAL_SIS (ModuleSlots[9]) = STORAGE_BAY;
				GLOBAL_SIS (ModuleSlots[11]) = ANTIMISSILE_DEFENSE; /* Antimatter Bomb Thrower! */
				GLOBAL_SIS (ModuleSlots[12]) = DYNAMO_UNIT;
				GLOBAL_SIS (ModuleSlots[13]) = TRACKING_SYSTEM;
				GLOBAL_SIS (ModuleSlots[14]) = BLASTER_WEAPON;
				GLOBAL_SIS (ModuleSlots[15]) = CANNON_WEAPON;
				GLOBAL_SIS (CrewEnlisted) = CREW_POD_CAPACITY * 2;
				GLOBAL_SIS (FuelOnBoard) = 85 * FUEL_TANK_SCALE;
				GLOBAL_SIS (ResUnits) = 12000;
				GLOBAL_SIS (NumLanders) = 3;
				GLOBAL_SIS (ElementAmounts[COMMON]) = 15;
				GLOBAL_SIS (ElementAmounts[PRECIOUS]) = 15;
				GLOBAL_SIS (ElementAmounts[RADIOACTIVE]) = 10;
				GLOBAL_SIS (TotalElementMass) = 40;

				PD5_SET (PD5_CLUE_RELAY_LOG | PD5_INTERLUDE_1);
				PD5_SetSilenceCount (1);
				SET_GAME_STATE (BURV_BROADCASTERS, 1);
				SET_GAME_STATE (BURV_BROADCASTERS_ON_SHIP, 1);
				StartSphereTracking (DRUUGE_SHIP);
				StartSphereTracking (UMGAH_SHIP);
				StartSphereTracking (SPATHI_SHIP);
				SetRaceAllied (SPATHI_SHIP, TRUE);
				AddEscortShips (SPATHI_SHIP, 2);

				GLOBAL_SIS (log_x) = UNIVERSE_TO_LOGX (plot_map[DRUUGE_DEFINED].star_pt.x);
				GLOBAL_SIS (log_y) = UNIVERSE_TO_LOGY (plot_map[DRUUGE_DEFINED].star_pt.y);
			}
			else if (chap == 3)
			{
				/* Ch 3: The Androsynth Secret & Portal Spawner #2 — arrive at Echo Vault with Fatigue Boxes, Orz Phase Membrane & early Mirror Clues! */
				for (k = 1; k < 8; ++k) GLOBAL_SIS (DriveSlots[k]) = FUSION_THRUSTER;
				for (k = 0; k < 6; ++k) GLOBAL_SIS (JetSlots[k]) = TURNING_JETS;
				GLOBAL_SIS (ModuleSlots[0]) = FUEL_TANK;
				GLOBAL_SIS (ModuleSlots[1]) = FUEL_TANK;
				GLOBAL_SIS (ModuleSlots[2]) = CREW_POD;
				GLOBAL_SIS (ModuleSlots[3]) = CREW_POD;
				GLOBAL_SIS (ModuleSlots[4]) = CREW_POD;
				GLOBAL_SIS (ModuleSlots[8]) = STORAGE_BAY;
				GLOBAL_SIS (ModuleSlots[9]) = STORAGE_BAY;
				GLOBAL_SIS (ModuleSlots[10]) = ANTIMISSILE_DEFENSE; /* Antimatter Bomb Thrower! */
				GLOBAL_SIS (ModuleSlots[11]) = SHIVA_FURNACE;
				GLOBAL_SIS (ModuleSlots[12]) = DYNAMO_UNIT;
				GLOBAL_SIS (ModuleSlots[13]) = TRACKING_SYSTEM;
				GLOBAL_SIS (ModuleSlots[14]) = CANNON_WEAPON;
				GLOBAL_SIS (ModuleSlots[15]) = CANNON_WEAPON;
				GLOBAL_SIS (CrewEnlisted) = CREW_POD_CAPACITY * 3;
				GLOBAL_SIS (FuelOnBoard) = 100 * FUEL_TANK_SCALE;
				GLOBAL_SIS (ResUnits) = 22000;
				GLOBAL_SIS (NumLanders) = 3;

				PD5_SET (PD5_CLUE_RELAY_LOG | PD5_KRAG_BLACKMAIL | PD5_JAMMER_DECODED
						| PD5_FATIGUE_BOX_1 | PD5_FATIGUE_BOX_2 | PD5_FATIGUE_BOX_3
						| PD5_ORZ_PROBE_SILENCED | PD5_PHASE_MEMBRANE
						| PD5_INTERLUDE_1 | PD5_INTERLUDE_2);
				PD8_SET (PD11_MIRROR_CLUE_CLENCH | PD11_MIRROR_CLUE_KRAG | PD8_ORZ_DOUBLE_CAMPER);
				PD15_GrantKnowledge (PD15_KNOW_ARILOU | PD15_KNOW_MELNORME | PD15_KNOW_SPATHI
						| PD15_KNOW_DRUUGE | PD15_KNOW_UTWIG | PD15_KNOW_UMGAH
						| PD15_KNOW_ORZ | PD15_KNOW_SYREEN);
				PD5_SetSilenceCount (2);
				SET_GAME_STATE (UMGAH_ZOMBIE_BLOBBIES, 0);
				SET_GAME_STATE (ULTRON_CONDITION, 4);
				SET_GAME_STATE (UTWIG_HAVE_ULTRON, 1);
				SET_GAME_STATE (UTWIG_BOMB, 1);
				SET_GAME_STATE (UTWIG_BOMB_ON_SHIP, 1);
				SET_GAME_STATE (TAALO_PROTECTOR, 1);
				SET_GAME_STATE (TAALO_PROTECTOR_ON_SHIP, 1);
				SET_GAME_STATE (EGG_CASE0_ON_SHIP, 1);
				SET_GAME_STATE (SYREEN_SHUTTLE, 1);
				SET_GAME_STATE (SYREEN_SHUTTLE_ON_SHIP, 1);
				SET_GAME_STATE (SHIP_VAULT_UNLOCKED, 1);
				SetRaceAllied (UTWIG_SHIP, TRUE);
				SetRaceAllied (SUPOX_SHIP, TRUE);
				SetRaceAllied (ORZ_SHIP, TRUE);
				StartSphereTracking (DRUUGE_SHIP);
				StartSphereTracking (UTWIG_SHIP);
				StartSphereTracking (SUPOX_SHIP);
				StartSphereTracking (ORZ_SHIP);
				StartSphereTracking (SYREEN_SHIP);
				AddEscortShips (UTWIG_SHIP, 2);
				AddEscortShips (SUPOX_SHIP, 2);
				AddEscortShips (ORZ_SHIP, 2);
				PushBackStillness (120);

				GLOBAL_SIS (log_x) = UNIVERSE_TO_LOGX (plot_map[SYREEN_DEFINED].star_pt.x);
				GLOBAL_SIS (log_y) = UNIVERSE_TO_LOGY (plot_map[SYREEN_DEFINED].star_pt.y);
			}
			else if (chap == 4)
			{
				/* Ch 4: Shadow Mirage & First Dive into Under-Space — Stealth-capable hull, 4 Mirror Clues, Taalo/Penitent peace & Cunning freed! */
				for (k = 0; k < NUM_DRIVE_SLOTS; ++k) GLOBAL_SIS (DriveSlots[k]) = FUSION_THRUSTER;
				for (k = 0; k < NUM_JET_SLOTS; ++k) GLOBAL_SIS (JetSlots[k]) = TURNING_JETS;
				GLOBAL_SIS (ModuleSlots[0]) = BOMB_MODULE_4;
				GLOBAL_SIS (ModuleSlots[1]) = BOMB_MODULE_5;
				GLOBAL_SIS (ModuleSlots[2]) = BOMB_MODULE_3;
				GLOBAL_SIS (ModuleSlots[3]) = BOMB_MODULE_1;
				GLOBAL_SIS (ModuleSlots[4]) = BOMB_MODULE_0;
				GLOBAL_SIS (ModuleSlots[5]) = BOMB_MODULE_1;
				GLOBAL_SIS (ModuleSlots[6]) = BOMB_MODULE_3;
				GLOBAL_SIS (ModuleSlots[7]) = BOMB_MODULE_4;
				GLOBAL_SIS (ModuleSlots[8]) = BOMB_MODULE_5;
				GLOBAL_SIS (ModuleSlots[9]) = BOMB_MODULE_2;
				/* Stealth-capable bays (Echo <= 3 with Taalo Stone so calm Mirror parley works naturally) */
				GLOBAL_SIS (ModuleSlots[10]) = HIGHEFF_FUELSYS;
				GLOBAL_SIS (ModuleSlots[11]) = CREW_POD;
				GLOBAL_SIS (ModuleSlots[12]) = PD8_STEALTH_LULLABY;
				GLOBAL_SIS (ModuleSlots[13]) = PD8_STEALTH_BAFFLE;
				GLOBAL_SIS (ModuleSlots[14]) = PD8_WEAP_STATIC_WEB;
				GLOBAL_SIS (ModuleSlots[15]) = PD8_WEAP_PHASE_NEEDLE;
				GLOBAL_SIS (CrewEnlisted) = CREW_POD_CAPACITY;
				GLOBAL_SIS (FuelOnBoard) = 100 * FUEL_TANK_SCALE;
				GLOBAL_SIS (ResUnits) = 38000;
				GLOBAL_SIS (NumLanders) = 4;
				for (k = 0; k < NUM_ELEMENT_CATEGORIES; ++k) GLOBAL_SIS (ElementAmounts[k]) = 0;
				GLOBAL_SIS (TotalElementMass) = 0;

				PD5_SET (PD5_CLUE_RELAY_LOG | PD5_KRAG_BLACKMAIL | PD5_JAMMER_DECODED
						| PD5_FATIGUE_BOX_1 | PD5_FATIGUE_BOX_2 | PD5_FATIGUE_BOX_3
						| PD5_ORZ_PROBE_SILENCED | PD5_PHASE_MEMBRANE | PD5_ABYSSAL_SIPHON
						| PD5_BEACON_1_TUNED | PD5_BEACON_2_TUNED
						| PD5_INTERLUDE_1 | PD5_INTERLUDE_2 | PD5_INTERLUDE_3);
				PD8_SET (PD8_DETECTIVE_SYNTHESIS | PD8_ORZ_DOUBLE_CAMPER
						| PD11_MIRROR_CLUE_CLENCH | PD11_MIRROR_CLUE_KRAG
						| PD11_MIRROR_CLUE_VESHARI | PD11_MIRROR_CLUE_LANDER
						| PD11_TAALO_MET | PD11_TAALO_URQUAN_HEALED);
				PD14_SET (PD14_MYCELID_FREED | ((DWORD)PD14_RESCUE_TAALO << PD14_MYCELID_METHOD_SHIFT));
				PD15_GrantKnowledge (PD15_KNOW_ARILOU | PD15_KNOW_MELNORME | PD15_KNOW_SPATHI
						| PD15_KNOW_DRUUGE | PD15_KNOW_UTWIG | PD15_KNOW_SUPOX
						| PD15_KNOW_UMGAH | PD15_KNOW_CHMMR | PD15_KNOW_SYREEN
						| PD15_KNOW_URQUAN | PD15_KNOW_KOHRAH | PD15_KNOW_ORZ
						| PD15_KNOW_TAALO | PD15_KNOW_MIRROR);
				PD5_SetSilenceCount (3);
				SET_GAME_STATE (UMGAH_ZOMBIE_BLOBBIES, 0);
				SET_GAME_STATE (ULTRON_CONDITION, 4);
				SET_GAME_STATE (UTWIG_HAVE_ULTRON, 1);
				SET_GAME_STATE (UTWIG_BOMB, 1);
				SET_GAME_STATE (UTWIG_BOMB_ON_SHIP, 0);
				SET_GAME_STATE (CHMMR_EMERGING, 1);
				SET_GAME_STATE (CHMMR_BOMB_STATE, 3);
				SET_GAME_STATE (SUN_DEVICE, 1);
				SET_GAME_STATE (SUN_DEVICE_ON_SHIP, 1); /* Portal Spawner #2: Abyssal Siphon! */
				SET_GAME_STATE (PORTAL_KEY, 1);
				SET_GAME_STATE (PORTAL_KEY_ON_SHIP, 1);
				SET_GAME_STATE (TAALO_PROTECTOR, 1);
				SET_GAME_STATE (TAALO_PROTECTOR_ON_SHIP, 1);
				SET_GAME_STATE (SHIP_VAULT_UNLOCKED, 1);
				SET_GAME_STATE (AWARE_OF_SAMATRA, 1);
				SetRaceAllied (CHMMR_SHIP, TRUE);
				SetRaceAllied (UTWIG_SHIP, TRUE);
				SetRaceAllied (SUPOX_SHIP, TRUE);
				SetRaceAllied (SYREEN_SHIP, TRUE);
				SetRaceAllied (ORZ_SHIP, TRUE);
				SetRaceAllied (URQUAN_SHIP, TRUE);
				AddEscortShips (CHMMR_SHIP, 2);
				AddEscortShips (UTWIG_SHIP, 2);
				AddEscortShips (SUPOX_SHIP, 2);
				AddEscortShips (SYREEN_SHIP, 2);
				AddEscortShips (ORZ_SHIP, 2);
				StartSphereTracking (DRUUGE_SHIP);
				StartSphereTracking (UTWIG_SHIP);
				StartSphereTracking (SUPOX_SHIP);
				StartSphereTracking (ORZ_SHIP);
				StartSphereTracking (SYREEN_SHIP);
				StartSphereTracking (URQUAN_SHIP);
				StartSphereTracking (BLACK_URQUAN_SHIP);
				StartSphereTracking (CHMMR_SHIP);
				PushBackStillness (240);

				GLOBAL_SIS (log_x) = UNIVERSE_TO_LOGX (plot_map[SAMATRA_DEFINED].star_pt.x);
				GLOBAL_SIS (log_y) = UNIVERSE_TO_LOGY (plot_map[SAMATRA_DEFINED].star_pt.y);
			}
			else if (chap == 5)
			{
				/* Ch 5: Heart of Under-Space — spawns DIRECTLY INSIDE UNDER-SPACE ("BELOW") with
				 * all 5 Mirror Clues, Taalo-Ur-Quan Reunion, Mirror Wingman, Archon Vael-Orr,
				 * Cunning freed, and ALL 4 EARNED ENDINGS genuinely unlocked (mask == 0xF)!
				 * 2 of 3 Abyssal Tethers already shattered; Tether Gamma south at (500.0 : 390.0),
				 * True Threshold Heart north at (500.0 : 615.0)! */
				for (k = 0; k < NUM_DRIVE_SLOTS; ++k) GLOBAL_SIS (DriveSlots[k]) = FUSION_THRUSTER;
				for (k = 0; k < NUM_JET_SLOTS; ++k) GLOBAL_SIS (JetSlots[k]) = TURNING_JETS;
				/* Exact Chmmr Fused Harmonic Core layout (slots 0..9) */
				GLOBAL_SIS (ModuleSlots[0]) = BOMB_MODULE_4;
				GLOBAL_SIS (ModuleSlots[1]) = BOMB_MODULE_5;
				GLOBAL_SIS (ModuleSlots[2]) = BOMB_MODULE_3;
				GLOBAL_SIS (ModuleSlots[3]) = BOMB_MODULE_1;
				GLOBAL_SIS (ModuleSlots[4]) = BOMB_MODULE_0;
				GLOBAL_SIS (ModuleSlots[5]) = BOMB_MODULE_1;
				GLOBAL_SIS (ModuleSlots[6]) = BOMB_MODULE_3;
				GLOBAL_SIS (ModuleSlots[7]) = BOMB_MODULE_4;
				GLOBAL_SIS (ModuleSlots[8]) = BOMB_MODULE_5;
				GLOBAL_SIS (ModuleSlots[9]) = BOMB_MODULE_2;
				/* High-end endgame Pale Drift combat bays (slots 10..15) */
				GLOBAL_SIS (ModuleSlots[10]) = HIGHEFF_FUELSYS;
				GLOBAL_SIS (ModuleSlots[11]) = CREW_POD;
				GLOBAL_SIS (ModuleSlots[12]) = ANTIMISSILE_DEFENSE; /* Antimatter Bomb Thrower! */
				GLOBAL_SIS (ModuleSlots[13]) = SHIVA_FURNACE;       /* Veshari Resonance Core! */
				GLOBAL_SIS (ModuleSlots[14]) = TRACKING_SYSTEM;
				GLOBAL_SIS (ModuleSlots[15]) = CANNON_WEAPON;       /* Hellfire Plasma Cannon! */
				GLOBAL_SIS (CrewEnlisted) = CREW_POD_CAPACITY;
				GLOBAL_SIS (FuelOnBoard) = 100 * FUEL_TANK_SCALE;
				GLOBAL_SIS (ResUnits) = 50000;
				GLOBAL_SIS (NumLanders) = 4;
				for (k = 0; k < NUM_ELEMENT_CATEGORIES; ++k) GLOBAL_SIS (ElementAmounts[k]) = 0;
				GLOBAL_SIS (TotalElementMass) = 0;

				PD5_SET (PD5_IN_UNDERSPACE | PD5_CLUE_RELAY_LOG | PD5_KRAG_BLACKMAIL | PD5_JAMMER_DECODED
						| PD5_FATIGUE_BOX_1 | PD5_FATIGUE_BOX_2 | PD5_FATIGUE_BOX_3
						| PD5_ORZ_PROBE_SILENCED | PD5_PHASE_MEMBRANE | PD5_ABYSSAL_SIPHON
						| PD5_BEACON_1_TUNED | PD5_BEACON_2_TUNED | PD5_SHADOW_SPIRE_SEEN
						| PD5_TETHER_ALPHA_BROKEN | PD5_TETHER_BETA_BROKEN
						| PD5_INTERLUDE_1 | PD5_INTERLUDE_2 | PD5_INTERLUDE_3 | PD5_INTERLUDE_4);
				PD8_SET (PD8_KRELL_RELIC | PD8_LALEEL_RELIC_SHOWN | PD8_MIRROR_CALM_TALK
						| PD8_ORZ_DOUBLE_CAMPER | PD8_DETECTIVE_SYNTHESIS
						| PD11_MIRROR_CLUE_CLENCH | PD11_MIRROR_CLUE_KRAG
						| PD11_MIRROR_CLUE_VESHARI | PD11_MIRROR_CLUE_LANDER
						| PD11_MIRROR_CLUE_KRELL | PD11_MIRROR_ALLIED
						| PD11_TAALO_MET | PD11_TAALO_URQUAN_HEALED | PD11_PRECURSOR_MET);
				PD14_SET (PD14_MYCELID_FREED | ((DWORD)PD14_RESCUE_TAALO << PD14_MYCELID_METHOD_SHIFT));
				PD15_GrantKnowledge (0x7FFFFu);
				PD5_SetSilenceCount (3);
				SET_GAME_STATE (UMGAH_ZOMBIE_BLOBBIES, 0);
				SET_GAME_STATE (ULTRON_CONDITION, 4);
				SET_GAME_STATE (UTWIG_HAVE_ULTRON, 1);
				SET_GAME_STATE (UTWIG_BOMB, 1);
				SET_GAME_STATE (UTWIG_BOMB_ON_SHIP, 0);
				SET_GAME_STATE (CHMMR_EMERGING, 1);
				SET_GAME_STATE (CHMMR_BOMB_STATE, 3);
				SET_GAME_STATE (SUN_DEVICE, 1);
				SET_GAME_STATE (SUN_DEVICE_ON_SHIP, 1); /* Portal Spawner #2: Abyssal Siphon */
				SET_GAME_STATE (PORTAL_KEY, 1);
				SET_GAME_STATE (PORTAL_KEY_ON_SHIP, 1);
				SET_GAME_STATE (TAALO_PROTECTOR, 1);
				SET_GAME_STATE (TAALO_PROTECTOR_ON_SHIP, 1);
				SET_GAME_STATE (TALKING_PET, 1);
				SET_GAME_STATE (TALKING_PET_ON_SHIP, 1);
				SET_GAME_STATE (AWARE_OF_SAMATRA, 1);
				SET_GAME_STATE (SHIP_VAULT_UNLOCKED, 1);
				SET_GAME_STATE (ARILOU_SPACE_SIDE, 3);

				SetRaceAllied (CHMMR_SHIP, TRUE);
				SetRaceAllied (UTWIG_SHIP, TRUE);
				SetRaceAllied (SUPOX_SHIP, TRUE);
				SetRaceAllied (SYREEN_SHIP, TRUE);
				SetRaceAllied (ORZ_SHIP, TRUE);
				SetRaceAllied (URQUAN_SHIP, TRUE);
				AddEscortShips (CHMMR_SHIP, 2);
				AddEscortShips (UTWIG_SHIP, 2);
				AddEscortShips (SYREEN_SHIP, 2);
				AddEscortShips (ORZ_SHIP, 2);
				AddEscortShips (SUPOX_SHIP, 2);
				AddEscortShips (URQUAN_SHIP, 2);
				StartSphereTracking (DRUUGE_SHIP);
				StartSphereTracking (UTWIG_SHIP);
				StartSphereTracking (SUPOX_SHIP);
				StartSphereTracking (ORZ_SHIP);
				StartSphereTracking (SYREEN_SHIP);
				StartSphereTracking (URQUAN_SHIP);
				StartSphereTracking (BLACK_URQUAN_SHIP);
				StartSphereTracking (CHMMR_SHIP);
				PushBackStillness (340);

				/* Spawn directly inside Under-Space near Return Rift (500.0 : 482.0)! */
				GLOBAL (CurrentActivity) = MAKE_WORD (IN_HYPERSPACE, 0);
				GLOBAL_SIS (log_x) = UNIVERSE_TO_LOGX (5000);
				GLOBAL_SIS (log_y) = UNIVERSE_TO_LOGY (4820);
				GLOBAL (ShipStamp.origin.x) = 5000;
				GLOBAL (ShipStamp.origin.y) = 4820;
			}

			/* Clear rift-damaged flags on any bay already fitted in Chapter 2-3
			 * presets (and clear all damaged bays in late-game Chapters 4-5). */
			if (chap >= 4)
			{
				PD16_SET_DAMAGED_SLOTS (0u);
			}
			else
			{
				DWORD dmg = PD16_GET_DAMAGED_SLOTS ();
				for (k = 0; k < NUM_MODULE_SLOTS; ++k)
				{
					if (!IS_EMPTY_SLOT_ID (GLOBAL_SIS (ModuleSlots[k])))
						dmg &= ~(1u << k);
				}
				PD16_SET_DAMAGED_SLOTS (dmg);
			}
		}
	}

	ZeroLastLoc ();
	ZeroAdvancedAutoPilot ();
	ZeroAdvancedQuasiPilot ();

	return (TRUE);
}

void
PushBackStillness (SIZE amount)
{
	HFLEETINFO hStill;
	FLEET_INFO *StillPtr;

	hStill = GetStarShipFromIndex (&GLOBAL (avail_race_q), BLACK_URQUAN_SHIP);
	if (!hStill)
		return;
	StillPtr = LockFleetInfo (&GLOBAL (avail_race_q), hStill);
	if (StillPtr->actual_strength > 90)
	{
		SIZE next = (SIZE)StillPtr->actual_strength - amount;
		if (next < 90)
			next = 90;
		StillPtr->actual_strength = (COUNT)next;
		if (StillPtr->known_strength > 0)
			StillPtr->known_strength = StillPtr->actual_strength;
		if (StillPtr->growth_fract > 4)
			StillPtr->growth_fract = (StillPtr->growth_fract > 6)
					? (StillPtr->growth_fract - 2) : 4;
	}
	UnlockFleetInfo (&GLOBAL (avail_race_q), hStill);
}

/* =========================================================================
 * Pale Drift 7.0: Moral Clock ("Drifting Silence") & Sa-Matra Echo
 * ========================================================================= */

static int g_pd5_frontier_indices[PD5_MAX_SILENCE_STARS];
static BOOLEAN g_pd5_frontier_ready = FALSE;
static char g_pd5_last_echo_reaction[128] = "";

static void
ensure_frontier_stars_built (void)
{
	POINT anchor;
	DWORD bestDist[PD5_MAX_SILENCE_STARS];
	int i, j;

	if (g_pd5_frontier_ready)
		return;

	anchor = plot_map[SAMATRA_DEFINED].star_pt;
	if (anchor.x == 0 && anchor.y == 0)
	{
		anchor.x = 1425;
		anchor.y = 5404;
	}

	for (i = 0; i < PD5_MAX_SILENCE_STARS; ++i)
	{
		g_pd5_frontier_indices[i] = -1;
		bestDist[i] = (DWORD)~0;
	}

	/* Pick 12 minor non-plot (Index == 0) stars near the Stillness Frontier
	 * so no plot/quest star is ever dimmed, while frontier starlight visibly
	 * decays into static across the starmap as milestones/QS jumps accrue. */
	for (i = 0; i < NUM_SOLAR_SYSTEMS; ++i)
	{
		const STAR_DESC *sd = &star_array[i];
		long dx, dy;
		DWORD d2;
		int slot = -1;

		if (sd->Index != 0)
			continue;
		if (sd->star_pt.x > MAX_X_UNIVERSE || sd->star_pt.y > MAX_Y_UNIVERSE)
			continue;

		dx = (long)sd->star_pt.x - (long)anchor.x;
		dy = (long)sd->star_pt.y - (long)anchor.y;
		d2 = (DWORD)(dx * dx + dy * dy);

		for (j = 0; j < PD5_MAX_SILENCE_STARS; ++j)
		{
			if (d2 < bestDist[j])
			{
				slot = j;
				break;
			}
		}
		if (slot >= 0)
		{
			for (j = PD5_MAX_SILENCE_STARS - 1; j > slot; --j)
			{
				bestDist[j] = bestDist[j - 1];
				g_pd5_frontier_indices[j] = g_pd5_frontier_indices[j - 1];
			}
			bestDist[slot] = d2;
			g_pd5_frontier_indices[slot] = i;
		}
	}

	g_pd5_frontier_ready = TRUE;
}

int
PD5_GetSilenceCount (void)
{
	int c = (int)((GET_GAME_STATE (RESERVED) & PD5_SILENCE_MASK) >> PD5_SILENCE_SHIFT);
	if (c > PD5_MAX_SILENCE_STARS)
		c = PD5_MAX_SILENCE_STARS;
	return c;
}

void
PD5_SetSilenceCount (int count)
{
	DWORD cur;
	if (count < 0)
		count = 0;
	if (count > PD5_MAX_SILENCE_STARS)
		count = PD5_MAX_SILENCE_STARS;
	cur = GET_GAME_STATE (RESERVED) & ~PD5_SILENCE_MASK;
	SET_GAME_STATE (RESERVED, cur | (((DWORD)count & 0xFu) << PD5_SILENCE_SHIFT));
}

void
PD5_AdvanceSilence (int delta, const char *reason)
{
	int prev, next;
	if (delta <= 0)
		return;
	prev = PD5_GetSilenceCount ();
	next = prev + delta;
	if (next > PD5_MAX_SILENCE_STARS)
		next = PD5_MAX_SILENCE_STARS;
	if (next != prev)
	{
		PD5_SetSilenceCount (next);
		log_add (log_Info, "Pale Drift 7.0: Drifting Silence %d -> %d/%d (%s)",
				prev, next, PD5_MAX_SILENCE_STARS, reason ? reason : "event");
	}
}

BOOLEAN
PD5_OnRiftJumpSilenceCheck (BOOLEAN isUnderSpace)
{
	DWORD cur;
	int echo, addStrain, strain;

	/* First Under-Space plunge is already counted once by Interlude V */
	if (isUnderSpace && !PD5_HAS (PD5_INTERLUDE_5))
		return FALSE;

	/* Pale Drift v0.26: Echo-Weighted Moral Clock!
	 * Threshold = 8 rift strain points per dimmed frontier star:
	 *   Ghost Stealth (Echo <= 1): QS +1 every 2nd jump (1/16), US +1 (1/8 plunges)
	 *   Stealth Hull  (Echo 2..3): QS +1 (1/8 jumps), US +2 (1/4 plunges)
	 *   Balanced Hull (Echo 4..5): QS +2 (1/4 jumps), US +4 (1/2 plunges)
	 *   Loud Dread    (Echo >= 6): QS +4 (1/2 jumps), US +8 (every plunge!) */
	echo = PD5_GetEchoLevel ();
	if (isUnderSpace)
		addStrain = (echo <= 1) ? 1 : (echo <= 3 ? 2 : (echo <= 5 ? 4 : 8));
	else if (echo <= 1)
	{
		if (PD14_HAS (PD14_GHOST_STRAIN_TOGGLE))
		{
			PD14_CLR (PD14_GHOST_STRAIN_TOGGLE);
			addStrain = 1;
		}
		else
		{
			PD14_SET (PD14_GHOST_STRAIN_TOGGLE);
			addStrain = 0;
		}
	}
	else
		addStrain = (echo <= 3 ? 1 : (echo <= 5 ? 2 : 4));

	if (addStrain <= 0)
		return FALSE;

	cur = GET_GAME_STATE (PD13_FLAGS);
	strain = (int)((cur & PD13_RIFT_STRAIN_MASK) >> PD13_RIFT_STRAIN_SHIFT) + addStrain;
	if (strain >= 8)
	{
		strain -= 8;
		if (strain > 15)
			strain = 15;
		SET_GAME_STATE (PD13_FLAGS,
				(cur & ~PD13_RIFT_STRAIN_MASK) | (((DWORD)strain & 0xFu) << PD13_RIFT_STRAIN_SHIFT));
		PD5_AdvanceSilence (1, isUnderSpace ? "underspace_echo_strain" : "quasispace_echo_strain");
		return TRUE;
	}
	SET_GAME_STATE (PD13_FLAGS,
			(cur & ~PD13_RIFT_STRAIN_MASK) | (((DWORD)strain & 0xFu) << PD13_RIFT_STRAIN_SHIFT));
	return FALSE;
}

int
PD8_GetStaticStarSlot (const STAR_DESC *sd)
{
	int count, i, idx;
	if (!sd || sd->Index != 0)
		return -1;
	count = PD5_GetSilenceCount ();
	if (count <= 0)
		return -1;
	ensure_frontier_stars_built ();
	idx = (int)(sd - star_array);
	if (idx < 0 || idx >= NUM_SOLAR_SYSTEMS)
		return -1;
	for (i = 0; i < count && i < PD5_MAX_SILENCE_STARS; ++i)
	{
		if (g_pd5_frontier_indices[i] == idx)
			return i;
	}
	return -1;
}

BOOLEAN
PD5_IsReservedFrontierStar (const STAR_DESC *sd)
{
	int i, idx;
	if (!sd || sd->Index != 0)
		return FALSE;
	ensure_frontier_stars_built ();
	idx = (int)(sd - star_array);
	if (idx < 0 || idx >= NUM_SOLAR_SYSTEMS)
		return FALSE;
	for (i = 0; i < PD5_MAX_SILENCE_STARS; ++i)
	{
		if (g_pd5_frontier_indices[i] == idx)
			return TRUE;
	}
	return FALSE;
}

BOOLEAN
PD14_IsHushedHomeworld (const STAR_DESC *sd)
{
	return (sd && sd->Index == SUPOX_DEFINED && !PD14_HAS (PD14_MYCELID_FREED))
			? TRUE : FALSE;
}

BOOLEAN
PD5_IsStarDimmedBySilence (const STAR_DESC *sd)
{
	if (PD14_IsHushedHomeworld (sd))
		return TRUE;
	return (PD8_GetStaticStarSlot (sd) >= 0) ? TRUE : FALSE;
}

const STAR_DESC *
PD5_GetDimmedStar (int slot)
{
	int count = PD5_GetSilenceCount ();
	if (slot < 0 || slot >= count || slot >= PD5_MAX_SILENCE_STARS)
		return NULL;
	ensure_frontier_stars_built ();
	if (g_pd5_frontier_indices[slot] < 0)
		return NULL;
	return &star_array[g_pd5_frontier_indices[slot]];
}

extern int PD9_GetChassisEchoDelta (void);

int
PD5_GetEchoLevel (void)
{
	int echo = 1; /* Base Sa-Matra Precursor keel signature */
	int i, drives = 0, scars;

	for (i = 0; i < NUM_DRIVE_SLOTS; ++i)
	{
		if (GLOBAL_SIS (DriveSlots[i]) == FUSION_THRUSTER)
			++drives;
	}
	if (drives >= 6)
		echo += 1;

	for (i = 0; i < NUM_MODULE_SLOTS; ++i)
	{
		BYTE mod = GLOBAL_SIS (ModuleSlots[i]);
		if (IS_VALID_MODULE (mod))
			echo += (int)PD8_GetModuleEchoDelta (mod);
	}

	echo += PD9_GetChassisEchoDelta ();

	if (PD5_HAS (PD5_ABYSSAL_SIPHON))
		echo += 1;
	if (GET_GAME_STATE (CHMMR_BOMB_STATE) >= 2)
		echo += 1;

	/* Cap raw hardware/device Echo at 10 before applying spiritual/story
	 * harmonics so Taalo Stone (-2), Canopy Blessing (-1), and Chorus
	 * Resonance (-1) visibly calm even maxed-out exotic arsenals. */
	if (echo > 10)
		echo = 10;

	if (PD8_HAS (PD11_TAALO_MET))
		echo -= 2; /* Taalo Resonance Stone dampens Under-Space psychic lock! */
	if (PD14_HAS (PD14_MYCELID_FREED))
		echo -= 1; /* Freeing the Mycelid Chorus of Cunning grants permanent Canopy Blessing (-1 Echo) */
	if (PD13_HasChorusResonance ())
		echo -= 1; /* Mycelid Chorus Resonance (3+ delivered Requiems) calms hull harmonics */
	if (PD16_HAS (PD16_TRAIL4_DELIVERED))
		echo -= 1; /* Hollowed Child's Letters kept in Canopy or Vael-Orr's astrolabe (-1 Echo) */
	if (PD16_GET_FIELD (PD16_HOLLOWED_SHIFT, PD16_HOLLOWED_MASK) == PD16_HOLLOWED_HIDDEN)
		echo -= 1; /* Hollowed quiet-lane chart reduces hull Echo by 1 */
	if (PD14_HAS (PD20_TWO_BELLS_CHORD))
		echo -= 1; /* Two-Bells Standing Wave (Cantor Sola + Exile Master Vex) dampens wake (-1 Echo) */
	scars = PD13_GetStrippedStarsCount ();
	if (scars > 3)
		scars = 3;
	echo += scars; /* Strip-mining dimmed stars leaves permanent +1 Echo hull scars (up to +3) */

	if (echo < 1)
		echo = 1;
	if (echo > 10)
		echo = 10;
	return echo;
}

BOOLEAN
PD8_IsStealthHull (void)
{
	return (PD5_GetEchoLevel () <= 3) ? TRUE : FALSE;
}

int
PD11_GetMirrorClueCount (void)
{
	int n = 0;
	if (PD8_HAS (PD11_MIRROR_CLUE_CLENCH))  ++n;
	if (PD8_HAS (PD11_MIRROR_CLUE_KRAG))    ++n;
	if (PD8_HAS (PD11_MIRROR_CLUE_VESHARI)) ++n;
	if (PD8_HAS (PD11_MIRROR_CLUE_LANDER))  ++n;
	if (PD8_HAS (PD11_MIRROR_CLUE_KRELL))   ++n;
	return n;
}

BOOLEAN
PD11_HasMirrorWingman (void)
{
	return PD8_HAS (PD11_MIRROR_ALLIED) ? TRUE : FALSE;
}

const char *
PD5_OnModuleInstalled (BYTE moduleType)
{
	const char *msg = NULL;
	int echo = PD5_GetEchoLevel ();

	if (PD8_IsExtendedModule (moduleType))
	{
		msg = PD8_GetModuleInstallMsg (moduleType);
	}
	else
	{
		switch (moduleType)
		{
			case CANNON_WEAPON:
				msg = (echo >= 6)
						? "CREW: HELLFIRE RINGS AT SA-MATRA PITCH!"
						: "CREW: HELLFIRE COILS HUMMING LOUD..";
				break;
			case BLASTER_WEAPON:
				msg = "HELM: LANCE SPIKED ECHO -- BELOW HEARD!";
				break;
			case ANTIMISSILE_DEFENSE:
				msg = "LALEEL: LOUD BOMBS WAKE DOWNSTAIRS.";
				break;
			case SHIVA_FURNACE:
				msg = "ENG: RESONANCE CORE HUMS LIKE A FORK!";
				break;
			case DYNAMO_UNIT:
				msg = "LALEEL: EASY ON THE PIPES, CAPTAIN..";
				break;
			case TRACKING_SYSTEM:
				msg = "TAC: PHASE-LOCK PINGED UNDER-SPACE!";
				break;
			case HIGHEFF_FUELSYS:
				msg = "ENG: FUEL HARMONICS LOUDER ON HULL.";
				break;
			default:
				if (echo >= 7)
					msg = "CREW: HULL HUMS AGAIN -- CHECK AIRLOCK";
				break;
		}
	}

	if (msg)
	{
		strncpy (g_pd5_last_echo_reaction, msg, sizeof (g_pd5_last_echo_reaction) - 1);
		g_pd5_last_echo_reaction[sizeof (g_pd5_last_echo_reaction) - 1] = '\0';
		log_add (log_Info, "Pale Drift 8.0: Echo=%d/10 install(%u) -> %s",
				echo, (unsigned)moduleType, msg);
	}
	return msg;
}

const char *
PD5_OnModuleStripped (BYTE moduleType)
{
	int echo = PD5_GetEchoLevel ();
	SBYTE delta = PD8_GetModuleEchoDelta (moduleType);
	const char *msg = NULL;

	if (delta > 0 && echo <= 3)
		msg = "STEALTH HULL ACTIVE: ECHO <= 3 -- BELOW BLIND!";
	else if (delta > 0)
		msg = "ENG: STRIPPED LOUD BAY -- HULL ECHO QUIETER.";
	else if (delta < 0 && echo > 3)
		msg = "TAC: BAFFLE REMOVED -- RIFT ECHO RISING!";

	if (msg)
	{
		strncpy (g_pd5_last_echo_reaction, msg, sizeof (g_pd5_last_echo_reaction) - 1);
		g_pd5_last_echo_reaction[sizeof (g_pd5_last_echo_reaction) - 1] = '\0';
		log_add (log_Info, "Pale Drift 8.0: Echo=%d/10 strip(%u) -> %s",
				echo, (unsigned)moduleType, msg);
	}
	return msg;
}

const char *
PD5_GetLastEchoReaction (void)
{
	return g_pd5_last_echo_reaction;
}

const char *
PD5_CheckHyperSpaceEcho (void)
{
	int echo = PD5_GetEchoLevel ();
	const char *whisper = NULL;

	if (inUnderSpace () && echo <= 3)
	{
		PD8_SET (PD8_STEALTH_RUN_BONUS);
		whisper = "STEALTH HULL: ECHO QUIET -- HUNTERS BLIND";
		strncpy (g_pd5_last_echo_reaction, whisper, sizeof (g_pd5_last_echo_reaction) - 1);
		g_pd5_last_echo_reaction[sizeof (g_pd5_last_echo_reaction) - 1] = '\0';
		return whisper;
	}

	if (echo < 4)
		return NULL;

	if (inUnderSpace ())
		whisper = "..ECHO.. WE HEAR THE PRECURSOR KEEL..";
	else if (echo >= 8)
		whisper = "..STATIC FAILING.. ECHO TOO LOUD..";
	else if (echo >= 6)
		whisper = "..HULL HUMMING SA-MATRA.. CHECK AIRLOCK..";
	else
		whisper = "..FAINT RIFT ECHO ON HULL SENSORS..";

	strncpy (g_pd5_last_echo_reaction, whisper, sizeof (g_pd5_last_echo_reaction) - 1);
	g_pd5_last_echo_reaction[sizeof (g_pd5_last_echo_reaction) - 1] = '\0';
	return whisper;
}

/* =========================================================================
 * Pale Drift 8.0/11.0: Faction-Shaped Finale Epilogues & Playable [STATIC] Stars
 * ========================================================================= */

static char g_pd8_last_phantom_hail[128] = "";

int
PD12_GetUnlockedEndingsMask (void)
{
	int mask = 0;

	/* Krag's Controlled Bleed-Off: earned by reading the Dead Relay audit or dealing with Krag */
	if (PD5_HAS (PD5_CLUE_RELAY_LOG)
			|| PD5_HAS (PD5_KRAG_BLACKMAIL)
			|| PD5_HAS (PD5_KRAG_MERC_DEAL))
		mask |= PD12_END_BIT_KRAG;

	/* Static Cult's Lullaby: earned ONLY by decoding the Beta Shoalstar Jammer peacefully */
	if (PD5_HAS (PD5_JAMMER_DECODED))
		mask |= PD12_END_BIT_STATIC;

	/* The Precursor Accord: earned ONLY by Archon Vael-Orr + 20,000-yr Taalo-Ur-Quan Reunion
	 * + Synchronized Mirror Anchor + Moral Clock restraint (<= 6 dimmed frontier stars) */
	if (PD8_HAS (PD11_PRECURSOR_MET)
			&& PD8_HAS (PD11_TAALO_URQUAN_HEALED)
			&& PD8_HAS (PD11_MIRROR_ALLIED)
			&& PD5_GetSilenceCount () <= 6)
		mask |= PD12_END_BIT_ACCORD;

	/* Caretaker Laleel's Seal: earned by confronting Laleel with the Vindicator Signet
	 * or completing Lore Trail 5's Order 44-Null confession (or fallback if mask == 0). */
	if (PD8_HAS (PD8_LALEEL_RELIC_SHOWN)
			|| PD16_HAS (PD16_TRAIL5_LALEEL)
			|| mask == 0)
		mask |= PD12_END_BIT_LALEEL;

	return mask;
}

int
PD8_GetEndingChoice (void)
{
	if (PD8_HAS (PD11_ENDING_PRECURSOR))
		return PD11_ENDING_PRECURSOR_CHOICE;
	return (int)((GET_GAME_STATE (PD8_FLAGS) & PD8_ENDING_MASK) >> PD8_ENDING_SHIFT);
}

void
PD8_SetEndingChoice (int choice)
{
	DWORD cur;
	if (choice == PD11_ENDING_PRECURSOR_CHOICE)
	{
		cur = GET_GAME_STATE (PD8_FLAGS) & ~PD8_ENDING_MASK;
		SET_GAME_STATE (PD8_FLAGS, cur | PD11_ENDING_PRECURSOR);
		log_add (log_Info, "Pale Drift 11.0: Finale Philosophy set -> 4 (The Precursor Accord)");
		return;
	}
	if (choice < 0 || choice > 3)
		choice = 0;
	cur = GET_GAME_STATE (PD8_FLAGS) & ~(PD8_ENDING_MASK | PD11_ENDING_PRECURSOR);
	SET_GAME_STATE (PD8_FLAGS, cur | (((DWORD)choice & 3u) << PD8_ENDING_SHIFT));
	log_add (log_Info, "Pale Drift 8.0: Finale Philosophy set -> %d", choice);
}

BOOLEAN
PD8_IsStaticStarVisited (int slot)
{
	DWORD mask;
	if (slot < 0 || slot >= PD5_MAX_SILENCE_STARS)
		return FALSE;
	mask = (GET_GAME_STATE (PD8_FLAGS) & PD8_STATIC_VISITED_MASK) >> PD8_STATIC_VISITED_SHIFT;
	return ((mask & (1u << slot)) != 0) ? TRUE : FALSE;
}

void
PD8_MarkStaticStarVisited (int slot)
{
	DWORD cur;
	if (slot < 0 || slot >= PD5_MAX_SILENCE_STARS)
		return;
	cur = GET_GAME_STATE (PD8_FLAGS);
	SET_GAME_STATE (PD8_FLAGS, cur | (1u << (PD8_STATIC_VISITED_SHIFT + slot)));
	log_add (log_Info, "Pale Drift 8.0: Marked [STATIC] star slot %d visited (total=%d)",
			slot, PD8_GetStaticVisitedCount ());
}

int
PD8_GetStaticVisitedCount (void)
{
	DWORD mask = (GET_GAME_STATE (PD8_FLAGS) & PD8_STATIC_VISITED_MASK) >> PD8_STATIC_VISITED_SHIFT;
	int i, n = 0;
	for (i = 0; i < PD5_MAX_SILENCE_STARS; ++i)
	{
		if (mask & (1u << i))
			++n;
	}
	return n;
}

const char *
PD8_GetStaticPhantomHail (int slot)
{
	static const char *const hails[PD5_MAX_SILENCE_STARS] =
	{
		"VINDICATOR: REYES.. THE GAP CLOSED..",
		"VINDICATOR: SA-MATRA STILL RINGING..",
		"VINDICATOR: WHO KNOCKED AIRLOCK 2?",
		"VINDICATOR: LALEEL WELDED IT SHUT..",
		"VINDICATOR: OUR HULL IS IN THE AMBER",
		"VINDICATOR: GO STEALTH AT PLUMBLINE..",
		"VINDICATOR: STATIC WAS A LULLABY..",
		"VINDICATOR: KRAG KEPT VALVES OPEN..",
		"VINDICATOR: BELOW HEARS LOUD HULLS..",
		"VINDICATOR: NOT TWO CAMPERS, ORZ..",
		"VINDICATOR: QUIET THE PRECURSOR CORE",
		"VINDICATOR: ..CARRIER LOST.. SILENCE"
	};
	int idx = slot;
	if (idx < 0)
		idx = 0;
	idx %= PD5_MAX_SILENCE_STARS;
	strncpy (g_pd8_last_phantom_hail, hails[idx], sizeof (g_pd8_last_phantom_hail) - 1);
	g_pd8_last_phantom_hail[sizeof (g_pd8_last_phantom_hail) - 1] = '\0';
	return hails[idx];
}

const char *
PD8_GetLastPhantomHail (void)
{
	return g_pd8_last_phantom_hail;
}

/* ==================== Pale Drift v0.23: Requiems, Silence Tiers, Elders & Mirror Barks ==================== */

static char g_pd13_last_silence_alert[128] = "";
static char g_pd13_last_mirror_bark[160] = "";

int
PD13_GetRequiemsRecorded (void)
{
	return (int)((GET_GAME_STATE (PD13_FLAGS) & PD13_REQUIEMS_MASK) >> PD13_REQUIEMS_SHIFT);
}

int
PD13_GetRequiemsDelivered (void)
{
	return (int)((GET_GAME_STATE (PD13_FLAGS) & PD13_REQUIEMS_DELIV_MASK) >> PD13_REQUIEMS_DELIV_SHIFT);
}

int
PD13_GetRequiemsUndelivered (void)
{
	int rec = PD13_GetRequiemsRecorded ();
	int del = PD13_GetRequiemsDelivered ();
	return (rec > del) ? (rec - del) : 0;
}

int
PD13_GetStrippedStarsCount (void)
{
	return (int)((GET_GAME_STATE (PD13_FLAGS) & PD13_STRIPPED_MASK) >> PD13_STRIPPED_SHIFT);
}

int
PD13_GetRiftStrain (void)
{
	return (int)((GET_GAME_STATE (PD13_FLAGS) & PD13_RIFT_STRAIN_MASK) >> PD13_RIFT_STRAIN_SHIFT);
}

int
PD13_GetSilenceTier (void)
{
	int s = PD5_GetSilenceCount ();
	if (s >= 9)
		return 3;
	if (s >= 6)
		return 2;
	if (s >= 3)
		return 1;
	return 0;
}

const char *
PD13_CheckSilenceTierAlert (void)
{
	int curTier = PD13_GetSilenceTier ();
	DWORD flags = GET_GAME_STATE (PD13_FLAGS);
	int seenTier = (int)((flags & PD13_SILENCE_TIER_MASK) >> PD13_SILENCE_TIER_SHIFT);

	if (curTier <= seenTier)
		return NULL;

	SET_GAME_STATE (PD13_FLAGS,
			(flags & ~PD13_SILENCE_TIER_MASK) | (((DWORD)curTier & 3u) << PD13_SILENCE_TIER_SHIFT));

	if (curTier == 1)
		snprintf (g_pd13_last_silence_alert, sizeof g_pd13_last_silence_alert,
				"SILENCE TIER I: %d STARS DARK! STILLNESS RISES", PD5_GetSilenceCount ());
	else if (curTier == 2)
		snprintf (g_pd13_last_silence_alert, sizeof g_pd13_last_silence_alert,
				"SILENCE TIER II: %d STARS DARK! ACCORD AT RISK", PD5_GetSilenceCount ());
	else
		snprintf (g_pd13_last_silence_alert, sizeof g_pd13_last_silence_alert,
				"SILENCE TIER III: %d STARS DARK! LANTERN DIMS", PD5_GetSilenceCount ());

	log_add (log_Info, "Pale Drift v0.23: %s", g_pd13_last_silence_alert);
	return g_pd13_last_silence_alert;
}

const char *
PD13_GetLastSilenceAlert (void)
{
	return g_pd13_last_silence_alert;
}

static BOOLEAN g_pd14_just_relit_star = FALSE;
static char g_pd14_last_stillness_voice[220] = "";

BOOLEAN
PD13_RecordRequiem (int slot)
{
	DWORD cur;
	int rec;
	if (slot < 0 || slot >= PD5_MAX_SILENCE_STARS || PD8_IsStaticStarVisited (slot))
		return FALSE;
	PD8_MarkStaticStarVisited (slot);
	PD14_SET (1u << (unsigned)slot);
	cur = GET_GAME_STATE (PD13_FLAGS);
	rec = (int)((cur & PD13_REQUIEMS_MASK) >> PD13_REQUIEMS_SHIFT);
	if (rec < PD5_MAX_SILENCE_STARS)
		++rec;
	SET_GAME_STATE (PD13_FLAGS,
			(cur & ~PD13_REQUIEMS_MASK) | (((DWORD)rec & 0xFu) << PD13_REQUIEMS_SHIFT));
	PD21_TryHarvestDimmedStarGlass ();
	log_add (log_Info, "Pale Drift v0.26: Recorded Dimmed-Star Requiem #%d (slot=%d)", rec, slot);
	return TRUE;
}

BOOLEAN
PD13_StripMineStaticStar (int slot)
{
	DWORD cur;
	int stp;
	if (slot < 0 || slot >= PD5_MAX_SILENCE_STARS || PD8_IsStaticStarVisited (slot))
		return FALSE;
	PD8_MarkStaticStarVisited (slot);
	cur = GET_GAME_STATE (PD13_FLAGS);
	stp = (int)((cur & PD13_STRIPPED_MASK) >> PD13_STRIPPED_SHIFT);
	if (stp < PD5_MAX_SILENCE_STARS)
		++stp;
	SET_GAME_STATE (PD13_FLAGS,
			(cur & ~PD13_STRIPPED_MASK) | (((DWORD)stp & 0xFu) << PD13_STRIPPED_SHIFT));
	PD21_TryHarvestDimmedStarGlass ();
	log_add (log_Info, "Pale Drift v0.23: Strip-Mined Dimmed Star #%d (slot=%d, echo=%d)",
			stp, slot, PD5_GetEchoLevel ());
	return TRUE;
}

int
PD13_DeliverRequiemsToChorus (void)
{
	int undeliv = PD13_GetRequiemsUndelivered ();
	DWORD cur;
	int total;
	g_pd14_just_relit_star = FALSE;
	if (undeliv <= 0)
		return 0;
	total = PD13_GetRequiemsDelivered () + undeliv;
	if (total > PD5_MAX_SILENCE_STARS)
		total = PD5_MAX_SILENCE_STARS;
	cur = GET_GAME_STATE (PD13_FLAGS);
	cur = (cur & ~PD13_REQUIEMS_DELIV_MASK) | (((DWORD)total & 0xFu) << PD13_REQUIEMS_DELIV_SHIFT);
	if (total >= 3)
	{
		cur |= PD13_CHORUS_RESONANCE;
		if (!PD14_HAS (PD14_STAR_RELIT))
		{
			int sCount = PD5_GetSilenceCount ();
			PD14_SET (PD14_STAR_RELIT);
			if (sCount > 0)
			{
				PD5_SetSilenceCount (sCount - 1);
				g_pd14_just_relit_star = TRUE;
				log_add (log_Info, "Pale Drift v0.26: 3 Requiems delivered -> RELIT 1 darkened star (%d -> %d)",
						sCount, sCount - 1);
			}
		}
	}
	SET_GAME_STATE (PD13_FLAGS, cur);
	log_add (log_Info, "Pale Drift v0.26: Delivered %d Requiem(s) to Mycelid Chorus (total=%d, resonance=%d, relit=%d)",
			undeliv, total, (total >= 3) ? 1 : 0, g_pd14_just_relit_star ? 1 : 0);
	return undeliv;
}

BOOLEAN
PD13_HasChorusResonance (void)
{
	return PD13_HAS (PD13_CHORUS_RESONANCE) ? TRUE : FALSE;
}

int
PD13_GetEldersChoice (void)
{
	return (int)((GET_GAME_STATE (PD13_FLAGS) & PD13_ELDERS_MASK) >> PD13_ELDERS_SHIFT);
}

void
PD13_SetEldersChoice (int choice)
{
	DWORD cur;
	if (choice < 0 || choice > 2)
		choice = 0;
	cur = GET_GAME_STATE (PD13_FLAGS) & ~PD13_ELDERS_MASK;
	SET_GAME_STATE (PD13_FLAGS, cur | (((DWORD)choice & 3u) << PD13_ELDERS_SHIFT) | PD13_ELDERS_MET);
	log_add (log_Info, "Pale Drift v0.23: Grieving Veshari Elders outcome -> %d", choice);
}

const char *
PD13_TriggerMirrorTetherBark (int tetherIdx)
{
	static const char *const barks[3] =
	{
		"MIRROR %s: LOCKING ON TETHER ALPHA -- DON'T LET THE AMBER GRAB YOU!",
		"MIRROR %s: MATCHING YOUR PHASE ON TETHER BETA -- HIT IT TOGETHER!",
		"MIRROR %s: LAST TETHER DOWN! I'LL HOLD THE ANCHOR GATE AT THE HEART!"
	};
	DWORD cur, bit;
	const char *shipName = (GLOBAL_SIS (ShipName)[0] != '\0') ? GLOBAL_SIS (ShipName) : "Vindicator";

	if (!PD11_HasMirrorWingman () || tetherIdx < 0 || tetherIdx > 2)
		return NULL;
	bit = (1u << (PD13_MIRROR_BARK_SHIFT + (unsigned)tetherIdx));
	cur = GET_GAME_STATE (PD13_FLAGS);
	if (cur & bit)
		return NULL;
	SET_GAME_STATE (PD13_FLAGS, cur | bit);
	snprintf (g_pd13_last_mirror_bark, sizeof g_pd13_last_mirror_bark, barks[tetherIdx], shipName);
	log_add (log_Info, "Pale Drift v0.23: Mirror Wingman bark [Tether %d]: %s", tetherIdx, g_pd13_last_mirror_bark);
	return g_pd13_last_mirror_bark;
}

const char *
PD13_GetLastMirrorBark (void)
{
	return g_pd13_last_mirror_bark;
}

/* ==================== Pale Drift v0.26: Footprints, Requiem Names & Stillness 3/6/9 Voices ==================== */

int
PD14_GetMirrorCluesMask (void)
{
	int m = 0;
	if (PD8_HAS (PD11_MIRROR_CLUE_CLENCH))  m |= (1 << 0);
	if (PD8_HAS (PD11_MIRROR_CLUE_KRAG))    m |= (1 << 1);
	if (PD8_HAS (PD11_MIRROR_CLUE_VESHARI)) m |= (1 << 2);
	if (PD8_HAS (PD11_MIRROR_CLUE_LANDER))  m |= (1 << 3);
	if (PD8_HAS (PD11_MIRROR_CLUE_KRELL))   m |= (1 << 4);
	return m;
}

BOOLEAN
PD14_WasStarRelit (void)
{
	return PD14_HAS (PD14_STAR_RELIT) ? TRUE : FALSE;
}

BOOLEAN
PD14_DidJustRelightStar (void)
{
	return g_pd14_just_relit_star;
}

BOOLEAN
PD14_GetRequiemWorldNameAt (int slot, char *buf, size_t cap)
{
	DWORD mask;
	int starIdx;
	UNICODE sname[64];

	if (!buf || cap == 0)
		return FALSE;
	buf[0] = '\0';
	if (slot < 0 || slot >= PD5_MAX_SILENCE_STARS)
		return FALSE;
	mask = GET_GAME_STATE (PD14_FLAGS) & PD14_REQUIEM_MASK;
	if (!(mask & (1u << (unsigned)slot)))
		return FALSE;
	ensure_frontier_stars_built ();
	starIdx = g_pd5_frontier_indices[slot];
	if (starIdx < 0 || starIdx >= NUM_SOLAR_SYSTEMS)
		return FALSE;
	sname[0] = '\0';
	GetClusterName (&star_array[starIdx], sname);
	if (!sname[0])
		snprintf (buf, cap, "Dimmed Star #%d", slot + 1);
	else
	{
		strncpy (buf, sname, cap - 1);
		buf[cap - 1] = '\0';
	}
	return TRUE;
}

int
PD14_GetRequiemWorldNames (char *buf, size_t cap, int maxNames)
{
	int slot, shown = 0, total = 0;
	char names[PD5_MAX_SILENCE_STARS][48];

	if (!buf || cap == 0)
		return 0;
	buf[0] = '\0';
	if (maxNames <= 0 || maxNames > PD5_MAX_SILENCE_STARS)
		maxNames = PD5_MAX_SILENCE_STARS;

	for (slot = 0; slot < PD5_MAX_SILENCE_STARS; ++slot)
	{
		if (PD14_GetRequiemWorldNameAt (slot, names[total], sizeof (names[total])))
			++total;
	}
	if (total == 0)
		return 0;

	shown = (total > maxNames) ? maxNames : total;
	for (slot = 0; slot < shown; ++slot)
	{
		if (slot > 0)
		{
			const char *sep = (slot == shown - 1 && total == shown) ? " & " : ", ";
			strncat (buf, sep, cap - strlen (buf) - 1);
		}
		strncat (buf, names[slot], cap - strlen (buf) - 1);
	}
	if (total > shown)
	{
		char tail[24];
		snprintf (tail, sizeof tail, " (+%d more)", total - shown);
		strncat (buf, tail, cap - strlen (buf) - 1);
	}
	return total;
}

void
PD14_GetStillnessVoiceLines (int tier, const char **title,
		const char **line1, const char **line2, const char **line3)
{
	if (tier == 1)
	{
		if (title) *title = "STILLNESS TRANSMISSION - 3 STARS DARK";
		if (line1) *line1 = "Three more voices rest, Captain.";
		if (line2) *line2 = "Do you hear how gentle the drift becomes";
		if (line3) *line3 = "when a star finally stops shouting?";
	}
	else if (tier == 2)
	{
		if (title) *title = "STILLNESS TRANSMISSION - 6 STARS DARK";
		if (line1) *line1 = "Six lamps folded into dusk.";
		if (line2) *line2 = "Your engines still burn so loudly --";
		if (line3) *line3 = "yet even your wake is learning our cadence.";
	}
	else
	{
		if (title) *title = "STILLNESS TRANSMISSION - 9 STARS DARK";
		if (line1) *line1 = "Nine choruses stilled; the Lantern flickers.";
		if (line2) *line2 = "Come down to the quiet beneath QuasiSpace";
		if (line3) *line3 = "before the last bright chord breaks.";
	}
}

BOOLEAN
PD14_CheckStillnessVoice (int *outTier)
{
	int s = PD5_GetSilenceCount ();
	int tier = 0;
	DWORD flag = 0;

	if (s >= 9 && !PD14_HAS (PD14_STILLNESS_V3))
	{
		tier = 3;
		flag = PD14_STILLNESS_V3;
	}
	else if (s >= 6 && !PD14_HAS (PD14_STILLNESS_V2))
	{
		tier = 2;
		flag = PD14_STILLNESS_V2;
	}
	else if (s >= 3 && !PD14_HAS (PD14_STILLNESS_V1))
	{
		tier = 1;
		flag = PD14_STILLNESS_V1;
	}

	if (tier == 0)
		return FALSE;

	PD14_SET (flag);
	{
		const char *title = "", *l1 = "", *l2 = "", *l3 = "";
		PD14_GetStillnessVoiceLines (tier, &title, &l1, &l2, &l3);
		snprintf (g_pd14_last_stillness_voice, sizeof g_pd14_last_stillness_voice,
				"%s %s %s", l1, l2, l3);
		log_add (log_Info, "Pale Drift v0.26: %s -> \"%s\"", title, g_pd14_last_stillness_voice);
	}
	if (outTier)
		*outTier = tier;
	return TRUE;
}

const char *
PD14_GetLastStillnessVoice (void)
{
	return g_pd14_last_stillness_voice;
}

void
PD14_ShowStillnessTransmission (int tier)
{
	const char *title = "", *l1 = "", *l2 = "", *l3 = "";
	CONTEXT oldCtx;
	RECT box, inner;
	TEXT t;
	int ticks = 0;

	if (tier < 1 || tier > 3)
		return;
	PD14_GetStillnessVoiceLines (tier, &title, &l1, &l2, &l3);
	DrawSISMessage (title);

	oldCtx = SetContext (SpaceContext);
	BatchGraphics ();

	box.corner.x = RES_SCALE (10);
	box.corner.y = RES_SCALE (44);
	box.extent.width = SIS_SCREEN_WIDTH - RES_SCALE (20);
	box.extent.height = RES_SCALE (110);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x08, 0x05, 0x16, 0xFF));
	DrawFilledRectangle (&box);

	inner = box;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0xA8, 0x55, 0xF7, 0xFF));
	{
		RECT edge;
		edge.corner = inner.corner; edge.extent.width = inner.extent.width; edge.extent.height = RES_SCALE (1);
		DrawFilledRectangle (&edge);
		edge.corner.y = inner.corner.y + inner.extent.height - RES_SCALE (1);
		DrawFilledRectangle (&edge);
		edge.corner = inner.corner; edge.extent.width = RES_SCALE (1); edge.extent.height = inner.extent.height;
		DrawFilledRectangle (&edge);
		edge.corner.x = inner.corner.x + inner.extent.width - RES_SCALE (1);
		DrawFilledRectangle (&edge);
	}

	SetContextFont (TinyFontBold);
	t.align = ALIGN_CENTER;
	t.baseline.x = SIS_SCREEN_WIDTH / 2;
	t.baseline.y = RES_SCALE (60);
	t.pStr = "THE STILLNESS SPEAKS";
	t.CharCount = (COUNT)~0;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0xE9, 0xD5, 0xFF, 0xFF));
	font_DrawText (&t);

	SetContextFont (TinyFont);
	t.baseline.y = RES_SCALE (72);
	t.pStr = (UNICODE *)title;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0xC0, 0x84, 0xFC, 0xFF));
	font_DrawText (&t);

	SetContextForeGroundColor (BUILD_COLOR_RGBA (0xF8, 0xFA, 0xFC, 0xFF));
	t.baseline.y = RES_SCALE (92);
	t.pStr = (UNICODE *)l1;
	font_DrawText (&t);
	t.baseline.y = RES_SCALE (104);
	t.pStr = (UNICODE *)l2;
	font_DrawText (&t);
	t.baseline.y = RES_SCALE (116);
	t.pStr = (UNICODE *)l3;
	font_DrawText (&t);

	t.baseline.y = RES_SCALE (138);
	t.pStr = "PRESS SPACE / ESC TO CONTINUE";
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
	font_DrawText (&t);

	UnbatchGraphics ();

	FlushInput ();
	while (!(GLOBAL (CurrentActivity) & CHECK_ABORT) && ticks < 180)
	{
		UpdateInputState ();
		if (ticks >= 12 && (PulsedInputState.menu[KEY_MENU_SELECT]
				|| PulsedInputState.menu[KEY_MENU_CANCEL]
				|| PulsedInputState.menu[KEY_MENU_SPECIAL]))
			break;
		SleepThread (ONE_SECOND / 20);
		++ticks;
	}
	FlushInput ();
	SetContext (oldCtx);
}

BOOLEAN
PD20_CheckMidgameSurgeAndMirrorBeats (void)
{
	int arcs = 0;
	HFLEETINFO hStill;
	CONTEXT oldCtx;
	RECT box, edge;
	TEXT t;
	int ticks = 0;
	const char *statusLine;

	if (PD16_HAS (PD20_MIDGAME_SURGE_SEEN) || pd5_test_is_enabled ())
		return FALSE;
	if (!PD5_HAS (PD5_INTERLUDE_2))
		return FALSE;

	if (PD14_HAS (PD14_MYCELID_FREED)) ++arcs;
	if (PD8_HAS (PD11_TAALO_URQUAN_HEALED)) ++arcs;
	if (GET_GAME_STATE (UTWIG_HAVE_ULTRON)) ++arcs;
	if (PD14_HAS (PD20_TWO_BELLS_CHORD)) ++arcs;
	if (PD5_HAS (PD5_JAMMER_DECODED)) ++arcs;
	if (PD16_GET_FIELD (PD16_KESH_SHIFT, PD16_KESH_MASK) == PD16_KESH_TRUCE) ++arcs;
	if (PD16_GET_FIELD (PD16_HOLLOWED_SHIFT, PD16_HOLLOWED_MASK) != PD16_HOLLOWED_UNMET) ++arcs;

	if (PD5_GetSilenceCount () < 4 && arcs < 2)
		return FALSE;

	PD16_SET (PD20_MIDGAME_SURGE_SEEN);
	StartSphereTracking (BLACK_URQUAN_SHIP);
	PD15_AddStarLead (5039, 373, "OPEN-LANTERN SUMMIT", "SUBSPACE ALERT");

	/* Physical Star Map Fleet Shakeup: Void-Shards surge south unless countered by
	 * the Penitent-Taalo Cordon and Two-Bells Standing Wave! */
	hStill = GetStarShipFromIndex (&GLOBAL (avail_race_q), BLACK_URQUAN_SHIP);
	if (hStill)
	{
		FLEET_INFO *StillPtr = LockFleetInfo (&GLOBAL (avail_race_q), hStill);
		SIZE next = (SIZE)StillPtr->actual_strength + 55;
		if (PD8_HAS (PD11_TAALO_URQUAN_HEALED))
			next -= 90;
		if (PD14_HAS (PD20_TWO_BELLS_CHORD))
		{
			next -= 45;
			if (StillPtr->growth_fract > 5)
				StillPtr->growth_fract = 5;
		}
		if (next < 95)
			next = 95;
		if (next > 380)
			next = 380;
		StillPtr->actual_strength = (COUNT)next;
		StillPtr->known_strength = StillPtr->actual_strength;
		UnlockFleetInfo (&GLOBAL (avail_race_q), hStill);
	}

	if (PD8_HAS (PD11_TAALO_URQUAN_HEALED) && PD14_HAS (PD20_TWO_BELLS_CHORD))
		statusLine = "PENITENT CORDON & TWO-BELLS LINE HOLD THE SURGE!";
	else if (PD8_HAS (PD11_TAALO_URQUAN_HEALED))
		statusLine = "WARDEN KAEL'S BRONZE CORDON BLUNTS THE NORTHERN SURGE!";
	else if (PD14_HAS (PD20_TWO_BELLS_CHORD))
		statusLine = "SOLA & VEX'S TWO-BELLS WAVE DAMPENS THE SURGE!";
	else
		statusLine = "VOID-SHARD SPHERE EXPANDING -- DOCK AT THE LANTERN!";

	DrawSISMessage ("SECOND HUSH SURGE! SUMMIT AT LANTERN");

	oldCtx = SetContext (SpaceContext);
	BatchGraphics ();

	box.corner.x = RES_SCALE (8);
	box.corner.y = RES_SCALE (40);
	box.extent.width = SIS_SCREEN_WIDTH - RES_SCALE (16);
	box.extent.height = RES_SCALE (118);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x0B, 0x09, 0x1E, 0xFF));
	DrawFilledRectangle (&box);

	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x38, 0xBD, 0xF8, 0xFF));
	edge.corner = box.corner; edge.extent.width = box.extent.width; edge.extent.height = RES_SCALE (1);
	DrawFilledRectangle (&edge);
	edge.corner.y = box.corner.y + box.extent.height - RES_SCALE (1);
	DrawFilledRectangle (&edge);
	edge.corner = box.corner; edge.extent.width = RES_SCALE (1); edge.extent.height = box.extent.height;
	DrawFilledRectangle (&edge);
	edge.corner.x = box.corner.x + box.extent.width - RES_SCALE (1);
	DrawFilledRectangle (&edge);

	SetContextFont (TinyFontBold);
	t.align = ALIGN_CENTER;
	t.baseline.x = SIS_SCREEN_WIDTH / 2;
	t.baseline.y = RES_SCALE (56);
	t.pStr = "FRONTIER ALERT: THE SECOND HUSH SURGE";
	t.CharCount = (COUNT)~0;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF));
	font_DrawText (&t);

	SetContextFont (TinyFont);
	t.baseline.y = RES_SCALE (72);
	t.pStr = (UNICODE *)statusLine;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x7D, 0xD3, 0xFC, 0xFF));
	font_DrawText (&t);

	SetContextForeGroundColor (BUILD_COLOR_RGBA (0xF8, 0xFA, 0xFC, 0xFF));
	t.baseline.y = RES_SCALE (90);
	t.pStr = "A COLD PRESSURE WAVE HAS BREACHED THE NORTHERN RIM.";
	font_DrawText (&t);
	t.baseline.y = RES_SCALE (102);
	t.pStr = "STILLNESS VOID-SHARD VANGUARDS ARE SHIFTING ACROSS";
	font_DrawText (&t);
	t.baseline.y = RES_SCALE (114);
	t.pStr = "THE STARMAP -- CARETAKER LALEEL CALLS AN EMERGENCY";
	font_DrawText (&t);
	t.baseline.y = RES_SCALE (126);
	t.pStr = "OPEN-LANTERN SUMMIT TO UNSEAL WATCH DEPTH CHARTS!";
	font_DrawText (&t);

	t.baseline.y = RES_SCALE (146);
	t.pStr = "PRESS SPACE / ESC TO CONTINUE";
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
	font_DrawText (&t);

	UnbatchGraphics ();

	FlushInput ();
	while (!(GLOBAL (CurrentActivity) & CHECK_ABORT) && ticks < 200)
	{
		UpdateInputState ();
		if (ticks >= 12 && (PulsedInputState.menu[KEY_MENU_SELECT]
				|| PulsedInputState.menu[KEY_MENU_CANCEL]
				|| PulsedInputState.menu[KEY_MENU_SPECIAL]))
			break;
		SleepThread (ONE_SECOND / 20);
		++ticks;
	}
	FlushInput ();
	SetContext (oldCtx);
	return TRUE;
}

BOOLEAN
PD14_IsMycelidFreed (void)
{
	return PD14_HAS (PD14_MYCELID_FREED) ? TRUE : FALSE;
}

int
PD14_GetMycelidRescueMethod (void)
{
	if (PD8_HAS (PD11_TAALO_MET) || GET_GAME_STATE (TAALO_PROTECTOR_ON_SHIP))
		return PD14_RESCUE_TAALO;
	if (GET_GAME_STATE (UTWIG_HAVE_ULTRON) || GET_GAME_STATE (UTWIG_BOMB_ON_SHIP)
			|| CheckAlliance (UTWIG_SHIP) == GOOD_GUY)
		return PD14_RESCUE_VESHARI;
	if (PD5_HAS (PD5_JAMMER_DECODED))
		return PD14_RESCUE_LULLABY;
	if (PD13_GetRequiemsRecorded () >= 2)
		return PD14_RESCUE_REQUIEMS;
	return PD14_RESCUE_NONE;
}

int
PD14_GetMycelidFreedMethod (void)
{
	if (!PD14_HAS (PD14_MYCELID_FREED))
		return PD14_RESCUE_NONE;
	return (int)((GET_GAME_STATE (PD14_FLAGS) & PD14_MYCELID_METHOD_MASK)
			>> PD14_MYCELID_METHOD_SHIFT);
}

const char *
PD14_GetMycelidRescueLabel (int method)
{
	switch (method)
	{
		case PD14_RESCUE_TAALO:
			return "Taalo Resonance Stone";
		case PD14_RESCUE_VESHARI:
			return "Veshari Harmonic Chord";
		case PD14_RESCUE_LULLABY:
			return "Inverted Static Lullaby";
		case PD14_RESCUE_REQUIEMS:
			return "Recorded Star Requiems";
		default:
			return "Living Resonance";
	}
}

BOOLEAN
PD14_FreeMycelidChorus (int method)
{
	DWORD cur;
	if (PD14_HAS (PD14_MYCELID_FREED))
		return FALSE;
	if (method < PD14_RESCUE_TAALO || method > PD14_RESCUE_REQUIEMS)
		method = PD14_GetMycelidRescueMethod ();
	if (method == PD14_RESCUE_NONE)
		method = PD14_RESCUE_VESHARI;

	cur = GET_GAME_STATE (PD14_FLAGS) & ~PD14_MYCELID_METHOD_MASK;
	cur |= PD14_MYCELID_FREED
			| (((DWORD)method & 0x7u) << PD14_MYCELID_METHOD_SHIFT);
	SET_GAME_STATE (PD14_FLAGS, cur);

	SetRaceAllied (SUPOX_SHIP, TRUE);
	StartSphereTracking (SUPOX_SHIP);
	SetHomeworldKnown (SUPOX_HOME);
	SET_GAME_STATE (SUPOX_HOSTILE, 0);
	DeltaSISGauges (0, 0, 1500);
	if (EscortFeasibilityStudy (SUPOX_SHIP) > 0)
	{
		AddEscortShips (SUPOX_SHIP, 4);
		PrepareShip (SUPOX_SHIP);
	}
	log_add (log_Info, "Pale Drift v0.26: Freed Mycelid Chorus of Cunning via %s!",
			PD14_GetMycelidRescueLabel (method));
	return TRUE;
}

void
PD14_ShowMycelidLiberation (int method)
{
	CONTEXT oldCtx;
	RECT box, inner;
	TEXT t;
	char lineBuf[96];
	int frame, ticks = 0;
	const char *mLabel = PD14_GetMycelidRescueLabel (method);

	DrawSISMessage ("STILLNESS BROKEN! CUNNING REKINDLED!");

	oldCtx = SetContext (SpaceContext);
	for (frame = 0; frame < 18 && !(GLOBAL (CurrentActivity) & CHECK_ABORT); ++frame)
	{
		BOOLEAN broke = (frame >= 9);
		int r = 10 + frame * 3;
		DRECT dr;

		BatchGraphics ();

		box.corner.x = RES_SCALE (8);
		box.corner.y = RES_SCALE (26);
		box.extent.width = SIS_SCREEN_WIDTH - RES_SCALE (16);
		box.extent.height = SIS_SCREEN_HEIGHT - RES_SCALE (52);
		SetContextForeGroundColor (broke
				? BUILD_COLOR_RGBA (0x04, 0x16, 0x12, 0xFF)
				: BUILD_COLOR_RGBA (0x0A, 0x06, 0x18, 0xFF));
		DrawFilledRectangle (&box);

		inner = box;
		SetContextForeGroundColor (broke
				? BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF)
				: BUILD_COLOR_RGBA (0xA8, 0x55, 0xF7, 0xFF));
		{
			RECT edge;
			edge.corner = inner.corner; edge.extent.width = inner.extent.width; edge.extent.height = RES_SCALE (1);
			DrawFilledRectangle (&edge);
			edge.corner.y = inner.corner.y + inner.extent.height - RES_SCALE (1);
			DrawFilledRectangle (&edge);
			edge.corner = inner.corner; edge.extent.width = RES_SCALE (1); edge.extent.height = inner.extent.height;
			DrawFilledRectangle (&edge);
			edge.corner.x = inner.corner.x + inner.extent.width - RES_SCALE (1);
			DrawFilledRectangle (&edge);
		}

		/* Expanding resonance shockwave cracking the violet Stillness ring around Cunning */
		dr.corner.x = (SIS_SCREEN_WIDTH / 2) - RES_SCALE (r);
		dr.corner.y = RES_SCALE (76) - RES_SCALE (r / 2);
		dr.extent.width = RES_SCALE (r * 2);
		dr.extent.height = RES_SCALE (r);
		SetContextForeGroundColor (broke
				? BUILD_COLOR_RGBA (0x6E, 0xE7, 0xB7, 0xFF)
				: BUILD_COLOR_RGBA (0xFB, 0xBF, 0x24, 0xFF));
		DrawOval (&dr, 0, IS_HD);

		/* Central Sun of Cunning transforming from pale grey-violet frost to a radiant emerald star */
		{
			int sr = broke ? 13 : 8;
			int cr;
			COORD cx = SIS_SCREEN_WIDTH / 2;
			COORD cy = RES_SCALE (76);
			for (cr = sr; cr >= 1; --cr)
			{
				DRECT srRect;
				srRect.corner.x = cx - RES_SCALE (cr);
				srRect.corner.y = cy - RES_SCALE (cr);
				srRect.extent.width = RES_SCALE (cr * 2);
				srRect.extent.height = RES_SCALE (cr * 2);
				if (broke)
				{
					if (cr <= 4)
						SetContextForeGroundColor (BUILD_COLOR_RGBA (0xEC, 0xFD, 0xF5, 0xFF));
					else if (cr <= 8)
						SetContextForeGroundColor (BUILD_COLOR_RGBA (0x6E, 0xE7, 0xB7, 0xFF));
					else
						SetContextForeGroundColor (BUILD_COLOR_RGBA (0x10, 0xB9, 0x81, 0xFF));
				}
				else
				{
					SetContextForeGroundColor (cr <= 4
							? BUILD_COLOR_RGBA (0xD8, 0xCC, 0xEC, 0xFF)
							: BUILD_COLOR_RGBA (0x7E, 0x6F, 0x9C, 0xFF));
				}
				DrawOval (&srRect, 0, IS_HD);
			}
			if (broke)
			{
				LINE ray;
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0xA7, 0xF3, 0xD0, 0xFF));
				ray.first.x = cx - RES_SCALE (24); ray.first.y = cy;
				ray.second.x = cx + RES_SCALE (24); ray.second.y = cy;
				DrawLine (&ray, 1);
				ray.first.x = cx; ray.first.y = cy - RES_SCALE (20);
				ray.second.x = cx; ray.second.y = cy + RES_SCALE (20);
				DrawLine (&ray, 1);
			}
		}

		SetContextFont (TinyFontBold);
		t.align = ALIGN_CENTER;
		t.baseline.x = SIS_SCREEN_WIDTH / 2;
		t.CharCount = (COUNT)~0;
		t.baseline.y = RES_SCALE (44);
		t.pStr = broke
				? "CUNNING REKINDLED -- MYCELIDS FREE!"
				: "CHANNELING RESONANCE INTO CUNNING...";
		SetContextForeGroundColor (broke
				? BUILD_COLOR_RGBA (0x6E, 0xE7, 0xB7, 0xFF)
				: BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF));
		font_DrawText (&t);

		SetContextFont (TinyFont);
		snprintf (lineBuf, sizeof lineBuf, "KEY: %s", mLabel);
		t.baseline.y = RES_SCALE (114);
		t.pStr = lineBuf;
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x7D, 0xD3, 0xFC, 0xFF));
		font_DrawText (&t);

		t.baseline.y = RES_SCALE (126);
		t.pStr = broke
				? "The frost-veil shatters across Cunning I!"
				: "Violet static cracks under living harmonic fire...";
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0xF8, 0xFA, 0xFC, 0xFF));
		font_DrawText (&t);

		if (broke)
		{
			t.baseline.y = RES_SCALE (138);
			t.pStr = "MYCELID CHORUS ALLIED  |  -1 ECHO  |  +1500 RU";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFB, 0xBF, 0x24, 0xFF));
			font_DrawText (&t);

			t.baseline.y = RES_SCALE (154);
			t.pStr = "PRESS SPACE / ESC TO CONTINUE";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
			font_DrawText (&t);
		}

		UnbatchGraphics ();
		SleepThread (ONE_SECOND / 12);
	}

	FlushInput ();
	while (!(GLOBAL (CurrentActivity) & CHECK_ABORT) && ticks < 140)
	{
		UpdateInputState ();
		if (ticks >= 6 && (PulsedInputState.menu[KEY_MENU_SELECT]
				|| PulsedInputState.menu[KEY_MENU_CANCEL]
				|| PulsedInputState.menu[KEY_MENU_SPECIAL]))
			break;
		SleepThread (ONE_SECOND / 20);
		++ticks;
	}
	FlushInput ();
	SetContext (oldCtx);
}

BOOLEAN g_pd14_just_freed_mycelid = FALSE;

BOOLEAN
PD14_PromptShatterFrostVeil (int method)
{
	CONTEXT oldCtx;
	RECT box, optR;
	TEXT t;
	char lineBuf[96];
	int sel = 0; /* 0 = Fire resonance, 1 = Hold fire */
	int ticks = 0;
	const char *mLabel = PD14_GetMycelidRescueLabel (method);
	BOOLEAN fire = FALSE;

	oldCtx = SetContext (SpaceContext);
	DrawSISMessage ("RESONANCE LOCK ON FROST-VEIL");
	FlushInput ();

	while (!(GLOBAL (CurrentActivity) & CHECK_ABORT))
	{
		UpdateInputState ();

		BatchGraphics ();
		box.corner.x = RES_SCALE (8);
		box.corner.y = RES_SCALE (24);
		box.extent.width = SIS_SCREEN_WIDTH - RES_SCALE (16);
		box.extent.height = SIS_SCREEN_HEIGHT - RES_SCALE (48);
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x08, 0x09, 0x18, 0xFF));
		DrawFilledRectangle (&box);
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0xA8, 0x55, 0xF7, 0xFF));
		{
			RECT ed = box;
			ed.extent.height = RES_SCALE (1); DrawFilledRectangle (&ed);
			ed.corner.y = box.corner.y + box.extent.height - RES_SCALE (1); DrawFilledRectangle (&ed);
			ed = box; ed.extent.width = RES_SCALE (1); DrawFilledRectangle (&ed);
			ed.corner.x = box.corner.x + box.extent.width - RES_SCALE (1); DrawFilledRectangle (&ed);
		}

		SetContextFont (TinyFontBold);
		t.align = ALIGN_CENTER;
		t.baseline.x = SIS_SCREEN_WIDTH / 2;
		t.CharCount = (COUNT)~0;
		t.baseline.y = RES_SCALE (40);
		t.pStr = "STILLNESS FROST-VEIL DETECTED";
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0xD8, 0xB4, 0xFE, 0xFF));
		font_DrawText (&t);

		SetContextFont (TinyFont);
		t.baseline.y = RES_SCALE (56);
		t.pStr = "Cunning I is frozen beneath an ice cage.";
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0xE2, 0xE8, 0xF0, 0xFF));
		font_DrawText (&t);

		snprintf (lineBuf, sizeof lineBuf, "Your %.26s", mLabel);
		t.baseline.y = RES_SCALE (69);
		t.pStr = lineBuf;
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x5E, 0xEA, 0xD4, 0xFF));
		font_DrawText (&t);

		t.baseline.y = RES_SCALE (79);
		t.pStr = "resonates in counter-phase with the veil!";
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0xCB, 0xD5, 0xE1, 0xFF));
		font_DrawText (&t);

		/* Option 0: Fire resonance */
		optR.corner.x = RES_SCALE (16);
		optR.corner.y = RES_SCALE (94);
		optR.extent.width = SIS_SCREEN_WIDTH - RES_SCALE (32);
		optR.extent.height = RES_SCALE (18);
		SetContextForeGroundColor (sel == 0
				? BUILD_COLOR_RGBA (0x10, 0x3A, 0x2E, 0xFF)
				: BUILD_COLOR_RGBA (0x0A, 0x12, 0x24, 0xFF));
		DrawFilledRectangle (&optR);
		SetContextFont (TinyFontBold);
		t.baseline.y = RES_SCALE (106);
		t.pStr = sel == 0 ? "> SHATTER FROST-VEIL WITH RESONANCE" : "  SHATTER FROST-VEIL WITH RESONANCE";
		SetContextForeGroundColor (sel == 0
				? BUILD_COLOR_RGBA (0x6E, 0xE7, 0xB7, 0xFF)
				: BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
		font_DrawText (&t);

		/* Option 1: Hold fire */
		optR.corner.y = RES_SCALE (118);
		SetContextForeGroundColor (sel == 1
				? BUILD_COLOR_RGBA (0x1B, 0x24, 0x3E, 0xFF)
				: BUILD_COLOR_RGBA (0x0A, 0x12, 0x24, 0xFF));
		DrawFilledRectangle (&optR);
		SetContextFont (TinyFont);
		t.baseline.y = RES_SCALE (130);
		t.pStr = sel == 1 ? "> HOLD FIRE AND REMAIN IN ORBIT" : "  HOLD FIRE AND REMAIN IN ORBIT";
		SetContextForeGroundColor (sel == 1
				? BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF)
				: BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
		font_DrawText (&t);

		t.baseline.y = RES_SCALE (154);
		t.pStr = "UP/DOWN: CHOOSE   ENTER: CONFIRM";
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x7D, 0xD3, 0xFC, 0xFF));
		font_DrawText (&t);
		UnbatchGraphics ();

		if (ticks >= 4)
		{
			if (PulsedInputState.menu[KEY_MENU_UP] || PulsedInputState.menu[KEY_MENU_DOWN])
			{
				sel ^= 1;
				PlayMenuSound (MENU_SOUND_MOVE);
			}
			else if (PulsedInputState.menu[KEY_MENU_SELECT])
			{
				fire = (sel == 0);
				PlayMenuSound (fire ? MENU_SOUND_SUCCESS : MENU_SOUND_MOVE);
				break;
			}
			else if (PulsedInputState.menu[KEY_MENU_CANCEL])
			{
				fire = FALSE;
				break;
			}
		}

		SleepThread (ONE_SECOND / 30);
		++ticks;
	}
	FlushInput ();
	SetContext (oldCtx);
	return fire;
}

void
FreeSC2Data (void)
{
	DestroyContext (RadarContext);
	RadarContext = 0;
	DestroyDrawable (ReleaseDrawable (FontGradFrame));
	FontGradFrame = 0;
	DestroyDrawable (ReleaseDrawable (MiscDataFrame));
	MiscDataFrame = 0;
	DestroyDrawable (ReleaseDrawable (visitedStarsFrame));
	visitedStarsFrame = 0;
	DestroyDrawable (ReleaseDrawable (FlagStatFrame));
	FlagStatFrame = 0;
}

void
UninitGameStructures (void)
{
	HFLEETINFO hStarShip;

	UninitQueue (&GLOBAL (encounter_q));
	UninitQueue (&GLOBAL (ip_group_q));
	UninitQueue (&GLOBAL (npc_built_ship_q));
	UninitQueue (&GLOBAL (built_ship_q));
	UninitQueue (&GLOBAL (stowed_ship_q));
	UninitGroupInfo ();
	UninitPlanetInfo ();

//    FreeSC2Data ();

	// The only resources avail_race_q owns are the Ur-Quan probe's
	// so free them now
	hStarShip = GetTailLink (&GLOBAL (avail_race_q));
	if (hStarShip)
	{
		FLEET_INFO *FleetPtr;

		FleetPtr = LockFleetInfo (&GLOBAL (avail_race_q), hStarShip);
		DestroyDrawable (ReleaseDrawable (FleetPtr->melee_icon));
		DestroyDrawable (ReleaseDrawable (FleetPtr->icons));
		DestroyStringTable (ReleaseStringTable (FleetPtr->race_strings));
		UnlockFleetInfo (&GLOBAL (avail_race_q), hStarShip);
	}

	UninitQueue (&GLOBAL (avail_race_q));
	
	DestroyDrawable (ReleaseDrawable (PlayFrame));
	PlayFrame = 0;
}

void
InitGlobData (void)
{
	COUNT i;

	i = GLOBAL (glob_flags);
	memset (&GlobData, 0, sizeof (GlobData));
	GLOBAL (glob_flags) = (BYTE)i;

	GLOBAL (DisplayArray) = DisplayArray;
}


// For debugging purposes, generate a bunch of seeds and then
// calculate how many fall into each time category.
void
SeedDEBUG ()
{
#define SAMPLE_SIZE 1000
#define START 123000
	SDWORD save = optCustomSeed;
	//COUNT histogram[100] = {[0 ... 99] = 0};
	COUNT histogram[100] = {0};
	COUNT decisec;
	clock_t start_clock;
	BOOLEAN myRNG = false;
	for (decisec = 0; decisec < 100; decisec++)
		histogram[decisec] = 0;

	if (!StarGenRNG)
	{
		fprintf(stderr, "****Seed Debug Creating a STAR GEN RNG****\n");
		StarGenRNG = RandomContext_New ();
		myRNG = true;
	}
	RandomContext_SeedRandom (StarGenRNG, 123456);
	for (optCustomSeed = START; optCustomSeed < (START + SAMPLE_SIZE);
			optCustomSeed++)
	{
		start_clock = clock();
		fprintf (stderr, "\n\n\nStarting seed %d... ", optCustomSeed);
		InitPlot (plot_map);
		fprintf (stderr, "seeding stars %d... ", optCustomSeed);
		SeedStarmap (star_array);
		fprintf (stderr, "seeding plots %d... ", optCustomSeed);
		if (SeedPlot (plot_map, star_array) < NUM_PLOTS)
		{
			fprintf (stderr, "Failed to seed %d. ", optCustomSeed);
			decisec = 98;
		}
		else
			decisec = (double)(clock() - start_clock) / 100000;
		fprintf (stderr, "Complete %6.6f seconds.\n",
				(double)(clock() - start_clock) / 1000000);
		if (decisec > 99)
			decisec = 99;
		histogram[decisec]++;
	}
	for (decisec = 0; decisec < 100; decisec++)
	{
		if (decisec % 10 == 0) fprintf(stderr, "\n");
		fprintf(stderr, "%3d ", histogram[decisec]);
	}
	optCustomSeed = save;
	if (StarGenRNG && myRNG)
	{
		RandomContext_Delete (StarGenRNG);
		StarGenRNG = NULL;
	}
}

// Initialize the plot map, star array, and quasi portal map.
// This is called during either new or load, whether or not the new game is
// a seeded game as we will need to reset global variables regardless.
//
// Assumes the space for global arrays already allocated for:
// star_array - a copy of the starmap (starmap_array)
// plot_map - a plot array
// portal_map - a quasispace portal array
BOOLEAN
InitStarseed (BOOLEAN newgame)
{
	COUNT i;
#ifdef DEBUG_STARSEED_TRACE_V
	SeedDEBUG ();
	fprintf (stderr, "CurrentActivity %d\n", GLOBAL (CurrentActivity));
#endif
	DefaultStarmap (star_array);
	if (!StarGenRNG)
	{
#ifdef DEBUG_STARSEED
		fprintf (stderr, "Init Starseed creating a STAR GEN RNG.\n");
#endif
		StarGenRNG = RandomContext_New ();
		RandomContext_SeedRandom (StarGenRNG, optCustomSeed);
	}
	if (!StarSeed)
	{
		// Here we will split off, provide default plotmap, return
		// This makes it easier to integrate seemlessly old vs new
		DefaultPlot (plot_map, star_array);
		if (!SeedQuasispace (portal_map, plot_map, star_array))
			DefaultQuasispace (portal_map);
		// Done with StarGenRNG for now; will create later if moving fleets
		if (StarGenRNG)
			RandomContext_Delete (StarGenRNG);
		StarGenRNG = NULL;
		return TRUE;
	}
	if (optSeedType == OPTVAL_MRQ)
	{
#ifdef DEBUG_STARSEED
		fprintf (stderr, "Setting MQR shuffle.\n");
#endif
		DefaultPlot (plot_map, star_array);
		InitMelnormeRainbow (plot_map);
	}
	else // optSeedType == OPTVAL_STAR
	{
#ifdef DEBUG_STARSEED
		fprintf (stderr, "Setting full plot shuffle.\n");
#endif
		InitPlot (plot_map);
	}
	fprintf (stderr, "Starting map generation using seed %d.\n",
			optCustomSeed);
	SeedStarmap (star_array);
	if (GLOBAL (CurrentActivity) || !newgame)
	{
#ifdef DEBUG_STARSEED
		fprintf (stderr, "*+*+* LOADING *+*+*\n");
#endif
		if (SeedPlot (plot_map, star_array) != NUM_PLOTS)
		{
			fprintf (stderr, "Seed Plot Failed.\n");
			if (StarGenRNG)
				RandomContext_Delete (StarGenRNG);
			StarGenRNG = NULL;
			return FALSE;
		}
		if (!SeedQuasispace (portal_map, plot_map, star_array))
		{
			fprintf (stderr, "Seed Quasisapce Failed.\n");
			if (StarGenRNG)
				RandomContext_Delete (StarGenRNG);
			StarGenRNG = NULL;
			return FALSE;
		}
	}
	else
	{
#ifdef DEBUG_STARSEED
		fprintf (stderr, "*+*+* NEW GAME *+*+*\n");
#endif
		i = 0;
		// if it fails to seed the plot we need to roll the starmap too
		// otherwise load game will not be correct, it will have other
		// seed's stars and this seed's plot.  Boo.
		while (SeedPlot (plot_map, star_array) != NUM_PLOTS && i < 100)
		{
			fprintf (stderr, "Seed %d failed (%d).\n", optCustomSeed++, ++i);
			SeedStarmap (star_array);
		}
		if (i >= 100)
		{
			fprintf (stderr, "Seed Plot Failed.\n");
			if (StarGenRNG)
				RandomContext_Delete (StarGenRNG);
			StarGenRNG = NULL;
			return FALSE;
		}
		if (!SeedQuasispace (portal_map, plot_map, star_array))
		{
			fprintf (stderr, "Seed Quasisapce Failed.\n");
			if (StarGenRNG)
				RandomContext_Delete (StarGenRNG);
			StarGenRNG = NULL;
			return FALSE;
		}
	}
	if (OOPS_ALL > 0)
		for (i = 0; i < NUM_SOLAR_SYSTEMS; i++)
			if (!star_array[i].Index)
				star_array[i].Index = OOPS_ALL;
	// In case the seed changed above, reset SIS
	GLOBAL_SIS (Seed) = optCustomSeed;
#ifdef DEBUG_STARSEED
	fprintf (stderr, "Done seeding %d.\n", optCustomSeed);
#endif
	// Done with StarGenRNG for now; will create later if moving fleets
	if (StarGenRNG)
		RandomContext_Delete (StarGenRNG);
	StarGenRNG = NULL;
	return (TRUE);
}

BOOLEAN
inFullGame (void)
{
	ACTIVITY act = LOBYTE (GLOBAL (CurrentActivity));
	return (act == IN_LAST_BATTLE || act == IN_ENCOUNTER ||
			act == IN_HYPERSPACE || act == IN_INTERPLANETARY ||
			act == WON_LAST_BATTLE);
}

BOOLEAN
inSuperMelee (void)
{
	return (LOBYTE (GLOBAL (CurrentActivity)) == SUPER_MELEE);
			// TODO: && !inMainMenu ()
}

BOOLEAN
inSavablePos (void)
{
	ACTIVITY curr_act = GLOBAL (CurrentActivity);
	ACTIVITY lob_curr_act = LOBYTE (curr_act);

	if (InPopUp || SaveLoadActive || lob_curr_act == SUPER_MELEE
			|| planetSideDesc != NULL || lob_curr_act == WON_LAST_BATTLE
			|| CommData.ConversationPhrases != NULL
			|| ((curr_act & IN_BATTLE) && lob_curr_act != IN_HYPERSPACE))
	{
		PlayMenuSound (MENU_SOUND_FAILURE);
		return FALSE;
	}

	return TRUE;
}

#if 0
BOOLEAN
inBattle (void)
{
	// TODO: IN_BATTLE is also set while in HyperSpace/QuasiSpace.
	return ((GLOBAL (CurrentActivity) & IN_BATTLE) != 0);
}
#endif

#if 0
// Disabled for now as there are similar functions in uqm/planets/planets.h
// Pre: inFullGame()
BOOLEAN
inInterPlanetary (void)
{
	assert (inFullGame ());
	return (pSolarSysState != NULL);
}

// Pre: inFullGame()
BOOLEAN
inSolarSystem (void)
{
	assert (inFullGame ());
	return (LOBYTE (GLOBAL (CurrentActivity)) == IN_INTERPLANETARY);
}

// Pre: inFullGame()
BOOLEAN
inOrbit (void)
{
	assert (inFullGame ());
	return (pSolarSysState != NULL) &&
			(pSolarSysState->pOrbitalDesc != NULL);
}
#endif

// In HyperSpace or QuasiSpace
// Pre: inFullGame()
BOOLEAN
inHQSpace (void)
{
	//assert (inFullGame ());
	return (LOBYTE (GLOBAL (CurrentActivity)) == IN_HYPERSPACE);
			// IN_HYPERSPACE is also set for QuasiSpace
}

// In HyperSpace
// Pre: inFullGame()
BOOLEAN
inHyperSpace (void)
{
	//assert (inFullGame ());
	return (LOBYTE (GLOBAL (CurrentActivity)) == IN_HYPERSPACE) &&
				(GET_GAME_STATE (ARILOU_SPACE_SIDE) <= 1);
			// IN_HYPERSPACE is also set for QuasiSpace
}

// In QuasiSpace
// Pre: inFullGame()
BOOLEAN
inQuasiSpace (void)
{
	//assert (inFullGame ());
	return (LOBYTE (GLOBAL (CurrentActivity)) == IN_HYPERSPACE) &&
				(GET_GAME_STATE (ARILOU_SPACE_SIDE) > 1);
			// IN_HYPERSPACE is also set for QuasiSpace
}

OPT_CONSOLETYPE
isPC (int optWhich)
{
	return optWhich == OPT_PC;
}

OPT_CONSOLETYPE
is3DO (int optWhich)
{
	return optWhich == OPT_3DO;
}

// Does not work with UTF encoding!
// Basic function for replacing all instances of character "find"
// with character "replace"
// Returns the number of replaced characters on success
// -1 if any input is NULL, and 0 if 'find' isn't found
int
replaceChar (char *pStr, const char find, const char replace)
{
	int count = 0;
	size_t i;
	size_t len = strlen (pStr);

	if (!pStr || !find || !replace)
		return -1; // pStr, find, or replace is NULL

	if (utf8StringPos (pStr, find) == -1)
		return 0; // 'find' not found

	for (i = 0; i < len; i++)
	{
		if (pStr[i] == find)
		{
			pStr[i] = replace;
			if (pStr[i] == replace)
				count++;
		}
	}

	return count;
}

int
PD16_GetDamagedSlotCount (void)
{
	DWORD mask = PD16_GET_DAMAGED_SLOTS ();
	int count = 0;
	int i;
	for (i = 0; i < NUM_MODULE_SLOTS; ++i)
	{
		if ((mask & (1u << i)) != 0u && IS_EMPTY_SLOT_ID (GLOBAL_SIS (ModuleSlots[i])))
			++count;
	}
	return count;
}

