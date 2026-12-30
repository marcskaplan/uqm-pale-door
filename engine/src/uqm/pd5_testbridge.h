/* Beyond the Pale Door 5.0: Test-Only Automation & Inspection Bridge.
 * Strictly inactive unless cheat.autotest=1 (set only via ?autotest=1 URL).
 * Thread-safe double-buffered telemetry + atomic command mailbox polled on
 * the Starcon2Main thread. Zero overhead during normal gameplay. */

#ifndef UQM_PD5_TESTBRIDGE_H_
#define UQM_PD5_TESTBRIDGE_H_

#include "libs/compiler.h"

#if defined(__cplusplus)
extern "C" {
#endif

enum
{
	PD5_TCMD_NONE = 0,
	PD5_TCMD_PULSE_MENU = 1,       /* a1 = menu key index (KEY_MENU_*) */
	PD5_TCMD_DOCK_STARBASE = 2,    /* instant dock at Lantern Starbase */
	PD5_TCMD_ORBIT_WORLD = 3,      /* a1 = planetIdx, a2 = moonIdx (-1=planet) */
	PD5_TCMD_CHOOSE_RESPONSE = 4,  /* a1 = idx (-1=match str), str = substring */
	PD5_TCMD_SET_RESOURCES = 5,    /* a1 = fuel units (-1=keep), a2 = ru (-1=keep) */
	PD5_TCMD_SET_CARGO = 6,        /* a1 = elemIdx (-1=test pack, -2=clear), a2 = amt */
	PD5_TCMD_INSTALL_MODULE = 7,   /* a1 = slot 0..15, a2 = module enum */
	PD5_TCMD_TOGGLE_DYNAMO = 8,    /* mount or remove Dynamo Unit in slot 12 */
	PD5_TCMD_WARP_STAR = 9,        /* a1 = ux10, a2 = uy10, a3 = realm (0=HS,1=QS,2=US) */
	PD5_TCMD_UNLOCK_ALL_TECH = 10, /* unlock all Pale Drift modules at Lantern Outfit */
	PD5_TCMD_PLAY_INTERLUDE = 11,  /* a1 = interlude 1..5 (instant in-engine preview) */
	PD5_TCMD_ENTER_PLOT_STAR = 12, /* a1 = gendef plot index (0..NUM_PLOTS-1) */
	PD5_TCMD_SET_PD5_FLAG = 13,    /* a1 = PD5_* bitmask, a2 = 1 set / 0 clr / 99 victory */
	PD5_TCMD_LANDER_ACTION = 14,   /* a1 = 1 takeoff / 2 warp-to-blip (a2=0 min,1 eng,2 bio) */
	PD5_TCMD_START_SKIRMISH = 15,        /* a1 = RACE_ID, a2 = 1 cyborg awesome AI */
	PD5_TCMD_ADVANCE_SILENCE = 16,       /* a1 = delta (>0 advance, <0 set absolute -a1) */
	PD5_TCMD_EQUIP_STEALTH_KIT = 17,     /* strip loud bays & fit Low-Echo Stealth Hull (Echo <= 3) */
	PD5_TCMD_EQUIP_EXOTIC_ARSENAL = 18,  /* equip Pale Drift 8.0 showcase exotic weapons/specials */
	PD5_TCMD_WARP_STATIC_STAR = 19,      /* ensure Silence >= 1 & warp into dimmed [STATIC] star a1 */
	PD5_TCMD_SET_ENDING = 20,            /* a1 = 1 Laleel Seal / 2 Krag Bleed-Off / 3 Static Lullaby */
	PD5_TCMD_START_HEART_FINALE = 21,    /* enter True Threshold Heart 3-way finale choice + victory */
	PD5_TCMD_WARP_WONDER_STAR = 22,      /* a1 = kind (1=Diamond, 2=Black), a2 = slot 0..7 */
	PD5_TCMD_SWAP_CHASSIS = 23,          /* a1 = chassisId 0..3 (unlocks if a2=1, then equips) */
	PD5_TCMD_UNLOCK_CHASSIS = 24,        /* a1 = chassisId 0..3 (-1 = unlock all 4) */
	PD5_TCMD_ROTATE_MUSIC = 25,          /* force immediate ambient/explore music track switch */
	PD5_TCMD_DUMP_ATLAS = 26,            /* build exact 502-star + portal JSON atlas on main thread */
	PD5_TCMD_HAIL_PRECURSOR = 27,        /* jump straight to Under-Space Amber Sanctuary (Archon Vael-Orr) */
	PD5_TCMD_SET_PD8_FLAG = 28,          /* a1 = PD8/PD11 bitmask, a2 = 1 set / 0 clr */
	PD5_TCMD_STARMAP_ACTION = 29,        /* a1 = 1 zoomIn, 2 zoomOut, 3 toggleClean, 4 openLRS, 5 closeLRS, 6 cycleLRS, 7 lockLRS */
	PD5_TCMD_SIM_RIFT_JUMP = 30,         /* a1 = 0 QS jump / 1 US plunge (runs Echo-weighted Moral Clock check) */
	PD5_TCMD_START_TETHER = 31,          /* a1 = 1..3 Abyssal Tether in Under-Space (for Mirror Wingman E2E) */
	PD5_TCMD_WARP_FRONTIER_SITE = 32,    /* a1 = 0..55 Authored Lore Trail or Frontier POI star */
	PD5_TCMD_SAVE_GAME = 33,             /* a1 = save slot 0..49 (saves real uqmsave.NN to disk) */
	PD5_TCMD_LOAD_GAME = 34,             /* a1 = save slot 0..49 (wipes session counters & loads uqmsave.NN) */
	PD5_TCMD_HOLLOWED_ENC = 35,          /* launch voiced The Hollowed living encounter modal */
	PD5_TCMD_KESH_ENC = 36,              /* launch voiced Kesh Salvage Clans living encounter modal */
	PD5_TCMD_COMPLETE_TRAILS = 37,       /* a1 = 0 all 5 Lore Trails or 1..5 specific trail */
	PD5_TCMD_SET_COMMODITY = 38,         /* a1 = PD21_CommodityId 0..5, a2 = count 0..31 */
	PD5_TCMD_TRIGGER_DISTRESS = 39,      /* a1 = distressIdx 0..2 (launches Coalition Distress Modal) */
	PD5_TCMD_SET_COALITION = 40,         /* a1 = bitmask of coalition allies to seed (testing armada) */
	PD5_TCMD_OPEN_DRYDOCK = 41,          /* launch Visual Lantern Drydock directly */
};

extern BOOLEAN pd5_test_is_enabled (void);
extern void pd5_test_init (void);

/* Hooks called on Starcon2Main thread */
extern void pd5_test_on_input_frame (void);
extern void pd5_test_record_sis_msg (const char *msg);
extern void pd5_test_record_status_msg (const char *msg);
extern void pd5_test_record_voice_clip (const char *clip);
extern void pd5_test_record_report_text (const char *text);
extern void pd5_test_set_in_cargo (BOOLEAN active);
extern void pd5_test_set_in_starbase (BOOLEAN active);
extern void pd5_test_set_in_battle (BOOLEAN active);
extern void pd5_test_set_in_encounter (BOOLEAN active);
extern void pd5_test_set_requiem_modal (BOOLEAN active);
extern void pd5_test_on_star_loaded (int plotIdx);
extern void pd5_test_set_interlude_state (int activeInterlude);
extern void pd5_test_set_comm_state (BOOLEAN active, int alienConv,
		int numResponses, const char *const *responseTexts);

/* Always-on live navigation telemetry & StarMap sync hooks (v0.22+) */
extern void pd12_set_starmap_state (BOOLEAN inStarMap, int zoom, int mode,
		BOOLEAN declutter, BOOLEAN lrsOpen, int lrsStarIdx,
		int cursorX, int cursorY);
extern BOOLEAN pd12_consume_starmap_dirty (void);
extern BOOLEAN pd5_test_poll_starmap_action (int *outAction, int *outArg);

/* Command polling hooks for specific game loops */
extern BOOLEAN pd5_test_has_pending_ip_command (void);
extern BOOLEAN pd5_test_poll_ip_command (int *outCmd, int *outA1, int *outA2, int *outA3);
extern BOOLEAN pd5_test_poll_lander_cmd (int *outAction, int *outScanType);
extern BOOLEAN pd5_test_poll_comm_choose (int *outIdx, char *outSubstr, int maxLen);
extern BOOLEAN pd5_test_poll_interlude (int *outNum);
extern void pd5_test_complete_command (void);

#if defined(__cplusplus)
}
#endif

#endif /* UQM_PD5_TESTBRIDGE_H_ */
