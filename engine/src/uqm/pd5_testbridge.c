/* Beyond the Pale Door 5.0: Test-Only Automation & Inspection Bridge.
 * Strictly gated behind cheat.autotest=1 (URL ?autotest=1). */

#include "pd5_testbridge.h"

#include "controls.h"
#include "gamestr.h"
#include "gendef.h"
#include "globdata.h"
#include "hyper.h"
#include "save.h"
#include "sis.h"
#include "starmap.h"
#include "planets/lander.h"
#include "planets/planets.h"
#include "libs/reslib.h"
#include "libs/log.h"

#include <ctype.h>
#include <stdio.h>
#include <string.h>

#ifdef __EMSCRIPTEN__
#include <emscripten/emscripten.h>
#define PD5_EXPORT EMSCRIPTEN_KEEPALIVE
#else
#define PD5_EXPORT
#endif

static int g_enabled = -1;
static unsigned int g_tick = 0;

/* Double-buffered JSON telemetry snapshot (lock-free read from JS thread) */
static char g_json_buf[2][6144];
static int g_json_active = 0;

/* Captured UI/Audio telemetry */
static char g_last_sis_msg[128] = "";
static char g_last_status_msg[128] = "";
static char g_last_voice_clip[160] = "";
static char g_last_report_text[256] = "";
static BOOLEAN g_in_cargo = FALSE;
static BOOLEAN g_in_starbase = FALSE;
static BOOLEAN g_in_comm = FALSE;
static BOOLEAN g_in_battle = FALSE;
static BOOLEAN g_in_encounter = FALSE;
static int g_loaded_plot_idx = -1;
static int g_active_interlude = 0;
static int g_last_interlude = 0;
static int g_comm_race = -1;
static int g_comm_num_resp = 0;
static char g_comm_resps[10][160];

/* Single-slot atomic command mailbox (JS writes -> Starcon2Main executes) */
static int g_cmd_seq = 0;
static int g_cmd_done = 0;
static int g_cmd_type = PD5_TCMD_NONE;
static int g_cmd_a1 = 0;
static int g_cmd_a2 = 0;
static int g_cmd_a3 = 0;
static char g_cmd_str[128] = "";

BOOLEAN
pd5_test_is_enabled (void)
{
	if (g_enabled < 0)
	{
		if (res_IsInteger ("cheat.autotest") && res_GetInteger ("cheat.autotest") != 0)
			g_enabled = 1;
		else
			g_enabled = 0;
	}
	return g_enabled != 0;
}

void
pd5_test_init (void)
{
	g_enabled = -1;
	g_active_interlude = 0;
	g_last_interlude = 0;
	g_last_report_text[0] = '\0';
	if (pd5_test_is_enabled ())
		log_add (log_Info, "Pale Door 5.0: Test-Only Automation Bridge ACTIVE (?autotest=1)");
}

void
pd5_test_record_sis_msg (const char *msg)
{
	if (!pd5_test_is_enabled ())
		return;
	if (!msg)
		msg = "";
	strncpy (g_last_sis_msg, msg, sizeof (g_last_sis_msg) - 1);
	g_last_sis_msg[sizeof (g_last_sis_msg) - 1] = '\0';
}

void
pd5_test_record_status_msg (const char *msg)
{
	if (!pd5_test_is_enabled ())
		return;
	if (!msg)
		msg = "";
	strncpy (g_last_status_msg, msg, sizeof (g_last_status_msg) - 1);
	g_last_status_msg[sizeof (g_last_status_msg) - 1] = '\0';
}

void
pd5_test_record_voice_clip (const char *clip)
{
	if (!pd5_test_is_enabled ())
		return;
	if (!clip)
		return;
	strncpy (g_last_voice_clip, clip, sizeof (g_last_voice_clip) - 1);
	g_last_voice_clip[sizeof (g_last_voice_clip) - 1] = '\0';
}

void
pd5_test_record_report_text (const char *text)
{
	if (!pd5_test_is_enabled ())
		return;
	if (!text)
		text = "";
	strncpy (g_last_report_text, text, sizeof (g_last_report_text) - 1);
	g_last_report_text[sizeof (g_last_report_text) - 1] = '\0';
}

void
pd5_test_set_in_cargo (BOOLEAN active)
{
	g_in_cargo = active;
}

void
pd5_test_set_in_starbase (BOOLEAN active)
{
	g_in_starbase = active;
}

void
pd5_test_set_in_battle (BOOLEAN active)
{
	g_in_battle = active;
}

void
pd5_test_set_in_encounter (BOOLEAN active)
{
	g_in_encounter = active;
}

void
pd5_test_on_star_loaded (int plotIdx)
{
	g_loaded_plot_idx = plotIdx;
}

void
pd5_test_set_interlude_state (int activeInterlude)
{
	g_active_interlude = activeInterlude;
	if (activeInterlude > 0)
		g_last_interlude = activeInterlude;
}

void
pd5_test_set_comm_state (BOOLEAN active, int alienConv,
		int numResponses, const char *const *responseTexts)
{
	int i;
	g_in_comm = active;
	g_comm_race = active ? alienConv : -1;
	g_comm_num_resp = (active && numResponses > 0) ? numResponses : 0;
	if (g_comm_num_resp > 10)
		g_comm_num_resp = 10;
	for (i = 0; i < g_comm_num_resp; ++i)
	{
		const char *s = (responseTexts && responseTexts[i]) ? responseTexts[i] : "";
		strncpy (g_comm_resps[i], s, sizeof (g_comm_resps[i]) - 1);
		g_comm_resps[i][sizeof (g_comm_resps[i]) - 1] = '\0';
	}
}

static void
append_json_escaped (char *dst, size_t dstSize, size_t *pos, const char *src)
{
	const unsigned char *p = (const unsigned char *)(src ? src : "");
	if (*pos + 2 >= dstSize)
		return;
	dst[(*pos)++] = '"';
	while (*p && *pos + 6 < dstSize)
	{
		unsigned char c = *p++;
		if (c == '"' || c == '\\')
		{
			dst[(*pos)++] = '\\';
			dst[(*pos)++] = (char)c;
		}
		else if (c == '\n')
		{
			dst[(*pos)++] = '\\';
			dst[(*pos)++] = 'n';
		}
		else if (c == '\r' || c == '\t')
		{
			dst[(*pos)++] = ' ';
		}
		else if (c >= 0x20 && c < 0x7F)
		{
			dst[(*pos)++] = (char)c;
		}
	}
	dst[(*pos)++] = '"';
	dst[*pos] = '\0';
}

static void
refresh_json_snapshot (void)
{
	int nextIdx = 1 - __atomic_load_n (&g_json_active, __ATOMIC_RELAXED);
	char *buf = g_json_buf[nextIdx];
	size_t cap = sizeof (g_json_buf[0]);
	size_t pos = 0;
	int i;
	int act = LOBYTE (GLOBAL (CurrentActivity));
	int starX = LOGX_TO_UNIVERSE (GLOBAL_SIS (log_x));
	int starY = LOGY_TO_UNIVERSE (GLOBAL_SIS (log_y));
	int numPlanets = 0;
	int plotPlanet = 0;
	int plotMoon = 0;
	int shieldedCount = 0;
	int plotIdx = CurStarDescPtr ? (int)CurStarDescPtr->Index : -1;
	BOOLEAN inOrbit = FALSE;
	BOOLEAN inIpFlight = (pSolarSysState != NULL && pSolarSysState->InIpFlight);
	BOOLEAN inLander = (planetSideDesc != NULL);
	unsigned landerBio = planetSideDesc ? (unsigned)planetSideDesc->BiologicalLevel : 0;
	unsigned landerMineral = planetSideDesc ? (unsigned)planetSideDesc->ElementLevel : 0;
	int dynamoCount = (int)CountSISPieces (DYNAMO_UNIT);
	int heFuelCount = (int)CountSISPieces (HIGHEFF_FUELSYS);
	int shivaCount = (int)CountSISPieces (SHIVA_FURNACE);
	int amBombCount = (int)CountSISPieces (ANTIMISSILE_DEFENSE);
	int doneSeq = __atomic_load_n (&g_cmd_done, __ATOMIC_RELAXED);
	UNICODE starName[64] = "";
	const char *planetTypeName = "";

	if (CurStarDescPtr)
		GetClusterName (CurStarDescPtr, starName);

	if (pSolarSysState)
	{
		numPlanets = (int)pSolarSysState->SunDesc[0].NumPlanets;
		plotPlanet = (int)pSolarSysState->SunDesc[0].PlanetByte;
		plotMoon = (int)pSolarSysState->SunDesc[0].MoonByte;
		inOrbit = pSolarSysState->InOrbit;
		for (i = 0; i < numPlanets && i < MAX_PLANETS; ++i)
		{
			if (pSolarSysState->PlanetDesc[i].data_index & PLANET_SHIELDED)
				++shieldedCount;
		}
		if (inOrbit && pSolarSysState->pOrbitalDesc)
		{
			BYTE pt = pSolarSysState->pOrbitalDesc->data_index & ~PLANET_SHIELDED;
			if (pt < FIRST_GAS_GIANT)
				planetTypeName = GAME_STRING (SCAN_STRING_BASE + 4 + pt);
			else if (pt < NUMBER_OF_PLANET_TYPES)
				planetTypeName = GAME_STRING (SCAN_STRING_BASE + 4 + 2 + pt);
		}
	}

	pos += (size_t)snprintf (buf + pos, cap - pos,
			"{\"enabled\":true,\"tick\":%u,\"cmdDone\":%d,\"activity\":%d,"
			"\"inHyperspace\":%s,\"inQuasiSpace\":%s,\"inUnderSpace\":%s,"
			"\"inStarbase\":%s,\"inIpFlight\":%s,\"inOrbit\":%s,\"inLander\":%s,"
			"\"inEncounter\":%s,\"inBattle\":%s,\"inComm\":%s,\"inCargo\":%s,"
			"\"activeInterlude\":%d,\"lastInterlude\":%d,\"interludesSeen\":%u,"
			"\"silenceCount\":%d,\"echoLevel\":%d,\"jammerDecoded\":%s,"
			"\"plotIdx\":%d,\"loadedPlotIdx\":%d,\"starX\":%d,\"starY\":%d,\"planetCount\":%d,"
			"\"plotPlanet\":%d,\"plotMoon\":%d,\"shieldedCount\":%d,"
			"\"fuel\":%u,\"fuelCap\":%u,\"ru\":%u,\"crew\":%u,"
			"\"totalMass\":%u,\"bioMass\":%u,\"landerBio\":%u,\"landerMineral\":%u,"
			"\"hasRefinery\":%s,\"dynamoCount\":%d,"
			"\"amBombCount\":%d,\"pd5Flags\":%u,\"commRace\":%d,"
			"\"weapons\":[%d,%d,%d,%d],\"cargo\":[",
			++g_tick, doneSeq, act,
			inHyperSpace () ? "true" : "false",
			(inQuasiSpace () && !inUnderSpace ()) ? "true" : "false",
			inUnderSpace () ? "true" : "false",
			g_in_starbase ? "true" : "false",
			inIpFlight ? "true" : "false",
			inOrbit ? "true" : "false",
			inLander ? "true" : "false",
			g_in_encounter ? "true" : "false",
			g_in_battle ? "true" : "false",
			g_in_comm ? "true" : "false",
			g_in_cargo ? "true" : "false",
			g_active_interlude, g_last_interlude,
			(unsigned)((GET_GAME_STATE (RESERVED) & PD5_INTERLUDES_MASK) >> PD5_INTERLUDES_SHIFT),
			PD5_GetSilenceCount (),
			PD5_GetEchoLevel (),
			PD5_HAS (PD5_JAMMER_DECODED) ? "true" : "false",
			plotIdx, g_loaded_plot_idx, starX, starY, numPlanets,
			plotPlanet, plotMoon, shieldedCount,
			(unsigned)GLOBAL_SIS (FuelOnBoard),
			(unsigned)GetFuelTankCapacity (),
			(unsigned)GLOBAL_SIS (ResUnits),
			(unsigned)GLOBAL_SIS (CrewEnlisted),
			(unsigned)GLOBAL_SIS (TotalElementMass),
			(unsigned)GLOBAL_SIS (TotalBioMass),
			landerBio, landerMineral,
			(dynamoCount > 0 || heFuelCount > 0 || shivaCount > 0) ? "true" : "false",
			dynamoCount, amBombCount,
			(unsigned)GET_GAME_STATE (RESERVED),
			g_comm_race,
			(int)GLOBAL_SIS (ModuleSlots[15]),
			(int)GLOBAL_SIS (ModuleSlots[14]),
			(int)GLOBAL_SIS (ModuleSlots[13]),
			(int)GLOBAL_SIS (ModuleSlots[0]));

	for (i = 0; i < NUM_ELEMENT_CATEGORIES && pos + 16 < cap; ++i)
		pos += (size_t)snprintf (buf + pos, cap - pos, "%s%u",
				i ? "," : "", (unsigned)GLOBAL_SIS (ElementAmounts[i]));

	pos += (size_t)snprintf (buf + pos, cap - pos, "],\"starName\":");
	append_json_escaped (buf, cap, &pos, starName);

	pos += (size_t)snprintf (buf + pos, cap - pos, ",\"planetTypeName\":");
	append_json_escaped (buf, cap, &pos, planetTypeName);

	pos += (size_t)snprintf (buf + pos, cap - pos, ",\"lastSISMessage\":");
	append_json_escaped (buf, cap, &pos, g_last_sis_msg);

	pos += (size_t)snprintf (buf + pos, cap - pos, ",\"lastStatusMessage\":");
	append_json_escaped (buf, cap, &pos, g_last_status_msg);

	pos += (size_t)snprintf (buf + pos, cap - pos, ",\"lastEchoReaction\":");
	append_json_escaped (buf, cap, &pos, PD5_GetLastEchoReaction ());

	pos += (size_t)snprintf (buf + pos, cap - pos, ",\"lastVoiceClip\":");
	append_json_escaped (buf, cap, &pos, g_last_voice_clip);

	pos += (size_t)snprintf (buf + pos, cap - pos, ",\"lastReportText\":");
	append_json_escaped (buf, cap, &pos, g_last_report_text);

	pos += (size_t)snprintf (buf + pos, cap - pos, ",\"dimmedStars\":[");
	for (i = 0; i < PD5_GetSilenceCount () && pos + 80 < cap; ++i)
	{
		const STAR_DESC *dsd = PD5_GetDimmedStar (i);
		UNICODE dname[64] = "";
		if (!dsd)
			break;
		GetClusterName (dsd, dname);
		if (i > 0)
			buf[pos++] = ',';
		append_json_escaped (buf, cap, &pos, dname);
	}

	pos += (size_t)snprintf (buf + pos, cap - pos, "],\"responses\":[");
	for (i = 0; i < g_comm_num_resp && pos + 20 < cap; ++i)
	{
		if (i > 0)
			buf[pos++] = ',';
		append_json_escaped (buf, cap, &pos, g_comm_resps[i]);
	}
	if (pos + 3 < cap)
	{
		buf[pos++] = ']';
		buf[pos++] = '}';
		buf[pos] = '\0';
	}

	__atomic_store_n (&g_json_active, nextIdx, __ATOMIC_RELEASE);
}

void
pd5_test_complete_command (void)
{
	int seq = __atomic_load_n (&g_cmd_seq, __ATOMIC_ACQUIRE);
	g_cmd_type = PD5_TCMD_NONE;
	__atomic_store_n (&g_cmd_done, seq, __ATOMIC_RELEASE);
}

void
pd5_test_on_input_frame (void)
{
	int seq, done;

	if (!pd5_test_is_enabled ())
		return;

	seq = __atomic_load_n (&g_cmd_seq, __ATOMIC_ACQUIRE);
	done = __atomic_load_n (&g_cmd_done, __ATOMIC_RELAXED);
	if (seq != done)
	{
		switch (g_cmd_type)
		{
			case PD5_TCMD_PULSE_MENU:
				if (g_cmd_a1 >= 0 && g_cmd_a1 < NUM_MENU_KEYS)
				{
					PulsedInputState.menu[g_cmd_a1] = 1;
					CurrentInputState.menu[g_cmd_a1] = 1;
				}
				pd5_test_complete_command ();
				break;

			case PD5_TCMD_SET_RESOURCES:
				if (g_cmd_a1 >= 0)
				{
					DWORD cap = GetFuelTankCapacity ();
					DWORD f = (DWORD)g_cmd_a1;
					GLOBAL_SIS (FuelOnBoard) = (f > cap) ? cap : f;
				}
				if (g_cmd_a2 >= 0)
					GLOBAL_SIS (ResUnits) = (DWORD)g_cmd_a2;
				pd5_test_complete_command ();
				break;

			case PD5_TCMD_SET_CARGO:
			{
				int k;
				if (g_cmd_a1 == -1)
				{
					for (k = 0; k < NUM_ELEMENT_CATEGORIES; ++k)
						GLOBAL_SIS (ElementAmounts[k]) = 0;
					GLOBAL_SIS (ElementAmounts[COMMON]) = 15;
					GLOBAL_SIS (ElementAmounts[PRECIOUS]) = 15;
					GLOBAL_SIS (ElementAmounts[RADIOACTIVE]) = 10;
					GLOBAL_SIS (TotalElementMass) = 40;
				}
				else if (g_cmd_a1 == -2)
				{
					for (k = 0; k < NUM_ELEMENT_CATEGORIES; ++k)
						GLOBAL_SIS (ElementAmounts[k]) = 0;
					GLOBAL_SIS (TotalElementMass) = 0;
				}
				else if (g_cmd_a1 >= 0 && g_cmd_a1 < NUM_ELEMENT_CATEGORIES && g_cmd_a2 >= 0)
				{
					COUNT sum = 0;
					GLOBAL_SIS (ElementAmounts[g_cmd_a1]) = (COUNT)g_cmd_a2;
					for (k = 0; k < NUM_ELEMENT_CATEGORIES; ++k)
						sum += GLOBAL_SIS (ElementAmounts[k]);
					GLOBAL_SIS (TotalElementMass) = sum;
				}
				pd5_test_complete_command ();
				break;
			}

			case PD5_TCMD_INSTALL_MODULE:
				if (g_cmd_a1 >= 0 && g_cmd_a1 < NUM_MODULE_SLOTS
						&& g_cmd_a2 >= 0 && g_cmd_a2 <= EMPTY_SLOT + 2)
				{
					GLOBAL_SIS (ModuleSlots[g_cmd_a1]) = (BYTE)g_cmd_a2;
					if (g_cmd_a2 < EMPTY_SLOT)
						PD5_OnModuleInstalled ((BYTE)g_cmd_a2);
				}
				pd5_test_complete_command ();
				break;

			case PD5_TCMD_TOGGLE_DYNAMO:
				if (GLOBAL_SIS (ModuleSlots[12]) == DYNAMO_UNIT)
					GLOBAL_SIS (ModuleSlots[12]) = EMPTY_SLOT + 2;
				else
				{
					GLOBAL_SIS (ModuleSlots[12]) = DYNAMO_UNIT;
					PD5_OnModuleInstalled (DYNAMO_UNIT);
				}
				pd5_test_complete_command ();
				break;

			case PD5_TCMD_UNLOCK_ALL_TECH:
				GLOBAL (ModuleCost[HIGHEFF_FUELSYS]) = 1000 / MODULE_COST_SCALE;
				GLOBAL (ModuleCost[SHIVA_FURNACE]) = 4000 / MODULE_COST_SCALE;
				GLOBAL (ModuleCost[BLASTER_WEAPON]) = 4000 / MODULE_COST_SCALE;
				GLOBAL (ModuleCost[CANNON_WEAPON]) = 6000 / MODULE_COST_SCALE;
				GLOBAL (ModuleCost[TRACKING_SYSTEM]) = 5000 / MODULE_COST_SCALE;
				GLOBAL (ModuleCost[ANTIMISSILE_DEFENSE]) = 3000 / MODULE_COST_SCALE;
				pd5_test_complete_command ();
				break;

			case PD5_TCMD_WARP_STAR:
				NextActivity = 0;
				GLOBAL_SIS (log_x) = UNIVERSE_TO_LOGX (g_cmd_a1);
				GLOBAL_SIS (log_y) = UNIVERSE_TO_LOGY (g_cmd_a2);
				GLOBAL (ShipStamp.origin.x) = (COORD)g_cmd_a1;
				GLOBAL (ShipStamp.origin.y) = (COORD)g_cmd_a2;
				if (g_cmd_a3 == 2)
				{
					PD5_SET (PD5_IN_UNDERSPACE);
					PD5_AdvanceSilence (1, "warp_underspace");
					SET_GAME_STATE (ARILOU_SPACE_SIDE, 3);
				}
				else if (g_cmd_a3 == 1)
				{
					PD5_CLR (PD5_IN_UNDERSPACE);
					PD5_AdvanceSilence (1, "warp_quasispace");
					SET_GAME_STATE (ARILOU_SPACE_SIDE, 3);
				}
				else
				{
					PD5_CLR (PD5_IN_UNDERSPACE);
					SET_GAME_STATE (ARILOU_SPACE_SIDE, 0);
				}
				if (LOBYTE (GLOBAL (CurrentActivity)) == IN_INTERPLANETARY)
					GLOBAL (CurrentActivity) |= END_INTERPLANETARY;
				else if (LOBYTE (GLOBAL (CurrentActivity)) == IN_HYPERSPACE)
					GLOBAL (CurrentActivity) &= ~IN_BATTLE;
				pd5_test_complete_command ();
				break;

			case PD5_TCMD_ENTER_PLOT_STAR:
				if (g_cmd_a1 >= 0 && g_cmd_a1 < NUM_PLOTS)
				{
					POINT pt = plot_map[g_cmd_a1].star_pt;
					STAR_DESC *sd;
					PD5_CLR (PD5_IN_UNDERSPACE);
					SET_GAME_STATE (ARILOU_SPACE_SIDE, 0);
					sd = FindStar (NULL, &pt, 0, 0);
					if (sd)
					{
						g_loaded_plot_idx = -1;
						g_last_report_text[0] = '\0';
						CurStarDescPtr = sd;
						GLOBAL_SIS (log_x) = UNIVERSE_TO_LOGX (sd->star_pt.x);
						GLOBAL_SIS (log_y) = UNIVERSE_TO_LOGY (sd->star_pt.y);
						GLOBAL (ShipStamp.origin.x) = sd->star_pt.x;
						GLOBAL (ShipStamp.origin.y) = sd->star_pt.y;
						GLOBAL (ip_planet) = 0;
						GLOBAL (in_orbit) = 0;
						GLOBAL (ip_location.x) = 0;
						GLOBAL (ip_location.y) = 0;
						NextActivity = MAKE_WORD (IN_INTERPLANETARY, 0)
								| START_INTERPLANETARY;
						GLOBAL (CurrentActivity) = (GLOBAL (CurrentActivity) & ~IN_BATTLE)
								| CHECK_LOAD;
					}
				}
				pd5_test_complete_command ();
				break;

			case PD5_TCMD_SET_PD5_FLAG:
				if (g_cmd_a2 == 99)
				{
					NextActivity = 0;
					GLOBAL (CurrentActivity) = MAKE_WORD (WON_LAST_BATTLE, 0)
							| END_INTERPLANETARY;
				}
				else if (g_cmd_a2 != 0)
				{
					PD5_SET ((DWORD)g_cmd_a1);
				}
				else
				{
					PD5_CLR ((DWORD)g_cmd_a1);
				}
				pd5_test_complete_command ();
				break;

			case PD5_TCMD_ADVANCE_SILENCE:
				if (g_cmd_a1 > 0)
					PD5_AdvanceSilence (g_cmd_a1, "test_cmd");
				else if (g_cmd_a1 < 0)
					PD5_SetSilenceCount (-g_cmd_a1);
				else
					PD5_SetSilenceCount (0);
				pd5_test_complete_command ();
				break;

			default:
				/* Handled by IP or Comm loop */
				break;
		}
	}

	refresh_json_snapshot ();
}

BOOLEAN
pd5_test_poll_ip_command (int *outCmd, int *outA1, int *outA2, int *outA3)
{
	int seq, done;
	if (!pd5_test_is_enabled ())
		return FALSE;

	seq = __atomic_load_n (&g_cmd_seq, __ATOMIC_ACQUIRE);
	done = __atomic_load_n (&g_cmd_done, __ATOMIC_RELAXED);
	if (seq == done)
		return FALSE;

	if (g_cmd_type == PD5_TCMD_DOCK_STARBASE || g_cmd_type == PD5_TCMD_ORBIT_WORLD
			|| g_cmd_type == PD5_TCMD_START_SKIRMISH)
	{
		*outCmd = g_cmd_type;
		*outA1 = g_cmd_a1;
		*outA2 = g_cmd_a2;
		*outA3 = g_cmd_a3;
		pd5_test_complete_command ();
		return TRUE;
	}
	return FALSE;
}

BOOLEAN
pd5_test_poll_lander_cmd (int *outAction, int *outScanType)
{
	int seq, done;
	if (!pd5_test_is_enabled ())
		return FALSE;

	seq = __atomic_load_n (&g_cmd_seq, __ATOMIC_ACQUIRE);
	done = __atomic_load_n (&g_cmd_done, __ATOMIC_RELAXED);
	if (seq == done)
		return FALSE;

	if (g_cmd_type == PD5_TCMD_LANDER_ACTION)
	{
		*outAction = g_cmd_a1;
		*outScanType = g_cmd_a2;
		pd5_test_complete_command ();
		return TRUE;
	}
	return FALSE;
}

BOOLEAN
pd5_test_poll_comm_choose (int *outIdx, char *outSubstr, int maxLen)
{
	int seq, done;
	if (!pd5_test_is_enabled ())
		return FALSE;

	seq = __atomic_load_n (&g_cmd_seq, __ATOMIC_ACQUIRE);
	done = __atomic_load_n (&g_cmd_done, __ATOMIC_RELAXED);
	if (seq == done)
		return FALSE;

	if (g_cmd_type == PD5_TCMD_CHOOSE_RESPONSE)
	{
		*outIdx = g_cmd_a1;
		if (outSubstr && maxLen > 0)
		{
			strncpy (outSubstr, g_cmd_str, (size_t)(maxLen - 1));
			outSubstr[maxLen - 1] = '\0';
		}
		pd5_test_complete_command ();
		return TRUE;
	}
	return FALSE;
}

BOOLEAN
pd5_test_poll_interlude (int *outNum)
{
	int seq, done;
	if (!pd5_test_is_enabled ())
		return FALSE;

	seq = __atomic_load_n (&g_cmd_seq, __ATOMIC_ACQUIRE);
	done = __atomic_load_n (&g_cmd_done, __ATOMIC_RELAXED);
	if (seq == done)
		return FALSE;

	if (g_cmd_type == PD5_TCMD_PLAY_INTERLUDE)
	{
		*outNum = g_cmd_a1;
		pd5_test_complete_command ();
		return TRUE;
	}
	return FALSE;
}

/* ==================== Exported Emscripten C API ==================== */

PD5_EXPORT const char *
pd5_test_get_state_json (void)
{
	int idx = __atomic_load_n (&g_json_active, __ATOMIC_ACQUIRE);
	if (g_json_buf[idx][0] == '\0')
		return "{\"enabled\":false,\"tick\":0}";
	return g_json_buf[idx];
}

PD5_EXPORT int
pd5_test_exec (int cmd, int a1, int a2, int a3, const char *strArg)
{
	int nextSeq;
	if (!pd5_test_is_enabled ())
		return -1;

	g_cmd_type = cmd;
	g_cmd_a1 = a1;
	g_cmd_a2 = a2;
	g_cmd_a3 = a3;
	if (strArg)
	{
		strncpy (g_cmd_str, strArg, sizeof (g_cmd_str) - 1);
		g_cmd_str[sizeof (g_cmd_str) - 1] = '\0';
	}
	else
	{
		g_cmd_str[0] = '\0';
	}

	nextSeq = __atomic_load_n (&g_cmd_seq, __ATOMIC_RELAXED) + 1;
	__atomic_store_n (&g_cmd_seq, nextSeq, __ATOMIC_RELEASE);
	return nextSeq;
}
