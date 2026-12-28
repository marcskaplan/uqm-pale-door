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

#include "scan.h"
#include "../colors.h"
#include "../controls.h"
#include "../menustat.h"
#include "../starmap.h"
#include "../races.h"
#include "../gameopt.h"
#include "../gamestr.h"
#include "../gendef.h"
#include "../globdata.h"
#include "../pd8_modules.h"
#include "../pd9_wonders.h"
#include "../pd5_testbridge.h"
#include "../pd15_world_depth.h"
#include "../pd21_barter.h"
#include "../shipcont.h"
#include "../units.h"
#include "../hyper.h"
#include "../sis.h"
		// for DrawHyperCoords(), DrawStatusMessage()
#include "../settings.h"
#include "../setup.h"
#include "../sounds.h"
#include "../state.h"
#include "../init.h"
#include "../uqmdebug.h"
#include "options.h"
#include "libs/inplib.h"
#include "libs/strlib.h"
#include "libs/graphics/gfx_common.h"
#include "libs/mathlib.h"
#include "libs/math/random.h"
#include "libs/memlib.h"
#include "../util.h"
		// For get_fuel_to_sol()
#include <stdlib.h>
#include <ctype.h> 
		// For isdigit()
#include <math.h> // sqrt()
#include "../build.h"
		// For StartSphereTracking()
#include "uqm/setupmenu.h"
#include "uqm/igfxres.h"
#include "uqm/nameref.h"

typedef enum {
	NORMAL_STARMAP,
	WAR_ERA_STARMAP,
	CONSTELLATION_MAP,
	HOMEWORLDS_MAP,
	RAINBOW_MAP,
	NUM_STARMAPS
} CURRENT_STARMAP_SHOWN;

typedef struct namePlate {
	RECT rect;
	TEXT text;
	BYTE index;
} NAMEPLATE;

static void
SwapPlates (NAMEPLATE *n1, NAMEPLATE *n2)
{
	NAMEPLATE temp = *n1;
	*n1 = *n2;
	*n2 = temp;
}

#define IGNORE_MOVING_SOI (1 << 5)
#define PRE_DEATH_SOI (1 << 6)
#define DEATH_SOI (1 << 7)

static POINT cursorLoc;
static POINT mapOrigin;
static int zoomLevel;
static FRAME StarMapFrame;
static CURRENT_STARMAP_SHOWN which_starmap;
static BOOLEAN starmapCleanMode = TRUE;
static BOOLEAN starmapLrsOpen = FALSE;
static int starmapLrsStarIdx = -1;

static int
PD12_GetScannerRange (void)
{
	int lvl = PD8_GetAstrolabeLevel ();
	if (lvl >= 2) return PD9_ASTROLABE_SCAN_RANGE; /* 240.0 ly */
	if (lvl == 1) return 1800;                     /* 180.0 ly */
	return 1200;                                   /* 120.0 ly base LRS */
}

static void
PD12_SyncStarMapState (BOOLEAN active)
{
	pd12_set_starmap_state (active, zoomLevel, (int)which_starmap,
			starmapCleanMode, starmapLrsOpen, starmapLrsStarIdx,
			(int)cursorLoc.x, (int)cursorLoc.y);
}

static inline long
signedDivWithError (long val, long divisor)
{
	int invert = 0;
	if (val < 0)
	{
		invert = 1;
		val = -val;
	}
	val = (val + ROUNDING_ERROR (divisor)) / divisor;
	return invert ? -val : val;
}

#define MAP_FIT_X ((MAX_X_UNIVERSE + 1) / ORIG_SIS_SCREEN_WIDTH + 1)
#define MAP_FIT_XX ((MAX_X_UNIVERSE + 1) / SIS_SCREEN_WIDTH + 1)

static inline COORD
universeToDispx (long ux)
{
	return signedDivWithError (((ux - mapOrigin.x) << zoomLevel)
			* ORIG_SIS_SCREEN_WIDTH, MAX_X_UNIVERSE + MAP_FIT_X)
			+ ((ORIG_SIS_SCREEN_WIDTH - 1) >> 1);
}
#define UNIVERSE_TO_DISPX(ux)  RES_SCALE (universeToDispx(ux))
#define ORIG_UNIVERSE_TO_DISPX(ux)  universeToDispx(ux)

/* Reserve the bottom 14 SD px (11px Tactical HUD footer + 3px margin)
 * so stars near y=0 (e.g. Lantern 503.9:37.3 & Super Giant Alpha Braidstar 486.1:26.2)
 * always render cleanly above the footer bar at 1x full-galaxy view. */
#define STARMAP_ORIG_VIEW_H (ORIG_SIS_SCREEN_HEIGHT - 14)
#define STARMAP_VIEW_H      (SIS_SCREEN_HEIGHT - RES_SCALE (14))

static inline COORD
universeToDispy (long uy)
{
	return signedDivWithError (((mapOrigin.y - uy) << zoomLevel)
			* STARMAP_ORIG_VIEW_H, MAX_Y_UNIVERSE + 2)
			+ ((STARMAP_ORIG_VIEW_H - 1) >> 1);
}
#define UNIVERSE_TO_DISPY(uy)  RES_SCALE (universeToDispy(uy))
#define ORIG_UNIVERSE_TO_DISPY(uy)  universeToDispy(uy)

static inline COORD
dispxToUniverse (COORD dx)
{
	return (((long)(dx - ((ORIG_SIS_SCREEN_WIDTH - 1) >> 1))
			* (MAX_X_UNIVERSE + MAP_FIT_X)) >> zoomLevel)
			/ ORIG_SIS_SCREEN_WIDTH + mapOrigin.x;
}
#define DISP_TO_UNIVERSEX(dx) dispxToUniverse(RES_DESCALE (dx))
#define ORIG_DISP_TO_UNIVERSEX(dx) dispxToUniverse(dx)

static inline COORD
dispyToUniverse (COORD dy)
{
	return (((long)(((STARMAP_ORIG_VIEW_H - 1) >> 1) - dy)
			* (MAX_Y_UNIVERSE + 2)) >> zoomLevel)
			/ STARMAP_ORIG_VIEW_H + mapOrigin.y;
}
#define DISP_TO_UNIVERSEY(dy) dispyToUniverse(RES_DESCALE (dy))
#define ORIG_DISP_TO_UNIVERSEY(dy) dispyToUniverse(dy)

// Old school HD-mod code for Malin's Sol ellipse.
static inline COORD
universeToDispx2 (COORD ux)
{
	long v = signedDivWithError ((((long)ux - mapOrigin.x) << zoomLevel)
		* SIS_SCREEN_WIDTH, MAX_X_UNIVERSE + MAP_FIT_XX)
		+ ((SIS_SCREEN_WIDTH - 1) >> 1);
	if (v > 32767) { return 32767; }
	if (v < -32768) { return -32768; }
	return v;
}
static inline COORD
universeToDispy2 (COORD uy)
{
	long v = signedDivWithError ((((long)mapOrigin.y - uy) << zoomLevel)
		* STARMAP_VIEW_H, MAX_Y_UNIVERSE + 2)
		+ ((STARMAP_VIEW_H - 1) >> 1);
	if (v > 32767) { return 32767; }
	if (v < -32768) { return -32768; }
	return v;
}

#define UNIVERSE_TO_DISPX2(ux) \
		(IS_HD ? universeToDispx2(ux) : universeToDispx(ux))
#define UNIVERSE_TO_DISPY2(uy) \
		(IS_HD ? universeToDispy2(uy) : universeToDispy(uy))

static BOOLEAN transition_pending;

static void
flashCurrentLocation (POINT *where, BOOLEAN force)
{
	static BOOLEAN redraw = FALSE;
	static BYTE c = 0;
	static int val = -2;
	static POINT universe;
	static TimeCount NextTime = 0;

	if (where)
		universe = *where;

	if (GetTimeCounter () >= NextTime)
	{
		NextTime = GetTimeCounter () + (ONE_SECOND / 16);

		if (c == 0x00 || c == 0x1A)
			val = -val;
		c += val;

		redraw = TRUE;
	}

	if (force || redraw)
	{
		Color OldColor;
		CONTEXT OldContext;
		STAMP s;

		OldContext = SetContext (SpaceContext);

		OldColor = SetContextForeGroundColor (
				BUILD_COLOR (MAKE_RGB15 (c, c, c), c));
		s.origin.x = UNIVERSE_TO_DISPX (universe.x);
		s.origin.y = UNIVERSE_TO_DISPY (universe.y);
		s.frame = IncFrameIndex (StarMapFrame);
		DrawFilledStamp (&s);
		SetContextForeGroundColor (OldColor);

		SetContext (OldContext);

		redraw = FALSE;
	}
}

static void
DrawCursor (COORD curs_x, COORD curs_y)
{
	STAMP s;

	s.origin.x = curs_x;
	s.origin.y = curs_y;
	s.frame = StarMapFrame;

	DrawStamp (&s);
}

static void
DrawMarker (POINT dest, BYTE type)
{
	STAMP s;

	if (type > 2)
		return;

	s.origin = MAKE_POINT (
			UNIVERSE_TO_DISPX (dest.x),
			UNIVERSE_TO_DISPY (dest.y));
	s.frame = SetAbsFrameIndex (MiscDataFrame, 106 + type);

	DrawStamp (&s);
}

static void
DrawAutoPilot (POINT *pDstPt)
{
	SIZE dx, dy,
				xincr, yincr,
				xerror, yerror,
				cycle, delta;
	POINT pt;
	STAMP s;

	if (!inHQSpace ())
		pt = CurStarDescPtr->star_pt;
	else
	{
		pt.x = LOGX_TO_UNIVERSE (GLOBAL_SIS (log_x));
		pt.y = LOGY_TO_UNIVERSE (GLOBAL_SIS (log_y));
	}

	if (IS_HD)
		s.frame = DecFrameIndex (stars_in_space);

	pt.x = UNIVERSE_TO_DISPX (pt.x);
	pt.y = UNIVERSE_TO_DISPY (pt.y);

	dx = UNIVERSE_TO_DISPX (pDstPt->x) - pt.x;
	if (dx >= 0)
		xincr = 1;
	else
	{
		xincr = -1;
		dx = -dx;
	}
	dx <<= 1;

	dy = UNIVERSE_TO_DISPY (pDstPt->y) - pt.y;
	if (dy >= 0)
		yincr = 1;
	else
	{
		yincr = -1;
		dy = -dy;
	}
	dy <<= 1;

	if (dx >= dy)
		cycle = dx;
	else
		cycle = dy;
	delta = xerror = yerror = cycle >> 1;

	SetContextForeGroundColor (
			BUILD_COLOR (MAKE_RGB15 (0x04, 0x04, 0x1F), 0x01));

	delta &= ~1;
	while (delta--)
	{
		if (IS_HD)
		{
			if (delta % 8 == 0 && delta != 0)
			{	// every eighth dot and not the last dot
				s.origin.x = pt.x;
				s.origin.y = pt.y;
				DrawFilledStamp (&s);
			}
		}
		else if (!(delta & 1))
			DrawPoint (&pt);

		if ((xerror -= dx) <= 0)
		{
			pt.x += xincr;
			xerror += cycle;
		}
		if ((yerror -= dy) <= 0)
		{
			pt.y += yincr;
			yerror += cycle;
		}
	}
}

static void
GetSphereRect (FLEET_INFO *FleetPtr, RECT *pRect, RECT *pRepairRect)
{
	long diameter;

	diameter = (long)(FleetPtr->known_strength * SPHERE_RADIUS_INCREMENT);
	pRect->extent.width = UNIVERSE_TO_DISPX (diameter)
			- UNIVERSE_TO_DISPX (0);
	if (pRect->extent.width < 0)
		pRect->extent.width = -pRect->extent.width;
	else if (pRect->extent.width == 0)
		pRect->extent.width = RES_SCALE (1);
	pRect->extent.height = UNIVERSE_TO_DISPY (diameter)
			- UNIVERSE_TO_DISPY (0);
	if (pRect->extent.height < 0)
		pRect->extent.height = -pRect->extent.height;
	else if (pRect->extent.height == 0)
		pRect->extent.height = RES_SCALE (1);

	pRect->corner.x = UNIVERSE_TO_DISPX (FleetPtr->known_loc.x);
	pRect->corner.y = UNIVERSE_TO_DISPY (FleetPtr->known_loc.y);
	pRect->corner.x -= pRect->extent.width >> 1;
	pRect->corner.y -= pRect->extent.height >> 1;

	{
		TEXT t;
		STRING locString;

		t.baseline.x = pRect->corner.x + (pRect->extent.width >> 1);
		t.baseline.y = pRect->corner.y + (pRect->extent.height >> 1)
				- RES_SCALE (1);
		t.align = ALIGN_CENTER;
		locString = SetAbsStringTableIndex (FleetPtr->race_strings, 1);
		t.CharCount = GetStringLength (locString);
		t.pStr = (UNICODE *)GetStringAddress (locString);
		TextRect (&t, pRepairRect, NULL);
		
		if (pRepairRect->corner.x <= 0)
			pRepairRect->corner.x = RES_SCALE (1);
		else if (pRepairRect->corner.x + pRepairRect->extent.width >=
				SIS_SCREEN_WIDTH)
			pRepairRect->corner.x =
					SIS_SCREEN_WIDTH - pRepairRect->extent.width
					- RES_SCALE (1);
		if (pRepairRect->corner.y <= 0)
			pRepairRect->corner.y = RES_SCALE (1);
		else if (pRepairRect->corner.y + pRepairRect->extent.height >=
				SIS_SCREEN_HEIGHT)
			pRepairRect->corner.y =
					SIS_SCREEN_HEIGHT - pRepairRect->extent.height
					- RES_SCALE (1);

		BoxUnion (pRepairRect, pRect, pRepairRect);
		pRepairRect->extent.width += RES_SCALE (1);
		pRepairRect->extent.height += RES_SCALE (1);
	}
}

// For showing the War-Era situation in starmap
static void
GetWarEraSphereRect (FLEET_INFO *FleetPtr, RECT *pRect, RECT *pRepairRect)
{
	long diameter = (long)(WarEraStrength (FleetPtr->SpeciesID) *
			SPHERE_RADIUS_INCREMENT);
	POINT loc = SeedFleetLocation (FleetPtr, plot_map, WAR_ERA);

	pRect->extent.width = UNIVERSE_TO_DISPX (diameter)
			- UNIVERSE_TO_DISPX (0);
	if (pRect->extent.width < 0)
		pRect->extent.width = -pRect->extent.width;
	else if (pRect->extent.width == 0)
		pRect->extent.width = RES_SCALE (1);
	pRect->extent.height = UNIVERSE_TO_DISPY (diameter)
			- UNIVERSE_TO_DISPY (0);
	if (pRect->extent.height < 0)
		pRect->extent.height = -pRect->extent.height;
	else if (pRect->extent.height == 0)
		pRect->extent.height = RES_SCALE (1);

	pRect->corner.x = UNIVERSE_TO_DISPX (loc.x);
	pRect->corner.y = UNIVERSE_TO_DISPY (loc.y);
	pRect->corner.x -= pRect->extent.width >> 1;
	pRect->corner.y -= pRect->extent.height >> 1;

	if (pRepairRect->corner.x <= 0)
		pRepairRect->corner.x = RES_SCALE (1);
	else if (pRepairRect->corner.x + pRepairRect->extent.width >=
			SIS_SCREEN_WIDTH)
	{
		pRepairRect->corner.x = SIS_SCREEN_WIDTH -
				pRepairRect->extent.width - RES_SCALE (1);
	}

	if (pRepairRect->corner.y <= 0)
		pRepairRect->corner.y = RES_SCALE (1);
	else if (pRepairRect->corner.y + pRepairRect->extent.height >=
			SIS_SCREEN_HEIGHT)
	{
		pRepairRect->corner.y = SIS_SCREEN_HEIGHT -
				pRepairRect->extent.height - RES_SCALE (1);
	}

	BoxUnion (pRepairRect, pRect, pRepairRect);
	pRepairRect->extent.width += RES_SCALE (1);
	pRepairRect->extent.height += RES_SCALE (1);
}

static unsigned int
FuelRequiredTo (POINT dest)
{
	COUNT fuel_required;
	DWORD f;
	POINT pt;

	if (!inHQSpace ())
		pt = CurStarDescPtr->star_pt;
	else
	{
		pt.x = LOGX_TO_UNIVERSE (GLOBAL_SIS (log_x));
		pt.y = LOGY_TO_UNIVERSE (GLOBAL_SIS (log_y));
	}

	pt.x -= dest.x;
	pt.y -= dest.y;

	f = (DWORD)((long)pt.x * pt.x + (long)pt.y * pt.y);
	if (f == 0 || GET_GAME_STATE (ARILOU_SPACE_SIDE) > 1)
		fuel_required = 0;
	else
		fuel_required = square_root (f) + (FUEL_TANK_SCALE / 20);

	return fuel_required;
}

// Begin Malin's fuel to Sol ellipse code. Edited by Kruzen
#define MATH_ROUND(X) ((X) + ((int)((X) + 0.5) > (X) ? 1 : 0))

POINT
GetPointOfEllipse (double a, double b, double radian)
{
	double t[2] = { a * cos (radian), b * sin (radian) };
	return (POINT) { (COORD)MATH_ROUND (t[0]), (COORD)MATH_ROUND (t[1]) };
}

POINT
ShiftPoint (POINT p, POINT S)
{
	return (POINT) { p.x + S.x, p.y + S.y };
}

POINT
RotatePoint (POINT p, POINT Pivot, double radian)
{
	double d[2] = { p.x - Pivot.x, p.y - Pivot.y };
	double cosine[2] = { cos (radian), sin (radian) };
	double x = Pivot.x + (d[0] * cosine[0] - d[1] * cosine[1]);
	double y = Pivot.y + (d[0] * cosine[1] + d[1] * cosine[0]);

	return (POINT) { MATH_ROUND (x), MATH_ROUND (y) };
}

// Kruzen: Merged together with overflow check. Functions above are redundant
POINT
CalcEllipsePoint (double a, double b, double rad_one, double rad_two, POINT Pivot)
{
	double q[2] = { a * cos (rad_one), b * sin (rad_one) };
	double w[2] = { MATH_ROUND (q[0]) + Pivot.x, MATH_ROUND (q[1]) + Pivot.y };

	double d[2] = { w[0] - Pivot.x, w[1] - Pivot.y};
	double cosine[2] = { cos (rad_two), sin (rad_two) };
	double x = Pivot.x + (d[0] * cosine[0] - d[1] * cosine[1]);
	double y = Pivot.y + (d[0] * cosine[1] + d[1] * cosine[0]);

	x = MATH_ROUND(x);
	if (x > 32767.0) { x = 32767.0; }
	if (x < -32768.0) { x = -32768.0; }

	y = MATH_ROUND (y);
	if (y > 32767.0) { y = 32767.0; }
	if (y < -32768.0) { y = -32768.0; }

	return (POINT) { UNIVERSE_TO_DISPX2 (x), UNIVERSE_TO_DISPY2 (y) };
}

BOOLEAN
onScreen (LINE *l, BOOLEAN ignoreX, BOOLEAN ignoreY)
{
	return !((l->first.x < 0 && l->second.x < 0 && !ignoreX)
			|| (l->first.x >= SIS_SCREEN_WIDTH
				&& l->second.x >= SIS_SCREEN_WIDTH && !ignoreX)
			|| (l->first.y < 0 && l->second.y < 0 && !ignoreY)
			|| (l->first.y >= SIS_SCREEN_HEIGHT
				&& l->second.y >= SIS_SCREEN_HEIGHT && !ignoreY));
}

static void
DrawNoReturnZone (void)
{
	double dist;
	POINT sol, sis;
	double halfFuel = GLOBAL_SIS (FuelOnBoard) / 2;

	sol = plot_map[SOL_DEFINED].star_pt;
	sis = (POINT){ LOGX_TO_UNIVERSE (GLOBAL_SIS (log_x)),
			LOGY_TO_UNIVERSE (GLOBAL_SIS (log_y)) };

	dist = (double)FuelRequiredTo (sol) / 2;
	
	if (dist <= halfFuel)
	{	// do not draw ellipse when fuel is not enough to reach Sol
		POINT curr, center, rmax_y, rmin_y;
		double i, Step, ry, rotation;

		ry = sqrt (pow (halfFuel, 2) - pow (dist, 2));

		// on max zoom ellipse edge becomes wobbly, so we cut num of
		// iterations in half on zoomLevel 3 and 4
		Step = (M_PI / (180.0f / (zoomLevel > 2 ? 2 : 1)));
		center = MAKE_POINT ((sis.x + sol.x) / 2, (sis.y + sol.y) / 2);
		rotation = atan2 (sol.y - sis.y, sol.x - sis.x);

		rmax_y = (POINT){ -1 , -1 };
		rmin_y = (POINT){ SIS_SCREEN_WIDTH, SIS_SCREEN_HEIGHT };

		for (i = 0; i < M_PI * 2; i += Step)
		{
			curr = CalcEllipsePoint (halfFuel, ry, i, rotation, center);
			if (curr.y > rmax_y.y)
				rmax_y = curr;

			if (curr.y < rmin_y.y)
				rmin_y = curr;
		}

		if (rmax_y.y >= 0 || rmin_y.y < SIS_SCREEN_HEIGHT)
		{// If the ellipse is completely off screen - drop it
			LINE L;
			LINE tempLine;
			POINT prev = CalcEllipsePoint (halfFuel, ry, i - Step, rotation, center);
			COORD dy;
			double err = ((double)rmax_y.x - (double)rmin_y.x)
					/ ((double)rmax_y.y - (double)rmin_y.y);

			for (i = 0; i < M_PI * 2; i += Step)
			{
				L.first = CalcEllipsePoint (halfFuel, ry, i, rotation, center);
				L.second.x = rmax_y.x
						- (COORD)(err * (rmax_y.y - L.first.y));
				L.second.y = L.first.y;

				if (onScreen (&L, FALSE, FALSE))
					DrawLine (&L, 1);

				dy = L.first.y - prev.y;

				MAKE_LINE (&tempLine, L.first, prev);

				if ((abs (dy) > 1)
						&& onScreen (&tempLine, TRUE,
							FALSE))
				{
					LINE L2;
					COORD iter;
					double y_err = ((double)L.first.x - (double)prev.x)
							/ ((double)L.first.y - (double)prev.y);

					if (dy < 0)
						iter = -1;
					else
						iter = 1;

					while (abs (dy) > 1)
					{
						L2.first.y = L2.second.y = prev.y + dy - iter;
						L2.first.x = L.first.x
								- (COORD)(y_err
									* (L.first.y - L2.first.y));
						L2.second.x = rmax_y.x
								- (COORD)(err * (rmax_y.y - L2.first.y));

						if (onScreen (&L2, FALSE, FALSE))
							DrawLine (&L2, 1);

						dy -= iter;
					}
				}
				prev = L.first;
			}
		}
	}
}

static void
GetFuelRect (DRECT *r, SDWORD diameter, POINT corner)
{// Operating with DRECT because of overflows in HD on max zoom
	SDWORD x, y, width, height;

	if (diameter < 0)
		diameter = 0;

	// Cap the diameter to a sane range
	if (diameter > MAX_X_UNIVERSE * 4)
		diameter = MAX_X_UNIVERSE * 4;

	// Calculate in case of overflow
	width = RES_SCALE (signedDivWithError (((diameter - mapOrigin.x) << zoomLevel)
			* ORIG_SIS_SCREEN_WIDTH, MAX_X_UNIVERSE + MAP_FIT_X)
			+ ((ORIG_SIS_SCREEN_WIDTH - 1) >> 1))
			- UNIVERSE_TO_DISPX (0);// Cannot overflow in current HD resolution

	if (width < 0)
		width = -width;

	height = RES_SCALE (signedDivWithError (((mapOrigin.y - diameter) << zoomLevel)
			* STARMAP_ORIG_VIEW_H, MAX_Y_UNIVERSE + 2)
			+ ((STARMAP_ORIG_VIEW_H - 1) >> 1))
			- UNIVERSE_TO_DISPY (0);// Cannot overflow in current HD resolution

	if (height < 0)
		height = -height;

	// SIS cannot leave universe boundaries, so cannot overflow either
	x = UNIVERSE_TO_DISPX (corner.x) - (width >> 1);
	y = UNIVERSE_TO_DISPY (corner.y) - (height >> 1);

	r->corner.x = x;
	r->corner.y = y;
	r->extent.width = width;
	r->extent.height = height;	
}

static void
DrawFuelCircle (BOOLEAN secondary)
{
	DRECT r;
	POINT corner;
	Color OldColor;
	DWORD OnBoardFuel = GLOBAL_SIS (FuelOnBoard);

	if (secondary)
	{
		OnBoardFuel -= FuelRequiredTo (GLOBAL (autopilot));
		corner = GLOBAL (autopilot);
	}
	else if (!inHQSpace())
		corner = CurStarDescPtr->star_pt;
	else
	{
		corner.x = LOGX_TO_UNIVERSE (GLOBAL_SIS (log_x));
		corner.y = LOGY_TO_UNIVERSE (GLOBAL_SIS (log_y));
	}

	GetFuelRect (&r, OnBoardFuel << 1, corner);

	if (secondary)
	{
		OldColor = SetContextForeGroundColor (DKGRAY_COLOR);
		DrawOval (&r, RES_BOOL (1,6), FALSE);
		SetContextForeGroundColor (OldColor);
	}
	else
	{
		/* Draw circle*/
		OldColor = SetContextForeGroundColor (STARMAP_FUEL_RANGE_COLOR);
		DrawFilledOval (&r);
		SetContextForeGroundColor (OldColor);

		if (optFuelRange > 1 || PD8_GetAstrolabeLevel () >= 1)
		{
			OldColor =
				SetContextForeGroundColor (STARMAP_SECONDARY_RANGE_COLOR);
			if (pointsEqual (corner, plot_map[SOL_DEFINED].star_pt))
			{// We are at Sol, foci are equal - draw a standard oval
				GetFuelRect (&r, OnBoardFuel, corner);
				DrawFilledOval (&r);
			}
			else
				DrawNoReturnZone ();

			SetContextForeGroundColor (OldColor);
		}
	}
}

// Taleden code of drawing ellipse. Unused because not precise enough
/*static void
DrawFuelEllipse ()
{
	Color OldColor;
	POINT center, sol, sis;
	double ry, dist, angle;
	double halfFuel = GLOBAL_SIS (FuelOnBoard) / 2;

	sol = (POINT){ SOL_X, SOL_Y };
	sis = (POINT){ LOGX_TO_UNIVERSE (GLOBAL_SIS (log_x)),
			LOGY_TO_UNIVERSE (GLOBAL_SIS (log_y)) };

	dist = FuelRequiredTo (sol) / 2;

	if (dist >= halfFuel)
		return;
	ry = sqrt (pow (halfFuel, 2) - pow (dist, 2));
	angle = atan2 (sis.y - sol.y, sis.x - sol.x) * 180.0 / M_PI;
	center = MAKE_POINT ((sis.x + sol.x) / 2, (sis.y + sol.y) / 2);

	// convert starmap coords to screen coords
	center.x = UNIVERSE_TO_DISPX (center.x);
	center.y = UNIVERSE_TO_DISPY (center.y);

	halfFuel = UNIVERSE_TO_DISPX (halfFuel) - UNIVERSE_TO_DISPX (0);
	if (halfFuel < 0)
		halfFuel = -halfFuel;
	ry = UNIVERSE_TO_DISPY (ry) - UNIVERSE_TO_DISPY (0);
	if (ry < 0)
		ry = -ry;

	// draw
	OldColor = SetContextForeGroundColor (STARMAP_SECONDARY_RANGE_COLOR);
	DrawRotatedEllipse (center.x, center.y, halfFuel, ry, angle, 1, 0);
	SetContextForeGroundColor (OldColor);
}*/

BOOLEAN
isHomeworld (BYTE Index)
{
	BOOLEAN raceBool = FALSE;

	switch (Index)
	{
		case CHMMR_DEFINED:
			if (IsHomeworldKnown (CHMMR_HOME)
				&& (CheckAlliance (CHMMR_SHIP) != DEAD_GUY || StarSeed))
				raceBool = TRUE;
			break;
		case ORZ_DEFINED:
			if (IsHomeworldKnown (ORZ_HOME)
				&& (CheckAlliance (ORZ_SHIP) != DEAD_GUY || StarSeed))
				raceBool = TRUE;
			break;
		case PKUNK_DEFINED:
			if (IsHomeworldKnown (PKUNK_HOME)
				&& (CheckAlliance (PKUNK_SHIP) != DEAD_GUY || StarSeed))
				raceBool = TRUE;
			break;
		case SHOFIXTI_DEFINED:
			if (IsHomeworldKnown (SHOFIXTI_HOME)
				&& (CheckAlliance (SHOFIXTI_SHIP) != DEAD_GUY || StarSeed))
				raceBool = TRUE;
			break;
		case SPATHI_DEFINED:
			if (IsHomeworldKnown (SPATHI_HOME)
				&& (CheckAlliance (SPATHI_SHIP) != DEAD_GUY || StarSeed))
				raceBool = TRUE;
			break;
		case SUPOX_DEFINED:
			if (IsHomeworldKnown (SUPOX_HOME)
				&& (CheckAlliance (SUPOX_SHIP) != DEAD_GUY || StarSeed))
				raceBool = TRUE;
			break;
		case THRADD_DEFINED:
			if (IsHomeworldKnown (THRADDASH_HOME)
				&& (CheckAlliance (THRADDASH_SHIP) != DEAD_GUY || StarSeed))
				raceBool = TRUE;
			break;
		case UTWIG_DEFINED:
			if (IsHomeworldKnown (UTWIG_HOME)
				&& (CheckAlliance (UTWIG_SHIP) != DEAD_GUY || StarSeed))
				raceBool = TRUE;
			break;
		case VUX_DEFINED:
			if (IsHomeworldKnown (VUX_HOME)
				&& (CheckAlliance (VUX_SHIP) != DEAD_GUY || StarSeed))
				raceBool = TRUE;
			break;
		case YEHAT_DEFINED:
			if (IsHomeworldKnown (YEHAT_HOME)
				&& (CheckAlliance (YEHAT_SHIP) != DEAD_GUY || StarSeed))
				raceBool = TRUE;
			break;
		case DRUUGE_DEFINED:
			if (IsHomeworldKnown (DRUUGE_HOME)
				&& (CheckAlliance (DRUUGE_SHIP) != DEAD_GUY || StarSeed))
				raceBool = TRUE;
			break;
		case ILWRATH_DEFINED:
			if (IsHomeworldKnown (ILWRATH_HOME)
				&& (CheckAlliance (ILWRATH_SHIP) != DEAD_GUY || StarSeed))
				raceBool = TRUE;
			break;
		case MYCON_DEFINED:
			if (IsHomeworldKnown (MYCON_HOME)
				&& (CheckAlliance (MYCON_SHIP) != DEAD_GUY || StarSeed))
				raceBool = TRUE;
			break;
		case SLYLANDRO_DEFINED:
			if (IsHomeworldKnown (SLYLANDRO_HOME))
				raceBool = TRUE;
			break;
		case UMGAH_DEFINED:
			if (IsHomeworldKnown (UMGAH_HOME)
				&& (CheckAlliance (UMGAH_SHIP) != DEAD_GUY || StarSeed))
				raceBool = TRUE;
			break;
		case ZOQFOT_DEFINED:
			if (IsHomeworldKnown (ZOQFOTPIK_HOME)
				&& (CheckAlliance (ZOQFOTPIK_SHIP) != DEAD_GUY || StarSeed))
				raceBool = TRUE;
			break;
		case SYREEN_DEFINED:
			if (IsHomeworldKnown (SYREEN_HOME)
				&& (CheckAlliance (SYREEN_SHIP) != DEAD_GUY || StarSeed))
				raceBool = TRUE;
			break;
		case ANDROSYNTH_DEFINED:
			if (IsHomeworldKnown (ANDROSYNTH_HOME)
				&& (CheckAlliance (ANDROSYNTH_SHIP) != DEAD_GUY || StarSeed))
				raceBool = TRUE;
			break;
		case SOL_DEFINED:
		case START_COLONY_DEFINED:
			raceBool = TRUE;
			break;
	}

	return raceBool;
}

const char *
markerBuf (const int star_index, const char* marker_state)
{
	static char buf[255];

	// marker_state is the middle part of the Game States
	// "SYS_VISITED_##" or "SYS_PLYR_MARKER_##" which is used to
	// differentiate between which kind of marker we're working with.

	snprintf (buf, sizeof (buf), "SYS_%s_%02u", marker_state,
			star_index / 32);

	return buf;
}

BOOLEAN
isStarMarked (const int star_index, const char *marker_state)
{
	int starIndex = star_index;
	DWORD starData;

	if (star_index == INTERNAL_STAR_INDEX)
		starIndex = (COUNT)(CurStarDescPtr - star_array);

	starData = D_GET_GAME_STATE (markerBuf (starIndex, marker_state));

	return (starData >> (starIndex % 32)) & 1;
}

void
setStarMarked (const int star_index, const char *marker_state)
{
	int starIndex = star_index;
	DWORD starData;

	if (starIndex == INTERNAL_STAR_INDEX)
		starIndex = (COUNT)(CurStarDescPtr - star_array);

	starData = D_GET_GAME_STATE (markerBuf (starIndex, marker_state));
	starData ^= (1 << (starIndex % 32));
	D_SET_GAME_STATE (markerBuf (starIndex, marker_state), starData);
}

static COORD
CheckTextsIntersect (RECT *curr, RECT *prev)
{
	if (((curr->corner.x + curr->extent.width) <= prev->corner.x) ||
			((prev->corner.x + prev->extent.width) <= curr->corner.x))
		return 0;

	if (((curr->corner.y + curr->extent.height) <= prev->corner.y) ||
			((prev->corner.y + prev->extent.height) <= curr->corner.y))
		return 0;

	return ((prev->extent.height + RES_SCALE (1)) - abs (curr->corner.y -
			prev->corner.y));
}

static void
AdjustTextRect (RECT *r, TEXT *t)
{
	COORD offs;
	if (r->corner.x <= 0)
	{
		offs = r->corner.x - RES_SCALE (1);
		t->baseline.x -= offs;
		r->corner.x -= offs;
	}
	else if (r->corner.x + r->extent.width
		>= SIS_SCREEN_WIDTH)
	{
		offs = (r->corner.x + r->extent.width)
			- SIS_SCREEN_WIDTH + RES_SCALE (1);
		t->baseline.x -= offs;
		r->corner.x -= offs;
	}
	if (r->corner.y <= 0)
	{
		offs = r->corner.y - RES_SCALE (1);
		t->baseline.y -= offs;
		r->corner.y -= offs;
	}
	else if (r->corner.y + r->extent.height
		>= SIS_SCREEN_HEIGHT)
	{
		offs = (r->corner.y + r->extent.height)
			- SIS_SCREEN_HEIGHT + RES_SCALE (1);
		t->baseline.y -= offs;
		r->corner.y -= offs;
	}
}

static void
DrawRaceName (TEXT *t, Color *c)
{
	// The text color is slightly lighter than the color of
	// the SoI.
	c->r = (c->r >= 0xff - CC5TO8 (0x03)) ?
			0xff : c->r + CC5TO8 (0x03);
	c->g = (c->g >= 0xff - CC5TO8 (0x03)) ?
			0xff : c->g + CC5TO8 (0x03);
	c->b = (c->b >= 0xff - CC5TO8 (0x03)) ?
			0xff : c->b + CC5TO8 (0x03);

	SetContextForeGroundColor (*c);
	font_DrawText (t);
}

Color
RaceColor (COUNT index)
{
	static const Color race_colors[] =
	{
		RACE_COLORS
	};
	if (optSphereColors == OPTVAL_DEFAULT_COLORS)
		return race_colors[index];
	// right now, assume OPTVAL_STARSEED_COLORS (option 1), but more options
	// can be added here with if statements, or with more complicated (better) code
	switch (index)
	{
		case ARILOU_SHIP: // Bold blue
			return (Color) BUILD_COLOR (MAKE_RGB15_INIT (0x00, 0x00, 0x17), 0x00);
		case CHMMR_SHIP: // Pale blue-grey
			return (Color) BUILD_COLOR (MAKE_RGB15_INIT (0x10, 0x15, 0x19), 0x00);
		case HUMAN_SHIP: // Blue
			return (Color) BUILD_COLOR (MAKE_RGB15_INIT (0x09, 0x09, 0x1B), 0x00);
		case ORZ_SHIP: // Plum
			return (Color) BUILD_COLOR (MAKE_RGB15_INIT (0x0D, 0x00, 0x05), 0x00);
		case PKUNK_SHIP: // Pinkunk
			return (Color) BUILD_COLOR (MAKE_RGB15_INIT (0x1C, 0x07, 0x19), 0x00);
		case SHOFIXTI_SHIP: // Marsupial brown
			return (Color) BUILD_COLOR (MAKE_RGB15_INIT (0x0A, 0x06, 0x00), 0x00);
		case SPATHI_SHIP: // Mustard yellow
			return (Color) BUILD_COLOR (MAKE_RGB15_INIT (0x15, 0x12, 0x03), 0x00);
		case SUPOX_SHIP: // Leaf green
			return (Color) BUILD_COLOR (MAKE_RGB15_INIT (0x05, 0x14, 0x01), 0x00);
		case THRADDASH_SHIP: // Dark cyan
			return (Color) BUILD_COLOR (MAKE_RGB15_INIT (0x00, 0x06, 0x08), 0x00);
		case UTWIG_SHIP: // Beige
			return (Color) BUILD_COLOR (MAKE_RGB15_INIT (0x1A, 0x16, 0x12), 0x00);
		case VUX_SHIP: // Very Ugly Aqua
			return (Color) BUILD_COLOR (MAKE_RGB15_INIT (0x06, 0x16, 0x0F), 0x00);
		case YEHAT_SHIP: // Royal purple
			return (Color) BUILD_COLOR (MAKE_RGB15_INIT (0x0A, 0x00, 0x11), 0x00);
		case MELNORME_SHIP: // Yellowish
			return (Color) BUILD_COLOR (MAKE_RGB15_INIT (0x1A, 0x16, 0x08), 0x00);
		case DRUUGE_SHIP: // Crimson (tm)
			return (Color) BUILD_COLOR (MAKE_RGB15_INIT (0x0F, 0x00, 0x00), 0x00);
		case ILWRATH_SHIP: // Purple
			return (Color) BUILD_COLOR (MAKE_RGB15_INIT (0x0E, 0x00, 0x0E), 0x00);
		case MYCON_SHIP: // Fungal fuchsia
			return (Color) BUILD_COLOR (MAKE_RGB15_INIT (0x14, 0x00, 0x0C), 0x00);
		case SLYLANDRO_SHIP: // Red Alert
			return (Color) BUILD_COLOR (MAKE_RGB15_INIT (0x1D, 0x00, 0x07), 0x00);
		case UMGAH_SHIP: // Olive
			return (Color) BUILD_COLOR (MAKE_RGB15_INIT (0x0B, 0x0C, 0x00), 0x00);
		case URQUAN_SHIP: // Dark Green
			return (Color) BUILD_COLOR (MAKE_RGB15_INIT (0x00, 0x08, 0x00), 0x00);
		case ZOQFOTPIK_SHIP: // Orange
			return (Color) BUILD_COLOR (MAKE_RGB15_INIT (0x16, 0x0D, 0x00), 0x00);
		case SYREEN_SHIP: // Slightly-orange red
			return (Color) BUILD_COLOR (MAKE_RGB15_INIT (0x15, 0x07, 0x03), 0x00);
		case BLACK_URQUAN_SHIP: // Dark grey
			return (Color) BUILD_COLOR (MAKE_RGB15_INIT (0x06, 0x06, 0x06), 0x00);
		case ANDROSYNTH_SHIP: // Violet
			return (Color) BUILD_COLOR (MAKE_RGB15_INIT (0x09, 0x00, 0x15), 0x00);
		case CHENJESU_SHIP: // Cyan
			return (Color) BUILD_COLOR (MAKE_RGB15_INIT (0x00, 0x15, 0x1C), 0x00);
		case MMRNMHRM_SHIP: // Silver
			return (Color) BUILD_COLOR (MAKE_RGB15_INIT (0x10, 0x10, 0x10), 0x00);
		case YEHAT_REBEL_SHIP: // Lavender
			return (Color) BUILD_COLOR (MAKE_RGB15_INIT (0x19, 0x10, 0x1F), 0x00);
		default: // Hot pink (just a fail state but also reserved)
			return (Color) BUILD_COLOR (MAKE_RGB15_INIT (0x1C, 0x00, 0x0C), 0x00);
	}
	// Slylandro lightish red (pale pink for gas giant creatures)
	return (Color) BUILD_COLOR (MAKE_RGB15_INIT (0x1F, 0x15, 0x19), 0x00);
#if 0
	// A way to choose colors entirely "fairly", although colors don't really map
	// in such an even distribution.
		BYTE i, j, k;
		for (i = 0; i < 3; i++) for (j = 0; j < 3; j++) for (k = 0; k < 3; k++)
			race_colors[i * 9 + j * 3 + k] = (Color) BUILD_COLOR (MAKE_RGB15_INIT (14 * i + 1, 14 * j + 1, 14 * k + 1), 0x00);
#endif
}

static void
DrawStarMap (COUNT race_update, RECT *pClipRect)
{
#define GRID_DELTA 500
	SIZE i;
	COUNT which_space;
	// long diameter;
	RECT r, old_r;
	POINT oldOrigin = {0, 0};
	STAMP s;
	FRAME star_frame;
	STAR_DESC *SDPtr;
	BOOLEAN draw_cursor;

	if (pClipRect == (RECT*)-1)
	{
		pClipRect = 0;
		draw_cursor = FALSE;
	}
	else
	{
		draw_cursor = TRUE;
	}

	SetContext (SpaceContext);
	if (pClipRect)
	{
		GetContextClipRect (&old_r);
		pClipRect->corner.x += old_r.corner.x;
		pClipRect->corner.y += old_r.corner.y;
		SetContextClipRect (pClipRect);
		pClipRect->corner.x -= old_r.corner.x;
		pClipRect->corner.y -= old_r.corner.y;
		// Offset the origin so that we draw the correct gfx in the
		// cliprect
		oldOrigin = SetContextOrigin (MAKE_POINT (-pClipRect->corner.x,
				-pClipRect->corner.y));
	}

	if (transition_pending)
	{
		SetTransitionSource (NULL);
	}
	BatchGraphics ();
	
	which_space = GET_GAME_STATE (ARILOU_SPACE_SIDE);

	if (which_space <= 1)
	{
		SDPtr = &star_array[0];
		if (starmapCleanMode)
			SetContextForeGroundColor (zoomLevel >= 1
					? BUILD_COLOR_RGBA (0x10, 0x22, 0x44, 0xFF)
					: BUILD_COLOR_RGBA (0x0A, 0x16, 0x2E, 0xFF));
		else
			SetContextForeGroundColor (
					BUILD_COLOR (MAKE_RGB15 (0x00, 0x00, 0x07), 0x57));
		SetContextBackGroundColor (BLACK_COLOR);
	}
	else if (PD5_HAS (PD5_IN_UNDERSPACE))
	{
		SDPtr = &underspace_array[0];
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x5A, 0x16, 0x48, 0xFF));
		SetContextBackGroundColor (BUILD_COLOR_RGBA (0x1C, 0x04, 0x16, 0xFF));
	}
	else
	{
		SDPtr = &star_array[NUM_SOLAR_SYSTEMS + 1];
		SetContextForeGroundColor (
				BUILD_COLOR (MAKE_RGB15 (0x00, 0x0B, 0x00), 0x6D));
		SetContextBackGroundColor (
				BUILD_COLOR (MAKE_RGB15 (0x00, 0x08, 0x00), 0x6E));
	}
	ClearDrawable ();

	if (which_starmap != CONSTELLATION_MAP
			&& (race_update == 0 && which_space < 2)
			&& !(optInfiniteFuel || GLOBAL_SIS (FuelOnBoard) == 0))
	{	// Draw the fuel range circle
		DrawFuelCircle (FALSE);
	}

	{	// Horizontal lines (Clean mode uses decluttered 1000-unit major grid at 1x zoom)
		SIZE gridStep = (which_space <= 1 && starmapCleanMode && zoomLevel == 0)
				? (GRID_DELTA * 2) : GRID_DELTA;

		r.corner.x = UNIVERSE_TO_DISPX (0);
		r.extent.width = (SIS_SCREEN_WIDTH << zoomLevel)
				- (RES_SCALE (1) << zoomLevel);
		r.extent.height = RES_SCALE (1);

		for (i = MAX_Y_UNIVERSE; i >= 0; i -= gridStep)
		{
			r.corner.y = UNIVERSE_TO_DISPY (i);
			DrawFilledRectangle (&r);
		}

		r.corner.y = UNIVERSE_TO_DISPY (0);
		DrawFilledRectangle (&r);

		// Vertical lines
		r.corner.y = UNIVERSE_TO_DISPY (MAX_Y_UNIVERSE) + RES_SCALE (1);
		r.extent.width = RES_SCALE (1);
		r.extent.height = (SIS_SCREEN_HEIGHT << zoomLevel) - RES_SCALE (1);

		for (i = 0; i < MAX_Y_UNIVERSE; i += gridStep)
		{
			r.corner.x = UNIVERSE_TO_DISPX (i);
			DrawFilledRectangle (&r);
		}

		// Edge rounding error compensation
		// so the bar wouldn't leak over the edge
		r.corner.x = UNIVERSE_TO_DISPX (MAX_X_UNIVERSE);
		r.corner.y = UNIVERSE_TO_DISPY (MAX_Y_UNIVERSE);
		r.extent.height = (SIS_SCREEN_HEIGHT << zoomLevel) + RES_SCALE (1);
		if (r.extent.height - RES_SCALE (1)
				> (-(UNIVERSE_TO_DISPY (MAX_Y_UNIVERSE)
					- UNIVERSE_TO_DISPY (0))))
		{
			r.extent.height -= RES_SCALE (1);
		}
		DrawFilledRectangle (&r);
	}

	if (which_starmap != CONSTELLATION_MAP
		&& (race_update == 0 && which_space < 2)
		&& !(optInfiniteFuel || GLOBAL_SIS (FuelOnBoard) == 0)
		&& (optFuelRange == 1 || optFuelRange == 3 || PD8_GetAstrolabeLevel () >= 1)
		&& (GLOBAL (autopilot.x) != ~0 && GLOBAL (autopilot.y) != ~0))
	{	// Draw the autopilot fuel range circle (on top of the grid)
		DrawFuelCircle (TRUE);
	}

	/* Pale Drift 0.22: Active Long-Range Scanner Perimeter Ring (120 / 180 / 240 ly) */
	if (which_starmap == NORMAL_STARMAP
			&& race_update == 0
			&& which_space <= 1
			&& !PD5_HAS (PD5_IN_UNDERSPACE))
	{
		DRECT scanRect;
		POINT shipPt;
		Color oldCol;
		int astrolabeLvl = PD8_GetAstrolabeLevel ();
		int lrsRange = PD12_GetScannerRange ();
		if (!inHQSpace () && CurStarDescPtr)
			shipPt = CurStarDescPtr->star_pt;
		else
		{
			shipPt.x = LOGX_TO_UNIVERSE (GLOBAL_SIS (log_x));
			shipPt.y = LOGY_TO_UNIVERSE (GLOBAL_SIS (log_y));
		}
		GetFuelRect (&scanRect, lrsRange << 1, shipPt);
		oldCol = SetContextForeGroundColor (astrolabeLvl >= 2
				? BUILD_COLOR_RGBA (0x28, 0xA8, 0xBE, 0xFF)
				: (astrolabeLvl == 1
					? BUILD_COLOR_RGBA (0x1D, 0x76, 0x90, 0xFF)
					: BUILD_COLOR_RGBA (0x16, 0x52, 0x6A, 0xFF)));
		DrawOval (&scanRect, 0, IS_HD);
		SetContextForeGroundColor (oldCol);
	}

	star_frame = SetRelFrameIndex (StarMapFrame, 2);
	if (which_space <= 1 && which_starmap != CONSTELLATION_MAP)
	{
		COUNT index;
		COUNT race_index = (race_update & 0x1F) - 1;
		HFLEETINFO hStarShip, hNextShip;
		NAMEPLATE nameplate[26];
		BYTE currMax = 0;

		for (index = 0,
				hStarShip = GetHeadLink (&GLOBAL (avail_race_q));
				hStarShip != 0; ++index, hStarShip = hNextShip)
		{
			FLEET_INFO *FleetPtr;

			FleetPtr = LockFleetInfo (&GLOBAL (avail_race_q), hStarShip);
			hNextShip = _GetSuccLink (FleetPtr);

			if ((FleetPtr->known_strength && which_starmap != WAR_ERA_STARMAP) ||
				(which_starmap == WAR_ERA_STARMAP && WarEraStrength (FleetPtr->SpeciesID)
				&& index < NUM_BUILDABLE_SHIPS))
			{
				RECT repair_r;

				if (which_starmap == WAR_ERA_STARMAP)
					GetWarEraSphereRect (FleetPtr, &r, &repair_r);
				else
					GetSphereRect (FleetPtr, &r, &repair_r);


				if (r.corner.x < SIS_SCREEN_WIDTH
						&& r.corner.y < SIS_SCREEN_HEIGHT
						&& r.corner.x + r.extent.width > 0
						&& r.corner.y + r.extent.height > 0
						&& (pClipRect == 0
							|| (repair_r.corner.x < pClipRect->corner.x
							+ pClipRect->extent.width
							&& repair_r.corner.y < pClipRect->corner.y
							+ pClipRect->extent.height
							&& repair_r.corner.x + repair_r.extent.width
							> pClipRect->corner.x
							&& repair_r.corner.y + repair_r.extent.height
							> pClipRect->corner.y)))
				{
					Color c;
					TEXT t;
					STRING locString;
					UNICODE *yehat_rebels = "+Yehat+";

					c = RaceColor (index);
					if (index == race_index)
						SetContextForeGroundColor (WHITE_COLOR);
					else
						SetContextForeGroundColor (c);

					{
						DRECT dr = RECT_TO_DRECT (r);
						DrawOval (&dr, 0, IS_HD);
					}

					if (isPC (optWhichFonts))
						SetContextFont (TinyFont);
					else
						SetContextFont (TinyFontBold);

					t.baseline.x = r.corner.x + (r.extent.width >> 1);
					t.baseline.y = r.corner.y + (r.extent.height >> 1)
							- RES_SCALE (1);
					t.align = ALIGN_CENTER;

					// For drawing War-Era starmap.
					if (which_starmap == WAR_ERA_STARMAP)
					{
						switch (index)
						{
							case PKUNK_SHIP:
							case THRADDASH_SHIP:
							case DRUUGE_SHIP:
								t.pStr = GAME_STRING (STAR_STRING_BASE + 132);
								t.CharCount = (COUNT)strlen (t.pStr);
								break;
							case ANDROSYNTH_SHIP:
								locString = SetAbsStringTableIndex(
												FleetPtr->race_strings, 0);
								t.pStr = (UNICODE *)GetStringAddress (locString);
								t.CharCount = GetStringLength (locString);
								break;
							default:
								locString = SetAbsStringTableIndex (
												FleetPtr->race_strings, 1);
								t.CharCount = GetStringLength (locString);
								t.pStr = (UNICODE *)GetStringAddress (locString);
								break;
						}						
					}
					else if (index == YEHAT_REBEL_SHIP && optSphereColors == 1)
					{
						t.CharCount = 7;
						t.pStr = yehat_rebels;
					}
					else
					{
						locString = SetAbsStringTableIndex (
										FleetPtr->race_strings, 1);
						t.CharCount = GetStringLength (locString);
						t.pStr = (UNICODE *)GetStringAddress (locString);
					}

					TextRect (&t, &r, NULL);

					if (index == race_index && 
							race_update & IGNORE_MOVING_SOI)
					{
						AdjustTextRect (&r, &t);
						DrawRaceName (&t, &c);
					}
					else
					{
						nameplate[currMax].rect = r;
						nameplate[currMax].text = t;
						nameplate[currMax].index = index;
						currMax++;
					}
				}
			}
			else if (index == race_index &&
						race_update & (PRE_DEATH_SOI | DEATH_SOI))
			{// Kruzen: SoI is dead, but we need to fade nameplate 
				TEXT t;
				STRING locString;
				RECT repair_r;

				locString = SetAbsStringTableIndex (FleetPtr->race_strings, 1);
				t.CharCount = GetStringLength (locString);
				t.pStr = (UNICODE *)GetStringAddress (locString);

				GetSphereRect (FleetPtr, &r, &repair_r);

				t.baseline.x = r.corner.x + (r.extent.width >> 1);
				t.baseline.y = r.corner.y + (r.extent.height >> 1)
						- RES_SCALE (1);
				t.align = ALIGN_CENTER;

				TextRect (&t, &r, NULL);

				nameplate[currMax].rect = r;
				nameplate[currMax].text = t;
				nameplate[currMax].index = race_update - 1;
				currMax++;
			}
			UnlockFleetInfo (&GLOBAL (avail_race_q), hStarShip);
		}

		if (currMax > 0)
		{
			BYTE j, k;
			BOOLEAN swapped;
			COORD offs;
			TEXT t;
			Color c;
			BYTE mid = currMax;

			for (j = 0; j < currMax - 1; j++)
			{// Sort nameplates by Y-axis from top to bottom
				swapped = FALSE;
				for (k = 0; k < currMax - j - 1; k++)
				{
					if (nameplate[k].rect.corner.y > nameplate[k + 1].rect.corner.y)
					{
						SwapPlates (&nameplate[k], &nameplate[k + 1]);
						swapped = TRUE;
					}
				}
				// If no two elements were swapped by inner loop,
				// then break
				if (swapped == FALSE)
					break;
			}

			for (j = 0; j < currMax; j++, mid--)
			{
				if (nameplate[j].index & PRE_DEATH_SOI)
					c = WHITE_COLOR;
				else if (nameplate[j].index & DEATH_SOI)
					c = BUILD_SHADE_RGBA (0x80);
				else
					c = RaceColor (nameplate[j].index & 0x1F);
				r = nameplate[j].rect;
				t = nameplate[j].text;
				
				AdjustTextRect (&r, &t);

				r.corner.y += RES_SCALE (1);
				r.extent.height -= RES_SCALE (2);

				if (r.corner.y > (SIS_SCREEN_HEIGHT >> 1))
					break;

				for (k = 0; k < j; k++)
				{
					if ((offs = CheckTextsIntersect (&r, &nameplate[k].rect)) != 0)
					{
						r.corner.y += offs;
						t.baseline.y += offs;
					}
				}
				nameplate[j].rect = r;

				DrawRaceName (&t, &c);
			}

			for (j = 1; j <= mid; j++)
			{
				if (nameplate[currMax - j].index & PRE_DEATH_SOI)
					c = WHITE_COLOR;
				else if (nameplate[currMax - j].index & DEATH_SOI)
					c = BUILD_SHADE_RGBA (0x80);
				else
					c = RaceColor (nameplate[currMax - j].index & 0x1F);
				r = nameplate[currMax - j].rect;
				t = nameplate[currMax - j].text;

				AdjustTextRect (&r, &t);

				r.corner.y += RES_SCALE(1);
				r.extent.height -= RES_SCALE(2);

				for (k = 1; k < j; k++)
				{
					if ((offs = CheckTextsIntersect (&r, &nameplate[currMax - k].rect)) != 0)
					{
						r.corner.y -= offs;
						t.baseline.y -= offs;
					}
				}
				nameplate[currMax - j].rect = r;

				DrawRaceName (&t, &c);
			}
		}
	}

	// Kruzen: This draws the constellation lines on the constellation
	// starmap.
	if (which_space <= 1 && which_starmap == CONSTELLATION_MAP)
	{
// Debug toy, it prints out a color map
#ifdef DEBUG_COLOR_PALETTE
		int i; int j; int k;
		for (i = 0; i < 32; i++) for (j = 0; j < 32; j++) for (k = 0; k < 32; k++)
		{
			TEXT t;
			UNICODE pStr[7];
			pStr[0] = (i / 16 ? '1' : '0');
			pStr[1] = (i % 16 > 9 ? i % 16 - 10 + 'A' : i % 16 + '0');
			pStr[2] = (j / 16 ? '1' : '0');
			pStr[3] = (j % 16 > 9 ? j % 16 - 10 + 'A' : j % 16 + '0');
			pStr[4] = (k / 16 ? '1' : '0');
			pStr[5] = (k % 16 > 9 ? k % 16 - 10 + 'A' : k % 16 + '0');
			pStr[6] = '\0';
			SetContextFont (TinyFontBold);
			SetContextForeGroundColor (BUILD_COLOR (MAKE_RGB15 (i, j, k), 0x00));
			t.baseline.x = UNIVERSE_TO_DISPX (300 * j + (k / 16 ? 150 : 0));
			t.baseline.y = UNIVERSE_TO_DISPY (300 * i + k % 16 * 300 / 16) + 3;
			t.align = ALIGN_CENTER;
			t.pStr = pStr;
			t.CharCount = 10;
			font_DrawText (&t);
		}
#else
		Color oldColor;
		POINT *CNPtr;
		LINE l;
		BYTE c = 0x3F + IF_HD (0x11);
		CNPtr = &constel_array[0];

		oldColor = SetContextForeGroundColor (
				BUILD_COLOR_RGBA (c, c, c, 0xFF));

		while (CNPtr->x < MAX_X_UNIVERSE && CNPtr->y < MAX_Y_UNIVERSE)
		{// Have to add 2 because of HD nature (can't get exact middle of 4x4)
			l.first.x = UNIVERSE_TO_DISPX (CNPtr->x) + IF_HD (2);
			l.first.y = UNIVERSE_TO_DISPY (CNPtr->y) + IF_HD (2);
			CNPtr++;
			l.second.x = UNIVERSE_TO_DISPX (CNPtr->x) + IF_HD (2);
			l.second.y = UNIVERSE_TO_DISPY (CNPtr->y) + IF_HD (2);
			CNPtr++;
			DrawLine (&l, 1);
		}
	 	SetContextForeGroundColor (oldColor);
#endif
	}

	// This draws markers over known alien Homeworlds
	// and labels the quasispace portal locations in hyperspace.
	if (which_space <= 1 && which_starmap == HOMEWORLDS_MAP)
	{
		COUNT i;

		for (i = 0; i < (NUM_SOLAR_SYSTEMS + 1); ++i)
		{
			BYTE Index = star_array[i].Index;
			if (isHomeworld (Index))
				DrawMarker (star_array[i].star_pt, TRUE);
		}
		for (i = 0; i < NUM_HYPER_VORTICES; ++i)
		{
			if (!(GET_GAME_STATE (KNOW_QS_PORTAL) & (1 << i)))
				continue;
			TEXT t;
			UNICODE pStr[2];
			pStr[0] = 'A' + i;
			pStr[1] = 0;
			SetContextFont (TinyFontBold);
			// "Quasispace Green"
			SetContextForeGroundColor (BUILD_COLOR (MAKE_RGB15 (0x00, 0x1A, 0x00), 0x2F));
			t.baseline.x = UNIVERSE_TO_DISPX (portal_map[i].star_pt.x);
			t.baseline.y = UNIVERSE_TO_DISPY (portal_map[i].star_pt.y) + 3;
			t.align = ALIGN_CENTER;
			t.pStr = pStr;
			t.CharCount = 2;
			font_DrawText (&t);
		}
	}

	// This draws markers over the Rainbow, Diamond & Black Wonder worlds
	if (which_space <= 1 && which_starmap == RAINBOW_MAP)
	{
		UWORD rainbow_mask;
		int dCount = PD9_GetDiamondFoundCount ();
		int bCount = PD9_GetBlackFoundCount ();

		rainbow_mask = MAKE_WORD (
			GET_GAME_STATE (RAINBOW_WORLD0),
			GET_GAME_STATE (RAINBOW_WORLD1));

		if (rainbow_mask == 0 && dCount == 0 && bCount == 0)
			which_starmap = NORMAL_STARMAP;
		else
		{
			COUNT i;
			for (i = RAINBOW0_DEFINED; i <= RAINBOW9_DEFINED; i++)
				if (rainbow_mask & (1 << (i - RAINBOW0_DEFINED)))
					DrawMarker (plot_map[i].star_pt, TRUE);
			for (i = 0; i < PD9_NUM_DIAMOND_WORLDS; i++)
				if (PD9_IsDiamondFound ((int)i) && PD9_GetDiamondStar ((int)i))
					DrawMarker (PD9_GetDiamondStar ((int)i)->star_pt, TRUE);
			for (i = 0; i < PD9_NUM_BLACK_WORLDS; i++)
				if (PD9_IsBlackFound ((int)i) && PD9_GetBlackStar ((int)i))
					DrawMarker (PD9_GetBlackStar ((int)i)->star_pt, 2);
		}
	}

	do
	{	// Draws all the stars
		BYTE star_type;
		static COUNT i = 0;
		
		i = i >= NUM_SOLAR_SYSTEMS ? 0 : i;

		star_type = SDPtr->Type;

		s.origin.x = UNIVERSE_TO_DISPX (SDPtr->star_pt.x);
		s.origin.y = UNIVERSE_TO_DISPY (SDPtr->star_pt.y);
		if (which_space <= 1)
		{
			BOOLEAN dimmedBySilence = (which_starmap == NORMAL_STARMAP
					&& PD5_IsStarDimmedBySilence (SDPtr));

			if (which_starmap == NORMAL_STARMAP
					&& PD15_GetStarLead (SDPtr->star_pt.x, SDPtr->star_pt.y, NULL, NULL))
			{
				POINT lp;
				DrawMarker (SDPtr->star_pt, 2);
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF));
				lp.x = s.origin.x; lp.y = s.origin.y - RES_SCALE (4); DrawPoint (&lp);
				lp.y = s.origin.y + RES_SCALE (4); DrawPoint (&lp);
				lp.x = s.origin.x - RES_SCALE (4); lp.y = s.origin.y; DrawPoint (&lp);
				lp.x = s.origin.x + RES_SCALE (4); DrawPoint (&lp);
			}
			else if (which_starmap == NORMAL_STARMAP
					&& isStarMarked (i, "PLYR_MARKER"))
			{	// This draws markers over tagged star systems
				DrawMarker (SDPtr->star_pt, 2);
			}

			/* Pale Drift 9.0 / 11.2: Wonder overlays & Precursor Astrolabe beacons */
			if (which_starmap == NORMAL_STARMAP)
			{
				int astrolabeLvl = PD8_GetAstrolabeLevel ();
				int dSlot = PD9_GetDiamondStarSlot (SDPtr);
				int bSlot = PD9_GetBlackStarSlot (SDPtr);
				int hKind = PD9_WONDER_NONE;
				BOOLEAN hinted = PD9_IsStarHinted (SDPtr, &hKind);
				BOOLEAN astDetected = FALSE;
				if (astrolabeLvl >= 2 && !hinted)
				{
					POINT shipPt;
					if (!inHQSpace () && CurStarDescPtr)
						shipPt = CurStarDescPtr->star_pt;
					else
					{
						shipPt.x = LOGX_TO_UNIVERSE (GLOBAL_SIS (log_x));
						shipPt.y = LOGY_TO_UNIVERSE (GLOBAL_SIS (log_y));
					}
					astDetected = PD9_IsStarDetectedByAstrolabe (SDPtr, shipPt, &hKind);
				}

				if (dSlot >= 0 && PD9_IsDiamondFound (dSlot))
				{
					POINT dp;
					SetContextForeGroundColor (BUILD_COLOR_RGBA (0xA8, 0xF8, 0xFF, 0xFF));
					dp.x = s.origin.x; dp.y = s.origin.y - RES_SCALE (3); DrawPoint (&dp);
					dp.y = s.origin.y + RES_SCALE (3); DrawPoint (&dp);
					dp.x = s.origin.x - RES_SCALE (3); dp.y = s.origin.y; DrawPoint (&dp);
					dp.x = s.origin.x + RES_SCALE (3); DrawPoint (&dp);
				}
				else if (bSlot >= 0 && PD9_IsBlackFound (bSlot))
				{
					POINT bp;
					SetContextForeGroundColor (BUILD_COLOR_RGBA (0xF8, 0xC6, 0x58, 0xFF));
					bp.x = s.origin.x - RES_SCALE (3); bp.y = s.origin.y - RES_SCALE (2); DrawPoint (&bp);
					bp.x = s.origin.x + RES_SCALE (3); DrawPoint (&bp);
					bp.y = s.origin.y + RES_SCALE (2); DrawPoint (&bp);
					bp.x = s.origin.x - RES_SCALE (3); DrawPoint (&bp);
				}
				else if (isStarMarked ((int)(SDPtr - star_array), "VISITED")
						&& SDPtr->Index >= RAINBOW0_DEFINED
						&& SDPtr->Index <= RAINBOW9_DEFINED)
				{
					POINT rp;
					SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFF, 0x86, 0xD8, 0xFF));
					rp.x = s.origin.x - RES_SCALE (3); rp.y = s.origin.y - RES_SCALE (3); DrawPoint (&rp);
					rp.x = s.origin.x + RES_SCALE (3); rp.y = s.origin.y + RES_SCALE (3); DrawPoint (&rp);
					SetContextForeGroundColor (BUILD_COLOR_RGBA (0x78, 0xFF, 0xB8, 0xFF));
					rp.x = s.origin.x + RES_SCALE (3); rp.y = s.origin.y - RES_SCALE (3); DrawPoint (&rp);
					rp.x = s.origin.x - RES_SCALE (3); rp.y = s.origin.y + RES_SCALE (3); DrawPoint (&rp);
				}
				else if ((hinted || astDetected) && hKind != PD9_WONDER_NONE)
				{
					/* Unvisited anomaly ping: unified amber diamond until visited & classified */
					POINT ap;
					SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFB, 0xBF, 0x24, 0xFF));
					ap.x = s.origin.x; ap.y = s.origin.y - RES_SCALE (3); DrawPoint (&ap);
					ap.y = s.origin.y + RES_SCALE (3); DrawPoint (&ap);
					ap.x = s.origin.x - RES_SCALE (3); ap.y = s.origin.y; DrawPoint (&ap);
					ap.x = s.origin.x + RES_SCALE (3); DrawPoint (&ap);
				}
				else if (astrolabeLvl >= 1
						&& STAR_TYPE (star_type) == SUPER_GIANT_STAR
						&& !dimmedBySilence)
				{
					/* Astrolabe Mk I+: Subtle gold trade-beacon ticks on Supergiant stars */
					POINT gp;
					SetContextForeGroundColor (BUILD_COLOR_RGBA (0xF0, 0xC8, 0x4A, 0xFF));
					gp.x = s.origin.x - RES_SCALE (3); gp.y = s.origin.y - RES_SCALE (3); DrawPoint (&gp);
					gp.x = s.origin.x + RES_SCALE (3); DrawPoint (&gp);
					gp.y = s.origin.y + RES_SCALE (3); DrawPoint (&gp);
					gp.x = s.origin.x - RES_SCALE (3); DrawPoint (&gp);
				}
			}

			if (dimmedBySilence)
			{
				/* Pale Drift 7.0 / v0.26: starlight dimming into grey-violet static
				 * (plus an unmistakable violet stillness ring around hushed Cunning!) */
				POINT sp;
				s.frame = SetRelFrameIndex (star_frame,
						DWARF_STAR * NUM_STAR_COLORS + WHITE_BODY);
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0x88, 0x7A, 0xA8, 0xFF));
				sp.x = s.origin.x - RES_SCALE (2);
				sp.y = s.origin.y;
				DrawPoint (&sp);
				sp.x = s.origin.x + RES_SCALE (2);
				DrawPoint (&sp);
				sp.x = s.origin.x;
				sp.y = s.origin.y - RES_SCALE (2);
				DrawPoint (&sp);
				sp.y = s.origin.y + RES_SCALE (2);
				DrawPoint (&sp);
				if (PD14_IsHushedHomeworld (SDPtr))
				{
					DRECT hr;
					hr.corner.x = s.origin.x - RES_SCALE (5);
					hr.corner.y = s.origin.y - RES_SCALE (5);
					hr.extent.width = RES_SCALE (10);
					hr.extent.height = RES_SCALE (10);
					SetContextForeGroundColor (BUILD_COLOR_RGBA (0xC0, 0x84, 0xFC, 0xFF));
					DrawOval (&hr, 0, IS_HD);
				}
			}
			else if (optShowVisitedStars && isStarMarked (i, "VISITED")
					&& which_starmap == NORMAL_STARMAP
					&& SDPtr->Index != SOL_DEFINED)
			{
				s.frame = SetRelFrameIndex (visitedStarsFrame,
						STAR_TYPE (star_type)
						* NUM_STAR_COLORS
						+ STAR_COLOR (star_type));
			}
			else
			{
				s.frame = SetRelFrameIndex (star_frame,
						STAR_TYPE (star_type)
						* NUM_STAR_COLORS
						+ STAR_COLOR (star_type));
			}

			++i;
		}
		else if (PD5_HAS (PD5_IN_UNDERSPACE))
		{
			BYTE nid = SDPtr->Index;
			if (nid == 6)
				s.frame = SetRelFrameIndex (star_frame,
						SUPER_GIANT_STAR * NUM_STAR_COLORS + RED_BODY);
			else if (nid == 0)
				s.frame = SetRelFrameIndex (star_frame,
						GIANT_STAR * NUM_STAR_COLORS + WHITE_BODY);
			else if (nid == 4)
				s.frame = SetRelFrameIndex (star_frame,
						GIANT_STAR * NUM_STAR_COLORS + ORANGE_BODY);
			else if (nid == 5)
				s.frame = SetRelFrameIndex (star_frame,
						GIANT_STAR * NUM_STAR_COLORS + BLUE_BODY);
			else if (nid == 7)
				s.frame = SetRelFrameIndex (star_frame,
						GIANT_STAR * NUM_STAR_COLORS + YELLOW_BODY);
			else if (nid == 8)
				s.frame = SetRelFrameIndex (star_frame,
						GIANT_STAR * NUM_STAR_COLORS + BLUE_BODY);
			else if (nid == 9)
				s.frame = SetRelFrameIndex (star_frame,
						GIANT_STAR * NUM_STAR_COLORS + GREEN_BODY);
			else if (nid == 10)
				s.frame = SetRelFrameIndex (star_frame,
						DWARF_STAR * NUM_STAR_COLORS + ORANGE_BODY);
			else
			{
				DWORD bit = (nid == 1) ? PD5_TETHER_ALPHA_BROKEN
						: (nid == 2) ? PD5_TETHER_BETA_BROKEN
						: PD5_TETHER_GAMMA_BROKEN;
				s.frame = SetRelFrameIndex (star_frame,
						(PD5_HAS (bit) ? DWARF_STAR : GIANT_STAR) * NUM_STAR_COLORS
						+ (PD5_HAS (bit) ? WHITE_BODY : RED_BODY));
			}
		}
		else if (SDPtr->star_pt.x == ARILOU_HOME_X
				&& SDPtr->star_pt.y == ARILOU_HOME_Y)
			s.frame = SetRelFrameIndex (star_frame,
					SUPER_GIANT_STAR * NUM_STAR_COLORS + GREEN_BODY);
		else
			s.frame = SetRelFrameIndex (star_frame,
					GIANT_STAR * NUM_STAR_COLORS + GREEN_BODY);
		DrawStamp (&s);

		++SDPtr;
	} while (SDPtr->star_pt.x <= MAX_X_UNIVERSE
			&& SDPtr->star_pt.y <= MAX_Y_UNIVERSE);

	if (GET_GAME_STATE (ARILOU_SPACE) && !PD5_HAS (PD5_IN_UNDERSPACE))
	{
		if (which_space <= 1)
		{
			s.origin.x = UNIVERSE_TO_DISPX (plot_map[ARILOU_DEFINED].star_pt.x);
			s.origin.y = UNIVERSE_TO_DISPY (plot_map[ARILOU_DEFINED].star_pt.y);
		}
		else
		{
			s.origin.x = UNIVERSE_TO_DISPX (QUASI_SPACE_X);
			s.origin.y = UNIVERSE_TO_DISPY (QUASI_SPACE_Y);
		}
		s.frame = SetRelFrameIndex (star_frame,
				GIANT_STAR * NUM_STAR_COLORS + GREEN_BODY);
		DrawStamp (&s);
	}

	if (race_update == 0
			&& GLOBAL (autopilot.x) != ~0
			&& GLOBAL (autopilot.y) != ~0)
	{
		DrawAutoPilot (&GLOBAL (autopilot));
		if (IS_HD)
			DrawMarker (GLOBAL (autopilot), FALSE);
	}

	/* Pale Drift 0.22: Progressive Zoom Detail — de-collided star labels at 2x+ zoom */
	if (race_update == 0 && pClipRect == NULL
			&& which_space <= 1 && !PD5_HAS (PD5_IN_UNDERSPACE)
			&& zoomLevel >= 1)
	{
		RECT placed[28];
		int nPlaced = 0;
		int pass;
		int astrolabeLvl = PD8_GetAstrolabeLevel ();
		POINT shipPt;
		int lrsRange = PD12_GetScannerRange ();
		if (!inHQSpace () && CurStarDescPtr)
			shipPt = CurStarDescPtr->star_pt;
		else
		{
			shipPt.x = LOGX_TO_UNIVERSE (GLOBAL_SIS (log_x));
			shipPt.y = LOGY_TO_UNIVERSE (GLOBAL_SIS (log_y));
		}

		SetContextFont (TinyFont);
		for (pass = 0; pass < (zoomLevel >= 2 ? 2 : 1) && nPlaced < 28; ++pass)
		{
			int si;
			for (si = 0; si < NUM_SOLAR_SYSTEMS && nPlaced < 28; ++si)
			{
				const STAR_DESC *sd = &star_array[si];
				COORD sx = UNIVERSE_TO_DISPX (sd->star_pt.x);
				COORD sy = UNIVERSE_TO_DISPY (sd->star_pt.y);
				BOOLEAN isNotable = FALSE;
				Color lblCol = BUILD_COLOR_RGBA (0xCB, 0xD5, 0xE1, 0xFF);
				UNICODE sname[64] = "";
				RECT tr, bg;
				TEXT t;
				int k;
				BOOLEAN collides = FALSE;

				if (sx < RES_SCALE (4) || sx > SIS_SCREEN_WIDTH - RES_SCALE (18)
						|| sy < RES_SCALE (6) || sy > SIS_SCREEN_HEIGHT - RES_SCALE (18))
					continue;

				{
					int dSlot = PD9_GetDiamondStarSlot (sd);
					int bSlot = PD9_GetBlackStarSlot (sd);
					int hKind = PD9_WONDER_NONE;
					BOOLEAN dimmed = PD5_IsStarDimmedBySilence (sd);
					BOOLEAN visited = isStarMarked (si, "VISITED");
					BOOLEAN pinned = isStarMarked (si, "PLYR_MARKER");
					BOOLEAN hinted = PD9_IsStarHinted (sd, &hKind);
					BOOLEAN astDet = (astrolabeLvl >= 2 && !hinted)
							? PD9_IsStarDetectedByAstrolabe (sd, shipPt, &hKind) : FALSE;
					long dx = (long)sd->star_pt.x - (long)shipPt.x;
					long dy = (long)sd->star_pt.y - (long)shipPt.y;
					BOOLEAN inLrs = (dx * dx + dy * dy <= (long)lrsRange * (long)lrsRange);

					if (sd->Index == SOL_DEFINED)
					{
						isNotable = TRUE;
						lblCol = BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF);
					}
					else if (dimmed)
					{
						isNotable = TRUE;
						lblCol = BUILD_COLOR_RGBA (0xC0, 0x84, 0xFC, 0xFF);
					}
					else if ((dSlot >= 0 && PD9_IsDiamondFound (dSlot))
							|| ((hinted || astDet) && hKind == PD9_WONDER_DIAMOND))
					{
						isNotable = TRUE;
						lblCol = BUILD_COLOR_RGBA (0x67, 0xE8, 0xF9, 0xFF);
					}
					else if ((bSlot >= 0 && PD9_IsBlackFound (bSlot))
							|| ((hinted || astDet) && hKind == PD9_WONDER_BLACK))
					{
						isNotable = TRUE;
						lblCol = BUILD_COLOR_RGBA (0xE9, 0xD5, 0xFF, 0xFF);
					}
					else if (astDet && hKind == PD9_WONDER_RAINBOW)
					{
						isNotable = TRUE;
						lblCol = BUILD_COLOR_RGBA (0xFB, 0xBF, 0x24, 0xFF);
					}
					else if (pinned)
					{
						isNotable = TRUE;
						lblCol = BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF);
					}
					else if (visited || (astrolabeLvl >= 1 && STAR_TYPE (sd->Type) == SUPER_GIANT_STAR))
					{
						isNotable = TRUE;
						lblCol = visited
								? BUILD_COLOR_RGBA (0x93, 0xC5, 0xFD, 0xFF)
								: BUILD_COLOR_RGBA (0xFD, 0xBA, 0x74, 0xFF);
					}
					else if (zoomLevel >= 2 && inLrs)
					{
						lblCol = BUILD_COLOR_RGBA (0xA5, 0xF3, 0xFC, 0xFF);
					}
				}

				if (pass == 0 && !isNotable)
					continue;
				if (pass == 1 && isNotable)
					continue;

				GetClusterName (sd, sname);
				if (strlen (sname) > 15)
				{
					sname[14] = '.';
					sname[15] = '\0';
				}
				t.baseline.x = sx + RES_SCALE (4);
				t.baseline.y = sy + RES_SCALE (2);
				t.align = ALIGN_LEFT;
				t.pStr = sname;
				t.CharCount = (COUNT)~0;
				TextRect (&t, &tr, NULL);
				if (tr.corner.x + tr.extent.width > SIS_SCREEN_WIDTH - RES_SCALE (2))
					continue;

				bg.corner.x = tr.corner.x - RES_SCALE (1);
				bg.corner.y = tr.corner.y - RES_SCALE (1);
				bg.extent.width = tr.extent.width + RES_SCALE (3);
				bg.extent.height = tr.extent.height + RES_SCALE (2);

				for (k = 0; k < nPlaced; ++k)
				{
					if (!(bg.corner.x + bg.extent.width <= placed[k].corner.x
							|| placed[k].corner.x + placed[k].extent.width <= bg.corner.x
							|| bg.corner.y + bg.extent.height <= placed[k].corner.y
							|| placed[k].corner.y + placed[k].extent.height <= bg.corner.y))
					{
						collides = TRUE;
						break;
					}
				}
				if (collides)
					continue;

				placed[nPlaced++] = bg;
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0x04, 0x09, 0x16, 0xFF));
				DrawFilledRectangle (&bg);
				SetContextForeGroundColor (lblCol);
				font_DrawText (&t);
			}
		}
	}

	/* Pale Drift v0.27: Plain-English Bottom StarMap Bar (no cryptic abbreviations!) */
	if (race_update == 0 && which_space <= 1 && !PD5_HAS (PD5_IN_UNDERSPACE))
	{
		RECT bar, sep;
		TEXT bt;
		char leftBuf[48];
		int zoomMult = 1 << zoomLevel;
		int leadCount = PD15_GetStarLeadCount ();

		bar.corner.x = 0;
		bar.corner.y = SIS_SCREEN_HEIGHT - RES_SCALE (11);
		bar.extent.width = SIS_SCREEN_WIDTH;
		bar.extent.height = RES_SCALE (11);
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x05, 0x0B, 0x1A, 0xFF));
		DrawFilledRectangle (&bar);

		sep.corner.x = 0;
		sep.corner.y = bar.corner.y;
		sep.extent.width = SIS_SCREEN_WIDTH;
		sep.extent.height = RES_SCALE (1);
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x1E, 0x48, 0x6E, 0xFF));
		DrawFilledRectangle (&sep);

		SetContextFont (TinyFont);
		if (which_starmap == CONSTELLATION_MAP)
			snprintf (leftBuf, sizeof leftBuf, "ZOOM %dx  CONSTELLATIONS", zoomMult);
		else if (which_starmap == HOMEWORLDS_MAP)
			snprintf (leftBuf, sizeof leftBuf, "ZOOM %dx  HOMEWORLDS", zoomMult);
		else if (which_starmap == RAINBOW_MAP)
			snprintf (leftBuf, sizeof leftBuf, "ZOOM %dx  WONDERS", zoomMult);
		else if (leadCount > 0)
			snprintf (leftBuf, sizeof leftBuf, "ZOOM %dx  LEADS:%d", zoomMult, leadCount);
		else if (!starmapCleanMode)
			snprintf (leftBuf, sizeof leftBuf, "ZOOM %dx  GRID", zoomMult);
		else
			snprintf (leftBuf, sizeof leftBuf, "ZOOM %dx  MAP", zoomMult);

		bt.align = ALIGN_LEFT;
		bt.baseline.x = RES_SCALE (4);
		bt.baseline.y = SIS_SCREEN_HEIGHT - RES_SCALE (3);
		bt.pStr = leftBuf;
		bt.CharCount = (COUNT)~0;
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x5E, 0xEA, 0xD4, 0xFF));
		font_DrawText (&bt);

		bt.align = ALIGN_RIGHT;
		bt.baseline.x = SIS_SCREEN_WIDTH - RES_SCALE (4);
		bt.pStr = "L:SCAN B:LEDGER F:LOG ?:HELP";
		bt.CharCount = (COUNT)~0;
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
		font_DrawText (&bt);
	}

	if (transition_pending)
	{
		GetContextClipRect (&r);
		ScreenTransition (optScrTrans, &r);
		transition_pending = FALSE;
	}

	if (pClipRect)
	{
		SetContextClipRect (&old_r);
		SetContextOrigin (oldOrigin);
	}

	if (race_update == 0 && draw_cursor)
	{
		GetContextClipRect (&r);
		LoadIntoExtraScreen (&r);
		DrawCursor (UNIVERSE_TO_DISPX (cursorLoc.x),
				UNIVERSE_TO_DISPY (cursorLoc.y));
		flashCurrentLocation (NULL, TRUE);
	}

	UnbatchGraphics ();
}

static void
EraseCursor (COORD curs_x, COORD curs_y)
{
	RECT r;

	GetFrameRect (StarMapFrame, &r);

	if ((r.corner.x += curs_x) < 0)
	{
		r.extent.width += r.corner.x;
		r.corner.x = 0;
	}
	else if (r.corner.x + r.extent.width >= SIS_SCREEN_WIDTH)
		r.extent.width = SIS_SCREEN_WIDTH - r.corner.x;
	if ((r.corner.y += curs_y) < 0)
	{
		r.extent.height += r.corner.y;
		r.corner.y = 0;
	}
	else if (r.corner.y + r.extent.height >= SIS_SCREEN_HEIGHT)
		r.extent.height = SIS_SCREEN_HEIGHT - r.corner.y;

#ifndef OLD
	RepairBackRect (&r);
#else /* NEW */
	r.extent.height += r.corner.y & 1;
	r.corner.y &= ~1;
	DrawStarMap (0, &r);
#endif /* OLD */
}

static void
ZoomStarMap (SIZE dir)
{
#define MAX_ZOOM_SHIFT 4
	if (dir > 0)
	{
		if (zoomLevel < MAX_ZOOM_SHIFT)
		{
			++zoomLevel;
			mapOrigin = cursorLoc;

			DrawStarMap (0, NULL);
			SleepThread (ONE_SECOND / 8);
		}
	}
	else if (dir < 0)
	{
		if (zoomLevel > 0)
		{
			if (zoomLevel > 1)
				mapOrigin = cursorLoc;
			else
			{
				mapOrigin.x = MAX_X_UNIVERSE >> 1;
				mapOrigin.y = MAX_Y_UNIVERSE >> 1;
			}
			--zoomLevel;

			DrawStarMap (0, NULL);
			SleepThread (ONE_SECOND / 8);
		}
	}
	PD12_SyncStarMapState (TRUE);
}

/* ==================== Pale Drift 0.22: In-Game Long-Range Scanner ==================== */

static const char *
PD12_GetSectorName (COORD x, COORD y)
{
	if (y >= 4700) return "Northern Still Zone";
	if (y < 2000 && x < 2800) return "Smiling Reefs";
	if (x >= 5500 && y >= 2400) return "Eastern Chime";
	if (x >= 2900 && x < 5500 && y >= 1700) return "Central Foundry";
	if (x < 2900 && y >= 2000) return "Western Echo";
	return "Lantern Core";
}

static void
PD12_GetSpectralLabel (BYTE starType, char *buf, size_t sz)
{
	static const char *const colors[7] = {
		"BLUE", "GREEN", "ORANGE", "RED", "WHITE", "YELLOW", "CYAN"
	};
	static const char *const sizes[3] = {
		"DWARF", "GIANT", "SUPERGIANT"
	};
	int c = (int)STAR_COLOR (starType);
	int s = (int)STAR_TYPE (starType);
	if (c < 0 || c >= 7) c = 4;
	if (s < 0 || s >= 3) s = 0;
	snprintf (buf, sz, "%s %s", colors[c], sizes[s]);
}

static Color
PD12_GetStarRGB (BYTE starType)
{
	switch (STAR_COLOR (starType))
	{
		case BLUE_BODY:   return BUILD_COLOR_RGBA (0x60, 0xA5, 0xFA, 0xFF);
		case GREEN_BODY:  return BUILD_COLOR_RGBA (0x4A, 0xDE, 0x80, 0xFF);
		case ORANGE_BODY: return BUILD_COLOR_RGBA (0xFB, 0x92, 0x3C, 0xFF);
		case RED_BODY:    return BUILD_COLOR_RGBA (0xF8, 0x71, 0x71, 0xFF);
		case WHITE_BODY:  return BUILD_COLOR_RGBA (0xF8, 0xFA, 0xFC, 0xFF);
		case YELLOW_BODY: return BUILD_COLOR_RGBA (0xFA, 0xCC, 0x15, 0xFF);
		default:          return BUILD_COLOR_RGBA (0x22, 0xD3, 0xEE, 0xFF);
	}
}

static void
PD12_DrawRectOutline (const RECT *box, Color col)
{
	RECT edge;
	SetContextForeGroundColor (col);
	edge.corner = box->corner;
	edge.extent.width = box->extent.width;
	edge.extent.height = RES_SCALE (1);
	DrawFilledRectangle (&edge);
	edge.corner.y = box->corner.y + box->extent.height - RES_SCALE (1);
	DrawFilledRectangle (&edge);
	edge.corner = box->corner;
	edge.extent.width = RES_SCALE (1);
	edge.extent.height = box->extent.height;
	DrawFilledRectangle (&edge);
	edge.corner.x = box->corner.x + box->extent.width - RES_SCALE (1);
	DrawFilledRectangle (&edge);
}

static BOOLEAN
PD12_IsPlotAnomalyStar (const STAR_DESC *sd)
{
	if (!sd || sd->Index == 0)
		return FALSE;
	if (sd->Index == SOL_DEFINED)
		return FALSE;
	if (sd->Index >= MELNORME0_DEFINED && sd->Index <= MELNORME8_DEFINED)
		return FALSE;
	return TRUE;
}

static void
PD12_RenderLongRangeScanner (int starIdx, int clusterPos, int clusterTotal)
{
	const STAR_DESC *sd = &star_array[starIdx];
	POINT shipPt;
	int lrsRange = PD12_GetScannerRange ();
	int astrolabeLvl = PD8_GetAstrolabeLevel ();
	long dx, dy;
	double distUnits;
	BOOLEAN visited = isStarMarked (starIdx, "VISITED");
	BOOLEAN pinned = isStarMarked (starIdx, "PLYR_MARKER");
	BOOLEAN dimmed = PD5_IsStarDimmedBySilence (sd);
	int dSlot = PD9_GetDiamondStarSlot (sd);
	int bSlot = PD9_GetBlackStarSlot (sd);
	int hKind = PD9_WONDER_NONE;
	BOOLEAN hinted = PD9_IsStarHinted (sd, &hKind);
	BOOLEAN astDet = FALSE;
	BOOLEAN inRange;
	BOOLEAN scanned;
	BOOLEAN knownDetails;
	BOOLEAN isRainbowStar = (sd->Index >= RAINBOW0_DEFINED
			&& sd->Index <= RAINBOW9_DEFINED);
	BOOLEAN isPlotAnomaly = PD12_IsPlotAnomalyStar (sd);
	BOOLEAN hasAnomaly = FALSE;
	COUNT oneWayFuel, roundTripFuel, onBoardFuel;
	UNICODE sname[64] = "";
	char lineBuf[96];
	RECT box;
	TEXT t;
	int nPlan = 0;
	int bioWorlds = 0;
	int totalBioSignals = 0;
	char planetNames[MAX_PLANETS][40];
	BYTE planetKinds[MAX_PLANETS]; /* 0=normal,1=gas,2=diamond,3=black,4=rainbow,5=rich,6=anomaly,7=bio */
	COUNT planetBio[MAX_PLANETS];
	COUNT planetMin[MAX_PLANETS];
	BOOLEAN planetAnom[MAX_PLANETS];
	int p;

	if (!inHQSpace () && CurStarDescPtr)
		shipPt = CurStarDescPtr->star_pt;
	else
	{
		shipPt.x = LOGX_TO_UNIVERSE (GLOBAL_SIS (log_x));
		shipPt.y = LOGY_TO_UNIVERSE (GLOBAL_SIS (log_y));
	}

	dx = (long)sd->star_pt.x - (long)shipPt.x;
	dy = (long)sd->star_pt.y - (long)shipPt.y;
	distUnits = sqrt ((double)(dx * dx + dy * dy));
	inRange = (dx * dx + dy * dy <= (long)lrsRange * (long)lrsRange);
	if (astrolabeLvl >= 2 && !hinted)
		astDet = PD9_IsStarDetectedByAstrolabe (sd, shipPt, &hKind);
	scanned = (visited || inRange || sd->Index == SOL_DEFINED);
	knownDetails = (visited || sd->Index == SOL_DEFINED
			|| (dSlot >= 0 && PD9_IsDiamondFound (dSlot))
			|| (bSlot >= 0 && PD9_IsBlackFound (bSlot)));
	hasAnomaly = (dSlot >= 0 || bSlot >= 0 || isRainbowStar || isPlotAnomaly
			|| hinted || astDet);

	oneWayFuel = FuelRequiredTo (sd->star_pt);
	roundTripFuel = oneWayFuel * 2;
	onBoardFuel = (COUNT)GLOBAL_SIS (FuelOnBoard);
	GetClusterName (sd, sname);

	/* Side-effect-free orbital planet + biological/mineral scan when within LRS range or visited */
	if (scanned)
	{
		STAR_DESC *savedStar = CurStarDescPtr;
		SOLARSYS_STATE *savedSolar = pSolarSysState;
		RandomContext *savedRng = SysGenRNG;
		RandomContext *localRng = RandomContext_New ();
		if (localRng)
		{
			SOLARSYS_STATE tmpSys;
			CurStarDescPtr = (STAR_DESC *)sd;
			pSolarSysState = &tmpSys;
			SysGenRNG = localRng;
			RandomContext_SeedRandom (localRng, GetRandomSeedForStar (sd));
			memset (&tmpSys, 0, sizeof tmpSys);
			tmpSys.SunDesc[0].rand_seed = RandomContext_Random (localRng);
			tmpSys.SunDesc[0].data_index = STAR_TYPE (sd->Type);
			FillOrbits (&tmpSys, (BYTE)~0, tmpSys.PlanetDesc, FALSE);

			if (isRainbowStar)
			{
				nPlan = 1;
				strncpy (planetNames[0],
						knownDetails ? "Rainbow World" : "Planetary Anomaly",
						sizeof (planetNames[0]) - 1);
				planetNames[0][sizeof (planetNames[0]) - 1] = '\0';
				planetKinds[0] = knownDetails ? 4 : 6;
				planetBio[0] = 0;
				planetMin[0] = 0;
				planetAnom[0] = TRUE;
			}
			else
			{
				nPlan = (int)tmpSys.SunDesc[0].NumPlanets;
				if (nPlan > MAX_PLANETS) nPlan = MAX_PLANETS;
				for (p = 0; p < nPlan; ++p)
				{
					const char *ptName = "World";
					BYTE kind = 0;
					BYTE pt = tmpSys.PlanetDesc[p].data_index & ~PLANET_SHIELDED;
					COUNT lifeCnt = 0;
					COUNT minCnt = 0;
					BOOLEAN isAnomOrbit = FALSE;

					/* Real side-effect-free planetary bio & mineral analysis */
					if (pt < FIRST_GAS_GIANT)
					{
						DWORD seedVal;
						tmpSys.PlanetDesc[p].pPrevDesc = tmpSys.SunDesc;
						memset (&tmpSys.SysInfo, 0, sizeof tmpSys.SysInfo);
						DoPlanetaryAnalysis (&tmpSys.SysInfo, &tmpSys.PlanetDesc[p]);
						seedVal = RandomContext_GetSeed (localRng);
						tmpSys.SysInfo.PlanetInfo.ScanSeed[BIOLOGICAL_SCAN] = seedVal;
						lifeCnt = GenerateLifeForms (&tmpSys.SysInfo, GENERATE_ALL, NULL);
						seedVal = RandomContext_GetSeed (localRng);
						tmpSys.SysInfo.PlanetInfo.ScanSeed[MINERAL_SCAN] = seedVal;
						minCnt = GenerateMineralDeposits (&tmpSys.SysInfo, GENERATE_ALL, NULL);
					}

					if (p == 0 && dSlot >= 0)
					{
						isAnomOrbit = TRUE;
						ptName = knownDetails ? "Prism-Diamond" : "Planetary Anomaly";
						kind = knownDetails ? 2 : 6;
					}
					else if (p == 0 && bSlot >= 0)
					{
						isAnomOrbit = TRUE;
						ptName = knownDetails ? "Obsidian Black" : "Planetary Anomaly";
						kind = knownDetails ? 3 : 6;
					}
					else
					{
						if ((p == 0 && isPlotAnomaly)
								|| pt == TREASURE_WORLD
								|| pt == RAINBOW_WORLD
								|| PD15_FindFrontierSite (sd->star_pt.x, sd->star_pt.y, p) >= 0)
						{
							isAnomOrbit = TRUE;
							hasAnomaly = TRUE;
						}

						if (pt < FIRST_GAS_GIANT)
						{
							if (isAnomOrbit && !knownDetails)
							{
								ptName = "Planetary Anomaly";
								kind = 6;
							}
							else
							{
								ptName = GAME_STRING (SCAN_STRING_BASE + 4 + pt);
								if (lifeCnt > 0)
									kind = 7;
								else if (pt == WATER_WORLD || pt == EMERALD_WORLD
										|| pt == SAPPHIRE_WORLD || pt == RUBY_WORLD
										|| pt == OPALESCENT_WORLD || pt == PRIMORDIAL_WORLD
										|| pt == TREASURE_WORLD || pt == AURIC_WORLD
										|| minCnt >= 18)
									kind = 5;
							}
						}
						else if (pt < NUMBER_OF_PLANET_TYPES)
						{
							ptName = GAME_STRING (SCAN_STRING_BASE + 4 + 2 + pt);
							kind = 1;
						}
					}

					if (lifeCnt > 0)
					{
						bioWorlds++;
						totalBioSignals += (int)lifeCnt;
					}

					strncpy (planetNames[p], ptName ? ptName : "World",
							sizeof (planetNames[p]) - 1);
					planetNames[p][sizeof (planetNames[p]) - 1] = '\0';
					planetKinds[p] = kind;
					planetBio[p] = lifeCnt;
					planetMin[p] = minCnt;
					planetAnom[p] = isAnomOrbit;
				}
			}
			CurStarDescPtr = savedStar;
			pSolarSysState = savedSolar;
			SysGenRNG = savedRng;
			RandomContext_Delete (localRng);
		}
	}

	SetContext (SpaceContext);
	BatchGraphics ();

	/* Backdrop & Outer Frame */
	box.corner.x = 0; box.corner.y = 0;
	box.extent.width = SIS_SCREEN_WIDTH;
	box.extent.height = SIS_SCREEN_HEIGHT;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x04, 0x08, 0x14, 0xFF));
	DrawFilledRectangle (&box);
	PD12_DrawRectOutline (&box, BUILD_COLOR_RGBA (0x28, 0x82, 0xA8, 0xFF));

	/* Header Box */
	box.corner.x = RES_SCALE (4); box.corner.y = RES_SCALE (4);
	box.extent.width = SIS_SCREEN_WIDTH - RES_SCALE (8);
	box.extent.height = RES_SCALE (25);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x09, 0x13, 0x26, 0xFF));
	DrawFilledRectangle (&box);
	PD12_DrawRectOutline (&box, BUILD_COLOR_RGBA (0x1E, 0x4D, 0x6B, 0xFF));

	SetContextFont (TinyFontBold);
	t.align = ALIGN_LEFT;
	t.baseline.x = RES_SCALE (9);
	t.baseline.y = RES_SCALE (12);
	t.pStr = "LONG-RANGE SCANNER";
	t.CharCount = (COUNT)~0;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x5E, 0xEA, 0xD4, 0xFF));
	font_DrawText (&t);

	SetContextFont (TinyFont);
	snprintf (lineBuf, sizeof lineBuf, "LRS %d LY (%s)",
			lrsRange / 10, astrolabeLvl >= 2 ? "MK II" : (astrolabeLvl == 1 ? "MK I" : "BASE"));
	t.align = ALIGN_RIGHT;
	t.baseline.x = SIS_SCREEN_WIDTH - RES_SCALE (9);
	t.pStr = lineBuf;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFB, 0xBF, 0x24, 0xFF));
	font_DrawText (&t);

	SetContextFont (TinyFontBold);
	snprintf (lineBuf, sizeof lineBuf, "%.20s (%u.%u:%u.%u)",
			sname,
			(unsigned)(sd->star_pt.x / 10), (unsigned)(sd->star_pt.x % 10),
			(unsigned)(sd->star_pt.y / 10), (unsigned)(sd->star_pt.y % 10));
	t.align = ALIGN_LEFT;
	t.baseline.x = RES_SCALE (9);
	t.baseline.y = RES_SCALE (23);
	t.pStr = lineBuf;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0xF8, 0xFA, 0xFC, 0xFF));
	font_DrawText (&t);

	SetContextFont (TinyFont);
	snprintf (lineBuf, sizeof lineBuf, "%d/%d", clusterPos + 1, clusterTotal);
	t.align = ALIGN_RIGHT;
	t.baseline.x = SIS_SCREEN_WIDTH - RES_SCALE (9);
	t.pStr = lineBuf;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
	font_DrawText (&t);

	/* Left Orbital Scope Box */
	box.corner.x = RES_SCALE (4); box.corner.y = RES_SCALE (32);
	box.extent.width = RES_SCALE (90);
	box.extent.height = RES_SCALE (122);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x05, 0x0A, 0x18, 0xFF));
	DrawFilledRectangle (&box);
	PD12_DrawRectOutline (&box, BUILD_COLOR_RGBA (0x1B, 0x41, 0x5C, 0xFF));

	{
		COORD cx = RES_SCALE (49);
		COORD cy = RES_SCALE (84);
		DRECT dr;
		LINE cl;
		int starRad = (STAR_TYPE (sd->Type) == SUPER_GIANT_STAR) ? 6
				: (STAR_TYPE (sd->Type) == GIANT_STAR ? 4 : 3);
		Color starCol = PD12_GetStarRGB (sd->Type);

		/* Crosshair */
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x0F, 0x22, 0x3A, 0xFF));
		cl.first.x = cx - RES_SCALE (37); cl.first.y = cy;
		cl.second.x = cx + RES_SCALE (37); cl.second.y = cy;
		DrawLine (&cl, 1);
		cl.first.x = cx; cl.first.y = cy - RES_SCALE (37);
		cl.second.x = cx; cl.second.y = cy + RES_SCALE (37);
		DrawLine (&cl, 1);

		/* Outer reticle ring */
		dr.corner.x = cx - RES_SCALE (38);
		dr.corner.y = cy - RES_SCALE (38);
		dr.extent.width = RES_SCALE (76);
		dr.extent.height = RES_SCALE (76);
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x15, 0x36, 0x52, 0xFF));
		DrawOval (&dr, 0, IS_HD);

		if (scanned)
		{
			for (p = 0; p < nPlan; ++p)
			{
				int orad = (nPlan == 1) ? 22 : (11 + (p * 24) / (nPlan - 1));
				double ang = ((double)(sd->star_pt.x * 7 + p * 83) * 0.01745329);
				COORD px = cx + RES_SCALE ((int)(cos (ang) * orad));
				COORD py = cy + RES_SCALE ((int)(sin (ang) * orad));
				RECT pbox;
				int prad = (planetKinds[p] == 1 || planetKinds[p] >= 2) ? 2 : 1;
				Color pcol = BUILD_COLOR_RGBA (0xCB, 0xD5, 0xE1, 0xFF);

				dr.corner.x = cx - RES_SCALE (orad);
				dr.corner.y = cy - RES_SCALE (orad);
				dr.extent.width = RES_SCALE (orad * 2);
				dr.extent.height = RES_SCALE (orad * 2);
				if (planetKinds[p] == 6 || (planetAnom[p] && !knownDetails))
					SetContextForeGroundColor (BUILD_COLOR_RGBA (0x7A, 0x5A, 0x1E, 0xFF));
				else if (planetBio[p] > 0)
					SetContextForeGroundColor (BUILD_COLOR_RGBA (0x14, 0x5A, 0x44, 0xFF));
				else if (planetKinds[p] >= 2)
					SetContextForeGroundColor (BUILD_COLOR_RGBA (0x2A, 0x62, 0x7A, 0xFF));
				else
					SetContextForeGroundColor (BUILD_COLOR_RGBA (0x16, 0x2E, 0x48, 0xFF));
				DrawOval (&dr, 0, IS_HD);

				if (planetKinds[p] == 6) pcol = BUILD_COLOR_RGBA (0xFB, 0xBF, 0x24, 0xFF);
				else if (planetKinds[p] == 7) pcol = BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF);
				else if (planetKinds[p] == 2) pcol = BUILD_COLOR_RGBA (0x22, 0xD3, 0xEE, 0xFF);
				else if (planetKinds[p] == 3) pcol = BUILD_COLOR_RGBA (0xC0, 0x84, 0xFC, 0xFF);
				else if (planetKinds[p] == 4) pcol = BUILD_COLOR_RGBA (0xFB, 0xBF, 0x24, 0xFF);
				else if (planetKinds[p] == 5) pcol = BUILD_COLOR_RGBA (0x38, 0xBD, 0xF8, 0xFF);
				else if (planetKinds[p] == 1) pcol = BUILD_COLOR_RGBA (0x60, 0xA5, 0xFA, 0xFF);

				/* Subtle sensor ping halo around bio or anomaly orbits */
				if (planetAnom[p] || planetBio[p] > 0)
				{
					DRECT ping;
					ping.corner.x = px - RES_SCALE (prad + 2);
					ping.corner.y = py - RES_SCALE (prad + 2);
					ping.extent.width = RES_SCALE ((prad + 2) * 2);
					ping.extent.height = RES_SCALE ((prad + 2) * 2);
					SetContextForeGroundColor (planetAnom[p]
							? BUILD_COLOR_RGBA (0xFB, 0xBF, 0x24, 0xFF)
							: BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF));
					DrawOval (&ping, 0, IS_HD);
				}

				pbox.corner.x = px - RES_SCALE (prad);
				pbox.corner.y = py - RES_SCALE (prad);
				pbox.extent.width = RES_SCALE (prad * 2 + 1);
				pbox.extent.height = RES_SCALE (prad * 2 + 1);
				SetContextForeGroundColor (pcol);
				DrawFilledRectangle (&pbox);
			}
		}
		else
		{
			/* Out of range faint pulse rings */
			int rr;
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x1B, 0x2C, 0x45, 0xFF));
			for (rr = 14; rr <= 28; rr += 14)
			{
				dr.corner.x = cx - RES_SCALE (rr);
				dr.corner.y = cy - RES_SCALE (rr);
				dr.extent.width = RES_SCALE (rr * 2);
				dr.extent.height = RES_SCALE (rr * 2);
				DrawOval (&dr, 0, IS_HD);
			}
		}

		/* Central Star Core + Halo (or Black Eclipse Void if dimmed by Stillness!) */
		if (dimmed)
		{
			dr.corner.x = cx - RES_SCALE (starRad + 3);
			dr.corner.y = cy - RES_SCALE (starRad + 3);
			dr.extent.width = RES_SCALE ((starRad + 3) * 2);
			dr.extent.height = RES_SCALE ((starRad + 3) * 2);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xA8, 0x55, 0xF7, 0xFF));
			DrawOval (&dr, 0, IS_HD);

			dr.corner.x = cx - RES_SCALE (starRad + 1);
			dr.corner.y = cy - RES_SCALE (starRad + 1);
			dr.extent.width = RES_SCALE ((starRad + 1) * 2);
			dr.extent.height = RES_SCALE ((starRad + 1) * 2);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x02, 0x02, 0x06, 0xFF));
			DrawFilledOval (&dr);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xD8, 0xB4, 0xFE, 0xFF));
			DrawOval (&dr, 0, IS_HD);
		}
		else
		{
			dr.corner.x = cx - RES_SCALE (starRad + 2);
			dr.corner.y = cy - RES_SCALE (starRad + 2);
			dr.extent.width = RES_SCALE ((starRad + 2) * 2);
			dr.extent.height = RES_SCALE ((starRad + 2) * 2);
			SetContextForeGroundColor (starCol);
			DrawOval (&dr, 0, IS_HD);
			{
				RECT sbox;
				sbox.corner.x = cx - RES_SCALE (starRad - 1);
				sbox.corner.y = cy - RES_SCALE (starRad - 1);
				sbox.extent.width = RES_SCALE ((starRad - 1) * 2 + 1);
				sbox.extent.height = RES_SCALE ((starRad - 1) * 2 + 1);
				SetContextForeGroundColor (starCol);
				DrawFilledRectangle (&sbox);
			}
		}

		/* Bottom caption inside orbital scope */
		SetContextFont (TinyFont);
		t.align = ALIGN_CENTER;
		t.baseline.x = cx;
		if (dimmed)
		{
			t.baseline.y = RES_SCALE (147);
			t.pStr = PD14_IsHushedHomeworld (sd)
					? "SUN BLACK - SEALED"
					: "STAR EXTINGUISHED";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xC0, 0x84, 0xFC, 0xFF));
			font_DrawText (&t);
		}
		else if (scanned)
		{
			if (hasAnomaly && !knownDetails)
			{
				snprintf (lineBuf, sizeof lineBuf, "%d ORB - ANOMALY!", nPlan);
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFB, 0xBF, 0x24, 0xFF));
			}
			else if (bioWorlds > 0)
			{
				snprintf (lineBuf, sizeof lineBuf, "%d ORB - %d LIFE", nPlan, bioWorlds);
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF));
			}
			else
			{
				snprintf (lineBuf, sizeof lineBuf, "%d WORLD%s SCANNED",
						nPlan, nPlan == 1 ? "" : "S");
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0x67, 0xE8, 0xF9, 0xFF));
			}
			t.baseline.y = RES_SCALE (147);
			t.pStr = lineBuf;
			font_DrawText (&t);
		}
		else
		{
			t.baseline.y = RES_SCALE (138);
			t.pStr = "OUT OF SCAN RANGE";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFB, 0xBF, 0x24, 0xFF));
			font_DrawText (&t);

			snprintf (lineBuf, sizeof lineBuf, "FLY WITHIN %d LY", lrsRange / 10);
			t.baseline.y = RES_SCALE (148);
			t.pStr = lineBuf;
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
			font_DrawText (&t);
		}
	}

	/* Right Telemetry & Fuel Box */
	box.corner.x = RES_SCALE (97); box.corner.y = RES_SCALE (32);
	box.extent.width = SIS_SCREEN_WIDTH - RES_SCALE (101);
	box.extent.height = RES_SCALE (122);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x07, 0x0E, 0x1F, 0xFF));
	DrawFilledRectangle (&box);
	PD12_DrawRectOutline (&box, BUILD_COLOR_RGBA (0x1B, 0x41, 0x5C, 0xFF));

	{
		COORD tx = RES_SCALE (101);
		COORD ty = RES_SCALE (41);
		char specBuf[32];

		SetContextFont (TinyFont);
		t.align = ALIGN_LEFT;
		t.baseline.x = tx;
		t.CharCount = (COUNT)~0;

		PD12_GetSpectralLabel (sd->Type, specBuf, sizeof specBuf);
		t.baseline.y = ty;
		t.pStr = dimmed ? (UNICODE *)"EXTINGUISHED STAR" : (UNICODE *)specBuf;
		SetContextForeGroundColor (dimmed
				? BUILD_COLOR_RGBA (0xC0, 0x84, 0xFC, 0xFF)
				: BUILD_COLOR_RGBA (0x7D, 0xD3, 0xFC, 0xFF));
		font_DrawText (&t);

		ty += RES_SCALE (9);
		t.baseline.y = ty;
		t.pStr = (UNICODE *)PD12_GetSectorName (sd->star_pt.x, sd->star_pt.y);
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
		font_DrawText (&t);

		/* Fuel Computer */
		ty += RES_SCALE (11);
		snprintf (lineBuf, sizeof lineBuf, "DISTANCE: %.1f LY", distUnits / 10.0);
		t.baseline.y = ty;
		t.pStr = lineBuf;
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0xF8, 0xFA, 0xFC, 0xFF));
		font_DrawText (&t);

		ty += RES_SCALE (9);
		snprintf (lineBuf, sizeof lineBuf, "1-WAY:%u.%u  ROUND:%u.%u",
				(unsigned)(oneWayFuel / FUEL_TANK_SCALE),
				(unsigned)((oneWayFuel % FUEL_TANK_SCALE) / 10),
				(unsigned)(roundTripFuel / FUEL_TANK_SCALE),
				(unsigned)((roundTripFuel % FUEL_TANK_SCALE) / 10));
		t.baseline.y = ty;
		t.pStr = lineBuf;
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0xE2, 0xE8, 0xF0, 0xFF));
		font_DrawText (&t);

		ty += RES_SCALE (9);
		t.baseline.y = ty;
		if (optInfiniteFuel || onBoardFuel >= roundTripFuel)
		{
			t.pStr = "FUEL: SAFE RETURN";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF));
		}
		else if (onBoardFuel >= oneWayFuel)
		{
			t.pStr = "FUEL: ONE-WAY ONLY";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFB, 0xBF, 0x24, 0xFF));
		}
		else
		{
			t.pStr = "FUEL: NOT ENOUGH!";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFB, 0x71, 0x85, 0xFF));
		}
		font_DrawText (&t);

		/* Primary Sensor / Anomaly Status Tag (Spoiler-Free until visited!) */
		ty += RES_SCALE (11);
		t.baseline.y = ty;
		if (dimmed)
		{
			t.pStr = PD14_IsHushedHomeworld (sd)
					? "HUSHED - FROST-VEIL SEALED"
					: "STILLNESS DARKENED STAR";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xC0, 0x84, 0xFC, 0xFF));
		}
		else if (sd->Index == SOL_DEFINED)
		{
			t.pStr = "LANTERN HOME STATION";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF));
		}
		else if (hasAnomaly && (scanned || hinted || astDet))
		{
			if (!knownDetails)
			{
				t.pStr = "PLANETARY ANOMALY DETECTED";
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFB, 0xBF, 0x24, 0xFF));
			}
			else if (dSlot >= 0)
			{
				t.pStr = "PRISM-DIAMOND WONDER";
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0x22, 0xD3, 0xEE, 0xFF));
			}
			else if (bSlot >= 0)
			{
				t.pStr = "OBSIDIAN BLACK WORLD";
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0xE9, 0xD5, 0xFF, 0xFF));
			}
			else if (isRainbowStar)
			{
				t.pStr = "RAINBOW BEACON WORLD";
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFB, 0xBF, 0x24, 0xFF));
			}
			else
			{
				t.pStr = "SURVEYED ANOMALY SITE";
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0x67, 0xE8, 0xF9, 0xFF));
			}
		}
		else if (PD15_GetStarLead (sd->star_pt.x, sd->star_pt.y, NULL, NULL))
		{
			const char *lLbl = NULL;
			PD15_GetStarLead (sd->star_pt.x, sd->star_pt.y, &lLbl, NULL);
			snprintf (lineBuf, sizeof lineBuf, "LEAD: %.26s", lLbl ? lLbl : "COORDINATES");
			t.pStr = lineBuf;
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF));
		}
		else if (STAR_TYPE (sd->Type) == SUPER_GIANT_STAR)
		{
			t.pStr = "SUPERGIANT - TRADE SIGNAL?";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFB, 0x92, 0x3C, 0xFF));
		}
		else if (pinned)
		{
			t.pStr = "STATUS: YOUR BOOKMARK";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF));
		}
		else if (visited)
		{
			t.pStr = "STATUS: VISITED";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x93, 0xC5, 0xFD, 0xFF));
		}
		else
		{
			t.pStr = inRange ? "STATUS: IN SCAN RANGE" : "STATUS: UNCHARTED";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
		}
		font_DrawText (&t);

		/* Biological Life Signature Telemetry + Orbital Breakdown */
		if (scanned)
		{
			static const char *const rom[9] = {
				"I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX"
			};
			int maxShow = (nPlan > 4) ? 4 : nPlan;

			ty += RES_SCALE (9);
			t.baseline.y = ty;
			if (dimmed)
			{
				snprintf (lineBuf, sizeof lineBuf, "LIFE: FROZEN / NO SIGNAL");
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0xC0, 0x84, 0xFC, 0xFF));
			}
			else if (bioWorlds > 0)
			{
				snprintf (lineBuf, sizeof lineBuf, "LIFE: %d WORLD%s (%d SIG)",
						bioWorlds, bioWorlds == 1 ? "" : "S", totalBioSignals);
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF));
			}
			else
			{
				snprintf (lineBuf, sizeof lineBuf, "LIFE: NO SIGNATURES");
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0x64, 0x74, 0x8B, 0xFF));
			}
			t.pStr = lineBuf;
			font_DrawText (&t);

			for (p = 0; p < maxShow; ++p)
			{
				const char *tag = "";
				if (dimmed)
					tag = " - FROZEN";
				else if (planetKinds[p] == 6)
					tag = "";
				else if (planetBio[p] > 0)
					tag = " - LIFE";
				else if (planetKinds[p] == 5 || planetMin[p] >= 18)
					tag = " - ORE";

				ty += RES_SCALE (9);
				if (planetKinds[p] == 6 && !dimmed)
					snprintf (lineBuf, sizeof lineBuf, "%s: %.17s",
							rom[p], planetNames[p]);
				else if (tag[0] != '\0')
					snprintf (lineBuf, sizeof lineBuf, "%s: %.11s%s",
							rom[p], planetNames[p], tag);
				else
					snprintf (lineBuf, sizeof lineBuf, "%s: %.17s",
							rom[p], planetNames[p]);
				t.baseline.y = ty;
				t.pStr = lineBuf;
				if (planetKinds[p] == 6)
					SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFB, 0xBF, 0x24, 0xFF));
				else if (planetKinds[p] == 7 || planetBio[p] > 0)
					SetContextForeGroundColor (BUILD_COLOR_RGBA (0x6E, 0xE7, 0xB7, 0xFF));
				else if (planetKinds[p] == 2)
					SetContextForeGroundColor (BUILD_COLOR_RGBA (0x67, 0xE8, 0xF9, 0xFF));
				else if (planetKinds[p] == 3)
					SetContextForeGroundColor (BUILD_COLOR_RGBA (0xE9, 0xD5, 0xFF, 0xFF));
				else if (planetKinds[p] == 4)
					SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF));
				else if (planetKinds[p] == 5)
					SetContextForeGroundColor (BUILD_COLOR_RGBA (0x7D, 0xD3, 0xFC, 0xFF));
				else
					SetContextForeGroundColor (BUILD_COLOR_RGBA (0xCB, 0xD5, 0xE1, 0xFF));
				font_DrawText (&t);
			}
			if (nPlan > 4)
			{
				ty += RES_SCALE (9);
				snprintf (lineBuf, sizeof lineBuf, "+ %d MORE ORBITS", nPlan - 4);
				t.baseline.y = ty;
				t.pStr = lineBuf;
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
				font_DrawText (&t);
			}
			else if (nPlan == 0)
			{
				ty += RES_SCALE (10);
				t.baseline.y = ty;
				t.pStr = "NO PLANETS DETECTED";
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
				font_DrawText (&t);
			}
		}
		else
		{
			ty += RES_SCALE (12);
			t.baseline.y = ty;
			t.pStr = "ORBITAL DATA LOCKED";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFB, 0xBF, 0x24, 0xFF));
			font_DrawText (&t);

			ty += RES_SCALE (10);
			t.baseline.y = ty;
			t.pStr = "FIT ASTROLABE MK I/II";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
			font_DrawText (&t);

			ty += RES_SCALE (9);
			t.baseline.y = ty;
			t.pStr = "FOR 180 / 240 LY LRS";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
			font_DrawText (&t);
		}
	}

	/* Bottom Command Bar */
	box.corner.x = RES_SCALE (4); box.corner.y = RES_SCALE (158);
	box.extent.width = SIS_SCREEN_WIDTH - RES_SCALE (8);
	box.extent.height = SIS_SCREEN_HEIGHT - RES_SCALE (162);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x09, 0x13, 0x26, 0xFF));
	DrawFilledRectangle (&box);
	PD12_DrawRectOutline (&box, BUILD_COLOR_RGBA (0x1E, 0x4D, 0x6B, 0xFF));

	SetContextFont (TinyFont);
	t.align = ALIGN_CENTER;
	t.baseline.x = SIS_SCREEN_WIDTH >> 1;
	t.CharCount = (COUNT)~0;

	t.baseline.y = RES_SCALE (169);
	t.pStr = "< LEFT/RIGHT: SCAN NEARBY STARS >";
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x7D, 0xD3, 0xFC, 0xFF));
	font_DrawText (&t);

	t.baseline.y = RES_SCALE (179);
	t.pStr = "ENTER: LOCK AUTOPILOT   P: PIN STAR";
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFD, 0xE6, 0x8A, 0xFF));
	font_DrawText (&t);

	t.baseline.y = RES_SCALE (189);
	t.pStr = "ESC / SPACE / L: BACK TO STARMAP";
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
	font_DrawText (&t);

	UnbatchGraphics ();
}

static BOOLEAN
PD12_ShowLongRangeScanner (void)
{
	int bestIdx = 0;
	long bestDist2 = 0x7FFFFFFFL;
	int nearby[8];
	int nNear = 0;
	int sel = 0;
	int i, j;
	BOOLEAN lockedAutopilot = FALSE;

	if (GET_GAME_STATE (ARILOU_SPACE_SIDE) > 1 || PD5_HAS (PD5_IN_UNDERSPACE))
	{
		PlayMenuSound (MENU_SOUND_FAILURE);
		return FALSE;
	}

	/* Find closest star to current cursor location */
	for (i = 0; i < NUM_SOLAR_SYSTEMS; ++i)
	{
		long dx = (long)star_array[i].star_pt.x - (long)cursorLoc.x;
		long dy = (long)star_array[i].star_pt.y - (long)cursorLoc.y;
		long d2 = dx * dx + dy * dy;
		if (d2 < bestDist2)
		{
			bestDist2 = d2;
			bestIdx = i;
		}
	}

	/* Collect up to 8 nearest stars around bestIdx for effortless cluster sweeping */
	nearby[nNear++] = bestIdx;
	while (nNear < 8)
	{
		int nextIdx = -1;
		long nextD2 = 0x7FFFFFFFL;
		for (i = 0; i < NUM_SOLAR_SYSTEMS; ++i)
		{
			BOOLEAN used = FALSE;
			long dx, dy, d2;
			for (j = 0; j < nNear; ++j)
			{
				if (nearby[j] == i) { used = TRUE; break; }
			}
			if (used) continue;
			dx = (long)star_array[i].star_pt.x - (long)star_array[bestIdx].star_pt.x;
			dy = (long)star_array[i].star_pt.y - (long)star_array[bestIdx].star_pt.y;
			d2 = dx * dx + dy * dy;
			if (d2 < nextD2)
			{
				nextD2 = d2;
				nextIdx = i;
			}
		}
		if (nextIdx < 0) break;
		nearby[nNear++] = nextIdx;
	}

	starmapLrsOpen = TRUE;
	starmapLrsStarIdx = nearby[sel];
	PD12_SyncStarMapState (TRUE);
	PlayMenuSound (MENU_SOUND_MOVE);
	PD12_RenderLongRangeScanner (nearby[sel], sel, nNear);

	FlushInput ();
	while (GetNextCharacter () != 0) {}

	for (;;)
	{
		UniChar ch;
		int testAct = 0, testArg = 0;

		UpdateInputState ();
		if (GLOBAL (CurrentActivity) & (CHECK_ABORT | CHECK_LOAD))
			break;

		if (pd5_test_poll_starmap_action (&testAct, &testArg))
		{
			if (testAct == 5) /* closeLRS */
				break;
			else if (testAct == 6) /* cycleLRS */
			{
				sel = (sel + (testArg < 0 ? (nNear - 1) : 1)) % nNear;
				starmapLrsStarIdx = nearby[sel];
				PD12_SyncStarMapState (TRUE);
				PD12_RenderLongRangeScanner (nearby[sel], sel, nNear);
			}
			else if (testAct == 7) /* lockLRS autopilot */
			{
				GLOBAL (autopilot) = star_array[nearby[sel]].star_pt;
				cursorLoc = star_array[nearby[sel]].star_pt;
				lockedAutopilot = TRUE;
				PlayMenuSound (MENU_SOUND_SUCCESS);
				break;
			}
		}

		if (PulsedInputState.menu[KEY_MENU_CANCEL])
		{
			PlayMenuSound (MENU_SOUND_MOVE);
			break;
		}
		if (PulsedInputState.menu[KEY_MENU_SELECT])
		{
			GLOBAL (autopilot) = star_array[nearby[sel]].star_pt;
			cursorLoc = star_array[nearby[sel]].star_pt;
			lockedAutopilot = TRUE;
			PlayMenuSound (MENU_SOUND_SUCCESS);
			break;
		}
		if (PulsedInputState.menu[KEY_MENU_LEFT] || PulsedInputState.menu[KEY_MENU_UP])
		{
			sel = (sel + nNear - 1) % nNear;
			starmapLrsStarIdx = nearby[sel];
			PD12_SyncStarMapState (TRUE);
			PlayMenuSound (MENU_SOUND_MOVE);
			PD12_RenderLongRangeScanner (nearby[sel], sel, nNear);
		}
		else if (PulsedInputState.menu[KEY_MENU_RIGHT] || PulsedInputState.menu[KEY_MENU_DOWN])
		{
			sel = (sel + 1) % nNear;
			starmapLrsStarIdx = nearby[sel];
			PD12_SyncStarMapState (TRUE);
			PlayMenuSound (MENU_SOUND_MOVE);
			PD12_RenderLongRangeScanner (nearby[sel], sel, nNear);
		}
		else if (PulsedInputState.menu[KEY_MENU_SPECIAL])
		{
			setStarMarked (nearby[sel], "PLYR_MARKER");
			PlayMenuSound (MENU_SOUND_MOVE);
			PD12_RenderLongRangeScanner (nearby[sel], sel, nNear);
		}

		while ((ch = GetNextCharacter ()) != 0)
		{
			if (ch == 'l' || ch == 'L' || ch == 's' || ch == 'S')
			{
				PlayMenuSound (MENU_SOUND_MOVE);
				goto exit_lrs;
			}
			else if (ch == 'p' || ch == 'P')
			{
				setStarMarked (nearby[sel], "PLYR_MARKER");
				PlayMenuSound (MENU_SOUND_MOVE);
				PD12_RenderLongRangeScanner (nearby[sel], sel, nNear);
			}
		}

		SleepThread (ONE_SECOND / 30);
	}

exit_lrs:
	starmapLrsOpen = FALSE;
	starmapLrsStarIdx = -1;
	PD12_SyncStarMapState (TRUE);
	FlushInput ();
	while (GetNextCharacter () != 0) {}
	return lockedAutopilot;
}

typedef struct PD14ClueDef
{
	DWORD flag;
	int plotId;
	const char *title;
	const char *foundLine;
} PD14ClueDef;

static const PD14ClueDef kPD14MirrorClues[5] = {
	{
		PD11_MIRROR_CLUE_CLENCH,
		SOL_DEFINED,
		"QUIET RIM SIGHTING (CLENCH)",
		"Scorched twin ship raced past Lantern VI."
	},
	{
		PD11_MIRROR_CLUE_KRAG,
		DRUUGE_DEFINED,
		"FUTURE INVOICE (FACTOR KRAG)",
		"Section 4 ledger signed in your own hand."
	},
	{
		PD11_MIRROR_CLUE_VESHARI,
		UTWIG_DEFINED,
		"BROKEN BELL CHORD (SOLA)",
		"Bell-Spire caught a shattered twin echo."
	},
	{
		PD11_MIRROR_CLUE_LANDER,
		MELNORME0_DEFINED,
		"CRASHED LANDER (BLUEFLASH)",
		"Your hull serial & half-burned charts."
	},
	{
		PD11_MIRROR_CLUE_KRELL,
		MELNORME1_DEFINED,
		"DUPLICATE LEDGER (KRELL)",
		"Second captain ID on Melnorme array."
	}
};

static BOOLEAN
pd14_is_cunning_discovered (void)
{
	return (PD14_IsMycelidFreed ()
			|| PD15_HasKnowledge (PD15_KNOW_SUPOX)
			|| PD15_GetStarLead (5708, 4604, NULL, NULL));
}

static int
pd14_collect_discovered_clues (int outIdx[5])
{
	int i, n = 0;
	for (i = 0; i < 5; ++i)
	{
		if (PD8_HAS (kPD14MirrorClues[i].flag))
			outIdx[n++] = i;
	}
	return n;
}

static void
pd14_draw_blank_journal_page (const char *heading, const char *line1, const char *line2)
{
	RECT box;
	TEXT t;

	box.corner.x = RES_SCALE (4); box.corner.y = RES_SCALE (32);
	box.extent.width = SIS_SCREEN_WIDTH - RES_SCALE (8);
	box.extent.height = RES_SCALE (132);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x06, 0x0B, 0x18, 0xFF));
	DrawFilledRectangle (&box);
	PD12_DrawRectOutline (&box, BUILD_COLOR_RGBA (0x1B, 0x30, 0x4A, 0xFF));

	/* Subtle blank ruled notebook lines */
	{
		int row;
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x0E, 0x18, 0x2C, 0xFF));
		for (row = 0; row < 5; ++row)
		{
			RECT rule;
			rule.corner.x = RES_SCALE (14);
			rule.corner.y = RES_SCALE (48 + row * 22);
			rule.extent.width = SIS_SCREEN_WIDTH - RES_SCALE (28);
			rule.extent.height = RES_SCALE (1);
			DrawFilledRectangle (&rule);
		}
	}

	SetContextFont (TinyFontBold);
	t.align = ALIGN_CENTER;
	t.CharCount = (COUNT)~0;
	t.baseline.x = SIS_SCREEN_WIDTH / 2;
	t.baseline.y = RES_SCALE (78);
	t.pStr = heading;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x64, 0x74, 0x8B, 0xFF));
	font_DrawText (&t);

	SetContextFont (TinyFont);
	t.baseline.y = RES_SCALE (98);
	t.pStr = line1;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
	font_DrawText (&t);

	t.baseline.y = RES_SCALE (110);
	t.pStr = line2;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x64, 0x74, 0x8B, 0xFF));
	font_DrawText (&t);
}

static void
pd14_draw_wrapped_excerpt (const char *text, COORD x, COORD y, int maxChars, int maxLines, int lineH)
{
	const char *p = text ? text : "";
	TEXT t;
	int line = 0;

	t.align = ALIGN_LEFT;
	t.baseline.x = x;
	t.CharCount = (COUNT)~0;

	/* Skip leading title/header before first blank line if present, or print from start */
	while (*p == '\n' || *p == '\r' || *p == ' ')
		++p;

	while (*p && line < maxLines)
	{
		char row[64];
		int len = 0;
		int lastSpace = -1;
		while (p[len] && p[len] != '\n' && len < maxChars && len < (int)sizeof (row) - 2)
		{
			if (p[len] == ' ')
				lastSpace = len;
			++len;
		}
		if (p[len] && p[len] != '\n' && lastSpace > 8)
			len = lastSpace;
		if (len <= 0)
		{
			if (*p == '\n')
				++p;
			continue;
		}
		memcpy (row, p, (size_t)len);
		row[len] = '\0';
		p += len;
		while (*p == ' ' || *p == '\r')
			++p;
		if (*p == '\n')
		{
			++p;
			while (*p == '\n' || *p == '\r')
				++p;
		}
		if (line == maxLines - 1 && *p)
		{
			int rlen = (int)strlen (row);
			if (rlen >= maxChars - 3 && rlen > 3)
				strcpy (row + maxChars - 3, "...");
			else if (rlen + 3 < (int)sizeof (row))
				strcat (row, "...");
		}
		t.baseline.y = y + RES_SCALE (line * lineH);
		t.pStr = row;
		font_DrawText (&t);
		++line;
	}
}

static int
pd21_collect_discovered_trade_rows (int *outIndices, int maxOut)
{
	int i, n = 0;
	int total = PD21_GetJournalTradeRowCount ();
	for (i = 0; i < total && n < maxOut; ++i)
	{
		const PD21_JournalTradeRow *r = PD21_GetJournalTradeRow (i);
		if (r && PD15_HasKnowledge (r->knowReq))
			outIndices[n++] = i;
	}
	return n;
}

static int s_pd21_trade_submode = 0; /* 0 = Discovered Traders, 1 = 11 Alien Schematics Catalog */

static void
PD14_RenderJournalPage (int page, int leadSel)
{
	RECT box;
	TEXT t;
	char lineBuf[96];
	int i;
	int silence = PD5_GetSilenceCount ();
	int strain = PD13_GetRiftStrain ();
	int echo = PD5_GetEchoLevel ();
	int leadCount = PD15_GetStarLeadCount ();
	int loreFound = PD15_GetLoreTrailsFound ();
	int poisFound = PD15_GetPoisFound ();
	int reqRecorded = PD13_GetRequiemsRecorded ();
	int archCount = PD15_GetDiscoveredArchiveCount ();
	int tradeRows[16];
	int tradeRowCount = pd21_collect_discovered_trade_rows (tradeRows, 16);
	int ftechCount = PD21_GetUnlockedFactionTechCount ();
	BOOLEAN cunningKnown = pd14_is_cunning_discovered ();
	BOOLEAN echoKnown = (echo >= 3 || PD16_HAS (PD16_ECHO_HUNTER_SEEN));
	int foundClues[5];
	int foundCount = pd14_collect_discovered_clues (foundClues);

	SetContext (SpaceContext);
	BatchGraphics ();

	/* Backdrop & Outer Frame */
	box.corner.x = 0; box.corner.y = 0;
	box.extent.width = SIS_SCREEN_WIDTH;
	box.extent.height = SIS_SCREEN_HEIGHT;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x04, 0x08, 0x14, 0xFF));
	DrawFilledRectangle (&box);
	PD12_DrawRectOutline (&box, BUILD_COLOR_RGBA (0x38, 0x98, 0xB8, 0xFF));

	/* Header Box */
	box.corner.x = RES_SCALE (4); box.corner.y = RES_SCALE (4);
	box.extent.width = SIS_SCREEN_WIDTH - RES_SCALE (8);
	box.extent.height = RES_SCALE (23);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x09, 0x13, 0x26, 0xFF));
	DrawFilledRectangle (&box);
	PD12_DrawRectOutline (&box, BUILD_COLOR_RGBA (0x1E, 0x4D, 0x6B, 0xFF));

	SetContextFont (TinyFontBold);
	t.align = ALIGN_LEFT;
	t.baseline.x = RES_SCALE (9);
	t.baseline.y = RES_SCALE (12);
	t.CharCount = (COUNT)~0;
	if (page == 0)
		t.pStr = "CAPTAIN'S JOURNAL - LOG";
	else if (page == 1)
		t.pStr = "CAPTAIN'S JOURNAL - NOTES";
	else if (page == 2)
		t.pStr = "CAPTAIN'S JOURNAL - LEADS";
	else if (page == 3)
		t.pStr = "CAPTAIN'S JOURNAL - ARCHIVES";
	else
		t.pStr = "CAPTAIN'S JOURNAL - TRADE";
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x5E, 0xEA, 0xD4, 0xFF));
	font_DrawText (&t);

	SetContextFont (TinyFont);
	snprintf (lineBuf, sizeof lineBuf, "PAGE %d OF 5", page + 1);
	t.align = ALIGN_RIGHT;
	t.baseline.x = SIS_SCREEN_WIDTH - RES_SCALE (9);
	t.pStr = lineBuf;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFB, 0xBF, 0x24, 0xFF));
	font_DrawText (&t);

	/* 5-Tab strip inside header */
	t.align = ALIGN_LEFT;
	t.baseline.x = RES_SCALE (7);
	t.baseline.y = RES_SCALE (22);
	SetContextForeGroundColor (page == 0
			? BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF)
			: BUILD_COLOR_RGBA (0x64, 0x74, 0x8B, 0xFF));
	t.pStr = "1:LOG";
	font_DrawText (&t);

	t.baseline.x = RES_SCALE (37);
	if (foundCount > 0)
		snprintf (lineBuf, sizeof lineBuf, "2:NOTES(%d)", foundCount);
	else
		snprintf (lineBuf, sizeof lineBuf, "2:NOTES");
	SetContextForeGroundColor (page == 1
			? BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF)
			: BUILD_COLOR_RGBA (0x64, 0x74, 0x8B, 0xFF));
	t.pStr = lineBuf;
	font_DrawText (&t);

	t.baseline.x = RES_SCALE (90);
	if (leadCount > 0)
		snprintf (lineBuf, sizeof lineBuf, "3:LEADS(%d)", leadCount);
	else
		snprintf (lineBuf, sizeof lineBuf, "3:LEADS");
	SetContextForeGroundColor (page == 2
			? BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF)
			: BUILD_COLOR_RGBA (0x64, 0x74, 0x8B, 0xFF));
	t.pStr = lineBuf;
	font_DrawText (&t);

	t.baseline.x = RES_SCALE (145);
	if (archCount > 0)
		snprintf (lineBuf, sizeof lineBuf, "4:ARCH(%d)", archCount);
	else
		snprintf (lineBuf, sizeof lineBuf, "4:ARCH");
	SetContextForeGroundColor (page == 3
			? BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF)
			: BUILD_COLOR_RGBA (0x64, 0x74, 0x8B, 0xFF));
	t.pStr = lineBuf;
	font_DrawText (&t);

	t.baseline.x = RES_SCALE (193);
	if (ftechCount > 0)
		snprintf (lineBuf, sizeof lineBuf, "5:TRD(%d)", ftechCount);
	else
		snprintf (lineBuf, sizeof lineBuf, "5:TRADE");
	SetContextForeGroundColor (page == 4
			? BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF)
			: BUILD_COLOR_RGBA (0x64, 0x74, 0x8B, 0xFF));
	t.pStr = lineBuf;
	font_DrawText (&t);

	if (page == 0)
	{
		/* PAGE 1: Blank until you actually witness anomalies, findings, or systems */
		int cardY = 30;
		int cardCount = 0;

		if (silence > 0)
		{
			box.corner.x = RES_SCALE (4); box.corner.y = RES_SCALE (cardY);
			box.extent.width = SIS_SCREEN_WIDTH - RES_SCALE (8);
			box.extent.height = RES_SCALE (25);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x07, 0x0D, 0x1E, 0xFF));
			DrawFilledRectangle (&box);
			PD12_DrawRectOutline (&box, BUILD_COLOR_RGBA (0x2A, 0x3D, 0x62, 0xFF));

			SetContextFont (TinyFontBold);
			t.align = ALIGN_LEFT; t.baseline.x = RES_SCALE (9); t.baseline.y = RES_SCALE (cardY + 9);
			t.pStr = "DARKENED STARS";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xC0, 0x84, 0xFC, 0xFF));
			font_DrawText (&t);

			SetContextFont (TinyFont);
			snprintf (lineBuf, sizeof lineBuf, "%d EXTINGUISHED", silence);
			t.align = ALIGN_RIGHT; t.baseline.x = SIS_SCREEN_WIDTH - RES_SCALE (9);
			t.pStr = lineBuf;
			SetContextForeGroundColor (silence <= 6
					? BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF)
					: BUILD_COLOR_RGBA (0xFB, 0x71, 0x85, 0xFF));
			font_DrawText (&t);

			t.align = ALIGN_LEFT; t.baseline.x = RES_SCALE (9); t.baseline.y = RES_SCALE (cardY + 19);
			t.pStr = "Frontier suns snuffed out since your arrival";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xCB, 0xD5, 0xE1, 0xFF));
			font_DrawText (&t);

			cardY += 27;
			++cardCount;
		}

		if (strain > 0)
		{
			box.corner.x = RES_SCALE (4); box.corner.y = RES_SCALE (cardY);
			box.extent.width = SIS_SCREEN_WIDTH - RES_SCALE (8);
			box.extent.height = RES_SCALE (25);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x07, 0x0D, 0x1E, 0xFF));
			DrawFilledRectangle (&box);
			PD12_DrawRectOutline (&box, BUILD_COLOR_RGBA (0x2A, 0x3D, 0x62, 0xFF));

			SetContextFont (TinyFontBold);
			t.align = ALIGN_LEFT; t.baseline.x = RES_SCALE (9); t.baseline.y = RES_SCALE (cardY + 9);
			t.pStr = "RIFT STRAIN";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x7D, 0xD3, 0xFC, 0xFF));
			font_DrawText (&t);

			SetContextFont (TinyFont);
			snprintf (lineBuf, sizeof lineBuf, "%d OF 8", strain);
			t.align = ALIGN_RIGHT; t.baseline.x = SIS_SCREEN_WIDTH - RES_SCALE (9);
			t.pStr = lineBuf;
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFB, 0xBF, 0x24, 0xFF));
			font_DrawText (&t);

			t.align = ALIGN_LEFT; t.baseline.x = RES_SCALE (9); t.baseline.y = RES_SCALE (cardY + 19);
			t.pStr = "Measured after recent dimensional transits";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xCB, 0xD5, 0xE1, 0xFF));
			font_DrawText (&t);

			cardY += 27;
			++cardCount;
		}

		if (echoKnown)
		{
			const char *echoLabel = (echo <= 3) ? "QUIET" : (echo <= 6 ? "MODERATE" : "LOUD!");
			Color echoCol = (echo <= 3)
					? BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF)
					: (echo <= 6 ? BUILD_COLOR_RGBA (0xFB, 0xBF, 0x24, 0xFF)
							: BUILD_COLOR_RGBA (0xFB, 0x71, 0x85, 0xFF));

			box.corner.x = RES_SCALE (4); box.corner.y = RES_SCALE (cardY);
			box.extent.width = SIS_SCREEN_WIDTH - RES_SCALE (8);
			box.extent.height = RES_SCALE (25);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x07, 0x0D, 0x1E, 0xFF));
			DrawFilledRectangle (&box);
			PD12_DrawRectOutline (&box, BUILD_COLOR_RGBA (0x2A, 0x3D, 0x62, 0xFF));

			SetContextFont (TinyFontBold);
			t.align = ALIGN_LEFT; t.baseline.x = RES_SCALE (9); t.baseline.y = RES_SCALE (cardY + 9);
			t.pStr = "SHIP RESONANCE (ECHO)";
			SetContextForeGroundColor (echoCol);
			font_DrawText (&t);

			SetContextFont (TinyFont);
			snprintf (lineBuf, sizeof lineBuf, "%d/10 %s", echo, echoLabel);
			t.align = ALIGN_RIGHT; t.baseline.x = SIS_SCREEN_WIDTH - RES_SCALE (9);
			t.pStr = lineBuf;
			SetContextForeGroundColor (echoCol);
			font_DrawText (&t);

			t.align = ALIGN_LEFT; t.baseline.x = RES_SCALE (9); t.baseline.y = RES_SCALE (cardY + 19);
			t.pStr = "Heavy modules amplify your flagship wake";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xCB, 0xD5, 0xE1, 0xFF));
			font_DrawText (&t);

			cardY += 27;
			++cardCount;
		}

		if (loreFound > 0 || poisFound > 0 || reqRecorded > 0)
		{
			box.corner.x = RES_SCALE (4); box.corner.y = RES_SCALE (cardY);
			box.extent.width = SIS_SCREEN_WIDTH - RES_SCALE (8);
			box.extent.height = RES_SCALE (25);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x07, 0x0D, 0x1E, 0xFF));
			DrawFilledRectangle (&box);
			PD12_DrawRectOutline (&box, BUILD_COLOR_RGBA (0x2A, 0x3D, 0x62, 0xFF));

			SetContextFont (TinyFontBold);
			t.align = ALIGN_LEFT; t.baseline.x = RES_SCALE (9); t.baseline.y = RES_SCALE (cardY + 9);
			t.pStr = "FRONTIER DISCOVERIES";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x67, 0xE8, 0xF9, 0xFF));
			font_DrawText (&t);

			if (reqRecorded > 0)
			{
				SetContextFont (TinyFont);
				snprintf (lineBuf, sizeof lineBuf, "REQUIEMS: %d", reqRecorded);
				t.align = ALIGN_RIGHT; t.baseline.x = SIS_SCREEN_WIDTH - RES_SCALE (9);
				t.pStr = lineBuf;
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF));
				font_DrawText (&t);
			}

			SetContextFont (TinyFont);
			t.align = ALIGN_LEFT; t.baseline.x = RES_SCALE (9); t.baseline.y = RES_SCALE (cardY + 19);
			if (loreFound > 0 && poisFound > 0)
				snprintf (lineBuf, sizeof lineBuf, "Logs Found: %d   Landmarks Charted: %d",
						loreFound, poisFound);
			else if (loreFound > 0)
				snprintf (lineBuf, sizeof lineBuf, "Frontier Logs Found: %d", loreFound);
			else if (poisFound > 0)
				snprintf (lineBuf, sizeof lineBuf, "Frontier Landmarks Charted: %d", poisFound);
			else
				snprintf (lineBuf, sizeof lineBuf, "Planetary Requiems Recorded: %d", reqRecorded);
			t.pStr = lineBuf;
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xCB, 0xD5, 0xE1, 0xFF));
			font_DrawText (&t);

			cardY += 27;
			++cardCount;
		}

		if (cunningKnown)
		{
			box.corner.x = RES_SCALE (4); box.corner.y = RES_SCALE (cardY);
			box.extent.width = SIS_SCREEN_WIDTH - RES_SCALE (8);
			box.extent.height = RES_SCALE (25);
			SetContextForeGroundColor (PD14_IsMycelidFreed ()
					? BUILD_COLOR_RGBA (0x07, 0x1D, 0x18, 0xFF)
					: BUILD_COLOR_RGBA (0x12, 0x0A, 0x22, 0xFF));
			DrawFilledRectangle (&box);
			PD12_DrawRectOutline (&box, PD14_IsMycelidFreed ()
					? BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF)
					: BUILD_COLOR_RGBA (0x93, 0x33, 0xEA, 0xFF));

			SetContextFont (TinyFontBold);
			t.align = ALIGN_LEFT; t.baseline.x = RES_SCALE (9); t.baseline.y = RES_SCALE (cardY + 9);
			t.pStr = "CUNNING (570.8, 460.4)";
			SetContextForeGroundColor (PD14_IsMycelidFreed ()
					? BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF)
					: BUILD_COLOR_RGBA (0xD8, 0xB4, 0xFE, 0xFF));
			font_DrawText (&t);

			SetContextFont (TinyFont);
			t.align = ALIGN_RIGHT; t.baseline.x = SIS_SCREEN_WIDTH - RES_SCALE (9);
			t.pStr = PD14_IsMycelidFreed () ? "SUN REKINDLED" : "FROZEN SYSTEM";
			SetContextForeGroundColor (PD14_IsMycelidFreed ()
					? BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF)
					: BUILD_COLOR_RGBA (0xFB, 0xBF, 0x24, 0xFF));
			font_DrawText (&t);

			t.align = ALIGN_LEFT; t.baseline.x = RES_SCALE (9); t.baseline.y = RES_SCALE (cardY + 19);
			t.pStr = PD14_IsMycelidFreed ()
					? "Mycelid Chorus freed! Canopy calm active"
					: "Sun hushed & sealed beneath frost-veil";
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xE2, 0xE8, 0xF0, 0xFF));
			font_DrawText (&t);
			++cardCount;
		}

		if (cardCount == 0)
		{
			pd14_draw_blank_journal_page (
					"BLANK LOG PAGE",
					"No frontier anomalies or findings recorded yet.",
					"Explore star systems and hail contacts to fill this log.");
		}
	}
	else if (page == 1)
	{
		/* PAGE 2: Strictly blank until you uncover field notes or major contacts */
		BOOLEAN metPrecursor = PD8_HAS (PD11_PRECURSOR_MET);
		BOOLEAN metTaalo = PD8_HAS (PD11_TAALO_MET) || PD8_HAS (PD11_TAALO_URQUAN_HEALED);
		BOOLEAN metMirror = PD8_HAS (PD11_MIRROR_ALLIED);
		BOOLEAN hasMajor = (metPrecursor || metTaalo || metMirror);

		if (foundCount == 0 && !hasMajor)
		{
			pd14_draw_blank_journal_page (
					"BLANK NOTES PAGE",
					"No unexplained sightings or discoveries yet.",
					"Entries appear here only as you uncover them.");
		}
		else
		{
			for (i = 0; i < foundCount; ++i)
			{
				const PD14ClueDef *cd = &kPD14MirrorClues[foundClues[i]];
				BOOLEAN sel = (i == leadSel);
				COORD ry = RES_SCALE (30 + i * 21);

				box.corner.x = RES_SCALE (4);
				box.corner.y = ry;
				box.extent.width = SIS_SCREEN_WIDTH - RES_SCALE (8);
				box.extent.height = RES_SCALE (19);
				SetContextForeGroundColor (sel
						? BUILD_COLOR_RGBA (0x14, 0x24, 0x3A, 0xFF)
						: BUILD_COLOR_RGBA (0x08, 0x1D, 0x24, 0xFF));
				DrawFilledRectangle (&box);
				PD12_DrawRectOutline (&box, sel
						? BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF)
						: BUILD_COLOR_RGBA (0x2A, 0x8F, 0x7A, 0xFF));

				SetContextFont (TinyFontBold);
				t.align = ALIGN_LEFT;
				t.baseline.x = RES_SCALE (9);
				t.baseline.y = ry + RES_SCALE (8);
				snprintf (lineBuf, sizeof lineBuf, "%s%s", sel ? "> " : "", cd->title);
				t.pStr = lineBuf;
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0x6E, 0xE7, 0xB7, 0xFF));
				font_DrawText (&t);

				SetContextFont (TinyFont);
				t.baseline.y = ry + RES_SCALE (16);
				t.pStr = (UNICODE *)cd->foundLine;
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0xF1, 0xF5, 0xF9, 0xFF));
				font_DrawText (&t);
			}

			if (hasMajor)
			{
				int rowY = 146;
				box.corner.x = RES_SCALE (4); box.corner.y = RES_SCALE (137);
				box.extent.width = SIS_SCREEN_WIDTH - RES_SCALE (8);
				box.extent.height = RES_SCALE (28);
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0x09, 0x13, 0x26, 0xFF));
				DrawFilledRectangle (&box);
				PD12_DrawRectOutline (&box, BUILD_COLOR_RGBA (0x1E, 0x4D, 0x6B, 0xFF));

				SetContextFont (TinyFontBold);
				t.align = ALIGN_LEFT; t.baseline.x = RES_SCALE (9); t.baseline.y = RES_SCALE (rowY);
				t.pStr = "MAJOR CONTACTS RECORDED";
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF));
				font_DrawText (&t);

				SetContextFont (TinyFont);
				t.baseline.y = RES_SCALE (156);
				lineBuf[0] = '\0';
				if (metPrecursor)
					strncat (lineBuf, "Precursor: MET  ", sizeof (lineBuf) - strlen (lineBuf) - 1);
				if (metTaalo)
					strncat (lineBuf, PD8_HAS (PD11_TAALO_URQUAN_HEALED)
							? "Taalo: HEALED  " : "Taalo: MET  ",
							sizeof (lineBuf) - strlen (lineBuf) - 1);
				if (metMirror)
					strncat (lineBuf, "Mirror: ALLIED",
							sizeof (lineBuf) - strlen (lineBuf) - 1);
				t.pStr = lineBuf;
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0xE2, 0xE8, 0xF0, 0xFF));
				font_DrawText (&t);
			}
		}
	}
	else if (page == 2)
	{
		/* PAGE 3: Interactive Alien Coordinate Leads List (blank until learned) */
		if (leadCount <= 0)
		{
			pd14_draw_blank_journal_page (
					"BLANK LEADS PAGE",
					"No star coordinates logged yet.",
					"Coordinates shared by contacts or ruins will pin here.");
		}
		else
		{
			int maxVis = 6;
			int startIdx = 0;
			if (leadSel >= maxVis)
				startIdx = leadSel - maxVis + 1;

			for (i = 0; i < maxVis && (startIdx + i) < leadCount; ++i)
			{
				int idx = startIdx + i;
				int sIdx = -1, ux = 0, uy = 0;
				const char *lbl = "";
				UNICODE sname[64] = "";
				BOOLEAN sel = (idx == leadSel);
				COORD ry = RES_SCALE (30 + i * 22);

				PD15_GetStarLeadByIndex (idx, &sIdx, &ux, &uy, &lbl, NULL);
				if (sIdx >= 0 && sIdx < NUM_SOLAR_SYSTEMS)
					GetClusterName (&star_array[sIdx], sname);

				box.corner.x = RES_SCALE (4); box.corner.y = ry;
				box.extent.width = SIS_SCREEN_WIDTH - RES_SCALE (8);
				box.extent.height = RES_SCALE (20);
				SetContextForeGroundColor (sel
						? BUILD_COLOR_RGBA (0x16, 0x26, 0x3D, 0xFF)
						: BUILD_COLOR_RGBA (0x07, 0x0D, 0x1E, 0xFF));
				DrawFilledRectangle (&box);
				PD12_DrawRectOutline (&box, sel
						? BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF)
						: BUILD_COLOR_RGBA (0x1E, 0x3A, 0x5A, 0xFF));

				SetContextFont (TinyFontBold);
				t.align = ALIGN_LEFT; t.baseline.x = RES_SCALE (9); t.baseline.y = ry + RES_SCALE (8);
				snprintf (lineBuf, sizeof lineBuf, "%s%.22s", sel ? "> " : "", sname[0] ? sname : "STAR");
				t.pStr = lineBuf;
				SetContextForeGroundColor (sel
						? BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF)
						: BUILD_COLOR_RGBA (0xF8, 0xFA, 0xFC, 0xFF));
				font_DrawText (&t);

				SetContextFont (TinyFont);
				snprintf (lineBuf, sizeof lineBuf, "%d.%d : %d.%d",
						ux / 10, ux % 10, uy / 10, uy % 10);
				t.align = ALIGN_RIGHT; t.baseline.x = SIS_SCREEN_WIDTH - RES_SCALE (9);
				t.pStr = lineBuf;
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0x7D, 0xD3, 0xFC, 0xFF));
				font_DrawText (&t);

				t.align = ALIGN_LEFT; t.baseline.x = RES_SCALE (9); t.baseline.y = ry + RES_SCALE (17);
				snprintf (lineBuf, sizeof lineBuf, "%.38s", lbl ? lbl : "Coordinate Lead");
				t.pStr = lineBuf;
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0xCB, 0xD5, 0xE1, 0xFF));
				font_DrawText (&t);
			}
		}
	}
	else if (page == 3)
	{
		/* PAGE 4: Recovered Lore Trails & Frontier POI Archives (blank until found) */
		if (archCount <= 0)
		{
			pd14_draw_blank_journal_page (
					"BLANK ARCHIVES PAGE",
					"No recovered field logs or frontier ruins yet.",
					"Land on frontier sites to file logs for re-reading.");
		}
		else
		{
			int maxVis = 3;
			int startIdx = 0;
			int selKind = 0, selTrail = 0, selChap = 0, selUx = 0, selUy = 0;
			const char *selStar = "";
			const char *selTitle = "";
			const char *selReport = "";

			if (leadSel >= archCount)
				leadSel = archCount - 1;
			if (leadSel < 0)
				leadSel = 0;
			if (leadSel >= maxVis)
				startIdx = leadSel - maxVis + 1;

			for (i = 0; i < maxVis && (startIdx + i) < archCount; ++i)
			{
				int idx = startIdx + i;
				int akind = 0, atrail = 0, achap = 0, aux = 0, auy = 0;
				const char *astar = "";
				const char *atitle = "";
				BOOLEAN sel = (idx == leadSel);
				COORD ry = RES_SCALE (30 + i * 20);

				PD15_GetDiscoveredArchiveByIndex (idx, &akind, &atrail, &achap,
						&aux, &auy, &astar, &atitle, NULL);

				box.corner.x = RES_SCALE (4); box.corner.y = ry;
				box.extent.width = SIS_SCREEN_WIDTH - RES_SCALE (8);
				box.extent.height = RES_SCALE (18);
				SetContextForeGroundColor (sel
						? BUILD_COLOR_RGBA (0x16, 0x26, 0x3D, 0xFF)
						: BUILD_COLOR_RGBA (0x07, 0x0D, 0x1E, 0xFF));
				DrawFilledRectangle (&box);
				PD12_DrawRectOutline (&box, sel
						? BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF)
						: (akind == 1
								? BUILD_COLOR_RGBA (0x2A, 0x8F, 0x7A, 0xFF)
								: BUILD_COLOR_RGBA (0x1E, 0x3A, 0x5A, 0xFF)));

				SetContextFont (TinyFontBold);
				t.align = ALIGN_LEFT; t.baseline.x = RES_SCALE (8); t.baseline.y = ry + RES_SCALE (8);
				if (akind == 1)
					snprintf (lineBuf, sizeof lineBuf, "%s[T%d.%d] %.20s",
							sel ? "> " : "", atrail, achap, atitle ? atitle : "LOG");
				else
					snprintf (lineBuf, sizeof lineBuf, "%s[SITE] %.20s",
							sel ? "> " : "", atitle ? atitle : "SITE");
				t.pStr = lineBuf;
				SetContextForeGroundColor (sel
						? BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF)
						: (akind == 1
								? BUILD_COLOR_RGBA (0x6E, 0xE7, 0xB7, 0xFF)
								: BUILD_COLOR_RGBA (0xE2, 0xE8, 0xF0, 0xFF)));
				font_DrawText (&t);

				SetContextFont (TinyFont);
				snprintf (lineBuf, sizeof lineBuf, "%.13s", astar ? astar : "");
				t.align = ALIGN_RIGHT; t.baseline.x = SIS_SCREEN_WIDTH - RES_SCALE (8);
				t.pStr = lineBuf;
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0x7D, 0xD3, 0xFC, 0xFF));
				font_DrawText (&t);

				t.align = ALIGN_LEFT; t.baseline.x = RES_SCALE (8); t.baseline.y = ry + RES_SCALE (15);
				if (akind == 1)
					snprintf (lineBuf, sizeof lineBuf, "Lore Trail %d (%d of 4 recovered)",
							atrail, PD15_GetTrailProgress (atrail));
				else
					snprintf (lineBuf, sizeof lineBuf, "Frontier Discovery (%d.%d : %d.%d)",
							aux / 10, aux % 10, auy / 10, auy % 10);
				t.pStr = lineBuf;
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
				font_DrawText (&t);
			}

			/* Bottom Field Log Reader Pane for the currently selected Archive entry */
			PD15_GetDiscoveredArchiveByIndex (leadSel, &selKind, &selTrail, &selChap,
					&selUx, &selUy, &selStar, &selTitle, &selReport);

			box.corner.x = RES_SCALE (4); box.corner.y = RES_SCALE (92);
			box.extent.width = SIS_SCREEN_WIDTH - RES_SCALE (8);
			box.extent.height = RES_SCALE (73);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x06, 0x0C, 0x1A, 0xFF));
			DrawFilledRectangle (&box);
			PD12_DrawRectOutline (&box, BUILD_COLOR_RGBA (0x2A, 0x6F, 0x8F, 0xFF));

			SetContextFont (TinyFontBold);
			t.align = ALIGN_LEFT; t.baseline.x = RES_SCALE (8); t.baseline.y = RES_SCALE (101);
			snprintf (lineBuf, sizeof lineBuf, "%.34s", selTitle ? selTitle : "RECOVERED LOG");
			t.pStr = lineBuf;
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x5E, 0xEA, 0xD4, 0xFF));
			font_DrawText (&t);

			SetContextFont (TinyFont);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xE2, 0xE8, 0xF0, 0xFF));
			pd14_draw_wrapped_excerpt (selReport, RES_SCALE (8), RES_SCALE (111), 40, 6, 9);
		}
	}
	else
	{
		/* PAGE 5: Drift Barter Commodities, Hull-Patch Kits & Faction-Exclusive Precursor Tech */
		int heldTotal = PD21_GetTotalCommoditiesHeld ();
		if (tradeRowCount <= 0 && heldTotal <= 0 && ftechCount <= 0)
		{
			pd14_draw_blank_journal_page (
					"BLANK TRADE & TECH PAGE",
					"No Drift commodities or trading powers logged yet.",
					"Explore Rare Worlds and hail frontier factions.");
		}
		else
		{
			int maxVis = 3;
			int startIdx = 0;

			/* Top Commodity & Alien Schematic Summary Strip */
			box.corner.x = RES_SCALE (4); box.corner.y = RES_SCALE (30);
			box.extent.width = SIS_SCREEN_WIDTH - RES_SCALE (8);
			box.extent.height = RES_SCALE (24);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x08, 0x16, 0x26, 0xFF));
			DrawFilledRectangle (&box);
			PD12_DrawRectOutline (&box, BUILD_COLOR_RGBA (0x2A, 0x6F, 0x8F, 0xFF));

			if (s_pd21_trade_submode == 1)
			{
				int catCount = PD21_GetSchematicCatalogCount ();
				SetContextFont (TinyFontBold);
				t.align = ALIGN_LEFT; t.baseline.x = RES_SCALE (8); t.baseline.y = RES_SCALE (38);
				t.pStr = "11 ALIEN & PRECURSOR TECH";
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF));
				font_DrawText (&t);

				SetContextFont (TinyFont);
				t.align = ALIGN_RIGHT; t.baseline.x = SIS_SCREEN_WIDTH - RES_SCALE (8);
				t.pStr = "[T] TRADERS";
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0x5E, 0xEA, 0xD4, 0xFF));
				font_DrawText (&t);

				snprintf (lineBuf, sizeof lineBuf,
						"UNLOCKED: %d/%d  (ENTER: PLOT TO SELLER)",
						ftechCount, catCount);
				t.align = ALIGN_LEFT; t.baseline.x = RES_SCALE (8); t.baseline.y = RES_SCALE (49);
				t.pStr = lineBuf;
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0xE2, 0xE8, 0xF0, 0xFF));
				font_DrawText (&t);

				if (leadSel >= catCount)
					leadSel = catCount - 1;
				if (leadSel < 0)
					leadSel = 0;
				if (leadSel >= maxVis)
					startIdx = leadSel - maxVis + 1;

				for (i = 0; i < maxVis && (startIdx + i) < catCount; ++i)
				{
					int cIdx = startIdx + i;
					const PD21_SchematicCatalogRow *cr = PD21_GetSchematicCatalogRow (cIdx);
					BOOLEAN sel = (cIdx == leadSel);
					BOOLEAN owned = cr ? PD21_IsFactionTechUnlocked (cr->modId) : FALSE;
					BOOLEAN knowPri = (cr && cr->knowPrimary != 0u && PD15_HasKnowledge (cr->knowPrimary));
					BOOLEAN knowFb = (cr && cr->knowFallback != 0u && PD15_HasKnowledge (cr->knowFallback));
					BOOLEAN revealed = (owned || knowPri || knowFb);
					COORD ry = RES_SCALE (57 + i * 36);

					if (!cr)
						continue;

					box.corner.x = RES_SCALE (4);
					box.corner.y = ry;
					box.extent.width = SIS_SCREEN_WIDTH - RES_SCALE (8);
					box.extent.height = RES_SCALE (34);
					SetContextForeGroundColor (sel
							? BUILD_COLOR_RGBA (0x14, 0x24, 0x3A, 0xFF)
							: BUILD_COLOR_RGBA (0x08, 0x11, 0x22, 0xFF));
					DrawFilledRectangle (&box);
					PD12_DrawRectOutline (&box, sel
							? BUILD_COLOR_RGBA (0x5E, 0xEA, 0xD4, 0xFF)
							: BUILD_COLOR_RGBA (0x24, 0x3B, 0x5A, 0xFF));

					SetContextFont (TinyFontBold);
					t.align = ALIGN_LEFT; t.baseline.x = RES_SCALE (8); t.baseline.y = ry + RES_SCALE (8);
					if (revealed)
						snprintf (lineBuf, sizeof lineBuf, "%s%.29s",
								sel ? "> " : "  ", cr->modName);
					else
						snprintf (lineBuf, sizeof lineBuf, "%sSEALED SCHEMATIC #%02d",
								sel ? "> " : "  ", cIdx + 1);
					t.pStr = lineBuf;
					SetContextForeGroundColor (sel
							? BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF)
							: (revealed
									? BUILD_COLOR_RGBA (0x67, 0xE8, 0xF9, 0xFF)
									: BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF)));
					font_DrawText (&t);

					SetContextFont (TinyFont);
					t.align = ALIGN_RIGHT; t.baseline.x = SIS_SCREEN_WIDTH - RES_SCALE (8);
					if (owned)
					{
						t.pStr = "OWNED";
						SetContextForeGroundColor (BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF));
					}
					else if (revealed)
					{
						t.pStr = "KNOWN";
						SetContextForeGroundColor (BUILD_COLOR_RGBA (0x7D, 0xD3, 0xFC, 0xFF));
					}
					else
					{
						t.pStr = "RUMOR";
						SetContextForeGroundColor (BUILD_COLOR_RGBA (0x64, 0x74, 0x8B, 0xFF));
					}
					font_DrawText (&t);

					t.align = ALIGN_LEFT; t.baseline.x = RES_SCALE (8); t.baseline.y = ry + RES_SCALE (19);
					if (revealed)
						snprintf (lineBuf, sizeof lineBuf, "SPEC:   %.40s", cr->effectSummary);
					else
						snprintf (lineBuf, sizeof lineBuf, "CLASS:  %.40s", cr->sealedCategory);
					t.pStr = lineBuf;
					SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
					font_DrawText (&t);

					t.baseline.y = ry + RES_SCALE (29);
					if (knowPri || owned)
						snprintf (lineBuf, sizeof lineBuf, "SELLER: %.40s", cr->primarySellerSummary);
					else if (knowFb && cr->fallbackSellerSummary)
						snprintf (lineBuf, sizeof lineBuf, "SELLER: %.40s", cr->fallbackSellerSummary);
					else
						snprintf (lineBuf, sizeof lineBuf, "LEAD:   Ask Trader Krell / Frontier Rumors");
					t.pStr = lineBuf;
					SetContextForeGroundColor (revealed
							? BUILD_COLOR_RGBA (0xE2, 0xE8, 0xF0, 0xFF)
							: BUILD_COLOR_RGBA (0x64, 0x74, 0x8B, 0xFF));
					font_DrawText (&t);
				}
			}
			else
			{
				SetContextFont (TinyFontBold);
				t.align = ALIGN_LEFT; t.baseline.x = RES_SCALE (8); t.baseline.y = RES_SCALE (38);
				t.pStr = "DRIFT COMMODITIES & KITS";
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0x5E, 0xEA, 0xD4, 0xFF));
				font_DrawText (&t);

				SetContextFont (TinyFont);
				snprintf (lineBuf, sizeof lineBuf, "[T] TECH: %d/%d",
						ftechCount, PD21_FTECH_TOTAL);
				t.align = ALIGN_RIGHT; t.baseline.x = SIS_SCREEN_WIDTH - RES_SCALE (8);
				t.pStr = lineBuf;
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFB, 0xBF, 0x24, 0xFF));
				font_DrawText (&t);

				snprintf (lineBuf, sizeof lineBuf,
						"GLASS:%d  AMBER:%d  BRONZE:%d  PRISM:%d  PATCH:%d",
						PD21_GetCommodity (PD21_COM_VOID_GLASS),
						PD21_GetCommodity (PD21_COM_SPORE_AMBER),
						PD21_GetCommodity (PD21_COM_BELL_BRONZE),
						PD21_GetCommodity (PD21_COM_LATTICE_FILAMENT),
						PD21_GetCommodity (PD21_COM_HULL_PATCH));
				t.align = ALIGN_LEFT; t.baseline.x = RES_SCALE (8); t.baseline.y = RES_SCALE (49);
				t.pStr = lineBuf;
				SetContextForeGroundColor (BUILD_COLOR_RGBA (0xE2, 0xE8, 0xF0, 0xFF));
				font_DrawText (&t);

				if (tradeRowCount > 0)
				{
					if (leadSel >= tradeRowCount)
						leadSel = tradeRowCount - 1;
					if (leadSel < 0)
						leadSel = 0;
					if (leadSel >= maxVis)
						startIdx = leadSel - maxVis + 1;

					for (i = 0; i < maxVis && (startIdx + i) < tradeRowCount; ++i)
					{
						int rIdx = startIdx + i;
						const PD21_JournalTradeRow *tr = PD21_GetJournalTradeRow (tradeRows[rIdx]);
						BOOLEAN sel = (rIdx == leadSel);
						BOOLEAN hasTech = (tr && tr->techModA != 0);
						BOOLEAN techReady = hasTech
								&& PD21_IsFactionTechUnlocked (tr->techModA)
								&& (tr->techModB == 0 || PD21_IsFactionTechUnlocked (tr->techModB));
						COORD ry = RES_SCALE (57 + i * 36);

						if (!tr)
							continue;

						box.corner.x = RES_SCALE (4);
						box.corner.y = ry;
						box.extent.width = SIS_SCREEN_WIDTH - RES_SCALE (8);
						box.extent.height = RES_SCALE (34);
						SetContextForeGroundColor (sel
								? BUILD_COLOR_RGBA (0x14, 0x24, 0x3A, 0xFF)
								: BUILD_COLOR_RGBA (0x08, 0x11, 0x22, 0xFF));
						DrawFilledRectangle (&box);
						PD12_DrawRectOutline (&box, sel
								? BUILD_COLOR_RGBA (0x5E, 0xEA, 0xD4, 0xFF)
								: BUILD_COLOR_RGBA (0x24, 0x3B, 0x5A, 0xFF));

						SetContextFont (TinyFontBold);
						t.align = ALIGN_LEFT; t.baseline.x = RES_SCALE (8); t.baseline.y = ry + RES_SCALE (8);
						snprintf (lineBuf, sizeof lineBuf, "%s%.29s",
								sel ? "> " : "  ", tr->factionTitle);
						t.pStr = lineBuf;
						SetContextForeGroundColor (sel
								? BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF)
								: BUILD_COLOR_RGBA (0x67, 0xE8, 0xF9, 0xFF));
						font_DrawText (&t);

						SetContextFont (TinyFont);
						t.align = ALIGN_RIGHT; t.baseline.x = SIS_SCREEN_WIDTH - RES_SCALE (8);
						if (!hasTech)
						{
							t.pStr = "BARTER";
							SetContextForeGroundColor (BUILD_COLOR_RGBA (0x7D, 0xD3, 0xFC, 0xFF));
						}
						else if (techReady)
						{
							t.pStr = "TECH OK";
							SetContextForeGroundColor (BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF));
						}
						else
						{
							t.pStr = "LOCKED";
							SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFB, 0xBF, 0x24, 0xFF));
						}
						font_DrawText (&t);

						t.align = ALIGN_LEFT; t.baseline.x = RES_SCALE (8); t.baseline.y = ry + RES_SCALE (19);
						snprintf (lineBuf, sizeof lineBuf, "WANTS: %.41s", tr->wantsSummary);
						t.pStr = lineBuf;
						SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
						font_DrawText (&t);

						t.baseline.y = ry + RES_SCALE (29);
						snprintf (lineBuf, sizeof lineBuf, "GETS:  %.41s", tr->offersSummary);
						t.pStr = lineBuf;
						SetContextForeGroundColor (BUILD_COLOR_RGBA (0xE2, 0xE8, 0xF0, 0xFF));
						font_DrawText (&t);
					}
				}
			}
		}
	}

	/* Footer Controls Bar */
	box.corner.x = RES_SCALE (4); box.corner.y = RES_SCALE (168);
	box.extent.width = SIS_SCREEN_WIDTH - RES_SCALE (8);
	box.extent.height = SIS_SCREEN_HEIGHT - RES_SCALE (172);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x09, 0x13, 0x26, 0xFF));
	DrawFilledRectangle (&box);
	PD12_DrawRectOutline (&box, BUILD_COLOR_RGBA (0x1E, 0x4D, 0x6B, 0xFF));

	SetContextFont (TinyFont);
	t.align = ALIGN_CENTER;
	t.baseline.x = SIS_SCREEN_WIDTH / 2;
	t.baseline.y = RES_SCALE (178);
	if (page == 4 && (tradeRowCount > 0 || PD21_GetTotalCommoditiesHeld () > 0 || ftechCount > 0))
		t.pStr = "UP/DOWN: PICK | ENTER: PLOT | T: TECH/TRD";
	else if ((page == 2 && leadCount > 0) || (page == 3 && archCount > 0))
		t.pStr = "UP/DOWN: PICK  |  ENTER/SPACE: PLOT & GO";
	else if (page == 1 && foundCount > 0)
		t.pStr = "UP/DOWN: PICK  |  ENTER: PLOT  |  </>: PAGE";
	else if (page == 0 && cunningKnown)
		t.pStr = "ENTER: PLOT CUNNING  |  </>: NOTES & LEADS";
	else
		t.pStr = "< LEFT / RIGHT: SWITCH JOURNAL PAGE >";
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x7D, 0xD3, 0xFC, 0xFF));
	font_DrawText (&t);

	t.baseline.y = RES_SCALE (188);
	t.pStr = "1-5: PAGES     |   ESC / F: BACK TO MAP";
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
	font_DrawText (&t);

	UnbatchGraphics ();
}

static BOOLEAN
pd14_plot_and_jump_to_coords (int ux, int uy, char *outMsg, size_t outSz)
{
	POINT pt;
	STAR_DESC *sd;
	UNICODE sname[64] = "";

	if (ux <= 0 && uy <= 0)
		return FALSE;

	pt.x = (COORD)ux;
	pt.y = (COORD)uy;
	sd = FindStar (NULL, &pt, 15, 15);
	if (sd)
	{
		pt = sd->star_pt;
		GetClusterName (sd, sname);
	}

	cursorLoc = pt;
	GLOBAL (autopilot) = pt;
	if (zoomLevel > 0)
		mapOrigin = cursorLoc;
	PlayMenuSound (MENU_SOUND_SUCCESS);

	if (outMsg && outSz > 0)
	{
		if (sname[0])
			snprintf (outMsg, outSz, "COURSE PLOTTED -> %.26s", sname);
		else
			snprintf (outMsg, outSz, "COURSE PLOTTED -> %d.%d : %d.%d",
					pt.x / 10, pt.x % 10, pt.y / 10, pt.y % 10);
	}
	return TRUE;
}

static BOOLEAN
PD14_ShowFootprintsLog (char *outJumpMsg, size_t outJumpSz)
{
	int ticks = 0;
	int page = 0;
	int leadSel = 0;
	int clueSel = 0;
	int archSel = 0;
	int tradeSel = 0;
	int techSel = 0;
	BOOLEAN jumped = FALSE;

	s_pd21_trade_submode = 0;
	if (outJumpMsg && outJumpSz > 0)
		outJumpMsg[0] = '\0';

	FlushInput ();
	while (GetNextCharacter () != 0) {}

	PD14_RenderJournalPage (page, 0);
	DrawSISMessage ("CAPTAIN'S JOURNAL (1-5 PAGES)");

	while (!(GLOBAL (CurrentActivity) & CHECK_ABORT))
	{
		UniChar ch;
		int leadCount = PD15_GetStarLeadCount ();
		int archCount = PD15_GetDiscoveredArchiveCount ();
		int tradeRows[16];
		int tradeRowCount = pd21_collect_discovered_trade_rows (tradeRows, 16);
		int techCatCount = PD21_GetSchematicCatalogCount ();
		int foundClues[5];
		int foundCount = pd14_collect_discovered_clues (foundClues);
		BOOLEAN redraw = FALSE;
		int testAct = 0, testArg = 0;

		if (foundCount > 0 && clueSel >= foundCount)
			clueSel = foundCount - 1;
		else if (foundCount == 0)
			clueSel = 0;
		if (archCount > 0 && archSel >= archCount)
			archSel = archCount - 1;
		else if (archCount == 0)
			archSel = 0;
		if (tradeRowCount > 0 && tradeSel >= tradeRowCount)
			tradeSel = tradeRowCount - 1;
		else if (tradeRowCount == 0)
			tradeSel = 0;
		if (techSel >= techCatCount)
			techSel = techCatCount - 1;
		else if (techSel < 0)
			techSel = 0;

		UpdateInputState ();

		if (pd5_test_poll_starmap_action (&testAct, &testArg))
		{
			if (testAct == 9) /* switch journal page in autotest */
			{
				page = (testArg >= 0 && testArg < 5) ? testArg : ((page + 1) % 5);
				redraw = TRUE;
			}
			else if (testAct == 11) /* toggle 5:TRADE submode (0=TRADERS, 1=11 SCHEMATICS) */
			{
				page = 4;
				s_pd21_trade_submode = (testArg == 0 || testArg == 1)
						? testArg : (1 - s_pd21_trade_submode);
				redraw = TRUE;
			}
			else if (testAct == 10) /* jump & plot autopilot to lead index in autotest */
			{
				int ux = 0, uy = 0;
				int pick = (testArg >= 0 && testArg < leadCount) ? testArg : leadSel;
				if (leadCount > 0 && PD15_GetStarLeadByIndex (pick, NULL, &ux, &uy, NULL, NULL))
					jumped = pd14_plot_and_jump_to_coords (ux, uy, outJumpMsg, outJumpSz);
				break;
			}
			else if (testAct == 5)
				break;
		}

		if (ticks >= 4 && PulsedInputState.menu[KEY_MENU_CANCEL])
			break;

		if (ticks >= 4 && PulsedInputState.menu[KEY_MENU_LEFT])
		{
			page = (page + 4) % 5;
			PlayMenuSound (MENU_SOUND_MOVE);
			redraw = TRUE;
		}
		else if (ticks >= 4 && PulsedInputState.menu[KEY_MENU_RIGHT])
		{
			page = (page + 1) % 5;
			PlayMenuSound (MENU_SOUND_MOVE);
			redraw = TRUE;
		}
		else if (ticks >= 4 && page == 2 && leadCount > 0
				&& PulsedInputState.menu[KEY_MENU_UP])
		{
			leadSel = (leadSel + leadCount - 1) % leadCount;
			PlayMenuSound (MENU_SOUND_MOVE);
			redraw = TRUE;
		}
		else if (ticks >= 4 && page == 2 && leadCount > 0
				&& PulsedInputState.menu[KEY_MENU_DOWN])
		{
			leadSel = (leadSel + 1) % leadCount;
			PlayMenuSound (MENU_SOUND_MOVE);
			redraw = TRUE;
		}
		else if (ticks >= 4 && page == 3 && archCount > 0
				&& PulsedInputState.menu[KEY_MENU_UP])
		{
			archSel = (archSel + archCount - 1) % archCount;
			PlayMenuSound (MENU_SOUND_MOVE);
			redraw = TRUE;
		}
		else if (ticks >= 4 && page == 3 && archCount > 0
				&& PulsedInputState.menu[KEY_MENU_DOWN])
		{
			archSel = (archSel + 1) % archCount;
			PlayMenuSound (MENU_SOUND_MOVE);
			redraw = TRUE;
		}
		else if (ticks >= 4 && page == 4 && s_pd21_trade_submode == 1
				&& PulsedInputState.menu[KEY_MENU_UP])
		{
			techSel = (techSel + techCatCount - 1) % techCatCount;
			PlayMenuSound (MENU_SOUND_MOVE);
			redraw = TRUE;
		}
		else if (ticks >= 4 && page == 4 && s_pd21_trade_submode == 1
				&& PulsedInputState.menu[KEY_MENU_DOWN])
		{
			techSel = (techSel + 1) % techCatCount;
			PlayMenuSound (MENU_SOUND_MOVE);
			redraw = TRUE;
		}
		else if (ticks >= 4 && page == 4 && s_pd21_trade_submode == 0 && tradeRowCount > 0
				&& PulsedInputState.menu[KEY_MENU_UP])
		{
			tradeSel = (tradeSel + tradeRowCount - 1) % tradeRowCount;
			PlayMenuSound (MENU_SOUND_MOVE);
			redraw = TRUE;
		}
		else if (ticks >= 4 && page == 4 && s_pd21_trade_submode == 0 && tradeRowCount > 0
				&& PulsedInputState.menu[KEY_MENU_DOWN])
		{
			tradeSel = (tradeSel + 1) % tradeRowCount;
			PlayMenuSound (MENU_SOUND_MOVE);
			redraw = TRUE;
		}
		else if (ticks >= 4 && page == 1 && foundCount > 0
				&& PulsedInputState.menu[KEY_MENU_UP])
		{
			clueSel = (clueSel + foundCount - 1) % foundCount;
			PlayMenuSound (MENU_SOUND_MOVE);
			redraw = TRUE;
		}
		else if (ticks >= 4 && page == 1 && foundCount > 0
				&& PulsedInputState.menu[KEY_MENU_DOWN])
		{
			clueSel = (clueSel + 1) % foundCount;
			PlayMenuSound (MENU_SOUND_MOVE);
			redraw = TRUE;
		}
		BOOLEAN doSelect = (ticks >= 4 && PulsedInputState.menu[KEY_MENU_SELECT]) ? TRUE : FALSE;

		while ((ch = GetNextCharacter ()) != 0)
		{
			if (ch == '1') { page = 0; redraw = TRUE; }
			else if (ch == '2') { page = 1; redraw = TRUE; }
			else if (ch == '3') { page = 2; redraw = TRUE; }
			else if (ch == '4') { page = 3; redraw = TRUE; }
			else if (ch == '5') { page = 4; redraw = TRUE; }
			else if ((ch == 't' || ch == 'T') && page == 4)
			{
				s_pd21_trade_submode = 1 - s_pd21_trade_submode;
				PlayMenuSound (MENU_SOUND_MOVE);
				redraw = TRUE;
			}
			else if (ch == '\t') { page = (page + 1) % 5; redraw = TRUE; }
			else if (ticks >= 4 && (ch == '\r' || ch == '\n' || ch == ' '))
				doSelect = TRUE;
			else if (ch == 'f' || ch == 'F' || ch == 27)
				goto done_footprints;
		}

		if (doSelect)
		{
			if (page == 4 && s_pd21_trade_submode == 1)
			{
				const PD21_SchematicCatalogRow *cr = PD21_GetSchematicCatalogRow (techSel);
				BOOLEAN knowPri = (cr && cr->knowPrimary != 0u && PD15_HasKnowledge (cr->knowPrimary));
				BOOLEAN knowFb = (cr && cr->knowFallback != 0u && PD15_HasKnowledge (cr->knowFallback));
				int targetPlot = -1;
				if (knowPri && cr->plotPrimary >= 0)
					targetPlot = cr->plotPrimary;
				else if (knowFb && cr->plotFallback >= 0)
					targetPlot = cr->plotFallback;

				if (targetPlot >= 0)
				{
					POINT cp = plot_map[targetPlot].star_pt;
					jumped = pd14_plot_and_jump_to_coords (cp.x, cp.y, outJumpMsg, outJumpSz);
					break;
				}
				else
				{
					PlayMenuSound (MENU_SOUND_FAILURE);
					DrawSISMessage (knowPri || knowFb
							? "IN UNDER-SPACE (USE ABYSSAL SIPHON)"
							: "SELLER UNKNOWN (ASK KRELL / RUMORS)");
				}
			}
			else if (page == 4 && tradeRowCount > 0)
			{
				const PD21_JournalTradeRow *tr = PD21_GetJournalTradeRow (tradeRows[tradeSel]);
				if (tr && tr->plotId >= 0)
				{
					POINT cp = plot_map[tr->plotId].star_pt;
					jumped = pd14_plot_and_jump_to_coords (cp.x, cp.y, outJumpMsg, outJumpSz);
					break;
				}
				else if (tr && tr->fixedUx10 > 0)
				{
					jumped = pd14_plot_and_jump_to_coords (tr->fixedUx10, tr->fixedUy10, outJumpMsg, outJumpSz);
					break;
				}
				else
				{
					PlayMenuSound (MENU_SOUND_FAILURE);
					DrawSISMessage ("IN UNDER-SPACE (USE ABYSSAL SIPHON)");
				}
			}
			else if (page == 3 && archCount > 0)
			{
				int ux = 0, uy = 0;
				if (PD15_GetDiscoveredArchiveByIndex (archSel, NULL, NULL, NULL,
						&ux, &uy, NULL, NULL, NULL))
					jumped = pd14_plot_and_jump_to_coords (ux, uy, outJumpMsg, outJumpSz);
				break;
			}
			else if (page == 2 && leadCount > 0)
			{
				int ux = 0, uy = 0;
				if (PD15_GetStarLeadByIndex (leadSel, NULL, &ux, &uy, NULL, NULL))
					jumped = pd14_plot_and_jump_to_coords (ux, uy, outJumpMsg, outJumpSz);
				break;
			}
			else if (page == 1 && foundCount > 0)
			{
				const PD14ClueDef *cd = &kPD14MirrorClues[foundClues[clueSel]];
				POINT cp = plot_map[cd->plotId].star_pt;
				jumped = pd14_plot_and_jump_to_coords (cp.x, cp.y, outJumpMsg, outJumpSz);
				break;
			}
			else if (page == 0 && pd14_is_cunning_discovered ())
			{
				/* Plot course to Cunning only once the player has discovered it */
				POINT cp = plot_map[SUPOX_DEFINED].star_pt;
				jumped = pd14_plot_and_jump_to_coords (cp.x, cp.y, outJumpMsg, outJumpSz);
				break;
			}
		}

		if (redraw)
		{
			int sel = (page == 1) ? clueSel
					: ((page == 3) ? archSel
					: ((page == 4) ? (s_pd21_trade_submode == 1 ? techSel : tradeSel)
					: leadSel));
			PD14_RenderJournalPage (page, sel);
		}

		SleepThread (ONE_SECOND / 30);
		++ticks;
	}
done_footprints:
	FlushInput ();
	while (GetNextCharacter () != 0) {}
	return jumped;
}

static void
PD15_RenderStarMapLegend (void)
{
	RECT box, dot;
	DRECT dr;
	TEXT t;
	int i;
	static const char *const symLabels[6] = {
		"Alien Coordinate Lead (press N to jump)",
		"Your Star Bookmark (press P to toggle)",
		"Star Hushed / Extinguished by Stillness",
		"Unexplored Planetary Anomaly",
		"Supergiant Trade Star / Wonder World",
		"Previously Visited Star System"
	};
	static const char *const keyNames[6] = {
		"L / S",
		"B",
		"F",
		"N / P",
		"+ / -",
		"M / C"
	};
	static const char *const keyDesc[6] = {
		"Long-Range Scanner (planets, life, fuel)",
		"Drift Barter Price Ledger (Minerals & Tech)",
		"Captain's Journal (Story, Clues, Trade Hubs)",
		"Jump to Alien Lead / Pin Star Bookmark",
		"Zoom map in / out (0 resets full view)",
		"Switch map layers / toggle sector grid"
	};

	SetContext (SpaceContext);
	BatchGraphics ();

	box.corner.x = 0; box.corner.y = 0;
	box.extent.width = SIS_SCREEN_WIDTH;
	box.extent.height = SIS_SCREEN_HEIGHT;
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x04, 0x08, 0x14, 0xFF));
	DrawFilledRectangle (&box);
	PD12_DrawRectOutline (&box, BUILD_COLOR_RGBA (0x38, 0x98, 0xB8, 0xFF));

	/* Header */
	box.corner.x = RES_SCALE (4); box.corner.y = RES_SCALE (4);
	box.extent.width = SIS_SCREEN_WIDTH - RES_SCALE (8);
	box.extent.height = RES_SCALE (18);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x09, 0x13, 0x26, 0xFF));
	DrawFilledRectangle (&box);
	PD12_DrawRectOutline (&box, BUILD_COLOR_RGBA (0x1E, 0x4D, 0x6B, 0xFF));

	SetContextFont (TinyFontBold);
	t.align = ALIGN_CENTER;
	t.baseline.x = SIS_SCREEN_WIDTH / 2;
	t.baseline.y = RES_SCALE (16);
	t.CharCount = (COUNT)~0;
	t.pStr = "STARMAP LEGEND & CONTROLS";
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x5E, 0xEA, 0xD4, 0xFF));
	font_DrawText (&t);

	/* Map Symbols Box */
	box.corner.x = RES_SCALE (4); box.corner.y = RES_SCALE (25);
	box.extent.width = SIS_SCREEN_WIDTH - RES_SCALE (8);
	box.extent.height = RES_SCALE (72);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x07, 0x0D, 0x1E, 0xFF));
	DrawFilledRectangle (&box);
	PD12_DrawRectOutline (&box, BUILD_COLOR_RGBA (0x1E, 0x4D, 0x6B, 0xFF));

	SetContextFont (TinyFontBold);
	t.align = ALIGN_LEFT; t.baseline.x = RES_SCALE (9); t.baseline.y = RES_SCALE (34);
	t.pStr = "MAP SYMBOLS";
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF));
	font_DrawText (&t);

	SetContextFont (TinyFont);
	for (i = 0; i < 6; ++i)
	{
		COORD sy = RES_SCALE (43 + i * 9);
		COORD sx = RES_SCALE (14);

		if (i == 0)
		{
			/* Gold crosshair beacon */
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFD, 0xE0, 0x47, 0xFF));
			dot.corner.x = sx - RES_SCALE (2); dot.corner.y = sy - RES_SCALE (3);
			dot.extent.width = RES_SCALE (5); dot.extent.height = RES_SCALE (1);
			DrawFilledRectangle (&dot);
			dot.corner.x = sx; dot.corner.y = sy - RES_SCALE (5);
			dot.extent.width = RES_SCALE (1); dot.extent.height = RES_SCALE (5);
			DrawFilledRectangle (&dot);
		}
		else if (i == 1)
		{
			/* Green pin marker */
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF));
			dot.corner.x = sx - RES_SCALE (2); dot.corner.y = sy - RES_SCALE (4);
			dot.extent.width = RES_SCALE (4); dot.extent.height = RES_SCALE (4);
			DrawFilledRectangle (&dot);
		}
		else if (i == 2)
		{
			/* Violet hushed ring */
			dr.corner.x = sx - RES_SCALE (3); dr.corner.y = sy - RES_SCALE (6);
			dr.extent.width = RES_SCALE (6); dr.extent.height = RES_SCALE (6);
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xC0, 0x84, 0xFC, 0xFF));
			DrawOval (&dr, 0, IS_HD);
		}
		else if (i == 3)
		{
			/* Amber anomaly diamond */
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0xFB, 0xBF, 0x24, 0xFF));
			dot.corner.x = sx - RES_SCALE (1); dot.corner.y = sy - RES_SCALE (5);
			dot.extent.width = RES_SCALE (3); dot.extent.height = RES_SCALE (3);
			DrawFilledRectangle (&dot);
		}
		else if (i == 4)
		{
			/* Orange/Cyan trade & wonder */
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x22, 0xD3, 0xEE, 0xFF));
			dot.corner.x = sx - RES_SCALE (2); dot.corner.y = sy - RES_SCALE (4);
			dot.extent.width = RES_SCALE (4); dot.extent.height = RES_SCALE (3);
			DrawFilledRectangle (&dot);
		}
		else
		{
			/* Blue visited star */
			SetContextForeGroundColor (BUILD_COLOR_RGBA (0x93, 0xC5, 0xFD, 0xFF));
			dot.corner.x = sx - RES_SCALE (1); dot.corner.y = sy - RES_SCALE (4);
			dot.extent.width = RES_SCALE (3); dot.extent.height = RES_SCALE (3);
			DrawFilledRectangle (&dot);
		}

		t.baseline.x = RES_SCALE (24);
		t.baseline.y = sy;
		t.pStr = (UNICODE *)symLabels[i];
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0xE2, 0xE8, 0xF0, 0xFF));
		font_DrawText (&t);
	}

	/* Controls Box */
	box.corner.x = RES_SCALE (4); box.corner.y = RES_SCALE (100);
	box.extent.width = SIS_SCREEN_WIDTH - RES_SCALE (8);
	box.extent.height = RES_SCALE (72);
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x07, 0x0D, 0x1E, 0xFF));
	DrawFilledRectangle (&box);
	PD12_DrawRectOutline (&box, BUILD_COLOR_RGBA (0x1E, 0x4D, 0x6B, 0xFF));

	SetContextFont (TinyFontBold);
	t.align = ALIGN_LEFT; t.baseline.x = RES_SCALE (9); t.baseline.y = RES_SCALE (109);
	t.pStr = "STARMAP HOTKEYS";
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x7D, 0xD3, 0xFC, 0xFF));
	font_DrawText (&t);

	for (i = 0; i < 6; ++i)
	{
		COORD ky = RES_SCALE (118 + i * 9);
		SetContextFont (TinyFontBold);
		t.baseline.x = RES_SCALE (9); t.baseline.y = ky;
		t.pStr = (UNICODE *)keyNames[i];
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0x34, 0xD3, 0x99, 0xFF));
		font_DrawText (&t);

		SetContextFont (TinyFont);
		t.baseline.x = RES_SCALE (42);
		t.pStr = (UNICODE *)keyDesc[i];
		SetContextForeGroundColor (BUILD_COLOR_RGBA (0xE2, 0xE8, 0xF0, 0xFF));
		font_DrawText (&t);
	}

	/* Footer */
	SetContextFont (TinyFont);
	t.align = ALIGN_CENTER;
	t.baseline.x = SIS_SCREEN_WIDTH / 2;
	t.baseline.y = RES_SCALE (186);
	t.pStr = "PRESS ESC / SPACE / H TO RETURN";
	SetContextForeGroundColor (BUILD_COLOR_RGBA (0x94, 0xA3, 0xB8, 0xFF));
	font_DrawText (&t);

	UnbatchGraphics ();
}

static void
PD15_ShowStarMapLegend (void)
{
	int ticks = 0;

	FlushInput ();
	while (GetNextCharacter () != 0) {}

	PD15_RenderStarMapLegend ();
	DrawSISMessage ("STARMAP LEGEND & CONTROLS");

	while (!(GLOBAL (CurrentActivity) & CHECK_ABORT))
	{
		UniChar ch;
		int testAct = 0, testArg = 0;
		UpdateInputState ();
		if (pd5_test_poll_starmap_action (&testAct, &testArg))
		{
			if (testAct == 5 || testAct == 8)
				break;
		}
		if (ticks >= 4 && (PulsedInputState.menu[KEY_MENU_CANCEL]
				|| PulsedInputState.menu[KEY_MENU_SELECT]
				|| PulsedInputState.menu[KEY_MENU_SPECIAL]))
			break;
		while ((ch = GetNextCharacter ()) != 0)
		{
			if (ch == 'h' || ch == 'H' || ch == '?' || ch == 27 || ch == ' ' || ch == '\r' || ch == '\n')
				goto done_legend;
		}
		SleepThread (ONE_SECOND / 30);
		++ticks;
	}
done_legend:
	FlushInput ();
	while (GetNextCharacter () != 0) {}
}

static void
UpdateCursorLocation (int sx, int sy, const POINT *newpt)
{// Kruzen: ORIG_SIS_SCREEN_WIDTH/HEIGHT for viewport follows cursor mode
 // We're scaling the result of s.origin afterwards, but calculating
 // everything in SD values. So we can use max zoom in HD
	STAMP s;
	POINT pt;

	pt.x = ORIG_UNIVERSE_TO_DISPX(cursorLoc.x);
	pt.y = ORIG_UNIVERSE_TO_DISPY(cursorLoc.y);

	if (newpt)
	{	// absolute move
		sx = sy = 0;
		s.origin.x = ORIG_UNIVERSE_TO_DISPX (newpt->x);
		s.origin.y = ORIG_UNIVERSE_TO_DISPY (newpt->y);
		cursorLoc = *newpt;
	}
	else
	{	// incremental move
		s.origin.x = pt.x + sx;
		s.origin.y = pt.y + sy;
	}

	if (sx)
	{
		cursorLoc.x = ORIG_DISP_TO_UNIVERSEX (s.origin.x) - sx;
		while (ORIG_UNIVERSE_TO_DISPX (cursorLoc.x) == pt.x)
			cursorLoc.x += sx;
		
		if (cursorLoc.x < 0)
			cursorLoc.x = 0;
		else if (cursorLoc.x > MAX_X_UNIVERSE)
			cursorLoc.x = MAX_X_UNIVERSE;

		s.origin.x = ORIG_UNIVERSE_TO_DISPX (cursorLoc.x);
	}

	if (sy)
	{
		cursorLoc.y = ORIG_DISP_TO_UNIVERSEY (s.origin.y) + sy;
		while (ORIG_UNIVERSE_TO_DISPY(cursorLoc.y) == pt.y)
			cursorLoc.y -= sy;

		if (cursorLoc.y < 0)
			cursorLoc.y = 0;
		else if (cursorLoc.y > MAX_Y_UNIVERSE)
			cursorLoc.y = MAX_Y_UNIVERSE;

		s.origin.y = ORIG_UNIVERSE_TO_DISPY (cursorLoc.y);
	}

	
	if (s.origin.x < 0 || s.origin.y < 0
			|| s.origin.x >= ORIG_SIS_SCREEN_WIDTH 
			|| s.origin.y >= ORIG_SIS_SCREEN_HEIGHT)
	{
		mapOrigin = cursorLoc;
		DrawStarMap (0, NULL);
		
		s.origin.x = ORIG_UNIVERSE_TO_DISPX (cursorLoc.x);
		s.origin.y = ORIG_UNIVERSE_TO_DISPY (cursorLoc.y);
	}
	else
	{
		BatchGraphics ();
		EraseCursor (RES_SCALE (pt.x), RES_SCALE (pt.y));
		DrawCursor (RES_SCALE (s.origin.x), RES_SCALE (s.origin.y));
		flashCurrentLocation (NULL, TRUE);
		UnbatchGraphics ();
	}
}

#define CURSOR_INFO_BUFSIZE 256

int starIndex (POINT starPt)
{
	COUNT i;

	for (i = 0; i <= NUM_SOLAR_SYSTEMS; i++)
	{
		if (star_array[i].star_pt.x == starPt.x
			&& star_array[i].star_pt.y == starPt.y)
			break;
	}
	return i;
}

static void
UpdateCursorInfo (UNICODE *prevbuf)
{
	UNICODE buf[CURSOR_INFO_BUFSIZE] = "";
	POINT pt;
	STAR_DESC *SDPtr;
	STAR_DESC *BestSDPtr;

	if (which_starmap == NORMAL_STARMAP)
	{	// "(Star Search: F6 | Toggle Maps: F7)"
		utf8StringCopy (buf, sizeof (buf), GAME_STRING (
				FEEDBACK_STRING_BASE + 2
				+ (is3DO (optWhichFonts) || IS_PAD)));
	}
	else
		utf8StringCopy (buf, sizeof (buf),
				GAME_STRING (FEEDBACK_STRING_BASE + 3 + which_starmap));

	pt.x = UNIVERSE_TO_DISPX (cursorLoc.x);
	pt.y = UNIVERSE_TO_DISPY (cursorLoc.y);

	SDPtr = BestSDPtr = 0;
	while ((SDPtr = FindStar (SDPtr, &cursorLoc,
			PD5_HAS (PD5_IN_UNDERSPACE) ? 260 : 75,
			PD5_HAS (PD5_IN_UNDERSPACE) ? 260 : 75)))
	{
		COORD sx = UNIVERSE_TO_DISPX (SDPtr->star_pt.x);
		COORD sy = UNIVERSE_TO_DISPY (SDPtr->star_pt.y);
		BOOLEAN hit = PD5_HAS (PD5_IN_UNDERSPACE)
				? (abs (sx - pt.x) <= RES_SCALE (6) && abs (sy - pt.y) <= RES_SCALE (6))
				: (sx == pt.x && sy == pt.y);
		if (hit && (BestSDPtr == 0
				|| STAR_TYPE (SDPtr->Type) >= STAR_TYPE (BestSDPtr->Type)))
			BestSDPtr = SDPtr;
	}

	if (BestSDPtr)
	{
		// JMS: For masking the names of QS portals not yet entered.
		BYTE whichPortal = BestSDPtr->Postfix - 133;

		// A star is near the cursor:
		// Snap cursor onto star (skip magnetic pull in Under-Space so cursor never gets trapped)
		if (!PD5_HAS (PD5_IN_UNDERSPACE)
				|| (UNIVERSE_TO_DISPX (BestSDPtr->star_pt.x) == pt.x
				&& UNIVERSE_TO_DISPY (BestSDPtr->star_pt.y) == pt.y))
			cursorLoc = BestSDPtr->star_pt;
		
		if (PD5_HAS (PD5_IN_UNDERSPACE))
		{
			switch (BestSDPtr->Index)
			{
				case 0:
					utf8StringCopy (buf, sizeof (buf), "RETURN RIFT (TO HYPERSPACE)");
					break;
				case 1:
					utf8StringCopy (buf, sizeof (buf),
							PD5_HAS (PD5_TETHER_ALPHA_BROKEN)
							? "TETHER ALPHA - SHATTERED"
							: "ABYSSAL TETHER ALPHA - ACTIVE");
					break;
				case 2:
					utf8StringCopy (buf, sizeof (buf),
							PD5_HAS (PD5_TETHER_BETA_BROKEN)
							? "TETHER BETA - SHATTERED"
							: "ABYSSAL TETHER BETA - ACTIVE");
					break;
				case 3:
					utf8StringCopy (buf, sizeof (buf),
							PD5_HAS (PD5_TETHER_GAMMA_BROKEN)
							? "TETHER GAMMA - SHATTERED"
							: "ABYSSAL TETHER GAMMA - ACTIVE");
					break;
				case 4:
					utf8StringCopy (buf, sizeof (buf), "ORZ SMILING GATE (TO REEF)");
					break;
				case 5:
					utf8StringCopy (buf, sizeof (buf), "STILLNESS GATE (TO PLUMBLINE)");
					break;
				case 6:
					if (GET_GAME_STATE (CHMMR_BOMB_STATE) == 3 && PD5_TETHERS_COUNT () >= 3)
						utf8StringCopy (buf, sizeof (buf), "TRUE THRESHOLD HEART - OPEN!");
					else
						snprintf (buf, sizeof (buf), "THRESHOLD HEART (%d/3 TETHERS)",
								(int)PD5_TETHERS_COUNT ());
					break;
				case 7:
					utf8StringCopy (buf, sizeof (buf),
							PD8_HAS (PD11_PRECURSOR_MET)
							? "AMBER SANCTUARY - ARCHON BLESSED"
							: "AMBER SANCTUARY (PRECURSOR ARCHON)");
					break;
				case 8:
					utf8StringCopy (buf, sizeof (buf),
							(PD16_GET_FIELD (PD20_UNDERTOW_SHIFT, PD20_UNDERTOW_MASK) != PD20_UNDERTOW_UNMET)
							? "UNDERTOW TOLL-COURT - WRIT GRANTED"
							: "UNDERTOW TOLL-COURT (MAGISTRATE VERO)");
					break;
				case 9:
					utf8StringCopy (buf, sizeof (buf),
							PD16_HAS (PD20_FIFTH_LAMP_CLAIM)
							? "DROWNED FIFTH LAMP - RECOVERED"
							: "DROWNED FIFTH LAMP (CONCORD RELIC)");
					break;
				case 10:
					utf8StringCopy (buf, sizeof (buf),
							PD16_HAS (PD20_GRAVEYARD_VISITED)
							? "THE AMBER GRAVEYARD - LOOP-ONE VIGIL"
							: "THE AMBER GRAVEYARD (LOOP-ONE WRECK)");
					break;
				default:
					utf8StringCopy (buf, sizeof (buf), "UNDER-SPACE ANOMALY");
					break;
			}
		}
		else if (GET_GAME_STATE(ARILOU_SPACE_SIDE) >= 2
				&& !(GET_GAME_STATE (KNOW_QS_PORTAL) & (1 << whichPortal)))
			// "UNKNOWN" string
			utf8StringCopy (buf, sizeof (buf),
					GAME_STRING (STAR_STRING_BASE + 132));
		else if (GET_GAME_STATE(ARILOU_SPACE_SIDE) < 2 ||
				whichPortal == NUM_HYPER_VORTICES)
		{
			// Hyperspace side, or Arilou homeworld name once known:
			// always display the clean star name without quest clutter.
			GetClusterName (BestSDPtr, buf);
		}
		else
		{
			// Use whichPortal (based on the Postfix of the star) to determine
			// which portal_map entity this maps to and pull the nearest star.
			// We then use that to construct the exit point name.
			// This means quasi star array must have rigidly ordered Postfix.
			// portal_map[whichPortal].star_pt - coords of the exit
			//                  nearest_star - STAR_DESC* of nearest constell.
			UNICODE starnameBuf[CURSOR_INFO_BUFSIZE] = "";
			utf8StringCopy (starnameBuf, sizeof (starnameBuf), GAME_STRING
					(portal_map[whichPortal].nearest_star->Postfix));
			// Abbreviate names longer than 11 at the 10th (or less)
			// non-vowel character.
			if (strlen (starnameBuf) > 11)
			{
				COUNT i;
				for (i = 9; i > 5; i--)
					if (starnameBuf[i] != 'a' && starnameBuf[i] != 'e' &&
							starnameBuf[i] != 'i' && starnameBuf[i] != 'o' &&
							starnameBuf[i] != 'u' && starnameBuf[i] != 'y')
						break;
				starnameBuf[i + 1] = '.';
				starnameBuf[i + 2] = '\0';
			}
			snprintf (buf, sizeof (buf),
					"%c: To %05.1f : %05.1f (Near %.12s)",
					'A' + whichPortal,
					(float) portal_map[whichPortal].star_pt.x / 10,
					(float) portal_map[whichPortal].star_pt.y / 10,
					starnameBuf);
		}
	}
	else
	{	// No star found. Reset the coordinates to the cursor's location
		// Kruzen: bucket to avoid cursor misplacement due to
		// asymmetric DISP_TO_UNIVERSE functions
		COORD bucket;

		bucket = DISP_TO_UNIVERSEX (pt.x);
		if (bucket < 0)
			cursorLoc.x = 0;
		else if (bucket > MAX_X_UNIVERSE)
			cursorLoc.x = MAX_X_UNIVERSE;
		bucket = DISP_TO_UNIVERSEY (pt.y);
		if (bucket < 0)
			cursorLoc.y = 0;
		else if (bucket > MAX_Y_UNIVERSE)
			cursorLoc.y = MAX_Y_UNIVERSE;
	}

	if (GET_GAME_STATE (ARILOU_SPACE) && !PD5_HAS (PD5_IN_UNDERSPACE))
	{
		POINT ari_pt;

		if (GET_GAME_STATE (ARILOU_SPACE_SIDE) <= 1)
		{
			ari_pt = plot_map[ARILOU_DEFINED].star_pt;
		}
		else
		{
			ari_pt.x = QUASI_SPACE_X;
			ari_pt.y = QUASI_SPACE_Y;
		}

		if (UNIVERSE_TO_DISPX (ari_pt.x) == pt.x
				&& UNIVERSE_TO_DISPY (ari_pt.y) == pt.y)
		{
			cursorLoc = ari_pt;
			utf8StringCopy (buf, sizeof (buf),
					GAME_STRING (STAR_STRING_BASE + 132));
		}
	}

	DrawHyperCoords (cursorLoc);
	if (strcmp (buf, prevbuf) != 0)
	{
		strcpy (prevbuf, buf);
		
		// Cursor is on top of a star. Display its name.
		if (BestSDPtr)
		{
			if (!PD5_HAS (PD5_IN_UNDERSPACE)
					&& GET_GAME_STATE (ARILOU_SPACE_SIDE) <= 1
					&& PD5_IsStarDimmedBySilence (BestSDPtr))
			{
				UNICODE dimBuf[CURSOR_INFO_BUFSIZE] = "";
				utf8StringCopy (dimBuf, sizeof (dimBuf), buf);
				snprintf (buf, sizeof buf, "%.230s %s", dimBuf,
						PD14_IsHushedHomeworld (BestSDPtr) ? "(HUSHED)" : "(STATIC)");
			}
			else if (!PD5_HAS (PD5_IN_UNDERSPACE)
					&& GET_GAME_STATE (ARILOU_SPACE_SIDE) <= 1)
			{
				int astrolabeLvl = PD8_GetAstrolabeLevel ();
				int dSlot = PD9_GetDiamondStarSlot (BestSDPtr);
				int bSlot = PD9_GetBlackStarSlot (BestSDPtr);
				int hKind = PD9_WONDER_NONE;
				BOOLEAN hinted = PD9_IsStarHinted (BestSDPtr, &hKind);
				BOOLEAN astDetected = FALSE;
				if (astrolabeLvl >= 2 && !hinted)
				{
					POINT shipPt;
					if (!inHQSpace () && CurStarDescPtr)
						shipPt = CurStarDescPtr->star_pt;
					else
					{
						shipPt.x = LOGX_TO_UNIVERSE (GLOBAL_SIS (log_x));
						shipPt.y = LOGY_TO_UNIVERSE (GLOBAL_SIS (log_y));
					}
					astDetected = PD9_IsStarDetectedByAstrolabe (BestSDPtr, shipPt, &hKind);
				}

				if (dSlot >= 0 && PD9_IsDiamondFound (dSlot))
				{
					UNICODE wBuf[CURSOR_INFO_BUFSIZE] = "";
					utf8StringCopy (wBuf, sizeof (wBuf), buf);
					snprintf (buf, sizeof buf, "%.225s (DIAMOND)", wBuf);
				}
				else if (bSlot >= 0 && PD9_IsBlackFound (bSlot))
				{
					UNICODE wBuf[CURSOR_INFO_BUFSIZE] = "";
					utf8StringCopy (wBuf, sizeof (wBuf), buf);
					snprintf (buf, sizeof buf, "%.225s (BLACK)", wBuf);
				}
				else if ((hinted || astDetected) && hKind == PD9_WONDER_DIAMOND)
				{
					UNICODE wBuf[CURSOR_INFO_BUFSIZE] = "";
					utf8StringCopy (wBuf, sizeof (wBuf), buf);
					snprintf (buf, sizeof buf, "%.215s (ANOMALY: CRYSTAL?)", wBuf);
				}
				else if ((hinted || astDetected) && hKind == PD9_WONDER_BLACK)
				{
					UNICODE wBuf[CURSOR_INFO_BUFSIZE] = "";
					utf8StringCopy (wBuf, sizeof (wBuf), buf);
					snprintf (buf, sizeof buf, "%.215s (ANOMALY: VOID?)", wBuf);
				}
				else if (astDetected && hKind == PD9_WONDER_RAINBOW)
				{
					UNICODE wBuf[CURSOR_INFO_BUFSIZE] = "";
					utf8StringCopy (wBuf, sizeof (wBuf), buf);
					snprintf (buf, sizeof buf, "%.215s (ANOMALY: PRISM?)", wBuf);
				}
				else if (astrolabeLvl >= 1
						&& STAR_TYPE (BestSDPtr->Type) == SUPER_GIANT_STAR)
				{
					UNICODE wBuf[CURSOR_INFO_BUFSIZE] = "";
					utf8StringCopy (wBuf, sizeof (wBuf), buf);
					snprintf (buf, sizeof buf, "%.218s (SUPERGIANT)", wBuf);
				}
				else if (optShowVisitedStars
						&& isStarMarked (starIndex (BestSDPtr->star_pt),
							"VISITED"))
				{
					UNICODE visBuf[CURSOR_INFO_BUFSIZE] = "";

					utf8StringCopy (visBuf, sizeof (visBuf), buf);
					snprintf (buf, sizeof buf, "%c %.251s %c", '(', visBuf, ')');
				}
			}
			else if (optShowVisitedStars
					&& !PD5_HAS (PD5_IN_UNDERSPACE)
					&& isStarMarked (starIndex (BestSDPtr->star_pt),
						"VISITED"))
			{
				UNICODE visBuf[CURSOR_INFO_BUFSIZE] = "";

				utf8StringCopy (visBuf, sizeof (visBuf), buf);
				// This is how you get rid of compiler warnings over string
				// length:  %.30s where "30" is a limit.  Enjoy. ~JSD~
				snprintf (buf, sizeof buf, "%c %.251s %c", '(', visBuf, ')');
			}

			DrawSISMessage (buf);
		}
		// Cursor is elsewhere.
		else
		{
			// In HS, display default star search button name (or Pale Drift Moral Clock / Astrolabe).
			if (GET_GAME_STATE (ARILOU_SPACE_SIDE) <= 1)
			{
				CONTEXT OldContext;
				int astrolabeLvl = PD8_GetAstrolabeLevel ();
				OldContext = SetContext (OffScreenContext);
				
				if (which_starmap == WAR_ERA_STARMAP)
					SetContextForeGroundColor (
							BUILD_COLOR (
								MAKE_RGB15 (0x18, 0x00, 0x00), 0x00));
				else
					SetContextForeGroundColor (
							BUILD_COLOR (
								MAKE_RGB15 (0x0E, 0xA7, 0xD9), 0x00));
						
				if (which_starmap == NORMAL_STARMAP)
				{
					if (PD5_GetSilenceCount () > 0)
					{
						snprintf (buf, sizeof buf, "DARK STARS: %d/12   ECHO: %d/10",
								PD5_GetSilenceCount (), PD5_GetEchoLevel ());
					}
					else if (astrolabeLvl >= 2)
					{
						snprintf (buf, sizeof buf, "SCANNER MK II: 240 LY RANGE");
					}
					else if (astrolabeLvl == 1)
					{
						snprintf (buf, sizeof buf, "SCANNER MK I: 180 LY RANGE");
					}
				}
				DrawSISMessageEx (buf, -1, -1, DSME_MYCOLOR);
				SetContext (OldContext);
			}
			else
			{	// In QS or Under-Space, display realm title
				strcpy (buf, PD5_HAS (PD5_IN_UNDERSPACE)
						? "UNDER-SPACE (BELOW)"
						: GAME_STRING (NAVIGATION_STRING_BASE + 1));
				DrawSISMessage (buf);
			}
		}
	}
}

static unsigned int
FuelRequired (void)
{
	return FuelRequiredTo (cursorLoc);
}

static void
UpdateFuelRequirement (void)
{
	UNICODE buf[80];
	COUNT fuel_required = FuelRequired();

	sprintf (buf, "%s %u.%u",
			GAME_STRING (NAVIGATION_STRING_BASE + 4),
			fuel_required / FUEL_TANK_SCALE,
			(fuel_required % FUEL_TANK_SCALE) / 10);

	DrawStatusMessage (buf);
}

#define STAR_SEARCH_BUFSIZE 256

typedef struct starsearch_state
{
	// TODO: pMS field is probably not needed anymore
	MENU_STATE *pMS;
	UNICODE Text[STAR_SEARCH_BUFSIZE];
	UNICODE LastText[STAR_SEARCH_BUFSIZE];
	DWORD LastChangeTime;
	int FirstIndex;
	int CurIndex;
	int LastIndex;
	BOOLEAN SingleClust;
	BOOLEAN SingleMatch;
	UNICODE Buffer[STAR_SEARCH_BUFSIZE];
	const UNICODE *Prefix;
	const UNICODE *Cluster;
	int PrefixLen;
	int ClusterLen;
	int ClusterPos;
	int SortedStars[NUM_SOLAR_SYSTEMS];
} STAR_SEARCH_STATE;

static int
compStarName (const void *ptr1, const void *ptr2)
{
	int index1;
	int index2;

	index1 = *(const int *) ptr1;
	index2 = *(const int *) ptr2;
	if (star_array[index1].Postfix != star_array[index2].Postfix)
	{
		return utf8StringCompare (GAME_STRING (star_array[index1].Postfix),
				GAME_STRING (star_array[index2].Postfix));
	}

	if (star_array[index1].Prefix < star_array[index2].Prefix)
		return -1;
	
	if (star_array[index1].Prefix > star_array[index2].Prefix)
		return 1;

	return 0;
}

static void
SortStarsOnName (STAR_SEARCH_STATE *pSS)
{
	int i;
	int *sorted = pSS->SortedStars;

	for (i = 0; i < NUM_SOLAR_SYSTEMS; i++)
		sorted[i] = i;

	qsort (sorted, NUM_SOLAR_SYSTEMS, sizeof (int), compStarName);
}

static void
SplitStarName (STAR_SEARCH_STATE *pSS)
{
	UNICODE *buf = pSS->Buffer;
	UNICODE *next;
	UNICODE *sep = NULL;

	pSS->Prefix = 0;
	pSS->PrefixLen = 0;
	pSS->Cluster = 0;
	pSS->ClusterLen = 0;
	pSS->ClusterPos = 0;

	// skip leading space
	for (next = buf; *next != '\0' &&
			getCharFromString ((const UNICODE **)&next)
				== (isPC (optWhichFonts) ? UNICHAR_SPACE : UNICHAR_TAB);
			buf = next)
		;
	if (*buf == '\0')
	{	// no text
		return;
	}

	pSS->Prefix = buf;

	// See if player gave a prefix
	for (buf = next; *next != '\0' &&
			getCharFromString ((const UNICODE **)&next)
				!= (isPC (optWhichFonts) ? UNICHAR_SPACE : UNICHAR_TAB);
			buf = next)
		;
	if (*buf != '\0')
	{	// found possibly separating ' '
		sep = buf;
		// skip separating space
		for (buf = next; *next != '\0' &&
				getCharFromString ((const UNICODE **)&next)
					== (isPC (optWhichFonts) ? UNICHAR_SPACE
						: UNICHAR_TAB);
				buf = next)
			;
	}

	if (*buf == '\0')
	{	// reached the end -- cluster only
		pSS->Cluster = pSS->Prefix;
		pSS->ClusterLen = utf8StringCount (pSS->Cluster);
		pSS->ClusterPos = utf8StringCountN (pSS->Buffer, pSS->Cluster);
		pSS->Prefix = 0;
		return;
	}

	// consider the rest cluster name (whatever there is)
	pSS->Cluster = buf;
	pSS->ClusterLen = utf8StringCount (pSS->Cluster);
	pSS->ClusterPos = utf8StringCountN (pSS->Buffer, pSS->Cluster);
	*sep = '\0'; // split
	pSS->PrefixLen = utf8StringCount (pSS->Prefix);
}

static inline int
SkipStarCluster (int *sortedStars, int istar)
{
	int Postfix = star_array[sortedStars[istar]].Postfix;

	for (++istar; istar < NUM_SOLAR_SYSTEMS &&
			star_array[sortedStars[istar]].Postfix == Postfix;
			++istar)
		;
	return istar;
}

static int
FindNextStarIndex (STAR_SEARCH_STATE *pSS, int from, BOOLEAN WithinClust)
{
	int i;

	if (!pSS->Cluster)
		return -1; // nothing to search for

	for (i = from; i < NUM_SOLAR_SYSTEMS; ++i)
	{
		STAR_DESC *SDPtr = &star_array[pSS->SortedStars[i]];
		UNICODE FullName[STAR_SEARCH_BUFSIZE];
		UNICODE *ClusterName = GAME_STRING (SDPtr->Postfix);
		const UNICODE *sptr;
		const UNICODE *dptr;
		int dlen;
		int c;
		
		dlen = utf8StringCount (ClusterName);
		if (pSS->ClusterLen > dlen)
		{	// no match, skip the rest of cluster
			i = SkipStarCluster (pSS->SortedStars, i) - 1;
			continue;
		}

		for (c = 0, sptr = pSS->Cluster, dptr = ClusterName;
				c < pSS->ClusterLen; ++c)
		{
			UniChar sc = getCharFromString (&sptr);
			UniChar dc = getCharFromString (&dptr);

			if (UniChar_toUpper (sc) != UniChar_toUpper (dc))
				break;
		}

		if (c < pSS->ClusterLen)
		{	// no match here, skip the rest of cluster
			i = SkipStarCluster (pSS->SortedStars, i) - 1;
			continue;
		}

		if (pSS->Prefix && !SDPtr->Prefix)
			// we were given a prefix but found a singular star;
			// that is a no match
			continue;

		if (WithinClust)
			// searching within clusters; any prefix is a match
			break;

		if (!pSS->Prefix)
		{	// searching for cluster name only
			// return only the first stars in a cluster
			if (i == 0 || SDPtr->Postfix !=
					star_array[pSS->SortedStars[i - 1]].Postfix)
			{	// found one
				break;
			}
			else
			{	// another star in the same cluster, skip cluster
				i = SkipStarCluster (pSS->SortedStars, i) - 1;
				continue;
			}
		}

		// check prefix
		GetClusterName (SDPtr, FullName);
		dlen = utf8StringCount (FullName);
		if (pSS->PrefixLen > dlen)
			continue;

		for (c = 0, sptr = pSS->Prefix, dptr = FullName;
				c < pSS->PrefixLen; ++c)
		{
			UniChar sc = getCharFromString (&sptr);
			UniChar dc = getCharFromString (&dptr);

			if (UniChar_toUpper (sc) != UniChar_toUpper (dc))
				break;
		}

		if (c >= pSS->PrefixLen)
			break; // found one
	}

	return (i < NUM_SOLAR_SYSTEMS) ? i : -1;
}

static void
DrawMatchedStarName (TEXTENTRY_STATE *pTES)
{
	STAR_SEARCH_STATE *pSS = (STAR_SEARCH_STATE *) pTES->CbParam;
	UNICODE buf[STAR_SEARCH_BUFSIZE] = "";
	SIZE ExPos = 0;
	SIZE CurPos = -1;
	STAR_DESC *SDPtr = &star_array[pSS->SortedStars[pSS->CurIndex]];
	COUNT flags;

	if (pSS->SingleClust || pSS->SingleMatch)
	{	// draw full star name
		GetClusterName (SDPtr, buf);
		ExPos = -1;
		flags = DSME_SETFR;
	}
	else
	{	// draw substring match
		UNICODE *pstr = buf;

		strcpy (pstr, pSS->Text);
		ExPos = pSS->ClusterPos;
		pstr = skipUTF8Chars (pstr, pSS->ClusterPos);

		strcpy (pstr, GAME_STRING (SDPtr->Postfix));
		ExPos += pSS->ClusterLen;
		CurPos = pTES->CursorPos;

		flags = DSME_CLEARFR;
		if (pTES->JoystickMode)
			flags |= DSME_BLOCKCUR;
	}
	
	DrawSISMessageEx (buf, CurPos, ExPos, flags);
	DrawHyperCoords (cursorLoc);
}

static void
MatchNextStar (STAR_SEARCH_STATE *pSS, BOOLEAN Reset)
{
	if (Reset)
		pSS->FirstIndex = -1; // reset cache
	
	if (pSS->FirstIndex < 0)
	{	// first time after changes
		pSS->CurIndex = -1;
		pSS->LastIndex = -1;
		pSS->SingleClust = FALSE;
		pSS->SingleMatch = FALSE;
		strcpy (pSS->Buffer, pSS->Text);
		SplitStarName (pSS);
	}

	pSS->CurIndex = FindNextStarIndex (pSS, pSS->CurIndex + 1,
			pSS->SingleClust);
	if (pSS->FirstIndex < 0) // first search
		pSS->FirstIndex = pSS->CurIndex;
	
	if (pSS->CurIndex >= 0)
	{	// remember as last (searching forward-only)
		pSS->LastIndex = pSS->CurIndex;
	}
	else
	{	// wrap around
		pSS->CurIndex = pSS->FirstIndex;

		if (pSS->FirstIndex == pSS->LastIndex && pSS->FirstIndex != -1)
		{
			if (!pSS->Prefix)
			{	// only one cluster matching
				pSS->SingleClust = TRUE;
			}
			else
			{	// exact match
				pSS->SingleMatch = TRUE;
			}
		}
	}
}

static BOOLEAN
OnStarNameChange (TEXTENTRY_STATE *pTES)
{
	STAR_SEARCH_STATE *pSS = (STAR_SEARCH_STATE *) pTES->CbParam;
	COUNT flags;
	BOOLEAN ret = TRUE;

	if (strcmp (pSS->Text, pSS->LastText) != 0)
	{	// string changed
		pSS->LastChangeTime = GetTimeCounter ();
		strcpy (pSS->LastText, pSS->Text);
		
		// reset the search
		MatchNextStar (pSS, TRUE);
	}

	if (pSS->CurIndex < 0)
	{	// nothing found
		if (pSS->Text[0] == '\0')
			flags = DSME_SETFR;
		else
			flags = DSME_CLEARFR;
		if (pTES->JoystickMode)
			flags |= DSME_BLOCKCUR;

		ret = DrawSISMessageEx (pSS->Text, pTES->CursorPos, -1, flags);
	}
	else
	{
		STAR_DESC *SDPtr;

		// move the cursor to the found star
		SDPtr = &star_array[pSS->SortedStars[pSS->CurIndex]];
		UpdateCursorLocation (0, 0, &SDPtr->star_pt);

		DrawMatchedStarName (pTES);
		UpdateFuelRequirement ();
	}

	return ret;
}

static BOOLEAN
OnStarNameFrame (TEXTENTRY_STATE *pTES)
{
	STAR_SEARCH_STATE *pSS = (STAR_SEARCH_STATE *) pTES->CbParam;

	if (PulsedInputState.menu[KEY_MENU_NEXT])
	{	// search for next match
		STAR_DESC *SDPtr;

		MatchNextStar (pSS, FALSE);

		if (pSS->CurIndex < 0)
		{	// nothing found
			if (PulsedInputState.menu[KEY_MENU_NEXT])
				PlayMenuSound (MENU_SOUND_FAILURE);
			return TRUE;
		}

		// move the cursor to the found star
		SDPtr = &star_array[pSS->SortedStars[pSS->CurIndex]];
		UpdateCursorLocation (0, 0, &SDPtr->star_pt);

		DrawMatchedStarName (pTES);
		UpdateFuelRequirement ();
	}

	flashCurrentLocation (NULL, FALSE);

	SleepThread (ONE_SECOND / 30);
	
	return TRUE;
}

BOOLEAN
coords_only (UNICODE *s)
{
	BYTE i, count = 0;
	BYTE countD = 0, countC = 0;
	BYTE j = (BYTE)strlen (s);
	//const char *pattern = "^\d*(\.\d+)?:\d*(\.\d+)?$";

	for (i = 0; i < j; i++)
	{
		if (s[i] == '.')
		{
			count++;
			countD++;
		}
		else if (s[i] == ':')
		{
			count++;
			countC++;
		}
		else if (isdigit (s[i]) == 0)
			return FALSE;
		else
			count++;
	}
	return i == j && countD <= 2 && countC == 1;
}

static BOOLEAN
DoStarSearch (MENU_STATE *pMS)
{
	TEXTENTRY_STATE tes;
	STAR_SEARCH_STATE *pss;
	BOOLEAN success;

	pss = HMalloc (sizeof (*pss));
	if (!pss)
		return FALSE;

	DrawSISMessageEx ("", 0, 0, DSME_SETFR);

	TextEntry3DO = (BOOLEAN)is3DO (optWhichFonts);

	pss->pMS = pMS;
	pss->LastChangeTime = 0;
	pss->Text[0] = '\0';
	pss->LastText[0] = '\0';
	pss->FirstIndex = -1;
	SortStarsOnName (pss);

	// text entry setup
	tes.Initialized = FALSE;
	tes.BaseStr = pss->Text;
	tes.MaxSize = sizeof (pss->Text);
	tes.CursorPos = 0;
	tes.CbParam = pss;
	tes.ChangeCallback = OnStarNameChange;
	tes.FrameCallback = OnStarNameFrame;

	SetMenuSounds (MENU_SOUND_ARROWS, MENU_SOUND_SELECT);
	SetDefaultMenuRepeatDelay ();
	success = DoTextEntry (&tes);

	if (coords_only (tes.BaseStr))
	{
		POINT coord;

		coord.x = (COORD)(atof (strtok (tes.BaseStr, ":")) * 10);
		coord.y = (COORD)(atof (strtok (NULL, ":")) * 10);

		if (coord.x > MAX_X_UNIVERSE || coord.y > MAX_Y_UNIVERSE
			|| coord.x < 0 || coord.y < 0)
			success = FALSE;
		else
			UpdateCursorLocation (0, 0, &coord);

		success = TRUE;
	}
	
	DrawSISMessageEx (pss->Text, -1, -1, DSME_CLEARFR);

	HFree (pss);

	TextEntry3DO = FALSE;

	return success;
}

void
DoBubbleWarp (BOOLEAN UseFuel)
{
	PlayMenuSound (MENU_SOUND_BUBBLEWARP);

	if (UseFuel)
		DeltaSISGauges (0, -(int)FuelRequired (), 0);

	if (LOBYTE (GLOBAL (CurrentActivity)) == IN_INTERPLANETARY)
	{
		// We're in a solar system; exit it.
		GLOBAL (CurrentActivity) |= END_INTERPLANETARY;
		// Set a hook to move to the new location:
		debugHook = doInstantMove;
	}
	else
	{	// Move to the new location immediately.
		doInstantMove ();
	}
}

#define PORTAL_FUEL_COST DIF_CASE(10, 5, 20)

static void
AdvancedAutoPilot (void)
{	// (Based on the Python QuasiSpace Calculator by Lukrative525 
	// https://www.reddit.com/r/starcontrol/comments/zpyhkc/quasispace_calculator/
	POINT current_position;
	POINT destination = GLOBAL (autopilot);
	POINT portal_coordinates;
	double distance, fuel_no_portal, fuel_with_portal;
	double minimum = 0.0;
	BYTE i;
	BYTE index = 0;
	UWORD KnownQSPortals = GET_GAME_STATE (KNOW_QS_PORTAL);

	current_position.x = LOGX_TO_UNIVERSE (GLOBAL_SIS (log_x));
	current_position.y = LOGY_TO_UNIVERSE (GLOBAL_SIS (log_y));

	if (pointsEqual (current_position, destination))
		return;

	for (i = 0; i < NUM_HYPER_VORTICES; i++)
	{
		distance = ptDistance (destination, portal_map[i].star_pt);

		if (!DIF_EASY && !(KnownQSPortals & (1 << i)))
			distance = MAX_X_UNIVERSE * MAX_Y_UNIVERSE;

		if (i == 0 || distance < minimum)
		{
			minimum = distance;
			index = i + 1;
		}
	}

	portal_coordinates = star_array[NUM_SOLAR_SYSTEMS + index].star_pt;

	fuel_no_portal = ptDistance (current_position, destination) / 100;
	fuel_with_portal = minimum / 100 + PORTAL_FUEL_COST;

	if (fuel_no_portal < fuel_with_portal)
		return;

	SaveAdvancedAutoPilot (destination);
	SaveAdvancedQuasiPilot (portal_coordinates);

	if (playerInSolarSystem ())
		GLOBAL (autopilot) = current_position;

	if (inHyperSpace ())
		InvokeSpawner ();
}

static BOOLEAN
DoMoveCursor (MENU_STATE *pMS)
{
#define MIN_ACCEL_DELAY (ONE_SECOND / 60)
#define MAX_ACCEL_DELAY (ONE_SECOND / 8)
#define STEP_ACCEL_DELAY (ONE_SECOND / 120)
	static UNICODE last_buf[CURSOR_INFO_BUFSIZE];
	DWORD TimeIn = GetTimeCounter ();
	static COUNT moveRepeats;
	BOOLEAN isMove = FALSE;

	if (!pMS->Initialized)
	{
		POINT universe;

		pMS->Initialized = TRUE;
		pMS->InputFunc = DoMoveCursor;

		if (!inHQSpace ())
			universe = CurStarDescPtr->star_pt;
		else
		{
			universe.x = LOGX_TO_UNIVERSE (GLOBAL_SIS (log_x));
			universe.y = LOGY_TO_UNIVERSE (GLOBAL_SIS (log_y));
		}
		flashCurrentLocation (&universe, FALSE);

		last_buf[0] = '\0';
		UpdateCursorInfo (last_buf);
		UpdateFuelRequirement ();

		return TRUE;
	}
	else if (PulsedInputState.menu[KEY_MENU_CANCEL])
	{
		FlushInput ();

		if ((optBubbleWarp && !optInfiniteFuel && !inQuasiSpace ())
				&& GLOBAL (autopilot.x) != ~0 && GLOBAL (autopilot.y) != ~0
				&& GLOBAL_SIS (FuelOnBoard) >= FuelRequired ())
		{
			DoBubbleWarp (TRUE);
		}

		if (!inQuasiSpace ()
				&& ValidPoint (GLOBAL (autopilot)))
		{
			if (optSmartAutoPilot)
			{
				SaveLastLoc (
						MAKE_POINT (
							LOGX_TO_UNIVERSE (GLOBAL_SIS (log_x)),
							LOGY_TO_UNIVERSE (GLOBAL_SIS (log_y))));
			}

			if (optAdvancedAutoPilot
					&& GET_GAME_STATE (PORTAL_SPAWNER_ON_SHIP))
			{
				AdvancedAutoPilot ();
			}
		}

		return FALSE;
	}
	else if (PulsedInputState.menu[KEY_MENU_SELECT])
	{
		/*printf ("Fuel Available: %d | Fuel Requirement: %d\n",
				GLOBAL_SIS (FuelOnBoard), FuelRequired());*/

		FlushInput ();

		if (optBubbleWarp && (optInfiniteFuel || inQuasiSpace ()))
		{
			GLOBAL (autopilot) = cursorLoc;
			DoBubbleWarp (FALSE);
			return FALSE;
		}
		else
		{
			if (GLOBAL (autopilot.x) == cursorLoc.x
					&& GLOBAL (autopilot.y) == cursorLoc.y)
				GLOBAL (autopilot.x) = GLOBAL (autopilot.y) = ~0;
			else
			{
				GLOBAL (autopilot) = cursorLoc;
			}
			DrawStarMap (0, NULL);
			PD12_SyncStarMapState (TRUE);
		}
	}
	else if (PulsedInputState.menu[KEY_MENU_SEARCH])
	{
		FlushInput ();

		if (GET_GAME_STATE (ARILOU_SPACE_SIDE) <= 1)
		{	// HyperSpace search
			POINT oldpt = cursorLoc;

			if (!DoStarSearch (pMS))
			{	// search failed or canceled - return cursor
				UpdateCursorLocation (0, 0, &oldpt);
			}
			EnterCharacterMode ();
			FlushCursorRect ();
			// make sure cmp fails
			strcpy (last_buf, "  <random garbage>  ");
			UpdateCursorInfo (last_buf);
			UpdateFuelRequirement ();

			SetMenuRepeatDelay (MIN_ACCEL_DELAY, MAX_ACCEL_DELAY,
					STEP_ACCEL_DELAY, TRUE);
			SetMenuSounds (MENU_SOUND_NONE, MENU_SOUND_NONE);
			PD12_SyncStarMapState (TRUE);
		}
		else
		{	// no search in QuasiSpace
			PlayMenuSound (MENU_SOUND_FAILURE);
		}
	}
	else if (PulsedInputState.menu[KEY_MENU_HOME])
	{
		FlushInput ();
		PD12_ShowLongRangeScanner ();
		DrawStarMap (0, NULL);
		last_buf[0] = '\0';
		UpdateCursorInfo (last_buf);
		UpdateFuelRequirement ();
		PD12_SyncStarMapState (TRUE);
	}
	else if (PulsedInputState.menu[KEY_MENU_TOGGLEMAP])
	{
		FlushInput ();

		if (GET_GAME_STATE (ARILOU_SPACE_SIDE) <= 1)
		{
			BYTE NewState;
			NewState = which_starmap;

			if (NewState == RAINBOW_MAP)
				NewState = NORMAL_STARMAP;
			else
				++NewState;
			if (NewState == WAR_ERA_STARMAP)
				++NewState;

			if (NewState != which_starmap)
				which_starmap = NewState;

			PlayMenuSound (MENU_SOUND_MOVE);

			DrawStarMap (0, NULL);
			last_buf[0] = '\0';
			UpdateCursorInfo (last_buf);
			PD12_SyncStarMapState (TRUE);
		}
		else
		{	// no alternate maps in QuasiSpace
			PlayMenuSound (MENU_SOUND_FAILURE);
		}
	}
	else if (PulsedInputState.menu[KEY_MENU_SPECIAL])
	{
		FlushInput ();

		if (GET_GAME_STATE (ARILOU_SPACE_SIDE) <= 1)
		{
			setStarMarked (starIndex (cursorLoc), "PLYR_MARKER");

			DrawStarMap (0, NULL);
			PD12_SyncStarMapState (TRUE);
		}
		else
			PlayMenuSound (MENU_SOUND_FAILURE);
	}
	else if (PulsedInputState.menu[KEY_MENU_DELETE])
	{
		FlushInput ();

		if (GET_GAME_STATE (ARILOU_SPACE_SIDE) <= 1)
		{
			COUNT i;

			for (i = 0; i <= NUM_SOLAR_SYSTEMS; i++)
			{
				if (isStarMarked (i, "PLYR_MARKER"))
				{
					setStarMarked (i, "PLYR_MARKER");
					DrawStarMap (0, NULL);
					SleepThread (ONE_SECOND / 8);
				}
			}
			PD12_SyncStarMapState (TRUE);
		}
		else
			PlayMenuSound (MENU_SOUND_FAILURE);
	}
	else
	{
		SBYTE sx, sy;
		SIZE ZoomIn, ZoomOut;
		UniChar ch;
		int testAct = 0, testArg = 0;

		if (pd12_consume_starmap_dirty ())
		{
			if (GLOBAL (autopilot.x) != ~0 && GLOBAL (autopilot.y) != ~0)
				cursorLoc = GLOBAL (autopilot);
			DrawStarMap (0, NULL);
			last_buf[0] = '\0';
			UpdateCursorInfo (last_buf);
			UpdateFuelRequirement ();
			PD12_SyncStarMapState (TRUE);
		}

		if (pd5_test_poll_starmap_action (&testAct, &testArg))
		{
			if (testAct == 1)
				ZoomStarMap (1);
			else if (testAct == 2)
				ZoomStarMap (-1);
			else if (testAct == 3)
			{
				starmapCleanMode = !starmapCleanMode;
				DrawStarMap (0, NULL);
				PD12_SyncStarMapState (TRUE);
			}
			else if (testAct == 4)
			{
				PD12_ShowLongRangeScanner ();
				DrawStarMap (0, NULL);
				last_buf[0] = '\0';
				UpdateCursorInfo (last_buf);
				UpdateFuelRequirement ();
				PD12_SyncStarMapState (TRUE);
			}
			else if (testAct == 5)
			{
				char jumpMsg[64] = "";
				BOOLEAN jumped = PD14_ShowFootprintsLog (jumpMsg, sizeof jumpMsg);
				DrawStarMap (0, NULL);
				last_buf[0] = '\0';
				UpdateCursorInfo (last_buf);
				UpdateFuelRequirement ();
				if (jumped && jumpMsg[0])
					DrawSISMessage (jumpMsg);
				PD12_SyncStarMapState (TRUE);
			}
			else if (testAct == 8)
			{
				PD15_ShowStarMapLegend ();
				DrawStarMap (0, NULL);
				last_buf[0] = '\0';
				UpdateCursorInfo (last_buf);
				UpdateFuelRequirement ();
				PD12_SyncStarMapState (TRUE);
			}
			else if (testAct == 12)
			{
				int ux = -1, uy = -1;
				char jumpMsg[64] = "";
				BOOLEAN plotted = PD21_ShowPriceLedgerScreen (TRUE, &ux, &uy);
				BOOLEAN jumped = (plotted && ux >= 0 && uy >= 0)
						? pd14_plot_and_jump_to_coords (ux, uy, jumpMsg, sizeof jumpMsg)
						: FALSE;
				DrawStarMap (0, NULL);
				last_buf[0] = '\0';
				UpdateCursorInfo (last_buf);
				UpdateFuelRequirement ();
				if (jumped && jumpMsg[0])
					DrawSISMessage (jumpMsg);
				PD12_SyncStarMapState (TRUE);
			}
		}

		ZoomIn = ZoomOut = 0;
		if (PulsedInputState.menu[KEY_MENU_ZOOM_IN])
			ZoomIn = 1;
		else if (PulsedInputState.menu[KEY_MENU_ZOOM_OUT])
			ZoomOut = 1;

		/* Friendly single-key StarMap shortcuts (+/-/0 zoom, L/S scan, B barter ledger, F journal, H/? legend, N leads, C grid, M layers, P pin) */
		while ((ch = GetNextCharacter ()) != 0)
		{
			if (ch == '+' || ch == '=')
				ZoomIn = 1;
			else if (ch == '-' || ch == '_')
				ZoomOut = 1;
			else if (ch == '0')
			{
				if (zoomLevel != 0)
				{
					zoomLevel = 0;
					mapOrigin.x = MAX_X_UNIVERSE >> 1;
					mapOrigin.y = MAX_Y_UNIVERSE >> 1;
					DrawStarMap (0, NULL);
					PD12_SyncStarMapState (TRUE);
				}
			}
			else if (ch == 'l' || ch == 'L' || ch == 's' || ch == 'S')
			{
				PD12_ShowLongRangeScanner ();
				DrawStarMap (0, NULL);
				last_buf[0] = '\0';
				UpdateCursorInfo (last_buf);
				UpdateFuelRequirement ();
				PD12_SyncStarMapState (TRUE);
				break;
			}
			else if (ch == 'b' || ch == 'B')
			{
				int ux = -1, uy = -1;
				char jumpMsg[64] = "";
				BOOLEAN plotted = PD21_ShowPriceLedgerScreen (TRUE, &ux, &uy);
				BOOLEAN jumped = (plotted && ux >= 0 && uy >= 0)
						? pd14_plot_and_jump_to_coords (ux, uy, jumpMsg, sizeof jumpMsg)
						: FALSE;
				DrawStarMap (0, NULL);
				last_buf[0] = '\0';
				UpdateCursorInfo (last_buf);
				UpdateFuelRequirement ();
				if (jumped && jumpMsg[0])
					DrawSISMessage (jumpMsg);
				PD12_SyncStarMapState (TRUE);
				break;
			}
			else if (ch == 'f' || ch == 'F')
			{
				char jumpMsg[64] = "";
				BOOLEAN jumped = PD14_ShowFootprintsLog (jumpMsg, sizeof jumpMsg);
				DrawStarMap (0, NULL);
				last_buf[0] = '\0';
				UpdateCursorInfo (last_buf);
				UpdateFuelRequirement ();
				if (jumped && jumpMsg[0])
					DrawSISMessage (jumpMsg);
				PD12_SyncStarMapState (TRUE);
				break;
			}
			else if (ch == 'h' || ch == 'H' || ch == '?')
			{
				PD15_ShowStarMapLegend ();
				DrawStarMap (0, NULL);
				last_buf[0] = '\0';
				UpdateCursorInfo (last_buf);
				UpdateFuelRequirement ();
				PD12_SyncStarMapState (TRUE);
				break;
			}
			else if (ch == 'c' || ch == 'C' || ch == 'g' || ch == 'G')
			{
				starmapCleanMode = !starmapCleanMode;
				PlayMenuSound (MENU_SOUND_MOVE);
				DrawStarMap (0, NULL);
				PD12_SyncStarMapState (TRUE);
			}
			else if (ch == 'm' || ch == 'M')
			{
				if (GET_GAME_STATE (ARILOU_SPACE_SIDE) <= 1)
				{
					BYTE NewState = which_starmap;
					if (NewState == RAINBOW_MAP)
						NewState = NORMAL_STARMAP;
					else
						++NewState;
					if (NewState == WAR_ERA_STARMAP)
						++NewState;
					which_starmap = NewState;
					PlayMenuSound (MENU_SOUND_MOVE);
					DrawStarMap (0, NULL);
					last_buf[0] = '\0';
					UpdateCursorInfo (last_buf);
					PD12_SyncStarMapState (TRUE);
				}
			}
			else if (ch == 'p' || ch == 'P')
			{
				if (GET_GAME_STATE (ARILOU_SPACE_SIDE) <= 1)
				{
					int si = starIndex (cursorLoc);
					setStarMarked (si, "PLYR_MARKER");
					PlayMenuSound (MENU_SOUND_MOVE);
					DrawStarMap (0, NULL);
					PD12_SyncStarMapState (TRUE);
				}
			}
			else if (ch == 'n' || ch == 'N')
			{
				if (GET_GAME_STATE (ARILOU_SPACE_SIDE) <= 1)
				{
					static int s_leadCursor = 0;
					int lc = PD15_GetStarLeadCount ();
					if (lc > 0)
					{
						int ux = 0, uy = 0;
						const char *lbl = "";
						s_leadCursor %= lc;
						if (PD15_GetStarLeadByIndex (s_leadCursor, NULL, &ux, &uy, &lbl, NULL))
						{
							char msg[40];
							cursorLoc.x = (COORD)ux;
							cursorLoc.y = (COORD)uy;
							if (zoomLevel > 0)
								mapOrigin = cursorLoc;
							PlayMenuSound (MENU_SOUND_MOVE);
							DrawStarMap (0, NULL);
							last_buf[0] = '\0';
							UpdateCursorInfo (last_buf);
							UpdateFuelRequirement ();
							snprintf (msg, sizeof msg, "LEAD %d/%d: %.19s",
									s_leadCursor + 1, lc, lbl);
							DrawSISMessage (msg);
							PD12_SyncStarMapState (TRUE);
						}
						s_leadCursor = (s_leadCursor + 1) % lc;
					}
					else
					{
						DrawSISMessage ("NO ALIEN LEADS YET (P: PIN)");
					}
				}
			}
		}

		ZoomStarMap (ZoomIn - ZoomOut);

		sx = sy = 0;
		if (PulsedInputState.menu[KEY_MENU_LEFT])    sx = -1;
		if (PulsedInputState.menu[KEY_MENU_RIGHT])   sx =  1;
		if (PulsedInputState.menu[KEY_MENU_UP])      sy = -1;
		if (PulsedInputState.menu[KEY_MENU_DOWN])    sy =  1;

		// Double the cursor speed when the "Next" key is held down
		if (DirKeysPress () && CurrentInputState.menu[KEY_MENU_NEXT])
		{
			sx *= 2;
			sy *= 2;
		}

		if (sx != 0 || sy != 0)
		{
			UpdateCursorLocation (sx, sy, NULL);
			UpdateCursorInfo (last_buf);
			UpdateFuelRequirement ();
			PD12_SyncStarMapState (TRUE);
			isMove = TRUE;
		}

		SleepThreadUntil (TimeIn + MIN_ACCEL_DELAY);
	}

	if (isMove)
		++moveRepeats;
	else
		moveRepeats = 0;

	flashCurrentLocation (NULL, FALSE);

	return !(GLOBAL (CurrentActivity) & (CHECK_ABORT | CHECK_LOAD));
}

static void
RepairMap (COUNT update_race, RECT *pLastRect, RECT *pNextRect)
{
	RECT r;

	/* make a rect big enough for text */
	r.extent.width = 50;
	r.corner.x = (pNextRect->corner.x + (pNextRect->extent.width >> 1))
			- (r.extent.width >> 1);
	if (r.corner.x < 0)
		r.corner.x = 0;
	else if (r.corner.x + r.extent.width >= SIS_SCREEN_WIDTH)
		r.corner.x = SIS_SCREEN_WIDTH - r.extent.width;
	r.extent.height = 9;
	r.corner.y = (pNextRect->corner.y + (pNextRect->extent.height >> 1))
			- r.extent.height;
	if (r.corner.y < 0)
		r.corner.y = 0;
	else if (r.corner.y + r.extent.height >= SIS_SCREEN_HEIGHT)
		r.corner.y = SIS_SCREEN_HEIGHT - r.extent.height;
	BoxUnion (pLastRect, &r, &r);
	BoxUnion (pNextRect, &r, &r);
	*pLastRect = *pNextRect;

	if (r.corner.x < 0)
	{
		r.extent.width += r.corner.x;
		r.corner.x = 0;
	}
	if (r.corner.x + r.extent.width > SIS_SCREEN_WIDTH)
		r.extent.width = SIS_SCREEN_WIDTH - r.corner.x;
	if (r.corner.y < 0)
	{
		r.extent.height += r.corner.y;
		r.corner.y = 0;
	}
	if (r.corner.y + r.extent.height > SIS_SCREEN_HEIGHT)
		r.extent.height = SIS_SCREEN_HEIGHT - r.corner.y;

	r.extent.height += r.corner.y & 1;
	r.corner.y &= ~1;
	
	DrawStarMap (update_race, &r);
}

#ifndef MAX
#define MAX(a,b) (((a) > (b)) ? (a) : (b))
#endif

static void
UpdateMap (void)
{
	BYTE ButtonState, VisibleChange;
	BOOLEAN MapDrawn, Interrupted;
	COUNT index;
	HFLEETINFO hStarShip, hNextShip;
	COUNT GrowthFactor;

	FlushInput ();
	ButtonState = 1; /* assume a button down */

	MapDrawn = Interrupted = FALSE;
	for (index = 1,
			hStarShip = GetHeadLink (&GLOBAL (avail_race_q));
			hStarShip; ++index, hStarShip = hNextShip)
	{
		FLEET_INFO *FleetPtr;

		FleetPtr = LockFleetInfo (&GLOBAL (avail_race_q), hStarShip);
		hNextShip = _GetSuccLink (FleetPtr);

		if (ButtonState)
		{
			if (!AnyButtonPress (TRUE))
				ButtonState = 0;
		}
		else if ((Interrupted = (BOOLEAN)(
				Interrupted || AnyButtonPress (TRUE)
				)))
			MapDrawn = TRUE;

		if (FleetPtr->known_strength)
		{
			SIZE dx, dy, delta;
			RECT r, last_r, temp_r0, temp_r1;
			COUNT str;

			dx = FleetPtr->loc.x - FleetPtr->known_loc.x;
			dy = FleetPtr->loc.y - FleetPtr->known_loc.y;
			if (dx || dy)
			{
				SIZE xincr, yincr,
						xerror, yerror,
						cycle;

				if (dx >= 0)
					xincr = 1;
				else
				{
					xincr = -1;
					dx = -dx;
				}
				dx <<= 1;

				if (dy >= 0)
					yincr = 1;
				else
				{
					yincr = -1;
					dy = -dy;
				}
				dy <<= 1;

				if (dx >= dy)
					cycle = dx;
				else
					cycle = dy;
				delta = xerror = yerror = cycle >> 1;

				if (!MapDrawn)
				{
					DrawStarMap ((COUNT)~0, NULL);
					MapDrawn = TRUE;
				}

				GetSphereRect (FleetPtr, &temp_r0, &last_r);
				last_r.extent.width += RES_SCALE (1) + IF_HD (1);// dot in HD is 5px wide for AA to work
				last_r.extent.height += RES_SCALE (1) + IF_HD (1);// so we have to add extra 1
				VisibleChange = FALSE;
				do
				{
					do
					{
						if ((xerror -= dx) <= 0)
						{
							FleetPtr->known_loc.x += xincr;
							xerror += cycle;
						}
						if ((yerror -= dy) <= 0)
						{
							FleetPtr->known_loc.y += yincr;
							yerror += cycle;
						}
						GetSphereRect (FleetPtr, &temp_r1, &r);
					} while (delta--
							&& ((delta & 0x1F)
							|| (temp_r0.corner.x == temp_r1.corner.x
							&& temp_r0.corner.y == temp_r1.corner.y)));

					if (ButtonState)
					{
						if (!AnyButtonPress (TRUE))
							ButtonState = 0;
					}
					else if ((Interrupted = (BOOLEAN)(
								Interrupted || AnyButtonPress (TRUE)
								)))
					{
						MapDrawn = TRUE;
						goto DoneSphereMove;
					}

					r.extent.width += RES_SCALE (1) + IF_HD (1);
					r.extent.height += RES_SCALE (1) + IF_HD (1);
					if (temp_r0.corner.x != temp_r1.corner.x
							|| temp_r0.corner.y != temp_r1.corner.y)
					{// Ignore name stacking during movement
						VisibleChange = TRUE;
						RepairMap (index | IGNORE_MOVING_SOI, &last_r, &r);
						SleepThread (ONE_SECOND / 24);
					}
				} while (delta >= 0);
				if (VisibleChange)
					RepairMap ((COUNT)~0, &last_r, &r);

DoneSphereMove:
				FleetPtr->known_loc = FleetPtr->loc;
			}

			delta = FleetPtr->actual_strength - FleetPtr->known_strength;
			if (delta)
			{
				if (!MapDrawn)
				{
					DrawStarMap ((COUNT)~0, NULL);
					MapDrawn = TRUE;
				}

				if (delta > 0)
					dx = 1;
				else
				{
					delta = -delta;
					dx = -1;
				}
				--delta;

				GetSphereRect (FleetPtr, &temp_r0, &last_r);
				last_r.extent.width += RES_SCALE (1);
				last_r.extent.height += RES_SCALE (1);
				// Kruzen: Font size to clean up double space because of text stacking now
				last_r.extent.height = MAX (last_r.extent.height, RES_SCALE (14));
				VisibleChange = FALSE;

				/*printf("%s: %d\n", raceName (index),
						FleetPtr->actual_strength);*/

				str = FleetPtr->known_strength;

				GrowthFactor = delta > 0 ? FleetPtr->actual_strength
						: FleetPtr->known_strength;

				do
				{
					do
					{
						FleetPtr->known_strength += dx;
						GetSphereRect (FleetPtr, &temp_r1, &r);
					} while (delta--
							&& ((delta & 0xF)
							|| temp_r0.extent.height
								== temp_r1.extent.height));

					if (ButtonState)
					{
						if (!AnyButtonPress (TRUE))
							ButtonState = 0;
					}
					else if ((Interrupted = (BOOLEAN)(
								Interrupted || AnyButtonPress (TRUE)
								)))
					{
						MapDrawn = TRUE;
						goto DoneSphereGrowth;
					}
					r.extent.width += RES_SCALE (1);
					r.extent.height += RES_SCALE (1);
					if ((temp_r0.extent.height != temp_r1.extent.height) &&
							!(str > 0 && FleetPtr->known_strength == 0))
					{// Update race SOI size IF the race didn't die out
						VisibleChange = TRUE;
						RepairMap (index, &last_r, &r);
						SleepThread (
								ONE_SECOND / (12 + GrowthFactor / 44));
					}
					else if (str > 0 && FleetPtr->known_strength == 0)
					{// Flash dying race name
						VisibleChange = TRUE;
						RepairMap (index | PRE_DEATH_SOI, &last_r, &r);
						SleepThread (ONE_SECOND / 12);
						RepairMap (index | DEATH_SOI, &last_r, &r);
						SleepThread (ONE_SECOND / 12);
					}
				} while (delta >= 0);
				if (VisibleChange
						|| temp_r0.extent.width != temp_r1.extent.width)
					RepairMap ((COUNT)~0, &last_r, &r);

DoneSphereGrowth:
				FleetPtr->known_strength = FleetPtr->actual_strength;
			}
		}

		UnlockFleetInfo (&GLOBAL (avail_race_q), hStarShip);
	}
}

static void
DrawStarmapKeyAtlas (void)
{
	CONTEXT OldContext;
	STAMP s;
	TEXT t;
	RECT r;
	POINT origin;
	SIZE dheight, spacing;
	SIZE leading;
	SBYTE valign;
	COORD sbottom;
	FRAME atlas_array[3];

	OldContext = SetContext (StatusContext);

	BatchGraphics ();

	DrawFlagStatDisplay (GAME_STRING (STATUS_STRING_BASE + 7));

	SetContextFont (TinyFontCond);
	GetContextFontDispHeight (&dheight);
	GetContextFontVertAlign (&valign);
	SetContextForeGroundColor (MODULE_NAME_COLOR);

	origin.x = RES_SCALE (4);
	origin.y = RES_SCALE (34);
	spacing = RES_SCALE (1);

	atlas_array[0] = CaptureDrawable (LoadGraphic (KEY_ATLAS_PMAP_ANIM));
	atlas_array[1] = CaptureDrawable (LoadGraphic (AXIS_ATLAS_PMAP_ANIM));
	atlas_array[2] = CaptureDrawable (LoadGraphic (BUTTON_ATLAS_PMAP_ANIM));

	// :Maps
	s.frame = ControlAtlas (KEY_MENU_TOGGLEMAP, atlas_array);
	s.origin = origin;
	DrawStamp (&s);

	GetFrameRect (s.frame, &r);
	sbottom = s.origin.y + r.extent.height;

	t.align = ALIGN_LEFT;
	t.baseline.x = s.origin.x + r.extent.width + RES_SCALE (1);
	t.baseline.y = sbottom - ((r.extent.height - dheight) / 2) - valign;
	t.pStr = GAME_STRING (STATUS_STRING_BASE + 12);
	t.CharCount = (COUNT)~0;
	font_DrawText (&t);

	// :Add->O
	s.origin.y = sbottom + spacing;
	s.frame = ControlAtlas (KEY_MENU_SPECIAL, atlas_array);
	DrawStamp (&s);

	GetFrameRect (s.frame, &r);
	sbottom = s.origin.y + r.extent.height;

	t.baseline.x = s.origin.x + r.extent.width + RES_SCALE (1);
	t.baseline.y = sbottom - ((r.extent.height - dheight) / 2) - valign;
	t.pStr = GAME_STRING (STATUS_STRING_BASE + 13);
	font_DrawText (&t);

	r = font_GetTextRect (&t);

	s.origin.x = t.baseline.x + r.extent.width + RES_SCALE (3);
	s.origin.y = t.baseline.y - RES_SCALE (3);
	s.frame = SetAbsFrameIndex (MiscDataFrame, 108);
	DrawStamp (&s);

	// Cursor Speed
	s.origin.y = sbottom + spacing;
	s.origin.x = origin.x;
	s.frame = ControlAtlas (KEY_MENU_NEXT, atlas_array);
	DrawStamp (&s);

	GetFrameRect (s.frame, &r);
	sbottom = s.origin.y + r.extent.height;

	t.baseline.x = s.origin.x + r.extent.width + RES_SCALE (1);
	t.baseline.y = sbottom - ((r.extent.height - dheight) / 2) - valign;
	t.pStr = ":";
	t.CharCount = (COUNT)~0;
	font_DrawText (&t);

	s.origin.x = t.baseline.x + RES_SCALE (7);
	s.origin.y = t.baseline.y - RES_SCALE (3);
	s.frame = SetAbsFrameIndex (MiscDataFrame, 48);
	DrawStamp (&s);

	t.baseline.x += RES_SCALE (13);
	t.pStr = GAME_STRING (STATUS_STRING_BASE + 14);
	t.CharCount = (COUNT)~0;
	font_DrawText (&t);

	// :Search
	s.frame = ControlAtlas (KEY_MENU_SEARCH, atlas_array);
	s.origin.y = sbottom + spacing;
	s.origin.x = origin.x;
	DrawStamp (&s);

	GetFrameRect (s.frame, &r);
	sbottom = s.origin.y + r.extent.height;

	t.baseline.x = s.origin.x + r.extent.width + RES_SCALE (1);
	t.baseline.y = sbottom - ((r.extent.height - dheight) / 2) - valign;
	t.pStr = GAME_STRING (STATUS_STRING_BASE + 15);
	t.CharCount = (COUNT)~0;
	font_DrawText (&t);

	// :Zoom In
	s.frame = ControlAtlas (KEY_MENU_ZOOM_OUT, atlas_array);
	s.origin.y = sbottom + spacing;
	DrawStamp (&s);

	GetFrameRect (s.frame, &r);

	// :Zoom Out
	s.frame = ControlAtlas (KEY_MENU_ZOOM_IN, atlas_array);
	s.origin.x = s.origin.x + r.extent.width + RES_SCALE (1);
	DrawStamp (&s);

	GetFrameRect (s.frame, &r);
	sbottom = s.origin.y + r.extent.height;

	t.baseline.x = s.origin.x + r.extent.width + RES_SCALE (1);
	t.baseline.y = sbottom - ((r.extent.height - dheight) / 2) - valign;
	t.pStr = GAME_STRING (STATUS_STRING_BASE + 16);
	t.CharCount = (COUNT)~0;
	font_DrawText (&t);

	GetContextFontLeading (&leading);

	// Separator
	r.corner.x = origin.x;
	r.corner.y = RES_SCALE (118);
	r.extent.width = FIELD_WIDTH - RES_SCALE (3);
	r.extent.height = RES_SCALE (1);
	SetContextForeGroundColor (CARGO_SELECTED_BACK_COLOR);
	DrawFilledRectangle (&r);

	// FUEL:
	SetContextForeGroundColor (MODULE_NAME_COLOR);
	t.align = ALIGN_LEFT;
	t.baseline.x = r.corner.x + RES_SCALE (2);
	t.baseline.y = r.corner.y + leading + RES_SCALE (1);
	t.pStr = GAME_STRING (STATUS_STRING_BASE + 8); // FUEL:
	t.CharCount = (COUNT)~0;
	font_DrawText (&t);

	// Current amount of fuel
	SetContextForeGroundColor (MODULE_PRICE_COLOR);
	t.align = ALIGN_RIGHT;
	t.baseline.x = r.extent.width + RES_SCALE (2);
	t.baseline.y = r.corner.y + leading + RES_SCALE (1);
	t.pStr = WholeFuelValue ();
	t.CharCount = (COUNT)~0;
	font_DrawText (&t);

	UnbatchGraphics ();

	SetContext (OldContext);

	DestroyDrawable (ReleaseDrawable (atlas_array[0]));
	DestroyDrawable (ReleaseDrawable (atlas_array[1]));
	DestroyDrawable (ReleaseDrawable (atlas_array[2]));
}

BOOLEAN
StarMap (void)
{
	MENU_STATE MenuState;
	POINT universe;
	//FRAME OldFrame;
	RECT clip_r;
	CONTEXT OldContext;

	memset (&MenuState, 0, sizeof (MenuState));

	which_starmap = NORMAL_STARMAP;

	zoomLevel = 0;
	mapOrigin.x = MAX_X_UNIVERSE >> 1;
	mapOrigin.y = MAX_Y_UNIVERSE >> 1;
	StarMapFrame = SetAbsFrameIndex (MiscDataFrame, 48);

	if (!inHQSpace ())
		universe = CurStarDescPtr->star_pt;
	else
	{
		universe.x = LOGX_TO_UNIVERSE (GLOBAL_SIS (log_x));
		universe.y = LOGY_TO_UNIVERSE (GLOBAL_SIS (log_y));
	}

	cursorLoc = GLOBAL (autopilot);
	if (cursorLoc.x == ~0 && cursorLoc.y == ~0)
		cursorLoc = universe;

	if (optWhichMenu == OPT_PC)
	{
		if (playerInPlanetOrbit ())
			DrawMenuStateStrings (PM_ALT_SCAN, 1);
		else
			DrawMenuStateStrings (PM_ALT_STARMAP, 0);
	}

	MenuState.InputFunc = DoMoveCursor;
	MenuState.Initialized = FALSE;

	transition_pending = TRUE;
	if (GET_GAME_STATE (ARILOU_SPACE_SIDE) <= 1)
		UpdateMap ();
	else
	{	// This zooms the Quasi map in by 2 if within the local Quasi star
		// cluster.
		if ((universe.x <= ARILOU_HOME_X && universe.y <= ARILOU_HOME_Y)
			&& (universe.x >= 4480 && universe.y >= 4580))
			zoomLevel = 2;
	}

	if (optSubmenu)
	{
		DrawStarmapKeyAtlas ();
	}

	DrawStarMap (0, (RECT*)-1);
	transition_pending = FALSE;
	
	BatchGraphics ();
	OldContext = SetContext (SpaceContext);
	GetContextClipRect (&clip_r);
	SetContext (OldContext);
	LoadIntoExtraScreen (&clip_r);
	DrawCursor (UNIVERSE_TO_DISPX (cursorLoc.x),
			UNIVERSE_TO_DISPY (cursorLoc.y));
	UnbatchGraphics ();

	SetMenuSounds (MENU_SOUND_NONE, MENU_SOUND_NONE);
	SetMenuRepeatDelay (MIN_ACCEL_DELAY, MAX_ACCEL_DELAY, STEP_ACCEL_DELAY,
			TRUE);

	EnterCharacterMode ();
	PD12_SyncStarMapState (TRUE);
	DoInput(&MenuState, FALSE);
	ExitCharacterMode ();
	PD12_SyncStarMapState (FALSE);

	SetMenuSounds (MENU_SOUND_ARROWS, MENU_SOUND_SELECT);
	SetDefaultMenuRepeatDelay ();

	DrawHyperCoords (universe);
	if (GLOBAL(autopilot.x) != ~0 && GLOBAL(autopilot.y) != ~0)
		DrawAutoPilotMessage (FALSE);
	else
		DrawSISMessage (NULL);
	DrawStatusMessage (NULL);
	
	if (optSubmenu)
	{
		DeltaSISGauges (UNDEFINED_DELTA, UNDEFINED_DELTA, UNDEFINED_DELTA);
	}

	/*if (GLOBAL (autopilot.x) == universe.x
			&& GLOBAL (autopilot.y) == universe.y)
		GLOBAL (autopilot.x) = GLOBAL (autopilot.y) = ~0;*/

	return (GLOBAL (autopilot.x) != ~0
			&& GLOBAL (autopilot.y) != ~0);
}
