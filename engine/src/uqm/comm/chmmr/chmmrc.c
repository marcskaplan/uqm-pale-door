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
#include "uqm/hyper.h"
			// for SOL_X/SOL_Y
#include "../../nameref.h"
			// JMS_GFX: For LoadGraphic 
#include "../../planets/planets.h"
			// For MIN_MOON_RADIUS
// JSD it needs starmap.h to find SOL
#include "../../starmap.h"


static LOCDATA chmmr_desc =
{
	CHMMR_CONVERSATION, /* AlienConv */
	NULL, /* init_encounter_func */
	NULL, /* post_encounter_func */
	NULL, /* uninit_encounter_func */
	CHMMR_PMAP_ANIM, /* AlienFrame */
	CHMMR_FONT, /* AlienFont */
	WHITE_COLOR_INIT, /* AlienTextFColor */
	BLACK_COLOR_INIT, /* AlienTextBColor */
	{0, 0}, /* AlienTextBaseline */
	0, /* SIS_TEXT_WIDTH - 16, */ /* AlienTextWidth */
	ALIGN_CENTER, /* AlienTextAlign */
	VALIGN_TOP, /* AlienTextValign */
	CHMMR_COLOR_MAP, /* AlienColorMap */
	CHMMR_MUSIC, /* AlienSong */
	{
		NULL_RESOURCE, /* AlienAltFrame */
		NULL_RESOURCE, /* AlienAltColorMap */
		CHMMR_PROCESS_MUSIC, /* AlienAltSong */
	},
	CHMMR_CONVERSATION_PHRASES, /* PlayerPhrases */
	0, /* NumAnimations (custom Lattice Architects portrait) */
	{ /* AlienAmbientArray (unused) */
		{
			0, 0, 0, 0, 0, 0, 0, 0,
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

static FILTER_DESC chmmr_filters =
{
	3, /* Number of filters */
	{ /* Filter array */
		{
			1, /* Color index */
			1, /* Opacity index */
			-1, /* Frame index */
			DRAW_GRAYSCALE, /* DrawKind*/
			0, /* Flags */
		},
		{
			0, /* Color index */
			3, /* Opacity index */
			-1, /* Frame index */
			DRAW_OVERLAY, /* DrawKind*/
			0, /* Flags */
		},
		{
			0, /* Color index */
			2, /* Opacity index */
			-1, /* Frame index */
			DRAW_ALPHA, /* DrawKind*/
			0, /* Flags */
		},
	}
};

static void
ExitConversation (RESPONSE_REF R)
{
	setSegue (Segue_peace);

	if (PLAYER_SAID (R, bye))
		NPCPhrase (GOODBYE);
	else if (PLAYER_SAID (R, bye_shielded))
		NPCPhrase (GOODBYE_SHIELDED);
	else if (PLAYER_SAID (R, bye_after_bomb))
		NPCPhrase (GOODBYE_AFTER_BOMB);
	else if (PLAYER_SAID (R, proceed))
	{
		int i;

		NPCPhrase (TAKE_2_WEEKS);

		SetRaceAllied (CHMMR_SHIP, TRUE);
		PushBackStillness (50);

		SET_GAME_STATE (CHMMR_HOME_VISITS, 0);
		SET_GAME_STATE (CHMMR_STACK, 0);
		SET_GAME_STATE (CHMMR_BOMB_STATE, 2);
		SET_GAME_STATE (UTWIG_BOMB_ON_SHIP, 0);

		/* Preserve up to 6 of the Captain's installed modules in aft bays 10..15,
		 * keeping Landers, Storage Bays, Crew, Cargo, and Krell Precursor tech intact! */
		{
			BYTE kept[6];
			int nKept = 0;
			BOOLEAN hasCrewPod = FALSE;
			BOOLEAN hasFuelTank = FALSE;
			COUNT crewCap, storeCap;
			DWORD fuelCap;

			for (i = 0; i < NUM_MODULE_SLOTS && nKept < 6; ++i)
			{
				BYTE mod = GLOBAL_SIS (ModuleSlots[i]);
				if (IS_VALID_MODULE (mod) && mod >= BOMB_MODULE_0 + NUM_BOMB_MODULES)
					kept[nKept++] = mod;
			}
			for (i = NUM_BOMB_MODULES; i < NUM_MODULE_SLOTS && nKept < 6; ++i)
			{
				BYTE mod = GLOBAL_SIS (ModuleSlots[i]);
				if (IS_VALID_MODULE (mod) && mod < BOMB_MODULE_0)
					kept[nKept++] = mod;
			}
			for (i = 0; i < NUM_BOMB_MODULES && nKept < 6; ++i)
			{
				BYTE mod = GLOBAL_SIS (ModuleSlots[i]);
				if (IS_VALID_MODULE (mod) && mod < BOMB_MODULE_0)
					kept[nKept++] = mod;
			}
			for (i = 0; i < (COUNT)nKept; ++i)
			{
				if (kept[i] == CREW_POD)
					hasCrewPod = TRUE;
				if (kept[i] == FUEL_TANK || kept[i] == HIGHEFF_FUELSYS)
					hasFuelTank = TRUE;
			}
			if (!hasCrewPod && nKept < 6)
				kept[nKept++] = CREW_POD;
			if (!hasFuelTank && nKept < 6)
				kept[nKept++] = HIGHEFF_FUELSYS;

			for (i = 0; i < 6; ++i)
				GLOBAL_SIS (ModuleSlots[NUM_BOMB_MODULES + i]) =
						(i < (COUNT)nKept) ? kept[i] : (EMPTY_SLOT + 2);

			if (GLOBAL_SIS (NumLanders) == 0)
				GLOBAL_SIS (NumLanders) = 1;

			for (i = 0; i < NUM_DRIVE_SLOTS; ++i)
				GLOBAL_SIS (DriveSlots[i]) = FUSION_THRUSTER;
			for (i = 0; i < NUM_JET_SLOTS; ++i)
				GLOBAL_SIS (JetSlots[i]) = TURNING_JETS;
			PD16_SET_DAMAGED_SLOTS (0);
			GLOBAL_SIS (ModuleSlots[0]) = BOMB_MODULE_4;
			GLOBAL_SIS (ModuleSlots[1]) = BOMB_MODULE_5;
			GLOBAL_SIS (ModuleSlots[2]) = BOMB_MODULE_3;
			GLOBAL_SIS (ModuleSlots[3]) = BOMB_MODULE_1;
			GLOBAL_SIS (ModuleSlots[4]) = BOMB_MODULE_0;
			GLOBAL_SIS (ModuleSlots[5]) = BOMB_MODULE_1;
			GLOBAL_SIS (ModuleSlots[6]) = BOMB_MODULE_3;
			GLOBAL_SIS (ModuleSlots[7]) = BOMB_MODULE_4;
			GLOBAL_SIS (ModuleSlots[8]) = BOMB_MODULE_5;
			GLOBAL_SIS (ModuleSlots[9]) = BOMB_MODULE_2;

			crewCap = GetCrewPodCapacity ();
			if (crewCap == 0 && nKept > 0)
			{
				GLOBAL_SIS (ModuleSlots[NUM_MODULE_SLOTS - 1]) = CREW_POD;
				crewCap = GetCrewPodCapacity ();
			}
			if (GLOBAL_SIS (CrewEnlisted) == 0 && crewCap > 0)
				GLOBAL_SIS (CrewEnlisted) = CREW_POD_CAPACITY;
			else if (GLOBAL_SIS (CrewEnlisted) > crewCap)
				GLOBAL_SIS (CrewEnlisted) = crewCap;

			fuelCap = GetFuelTankCapacity ();
			if (GLOBAL_SIS (FuelOnBoard) < FUEL_RESERVE)
				GLOBAL_SIS (FuelOnBoard) = FUEL_RESERVE;
			if (GLOBAL_SIS (FuelOnBoard) > fuelCap)
				GLOBAL_SIS (FuelOnBoard) = fuelCap;

			storeCap = GetStorageBayCapacity ();
			if (GLOBAL_SIS (TotalElementMass) > storeCap)
			{
				COUNT excess = GLOBAL_SIS (TotalElementMass) - storeCap;
				DeltaSISGauges (0, 0, excess * 6);
				for (i = 0; i < NUM_ELEMENT_CATEGORIES && excess > 0; ++i)
				{
					COUNT take = (GLOBAL_SIS (ElementAmounts[i]) > excess)
							? excess : GLOBAL_SIS (ElementAmounts[i]);
					GLOBAL_SIS (ElementAmounts[i]) -= take;
					GLOBAL_SIS (TotalElementMass) -= take;
					excess -= take;
				}
			}
		}

#define EARTH_INDEX 2 /* Lantern Prime slot */
		GLOBAL_SIS (log_x) = UNIVERSE_TO_LOGX (plot_map[SOL_DEFINED].star_pt.x);
		GLOBAL_SIS (log_y) = UNIVERSE_TO_LOGY (plot_map[SOL_DEFINED].star_pt.y);
		GLOBAL (ShipFacing) = 1;
		GLOBAL (ip_planet) = EARTH_INDEX + 1;
		GLOBAL (in_orbit) = 0;
		GLOBAL (ip_location.x) = EARTH_OUTER_X;
		GLOBAL (ip_location.y) = EARTH_OUTER_Y;

		if (GET_GAME_STATE (STARBASE_AVAILABLE))
		{
			GLOBAL (ShipStamp.origin.x) = RES_SCALE (ORIG_SIS_SCREEN_WIDTH >> 1)
					+ COSINE (HALF_CIRCLE + QUADRANT, MIN_MOON_RADIUS);
			GLOBAL (ShipStamp.origin.y) = RES_SCALE (ORIG_SIS_SCREEN_HEIGHT >> 1)
					+ SINE (HALF_CIRCLE + QUADRANT, MIN_MOON_RADIUS >> 1);
		}
	}
	else if (PLAYER_SAID (R, perhaps_not_install))
	{
		NPCPhrase (YES);

		NPCPhrase (GOODBYE);
	}
}

static void
NotReady (RESPONSE_REF R)
{
	if (R == 0)
		NPCPhrase (RETURN_WHEN_READY);
	else if (PLAYER_SAID (R, further_assistance))
	{
		NPCPhrase (NO_FURTHER_ASSISTANCE);

		DISABLE_PHRASE (further_assistance);
	}
	else if (PLAYER_SAID (R, tech_help))
	{
		NPCPhrase (USE_OUR_SHIPS_BEFORE);

		SetRaceAllied (CHMMR_SHIP, TRUE);
	}
	else if (PLAYER_SAID (R, where_weapon))
	{
		NPCPhrase (PRECURSOR_WEAPON);

		DISABLE_PHRASE (where_weapon);
	}
	else if (PLAYER_SAID (R, where_distraction))
	{
		NPCPhrase (PSYCHIC_WEAPONRY);

		DISABLE_PHRASE (where_distraction);
	}

	if (CheckAlliance (CHMMR_SHIP) != GOOD_GUY)
		Response (tech_help, NotReady);
	else if (PHRASE_ENABLED (further_assistance))
		Response (further_assistance, NotReady);
	if (PHRASE_ENABLED (where_weapon) && !GET_GAME_STATE (UTWIG_BOMB_ON_SHIP))
		Response (where_weapon, NotReady);
	if (PHRASE_ENABLED (where_distraction)
			&& !GET_GAME_STATE (TALKING_PET_ON_SHIP)
			&& !PD5_HAS (PD5_JAMMER_DECODED)
			&& !GET_GAME_STATE (URQUAN_MESSED_UP)
			&& !GET_GAME_STATE (TAALO_PROTECTOR_ON_SHIP)
			&& !PD8_HAS (PD11_TAALO_MET))
		Response (where_distraction, NotReady);
	PD15_OfferGossip (PD15_FAC_CHMMR, NotReady);
	Response (bye, ExitConversation);
}

static void
ImproveBomb (RESPONSE_REF R)
{
	if (R == 0)
		NPCPhrase (WE_WILL_IMPROVE_BOMB);
	else if (PLAYER_SAID (R, what_now))
	{
		NPCPhrase (MODIFY_VESSEL);

		DISABLE_PHRASE (what_now);
	}
	else if (PLAYER_SAID (R, wont_hurt_my_ship))
	{
		NPCPhrase (WILL_DESTROY_IT);

		DISABLE_PHRASE (wont_hurt_my_ship);
	}
	else if (PLAYER_SAID (R, bummer_about_my_ship))
	{
		NPCPhrase (DEAD_SILENCE);

		DISABLE_PHRASE (bummer_about_my_ship);
	}
	else if (PLAYER_SAID (R, other_assistance))
	{
		NPCPhrase (USE_OUR_SHIPS_AFTER);

		SetRaceAllied (CHMMR_SHIP, TRUE);
	}

	if (PHRASE_ENABLED (what_now))
		Response (what_now, ImproveBomb);
	else if (PHRASE_ENABLED (wont_hurt_my_ship))
		Response (wont_hurt_my_ship, ImproveBomb);
	else if (PHRASE_ENABLED (bummer_about_my_ship))
		Response (bummer_about_my_ship, ImproveBomb);
	if (CheckAlliance (CHMMR_SHIP) != GOOD_GUY)
		Response (other_assistance, ImproveBomb);
	Response (proceed, ExitConversation);
	Response (perhaps_not_install, ExitConversation);
}

static void
ChmmrFree (RESPONSE_REF R)
{
	if (R == 0
			|| PLAYER_SAID (R, i_am_captain)
			|| PLAYER_SAID (R, i_am_savior)
			|| PLAYER_SAID (R, i_am_silly))
	{
		NPCPhrase (WHY_HAVE_YOU_FREED_US);
		AlienTalkSegue ((COUNT)~0);
		SET_GAME_STATE (CHMMR_EMERGING, 0);

		Response (serious_1, ChmmrFree);
		Response (serious_2, ChmmrFree);
		Response (silly, ChmmrFree);
	}
	else
	{
		NPCPhrase (WILL_HELP_ANALYZE_LOGS);

		if (GET_GAME_STATE (AWARE_OF_SAMATRA))
			NPCPhrase (YOU_KNOW_SAMATRA);
		else
		{
			NPCPhrase (DONT_KNOW_ABOUT_SAMATRA);

			SET_GAME_STATE (AWARE_OF_SAMATRA, 1);
		}

		if (GET_GAME_STATE (TALKING_PET_ON_SHIP)
				|| PD5_HAS (PD5_JAMMER_DECODED)
				|| GET_GAME_STATE (URQUAN_MESSED_UP)
				|| GET_GAME_STATE (TAALO_PROTECTOR_ON_SHIP)
				|| PD8_HAS (PD11_TAALO_MET))
			NPCPhrase (HAVE_TALKING_PET);
		else
			NPCPhrase (NEED_DISTRACTION);

		if (GET_GAME_STATE (UTWIG_BOMB_ON_SHIP))
			NPCPhrase (HAVE_BOMB);
		else
			NPCPhrase (NEED_WEAPON);

		if ((!GET_GAME_STATE (TALKING_PET_ON_SHIP)
				&& !PD5_HAS (PD5_JAMMER_DECODED)
				&& !GET_GAME_STATE (URQUAN_MESSED_UP)
				&& !GET_GAME_STATE (TAALO_PROTECTOR_ON_SHIP)
				&& !PD8_HAS (PD11_TAALO_MET))
				|| !GET_GAME_STATE (UTWIG_BOMB_ON_SHIP))
			NotReady ((RESPONSE_REF)0);
		else
			ImproveBomb ((RESPONSE_REF)0);
	}
}

static void ChmmrShielded (RESPONSE_REF R);

static void
ChmmrAdvice (RESPONSE_REF R)
{
	BYTE AdviceLeft;

	if (PLAYER_SAID (R, need_advice))
		NPCPhrase (WHAT_ADVICE);
	else if (PLAYER_SAID (R, how_defeat_urquan))
	{
		NPCPhrase (DEFEAT_LIKE_SO);

		SET_GAME_STATE (CHMMR_BOMB_STATE, 1);
		DISABLE_PHRASE (how_defeat_urquan);
	}
	else if (PLAYER_SAID (R, what_about_tpet))
	{
		NPCPhrase (SCARY_BUT_USEFUL);

		DISABLE_PHRASE (what_about_tpet);
	}
	else if (PLAYER_SAID (R, what_about_bomb))
	{
		NPCPhrase (ABOUT_BOMB);

		DISABLE_PHRASE (what_about_bomb);
	}
	else if (PLAYER_SAID (R, what_about_sun_device))
	{
		NPCPhrase (ABOUT_SUN_DEVICE);

		DISABLE_PHRASE (what_about_sun_device);
	}
	else if (PLAYER_SAID (R, what_about_samatra))
	{
		NPCPhrase (ABOUT_SAMATRA);

		DISABLE_PHRASE (what_about_samatra);
	}

	AdviceLeft = 0;
	if (PHRASE_ENABLED (how_defeat_urquan))
	{
		Response (how_defeat_urquan, ChmmrAdvice);
		AdviceLeft = TRUE;
	}
	if (PHRASE_ENABLED (what_about_tpet)
			&& (GET_GAME_STATE (TALKING_PET_ON_SHIP) || PD5_HAS (PD5_JAMMER_DECODED)))
	{
		Response (what_about_tpet, ChmmrAdvice);
		AdviceLeft = TRUE;
	}
	if (PHRASE_ENABLED (what_about_bomb) && GET_GAME_STATE (UTWIG_BOMB_ON_SHIP))
	{
		Response (what_about_bomb, ChmmrAdvice);
		AdviceLeft = TRUE;
	}
	if (PHRASE_ENABLED (what_about_sun_device) && PD5_BEACONS_COUNT () >= 2)
	{
		Response (what_about_sun_device, ChmmrAdvice);
		AdviceLeft = TRUE;
	}
	if (PHRASE_ENABLED (what_about_samatra) && GET_GAME_STATE (AWARE_OF_SAMATRA))
	{
		Response (what_about_samatra, ChmmrAdvice);
		AdviceLeft = TRUE;
	}
	Response (enough_advice, ChmmrShielded);

	if (!AdviceLeft)
		DISABLE_PHRASE (need_advice);
}

static void
ChmmrShielded (RESPONSE_REF R)
{
	if (PLAYER_SAID (R, find_out_whats_up))
	{
		NPCPhrase (HYBRID_PROCESS);

		DISABLE_PHRASE (find_out_whats_up);
	}
	else if (PLAYER_SAID (R, need_help))
	{
		NPCPhrase (CANT_HELP);

		SET_GAME_STATE (CHMMR_STACK, 1);
	}
	else if (PLAYER_SAID (R, why_no_help))
	{
		NPCPhrase (LONG_TIME);

		SET_GAME_STATE (CHMMR_STACK, 2);
	}
	else if (PLAYER_SAID (R, what_if_more_energy))
	{
		NPCPhrase (DANGER_TO_US);

		SET_GAME_STATE (CHMMR_STACK, 3);
	}
	else if (PLAYER_SAID (R, enough_advice))
		NPCPhrase (OK_ENOUGH_ADVICE);

	switch (GET_GAME_STATE (CHMMR_STACK))
	{
		case 0:
			Response (need_help, ChmmrShielded);
			break;
		case 1:
			Response (why_no_help, ChmmrShielded);
			break;
		case 2:
			Response (what_if_more_energy, ChmmrShielded);
			break;
	}
	if (PHRASE_ENABLED (find_out_whats_up))
		Response (find_out_whats_up, ChmmrShielded);
	if (PHRASE_ENABLED (need_advice))
	{
		Response (need_advice, ChmmrAdvice);
	}
	PD21_OfferBarterMenu (PD21_HUB_ARCHITECTS, ChmmrShielded);
	PD15_OfferGossip (PD15_FAC_CHMMR, ChmmrShielded);
	Response (bye_shielded, ExitConversation);
}

static void
AfterBomb (RESPONSE_REF R)
{
	if (PLAYER_SAID (R, whats_up_after_bomb))
	{
		if (GET_GAME_STATE (CHMMR_STACK))
			NPCPhrase (GENERAL_INFO_AFTER_BOMB_2);
		else
		{
			NPCPhrase (GENERAL_INFO_AFTER_BOMB_1);

			SET_GAME_STATE (CHMMR_STACK, 1);
		}

		DISABLE_PHRASE (whats_up_after_bomb);
	}
	else if (PLAYER_SAID (R, what_do_after_bomb))
	{
		NPCPhrase (DO_AFTER_BOMB);

		DISABLE_PHRASE (what_do_after_bomb);
	}

	if (PHRASE_ENABLED (whats_up_after_bomb))
		Response (whats_up_after_bomb, AfterBomb);
	if (PHRASE_ENABLED (what_do_after_bomb))
		Response (what_do_after_bomb, AfterBomb);
	PD21_OfferBarterMenu (PD21_HUB_ARCHITECTS, AfterBomb);
	PD15_OfferGossip (PD15_FAC_CHMMR, AfterBomb);
	Response (bye_after_bomb, ExitConversation);
}

static void
Intro (void)
{
	BYTE NumVisits;

	if (GET_GAME_STATE (CHMMR_BOMB_STATE) >= 2)
	{
		NumVisits = GET_GAME_STATE (CHMMR_HOME_VISITS);
		switch (NumVisits++)
		{
			case 0:
				NPCPhrase (HELLO_AFTER_BOMB_1);
				break;
			case 1:
				NPCPhrase (HELLO_AFTER_BOMB_2);
				--NumVisits;
				break;
		}
		SET_GAME_STATE (CHMMR_HOME_VISITS, NumVisits);

		PD15_AppendReactiveGreeting (PD15_FAC_CHMMR);
		AfterBomb ((RESPONSE_REF)0);
	}
	else if (GET_GAME_STATE (CHMMR_UNLEASHED))
	{
		if (!GET_GAME_STATE (UTWIG_BOMB_ON_SHIP))
			{
			PD15_AppendReactiveGreeting (PD15_FAC_CHMMR);
			NotReady ((RESPONSE_REF)0);
			}
		else
		{
			NPCPhrase (YOU_ARE_READY);

			PD15_AppendReactiveGreeting (PD15_FAC_CHMMR);
			ImproveBomb ((RESPONSE_REF)0);
		}
	}
	else
	{
		NumVisits = GET_GAME_STATE (CHMMR_HOME_VISITS);
		if (!GET_GAME_STATE (CHMMR_EMERGING))
		{
			// Run filter for HD
			if (IS_HD)
				EngageFilters (&chmmr_filters);

			CommData.AlienColorMap = SetAbsColorMapIndex (
					CommData.AlienColorMap, 1
				);

			switch (NumVisits++)
			{
				case 0:
					NPCPhrase (WHY_YOU_HERE_1);
					break;
				case 1:
					NPCPhrase (WHY_YOU_HERE_2);
					break;
				case 2:
					NPCPhrase (WHY_YOU_HERE_3);
					break;
				case 3:
					NPCPhrase (WHY_YOU_HERE_4);
					--NumVisits;
					break;
			}

			PD15_AppendReactiveGreeting (PD15_FAC_CHMMR);
			ChmmrShielded ((RESPONSE_REF)0);
		}
		else
		{
			SetCommIntroMode (CIM_FADE_IN_SCREEN, ONE_SECOND * 2);
			NPCPhrase (WE_ARE_FREE);

			if (NumVisits)
			{
				PD15_AppendReactiveGreeting (PD15_FAC_CHMMR);
				ChmmrFree ((RESPONSE_REF)0);
				NumVisits = 0;
			}
			else
			{
				NPCPhrase (WHO_ARE_YOU);

				Response (i_am_captain, ChmmrFree);
				Response (i_am_savior, ChmmrFree);
				Response (i_am_silly, ChmmrFree);
			}

			SET_GAME_STATE (CHMMR_UNLEASHED, 1);

			// Setup a Chmmr sphere-of-influence, now that they're out
			// of their shell.  EncounterPercent for the Chmmr is 0,
			// so this is purely decorative.
			if (EXTENDED)
			{
				HFLEETINFO hChmmr = GetStarShipFromIndex (
						&GLOBAL (avail_race_q), CHMMR_SHIP);
				FLEET_INFO *ChmmrPtr = LockFleetInfo (
						&GLOBAL (avail_race_q), hChmmr);

				if (ChmmrPtr)
				{
					ChmmrPtr->actual_strength =
							986 / SPHERE_RADIUS_INCREMENT * 2;
					ChmmrPtr->loc = SeedFleetLocation (ChmmrPtr, plot_map,
							HOME);
					StartSphereTracking (CHMMR_SHIP);
				}
				UnlockFleetInfo (&GLOBAL (avail_race_q), hChmmr);
			}
		}
		SET_GAME_STATE (CHMMR_HOME_VISITS, NumVisits);

		SetHomeworldKnown (CHMMR_HOME);
	}
}

static COUNT
uninit_chmmr (void)
{
	luaUqm_comm_uninit ();
	return (0);
}

static void
post_chmmr_enc (void)
{
	// nothing defined so far
}

LOCDATA*
init_chmmr_comm (void)
{
	LOCDATA *retval;

	chmmr_desc.init_encounter_func = Intro;
	chmmr_desc.post_encounter_func = post_chmmr_enc;
	chmmr_desc.uninit_encounter_func = uninit_chmmr;

	luaUqm_comm_init (NULL, NULL_RESOURCE);
			// Initialise Lua for string interpolation. This will be
			// generalised in the future.

	// use alternate "Process Complete" track if available
	if (GET_GAME_STATE (CHMMR_UNLEASHED)
			|| GET_GAME_STATE (CHMMR_EMERGING))
		altResFlags |= USE_ALT_SONG;

	chmmr_desc.AlienTextBaseline.x = TEXT_X_OFFS + (SIS_TEXT_WIDTH >> 1);
	chmmr_desc.AlienTextBaseline.y = 0;
	chmmr_desc.AlienTextWidth = SIS_TEXT_WIDTH - RES_SCALE (16);

	setSegue (Segue_peace);
	retval = &chmmr_desc;

	return (retval);
}
