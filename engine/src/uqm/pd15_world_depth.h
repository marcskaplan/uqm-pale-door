/* Pale Drift v0.27 — World Depth Engine Layer:
 *  - Interactive 14-Faction Gossip Menus (Ally, Rival, Misconception, Frontier Rumor)
 *  - Escort / Mirror / Echo / Cunning / Requiem / Border-Tension / Moral-Clock Reactive Greetings
 *  - Trader Krell's 12-Item Rumor Market (True, Unreliable & Delayed-Payoff Rumors)
 *  - 5 Multi-Planet Lore Trails (20 Logs) + 36 Authored One-Off Frontier POIs (56 Stars)
 *  - 14 Rich Frontier Biome Surface Reports & Unique Xenofauna Blurbs
 */
#ifndef UQM_PD15_WORLD_DEPTH_H_
#define UQM_PD15_WORLD_DEPTH_H_

#include "libs/compiler.h"
#include "commglue.h"
#include "planets/planets.h"

typedef enum {
	PD15_FAC_ARILOU = 0,
	PD15_FAC_MELNORME,
	PD15_FAC_SPATHI,
	PD15_FAC_DRUUGE,
	PD15_FAC_UTWIG,
	PD15_FAC_SUPOX,
	PD15_FAC_UMGAH,
	PD15_FAC_CHMMR,
	PD15_FAC_SYREEN,
	PD15_FAC_URQUAN,
	PD15_FAC_KOHRAH,
	PD15_FAC_ORZ,
	PD15_FAC_SLYLANDRO,
	PD15_FAC_PKUNK,
	PD15_FAC_COUNT
} PD15FactionId;

/* Timed subtitle + Neural AI voice speech helpers */
extern void PD15_Speak (const char *text);
extern void PD15_SpeakTrack (const char *trackPath, const char *text);

/* Auto-Pinned StarMap Coordinate Leads (populated whenever aliens or logs share coordinates) */
extern void PD15_AddStarLead (int ux10, int uy10, const char *label, const char *source);
extern void PD15_ScanAndPinLeads (const char *text, const char *source);
extern BOOLEAN PD15_GetStarLead (int ux10, int uy10,
		const char **outLabel, const char **outSource);
extern int PD15_GetStarLeadCount (void);
extern BOOLEAN PD15_GetStarLeadByIndex (int idx, int *outStarIdx, int *outUx10, int *outUy10,
		const char **outLabel, const char **outSource);

/* Interactive Faction Gossip Menu (call in any faction's main response function) */
extern void PD15_OfferGossip (PD15FactionId fac, RESPONSE_FUNC returnFunc);

/* Reactive Escort / Mirror / Echo / Cunning / Moral-Clock Greeting Addendum */
extern void PD15_AppendReactiveGreeting (PD15FactionId fac);

/* Trader Krell's 12-Item Visual Rumor Market (call in melnorm.c main menu) */
extern void PD15_OfferKrellRumorMarket (RESPONSE_FUNC returnFunc,
		BOOLEAN (*spendCreditsFn) (int cost));
extern void PD15_ShowRumorMarketScreen (void);
extern BOOLEAN PD15_IsInRumorMarket (void);

/* 56 Authored Frontier Sites (5 Lore Trails + 36 One-Off POIs) & 14 Biome Reports */
extern BOOLEAN PD15_HasFrontierSiteAtStar (int ux10, int uy10);
extern int PD15_FindFrontierSite (int ux10, int uy10, int planetIdx);
extern BOOLEAN PD15_GetFrontierSiteCoords (int siteIdx, int *outUx10, int *outUy10, int *outPlanetIdx);
extern void PD15_PrepareFrontierOrbital (SOLARSYS_STATE *solarSys,
		const PLANET_DESC *world);
extern COUNT PD15_GenerateFrontierEnergy (const SOLARSYS_STATE *solarSys,
		const PLANET_DESC *world, COUNT whichNode, NODE_INFO *info);
extern BOOLEAN PD15_PickupFrontierEnergy (SOLARSYS_STATE *solarSys,
		PLANET_DESC *world, COUNT whichNode);

/* Biome Surface Report & Xenofauna Blurb lookup (returns NULL if not one of 14 Rich Biomes) */
extern BOOLEAN PD15_FormatBiomeReport (const char *planetTypeName, char *buf, size_t cap);

/* Non-linear campaign knowledge bitmask: prevents the Captain from asking about
 * people, factions, or historical events they have not met or learned about yet. */
#define PD15_KNOW_NONE        (0u)
#define PD15_KNOW_ARILOU      (1u << 0)
#define PD15_KNOW_MELNORME    (1u << 1)
#define PD15_KNOW_SPATHI      (1u << 2)
#define PD15_KNOW_DRUUGE      (1u << 3)
#define PD15_KNOW_UTWIG       (1u << 4)
#define PD15_KNOW_SUPOX       (1u << 5)
#define PD15_KNOW_UMGAH       (1u << 6)
#define PD15_KNOW_CHMMR       (1u << 7)
#define PD15_KNOW_SYREEN      (1u << 8)
#define PD15_KNOW_URQUAN      (1u << 9)
#define PD15_KNOW_KOHRAH      (1u << 10)
#define PD15_KNOW_ORZ         (1u << 11)
#define PD15_KNOW_TAALO       (1u << 12)
#define PD15_KNOW_PRECURSOR   (1u << 13)
#define PD15_KNOW_MIRROR      (1u << 14)
#define PD15_KNOW_CONCORD     (1u << 15)
#define PD15_KNOW_FIRST_HUSH  (1u << 16)
#define PD15_KNOW_KESH        (1u << 17)
#define PD15_KNOW_TALLY       (1u << 18)
#define PD15_KNOW_HOLLOWED    (1u << 19)
#define PD15_KNOW_EXILES      (1u << 20)
#define PD15_KNOW_UNDERTOW    (1u << 21)

extern unsigned int PD15_GetKnowledgeMask (void);
extern void PD15_GrantKnowledge (unsigned int mask);
extern BOOLEAN PD15_HasKnowledge (unsigned int anyMask);
extern void PD15_MarkFactionMet (PD15FactionId fac);

/* Progress & Telemetry Counters (for F Log & ?autotest=1 state bridge) */
extern int PD15_GetLoreTrailsFound (void);
extern int PD15_GetPoisFound (void);
extern int PD15_GetGossipHeardCount (void);
extern int PD15_GetRumorsHeardCount (void);
extern BOOLEAN PD15_IsSiteDiscovered (int siteId);
extern BOOLEAN PD15_IsGossipHeard (int gossipIdx);
extern DWORD PD15_GetSiteMaskLo (void);
extern DWORD PD15_GetSiteMaskHi (void);
extern DWORD PD15_GetGossipMaskLo (void);
extern DWORD PD15_GetGossipMaskHi (void);
extern DWORD PD15_GetRumorMask (void);
extern DWORD PD15_GetReactMask (void);
extern void PD15_RebuildLeadsFromState (void);
extern void PD15_ResetSessionCounters (void);

/* Pale Drift v0.28: Lore Trail completion helpers & Living Frontier Encounters */
extern int PD15_GetTrailProgress (int trailId);
extern BOOLEAN PD15_IsTrailComplete (int trailId);
extern void PD15_CompleteTrailSites (int trailId);
extern int PD16_GetTrailsPaidCount (void);
extern int PD16_RunHollowedEncounter (void);
extern int PD16_RunKeshEncounter (void);

/* Pale Drift v0.29: Discovered Lore Trail & Frontier POI Archive reader for F-key Journal */
extern int PD15_GetDiscoveredArchiveCount (void);
extern BOOLEAN PD15_GetDiscoveredArchiveByIndex (int idx,
		int *outKind, int *outTrailId, int *outChapter,
		int *outUx10, int *outUy10,
		const char **outStarName, const char **outTitle,
		const char **outReportText);

#endif /* UQM_PD15_WORLD_DEPTH_H_ */
