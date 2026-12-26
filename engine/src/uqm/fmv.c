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

#include "fmv.h"
#include "colors.h"
#include "controls.h"
#include "globdata.h"
#include "hyper.h"
#include "options.h"
#include "master.h"
#include "resinst.h"
#include "nameref.h"
#include "settings.h"
#include "setup.h"
#include "sis.h"
#include "pd5_testbridge.h"
#include "libs/vidlib.h"
#include "libs/graphics/gfx_common.h"
#include "libs/inplib.h"
#include "libs/log.h"
#include "libs/sound/sound.h"
#include "init.h"
#include "gameopt.h"
#include "build.h"
#include "pd8_modules.h"
#include "pd9_wonders.h"
#include "sounds.h"

#define MAX_LOAD_ENTRIES 40

typedef struct
{
	BOOLEAN (*InputFunc) (void *pInputState);
	int ending;
	int page;
} PD12EpilogueState;

static void
ep_draw_outline (COORD x, COORD y, SIZE w, SIZE h, Color col)
{
	RECT r;
	SetContextForeGroundColor (col);
	r.corner.x = x; r.corner.y = y; r.extent.width = w; r.extent.height = RES_SCALE (1);
	DrawFilledRectangle (&r);
	r.corner.y = y + h - RES_SCALE (1);
	DrawFilledRectangle (&r);
	r.corner.x = x; r.corner.y = y; r.extent.width = RES_SCALE (1); r.extent.height = h;
	DrawFilledRectangle (&r);
	r.corner.x = x + w - RES_SCALE (1);
	DrawFilledRectangle (&r);
}

static void
ep_draw_row (COORD y, const char *label, const char *val, Color labelCol, Color valCol)
{
	TEXT t;
	t.CharCount = (COUNT)~0;
	SetContextFont (TinyFont);
	SetContextForeGroundColor (labelCol);
	t.baseline.x = RES_SCALE (18);
	t.baseline.y = RES_SCALE (y);
	t.align = ALIGN_LEFT;
	t.pStr = label;
	font_DrawText (&t);

	SetContextForeGroundColor (valCol);
	t.baseline.x = RES_SCALE (18);
	t.baseline.y = RES_SCALE (y + 10);
	t.pStr = val;
	font_DrawText (&t);
}

static void
ep_render_frame (const PD12EpilogueState *pES)
{
	RECT r;
	TEXT t;
	UNICODE lineBuf[128];
	UNICODE dateBuf[32];
	const char *shipName = GLOBAL_SIS (ShipName)[0] ? GLOBAL_SIS (ShipName) : "Vindicator";
	const char *endTitle;
	const char *chassisName = PD9_GetChassisInfo (PD9_GetActiveChassis ())->name;
	int silence = PD5_GetSilenceCount ();
	Color colBg = BUILD_COLOR_RGBA (5, 10, 24, 255);
	Color colPanel = BUILD_COLOR_RGBA (10, 20, 44, 255);
	Color colBorder = BUILD_COLOR_RGBA (92, 184, 232, 255);
	Color colGold = BUILD_COLOR_RGBA (255, 214, 102, 255);
	Color colCyan = BUILD_COLOR_RGBA (120, 224, 255, 255);
	Color colWhite = BUILD_COLOR_RGBA (232, 240, 250, 255);
	Color colGreen = BUILD_COLOR_RGBA (112, 242, 168, 255);
	Color colAmber = BUILD_COLOR_RGBA (250, 178, 92, 255);
	Color colMuted = BUILD_COLOR_RGBA (156, 176, 204, 255);

	switch (pES->ending)
	{
		case PD11_ENDING_PRECURSOR_CHOICE:
			endTitle = "THE PRECURSOR ACCORD";
			colBorder = colGold;
			break;
		case PD8_ENDING_LALEEL:
			endTitle = "LALEEL'S SEAL";
			colBorder = colAmber;
			break;
		case PD8_ENDING_KRAG:
			endTitle = "KRAG'S BLEED-OFF";
			colBorder = BUILD_COLOR_RGBA (242, 134, 68, 255);
			break;
		case PD8_ENDING_STATIC:
			endTitle = "STATIC CULT'S LULLABY";
			colBorder = BUILD_COLOR_RGBA (168, 138, 248, 255);
			break;
		default:
			endTitle = "THE LONG DOOR HOME";
			break;
	}

	DateToString (dateBuf, sizeof dateBuf,
			GLOBAL (GameClock.month_index),
			GLOBAL (GameClock.day_index),
			GLOBAL (GameClock.year_index));

	BatchGraphics ();

	r.corner.x = 0; r.corner.y = 0;
	r.extent.width = SCREEN_WIDTH; r.extent.height = SCREEN_HEIGHT;
	SetContextForeGroundColor (colBg);
	DrawFilledRectangle (&r);
	ep_draw_outline (RES_SCALE (6), RES_SCALE (6),
			SCREEN_WIDTH - RES_SCALE (12), SCREEN_HEIGHT - RES_SCALE (12), colBorder);

	/* Header Banner */
	r.corner.x = RES_SCALE (12); r.corner.y = RES_SCALE (12);
	r.extent.width = SCREEN_WIDTH - RES_SCALE (24); r.extent.height = RES_SCALE (34);
	SetContextForeGroundColor (colPanel);
	DrawFilledRectangle (&r);
	ep_draw_outline (r.corner.x, r.corner.y, r.extent.width, r.extent.height, colBorder);

	t.CharCount = (COUNT)~0;
	SetContextFont (TinyFont);
	SetContextForeGroundColor (colGold);
	t.baseline.x = SCREEN_WIDTH / 2;
	t.baseline.y = RES_SCALE (24);
	t.align = ALIGN_CENTER;
	snprintf (lineBuf, sizeof lineBuf, "EPILOGUE (%d/2) -- %s",
			pES->page + 1, endTitle);
	t.pStr = lineBuf;
	font_DrawText (&t);

	SetContextForeGroundColor (colCyan);
	t.baseline.y = RES_SCALE (38);
	snprintf (lineBuf, sizeof lineBuf, "%s (%s)  |  %s",
			shipName, chassisName, dateBuf);
	t.pStr = lineBuf;
	font_DrawText (&t);

	/* Main Content Card */
	r.corner.x = RES_SCALE (12); r.corner.y = RES_SCALE (52);
	r.extent.width = SCREEN_WIDTH - RES_SCALE (24); r.extent.height = RES_SCALE (154);
	SetContextForeGroundColor (colPanel);
	DrawFilledRectangle (&r);
	ep_draw_outline (r.corner.x, r.corner.y, r.extent.width, r.extent.height,
			BUILD_COLOR_RGBA (52, 96, 148, 255));

	if (pES->page == 0)
	{
		/* Page 1: Moral Clock, Mirror Fate, Taalo-Ur-Quan, Archon Vael-Orr, Return Status */
		if (silence == 0)
		{
			ep_draw_row (66, "MORAL CLOCK (DRIFTING SILENCE):",
					"0/12 dimmed -- an unscarred frontier shines whole.", colGold, colGreen);
		}
		else if (silence <= 5)
		{
			snprintf (lineBuf, sizeof lineBuf,
					"%d/12 stars permanently dimmed; spread halted.", silence);
			ep_draw_row (66, "MORAL CLOCK (DRIFTING SILENCE):", lineBuf, colGold, colAmber);
		}
		else
		{
			snprintf (lineBuf, sizeof lineBuf,
					"%d/12 stars lost forever to quiet static.", silence);
			ep_draw_row (66, "MORAL CLOCK (DRIFTING SILENCE):", lineBuf, colGold,
					BUILD_COLOR_RGBA (245, 118, 108, 255));
		}

		if (pES->ending == PD11_ENDING_PRECURSOR_CHOICE)
		{
			snprintf (lineBuf, sizeof lineBuf,
					"Took Vael-Orr's watch so %s flies home.", shipName);
			ep_draw_row (94, "MIRROR SELF (ALPHA PLUMBLINE):", lineBuf, colCyan, colGold);
		}
		else if (PD8_HAS (PD11_MIRROR_ALLIED))
		{
			ep_draw_row (94, "MIRROR SELF (ALPHA PLUMBLINE):",
					"Flew beside you Below and dissolved in peace.", colCyan, colGreen);
		}
		else if (PD8_HAS (PD8_MIRROR_CALM_TALK))
		{
			ep_draw_row (94, "MIRROR SELF (ALPHA PLUMBLINE):",
					"Held fire on low Echo and faded to starlight.", colCyan, colWhite);
		}
		else
		{
			ep_draw_row (94, "MIRROR SELF (ALPHA PLUMBLINE):",
					"Shattered in fire above Plumbline without talk.", colCyan, colMuted);
		}

		if (PD8_HAS (PD11_TAALO_URQUAN_HEALED))
		{
			ep_draw_row (122, "LIVING TAALO & IRON PENITENTS:",
					"20,000-yr grief healed! Ark sails with Ur-Quan.", colCyan, colGreen);
		}
		else if (PD8_HAS (PD11_TAALO_MET))
		{
			ep_draw_row (122, "LIVING TAALO & IRON PENITENTS:",
					"Enclave found; Penitents still keep silent watch.", colCyan, colAmber);
		}
		else
		{
			ep_draw_row (122, "LIVING TAALO & IRON PENITENTS:",
					"Eta Ephemeris vault unvisited; Penitents alone.", colCyan, colMuted);
		}

		if (pES->ending == PD11_ENDING_PRECURSOR_CHOICE)
		{
			int chord = PD16_GET_FIELD (PD16_VAELORR_CHORD_SHIFT, PD16_VAELORR_CHORD_MASK);
			const char *chordTxt = (chord == 1)
					? "Freed with Chord of Remembrance -- blue stars!"
					: (chord == 2)
					? "Freed with Honest Apology -- sees blue stars!"
					: (chord == 3)
					? "Freed with Quiet Promise -- sees blue stars!"
					: "Freed after 250,000 yrs to see blue stars again.";
			ep_draw_row (150, "ARCHON VAEL-ORR (LAST PRECURSOR):",
					chordTxt, colCyan, colGold);
		}
		else if (PD8_HAS (PD11_PRECURSOR_MET))
		{
			ep_draw_row (150, "ARCHON VAEL-ORR (LAST PRECURSOR):",
					"Met Below, yet stays alone on the ancient watch.", colCyan, colAmber);
		}
		else
		{
			ep_draw_row (150, "ARCHON VAEL-ORR (LAST PRECURSOR):",
					"Amber Sanctuary at 500:540 stayed undiscovered.", colCyan, colMuted);
		}

		if (pES->ending == PD8_ENDING_LALEEL)
			snprintf (lineBuf, sizeof lineBuf,
					"%s stays in the safe Drift; Door sealed.", shipName);
		else if (pES->ending == PD8_ENDING_KRAG)
			snprintf (lineBuf, sizeof lineBuf,
					"%s flies home via Krag's loud Toll Gate.", shipName);
		else if (pES->ending == PD8_ENDING_STATIC)
			snprintf (lineBuf, sizeof lineBuf,
					"%s slips quietly homeward under truce.", shipName);
		else
			snprintf (lineBuf, sizeof lineBuf,
					"%s leads the united fleet home to Sol.", shipName);
		ep_draw_row (178, "VOYAGE OUTCOME:", lineBuf, colGold, colWhite);
	}
	else
	{
		/* Page 2: Core Cast, Coalition Allies, Hollowed/Kesh, and Survey Record */
		int allies = 0;
		UNICODE allyBuf[128] = "";
		int hol = PD16_GET_FIELD (PD16_HOLLOWED_SHIFT, PD16_HOLLOWED_MASK);
		int kesh = PD16_GET_FIELD (PD16_KESH_SHIFT, PD16_KESH_MASK);

		if (PD16_HAS (PD16_HOLLOWED_LANTERN_ACK))
			ep_draw_row (66, "CARETAKER LALEEL & THE HOLLOWED:",
					"42 Hollowed families warmed Bay Four at Lantern!", colGold, colGreen);
		else if (PD16_HAS (PD16_TRAIL5_LALEEL) || PD8_HAS (PD8_LALEEL_RELIC_SHOWN))
			ep_draw_row (66, "CARETAKER LALEEL (THE LANTERN):",
					"Confessed Order 44-Null; keeps porch light honest.", colGold, colGreen);
		else
			ep_draw_row (66, "CARETAKER LALEEL (THE LANTERN):",
					"Kept Warden 04's secret behind warm tea & jokes.", colGold, colMuted);

		if (PD14_IsMycelidFreed ())
		{
			snprintf (lineBuf, sizeof lineBuf,
					"Freed via %s%s",
					PD14_GetMycelidRescueLabel (PD14_GetMycelidFreedMethod ()),
					PD16_HAS (PD16_TRAIL4_DELIVERED) ? " + Child's Letters kept!" : " -- Cunning I blooms!");
			ep_draw_row (94, "CUNNING & THE MYCELID CHORUS:", lineBuf, colCyan, colGreen);
		}
		else
		{
			ep_draw_row (94, "CUNNING & THE MYCELID CHORUS:",
					"Cunning's canopy slept on beneath frost-glass.", colCyan, colAmber);
		}

		if (CheckAlliance (UTWIG_SHIP) == GOOD_GUY)
		{
			strncat (allyBuf, allies++ ? ", Veshari" : "Veshari", sizeof (allyBuf) - strlen (allyBuf) - 1);
		}
		if (CheckAlliance (SUPOX_SHIP) == GOOD_GUY)
		{
			strncat (allyBuf, allies++ ? ", Mycelids" : "Mycelids", sizeof (allyBuf) - strlen (allyBuf) - 1);
		}
		if (PD5_HAS (PD5_ABYSSAL_SIPHON) || CheckAlliance (SYREEN_SHIP) == GOOD_GUY)
		{
			strncat (allyBuf, allies++ ? ", Echoes" : "Echoes", sizeof (allyBuf) - strlen (allyBuf) - 1);
		}
		if (CheckAlliance (ORZ_SHIP) == GOOD_GUY || PD8_HAS (PD8_ORZ_DOUBLE_CAMPER))
		{
			strncat (allyBuf, allies++ ? ", Orz" : "Orz", sizeof (allyBuf) - strlen (allyBuf) - 1);
		}
		if (CheckAlliance (SPATHI_SHIP) == GOOD_GUY)
		{
			strncat (allyBuf, allies++ ? ", Spathi" : "Spathi", sizeof (allyBuf) - strlen (allyBuf) - 1);
		}
		if (CheckAlliance (CHMMR_SHIP) == GOOD_GUY)
		{
			strncat (allyBuf, allies++ ? ", Architects" : "Architects", sizeof (allyBuf) - strlen (allyBuf) - 1);
		}
		if (allies == 0)
			snprintf (allyBuf, sizeof allyBuf, "Solo flight -- %s held the line alone.", shipName);
		else if (PD16_HAS (PD16_TRAIL1_KRAG) && PD16_HAS (PD16_TRAIL1_SOLA))
			strncat (allyBuf, " (+Concord Truce)", sizeof (allyBuf) - strlen (allyBuf) - 1);
		else if (PD5_HAS (PD5_JAMMER_DECODED))
			strncat (allyBuf, " (+Lullaby)", sizeof (allyBuf) - strlen (allyBuf) - 1);
		ep_draw_row (122, "DRIFT COALITION ALLIES:", allyBuf, colCyan, colGreen);

		{
			char reqNames[96] = "";
			int nNamed = PD14_GetRequiemWorldNames (reqNames, sizeof reqNames, 3);
			if (hol != PD16_HOLLOWED_UNMET || kesh != PD16_KESH_UNMET)
			{
				const char *holStr = (hol == PD16_HOLLOWED_EVACUATED) ? "Evacuated"
						: (hol == PD16_HOLLOWED_SUPPLIED) ? "Supplied"
						: (hol == PD16_HOLLOWED_HIDDEN) ? "Kept Hidden" : "Unmet";
				const char *keshStr = (kesh == PD16_KESH_FOUGHT_WON) ? "Defeated"
						: (kesh == PD16_KESH_BOUGHT) ? "Paid"
						: (kesh == PD16_KESH_TRUCE) ? "Truce" : "Unmet";
				snprintf (lineBuf, sizeof lineBuf,
						"Hollowed: %s  |  Kesh Clans: %s  |  Req: %d",
						holStr, keshStr, PD13_GetRequiemsRecorded ());
				ep_draw_row (150, "FRONTIER NEIGHBORS & REQUIEMS:", lineBuf, colCyan, colGreen);
			}
			else if (nNamed > 0)
			{
				const char *hdr = PD14_WasStarRelit ()
						? "REQUIEMS CARRIED HOME (1 STAR RELIT!):"
						: "REQUIEMS CARRIED HOME:";
				snprintf (lineBuf, sizeof lineBuf,
						"You carried the last song of %.36s home.", reqNames);
				ep_draw_row (150, hdr, lineBuf, colCyan, colGreen);
			}
			else if (PD13_GetEldersChoice () == PD13_ELDERS_PERSUADED)
				ep_draw_row (150, "BELL-SPIRE & MEMORY CHORUS:",
						"Elders moved by Memory Archive; Bell-Spire rings!", colCyan, colGreen);
			else if (PD13_GetEldersChoice () == PD13_ELDERS_RESPECTED)
				ep_draw_row (150, "BELL-SPIRE & MEMORY CHORUS:",
						"Elders' hush honored; half-silent towers keep peace.", colCyan, colAmber);
			else
			{
				snprintf (lineBuf, sizeof lineBuf,
						"Requiems:%d  Stripped:%d  Rainbow:%d/10  Diam/Blk:%d/16",
						PD13_GetRequiemsRecorded (),
						PD13_GetStrippedStarsCount (),
						PD9_GetRainbowFoundCount (),
						PD9_GetDiamondFoundCount () + PD9_GetBlackFoundCount ());
				ep_draw_row (150, "FRONTIER SURVEY & REQUIEMS:", lineBuf, colCyan, colWhite);
			}
		}

		snprintf (lineBuf, sizeof lineBuf,
				"Clues:%d/5  Tech:%d/13  Hulls:%d/4  Req:%d  End:%d/4",
				PD11_GetMirrorClueCount (),
				PD8_GetUnlockedKrellTechCount (),
				PD9_GetUnlockedChassisCount (),
				PD13_GetRequiemsRecorded (),
				((PD12_GetUnlockedEndingsMask () & 1) ? 1 : 0)
					+ ((PD12_GetUnlockedEndingsMask () & 2) ? 1 : 0)
					+ ((PD12_GetUnlockedEndingsMask () & 4) ? 1 : 0)
					+ ((PD12_GetUnlockedEndingsMask () & 8) ? 1 : 0));
		ep_draw_row (178, "EXPEDITION COMPLETION:", lineBuf, colGold, colGold);
	}

	/* Footer Controls */
	SetContextFont (TinyFont);
	SetContextForeGroundColor (colCyan);
	t.baseline.x = SCREEN_WIDTH / 2;
	t.baseline.y = RES_SCALE (222);
	t.align = ALIGN_CENTER;
	t.pStr = (pES->page == 0)
			? "SPACE / RIGHT: PAGE 2     ESC: CONTINUE"
			: "LEFT: PAGE 1     SPACE / ESC: FINISH";
	font_DrawText (&t);

	UnbatchGraphics ();
}

static BOOLEAN
DoDynamicEpilogueInput (void *pInputState)
{
	PD12EpilogueState *pES = (PD12EpilogueState *)pInputState;

	if (GLOBAL (CurrentActivity) & (CHECK_ABORT | CHECK_LOAD))
		return FALSE;

	if (PulsedInputState.menu[KEY_MENU_CANCEL])
	{
		PlayMenuSound (MENU_SOUND_CANCEL);
		return FALSE;
	}
	if (PulsedInputState.menu[KEY_MENU_LEFT] || PulsedInputState.menu[KEY_MENU_UP])
	{
		if (pES->page != 0)
		{
			pES->page = 0;
			PlayMenuSound (MENU_SOUND_MOVE);
			ep_render_frame (pES);
		}
	}
	else if (PulsedInputState.menu[KEY_MENU_RIGHT] || PulsedInputState.menu[KEY_MENU_DOWN])
	{
		if (pES->page != 1)
		{
			pES->page = 1;
			PlayMenuSound (MENU_SOUND_MOVE);
			ep_render_frame (pES);
		}
	}
	else if (PulsedInputState.menu[KEY_MENU_SELECT])
	{
		if (pES->page == 0)
		{
			pES->page = 1;
			PlayMenuSound (MENU_SOUND_SUCCESS);
			ep_render_frame (pES);
		}
		else
		{
			PlayMenuSound (MENU_SOUND_SUCCESS);
			return FALSE;
		}
	}

	SleepThread (ONE_SECOND / 30);
	return TRUE;
}

static void
ShowDynamicEpilogueLedger (int ending)
{
	PD12EpilogueState es;
	CONTEXT OldContext;
	RECT old_r;

	memset (&es, 0, sizeof es);
	es.InputFunc = DoDynamicEpilogueInput;
	es.ending = ending;
	es.page = 0;

	OldContext = SetContext (ScreenContext);
	GetContextClipRect (&old_r);
	SetContextClipRect (NULL);

	FlushInput ();
	ep_render_frame (&es);
	SleepThreadUntil (FadeScreen (FadeAllToColor, ONE_SECOND / 3));
	FlushColorXForms ();

	pd5_test_set_interlude_state (120 + ending);
	SetMenuSounds (MENU_SOUND_NONE, MENU_SOUND_NONE);
	DoInput (&es, TRUE);
	pd5_test_set_interlude_state (0);

	SleepThreadUntil (FadeScreen (FadeAllToBlack, ONE_SECOND / 3));
	FlushColorXForms ();
	SetContextClipRect (&old_r);
	SetContext (OldContext);
	FlushInput ();
}

void
DoShipSpin (COUNT index, MUSIC_REF hMusic)
{
	char vnbuf[24]; // From 32 to 24
	RECT old_r;
	CONTEXT OldContext;

	OldContext = SetContext (ScreenContext);

	if (optShipSeed)
	{
		HMASTERSHIP hMaster = GetStarShipFromIndex (&master_q, index);
		MASTER_SHIP_INFO *mPtr = LockMasterShip (&master_q, hMaster);
		index = FindMasterShipIndex (SeedShip (mPtr->SpeciesID, false));
		UnlockMasterShip (&master_q, hMaster);
	}

	LoadIntoExtraScreen (NULL);
	
	if (hMusic)
		StopMusic ();

	FreeHyperData ();

	if (isPC (optWhichIntro))
	{
		if (IS_PAD || OutfitOrShipyard == 3)
		{
			SleepThreadUntil (FadeScreen (FadeAllToBlack, ONE_SECOND / 4));
			FlushColorXForms ();
		}

		ShowPresentation (ACCESSDATA_STRTAB);
	}

	// TODO: It would be nice to have better resource names for these.
	sprintf (vnbuf, "slides.spins.%02u", (unsigned)index);

	ShowPresentation (vnbuf);

	if (is3DO (optWhichIntro))
		SleepThreadUntil (FadeScreen (FadeAllToBlack, ONE_SECOND / 4));
	FlushColorXForms ();

	SetContext (OldContext);

	GetContextClipRect (&old_r);
	SetContextClipRect (NULL);
	DrawFromExtraScreen (NULL);
	SetContextClipRect (&old_r);

	if (hMusic)
		PlayMusic (hMusic, TRUE, 1);

	if (is3DO (optWhichIntro))
		SleepThreadUntil (FadeScreen (FadeAllToColor, ONE_SECOND / 4));
	FlushColorXForms ();
}

void
SplashScreen (void (* DoProcessing)(DWORD TimeOut))
{
	STAMP s;
	DWORD TimeOut = 0;
	TimeCount OverallWait = GetTimeCounter () + (ONE_SECOND * 3);

	if (!optSkipIntro)
	{
		SetContext (ScreenContext);
		s.origin.x = s.origin.y = 0;

		s.frame = CaptureDrawable (LoadGraphic (TITLE_ANIM));

		if (optFlagshipColor == OPT_3DO)
			s.frame = SetAbsFrameIndex (s.frame, 1);
		else
			s.frame = SetAbsFrameIndex (s.frame, 0);

		DrawStamp (&s);
		DestroyDrawable (ReleaseDrawable (s.frame));

		TimeOut = FadeScreen (FadeAllToColor, ONE_SECOND / 2);
	}
	
	if (DoProcessing)
		DoProcessing (TimeOut);
	if (GLOBAL (CurrentActivity) & CHECK_ABORT)
		return;
	
	/* There was a forcible setting of CHECK_ABORT here.  I cannot
	 * find any purpose for this that DoRestart doesn't handle
	 * better (forcing all other threads but this one to quit out,
	 * I believe), and have thus removed it.  It was interfering
	 * with the proper operation of the quit operation.
	 * --Michael */

	if (!optSkipIntro)
		SleepThreadUntil (OverallWait);
	if (GLOBAL (CurrentActivity) & CHECK_ABORT)
		return;
	GLOBAL (CurrentActivity) &= ~CHECK_ABORT;

	if (!optSkipIntro)
		SleepThreadUntil (FadeScreen (FadeAllToBlack, ONE_SECOND / 2));
}

void
Introduction (void)
{
	ShowPresentation (INTROPRES_STRTAB);
	SleepThreadUntil (FadeScreen (FadeAllToBlack, ONE_SECOND / 2));
}

void
Victory (void)
{
	int ending = PD8_GetEndingChoice ();
	const char *customPath = NULL;

	SetContext (ScreenContext);
	StopMusic ();
	SleepThreadUntil (FadeScreen (FadeAllToBlack, ONE_SECOND / 2));
	FlushColorXForms ();
	FlushInput ();

	if (ending == PD8_ENDING_LALEEL)
		customPath = "addons/pale-door/base/cutscene/ending/ending_laleel.txt";
	else if (ending == PD8_ENDING_KRAG)
		customPath = "addons/pale-door/base/cutscene/ending/ending_krag.txt";
	else if (ending == PD8_ENDING_STATIC)
		customPath = "addons/pale-door/base/cutscene/ending/ending_static.txt";
	else if (ending == PD11_ENDING_PRECURSOR_CHOICE)
		customPath = "addons/pale-door/base/cutscene/ending/ending_precursor.txt";

	if (customPath)
	{
		log_add (log_Info, "Pale Drift 0.21: Playing Faction-Shaped Epilogue (%d -> %s)",
				ending, customPath);
		pd5_test_set_interlude_state (100 + ending);
		if (!ShowPresentationFile (customPath))
			ShowPresentation (FINALPRES_STRTAB);
		pd5_test_set_interlude_state (0);
	}
	else
	{
		/* by default we do 3DO cinematics; or PC slides when 3DO files are
		 * not present */
		pd5_test_set_interlude_state (100);
		ShowPresentation (FINALPRES_STRTAB);
		pd5_test_set_interlude_state (0);
	}

	if (!(GLOBAL (CurrentActivity) & CHECK_ABORT))
		ShowDynamicEpilogueLedger (ending);
		
	FadeScreen (FadeAllToBlack, 0);
}

void
GameOver (BYTE DeathType) 
{
	if (DeathType != SUICIDE)
		SleepThreadUntil (FadeScreen (FadeAllToBlack, ONE_SECOND / 2));

	switch (DeathType)
	{
		case DEATH_MARCH:
			ShowPresentation (DEATHMARCHPRES_STRTAB);
			break;
		case SUICIDE:
			SleepThreadUntil (FadeScreen (FadeAllToWhite, ONE_SECOND / 2));
			ShowPresentation (SUICIDEPRES_STRTAB);
			break;
		case SURRENDERED:
			ShowPresentation (SURRENDEREDPRES_STRTAB);
			break;
		case DIED_IN_BATTLE:
		default:
			ShowPresentation (DEFEATEDPRES_STRTAB);
			break;
	}
	FadeScreen (FadeAllToBlack, 0);
}

void
Logo (void)
{
	ShowPresentation (LOGOPRES_STRTAB);
	FadeScreen (FadeAllToBlack, 0);
}

void
Drumall (void)
{
	ShowPresentation (DRUMALLPRES_STRTAB);
	SleepThreadUntil (FadeScreen (FadeAllToBlack, ONE_SECOND / 2));
}

void
Reload (void)
{
	ShowPresentation (RELOADPRES_STRTAB);

	ReloadGameContent ();
	SleepThreadUntil (FadeScreen (FadeAllToBlack, ONE_SECOND / 2));
}

void
AdvanceLoadProgress (void)
{
	if (optRequiresReload)
	{
		RECT r;
		static COUNT i = 0;

		r.corner.x = RES_SCALE (16);
		r.corner.y = CanvasHeight - DOS_BOOL_SCL (50, 30);
		r.extent.height = RES_SCALE (15);
		r.extent.width = RES_SCALE ((i + 1) * 7);

		if (i == MAX_LOAD_ENTRIES)
		{
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0, 192, 0, 255));
			i = 0;
		}
		else
		{
			SetContextForeGroundColor (
					BUILD_COLOR_RGBA (0, 128, 192, 255));
			i++;
		}
		DrawFilledRectangle (&r);
	}
}

BOOLEAN
PlayPaleDoorInterlude (int interludeNum, BOOLEAN restoreScreen)
{
	char path[128];
	CONTEXT OldContext;
	RECT old_r;
	BOOLEAN ok;
	BOOLEAN freshStart = (!restoreScreen
			&& (LOBYTE (LastActivity) == 0 || (LastActivity & CHECK_RESTART)));

	if (interludeNum < 1 || interludeNum > 5)
		return FALSE;

	snprintf (path, sizeof (path),
			"addons/pale-door/base/cutscene/interludes/interlude%d.txt",
			interludeNum);

	log_add (log_Info, "Pale Door 5.0: Playing Story Interlude %d (%s)",
			interludeNum, path);

	OldContext = SetContext (ScreenContext);
	if (restoreScreen)
		LoadIntoExtraScreen (NULL);

	if (!freshStart)
	{
		StopMusic ();
		SleepThreadUntil (FadeScreen (FadeAllToBlack, ONE_SECOND / 3));
		FlushColorXForms ();
	}

	FlushInput ();
	pd5_test_set_interlude_state (interludeNum);
	ok = ShowPresentationFile (path);
	pd5_test_set_interlude_state (0);

	SleepThreadUntil (FadeScreen (FadeAllToBlack, ONE_SECOND / 3));
	FlushColorXForms ();
	FlushInput ();

	SetContext (OldContext);
	GetContextClipRect (&old_r);
	SetContextClipRect (NULL);

	if (restoreScreen)
	{
		DrawFromExtraScreen (NULL);
		SetContextClipRect (&old_r);
		SleepThreadUntil (FadeScreen (FadeAllToColor, ONE_SECOND / 3));
		FlushColorXForms ();
	}
	else if (!freshStart)
	{
		SetContext (ScreenContext);
		SetContextBackGroundColor (BLACK_COLOR);
		ClearDrawable ();
		DrawSISFrame ();
		DrawSISMessage (NULL);
		DrawStatusMessage (NULL);
		SetContext (OldContext);
		SetContextClipRect (&old_r);
		FadeScreen (FadeAllToColor, 0);
		FlushColorXForms ();
	}
	else
	{
		SetContextClipRect (&old_r);
	}

	return ok;
}

void
CheckPaleDoorInterludes (void)
{
	int toPlay = 0;
	DWORD flag = 0;
	BOOLEAN enteringHyper = !(GLOBAL (CurrentActivity)
			& (START_ENCOUNTER | START_INTERPLANETARY))
			&& GET_GAME_STATE (CHMMR_BOMB_STATE) != 2;

	if ((GLOBAL (CurrentActivity) & (CHECK_ABORT | CHECK_LOAD))
			|| GLOBAL_SIS (CrewEnlisted) == (COUNT)~0)
		return;

	/* Interlude V: First plunge into Under-Space ("Below") */
	if (PD5_HAS (PD5_IN_UNDERSPACE) && !PD5_HAS (PD5_INTERLUDE_5))
	{
		toPlay = 5;
		flag = PD5_INTERLUDE_5;
	}
	/* Interlude IV: Shadow Spire mirage unmasked OR Lattice Core forged */
	else if (!PD5_HAS (PD5_INTERLUDE_4)
			&& (PD5_HAS (PD5_SHADOW_SPIRE_SEEN)
					|| (!(LastActivity & CHECK_RESTART)
							&& (PD5_BEACONS_COUNT () >= 2
									|| GET_GAME_STATE (CHMMR_BOMB_STATE) >= 2))))
	{
		toPlay = 4;
		flag = PD5_INTERLUDE_4;
	}
	/* Interlude III: After visiting Arilou homeworld in QuasiSpace OR forging Abyssal Siphon */
	else if (!PD5_HAS (PD5_INTERLUDE_3)
			&& (PD5_HAS (PD5_ABYSSAL_SIPHON)
					|| (GET_GAME_STATE (ARILOU_SPACE_SIDE) >= 2
							&& GET_GAME_STATE (ARILOU_HOME_VISITS) >= 1
							&& !PD5_HAS (PD5_IN_UNDERSPACE))))
	{
		toPlay = 3;
		flag = PD5_INTERLUDE_3;
	}
	/* Interlude II: Siphon Conspiracy uncovered (Dead Relay log or Krag/Jammer) */
	else if (!PD5_HAS (PD5_INTERLUDE_2)
			&& (PD5_HAS (PD5_KRAG_BLACKMAIL)
					|| PD5_HAS (PD5_JAMMER_BROKEN)
					|| PD5_HAS (PD5_KRAG_MERC_DEAL)
					|| (PD5_HAS (PD5_CLUE_RELAY_LOG)
							&& !(LastActivity & CHECK_RESTART))))
	{
		toPlay = 2;
		flag = PD5_INTERLUDE_2;
	}
	/* Interlude I: First departure from The Lantern into HyperSpace after Laleel's briefing */
	else if (!PD5_HAS (PD5_INTERLUDE_1)
			&& enteringHyper
			&& GET_GAME_STATE (STARBASE_AVAILABLE)
			&& !PD5_HAS (PD5_IN_UNDERSPACE)
			&& GET_GAME_STATE (ARILOU_SPACE_SIDE) <= 1)
	{
		toPlay = 1;
		flag = PD5_INTERLUDE_1;
	}

	if (toPlay > 0)
	{
		PD5_SET (flag);
		/* Keep early frontier stars bright: only major mid/late interludes (II..V) dim a star */
		if (toPlay >= 2)
			PD5_AdvanceSilence (1, "story_interlude");
		PlayPaleDoorInterlude (toPlay, FALSE);
	}
}

