/*
 *  Pale Drift v0.35 ("Living Coalition, Visual Drydock & Two-Way Atlas")
 *
 *  - Living Lantern Armada (8 allied faction ships orbiting Lantern Prime)
 *  - Harmonic Lantern Relay counters & Coalition Distress Signal Modal (3 rescues)
 *  - Visual Lantern Drydock & Outfitter (16-Bay Schematic, 33 Modules, 4 Chassis, Resupply)
 */

#ifndef UQM_PD22_LIVING_DRYDOCK_H_
#define UQM_PD22_LIVING_DRYDOCK_H_

#include "libs/compiler.h"
#include "planets/planets.h"

#if defined(__cplusplus)
extern "C" {
#endif

/* 8 Coalition Armada Ally Bits */
#define PD22_ALLY_VESHARI   (1u << 0)
#define PD22_ALLY_MYCELID   (1u << 1)
#define PD22_ALLY_VANCE     (1u << 2)
#define PD22_ALLY_TAALO     (1u << 3)
#define PD22_ALLY_ARCH      (1u << 4)
#define PD22_ALLY_HOLLOWED  (1u << 5)
#define PD22_ALLY_KESH      (1u << 6)
#define PD22_ALLY_MIRROR    (1u << 7)

/* Coalition & Relay Telemetry */
extern unsigned int PD22_GetCoalitionAllyMask (void);
extern int PD22_GetCoalitionAllyCount (void);
extern int PD22_GetRelayRelitCount (void);
extern int PD22_GetDistressRescuedCount (void);
extern void PD22_SeedCoalitionAllies (unsigned int mask);

/* Living Lantern Armada Renderer (called in solarsys.c IP_frame for SOL_DEFINED) */
extern void PD22_DrawLanternCoalitionArmada (BOOLEAN isInnerSystem,
		BOOLEAN isLanternPrimeInner, const PLANET_DESC *lanternPrime);

/* Coalition Distress Signal Modal (3 frontier rescues) */
extern BOOLEAN PD22_ShowDistressModal (int idx);
extern void PD22_MaybeTriggerDistress (void);
extern BOOLEAN PD22_IsInDistressModal (void);

/* Visual Lantern Drydock & Outfitter (returns TRUE if user pressed 'C' for classic DoOutfit) */
extern BOOLEAN PD22_ShowDrydockScreen (void);
extern BOOLEAN PD22_IsInDrydockScreen (void);

#if defined(__cplusplus)
}
#endif

#endif /* UQM_PD22_LIVING_DRYDOCK_H_ */
