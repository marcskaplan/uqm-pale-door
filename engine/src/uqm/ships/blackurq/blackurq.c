//Copyright Paul Reiche, Fred Ford. 1992-2002

/*
 *  This program is free software; you can redistribute it and/or modify
 *  it under the terms of the GNU General Public License as published by
 *  the Free Software Foundation; either version 2 of the License, or
 *  (at your option) any later version.
 *
 *  This program is distributed in the hope that it will be useful,
 *  but WITHOUT ANY WARRANTY; without even the implied warranty of
 *  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 *  GNU General Public License for more details.
 *
 *  You should have received a copy of the GNU General Public License
 *  along with this program; if not, write to the Free Software
 *  Foundation, Inc., 59 Temple Place - Suite 330, Boston, MA 02111-1307, USA.
 */

#include "../ship.h"
#include "blackurq.h"
#include "resinst.h"

#include "uqm/globdata.h"
#include "uqm/colors.h"
#include "uqm/sis.h"

// Core characteristics (Stillness Void-Shard: sleeker, faster obsidian predator)
#define MAX_CREW 36
#define MAX_ENERGY MAX_ENERGY_SIZE
#define ENERGY_REGENERATION 1
#define ENERGY_WAIT 3
#define MAX_THRUST 34
#define THRUST_INCREMENT 8
#define TURN_WAIT 3
#define THRUST_WAIT 5
#define SHIP_MASS 8

// Rift-Saw (spinning void-blade + 6-bolt micro plasma detonation on hit or fuse)
#define WEAPON_ENERGY_COST 6
#define WEAPON_WAIT 6
#define MISSILE_OFFSET RES_SCALE (9)
#define KOHR_AH_OFFSET RES_SCALE (26)
#define MISSILE_SPEED RES_SCALE (70)
#define MISSILE_LIFE 56
#define RIFT_MINE_LIFE 36
#define MISSILE_HITS 8
#define MISSILE_DAMAGE 3
#define SAW_RATE 0
#define MAX_SAWS 6
#define ACTIVATE_RANGE RES_SCALE (240)
		/* Distance within which braked rift-saws home before detonating */
#define TRACK_WAIT 3
#define FRAGMENT_SPEED MISSILE_SPEED
#define FRAGMENT_LIFE 10
#define FRAGMENT_RANGE (FRAGMENT_LIFE * FRAGMENT_SPEED)

// Micro Void-Plasma Burst (spawned when a Rift-Saw hits or times out)
#define MINI_PLASMA_CLOUDS 6
#define MINI_PLASMA_SPEED RES_SCALE (20)
#define MINI_PLASMA_DAMAGE 2
#define MINI_PLASMA_ALT_DAMAGE 14
#define MINI_PLASMA_HITS 20
#define MINI_PLASMA_RATE 1
#define MINI_PLASMA_START_FRAME 2

// Hush-Nova (tactical void-plasma pulse ring)
#define SPECIAL_ENERGY_COST 16
#define SPECIAL_WAIT 9
#define GAS_OFFSET RES_SCALE (2)
#define GAS_SPEED RES_SCALE (22)
#define GAS_RATE 2 /* Controls animation of the plasma cloud decay */
#define GAS_HITS 100
#define GAS_DAMAGE 3
#define GAS_ALT_DAMAGE 50
#define NUM_GAS_CLOUDS 12

static void spawn_rift_plasma_burst (ELEMENT *ElementPtr);

static RACE_DESC black_urquan_desc =
{
	{ /* SHIP_INFO */
		"marauder",
		FIRES_FORE,
		30, /* Super Melee cost */
		MAX_CREW, MAX_CREW,
		MAX_ENERGY, MAX_ENERGY,
		KOHR_AH_RACE_STRINGS,
		KOHR_AH_ICON_MASK_PMAP_ANIM,
		KOHR_AH_MICON_MASK_PMAP_ANIM,
		NULL, NULL, NULL
	},
	{ /* FLEET_STUFF */
		2666 / SPHERE_RADIUS_INCREMENT * 2, /* Initial SoI radius */
		{ /* Known location (center of SoI) */
			6000, 6250,
		},
	},
	{
		MAX_THRUST,
		THRUST_INCREMENT,
		ENERGY_REGENERATION,
		WEAPON_ENERGY_COST,
		SPECIAL_ENERGY_COST,
		ENERGY_WAIT,
		TURN_WAIT,
		THRUST_WAIT,
		WEAPON_WAIT,
		SPECIAL_WAIT,
		SHIP_MASS,
	},
	{
		{
			KOHR_AH_BIG_MASK_PMAP_ANIM,
			KOHR_AH_MED_MASK_PMAP_ANIM,
			KOHR_AH_SML_MASK_PMAP_ANIM,
		},
		{
			BUZZSAW_BIG_MASK_PMAP_ANIM,
			BUZZSAW_MED_MASK_PMAP_ANIM,
			BUZZSAW_SML_MASK_PMAP_ANIM,
		},
		{
			GAS_BIG_MASK_PMAP_ANIM,
			GAS_MED_MASK_PMAP_ANIM,
			GAS_SML_MASK_PMAP_ANIM,
		},
		{
			KOHR_AH_CAPTAIN_MASK_PMAP_ANIM,
			NULL, NULL, NULL, NULL, NULL,
			0, 0, 0, 0, 0
		},
		KOHR_AH_VICTORY_SONG,
		KOHR_AH_SHIP_SOUNDS,
		{ NULL, NULL, NULL },
		{ NULL, NULL, NULL },
		{ NULL, NULL, NULL },
		NULL, NULL
	},
	{
		0,
		CLOSE_RANGE_WEAPON,
		NULL,
	},
	(UNINIT_FUNC *) NULL,
	(PREPROCESS_FUNC *) NULL,
	(POSTPROCESS_FUNC *) NULL,
	(INIT_WEAPON_FUNC *) NULL,
	0,
	0, /* CodeRef */
};

static void
splinter_preprocess (ELEMENT *ElementPtr)
{
	ElementPtr->next.image.frame =
			IncFrameIndex (ElementPtr->current.image.frame);
	ElementPtr->state_flags |= CHANGING;
}

static void
detonate_rift_saw (ELEMENT *ElementPtr)
{
	if (ElementPtr->state_flags & NONSOLID)
		return;

	spawn_rift_plasma_burst (ElementPtr);

	ElementPtr->state_flags &= ~DISAPPEARING;
	ElementPtr->state_flags |= NONSOLID | CHANGING;
	ElementPtr->hit_points = 0;
	ElementPtr->life_span = 5;
	ElementPtr->next.image.frame =
			SetAbsFrameIndex (ElementPtr->current.image.frame, 2);
	ZeroVelocityComponents (&ElementPtr->velocity);
	ElementPtr->preprocess_func = splinter_preprocess;
}

static void
spin_preprocess (ELEMENT *ElementPtr)
{
	ELEMENT *ShipPtr;
	STARSHIP *StarShipPtr;

	GetElementStarShip (ElementPtr, &StarShipPtr);
	LockElement (StarShipPtr->hShip, &ShipPtr);
	if ((ShipPtr->crew_level
			&& ++StarShipPtr->RaceDescPtr->characteristics.special_wait > MAX_SAWS)
			|| ElementPtr->life_span <= 1)
	{
		UnlockElement (StarShipPtr->hShip);
		detonate_rift_saw (ElementPtr);
		return;
	}
	else
	{
		if (ElementPtr->turn_wait)
			--ElementPtr->turn_wait;
		else
		{
#define LAST_SPIN_INDEX 1
			if (GetFrameIndex (
					ElementPtr->current.image.frame
					) < LAST_SPIN_INDEX)
				ElementPtr->next.image.frame =
						IncFrameIndex (ElementPtr->current.image.frame);
			else
				ElementPtr->next.image.frame =
						SetAbsFrameIndex (ElementPtr->current.image.frame, 0);
			ElementPtr->state_flags |= CHANGING;

			ElementPtr->turn_wait = SAW_RATE;
		}
	}
	UnlockElement (StarShipPtr->hShip);
}

static void
buzztrack_preprocess (ELEMENT *ElementPtr)
{
	if (ElementPtr->thrust_wait)
		--ElementPtr->thrust_wait;
	else
	{
		COUNT facing = 0;

		if (ElementPtr->hTarget == 0
				&& TrackShip (ElementPtr, &facing) < 0)
		{
			ZeroVelocityComponents (&ElementPtr->velocity);
		}
		else
		{
			SIZE delta_x, delta_y;
			ELEMENT *eptr;

			LockElement (ElementPtr->hTarget, &eptr);
			delta_x = eptr->current.location.x
					- ElementPtr->current.location.x;
			delta_y = eptr->current.location.y
					- ElementPtr->current.location.y;
			UnlockElement (ElementPtr->hTarget);
			delta_x = WRAP_DELTA_X (delta_x);
			delta_y = WRAP_DELTA_Y (delta_y);
			facing = NORMALIZE_FACING (
					ANGLE_TO_FACING (ARCTAN (delta_x, delta_y))
					);

			if (delta_x < 0)
				delta_x = -delta_x;
			if (delta_y < 0)
				delta_y = -delta_y;
			delta_x = WORLD_TO_DISPLAY (delta_x);
			delta_y = WORLD_TO_DISPLAY (delta_y);
			if (delta_x >= ACTIVATE_RANGE
					|| delta_y >= ACTIVATE_RANGE
					|| (DWORD)((UWORD)delta_x * delta_x)
					+ (DWORD)((UWORD)delta_y * delta_y) >=
					(DWORD)ACTIVATE_RANGE * ACTIVATE_RANGE)
			{
				ZeroVelocityComponents (&ElementPtr->velocity);
			}
			else
			{
				ElementPtr->thrust_wait = TRACK_WAIT;
				SetVelocityVector (&ElementPtr->velocity,
						DISPLAY_TO_WORLD (RES_SCALE (3)), facing);
			}
		}
	}

	spin_preprocess (ElementPtr);
}

static void
decelerate_preprocess (ELEMENT *ElementPtr)
{
	SDWORD dx, dy;

	GetCurrentVelocityComponentsSdword (&ElementPtr->velocity, &dx, &dy);
	dx /= 2;
	dy /= 2;
	SetVelocityComponents (&ElementPtr->velocity, dx, dy);
	if (dx == 0 && dy == 0)
	{
		ElementPtr->preprocess_func = buzztrack_preprocess;
	}

	spin_preprocess (ElementPtr);
}

static void
buzzsaw_collision (ELEMENT *ElementPtr0, POINT *pPt0,
		ELEMENT *ElementPtr1, POINT *pPt1)
{
	weapon_collision (ElementPtr0, pPt0, ElementPtr1, pPt1);

	if (ElementPtr0->state_flags & DISAPPEARING)
	{
		detonate_rift_saw (ElementPtr0);
	}
}

static void
buzzsaw_preprocess (ELEMENT *ElementPtr)
{
	STARSHIP *StarShipPtr;

	GetElementStarShip (ElementPtr, &StarShipPtr);
	if (!(StarShipPtr->cur_status_flags & WEAPON))
	{
		if (ElementPtr->life_span > RIFT_MINE_LIFE)
			ElementPtr->life_span = RIFT_MINE_LIFE;
		ElementPtr->preprocess_func = decelerate_preprocess;
	}

	spin_preprocess (ElementPtr);
}

static void
buzzsaw_postprocess (ELEMENT *ElementPtr)
{
	HELEMENT hElement;

	ElementPtr->postprocess_func = 0;
	hElement = AllocElement ();
	if (hElement)
	{
		COUNT primIndex;
		ELEMENT *ListElementPtr;
		STARSHIP *StarShipPtr;

		LockElement (hElement, &ListElementPtr);
		primIndex = ListElementPtr->PrimIndex;
		*ListElementPtr = *ElementPtr;
		ListElementPtr->PrimIndex = primIndex;
		(GLOBAL (DisplayArray))[primIndex] =
				(GLOBAL (DisplayArray))[ElementPtr->PrimIndex];
		ListElementPtr->current = ListElementPtr->next;
		InitIntersectStartPoint (ListElementPtr);
		InitIntersectEndPoint (ListElementPtr);
		ListElementPtr->state_flags = (ListElementPtr->state_flags
				& ~(PRE_PROCESS | CHANGING | APPEARING))
				| POST_PROCESS;
		UnlockElement (hElement);

		GetElementStarShip (ElementPtr, &StarShipPtr);
		LockElement (StarShipPtr->hShip, &ListElementPtr);
		InsertElement (hElement, GetSuccElement (ListElementPtr));
		UnlockElement (StarShipPtr->hShip);

		ElementPtr->life_span = 0;
	}
}

static COUNT
initialize_buzzsaw (ELEMENT *ShipPtr, HELEMENT SawArray[])
{
	STARSHIP *StarShipPtr;
	MISSILE_BLOCK MissileBlock;

	GetElementStarShip (ShipPtr, &StarShipPtr);
	MissileBlock.cx = ShipPtr->next.location.x;
	MissileBlock.cy = ShipPtr->next.location.y;
	MissileBlock.farray = StarShipPtr->RaceDescPtr->ship_data.weapon;
	MissileBlock.face = StarShipPtr->ShipFacing;
	MissileBlock.index = 0;
	MissileBlock.sender = ShipPtr->playerNr;
	MissileBlock.flags = IGNORE_SIMILAR;
	MissileBlock.pixoffs = KOHR_AH_OFFSET;
	MissileBlock.speed = MISSILE_SPEED;
	MissileBlock.hit_points = MISSILE_HITS;
	MissileBlock.damage = MISSILE_DAMAGE;
	MissileBlock.life = MISSILE_LIFE;
	MissileBlock.preprocess_func = buzzsaw_preprocess;
	MissileBlock.blast_offs = MISSILE_OFFSET;
	SawArray[0] = initialize_missile (&MissileBlock);

	if (SawArray[0])
	{
		ELEMENT *SawPtr;

		LockElement (SawArray[0], &SawPtr);
		SawPtr->turn_wait = SAW_RATE;
		SawPtr->thrust_wait = 0;
		SawPtr->postprocess_func = buzzsaw_postprocess;
		SawPtr->collision_func = buzzsaw_collision;
		UnlockElement (SawArray[0]);
	}

	return (1);
}

static void
black_urquan_intelligence (ELEMENT *ShipPtr, EVALUATE_DESC *ObjectsOfConcern,
		COUNT ConcernCounter)
{
	EVALUATE_DESC *lpEvalDesc;
	STARSHIP *StarShipPtr;

	lpEvalDesc = &ObjectsOfConcern[ENEMY_WEAPON_INDEX];
	if (lpEvalDesc->ObjectPtr
			&& lpEvalDesc->MoveState == ENTICE
			&& (lpEvalDesc->ObjectPtr->state_flags & CREW_OBJECT)
			&& lpEvalDesc->which_turn <= 8)
		lpEvalDesc->MoveState = PURSUE;

	ship_intelligence (ShipPtr,
			ObjectsOfConcern, ConcernCounter);

	GetElementStarShip (ShipPtr, &StarShipPtr);
	StarShipPtr->ship_input_state &= ~SPECIAL;

	if (StarShipPtr->special_counter == 0
			&& StarShipPtr->RaceDescPtr->ship_info.energy_level >= SPECIAL_ENERGY_COST
			&& lpEvalDesc->ObjectPtr
			&& lpEvalDesc->which_turn <= 8)
		StarShipPtr->ship_input_state |= SPECIAL;

	lpEvalDesc = &ObjectsOfConcern[ENEMY_SHIP_INDEX];
	if (lpEvalDesc->ObjectPtr)
	{
		HELEMENT h, hNext;
		ELEMENT *BuzzSawPtr;

		h = (StarShipPtr->old_status_flags & WEAPON) ?
				GetSuccElement (ShipPtr) : (HELEMENT)0;
		for (; h; h = hNext)
		{
			LockElement (h, &BuzzSawPtr);
			hNext = GetSuccElement (BuzzSawPtr);
			if (!(BuzzSawPtr->state_flags & NONSOLID)
					&& BuzzSawPtr->next.image.farray == StarShipPtr->RaceDescPtr->ship_data.weapon
					&& BuzzSawPtr->life_span > MISSILE_LIFE * 3 / 4
					&& elementsOfSamePlayer (BuzzSawPtr, ShipPtr))
			{
				{
					if (!PlotIntercept (BuzzSawPtr,
							lpEvalDesc->ObjectPtr, BuzzSawPtr->life_span,
							FRAGMENT_RANGE / 2))
						StarShipPtr->ship_input_state &= ~WEAPON;
					else if (StarShipPtr->weapon_counter == 0)
						StarShipPtr->ship_input_state |= WEAPON;

					UnlockElement (h);
					break;
				}
				hNext = 0;
			}
			UnlockElement (h);
		}

		if (h == 0)
		{
			if (StarShipPtr->old_status_flags & WEAPON)
				StarShipPtr->ship_input_state &= ~WEAPON;
			else if (StarShipPtr->weapon_counter == 0
					&& ship_weapons (ShipPtr, lpEvalDesc->ObjectPtr, FRAGMENT_RANGE / 2))
				StarShipPtr->ship_input_state |= WEAPON;

			if (StarShipPtr->special_counter == 0
					&& !(StarShipPtr->ship_input_state & WEAPON)
					&& lpEvalDesc->which_turn <= 8
					&& (StarShipPtr->ship_input_state & (LEFT | RIGHT))
					&& StarShipPtr->RaceDescPtr->ship_info.energy_level >=
					SPECIAL_ENERGY_COST)
				StarShipPtr->ship_input_state |= SPECIAL;
		}
	}
}

static void
gas_cloud_preprocess (ELEMENT *ElementPtr)
{
	if (ElementPtr->turn_wait)
		--ElementPtr->turn_wait;
	else
	{
		ElementPtr->next.image.frame =
				IncFrameIndex (ElementPtr->current.image.frame);
		ElementPtr->state_flags |= CHANGING;

		ElementPtr->turn_wait = GAS_RATE;
	}
}

static void
mini_plasma_preprocess (ELEMENT *ElementPtr)
{
	if (ElementPtr->turn_wait)
		--ElementPtr->turn_wait;
	else
	{
		ElementPtr->next.image.frame =
				IncFrameIndex (ElementPtr->current.image.frame);
		ElementPtr->state_flags |= CHANGING;

		ElementPtr->turn_wait = MINI_PLASMA_RATE;
	}
}

static void
gas_cloud_collision (ELEMENT *ElementPtr0, POINT *pPt0,
		ELEMENT *ElementPtr1, POINT *pPt1)
{
	if (ElementPtr1->state_flags & PLAYER_SHIP)
		ElementPtr0->mass_points = GAS_DAMAGE;
	else
		ElementPtr0->mass_points = GAS_ALT_DAMAGE;

	weapon_collision (ElementPtr0, pPt0, ElementPtr1, pPt1);
}

static void
mini_plasma_collision (ELEMENT *ElementPtr0, POINT *pPt0,
		ELEMENT *ElementPtr1, POINT *pPt1)
{
	if (ElementPtr1->state_flags & PLAYER_SHIP)
		ElementPtr0->mass_points = MINI_PLASMA_DAMAGE;
	else
		ElementPtr0->mass_points = MINI_PLASMA_ALT_DAMAGE;

	weapon_collision (ElementPtr0, pPt0, ElementPtr1, pPt1);
}

static void
spawn_rift_plasma_burst (ELEMENT *ElementPtr)
{
	STARSHIP *StarShipPtr;
	MISSILE_BLOCK MissileBlock;
	COUNT i, frameCount;

	GetElementStarShip (ElementPtr, &StarShipPtr);
	if (!StarShipPtr || !StarShipPtr->RaceDescPtr)
		return;

	MissileBlock.cx = ElementPtr->current.location.x;
	MissileBlock.cy = ElementPtr->current.location.y;
	MissileBlock.farray = StarShipPtr->RaceDescPtr->ship_data.special;
	frameCount = GetFrameCount (MissileBlock.farray[0]);
	MissileBlock.index = (MINI_PLASMA_START_FRAME < frameCount)
			? MINI_PLASMA_START_FRAME : 0;
	MissileBlock.sender = ElementPtr->playerNr;
	MissileBlock.flags = IGNORE_SIMILAR;
	MissileBlock.pixoffs = RES_SCALE (8);
	MissileBlock.speed = MINI_PLASMA_SPEED;
	MissileBlock.hit_points = MINI_PLASMA_HITS;
	MissileBlock.damage = MINI_PLASMA_DAMAGE;
	MissileBlock.life =
			(frameCount - MissileBlock.index) * (MINI_PLASMA_RATE + 1) - 1;
	MissileBlock.preprocess_func = mini_plasma_preprocess;
	MissileBlock.blast_offs = GAS_OFFSET;

	for (i = 0; i < MINI_PLASMA_CLOUDS; ++i)
	{
		HELEMENT hBolt;

		MissileBlock.face = NORMALIZE_FACING (
				(i * ANGLE_TO_FACING (FULL_CIRCLE)) / MINI_PLASMA_CLOUDS);
		hBolt = initialize_missile (&MissileBlock);
		if (hBolt)
		{
			ELEMENT *BoltPtr;

			LockElement (hBolt, &BoltPtr);
			SetElementStarShip (BoltPtr, StarShipPtr);
			BoltPtr->hTarget = 0;
			BoltPtr->turn_wait = MINI_PLASMA_RATE;
			BoltPtr->collision_func = mini_plasma_collision;
			UnlockElement (hBolt);
			PutElement (hBolt);
		}
	}
}

static void
spawn_gas_cloud (ELEMENT *ElementPtr)
{
	SDWORD dx, dy;
	STARSHIP *StarShipPtr;
	MISSILE_BLOCK MissileBlock;
	COUNT i;

	GetElementStarShip (ElementPtr, &StarShipPtr);
	MissileBlock.cx = ElementPtr->next.location.x;
	MissileBlock.cy = ElementPtr->next.location.y;
	MissileBlock.farray = StarShipPtr->RaceDescPtr->ship_data.special;
	MissileBlock.index = 0;
	MissileBlock.sender = ElementPtr->playerNr;
	MissileBlock.flags = IGNORE_SIMILAR;
	MissileBlock.pixoffs = RES_SCALE (20);
	MissileBlock.speed = GAS_SPEED;
	MissileBlock.hit_points = GAS_HITS;
	MissileBlock.damage = GAS_DAMAGE;
	MissileBlock.life =
			GetFrameCount (MissileBlock.farray[0]) * (GAS_RATE + 1) - 1;
	MissileBlock.preprocess_func = gas_cloud_preprocess;
	MissileBlock.blast_offs = GAS_OFFSET;

	GetCurrentVelocityComponentsSdword (&ElementPtr->velocity, &dx, &dy);
	for (i = 0; i < NUM_GAS_CLOUDS; ++i)
	{
		HELEMENT hGasCloud;

		MissileBlock.face = NORMALIZE_FACING (
				(i * ANGLE_TO_FACING (FULL_CIRCLE)) / NUM_GAS_CLOUDS);
		hGasCloud = initialize_missile (&MissileBlock);
		if (hGasCloud)
		{
			ELEMENT *GasCloudPtr;

			LockElement (hGasCloud, &GasCloudPtr);
			SetElementStarShip (GasCloudPtr, StarShipPtr);
			GasCloudPtr->hTarget = 0;
			GasCloudPtr->turn_wait = GAS_RATE - 1;
			GasCloudPtr->collision_func = gas_cloud_collision;
			DeltaVelocityComponents (&GasCloudPtr->velocity, dx, dy);
			UnlockElement (hGasCloud);
			PutElement (hGasCloud);
		}
	}
}

static void
black_urquan_postprocess (ELEMENT *ElementPtr)
{
	STARSHIP *StarShipPtr;

	GetElementStarShip (ElementPtr, &StarShipPtr);
	if ((StarShipPtr->cur_status_flags & SPECIAL)
			&& StarShipPtr->special_counter == 0
			&& DeltaEnergy (ElementPtr, -SPECIAL_ENERGY_COST))
	{
		spawn_gas_cloud (ElementPtr);

		ProcessSound (SetAbsSoundIndex (
				StarShipPtr->RaceDescPtr->ship_data.ship_sounds, 1), ElementPtr);

		StarShipPtr->special_counter = SPECIAL_WAIT;
	}
}

static COUNT g_pd16_tether_ticks = 0;
static COUNT g_pd16_tether_prev_crew = 0;
static COUNT g_pd16_gamma_hits = 0;
static COUNT g_pd16_alpha_flash = 0;
static BOOLEAN g_pd16_gamma_broken = FALSE;

static void
black_urquan_preprocess (ELEMENT *ElementPtr)
{
	STARSHIP *StarShipPtr;
	int bossId = PD16_GetActiveTetherBossId ();

	GetElementStarShip (ElementPtr, &StarShipPtr);
			/* no spinning disks */
	StarShipPtr->RaceDescPtr->characteristics.special_wait = 0;
	if (StarShipPtr->weapon_counter == 0
			&& (StarShipPtr->cur_status_flags
			& StarShipPtr->old_status_flags & WEAPON))
		++StarShipPtr->weapon_counter;

	/* Pale Drift v0.28: 3 Distinct Abyssal Tether Boss Mechanics in Under-Space! */
	if (bossId >= 1 && bossId <= 3 && ElementPtr->playerNr == NPC_PLAYER_NUM
			&& ElementPtr->crew_level > 0)
	{
		++g_pd16_tether_ticks;

		if (bossId == 1)
		{
			/* TETHER ALPHA: Phase-Ambush Flank Teleport */
			if (g_pd16_alpha_flash > 0)
			{
				--g_pd16_alpha_flash;
				SetPrimType (&DisplayArray[ElementPtr->PrimIndex],
						(g_pd16_alpha_flash > 0 && (g_pd16_alpha_flash & 1))
						? STAMPFILL_PRIM : STAMP_PRIM);
				if (g_pd16_alpha_flash > 0)
					SetPrimColor (&DisplayArray[ElementPtr->PrimIndex],
							BUILD_COLOR_RGBA (0xC0, 0x84, 0xFC, 0xFF));
			}
			if (g_pd16_tether_ticks == 75 || (g_pd16_tether_ticks % 145) == 0)
			{
				HELEMENT hObj, hNext;
				for (hObj = GetHeadElement (); hObj; hObj = hNext)
				{
					ELEMENT *ObjPtr;
					LockElement (hObj, &ObjPtr);
					hNext = GetSuccElement (ObjPtr);
					if ((ObjPtr->state_flags & PLAYER_SHIP)
							&& !elementsOfSamePlayer (ObjPtr, ElementPtr))
					{
						SDWORD ox = ((TFB_Random () & 1) ? 1 : -1) * DISPLAY_TO_WORLD (RES_SCALE (115));
						SDWORD oy = ((TFB_Random () & 2) ? 1 : -1) * DISPLAY_TO_WORLD (RES_SCALE (115));
						ElementPtr->next.location.x = WRAP_X (ObjPtr->current.location.x + ox);
						ElementPtr->next.location.y = WRAP_Y (ObjPtr->current.location.y + oy);
						ElementPtr->state_flags |= CHANGING;
						g_pd16_alpha_flash = 12;
						PD16_SET (PD16_TETHER_ALPHA_MECH);
						DrawSISMessage ("TETHER ALPHA: PHASE-AMBUSH FLANK!");
						UnlockElement (hObj);
						break;
					}
					UnlockElement (hObj);
				}
			}
		}
		else if (bossId == 2)
		{
			/* TETHER BETA: Pulsing Abyssal Gravity Well + Void Shock Ring */
			COUNT phase = g_pd16_tether_ticks % 140;
			if (phase == 60)
			{
				spawn_rift_plasma_burst (ElementPtr);
				PD16_SET (PD16_TETHER_BETA_MECH);
				DrawSISMessage ("TETHER BETA: ABYSSAL GRAVITY WELL!");
			}
			if (phase >= 60 && phase < 95)
			{
				HELEMENT hObj, hNext;
				for (hObj = GetHeadElement (); hObj; hObj = hNext)
				{
					ELEMENT *ObjPtr;
					LockElement (hObj, &ObjPtr);
					hNext = GetSuccElement (ObjPtr);
					if ((ObjPtr->state_flags & PLAYER_SHIP)
							&& !elementsOfSamePlayer (ObjPtr, ElementPtr))
					{
						SIZE dx = WRAP_DELTA_X (ElementPtr->current.location.x - ObjPtr->current.location.x);
						SIZE dy = WRAP_DELTA_Y (ElementPtr->current.location.y - ObjPtr->current.location.y);
						COUNT ang = ARCTAN (dx, dy);
						SIZE pull = WORLD_TO_VELOCITY (RES_SCALE (2));
						DeltaVelocityComponents (&ObjPtr->velocity,
								COSINE (ang, pull), SINE (ang, pull));
						UnlockElement (hObj);
						break;
					}
					UnlockElement (hObj);
				}
			}
		}
		else if (bossId == 3)
		{
			/* TETHER GAMMA: Harmonic Ice Shield (halves damage until Mirror Wingman cracks it!) */
			if (!g_pd16_gamma_broken)
			{
				if (g_pd16_tether_prev_crew > ElementPtr->crew_level)
				{
					COUNT lost = g_pd16_tether_prev_crew - ElementPtr->crew_level;
					COUNT restore = lost / 2;
					if (lost == 1 && (g_pd16_gamma_hits & 1))
						restore = 1;
					g_pd16_gamma_hits += lost;
					if (restore > 0)
						DeltaCrew (ElementPtr, (SIZE)restore);
				}
				g_pd16_tether_prev_crew = ElementPtr->crew_level;

				SetPrimType (&DisplayArray[ElementPtr->PrimIndex],
						((g_pd16_tether_ticks & 3) == 0) ? STAMPFILL_PRIM : STAMP_PRIM);
				if ((g_pd16_tether_ticks & 3) == 0)
					SetPrimColor (&DisplayArray[ElementPtr->PrimIndex],
							BUILD_COLOR_RGBA (0x67, 0xE8, 0xF9, 0xFF));

				if (PD11_HasMirrorWingman () && g_pd16_tether_ticks >= 85)
				{
					g_pd16_gamma_broken = TRUE;
					SetPrimType (&DisplayArray[ElementPtr->PrimIndex], STAMP_PRIM);
					PD16_SET (PD16_TETHER_GAMMA_MECH);
					DrawSISMessage ("MIRROR WINGMAN: GAMMA SHIELD CRACKED!");
				}
				else if (g_pd16_gamma_hits >= 14)
				{
					g_pd16_gamma_broken = TRUE;
					SetPrimType (&DisplayArray[ElementPtr->PrimIndex], STAMP_PRIM);
					PD16_SET (PD16_TETHER_GAMMA_MECH);
					DrawSISMessage ("TETHER GAMMA: HARMONIC SHELL FRACTURED!");
				}
			}
		}
	}
}

RACE_DESC*
init_black_urquan (void)
{
	RACE_DESC *RaceDescPtr;

	g_pd16_tether_ticks = 0;
	g_pd16_tether_prev_crew = MAX_CREW;
	g_pd16_gamma_hits = 0;
	g_pd16_alpha_flash = 0;
	g_pd16_gamma_broken = FALSE;

	if (IS_HD) {
		black_urquan_desc.characteristics.max_thrust = RES_SCALE (MAX_THRUST);
		black_urquan_desc.characteristics.thrust_increment = RES_SCALE (THRUST_INCREMENT);
		black_urquan_desc.cyborg_control.WeaponRange = CLOSE_RANGE_WEAPON_HD;
	}
	else
	{
		black_urquan_desc.characteristics.max_thrust = MAX_THRUST;
		black_urquan_desc.characteristics.thrust_increment =
				THRUST_INCREMENT;
		black_urquan_desc.cyborg_control.WeaponRange = CLOSE_RANGE_WEAPON;
	}

	black_urquan_desc.preprocess_func = black_urquan_preprocess;
	black_urquan_desc.postprocess_func = black_urquan_postprocess;
	black_urquan_desc.init_weapon_func = initialize_buzzsaw;
	black_urquan_desc.cyborg_control.intelligence_func = black_urquan_intelligence;

	RaceDescPtr = &black_urquan_desc;

	return (RaceDescPtr);
}
