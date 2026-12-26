#include "pd9_wonders.h"

#include "globdata.h"
#include "sis.h"
#include "starmap.h"
#include "setup.h"
#include "resinst.h"
#include "nameref.h"
#include "options.h"
#include "colors.h"
#include "controls.h"
#include "sounds.h"
#include "ships/sis_ship/resinst.h"
#include "libs/graphics/gfx_common.h"
#include "libs/timelib.h"
#include "libs/log.h"

#include <stdio.h>
#include <string.h>

extern BOOLEAN PD5_IsReservedFrontierStar (const STAR_DESC *sd);

static const PD9ChassisInfo g_pd9_chassis[PD9_NUM_CHASSIS] =
{
	{
		PD9_CHASSIS_VANGUARD,
		"Vindicator-Class",
		"VINDICATOR",
		"Balanced Flagship",
		"Keel Harmonic Surge: +Battery regen <50% energy (Echo +0)",
		"Starter Vindicator-class hull (always unlocked)",
		0, 100, 0, 0, 0, 0, 0, 100, 100,
		SIS_BIG_MASK_PMAP_ANIM,
		SIS_MED_MASK_PMAP_ANIM,
		SIS_SML_MASK_PMAP_ANIM,
		SIS_HYPER_MASK_PMAP_ANIM,
		SIS_ICON_MASK_PMAP_ANIM,
		SISIP_MASK_PMAP_ANIM,
		0, 0
	},
	{
		PD9_CHASSIS_WRAITH,
		"Wraith-Drifter",
		"WRAITH",
		"Stealth Recon Dart",
		"Phase-Blink Dodge (Special), -2 Echo, +30% Speed",
		"Buy from Trader Krell (300 Cr or 6,000 RU)",
		-2, 130, -4, -2, 0, 0, -2, 100, 90,
		"ship.flagship.wraith.large",
		"ship.flagship.wraith.medium",
		"ship.flagship.wraith.small",
		"ship.flagship.wraith.hyperspace",
		"ship.flagship.wraith.icons",
		"graphics.flagship.wraith",
		24, 2
	},
	{
		PD9_CHASSIS_AEGIS,
		"Aegis Bastion",
		"AEGIS",
		"Siege Dreadnought",
		"Aegis Arc: 35% Armor + Bonus Resilience (+1 Echo)",
		"Recover from a derelict Obsidian Black World",
		+1, 90, +2, -2, 2, 35, +3, 100, 105,
		"ship.flagship.aegis.large",
		"ship.flagship.aegis.medium",
		"ship.flagship.aegis.small",
		"ship.flagship.aegis.hyperspace",
		"ship.flagship.aegis.icons",
		"graphics.flagship.aegis",
		25, 3
	},
	{
		PD9_CHASSIS_PRISM,
		"Prism Sovereign",
		"PRISM",
		"Precursor Tri-Wing",
		"Beam Refraction: Twin Bolts every 3rd Shot (-1 Echo)",
		"Recover from a Prism-Diamond World or sell 6+ Rare Worlds",
		-1, 115, -2, -1, 8, 10, 0, 75, 75,
		"ship.flagship.prism.large",
		"ship.flagship.prism.medium",
		"ship.flagship.prism.small",
		"ship.flagship.prism.hyperspace",
		"ship.flagship.prism.icons",
		"graphics.flagship.prism",
		26, 4
	}
};

/* Cached indices into star_array[] for the 8 Diamond & 8 Black Wonder stars */
static BOOLEAN g_pd9_stars_ready = FALSE;
static int g_pd9_diamond_idx[PD9_NUM_DIAMOND_WORLDS];
static int g_pd9_black_idx[PD9_NUM_BLACK_WORLDS];

void
PD9_ResetStarCache (void)
{
	g_pd9_stars_ready = FALSE;
}

static DWORD
dist_sq_pts (POINT a, POINT b)
{
	SDWORD dx = (SDWORD)a.x - (SDWORD)b.x;
	SDWORD dy = (SDWORD)a.y - (SDWORD)b.y;
	return (DWORD)(dx * dx + dy * dy);
}

static BOOLEAN
star_used_in_list (int starIdx, const int *list, int count)
{
	int i;
	for (i = 0; i < count; ++i)
	{
		if (list[i] == starIdx)
			return TRUE;
	}
	return FALSE;
}

static BOOLEAN
far_from_list (POINT pt, const int *list, int count, DWORD minDistSq)
{
	int i;
	for (i = 0; i < count; ++i)
	{
		if (list[i] >= 0 && list[i] < NUM_SOLAR_SYSTEMS)
		{
			if (dist_sq_pts (pt, star_array[list[i]].star_pt) < minDistSq)
				return FALSE;
		}
	}
	return TRUE;
}

static void
ensure_wonder_stars_built (void)
{
	int i, slot;
	POINT solPt = plot_map[SOL_DEFINED].star_pt;
	const DWORD minSelfDistSq = 1800u * 1800u; /* >= 180.0 units between same-tier wonders */
	const DWORD minCrossDistSq = 900u * 900u;  /* >= 90.0 units between Diamond & Black */

	if (g_pd9_stars_ready)
		return;

	for (i = 0; i < PD9_NUM_DIAMOND_WORLDS; ++i)
		g_pd9_diamond_idx[i] = -1;
	for (i = 0; i < PD9_NUM_BLACK_WORLDS; ++i)
		g_pd9_black_idx[i] = -1;

	/* Pick 8 Diamond World stars:
	 * Slot 0 = nearest qualifying Blue/White/Cyan star (600..2600 units from Lantern) so
	 *          players can reach the Precursor Prism Sovereign drydock in Act I-II!
	 * Slots 1..7 = spread across the entire Pale Drift galaxy (preferring Blue/White/Cyan). */
	for (slot = 0; slot < PD9_NUM_DIAMOND_WORLDS; ++slot)
	{
		int best = -1;
		DWORD bestScore = 0xFFFFFFFFu;
		DWORD minD = (slot == 0) ? (550u * 550u) : minSelfDistSq;

		for (i = 0; i < NUM_SOLAR_SYSTEMS; ++i)
		{
			const STAR_DESC *sd = &star_array[i];
			BYTE color = STAR_COLOR (sd->Type);
			DWORD dSol, score;
			BOOLEAN prefColor = (color == BLUE_BODY || color == WHITE_BODY || color == CYAN_BODY);

			if (sd->Index != 0 || PD5_IsReservedFrontierStar (sd))
				continue;
			if (star_used_in_list (i, g_pd9_diamond_idx, slot))
				continue;
			if (slot > 0 && !far_from_list (sd->star_pt, g_pd9_diamond_idx, slot, minD))
				continue;

			dSol = dist_sq_pts (sd->star_pt, solPt);
			if (slot == 0)
			{
				if (dSol < 450u * 450u)
					continue;
				score = dSol + (prefColor ? 0u : 2500000u);
			}
			else
			{
				/* Deterministic spread across quadrants by slot parity */
				int wantRight = (slot & 1);
				int wantTop = ((slot >> 1) & 1);
				int isRight = (sd->star_pt.x >= 5000) ? 1 : 0;
				int isTop = (sd->star_pt.y >= 5000) ? 1 : 0;
				DWORD quadPen = ((wantRight != isRight) ? 3000000u : 0u)
						+ ((wantTop != isTop) ? 3000000u : 0u);
				DWORD colPen = prefColor ? 0u : 1800000u;
				/* Mix star index deterministically */
				score = quadPen + colPen + (DWORD)(((i * 2654435761u + (unsigned)slot * 40503u) >> 12) & 0xFFFFFu);
			}
			if (score < bestScore)
			{
				bestScore = score;
				best = i;
			}
		}
		/* Relax spacing fallback if a seed has dense clustering */
		if (best < 0)
		{
			for (i = 0; i < NUM_SOLAR_SYSTEMS; ++i)
			{
				const STAR_DESC *sd = &star_array[i];
				if (sd->Index == 0 && !PD5_IsReservedFrontierStar (sd)
						&& !star_used_in_list (i, g_pd9_diamond_idx, slot))
				{
					best = i;
					break;
				}
			}
		}
		g_pd9_diamond_idx[slot] = best;
	}

	/* Pick 8 Obsidian Black World stars:
	 * Slot 0 = mid-range Red/Orange/Green star (1100..3600 units from Lantern) hosting the
	 *          derelict Aegis Bastion Siege Dreadnought blueprint!
	 * Slots 1..7 = spread across all 4 quadrants, never colliding with Diamond or Silence stars. */
	for (slot = 0; slot < PD9_NUM_BLACK_WORLDS; ++slot)
	{
		int best = -1;
		DWORD bestScore = 0xFFFFFFFFu;

		for (i = 0; i < NUM_SOLAR_SYSTEMS; ++i)
		{
			const STAR_DESC *sd = &star_array[i];
			BYTE color = STAR_COLOR (sd->Type);
			DWORD dSol, score;
			BOOLEAN prefColor = (color == RED_BODY || color == ORANGE_BODY || color == GREEN_BODY);

			if (sd->Index != 0 || PD5_IsReservedFrontierStar (sd))
				continue;
			if (star_used_in_list (i, g_pd9_diamond_idx, PD9_NUM_DIAMOND_WORLDS))
				continue;
			if (star_used_in_list (i, g_pd9_black_idx, slot))
				continue;
			if (!far_from_list (sd->star_pt, g_pd9_diamond_idx, PD9_NUM_DIAMOND_WORLDS, minCrossDistSq))
				continue;
			if (slot > 0 && !far_from_list (sd->star_pt, g_pd9_black_idx, slot, minSelfDistSq))
				continue;

			dSol = dist_sq_pts (sd->star_pt, solPt);
			if (slot == 0)
			{
				if (dSol < 1000u * 1000u)
					continue;
				score = dSol + (prefColor ? 0u : 2500000u);
			}
			else
			{
				int wantRight = ((slot + 1) & 1);
				int wantTop = (((slot + 1) >> 1) & 1);
				int isRight = (sd->star_pt.x >= 5000) ? 1 : 0;
				int isTop = (sd->star_pt.y >= 5000) ? 1 : 0;
				DWORD quadPen = ((wantRight != isRight) ? 3000000u : 0u)
						+ ((wantTop != isTop) ? 3000000u : 0u);
				DWORD colPen = prefColor ? 0u : 1800000u;
				score = quadPen + colPen + (DWORD)(((i * 2246822519u + (unsigned)slot * 65537u) >> 12) & 0xFFFFFu);
			}
			if (score < bestScore)
			{
				bestScore = score;
				best = i;
			}
		}
		if (best < 0)
		{
			for (i = 0; i < NUM_SOLAR_SYSTEMS; ++i)
			{
				const STAR_DESC *sd = &star_array[i];
				if (sd->Index == 0 && !PD5_IsReservedFrontierStar (sd)
						&& !star_used_in_list (i, g_pd9_diamond_idx, PD9_NUM_DIAMOND_WORLDS)
						&& !star_used_in_list (i, g_pd9_black_idx, slot))
				{
					best = i;
					break;
				}
			}
		}
		g_pd9_black_idx[slot] = best;
	}

	g_pd9_stars_ready = TRUE;
}

int
PD9_GetDiamondStarSlot (const STAR_DESC *star)
{
	int i, idx;
	if (!star || star->Index != 0)
		return -1;
	ensure_wonder_stars_built ();
	idx = (int)(star - star_array);
	if (idx < 0 || idx >= NUM_SOLAR_SYSTEMS)
		return -1;
	for (i = 0; i < PD9_NUM_DIAMOND_WORLDS; ++i)
	{
		if (g_pd9_diamond_idx[i] == idx)
			return i;
	}
	return -1;
}

int
PD9_GetBlackStarSlot (const STAR_DESC *star)
{
	int i, idx;
	if (!star || star->Index != 0)
		return -1;
	ensure_wonder_stars_built ();
	idx = (int)(star - star_array);
	if (idx < 0 || idx >= NUM_SOLAR_SYSTEMS)
		return -1;
	for (i = 0; i < PD9_NUM_BLACK_WORLDS; ++i)
	{
		if (g_pd9_black_idx[i] == idx)
			return i;
	}
	return -1;
}

const STAR_DESC *
PD9_GetDiamondStar (int slot)
{
	if (slot < 0 || slot >= PD9_NUM_DIAMOND_WORLDS)
		return NULL;
	ensure_wonder_stars_built ();
	if (g_pd9_diamond_idx[slot] < 0)
		return NULL;
	return &star_array[g_pd9_diamond_idx[slot]];
}

const STAR_DESC *
PD9_GetBlackStar (int slot)
{
	if (slot < 0 || slot >= PD9_NUM_BLACK_WORLDS)
		return NULL;
	ensure_wonder_stars_built ();
	if (g_pd9_black_idx[slot] < 0)
		return NULL;
	return &star_array[g_pd9_black_idx[slot]];
}

int
PD9_GetWonderPlanetType (const STAR_DESC *star, const PLANET_DESC *planet)
{
	if (!star || !planet || !pSolarSysState)
		return PD9_WONDER_NONE;
	/* Only Planet I (index 0) is the Wonder World; moons & other planets stay normal */
	if (planet != &pSolarSysState->PlanetDesc[0])
		return PD9_WONDER_NONE;
	if (PD9_GetDiamondStarSlot (star) >= 0)
		return PD9_WONDER_DIAMOND;
	if (PD9_GetBlackStarSlot (star) >= 0)
		return PD9_WONDER_BLACK;
	return PD9_WONDER_NONE;
}

BOOLEAN
PD9_IsStarHinted (const STAR_DESC *star, int *outKind)
{
	int tier = PD9_GetHintTier ();
	int maxSlots = tier * 2; /* Tier 1 -> slots 0..1, Tier 2 -> 0..3, Tier 3 -> 0..5 */
	int slot;

	if (maxSlots <= 0 || !star)
		return FALSE;

	slot = PD9_GetDiamondStarSlot (star);
	if (slot >= 0 && slot < maxSlots)
	{
		if (outKind)
			*outKind = PD9_WONDER_DIAMOND;
		return TRUE;
	}
	slot = PD9_GetBlackStarSlot (star);
	if (slot >= 0 && slot < maxSlots)
	{
		if (outKind)
			*outKind = PD9_WONDER_BLACK;
		return TRUE;
	}
	return FALSE;
}

BOOLEAN
PD9_IsStarDetectedByAstrolabe (const STAR_DESC *star, POINT shipLoc, int *outKind)
{
	SIZE dx, dy;
	int slot;

	if (!star)
		return FALSE;

	dx = star->star_pt.x - shipLoc.x;
	dy = star->star_pt.y - shipLoc.y;
	if (dx < 0) dx = -dx;
	if (dy < 0) dy = -dy;
	if ((DWORD)dx * (DWORD)dx + (DWORD)dy * (DWORD)dy
			> (DWORD)PD9_ASTROLABE_SCAN_RANGE * (DWORD)PD9_ASTROLABE_SCAN_RANGE)
		return FALSE;

	slot = PD9_GetDiamondStarSlot (star);
	if (slot >= 0 && !PD9_IsDiamondFound (slot))
	{
		if (outKind)
			*outKind = PD9_WONDER_DIAMOND;
		return TRUE;
	}

	slot = PD9_GetBlackStarSlot (star);
	if (slot >= 0 && !PD9_IsBlackFound (slot))
	{
		if (outKind)
			*outKind = PD9_WONDER_BLACK;
		return TRUE;
	}

	if (star->Index >= RAINBOW0_DEFINED && star->Index <= RAINBOW9_DEFINED)
	{
		UWORD mask = MAKE_WORD (
				GET_GAME_STATE (RAINBOW_WORLD0),
				GET_GAME_STATE (RAINBOW_WORLD1));
		int rbit = star->Index - RAINBOW0_DEFINED;
		if ((mask & (1u << rbit)) == 0)
		{
			if (outKind)
				*outKind = PD9_WONDER_RAINBOW;
			return TRUE;
		}
	}

	return FALSE;
}

static int
popcount8 (DWORD mask)
{
	int c = 0;
	mask &= 0xFFu;
	while (mask)
	{
		c += (int)(mask & 1u);
		mask >>= 1;
	}
	return c;
}

BOOLEAN
PD9_IsDiamondFound (int slot)
{
	if (slot < 0 || slot >= PD9_NUM_DIAMOND_WORLDS)
		return FALSE;
	return ((GET_GAME_STATE (PD9_FLAGS) >> PD9_DIAMOND_FOUND_SHIFT) & (1u << slot)) != 0;
}

void
PD9_MarkDiamondFound (int slot)
{
	DWORD cur;
	if (slot < 0 || slot >= PD9_NUM_DIAMOND_WORLDS)
		return;
	cur = GET_GAME_STATE (PD9_FLAGS);
	SET_GAME_STATE (PD9_FLAGS, cur | (1u << (PD9_DIAMOND_FOUND_SHIFT + (unsigned)slot)));
}

int
PD9_GetDiamondFoundCount (void)
{
	return popcount8 (GET_GAME_STATE (PD9_FLAGS) >> PD9_DIAMOND_FOUND_SHIFT);
}

int
PD9_GetDiamondSoldCount (void)
{
	return (int)((GET_GAME_STATE (PD9_FLAGS) & PD9_DIAMOND_SOLD_MASK) >> PD9_DIAMOND_SOLD_SHIFT);
}

int
PD9_GetUnsoldDiamondCount (void)
{
	int diff = PD9_GetDiamondFoundCount () - PD9_GetDiamondSoldCount ();
	return diff > 0 ? diff : 0;
}

int
PD9_SellAllDiamondWorlds (int *outCredits, int *outRU)
{
	int unsold = PD9_GetUnsoldDiamondCount ();
	int found = PD9_GetDiamondFoundCount ();
	DWORD cur;
	if (unsold <= 0)
	{
		if (outCredits) *outCredits = 0;
		if (outRU) *outRU = 0;
		return 0;
	}
	cur = GET_GAME_STATE (PD9_FLAGS) & ~PD9_DIAMOND_SOLD_MASK;
	SET_GAME_STATE (PD9_FLAGS, cur | (((DWORD)found & 0xFu) << PD9_DIAMOND_SOLD_SHIFT));
	if (outCredits) *outCredits = unsold * PD9_DIAMOND_CR_PAYOUT;
	if (outRU) *outRU = unsold * PD9_DIAMOND_RU_PAYOUT;
	if (PD9_GetTotalSoldWonders () >= PD9_PRISM_WONDER_GOAL)
		PD9_UnlockChassis (PD9_CHASSIS_PRISM);
	return unsold;
}

BOOLEAN
PD9_IsBlackFound (int slot)
{
	if (slot < 0 || slot >= PD9_NUM_BLACK_WORLDS)
		return FALSE;
	return ((GET_GAME_STATE (PD9_FLAGS) >> PD9_BLACK_FOUND_SHIFT) & (1u << slot)) != 0;
}

void
PD9_MarkBlackFound (int slot)
{
	DWORD cur;
	if (slot < 0 || slot >= PD9_NUM_BLACK_WORLDS)
		return;
	cur = GET_GAME_STATE (PD9_FLAGS);
	SET_GAME_STATE (PD9_FLAGS, cur | (1u << (PD9_BLACK_FOUND_SHIFT + (unsigned)slot)));
}

int
PD9_GetBlackFoundCount (void)
{
	return popcount8 (GET_GAME_STATE (PD9_FLAGS) >> PD9_BLACK_FOUND_SHIFT);
}

int
PD9_GetBlackSoldCount (void)
{
	return (int)((GET_GAME_STATE (PD9_FLAGS) & PD9_BLACK_SOLD_MASK) >> PD9_BLACK_SOLD_SHIFT);
}

int
PD9_GetUnsoldBlackCount (void)
{
	int diff = PD9_GetBlackFoundCount () - PD9_GetBlackSoldCount ();
	return diff > 0 ? diff : 0;
}

int
PD9_SellAllBlackWorlds (int *outCredits, int *outRU)
{
	int unsold = PD9_GetUnsoldBlackCount ();
	int found = PD9_GetBlackFoundCount ();
	DWORD cur;
	if (unsold <= 0)
	{
		if (outCredits) *outCredits = 0;
		if (outRU) *outRU = 0;
		return 0;
	}
	cur = GET_GAME_STATE (PD9_FLAGS) & ~PD9_BLACK_SOLD_MASK;
	SET_GAME_STATE (PD9_FLAGS, cur | (((DWORD)found & 0xFu) << PD9_BLACK_SOLD_SHIFT));
	if (outCredits) *outCredits = unsold * PD9_BLACK_CR_PAYOUT;
	if (outRU) *outRU = unsold * PD9_BLACK_RU_PAYOUT;
	if (PD9_GetTotalSoldWonders () >= PD9_PRISM_WONDER_GOAL)
		PD9_UnlockChassis (PD9_CHASSIS_PRISM);
	return unsold;
}

int
PD9_GetRainbowFoundCount (void)
{
	UWORD m = MAKE_WORD (
			GET_GAME_STATE (RAINBOW_WORLD0),
			GET_GAME_STATE (RAINBOW_WORLD1));
	int c = 0;
	while (m)
	{
		c += (int)(m & 1u);
		m >>= 1;
	}
	return c;
}

int
PD9_GetTotalSoldWonders (void)
{
	return (int)GET_GAME_STATE (MELNORME_RAINBOW_COUNT)
			+ PD9_GetDiamondSoldCount ()
			+ PD9_GetBlackSoldCount ();
}

int
PD9_GetHintTier (void)
{
	return (int)((GET_GAME_STATE (PD9_FLAGS) & PD9_HINT_TIER_MASK) >> PD9_HINT_TIER_SHIFT);
}

void
PD9_AdvanceHintTier (void)
{
	int tier = PD9_GetHintTier ();
	DWORD cur;
	if (tier >= PD9_MAX_HINT_TIERS)
		return;
	++tier;
	cur = GET_GAME_STATE (PD9_FLAGS) & ~PD9_HINT_TIER_MASK;
	SET_GAME_STATE (PD9_FLAGS, cur | (((DWORD)tier & 0x3u) << PD9_HINT_TIER_SHIFT));
}

void
PD9_FormatStarCoords (const STAR_DESC *star, char *buf, size_t bufSize)
{
	UNICODE name[64];
	if (!star || !buf || bufSize == 0)
		return;
	GetClusterName (star, name);
	snprintf (buf, bufSize, "%s (%03u.%u : %03u.%u)",
			name,
			(unsigned)(star->star_pt.x / 10), (unsigned)(star->star_pt.x % 10),
			(unsigned)(star->star_pt.y / 10), (unsigned)(star->star_pt.y % 10));
}

/* ------------------------------------------------------------------
 * Swappable Flagship Chassis API
 * ------------------------------------------------------------------ */

const PD9ChassisInfo *
PD9_GetChassisInfo (int chassisId)
{
	if (chassisId < 0 || chassisId >= PD9_NUM_CHASSIS)
		chassisId = PD9_CHASSIS_VANGUARD;
	return &g_pd9_chassis[chassisId];
}

int
PD9_GetActiveChassis (void)
{
	int id = (int)((GET_GAME_STATE (PD9_FLAGS) & PD9_ACTIVE_CHASSIS_MASK)
			>> PD9_ACTIVE_CHASSIS_SHIFT);
	if (id < 0 || id >= PD9_NUM_CHASSIS)
		return PD9_CHASSIS_VANGUARD;
	return id;
}

BOOLEAN
PD9_IsChassisUnlocked (int chassisId)
{
	if (chassisId == PD9_CHASSIS_VANGUARD)
		return TRUE;
	if (chassisId < 0 || chassisId >= PD9_NUM_CHASSIS)
		return FALSE;
	return ((GET_GAME_STATE (PD9_FLAGS) >> PD9_UNLOCKED_SHIFT) & (1u << chassisId)) != 0;
}

void
PD9_UnlockChassis (int chassisId)
{
	DWORD cur;
	if (chassisId <= PD9_CHASSIS_VANGUARD || chassisId >= PD9_NUM_CHASSIS)
		return;
	cur = GET_GAME_STATE (PD9_FLAGS);
	SET_GAME_STATE (PD9_FLAGS, cur | (1u << (PD9_UNLOCKED_SHIFT + (unsigned)chassisId)));
	log_add (log_Info, "Pale Drift 9.0: Unlocked Flagship Chassis '%s'!",
			g_pd9_chassis[chassisId].name);
}

int
PD9_GetUnlockedChassisCount (void)
{
	int i, count = 0;
	for (i = 0; i < PD9_NUM_CHASSIS; ++i)
	{
		if (PD9_IsChassisUnlocked (i))
			++count;
	}
	return count;
}

BOOLEAN
PD9_SetActiveChassis (int chassisId)
{
	DWORD cur;
	if (chassisId < 0 || chassisId >= PD9_NUM_CHASSIS)
		return FALSE;
	if (!PD9_IsChassisUnlocked (chassisId))
		return FALSE;

	cur = GET_GAME_STATE (PD9_FLAGS) & ~PD9_ACTIVE_CHASSIS_MASK;
	SET_GAME_STATE (PD9_FLAGS,
			cur | (((DWORD)chassisId & 0x3u) << PD9_ACTIVE_CHASSIS_SHIFT));

	/* Commissioning a freshly fabricated Precursor chassis in The Lantern's drydock
	 * replaces the rift-cracked spine with intact internal bays! */
	if (chassisId != PD9_CHASSIS_VANGUARD && PD16_GET_DAMAGED_SLOTS () != 0u)
	{
		PD16_SET_DAMAGED_SLOTS (0u);
		log_add (log_Info, "Pale Drift v0.29: Fresh '%s' hull commissioned -- all rift-cracked bays restored!",
				g_pd9_chassis[chassisId].name);
	}

	/* Refresh the flagship HUD schematic immediately if FlagStatFrame is loaded */
	if (FlagStatFrame)
	{
		DeltaSISGauges (UNDEFINED_DELTA, UNDEFINED_DELTA, UNDEFINED_DELTA);
	}
	log_add (log_Info, "Pale Drift 9.0: Swapped active flagship chassis to '%s' (Echo=%d/10)",
			g_pd9_chassis[chassisId].name, PD5_GetEchoLevel ());
	return TRUE;
}

int
PD9_GetChassisEchoDelta (void)
{
	return (int)g_pd9_chassis[PD9_GetActiveChassis ()].echoDelta;
}

const char *
PD9_GetIPFlagshipRsc (void)
{
	int id = PD9_GetActiveChassis ();
	if (id == PD9_CHASSIS_VANGUARD)
	{
		return is3DO (optFlagshipColor)
				? SISIP_MASK_PMAP_ANIM_RED
				: SISIP_MASK_PMAP_ANIM;
	}
	return g_pd9_chassis[id].rscNav;
}

/* ------------------------------------------------------------------
 * Interactive Ship Blueprint Schematic Viewer
 * ------------------------------------------------------------------ */

static BOOLEAN g_pd9_in_blueprint_viewer = FALSE;

BOOLEAN
PD9_IsInBlueprintViewer (void)
{
	return g_pd9_in_blueprint_viewer;
}

typedef struct PD9BlueprintState
{
	BOOLEAN (*InputFunc) (struct PD9BlueprintState *pBS);
	int curChassis;
	int angle;
	TimeCount nextRotTime;
	FRAME frames[PD9_NUM_CHASSIS];
} PD9BlueprintState;

static void
bp_draw_rect_outline (COORD x, COORD y, SIZE w, SIZE h, Color col)
{
	RECT r;
	SIZE t = RES_SCALE (1);
	SetContextForeGroundColor (col);
	r.corner.x = x; r.corner.y = y; r.extent.width = w; r.extent.height = t;
	DrawFilledRectangle (&r);
	r.corner.y = y + h - t;
	DrawFilledRectangle (&r);
	r.corner.y = y; r.extent.width = t; r.extent.height = h;
	DrawFilledRectangle (&r);
	r.corner.x = x + w - t;
	DrawFilledRectangle (&r);
}

static void
bp_draw_stat_bar (COORD x, COORD y, const char *label, int pct, Color fillCol)
{
	TEXT t;
	RECT r;
	SIZE barW = RES_SCALE (68);
	SIZE barH = RES_SCALE (6);
	SIZE fillW;

	if (pct < 8)
		pct = 8;
	if (pct > 100)
		pct = 100;
	fillW = (SIZE)((barW * pct) / 100);

	SetContextFont (TinyFont);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (170, 224, 248, 255));
	t.baseline.x = x;
	t.baseline.y = y + RES_SCALE (6);
	t.align = ALIGN_LEFT;
	t.pStr = label;
	t.CharCount = (COUNT)~0;
	font_DrawText (&t);

	r.corner.x = x + RES_SCALE (56);
	r.corner.y = y + RES_SCALE (1);
	r.extent.width = barW;
	r.extent.height = barH;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (12, 34, 64, 255));
	DrawFilledRectangle (&r);
	bp_draw_rect_outline (r.corner.x, r.corner.y, r.extent.width, r.extent.height,
			BUILD_COLOR_RGBA (46, 128, 176, 255));

	r.corner.x += RES_SCALE (1);
	r.corner.y += RES_SCALE (1);
	r.extent.width = (fillW > RES_SCALE (2)) ? (fillW - RES_SCALE (2)) : RES_SCALE (1);
	r.extent.height = barH - RES_SCALE (2);
	SetContextForeGroundColor (fillCol);
	DrawFilledRectangle (&r);
}

static void
bp_render_frame (PD9BlueprintState *pBS)
{
	const PD9ChassisInfo *ci = PD9_GetChassisInfo (pBS->curChassis);
	int active = PD9_GetActiveChassis ();
	BOOLEAN owned = PD9_IsChassisUnlocked (pBS->curChassis);
	RECT r;
	TEXT t;
	STAMP s;
	COORD gx, gy;
	UNICODE buf[96];

	/* Visual 0..100 ratings for the 4 chassis */
	static const int kSpeed[PD9_NUM_CHASSIS]   = { 70, 98, 60, 84 };
	static const int kAgility[PD9_NUM_CHASSIS] = { 65, 98, 48, 82 };
	static const int kReactor[PD9_NUM_CHASSIS] = { 65, 82, 98, 84 };
	static const int kArmor[PD9_NUM_CHASSIS]   = { 55, 45, 98, 72 };
	static const int kEffic[PD9_NUM_CHASSIS]   = { 65, 76, 62, 98 };
	static const int kStealth[PD9_NUM_CHASSIS] = { 60, 98, 40, 80 };
	static const char *kTagline[PD9_NUM_CHASSIS] = {
		"Balanced Hull | Echo +0",
		"Echo -2 | +30% Speed | Agile",
		"Echo +1 | +50% Pwr | +25% Hull",
		"Echo -1 | -25% Energy & Fuel"
	};

	const Color colBg        = BUILD_COLOR_RGBA (6, 18, 40, 255);
	const Color colGridMin   = BUILD_COLOR_RGBA (13, 38, 72, 255);
	const Color colGridMaj   = BUILD_COLOR_RGBA (22, 64, 114, 255);
	const Color colCyan      = BUILD_COLOR_RGBA (64, 212, 255, 255);
	const Color colCyanDim   = BUILD_COLOR_RGBA (28, 108, 158, 255);
	const Color colGold      = BUILD_COLOR_RGBA (255, 214, 96, 255);
	const Color colGreen     = BUILD_COLOR_RGBA (92, 240, 152, 255);
	const Color colWhite     = BUILD_COLOR_RGBA (238, 248, 255, 255);
	const Color colPanelBg   = BUILD_COLOR_RGBA (4, 12, 28, 255);

	BatchGraphics ();

	/* 1. Full blueprint background + drafting grid */
	r.corner.x = 0; r.corner.y = 0;
	r.extent.width = SCREEN_WIDTH; r.extent.height = SCREEN_HEIGHT;
	SetContextForeGroundColor (colBg);
	DrawFilledRectangle (&r);

	for (gx = RES_SCALE (16); gx < SCREEN_WIDTH; gx += RES_SCALE (16))
	{
		BOOLEAN major = (((gx / RES_SCALE (16)) % 4) == 0);
		r.corner.x = gx; r.corner.y = 0;
		r.extent.width = RES_SCALE (1); r.extent.height = SCREEN_HEIGHT;
		SetContextForeGroundColor (major ? colGridMaj : colGridMin);
		DrawFilledRectangle (&r);
	}
	for (gy = RES_SCALE (16); gy < SCREEN_HEIGHT; gy += RES_SCALE (16))
	{
		BOOLEAN major = (((gy / RES_SCALE (16)) % 4) == 0);
		r.corner.x = 0; r.corner.y = gy;
		r.extent.width = SCREEN_WIDTH; r.extent.height = RES_SCALE (1);
		SetContextForeGroundColor (major ? colGridMaj : colGridMin);
		DrawFilledRectangle (&r);
	}

	/* Outer double drafting border */
	bp_draw_rect_outline (RES_SCALE (5), RES_SCALE (5),
			SCREEN_WIDTH - RES_SCALE (10), SCREEN_HEIGHT - RES_SCALE (10), colCyan);
	bp_draw_rect_outline (RES_SCALE (8), RES_SCALE (8),
			SCREEN_WIDTH - RES_SCALE (16), SCREEN_HEIGHT - RES_SCALE (16), colCyanDim);

	/* 2. Header band */
	SetContextFont (TinyFont);
	SetContextForeGroundColor (colCyan);
	t.baseline.x = RES_SCALE (14);
	t.baseline.y = RES_SCALE (19);
	t.align = ALIGN_LEFT;
	t.pStr = "FLAGSHIP BLUEPRINT ARCHIVE";
	t.CharCount = (COUNT)~0;
	font_DrawText (&t);

	snprintf (buf, sizeof buf, "<  DESIGN %d OF %d  >", pBS->curChassis + 1, PD9_NUM_CHASSIS);
	SetContextForeGroundColor (colGold);
	t.baseline.x = SCREEN_WIDTH - RES_SCALE (14);
	t.align = ALIGN_RIGHT;
	t.pStr = buf;
	font_DrawText (&t);

	SetContextFont (StarConFont);
	SetContextForeGroundColor (owned ? colWhite : BUILD_COLOR_RGBA (148, 178, 210, 255));
	t.baseline.x = SCREEN_WIDTH / 2;
	t.baseline.y = RES_SCALE (34);
	t.align = ALIGN_CENTER;
	t.pStr = owned ? ci->name : "ENCRYPTED HULL DESIGN";
	font_DrawText (&t);

	SetContextFont (TinyFont);
	SetContextForeGroundColor (owned ? colCyan : BUILD_COLOR_RGBA (120, 152, 188, 255));
	t.baseline.y = RES_SCALE (44);
	t.pStr = owned ? ci->role : "ACQUIRE BLUEPRINT TO DECODE SCHEMATIC";
	font_DrawText (&t);

	r.corner.x = RES_SCALE (14); r.corner.y = RES_SCALE (48);
	r.extent.width = SCREEN_WIDTH - RES_SCALE (28); r.extent.height = RES_SCALE (1);
	SetContextForeGroundColor (colCyanDim);
	DrawFilledRectangle (&r);

	/* 3. Left Schematic Viewport: live rotating hull ONLY if owned, else encrypted lock */
	r.corner.x = RES_SCALE (14); r.corner.y = RES_SCALE (54);
	r.extent.width = RES_SCALE (134); r.extent.height = RES_SCALE (118);
	SetContextForeGroundColor (colPanelBg);
	DrawFilledRectangle (&r);
	bp_draw_rect_outline (r.corner.x, r.corner.y, r.extent.width, r.extent.height,
			owned ? colCyan : colCyanDim);

	/* Drafting crosshair reticle */
	{
		COORD cx = RES_SCALE (81);
		COORD cy = RES_SCALE (107);
		RECT hr;
		SetContextForeGroundColor (BUILD_COLOR_RGBA (18, 66, 108, 255));
		hr.corner.x = RES_SCALE (22); hr.corner.y = cy;
		hr.extent.width = RES_SCALE (118); hr.extent.height = RES_SCALE (1);
		DrawFilledRectangle (&hr);
		hr.corner.x = cx; hr.corner.y = RES_SCALE (62);
		hr.extent.width = RES_SCALE (1); hr.extent.height = RES_SCALE (90);
		DrawFilledRectangle (&hr);

		/* Corner registration ticks */
		bp_draw_rect_outline (RES_SCALE (22), RES_SCALE (62), RES_SCALE (118), RES_SCALE (90),
				BUILD_COLOR_RGBA (20, 76, 122, 255));

		if (owned && pBS->frames[pBS->curChassis])
		{
			COUNT totalF = GetFrameCount (pBS->frames[pBS->curChassis]);
			COUNT maxAng = (totalF > 16) ? 16 : (totalF > 0 ? totalF : 1);
			s.origin.x = cx;
			s.origin.y = cy;
			s.frame = SetAbsFrameIndex (pBS->frames[pBS->curChassis],
					(COUNT)(pBS->angle % (int)maxAng));
			DrawStamp (&s);
		}
		else if (!owned)
		{
			/* Encrypted Precursor blueprint seal — reveals zero ship silhouette */
			RECT seal;
			seal.corner.x = cx - RES_SCALE (28);
			seal.corner.y = cy - RES_SCALE (24);
			seal.extent.width = RES_SCALE (56);
			seal.extent.height = RES_SCALE (48);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (8, 20, 44, 255));
			DrawFilledRectangle (&seal);
			bp_draw_rect_outline (seal.corner.x, seal.corner.y,
					seal.extent.width, seal.extent.height,
					BUILD_COLOR_RGBA (52, 124, 178, 255));
			bp_draw_rect_outline (seal.corner.x + RES_SCALE (3), seal.corner.y + RES_SCALE (3),
					seal.extent.width - RES_SCALE (6), seal.extent.height - RES_SCALE (6),
					BUILD_COLOR_RGBA (28, 76, 118, 255));

			SetContextFont (StarConFont);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (92, 176, 224, 255));
			t.baseline.x = cx;
			t.baseline.y = cy + RES_SCALE (2);
			t.align = ALIGN_CENTER;
			t.pStr = "?";
			font_DrawText (&t);

			SetContextFont (TinyFont);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (132, 184, 218, 255));
			t.baseline.y = cy + RES_SCALE (16);
			t.pStr = "SEALED";
			font_DrawText (&t);
		}
	}

	SetContextFont (TinyFont);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (120, 194, 232, 255));
	t.baseline.x = RES_SCALE (81);
	t.baseline.y = RES_SCALE (166);
	t.align = ALIGN_CENTER;
	if (owned)
		snprintf (buf, sizeof buf, "CLASS: %s", ci->shortName);
	else
		snprintf (buf, sizeof buf, "CLASS: UNKNOWN");
	t.pStr = buf;
	font_DrawText (&t);

	/* 4. Right Engineering Spec Sheet */
	r.corner.x = RES_SCALE (156); r.corner.y = RES_SCALE (54);
	r.extent.width = RES_SCALE (150); r.extent.height = RES_SCALE (118);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (8, 24, 52, 255));
	DrawFilledRectangle (&r);
	bp_draw_rect_outline (r.corner.x, r.corner.y, r.extent.width, r.extent.height, colCyanDim);

	SetContextFont (TinyFont);
	SetContextForeGroundColor (colGold);
	t.baseline.x = RES_SCALE (231);
	t.baseline.y = RES_SCALE (65);
	t.align = ALIGN_CENTER;
	t.pStr = "HULL SPECIFICATIONS";
	font_DrawText (&t);

	if (owned)
	{
		bp_draw_stat_bar (RES_SCALE (164), RES_SCALE (72),  "SPEED",   kSpeed[pBS->curChassis],
				BUILD_COLOR_RGBA (64, 212, 255, 255));
		bp_draw_stat_bar (RES_SCALE (164), RES_SCALE (85),  "AGILITY", kAgility[pBS->curChassis],
				BUILD_COLOR_RGBA (88, 228, 240, 255));
		bp_draw_stat_bar (RES_SCALE (164), RES_SCALE (98),  "REACTOR", kReactor[pBS->curChassis],
				BUILD_COLOR_RGBA (255, 204, 72, 255));
		bp_draw_stat_bar (RES_SCALE (164), RES_SCALE (111), "ARMOR",   kArmor[pBS->curChassis],
				BUILD_COLOR_RGBA (245, 138, 66, 255));
		bp_draw_stat_bar (RES_SCALE (164), RES_SCALE (124), "EFFIC.",  kEffic[pBS->curChassis],
				BUILD_COLOR_RGBA (84, 232, 152, 255));
		bp_draw_stat_bar (RES_SCALE (164), RES_SCALE (137), "STEALTH", kStealth[pBS->curChassis],
				BUILD_COLOR_RGBA (178, 132, 255, 255));

		SetContextFont (TinyFont);
		SetContextForeGroundColor (colWhite);
		t.baseline.x = RES_SCALE (231);
		t.baseline.y = RES_SCALE (163);
		t.align = ALIGN_CENTER;
		t.pStr = kTagline[pBS->curChassis];
		font_DrawText (&t);
	}
	else
	{
		static const char *kLabels[6] = {
			"SPEED", "AGILITY", "REACTOR", "ARMOR", "EFFIC.", "STEALTH"
		};
		int li;
		for (li = 0; li < 6; ++li)
		{
			COORD ly = RES_SCALE (72 + li * 13);
			RECT bar;
			SetContextFont (TinyFont);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (108, 142, 172, 255));
			t.baseline.x = RES_SCALE (164);
			t.baseline.y = ly + RES_SCALE (6);
			t.align = ALIGN_LEFT;
			t.pStr = kLabels[li];
			font_DrawText (&t);

			bar.corner.x = RES_SCALE (220);
			bar.corner.y = ly + RES_SCALE (1);
			bar.extent.width = RES_SCALE (68);
			bar.extent.height = RES_SCALE (6);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (10, 24, 46, 255));
			DrawFilledRectangle (&bar);
			bp_draw_rect_outline (bar.corner.x, bar.corner.y,
					bar.extent.width, bar.extent.height,
					BUILD_COLOR_RGBA (32, 72, 108, 255));
		}

		SetContextFont (TinyFont);
		SetContextForeGroundColor (BUILD_COLOR_RGBA (148, 184, 214, 255));
		t.baseline.x = RES_SCALE (231);
		t.baseline.y = RES_SCALE (163);
		t.align = ALIGN_CENTER;
		t.pStr = "REDACTED UNTIL ACQUIRED";
		font_DrawText (&t);
	}

	/* 5. Bottom Ownership / Build Status Banner */
	r.corner.x = RES_SCALE (14); r.corner.y = RES_SCALE (178);
	r.extent.width = SCREEN_WIDTH - RES_SCALE (28); r.extent.height = RES_SCALE (30);
	SetContextForeGroundColor (colPanelBg);
	DrawFilledRectangle (&r);
	{
		Color statusCol;
		const char *line1;
		const char *line2;

		if (pBS->curChassis == active)
		{
			statusCol = colGreen;
			line1 = "STATUS: ACTIVE FLAGSHIP HULL";
			line2 = "All 16 modules, cargo & crew currently mounted aboard.";
		}
		else if (owned)
		{
			statusCol = colGold;
			line1 = "BLUEPRINT OWNED -- BUILD AT THE LANTERN";
			line2 = "Dock at Caretaker Laleel's Hull Bay to fabricate & refit.";
		}
		else if (pBS->curChassis == PD9_CHASSIS_WRAITH)
		{
			statusCol = colCyan;
			line1 = "LOCKED -- ENCRYPTED TRADER BLUEPRINT";
			line2 = "Purchase from Deep-Rim Traders to decode hull schematic.";
		}
		else
		{
			statusCol = colCyan;
			line1 = "LOCKED -- UNDISCOVERED PRECURSOR SCHEMATIC";
			line2 = "Recover intact hull blueprints in uncharted space to decode.";
		}

		bp_draw_rect_outline (r.corner.x, r.corner.y, r.extent.width, r.extent.height, statusCol);
		SetContextFont (TinyFont);
		SetContextForeGroundColor (statusCol);
		t.baseline.x = SCREEN_WIDTH / 2;
		t.baseline.y = RES_SCALE (190);
		t.align = ALIGN_CENTER;
		t.pStr = line1;
		font_DrawText (&t);

		SetContextForeGroundColor (BUILD_COLOR_RGBA (200, 228, 248, 255));
		t.baseline.y = RES_SCALE (202);
		t.pStr = line2;
		font_DrawText (&t);
	}

	/* 6. Footer Controls */
	SetContextFont (TinyFont);
	SetContextForeGroundColor (colCyan);
	t.baseline.x = SCREEN_WIDTH / 2;
	t.baseline.y = RES_SCALE (223);
	t.align = ALIGN_CENTER;
	t.pStr = "LEFT / RIGHT: BROWSE BLUEPRINTS     SPACE / ESC: CLOSE";
	font_DrawText (&t);

	UnbatchGraphics ();
}

static BOOLEAN
DoBlueprintViewer (PD9BlueprintState *pBS)
{
	BOOLEAN dirty = FALSE;
	TimeCount now = GetTimeCounter ();

	if (GLOBAL (CurrentActivity) & (CHECK_ABORT | CHECK_LOAD))
		return FALSE;

	if (PulsedInputState.menu[KEY_MENU_CANCEL]
			|| PulsedInputState.menu[KEY_MENU_SELECT])
	{
		PlayMenuSound (MENU_SOUND_CANCEL);
		return FALSE;
	}

	if (PulsedInputState.menu[KEY_MENU_LEFT]
			|| PulsedInputState.menu[KEY_MENU_UP])
	{
		pBS->curChassis = (pBS->curChassis + PD9_NUM_CHASSIS - 1) % PD9_NUM_CHASSIS;
		pBS->angle = 0;
		pBS->nextRotTime = now + (ONE_SECOND / 7);
		PlayMenuSound (MENU_SOUND_MOVE);
		dirty = TRUE;
	}
	else if (PulsedInputState.menu[KEY_MENU_RIGHT]
			|| PulsedInputState.menu[KEY_MENU_DOWN])
	{
		pBS->curChassis = (pBS->curChassis + 1) % PD9_NUM_CHASSIS;
		pBS->angle = 0;
		pBS->nextRotTime = now + (ONE_SECOND / 7);
		PlayMenuSound (MENU_SOUND_MOVE);
		dirty = TRUE;
	}
	else if (now >= pBS->nextRotTime)
	{
		pBS->angle = (pBS->angle + 1) & 15;
		pBS->nextRotTime = now + (ONE_SECOND / 7);
		dirty = TRUE;
	}

	if (dirty)
		bp_render_frame (pBS);

	SleepThread (ONE_SECOND / 30);
	return TRUE;
}

void
PD9_ShowBlueprintViewer (int initialChassis)
{
	CONTEXT OldContext;
	RECT old_r;
	PD9BlueprintState bs;
	int i;

	if (initialChassis < 0 || initialChassis >= PD9_NUM_CHASSIS)
		initialChassis = PD9_GetActiveChassis ();

	memset (&bs, 0, sizeof bs);
	bs.InputFunc = DoBlueprintViewer;
	bs.curChassis = initialChassis;
	bs.angle = 0;
	bs.nextRotTime = GetTimeCounter () + (ONE_SECOND / 7);

	for (i = 0; i < PD9_NUM_CHASSIS; ++i)
	{
		const PD9ChassisInfo *ci = PD9_GetChassisInfo (i);
		if (ci && ci->rscBig)
			bs.frames[i] = CaptureDrawable (LoadGraphic (ci->rscBig));
	}

	OldContext = SetContext (ScreenContext);
	GetContextClipRect (&old_r);
	SetContextClipRect (NULL);
	LoadIntoExtraScreen (NULL);

	g_pd9_in_blueprint_viewer = TRUE;
	FlushInput ();
	bp_render_frame (&bs);
	SetMenuSounds (MENU_SOUND_NONE, MENU_SOUND_NONE);
	DoInput (&bs, TRUE);
	g_pd9_in_blueprint_viewer = FALSE;

	DrawFromExtraScreen (NULL);
	SetContextClipRect (&old_r);
	SetContext (OldContext);
	FlushInput ();

	for (i = 0; i < PD9_NUM_CHASSIS; ++i)
	{
		if (bs.frames[i])
			DestroyDrawable (ReleaseDrawable (bs.frames[i]));
	}
}

