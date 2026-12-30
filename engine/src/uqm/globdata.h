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

#ifndef UQM_GLOBDATA_H_
#define UQM_GLOBDATA_H_

#include "clock.h"
#include "libs/gfxlib.h"
#include "libs/reslib.h"
#include "libs/sndlib.h"
#include "sis.h"
#include "velocity.h"
#include "commanim.h"
#include "lua/luastate.h"

#if defined(__cplusplus)
extern "C" {
#endif


// general numbers-speech generator info
// should accomodate most common base-10 languages
// many languages require various plural forms
// for digit names like "hundred"
// possibly needs reworking for others
typedef struct
{
	// an array of these structs must be in ascending remainder order
	// terminate the array with Divider == 0

	// digit divider, i.e. 1, 10, 100, etc.
	int Divider;
	// maximum remainder for this name
	// name will be used if Number % Divider <= MaxRemainder
	int MaxRemainder;
	// string table index for this name
	// i.e. "hundred" in English
	COUNT StrIndex;
} SPEECH_DIGITNAME;

typedef struct
{
	// digit divider, i.e. 1, 10, 100, etc.
	int Divider;
	// digit sub, i.e. 10 for teens
	// subtracted from the value to get an index into StrDigits
	int Subtrahend;
	// ptr to 10 indices for this digit
	// index is string table ptr when > 0
	//       is invalid (should not happen) or
	//       is a a 'skip digit' indicator when == 0 
	// StrDigits can be NULL, in which case
	// the value is interpreted recursively
	COUNT *StrDigits;
	// digit Names, can be NULL, in which case
	// CommonNameIndex is used
	SPEECH_DIGITNAME *Names;
	// common digit name string table index
	// i.e. "hundred" in English
	COUNT CommonNameIndex;
} SPEECH_DIGIT;

// this accomodates up to "billions" in english
#define MAX_SPEECH_DIGITS 7

typedef struct
{
	// slots used in Digits array
	COUNT NumDigits;
	// slots for each digit in numbers
	// teens is exception
	// 0-9, 10-19, ..20-90, ..100-900, etc.
	SPEECH_DIGIT Digits[MAX_SPEECH_DIGITS];
} NUMBER_SPEECH_DESC;
typedef const NUMBER_SPEECH_DESC *NUMBER_SPEECH;

typedef DWORD LDAS_FLAGS;
#define LDASF_NONE           ((LDAS_FLAGS)      0 )
#define LDASF_USE_ALTERNATE  ((LDAS_FLAGS)(1 << 0))

// BW: had to move that from commglue.h to here because now LOCDATA features it
typedef enum {
	ARILOU_CONVERSATION,
	CHMMR_CONVERSATION,
	COMMANDER_CONVERSATION,
	ORZ_CONVERSATION,
	PKUNK_CONVERSATION,
	SHOFIXTI_CONVERSATION,
	SPATHI_CONVERSATION,
	SUPOX_CONVERSATION,
	THRADD_CONVERSATION,
	UTWIG_CONVERSATION,
	VUX_CONVERSATION,
	YEHAT_CONVERSATION,
	MELNORME_CONVERSATION,
	DRUUGE_CONVERSATION,
	ILWRATH_CONVERSATION,
	MYCON_CONVERSATION,
	SLYLANDRO_CONVERSATION,
	UMGAH_CONVERSATION,
	URQUAN_CONVERSATION,
	ZOQFOTPIK_CONVERSATION,
	SYREEN_CONVERSATION,
	BLACKURQ_CONVERSATION,
	TALKING_PET_CONVERSATION,
	SLYLANDRO_HOME_CONVERSATION,
	URQUAN_DRONE_CONVERSATION,
	YEHAT_REBEL_CONVERSATION,
	INVALID_CONVERSATION,

	NUM_CONVERSATIONS,
} CONVERSATION;

typedef struct
{
	RESOURCE AlienFrameRes;
	RESOURCE AlienColorMapRes;
	RESOURCE AlienSongRes;
} ALT_RESOURCE;

typedef struct
{
	CONVERSATION AlienConv;
	void (*init_encounter_func) (void);
			/* Called when entering communications */
	void (*post_encounter_func) (void);
			/* Called when leaving communications or combat normally */
	COUNT (*uninit_encounter_func) (void);
			/* Called when encounter is done for cleanup */

	RESOURCE AlienFrameRes;
	RESOURCE AlienFontRes;
	Color AlienTextFColor, AlienTextBColor;
	POINT AlienTextBaseline;
	COUNT AlienTextWidth;
	TEXT_ALIGN AlienTextAlign;
	TEXT_VALIGN AlienTextValign;
	RESOURCE AlienColorMapRes;
	RESOURCE AlienSongRes;
	ALT_RESOURCE AltRes;

	RESOURCE ConversationPhrasesRes;

	COUNT NumAnimations;
	ANIMATION_DESC AlienAmbientArray[MAX_ANIMATIONS];

	// Transition animation to/from talking state;
	// the first frame is neutral (sort of like YOYO_ANIM)
	ANIMATION_DESC AlienTransitionDesc;
	// Talking animation, like RANDOM_ANIM, except random frames
	// always alternate with a neutral frame;
	// the first frame is neutral
	ANIMATION_DESC AlienTalkDesc;

	NUMBER_SPEECH AlienNumberSpeech;

	FRAME AlienFrame;
	FONT AlienFont;
	COLORMAP AlienColorMap;
	MUSIC_REF AlienSong;
	STRING ConversationPhrases;
} LOCDATA;

enum
{
	PORTAL_SPAWNER_DEVICE = 0,
	TALKING_PET_DEVICE,
	UTWIG_BOMB_DEVICE,
	SUN_EFFICIENCY_DEVICE,
	ROSY_SPHERE_DEVICE,
	AQUA_HELIX_DEVICE,
	CLEAR_SPINDLE_DEVICE,
	ULTRON_0_DEVICE,
	ULTRON_1_DEVICE,
	ULTRON_2_DEVICE,
	ULTRON_3_DEVICE,
	MAIDENS_DEVICE,
	UMGAH_HYPERWAVE_DEVICE,
	BURVIX_HYPERWAVE_DEVICE,
	DATA_PLATE_1_DEVICE,
	DATA_PLATE_2_DEVICE,
	DATA_PLATE_3_DEVICE,
	TAALO_PROTECTOR_DEVICE,
	EGG_CASING0_DEVICE,
	EGG_CASING1_DEVICE,
	EGG_CASING2_DEVICE,
	SYREEN_SHUTTLE_DEVICE,
	VUX_BEAST_DEVICE,
	DESTRUCT_CODE_DEVICE,
	URQUAN_WARP_DEVICE,
	WIMBLIS_TRIDENT_DEVICE,
	GLOWING_ROD_DEVICE,
	LUNAR_BASE_DEVICE,

	NUM_DEVICES
};

#define YEARS_TO_KOHRAH_VICTORY (optDeCleansing ? 100 : 4)

// A structure describing how many bits are used for each game state value.
typedef struct GameStateBitMap GameStateBitMap;
struct GameStateBitMap {
	const char *name;
	BYTE numBits;
};

size_t totalBitsForGameState (const GameStateBitMap *bm, int rev);
int getGameStateRevByBytes (const GameStateBitMap *bm, int bytes);
BOOLEAN serialiseGameState (const GameStateBitMap *bm,
		BYTE **buf, size_t *numBytes);
BOOLEAN deserialiseGameState (const GameStateBitMap *bm,
		const BYTE *buf, size_t numBytes, int rev);

#define START_GAME_STATE enum {
#define ADD_GAME_STATE(SName,NumBits) SName, END_##SName = SName + NumBits - 1,
#define END_GAME_STATE NUM_GAME_STATE_BITS };

// This enum is now only used for the symbolic names, and the comments.
// XXX: When all the dialogs are moved to Lua scripts, this will become
// obsolete. Perhaps it would be best to move the comments to
// content/base/script/initgame/initprops.lua then.
START_GAME_STATE
		/* Shofixti states */
	ADD_GAME_STATE (SHOFIXTI_VISITS, 3)
	ADD_GAME_STATE (SHOFIXTI_STACK1, 2)
	ADD_GAME_STATE (SHOFIXTI_STACK2, 3)
	ADD_GAME_STATE (SHOFIXTI_STACK3, 2)
	ADD_GAME_STATE (SHOFIXTI_KIA, 1)
	ADD_GAME_STATE (SHOFIXTI_BRO_KIA, 1)
	ADD_GAME_STATE (SHOFIXTI_RECRUITED, 1)

	ADD_GAME_STATE (SHOFIXTI_MAIDENS, 1) /* Did you find the babes yet? */
	ADD_GAME_STATE (MAIDENS_ON_SHIP, 1)
	ADD_GAME_STATE (BATTLE_SEGUE, 1)
			/* Set to 0 in init_xxx_comm() if communications directly
			 * follows an encounter.
			 * Set to 1 in init_xxx_comm() if the player gets to decide
			 * whether to attack or talk.
			 * Set to 1 in communication when battle follows the
			 * communication. It is still valid when uninit_xxx_comm() gets
			 * called after combat or communication.
			 */
	ADD_GAME_STATE (PLANETARY_LANDING, 1)
	ADD_GAME_STATE (PLANETARY_CHANGE, 1)
			/* Flag set to 1 when the planet information for the current
			 * world is changed since it was last saved to the starinfo.dat
			 * file. Set when picking up bio, mineral, or energy nodes.
			 * When there's no current world, it should be 0.
			 */

		/* Spathi states */
	ADD_GAME_STATE (SPATHI_VISITS, 3)
	ADD_GAME_STATE (SPATHI_HOME_VISITS, 3)
	ADD_GAME_STATE (FOUND_PLUTO_SPATHI, 2)
			/* 0 - Haven't met Fwiffo.
			 * 1 - Met Fwiffo on Pluto, now talking to him.
			 * 2 - Met Fwiffo on Pluto, after dialog.
			 * 3 - Met Fwiffo, and have reported to the Safe Ones on
			 *     the Spathi moon that he was either killed, or that
			 *     you have him on board.
			 */
	ADD_GAME_STATE (SPATHI_SHIELDED_SELVES, 1)
	ADD_GAME_STATE (SPATHI_CREATURES_EXAMINED, 1)
	ADD_GAME_STATE (SPATHI_CREATURES_ELIMINATED, 1)
	ADD_GAME_STATE (UMGAH_BROADCASTERS, 1)
	ADD_GAME_STATE (SPATHI_MANNER, 2)
	ADD_GAME_STATE (SPATHI_QUEST, 1)
	ADD_GAME_STATE (LIED_ABOUT_CREATURES, 2)
	ADD_GAME_STATE (SPATHI_PARTY, 1)
	ADD_GAME_STATE (KNOW_SPATHI_PASSWORD, 1)

	ADD_GAME_STATE (ILWRATH_HOME_VISITS, 3)
	ADD_GAME_STATE (ILWRATH_CHMMR_VISITS, 1)

	ADD_GAME_STATE (ARILOU_SPACE, 1)
			/* 0 if the periodically opening QuasiSpace portal is
			 * closed or closing.
			 * 1 if the periodically opening QuasiSpace portal is
			 * open or opening.
			 */
	ADD_GAME_STATE (ARILOU_SPACE_SIDE, 2)
			/* 0 if in HyperSpace and not just emerged from the periodically
			 * opening QuasiSpace portal.
			 * 1 if in HyperSpace and just emerged from the periodically
			 * QuasiSpace portal (still on the portal).
			 * 2 if in QuasiSpace and just emerged from the periodically
			 * opening portal (still on the portal).
			 * 3 if in QuasiSpace and not just emerged from the
			 * periodically opening portal.
			 */
	ADD_GAME_STATE (ARILOU_SPACE_COUNTER, 4)
			/* Keeps track of how far the periodically opening QuasiSpace
			 * portal is open. (This determines the image)
			 * 0 <= ARILOU_SPACE_COUNTER <= 9
			 * 0 means totally closed.
			 * 9 means completely open.
			 */

	ADD_GAME_STATE (LANDER_SHIELDS, 4)

	ADD_GAME_STATE (MET_MELNORME, 1)
	ADD_GAME_STATE (MELNORME_RESCUE_REFUSED, 1)
	ADD_GAME_STATE (MELNORME_RESCUE_COUNT, 3)
	ADD_GAME_STATE (TRADED_WITH_MELNORME, 1)
	ADD_GAME_STATE (WHY_MELNORME_PURPLE, 1)
	ADD_GAME_STATE (MELNORME_CREDIT0, 8)
	ADD_GAME_STATE (MELNORME_CREDIT1, 8)
	ADD_GAME_STATE (MELNORME_BUSINESS_COUNT, 2)
	ADD_GAME_STATE (MELNORME_YACK_STACK0, 2)
	ADD_GAME_STATE (MELNORME_YACK_STACK1, 2)
	ADD_GAME_STATE (MELNORME_YACK_STACK2, 4)
	ADD_GAME_STATE (MELNORME_YACK_STACK3, 3)
	ADD_GAME_STATE (MELNORME_YACK_STACK4, 2)
	ADD_GAME_STATE (WHY_MELNORME_BLUE, 1)
	ADD_GAME_STATE (MELNORME_ANGER, 2)
	ADD_GAME_STATE (MELNORME_MIFFED_COUNT, 2)
	ADD_GAME_STATE (MELNORME_PISSED_COUNT, 2)
	ADD_GAME_STATE (MELNORME_HATE_COUNT, 2)

	ADD_GAME_STATE (PROBE_MESSAGE_DELIVERED, 1)
	ADD_GAME_STATE (PROBE_ILWRATH_ENCOUNTER, 1)

	ADD_GAME_STATE (STARBASE_AVAILABLE, 1)
	ADD_GAME_STATE (STARBASE_VISITED, 1)
	ADD_GAME_STATE (RADIOACTIVES_PROVIDED, 1)
	ADD_GAME_STATE (LANDERS_LOST, 1)
	ADD_GAME_STATE (GIVEN_FUEL_BEFORE, 1)

	ADD_GAME_STATE (AWARE_OF_SAMATRA, 1)
	ADD_GAME_STATE (YEHAT_CAVALRY_ARRIVED, 1)
	ADD_GAME_STATE (URQUAN_MESSED_UP, 1)

	ADD_GAME_STATE (MOONBASE_DESTROYED, 1)
	ADD_GAME_STATE (WILL_DESTROY_BASE, 1)

	ADD_GAME_STATE (WIMBLIS_TRIDENT_ON_SHIP, 1)
	ADD_GAME_STATE (GLOWING_ROD_ON_SHIP, 1)

	ADD_GAME_STATE (KOHR_AH_KILLED_ALL, 1)

	ADD_GAME_STATE (STARBASE_YACK_STACK1, 1)

	ADD_GAME_STATE (DISCUSSED_PORTAL_SPAWNER, 1)
	ADD_GAME_STATE (DISCUSSED_TALKING_PET, 1)
	ADD_GAME_STATE (DISCUSSED_UTWIG_BOMB, 1)
	ADD_GAME_STATE (DISCUSSED_SUN_EFFICIENCY, 1)
	ADD_GAME_STATE (DISCUSSED_ROSY_SPHERE, 1)
	ADD_GAME_STATE (DISCUSSED_AQUA_HELIX, 1)
	ADD_GAME_STATE (DISCUSSED_CLEAR_SPINDLE, 1)
	ADD_GAME_STATE (DISCUSSED_ULTRON, 1)
	ADD_GAME_STATE (DISCUSSED_MAIDENS, 1)
	ADD_GAME_STATE (DISCUSSED_UMGAH_HYPERWAVE, 1)
	ADD_GAME_STATE (DISCUSSED_BURVIX_HYPERWAVE, 1)
	ADD_GAME_STATE (SYREEN_WANT_PROOF, 1)
	ADD_GAME_STATE (PLAYER_HAVING_SEX, 1)
	ADD_GAME_STATE (MET_ARILOU, 1)
	ADD_GAME_STATE (DISCUSSED_TAALO_PROTECTOR, 1)
	ADD_GAME_STATE (DISCUSSED_EGG_CASING0, 1)
	ADD_GAME_STATE (DISCUSSED_EGG_CASING1, 1)
	ADD_GAME_STATE (DISCUSSED_EGG_CASING2, 1)
	ADD_GAME_STATE (DISCUSSED_SYREEN_SHUTTLE, 1)
	ADD_GAME_STATE (DISCUSSED_VUX_BEAST, 1)
	ADD_GAME_STATE (DISCUSSED_DESTRUCT_CODE, 1)
	ADD_GAME_STATE (DISCUSSED_URQUAN_WARP, 1)
	ADD_GAME_STATE (DISCUSSED_WIMBLIS_TRIDENT, 1)
	ADD_GAME_STATE (DISCUSSED_GLOWING_ROD, 1)

	ADD_GAME_STATE (ATTACKED_DRUUGE, 1)

	ADD_GAME_STATE (NEW_ALLIANCE_NAME, 2)

	ADD_GAME_STATE (PORTAL_COUNTER, 4)
			/* Set to 1 when the player opens a QuasiSpace portal.
			 * It will then be increased to 10, at which time
			 * the portal is completely open. (This determines the image).
			 */

	ADD_GAME_STATE (BURVIXESE_BROADCASTERS, 1)
	ADD_GAME_STATE (BURV_BROADCASTERS_ON_SHIP, 1)

	ADD_GAME_STATE (UTWIG_BOMB, 1)
	ADD_GAME_STATE (UTWIG_BOMB_ON_SHIP, 1)

	ADD_GAME_STATE (AQUA_HELIX, 1)
	ADD_GAME_STATE (AQUA_HELIX_ON_SHIP, 1)

	ADD_GAME_STATE (SUN_DEVICE, 1)
	ADD_GAME_STATE (SUN_DEVICE_ON_SHIP, 1)

	ADD_GAME_STATE (TAALO_PROTECTOR, 1)
	ADD_GAME_STATE (TAALO_PROTECTOR_ON_SHIP, 1)

	ADD_GAME_STATE (SHIP_VAULT_UNLOCKED, 1)
	ADD_GAME_STATE (SYREEN_SHUTTLE, 1)

	ADD_GAME_STATE (PORTAL_KEY, 1)
	ADD_GAME_STATE (PORTAL_KEY_ON_SHIP, 1)

	ADD_GAME_STATE (VUX_BEAST, 1)
	ADD_GAME_STATE (VUX_BEAST_ON_SHIP, 1)

	ADD_GAME_STATE (TALKING_PET, 1)
	ADD_GAME_STATE (TALKING_PET_ON_SHIP, 1)

	ADD_GAME_STATE (MOONBASE_ON_SHIP, 1)

	ADD_GAME_STATE (KOHR_AH_FRENZY, 1)
	ADD_GAME_STATE (KOHR_AH_VISITS, 2)
	ADD_GAME_STATE (KOHR_AH_BYES, 1)

	ADD_GAME_STATE (SLYLANDRO_HOME_VISITS, 3)
	ADD_GAME_STATE (DESTRUCT_CODE_ON_SHIP, 1)

	ADD_GAME_STATE (ILWRATH_VISITS, 3)
	ADD_GAME_STATE (ILWRATH_DECEIVED, 1)
	ADD_GAME_STATE (FLAGSHIP_CLOAKED, 1)

	ADD_GAME_STATE (MYCON_VISITS, 3)
	ADD_GAME_STATE (MYCON_HOME_VISITS, 3)
	ADD_GAME_STATE (MYCON_AMBUSH, 1)
	ADD_GAME_STATE (MYCON_FELL_FOR_AMBUSH, 1)
			/* Set to 1 when the Mycon have been told about Organon
			 * and are moving towards it.
			 */

	ADD_GAME_STATE (GLOBAL_FLAGS_AND_DATA, 8)
			/* This state seems to be used to distinguish between different
			 * places where one may have an conversation with an alien.
			 * Like home world, other world, space.
			 * Why this needs 8 bits I don't know. Only specific
			 * combinations of bits seem to be used (0, 1, or all bits).
			 * A closer investigation is desirable. - SvdB
			 * Bit 4 is set when initiating communication with the Ilwrath
			 * 		homeworld by means of a HyperWave Broadcaster.
			 * Bit 5 is set when initiating communication with an Ilwrath
			 * 		ship by means of a HyperWave Broadcaster.
			 * All bits are cleared when communication is over.
			 */

	ADD_GAME_STATE (ORZ_VISITS, 3)
	ADD_GAME_STATE (TAALO_VISITS, 3)
	ADD_GAME_STATE (ORZ_MANNER, 2)

	ADD_GAME_STATE (PROBE_EXHIBITED_BUG, 1)
	ADD_GAME_STATE (CLEAR_SPINDLE_ON_SHIP, 1)

	ADD_GAME_STATE (URQUAN_VISITS, 3)
	ADD_GAME_STATE (PLAYER_HYPNOTIZED, 1)

	ADD_GAME_STATE (VUX_VISITS, 3)
	ADD_GAME_STATE (VUX_HOME_VISITS, 3)
	ADD_GAME_STATE (ZEX_VISITS, 3)
	ADD_GAME_STATE (ZEX_IS_DEAD, 1)
	ADD_GAME_STATE (KNOW_ZEX_WANTS_MONSTER, 1)

	ADD_GAME_STATE (UTWIG_VISITS, 3)
	ADD_GAME_STATE (UTWIG_HOME_VISITS, 3)
	ADD_GAME_STATE (BOMB_VISITS, 3)
	ADD_GAME_STATE (ULTRON_CONDITION, 3)
			/* 0 if the Supox still have the Ultron
			 * 1 if the Captain has the Ultron, completely broken
			 * 2 if the Captain has the Ultron, with 1 fix
			 * 3 if the Captain has the Ultron, with 2 fixes
			 * 4 if the Captain has the Ultron, completely restored
			 * 5 if the Ultron has been returned to the Utwig
			 */
	ADD_GAME_STATE (UTWIG_HAVE_ULTRON, 1)
	ADD_GAME_STATE (BOMB_UNPROTECTED, 1)

	ADD_GAME_STATE (TAALO_UNPROTECTED, 1)

	ADD_GAME_STATE (TALKING_PET_VISITS, 3)
	ADD_GAME_STATE (TALKING_PET_HOME_VISITS, 3)
	ADD_GAME_STATE (UMGAH_ZOMBIE_BLOBBIES, 1)
			/* The Umgah have come under the influence of the Talking Pet */
	ADD_GAME_STATE (KNOW_UMGAH_ZOMBIES, 1)
			/* The Captain is aware that something is up with the Umgah */

	ADD_GAME_STATE (ARILOU_VISITS, 3)
	ADD_GAME_STATE (ARILOU_HOME_VISITS, 3)
	ADD_GAME_STATE (KNOW_ARILOU_WANT_WRECK, 1)
	ADD_GAME_STATE (ARILOU_CHECKED_UMGAH, 2)
	ADD_GAME_STATE (PORTAL_SPAWNER, 1)
	ADD_GAME_STATE (PORTAL_SPAWNER_ON_SHIP, 1)

	ADD_GAME_STATE (UMGAH_VISITS, 3)
	ADD_GAME_STATE (UMGAH_HOME_VISITS, 3)
	ADD_GAME_STATE (MET_NORMAL_UMGAH, 1)

	ADD_GAME_STATE (SYREEN_HOME_VISITS, 3)
	ADD_GAME_STATE (SYREEN_SHUTTLE_ON_SHIP, 1)
	ADD_GAME_STATE (KNOW_SYREEN_VAULT, 1)

	ADD_GAME_STATE (EGG_CASE0_ON_SHIP, 1)
	ADD_GAME_STATE (SUN_DEVICE_UNGUARDED, 1)

	ADD_GAME_STATE (ROSY_SPHERE_ON_SHIP, 1)
			/* The Rosy Sphere is aboard the flagship, i.e. It has been
			 * acquired from the Druuge, but not yet inserted in the broken
			 * Ultron. cf. ROSY_SPHERE */

	ADD_GAME_STATE (CHMMR_HOME_VISITS, 3)
	ADD_GAME_STATE (CHMMR_EMERGING, 1)
	ADD_GAME_STATE (CHMMR_UNLEASHED, 1)
	ADD_GAME_STATE (CHMMR_BOMB_STATE, 2)
			/* 0 - Nothing is known about the Precursor Bomb.
			 * 1 - The captain knows from the Chmmr that some extremely
			 *     powerful weapon is needed to destroy the Sa-Matra.
			 * 2 - Installation of the precursor bomb has started.
			 * 3 - Left the starbase after installation of the Precursor bomb.
			 */

	ADD_GAME_STATE (DRUUGE_DISCLAIMER, 1)

	ADD_GAME_STATE (YEHAT_VISITS, 3)
	ADD_GAME_STATE (YEHAT_REBEL_VISITS, 3)
	ADD_GAME_STATE (YEHAT_HOME_VISITS, 3)
	ADD_GAME_STATE (YEHAT_CIVIL_WAR, 1)
	ADD_GAME_STATE (YEHAT_ABSORBED_PKUNK, 1)
	ADD_GAME_STATE (YEHAT_SHIP_MONTH, 4)
	ADD_GAME_STATE (YEHAT_SHIP_DAY, 5)
	ADD_GAME_STATE (YEHAT_SHIP_YEAR, 5)

	ADD_GAME_STATE (CLEAR_SPINDLE, 1)
	ADD_GAME_STATE (PKUNK_VISITS, 3)
	ADD_GAME_STATE (PKUNK_HOME_VISITS, 3)
	ADD_GAME_STATE (PKUNK_SHIP_MONTH, 4)
			/* The month in PKUNK_SHIP_YEAR that new ships are available
			 * from the Pkunk. */
	ADD_GAME_STATE (PKUNK_SHIP_DAY, 5)
			/* The day of the month in PKUNK_SHIP_MONTH in PKUNK_SHIP_YEAR
			 * that new ships are available. */
	ADD_GAME_STATE (PKUNK_SHIP_YEAR, 5)
			/* The year that new ships are available from the Pkunk
			 * (stored as an offset from the year the game starts). */
	ADD_GAME_STATE (PKUNK_MISSION, 3)

	ADD_GAME_STATE (SUPOX_VISITS, 3)
	ADD_GAME_STATE (SUPOX_HOME_VISITS, 3)

	ADD_GAME_STATE (THRADD_VISITS, 3)
	ADD_GAME_STATE (THRADD_HOME_VISITS, 3)
	ADD_GAME_STATE (HELIX_VISITS, 3)
	ADD_GAME_STATE (HELIX_UNPROTECTED, 1)
	ADD_GAME_STATE (THRADD_CULTURE, 2)
	ADD_GAME_STATE (THRADD_MISSION, 3)
			/* 0 if the Thraddash fleet hasn't left the Thraddash home world.
			 * 1 if the Thraddash are heading towards Kohr-Ah territory.
			 * 2 if the Thraddash are fighting the Kohr-Ah.
			 * 3 if the Thraddash are returning from Kohr-Ah territory.
			 * 4 if the Thraddash fleet is back at the Thraddash home world.
			 */

	ADD_GAME_STATE (DRUUGE_VISITS, 3)
	ADD_GAME_STATE (DRUUGE_HOME_VISITS, 3)
	ADD_GAME_STATE (ROSY_SPHERE, 1)
			/* The play has or has had the Rosy Sphere.
			 * cf. ROSY_SHERE_ON_SHIP */
	ADD_GAME_STATE (SCANNED_MAIDENS, 1)
	ADD_GAME_STATE (SCANNED_FRAGMENTS, 1)
	ADD_GAME_STATE (SCANNED_CASTER, 1)
	ADD_GAME_STATE (SCANNED_SPAWNER, 1)
	ADD_GAME_STATE (SCANNED_ULTRON, 1)

	ADD_GAME_STATE (ZOQFOT_INFO, 2)
	ADD_GAME_STATE (ZOQFOT_HOSTILE, 1)
	ADD_GAME_STATE (ZOQFOT_HOME_VISITS, 3)
	ADD_GAME_STATE (MET_ZOQFOT, 1)
	ADD_GAME_STATE (ZOQFOT_DISTRESS, 2)
			/* 0 if the Zoq-Fot-Pik aren't in distress
			 * 1 if the Zoq-Fot-Pik are under attack by the Kohr-Ah
			 * 2 if the Zoq-Fot-Pik have been destroyed because of this
			 *   attack (not by the Kohr-Ah final victory cleansing)
			 */

	ADD_GAME_STATE (EGG_CASE1_ON_SHIP, 1)
	ADD_GAME_STATE (EGG_CASE2_ON_SHIP, 1)
	ADD_GAME_STATE (MYCON_SUN_VISITS, 3)
	ADD_GAME_STATE (ORZ_HOME_VISITS, 3)

	ADD_GAME_STATE (MELNORME_FUEL_PROCEDURE, 1)
	ADD_GAME_STATE (MELNORME_TECH_PROCEDURE, 1)
	ADD_GAME_STATE (MELNORME_INFO_PROCEDURE, 1)

	ADD_GAME_STATE (MELNORME_TECH_STACK, 4) // Unused
			/* MELNORME_TECH_STACK is now unused */
	ADD_GAME_STATE (MELNORME_EVENTS_INFO_STACK, 5)
	ADD_GAME_STATE (MELNORME_ALIEN_INFO_STACK, 5)
	ADD_GAME_STATE (MELNORME_HISTORY_INFO_STACK, 5)

	ADD_GAME_STATE (RAINBOW_WORLD0, 8)
			/* Low byte of a bit array, one bit per rainbow world.
			 * Each bit is set if the rainbow world has been visited.
			 * The lowest bit is for the first star in the star_array
			 * with RAINBOW_DEFINED, and so on.
			 */
	ADD_GAME_STATE (RAINBOW_WORLD1, 2)
			/* High 2 bits of the bit array of which RAINBOW_WORLD0
			 * is the low byte.
			 */
	ADD_GAME_STATE (MELNORME_RAINBOW_COUNT, 4)
			/* The number of rainbow world locations sold to the Melnorme. */

	ADD_GAME_STATE (USED_BROADCASTER, 1)
	ADD_GAME_STATE (BROADCASTER_RESPONSE, 1)

	ADD_GAME_STATE (IMPROVED_LANDER_SPEED, 1)
	ADD_GAME_STATE (IMPROVED_LANDER_CARGO, 1)
	ADD_GAME_STATE (IMPROVED_LANDER_SHOT, 1)

	ADD_GAME_STATE (MET_ORZ_BEFORE, 1)
	ADD_GAME_STATE (YEHAT_REBEL_TOLD_PKUNK, 1)
	ADD_GAME_STATE (PLAYER_HAD_SEX, 1)
	ADD_GAME_STATE (UMGAH_BROADCASTERS_ON_SHIP, 1)

	ADD_GAME_STATE (LIGHT_MINERAL_LOAD, 3)
			/* Number of times the captain has brought in a light mineral
			 * load (<1000 RU). Max 6. */
	ADD_GAME_STATE (MEDIUM_MINERAL_LOAD, 3)
			/* Number of times the captain has brought in a medium mineral
			 * load (>=1000 RU, <2500 RU). Max 6. */
	ADD_GAME_STATE (HEAVY_MINERAL_LOAD, 3)
			/* Number of times the captain has brought in a heavy mineral
			 * load (>=2500 RU). Max 6. */

	ADD_GAME_STATE (STARBASE_BULLETS, 32)

	ADD_GAME_STATE (STARBASE_MONTH, 4)
	ADD_GAME_STATE (STARBASE_DAY, 5)

	ADD_GAME_STATE (CREW_SOLD_TO_DRUUGE0, 8)
	ADD_GAME_STATE (CREW_PURCHASED0, 8)
	ADD_GAME_STATE (CREW_PURCHASED1, 8)

	ADD_GAME_STATE (URQUAN_PROTECTING_SAMATRA, 1)

#define THRADDASH_BODY_THRESHOLD DIF_CASE(25, 15, 30)
	ADD_GAME_STATE (THRADDASH_BODY_COUNT, 5)

	ADD_GAME_STATE (UTWIG_SUPOX_MISSION, 3)
			/* 0 if the Utwig and Supox fleet haven't left their home world.
			 * 1 if the U&S are on their way towards the Kohr-Ah
			 * 2 if the U&S are fighting the Kohr-Ah (first 80 days)
			 * 3 does not occur
             * 4 if the U&S are fighting the Kohr-Ah (second 80 days)
			 * 5 if the U&S are returning home.
			 * 6 if the U&S are back at their home world.
			 */
	ADD_GAME_STATE (SPATHI_INFO, 3)

	ADD_GAME_STATE (ILWRATH_INFO, 2)
	ADD_GAME_STATE (ILWRATH_GODS_SPOKEN, 4)
	ADD_GAME_STATE (ILWRATH_WORSHIP, 2)
	ADD_GAME_STATE (ILWRATH_FIGHT_THRADDASH, 1)

	ADD_GAME_STATE (READY_TO_CONFUSE_URQUAN, 1)
	ADD_GAME_STATE (URQUAN_HYPNO_VISITS, 1)
	ADD_GAME_STATE (MENTIONED_PET_COMPULSION, 1)
	ADD_GAME_STATE (URQUAN_INFO, 2)
	ADD_GAME_STATE (KNOW_URQUAN_STORY, 2)

	ADD_GAME_STATE (MYCON_INFO, 4)
	ADD_GAME_STATE (MYCON_RAMBLE, 5)
	ADD_GAME_STATE (KNOW_ABOUT_SHATTERED, 2)
			/* 0 if the player doesn't known about shattered worlds
			 * 1 if the player has encountered a shattered world
			 * 2 if the player knows that shatterred worlds are caused
			 *   by Mycon deep children.
			 * 3 if the player has told the Syreen that Mycon Deep Children
			 *   cause shattered worlds. Proof doesn't have to be presented
			 *   yet at this time.
			 */
	ADD_GAME_STATE (MYCON_INSULTS, 3)
	ADD_GAME_STATE (MYCON_KNOW_AMBUSH, 1)
			/* Set to 1 when the Mycon have been butchered at Organon,
			 * just before the remaining Mycon head back home.
			 */

	ADD_GAME_STATE (SYREEN_INFO, 2)
	ADD_GAME_STATE (KNOW_SYREEN_WORLD_SHATTERED, 1)
	ADD_GAME_STATE (SYREEN_KNOW_ABOUT_MYCON, 1)

	ADD_GAME_STATE (TALKING_PET_INFO, 3)
	ADD_GAME_STATE (TALKING_PET_SUGGESTIONS, 3)
	ADD_GAME_STATE (LEARNED_TALKING_PET, 1)
	ADD_GAME_STATE (DNYARRI_LIED, 1)
			/* Set when the Talking Pet tells you his version of their
			 * race's history with the Ur-Quan.
			 * Cleared once you confront him about this lie.
			 */
	ADD_GAME_STATE (SHIP_TO_COMPEL, 1)

	ADD_GAME_STATE (ORZ_GENERAL_INFO, 2)
	ADD_GAME_STATE (ORZ_PERSONAL_INFO, 3)
	ADD_GAME_STATE (ORZ_ANDRO_STATE, 2)
	ADD_GAME_STATE (REFUSED_ORZ_ALLIANCE, 1)

	ADD_GAME_STATE (PKUNK_MANNER, 2)
			/* 0 not met the Pkunk
			 * 1 fought the Pkunk, but relations are still salvagable.
			 * 2 hostile relations with the Pkunk, no way back.
			 * 3 friendly relations with the Pkunk
			 */
	ADD_GAME_STATE (PKUNK_ON_THE_MOVE, 1)
	ADD_GAME_STATE (PKUNK_FLEET, 2)
	ADD_GAME_STATE (PKUNK_MIGRATE, 2)
	ADD_GAME_STATE (PKUNK_RETURN, 1)
	ADD_GAME_STATE (PKUNK_WORRY, 2)
	ADD_GAME_STATE (PKUNK_INFO, 3)
	ADD_GAME_STATE (PKUNK_WAR, 2)
	ADD_GAME_STATE (PKUNK_FORTUNE, 3)
	ADD_GAME_STATE (PKUNK_MIGRATE_VISITS, 3)
	ADD_GAME_STATE (PKUNK_REASONS, 4)
	ADD_GAME_STATE (PKUNK_SWITCH, 1)
	ADD_GAME_STATE (PKUNK_SENSE_VICTOR, 1)

	ADD_GAME_STATE (KOHR_AH_REASONS, 2)
	ADD_GAME_STATE (KOHR_AH_PLEAD, 2)
	ADD_GAME_STATE (KOHR_AH_INFO, 2)
	ADD_GAME_STATE (KNOW_KOHR_AH_STORY, 2)
	ADD_GAME_STATE (KOHR_AH_SENSES_EVIL, 1)
	ADD_GAME_STATE (URQUAN_SENSES_EVIL, 1)

	ADD_GAME_STATE (SLYLANDRO_PROBE_VISITS, 3)
	ADD_GAME_STATE (SLYLANDRO_PROBE_THREAT, 2)
	ADD_GAME_STATE (SLYLANDRO_PROBE_WRONG, 2)
	ADD_GAME_STATE (SLYLANDRO_PROBE_ID, 2)
	ADD_GAME_STATE (SLYLANDRO_PROBE_INFO, 2)
	ADD_GAME_STATE (SLYLANDRO_PROBE_EXIT, 2)

	ADD_GAME_STATE (UMGAH_HOSTILE, 1)
	ADD_GAME_STATE (UMGAH_EVIL_BLOBBIES, 1)
	ADD_GAME_STATE (UMGAH_MENTIONED_TRICKS, 2)

	ADD_GAME_STATE (BOMB_CARRIER, 1)
			/* 0 when the flagship is not in battle, or it doesn't have the
			 *   enhanced precursor bomb installed.
			 * 1 when the flagship is in battle and the bomb is installed.
			 * This determines whether you can flee (if the warp escape unit
			 * is installed at all), and whether taking the ship into the
			 * Sa-Matra defense structure will trigger the end of the game.
			 */
	
	ADD_GAME_STATE (THRADD_MANNER, 1)
	ADD_GAME_STATE (THRADD_INTRO, 2)
	ADD_GAME_STATE (THRADD_DEMEANOR, 3)
	ADD_GAME_STATE (THRADD_INFO, 2)
	ADD_GAME_STATE (THRADD_BODY_LEVEL, 2)
	ADD_GAME_STATE (THRADD_MISSION_VISITS, 1)
	ADD_GAME_STATE (THRADD_STACK_1, 3)
	ADD_GAME_STATE (THRADD_HOSTILE_STACK_2, 1)
	ADD_GAME_STATE (THRADD_HOSTILE_STACK_3, 1)
	ADD_GAME_STATE (THRADD_HOSTILE_STACK_4, 1)
	ADD_GAME_STATE (THRADD_HOSTILE_STACK_5, 1)

	ADD_GAME_STATE (CHMMR_STACK, 2)

	ADD_GAME_STATE (ARILOU_MANNER, 2)
	ADD_GAME_STATE (NO_PORTAL_VISITS, 1)
	ADD_GAME_STATE (ARILOU_STACK_1, 2)
	ADD_GAME_STATE (ARILOU_STACK_2, 1)
	ADD_GAME_STATE (ARILOU_STACK_3, 2)
	ADD_GAME_STATE (ARILOU_STACK_4, 1)
	ADD_GAME_STATE (ARILOU_STACK_5, 2)
	ADD_GAME_STATE (ARILOU_INFO, 2)
	ADD_GAME_STATE (ARILOU_HINTS, 2)

	ADD_GAME_STATE (DRUUGE_MANNER, 1)
	ADD_GAME_STATE (DRUUGE_SPACE_INFO, 2)
	ADD_GAME_STATE (DRUUGE_HOME_INFO, 2)
	ADD_GAME_STATE (DRUUGE_SALVAGE, 1)
	ADD_GAME_STATE (KNOW_DRUUGE_SLAVERS, 2)
	ADD_GAME_STATE (FRAGMENTS_BOUGHT, 2)

	ADD_GAME_STATE (ZEX_STACK_1, 2)
	ADD_GAME_STATE (ZEX_STACK_2, 2)
	ADD_GAME_STATE (ZEX_STACK_3, 2)

	ADD_GAME_STATE (VUX_INFO, 2)
	ADD_GAME_STATE (VUX_STACK_1, 4)
	ADD_GAME_STATE (VUX_STACK_2, 2)
	ADD_GAME_STATE (VUX_STACK_3, 2)
	ADD_GAME_STATE (VUX_STACK_4, 2)

	ADD_GAME_STATE (SHOFIXTI_STACK4, 2)

	ADD_GAME_STATE (YEHAT_REBEL_INFO, 3)
	ADD_GAME_STATE (YEHAT_ROYALIST_INFO, 1)
	ADD_GAME_STATE (YEHAT_ROYALIST_TOLD_PKUNK, 1)
	ADD_GAME_STATE (NO_YEHAT_ALLY_HOME, 1)
	ADD_GAME_STATE (NO_YEHAT_HELP_HOME, 1)
	ADD_GAME_STATE (NO_YEHAT_INFO, 1)
	ADD_GAME_STATE (NO_YEHAT_ALLY_SPACE, 2)
	ADD_GAME_STATE (NO_YEHAT_HELP_SPACE, 2)

	ADD_GAME_STATE (ZOQFOT_KNOW_MASK, 4)

	ADD_GAME_STATE (SUPOX_HOSTILE, 1)
	ADD_GAME_STATE (SUPOX_INFO, 1)
	ADD_GAME_STATE (SUPOX_WAR_NEWS, 2)
	ADD_GAME_STATE (SUPOX_ULTRON_HELP, 1)
	ADD_GAME_STATE (SUPOX_STACK1, 3)
	ADD_GAME_STATE (SUPOX_STACK2, 2)

	ADD_GAME_STATE (UTWIG_HOSTILE, 1)
	ADD_GAME_STATE (UTWIG_INFO, 1)
	ADD_GAME_STATE (UTWIG_WAR_NEWS, 2)
	ADD_GAME_STATE (UTWIG_STACK1, 3)
	ADD_GAME_STATE (UTWIG_STACK2, 2)
	ADD_GAME_STATE (BOMB_INFO, 1)
	ADD_GAME_STATE (BOMB_STACK1, 2)
	ADD_GAME_STATE (BOMB_STACK2, 2)

	ADD_GAME_STATE (SLYLANDRO_KNOW_BROKEN, 1)
	ADD_GAME_STATE (PLAYER_KNOWS_PROBE, 1)
	ADD_GAME_STATE (PLAYER_KNOWS_PROGRAM, 1)
	ADD_GAME_STATE (PLAYER_KNOWS_EFFECTS, 1)
	ADD_GAME_STATE (PLAYER_KNOWS_PRIORITY, 1)
	ADD_GAME_STATE (SLYLANDRO_STACK1, 3)
	ADD_GAME_STATE (SLYLANDRO_STACK2, 1)
	ADD_GAME_STATE (SLYLANDRO_STACK3, 2)
	ADD_GAME_STATE (SLYLANDRO_STACK4, 2)
	ADD_GAME_STATE (SLYLANDRO_STACK5, 1)
	ADD_GAME_STATE (SLYLANDRO_STACK6, 1)
	ADD_GAME_STATE (SLYLANDRO_STACK7, 2)
	ADD_GAME_STATE (SLYLANDRO_STACK8, 2)
	ADD_GAME_STATE (SLYLANDRO_STACK9, 2)
	ADD_GAME_STATE (SLYLANDRO_KNOW_EARTH, 1)
	ADD_GAME_STATE (SLYLANDRO_KNOW_EXPLORE, 1)
	ADD_GAME_STATE (SLYLANDRO_KNOW_GATHER, 1)
	ADD_GAME_STATE (SLYLANDRO_KNOW_URQUAN, 2)
	ADD_GAME_STATE (RECALL_VISITS, 2)

	ADD_GAME_STATE (SLYLANDRO_MULTIPLIER, 3)
	ADD_GAME_STATE (KNOW_SPATHI_QUEST, 1)
	ADD_GAME_STATE (KNOW_SPATHI_EVIL, 1)

	ADD_GAME_STATE (BATTLE_PLANET, 8)
	ADD_GAME_STATE (ESCAPE_COUNTER, 8)

	ADD_GAME_STATE (CREW_SOLD_TO_DRUUGE1, 8)
	ADD_GAME_STATE (PKUNK_DONE_WAR, 1)

	ADD_GAME_STATE (SYREEN_STACK0, 2)
	ADD_GAME_STATE (SYREEN_STACK1, 2)
	ADD_GAME_STATE (SYREEN_STACK2, 2)

	ADD_GAME_STATE (REFUSED_ULTRON_AT_BOMB, 1)
	ADD_GAME_STATE (NO_TRICK_AT_SUN, 1)

	ADD_GAME_STATE (SPATHI_STACK0, 2)
	ADD_GAME_STATE (SPATHI_STACK1, 1)
	ADD_GAME_STATE (SPATHI_STACK2, 1)

	ADD_GAME_STATE (ORZ_STACK0, 1)
	ADD_GAME_STATE (ORZ_STACK1, 1)

/* These state bits are actually offsets into defgrp.dat. They really
 * shouldn't be part of the serialized Game State array! --MCM */
	ADD_GAME_STATE (SHOFIXTI_GRPOFFS, 32)
	ADD_GAME_STATE (ZOQFOT_GRPOFFS, 32)
	ADD_GAME_STATE (MELNORME0_GRPOFFS, 32)
	ADD_GAME_STATE (MELNORME1_GRPOFFS, 32)
	ADD_GAME_STATE (MELNORME2_GRPOFFS, 32)
	ADD_GAME_STATE (MELNORME3_GRPOFFS, 32)
	ADD_GAME_STATE (MELNORME4_GRPOFFS, 32)
	ADD_GAME_STATE (MELNORME5_GRPOFFS, 32)
	ADD_GAME_STATE (MELNORME6_GRPOFFS, 32)
	ADD_GAME_STATE (MELNORME7_GRPOFFS, 32)
	ADD_GAME_STATE (MELNORME8_GRPOFFS, 32)
	ADD_GAME_STATE (URQUAN_PROBE_GRPOFFS, 32)
	ADD_GAME_STATE (COLONY_GRPOFFS, 32)
	ADD_GAME_STATE (SAMATRA_GRPOFFS, 32)

	/* end rev 0, Core UQM v0.8.0 */
	/* begin rev 1, MegaMod v0.8.0.85 */

	// JMS: It is allowed for the autopilot to engage
	ADD_GAME_STATE (AUTOPILOT_OK, 1)
	
	// JMS: Quasispace portal name flags
	ADD_GAME_STATE (KNOW_QS_PORTAL, 16)

	/* end rev 1, MegaMod v0.8.0.85 */
	/* begin rev 2, MegaMod v0.8.1 */

	ADD_GAME_STATE (SYS_VISITED_00, 32)
	ADD_GAME_STATE (SYS_VISITED_01, 32)
	ADD_GAME_STATE (SYS_VISITED_02, 32)
	ADD_GAME_STATE (SYS_VISITED_03, 32)
	ADD_GAME_STATE (SYS_VISITED_04, 32)
	ADD_GAME_STATE (SYS_VISITED_05, 32)
	ADD_GAME_STATE (SYS_VISITED_06, 32)
	ADD_GAME_STATE (SYS_VISITED_07, 32)
	ADD_GAME_STATE (SYS_VISITED_08, 32)
	ADD_GAME_STATE (SYS_VISITED_09, 32)
	ADD_GAME_STATE (SYS_VISITED_10, 32)
	ADD_GAME_STATE (SYS_VISITED_11, 32)
	ADD_GAME_STATE (SYS_VISITED_12, 32)
	ADD_GAME_STATE (SYS_VISITED_13, 32)
	ADD_GAME_STATE (SYS_VISITED_14, 32)
	ADD_GAME_STATE (SYS_VISITED_15, 32)

	ADD_GAME_STATE (KNOW_HOMEWORLD, 18)

	ADD_GAME_STATE (HM_ENCOUNTERS, 9)

	ADD_GAME_STATE (RESERVED, 32)
	/* Beyond the Pale Door 5.0 ("The Scar of the Sa-Matra"):
	 * 32-bit persistent story & Under-Space flags packed into RESERVED
	 * (100% compatible with existing MegaMod savegames). */

	/* end rev 2, MegaMod v0.8.1 */
	/* begin rev 3, MegaMod v0.8.2 */

	ADD_GAME_STATE (SYS_PLYR_MARKER_00, 32)
	ADD_GAME_STATE (SYS_PLYR_MARKER_01, 32)
	ADD_GAME_STATE (SYS_PLYR_MARKER_02, 32)
	ADD_GAME_STATE (SYS_PLYR_MARKER_03, 32)
	ADD_GAME_STATE (SYS_PLYR_MARKER_04, 32)
	ADD_GAME_STATE (SYS_PLYR_MARKER_05, 32)
	ADD_GAME_STATE (SYS_PLYR_MARKER_06, 32)
	ADD_GAME_STATE (SYS_PLYR_MARKER_07, 32)
	ADD_GAME_STATE (SYS_PLYR_MARKER_08, 32)
	ADD_GAME_STATE (SYS_PLYR_MARKER_09, 32)
	ADD_GAME_STATE (SYS_PLYR_MARKER_10, 32)
	ADD_GAME_STATE (SYS_PLYR_MARKER_11, 32)
	ADD_GAME_STATE (SYS_PLYR_MARKER_12, 32)
	ADD_GAME_STATE (SYS_PLYR_MARKER_13, 32)
	ADD_GAME_STATE (SYS_PLYR_MARKER_14, 32)
	ADD_GAME_STATE (SYS_PLYR_MARKER_15, 32)

	ADD_GAME_STATE (LAST_LOCATION_X, 16)
	ADD_GAME_STATE (LAST_LOCATION_Y, 16)

	/* end rev 3, MegaMod v0.8.2 */
	/* begin rev 4, MegaMod v0.8.3 */

	ADD_GAME_STATE (ADV_AUTOPILOT_SAVE_X, 16)
	ADD_GAME_STATE (ADV_AUTOPILOT_SAVE_Y, 16)

	ADD_GAME_STATE (ADV_AUTOPILOT_QUASI_X, 16)
	ADD_GAME_STATE (ADV_AUTOPILOT_QUASI_Y, 16)

	/* end rev 4, MegaMod v0.8.3 */
	/* begin rev 5, MegaMod v0.8.4 */

	ADD_GAME_STATE (SEED_TYPE, 2)

	ADD_GAME_STATE (SUPOX_SHIP_MONTH, 4)
			/* The month that new ships are available from the Supox. */
	ADD_GAME_STATE (SUPOX_SHIP_DAY, 5)
			/* The day of the month in that new ships are available. */
	ADD_GAME_STATE (SUPOX_SHIP_YEAR, 5)
			/* The year that new ships are available from the Supox
			 * (stored as an offset from the year the game starts). */
	ADD_GAME_STATE (UTWIG_SHIP_MONTH, 4)
			/* The month that new ships are available from the Utwig. */
	ADD_GAME_STATE (UTWIG_SHIP_DAY, 5)
			/* The day of the month in that new ships are available. */
	ADD_GAME_STATE (UTWIG_SHIP_YEAR, 5)
			/* The year that new ships are available from the Utwig
			 * (stored as an offset from the year the game starts). */
	ADD_GAME_STATE (REV_5_PAD, 33)
	/* Pale Drift 8.0 persistent flags (rev 6) */
	ADD_GAME_STATE (PD8_FLAGS, 32)
	/* Pale Drift 9.0 Wonders & Hulls persistent flags (rev 7) */
	ADD_GAME_STATE (PD9_FLAGS, 32)
	/* Pale Drift v0.23 Silence, Echo, Requiems & Elders flags (rev 8) */
	ADD_GAME_STATE (PD13_FLAGS, 32)
	/* Pale Drift v0.26 Footprints, Requiem World Mask, Star Relit & Stillness Voices (rev 9) */
	ADD_GAME_STATE (PD14_FLAGS, 32)
	/* Pale Drift v0.27.1 World Depth Sites, Rumors, Knowledge & Once-Only Reactions (rev 10) */
	ADD_GAME_STATE (PD15_SITES_LO, 32)
	ADD_GAME_STATE (PD15_SITES_HI, 24)
	ADD_GAME_STATE (PD15_GOSSIP_LEGACY, 8)
	ADD_GAME_STATE (PD15_FLAGS, 32)
	ADD_GAME_STATE (PD15_REACT_FLAGS, 32)
	/* Pale Drift v0.27.2 Per-Topic Gossip Heard Bitmask (56 topics, rev 11) */
	ADD_GAME_STATE (PD15_GOSSIP_LO, 32)
	ADD_GAME_STATE (PD15_GOSSIP_HI, 24)
	/* Pale Drift v0.28 Echoes of the Frontier: Trail Payoffs, Hollowed, Kesh, Vael-Orr & Bosses (rev 12) */
	ADD_GAME_STATE (PD16_FLAGS, 32)
	/* Pale Drift v0.28.1 Rift-Damaged Flagship Module Bays bitmask (16 bays, rev 13) */
	ADD_GAME_STATE (PD16_DAMAGED_SLOTS, 16)
	/* Pale Drift v0.33 Drift Barter Commodities & 11 Faction-Exclusive Precursor Schematics (rev 14) */
	ADD_GAME_STATE (PD21_TRADE_INV, 32)
	ADD_GAME_STATE (PD21_FACTION_TECH, 32)

	/* end rev 5, MegaMod v0.8.4 */

END_GAME_STATE

// Values for GAME_STATE.glob_flags:
#define READ_SPEED_MASK ((1 << 3) - 1)
#define NUM_READ_SPEEDS 5
#define COMBAT_SPEED_SHIFT 6
#define COMBAT_SPEED_MASK (((1 << 2) - 1) << COMBAT_SPEED_SHIFT)
#define NUM_COMBAT_SPEEDS 4

#define MUSIC_DISABLED (1 << 3)
#define SOUND_DISABLED (1 << 4)
#define CYBORG_ENABLED (1 << 5)

enum
{
	SUPER_MELEE = 0, /* Is also used while in the main menu */
	IN_LAST_BATTLE,
	IN_ENCOUNTER,
	IN_HYPERSPACE /* in HyperSpace or QuasiSpace */,
	IN_INTERPLANETARY,
	WON_LAST_BATTLE,

	/* The following three are only used when displaying save game
	 * summaries */
	IN_QUASISPACE,
	IN_PLANET_ORBIT,
	IN_STARBASE,

	CHECK_PAUSE = MAKE_WORD (0, (1 << 0)),
	IN_BATTLE = MAKE_WORD (0, (1 << 1)),
			/* Is also set while in HyperSpace/QuasiSpace */
	START_ENCOUNTER = MAKE_WORD (0, (1 << 2)),
	START_INTERPLANETARY = MAKE_WORD (0, (1 << 3)),
	CHECK_LOAD = MAKE_WORD (0, (1 << 4)),
	CHECK_RESTART = MAKE_WORD (0, (1 << 5)),
	CHECK_ABORT = MAKE_WORD (0, (1 << 6)),
};
typedef UWORD ACTIVITY;

typedef struct
{
	BYTE glob_flags;
			// See above for the meaning of the bits.

	BYTE CrewCost, FuelCost;
	BYTE ModuleCost[NUM_MODULES];
	BYTE ElementWorth[NUM_ELEMENT_CATEGORIES];

	PRIMITIVE *DisplayArray;
	ACTIVITY CurrentActivity;

	CLOCK_STATE GameClock;

	POINT autopilot;
	POINT ip_location;
	STAMP ShipStamp;
	UWORD ShipFacing;
	BYTE ip_planet;
	BYTE in_orbit;
	VELOCITY_DESC velocity;

	DWORD BattleGroupRef;
	QUEUE avail_race_q;
			/* List of all the races in the game with information
			 * about their ships, and what player knows about their
			 * fleet, center of SoI, status, etc.
			 * queue element is FLEET_INFO */
	QUEUE npc_built_ship_q;
			/* Non-player-character list of ships (during encounter)
			 * queue element is SHIP_FRAGMENT */
	QUEUE ip_group_q;
			/* List of groups present in solarsys (during IP);
			 * queue element is IP_GROUP */
	QUEUE encounter_q;
			/* List of HyperSpace encounters (black globes);
			 * queue element is ENCOUNTER */
	QUEUE built_ship_q;
			/* List of SIS escort ships;
			 * queue element is SHIP_FRAGMENT */
	QUEUE stowed_ship_q;
			/* List of escort ships available at starbase;
			 * queue element is SHIP_FRAGMENT */
} GAME_STATE;

typedef struct
{
	SIS_STATE SIS_state;
	GAME_STATE Game_state;
} GLOBDATA;

extern GLOBDATA GlobData;
#define GLOBAL(f) GlobData.Game_state.f
#define GLOBAL_SIS(f) GlobData.SIS_state.f

#define MAX_ENCOUNTERS  16
#define MAX_BATTLE_GROUPS 32

/* DEFGRP enumeration. These identify scripted TrueSpace encounters
 * more consistently than offsets into the DEFGRPINFO_FILE state
 * file. */
enum {
	DEFGRP_NONE,
	DEFGRP_SHOFIXTI,
	DEFGRP_ZOQFOT,
	DEFGRP_MELNORME0,
	DEFGRP_MELNORME1,
	DEFGRP_MELNORME2,
	DEFGRP_MELNORME3,
	DEFGRP_MELNORME4,
	DEFGRP_MELNORME5,
	DEFGRP_MELNORME6,
	DEFGRP_MELNORME7,
	DEFGRP_MELNORME8,
	DEFGRP_URQUAN_PROBE,
	DEFGRP_COLONY,
	DEFGRP_SAMATRA,
	NUM_DEFGRPS
};

//#define STATE_DEBUG

#define SET_GAME_STATE(SName, val) \
		setGameStateUint (#SName, (val))
#define GET_GAME_STATE(SName) \
		getGameStateUint (#SName)

// For dynamic variable names
#define D_SET_GAME_STATE(SName, val) \
		setGameStateUint (SName, (val))
#define D_GET_GAME_STATE(SName) \
		getGameStateUint (SName)

extern CONTEXT RadarContext;

extern void FreeSC2Data (void);
extern BOOLEAN LoadSC2Data (void);

extern void InitGlobData (void);
extern BOOLEAN InitStarseed (BOOLEAN newgame);

BOOLEAN inFullGame (void);
BOOLEAN inSuperMelee (void);
BOOLEAN inSavablePos (void);
//BOOLEAN inBattle (void);
//BOOLEAN inInterPlanetary (void);
//BOOLEAN inSolarSystem (void);
//BOOLEAN inOrbit (void);
BOOLEAN inHQSpace (void);
BOOLEAN inHyperSpace (void);
BOOLEAN inQuasiSpace (void);
OPT_CONSOLETYPE isPC (int optWhich);
OPT_CONSOLETYPE is3DO (int optWhich);
extern int replaceChar (char *pStr, const char find, const char replace);

extern void LoadFleetInfo (void);
extern BOOLEAN InitGameStructures (void);
extern void UninitGameStructures (void);

// Difficulty
#define NORM 0
#define EASY 1
#define HARD 2
#define DIFFICULTY (GLOBAL_SIS (Difficulty) ? GLOBAL_SIS (Difficulty) : NORM)
#define DIF_CASE(a,b,c) (DIFFICULTY == NORM ? (a) : (DIFFICULTY == EASY ? (b) : (c)))
#define DIF_NORM (DIFFICULTY == NORM ? true : false)
#define DIF_EASY (DIFFICULTY == EASY ? true : false)
#define DIF_HARD (DIFFICULTY == HARD ? true : false)
#define IF_NORM(a,b) (!DIF_NORM ? (a) : (b))
#define IF_EASY(a,b) (!DIF_EASY ? (a) : (b))
#define IF_HARD(a,b) (!DIF_HARD ? (a) : (b))
#define DIF_STR(a) ((a) == NORM ? "Normal" : ((a) == EASY ? "Easy" : (a) == HARD ? "Hard" : "CYO"))

// Extended
#define EXTENDED (GLOBAL_SIS (Extended) ? TRUE : FALSE)
#define EXT_CASE(a,b) (!EXTENDED ? (a) : (b))

// Nomad
#define NOMAD (GLOBAL_SIS (Nomad) ? TRUE : FALSE)
#define NOMAD_DIF(a) (GLOBAL_SIS (Nomad) == (a) ? TRUE : FALSE)
#define NOMAD_STR(a) ((a) == 2 ? "Normal" : ((a) == 1 ? "Easy" : "Off"))

// Storage Queue
#define STORAGE_Q (optShipStore || DIF_HARD || optFleetPointSys)

static inline POINT
LoadLastLoc (void)
{
	return (POINT) { GET_GAME_STATE (LAST_LOCATION_X),
			GET_GAME_STATE (LAST_LOCATION_Y) };
}

static inline void
SaveLastLoc (POINT pt)
{
	SET_GAME_STATE (LAST_LOCATION_X, pt.x);
	SET_GAME_STATE (LAST_LOCATION_Y, pt.y);
}

static inline void
ZeroLastLoc (void)
{
	SET_GAME_STATE (LAST_LOCATION_X, ~0);
	SET_GAME_STATE (LAST_LOCATION_Y, ~0);
}

static inline POINT
LoadAdvancedQuasiPilot (void)
{
	return (POINT) { GET_GAME_STATE (ADV_AUTOPILOT_QUASI_X),
			GET_GAME_STATE (ADV_AUTOPILOT_QUASI_Y) };
}

static inline POINT
LoadAdvancedAutoPilot (void)
{
	return (POINT) { GET_GAME_STATE (ADV_AUTOPILOT_SAVE_X),
			GET_GAME_STATE (ADV_AUTOPILOT_SAVE_Y) };
}

static inline void
SaveAdvancedQuasiPilot (POINT pt)
{
	SET_GAME_STATE (ADV_AUTOPILOT_QUASI_X, pt.x);
	SET_GAME_STATE (ADV_AUTOPILOT_QUASI_Y, pt.y);
}

static inline void
SaveAdvancedAutoPilot (POINT pt)
{
	SET_GAME_STATE (ADV_AUTOPILOT_SAVE_X, pt.x);
	SET_GAME_STATE (ADV_AUTOPILOT_SAVE_Y, pt.y);
}

static inline void
ZeroAdvancedQuasiPilot (void)
{
	SET_GAME_STATE (ADV_AUTOPILOT_QUASI_X, ~0);
	SET_GAME_STATE (ADV_AUTOPILOT_QUASI_Y, ~0);
}

static inline void
ZeroAdvancedAutoPilot (void)
{
	SET_GAME_STATE (ADV_AUTOPILOT_SAVE_X, ~0);
	SET_GAME_STATE (ADV_AUTOPILOT_SAVE_Y, ~0);
}

#define BOOL_STR(a) ((a) ? "True" : "False")

// Earth Coordinates
#define EARTH_OUTER_X -725
#define EARTH_OUTER_Y 597

// Druuge Crew Values
#define MIN_SOLD DIF_CASE(100, 200, 10)
#define MAX_SOLD DIF_CASE(250, 500, 25)

static inline BOOLEAN
IsHomeworldKnown (DWORD homeworld)
{
	if (homeworld > 18)
		return FALSE;

	return GET_GAME_STATE (KNOW_HOMEWORLD) & (1 << homeworld);
}

static inline void
SetHomeworldKnown (DWORD homeworld)
{
	DWORD current;

	if (IsHomeworldKnown (homeworld))
		return;

	current = GET_GAME_STATE (KNOW_HOMEWORLD);
	current |= 1 << homeworld;
	SET_GAME_STATE (KNOW_HOMEWORLD, current);
}

extern void PushBackStillness (SIZE amount);

/* Beyond the Pale Door 5.0: The Scar of the Sa-Matra (packed in RESERVED 32-bit state) */
#define PD5_IN_UNDERSPACE         (1u << 0)  /* Flying inside Under-Space ("Below") */
#define PD5_ENTERING_UNDERSPACE   (1u << 1)  /* Active player-spawned rift leads to Under-Space */
#define PD5_CLUE_RELAY_LOG        (1u << 2)  /* Arc 1: Carrier Log recovered at Dead Relay */
#define PD5_KRAG_BLACKMAIL        (1u << 3)  /* Arc 1: Factor Krag confessed Static Cultist blackmail */
#define PD5_JAMMER_BROKEN         (1u << 4)  /* Arc 1: Static Cultist Hijack Jammer broken (Peace Path) */
#define PD5_KRAG_MERC_DEAL        (1u << 5)  /* Arc 1: Mercenary deal cut with Krag (Mercenary Path) */
#define PD5_FATIGUE_BOX_1         (1u << 6)  /* Arc 2: Fatigue Black Box #1 (Frozen Ark) */
#define PD5_FATIGUE_BOX_2         (1u << 7)  /* Arc 2: Fatigue Black Box #2 (Surveyor Nine) */
#define PD5_FATIGUE_BOX_3         (1u << 8)  /* Arc 2: Fatigue Black Box #3 (Penitent Wreck) */
#define PD5_ORZ_PROBE_SILENCED    (1u << 9)  /* Arc 2: Silenced Penitent Quarantine Probe for Orz */
#define PD5_PHASE_MEMBRANE        (1u << 10) /* Arc 2: Orz Phase Membrane installed for Under-Space */
#define PD5_ABYSSAL_SIPHON        (1u << 11) /* Arc 2: Portal Spawner #2 (Abyssal Siphon) forged */
#define PD5_BEACON_1_TUNED        (1u << 12) /* Arc 3: Precursor Beacon #1 Resonance captured */
#define PD5_BEACON_2_TUNED        (1u << 13) /* Arc 3: Precursor Beacon #2 Resonance captured */
#define PD5_SHADOW_SPIRE_SEEN     (1u << 14) /* Arc 3: HyperSpace Spire revealed as Projection */
#define PD5_TETHER_ALPHA_BROKEN   (1u << 15) /* Endgame: Under-Space Abyssal Tether Alpha shattered */
#define PD5_TETHER_BETA_BROKEN    (1u << 16) /* Endgame: Under-Space Abyssal Tether Beta shattered */
#define PD5_TETHER_GAMMA_BROKEN   (1u << 17) /* Endgame: Under-Space Abyssal Tether Gamma shattered */
#define PD5_TETHER_PENDING_SHIFT  18u        /* 3-bit transient code (0=none, 1..3=Tether, 4=Heart sealed) */
#define PD5_TETHER_PENDING_MASK   (7u << PD5_TETHER_PENDING_SHIFT)
#define PD5_INTERLUDE_1           (1u << 21) /* Story Interlude I: The Stillness Frontier */
#define PD5_INTERLUDE_2           (1u << 22) /* Story Interlude II: The Siphon Conspiracy */
#define PD5_INTERLUDE_3           (1u << 23) /* Story Interlude III: The Three Realms */
#define PD5_INTERLUDE_4           (1u << 24) /* Story Interlude IV: The Shadow Mirage */
#define PD5_INTERLUDE_5           (1u << 25) /* Story Interlude V: Descent into Under-Space */
#define PD5_INTERLUDES_SHIFT      21u
#define PD5_INTERLUDES_MASK       (0x1Fu << PD5_INTERLUDES_SHIFT)
#define PD5_SILENCE_SHIFT         26u        /* 4-bit Moral Clock: 0..12 frontier stars dimmed into static */
#define PD5_SILENCE_MASK          (0xFu << PD5_SILENCE_SHIFT)
#define PD5_JAMMER_DECODED        (1u << 30) /* Arc 1: Static Cultist Jammer Lullaby decoded peacefully */
#define PD5_ECHO_HIGH_WARNED      (1u << 31) /* High Sa-Matra Echo whisper delivered */
#define PD5_MAX_SILENCE_STARS     12

#define PD5_HAS(flag)   ((GET_GAME_STATE (RESERVED) & (flag)) != 0)
#define PD5_SET(flag)   SET_GAME_STATE (RESERVED, GET_GAME_STATE (RESERVED) | (flag))
#define PD5_CLR(flag)   SET_GAME_STATE (RESERVED, GET_GAME_STATE (RESERVED) & ~(flag))
#define PD5_GET_PENDING_TETHER() \
		((GET_GAME_STATE (RESERVED) & PD5_TETHER_PENDING_MASK) >> PD5_TETHER_PENDING_SHIFT)
#define PD5_SET_PENDING_TETHER(val) \
		SET_GAME_STATE (RESERVED, (GET_GAME_STATE (RESERVED) & ~PD5_TETHER_PENDING_MASK) \
				| (((DWORD)(val) & 7u) << PD5_TETHER_PENDING_SHIFT))
#define PD5_TETHERS_COUNT() \
		((PD5_HAS (PD5_TETHER_ALPHA_BROKEN) ? 1 : 0) + \
		 (PD5_HAS (PD5_TETHER_BETA_BROKEN) ? 1 : 0) + \
		 (PD5_HAS (PD5_TETHER_GAMMA_BROKEN) ? 1 : 0))
#define PD5_FATIGUE_COUNT() \
		((PD5_HAS (PD5_FATIGUE_BOX_1) ? 1 : 0) + \
		 (PD5_HAS (PD5_FATIGUE_BOX_2) ? 1 : 0) + \
		 (PD5_HAS (PD5_FATIGUE_BOX_3) ? 1 : 0))
#define PD5_BEACONS_COUNT() \
		((PD5_HAS (PD5_BEACON_1_TUNED) ? 1 : 0) + \
		 (PD5_HAS (PD5_BEACON_2_TUNED) ? 1 : 0))
#define inUnderSpace()  (inQuasiSpace () && PD5_HAS (PD5_IN_UNDERSPACE))

extern void PushBackStillness (SIZE amount);

/* Pale Drift 7.0: Moral Clock ("Drifting Silence") & Sa-Matra Echo resonance */
extern int PD5_GetSilenceCount (void);
extern void PD5_SetSilenceCount (int count);
extern void PD5_AdvanceSilence (int delta, const char *reason);
extern int PD5_GetEchoLevel (void);
extern const char *PD5_OnModuleInstalled (BYTE moduleType);
extern const char *PD5_OnModuleStripped (BYTE moduleType);
extern const char *PD5_GetLastEchoReaction (void);
extern const char *PD5_CheckHyperSpaceEcho (void);

/* Pale Drift 8.0: Silent Hull, Loud Ghosts (packed in 32-bit PD8_FLAGS) */
#define PD8_KRELL_RELIC           (1u << 0)  /* Contraband 2155 Vindicator Signet bought/recovered from Krell */
#define PD8_LALEEL_RELIC_SHOWN    (1u << 1)  /* Confronted Laleel with 2155 Vindicator Signet */
#define PD8_MIRROR_CALM_TALK      (1u << 2)  /* Low-Echo stealth calm dialogue with Mirror Vanguard Mk II */
#define PD8_ENDING_SHIFT          3u         /* 2-bit Finale Philosophy: 0=default, 1=Laleel, 2=Krag, 3=Static */
#define PD8_ENDING_MASK           (3u << PD8_ENDING_SHIFT)
#define PD8_STATIC_VISITED_SHIFT  5u         /* 12-bit mask of visited/salvaged [STATIC] frontier stars */
#define PD8_STATIC_VISITED_MASK   (0xFFFu << PD8_STATIC_VISITED_SHIFT)
#define PD8_STEALTH_RUN_BONUS     (1u << 17) /* Slipped past Under-Space hunters under Stealth Hull */
#define PD8_ORZ_DOUBLE_CAMPER     (1u << 18) /* Heard Orz Double Camper warning at Eta Ephemeris */
#define PD8_DETECTIVE_SYNTHESIS   (1u << 19) /* Vance synthesized conflicting Black Box witness logs */

/* Pale Drift 11.0: The Mirror, the Taalo & the Last Precursor (bits 20..29 of PD8_FLAGS) */
#define PD11_MIRROR_CLUE_CLENCH   (1u << 20) /* Clench saw scorched Mirror Vanguard rocket past Quiet Rim */
#define PD11_MIRROR_CLUE_KRAG     (1u << 21) /* Krag produced future-dated Section 4 invoice signed by you */
#define PD11_MIRROR_CLUE_VESHARI  (1u << 22) /* Veshari bells preserved broken chord of Mirror Vanguard */
#define PD11_MIRROR_CLUE_LANDER   (1u << 23) /* Found your own crashed Drift Lander at Beta Blueflash */
#define PD11_MIRROR_ALLIED        (1u << 24) /* Resolved Alpha Plumbline paradox -> Mirror Wingman joined! */
#define PD11_TAALO_MET            (1u << 25) /* Communed with Stone-Speaker Korrath (Living Taalo, Eta Ephemeris) */
#define PD11_TAALO_URQUAN_HEALED  (1u << 26) /* Showed Taalo Resonance Stone to Warden Kael -> 20,000-yr Reunion */
#define PD11_PRECURSOR_MET        (1u << 27) /* Communed with Archon Vael-Orr (Last Precursor, Under-Space 500:540) */
#define PD11_ENDING_PRECURSOR     (1u << 28) /* Selected 4th Secret True Ending: The Precursor Accord */
#define PD11_MIRROR_CLUE_KRELL    (1u << 29) /* Krell flagged duplicate Bridge Credit ledger under your ID */
#define PD11_QS_JUMP_SHIFT        30u        /* 2-bit cadence counter so QuasiSpace/Under-Space dims stars slowly */
#define PD11_QS_JUMP_MASK         (3u << PD11_QS_JUMP_SHIFT)

#define PD8_ENDING_DEFAULT        0
#define PD8_ENDING_LALEEL         1          /* Laleel's Seal: safe, trapped in Stillness */
#define PD8_ENDING_KRAG           2          /* Krag's Bleed-Off: messy, permanent trade corridor home */
#define PD8_ENDING_STATIC         3          /* Static Cult's Lullaby: hushed truce across 3 realms */
#define PD11_ENDING_PRECURSOR_CHOICE 4       /* The Precursor Accord: Taalo + Ur-Quan + Mirror + Archon */

#define PD8_HAS(flag)   ((GET_GAME_STATE (PD8_FLAGS) & (flag)) != 0)
#define PD8_SET(flag)   SET_GAME_STATE (PD8_FLAGS, GET_GAME_STATE (PD8_FLAGS) | (flag))
#define PD8_CLR(flag)   SET_GAME_STATE (PD8_FLAGS, GET_GAME_STATE (PD8_FLAGS) & ~(flag))

extern BOOLEAN PD5_OnRiftJumpSilenceCheck (BOOLEAN isUnderSpace);

#define PD12_END_BIT_LALEEL       (1 << 0)
#define PD12_END_BIT_KRAG         (1 << 1)
#define PD12_END_BIT_STATIC       (1 << 2)
#define PD12_END_BIT_ACCORD       (1 << 3)

extern int PD12_GetUnlockedEndingsMask (void);
extern int PD8_GetEndingChoice (void);
extern void PD8_SetEndingChoice (int choice);
extern BOOLEAN PD8_IsStealthHull (void);
extern BOOLEAN PD8_IsStaticStarVisited (int slot);
extern void PD8_MarkStaticStarVisited (int slot);
extern int PD8_GetStaticVisitedCount (void);
extern const char *PD8_GetStaticPhantomHail (int slot);
extern const char *PD8_GetLastPhantomHail (void);
extern int PD11_GetMirrorClueCount (void);
extern BOOLEAN PD11_HasMirrorWingman (void);

/* Pale Drift v0.23: Silence, Echo, Requiems, Mid-Game Tiers & Veshari Elders (32-bit PD13_FLAGS) */
#define PD13_REQUIEMS_SHIFT       0u         /* 4-bit count (0..12) of Recorded Dimmed-Star Requiems */
#define PD13_REQUIEMS_MASK        (0xFu << PD13_REQUIEMS_SHIFT)
#define PD13_STRIPPED_SHIFT       4u         /* 4-bit count (0..12) of Strip-Mined Dimmed Stars (+1 Echo scar each, capped +3) */
#define PD13_STRIPPED_MASK        (0xFu << PD13_STRIPPED_SHIFT)
#define PD13_REQUIEMS_DELIV_SHIFT 8u         /* 4-bit count (0..12) of Requiems delivered to Mycelid Chorus */
#define PD13_REQUIEMS_DELIV_MASK  (0xFu << PD13_REQUIEMS_DELIV_SHIFT)
#define PD13_CHORUS_RESONANCE     (1u << 12) /* >= 3 Requiems delivered to Mycelid Chorus (-1 Echo + epilogue remembrance) */
#define PD13_ELDERS_SHIFT         13u        /* 2-bit Grieving Veshari Elders outcome: 0=unresolved, 1=persuaded, 2=respected hush */
#define PD13_ELDERS_MASK          (3u << PD13_ELDERS_SHIFT)
#define PD13_SILENCE_TIER_SHIFT   15u        /* 2-bit highest Silence Tier alert shown (0..3 for 0/3/6/9 dimmed stars) */
#define PD13_SILENCE_TIER_MASK    (3u << PD13_SILENCE_TIER_SHIFT)
#define PD13_RIFT_STRAIN_SHIFT    17u        /* 4-bit fine rift-strain accumulator (0..15; dims 1 star per 8 strain) */
#define PD13_RIFT_STRAIN_MASK     (0xFu << PD13_RIFT_STRAIN_SHIFT)
#define PD13_ELDERS_MET           (1u << 21) /* Heard the Grieving Veshari Elders' quiet plea at Bell-Spire */
#define PD13_LALEEL_TIER_WARN     (1u << 22) /* Laleel issued mid-game Silence Tier warning */
#define PD13_KRELL_TIER_WARN      (1u << 23) /* Krell issued mid-game Silence Tier warning */
#define PD13_MIRROR_BARK_SHIFT    24u        /* 3-bit mask of Mirror Wingman Under-Space Tether radio barks delivered */
#define PD13_MIRROR_BARK_MASK     (7u << PD13_MIRROR_BARK_SHIFT)
#define PD13_CULT_ESCORTS_GIVEN   (1u << 27) /* 4 Static Cultist escorts granted once on peaceful Beta Shoalstar return */
#define PD13_TRAIL4_TO_VAELORR    (1u << 28) /* Trail 4 Hollowed Child's Letters entrusted to Archon Vael-Orr */

#define PD13_ELDERS_UNRESOLVED    0
#define PD13_ELDERS_PERSUADED     1          /* Persuaded via Mycelid Memory Archive / Requiems -> Choir holds */
#define PD13_ELDERS_RESPECTED     2          /* Respected Elders' quiet hush -> bittersweet Bell-Spire split */

#define PD13_HAS(flag)   ((GET_GAME_STATE (PD13_FLAGS) & (flag)) != 0)
#define PD13_SET(flag)   SET_GAME_STATE (PD13_FLAGS, GET_GAME_STATE (PD13_FLAGS) | (flag))
#define PD13_CLR(flag)   SET_GAME_STATE (PD13_FLAGS, GET_GAME_STATE (PD13_FLAGS) & ~(flag))

extern int PD13_GetRequiemsRecorded (void);
extern int PD13_GetRequiemsDelivered (void);
extern int PD13_GetRequiemsUndelivered (void);
extern int PD13_GetStrippedStarsCount (void);
extern int PD13_GetRiftStrain (void);
extern int PD13_GetSilenceTier (void);
extern const char *PD13_CheckSilenceTierAlert (void);
extern const char *PD13_GetLastSilenceAlert (void);
extern BOOLEAN PD13_RecordRequiem (int slot);
extern BOOLEAN PD13_StripMineStaticStar (int slot);
extern int PD13_DeliverRequiemsToChorus (void);
extern BOOLEAN PD13_HasChorusResonance (void);
extern int PD13_GetEldersChoice (void);
extern void PD13_SetEldersChoice (int choice);
extern const char *PD13_TriggerMirrorTetherBark (int tetherIdx);
extern const char *PD13_GetLastMirrorBark (void);

/* Pale Drift v0.26: Footprints Log, Requiem World Mask, Star Relighting & Stillness 3/6/9 Voices (PD14_FLAGS) */
#define PD14_REQUIEM_MASK         0x0FFFu    /* Bits 0..11: exact dimmed-star slots where a Requiem was recorded */
#define PD14_STAR_RELIT           (1u << 12) /* 3 delivered Requiems relit 1 dimmed frontier star (once/run) */
#define PD14_STILLNESS_V1         (1u << 13) /* Stillness spoke at 3 dimmed stars */
#define PD14_STILLNESS_V2         (1u << 14) /* Stillness spoke at 6 dimmed stars */
#define PD14_STILLNESS_V3         (1u << 15) /* Stillness spoke at 9 dimmed stars */
#define PD14_GHOST_STRAIN_TOGGLE  (1u << 16) /* Ghost stealth (Echo<=1) 1/16 QS strain toggle */
#define PD14_PENITENT_SNEAK       (1u << 17) /* Slipped past Penitent cordon on low-Echo stealth (Echo<=3) */
#define PD14_MYCELID_FREED        (1u << 18) /* Shattered the Stillness over Cunning and freed the Mycelid Chorus */
#define PD14_MYCELID_METHOD_SHIFT 19
#define PD14_MYCELID_METHOD_MASK  (0x7u << PD14_MYCELID_METHOD_SHIFT) /* 1=Taalo, 2=Veshari, 3=Lullaby, 4=Requiems */

#define PD14_RESCUE_NONE     0
#define PD14_RESCUE_TAALO    1
#define PD14_RESCUE_VESHARI  2
#define PD14_RESCUE_LULLABY  3
#define PD14_RESCUE_REQUIEMS 4

#define PD14_HAS(flag)   ((GET_GAME_STATE (PD14_FLAGS) & (flag)) != 0)
#define PD14_SET(flag)   SET_GAME_STATE (PD14_FLAGS, GET_GAME_STATE (PD14_FLAGS) | (flag))
#define PD14_CLR(flag)   SET_GAME_STATE (PD14_FLAGS, GET_GAME_STATE (PD14_FLAGS) & ~(flag))

extern int PD14_GetMirrorCluesMask (void);
extern BOOLEAN PD14_WasStarRelit (void);
extern BOOLEAN PD14_DidJustRelightStar (void);
extern BOOLEAN PD14_GetRequiemWorldNameAt (int slot, char *buf, size_t cap);
extern int PD14_GetRequiemWorldNames (char *buf, size_t cap, int maxNames);
extern BOOLEAN PD14_CheckStillnessVoice (int *outTier);
extern void PD14_GetStillnessVoiceLines (int tier, const char **title,
		const char **line1, const char **line2, const char **line3);
extern const char *PD14_GetLastStillnessVoice (void);
extern void PD14_ShowStillnessTransmission (int tier);
extern BOOLEAN PD14_IsMycelidFreed (void);
extern int PD14_GetMycelidRescueMethod (void);
extern int PD14_GetMycelidFreedMethod (void);
extern const char *PD14_GetMycelidRescueLabel (int method);
extern BOOLEAN PD14_FreeMycelidChorus (int method);
extern BOOLEAN PD14_PromptShatterFrostVeil (int method);
extern void PD14_ShowMycelidLiberation (int method);
extern BOOLEAN g_pd14_just_freed_mycelid;

/* Pale Drift v0.28 ("Echoes of the Frontier") — 32-bit PD16_FLAGS (Savegame Rev 12) */
#define PD16_TRAIL1_KRAG          (1u << 0)  /* Concord of Five Lamps: Krag signed border truce */
#define PD16_TRAIL1_SOLA          (1u << 1)  /* Concord of Five Lamps: Cantor Sola ratified border truce */
#define PD16_TRAIL2_VAELORR       (1u << 2)  /* Precursor Surveyor's Diary: Vael-Orr remembered Orin */
#define PD16_TRAIL3_KAEL          (1u << 3)  /* Penitent Deserter: Told Warden Kael Vorn's refugees survived */
#define PD16_TRAIL4_DELIVERED     (1u << 4)  /* Hollowed Child's Letters: Delivered to Moss or Vael-Orr */
#define PD16_TRAIL5_LALEEL        (1u << 5)  /* Watchman's Notes: Confronted Laleel gently about 44-Null & Lira */
#define PD16_VAELORR_REFL_SHIFT   6u         /* 2 bits: 0=none, 1=rain, 2=music, 3=courage */
#define PD16_VAELORR_REFL_MASK    (3u << PD16_VAELORR_REFL_SHIFT)
#define PD16_VAELORR_CHORD_SHIFT  8u         /* 2 bits: 0=none, 1=remembrance, 2=apology, 3=quiet_promise */
#define PD16_VAELORR_CHORD_MASK   (3u << PD16_VAELORR_CHORD_SHIFT)
#define PD16_KORRATH_REUNION      (1u << 10) /* Korrath post-Reunion Stone Blessing received */
#define PD16_TALLY_BEACON         (1u << 11) /* Tally Concord Transit Beacon & +1200 RU rebate awarded */
#define PD16_HOLLOWED_SHIFT       12u        /* 2 bits: 0=unmet, 1=left_hidden, 2=supplied, 3=evacuated */
#define PD16_HOLLOWED_MASK        (3u << PD16_HOLLOWED_SHIFT)
#define PD16_KESH_SHIFT           14u        /* 2 bits: 0=unmet, 1=fought_won, 2=bought_requiem, 3=truce */
#define PD16_KESH_MASK            (3u << PD16_KESH_SHIFT)
#define PD16_ECHO_HUNTER_SEEN     (1u << 16) /* TrueSpace Echo>=6 Stillness Hunter lock-on triggered */
#define PD16_TETHER_ALPHA_MECH    (1u << 17) /* Saw Tether Alpha Phase-Ambush mechanic */
#define PD16_TETHER_BETA_MECH     (1u << 18) /* Saw Tether Beta Gravity-Well mechanic */
#define PD16_TETHER_GAMMA_MECH    (1u << 19) /* Saw Tether Gamma Harmonic Shield cracked by Mirror */
#define PD16_HOLLOWED_LANTERN_ACK (1u << 20) /* Laleel acknowledged evacuated Hollowed families */

#define PD16_HOLLOWED_UNMET       0
#define PD16_HOLLOWED_HIDDEN      1
#define PD16_HOLLOWED_SUPPLIED    2
#define PD16_HOLLOWED_EVACUATED   3

#define PD16_KESH_UNMET           0
#define PD16_KESH_FOUGHT_WON      1
#define PD16_KESH_BOUGHT          2
#define PD16_KESH_TRUCE           3

#define PD16_HAS(flag)            ((GET_GAME_STATE (PD16_FLAGS) & (flag)) != 0u)
#define PD16_SET(flag)            SET_GAME_STATE (PD16_FLAGS, GET_GAME_STATE (PD16_FLAGS) | (flag))
#define PD16_CLR(flag)            SET_GAME_STATE (PD16_FLAGS, GET_GAME_STATE (PD16_FLAGS) & ~(flag))
#define PD16_GET_FIELD(sh, mask)  ((int)((GET_GAME_STATE (PD16_FLAGS) & (mask)) >> (sh)))
#define PD16_SET_FIELD(sh, mask, val) \
	SET_GAME_STATE (PD16_FLAGS, (GET_GAME_STATE (PD16_FLAGS) & ~(mask)) | (((DWORD)(val) << (sh)) & (mask)))

/* Active Under-Space Tether boss mechanic ID (0=none, 1=Alpha, 2=Beta, 3=Gamma) */
extern int PD16_GetActiveTetherBossId (void);
extern void PD16_SetActiveTetherBossId (int id);

/* Pale Drift v0.28.1 — Rift-Damaged Flagship Module Bays (Savegame Rev 13)
 * Starter occupied bays: 1 (Fuel), 2 (Crew), 8 (Storage), 15 (Gun).
 * Intact extra bay by default: 14 (1 spare bay ready immediately).
 * Damaged bays (11 total): 0, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13 -> 0x3EF9. */
#define PD16_BAY_REPAIR_COST_RU     1500u
#define PD16_DEFAULT_DAMAGED_SLOTS  0x3EF9u
#define PD16_GET_DAMAGED_SLOTS()    ((DWORD)GET_GAME_STATE (PD16_DAMAGED_SLOTS))
#define PD16_SET_DAMAGED_SLOTS(m)   SET_GAME_STATE (PD16_DAMAGED_SLOTS, (DWORD)((m) & 0xFFFFu))
#define PD16_IS_SLOT_DAMAGED(slot)  (((COUNT)(slot) < NUM_MODULE_SLOTS) && ((PD16_GET_DAMAGED_SLOTS () & (1u << (slot))) != 0u))
#define PD16_REPAIR_SLOT(slot)      do { if ((COUNT)(slot) < NUM_MODULE_SLOTS) PD16_SET_DAMAGED_SLOTS (PD16_GET_DAMAGED_SLOTS () & ~(1u << (slot))); } while (0)
extern int PD16_GetDamagedSlotCount (void);

/* Pale Drift v0.32 ("The Living Frontier & The Undertow") — uses spare bits in PD16_FLAGS (21..31) & PD14_FLAGS (22..26) */
#define PD20_EXILE_SHIFT            21u        /* 2 bits in PD16_FLAGS: 0=unmet, 1=fought, 2=clapper_given, 3=reconciled */
#define PD20_EXILE_MASK             (3u << PD20_EXILE_SHIFT)
#define PD20_EXILE_UNMET            0
#define PD20_EXILE_FOUGHT           1
#define PD20_EXILE_CLAPPER          2
#define PD20_EXILE_RECONCILED       3

#define PD20_UNDERTOW_SHIFT         23u        /* 2 bits in PD16_FLAGS: 0=unmet, 1=fought_won, 2=paid_easement, 3=charter_precedent */
#define PD20_UNDERTOW_MASK          (3u << PD20_UNDERTOW_SHIFT)
#define PD20_UNDERTOW_UNMET         0
#define PD20_UNDERTOW_FOUGHT_WON    1
#define PD20_UNDERTOW_PAID          2
#define PD20_UNDERTOW_PRECEDENT     3

#define PD20_UNDERTOW_SUBPOENA      (1u << 25) /* PD16_FLAGS: Recovered Undertow Subpoenaed Watch-Ledger on Order 44-Null */
#define PD20_FIFTH_LAMP_CLAIM       (1u << 26) /* PD16_FLAGS: Claimed the Drowned Fifth Lamp in Under-Space (US 628.0 : 496.0) */
#define PD20_GRAVEYARD_VISITED      (1u << 27) /* PD16_FLAGS: Visited The Amber Graveyard wreck in Under-Space (US 384.0 : 576.0) */
#define PD20_MIRROR_TALK_LOOP1      (1u << 28) /* PD16_FLAGS: Completed Mirror Bridge Dialogue #1 ("What Broke Us in Loop One") */
#define PD20_MIRROR_TALK_HEART      (1u << 29) /* PD16_FLAGS: Completed Mirror Bridge Dialogue #2 ("Last Watch Before the Heart") */
#define PD20_MIDGAME_SURGE_SEEN     (1u << 30) /* PD16_FLAGS: Mid-Game Second Hush Surge event fired */
#define PD20_LANTERN_SUMMIT_HELD    (1u << 31) /* PD16_FLAGS: Held Open-Lantern Coalition Summit with Caretaker Laleel */

/* Spare bits in PD14_FLAGS (bits 22..26) */
#define PD20_HOLLOWED_FIFTH_LAMP    (1u << 22) /* PD14_FLAGS: Hearth-Elder Mara revealed the Chiselled Fifth Lamp truth */
#define PD20_KESH_CITATIONS_ASKED   (1u << 23) /* PD14_FLAGS: Discussed Captain Rask's 47 welded Tally plaques */
#define PD20_PENITENT_CORDON        (1u << 24) /* PD14_FLAGS: Reunited Penitents & Taalo deployed Alpha Plumbline Cordon */
#define PD20_TWO_BELLS_CHORD        (1u << 25) /* PD14_FLAGS: Cantor Sola & Exile Master Vex united High Chime + Dampening Clapper */
#define PD20_FIFTH_LAMP_RETURNED    (1u << 26) /* PD14_FLAGS: Delivered Drowned Fifth Lamp core back to Hearth-Elder Mara */

/* Pale Drift v0.35 ("Living Coalition, Visual Drydock & Two-Way Atlas") — free bits 27..31 of PD14_FLAGS */
#define PD22_RELAY_RELIT_SHIFT      27u        /* 3 bits (0..7): dimmed stars relit via Harmonic Lantern Relays */
#define PD22_RELAY_RELIT_MASK       (0x7u << PD22_RELAY_RELIT_SHIFT)
#define PD22_DISTRESS_SHIFT         30u        /* 2 bits (0..3): Coalition distress signals rescued */
#define PD22_DISTRESS_MASK          (0x3u << PD22_DISTRESS_SHIFT)

extern BOOLEAN PD20_CheckMidgameSurgeAndMirrorBeats (void);

#if defined(__cplusplus)
}
#endif

#endif /* UQM_GLOBDATA_H_ */


