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

#include "../commall.h"
#include "../../pd15_world_depth.h"
#include "../../pd21_barter.h"
#include "resinst.h"
#include "strings.h"

#include "uqm/lua/luacomm.h"
#include "uqm/build.h"
#include "uqm/gameev.h"


static LOCDATA utwig_desc =
{
	UTWIG_CONVERSATION, /* AlienConv */
	NULL, /* init_encounter_func */
	NULL, /* post_encounter_func */
	NULL, /* uninit_encounter_func */
	UTWIG_PMAP_ANIM, /* AlienFrame */
	UTWIG_FONT, /* AlienFont */
	WHITE_COLOR_INIT, /* AlienTextFColor */
	BLACK_COLOR_INIT, /* AlienTextBColor */
	{0, 0}, /* AlienTextBaseline */
	0, /* SIS_TEXT_WIDTH - 16, */ /* AlienTextWidth */
	ALIGN_CENTER, /* AlienTextAlign */
	VALIGN_MIDDLE, /* AlienTextValign */
	UTWIG_COLOR_MAP, /* AlienColorMap */
	UTWIG_MUSIC, /* AlienSong */
	{
		NULL_RESOURCE, /* AlienAltFrame */
		NULL_RESOURCE, /* AlienAltColorMap */
		UTWIG_ULTRON_MUSIC, /* AlienAltSong */
	},
	UTWIG_CONVERSATION_PHRASES, /* PlayerPhrases */
	0, /* NumAnimations (custom Pale Door portrait) */
	{ /* AlienAmbientArray */
		{ 0, 0, ANIM_DISABLED, 0, 0, 0, 0, 0 },
	},
	{ /* AlienTransitionDesc */
		0, /* StartIndex */
		0, /* NumFrames */
		0, /* AnimFlags */
		0, 0, /* FrameRate */
		0, 0, /* RestartRate */
		0, /* BlockMask */
	},
	{ /* AlienTalkDesc */
		1, /* StartIndex */
		3, /* NumFrames */
		0, /* AnimFlags */
		ONE_SECOND / 8, ONE_SECOND / 12, /* FrameRate */
		ONE_SECOND / 10, ONE_SECOND / 12, /* RestartRate */
		0, /* BlockMask */
	},
	NULL, /* AlienNumberSpeech - none */
	/* Filler for loaded resources */
	NULL, NULL, NULL,
	NULL,
	NULL,
};

static void
ExitConversation (RESPONSE_REF R)
{
	setSegue (Segue_peace);

	if (PLAYER_SAID (R, bye_neutral))
		NPCPhrase (GOODBYE_NEUTRAL);
	else if (PLAYER_SAID (R, bye_after_space))
		NPCPhrase (GOODBYE_AFTER_SPACE);
	else if (PLAYER_SAID (R, bye_before_space))
		NPCPhrase (GOODBYE_BEFORE_SPACE);
	else if (PLAYER_SAID (R, bye_allied_homeworld))
		NPCPhrase (GOODBYE_ALLIED_HOMEWORLD);
	else if (PLAYER_SAID (R, bye_bomb))
		NPCPhrase (GOODBYE_BOMB);
	else if (PLAYER_SAID (R, demand_bomb))
	{
		NPCPhrase (GUARDS_FIGHT);

		setSegue (Segue_hostile);
	}
	else if (PLAYER_SAID (R, got_ultron)
			|| PLAYER_SAID (R, hey_wait_got_ultron))
	{
		if (GET_GAME_STATE (GLOBAL_FLAGS_AND_DATA) & (1 << 6))
		{
			NPCPhrase (NO_ULTRON_AT_BOMB);

			SET_GAME_STATE (REFUSED_ULTRON_AT_BOMB, 1);

			SetHomeworldKnown (UTWIG_HOME);
		}
		else
		{
			if (PLAYER_SAID (R, got_ultron))
				NPCPhrase (DONT_WANT_TO_LOOK);
			else
				NPCPhrase (TAUNT_US_BUT_WE_LOOK);
			if (GET_GAME_STATE (ULTRON_CONDITION) < 4)
			{
				switch (GET_GAME_STATE (UTWIG_INFO))
				{
					case 0:
						if (PLAYER_SAID (R, got_ultron))
							NPCPhrase (SICK_TRICK_1);
						else
						{
							NPCPhrase (TRICKED_US_1);

							setSegue (Segue_hostile);
						}
						break;
					case 1:
						if (PLAYER_SAID (R, got_ultron))
							NPCPhrase (SICK_TRICK_2);
						else
						{
							NPCPhrase (TRICKED_US_2);

							setSegue (Segue_hostile);
						}
						break;
				}
				SET_GAME_STATE (UTWIG_INFO, 1);
			}
			else
			{
				NPCPhrase (HAPPY_DAYS);
				PushBackStillness (90);
				if (GET_GAME_STATE (KOHR_AH_FRENZY))
					NPCPhrase (TOO_LATE);
				else
				{
					NPCPhrase (OK_ATTACK_KOHRAH);

					AddEvent (RELATIVE_EVENT, 0, 0, 0, ADVANCE_UTWIG_SUPOX_MISSION);
				}

				SET_GAME_STATE (UTWIG_HAVE_ULTRON, 1);
				SET_GAME_STATE (ULTRON_CONDITION, 5);
				/* Pale Door 5.0 Arc 1: Transfer the Harmonic Core directly to Vanguard! */
				SET_GAME_STATE (UTWIG_BOMB, 1);
				SET_GAME_STATE (UTWIG_BOMB_ON_SHIP, 1);

				SET_GAME_STATE (UTWIG_VISITS, 0);
				SET_GAME_STATE (SUPOX_VISITS, 0);
				SET_GAME_STATE (UTWIG_HOME_VISITS, 0);
				SET_GAME_STATE (SUPOX_HOME_VISITS, 0);
				SET_GAME_STATE (BOMB_VISITS, 0);

				SET_GAME_STATE (SUPOX_INFO, 0);
				SET_GAME_STATE (UTWIG_INFO, 0);
				SET_GAME_STATE (SUPOX_WAR_NEWS, 0);
				SET_GAME_STATE (UTWIG_WAR_NEWS, 0);
				SET_GAME_STATE (SUPOX_HOSTILE, 0);
				SET_GAME_STATE (UTWIG_HOSTILE, 0);

				SetRaceAllied (UTWIG_SHIP, TRUE);
				/* Pale Drift v0.26: Do not auto-ally the Mycelids while Cunning is still trapped
				 * under the Stillness hush -- instead urge the player to carry Bell-Spire's
				 * Harmonic Chord straight to Cunning (570.8 : 460.4) to shatter their frost-veil! */
				if (PD14_IsMycelidFreed ()
						&& (!PD5_HAS (PD5_KRAG_MERC_DEAL) || PD5_HAS (PD5_JAMMER_BROKEN)))
					SetRaceAllied (SUPOX_SHIP, TRUE);
				else if (!PD14_IsMycelidFreed ())
				{
					PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/pd18_sola_cunning.ogg",
							"\nCantor Sola grips the console: 'Now that our Harmonic Core rings true, carry this chord straight to Cunning (570.8 : 460.4)! Our oldest partners -- the Mycelid Chorus -- froze under the Stillness before you arrived. Shatter the frost-veil over their world and bring their green sun back!'");
				}
			}
		}
	}
	else if (PLAYER_SAID (R, can_you_help))
	{
		NPCPhrase (HOW_HELP);
		if (EscortFeasibilityStudy (UTWIG_SHIP) == 0)
			NPCPhrase (DONT_NEED);
		else
		{
			NPCPhrase (HAVE_4_SHIPS);

			AlienTalkSegue ((COUNT)~0);
			AddEscortShips (UTWIG_SHIP, DIF_CASE(4, 4, 2));
			PrepareShip (UTWIG_SHIP);
		}
	}
}

static void AlliedHome (RESPONSE_REF R);
static void NeutralUtwig (RESPONSE_REF R);

/* Pale Drift v0.23 (#7): The Grieving Veshari Elders (Tempted by Silence)
 * Breaks the "everyone says stay loud" monoculture: a weary circle of elders
 * genuinely craves the Stillness's painless hush. Persuade them via the freed
 * Mycelid Chorus / recorded Dimmed-Star Requiems, or respect their quiet choice! */
static void
DoGrievingElders (RESPONSE_REF R)
{
	static UNICODE eld_persuade[128];
	static UNICODE eld_respect[128];
	static UNICODE eld_back[64];
	UNICODE detail[440];
	BOOLEAN hasMemory = (PD14_IsMycelidFreed ()
			|| CheckAlliance (SUPOX_SHIP) == GOOD_GUY
			|| PD13_GetRequiemsRecorded () > 0) ? TRUE : FALSE;

	if (R == (RESPONSE_REF)0x71E5)
	{
		PD13_SetEldersChoice (PD13_ELDERS_PERSUADED);
		DeltaSISGauges (0, 0, 1000);
		if (EscortFeasibilityStudy (UTWIG_SHIP) > 0)
			AddEscortShips (UTWIG_SHIP, 2);
		DrawSISMessage ("VESHARI ELDERS PERSUADED! +1000 RU");
		NPCPhrase (ULTRON_IS_GREAT);
		snprintf (detail, sizeof detail,
				"\nYou broadcast the Mycelid Memory Archive%s across the silent outer spires...\nOne by one, the Grieving Elders lift their quartz masks. 'If the roots remember our dead, we can bear the ache one more cycle.' Bell-Spire stands united -- +1,000 RU & Resonator escorts pledge to %s!",
				PD13_GetRequiemsRecorded () > 0 ? " and your recorded Dimmed-Star Requiems" : "",
				GLOBAL_SIS (ShipName));
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/pd18_elders_persuaded.ogg", detail);
		if (CheckAlliance (UTWIG_SHIP) == GOOD_GUY)
			AlliedHome ((RESPONSE_REF)0);
		else
			NeutralUtwig ((RESPONSE_REF)0);
		return;
	}
	else if (R == (RESPONSE_REF)0x71E6)
	{
		PD13_SetEldersChoice (PD13_ELDERS_RESPECTED);
		DrawSISMessage ("VESHARI ELDERS' HUSH RESPECTED");
		NPCPhrase (ABOUT_US_2);
		snprintf (detail, sizeof detail,
				"\nThe eldest Cantor bows without bitterness. 'Thank you, Captain of %s -- no hero ever asked whether we were tired.'\nHalf of Bell-Spire lowers its chimes into voluntary serenity; their quiet blessing softens your passage through the Drift, shaping Bell-Spire's bittersweet epilogue.",
				GLOBAL_SIS (ShipName));
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/pd18_elders_respected.ogg", detail);
		if (CheckAlliance (UTWIG_SHIP) == GOOD_GUY)
			AlliedHome ((RESPONSE_REF)0);
		else
			NeutralUtwig ((RESPONSE_REF)0);
		return;
	}

	PD13_SET (PD13_ELDERS_MET);
	NPCPhrase (ABOUT_US_2);
	snprintf (detail, sizeof detail,
			"\nCantor Sola drops her voice: 'Not every Veshari wants to keep ringing, Captain. Our Grieving Elders have watched %d frontier star(s) go dark and lost generations to the Stillness. They whisper that painless silence is mercy -- and they want to mute the outer towers forever.'",
			PD5_GetSilenceCount ());
	PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/pd18_elders_dilemma.ogg", detail);

	if (hasMemory)
	{
		snprintf (eld_persuade, sizeof eld_persuade,
				"Play the Mycelid Memory Archive%s -- show the Elders memory is worth the ache!",
				PD13_GetRequiemsRecorded () > 0 ? " & Requiems" : "");
		DoResponsePhrase ((RESPONSE_REF)0x71E5, DoGrievingElders, eld_persuade);
	}
	snprintf (eld_respect, sizeof eld_respect,
			"Respect the Elders' quiet choice -- no one should be forced to keep singing in pain.");
	DoResponsePhrase ((RESPONSE_REF)0x71E6, DoGrievingElders, eld_respect);
	snprintf (eld_back, sizeof eld_back,
			hasMemory ? "I need a moment to think before answering them."
			          : "Seek the Mycelid Chorus or record a Requiem first -- we'll return.");
	DoResponsePhrase ((RESPONSE_REF)0x71E7,
			(CheckAlliance (UTWIG_SHIP) == GOOD_GUY) ? AlliedHome : NeutralUtwig, eld_back);
}

static void
AlliedHome (RESPONSE_REF R)
{
	BYTE NumVisits, News;

	News = GET_GAME_STATE (UTWIG_WAR_NEWS);
	NumVisits = GET_GAME_STATE (UTWIG_SUPOX_MISSION);
	if (PLAYER_SAID (R, how_went_war))
	{
		NPCPhrase (ABOUT_BATTLE);

		News |= (1 << 0);
	}
	else if (PLAYER_SAID (R, how_goes_war))
	{
		if (NumVisits == 1)
		{
			NPCPhrase (FLEET_ON_WAY);

			SET_GAME_STATE (UTWIG_WAR_NEWS, 1);
		}
		else switch (GET_GAME_STATE (UTWIG_WAR_NEWS))
		{
			case 0:
				NPCPhrase (BATTLE_HAPPENS_1);
				News = 1;
				break;
			case 1:
				NPCPhrase (BATTLE_HAPPENS_2);
				News = 2;
				break;
		}

		DISABLE_PHRASE (how_goes_war);
	}
	else if (PLAYER_SAID (R, learn_new_info))
	{
		if (NumVisits < 5)
			NPCPhrase (NO_NEW_INFO);
		else
		{
			NPCPhrase (SAMATRA);

			News |= (1 << 1);
		}

		DISABLE_PHRASE (learn_new_info);
	}
	else if (PLAYER_SAID (R, what_now_homeworld))
	{
		if (NumVisits < 5)
			NPCPhrase (UP_TO_YOU);
		else
			NPCPhrase (HOPE_KILL_EACH_OTHER);

		DISABLE_PHRASE (what_now_homeworld);
	}
	else if (PLAYER_SAID (R, how_is_ultron))
	{
		NPCPhrase (ULTRON_IS_GREAT);

		DISABLE_PHRASE (how_is_ultron);
	}
	else if (R == (RESPONSE_REF)0x7471)
	{
		PD16_SET (PD16_TRAIL1_SOLA);
		DeltaSISGauges (0, 0, 1800);
		DrawSISMessage ("CONCORD BORDER TRUCE RATIFIED (+1800 RU)");
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/trail1_sola_truce.ogg",
				"All four chimes of the Concord of Five Lamps, restored in one breath -- AND Factor Krag's red wax seal on a mutual border truce? For five thousand years we blamed the Syndicate for the Tariff Schism while forgetting the nights our barges sheltered one another from the dark. The Bell-Spire ratifies the Concord Truce! Accept our treasury's gift and our harmonized gratitude -- the border stands at peace.");
	}
	else if (R == (RESPONSE_REF)0x7591)
	{
		PD14_SET (PD20_TWO_BELLS_CHORD);
		PD16_SET_FIELD (PD20_EXILE_SHIFT, PD20_EXILE_MASK, PD20_EXILE_RECONCILED);
		SetRaceAllied (ILWRATH_SHIP, TRUE);
		StartSphereTracking (ILWRATH_SHIP);
		PushBackStillness (85);
		DeltaSISGauges (0, 0, 1500);
		if (EscortFeasibilityStudy (ILWRATH_SHIP) > 0)
			AddEscortShips (ILWRATH_SHIP, 1);
		if (EscortFeasibilityStudy (UTWIG_SHIP) > 0)
			AddEscortShips (UTWIG_SHIP, 1);
		DrawSISMessage ("TWO-BELLS STANDING WAVE! -1 ECHO +1500 RU");
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/sola_two_bells.ogg",
				"Master Vex's split bronze Dampening Clapper... he remembered my midnight quarter-tone after all these years! Listen as we seat his counter-bell beside our restored Tuning Matrix: the downward roar vanishes while the living chord rings twice as pure across TrueSpace! The High Choir and the Silent Exiles are one order again -- our standing wave now dampens your flagship's wake and holds the Western Rim!");
	}
	SET_GAME_STATE (UTWIG_WAR_NEWS, News);

	if (PD16_GET_FIELD (PD20_EXILE_SHIFT, PD20_EXILE_MASK) == PD20_EXILE_CLAPPER
			&& !PD14_HAS (PD20_TWO_BELLS_CHORD))
	{
		static UNICODE pd20_lbl_two_bells[] =
				"Present Exile Master Vex's Dampening Clapper to unite the High Choir and Silent Exiles.";
		DoResponsePhrase ((RESPONSE_REF)0x7591, AlliedHome, pd20_lbl_two_bells);
	}
	if (PD15_IsTrailComplete (1) && !PD16_HAS (PD16_TRAIL1_SOLA))
	{
		static UNICODE pd16_lbl_t1_sola[] =
				"Present the four Concord of Five Lamps logs to Cantor Sola.";
		DoResponsePhrase ((RESPONSE_REF)0x7471, AlliedHome, pd16_lbl_t1_sola);
	}
	if (PD13_GetEldersChoice () == PD13_ELDERS_UNRESOLVED
			&& PD5_GetSilenceCount () >= 1)
	{
		static UNICODE pd13_eld_allied[] =
				"Cantor Sola, why have your Grieving Elders muted the outer bell-towers?";
		DoResponsePhrase ((RESPONSE_REF)0x71E4, DoGrievingElders, pd13_eld_allied);
	}
	if (NumVisits >= 5)
	{
		if (!(News & (1 << 0)))
			Response (how_went_war, AlliedHome);
	}
	else if (PHRASE_ENABLED (how_goes_war)
			&& ((NumVisits == 1 && News == 0)
			|| (NumVisits && News < 2)))
		Response (how_goes_war, AlliedHome);
	if (PHRASE_ENABLED (learn_new_info))
		Response (learn_new_info, AlliedHome);
	if (PHRASE_ENABLED (what_now_homeworld))
		Response (what_now_homeworld, AlliedHome);
	if (PHRASE_ENABLED (how_is_ultron))
		Response (how_is_ultron, AlliedHome);
	if (EXTENDED && ShipsReady (UTWIG_SHIP))
		Response (can_you_help, ExitConversation);
	PD21_OfferBarterMenu (PD21_HUB_SOLA, AlliedHome);
	PD15_OfferGossip (PD15_FAC_UTWIG, AlliedHome);
	Response (bye_allied_homeworld, ExitConversation);
}

static void
BeforeKohrAh (RESPONSE_REF R)
{
	BYTE NumVisits;

	if (PLAYER_SAID (R, whats_up_before_space))
	{
		NumVisits = GET_GAME_STATE (UTWIG_INFO);
		switch (NumVisits++)
		{
			case 0:
				NPCPhrase (GENERAL_INFO_BEFORE_SPACE_1);
				break;
			case 1:
				NPCPhrase (GENERAL_INFO_BEFORE_SPACE_2);
				--NumVisits;
				break;
		}
		SET_GAME_STATE (UTWIG_INFO, NumVisits);

		DISABLE_PHRASE (whats_up_before_space);
	}
	else if (PLAYER_SAID (R, what_now_before_space))
	{
		NPCPhrase (DO_THIS_BEFORE_SPACE);

		DISABLE_PHRASE (what_now_before_space);
	}

	if (PHRASE_ENABLED (whats_up_before_space))
		Response (whats_up_before_space, BeforeKohrAh);
	if (PHRASE_ENABLED (what_now_before_space))
		Response (what_now_before_space, BeforeKohrAh);
	PD15_OfferGossip (PD15_FAC_UTWIG, BeforeKohrAh);
	Response (bye_before_space, ExitConversation);
}

static void
AfterKohrAh (RESPONSE_REF R)
{
	BYTE NumVisits;

	if (PLAYER_SAID (R, whats_up_after_space))
	{
		NumVisits = GET_GAME_STATE (UTWIG_INFO);
		switch (NumVisits++)
		{
			case 0:
				NPCPhrase (GENERAL_INFO_AFTER_SPACE_1);
				break;
			case 1:
				NPCPhrase (GENERAL_INFO_AFTER_SPACE_2);
				--NumVisits;
				break;
		}
		SET_GAME_STATE (UTWIG_INFO, NumVisits);

		DISABLE_PHRASE (whats_up_after_space);
	}
	else if (PLAYER_SAID (R, what_now_after_space))
	{
		NPCPhrase (DO_THIS_AFTER_SPACE);

		DISABLE_PHRASE (what_now_after_space);
	}

	if (PHRASE_ENABLED (whats_up_after_space))
		Response (whats_up_after_space, AfterKohrAh);
	if (PHRASE_ENABLED (what_now_after_space))
		Response (what_now_after_space, AfterKohrAh);
	PD15_OfferGossip (PD15_FAC_UTWIG, AfterKohrAh);
	Response (bye_after_space, ExitConversation);
}

static void
NeutralUtwig (RESPONSE_REF R)
{
	BYTE i, LastStack;
	RESPONSE_REF pStr[4];

	LastStack = 0;
	pStr[0] = pStr[1] = pStr[2] = pStr[3] = 0;
	if (R == (RESPONSE_REF)0x7471)
	{
		PD16_SET (PD16_TRAIL1_SOLA);
		DeltaSISGauges (0, 0, 1800);
		DrawSISMessage ("CONCORD BORDER TRUCE RATIFIED (+1800 RU)");
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/trail1_sola_truce.ogg",
				"All four chimes of the Concord of Five Lamps, restored in one breath -- AND Factor Krag's red wax seal on a mutual border truce? For five thousand years we blamed the Syndicate for the Tariff Schism while forgetting the nights our barges sheltered one another from the dark. The Bell-Spire ratifies the Concord Truce! Accept our treasury's gift and our harmonized gratitude -- the border stands at peace.");
	}
	else if (PLAYER_SAID (R, we_are_vindicator))
	{
		NPCPhrase (WOULD_BE_HAPPY_BUT);

		SET_GAME_STATE (UTWIG_STACK1, 1);
	}
	else if (PLAYER_SAID (R, why_sad))
	{
		NPCPhrase (ULTRON_BROKE);

		SET_GAME_STATE (UTWIG_STACK1, 2);
	}
	else if (PLAYER_SAID (R, what_ultron))
	{
		NPCPhrase (GLORIOUS_ULTRON);

		SET_GAME_STATE (UTWIG_STACK1, 3);
	}
	else if (PLAYER_SAID (R, dont_be_babies))
	{
		NPCPhrase (MOCK_OUR_PAIN);

		setSegue (Segue_hostile);
		SET_GAME_STATE (UTWIG_STACK1, 4);
		SET_GAME_STATE (UTWIG_HOSTILE, 1);
		SET_GAME_STATE (UTWIG_INFO, 0);
		SET_GAME_STATE (UTWIG_HOME_VISITS, 0);
		SET_GAME_STATE (UTWIG_VISITS, 0);
		SET_GAME_STATE (BOMB_VISITS, 0);
		return;
	}
	else if (PLAYER_SAID (R, real_sorry_about_ultron))
	{
		NPCPhrase (APPRECIATE_SYMPATHY);

		SET_GAME_STATE (UTWIG_STACK1, 4);
		return;
	}
	else if (PLAYER_SAID (R, what_about_you_1))
	{
		NPCPhrase (ABOUT_US_1);

		LastStack = 2;
		SET_GAME_STATE (UTWIG_WAR_NEWS, 1);
	}
	else if (PLAYER_SAID (R, what_about_you_2))
	{
		NPCPhrase (ABOUT_US_2);

		LastStack = 2;
		StartSphereTracking (SUPOX_SHIP);
		SET_GAME_STATE (UTWIG_WAR_NEWS, 2);
	}
	else if (PLAYER_SAID (R, what_about_you_3))
	{
		NPCPhrase (ABOUT_US_3);
		
		SET_GAME_STATE (UTWIG_WAR_NEWS, 3);
		SetHomeworldKnown (SUPOX_HOME);
	}
	else if (PLAYER_SAID (R, what_about_urquan_1))
	{
		NPCPhrase (ABOUT_URQUAN_1);

		LastStack = 3;
		SET_GAME_STATE (UTWIG_STACK2, 1);
	}
	else if (R == (RESPONSE_REF)0x71D3)
	{
		UNICODE detail[300];
		PD8_SET (PD11_MIRROR_CLUE_VESHARI);
		DrawSISMessage ("MIRROR CLUE: VESHARI BELL CHORD!");
		NPCPhrase (ABOUT_US_1);
		snprintf (detail, sizeof detail,
				"\nOur highest spire still trembles from a louder twin of your %s that arrived out of phase!\nShe tried to seize our Core by force, cracked our north chime, and fled toward Eta Ephemeris whispering of living stone...",
				GLOBAL_SIS (ShipName));
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/pd18_sola_mirror_clue.ogg", detail);
	}
	else if (PLAYER_SAID (R, what_about_urquan_2))
	{
		NPCPhrase (ABOUT_URQUAN_2);

		SET_GAME_STATE (UTWIG_STACK2, 2);
	}

	if (GET_GAME_STATE (GLOBAL_FLAGS_AND_DATA) & (1 << 7))
	{
		if (PD15_IsTrailComplete (1) && !PD16_HAS (PD16_TRAIL1_SOLA))
		{
			static UNICODE pd16_lbl_t1_sola_n[] =
					"Present the four Concord of Five Lamps logs to Cantor Sola.";
			DoResponsePhrase ((RESPONSE_REF)0x7471, NeutralUtwig, pd16_lbl_t1_sola_n);
		}
		if (!PD8_HAS (PD11_MIRROR_CLUE_VESHARI)
				&& (GET_GAME_STATE (UTWIG_STACK1) >= 1
					|| PD11_GetMirrorClueCount () >= 1))
		{
			static UNICODE pd11_lbl_veshari[] =
					"Cantor Sola, have your Bell-Spire resonators caught any other Precursor-keel harmonics?";
			DoResponsePhrase ((RESPONSE_REF)0x71D3, NeutralUtwig, pd11_lbl_veshari);
		}
		if (PD13_GetEldersChoice () == PD13_ELDERS_UNRESOLVED
				&& PD5_GetSilenceCount () >= 1)
		{
			static UNICODE pd13_eld_neut[] =
					"Cantor Sola, why have your Grieving Elders muted the outer bell-towers?";
			DoResponsePhrase ((RESPONSE_REF)0x71E4, DoGrievingElders, pd13_eld_neut);
		}
	}
	switch (GET_GAME_STATE (UTWIG_STACK1))
	{
		case 0:
			pStr[0] = we_are_vindicator;
			break;
		case 1:
			pStr[0] = why_sad;
			break;
		case 2:
			pStr[0] = what_ultron;
			break;
		case 3:
			pStr[0] = dont_be_babies;
			pStr[1] = real_sorry_about_ultron;
			break;
	}
	switch (GET_GAME_STATE (UTWIG_WAR_NEWS))
	{
		case 0:
			pStr[2] = what_about_you_1;
			break;
		case 1:
			pStr[2] = what_about_you_2;
			break;
		case 2:
			pStr[2] = what_about_you_3;
			break;
	}
	switch (GET_GAME_STATE (UTWIG_STACK2))
	{
		case 0:
			pStr[3] = what_about_urquan_1;
			break;
		case 1:
			pStr[3] = what_about_urquan_2;
			break;
	}

	if (pStr[LastStack])
		Response (pStr[LastStack], NeutralUtwig);
	for (i = 0; i < 4; ++i)
	{
		if (i != LastStack && pStr[i])
			Response (pStr[i], NeutralUtwig);
	}
	if (GET_GAME_STATE (ULTRON_CONDITION))
		Response (got_ultron, ExitConversation);
	PD21_OfferBarterMenu (PD21_HUB_SOLA, NeutralUtwig);
	PD15_OfferGossip (PD15_FAC_UTWIG, NeutralUtwig);
	Response (bye_neutral, ExitConversation);
}

static void
BombWorld (RESPONSE_REF R)
{
	BYTE LastStack;
	RESPONSE_REF pStr[2];

	LastStack = 0;
	pStr[0] = pStr[1] = 0;
	if (PLAYER_SAID (R, why_you_here))
	{
		NPCPhrase (WE_GUARD_BOMB);

		SET_GAME_STATE (BOMB_STACK1, 1);
	}
	else if (PLAYER_SAID (R, what_about_bomb))
	{
		NPCPhrase (ABOUT_BOMB);

		SET_GAME_STATE (BOMB_STACK1, 2);
	}
	else if (PLAYER_SAID (R, give_us_bomb_or_die))
	{
		NPCPhrase (GUARDS_WARN);

		SET_GAME_STATE (BOMB_STACK1, 3);
	}
	else if (PLAYER_SAID (R, demand_bomb))
	{
		NPCPhrase (GUARDS_FIGHT);

		setSegue (Segue_hostile);
		SET_GAME_STATE (UTWIG_HOSTILE, 1);
		SET_GAME_STATE (UTWIG_INFO, 0);
		SET_GAME_STATE (UTWIG_HOME_VISITS, 0);
		SET_GAME_STATE (UTWIG_VISITS, 0);
		SET_GAME_STATE (BOMB_VISITS, 0);
		return;
	}
	else if (PLAYER_SAID (R, may_we_have_bomb))
	{
		NPCPhrase (NO_BOMB);

		LastStack = 1;
		SET_GAME_STATE (BOMB_STACK2, 1);
	}
	else if (PLAYER_SAID (R, please))
	{
		NPCPhrase (SORRY_NO_BOMB);

		SET_GAME_STATE (BOMB_STACK2, 2);
	}
	else if (PLAYER_SAID (R, whats_up_bomb))
	{
		if (GET_GAME_STATE (BOMB_INFO))
			NPCPhrase (GENERAL_INFO_BOMB_2);
		else
		{
			NPCPhrase (GENERAL_INFO_BOMB_1);

			SET_GAME_STATE (BOMB_INFO, 1);
		}

		DISABLE_PHRASE (whats_up_bomb);
	}

	switch (GET_GAME_STATE (BOMB_STACK2))
	{
		case 0:
			pStr[1] = may_we_have_bomb;
			break;
		case 1:
			pStr[1] = please;
			break;
	}
	switch (GET_GAME_STATE (BOMB_STACK1))
	{
		case 0:
			pStr[0] = why_you_here;
			pStr[1] = 0;
			break;
		case 1:
			pStr[0] = what_about_bomb;
			pStr[1] = 0;
			break;
		case 2:
			pStr[0] = give_us_bomb_or_die;
			break;
		case 3:
			pStr[0] = demand_bomb;
			break;
	}

	if (pStr[LastStack])
		Response (pStr[LastStack], BombWorld);
	LastStack ^= 1;
	if (pStr[LastStack])
		Response (pStr[LastStack], BombWorld);

	if (PHRASE_ENABLED (whats_up_bomb) && (GET_GAME_STATE (BOMB_STACK1) > 1))
		Response (whats_up_bomb, BombWorld);

	if (GET_GAME_STATE (ULTRON_CONDITION)
			&& !GET_GAME_STATE (REFUSED_ULTRON_AT_BOMB))
		Response (got_ultron, ExitConversation);

	if (GET_GAME_STATE (BOMB_INFO))
	{
		PD15_OfferGossip (PD15_FAC_UTWIG, BombWorld);
		Response (bye_bomb, ExitConversation);
	}
	else
	{
		Response (bye_neutral, ExitConversation);
	}
}

static void
Intro (void)
{
	BYTE NumVisits;

	if (LOBYTE (GLOBAL (CurrentActivity)) == WON_LAST_BATTLE)
	{
		NPCPhrase (OUT_TAKES);

		setSegue (Segue_peace);
		return;
	}

	if (GET_GAME_STATE (UTWIG_HOSTILE))
	{
		if (GET_GAME_STATE (GLOBAL_FLAGS_AND_DATA) & (1 << 6))
		{
			NumVisits = GET_GAME_STATE (BOMB_VISITS);
			switch (NumVisits++)
			{
				case 0:
					NPCPhrase (HOSTILE_BOMB_HELLO_1);
					break;
				case 1:
					NPCPhrase (HOSTILE_BOMB_HELLO_2);
					--NumVisits;
					break;
			}
			SET_GAME_STATE (BOMB_VISITS, NumVisits);
		}
		else if (GET_GAME_STATE (GLOBAL_FLAGS_AND_DATA) & (1 << 7))
		{
			NumVisits = GET_GAME_STATE (UTWIG_HOME_VISITS);
			switch (NumVisits++)
			{
				case 0:
					NPCPhrase (HOSTILE_HOMEWORLD_HELLO_1);
					break;
				case 1:
					NPCPhrase (HOSTILE_HOMEWORLD_HELLO_2);
					--NumVisits;
					break;
			}
			SET_GAME_STATE (UTWIG_HOME_VISITS, NumVisits);
		}
		else
		{
			NumVisits = GET_GAME_STATE (UTWIG_VISITS);
			switch (NumVisits++)
			{
				case 0:
					NPCPhrase (HOSTILE_SPACE_HELLO_1);
					break;
				case 1:
					NPCPhrase (HOSTILE_SPACE_HELLO_2);
					--NumVisits;
					break;
			}
			SET_GAME_STATE (UTWIG_VISITS, NumVisits);
		}

		if (!GET_GAME_STATE (ULTRON_CONDITION)
				|| (GET_GAME_STATE (GLOBAL_FLAGS_AND_DATA) & (1 << 6)))
		{
			setSegue (Segue_hostile);
		}
		else
		{
			Response (hey_wait_got_ultron, ExitConversation);
		}
	}
	else if (CheckAlliance (UTWIG_SHIP) == GOOD_GUY)
	{
		if (GET_GAME_STATE (GLOBAL_FLAGS_AND_DATA) & (1 << 7))
		{
			NumVisits = GET_GAME_STATE (UTWIG_HOME_VISITS);
			switch (NumVisits++)
			{
				case 0:
					NPCPhrase (ALLIED_HOMEWORLD_HELLO_1);
					break;
				case 1:
					NPCPhrase (ALLIED_HOMEWORLD_HELLO_2);
					break;
				case 2:
					NPCPhrase (ALLIED_HOMEWORLD_HELLO_3);
					break;
				case 3:
					NPCPhrase (ALLIED_HOMEWORLD_HELLO_4);
					--NumVisits;
					break;
			}
			SET_GAME_STATE (UTWIG_HOME_VISITS, NumVisits);

			PD15_AppendReactiveGreeting (PD15_FAC_UTWIG);
			AlliedHome ((RESPONSE_REF)0);
		}
		else
		{
			NumVisits = GET_GAME_STATE (UTWIG_SUPOX_MISSION);
			if (NumVisits == 1)
			{
				NumVisits = GET_GAME_STATE (UTWIG_VISITS);
				switch (NumVisits++)
				{
					case 0:
						NPCPhrase (HELLO_BEFORE_KOHRAH_SPACE_1);
						break;
					case 1:
						NPCPhrase (HELLO_BEFORE_KOHRAH_SPACE_2);
						--NumVisits;
						break;
				}
				SET_GAME_STATE (UTWIG_VISITS, NumVisits);

				PD15_AppendReactiveGreeting (PD15_FAC_UTWIG);
				BeforeKohrAh ((RESPONSE_REF)0);
			}
			else if (NumVisits < 5)
			{
				NumVisits = GET_GAME_STATE (UTWIG_VISITS);
				switch (NumVisits++)
				{
					case 0:
						NPCPhrase (HELLO_DURING_KOHRAH_SPACE_1);
						break;
					case 1:
						NPCPhrase (HELLO_DURING_KOHRAH_SPACE_2);
						--NumVisits;
						break;
				}
				SET_GAME_STATE (UTWIG_VISITS, NumVisits);
			}
			else
			{
				NumVisits = GET_GAME_STATE (UTWIG_VISITS);
				switch (NumVisits++)
				{
					case 0:
						NPCPhrase (HELLO_AFTER_KOHRAH_SPACE_1);
						break;
					case 1:
						NPCPhrase (HELLO_AFTER_KOHRAH_SPACE_2);
						--NumVisits;
						break;
				}
				SET_GAME_STATE (UTWIG_VISITS, NumVisits);

				PD15_AppendReactiveGreeting (PD15_FAC_UTWIG);
				AfterKohrAh ((RESPONSE_REF)0);
			}
		}
	}
	else if (GET_GAME_STATE (GLOBAL_FLAGS_AND_DATA) & (1 << 6))
	{
		NumVisits = GET_GAME_STATE (BOMB_VISITS);
		switch (NumVisits++)
		{
			case 0:
				NPCPhrase (BOMB_WORLD_HELLO_1);
				break;
			case 1:
				NPCPhrase (BOMB_WORLD_HELLO_2);
				--NumVisits;
				break;
		}
		SET_GAME_STATE (BOMB_VISITS, NumVisits);

		PD15_AppendReactiveGreeting (PD15_FAC_UTWIG);
		BombWorld ((RESPONSE_REF)0);
	}
	else
	{
		if (GET_GAME_STATE (GLOBAL_FLAGS_AND_DATA) & (1 << 7))
		{
			NumVisits = GET_GAME_STATE (UTWIG_HOME_VISITS);
			switch (NumVisits++)
			{
				case 0:
					NPCPhrase (NEUTRAL_HOMEWORLD_HELLO_1);
					break;
				case 1:
					NPCPhrase (NEUTRAL_HOMEWORLD_HELLO_2);
					break;
				case 2:
					NPCPhrase (NEUTRAL_HOMEWORLD_HELLO_3);
					break;
				case 3:
					NPCPhrase (NEUTRAL_HOMEWORLD_HELLO_4);
					--NumVisits;
					break;
			}
			SET_GAME_STATE (UTWIG_HOME_VISITS, NumVisits);
		}
		else
		{
			NumVisits = GET_GAME_STATE (UTWIG_VISITS);
			switch (NumVisits++)
			{
				case 0:
					NPCPhrase (NEUTRAL_SPACE_HELLO_1);
					break;
				case 1:
					NPCPhrase (NEUTRAL_SPACE_HELLO_2);
					--NumVisits;
					break;
			}
			SET_GAME_STATE (UTWIG_VISITS, NumVisits);
		}

		PD15_AppendReactiveGreeting (PD15_FAC_UTWIG);
		NeutralUtwig ((RESPONSE_REF)0);
	}
}

static COUNT
uninit_utwig (void)
{
	luaUqm_comm_uninit ();
	return (0);
}

static void
post_utwig_enc (void)
{
	// nothing defined so far
}

LOCDATA*
init_utwig_comm (void)
{
	LOCDATA *retval;

	utwig_desc.init_encounter_func = Intro;
	utwig_desc.post_encounter_func = post_utwig_enc;
	utwig_desc.uninit_encounter_func = uninit_utwig;

	luaUqm_comm_init (NULL, NULL_RESOURCE);
			// Initialise Lua for string interpolation. This will be
			// generalised in the future.

	utwig_desc.AlienTextBaseline.x = TEXT_X_OFFS + (SIS_TEXT_WIDTH >> 1);
	utwig_desc.AlienTextBaseline.y = RES_SCALE (64);
	utwig_desc.AlienTextWidth = SIS_TEXT_WIDTH - RES_SCALE (16);

	// use alternate 'Happy Utwig!' track
	if (GET_GAME_STATE (UTWIG_HAVE_ULTRON))
		altResFlags |= USE_ALT_SONG;


	if (GET_GAME_STATE (UTWIG_HAVE_ULTRON)
			|| LOBYTE (GLOBAL (CurrentActivity)) == WON_LAST_BATTLE)
	{
		setSegue (Segue_peace);
	}
	else
	{
		setSegue (Segue_hostile);
	}
	retval = &utwig_desc;

	return (retval);
}
