/*
 *  Pale Drift v0.35 ("Living Coalition, Visual Drydock & Two-Way Atlas")
 */

#include "pd22_living_drydock.h"

#include "build.h"
#include "colors.h"
#include "controls.h"
#include "encount.h"
#include "globdata.h"
#include "options.h"
#include "pd8_modules.h"
#include "pd9_wonders.h"
#include "pd15_world_depth.h"
#include "pd21_barter.h"
#include "setup.h"
#include "sis.h"
#include "sounds.h"
#include "starmap.h"
#include "units.h"
#include "planets/planets.h"
#include "libs/graphics/gfx_common.h"
#include "libs/inplib.h"
#include "libs/mathlib.h"
#include "libs/timelib.h"

#include <stdio.h>
#include <string.h>

static BOOLEAN g_pd22_in_drydock = FALSE;
static BOOLEAN g_pd22_in_distress = FALSE;
static int g_pd22_star_entry_counter = 0;

static void
pd22_draw_outline (const RECT *r, Color c)
{
	RECT e;
	if (!r || r->extent.width <= 0 || r->extent.height <= 0)
		return;
	SetContextForeGroundColor (c);
	e.corner = r->corner;
	e.extent.width = r->extent.width;
	e.extent.height = RES_SCALE (1);
	DrawFilledRectangle (&e);
	e.corner.y = r->corner.y + r->extent.height - RES_SCALE (1);
	DrawFilledRectangle (&e);
	e.corner = r->corner;
	e.extent.width = RES_SCALE (1);
	e.extent.height = r->extent.height;
	DrawFilledRectangle (&e);
	e.corner.x = r->corner.x + r->extent.width - RES_SCALE (1);
	DrawFilledRectangle (&e);
}

static void
pd22_draw_wrapped (const char *src, COORD x, COORD y, int maxCols,
		int maxLines, COORD lineStep, Color col)
{
	const char *p = src;
	int line = 0;
	char lineBuf[96];
	TEXT t;

	if (!src)
		return;
	if (maxCols > 88)
		maxCols = 88;
	SetContextFont (TinyFont);
	SetContextForeGroundColor (col);
	t.align = ALIGN_LEFT;
	t.baseline.x = x;
	t.CharCount = (COUNT)~0;

	while (*p && line < maxLines)
	{
		int len = 0;
		int lastSpace = -1;
		while (*p == ' ')
			++p;
		if (!*p)
			break;
		while (p[len] && p[len] != '\n' && len < maxCols)
		{
			if (p[len] == ' ')
				lastSpace = len;
			++len;
		}
		if (p[len] && p[len] != '\n' && p[len] != ' ' && lastSpace > 0)
			len = lastSpace;
		if (len <= 0)
			break;
		memcpy (lineBuf, p, (size_t)len);
		lineBuf[len] = '\0';
		t.baseline.y = y + line * lineStep;
		t.pStr = lineBuf;
		font_DrawText (&t);
		p += len;
		if (*p == '\n')
			++p;
		++line;
	}
}

/* ==================== 1. COALITION ALLIES & TELEMETRY ==================== */

unsigned int
PD22_GetCoalitionAllyMask (void)
{
	unsigned int m = 0u;
	if (CheckAlliance (UTWIG_SHIP) == GOOD_GUY || PD14_HAS (PD20_TWO_BELLS_CHORD))
		m |= PD22_ALLY_VESHARI;
	if (PD14_HAS (PD14_MYCELID_FREED) || CheckAlliance (SUPOX_SHIP) == GOOD_GUY)
		m |= PD22_ALLY_MYCELID;
	if (PD8_HAS (PD8_DETECTIVE_SYNTHESIS) || CheckAlliance (SYREEN_SHIP) == GOOD_GUY)
		m |= PD22_ALLY_VANCE;
	if (PD8_HAS (PD11_TAALO_URQUAN_HEALED) || PD14_HAS (PD20_PENITENT_CORDON))
		m |= PD22_ALLY_TAALO;
	if (GET_GAME_STATE (CHMMR_BOMB_STATE) >= 2)
		m |= PD22_ALLY_ARCH;
	if (PD16_GET_FIELD (PD16_HOLLOWED_SHIFT, PD16_HOLLOWED_MASK) == PD16_HOLLOWED_EVACUATED
			|| PD14_HAS (PD20_FIFTH_LAMP_RETURNED))
		m |= PD22_ALLY_HOLLOWED;
	if (PD16_GET_FIELD (PD16_KESH_SHIFT, PD16_KESH_MASK) == PD16_KESH_TRUCE)
		m |= PD22_ALLY_KESH;
	if (PD8_HAS (PD11_MIRROR_ALLIED) || PD8_HAS (PD11_PRECURSOR_MET))
		m |= PD22_ALLY_MIRROR;
	return m;
}

int
PD22_GetCoalitionAllyCount (void)
{
	unsigned int m = PD22_GetCoalitionAllyMask ();
	int c = 0, i;
	for (i = 0; i < 8; ++i)
	{
		if (m & (1u << i))
			++c;
	}
	return c;
}

int
PD22_GetRelayRelitCount (void)
{
	return (int)(((DWORD)GET_GAME_STATE (PD14_FLAGS) & PD22_RELAY_RELIT_MASK) >> PD22_RELAY_RELIT_SHIFT);
}

int
PD22_GetDistressRescuedCount (void)
{
	return (int)(((DWORD)GET_GAME_STATE (PD14_FLAGS) & PD22_DISTRESS_MASK) >> PD22_DISTRESS_SHIFT);
}

void
PD22_SeedCoalitionAllies (unsigned int mask)
{
	if (mask & PD22_ALLY_VESHARI)
		PD14_SET (PD20_TWO_BELLS_CHORD);
	if (mask & PD22_ALLY_MYCELID)
		PD14_SET (PD14_MYCELID_FREED);
	if (mask & PD22_ALLY_VANCE)
		PD8_SET (PD8_DETECTIVE_SYNTHESIS);
	if (mask & PD22_ALLY_TAALO)
		PD8_SET (PD11_TAALO_URQUAN_HEALED);
	if (mask & PD22_ALLY_ARCH)
		SET_GAME_STATE (CHMMR_BOMB_STATE, 2);
	if (mask & PD22_ALLY_HOLLOWED)
		PD16_SET_FIELD (PD16_HOLLOWED_SHIFT, PD16_HOLLOWED_MASK, PD16_HOLLOWED_EVACUATED);
	if (mask & PD22_ALLY_KESH)
		PD16_SET_FIELD (PD16_KESH_SHIFT, PD16_KESH_MASK, PD16_KESH_TRUCE);
	if (mask & PD22_ALLY_MIRROR)
		PD8_SET (PD11_MIRROR_ALLIED);
}

/* ==================== 2. LIVING LANTERN ARMADA (IP SPACE) ==================== */

typedef struct
{
	unsigned int bit;
	const char *tag;
	BYTE r, g, b;
} PD22AllyVisual;

static const PD22AllyVisual g_pd22_allies[8] =
{
	{ PD22_ALLY_VESHARI,  "VESH", 0x38, 0xBD, 0xF8 },
	{ PD22_ALLY_MYCELID,  "MYCL", 0x4A, 0xDE, 0x80 },
	{ PD22_ALLY_VANCE,    "VANC", 0xFB, 0x71, 0x85 },
	{ PD22_ALLY_TAALO,    "TAAL", 0xF5, 0x9E, 0x0B },
	{ PD22_ALLY_ARCH,     "ARCH", 0xA7, 0x8B, 0xFA },
	{ PD22_ALLY_HOLLOWED, "HLLW", 0x5E, 0xEA, 0xD4 },
	{ PD22_ALLY_KESH,     "KESH", 0xFB, 0x92, 0x3C },
	{ PD22_ALLY_MIRROR,   "MIRR", 0xE2, 0xE8, 0xF0 }
};

void
PD22_DrawLanternCoalitionArmada (BOOLEAN isInnerSystem,
		BOOLEAN isLanternPrimeInner, const PLANET_DESC *lanternPrime)
{
	unsigned int mask = PD22_GetCoalitionAllyMask ();
	int count = 0;
	int i;
	DWORD tick = GetTimeCounter ();
	RECT pill, shipR;
	TEXT t;
	char buf[40];
	CONTEXT oldCtx;

	if (mask == 0u)
		return;

	for (i = 0; i < 8; ++i)
		if (mask & g_pd22_allies[i].bit)
			++count;

	oldCtx = SetContext (SpaceContext);

	/* Draw orbiting allied escort ships */
	if (isInnerSystem && isLanternPrimeInner)
	{
		COORD cx = SIS_SCREEN_WIDTH / 2;
		COORD cy = SIS_SCREEN_HEIGHT / 2;
		int drawn = 0;

		for (i = 0; i < 8; ++i)
		{
			const PD22AllyVisual *av = &g_pd22_allies[i];
			COUNT angle;
			SIZE orbitR;
			COORD sx, sy;
			Color sc;

			if (!(mask & av->bit))
				continue;

			orbitR = RES_SCALE (36 + (drawn % 4) * 14);
			angle = (COUNT)(((tick >> 4) + (DWORD)drawn * (FULL_CIRCLE / (COUNT)(count > 0 ? count : 1))
					+ (DWORD)(drawn * 3)) & (FULL_CIRCLE - 1));
			sx = cx + COSINE (angle, orbitR);
			sy = cy + SINE (angle, orbitR);

			/* Subtle thruster wake */
			{
				COUNT wAng = (COUNT)((angle + FULL_CIRCLE - 2) & (FULL_CIRCLE - 1));
				COORD wx = cx + COSINE (wAng, orbitR);
				COORD wy = cy + SINE (wAng, orbitR);
				SetContextForeGroundColor (BUILD_COLOR_RGBA (av->r >> 1, av->g >> 1, av->b >> 1, 0xFF));
				shipR.corner.x = wx - RES_SCALE (1);
				shipR.corner.y = wy - RES_SCALE (1);
				shipR.extent.width = RES_SCALE (2);
				shipR.extent.height = RES_SCALE (2);
				DrawFilledRectangle (&shipR);
			}

			/* Stylized coalition escort hull + nose pip */
			sc = BUILD_COLOR_RGBA (av->r, av->g, av->b, 0xFF);
			SetContextForeGroundColor (sc);
			shipR.corner.x = sx - RES_SCALE (2);
			shipR.corner.y = sy - RES_SCALE (1);
			shipR.extent.width = RES_SCALE (5);
			shipR.extent.height = RES_SCALE (3);
			DrawFilledRectangle (&shipR);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFF, 0xFF, 0xFF, 0xFF));
			shipR.corner.x = sx - RES_SCALE (1);
			shipR.corner.y = sy - RES_SCALE (2);
			shipR.extent.width = RES_SCALE (2);
			shipR.extent.height = RES_SCALE (1);
			DrawFilledRectangle (&shipR);

			/* Compact callsign */
			SetContextFont (TinyFont);
			t.align = ALIGN_CENTER;
			t.baseline.x = sx;
			t.baseline.y = sy + RES_SCALE (9);
			t.pStr = (UNICODE *)av->tag;
			t.CharCount = (COUNT)~0;
			SetContextForeGroundColor (sc);
			font_DrawText (&t);

			++drawn;
		}
	}
	else if (!isInnerSystem && lanternPrime)
	{
		COORD px = lanternPrime->image.origin.x;
		COORD py = lanternPrime->image.origin.y;
		if (px > RES_SCALE (10) && px < SIS_SCREEN_WIDTH - RES_SCALE (10)
				&& py > RES_SCALE (10) && py < SIS_SCREEN_HEIGHT - RES_SCALE (10))
		{
			int drawn = 0;
			for (i = 0; i < 8; ++i)
			{
				const PD22AllyVisual *av = &g_pd22_allies[i];
				COUNT angle;
				COORD sx, sy;
				if (!(mask & av->bit))
					continue;
				angle = (COUNT)(((tick >> 4) + (DWORD)drawn * (FULL_CIRCLE / (COUNT)(count > 0 ? count : 1)))
						& (FULL_CIRCLE - 1));
				sx = px + COSINE (angle, RES_SCALE (13));
				sy = py + SINE (angle, RES_SCALE (13));
				SetContextForeGroundColor (BUILD_COLOR_RGBA (av->r, av->g, av->b, 0xFF));
				shipR.corner.x = sx - RES_SCALE (1);
				shipR.corner.y = sy - RES_SCALE (1);
				shipR.extent.width = RES_SCALE (2);
				shipR.extent.height = RES_SCALE (2);
				DrawFilledRectangle (&shipR);
				++drawn;
			}
		}
	}

	/* Top-left Coalition Armada HUD badge */
	pill.corner.x = RES_SCALE (4);
	pill.corner.y = RES_SCALE (4);
	pill.extent.width = RES_SCALE (142);
	pill.extent.height = RES_SCALE (12);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x06, 0x10, 0x22, 0xFF));
	DrawFilledRectangle (&pill);
	pd22_draw_outline (&pill, BUILD_COLOR_RGBA (0x5E, 0xEA, 0xD4, 0xFF));

	SetContextFont (TinyFontBold);
	t.align = ALIGN_LEFT;
	t.baseline.x = RES_SCALE (9);
	t.baseline.y = RES_SCALE (12);
	snprintf (buf, sizeof buf, "COALITION ARMADA: %d/8", count);
	t.pStr = buf;
	t.CharCount = (COUNT)~0;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF));
	font_DrawText (&t);

	SetContext (oldCtx);
}

/* ==================== 3. COALITION DISTRESS SIGNAL MODAL ==================== */

typedef struct
{
	const char *title;
	const char *source;
	const char *body;
	const char *actionLabel;
	const char *rewardSummary;
	const char *doneBanner;
	int fuelCostUnits;
	int rewardRU;
	int rewardElemA, rewardAmtA;
	int rewardElemB, rewardAmtB;
	int rewardComA, rewardComAmtA;
	int rewardComB, rewardComAmtB;
} PD22DistressDef;

static const PD22DistressDef g_pd22_distress[3] =
{
	{
		"HOLLOWED REFUGEE SKIFF",
		"URGENT FRONTIER DISTRESS RELAY",
		"A battered Hollowed refugee skiff is pinned behind a dimming beacon ridge as an Echo-Hunter sweep closes in. Hearth-Elder Mara's families need your flagship to draw the sensor pulse while they burn clear.",
		"COVER ESCAPE (-4 FUEL)",
		"GET: +1 Spore-Amber, +1 Hull-Patch Kit",
		"REFUGEE SKIFF ESCORTED! +1 AMB, +1 KIT",
		4, 0,
		-1, 0, -1, 0,
		PD21_COM_SPORE_AMBER, 1, PD21_COM_HULL_PATCH, 1
	},
	{
		"KORRAK ORE-HAULER",
		"PRIORITY SALVAGE DISTRESS",
		"A heavy Korrak ore-hauler lost thruster containment inside a Static gravity shear. Its crew broadcasts Factor Krag's emergency frequency, offering part of the hold to anyone who can tow them free.",
		"TOW CLEAR (-5 FUEL)",
		"GET: +15 Base, +10 Rare Earth, +250 RU",
		"HAULER SAVED! +15 BAS, +10 RAR, +250 RU",
		5, 250,
		BASE_METAL, 15, RARE_EARTH, 10,
		-1, 0, -1, 0
	},
	{
		"VESHARI CHIME-COURIER",
		"HARMONIC BEACON DISTRESS",
		"A lone Veshari chime-courier hangs dead in the drift, its navigation forks jammed by rising white-noise static. Relaying a brief counter-chime from your hull will break the lock and restore their course.",
		"BROADCAST COUNTER-CHIME (-4 FUEL)",
		"GET: +1 Bell-Bronze, +1 Filament, +150 RU",
		"COURIER FREED! +1 BRZ, +1 FIL, +150 RU",
		4, 150,
		-1, 0, -1, 0,
		PD21_COM_BELL_BRONZE, 1, PD21_COM_LATTICE_FILAMENT, 1
	}
};

typedef struct
{
	BOOLEAN (*InputFunc) (void *pInputState);
	int idx;
	BOOLEAN acted;
	BOOLEAN ok;
	char statusMsg[96];
} PD22DistressUIState;

static void
pd22_distress_render (const PD22DistressUIState *pDS)
{
	const PD22DistressDef *dd = &g_pd22_distress[pDS->idx];
	RECT box;
	TEXT t;
	char buf[96];
	DWORD fuelWhole = GLOBAL_SIS (FuelOnBoard) / FUEL_TANK_SCALE;
	BOOLEAN canAfford = (optInfiniteFuel || (int)fuelWhole >= dd->fuelCostUnits);

	BatchGraphics ();

	box.corner.x = 0; box.corner.y = 0;
	box.extent.width = SCREEN_WIDTH;
	box.extent.height = SCREEN_HEIGHT;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x04, 0x07, 0x12, 0xFF));
	DrawFilledRectangle (&box);
	pd22_draw_outline (&box, BUILD_COLOR_RGBA (0xF5, 0x9E, 0x0B, 0xFF));

	/* Inner emergency card */
	box.corner.x = RES_SCALE (18); box.corner.y = RES_SCALE (24);
	box.extent.width = SCREEN_WIDTH - RES_SCALE (36);
	box.extent.height = SCREEN_HEIGHT - RES_SCALE (48);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x0B, 0x13, 0x24, 0xFF));
	DrawFilledRectangle (&box);
	pd22_draw_outline (&box, BUILD_COLOR_RGBA (0xFB, 0xBF, 0x24, 0xFF));

	/* Amber alert stripe */
	box.corner.x = RES_SCALE (22); box.corner.y = RES_SCALE (28);
	box.extent.width = SCREEN_WIDTH - RES_SCALE (44);
	box.extent.height = RES_SCALE (22);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x2A, 0x1A, 0x08, 0xFF));
	DrawFilledRectangle (&box);
	pd22_draw_outline (&box, BUILD_COLOR_RGBA (0xF5, 0x9E, 0x0B, 0xFF));

	SetContextFont (TinyFontBold);
	t.align = ALIGN_CENTER;
	t.baseline.x = SCREEN_WIDTH / 2;
	t.baseline.y = RES_SCALE (42);
	t.CharCount = (COUNT)~0;
	t.pStr = (UNICODE *)dd->source;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF));
	font_DrawText (&t);

	/* Title */
	t.baseline.y = RES_SCALE (68);
	t.pStr = (UNICODE *)dd->title;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x5E, 0xEA, 0xD4, 0xFF));
	font_DrawText (&t);

	/* Wrapped emergency transmission */
	pd22_draw_wrapped (dd->body, RES_SCALE (30), RES_SCALE (84),
			44, 6, RES_SCALE (11), BUILD_COLOR_RGBA (0xE2, 0xE8, 0xF0, 0xFF));

	/* Reward Box */
	box.corner.x = RES_SCALE (28); box.corner.y = RES_SCALE (152);
	box.extent.width = SCREEN_WIDTH - RES_SCALE (56);
	box.extent.height = RES_SCALE (24);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x08, 0x1D, 0x26, 0xFF));
	DrawFilledRectangle (&box);
	pd22_draw_outline (&box, BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF));

	SetContextFont (TinyFontBold);
	t.align = ALIGN_CENTER;
	t.baseline.x = SCREEN_WIDTH / 2;
	t.baseline.y = RES_SCALE (167);
	t.pStr = (UNICODE *)dd->rewardSummary;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF));
	font_DrawText (&t);

	/* Status / Action Footer */
	SetContextFont (TinyFont);
	t.baseline.y = RES_SCALE (192);
	if (pDS->statusMsg[0])
	{
		t.pStr = pDS->statusMsg;
		SetContextForeGroundColor (pDS->ok
				? BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF)
				: BUILD_COLOR_RGBA (0xFB, 0x71, 0x85, 0xFF));
	}
	else
	{
		snprintf (buf, sizeof buf, "FUEL HELD: %u  |  %s",
				(unsigned)fuelWhole, canAfford ? "READY TO ASSIST" : "INSUFFICIENT FUEL");
		t.pStr = buf;
		SetContextForeGroundColor (canAfford
				? BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF)
				: BUILD_COLOR_RGBA (0xFB, 0x71, 0x85, 0xFF));
	}
	font_DrawText (&t);

	t.baseline.y = RES_SCALE (206);
	snprintf (buf, sizeof buf, "ENTER: %s   |   ESC: STAY DARK", dd->actionLabel);
	t.pStr = buf;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x7D, 0xD3, 0xFC, 0xFF));
	font_DrawText (&t);

	UnbatchGraphics ();
}

static BOOLEAN
pd22_distress_do_input (void *pInputState)
{
	PD22DistressUIState *pDS = (PD22DistressUIState *)pInputState;
	const PD22DistressDef *dd = &g_pd22_distress[pDS->idx];
	UniChar ch;
	BOOLEAN doHelp = FALSE;

	if (GLOBAL (CurrentActivity) & (CHECK_ABORT | CHECK_LOAD))
		return FALSE;

	if (PulsedInputState.menu[KEY_MENU_CANCEL])
	{
		PlayMenuSound (MENU_SOUND_CANCEL);
		return FALSE;
	}
	if (PulsedInputState.menu[KEY_MENU_SELECT])
		doHelp = TRUE;

	while ((ch = GetNextCharacter ()) != 0)
	{
		if (ch == 27)
		{
			PlayMenuSound (MENU_SOUND_CANCEL);
			return FALSE;
		}
		else if (ch == '\r' || ch == '\n' || ch == ' ')
			doHelp = TRUE;
	}

	if (doHelp && !pDS->acted)
	{
		DWORD costScaled = (DWORD)dd->fuelCostUnits * FUEL_TANK_SCALE;
		if (!optInfiniteFuel && GLOBAL_SIS (FuelOnBoard) < costScaled)
		{
			PlayMenuSound (MENU_SOUND_FAILURE);
			snprintf (pDS->statusMsg, sizeof pDS->statusMsg,
					"NEED %d FUEL TO ASSIST! PRESS ESC TO CONTINUE", dd->fuelCostUnits);
			pDS->ok = FALSE;
			pd22_distress_render (pDS);
		}
		else
		{
			DWORD flags = (DWORD)GET_GAME_STATE (PD14_FLAGS);
			int rescued = PD22_GetDistressRescuedCount ();

			if (!optInfiniteFuel)
				DeltaSISGauges (0, -(SDWORD)costScaled, dd->rewardRU);
			else if (dd->rewardRU > 0)
				DeltaSISGauges (0, 0, dd->rewardRU);

			if (dd->rewardElemA >= 0 && dd->rewardAmtA > 0)
				PD21_AddElements (dd->rewardElemA, dd->rewardAmtA);
			if (dd->rewardElemB >= 0 && dd->rewardAmtB > 0)
				PD21_AddElements (dd->rewardElemB, dd->rewardAmtB);
			if (dd->rewardComA >= 0 && dd->rewardComAmtA > 0)
				PD21_AddCommodity ((PD21_CommodityId)dd->rewardComA, dd->rewardComAmtA);
			if (dd->rewardComB >= 0 && dd->rewardComAmtB > 0)
				PD21_AddCommodity ((PD21_CommodityId)dd->rewardComB, dd->rewardComAmtB);

			if (rescued < 3)
				++rescued;
			flags = (flags & ~PD22_DISTRESS_MASK) | (((DWORD)rescued & 0x3u) << PD22_DISTRESS_SHIFT);
			SET_GAME_STATE (PD14_FLAGS, flags);

			DrawSISMessage (dd->doneBanner);
			PlayMenuSound (MENU_SOUND_SUCCESS);
			pDS->acted = TRUE;
			pDS->ok = TRUE;
			return FALSE;
		}
	}

	SleepThread (ONE_SECOND / 30);
	return TRUE;
}

BOOLEAN
PD22_ShowDistressModal (int idx)
{
	CONTEXT OldContext;
	RECT old_r;
	PD22DistressUIState ds;

	if (idx < 0 || idx > 2)
		idx = 0;

	memset (&ds, 0, sizeof ds);
	ds.InputFunc = pd22_distress_do_input;
	ds.idx = idx;

	OldContext = SetContext (ScreenContext);
	GetContextClipRect (&old_r);
	SetContextClipRect (NULL);
	LoadIntoExtraScreen (NULL);

	g_pd22_in_distress = TRUE;
	EnterCharacterMode ();
	FlushInput ();
	while (GetNextCharacter () != 0) {}
	pd22_distress_render (&ds);
	SetMenuSounds (MENU_SOUND_NONE, MENU_SOUND_NONE);
	DoInput (&ds, TRUE);
	ExitCharacterMode ();
	g_pd22_in_distress = FALSE;

	DrawFromExtraScreen (NULL);
	SetContextClipRect (&old_r);
	SetContext (OldContext);
	FlushInput ();
	while (GetNextCharacter () != 0) {}

	return ds.acted;
}

void
PD22_MaybeTriggerDistress (void)
{
	int rescued;
	if (!CurStarDescPtr || CurStarDescPtr->Index != 0)
		return;
	if (PD8_GetStaticStarSlot (CurStarDescPtr) >= 0)
		return;
	rescued = PD22_GetDistressRescuedCount ();
	if (rescued >= 3)
		return;
	++g_pd22_star_entry_counter;
	if (g_pd22_star_entry_counter >= 4)
	{
		g_pd22_star_entry_counter = 0;
		PD22_ShowDistressModal (rescued);
	}
}

BOOLEAN
PD22_IsInDistressModal (void)
{
	return g_pd22_in_distress;
}

/* ==================== 4. VISUAL LANTERN DRYDOCK & OUTFITTER ==================== */

static const BYTE g_pd22_all_modules[NUM_PURCHASE_MODULES + PD8_MOD_COUNT] =
{
	CREW_POD, STORAGE_BAY, FUEL_TANK, HIGHEFF_FUELSYS,
	DYNAMO_UNIT, SHIVA_FURNACE, GUN_WEAPON, BLASTER_WEAPON,
	CANNON_WEAPON, TRACKING_SYSTEM, ANTIMISSILE_DEFENSE,
	PD8_WEAP_PHASE_NEEDLE, PD8_WEAP_RAIL_SLING, PD8_WEAP_ION_PULSE,
	PD8_WEAP_GRAV_FLAK, PD8_WEAP_ECHO_BEAM, PD8_WEAP_VOID_TORP,
	PD8_WEAP_STATIC_WEB, PD8_WEAP_SOLAR_FLARE, PD8_WEAP_CHMMR_LANCE,
	PD8_WEAP_ABYSSAL_MAW, PD8_SPEC_PHASE_CLOAK, PD8_SPEC_EMP_NOVA,
	PD8_SPEC_SHIELD_DOME, PD8_SPEC_DRONE_BAY, PD8_STEALTH_BAFFLE,
	PD8_STEALTH_LULLABY, PD8_STEALTH_NULL_SKIN, PD8_UTIL_AMBER_CORE,
	PD8_UTIL_QUASI_TANK, PD8_UTIL_BIO_CRYO, PD8_UTIL_ORE_COMPRESS,
	PD8_UTIL_SCAN_ARRAY
};

#define PD22_MOD_TOTAL ((int)(sizeof (g_pd22_all_modules) / sizeof (g_pd22_all_modules[0])))

static const char *const g_pd22_classic_names[NUM_PURCHASE_MODULES] =
{
	"Crew Pod (+50)",
	"Storage Bay (+500kT)",
	"Fuel Tank (+50F)",
	"Hi-Eff Fuel (+100F)",
	"Dynamo Unit (+Rechg)",
	"Shiva Furnace (+Fast)",
	"Ion Gun (Nose/Side)",
	"Fusion Blaster",
	"Hellbore Cannon",
	"Tracking System",
	"Point-Defense Laser"
};

static const char *const g_pd22_classic_desc[NUM_PURCHASE_MODULES] =
{
	"+50 max crew capacity.",
	"+500 kT mineral cargo bay.",
	"+50 units fuel capacity.",
	"+100 units fuel capacity.",
	"Faster weapon energy recharge.",
	"Rapid reactor energy regen.",
	"Standard beam gun (Weap bay).",
	"Heavy plasma bolt (Weap bay).",
	"Homing plasma shell (Weap bay).",
	"Improves weapon turret tracking.",
	"Auto-fires at incoming missiles."
};

static BOOLEAN
pd22_is_weapon_bay (int slot)
{
	return (slot == 0 || slot == 13 || slot == 14 || slot == 15) ? TRUE : FALSE;
}

static const char *
pd22_mod_name (BYTE modId)
{
	if (PD8_IsExtendedModule (modId))
		return PD8_GetModuleName (modId);
	if (modId < NUM_PURCHASE_MODULES)
		return g_pd22_classic_names[modId];
	return "Unknown Module";
}

static const char *
pd22_mod_short (BYTE modId)
{
	if (PD8_IsExtendedModule (modId))
		return PD8_GetModuleShortName (modId);
	switch (modId)
	{
		case CREW_POD: return "CREW";
		case STORAGE_BAY: return "STOR";
		case FUEL_TANK: return "FUEL";
		case HIGHEFF_FUELSYS: return "HEFL";
		case DYNAMO_UNIT: return "DYNM";
		case SHIVA_FURNACE: return "SHIV";
		case GUN_WEAPON: return "GUN";
		case BLASTER_WEAPON: return "BLST";
		case CANNON_WEAPON: return "CANN";
		case TRACKING_SYSTEM: return "TRCK";
		case ANTIMISSILE_DEFENSE: return "PDEF";
		default: return "OPEN";
	}
}

static const char *
pd22_mod_desc (BYTE modId)
{
	if (PD8_IsExtendedModule (modId))
		return PD8_GetModuleBannerDesc (modId);
	if (modId < NUM_PURCHASE_MODULES)
		return g_pd22_classic_desc[modId];
	return "Standard Precursor module.";
}

static int
pd22_count_empty_drives (void)
{
	int i, c = 0;
	for (i = 0; i < NUM_DRIVE_SLOTS; ++i)
		if (GLOBAL_SIS (DriveSlots[i]) >= EMPTY_SLOT)
			++c;
	return c;
}

static int
pd22_count_empty_jets (void)
{
	int i, c = 0;
	for (i = 0; i < NUM_JET_SLOTS; ++i)
		if (GLOBAL_SIS (JetSlots[i]) >= EMPTY_SLOT)
			++c;
	return c;
}

typedef struct
{
	BOOLEAN (*InputFunc) (void *pInputState);
	int tab;           /* 0=Bays&Modules, 1=Chassis, 2=Resupply */
	int baySel;        /* 0..15 */
	int modSel;        /* 0..PD22_MOD_TOTAL-1 */
	int chassisSel;    /* 0..PD9_NUM_CHASSIS-1 */
	int resupplySel;   /* 0..4 */
	BOOLEAN wantClassic;
	BOOLEAN nestedViewerUsed;
	BOOLEAN statusOk;
	char statusBanner[96];
} PD22DrydockUIState;

static void
pd22_drydock_render (const PD22DrydockUIState *pDD)
{
	RECT box, r;
	TEXT t;
	char buf[128];
	int i;
	int kits = PD21_GetCommodity (PD21_COM_HULL_PATCH);
	int dmgLeft = PD16_GetDamagedSlotCount ();
	int echoLvl = PD5_GetEchoLevel ();

	BatchGraphics ();

	/* Full-screen dark Precursor Drydock backdrop */
	box.corner.x = 0; box.corner.y = 0;
	box.extent.width = SCREEN_WIDTH;
	box.extent.height = SCREEN_HEIGHT;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x04, 0x08, 0x14, 0xFF));
	DrawFilledRectangle (&box);
	pd22_draw_outline (&box, BUILD_COLOR_RGBA (0x38, 0x98, 0xB8, 0xFF));

	/* ---- HEADER BAR ---- */
	box.corner.x = RES_SCALE (5); box.corner.y = RES_SCALE (4);
	box.extent.width = SCREEN_WIDTH - RES_SCALE (10);
	box.extent.height = RES_SCALE (24);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x09, 0x14, 0x26, 0xFF));
	DrawFilledRectangle (&box);
	pd22_draw_outline (&box, BUILD_COLOR_RGBA (0x2A, 0x6F, 0x8F, 0xFF));

	SetContextFont (TinyFontBold);
	t.align = ALIGN_LEFT;
	t.baseline.x = RES_SCALE (10);
	t.baseline.y = RES_SCALE (13);
	t.CharCount = (COUNT)~0;
	snprintf (buf, sizeof buf, "LANTERN DRYDOCK - %.16s", GLOBAL_SIS (ShipName));
	t.pStr = buf;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x5E, 0xEA, 0xD4, 0xFF));
	font_DrawText (&t);

	SetContextFont (TinyFont);
	t.align = ALIGN_RIGHT;
	t.baseline.x = SCREEN_WIDTH - RES_SCALE (10);
	snprintf (buf, sizeof buf, "RU:%u  KIT:%d  ECHO:%d",
			(unsigned)GLOBAL_SIS (ResUnits), kits, echoLvl);
	t.pStr = buf;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF));
	font_DrawText (&t);

	/* Sub-header Tabs */
	{
		static const char *const tabLabels[3] =
		{
			"[1] BAYS & 33 MODULES",
			"[2] 4 CHASSIS",
			"[3] RESUPPLY"
		};
		COORD tx[3] = { RES_SCALE (10), RES_SCALE (134), RES_SCALE (214) };
		t.align = ALIGN_LEFT;
		t.baseline.y = RES_SCALE (24);
		for (i = 0; i < 3; ++i)
		{
			t.baseline.x = tx[i];
			t.pStr = (UNICODE *)tabLabels[i];
			SetContextFont (pDD->tab == i ? TinyFontBold : TinyFont);
			SetContextForeGroundColor (pDD->tab == i
					? BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF)
					: BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
			font_DrawText (&t);
		}
	}

	if (pDD->tab == 0)
	{
		/* ---- TAB 0 LEFT: 16-BAY INTERACTIVE HULL SCHEMATIC ---- */
		BYTE occ = GLOBAL_SIS (ModuleSlots[pDD->baySel]);
		BOOLEAN isDmg = PD16_IS_SLOT_DAMAGED (pDD->baySel);
		BOOLEAN isWeap = pd22_is_weapon_bay (pDD->baySel);

		box.corner.x = RES_SCALE (5); box.corner.y = RES_SCALE (32);
		box.extent.width = RES_SCALE (132);
		box.extent.height = RES_SCALE (142);
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x07, 0x10, 0x20, 0xFF));
		DrawFilledRectangle (&box);
		pd22_draw_outline (&box, BUILD_COLOR_RGBA (0x1E, 0x4D, 0x6B, 0xFF));

		SetContextFont (TinyFontBold);
		t.align = ALIGN_LEFT;
		t.baseline.x = RES_SCALE (10);
		t.baseline.y = RES_SCALE (41);
		snprintf (buf, sizeof buf, "16 HULL BAYS (%d CRK)", dmgLeft);
		t.pStr = buf;
		SetContextForeGroundColor (dmgLeft > 0
				? BUILD_COLOR_RGBA (0xFB, 0x71, 0x85, 0xFF)
				: BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF));
		font_DrawText (&t);

		for (i = 0; i < NUM_MODULE_SLOTS; ++i)
		{
			int col = i % 4;
			int row = i / 4;
			COORD bx = RES_SCALE (11 + col * 30);
			COORD by = RES_SCALE (46 + row * 20);
			BOOLEAN sel = (i == pDD->baySel);
			BOOLEAN d = PD16_IS_SLOT_DAMAGED (i);
			BOOLEAN w = pd22_is_weapon_bay (i);
			BYTE m = GLOBAL_SIS (ModuleSlots[i]);
			Color fill, border, fg;

			if (d)
			{
				fill = BUILD_COLOR_RGBA (0x2D, 0x0A, 0x14, 0xFF);
				border = BUILD_COLOR_RGBA (0xEF, 0x44, 0x44, 0xFF);
				fg = BUILD_COLOR_RGBA (0xFB, 0x71, 0x85, 0xFF);
			}
			else if (IS_VALID_MODULE (m))
			{
				fill = BUILD_COLOR_RGBA (0x0C, 0x22, 0x38, 0xFF);
				border = PD8_IsExtendedModule (m)
						? PD8_GetModuleAccentColor (m)
						: BUILD_COLOR_RGBA (0x38, 0xBD, 0xF8, 0xFF);
				fg = BUILD_COLOR_RGBA (0xE2, 0xE8, 0xF0, 0xFF);
			}
			else
			{
				fill = BUILD_COLOR_RGBA (0x08, 0x16, 0x22, 0xFF);
				border = w
						? BUILD_COLOR_RGBA (0xF5, 0x9E, 0x0B, 0xFF)
						: BUILD_COLOR_RGBA (0x2A, 0x4A, 0x5E, 0xFF);
				fg = BUILD_COLOR_RGBA (0x64, 0x74, 0x8B, 0xFF);
			}
			if (sel)
				border = BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF);

			r.corner.x = bx; r.corner.y = by;
			r.extent.width = RES_SCALE (28);
			r.extent.height = RES_SCALE (18);
			SetContextForeGroundColor (fill);
			DrawFilledRectangle (&r);
			pd22_draw_outline (&r, border);

			SetContextFont (TinyFont);
			t.align = ALIGN_CENTER;
			t.baseline.x = bx + RES_SCALE (14);
			t.baseline.y = by + RES_SCALE (7);
			snprintf (buf, sizeof buf, "%d%s", i, w ? "W" : "");
			t.pStr = buf;
			SetContextForeGroundColor (sel
					? BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF)
					: BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
			font_DrawText (&t);

			t.baseline.y = by + RES_SCALE (15);
			t.pStr = d ? "CRK" : (IS_VALID_MODULE (m) ? (UNICODE *)pd22_mod_short (m) : (UNICODE *)"OPEN");
			SetContextForeGroundColor (fg);
			font_DrawText (&t);
		}

		/* Selected Bay Inspector */
		SetContextFont (TinyFontBold);
		t.align = ALIGN_LEFT;
		t.baseline.x = RES_SCALE (10);
		t.baseline.y = RES_SCALE (136);
		snprintf (buf, sizeof buf, "BAY #%d (%s)", pDD->baySel, isWeap ? "WEAP" : "INT");
		t.pStr = buf;
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF));
		font_DrawText (&t);

		SetContextFont (TinyFont);
		t.baseline.y = RES_SCALE (146);
		if (isDmg)
		{
			t.pStr = kits > 0 ? "CRACKED: MEND 1 KIT (0 RU)" : "CRACKED: MEND 1500 RU";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFB, 0x71, 0x85, 0xFF));
		}
		else if (IS_VALID_MODULE (occ))
		{
			snprintf (buf, sizeof buf, "FIT: %.18s", pd22_mod_name (occ));
			t.pStr = buf;
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x67, 0xE8, 0xF9, 0xFF));
		}
		else
		{
			t.pStr = "INTACT EMPTY BAY";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF));
		}
		font_DrawText (&t);

		t.baseline.y = RES_SCALE (156);
		t.pStr = "L/R: BAY   M: MEND BAY";
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
		font_DrawText (&t);

		t.baseline.y = RES_SCALE (166);
		if (IS_VALID_MODULE (occ))
		{
			snprintf (buf, sizeof buf, "X: STRIP (+%u RU)", (unsigned)PD8_GetModuleBaseCostRU (occ));
			t.pStr = buf;
		}
		else
			t.pStr = "ENTER: INSTALL MODULE";
		font_DrawText (&t);

		/* ---- TAB 0 RIGHT: SCROLLABLE 33-MODULE CATALOG (4 CARDS) ---- */
		{
			int maxVis = 4;
			int startIdx = (pDD->modSel >= maxVis) ? (pDD->modSel - maxVis + 1) : 0;

			for (i = 0; i < maxVis && (startIdx + i) < PD22_MOD_TOTAL; ++i)
			{
				int idx = startIdx + i;
				BYTE mid = g_pd22_all_modules[idx];
				BOOLEAN sel = (idx == pDD->modSel);
				BOOLEAN unlocked = PD8_IsModuleUnlocked (mid);
				BOOLEAN weapMod = PD8_IsAnyWeapon (mid);
				BOOLEAN compat = (weapMod == isWeap);
				DWORD cost = PD8_GetModuleCostRU (mid);
				SBYTE ed = PD8_GetModuleEchoDelta (mid);
				COORD cy = RES_SCALE (32 + i * 36);

				box.corner.x = RES_SCALE (141); box.corner.y = cy;
				box.extent.width = SCREEN_WIDTH - RES_SCALE (146);
				box.extent.height = RES_SCALE (34);
				SetContextForeGroundColor (sel
						? BUILD_COLOR_RGBA (0x12, 0x26, 0x40, 0xFF)
						: BUILD_COLOR_RGBA (0x08, 0x12, 0x24, 0xFF));
				DrawFilledRectangle (&box);
				pd22_draw_outline (&box, sel
						? BUILD_COLOR_RGBA (0x5E, 0xEA, 0xD4, 0xFF)
						: BUILD_COLOR_RGBA (0x1E, 0x3A, 0x5C, 0xFF));

				SetContextFont (TinyFontBold);
				t.align = ALIGN_LEFT;
				t.baseline.x = RES_SCALE (146);
				t.baseline.y = cy + RES_SCALE (9);
				snprintf (buf, sizeof buf, "%s%.22s", sel ? "> " : "  ", pd22_mod_name (mid));
				t.pStr = buf;
				SetContextForeGroundColor (sel
						? BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF)
						: (unlocked
								? BUILD_COLOR_RGBA (0x67, 0xE8, 0xF9, 0xFF)
								: BUILD_COLOR_RGBA (0x64, 0x74, 0x8B, 0xFF)));
				font_DrawText (&t);

				SetContextFont (TinyFont);
				t.align = ALIGN_RIGHT;
				t.baseline.x = SCREEN_WIDTH - RES_SCALE (9);
				if (!unlocked)
				{
					t.pStr = PD21_IsFactionExclusiveModule (mid) ? "ALIEN" : "KRELL";
					SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFB, 0x71, 0x85, 0xFF));
				}
				else if (!compat)
				{
					t.pStr = weapMod ? "WEAP!" : "INT!";
					SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFB, 0xBF, 0x24, 0xFF));
				}
				else
				{
					snprintf (buf, sizeof buf, "%uRU", (unsigned)cost);
					t.pStr = buf;
					SetContextForeGroundColor (GLOBAL_SIS (ResUnits) >= cost
							? BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF)
							: BUILD_COLOR_RGBA (0xFB, 0x71, 0x85, 0xFF));
				}
				font_DrawText (&t);

				t.align = ALIGN_LEFT;
				t.baseline.x = RES_SCALE (146);
				t.baseline.y = cy + RES_SCALE (20);
				if (!unlocked)
					snprintf (buf, sizeof buf, "%.34s", PD21_GetModuleSourceHint (mid));
				else
					snprintf (buf, sizeof buf, "%.34s", pd22_mod_desc (mid));
				t.pStr = buf;
				SetContextForeGroundColor (unlocked
						? BUILD_COLOR_RGBA (0xCB, 0xD5, 0xE1, 0xFF)
						: BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
				font_DrawText (&t);

				t.baseline.y = cy + RES_SCALE (29);
				snprintf (buf, sizeof buf, "%s | ECHO %+d",
						weapMod ? "WEAPON BAY" : "INTERNAL BAY", (int)ed);
				t.pStr = buf;
				SetContextForeGroundColor (ed < 0
						? BUILD_COLOR_RGBA (0x5E, 0xEA, 0xD4, 0xFF)
						: (ed > 0
								? BUILD_COLOR_RGBA (0xFB, 0xBF, 0x24, 0xFF)
								: BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF)));
				font_DrawText (&t);
			}
		}
	}
	else if (pDD->tab == 1)
	{
		/* ---- TAB 1: 4 PRECURSOR FLAGSHIP CHASSIS ---- */
		int activeCh = PD9_GetActiveChassis ();
		for (i = 0; i < PD9_NUM_CHASSIS; ++i)
		{
			const PD9ChassisInfo *ci = PD9_GetChassisInfo (i);
			BOOLEAN sel = (i == pDD->chassisSel);
			BOOLEAN unlocked = PD9_IsChassisUnlocked (i);
			BOOLEAN isAct = (i == activeCh);
			COORD cy = RES_SCALE (32 + i * 36);

			box.corner.x = RES_SCALE (6); box.corner.y = cy;
			box.extent.width = SCREEN_WIDTH - RES_SCALE (12);
			box.extent.height = RES_SCALE (34);
			SetContextForeGroundColor (sel
					? BUILD_COLOR_RGBA (0x12, 0x26, 0x40, 0xFF)
					: BUILD_COLOR_RGBA (0x08, 0x12, 0x24, 0xFF));
			DrawFilledRectangle (&box);
			pd22_draw_outline (&box, sel
					? BUILD_COLOR_RGBA (0x5E, 0xEA, 0xD4, 0xFF)
					: (isAct
							? BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF)
							: BUILD_COLOR_RGBA (0x1E, 0x3A, 0x5C, 0xFF)));

			SetContextFont (TinyFontBold);
			t.align = ALIGN_LEFT;
			t.baseline.x = RES_SCALE (12);
			t.baseline.y = cy + RES_SCALE (9);
			snprintf (buf, sizeof buf, "%s%d. %s",
					sel ? "> " : "  ", i + 1, unlocked ? ci->name : "SEALED HULL BLUEPRINT");
			t.pStr = buf;
			SetContextForeGroundColor (sel
					? BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF)
					: (unlocked
							? BUILD_COLOR_RGBA (0x67, 0xE8, 0xF9, 0xFF)
							: BUILD_COLOR_RGBA (0x64, 0x74, 0x8B, 0xFF)));
			font_DrawText (&t);

			SetContextFont (TinyFont);
			t.align = ALIGN_RIGHT;
			t.baseline.x = SCREEN_WIDTH - RES_SCALE (12);
			t.pStr = isAct ? "ACTIVE" : (unlocked ? "READY" : "SEALED");
			SetContextForeGroundColor (isAct
					? BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF)
					: (unlocked
							? BUILD_COLOR_RGBA (0x5E, 0xEA, 0xD4, 0xFF)
							: BUILD_COLOR_RGBA (0x64, 0x74, 0x8B, 0xFF)));
			font_DrawText (&t);

			t.align = ALIGN_LEFT;
			t.baseline.x = RES_SCALE (12);
			t.baseline.y = cy + RES_SCALE (20);
			if (unlocked)
				snprintf (buf, sizeof buf, "SPD %d%%  |  ARM %d%%  |  FUEL %d%%  |  ECHO %+d",
						ci->speedPct, ci->armorPct, ci->fuelBurnPct, (int)ci->echoDelta);
			else
				snprintf (buf, sizeof buf, "UNLOCK: %.62s", ci->unlockHint ? ci->unlockHint : "Acquire blueprint");
			t.pStr = buf;
			SetContextForeGroundColor (unlocked
					? BUILD_COLOR_RGBA (0x7D, 0xD3, 0xFC, 0xFF)
					: BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
			font_DrawText (&t);

			t.baseline.y = cy + RES_SCALE (29);
			if (unlocked)
				snprintf (buf, sizeof buf, "%.58s", ci->perkSummary ? ci->perkSummary : ci->role);
			else
				snprintf (buf, sizeof buf, "Encrypted until acquired at The Lantern / Krell.");
			t.pStr = buf;
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xCB, 0xD5, 0xE1, 0xFF));
			font_DrawText (&t);
		}
	}
	else
	{
		/* ---- TAB 2: RESUPPLY (Fuel, Lander, Crew, Thruster, Jets) ---- */
		DWORD fCur = GLOBAL_SIS (FuelOnBoard) / FUEL_TANK_SCALE;
		DWORD fCap = GetFuelTankCapacity () / FUEL_TANK_SCALE;
		DWORD cCur = GLOBAL_SIS (CrewEnlisted);
		DWORD cCap = GetCrewPodCapacity ();
		int eDrv = pd22_count_empty_drives ();
		int eJet = pd22_count_empty_jets ();
		char titles[5][44];
		char descs[5][64];
		char badges[5][24];
		BOOLEAN okRow[5];

		snprintf (titles[0], sizeof titles[0], "FILL FUEL TANKS (%u/%u F)", (unsigned)fCur, (unsigned)fCap);
		snprintf (descs[0], sizeof descs[0], "Refuels at %d RU per unit (fills all you can afford).", FUEL_COST_RU);
		{
			DWORD need = (fCap > fCur) ? (fCap - fCur) * FUEL_COST_RU : 0;
			if (fCap <= fCur) { snprintf (badges[0], sizeof badges[0], "FULL"); okRow[0] = FALSE; }
			else { snprintf (badges[0], sizeof badges[0], "%u RU", (unsigned)need); okRow[0] = (GLOBAL_SIS (ResUnits) >= FUEL_COST_RU); }
		}

		snprintf (titles[1], sizeof titles[1], "PLANET LANDER (%u/%d)", (unsigned)GLOBAL_SIS (NumLanders), MAX_LANDERS);
		snprintf (descs[1], sizeof descs[1], "Adds a reinforced mineral/bio survey lander.");
		if (GLOBAL_SIS (NumLanders) >= MAX_LANDERS) { snprintf (badges[1], sizeof badges[1], "FULL"); okRow[1] = FALSE; }
		else { snprintf (badges[1], sizeof badges[1], "500 RU"); okRow[1] = (GLOBAL_SIS (ResUnits) >= 500); }

		snprintf (titles[2], sizeof titles[2], "RECRUIT CREW +10 (%u/%u)", (unsigned)cCur, (unsigned)cCap);
		snprintf (descs[2], sizeof descs[2], "Replenishes flagship bridge crew (3 RU each).");
		if (cCap <= cCur) { snprintf (badges[2], sizeof badges[2], "FULL"); okRow[2] = FALSE; }
		else { snprintf (badges[2], sizeof badges[2], "30 RU"); okRow[2] = (GLOBAL_SIS (ResUnits) >= 3); }

		snprintf (titles[3], sizeof titles[3], "FUSION THRUSTER (%d/%d FREE)", eDrv, NUM_DRIVE_SLOTS);
		snprintf (descs[3], sizeof descs[3], "Increases HyperSpace & combat top speed.");
		if (eDrv <= 0) { snprintf (badges[3], sizeof badges[3], "FULL"); okRow[3] = FALSE; }
		else { snprintf (badges[3], sizeof badges[3], "500 RU"); okRow[3] = (GLOBAL_SIS (ResUnits) >= 500); }

		snprintf (titles[4], sizeof titles[4], "TURNING JETS (%d/%d FREE)", eJet, NUM_JET_SLOTS);
		snprintf (descs[4], sizeof descs[4], "Improves flagship angular turn speed.");
		if (eJet <= 0) { snprintf (badges[4], sizeof badges[4], "FULL"); okRow[4] = FALSE; }
		else { snprintf (badges[4], sizeof badges[4], "500 RU"); okRow[4] = (GLOBAL_SIS (ResUnits) >= 500); }

		for (i = 0; i < 5; ++i)
		{
			BOOLEAN sel = (i == pDD->resupplySel);
			COORD cy = RES_SCALE (32 + i * 28);

			box.corner.x = RES_SCALE (6); box.corner.y = cy;
			box.extent.width = SCREEN_WIDTH - RES_SCALE (12);
			box.extent.height = RES_SCALE (26);
			SetContextForeGroundColor (sel
					? BUILD_COLOR_RGBA (0x12, 0x26, 0x40, 0xFF)
					: BUILD_COLOR_RGBA (0x08, 0x12, 0x24, 0xFF));
			DrawFilledRectangle (&box);
			pd22_draw_outline (&box, sel
					? BUILD_COLOR_RGBA (0x5E, 0xEA, 0xD4, 0xFF)
					: BUILD_COLOR_RGBA (0x1E, 0x3A, 0x5C, 0xFF));

			SetContextFont (TinyFontBold);
			t.align = ALIGN_LEFT;
			t.baseline.x = RES_SCALE (12);
			t.baseline.y = cy + RES_SCALE (10);
			snprintf (buf, sizeof buf, "%s%s", sel ? "> " : "  ", titles[i]);
			t.pStr = buf;
			SetContextForeGroundColor (sel
					? BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF)
					: BUILD_COLOR_RGBA (0x67, 0xE8, 0xF9, 0xFF));
			font_DrawText (&t);

			SetContextFont (TinyFont);
			t.align = ALIGN_RIGHT;
			t.baseline.x = SCREEN_WIDTH - RES_SCALE (12);
			t.pStr = badges[i];
			SetContextForeGroundColor (okRow[i]
					? BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF)
					: BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
			font_DrawText (&t);

			t.align = ALIGN_LEFT;
			t.baseline.x = RES_SCALE (12);
			t.baseline.y = cy + RES_SCALE (20);
			t.pStr = descs[i];
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xCB, 0xD5, 0xE1, 0xFF));
			font_DrawText (&t);
		}
	}

	/* ---- STATUS BANNER ---- */
	box.corner.x = RES_SCALE (5); box.corner.y = RES_SCALE (178);
	box.extent.width = SCREEN_WIDTH - RES_SCALE (10);
	box.extent.height = RES_SCALE (20);
	SetContextForeGroundColor (pDD->statusOk
			? BUILD_COLOR_RGBA (0x0A, 0x24, 0x1E, 0xFF)
			: BUILD_COLOR_RGBA (0x0A, 0x14, 0x26, 0xFF));
	DrawFilledRectangle (&box);
	pd22_draw_outline (&box, pDD->statusOk
			? BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF)
			: BUILD_COLOR_RGBA (0x1E, 0x4D, 0x6B, 0xFF));

	SetContextFont (TinyFont);
	t.align = ALIGN_CENTER;
	t.baseline.x = SCREEN_WIDTH / 2;
	t.baseline.y = RES_SCALE (191);
	t.pStr = pDD->statusBanner[0]
			? pDD->statusBanner
			: "L/R: BAY  |  UP/DN: SELECT  |  ENTER: APPLY / MEND";
	SetContextForeGroundColor (pDD->statusOk
			? BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF)
			: BUILD_COLOR_RGBA (0xE2, 0xE8, 0xF0, 0xFF));
	font_DrawText (&t);

	/* ---- FOOTER ---- */
	box.corner.x = RES_SCALE (5); box.corner.y = RES_SCALE (202);
	box.extent.width = SCREEN_WIDTH - RES_SCALE (10);
	box.extent.height = RES_SCALE (32);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x07, 0x10, 0x20, 0xFF));
	DrawFilledRectangle (&box);
	pd22_draw_outline (&box, BUILD_COLOR_RGBA (0x1E, 0x4D, 0x6B, 0xFF));

	SetContextFont (TinyFont);
	t.align = ALIGN_CENTER;
	t.baseline.x = SCREEN_WIDTH / 2;
	t.baseline.y = RES_SCALE (214);
	if (pDD->tab == 0)
	{
		snprintf (buf, sizeof buf, "MOD %d/%d  |  M: MEND BAY  |  X: STRIP  |  TAB/1/2/3: TABS",
				pDD->modSel + 1, PD22_MOD_TOTAL);
		t.pStr = buf;
	}
	else if (pDD->tab == 1)
		t.pStr = "ENTER: SWAP CHASSIS (FRESH BAYS)  |  V: 360 VIEWER";
	else
		t.pStr = "UP/DOWN: ITEM  |  ENTER: PURCHASE  |  TAB/1/2/3: TABS";
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x7D, 0xD3, 0xFC, 0xFF));
	font_DrawText (&t);

	t.baseline.y = RES_SCALE (226);
	t.pStr = "C: CLASSIC OUTFIT   |   ESC: RETURN TO LANTERN BASE";
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
	font_DrawText (&t);

	UnbatchGraphics ();
}

static void
pd22_drydock_mend_bay (PD22DrydockUIState *pDD)
{
	int kits = PD21_GetCommodity (PD21_COM_HULL_PATCH);
	if (!PD16_IS_SLOT_DAMAGED (pDD->baySel))
	{
		snprintf (pDD->statusBanner, sizeof pDD->statusBanner,
				"BAY #%d IS ALREADY INTACT!", pDD->baySel);
		pDD->statusOk = FALSE;
		PlayMenuSound (MENU_SOUND_FAILURE);
		return;
	}
	if (kits > 0)
	{
		PD21_AddCommodity (PD21_COM_HULL_PATCH, -1);
		PD16_REPAIR_SLOT (pDD->baySel);
		snprintf (pDD->statusBanner, sizeof pDD->statusBanner,
				"MENDED BAY #%d WITH 1 HULL-PATCH KIT (0 RU)!", pDD->baySel);
		pDD->statusOk = TRUE;
		PlayMenuSound (MENU_SOUND_SUCCESS);
	}
	else if (GLOBAL_SIS (ResUnits) >= PD16_BAY_REPAIR_COST_RU)
	{
		GLOBAL_SIS (ResUnits) -= PD16_BAY_REPAIR_COST_RU;
		PD16_REPAIR_SLOT (pDD->baySel);
		snprintf (pDD->statusBanner, sizeof pDD->statusBanner,
				"MENDED BAY #%d FOR %u RU!", pDD->baySel, (unsigned)PD16_BAY_REPAIR_COST_RU);
		pDD->statusOk = TRUE;
		PlayMenuSound (MENU_SOUND_SUCCESS);
	}
	else
	{
		snprintf (pDD->statusBanner, sizeof pDD->statusBanner,
				"NEED 1 HULL-PATCH KIT OR %u RU TO MEND BAY #%d",
				(unsigned)PD16_BAY_REPAIR_COST_RU, pDD->baySel);
		pDD->statusOk = FALSE;
		PlayMenuSound (MENU_SOUND_FAILURE);
	}
}

static void
pd22_drydock_strip_bay (PD22DrydockUIState *pDD)
{
	BYTE oldMod = GLOBAL_SIS (ModuleSlots[pDD->baySel]);
	DWORD refund;
	if (!IS_VALID_MODULE (oldMod))
	{
		snprintf (pDD->statusBanner, sizeof pDD->statusBanner, "BAY #%d IS EMPTY!", pDD->baySel);
		pDD->statusOk = FALSE;
		PlayMenuSound (MENU_SOUND_FAILURE);
		return;
	}
	refund = PD8_GetModuleBaseCostRU (oldMod);
	GLOBAL_SIS (ModuleSlots[pDD->baySel]) = (BYTE)(EMPTY_SLOT + 2);
	GLOBAL_SIS (ResUnits) += refund;
	{
		DWORD fCap = GetFuelTankCapacity ();
		DWORD cCap = GetCrewPodCapacity ();
		if (GLOBAL_SIS (FuelOnBoard) > fCap)
			GLOBAL_SIS (FuelOnBoard) = fCap;
		if (GLOBAL_SIS (CrewEnlisted) > cCap)
			GLOBAL_SIS (CrewEnlisted) = (COUNT)cCap;
	}
	snprintf (pDD->statusBanner, sizeof pDD->statusBanner,
			"STRIPPED %.18s (+%u RU)", pd22_mod_name (oldMod), (unsigned)refund);
	pDD->statusOk = TRUE;
	PlayMenuSound (MENU_SOUND_SUCCESS);
}

static void
pd22_drydock_install_or_mend (PD22DrydockUIState *pDD)
{
	BYTE modId = g_pd22_all_modules[pDD->modSel];
	BYTE oldMod = GLOBAL_SIS (ModuleSlots[pDD->baySel]);
	DWORD cost, refund = 0;

	if (PD16_IS_SLOT_DAMAGED (pDD->baySel))
	{
		pd22_drydock_mend_bay (pDD);
		return;
	}
	if (!PD8_IsModuleUnlocked (modId))
	{
		snprintf (pDD->statusBanner, sizeof pDD->statusBanner,
				"LOCKED: %.42s", PD21_GetModuleSourceHint (modId));
		pDD->statusOk = FALSE;
		PlayMenuSound (MENU_SOUND_FAILURE);
		return;
	}
	if (PD8_IsAnyWeapon (modId) != pd22_is_weapon_bay (pDD->baySel))
	{
		snprintf (pDD->statusBanner, sizeof pDD->statusBanner,
				PD8_IsAnyWeapon (modId)
						? "WEAPONS ONLY MOUNT IN BAYS 0, 13, 14, OR 15!"
						: "UTILITY/DEFENSE MOUNTS IN INTERNAL BAYS 1..12!");
		pDD->statusOk = FALSE;
		PlayMenuSound (MENU_SOUND_FAILURE);
		return;
	}
	cost = PD8_GetModuleCostRU (modId);
	if (IS_VALID_MODULE (oldMod))
		refund = PD8_GetModuleBaseCostRU (oldMod);
	if (GLOBAL_SIS (ResUnits) + refund < cost)
	{
		snprintf (pDD->statusBanner, sizeof pDD->statusBanner,
				"NEED %u RU FOR %.18s!", (unsigned)(cost - refund), pd22_mod_name (modId));
		pDD->statusOk = FALSE;
		PlayMenuSound (MENU_SOUND_FAILURE);
		return;
	}
	GLOBAL_SIS (ResUnits) = GLOBAL_SIS (ResUnits) + refund - cost;
	GLOBAL_SIS (ModuleSlots[pDD->baySel]) = modId;
	{
		DWORD fCap = GetFuelTankCapacity ();
		DWORD cCap = GetCrewPodCapacity ();
		if (GLOBAL_SIS (FuelOnBoard) > fCap)
			GLOBAL_SIS (FuelOnBoard) = fCap;
		if (GLOBAL_SIS (CrewEnlisted) > cCap)
			GLOBAL_SIS (CrewEnlisted) = (COUNT)cCap;
	}
	snprintf (pDD->statusBanner, sizeof pDD->statusBanner,
			"INSTALLED %.18s IN BAY #%d!", pd22_mod_name (modId), pDD->baySel);
	pDD->statusOk = TRUE;
	PlayMenuSound (MENU_SOUND_SUCCESS);
}

static void
pd22_drydock_resupply (PD22DrydockUIState *pDD)
{
	int i;
	if (pDD->resupplySel == 0)
	{
		DWORD fCur = GLOBAL_SIS (FuelOnBoard) / FUEL_TANK_SCALE;
		DWORD fCap = GetFuelTankCapacity () / FUEL_TANK_SCALE;
		DWORD canBuy = GLOBAL_SIS (ResUnits) / FUEL_COST_RU;
		DWORD need = (fCap > fCur) ? (fCap - fCur) : 0;
		DWORD add = (canBuy < need) ? canBuy : need;
		if (need == 0)
		{
			snprintf (pDD->statusBanner, sizeof pDD->statusBanner, "FUEL TANKS ALREADY FULL!");
			pDD->statusOk = FALSE;
			PlayMenuSound (MENU_SOUND_FAILURE);
		}
		else if (add == 0)
		{
			snprintf (pDD->statusBanner, sizeof pDD->statusBanner, "NEED %d RU PER FUEL UNIT!", FUEL_COST_RU);
			pDD->statusOk = FALSE;
			PlayMenuSound (MENU_SOUND_FAILURE);
		}
		else
		{
			GLOBAL_SIS (ResUnits) -= add * FUEL_COST_RU;
			GLOBAL_SIS (FuelOnBoard) += add * FUEL_TANK_SCALE;
			snprintf (pDD->statusBanner, sizeof pDD->statusBanner,
					"REFUELED +%u UNITS (-%u RU)!", (unsigned)add, (unsigned)(add * FUEL_COST_RU));
			pDD->statusOk = TRUE;
			PlayMenuSound (MENU_SOUND_SUCCESS);
		}
	}
	else if (pDD->resupplySel == 1)
	{
		if (GLOBAL_SIS (NumLanders) >= MAX_LANDERS)
		{
			snprintf (pDD->statusBanner, sizeof pDD->statusBanner, "LANDER BAY ALREADY FULL!");
			pDD->statusOk = FALSE;
			PlayMenuSound (MENU_SOUND_FAILURE);
		}
		else if (GLOBAL_SIS (ResUnits) < 500)
		{
			snprintf (pDD->statusBanner, sizeof pDD->statusBanner, "NEED 500 RU FOR PLANET LANDER!");
			pDD->statusOk = FALSE;
			PlayMenuSound (MENU_SOUND_FAILURE);
		}
		else
		{
			GLOBAL_SIS (ResUnits) -= 500;
			GLOBAL_SIS (NumLanders)++;
			snprintf (pDD->statusBanner, sizeof pDD->statusBanner,
					"BOUGHT PLANET LANDER! (%u/%d)", (unsigned)GLOBAL_SIS (NumLanders), MAX_LANDERS);
			pDD->statusOk = TRUE;
			PlayMenuSound (MENU_SOUND_SUCCESS);
		}
	}
	else if (pDD->resupplySel == 2)
	{
		DWORD cCur = GLOBAL_SIS (CrewEnlisted);
		DWORD cCap = GetCrewPodCapacity ();
		DWORD need = (cCap > cCur) ? (cCap - cCur) : 0;
		DWORD add = (need > 10) ? 10 : need;
		DWORD afford = GLOBAL_SIS (ResUnits) / 3;
		if (add > afford) add = afford;
		if (need == 0)
		{
			snprintf (pDD->statusBanner, sizeof pDD->statusBanner, "CREW PODS ALREADY FULL!");
			pDD->statusOk = FALSE;
			PlayMenuSound (MENU_SOUND_FAILURE);
		}
		else if (add == 0)
		{
			snprintf (pDD->statusBanner, sizeof pDD->statusBanner, "NEED 3 RU PER CREW MEMBER!");
			pDD->statusOk = FALSE;
			PlayMenuSound (MENU_SOUND_FAILURE);
		}
		else
		{
			GLOBAL_SIS (ResUnits) -= add * 3;
			GLOBAL_SIS (CrewEnlisted) += (COUNT)add;
			snprintf (pDD->statusBanner, sizeof pDD->statusBanner,
					"RECRUITED +%u CREW (-%u RU)!", (unsigned)add, (unsigned)(add * 3));
			pDD->statusOk = TRUE;
			PlayMenuSound (MENU_SOUND_SUCCESS);
		}
	}
	else if (pDD->resupplySel == 3)
	{
		if (GLOBAL_SIS (ResUnits) < 500)
		{
			snprintf (pDD->statusBanner, sizeof pDD->statusBanner, "NEED 500 RU FOR FUSION THRUSTER!");
			pDD->statusOk = FALSE;
			PlayMenuSound (MENU_SOUND_FAILURE);
			return;
		}
		for (i = 0; i < NUM_DRIVE_SLOTS; ++i)
		{
			if (GLOBAL_SIS (DriveSlots[i]) >= EMPTY_SLOT)
			{
				GLOBAL_SIS (DriveSlots[i]) = FUSION_THRUSTER;
				GLOBAL_SIS (ResUnits) -= 500;
				snprintf (pDD->statusBanner, sizeof pDD->statusBanner,
						"INSTALLED FUSION THRUSTER (-500 RU)!");
				pDD->statusOk = TRUE;
				PlayMenuSound (MENU_SOUND_SUCCESS);
				return;
			}
		}
		snprintf (pDD->statusBanner, sizeof pDD->statusBanner, "ALL DRIVE SLOTS FULL!");
		pDD->statusOk = FALSE;
		PlayMenuSound (MENU_SOUND_FAILURE);
	}
	else if (pDD->resupplySel == 4)
	{
		if (GLOBAL_SIS (ResUnits) < 500)
		{
			snprintf (pDD->statusBanner, sizeof pDD->statusBanner, "NEED 500 RU FOR TURNING JETS!");
			pDD->statusOk = FALSE;
			PlayMenuSound (MENU_SOUND_FAILURE);
			return;
		}
		for (i = 0; i < NUM_JET_SLOTS; ++i)
		{
			if (GLOBAL_SIS (JetSlots[i]) >= EMPTY_SLOT)
			{
				GLOBAL_SIS (JetSlots[i]) = TURNING_JETS;
				GLOBAL_SIS (ResUnits) -= 500;
				snprintf (pDD->statusBanner, sizeof pDD->statusBanner,
						"INSTALLED TURNING JETS (-500 RU)!");
				pDD->statusOk = TRUE;
				PlayMenuSound (MENU_SOUND_SUCCESS);
				return;
			}
		}
		snprintf (pDD->statusBanner, sizeof pDD->statusBanner, "ALL TURNING JET SLOTS FULL!");
		pDD->statusOk = FALSE;
		PlayMenuSound (MENU_SOUND_FAILURE);
	}
}

static BOOLEAN
pd22_drydock_do_input (void *pInputState)
{
	PD22DrydockUIState *pDD = (PD22DrydockUIState *)pInputState;
	UniChar ch;
	BOOLEAN dirty = FALSE;
	BOOLEAN doSelect = FALSE;
	BOOLEAN doMend = FALSE;
	BOOLEAN doStrip = FALSE;
	BOOLEAN doViewer = FALSE;

	if (GLOBAL (CurrentActivity) & (CHECK_ABORT | CHECK_LOAD))
		return FALSE;

	if (PulsedInputState.menu[KEY_MENU_CANCEL])
	{
		PlayMenuSound (MENU_SOUND_CANCEL);
		return FALSE;
	}
	if (PulsedInputState.menu[KEY_MENU_LEFT])
	{
		if (pDD->tab == 0)
		{
			pDD->baySel = (pDD->baySel + NUM_MODULE_SLOTS - 1) % NUM_MODULE_SLOTS;
			PlayMenuSound (MENU_SOUND_MOVE);
			dirty = TRUE;
		}
	}
	else if (PulsedInputState.menu[KEY_MENU_RIGHT])
	{
		if (pDD->tab == 0)
		{
			pDD->baySel = (pDD->baySel + 1) % NUM_MODULE_SLOTS;
			PlayMenuSound (MENU_SOUND_MOVE);
			dirty = TRUE;
		}
	}
	if (PulsedInputState.menu[KEY_MENU_UP])
	{
		if (pDD->tab == 0)
			pDD->modSel = (pDD->modSel + PD22_MOD_TOTAL - 1) % PD22_MOD_TOTAL;
		else if (pDD->tab == 1)
			pDD->chassisSel = (pDD->chassisSel + PD9_NUM_CHASSIS - 1) % PD9_NUM_CHASSIS;
		else
			pDD->resupplySel = (pDD->resupplySel + 4) % 5;
		PlayMenuSound (MENU_SOUND_MOVE);
		dirty = TRUE;
	}
	else if (PulsedInputState.menu[KEY_MENU_DOWN])
	{
		if (pDD->tab == 0)
			pDD->modSel = (pDD->modSel + 1) % PD22_MOD_TOTAL;
		else if (pDD->tab == 1)
			pDD->chassisSel = (pDD->chassisSel + 1) % PD9_NUM_CHASSIS;
		else
			pDD->resupplySel = (pDD->resupplySel + 1) % 5;
		PlayMenuSound (MENU_SOUND_MOVE);
		dirty = TRUE;
	}
	if (PulsedInputState.menu[KEY_MENU_SELECT])
		doSelect = TRUE;

	while ((ch = GetNextCharacter ()) != 0)
	{
		if (ch == '1') { pDD->tab = 0; PlayMenuSound (MENU_SOUND_MOVE); dirty = TRUE; }
		else if (ch == '2') { pDD->tab = 1; PlayMenuSound (MENU_SOUND_MOVE); dirty = TRUE; }
		else if (ch == '3') { pDD->tab = 2; PlayMenuSound (MENU_SOUND_MOVE); dirty = TRUE; }
		else if (ch == '\t') { pDD->tab = (pDD->tab + 1) % 3; PlayMenuSound (MENU_SOUND_MOVE); dirty = TRUE; }
		else if (ch == 'm' || ch == 'M') doMend = TRUE;
		else if (ch == 'x' || ch == 'X') doStrip = TRUE;
		else if (ch == 'v' || ch == 'V') doViewer = TRUE;
		else if (ch == 'c' || ch == 'C')
		{
			pDD->wantClassic = TRUE;
			return FALSE;
		}
		else if (ch == 27)
		{
			PlayMenuSound (MENU_SOUND_CANCEL);
			return FALSE;
		}
		else if (ch == '\r' || ch == '\n' || ch == ' ')
			doSelect = TRUE;
	}

	if (doMend && pDD->tab == 0)
	{
		pd22_drydock_mend_bay (pDD);
		dirty = TRUE;
	}
	else if (doStrip && pDD->tab == 0)
	{
		pd22_drydock_strip_bay (pDD);
		dirty = TRUE;
	}
	else if (doViewer && pDD->tab == 1)
	{
		pDD->nestedViewerUsed = TRUE;
		PD9_ShowBlueprintViewer (pDD->chassisSel);
		dirty = TRUE;
	}
	else if (doSelect)
	{
		if (pDD->tab == 0)
			pd22_drydock_install_or_mend (pDD);
		else if (pDD->tab == 1)
		{
			if (!PD9_IsChassisUnlocked (pDD->chassisSel))
			{
				snprintf (pDD->statusBanner, sizeof pDD->statusBanner,
						"BLUEPRINT SEALED - ACQUIRE AT KRELL / LANTERN FIRST");
				pDD->statusOk = FALSE;
				PlayMenuSound (MENU_SOUND_FAILURE);
			}
			else if (PD9_SetActiveChassis (pDD->chassisSel))
			{
				PD16_SET_DAMAGED_SLOTS (0);
				snprintf (pDD->statusBanner, sizeof pDD->statusBanner,
						"COMMISSIONED %s! (ALL BAYS INTACT)",
						PD9_GetChassisInfo (pDD->chassisSel)->name);
				pDD->statusOk = TRUE;
				PlayMenuSound (MENU_SOUND_SUCCESS);
			}
		}
		else
			pd22_drydock_resupply (pDD);
		dirty = TRUE;
	}

	if (dirty)
		pd22_drydock_render (pDD);

	SleepThread (ONE_SECOND / 30);
	return TRUE;
}

BOOLEAN
PD22_ShowDrydockScreen (void)
{
	CONTEXT OldContext;
	RECT old_r;
	PD22DrydockUIState dd;
	int i;

	memset (&dd, 0, sizeof dd);
	dd.InputFunc = pd22_drydock_do_input;
	/* Start cursor on the first cracked bay if any, otherwise bay 14 (first spare) */
	dd.baySel = 14;
	for (i = 0; i < NUM_MODULE_SLOTS; ++i)
	{
		if (PD16_IS_SLOT_DAMAGED (i))
		{
			dd.baySel = i;
			break;
		}
	}

	OldContext = SetContext (ScreenContext);
	GetContextClipRect (&old_r);
	SetContextClipRect (NULL);
	LoadIntoExtraScreen (NULL);

	g_pd22_in_drydock = TRUE;
	EnterCharacterMode ();
	FlushInput ();
	while (GetNextCharacter () != 0) {}
	pd22_drydock_render (&dd);
	SetMenuSounds (MENU_SOUND_NONE, MENU_SOUND_NONE);
	DoInput (&dd, TRUE);
	ExitCharacterMode ();
	g_pd22_in_drydock = FALSE;

	if (!dd.nestedViewerUsed)
		DrawFromExtraScreen (NULL);
	SetContextClipRect (&old_r);
	SetContext (OldContext);
	FlushInput ();
	while (GetNextCharacter () != 0) {}

	return dd.wantClassic;
}

BOOLEAN
PD22_IsInDrydockScreen (void)
{
	return g_pd22_in_drydock;
}
