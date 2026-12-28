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
#include "../comandr/resinst.h"
#include "strings.h"
#include "options.h"
#include "uqm/lua/luacomm.h"
#include "uqm/build.h"
#include "uqm/setup.h"
#include "uqm/shipcont.h"
#include "uqm/sis.h"
		// for DeltaSISGauges()
#include "libs/graphics/gfx_common.h"
#include "libs/mathlib.h"
#include "libs/inplib.h"
#include "uqm/oscill.h"
#include "uqm/pd21_barter.h"
#include "uqm/nameref.h"
#include "uqm/controls.h"
#include "uqm/pd9_wonders.h"
#include "uqm/pd15_world_depth.h"
#include "libs/sound/trackplayer.h"
#include <stdio.h>


static void TellMission (RESPONSE_REF R);
static void SellMinerals (RESPONSE_REF R);
static void DoLanternChassisBay (RESPONSE_REF R);


static LOCDATA commander_desc =
{
	COMMANDER_CONVERSATION, /* AlienConv */
	NULL, /* init_encounter_func */
	NULL, /* post_encounter_func */
	NULL, /* uninit_encounter_func */
	COMMANDER_PMAP_ANIM, /* AlienFrame */
	COMMANDER_FONT, /* AlienFont */
	WHITE_COLOR_INIT, /* AlienTextFColor */
	BLACK_COLOR_INIT, /* AlienTextBColor */
	{0, 0}, /* AlienTextBaseline */
	0, /* SIS_TEXT_WIDTH, */ /* AlienTextWidth */
	ALIGN_CENTER, /* AlienTextAlign */
	VALIGN_MIDDLE, /* AlienTextValign */
	COMMANDER_COLOR_MAP, /* AlienColorMap */
	COMMANDER_MUSIC, /* AlienSong */
	{
		COMMANDER_PMAP_ANIM_RED, /* AlienAltFrame */
		NULL_RESOURCE, /* AlienAltColorMap */
		STARBASE_ALT_MUSIC, /* AlienAltSong */
	},
	STARBASE_CONVERSATION_PHRASES, /* PlayerPhrases */
	0, /* NumAnimations (custom Laleel Lantern portrait) */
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

static DWORD CurBulletinMask;

static COUNT
DoSellMinerals (void)
{
	COUNT i;
	COUNT total = 0;
	BOOLEAN Sleepy = TRUE;

	FlushInput ();

	for (i = 0; i < NUM_ELEMENT_CATEGORIES; ++i)
	{
		COUNT amount;
		DWORD TimeIn = 0;

		if (i == 0)
		{
			DrawCargoStrings ((BYTE)~0, (BYTE)~0);
			TimeIn = GetTimeCounter () + ONE_SECOND / 2;
			while (GetTimeCounter () <= TimeIn)
			{
				if (AnyButtonPress (TRUE) ||
					(GLOBAL (CurrentActivity) & CHECK_ABORT))
				{
					Sleepy = FALSE;
					break;
				}
				UpdateDuty (FALSE);
			}

			if (Sleepy)
				DrawCargoStrings ((BYTE)0, (BYTE)0);
		}
		else if (Sleepy)
		{
			DrawCargoStrings ((BYTE)(i - 1), (BYTE)i);
		}

		if ((amount = GLOBAL_SIS (ElementAmounts[i])) != 0)
		{
			total += amount * GLOBAL (ElementWorth[i]);
			do
			{
				if (!Sleepy || AnyButtonPress (TRUE) ||
					(GLOBAL (CurrentActivity) & CHECK_ABORT))
				{
					Sleepy = FALSE;
					GLOBAL_SIS (ElementAmounts[i]) = 0;
					GLOBAL_SIS (TotalElementMass) -= amount;
					DeltaSISGauges (0, 0,
							amount * GLOBAL (ElementWorth[i]));
					break;
				}

				UpdateDuty (FALSE);

				--GLOBAL_SIS (ElementAmounts[i]);
				--GLOBAL_SIS (TotalElementMass);
				TaskSwitch ();
				DrawCargoStrings ((BYTE)i, (BYTE)i);
				ShowRemainingCapacity ();
				DeltaSISGauges (0, 0, GLOBAL(ElementWorth[i]));
			} while (--amount);
		}
		if (Sleepy)
		{
			TimeIn = GetTimeCounter () + (ONE_SECOND / 4);
			while (GetTimeCounter () <= TimeIn)
			{
				if (AnyButtonPress (TRUE) ||
					(GLOBAL (CurrentActivity) & CHECK_ABORT))
				{
					Sleepy = FALSE;
					break;
				}
				UpdateDuty (FALSE);
			}
		}
	}

	SleepThread (ONE_SECOND / 2);

	ClearSISRect (DRAW_SIS_DISPLAY);

	return total;
}

static RESPONSE_REF
EveryOnesACritic (COUNT total)
{
	RESPONSE_REF pStr = LIGHT_LOAD_A;

	if (total < 1000)
	{
		total = GET_GAME_STATE (LIGHT_MINERAL_LOAD);
		switch (total++)
		{
		case 0: pStr = LIGHT_LOAD_A; break;
		case 1: pStr = LIGHT_LOAD_B; break;
		case 2:
			// There are two separate sound samples in this case.
			pStr = LIGHT_LOAD_C0;
			//pStr2 = LIGHT_LOAD_C1; Kruzen: processed outside this func now
			break;
		case 3: pStr = LIGHT_LOAD_D; break;
		case 4: pStr = LIGHT_LOAD_E; break;
		case 5: pStr = LIGHT_LOAD_F; break;
		case 6: --total;
			pStr = LIGHT_LOAD_G;
			break;
		}
		SET_GAME_STATE (LIGHT_MINERAL_LOAD, total);
	}
	else if (total < 2500)
	{
		total = GET_GAME_STATE (MEDIUM_MINERAL_LOAD);
		switch (total++)
		{
		case 0: pStr = MEDIUM_LOAD_A; break;
		case 1: pStr = MEDIUM_LOAD_B; break;
		case 2: pStr = MEDIUM_LOAD_C; break;
		case 3: pStr = MEDIUM_LOAD_D; break;
		case 4: pStr = MEDIUM_LOAD_E; break;
		case 5: pStr = MEDIUM_LOAD_F; break;
		case 6:
			--total;
			pStr = MEDIUM_LOAD_G;
			break;
		}
		SET_GAME_STATE (MEDIUM_MINERAL_LOAD, total);
	}
	else
	{
		total = GET_GAME_STATE (HEAVY_MINERAL_LOAD);
		switch (total++)
		{
		case 0: pStr = HEAVY_LOAD_A; break;
		case 1: pStr = HEAVY_LOAD_B; break;
		case 2: pStr = HEAVY_LOAD_C; break;
		case 3: pStr = HEAVY_LOAD_D; break;
		case 4: pStr = HEAVY_LOAD_E; break;
		case 5: pStr = HEAVY_LOAD_F; break;
		case 6:
			--total;
			pStr = HEAVY_LOAD_G;
			break;
		}
		SET_GAME_STATE (HEAVY_MINERAL_LOAD, total);
	}

	return pStr;
}

static void
ByeBye (RESPONSE_REF R)
{
	(void) R;  // ignored

	CurBulletinMask |= GET_GAME_STATE (STARBASE_BULLETS);
	SET_GAME_STATE (STARBASE_BULLETS, CurBulletinMask);

	/* if (R == goodbye_starbase_commander) */
	if (GET_GAME_STATE (CHMMR_BOMB_STATE) >= 2)
		NPCPhrase (GOOD_LUCK_AGAIN);
	else
	{
		RESPONSE_REF pStr = 0;
		
		switch ((BYTE)TFB_Random () & 7)
		{
			case 0: pStr = NORMAL_GOODBYE_A; break;
			case 1: pStr = NORMAL_GOODBYE_B; break;
			case 2: pStr = NORMAL_GOODBYE_C; break;
			case 3: pStr = NORMAL_GOODBYE_D; break;
			case 4: pStr = NORMAL_GOODBYE_E; break;
			case 5: pStr = NORMAL_GOODBYE_F; break;
			case 6: pStr = NORMAL_GOODBYE_G; break;
			case 7: pStr = NORMAL_GOODBYE_H; break;
		}

		NPCPhrase (pStr);
	}
}

static void NeedInfo (RESPONSE_REF R);
static void TellHistory (RESPONSE_REF R);
static void AlienRaces (RESPONSE_REF R);

static BYTE stack0;
static BYTE stack1;
static BYTE stack2;
static BYTE stack3;

static void
AllianceInfo (RESPONSE_REF R)
{
#define ALLIANCE_SHOFIXTI (1 << 0)
#define ALLIANCE_YEHAT (1 << 1)
#define ALLIANCE_ARILOU (1 << 2)
#define ALLIANCE_CHENJESU (1 << 3)
#define ALLIANCE_MMRNMHRM (1 << 4)
#define ALLIANCE_SYREEN (1 << 5)
	static BYTE AllianceMask = 0;

	if (PLAYER_SAID (R, what_about_alliance))
	{
		NPCPhrase (WHICH_ALLIANCE);
		AllianceMask = 0;
	}
	else if (PLAYER_SAID (R, shofixti))
	{
		NPCPhrase (ABOUT_SHOFIXTI);
		AllianceMask |= ALLIANCE_SHOFIXTI;
	}
	else if (PLAYER_SAID (R, yehat))
	{
		NPCPhrase (ABOUT_YEHAT);
		AllianceMask |= ALLIANCE_YEHAT;
	}
	else if (PLAYER_SAID (R, arilou))
	{
		NPCPhrase (ABOUT_ARILOU);
		AllianceMask |= ALLIANCE_ARILOU;
	}
	else if (PLAYER_SAID (R, chenjesu))
	{
		NPCPhrase (ABOUT_CHENJESU);
		AllianceMask |= ALLIANCE_CHENJESU;
	}
	else if (PLAYER_SAID (R, mmrnmhrm))
	{
		NPCPhrase (ABOUT_MMRNMHRM);
		AllianceMask |= ALLIANCE_MMRNMHRM;
	}
	else if (PLAYER_SAID (R, syreen))
	{
		NPCPhrase (ABOUT_SYREEN);
		AllianceMask |= ALLIANCE_SYREEN;
	}

	if (!(AllianceMask & ALLIANCE_ARILOU))
		Response (arilou, AllianceInfo);
	if (!(AllianceMask & ALLIANCE_SHOFIXTI) && CheckSphereTracking (UTWIG_SHIP))
		Response (shofixti, AllianceInfo);
	if (!(AllianceMask & ALLIANCE_CHENJESU) && CheckSphereTracking (CHMMR_SHIP))
		Response (chenjesu, AllianceInfo);
	if (!(AllianceMask & ALLIANCE_MMRNMHRM) && CheckSphereTracking (SUPOX_SHIP))
		Response (mmrnmhrm, AllianceInfo);
	if (!(AllianceMask & ALLIANCE_SYREEN) && CheckSphereTracking (SYREEN_SHIP))
		Response (syreen, AllianceInfo);
	Response (enough_alliance, AlienRaces);
}

static void
HierarchyInfo (RESPONSE_REF R)
{
#define HIERARCHY_MYCON (1 << 0)
#define HIERARCHY_SPATHI (1 << 1)
#define HIERARCHY_UMGAH (1 << 2)
#define HIERARCHY_ANDROSYNTH (1 << 3)
#define HIERARCHY_ILWRATH (1 << 4)
#define HIERARCHY_VUX (1 << 5)
#define HIERARCHY_URQUAN (1 << 6)
	static BYTE HierarchyMask = 0;

	if (PLAYER_SAID (R, what_about_hierarchy))
	{
		NPCPhrase (WHICH_HIERARCHY);
		HierarchyMask = 0;
	}
	else if (PLAYER_SAID (R, urquan))
	{
		NPCPhrase (ABOUT_URQUAN);
		HierarchyMask |= HIERARCHY_URQUAN;
	}
	else if (PLAYER_SAID (R, mycon))
	{
		NPCPhrase (ABOUT_MYCON);
		HierarchyMask |= HIERARCHY_MYCON;
	}
	else if (PLAYER_SAID (R, spathi))
	{
		NPCPhrase (ABOUT_SPATHI);
		HierarchyMask |= HIERARCHY_SPATHI;
	}
	else if (PLAYER_SAID (R, umgah))
	{
		NPCPhrase (ABOUT_UMGAH);
		HierarchyMask |= HIERARCHY_UMGAH;
	}
	else if (PLAYER_SAID (R, androsynth))
	{
		NPCPhrase (ABOUT_ANDROSYNTH);
		HierarchyMask |= HIERARCHY_ANDROSYNTH;
	}
	else if (PLAYER_SAID (R, ilwrath))
	{
		NPCPhrase (ABOUT_ILWRATH);
		HierarchyMask |= HIERARCHY_ILWRATH;
	}
	else if (PLAYER_SAID (R, vux))
	{
		NPCPhrase (ABOUT_VUX);
		HierarchyMask |= HIERARCHY_VUX;
	}

	if (!(HierarchyMask & HIERARCHY_URQUAN) && CheckSphereTracking (URQUAN_SHIP))
		Response (urquan, HierarchyInfo);
	if (!(HierarchyMask & HIERARCHY_MYCON) && CheckSphereTracking (BLACK_URQUAN_SHIP))
		Response (mycon, HierarchyInfo);
	if (!(HierarchyMask & HIERARCHY_SPATHI)
			&& (GET_GAME_STATE (FOUND_PLUTO_SPATHI) || CheckSphereTracking (SPATHI_SHIP)))
		Response (spathi, HierarchyInfo);
	if (!(HierarchyMask & HIERARCHY_UMGAH) && CheckSphereTracking (UMGAH_SHIP))
		Response (umgah, HierarchyInfo);
	if (!(HierarchyMask & HIERARCHY_ILWRATH)
			&& (PD15_HasKnowledge (PD15_KNOW_ORZ) || PD5_HAS (PD5_PHASE_MEMBRANE)))
		Response (ilwrath, HierarchyInfo);
	if (!(HierarchyMask & HIERARCHY_VUX) && CheckSphereTracking (DRUUGE_SHIP))
		Response (vux, HierarchyInfo);
	Response (enough_hierarchy, AlienRaces);
}

static void
AlienRaces (RESPONSE_REF R)
{
#define RACES_ALLIANCE (1 << 0)
#define RACES_HIERARCHY (1 << 1)
#define RACES_OTHER (1 << 2)
	static BYTE RacesMask = 0;
	BOOLEAN hasEncounteredOuter = (
			CheckSphereTracking (URQUAN_SHIP)
			|| CheckSphereTracking (BLACK_URQUAN_SHIP)
			|| GET_GAME_STATE (FOUND_PLUTO_SPATHI)
			|| CheckSphereTracking (SPATHI_SHIP)
			|| CheckSphereTracking (UMGAH_SHIP)
			|| CheckSphereTracking (SYREEN_SHIP)
			|| CheckSphereTracking (ORZ_SHIP)
			|| CheckSphereTracking (DRUUGE_SHIP));

	if (PLAYER_SAID (R, alien_races))
	{
		NPCPhrase (WHICH_ALIEN);
		RacesMask = 0;
	}
	else if (PLAYER_SAID (R, enough_alliance))
	{
		NPCPhrase (OK_ENOUGH_ALLIANCE);
		RacesMask |= RACES_ALLIANCE;
	}
	else if (PLAYER_SAID (R, enough_hierarchy))
	{
		NPCPhrase (OK_ENOUGH_HIERARCHY);
		RacesMask |= RACES_HIERARCHY;
	}
	else if (PLAYER_SAID (R, what_about_other))
	{
		NPCPhrase (ABOUT_OTHER);
		RacesMask |= RACES_OTHER;
	}

	if (!(RacesMask & RACES_ALLIANCE))
	{
		Response (what_about_alliance, AllianceInfo);
	}
	if (!(RacesMask & RACES_HIERARCHY) && hasEncounteredOuter)
	{
		Response (what_about_hierarchy, HierarchyInfo);
	}
	if (!(RacesMask & RACES_OTHER))
	{
		Response (what_about_other, AlienRaces);
	}
	Response (enough_aliens, TellHistory);
}

static void
WarInfo (RESPONSE_REF R)
{
#define WAR_STARTED (1 << 0)
#define WAR_WAS_LIKE (1 << 1)
#define WAR_LOST (1 << 2)
#define WAR_AFTERMATH (1 << 3)
	static BYTE WarMask = 0;

	if (PLAYER_SAID (R, the_war))
	{
		NPCPhrase (WHICH_WAR);
		WarMask = 0;
	}
	else if (PLAYER_SAID (R, what_started_war))
	{
		NPCPhrase (URQUAN_STARTED_WAR);
		WarMask |= WAR_STARTED;
	}
	else if (PLAYER_SAID (R, what_was_war_like))
	{
		NPCPhrase (WAR_WAS_LIKE_SO);
		WarMask |= WAR_WAS_LIKE;
	}
	else if (PLAYER_SAID (R, why_lose_war))
	{
		NPCPhrase (LOST_WAR_BECAUSE);
		WarMask |= WAR_LOST;
	}
	else if (PLAYER_SAID (R, what_after_war))
	{
		NPCPhrase (AFTER_WAR);
		WarMask |= WAR_AFTERMATH;
	}

	if (!(WarMask & WAR_STARTED))
		Response (what_started_war, WarInfo);
	if (!(WarMask & WAR_WAS_LIKE))
		Response (what_was_war_like, WarInfo);
	if (!(WarMask & WAR_LOST))
		Response (why_lose_war, WarInfo);
	if (!(WarMask & WAR_AFTERMATH))
		Response (what_after_war, WarInfo);
	Response (enough_war, TellHistory);
}

static void
AncientHistory (RESPONSE_REF R)
{
#define ANCIENT_PRECURSORS (1 << 0)
#define ANCIENT_RACES (1 << 1)
	static BYTE AncientMask = 0;

	if (PLAYER_SAID (R, ancient_history))
	{
		NPCPhrase (WHICH_ANCIENT);
		AncientMask = 0;
	}
	else if (PLAYER_SAID (R, precursors))
	{
		NPCPhrase (ABOUT_PRECURSORS);
		AncientMask |= ANCIENT_PRECURSORS;
	}
	else if (PLAYER_SAID (R, old_races))
	{
		NPCPhrase (ABOUT_OLD_RACES);
		AncientMask |= ANCIENT_RACES;
	}

	if (!(AncientMask & ANCIENT_PRECURSORS))
		Response (precursors, AncientHistory);
	if (!(AncientMask & ANCIENT_RACES))
		Response (old_races, AncientHistory);
	Response (enough_ancient, TellHistory);
}

static void
TellHistory (RESPONSE_REF R)
{
	RESPONSE_REF pstack[3];

	if (PLAYER_SAID (R, history))
	{
		NPCPhrase (WHICH_HISTORY);
		stack0 = 0;
		stack1 = 0;
		stack2 = 0;
	}
	else if (PLAYER_SAID (R, enough_aliens))
	{
		NPCPhrase (OK_ENOUGH_ALIENS);

		stack0 = 1;
	}
	else if (PLAYER_SAID (R, enough_war))
	{
		NPCPhrase (OK_ENOUGH_WAR);

		stack1 = 1;
	}
	else if (PLAYER_SAID (R, enough_ancient))
	{
		NPCPhrase (OK_ENOUGH_ANCIENT);

		stack2 = 1;
	}

	switch (stack0)
	{
		case 0:
			pstack[0] = alien_races;
			break;
		default:
			pstack[0] = 0;
			break;
	}
	switch (stack1)
	{
		case 0:
			pstack[1] = the_war;
			break;
		default:
			pstack[1] = 0;
			break;
	}
	switch (stack2)
	{
		case 0:
			pstack[2] = ancient_history;
			break;
		default:
			pstack[2] = 0;
			break;
	}

	if (pstack[0])
	{
		Response (pstack[0], AlienRaces);
	}
	if (pstack[1])
	{
		Response (pstack[1], WarInfo);
	}
	if (pstack[2])
	{
		Response (pstack[2], AncientHistory);
	}
	Response (enough_history, NeedInfo);
}

static void
DefeatUrquan (RESPONSE_REF R)
{
#define HOW_FIND_URQUAN (1 << 0)
#define HOW_FIGHT_URQUAN (1 << 1)
#define HOW_ALLY_AGAINST_URQUAN (1 << 2)
#define HOW_STRONG_AGAINST_URQUAN (1 << 3)
	static BYTE DefeatMask = 0;

	if (PLAYER_SAID (R, how_defeat))
	{
		NPCPhrase (DEFEAT_LIKE_SO);
		DefeatMask = 0;
	}
	else if (PLAYER_SAID (R, how_find_urquan))
	{
		NPCPhrase (FIND_URQUAN);
		DefeatMask |= HOW_FIND_URQUAN;
	}
	else if (PLAYER_SAID (R, how_fight_urquan))
	{
		NPCPhrase (FIGHT_URQUAN);
		DefeatMask |= HOW_FIGHT_URQUAN;
	}
	else if (PLAYER_SAID (R, how_ally))
	{
		NPCPhrase (ALLY_LIKE_SO);
		DefeatMask |= HOW_ALLY_AGAINST_URQUAN;
	}
	else if (PLAYER_SAID (R, how_get_strong))
	{
		NPCPhrase (STRONG_LIKE_SO);
		DefeatMask |= HOW_STRONG_AGAINST_URQUAN;
	}

	if (!(DefeatMask & HOW_FIND_URQUAN))
		Response (how_find_urquan, DefeatUrquan);
	if (!(DefeatMask & HOW_FIGHT_URQUAN))
		Response (how_fight_urquan, DefeatUrquan);
	if (!(DefeatMask & HOW_ALLY_AGAINST_URQUAN))
		Response (how_ally, DefeatUrquan);
	if (!(DefeatMask & HOW_STRONG_AGAINST_URQUAN))
		Response (how_get_strong, DefeatUrquan);
	Response (enough_defeat, TellMission);
}

static void
AnalyzeCondition (void)
{
	BYTE i;
	BYTE num_thrusters = 0,
				num_jets = 0,
				num_guns = 0,
				num_bays = 0,
				num_batts = 0,
				num_track = 0,
				num_defense = 0;
	BOOLEAN HasMinimum;

	for (i = 0; i < NUM_DRIVE_SLOTS; ++i)
	{
		if (GLOBAL_SIS (DriveSlots[i]) < EMPTY_SLOT)
			++num_thrusters;
	}
	for (i = 0; i < NUM_JET_SLOTS; ++i)
	{
		if (GLOBAL_SIS (JetSlots[i]) < EMPTY_SLOT)
			++num_jets;
	}
	for (i = 0; i < NUM_MODULE_SLOTS; ++i)
	{
		BYTE which_piece;

		switch (which_piece = GLOBAL_SIS (ModuleSlots[i]))
		{
			case STORAGE_BAY:
				++num_bays;
				break;
			case DYNAMO_UNIT:
			case SHIVA_FURNACE:
				num_batts += 1 + (which_piece - DYNAMO_UNIT);
				break;
			case GUN_WEAPON:
			case BLASTER_WEAPON:
			case CANNON_WEAPON:
				num_guns += 1 + (which_piece - GUN_WEAPON);
				break;
			case TRACKING_SYSTEM:
				++num_track;
				break;
			case ANTIMISSILE_DEFENSE:
				++num_defense;
				break;
		}
	}
	if (num_track && num_guns)
		num_guns += 2;

	HasMinimum = (num_thrusters >= 7 && num_jets >= 5
			&& GLOBAL_SIS (CrewEnlisted) >= CREW_POD_CAPACITY
			&& GLOBAL_SIS (FuelOnBoard) >= FUEL_TANK_CAPACITY
			&& num_bays >= 1 && GLOBAL_SIS (NumLanders)
			&& num_batts >= 1 && num_guns >= 2);
	NPCPhrase (LETS_SEE);
	if (!HasMinimum && GET_GAME_STATE (CHMMR_BOMB_STATE) < 2)
	{
		NPCPhrase (IMPROVE_1);
		if (num_thrusters < 7)
			NPCPhrase (NEED_THRUSTERS_1);
		if (num_jets < 5)
			NPCPhrase (NEED_TURN_1);
		if (num_guns < 2)
			NPCPhrase (NEED_GUNS_1);
		if (GLOBAL_SIS (CrewEnlisted) < CREW_POD_CAPACITY)
			NPCPhrase (NEED_CREW_1);
		if (GLOBAL_SIS (FuelOnBoard) < FUEL_TANK_CAPACITY)
			NPCPhrase (NEED_FUEL_1);
		if (num_bays < 1)
			NPCPhrase (NEED_STORAGE_1);
		if (GLOBAL_SIS (NumLanders) == 0)
			NPCPhrase (NEED_LANDERS_2);
		if (num_batts < 1)
			NPCPhrase (NEED_DYNAMOS_1);

		if (GLOBAL_SIS (ResUnits) >= 3000)
			NPCPhrase (IMPROVE_FLAGSHIP_WITH_RU);
		else
			NPCPhrase (GO_GET_MINERALS);
	}
	else
	{
		BYTE num_aliens = 0;
		COUNT FleetStrength;
		BOOLEAN HasMaximum;

		FleetStrength = CalculateEscortsWorth ();
		for (i = 0; i < NUM_AVAILABLE_RACES; ++i)
		{
			if (i != HUMAN_SHIP && CheckAlliance (i) == GOOD_GUY)
				++num_aliens;
		}

		HasMaximum = (num_thrusters == NUM_DRIVE_SLOTS
				&& num_jets == NUM_JET_SLOTS
				&& GLOBAL_SIS (CrewEnlisted) >= CREW_POD_CAPACITY * 3
				&& GLOBAL_SIS (FuelOnBoard) >= FUEL_TANK_CAPACITY * 3
				&& GLOBAL_SIS (NumLanders) >= 3
				&& num_batts >= 4 && num_guns >= 7 && num_defense >= 2);
		if (!HasMaximum && GET_GAME_STATE (CHMMR_BOMB_STATE) < 2)
			NPCPhrase (GOT_OK_FLAGSHIP);
		else
			NPCPhrase (GOT_AWESOME_FLAGSHIP);

		if (GET_GAME_STATE (CHMMR_BOMB_STATE) >= 2)
		{
			NPCPhrase (CHMMR_IMPROVED_BOMB);
			if (FleetStrength < 20000)
				NPCPhrase (MUST_ACQUIRE_AWESOME_FLEET);
			else
			{
				NPCPhrase (GOT_AWESOME_FLEET);
				if (!GET_GAME_STATE (TALKING_PET_ON_SHIP)
						&& !PD5_HAS (PD5_JAMMER_DECODED)
						&& !GET_GAME_STATE (URQUAN_MESSED_UP)
						&& !PD8_HAS (PD11_TAALO_URQUAN_HEALED)
						&& !PD8_HAS (PD11_TAALO_MET)
						&& !GET_GAME_STATE (TAALO_PROTECTOR_ON_SHIP))
					NPCPhrase (MUST_ELIMINATE_URQUAN_GUARDS);
				else if (!PD5_HAS (PD5_ABYSSAL_SIPHON))
					NPCPhrase (ABOUT_SUN);
				else
					NPCPhrase (GO_DESTROY_SAMATRA);
			}
		}
		else if (num_aliens < 2)
			NPCPhrase (GO_ALLY_WITH_ALIENS);
		else
		{
			NPCPhrase (MADE_SOME_ALLIES);
			if (FleetStrength < 6000)
			{
				if (GLOBAL_SIS (ResUnits) >= 3000)
					NPCPhrase (BUY_COMBAT_SHIPS);
				else
					NPCPhrase (GET_SHIPS_BY_MINING_OR_ALLIANCE);
			}
			else
			{
				NPCPhrase (GOT_OK_FLEET);
				if (!HasMaximum)
				{
					NPCPhrase (IMPROVE_2);
					if (num_thrusters < NUM_DRIVE_SLOTS)
						NPCPhrase (NEED_THRUSTERS_2);
					if (num_jets < NUM_JET_SLOTS)
						NPCPhrase (NEED_TURN_2);
					if (num_guns < 7)
						NPCPhrase (NEED_GUNS_2);
					if (GLOBAL_SIS (CrewEnlisted) < CREW_POD_CAPACITY * 3)
						NPCPhrase (NEED_CREW_2);
					if (GLOBAL_SIS (FuelOnBoard) < FUEL_TANK_CAPACITY * 3)
						NPCPhrase (NEED_FUEL_2);
					if (GLOBAL_SIS (NumLanders) < 3)
						NPCPhrase (NEED_LANDERS_1);
					if (num_batts < 4)
						NPCPhrase (NEED_DYNAMOS_2);
					if (num_defense < 2)
						NPCPhrase (NEED_POINT);
				}
				else if (!GET_GAME_STATE (AWARE_OF_SAMATRA))
					NPCPhrase (GO_LEARN_ABOUT_URQUAN);
				else
				{
					NPCPhrase (KNOW_ABOUT_SAMATRA);
					if (!GET_GAME_STATE (UTWIG_BOMB))
						NPCPhrase (FIND_WAY_TO_DESTROY_SAMATRA);
					else if (GET_GAME_STATE (UTWIG_BOMB_ON_SHIP))
						NPCPhrase (MUST_INCREASE_BOMB_STRENGTH);
				}
			}
		}
	}
}

static void
TellMission (RESPONSE_REF R)
{
	RESPONSE_REF pstack[4];

	if (PLAYER_SAID (R, our_mission))
	{
		NPCPhrase (WHICH_MISSION);
		stack0 = 0;
		stack1 = 0;
		stack2 = 0;
		stack3 = 0;
	}
	else if (PLAYER_SAID (R, where_get_minerals))
	{
		NPCPhrase (GET_MINERALS);

		stack0 = 1;
	}
	else if (PLAYER_SAID (R, what_about_aliens))
	{
		NPCPhrase (ABOUT_ALIENS);

		stack1 = 1;
	}
	else if (PLAYER_SAID (R, what_do_now))
	{
		AnalyzeCondition ();

		stack2 = 1;
	}
	else if (PLAYER_SAID (R, what_about_urquan))
	{
		NPCPhrase (MUST_DEFEAT);

		stack3 = 1;
	}
	else if (PLAYER_SAID (R, enough_defeat))
	{
		NPCPhrase (OK_ENOUGH_DEFEAT);

		stack3 = 2;
	}

	switch (stack0)
	{
		case 0:
			pstack[0] = where_get_minerals;
			break;
		default:
			pstack[0] = 0;
			break;
	}
	switch (stack1)
	{
		case 0:
			pstack[1] = what_about_aliens;
			break;
		default:
			pstack[1] = 0;
			break;
	}
	switch (stack2)
	{
		case 0:
			pstack[2] = what_do_now;
			break;
		default:
			pstack[2] = 0;
			break;
	}
	switch (stack3)
	{
		case 0:
			pstack[3] = what_about_urquan;
			break;
		case 1:
			pstack[3] = how_defeat;
			break;
		default:
			pstack[3] = 0;
			break;
	}

	if (pstack[0])
		Response (pstack[0], TellMission);
	if (pstack[1])
		Response (pstack[1], TellMission);
	if (pstack[2])
		Response (pstack[2], TellMission);
	if (pstack[3])
	{
		if (stack3 == 1)
			Response (pstack[3], DefeatUrquan);
		else
			Response (pstack[3], TellMission);
	}

	Response (enough_mission, NeedInfo);
}

static void
TellStarBase (RESPONSE_REF R)
{
	RESPONSE_REF pstack[4];

	if (PLAYER_SAID (R, starbase_functions))
	{
		NPCPhrase (WHICH_FUNCTION);
		stack0 = 0;
		stack1 = 0;
		stack2 = 0;
		stack3 = 0;
	}
	else if (PLAYER_SAID (R, tell_me_about_fuel))
	{
		NPCPhrase (ABOUT_FUEL);

		stack1 = 1;
	}
	else if (PLAYER_SAID (R, tell_me_about_crew))
	{
		NPCPhrase (ABOUT_CREW);

		stack2 = 2;
	}
	else if (PLAYER_SAID (R, tell_me_about_modules))
	{
		NPCPhrase (ABOUT_MODULES);

		stack0 = 1;
	}
	else if (PLAYER_SAID (R, tell_me_about_ships))
	{
		NPCPhrase (ABOUT_SHIPS);

		stack2 = 1;
	}
	else if (PLAYER_SAID (R, tell_me_about_ru))
	{
		NPCPhrase (ABOUT_RU);

		stack3 = 1;
	}
	else if (PLAYER_SAID (R, tell_me_about_minerals))
	{
		NPCPhrase (ABOUT_MINERALS);

		stack3 = 2;
	}
	else if (PLAYER_SAID (R, tell_me_about_life))
	{
		NPCPhrase (ABOUT_LIFE);

		stack3 = 3;
	}

	switch (stack0)
	{
		case 0:
			pstack[0] = tell_me_about_modules;
			break;
		default:
			pstack[0] = 0;
			break;
	}
	switch (stack1)
	{
		case 0:
			pstack[1] = tell_me_about_fuel;
			break;
		default:
			pstack[1] = 0;
			break;
	}
	switch (stack2)
	{
		case 0:
			pstack[2] = tell_me_about_ships;
			break;
		case 1:
			pstack[2] = tell_me_about_crew;
			break;
		default:
			pstack[2] = 0;
			break;
	}
	switch (stack3)
	{
		case 0:
			pstack[3] = tell_me_about_ru;
			break;
		case 1:
			pstack[3] = tell_me_about_minerals;
			break;
		case 2:
			pstack[3] = tell_me_about_life;
			break;
		default:
			pstack[3] = 0;
			break;
	}

	if (pstack[0])
		Response (pstack[0], TellStarBase);
	if (pstack[1])
		Response (pstack[1], TellStarBase);
	if (pstack[2])
		Response (pstack[2], TellStarBase);
	if (pstack[3])
		Response (pstack[3], TellStarBase);

	Response (enough_starbase, NeedInfo);
}

static void NormalStarbase (RESPONSE_REF R);

static void
NeedInfo (RESPONSE_REF R)
{
	if (PLAYER_SAID (R, need_info))
		NPCPhrase (WHAT_KIND_OF_INFO);
	else if (PLAYER_SAID (R, enough_starbase))
		NPCPhrase (OK_ENOUGH_STARBASE);
	else if (PLAYER_SAID (R, enough_history))
		NPCPhrase (OK_ENOUGH_HISTORY);
	else if (PLAYER_SAID (R, enough_mission))
		NPCPhrase (OK_ENOUGH_MISSION);

	Response (starbase_functions, TellStarBase);
	Response (history, TellHistory);
	Response (our_mission, TellMission);
	Response (no_need_info, NormalStarbase);
}

static BOOLEAN
DiscussDevices (BOOLEAN TalkAbout)
{
	COUNT i, VuxBeastIndex, PhraseIndex;
	//BOOLEAN Undiscussed; unused

	if (TalkAbout)
		NPCPhrase (DEVICE_HEAD);
	PhraseIndex = 2;

	VuxBeastIndex = 0;
	//Undiscussed = FALSE; unused
	for (i = 0; i < NUM_DEVICES; ++i)
	{
		RESPONSE_REF pStr;

		pStr = 0;
		switch (i)
		{
			case ROSY_SPHERE_DEVICE:
				if (GET_GAME_STATE (ROSY_SPHERE_ON_SHIP)
						&& !GET_GAME_STATE (DISCUSSED_ROSY_SPHERE))
				{
					pStr = ABOUT_SPHERE;
					SET_GAME_STATE (DISCUSSED_ROSY_SPHERE, TalkAbout);
				}
				break;
			case WIMBLIS_TRIDENT_DEVICE:
				if (GET_GAME_STATE (WIMBLIS_TRIDENT_ON_SHIP)
						&& !GET_GAME_STATE (DISCUSSED_WIMBLIS_TRIDENT))
				{
					pStr = ABOUT_WIMBLIS_TRIDENT;
					SET_GAME_STATE (DISCUSSED_WIMBLIS_TRIDENT, TalkAbout);
				}
				break;
			case GLOWING_ROD_DEVICE:
				if (GET_GAME_STATE (GLOWING_ROD_ON_SHIP)
						&& !GET_GAME_STATE (DISCUSSED_GLOWING_ROD))
				{
					pStr = ABOUT_GLOWING_ROD;
					SET_GAME_STATE (DISCUSSED_GLOWING_ROD, TalkAbout);
				}
				break;
			case SUN_EFFICIENCY_DEVICE:
				if (GET_GAME_STATE (SUN_DEVICE_ON_SHIP)
						&& !GET_GAME_STATE (DISCUSSED_SUN_EFFICIENCY))
				{
					pStr = ABOUT_SUN;
					SET_GAME_STATE (DISCUSSED_SUN_EFFICIENCY, TalkAbout);
				}
				break;
			case UTWIG_BOMB_DEVICE:
				if (GET_GAME_STATE (UTWIG_BOMB_ON_SHIP)
						&& !GET_GAME_STATE (DISCUSSED_UTWIG_BOMB))
				{
					pStr = ABOUT_BOMB;
					SET_GAME_STATE (DISCUSSED_UTWIG_BOMB, TalkAbout);
				}
				break;
			case ULTRON_0_DEVICE:
				if (GET_GAME_STATE (ULTRON_CONDITION) == 1
						&& !GET_GAME_STATE (DISCUSSED_ULTRON))
				{
					pStr = ABOUT_ULTRON_0;
					SET_GAME_STATE (DISCUSSED_ULTRON, TalkAbout);
				}
				break;
			case ULTRON_1_DEVICE:
				if (GET_GAME_STATE (ULTRON_CONDITION) == 2
						&& !GET_GAME_STATE (DISCUSSED_ULTRON))
				{
					pStr = ABOUT_ULTRON_1;
					SET_GAME_STATE (DISCUSSED_ULTRON, TalkAbout);
				}
				break;
			case ULTRON_2_DEVICE:
				if (GET_GAME_STATE (ULTRON_CONDITION) == 3
						&& !GET_GAME_STATE (DISCUSSED_ULTRON))
				{
					pStr = ABOUT_ULTRON_2;
					SET_GAME_STATE (DISCUSSED_ULTRON, TalkAbout);
				}
				break;
			case ULTRON_3_DEVICE:
				if (GET_GAME_STATE (ULTRON_CONDITION) == 4
						&& !GET_GAME_STATE (DISCUSSED_ULTRON))
				{
					pStr = ABOUT_ULTRON_3;
					SET_GAME_STATE (DISCUSSED_ULTRON, TalkAbout);
				}
				break;
			case MAIDENS_DEVICE:
				if (GET_GAME_STATE (MAIDENS_ON_SHIP)
						&& !GET_GAME_STATE (DISCUSSED_MAIDENS))
				{
					pStr = ABOUT_MAIDENS;
					SET_GAME_STATE (DISCUSSED_MAIDENS, TalkAbout);
				}
				break;
			case TALKING_PET_DEVICE:
				if (GET_GAME_STATE (TALKING_PET_ON_SHIP)
						&& !GET_GAME_STATE (DISCUSSED_TALKING_PET))
				{
					pStr = ABOUT_TALKPET;
					SET_GAME_STATE (DISCUSSED_TALKING_PET, TalkAbout);
				}
				break;
			case AQUA_HELIX_DEVICE:
				if (GET_GAME_STATE (AQUA_HELIX_ON_SHIP)
						&& !GET_GAME_STATE (DISCUSSED_AQUA_HELIX))
				{
					pStr = ABOUT_HELIX;
					SET_GAME_STATE (DISCUSSED_AQUA_HELIX, TalkAbout);
				}
				break;
			case CLEAR_SPINDLE_DEVICE:
				if (GET_GAME_STATE (CLEAR_SPINDLE_ON_SHIP)
						&& !GET_GAME_STATE (DISCUSSED_CLEAR_SPINDLE))
				{
					pStr = ABOUT_SPINDLE;
					SET_GAME_STATE (DISCUSSED_CLEAR_SPINDLE, TalkAbout);
				}
				break;
			case UMGAH_HYPERWAVE_DEVICE:
				if (GET_GAME_STATE (UMGAH_BROADCASTERS_ON_SHIP)
						&& !GET_GAME_STATE (DISCUSSED_UMGAH_HYPERWAVE))
				{
					pStr = ABOUT_UCASTER;
					SET_GAME_STATE (DISCUSSED_UMGAH_HYPERWAVE, TalkAbout);
				}
				break;
#ifdef NEVER
			case DATA_PLATE_1_DEVICE:
				if (GET_GAME_STATE (DATA_PLATE_1_ON_SHIP)
						&& !GET_GAME_STATE (DISCUSSED_DATA_PLATE_1))
				{
					pStr = ABOUT_DATAPLATE_1;
					SET_GAME_STATE (DISCUSSED_DATA_PLATE_1, TalkAbout);
				}
				break;
			case DATA_PLATE_2_DEVICE:
				if (GET_GAME_STATE (DATA_PLATE_2_ON_SHIP)
						&& !GET_GAME_STATE (DISCUSSED_DATA_PLATE_2))
				{
					pStr = ABOUT_DATAPLATE_2;
					SET_GAME_STATE (DISCUSSED_DATA_PLATE_2, TalkAbout);
				}
				break;
			case DATA_PLATE_3_DEVICE:
				if (GET_GAME_STATE (DATA_PLATE_3_ON_SHIP)
						&& !GET_GAME_STATE (DISCUSSED_DATA_PLATE_3))
				{
					pStr = ABOUT_DATAPLATE_3;
					SET_GAME_STATE (DISCUSSED_DATA_PLATE_3, TalkAbout);
				}
				break;
#endif /* NEVER */
			case TAALO_PROTECTOR_DEVICE:
				if ((GET_GAME_STATE (TAALO_PROTECTOR_ON_SHIP)
						|| PD8_HAS (PD11_TAALO_MET)
						|| PD5_HAS (PD5_PHASE_MEMBRANE))
						&& !GET_GAME_STATE (DISCUSSED_TAALO_PROTECTOR))
				{
					pStr = ABOUT_SHIELD;
					SET_GAME_STATE (DISCUSSED_TAALO_PROTECTOR, TalkAbout);
				}
				break;
			case EGG_CASING0_DEVICE:
				if (GET_GAME_STATE (EGG_CASE0_ON_SHIP)
						&& !GET_GAME_STATE (DISCUSSED_EGG_CASING0))
				{
					pStr = ABOUT_EGGCASE_0;
					SET_GAME_STATE (DISCUSSED_EGG_CASING0, TalkAbout);
					SET_GAME_STATE (DISCUSSED_EGG_CASING1, TalkAbout);
					SET_GAME_STATE (DISCUSSED_EGG_CASING2, TalkAbout);
				}
				break;
			case EGG_CASING1_DEVICE:
				if (GET_GAME_STATE (EGG_CASE1_ON_SHIP)
						&& !GET_GAME_STATE (DISCUSSED_EGG_CASING1))
				{
					pStr = ABOUT_EGGCASE_0;
					SET_GAME_STATE (DISCUSSED_EGG_CASING0, TalkAbout);
					SET_GAME_STATE (DISCUSSED_EGG_CASING1, TalkAbout);
					SET_GAME_STATE (DISCUSSED_EGG_CASING2, TalkAbout);
				}
				break;
			case EGG_CASING2_DEVICE:
				if (GET_GAME_STATE (EGG_CASE2_ON_SHIP)
						&& !GET_GAME_STATE (DISCUSSED_EGG_CASING2))
				{
					pStr = ABOUT_EGGCASE_0;
					SET_GAME_STATE (DISCUSSED_EGG_CASING0, TalkAbout);
					SET_GAME_STATE (DISCUSSED_EGG_CASING1, TalkAbout);
					SET_GAME_STATE (DISCUSSED_EGG_CASING2, TalkAbout);
				}
				break;
			case SYREEN_SHUTTLE_DEVICE:
				if (GET_GAME_STATE (SYREEN_SHUTTLE_ON_SHIP)
						&& !GET_GAME_STATE (DISCUSSED_SYREEN_SHUTTLE))
				{
					pStr = ABOUT_SHUTTLE;
					SET_GAME_STATE (DISCUSSED_SYREEN_SHUTTLE, TalkAbout);
				}
				break;
			case VUX_BEAST_DEVICE:
				if (GET_GAME_STATE (VUX_BEAST_ON_SHIP)
						&& !GET_GAME_STATE (DISCUSSED_VUX_BEAST))
				{
					pStr = ABOUT_VUXBEAST0;
					SET_GAME_STATE (DISCUSSED_VUX_BEAST, TalkAbout);
				}
				break;
			case DESTRUCT_CODE_DEVICE:
				if (PD8_HAS (PD8_KRELL_RELIC)
						&& !GET_GAME_STATE (DISCUSSED_DESTRUCT_CODE))
				{
					pStr = ABOUT_DESTRUCT;
					SET_GAME_STATE (DISCUSSED_DESTRUCT_CODE, TalkAbout);
				}
				break;
			case PORTAL_SPAWNER_DEVICE:
				if (GET_GAME_STATE (PORTAL_SPAWNER_ON_SHIP)
						&& !GET_GAME_STATE (DISCUSSED_PORTAL_SPAWNER))
				{
					pStr = ABOUT_PORTAL;
					SET_GAME_STATE (DISCUSSED_PORTAL_SPAWNER, TalkAbout);
				}
				break;
			case URQUAN_WARP_DEVICE:
				if (GET_GAME_STATE (PORTAL_KEY_ON_SHIP)
						&& !GET_GAME_STATE (DISCUSSED_URQUAN_WARP))
				{
					pStr = ABOUT_WARPPOD;
					SET_GAME_STATE (DISCUSSED_URQUAN_WARP, TalkAbout);
				}
				break;
			case BURVIX_HYPERWAVE_DEVICE:
				if (GET_GAME_STATE (BURV_BROADCASTERS_ON_SHIP)
						&& !GET_GAME_STATE (DISCUSSED_BURVIX_HYPERWAVE))
				{
					pStr = ABOUT_BCASTER;
					SET_GAME_STATE (DISCUSSED_BURVIX_HYPERWAVE, TalkAbout);
				}
				break;
		}

		if (pStr)
		{
			if (TalkAbout)
			{
				if (PhraseIndex > 2)
					NPCPhrase (BETWEEN_DEVICES);
				NPCPhrase (pStr);
				if (pStr == ABOUT_VUXBEAST0)
				{
					VuxBeastIndex = ++PhraseIndex;
					NPCPhrase (ABOUT_VUXBEAST1);
				}
			}
			PhraseIndex += 2;
		}
	}

	if (TalkAbout)
	{
		NPCPhrase (DEVICE_TAIL);

		if (VuxBeastIndex)
		{
			// Run all tracks upto the Vux Beast scientist's report
			// Then disable Commander's speech animation and run the report
			BlockTalkingAnim (VuxBeastIndex - 1, VuxBeastIndex);
			AlienTalkSegue ((COUNT)~0);
		}
	}

	return (PhraseIndex > 2);
}

static BOOLEAN
CheckTiming (COUNT month_index, COUNT day_index)
{
	COUNT mi, year_index;
	BYTE days_in_month[12] =
	{
		31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31,
	};

	mi = GET_GAME_STATE (STARBASE_MONTH);
	if (mi == 0 || mi > 12)
		mi = (GLOBAL (GameClock.month_index) >= 1
				&& GLOBAL (GameClock.month_index) <= 12)
				? GLOBAL (GameClock.month_index) : 1;
	year_index = START_YEAR;

	day_index += GET_GAME_STATE (STARBASE_DAY);
	while (day_index > days_in_month[mi - 1])
	{
		day_index -= days_in_month[mi - 1];
		if (++mi > 12)
		{
			mi = 1;
			++year_index;
		}
	}

	month_index += mi;
	year_index += (month_index - 1) / 12;
	month_index = ((month_index - 1) % 12) + 1;

	return (year_index < GLOBAL (GameClock.year_index)
			|| (year_index == GLOBAL (GameClock.year_index)
			&& (month_index < GLOBAL (GameClock.month_index)
			|| (month_index == GLOBAL (GameClock.month_index)
			&& day_index < GLOBAL (GameClock.day_index)))));
}

static void
CheckBulletins (BOOLEAN Repeat)
{
	RESPONSE_REF pIntro;
	BYTE b0;
	DWORD BulletinMask;
	COUNT CrewSold = MAKE_WORD(
		GET_GAME_STATE(CREW_SOLD_TO_DRUUGE0),
		GET_GAME_STATE(CREW_SOLD_TO_DRUUGE1));

	if (Repeat)
		BulletinMask = CurBulletinMask ^ 0xFFFFFFFFL;
	else
		BulletinMask = GET_GAME_STATE (STARBASE_BULLETS);

	pIntro = 0;
	for (b0 = 0; b0 < 32; ++b0)
	{
		if (!(BulletinMask & (1L << b0)))
		{
			RESPONSE_REF pStr;

			pStr = 0;
			switch (b0)
			{
				case 0:
					if (CheckAlliance (SPATHI_SHIP) == GOOD_GUY)
					{
						pStr = STARBASE_BULLETIN_1;
					}
					break;
				case 1:
					if (CheckAlliance (SYREEN_SHIP) == GOOD_GUY
							|| PD5_HAS (PD5_ABYSSAL_SIPHON))
					{
						pStr = STARBASE_BULLETIN_2;
					}
					break;
				case 2:
					if (CheckAlliance (SUPOX_SHIP) == GOOD_GUY)
					{
						pStr = STARBASE_BULLETIN_3;
					}
					break;
				case 3:
					if (CheckAlliance (UTWIG_SHIP) == GOOD_GUY)
					{
						pStr = STARBASE_BULLETIN_4;
					}
					break;
				case 4:
					if (CheckAlliance (ORZ_SHIP) == GOOD_GUY)
					{
						pStr = STARBASE_BULLETIN_5;
					}
					break;
				case 5:
					/* Beyond the Pale Door: the player already begins with 2 Arilou
					 * Skiffs on wing at The Lantern; do not dump 3 extra gift Skiffs
					 * on the second Starbase conversation. */
					BulletinMask |= 1L << b0;
					break;
				case 6:
					if (GET_GAME_STATE (ZOQFOT_DISTRESS) == 1)
					{
						pStr = STARBASE_BULLETIN_7;
					}
					break;
				case 7:
					if (GET_GAME_STATE (MET_MELNORME))
						BulletinMask |= 1L << b0;
					else if (CheckTiming (IF_EASY(3, 1), 0))
					{
						pStr = STARBASE_BULLETIN_8;
					}
					break;
				case 8:
					if (GET_GAME_STATE (MET_MELNORME))
						BulletinMask |= 1L << b0;
					else if (CheckTiming (IF_EASY(6, 3), 0))
					{
						pStr = STARBASE_BULLETIN_9;
					}
					break;
				case 9:
					if (GET_GAME_STATE (FOUND_PLUTO_SPATHI))
						BulletinMask |= 1L << b0;
					else if (CheckTiming (0, 7))
					{
						pStr = STARBASE_BULLETIN_10;
					}
					break;
				case 10:
					if (GET_GAME_STATE (SPATHI_SHIELDED_SELVES))
					{
						pStr = STARBASE_BULLETIN_11;
					}
					break;
				case 11:
					if (GET_GAME_STATE (ZOQFOT_HOME_VISITS)
							|| GET_GAME_STATE (ZOQFOT_GRPOFFS))
						BulletinMask |= 1L << b0;
					else if (CheckTiming (0, IF_EASY(42, 21)))
					{
						pStr = STARBASE_BULLETIN_12;
					}
					break;
				case 12:
					if (CheckAlliance (CHMMR_SHIP) == GOOD_GUY)
					{
						pStr = STARBASE_BULLETIN_13;
					}
					break;
				case 13:
					if (CheckAlliance (SHOFIXTI_SHIP) == GOOD_GUY)
					{
						pStr = STARBASE_BULLETIN_14;
					}
					break;
				case 14:
					if (GET_GAME_STATE (PKUNK_MISSION))
					{
						pStr = STARBASE_BULLETIN_15;
					}
					break;
				case 15:
					if (GET_GAME_STATE (DESTRUCT_CODE_ON_SHIP))
						BulletinMask |= 1L << b0;
					else if (CheckTiming (7, 0))
					{
						pStr = STARBASE_BULLETIN_16;
					}
					break;
				case 16:
					break;
				case 17:
					if (GET_GAME_STATE (YEHAT_ABSORBED_PKUNK))
					{
						pStr = STARBASE_BULLETIN_18;
					}
					break;
				case 18:
					if (GET_GAME_STATE (CHMMR_BOMB_STATE) == 2)
					{
						pStr = STARBASE_BULLETIN_19;
					}
					break;
				case 19:
					break;
				case 20:
					break;
				case 21:
					if (GET_GAME_STATE (ZOQFOT_DISTRESS) == 2)
					{
						pStr = STARBASE_BULLETIN_22;
					}
					break;
				case 22:
					break;
				case 23:
					break;
				case 24:
					break;
				case 25:
					break;
				case 26:
				{
					COUNT crew_sold = CrewSold;

					if (crew_sold > MIN_SOLD)
						BulletinMask |= 1L << b0;
					else if (crew_sold)
					{
						pStr = STARBASE_BULLETIN_27;
					}
					break;
				}
				case 27:
				{
					COUNT crew_sold = CrewSold;

					if (crew_sold > MAX_SOLD)
						BulletinMask |= 1L << b0;
					else if (crew_sold > MIN_SOLD)
					{
						pStr = STARBASE_BULLETIN_28;
					}
					break;
				}
				case 28:
				{
					COUNT crew_bought;

					crew_bought = MAKE_WORD (
							GET_GAME_STATE (CREW_PURCHASED0),
							GET_GAME_STATE (CREW_PURCHASED1)
							);
					if (crew_bought >= CREW_EXPENSE_THRESHOLD)
					{
						pStr = STARBASE_BULLETIN_29;
					}
					break;
				}
				case 29:
					if (CrewSold > MAX_SOLD)
					{
						pStr = STARBASE_BULLETIN_30;
					}
					break;
				case 30:
					break;
				case 31:
					break;
			}

			if (pStr)
			{
				if (pIntro)
					NPCPhrase (BETWEEN_BULLETINS);
				else if (Repeat)
					pIntro = BEFORE_WE_GO_ON_1;
				else
				{
					switch ((BYTE)TFB_Random () % 7)
					{
						case 0:
							pIntro = BEFORE_WE_GO_ON_1;
							break;
						case 1:
							pIntro = BEFORE_WE_GO_ON_2;
							break;
						case 2:
							pIntro = BEFORE_WE_GO_ON_3;
							break;
						case 3:
							pIntro = BEFORE_WE_GO_ON_4;
							break;
						case 4:
							pIntro = BEFORE_WE_GO_ON_5;
							break;
						case 5:
							pIntro = BEFORE_WE_GO_ON_6;
							break;
						default:
							pIntro = BEFORE_WE_GO_ON_7;
							break;
					}

					NPCPhrase (pIntro);
				}

				NPCPhrase (pStr);
				CurBulletinMask |= 1L << b0;
			}
		}
	}

	if (pIntro == 0 && GET_GAME_STATE (STARBASE_VISITED))
		NPCPhrase (RETURN_HELLO);
	else if (!Repeat)
		SET_GAME_STATE (STARBASE_BULLETS, BulletinMask);
}

static void
NormalStarbase (RESPONSE_REF R)
{
	if (PLAYER_SAID (R, no_need_info))
		NPCPhrase (OK_NO_NEED_INFO);
	else if (PLAYER_SAID (R, aliens_on_earth))
	{
		/* Pale Drift 8.0: Secret Confrontation with Caretaker Laleel over the 2155 Vindicator Relic! */
		NPCPhrase (ABOUT_ALIENS_ON_EARTH);
		if (!PD8_HAS (PD8_LALEEL_RELIC_SHOWN))
		{
			PD8_SET (PD8_LALEEL_RELIC_SHOWN);
			DeltaSISGauges (0, 0, 3000);
		}
	}
	else if (R == (RESPONSE_REF)0x7474)
	{
		PD16_SET (PD16_TRAIL5_LALEEL);
		DeltaSISGauges (0, 0, 2000);
		DrawSISMessage ("ORDER 44-NULL & LIRA CONFESSED (+2000 RU)");
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/trail5_laleel_44null.ogg",
				"Oh... you found all four watchman logs, even young Scout Lira's fresh note inside that three-century skiff at Brightdoor. Yes -- Order 44-Null was *mine*. Five Earth years ago, when your Sa-Matra blast cracked the outer *hinge*, I sealed the warning instead of waking Earth, terrified a loud evacuation would draw what sleeps *below* straight through both skies. Lira was braver than her old warden. Let my private stores ease your hull, bright one -- our porch-light stays *honest* from here on.");
	}
	else if (R == (RESPONSE_REF)0x7475)
	{
		PD16_SET (PD16_HOLLOWED_LANTERN_ACK);
		DeltaSISGauges (0, 0, 2200);
		DrawSISMessage ("HOLLOWED FAMILIES WELCOMED (+2200 RU)");
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/laleel_hollowed_ack.ogg",
				"Goodness gracious -- forty-two Hollowed families stepping off your boarding ramp with copper kettles and frost-pressed wildflower jars! We have already opened Bay Four, warmed the tea boilers, and turned the nursery lamps all the way up. Let our dockyard settle your fuel and kindness in full -- The Lantern feels like a real home again!");
	}
	else if (R == (RESPONSE_REF)0x7592)
	{
		int k, mended = 0;
		for (k = 0; k < NUM_MODULE_SLOTS && mended < 2; ++k)
		{
			if (PD16_IS_SLOT_DAMAGED (k))
			{
				PD16_REPAIR_SLOT (k);
				++mended;
			}
		}
		PD16_SET (PD20_LANTERN_SUMMIT_HELD | PD16_TRAIL5_LALEEL);
		PD8_SET (PD8_LALEEL_RELIC_SHOWN);
		PushBackStillness (110);
		DeltaSISGauges (0, 0, 2000);
		PD15_AddStarLead (742, 2268, "THRESHOLD KEY VAULT", "LANTERN SUMMIT");
		PD15_AddStarLead (1425, 5404, "ALPHA PLUMBLINE RIFT", "LANTERN SUMMIT");
		DrawSISMessage ("OPEN-LANTERN SUMMIT! +2 BAYS MENDED +2000 RU");
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/laleel_summit.ogg",
				"No more sealed drawers, Captain... *none*. I have broadcast the unredacted Order Forty-Four-Null ledger and fifty millennia of Watch depth-charts to every free spire, refuge, and beacon across the Drift. Our drydock cradles have mended your scorched Precursor bays, and our Lantern dampers are holding the southern seam steady while you push north!");
	}
	else if (PLAYER_SAID (R, new_devices))
		DiscussDevices (TRUE);
	else if (PLAYER_SAID (R, repeat_bulletins))
		CheckBulletins (TRUE);
	else if (R == 0)
	{
		if (GET_GAME_STATE (MOONBASE_ON_SHIP)
				|| GET_GAME_STATE (STARBASE_MONTH) == 0)
		{
			NPCPhrase (STARBASE_IS_READY);
			if (GET_GAME_STATE (MOONBASE_ON_SHIP))
			{
				DeltaSISGauges (0, 0, 2500);
				if (optInfiniteRU)
					oldRU = 2500;
			}
			SET_GAME_STATE (STARBASE_MONTH,
					GLOBAL (GameClock.month_index) ? GLOBAL (GameClock.month_index) : 1);
			SET_GAME_STATE (STARBASE_DAY,
					GLOBAL (GameClock.day_index) ? GLOBAL (GameClock.day_index) : 1);
		}
		else if (GET_GAME_STATE (STARBASE_VISITED))
		{
			CheckBulletins (FALSE);
		}
		else
		{
			// XXX TODO: This can be simplified now.
			RESPONSE_REF pStr = 0;

			switch ((BYTE)TFB_Random () & 7)
			{
				case 0: pStr = NORMAL_HELLO_A; break;
				case 1: pStr = NORMAL_HELLO_B; break;
				case 2: pStr = NORMAL_HELLO_C; break;
				case 3: pStr = NORMAL_HELLO_D; break;
				case 4: pStr = NORMAL_HELLO_E; break;
				case 5: pStr = NORMAL_HELLO_F; break;
				case 6: pStr = NORMAL_HELLO_G; break;
				case 7: pStr = NORMAL_HELLO_H; break;
			}
			NPCPhrase (pStr);
			CheckBulletins (FALSE);
		}

		SET_GAME_STATE (STARBASE_VISITED, 1);

		/* Pale Drift v0.23: Mid-Game Silence Tier (3/6/9 dark stars) reactive warning from Laleel */
		if (PD13_GetSilenceTier () >= 1 && !PD13_HAS (PD13_LALEEL_TIER_WARN))
		{
			UNICODE warn[320];
			int sc = PD5_GetSilenceCount ();
			int ec = PD5_GetEchoLevel ();
			PD13_SET (PD13_LALEEL_TIER_WARN);
			snprintf (warn, sizeof warn,
					"\nCaptain, look out our viewport -- %d frontier stars have already gone dark into static!\nOur Lantern coils flicker harder every time a loud hull tears QuasiSpace. %s currently rings at Echo %d/10 -- strip loud cannons or seek the Mycelid Chorus if you want the Accord intact.",
					sc, GLOBAL_SIS (ShipName), ec);
			PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/pd18_laleel_silence_warn.ogg", warn);
			if (sc >= 6)
				DrawSISMessage ("LANTERN BEACON DIMMING: SILENCE HIGH");
		}
	}

	{
		int evCount = (PD8_HAS (PD8_KRELL_RELIC) ? 1 : 0)
				+ (PD16_HAS (PD20_UNDERTOW_SUBPOENA) ? 1 : 0)
				+ (PD8_HAS (PD8_DETECTIVE_SYNTHESIS) ? 1 : 0)
				+ (PD15_IsTrailComplete (5) ? 1 : 0)
				+ (GET_GAME_STATE (ZOQFOT_VISITS) > 0 ? 1 : 0);
		if (!PD16_HAS (PD20_LANTERN_SUMMIT_HELD)
				&& (PD16_HAS (PD20_MIDGAME_SURGE_SEEN) || evCount >= 2))
		{
			static UNICODE pd20_lbl_summit[] =
					"Convene the Open-Lantern Summit: unseal Order 44-Null & share Watch charts across the Drift!";
			DoResponsePhrase ((RESPONSE_REF)0x7592, NormalStarbase, pd20_lbl_summit);
		}
	}
	if (PD16_GET_FIELD (PD16_HOLLOWED_SHIFT, PD16_HOLLOWED_MASK) == PD16_HOLLOWED_EVACUATED
			&& !PD16_HAS (PD16_HOLLOWED_LANTERN_ACK))
	{
		static UNICODE pd16_lbl_hol_ack[] =
				"Caretaker Laleel -- forty-two Hollowed families from a dimmed star need warm shelter!";
		DoResponsePhrase ((RESPONSE_REF)0x7475, NormalStarbase, pd16_lbl_hol_ack);
	}
	if (PD15_IsTrailComplete (5) && !PD16_HAS (PD16_TRAIL5_LALEEL))
	{
		static UNICODE pd16_lbl_t5_sb[] =
				"Caretaker Laleel -- I read all four Watchman's Notes, including Order 44-Null and Scout Lira.";
		DoResponsePhrase ((RESPONSE_REF)0x7474, NormalStarbase, pd16_lbl_t5_sb);
	}
	if (PD8_HAS (PD8_KRELL_RELIC) && !PD8_HAS (PD8_LALEEL_RELIC_SHOWN))
		Response (aliens_on_earth, NormalStarbase);
	if (GLOBAL_SIS (TotalElementMass))
		Response (have_minerals, SellMinerals);
	if (DiscussDevices (FALSE))
		Response (new_devices, NormalStarbase);
	if (CurBulletinMask)
		Response (repeat_bulletins, NormalStarbase);
	{
		static UNICODE pd9_sb_hull[128];
		snprintf (pd9_sb_hull, sizeof pd9_sb_hull,
				"Open the Flagship Hull Bay (%s, %d decoded).",
				PD9_GetChassisInfo (PD9_GetActiveChassis ())->shortName,
				PD9_GetUnlockedChassisCount ());
		DoResponsePhrase (0x7200, DoLanternChassisBay, pd9_sb_hull);
	}
	PD21_OfferBarterMenu (PD21_HUB_LALEEL, NormalStarbase);
	Response (need_info, NeedInfo);
	Response (goodbye_commander, ByeBye);
}

static void
DoLanternChassisBay (RESPONSE_REF R)
{
	static UNICODE sb_eq[PD9_NUM_CHASSIS][128];
	static UNICODE sb_view[128];
	static UNICODE sb_back[64];
	UNICODE detail[384];
	int i, active;

	if (R == 0x7208)
	{
		const PD9ChassisInfo *ci;
		PD9_ShowBlueprintViewer (PD9_GetActiveChassis ());
		ci = PD9_GetChassisInfo (PD9_GetActiveChassis ());
		NPCPhrase (NORMAL_HELLO_B);
		snprintf (detail, sizeof detail,
				"\nActive hull: %s (%s), %d decoded hull blueprint%s archived. Choose any owned blueprint below to fabricate and commission it in our drydock.",
				ci->name, ci->perkSummary, PD9_GetUnlockedChassisCount (),
				PD9_GetUnlockedChassisCount () == 1 ? "" : "s");
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/pd18_laleel_hull_inspect.ogg", detail);
	}
	else if (R >= 0x7201 && R <= 0x7204)
	{
		int target = (int)(R - 0x7201);
		BOOLEAN hadCracks = (PD16_GET_DAMAGED_SLOTS () > 0u) ? TRUE : FALSE;
		if (PD9_SetActiveChassis (target))
		{
			const PD9ChassisInfo *ci = PD9_GetChassisInfo (target);
			UNICODE banner[48];
			NPCPhrase (NORMAL_HELLO_A);
			snprintf (detail, sizeof detail,
					"\nLantern drydock fabrication complete -- modules, cargo, and crew commissioned aboard %s (%s). %s.%s Echo: %d/10.",
					ci->name, ci->role, ci->perkSummary,
					(hadCracks && target != PD9_CHASSIS_VANGUARD)
							? " Every internal bay was spun fresh and clear of rift cracks!"
							: "",
					PD5_GetEchoLevel ());
			PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/pd18_laleel_hull_built.ogg", detail);
			snprintf (banner, sizeof banner, "BUILT: %s (ECHO %d)",
					ci->shortName, PD5_GetEchoLevel ());
			DrawSISMessage (banner);
		}
	}
	else
	{
		const PD9ChassisInfo *ci = PD9_GetChassisInfo (PD9_GetActiveChassis ());
		NPCPhrase (NORMAL_HELLO_B);
		snprintf (detail, sizeof detail,
				"\nActive hull: %s (%s), %d decoded hull blueprint%s archived. Acquire encrypted hull blueprints in the Drift, then build and commission them here.",
				ci->name, ci->perkSummary, PD9_GetUnlockedChassisCount (),
				PD9_GetUnlockedChassisCount () == 1 ? "" : "s");
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/pd18_laleel_hull_menu.ogg", detail);
	}

	snprintf (sb_view, sizeof sb_view,
			"Inspect Decoded Ship Blueprints.");
	DoResponsePhrase (0x7208, DoLanternChassisBay, sb_view);

	active = PD9_GetActiveChassis ();
	for (i = 0; i < PD9_NUM_CHASSIS; ++i)
	{
		if (i != active && PD9_IsChassisUnlocked (i))
		{
			const PD9ChassisInfo *ci = PD9_GetChassisInfo (i);
			snprintf (sb_eq[i], sizeof sb_eq[i],
					"Build and commission %s (%s).", ci->name, ci->perkSummary);
			DoResponsePhrase ((RESPONSE_REF)(0x7201 + i), DoLanternChassisBay, sb_eq[i]);
		}
	}
	snprintf (sb_back, sizeof sb_back, "Return to Caretaker Laleel.");
	DoResponsePhrase (0x7209, NormalStarbase, sb_back);
}

static void
SellMinerals (RESPONSE_REF R)
{
	COUNT total = 0;
	RESPONSE_REF pStr = 0;

	if (optSpeech)
	{
		total = DoSellMinerals ();

		pStr = EveryOnesACritic (total);

		NPCPhrase (pStr);
		if (pStr == LIGHT_LOAD_C0)
			NPCPhrase (LIGHT_LOAD_C1);
	}
	else
	{
		COUNT amount[NUM_ELEMENT_CATEGORIES], Ru[NUM_ELEMENT_CATEGORIES];
		COUNT i, sseg;
		COUNT seg = 0;
		COUNT count = 0;

		NPCPhrase (CARGO_LIST);
		for (i = 0; i < NUM_ELEMENT_CATEGORIES; ++i)
		{
			if ((amount[seg] = GLOBAL_SIS (ElementAmounts[i])) != 0)
			{
				Ru[seg] = amount[seg] * GLOBAL (ElementWorth[i]);
				if (count > 0)
					NPCPhrase (ELLIPSES);
				else
					NPCPhrase (BLANK);
				NPCNumber(amount[seg], NULL);
				NPCPhrase_splice (KILOTONS_OF);
				NPCPhrase_splice (COMMONR + i);
				NPCPhrase_splice (FOR);
				NPCNumber (Ru[seg], NULL);
				NPCPhrase (RESUNITS);
				total += Ru[seg];
				seg++;
				GLOBAL_SIS (ElementAmounts[i]) = 0;
				++count;
			}
		}

		pStr = EveryOnesACritic (total);

		NPCPhrase (pStr);
		if (pStr == LIGHT_LOAD_C0)
			NPCPhrase (LIGHT_LOAD_C1);

		for (sseg = 1; sseg < seg + 1; sseg++)
		{
			AlienTalkSegue (sseg);
			GLOBAL_SIS (TotalElementMass) -= amount[sseg - 1];
			DeltaSISGauges (0, 0, Ru[sseg - 1]);
			ClearSISRect (DRAW_SIS_DISPLAY);
		}
	}

	NormalStarbase (R);
}

static void
Intro (void)
{
	NormalStarbase (0);
}

static COUNT
uninit_starbase (void)
{
	luaUqm_comm_uninit ();
	return (0);
}

static void
post_starbase_enc (void)
{
	SET_GAME_STATE (MOONBASE_ON_SHIP, 0);
	if (GET_GAME_STATE (CHMMR_BOMB_STATE) == 2)
	{
		SET_GAME_STATE (CHMMR_BOMB_STATE, 3);
	}
}

LOCDATA*
init_starbase_comm ()
{
	LOCDATA *retval;

	commander_desc.init_encounter_func = Intro;
	commander_desc.post_encounter_func = post_starbase_enc;
	commander_desc.uninit_encounter_func = uninit_starbase;

	luaUqm_comm_init (NULL, NULL_RESOURCE);
			// Initialise Lua for string interpolation. This will be
			// generalised in the future.

	commander_desc.AlienTextWidth = RES_SCALE (143);
	commander_desc.AlienTextBaseline.x = RES_SCALE (164)
			- (SAFE_NEG (2) * 2);
	commander_desc.AlienTextBaseline.y = RES_SCALE (20);

	// use alternate Starbase track if available
	altResFlags |= USE_ALT_SONG;

	if (is3DO (optFlagshipColor))
		altResFlags |= USE_ALT_FRAME;

	CurBulletinMask = 0;
	setSegue (Segue_peace);
	retval = &commander_desc;

	return (retval);
}
