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

/* Timed subtitle speech helper (uses UQM nula decoder for crisp paginated text) */
extern void PD15_Speak (const char *text);

/* Interactive Faction Gossip Menu (call in any faction's main response function) */
extern void PD15_OfferGossip (PD15FactionId fac, RESPONSE_FUNC returnFunc);

/* Reactive Escort / Mirror / Echo / Cunning / Moral-Clock Greeting Addendum */
extern void PD15_AppendReactiveGreeting (PD15FactionId fac);

/* Trader Krell's 12-Item Rumor Market (call in melnorm.c main menu) */
extern void PD15_OfferKrellRumorMarket (RESPONSE_FUNC returnFunc);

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

/* Progress & Telemetry Counters (for F Log & ?autotest=1 state bridge) */
extern int PD15_GetLoreTrailsFound (void);
extern int PD15_GetPoisFound (void);
extern int PD15_GetGossipHeardCount (void);
extern int PD15_GetRumorsHeardCount (void);
extern BOOLEAN PD15_IsSiteDiscovered (int siteId);
extern void PD15_ResetSessionCounters (void);

#endif /* UQM_PD15_WORLD_DEPTH_H_ */
