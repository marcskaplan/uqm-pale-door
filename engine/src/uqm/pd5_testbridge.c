/* Beyond the Pale Door 5.0: Test-Only Automation & Inspection Bridge.
 * Strictly gated behind cheat.autotest=1 (URL ?autotest=1). */

#include "pd5_testbridge.h"

#include "build.h"
#include "controls.h"
#include "encount.h"
#include "gamestr.h"
#include "gendef.h"
#include "globdata.h"
#include "hyper.h"
#include "save.h"
#include "shipcont.h"
#include "sis.h"
#include "pd8_modules.h"
#include "pd9_wonders.h"
#include "pd10_music.h"
#include "pd15_world_depth.h"
#include "pd21_barter.h"
#include "pd22_living_drydock.h"
#include "starmap.h"
#include "planets/lander.h"
#include "planets/planets.h"
#include "libs/reslib.h"
#include "libs/log.h"
#include "libs/math/random.h"

#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifdef __EMSCRIPTEN__
#include <emscripten/emscripten.h>
#define PD5_EXPORT EMSCRIPTEN_KEEPALIVE
#else
#define PD5_EXPORT
#endif

extern Color RaceColor (COUNT index);

static int g_enabled = -1;
static unsigned int g_tick = 0;

/* Double-buffered JSON telemetry snapshot (lock-free read from JS thread) */
static char g_json_buf[2][6144];
static int g_json_active = 0;

/* Always-on read-only live navigation snapshot for Web Star Atlas sync (v0.22) */
static char g_nav_json_buf[2][8192];
static int g_nav_json_active = 0;
static unsigned int g_nav_tick = 0;
static unsigned int g_nav_frame_div = 0;

/* Live StarMap & Long-Range Scanner state (updated from pstarmap.c) */
static BOOLEAN g_in_starmap = FALSE;
static int g_starmap_zoom = 0;
static int g_starmap_mode = 0;
static BOOLEAN g_starmap_declutter = TRUE;
static BOOLEAN g_starmap_lrs_open = FALSE;
static int g_starmap_lrs_star_idx = -1;
static int g_starmap_cursor_x = 0;
static int g_starmap_cursor_y = 0;
static BOOLEAN g_starmap_dirty = FALSE;

/* Always-on safe player nav command mailbox (Autopilot plot / Star pin only) */
enum {
	PD12_NCMD_NONE = 0,
	PD12_NCMD_SET_AUTOPILOT = 1,
	PD12_NCMD_TOGGLE_MARKER = 2,
};
static int g_nav_cmd_seq = 0;
static int g_nav_cmd_done = 0;
static int g_nav_cmd_type = PD12_NCMD_NONE;
static int g_nav_cmd_a1 = 0;
static int g_nav_cmd_a2 = 0;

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
static BOOLEAN g_in_requiem_modal = FALSE;
static int g_loaded_plot_idx = -1;
static int g_active_interlude = 0;
static int g_last_interlude = 0;
static int g_comm_race = -1;
static int g_comm_num_resp = 0;
static char g_comm_resps[14][160];
static int g_last_save_ok = -1;
static int g_last_load_ok = -1;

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
	if (g_comm_num_resp > 14)
		g_comm_num_resp = 14;
	for (i = 0; i < g_comm_num_resp; ++i)
	{
		const char *s = (responseTexts && responseTexts[i]) ? responseTexts[i] : "";
		strncpy (g_comm_resps[i], s, sizeof (g_comm_resps[i]) - 1);
		g_comm_resps[i][sizeof (g_comm_resps[i]) - 1] = '\0';
	}
}

void
pd12_set_starmap_state (BOOLEAN inStarMap, int zoom, int mode,
		BOOLEAN declutter, BOOLEAN lrsOpen, int lrsStarIdx,
		int cursorX, int cursorY)
{
	g_in_starmap = inStarMap;
	g_starmap_zoom = zoom;
	g_starmap_mode = mode;
	g_starmap_declutter = declutter;
	g_starmap_lrs_open = lrsOpen;
	g_starmap_lrs_star_idx = lrsStarIdx;
	g_starmap_cursor_x = cursorX;
	g_starmap_cursor_y = cursorY;
}

BOOLEAN
pd12_consume_starmap_dirty (void)
{
	if (!g_starmap_dirty)
		return FALSE;
	g_starmap_dirty = FALSE;
	return TRUE;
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
		else if (c == 0xC2 && p[0] == 0xB7)
		{
			++p;
			dst[(*pos)++] = '.';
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
	int knownSphereCount = 0;
	int doneSeq = __atomic_load_n (&g_cmd_done, __ATOMIC_RELAXED);
	UNICODE starName[64] = "";
	const char *planetTypeName = "";

	{
		HFLEETINFO hFl, hNextFl;
		for (hFl = GetHeadLink (&GLOBAL (avail_race_q)); hFl; hFl = hNextFl)
		{
			FLEET_INFO *fp = LockFleetInfo (&GLOBAL (avail_race_q), hFl);
			hNextFl = _GetSuccLink (fp);
			if (fp->known_strength > 0)
				++knownSphereCount;
			UnlockFleetInfo (&GLOBAL (avail_race_q), hFl);
		}
	}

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
			int wkind = PD9_GetWonderPlanetType (CurStarDescPtr,
					pSolarSysState->pOrbitalDesc);
			if (wkind == PD9_WONDER_DIAMOND)
				planetTypeName = "Prism-Diamond World";
			else if (wkind == PD9_WONDER_BLACK)
				planetTypeName = "Obsidian Black World";
			else
			{
				BYTE pt = pSolarSysState->pOrbitalDesc->data_index & ~PLANET_SHIELDED;
				if (pt < FIRST_GAS_GIANT)
					planetTypeName = GAME_STRING (SCAN_STRING_BASE + 4 + pt);
				else if (pt < NUMBER_OF_PLANET_TYPES)
					planetTypeName = GAME_STRING (SCAN_STRING_BASE + 4 + 2 + pt);
			}
		}
	}

	int deviceCount = 0;
	BOOLEAN hasSignetDevice = FALSE;
	BOOLEAN hasBlueprintDevice = FALSE;
	BOOLEAN hasTaaloDevice = FALSE;
	{
		BYTE devMap[NUM_DEVICES];
		SIZE nDevs = InventoryDevices (devMap, NUM_DEVICES);
		SIZE di;
		deviceCount = (int)nDevs;
		for (di = 0; di < nDevs; ++di)
		{
			if (devMap[di] == DESTRUCT_CODE_DEVICE)
				hasSignetDevice = TRUE;
			else if (devMap[di] == DATA_PLATE_2_DEVICE)
				hasBlueprintDevice = TRUE;
			else if (devMap[di] == DATA_PLATE_1_DEVICE)
				hasTaaloDevice = TRUE;
		}
	}

	pos += (size_t)snprintf (buf + pos, cap - pos,
			"{\"enabled\":true,\"tick\":%u,\"cmdDone\":%d,\"activity\":%d,"
			"\"inHyperspace\":%s,\"inQuasiSpace\":%s,\"inUnderSpace\":%s,"
			"\"inStarbase\":%s,\"inIpFlight\":%s,\"inOrbit\":%s,\"inLander\":%s,"
			"\"inEncounter\":%s,\"inBattle\":%s,\"inComm\":%s,\"inCargo\":%s,"
			"\"inStarMap\":%s,\"starmapZoom\":%d,\"starmapMode\":%d,"
			"\"starmapDeclutter\":%s,\"starmapLrsOpen\":%s,\"starmapLrsStarIdx\":%d,"
			"\"autopilotX\":%d,\"autopilotY\":%d,"
			"\"inBlueprintViewer\":%s,\"inBarterScreen\":%s,\"inPriceLedger\":%s,\"inRumorMarket\":%s,\"inDrydockScreen\":%s,\"inDistressModal\":%s,\"deviceCount\":%d,"
			"\"hasSignetDevice\":%s,\"hasBlueprintDevice\":%s,\"hasTaaloDevice\":%s,"
			"\"activeInterlude\":%d,\"lastInterlude\":%d,\"interludesSeen\":%u,"
			"\"silenceCount\":%d,\"echoLevel\":%d,\"jammerDecoded\":%s,"
			"\"isStealthHull\":%s,\"krellRelic\":%s,\"laleelRelicShown\":%s,"
			"\"mirrorCalmTalk\":%s,\"orzDoubleCamper\":%s,\"detectiveSynthesis\":%s,"
			"\"mirrorClues\":%d,\"mirrorAllied\":%s,\"taaloMet\":%s,"
			"\"taaloUrquanHealed\":%s,\"precursorMet\":%s,"
			"\"endingChoice\":%d,\"unlockedEndingsMask\":%d,\"clockSynced\":%s,"
			"\"staticStarsVisited\":%d,\"inStaticStar\":%s,"
			"\"totalHullModules\":%d,\"krellTechCount\":%d,\"unlockedHullModules\":%d,\"musicRotations\":%d,"
			"\"musicSwitchPaused\":%s,\"astrolabeLevel\":%d,"
			"\"knownSphereCount\":%d,"
			"\"rainbowFound\":%d,\"diamondFound\":%d,\"diamondSold\":%d,"
			"\"blackFound\":%d,\"blackSold\":%d,\"hintTier\":%d,\"melnormeCredits\":%u,"
			"\"activeChassis\":%d,\"unlockedChassisCount\":%d,\"pd9Flags\":%u,"
			"\"plotIdx\":%d,\"loadedPlotIdx\":%d,\"starX\":%d,\"starY\":%d,\"planetCount\":%d,"
			"\"plotPlanet\":%d,\"plotMoon\":%d,\"shieldedCount\":%d,"
			"\"fuel\":%u,\"fuelCap\":%u,\"ru\":%u,\"crew\":%u,"
			"\"totalMass\":%u,\"bioMass\":%u,\"landerBio\":%u,\"landerMineral\":%u,"
			"\"hasRefinery\":%s,\"dynamoCount\":%d,"
			"\"amBombCount\":%d,\"pd5Flags\":%u,\"pd8Flags\":%u,\"commRace\":%d,"
			"\"damagedSlotMask\":%u,\"damagedSlotCount\":%d,"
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
			g_in_starmap ? "true" : "false",
			g_starmap_zoom, g_starmap_mode,
			g_starmap_declutter ? "true" : "false",
			g_starmap_lrs_open ? "true" : "false",
			g_starmap_lrs_star_idx,
			(GLOBAL (autopilot.x) == ~0) ? -1 : (int)GLOBAL (autopilot.x),
			(GLOBAL (autopilot.y) == ~0) ? -1 : (int)GLOBAL (autopilot.y),
			PD9_IsInBlueprintViewer () ? "true" : "false",
			PD21_IsInBarterScreen () ? "true" : "false",
			PD21_IsInPriceLedger () ? "true" : "false",
			PD15_IsInRumorMarket () ? "true" : "false",
			PD22_IsInDrydockScreen () ? "true" : "false",
			PD22_IsInDistressModal () ? "true" : "false",
			deviceCount,
			hasSignetDevice ? "true" : "false",
			hasBlueprintDevice ? "true" : "false",
			hasTaaloDevice ? "true" : "false",
			g_active_interlude, g_last_interlude,
			(unsigned)((GET_GAME_STATE (RESERVED) & PD5_INTERLUDES_MASK) >> PD5_INTERLUDES_SHIFT),
			PD5_GetSilenceCount (),
			PD5_GetEchoLevel (),
			PD5_HAS (PD5_JAMMER_DECODED) ? "true" : "false",
			PD8_IsStealthHull () ? "true" : "false",
			PD8_HAS (PD8_KRELL_RELIC) ? "true" : "false",
			PD8_HAS (PD8_LALEEL_RELIC_SHOWN) ? "true" : "false",
			PD8_HAS (PD8_MIRROR_CALM_TALK) ? "true" : "false",
			PD8_HAS (PD8_ORZ_DOUBLE_CAMPER) ? "true" : "false",
			PD8_HAS (PD8_DETECTIVE_SYNTHESIS) ? "true" : "false",
			PD11_GetMirrorClueCount (),
			PD8_HAS (PD11_MIRROR_ALLIED) ? "true" : "false",
			PD8_HAS (PD11_TAALO_MET) ? "true" : "false",
			PD8_HAS (PD11_TAALO_URQUAN_HEALED) ? "true" : "false",
			PD8_HAS (PD11_PRECURSOR_MET) ? "true" : "false",
			PD8_GetEndingChoice (),
			PD12_GetUnlockedEndingsMask (),
			GET_GAME_STATE (STARBASE_AVAILABLE) ? "true" : "false",
			PD8_GetStaticVisitedCount (),
			(CurStarDescPtr && PD5_IsStarDimmedBySilence (CurStarDescPtr)) ? "true" : "false",
			PD8_GetTotalHullModules (),
			PD8_GetUnlockedKrellTechCount (),
			PD8_GetUnlockedHullModuleCount (),
			PD10_GetMusicRotationCount (),
			PD10_IsMusicPausedForSwitch () ? "true" : "false",
			PD8_GetAstrolabeLevel (),
			knownSphereCount,
			PD9_GetRainbowFoundCount (),
			PD9_GetDiamondFoundCount (),
			PD9_GetDiamondSoldCount (),
			PD9_GetBlackFoundCount (),
			PD9_GetBlackSoldCount (),
			PD9_GetHintTier (),
			(unsigned)MAKE_WORD (GET_GAME_STATE (MELNORME_CREDIT0), GET_GAME_STATE (MELNORME_CREDIT1)),
			PD9_GetActiveChassis (),
			PD9_GetUnlockedChassisCount (),
			(unsigned)GET_GAME_STATE (PD9_FLAGS),
			plotIdx, g_loaded_plot_idx, starX, starY, numPlanets,
			plotPlanet, plotMoon, shieldedCount,
			(unsigned)GLOBAL_SIS (FuelOnBoard),
			(unsigned)GetFuelTankCapacity (),
			(unsigned)GLOBAL_SIS (ResUnits),
			(unsigned)GLOBAL_SIS (CrewEnlisted),
			(unsigned)GLOBAL_SIS (TotalElementMass),
			(unsigned)GLOBAL_SIS (TotalBioMass),
			landerBio, landerMineral,
			(dynamoCount > 0 || shivaCount > 0
					|| CountSISPieces (PD8_UTIL_AMBER_CORE) > 0
					|| CountSISPieces (PD8_UTIL_ORE_COMPRESS) > 0) ? "true" : "false",
			dynamoCount, amBombCount,
			(unsigned)GET_GAME_STATE (RESERVED),
			(unsigned)GET_GAME_STATE (PD8_FLAGS),
			g_comm_race,
			(unsigned)PD16_GET_DAMAGED_SLOTS (),
			PD16_GetDamagedSlotCount (),
			(int)GLOBAL_SIS (ModuleSlots[15]),
			(int)GLOBAL_SIS (ModuleSlots[14]),
			(int)GLOBAL_SIS (ModuleSlots[13]),
			(int)GLOBAL_SIS (ModuleSlots[0]));

	for (i = 0; i < NUM_ELEMENT_CATEGORIES && pos + 16 < cap; ++i)
		pos += (size_t)snprintf (buf + pos, cap - pos, "%s%u",
				i ? "," : "", (unsigned)GLOBAL_SIS (ElementAmounts[i]));

	pos += (size_t)snprintf (buf + pos, cap - pos, "],\"activeChassisName\":");
	append_json_escaped (buf, cap, &pos,
			PD9_GetChassisInfo (PD9_GetActiveChassis ())->name);

	pos += (size_t)snprintf (buf + pos, cap - pos, ",\"shipName\":");
	append_json_escaped (buf, cap, &pos, GLOBAL_SIS (ShipName));

	{
		UNICODE hudDate[32] = "";
		DateToString (hudDate, sizeof hudDate,
				GLOBAL (GameClock.month_index),
				GLOBAL (GameClock.day_index),
				GLOBAL (GameClock.year_index));
		pos += (size_t)snprintf (buf + pos, cap - pos, ",\"hudDateStr\":");
		append_json_escaped (buf, cap, &pos, hudDate);
	}

	pos += (size_t)snprintf (buf + pos, cap - pos, ",\"musicTrackKey\":");
	append_json_escaped (buf, cap, &pos, PD10_GetCurrentMusicKey ());

	pos += (size_t)snprintf (buf + pos, cap - pos, ",\"starName\":");
	append_json_escaped (buf, cap, &pos, starName);

	pos += (size_t)snprintf (buf + pos, cap - pos, ",\"planetTypeName\":");
	append_json_escaped (buf, cap, &pos, planetTypeName);

	pos += (size_t)snprintf (buf + pos, cap - pos, ",\"lastSISMessage\":");
	append_json_escaped (buf, cap, &pos, g_last_sis_msg);

	pos += (size_t)snprintf (buf + pos, cap - pos, ",\"lastStatusMessage\":");
	append_json_escaped (buf, cap, &pos, g_last_status_msg);

	pos += (size_t)snprintf (buf + pos, cap - pos, ",\"lastEchoReaction\":");
	append_json_escaped (buf, cap, &pos, PD5_GetLastEchoReaction ());

	pos += (size_t)snprintf (buf + pos, cap - pos, ",\"lastPhantomHail\":");
	append_json_escaped (buf, cap, &pos, PD8_GetLastPhantomHail ());

	pos += (size_t)snprintf (buf + pos, cap - pos, ",\"lastVoiceClip\":");
	append_json_escaped (buf, cap, &pos, g_last_voice_clip);

	pos += (size_t)snprintf (buf + pos, cap - pos, ",\"lastReportText\":");
	append_json_escaped (buf, cap, &pos, g_last_report_text);

	pos += (size_t)snprintf (buf + pos, cap - pos,
			",\"inRequiemModal\":%s,\"requiemsRecorded\":%d,\"requiemsDelivered\":%d,"
			"\"strippedStars\":%d,\"chorusResonance\":%s,\"silenceTier\":%d,\"riftStrain\":%d,"
			"\"eldersChoice\":%d,\"mirrorWingmanCount\":%d,\"arilouEscortCount\":%d,"
			"\"pd16Flags\":%u,\"hollowedOutcome\":%d,\"keshOutcome\":%d,\"trailsPaid\":%d,"
			"\"vaelorrChord\":%d,\"vaelorrRefl\":%d,\"korrathReunion\":%s,\"tallyBeacon\":%s,"
			"\"echoHunterSeen\":%s,\"lastSilenceAlert\":",
			g_in_requiem_modal ? "true" : "false",
			PD13_GetRequiemsRecorded (),
			PD13_GetRequiemsDelivered (),
			PD13_GetStrippedStarsCount (),
			PD13_HasChorusResonance () ? "true" : "false",
			PD13_GetSilenceTier (),
			PD13_GetRiftStrain (),
			PD13_GetEldersChoice (),
			(int)CountEscortShips (HUMAN_SHIP),
			(int)CountEscortShips (ARILOU_SHIP),
			(unsigned)GET_GAME_STATE (PD16_FLAGS),
			PD16_GET_FIELD (PD16_HOLLOWED_SHIFT, PD16_HOLLOWED_MASK),
			PD16_GET_FIELD (PD16_KESH_SHIFT, PD16_KESH_MASK),
			PD16_GetTrailsPaidCount (),
			PD16_GET_FIELD (PD16_VAELORR_CHORD_SHIFT, PD16_VAELORR_CHORD_MASK),
			PD16_GET_FIELD (PD16_VAELORR_REFL_SHIFT, PD16_VAELORR_REFL_MASK),
			PD16_HAS (PD16_KORRATH_REUNION) ? "true" : "false",
			PD16_HAS (PD16_TALLY_BEACON) ? "true" : "false",
			PD16_HAS (PD16_ECHO_HUNTER_SEEN) ? "true" : "false");
	append_json_escaped (buf, cap, &pos, PD13_GetLastSilenceAlert ());

	pos += (size_t)snprintf (buf + pos, cap - pos,
			",\"loreTrailsFound\":%d,\"poisFound\":%d,\"gossipHeard\":%d,\"rumorsHeard\":%d,"
			"\"knowledgeMask\":%u,\"leadCount\":%d,\"pd15SiteMaskLo\":%u,\"pd15SiteMaskHi\":%u,"
			"\"pd15GossipMaskLo\":%u,\"pd15GossipMaskHi\":%u,"
			"\"pd15RumorMask\":%u,\"pd15ReactMask\":%u,\"lastSaveOk\":%d,\"lastLoadOk\":%d,"
			"\"voidGlass\":%d,\"sporeAmber\":%d,\"bellBronze\":%d,\"latticeFilament\":%d,\"hullPatchKits\":%d,\"lanternRelays\":%d,"
			"\"relitCount\":%d,\"distressRescued\":%d,\"coalitionCount\":%d,\"coalitionMask\":%u,"
			"\"factionTechMask\":%u,\"factionTechCount\":%d,\"lastMirrorBark\":",
			PD15_GetLoreTrailsFound (),
			PD15_GetPoisFound (),
			PD15_GetGossipHeardCount (),
			PD15_GetRumorsHeardCount (),
			PD15_GetKnowledgeMask (),
			PD15_GetStarLeadCount (),
			(unsigned)PD15_GetSiteMaskLo (),
			(unsigned)PD15_GetSiteMaskHi (),
			(unsigned)PD15_GetGossipMaskLo (),
			(unsigned)PD15_GetGossipMaskHi (),
			(unsigned)PD15_GetRumorMask (),
			(unsigned)PD15_GetReactMask (),
			g_last_save_ok,
			g_last_load_ok,
			PD21_GetCommodity (PD21_COM_VOID_GLASS),
			PD21_GetCommodity (PD21_COM_SPORE_AMBER),
			PD21_GetCommodity (PD21_COM_BELL_BRONZE),
			PD21_GetCommodity (PD21_COM_LATTICE_FILAMENT),
			PD21_GetCommodity (PD21_COM_HULL_PATCH),
			PD21_GetCommodity (PD21_COM_LANTERN_RELAY),
			PD22_GetRelayRelitCount (),
			PD22_GetDistressRescuedCount (),
			PD22_GetCoalitionAllyCount (),
			PD22_GetCoalitionAllyMask (),
			(unsigned)PD21_GetEffectiveFactionTechMask (),
			PD21_GetUnlockedFactionTechCount ());
	append_json_escaped (buf, cap, &pos, PD13_GetLastMirrorBark ());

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

static void
refresh_nav_json_snapshot (void)
{
	int nextIdx = 1 - __atomic_load_n (&g_nav_json_active, __ATOMIC_RELAXED);
	char *buf = g_nav_json_buf[nextIdx];
	size_t cap = sizeof (g_nav_json_buf[0]);
	size_t pos = 0;
	int act = LOBYTE (GLOBAL (CurrentActivity));
	BOOLEAN campaignActive = (act == IN_HYPERSPACE || act == IN_INTERPLANETARY
			|| act == IN_ENCOUNTER || act == IN_LAST_BATTLE)
			&& GLOBAL_SIS (ShipName)[0] != '\0';
	int i;

	if (!campaignActive)
	{
		snprintf (buf, cap, "{\"active\":false,\"navTick\":%u}", ++g_nav_tick);
		__atomic_store_n (&g_nav_json_active, nextIdx, __ATOMIC_RELEASE);
		return;
	}

	int shipX, shipY;
	int curStarIdx = -1;
	UNICODE curStarName[64] = "";
	const char *realm = "hyperspace";
	int astrolabeLvl = PD8_GetAstrolabeLevel ();
	int scannerRange = (astrolabeLvl >= 2) ? PD9_ASTROLABE_SCAN_RANGE
			: (astrolabeLvl == 1 ? 1800 : 1200);
	const PD9ChassisInfo *chInfo = PD9_GetChassisInfo (PD9_GetActiveChassis ());
	int navDoneSeq = __atomic_load_n (&g_nav_cmd_done, __ATOMIC_RELAXED);
	UNICODE hudDate[32] = "";

	if (!inHQSpace () && CurStarDescPtr)
	{
		shipX = (int)CurStarDescPtr->star_pt.x;
		shipY = (int)CurStarDescPtr->star_pt.y;
		if (CurStarDescPtr >= &star_array[0]
				&& CurStarDescPtr < &star_array[NUM_SOLAR_SYSTEMS])
			curStarIdx = (int)(CurStarDescPtr - &star_array[0]);
		GetClusterName (CurStarDescPtr, curStarName);
		realm = g_in_starbase ? "starbase" : "system";
	}
	else
	{
		shipX = LOGX_TO_UNIVERSE (GLOBAL_SIS (log_x));
		shipY = LOGY_TO_UNIVERSE (GLOBAL_SIS (log_y));
		if (inUnderSpace ())
			realm = "underspace";
		else if (inQuasiSpace ())
			realm = "quasispace";
		else
			realm = "hyperspace";
	}

	DateToString (hudDate, sizeof hudDate,
			GLOBAL (GameClock.month_index),
			GLOBAL (GameClock.day_index),
			GLOBAL (GameClock.year_index));

	pos += (size_t)snprintf (buf + pos, cap - pos,
			"{\"active\":true,\"navTick\":%u,\"navCmdDone\":%d,"
			"\"shipX\":%d,\"shipY\":%d,\"curStarIdx\":%d,"
			"\"autopilotX\":%d,\"autopilotY\":%d,"
			"\"fuel\":%u,\"fuelCap\":%u,\"fuelBurnPct\":%d,"
			"\"ru\":%u,\"credits\":%u,"
			"\"astrolabeLevel\":%d,\"scannerRange\":%d,"
			"\"echoLevel\":%d,\"silenceCount\":%d,"
			"\"activeChassis\":%d,\"knownPortals\":%u,"
			"\"rainbowMask\":%u,\"diamondMask\":%u,\"blackMask\":%u,\"hintTier\":%d,"
			"\"inStarMap\":%s,\"starmapZoom\":%d,\"starmapMode\":%d,"
			"\"starmapDeclutter\":%s,\"starmapLrsOpen\":%s,\"starmapLrsStarIdx\":%d,"
			"\"starmapCursorX\":%d,\"starmapCursorY\":%d,\"realm\":",
			++g_nav_tick, navDoneSeq,
			shipX, shipY, curStarIdx,
			(GLOBAL (autopilot.x) == ~0) ? -1 : (int)GLOBAL (autopilot.x),
			(GLOBAL (autopilot.y) == ~0) ? -1 : (int)GLOBAL (autopilot.y),
			(unsigned)GLOBAL_SIS (FuelOnBoard),
			(unsigned)GetFuelTankCapacity (),
			chInfo ? chInfo->fuelBurnPct : 100,
			(unsigned)GLOBAL_SIS (ResUnits),
			(unsigned)MAKE_WORD (GET_GAME_STATE (MELNORME_CREDIT0),
					GET_GAME_STATE (MELNORME_CREDIT1)),
			astrolabeLvl, scannerRange,
			PD5_GetEchoLevel (), PD5_GetSilenceCount (),
			PD9_GetActiveChassis (),
			(unsigned)GET_GAME_STATE (KNOW_QS_PORTAL),
			(unsigned)MAKE_WORD (GET_GAME_STATE (RAINBOW_WORLD0),
					GET_GAME_STATE (RAINBOW_WORLD1)),
			(unsigned)(GET_GAME_STATE (PD9_FLAGS) & 0xFFu),
			(unsigned)((GET_GAME_STATE (PD9_FLAGS) >> 8) & 0xFFu),
			PD9_GetHintTier (),
			g_in_starmap ? "true" : "false",
			g_starmap_zoom, g_starmap_mode,
			g_starmap_declutter ? "true" : "false",
			g_starmap_lrs_open ? "true" : "false",
			g_starmap_lrs_star_idx,
			g_starmap_cursor_x, g_starmap_cursor_y);
	append_json_escaped (buf, cap, &pos, realm);

	pos += (size_t)snprintf (buf + pos, cap - pos, ",\"shipName\":");
	append_json_escaped (buf, cap, &pos, GLOBAL_SIS (ShipName));

	pos += (size_t)snprintf (buf + pos, cap - pos, ",\"chassisName\":");
	append_json_escaped (buf, cap, &pos, chInfo ? chInfo->name : "Vindicator-Class");

	pos += (size_t)snprintf (buf + pos, cap - pos, ",\"hudDateStr\":");
	append_json_escaped (buf, cap, &pos, hudDate);

	pos += (size_t)snprintf (buf + pos, cap - pos, ",\"curStarName\":");
	append_json_escaped (buf, cap, &pos, curStarName);

	/* Pale Drift v0.23: Live Expedition HUD (#8) & Shareable Voyage Card (#9) telemetry */
	{
		int alliesCount = 0;
		if (CheckAlliance (UTWIG_SHIP) == GOOD_GUY) ++alliesCount;
		if (CheckAlliance (SUPOX_SHIP) == GOOD_GUY) ++alliesCount;
		if (PD5_HAS (PD5_ABYSSAL_SIPHON) || CheckAlliance (SYREEN_SHIP) == GOOD_GUY) ++alliesCount;
		if (CheckAlliance (ORZ_SHIP) == GOOD_GUY || PD8_HAS (PD8_ORZ_DOUBLE_CAMPER)) ++alliesCount;
		if (CheckAlliance (SPATHI_SHIP) == GOOD_GUY) ++alliesCount;
		if (CheckAlliance (CHMMR_SHIP) == GOOD_GUY) ++alliesCount;
		if (PD8_HAS (PD11_TAALO_URQUAN_HEALED)) ++alliesCount;

		pos += (size_t)snprintf (buf + pos, cap - pos,
				",\"silenceTier\":%d,\"riftStrain\":%d,"
				"\"requiemsRecorded\":%d,\"requiemsDelivered\":%d,"
				"\"strippedStars\":%d,\"chorusResonance\":%s,"
				"\"starRelit\":%s,\"penitentSnuck\":%s,"
				"\"mycelidFreed\":%s,\"mycelidRescueMethod\":%d,\"mycelidFreedMethod\":%d,"
				"\"eldersChoice\":%d,\"mirrorClues\":%d,\"mirrorCluesMask\":%d,"
				"\"mirrorAllied\":%s,\"taaloMet\":%s,"
				"\"taaloUrquanHealed\":%s,\"precursorMet\":%s,"
				"\"laleelRelicShown\":%s,\"jammerDecoded\":%s,"
				"\"unlockedEndingsMask\":%d,\"endingChoice\":%d,"
				"\"tethersBroken\":%d,\"alliesCount\":%d,"
				"\"wondersFound\":%d,\"krellTechCount\":%d,"
				"\"unlockedChassisCount\":%d,\"activeInterlude\":%d,"
				"\"pd16Flags\":%u,\"hollowedOutcome\":%d,\"keshOutcome\":%d,"
				"\"trailsPaid\":%d,\"loreTrailsFound\":%d,\"poisFound\":%d,"
				"\"vaelorrChord\":%d,\"korrathReunion\":%s,\"tallyBeacon\":%s,"
				"\"echoHunterSeen\":%s,\"lastSilenceAlert\":",
				PD13_GetSilenceTier (), PD13_GetRiftStrain (),
				PD13_GetRequiemsRecorded (), PD13_GetRequiemsDelivered (),
				PD13_GetStrippedStarsCount (),
				PD13_HasChorusResonance () ? "true" : "false",
				PD14_WasStarRelit () ? "true" : "false",
				PD14_HAS (PD14_PENITENT_SNEAK) ? "true" : "false",
				PD14_IsMycelidFreed () ? "true" : "false",
				PD14_GetMycelidRescueMethod (),
				PD14_GetMycelidFreedMethod (),
				PD13_GetEldersChoice (), PD11_GetMirrorClueCount (),
				PD14_GetMirrorCluesMask (),
				PD8_HAS (PD11_MIRROR_ALLIED) ? "true" : "false",
				PD8_HAS (PD11_TAALO_MET) ? "true" : "false",
				PD8_HAS (PD11_TAALO_URQUAN_HEALED) ? "true" : "false",
				PD8_HAS (PD11_PRECURSOR_MET) ? "true" : "false",
				PD8_HAS (PD8_LALEEL_RELIC_SHOWN) ? "true" : "false",
				PD5_HAS (PD5_JAMMER_DECODED) ? "true" : "false",
				PD12_GetUnlockedEndingsMask (), PD8_GetEndingChoice (),
				(int)PD5_TETHERS_COUNT (), alliesCount,
				PD9_GetRainbowFoundCount () + PD9_GetDiamondFoundCount () + PD9_GetBlackFoundCount (),
				PD8_GetUnlockedKrellTechCount (), PD9_GetUnlockedChassisCount (),
				g_active_interlude,
				(unsigned)GET_GAME_STATE (PD16_FLAGS),
				PD16_GET_FIELD (PD16_HOLLOWED_SHIFT, PD16_HOLLOWED_MASK),
				PD16_GET_FIELD (PD16_KESH_SHIFT, PD16_KESH_MASK),
				PD16_GetTrailsPaidCount (),
				PD15_GetLoreTrailsFound (),
				PD15_GetPoisFound (),
				PD16_GET_FIELD (PD16_VAELORR_CHORD_SHIFT, PD16_VAELORR_CHORD_MASK),
				PD16_HAS (PD16_KORRATH_REUNION) ? "true" : "false",
				PD16_HAS (PD16_TALLY_BEACON) ? "true" : "false",
				PD16_HAS (PD16_ECHO_HUNTER_SEEN) ? "true" : "false");
		append_json_escaped (buf, cap, &pos, PD13_GetLastSilenceAlert ());

		pos += (size_t)snprintf (buf + pos, cap - pos, ",\"lastStillnessVoice\":");
		append_json_escaped (buf, cap, &pos, PD14_GetLastStillnessVoice ());

		{
			char reqList[192] = "";
			PD14_GetRequiemWorldNames (reqList, sizeof reqList, 6);
			pos += (size_t)snprintf (buf + pos, cap - pos, ",\"requiemWorlds\":");
			append_json_escaped (buf, cap, &pos, reqList);
		}

		pos += (size_t)snprintf (buf + pos, cap - pos,
				",\"knowledgeMask\":%u,\"factionTechMask\":%u,\"coalitionMask\":%u,"
				"\"coalitionCount\":%d,\"relitCount\":%d,\"distressRescued\":%d,"
				"\"commodities\":[%d,%d,%d,%d,%d,%d],"
				"\"cargo\":[%u,%u,%u,%u,%u,%u,%u,%u]",
				PD15_GetKnowledgeMask (),
				(unsigned)PD21_GetEffectiveFactionTechMask (),
				PD22_GetCoalitionAllyMask (),
				PD22_GetCoalitionAllyCount (),
				PD22_GetRelayRelitCount (),
				PD22_GetDistressRescuedCount (),
				PD21_GetCommodity (PD21_COM_VOID_GLASS),
				PD21_GetCommodity (PD21_COM_SPORE_AMBER),
				PD21_GetCommodity (PD21_COM_BELL_BRONZE),
				PD21_GetCommodity (PD21_COM_LATTICE_FILAMENT),
				PD21_GetCommodity (PD21_COM_HULL_PATCH),
				PD21_GetCommodity (PD21_COM_LANTERN_RELAY),
				(unsigned)GLOBAL_SIS (ElementAmounts[0]), (unsigned)GLOBAL_SIS (ElementAmounts[1]),
				(unsigned)GLOBAL_SIS (ElementAmounts[2]), (unsigned)GLOBAL_SIS (ElementAmounts[3]),
				(unsigned)GLOBAL_SIS (ElementAmounts[4]), (unsigned)GLOBAL_SIS (ElementAmounts[5]),
				(unsigned)GLOBAL_SIS (ElementAmounts[6]), (unsigned)GLOBAL_SIS (ElementAmounts[7]));
	}

	/* Visited star indices */
	pos += (size_t)snprintf (buf + pos, cap - pos, ",\"visited\":[");
	{
		int count = 0;
		for (i = 0; i < NUM_SOLAR_SYSTEMS && pos + 8 < cap - 1600; ++i)
		{
			if (isStarMarked (i, "VISITED"))
			{
				pos += (size_t)snprintf (buf + pos, cap - pos, "%s%d",
						count ? "," : "", i);
				++count;
			}
		}
	}

	/* Player-pinned star indices */
	pos += (size_t)snprintf (buf + pos, cap - pos, "],\"marked\":[");
	{
		int count = 0;
		for (i = 0; i < NUM_SOLAR_SYSTEMS && pos + 8 < cap - 1500; ++i)
		{
			if (isStarMarked (i, "PLYR_MARKER"))
			{
				pos += (size_t)snprintf (buf + pos, cap - pos, "%s%d",
						count ? "," : "", i);
				++count;
			}
		}
	}

	/* Auto-pinned Alien Coordinate Leads */
	pos += (size_t)snprintf (buf + pos, cap - pos, "],\"leads\":[");
	{
		int lc = PD15_GetStarLeadCount ();
		int li;
		for (li = 0; li < lc && pos + 96 < cap - 1100; ++li)
		{
			int sIdx = -1, ux = 0, uy = 0;
			const char *lbl = "", *src = "";
			if (PD15_GetStarLeadByIndex (li, &sIdx, &ux, &uy, &lbl, &src))
			{
				pos += (size_t)snprintf (buf + pos, cap - pos,
						"%s{\"idx\":%d,\"x\":%d,\"y\":%d,\"label\":",
						li ? "," : "", sIdx, ux, uy);
				append_json_escaped (buf, cap, &pos, lbl);
				pos += (size_t)snprintf (buf + pos, cap - pos, ",\"source\":");
				append_json_escaped (buf, cap, &pos, src);
				if (pos + 2 < cap)
					buf[pos++] = '}';
			}
		}
	}

	/* Drifting Silence dimmed star indices */
	pos += (size_t)snprintf (buf + pos, cap - pos, "],\"dimmed\":[");
	{
		int count = 0;
		for (i = 0; i < PD5_GetSilenceCount () && pos + 8 < cap - 900; ++i)
		{
			const STAR_DESC *dsd = PD5_GetDimmedStar (i);
			if (dsd && dsd >= &star_array[0] && dsd < &star_array[NUM_SOLAR_SYSTEMS])
			{
				pos += (size_t)snprintf (buf + pos, cap - pos, "%s%d",
						count ? "," : "", (int)(dsd - &star_array[0]));
				++count;
			}
		}
	}

	/* Discovered Alien Spheres of Influence */
	pos += (size_t)snprintf (buf + pos, cap - pos, "],\"spheres\":[");
	{
		HFLEETINFO hFl, hNextFl;
		COUNT rIdx = 0;
		int count = 0;
		for (hFl = GetHeadLink (&GLOBAL (avail_race_q));
				hFl && pos + 120 < cap; hFl = hNextFl, ++rIdx)
		{
			FLEET_INFO *fp = LockFleetInfo (&GLOBAL (avail_race_q), hFl);
			hNextFl = _GetSuccLink (fp);
			if (fp->known_strength > 0)
			{
				STRING locStr = SetAbsStringTableIndex (fp->race_strings, 1);
				const char *rName = locStr ? (const char *)GetStringAddress (locStr) : "";
				long radius = (long)(fp->known_strength * SPHERE_RADIUS_INCREMENT) / 2;
				Color rc = RaceColor (rIdx);
				if (count > 0)
					buf[pos++] = ',';
				pos += (size_t)snprintf (buf + pos, cap - pos,
						"{\"id\":%u,\"x\":%d,\"y\":%d,\"r\":%ld,\"color\":\"#%02x%02x%02x\",\"name\":",
						(unsigned)rIdx, (int)fp->known_loc.x, (int)fp->known_loc.y,
						radius, (unsigned)rc.r, (unsigned)rc.g, (unsigned)rc.b);
				append_json_escaped (buf, cap, &pos, rName);
				if (pos + 2 < cap)
					buf[pos++] = '}';
				++count;
			}
			UnlockFleetInfo (&GLOBAL (avail_race_q), hFl);
		}
	}

	if (pos + 3 < cap)
	{
		buf[pos++] = ']';
		buf[pos++] = '}';
		buf[pos] = '\0';
	}

	__atomic_store_n (&g_nav_json_active, nextIdx, __ATOMIC_RELEASE);
}

static void
process_live_nav_frame (void)
{
	int nseq = __atomic_load_n (&g_nav_cmd_seq, __ATOMIC_ACQUIRE);
	int ndone = __atomic_load_n (&g_nav_cmd_done, __ATOMIC_RELAXED);
	BOOLEAN forceRefresh = FALSE;

	if (nseq != ndone)
	{
		int act = LOBYTE (GLOBAL (CurrentActivity));
		BOOLEAN campaignActive = (act == IN_HYPERSPACE || act == IN_INTERPLANETARY
				|| act == IN_ENCOUNTER || act == IN_LAST_BATTLE)
				&& GLOBAL_SIS (ShipName)[0] != '\0';
		if (campaignActive)
		{
			if (g_nav_cmd_type == PD12_NCMD_SET_AUTOPILOT)
			{
				if (g_nav_cmd_a1 < 0 || g_nav_cmd_a2 < 0)
				{
					GLOBAL (autopilot.x) = ~0;
					GLOBAL (autopilot.y) = ~0;
				}
				else
				{
					int ux = g_nav_cmd_a1;
					int uy = g_nav_cmd_a2;
					if (ux > MAX_X_UNIVERSE) ux = MAX_X_UNIVERSE;
					if (uy > MAX_Y_UNIVERSE) uy = MAX_Y_UNIVERSE;
					GLOBAL (autopilot.x) = (COORD)ux;
					GLOBAL (autopilot.y) = (COORD)uy;
				}
				g_starmap_dirty = TRUE;
			}
			else if (g_nav_cmd_type == PD12_NCMD_TOGGLE_MARKER)
			{
				if (g_nav_cmd_a1 >= 0 && g_nav_cmd_a1 < NUM_SOLAR_SYSTEMS)
				{
					setStarMarked (g_nav_cmd_a1, "PLYR_MARKER");
					g_starmap_dirty = TRUE;
				}
			}
		}
		g_nav_cmd_type = PD12_NCMD_NONE;
		__atomic_store_n (&g_nav_cmd_done, nseq, __ATOMIC_RELEASE);
		forceRefresh = TRUE;
	}

	if (forceRefresh || (g_nav_frame_div++ % 12) == 0)
	{
		refresh_nav_json_snapshot ();
	}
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

	/* Always-on safe read-only telemetry + autopilot bridge for Web Star Atlas */
	process_live_nav_frame ();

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
						&& (IS_VALID_MODULE (g_cmd_a2) || IS_EMPTY_SLOT_ID (g_cmd_a2)))
				{
					BYTE oldMod = GLOBAL_SIS (ModuleSlots[g_cmd_a1]);
					GLOBAL_SIS (ModuleSlots[g_cmd_a1]) = (BYTE)g_cmd_a2;
					if (IS_VALID_MODULE (g_cmd_a2))
						PD5_OnModuleInstalled ((BYTE)g_cmd_a2);
					else if (IS_VALID_MODULE (oldMod))
						PD5_OnModuleStripped (oldMod);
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
				PD8_UnlockAllKrellTech ();
				if (g_cmd_a1 != 1)
					PD21_UnlockAllFactionTech ();
				pd5_test_complete_command ();
				break;

			case PD5_TCMD_SET_COMMODITY:
				if (g_cmd_a1 >= 0 && g_cmd_a1 < (int)PD21_COM_COUNT)
					PD21_SetCommodity ((PD21_CommodityId)g_cmd_a1, g_cmd_a2);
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

			case PD5_TCMD_EQUIP_STEALTH_KIT:
			{
				/* Strip loud weapons/modules & mount Whisper Needle + Static Lullaby + Baffles (Echo <= 2!) */
				int s;
				for (s = 10; s < NUM_MODULE_SLOTS; ++s)
					GLOBAL_SIS (ModuleSlots[s]) = EMPTY_SLOT + 2;
				GLOBAL_SIS (ModuleSlots[10]) = PD8_UTIL_QUASI_TANK;
				GLOBAL_SIS (ModuleSlots[11]) = PD8_SPEC_PHASE_CLOAK;
				GLOBAL_SIS (ModuleSlots[12]) = PD8_STEALTH_LULLABY;
				GLOBAL_SIS (ModuleSlots[13]) = PD8_STEALTH_BAFFLE;
				GLOBAL_SIS (ModuleSlots[14]) = PD8_WEAP_STATIC_WEB;
				GLOBAL_SIS (ModuleSlots[15]) = PD8_WEAP_PHASE_NEEDLE;
				PD5_OnModuleInstalled (PD8_STEALTH_LULLABY);
				pd5_test_complete_command ();
				break;
			}

			case PD5_TCMD_EQUIP_EXOTIC_ARSENAL:
			{
				/* Showcase Pale Drift 8.0 Exotic Arsenal across weapon, special & utility bays! */
				GLOBAL_SIS (ModuleSlots[15]) = PD8_WEAP_ABYSSAL_MAW;
				GLOBAL_SIS (ModuleSlots[14]) = PD8_WEAP_CHMMR_LANCE;
				GLOBAL_SIS (ModuleSlots[13]) = PD8_WEAP_GRAV_FLAK;
				GLOBAL_SIS (ModuleSlots[12]) = PD8_UTIL_AMBER_CORE;
				GLOBAL_SIS (ModuleSlots[11]) = PD8_SPEC_EMP_NOVA;
				GLOBAL_SIS (ModuleSlots[10]) = PD8_SPEC_DRONE_BAY;
				GLOBAL_SIS (ModuleSlots[9])  = PD8_UTIL_ORE_COMPRESS;
				GLOBAL_SIS (ModuleSlots[8])  = PD8_UTIL_BIO_CRYO;
				GLOBAL_SIS (ModuleSlots[7])  = PD8_UTIL_QUASI_TANK;
				GLOBAL_SIS (ModuleSlots[0])  = PD8_WEAP_VOID_TORP;
				PD5_OnModuleInstalled (PD8_WEAP_ABYSSAL_MAW);
				pd5_test_complete_command ();
				break;
			}

			case PD5_TCMD_WARP_STATIC_STAR:
			{
				int slot = (g_cmd_a1 >= 0 && g_cmd_a1 < PD5_MAX_SILENCE_STARS) ? g_cmd_a1 : 0;
				const STAR_DESC *dsd;
				if (PD5_GetSilenceCount () <= slot)
					PD5_SetSilenceCount (slot + 1);
				dsd = PD5_GetDimmedStar (slot);
				if (dsd)
				{
					PD5_CLR (PD5_IN_UNDERSPACE);
					SET_GAME_STATE (ARILOU_SPACE_SIDE, 0);
					g_loaded_plot_idx = -1;
					g_last_report_text[0] = '\0';
					CurStarDescPtr = (STAR_DESC *)dsd;
					GLOBAL_SIS (log_x) = UNIVERSE_TO_LOGX (dsd->star_pt.x);
					GLOBAL_SIS (log_y) = UNIVERSE_TO_LOGY (dsd->star_pt.y);
					GLOBAL (ShipStamp.origin.x) = dsd->star_pt.x;
					GLOBAL (ShipStamp.origin.y) = dsd->star_pt.y;
					GLOBAL (ip_planet) = 0;
					GLOBAL (in_orbit) = 0;
					GLOBAL (ip_location.x) = 0;
					GLOBAL (ip_location.y) = 0;
					NextActivity = MAKE_WORD (IN_INTERPLANETARY, 0)
							| START_INTERPLANETARY;
					GLOBAL (CurrentActivity) = (GLOBAL (CurrentActivity) & ~IN_BATTLE)
							| CHECK_LOAD;
				}
				pd5_test_complete_command ();
				break;
			}

			case PD5_TCMD_SET_ENDING:
				PD8_SetEndingChoice (g_cmd_a1);
				pd5_test_complete_command ();
				break;

			case PD5_TCMD_START_HEART_FINALE:
				PD5_SET (PD5_IN_UNDERSPACE | PD5_TETHER_ALPHA_BROKEN
						| PD5_TETHER_BETA_BROKEN | PD5_TETHER_GAMMA_BROKEN);
				SET_GAME_STATE (CHMMR_BOMB_STATE, 3);
				SET_GAME_STATE (ARILOU_SPACE_SIDE, 3);
				EncounterGroup = 0;
				EncounterRace = -1;
				NextActivity = MAKE_WORD (IN_LAST_BATTLE, 0) | START_ENCOUNTER;
				GLOBAL (CurrentActivity) = (GLOBAL (CurrentActivity) & ~IN_BATTLE)
						| CHECK_LOAD;
				pd5_test_complete_command ();
				break;

			case PD5_TCMD_WARP_WONDER_STAR:
			{
				const STAR_DESC *wsd = (g_cmd_a1 == PD9_WONDER_BLACK)
						? PD9_GetBlackStar (g_cmd_a2)
						: PD9_GetDiamondStar (g_cmd_a2);
				if (wsd)
				{
					PD5_CLR (PD5_IN_UNDERSPACE);
					SET_GAME_STATE (ARILOU_SPACE_SIDE, 0);
					g_loaded_plot_idx = -1;
					g_last_report_text[0] = '\0';
					CurStarDescPtr = (STAR_DESC *)wsd;
					GLOBAL_SIS (log_x) = UNIVERSE_TO_LOGX (wsd->star_pt.x);
					GLOBAL_SIS (log_y) = UNIVERSE_TO_LOGY (wsd->star_pt.y);
					GLOBAL (ShipStamp.origin.x) = wsd->star_pt.x;
					GLOBAL (ShipStamp.origin.y) = wsd->star_pt.y;
					GLOBAL (ip_planet) = 0;
					GLOBAL (in_orbit) = 0;
					GLOBAL (ip_location.x) = 0;
					GLOBAL (ip_location.y) = 0;
					NextActivity = MAKE_WORD (IN_INTERPLANETARY, 0)
							| START_INTERPLANETARY;
					GLOBAL (CurrentActivity) = (GLOBAL (CurrentActivity) & ~IN_BATTLE)
							| CHECK_LOAD;
				}
				pd5_test_complete_command ();
				break;
			}

			case PD5_TCMD_SWAP_CHASSIS:
				if (g_cmd_a2)
					PD9_UnlockChassis (g_cmd_a1);
				PD9_SetActiveChassis (g_cmd_a1);
				pd5_test_complete_command ();
				break;

			case PD5_TCMD_UNLOCK_CHASSIS:
				if (g_cmd_a1 < 0)
				{
					int ci;
					for (ci = 1; ci < PD9_NUM_CHASSIS; ++ci)
						PD9_UnlockChassis (ci);
				}
				else
				{
					PD9_UnlockChassis (g_cmd_a1);
				}
				pd5_test_complete_command ();
				break;

			case PD5_TCMD_ROTATE_MUSIC:
				PD10_RequestMusicRotate ();
				pd5_test_complete_command ();
				break;

			case PD5_TCMD_DUMP_ATLAS:
			{
				extern void pd5_build_atlas_json_internal (void);
				pd5_build_atlas_json_internal ();
				pd5_test_complete_command ();
				break;
			}

			case PD5_TCMD_HAIL_PRECURSOR:
			{
				/* Enter Under-Space Amber Sanctuary (500.0 : 540.0) & open Archon Vael-Orr comm! */
				PD5_SET (PD5_IN_UNDERSPACE | PD5_INTERLUDE_5);
				SET_GAME_STATE (ARILOU_SPACE_SIDE, 3);
				GLOBAL_SIS (log_x) = UNIVERSE_TO_LOGX (5000);
				GLOBAL_SIS (log_y) = UNIVERSE_TO_LOGY (5220);
				GLOBAL (ShipStamp.origin.x) = 5000;
				GLOBAL (ShipStamp.origin.y) = 5220;
				PD5_SET_PENDING_TETHER (5);
				NextActivity = MAKE_WORD (IN_HYPERSPACE, 0);
				GLOBAL (CurrentActivity) = MAKE_WORD (IN_HYPERSPACE, 0) | START_ENCOUNTER;
				pd5_test_complete_command ();
				break;
			}

			case PD5_TCMD_SET_PD8_FLAG:
				if (g_cmd_a2 != 0)
					PD8_SET ((DWORD)g_cmd_a1);
				else
					PD8_CLR ((DWORD)g_cmd_a1);
				pd5_test_complete_command ();
				break;

			case PD5_TCMD_SIM_RIFT_JUMP:
			{
				if (PD5_OnRiftJumpSilenceCheck (g_cmd_a1 != 0 ? TRUE : FALSE))
				{
					const char *alert = PD13_CheckSilenceTierAlert ();
					if (alert)
						DrawSISMessage (alert);
				}
				pd5_test_complete_command ();
				break;
			}

			case PD5_TCMD_START_TETHER:
			{
				int tid = (g_cmd_a1 >= 1 && g_cmd_a1 <= 3) ? g_cmd_a1 : 1;
				PD5_SET (PD5_IN_UNDERSPACE | PD5_INTERLUDE_5);
				SET_GAME_STATE (ARILOU_SPACE_SIDE, 3);
				GLOBAL_SIS (log_x) = UNIVERSE_TO_LOGX (5760);
				GLOBAL_SIS (log_y) = UNIVERSE_TO_LOGY (4420);
				GLOBAL (ShipStamp.origin.x) = 5760;
				GLOBAL (ShipStamp.origin.y) = 4420;
				PD5_SET_PENDING_TETHER (tid);
				NextActivity = MAKE_WORD (IN_HYPERSPACE, 0);
				GLOBAL (CurrentActivity) = MAKE_WORD (IN_HYPERSPACE, 0) | START_ENCOUNTER;
				pd5_test_complete_command ();
				break;
			}

			case PD5_TCMD_WARP_FRONTIER_SITE:
			{
				int ux10 = 0, uy10 = 0, pIdx = 0;
				if (PD15_GetFrontierSiteCoords (g_cmd_a1, &ux10, &uy10, &pIdx))
				{
					POINT pt = { (COORD)ux10, (COORD)uy10 };
					STAR_DESC *sd = FindStar (NULL, &pt, 1, 1);
					if (sd)
					{
						PD5_CLR (PD5_IN_UNDERSPACE);
						SET_GAME_STATE (ARILOU_SPACE_SIDE, 0);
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
			}

			case PD5_TCMD_COMPLETE_TRAILS:
			{
				PD15_CompleteTrailSites (g_cmd_a1);
				pd5_test_complete_command ();
				break;
			}

			case PD5_TCMD_SAVE_GAME:
			{
				COUNT slot = (COUNT)((g_cmd_a1 >= 0 && g_cmd_a1 < 50) ? g_cmd_a1 : 0);
				SUMMARY_DESC sd;
				memset (&sd, 0, sizeof sd);
				g_last_save_ok = SaveGame (slot, &sd, "AutotestSave") ? 1 : 0;
				pd5_test_complete_command ();
				break;
			}

			case PD5_TCMD_LOAD_GAME:
			{
				COUNT slot = (COUNT)((g_cmd_a1 >= 0 && g_cmd_a1 < 50) ? g_cmd_a1 : 0);
				/* Simulate a cold restart / InitGameStructures wipe of static session state
				 * before loading from uqmsave.NN to prove true disk persistence! */
				PD15_ResetSessionCounters ();
				g_last_load_ok = LoadGame (slot, NULL, NULL, FALSE) ? 1 : 0;
				if (g_last_load_ok)
					GLOBAL (CurrentActivity) = (GLOBAL (CurrentActivity) & ~IN_BATTLE) | CHECK_LOAD;
				pd5_test_complete_command ();
				break;
			}

			case PD5_TCMD_SET_COALITION:
			{
				PD22_SeedCoalitionAllies ((unsigned int)g_cmd_a1);
				pd5_test_complete_command ();
				break;
			}

			default:
				/* Handled by IP or Comm loop */
				break;
		}
	}

	refresh_json_snapshot ();
}

void
pd5_test_set_requiem_modal (BOOLEAN active)
{
	g_in_requiem_modal = active;
}

static char *g_atlas_json_buf = NULL;
static size_t g_atlas_json_cap = 0;

static void
atlas_append (char **pbuf, size_t *pcap, size_t *ppos, const char *s)
{
	size_t slen = strlen (s);
	if (*ppos + slen + 64 >= *pcap)
	{
		size_t ncap = (*pcap == 0) ? 262144 : (*pcap * 2);
		char *nb = (char *)realloc (*pbuf, ncap);
		if (!nb)
			return;
		*pbuf = nb;
		*pcap = ncap;
	}
	memcpy (*pbuf + *ppos, s, slen);
	*ppos += slen;
	(*pbuf)[*ppos] = '\0';
}

static void
atlas_append_json_str (char **pbuf, size_t *pcap, size_t *ppos, const char *s)
{
	char tmp[256];
	size_t tp = 0;
	append_json_escaped (tmp, sizeof tmp, &tp, s ? s : "");
	atlas_append (pbuf, pcap, ppos, tmp);
}

void
pd5_build_atlas_json_internal (void)
{
	size_t pos = 0;
	int i, p;
	char line[384];
	STAR_DESC *savedStar = CurStarDescPtr;
	RandomContext *savedRng = SysGenRNG;
	RandomContext *localRng = RandomContext_New ();

	if (!localRng)
		return;

	if (g_atlas_json_buf)
		g_atlas_json_buf[0] = '\0';

	atlas_append (&g_atlas_json_buf, &g_atlas_json_cap, &pos, "{\"seed\":215908,\"stars\":[");

	for (i = 0; i < NUM_SOLAR_SYSTEMS; ++i)
	{
		STAR_DESC *sd = &star_array[i];
		UNICODE sname[64] = "";
		int dSlot = PD9_GetDiamondStarSlot (sd);
		int bSlot = PD9_GetBlackStarSlot (sd);
		int sSlot = -1;
		int color = (int)STAR_COLOR (sd->Type);
		int stype = (int)STAR_TYPE (sd->Type);
		int j;
		SOLARSYS_STATE tmpSys;

		for (j = 0; j < PD5_MAX_SILENCE_STARS; ++j)
		{
			if (PD5_GetDimmedStar (j) == sd)
			{
				sSlot = j;
				break;
			}
		}

		GetClusterName (sd, sname);

		if (i > 0)
			atlas_append (&g_atlas_json_buf, &g_atlas_json_cap, &pos, ",");

		snprintf (line, sizeof line,
				"{\"idx\":%d,\"x\":%d,\"y\":%d,\"plot\":%d,\"color\":%d,\"size\":%d,"
				"\"diamond\":%d,\"black\":%d,\"silence\":%d,\"name\":",
				i, (int)sd->star_pt.x, (int)sd->star_pt.y, (int)sd->Index,
				color, stype, dSlot, bSlot, sSlot);
		atlas_append (&g_atlas_json_buf, &g_atlas_json_cap, &pos, line);
		atlas_append_json_str (&g_atlas_json_buf, &g_atlas_json_cap, &pos, sname);
		atlas_append (&g_atlas_json_buf, &g_atlas_json_cap, &pos, ",\"planets\":[");

		/* Inspect actual procedural planets for this star via FillOrbits (side-effect free) */
		CurStarDescPtr = sd;
		SysGenRNG = localRng;
		RandomContext_SeedRandom (localRng, GetRandomSeedForStar (sd));
		memset (&tmpSys, 0, sizeof tmpSys);
		tmpSys.SunDesc[0].rand_seed = RandomContext_Random (localRng);
		tmpSys.SunDesc[0].data_index = STAR_TYPE (sd->Type);
		FillOrbits (&tmpSys, (BYTE)~0, tmpSys.PlanetDesc, FALSE);

		if (sd->Index >= RAINBOW0_DEFINED && sd->Index <= RAINBOW9_DEFINED)
		{
			atlas_append_json_str (&g_atlas_json_buf, &g_atlas_json_cap, &pos, "Rainbow World");
		}
		else
		{
			int nPlan = (int)tmpSys.SunDesc[0].NumPlanets;
			if (nPlan > MAX_PLANETS)
				nPlan = MAX_PLANETS;
			for (p = 0; p < nPlan; ++p)
			{
				const char *ptName = "World";
				if (p == 0 && dSlot >= 0)
					ptName = "Prism-Diamond World";
				else if (p == 0 && bSlot >= 0)
					ptName = "Obsidian Black World";
				else
				{
					BYTE pt = tmpSys.PlanetDesc[p].data_index & ~PLANET_SHIELDED;
					if (pt < FIRST_GAS_GIANT)
						ptName = GAME_STRING (SCAN_STRING_BASE + 4 + pt);
					else if (pt < NUMBER_OF_PLANET_TYPES)
						ptName = GAME_STRING (SCAN_STRING_BASE + 4 + 2 + pt);
				}
				if (p > 0)
					atlas_append (&g_atlas_json_buf, &g_atlas_json_cap, &pos, ",");
				atlas_append_json_str (&g_atlas_json_buf, &g_atlas_json_cap, &pos, ptName);
			}
		}

		atlas_append (&g_atlas_json_buf, &g_atlas_json_cap, &pos, "]}");
	}

	CurStarDescPtr = savedStar;
	SysGenRNG = savedRng;
	RandomContext_Delete (localRng);

	atlas_append (&g_atlas_json_buf, &g_atlas_json_cap, &pos, "],\"portals\":[");
	for (i = 0; i < NUM_HYPER_VORTICES; ++i)
	{
		UNICODE nearName[64] = "";
		if (portal_map[i].nearest_star)
			GetClusterName (portal_map[i].nearest_star, nearName);
		if (i > 0)
			atlas_append (&g_atlas_json_buf, &g_atlas_json_cap, &pos, ",");
		snprintf (line, sizeof line, "{\"id\":%d,\"x\":%d,\"y\":%d,\"near\":",
				i, (int)portal_map[i].star_pt.x, (int)portal_map[i].star_pt.y);
		atlas_append (&g_atlas_json_buf, &g_atlas_json_cap, &pos, line);
		atlas_append_json_str (&g_atlas_json_buf, &g_atlas_json_cap, &pos, nearName);
		atlas_append (&g_atlas_json_buf, &g_atlas_json_cap, &pos, "}");
	}
	atlas_append (&g_atlas_json_buf, &g_atlas_json_cap, &pos, "]}");
	log_add (log_Info, "Pale Drift 10.0: Built exact 502-star Galaxy Atlas JSON (%u bytes)",
			(unsigned)pos);
}

BOOLEAN
pd5_test_has_pending_ip_command (void)
{
	int seq, done;
	if (!pd5_test_is_enabled ())
		return FALSE;

	seq = __atomic_load_n (&g_cmd_seq, __ATOMIC_ACQUIRE);
	done = __atomic_load_n (&g_cmd_done, __ATOMIC_RELAXED);
	if (seq == done)
		return FALSE;

	return (g_cmd_type == PD5_TCMD_DOCK_STARBASE || g_cmd_type == PD5_TCMD_ORBIT_WORLD
			|| g_cmd_type == PD5_TCMD_START_SKIRMISH
			|| g_cmd_type == PD5_TCMD_HOLLOWED_ENC
			|| g_cmd_type == PD5_TCMD_KESH_ENC
			|| g_cmd_type == PD5_TCMD_TRIGGER_DISTRESS) ? TRUE : FALSE;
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
			|| g_cmd_type == PD5_TCMD_START_SKIRMISH
			|| g_cmd_type == PD5_TCMD_HOLLOWED_ENC
			|| g_cmd_type == PD5_TCMD_KESH_ENC
			|| g_cmd_type == PD5_TCMD_TRIGGER_DISTRESS)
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

BOOLEAN
pd5_test_poll_starmap_action (int *outAction, int *outArg)
{
	int seq, done;
	if (!pd5_test_is_enabled ())
		return FALSE;

	seq = __atomic_load_n (&g_cmd_seq, __ATOMIC_ACQUIRE);
	done = __atomic_load_n (&g_cmd_done, __ATOMIC_RELAXED);
	if (seq == done)
		return FALSE;

	if (g_cmd_type == PD5_TCMD_STARMAP_ACTION)
	{
		if (outAction) *outAction = g_cmd_a1;
		if (outArg) *outArg = g_cmd_a2;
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

PD5_EXPORT const char *
pd5_test_get_atlas_json (void)
{
	if (!g_atlas_json_buf || g_atlas_json_buf[0] == '\0')
		return "{\"stars\":[],\"portals\":[]}";
	return g_atlas_json_buf;
}

PD5_EXPORT const char *
pd12_get_nav_state_json (void)
{
	int idx = __atomic_load_n (&g_nav_json_active, __ATOMIC_ACQUIRE);
	if (g_nav_json_buf[idx][0] == '\0')
		return "{\"active\":false,\"navTick\":0}";
	return g_nav_json_buf[idx];
}

PD5_EXPORT int
pd12_set_autopilot (int ux, int uy)
{
	int nextSeq;
	g_nav_cmd_type = PD12_NCMD_SET_AUTOPILOT;
	g_nav_cmd_a1 = ux;
	g_nav_cmd_a2 = uy;
	nextSeq = __atomic_load_n (&g_nav_cmd_seq, __ATOMIC_RELAXED) + 1;
	__atomic_store_n (&g_nav_cmd_seq, nextSeq, __ATOMIC_RELEASE);
	return nextSeq;
}

PD5_EXPORT int
pd12_toggle_star_marker (int starIdx)
{
	int nextSeq;
	g_nav_cmd_type = PD12_NCMD_TOGGLE_MARKER;
	g_nav_cmd_a1 = starIdx;
	g_nav_cmd_a2 = 0;
	nextSeq = __atomic_load_n (&g_nav_cmd_seq, __ATOMIC_RELAXED) + 1;
	__atomic_store_n (&g_nav_cmd_seq, nextSeq, __ATOMIC_RELEASE);
	return nextSeq;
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
