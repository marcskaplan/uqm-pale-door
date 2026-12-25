//Copyright Paul Reiche, Fred Ford. 1992-2002
/*
 * Beyond the Pale Door — THE TALLY: Autonomous Concord Acoustic Auditors
 * Replaces the classic SC2 malfunctioning Slylandro Probe gag with an original
 * Pale Drift frontier faction built 5,000 years ago by the Concord of Five Lamps.
 *
 * Gameplay mechanics:
 *  - Evaluates the flagship's live Echo Level (PD5_GetEchoLevel), Dimmed Star
 *    census (PD5_GetSilenceCount), and Concord Lore Trail progress.
 *  - Peaceful clearance via Low-Echo Stealth (Echo <= 3) -> +250 RU Quiet-Hull Stipend.
 *  - Permanent Five-Lamp Vessel clearance via Concord Charter (Gamma Braidstar I
 *    or any Lore Trail) -> +300 RU Archive Bounty + automatic future safe passage.
 *  - Optional 400 RU Acoustic Decibel Tariff for loud hulls without a charter.
 *  - 4-topic Tally Lore & Rivalry Q&A (Concord history, Lattice Architects prism
 *    rivalry, Factor Krag's 5,000-year harbor debt, and First Hush census beads).
 *  - Combat only if flying a loud hull (Echo >= 4) and actively defying the audit.
 */

#include "../commall.h"
#include <stdio.h>
#include <stdlib.h>
#include "resinst.h"
#include "strings.h"

#include "options.h"
#include "uqm/battle.h"
#include "uqm/setup.h"
#include "uqm/sis.h"
#include "uqm/starmap.h"
#include "uqm/lua/luacomm.h"
#include "uqm/pd5_testbridge.h"
#include "uqm/pd15_world_depth.h"

#define TALLY_R_PASS_STEALTH  ((RESPONSE_REF)0x7401)
#define TALLY_R_PASS_CHARTER  ((RESPONSE_REF)0x7402)
#define TALLY_R_PAY_TARIFF    ((RESPONSE_REF)0x7403)
#define TALLY_R_ASK_MENU      ((RESPONSE_REF)0x7404)
#define TALLY_R_LEAVE_PEACE   ((RESPONSE_REF)0x7405)
#define TALLY_R_DEFY_FIGHT    ((RESPONSE_REF)0x7406)

#define TALLY_R_Q_WHO         ((RESPONSE_REF)0x7410)
#define TALLY_R_Q_LATTICE     ((RESPONSE_REF)0x7411)
#define TALLY_R_Q_KRAG        ((RESPONSE_REF)0x7412)
#define TALLY_R_Q_HUSH        ((RESPONSE_REF)0x7413)
#define TALLY_R_Q_BACK        ((RESPONSE_REF)0x741F)

static BOOLEAN g_tally_cleared_this_visit = FALSE;
static BOOLEAN g_tally_stealth_stipend_paid = FALSE;
static BOOLEAN g_tally_charter_bounty_paid = FALSE;

static LOCDATA slylandro_desc =
{
	SLYLANDRO_CONVERSATION, /* AlienConv */
	NULL, /* init_encounter_func */
	NULL, /* post_encounter_func */
	NULL, /* uninit_encounter_func */
	SLYLAND_PMAP_ANIM, /* AlienFrame */
	SLYLAND_FONT, /* AlienFont */
	WHITE_COLOR_INIT, /* AlienTextFColor */
	BLACK_COLOR_INIT, /* AlienTextBColor */
	{0, 0}, /* AlienTextBaseline */
	0, /* AlienTextWidth */
	ALIGN_CENTER, /* AlienTextAlign */
	VALIGN_TOP, /* AlienTextValign */
	SLYLAND_COLOR_MAP, /* AlienColorMap */
	SLYLAND_MUSIC, /* AlienSong */
	{
		NULL_RESOURCE, /* AlienAltFrame */
		NULL_RESOURCE, /* AlienAltColorMap */
		NULL_RESOURCE, /* AlienAltSong */
	},
	SLYLAND_CONVERSATION_PHRASES, /* PlayerPhrases */
	0, /* NumAnimations (custom 4-frame 243x107 probe.ani) */
	{
		{
			0, 0, 0, 0, 0, 0, 0, 0
		},
	},
	{
		0, 0, 0, 0, 0, 0, 0, 0
	},
	{ /* AlienTalkDesc - 4-frame 243x107 Tally Auditor pulse */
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

static const char *
tally_ship_name (void)
{
	const char *s = GLOBAL_SIS (ShipName);
	return (s && s[0]) ? s : "Vindicator";
}

static void TallyAuditMenu (RESPONSE_REF R);

static void
TallyExit (RESPONSE_REF R)
{
	static char buf[320];

	if (R == TALLY_R_DEFY_FIGHT)
	{
		setSegue (Segue_hostile);
		snprintf (buf, sizeof buf,
				"Audit violation logged against %s! Unlicensed high-decibel Precursor emissions attract the Stillness from Below. Compulsory acoustic muffling initiated -- hold still while we trim your weapon harmonics!",
				tally_ship_name ());
		PD15_Speak (buf);
		return;
	}

	setSegue (Segue_peace);
	snprintf (buf, sizeof buf,
			"Audit docket closed for %s. Keep your reactor harmonics gentle and remember: the Tally counts every bright sun and every quiet grave. Fair transit across the Five-Lamp lanes, Captain.",
			tally_ship_name ());
	PD15_Speak (buf);
}

static void
TallyQuestionMenu (RESPONSE_REF R)
{
	static char q0[] = "Who built The Tally, and how do I earn permanent Concord clearance?";
	static char q1[] = "Why do the Lattice Architects seem so annoyed by your census?";
	static char q2[] = "Do you really still audit Factor Krag's Korrak Syndicate?";
	static char q3[] = "What did your census beads record during the First Hush?";
	static char qBack[] = "Return to the acoustic audit.";

	if (R == TALLY_R_Q_BACK)
	{
		TallyAuditMenu (R);
		return;
	}

	if (R == TALLY_R_Q_WHO)
	{
		PD15_Speak ("Five thousand years ago the Concord of Five Lamps forged our brass-and-slate chassis to keep harbor tolls honest and stop loud cruisers from waking whatever sleeps Below. Even after the Tariff Schism broke the Concord, our charter never expired! Land at Lamp One on Gamma Braidstar I (492.3, 29.4) to recover the original Bronze Charter -- show us any Lore Trail record and we grant permanent Five-Lamp clearance!");
	}
	else if (R == TALLY_R_Q_LATTICE)
	{
		PD15_Speak ("Haha! Those pompous crystal-prisms at the Lattice spire run twenty-million-facet geodesic arrays to forecast star-dimming -- and our clicking mechanical abacus beads STILL beat their error margin by zero-point-zero-four percent! You can inspect our cousin obelisk at Epsilon Motesong I (26.5, 15.6) if you enjoy watching geometers weep.");
	}
	else if (R == TALLY_R_Q_KRAG)
	{
		PD15_Speak ("Audit Case 44-B: Factor Krag's Syndicate still owes five thousand years of compound late fees on three Lamp-Two fuel charters! Whenever we hail Beta Smiling Reef, he forwards our invoice straight to the Static Cult's white-noise shredder. Yet our unredacted beads remember two Korrak fuel barges quietly rescuing Mycelid seed-ships during the Schism -- so we only charge him half interest.");
	}
	else if (R == TALLY_R_Q_HUSH)
	{
		PD15_Speak ("Three centuries ago fourteen outer suns dimmed in a single season. Our beads ticked down fourteen bright lamps and clicked up fourteen cold ones -- plus one stubborn new category we label 'The Hollowed': border families who dimmed their own engines and whispered until the frost sailed past. We keep counting so nobody forgets who stayed behind.");
	}
	else
	{
		PD15_Speak ("Concord Archive Query open. Our mechanical abacus rods are clicking at maximum accuracy -- state your inquiry, Captain.");
	}

	DoResponsePhrase (TALLY_R_Q_WHO, TallyQuestionMenu, q0);
	DoResponsePhrase (TALLY_R_Q_LATTICE, TallyQuestionMenu, q1);
	DoResponsePhrase (TALLY_R_Q_KRAG, TallyQuestionMenu, q2);
	DoResponsePhrase (TALLY_R_Q_HUSH, TallyQuestionMenu, q3);
	DoResponsePhrase (TALLY_R_Q_BACK, TallyQuestionMenu, qBack);
}

static void
TallyAuditMenu (RESPONSE_REF R)
{
	static char lblStealth[96];
	static char lblCharter[96];
	static char lblTariff[96];
	static char lblAsk[] = "Question The Tally about the Concord, Lattice, Krag, and First Hush...";
	static char lblLeave[] = "Thank you, Auditor -- resuming course across the Drift.";
	static char lblDefy[] = "Refuse the acoustic audit -- keep weapons hot and fight!";
	static char speech[420];

	int echo = PD5_GetEchoLevel ();
	BOOLEAN permCleared = (GET_GAME_STATE (DESTRUCT_CODE_ON_SHIP) != 0);
	BOOLEAN hasTrailProof = (PD15_IsSiteDiscovered (0) || PD15_GetLoreTrailsFound () > 0);
	BOOLEAN isQuiet = (echo <= 3);

	if (R == TALLY_R_PASS_STEALTH)
	{
		g_tally_cleared_this_visit = TRUE;
		setSegue (Segue_peace);
		if (!g_tally_stealth_stipend_paid)
		{
			g_tally_stealth_stipend_paid = TRUE;
			DeltaSISGauges (0, 0, 250);
			DrawSISMessage ("TALLY STIPEND: +250 RU!");
			snprintf (speech, sizeof speech,
					"Telemetry verified! %s registers Echo %d of 10 -- exemplary whisper-hull discipline beneath Concord Decibel Ceiling 3! Transferring a 250 RU Quiet-Hull Conservation Stipend. Tip from our census beads: check Alpha Aegis I (501.4, 58.4) for an automated Five-Lamp pavilion that still thinks the harvest festival is underway!",
					tally_ship_name (), echo);
		}
		else
		{
			snprintf (speech, sizeof speech,
					"Whisper-hull compliance re-verified at Echo %d of 10. All Five-Lamp corridors remain open to %s, Captain!",
					echo, tally_ship_name ());
		}
		PD15_Speak (speech);
	}
	else if (R == TALLY_R_PASS_CHARTER)
	{
		g_tally_cleared_this_visit = TRUE;
		SET_GAME_STATE (DESTRUCT_CODE_ON_SHIP, 1);
		permCleared = TRUE;
		setSegue (Segue_peace);
		if (!g_tally_charter_bounty_paid)
		{
			g_tally_charter_bounty_paid = TRUE;
			DeltaSISGauges (0, 0, 300);
			DrawSISMessage ("CONCORD CLEARANCE (+300 RU)!");
			snprintf (speech, sizeof speech,
					"Clicking brass confirmation! Your recovered Concord archive logs match our 5,000-year-old master ledger! Stamping %s with PERMANENT Authorized Five-Lamp Vessel clearance across all Tally patrol sectors, plus a 300 RU Historical Archivist Bounty!",
					tally_ship_name ());
		}
		else
		{
			snprintf (speech, sizeof speech,
					"Permanent Five-Lamp Vessel seal recognized for %s. No acoustic tariff applies to an authorized Concord custodian!",
					tally_ship_name ());
		}
		PD15_Speak (speech);
	}
	else if (R == TALLY_R_PAY_TARIFF)
	{
		if (GLOBAL_SIS (ResUnits) >= 400)
		{
			DeltaSISGauges (0, 0, -400);
			g_tally_cleared_this_visit = TRUE;
			setSegue (Segue_peace);
			DrawSISMessage ("TALLY TARIFF PAID (-400 RU)");
			snprintf (speech, sizeof speech,
					"Four hundred RU Acoustic Decibel Tariff received and stamped on brass receipt #5091-C! %s is cleared for transit through this sector. Hint: drop your hull to Echo 3 or recover the Bronze Charter at Gamma Braidstar I (492.3, 29.4) to pass future audits for free!",
					tally_ship_name ());
			PD15_Speak (speech);
		}
	}

	if (permCleared || isQuiet)
		g_tally_cleared_this_visit = TRUE;

	if (!g_tally_cleared_this_visit || (isQuiet && !g_tally_stealth_stipend_paid))
	{
		if (isQuiet)
		{
			snprintf (lblStealth, sizeof lblStealth,
					"Submit Low-Echo telemetry (Echo %d/10) for peaceful clearance.", echo);
			DoResponsePhrase (TALLY_R_PASS_STEALTH, TallyAuditMenu, lblStealth);
		}
	}
	if (hasTrailProof && !permCleared)
	{
		snprintf (lblCharter, sizeof lblCharter,
				"Present Concord Lore Trail credentials for permanent clearance.");
		DoResponsePhrase (TALLY_R_PASS_CHARTER, TallyAuditMenu, lblCharter);
	}
	if (!g_tally_cleared_this_visit && GLOBAL_SIS (ResUnits) >= 400)
	{
		snprintf (lblTariff, sizeof lblTariff,
				"Pay 400 RU Acoustic Decibel Tariff for peaceful passage.");
		DoResponsePhrase (TALLY_R_PAY_TARIFF, TallyAuditMenu, lblTariff);
	}

	DoResponsePhrase (TALLY_R_ASK_MENU, TallyQuestionMenu, lblAsk);

	if (g_tally_cleared_this_visit)
		DoResponsePhrase (TALLY_R_LEAVE_PEACE, TallyExit, lblLeave);
	else
		DoResponsePhrase (TALLY_R_DEFY_FIGHT, TallyExit, lblDefy);
}

static void
Intro (void)
{
	static char introBuf[480];
	BYTE numVisits = GET_GAME_STATE (SLYLANDRO_PROBE_VISITS);
	int echo = PD5_GetEchoLevel ();
	int dimmed = PD5_GetSilenceCount ();
	BOOLEAN permCleared = (GET_GAME_STATE (DESTRUCT_CODE_ON_SHIP) != 0);

	g_tally_cleared_this_visit = FALSE;
	if (numVisits < 7)
		SET_GAME_STATE (SLYLANDRO_PROBE_VISITS, numVisits + 1);

	if (permCleared)
	{
		g_tally_cleared_this_visit = TRUE;
		setSegue (Segue_peace);
		snprintf (introBuf, sizeof introBuf,
				"Chime of brass beads! Tally Auditor Unit %02d salutes Authorized Five-Lamp Vessel %s! Current Drift census: %d frontier stars dimmed into frost, and your Echo stands at %d of 10. How may the Concord ledger assist you, Captain?",
				(int)(numVisits + 7), tally_ship_name (), dimmed, echo);
	}
	else if (echo <= 3)
	{
		g_tally_cleared_this_visit = TRUE;
		setSegue (Segue_peace);
		snprintf (introBuf, sizeof introBuf,
				"Hail, quiet traveler! This is Tally Acoustic Auditor Unit %02d of the Concord of Five Lamps. Our mechanical beads clock %s at a whisper-clean Echo %d of 10 -- well below our noise limit! Submit your telemetry to claim a Quiet-Hull Stipend, or consult our five-thousand-year ledger.",
				(int)(numVisits + 7), tally_ship_name (), echo);
	}
	else
	{
		setSegue (Segue_hostile);
		snprintf (introBuf, sizeof introBuf,
				"HALT FOR ACOUSTIC AUDIT! Tally Auditor Unit %02d of the Concord of Five Lamps scanning %s! Your salvaged Precursor drive is broadcasting at Echo %d of 10 while %d frontier stars have already dimmed into silence! Present Concord Charter credentials, pay the 400 RU Decibel Tariff, or lower your shields for compulsory weapon muffling!",
				(int)(numVisits + 7), tally_ship_name (), echo, dimmed);
	}

	PD15_Speak (introBuf);
	TallyAuditMenu ((RESPONSE_REF)0);
}

static COUNT
uninit_slyland (void)
{
	luaUqm_comm_uninit ();
	return (0);
}

static void
post_slyland_enc (void)
{
	// nothing defined so far
}

LOCDATA*
init_slyland_comm (void)
{
	LOCDATA *retval;

	slylandro_desc.init_encounter_func = Intro;
	slylandro_desc.post_encounter_func = post_slyland_enc;
	slylandro_desc.uninit_encounter_func = uninit_slyland;

	luaUqm_comm_init (NULL, NULL_RESOURCE);

	slylandro_desc.AlienTextBaseline.x =
			TEXT_X_OFFS + (SIS_TEXT_WIDTH >> 1);
	slylandro_desc.AlienTextBaseline.y = 0;
	slylandro_desc.AlienTextWidth = SIS_TEXT_WIDTH - RES_SCALE (16);

	setSegue (Segue_peace);
	retval = &slylandro_desc;

	return (retval);
}
