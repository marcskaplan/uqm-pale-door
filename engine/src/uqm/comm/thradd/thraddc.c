//Copyright Paul Reiche, Fred Ford. 1992-2002
/*
 * Beyond the Pale Door v0.32 — SALVAGE CAPTAIN RASK & THE KESH SALVAGE CLANS
 * Full animated & voiced communications screen (THRADD_CONVERSATION)
 * encountered across the Kesh Raider Sphere (Epsilon Shifting, 487.9 : 720.1)
 * and at dimmed [STATIC] frontier salvage claims.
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

#define RASK_R_BUY_REQUIEM ((RESPONSE_REF)0x7521)
#define RASK_R_PACT        ((RESPONSE_REF)0x7522)
#define RASK_R_HIRE_WING   ((RESPONSE_REF)0x7523)
#define RASK_R_ASK_MENU    ((RESPONSE_REF)0x7524)
#define RASK_R_LEAVE_PEACE ((RESPONSE_REF)0x7525)
#define RASK_R_FIGHT       ((RESPONSE_REF)0x7526)

#define RASK_R_Q_WHO       ((RESPONSE_REF)0x7530)
#define RASK_R_Q_TALLY     ((RESPONSE_REF)0x7531)
#define RASK_R_Q_KRAG      ((RESPONSE_REF)0x7532)
#define RASK_R_Q_HOLLOWED  ((RESPONSE_REF)0x7533)
#define RASK_R_Q_BACK      ((RESPONSE_REF)0x753F)

static LOCDATA thradd_desc =
{
	THRADD_CONVERSATION, /* AlienConv */
	NULL, /* init_encounter_func */
	NULL, /* post_encounter_func */
	NULL, /* uninit_encounter_func */
	THRADD_PMAP_ANIM, /* AlienFrame */
	THRADD_FONT, /* AlienFont */
	WHITE_COLOR_INIT, /* AlienTextFColor */
	BLACK_COLOR_INIT, /* AlienTextBColor */
	{0, 0}, /* AlienTextBaseline */
	0, /* AlienTextWidth */
	ALIGN_CENTER, /* AlienTextAlign */
	VALIGN_TOP, /* AlienTextValign */
	NULL_RESOURCE, /* AlienColorMap */
	THRADD_MUSIC, /* AlienSong */
	{
		NULL_RESOURCE, /* AlienAltFrame */
		NULL_RESOURCE, /* AlienAltColorMap */
		NULL_RESOURCE, /* AlienAltSong */
	},
	THRADD_CONVERSATION_PHRASES, /* PlayerPhrases */
	0, /* NumAnimations (custom 4-frame 243x107 Salvage Captain Rask portrait) */
	{
		{ 0, 0, 0, 0, 0, 0, 0, 0 },
	},
	{ 0, 0, 0, 0, 0, 0, 0, 0 },
	{ /* AlienTalkDesc - 4-frame Requiem cylinder pulse */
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
static BOOLEAN s_q_tally = FALSE;
static BOOLEAN s_q_krag = FALSE;
static BOOLEAN s_q_hollow = FALSE;

static void RaskMainMenu (RESPONSE_REF R);

static void
rask_record_bonus_requiem (void)
{
	int s;
	for (s = 0; s < 12; ++s)
	{
		if (!(GET_GAME_STATE (PD14_FLAGS) & (1u << (unsigned)s)))
		{
			PD13_RecordRequiem (s);
			return;
		}
	}
}

static void
RaskExit (RESPONSE_REF R)
{
	if (R == RASK_R_FIGHT)
	{
		setSegue (Segue_hostile);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/rask_fight.ogg",
				"Big talk from a tourist wearing Precursor trim! All Kesh Torch-Cutters, kick in the afterburners, lay plasma across their bow, and peel that hull down to bare ribs!");
		return;
	}
	setSegue (Segue_peace);
	PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/rask_peace.ogg",
			"Clear skies and fat scrap-hauls, Captain! Keep your sensors sharp around the dark rim -- if a sun flickers out, our torches will see you on the salvage line.");
}

static void
RaskQuestionMenu (RESPONSE_REF R)
{
	static char qWho[]    = "Who are the Kesh Salvage Clans, and why prowl darkened stars?";
	static char qTally[]  = "The Tally says you welded their brass cease-and-desist plaques onto your bridge.";
	static char qKrag[]   = "Do your cutters haul scrap for Factor Krag's Korrak Syndicate?";
	static char qHollow[] = "The Mycelids and Hollowed say strip-miners steal living memories from sleeping worlds.";
	static char qBack[]   = "Enough talk -- let's settle this salvage claim.";

	if (R == RASK_R_Q_BACK)
	{
		RaskMainMenu (R);
		return;
	}

	if (R == RASK_R_Q_WHO)
	{
		s_q_who = TRUE;
		PD15_GrantKnowledge (PD15_KNOW_KESH | PD15_KNOW_CONCORD);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/rask_q_who.ogg",
				"Five thousand years ago our ancestors bolted the outer Concord harbours together with four hands and a torch-spanner. When the Tariff Schism and the First Hush killed the lamps, nobody sent rescue barges for the dockyards! So we strapped oversized plasma afterburners onto our work-cutters and made a living pulling black boxes out of frozen skies before the Void-Shards chew them up.");
	}
	else if (R == RASK_R_Q_TALLY)
	{
		s_q_tally = TRUE;
		PD14_SET (PD20_KESH_CITATIONS_ASKED);
		PD15_GrantKnowledge (PD15_KNOW_TALLY | PD15_KNOW_KESH);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/rask_q_tally.ogg",
				"Ha! Look right behind my shoulder, Captain! Finest high-tensile Concord brass in the Drift! Every time one of those clicking abacus drones mails me a harbour citation, my welder bolts it over a hull leak -- three more tickets and my bridge will be completely laser-proof!");
	}
	else if (R == RASK_R_Q_KRAG)
	{
		s_q_krag = TRUE;
		PD15_GrantKnowledge (PD15_KNOW_DRUUGE | PD15_KNOW_KESH);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/rask_q_krag.ogg",
				"Factor Krag?! That ledger-puff sits beside a warm furnace at Beta Smiling Reef buying our frost-burned gaskets for pennies while lecturing us about 'syndicate compliance'. The Kesh bow to no desk-factor -- we trade with whoever pays honest metal on the barrelhead.");
	}
	else if (R == RASK_R_Q_HOLLOWED)
	{
		s_q_hollow = TRUE;
		PD15_GrantKnowledge (PD15_KNOW_HOLLOWED | PD15_KNOW_FIRST_HUSH);
		PD15_AddStarLead (2011, 3043, "THETA LANTHORN REFUGE", "CAPT. RASK");
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/rask_q_hollowed.ogg",
				"Look, I have rules on my bridge: if an infrared sweep shows warm breath beneath a frosted dome, my crew leaves the roof alone -- like Elder Mara's quiet refuge out near Theta Lanthorn. Some wilder cousin-clans got greedy prizing Requiem cylinders off active relays, and if you want an alliance that keeps every clan off Hollowed roofs, put an honest salvage charter on the table.");
	}
	else
	{
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/rask_q_open.ogg",
				"Make it quick, shiny keel -- my afterburner coils cool fast in dead space, and time is salvage.");
	}

	if (!s_q_who)
		DoResponsePhrase (RASK_R_Q_WHO, RaskQuestionMenu, qWho);
	if (!s_q_tally && PD15_HasKnowledge (PD15_KNOW_TALLY))
		DoResponsePhrase (RASK_R_Q_TALLY, RaskQuestionMenu, qTally);
	if (!s_q_krag && PD15_HasKnowledge (PD15_KNOW_DRUUGE))
		DoResponsePhrase (RASK_R_Q_KRAG, RaskQuestionMenu, qKrag);
	if (!s_q_hollow && PD15_HasKnowledge (PD15_KNOW_SUPOX | PD15_KNOW_HOLLOWED | PD15_KNOW_FIRST_HUSH))
		DoResponsePhrase (RASK_R_Q_HOLLOWED, RaskQuestionMenu, qHollow);
	DoResponsePhrase (RASK_R_Q_BACK, RaskQuestionMenu, qBack);
}

static void
RaskMainMenu (RESPONSE_REF R)
{
	static char optBuy[]   = "Buy your salvaged First-Hush Black-Box Requiem (-1,200 RU, +Requiem).";
	static char optPact[]  = "Sign a Frontier Salvage Pact: spare all Hollowed domes & ally the Kesh Clans (+600 RU, +2 Cutters).";
	static char optHire[]  = "Hire two Kesh Torch-Cutter outriders for our fleet (-900 RU).";
	static char optAsk[]   = "Ask Captain Rask about Kesh salvage lanes and frontier rivals...";
	static char optPeace[] = "Fair salvage, Captain Rask. Clearing your claim peacefully.";
	static char optFight[] = "Drop that stolen Requiem or eat plasma, scavenger!";

	int kState = PD16_GET_FIELD (PD16_KESH_SHIFT, PD16_KESH_MASK);
	BOOLEAN allied = (CheckAlliance (THRADDASH_SHIP) == GOOD_GUY) || (kState == PD16_KESH_TRUCE);

	if (R == RASK_R_ASK_MENU)
	{
		RaskQuestionMenu ((RESPONSE_REF)0);
		return;
	}
	else if (R == RASK_R_BUY_REQUIEM)
	{
		if (GLOBAL_SIS (ResUnits) < 1200)
		{
			DrawSISMessage ("NEED 1200 RU TO BUY REQUIEM");
			PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/rask_low_ru.ogg",
					"Easy there, Captain -- your credit hopper is rattling dry! Come back with proper salvage scrip, or strike a lane charter with us instead.");
		}
		else
		{
			DeltaSISGauges (0, 0, -1200);
			rask_record_bonus_requiem ();
			PD16_SET_FIELD (PD16_KESH_SHIFT, PD16_KESH_MASK, PD16_KESH_BOUGHT);
			setSegue (Segue_peace);
			DrawSISMessage ("BOUGHT REQUIEM FROM KESH (-1200 RU)");
			kState = PD16_KESH_BOUGHT;
			PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/rask_buy.ogg",
					"Clean metal counted square! Tossing the uncracked First-Hush Black-Box Requiem straight into your cargo cradle --Root-Speaker Moss will weep happy spores when he hears how clean the recording stayed.");
		}
	}
	else if (R == RASK_R_PACT)
	{
		PD16_SET_FIELD (PD16_KESH_SHIFT, PD16_KESH_MASK, PD16_KESH_TRUCE);
		SetRaceAllied (THRADDASH_SHIP, TRUE);
		StartSphereTracking (THRADDASH_SHIP);
		if (EscortFeasibilityStudy (THRADDASH_SHIP) > 0)
			AddEscortShips (THRADDASH_SHIP, (EscortFeasibilityStudy (THRADDASH_SHIP) >= 2) ? 2 : 1);
		DeltaSISGauges (0, 0, 600);
		PD15_AddStarLead (2011, 3043, "THETA LANTHORN REFUGE", "CAPT. RASK");
		setSegue (Segue_peace);
		allied = TRUE;
		kState = PD16_KESH_TRUCE;
		DrawSISMessage ("KESH SALVAGE PACT! +2 TORCH-CUTTERS +600 RU");
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/rask_pact.ogg",
				"Spit on all four palms and stamp it! By my torch, every Kesh clan across Epsilon Shifting will leave Hollowed shelters and Mycelid Requiem beacons untouched. Take your share of our border haul and two fast Torch-Cutters to scorch any Void-Shard tailing your stern!");
	}
	else if (R == RASK_R_HIRE_WING)
	{
		if (GLOBAL_SIS (ResUnits) < 900)
		{
			DrawSISMessage ("NEED 900 RU FOR KESH WING");
			PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/rask_low_ru.ogg",
					"Easy there, Captain -- your credit hopper is rattling dry! Come back with proper salvage scrip, or strike a lane charter with us instead.");
		}
		else if (EscortFeasibilityStudy (THRADDASH_SHIP) == 0)
		{
			DrawSISMessage ("ESCORT FLEET FULL");
			PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/rask_fleet_full.ogg",
					"Your formation bays are packed stem to stern already! Free up an escort berth and my cutters will lock right onto your wake.");
		}
		else
		{
			COUNT n = (EscortFeasibilityStudy (THRADDASH_SHIP) >= 2) ? 2 : 1;
			DeltaSISGauges (0, 0, -900);
			AddEscortShips (THRADDASH_SHIP, n);
			DrawSISMessage ("+KESH TORCH-CUTTER ESCORTS (-900 RU)");
			PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/rask_hire.ogg",
					"Afterburners primed and plasma nozzles hot! My quickest Torch-Cutter pilots are sliding onto your wing -- point them at a hostile keel and watch them carve figure-eights!");
		}
	}

	if (kState == PD16_KESH_UNMET || kState == PD16_KESH_FOUGHT_WON)
		DoResponsePhrase (RASK_R_BUY_REQUIEM, RaskMainMenu, optBuy);
	if (!allied)
		DoResponsePhrase (RASK_R_PACT, RaskMainMenu, optPact);
	if (allied && EscortFeasibilityStudy (THRADDASH_SHIP) > 0)
		DoResponsePhrase (RASK_R_HIRE_WING, RaskMainMenu, optHire);
	PD21_OfferBarterMenu (PD21_HUB_RASK, RaskMainMenu);
	DoResponsePhrase (RASK_R_ASK_MENU, RaskMainMenu, optAsk);
	if (allied || kState == PD16_KESH_BOUGHT)
		DoResponsePhrase (RASK_R_LEAVE_PEACE, RaskExit, optPeace);
	if (!allied)
		DoResponsePhrase (RASK_R_FIGHT, RaskExit, optFight);
}

static void
Intro (void)
{
	int kState = PD16_GET_FIELD (PD16_KESH_SHIFT, PD16_KESH_MASK);
	BYTE visits = GET_GAME_STATE (THRADD_VISITS);

	s_q_who = FALSE;
	s_q_tally = FALSE;
	s_q_krag = FALSE;
	s_q_hollow = FALSE;

	if (visits < 250)
		SET_GAME_STATE (THRADD_VISITS, visits + 1);
	StartSphereTracking (THRADDASH_SHIP);
	PD15_GrantKnowledge (PD15_KNOW_KESH | PD15_KNOW_CONCORD);
	PD15_AddStarLead (4879, 7201, "EPSILON SHIFTING YARDS", "CAPT. RASK");

	if (CheckAlliance (THRADDASH_SHIP) == GOOD_GUY || kState == PD16_KESH_TRUCE)
	{
		setSegue (Segue_peace);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/rask_intro_allied.ogg",
				"Four-handed salute, pact-partner! Salvage Captain Rask on the horn -- all Kesh cutters have kept Hollowed roofs off-limits, and our Epsilon Shifting yards have fresh Torch-Cutters fuelled whenever your fleet needs fast outriders!");
	}
	else if (kState == PD16_KESH_FOUGHT_WON)
	{
		setSegue (Segue_peace);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/rask_intro_beaten.ogg",
				"Whoa, hold your batteries! My hull welders just finished patching the scorch marks you left across my rudder! Maybe we talk salvage business like civilized captains before anybody lights an afterburner?");
	}
	else
	{
		setSegue (Segue_hostile);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/rask_intro_hostile.ogg",
				"Hold right there, shiny Orion flagship! Salvage Captain Rask of the Kesh Salvage Clans, and you are drifting across our frost-claim! I have an uncracked First-Hush Black-Box cylinder in one hand and a hot torch-trigger in the other -- state your bid or clear the lane!");
	}

	RaskMainMenu ((RESPONSE_REF)0);
}

static COUNT
uninit_thradd (void)
{
	luaUqm_comm_uninit ();
	return (0);
}

static void
post_thradd_enc (void)
{
	/* Record victory if player fought Kesh cutters via comm and won */
	if (PD16_GET_FIELD (PD16_KESH_SHIFT, PD16_KESH_MASK) == PD16_KESH_UNMET
			&& !(GLOBAL (CurrentActivity) & (CHECK_ABORT | CHECK_LOAD))
			&& GLOBAL_SIS (CrewEnlisted) != (COUNT)~0
			&& GetHeadLink (&GLOBAL (npc_built_ship_q)) == 0)
	{
		rask_record_bonus_requiem ();
		PD16_SET_FIELD (PD16_KESH_SHIFT, PD16_KESH_MASK, PD16_KESH_FOUGHT_WON);
		DeltaSISGauges (0, 0, 900);
		DrawSISMessage ("KESH CUTTERS ROUTED! +REQUIEM +900 RU");
	}
}

LOCDATA*
init_thradd_comm (void)
{
	thradd_desc.init_encounter_func = Intro;
	thradd_desc.post_encounter_func = post_thradd_enc;
	thradd_desc.uninit_encounter_func = uninit_thradd;

	luaUqm_comm_init (NULL, NULL_RESOURCE);

	thradd_desc.AlienTextBaseline.x = TEXT_X_OFFS + (SIS_TEXT_WIDTH >> 1);
	thradd_desc.AlienTextBaseline.y = 0;
	thradd_desc.AlienTextWidth = SIS_TEXT_WIDTH - RES_SCALE (16);

	if (CheckAlliance (THRADDASH_SHIP) == GOOD_GUY)
		setSegue (Segue_peace);
	else
		setSegue (Segue_hostile);

	return (&thradd_desc);
}
