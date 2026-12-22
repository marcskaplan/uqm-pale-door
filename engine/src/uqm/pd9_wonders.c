#include "pd9_wonders.h"

#include "globdata.h"
#include "sis.h"
#include "starmap.h"
#include "setup.h"
#include "resinst.h"
#include "options.h"
#include "ships/sis_ship/resinst.h"
#include "libs/log.h"

#include <stdio.h>
#include <string.h>

extern BOOLEAN PD5_IsReservedFrontierStar (const STAR_DESC *sd);

static const PD9ChassisInfo g_pd9_chassis[PD9_NUM_CHASSIS] =
{
	{
		PD9_CHASSIS_VANGUARD,
		"Vanguard Mk II",
		"VANGUARD II",
		"Balanced Flagship",
		"Balanced Earth-Chmmr hull (Echo +0)",
		"Starter flagship hull (always unlocked)",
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
		"-2 Echo, +30% Speed, Agile Turn, Fast Regen",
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
		"+50% Reactor, +25% Armor, Heavy Mass (+1 Echo)",
		"Orbit derelict Black World #0 to recover blueprint",
		+1, 90, +2, -2, 2, 25, +3, 100, 105,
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
		"-25% Weapon Energy, -25% HS Fuel, +15% Speed (-1 Echo)",
		"Orbit Diamond World #0 OR sell 6+ Rare Worlds to Krell",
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
