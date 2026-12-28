//Copyright Paul Reiche, Fred Ford. 1992-2002
/*
 * Beyond the Pale Door v0.32 — HEARTH-ELDER MARA & THE HOLLOWED
 * Full animated & voiced communications screen (ZOQFOTPIK_CONVERSATION)
 * encountered inside dimmed [STATIC] frontier stars and at the hidden
 * Fifth-Lamp Sanctuary at Theta Lanthorn I (201.1 : 304.3).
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

#define MARA_R_HIDE        ((RESPONSE_REF)0x7501)
#define MARA_R_SUPPLY      ((RESPONSE_REF)0x7502)
#define MARA_R_EVACUATE    ((RESPONSE_REF)0x7503)
#define MARA_R_FIFTH_GIFT  ((RESPONSE_REF)0x7504)
#define MARA_R_ASK_MENU    ((RESPONSE_REF)0x7505)
#define MARA_R_BYE         ((RESPONSE_REF)0x7506)

#define MARA_R_Q_SURVIVE   ((RESPONSE_REF)0x7510)
#define MARA_R_Q_WATCH     ((RESPONSE_REF)0x7511)
#define MARA_R_Q_FIFTH     ((RESPONSE_REF)0x7512)
#define MARA_R_Q_KESH      ((RESPONSE_REF)0x7513)
#define MARA_R_Q_BACK      ((RESPONSE_REF)0x751F)

static LOCDATA zoqfot_desc =
{
	ZOQFOTPIK_CONVERSATION, /* AlienConv */
	NULL, /* init_encounter_func */
	NULL, /* post_encounter_func */
	NULL, /* uninit_encounter_func */
	ZOQFOTPIK_PMAP_ANIM, /* AlienFrame */
	ZOQFOTPIK_FONT, /* AlienFont */
	WHITE_COLOR_INIT, /* AlienTextFColor */
	BLACK_COLOR_INIT, /* AlienTextBColor */
	{0, 0}, /* AlienTextBaseline */
	0, /* AlienTextWidth */
	ALIGN_CENTER, /* AlienTextAlign */
	VALIGN_TOP, /* AlienTextValign */
	NULL_RESOURCE, /* AlienColorMap */
	ZOQFOTPIK_MUSIC, /* AlienSong */
	{
		NULL_RESOURCE, /* AlienAltFrame */
		NULL_RESOURCE, /* AlienAltColorMap */
		NULL_RESOURCE, /* AlienAltSong */
	},
	ZOQFOTPIK_CONVERSATION_PHRASES, /* PlayerPhrases */
	0, /* NumAnimations (custom 4-frame 243x107 Hearth-Elder Mara portrait) */
	{
		{ 0, 0, 0, 0, 0, 0, 0, 0 },
	},
	{ 0, 0, 0, 0, 0, 0, 0, 0 },
	{ /* AlienTalkDesc - 4-frame lamp flicker */
		1, /* StartIndex */
		3, /* NumFrames */
		0, /* AnimFlags */
		ONE_SECOND / 14, 0, /* FrameRate */
		ONE_SECOND / 10, 0, /* RestartRate */
		0, /* BlockMask */
	},
	NULL, /* AlienNumberSpeech */
	NULL, NULL, NULL,
	NULL,
	NULL,
};

static BOOLEAN s_q_survive = FALSE;
static BOOLEAN s_q_watch = FALSE;
static BOOLEAN s_q_fifth = FALSE;
static BOOLEAN s_q_kesh = FALSE;

static void MaraMainMenu (RESPONSE_REF R);

static void
mara_record_bonus_requiem (void)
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
MaraBye (RESPONSE_REF R)
{
	(void)R;
	setSegue (Segue_peace);
	PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/mara_bye.ogg",
			"Dim your running lamps as you clear our ice-shelf, Captain. May your keel pass gently over every sleeping roof between here and home.");
}

static void
MaraQuestionMenu (RESPONSE_REF R)
{
	static char qSurvive[] = "How do families survive beneath a blackened sun without being erased?";
	static char qWatch[]   = "What happened on the night of the First Hush three centuries ago?";
	static char qFifth[]   = "The Lamp One charter has a fifth seal chiselled off. Was that your people?";
	static char qKesh[]    = "Have the Kesh Salvage Clans been stripping your darkened shelters?";
	static char qBack[]    = "Let us discuss how our ships can help each other.";

	if (R == MARA_R_Q_BACK)
	{
		MaraMainMenu (R);
		return;
	}

	if (R == MARA_R_Q_SURVIVE)
	{
		s_q_survive = TRUE;
		PD15_GrantKnowledge (PD15_KNOW_HOLLOWED | PD15_KNOW_FIRST_HUSH);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/mara_q_survive.ogg",
				"We bank our reactors down to candle-heat, grow pale moss-grain along geothermal vents, and teach our children to sing below breath. Everyone in bright space calls the Stillness a monster, Captain, yet up close it is more like winter over an exhausted sea -- keep your mind calm and quiet, and the frost drifts past your window without breaking the glass.");
	}
	else if (R == MARA_R_Q_WATCH)
	{
		s_q_watch = TRUE;
		PD15_GrantKnowledge (PD15_KNOW_FIRST_HUSH | PD15_KNOW_ARILOU | PD15_KNOW_HOLLOWED);
		PD15_AddStarLead (4588, 308, "BRIGHTDOOR CRASHED SKIFF", "ELDER MARA");
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/mara_q_watch.ogg",
				"My grandmother kept the roof-watch that night. Six hours before fourteen outer suns froze black, a pale blue Lantern skiff hovered above our sky, measured the frost surging up from Below, and slipped back into QuasiSpace without firing a single warning flare. One young Arilou scout crashed later near Brightdoor trying to carry the truth -- ask Caretaker Laleel why the Watch left fourteen worlds in the dark.");
	}
	else if (R == MARA_R_Q_FIFTH)
	{
		s_q_fifth = TRUE;
		PD14_SET (PD20_HOLLOWED_FIFTH_LAMP);
		PD15_GrantKnowledge (PD15_KNOW_CONCORD | PD15_KNOW_HOLLOWED);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/mara_q_fifth.ogg",
				"You read the bronze ring at Gamma Braidstar... Look at the five-sided lantern in my hands, Captain. Five thousand years ago our ancestors were the Fifth Signatory of the Concord. Our deep-listening towers heard something stirring Below whenever all five great lamps blazed at full power. When the inner guilds refused to dim their trade beacons, our elders chiselled our own seal off the charter in protest and retreated to the quiet rim -- and during the First Hush, our great Fifth Lighthouse sank straight into the abyss Below.");
	}
	else if (R == MARA_R_Q_KESH)
	{
		s_q_kesh = TRUE;
		PD15_GrantKnowledge (PD15_KNOW_KESH | PD15_KNOW_HOLLOWED);
		PD15_AddStarLead (4879, 7201, "KESH CLAN ANCHORAGE", "ELDER MARA");
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/mara_q_kesh.ogg",
				"Salvage Captain Rask and his four-armed Kesh cutters prowl out of Epsilon Shifting whenever a sun goes cold. Rask himself avoids occupied domes when he hears children breathing inside, yet his hungrier cousin-crews pry Requiem black boxes off frozen relays before the ice even settles. If you ever strike a pact with Rask, make him swear to leave our roofs intact.");
	}
	else
	{
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/mara_q_open.ogg",
				"Speak softly around the lamp, Captain. Three centuries under dark skies leave plenty of time to remember what bright space forgot.");
	}

	if (!s_q_survive)
		DoResponsePhrase (MARA_R_Q_SURVIVE, MaraQuestionMenu, qSurvive);
	if (!s_q_watch)
		DoResponsePhrase (MARA_R_Q_WATCH, MaraQuestionMenu, qWatch);
	if (!s_q_fifth && PD15_HasKnowledge (PD15_KNOW_CONCORD))
		DoResponsePhrase (MARA_R_Q_FIFTH, MaraQuestionMenu, qFifth);
	if (!s_q_kesh && PD15_HasKnowledge (PD15_KNOW_KESH))
		DoResponsePhrase (MARA_R_Q_KESH, MaraQuestionMenu, qKesh);
	DoResponsePhrase (MARA_R_Q_BACK, MaraQuestionMenu, qBack);
}

static void
MaraMainMenu (RESPONSE_REF R)
{
	static char optHide[]   = "Scrub your coordinates from our log and keep your refuge hidden (-1 Echo, +500 RU).";
	static char optSupply[] = "Transfer 15 Fuel to warm your domes in trade for your First-Hush Requiem (+Requiem, +900 RU).";
	static char optEvac[]   = "Board our shuttle bays -- we will carry all forty-two families to The Lantern.";
	static char optFifth[]  = "Present the Drowned Fifth Lamp core recovered from Under-Space.";
	static char optAsk[]    = "Ask Hearth-Elder Mara about the First Hush and the dark rim...";
	static char optBye[]    = "May your lamp burn steady, Elder Mara. Clearing orbit quietly.";

	int hState = PD16_GET_FIELD (PD16_HOLLOWED_SHIFT, PD16_HOLLOWED_MASK);

	if (R == MARA_R_ASK_MENU)
	{
		MaraQuestionMenu ((RESPONSE_REF)0);
		return;
	}
	else if (R == MARA_R_HIDE)
	{
		PD16_SET_FIELD (PD16_HOLLOWED_SHIFT, PD16_HOLLOWED_MASK, PD16_HOLLOWED_HIDDEN);
		SetRaceAllied (ZOQFOTPIK_SHIP, TRUE);
		StartSphereTracking (ZOQFOTPIK_SHIP);
		if (EscortFeasibilityStudy (ZOQFOTPIK_SHIP) > 0)
			AddEscortShips (ZOQFOTPIK_SHIP, 1);
		DeltaSISGauges (0, 0, 500);
		DrawSISMessage ("HOLLOWED HIDDEN (-1 ECHO, +WHISPER-SKIFF)");
		hState = PD16_HOLLOWED_HIDDEN;
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/mara_choose_hide.ogg",
				"Bless your gentle helm. Take our quiet-lane charts so your hull slips softer through the dark, and let one of our Whisper-Skiffs run silent picket off your wing. Our children will sleep undisturbed beneath the frost tonight.");
	}
	else if (R == MARA_R_SUPPLY)
	{
		if (GLOBAL_SIS (FuelOnBoard) <= 15 * FUEL_TANK_SCALE)
		{
			DrawSISMessage ("NEED MORE THAN 15 FUEL TO SHARE");
			PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/mara_low_fuel.ogg",
					"Your own fuel gauges are running dangerously thin, Captain -- do not strand your crew in the cold on our account. Come back when your tanks are full, or choose another way.");
		}
		else
		{
			DeltaSISGauges (0, -(SIZE)(15 * FUEL_TANK_SCALE), 900);
			mara_record_bonus_requiem ();
			PD16_SET_FIELD (PD16_HOLLOWED_SHIFT, PD16_HOLLOWED_MASK, PD16_HOLLOWED_SUPPLIED);
			SetRaceAllied (ZOQFOTPIK_SHIP, TRUE);
			StartSphereTracking (ZOQFOTPIK_SHIP);
			if (EscortFeasibilityStudy (ZOQFOTPIK_SHIP) > 0)
				AddEscortShips (ZOQFOTPIK_SHIP, (EscortFeasibilityStudy (ZOQFOTPIK_SHIP) >= 2) ? 2 : 1);
			DrawSISMessage ("HOLLOWED SUPPLIED! +REQUIEM +2 SKIFFS");
			hState = PD16_HOLLOWED_SUPPLIED;
			PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/mara_choose_supply.ogg",
					"Warm reactor fuel enough to heat our moss-terraces for three whole winters! Take the uncorrupted Black-Box Requiem our elders recorded the night this sun dimmed, along with our hand-cut drift crystals and two Whisper-Skiff outriders.");
		}
	}
	else if (R == MARA_R_EVACUATE)
	{
		PD16_SET_FIELD (PD16_HOLLOWED_SHIFT, PD16_HOLLOWED_MASK, PD16_HOLLOWED_EVACUATED);
		SetRaceAllied (ZOQFOTPIK_SHIP, TRUE);
		StartSphereTracking (ZOQFOTPIK_SHIP);
		DeltaSISGauges (0, 0, 400);
		DrawSISMessage ("42 HOLLOWED FAMILIES ABOARD -> LANTERN!");
		hState = PD16_HOLLOWED_EVACUATED;
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/mara_choose_evac.ogg",
				"Three hundred years beneath an eclipsed sky... and my grandchildren will finally see a warm harbour lamp. All forty-two families are aboard your shuttle bays, Captain -- carry us home to Caretaker Laleel at The Lantern whenever safe space opens.");
	}
	else if (R == MARA_R_FIFTH_GIFT)
	{
		DWORD f13 = GET_GAME_STATE (PD13_FLAGS);
		int strain = (int)((f13 & PD13_RIFT_STRAIN_MASK) >> PD13_RIFT_STRAIN_SHIFT);
		if (strain >= 2)
			strain -= 2;
		else
			strain = 0;
		f13 = (f13 & ~PD13_RIFT_STRAIN_MASK) | (((DWORD)strain << PD13_RIFT_STRAIN_SHIFT) & PD13_RIFT_STRAIN_MASK);
		SET_GAME_STATE (PD13_FLAGS, f13);
		PD14_SET (PD20_FIFTH_LAMP_RETURNED | PD20_HOLLOWED_FIFTH_LAMP);
		SetRaceAllied (ZOQFOTPIK_SHIP, TRUE);
		if (EscortFeasibilityStudy (ZOQFOTPIK_SHIP) > 0)
			AddEscortShips (ZOQFOTPIK_SHIP, (EscortFeasibilityStudy (ZOQFOTPIK_SHIP) >= 2) ? 2 : 1);
		DeltaSISGauges (0, 0, 1400);
		DrawSISMessage ("FIFTH LAMP RESTORED! -2 STRAIN +1400 RU");
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/mara_fifth_restored.ogg",
				"By the five quiet stars... you pulled our ancestors' Drowned Fifth Lamp out of the abyss Below! Feel how softly its amber filament hums -- bright enough to warm a room, gentle enough never to scald the sleeper underneath. Our long penance is over, Captain. The Fifth Signatory stands beside your flagship!");
	}

	if (hState == PD16_HOLLOWED_UNMET)
	{
		DoResponsePhrase (MARA_R_HIDE, MaraMainMenu, optHide);
		DoResponsePhrase (MARA_R_SUPPLY, MaraMainMenu, optSupply);
		DoResponsePhrase (MARA_R_EVACUATE, MaraMainMenu, optEvac);
	}
	if (PD16_HAS (PD20_FIFTH_LAMP_CLAIM) && !PD14_HAS (PD20_FIFTH_LAMP_RETURNED))
		DoResponsePhrase (MARA_R_FIFTH_GIFT, MaraMainMenu, optFifth);
	PD21_OfferBarterMenu (PD21_HUB_MARA, MaraMainMenu);
	DoResponsePhrase (MARA_R_ASK_MENU, MaraMainMenu, optAsk);
	DoResponsePhrase (MARA_R_BYE, MaraBye, optBye);
}

static void
Intro (void)
{
	int hState = PD16_GET_FIELD (PD16_HOLLOWED_SHIFT, PD16_HOLLOWED_MASK);
	BYTE visits = GET_GAME_STATE (ZOQFOT_VISITS);

	s_q_survive = FALSE;
	s_q_watch = FALSE;
	s_q_fifth = FALSE;
	s_q_kesh = FALSE;

	if (visits < 250)
		SET_GAME_STATE (ZOQFOT_VISITS, visits + 1);
	PD15_GrantKnowledge (PD15_KNOW_HOLLOWED | PD15_KNOW_FIRST_HUSH);
	PD15_AddStarLead (2011, 3043, "THETA LANTHORN REFUGE", "THE HOLLOWED");
	setSegue (Segue_peace);

	if (hState == PD16_HOLLOWED_UNMET)
	{
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/mara_intro.ogg",
				"Whisper-band hail, bright keel... please, lower your floodlights before the ice reflects them! I am Hearth-Elder Mara of the Hollowed -- forty-two border families living dark beneath frosted suns since the First Hush. What brings a Precursor-ribbed starship into a dead sky?");
	}
	else if (hState == PD16_HOLLOWED_EVACUATED)
	{
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/mara_ret_evac.ogg",
				"Warm greetings from our caretaker watch at Theta Lanthorn, Captain! Word reached our whisper-relays that our forty-two families have clean air and warm lamps waiting at The Lantern. Our remaining outriders keep every dark-lane chart open for your helm.");
	}
	else if (hState == PD16_HOLLOWED_SUPPLIED)
	{
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/mara_ret_supplied.ogg",
				"Welcome back to the warm side of the frost, Captain. Your reactor fuel still has green moss sprouting across every lower dome, and our Whisper-Skiffs keep quiet watch along your flank.");
	}
	else
	{
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/mara_ret_hidden.ogg",
				"Softly met again, quiet friend. Because you scrubbed our bearings from the open lanes, not a single Void-Shard or salvage raider has disturbed our children's sleep.");
	}

	MaraMainMenu ((RESPONSE_REF)0);
}

static COUNT
uninit_zoqfot (void)
{
	luaUqm_comm_uninit ();
	return (0);
}

static void
post_zoqfot_enc (void)
{
}

LOCDATA*
init_zoqfot_comm (void)
{
	zoqfot_desc.init_encounter_func = Intro;
	zoqfot_desc.post_encounter_func = post_zoqfot_enc;
	zoqfot_desc.uninit_encounter_func = uninit_zoqfot;

	luaUqm_comm_init (NULL, NULL_RESOURCE);

	zoqfot_desc.AlienTextBaseline.x = TEXT_X_OFFS + (SIS_TEXT_WIDTH >> 1);
	zoqfot_desc.AlienTextBaseline.y = 0;
	zoqfot_desc.AlienTextWidth = SIS_TEXT_WIDTH - RES_SCALE (16);

	setSegue (Segue_peace);
	return (&zoqfot_desc);
}
