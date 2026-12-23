#ifndef UQM_PD9_WONDERS_H_
#define UQM_PD9_WONDERS_H_

#include "libs/compiler.h"
#include "planets/planets.h"
#include "starmap.h"

#if defined(__cplusplus)
extern "C" {
#endif

/* Pale Drift 9.0: "Wonders & Hulls"
 *  - 8 Prism-Diamond Worlds (+750 Cr, +4,000 RU each at Trader Krell)
 *  - 8 Obsidian Black Worlds (+1,000 Cr, +5,500 RU each at Trader Krell)
 *  - Boosted 10 Rainbow Worlds (+500 Cr, +2,500 RU each at Trader Krell)
 *  - Credit -> RU exchange & sector hints at Trader Krell
 *  - 4 Swappable Flagship Chassis (Vanguard Mk II, Wraith-Drifter, Aegis Bastion, Prism Sovereign)
 */

#define PD9_NUM_DIAMOND_WORLDS   8
#define PD9_NUM_BLACK_WORLDS     8

#define PD9_RAINBOW_RU_PAYOUT    2500
#define PD9_DIAMOND_CR_PAYOUT    750
#define PD9_DIAMOND_RU_PAYOUT    4000
#define PD9_BLACK_CR_PAYOUT      1000
#define PD9_BLACK_RU_PAYOUT      5500

#define PD9_WRAITH_COST_CR       300
#define PD9_WRAITH_COST_RU       6000
#define PD9_PRISM_WONDER_GOAL    6
#define PD9_HINT_COST_CR         75
#define PD9_MAX_HINT_TIERS       3

/* Wonder planet kinds returned by PD9_GetWonderPlanetType() / Astrolabe */
#define PD9_WONDER_NONE          0
#define PD9_WONDER_DIAMOND       1
#define PD9_WONDER_BLACK         2
#define PD9_WONDER_RAINBOW       3
#define PD9_ASTROLABE_SCAN_RANGE 2400

/* Swappable Flagship Chassis IDs */
#define PD9_CHASSIS_VANGUARD     0
#define PD9_CHASSIS_WRAITH       1
#define PD9_CHASSIS_AEGIS        2
#define PD9_CHASSIS_PRISM        3
#define PD9_NUM_CHASSIS          4

/* Bit packing inside 32-bit PD9_FLAGS game state */
#define PD9_DIAMOND_FOUND_SHIFT  0u
#define PD9_DIAMOND_FOUND_MASK   (0xFFu << PD9_DIAMOND_FOUND_SHIFT)
#define PD9_BLACK_FOUND_SHIFT    8u
#define PD9_BLACK_FOUND_MASK     (0xFFu << PD9_BLACK_FOUND_SHIFT)
#define PD9_DIAMOND_SOLD_SHIFT   16u
#define PD9_DIAMOND_SOLD_MASK    (0xFu << PD9_DIAMOND_SOLD_SHIFT)
#define PD9_BLACK_SOLD_SHIFT     20u
#define PD9_BLACK_SOLD_MASK      (0xFu << PD9_BLACK_SOLD_SHIFT)
#define PD9_ACTIVE_CHASSIS_SHIFT 24u
#define PD9_ACTIVE_CHASSIS_MASK  (0x3u << PD9_ACTIVE_CHASSIS_SHIFT)
#define PD9_UNLOCKED_SHIFT       26u
#define PD9_UNLOCKED_MASK        (0xFu << PD9_UNLOCKED_SHIFT)
#define PD9_HINT_TIER_SHIFT      30u
#define PD9_HINT_TIER_MASK       (0x3u << PD9_HINT_TIER_SHIFT)

/* Custom resource keys registered in pale-door.rmp */
#define PD9_DIAMOND_COLOR_TAB    "planet.diamond.colormap"
#define PD9_BLACK_COLOR_TAB      "planet.blackworld.colormap"

typedef struct PD9ChassisInfo
{
	BYTE id;
	const char *name;
	const char *shortName;
	const char *role;
	const char *perkSummary;
	const char *unlockHint;
	SBYTE echoDelta;
	int speedPct;        /* 100 = baseline, 130 = +30% speed */
	int turnDelta;       /* negative = faster turning (lower turn_wait) */
	int energyWaitDelta; /* negative = faster energy recharge */
	int batteryBonus;    /* extra max energy in combat (e.g. +20 -> 60 max) */
	int armorPct;        /* damage reduction % in combat (e.g. 25%) */
	int massDelta;       /* extra ship mass */
	int weaponEnergyPct; /* 100 = normal, 75 = -25% weapon energy cost */
	int fuelBurnPct;     /* 100 = normal, 75 = -25% HyperSpace fuel burn */
	const char *rscBig;
	const char *rscMed;
	const char *rscSml;
	const char *rscHyper;
	const char *rscIcons;
	const char *rscNav;
	COUNT hudFrameIdx;
	COUNT outfitFrameIdx;
} PD9ChassisInfo;

/* Rare Survey World star & planet queries */
extern void PD9_ResetStarCache (void);
extern int PD9_GetDiamondStarSlot (const STAR_DESC *star);
extern int PD9_GetBlackStarSlot (const STAR_DESC *star);
extern const STAR_DESC *PD9_GetDiamondStar (int slot);
extern const STAR_DESC *PD9_GetBlackStar (int slot);
extern int PD9_GetWonderPlanetType (const STAR_DESC *star, const PLANET_DESC *planet);
extern BOOLEAN PD9_IsStarHinted (const STAR_DESC *star, int *outKind);
extern BOOLEAN PD9_IsStarDetectedByAstrolabe (const STAR_DESC *star,
		POINT shipLoc, int *outKind);

/* Discovery, sale & hint tracking */
extern BOOLEAN PD9_IsDiamondFound (int slot);
extern void PD9_MarkDiamondFound (int slot);
extern int PD9_GetDiamondFoundCount (void);
extern int PD9_GetDiamondSoldCount (void);
extern int PD9_GetUnsoldDiamondCount (void);
extern int PD9_SellAllDiamondWorlds (int *outCredits, int *outRU);

extern BOOLEAN PD9_IsBlackFound (int slot);
extern void PD9_MarkBlackFound (int slot);
extern int PD9_GetBlackFoundCount (void);
extern int PD9_GetBlackSoldCount (void);
extern int PD9_GetUnsoldBlackCount (void);
extern int PD9_SellAllBlackWorlds (int *outCredits, int *outRU);

extern int PD9_GetRainbowFoundCount (void);
extern int PD9_GetTotalSoldWonders (void);
extern int PD9_GetHintTier (void);
extern void PD9_AdvanceHintTier (void);
extern void PD9_FormatStarCoords (const STAR_DESC *star, char *buf, size_t bufSize);

/* Flagship Chassis registry & runtime swapping */
extern const PD9ChassisInfo *PD9_GetChassisInfo (int chassisId);
extern int PD9_GetActiveChassis (void);
extern BOOLEAN PD9_IsChassisUnlocked (int chassisId);
extern void PD9_UnlockChassis (int chassisId);
extern int PD9_GetUnlockedChassisCount (void);
extern BOOLEAN PD9_SetActiveChassis (int chassisId);
extern int PD9_GetChassisEchoDelta (void);
extern const char *PD9_GetIPFlagshipRsc (void);

/* Interactive Ship Blueprint Schematic Viewer (usable from Krell, Lantern, or Devices) */
extern void PD9_ShowBlueprintViewer (int initialChassis);
extern BOOLEAN PD9_IsInBlueprintViewer (void);

#if defined(__cplusplus)
}
#endif

#endif /* UQM_PD9_WONDERS_H_ */
