# AGENTS.md — *UQM: Beyond the Pale Door*

Quick operational guide for developing, testing, and deploying this repository in local or cloud environments.

## Key Paths

- `scripts/story/` — Python modules defining world strings, hub dialogues, and faction dialogues (optional `studio_overrides.json` layers Story Studio edits on top).
- `addon-src/pale-door/` — Custom artwork (`.png`/`.ani`), generated text overrides, and `pale-door.rmp`.
- `public/` — Static web app (`index.html`, `app.js`, `style.css`, `sw.js`), compiled WASM (`public/wasm/`), and built addon pack (`public/assets/pale-door.uqm`).
- `studio/Pale_Door_Story_Studio.html` — Standalone visual editor for portraits, dialogue, and world strings.
- `engine/` — Modified UQM MegaMod 0.8.5 C source (Emscripten/WASM target).

## Rebuild `pale-door.uqm`

```bash
python3 scripts/build-addon.py
```

- Uses repo-relative paths automatically (no hardcoded workspace paths).
- Auto-downloads and caches the gitignored base archive `public/assets/mm-0.8.5-content.uqm` from `https://uqm-web-new.web.app/assets/mm-0.8.5-content.uqm` if it is not already present locally (override URL with `UQM_BASE_ARCHIVE_URL` if needed).
- Enforces strict integrity checks: exact `#(TAG)` count/order, preserved `<% ... %>` Lua calls, subtitle track headers, and valid `pale-door.rmp` resource keys.
- Outputs `public/assets/pale-door.uqm` and updates generated files under `addon-src/pale-door/`.

## Apply Story Studio JSON Patches

Export `pale-door-story-patch.json` from `studio/Pale_Door_Story_Studio.html`, then run:

```bash
python3 scripts/apply-studio-patch.py path/to/pale-door-story-patch.json
```

- Converts any dragged-and-dropped base64 portraits into 4-frame UQM comm sprites (`212x126` `.png` + `.ani`) and `640x360` web Codex thumbnails in `public/img/` (requires Pillow: `pip install pillow`).
- Writes dialogue, planet, and device edits to `scripts/story/studio_overrides.json`.
- Automatically invokes `scripts/build-addon.py` to rebuild and validate `public/assets/pale-door.uqm`.

## Preview Locally

1. Make sure `public/assets/mm-0.8.5-content.uqm` is cached locally (running `python3 scripts/build-addon.py` downloads it automatically).
2. Start the COOP/COEP-enabled static dev server (required for WASM `SharedArrayBuffer`):

```bash
PORT=8081 node server.mjs
```

Open `http://localhost:8081` (or pass a different `PORT`).

## Deploy via GitHub Actions

Workflow: `.github/workflows/deploy-firebase.yml` (Firebase Hosting project `uqm-web-new`).

- **Pull Request previews:** Opening or pushing to a same-repo PR targeting `main` rebuilds/validates `pale-door.uqm` and deploys a temporary Firebase Hosting preview channel (expires after 7 days), posting the preview URL directly on the PR.
- **Live production deploy:** Merging/pushing to `main` (or triggering `workflow_dispatch`) deploys the `live` channel to **https://uqm-web-new.web.app**.
- **Base archive caching:** CI caches `public/assets/mm-0.8.5-content.uqm` across runs and fetches it from `https://uqm-web-new.web.app/assets/mm-0.8.5-content.uqm` on cache misses.
- **Canon & Dialogue Gate:** CI runs `python3 scripts/dump-merged-dialogue.py --strict` before deploy. Any PR that edits the intro, Caretaker Laleel, factions, or endings MUST update `docs/CANON.md` in the same PR and pass `--strict` with 0 flagged items.
- Always commit updated `public/assets/pale-door.uqm` (and any `addon-src/` / `scripts/story/` / `public/img/` changes) before opening a PR or merging.

## Recompile WASM Engine (`engine/`)

Use **Emscripten `3.1.74`** (newer 5.x–7.x `emsdk latest` builds regress `-pthread` + `-sASYNCIFY` main-thread locking in Super Melee):

```bash
source /path/to/emsdk/emsdk_env.sh   # activated with 3.1.74
export EMSCRIPTEN=1
cd engine
./build.sh uqm -j$(nproc)
cp UrQuanMasters.js UrQuanMasters.wasm ../public/wasm/
```

When shipping a new WASM binary or `pale-door.uqm`, bump `CACHE_VERSION` in `public/sw.js` (and `packVersion` in `public/addons.json` for `.uqm` pack changes) so returning browsers refresh cached assets.

## Regenerate & Upload Walkthrough Video

**Standing habit:** Whenever a major feature PR is merged to `main` (new ships, captain animations, story waves, or major UI/engine milestones), generate a fresh dated/versioned walkthrough video and upload it as a new file to the shared Google Drive folder **`Public-UQM`** (`1XgjKatjgQn4K4JbsEWkO9LPaoFb_K-ol`, `https://drive.google.com/drive/folders/1XgjKatjgQn4K4JbsEWkO9LPaoFb_K-ol`) — **do not** commit `.mp4` binaries into Git.

```bash
# Requires ffmpeg + Pillow
python3 scripts/generate-walkthrough-video.py --out /tmp/Pale_Door_v<PACK_VERSION>_<YYYY-MM-DD>.mp4
gdrive mutate upload /tmp/Pale_Door_v<PACK_VERSION>_<YYYY-MM-DD>.mp4 --parent 1XgjKatjgQn4K4JbsEWkO9LPaoFb_K-ol
```

`scripts/generate-walkthrough-video.py` automatically reads the latest `packVersion`, RMP overrides, bespoke story counts, rotating ship sprites, animated `55x30` combat captains, and portraits from the repo.

For a continuous, real-time 30 fps `1280×960` MegaMod HD live gameplay video with synced `48 kHz` stereo music, SFX, and 19 Neural AI voices (zero-stutter `Xvfb` + `ffmpeg x11grab` + audio-only Opus pipeline):

```bash
# Requires Xvfb, Playwright Chromium, ffmpeg, and Pillow (runs strictly one browser at a time)
python3 scripts/record-realtime-playthrough.py --clip all --out /tmp/Pale_Door_v<PACK_VERSION>_RealTime_Playthrough_<YYYY-MM-DD>.mp4
gdrive mutate upload /tmp/Pale_Door_v<PACK_VERSION>_RealTime_Playthrough_<YYYY-MM-DD>.mp4 --parent 1XgjKatjgQn4K4JbsEWkO9LPaoFb_K-ol
```
