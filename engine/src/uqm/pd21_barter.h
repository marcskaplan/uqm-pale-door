/*
 *  Pale Drift v0.33 ("The Drift Barter Network & Faction-Exclusive Precursor Tech")
 *
 *  - 4 Signature Pale Drift Trade Commodities + Field Hull-Patch Kits (PD21_TRADE_INV)
 *  - 11 Faction-Exclusive Precursor & Alien Flagship Schematics (PD21_FACTION_TECH)
 *  - Voiced Table-Driven Barter Submenus Across 13 Frontier & Under-Space Hubs
 *  - Spoiler-Free 5:TRADE Captain's Journal Directory Query API
 */

#ifndef UQM_PD21_BARTER_H_
#define UQM_PD21_BARTER_H_

#include "libs/compiler.h"
#include "commglue.h"

#if defined(__cplusplus)
extern "C" {
#endif

typedef enum
{
	PD21_COM_VOID_GLASS = 0,       /* Rift-vitrified hull slag (Obsidian Black Worlds / Dimmed Stars / Kesh) */
	PD21_COM_SPORE_AMBER = 1,      /* Living Mycelid bio-resin (Mycelid Chorus) */
	PD21_COM_BELL_BRONZE = 2,      /* Counter-phase acoustic alloy (Cantor Sola / Exile Master Vex) */
	PD21_COM_LATTICE_FILAMENT = 3, /* Precursor phase-crystal (Prism-Diamond Worlds / Under-Space / Architects) */
	PD21_COM_HULL_PATCH = 4,       /* Field Hull-Patch Kit — mends 1 cracked flagship bay anywhere (0 RU) */
	PD21_COM_LANTERN_RELAY = 5,    /* Harmonic Lantern Relay — relights 1 dimmed [STATIC] star (-1 Silence) */
	PD21_COM_COUNT = 6
} PD21_CommodityId;

#define PD21_COM_MAX_STACK 31

typedef enum
{
	PD21_HUB_LALEEL = 0,      /* Caretaker Laleel — The Lantern (500.0 : 500.0) */
	PD21_HUB_KRAG,            /* Factor Krag — Korrak Furnace (947.9 : 256.2) */
	PD21_HUB_RASK,            /* Captain Rask / Kesh — Epsilon Shifting (506.2 : 400.0) */
	PD21_HUB_MYCELID,         /* Mycelid Chorus — Cunning (741.4 : 912.4) */
	PD21_HUB_MARA,            /* Hearth-Elder Mara / Hollowed — Theta Lanthorn (201.1 : 304.3) */
	PD21_HUB_SOLA,            /* Cantor Sola / Chimekeepers — Chimeheart (853.4 : 879.7) */
	PD21_HUB_VEX,             /* Exile Master Vex / Bellwrights — Alpha Cerenkov (022.9 : 366.6) */
	PD21_HUB_NULLNINE,        /* Arch-Scrambler Null-Nine — Beta Orionis (197.8 : 596.8) */
	PD21_HUB_VANCE,           /* Chief Researcher Vance — Echo Vault (412.5 : 377.0) */
	PD21_HUB_ORZ,             /* The Orz — Smiling Reef (358.4 : 817.6) */
	PD21_HUB_ARCHITECTS,      /* Lattice Architects — Lattice Well (058.7 : 084.7) */
	PD21_HUB_VERO,            /* Magistrate Vero — Undertow Court (497.0 : 029.4 / US 368 : 492) */
	PD21_HUB_VAELORR,         /* Archon Vael-Orr — Under-Space Amber Sanctuary (US 500 : 540) */
	PD21_HUB_KRELL,           /* Trader Krell — Melnorme Guild (buys commodities for Credits) */
	PD21_HUB_COUNT
} PD21_HubId;

/* Synthetic RESPONSE_REF range reserved for PD21 Barter submenus (0x7900..0x791F) */
#define PD21_R_BARTER_OPEN   ((RESPONSE_REF)0x7900)
#define PD21_R_BARTER_DEAL0  ((RESPONSE_REF)0x7901)
#define PD21_R_BARTER_BACK   ((RESPONSE_REF)0x791F)

/* 11 Faction-Exclusive Precursor & Alien Hull Schematics (bits 0..10 in PD21_FACTION_TECH) */
#define PD21_FTECH_BAFFLE        (1u << 0)  /* PD8_STEALTH_BAFFLE    — Chief Researcher Vance */
#define PD21_FTECH_COMPRESS      (1u << 1)  /* PD8_UTIL_ORE_COMPRESS — Captain Rask / Factor Krag */
#define PD21_FTECH_CRYO          (1u << 2)  /* PD8_UTIL_BIO_CRYO     — Mycelid Chorus / Hearth-Elder Mara */
#define PD21_FTECH_LULLABY_GUN   (1u << 3)  /* PD8_WEAP_STATIC_WEB   — Arch-Scrambler Null-Nine / Master Vex */
#define PD21_FTECH_LULLABY_COIL  (1u << 4)  /* PD8_STEALTH_LULLABY   — Arch-Scrambler Null-Nine / Master Vex */
#define PD21_FTECH_PHASE_CLOAK   (1u << 5)  /* PD8_SPEC_PHASE_CLOAK  — Exile Master Vex */
#define PD21_FTECH_ECHO_BEAM     (1u << 6)  /* PD8_WEAP_ECHO_BEAM    — Cantor Sola */
#define PD21_FTECH_ORZ_SKIN      (1u << 7)  /* PD8_STEALTH_NULL_SKIN — The Orz */
#define PD21_FTECH_PRISM_RAY     (1u << 8)  /* PD8_WEAP_CHMMR_LANCE  — Lattice Architects */
#define PD21_FTECH_AMBER_CORE    (1u << 9)  /* PD8_UTIL_AMBER_CORE   — Archon Vael-Orr / Lattice Architects */
#define PD21_FTECH_ABYSSAL_MAW   (1u << 10) /* PD8_WEAP_ABYSSAL_MAW  — Magistrate Vero / Factor Krag */
#define PD21_FTECH_ALL_MASK      (0x7FFu)
#define PD21_FTECH_TOTAL         11

typedef struct
{
	const char *factionTitle;
	unsigned int knowReq;      /* PD15_KNOW_* bitmask required before row appears in 5:TRADE */
	int plotId;                /* plot_map index for TrueSpace Autopilot (-1 if Under-Space / roaming) */
	int fixedUx10;             /* Fallback fixed TrueSpace X*10 when plotId < 0 (-1 if none) */
	int fixedUy10;             /* Fallback fixed TrueSpace Y*10 when plotId < 0 (-1 if none) */
	BYTE techModA;             /* Primary faction-exclusive PD8 module ID (0 if none) */
	BYTE techModB;             /* Secondary faction-exclusive PD8 module ID (0 if none) */
	const char *wantsSummary;
	const char *offersSummary;
} PD21_JournalTradeRow;

/* Commodity inventory helpers */
extern int PD21_GetCommodity (PD21_CommodityId id);
extern void PD21_SetCommodity (PD21_CommodityId id, int count);
extern int PD21_AddCommodity (PD21_CommodityId id, int delta);
extern int PD21_GetTotalCommoditiesHeld (void);
extern const char *PD21_GetCommodityName (PD21_CommodityId id);
extern const char *PD21_GetCommodityShortName (PD21_CommodityId id);

/* Raw element & fuel cargo barter helpers */
extern BOOLEAN PD21_HasElement (int elemCategory, int amount);
extern BOOLEAN PD21_HasElements2 (int elemA, int amtA, int elemB, int amtB);
extern BOOLEAN PD21_SpendElements2 (int elemA, int amtA, int elemB, int amtB);
extern int PD21_AddElements (int elemCategory, int amount);
extern int PD21_AddFuelUnits (int wholeUnits);

/* Field & drydock hull bay repair helper (repairs up to maxBays cracked slots; returns count repaired) */
extern int PD21_RepairDamagedBays (int maxBays);

/* Faction-Exclusive Precursor & Alien Tech helpers */
extern DWORD PD21_GetFactionTechBitForModule (BYTE modId);
extern BOOLEAN PD21_IsFactionExclusiveModule (BYTE modId);
extern BOOLEAN PD21_IsFactionTechUnlocked (BYTE modId);
extern BOOLEAN PD21_UnlockFactionTech (BYTE modId);
extern void PD21_UnlockAllFactionTech (void);
extern DWORD PD21_GetEffectiveFactionTechMask (void);
extern int PD21_GetUnlockedFactionTechCount (void);
extern const char *PD21_GetModuleSourceHint (BYTE modId);

/* Planetary, Dimmed-Star & Under-Space One-Time Commodity Drop Gates */
extern BOOLEAN PD21_TryHarvestDiamondWorld (int diamondSlot);
extern BOOLEAN PD21_TryHarvestBlackWorld (int blackSlot);
extern BOOLEAN PD21_TryHarvestDimmedStarGlass (void);
extern BOOLEAN PD21_TryHarvestUnderSpaceArchive (int archiveIdx); /* 0 = Drowned Fifth Lamp, 1 = Amber Graveyard */

/* Voiced Faction Barter & Exclusive Precursor Tech Comm Entry (opens visual Barter Screen) */
extern void PD21_OfferBarterMenu (PD21_HubId hub, RESPONSE_FUNC returnFunc);

/* Shared Visual Drift Barter Exchange Screen (used across all 14 comm hubs) */
extern void PD21_ShowBarterScreen (PD21_HubId hub);
extern BOOLEAN PD21_IsInBarterScreen (void);

/* Dedicated Separate Drift Barter Price Ledger (Minerals, Commodities & 11 Alien Schematics) */
extern BOOLEAN PD21_ShowPriceLedgerScreen (BOOLEAN allowPlot,
		int *outPlotUx10, int *outPlotUy10);
extern BOOLEAN PD21_IsInPriceLedger (void);

/* 5:TRADE Captain's Journal Directory Query API */
extern int PD21_GetJournalTradeRowCount (void);
extern const PD21_JournalTradeRow *PD21_GetJournalTradeRow (int idx);

typedef struct
{
	BYTE modId;
	const char *modName;
	const char *sealedCategory;
	const char *effectSummary;
	unsigned int knowPrimary;
	int plotPrimary;
	const char *primarySellerSummary;
	unsigned int knowFallback;
	int plotFallback;
	const char *fallbackSellerSummary;
} PD21_SchematicCatalogRow;

extern int PD21_GetSchematicCatalogCount (void);
extern const PD21_SchematicCatalogRow *PD21_GetSchematicCatalogRow (int idx);

/* Spoiler-clean live buyer demand hint for Manifest -> Devices */
extern void PD21_FormatCommodityBuyers (PD21_CommodityId com, char *outBuf, size_t outSz);

#if defined(__cplusplus)
}
#endif

#endif /* UQM_PD21_BARTER_H_ */
