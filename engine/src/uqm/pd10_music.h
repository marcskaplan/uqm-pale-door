/*
 *  Pale Drift 10.0 — Automatic Ambient, Exploration, Orbit & Under-Space Music Rotation
 *
 *  Switches tracks smoothly after playing one song for ~60–70 seconds so long
 *  HyperSpace voyages, Solar System exploration, Planet Orbit/Scanning, and
 *  Under-Space runs stay musically varied and never loop one track endlessly.
 */

#ifndef UQM_PD10_MUSIC_H_
#define UQM_PD10_MUSIC_H_

#include "libs/compiler.h"
#include "libs/sndlib.h"
#include "libs/timelib.h"

#if defined(__cplusplus)
extern "C" {
#endif

/* Rotation intervals (ticks) */
#define PD10_HYPER_ROTATE_TICKS   (ONE_SECOND * 65)
#define PD10_SPACE_ROTATE_TICKS   (ONE_SECOND * 65)
#define PD10_ORBIT_ROTATE_TICKS   (ONE_SECOND * 60)
#define PD10_UNDER_ROTATE_TICKS   (ONE_SECOND * 70)

extern void PD10_MusicNoteStarted (const char *key);
extern void PD10_MusicNoteRotated (const char *key);
extern BOOLEAN PD10_MusicShouldRotate (TimeCount intervalTicks);
extern const char *PD10_PickNextHyperMusicKey (int region, const char *curKey);
extern const char *PD10_PickNextUnderMusicKey (const char *curKey);
extern const char *PD10_PickInitialSpaceMusicKey (const char *soiKey, int starIdx);
extern const char *PD10_PickNextSpaceMusicKey (const char *curKey);
extern const char *PD10_PickOrbitMusicKey (int planetSeed, BOOLEAN advance);

extern void PD10_MaybeRotateSpaceMusic (MUSIC_REF *pSpaceMusic);
extern void PD10_StartOrbitMusic (int planetSeed);
extern void PD10_MaybeRotateOrbitMusic (void);
extern void PD10_FreeOrbitMusic (void);

/* Telemetry & automated test helpers */
extern const char *PD10_GetCurrentMusicKey (void);
extern int PD10_GetMusicRotationCount (void);
extern void PD10_RequestMusicRotate (void);

#if defined(__cplusplus)
}
#endif

#endif /* UQM_PD10_MUSIC_H_ */
