//Copyright Paul Reiche, Fred Ford. 1992-2002
/*
 * Beyond the Pale Door v0.32 — MAGISTRATE VERO & THE UNDERTOW COURT
 * Full animated & voiced communications screen (YEHAT_CONVERSATION)
 * encountered at the Undertow Toll-Court (US 368.0 : 492.0) in Under-Space
 * and across dimensional boundary patrols.
 */

#include "../commall.h"
#include "resinst.h"
#include "strings.h"

#include <stdio.h>
#include "uqm/lua/luacomm.h"
#include "uqm/build.h"
#include "uqm/gameev.h"
#include "uqm/setup.h"
#include "uqm/sis.h"
#include "uqm/starmap.h"
#include "uqm/pd15_world_depth.h"
#include "uqm/pd21_barter.h"

#define VERO_R_PRECEDENT  ((RESPONSE_REF)0x7561)
#define VERO_R_PAY_TOLL   ((RESPONSE_REF)0x7562)
#define VERO_R_ESCORT     ((RESPONSE_REF)0x7563)
#define VERO_R_ASK_MENU   ((RESPONSE_REF)0x7564)
#define VERO_R_PEACE      ((RESPONSE_REF)0x7565)
#define VERO_R_FIGHT      ((RESPONSE_REF)0x7566)

#define VERO_R_Q_WHO      ((RESPONSE_REF)0x7570)
#define VERO_R_Q_LALEEL   ((RESPONSE_REF)0x7571)
#define VERO_R_Q_ORZ      ((RESPONSE_REF)0x7572)
#define VERO_R_Q_MIRROR   ((RESPONSE_REF)0x7573)
#define VERO_R_Q_BACK     ((RESPONSE_REF)0x757F)

static LOCDATA yehat_desc =
{
	YEHAT_CONVERSATION, /* AlienConv */
	NULL, /* init_encounter_func */
	NULL, /* post_encounter_func */
	NULL, /* uninit_encounter_func */
	YEHAT_PMAP_ANIM, /* AlienFrame */
	YEHAT_FONT, /* AlienFont */
	WHITE_COLOR_INIT, /* AlienTextFColor */
	BLACK_COLOR_INIT, /* AlienTextBColor */
	{0, 0}, /* AlienTextBaseline */
	0, /* AlienTextWidth */
	ALIGN_CENTER, /* AlienTextAlign */
	VALIGN_TOP, /* AlienTextValign */
	NULL_RESOURCE, /* AlienColorMap */
	YEHAT_MUSIC, /* AlienSong */
	{
		NULL_RESOURCE, /* AlienAltFrame */
		NULL_RESOURCE, /* AlienAltColorMap */
		NULL_RESOURCE, /* AlienAltSong */
	},
	YEHAT_CONVERSATION_PHRASES, /* PlayerPhrases */
	0, /* NumAnimations (custom 4-frame 243x107 Magistrate Vero portrait) */
	{
		{ 0, 0, 0, 0, 0, 0, 0, 0 },
	},
	{ 0, 0, 0, 0, 0, 0, 0, 0 },
	{ /* AlienTalkDesc - 4-frame crystalline crest & eddy scroll shimmer */
		1, /* StartIndex */
		3, /* NumFrames */
		0, /* AnimFlags */
		ONE_SECOND / 15, 0, /* FrameRate */
		ONE_SECOND / 12, 0, /* RestartRate */
		0, /* BlockMask */
	},
	NULL, /* AlienNumberSpeech */
	NULL, NULL, NULL,
	NULL,
	NULL,
};

static BOOLEAN s_q_who = FALSE;
static BOOLEAN s_q_laleel = FALSE;
static BOOLEAN s_q_orz = FALSE;
static BOOLEAN s_q_mirror = FALSE;

static void VeroMainMenu (RESPONSE_REF R);

static void
VeroExit (RESPONSE_REF R)
{
	if (R == VERO_R_FIGHT)
	{
		setSegue (Segue_hostile);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/vero_fight.ogg",
				"Contempt of the Undertow Bench! Bailiffs, unseal the Arbiter Galleons, raise judicial wards, and impound that unlicensed Precursor keel for dimensional trespassing!");
		return;
	}
	setSegue (Segue_peace);
	PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/vero_peace.ogg",
			"This tribunal stands adjourned. Keep your writ stamped and your wake tidy across our eddies, Captain.");
}

static void
VeroQuestionMenu (RESPONSE_REF R)
{
	static char qWho[]    = "What is the Undertow Court, and how do you hold court inside Under-Space?";
	static char qLaleel[] = "What grievance does your bench hold against Caretaker Laleel and The Lantern?";
	static char qOrz[]    = "The Orz claim they steer Arilou skiffs straight into your eddies as a joke.";
	static char qMirror[] = "Did a phase-silver twin of our flagship pass through your toll-gates before us?";
	static char qBack[]   = "Return to the tribunal docket.";

	if (R == VERO_R_Q_BACK)
	{
		VeroMainMenu (R);
		return;
	}

	if (R == VERO_R_Q_WHO)
	{
		s_q_who = TRUE;
		PD15_GrantKnowledge (PD15_KNOW_UNDERTOW | PD15_KNOW_PRECURSOR);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/vero_q_who.ogg",
				"While younger species squabble over rocky planets upstairs, the Undertow Court has adjudicated boundary easements along the dimensional seams between QuasiSpace and Below for eighty millennia. Every rift-jump bends our currents -- and unlike the Arilou, we actually keep proper receipts.");
	}
	else if (R == VERO_R_Q_LALEEL)
	{
		s_q_laleel = TRUE;
		PD15_GrantKnowledge (PD15_KNOW_ARILOU | PD15_KNOW_UNDERTOW);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/vero_q_laleel.ogg",
				"Docket Forty-Four-Null! Not only has Warden Laleel parked her glowing nightlight above our ceiling for fifty thousand years without paying a single eddy-easement fee, our clerks intercepted and notarized the sealed dispatch she buried five Earth years ago when your Sa-Matra blast cracked the hinge! Settle your standing with this bench and we will gladly release the Subpoenaed Watch-Ledger into your custody.");
	}
	else if (R == VERO_R_Q_ORZ)
	{
		s_q_orz = TRUE;
		PD15_GrantKnowledge (PD15_KNOW_ORZ | PD15_KNOW_UNDERTOW);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/vero_q_orz.ogg",
				"Ugh, do not mention those boisterous multi-fingered puddle-splashers in our courtroom! Every century they fold straight corridors into paper cranes and flick bewildered Arilou scouts across our bench like spitballs. Utterly devoid of jurisprudence.");
	}
	else if (R == VERO_R_Q_MIRROR)
	{
		s_q_mirror = TRUE;
		PD15_GrantKnowledge (PD15_KNOW_MIRROR | PD15_KNOW_UNDERTOW);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/vero_q_mirror.ogg",
				"Exhibit M-Prime! A battered silver duplicate of your very keel tore backward against the temporal current through Toll-Gate Seven, shedding chronometric ash toward the Amber Graveyard to the southwest. We tried to serve a summons, naturally, only to discover the respondent had not arrived in the Drift yet -- namely you.");
	}
	else
	{
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/vero_q_open.ogg",
				"Approach the bench with brevity, Captain. Dimensional eddies wait for no mortal windbag.");
	}

	if (!s_q_who)
		DoResponsePhrase (VERO_R_Q_WHO, VeroQuestionMenu, qWho);
	if (!s_q_laleel && PD15_HasKnowledge (PD15_KNOW_ARILOU))
		DoResponsePhrase (VERO_R_Q_LALEEL, VeroQuestionMenu, qLaleel);
	if (!s_q_orz && PD15_HasKnowledge (PD15_KNOW_ORZ))
		DoResponsePhrase (VERO_R_Q_ORZ, VeroQuestionMenu, qOrz);
	if (!s_q_mirror && PD15_HasKnowledge (PD15_KNOW_MIRROR))
		DoResponsePhrase (VERO_R_Q_MIRROR, VeroQuestionMenu, qMirror);
	DoResponsePhrase (VERO_R_Q_BACK, VeroQuestionMenu, qBack);
}

static void
VeroMainMenu (RESPONSE_REF R)
{
	static char optPrec[]   = "Cite Concord Five-Lamp Charter Precedent for diplomatic immunity & claim the Watch-Ledger.";
	static char optBronze[] = "Tender 1 Counter-Phase Bell-Bronze Ingot for Easement Writ & Watch-Ledger (0 RU).";
	static char optPay[]    = "Pay the Dimensional Easement Assessment (-1,600 RU) & claim the Subpoenaed Watch-Ledger.";
	static char optEscort[] = "Requisition an Undertow Arbiter Galleon bailiff wing.";
	static char optAsk[]    = "Address Magistrate Vero on Undertow law and intercepted records...";
	static char optPeace[]  = "With respect to the Bench, resuming transit across Under-Space.";
	static char optFight[]  = "We recognize no toll-court in the abyss -- clear our bow!";

	int uState = PD16_GET_FIELD (PD20_UNDERTOW_SHIFT, PD20_UNDERTOW_MASK);
	BOOLEAN hasCharter = (GET_GAME_STATE (DESTRUCT_CODE_ON_SHIP) != 0)
			|| (PD15_GetLoreTrailsFound () > 0)
			|| PD14_HAS (PD20_HOLLOWED_FIFTH_LAMP);
	BOOLEAN cleared = (uState != PD20_UNDERTOW_UNMET)
			|| (CheckAlliance (YEHAT_SHIP) == GOOD_GUY);

	if (R == VERO_R_ASK_MENU)
	{
		VeroQuestionMenu ((RESPONSE_REF)0);
		return;
	}
	else if (R == VERO_R_PRECEDENT)
	{
		PD16_SET_FIELD (PD20_UNDERTOW_SHIFT, PD20_UNDERTOW_MASK, PD20_UNDERTOW_PRECEDENT);
		PD16_SET (PD20_UNDERTOW_SUBPOENA);
		PD8_SET (PD8_KRELL_RELIC);
		SetRaceAllied (YEHAT_SHIP, TRUE);
		if (EscortFeasibilityStudy (YEHAT_SHIP) > 0)
			AddEscortShips (YEHAT_SHIP, (EscortFeasibilityStudy (YEHAT_SHIP) >= 2) ? 2 : 1);
		setSegue (Segue_peace);
		cleared = TRUE;
		uState = PD20_UNDERTOW_PRECEDENT;
		DrawSISMessage ("WRIT GRANTED! +SUBPOENA +2 ARBITERS");
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/vero_precedent.ogg",
				"Well, bless my crystalline scales -- a genuine Concord of Five Lamps treaty citation! Under Article Nine of the Five-Lamp Easement Compact, your flagship holds sovereign diplomatic immunity across every eddy in Below! Take our notarized Subpoenaed Watch-Ledger on Warden Laleel's Order Forty-Four-Null, along with two Arbiter Galleons as judicial escort!");
	}
	else if (R == (RESPONSE_REF)0x7567 && PD21_GetCommodity (PD21_COM_BELL_BRONZE) > 0)
	{
		PD21_AddCommodity (PD21_COM_BELL_BRONZE, -1);
		PD16_SET_FIELD (PD20_UNDERTOW_SHIFT, PD20_UNDERTOW_MASK, PD20_UNDERTOW_PAID);
		PD16_SET (PD20_UNDERTOW_SUBPOENA);
		PD8_SET (PD8_KRELL_RELIC);
		SetRaceAllied (YEHAT_SHIP, TRUE);
		if (EscortFeasibilityStudy (YEHAT_SHIP) > 0)
			AddEscortShips (YEHAT_SHIP, 1);
		setSegue (Segue_peace);
		cleared = TRUE;
		uState = PD20_UNDERTOW_PAID;
		DrawSISMessage ("BELL-BRONZE WRIT! +SUBPOENA +ARBITER");
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/vero_paid.ogg",
				"Easement assessment balanced and sealed in gold wax! If only Caretaker Laleel possessed half your fiscal decorum. Here is your perpetual Under-Space Writ, our notarized Watch-Ledger on Order Forty-Four-Null, and an Arbiter Galleon to escort your helm.");
	}
	else if (R == VERO_R_PAY_TOLL)
	{
		if (GLOBAL_SIS (ResUnits) < 1600)
		{
			DrawSISMessage ("NEED 1600 RU FOR EASEMENT WRIT");
			PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/vero_low_ru.ogg",
					"A charming gesture, Captain, except your treasury holds fewer credits than an Arilou apology. Return with proper tender or cite a valid Concord treaty.");
		}
		else
		{
			DeltaSISGauges (0, 0, -1600);
			PD16_SET_FIELD (PD20_UNDERTOW_SHIFT, PD20_UNDERTOW_MASK, PD20_UNDERTOW_PAID);
			PD16_SET (PD20_UNDERTOW_SUBPOENA);
			PD8_SET (PD8_KRELL_RELIC);
			SetRaceAllied (YEHAT_SHIP, TRUE);
			if (EscortFeasibilityStudy (YEHAT_SHIP) > 0)
				AddEscortShips (YEHAT_SHIP, 1);
			setSegue (Segue_peace);
			cleared = TRUE;
			uState = PD20_UNDERTOW_PAID;
			DrawSISMessage ("EASEMENT PAID! +SUBPOENA +ARBITER");
			PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/vero_paid.ogg",
					"Easement assessment balanced and sealed in gold wax! If only Caretaker Laleel possessed half your fiscal decorum. Here is your perpetual Under-Space Writ, our notarized Watch-Ledger on Order Forty-Four-Null, and an Arbiter Galleon to escort your helm.");
		}
	}
	else if (R == VERO_R_ESCORT)
	{
		if (EscortFeasibilityStudy (YEHAT_SHIP) == 0)
		{
			DrawSISMessage ("ESCORT FLEET FULL");
			PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/vero_fleet_full.ogg",
					"Your fleet formation is already packed to the statutory limit, Captain. Return when a berth vacates.");
		}
		else
		{
			AddEscortShips (YEHAT_SHIP, 1);
			DrawSISMessage ("+1 UNDERTOW ARBITER GALLEON");
			PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/vero_escort.ogg",
					"Dispatching an Arbiter Galleon to uphold your right-of-way across Below. Let the Void-Shards argue with twin edict cannons!");
		}
	}

	if (!cleared && hasCharter)
		DoResponsePhrase (VERO_R_PRECEDENT, VeroMainMenu, optPrec);
	if (!cleared && PD21_GetCommodity (PD21_COM_BELL_BRONZE) > 0)
		DoResponsePhrase ((RESPONSE_REF)0x7567, VeroMainMenu, optBronze);
	if (!cleared)
		DoResponsePhrase (VERO_R_PAY_TOLL, VeroMainMenu, optPay);
	if (cleared && uState >= PD20_UNDERTOW_PAID && EscortFeasibilityStudy (YEHAT_SHIP) > 0)
		DoResponsePhrase (VERO_R_ESCORT, VeroMainMenu, optEscort);
	if (cleared)
		PD21_OfferBarterMenu (PD21_HUB_VERO, VeroMainMenu);
	DoResponsePhrase (VERO_R_ASK_MENU, VeroMainMenu, optAsk);
	if (cleared)
		DoResponsePhrase (VERO_R_PEACE, VeroExit, optPeace);
	if (!cleared)
		DoResponsePhrase (VERO_R_FIGHT, VeroExit, optFight);
}

static void
Intro (void)
{
	int uState = PD16_GET_FIELD (PD20_UNDERTOW_SHIFT, PD20_UNDERTOW_MASK);
	BYTE visits = GET_GAME_STATE (YEHAT_VISITS);

	s_q_who = FALSE;
	s_q_laleel = FALSE;
	s_q_orz = FALSE;
	s_q_mirror = FALSE;

	if (visits < 250)
		SET_GAME_STATE (YEHAT_VISITS, visits + 1);
	PD15_GrantKnowledge (PD15_KNOW_UNDERTOW);

	if (uState >= PD20_UNDERTOW_PAID || CheckAlliance (YEHAT_SHIP) == GOOD_GUY)
	{
		setSegue (Segue_peace);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/vero_intro_cleared.ogg",
				"The Undertow Court recognizes our licensed treaty-holder! Magistrate Vero presiding -- your writ remains in exemplary standing across all abyssal currents, Captain.");
	}
	else if (uState == PD20_UNDERTOW_FOUGHT_WON)
	{
		setSegue (Segue_peace);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/vero_intro_fought.ogg",
				"Order, order in the eddy! Having demonstrated... persuasive ballistic precedent against our bailiffs, this bench grants your keel provisional right-of-way and releases our Subpoenaed Watch-Ledger into the record.");
	}
	else
	{
		setSegue (Segue_hostile);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/vero_intro_first.ogg",
				"Halt in the name of the Undertow Bench! Magistrate Vero presiding over Eddy District Seven! You are piloting an unbonded Precursor-ribbed hull across sovereign dimensional currents -- present Concord treaty immunity, settle your easement assessment, or answer to our Arbiter Galleons!");
	}

	VeroMainMenu ((RESPONSE_REF)0);
}

static COUNT
uninit_yehat (void)
{
	luaUqm_comm_uninit ();
	return (0);
}

static void
post_yehat_enc (void)
{
	if (PD16_GET_FIELD (PD20_UNDERTOW_SHIFT, PD20_UNDERTOW_MASK) == PD20_UNDERTOW_UNMET
			&& !(GLOBAL (CurrentActivity) & (CHECK_ABORT | CHECK_LOAD))
			&& GLOBAL_SIS (CrewEnlisted) != (COUNT)~0
			&& GetHeadLink (&GLOBAL (npc_built_ship_q)) == 0)
	{
		PD16_SET_FIELD (PD20_UNDERTOW_SHIFT, PD20_UNDERTOW_MASK, PD20_UNDERTOW_FOUGHT_WON);
		PD16_SET (PD20_UNDERTOW_SUBPOENA);
		PD8_SET (PD8_KRELL_RELIC);
		DeltaSISGauges (0, 0, 1200);
		DrawSISMessage ("ARBITERS DEFEATED! +SUBPOENA +1200 RU");
	}
}

LOCDATA*
init_yehat_comm (void)
{
	yehat_desc.init_encounter_func = Intro;
	yehat_desc.post_encounter_func = post_yehat_enc;
	yehat_desc.uninit_encounter_func = uninit_yehat;

	luaUqm_comm_init (NULL, NULL_RESOURCE);

	yehat_desc.AlienTextBaseline.x = TEXT_X_OFFS + (SIS_TEXT_WIDTH >> 1);
	yehat_desc.AlienTextBaseline.y = 0;
	yehat_desc.AlienTextWidth = SIS_TEXT_WIDTH - RES_SCALE (16);

	if (PD16_GET_FIELD (PD20_UNDERTOW_SHIFT, PD20_UNDERTOW_MASK) != PD20_UNDERTOW_UNMET
			|| CheckAlliance (YEHAT_SHIP) == GOOD_GUY)
		setSegue (Segue_peace);
	else
		setSegue (Segue_hostile);

	return (&yehat_desc);
}
