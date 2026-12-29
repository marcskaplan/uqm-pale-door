/*
 *  Pale Drift 8.0 / 10.0 — Extended Flagship Arsenal & Trader Krell Tech Progression
 */

#include "pd8_modules.h"
#include "pd9_wonders.h"
#include "pd21_barter.h"
#include "globdata.h"
#include "planets/planets.h"
#include "libs/graphics/gfx_common.h"

#include <stddef.h>

/* Matches TechId_t ordering in comm/melnorm/melnorm.c (0..12) */
enum
{
	KTECH_BLASTER = 0,
	KTECH_LANDER_SPEED,
	KTECH_ANTIMISSILE,
	KTECH_SHIELD_BIO,
	KTECH_LANDER_CARGO,
	KTECH_BIGFUELTANK,
	KTECH_LANDER_RAPIDFIRE,
	KTECH_SHIELD_QUAKE,
	KTECH_TRACKING,
	KTECH_SHIELD_LIGHTNING,
	KTECH_SHIELD_HEAT,
	KTECH_CANNON,
	KTECH_FURNACE,
	KTECH_COUNT
};

static const PD8_ModuleDef g_pd8_modules[PD8_MOD_COUNT] =
{
	/* ---- Category A: 10 New Weapon Archetypes ---- */
	{
		PD8_WEAP_PHASE_NEEDLE,
		"Whisper Needle",
		"WHISPER NEEDLE",
		"whisper",
		"STEALTH WEAPON",
		"DART  ECHO:0",
		"Silent Phase Dart (Echo 0)",
		"TAC: WHISPER NEEDLE -- ZERO ECHO SIGNATURE.",
		GUN_WEAPON, 80, 240, 255, 1500, 0, TRUE, KTECH_BLASTER
	},
	{
		PD8_WEAP_RAIL_SLING,
		"Mass-Driver Rail",
		"MASS RAILGUN",
		"railgun",
		"KINETIC WEAPON",
		"RAIL ECHO:+1",
		"Fast Kinetic Rail Slug (Echo +1)",
		"TAC: RAIL CAPACITORS CHARGED -- CLEAN KINETICS.",
		GUN_WEAPON, 255, 220, 100, 2500, +1, TRUE, KTECH_BLASTER
	},
	{
		PD8_WEAP_ION_PULSE,
		"Arc-Ion Disruptor",
		"ARC-ION PULSE",
		"arc-ion",
		"EMP WEAPON",
		"EMP  ECHO:+1",
		"Energy-Drain EMP Bolt (Echo +1)",
		"ENG: ARC-ION COILS HUMMING AT LOW HARMONIC.",
		BLASTER_WEAPON, 90, 175, 255, 3000, +1, TRUE, KTECH_BLASTER
	},
	{
		PD8_WEAP_GRAV_FLAK,
		"Gravity Flak Pod",
		"GRAV FLAK",
		"g-flak",
		"BURST WEAPON",
		"FLAK ECHO:+2",
		"5-Shard Shrapnel Burst (Echo +2)",
		"TAC: GRAV-FLAK POD ONLINE -- SHRAPNEL ARMED!",
		BLASTER_WEAPON, 255, 165, 60, 3500, +2, TRUE, KTECH_BIGFUELTANK
	},
	{
		PD8_WEAP_ECHO_BEAM,
		"Rift Harmonic Beam",
		"HARMONIC BEAM",
		"h-beam",
		"BEAM WEAPON",
		"BEAM ECHO:+2",
		"Instant Harmonic Laser (Echo +2)",
		"CREW: THAT BEAM SINGS THE EXACT RIFT PITCH!",
		BLASTER_WEAPON, 255, 95, 130, 4500, +2, TRUE, KTECH_SHIELD_QUAKE
	},
	{
		PD8_WEAP_VOID_TORP,
		"Amber Seeker Torp",
		"AMBER SEEKER",
		"seeker",
		"HOMING WEAPON",
		"HOM  ECHO:+2",
		"Homing Amber Torpedo (Echo +2)",
		"HELM: AMBER SEEKERS LOCKED -- PULLED FROM BELOW.",
		CANNON_WEAPON, 255, 185, 45, 4500, +2, TRUE, KTECH_TRACKING
	},
	{
		PD8_WEAP_STATIC_WEB,
		"Static Lullaby Gun",
		"LULLABY GUN",
		"lullaby",
		"STEALTH WEAPON",
		"HUSH ECHO:-1",
		"Stealth Slowing Bolt (Echo -1)",
		"CREW: CULT WHITE-NOISE BARREL QUIETED THE HULL!",
		GUN_WEAPON, 185, 165, 255, 3500, -1, TRUE, KTECH_SHIELD_BIO
	},
	{
		PD8_WEAP_SOLAR_FLARE,
		"Corona Nova Mortar",
		"CORONA MORTAR",
		"corona",
		"HEAVY WEAPON",
		"NOVA ECHO:+3",
		"6-Way Solar Nova Burst (Echo +3)",
		"LALEEL: OH DEAR -- DOWNSTAIRS HEARD THAT MORTAR!",
		CANNON_WEAPON, 255, 110, 40, 5500, +3, TRUE, KTECH_SHIELD_HEAT
	},
	{
		PD8_WEAP_CHMMR_LANCE,
		"Lattice Prism Ray",
		"PRISM LANCE",
		"prism",
		"ARCHITECT BEAM",
		"PRSM ECHO:+2",
		"Architect Beam + Bolts (Echo +2)",
		"ENG: CHMMR LATTICE PRISM ALIGNED TO MK II!",
		CANNON_WEAPON, 70, 255, 220, 6000, +2, TRUE, KTECH_CANNON
	},
	{
		PD8_WEAP_ABYSSAL_MAW,
		"Abyssal Rift Cannon",
		"ABYSSAL MAW",
		"abyssal",
		"SUPERWEAPON",
		"RIFT ECHO:+3",
		"8-Way Rift Superweapon (Echo +3)",
		"CREW: ABYSSAL MAW SCREAMING -- BELOW IS AWAKE!",
		CANNON_WEAPON, 225, 70, 255, 7500, +3, TRUE, KTECH_CANNON
	},

	/* ---- Category B: 4 New Special / Defense Systems ---- */
	{
		PD8_SPEC_PHASE_CLOAK,
		"Lullaby Cloak Field",
		"LULLABY CLOAK",
		"cloak",
		"STEALTH SPECIAL",
		"CLOK ECHO:-2",
		"Phase Evade + Stealth (Echo -2)",
		"HELM: PHASE CLOAK DAMPED HULL ECHO BY -2!",
		ANTIMISSILE_DEFENSE, 140, 255, 210, 4000, -2, FALSE, KTECH_ANTIMISSILE
	},
	{
		PD8_SPEC_EMP_NOVA,
		"EMP Shockwave Ring",
		"EMP NOVA",
		"emp",
		"DEFENSE SPECIAL",
		"EMP  ECHO:+2",
		"360 EMP Missile Wipe (Echo +2)",
		"TAC: 360 EMP RING READY TO STRIP INCOMING SALVOS.",
		ANTIMISSILE_DEFENSE, 90, 200, 255, 4500, +2, FALSE, KTECH_LANDER_RAPIDFIRE
	},
	{
		PD8_SPEC_SHIELD_DOME,
		"Aegis Barrier Dome",
		"AEGIS DOME",
		"aegis",
		"SHIELD SPECIAL",
		"SHLD ECHO:+1",
		"Shield + Point-Defense (Echo +1)",
		"ENG: AEGIS BARRIER DOME REINFORCING HULL RIBS.",
		ANTIMISSILE_DEFENSE, 110, 240, 150, 4000, +1, FALSE, KTECH_ANTIMISSILE
	},
	{
		PD8_SPEC_DRONE_BAY,
		"Lantern Fighter Bay",
		"DRONE BAY",
		"drones",
		"CARRIER SPECIAL",
		"DRON ECHO:+2",
		"Launches 3 Seeker Drones (+2)",
		"LALEEL: MY OLD LANTERN DRONES STILL FLY TRUE.",
		ANTIMISSILE_DEFENSE, 255, 215, 90, 5000, +2, FALSE, KTECH_TRACKING
	},

	/* ---- Category C: 3 Dedicated Stealth / Echo Dampers ---- */
	{
		PD8_STEALTH_BAFFLE,
		"Lead-Mesh Baffle",
		"LEAD BAFFLE",
		"baffle",
		"STEALTH DAMPER",
		"BAFL ECHO:-2",
		"Faraday Echo Damper (Echo -2)",
		"ENG: VANCE'S LEAD-MESH CUT ECHO SIGNATURE BY -2.",
		STORAGE_BAY, 110, 235, 195, 1500, -2, FALSE, KTECH_LANDER_SPEED
	},
	{
		PD8_STEALTH_LULLABY,
		"Static Lullaby Coil",
		"LULLABY COIL",
		"hush",
		"STEALTH DAMPER",
		"HUSH ECHO:-3",
		"Deep Echo Silencer (Echo -3)",
		"CREW: WHITE-NOISE COIL HUSHED THE RIFT RINGING!",
		TRACKING_SYSTEM, 175, 155, 255, 2500, -3, FALSE, KTECH_LANDER_CARGO
	},
	{
		PD8_STEALTH_NULL_SKIN,
		"Orz Fold-Skin Hull",
		"ORZ FOLD-SKIN",
		"foldskin",
		"STEALTH + AGIL",
		"FOLD ECHO:-3",
		"Fold-Skin + Agility (Echo -3)",
		"HELM: ORZ FOLD-SKIN SHIMMERING -- ECHO -3, +TURN!",
		SHIVA_FURNACE, 210, 120, 255, 4000, -3, FALSE, KTECH_SHIELD_LIGHTNING
	},

	/* ---- Category D: 5 New Utility / Reactor / Logistics Systems ---- */
	{
		PD8_UTIL_AMBER_CORE,
		"Amber Zero-Point Core",
		"AMBER CORE",
		"amber",
		"REACTOR + REFINE",
		"2XRG ECHO:+1",
		"2x Regen + Refinery (Echo +1)",
		"ENG: AMBER CORE ONLINE -- +2 REGEN & REFINERY!",
		SHIVA_FURNACE, 255, 190, 65, 5000, +1, FALSE, KTECH_FURNACE
	},
	{
		PD8_UTIL_QUASI_TANK,
		"Deep-Drift MegaTank",
		"DRIFT MEGATANK",
		"mtank",
		"SILENT FUEL",
		"150F  ECHO:0",
		"+150 Fuel Capacity (Echo 0)",
		"ENG: DEEP-DRIFT MEGATANK -- +150 FUEL, ZERO ECHO!",
		HIGHEFF_FUELSYS, 70, 215, 255, 2000, 0, FALSE, KTECH_BIGFUELTANK
	},
	{
		PD8_UTIL_BIO_CRYO,
		"Xenobiology Cryo-Pod",
		"CRYO-POD",
		"cryo",
		"SILENT CREW",
		"+75C  ECHO:0",
		"+75 Crew Berths (Echo 0)",
		"MED: CRYO-POD ONLINE -- 75 BERTHS, ZERO ECHO.",
		CREW_POD, 120, 255, 150, 2500, 0, FALSE, KTECH_SHIELD_BIO
	},
	{
		PD8_UTIL_ORE_COMPRESS,
		"Bulk Compress Hold",
		"COMPRESS HOLD",
		"chold",
		"CARGO + REFINE",
		"1000T ECHO:0",
		"+1000kT Ore + Refinery (Echo 0)",
		"ENG: 1000KT COMPRESS HOLD + FUEL REFINERY READY!",
		STORAGE_BAY, 240, 200, 110, 1500, 0, FALSE, KTECH_LANDER_SPEED
	},
	{
		PD8_UTIL_SCAN_ARRAY,
		"Ghost-Echo Scanner",
		"ECHO SCANNER",
		"gscan",
		"ASTROLABE II",
		"+AIM ECHO:-1",
		"Astrolabe II + Aim (Echo -1)",
		"TAC: ECHO SCANNER + ASTROLABE MK II STARMAP ONLINE!",
		TRACKING_SYSTEM, 130, 255, 235, 2000, -1, FALSE, KTECH_TRACKING
	},
};

static BOOLEAN
HasKrellTech (int techId)
{
	switch (techId)
	{
		case KTECH_BLASTER:
			return (GLOBAL (ModuleCost[BLASTER_WEAPON]) != 0) ? TRUE : FALSE;
		case KTECH_LANDER_SPEED:
			return GET_GAME_STATE (IMPROVED_LANDER_SPEED) ? TRUE : FALSE;
		case KTECH_ANTIMISSILE:
			return (GLOBAL (ModuleCost[ANTIMISSILE_DEFENSE]) != 0) ? TRUE : FALSE;
		case KTECH_SHIELD_BIO:
			return ((GET_GAME_STATE (LANDER_SHIELDS) & (1 << BIOLOGICAL_DISASTER)) != 0) ? TRUE : FALSE;
		case KTECH_LANDER_CARGO:
			return GET_GAME_STATE (IMPROVED_LANDER_CARGO) ? TRUE : FALSE;
		case KTECH_BIGFUELTANK:
			return (GLOBAL (ModuleCost[HIGHEFF_FUELSYS]) != 0) ? TRUE : FALSE;
		case KTECH_LANDER_RAPIDFIRE:
			return GET_GAME_STATE (IMPROVED_LANDER_SHOT) ? TRUE : FALSE;
		case KTECH_SHIELD_QUAKE:
			return ((GET_GAME_STATE (LANDER_SHIELDS) & (1 << EARTHQUAKE_DISASTER)) != 0) ? TRUE : FALSE;
		case KTECH_TRACKING:
			return (GLOBAL (ModuleCost[TRACKING_SYSTEM]) != 0) ? TRUE : FALSE;
		case KTECH_SHIELD_LIGHTNING:
			return ((GET_GAME_STATE (LANDER_SHIELDS) & (1 << LIGHTNING_DISASTER)) != 0) ? TRUE : FALSE;
		case KTECH_SHIELD_HEAT:
			return ((GET_GAME_STATE (LANDER_SHIELDS) & (1 << LAVASPOT_DISASTER)) != 0) ? TRUE : FALSE;
		case KTECH_CANNON:
			return (GLOBAL (ModuleCost[CANNON_WEAPON]) != 0) ? TRUE : FALSE;
		case KTECH_FURNACE:
			return (GLOBAL (ModuleCost[SHIVA_FURNACE]) != 0) ? TRUE : FALSE;
		default:
			return FALSE;
	}
}

BOOLEAN
PD8_IsExtendedModule (BYTE id)
{
	return (id >= PD8_MOD_FIRST && id <= PD8_MOD_LAST) ? TRUE : FALSE;
}

BOOLEAN
PD8_IsAnyWeapon (BYTE id)
{
	if (id >= GUN_WEAPON && id <= CANNON_WEAPON)
		return TRUE;
	if (PD8_IsExtendedModule (id))
		return g_pd8_modules[id - PD8_MOD_FIRST].isWeapon;
	return FALSE;
}

BOOLEAN
PD8_IsModuleUnlocked (BYTE id)
{
	if (id < NUM_PURCHASE_MODULES)
		return (GLOBAL (ModuleCost[id]) != 0) ? TRUE : FALSE;
	if (PD8_IsExtendedModule (id))
	{
		if (PD21_IsFactionExclusiveModule (id))
			return PD21_IsFactionTechUnlocked (id);
		return HasKrellTech (g_pd8_modules[id - PD8_MOD_FIRST].krellTechId);
	}
	return FALSE;
}

int
PD8_GetUnlockedKrellTechCount (void)
{
	int i, n = 0;
	for (i = 0; i < KTECH_COUNT; ++i)
	{
		if (HasKrellTech (i))
			++n;
	}
	return n;
}

const char *
PD8_GetKrellTechBonusDesc (int techId)
{
	switch (techId)
	{
		case KTECH_BLASTER:
			return "Singular Lance + Whisper Needle, Mass Railgun & Arc-Ion Pulse";
		case KTECH_LANDER_SPEED:
			return "High-Speed Lander Drive (+50% Surface Speed)";
		case KTECH_ANTIMISSILE:
			return "Antimatter Bomb + Aegis Barrier Dome";
		case KTECH_SHIELD_BIO:
			return "Lander Biological Hazard Shield";
		case KTECH_LANDER_CARGO:
			return "Expanded Lander Cargo Hold (2x Surface Capacity)";
		case KTECH_BIGFUELTANK:
			return "Quasi FuelPod + Deep-Drift MegaTank & Gravity Flak Pod";
		case KTECH_LANDER_RAPIDFIRE:
			return "Rapid-Fire Lander Stunner + EMP Shockwave Ring";
		case KTECH_SHIELD_QUAKE:
			return "Lander Tectonic & Harmonic Quake Shield";
		case KTECH_TRACKING:
			return "Phase-Lock AI + Ghost-Echo Scanner, Amber Seeker & Drone Bay";
		case KTECH_SHIELD_LIGHTNING:
			return "Lander Electrical Storm & Refraction Shield";
		case KTECH_SHIELD_HEAT:
			return "Lander Thermal Shield + Corona Nova Mortar";
		case KTECH_CANNON:
			return "Hellfire Plasma Cannon (4-Way Heavy Nova)";
		case KTECH_FURNACE:
			return "Veshari Core Reactor (High Regen + Ore Refinery)";
		default:
			return "";
	}
}

void
PD8_UnlockAllKrellTech (void)
{
	GLOBAL (ModuleCost[BLASTER_WEAPON]) = 4000 / MODULE_COST_SCALE;
	GLOBAL (ModuleCost[ANTIMISSILE_DEFENSE]) = 4000 / MODULE_COST_SCALE;
	GLOBAL (ModuleCost[HIGHEFF_FUELSYS]) = 1000 / MODULE_COST_SCALE;
	GLOBAL (ModuleCost[TRACKING_SYSTEM]) = 5000 / MODULE_COST_SCALE;
	GLOBAL (ModuleCost[CANNON_WEAPON]) = 6000 / MODULE_COST_SCALE;
	GLOBAL (ModuleCost[SHIVA_FURNACE]) = 4000 / MODULE_COST_SCALE;
	SET_GAME_STATE (IMPROVED_LANDER_SPEED, 1);
	SET_GAME_STATE (IMPROVED_LANDER_CARGO, 1);
	SET_GAME_STATE (IMPROVED_LANDER_SHOT, 1);
	SET_GAME_STATE (LANDER_SHIELDS,
			(1 << BIOLOGICAL_DISASTER)
			| (1 << EARTHQUAKE_DISASTER)
			| (1 << LIGHTNING_DISASTER)
			| (1 << LAVASPOT_DISASTER));
}

const PD8_ModuleDef *
PD8_GetModuleDef (BYTE id)
{
	if (!PD8_IsExtendedModule (id))
		return NULL;
	return &g_pd8_modules[id - PD8_MOD_FIRST];
}

DWORD
PD8_GetModuleBaseCostRU (BYTE id)
{
	if (id < NUM_PURCHASE_MODULES)
	{
		if (GLOBAL (ModuleCost[id]) != 0)
			return (DWORD)GLOBAL (ModuleCost[id]) * MODULE_COST_SCALE;
		/* Fallback refund value if a preset-mounted module is stripped before tech unlock */
		switch (id)
		{
			case BLASTER_WEAPON:      return 4000;
			case ANTIMISSILE_DEFENSE: return 4000;
			case HIGHEFF_FUELSYS:     return 1000;
			case TRACKING_SYSTEM:     return 5000;
			case CANNON_WEAPON:       return 6000;
			case SHIVA_FURNACE:       return 4000;
			default:                  return 0;
		}
	}
	if (PD8_IsExtendedModule (id))
		return (DWORD)g_pd8_modules[id - PD8_MOD_FIRST].costRU;
	return 0;
}

DWORD
PD8_GetModuleCostRU (BYTE id)
{
	if (!PD8_IsModuleUnlocked (id))
		return 0;
	return PD8_GetModuleBaseCostRU (id);
}

const char *
PD8_GetModuleName (BYTE id)
{
	if (PD8_IsExtendedModule (id))
		return g_pd8_modules[id - PD8_MOD_FIRST].name;
	switch (id)
	{
		case PLANET_LANDER:       return "Drift Lander";
		case FUSION_THRUSTER:     return "Rift Thruster";
		case TURNING_JETS:        return "Gyro Vanes";
		case CREW_POD:            return "Stasis Pod";
		case STORAGE_BAY:         return "Salvage Bay";
		case FUEL_TANK:           return "Fuel Cell";
		case HIGHEFF_FUELSYS:     return "Quasi FuelPod";
		case DYNAMO_UNIT:         return "Drift Refinery";
		case SHIVA_FURNACE:       return "Veshari Core";
		case GUN_WEAPON:          return "Rift Repeater";
		case BLASTER_WEAPON:      return "Singular Lance";
		case CANNON_WEAPON:       return "Hellfire Plasma";
		case TRACKING_SYSTEM:     return "Phase-Lock AI";
		case ANTIMISSILE_DEFENSE: return "Antimatter Bomb";
		default:                  return "Empty";
	}
}

const char *
PD8_GetModuleShortName (BYTE id)
{
	if (PD8_IsExtendedModule (id))
		return g_pd8_modules[id - PD8_MOD_FIRST].shortName;
	return PD8_GetModuleName (id);
}

const char *
PD8_GetWeaponLabel (BYTE id)
{
	if (PD8_IsExtendedModule (id) && g_pd8_modules[id - PD8_MOD_FIRST].isWeapon)
		return g_pd8_modules[id - PD8_MOD_FIRST].weaponShort;
	return NULL;
}

const char *
PD8_GetModuleStatLine (BYTE id)
{
	if (PD8_IsExtendedModule (id))
		return g_pd8_modules[id - PD8_MOD_FIRST].statLine;
	switch (id)
	{
		case CREW_POD:            return "+50 CREW    ECHO:0";
		case STORAGE_BAY:         return "+500KT ORE  ECHO:0";
		case FUEL_TANK:           return "+50 FUEL    ECHO:0";
		case HIGHEFF_FUELSYS:     return "+100 FUEL   ECHO:+1";
		case DYNAMO_UNIT:         return "REFINERY    ECHO:+1";
		case SHIVA_FURNACE:       return "CORE REGEN  ECHO:+2";
		case GUN_WEAPON:          return "LIGHT BOLT  ECHO:0";
		case BLASTER_WEAPON:      return "TWIN SPARK  ECHO:+2";
		case CANNON_WEAPON:       return "4-WAY NOVA  ECHO:+2";
		case TRACKING_SYSTEM:     return "HOMING AI   ECHO:+1";
		case ANTIMISSILE_DEFENSE: return "6-WAY BOMB  ECHO:+2";
		default:                  return "";
	}
}

const char *
PD8_GetModuleBannerDesc (BYTE id)
{
	if (PD8_IsExtendedModule (id))
		return g_pd8_modules[id - PD8_MOD_FIRST].bannerDesc;
	switch (id)
	{
		case PLANET_LANDER:       return "DRIFT LANDER: Surface Survey Pod";
		case FUSION_THRUSTER:     return "RIFT THRUSTER: Increases Cruise Speed";
		case TURNING_JETS:        return "GYRO VANES: Faster Ship Turning";
		case CREW_POD:            return "STASIS POD: +50 Crew Berths (Echo 0)";
		case STORAGE_BAY:         return "SALVAGE BAY: +500kT Ore Hold (Echo 0)";
		case FUEL_TANK:           return "FUEL CELL: +50 Fuel Capacity (Echo 0)";
		case HIGHEFF_FUELSYS:     return "QUASI FUELPOD: +100 Fuel (Echo +1)";
		case DYNAMO_UNIT:         return "Ore-to-Fuel Refinery + Regen";
		case SHIVA_FURNACE:       return "High Energy Regen (Echo +2)";
		case GUN_WEAPON:          return "Light Plasma Bolt (Echo 0)";
		case BLASTER_WEAPON:      return "Twin Spark Bolt (Echo +2)";
		case CANNON_WEAPON:       return "4-Way Hellfire Nova (Echo +2)";
		case TRACKING_SYSTEM:     return "Homing Targeting AI (Echo +1)";
		case ANTIMISSILE_DEFENSE: return "6-Way Antimatter Blast (+2)";
		default:                  return "";
	}
}

SBYTE
PD8_GetModuleEchoDelta (BYTE id)
{
	if (PD8_IsExtendedModule (id))
		return g_pd8_modules[id - PD8_MOD_FIRST].echoDelta;
	switch (id)
	{
		case BLASTER_WEAPON:
		case CANNON_WEAPON:
		case ANTIMISSILE_DEFENSE:
		case SHIVA_FURNACE:
			return +2;
		case TRACKING_SYSTEM:
		case DYNAMO_UNIT:
		case HIGHEFF_FUELSYS:
			return +1;
		default:
			return 0;
	}
}

BYTE
PD8_GetModuleProxySprite (BYTE id)
{
	if (PD8_IsExtendedModule (id))
		return g_pd8_modules[id - PD8_MOD_FIRST].proxySprite;
	return id;
}

Color
PD8_GetModuleAccentColor (BYTE id)
{
	if (PD8_IsExtendedModule (id))
	{
		const PD8_ModuleDef *d = &g_pd8_modules[id - PD8_MOD_FIRST];
		return BUILD_COLOR_RGBA (d->r, d->g, d->b, 0xFF);
	}
	return BUILD_COLOR_RGBA (0xA0, 0xD8, 0xFF, 0xFF);
}

const char *
PD8_GetModuleInstallMsg (BYTE id)
{
	if (PD8_IsExtendedModule (id))
		return g_pd8_modules[id - PD8_MOD_FIRST].installMsg;
	return NULL;
}

/* Ordered circular catalog of all 33 hull modules (11 classic + 22 Pale Drift 8.0) */
static const BYTE g_hull_catalog[11 + PD8_MOD_COUNT] =
{
	/* 11 Classic / Pale Drift 5.0 modules */
	CREW_POD, STORAGE_BAY, FUEL_TANK, HIGHEFF_FUELSYS,
	DYNAMO_UNIT, SHIVA_FURNACE, GUN_WEAPON, BLASTER_WEAPON,
	CANNON_WEAPON, TRACKING_SYSTEM, ANTIMISSILE_DEFENSE,
	/* 10 Pale Drift 8.0 Weapon Archetypes */
	PD8_WEAP_PHASE_NEEDLE, PD8_WEAP_RAIL_SLING, PD8_WEAP_ION_PULSE,
	PD8_WEAP_GRAV_FLAK, PD8_WEAP_ECHO_BEAM, PD8_WEAP_VOID_TORP,
	PD8_WEAP_STATIC_WEB, PD8_WEAP_SOLAR_FLARE, PD8_WEAP_CHMMR_LANCE,
	PD8_WEAP_ABYSSAL_MAW,
	/* 4 Pale Drift 8.0 Special / Defense Systems */
	PD8_SPEC_PHASE_CLOAK, PD8_SPEC_EMP_NOVA,
	PD8_SPEC_SHIELD_DOME, PD8_SPEC_DRONE_BAY,
	/* 3 Pale Drift 8.0 Stealth & Echo Dampers */
	PD8_STEALTH_BAFFLE, PD8_STEALTH_LULLABY, PD8_STEALTH_NULL_SKIN,
	/* 5 Pale Drift 8.0 Utility / Logistics Modules */
	PD8_UTIL_AMBER_CORE, PD8_UTIL_QUASI_TANK, PD8_UTIL_BIO_CRYO,
	PD8_UTIL_ORE_COMPRESS, PD8_UTIL_SCAN_ARRAY,
};

int
PD8_GetTotalHullModules (void)
{
	return (int)(sizeof (g_hull_catalog) / sizeof (g_hull_catalog[0]));
}

int
PD8_GetUnlockedHullModuleCount (void)
{
	int i, total = PD8_GetTotalHullModules (), n = 0;
	for (i = 0; i < total; ++i)
	{
		if (PD8_IsModuleUnlocked (g_hull_catalog[i]))
			++n;
	}
	return n;
}

BYTE
PD8_NextOutfitModule (BYTE cur, int dir, COUNT slotIndex)
{
	int total = PD8_GetTotalHullModules ();
	int idx = 0;
	int i, tries;
	BOOLEAN allowWeapons = (slotIndex == 0 || slotIndex >= 13) ? TRUE : FALSE;

	for (i = 0; i < total; ++i)
	{
		if (g_hull_catalog[i] == cur)
		{
			idx = i;
			break;
		}
	}

	for (tries = 0; tries < total; ++tries)
	{
		BYTE cand;
		idx += (dir >= 0) ? 1 : -1;
		if (idx >= total)
			idx = 0;
		else if (idx < 0)
			idx = total - 1;

		cand = g_hull_catalog[idx];
		if (PD8_GetModuleCostRU (cand) == 0)
			continue;
		if (!allowWeapons && PD8_IsAnyWeapon (cand))
			continue;
		return cand;
	}
	return cur;
}

int
PD8_GetAstrolabeLevel (void)
{
	int level = 0;
	int i;

	if (PD9_GetActiveChassis () == PD9_CHASSIS_PRISM)
		return 2;

	for (i = 0; i < NUM_MODULE_SLOTS; ++i)
	{
		BYTE m = GLOBAL_SIS (ModuleSlots[i]);
		if (m == TRACKING_SYSTEM
				|| m == PD8_UTIL_SCAN_ARRAY
				|| m == PD8_UTIL_AMBER_CORE)
		{
			return 2;
		}
		if (m == DYNAMO_UNIT
				|| m == SHIVA_FURNACE
				|| m == HIGHEFF_FUELSYS
				|| m == PD8_UTIL_QUASI_TANK
				|| m == PD8_UTIL_ORE_COMPRESS)
		{
			if (level < 1)
				level = 1;
		}
	}

	return level;
}
