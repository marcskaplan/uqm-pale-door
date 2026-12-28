//Copyright Paul Reiche, Fred Ford. 1992-2002
/*
 * Beyond the Pale Door v0.32 — EXILE MASTER VEX & THE BELLWRIGHTS' EXILES
 * Full animated & voiced communications screen (ILWRATH_CONVERSATION)
 * encountered across the cloaked Western Echo Frontier sphere and at the
 * Silent Chapel of Epsilon Silverwing I (025.0 : 458.3).
 */

#include "../commall.h"
#include "resinst.h"
#include "strings.h"

#include <stdio.h>
#include "uqm/gameev.h"
#include "uqm/build.h"
#include "uqm/races.h"
#include "uqm/lua/luacomm.h"
#include "uqm/setup.h"
#include "uqm/sis.h"
#include "uqm/starmap.h"
#include "uqm/pd15_world_depth.h"
#include "uqm/pd21_barter.h"

#define VEX_R_CLAPPER     ((RESPONSE_REF)0x7541)
#define VEX_R_ESCORT      ((RESPONSE_REF)0x7542)
#define VEX_R_ASK_MENU    ((RESPONSE_REF)0x7543)
#define VEX_R_PEACE       ((RESPONSE_REF)0x7544)
#define VEX_R_FIGHT       ((RESPONSE_REF)0x7545)

#define VEX_R_Q_WHO       ((RESPONSE_REF)0x7550)
#define VEX_R_Q_SOLA      ((RESPONSE_REF)0x7551)
#define VEX_R_Q_CULT      ((RESPONSE_REF)0x7552)
#define VEX_R_Q_HUSH      ((RESPONSE_REF)0x7553)
#define VEX_R_Q_BACK      ((RESPONSE_REF)0x755F)

static LOCDATA ilwrath_desc =
{
	ILWRATH_CONVERSATION, /* AlienConv */
	NULL, /* init_encounter_func */
	NULL, /* post_encounter_func */
	NULL, /* uninit_encounter_func */
	ILWRATH_PMAP_ANIM, /* AlienFrame */
	ILWRATH_FONT, /* AlienFont */
	WHITE_COLOR_INIT, /* AlienTextFColor */
	BLACK_COLOR_INIT, /* AlienTextBColor */
	{0, 0}, /* AlienTextBaseline */
	0, /* AlienTextWidth */
	ALIGN_CENTER, /* AlienTextAlign */
	VALIGN_TOP, /* AlienTextValign */
	NULL_RESOURCE, /* AlienColorMap */
	ILWRATH_MUSIC, /* AlienSong */
	{
		NULL_RESOURCE, /* AlienAltFrame */
		NULL_RESOURCE, /* AlienAltColorMap */
		NULL_RESOURCE, /* AlienAltSong */
	},
	ILWRATH_CONVERSATION_PHRASES, /* PlayerPhrases */
	0, /* NumAnimations (custom 4-frame 243x107 Exile Master Vex portrait) */
	{
		{ 0, 0, 0, 0, 0, 0, 0, 0 },
	},
	{ 0, 0, 0, 0, 0, 0, 0, 0 },
	{ /* AlienTalkDesc - 4-frame violet counter-phase bell ripple */
		1, /* StartIndex */
		3, /* NumFrames */
		0, /* AnimFlags */
		ONE_SECOND / 14, 0, /* FrameRate */
		ONE_SECOND / 11, 0, /* RestartRate */
		0, /* BlockMask */
	},
	NULL, /* AlienNumberSpeech */
	NULL, NULL, NULL,
	NULL,
	NULL,
};

static BOOLEAN s_q_who = FALSE;
static BOOLEAN s_q_sola = FALSE;
static BOOLEAN s_q_cult = FALSE;
static BOOLEAN s_q_hush = FALSE;
static BOOLEAN s_sola_bridged = FALSE;

static void VexMainMenu (RESPONSE_REF R);

static void
VexExit (RESPONSE_REF R)
{
	if (R == VEX_R_FIGHT)
	{
		if (PD16_GET_FIELD (PD20_EXILE_SHIFT, PD20_EXILE_MASK) == PD20_EXILE_UNMET)
			PD16_SET_FIELD (PD20_EXILE_SHIFT, PD20_EXILE_MASK, PD20_EXILE_FOUGHT);
		setSegue (Segue_hostile);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/vex_fight.ogg",
				"So be it, proud bell-ringer. Engaging phase-shrouds -- if you refuse to dampen your wake willingly, our Null-Chime Skiffs will quench your resonators before Below hears us both!");
		return;
	}
	setSegue (Segue_peace);
	PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/vex_peace.ogg",
			"Slip softly between the stars, Captain. Remember the paradox of bronze: a bell that only shouts cracks in the frost, while a bell paired with silence endures forever.");
}

static void
VexQuestionMenu (RESPONSE_REF R)
{
	static char qWho[]  = "Who are the Bellwrights' Exiles, and why is that black bell split in two?";
	static char qSola[] = "Cantor Sola still tends Eta Longreach -- and fears her choir stands alone.";
	static char qCult[] = "How is your silent bell any different from the Static Cult's white-noise jammer?";
	static char qHush[] = "What did your cloaked patrols witness along the Western Echo Frontier?";
	static char qBack[] = "Return to our parley.";

	if (R == VEX_R_Q_BACK)
	{
		VexMainMenu (R);
		return;
	}

	if (R == VEX_R_Q_WHO)
	{
		s_q_who = TRUE;
		PD15_GrantKnowledge (PD15_KNOW_EXILES | PD15_KNOW_UTWIG);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/vex_q_who.ogg",
				"Before the elders banished my order to Epsilon Silverwing, I stood as First Bellwright of Eta Longreach. Studying the First Hush records, I proved that unshielded high-bronze peals leak downward through QuasiSpace like hammer blows on a sleeper's ceiling. So I cast this split black Dampening Clapper to drink the downward echo -- and the High Choir cast us out as heretics.");
	}
	else if (R == VEX_R_Q_SOLA)
	{
		s_q_sola = TRUE;
		s_sola_bridged = TRUE;
		PD15_GrantKnowledge (PD15_KNOW_UTWIG | PD15_KNOW_EXILES);
		PD15_AddStarLead (6208, 4229, "ETA LONGREACH BELL-SPIRE", "MASTER VEX");
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/vex_q_sola.ogg",
				"Little Sola... she was my finest apprentice, even when she practiced past midnight trying to hide a quarter-tone tremor in her fork. Listen closely, Captain: neither her loud carrier chime nor my silent damper can hold the frost alone. Wedded together, high bronze and dark counter-phase lock into a standing wave that shields living stars without leaking a whisper Below! Carry my Dampening Clapper back to Sola.");
	}
	else if (R == VEX_R_Q_CULT)
	{
		s_q_cult = TRUE;
		PD15_GrantKnowledge (PD15_KNOW_UMGAH | PD15_KNOW_EXILES);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/vex_q_cult.ogg",
				"Do not mistake us for Null-Nine's gravel-throats at Beta Shoalstar! The Static Cult pours ugly white hiss over every poem and prayer until nobody can think straight. Our split bell cancels only the downward sub-harmonic while leaving every living melody crystal clear in TrueSpace.");
	}
	else if (R == VEX_R_Q_HUSH)
	{
		s_q_hush = TRUE;
		PD15_GrantKnowledge (PD15_KNOW_SYREEN | PD15_KNOW_MIRROR | PD15_KNOW_EXILES);
		PD15_AddStarLead (742, 2268, "THRESHOLD KEY VAULT", "MASTER VEX");
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/vex_q_hush.ogg",
				"From under our phase-cloaks we watched two ghosts cross the Western Rim: Chief Vance's researchers hauling First-Hush black boxes into Threshold Key, and a silver twin of your own flagship running dark toward Alpha Plumbline without making a ripple on our dampers.");
	}
	else
	{
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/vex_q_open.ogg",
				"Within our bell-shroud even Precursor engines fall still. Ask what you seek, traveler.");
	}

	if (!s_q_who)
		DoResponsePhrase (VEX_R_Q_WHO, VexQuestionMenu, qWho);
	if (!s_q_sola && PD15_HasKnowledge (PD15_KNOW_UTWIG))
		DoResponsePhrase (VEX_R_Q_SOLA, VexQuestionMenu, qSola);
	if (!s_q_cult && PD15_HasKnowledge (PD15_KNOW_UMGAH))
		DoResponsePhrase (VEX_R_Q_CULT, VexQuestionMenu, qCult);
	if (!s_q_hush)
		DoResponsePhrase (VEX_R_Q_HUSH, VexQuestionMenu, qHush);
	DoResponsePhrase (VEX_R_Q_BACK, VexQuestionMenu, qBack);
}

static void
VexMainMenu (RESPONSE_REF R)
{
	static char optClapper[] = "Entrust me with the Dampening Clapper -- I will unite your counter-bell with Cantor Sola's choir.";
	static char optEscort[]  = "Request cloaked Null-Chime Skiff outriders for the push ahead.";
	static char optAsk[]     = "Question Exile Master Vex about the silent-bell schism...";
	static char optPeace[]   = "We will bank our wake through your sector, Master Vex. Farewell.";
	static char optFight[]   = "Uncloak your skiffs and clear our bow, heretic -- we bow to no blockade!";

	int eState = PD16_GET_FIELD (PD20_EXILE_SHIFT, PD20_EXILE_MASK);
	int echo = PD5_GetEchoLevel ();
	BOOLEAN allied = (CheckAlliance (ILWRATH_SHIP) == GOOD_GUY)
			|| (eState >= PD20_EXILE_CLAPPER);

	if (R == VEX_R_ASK_MENU)
	{
		VexQuestionMenu ((RESPONSE_REF)0);
		return;
	}
	else if (R == VEX_R_CLAPPER)
	{
		PD16_SET_FIELD (PD20_EXILE_SHIFT, PD20_EXILE_MASK, PD20_EXILE_CLAPPER);
		SetRaceAllied (ILWRATH_SHIP, TRUE);
		StartSphereTracking (ILWRATH_SHIP);
		if (EscortFeasibilityStudy (ILWRATH_SHIP) > 0)
			AddEscortShips (ILWRATH_SHIP, 1);
		PD15_AddStarLead (6208, 4229, "ETA LONGREACH BELL-SPIRE", "MASTER VEX");
		setSegue (Segue_peace);
		allied = TRUE;
		eState = PD20_EXILE_CLAPPER;
		DrawSISMessage ("DAMPENING CLAPPER ACQUIRED! -> CANTOR SOLA");
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/vex_give_clapper.ogg",
				"Take the split bronze Dampening Clapper into your hold, Captain, and let one of our cloaked Null-Chime Skiffs shadow your wake. Place it beside Cantor Sola's restored Tuning Matrix at Eta Longreach -- tell her old teacher still remembers the duet we left unfinished.");
	}
	else if (R == VEX_R_ESCORT)
	{
		if (EscortFeasibilityStudy (ILWRATH_SHIP) == 0)
		{
			DrawSISMessage ("ESCORT FLEET FULL");
			PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/vex_fleet_full.ogg",
					"Your escort formation has no quiet berth to spare, Captain. Return whenever a wing-slot opens.");
		}
		else
		{
			AddEscortShips (ILWRATH_SHIP, 1);
			DrawSISMessage ("+1 CLOAKED NULL-CHIME SKIFF");
			PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/vex_escort.ogg",
					"A Null-Chime Skiff is already phasing invisible off your port wing. Strike swiftly from under cloak whenever Void-Shards block the dark.");
		}
	}

	if (eState < PD20_EXILE_CLAPPER && (s_sola_bridged || echo <= 3 || PD14_HAS (PD14_MYCELID_FREED)))
		DoResponsePhrase (VEX_R_CLAPPER, VexMainMenu, optClapper);
	if (PD14_HAS (PD20_TWO_BELLS_CHORD) && EscortFeasibilityStudy (ILWRATH_SHIP) > 0)
		DoResponsePhrase (VEX_R_ESCORT, VexMainMenu, optEscort);
	PD21_OfferBarterMenu (PD21_HUB_VEX, VexMainMenu);
	DoResponsePhrase (VEX_R_ASK_MENU, VexMainMenu, optAsk);
	if (allied || echo <= 3 || s_q_who)
		DoResponsePhrase (VEX_R_PEACE, VexExit, optPeace);
	if (!allied)
		DoResponsePhrase (VEX_R_FIGHT, VexExit, optFight);
}

static void
Intro (void)
{
	int eState = PD16_GET_FIELD (PD20_EXILE_SHIFT, PD20_EXILE_MASK);
	int echo = PD5_GetEchoLevel ();
	BYTE visits = GET_GAME_STATE (ILWRATH_VISITS);

	s_q_who = FALSE;
	s_q_sola = FALSE;
	s_q_cult = FALSE;
	s_q_hush = FALSE;
	s_sola_bridged = FALSE;

	if (visits < 250)
		SET_GAME_STATE (ILWRATH_VISITS, visits + 1);
	StartSphereTracking (ILWRATH_SHIP);
	PD15_GrantKnowledge (PD15_KNOW_EXILES);
	PD15_AddStarLead (250, 4583, "EPSILON SILVERWING CHAPEL", "MASTER VEX");

	if (PD14_HAS (PD20_TWO_BELLS_CHORD))
	{
		setSegue (Segue_peace);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/vex_intro_reconciled.ogg",
				"Hear how the Western Rim hums in balance, Captain! Since you wedded our Dampening Clapper to Cantor Sola's High Choir, the Two-Bells standing wave holds firm across every dark lane. Our cloaked skiffs answer your hail!");
	}
	else if (eState == PD20_EXILE_CLAPPER || CheckAlliance (ILWRATH_SHIP) == GOOD_GUY)
	{
		setSegue (Segue_peace);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/vex_intro_allied.ogg",
				"Peace within the shroud, bearer of the Dampening Clapper. Carry our counter-bell to Cantor Sola at Eta Longreach whenever her spire is ready to sing in harmony.");
	}
	else if (echo <= 3)
	{
		setSegue (Segue_peace);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/vex_intro_quiet.ogg",
				"A Precursor-ribbed hull gliding gentler than falling ash... Our Null-Chime Skiffs drop their phase-cloaks in salute. I am Exile Master Vex of the Bellwrights' Exiles -- few captains cross Epsilon Silverwing without hammering on the roof of Below.");
	}
	else
	{
		setSegue (Segue_hostile);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/vex_intro_loud.ogg",
				"Halt your roaring wake, bright vessel! Cloaked Null-Chime Skiffs surround your bow! I am Exile Master Vex -- your unmuffled Precursor harmonics ring downward like an iron gong over a waking abyss. Speak quickly and still your coils, or we will dampen them by force!");
	}

	VexMainMenu ((RESPONSE_REF)0);
}

static COUNT
uninit_ilwrath (void)
{
	luaUqm_comm_uninit ();
	return (0);
}

static void
post_ilwrath_enc (void)
{
}

LOCDATA*
init_ilwrath_comm (void)
{
	ilwrath_desc.init_encounter_func = Intro;
	ilwrath_desc.post_encounter_func = post_ilwrath_enc;
	ilwrath_desc.uninit_encounter_func = uninit_ilwrath;

	luaUqm_comm_init (NULL, NULL_RESOURCE);

	ilwrath_desc.AlienTextBaseline.x = TEXT_X_OFFS + (SIS_TEXT_WIDTH >> 1);
	ilwrath_desc.AlienTextBaseline.y = 0;
	ilwrath_desc.AlienTextWidth = SIS_TEXT_WIDTH - RES_SCALE (16);

	if (CheckAlliance (ILWRATH_SHIP) == GOOD_GUY || PD5_GetEchoLevel () <= 3)
		setSegue (Segue_peace);
	else
		setSegue (Segue_hostile);

	return (&ilwrath_desc);
}
