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

static COORD
ep_draw_wrapped_text (COORD x, COORD y, SIZE maxW, COORD lineH, COORD maxY,
		const char *txt, Color col)
{
	TEXT t;
	RECT tr;
	char line[160];
	char cand[160];
	const char *p = txt;

	SetContextFont (TinyFont);
	SetContextForeGroundColor (col);
	t.align = ALIGN_LEFT;
	line[0] = '\0';

	while (*p != '\0')
	{
		char word[96];
		size_t wl = 0;

		while (*p == ' ')
			++p;
		if (*p == '\0')
			break;

		while (p[wl] != '\0' && p[wl] != ' ' && p[wl] != '\n' && wl < sizeof (word) - 1)
			++wl;
		memcpy (word, p, wl);
		word[wl] = '\0';
		p += wl;

		if (line[0] == '\0')
			snprintf (cand, sizeof cand, "%s", word);
		else
			snprintf (cand, sizeof cand, "%s %s", line, word);

		t.baseline.x = x;
		t.baseline.y = y;
		t.pStr = cand;
		t.CharCount = (COUNT)~0;
		TextRect (&t, &tr, NULL);

		if (line[0] != '\0' && tr.extent.width > maxW)
		{
			if (y <= maxY)
			{
				t.pStr = line;
				t.CharCount = (COUNT)~0;
				font_DrawText (&t);
			}
			y += lineH;
			snprintf (line, sizeof line, "%s", word);
		}
		else
		{
			snprintf (line, sizeof line, "%s", cand);
		}

		if (*p == '\n')
		{
			++p;
			if (line[0] != '\0' && y <= maxY)
			{
				t.baseline.x = x;
				t.baseline.y = y;
				t.pStr = line;
				t.CharCount = (COUNT)~0;
				font_DrawText (&t);
			}
			y += lineH;
			line[0] = '\0';
		}
	}

	if (line[0] != '\0' && y <= maxY)
	{
		t.baseline.x = x;
		t.baseline.y = y;
		t.pStr = line;
		t.CharCount = (COUNT)~0;
		font_DrawText (&t);
		y += lineH;
	}

	return y;
}

static void
ep_render_frame (const PD12EpilogueState *pES)
{
	RECT r;
	TEXT t;
	UNICODE lineBuf[160];
	UNICODE paraBuf[512];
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
	if (pES->page == 0)
		snprintf (lineBuf, sizeof lineBuf, "EPILOGUE (1/3) -- %s", endTitle);
	else if (pES->page == 1)
		snprintf (lineBuf, sizeof lineBuf, "EPILOGUE (2/3) -- VOICES OF THE FRONTIER");
	else
		snprintf (lineBuf, sizeof lineBuf, "EPILOGUE (3/3) -- VOYAGE LEDGER");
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
		/* Page 1: Narrative Prose — Chronicle of the Crossing */
		COORD x = RES_SCALE (18);
		COORD y = RES_SCALE (65);
		SIZE maxW = SCREEN_WIDTH - RES_SCALE (36);
		COORD lineH = RES_SCALE (9);
		COORD maxY = RES_SCALE (199);
		const char *silClause = (silence == 0)
				? "leaving every living star across the frontier unscarred."
				: (silence <= 5)
				? "halting the frost before more than a handful of rim suns went dark."
				: "halting the frost at last after a heavy toll of darkened rim suns.";

		if (pES->ending == PD11_ENDING_PRECURSOR_CHOICE)
		{
			snprintf (paraBuf, sizeof paraBuf,
					"Beneath the golden dome of the True Heart, %s wove Taalo basalt harmony with Precursor lattice law -- healing the Sa-Matra tear on both sides of the gulf and %s",
					shipName, silClause);
		}
		else if (pES->ending == PD8_ENDING_LALEEL)
		{
			snprintf (paraBuf, sizeof paraBuf,
					"Choosing Caretaker Laleel's lock at the True Heart, %s collapsed the Pale Door from inside -- saving Crateris across the gulf and %s",
					shipName, silClause);
		}
		else if (pES->ending == PD8_ENDING_KRAG)
		{
			snprintf (paraBuf, sizeof paraBuf,
					"Locking Factor Krag's QuasiSpace shunt onto the True Heart, %s vented the twin rift surge into iron baffles -- bracing a loud working bridge back to Sol and %s",
					shipName, silClause);
		}
		else if (pES->ending == PD8_ENDING_STATIC)
		{
			snprintf (paraBuf, sizeof paraBuf,
					"Braiding Null-Nine's White-Noise Lullaby through the True Heart, %s hushed the burning floor into painless dream -- letting quiet hulls slip homeward and %s",
					shipName, silClause);
		}
		else
		{
			snprintf (paraBuf, sizeof paraBuf,
					"Driving deep into the True Heart of Under-Space, %s severed the twin Sa-Matra tear across forty thousand light-years and %s",
					shipName, silClause);
		}
		y = ep_draw_wrapped_text (x, y, maxW, lineH, maxY, paraBuf, colWhite) + RES_SCALE (5);

		if (pES->ending == PD11_ENDING_PRECURSOR_CHOICE)
		{
			int chord = PD16_GET_FIELD (PD16_VAELORR_CHORD_SHIFT, PD16_VAELORR_CHORD_MASK);
			const char *chordPhrase = (chord == 1)
					? "carrying your Chord of Remembrance toward blue stars"
					: (chord == 2)
					? "carrying your Honest Apology toward blue stars"
					: (chord == 3)
					? "carrying your Quiet Promise toward blue stars"
					: "rising from 250,000 years of amber vigil to see blue stars";
			snprintf (paraBuf, sizeof paraBuf,
					"Your phase-born Mirror stepped willingly onto the Anchor Throne so %s could fly home, while last Precursor Archon Vael-Orr unsealed his skiff -- %s.",
					shipName, chordPhrase);
			y = ep_draw_wrapped_text (x, y, maxW, lineH, maxY, paraBuf, colGold) + RES_SCALE (5);
		}
		else if (PD8_HAS (PD11_MIRROR_ALLIED))
		{
			snprintf (paraBuf, sizeof paraBuf,
					"Beside your wing in Under-Space, your Mirror twin held the harmonic flank until the hinge locked, then dissolved into peaceful starlight while Archon Vael-Orr kept his ancient amber watch.");
			y = ep_draw_wrapped_text (x, y, maxW, lineH, maxY, paraBuf, colCyan) + RES_SCALE (5);
		}
		else if (PD8_HAS (PD8_MIRROR_CALM_TALK))
		{
			snprintf (paraBuf, sizeof paraBuf,
					"Above Alpha Plumbline, your dampened hull allowed a quiet parley with your own reflection -- letting your Mirror twin lay down its guns and fade without firing a shot.");
			y = ep_draw_wrapped_text (x, y, maxW, lineH, maxY, paraBuf, colCyan) + RES_SCALE (5);
		}
		else
		{
			snprintf (paraBuf, sizeof paraBuf,
					"Above Alpha Plumbline, the phase-born reflection of %s shattered in bright fire before either half of your crossing could speak in peace.",
					shipName);
			y = ep_draw_wrapped_text (x, y, maxW, lineH, maxY, paraBuf, colMuted) + RES_SCALE (5);
		}

		if (PD16_HAS (PD16_HOLLOWED_LANTERN_ACK))
		{
			snprintf (paraBuf, sizeof paraBuf,
					"Back at The Lantern, Caretaker Laleel threw open Bay Four's warm lamps for forty-two rescued Hollowed families -- keeping an honest porch light long after Order 44-Null.");
			ep_draw_wrapped_text (x, y, maxW, lineH, maxY, paraBuf, colGreen);
		}
		else if (PD16_HAS (PD16_TRAIL5_LALEEL) || PD8_HAS (PD8_LALEEL_RELIC_SHOWN))
		{
			snprintf (paraBuf, sizeof paraBuf,
					"Back at The Lantern, Caretaker Laleel set Warden 04's cracked slate beside her kettle -- keeping an honest porch light over Quiet Rim now that Order 44-Null is forgiven.");
			ep_draw_wrapped_text (x, y, maxW, lineH, maxY, paraBuf, colGreen);
		}
		else
		{
			snprintf (paraBuf, sizeof paraBuf,
					"Back at The Lantern, Caretaker Laleel dimmed her silver skiff beside the ancient dock, watching the mended seam with fifty millennia of unspoken watchfulness.");
			ep_draw_wrapped_text (x, y, maxW, lineH, maxY, paraBuf, colMuted);
		}
	}
	else if (pES->page == 1)
	{
		/* Page 2: Narrative Prose — Voices of the Stillness Frontier */
		COORD x = RES_SCALE (18);
		COORD y = RES_SCALE (65);
		SIZE maxW = SCREEN_WIDTH - RES_SCALE (36);
		COORD lineH = RES_SCALE (9);
		COORD maxY = RES_SCALE (199);
		char reqNames[96] = "";
		int nNamed = PD14_GetRequiemWorldNames (reqNames, sizeof reqNames, 3);
		const char *t4Moss = (PD16_HAS (PD16_TRAIL4_DELIVERED)
				&& !PD13_HAS (PD13_TRAIL4_TO_VAELORR))
				? ", keeping a Hollowed child's letters safe in the canopy" : "";
		const char *t4Vael = (PD16_HAS (PD16_TRAIL4_DELIVERED)
				&& PD13_HAS (PD13_TRAIL4_TO_VAELORR))
				? ", while Archon Vael-Orr treasured a Hollowed child's letters" : "";

		if (PD8_HAS (PD11_TAALO_URQUAN_HEALED) && PD14_IsMycelidFreed ())
		{
			snprintf (paraBuf, sizeof paraBuf,
					"At Eta Ephemeris, Stone-Speaker Korrath's waking Ark absolved Warden Kael's Iron Penitents after twenty millennia, while Cunning I's freed Mycelid Chorus sang fresh rhyme through warm air%s%s.",
					t4Moss, t4Vael);
			y = ep_draw_wrapped_text (x, y, maxW, lineH, maxY, paraBuf, colGreen) + RES_SCALE (5);
		}
		else if (PD8_HAS (PD11_TAALO_URQUAN_HEALED))
		{
			snprintf (paraBuf, sizeof paraBuf,
					"At Eta Ephemeris, Stone-Speaker Korrath's waking Ark lifted twenty thousand years of Ur-Quan penance from Warden Kael's fleet, though distant Cunning slept on beneath frost-glass%s.",
					t4Vael);
			y = ep_draw_wrapped_text (x, y, maxW, lineH, maxY, paraBuf, colCyan) + RES_SCALE (5);
		}
		else if (PD14_IsMycelidFreed ())
		{
			snprintf (paraBuf, sizeof paraBuf,
					"Above Cunning I, Speaker Moss's Mycelid Chorus bloomed free in rhyming light%s%s, while Kael's bronze Penitents kept their quiet cordon at Eta Ephemeris.",
					t4Moss, t4Vael);
			y = ep_draw_wrapped_text (x, y, maxW, lineH, maxY, paraBuf, colCyan) + RES_SCALE (5);
		}
		else
		{
			snprintf (paraBuf, sizeof paraBuf,
					"Across the rim, Kael's bronze dreadnoughts held their solitary vigil at Eta Ephemeris while Cunning's rhyming spore-forest dreamed untouched beneath pale frost%s.",
					t4Vael);
			y = ep_draw_wrapped_text (x, y, maxW, lineH, maxY, paraBuf, colMuted) + RES_SCALE (5);
		}

		if (PD14_HAS (PD20_TWO_BELLS_CHORD))
		{
			snprintf (paraBuf, sizeof paraBuf,
					"At Eta Longreach and Epsilon Silverwing, Cantor Sola and Exile Master Vex rang the Two-Bells Standing Wave together%s%s.",
					(PD16_HAS (PD16_TRAIL1_KRAG) && PD16_HAS (PD16_TRAIL1_SOLA))
							? " under a renewed Concord border truce with Factor Krag" : "",
					PD16_HAS (PD20_LANTERN_SUMMIT_HELD)
							? ", while Caretaker Laleel's Open-Lantern Summit kept Watch charts open to all" : "");
			y = ep_draw_wrapped_text (x, y, maxW, lineH, maxY, paraBuf, colGreen) + RES_SCALE (5);
		}
		else if (PD16_HAS (PD16_TRAIL1_KRAG) && PD16_HAS (PD16_TRAIL1_SOLA))
		{
			snprintf (paraBuf, sizeof paraBuf,
					"Chief Vance unsealed Echo Vault's lead shutters to open sky, Cantor Sola and Factor Krag ratified a rare border truce under the Concord of Five Lamps, and Scout Clench survived to boast about all of it.");
			y = ep_draw_wrapped_text (x, y, maxW, lineH, maxY, paraBuf, colWhite) + RES_SCALE (5);
		}
		else
		{
			snprintf (paraBuf, sizeof paraBuf,
					"At Threshold Key, Chief Vance unlatched Faraday Chamber Zero's lead shutters at last, Trader Krell balanced the guild ledgers, and Scout Clench proudly took credit for surviving the Quiet Rim.");
			y = ep_draw_wrapped_text (x, y, maxW, lineH, maxY, paraBuf, colWhite) + RES_SCALE (5);
		}

		if (PD14_HAS (PD20_FIFTH_LAMP_RETURNED))
		{
			snprintf (paraBuf, sizeof paraBuf,
					"At Theta Lanthorn, Hearth-Elder Mara relit the recovered Fifth Lamp in gentle amber warmth%s, while %s",
					(PD16_GET_FIELD (PD16_KESH_SHIFT, PD16_KESH_MASK) == PD16_KESH_TRUCE)
							? " beside Captain Rask's allied Kesh Torch-Cutters" : "",
					(nNamed > 0)
							? "recorded Requiems kept every hushed world's memory alive."
							: "the Fifth Signatory's name shone unashamed again.");
			ep_draw_wrapped_text (x, y, maxW, lineH, maxY, paraBuf, colGold);
		}
		else if (nNamed > 0)
		{
			snprintf (paraBuf, sizeof paraBuf,
					"In %s's memory banks live the recorded Requiems of %s -- %s",
					shipName, reqNames,
					PD14_WasStarRelit ()
					? "their chorus even kindled a darkened frontier sun back into living gold."
					: "ensuring no world hushed during your crossing vanished without its final song.");
			ep_draw_wrapped_text (x, y, maxW, lineH, maxY, paraBuf, colGold);
		}
		else if (silence == 0)
		{
			snprintf (paraBuf, sizeof paraBuf,
					"Not a single living star dimmed during %s's watch; every bell-tower from Veshara to Brightdoor kept its own unbroken song.",
					shipName);
			ep_draw_wrapped_text (x, y, maxW, lineH, maxY, paraBuf, colGold);
		}
		else
		{
			snprintf (paraBuf, sizeof paraBuf,
					"Though %d frontier %s slipped into static before the hinge closed, the remaining constellations now shine steady above a mended floor.",
					silence, (silence == 1) ? "sun" : "suns");
			ep_draw_wrapped_text (x, y, maxW, lineH, maxY, paraBuf, colAmber);
		}
	}
	else
	{
		/* Page 3: Compact Voyage Ledger & Completion Telemetry */
		int allies = 0;
		UNICODE allyBuf[160] = "";

		if (silence == 0)
			ep_draw_row (66, "MORAL CLOCK (DRIFTING SILENCE):",
					"0/12 dimmed -- an unscarred frontier shines whole.", colGold, colGreen);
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
			int chord = PD16_GET_FIELD (PD16_VAELORR_CHORD_SHIFT, PD16_VAELORR_CHORD_MASK);
			const char *cName = (chord == 1) ? "Remembrance"
					: (chord == 2) ? "Honest Apology"
					: (chord == 3) ? "Quiet Promise" : "Accord";
			snprintf (lineBuf, sizeof lineBuf,
					"Mirror holds watch; Vael-Orr freed (%s)!", cName);
			ep_draw_row (94, "MIRROR & ARCHON VAEL-ORR:", lineBuf, colCyan, colGold);
		}
		else
		{
			snprintf (lineBuf, sizeof lineBuf,
					"Mirror: %s%s  |  Vael-Orr: %s",
					PD8_HAS (PD11_MIRROR_ALLIED) ? "Allied"
					: PD8_HAS (PD8_MIRROR_CALM_TALK) ? "Parleyed" : "Fought",
					PD16_HAS (PD20_MIRROR_TALK_HEART) ? " (Vigil)" : "",
					PD8_HAS (PD11_PRECURSOR_MET) ? "Met Below" : "Unmet");
			ep_draw_row (94, "MIRROR & ARCHON VAEL-ORR:", lineBuf, colCyan, colWhite);
		}

		snprintf (lineBuf, sizeof lineBuf,
				"Taalo-Ur-Quan: %s  |  Cunning: %s",
				PD8_HAS (PD11_TAALO_URQUAN_HEALED) ? "Cordon Allied"
				: PD8_HAS (PD11_TAALO_MET) ? "Met" : "Unvisited",
				PD14_IsMycelidFreed ()
				? PD14_GetMycelidRescueLabel (PD14_GetMycelidFreedMethod ())
				: "Still Hushed");
		ep_draw_row (122, "LIVING TAALO & CUNNING:", lineBuf, colCyan,
				(PD8_HAS (PD11_TAALO_URQUAN_HEALED) && PD14_IsMycelidFreed ()) ? colGreen : colAmber);

		if (CheckAlliance (UTWIG_SHIP) == GOOD_GUY)
			strncat (allyBuf, allies++ ? (PD14_HAS (PD20_TWO_BELLS_CHORD) ? ", Two-Bells" : ", Veshari")
					: (PD14_HAS (PD20_TWO_BELLS_CHORD) ? "Two-Bells" : "Veshari"),
					sizeof (allyBuf) - strlen (allyBuf) - 1);
		else if (CheckAlliance (ILWRATH_SHIP) == GOOD_GUY)
			strncat (allyBuf, allies++ ? ", Exiles" : "Exiles", sizeof (allyBuf) - strlen (allyBuf) - 1);
		if (CheckAlliance (SUPOX_SHIP) == GOOD_GUY)
			strncat (allyBuf, allies++ ? ", Mycelids" : "Mycelids", sizeof (allyBuf) - strlen (allyBuf) - 1);
		if (CheckAlliance (ZOQFOTPIK_SHIP) == GOOD_GUY
				&& PD16_GET_FIELD (PD16_HOLLOWED_SHIFT, PD16_HOLLOWED_MASK) != PD16_HOLLOWED_UNMET)
			strncat (allyBuf, allies++ ? ", Hollowed" : "Hollowed", sizeof (allyBuf) - strlen (allyBuf) - 1);
		if (CheckAlliance (THRADDASH_SHIP) == GOOD_GUY)
			strncat (allyBuf, allies++ ? ", Kesh" : "Kesh", sizeof (allyBuf) - strlen (allyBuf) - 1);
		if (CheckAlliance (YEHAT_SHIP) == GOOD_GUY)
			strncat (allyBuf, allies++ ? ", Undertow" : "Undertow", sizeof (allyBuf) - strlen (allyBuf) - 1);
		if (PD5_HAS (PD5_ABYSSAL_SIPHON) || CheckAlliance (SYREEN_SHIP) == GOOD_GUY)
			strncat (allyBuf, allies++ ? ", Echoes" : "Echoes", sizeof (allyBuf) - strlen (allyBuf) - 1);
		if (CheckAlliance (CHMMR_SHIP) == GOOD_GUY)
			strncat (allyBuf, allies++ ? ", Architects" : "Architects", sizeof (allyBuf) - strlen (allyBuf) - 1);
		if (allies == 0)
			snprintf (allyBuf, sizeof allyBuf, "Solo flight -- %s held the line alone.", shipName);
		ep_draw_row (150, "COALITION & NEIGHBORS:", allyBuf, colCyan, colGreen);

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
			? "SPACE / RIGHT: PAGE 2     ESC: FINISH"
			: (pES->page == 1)
			? "LEFT: PAGE 1   SPACE / RIGHT: LEDGER   ESC: FINISH"
			: "LEFT: PAGE 2     SPACE / ESC: FINISH";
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
		if (pES->page > 0)
		{
			pES->page--;
			PlayMenuSound (MENU_SOUND_MOVE);
			ep_render_frame (pES);
		}
	}
	else if (PulsedInputState.menu[KEY_MENU_RIGHT] || PulsedInputState.menu[KEY_MENU_DOWN])
	{
		if (pES->page < 2)
		{
			pES->page++;
			PlayMenuSound (MENU_SOUND_MOVE);
			ep_render_frame (pES);
		}
	}
	else if (PulsedInputState.menu[KEY_MENU_SELECT])
	{
		if (pES->page < 2)
		{
			pES->page++;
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
	/* Interlude IV: Shadow Spire mirage unmasked at Alpha Plumbline (never spoiler-fired early!) */
	else if (!PD5_HAS (PD5_INTERLUDE_4)
			&& PD5_HAS (PD5_SHADOW_SPIRE_SEEN))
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
	/* Interlude II: Siphon Conspiracy uncovered (Dead Relay log, Krag, or Static Cult Jammer) */
	else if (!PD5_HAS (PD5_INTERLUDE_2)
			&& (PD5_HAS (PD5_KRAG_BLACKMAIL)
					|| PD5_HAS (PD5_JAMMER_BROKEN)
					|| PD5_HAS (PD5_JAMMER_DECODED)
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
	else if (enteringHyper && !PD5_HAS (PD5_IN_UNDERSPACE)
			&& GET_GAME_STATE (ARILOU_SPACE_SIDE) <= 1)
	{
		PD20_CheckMidgameSurgeAndMirrorBeats ();
	}
}

