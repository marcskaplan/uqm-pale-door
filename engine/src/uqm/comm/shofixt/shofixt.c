//Copyright Paul Reiche, Fred Ford. 1992-2002
/*
 * Beyond the Pale Door v0.32 — THE MIRROR CAPTAIN (BRIDGE-TO-BRIDGE CHANNEL)
 * Intimate face-to-face animated & voiced bridge conversations with your
 * phase-silver Mirror self (SHOFIXTI_CONVERSATION):
 *   - Hailable anytime via the Mirror Phase Transceiver once allied at Alpha Plumbline
 *   - Triggered at The Amber Graveyard wreck in Under-Space (US 384.0 : 576.0)
 *   - Triggered automatically once all 3 Abyssal Tethers fall before entering the Heart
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

#define MIR_R_Q_LOOP1     ((RESPONSE_REF)0x7581)
#define MIR_R_Q_LALEEL    ((RESPONSE_REF)0x7582)
#define MIR_R_Q_ANCHOR    ((RESPONSE_REF)0x7583)
#define MIR_R_Q_CHANGED   ((RESPONSE_REF)0x7584)
#define MIR_R_REJOIN      ((RESPONSE_REF)0x7585)
#define MIR_R_BYE         ((RESPONSE_REF)0x7586)

static LOCDATA shofixti_desc =
{
	SHOFIXTI_CONVERSATION, /* AlienConv */
	NULL, /* init_encounter_func */
	NULL, /* post_encounter_func */
	NULL, /* uninit_encounter_func */
	SHOFIXTI_PMAP_ANIM, /* AlienFrame */
	SHOFIXTI_FONT, /* AlienFont */
	WHITE_COLOR_INIT, /* AlienTextFColor */
	BLACK_COLOR_INIT, /* AlienTextBColor */
	{0, 0}, /* AlienTextBaseline */
	0, /* AlienTextWidth */
	ALIGN_CENTER, /* AlienTextAlign */
	VALIGN_TOP, /* AlienTextValign */
	NULL_RESOURCE, /* AlienColorMap */
	SHOFIXTI_MUSIC, /* AlienSong */
	{
		NULL_RESOURCE, /* AlienAltFrame */
		NULL_RESOURCE, /* AlienAltColorMap */
		NULL_RESOURCE, /* AlienAltSong */
	},
	SHOFIXTI_CONVERSATION_PHRASES, /* PlayerPhrases */
	0, /* NumAnimations (custom 4-frame 243x107 Mirror Captain phase-visor portrait) */
	{
		{ 0, 0, 0, 0, 0, 0, 0, 0 },
	},
	{ 0, 0, 0, 0, 0, 0, 0, 0 },
	{ /* AlienTalkDesc - 4-frame phase-silver visor & temporal scanline pulse */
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

static BOOLEAN s_q_loop1 = FALSE;
static BOOLEAN s_q_laleel = FALSE;
static BOOLEAN s_q_anchor = FALSE;
static BOOLEAN s_q_changed = FALSE;

static void
MirrorBye (RESPONSE_REF R)
{
	(void)R;
	setSegue (Segue_peace);
	if (PD5_TETHERS_COUNT () >= 3)
	{
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/mirror_bye_heart.ogg",
				"I am locked tight on your starboard wing, Captain. Whatever waits inside the True Threshold Heart, you won't walk into that room alone this time. Take us in when you're ready.");
	}
	else
	{
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/mirror_bye_wing.ogg",
				"Phase-link standing by on our private band. Keep your helm steady -- I have your six across every light-year left.");
	}
}

static void
MirrorMenu (RESPONSE_REF R)
{
	static char qLoop1[]   = "Tell me everything: what really broke us in your first timeline?";
	static char qLaleel[]  = "In your loop, did you ever forgive Caretaker Laleel for Order 44-Null?";
	static char qAnchor[]  = "What did Archon Vael-Orr's anchor math tell you that you're holding back?";
	static char qChanged[] = "Look at the allies flying with us now -- we already broke your old loop, didn't we?";
	static char qRejoin[]  = "Phase your silver hull back onto our active escort wing.";
	static char qBye[]     = "Hold formation on my wing, Mirror. Closing private bridge channel.";

	BOOLEAN hasCoalition = PD14_HAS (PD14_MYCELID_FREED)
			|| PD8_HAS (PD11_TAALO_URQUAN_HEALED)
			|| PD14_HAS (PD20_TWO_BELLS_CHORD)
			|| (PD16_GET_FIELD (PD16_HOLLOWED_SHIFT, PD16_HOLLOWED_MASK) != PD16_HOLLOWED_UNMET);

	if (R == MIR_R_Q_LOOP1)
	{
		s_q_loop1 = TRUE;
		PD16_SET (PD20_MIRROR_TALK_LOOP1);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/mirror_q_loop1.ogg",
				"I fought the Drift like it was a second Ur-Quan war. I bolted on the loudest Precursor cannons I could buy, blew past Cunning's frozen sky because I thought we didn't have time, treated Factor Krag like a common pirate, and reached the Heart completely alone while nine frontier suns went dark behind me. When I tried to blast the hinge shut by force, the shockwave tore the Crateris rift twice as wide -- so I spent our core's last pulse diving backward through the tear to pull your keel across and scatter five footprints where I knew we'd look.");
	}
	else if (R == MIR_R_Q_LALEEL)
	{
		s_q_laleel = TRUE;
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/mirror_q_laleel.ogg",
				"No... and I regretted it every quiet watch afterward. When I found our old bridge signet with Order Forty-Four-Null stamped across it, I stormed out of The Lantern and never hailed her again. Only down in the Amber Graveyard did I understand what fifty thousand years of sitting alone over a cracked cellar door does to someone. Next time you dock at The Lantern, tell her the tea isn't nearly as bad as we pretended.");
	}
	else if (R == MIR_R_Q_ANCHOR)
	{
		s_q_anchor = TRUE;
		PD16_SET (PD20_MIRROR_TALK_LOOP1);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/mirror_q_anchor.ogg",
				"You always could read our own pauses... Listen: Archon Vael-Orr held the Pale Door hinge for a quarter-million years because a living mind has to balance the seam from Below. Dead machinery cracks; unguided silence leaks. If you unite Vael-Orr's chord with the Taalo song and keep the frontier stars alive, one of us can fly back through a healed door to blue Orion skies -- because the other one of us is already out of a timeline to go home to. Don't argue with me yet. Just get us to the Heart.");
	}
	else if (R == MIR_R_Q_CHANGED)
	{
		s_q_changed = TRUE;
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/mirror_q_changed.ogg",
				"You didn't just bend my loop, Captain -- you shattered it wide open. In my run, Cunning stayed a black grave, the Penitents died guarding stone in the dark, and nobody even listened on the Hollowed whisper-band. Hearing living voices answer our hail across this sector... for the first time since the hinge snapped, I actually believe you are going to make it home.");
	}
	else if (R == MIR_R_REJOIN)
	{
		if (CountEscortShips (HUMAN_SHIP) == 0 && EscortFeasibilityStudy (HUMAN_SHIP) > 0)
		{
			AddEscortShips (HUMAN_SHIP, 1);
			DrawSISMessage ("MIRROR WINGMAN LOCKED ON FORMATION");
			PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/mirror_rejoin.ogg",
					"Phase-capacitors recharged and silver hull locked tight on your wing! Let's show Below what two iterations of the same stubborn captain look like in formation.");
		}
		else
		{
			DrawSISMessage ("ESCORT BERTHS FULL");
			PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/mirror_wing_ready.ogg",
					"I am pacing right beside you on phase-standby -- clear a wingman slot whenever you want my silver hull directly in the battle line.");
		}
	}

	if (!s_q_loop1)
		DoResponsePhrase (MIR_R_Q_LOOP1, MirrorMenu, qLoop1);
	if (!s_q_laleel && PD15_HasKnowledge (PD15_KNOW_ARILOU))
		DoResponsePhrase (MIR_R_Q_LALEEL, MirrorMenu, qLaleel);
	if (!s_q_anchor && (PD15_HasKnowledge (PD15_KNOW_PRECURSOR) || inUnderSpace () || PD5_TETHERS_COUNT () >= 1))
		DoResponsePhrase (MIR_R_Q_ANCHOR, MirrorMenu, qAnchor);
	if (!s_q_changed && hasCoalition)
		DoResponsePhrase (MIR_R_Q_CHANGED, MirrorMenu, qChanged);
	if (PD11_HasMirrorWingman () && CountEscortShips (HUMAN_SHIP) == 0)
		DoResponsePhrase (MIR_R_REJOIN, MirrorMenu, qRejoin);
	DoResponsePhrase (MIR_R_BYE, MirrorBye, qBye);
}

static void
Intro (void)
{
	s_q_loop1 = FALSE;
	s_q_laleel = FALSE;
	s_q_anchor = FALSE;
	s_q_changed = FALSE;

	setSegue (Segue_peace);
	PD15_GrantKnowledge (PD15_KNOW_MIRROR);

	if (inUnderSpace () && PD5_TETHERS_COUNT () >= 3 && !PD16_HAS (PD20_MIRROR_TALK_HEART))
	{
		PD16_SET (PD20_MIRROR_TALK_HEART | PD20_MIRROR_TALK_LOOP1);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/mirror_intro_preheart.ogg",
				"Hold throttle for thirty seconds before we dive into the Heart, Captain... All three Abyssal Tethers are down, and the lock ahead is finally open. Before we face the Voice of the Stillness, look across the phase-glass at me -- there are a few things I never got to say when I walked into that chamber alone.");
	}
	else if (inUnderSpace () && PD16_HAS (PD20_GRAVEYARD_VISITED) && !PD16_HAS (PD20_MIRROR_TALK_LOOP1))
	{
		PD16_SET (PD20_MIRROR_TALK_LOOP1);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/mirror_intro_graveyard.ogg",
				"See those amber-crusted ribs drifting off our port bow? That is what's left of my tender crew from Loop One -- frozen where we tried to force the lower seam without allies or a counter-chord. I didn't bring you down to the Amber Graveyard to frighten you; I wanted you to see why your choices upstairs matter.");
	}
	else
	{
		PD16_SET (PD20_MIRROR_TALK_LOOP1);
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd20/mirror_intro_bridge.ogg",
				"Private phase-band locked, bridge to bridge. Still tapping your thumb twice on the helm console whenever the stars go quiet, I see -- funny how forty thousand light-years and a broken timeline don't cure old habits. What's on your mind, Captain?");
	}

	MirrorMenu ((RESPONSE_REF)0);
}

static COUNT
uninit_shofixti (void)
{
	luaUqm_comm_uninit ();
	return (0);
}

static void
post_shofixti_enc (void)
{
}

LOCDATA*
init_shofixti_comm (void)
{
	shofixti_desc.init_encounter_func = Intro;
	shofixti_desc.post_encounter_func = post_shofixti_enc;
	shofixti_desc.uninit_encounter_func = uninit_shofixti;

	luaUqm_comm_init (NULL, NULL_RESOURCE);
	altResFlags &= ~USE_ALT_FRAME;

	shofixti_desc.AlienTextBaseline.x = TEXT_X_OFFS + (SIS_TEXT_WIDTH >> 1);
	shofixti_desc.AlienTextBaseline.y = 0;
	shofixti_desc.AlienTextWidth = SIS_TEXT_WIDTH - RES_SCALE (16);

	setSegue (Segue_peace);
	return (&shofixti_desc);
}
