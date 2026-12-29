/* Pale Drift v0.27 — World Depth Engine Layer
 * Interactive Gossip, Reactive Greetings, Krell Rumor Market,
 * 5 Multi-Planet Lore Trails (20 logs), 36 Authored Frontier POIs, & 14 Biome Surveys.
 */
#include "pd15_world_depth.h"

#include "build.h"
#include "colors.h"
#include "controls.h"
#include "globdata.h"
#include "options.h"
#include "setup.h"
#include "sis.h"
#include "sounds.h"
#include "gamestr.h"
#include "nameref.h"
#include "planets/lander.h"
#include "planets/generate.h"
#include "starmap.h"
#include "pd5_testbridge.h"
#include "libs/graphics/gfx_common.h"
#include "libs/inplib.h"
#include "libs/sound/trackplayer.h"
#include "libs/timelib.h"

#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
	PD15FactionId fac;
	int topicIdx;
	unsigned int hardReq;    /* Non-zero: hidden until player knows at least one bit */
	unsigned int knownMask;  /* Non-zero: upgrades openLabel -> knownLabel once known */
	unsigned int grantsMask; /* Knowledge bits learned when hearing this reply */
	const char *openLabel;
	const char *knownLabel;
	const char *reply;
} PD15GossipEntry;

typedef struct {
	int id;
	int poiId; /* -1 if unreliable / comedy rumor without a POI payoff */
	unsigned int grantsMask; /* Knowledge bits learned when hearing this rumor */
	const char *title;
	const char *rumorText;
	const char *payoffText;
} PD15RumorEntry;

typedef struct {
	int id;
	int ux10;
	int uy10;
	int planetIdx;
	int kind;    /* 1 = Lore Trail, 2 = One-Off POI */
	int trailId; /* 1..5 for Lore Trails, 0 for POIs */
	int chapter; /* 1..4 for Lore Trails, 0 for POIs */
	int ruBonus;
	const char *starName;
	const char *title;
	const char *reportText;
} PD15FrontierSite;

typedef struct {
	const char *biomeName;
	const char *surfaceDesc;
	const char *xenofauna;
} PD15BiomeSurvey;

typedef struct {
	int id;
	PD15FactionId fac;
	const char *text;
} PD15ReactEntry;

#include "pd15_world_data.inc"

/* Persistent bit layout inside rev 10/11 PD15_* states:
 *   PD15_FLAGS (32-bit):
 *     bits 0..11  (12 bits): Krell Rumors heard mask
 *     bits 12..30 (19 bits): Explicit PD15_KNOW_* campaign knowledge mask
 *     bit  31     (1 bit):   Spare
 *   Sites 0..31 live in PD15_SITES_LO (32 bits), sites 32..55 in PD15_SITES_HI (24 bits).
 *   Per-topic gossip heard bits 0..31 live in PD15_GOSSIP_LO (32 bits), bits 32..55 in PD15_GOSSIP_HI (24 bits).
 *   Once-only reactive greeting bits live in PD15_REACT_FLAGS (32 bits).
 */
#define PD15_RUMOR_MASK_BITS   0x00000FFFu
#define PD15_KNOW_SHIFT        12u
#define PD15_KNOW_STORED_MASK  0x0007FFFFu

/* Response REF IDs in our clean 0x7300..0x734F custom range */
#define PD15_R_GOSSIP_OPEN    ((RESPONSE_REF)0x7300)
#define PD15_R_GOSSIP_T0      ((RESPONSE_REF)0x7301)
#define PD15_R_GOSSIP_T1      ((RESPONSE_REF)0x7302)
#define PD15_R_GOSSIP_T2      ((RESPONSE_REF)0x7303)
#define PD15_R_GOSSIP_T3      ((RESPONSE_REF)0x7304)
#define PD15_R_GOSSIP_BACK    ((RESPONSE_REF)0x730F)

#define PD15_R_RUMOR_OPEN     ((RESPONSE_REF)0x7320)
#define PD15_R_RUMOR_ITEM0    ((RESPONSE_REF)0x7321)
#define PD15_R_RUMOR_ITEM1    ((RESPONSE_REF)0x7322)
#define PD15_R_RUMOR_ITEM2    ((RESPONSE_REF)0x7323)
#define PD15_R_RUMOR_ITEM3    ((RESPONSE_REF)0x7324)
#define PD15_R_RUMOR_MORE     ((RESPONSE_REF)0x732E)
#define PD15_R_RUMOR_BACK     ((RESPONSE_REF)0x732F)

#define PD15_MAX_LEADS 24
typedef struct {
	int starIdx;
	int ux10;
	int uy10;
	char label[40];
	char source[28];
} PD15MapLead;

/* Transient UI & rebuilt lead cache (persistent state lives in GET/SET_GAME_STATE!) */
static PD15MapLead g_pd15_leads[PD15_MAX_LEADS];
static int g_pd15_lead_count = 0;
static BOOLEAN g_pd15_leads_rebuilt = FALSE;
static PD15FactionId g_pd15_active_fac = PD15_FAC_ARILOU;
static RESPONSE_FUNC g_pd15_return_func = NULL;
static RESPONSE_FUNC g_pd15_rumor_return = NULL;
static BOOLEAN (*g_pd15_rumor_spend_credits) (int cost) = NULL;
static int g_pd15_rumor_page = 0;

void
PD15_ResetSessionCounters (void)
{
	/* Only wipe transient UI / rebuilt-lead cache here.
	 * Persistent PD15_* states live in Lua game state (cleared on New Game by
	 * luaUqm_initState and restored from disk on LoadGame). */
	g_pd15_lead_count = 0;
	g_pd15_leads_rebuilt = FALSE;
	g_pd15_rumor_page = 0;
}

void
PD15_GrantKnowledge (unsigned int mask)
{
	DWORD cur;
	unsigned int stored;
	mask &= PD15_KNOW_STORED_MASK;
	if (mask == 0u)
		return;
	cur = GET_GAME_STATE (PD15_FLAGS);
	stored = (unsigned int)((cur >> PD15_KNOW_SHIFT) & PD15_KNOW_STORED_MASK);
	if ((stored & mask) == mask)
		return;
	stored |= mask;
	cur = (cur & ~(PD15_KNOW_STORED_MASK << PD15_KNOW_SHIFT))
			| ((DWORD)stored << PD15_KNOW_SHIFT);
	SET_GAME_STATE (PD15_FLAGS, cur);
}

void
PD15_MarkFactionMet (PD15FactionId fac)
{
	static const unsigned int facBit[PD15_FAC_COUNT] = {
		PD15_KNOW_ARILOU,
		PD15_KNOW_MELNORME,
		PD15_KNOW_SPATHI,
		PD15_KNOW_DRUUGE,
		PD15_KNOW_UTWIG,
		PD15_KNOW_SUPOX,
		PD15_KNOW_UMGAH,
		PD15_KNOW_CHMMR,
		PD15_KNOW_SYREEN,
		PD15_KNOW_URQUAN,
		PD15_KNOW_KOHRAH,
		PD15_KNOW_ORZ,
		PD15_KNOW_TAALO,
		PD15_KNOW_PRECURSOR,
	};
	if (fac >= 0 && fac < PD15_FAC_COUNT)
		PD15_GrantKnowledge (facBit[fac]);
}

unsigned int
PD15_GetKnowledgeMask (void)
{
	unsigned int m = (unsigned int)((GET_GAME_STATE (PD15_FLAGS) >> PD15_KNOW_SHIFT)
			& PD15_KNOW_STORED_MASK);

	/* Derive persistent knowledge directly from UQM visit & story states
	 * so save/load always honors every race and mystery encountered so far. */
	if (GET_GAME_STATE (MET_ARILOU) || GET_GAME_STATE (ARILOU_VISITS)
			|| GET_GAME_STATE (ARILOU_HOME_VISITS))
		m |= PD15_KNOW_ARILOU;
	if (GET_GAME_STATE (MET_MELNORME) || GET_GAME_STATE (MELNORME_BUSINESS_COUNT))
		m |= PD15_KNOW_MELNORME;
	if (GET_GAME_STATE (SPATHI_VISITS) || GET_GAME_STATE (SPATHI_HOME_VISITS)
			|| GET_GAME_STATE (FOUND_PLUTO_SPATHI))
		m |= PD15_KNOW_SPATHI;
	if (GET_GAME_STATE (DRUUGE_VISITS) || GET_GAME_STATE (DRUUGE_HOME_VISITS)
			|| PD5_HAS (PD5_KRAG_MERC_DEAL))
		m |= PD15_KNOW_DRUUGE;
	if (GET_GAME_STATE (UTWIG_VISITS) || GET_GAME_STATE (UTWIG_HOME_VISITS)
			|| GET_GAME_STATE (BOMB_VISITS))
		m |= PD15_KNOW_UTWIG;
	if (GET_GAME_STATE (SUPOX_VISITS) || GET_GAME_STATE (SUPOX_HOME_VISITS)
			|| PD14_HAS (PD14_MYCELID_FREED))
		m |= PD15_KNOW_SUPOX;
	if (GET_GAME_STATE (UMGAH_VISITS) || GET_GAME_STATE (UMGAH_HOME_VISITS)
			|| GET_GAME_STATE (TALKING_PET_VISITS))
		m |= PD15_KNOW_UMGAH;
	if (GET_GAME_STATE (CHMMR_HOME_VISITS))
		m |= PD15_KNOW_CHMMR;
	if (GET_GAME_STATE (SYREEN_HOME_VISITS) || PD8_HAS (PD8_DETECTIVE_SYNTHESIS))
		m |= PD15_KNOW_SYREEN;
	if (GET_GAME_STATE (URQUAN_VISITS) || GET_GAME_STATE (URQUAN_HYPNO_VISITS)
			|| PD8_HAS (PD11_TAALO_URQUAN_HEALED))
		m |= PD15_KNOW_URQUAN;
	if (GET_GAME_STATE (KOHR_AH_VISITS) || PD14_HAS (PD14_STILLNESS_V1))
		m |= PD15_KNOW_KOHRAH;
	if (GET_GAME_STATE (ORZ_VISITS) || GET_GAME_STATE (ORZ_HOME_VISITS)
			|| PD8_HAS (PD8_ORZ_DOUBLE_CAMPER))
		m |= PD15_KNOW_ORZ;
	if (PD8_HAS (PD11_TAALO_MET) || GET_GAME_STATE (SLYLANDRO_HOME_VISITS))
		m |= PD15_KNOW_TAALO;
	if (PD8_HAS (PD11_PRECURSOR_MET) || GET_GAME_STATE (PKUNK_VISITS)
			|| GET_GAME_STATE (PKUNK_HOME_VISITS))
		m |= PD15_KNOW_PRECURSOR;
	if (PD11_GetMirrorClueCount () > 0 || PD8_HAS (PD8_MIRROR_CALM_TALK)
			|| PD8_HAS (PD11_MIRROR_ALLIED))
		m |= PD15_KNOW_MIRROR;
	if (GET_GAME_STATE (SLYLANDRO_PROBE_VISITS) > 0)
		m |= PD15_KNOW_TALLY;
	if (GET_GAME_STATE (DESTRUCT_CODE_ON_SHIP) != 0
			|| PD16_HAS (PD20_FIFTH_LAMP_CLAIM))
		m |= PD15_KNOW_CONCORD;
	if (PD5_GetSilenceCount () >= 3 || GET_GAME_STATE (ZOQFOT_VISITS) > 0)
		m |= PD15_KNOW_FIRST_HUSH;
	if (GET_GAME_STATE (ZOQFOT_VISITS) > 0
			|| PD16_GET_FIELD (PD16_HOLLOWED_SHIFT, PD16_HOLLOWED_MASK) != 0)
		m |= PD15_KNOW_HOLLOWED;
	if (GET_GAME_STATE (THRADD_VISITS) > 0
			|| PD16_GET_FIELD (PD16_KESH_SHIFT, PD16_KESH_MASK) != 0)
		m |= PD15_KNOW_KESH;
	if (GET_GAME_STATE (ILWRATH_VISITS) > 0
			|| PD16_GET_FIELD (PD20_EXILE_SHIFT, PD20_EXILE_MASK) != 0)
		m |= PD15_KNOW_EXILES;
	if (GET_GAME_STATE (YEHAT_VISITS) > 0
			|| PD16_GET_FIELD (PD20_UNDERTOW_SHIFT, PD20_UNDERTOW_MASK) != 0)
		m |= PD15_KNOW_UNDERTOW;

	return m;
}

BOOLEAN
PD15_HasKnowledge (unsigned int anyMask)
{
	if (anyMask == 0u)
		return TRUE;
	return ((PD15_GetKnowledgeMask () & anyMask) != 0u);
}

static void
pd15_mark_site_discovered (int siteId)
{
	if (siteId < 0 || siteId >= 56)
		return;
	if (siteId < 32)
	{
		DWORD lo = GET_GAME_STATE (PD15_SITES_LO);
		lo |= (1u << (unsigned)siteId);
		SET_GAME_STATE (PD15_SITES_LO, lo);
	}
	else
	{
		DWORD hi = GET_GAME_STATE (PD15_SITES_HI);
		hi |= (1u << (unsigned)(siteId - 32));
		SET_GAME_STATE (PD15_SITES_HI, hi & 0x00FFFFFFu);
	}
}

BOOLEAN
PD15_IsSiteDiscovered (int siteId)
{
	if (siteId < 0 || siteId >= 56)
		return FALSE;
	if (siteId < 32)
		return ((GET_GAME_STATE (PD15_SITES_LO) & (1u << (unsigned)siteId)) != 0u);
	return ((GET_GAME_STATE (PD15_SITES_HI) & (1u << (unsigned)(siteId - 32))) != 0u);
}

static void
pd15_mark_gossip_heard (int gossipIdx)
{
	if (gossipIdx < 0 || gossipIdx >= 56)
		return;
	if (gossipIdx < 32)
	{
		DWORD lo = GET_GAME_STATE (PD15_GOSSIP_LO);
		lo |= (1u << (unsigned)gossipIdx);
		SET_GAME_STATE (PD15_GOSSIP_LO, lo);
	}
	else
	{
		DWORD hi = GET_GAME_STATE (PD15_GOSSIP_HI);
		hi |= (1u << (unsigned)(gossipIdx - 32));
		SET_GAME_STATE (PD15_GOSSIP_HI, hi & 0x00FFFFFFu);
	}
}

BOOLEAN
PD15_IsGossipHeard (int gossipIdx)
{
	if (gossipIdx < 0 || gossipIdx >= 56)
		return FALSE;
	if (gossipIdx < 32)
		return ((GET_GAME_STATE (PD15_GOSSIP_LO) & (1u << (unsigned)gossipIdx)) != 0u);
	return ((GET_GAME_STATE (PD15_GOSSIP_HI) & (1u << (unsigned)(gossipIdx - 32))) != 0u);
}

DWORD
PD15_GetSiteMaskLo (void)
{
	return GET_GAME_STATE (PD15_SITES_LO);
}

DWORD
PD15_GetSiteMaskHi (void)
{
	return GET_GAME_STATE (PD15_SITES_HI) & 0x00FFFFFFu;
}

DWORD
PD15_GetGossipMaskLo (void)
{
	return GET_GAME_STATE (PD15_GOSSIP_LO);
}

DWORD
PD15_GetGossipMaskHi (void)
{
	return GET_GAME_STATE (PD15_GOSSIP_HI) & 0x00FFFFFFu;
}

DWORD
PD15_GetRumorMask (void)
{
	return GET_GAME_STATE (PD15_FLAGS) & PD15_RUMOR_MASK_BITS;
}

DWORD
PD15_GetReactMask (void)
{
	return GET_GAME_STATE (PD15_REACT_FLAGS);
}

int
PD15_GetLoreTrailsFound (void)
{
	int i, n = 0;
	for (i = 0; i < PD15_SITE_COUNT; ++i)
	{
		if (g_pd15_sites[i].kind == 1 && PD15_IsSiteDiscovered (g_pd15_sites[i].id))
			++n;
	}
	return n;
}

int
PD15_GetPoisFound (void)
{
	int i, n = 0;
	for (i = 0; i < PD15_SITE_COUNT; ++i)
	{
		if (g_pd15_sites[i].kind == 2 && PD15_IsSiteDiscovered (g_pd15_sites[i].id))
			++n;
	}
	return n;
}

int
PD15_GetGossipHeardCount (void)
{
	int i, n = 0;
	for (i = 0; i < PD15_GOSSIP_COUNT; ++i)
	{
		if (PD15_IsGossipHeard (i))
			++n;
	}
	return n;
}

int
PD15_GetRumorsHeardCount (void)
{
	DWORD rmask = PD15_GetRumorMask ();
	int i, n = 0;
	for (i = 0; i < PD15_RUMOR_COUNT; ++i)
	{
		if (rmask & (1u << (unsigned)i))
			++n;
	}
	return n;
}

/* ==================== 0. AUTO-PINNED STARMAP COORDINATE LEADS ==================== */

static const char *const g_pd15_fac_slug[PD15_FAC_COUNT] = {
	"arilou", "melnorme", "spathi", "druuge", "utwig", "supox",
	"umgah", "chmmr", "syreen", "urquan", "kohrah", "orz",
	"slylandro", "pkunk"
};

static const char *const g_pd15_fac_name[PD15_FAC_COUNT] = {
	"ARILOU", "TRADER KRELL", "SCOUT CLENCH", "FACTOR KRAG",
	"CANTOR SOLA", "MYCELID CHORUS", "STATIC CULT", "LATTICE",
	"CHIEF VANCE", "WARDEN KAEL", "THE STILLNESS", "THE ORZ",
	"LIVING TAALO", "ARCHON VAEL-ORR"
};

static int
pd15_find_star_index_near (int ux10, int uy10)
{
	int i, bestIdx = -1;
	long bestD2 = 60; /* Within ~0.77 ly */
	for (i = 0; i < NUM_SOLAR_SYSTEMS; ++i)
	{
		long dx = (long)star_array[i].star_pt.x - (long)ux10;
		long dy = (long)star_array[i].star_pt.y - (long)uy10;
		long d2 = dx * dx + dy * dy;
		if (d2 <= bestD2)
		{
			bestD2 = d2;
			bestIdx = i;
		}
	}
	return bestIdx;
}

static const char *
pd15_default_lead_label (int ux10, int uy10)
{
	int i;
	for (i = 0; i < PD15_SITE_COUNT; ++i)
	{
		int dx = g_pd15_sites[i].ux10 - ux10;
		int dy = g_pd15_sites[i].uy10 - uy10;
		if (dx >= -5 && dx <= 5 && dy >= -5 && dy <= 5)
			return g_pd15_sites[i].title;
	}
	return "COORDINATE LEAD";
}

static void
pd15_add_star_lead_internal (int ux10, int uy10, const char *label,
		const char *source, BOOLEAN silent)
{
	int sIdx, i;
	BOOLEAN isNew = TRUE;
	const char *useLbl;
	const char *useSrc = (source && source[0]) ? source : "DRIFT INTEL";

	if (ux10 < 0 || ux10 > 10000 || uy10 < 0 || uy10 > 10000)
		return;
	sIdx = pd15_find_star_index_near (ux10, uy10);
	if (sIdx < 0)
		return;
	ux10 = star_array[sIdx].star_pt.x;
	uy10 = star_array[sIdx].star_pt.y;
	useLbl = (label && label[0]) ? label : pd15_default_lead_label (ux10, uy10);

	/* Auto-pin on UQM's StarMap marker bitfield (never unpins if already marked) */
	if (!isStarMarked (sIdx, "PLYR_MARKER"))
		setStarMarked (sIdx, "PLYR_MARKER");

	for (i = 0; i < g_pd15_lead_count; ++i)
	{
		if (g_pd15_leads[i].starIdx == sIdx)
		{
			isNew = FALSE;
			if (label && label[0])
				snprintf (g_pd15_leads[i].label, sizeof g_pd15_leads[i].label, "%.38s", useLbl);
			break;
		}
	}
	if (isNew && g_pd15_lead_count < PD15_MAX_LEADS)
	{
		PD15MapLead *ld = &g_pd15_leads[g_pd15_lead_count++];
		ld->starIdx = sIdx;
		ld->ux10 = ux10;
		ld->uy10 = uy10;
		snprintf (ld->label, sizeof ld->label, "%.38s", useLbl);
		snprintf (ld->source, sizeof ld->source, "%.26s", useSrc);

		if (!silent)
		{
			UNICODE sname[48] = "";
			char msg[40];
			GetClusterName (&star_array[sIdx], sname);
			snprintf (msg, sizeof msg, "MAP LEAD: %.21s", sname);
			DrawSISMessage (msg);
		}
	}
}

static void
pd15_scan_and_pin_leads_internal (const char *text, const char *source, BOOLEAN silent)
{
	const char *p;
	if (!text)
		return;
	for (p = text; *p; ++p)
	{
		/* Match coordinate patterns like 492.3, 29.4 or 492.3 : 29.4 */
		if (isdigit ((unsigned char)*p)
				&& (p == text || !isdigit ((unsigned char)p[-1])))
		{
			const char *q = p;
			int xi = 0, xf = 0, yi = 0, yf = 0;
			int digits = 0;
			while (isdigit ((unsigned char)*q) && digits < 4)
			{
				xi = xi * 10 + (*q - '0');
				++q;
				++digits;
			}
			if (digits == 0 || *q != '.' || !isdigit ((unsigned char)q[1]))
				continue;
			xf = q[1] - '0';
			q += 2;
			if (isdigit ((unsigned char)*q))
				continue; /* Skip multi-decimal numbers like 0.04% */
			while (*q == ' ')
				++q;
			if (*q != ',' && *q != ':')
				continue;
			++q;
			while (*q == ' ')
				++q;
			digits = 0;
			while (isdigit ((unsigned char)*q) && digits < 4)
			{
				yi = yi * 10 + (*q - '0');
				++q;
				++digits;
			}
			if (digits == 0 || *q != '.' || !isdigit ((unsigned char)q[1]))
				continue;
			yf = q[1] - '0';
			{
				int ux10 = xi * 10 + xf;
				int uy10 = yi * 10 + yf;
				if (ux10 <= 9999 && uy10 <= 9999)
					pd15_add_star_lead_internal (ux10, uy10, NULL, source, silent);
			}
			p = q + 1;
		}
	}
}

void
PD15_RebuildLeadsFromState (void)
{
	int i;
	DWORD rmask = PD15_GetRumorMask ();

	g_pd15_lead_count = 0;
	g_pd15_leads_rebuilt = TRUE;

	/* 1. Re-pin coordinate leads from every heard Krell Rumor (& visited payoff) */
	for (i = 0; i < PD15_RUMOR_COUNT; ++i)
	{
		if (rmask & (1u << (unsigned)i))
		{
			const PD15RumorEntry *re = &g_pd15_rumors[i];
			pd15_scan_and_pin_leads_internal (re->rumorText, "TRADER KRELL", TRUE);
			if (re->poiId >= 0 && PD15_IsSiteDiscovered (re->poiId) && re->payoffText[0])
				pd15_scan_and_pin_leads_internal (re->payoffText, "TRADER KRELL", TRUE);
		}
	}

	/* 2. Re-pin follow-up coordinates from every discovered Lore Trail / POI site */
	for (i = 0; i < PD15_SITE_COUNT; ++i)
	{
		if (PD15_IsSiteDiscovered (g_pd15_sites[i].id))
		{
			pd15_scan_and_pin_leads_internal (g_pd15_sites[i].reportText,
					(g_pd15_sites[i].kind == 1) ? "LORE TRAIL" : "FRONTIER SITE", TRUE);
		}
	}

	/* 3. Re-pin coordinate leads ONLY from gossip topics the Captain actually asked */
	for (i = 0; i < PD15_GOSSIP_COUNT; ++i)
	{
		const PD15GossipEntry *ge = &g_pd15_gossip[i];
		if (PD15_IsGossipHeard (i) && ge->fac >= 0 && ge->fac < PD15_FAC_COUNT)
		{
			pd15_scan_and_pin_leads_internal (ge->reply,
					g_pd15_fac_name[ge->fac], TRUE);
		}
	}
}

static void
pd15_ensure_leads_rebuilt (void)
{
	if (!g_pd15_leads_rebuilt)
		PD15_RebuildLeadsFromState ();
}

void
PD15_AddStarLead (int ux10, int uy10, const char *label, const char *source)
{
	pd15_ensure_leads_rebuilt ();
	pd15_add_star_lead_internal (ux10, uy10, label, source, FALSE);
}

void
PD15_ScanAndPinLeads (const char *text, const char *source)
{
	pd15_ensure_leads_rebuilt ();
	pd15_scan_and_pin_leads_internal (text, source, FALSE);
}

BOOLEAN
PD15_GetStarLead (int ux10, int uy10, const char **outLabel, const char **outSource)
{
	int i;
	pd15_ensure_leads_rebuilt ();
	for (i = 0; i < g_pd15_lead_count; ++i)
	{
		if (g_pd15_leads[i].ux10 == ux10 && g_pd15_leads[i].uy10 == uy10)
		{
			if (outLabel) *outLabel = g_pd15_leads[i].label;
			if (outSource) *outSource = g_pd15_leads[i].source;
			return TRUE;
		}
	}
	return FALSE;
}

int
PD15_GetStarLeadCount (void)
{
	pd15_ensure_leads_rebuilt ();
	return g_pd15_lead_count;
}

BOOLEAN
PD15_GetStarLeadByIndex (int idx, int *outStarIdx, int *outUx10, int *outUy10,
		const char **outLabel, const char **outSource)
{
	pd15_ensure_leads_rebuilt ();
	if (idx < 0 || idx >= g_pd15_lead_count)
		return FALSE;
	if (outStarIdx) *outStarIdx = g_pd15_leads[idx].starIdx;
	if (outUx10) *outUx10 = g_pd15_leads[idx].ux10;
	if (outUy10) *outUy10 = g_pd15_leads[idx].uy10;
	if (outLabel) *outLabel = g_pd15_leads[idx].label;
	if (outSource) *outSource = g_pd15_leads[idx].source;
	return TRUE;
}

/* ==================== 1. INTERACTIVE GOSSIP SUB-MENU ==================== */

void
PD15_SpeakTrack (const char *trackPath, const char *text)
{
	const char *useTrack = (trackPath && trackPath[0]) ? trackPath : "pd15_speech.ogg";
	if (!text)
		return;
	while (*text == '\n' || *text == '\r')
		++text;
	if (!text[0])
		return;
	PD15_ScanAndPinLeads (text, NULL);
	pd5_test_record_voice_clip (useTrack);
	/* Plays the real Neural AI .ogg clip from pale-door-voices.uqm if present,
	 * and falls back cleanly to UQM's timed nula_DecoderVtbl subtitles otherwise. */
	SpliceTrack ((UNICODE *)useTrack, (UNICODE *)text, NULL, NULL);
}

void
PD15_Speak (const char *text)
{
	PD15_SpeakTrack ("pd15_speech.ogg", text);
}

static void
pd15_gossip_menu_cb (RESPONSE_REF R)
{
	int i;
	static char lblBuf[4][104];
	static char trackBuf[96];
	static char backLbl[] = "Let us return to other matters.";

	if (R == PD15_R_GOSSIP_BACK)
	{
		if (g_pd15_return_func)
			(*g_pd15_return_func) (R);
		return;
	}

	if (R >= PD15_R_GOSSIP_T0 && R <= PD15_R_GOSSIP_T3)
	{
		int tidx = (int)(R - PD15_R_GOSSIP_T0);
		for (i = 0; i < PD15_GOSSIP_COUNT; ++i)
		{
			if (g_pd15_gossip[i].fac == g_pd15_active_fac
					&& g_pd15_gossip[i].topicIdx == tidx)
			{
				pd15_mark_gossip_heard (i);
				PD15_GrantKnowledge (g_pd15_gossip[i].grantsMask);
				PD15_ScanAndPinLeads (g_pd15_gossip[i].reply,
						g_pd15_fac_name[g_pd15_active_fac]);
				snprintf (trackBuf, sizeof trackBuf,
						"addons/pale-door-voices/base/comm/pd15/gossip_%s_%d.ogg",
						g_pd15_fac_slug[g_pd15_active_fac], tidx);
				PD15_SpeakTrack (trackBuf, g_pd15_gossip[i].reply);
				break;
			}
		}
	}
	else if (R == PD15_R_GOSSIP_OPEN)
	{
		const char *openLine = g_pd15_gossip_open[g_pd15_active_fac];
		snprintf (trackBuf, sizeof trackBuf,
				"addons/pale-door-voices/base/comm/pd15/gossip_open_%s.ogg",
				g_pd15_fac_slug[g_pd15_active_fac]);
		PD15_SpeakTrack (trackBuf, openLine);
	}

	for (i = 0; i < PD15_GOSSIP_COUNT; ++i)
	{
		const PD15GossipEntry *ge = &g_pd15_gossip[i];
		if (ge->fac == g_pd15_active_fac
				&& ge->topicIdx >= 0
				&& ge->topicIdx < 4)
		{
			int t = ge->topicIdx;
			const char *chosenLbl;
			/* Never let the Captain ask about a person, faction, or secret
			 * they have not encountered or heard about yet. */
			if (ge->hardReq != 0u && !PD15_HasKnowledge (ge->hardReq))
				continue;
			chosenLbl = (ge->knownMask != 0u && PD15_HasKnowledge (ge->knownMask))
					? ge->knownLabel
					: ge->openLabel;
			snprintf (lblBuf[t], sizeof lblBuf[t], "%s", chosenLbl);
			DoResponsePhrase ((RESPONSE_REF)(PD15_R_GOSSIP_T0 + t),
					pd15_gossip_menu_cb, lblBuf[t]);
		}
	}
	DoResponsePhrase (PD15_R_GOSSIP_BACK, pd15_gossip_menu_cb, backLbl);
}

void
PD15_OfferGossip (PD15FactionId fac, RESPONSE_FUNC returnFunc)
{
	static char openLbl[] = "Ask about the other powers and rumors in the Drift...";
	if (fac < 0 || fac >= PD15_FAC_COUNT || !returnFunc)
		return;
	PD15_MarkFactionMet (fac);
	g_pd15_active_fac = fac;
	g_pd15_return_func = returnFunc;
	DoResponsePhrase (PD15_R_GOSSIP_OPEN, pd15_gossip_menu_cb, openLbl);
}

/* ==================== 2. REACTIVE ESCORT / WORLD-STATE GREETINGS (ONCE-ONLY, PER-FACTION) ==================== */

void
PD15_AppendReactiveGreeting (PD15FactionId fac)
{
	static char trackBuf[96];
	DWORD reactMask = GET_GAME_STATE (PD15_REACT_FLAGS);
	BOOLEAN hasMirror = PD11_HasMirrorWingman ();
	BOOLEAN hasPenitents = (CountEscortShips (URQUAN_SHIP) > 0 || PD8_HAS (PD11_TAALO_URQUAN_HEALED));
	BOOLEAN cunningFreed = PD14_HAS (PD14_MYCELID_FREED);
	int requiems = PD13_GetRequiemsRecorded ();
	int silenceTier = PD13_GetSilenceTier ();
	BOOLEAN kragDeal = PD5_HAS (PD5_KRAG_MERC_DEAL);
	BOOLEAN veshariUnresolved = (GET_GAME_STATE (UTWIG_HAS_ULTRON) == 0);
	int reactId = -1;
	int i;

	PD15_MarkFactionMet (fac);

	/* Each (event, faction) pair has its own unique in-voice line in g_pd15_reacts[]
	 * and fires ONCE per campaign via persistent PD15_REACT_FLAGS bits 0..20. */
	if (hasMirror && fac == PD15_FAC_ORZ && !(reactMask & (1u << 0)))
		reactId = 0;
	else if (hasMirror && fac == PD15_FAC_ARILOU && !(reactMask & (1u << 1)))
		reactId = 1;
	else if (hasMirror && fac == PD15_FAC_KOHRAH && !(reactMask & (1u << 2)))
		reactId = 2;
	else if (hasPenitents && fac == PD15_FAC_DRUUGE && !(reactMask & (1u << 3)))
		reactId = 3;
	else if (hasPenitents && fac == PD15_FAC_SPATHI && !(reactMask & (1u << 4)))
		reactId = 4;
	else if (hasPenitents && fac == PD15_FAC_UTWIG && !(reactMask & (1u << 5)))
		reactId = 5;
	else if (cunningFreed && fac == PD15_FAC_UTWIG && !(reactMask & (1u << 6)))
		reactId = 6;
	else if (cunningFreed && fac == PD15_FAC_ARILOU && !(reactMask & (1u << 7)))
		reactId = 7;
	else if (cunningFreed && fac == PD15_FAC_SYREEN && !(reactMask & (1u << 8)))
		reactId = 8;
	else if (kragDeal && veshariUnresolved && fac == PD15_FAC_UTWIG && !(reactMask & (1u << 9)))
		reactId = 9;
	else if (veshariUnresolved && fac == PD15_FAC_DRUUGE && silenceTier >= 1 && !(reactMask & (1u << 10)))
		reactId = 10;
	else if (silenceTier >= 3 && fac == PD15_FAC_ARILOU && !(reactMask & (1u << 11)))
		reactId = 11;
	else if (silenceTier >= 3 && fac == PD15_FAC_MELNORME && !(reactMask & (1u << 12)))
		reactId = 12;
	else if (silenceTier >= 3 && fac == PD15_FAC_SUPOX && !(reactMask & (1u << 13)))
		reactId = 13;
	else if (silenceTier >= 2 && fac == PD15_FAC_ARILOU && !(reactMask & (1u << 14)))
		reactId = 14;
	else if (silenceTier >= 2 && fac == PD15_FAC_DRUUGE && !(reactMask & (1u << 15)))
		reactId = 15;
	else if (silenceTier >= 2 && fac == PD15_FAC_UTWIG && !(reactMask & (1u << 16)))
		reactId = 16;
	else if (requiems >= 2 && fac == PD15_FAC_KOHRAH && !(reactMask & (1u << 17)))
		reactId = 17;
	else if (requiems >= 2 && fac == PD15_FAC_SUPOX && !(reactMask & (1u << 18)))
		reactId = 18;
	else if (PD8_IsStealthHull () && fac == PD15_FAC_URQUAN && !(reactMask & (1u << 19)))
		reactId = 19;
	else if (PD5_GetEchoLevel () >= 8 && fac == PD15_FAC_UMGAH && !(reactMask & (1u << 20)))
		reactId = 20;

	if (reactId < 0)
		return;

	for (i = 0; i < PD15_REACT_COUNT; ++i)
	{
		if (g_pd15_reacts[i].id == reactId)
		{
			DWORD newMask = reactMask | (1u << (unsigned)reactId);
			/* When Laleel reports Tier 3 silence (react 11), supersede older Tier 2
			 * convoy news (react 14) so she never reports smaller news backwards later. */
			if (reactId == 11)
				newMask |= (1u << 14);
			SET_GAME_STATE (PD15_REACT_FLAGS, newMask);
			snprintf (trackBuf, sizeof trackBuf,
					"addons/pale-door-voices/base/comm/pd15/react_%02d.ogg", reactId);
			PD15_SpeakTrack (trackBuf, g_pd15_reacts[i].text);
			break;
		}
	}
}

/* ==================== 3. TRADER KRELL'S 12-ITEM VISUAL RUMOR MARKET ==================== */

#define PD15_RUMOR_COST_CR 50

static BOOLEAN g_pd15_in_rumor_market = FALSE;

BOOLEAN
PD15_IsInRumorMarket (void)
{
	return g_pd15_in_rumor_market;
}

typedef struct {
	BOOLEAN (*InputFunc) (void *pInputState);
	int selIdx;
	char statusBanner[96];
	BOOLEAN statusOk;
	char lastVoiceClip[128];
	const char *lastVoiceText;
} PD15RumorUIState;

static void
pd15_rumor_draw_outline (const RECT *r, Color c)
{
	RECT e;
	SetContextForeGroundColor (c);
	e.corner = r->corner;
	e.extent.width = r->extent.width; e.extent.height = RES_SCALE (1);
	DrawFilledRectangle (&e);
	e.corner.y = r->corner.y + r->extent.height - RES_SCALE (1);
	DrawFilledRectangle (&e);
	e.corner = r->corner;
	e.extent.width = RES_SCALE (1); e.extent.height = r->extent.height;
	DrawFilledRectangle (&e);
	e.corner.x = r->corner.x + r->extent.width - RES_SCALE (1);
	DrawFilledRectangle (&e);
}

static void
pd15_rumor_draw_wrapped (const char *src, COORD x, COORD y, int maxCols,
		int maxLines, COORD lineStep, Color col)
{
	const char *p = src;
	int line = 0;
	char lineBuf[64];
	TEXT t;

	if (!src)
		return;
	if (maxCols > 56)
		maxCols = 56;
	SetContextFont (TinyFont);
	SetContextForeGroundColor (col);
	t.align = ALIGN_LEFT;
	t.baseline.x = x;
	t.CharCount = (COUNT)~0;

	while (*p && line < maxLines)
	{
		int len = 0;
		int lastSpace = -1;
		while (*p == ' ')
			++p;
		if (!*p)
			break;
		while (p[len] && p[len] != '\n' && len < maxCols)
		{
			if (p[len] == ' ')
				lastSpace = len;
			++len;
		}
		if (p[len] && p[len] != '\n' && p[len] != ' ' && lastSpace > 0)
			len = lastSpace;
		if (len <= 0)
			break;
		memcpy (lineBuf, p, (size_t)len);
		lineBuf[len] = '\0';
		t.baseline.y = y + line * lineStep;
		t.pStr = lineBuf;
		font_DrawText (&t);
		p += len;
		if (*p == '\n')
			++p;
		++line;
	}
}

static void
pd15_rumor_render (const PD15RumorUIState *pRS)
{
	RECT box;
	TEXT t;
	char buf[128];
	DWORD flags = GET_GAME_STATE (PD15_FLAGS);
	COUNT melCr = MAKE_WORD (
			GET_GAME_STATE (MELNORME_CREDIT0),
			GET_GAME_STATE (MELNORME_CREDIT1));
	int ownedCount = 0;
	int i, maxVis = 4, startIdx = 0;
	const PD15RumorEntry *selRe = &g_pd15_rumors[pRS->selIdx];
	BOOLEAN selOwned = ((flags & (1u << (unsigned)pRS->selIdx)) != 0u);
	BOOLEAN selVisited = (selRe->poiId >= 0 && PD15_IsSiteDiscovered (selRe->poiId));

	for (i = 0; i < PD15_RUMOR_COUNT; ++i)
	{
		if ((flags & (1u << (unsigned)i)) != 0u)
			++ownedCount;
	}

	BatchGraphics ();

	/* Full-screen dark Melnorme navy backdrop */
	box.corner.x = 0; box.corner.y = 0;
	box.extent.width = SCREEN_WIDTH;
	box.extent.height = SCREEN_HEIGHT;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x04, 0x08, 0x15, 0xFF));
	DrawFilledRectangle (&box);
	pd15_rumor_draw_outline (&box, BUILD_COLOR_RGBA (0x38, 0x98, 0xB8, 0xFF));

	/* ---- TOP HEADER BAR ---- */
	box.corner.x = RES_SCALE (5); box.corner.y = RES_SCALE (4);
	box.extent.width = SCREEN_WIDTH - RES_SCALE (10);
	box.extent.height = RES_SCALE (24);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x0A, 0x14, 0x28, 0xFF));
	DrawFilledRectangle (&box);
	pd15_rumor_draw_outline (&box, BUILD_COLOR_RGBA (0x2A, 0x6F, 0x8F, 0xFF));

	SetContextFont (TinyFontBold);
	t.align = ALIGN_LEFT;
	t.baseline.x = RES_SCALE (10);
	t.baseline.y = RES_SCALE (13);
	t.CharCount = (COUNT)~0;
	t.pStr = "TRADER KRELL  -  DRIFT RUMOR MARKET";
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0xC0, 0x84, 0xFC, 0xFF));
	font_DrawText (&t);

	SetContextFont (TinyFont);
	t.align = ALIGN_RIGHT;
	t.baseline.x = SCREEN_WIDTH - RES_SCALE (10);
	snprintf (buf, sizeof buf, "OWNED: %d/%d  |  %u Cr",
			ownedCount, PD15_RUMOR_COUNT, (unsigned)melCr);
	t.pStr = buf;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF));
	font_DrawText (&t);

	t.align = ALIGN_LEFT;
	t.baseline.x = RES_SCALE (10);
	t.baseline.y = RES_SCALE (23);
	t.pStr = "12 DEEP-RIM WHISPERS  |  50 Cr ONE-TIME  |  FREE REPLAY ONCE OWNED";
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
	font_DrawText (&t);

	/* ---- LEFT COLUMN: 12 SCROLLABLE WHISPER CARDS (4 VISIBLE) ---- */
	if (pRS->selIdx >= maxVis)
		startIdx = pRS->selIdx - maxVis + 1;

	for (i = 0; i < maxVis && (startIdx + i) < PD15_RUMOR_COUNT; ++i)
	{
		int idx = startIdx + i;
		const PD15RumorEntry *re = &g_pd15_rumors[idx];
		BOOLEAN isSel = (idx == pRS->selIdx);
		BOOLEAN owned = ((flags & (1u << (unsigned)idx)) != 0u);
		BOOLEAN visited = (re->poiId >= 0 && PD15_IsSiteDiscovered (re->poiId));
		BOOLEAN canBuy = (melCr >= PD15_RUMOR_COST_CR || optInfiniteCredits);
		COORD cy = RES_SCALE (32 + i * 36);

		box.corner.x = RES_SCALE (5); box.corner.y = cy;
		box.extent.width = RES_SCALE (164);
		box.extent.height = RES_SCALE (34);
		SetContextForeGroundColor (isSel
				? BUILD_COLOR_RGBA (0x16, 0x20, 0x42, 0xFF)
				: BUILD_COLOR_RGBA (0x08, 0x11, 0x24, 0xFF));
		DrawFilledRectangle (&box);
		pd15_rumor_draw_outline (&box, isSel
				? BUILD_COLOR_RGBA (0xC0, 0x84, 0xFC, 0xFF)
				: BUILD_COLOR_RGBA (0x1E, 0x3A, 0x5C, 0xFF));

		SetContextFont (TinyFontBold);
		t.align = ALIGN_LEFT;
		t.baseline.x = RES_SCALE (10);
		t.baseline.y = cy + RES_SCALE (9);
		snprintf (buf, sizeof buf, "%s%02d. %.15s", isSel ? "> " : "  ", idx + 1, re->title);
		t.pStr = buf;
		SetContextForeGroundColor (isSel
				? BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF)
				: (owned
						? BUILD_COLOR_RGBA (0x67, 0xE8, 0xF9, 0xFF)
						: BUILD_COLOR_RGBA (0xCB, 0xD5, 0xE1, 0xFF)));
		font_DrawText (&t);

		SetContextFont (TinyFont);
		t.align = ALIGN_RIGHT;
		t.baseline.x = RES_SCALE (165);
		if (owned && visited)
		{
			t.pStr = "VISITED";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF));
		}
		else if (owned)
		{
			t.pStr = "OWNED";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x5E, 0xEA, 0xD4, 0xFF));
		}
		else
		{
			t.pStr = "50 Cr";
			SetContextForeGroundColor (canBuy
					? BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF)
					: BUILD_COLOR_RGBA (0xFB, 0x71, 0x85, 0xFF));
		}
		font_DrawText (&t);

		t.align = ALIGN_LEFT;
		t.baseline.x = RES_SCALE (10);
		t.baseline.y = cy + RES_SCALE (20);
		if (owned && visited && re->payoffText[0])
			t.pStr = "Site visited! Payoff unlocked.";
		else if (owned)
			t.pStr = "Purchased - free replay.";
		else if (canBuy)
			t.pStr = "Sealed - ENTER to buy (50 Cr)";
		else
			t.pStr = "Need 50 Melnorme Credits";
		SetContextForeGroundColor (owned
				? BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF)
				: (canBuy
						? BUILD_COLOR_RGBA (0xCB, 0xD5, 0xE1, 0xFF)
						: BUILD_COLOR_RGBA (0xF8, 0x71, 0x71, 0xFF)));
		font_DrawText (&t);

		t.baseline.y = cy + RES_SCALE (29);
		if (owned && re->poiId >= 0 && re->poiId < PD15_SITE_COUNT)
		{
			snprintf (buf, sizeof buf, "LEAD: %.22s", g_pd15_sites[re->poiId].starName);
			t.pStr = buf;
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF));
		}
		else if (owned)
		{
			t.pStr = "DEEP-RIM FOLKLORE / RUMOR";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xC0, 0x84, 0xFC, 0xFF));
		}
		else
		{
			t.pStr = "MELNORME SEALED LEDGER";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x64, 0x74, 0x8B, 0xFF));
		}
		font_DrawText (&t);
	}

	/* ---- RIGHT COLUMN: WHISPER DOSSIER ---- */
	box.corner.x = RES_SCALE (173); box.corner.y = RES_SCALE (32);
	box.extent.width = SCREEN_WIDTH - RES_SCALE (178);
	box.extent.height = RES_SCALE (142);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x07, 0x10, 0x20, 0xFF));
	DrawFilledRectangle (&box);
	pd15_rumor_draw_outline (&box, BUILD_COLOR_RGBA (0x2A, 0x6F, 0x8F, 0xFF));

	SetContextFont (TinyFontBold);
	t.align = ALIGN_LEFT;
	t.baseline.x = RES_SCALE (178);
	t.baseline.y = RES_SCALE (41);
	t.pStr = selOwned ? "WHISPER DOSSIER" : "SEALED WHISPER";
	SetContextForeGroundColor (selOwned
			? BUILD_COLOR_RGBA (0x5E, 0xEA, 0xD4, 0xFF)
			: BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF));
	font_DrawText (&t);

	SetContextFont (TinyFont);
	t.baseline.y = RES_SCALE (52);
	snprintf (buf, sizeof buf, "%.24s", selRe->title);
	t.pStr = buf;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0xC0, 0x84, 0xFC, 0xFF));
	font_DrawText (&t);

	if (selOwned)
	{
		const char *body = (selVisited && selRe->payoffText[0])
				? selRe->payoffText
				: selRe->rumorText;
		pd15_rumor_draw_wrapped (body, RES_SCALE (178), RES_SCALE (65),
				26, 10, RES_SCALE (10), BUILD_COLOR_RGBA (0xE2, 0xE8, 0xF0, 0xFF));
	}
	else
	{
		pd15_rumor_draw_wrapped (
				"Sealed in Trader Krell's off-ledger drawer. Pay 50 Melnorme Credits to unseal this whisper, pin any verified star coordinates to your StarMap, and hear Krell's voiced account.",
				RES_SCALE (178), RES_SCALE (68),
				26, 9, RES_SCALE (10), BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
	}

	/* ---- BOTTOM STATUS BANNER ---- */
	box.corner.x = RES_SCALE (5); box.corner.y = RES_SCALE (178);
	box.extent.width = SCREEN_WIDTH - RES_SCALE (10);
	box.extent.height = RES_SCALE (20);
	SetContextForeGroundColor (pRS->statusOk
			? BUILD_COLOR_RGBA (0x0A, 0x24, 0x1E, 0xFF)
			: BUILD_COLOR_RGBA (0x0A, 0x14, 0x26, 0xFF));
	DrawFilledRectangle (&box);
	pd15_rumor_draw_outline (&box, pRS->statusOk
			? BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF)
			: BUILD_COLOR_RGBA (0x1E, 0x4D, 0x6B, 0xFF));

	SetContextFont (TinyFont);
	t.align = ALIGN_CENTER;
	t.baseline.x = SCREEN_WIDTH / 2;
	t.baseline.y = RES_SCALE (191);
	t.pStr = pRS->statusBanner[0]
			? pRS->statusBanner
			: "SELECT A WHISPER AND PRESS ENTER TO PURCHASE (50 Cr) OR REPLAY";
	SetContextForeGroundColor (pRS->statusOk
			? BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF)
			: BUILD_COLOR_RGBA (0xE2, 0xE8, 0xF0, 0xFF));
	font_DrawText (&t);

	/* ---- BOTTOM CONTROLS FOOTER ---- */
	box.corner.x = RES_SCALE (5); box.corner.y = RES_SCALE (202);
	box.extent.width = SCREEN_WIDTH - RES_SCALE (10);
	box.extent.height = RES_SCALE (32);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x07, 0x10, 0x20, 0xFF));
	DrawFilledRectangle (&box);
	pd15_rumor_draw_outline (&box, BUILD_COLOR_RGBA (0x1E, 0x4D, 0x6B, 0xFF));

	SetContextFont (TinyFont);
	t.align = ALIGN_CENTER;
	t.baseline.x = SCREEN_WIDTH / 2;
	t.baseline.y = RES_SCALE (214);
	{
		const char *hint = (startIdx + maxVis < PD15_RUMOR_COUNT)
				? "MORE BELOW"
				: "MORE ABOVE";
		snprintf (buf, sizeof buf, "WHISPER %d/%d (%s)  |  UP/DN: SCROLL  |  ENTER: BUY/HEAR",
				pRS->selIdx + 1, PD15_RUMOR_COUNT, hint);
		t.pStr = buf;
	}
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x7D, 0xD3, 0xFC, 0xFF));
	font_DrawText (&t);

	t.baseline.y = RES_SCALE (226);
	t.pStr = "ESC: RETURN TO TRADER KRELL (SPEAKS SELECTED WHISPER)";
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
	font_DrawText (&t);

	UnbatchGraphics ();
}

static BOOLEAN
pd15_rumor_do_input (void *pInputState)
{
	PD15RumorUIState *pRS = (PD15RumorUIState *)pInputState;
	UniChar ch;
	BOOLEAN dirty = FALSE;
	BOOLEAN doBuy = FALSE;

	if (GLOBAL (CurrentActivity) & (CHECK_ABORT | CHECK_LOAD))
		return FALSE;

	if (PulsedInputState.menu[KEY_MENU_CANCEL])
	{
		PlayMenuSound (MENU_SOUND_CANCEL);
		return FALSE;
	}

	if (PulsedInputState.menu[KEY_MENU_UP])
	{
		pRS->selIdx = (pRS->selIdx + PD15_RUMOR_COUNT - 1) % PD15_RUMOR_COUNT;
		PlayMenuSound (MENU_SOUND_MOVE);
		dirty = TRUE;
	}
	else if (PulsedInputState.menu[KEY_MENU_DOWN])
	{
		pRS->selIdx = (pRS->selIdx + 1) % PD15_RUMOR_COUNT;
		PlayMenuSound (MENU_SOUND_MOVE);
		dirty = TRUE;
	}

	if (PulsedInputState.menu[KEY_MENU_SELECT])
		doBuy = TRUE;

	while ((ch = GetNextCharacter ()) != 0)
	{
		if (ch == 27)
		{
			PlayMenuSound (MENU_SOUND_CANCEL);
			return FALSE;
		}
		else if (ch == '\r' || ch == '\n' || ch == ' ')
			doBuy = TRUE;
	}

	if (doBuy)
	{
		const PD15RumorEntry *re = &g_pd15_rumors[pRS->selIdx];
		DWORD flags = GET_GAME_STATE (PD15_FLAGS);
		BOOLEAN alreadyOwned = ((flags & (1u << (unsigned)pRS->selIdx)) != 0u);
		COUNT melCr = MAKE_WORD (
				GET_GAME_STATE (MELNORME_CREDIT0),
				GET_GAME_STATE (MELNORME_CREDIT1));

		if (!alreadyOwned && melCr < PD15_RUMOR_COST_CR && !optInfiniteCredits)
		{
			PlayMenuSound (MENU_SOUND_FAILURE);
			snprintf (pRS->statusBanner, sizeof pRS->statusBanner,
					"NEED 50 Cr (%u Cr HELD) - SELL BIO OR COMMODITIES TO KRELL",
					(unsigned)melCr);
			pRS->statusOk = FALSE;
		}
		else
		{
			BOOLEAN paid = TRUE;
			if (!alreadyOwned && g_pd15_rumor_spend_credits)
				paid = (*g_pd15_rumor_spend_credits) (PD15_RUMOR_COST_CR);
			if (paid)
			{
				if (!alreadyOwned)
					SET_GAME_STATE (PD15_FLAGS, flags | (1u << (unsigned)pRS->selIdx));
				PD15_GrantKnowledge (re->grantsMask);
				PlayMenuSound (MENU_SOUND_SUCCESS);
				if (re->poiId >= 0 && PD15_IsSiteDiscovered (re->poiId) && re->payoffText[0])
				{
					PD15_ScanAndPinLeads (re->payoffText, "TRADER KRELL");
					snprintf (pRS->lastVoiceClip, sizeof pRS->lastVoiceClip,
							"addons/pale-door-voices/base/comm/pd15/payoff_%02d.ogg", re->id);
					pRS->lastVoiceText = re->payoffText;
					snprintf (pRS->statusBanner, sizeof pRS->statusBanner,
							"POST-VISIT PAYOFF UNLOCKED! PRESS ESC FOR VOICED REPLY");
				}
				else
				{
					PD15_ScanAndPinLeads (re->rumorText, "TRADER KRELL");
					snprintf (pRS->lastVoiceClip, sizeof pRS->lastVoiceClip,
							"addons/pale-door-voices/base/comm/pd15/rumor_%02d.ogg", re->id);
					pRS->lastVoiceText = re->rumorText;
					snprintf (pRS->statusBanner, sizeof pRS->statusBanner,
							alreadyOwned
									? "WHISPER #%02d QUEUED - PRESS ESC TO HEAR KRELL SPEAK IT"
									: "UNSEALED WHISPER #%02d (-50 Cr) - LEADS PINNED TO STARMAP!",
							pRS->selIdx + 1);
				}
				pRS->statusOk = TRUE;
			}
		}
		dirty = TRUE;
	}

	if (dirty)
		pd15_rumor_render (pRS);

	SleepThread (ONE_SECOND / 30);
	return TRUE;
}

void
PD15_ShowRumorMarketScreen (void)
{
	CONTEXT OldContext;
	RECT old_r;
	PD15RumorUIState rs;

	memset (&rs, 0, sizeof rs);
	rs.InputFunc = pd15_rumor_do_input;
	snprintf (rs.lastVoiceClip, sizeof rs.lastVoiceClip,
			"addons/pale-door-voices/base/comm/pd15/rumor_open.ogg");
	rs.lastVoiceText = "Welcome to the Deep-Rim Rumor Market, Captain! Twelve choice whispers from across the Drift -- some dead accurate with star coordinates, some gloriously unreliable, and a few worth revisiting after you see the site for yourself!";

	OldContext = SetContext (ScreenContext);
	GetContextClipRect (&old_r);
	SetContextClipRect (NULL);
	LoadIntoExtraScreen (NULL);

	g_pd15_in_rumor_market = TRUE;
	EnterCharacterMode ();
	FlushInput ();
	while (GetNextCharacter () != 0) {}
	pd15_rumor_render (&rs);
	SetMenuSounds (MENU_SOUND_NONE, MENU_SOUND_NONE);
	DoInput (&rs, TRUE);
	ExitCharacterMode ();
	g_pd15_in_rumor_market = FALSE;

	DrawFromExtraScreen (NULL);
	SetContextClipRect (&old_r);
	SetContext (OldContext);
	FlushInput ();
	while (GetNextCharacter () != 0) {}

	if (rs.lastVoiceClip[0] && rs.lastVoiceText)
		PD15_SpeakTrack (rs.lastVoiceClip, rs.lastVoiceText);
}

static void
pd15_krell_rumor_cb (RESPONSE_REF R)
{
	(void)R;
	PD15_ShowRumorMarketScreen ();
	if (g_pd15_rumor_return)
		(*g_pd15_rumor_return) (PD15_R_RUMOR_BACK);
}

void
PD15_OfferKrellRumorMarket (RESPONSE_FUNC returnFunc,
		BOOLEAN (*spendCreditsFn) (int cost))
{
	static char openLbl[] = "Open Krell's Drift Rumor Market (12 Whispers, 50 Cr each)...";
	if (!returnFunc)
		return;
	PD15_MarkFactionMet (PD15_FAC_MELNORME);
	g_pd15_rumor_return = returnFunc;
	g_pd15_rumor_spend_credits = spendCreditsFn;
	DoResponsePhrase (PD15_R_RUMOR_OPEN, pd15_krell_rumor_cb, openLbl);
}

/* ==================== 4. 56 FRONTIER SITES (5 LORE TRAILS + 36 POIS) & 14 BIOMES ==================== */

BOOLEAN
PD15_HasFrontierSiteAtStar (int ux10, int uy10)
{
	int i;
	for (i = 0; i < PD15_SITE_COUNT; ++i)
	{
		if (g_pd15_sites[i].ux10 == ux10 && g_pd15_sites[i].uy10 == uy10)
			return TRUE;
	}
	return FALSE;
}

int
PD15_FindFrontierSite (int ux10, int uy10, int planetIdx)
{
	int i;
	for (i = 0; i < PD15_SITE_COUNT; ++i)
	{
		if (g_pd15_sites[i].ux10 == ux10
				&& g_pd15_sites[i].uy10 == uy10
				&& g_pd15_sites[i].planetIdx == planetIdx)
			return i;
	}
	return -1;
}

BOOLEAN
PD15_GetFrontierSiteCoords (int siteIdx, int *outUx10, int *outUy10, int *outPlanetIdx)
{
	if (siteIdx < 0 || siteIdx >= PD15_SITE_COUNT)
		return FALSE;
	if (outUx10) *outUx10 = g_pd15_sites[siteIdx].ux10;
	if (outUy10) *outUy10 = g_pd15_sites[siteIdx].uy10;
	if (outPlanetIdx) *outPlanetIdx = g_pd15_sites[siteIdx].planetIdx;
	return TRUE;
}

static int
pd15_world_index (const SOLARSYS_STATE *solarSys, const PLANET_DESC *world)
{
	if (!solarSys || !world)
		return -1;
	if (world >= &solarSys->PlanetDesc[0]
			&& world < &solarSys->PlanetDesc[MAX_PLANETS])
		return (int)(world - &solarSys->PlanetDesc[0]);
	return -1;
}

BOOLEAN
PD15_FormatBiomeReport (const char *planetTypeName, char *buf, size_t cap)
{
	int i;
	if (!planetTypeName || !buf || cap < 64)
		return FALSE;
	for (i = 0; i < PD15_BIOME_COUNT; ++i)
	{
		if (strcmp (g_pd15_biomes[i].biomeName, planetTypeName) == 0)
		{
			snprintf (buf, cap,
					"RICH FRONTIER BIOME SURVEY -- %s\n\n%s\n\n%s",
					g_pd15_biomes[i].biomeName,
					g_pd15_biomes[i].surfaceDesc,
					g_pd15_biomes[i].xenofauna);
			return TRUE;
		}
	}
	return FALSE;
}

static const char *
pd15_get_world_biome_name (const PLANET_DESC *world)
{
	BYTE ptype;
	if (!world)
		return NULL;
	ptype = (BYTE)(world->data_index & ~PLANET_SHIELDED);
	if (ptype >= NUMBER_OF_PLANET_TYPES)
		return NULL;
	return GAME_STRING (PLANET_NUMBER_BASE + ptype);
}

void
PD15_PrepareFrontierOrbital (SOLARSYS_STATE *solarSys, const PLANET_DESC *world)
{
	int pIdx, sIdx;
	const char *bname;
	char dummy[128];

	if (!solarSys || !world || !CurStarDescPtr)
		return;
	if (CurStarDescPtr->Index != 0)
		return; /* Never touch plot systems! */
	if (solarSys->PlanetSideFrame[1] != 0)
		return; /* Preserve any custom generator landmark frame */

	pIdx = pd15_world_index (solarSys, world);
	if (pIdx < 0)
		return;

	sIdx = PD15_FindFrontierSite (CurStarDescPtr->star_pt.x,
			CurStarDescPtr->star_pt.y, pIdx);
	if (sIdx >= 0)
	{
		const PD15FrontierSite *site = &g_pd15_sites[sIdx];
		RESOURCE spriteRes = (site->kind == 1)
				? RUINS_MASK_PMAP_ANIM
				: ((site->id & 1) ? WRECK_MASK_PMAP_ANIM : MONUMENT_MASK_PMAP_ANIM);
		if (!solarSys->SysInfo.PlanetInfo.LanderFont)
			LoadStdLanderFont (&solarSys->SysInfo.PlanetInfo);
		solarSys->PlanetSideFrame[1] =
				CaptureDrawable (LoadGraphic (spriteRes));
		return;
	}

	if (pIdx == 0)
	{
		bname = pd15_get_world_biome_name (world);
		if (bname && PD15_FormatBiomeReport (bname, dummy, sizeof dummy))
		{
			if (!solarSys->SysInfo.PlanetInfo.LanderFont)
				LoadStdLanderFont (&solarSys->SysInfo.PlanetInfo);
			solarSys->PlanetSideFrame[1] =
					CaptureDrawable (LoadGraphic (BURV_BCS_MASK_PMAP_ANIM));
		}
	}
}

COUNT
PD15_GenerateFrontierEnergy (const SOLARSYS_STATE *solarSys,
		const PLANET_DESC *world, COUNT whichNode, NODE_INFO *info)
{
	int pIdx, sIdx;
	const char *bname;
	char dummy[128];

	if (!solarSys || !world || !CurStarDescPtr)
		return 0;
	if (CurStarDescPtr->Index != 0)
		return 0; /* Never touch plot systems! */

	pIdx = pd15_world_index (solarSys, world);
	if (pIdx < 0)
		return 0;

	/* 1. Authored Frontier Site (20 Lore Trail nodes + 36 One-Off POIs) */
	sIdx = PD15_FindFrontierSite (CurStarDescPtr->star_pt.x,
			CurStarDescPtr->star_pt.y, pIdx);
	if (sIdx >= 0)
	{
		return GenerateRandomNodes (&solarSys->SysInfo, ENERGY_SCAN, 1,
				0, whichNode, info);
	}

	/* 2. Rich Frontier Biome Ecological Beacon on any of the 14 named biomes (rocky planet 0) */
	if (pIdx == 0)
	{
		bname = pd15_get_world_biome_name (world);
		if (bname && PD15_FormatBiomeReport (bname, dummy, sizeof dummy))
		{
			return GenerateRandomNodes (&solarSys->SysInfo, ENERGY_SCAN, 1,
					0, whichNode, info);
		}
	}
	return 0;
}

BOOLEAN
PD15_PickupFrontierEnergy (SOLARSYS_STATE *solarSys, PLANET_DESC *world,
		COUNT whichNode)
{
	int pIdx, sIdx;
	const char *bname;
	char biomeBuf[768];
	(void)whichNode;

	if (!solarSys || !world || !CurStarDescPtr)
		return FALSE;

	pIdx = pd15_world_index (solarSys, world);
	if (pIdx < 0)
		return FALSE;

	sIdx = PD15_FindFrontierSite (CurStarDescPtr->star_pt.x,
			CurStarDescPtr->star_pt.y, pIdx);
	if (sIdx >= 0)
	{
		const PD15FrontierSite *site = &g_pd15_sites[sIdx];
		BOOLEAN firstTime = !PD15_IsSiteDiscovered (site->id);
		if (firstTime && site->id >= 0 && site->id < 56)
		{
			pd15_mark_site_discovered (site->id);
			if (site->ruBonus > 0)
				DeltaSISGauges (0, 0, site->ruBonus);
		}
		if (site->kind == 1)
		{
			char banner[64];
			switch (site->trailId)
			{
				case 1: PD15_GrantKnowledge (PD15_KNOW_CONCORD | PD15_KNOW_UTWIG | PD15_KNOW_DRUUGE | PD15_KNOW_SUPOX | PD15_KNOW_TALLY); break;
				case 2: PD15_GrantKnowledge (PD15_KNOW_PRECURSOR); break;
				case 3: PD15_GrantKnowledge (PD15_KNOW_URQUAN | PD15_KNOW_FIRST_HUSH); break;
				case 4: PD15_GrantKnowledge (PD15_KNOW_FIRST_HUSH); break;
				case 5: PD15_GrantKnowledge (PD15_KNOW_ARILOU | PD15_KNOW_FIRST_HUSH); break;
				default: break;
			}
			snprintf (banner, sizeof banner, "LORE TRAIL %d-%d (+%d RU)",
					site->trailId, site->chapter, site->ruBonus);
			DrawSISMessage (banner);
		}
		else
		{
			char banner[64];
			if (site->id == 3)
				PD15_GrantKnowledge (PD15_KNOW_CONCORD);
			else if (site->id == 6)
				PD15_GrantKnowledge (PD15_KNOW_TALLY | PD15_KNOW_CHMMR | PD15_KNOW_CONCORD);
			else if (site->id == 9)
				PD15_GrantKnowledge (PD15_KNOW_ARILOU | PD15_KNOW_FIRST_HUSH);
			else if (site->id == 55)
				PD15_GrantKnowledge (PD15_KNOW_KESH | PD15_KNOW_CONCORD);
			snprintf (banner, sizeof banner, "FRONTIER SITE (+%d RU)",
					site->ruBonus);
			DrawSISMessage (banner);
		}
		PD15_ScanAndPinLeads (site->reportText, "LORE TRAIL");
		UnbatchGraphics ();
		DoCustomDiscoveryReport (MenuSounds, site->reportText);
		BatchGraphics ();
		return TRUE;
	}

	/* Rich Frontier Biome Survey readout */
	bname = pd15_get_world_biome_name (world);
	if (bname && PD15_FormatBiomeReport (bname, biomeBuf, sizeof biomeBuf))
	{
		char banner[64];
		snprintf (banner, sizeof banner, "BIOME: %s", bname);
		DrawSISMessage (banner);
		UnbatchGraphics ();
		DoCustomDiscoveryReport (MenuSounds, biomeBuf);
		BatchGraphics ();
		return TRUE;
	}

	return FALSE;
}

/* ==================== 5. PALE DRIFT v0.28: LORE TRAIL HELPERS & LIVING ENCOUNTERS ==================== */

static int g_pd16_active_tether_boss = 0;

int
PD16_GetActiveTetherBossId (void)
{
	return g_pd16_active_tether_boss;
}

void
PD16_SetActiveTetherBossId (int id)
{
	g_pd16_active_tether_boss = (id >= 0 && id <= 3) ? id : 0;
}

int
PD15_GetTrailProgress (int trailId)
{
	int i, n = 0;
	if (trailId < 1 || trailId > 5)
		return 0;
	for (i = 0; i < PD15_SITE_COUNT; ++i)
	{
		if (g_pd15_sites[i].kind == 1
				&& g_pd15_sites[i].trailId == trailId
				&& PD15_IsSiteDiscovered (g_pd15_sites[i].id))
			++n;
	}
	return n;
}

BOOLEAN
PD15_IsTrailComplete (int trailId)
{
	return (PD15_GetTrailProgress (trailId) >= 4) ? TRUE : FALSE;
}

void
PD15_CompleteTrailSites (int trailId)
{
	int i;
	for (i = 0; i < PD15_SITE_COUNT; ++i)
	{
		if (g_pd15_sites[i].kind == 1
				&& (trailId == 0 || g_pd15_sites[i].trailId == trailId))
		{
			pd15_mark_site_discovered (g_pd15_sites[i].id);
		}
	}
	PD15_GrantKnowledge (PD15_KNOW_CONCORD | PD15_KNOW_PRECURSOR
			| PD15_KNOW_URQUAN | PD15_KNOW_FIRST_HUSH | PD15_KNOW_ARILOU
			| PD15_KNOW_DRUUGE | PD15_KNOW_UTWIG | PD15_KNOW_SUPOX | PD15_KNOW_KESH);
	PD15_RebuildLeadsFromState ();
}

int
PD16_GetTrailsPaidCount (void)
{
	int n = 0;
	if (PD16_HAS (PD16_TRAIL1_KRAG) && PD16_HAS (PD16_TRAIL1_SOLA)) ++n;
	if (PD16_HAS (PD16_TRAIL2_VAELORR)) ++n;
	if (PD16_HAS (PD16_TRAIL3_KAEL)) ++n;
	if (PD16_HAS (PD16_TRAIL4_DELIVERED)) ++n;
	if (PD16_HAS (PD16_TRAIL5_LALEEL)) ++n;
	return n;
}

static void
pd16_record_bonus_requiem (void)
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
pd16_draw_box_border (const RECT *r, Color col)
{
	RECT ed;
	SetContextForeGroundColor (col);
	ed = *r; ed.extent.height = RES_SCALE (1); DrawFilledRectangle (&ed);
	ed.corner.y = r->corner.y + r->extent.height - RES_SCALE (1); DrawFilledRectangle (&ed);
	ed = *r; ed.extent.width = RES_SCALE (1); DrawFilledRectangle (&ed);
	ed.corner.x = r->corner.x + r->extent.width - RES_SCALE (1); DrawFilledRectangle (&ed);
}

static int
pd16_run_3choice_modal (const char *header, const char *subline,
		const char *intro1, const char *intro2,
		const char *voiceClip, const char *voiceSubtitle,
		Color borderCol, Color accentCol,
		const char *optTitle[3], const char *optSub[3], const char *optTag[3])
{
	CONTEXT oldCtx = SetContext (SpaceContext);
	RECT clipR, box, optR;
	TEXT t;
	int sel = 0, i, frames = 0;
	BOOLEAN decided = FALSE;

	GetContextClipRect (&clipR);
	LoadIntoExtraScreen (&clipR);
	FlushInput ();
	EnterCharacterMode ();

	if (voiceClip && voiceClip[0])
	{
		StopTrack ();
		PD15_SpeakTrack (voiceClip, voiceSubtitle ? voiceSubtitle : header);
		PlayTrack ();
	}

	while (!decided && !(GLOBAL (CurrentActivity) & CHECK_ABORT))
	{
		TimeCount t0 = GetTimeCounter ();
		UniChar ch;
		++frames;

		BatchGraphics ();
		box.corner.x = RES_SCALE (6);
		box.corner.y = RES_SCALE (6);
		box.extent.width = SIS_SCREEN_WIDTH - RES_SCALE (12);
		box.extent.height = SIS_SCREEN_HEIGHT - RES_SCALE (12);
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x07, 0x0A, 0x16, 0xFF));
		DrawFilledRectangle (&box);
		pd16_draw_box_border (&box, borderCol);

		SetContextFont (TinyFontBold);
		t.CharCount = (COUNT)~0;
		t.align = ALIGN_CENTER;
		t.baseline.x = SIS_SCREEN_WIDTH >> 1;
		t.baseline.y = RES_SCALE (20);
		t.pStr = (UNICODE *)header;
		SetContextForeGroundColor (accentCol);
		font_DrawText (&t);

		SetContextFont (TinyFont);
		t.baseline.y = RES_SCALE (31);
		t.pStr = (UNICODE *)subline;
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
		font_DrawText (&t);

		t.baseline.y = RES_SCALE (42);
		t.pStr = (UNICODE *)intro1;
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0xE2, 0xE8, 0xF0, 0xFF));
		font_DrawText (&t);

		t.baseline.y = RES_SCALE (52);
		t.pStr = (UNICODE *)intro2;
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0xCB, 0xD5, 0xE1, 0xFF));
		font_DrawText (&t);

		for (i = 0; i < 3; ++i)
		{
			char titleLine[96];
			optR.corner.x = RES_SCALE (12);
			optR.corner.y = RES_SCALE (60 + i * 38);
			optR.extent.width = SIS_SCREEN_WIDTH - RES_SCALE (24);
			optR.extent.height = RES_SCALE (34);
			SetContextForeGroundColor (sel == i
					? BUILD_COLOR_RGBA (0x12, 0x26, 0x3A, 0xFF)
					: BUILD_COLOR_RGBA (0x0C, 0x12, 0x22, 0xFF));
			DrawFilledRectangle (&optR);
			pd16_draw_box_border (&optR, sel == i
					? accentCol
					: BUILD_COLOR_RGBA (0x33, 0x41, 0x55, 0xFF));

			t.align = ALIGN_LEFT;
			t.baseline.x = RES_SCALE (18);
			t.baseline.y = optR.corner.y + RES_SCALE (11);
			snprintf (titleLine, sizeof titleLine, "%s[%d] %s",
					sel == i ? "> " : "  ", i + 1, optTitle[i]);
			t.pStr = titleLine;
			SetContextForeGroundColor (sel == i
					? accentCol
					: BUILD_COLOR_RGBA (0xE2, 0xE8, 0xF0, 0xFF));
			font_DrawText (&t);

			t.baseline.y = optR.corner.y + RES_SCALE (21);
			t.pStr = (UNICODE *)optSub[i];
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
			font_DrawText (&t);

			t.baseline.y = optR.corner.y + RES_SCALE (30);
			t.pStr = (UNICODE *)optTag[i];
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF));
			font_DrawText (&t);
		}

		t.align = ALIGN_CENTER;
		t.baseline.x = SIS_SCREEN_WIDTH >> 1;
		t.baseline.y = SIS_SCREEN_HEIGHT - RES_SCALE (13);
		t.pStr = "UP/DOWN OR 1/2/3  |  ENTER: CONFIRM";
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0xE2, 0xE8, 0xF0, 0xFF));
		font_DrawText (&t);
		UnbatchGraphics ();

		UpdateInputState ();
		pd5_test_on_input_frame ();
		if (frames > 8)
		{
			if (PulsedInputState.menu[KEY_MENU_UP])
			{
				sel = (sel + 2) % 3;
				PlayMenuSound (MENU_SOUND_MOVE);
			}
			else if (PulsedInputState.menu[KEY_MENU_DOWN])
			{
				sel = (sel + 1) % 3;
				PlayMenuSound (MENU_SOUND_MOVE);
			}
			else if (PulsedInputState.menu[KEY_MENU_SELECT])
			{
				decided = TRUE;
			}
			else if (PulsedInputState.menu[KEY_MENU_CANCEL])
			{
				sel = 0;
				decided = TRUE;
			}
			while ((ch = GetNextCharacter ()) != 0)
			{
				if (ch == '1') { sel = 0; decided = TRUE; }
				else if (ch == '2') { sel = 1; decided = TRUE; }
				else if (ch == '3') { sel = 2; decided = TRUE; }
			}
		}
		else
		{
			while (GetNextCharacter () != 0)
				;
		}
		SleepThreadUntil (t0 + ONE_SECOND / 30);
	}

	ExitCharacterMode ();
	FlushInput ();
	DrawFromExtraScreen (&clipR);
	SetContext (oldCtx);
	return sel;
}

int
PD16_RunHollowedEncounter (void)
{
	const char *optTitle[3] = {
		"LEAVE REFUGE HIDDEN",
		"SHARE 15 FUEL FOR REQUIEM",
		"EVACUATE 42 FAMILIES TO LANTERN"
	};
	const char *optSub[3] = {
		"SCRUB BEACON FOR SECRET QUIET-LANE CHART",
		"WARM HYDROPONICS FOR 3 WINTERS (-15 FUEL)",
		"BOARD SHUTTLE BAYS -> CARETAKER LALEEL"
	};
	const char *optTag[3] = {
		"REWARD: PERMANENT -1 ECHO + 500 RU",
		"REWARD: UNCORRUPTED REQUIEM + 900 RU",
		"REWARD: +400 NOW, +2200 AT LANTERN"
	};
	int sel;

	PD15_GrantKnowledge (PD15_KNOW_FIRST_HUSH);
	for (;;)
	{
		if (GLOBAL_SIS (FuelOnBoard) <= 15 * FUEL_TANK_SCALE)
			optSub[1] = "INSUFFICIENT FUEL (NEED > 15 FUEL)";
		sel = pd16_run_3choice_modal (
				"LIVING ENCOUNTER: THE HOLLOWED",
				"WHISPER-BAND HAIL FROM A DIMMED SUN",
				"42 FAMILIES LIVE DARK SINCE FIRST HUSH,",
				"BANKING REACTORS SO STILLNESS PASSES BY.",
				"addons/pale-door-voices/base/comm/pd15/hollowed_intro.ogg",
				"Whisper-band hail, quiet keel... do not raise your floodlights! We are the Hollowed -- forty-two border families living dark beneath this frosted sun since the First Hush.",
				BUILD_COLOR_RGBA (0x38, 0xBD, 0xF8, 0xFF),
				BUILD_COLOR_RGBA (0x7D, 0xD3, 0xFC, 0xFF),
				optTitle, optSub, optTag);
		if (sel == 1 && GLOBAL_SIS (FuelOnBoard) <= 15 * FUEL_TANK_SCALE)
		{
			PlayMenuSound (MENU_SOUND_FAILURE);
			DrawSISMessage ("NEED MORE THAN 15 FUEL TO SHARE");
			continue;
		}
		break;
	}

	if (sel == 0)
	{
		PD16_SET_FIELD (PD16_HOLLOWED_SHIFT, PD16_HOLLOWED_MASK, PD16_HOLLOWED_HIDDEN);
		DeltaSISGauges (0, 0, 500);
		DrawSISMessage ("HOLLOWED KEPT HIDDEN (-1 ECHO, +500 RU)");
		StopTrack ();
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/hollowed_hidden.ogg",
				"Bless your gentle helm. Take our quiet-lane bearings so your hull slips softer through the cold -- our children will sleep undisturbed beneath the frost tonight.");
		PlayTrack ();
		return PD16_HOLLOWED_HIDDEN;
	}
	else if (sel == 1)
	{
		DWORD fuelCost = 15 * FUEL_TANK_SCALE;
		DeltaSISGauges (0, -(SIZE)fuelCost, 900);
		pd16_record_bonus_requiem ();
		PD16_SET_FIELD (PD16_HOLLOWED_SHIFT, PD16_HOLLOWED_MASK, PD16_HOLLOWED_SUPPLIED);
		DrawSISMessage ("HOLLOWED SUPPLIED! +REQUIEM +900 RU");
		StopTrack ();
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/hollowed_supply.ogg",
				"Warm reactor fuel for three whole winters! Take the uncorrupted Black-Box Requiem our elders recorded the night this sun dimmed, along with our hand-polished drift crystals.");
		PlayTrack ();
		return PD16_HOLLOWED_SUPPLIED;
	}
	else
	{
		PD16_SET_FIELD (PD16_HOLLOWED_SHIFT, PD16_HOLLOWED_MASK, PD16_HOLLOWED_EVACUATED);
		DeltaSISGauges (0, 0, 400);
		DrawSISMessage ("42 HOLLOWED FAMILIES ABOARD -> LANTERN!");
		StopTrack ();
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/hollowed_evac.ogg",
				"All forty-two families are aboard your shuttle bays! Set course for Caretaker Laleel at The Lantern whenever you pass through safe space.");
		PlayTrack ();
		return PD16_HOLLOWED_EVACUATED;
	}
}

int
PD16_RunKeshEncounter (void)
{
	char buySub[72];
	const char *optTitle[3] = {
		"FIGHT KESH RAIDERS FOR THE REQUIEM!",
		"BUY STOLEN REQUIEM (1200 RU)",
		"STRIKE FRONTIER SALVAGE TRUCE"
	};
	const char *optSub[3];
	const char *optTag[3] = {
		"LIVE HD BATTLE -> WIN: +REQUIEM +1500 RU",
		"PEACEFUL BUY -> +REQUIEM (NO COMBAT)",
		"KESH SPARE DOMES -> +600 RU + STAR LEAD"
	};
	int sel;

	if (GLOBAL_SIS (ResUnits) >= 1200)
		snprintf (buySub, sizeof buySub, "PAY RASK 1200 RU (YOU HAVE %u RU)",
				(unsigned)GLOBAL_SIS (ResUnits));
	else
		snprintf (buySub, sizeof buySub, "INSUFFICIENT RU (NEED 1200, HAVE %u)",
				(unsigned)GLOBAL_SIS (ResUnits));
	optSub[0] = "INTERCEPT 2 CRUISERS & SAVE BLACK BOX";
	optSub[1] = buySub;
	optSub[2] = "SPLIT DARK LANES & SPARE THE HOLLOWED";

	PD15_GrantKnowledge (PD15_KNOW_KESH | PD15_KNOW_CONCORD);
	for (;;)
	{
		sel = pd16_run_3choice_modal (
				"LIVING ENCOUNTER: KESH SALVAGE CLANS",
				"SALVAGE CAPTAIN RASK -- RAIDER CLAIM",
				"KESH RAIDERS PRIED A BLACK-BOX REQUIEM",
				"OFF A DIMMED RELAY. YOUR MOVE, CAPTAIN:",
				"addons/pale-door-voices/base/comm/pd15/kesh_intro.ogg",
				"Hold right there, shiny Orion flagship! Salvage Captain Rask of the Kesh Salvage Clans, and you are drifting across our frost-claim!",
				BUILD_COLOR_RGBA (0xFB, 0x92, 0x3C, 0xFF),
				BUILD_COLOR_RGBA (0xFD, 0xBA, 0x74, 0xFF),
				optTitle, optSub, optTag);
		if (sel == 1 && GLOBAL_SIS (ResUnits) < 1200)
		{
			PlayMenuSound (MENU_SOUND_FAILURE);
			DrawSISMessage ("NEED 1200 RU TO BUY REQUIEM");
			continue;
		}
		break;
	}

	if (sel == 0)
	{
		StopTrack ();
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/kesh_fight.ogg",
				"Big talk from a hero carrying Precursor paint! All Kesh cutters, lock plasma arcs and strip that flagship down to scrap!");
		PlayTrack ();
		return 1; /* Caller launches live HD battle against 2 Kesh raiders! */
	}
	else if (sel == 1)
	{
		DeltaSISGauges (0, 0, -1200);
		pd16_record_bonus_requiem ();
		PD16_SET_FIELD (PD16_KESH_SHIFT, PD16_KESH_MASK, PD16_KESH_BOUGHT);
		DrawSISMessage ("BOUGHT REQUIEM FROM KESH (-1200 RU)");
		StopTrack ();
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/kesh_buy.ogg",
				"Twelve hundred RU counted clean -- tossing the uncracked Black-Box Requiem straight into your cargo bay!");
		PlayTrack ();
		return 2;
	}
	else
	{
		PD16_SET_FIELD (PD16_KESH_SHIFT, PD16_KESH_MASK, PD16_KESH_TRUCE);
		DeltaSISGauges (0, 0, 600);
		PD15_AddStarLead (4911, 180, "HOLLOWED REFUGE LEAD", "CAPT. RASK");
		DrawSISMessage ("KESH SALVAGE TRUCE! (+600 RU)");
		StopTrack ();
		PD15_SpeakTrack ("addons/pale-door-voices/base/comm/pd15/kesh_truce.ogg",
				"Deal -- the Kesh Clans will leave every Hollowed dome and Requiem recorder untouched, and we will spot you six hundred RU!");
		PlayTrack ();
		return 3;
	}
}

int
PD15_GetDiscoveredArchiveCount (void)
{
	int i, n = 0;
	for (i = 0; i < PD15_SITE_COUNT; ++i)
	{
		if (PD15_IsSiteDiscovered (g_pd15_sites[i].id))
			++n;
	}
	return n;
}

BOOLEAN
PD15_GetDiscoveredArchiveByIndex (int idx,
		int *outKind, int *outTrailId, int *outChapter,
		int *outUx10, int *outUy10,
		const char **outStarName, const char **outTitle,
		const char **outReportText)
{
	int pass, i, cur = 0;
	if (idx < 0)
		return FALSE;
	/* Pass 0: Lore Trail logs (kind == 1), Pass 1: Frontier POIs (kind == 2) */
	for (pass = 0; pass < 2; ++pass)
	{
		int wantKind = (pass == 0) ? 1 : 2;
		for (i = 0; i < PD15_SITE_COUNT; ++i)
		{
			if (g_pd15_sites[i].kind != wantKind)
				continue;
			if (!PD15_IsSiteDiscovered (g_pd15_sites[i].id))
				continue;
			if (cur == idx)
			{
				if (outKind) *outKind = g_pd15_sites[i].kind;
				if (outTrailId) *outTrailId = g_pd15_sites[i].trailId;
				if (outChapter) *outChapter = g_pd15_sites[i].chapter;
				if (outUx10) *outUx10 = g_pd15_sites[i].ux10;
				if (outUy10) *outUy10 = g_pd15_sites[i].uy10;
				if (outStarName) *outStarName = g_pd15_sites[i].starName;
				if (outTitle) *outTitle = g_pd15_sites[i].title;
				if (outReportText) *outReportText = g_pd15_sites[i].reportText;
				return TRUE;
			}
			++cur;
		}
	}
	return FALSE;
}


