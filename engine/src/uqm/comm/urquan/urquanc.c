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
#include "uqm/build.h"
#include "uqm/lua/luacomm.h"

static LOCDATA urquan_desc =
{
	URQUAN_CONVERSATION, /* AlienConv */
	NULL, /* init_encounter_func */
	NULL, /* post_encounter_func */
	NULL, /* uninit_encounter_func */
	URQUAN_PMAP_ANIM, /* AlienFrame */
	URQUAN_FONT, /* AlienFont */
	WHITE_COLOR_INIT, /* AlienTextFColor */
	BLACK_COLOR_INIT, /* AlienTextBColor */
	{0, 0}, /* AlienTextBaseline */
	0, /* SIS_TEXT_WIDTH - 16, */ /* AlienTextWidth */
	ALIGN_CENTER, /* AlienTextAlign */
	VALIGN_TOP, /* AlienTextValign */
	URQUAN_COLOR_MAP, /* AlienColorMap */
	URQUAN_MUSIC, /* AlienSong */
	{
		NULL_RESOURCE, /* AlienAltFrame */
		URQUAN_ALTCOLOR_MAP, /* AlienAltColorMap */
		URQUAN_PROBE_MUSIC, /* AlienAltSong */
	},
	URQUAN_CONVERSATION_PHRASES, /* PlayerPhrases */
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
CombatIsInevitable (RESPONSE_REF R)
{
	setSegue (Segue_hostile);

	if (PLAYER_SAID (R, you_must_surrender))
		NPCPhrase (NOPE);
	else if (PLAYER_SAID (R, whats_up_1)
			|| PLAYER_SAID (R, whats_up_2)
			|| PLAYER_SAID (R, whats_up_3)
			|| PLAYER_SAID (R, whats_up_4))
	{
		BYTE NumVisits;

		NumVisits = GET_GAME_STATE (URQUAN_INFO);
		switch (NumVisits++)
		{
			case 0:
				NPCPhrase (GENERAL_INFO_1);
				break;
			case 1:
				NPCPhrase (GENERAL_INFO_2);
				break;
			case 2:
				NPCPhrase (GENERAL_INFO_3);
				break;
			case 3:
				NPCPhrase (GENERAL_INFO_4);
				--NumVisits;
				break;
		}
		SET_GAME_STATE (URQUAN_INFO, NumVisits);
	}
	else if (PLAYER_SAID (R, i_wont_surrender))
		NPCPhrase (BAD_CHOICE);
	else if (PLAYER_SAID (R, i_will_surrender))
	{
		NPCPhrase (GOOD_CHOICE);

		setSegue (Segue_defeat);
	}
	else if (PLAYER_SAID (R, like_to_leave))
		NPCPhrase (INDEPENDENCE_IS_BAD);
	else if (PLAYER_SAID (R, bye_wars_over))
	{
		NPCPhrase (GOODBYE_WARS_OVER);

		setSegue (Segue_peace);
	}
	else if (PLAYER_SAID (R, bye_sub_hypno))
		NPCPhrase (GOODBYE_AND_DIE_SUB_HYPNO);
	else if (PLAYER_SAID (R, bye_init_hypno))
	{
		NPCPhrase (GOODBYE_AND_DIE_INIT_HYPNO);

		SET_GAME_STATE (URQUAN_HYPNO_VISITS, 1);
	}
	else if (PLAYER_SAID (R, terran_amphibian)
			|| PLAYER_SAID (R, talking_pet_on_steroids))
	{
		NPCPhrase (BAD_NEWS);

		setSegue (Segue_peace);
		SET_GAME_STATE (URQUAN_HYPNO_VISITS, 1);
	}
	else if (PLAYER_SAID (R, falling_asleep)
			|| PLAYER_SAID (R, someone_else_controlled))
	{
		NPCPhrase (SOUNDS_FAMILIAR);

		setSegue (Segue_peace);
		SET_GAME_STATE (URQUAN_HYPNO_VISITS, 1);
	}
}

static void
DescribePet (RESPONSE_REF R)
{
	if (PLAYER_SAID (R, wascally_little_guy))
		NPCPhrase (WHAT_IT_LOOK_LIKE);
	else if (PLAYER_SAID (R, turd_and_toad))
	{
		NPCPhrase (WHAT_IS_TURD_AND_TOAD);

		DISABLE_PHRASE (turd_and_toad);
	}

	Response (terran_amphibian, CombatIsInevitable);
	Response (talking_pet_on_steroids, CombatIsInevitable);
	if (PHRASE_ENABLED (turd_and_toad))
	{
		Response (turd_and_toad, DescribePet);
	}
}

static void
DescribeCompulsion (RESPONSE_REF R)
{
	if (PLAYER_SAID (R, alien_mind_control))
		NPCPhrase (WHAT_FELT_LIKE);
	else if (PLAYER_SAID (R, before_coffee))
	{
		NPCPhrase (EXPLAIN);

		DISABLE_PHRASE (before_coffee);
	}

	Response (falling_asleep, CombatIsInevitable);
	Response (someone_else_controlled, CombatIsInevitable);
	if (PHRASE_ENABLED (before_coffee))
	{
		Response (before_coffee, DescribeCompulsion);
	}
}

static void
MentionCompulsion (RESPONSE_REF R)
{
	if (PLAYER_SAID (R, compulsion))
	{
		NPCPhrase (WHAT_COMPULSION);

		SET_GAME_STATE (MENTIONED_PET_COMPULSION, 1);
	}
	else if (PLAYER_SAID (R, possessed_by_devil))
	{
		NPCPhrase (STUPID_DEVIL);

		DISABLE_PHRASE (possessed_by_devil);
	}
	else if (PLAYER_SAID (R, why_explain))
	{
		NPCPhrase (MUST_EXPLAIN);

		DISABLE_PHRASE (why_explain);
	}

	Response (wascally_little_guy, DescribePet);
	Response (alien_mind_control, DescribeCompulsion);
	if (PHRASE_ENABLED (possessed_by_devil))
		Response (possessed_by_devil, MentionCompulsion);
	if (PHRASE_ENABLED (why_explain))
		Response (why_explain, MentionCompulsion);
}

static void
UrquanHypno (RESPONSE_REF R)
{
	if (GET_GAME_STATE (URQUAN_HYPNO_VISITS) == 0)
	{
		if (R == 0)
			NPCPhrase (INIT_URQUAN_WAKE_UP);
		else if (PLAYER_SAID (R, where_am_i))
		{
			NPCPhrase (YOU_ARE_HERE);

			DISABLE_PHRASE (where_am_i);
		}
		else if (PLAYER_SAID (R, why_does_my_head_hurt))
		{
			NPCPhrase (HURTS_BECAUSE);

			DISABLE_PHRASE (why_does_my_head_hurt);
		}
		else if (PLAYER_SAID (R, what_about_2_weeks))
		{
			NPCPhrase (ABOUT_2_WEEKS);

			DISABLE_PHRASE (what_about_2_weeks);
		}

		if (PHRASE_ENABLED (where_am_i))
			Response (where_am_i, UrquanHypno);
		if (PHRASE_ENABLED (why_does_my_head_hurt))
			Response (why_does_my_head_hurt, UrquanHypno);
		if (PHRASE_ENABLED (what_about_2_weeks))
			Response (what_about_2_weeks, UrquanHypno);
		Response (compulsion, MentionCompulsion);
		PD15_OfferGossip (PD15_FAC_URQUAN, UrquanHypno);
		Response (bye_init_hypno, CombatIsInevitable);
	}
	else
	{
		if (R == 0)
			NPCPhrase (SUBSEQUENT_URQUAN_WAKE_UP);
		else if (PLAYER_SAID (R, uh_oh))
		{
			NPCPhrase (NO_UH_OH);

			DISABLE_PHRASE (uh_oh);
		}
		else if (PLAYER_SAID (R, stop_meeting))
		{
			NPCPhrase (NO_STOP_MEETING);

			DISABLE_PHRASE (stop_meeting);
		}

		if (PHRASE_ENABLED (uh_oh))
			Response (uh_oh, UrquanHypno);
		if (PHRASE_ENABLED (stop_meeting))
			Response (stop_meeting, UrquanHypno);
		if (!GET_GAME_STATE (MENTIONED_PET_COMPULSION))
		{
			Response (compulsion, MentionCompulsion);
		}
		Response (bye_sub_hypno, CombatIsInevitable);
	}
}

#define PD11_R_TAALO_STONE   ((RESPONSE_REF)0x71C1)
#define PD11_R_MIRROR_ALLY   ((RESPONSE_REF)0x71C2)
#define PD14_R_STEALTH_SLIP  ((RESPONSE_REF)0x71C3)
static UNICODE pd11_lbl_taalo[128];
static UNICODE pd11_lbl_mirror_ally[128];
static UNICODE pd14_lbl_stealth_slip[128];

static void
NormalUrquan (RESPONSE_REF R)
{
	if (R == PD11_R_TAALO_STONE)
	{
		UNICODE detail[384];
		HFLEETINFO hUrq;
		PD8_SET (PD11_TAALO_URQUAN_HEALED);
		PD14_SET (PD20_PENITENT_CORDON);
		SetRaceAllied (URQUAN_SHIP, TRUE);
		StartSphereTracking (URQUAN_SHIP);
		hUrq = GetStarShipFromIndex (&GLOBAL (avail_race_q), URQUAN_SHIP);
		if (hUrq)
		{
			FLEET_INFO *UrqPtr = LockFleetInfo (&GLOBAL (avail_race_q), hUrq);
			UrqPtr->loc.x = 2100;
			UrqPtr->loc.y = 4850;
			UrqPtr->known_loc = UrqPtr->loc;
			UnlockFleetInfo (&GLOBAL (avail_race_q), hUrq);
		}
		SET_GAME_STATE (URQUAN_MESSED_UP, 1);
		SET_GAME_STATE (KNOW_URQUAN_STORY, 2);
		SET_GAME_STATE (TAALO_UNPROTECTED, 1);
		PushBackStillness (90);
		DeltaSISGauges (0, 0, 3000);
		AddEscortShips (URQUAN_SHIP, 2);
		DrawSISMessage ("TAALO-UR-QUAN CORDON DEPLOYED! +3000 RU");
		NPCPhrase (URQUAN_STORY);
		snprintf (detail, sizeof detail,
				"\nLiving... Taalo?! Twenty thousand years of penance for slaying our only friends -- and they SURVIVED behind the Frozen Ark!\nOur quarantine ends today. Our bronze fleet moves south to hold the Alpha Plumbline cordon against the Stillness, and two Anchorite dreadnoughts join your wing!");
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/pd18_kael_taalo_reunion.ogg", detail);
		setSegue (Segue_peace);
		return;
	}
	else if (R == PD14_R_STEALTH_SLIP)
	{
		int echo = PD5_GetEchoLevel ();
		UNICODE detail[320];
		if (echo <= 3)
		{
			PD14_SET (PD14_PENITENT_SNEAK);
			SET_GAME_STATE (TAALO_UNPROTECTED, 1);
			ReinitQueue (&GLOBAL (npc_built_ship_q));
			DrawSISMessage ("SLIPPED PAST PENITENT CORDON (STEALTH)");
			NPCPhrase (URQUAN_STORY);
			snprintf (detail, sizeof detail,
					"\n...Hold weapons, Anchorites. Our lances register only cold drift-slag -- no loud drive dares cross the cordon. Stand down.");
			PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/pd18_kael_stealth_slip.ogg", detail);
			setSegue (Segue_peace);
			return;
		}
		else
		{
			NPCPhrase (DISOBEDIENCE_PUNISHED);
			snprintf (detail, sizeof detail,
					"\nFoolish human -- %s roars across our scopes! Without living proof that the Taalo endure, or a hushed low-Echo hull, none pass our cordon alive!",
					GLOBAL_SIS (ShipName));
			PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/pd18_kael_blockade_hostile.ogg", detail);
			setSegue (Segue_hostile);
			return;
		}
	}
	else if (R == (RESPONSE_REF)0x7472)
	{
		PD16_SET (PD16_TRAIL3_KAEL);
		DeltaSISGauges (0, 0, 2000);
		DrawSISMessage ("VORN'S HONOR RESTORED (+2000 RU)");
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/trail3_kael_vorn.ogg",
				"You followed Brother Vorn's trail across four star systems... and his refugee convoy survived? For three centuries our Iron Penitents marked Vorn as an oathbreaker who abandoned the cordon out of cowardice. To hear he spent his last fuel cells guiding stranded colonists safely past the frost to Emberheart... We misjudged a brave Ur-Quan. Accept tribute from our armory and strike Vorn's shame from the ledger. Honor endures in mercy as much as iron.");
		if (PD8_HAS (PD11_TAALO_URQUAN_HEALED))
		{
			setSegue (Segue_peace);
			return;
		}
	}
	else if (PLAYER_SAID (R, like_to_leave) && PD8_HAS (PD11_TAALO_URQUAN_HEALED))
	{
		setSegue (Segue_peace);
		return;
	}
	else if (PLAYER_SAID (R, i_surrender))
	{
		NPCPhrase (DISOBEDIENCE_PUNISHED);

		Response (i_wont_surrender, CombatIsInevitable);
		Response (i_will_surrender, CombatIsInevitable);
	}
	else
	{
		BOOLEAN hasTaaloProof = (PD8_HAS (PD11_TAALO_MET)
				|| GET_GAME_STATE (TAALO_PROTECTOR_ON_SHIP));

		if (PLAYER_SAID (R, key_phrase))
		{
			SET_GAME_STATE (KNOW_URQUAN_STORY, 2);

			if (hasTaaloProof && !PD8_HAS (PD11_TAALO_URQUAN_HEALED))
			{
				NormalUrquan (PD11_R_TAALO_STONE);
				return;
			}
			else
			{
				NPCPhrase (URQUAN_STORY);
				if (!hasTaaloProof)
					NPCPhrase (NOPE);
			}
		}

		if (PD8_HAS (PD11_TAALO_URQUAN_HEALED))
		{
			if (PD15_IsTrailComplete (3) && !PD16_HAS (PD16_TRAIL3_KAEL))
			{
				static UNICODE pd16_lbl_t3_kael_ally[] =
						"Warden Kael -- Brother Vorn's refugee convoy survived and reached Emberheart.";
				DoResponsePhrase ((RESPONSE_REF)0x7472, NormalUrquan, pd16_lbl_t3_kael_ally);
			}
			PD15_OfferGossip (PD15_FAC_URQUAN, NormalUrquan);
			Response (like_to_leave, NormalUrquan);
			return;
		}

		if (hasTaaloProof && !PD8_HAS (PD11_TAALO_URQUAN_HEALED))
		{
			snprintf (pd11_lbl_taalo, sizeof pd11_lbl_taalo,
					"Warden Kael -- hold fire! The Taalo SURVIVED at Eta Ephemeris! Take Stone-Speaker Korrath's Resonance Stone!");
			DoResponsePhrase (PD11_R_TAALO_STONE, NormalUrquan, pd11_lbl_taalo);
		}
		else if (!PD8_HAS (PD11_TAALO_URQUAN_HEALED))
		{
			int echo = PD5_GetEchoLevel ();
			if (echo <= 3)
				snprintf (pd14_lbl_stealth_slip, sizeof pd14_lbl_stealth_slip,
						"Cut main reactors and drift silently past the Penitent cordon.");
			else
				snprintf (pd14_lbl_stealth_slip, sizeof pd14_lbl_stealth_slip,
						"Attempt to slip past the Penitent blockade without Taalo proof.");
			DoResponsePhrase (PD14_R_STEALTH_SLIP, NormalUrquan, pd14_lbl_stealth_slip);
		}
		if (PD15_IsTrailComplete (3) && !PD16_HAS (PD16_TRAIL3_KAEL))
		{
			static UNICODE pd16_lbl_t3_kael[] =
					"Warden Kael -- Brother Vorn's refugee convoy survived and reached Emberheart.";
			DoResponsePhrase ((RESPONSE_REF)0x7472, NormalUrquan, pd16_lbl_t3_kael);
		}
		PD15_OfferGossip (PD15_FAC_URQUAN, NormalUrquan);
		Response (you_must_surrender, CombatIsInevitable);
		if (GET_GAME_STATE (KNOW_URQUAN_STORY) == 1 || hasTaaloProof)
		{
			Response (key_phrase, NormalUrquan);
		}
		Response (whats_up_1, CombatIsInevitable);
		Response (i_surrender, NormalUrquan);
		Response (like_to_leave, CombatIsInevitable);
	}
}

static void
LoserUrquan (RESPONSE_REF R)
{
	if (R == PD11_R_MIRROR_ALLY)
	{
		UNICODE detail[448];
		char clueBuf[220] = "";
		int nFound = 0;
		const char *items[5];

		if (PD8_HAS (PD11_MIRROR_CLUE_CLENCH))
			items[nFound++] = "Clench's Quiet Rim sighting";
		if (PD8_HAS (PD11_MIRROR_CLUE_KRAG))
			items[nFound++] = "Krag's future-dated invoice";
		if (PD8_HAS (PD11_MIRROR_CLUE_VESHARI))
			items[nFound++] = "Sola's broken bell chord";
		if (PD8_HAS (PD11_MIRROR_CLUE_LANDER))
			items[nFound++] = "my crashed lander at Beta Blueflash";
		if (PD8_HAS (PD11_MIRROR_CLUE_KRELL))
			items[nFound++] = "Krell's duplicate bridge ledger";

		if (nFound > 0)
		{
			int i;
			for (i = 0; i < nFound; ++i)
			{
				if (i > 0)
					strncat (clueBuf, (i == nFound - 1) ? " and " : ", ",
							sizeof (clueBuf) - strlen (clueBuf) - 1);
				strncat (clueBuf, items[i], sizeof (clueBuf) - strlen (clueBuf) - 1);
			}
		}

		PD8_SET (PD11_MIRROR_ALLIED);
		PD8_SET (PD8_MIRROR_CALM_TALK);
		AddEscortShips (HUMAN_SHIP, 1);
		DrawSISMessage ("MIRROR WINGMAN JOINED FLEET!");
		NPCPhrase (ABOUT_US);
		if (nFound > 0)
		{
			snprintf (detail, sizeof detail,
					"\nYou actually followed my footprints -- %s -- and refused to repeat my mistake!\nSynchronizing phase clocks now. My phase-silver Mirror %s is locking onto your wing for the plunge into Under-Space!",
					clueBuf, GLOBAL_SIS (ShipName));
		}
		else
		{
			snprintf (detail, sizeof detail,
					"\nYou slipped in quiet without even chasing my footprints across the Drift -- and still refused to repeat my mistake!\nSynchronizing phase clocks now. My phase-silver Mirror %s is locking onto your wing for the plunge into Under-Space!",
					GLOBAL_SIS (ShipName));
		}
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/pd18_mirror_sync.ogg", detail);
		setSegue (Segue_peace);
		return;
	}
	else if (PLAYER_SAID (R, why_flee))
	{
		UNICODE detail[280];
		NPCPhrase (FLEE_BECAUSE);
		if (PD5_HAS (PD5_KRAG_MERC_DEAL) || !PD8_IsStealthHull ())
		{
			snprintf (detail, sizeof detail,
					"\nYour %s is running loud at Echo %d -- just like I was when the Stillness locked onto me. Keep your wits sharp in Under-Space, or quiet your hull before the dive!",
					GLOBAL_SIS (ShipName), PD5_GetEchoLevel ());
		}
		else
		{
			snprintf (detail, sizeof detail,
					"\nYou brought the %s in hushed at Echo %d -- and tracked %d of my footprints across the Drift. You're already walking a wiser line than I did.",
					GLOBAL_SIS (ShipName), PD5_GetEchoLevel (), PD11_GetMirrorClueCount ());
		}
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/pd18_mirror_echo_comment.ogg", detail);

		DISABLE_PHRASE (why_flee);
	}
	else if (PLAYER_SAID (R, what_happens_now))
	{
		NPCPhrase (HAPPENS_NOW);

		DISABLE_PHRASE (what_happens_now);
	}
	else if (PLAYER_SAID (R, what_about_you))
	{
		NPCPhrase (ABOUT_US);

		DISABLE_PHRASE (what_about_you);
	}

	if (GET_GAME_STATE (URQUAN_PROTECTING_SAMATRA)
			&& !PD8_HAS (PD11_MIRROR_ALLIED)
			&& (PD11_GetMirrorClueCount () >= 1 || PD8_HAS (PD11_TAALO_MET) || PD8_IsStealthHull ()))
	{
		snprintf (pd11_lbl_mirror_ally, sizeof pd11_lbl_mirror_ally,
				"Synchronize our timelines -- fly beside me into Under-Space as my Mirror Wingman!");
		DoResponsePhrase (PD11_R_MIRROR_ALLY, LoserUrquan, pd11_lbl_mirror_ally);
	}
	if (PHRASE_ENABLED (why_flee))
		Response (why_flee, LoserUrquan);
	if (PHRASE_ENABLED (what_happens_now))
		Response (what_happens_now, LoserUrquan);
	if (PHRASE_ENABLED (what_about_you))
		Response (what_about_you, LoserUrquan);
	Response (bye_wars_over, CombatIsInevitable);
}

static void
Intro (void)
{
	DWORD GrpOffs;

	if (EXTENDED)
	{
		/* custom portrait */
		/* custom portrait */
	}

	if (LOBYTE (GLOBAL (CurrentActivity)) == WON_LAST_BATTLE)
	{
		NPCPhrase (OUT_TAKES);

		setSegue (Segue_peace);
		return;
	}

	GrpOffs = GET_GAME_STATE (URQUAN_PROBE_GRPOFFS);
	if (LOBYTE (GLOBAL (CurrentActivity)) == IN_INTERPLANETARY
			&& GLOBAL (BattleGroupRef)
			&& GLOBAL (BattleGroupRef) == GrpOffs)
	{
		NPCPhrase (SEND_MESSAGE);
		SET_GAME_STATE (PROBE_MESSAGE_DELIVERED, 1);
	}
	else if (GET_GAME_STATE (PLAYER_HYPNOTIZED))
	{
		SetCommIntroMode (CIM_FADE_IN_SCREEN, ONE_SECOND * 5);
		PD15_AppendReactiveGreeting (PD15_FAC_URQUAN);
		UrquanHypno ((RESPONSE_REF)0);
	}
	else
	{
		BYTE NumVisits;

		if (!GET_GAME_STATE (URQUAN_SENSES_EVIL)
				&& GET_GAME_STATE (TALKING_PET_ON_SHIP))
		{
			NPCPhrase (SENSE_EVIL);
			SET_GAME_STATE (URQUAN_SENSES_EVIL, 1);
		}

		GrpOffs = GET_GAME_STATE (COLONY_GRPOFFS);
		if (LOBYTE (GLOBAL (CurrentActivity)) == IN_INTERPLANETARY
				&& GLOBAL (BattleGroupRef)
				&& GLOBAL (BattleGroupRef) == GrpOffs)
		{
			NPCPhrase (CAUGHT_YA);

			setSegue (Segue_hostile);
			return;
		}

		GrpOffs = GET_GAME_STATE (SAMATRA_GRPOFFS);
		if (GET_GAME_STATE (URQUAN_PROTECTING_SAMATRA)
				&& (PD8_IsStealthHull ()
				|| PD11_GetMirrorClueCount () >= 2
				|| PD8_HAS (PD11_TAALO_MET)))
		{
			/* Pale Drift 8.0/11.0: Low-Echo Stealth OR Mirror Footprints OR Taalo Shield unlocks calm Mirror Vanguard parley! */
			PD8_SET (PD8_MIRROR_CALM_TALK);
			PD5_SET (PD5_SHADOW_SPIRE_SEEN);
			SET_GAME_STATE (AWARE_OF_SAMATRA, 1);
			NPCPhrase (INIT_FLEE_HUMAN);
			LoserUrquan ((RESPONSE_REF)0);
		}
		else if (LOBYTE (GLOBAL (CurrentActivity)) == IN_INTERPLANETARY
				&& GLOBAL (BattleGroupRef)
				&& GLOBAL (BattleGroupRef) == GrpOffs)
		{
			NPCPhrase (HELLO_SAMATRA);

			SET_GAME_STATE (AWARE_OF_SAMATRA, 1);
			setSegue (Segue_hostile);
		}
		else
		{
			NumVisits = GET_GAME_STATE (URQUAN_VISITS);
			if (PD8_HAS (PD11_TAALO_URQUAN_HEALED))
			{
				PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/pd19_kael_allied_hello.ogg",
						"Living Taalo harmony still rings across our bronze decks, Captain! Our Anchorite dreadnoughts stand beside your flagship whenever you call.");
				PD15_AppendReactiveGreeting (PD15_FAC_URQUAN);
				NormalUrquan ((RESPONSE_REF)0);
			}
			else if (!GET_GAME_STATE (KOHR_AH_FRENZY))
			{
				switch (NumVisits++)
				{
					case 0:
						NPCPhrase (INIT_HELLO);
						break;
					case 1:
						NPCPhrase (SUBSEQUENT_HELLO_1);
						break;
					case 2:
						NPCPhrase (SUBSEQUENT_HELLO_2);
						break;
					case 3:
						NPCPhrase (SUBSEQUENT_HELLO_3);
						break;
					case 4:
						NPCPhrase (SUBSEQUENT_HELLO_4);
						--NumVisits;
						break;
				}

				PD15_AppendReactiveGreeting (PD15_FAC_URQUAN);
				NormalUrquan ((RESPONSE_REF)0);
			}
			else
			{
				switch (NumVisits++)
				{
					case 0:
						NPCPhrase (INIT_FLEE_HUMAN);
						LoserUrquan ((RESPONSE_REF)0);
						break;
					case 1:
						NPCPhrase (SUBSEQUENT_FLEE_HUMAN);
						setSegue (Segue_peace);
						--NumVisits;
						break;
				}
			}
			SET_GAME_STATE (URQUAN_VISITS, NumVisits);
		}
	}
}

static COUNT
uninit_urquan (void)
{
	luaUqm_comm_uninit ();
	return (0);
}

static void
post_urquan_enc (void)
{
	SET_GAME_STATE (PLAYER_HYPNOTIZED, 0);
}

LOCDATA*
init_urquan_comm (void)
{
	LOCDATA *retval;

	DWORD GrpOffs;

	urquan_desc.init_encounter_func = Intro;
	urquan_desc.post_encounter_func = post_urquan_enc;
	urquan_desc.uninit_encounter_func = uninit_urquan;

	luaUqm_comm_init (NULL, NULL_RESOURCE);

	urquan_desc.AlienTextBaseline.x = TEXT_X_OFFS + (SIS_TEXT_WIDTH >> 1);
	urquan_desc.AlienTextBaseline.y = 0;
	urquan_desc.AlienTextWidth = SIS_TEXT_WIDTH - RES_SCALE (16);

	GrpOffs = GET_GAME_STATE (URQUAN_PROBE_GRPOFFS);
	
	// use alternate "Probe" track if available
	if ((LOBYTE (GLOBAL (CurrentActivity)) == IN_INTERPLANETARY
			&& GLOBAL (BattleGroupRef)
			&& GLOBAL (BattleGroupRef) == GrpOffs))
		altResFlags |= USE_ALT_SONG;

	if (EXTENDED)
		altResFlags |= USE_ALT_COLORMAP;

	if (GET_GAME_STATE (PLAYER_HYPNOTIZED)
			|| PD8_HAS (PD11_TAALO_URQUAN_HEALED)
			|| LOBYTE (GLOBAL (CurrentActivity)) == WON_LAST_BATTLE
			|| (GET_GAME_STATE (URQUAN_PROTECTING_SAMATRA)
				&& (PD8_IsStealthHull ()
				|| PD11_GetMirrorClueCount () >= 1
				|| PD8_HAS (PD11_TAALO_MET)))
			|| (LOBYTE (GLOBAL (CurrentActivity)) == IN_INTERPLANETARY
			&& GLOBAL (BattleGroupRef)
			&& GLOBAL (BattleGroupRef) == GrpOffs))
	{
		setSegue (Segue_peace);
	}
	else
	{
		setSegue (Segue_hostile);
	}
	retval = &urquan_desc;

	return (retval);
}
