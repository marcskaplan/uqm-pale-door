// Track WebAudio AudioContexts created by Emscripten OpenAL for reliable unlock & mute control
const trackedAudioContexts = [];
(function hookAudioContext() {
  const NativeAC = window.AudioContext || window.webkitAudioContext;
  if (!NativeAC) return;
  const WrappedAC = function (...args) {
    const ctx = new NativeAC(...args);
    trackedAudioContexts.push(ctx);
    return ctx;
  };
  WrappedAC.prototype = NativeAC.prototype;
  Object.setPrototypeOf(WrappedAC, NativeAC);
  window.AudioContext = WrappedAC;
  if (window.webkitAudioContext) window.webkitAudioContext = WrappedAC;
})();

// Completely isolated storage namespaces from classic UQM MegaMod 0.8.5
const CONFIG_DIR = '/home/web_user/.uqm-pale-door';
const CONTENT_DIR = '/content';
const CONTENT_DB_NAME = 'UqmPaleDoorContentCache';
const CONTENT_STORE = 'packages';
const SETTINGS_KEY = 'uqm_pale_door_settings_v1';
const EXTRA_ADDONS_KEY = 'uqm_pale_door_extra_addons_v1';
const ANCHORS_KEY = 'uqm_pale_door_anchors_v1';

const CHAPTER_PRESETS = {
  1: {
    label: 'Lantern Arrival',
    summary: 'Arrival at Lantern Prime · Scrambled Clock (AY 51725 sync), Vindicator-Class Flagship & 2 Arilou Skiffs',
    cta: 'Launch Expedition',
    anchorsCompleted: [],
  },
  2: {
    label: 'The Siphon Conspiracy',
    summary: 'Starts at Korrak Furnace with Dead Relay Carrier Log — confront Krag & choose Peace vs Mercenary Path!',
    cta: 'Launch Chapter 2',
    anchorsCompleted: ['siphon'],
  },
  3: {
    label: 'Forging Portal Spawner #2 (Abyssal Siphon)',
    summary: 'Starts at Echo Vault with 3 Fatigue Black Boxes + Orz Phase Membrane — enter Faraday Chamber Zero!',
    cta: 'Launch Chapter 3',
    anchorsCompleted: ['siphon', 'abyssal'],
  },
  4: {
    label: 'Shadow Spire & First Dive into Under-Space',
    summary: 'Starts at Alpha Plumbline with BOTH Portal Spawners (Pale Door Key + Abyssal Siphon) & Fused Core!',
    cta: 'Launch Chapter 4',
    anchorsCompleted: ['siphon', 'abyssal', 'beacons'],
  },
  5: {
    label: 'Heart of Under-Space ("Below")',
    summary: 'Spawns DIRECTLY INSIDE UNDER-SPACE (500.0 : 482.0) — 1 Tether left before The True Threshold Heart!',
    cta: 'Dive Into Under-Space (Ch 5)',
    anchorsCompleted: ['siphon', 'abyssal', 'beacons', 'spire'],
  },
};

const HARMONIC_ANCHORS = [
  { id: 'siphon', title: '1. Unravel the Siphon Conspiracy', sub: 'Dead Relay Carrier Log -> Factor Krag -> Break Static Cult Jammer (Peace) or 2,500 RU Deal -> Harmonic Core' },
  { id: 'abyssal', title: '2. Forge Portal Spawner #2 (Abyssal Siphon)', sub: '2+ Fatigue Black Boxes + Eta Ephemeris Orz Phase Membrane -> Archivist Vance Faraday Chamber Zero' },
  { id: 'beacons', title: '3. Sync Twin Precursor Rainbow Beacons', sub: 'Orbit any 2 Rainbow Beacon Worlds -> Lattice Architects awaken at Delta Lattice & fuse Harmonic Core' },
  { id: 'spire', title: '4. Unmask the Shadow Spire Projection', sub: 'Breach Alpha Plumbline (142.5 : 540.4) -> Fire Abyssal Siphon in HyperSpace to tear into Under-Space' },
  { id: 'underspace', title: '5. Shatter 3 Abyssal Tethers & True Heart', sub: 'Inside Under-Space: break Alpha (576:442), Beta (424:448), Gamma (500:390) -> True Heart (500:615)!' },
];

const state = {
  catalog: null,
  cachedPackages: new Map(),
  extraAddons: new Set(),
  selectedChapter: 1,
  anchorsDone: new Set(),
  module: null,
  running: false,
  audioMuted: false,
  smoothRender: false,
  starfieldRaf: null,
  syncPending: false,
  syncInFlight: false,
  persistRequested: false,
  swReady: false,
  storyData: null,
  storyLoadPromise: null,
  reader: {
    view: 'factions',
    factionId: 'commander',
    search: '',
    bespokeOnly: true,
    speaker: 'all',
    stepMode: false,
    stepIndex: 0,
    landerSearch: '',
    landerCat: 'all',
    cutsceneId: 'intro',
    cutsceneSlide: 0,
    cutsceneShowAll: false,
  },
};

const els = {
  isolationWarning: document.getElementById('isolation-warning'),
  statusChip: document.getElementById('status-chip'),
  statusText: document.getElementById('status-text'),
  stageViewport: document.getElementById('stage-viewport'),
  starfieldCanvas: document.getElementById('starfield-canvas'),
  gameCanvas: document.getElementById('canvas'),
  launcherOverlay: document.getElementById('launcher-overlay'),
  loadingOverlay: document.getElementById('loading-overlay'),
  loadingTitle: document.getElementById('loading-title'),
  loadingDetail: document.getElementById('loading-detail'),
  progressFill: document.getElementById('progress-fill'),
  touchControls: document.getElementById('touch-controls'),
  commandDeck: document.getElementById('command-deck'),
  logDrawer: document.getElementById('log-drawer'),
  logOutput: document.getElementById('log-output'),
  addonDropzone: document.getElementById('addon-dropzone'),
  customAddonInput: document.getElementById('custom-addon-input'),
  extraAddonsList: document.getElementById('extra-addons-list'),
  savesTbody: document.getElementById('saves-tbody'),
  storageSummary: document.getElementById('storage-summary'),
  gamepadStatus: document.getElementById('gamepad-status'),
  controlsModal: document.getElementById('controls-modal'),
  metaPackStatus: document.getElementById('meta-pack-status'),
  metaSavesCount: document.getElementById('meta-saves-count'),
  metaOfflineStatus: document.getElementById('meta-offline-status'),

  btnLaunchMain: document.getElementById('btn-launch-main'),
  btnLaunchMelee: document.getElementById('btn-launch-melee'),
  btnLaunchLoad: document.getElementById('btn-launch-load'),
  btnHeroReader: document.getElementById('btn-hero-reader'),
  btnHeroWarpGuide: document.getElementById('btn-hero-warp-guide'),
  btnWarpGuide: document.getElementById('btn-warp-guide'),
  btnOpenReader: document.getElementById('btn-open-reader'),
  btnAudio: document.getElementById('btn-audio'),
  btnTouch: document.getElementById('btn-touch'),
  btnRenderMode: document.getElementById('btn-render-mode'),
  btnControlsModal: document.getElementById('btn-controls-modal'),
  btnCloseModal: document.getElementById('btn-close-modal'),
  btnConsole: document.getElementById('btn-console'),
  btnClearLog: document.getElementById('btn-clear-log'),
  btnFullscreen: document.getElementById('btn-fullscreen'),
  btnReboot: document.getElementById('btn-reboot'),
  btnRefreshSaves: document.getElementById('btn-refresh-saves'),
  btnExportSaves: document.getElementById('btn-export-saves'),
  btnImportSaves: document.getElementById('btn-import-saves'),
  importSavesInput: document.getElementById('import-saves-input'),
  btnResetConfig: document.getElementById('btn-reset-config'),

  explorerStrip: document.getElementById('explorer-strip'),
  explorerPill: document.getElementById('explorer-pill'),
  optStoryExplorerHero: document.getElementById('opt-story-explorer-hero'),
  optStoryExplorer: document.getElementById('opt-story-explorer'),

  chapterPills: document.getElementById('chapter-pills'),
  chapterActiveSummary: document.getElementById('chapter-active-summary'),
  anchorsTrackerCount: document.getElementById('anchors-tracker-count'),
  anchorsProgressFill: document.getElementById('anchors-progress-fill'),
  anchorsChecklist: document.getElementById('anchors-checklist'),
  btnResetAnchors: document.getElementById('btn-reset-anchors'),

  warpDrawer: document.getElementById('warp-drawer'),
  btnCloseWarp: document.getElementById('btn-close-warp'),
  warpDrawerStatus: document.getElementById('warp-drawer-status'),
  warpGuideList: document.getElementById('warp-guide-list'),

  btnStarAtlas: document.getElementById('btn-star-atlas'),
  atlasModal: document.getElementById('atlas-modal'),
  atlasIframe: document.getElementById('atlas-iframe'),

  readerLoading: document.getElementById('reader-loading'),
  readerSubtitle: document.getElementById('reader-subtitle'),
  countFactions: document.getElementById('count-factions'),
  countLanders: document.getElementById('count-landers'),
  countCutscenes: document.getElementById('count-cutscenes'),
  readerViewFactions: document.getElementById('reader-view-factions'),
  readerViewLanders: document.getElementById('reader-view-landers'),
  readerViewCutscenes: document.getElementById('reader-view-cutscenes'),
  readerFactionList: document.getElementById('reader-faction-list'),
  commBridgeHeader: document.getElementById('comm-bridge-header'),
  readerSearch: document.getElementById('reader-search'),
  readerBespokeOnly: document.getElementById('reader-bespoke-only'),
  readerSpeakerFilter: document.getElementById('reader-speaker-filter'),
  btnReaderStepMode: document.getElementById('btn-reader-step-mode'),
  readerHighlights: document.getElementById('reader-highlights'),
  readerStepBar: document.getElementById('reader-step-bar'),
  btnStepPrev: document.getElementById('btn-step-prev'),
  btnStepNext: document.getElementById('btn-step-next'),
  readerStepCounter: document.getElementById('reader-step-counter'),
  readerDialogueList: document.getElementById('reader-dialogue-list'),
  readerLanderSearch: document.getElementById('reader-lander-search'),
  readerLanderCat: document.getElementById('reader-lander-cat'),
  readerLanderCount: document.getElementById('reader-lander-count'),
  readerLanderGrid: document.getElementById('reader-lander-grid'),
  readerCutsceneTabs: document.getElementById('reader-cutscene-tabs'),
  cutsceneTitle: document.getElementById('cutscene-title'),
  cutsceneMeta: document.getElementById('cutscene-meta'),
  btnCutsceneAll: document.getElementById('btn-cutscene-all'),
  btnCutscenePrev: document.getElementById('btn-cutscene-prev'),
  btnCutsceneNext: document.getElementById('btn-cutscene-next'),
  cutsceneSlidesBody: document.getElementById('cutscene-slides-body'),

  optResolution: document.getElementById('opt-resolution'),
  optScaler: document.getElementById('opt-scaler'),
  optMeleeZoom: document.getElementById('opt-meleezoom'),
  optKeepAspect: document.getElementById('opt-keepaspect'),
  optScanlines: document.getElementById('opt-scanlines'),
  optAiVoices: document.getElementById('opt-ai-voices'),
  optSubtitles: document.getElementById('opt-subtitles'),
  optSkipIntro: document.getElementById('opt-skipintro'),
  optNebulae: document.getElementById('opt-nebulae'),
  optOrbits: document.getElementById('opt-orbits'),
  optSmartAp: document.getElementById('opt-smartap'),
  optStereoSfx: document.getElementById('opt-stereosfx'),
};

function formatBytes(bytes) {
  if (!Number.isFinite(bytes) || bytes < 0) return '0 B';
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

function setStatus(kind, text) {
  els.statusChip.dataset.state = kind;
  els.statusText.textContent = text;
}

function appendLog(line, isErr = false) {
  const prefix = isErr ? '[ERR] ' : '';
  els.logOutput.textContent += `${prefix}${line}\n`;
  if (els.logOutput.textContent.length > 60000) {
    els.logOutput.textContent = els.logOutput.textContent.slice(-45000);
  }
  els.logOutput.scrollTop = els.logOutput.scrollHeight;
}

function showLoading(title, detail, pct) {
  els.loadingOverlay.classList.remove('hidden');
  els.loadingTitle.textContent = title;
  els.loadingDetail.textContent = detail;
  if (typeof pct === 'number') {
    els.progressFill.style.width = `${Math.max(0, Math.min(100, pct))}%`;
  }
}

function hideLoading() {
  els.loadingOverlay.classList.add('hidden');
}

/* ==================== IndexedDB Content Cache ==================== */
function openContentDb() {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open(CONTENT_DB_NAME, 1);
    req.onupgradeneeded = () => {
      const db = req.result;
      if (!db.objectStoreNames.contains(CONTENT_STORE)) {
        db.createObjectStore(CONTENT_STORE, { keyPath: 'filename' });
      }
    };
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}

async function listCachedPackages() {
  const db = await openContentDb();
  try {
    return await new Promise((resolve, reject) => {
      const tx = db.transaction(CONTENT_STORE, 'readonly');
      const req = tx.objectStore(CONTENT_STORE).openCursor();
      const map = new Map();
      req.onsuccess = () => {
        const cursor = req.result;
        if (cursor) {
          const val = cursor.value;
          map.set(val.filename, {
            filename: val.filename,
            sizeBytes: val.data ? val.data.byteLength : val.sizeBytes || 0,
            updatedAt: val.updatedAt || Date.now(),
            custom: Boolean(val.custom),
          });
          cursor.continue();
        } else {
          resolve(map);
        }
      };
      req.onerror = () => reject(req.error);
    });
  } finally {
    db.close();
  }
}

async function getCachedPackageData(filename) {
  const db = await openContentDb();
  try {
    return await new Promise((resolve, reject) => {
      const tx = db.transaction(CONTENT_STORE, 'readonly');
      const req = tx.objectStore(CONTENT_STORE).get(filename);
      req.onsuccess = () => resolve(req.result ? req.result.data : null);
      req.onerror = () => reject(req.error);
    });
  } finally {
    db.close();
  }
}

async function putCachedPackage(record) {
  const db = await openContentDb();
  try {
    await new Promise((resolve, reject) => {
      const tx = db.transaction(CONTENT_STORE, 'readwrite');
      tx.objectStore(CONTENT_STORE).put(record);
      tx.oncomplete = () => resolve();
      tx.onerror = () => reject(tx.error);
    });
  } finally {
    db.close();
  }
}

async function deleteCachedPackage(filename) {
  const db = await openContentDb();
  try {
    await new Promise((resolve, reject) => {
      const tx = db.transaction(CONTENT_STORE, 'readwrite');
      tx.objectStore(CONTENT_STORE).delete(filename);
      tx.oncomplete = () => resolve();
      tx.onerror = () => reject(tx.error);
    });
  } finally {
    db.close();
  }
}

/* ==================== Emscripten IDBFS Inspector / Backup ==================== */
function openIdbfsDbRaw() {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open(CONFIG_DIR, 21);
    req.onupgradeneeded = () => {
      const db = req.result;
      const store = db.objectStoreNames.contains('FILE_DATA')
        ? req.transaction.objectStore('FILE_DATA')
        : db.createObjectStore('FILE_DATA');
      if (!store.indexNames.contains('timestamp')) {
        store.createIndex('timestamp', 'timestamp', { unique: false });
      }
    };
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}

async function openIdbfsDb() {
  const db = await openIdbfsDbRaw();
  let hasIndex = false;
  try {
    const tx = db.transaction('FILE_DATA', 'readonly');
    hasIndex = tx.objectStore('FILE_DATA').indexNames.contains('timestamp');
  } catch {
    hasIndex = false;
  }
  if (hasIndex) return db;

  const saved = [];
  try {
    await new Promise((resolve) => {
      const tx = db.transaction('FILE_DATA', 'readonly');
      const req = tx.objectStore('FILE_DATA').openCursor();
      req.onsuccess = () => {
        const c = req.result;
        if (c) {
          saved.push([c.key, c.value]);
          c.continue();
        } else {
          resolve();
        }
      };
      req.onerror = () => resolve();
    });
  } catch {
    // Ignore
  }
  db.close();

  await new Promise((resolve, reject) => {
    const del = indexedDB.deleteDatabase(CONFIG_DIR);
    del.onsuccess = () => resolve();
    del.onerror = () => reject(del.error);
    del.onblocked = () => resolve();
  });

  const freshDb = await openIdbfsDbRaw();
  if (saved.length > 0) {
    await new Promise((resolve, reject) => {
      const tx = freshDb.transaction('FILE_DATA', 'readwrite');
      const store = tx.objectStore('FILE_DATA');
      for (const [k, v] of saved) store.put(v, k);
      tx.oncomplete = () => resolve();
      tx.onerror = () => reject(tx.error);
    });
  }
  return freshDb;
}

async function listIdbfsFiles() {
  const db = await openIdbfsDb();
  try {
    return await new Promise((resolve, reject) => {
      const tx = db.transaction('FILE_DATA', 'readonly');
      const req = tx.objectStore('FILE_DATA').openCursor();
      const files = [];
      req.onsuccess = () => {
        const c = req.result;
        if (c) {
          const entry = c.value;
          if (entry && entry.contents) {
            files.push({
              path: String(c.key),
              size: entry.contents.byteLength || entry.contents.length || 0,
              timestamp: entry.timestamp ? new Date(entry.timestamp).getTime() : Date.now(),
              mode: entry.mode,
              contents: entry.contents,
            });
          }
          c.continue();
        } else {
          resolve(files);
        }
      };
      req.onerror = () => reject(req.error);
    });
  } finally {
    db.close();
  }
}

async function deleteIdbfsFile(filePath) {
  const db = await openIdbfsDb();
  try {
    await new Promise((resolve, reject) => {
      const tx = db.transaction('FILE_DATA', 'readwrite');
      tx.objectStore('FILE_DATA').delete(filePath);
      tx.oncomplete = () => resolve();
      tx.onerror = () => reject(tx.error);
    });
  } finally {
    db.close();
  }
}

/* ==================== Settings & Persistence ==================== */
function getSettingsFromUI() {
  return {
    resolution: els.optResolution.value,
    scaler: els.optScaler.value,
    meleezoom: els.optMeleeZoom.value,
    keepaspect: els.optKeepAspect.checked,
    scanlines: els.optScanlines.checked,
    aiVoices: els.optAiVoices ? els.optAiVoices.checked : true,
    subtitles: els.optSubtitles.checked,
    skipintro: els.optSkipIntro.checked,
    nebulae: els.optNebulae.checked,
    orbits: els.optOrbits.checked,
    smartap: els.optSmartAp.checked,
    stereosfx: els.optStereoSfx.checked,
    storyExplorer: els.optStoryExplorer.checked,
  };
}

function syncExplorerUI(enabled) {
  const on = Boolean(enabled);
  if (els.optStoryExplorerHero) els.optStoryExplorerHero.checked = on;
  if (els.optStoryExplorer) els.optStoryExplorer.checked = on;
  if (els.explorerStrip) els.explorerStrip.classList.toggle('active', on);
  if (els.explorerPill) els.explorerPill.textContent = on ? 'ON' : 'OFF';
  if (els.warpDrawerStatus) {
    els.warpDrawerStatus.className = `warp-drawer-status ${on ? 'on' : 'off'}`;
    els.warpDrawerStatus.textContent = on
      ? 'Story Explorer Mode: ON — Bubble Warp, God Mode, Infinite Fuel/RU/Credits & Stillness Paused will activate on launch.'
      : 'Story Explorer Mode: OFF — toggle it ON in the launcher before launching to activate instant Bubble Warp.';
  }
}

function saveSettings() {
  try {
    localStorage.setItem(SETTINGS_KEY, JSON.stringify(getSettingsFromUI()));
  } catch {
    // Ignore quota issues
  }
}

function loadSettings() {
  try {
    const raw = localStorage.getItem(SETTINGS_KEY);
    if (!raw) {
      syncExplorerUI(false);
      return;
    }
    const s = JSON.parse(raw);
    if (s.resolution) els.optResolution.value = s.resolution;
    if (s.scaler) els.optScaler.value = s.scaler;
    if (s.meleezoom) els.optMeleeZoom.value = s.meleezoom;
    if (typeof s.keepaspect === 'boolean') els.optKeepAspect.checked = s.keepaspect;
    if (typeof s.scanlines === 'boolean') els.optScanlines.checked = s.scanlines;
    if (typeof s.aiVoices === 'boolean' && els.optAiVoices) els.optAiVoices.checked = s.aiVoices;
    if (typeof s.subtitles === 'boolean') els.optSubtitles.checked = s.subtitles;
    if (typeof s.skipintro === 'boolean') els.optSkipIntro.checked = s.skipintro;
    if (typeof s.nebulae === 'boolean') els.optNebulae.checked = s.nebulae;
    if (typeof s.orbits === 'boolean') els.optOrbits.checked = s.orbits;
    if (typeof s.smartap === 'boolean') els.optSmartAp.checked = s.smartap;
    if (typeof s.stereosfx === 'boolean') els.optStereoSfx.checked = s.stereosfx;
    syncExplorerUI(Boolean(s.storyExplorer));
  } catch {
    syncExplorerUI(false);
  }
}

function loadExtraAddons() {
  try {
    const raw = localStorage.getItem(EXTRA_ADDONS_KEY);
    if (raw) {
      for (const f of JSON.parse(raw)) state.extraAddons.add(f);
    }
  } catch {
    // Ignore
  }
}

function saveExtraAddons() {
  try {
    localStorage.setItem(EXTRA_ADDONS_KEY, JSON.stringify([...state.extraAddons]));
  } catch {
    // Ignore
  }
}

/* ==================== Package Fetching & Caching ==================== */
async function getCachedPackageRecord(filename) {
  const db = await openContentDb();
  try {
    return await new Promise((resolve, reject) => {
      const tx = db.transaction(CONTENT_STORE, 'readonly');
      const req = tx.objectStore(CONTENT_STORE).get(filename);
      req.onsuccess = () => resolve(req.result || null);
      req.onerror = () => reject(req.error);
    });
  } finally {
    db.close();
  }
}

async function ensurePackageInCache(pkg, onProgress) {
  const record = await getCachedPackageRecord(pkg.filename);
  const expectedVersion = pkg.packVersion || 1;
  if (record && record.data && (record.packVersion || 1) === expectedVersion) {
    if (onProgress) onProgress(record.data.byteLength, record.data.byteLength, true);
    return new Uint8Array(record.data);
  }

  const resp = await fetch(pkg.url);
  if (!resp.ok) {
    throw new Error(`Failed to fetch ${pkg.filename} (HTTP ${resp.status})`);
  }
  const total = Number(resp.headers.get('content-length')) || pkg.sizeBytes || 0;
  const reader = resp.body ? resp.body.getReader() : null;
  let data;

  if (reader) {
    const chunks = [];
    let loaded = 0;
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      chunks.push(value);
      loaded += value.byteLength;
      if (onProgress) onProgress(loaded, total || loaded, false);
    }
    data = new Uint8Array(loaded);
    let offset = 0;
    for (const chunk of chunks) {
      data.set(chunk, offset);
      offset += chunk.byteLength;
    }
  } else {
    data = new Uint8Array(await resp.arrayBuffer());
    if (onProgress) onProgress(data.byteLength, data.byteLength, false);
  }

  await putCachedPackage({
    filename: pkg.filename,
    packVersion: expectedVersion,
    sizeBytes: data.byteLength,
    updatedAt: Date.now(),
    custom: false,
    data,
  });
  state.cachedPackages = await listCachedPackages();
  updateMetaUI();
  return data;
}

/* ==================== UI Refreshers ==================== */
function updateMetaUI() {
  const hasBase = state.catalog && state.cachedPackages.has(state.catalog.baseContent.filename);
  const hasPaleDoor = state.catalog && state.cachedPackages.has(state.catalog.paleDoorPack.filename);

  if (hasBase && hasPaleDoor) {
    els.metaPackStatus.textContent = 'Cached Locally';
  } else if (hasPaleDoor) {
    els.metaPackStatus.textContent = 'Ready (26 MB first boot)';
  } else {
    els.metaPackStatus.textContent = 'Ready (28 MB first boot)';
  }

  if (state.swReady && hasBase && hasPaleDoor) {
    els.metaOfflineStatus.textContent = 'Ready Offline';
  } else if (state.swReady) {
    els.metaOfflineStatus.textContent = 'Engine Cached (Play once for full offline)';
  } else {
    els.metaOfflineStatus.textContent = 'Online';
  }

  renderExtraAddonsUI();
}

function renderExtraAddonsUI() {
  els.extraAddonsList.innerHTML = '';
  for (const filename of state.extraAddons) {
    const tag = document.createElement('span');
    tag.className = 'addon-tag';
    tag.innerHTML = `<span>${filename}</span>`;
    const btn = document.createElement('button');
    btn.className = 'btn-ghost small';
    btn.textContent = '×';
    btn.title = 'Remove soundtrack add-on';
    btn.onclick = async () => {
      state.extraAddons.delete(filename);
      saveExtraAddons();
      await deleteCachedPackage(filename);
      state.cachedPackages = await listCachedPackages();
      updateMetaUI();
    };
    tag.appendChild(btn);
    els.extraAddonsList.appendChild(tag);
  }
}

async function refreshSavesUI() {
  try {
    const files = await listIdbfsFiles();
    const saveFiles = files.filter((f) => f.path.includes('/save/') && !f.path.endsWith('/save'));
    els.metaSavesCount.textContent = `${saveFiles.length} ${saveFiles.length === 1 ? 'slot' : 'slots'}`;

    let totalCacheBytes = 0;
    for (const pkg of state.cachedPackages.values()) totalCacheBytes += pkg.sizeBytes;
    const totalSaveBytes = saveFiles.reduce((acc, f) => acc + f.size, 0);
    els.storageSummary.textContent = `Cached Game Archives: ${formatBytes(totalCacheBytes)} (${state.cachedPackages.size} files) · Saved Expeditions: ${saveFiles.length} (${formatBytes(totalSaveBytes)})`;

    if (saveFiles.length === 0) {
      els.savesTbody.innerHTML =
        '<tr><td colspan="4" class="muted">No saved expeditions yet. Press Esc inside the game and choose Settings → Save Game.</td></tr>';
      return;
    }

    els.savesTbody.innerHTML = '';
    saveFiles.sort((a, b) => b.timestamp - a.timestamp);
    for (const f of saveFiles) {
      const tr = document.createElement('tr');
      const shortName = f.path.replace(`${CONFIG_DIR}/`, '');
      const dateStr = new Date(f.timestamp).toLocaleString();
      tr.innerHTML = `
        <td><code>${shortName}</code></td>
        <td>${formatBytes(f.size)}</td>
        <td>${dateStr}</td>
        <td><button class="btn-danger small">Delete</button></td>
      `;
      tr.querySelector('button').onclick = async () => {
        if (!confirm(`Delete save file ${shortName}?`)) return;
        await deleteIdbfsFile(f.path);
        await refreshSavesUI();
      };
      els.savesTbody.appendChild(tr);
    }
  } catch (err) {
    appendLog(`Save inspector error: ${err.message}`, true);
  }
}

/* ==================== Config & Launch Args ==================== */
function buildLaunchArgs(mode) {
  const s = getSettingsFromUI();
  const args = [
    '--contentdir', CONTENT_DIR,
    '--configdir', CONFIG_DIR,
    '--sound', 'openal',
    '--windowed',
    '--res', s.resolution,
    '--scale', s.scaler,
    '--meleezoom', s.meleezoom,
    '--extended',
    '--customseed', '215908',
  ];

  if (s.keepaspect) args.push('--keepaspectratio');
  if (s.scanlines) args.push('--scanlines');
  if (!s.subtitles) args.push('--nosubtitles');
  if (s.stereosfx) args.push('--stereosfx');
  if (s.skipintro || state.selectedChapter > 1) args.push('--skipintro');
  if (s.nebulae) args.push('--nebulae');
  if (s.orbits) {
    args.push('--orbitingplanets', '--texturedplanets');
  }
  if (s.smartap) {
    args.push('--smartautopilot', '--showvisitstars');
  }

  for (const filename of state.extraAddons) {
    if (filename.includes('3domusic')) args.push('--addon', '3domusic');
    if (filename.includes('remix')) args.push('--addon', 'remix');
  }

  if (mode === 'melee') args.push('--melee');
  if (mode === 'load') args.push('--loadgame');
  return args;
}

function patchUqmConfig(FS, settings) {
  const cfgPath = `${CONFIG_DIR}/uqm.cfg`;
  let lines = [];
  try {
    if (FS.analyzePath(cfgPath).exists) {
      const existing = FS.readFile(cfgPath, { encoding: 'utf8' });
      lines = existing.split(/\r?\n/).filter((l) => l.trim().length > 0);
    }
  } catch {
    lines = [];
  }

  let blowup = 1;
  if (settings.resolution === '320x240') blowup = 0;
  else if (settings.resolution === '640x480') blowup = 1;
  else if (settings.resolution === '960x720') blowup = 2;

  const overrides = new Map([
    ['config.resolutionfactor', 'INT32:0'],
    ['config.loresBlowupScale', `INT32:${blowup}`],
    ['config.audiodriver', 'STRING:openal'],
    ['config.fullscreen', 'INT32:0'],
    ['config.speech', `BOOLEAN:${settings.aiVoices ? 'true' : 'false'}`],
    ['config.speechvol', 'INT32:100'],
    ['config.subtitles', `BOOLEAN:${settings.subtitles ? 'true' : 'false'}`],
    ['config.seedType', 'INT32:3'],
    ['config.customSeed', 'INT32:215908'],
  ]);

  const seen = new Set();
  const updated = lines.map((line) => {
    const eq = line.indexOf('=');
    if (eq === -1) return line;
    const key = line.slice(0, eq).trim();
    if (overrides.has(key)) {
      seen.add(key);
      return `${key} = ${overrides.get(key)}`;
    }
    return line;
  });
  for (const [k, v] of overrides.entries()) {
    if (!seen.has(k)) updated.push(`${k} = ${v}`);
  }
  FS.writeFile(cfgPath, updated.join('\n') + '\n');
}

function patchCheatsConfig(FS, settings) {
  const cfgPath = `${CONFIG_DIR}/cheats.cfg`;
  let lines = [];
  try {
    if (FS.analyzePath(cfgPath).exists) {
      const existing = FS.readFile(cfgPath, { encoding: 'utf8' });
      lines = existing.split(/\r?\n/).filter((l) => l.trim().length > 0);
    }
  } catch {
    lines = [];
  }

  // Note: UQM MegaMod loads cheats.cfg with LoadResourceIndex(configDir, "cheats.cfg", "cheat."),
  // so keys inside cheats.cfg MUST be unprefixed (e.g. bubbleWarp, godModes, paleDoorChapter).
  const on = Boolean(settings.storyExplorer);
  const chap = Number(state.selectedChapter) || 1;
  const autotest = new URLSearchParams(window.location.search).get('autotest') === '1';
  const overrides = new Map([
    ['bubbleWarp', `BOOLEAN:${on ? 'true' : 'false'}`],
    ['godModes', `INT32:${on ? 3 : 0}`],
    ['infiniteFuel', `BOOLEAN:${on ? 'true' : 'false'}`],
    ['infiniteRU', `BOOLEAN:${on ? 'true' : 'false'}`],
    ['infiniteCredits', `BOOLEAN:${on ? 'true' : 'false'}`],
    ['kohrStahp', `BOOLEAN:${on ? 'true' : 'false'}`],
    ['unlockShips', `BOOLEAN:${on ? 'true' : 'false'}`],
    ['paleDoorChapter', `INT32:${chap}`],
    ['autotest', `INT32:${autotest ? 1 : 0}`],
  ]);

  const seen = new Set();
  const updated = lines.map((line) => {
    const eq = line.indexOf('=');
    if (eq === -1) return line;
    const key = line.slice(0, eq).trim();
    if (overrides.has(key)) {
      seen.add(key);
      return `${key} = ${overrides.get(key)}`;
    }
    return line;
  });
  for (const [k, v] of overrides.entries()) {
    if (!seen.has(k)) updated.push(`${k} = ${v}`);
  }
  FS.writeFile(cfgPath, updated.join('\n') + '\n');
}

/* ==================== WASM Engine Boot Sequence ==================== */
function loadEmscriptenScript() {
  return new Promise((resolve, reject) => {
    if (typeof window.createUqmModule === 'function') {
      resolve(window.createUqmModule);
      return;
    }
    const script = document.createElement('script');
    script.src = '/wasm/UrQuanMasters.js';
    script.async = true;
    script.onload = () => {
      if (typeof window.createUqmModule === 'function') {
        resolve(window.createUqmModule);
      } else {
        reject(new Error('createUqmModule factory not found in UrQuanMasters.js'));
      }
    };
    script.onerror = () => reject(new Error('Failed to load /wasm/UrQuanMasters.js'));
    document.head.appendChild(script);
  });
}

function setupIdbfsSyncHook(FS) {
  function runSync() {
    if (state.syncInFlight) {
      state.syncPending = true;
      return;
    }
    state.syncInFlight = true;
    state.syncPending = false;
    FS.syncfs(false, (err) => {
      state.syncInFlight = false;
      if (err) {
        appendLog(`IndexedDB sync error: ${err}`, true);
        setStatus('error', 'Save sync failed');
      } else {
        setStatus('running', 'Saved to Browser');
        refreshSavesUI();
        setTimeout(() => {
          if (state.running) {
            setStatus('running', els.optStoryExplorer.checked ? 'Story Explorer Active' : 'Pale Door Active');
          }
        }, 2000);
      }
      if (state.syncPending) runSync();
    });

    if (!state.persistRequested && navigator.storage && navigator.storage.persist) {
      state.persistRequested = true;
      navigator.storage.persist().catch(() => {});
    }
  }

  let debounceTimer = null;
  window.wasm_syncfs = () => {
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(runSync, 150);
  };
}

async function launchGame(mode = 'main') {
  if (state.running) return;
  if (!window.crossOriginIsolated || typeof SharedArrayBuffer === 'undefined') {
    alert('SharedArrayBuffer is unavailable. Ensure COOP/COEP headers are enabled.');
    return;
  }

  for (const ctx of trackedAudioContexts) {
    if (ctx.state === 'suspended') ctx.resume().catch(() => {});
  }

  stopStarfield();
  els.launcherOverlay.classList.add('hidden');
  setStatus('loading', 'Opening the Pale Door...');
  showLoading('Preparing Beyond the Pale Door', 'Loading base engine archive...', 6);

  try {
    const preSettings = getSettingsFromUI();
    const basePkg = state.catalog.baseContent;
    const baseData = await ensurePackageInCache(basePkg, (loaded, total, fromCache) => {
      const pct = total > 0 ? 6 + Math.round((loaded / total) * 34) : 20;
      showLoading(
        fromCache ? 'Loading Cached Base Archive' : 'Downloading Base Archive (First Boot)',
        `${basePkg.filename} — ${formatBytes(loaded)} / ${formatBytes(total)}`,
        pct
      );
    });

    const palePkg = state.catalog.paleDoorPack;
    const paleData = await ensurePackageInCache(palePkg, (loaded, total, fromCache) => {
      const pct = total > 0 ? 40 + Math.round((loaded / total) * 16) : 48;
      showLoading(
        fromCache ? 'Loading Pale Door Story Pack' : 'Downloading Beyond the Pale Door Pack',
        `${palePkg.filename} — ${formatBytes(loaded)} / ${formatBytes(total)}`,
        pct
      );
    });

    let voicesPkg = null;
    let voicesData = null;
    if (preSettings.aiVoices && state.catalog.paleDoorVoicesPack) {
      voicesPkg = state.catalog.paleDoorVoicesPack;
      voicesData = await ensurePackageInCache(voicesPkg, (loaded, total, fromCache) => {
        const pct = total > 0 ? 56 + Math.round((loaded / total) * 20) : 66;
        showLoading(
          fromCache ? 'Loading 17-Race Neural AI Voices' : 'Downloading 17-Race Neural AI Voice Pack',
          `${voicesPkg.filename} — ${formatBytes(loaded)} / ${formatBytes(total)}`,
          pct
        );
      });
    }

    const extraFiles = [];
    for (const filename of state.extraAddons) {
      const data = await getCachedPackageData(filename);
      if (data) extraFiles.push({ filename, data: new Uint8Array(data) });
    }

    showLoading('Compiling WebAssembly Engine', 'Booting Pale Door WASM runtime...', 80);
    const createUqmModule = await loadEmscriptenScript();

    const moduleInstance = await createUqmModule({
      canvas: els.gameCanvas,
      locateFile: (filename) => `/wasm/${filename}`,
      noInitialRun: true,
      print: (text) => appendLog(text, false),
      printErr: (text) => appendLog(text, true),
      onAbort: (what) => {
        appendLog(`WASM Abort: ${what}`, true);
        setStatus('error', 'Engine Aborted');
      },
      onExit: (code) => {
        appendLog(`Beyond the Pale Door exited with status ${code}`);
        setStatus('ready', 'Session Ended');
      },
    });

    state.module = moduleInstance;
    setupLiveNavBridge(moduleInstance);
    if (new URLSearchParams(window.location.search).get('autotest') === '1') {
      setupAutotestBridge(moduleInstance);
    }
    const FS = moduleInstance.FS;

    showLoading('Mounting Virtual Filesystem', 'Activating Pale Drift overrides, AI Voices & IndexedDB saves...', 90);

    FS.mkdirTree(`${CONTENT_DIR}/packages`);
    FS.mkdirTree(`${CONTENT_DIR}/addons`);
    FS.writeFile(`${CONTENT_DIR}/version`, '0.8.5\n');
    FS.writeFile(`${CONTENT_DIR}/packages/${basePkg.filename}`, baseData);
    FS.writeFile(`${CONTENT_DIR}/addons/${palePkg.filename}`, paleData);
    if (voicesPkg && voicesData) {
      FS.writeFile(`${CONTENT_DIR}/addons/${voicesPkg.filename}`, voicesData);
    }

    for (const addon of extraFiles) {
      FS.writeFile(`${CONTENT_DIR}/addons/${addon.filename}`, addon.data);
    }

    FS.mkdirTree(CONFIG_DIR);
    FS.mount(moduleInstance.IDBFS, {}, CONFIG_DIR);
    await new Promise((resolve, reject) => {
      FS.syncfs(true, (err) => (err ? reject(err) : resolve()));
    });

    setupIdbfsSyncHook(FS);

    const settings = getSettingsFromUI();
    patchUqmConfig(FS, settings);
    patchCheatsConfig(FS, settings);
    if (settings.storyExplorer) {
      appendLog('Story Explorer Mode ENABLED: Bubble Warp, Full God Mode, Infinite Fuel/RU/Credits, Stillness Paused, All Ships Unlocked.');
    }

    showLoading('Crossing the Pale Door', 'Entering Lantern Point (Stillness Frontier)...', 98);

    state.running = true;
    document.body.classList.add('mode-playing');
    els.btnAudio.classList.remove('hidden');
    els.btnTouch.classList.remove('hidden');
    els.btnRenderMode.classList.remove('hidden');
    els.btnFullscreen.classList.remove('hidden');
    els.btnReboot.classList.remove('hidden');
    els.btnOpenReader?.classList.add('hidden');
    els.commandDeck.classList.add('hidden');
    hideLoading();
    setStatus('running', settings.storyExplorer ? 'Story Explorer Active' : 'Pale Door Active');

    const args = buildLaunchArgs(mode);
    appendLog(`Launching Beyond the Pale Door: ${args.join(' ')}`);
    els.gameCanvas.focus();

    try {
      moduleInstance.callMain(args);
    } catch (err) {
      if (err && err.name === 'ExitStatus') {
        appendLog(`Exited cleanly (${err.status})`);
      } else if (String(err) !== 'unwind') {
        throw err;
      }
    }

    setTimeout(() => {
      for (const ctx of trackedAudioContexts) {
        if (ctx.state === 'suspended' && !state.audioMuted) {
          ctx.resume().catch(() => {});
        }
      }
    }, 600);
  } catch (err) {
    appendLog(`Launch failed: ${err?.stack || err?.message || err}`, true);
    hideLoading();
    els.launcherOverlay.classList.remove('hidden');
    document.body.classList.remove('mode-playing');
    els.commandDeck.classList.remove('hidden');
    state.running = false;
    setStatus('error', 'Launch Error');
    els.logDrawer.classList.remove('hidden');
  }
}

/* ==================== Touch & Keyboard Controls ==================== */
const KEY_CODE_MAP = {
  ArrowUp: { key: 'ArrowUp', keyCode: 38 },
  ArrowDown: { key: 'ArrowDown', keyCode: 40 },
  ArrowLeft: { key: 'ArrowLeft', keyCode: 37 },
  ArrowRight: { key: 'ArrowRight', keyCode: 39 },
  Enter: { key: 'Enter', keyCode: 13 },
  Space: { key: ' ', keyCode: 32 },
  ShiftRight: { key: 'Shift', keyCode: 16 },
  Escape: { key: 'Escape', keyCode: 27 },
};

function emitVirtualKey(code, type) {
  const info = KEY_CODE_MAP[code] || { key: code, keyCode: 0 };
  const ev = new KeyboardEvent(type, {
    key: info.key,
    code,
    keyCode: info.keyCode,
    which: info.keyCode,
    bubbles: true,
    cancelable: true,
  });
  window.dispatchEvent(ev);
  els.gameCanvas.dispatchEvent(ev);
}

function setupTouchControls() {
  els.touchControls.querySelectorAll('[data-key]').forEach((btn) => {
    const code = btn.dataset.key;
    const press = (e) => {
      e.preventDefault();
      btn.classList.add('pressed');
      emitVirtualKey(code, 'keydown');
    };
    const release = (e) => {
      e.preventDefault();
      if (!btn.classList.contains('pressed')) return;
      btn.classList.remove('pressed');
      emitVirtualKey(code, 'keyup');
    };
    btn.addEventListener('pointerdown', press);
    btn.addEventListener('pointerup', release);
    btn.addEventListener('pointercancel', release);
    btn.addEventListener('pointerleave', release);
  });
}

window.addEventListener(
  'keydown',
  (e) => {
    const warpOpen = els.warpDrawer && !els.warpDrawer.classList.contains('hidden');
    if (warpOpen) {
      if (e.key === 'Escape') {
        e.preventDefault();
        e.stopPropagation();
        closeWarpDrawer();
      }
      return;
    }

    if (!state.running) {
      const tag = document.activeElement?.tagName;
      if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;
      const readerActive = document.getElementById('tab-reader')?.classList.contains('active');
      if (readerActive && state.storyData) {
        if (state.reader.view === 'factions' && state.reader.stepMode) {
          if (e.key === 'ArrowRight') {
            e.preventDefault();
            stepDialogue(1);
          } else if (e.key === 'ArrowLeft') {
            e.preventDefault();
            stepDialogue(-1);
          }
        } else if (state.reader.view === 'cutscenes' && !state.reader.cutsceneShowAll) {
          if (e.key === 'ArrowRight') {
            e.preventDefault();
            stepCutscene(1);
          } else if (e.key === 'ArrowLeft') {
            e.preventDefault();
            stepCutscene(-1);
          }
        }
      }
      return;
    }

    if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Space'].includes(e.code)) {
      e.preventDefault();
    }
    if (!state.audioMuted) {
      for (const ctx of trackedAudioContexts) {
        if (ctx.state === 'suspended') ctx.resume().catch(() => {});
      }
    }
  },
  { passive: false }
);

/* ==================== Pale Drift Starfield ==================== */
function startStarfield() {
  const canvas = els.starfieldCanvas;
  const ctx = canvas.getContext('2d');
  if (!ctx) return;

  const stars = Array.from({ length: 120 }, () => ({
    x: Math.random(),
    y: Math.random(),
    z: 0.25 + Math.random() * 0.75,
    r: 0.6 + Math.random() * 1.4,
    tint: Math.random() > 0.78 ? '#62dfd0' : Math.random() > 0.88 ? '#e6b35a' : '#dceef2',
  }));

  function resize() {
    const rect = canvas.getBoundingClientRect();
    canvas.width = Math.max(320, Math.floor(rect.width));
    canvas.height = Math.max(240, Math.floor(rect.height));
  }
  resize();
  window.addEventListener('resize', resize);

  function frame() {
    ctx.fillStyle = '#04090d';
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    for (const s of stars) {
      s.x -= 0.00024 * s.z;
      if (s.x < 0) {
        s.x = 1;
        s.y = Math.random();
      }
      ctx.globalAlpha = 0.3 + s.z * 0.65;
      ctx.fillStyle = s.tint;
      ctx.beginPath();
      ctx.arc(s.x * canvas.width, s.y * canvas.height, s.r, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.globalAlpha = 1;
    state.starfieldRaf = requestAnimationFrame(frame);
  }
  state.starfieldRaf = requestAnimationFrame(frame);
}

function stopStarfield() {
  if (state.starfieldRaf) {
    cancelAnimationFrame(state.starfieldRaf);
    state.starfieldRaf = null;
  }
}

/* ==================== Backup Export / Import ==================== */
async function exportSavesBackup() {
  const files = await listIdbfsFiles();
  const payload = {
    app: 'uqm-pale-door',
    exportedAt: new Date().toISOString(),
    configDir: CONFIG_DIR,
    files: files.map((f) => ({
      path: f.path,
      timestamp: f.timestamp,
      mode: f.mode,
      dataBase64: btoa(String.fromCharCode(...new Uint8Array(f.contents))),
    })),
  };
  const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = `pale-door-saves-${new Date().toISOString().slice(0, 10)}.json`;
  a.click();
  URL.revokeObjectURL(a.href);
}

async function importSavesBackup(file) {
  const text = await file.text();
  const parsed = JSON.parse(text);
  if (!parsed || !Array.isArray(parsed.files)) {
    throw new Error('Invalid save backup JSON');
  }
  const db = await openIdbfsDb();
  try {
    await new Promise((resolve, reject) => {
      const tx = db.transaction('FILE_DATA', 'readwrite');
      const store = tx.objectStore('FILE_DATA');
      for (const f of parsed.files) {
        const bin = atob(f.dataBase64);
        const bytes = new Uint8Array(bin.length);
        for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
        store.put(
          {
            timestamp: new Date(f.timestamp || Date.now()),
            mode: f.mode || 33206,
            contents: bytes,
          },
          f.path
        );
      }
      tx.oncomplete = () => resolve();
      tx.onerror = () => reject(tx.error);
    });
  } finally {
    db.close();
  }
  await refreshSavesUI();
}

/* ==================== Warp Guide & Interactive Story Reader ==================== */
function escapeHtml(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function waveClass(wave) {
  const w = String(wave || '').toLowerCase();
  if (w.includes('wave 3')) return 'wave3';
  if (w.includes('wave 2')) return 'wave2';
  if (w.includes('wave 1')) return 'wave1';
  return '';
}

function formatTagLabel(tag) {
  return String(tag || '')
    .replace(/_/g, ' ')
    .toLowerCase()
    .replace(/\b\w/g, (c) => c.toUpperCase());
}

async function loadStoryData() {
  if (state.storyData) return state.storyData;
  if (!state.storyLoadPromise) {
    state.storyLoadPromise = fetch('/story-reader-data.json')
      .then((resp) => {
        if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
        return resp.json();
      })
      .then((data) => {
        state.storyData = data;
        return data;
      })
      .catch((err) => {
        state.storyLoadPromise = null;
        throw err;
      });
  }
  return state.storyLoadPromise;
}

function renderWarpGuide(stops) {
  if (!els.warpGuideList) return;
  els.warpGuideList.innerHTML = stops
    .map(
      (s) => `
      <article class="warp-card">
        <div class="warp-card-top">
          <span class="warp-step-badge">${escapeHtml(s.step)}</span>
          <span class="wave-badge ${waveClass(s.wave)}">${escapeHtml(s.wave)}</span>
        </div>
        <h4>${escapeHtml(s.name)}</h4>
        <div class="warp-coords-row">
          <span class="coord-chip">★ ${escapeHtml(s.star)} (${escapeHtml(s.coords)})</span>
          <span class="coord-chip qs">QS: ${escapeHtml(s.qs)}</span>
        </div>
        <p>${escapeHtml(s.note)}</p>
      </article>`
    )
    .join('');
}

function loadAnchors() {
  try {
    const raw = JSON.parse(localStorage.getItem(ANCHORS_KEY) || '[]');
    state.anchorsDone = new Set(Array.isArray(raw) ? raw : []);
  } catch {
    state.anchorsDone = new Set();
  }
}

function saveAnchors() {
  try {
    localStorage.setItem(ANCHORS_KEY, JSON.stringify([...state.anchorsDone]));
  } catch {
    // Ignore storage errors
  }
}

function renderAnchorsTracker() {
  if (!els.anchorsChecklist) return;
  const doneCount = HARMONIC_ANCHORS.filter((a) => state.anchorsDone.has(a.id)).length;
  if (els.anchorsTrackerCount) {
    els.anchorsTrackerCount.textContent = `${doneCount} / ${HARMONIC_ANCHORS.length} Restored`;
  }
  if (els.anchorsProgressFill) {
    els.anchorsProgressFill.style.width = `${Math.round((doneCount / HARMONIC_ANCHORS.length) * 100)}%`;
  }
  els.anchorsChecklist.innerHTML = HARMONIC_ANCHORS.map((a) => {
    const done = state.anchorsDone.has(a.id);
    return `
      <li>
        <label class="anchor-item ${done ? 'done' : ''}">
          <input type="checkbox" data-anchor-id="${escapeHtml(a.id)}" ${done ? 'checked' : ''} />
          <span class="anchor-item-copy">
            <span class="anchor-item-title">${escapeHtml(a.title)}</span>
            <span class="anchor-item-sub">${escapeHtml(a.sub)}</span>
          </span>
        </label>
      </li>`;
  }).join('');

  els.anchorsChecklist.querySelectorAll('input[data-anchor-id]').forEach((cb) => {
    cb.addEventListener('change', () => {
      const id = cb.dataset.anchorId;
      if (cb.checked) state.anchorsDone.add(id);
      else state.anchorsDone.delete(id);
      saveAnchors();
      renderAnchorsTracker();
    });
  });
}

function selectChapter(chapNum, syncAnchors = true) {
  const chap = CHAPTER_PRESETS[chapNum] ? Number(chapNum) : 1;
  state.selectedChapter = chap;
  const preset = CHAPTER_PRESETS[chap];
  if (els.chapterPills) {
    els.chapterPills.querySelectorAll('.chapter-pill').forEach((btn) => {
      btn.classList.toggle('active', Number(btn.dataset.chapter) === chap);
    });
  }
  if (els.chapterActiveSummary) {
    els.chapterActiveSummary.textContent = `${preset.label} — ${preset.summary}`;
  }
  if (els.btnLaunchMain) {
    els.btnLaunchMain.textContent = preset.cta;
  }
  if (syncAnchors && chap > 1) {
    for (const id of preset.anchorsCompleted) state.anchorsDone.add(id);
    saveAnchors();
    renderAnchorsTracker();
  }
}

async function openWarpDrawer() {
  syncExplorerUI(els.optStoryExplorer.checked);
  renderAnchorsTracker();
  els.warpDrawer.classList.remove('hidden');
  try {
    const data = await loadStoryData();
    renderWarpGuide(data.warpGuide || []);
  } catch (err) {
    els.warpGuideList.innerHTML = `<p class="muted">Failed to load warp atlas: ${escapeHtml(err.message)}</p>`;
  }
}

function closeWarpDrawer() {
  els.warpDrawer.classList.add('hidden');
  if (state.running) {
    els.gameCanvas.focus();
  }
}

function getActiveFaction() {
  if (!state.storyData?.factions?.length) return null;
  return (
    state.storyData.factions.find((f) => f.id === state.reader.factionId) ||
    state.storyData.factions[0]
  );
}

function getFilteredDialogueEntries(faction) {
  if (!faction) return [];
  const q = state.reader.search.trim().toLowerCase();
  return faction.entries.filter((e) => {
    if (state.reader.bespokeOnly && !e.bespoke) return false;
    if (state.reader.speaker !== 'all' && e.kind !== state.reader.speaker) return false;
    if (q) {
      const hay = `${e.tag} ${e.text}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });
}

function renderDialogueCardHtml(entry, factionName, idx) {
  const speakerLabel = entry.kind === 'player' ? '> CAPTAIN PROMPT' : factionName;
  const bespokeTag = entry.bespoke ? '<span class="bespoke-dot">Bespoke</span>' : '';
  return `
    <article class="dialogue-card ${entry.kind}" data-tag="${escapeHtml(entry.tag)}" data-idx="${idx}">
      <div class="dialogue-card-meta">
        <span class="speaker-pill">${escapeHtml(speakerLabel)}</span>
        <span>${bespokeTag} <code class="tag-code">#(${escapeHtml(entry.tag)})</code></span>
      </div>
      <p class="dialogue-text">${escapeHtml(entry.text)}</p>
    </article>
  `;
}

function renderFactionList() {
  if (!state.storyData) return;
  els.readerFactionList.innerHTML = state.storyData.factions
    .map((f) => {
      const active = f.id === state.reader.factionId ? 'active' : '';
      return `
        <button type="button" class="reader-faction-item ${active}" data-faction-id="${escapeHtml(f.id)}">
          <img class="reader-faction-thumb" src="${escapeHtml(f.portrait)}" alt="${escapeHtml(f.name)}" loading="lazy" />
          <div class="reader-faction-meta">
            <span class="reader-faction-name">${escapeHtml(f.name)}</span>
            <span class="reader-faction-sub">
              <span class="wave-badge ${waveClass(f.wave)}">${escapeHtml(f.wave)}</span>
              <span>${f.bespokeCount}/${f.totalCount}</span>
            </span>
          </div>
        </button>`;
    })
    .join('');

  els.readerFactionList.querySelectorAll('.reader-faction-item').forEach((btn) => {
    btn.addEventListener('click', () => {
      state.reader.factionId = btn.dataset.factionId;
      state.reader.stepIndex = 0;
      renderFactionList();
      renderFactionCommPane();
    });
  });
}

function renderFactionCommPane() {
  const faction = getActiveFaction();
  if (!faction) return;

  const pct = faction.totalCount > 0 ? Math.round((faction.bespokeCount / faction.totalCount) * 100) : 100;
  els.commBridgeHeader.innerHTML = `
    <img class="comm-bridge-portrait" src="${escapeHtml(faction.portrait)}" alt="${escapeHtml(faction.name)}" />
    <div class="comm-bridge-info">
      <h4>${escapeHtml(faction.name)}</h4>
      <div class="comm-bridge-tags">
        <span class="wave-badge ${waveClass(faction.wave)}">${escapeHtml(faction.wave)}</span>
        <span>★ ${escapeHtml(faction.star)}</span>
        <span>${faction.bespokeCount}/${faction.totalCount} bespoke (${pct}%)</span>
      </div>
      <p>${escapeHtml(faction.summary)}</p>
    </div>
  `;

  // Key Moment jump pills
  if (faction.highlights?.length) {
    els.readerHighlights.innerHTML =
      '<span class="highlights-label">Key Moments:</span>' +
      faction.highlights
        .map(
          (tag) =>
            `<button type="button" class="highlight-chip" data-jump-tag="${escapeHtml(tag)}">${escapeHtml(formatTagLabel(tag))}</button>`
        )
        .join('');
    els.readerHighlights.querySelectorAll('.highlight-chip').forEach((chip) => {
      chip.addEventListener('click', () => jumpToDialogueTag(chip.dataset.jumpTag));
    });
  } else {
    els.readerHighlights.innerHTML = '';
  }

  const filtered = getFilteredDialogueEntries(faction);
  els.btnReaderStepMode.textContent = state.reader.stepMode ? 'Step-Through: On' : 'Step-Through: Off';

  if (filtered.length === 0) {
    els.readerStepBar.classList.add('hidden');
    els.readerDialogueList.innerHTML =
      '<p class="muted" style="padding:14px;">No dialogue lines match your current search/filter. Try clearing search or toggling Bespoke Only.</p>';
    return;
  }

  if (state.reader.stepMode) {
    state.reader.stepIndex = Math.max(0, Math.min(state.reader.stepIndex, filtered.length - 1));
    els.readerStepBar.classList.remove('hidden');
    els.readerStepCounter.textContent = `Line ${state.reader.stepIndex + 1} / ${filtered.length}`;
    els.btnStepPrev.disabled = state.reader.stepIndex <= 0;
    els.btnStepNext.disabled = state.reader.stepIndex >= filtered.length - 1;
    els.readerDialogueList.innerHTML = renderDialogueCardHtml(
      filtered[state.reader.stepIndex],
      faction.name,
      state.reader.stepIndex
    );
  } else {
    els.readerStepBar.classList.add('hidden');
    els.readerDialogueList.innerHTML = filtered
      .map((entry, idx) => renderDialogueCardHtml(entry, faction.name, idx))
      .join('');
  }
}

function jumpToDialogueTag(tag) {
  const faction = getActiveFaction();
  if (!faction) return;

  let filtered = getFilteredDialogueEntries(faction);
  let targetIdx = filtered.findIndex((e) => e.tag === tag);
  if (targetIdx === -1) {
    // Relax filters so the Key Moment jump always succeeds
    state.reader.search = '';
    els.readerSearch.value = '';
    state.reader.speaker = 'all';
    els.readerSpeakerFilter.value = 'all';
    const rawEntry = faction.entries.find((e) => e.tag === tag);
    if (rawEntry && !rawEntry.bespoke) {
      state.reader.bespokeOnly = false;
      els.readerBespokeOnly.checked = false;
    }
    filtered = getFilteredDialogueEntries(faction);
    targetIdx = filtered.findIndex((e) => e.tag === tag);
  }
  if (targetIdx === -1) return;

  if (state.reader.stepMode) {
    state.reader.stepIndex = targetIdx;
    renderFactionCommPane();
    return;
  }

  renderFactionCommPane();
  const card = els.readerDialogueList.querySelector(`[data-tag="${CSS.escape(tag)}"]`);
  if (card) {
    card.scrollIntoView({ behavior: 'smooth', block: 'center' });
    card.classList.add('pulse');
    setTimeout(() => card.classList.remove('pulse'), 1400);
  }
}

function stepDialogue(delta) {
  const faction = getActiveFaction();
  if (!faction) return;
  const filtered = getFilteredDialogueEntries(faction);
  if (filtered.length === 0) return;
  state.reader.stepIndex = Math.max(0, Math.min(filtered.length - 1, state.reader.stepIndex + delta));
  renderFactionCommPane();
}

function renderLandersView() {
  if (!state.storyData) return;
  const q = state.reader.landerSearch.trim().toLowerCase();
  const cat = state.reader.landerCat;
  const matched = state.storyData.landers.filter((l) => {
    if (cat !== 'all' && l.category !== cat) return false;
    if (q) {
      const hay = `${l.id} ${l.title} ${l.logs.join(' ')}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });

  els.readerLanderCount.textContent = `Showing ${matched.length} of ${state.storyData.landers.length} planetary logs`;
  if (matched.length === 0) {
    els.readerLanderGrid.innerHTML = '<p class="muted">No planetary discovery logs match that search.</p>';
    return;
  }

  els.readerLanderGrid.innerHTML = matched
    .map(
      (l) => `
      <article class="lander-card">
        <div class="lander-card-head">
          <span class="wave-badge ${l.category === 'Energy' ? 'wave1' : 'wave2'}">${escapeHtml(l.category)}</span>
          <code class="tag-code">${escapeHtml(l.id)}</code>
        </div>
        <h4>${escapeHtml(l.title)}</h4>
        ${l.logs.map((entry) => `<p class="lander-log-entry">${escapeHtml(entry)}</p>`).join('')}
      </article>`
    )
    .join('');
}

function renderCutscenesView() {
  if (!state.storyData?.cutscenes?.length) return;
  const cutscenes = state.storyData.cutscenes;
  const active = cutscenes.find((c) => c.id === state.reader.cutsceneId) || cutscenes[0];

  els.readerCutsceneTabs.innerHTML = cutscenes
    .map(
      (c) => `
      <button type="button" class="cutscene-tab ${c.id === active.id ? 'active' : ''}" data-cutscene-id="${escapeHtml(c.id)}">
        <span>${escapeHtml(c.title)}</span>
        <span class="wave-badge ${waveClass(c.wave)}">${c.slides.length}</span>
      </button>`
    )
    .join('');

  els.readerCutsceneTabs.querySelectorAll('.cutscene-tab').forEach((btn) => {
    btn.addEventListener('click', () => {
      state.reader.cutsceneId = btn.dataset.cutsceneId;
      state.reader.cutsceneSlide = 0;
      renderCutscenesView();
    });
  });

  const total = active.slides.length;
  state.reader.cutsceneSlide = Math.max(0, Math.min(state.reader.cutsceneSlide, Math.max(0, total - 1)));
  els.cutsceneTitle.textContent = active.title;
  els.cutsceneMeta.textContent = state.reader.cutsceneShowAll
    ? `${active.wave} · Showing all ${total} slides (${active.file})`
    : `${active.wave} · Slide ${state.reader.cutsceneSlide + 1} of ${total} (${active.file})`;

  els.btnCutsceneAll.textContent = state.reader.cutsceneShowAll ? 'Single-Slide View' : 'Show All Slides';
  els.btnCutscenePrev.disabled = state.reader.cutsceneShowAll || state.reader.cutsceneSlide <= 0;
  els.btnCutsceneNext.disabled = state.reader.cutsceneShowAll || state.reader.cutsceneSlide >= total - 1;

  const bannerHtml = active.image
    ? `<img class="cutscene-banner" src="${escapeHtml(active.image)}" alt="${escapeHtml(active.title)}" />`
    : '';

  if (state.reader.cutsceneShowAll) {
    els.cutsceneSlidesBody.innerHTML =
      bannerHtml +
      active.slides
        .map(
          (txt, i) => `
          <div class="cutscene-slide">
            <span class="cutscene-slide-num">Slide ${i + 1} / ${total}</span>
            <p>${escapeHtml(txt)}</p>
          </div>`
        )
        .join('');
  } else {
    const txt = active.slides[state.reader.cutsceneSlide] || '';
    els.cutsceneSlidesBody.innerHTML =
      bannerHtml +
      `
      <div class="cutscene-slide">
        <span class="cutscene-slide-num">Slide ${state.reader.cutsceneSlide + 1} / ${total}</span>
        <p>${escapeHtml(txt)}</p>
      </div>`;
  }
}

function stepCutscene(delta) {
  if (!state.storyData?.cutscenes?.length) return;
  const active = state.storyData.cutscenes.find((c) => c.id === state.reader.cutsceneId) || state.storyData.cutscenes[0];
  state.reader.cutsceneSlide = Math.max(0, Math.min(active.slides.length - 1, state.reader.cutsceneSlide + delta));
  renderCutscenesView();
}

function setReaderView(view) {
  state.reader.view = view;
  document.querySelectorAll('.reader-subtab').forEach((btn) => {
    btn.classList.toggle('active', btn.dataset.readerView === view);
  });
  els.readerViewFactions.classList.toggle('hidden', view !== 'factions');
  els.readerViewLanders.classList.toggle('hidden', view !== 'landers');
  els.readerViewCutscenes.classList.toggle('hidden', view !== 'cutscenes');

  if (view === 'factions') {
    renderFactionList();
    renderFactionCommPane();
  } else if (view === 'landers') {
    renderLandersView();
  } else if (view === 'cutscenes') {
    renderCutscenesView();
  }
}

async function ensureStoryReaderReady() {
  if (!els.readerLoading) return;
  try {
    const data = await loadStoryData();
    els.readerLoading.classList.add('hidden');
    const totalBespoke = data.factions.reduce((acc, f) => acc + f.bespokeCount, 0);
    els.countFactions.textContent = String(data.factions.length);
    els.countLanders.textContent = String(data.landers.length);
    els.countCutscenes.textContent = String(data.cutscenes.length);
    els.readerSubtitle.textContent = `Live archive compiled from pale-door.uqm: ${data.factions.length} comm trees (${totalBespoke.toLocaleString()} bespoke lines), ${data.landers.length} planetary discovery logs, and ${data.cutscenes.length} cutscenes.`;
    setReaderView(state.reader.view);
  } catch (err) {
    els.readerLoading.classList.remove('hidden');
    els.readerLoading.textContent = `Could not load Story Reader archive: ${err.message}`;
  }
}

function activateTab(target) {
  document.querySelectorAll('.tab-btn').forEach((b) => {
    const active = b.dataset.tab === target;
    b.classList.toggle('active', active);
    b.setAttribute('aria-selected', String(active));
  });
  document.querySelectorAll('.tab-panel').forEach((p) => {
    p.classList.toggle('active', p.id === `tab-${target}`);
  });
  if (target === 'reader') {
    ensureStoryReaderReady();
  }
}

/* ==================== Events & Boot ==================== */
function setupEventHandlers() {
  document.querySelectorAll('.tab-btn').forEach((btn) => {
    btn.addEventListener('click', () => activateTab(btn.dataset.tab));
  });

  [
    els.optResolution, els.optScaler, els.optMeleeZoom,
    els.optKeepAspect, els.optScanlines, els.optAiVoices, els.optSubtitles,
    els.optSkipIntro, els.optNebulae, els.optOrbits,
    els.optSmartAp, els.optStereoSfx,
  ].filter(Boolean).forEach((el) => el.addEventListener('change', saveSettings));

  // Sync Story Explorer Mode between Hero strip and Display & Audio tab
  els.optStoryExplorerHero?.addEventListener('change', () => {
    syncExplorerUI(els.optStoryExplorerHero.checked);
    saveSettings();
  });
  els.optStoryExplorer?.addEventListener('change', () => {
    syncExplorerUI(els.optStoryExplorer.checked);
    saveSettings();
  });

  // Warp Guide drawer triggers
  els.btnWarpGuide?.addEventListener('click', openWarpDrawer);
  els.btnHeroWarpGuide?.addEventListener('click', openWarpDrawer);
  els.btnCloseWarp?.addEventListener('click', closeWarpDrawer);
  els.warpDrawer?.addEventListener('click', (e) => {
    if (e.target === els.warpDrawer) closeWarpDrawer();
  });

  // Story Reader shortcut buttons (topbar + hero)
  const openStoryReader = () => {
    activateTab('reader');
    els.commandDeck?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  };
  els.btnOpenReader?.addEventListener('click', openStoryReader);
  els.btnHeroReader?.addEventListener('click', openStoryReader);

  // Story Reader internal controls
  document.querySelectorAll('.reader-subtab').forEach((btn) => {
    btn.addEventListener('click', () => setReaderView(btn.dataset.readerView));
  });
  els.readerSearch?.addEventListener('input', () => {
    state.reader.search = els.readerSearch.value;
    state.reader.stepIndex = 0;
    renderFactionCommPane();
  });
  els.readerBespokeOnly?.addEventListener('change', () => {
    state.reader.bespokeOnly = els.readerBespokeOnly.checked;
    state.reader.stepIndex = 0;
    renderFactionCommPane();
  });
  els.readerSpeakerFilter?.addEventListener('change', () => {
    state.reader.speaker = els.readerSpeakerFilter.value;
    state.reader.stepIndex = 0;
    renderFactionCommPane();
  });
  els.btnReaderStepMode?.addEventListener('click', () => {
    state.reader.stepMode = !state.reader.stepMode;
    state.reader.stepIndex = 0;
    renderFactionCommPane();
  });
  els.btnStepPrev?.addEventListener('click', () => stepDialogue(-1));
  els.btnStepNext?.addEventListener('click', () => stepDialogue(1));

  els.readerLanderSearch?.addEventListener('input', () => {
    state.reader.landerSearch = els.readerLanderSearch.value;
    renderLandersView();
  });
  els.readerLanderCat?.addEventListener('change', () => {
    state.reader.landerCat = els.readerLanderCat.value;
    renderLandersView();
  });

  els.btnCutsceneAll?.addEventListener('click', () => {
    state.reader.cutsceneShowAll = !state.reader.cutsceneShowAll;
    renderCutscenesView();
  });
  els.btnCutscenePrev?.addEventListener('click', () => stepCutscene(-1));
  els.btnCutsceneNext?.addEventListener('click', () => stepCutscene(1));

  els.btnLaunchMain.addEventListener('click', () => launchGame('main'));
  els.btnLaunchLoad.addEventListener('click', () => launchGame('load'));
  els.btnLaunchMelee.addEventListener('click', () => launchGame('melee'));

  els.chapterPills?.querySelectorAll('.chapter-pill').forEach((btn) => {
    btn.addEventListener('click', () => {
      const chap = Number(btn.dataset.chapter) || 1;
      selectChapter(chap, true);
    });
  });

  els.btnResetAnchors?.addEventListener('click', () => {
    state.anchorsDone.clear();
    saveAnchors();
    renderAnchorsTracker();
  });

  els.btnAudio.addEventListener('click', () => {
    state.audioMuted = !state.audioMuted;
    els.btnAudio.textContent = state.audioMuted ? 'Sound: Off' : 'Sound: On';
    for (const ctx of trackedAudioContexts) {
      if (state.audioMuted) ctx.suspend().catch(() => {});
      else ctx.resume().catch(() => {});
    }
  });

  els.btnRenderMode.addEventListener('click', () => {
    state.smoothRender = !state.smoothRender;
    document.body.classList.toggle('mode-smooth', state.smoothRender);
    els.btnRenderMode.textContent = state.smoothRender ? 'Smooth' : 'Crisp Pixels';
  });

  els.btnTouch.addEventListener('click', () => {
    els.touchControls.classList.toggle('hidden');
  });

  els.btnConsole.addEventListener('click', () => {
    els.logDrawer.classList.toggle('hidden');
  });
  els.btnClearLog.addEventListener('click', () => {
    els.logOutput.textContent = '';
  });

  els.btnFullscreen.addEventListener('click', () => {
    if (!document.fullscreenElement) {
      els.stageViewport.requestFullscreen?.().catch(() => {});
    } else {
      document.exitFullscreen?.().catch(() => {});
    }
  });

  els.btnReboot.addEventListener('click', () => {
    window.location.reload();
  });

  els.btnControlsModal.addEventListener('click', () => {
    els.controlsModal.classList.remove('hidden');
  });
  els.btnCloseModal.addEventListener('click', () => {
    els.controlsModal.classList.add('hidden');
  });
  els.controlsModal.addEventListener('click', (e) => {
    if (e.target === els.controlsModal) els.controlsModal.classList.add('hidden');
  });

  function openAtlasDrawer() {
    if (!els.atlasModal || !els.atlasIframe) {
      window.open('/atlas.html', '_blank', 'noopener');
      return;
    }
    if (!els.atlasIframe.dataset.loaded) {
      els.atlasIframe.src = '/atlas.html?embedded=1';
      els.atlasIframe.dataset.loaded = '1';
    }
    els.atlasModal.classList.remove('hidden');
    window.__uqmNav?.pushNow?.();
  }

  function closeAtlasDrawer() {
    if (!els.atlasModal) return;
    els.atlasModal.classList.add('hidden');
    if (state.running) els.gameCanvas.focus();
  }

  els.btnStarAtlas?.addEventListener('click', openAtlasDrawer);
  els.atlasModal?.addEventListener('click', (e) => {
    if (e.target === els.atlasModal) closeAtlasDrawer();
  });
  window.__uqmAtlasDrawer = { open: openAtlasDrawer, close: closeAtlasDrawer };

  els.btnRefreshSaves.addEventListener('click', refreshSavesUI);
  els.btnExportSaves.addEventListener('click', exportSavesBackup);
  els.btnImportSaves.addEventListener('click', () => els.importSavesInput.click());
  els.importSavesInput.addEventListener('change', async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      await importSavesBackup(file);
      alert('Save backup imported successfully!');
    } catch (err) {
      alert(`Import failed: ${err.message}`);
    }
    e.target.value = '';
  });

  els.btnResetConfig.addEventListener('click', async () => {
    if (!confirm('Reset Pale Door display settings, Story Explorer mode, and uqm.cfg? Your savegames will NOT be deleted.')) return;
    localStorage.removeItem(SETTINGS_KEY);
    await deleteIdbfsFile(`${CONFIG_DIR}/uqm.cfg`);
    await deleteIdbfsFile(`${CONFIG_DIR}/cheats.cfg`);
    window.location.reload();
  });

  // Optional soundtrack .uqm import
  const handleExtraFiles = async (fileList) => {
    for (const file of fileList) {
      if (!file.name.toLowerCase().endsWith('.uqm') && !file.name.toLowerCase().endsWith('.zip')) continue;
      const data = new Uint8Array(await file.arrayBuffer());
      await putCachedPackage({
        filename: file.name,
        sizeBytes: data.byteLength,
        updatedAt: Date.now(),
        custom: true,
        data,
      });
      state.extraAddons.add(file.name);
    }
    saveExtraAddons();
    state.cachedPackages = await listCachedPackages();
    updateMetaUI();
  };

  els.customAddonInput.addEventListener('change', (e) => {
    if (e.target.files?.length) handleExtraFiles(e.target.files);
    e.target.value = '';
  });
  els.addonDropzone.addEventListener('dragover', (e) => {
    e.preventDefault();
  });
  els.addonDropzone.addEventListener('drop', (e) => {
    e.preventDefault();
    if (e.dataTransfer?.files?.length) handleExtraFiles(e.dataTransfer.files);
  });
}

function updateGamepadStatus() {
  const pads = navigator.getGamepads ? [...navigator.getGamepads()].filter(Boolean) : [];
  els.gamepadStatus.textContent =
    pads.length === 0
      ? 'No gamepad detected yet.'
      : pads.map((p, i) => `Pad ${i + 1}: ${p.id}`).join(' | ');
}
window.addEventListener('gamepadconnected', updateGamepadStatus);
window.addEventListener('gamepaddisconnected', updateGamepadStatus);

async function registerServiceWorker() {
  if (!('serviceWorker' in navigator)) return;
  try {
    const reg = await navigator.serviceWorker.register('/sw.js');
    if (reg.active || navigator.serviceWorker.controller) {
      state.swReady = true;
      updateMetaUI();
    }
    reg.addEventListener('updatefound', () => {
      const w = reg.installing;
      if (!w) return;
      w.addEventListener('statechange', () => {
        if (w.state === 'activated') {
          state.swReady = true;
          updateMetaUI();
        }
      });
    });
  } catch (err) {
    appendLog(`Service Worker registration skipped: ${err.message}`);
  }
}

/* ==================== Always-On Live Navigation & Star Atlas Sync (v0.22) ==================== */
function setupLiveNavBridge(mod) {
  const LIVE_NAV_KEY = 'uqm_pale_door_live_nav';
  const NAV_CHANNEL_NAME = 'uqm-pale-door-nav';
  let navChannel = null;
  try {
    navChannel = new BroadcastChannel(NAV_CHANNEL_NAME);
  } catch (_) {}

  function getNavState() {
    try {
      const raw = mod.ccall('pd12_get_nav_state_json', 'string', [], []);
      return JSON.parse(raw || '{"active":false}');
    } catch (_) {
      return { active: false };
    }
  }

  function pushNavSnapshot() {
    const data = getNavState();
    const payload = { type: 'nav-state', data };
    try {
      localStorage.setItem(LIVE_NAV_KEY, JSON.stringify({ ts: Date.now(), data }));
    } catch (_) {}
    if (navChannel) navChannel.postMessage(payload);
    if (els.atlasIframe && els.atlasIframe.contentWindow && !els.atlasModal?.classList.contains('hidden')) {
      try {
        els.atlasIframe.contentWindow.postMessage(payload, window.location.origin);
      } catch (_) {}
    }
    return data;
  }

  function handleAtlasMessage(msg) {
    if (!msg || typeof msg !== 'object') return;
    if (msg.type === 'request-nav-state') {
      pushNavSnapshot();
    } else if (msg.type === 'close-atlas-drawer') {
      window.__uqmAtlasDrawer?.close?.();
    } else if (msg.type === 'set-autopilot' && Number.isFinite(msg.x) && Number.isFinite(msg.y)) {
      const x = Math.round(msg.x);
      const y = Math.round(msg.y);
      try {
        mod.ccall('pd12_set_autopilot', 'number', ['number', 'number'], [x, y]);
        const ack = { type: 'nav-ack', message: `Autopilot locked in game: ${msg.name || `${(x / 10).toFixed(1)} : ${(y / 10).toFixed(1)}`}` };
        if (navChannel) navChannel.postMessage(ack);
        if (els.atlasIframe?.contentWindow) {
          els.atlasIframe.contentWindow.postMessage(ack, window.location.origin);
        }
        setTimeout(pushNavSnapshot, 120);
      } catch (_) {}
    } else if (msg.type === 'toggle-marker' && Number.isInteger(msg.starIdx)) {
      try {
        mod.ccall('pd12_toggle_star_marker', 'number', ['number'], [msg.starIdx]);
        setTimeout(pushNavSnapshot, 120);
      } catch (_) {}
    }
  }

  if (navChannel) {
    navChannel.onmessage = (ev) => handleAtlasMessage(ev.data);
  }
  window.addEventListener('message', (ev) => {
    if (ev.origin !== window.location.origin) return;
    handleAtlasMessage(ev.data);
  });

  if (state.navSyncTimer) clearInterval(state.navSyncTimer);
  state.navSyncTimer = setInterval(pushNavSnapshot, 420);

  window.__uqmNav = {
    getNavState,
    pushNow: pushNavSnapshot,
    setAutopilot: (x, y) => mod.ccall('pd12_set_autopilot', 'number', ['number', 'number'], [Math.round(x), Math.round(y)]),
    toggleMarker: (idx) => mod.ccall('pd12_toggle_star_marker', 'number', ['number'], [idx]),
    openAtlas: () => window.__uqmAtlasDrawer?.open?.(),
    closeAtlas: () => window.__uqmAtlasDrawer?.close?.(),
  };
}

/* ==================== Test-Only Automation Bridge (?autotest=1) ==================== */
function setupAutotestBridge(mod) {
  const MENU_KEYS = {
    UP: 5,
    DOWN: 6,
    LEFT: 7,
    RIGHT: 8,
    SELECT: 9,
    CANCEL: 10,
    SPECIAL: 11,
    HOME: 14,
    ZOOM_IN: 16,
    ZOOM_OUT: 17,
  };
  const TCMD = {
    PULSE_MENU: 1,
    DOCK_STARBASE: 2,
    ORBIT_WORLD: 3,
    CHOOSE_RESPONSE: 4,
    SET_RESOURCES: 5,
    SET_CARGO: 6,
    INSTALL_MODULE: 7,
    TOGGLE_DYNAMO: 8,
    WARP_STAR: 9,
    UNLOCK_ALL_TECH: 10,
    PLAY_INTERLUDE: 11,
    ENTER_PLOT_STAR: 12,
    SET_PD5_FLAG: 13,
    LANDER_ACTION: 14,
    START_SKIRMISH: 15,
    ADVANCE_SILENCE: 16,
    EQUIP_STEALTH_KIT: 17,
    EQUIP_EXOTIC_ARSENAL: 18,
    WARP_STATIC_STAR: 19,
    SET_ENDING: 20,
    START_HEART_FINALE: 21,
    WARP_WONDER_STAR: 22,
    SWAP_CHASSIS: 23,
    UNLOCK_CHASSIS: 24,
    ROTATE_MUSIC: 25,
    DUMP_ATLAS: 26,
    HAIL_PRECURSOR: 27,
    SET_PD8_FLAG: 28,
    STARMAP_ACTION: 29,
  };
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

  function getState() {
    try {
      const raw = mod.ccall('pd5_test_get_state_json', 'string', [], []);
      return JSON.parse(raw || '{}');
    } catch (err) {
      return { enabled: false, error: String(err) };
    }
  }

  async function waitFor(pred, timeoutMs = 15000, pollMs = 60) {
    const start = Date.now();
    while (Date.now() - start < timeoutMs) {
      const st = getState();
      if (pred(st)) return st;
      await sleep(pollMs);
    }
    throw new Error(`__uqmTest.waitFor timed out after ${timeoutMs}ms (last=${JSON.stringify(getState())})`);
  }

  async function exec(cmd, a1 = 0, a2 = 0, a3 = 0, strArg = '', timeoutMs = 8000) {
    const seq = mod.ccall(
      'pd5_test_exec',
      'number',
      ['number', 'number', 'number', 'number', 'string'],
      [cmd, a1, a2, a3, strArg || '']
    );
    if (seq < 0) throw new Error('Autotest bridge not enabled inside engine');
    return waitFor((st) => (st.cmdDone || 0) >= seq, timeoutMs, 35);
  }

  async function pulseMenu(keyName, count = 1, delayMs = 120) {
    const code = typeof keyName === 'number' ? keyName : MENU_KEYS[String(keyName).toUpperCase()];
    if (code === undefined) throw new Error(`Unknown menu key: ${keyName}`);
    let st = getState();
    for (let i = 0; i < count; i++) {
      st = await exec(TCMD.PULSE_MENU, code);
      if (delayMs > 0) await sleep(delayMs);
    }
    return st;
  }

  async function dumpGalaxyAtlas() {
    await exec(TCMD.DUMP_ATLAS, 0, 0, 0, '', 20000);
    const raw = mod.ccall('pd5_test_get_atlas_json', 'string', [], []);
    return JSON.parse(raw || '{}');
  }

  const api = {
    MENU_KEYS,
    TCMD,
    getState,
    waitFor,
    exec,
    pulseMenu,
    dockStarbase: () => exec(TCMD.DOCK_STARBASE),
    orbitWorld: (planetIdx, moonIdx = -1) => exec(TCMD.ORBIT_WORLD, planetIdx, moonIdx),
    chooseResponse: (match) =>
      typeof match === 'number'
        ? exec(TCMD.CHOOSE_RESPONSE, match, 0, 0, '')
        : exec(TCMD.CHOOSE_RESPONSE, -1, 0, 0, String(match)),
    setResources: (fuel = -1, ru = -1) => exec(TCMD.SET_RESOURCES, fuel, ru),
    setCargo: (elemIdx = -1, amount = 0) => exec(TCMD.SET_CARGO, elemIdx, amount),
    installModule: (slot, modType) => exec(TCMD.INSTALL_MODULE, slot, modType),
    toggleDynamo: () => exec(TCMD.TOGGLE_DYNAMO),
    unlockAllTech: () => exec(TCMD.UNLOCK_ALL_TECH),
    warpStar: (ux10, uy10, realm = 0) => exec(TCMD.WARP_STAR, ux10, uy10, realm),
    playInterlude: (num) => exec(TCMD.PLAY_INTERLUDE, num),
    enterPlotStar: (plotIdx) => exec(TCMD.ENTER_PLOT_STAR, plotIdx),
    setPd5Flag: (mask, val = 1) => exec(TCMD.SET_PD5_FLAG, mask, val),
    landerTakeoff: () => exec(TCMD.LANDER_ACTION, 1, 0),
    landerCollect: (scanType = 2) => exec(TCMD.LANDER_ACTION, 2, scanType),
    startSkirmish: (raceId = 17, cyborg = 1) => exec(TCMD.START_SKIRMISH, raceId, cyborg),
    advanceSilence: (delta = 1) => exec(TCMD.ADVANCE_SILENCE, delta),
    equipStealthKit: () => exec(TCMD.EQUIP_STEALTH_KIT),
    equipExoticArsenal: () => exec(TCMD.EQUIP_EXOTIC_ARSENAL),
    warpStaticStar: (slot = 0) => exec(TCMD.WARP_STATIC_STAR, slot),
    setEnding: (choice = 1) => exec(TCMD.SET_ENDING, choice),
    startHeartFinale: () => exec(TCMD.START_HEART_FINALE),
    warpDiamondStar: (slot = 0) => exec(TCMD.WARP_WONDER_STAR, 1, slot),
    warpBlackStar: (slot = 0) => exec(TCMD.WARP_WONDER_STAR, 2, slot),
    swapChassis: (id = 0, forceUnlock = 0) => exec(TCMD.SWAP_CHASSIS, id, forceUnlock),
    unlockChassis: (id = -1) => exec(TCMD.UNLOCK_CHASSIS, id),
    rotateMusic: () => exec(TCMD.ROTATE_MUSIC),
    hailPrecursor: () => exec(TCMD.HAIL_PRECURSOR),
    setPd8Flag: (mask, val = 1) => exec(TCMD.SET_PD8_FLAG, mask, val),
    starmapAction: (action, arg = 0) => exec(TCMD.STARMAP_ACTION, action, arg),
    dumpGalaxyAtlas,
  };
  window.__uqmTest = api;
  appendLog('Test-Only Mode (?autotest=1): window.__uqmTest ready.');

  // Render sleek Test Pilot Bar beneath canvas (only visible with ?autotest=1)
  if (!document.getElementById('pd5-autotest-bar')) {
    const bar = document.createElement('div');
    bar.id = 'pd5-autotest-bar';
    bar.style.cssText = [
      'margin:10px auto 0;max-width:960px;padding:10px 12px;border-radius:10px;',
      'background:rgba(12,16,32,0.92);border:1px solid rgba(139,92,246,0.45);',
      'font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12px;color:#e2e8f0;',
      'display:flex;flex-direction:column;gap:8px;',
    ].join('');
    bar.innerHTML = `
      <div style="display:flex;flex-wrap:wrap;align-items:center;gap:6px;">
        <strong style="color:#c4b5fd;margin-right:4px;">TEST PILOT (?autotest=1)</strong>
        <button data-act="dock" class="btn-ghost small">Dock Lantern</button>
        <button data-act="p0" class="btn-ghost small">Orbit Planet I</button>
        <button data-act="cargo" class="btn-ghost small">+40kt Cargo</button>
        <button data-act="tech" class="btn-ghost small">Unlock All 13 Krell Techs</button>
        <button data-act="stealth" class="btn-ghost small">Stealth Hull (Echo 1)</button>
        <button data-act="exotic" class="btn-ghost small">Exotic Arsenal</button>
        <button data-act="fuel" class="btn-ghost small">Refill Fuel &amp; 50k RU</button>
        <button data-act="music" class="btn-ghost small">Next Music Track</button>
        <button data-act="static" class="btn-ghost small">Warp [STATIC]</button>
      </div>
      <div style="display:flex;flex-wrap:wrap;align-items:center;gap:6px;">
        <span style="color:#67e8f9;font-weight:600;margin-right:2px;">Wonders, Taalo &amp; Precursor (v0.21):</span>
        <button data-act="taalo" class="btn-ghost small">Living Taalo (Eta Ephemeris)</button>
        <button data-act="precursor" class="btn-ghost small">Hail Last Precursor</button>
        <button data-act="diamond" class="btn-ghost small">Diamond World #0</button>
        <button data-act="black" class="btn-ghost small">Black World #0</button>
        <button data-act="hull-0" class="btn-ghost small">Vindicator-Class</button>
        <button data-act="hull-1" class="btn-ghost small">Wraith-Drifter</button>
        <button data-act="hull-2" class="btn-ghost small">Aegis Bastion</button>
        <button data-act="hull-3" class="btn-ghost small">Prism Sovereign</button>
        <button data-act="skirmish-stillness" class="btn-ghost small">Fight Void-Shard</button>
      </div>
      <div style="display:flex;flex-wrap:wrap;align-items:center;gap:6px;">
        <span style="color:#a78bfa;font-weight:600;margin-right:2px;">Interludes &amp; 4 Endings:</span>
        <button data-act="interlude-1" class="btn-ghost small">I</button>
        <button data-act="interlude-2" class="btn-ghost small">II</button>
        <button data-act="interlude-3" class="btn-ghost small">III</button>
        <button data-act="interlude-4" class="btn-ghost small">IV</button>
        <button data-act="interlude-5" class="btn-ghost small">V</button>
        <button data-act="ending-1" class="btn-ghost small">End: Laleel Seal</button>
        <button data-act="ending-2" class="btn-ghost small">End: Krag Bleed-Off</button>
        <button data-act="ending-3" class="btn-ghost small">End: Static Lullaby</button>
        <button data-act="ending-4" class="btn-ghost small" style="color:#fde68a;">End: Precursor Accord</button>
      </div>
      <div id="pd5-autotest-hud" style="color:#94a3b8;white-space:pre-wrap;line-height:1.35;">Waiting for engine state...</div>
    `;
    const wrap = els.gameCanvas?.closest('.viewport-wrap') || els.gameCanvas?.parentElement;
    if (wrap && wrap.parentElement) {
      wrap.parentElement.insertBefore(bar, wrap.nextSibling);
    }
    bar.addEventListener('click', async (ev) => {
      const btn = ev.target.closest('button[data-act]');
      if (!btn) return;
      const act = btn.dataset.act;
      try {
        if (act === 'dock') await api.dockStarbase();
        else if (act === 'p0') await api.orbitWorld(0, -1);
        else if (act === 'cargo') await api.setCargo(-1, 0);
        else if (act === 'tech') await api.unlockAllTech();
        else if (act === 'stealth') await api.equipStealthKit();
        else if (act === 'exotic') { await api.unlockAllTech(); await api.equipExoticArsenal(); }
        else if (act === 'music') await api.rotateMusic();
        else if (act === 'static') await api.warpStaticStar(0);
        else if (act === 'taalo') await api.enterPlotStar(25);
        else if (act === 'precursor') await api.hailPrecursor();
        else if (act === 'diamond') await api.warpDiamondStar(0);
        else if (act === 'black') await api.warpBlackStar(0);
        else if (act.startsWith('hull-')) {
          const cid = parseInt(act.slice('hull-'.length), 10);
          await api.swapChassis(cid, 1);
        } else if (act === 'skirmish-stillness') await api.startSkirmish(21, 0);
        else if (act.startsWith('interlude-')) {
          const num = parseInt(act.slice('interlude-'.length), 10);
          await api.playInterlude(num);
        } else if (act.startsWith('ending-')) {
          const choice = parseInt(act.slice('ending-'.length), 10);
          await api.setEnding(choice);
          await api.setPd5Flag(0, 99);
        } else if (act === 'fuel') {
          const st = api.getState();
          await api.setResources(st.fuelCap || 16000, 50000);
        }
      } catch (e) {
        appendLog(`[AUTOTEST] ${e.message}`, true);
      }
    });
    const hud = document.getElementById('pd5-autotest-hud');
    setInterval(() => {
      if (!state.running || !hud) return;
      const st = api.getState();
      if (!st.enabled) return;
      const fuelStr = `${((st.fuel || 0) / 100).toFixed(1)}/${((st.fuelCap || 0) / 100).toFixed(0)}`;
      const modes = [
        st.activeInterlude > 0 && `INTERLUDE-${st.activeInterlude}`,
        st.inBattle && 'BATTLE',
        st.inLander && 'LANDER',
        st.inEncounter && 'ENCOUNTER',
        st.inUnderSpace && 'UNDER-SPACE',
        st.inQuasiSpace && 'QUASISPACE',
        st.inHyperspace && 'HYPERSPACE',
        st.inStarbase && 'STARBASE',
        st.inComm && `COMM(${st.commRace})`,
        st.inCargo && 'CARGO',
        st.inStaticStar && '[STATIC]',
        st.inOrbit && `ORBIT(${st.planetTypeName || 'world'})`,
      ].filter(Boolean).join(' · ') || 'SOLAR-SYS';
      const stealthTag = st.isStealthHull ? 'STEALTH' : 'LOUD';
      hud.textContent =
        `[${modes}] Star: ${st.starName || '-'} (${(st.starX / 10).toFixed(1)}, ${(st.starY / 10).toFixed(1)}) | Date: ${st.hudDateStr || '-'} | ` +
        `Ship: ${st.shipName || 'Vindicator'} (${st.activeChassisName || 'Vindicator-Class'}, ${st.unlockedChassisCount || 1}/4) | Fuel: ${fuelStr} | RU: ${st.ru} | Cr: ${st.melnormeCredits || 0}\n` +
        `Mirror: ${st.mirrorClues || 0}/5${st.mirrorAllied ? ' [WINGMAN]' : ''} | Taalo: ${st.taaloMet ? (st.taaloUrquanHealed ? 'REUNITED' : 'STONE') : '-'} | Precursor: ${st.precursorMet ? 'ACCORD' : '-'} | EndMask: ${st.unlockedEndingsMask ?? '-'} | ` +
        `Tech: ${st.krellTechCount || 0}/13 | Echo: ${st.echoLevel || 0}/10 [${stealthTag}] | Banner: "${st.lastSISMessage || ''}"` +
        (st.responses?.length ? `\nResponses: ${st.responses.map((r, i) => `[${i}] ${r}`).join('  |  ')}` : '');
    }, 350);
  }
}

async function init() {
  if (!window.crossOriginIsolated) {
    els.isolationWarning.classList.remove('hidden');
  }

  loadSettings();
  loadExtraAddons();
  loadAnchors();
  setupEventHandlers();
  selectChapter(1, false);
  renderAnchorsTracker();
  setupTouchControls();
  startStarfield();
  updateGamepadStatus();

  try {
    const resp = await fetch('/addons.json');
    state.catalog = await resp.json();
    state.cachedPackages = await listCachedPackages();
    updateMetaUI();
    await refreshSavesUI();
    setStatus('ready', 'Ready to Launch');
  } catch (err) {
    appendLog(`Initialization failed: ${err.message}`, true);
    setStatus('error', 'Init Error');
  }

  registerServiceWorker();
}

init();
