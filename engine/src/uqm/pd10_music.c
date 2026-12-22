/*
 *  Pale Drift 10.0 — Automatic Ambient, Exploration, Orbit & Under-Space Music Rotation
 */

#include "pd10_music.h"
#include "imusicre.h"
#include "nameref.h"
#include "settings.h"
#include "globdata.h"
#include "starmap.h"
#include "setup.h"
#include "libs/log.h"

#include <string.h>

static TimeCount g_pd10_music_started_at = 0;
static char g_pd10_cur_music_key[64] = "";
static int g_pd10_rotations = 0;
static BOOLEAN g_pd10_force_rotate = FALSE;

static int g_pd10_hyper_cursor = 0;
static int g_pd10_space_cursor = 0;
static int g_pd10_orbit_cursor = 0;
static MUSIC_REF g_pd10_orbit_ref = 0;

/* 10-track HyperSpace rotation pool (4 roaming suites + 6 regional themes) */
static const char *const g_hyper_pool[] =
{
	HYPER_DRIFT_A_MUSIC,
	HYPER_LANTERN_MUSIC,
	HYPER_DRIFT_B_MUSIC,
	HYPER_CHIME_MUSIC,
	HYPER_DRIFT_C_MUSIC,
	HYPER_ECHO_MUSIC,
	HYPER_DRIFT_D_MUSIC,
	HYPER_REEF_MUSIC,
	HYPER_KORRAK_MUSIC,
	HYPER_STILLZONE_MUSIC,
};
#define HYPER_POOL_LEN ((int)(sizeof (g_hyper_pool) / sizeof (g_hyper_pool[0])))

/* 6-track Interplanetary / Solar System exploration rotation pool */
static const char *const g_space_pool[] =
{
	SPACE_WONDER_MUSIC,
	ARILOU_SPACE_MUSIC,  /* space-sanctuary.ogg */
	SPACE_NEBULA_MUSIC,
	DRUUGE_SPACE_MUSIC,  /* space-frontier.ogg */
	SPACE_RELIC_MUSIC,
	KOHRAH_SPACE_MUSIC,  /* space-abyss.ogg */
};
#define SPACE_POOL_LEN ((int)(sizeof (g_space_pool) / sizeof (g_space_pool[0])))

/* 5-track Planet Orbit / Surface Scan rotation pool */
static const char *const g_orbit_pool[] =
{
	ORBIT1_MUSIC,
	ORBIT2_MUSIC,
	ORBIT3_MUSIC,
	ORBIT4_MUSIC,
	ORBIT5_MUSIC,
};
#define ORBIT_POOL_LEN ((int)(sizeof (g_orbit_pool) / sizeof (g_orbit_pool[0])))

void
PD10_MusicNoteStarted (const char *key)
{
	g_pd10_music_started_at = GetTimeCounter ();
	if (key && key[0] != '\0')
	{
		strncpy (g_pd10_cur_music_key, key, sizeof (g_pd10_cur_music_key) - 1);
		g_pd10_cur_music_key[sizeof (g_pd10_cur_music_key) - 1] = '\0';
	}
}

void
PD10_MusicNoteRotated (const char *key)
{
	PD10_MusicNoteStarted (key);
	++g_pd10_rotations;
	log_add (log_Info, "Pale Drift 10.0: Rotated ambient music -> %s (rotations=%d)",
			key ? key : "", g_pd10_rotations);
}

BOOLEAN
PD10_MusicShouldRotate (TimeCount intervalTicks)
{
	TimeCount now;
	if (g_pd10_force_rotate)
	{
		g_pd10_force_rotate = FALSE;
		return TRUE;
	}
	if (g_pd10_music_started_at == 0)
	{
		g_pd10_music_started_at = GetTimeCounter ();
		return FALSE;
	}
	now = GetTimeCounter ();
	if (now >= g_pd10_music_started_at + intervalTicks)
		return TRUE;
	return FALSE;
}

const char *
PD10_PickNextHyperMusicKey (int region, const char *curKey)
{
	int tries;
	(void)region;
	for (tries = 0; tries < HYPER_POOL_LEN; ++tries)
	{
		const char *cand = g_hyper_pool[g_pd10_hyper_cursor % HYPER_POOL_LEN];
		g_pd10_hyper_cursor = (g_pd10_hyper_cursor + 1) % HYPER_POOL_LEN;
		if (!curKey || strcmp (cand, curKey) != 0)
			return cand;
	}
	return HYPER_DRIFT_A_MUSIC;
}

const char *
PD10_PickNextUnderMusicKey (const char *curKey)
{
	if (curKey && strcmp (curKey, UNDERSPACE_MUSIC) == 0)
		return UNDERSPACE2_MUSIC;
	return UNDERSPACE_MUSIC;
}

const char *
PD10_PickInitialSpaceMusicKey (const char *soiKey, int starIdx)
{
	/* For unaligned frontier stars (IP_MUSIC), vary the initial track across our 6 suites */
	if (!soiKey || strcmp (soiKey, IP_MUSIC) == 0)
	{
		int idx = (starIdx >= 0 ? starIdx : g_pd10_space_cursor) % SPACE_POOL_LEN;
		g_pd10_space_cursor = (idx + 1) % SPACE_POOL_LEN;
		return g_space_pool[idx];
	}
	return soiKey;
}

const char *
PD10_PickNextSpaceMusicKey (const char *curKey)
{
	int tries;
	for (tries = 0; tries < SPACE_POOL_LEN; ++tries)
	{
		const char *cand = g_space_pool[g_pd10_space_cursor % SPACE_POOL_LEN];
		g_pd10_space_cursor = (g_pd10_space_cursor + 1) % SPACE_POOL_LEN;
		if (!curKey || strcmp (cand, curKey) != 0)
			return cand;
	}
	return SPACE_WONDER_MUSIC;
}

const char *
PD10_PickOrbitMusicKey (int planetSeed, BOOLEAN advance)
{
	if (!advance)
	{
		int idx = (planetSeed >= 0 ? planetSeed : 0) % ORBIT_POOL_LEN;
		g_pd10_orbit_cursor = (idx + 1) % ORBIT_POOL_LEN;
		return g_orbit_pool[idx];
	}
	else
	{
		int tries;
		for (tries = 0; tries < ORBIT_POOL_LEN; ++tries)
		{
			const char *cand = g_orbit_pool[g_pd10_orbit_cursor % ORBIT_POOL_LEN];
			g_pd10_orbit_cursor = (g_pd10_orbit_cursor + 1) % ORBIT_POOL_LEN;
			if (strcmp (cand, g_pd10_cur_music_key) != 0)
				return cand;
		}
		return ORBIT1_MUSIC;
	}
}

void
PD10_MaybeRotateSpaceMusic (MUSIC_REF *pSpaceMusic)
{
	const char *nextKey;
	MUSIC_REF nextRef;

	if (!pSpaceMusic || *pSpaceMusic == 0)
		return;
	if (CurStarDescPtr && PD5_IsStarDimmedBySilence (CurStarDescPtr))
		return;
	if (!PD10_MusicShouldRotate (PD10_SPACE_ROTATE_TICKS))
		return;

	nextKey = PD10_PickNextSpaceMusicKey (g_pd10_cur_music_key);
	nextRef = LoadMusic (nextKey);
	if (!nextRef)
		return;

	StopMusic ();
	DestroyMusic (*pSpaceMusic);
	*pSpaceMusic = nextRef;
	FadeMusic (0, 0);
	PlayMusicResume (*pSpaceMusic, NORMAL_VOLUME);
	PD10_MusicNoteStarted (nextKey);
	++g_pd10_rotations;
	log_add (log_Info, "Pale Drift 10.0: Rotated Solar System music -> %s (rotations=%d)",
			nextKey, g_pd10_rotations);
}

void
PD10_StartOrbitMusic (int planetSeed)
{
	const char *key;
	MUSIC_REF ref;

	if (CurStarDescPtr && PD5_IsStarDimmedBySilence (CurStarDescPtr))
	{
		StopMusic ();
		return;
	}

	PD10_FreeOrbitMusic ();
	key = PD10_PickOrbitMusicKey (planetSeed, FALSE);
	ref = LoadMusic (key);
	if (ref)
	{
		g_pd10_orbit_ref = ref;
		FadeMusic (0, 0);
		PlayMusicResume (g_pd10_orbit_ref, NORMAL_VOLUME);
		PD10_MusicNoteStarted (key);
	}
}

void
PD10_MaybeRotateOrbitMusic (void)
{
	const char *nextKey;
	MUSIC_REF nextRef;

	if (g_pd10_orbit_ref == 0)
		return;
	if (CurStarDescPtr && PD5_IsStarDimmedBySilence (CurStarDescPtr))
		return;
	if (!PD10_MusicShouldRotate (PD10_ORBIT_ROTATE_TICKS))
		return;

	nextKey = PD10_PickOrbitMusicKey (0, TRUE);
	nextRef = LoadMusic (nextKey);
	if (!nextRef)
		return;

	StopMusic ();
	DestroyMusic (g_pd10_orbit_ref);
	g_pd10_orbit_ref = nextRef;
	FadeMusic (0, 0);
	PlayMusicResume (g_pd10_orbit_ref, NORMAL_VOLUME);
	PD10_MusicNoteStarted (nextKey);
	++g_pd10_rotations;
	log_add (log_Info, "Pale Drift 10.0: Rotated Orbit music -> %s (rotations=%d)",
			nextKey, g_pd10_rotations);
}

void
PD10_FreeOrbitMusic (void)
{
	if (g_pd10_orbit_ref)
	{
		StopMusic ();
		DestroyMusic (g_pd10_orbit_ref);
		g_pd10_orbit_ref = 0;
	}
}

const char *
PD10_GetCurrentMusicKey (void)
{
	return g_pd10_cur_music_key;
}

int
PD10_GetMusicRotationCount (void)
{
	return g_pd10_rotations;
}

void
PD10_RequestMusicRotate (void)
{
	g_pd10_force_rotate = TRUE;
}
