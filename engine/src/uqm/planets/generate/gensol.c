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

#include "genall.h"
#include "../lander.h"
#include "../lifeform.h"
#include "../planets.h"
#include "../../build.h"
#include "../../encount.h"
#include "../../globdata.h"
#include "../../gamestr.h"
#include "../../grpinfo.h"
#include "../../nameref.h"
#include "../../sounds.h"
#include "../../state.h"
#include "libs/mathlib.h"
#include "options.h"
#include "../../setup.h"
#include <math.h>

static bool GenerateSol_initNpcs (SOLARSYS_STATE *solarSys);
static bool GenerateSol_reinitNpcs (SOLARSYS_STATE *solarSys);
static bool GenerateSol_generatePlanets (SOLARSYS_STATE *solarSys);
static bool GenerateSol_generateMoons (SOLARSYS_STATE *solarSys,
		PLANET_DESC *planet);
static bool GenerateSol_generateName (const SOLARSYS_STATE *,
		const PLANET_DESC *world);
static bool GenerateSol_generateOrbital (SOLARSYS_STATE *solarSys,
		PLANET_DESC *world);
static COUNT GenerateSol_generateMinerals (const SOLARSYS_STATE *solarSys,
		const PLANET_DESC *world, COUNT whichNode, NODE_INFO *);
static COUNT GenerateSol_generateEnergy (const SOLARSYS_STATE *,
		const PLANET_DESC *world, COUNT whichNode, NODE_INFO *);
static COUNT GenerateSol_generateLife (const SOLARSYS_STATE *,
		const PLANET_DESC *world, COUNT whichNode, NODE_INFO *);
static bool GenerateSol_pickupEnergy (SOLARSYS_STATE *solarSys,
		PLANET_DESC *world, COUNT whichNode);

static int init_probe (void);
static void check_probe (void);


const GenerateFunctions generateSolFunctions = {
	/* .initNpcs         = */ GenerateSol_initNpcs,
	/* .reinitNpcs       = */ GenerateSol_reinitNpcs,
	/* .uninitNpcs       = */ GenerateDefault_uninitNpcs,
	/* .generatePlanets  = */ GenerateSol_generatePlanets,
	/* .generateMoons    = */ GenerateSol_generateMoons,
	/* .generateName     = */ GenerateSol_generateName,
	/* .generateOrbital  = */ GenerateSol_generateOrbital,
	/* .generateMinerals = */ GenerateSol_generateMinerals,
	/* .generateEnergy   = */ GenerateSol_generateEnergy,
	/* .generateLife     = */ GenerateSol_generateLife,
	/* .pickupMinerals   = */ GenerateDefault_pickupMinerals,
	/* .pickupEnergy     = */ GenerateSol_pickupEnergy,
	/* .pickupLife       = */ GenerateDefault_pickupLife,
};


static bool
GenerateSol_initNpcs (SOLARSYS_STATE *solarSys)
{
	if (optHeadStart)
		SET_GAME_STATE (PROBE_MESSAGE_DELIVERED, 1);
	GLOBAL (BattleGroupRef) = GET_GAME_STATE (URQUAN_PROBE_GRPOFFS);
	if (GLOBAL (BattleGroupRef) == 0 &&
			!GET_GAME_STATE (PROBE_MESSAGE_DELIVERED))
	{
		CloneShipFragment (URQUAN_DRONE_SHIP,
				&GLOBAL (npc_built_ship_q), 0);
		GLOBAL (BattleGroupRef) = PutGroupInfo (GROUPS_ADD_NEW, 1);
		ReinitQueue (&GLOBAL (npc_built_ship_q));
		SET_GAME_STATE (URQUAN_PROBE_GRPOFFS, GLOBAL (BattleGroupRef));
	}

	if (!init_probe ())
		GenerateDefault_initNpcs (solarSys);
	else if (SpaceMusicOK)
		findRaceSOI();

	return true;
}

static bool
GenerateSol_reinitNpcs (SOLARSYS_STATE *solarSys)
{
	if (GET_GAME_STATE (CHMMR_BOMB_STATE) != 3)
	{
		GenerateDefault_reinitNpcs (solarSys);
		check_probe ();
	}
	else
	{
		GLOBAL (BattleGroupRef) = 0;
		ReinitQueue (&GLOBAL (ip_group_q));
		assert (CountLinks (&GLOBAL (npc_built_ship_q)) == 0);
	}
	return true;
}

static bool
GenerateSol_generatePlanets (SOLARSYS_STATE *solarSys)
{
	COUNT planetI;

#define LANTERN_SEED 21590842L
	RandomContext_SeedRandom (SysGenRNG, LANTERN_SEED +
			(StarSeed ? optCustomSeed : 0));

	/* Beyond the Pale Door: The Lantern Sanctuary — 6 alien Pale Drift worlds
	 * (No Sol, no Earth, no Red Slave Shield!) */
	solarSys->SunDesc[0].NumPlanets = 6;
	for (planetI = 0; planetI < 6; ++planetI)
	{
		DWORD rand_val;
		UWORD word_val;
		PLANET_DESC *pCurDesc = &solarSys->PlanetDesc[planetI];

		pCurDesc->rand_seed = RandomContext_Random (SysGenRNG);
		rand_val = pCurDesc->rand_seed;
		word_val = LOWORD (rand_val);
		pCurDesc->angle = NORMALIZE_ANGLE ((COUNT)HIBYTE (word_val));

		switch (planetI)
		{
			case 0: /* Shards of Falay — fractured crystal-metal world rich in exotics */
				pCurDesc->data_index = SHATTERED_WORLD;
				pCurDesc->radius = EARTH_RADIUS * 42L / 100;
				pCurDesc->NumPlanets = 0;
				break;
			case 1: /* Beacon Hollow — opalescent inner sanctuary */
				pCurDesc->data_index = OPALESCENT_WORLD;
				pCurDesc->radius = EARTH_RADIUS * 75L / 100;
				pCurDesc->NumPlanets = 0;
				pCurDesc->angle =
						NORMALIZE_ANGLE (FULL_CIRCLE - pCurDesc->angle);
				break;
			case 2: /* Lantern Prime — unshielded luminous Sapphire world hosting The Lantern */
				pCurDesc->data_index = SAPPHIRE_WORLD;
				pCurDesc->radius = EARTH_RADIUS * 110L / 100;
				pCurDesc->NumPlanets = 2;
				break;
			case 3: /* Drifter's Veil — cyan QuasiSpace-mist gas giant with 3 moons */
				pCurDesc->data_index = CYA_GAS_GIANT;
				pCurDesc->radius = EARTH_RADIUS * 260L / 100;
				pCurDesc->NumPlanets = 3;
				break;
			case 4: /* Still Deep — eerie magnetized eddy world */
				pCurDesc->data_index = MAGNETIC_WORLD;
				pCurDesc->radius = EARTH_RADIUS * 420L / 100;
				pCurDesc->NumPlanets = 1;
				break;
			case 5: /* Quiet Rim — outer frozen world where Scout Clench's pod crash-landed */
				pCurDesc->data_index = FLUORESCENT_WORLD;
				pCurDesc->radius = EARTH_RADIUS * 610L / 100;
				pCurDesc->NumPlanets = 0;
				break;
		}
		pCurDesc->orb_speed = FULL_CIRCLE / (365.25 *
				pow((float)pCurDesc->radius / EARTH_RADIUS, 1.5));
		pCurDesc->location.x = COSINE (pCurDesc->angle, pCurDesc->radius);
		pCurDesc->location.y = SINE (pCurDesc->angle, pCurDesc->radius);
	}

	return true;
}

static bool
GenerateSol_generateMoons (SOLARSYS_STATE *solarSys, PLANET_DESC *planet)
{
	COUNT planetNr;
	DWORD rand_val;

	GenerateDefault_generateMoons (solarSys, planet);

	planetNr = planetIndex (solarSys, planet);
	switch (planetNr)
	{
		case 2: /* Moons of Lantern Prime */
		{
			COUNT angle;

			/* Moon 0: The Lantern of Falayalaralfali (Arilou Waystation) */
			solarSys->MoonDesc[0].data_index = HIERARCHY_STARBASE;
			solarSys->MoonDesc[0].radius = MIN_MOON_RADIUS;
			angle = HALF_CIRCLE + QUADRANT;
			solarSys->MoonDesc[0].location.x =
					COSINE (angle, solarSys->MoonDesc[0].radius);
			solarSys->MoonDesc[0].location.y =
					SINE (angle, solarSys->MoonDesc[0].radius);
			solarSys->MoonDesc[0].orb_speed = FULL_CIRCLE / 11.46;

			/* Moon 1: Lantern Tether (Arilou Rift Relay moon) */
			solarSys->MoonDesc[1].data_index = PELLUCID_WORLD;
			solarSys->MoonDesc[1].radius = MIN_MOON_RADIUS
					+ (4 - 1) * MOON_DELTA;
			rand_val = RandomContext_Random (SysGenRNG);
			angle = NORMALIZE_ANGLE (LOWORD (rand_val));
			solarSys->MoonDesc[1].location.x =
					COSINE (angle, solarSys->MoonDesc[1].radius);
			solarSys->MoonDesc[1].location.y =
					SINE (angle, solarSys->MoonDesc[1].radius);
			solarSys->MoonDesc[1].orb_speed = FULL_CIRCLE / 24.0;
			break;
		}
		case 3: /* Moons of Drifter's Veil */
			solarSys->MoonDesc[0].data_index = CYANIC_WORLD;
			solarSys->MoonDesc[0].orb_speed = FULL_CIRCLE / 3.5;
			solarSys->MoonDesc[1].data_index = AZURE_WORLD;
			solarSys->MoonDesc[1].orb_speed = FULL_CIRCLE / 7.2;
			solarSys->MoonDesc[2].data_index = EMERALD_WORLD;
			solarSys->MoonDesc[2].orb_speed = FULL_CIRCLE / 14.8;
			break;
		case 4: /* Moon of Still Deep */
			solarSys->MoonDesc[0].data_index = RADIOACTIVE_WORLD;
			solarSys->MoonDesc[0].orb_speed = FULL_CIRCLE / 9.4;
			break;
	}

	return true;
}

static bool
GenerateSol_generateName (const SOLARSYS_STATE *solarSys,
		const PLANET_DESC *world)
{
	COUNT planetNr = planetIndex (solarSys, world);

	utf8StringCopy (GLOBAL_SIS (PlanetName),
			sizeof (GLOBAL_SIS (PlanetName)),
			GAME_STRING (PLANET_NUMBER_BASE + planetNr));
	SET_GAME_STATE (BATTLE_PLANET,
			solarSys->PlanetDesc[planetNr].data_index);

	return true;
}

static bool
GenerateSol_generateOrbital (SOLARSYS_STATE *solarSys, PLANET_DESC *world)
{
	DWORD rand_val;
	COUNT planetNr;

	if (matchWorld (solarSys, world, 2, 0))
	{
		/* The Lantern of Falayalaralfali (Arilou Waystation) */
		PutGroupInfo (GROUPS_RANDOM, GROUP_SAVE_IP);
		ReinitQueue (&GLOBAL (ip_group_q));
		assert (CountLinks (&GLOBAL (npc_built_ship_q)) == 0);

		EncounterGroup = 0;
		GLOBAL (CurrentActivity) |= START_ENCOUNTER;
		SET_GAME_STATE (GLOBAL_FLAGS_AND_DATA, (BYTE)~0);

		return true;
	}

	DoPlanetaryAnalysis (&solarSys->SysInfo, world);
	rand_val = RandomContext_GetSeed (SysGenRNG);

	solarSys->SysInfo.PlanetInfo.ScanSeed[MINERAL_SCAN] = rand_val;
	GenerateMineralDeposits (&solarSys->SysInfo, GENERATE_ALL, NULL);
	rand_val = RandomContext_GetSeed (SysGenRNG);

	planetNr = planetIndex (solarSys, world);
	if (worldIsPlanet (solarSys, world))
	{
		switch (planetNr)
		{
			case 0: /* Shards of Falay */
				solarSys->SysInfo.PlanetInfo.AtmoDensity = 0;
				solarSys->SysInfo.PlanetInfo.PlanetDensity = 112;
				solarSys->SysInfo.PlanetInfo.PlanetRadius = 46;
				solarSys->SysInfo.PlanetInfo.AxialTilt = 14;
				solarSys->SysInfo.PlanetInfo.Weather = 0;
				solarSys->SysInfo.PlanetInfo.Tectonics = 2;
				solarSys->SysInfo.PlanetInfo.RotationPeriod = 310;
				solarSys->SysInfo.PlanetInfo.SurfaceTemperature = 94;
				break;
			case 1: /* Beacon Hollow */
				solarSys->SysInfo.PlanetInfo.AtmoDensity = 45;
				solarSys->SysInfo.PlanetInfo.PlanetDensity = 92;
				solarSys->SysInfo.PlanetInfo.PlanetRadius = 82;
				solarSys->SysInfo.PlanetInfo.AxialTilt = 19;
				solarSys->SysInfo.PlanetInfo.Weather = 2;
				solarSys->SysInfo.PlanetInfo.Tectonics = 1;
				solarSys->SysInfo.PlanetInfo.RotationPeriod = 220;
				solarSys->SysInfo.PlanetInfo.SurfaceTemperature = 48;
				break;
			case 2: /* Lantern Prime — Sapphire Arilou sanctuary world */
				solarSys->SysInfo.PlanetInfo.AtmoDensity = EARTH_ATMOSPHERE;
				solarSys->SysInfo.PlanetInfo.PlanetDensity = 96;
				solarSys->SysInfo.PlanetInfo.PlanetRadius = 104;
				solarSys->SysInfo.PlanetInfo.AxialTilt = 16;
				solarSys->SysInfo.PlanetInfo.Weather = 1;
				solarSys->SysInfo.PlanetInfo.Tectonics = 0;
				solarSys->SysInfo.PlanetInfo.RotationPeriod = 210;
				solarSys->SysInfo.PlanetInfo.SurfaceTemperature = 14;
				solarSys->SysInfo.PlanetInfo.ScanSeed[BIOLOGICAL_SCAN] = rand_val;
				break;
			case 3: /* Drifter's Veil — Cyan Gas Giant */
				solarSys->SysInfo.PlanetInfo.AtmoDensity = GAS_GIANT_ATMOSPHERE;
				solarSys->SysInfo.PlanetInfo.PlanetDensity = 22;
				solarSys->SysInfo.PlanetInfo.PlanetRadius = 960;
				solarSys->SysInfo.PlanetInfo.AxialTilt = 12;
				solarSys->SysInfo.PlanetInfo.Weather = 6;
				solarSys->SysInfo.PlanetInfo.Tectonics = 0;
				solarSys->SysInfo.PlanetInfo.RotationPeriod = 110;
				solarSys->SysInfo.PlanetInfo.SurfaceTemperature = -132;
				break;
			case 4: /* Still Deep — Magnetized Eddy World */
				solarSys->SysInfo.PlanetInfo.AtmoDensity = 12;
				solarSys->SysInfo.PlanetInfo.PlanetDensity = 135;
				solarSys->SysInfo.PlanetInfo.PlanetRadius = 74;
				solarSys->SysInfo.PlanetInfo.AxialTilt = 44;
				solarSys->SysInfo.PlanetInfo.Weather = 1;
				solarSys->SysInfo.PlanetInfo.Tectonics = 2;
				solarSys->SysInfo.PlanetInfo.RotationPeriod = 480;
				solarSys->SysInfo.PlanetInfo.SurfaceTemperature = -88;
				break;
			case 5: /* Quiet Rim — Scout Clench's crash-landed stowaway pod */
				if (!GET_GAME_STATE (FOUND_PLUTO_SPATHI))
				{
					LoadStdLanderFont (&solarSys->SysInfo.PlanetInfo);
					solarSys->PlanetSideFrame[1] =
							CaptureDrawable (
							LoadGraphic (SPAPLUTO_MASK_PMAP_ANIM));
					solarSys->SysInfo.PlanetInfo.DiscoveryString =
							CaptureStringTable (
							LoadStringTable (SPAPLUTO_STRTAB));
				}
				solarSys->SysInfo.PlanetInfo.AtmoDensity = 5;
				solarSys->SysInfo.PlanetInfo.PlanetDensity = 42;
				solarSys->SysInfo.PlanetInfo.PlanetRadius = 32;
				solarSys->SysInfo.PlanetInfo.AxialTilt = 78;
				solarSys->SysInfo.PlanetInfo.Weather = 0;
				solarSys->SysInfo.PlanetInfo.Tectonics = 0;
				solarSys->SysInfo.PlanetInfo.RotationPeriod = 920;
				solarSys->SysInfo.PlanetInfo.SurfaceTemperature = -182;
				break;
		}

		solarSys->SysInfo.PlanetInfo.SurfaceGravity =
				CalcGravity (&solarSys->SysInfo.PlanetInfo);

		/* Always procedurally render alien Pale Drift worlds (no Earth/Sol masks!) */
		LoadPlanet (NULL);
	}
	else
	{
		/* Moon of a Lantern Sanctuary planet */
		solarSys->SysInfo.PlanetInfo.AxialTilt = 0;
		solarSys->SysInfo.PlanetInfo.AtmoDensity = 0;
		solarSys->SysInfo.PlanetInfo.Weather = 0;
		solarSys->SysInfo.PlanetInfo.ScanSeed[BIOLOGICAL_SCAN] = rand_val;

		if (planetNr == 2)
		{
			/* Lantern Tether — Arilou Rift Relay moon */
			LoadStdLanderFont (&solarSys->SysInfo.PlanetInfo);
			solarSys->PlanetSideFrame[1] =
					CaptureDrawable (
					LoadGraphic (MOONBASE_MASK_PMAP_ANIM));
			solarSys->SysInfo.PlanetInfo.DiscoveryString =
					CaptureStringTable (
					LoadStringTable (MOONBASE_STRTAB));

			solarSys->SysInfo.PlanetInfo.PlanetDensity = 64;
			solarSys->SysInfo.PlanetInfo.PlanetRadius = 28;
			solarSys->SysInfo.PlanetInfo.Tectonics = 0;
			solarSys->SysInfo.PlanetInfo.RotationPeriod = 600;
			solarSys->SysInfo.PlanetInfo.SurfaceTemperature = -24;
		}
		else
		{
			solarSys->SysInfo.PlanetInfo.PlanetDensity = 55;
			solarSys->SysInfo.PlanetInfo.PlanetRadius = 30;
			solarSys->SysInfo.PlanetInfo.Tectonics = 1;
			solarSys->SysInfo.PlanetInfo.RotationPeriod = 840;
			solarSys->SysInfo.PlanetInfo.SurfaceTemperature = -140;
		}

		solarSys->SysInfo.PlanetInfo.SurfaceGravity =
				CalcGravity (&solarSys->SysInfo.PlanetInfo);

		LoadPlanet (NULL);
	}

	return true;
}

static COUNT
GenerateSol_generateMinerals (const SOLARSYS_STATE *solarSys,
		const PLANET_DESC *world, COUNT whichNode, NODE_INFO *info)
{
	if (matchWorld (solarSys, world, 0, MATCH_PLANET))
	{
		/* Shards of Falay: rich exotic & radioactive crystal deposits */
		return CustomMineralDeposits (&solarSys->SysInfo, whichNode, info,
				8, RADIOACTIVE_COMPOUNDS, MEDIUM);
	}
	return GenerateMineralDeposits (&solarSys->SysInfo, whichNode, info);
}


static COUNT
GenerateSol_generateEnergy (const SOLARSYS_STATE *solarSys,
		const PLANET_DESC *world, COUNT whichNode, NODE_INFO *info)
{
	if (matchWorld (solarSys, world, 5, MATCH_PLANET))
	{
		/* Quiet Rim: Scout Clench's stowaway Spathi escape pod */
		if (GET_GAME_STATE (FOUND_PLUTO_SPATHI))
			return 0;

		if (info)
		{
			info->loc_pt.x = RES_SCALE (40);
			info->loc_pt.y = MAP_HEIGHT - RES_SCALE (20);
		}
		return 1;
	}

	if (matchWorld (solarSys, world, 2, 1))
	{
		/* Lantern Tether: Arilou Rift Relay diagnostic pylon */
		if (info)
		{
			info->loc_pt.x = SCALED_MAP_WIDTH * 3 / 4;
			info->loc_pt.y = MAP_HEIGHT * 1 / 4;
		}
		return 1;
	}

	(void) whichNode;
	return 0;
}

static bool
GenerateSol_pickupEnergy (SOLARSYS_STATE *solarSys, PLANET_DESC *world,
		COUNT whichNode)
{
	if (matchWorld (solarSys, world, 5, MATCH_PLANET))
	{
		/* Found Scout Clench's stowaway pod on Quiet Rim — hail him without killing crew! */
		assert (!GET_GAME_STATE (FOUND_PLUTO_SPATHI) && whichNode == 0);

		SET_GAME_STATE (FOUND_PLUTO_SPATHI, 1);
		GenerateDefault_landerReport (solarSys);
		SetLanderTakeoff ();
		return false;
	}

	if (matchWorld (solarSys, world, 2, 1))
	{
		/* Lantern Tether Rift Relay: read diagnostic report cleanly */
		GenerateDefault_landerReport (solarSys);
		return false;
	}

	(void) whichNode;
	return false;
}

static COUNT
GenerateSol_generateLife (const SOLARSYS_STATE *solarSys,
		const PLANET_DESC *world, COUNT whichNode, NODE_INFO *info)
{
	if (matchWorld (solarSys, world, 2, MATCH_PLANET))
	{
		/* Lantern Prime: luminescent Drift fauna for early Melnorme bio-data! */
		return GenerateDefault_generateLife (solarSys, world, whichNode, info);
	}
	return 0;
}


static int
init_probe (void)
{
	HIPGROUP hGroup;

	if (!GET_GAME_STATE (PROBE_MESSAGE_DELIVERED)
			&& GetGroupInfo (GLOBAL (BattleGroupRef), GROUP_INIT_IP)
			&& (hGroup = GetHeadLink (&GLOBAL (ip_group_q))))
	{
		IP_GROUP *GroupPtr;

		GroupPtr = LockIpGroup (&GLOBAL (ip_group_q), hGroup);
		GroupPtr->task = IN_ORBIT;
		GroupPtr->sys_loc = 2 + 1; /* orbitting earth */
		GroupPtr->dest_loc = 2 + 1; /* orbitting earth */
		GroupPtr->loc.x = 0;
		GroupPtr->loc.y = 0;
		GroupPtr->group_counter = 0;
		UnlockIpGroup (&GLOBAL (ip_group_q), hGroup);

		return 1;
	}
	else
		return 0;
}

static void
check_probe (void)
{
	HIPGROUP hGroup;
	IP_GROUP *GroupPtr;

	if (!GLOBAL (BattleGroupRef))
		return; // nothing to check

	hGroup = GetHeadLink (&GLOBAL (ip_group_q));
	if (!hGroup)
		return; // still nothing to check

	GroupPtr = LockIpGroup (&GLOBAL (ip_group_q), hGroup);
	// REFORM_GROUP was set in ipdisp.c:ip_group_collision()
	// during a collision with the flagship.
	if (GroupPtr->race_id == URQUAN_DRONE_SHIP
			&& (GroupPtr->task & REFORM_GROUP))
	{
		// We just want the probe to take off as fast as possible,
		// so clear out REFORM_GROUP
		GroupPtr->task = FLEE | IGNORE_FLAGSHIP;
		GroupPtr->dest_loc = 0;
	}
	UnlockIpGroup (&GLOBAL (ip_group_q), hGroup);
}
