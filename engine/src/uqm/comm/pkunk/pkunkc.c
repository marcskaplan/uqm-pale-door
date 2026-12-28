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


static LOCDATA pkunk_desc =
{
	PKUNK_CONVERSATION, /* AlienConv */
	NULL, /* init_encounter_func */
	NULL, /* post_encounter_func */
	NULL, /* uninit_encounter_func */
	PKUNK_PMAP_ANIM, /* AlienFrame */
	PKUNK_FONT, /* AlienFont */
	WHITE_COLOR_INIT, /* AlienTextFColor */
	BLACK_COLOR_INIT, /* AlienTextBColor */
	{0, 0}, /* AlienTextBaseline */
	0, /* SIS_TEXT_WIDTH - 16, */ /* AlienTextWidth */
	ALIGN_CENTER, /* AlienTextAlign */
	VALIGN_TOP, /* AlienTextValign */
	PKUNK_COLOR_MAP, /* AlienColorMap */
	PKUNK_MUSIC, /* AlienSong */
	{
		NULL_RESOURCE, /* AlienAltFrame */
		NULL_RESOURCE, /* AlienAltColorMap */
		NULL_RESOURCE, /* AlienAltSong */
	},
	PKUNK_CONVERSATION_PHRASES, /* PlayerPhrases */
	0, /* NumAnimations (custom 4-frame Archon Vael-Orr Last Precursor portrait) */
	{ /* AlienAmbientArray (ambient animations) */
		{
			0, /* StartIndex */
			0, /* NumFrames */
			0, /* AnimFlags */
			0, 0, /* FrameRate */
			0, 0, /* RestartRate */
			0, /* BlockMask */
		},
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
		ONE_SECOND / 15, 0, /* FrameRate */
		ONE_SECOND / 12, 0, /* RestartRate */
		0, /* BlockMask */
	},
	NULL, /* AlienNumberSpeech - none */
	/* Filler for loaded resources */
	NULL, NULL, NULL,
	NULL,
	NULL,
};

#define GOOD_REASON_1 (1 << 0)
#define GOOD_REASON_2 (1 << 1)
#define BAD_REASON_1 (1 << 2)
#define BAD_REASON_2 (1 << 3)

static void
ExitConversation (RESPONSE_REF R)
{
	setSegue (Segue_peace);

	if (PLAYER_SAID (R, friendly_bye_space))
		NPCPhrase (FRIENDLY_GOODBYE_SPACE);
	else if (PLAYER_SAID (R, neutral_bye_space))
		NPCPhrase (NEUTRAL_GOODBYE_SPACE);
	else if (PLAYER_SAID (R, bye_angry))
		NPCPhrase (GOODBYE_ANGRY);
	else if (PLAYER_SAID (R, bye_friendly))
		NPCPhrase (GOODBYE_FRIENDLY);
	else if (PLAYER_SAID (R, we_here_to_help)
			|| PLAYER_SAID (R, we_need_help))
	{
		if (PLAYER_SAID (R, we_here_to_help))
			NPCPhrase (NEED_HELP);
		else
			NPCPhrase (GIVE_HELP);
		NPCPhrase (ALMOST_ALLIANCE);

		SET_GAME_STATE (PKUNK_MANNER, 3);
		SET_GAME_STATE (PKUNK_VISITS, 0);
		SET_GAME_STATE (PKUNK_HOME_VISITS, 0);
		SET_GAME_STATE (PKUNK_INFO, 0);

		AddEvent (RELATIVE_EVENT, 6, 0, 0, ADVANCE_PKUNK_MISSION);

		if (EscortFeasibilityStudy (PKUNK_SHIP) == 0)
			NPCPhrase (INIT_NO_ROOM);
		else
		{
			NPCPhrase (INIT_SHIP_GIFT);
			AlienTalkSegue ((COUNT)~0);
		    if (AddEscortShips (PKUNK_SHIP, DIF_CASE (4, 4, 2)))
				PrepareShip (PKUNK_SHIP);
		}
	}
	else if (PLAYER_SAID (R, try_to_be_nicer))
	{
		NPCPhrase (CANT_ASK_FOR_MORE);
		NPCPhrase (VISIT_OUR_HOMEWORLD);

		SET_GAME_STATE (PKUNK_MANNER, 3);
		SET_GAME_STATE (PKUNK_VISITS, 0);
		SET_GAME_STATE (PKUNK_HOME_VISITS, 0);
		SET_GAME_STATE (PKUNK_INFO, 0);
	}
	else if (PLAYER_SAID (R, must_conquer)
			|| PLAYER_SAID (R, obey))
	{
		if (PLAYER_SAID (R, obey))
			NPCPhrase (NO_OBEY);
		else
		{
			NPCPhrase (BAD_IDEA);

			SET_GAME_STATE (PKUNK_MANNER, 2);
		}
		setSegue (Segue_hostile);
	}
	else if (PLAYER_SAID (R, die_idiot_fools))
	{
		NPCPhrase (VERY_WELL);

		setSegue (Segue_hostile);
	}
	else if (PLAYER_SAID (R, suit_yourself))
		NPCPhrase (GOODBYE_MIGRATION);
	else
	{
		BYTE ReasonMask;

		ReasonMask = GET_GAME_STATE (PKUNK_REASONS);
		if (PLAYER_SAID (R, good_reason_1))
		{
			NPCPhrase (WE_GO_HOME_1);
			ReasonMask |= GOOD_REASON_1;
			AddEvent (RELATIVE_EVENT, 0, 0, 0, ADVANCE_PKUNK_MISSION);
		}
		else if (PLAYER_SAID (R, good_reason_2))
		{
			NPCPhrase (WE_GO_HOME_2);
			ReasonMask |= GOOD_REASON_2;
			AddEvent (RELATIVE_EVENT, 0, 0, 0, ADVANCE_PKUNK_MISSION);
		}
		else if (PLAYER_SAID (R, bad_reason_1))
		{
			NPCPhrase (NO_GO_HOME_1);
			ReasonMask |= BAD_REASON_1;
		}
		else if (PLAYER_SAID (R, bad_reason_2))
		{
			NPCPhrase (NO_GO_HOME_2);
			ReasonMask |= BAD_REASON_2;
		}
		SET_GAME_STATE (PKUNK_REASONS, ReasonMask);
	}
}

static void PkunkHome (RESPONSE_REF R);

static void
PkunkAngry (RESPONSE_REF R)
{
	if (PLAYER_SAID (R, why_insults))
	{
		NPCPhrase (RELEASE_TENSION);

		DISABLE_PHRASE (why_insults);
	}
	else if (PLAYER_SAID (R, what_about_you))
	{
		NPCPhrase (ABOUT_US);

		DISABLE_PHRASE (what_about_you);
	}
	else if (PLAYER_SAID (R, should_be_friends))
	{
		NPCPhrase (YES_FRIENDS);

		DISABLE_PHRASE (should_be_friends);
	}

	if (PHRASE_ENABLED (should_be_friends))
	{
		Response (should_be_friends, PkunkAngry);
	}
	else
	{
		if (GET_GAME_STATE (GLOBAL_FLAGS_AND_DATA) & (1 << 7))
			Response (try_to_be_nicer, PkunkHome);
		else
			Response (try_to_be_nicer, ExitConversation);
	}
	Response (die_idiot_fools, ExitConversation);
	if (PHRASE_ENABLED (why_insults))
		Response (why_insults, PkunkAngry);
	if (PHRASE_ENABLED (what_about_you))
		Response (what_about_you, PkunkAngry);
	PD15_OfferGossip (PD15_FAC_PKUNK, PkunkAngry);
	Response (bye_angry, ExitConversation);
}

static void
DiscussConquer (RESPONSE_REF R)
{
	if (PLAYER_SAID (R, we_conquer))
	{
		NPCPhrase (WHY_CONQUER);

		DISABLE_PHRASE (we_conquer);
	}
	else if (PLAYER_SAID (R, conquer_because_1))
	{
#if 0
		NPCPhrase (NOT_CONQUER_10);
		NPCPhrase (GLOBAL_ALLIANCE_NAME + name_1);
		NPCPhrase (NOT_CONQUER_11);
		NPCPhrase (GLOBAL_ALLIANCE_NAME + name_1);
		NPCPhrase (NOT_CONQUER_12);
#endif
		NPCPhrase (NOT_CONQUER_1);

		DISABLE_PHRASE (conquer_because_1);
	}
	else if (PLAYER_SAID (R, conquer_because_2))
	{
		NPCPhrase (NOT_CONQUER_2);

		DISABLE_PHRASE (conquer_because_2);
	}

	if (PHRASE_ENABLED (conquer_because_1))
	{
#if 0
		UNICODE buf[ALLIANCE_NAME_BUFSIZE];

		GetAllianceName (buf, name_1);
		construct_response (
				shared_phrase_buf,
				conquer_because_1,
				buf,
				(RESPONSE_REF)-1);
		DoResponsePhrase (conquer_because_1, DiscussConquer, shared_phrase_buf);
#endif
		Response(conquer_because_1, DiscussConquer);
	}
	if (PHRASE_ENABLED (conquer_because_2))
		Response (conquer_because_2, DiscussConquer);
	Response (must_conquer, ExitConversation);
	Response (no_conquest, PkunkHome);
}

static void
OfferAlliance (RESPONSE_REF R)
{
	if (PLAYER_SAID (R, we_are_vindicator))
		NPCPhrase (WHY_YOU_HERE);
	else if (PLAYER_SAID (R, exploring_universe))
	{
		NPCPhrase (SENSE_DEEPER_CONFLICT);

		DISABLE_PHRASE (exploring_universe);
	}
	else if (PLAYER_SAID (R, fun_cruise))
	{
		NPCPhrase (REPRESS);

		DISABLE_PHRASE (fun_cruise);
	}

	Response (we_here_to_help, ExitConversation);
	Response (we_need_help, ExitConversation);
	if (PHRASE_ENABLED (exploring_universe))
		Response (exploring_universe, OfferAlliance);
	if (PHRASE_ENABLED (fun_cruise))
		Response (fun_cruise, OfferAlliance);
}

static void
AboutPkunk (RESPONSE_REF R)
{
	BYTE InfoLeft;

	InfoLeft = FALSE;
	if (PLAYER_SAID (R, what_about_you))
		NPCPhrase (ABOUT_US);
	else if (PLAYER_SAID (R, what_about_history))
	{
		NPCPhrase (ABOUT_HISTORY);

		DISABLE_PHRASE (what_about_history);
	}
	else if (PLAYER_SAID (R, what_about_yehat))
	{
		NPCPhrase (ABOUT_YEHAT);

		DISABLE_PHRASE (what_about_yehat);
	}
	else if (PLAYER_SAID (R, what_about_culture))
	{
		NPCPhrase (ABOUT_CULTURE);

		DISABLE_PHRASE (what_about_culture);
	}
	else if (PLAYER_SAID (R, elaborate_culture))
	{
		NPCPhrase (OK_ELABORATE_CULTURE);

		DISABLE_PHRASE (elaborate_culture);
	}
	else if (PLAYER_SAID (R, what_about_future))
	{
		NPCPhrase (ABOUT_FUTURE);

		DISABLE_PHRASE (what_about_future);
	}

	if (PHRASE_ENABLED (what_about_history))
	{
		Response (what_about_history, AboutPkunk);
		InfoLeft = TRUE;
	}
	else if (PHRASE_ENABLED (what_about_yehat))
	{
		Response (what_about_yehat, AboutPkunk);
		InfoLeft = TRUE;
	}
	if (PHRASE_ENABLED (what_about_culture))
	{
		Response (what_about_culture, AboutPkunk);
		InfoLeft = TRUE;
	}
	else if (PHRASE_ENABLED (elaborate_culture))
	{
		Response (elaborate_culture, AboutPkunk);
		InfoLeft = TRUE;
	}
	if (PHRASE_ENABLED (what_about_future))
	{
		Response (what_about_future, AboutPkunk);
		InfoLeft = TRUE;
	}
	Response (enough_about_you, PkunkHome);

	if (!InfoLeft)
	{
		DISABLE_PHRASE (what_about_you);
	}
}

static void
AboutIlwrath (RESPONSE_REF R)
{
	BYTE InfoLeft;

	InfoLeft = FALSE;
	if (PLAYER_SAID (R, what_about_ilwrath))
		NPCPhrase (ABOUT_ILWRATH);
	else if (PLAYER_SAID (R, why_ilwrath_fight))
	{
		NPCPhrase (ILWRATH_FIGHT_BECAUSE);

		DISABLE_PHRASE (why_ilwrath_fight);
	}
	else if (PLAYER_SAID (R, when_fight_start))
	{
		NPCPhrase (FIGHT_START_WHEN);

		DISABLE_PHRASE (when_fight_start);
	}
	else if (PLAYER_SAID (R, how_goes_fight))
	{
		NPCPhrase (FIGHT_GOES);

		DISABLE_PHRASE (how_goes_fight);
	}
	else if (PLAYER_SAID (R, how_stop_fight))
	{
		NPCPhrase (STOP_FIGHT_LIKE_SO);

		DISABLE_PHRASE (how_stop_fight);
	}

	if (PHRASE_ENABLED (why_ilwrath_fight))
	{
		Response (why_ilwrath_fight, AboutIlwrath);
		InfoLeft = TRUE;
	}
	if (PHRASE_ENABLED (when_fight_start))
	{
		Response (when_fight_start, AboutIlwrath);
		InfoLeft = TRUE;
	}
	if (PHRASE_ENABLED (how_goes_fight))
	{
		Response (how_goes_fight, AboutIlwrath);
		InfoLeft = TRUE;
	}
	if (PHRASE_ENABLED (how_stop_fight))
	{
		Response (how_stop_fight, AboutIlwrath);
		InfoLeft = TRUE;
	}
	Response (enough_ilwrath, PkunkHome);

	if (!InfoLeft)
	{
		DISABLE_PHRASE (what_about_ilwrath);
	}
}

static void
PkunkHome (RESPONSE_REF R)
{
	BYTE NumVisits;

	if (PLAYER_SAID (R, no_conquest))
		NPCPhrase (GOOD_IDEA);
	else if (PLAYER_SAID (R, enough_ilwrath))
		NPCPhrase (OK_ENOUGH_ILWRATH);
	else if (PLAYER_SAID (R, enough_about_you))
		NPCPhrase (OK_ENOUGH_ABOUT_US);
	else if (PLAYER_SAID (R, where_fleet_1)
			|| PLAYER_SAID (R, where_fleet_2)
			|| PLAYER_SAID (R, where_fleet_3))
	{
		SET_GAME_STATE (PKUNK_SWITCH, 1);
		if (!(GET_GAME_STATE (PKUNK_MISSION) & 1))
		{
			NumVisits = GET_GAME_STATE (PKUNK_RETURN);
			switch (NumVisits++)
			{
				case 0:
					NPCPhrase (RETURNING_FROM_YEHAT_1);
					break;
				case 1:
					NPCPhrase (RETURNING_FROM_YEHAT_2);
					--NumVisits;
					break;
			}
			SET_GAME_STATE (PKUNK_RETURN, NumVisits);
		}
		else
		{
			NumVisits = GET_GAME_STATE (PKUNK_MIGRATE);
			switch (NumVisits++)
			{
				case 0:
					NPCPhrase (MIGRATING_HOMEWORLD_1);
					break;
				case 1:
					NPCPhrase (MIGRATING_HOMEWORLD_2);
					break;
				case 2:
					NPCPhrase (MIGRATING_HOMEWORLD_3);
					--NumVisits;
					break;
			}
			SET_GAME_STATE (PKUNK_MIGRATE, NumVisits);
		}

		NumVisits = GET_GAME_STATE (PKUNK_FLEET) + 1;
		SET_GAME_STATE (PKUNK_FLEET, NumVisits);

		DISABLE_PHRASE (where_fleet_1);
	}
	else if (PLAYER_SAID (R, am_worried_1)
			|| PLAYER_SAID (R, am_worried_2)
			|| PLAYER_SAID (R, am_worried_3))
	{
		NumVisits = GET_GAME_STATE (PKUNK_WORRY);
		switch (NumVisits++)
		{
			case 0:
				NPCPhrase (DONT_WORRY_1);
				break;
			case 1:
				NPCPhrase (DONT_WORRY_2);
				break;
			case 2:
				NPCPhrase (DONT_WORRY_3);
				--NumVisits;
				break;
		}
		SET_GAME_STATE (PKUNK_WORRY, NumVisits);

		DISABLE_PHRASE (am_worried_1);
	}
	else if (PLAYER_SAID (R, try_to_be_nicer))
	{
		NPCPhrase (CANT_ASK_FOR_MORE);
		if (!GET_GAME_STATE (CLEAR_SPINDLE))
		{
			NPCPhrase (GIVE_SPINDLE);

			SET_GAME_STATE (CLEAR_SPINDLE, 1);
			SET_GAME_STATE (CLEAR_SPINDLE_ON_SHIP, 1);
		}
		NPCPhrase (CAN_BE_FRIENDS);
		SetHomeworldKnown (PKUNK_HOME);

		SET_GAME_STATE (PKUNK_MANNER, 3);
		SET_GAME_STATE (PKUNK_VISITS, 0);
		SET_GAME_STATE (PKUNK_HOME_VISITS, 0);
	}
	else if (PLAYER_SAID (R, what_about_ilwrath))
	{
		NPCPhrase (ABOUT_ILWRATH /* ILWRATH_GONE */);

		DISABLE_PHRASE (what_about_ilwrath);
	}

	if (PHRASE_ENABLED (we_conquer) && GET_GAME_STATE (PKUNK_MANNER) == 0)
	{
		Response (we_conquer, DiscussConquer);
	}
	if (GET_GAME_STATE (PKUNK_ON_THE_MOVE))
	{
		if (PHRASE_ENABLED (where_fleet_1) && !GET_GAME_STATE (PKUNK_SWITCH))
		{
			switch (GET_GAME_STATE (PKUNK_FLEET))
			{
				case 0:
					Response (where_fleet_1, PkunkHome);
					break;
				case 1:
					Response (where_fleet_2, PkunkHome);
					break;
				case 2:
					Response (where_fleet_3, PkunkHome);
					break;
			}
		}
		else if (!PHRASE_ENABLED (where_fleet_1)
				&& PHRASE_ENABLED (am_worried_1)
				&& (GET_GAME_STATE (PKUNK_MISSION) & 1))
		{
			switch (GET_GAME_STATE (PKUNK_WORRY))
			{
				case 0:
					Response (am_worried_1, PkunkHome);
					break;
				case 1:
					Response (am_worried_2, PkunkHome);
					break;
				case 2:
					Response (am_worried_3, PkunkHome);
					break;
			}
		}
	}
	if (!GET_GAME_STATE (PKUNK_SHIP_MONTH))
	{
		Response (we_are_vindicator, OfferAlliance);
	}
	if (PHRASE_ENABLED (what_about_you))
	{
		Response (what_about_you, AboutPkunk);
	}
	if (PHRASE_ENABLED (what_about_ilwrath))
	{
		if (!GET_GAME_STATE (ILWRATH_DECEIVED))
		{
			Response (what_about_ilwrath, AboutIlwrath);
		}
		else
		{
			Response (what_about_ilwrath, PkunkHome);
		}
	}
	PD15_OfferGossip (PD15_FAC_PKUNK, PkunkHome);
	Response (bye_friendly, ExitConversation);
}

static void
PkunkFriendlySpace (RESPONSE_REF R)
{
	BYTE NumVisits;

	if (PLAYER_SAID (R, whats_up_space))
	{
		if (ShipsReady (PKUNK_SHIP) && GET_GAME_STATE (PKUNK_MANNER) == 3)
			NPCPhrase (SHIPS_AT_HOME);
		else
		{
			NumVisits = GET_GAME_STATE (PKUNK_INFO);
			switch (NumVisits++)
			{
				case 0:
					NPCPhrase (GENERAL_INFO_SPACE_1);
					break;
				case 1:
					NPCPhrase (GENERAL_INFO_SPACE_2);
					break;
				case 2:
					NPCPhrase (GENERAL_INFO_SPACE_3);
					break;
				case 3:
					NPCPhrase (GENERAL_INFO_SPACE_4);
					break;
				case 4:
					NPCPhrase (GENERAL_INFO_SPACE_5);
					break;
				case 5:
					NPCPhrase (GENERAL_INFO_SPACE_6);
					break;
				case 6:
					NPCPhrase (GENERAL_INFO_SPACE_7);
					break;
				case 7:
					NPCPhrase (GENERAL_INFO_SPACE_8);
					--NumVisits;
					break;
			}
			SET_GAME_STATE (PKUNK_INFO, NumVisits);
		}

		DISABLE_PHRASE (whats_up_space);
	}
	else if (PLAYER_SAID (R, how_goes_war))
	{
		NumVisits = GET_GAME_STATE (PKUNK_WAR);
		switch (NumVisits++)
		{
			case 0:
				NPCPhrase (WAR_GOES_1);
				SET_GAME_STATE (KNOW_URQUAN_STORY, 1);
				SET_GAME_STATE (KNOW_KOHR_AH_STORY, 1);
				break;
			case 1:
				NPCPhrase (WAR_GOES_2);
				break;
			case 2:
				NPCPhrase (WAR_GOES_3);
				break;
			case 3:
				NPCPhrase (WAR_GOES_4);
				SET_GAME_STATE (PKUNK_DONE_WAR, 1);
				--NumVisits;
				break;
		}
		SET_GAME_STATE (PKUNK_WAR, NumVisits);

		DISABLE_PHRASE (how_goes_war);
	}
	else if (PLAYER_SAID (R, tell_my_fortune))
	{
		NumVisits = GET_GAME_STATE (PKUNK_FORTUNE);
		switch (NumVisits++)
		{
			case 0:
				NPCPhrase (FORTUNE_IS_1);
				break;
			case 1:
				NPCPhrase (FORTUNE_IS_2);
				break;
			case 2:
				NPCPhrase (FORTUNE_IS_3);
				break;
			case 3:
				NPCPhrase (FORTUNE_IS_4);
				break;
			case 4:
				NPCPhrase (FORTUNE_IS_5);
				break;
			case 5:
				NPCPhrase (FORTUNE_IS_6);
				break;
			case 6:
				NPCPhrase (FORTUNE_IS_7);
				break;
			case 7:
				NPCPhrase (FORTUNE_IS_8);
				--NumVisits;
				break;
		}
		SET_GAME_STATE (PKUNK_FORTUNE, NumVisits);

		DISABLE_PHRASE (tell_my_fortune);
	}

	if (PHRASE_ENABLED (whats_up_space))
		Response (whats_up_space, PkunkFriendlySpace);
	if (!GET_GAME_STATE (PKUNK_DONE_WAR) && PHRASE_ENABLED (how_goes_war))
		Response (how_goes_war, PkunkFriendlySpace);
	if (PHRASE_ENABLED (tell_my_fortune))
		Response (tell_my_fortune, PkunkFriendlySpace);
	PD15_OfferGossip (PD15_FAC_PKUNK, PkunkFriendlySpace);
	Response (friendly_bye_space, ExitConversation);
}

static void
PkunkNeutralSpace (RESPONSE_REF R)
{
	BYTE NumVisits;

	if (PLAYER_SAID (R, form_alliance))
	{
		NPCPhrase (GO_TO_HOMEWORLD);
		SetHomeworldKnown (PKUNK_HOME);

		DISABLE_PHRASE (form_alliance);
	}
	else if (PLAYER_SAID (R, can_you_help))
	{
		NPCPhrase (GO_TO_HOMEWORLD_AGAIN);
		SetHomeworldKnown (PKUNK_HOME);

		DISABLE_PHRASE (can_you_help);
	}
	else if (PLAYER_SAID (R, hostile_greeting))
	{
		NPCPhrase (DONT_BE_HOSTILE);

		DISABLE_PHRASE (hostile_greeting);
	}
	else if (PLAYER_SAID (R, whats_up_neutral))
	{
		NumVisits = GET_GAME_STATE (PKUNK_INFO);
		switch (NumVisits++)
		{
			case 0:
				NPCPhrase (GENERAL_INFO_SPACE_1);
				break;
			case 1:
				NPCPhrase (GENERAL_INFO_SPACE_2);
				break;
			case 2:
				NPCPhrase (GENERAL_INFO_SPACE_6 /* was 3 */);
				break;
			case 3:
				NPCPhrase (GENERAL_INFO_SPACE_7 /* was 4 */);
				--NumVisits;
				break;
		}
		SET_GAME_STATE (PKUNK_INFO, NumVisits);

		DISABLE_PHRASE (whats_up_neutral);
	}

	if (PHRASE_ENABLED (form_alliance))
		Response (form_alliance, PkunkNeutralSpace);
	else if (PHRASE_ENABLED (can_you_help))
		Response (can_you_help, PkunkNeutralSpace);
	if (PHRASE_ENABLED (hostile_greeting))
		Response (hostile_greeting, PkunkNeutralSpace);
	else
	{
		Response (obey, ExitConversation);
	}
	if (PHRASE_ENABLED (whats_up_neutral))
		Response (whats_up_neutral, PkunkNeutralSpace);
	PD15_OfferGossip (PD15_FAC_PKUNK, PkunkNeutralSpace);
	Response (neutral_bye_space, ExitConversation);
}

static void
PkunkMigrate (RESPONSE_REF R)
{
	BYTE ReasonMask;
	(void) R;  // ignored

	ReasonMask = GET_GAME_STATE (PKUNK_REASONS);
	if (!(ReasonMask & GOOD_REASON_1))
		Response (good_reason_1, ExitConversation);
	if (!(ReasonMask & BAD_REASON_1))
		Response (bad_reason_1, ExitConversation);
	if (!(ReasonMask & GOOD_REASON_2))
		Response (good_reason_2, ExitConversation);
	if (!(ReasonMask & BAD_REASON_2))
		Response (bad_reason_2, ExitConversation);
	Response (suit_yourself, ExitConversation);
}

static void
PrecursorExit (RESPONSE_REF R)
{
	(void) R;
	NPCPhrase (GOODBYE_FRIENDLY);
	setSegue (Segue_peace);
}

#define PD16_R_VAELORR_REFL_OPEN   ((RESPONSE_REF)0x7450)
#define PD16_R_VAELORR_REFL_RAIN   ((RESPONSE_REF)0x7451)
#define PD16_R_VAELORR_REFL_MUSIC  ((RESPONSE_REF)0x7452)
#define PD16_R_VAELORR_REFL_COUR   ((RESPONSE_REF)0x7453)
#define PD16_R_VAELORR_CHORD_OPEN  ((RESPONSE_REF)0x7455)
#define PD16_R_VAELORR_CHORD_REM   ((RESPONSE_REF)0x7456)
#define PD16_R_VAELORR_CHORD_APOL  ((RESPONSE_REF)0x7457)
#define PD16_R_VAELORR_CHORD_PROM  ((RESPONSE_REF)0x7458)
#define PD16_R_VAELORR_TRAIL2      ((RESPONSE_REF)0x7459)
#define PD16_R_VAELORR_TRAIL4      ((RESPONSE_REF)0x745A)
#define PD16_R_VAELORR_SUB_BACK    ((RESPONSE_REF)0x745F)

static void PrecursorDialogue (RESPONSE_REF R);

static void
PrecursorReflections (RESPONSE_REF R)
{
	static char lblRain[] = "Tell him about the warm emerald rain on Cunning's thawed moss-terraces.";
	static char lblMusic[] = "Tell him how Veshari bells, Mycelid rhymes, and Spathi songs answer each other.";
	static char lblCour[] = "Tell him about ordinary crews sharing fuel and keeping small lamps lit in the dark.";
	static char lblBack[] = "Return to the Amber Sanctuary.";

	if (R == PD16_R_VAELORR_SUB_BACK)
	{
		PrecursorDialogue (R);
		return;
	}
	if (R == PD16_R_VAELORR_REFL_RAIN)
	{
		PD16_SET_FIELD (PD16_VAELORR_REFL_SHIFT, PD16_VAELORR_REFL_MASK, 1);
		DrawSISMessage ("VAEL-ORR: MEMORY OF RAIN");
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/vaelorr_refl_rain.ogg",
				"Warm emerald rain drumming across Cunning's thawed moss-terraces? Oh, Captain -- I had almost forgotten the smell of wet soil after frost breaks! Even the amber walls around this sanctuary seemed to lean closer to hear that. Thank you for bringing weather down into the dark.");
	}
	else if (R == PD16_R_VAELORR_REFL_MUSIC)
	{
		PD16_SET_FIELD (PD16_VAELORR_REFL_SHIFT, PD16_VAELORR_REFL_MASK, 2);
		DrawSISMessage ("VAEL-ORR: FRONTIER MUSIC");
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/vaelorr_refl_music.ogg",
				"Veshari bronze bells answering Mycelid rhymes while Spathi scouts hum nervous marching songs? Haha! Then the Stillness has already lost its dearest argument. No cold quiet can erase a frontier that refuses to stop singing in four different keys at once.");
	}
	else if (R == PD16_R_VAELORR_REFL_COUR)
	{
		PD16_SET_FIELD (PD16_VAELORR_REFL_SHIFT, PD16_VAELORR_REFL_MASK, 3);
		DrawSISMessage ("VAEL-ORR: ORDINARY COURAGE");
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/vaelorr_refl_courage.ogg",
				"Ordinary crews patching cracked hulls with salvaged wire, sharing fuel with strangers, and keeping small lamps lit in dimmed space? That is braver than anything our High Council ever carved into marble. Survey Corps 7 would have stood and applauded every soul in this Drift.");
	}
	else
	{
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/vaelorr_refl_open.ogg",
				"Before we weigh ancient locks and hinges, tell me one small, ordinary thing from the bright side of the Pale Door, Captain. Quarter of a million years in amber makes a watchman hungry for living news.");
	}

	if (PD14_IsMycelidFreed ())
		DoResponsePhrase (PD16_R_VAELORR_REFL_RAIN, PrecursorReflections, lblRain);
	DoResponsePhrase (PD16_R_VAELORR_REFL_MUSIC, PrecursorReflections, lblMusic);
	DoResponsePhrase (PD16_R_VAELORR_REFL_COUR, PrecursorReflections, lblCour);
	DoResponsePhrase (PD16_R_VAELORR_SUB_BACK, PrecursorReflections, lblBack);
}

static void
PrecursorChordMenu (RESPONSE_REF R)
{
	static char lblRem[] = "Bind a Chord of Remembrance -- so no dimmed star or lost crew is forgotten.";
	static char lblApol[] = "Bind an honest Chord of Apology -- admitting the vault was dug too deep.";
	static char lblProm[] = "Bind a Quiet Promise -- that the living will tend the lamps and listen.";
	static char lblBack[] = "Return to the Amber Sanctuary.";

	if (R == PD16_R_VAELORR_SUB_BACK)
	{
		PrecursorDialogue (R);
		return;
	}
	if (R == PD16_R_VAELORR_CHORD_REM)
	{
		PD16_SET_FIELD (PD16_VAELORR_CHORD_SHIFT, PD16_VAELORR_CHORD_MASK, 1);
		DrawSISMessage ("STILLNESS CHORD: REMEMBRANCE");
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/vaelorr_chord_rem.ogg",
				"A Chord of Remembrance -- every dimmed star, every lost skiff in the amber dark, and every song carried home braided into the lock so nothing is ever erased again. I will hold that harmony beside your keel when you reach the True Threshold Heart.");
	}
	else if (R == PD16_R_VAELORR_CHORD_APOL)
	{
		PD16_SET_FIELD (PD16_VAELORR_CHORD_SHIFT, PD16_VAELORR_CHORD_MASK, 2);
		DrawSISMessage ("STILLNESS CHORD: HONEST APOLOGY");
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/vaelorr_chord_apol.ogg",
				"An honest Chord of Apology -- admitting without pride that our builders dug too deep and left younger peoples to mend the roof. Truth rings cleaner through bronze than boasting ever did. I will sing that confession with you at the Heart.");
	}
	else if (R == PD16_R_VAELORR_CHORD_PROM)
	{
		PD16_SET_FIELD (PD16_VAELORR_CHORD_SHIFT, PD16_VAELORR_CHORD_MASK, 3);
		DrawSISMessage ("STILLNESS CHORD: QUIET PROMISE");
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/vaelorr_chord_prom.ogg",
				"A Quiet Promise -- not a grand monument, just a steady vow that the living will tend the lamps and listen before they drill. My engineer Orin would have loved that note most of all. Our hinge is tuned, Captain.");
	}
	else
	{
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/vaelorr_chord_open.ogg",
				"When we re-seat the hinge at the True Threshold Heart, our two Precursor keels must sing one shared chord into the lock. What final note shall we bind into the Pale Door forever, Captain?");
	}

	DoResponsePhrase (PD16_R_VAELORR_CHORD_REM, PrecursorChordMenu, lblRem);
	DoResponsePhrase (PD16_R_VAELORR_CHORD_APOL, PrecursorChordMenu, lblApol);
	DoResponsePhrase (PD16_R_VAELORR_CHORD_PROM, PrecursorChordMenu, lblProm);
	DoResponsePhrase (PD16_R_VAELORR_SUB_BACK, PrecursorChordMenu, lblBack);
}

static void
PrecursorDialogue (RESPONSE_REF R)
{
	static char lblRefl[] = "Share an ordinary memory from the bright side of the Pale Door...";
	static char lblChord[] = "Shape the final Stillness Chord we will sing at the Heart...";
	static char lblTrail2[] = "I found four tea-stained notebooks signed by Field Engineer Orin.";
	static char lblTrail4[] = "Entrust the Hollowed child's four folded letters to Archon Vael-Orr.";

	if (PLAYER_SAID (R, what_about_history))
	{
		NPCPhrase (ABOUT_HISTORY);
		DISABLE_PHRASE (what_about_history);
	}
	else if (PLAYER_SAID (R, we_are_vindicator))
	{
		NPCPhrase (WHY_YOU_HERE);
		DISABLE_PHRASE (we_are_vindicator);
	}
	else if (PLAYER_SAID (R, what_about_culture))
	{
		NPCPhrase (ABOUT_CULTURE);
		DISABLE_PHRASE (what_about_culture);
	}
	else if (PLAYER_SAID (R, elaborate_culture))
	{
		NPCPhrase (OK_ELABORATE_CULTURE);
		DISABLE_PHRASE (elaborate_culture);
	}
	else if (PLAYER_SAID (R, what_about_future))
	{
		UNICODE detail[384];
		NPCPhrase (ABOUT_FUTURE);
		snprintf (detail, sizeof detail,
				"\nThe Accord's threads -- Taalo Stone: %s | Ur-Quan Peace: %s | Mirror Wingman: %s.",
				PD8_HAS (PD11_TAALO_MET) ? "ATTUNED" : "UNFOUND",
				PD8_HAS (PD11_TAALO_URQUAN_HEALED) ? "REUNITED" : "STILL IN PENANCE",
				PD8_HAS (PD11_MIRROR_ALLIED) ? "SYNCHRONIZED" : "UNRESOLVED");
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/pd18_vaelorr_threads.ogg", detail);
		DISABLE_PHRASE (what_about_future);
	}
	else if (PLAYER_SAID (R, we_here_to_help))
	{
		NPCPhrase (NEED_HELP);
		DISABLE_PHRASE (we_here_to_help);
	}
	else if (PLAYER_SAID (R, we_need_help))
	{
		NPCPhrase (GIVE_HELP);
		DISABLE_PHRASE (we_need_help);
	}
	else if (R == PD16_R_VAELORR_TRAIL2)
	{
		PD16_SET (PD16_TRAIL2_VAELORR);
		DeltaSISGauges (0, 0, 2500);
		DrawSISMessage ("ORIN'S DIARIES DELIVERED (+2500 RU)");
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/vaelorr_trail2_orin.ogg",
				"Wait -- those four logs are Field Engineer Orin's hand! My stubborn, tea-stained chief surveyor hid his diaries across four rim worlds before we stepped down into the amber. He really wrote that he bet me a copper kettle somebody would come knocking... Please, accept the refined lattice from my survey vault. You just brought my oldest friend's voice back across quarter of a million years.");
	}
	else if (R == PD16_R_VAELORR_TRAIL4)
	{
		PD16_SET (PD16_TRAIL4_DELIVERED);
		PD13_SET (PD13_TRAIL4_TO_VAELORR);
		DeltaSISGauges (0, 0, 1800);
		DrawSISMessage ("HOLLOWED LETTERS KEPT (+1800 RU, -1 ECHO)");
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/vaelorr_trail4_child.ogg",
				"Four folded letters from a child who kept whispering bedtime stories to a dimmed sun so the frost would not take her little brother's name... Lay them right here on my golden astrolabe. If I walk back beneath bright stars, I will read those pages aloud to every sky we pass. Let my vault's amber calm quiet your hull.");
	}

	if (PD15_IsTrailComplete (2) && !PD16_HAS (PD16_TRAIL2_VAELORR))
		DoResponsePhrase (PD16_R_VAELORR_TRAIL2, PrecursorDialogue, lblTrail2);
	if (PD15_IsTrailComplete (4) && !PD16_HAS (PD16_TRAIL4_DELIVERED))
		DoResponsePhrase (PD16_R_VAELORR_TRAIL4, PrecursorDialogue, lblTrail4);
	DoResponsePhrase (PD16_R_VAELORR_REFL_OPEN, PrecursorReflections, lblRefl);
	DoResponsePhrase (PD16_R_VAELORR_CHORD_OPEN, PrecursorChordMenu, lblChord);

	if (PHRASE_ENABLED (what_about_history))
		Response (what_about_history, PrecursorDialogue);
	if (PHRASE_ENABLED (we_are_vindicator))
		Response (we_are_vindicator, PrecursorDialogue);
	if (PHRASE_ENABLED (what_about_culture))
		Response (what_about_culture, PrecursorDialogue);
	else if (PHRASE_ENABLED (elaborate_culture))
		Response (elaborate_culture, PrecursorDialogue);
	if (PHRASE_ENABLED (what_about_future))
		Response (what_about_future, PrecursorDialogue);
	if (PHRASE_ENABLED (we_here_to_help) && PD8_HAS (PD11_MIRROR_ALLIED))
		Response (we_here_to_help, PrecursorDialogue);
	if (PHRASE_ENABLED (we_need_help))
		Response (we_need_help, PrecursorDialogue);
	PD21_OfferBarterMenu (PD21_HUB_VAELORR, PrecursorDialogue);
	PD15_OfferGossip (PD15_FAC_PKUNK, PrecursorDialogue);
	Response (bye_friendly, PrecursorExit);
}

static void
Intro (void)
{
	/* Pale Drift v0.28: Archon Vael-Orr — The Last Living Precursor inside Under-Space!
	 * Balanced survival stabilizer (+25% emergency fuel, +15 crew, +1500 RU) so the final
	 * push into the True Threshold Heart keeps genuine Under-Space survival tension. */
	BYTE visits = GET_GAME_STATE (PKUNK_HOME_VISITS);
	if (visits < 7)
		SET_GAME_STATE (PKUNK_HOME_VISITS, visits + 1);
	if (!PD8_HAS (PD11_PRECURSOR_MET))
	{
		COUNT maxCrew = GetCrewPodCapacity ();
		DWORD maxFuel = GetFuelTankCapacity ();
		COUNT crewRoom = (maxCrew > GLOBAL_SIS (CrewEnlisted))
				? (COUNT)(maxCrew - GLOBAL_SIS (CrewEnlisted)) : 0;
		DWORD fuelRoom = (maxFuel > GLOBAL_SIS (FuelOnBoard))
				? (DWORD)(maxFuel - GLOBAL_SIS (FuelOnBoard)) : 0;
		SIZE crewAdd = (SIZE)(crewRoom < 15 ? crewRoom : 15);
		DWORD quarterFuel = maxFuel / 4;
		SIZE fuelAdd = (SIZE)(fuelRoom < quarterFuel ? fuelRoom : quarterFuel);
		PD8_SET (PD11_PRECURSOR_MET);
		DeltaSISGauges (crewAdd, fuelAdd, 1500);
		DrawSISMessage ("ARCHON SEAL GRANTED! +25% FUEL");
		NPCPhrase (NEUTRAL_HOMEWORLD_HELLO_1);
	}
	else
	{
		switch (visits & 3)
		{
			case 0: NPCPhrase (FRIENDLY_HOMEWORLD_HELLO_1); break;
			case 1: NPCPhrase (FRIENDLY_HOMEWORLD_HELLO_2); break;
			case 2: NPCPhrase (FRIENDLY_HOMEWORLD_HELLO_3); break;
			default: NPCPhrase (FRIENDLY_HOMEWORLD_HELLO_4); break;
		}
	}

	PD15_AppendReactiveGreeting (PD15_FAC_PKUNK);
	if (!PD8_HAS (PD11_MIRROR_ALLIED))
	{
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/pd19_vaelorr_mirror_hint.ogg",
				"\nOne gentle warning before you approach the True Heart, Captain: my amber astrolabe still feels a phase-locked echo of your own keel circling Alpha Plumbline up in TrueSpace. Until you reconcile with that reflection above the hinge, no living hand can take my Anchor watch for the Precursor Accord.");
	}
	PrecursorDialogue ((RESPONSE_REF)0);
}

// Called after combat or communications
static COUNT
uninit_pkunk (void)
{
	luaUqm_comm_uninit ();
	return (0);
}

static void
post_pkunk_enc (void)
{
	// Pale Drift 11.0: Archon Vael-Orr Sanctuary is always peaceful
}

LOCDATA*
init_pkunk_comm (void)
{
	LOCDATA *retval;

	pkunk_desc.init_encounter_func = Intro;
	pkunk_desc.post_encounter_func = post_pkunk_enc;
	pkunk_desc.uninit_encounter_func = uninit_pkunk;

	luaUqm_comm_init (NULL, NULL_RESOURCE);

	pkunk_desc.AlienTextBaseline.x = TEXT_X_OFFS + (SIS_TEXT_WIDTH >> 1);
	pkunk_desc.AlienTextBaseline.y = 0;
	pkunk_desc.AlienTextWidth = SIS_TEXT_WIDTH - RES_SCALE (16);

	setSegue (Segue_peace);
	retval = &pkunk_desc;

	return (retval);
}


