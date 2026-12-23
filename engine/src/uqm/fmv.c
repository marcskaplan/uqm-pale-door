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

#define MAX_LOAD_ENTRIES 40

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
		log_add (log_Info, "Pale Drift 8.0: Playing Faction-Shaped Epilogue (%d -> %s)",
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

