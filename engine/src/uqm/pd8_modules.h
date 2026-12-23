/*
 *  Pale Drift 8.0 ("Silent Hull, Loud Ghosts") — Extended Flagship Arsenal
 *
 *  22 brand-new Vanguard Mk II hull modules (IDs 32..53) layered cleanly
 *  above UQM's 11 classic hull modules (IDs 3..13) for 33 hull upgrades total
 *  (exact 3x upgrade catalog!), without disturbing base sprite indices,
 *  gamestrings offsets, or save-file ModuleCost[NUM_MODULES] arrays.
 */

#ifndef UQM_PD8_MODULES_H_
#define UQM_PD8_MODULES_H_

#include "libs/compiler.h"
#include "libs/gfxlib.h"
#include "sis.h"

#if defined(__cplusplus)
extern "C" {
#endif

typedef enum
{
	/* Category A: 10 New Weapon Archetypes (Nose / Spread / Side / Tail bays) */
	PD8_WEAP_PHASE_NEEDLE = PD8_MOD_FIRST, /* 32: Silent rapid phase darts (Echo 0) */
	PD8_WEAP_RAIL_SLING,                   /* 33: Hyper-velocity kinetic rail slug (Echo +1) */
	PD8_WEAP_ION_PULSE,                    /* 34: Arc-Ion disruptor drains enemy energy (Echo +1) */
	PD8_WEAP_GRAV_FLAK,                    /* 35: 5-shard gravity shrapnel burst (Echo +2) */
	PD8_WEAP_ECHO_BEAM,                    /* 36: Instant hitscan 2155 harmonic beam (Echo +2) */
	PD8_WEAP_VOID_TORP,                    /* 37: Self-homing amber seeker torpedo (Echo +2) */
	PD8_WEAP_STATIC_WEB,                   /* 38: Static Lullaby slow/knockback bolt (Echo -1!) */
	PD8_WEAP_SOLAR_FLARE,                  /* 39: Corona Nova mortar -> 6-way solar ring (Echo +3) */
	PD8_WEAP_CHMMR_LANCE,                  /* 40: Lattice Prism hitscan + twin bolts (Echo +2) */
	PD8_WEAP_ABYSSAL_MAW,                  /* 41: Abyssal Rift vortex -> 8-way nova (Echo +3) */

	/* Category B: 4 New Special / Defense Systems (any hull slot) */
	PD8_SPEC_PHASE_CLOAK,                  /* 42: Lullaby Cloak Field — phase-evade (Echo -2!) */
	PD8_SPEC_EMP_NOVA,                     /* 43: 360 EMP Shockwave missile wipe + drain (Echo +2) */
	PD8_SPEC_SHIELD_DOME,                  /* 44: Aegis Barrier Dome — +crew buffer & PD (Echo +1) */
	PD8_SPEC_DRONE_BAY,                    /* 45: Lantern Fighter Bay — 3 seeker drones (Echo +2) */

	/* Category C: 3 Dedicated Stealth / Echo Damper Systems (any hull slot) */
	PD8_STEALTH_BAFFLE,                    /* 46: Lead-Mesh Baffle — Faraday plate (Echo -2) */
	PD8_STEALTH_LULLABY,                   /* 47: Static Lullaby Coil — acoustic hush (Echo -3) */
	PD8_STEALTH_NULL_SKIN,                 /* 48: Orz Fold-Skin Hull — stealth + agility (Echo -3) */

	/* Category D: 5 New Utility / Reactor / Logistics Systems (any hull slot) */
	PD8_UTIL_AMBER_CORE,                   /* 49: Amber Zero-Point Core — regen + refinery (Echo +1) */
	PD8_UTIL_QUASI_TANK,                   /* 50: Deep-Drift MegaTank — +150 fuel, silent (Echo 0) */
	PD8_UTIL_BIO_CRYO,                     /* 51: Xenobiology Cryo-Pod — +75 crew, silent (Echo 0) */
	PD8_UTIL_ORE_COMPRESS,                 /* 52: Bulk Compress Hold — +1000kT + refinery (Echo 0) */
	PD8_UTIL_SCAN_ARRAY,                   /* 53: Ghost-Echo Scanner — +tracking, Echo -1 */
} PD8_ModuleId;

typedef struct
{
	BYTE id;
	const char *name;
	const char *shortName;
	const char *weaponShort;   /* short label for flagship stats nose/spread/side/tail */
	const char *category;
	const char *statLine;
	const char *bannerDesc;    /* clean plain-English readout for top SIS Outfit bar */
	const char *installMsg;
	BYTE proxySprite;          /* base module index 3..13 used for hull/card sprite */
	BYTE r, g, b;              /* crisp visual accent tint for hull stripe & card badge */
	UWORD costRU;              /* RU price */
	SBYTE echoDelta;           /* Sa-Matra Echo modifier (-3..+3) */
	BOOLEAN isWeapon;          /* TRUE -> mounts only in weapon bays (0, 13, 14, 15) */
	BYTE krellTechId;          /* 0..12 Melnorme/Krell TechId_t required to unlock */
} PD8_ModuleDef;

extern BOOLEAN PD8_IsExtendedModule (BYTE id);
extern BOOLEAN PD8_IsAnyWeapon (BYTE id);
extern BOOLEAN PD8_IsModuleUnlocked (BYTE id);
extern int PD8_GetUnlockedKrellTechCount (void);
extern int PD8_GetUnlockedHullModuleCount (void);
extern const char *PD8_GetKrellTechBonusDesc (int techId);
extern void PD8_UnlockAllKrellTech (void);
extern const PD8_ModuleDef *PD8_GetModuleDef (BYTE id);
extern DWORD PD8_GetModuleCostRU (BYTE id);
extern DWORD PD8_GetModuleBaseCostRU (BYTE id);
extern const char *PD8_GetModuleName (BYTE id);
extern const char *PD8_GetModuleShortName (BYTE id);
extern const char *PD8_GetWeaponLabel (BYTE id);
extern const char *PD8_GetModuleStatLine (BYTE id);
extern const char *PD8_GetModuleBannerDesc (BYTE id);
extern SBYTE PD8_GetModuleEchoDelta (BYTE id);
extern BYTE PD8_GetModuleProxySprite (BYTE id);
extern Color PD8_GetModuleAccentColor (BYTE id);
extern const char *PD8_GetModuleInstallMsg (BYTE id);
extern BYTE PD8_NextOutfitModule (BYTE cur, int dir, COUNT slotIndex);
extern int PD8_GetTotalHullModules (void);
extern int PD8_GetAstrolabeLevel (void);

#if defined(__cplusplus)
}
#endif

#endif /* UQM_PD8_MODULES_H_ */
