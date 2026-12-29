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

#include "genall.h"
#include "../planets.h"
#include "../lander.h"
#include "../../encount.h"
#include "../../gamestr.h"
#include "../../globdata.h"
#include "../../grpinfo.h"
#include "../../races.h"
#include "../../setup.h"
#include "../../state.h"
#include "../../sounds.h"
#include "../../pd9_wonders.h"
#include "../../pd15_world_depth.h"
#include "libs/mathlib.h"


static void check_yehat_rebellion (void);


const GenerateFunctions generateDefaultFunctions = {
	/* .initNpcs         = */ GenerateDefault_initNpcs,
	/* .reinitNpcs       = */ GenerateDefault_reinitNpcs,
	/* .uninitNpcs       = */ GenerateDefault_uninitNpcs,
	/* .generatePlanets  = */ GenerateDefault_generatePlanets,
	/* .generateMoons    = */ GenerateDefault_generateMoons,
	/* .generateName     = */ GenerateDefault_generateName,
	/* .generateOrbital  = */ GenerateDefault_generateOrbital,
	/* .generateMinerals = */ GenerateDefault_generateMinerals,
	/* .generateEnergy   = */ GenerateDefault_generateEnergy,
	/* .generateLife     = */ GenerateDefault_generateLife,
	/* .pickupMinerals   = */ GenerateDefault_pickupMinerals,
	/* .pickupEnergy     = */ GenerateDefault_pickupEnergy,
	/* .pickupLife       = */ GenerateDefault_pickupLife,
};


bool
GenerateDefault_initNpcs (SOLARSYS_STATE *solarSys)
{
	if (!GetGroupInfo (GLOBAL (BattleGroupRef), GROUP_INIT_IP))
	{
		GLOBAL (BattleGroupRef) = 0;
		BuildGroups ();
	}

	if (SpaceMusicOK)
		findRaceSOI ();

	(void) solarSys;
	return true;
}

bool
GenerateDefault_reinitNpcs (SOLARSYS_STATE *solarSys)
{
	GetGroupInfo (GROUPS_RANDOM, GROUP_LOAD_IP);
	// This is not a great place to do the Yehat rebellion check, but
	// since you can start the rebellion in any star system (not just
	// the Homeworld), I could not find a better place for it.
	// At least it is better than where it was originally.
	check_yehat_rebellion ();

	(void) solarSys;
	return true;
}

bool
GenerateDefault_uninitNpcs (SOLARSYS_STATE *solarSys)
{
	PutGroupInfo (GROUPS_RANDOM, GROUP_SAVE_IP);
	ReinitQueue (&GLOBAL (npc_built_ship_q));
	ReinitQueue (&GLOBAL (ip_group_q));

	(void) solarSys;
	return true;
}

bool
GenerateDefault_generatePlanets (SOLARSYS_STATE *solarSys)
{
	FillOrbits (solarSys, (BYTE)~0, solarSys->PlanetDesc, FALSE);
	GeneratePlanets (solarSys);

	/* Pale Drift 9.0: Shape Planet I in Diamond & Black Wonder star systems! */
	if (CurStarDescPtr && solarSys->SunDesc[0].NumPlanets > 0)
	{
		if (PD9_GetDiamondStarSlot (CurStarDescPtr) >= 0)
		{
			solarSys->PlanetDesc[0].data_index = SAPPHIRE_WORLD;
		}
		else if (PD9_GetBlackStarSlot (CurStarDescPtr) >= 0)
		{
			solarSys->PlanetDesc[0].data_index = SHATTERED_WORLD;
		}
	}
	return true;
}

bool
GenerateDefault_generateMoons (SOLARSYS_STATE *solarSys, PLANET_DESC *planet)
{
	FillOrbits (solarSys, planet->NumPlanets, solarSys->MoonDesc, FALSE);
	return true;
}

bool
GenerateDefault_generateName (const SOLARSYS_STATE *solarSys,
		const PLANET_DESC *world)
{
	COUNT i = planetIndex (solarSys, world);
	utf8StringCopy (GLOBAL_SIS (PlanetName), sizeof (GLOBAL_SIS (PlanetName)),
			GAME_STRING (PLANET_NUMBER_BASE + (9 + 7) + i));
	SET_GAME_STATE (BATTLE_PLANET, world->data_index);

	return true;
}

bool
GenerateDefault_generateOrbital (SOLARSYS_STATE *solarSys, PLANET_DESC *world)
{
	DWORD rand_val;
	SYSTEM_INFO *sysInfo;
	int wonderKind = PD9_WONDER_NONE;
	int wonderSlot = -1;
	BOOLEAN newlyLogged = FALSE;
	BOOLEAN chassisUnlocked = FALSE;

#ifdef DEBUG_SOLARSYS
	if (worldIsPlanet (solarSys, world))
	{
		log_add (log_Debug, "Planet index = %d",
				planetIndex (solarSys, world));
	}
	else
	{
		log_add (log_Debug, "Planet index = %d, Moon index = %d",
				planetIndex (solarSys, world),
				moonIndex (solarSys, world));
	}
#endif /* DEBUG_SOLARSYS */

	if (CurStarDescPtr && world == &solarSys->PlanetDesc[0])
	{
		wonderSlot = PD9_GetDiamondStarSlot (CurStarDescPtr);
		if (wonderSlot >= 0)
		{
			wonderKind = PD9_WONDER_DIAMOND;
			if (!PD9_IsDiamondFound (wonderSlot))
			{
				PD9_MarkDiamondFound (wonderSlot);
				PushBackStillness (20);
				newlyLogged = TRUE;
			}
			if (wonderSlot == 0 && !PD9_IsChassisUnlocked (PD9_CHASSIS_PRISM))
			{
				PD9_UnlockChassis (PD9_CHASSIS_PRISM);
				chassisUnlocked = TRUE;
			}
		}
		else
		{
			wonderSlot = PD9_GetBlackStarSlot (CurStarDescPtr);
			if (wonderSlot >= 0)
			{
				wonderKind = PD9_WONDER_BLACK;
				if (!PD9_IsBlackFound (wonderSlot))
				{
					PD9_MarkBlackFound (wonderSlot);
					PushBackStillness (25);
					newlyLogged = TRUE;
				}
				if (wonderSlot == 0 && !PD9_IsChassisUnlocked (PD9_CHASSIS_AEGIS))
				{
					PD9_UnlockChassis (PD9_CHASSIS_AEGIS);
					chassisUnlocked = TRUE;
				}
			}
		}
	}

	sysInfo = &solarSys->SysInfo;

	DoPlanetaryAnalysis (sysInfo, world);
	if (wonderKind == PD9_WONDER_DIAMOND)
	{
		/* Prism-Diamond World: crystalline refraction storms & harmonic tremors,
		 * sub-zero faceted ice-diamond surface (never magma). */
		if (sysInfo->PlanetInfo.AtmoDensity < 35)
			sysInfo->PlanetInfo.AtmoDensity = 48;
		if (sysInfo->PlanetInfo.Weather < 4)
			sysInfo->PlanetInfo.Weather = 4;
		if (sysInfo->PlanetInfo.Tectonics < 2)
			sysInfo->PlanetInfo.Tectonics = 2;
		if (sysInfo->PlanetInfo.SurfaceTemperature > -12)
			sysInfo->PlanetInfo.SurfaceTemperature = -28;
	}
	else if (wonderKind == PD9_WONDER_BLACK)
	{
		/* Obsidian Black World: Under-Space gravity fissures, violet-gold void arcs,
		 * and glowing rift vents across pitch-black obsidian crust. */
		if (sysInfo->PlanetInfo.AtmoDensity < 25)
			sysInfo->PlanetInfo.AtmoDensity = 36;
		if (sysInfo->PlanetInfo.Weather < 3)
			sysInfo->PlanetInfo.Weather = 3;
		if (sysInfo->PlanetInfo.Tectonics < 4)
			sysInfo->PlanetInfo.Tectonics = 4;
		else if (sysInfo->PlanetInfo.Tectonics > 5)
			sysInfo->PlanetInfo.Tectonics = 5;
		if (sysInfo->PlanetInfo.SurfaceTemperature < 168)
			sysInfo->PlanetInfo.SurfaceTemperature = 178;
		else if (sysInfo->PlanetInfo.SurfaceTemperature > 195)
			sysInfo->PlanetInfo.SurfaceTemperature = 190;
	}
	rand_val = RandomContext_GetSeed (SysGenRNG);

	sysInfo->PlanetInfo.ScanSeed[BIOLOGICAL_SCAN] = rand_val;
	GenerateLifeForms (sysInfo, GENERATE_ALL, NULL);
	rand_val = RandomContext_GetSeed (SysGenRNG);

	sysInfo->PlanetInfo.ScanSeed[MINERAL_SCAN] = rand_val;
	GenerateMineralDeposits (sysInfo, GENERATE_ALL, NULL);

	sysInfo->PlanetInfo.ScanSeed[ENERGY_SCAN] = rand_val;
	PD15_PrepareFrontierOrbital (solarSys, world);
	LoadPlanet (NULL);

	if (chassisUnlocked)
	{
		DrawSISMessage (wonderKind == PD9_WONDER_DIAMOND
				? "UNLOCKED: PRISM SOVEREIGN HULL!"
				: "UNLOCKED: AEGIS BASTION HULL!");
		DrawStatusMessage (wonderKind == PD9_WONDER_DIAMOND
				? "PRISM HULL!"
				: "AEGIS HULL!");
	}
	else if (newlyLogged)
	{
		DrawSISMessage (wonderKind == PD9_WONDER_DIAMOND
				? "DIAMOND WORLD! LAND FOR FILAMENT"
				: "BLACK WORLD! LAND FOR VOID-GLASS");
		DrawStatusMessage (wonderKind == PD9_WONDER_DIAMOND
				? "DIAMOND!"
				: "BLACK WRLD!");
	}
	else if (CurStarDescPtr && PD14_IsHushedHomeworld (CurStarDescPtr))
	{
		DrawSISMessage ("FROST-VEIL SEALED - LANDING BLOCKED");
		DrawStatusMessage ("VEIL SEALED");
	}
	else if (CurStarDescPtr && PD5_IsStarDimmedBySilence (CurStarDescPtr))
	{
		DrawSISMessage ("STAR EXTINGUISHED - FROZEN WORLD");
		DrawStatusMessage ("DEAD STAR");
	}

	return true;
}

COUNT
GenerateDefault_generateMinerals (const SOLARSYS_STATE *solarSys,
		const PLANET_DESC *world, COUNT whichNode, NODE_INFO *info)
{
	return GenerateMineralDeposits (&solarSys->SysInfo, whichNode, info);
	(void) world;
}

bool
GenerateDefault_pickupMinerals (SOLARSYS_STATE *solarSys, PLANET_DESC *world,
		COUNT whichNode)
{
	// Minerals do not need any extra handling as of now
	(void) solarSys;
	(void) world;
	(void) whichNode;
	return true;
}

COUNT
GenerateDefault_generateEnergy (const SOLARSYS_STATE *solarSys,
		const PLANET_DESC *world, COUNT whichNode, NODE_INFO *info)
{
	return PD15_GenerateFrontierEnergy (solarSys, world, whichNode, info);
}

bool
GenerateDefault_pickupEnergy (SOLARSYS_STATE *solarSys, PLANET_DESC *world,
		COUNT whichNode)
{
	return PD15_PickupFrontierEnergy (solarSys, world, whichNode) ? true : false;
}

COUNT
GenerateDefault_generateLife (const SOLARSYS_STATE *solarSys,
		const PLANET_DESC *world, COUNT whichNode, NODE_INFO *info)
{
	/* Pale Drift v0.27: Extinguished / hushed stars freeze all surface life. */
	if (CurStarDescPtr && PD5_IsStarDimmedBySilence (CurStarDescPtr))
		return 0;
	return GenerateLifeForms (&solarSys->SysInfo, whichNode, info);
	(void) world;
}

bool
GenerateDefault_pickupLife (SOLARSYS_STATE *solarSys, PLANET_DESC *world,
		COUNT whichNode)
{
	// Bio does not need any extra handling as of now
	(void) solarSys;
	(void) world;
	(void) whichNode;
	return true;
}

COUNT
GenerateDefault_generateArtifact (const SOLARSYS_STATE *solarSys,
		COUNT whichNode, NODE_INFO *info)
{
	// Generate an energy node at a random location
	return GenerateRandomNodes (&solarSys->SysInfo, ENERGY_SCAN, 1, 0,
			whichNode, info);
}

COUNT
GenerateDefault_generateRuins (const SOLARSYS_STATE *solarSys,
		COUNT whichNode, NODE_INFO *info)
{
	// Generate a standard spread of city ruins of a destroyed civilization
	return GenerateRandomNodes (&solarSys->SysInfo, ENERGY_SCAN,
			NUM_RACE_RUINS, 0, whichNode, info);
}

static inline void
runLanderReport (void)
{
	UnbatchGraphics ();
	DoDiscoveryReport (MenuSounds);
	BatchGraphics ();
}

bool
GenerateDefault_landerReport (SOLARSYS_STATE *solarSys)
{
	PLANET_INFO *planetInfo = &solarSys->SysInfo.PlanetInfo;

	if (!planetInfo->DiscoveryString)
		return false;

	runLanderReport ();

	// XXX: A non-cycling report is given only once and has to be deleted
	//   in some circumstances (like the Syreen Vault). It does not
	//   hurt to simply delete it in all cases. Nothing should rely on
	//   the presence of DiscoveryString, but the Syreen Vault and the
	//   Mycon Egg Cases rely on its absence.
	DestroyStringTable (ReleaseStringTable (planetInfo->DiscoveryString));
	planetInfo->DiscoveryString = 0;

	return true;
}

bool
GenerateDefault_landerReportCycle (SOLARSYS_STATE *solarSys)
{
	PLANET_INFO *planetInfo = &solarSys->SysInfo.PlanetInfo;

	if (!planetInfo->DiscoveryString)
		return false;

	runLanderReport ();
	// Advance to the next report
	planetInfo->DiscoveryString = SetRelStringTableIndex (
			planetInfo->DiscoveryString, 1);

	// If our discovery strings have cycled, we're done
	if (GetStringTableIndex (planetInfo->DiscoveryString) == 0)
	{
		DestroyStringTable (ReleaseStringTable (planetInfo->DiscoveryString));
		planetInfo->DiscoveryString = 0;
	}

	return true;
}

// NB. This function modifies the RNG state.
void
GeneratePlanets (SOLARSYS_STATE *solarSys)
{
	COUNT i;
	PLANET_DESC *planet;

	for (i = solarSys->SunDesc[0].NumPlanets,
			planet = &solarSys->PlanetDesc[0]; i; --i, ++planet)
	{
		DWORD rand_val;
		BYTE byte_val;
		BYTE num_moons;
		BYTE type;

		rand_val = RandomContext_Random (SysGenRNG);
		byte_val = LOBYTE (rand_val);

		num_moons = 0;
		type = PlanData[planet->data_index & ~PLANET_SHIELDED].Type;
		switch (PLANSIZE (type))
		{
			case LARGE_ROCKY_WORLD:
				if (byte_val < 0x00FF * 25 / 100)
				{
					if (byte_val < 0x00FF * 5 / 100)
						++num_moons;
					++num_moons;
				}
				break;
			case GAS_GIANT:
				if (byte_val < 0x00FF * 90 / 100)
				{
					if (byte_val < 0x00FF * 75 / 100)
					{
						if (byte_val < 0x00FF * 50 / 100)
						{
							if (byte_val < 0x00FF * 25 / 100)
								++num_moons;
							++num_moons;
						}
						++num_moons;
					}
					++num_moons;
				}
				break;
		}
		planet->NumPlanets = num_moons;
	}
}

BYTE
GenerateWorlds (BYTE whichType)
{
	BYTE planet = FIRST_SMALL_ROCKY_WORLD;

	if (whichType & SMALL_ROCKY)
	{
		planet = FIRST_SMALL_ROCKY_WORLD +
				RandomContext_Random (SysGenRNG) %
				NUMBER_OF_SMALL_ROCKY_WORLDS;
	}
	else if (whichType & LARGE_ROCKY)
	{
		planet = FIRST_LARGE_ROCKY_WORLD +
				RandomContext_Random (SysGenRNG) %
				(NUMBER_OF_LARGE_ROCKY_WORLDS - 2);
		// Skip over rainbow_world and shattered_world, which are adjacent.
		if (planet >= RAINBOW_WORLD)
			planet += 2;
	}
	else if (whichType & ALL_ROCKY)
	{
		planet = FIRST_ROCKY_WORLD +
				RandomContext_Random (SysGenRNG) %
				(NUMBER_OF_ROCKY_WORLDS - 2);
		// Skip over rainbow_world and shattered_world, which are adjacent.
		if (planet >= RAINBOW_WORLD)
			planet += 2;
	}
	else if (whichType & ONLY_LARGE)
	{
		planet = FIRST_LARGE_ROCKY_WORLD +
				RandomContext_Random (SysGenRNG) %
				(NUMBER_OF_LARGE_ROCKY_WORLDS
					+ NUMBER_OF_GAS_GIANTS - 2);
		// Skip over rainbow_world and shattered_world, which are adjacent.
		if (planet >= RAINBOW_WORLD)
			planet += 2;
	}
	else if (whichType & ONLY_GAS)
	{
		planet = FIRST_GAS_GIANT +
				RandomContext_Random (SysGenRNG) %
				NUMBER_OF_GAS_GIANTS;
	}

	return planet;
}

void
GenerateGasGiantRanged (SOLARSYS_STATE *solarSys)
{
	PLANET_DESC *pSunDesc = &solarSys->SunDesc[0];
	PLANET_DESC *pPlanet;
	BYTE i;
#define DWARF_GASG_DIST SCALE_RADIUS (12)
	DWORD rand = RandomContext_GetSeed (SysGenRNG);

	for (i = 0; i < pSunDesc->NumPlanets; i++)
	{
		if (solarSys->PlanetDesc[i].radius >= DWARF_GASG_DIST)
			break;
	}

	if (i == pSunDesc->NumPlanets)
		i = rand % (pSunDesc->NumPlanets);
	else
		i += rand % (pSunDesc->NumPlanets - i);
	pSunDesc->PlanetByte = i;
	pPlanet = &solarSys->PlanetDesc[pSunDesc->PlanetByte];

	pPlanet->data_index = GenerateWorlds (ONLY_GAS);

	if (solarSys->PlanetDesc[i].radius < DWARF_GASG_DIST)
	{
		COUNT angle;

		pPlanet->radius =
				RangeMinMax (DWARF_GASG_DIST, MAX_PLANET_RADIUS, rand);
		angle = ARCTAN (pPlanet->location.x, pPlanet->location.y);
		pPlanet->location.x = COSINE (angle, pPlanet->radius);
		pPlanet->location.y = SINE (angle, pPlanet->radius);
		ComputeSpeed (pPlanet, FALSE, 1);
	}
}

BYTE
GenerateCrystalWorld (void)
{
	int crystalArray[] = {
			SAPPHIRE_WORLD,
			EMERALD_WORLD,
			RUBY_WORLD};
	return crystalArray[RandomContext_Random (SysGenRNG) % 3];
}

BYTE
GenerateDesolateWorld (void)
{
	int desolateArray[] = {
			DUST_WORLD,
			CRIMSON_WORLD,
			UREA_WORLD};
	return desolateArray[RandomContext_Random (SysGenRNG) % 3];
}

BYTE
GenerateHabitableWorld (void)
{
	int habitableArray[] = {
			PRIMORDIAL_WORLD,
			WATER_WORLD,
			TELLURIC_WORLD,
			REDUX_WORLD};
	return habitableArray[RandomContext_Random (SysGenRNG) % 4];
}

BYTE
GenerateGasGiantWorld (void)
{
	return FIRST_GAS_GIANT +
			RandomContext_Random (SysGenRNG) %
			NUMBER_OF_GAS_GIANTS;
}

// input: 1 <= min <= max
// output: min <= RNG <= max
// min 0 will be treated 1; min >= max will return max
BYTE
GenerateMinPlanets (BYTE min)
{
	const BYTE max = MAX_GEN_PLANETS + 1;

	if (min == 0)
		min = 1;
	if (min >= MAX_GEN_PLANETS)
		min = MAX_GEN_PLANETS;

	return RandomContext_Random (SysGenRNG) % (max - min) + min;
}

// input: 0 <= minimum < MAX_GEN_PLANETS
// output: minimum + 1 <= RNG <= MAX_GEN_PLANETS
BYTE
GenerateNumberOfPlanets (BYTE minimum)
{
	BYTE roll = MAX_GEN_PLANETS - minimum;
	BYTE adjust = minimum + 1;
	return (RandomContext_Random (SysGenRNG) % roll) + adjust;
}

// "RandomContext_Random PlanetByte Generator"
BYTE
PlanetByteGen (PLANET_DESC *pPDesc)
{
	return RandomContext_Random (SysGenRNG) % pPDesc->NumPlanets;
}

static void
check_yehat_rebellion (void)
{
	HIPGROUP hGroup, hNextGroup;

	// XXX: Is there a better way to do this? I could not find one.
	//   When you talk to a Yehat ship (YEHAT_SHIP) and start the rebellion,
	//   there is no battle following the comm. There is *never* a battle in
	//   an encounter with Rebels, but the group race_id (YEHAT_REBEL_SHIP)
	//   is different from Royalists (YEHAT_SHIP). There is *always* a battle
	//   in an encounter with Royalists.
	// TRANSLATION: "If the civil war has not started yet, or the player
	//   battled a ship -- bail."
	if (!GET_GAME_STATE (YEHAT_CIVIL_WAR) || EncounterRace >= 0)
		return; // not this time

	// Send Yehat groups to flee the system, but only if the player
	// has actually talked to a ship.
	for (hGroup = GetHeadLink (&GLOBAL (ip_group_q)); hGroup;
			hGroup = hNextGroup)
	{
		IP_GROUP *GroupPtr = LockIpGroup (&GLOBAL (ip_group_q), hGroup);
		hNextGroup = _GetSuccLink (GroupPtr);
		// IGNORE_FLAGSHIP was set in ipdisp.c:ip_group_collision()
		// during a collision with the flagship.
		if (GroupPtr->race_id == YEHAT_SHIP
				&& (GroupPtr->task & IGNORE_FLAGSHIP))
		{
			GroupPtr->task &= REFORM_GROUP;
			GroupPtr->task |= FLEE | IGNORE_FLAGSHIP;
			GroupPtr->dest_loc = 0;
		}
		UnlockIpGroup (&GLOBAL (ip_group_q), hGroup);
	}
}


