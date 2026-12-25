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
#include "resinst.h"
#include "strings.h"

#include "uqm/lua/luacomm.h"
#include "uqm/build.h"


static LOCDATA supox_desc =
{
	SUPOX_CONVERSATION, /* AlienConv */
	NULL, /* init_encounter_func */
	NULL, /* post_encounter_func */
	NULL, /* uninit_encounter_func */
	SUPOX_PMAP_ANIM, /* AlienFrame */
	SUPOX_FONT, /* AlienFont */
	WHITE_COLOR_INIT, /* AlienTextFColor */
	BLACK_COLOR_INIT, /* AlienTextBColor */
	{0, 0}, /* AlienTextBaseline */
	0, /* SIS_TEXT_WIDTH - 16, */ /* AlienTextWidth */
	ALIGN_CENTER, /* AlienTextAlign */
	VALIGN_TOP, /* AlienTextValign */
	SUPOX_COLOR_MAP, /* AlienColorMap */
	SUPOX_MUSIC, /* AlienSong */
	{
		NULL_RESOURCE, /* AlienAltFrame */
		NULL_RESOURCE, /* AlienAltColorMap */
		NULL_RESOURCE, /* AlienAltSong */
	},
	SUPOX_CONVERSATION_PHRASES, /* PlayerPhrases */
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
	else if (PLAYER_SAID (R, what_do_i_do_now))
		NPCPhrase (FIX_IT);
	else if (PLAYER_SAID (R, thanks_now_we_eat_you))
	{
		NPCPhrase (HIDEOUS_MONSTERS);

		SET_GAME_STATE (SUPOX_HOSTILE, 1);
		SET_GAME_STATE (SUPOX_HOME_VISITS, 0);
		SET_GAME_STATE (SUPOX_VISITS, 0);
	}
	else if (PLAYER_SAID (R, bye_after_space))
		NPCPhrase (GOODBYE_AFTER_SPACE);
	else if (PLAYER_SAID (R, bye_before_space))
		NPCPhrase (GOODBYE_BEFORE_SPACE);
	else if (PLAYER_SAID (R, bye_allied_homeworld))
		NPCPhrase (GOODBYE_ALLIED_HOMEWORLD);
	else if (PLAYER_SAID (R, can_you_help))
	{
		NPCPhrase (HOW_HELP);
		if (EscortFeasibilityStudy (SUPOX_SHIP) == 0)
			NPCPhrase (DONT_NEED);
		else
		{
			NPCPhrase (HAVE_4_SHIPS);

			AlienTalkSegue ((COUNT)~0);
			AddEscortShips (SUPOX_SHIP, DIF_CASE(4, 4, 2));
			PrepareShip (SUPOX_SHIP);
		}
	}
}

static void AlliedHome (RESPONSE_REF R);

static void
AlliedHome (RESPONSE_REF R)
{
	BYTE NumVisits, News;

	News = GET_GAME_STATE (SUPOX_WAR_NEWS);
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

			SET_GAME_STATE (SUPOX_WAR_NEWS, 1);
		}
		else switch (GET_GAME_STATE (SUPOX_WAR_NEWS))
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
	else if (R == (RESPONSE_REF)0x71E1)
	{
		int n = PD13_DeliverRequiemsToChorus ();
		int tot = PD13_GetRequiemsDelivered ();
		BOOLEAN relit = PD14_DidJustRelightStar ();
		char worldNames[128] = "";
		UNICODE detail[448];
		PD14_GetRequiemWorldNames (worldNames, sizeof worldNames, 3);
		if (n > 0)
			DeltaSISGauges (0, 0, n * 400);
		NPCPhrase (ULTRON_IS_GREAT);
		if (relit)
		{
			DrawSISMessage ("CHORUS MIRACLE! 1 DARK STAR RELIT!");
			snprintf (detail, sizeof detail,
					"Our roots drink the last songs of %s! A green-gold pulse ripples out from Spore-Heart -- one darkened frontier star rekindles! Your hull's Echo softens by one, and their names will endure in our Epilogue Canopy!",
					worldNames[0] ? worldNames : "those quiet worlds");
			PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/supox_req_relit.ogg", detail);
		}
		else if (PD13_HasChorusResonance ())
		{
			DrawSISMessage ("MYCELID CHORUS RESONANCE! ECHO -1");
			snprintf (detail, sizeof detail,
					"Our roots drink every last harmonic of %s! The Mycelid Chorus weaves their remembrance around %s -- your hull's Echo softens by one, and their names will endure in our Epilogue Canopy!",
					worldNames[0] ? worldNames : "those dark stars", GLOBAL_SIS (ShipName));
			PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/supox_req_res.ogg", detail);
		}
		else
		{
			snprintf (detail, sizeof detail,
					"Root-Speaker Moss bows low and absorbs your Dimmed-Star Requiem into the memory-soil (%d of 3 needed for Chorus Resonance, plus %d RU gratitude). Bring %d more darkened world's song to weave a calming resonance and relight a dark star.",
					tot, n * 400, 3 - tot);
			DrawSISMessage ("REQUIEM ARCHIVED AT SPORE-HEART");
			PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/supox_req_add.ogg", detail);
		}
	}
	else if (EXTENDED && PLAYER_SAID (R, give_info))
	{
		NPCPhrase (GOOD_HINTS);

		DISABLE_PHRASE (give_info);
	}
	SET_GAME_STATE (SUPOX_WAR_NEWS, News);

	if (PD13_GetRequiemsUndelivered () > 0)
	{
		static UNICODE pd13_req_allied[128];
		snprintf (pd13_req_allied, sizeof pd13_req_allied,
				"Root-Speaker Moss, archive %d Dimmed-Star Requiem(s) in the Mycelid Chorus.",
				PD13_GetRequiemsUndelivered ());
		DoResponsePhrase ((RESPONSE_REF)0x71E1, AlliedHome, pd13_req_allied);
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
	if (EXTENDED && PHRASE_ENABLED (give_info))
		Response (give_info, AlliedHome);
	if (EXTENDED && ShipsReady (SUPOX_SHIP))
		Response (can_you_help, ExitConversation);
	PD15_OfferGossip (PD15_FAC_SUPOX, AlliedHome);
	Response (bye_allied_homeworld, ExitConversation);
}

static void
BeforeKohrAh (RESPONSE_REF R)
{
	BYTE NumVisits;

	if (PLAYER_SAID (R, whats_up_before_space))
	{
		NumVisits = GET_GAME_STATE (SUPOX_INFO);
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
		SET_GAME_STATE (SUPOX_INFO, NumVisits);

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
	PD15_OfferGossip (PD15_FAC_SUPOX, BeforeKohrAh);
	Response (bye_before_space, ExitConversation);
}

static void
AfterKohrAh (RESPONSE_REF R)
{
	BYTE NumVisits;

	if (PLAYER_SAID (R, whats_up_after_space))
	{
		NumVisits = GET_GAME_STATE (SUPOX_INFO);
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
		SET_GAME_STATE (SUPOX_INFO, NumVisits);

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
	PD15_OfferGossip (PD15_FAC_SUPOX, AfterKohrAh);
	Response (bye_after_space, ExitConversation);
}

static void
NeutralSupox (RESPONSE_REF R)
{
	BYTE i, LastStack, NumVisits;
	RESPONSE_REF pStr[3];

	LastStack = 0;
	pStr[0] = pStr[1] = pStr[2] = 0;
	if (PLAYER_SAID (R, i_am))
	{
		NPCPhrase (WE_ARE_SUPOX);

		SET_GAME_STATE (SUPOX_STACK1, 1);
		DISABLE_PHRASE (i_am);
	}
	else if (PLAYER_SAID (R, my_ship))
	{
		NPCPhrase (OUR_SHIP);

		SET_GAME_STATE (SUPOX_STACK1, 2);
		DISABLE_PHRASE (my_ship);
	}
	else if (PLAYER_SAID (R, from_alliance))
	{
		NPCPhrase (FROM_SUPOX);

		SET_GAME_STATE (SUPOX_STACK1, 3);
		DISABLE_PHRASE (from_alliance);
	}
	else if (PLAYER_SAID (R, are_you_copying))
	{
		NPCPhrase (YEAH_SORRY);

		SET_GAME_STATE (SUPOX_STACK1, 4);
	}
	else if (PLAYER_SAID (R, why_copy))
	{
		NPCPhrase (SYMBIOTS);

		SET_GAME_STATE (SUPOX_STACK1, 5);
	}
	else if (PLAYER_SAID (R, tell_us_of_your_species))
	{
		NPCPhrase (OUR_SPECIES);

		LastStack = 1;
		SET_GAME_STATE (SUPOX_STACK2, 1);
	}
	else if (PLAYER_SAID (R, plants_arent_intelligent))
	{
		NPCPhrase (PROVES_WERE_SPECIAL);

		SET_GAME_STATE (SUPOX_STACK2, 2);
	}
	else if (PLAYER_SAID (R, anyone_around_here))
	{
		NPCPhrase (UTWIG_NEARBY);

		LastStack = 2;
		SET_GAME_STATE (SUPOX_WAR_NEWS, 1);
		StartSphereTracking (UTWIG_SHIP);
	}
	else if (PLAYER_SAID (R, what_relation_to_utwig))
	{
		NPCPhrase (UTWIG_ALLIES);

		LastStack = 2;
		SET_GAME_STATE (SUPOX_WAR_NEWS, 1);
	}
	else if (PLAYER_SAID (R, whats_wrong_with_utwig))
	{
		NPCPhrase (BROKE_ULTRON);

		LastStack = 2;
		SET_GAME_STATE (SUPOX_WAR_NEWS, 2);
	}
	else if (PLAYER_SAID (R, whats_ultron))
	{
		NPCPhrase (TAKE_ULTRON);

		SET_GAME_STATE (SUPOX_WAR_NEWS, 0);
		SET_GAME_STATE (ULTRON_CONDITION, 1);

		Response (what_do_i_do_now, (EXTENDED ? NeutralSupox : ExitConversation));
		Response (thanks_now_we_eat_you, ExitConversation);

		return;
	}
	else if (PLAYER_SAID (R, what_do_i_do_now))
	{
		NPCPhrase (FIX_IT);
	}
	else if (PLAYER_SAID (R, got_fixed_ultron))
	{
		NPCPhrase (GOOD_GIVE_TO_UTWIG);

		SET_GAME_STATE (SUPOX_ULTRON_HELP, 1);
	}
	else if (PLAYER_SAID (R, look_i_repaired_lots))
	{
		NPCPhrase (ALMOST_THERE);

		SET_GAME_STATE (SUPOX_ULTRON_HELP, 1);
	}
	else if (PLAYER_SAID (R, look_i_slightly_repaired))
	{
		NPCPhrase (GREAT_DO_MORE);

		SET_GAME_STATE (SUPOX_ULTRON_HELP, 1);
	}
	else if (PLAYER_SAID (R, where_get_repairs))
	{
		NPCPhrase (ANCIENT_RHYME);

		if (EXTENDED)
			StartSphereTracking (DRUUGE_SHIP);
		SET_GAME_STATE (SUPOX_ULTRON_HELP, 1);
	}
	else if (R == (RESPONSE_REF)0x71E1)
	{
		int n = PD13_DeliverRequiemsToChorus ();
		int tot = PD13_GetRequiemsDelivered ();
		BOOLEAN relit = PD14_DidJustRelightStar ();
		char worldNames[128] = "";
		UNICODE detail[448];
		PD14_GetRequiemWorldNames (worldNames, sizeof worldNames, 3);
		if (n > 0)
			DeltaSISGauges (0, 0, n * 400);
		NPCPhrase (GOOD_HINTS);
		if (relit)
		{
			DrawSISMessage ("CHORUS MIRACLE! 1 DARK STAR RELIT!");
			snprintf (detail, sizeof detail,
					"\nOur roots drink the last songs of %s (%d archived total)!\nA green-gold pulse ripples out from Spore-Heart -- ONE darkened frontier star rekindles! Your hull's Echo softens by -1, and their names will endure in our Epilogue Canopy!",
					worldNames[0] ? worldNames : "those quiet worlds", tot);
		}
		else if (PD13_HasChorusResonance ())
		{
			DrawSISMessage ("MYCELID CHORUS RESONANCE! ECHO -1");
			snprintf (detail, sizeof detail,
					"\nOur roots drink every last harmonic of %s (%d archived total)!\nThe Mycelid Chorus weaves their remembrance around %s -- your hull's Echo softens by -1, and their names will endure in our Epilogue Canopy!",
					worldNames[0] ? worldNames : "those dark stars", tot, GLOBAL_SIS (ShipName));
		}
		else
		{
			snprintf (detail, sizeof detail,
					"\nRoot-Speaker Moss bows low and absorbs %d Dimmed-Star Requiem(s) into the memory-soil (%d of 3 needed for Chorus Resonance, +%d RU gratitude).\nBring %d more darkened world's song to weave a calming resonance and relight a dark star.",
					n, tot, n * 400, 3 - tot);
			DrawSISMessage ("REQUIEM ARCHIVED AT SPORE-HEART");
		}
		SpliceTrack (NULL, detail, NULL, NULL);
	}
	else if (PLAYER_SAID (R, give_info))
	{
		NPCPhrase (GOOD_HINTS);

		DISABLE_PHRASE (give_info);
	}

	if (PD13_GetRequiemsUndelivered () > 0)
	{
		static UNICODE pd13_req_neut[128];
		snprintf (pd13_req_neut, sizeof pd13_req_neut,
				"Root-Speaker Moss, archive %d Dimmed-Star Requiem(s) in the Mycelid Chorus.",
				PD13_GetRequiemsUndelivered ());
		DoResponsePhrase ((RESPONSE_REF)0x71E1, NeutralSupox, pd13_req_neut);
	}

	switch (GET_GAME_STATE (SUPOX_STACK2))
	{
		case 0:
			pStr[1] = tell_us_of_your_species;
			break;
		case 1:
			pStr[1] = plants_arent_intelligent;
			break;
	}
	switch (GET_GAME_STATE (SUPOX_STACK1))
	{
		case 0:
			pStr[0] = i_am;
			pStr[1] = 0;
			break;
		case 1:
			pStr[0] = my_ship;
			pStr[1] = 0;
			break;
		case 2:
			pStr[0] = from_alliance;
			pStr[1] = 0;
			break;
		case 3:
			pStr[0] = are_you_copying;
			pStr[1] = 0;
			break;
		case 4:
			pStr[0] = why_copy;
			pStr[1] = 0;
			break;
	}
	NumVisits = GET_GAME_STATE (ULTRON_CONDITION);
	if (NumVisits == 0)
	{
		switch (GET_GAME_STATE (SUPOX_WAR_NEWS))
		{
			case 0:
				if (GET_GAME_STATE (UTWIG_VISITS)
						|| GET_GAME_STATE (UTWIG_HOME_VISITS)
						|| GET_GAME_STATE (BOMB_VISITS))
					pStr[2] = what_relation_to_utwig;
				else
					pStr[2] = anyone_around_here;
				break;
			case 1:
				pStr[2] = whats_wrong_with_utwig;
				break;
			case 2:
				pStr[2] = whats_ultron;
				break;
		}
	}
	if (pStr[LastStack])
		Response (pStr[LastStack], NeutralSupox);
	for (i = 0; i < 3; ++i)
	{
		if (i != LastStack && pStr[i])
			Response (pStr[i], NeutralSupox);
	}
	if (!GET_GAME_STATE (SUPOX_ULTRON_HELP))
	{
		switch (NumVisits)
		{
			case 1:
				Response (where_get_repairs, NeutralSupox);
				break;
			case 2:
				Response (look_i_slightly_repaired, NeutralSupox);
				break;
			case 3:
				Response (look_i_repaired_lots, NeutralSupox);
				break;
			case 4:
				Response (got_fixed_ultron, NeutralSupox);
				break;
		}
	}
	if (EXTENDED && NumVisits && PHRASE_ENABLED (give_info))
		Response (give_info, NeutralSupox);
	PD15_OfferGossip (PD15_FAC_SUPOX, NeutralSupox);
	Response (bye_neutral, ExitConversation);
}

static int g_pd14_pending_liberation_method = PD14_RESCUE_NONE;

static void
HushedSporeHeart (RESPONSE_REF R)
{
	static UNICODE pd14_free_opt[144];
	int method = PD14_GetMycelidRescueMethod ();
	UNICODE detail[512];

	if (R == (RESPONSE_REF)0x71E2 && method != PD14_RESCUE_NONE)
	{
		const char *mLabel = PD14_GetMycelidRescueLabel (method);
		const char *shipName = GLOBAL_SIS (ShipName)[0] ? GLOBAL_SIS (ShipName) : "Vindicator";
		PD14_FreeMycelidChorus (method);
		g_pd14_pending_liberation_method = method;
		DrawSISMessage ("CUNNING REKINDLED! MYCELIDS FREE!");
		snprintf (detail, sizeof detail,
				"Your %s roars through the frost-veil and shatters the ice! Cunning's black sun blazes emerald green once more, and the Chorus awakens across Spore-Heart! 'Green light, green light across our sky! You broke the cage and heard our cry, brave Captain of %s! Four Spore-Pods, fifteen hundred RU, and our Canopy Blessing belong to you -- bring dimmed-star Requiems home to our glade, so no lost world shall ever fade!'",
				mLabel, shipName);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/supox_hush_free.ogg", detail);
		setSegue (Segue_peace);
		return;
	}
	else if (R == (RESPONSE_REF)0x71E3)
	{
		snprintf (detail, sizeof detail,
				"Cycles before you crossed the Door, the cold hush killed our sun's green core. Our star turned black, our skies froze tight, and frost-glass locked our world from light. Only a handful of refugee pods escaped into the dark; the rest of our Chorus sit imprisoned beneath the ice...");
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/supox_hush_q1.ogg", detail);
	}
	else if (R == (RESPONSE_REF)0x71E4)
	{
		snprintf (detail, sizeof detail,
				"No laser or lander can crack that shell, but one living chord can break the spell! Bring any one of four bright keys: the Taalo Stone from Eta Ephemeris's breeze, Bell-Spire's restored Veshari chime, Static's lullaby inverted in time, or two dimmed-star Requiems saved from rime! Return to Spore-Heart or Moon I-a when you have one.");
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/supox_hush_q2.ogg", detail);
	}
	else if (R == (RESPONSE_REF)0x71E5)
	{
		const char *shipName = GLOBAL_SIS (ShipName)[0] ? GLOBAL_SIS (ShipName) : "Vindicator";
		snprintf (detail, sizeof detail,
				"Farewell across the starless deep, bright friend of %s! Our refugee pod will wait by Cunning's first moon until you return with a chord to wake our sun...",
				shipName);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/supox_hush_bye.ogg", detail);
		setSegue (Segue_peace);
		return;
	}

	if (method != PD14_RESCUE_NONE)
	{
		snprintf (pd14_free_opt, sizeof pd14_free_opt,
				"Stand clear, Refugee Pod! Fire %s to shatter the Stillness veil over Cunning!",
				PD14_GetMycelidRescueLabel (method));
		DoResponsePhrase ((RESPONSE_REF)0x71E2, HushedSporeHeart, pd14_free_opt);
	}
	DoResponsePhrase ((RESPONSE_REF)0x71E3, HushedSporeHeart,
			"What happened to Cunning's sun? Why is Spore-Heart sealed in ice?");
	DoResponsePhrase ((RESPONSE_REF)0x71E4, HushedSporeHeart,
			"What living resonance can shatter this frost-veil and free your people?");
	DoResponsePhrase ((RESPONSE_REF)0x71E5, HushedSporeHeart,
			"Hold on, refugees -- we will return with a resonance to break the veil.");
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

	/* Pale Drift v0.27: Cunning starts extinguished under the Stillness! A lone
	 * Mycelid Refugee Pod hovers outside Spore-Heart's impenetrable frost-veil,
	 * warning visitors until you bring a Living Resonance to shatter the cage. */
	if ((GET_GAME_STATE (GLOBAL_FLAGS_AND_DATA) & (1 << 7))
			&& !PD14_IsMycelidFreed ())
	{
		UNICODE hushIntro[512];
		const char *shipName = GLOBAL_SIS (ShipName)[0] ? GLOBAL_SIS (ShipName) : "Vindicator";
		SetHomeworldKnown (SUPOX_HOME);
		if (GET_GAME_STATE (SUPOX_HOME_VISITS) == 0)
			SET_GAME_STATE (SUPOX_HOME_VISITS, 1);
		snprintf (hushIntro, sizeof hushIntro,
				"Halt, bright hull, do not descend! The frost-glass sealed our world's last end! I am Bud-Keeper Fern of pod Last-Seed -- one of the few refugees who fled before the Stillness froze our green sun black. Spore-Heart and all our Chorus lie imprisoned beneath the ice; no lander or scanner can pierce that veil! Captain of %s, bring a living resonance before our roots sleep forever!",
				shipName);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/supox_hush_intro.ogg", hushIntro);
		PD15_AppendReactiveGreeting (PD15_FAC_SUPOX);
		HushedSporeHeart ((RESPONSE_REF)0);
		return;
	}

	if (GET_GAME_STATE (SUPOX_HOSTILE))
	{
		NumVisits = GET_GAME_STATE (SUPOX_VISITS);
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
		SET_GAME_STATE (SUPOX_VISITS, NumVisits);

		setSegue (Segue_peace);
	}
	else if (CheckAlliance (SUPOX_SHIP) == GOOD_GUY)
	{
		if (GET_GAME_STATE (GLOBAL_FLAGS_AND_DATA) & (1 << 7))
		{
			NumVisits = GET_GAME_STATE (SUPOX_HOME_VISITS);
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
			SET_GAME_STATE (SUPOX_HOME_VISITS, NumVisits);

			PD15_AppendReactiveGreeting (PD15_FAC_SUPOX);
			AlliedHome ((RESPONSE_REF)0);
		}
		else
		{
			NumVisits = GET_GAME_STATE (UTWIG_SUPOX_MISSION);
			if (NumVisits == 1)
			{
				NumVisits = GET_GAME_STATE (SUPOX_VISITS);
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
				SET_GAME_STATE (SUPOX_VISITS, NumVisits);

				PD15_AppendReactiveGreeting (PD15_FAC_SUPOX);
				BeforeKohrAh ((RESPONSE_REF)0);
			}
			else if (NumVisits < 5)
			{
				NumVisits = GET_GAME_STATE (SUPOX_VISITS);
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
				SET_GAME_STATE (SUPOX_VISITS, NumVisits);
			}
			else
			{
				NumVisits = GET_GAME_STATE (SUPOX_VISITS);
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
				SET_GAME_STATE (SUPOX_VISITS, NumVisits);

				PD15_AppendReactiveGreeting (PD15_FAC_SUPOX);
				AfterKohrAh ((RESPONSE_REF)0);
			}
		}
	}
	else
	{
		if (GET_GAME_STATE (GLOBAL_FLAGS_AND_DATA) & (1 << 7))
		{
			NumVisits = GET_GAME_STATE (SUPOX_HOME_VISITS);
			switch (NumVisits++)
			{
				case 0:
					NPCPhrase (NEUTRAL_HOMEWORLD_HELLO_1);
					break;
				case 1:
					NPCPhrase (NEUTRAL_HOMEWORLD_HELLO_2);
					--NumVisits;
					break;
			}
			SET_GAME_STATE (SUPOX_HOME_VISITS, NumVisits);

			SetHomeworldKnown (SUPOX_HOME);
		}
		else
		{
			NumVisits = GET_GAME_STATE (SUPOX_VISITS);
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
			SET_GAME_STATE (SUPOX_VISITS, NumVisits);
			if (!PD14_IsMycelidFreed ())
			{
				PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/supox_refugee_plea.ogg",
						"We are lone refugee spores driven from our home star Cunning (570.8, 460.4)! Our green sun turned black beneath the Stillness, and Spore-Heart is sealed under glass-ice! Please bring a living resonance to Cunning before our trapped kin sleep forever!");
			}
		}

		PD15_AppendReactiveGreeting (PD15_FAC_SUPOX);
		NeutralSupox ((RESPONSE_REF)0);
	}
}

static COUNT
uninit_supox (void)
{
	luaUqm_comm_uninit ();
	return (0);
}

static void
post_supox_enc (void)
{
	if (g_pd14_pending_liberation_method != PD14_RESCUE_NONE)
	{
		int m = g_pd14_pending_liberation_method;
		g_pd14_pending_liberation_method = PD14_RESCUE_NONE;
		PD14_ShowMycelidLiberation (m);
	}
}

LOCDATA*
init_supox_comm (void)
{
	LOCDATA *retval;

	supox_desc.init_encounter_func = Intro;
	supox_desc.post_encounter_func = post_supox_enc;
	supox_desc.uninit_encounter_func = uninit_supox;

	luaUqm_comm_init (NULL, NULL_RESOURCE);
			// Initialise Lua for string interpolation. This will be
			// generalised in the future.

	supox_desc.AlienTextBaseline.x = TEXT_X_OFFS + (SIS_TEXT_WIDTH >> 1);
	supox_desc.AlienTextBaseline.y = 0;
	supox_desc.AlienTextWidth = SIS_TEXT_WIDTH - RES_SCALE (16);

	if (!GET_GAME_STATE (SUPOX_HOSTILE)
			|| LOBYTE (GLOBAL (CurrentActivity)) == WON_LAST_BATTLE)
	{
		setSegue (Segue_peace);
	}
	else
	{
		setSegue (Segue_hostile);
	}
	retval = &supox_desc;

	return (retval);
}
