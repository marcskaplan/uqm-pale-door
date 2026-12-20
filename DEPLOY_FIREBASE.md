# Deploying *UQM: Beyond the Pale Door* to Firebase Hosting

This self-contained static bundle hosts the complete WebAssembly build of **The Ur-Quan Masters: Beyond the Pale Door** (including the base UQM archive, `pale-door.uqm` story/art conversion pack, offline PWA Service Worker, and required COOP/COEP headers for `SharedArrayBuffer`).

## Quick Deploy (Google Cloud Shell or Local Terminal)

1. Extract this archive:
   ```bash
   tar -xzf uqm-pale-door-firebase.tar.gz
   cd uqm-pale-door-firebase
   ```
2. Log into Firebase (once) and deploy to any Firebase project (free Spark plan):
   ```bash
   npx firebase-tools login --no-localhost
   npx firebase-tools deploy --only hosting --project YOUR_PROJECT_ID
   ```

## Notes
- **Isolated Saves**: Savegames are stored privately in each player's browser (`IndexedDB` under `/home/web_user/.uqm-pale-door`) and will never collide with classic UQM MegaMod saves or other players' saves.
- **Offline Play**: After the first visit (~28 MB total cached in IndexedDB + Service Worker), the entire game boots and plays completely offline.
