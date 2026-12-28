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

#include "options.h"
#include "colors.h"
#include "controls.h"
#include "menustat.h"
#include "gameopt.h"
#include "gamestr.h"
#include "resinst.h"
#include "menustat.h"
#include "nameref.h"
#include "settings.h"
#include "starbase.h"
#include "setup.h"
#include "sis.h"
#include "units.h"
#include "sounds.h"
#include "planets/planets.h"
		// for xxx_DISASTER
#include "libs/graphics/gfx_common.h"
#include "util.h"
#include "shipcont.h"
#include "pd8_modules.h"
#include "pd9_wonders.h"
#include "pd21_barter.h"

// How manyeth .png in the module.ani file is the first lander shield.
#define SHIELD_LOCATION_IN_MODULE_ANI (23 + 2 * NUM_PURCHASE_MODULES)
#define DOS_MENU (optDosMenus || IS_DOS)    // The DOS Menu window

enum
{
	OUTFIT_FUEL,
	OUTFIT_MODULES,
	OUTFIT_SAVELOAD,
	OUTFIT_EXIT,
	OUTFIT_DOFUEL
};

POINT lander_pos[MAX_LANDERS];
FONT ModuleFont;

static void
InitializeDOSLanderPos (void)
{	// Initialize the DOS lander icon positions
	int i;
	POINT temp[MAX_LANDERS] = { LANDER_DOS_PTS };

	if (!IS_DOS)
		return;

	if (lander_pos[0].x != RES_SCALE (temp[0].x))
	{
		for (i = 0; i < MAX_LANDERS; i++)
		{
			lander_pos[i].x = RES_SCALE (temp[i].x);
			lander_pos[i].y = RES_SCALE (temp[i].y);
		}
	}
}

// This is all for drawing the DOS version modules menu
#define MODULE_ORG_Y       RES_SCALE (36)
#define MODULE_SPACING_Y   RES_SCALE (16)

#define MODULE_COL_0       RES_SCALE (5)
#define MODULE_COL_1       RES_SCALE (61)

#define MODULE_SEL_ORG_X  (MODULE_COL_0 - RES_SCALE (1))
#define MODULE_SEL_WIDTH  (FIELD_WIDTH - RES_SCALE (3))

#define NAME_OFS_Y         RES_SCALE (2)
#define TEXT_BASELINE      RES_SCALE (6)
#define TEXT_SPACING_Y     RES_SCALE (7)

#define MAX_VIS_MODULES  5

typedef struct
{
	BYTE list[NUM_PURCHASE_MODULES + PD8_MOD_COUNT];
	// List of all modules player has
	COUNT count;
	// Number of modules in the list
	COUNT topIndex;
	// Index of the top module displayed
} MODULES_STATE;

MODULES_STATE ModuleState;

static void
DrawModuleStatus (COUNT index, COUNT pos, bool selected)
{
	RECT r;
	TEXT t;
	UNICODE buf[10];
	DWORD costRU = PD8_GetModuleCostRU ((BYTE)index);

	t.align = ALIGN_LEFT;
	t.baseline.x = MODULE_COL_0;

	r.extent.width = MODULE_SEL_WIDTH;
	r.extent.height = TEXT_SPACING_Y * 2;
	r.corner.x = MODULE_SEL_ORG_X;

	// draw line background
	r.corner.y = MODULE_ORG_Y + pos * MODULE_SPACING_Y + NAME_OFS_Y;
	SetContextForeGroundColor (selected ?
			MODULE_SELECTED_BACK_COLOR : MODULE_BACK_COLOR);
	DrawFilledRectangle (&r);
	SetContextFont (TinyFont);


	if (costRU)
	{	// print module name
		const char *label = PD8_IsExtendedModule ((BYTE)index)
				? PD8_GetModuleShortName ((BYTE)index)
				: (const char *)GAME_STRING (index + DOS_STARBASE_STRING_BASE);
		SetContextForeGroundColor (selected ?
				MODULE_SELECTED_COLOR : MODULE_NAME_COLOR);
		t.baseline.y = r.corner.y + TEXT_BASELINE;
		t.pStr = label;
		t.CharCount = utf8StringPos (t.pStr, ' ');
		font_DrawText (&t);
		t.baseline.y += TEXT_SPACING_Y;
		t.pStr = skipUTF8Chars (t.pStr, t.CharCount + 1);
		t.CharCount = (COUNT)~0;
		font_DrawText (&t);
		
		// print module cost
		SetContextForeGroundColor (selected ?
				MODULE_SELECTED_COLOR : MODULE_PRICE_COLOR);
		t.align = ALIGN_RIGHT;
		t.baseline.x = MODULE_COL_1 - RES_SCALE (2);
		t.baseline.y -= RES_SCALE (3);
		snprintf (buf, sizeof (buf), "%u", (unsigned)costRU);
		t.pStr = buf;
		t.CharCount = (COUNT)~0;
		font_DrawText (&t);
	}
	else
	{
		SetContextForeGroundColor (MODULE_PRICE_COLOR);
		r.corner.x += RES_SCALE (21);
		r.corner.y += RES_SCALE (6);
		r.extent.width >>= 2;
		r.extent.height = RES_SCALE (2);
		DrawFilledRectangle (&r);
	}
}

static void
DrawModuleDisplay (MODULES_STATE *modState)
{
	TEXT t;
	RECT r;
	COUNT i;

	r.corner.x = RES_SCALE (2);
	r.corner.y = RES_SCALE (20);
	r.extent.width = FIELD_WIDTH + RES_SCALE (1);
	r.extent.height = (RES_SCALE (129) - r.corner.y);

	if (!optCustomBorder && !IS_HD)
	{
		DrawStarConBox (&r, RES_SCALE (1),
				SHADOWBOX_MEDIUM_COLOR, SHADOWBOX_DARK_COLOR,
				TRUE, MODULE_BACK_COLOR, FALSE, TRANSPARENT);
	}
	else
		DrawBorder (DEVICE_CARGO_FRAME);

	// print the "MODULES" title
	SetContextFont (StarConFont);
	t.baseline.x = (STATUS_WIDTH >> 1) - RES_SCALE (1);
	t.baseline.y = r.corner.y + RES_SCALE (7);
	t.align = ALIGN_CENTER;
	t.pStr = GAME_STRING (STARBASE_STRING_BASE + 11);
	t.CharCount = (COUNT)~0;
	SetContextForeGroundColor (MODULE_SELECTED_COLOR);
	font_DrawText (&t);

	// print names and costs
	for (i = 0; i < MAX_VIS_MODULES; ++i)
	{
		COUNT modIndex = modState->topIndex + i;

		if (modIndex >= modState->count)
			break;

		DrawModuleStatus (modState->list[modIndex], i, false);
	}
}

static void
DrawModules (MODULES_STATE *modState, COUNT NewItem)
{
	CONTEXT OldContext = SetContext (StatusContext);

	BatchGraphics ();

	DrawModuleDisplay (modState);
	if (NewItem < modState->count)
		DrawModuleStatus (modState->list[NewItem],
				NewItem - modState->topIndex, true);

	UnbatchGraphics ();

	SetContext (OldContext);
}

static void
ManipulateModules (SIZE NewState)
{
	MODULES_STATE *modState;
	SIZE NewTop;
	COUNT listPos = 0, i;

	if (!DOS_MENU)
		return;

	modState = &ModuleState;
	NewTop = modState->topIndex;

	if (IS_EMPTY_SLOT_ID (NewState))
		return;

	for (i = 0; i < modState->count; ++i)
	{
		if (modState->list[i] == (BYTE)NewState)
		{
			listPos = i;
			break;
		}
	}

	if ((SIZE)listPos < NewTop || (SIZE)listPos >= NewTop + MAX_VIS_MODULES)
		modState->topIndex = listPos - listPos % MAX_VIS_MODULES;

	DrawModules (modState, listPos);
}

SIZE
InventoryModules (BYTE *pModuleMap, COUNT Size)
{
	BYTE i;
	SIZE ModulesOnBoard;

	ModulesOnBoard = 0;
	for (i = 0; i < NUM_PURCHASE_MODULES && Size > 0; ++i)
	{
		if (!PD8_IsModuleUnlocked (i))
			continue;
		*pModuleMap++ = i;
		++ModulesOnBoard;
		--Size;
	}
	for (i = PD8_MOD_FIRST; i <= PD8_MOD_LAST && Size > 0; ++i)
	{
		if (!PD8_IsModuleUnlocked (i))
			continue;
		*pModuleMap++ = i;
		++ModulesOnBoard;
		--Size;
	}

	return ModulesOnBoard;
}

static void
DrawModuleMenuText (RECT *r, int Index)
{
	TEXT text;
	SIZE leading;
	RECT block;
	UNICODE buf[256];
	COORD og_baseline_x;
	const char *labelStr;
	int lineCount = 0;

	if (IS_DOS)
		return;

	if (PD8_IsExtendedModule ((BYTE)Index))
		labelStr = PD8_GetModuleShortName ((BYTE)Index);
	else
		labelStr = (const char *)GAME_STRING (TDO_STARBASE_STRING_BASE + Index);

	if (!labelStr || !strlen (labelStr))
		return;

	SetContextFont (ModuleFont);

	GetContextFontLeading (&leading);

	SetContextForeGroundColor (MDL_RECT_COLOR);

	if (!optCustomBorder)
	{
		block = *r;
		block.extent.height = (leading << 1) - RES_SCALE (1);
		DrawFilledRectangle (&block);
	}
	else
		DrawBorder (TEXT_LABEL_FRAME);

	text.baseline.x = r->corner.x + (r->extent.width >> 1);
	text.baseline.y = r->corner.y + leading - RES_SCALE (1);
	og_baseline_x = text.baseline.x;

	utf8StringCopy ((char *)buf, sizeof (buf), labelStr);

	text.align = ALIGN_CENTER;
	text.pStr = strtok (buf, " ");
	text.CharCount = (COUNT)~0;

	while (text.pStr != NULL && lineCount < 2)
	{
		text.pStr = AlignText ((const UNICODE *)text.pStr,
				&text.baseline.x);
		text.CharCount = (COUNT)~0;

		font_DrawShadowedText (&text, WEST_SHADOW, MDL_TEXT_COLOR,
				MDL_SHADOW_COLOR);

		text.pStr = strtok (NULL, " ");
		text.CharCount = (COUNT)~0;
		text.baseline.y += leading;
		text.baseline.x = og_baseline_x;
		++lineCount;
	}
}

static void
DrawModuleStrings (MENU_STATE *pMS, BYTE NewModule)
{
	RECT r;
	STAMP s;
	CONTEXT OldContext;
	UNICODE bannerBuf[96];

	OldContext = SetContext (StatusContext);
	GetContextClipRect (&r);
	s.origin.x = RADAR_X - r.corner.x;
	s.origin.y = RADAR_Y - r.corner.y;

	BatchGraphics ();

	if (!IS_DOS)
	{
		r.corner.x = s.origin.x - RES_SCALE (1);
		r.corner.y = s.origin.y - RES_SCALE (11);
		r.extent.width = RADAR_WIDTH + RES_SCALE (2);
		r.extent.height = RES_SCALE (11);
		//	ClearSISRect (CLEAR_SIS_RADAR); // blinks otherwise
		SetContextForeGroundColor (MENU_FOREGROUND_COLOR);
		if (!optCustomBorder)
			DrawFilledRectangle (&r); // drawn over anyway
	}

	DrawBorder (SIS_RADAR_FRAME);

	if (IS_DOS)
	{
		RECT dosRect;

		dosRect.corner.x = RES_SCALE (2);
		dosRect.corner.y = RADAR_Y - RES_SCALE (1);
		dosRect.extent.width = RADAR_WIDTH + RES_SCALE (4);
		dosRect.extent.height = RADAR_HEIGHT + RES_SCALE (2);

		if (optCustomBorder)
		{
			dosRect.corner.x += RES_SCALE (2);
			dosRect.corner.y += RES_SCALE (2);
			dosRect.extent.width -= RES_SCALE (4);
			dosRect.extent.height -= RES_SCALE (4);
			SetContextForeGroundColor (BLACK_COLOR);
			DrawFilledRectangle (&dosRect);
		}
		else
		{
			if (!IS_HD)
			{
				DrawStarConBox (&dosRect, 1, PCMENU_TOP_LEFT_BORDER_COLOR,
						PCMENU_BOTTOM_RIGHT_BORDER_COLOR, TRUE,
						BLACK_COLOR, FALSE, TRANSPARENT);
			}
			else
			{
				DrawRenderedBox (&dosRect, TRUE, BLACK_COLOR,
						THIN_INNER_BEVEL, optCustomBorder);
			}
		}
	}

	if (IS_EMPTY_SLOT_ID (NewModule) || !IS_VALID_MODULE (NewModule))
	{
		BOOLEAN isDamaged = (pMS->CurState == EMPTY_SLOT + 2
				&& PD16_IS_SLOT_DAMAGED (pMS->delta_item));
		r.corner = s.origin;
		r.extent.width = RADAR_WIDTH;
		r.extent.height = RADAR_HEIGHT;

		if (isDamaged)
		{
			TEXT t;
			LINE l;
			RECT br, half;
			COORD cx = r.corner.x + (r.extent.width >> 1);
			COORD cy = r.corner.y + (r.extent.height >> 1);

			/* Deep space-slate blueprint backdrop */
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x0A, 0x0E, 0x1A, 0xFF));
			DrawFilledRectangle (&r);

			/* Subtle Precursor bronze-crimson frame */
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x9F, 0x12, 0x39, 0xFF));
			br = r; br.extent.height = RES_SCALE (1); DrawFilledRectangle (&br);
			br.corner.y = r.corner.y + r.extent.height - RES_SCALE (1); DrawFilledRectangle (&br);
			br = r; br.extent.width = RES_SCALE (1); DrawFilledRectangle (&br);
			br.corner.x = r.corner.x + r.extent.width - RES_SCALE (1); DrawFilledRectangle (&br);

			/* Cracked Precursor Artifact Relic (sheared left & right halves) */
			/* Left sheared casing half (tilted slightly up-left) */
			half.corner.x = cx - RES_SCALE (19);
			half.corner.y = cy - RES_SCALE (9);
			half.extent.width = RES_SCALE (17);
			half.extent.height = RES_SCALE (16);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x2A, 0x36, 0x4D, 0xFF));
			DrawFilledRectangle (&half);
			/* Metallic top bevel & dark bottom edge */
			br = half; br.extent.height = RES_SCALE (2);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x64, 0x74, 0x8B, 0xFF));
			DrawFilledRectangle (&br);
			br.corner.y = half.corner.y + half.extent.height - RES_SCALE (2);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x14, 0x1B, 0x29, 0xFF));
			DrawFilledRectangle (&br);
			/* Precursor bronze trim rib + glowing cyan glyph channel */
			br.corner.x = half.corner.x + RES_SCALE (3);
			br.corner.y = half.corner.y + RES_SCALE (4);
			br.extent.width = RES_SCALE (2);
			br.extent.height = RES_SCALE (8);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xB4, 0x53, 0x09, 0xFF));
			DrawFilledRectangle (&br);
			br.corner.x = half.corner.x + RES_SCALE (7);
			br.corner.y = half.corner.y + RES_SCALE (5);
			br.extent.width = RES_SCALE (6);
			br.extent.height = RES_SCALE (2);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x22, 0xD3, 0xEE, 0xFF));
			DrawFilledRectangle (&br);
			br.corner.y = half.corner.y + RES_SCALE (9);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x0E, 0x74, 0x90, 0xFF));
			DrawFilledRectangle (&br);

			/* Right sheared casing half (displaced slightly down-right) */
			half.corner.x = cx + RES_SCALE (2);
			half.corner.y = cy - RES_SCALE (7);
			half.extent.width = RES_SCALE (17);
			half.extent.height = RES_SCALE (16);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x23, 0x2E, 0x42, 0xFF));
			DrawFilledRectangle (&half);
			br = half; br.extent.height = RES_SCALE (2);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x52, 0x62, 0x78, 0xFF));
			DrawFilledRectangle (&br);
			br.corner.y = half.corner.y + half.extent.height - RES_SCALE (2);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x11, 0x16, 0x22, 0xFF));
			DrawFilledRectangle (&br);
			br.corner.x = half.corner.x + RES_SCALE (12);
			br.corner.y = half.corner.y + RES_SCALE (4);
			br.extent.width = RES_SCALE (2);
			br.extent.height = RES_SCALE (8);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xB4, 0x53, 0x09, 0xFF));
			DrawFilledRectangle (&br);
			br.corner.x = half.corner.x + RES_SCALE (4);
			br.corner.y = half.corner.y + RES_SCALE (5);
			br.extent.width = RES_SCALE (6);
			br.extent.height = RES_SCALE (2);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x0E, 0x74, 0x90, 0xFF));
			DrawFilledRectangle (&br);
			br.corner.y = half.corner.y + RES_SCALE (9);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x22, 0xD3, 0xEE, 0xFF));
			DrawFilledRectangle (&br);

			/* Glowing jagged rift fracture splitting the relic down the center */
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xE1, 0x1D, 0x48, 0xFF));
			l.first.x = cx + RES_SCALE (4);  l.first.y = cy - RES_SCALE (12);
			l.second.x = cx - RES_SCALE (1); l.second.y = cy - RES_SCALE (4);
			DrawLine (&l, RES_SCALE (2));
			l.first = l.second;
			l.second.x = cx + RES_SCALE (3); l.second.y = cy + RES_SCALE (2);
			DrawLine (&l, RES_SCALE (2));
			l.first = l.second;
			l.second.x = cx - RES_SCALE (4); l.second.y = cy + RES_SCALE (11);
			DrawLine (&l, RES_SCALE (2));
			/* Branching hairline crack into left half */
			l.first.x = cx - RES_SCALE (1); l.first.y = cy - RES_SCALE (4);
			l.second.x = cx - RES_SCALE (9); l.second.y = cy - RES_SCALE (1);
			DrawLine (&l, RES_SCALE (1));
			/* Branching hairline crack into right half */
			l.first.x = cx + RES_SCALE (3); l.first.y = cy + RES_SCALE (2);
			l.second.x = cx + RES_SCALE (11); l.second.y = cy;
			DrawLine (&l, RES_SCALE (1));

			/* Bright amber-gold fissure energy core */
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFB, 0xBF, 0x24, 0xFF));
			l.first.x = cx + RES_SCALE (4);  l.first.y = cy - RES_SCALE (12);
			l.second.x = cx - RES_SCALE (1); l.second.y = cy - RES_SCALE (4);
			DrawLine (&l, RES_SCALE (1));
			l.first = l.second;
			l.second.x = cx + RES_SCALE (3); l.second.y = cy + RES_SCALE (2);
			DrawLine (&l, RES_SCALE (1));
			l.first = l.second;
			l.second.x = cx - RES_SCALE (4); l.second.y = cy + RES_SCALE (11);
			DrawLine (&l, RES_SCALE (1));

			/* Dark charred fissure core dots */
			br.extent.width = RES_SCALE (2);
			br.extent.height = RES_SCALE (2);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x08, 0x05, 0x10, 0xFF));
			br.corner.x = cx - RES_SCALE (1); br.corner.y = cy - RES_SCALE (4);
			DrawFilledRectangle (&br);
			br.corner.x = cx + RES_SCALE (2); br.corner.y = cy + RES_SCALE (2);
			DrawFilledRectangle (&br);

			/* Clean dark strip behind top & bottom captions for razor-sharp readability */
			br.corner.x = r.corner.x + RES_SCALE (1);
			br.corner.y = r.corner.y + RES_SCALE (1);
			br.extent.width = r.extent.width - RES_SCALE (2);
			br.extent.height = RES_SCALE (9);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x0D, 0x11, 0x20, 0xFF));
			DrawFilledRectangle (&br);

			br.corner.y = r.corner.y + r.extent.height - RES_SCALE (10);
			DrawFilledRectangle (&br);

			SetContextFont (TinyFont);
			t.align = ALIGN_CENTER;
			t.CharCount = (COUNT)~0;
			t.baseline.x = cx;
			t.baseline.y = r.corner.y + RES_SCALE (8);
			t.pStr = "CRACKED BAY";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFD, 0xBA, 0x74, 0xFF));
			font_DrawText (&t);

			SetContextFont (TinyFont);
			t.baseline.y = r.corner.y + r.extent.height - RES_SCALE (3);
			if (PD21_GetCommodity (PD21_COM_HULL_PATCH) > 0)
			{
				t.pStr = "USE PATCH KIT";
				SetContextForeGroundColor (BRIGHT_GREEN_COLOR);
			}
			else
			{
				t.pStr = "REPAIR: 1500";
				SetContextForeGroundColor (GLOBAL_SIS (ResUnits) >= PD16_BAY_REPAIR_COST_RU
						? BRIGHT_GREEN_COLOR : BRIGHT_RED_COLOR);
			}
			font_DrawText (&t);

			if (PD21_GetCommodity (PD21_COM_HULL_PATCH) > 0)
			{
				snprintf (bannerBuf, sizeof bannerBuf,
						"DAMAGED BAY - PATCH KIT x%d (0 RU)",
						PD21_GetCommodity (PD21_COM_HULL_PATCH));
			}
			else
			{
				snprintf (bannerBuf, sizeof bannerBuf,
						"DAMAGED BAY - REPAIR (%u RU)",
						(unsigned)PD16_BAY_REPAIR_COST_RU);
			}
			DrawSISMessage (bannerBuf);
		}
		else
		{
			int dmgLeft = PD16_GetDamagedSlotCount ();
			SetContextForeGroundColor (BLACK_COLOR);
			DrawFilledRectangle (&r);

			if (dmgLeft > 0)
				snprintf (bannerBuf, sizeof bannerBuf,
						"INTACT BAY (%d CRK | ALIEN:%d/11 F:5:TRADE)",
						dmgLeft, PD21_GetUnlockedFactionTechCount ());
			else
				snprintf (bannerBuf, sizeof bannerBuf,
						"Empty Bay (Krell:%d/13 Alien:%d/11 F:5:TRADE)",
						PD8_GetUnlockedKrellTechCount (),
						PD21_GetUnlockedFactionTechCount ());
			DrawSISMessage (bannerBuf);
		}
	}
	else if (pMS->CurFrame)
	{
		TEXT t;
		UNICODE buf[40];
		BYTE spriteIdx = PD8_IsExtendedModule (NewModule)
				? PD8_GetModuleProxySprite (NewModule)
				: NewModule;
		DWORD costRU = PD8_GetModuleBaseCostRU (NewModule);
		const char *bannerDesc = PD8_GetModuleBannerDesc (NewModule);

		// Draw the clean, unobstructed module image (no overlapping badge text!)
		s.frame = SetAbsFrameIndex (pMS->CurFrame, spriteIdx);
		DrawStamp (&s);

		/* Subtle 2px top accent bar distinguishes exotic Pale Drift modules */
		if (PD8_IsExtendedModule (NewModule))
		{
			RECT stripe;
			stripe.corner.x = s.origin.x + RES_SCALE (1);
			stripe.corner.y = s.origin.y + RES_SCALE (1);
			stripe.extent.width = RADAR_WIDTH - RES_SCALE (2);
			stripe.extent.height = RES_SCALE (2);
			SetContextForeGroundColor (PD8_GetModuleAccentColor (NewModule));
			DrawFilledRectangle (&stripe);
		}

		DrawModuleMenuText (&r, NewModule);

		// Print the module cost cleanly in the bottom-right corner.
		t.baseline.x = s.origin.x + RADAR_WIDTH - RES_SCALE (2);
		t.baseline.y = s.origin.y + RADAR_HEIGHT - RES_SCALE (2);
		t.align = ALIGN_RIGHT;
		t.CharCount = (COUNT)~0;
		t.pStr = buf;
		sprintf (buf, "%u", (unsigned)costRU);
		if (isPC (optWhichFonts))
			SetContextFont (TinyFont);
		else
			SetContextFont (TinyFontBold);

		if (GLOBAL_SIS (ResUnits) >= costRU)
			SetContextForeGroundColor (BRIGHT_GREEN_COLOR);
		else
			SetContextForeGroundColor (BRIGHT_RED_COLOR);

		if (!IS_DOS)
			font_DrawText (&t);

		if (bannerDesc && bannerDesc[0] != '\0')
			DrawSISMessage (bannerDesc);
	}
	UnbatchGraphics ();
	SetContext (OldContext);
}

static void
RedistributeFuel (void)
{
	const CONTEXT OldContext = SetContext (SpaceContext);
	
	BatchGraphics ();
	
	DrawFuelInFTanks (TRUE);

	UnbatchGraphics ();
	SetContext (OldContext);
}

static void
DrawEscapePodText (RECT rect )
{
	TEXT text;
	FONT OldFont;
	Color OldColor;
	SIZE leading;
	RECT block;
	UNICODE buf[256];
	COORD og_baseline_x;

	if (!strlen (GAME_STRING (END_STARBASE_STRING_BASE + 1)))
		return;

	OldFont = SetContextFont (SquareFont);
	OldColor = SetContextForeGroundColor (BLACK_COLOR);
	
	block = rect;
	block.corner.x += DOS_BOOL_SCL (171, 9);
	block.corner.y += RES_SCALE (38);
	block.extent.width = RES_SCALE (36);
	block.extent.height = RES_SCALE (6);
	DrawFilledRectangle (&block);

	block.corner.x += RES_SCALE (9);
	block.corner.y += block.extent.height;
	block.extent.width = RES_SCALE (19);
	DrawFilledRectangle (&block);

	GetContextFontLeading (&leading);

	text.baseline = rect.corner;
	text.baseline.x += DOS_BOOL_SCL (189, 27);
	text.baseline.y += RES_SCALE (39);
	text.align = ALIGN_CENTER;

	og_baseline_x = text.baseline.x;

	utf8StringCopy ((char *)buf, sizeof (buf),
			GAME_STRING (END_STARBASE_STRING_BASE + 1));

	text.align = ALIGN_CENTER;
	text.pStr = strtok (buf, " ");
	text.CharCount = (COUNT)~0;

	SetContextForeGroundColor (LANDER_POD_TEXT_COLOR);

	while (text.pStr != NULL)
	{
		text.pStr = AlignText ((const UNICODE *)text.pStr,
				&text.baseline.x);
		text.CharCount = (COUNT)~0;

		font_DrawText (&text);

		text.pStr = strtok (NULL, " ");
		text.CharCount = (COUNT)~0;
		text.baseline.y += leading;
		text.baseline.x = og_baseline_x;
	}

	SetContextFont (OldFont);
	SetContextForeGroundColor (OldColor);
}

static void
DrawNoLandersText (RECT rect)
{
	TEXT text;
	FONT OldFont;
	Color OldColor;
	RECT block;

	if (IS_DOS || !strlen (GAME_STRING (END_STARBASE_STRING_BASE)))
		return;

	OldFont = SetContextFont (SquareFont);
	OldColor = SetContextForeGroundColor (BLACK_COLOR);

	block = rect;
	block.corner.y += RES_SCALE (9);
	block.extent.width = RES_SCALE (162) - IF_HD (3);
	block.extent.height = RES_SCALE (20);
	DrawFilledRectangle (&block);

	text.baseline = rect.corner;
	text.baseline.x += RES_SCALE (81);
	text.baseline.y += RES_SCALE (17);
	text.align = ALIGN_CENTER;
	text.pStr = AlignText (
			(const UNICODE *)GAME_STRING (END_STARBASE_STRING_BASE),
			&text.baseline.x);
	text.CharCount = (COUNT)~0;

	SetContextForeGroundColor (LANDER_POD_TEXT_COLOR);
	font_DrawText (&text);

	SetContextFont (OldFont);
	SetContextForeGroundColor (OldColor);
}

#define LANDER_X (RES_SCALE (24) - SAFE_PAD)
#define LANDER_Y RES_SCALE (67)
#define LANDER_WIDTH RES_SCALE (15)

static void
DisplayLanders (MENU_STATE *pMS)
{
	STAMP s;

	s.frame = pMS->ModuleFrame;
	if (FALSE && GET_GAME_STATE (CHMMR_BOMB_STATE) == 3)
	{
		RECT rect;
		s.origin.x = -SAFE_X;
		s.origin.y = 0;
		s.frame = SetAbsFrameIndex (pMS->ModuleFrame,
				SHIELD_LOCATION_IN_MODULE_ANI + 4);
		DrawStamp (&s);

		GetFrameRect (s.frame, &rect);
		rect.corner.x += s.origin.x;

		DrawNoLandersText (rect);
		DrawEscapePodText (rect);
	}
	else
	{
		COUNT i;

		if (!IS_DOS)
		{
			s.origin.x = LANDER_X;
			s.origin.y = LANDER_Y;
			for (i = 0; i < GLOBAL_SIS (NumLanders); ++i)
			{
				DrawStamp (&s);
				s.origin.x += LANDER_WIDTH;
			}

			SetContextForeGroundColor (BLACK_COLOR);
			for (; i < MAX_LANDERS; ++i)
			{
				DrawFilledStamp (&s);
				s.origin.x += LANDER_WIDTH;
			}
		}
		else
		{
			for (i = 0; i < GLOBAL_SIS (NumLanders); ++i)
			{
				s.origin = lander_pos[i];
				DrawStamp (&s);
			}

			SetContextForeGroundColor (BLACK_COLOR);
			for (; i < MAX_LANDERS; ++i)
			{
				s.origin = lander_pos[i];
				DrawFilledStamp (&s);
			}
		}
	}
}

static void
DrawCrackedPrecursorStrip (COORD x, COORD y, COORD w, COORD h, COUNT slot)
{
	RECT r, sub;
	LINE l;
	int variant = (int)(slot % 3);
	COORD midX = x + (w >> 1);
	COORD midY = y + (h >> 1);

	/* 1. Oxidized Precursor metallic slate casing */
	r.corner.x = x + RES_SCALE (1);
	r.corner.y = y + RES_SCALE (1);
	r.extent.width = w - RES_SCALE (1);
	r.extent.height = h - RES_SCALE (2);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x1B, 0x22, 0x32, 0xFF));
	DrawFilledRectangle (&r);

	/* Left highlight bevel & right shadow bevel */
	sub = r;
	sub.extent.width = RES_SCALE (1);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x4B, 0x5B, 0x74, 0xFF));
	DrawFilledRectangle (&sub);
	sub.corner.x = r.corner.x + r.extent.width - RES_SCALE (1);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x0D, 0x11, 0x1B, 0xFF));
	DrawFilledRectangle (&sub);

	/* Top & bottom Precursor bronze retaining ribs */
	sub.corner.x = r.corner.x;
	sub.corner.y = r.corner.y;
	sub.extent.width = r.extent.width;
	sub.extent.height = RES_SCALE (2);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x85, 0x4D, 0x0E, 0xFF));
	DrawFilledRectangle (&sub);
	sub.corner.y = r.corner.y + r.extent.height - RES_SCALE (2);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x6B, 0x3B, 0x0B, 0xFF));
	DrawFilledRectangle (&sub);

	/* Dim cyan Precursor conduit bars (upper & lower relic halves) */
	sub.corner.x = r.corner.x + RES_SCALE (2);
	sub.extent.width = r.extent.width - RES_SCALE (4);
	sub.extent.height = RES_SCALE (2);
	if (sub.extent.width >= RES_SCALE (2))
	{
		sub.corner.y = r.corner.y + RES_SCALE (4);
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x15, 0x5E, 0x75, 0xFF));
		DrawFilledRectangle (&sub);
		sub.corner.y = r.corner.y + r.extent.height - RES_SCALE (6);
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x16, 0x4E, 0x63, 0xFF));
		DrawFilledRectangle (&sub);
	}

	/* 2. Jagged crimson rift-fracture glow splitting the Precursor plating */
	{
		COORD p0x, p0y, p1x, p1y, p2x, p2y, p3x, p3y;
		if (variant == 0)
		{
			p0x = r.corner.x + RES_SCALE (1);
			p0y = r.corner.y + RES_SCALE (3);
			p1x = midX + RES_SCALE (1);
			p1y = midY - RES_SCALE (3);
			p2x = midX - RES_SCALE (2);
			p2y = midY + RES_SCALE (3);
			p3x = r.corner.x + r.extent.width - RES_SCALE (2);
			p3y = r.corner.y + r.extent.height - RES_SCALE (3);
		}
		else if (variant == 1)
		{
			p0x = r.corner.x + r.extent.width - RES_SCALE (2);
			p0y = r.corner.y + RES_SCALE (3);
			p1x = midX - RES_SCALE (1);
			p1y = midY - RES_SCALE (2);
			p2x = midX + RES_SCALE (2);
			p2y = midY + RES_SCALE (4);
			p3x = r.corner.x + RES_SCALE (1);
			p3y = r.corner.y + r.extent.height - RES_SCALE (3);
		}
		else
		{
			p0x = midX - RES_SCALE (2);
			p0y = r.corner.y + RES_SCALE (2);
			p1x = r.corner.x + r.extent.width - RES_SCALE (2);
			p1y = midY - RES_SCALE (2);
			p2x = r.corner.x + RES_SCALE (2);
			p2y = midY + RES_SCALE (2);
			p3x = midX + RES_SCALE (2);
			p3y = r.corner.y + r.extent.height - RES_SCALE (3);
		}

		/* Outer crimson fracture glow */
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0xBE, 0x12, 0x3C, 0xFF));
		l.first.x = p0x; l.first.y = p0y; l.second.x = p1x; l.second.y = p1y;
		DrawLine (&l, RES_SCALE (2));
		l.first = l.second; l.second.x = p2x; l.second.y = p2y;
		DrawLine (&l, RES_SCALE (2));
		l.first = l.second; l.second.x = p3x; l.second.y = p3y;
		DrawLine (&l, RES_SCALE (2));

		/* Secondary spider crack off center */
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x9F, 0x12, 0x39, 0xFF));
		l.first.x = p1x; l.first.y = p1y;
		l.second.x = (variant == 1) ? (r.corner.x + r.extent.width - RES_SCALE (1)) : r.corner.x;
		l.second.y = midY;
		DrawLine (&l, RES_SCALE (1));

		/* Incandescent amber-gold core crack */
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFB, 0xBF, 0x24, 0xFF));
		l.first.x = p0x; l.first.y = p0y; l.second.x = p1x; l.second.y = p1y;
		DrawLine (&l, RES_SCALE (1));
		l.first = l.second; l.second.x = p2x; l.second.y = p2y;
		DrawLine (&l, RES_SCALE (1));
		l.first = l.second; l.second.x = p3x; l.second.y = p3y;
		DrawLine (&l, RES_SCALE (1));

		/* Dark charred core seam pixel at fracture elbow */
		sub.corner.x = p1x;
		sub.corner.y = p1y;
		sub.extent.width = RES_SCALE (1);
		sub.extent.height = RES_SCALE (2);
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x08, 0x05, 0x0E, 0xFF));
		DrawFilledRectangle (&sub);
	}
}

static void
DrawDamagedBayOverlay (COUNT slot)
{
	CONTEXT OldContext;
	COORD tx, ty, sx, sy, w, th, sh;

	if (slot >= NUM_MODULE_SLOTS)
		return;
	if (!PD16_IS_SLOT_DAMAGED (slot))
		return;
	if (IS_VALID_MODULE (GLOBAL_SIS (ModuleSlots[slot])))
		return;

	OldContext = SetContext (SpaceContext);

	tx = MODULE_TOP_X + slot * SHIP_PIECE_OFFSET;
	ty = MODULE_TOP_Y;
	sx = MODULE_SIDE_X + slot * SHIP_PIECE_OFFSET;
	sy = MODULE_SIDE_Y;
	w = SHIP_PIECE_OFFSET - RES_SCALE (1);
	th = RES_SCALE (32);
	sh = RES_SCALE (23);
	if (w < RES_SCALE (3))
		w = RES_SCALE (3);

	DrawCrackedPrecursorStrip (tx, ty + RES_SCALE (1), w, th - RES_SCALE (2), slot);
	DrawCrackedPrecursorStrip (sx, sy + RES_SCALE (1), w, sh - RES_SCALE (2), slot);

	SetContext (OldContext);
}

static void
RedrawAllDamagedBays (void)
{
	COUNT s;
	for (s = 0; s < NUM_MODULE_SLOTS; ++s)
		DrawDamagedBayOverlay (s);
}

static BOOLEAN
DoInstallModule (MENU_STATE *pMS)
{
	BYTE NewState, new_slot_piece, old_slot_piece;
	SIZE FirstItem, LastItem;
	BOOLEAN select, cancel, motion;

	if (GLOBAL (CurrentActivity) & (CHECK_ABORT | CHECK_LOAD))
	{
		pMS->InputFunc = DoOutfit;
		return (TRUE);
	}

	select = PulsedInputState.menu[KEY_MENU_SELECT];
	cancel = PulsedInputState.menu[KEY_MENU_CANCEL];
	motion = PulsedInputState.menu[KEY_MENU_LEFT] ||
			PulsedInputState.menu[KEY_MENU_RIGHT] ||
			PulsedInputState.menu[KEY_MENU_UP] ||
			PulsedInputState.menu[KEY_MENU_DOWN];

	SetMenuSounds (MENU_SOUND_ARROWS, MENU_SOUND_SELECT);

	FirstItem = 0;
	NewState = pMS->CurState;
	switch (NewState)
	{
		case PLANET_LANDER:
		case EMPTY_SLOT + 3:
			old_slot_piece = pMS->delta_item < GLOBAL_SIS (NumLanders)
					? PLANET_LANDER : (EMPTY_SLOT + 3);
			LastItem = MAX_LANDERS - 1;
			break;
		case FUSION_THRUSTER:
		case EMPTY_SLOT + 0:
			old_slot_piece = GLOBAL_SIS (DriveSlots[pMS->delta_item]);
			LastItem = NUM_DRIVE_SLOTS - 1;
			break;
		case TURNING_JETS:
		case EMPTY_SLOT + 1:
			old_slot_piece = GLOBAL_SIS (JetSlots[pMS->delta_item]);
			LastItem = NUM_JET_SLOTS - 1;
			break;
		default:
			old_slot_piece = GLOBAL_SIS (ModuleSlots[pMS->delta_item]);
			if (GET_GAME_STATE (CHMMR_BOMB_STATE) == 3)
				FirstItem = NUM_BOMB_MODULES;
			LastItem = NUM_MODULE_SLOTS - 1;
			break;
	}
	
	if (NewState < CREW_POD)
		FirstItem = LastItem = NewState;
	else if (IS_VALID_MODULE (NewState))
		FirstItem = CREW_POD, LastItem = NUM_PURCHASE_MODULES - 1;

	if (!pMS->Initialized)
	{
		new_slot_piece = old_slot_piece;
		pMS->Initialized = TRUE;

		pMS->InputFunc = DoInstallModule;


		SetContext (SpaceContext);
		ClearSISRect (CLEAR_SIS_RADAR);
		SetFlashRect (NULL, FALSE);
		goto InitFlash;
	}
	else if (select || cancel)
	{
		new_slot_piece = pMS->CurState;
		if (select)
		{
			if (new_slot_piece == EMPTY_SLOT + 2
					&& IS_EMPTY_SLOT_ID (old_slot_piece)
					&& PD16_IS_SLOT_DAMAGED (pMS->delta_item))
			{
				BOOLEAN usedPatchKit = (PD21_GetCommodity (PD21_COM_HULL_PATCH) > 0) ? TRUE : FALSE;
				if (!usedPatchKit && GLOBAL_SIS (ResUnits) < PD16_BAY_REPAIR_COST_RU)
				{
					PlayMenuSound (MENU_SOUND_FAILURE);
					DrawSISMessage ("NEED 1500 RU OR HULL-PATCH KIT");
					return (TRUE);
				}

				SetContext (SpaceContext);
				SetFlashRect (NULL, FALSE);

				PD16_REPAIR_SLOT (pMS->delta_item);
				if (usedPatchKit)
				{
					PD21_AddCommodity (PD21_COM_HULL_PATCH, -1);
					DeltaSISGauges (UNDEFINED_DELTA, UNDEFINED_DELTA, UNDEFINED_DELTA);
				}
				else
				{
					DeltaSISGauges (UNDEFINED_DELTA, UNDEFINED_DELTA,
							-(int)PD16_BAY_REPAIR_COST_RU);
				}
				PlayMenuSound (MENU_SOUND_SUCCESS);

				BatchGraphics ();
				DrawShipPiece (pMS->ModuleFrame, EMPTY_SLOT + 2,
						pMS->delta_item, FALSE);
				RedrawAllDamagedBays ();
				DrawFlagshipStats ();
				UnbatchGraphics ();

				new_slot_piece = EMPTY_SLOT + 2;
				pMS->CurState = EMPTY_SLOT + 2;
				DrawModuleStrings (pMS, new_slot_piece);
				ManipulateModules (new_slot_piece);
				DrawSISMessage (usedPatchKit
						? "PATCH KIT USED! BAY REPAIRED (0 RU)"
						: "BAY REPAIRED! SELECT TO INSTALL");
				if (optWhichMenu == OPT_PC)
				{
					DumpAdditionalRect ();
					SetAdditionalRect (&pMS->flash_rect1, TRUE);
				}
				SetFlashRect (&pMS->flash_rect0, optWhichMenu == OPT_PC);
				return (TRUE);
			}
			else if (IS_VALID_MODULE (new_slot_piece))
			{
				if (new_slot_piece >= CREW_POD
						&& PD16_IS_SLOT_DAMAGED (pMS->delta_item))
				{
					PlayMenuSound (MENU_SOUND_FAILURE);
					return (TRUE);
				}
				if (GLOBAL_SIS (ResUnits) < PD8_GetModuleCostRU (new_slot_piece))
				{	// not enough RUs to build
					PlayMenuSound (MENU_SOUND_FAILURE);
					return (TRUE);
				}
			}
			else if (new_slot_piece == EMPTY_SLOT + 2)
			{
				COUNT oldCrewCap = GetModuleCrewCapacity (old_slot_piece);
				DWORD oldFuelCap = GetModuleFuelCapacity (old_slot_piece);
				COUNT oldStoreCap = GetModuleStorageCapacity (old_slot_piece);

				if (oldCrewCap > 0)
				{
					if (GLOBAL_SIS (CrewEnlisted)
							> GetCrewPodCapacity () - oldCrewCap)
					{	// crew pod still needed for crew recruited
						PlayMenuSound (MENU_SOUND_FAILURE);
						return (TRUE);
					}
				}
				else if (oldFuelCap > 0)
				{
					DWORD volume = GetFuelTankCapacity () - oldFuelCap;
					if (GLOBAL_SIS (FuelOnBoard) > volume)
					{	// fuel tank still needed for the fuel on board
						if (!optInfiniteFuel)
						{
							PlayMenuSound (MENU_SOUND_FAILURE);
							return (TRUE);
						}
						else
						{
							DeltaSISGauges (0, -(SDWORD)oldFuelCap, 0);
						}
					}
				}
				else if (oldStoreCap > 0)
				{
					if (GLOBAL_SIS (TotalElementMass)
							> GetStorageBayCapacity () - oldStoreCap)
					{	// storage bay still needed for the cargo
						PlayMenuSound (MENU_SOUND_FAILURE);
						return (TRUE);
					}
				}
			}
		}

		SetContext (SpaceContext);

		SetFlashRect (NULL, FALSE);

		if (select)
		{
			if (IS_EMPTY_SLOT_ID (new_slot_piece)
					&& IS_EMPTY_SLOT_ID (old_slot_piece))
			{
				new_slot_piece -= EMPTY_SLOT - 1;
				if (new_slot_piece > CREW_POD)
					new_slot_piece = PLANET_LANDER;
			}
			else
			{
				switch (pMS->CurState)
				{
					case PLANET_LANDER:
						++GLOBAL_SIS (NumLanders);
						break;
					case EMPTY_SLOT + 3:
						--GLOBAL_SIS (NumLanders);
						break;
					case FUSION_THRUSTER:
					case EMPTY_SLOT + 0:
						GLOBAL_SIS (DriveSlots[pMS->delta_item]) =
								new_slot_piece;
						break;
					case TURNING_JETS:
					case EMPTY_SLOT + 1:
						GLOBAL_SIS (JetSlots[pMS->delta_item]) =
								new_slot_piece;
						break;
					default:
						GLOBAL_SIS (ModuleSlots[pMS->delta_item]) =
								new_slot_piece;
						break;
				}

				if (IS_VALID_MODULE (new_slot_piece))
					DeltaSISGauges (UNDEFINED_DELTA, UNDEFINED_DELTA,
							-(int)PD8_GetModuleCostRU (new_slot_piece));
				else if (IS_VALID_MODULE (old_slot_piece))
					DeltaSISGauges (UNDEFINED_DELTA, UNDEFINED_DELTA,
							(int)PD8_GetModuleBaseCostRU (old_slot_piece));

				if (pMS->CurState == PLANET_LANDER ||
						pMS->CurState == EMPTY_SLOT + 3)
					DisplayLanders (pMS);
				else
				{
					DrawShipPiece (pMS->ModuleFrame, new_slot_piece,
							pMS->delta_item, FALSE);
					RedrawAllDamagedBays ();

					if (new_slot_piece > TURNING_JETS
							&& old_slot_piece > TURNING_JETS)
						RedistributeFuel ();

					DrawFlagshipStats ();

					if (IS_VALID_MODULE (new_slot_piece))
					{
						const char *echoMsg = PD5_OnModuleInstalled (new_slot_piece);
						if (echoMsg)
							DrawSISMessage (echoMsg);
					}
					else if (IS_VALID_MODULE (old_slot_piece))
					{
						const char *stripMsg = PD5_OnModuleStripped (old_slot_piece);
						if (stripMsg)
							DrawSISMessage (stripMsg);
					}
				}
			}

			cancel = FALSE;
		}

		if (IS_VALID_MODULE (pMS->CurState))
		{
			if (pMS->CurState == PLANET_LANDER)
			{
				if (pMS->delta_item + 1 > GLOBAL_SIS (NumLanders))
					new_slot_piece = old_slot_piece;
				pMS->CurState = EMPTY_SLOT + 3;
			}
			else if (pMS->CurState == FUSION_THRUSTER)
				pMS->CurState = EMPTY_SLOT + 0;
			else if (pMS->CurState == TURNING_JETS)
				pMS->CurState = EMPTY_SLOT + 1;
			else
				pMS->CurState = EMPTY_SLOT + 2;

			if (cancel)
				new_slot_piece = pMS->CurState;
			goto InitFlash;
		}
		else if (!cancel)
		{
			if ((new_slot_piece == EMPTY_SLOT + 3) &&
					(old_slot_piece == PLANET_LANDER) &&
					(pMS->delta_item < GLOBAL_SIS (NumLanders)))
				new_slot_piece = old_slot_piece;
			else
				pMS->CurState = new_slot_piece;
			goto InitFlash;
		}
		else
		{
			SetContext (StatusContext);
			DrawMenuStateStrings (PM_FUEL, pMS->CurState = OUTFIT_MODULES);
			SetFlashRect (SFR_MENU_3DO, FALSE);

			pMS->InputFunc = DoOutfit;
			ClearSISRect (DRAW_SIS_DISPLAY);
			DrawSISMessage (GAME_STRING (STARBASE_STRING_BASE + 2));
		}
	}
	else if (motion)
	{
		SIZE NewItem;

		NewItem = IS_VALID_MODULE (NewState) ? pMS->CurState : pMS->delta_item;
		if (IS_VALID_MODULE (NewState) && NewState >= CREW_POD)
		{
			int dir = (PulsedInputState.menu[KEY_MENU_RIGHT]
					|| PulsedInputState.menu[KEY_MENU_DOWN]) ? +1 : -1;
			NewItem = PD8_NextOutfitModule ((BYTE)pMS->CurState, dir, pMS->delta_item);
		}
		else do
		{
			if (IS_EMPTY_SLOT_ID (NewState)
					&& (PulsedInputState.menu[KEY_MENU_UP]
					|| PulsedInputState.menu[KEY_MENU_DOWN]))
			{
				if (PulsedInputState.menu[KEY_MENU_UP])
				{
					if (NewState-- == EMPTY_SLOT)
						NewState = EMPTY_SLOT + 3;
				}
				else
				{
					if (NewState++ == EMPTY_SLOT + 3)
						NewState = EMPTY_SLOT;
				}
				NewItem = 0;
				if (GET_GAME_STATE (CHMMR_BOMB_STATE) == 3)
				{
					if (NewState == EMPTY_SLOT + 2)
						NewItem = NUM_BOMB_MODULES;
				}
				pMS->delta_item = NewItem;
			}
			else if (PulsedInputState.menu[KEY_MENU_LEFT] ||
					PulsedInputState.menu[KEY_MENU_UP])
			{
				if (NewItem-- == FirstItem)
					NewItem = LastItem;
			}
			else if (PulsedInputState.menu[KEY_MENU_RIGHT] ||
					PulsedInputState.menu[KEY_MENU_DOWN])
			{
				if (NewItem++ == LastItem)
					NewItem = FirstItem;
			}
		} while (IS_VALID_MODULE (NewState)
				&& (PD8_GetModuleCostRU ((BYTE)NewItem) == 0
				|| (PD8_IsAnyWeapon ((BYTE)NewItem)
				&& pMS->delta_item > 0 && pMS->delta_item < 13)));

		if (IS_VALID_MODULE (NewState))
		{
			if (NewItem != pMS->CurState)
			{
				pMS->CurState = NewItem;
				PreUpdateFlashRect ();
				DrawModuleStrings (pMS, NewItem);
				ManipulateModules (NewItem);
				PostUpdateFlashRect ();
			}
		}
		else if (NewItem != pMS->delta_item || NewState != pMS->CurState)
		{
			SIZE w;

			switch (NewState)
			{
				case PLANET_LANDER:
				case EMPTY_SLOT + 3:
					new_slot_piece = NewItem < GLOBAL_SIS (NumLanders)
							? PLANET_LANDER : (EMPTY_SLOT + 3);
					break;
				case FUSION_THRUSTER:
				case EMPTY_SLOT + 0:
					new_slot_piece = GLOBAL_SIS (DriveSlots[NewItem]);
					break;
				case TURNING_JETS:
				case EMPTY_SLOT + 1:
					new_slot_piece = GLOBAL_SIS (JetSlots[NewItem]);
					break;
				default:
					new_slot_piece = GLOBAL_SIS (ModuleSlots[NewItem]);
					break;
			}

			SetContext (SpaceContext);

			if (NewState == pMS->CurState)
			{
				if (NewState == PLANET_LANDER
						|| NewState == EMPTY_SLOT + 3)
				{
					w = LANDER_WIDTH;
				}
				else
					w = SHIP_PIECE_OFFSET;

				w *= (NewItem - pMS->delta_item);
				if (IS_DOS && (NewState == PLANET_LANDER
					|| NewState == EMPTY_SLOT + 3))
				{
					pMS->flash_rect0.corner.x = lander_pos[NewItem].x
							- RES_SCALE (1);
					pMS->flash_rect0.corner.y = lander_pos[NewItem].y
							- RES_SCALE (1);
				}
				else
					pMS->flash_rect0.corner.x += w;
				pMS->flash_rect1.corner.x += w;
				//pMS->flash_rect2.corner.x += w;
				pMS->delta_item = NewItem;
			}
			else
			{
				pMS->CurState = NewState;
InitFlash:
				w = SHIP_PIECE_OFFSET;
				switch (pMS->CurState)
				{
					case PLANET_LANDER:
					case EMPTY_SLOT + 3:
						pMS->flash_rect0.corner.x =
								DOS_BOOL (LANDER_X, RES_SCALE (LANDER_DOS_X))
								- RES_SCALE (1);
						pMS->flash_rect0.corner.y =
								DOS_BOOL (LANDER_Y, RES_SCALE (LANDER_DOS_Y))
								- RES_SCALE (1);
						pMS->flash_rect0.extent.width =
								RES_SCALE (11 + 2);
						pMS->flash_rect0.extent.height =
								RES_SCALE (13 + 2);

						w = LANDER_WIDTH;
						break;
					case FUSION_THRUSTER:
					case EMPTY_SLOT + 0:
						pMS->flash_rect0.corner.x =
								DRIVE_TOP_X - RES_SCALE (1);
						pMS->flash_rect0.corner.y =
								DRIVE_TOP_Y - RES_SCALE (1);
						pMS->flash_rect0.extent.width = RES_SCALE (8);
						pMS->flash_rect0.extent.height = RES_SCALE (6);

						pMS->flash_rect1.corner.x =
								DRIVE_SIDE_X - RES_SCALE (1) + IF_HD (5);
						pMS->flash_rect1.corner.y =
								DRIVE_SIDE_Y - RES_SCALE (1) - IF_HD (10);
						pMS->flash_rect1.extent.width =
								RES_SCALE (12) - IF_HD (10);
						pMS->flash_rect1.extent.height =
								RES_SCALE (7) + IF_HD (4);

						//pMS->flash_rect2 = pMS->flash_rect0;
						//pMS->flash_rect2.corner.y += RES_SCALE (90);
						break;
					case TURNING_JETS:
					case EMPTY_SLOT + 1:
						pMS->flash_rect0.corner.x =
								JET_TOP_X - RES_SCALE (1) - IF_HD (6);
						pMS->flash_rect0.corner.y =
								JET_TOP_Y - RES_SCALE (1);
						pMS->flash_rect0.extent.width = RES_SCALE (9);
						pMS->flash_rect0.extent.height = RES_SCALE (10);

						pMS->flash_rect1.corner.x =
								JET_SIDE_X - RES_SCALE (1) - IF_HD (6);
						pMS->flash_rect1.corner.y =
								JET_SIDE_Y - RES_SCALE (1) + IF_HD (4);
						pMS->flash_rect1.extent.width = RES_SCALE (7);
						pMS->flash_rect1.extent.height = RES_SCALE (4);

						//pMS->flash_rect2 = pMS->flash_rect0;
						//pMS->flash_rect2.corner.y += RES_SCALE (70);
						break;
					default:
						pMS->flash_rect0.corner.x =
								MODULE_TOP_X - RES_SCALE (1);
						pMS->flash_rect0.corner.y =
								MODULE_TOP_Y - RES_SCALE (1);
						pMS->flash_rect0.extent.width =
								SHIP_PIECE_OFFSET + RES_SCALE (2)
								+ RES_SCALE (optWhichMenu == OPT_PC);
						pMS->flash_rect0.extent.height = RES_SCALE (34);

						pMS->flash_rect1.corner.x =
								MODULE_SIDE_X - RES_SCALE (1);
						pMS->flash_rect1.corner.y =
								MODULE_SIDE_Y - RES_SCALE (1);
						pMS->flash_rect1.extent.width =
								SHIP_PIECE_OFFSET + RES_SCALE (2)
								+ RES_SCALE (optWhichMenu == OPT_PC);
						pMS->flash_rect1.extent.height = RES_SCALE (25);
						break;
				}

				w *= pMS->delta_item;
				if (IS_DOS && (NewState == PLANET_LANDER
					|| NewState == EMPTY_SLOT + 3))
				{
					pMS->flash_rect0.corner.x =
							lander_pos[pMS->delta_item].x - RES_SCALE (1);
					pMS->flash_rect0.corner.y =
							lander_pos[pMS->delta_item].y - RES_SCALE (1);
				}
				else
					pMS->flash_rect0.corner.x += w;
				pMS->flash_rect1.corner.x += w;
				//pMS->flash_rect2.corner.x += w;
			}

			DrawModuleStrings (pMS, new_slot_piece);
			ManipulateModules (new_slot_piece);
			if (IS_VALID_MODULE (pMS->CurState))
			{	// flash with PC menus too
				SetFlashRect (DOS_BOOL (SFR_MENU_ANY, SFR_MENU_NON), FALSE);
			}
			else
			{
				if (optWhichMenu == OPT_PC)
				{
					switch (pMS->CurState)
					{
						case EMPTY_SLOT + 3:
						{	// lander
							DumpAdditionalRect ();
							break;
						}
						case EMPTY_SLOT + 0:
						case EMPTY_SLOT + 1:
						{	// thruster and jets
							SetAdditionalRect (&pMS->flash_rect1, TRUE);
							// SetAdditionalRect (&pMS->flash_rect2, 2);
							break;
						}
						default:
						{	// everything else
							DumpAdditionalRect ();
							SetAdditionalRect (&pMS->flash_rect1, TRUE);
							break;
						}
					}
				}

				if (IS_DOS && (pMS->CurState == EMPTY_SLOT + 3
						|| pMS->CurState == PLANET_LANDER)
						&& is3DO (optWhichMenu))
				{
					SetFlashRect (&pMS->flash_rect0, TRUE);
				}
				else
					SetFlashRect (&pMS->flash_rect0, optWhichMenu == OPT_PC);
			}
		}
	}

	return (TRUE);
}

static void
ChangeFuelQuantity (void)
{
	SDWORD incr = 0; // Fuel increment in fuel points (not units).
	const SDWORD maxFit =
			GetFuelTankCapacity() - (SDWORD)GLOBAL_SIS (FuelOnBoard);
	const SDWORD minFit = -(SDWORD)GLOBAL_SIS (FuelOnBoard);
	
	if (PulsedInputState.menu[KEY_MENU_UP])
		incr = FUEL_TANK_SCALE;  // +1 Unit
	else if (PulsedInputState.menu[KEY_MENU_DOWN])
		incr = -FUEL_TANK_SCALE; // -1 Unit
	else if (PulsedInputState.menu[KEY_MENU_RIGHT])
		incr = (FUEL_TANK_SCALE * 10); // +1 Bar
	else if (PulsedInputState.menu[KEY_MENU_LEFT])
		incr = -(FUEL_TANK_SCALE * 10); // -1 Bar
	else if (PulsedInputState.menu[KEY_MENU_ZOOM_IN])
		incr = maxFit; // Fill to max
	else if (PulsedInputState.menu[KEY_MENU_ZOOM_OUT])
		incr = minFit; // Empty the tanks
	else
		return;

	if (PulsedInputState.menu[KEY_MENU_ZOOM_IN]
			|| PulsedInputState.menu[KEY_MENU_ZOOM_OUT])
		PlayMenuSound (MENU_SOUND_INVOKED);

	// Clamp incr to what we can afford/hold/have.
	{
		const SDWORD maxAfford = GLOBAL_SIS (ResUnits) / GLOBAL (FuelCost);

		if (incr > maxFit)
			incr = maxFit; // All we can hold.

		if (incr > maxAfford * FUEL_TANK_SCALE)
			incr = maxAfford * FUEL_TANK_SCALE; // All we can afford.

		if (incr < minFit)
			incr = minFit; // All we have.
	}

	if (!incr)
	{
		// No more room, not enough RUs, or no fuel left to drain.
		PlayMenuSound (MENU_SOUND_FAILURE);
	}
	else
	{
		const int cost = (incr / FUEL_TANK_SCALE) * GLOBAL (FuelCost);
		PreUpdateFlashRect ();
		DeltaSISGauges (0, incr, -cost);
		PostUpdateFlashRect ();
		RedistributeFuel ();
	}

	{   // Make fuel gauge flash.
		RECT r;
		CONTEXT oldContext = SetContext (StatusContext);
		GetGaugeRect (&r, FALSE);
		SetFlashRect (&r, FALSE);
		SetContext (oldContext);
	}
}

static void
onNamingDone (void)
{
	// In case player just named a ship, redraw it
	DrawFlagshipName (FALSE, FALSE);
}

BOOLEAN
DoOutfit (MENU_STATE *pMS)
{
	if (GLOBAL (CurrentActivity) & CHECK_ABORT)
		goto ExitOutfit;

	OutfitOrShipyard = 2;

	if (!pMS->Initialized)
	{
		pMS->InputFunc = DoOutfit;
		pMS->Initialized = TRUE;
		InitializeDOSLanderPos ();

		SetNamingCallback (onNamingDone);

		{
			COUNT num_frames;
			STAMP s;

			if (!IS_DOS)
				ModuleFont = LoadFont (MODULE_FONT);

			pMS->CurFrame = CaptureDrawable (
					LoadGraphic (MODULES_PMAP_ANIM));
			pMS->hMusic = LoadMusic (OUTFIT_MUSIC);
			pMS->CurState = OUTFIT_FUEL;
			pMS->ModuleFrame = CaptureDrawable (
					LoadGraphic (SISMODS_MASK_PMAP_ANIM));
			s.origin.x = IS_PAD ? (-SAFE_X + RES_SCALE (3)) : 0;
			s.origin.y = 0;
			s.frame = CaptureDrawable (
					LoadGraphic (OUTFIT_PMAP_ANIM));

			{
				int chId = PD9_GetActiveChassis ();
				if (chId != PD9_CHASSIS_VANGUARD)
					s.frame = SetAbsFrameIndex (s.frame,
							PD9_GetChassisInfo (chId)->outfitFrameIdx);
				else if (optFlagshipColor == OPT_3DO)
					s.frame = SetAbsFrameIndex (s.frame, 1);
				else
					s.frame = SetAbsFrameIndex (s.frame, 0);
			}

			SetTransitionSource (NULL);
			BatchGraphics ();
			DrawSISFrame ();
			DrawSISMessage (GAME_STRING (STARBASE_STRING_BASE + 2));
			DrawSISTitle (GAME_STRING (STARBASE_STRING_BASE));

			SetContext (SpaceContext);

			DrawStamp (&s);
			DestroyDrawable (ReleaseDrawable (s.frame));

			for (num_frames = 0; num_frames < NUM_DRIVE_SLOTS;
					++num_frames)
			{
				BYTE which_piece;

				which_piece = GLOBAL_SIS (DriveSlots[num_frames]);
				if (which_piece < EMPTY_SLOT)
					DrawShipPiece (pMS->ModuleFrame, which_piece,
							num_frames, FALSE);
			}
			for (num_frames = 0; num_frames < NUM_JET_SLOTS;
					++num_frames)
			{
				BYTE which_piece;

				which_piece = GLOBAL_SIS (JetSlots[num_frames]);
				if (which_piece < EMPTY_SLOT)
					DrawShipPiece (pMS->ModuleFrame, which_piece,
						num_frames, FALSE);
			}
			for (num_frames = 0; num_frames < NUM_MODULE_SLOTS;
					++num_frames)
			{
				BYTE which_piece;

				which_piece = GLOBAL_SIS (ModuleSlots[num_frames]);
				if (IS_VALID_MODULE (which_piece))
					DrawShipPiece (pMS->ModuleFrame, which_piece,
							num_frames, FALSE);
			}
			RedrawAllDamagedBays ();
			RedistributeFuel ();
			DisplayLanders (pMS);
			if (TRUE)
			{
				BYTE ShieldFlags;
				
				ShieldFlags = GET_GAME_STATE (LANDER_SHIELDS);

				s.frame = SetAbsFrameIndex (pMS->ModuleFrame,
						SHIELD_LOCATION_IN_MODULE_ANI);
				if (ShieldFlags & (1 << EARTHQUAKE_DISASTER))
					DrawStamp (&s);
				s.frame = IncFrameIndex (s.frame);
				if (ShieldFlags & (1 << BIOLOGICAL_DISASTER))
					DrawStamp (&s);
				s.frame = IncFrameIndex (s.frame);
				if (ShieldFlags & (1 << LIGHTNING_DISASTER))
					DrawStamp (&s);
				s.frame = IncFrameIndex (s.frame);
				if (ShieldFlags & (1 << LAVASPOT_DISASTER))
					DrawStamp (&s);
			}

			DrawMenuStateStrings (PM_FUEL, pMS->CurState);
			DrawFlagshipName (FALSE, FALSE);

			DrawFlagshipStats ();

			ScreenTransition (optScrTrans, NULL);

			PlayMusicResume (pMS->hMusic, NORMAL_VOLUME);

			UnbatchGraphics ();
			
			SetFlashRect (SFR_MENU_3DO, FALSE);

			GLOBAL_SIS (FuelOnBoard) =
					(GLOBAL_SIS (FuelOnBoard)
					+ (FUEL_TANK_SCALE >> 1)) / FUEL_TANK_SCALE;
			GLOBAL_SIS (FuelOnBoard) *= FUEL_TANK_SCALE;
		}

		SetContext (StatusContext);
	}
	else if (PulsedInputState.menu[KEY_MENU_CANCEL]
			|| (PulsedInputState.menu[KEY_MENU_SELECT]
			&& pMS->CurState == OUTFIT_EXIT))
	{
		if (pMS->CurState == OUTFIT_DOFUEL)
		{
			pMS->CurState = OUTFIT_FUEL;
			DrawMenuStateStrings (PM_FUEL, pMS->CurState);
			SetFlashRect (SFR_MENU_3DO, FALSE);
		}
		else
		{
ExitOutfit:
			if (pMS->CurState < OUTFIT_EXIT)
				DrawMenuStateStrings (PM_FUEL, OUTFIT_EXIT);
			DestroyDrawable (ReleaseDrawable (pMS->CurFrame));
			pMS->CurFrame = 0;
			DestroyDrawable (ReleaseDrawable (pMS->ModuleFrame));
			pMS->ModuleFrame = 0;

			// Release Fonts
			if (!IS_DOS)
				DestroyFont (ModuleFont);

			SetMusicPosition ();

			SetNamingCallback (NULL);

			return (FALSE);
		}
	}
	else if (PulsedInputState.menu[KEY_MENU_SELECT])
	{
		switch (pMS->CurState)
		{
			case OUTFIT_FUEL:
			{
				RECT r;
				DrawMenuStateStrings (PM_FUEL, pMS->CurState);
				pMS->CurState = OUTFIT_DOFUEL;
				SetContext (StatusContext);
				GetGaugeRect (&r, FALSE);
				SetFlashRect (&r, FALSE);
				break;
			}
			case OUTFIT_DOFUEL:
				pMS->CurState = OUTFIT_FUEL;
				DrawMenuStateStrings(PM_FUEL, pMS->CurState);
				SetFlashRect (SFR_MENU_3DO, FALSE);
				break;
			case OUTFIT_MODULES:

				if (DOS_MENU)
				{
					memset (&ModuleState, 0, sizeof ModuleState);
					ModuleState.count = InventoryModules (ModuleState.list,
							NUM_PURCHASE_MODULES + PD8_MOD_COUNT);
				}

				DrawMenuStateStrings (PM_FUEL, pMS->CurState);
				pMS->CurState = EMPTY_SLOT + 2;
				if (GET_GAME_STATE (CHMMR_BOMB_STATE) != 3)
					pMS->delta_item = 0;
				else
					pMS->delta_item = NUM_BOMB_MODULES;
				pMS->first_item.y = 0;
				pMS->Initialized = 0;
				DoInstallModule (pMS);
				break;
			case OUTFIT_SAVELOAD:
				// Clearing FlashRect is not necessary
				if (!GameOptions ())
					goto ExitOutfit;
				DrawMenuStateStrings (PM_FUEL, pMS->CurState);
				SetFlashRect (SFR_MENU_3DO, FALSE);
				break;
		}
	}
	else if (GLOBAL (CurrentActivity) & CHECK_LOAD)
	{	// Don't judge me, ExitOutFit already existed
		goto ExitOutfit;
	}
	else
	{
		switch (pMS->CurState)
		{
			case OUTFIT_DOFUEL:
				SetMenuSounds (MENU_SOUND_ARROWS,
						MENU_SOUND_PAGE | MENU_SOUND_ACTION);
				break;
			default:
				SetMenuSounds (MENU_SOUND_ARROWS, MENU_SOUND_SELECT);
				break;
		}

		if (pMS->CurState == OUTFIT_DOFUEL)
		{
			if(!optInfiniteFuel)
				ChangeFuelQuantity ();

			SleepThread (ONE_SECOND / 30);
		}
		else
			DoMenuChooser (pMS, PM_FUEL);
	}

	if (optInfiniteFuel)
	{		
		DeltaSISGauges (0, GetFuelTankCapacity (), 0);
		RedistributeFuel ();
	}
	if (optInfiniteRU)
		GLOBAL_SIS (ResUnits) = 1000000L;

	return (TRUE);
}