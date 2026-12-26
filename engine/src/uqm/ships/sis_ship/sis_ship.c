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
#include "sis_ship.h"
#include "resinst.h"

#include "uqm/colors.h"
#include "uqm/controls.h"
#include "uqm/globdata.h"
#include "uqm/hyper.h"
#include "uqm/pd8_modules.h"
#include "uqm/pd9_wonders.h"
#include "libs/mathlib.h"
#include "../../setup.h"

/* Core characteristics.
 * All of these are changed at init time by some module, except for
 * MAX_ENERGY, THRUST_INCREMENT, and SHIP_MASS. */

#define MAX_CREW MAX_CREW_SIZE
		/* This value gets thrown out - actual max crew is determined by the
		 * number of crew pods. The minimum value is 1 (just the Captain). */

#define MAX_ENERGY MAX_ENERGY_SIZE
#define ENERGY_REGENERATION 1
		/* Veshari Resonance Cores (Shiva Furnaces) increase this by 2 each. */
#define SHIVA_ENERGY_REGEN_INC 2

#define ENERGY_WAIT 10
		/* Drift-Core Refineries (Dynamos) decrease this by 2 each, down to 3. */
#define MIN_ENERGY_WAIT 3
#define DYNAMO_UNIT_ENERGY_WAIT_DEC 2

#define MAX_THRUST 10
		/* Thrusters increase this and decrease THRUST_WAIT based on
		 * THRUST_INCREMENT, see InitDriveSlots near the bottom of this file
		 * for details. */
#define THRUST_INCREMENT 4
#define THRUST_WAIT 6
#define TURN_WAIT 17
		/* Turning jets decrease by 2 each */
#define SHIP_MASS MAX_SHIP_MASS


/* Primary weapon - energy cost and damage change at init time based on
 * the number and type of weapon modules installed. */

#define BLASTER_DAMAGE 2
		/* This is the damage value for the basic ion bolt guns. Fusion
		 * blasters and hellbore cannons end up doing (BLASTER_DAMAGE * 2)
		 * and (BLASTER_DAMAGE * 3) damage, respectively, but this depends
		 * on enum values. */

#define BLASTER_HITS 2 /* Hitpoints for ion bolt guns, see BLASTER_DAMAGE */

#define WEAPON_ENERGY_COST 1
		/* This value gets thrown out and reset in an ugly manner based on
		 * the enum that is used for module IDs. Bigger gun = higher value.
		 */
#define WEAPON_WAIT 6
#define BLASTER_SPEED DISPLAY_TO_WORLD (24)
#define BLASTER_LIFE 12
		/* This value is greatly increased, based in part on the enum used
		 * for module IDs (bigger gun == longer life). See the first half of
		 * InitWeaponSlots */
#define MAX_TRACKING 3
#define TRACKER_ENERGY_COST IF_HARD(3, 6)
#define BLASTER_OFFSET RES_SCALE (8)
#define SIS_VERT_OFFSET RES_SCALE (28)
		/* Used for foward, spread, and rear slots */
#define SIS_HORZ_OFFSET RES_SCALE (20)
		/* Used for side slot */

/* Secondary weapon */
#define SPECIAL_ENERGY_COST 0
		/* Increased by 1 for each point defense module */
#define ANTIMISSILE_ENERGY_INC 1
#define SPECIAL_WAIT 9
#define LASER_RANGE (UWORD)RES_SCALE (100)
#define MAX_DEFENSE 8

// HD
#define BLASTER_SPEED_HD RES_SCALE (BLASTER_SPEED)
#define BLASTER_SPEED_BOOL RES_BOOL (BLASTER_SPEED, BLASTER_SPEED_HD)


static RACE_DESC sis_desc =
{
	{ /* SHIP_INFO */
		"flagship",
		0,
		16, /* Super Melee cost */
		MAX_CREW, MAX_CREW,
		MAX_ENERGY, MAX_ENERGY,
		NULL_RESOURCE,
		SIS_ICON_MASK_PMAP_ANIM,
		NULL_RESOURCE,
		NULL, NULL, NULL
	},
	{ /* FLEET_STUFF */
		0, /* Initial sphere of influence radius */
		{ /* Known location (center of SoI) */
			0, 0,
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
			SIS_BIG_MASK_PMAP_ANIM,
			SIS_MED_MASK_PMAP_ANIM,
			SIS_SML_MASK_PMAP_ANIM,
		},
		{
			BLASTER_BIG_MASK_PMAP_ANIM,
			BLASTER_MED_MASK_PMAP_ANIM,
			BLASTER_SML_MASK_PMAP_ANIM,
		},
		{
			NULL_RESOURCE,
			NULL_RESOURCE,
			NULL_RESOURCE,
		},
		{
			SIS_CAPTAIN_MASK_PMAP_ANIM,
			NULL, NULL, NULL, NULL, NULL,
			0, 0, 0, 0, 0
		},
		SIS_VICTORY_SONG,
		SIS_SHIP_SOUNDS,
		{ NULL, NULL, NULL },
		{ NULL, NULL, NULL },
		{ NULL, NULL, NULL },
		NULL, NULL
	},
	{
		0,
		BLASTER_SPEED * BLASTER_LIFE,
		NULL,
	},
	(UNINIT_FUNC *) NULL,
	(PREPROCESS_FUNC *) NULL,
	(POSTPROCESS_FUNC *) NULL,
	(INIT_WEAPON_FUNC *) NULL,
	0,
	0, /* CodeRef */
};

#define PD8_SF_ANTIMATTER   (1u << 0)
#define PD8_SF_PHASE_CLOAK  (1u << 1)
#define PD8_SF_EMP_NOVA     (1u << 2)
#define PD8_SF_SHIELD_DOME  (1u << 3)
#define PD8_SF_DRONE_BAY    (1u << 4)

// Private per-instance SIS data
typedef struct
{
	COUNT num_trackers;
	COUNT num_blasters;
	MISSILE_BLOCK MissileBlock[6];
	BYTE BlasterKind[6];
	BYTE SpecialFlags;
	COUNT CloakTicks;
	COUNT BlinkCooldown;
	COUNT SurgeTick;
	COUNT VolleyCount;
} SIS_DATA;

static void InitWeaponSlots (RACE_DESC *RaceDescPtr,
		const BYTE *ModuleSlots);
static void InitModuleSlots (RACE_DESC *RaceDescPtr,
		const BYTE *ModuleSlots);
static void InitDriveSlots (RACE_DESC *RaceDescPtr,
		const BYTE *DriveSlots);
static void InitJetSlots (RACE_DESC *RaceDescPtr,
		const BYTE *JetSlots);
static void uninit_sis (RACE_DESC *pRaceDesc);


// Local typedef
typedef SIS_DATA CustomShipData_t;

// Retrieve race-specific ship data from a race desc
static CustomShipData_t *
GetCustomShipData (RACE_DESC *pRaceDesc)
{
	return pRaceDesc->data;
}

// Set the race-specific data in a race desc
// (Re)Allocates its own storage for the data.
static void
SetCustomShipData (RACE_DESC *pRaceDesc, const CustomShipData_t *data)
{
	if (pRaceDesc->data == data)
		return;  // no-op

	if (pRaceDesc->data) // Out with the old
	{
		HFree (pRaceDesc->data);
		pRaceDesc->data = NULL;
	}

	if (data) // In with the new
	{
		CustomShipData_t* newData = HMalloc (sizeof (*data));
		*newData = *data;
		pRaceDesc->data = newData;
	}
}

static void
sis_hyper_preprocess (ELEMENT *ElementPtr)
{
	SDWORD udx = 0, udy = 0;
	SIZE dx = 0, dy = 0;
	SIZE AccelerateDirection;
	STARSHIP *StarShipPtr;

	if (ElementPtr->state_flags & APPEARING)
		ElementPtr->velocity = GLOBAL (velocity);

	AccelerateDirection = 0;

	GetElementStarShip (ElementPtr, &StarShipPtr);
	++StarShipPtr->weapon_counter; /* no shooting in hyperspace! */

	if ((GLOBAL (autopilot)).x == ~0
		|| (GLOBAL (autopilot)).y == ~0
			|| (StarShipPtr->cur_status_flags & (LEFT | RIGHT | THRUST)))
	{
	LeaveAutoPilot:

		(GLOBAL(autopilot)).x =
			(GLOBAL(autopilot)).y = ~0;

		if ((StarShipPtr->cur_status_flags & (LEFT | RIGHT | THRUST))
				&& (ValidPoint (LoadAdvancedAutoPilot ())
				|| ValidPoint (LoadAdvancedQuasiPilot ())))
		{
			ZeroAdvancedAutoPilot ();
			ZeroAdvancedQuasiPilot ();
		}

		if (!(StarShipPtr->cur_status_flags & THRUST)
			|| (GLOBAL_SIS (FuelOnBoard) == 0
				&& GET_GAME_STATE (ARILOU_SPACE_SIDE) <= 1))
		{
			AccelerateDirection = -1;
			GetCurrentVelocityComponents (&ElementPtr->velocity,
					&dx, &dy);

			udx = RES_BOOL (dx << 4, (SDWORD)dx);
			udy = RES_BOOL (dy << 4, (SDWORD)dy);
			
			StarShipPtr->cur_status_flags &= ~THRUST;
		}
	}
	else
	{
		SIZE facing;
		POINT universe;

		universe.x = LOGX_TO_UNIVERSE (GLOBAL_SIS (log_x));
		universe.y = LOGY_TO_UNIVERSE (GLOBAL_SIS (log_y));
		udx = (GLOBAL (autopilot)).x - universe.x;
		udy = -((GLOBAL (autopilot)).y - universe.y);
		if ((dx = (SIZE)udx) < 0)
			dx = -dx;
		if ((dy = (SIZE)udy) < 0)
			dy = -dy;
		if (dx <= RES_SCALE (1) && dy <= RES_SCALE (1))
			goto LeaveAutoPilot;

		facing = NORMALIZE_FACING (ANGLE_TO_FACING (ARCTAN (udx, udy)));

		/* This prevents ship from flying backwards on auto-pilot.
		 * It could also theoretically abort autopilot in a bad savegame */
		if ((StarShipPtr->cur_status_flags & SHIP_AT_MAX_SPEED)
				/*|| (ElementPtr->state_flags & APPEARING)*/ )
		{
			if (NORMALIZE_FACING (StarShipPtr->ShipFacing
					+ ANGLE_TO_FACING (QUADRANT)
					- facing) > ANGLE_TO_FACING (HALF_CIRCLE))
				goto LeaveAutoPilot;

			facing = StarShipPtr->ShipFacing;
		}
		else if ((int)facing != (int)StarShipPtr->ShipFacing
				&& ElementPtr->turn_wait == 0)
		{
			if (NORMALIZE_FACING (
					StarShipPtr->ShipFacing - facing
					) >= ANGLE_TO_FACING (HALF_CIRCLE))
			{
				facing = NORMALIZE_FACING (facing - 1);
				StarShipPtr->cur_status_flags |= RIGHT;
			}
			else if ((int)StarShipPtr->ShipFacing != (int)facing)
			{
				facing = NORMALIZE_FACING (facing + 1);
				StarShipPtr->cur_status_flags |= LEFT;
			}

			if ((int)facing == (int)StarShipPtr->ShipFacing)
			{
				ZeroVelocityComponents (&ElementPtr->velocity);
			}
		}

		GetCurrentVelocityComponents (&ElementPtr->velocity, &dx, &dy);
		if ((GLOBAL_SIS (FuelOnBoard)
				|| GET_GAME_STATE (ARILOU_SPACE_SIDE) > 1)
				&& (int)facing == (int)StarShipPtr->ShipFacing)
		{
			StarShipPtr->cur_status_flags |= SHIP_AT_MAX_SPEED;
			AccelerateDirection = 1;
		}
		else
		{
			AccelerateDirection = -1;
			udx = dx << IF_HD (4);
			udy = dy << IF_HD (4);
		}
	}

	if (ElementPtr->thrust_wait == 0 && AccelerateDirection)
	{
		COUNT dist;
		SIZE speed, velocity_increment;

		velocity_increment = WORLD_TO_VELOCITY (
				StarShipPtr->RaceDescPtr->characteristics.thrust_increment);

		if ((dist = square_root ((long)udx * udx + (long)udy * udy)) == 0)
			dist = 1; /* prevent divide by zero */

		speed = square_root ((long)dx * dx + (long)dy * dy);
		if (AccelerateDirection < 0)
		{
			dy = (speed / velocity_increment - 1) * velocity_increment;
			if (dy < speed - velocity_increment)
				dy = speed - velocity_increment;
			if ((speed = dy) < 0)
				speed = 0;

			StarShipPtr->cur_status_flags &= ~SHIP_AT_MAX_SPEED;
		}
		else
		{
			SIZE max_velocity;

			AccelerateDirection = 0;

			max_velocity = WORLD_TO_VELOCITY (
					StarShipPtr->RaceDescPtr->characteristics.max_thrust);

			dy = (speed / velocity_increment + 1)
					* velocity_increment;
			if (dy < speed + velocity_increment)
				dy = speed + velocity_increment;
			if ((speed = dy) > max_velocity)
			{
				speed = max_velocity;
				StarShipPtr->cur_status_flags |= SHIP_AT_MAX_SPEED;
			}
		}

		dx = (SDWORD)((long)udx * speed / (long)dist);
		dy = (SDWORD)((long)udy * speed / (long)dist);		
		SetVelocityComponents (&ElementPtr->velocity, dx, dy);

		ElementPtr->thrust_wait =
				StarShipPtr->RaceDescPtr->characteristics.thrust_wait;
	}
}

static void
sis_hyper_postprocess (ELEMENT *ElementPtr)
{
	STARSHIP *StarShipPtr;

	GLOBAL (velocity) = ElementPtr->velocity;

	GetElementStarShip (ElementPtr, &StarShipPtr);
	if (((StarShipPtr->cur_status_flags & WEAPON) ||
			PulsedInputState.menu[KEY_MENU_CANCEL])
			&& StarShipPtr->special_counter == 0)
	{
#define MENU_DELAY 10
		HyperspaceMenu ();
		StarShipPtr->cur_status_flags &= ~SHIP_AT_MAX_SPEED;
		StarShipPtr->special_counter = MENU_DELAY;
	}
}

/* Pale Drift 5.0: Shrapnel & Antimatter Shockwave helpers for Vanguard Mk II */
static void
plasma_shrapnel_preprocess (ELEMENT *ElementPtr)
{
	if (GetFrameIndex (ElementPtr->current.image.frame) < 23)
	{
		ElementPtr->next.image.frame =
				IncFrameIndex (ElementPtr->current.image.frame);
		ElementPtr->state_flags |= CHANGING;
	}
}

static void
plasma_shrapnel_collision (ELEMENT *ElementPtr0, POINT *pPt0,
		ELEMENT *ElementPtr1, POINT *pPt1)
{
	weapon_collision (ElementPtr0, pPt0, ElementPtr1, pPt1);
}

static void
spawn_plasma_burst (ELEMENT *OriginPtr, COUNT count, COUNT damage,
		COUNT life, SIZE speed, COUNT startIndex, COUNT angleOffset)
{
	STARSHIP *StarShipPtr;
	COUNT i;

	GetElementStarShip (OriginPtr, &StarShipPtr);
	if (!StarShipPtr || !StarShipPtr->RaceDescPtr
			|| !StarShipPtr->RaceDescPtr->ship_data.weapon[0])
		return;

	for (i = 0; i < count; ++i)
	{
		MISSILE_BLOCK mb;
		HELEMENT hShard;
		COUNT face = NORMALIZE_FACING (angleOffset
				+ ANGLE_TO_FACING ((i * FULL_CIRCLE) / count));

		mb.cx = OriginPtr->next.location.x;
		mb.cy = OriginPtr->next.location.y;
		mb.farray = StarShipPtr->RaceDescPtr->ship_data.weapon;
		mb.face = face;
		mb.index = startIndex;
		mb.sender = OriginPtr->playerNr;
		mb.flags = IGNORE_SIMILAR;
		mb.pixoffs = RES_SCALE (6);
		mb.speed = speed;
		mb.hit_points = (BYTE)damage;
		mb.damage = (BYTE)damage;
		mb.life = (COUNT)life;
		mb.preprocess_func = plasma_shrapnel_preprocess;
		mb.blast_offs = RES_SCALE (4);

		hShard = initialize_missile (&mb);
		if (hShard)
		{
			ELEMENT *ShardPtr;
			LockElement (hShard, &ShardPtr);
			ShardPtr->collision_func = plasma_shrapnel_collision;
			SetElementStarShip (ShardPtr, StarShipPtr);
			UnlockElement (hShard);
			PutElement (hShard);
		}
	}
}

static void
antimatter_bomb_death (ELEMENT *ElementPtr)
{
	STARSHIP *StarShipPtr;

	if (ElementPtr->state_flags & NONSOLID)
		return;

	GetElementStarShip (ElementPtr, &StarShipPtr);
	if (StarShipPtr && StarShipPtr->RaceDescPtr)
	{
		ProcessSound (SetAbsSoundIndex (
				StarShipPtr->RaceDescPtr->ship_data.ship_sounds, 0), ElementPtr);
	}

	/* 6-way expanding Antimatter Shockwave burst on impact or end-of-fuse! */
	spawn_plasma_burst (ElementPtr, 6, 2, 10,
			RES_BOOL (DISPLAY_TO_WORLD (20), RES_SCALE (DISPLAY_TO_WORLD (20))),
			16, 0);
}

static void
antimatter_bomb_collision (ELEMENT *ElementPtr0, POINT *pPt0,
		ELEMENT *ElementPtr1, POINT *pPt1)
{
	HELEMENT hBlastElement;

	hBlastElement = weapon_collision (ElementPtr0, pPt0, ElementPtr1, pPt1);
	if (hBlastElement)
	{
		ELEMENT *BlastElementPtr;
		LockElement (hBlastElement, &BlastElementPtr);
		BlastElementPtr->life_span = 8;
		BlastElementPtr->current.image.frame =
				SetAbsFrameIndex (ElementPtr0->current.image.frame, 20);
		UnlockElement (hBlastElement);
	}
	/* Trigger death_func cleanly once for the 6-way Antimatter Shockwave */
	ElementPtr0->life_span = 0;
}

static void
antimatter_bomb_preprocess (ELEMENT *ElementPtr)
{
	BYTE wait;

	/* Pulsing volatile Antimatter Core animation (frames 16..19) */
	if (GetFrameIndex (ElementPtr->current.image.frame) < 19)
		ElementPtr->next.image.frame = IncFrameIndex (ElementPtr->current.image.frame);
	else
		ElementPtr->next.image.frame = SetAbsFrameIndex (ElementPtr->current.image.frame, 16);
	ElementPtr->state_flags |= CHANGING;

	/* Gentle homing toward target if Phase-Lock Matrix is mounted */
	if (LONIBBLE (ElementPtr->turn_wait))
		--ElementPtr->turn_wait;
	else if ((wait = HINIBBLE (ElementPtr->turn_wait)))
	{
		COUNT facing = NORMALIZE_FACING (ANGLE_TO_FACING (
				GetVelocityTravelAngle (&ElementPtr->velocity)));
		if (TrackShip (ElementPtr, &facing) > 0)
			SetVelocityVector (&ElementPtr->velocity,
					RES_BOOL (DISPLAY_TO_WORLD (18), RES_SCALE (DISPLAY_TO_WORLD (18))),
					facing);
		ElementPtr->turn_wait = MAKE_BYTE (wait, wait);
	}
}

static void blaster_collision (ELEMENT *ElementPtr0, POINT *pPt0,
		ELEMENT *ElementPtr1, POINT *pPt1);
static void blaster_preprocess (ELEMENT *ElementPtr);

static void
spawn_point_defense (ELEMENT *ElementPtr)
{
	STARSHIP *StarShipPtr;

	GetElementStarShip (ElementPtr, &StarShipPtr);
	if (ElementPtr->state_flags & PLAYER_SHIP)
	{
		HELEMENT hDefense;

		hDefense = AllocElement ();
		if (hDefense)
		{
			ELEMENT *DefensePtr;

			LockElement (hDefense, &DefensePtr);
			DefensePtr->playerNr = ElementPtr->playerNr;
			DefensePtr->state_flags = APPEARING | NONSOLID | FINITE_LIFE;
			DefensePtr->death_func = spawn_point_defense;
			
			GetElementStarShip (ElementPtr, &StarShipPtr);
			SetElementStarShip (DefensePtr, StarShipPtr);
			UnlockElement (hDefense);

			PutElement (hDefense);
		}
	}
	else
	{
		BOOLEAN PaidFor;
		HELEMENT hObject, hNextObject;
		ELEMENT *ShipPtr;
		SIS_DATA *SisData;
		Color LaserColor;
		COUNT defensePower;
		static const Color ColorRange[] =
		{
			BUILD_COLOR (MAKE_RGB15_INIT (0x08, 0x1F, 0x1F), 0x7F),
			BUILD_COLOR (MAKE_RGB15_INIT (0x12, 0x16, 0x1F), 0x7E),
			BUILD_COLOR (MAKE_RGB15_INIT (0x1A, 0x0C, 0x1F), 0x7D),
			BUILD_COLOR (MAKE_RGB15_INIT (0x1F, 0x08, 0x1B), 0x7C),
			BUILD_COLOR (MAKE_RGB15_INIT (0x1F, 0x0E, 0x10), 0x7B),
			BUILD_COLOR (MAKE_RGB15_INIT (0x1F, 0x15, 0x06), 0x7A),
			BUILD_COLOR (MAKE_RGB15_INIT (0x1F, 0x1A, 0x04), 0x79),
			BUILD_COLOR (MAKE_RGB15_INIT (0x1F, 0x1F, 0x10), 0x78),
		};

		PaidFor = FALSE;
		defensePower = StarShipPtr->RaceDescPtr->characteristics.special_energy_cost;
		if (defensePower > 7)
			defensePower = 7;

		LaserColor = ColorRange[defensePower];
		SisData = GetCustomShipData (StarShipPtr->RaceDescPtr);
		LockElement (StarShipPtr->hShip, &ShipPtr);

		/* 1) Aegis Point-Defense Arcs against nearby missiles & enemies */
		for (hObject = GetTailElement (); hObject; hObject = hNextObject)
		{
			ELEMENT *ObjectPtr;

			LockElement (hObject, &ObjectPtr);
			hNextObject = GetPredElement (ObjectPtr);
			if (ObjectPtr != ShipPtr && CollidingElement (ObjectPtr) &&
					!OBJECT_CLOAKED (ObjectPtr))
			{
				SDWORD delta_x, delta_y;

				delta_x = ObjectPtr->next.location.x -
						ShipPtr->next.location.x;
				delta_y = ObjectPtr->next.location.y -
						ShipPtr->next.location.y;
				if (delta_x < 0)
					delta_x = -delta_x;
				if (delta_y < 0)
					delta_y = -delta_y;
				delta_x = WORLD_TO_DISPLAY (delta_x);
				delta_y = WORLD_TO_DISPLAY (delta_y);
				if ((UWORD)delta_x <= LASER_RANGE &&
						(UWORD)delta_y <= LASER_RANGE &&
						(UWORD)delta_x * (UWORD)delta_x +
						(UWORD)delta_y * (UWORD)delta_y <=
						LASER_RANGE * LASER_RANGE)
				{
					HELEMENT hPointDefense;
					LASER_BLOCK LaserBlock;

					if (!PaidFor)
					{
						if (!DeltaEnergy (ShipPtr,
								-(StarShipPtr->RaceDescPtr->characteristics.special_energy_cost
								<< 2)))
							break;

						ProcessSound (SetAbsSoundIndex (
										/* POINT_DEFENSE_LASER */
								StarShipPtr->RaceDescPtr->ship_data.ship_sounds, 1), ElementPtr);
						StarShipPtr->special_counter =
								StarShipPtr->RaceDescPtr->characteristics.special_wait;
						PaidFor = TRUE;
					}

					LaserBlock.cx = ShipPtr->next.location.x;
					LaserBlock.cy = ShipPtr->next.location.y;
					LaserBlock.face = 0;
					LaserBlock.ex = ObjectPtr->next.location.x
							- ShipPtr->next.location.x;
					LaserBlock.ey = ObjectPtr->next.location.y
							- ShipPtr->next.location.y;
					LaserBlock.sender = ShipPtr->playerNr;
					LaserBlock.flags = IGNORE_SIMILAR;
					LaserBlock.pixoffs = 0;
					LaserBlock.color = LaserColor;
					hPointDefense = initialize_laser (&LaserBlock);
					if (hPointDefense)
					{
						ELEMENT *PDPtr;

						LockElement (hPointDefense, &PDPtr);
						PDPtr->mass_points =
								StarShipPtr->RaceDescPtr->characteristics.special_energy_cost;
						SetElementStarShip (PDPtr, StarShipPtr);
						PDPtr->hTarget = 0;
						UnlockElement (hPointDefense);

						PutElement (hPointDefense);
					}
				}
			}
			UnlockElement (hObject);
		}

		/* 2) Pale Drift 8.0: Specialized Special Systems!
		 *    - PD8_SF_PHASE_CLOAK: engage 35-frame phase-evasion cloak shimmer
		 *    - PD8_SF_EMP_NOVA:    8-spoke 360 EMP ring vaporizing missiles & draining energy
		 *    - PD8_SF_DRONE_BAY:   launch 3 autonomous seeker drones
		 *    - PD8_SF_ANTIMATTER:  hurl 6-way Antimatter Bomb forward */
		if (!PaidFor)
		{
			SIZE specCost = (SIZE)(StarShipPtr->RaceDescPtr->characteristics.special_energy_cost << 2);
			if (specCost < 4)
				specCost = 4;
			if (DeltaEnergy (ShipPtr, -specCost))
			{
				ProcessSound (SetAbsSoundIndex (
						StarShipPtr->RaceDescPtr->ship_data.ship_sounds, 1), ElementPtr);
				StarShipPtr->special_counter =
						StarShipPtr->RaceDescPtr->characteristics.special_wait + 4;
				PaidFor = TRUE;
			}
		}

		if (PaidFor && SisData)
		{
			/* Pale Drift v0.28: Wraith-Drifter Signature Perk — Phase-Blink Micro-Dodge! */
			if (PD9_GetActiveChassis () == PD9_CHASSIS_WRAITH
					&& SisData->BlinkCooldown == 0)
			{
				COUNT ang = FACING_TO_ANGLE (StarShipPtr->ShipFacing);
				SIZE dash = WORLD_TO_VELOCITY (RES_SCALE (18));
				SisData->CloakTicks = (SisData->CloakTicks < 16) ? 16 : SisData->CloakTicks;
				SisData->BlinkCooldown = 48;
				ShipPtr->state_flags |= NONSOLID;
				SetPrimType (&DisplayArray[ShipPtr->PrimIndex], STAMPFILL_PRIM);
				SetPrimColor (&DisplayArray[ShipPtr->PrimIndex],
						BUILD_COLOR_RGBA (0x67, 0xE8, 0xF9, 0xFF));
				DeltaVelocityComponents (&ShipPtr->velocity,
						COSINE (ang, dash), SINE (ang, dash));
			}

			if (SisData->SpecialFlags & PD8_SF_PHASE_CLOAK)
			{
				SisData->CloakTicks = 35;
				ShipPtr->state_flags |= NONSOLID;
				SetPrimType (&DisplayArray[ShipPtr->PrimIndex], STAMPFILL_PRIM);
				SetPrimColor (&DisplayArray[ShipPtr->PrimIndex],
						BUILD_COLOR_RGBA (0x45, 0x95, 0xB8, 0xFF));
			}

			if (SisData->SpecialFlags & PD8_SF_EMP_NOVA)
			{
				COUNT spoke;
				Color empColor = BUILD_COLOR_RGBA (0x60, 0xE8, 0xFF, 0xFF);
				for (spoke = 0; spoke < 8; ++spoke)
				{
					COUNT ang = FACING_TO_ANGLE (spoke * 2);
					LASER_BLOCK lb;
					HELEMENT hArc;
					lb.cx = ShipPtr->next.location.x;
					lb.cy = ShipPtr->next.location.y;
					lb.face = 0;
					lb.ex = COSINE (ang, RES_SCALE (115));
					lb.ey = SINE (ang, RES_SCALE (115));
					lb.sender = ShipPtr->playerNr;
					lb.flags = IGNORE_SIMILAR;
					lb.pixoffs = 0;
					lb.color = empColor;
					hArc = initialize_laser (&lb);
					if (hArc)
					{
						ELEMENT *ArcPtr;
						LockElement (hArc, &ArcPtr);
						ArcPtr->mass_points = 3;
						SetElementStarShip (ArcPtr, StarShipPtr);
						ArcPtr->hTarget = 0;
						UnlockElement (hArc);
						PutElement (hArc);
					}
				}
				/* Drain energy from any nearby enemy ship */
				for (hObject = GetTailElement (); hObject; hObject = hNextObject)
				{
					ELEMENT *ObjPtr;
					LockElement (hObject, &ObjPtr);
					hNextObject = GetPredElement (ObjPtr);
					if (ObjPtr != ShipPtr && (ObjPtr->state_flags & PLAYER_SHIP)
							&& !elementsOfSamePlayer (ObjPtr, ShipPtr))
					{
						SDWORD dx = WORLD_TO_DISPLAY (ObjPtr->next.location.x - ShipPtr->next.location.x);
						SDWORD dy = WORLD_TO_DISPLAY (ObjPtr->next.location.y - ShipPtr->next.location.y);
						if (dx < 0) dx = -dx;
						if (dy < 0) dy = -dy;
						if (dx <= RES_SCALE (135) && dy <= RES_SCALE (135))
							DeltaEnergy (ObjPtr, -10);
					}
					UnlockElement (hObject);
				}
			}

			if ((SisData->SpecialFlags & PD8_SF_DRONE_BAY)
					&& StarShipPtr->RaceDescPtr->ship_data.weapon[0])
			{
				static const SBYTE fanOffs[3] = { -2, 0, +2 };
				int d;
				for (d = 0; d < 3; ++d)
				{
					MISSILE_BLOCK DroneBlock;
					HELEMENT hDrone;
					DroneBlock.cx = ShipPtr->next.location.x;
					DroneBlock.cy = ShipPtr->next.location.y;
					DroneBlock.farray = StarShipPtr->RaceDescPtr->ship_data.weapon;
					DroneBlock.face = NORMALIZE_FACING (StarShipPtr->ShipFacing + fanOffs[d]);
					DroneBlock.index = 9;
					DroneBlock.sender = ShipPtr->playerNr;
					DroneBlock.flags = IGNORE_SIMILAR;
					DroneBlock.pixoffs = SIS_VERT_OFFSET;
					DroneBlock.speed = RES_BOOL (DISPLAY_TO_WORLD (20),
							RES_SCALE (DISPLAY_TO_WORLD (20)));
					DroneBlock.hit_points = 3;
					DroneBlock.damage = 3;
					DroneBlock.life = 44;
					DroneBlock.preprocess_func = blaster_preprocess;
					DroneBlock.blast_offs = BLASTER_OFFSET;
					hDrone = initialize_missile (&DroneBlock);
					if (hDrone)
					{
						ELEMENT *DPtr;
						LockElement (hDrone, &DPtr);
						DPtr->collision_func = blaster_collision;
						DPtr->turn_wait = MAKE_BYTE (1, 1); /* built-in homing! */
						DPtr->thrust_wait = PD8_WEAP_VOID_TORP;
						SetElementStarShip (DPtr, StarShipPtr);
						UnlockElement (hDrone);
						PutElement (hDrone);
					}
				}
			}

			if (((SisData->SpecialFlags & PD8_SF_ANTIMATTER)
					|| (SisData->SpecialFlags == 0))
					&& StarShipPtr->RaceDescPtr->ship_data.weapon[0])
			{
				MISSILE_BLOCK BombBlock;
				HELEMENT hBomb;
				COUNT bombDmg = 4 + (defensePower > 4 ? 4 : defensePower);

				BombBlock.cx = ShipPtr->next.location.x;
				BombBlock.cy = ShipPtr->next.location.y;
				BombBlock.farray = StarShipPtr->RaceDescPtr->ship_data.weapon;
				BombBlock.face = StarShipPtr->ShipFacing;
				BombBlock.index = 16;
				BombBlock.sender = ShipPtr->playerNr;
				BombBlock.flags = IGNORE_SIMILAR;
				BombBlock.pixoffs = SIS_VERT_OFFSET;
				BombBlock.speed = RES_BOOL (DISPLAY_TO_WORLD (18),
						RES_SCALE (DISPLAY_TO_WORLD (18)));
				BombBlock.hit_points = (BYTE)bombDmg;
				BombBlock.damage = (BYTE)bombDmg;
				BombBlock.life = 34;
				BombBlock.preprocess_func = antimatter_bomb_preprocess;
				BombBlock.blast_offs = BLASTER_OFFSET;

				hBomb = initialize_missile (&BombBlock);
				if (hBomb)
				{
					ELEMENT *BombPtr;
					BYTE nt = (SisData && SisData->num_trackers)
							? (BYTE)((4 - SisData->num_trackers) & 3) : 0;

					LockElement (hBomb, &BombPtr);
					BombPtr->collision_func = antimatter_bomb_collision;
					BombPtr->death_func = antimatter_bomb_death;
					BombPtr->turn_wait = MAKE_BYTE (nt, nt);
					SetElementStarShip (BombPtr, StarShipPtr);
					UnlockElement (hBomb);
					PutElement (hBomb);
				}
			}
		}

		UnlockElement (StarShipPtr->hShip);
	}
}

static COUNT pd9_prev_battle_crew = 0;
static int pd9_armor_accum = 0;

static void
sis_battle_preprocess (ELEMENT *ElementPtr)
{
	STARSHIP *StarShipPtr;
	SIS_DATA *SisData;
	const PD9ChassisInfo *cinfo;

	GetElementStarShip (ElementPtr, &StarShipPtr);
	SisData = GetCustomShipData (StarShipPtr->RaceDescPtr);

	/* Pale Drift 9.0: Armored Flagship Chassis damage mitigation (Aegis 25%, Prism 10%) */
	cinfo = PD9_GetChassisInfo (PD9_GetActiveChassis ());
	if (cinfo->armorPct > 0 && ElementPtr->crew_level > 0)
	{
		if (pd9_prev_battle_crew > ElementPtr->crew_level)
		{
			int lost = (int)(pd9_prev_battle_crew - ElementPtr->crew_level);
			int saved;
			pd9_armor_accum += lost * cinfo->armorPct;
			saved = pd9_armor_accum / 100;
			pd9_armor_accum %= 100;
			if (saved > 0)
			{
				if (ElementPtr->crew_level + (COUNT)saved > StarShipPtr->RaceDescPtr->ship_info.max_crew)
					saved = (int)(StarShipPtr->RaceDescPtr->ship_info.max_crew - ElementPtr->crew_level);
				if (saved > 0)
					DeltaCrew (ElementPtr, saved);
			}
		}
		pd9_prev_battle_crew = ElementPtr->crew_level;
	}

	/* Pale Drift v0.28: Vindicator-Class Keel Harmonic Surge (+2 battery regen below 50% energy) */
	if (SisData)
	{
		if (SisData->BlinkCooldown > 0)
			--SisData->BlinkCooldown;
		if (PD9_GetActiveChassis () == PD9_CHASSIS_VANGUARD
				&& StarShipPtr->RaceDescPtr->ship_info.energy_level * 2
				< StarShipPtr->RaceDescPtr->ship_info.max_energy)
		{
			if (++SisData->SurgeTick >= 12)
			{
				SisData->SurgeTick = 0;
				DeltaEnergy (ElementPtr, 2);
			}
		}
		else
		{
			SisData->SurgeTick = 0;
		}
	}

	if (SisData && SisData->CloakTicks > 0)
	{
		--SisData->CloakTicks;
		if (SisData->CloakTicks == 0)
		{
			ElementPtr->state_flags &= ~NONSOLID;
			SetPrimType (&DisplayArray[ElementPtr->PrimIndex], STAMP_PRIM);
		}
		else
		{
			ElementPtr->state_flags |= NONSOLID;
			SetPrimType (&DisplayArray[ElementPtr->PrimIndex],
					(SisData->CloakTicks & 1) ? STAMPFILL_PRIM : STAMP_PRIM);
		}
	}

	if (StarShipPtr->RaceDescPtr->characteristics.special_energy_cost == 0)
	{
		StarShipPtr->cur_status_flags &= ~SPECIAL;
		StarShipPtr->special_counter = 2;
	}
	if (!(StarShipPtr->RaceDescPtr->ship_info.ship_flags
			& (FIRES_FORE | FIRES_RIGHT | FIRES_AFT | FIRES_LEFT)))
	{
		StarShipPtr->cur_status_flags &= ~WEAPON;
		StarShipPtr->weapon_counter = 2;
	}
}

static void
sis_battle_postprocess (ELEMENT *ElementPtr)
{
	STARSHIP *StarShipPtr;

	GetElementStarShip (ElementPtr, &StarShipPtr);
	if ((StarShipPtr->cur_status_flags & SPECIAL)
			&& StarShipPtr->special_counter == 0
			&& StarShipPtr->RaceDescPtr->characteristics.special_energy_cost)
	{
		spawn_point_defense (ElementPtr);
	}
}

static void
blaster_collision (ELEMENT *ElementPtr0, POINT *pPt0,
		ELEMENT *ElementPtr1, POINT *pPt1)
{
	HELEMENT hBlastElement;
	BYTE kind = ElementPtr0->thrust_wait;

	hBlastElement = weapon_collision (ElementPtr0, pPt0, ElementPtr1, pPt1);
	if (hBlastElement)
	{
		ELEMENT *BlastElementPtr;

		LockElement (hBlastElement, &BlastElementPtr);
		switch (ElementPtr0->mass_points)
		{
			case BLASTER_DAMAGE * 1:
				BlastElementPtr->life_span = 2;
				BlastElementPtr->current.image.frame =
						SetAbsFrameIndex (ElementPtr0->current.image.frame, 0);
				BlastElementPtr->preprocess_func = NULL;
				break;
			case BLASTER_DAMAGE * 2:
				BlastElementPtr->life_span = 6;
				BlastElementPtr->current.image.frame =
						IncFrameIndex (ElementPtr0->current.image.frame);
				break;
			default:
				BlastElementPtr->life_span = 7;
				BlastElementPtr->current.image.frame =
						SetAbsFrameIndex (ElementPtr0->current.image.frame, 20);
				break;
		}
		UnlockElement (hBlastElement);
	}

	/* Pale Drift 8.0 Exotic Weapon Impact Effects! */
	if (kind == PD8_WEAP_ION_PULSE)
	{
		if (ElementPtr1 && (ElementPtr1->state_flags & PLAYER_SHIP))
			DeltaEnergy (ElementPtr1, -8);
		spawn_plasma_burst (ElementPtr0, 2, 1, 5,
				RES_BOOL (DISPLAY_TO_WORLD (18), RES_SCALE (DISPLAY_TO_WORLD (18))),
				9, 4);
	}
	else if (kind == PD8_WEAP_GRAV_FLAK)
	{
		spawn_plasma_burst (ElementPtr0, 5, 2, 8,
				RES_BOOL (DISPLAY_TO_WORLD (19), RES_SCALE (DISPLAY_TO_WORLD (19))),
				9, 1);
	}
	else if (kind == PD8_WEAP_VOID_TORP)
	{
		spawn_plasma_burst (ElementPtr0, 3, 2, 8,
				RES_BOOL (DISPLAY_TO_WORLD (17), RES_SCALE (DISPLAY_TO_WORLD (17))),
				9, 3);
	}
	else if (kind == PD8_WEAP_STATIC_WEB)
	{
		if (ElementPtr1 && (ElementPtr1->state_flags & PLAYER_SHIP))
			ZeroVelocityComponents (&ElementPtr1->velocity);
	}
	else if (kind == PD8_WEAP_SOLAR_FLARE)
	{
		spawn_plasma_burst (ElementPtr0, 6, 2, 10,
				RES_BOOL (DISPLAY_TO_WORLD (20), RES_SCALE (DISPLAY_TO_WORLD (20))),
				16, 1);
	}
	else if (kind == PD8_WEAP_ABYSSAL_MAW)
	{
		if (ElementPtr1 && (ElementPtr1->state_flags & PLAYER_SHIP))
			DeltaEnergy (ElementPtr1, -6);
		spawn_plasma_burst (ElementPtr0, 8, 2, 12,
				RES_BOOL (DISPLAY_TO_WORLD (22), RES_SCALE (DISPLAY_TO_WORLD (22))),
				16, 0);
	}
	else if (kind == BLASTER_WEAPON || ElementPtr0->mass_points == BLASTER_DAMAGE * 2)
	{
		/* Singularity Lance: crackling twin-spark plasma discharge on impact! */
		COUNT travelFace = NORMALIZE_FACING (ANGLE_TO_FACING (
				GetVelocityTravelAngle (&ElementPtr0->velocity)));
		spawn_plasma_burst (ElementPtr0, 2, 1, 6,
				RES_BOOL (DISPLAY_TO_WORLD (18), RES_SCALE (DISPLAY_TO_WORLD (18))),
				9, NORMALIZE_FACING (travelFace + 4));
	}
	else if (kind == CANNON_WEAPON || ElementPtr0->mass_points == BLASTER_DAMAGE * 3)
	{
		/* Hellfire Plasma Cannon: 4-way solar-crimson Plasma Shrapnel Nova! */
		spawn_plasma_burst (ElementPtr0, 4, 2, 9,
				RES_BOOL (DISPLAY_TO_WORLD (20), RES_SCALE (DISPLAY_TO_WORLD (20))),
				16, 2);
	}
}

static void
blaster_preprocess (ELEMENT *ElementPtr)
{
	BYTE wait;

	switch (ElementPtr->mass_points)
	{
		case BLASTER_DAMAGE * 1:
			if (GetFrameIndex (ElementPtr->current.image.frame) < 8)
			{
				ElementPtr->next.image.frame =
						IncFrameIndex (ElementPtr->current.image.frame);
				ElementPtr->state_flags |= CHANGING;
			}
			break;
		default:
			if (ElementPtr->mass_points >= BLASTER_DAMAGE * 3)
			{
				if (GetFrameIndex (ElementPtr->current.image.frame) < 19)
					ElementPtr->next.image.frame =
							IncFrameIndex (ElementPtr->current.image.frame);
				else
					ElementPtr->next.image.frame =
							SetAbsFrameIndex (ElementPtr->current.image.frame, 16);
				ElementPtr->state_flags |= CHANGING;
			}
			break;
	}

	if (LONIBBLE (ElementPtr->turn_wait))
		--ElementPtr->turn_wait;
	else if ((wait = HINIBBLE (ElementPtr->turn_wait)))
	{
		COUNT facing;

		facing = NORMALIZE_FACING (ANGLE_TO_FACING (
				GetVelocityTravelAngle (&ElementPtr->velocity)));
		if (TrackShip (ElementPtr, &facing) > 0)
			SetVelocityVector (&ElementPtr->velocity, BLASTER_SPEED_BOOL, facing);

		ElementPtr->turn_wait = MAKE_BYTE (wait, wait);
	}
}

static COUNT
initialize_blasters (ELEMENT *ShipPtr, HELEMENT BlasterArray[])
{
	BYTE nt;
	COUNT i, outCount = 0;
	STARSHIP *StarShipPtr;
	SIS_DATA *SisData;

	GetElementStarShip (ShipPtr, &StarShipPtr);
	SisData = GetCustomShipData (StarShipPtr->RaceDescPtr);

	nt = (BYTE)((4 - SisData->num_trackers) & 3);

	for (i = 0; i < SisData->num_blasters && outCount < 6; ++i)
	{
		MISSILE_BLOCK MissileBlock = SisData->MissileBlock[i];
		BYTE kind = SisData->BlasterKind[i];
		COUNT fireFace = NORMALIZE_FACING (StarShipPtr->ShipFacing
				+ MissileBlock.face);

		/* Instant hitscan beam weapons: 2155 Harmonic Beam & Lattice Prism Ray */
		if (kind == PD8_WEAP_ECHO_BEAM || kind == PD8_WEAP_CHMMR_LANCE)
		{
			LASER_BLOCK lb;
			COUNT ang = FACING_TO_ANGLE (fireFace);
			SIZE range = (kind == PD8_WEAP_CHMMR_LANCE)
					? RES_SCALE (210) : RES_SCALE (185);
			HELEMENT hBeam;

			lb.cx = ShipPtr->next.location.x;
			lb.cy = ShipPtr->next.location.y;
			lb.face = fireFace;
			lb.ex = COSINE (ang, range);
			lb.ey = SINE (ang, range);
			lb.sender = ShipPtr->playerNr;
			lb.flags = IGNORE_SIMILAR;
			lb.pixoffs = MissileBlock.pixoffs;
			lb.color = (kind == PD8_WEAP_CHMMR_LANCE)
					? BUILD_COLOR_RGBA (0x45, 0xFF, 0xE5, 0xFF)
					: BUILD_COLOR_RGBA (0xFF, 0x55, 0x85, 0xFF);
			hBeam = initialize_laser (&lb);
			if (hBeam)
			{
				ELEMENT *BeamPtr;
				LockElement (hBeam, &BeamPtr);
				BeamPtr->mass_points = (kind == PD8_WEAP_CHMMR_LANCE) ? 6 : 5;
				SetElementStarShip (BeamPtr, StarShipPtr);
				UnlockElement (hBeam);
				BlasterArray[outCount++] = hBeam;
			}
			/* Lattice Prism Ray also emits a refracted cyan plasma bolt! */
			if (kind == PD8_WEAP_CHMMR_LANCE && outCount < 6)
			{
				MissileBlock.cx = ShipPtr->next.location.x;
				MissileBlock.cy = ShipPtr->next.location.y;
				MissileBlock.farray = StarShipPtr->RaceDescPtr->ship_data.weapon;
				MissileBlock.sender = ShipPtr->playerNr;
				MissileBlock.face = fireFace;
				BlasterArray[outCount] = initialize_missile (&MissileBlock);
				if (BlasterArray[outCount])
				{
					ELEMENT *BPtr;
					LockElement (BlasterArray[outCount], &BPtr);
					BPtr->collision_func = blaster_collision;
					BPtr->turn_wait = MAKE_BYTE (nt, nt);
					BPtr->thrust_wait = kind;
					SetElementStarShip (BPtr, StarShipPtr);
					UnlockElement (BlasterArray[outCount]);
					++outCount;
				}
			}
			continue;
		}

		MissileBlock.cx = ShipPtr->next.location.x;
		MissileBlock.cy = ShipPtr->next.location.y;
		MissileBlock.farray = StarShipPtr->RaceDescPtr->ship_data.weapon;
		MissileBlock.sender = ShipPtr->playerNr;
		MissileBlock.face = fireFace;

		BlasterArray[outCount] = initialize_missile (&MissileBlock);
		if (BlasterArray[outCount])
		{
			ELEMENT *BlasterPtr;
			BYTE homWait = (kind == PD8_WEAP_VOID_TORP)
					? (BYTE)((nt && nt < 2) ? nt : 1) : nt;

			LockElement (BlasterArray[outCount], &BlasterPtr);
			BlasterPtr->collision_func = blaster_collision;
			BlasterPtr->turn_wait = MAKE_BYTE (homWait, homWait);
			BlasterPtr->thrust_wait = kind;
			SetElementStarShip (BlasterPtr, StarShipPtr);
			UnlockElement (BlasterArray[outCount]);
			++outCount;
		}
	}

	/* Pale Drift v0.28: Prism Sovereign Signature Perk — Beam Refraction Overcharge!
	 * Every 3rd primary volley refracts twin bonus cyan bolts at +-1 facing angles. */
	if (outCount > 0 && PD9_GetActiveChassis () == PD9_CHASSIS_PRISM
			&& StarShipPtr->RaceDescPtr->ship_data.weapon[0])
	{
		if (++SisData->VolleyCount >= 3)
		{
			static const SBYTE refrOffs[2] = { -1, +1 };
			int r;
			SisData->VolleyCount = 0;
			for (r = 0; r < 2; ++r)
			{
				MISSILE_BLOCK rb;
				HELEMENT hRefr;
				rb.cx = ShipPtr->next.location.x;
				rb.cy = ShipPtr->next.location.y;
				rb.farray = StarShipPtr->RaceDescPtr->ship_data.weapon;
				rb.face = NORMALIZE_FACING (StarShipPtr->ShipFacing + refrOffs[r]);
				rb.index = 9;
				rb.sender = ShipPtr->playerNr;
				rb.flags = IGNORE_SIMILAR;
				rb.pixoffs = SIS_VERT_OFFSET;
				rb.speed = (BLASTER_SPEED_BOOL * 5) / 4;
				rb.hit_points = 3;
				rb.damage = 3;
				rb.life = BLASTER_LIFE + 4;
				rb.preprocess_func = blaster_preprocess;
				rb.blast_offs = BLASTER_OFFSET;
				hRefr = initialize_missile (&rb);
				if (hRefr)
				{
					ELEMENT *RPtr;
					LockElement (hRefr, &RPtr);
					RPtr->collision_func = blaster_collision;
					RPtr->turn_wait = MAKE_BYTE (nt, nt);
					RPtr->thrust_wait = BLASTER_WEAPON;
					SetElementStarShip (RPtr, StarShipPtr);
					UnlockElement (hRefr);
					PutElement (hRefr);
				}
			}
		}
	}

	return outCount;
}

static void
sis_intelligence (ELEMENT *ShipPtr, EVALUATE_DESC *ObjectsOfConcern,
		COUNT ConcernCounter)
{
	EVALUATE_DESC *lpEvalDesc;
	STARSHIP *StarShipPtr;
	SIS_DATA *SisData;

	GetElementStarShip (ShipPtr, &StarShipPtr);
	SisData = GetCustomShipData (StarShipPtr->RaceDescPtr);

	lpEvalDesc = &ObjectsOfConcern[ENEMY_WEAPON_INDEX];
	if (lpEvalDesc->ObjectPtr)
	{
		if (StarShipPtr->RaceDescPtr->characteristics.special_energy_cost)
		{
			if (StarShipPtr->special_counter == 0
					&& ((lpEvalDesc->ObjectPtr
					&& lpEvalDesc->which_turn <= 2)
					|| (ObjectsOfConcern[ENEMY_SHIP_INDEX].ObjectPtr != NULL
					&& ObjectsOfConcern[ENEMY_SHIP_INDEX].which_turn <= 4)))
				StarShipPtr->ship_input_state |= SPECIAL;
			else
				StarShipPtr->ship_input_state &= ~SPECIAL;
			lpEvalDesc->ObjectPtr = NULL;
		}
		else if (MANEUVERABILITY (&StarShipPtr->RaceDescPtr->cyborg_control)
				< RESOLUTION_COMPENSATED(MEDIUM_SHIP) 
				&& lpEvalDesc->MoveState == ENTICE
				&& (!(lpEvalDesc->ObjectPtr->state_flags & CREW_OBJECT)
				|| lpEvalDesc->which_turn <= 8)
				&& (!(lpEvalDesc->ObjectPtr->state_flags & FINITE_LIFE)
				|| (lpEvalDesc->ObjectPtr->mass_points >= 4
				&& lpEvalDesc->which_turn == 2
				&& ObjectsOfConcern[ENEMY_SHIP_INDEX].which_turn > 16)))
			lpEvalDesc->MoveState = PURSUE;
	}

	ship_intelligence (ShipPtr, ObjectsOfConcern, ConcernCounter);

	lpEvalDesc = &ObjectsOfConcern[ENEMY_SHIP_INDEX];
	if (SisData->num_trackers
			&& StarShipPtr->weapon_counter == 0
			&& !(StarShipPtr->ship_input_state & WEAPON)
			&& lpEvalDesc->ObjectPtr
			&& lpEvalDesc->which_turn <= 16)
	{
		COUNT direction_facing;
		SDWORD delta_x, delta_y;
		UWORD fire_flags, ship_flags;
		COUNT facing;

		delta_x = lpEvalDesc->ObjectPtr->current.location.x
				- ShipPtr->current.location.x;
		delta_y = lpEvalDesc->ObjectPtr->current.location.y
				- ShipPtr->current.location.y;
		direction_facing = NORMALIZE_FACING (
				ANGLE_TO_FACING (ARCTAN (delta_x, delta_y)));

		ship_flags = StarShipPtr->RaceDescPtr->ship_info.ship_flags;
		for (fire_flags = FIRES_FORE, facing = StarShipPtr->ShipFacing;
				fire_flags <= FIRES_LEFT;
				fire_flags <<= 1, facing += QUADRANT)
		{
			if ((ship_flags & fire_flags) && NORMALIZE_FACING (
					direction_facing - facing + ANGLE_TO_FACING (OCTANT)
					) <= ANGLE_TO_FACING (QUADRANT))
			{
				StarShipPtr->ship_input_state |= WEAPON;
				break;
			}
		}
	}
}

static void
InitWeaponSlots (RACE_DESC *RaceDescPtr, const BYTE *ModuleSlots)
{
	COUNT i;
	SIS_DATA *SisData = GetCustomShipData (RaceDescPtr);
	MISSILE_BLOCK *lpMB = SisData->MissileBlock;

	SisData->num_blasters = 0;
	for (i = 0; i < NUM_MODULE_SLOTS; ++i)
	{
		BYTE modId;
		COUNT energyAdd = 2;
		BOOLEAN IfHard = DIF_HARD && (i == 1 || i == 2) ? TRUE : FALSE;

		if (i == 3)
			i = NUM_MODULE_SLOTS - 1;
		
		modId = ModuleSlots[(NUM_MODULE_SLOTS - 1) - i];
		if (!PD8_IsAnyWeapon (modId))
			continue;

		lpMB->flags = IGNORE_SIMILAR;
		lpMB->blast_offs = BLASTER_OFFSET;
		lpMB->speed = BLASTER_SPEED_BOOL;
		lpMB->preprocess_func = blaster_preprocess;
		lpMB->hit_points = BLASTER_HITS;
		lpMB->damage = BLASTER_DAMAGE;
		lpMB->life = BLASTER_LIFE;
		lpMB->index = 0;

		switch (modId)
		{
			case GUN_WEAPON:
				energyAdd = 1;
				break;
			case BLASTER_WEAPON:
				energyAdd = 2;
				lpMB->hit_points = BLASTER_HITS * 2;
				lpMB->damage = BLASTER_DAMAGE * 2;
				lpMB->life = BLASTER_LIFE + (BLASTER_LIFE >> 2);
				lpMB->index = 9;
				break;
			case CANNON_WEAPON:
				energyAdd = 3;
				lpMB->hit_points = BLASTER_HITS * 3;
				lpMB->damage = BLASTER_DAMAGE * 3;
				lpMB->life = BLASTER_LIFE + (BLASTER_LIFE >> 1);
				lpMB->index = 16;
				break;
			case PD8_WEAP_PHASE_NEEDLE:
				energyAdd = 1;
				lpMB->speed = (BLASTER_SPEED_BOOL * 4) / 3;
				lpMB->hit_points = 2;
				lpMB->damage = 2;
				lpMB->life = BLASTER_LIFE + 2;
				lpMB->index = 0;
				break;
			case PD8_WEAP_RAIL_SLING:
				energyAdd = 2;
				lpMB->speed = (BLASTER_SPEED_BOOL * 3) / 2;
				lpMB->hit_points = 4;
				lpMB->damage = 4;
				lpMB->life = BLASTER_LIFE + 5;
				lpMB->index = 0;
				break;
			case PD8_WEAP_ION_PULSE:
				energyAdd = 2;
				lpMB->hit_points = 3;
				lpMB->damage = 3;
				lpMB->life = BLASTER_LIFE + 4;
				lpMB->index = 9;
				break;
			case PD8_WEAP_GRAV_FLAK:
				energyAdd = 2;
				lpMB->hit_points = 4;
				lpMB->damage = 4;
				lpMB->life = BLASTER_LIFE + 4;
				lpMB->index = 9;
				break;
			case PD8_WEAP_ECHO_BEAM:
				energyAdd = 3;
				lpMB->hit_points = 5;
				lpMB->damage = 5;
				lpMB->life = BLASTER_LIFE;
				lpMB->index = 9;
				break;
			case PD8_WEAP_VOID_TORP:
				energyAdd = 3;
				lpMB->speed = (BLASTER_SPEED_BOOL * 3) / 4;
				lpMB->hit_points = 5;
				lpMB->damage = 5;
				lpMB->life = BLASTER_LIFE * 2;
				lpMB->index = 9;
				break;
			case PD8_WEAP_STATIC_WEB:
				energyAdd = 2;
				lpMB->hit_points = 3;
				lpMB->damage = 3;
				lpMB->life = BLASTER_LIFE + 6;
				lpMB->index = 0;
				break;
			case PD8_WEAP_SOLAR_FLARE:
				energyAdd = 4;
				lpMB->speed = (BLASTER_SPEED_BOOL * 3) / 4;
				lpMB->hit_points = 6;
				lpMB->damage = 6;
				lpMB->life = BLASTER_LIFE + 8;
				lpMB->index = 16;
				break;
			case PD8_WEAP_CHMMR_LANCE:
				energyAdd = 4;
				lpMB->hit_points = 4;
				lpMB->damage = 4;
				lpMB->life = BLASTER_LIFE + 5;
				lpMB->index = 9;
				break;
			case PD8_WEAP_ABYSSAL_MAW:
				energyAdd = 5;
				lpMB->speed = (BLASTER_SPEED_BOOL * 4) / 5;
				lpMB->hit_points = 8;
				lpMB->damage = 8;
				lpMB->life = BLASTER_LIFE + 10;
				lpMB->index = 16;
				break;
		}

		RaceDescPtr->characteristics.weapon_energy_cost +=
				energyAdd * (IfHard ? 3 : 2);

		SisData->BlasterKind[SisData->num_blasters] = modId;

		switch (i)
		{
			case 0: /* NOSE WEAPON */
				RaceDescPtr->ship_info.ship_flags |= FIRES_FORE;
				lpMB->pixoffs = SIS_VERT_OFFSET;
				lpMB->face = 0;
				break;
			case 1: /* SPREAD WEAPON */
				RaceDescPtr->ship_info.ship_flags |= FIRES_FORE;
				lpMB->pixoffs = SIS_VERT_OFFSET;
				lpMB->face = +1;
				/* copy it because there are two */
				lpMB[1] = lpMB[0];
				++lpMB;
				++SisData->num_blasters;
				SisData->BlasterKind[SisData->num_blasters] = modId;
				lpMB->face = NORMALIZE_FACING (-1);
				break;
			case 2: /* SIDE WEAPON */
				RaceDescPtr->ship_info.ship_flags |=
						FIRES_LEFT | FIRES_RIGHT;
				lpMB->pixoffs = SIS_HORZ_OFFSET;
				lpMB->face = ANGLE_TO_FACING (QUADRANT);
				/* copy it because there are two */
				lpMB[1] = lpMB[0];
				++lpMB;
				++SisData->num_blasters;
				SisData->BlasterKind[SisData->num_blasters] = modId;
				lpMB->face = NORMALIZE_FACING (-ANGLE_TO_FACING (QUADRANT));
				break;
			case NUM_MODULE_SLOTS - 1: /* TAIL WEAPON */
				RaceDescPtr->ship_info.ship_flags |= FIRES_AFT;
				lpMB->pixoffs = SIS_VERT_OFFSET;
				lpMB->face = ANGLE_TO_FACING (HALF_CIRCLE);
				break;
		}

		++lpMB;
		++SisData->num_blasters;
	}
}

static void
InitModuleSlots (RACE_DESC *RaceDescPtr, const BYTE *ModuleSlots)
{
	COUNT i;
	COUNT num_trackers, free_trackers = 0;
	SIS_DATA *SisData = GetCustomShipData (RaceDescPtr);

	RaceDescPtr->ship_info.max_crew = 0;
	SisData->SpecialFlags = 0;
	SisData->CloakTicks = 0;
	num_trackers = 0;
	for (i = 0; i < NUM_MODULE_SLOTS; ++i)
	{
		BYTE which_mod;

		which_mod = ModuleSlots[(NUM_MODULE_SLOTS - 1) - i];
		switch (which_mod)
		{
			case CREW_POD:
				RaceDescPtr->ship_info.max_crew += CREW_POD_CAPACITY;
				break;
			case PD8_UTIL_BIO_CRYO:
				RaceDescPtr->ship_info.max_crew += PD8_CRYO_POD_CAPACITY;
				break;
			case TRACKING_SYSTEM:
				++num_trackers;
				break;
			case PD8_UTIL_SCAN_ARRAY:
				++free_trackers;
				break;
			case ANTIMISSILE_DEFENSE:
				RaceDescPtr->characteristics.special_energy_cost +=
						ANTIMISSILE_ENERGY_INC;
				SisData->SpecialFlags |= PD8_SF_ANTIMATTER;
				break;
			case PD8_SPEC_PHASE_CLOAK:
				RaceDescPtr->characteristics.special_energy_cost += 1;
				SisData->SpecialFlags |= PD8_SF_PHASE_CLOAK;
				break;
			case PD8_SPEC_EMP_NOVA:
				RaceDescPtr->characteristics.special_energy_cost += 2;
				SisData->SpecialFlags |= PD8_SF_EMP_NOVA;
				break;
			case PD8_SPEC_SHIELD_DOME:
				RaceDescPtr->characteristics.special_energy_cost += 1;
				RaceDescPtr->ship_info.max_crew += 25;
				SisData->SpecialFlags |= PD8_SF_SHIELD_DOME;
				break;
			case PD8_SPEC_DRONE_BAY:
				RaceDescPtr->characteristics.special_energy_cost += 2;
				SisData->SpecialFlags |= PD8_SF_DRONE_BAY;
				break;
			case SHIVA_FURNACE:
				RaceDescPtr->characteristics.energy_regeneration +=
						SHIVA_ENERGY_REGEN_INC;
				break;
			case PD8_UTIL_AMBER_CORE:
				RaceDescPtr->characteristics.energy_regeneration += 3;
				RaceDescPtr->characteristics.energy_wait -= 2;
				if (RaceDescPtr->characteristics.energy_wait < MIN_ENERGY_WAIT)
					RaceDescPtr->characteristics.energy_wait = MIN_ENERGY_WAIT;
				break;
			case DYNAMO_UNIT:
				RaceDescPtr->characteristics.energy_wait -=
						DYNAMO_UNIT_ENERGY_WAIT_DEC;
				if (RaceDescPtr->characteristics.energy_wait < MIN_ENERGY_WAIT)
					RaceDescPtr->characteristics.energy_wait = MIN_ENERGY_WAIT;
				break;
			case PD8_STEALTH_NULL_SKIN:
				RaceDescPtr->characteristics.max_thrust += RES_SCALE (2);
				if (RaceDescPtr->characteristics.turn_wait > 3)
					RaceDescPtr->characteristics.turn_wait -= 2;
				break;
		}
	}

	if (num_trackers > MAX_TRACKING)
		num_trackers = MAX_TRACKING;
	RaceDescPtr->characteristics.weapon_energy_cost +=
			num_trackers * TRACKER_ENERGY_COST;
	SisData->num_trackers = num_trackers + free_trackers;
	if (SisData->num_trackers > MAX_TRACKING)
		SisData->num_trackers = MAX_TRACKING;
	if (RaceDescPtr->characteristics.special_energy_cost)
	{
		RaceDescPtr->ship_info.ship_flags |= POINT_DEFENSE;
		if (RaceDescPtr->characteristics.special_energy_cost > MAX_DEFENSE)
			RaceDescPtr->characteristics.special_energy_cost = MAX_DEFENSE;
	}
}

static void
InitDriveSlots (RACE_DESC *RaceDescPtr, const BYTE *DriveSlots)
{
	COUNT i;

	// NB. RaceDescPtr->characteristics.max_thrust is already initialised.
	RaceDescPtr->characteristics.thrust_wait = 0;
	for (i = 0; i < NUM_DRIVE_SLOTS; ++i)
	{
		switch (DriveSlots[i])
		{
			case FUSION_THRUSTER:
				RaceDescPtr->characteristics.max_thrust += RES_SCALE (2);
				++RaceDescPtr->characteristics.thrust_wait;
				break;
		}
	}
	RaceDescPtr->characteristics.thrust_wait = (BYTE)(
			THRUST_WAIT - (RaceDescPtr->characteristics.thrust_wait >> 1));
	RaceDescPtr->characteristics.max_thrust =
			((RaceDescPtr->characteristics.max_thrust /
			RaceDescPtr->characteristics.thrust_increment) + 1)
			* RaceDescPtr->characteristics.thrust_increment;
}

static void
InitJetSlots (RACE_DESC *RaceDescPtr, const BYTE *JetSlots)
{
	COUNT i;

	for (i = 0; i < NUM_JET_SLOTS; ++i)
	{
		switch (JetSlots[i])
		{
			case TURNING_JETS:
				if (RaceDescPtr->characteristics.turn_wait > 3)
					RaceDescPtr->characteristics.turn_wait -= 2;
				break;
		}
	}
}

RACE_DESC*
init_sis (void)
{
	RACE_DESC *RaceDescPtr;
	COUNT i;
	// The caller of this func will copy the struct
	static RACE_DESC new_sis_desc;
	SIS_DATA empty_data;
	memset (&empty_data, 0, sizeof (empty_data));

	if (IS_HD) {
		sis_desc.characteristics.max_thrust = RES_SCALE (MAX_THRUST);
		sis_desc.characteristics.thrust_increment = RES_SCALE (THRUST_INCREMENT);
		sis_desc.cyborg_control.WeaponRange = BLASTER_SPEED_HD * BLASTER_LIFE;
	}
	else
	{
		sis_desc.characteristics.max_thrust = MAX_THRUST;
		sis_desc.characteristics.thrust_increment = THRUST_INCREMENT;
		sis_desc.cyborg_control.WeaponRange = BLASTER_SPEED * BLASTER_LIFE;
	}

	/* copy initial ship settings to new_sis_desc */
	new_sis_desc = sis_desc;
	
	new_sis_desc.uninit_func = uninit_sis;

	if (inHQSpace ())
	{
		const PD9ChassisInfo *cinfo = PD9_GetChassisInfo (PD9_GetActiveChassis ());
		for (i = 0; i < NUM_VIEWS; ++i)
		{
			new_sis_desc.ship_data.ship_rsc[i] = NULL_RESOURCE;
			new_sis_desc.ship_data.weapon_rsc[i] = NULL_RESOURCE;
			new_sis_desc.ship_data.special_rsc[i] = NULL_RESOURCE;
		}
		new_sis_desc.ship_info.icons_rsc = NULL_RESOURCE;
		new_sis_desc.ship_data.captain_control.captain_rsc = NULL_RESOURCE;
		new_sis_desc.ship_data.victory_ditty_rsc = NULL_RESOURCE;
		new_sis_desc.ship_data.ship_sounds_rsc = NULL_RESOURCE;

		new_sis_desc.ship_data.ship_rsc[0] = cinfo->rscHyper;

		new_sis_desc.preprocess_func = sis_hyper_preprocess;
		new_sis_desc.postprocess_func = sis_hyper_postprocess;

		new_sis_desc.characteristics.max_thrust -= RES_SCALE (4);
	}
	else
	{
		int chId = PD9_GetActiveChassis ();
		const PD9ChassisInfo *cinfo = PD9_GetChassisInfo (chId);

		new_sis_desc.preprocess_func = sis_battle_preprocess;
		new_sis_desc.postprocess_func = sis_battle_postprocess;
		new_sis_desc.init_weapon_func = initialize_blasters;
		new_sis_desc.cyborg_control.intelligence_func = sis_intelligence;

		if (chId != PD9_CHASSIS_VANGUARD)
		{
			new_sis_desc.ship_info.icons_rsc = cinfo->rscIcons;
			new_sis_desc.ship_data.ship_rsc[0] = cinfo->rscBig;
			new_sis_desc.ship_data.ship_rsc[1] = cinfo->rscMed;
			new_sis_desc.ship_data.ship_rsc[2] = cinfo->rscSml;
		}
		else if (optFlagshipColor == OPT_3DO)
		{
			new_sis_desc.ship_info.icons_rsc = SIS_ICON_MASK_PMAP_ANIM_RED;
			new_sis_desc.ship_data.ship_rsc[0] = SIS_BIG_MASK_PMAP_ANIM_RED;
			new_sis_desc.ship_data.ship_rsc[1] = SIS_MED_MASK_PMAP_ANIM_RED;
			new_sis_desc.ship_data.ship_rsc[2] = SIS_SML_MASK_PMAP_ANIM_RED;
		}
		else
		{
			new_sis_desc.ship_info.icons_rsc = SIS_ICON_MASK_PMAP_ANIM;
			new_sis_desc.ship_data.ship_rsc[0] = SIS_BIG_MASK_PMAP_ANIM;
			new_sis_desc.ship_data.ship_rsc[1] = SIS_MED_MASK_PMAP_ANIM;
			new_sis_desc.ship_data.ship_rsc[2] = SIS_SML_MASK_PMAP_ANIM;
		}

		if (GET_GAME_STATE (CHMMR_BOMB_STATE) == 3)
			SET_GAME_STATE (BOMB_CARRIER, 1);
	}

	SetCustomShipData (&new_sis_desc, &empty_data);
	InitModuleSlots (&new_sis_desc, GLOBAL_SIS (ModuleSlots));
	InitWeaponSlots (&new_sis_desc, GLOBAL_SIS (ModuleSlots));
	InitDriveSlots (&new_sis_desc, GLOBAL_SIS (DriveSlots));
	InitJetSlots (&new_sis_desc, GLOBAL_SIS (JetSlots));

	/* Pale Drift 9.0: Apply active Flagship Chassis flight, reactor & weapon-efficiency perks */
	{
		const PD9ChassisInfo *cinfo = PD9_GetChassisInfo (PD9_GetActiveChassis ());
		if (cinfo->speedPct != 100)
		{
			int thr = (int)new_sis_desc.characteristics.max_thrust * cinfo->speedPct / 100;
			if (thr < RES_SCALE (8))
				thr = RES_SCALE (8);
			new_sis_desc.characteristics.max_thrust = (BYTE)thr;
		}
		if (cinfo->turnDelta != 0)
		{
			int tw = (int)new_sis_desc.characteristics.turn_wait + cinfo->turnDelta;
			if (tw < 2)
				tw = 2;
			new_sis_desc.characteristics.turn_wait = (BYTE)tw;
		}
		if (cinfo->energyWaitDelta != 0)
		{
			int ew = (int)new_sis_desc.characteristics.energy_wait + cinfo->energyWaitDelta;
			if (ew < 2)
				ew = 2;
			new_sis_desc.characteristics.energy_wait = (BYTE)ew;
		}
		if (cinfo->batteryBonus > 0)
		{
			new_sis_desc.characteristics.energy_regeneration += (BYTE)cinfo->batteryBonus;
		}
		if (cinfo->weaponEnergyPct != 100
				&& new_sis_desc.characteristics.weapon_energy_cost > 0)
		{
			int wec = (int)new_sis_desc.characteristics.weapon_energy_cost
					* cinfo->weaponEnergyPct / 100;
			if (wec < 1)
				wec = 1;
			new_sis_desc.characteristics.weapon_energy_cost = (BYTE)wec;
		}
		if (cinfo->massDelta != 0)
		{
			int m = (int)new_sis_desc.characteristics.ship_mass + cinfo->massDelta;
			if (m < 4)
				m = 4;
			if (m > MAX_SHIP_MASS)
				m = MAX_SHIP_MASS;
			new_sis_desc.characteristics.ship_mass = (BYTE)m;
		}
		if (cinfo->id == PD9_CHASSIS_WRAITH
				&& new_sis_desc.characteristics.special_energy_cost == 0)
		{
			new_sis_desc.characteristics.special_energy_cost = 1;
		}
		if (cinfo->id == PD9_CHASSIS_AEGIS)
		{
			new_sis_desc.ship_info.max_crew += 10;
		}
	}
	
	if (LOBYTE (GLOBAL (CurrentActivity)) == SUPER_MELEE)
	{
		new_sis_desc.ship_info.crew_level = new_sis_desc.ship_info.max_crew;
	}
	else
	{
		// Count the captain too.
		new_sis_desc.ship_info.max_crew++;
		new_sis_desc.ship_info.crew_level = GLOBAL_SIS (CrewEnlisted) + 1;
		new_sis_desc.ship_info.ship_flags |= PLAYER_CAPTAIN;
	}

	pd9_prev_battle_crew = new_sis_desc.ship_info.crew_level;
	pd9_armor_accum = 0;
	
	new_sis_desc.ship_info.energy_level = new_sis_desc.ship_info.max_energy;

	RaceDescPtr = &new_sis_desc;

	return (RaceDescPtr);
}

static void
uninit_sis (RACE_DESC *pRaceDesc)
{
	if (!inHQSpace ())
	{
		GLOBAL_SIS (CrewEnlisted) = pRaceDesc->ship_info.crew_level;
		if (pRaceDesc->ship_info.ship_flags & PLAYER_CAPTAIN)
			GLOBAL_SIS (CrewEnlisted)--;
	}

	SetCustomShipData (pRaceDesc, NULL);
}


