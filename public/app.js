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
const LAST_VOYAGE_KEY = 'uqm_pale_door_last_voyage_v1';
const SAVE_META_KEY = 'uqm_pale_door_save_meta_v1';

const CHAPTER_PRESETS = {
  1: {
    label: 'Lantern Arrival',
    summary: 'Arrival at Lantern Prime · Scrambled Clock (AY 51725 sync), Vindicator-Class Flagship & 2 Arilou Skiffs',
    cta: 'Launch Expedition',
  },
  2: {
    label: 'The Siphon Conspiracy',
    summary: 'Starts at Korrak Furnace with Dead Relay Carrier Log — confront Krag & choose Peace vs Mercenary Path!',
    cta: 'Launch Chapter 2',
  },
  3: {
    label: 'Forging Portal Spawner #2 (Abyssal Siphon)',
    summary: 'Starts at Echo Vault with 3 Fatigue Black Boxes + Orz Phase Membrane — enter Faraday Chamber Zero!',
    cta: 'Launch Chapter 3',
  },
  4: {
    label: 'Shadow Spire & First Dive into Under-Space',
    summary: 'Starts at Alpha Plumbline with BOTH Portal Spawners (Pale Door Key + Abyssal Siphon) & Fused Core!',
    cta: 'Launch Chapter 4',
  },
  5: {
    label: 'Heart of Under-Space ("Below")',
    summary: 'Spawns DIRECTLY INSIDE UNDER-SPACE (500.0 : 482.0) — 1 Tether left before The True Threshold Heart!',
    cta: 'Dive Into Under-Space (Ch 5)',
  },
};

const ENDING_DEFS = [
  { id: 1, mask: 1, name: "Laleel's Seal", short: 'Seal' },
  { id: 2, mask: 2, name: "Krag's Bleed-Off", short: 'Bleed-Off' },
  { id: 3, mask: 4, name: "Static's Lullaby", short: 'Lullaby' },
  { id: 4, mask: 8, name: 'Precursor Accord', short: 'Accord' },
];

const state = {
  catalog: null,
  cachedPackages: new Map(),
  extraAddons: new Set(),
  selectedChapter: 1,
  lastNav: null,
  lastHudDigest: '',
  saveMeta: {},
  knownSaveMtimes: new Map(),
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
    trailsSearch: '',
    trailsFilter: 'all',
    gossipSearch: '',
    gossipFaction: 'all',
    rumorsSearch: '',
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
  btnVoyageCard: document.getElementById('btn-voyage-card'),
  btnHudVoyageCard: document.getElementById('btn-hud-voyage-card'),
  btnEpilogueVoyageCard: document.getElementById('btn-epilogue-voyage-card'),
  epilogueCardToast: document.getElementById('epilogue-card-toast'),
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

  hdStrip: document.getElementById('hd-strip'),
  hdModePill: document.getElementById('hd-mode-pill'),
  hdModeDesc: document.getElementById('hd-mode-desc'),
  optHdModeHero: document.getElementById('opt-hd-mode-hero'),
  optHdMode: document.getElementById('opt-hd-mode'),

  explorerStrip: document.getElementById('explorer-strip'),
  explorerPill: document.getElementById('explorer-pill'),
  optStoryExplorerHero: document.getElementById('opt-story-explorer-hero'),
  optStoryExplorer: document.getElementById('opt-story-explorer'),

  chapterPills: document.getElementById('chapter-pills'),
  chapterActiveSummary: document.getElementById('chapter-active-summary'),

  expeditionHud: document.getElementById('expedition-hud'),
  hudShipTitle: document.getElementById('hud-ship-title'),
  hudLiveBadge: document.getElementById('hud-live-badge'),
  hudShipSub: document.getElementById('hud-ship-sub'),
  hudEchoVal: document.getElementById('hud-echo-val'),
  hudEchoBar: document.getElementById('hud-echo-bar'),
  hudEchoNote: document.getElementById('hud-echo-note'),
  hudSilenceVal: document.getElementById('hud-silence-val'),
  hudSilenceBar: document.getElementById('hud-silence-bar'),
  hudSilenceNote: document.getElementById('hud-silence-note'),
  hudSilenceAlert: document.getElementById('hud-silence-alert'),
  hudChipRequiems: document.getElementById('hud-chip-requiems'),
  hudChipScars: document.getElementById('hud-chip-scars'),
  hudChipElders: document.getElementById('hud-chip-elders'),
  hudLeadsGrid: document.getElementById('hud-leads-grid'),
  hudEndingsCount: document.getElementById('hud-endings-count'),
  hudEndingsGrid: document.getElementById('hud-endings-grid'),

  voyageCardModal: document.getElementById('voyage-card-modal'),
  voyageCardCanvas: document.getElementById('voyage-card-canvas'),
  voyageCardStatus: document.getElementById('voyage-card-status'),
  btnCloseVoyageCard: document.getElementById('btn-close-voyage-card'),
  btnCopyVoyageSummary: document.getElementById('btn-copy-voyage-summary'),
  btnDownloadVoyagePng: document.getElementById('btn-download-voyage-png'),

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
  countTrails: document.getElementById('count-trails'),
  countGossip: document.getElementById('count-gossip'),
  countRumors: document.getElementById('count-rumors'),
  readerViewFactions: document.getElementById('reader-view-factions'),
  readerViewLanders: document.getElementById('reader-view-landers'),
  readerViewCutscenes: document.getElementById('reader-view-cutscenes'),
  readerViewTrails: document.getElementById('reader-view-trails'),
  readerViewGossip: document.getElementById('reader-view-gossip'),
  readerViewRumors: document.getElementById('reader-view-rumors'),
  readerTrailsSearch: document.getElementById('reader-trails-search'),
  readerTrailsFilter: document.getElementById('reader-trails-filter'),
  readerTrailsCount: document.getElementById('reader-trails-count'),
  readerTrailsGrid: document.getElementById('reader-trails-grid'),
  readerGossipSearch: document.getElementById('reader-gossip-search'),
  readerGossipFaction: document.getElementById('reader-gossip-faction'),
  readerGossipCount: document.getElementById('reader-gossip-count'),
  readerGossipGrid: document.getElementById('reader-gossip-grid'),
  readerRumorsSearch: document.getElementById('reader-rumors-search'),
  readerRumorsCount: document.getElementById('reader-rumors-count'),
  readerRumorsGrid: document.getElementById('reader-rumors-grid'),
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

const IDB_CHUNK_BYTES = 16 * 1024 * 1024; // 16 MB chunks stay well under Chromium's 128 MB IDB IPC limit
const IDB_CHUNK_SEP = '::chunk::';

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
          if (val && typeof val.filename === 'string' && !val.filename.includes(IDB_CHUNK_SEP)) {
            map.set(val.filename, {
              filename: val.filename,
              sizeBytes: val.sizeBytes || (val.data ? val.data.byteLength : 0),
              updatedAt: val.updatedAt || Date.now(),
              custom: Boolean(val.custom),
              chunked: Boolean(val.chunked),
              chunkCount: val.chunkCount || 0,
            });
          }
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

async function getIdbRecordRaw(db, key) {
  return new Promise((resolve, reject) => {
    const tx = db.transaction(CONTENT_STORE, 'readonly');
    const req = tx.objectStore(CONTENT_STORE).get(key);
    req.onsuccess = () => resolve(req.result || null);
    req.onerror = () => reject(req.error);
  });
}

async function putIdbRecordRaw(db, record) {
  return new Promise((resolve, reject) => {
    const tx = db.transaction(CONTENT_STORE, 'readwrite');
    tx.objectStore(CONTENT_STORE).put(record);
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(tx.error);
  });
}

async function getCachedPackageData(filename, onProgress = null) {
  const db = await openContentDb();
  try {
    const rec = await getIdbRecordRaw(db, filename);
    if (!rec) return null;
    if (!rec.chunked) {
      if (!rec.data) return null;
      const out = new Uint8Array(rec.data);
      if (onProgress) onProgress(out.byteLength, out.byteLength, true);
      return out;
    }
    const total = Number(rec.sizeBytes) || 0;
    const count = Number(rec.chunkCount) || 0;
    if (total <= 0 || count <= 0) return null;
    const out = new Uint8Array(total);
    let offset = 0;
    for (let i = 0; i < count; i++) {
      const ch = await getIdbRecordRaw(db, `${filename}${IDB_CHUNK_SEP}${i}`);
      if (!ch || !ch.data) return null; // Incomplete cache -> trigger clean re-download
      const view = new Uint8Array(ch.data);
      out.set(view, offset);
      offset += view.byteLength;
      if (onProgress) onProgress(offset, total, true);
    }
    return offset === total ? out : null;
  } finally {
    db.close();
  }
}

async function putCachedPackage(record) {
  const db = await openContentDb();
  try {
    const bytes = record.data instanceof Uint8Array ? record.data : new Uint8Array(record.data);
    if (bytes.byteLength <= IDB_CHUNK_BYTES * 2) {
      await putIdbRecordRaw(db, { ...record, sizeBytes: bytes.byteLength, chunked: false, data: bytes });
      return;
    }
    const chunkCount = Math.ceil(bytes.byteLength / IDB_CHUNK_BYTES);
    for (let i = 0; i < chunkCount; i++) {
      const start = i * IDB_CHUNK_BYTES;
      const end = Math.min(bytes.byteLength, start + IDB_CHUNK_BYTES);
      // Slice creates an independent compact buffer for each IPC write
      const slice = bytes.slice(start, end);
      await putIdbRecordRaw(db, {
        filename: `${record.filename}${IDB_CHUNK_SEP}${i}`,
        parent: record.filename,
        chunkIndex: i,
        data: slice,
      });
    }
    await putIdbRecordRaw(db, {
      filename: record.filename,
      packVersion: record.packVersion || 1,
      sizeBytes: bytes.byteLength,
      updatedAt: record.updatedAt || Date.now(),
      custom: Boolean(record.custom),
      chunked: true,
      chunkCount,
    });
  } finally {
    db.close();
  }
}

async function deleteCachedPackage(filename) {
  const db = await openContentDb();
  try {
    const rec = await getIdbRecordRaw(db, filename);
    const keysToDelete = [filename];
    if (rec && rec.chunked && rec.chunkCount > 0) {
      for (let i = 0; i < rec.chunkCount; i++) {
        keysToDelete.push(`${filename}${IDB_CHUNK_SEP}${i}`);
      }
    }
    await new Promise((resolve, reject) => {
      const tx = db.transaction(CONTENT_STORE, 'readwrite');
      const store = tx.objectStore(CONTENT_STORE);
      for (const k of keysToDelete) store.delete(k);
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
    hdMode: Boolean(els.optHdMode ? els.optHdMode.checked : els.optHdModeHero?.checked),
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

function syncHdModeUI(enabled) {
  const on = Boolean(enabled);
  if (els.optHdModeHero) els.optHdModeHero.checked = on;
  if (els.optHdMode) els.optHdMode.checked = on;
  if (els.hdStrip) els.hdStrip.classList.toggle('active', on);
  if (els.hdModePill) {
    const hasHdBase = state.catalog?.hdBasePack && state.cachedPackages.has(state.catalog.hdBasePack.filename);
    const hasPdHd = state.catalog?.paleDoorHdPack && state.cachedPackages.has(state.catalog.paleDoorHdPack.filename);
    if (on && hasHdBase && hasPdHd) {
      els.hdModePill.textContent = 'ON · CACHED';
    } else {
      els.hdModePill.textContent = on ? 'ON · 1280×960' : 'OFF';
    }
  }
  if (els.optResolution) {
    els.optResolution.disabled = on;
  }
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
  const urlHd = new URLSearchParams(window.location.search).get('hd');
  try {
    const raw = localStorage.getItem(SETTINGS_KEY);
    if (!raw) {
      syncHdModeUI(urlHd === '1');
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
    syncHdModeUI(urlHd === '1' ? true : urlHd === '0' ? false : Boolean(s.hdMode));
    syncExplorerUI(Boolean(s.storyExplorer));
  } catch {
    syncHdModeUI(urlHd === '1');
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
  if (record && (record.packVersion || 1) === expectedVersion) {
    if (record.chunked) {
      const assembled = await getCachedPackageData(pkg.filename, onProgress);
      if (assembled) return assembled;
    } else if (record.data) {
      if (onProgress) onProgress(record.data.byteLength, record.data.byteLength, true);
      return new Uint8Array(record.data);
    }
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

  try {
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
  } catch (cacheErr) {
    appendLog(`Cache skipped for ${pkg.filename} (continuing in RAM): ${cacheErr?.message || cacheErr}`);
  }
  return data;
}

/* ==================== UI Refreshers ==================== */
function updateMetaUI() {
  const hasBase = state.catalog && state.cachedPackages.has(state.catalog.baseContent.filename);
  const hasPaleDoor = state.catalog && state.cachedPackages.has(state.catalog.paleDoorPack.filename);
  const hasHdBase = state.catalog?.hdBasePack && state.cachedPackages.has(state.catalog.hdBasePack.filename);
  const hasPdHd = state.catalog?.paleDoorHdPack && state.cachedPackages.has(state.catalog.paleDoorHdPack.filename);

  if (hasBase && hasPaleDoor) {
    els.metaPackStatus.textContent = hasHdBase && hasPdHd ? 'SD + HD Cached' : 'Cached Locally';
  } else if (hasPaleDoor) {
    els.metaPackStatus.textContent = 'Ready (26 MB first boot)';
  } else {
    els.metaPackStatus.textContent = 'Ready (28 MB first boot)';
  }

  if (els.hdModeDesc && hasHdBase && hasPdHd) {
    els.hdModeDesc.textContent = 'HD packs cached locally in browser IndexedDB — launches immediately in crisp 1280×960 4× HD (fonts, ships, animated captains, portraits & 1280×800 cutscenes).';
  }
  syncHdModeUI(Boolean(els.optHdMode?.checked || els.optHdModeHero?.checked));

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

function loadSaveMeta() {
  try {
    const parsed = JSON.parse(localStorage.getItem(SAVE_META_KEY) || '{}');
    state.saveMeta = parsed && typeof parsed === 'object' ? parsed : {};
  } catch {
    state.saveMeta = {};
  }
}

function saveSaveMeta() {
  try {
    localStorage.setItem(SAVE_META_KEY, JSON.stringify(state.saveMeta));
  } catch {
    // Ignore storage errors
  }
}

function snapshotSaveMetaFromNav(nav) {
  if (!nav || !nav.active) return null;
  const starOrRealm = nav.curStarName || (nav.realm ? nav.realm.toUpperCase() : 'HyperSpace');
  return {
    shipName: nav.shipName || 'Vindicator',
    chassisName: nav.chassisName || 'Vindicator-Class',
    hudDateStr: nav.hudDateStr || 'AY51725',
    location: starOrRealm,
    silenceCount: Number(nav.silenceCount) || 0,
    silenceTier: Number(nav.silenceTier) || 0,
    echoLevel: Number(nav.echoLevel) || 0,
    requiemsRecorded: Number(nav.requiemsRecorded) || 0,
    requiemsDelivered: Number(nav.requiemsDelivered) || 0,
    ru: Number(nav.ru) || 0,
    capturedAt: Date.now(),
  };
}

function recordSaveSlotMeta(path, navOverride = null) {
  const nav = navOverride || (window.__uqmNav?.getNavState?.()) || state.lastNav;
  const snap = snapshotSaveMetaFromNav(nav);
  if (!snap || !path) return null;
  const norm = path.startsWith(CONFIG_DIR) ? path : `${CONFIG_DIR}/${path.replace(/^\/+/, '')}`;
  state.saveMeta[norm] = snap;
  saveSaveMeta();
  return snap;
}

async function captureUpdatedSaveMetadata() {
  try {
    const files = await listIdbfsFiles();
    const saveFiles = files.filter((f) => f.path.includes('/save/') && !f.path.endsWith('/save'));
    const nav = (window.__uqmNav?.getNavState?.()) || state.lastNav;
    let changed = false;
    for (const f of saveFiles) {
      const stamp = `${f.timestamp}:${f.size}`;
      const prev = state.knownSaveMtimes.get(f.path);
      if (prev !== stamp) {
        state.knownSaveMtimes.set(f.path, stamp);
        if (nav && nav.active) {
          const snap = snapshotSaveMetaFromNav(nav);
          if (snap) {
            state.saveMeta[f.path] = snap;
            changed = true;
          }
        }
      }
    }
    if (changed) saveSaveMeta();
  } catch {
    // Best-effort rich metadata capture
  }
}

async function refreshSavesUI() {
  try {
    const files = await listIdbfsFiles();
    const saveFiles = files.filter((f) => f.path.includes('/save/') && !f.path.endsWith('/save'));
    els.metaSavesCount.textContent = `${saveFiles.length} ${saveFiles.length === 1 ? 'slot' : 'slots'}`;
    for (const f of saveFiles) {
      if (!state.knownSaveMtimes.has(f.path)) {
        state.knownSaveMtimes.set(f.path, `${f.timestamp}:${f.size}`);
      }
    }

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
      const meta = state.saveMeta[f.path] || state.saveMeta[shortName] || null;
      const metaHtml = meta
        ? `<div class="save-slot-meta">
             <span class="save-meta-badge">${escapeHtml(meta.shipName)} · ${escapeHtml(meta.hudDateStr)}</span>
             <span class="save-meta-badge muted">${escapeHtml(meta.location)}</span>
             <span class="save-meta-badge amber">Silence ${meta.silenceCount}/12 · Echo ${meta.echoLevel}/10</span>
             <span class="save-meta-badge muted">${Number(meta.ru || 0).toLocaleString()} RU</span>
           </div>`
        : '';
      tr.innerHTML = `
        <td><code>${escapeHtml(shortName)}</code>${metaHtml}</td>
        <td>${formatBytes(f.size)}</td>
        <td>${escapeHtml(dateStr)}</td>
        <td><button class="btn-danger small">Delete</button></td>
      `;
      tr.querySelector('button').onclick = async () => {
        if (!confirm(`Delete save file ${shortName}?`)) return;
        await deleteIdbfsFile(f.path);
        delete state.saveMeta[f.path];
        saveSaveMeta();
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
  const res = s.hdMode ? '1280x960' : s.resolution;
  const scaler = s.hdMode ? 'none' : s.scaler;
  const args = [
    '--contentdir', CONTENT_DIR,
    '--configdir', CONFIG_DIR,
    '--sound', 'openal',
    '--windowed',
    '--res', res,
    '--scale', scaler,
    '--meleezoom', s.meleezoom,
    '--extended',
    '--seedtype', '3',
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
  if (settings.hdMode) {
    blowup = 0; // Native CanvasWidth=1280, CanvasHeight=960 (320<<2 x 240<<2)
  } else if (settings.resolution === '320x240') blowup = 0;
  else if (settings.resolution === '640x480') blowup = 1;
  else if (settings.resolution === '960x720') blowup = 2;

  // UQM loads uqm.cfg with LoadResourceIndex(configDir, "uqm.cfg", "config."),
  // so keys inside uqm.cfg MUST be unprefixed (e.g. resolutionfactor, loresBlowupScale).
  const overrides = new Map([
    ['resolutionfactor', `INT32:${settings.hdMode ? 2 : 0}`],
    ['loresBlowupScale', `INT32:${blowup}`],
    ['audiodriver', 'STRING:openal'],
    ['fullscreen', 'INT32:0'],
    ['speech', `BOOLEAN:${settings.aiVoices ? 'true' : 'false'}`],
    ['speechvol', 'INT32:100'],
    ['subtitles', `BOOLEAN:${settings.subtitles ? 'true' : 'false'}`],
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

  // MegaMod reads seedType / customSeed from megamod.cfg (prefixed mm. on load)
  const mmPath = `${CONFIG_DIR}/megamod.cfg`;
  let mmLines = [];
  try {
    if (FS.analyzePath(mmPath).exists) {
      mmLines = FS.readFile(mmPath, { encoding: 'utf8' }).split(/\r?\n/).filter((l) => l.trim().length > 0);
    }
  } catch {
    mmLines = [];
  }
  const mmOverrides = new Map([
    ['seedType', 'INT32:3'],
    ['customSeed', 'INT32:215908'],
  ]);
  const mmSeen = new Set();
  const mmUpdated = mmLines.map((line) => {
    const eq = line.indexOf('=');
    if (eq === -1) return line;
    const key = line.slice(0, eq).trim();
    if (mmOverrides.has(key)) {
      mmSeen.add(key);
      return `${key} = ${mmOverrides.get(key)}`;
    }
    return line;
  });
  for (const [k, v] of mmOverrides.entries()) {
    if (!mmSeen.has(k)) mmUpdated.push(`${k} = ${v}`);
  }
  FS.writeFile(mmPath, mmUpdated.join('\n') + '\n');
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
const WASM_BUILD_TAG = 'v73';

function loadEmscriptenScript() {
  return new Promise((resolve, reject) => {
    if (typeof window.createUqmModule === 'function') {
      resolve(window.createUqmModule);
      return;
    }
    const script = document.createElement('script');
    script.src = `/wasm/UrQuanMasters.js?v=${WASM_BUILD_TAG}`;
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
    FS.syncfs(false, async (err) => {
      state.syncInFlight = false;
      if (err) {
        appendLog(`IndexedDB sync error: ${err}`, true);
        setStatus('error', 'Save sync failed');
      } else {
        setStatus('running', 'Saved to Browser');
        await captureUpdatedSaveMetadata();
        await refreshSavesUI();
        setTimeout(() => {
          if (state.running) {
            const s = getSettingsFromUI();
            const label = s.hdMode
              ? (s.storyExplorer ? 'HD Story Explorer Active' : 'Pale Door HD (1280×960)')
              : (s.storyExplorer ? 'Story Explorer Active' : 'Pale Door Active');
            setStatus('running', label);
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
    let baseData = await ensurePackageInCache(basePkg, (loaded, total, fromCache) => {
      const pct = total > 0 ? 6 + Math.round((loaded / total) * 20) : 16;
      showLoading(
        fromCache ? 'Loading Cached Base Archive' : 'Downloading Base Archive (First Boot)',
        `${basePkg.filename} — ${formatBytes(loaded)} / ${formatBytes(total)}`,
        pct
      );
    });

    const palePkg = state.catalog.paleDoorPack;
    let paleData = await ensurePackageInCache(palePkg, (loaded, total, fromCache) => {
      const pct = total > 0 ? 26 + Math.round((loaded / total) * 14) : 33;
      showLoading(
        fromCache ? 'Loading Pale Door Story Pack' : 'Downloading Beyond the Pale Door Pack',
        `${palePkg.filename} — ${formatBytes(loaded)} / ${formatBytes(total)}`,
        pct
      );
    });

    let hdBasePkg = null;
    let hdBaseData = null;
    let pdHdPkg = null;
    let pdHdData = null;
    if (preSettings.hdMode && state.catalog.hdBasePack && state.catalog.paleDoorHdPack) {
      hdBasePkg = state.catalog.hdBasePack;
      hdBaseData = await ensurePackageInCache(hdBasePkg, (loaded, total, fromCache) => {
        const pct = total > 0 ? 40 + Math.round((loaded / total) * 22) : 50;
        showLoading(
          fromCache ? 'Loading Cached MegaMod HD Pack' : 'Downloading MegaMod 0.8.5 HD Pack (Cached Once)',
          `${hdBasePkg.filename} — ${formatBytes(loaded)} / ${formatBytes(total)}`,
          pct
        );
      });

      pdHdPkg = state.catalog.paleDoorHdPack;
      pdHdData = await ensurePackageInCache(pdHdPkg, (loaded, total, fromCache) => {
        const pct = total > 0 ? 62 + Math.round((loaded / total) * 10) : 67;
        showLoading(
          fromCache ? 'Loading Cached Pale Door 4× HD Art' : 'Downloading Pale Door 4× HD Pack (Cached Once)',
          `${pdHdPkg.filename} — ${formatBytes(loaded)} / ${formatBytes(total)}`,
          pct
        );
      });
    }

    let voicesPkg = null;
    let voicesData = null;
    if (preSettings.aiVoices && state.catalog.paleDoorVoicesPack) {
      voicesPkg = state.catalog.paleDoorVoicesPack;
      voicesData = await ensurePackageInCache(voicesPkg, (loaded, total, fromCache) => {
        const pct = total > 0 ? 72 + Math.round((loaded / total) * 10) : 77;
        showLoading(
          fromCache ? 'Loading 19-Race Neural AI Voices' : 'Downloading 19-Race Neural AI Voice Pack',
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

    showLoading('Compiling WebAssembly Engine', 'Booting Pale Door WASM runtime...', 84);
    const createUqmModule = await loadEmscriptenScript();

    const moduleInstance = await createUqmModule({
      canvas: els.gameCanvas,
      locateFile: (filename) => `/wasm/${filename}?v=${WASM_BUILD_TAG}`,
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

    showLoading(
      'Mounting Virtual Filesystem',
      preSettings.hdMode
        ? 'Activating MegaMod HD (1280×960), Pale Door 4× Art, AI Voices & IndexedDB saves...'
        : 'Activating Pale Drift overrides, AI Voices & IndexedDB saves...',
      91
    );

    FS.mkdirTree(`${CONTENT_DIR}/packages`);
    FS.mkdirTree(`${CONTENT_DIR}/addons`);
    FS.writeFile(`${CONTENT_DIR}/version`, '0.8.5\n');
    FS.writeFile(`${CONTENT_DIR}/packages/${basePkg.filename}`, baseData);
    baseData = null;
    FS.writeFile(`${CONTENT_DIR}/addons/${palePkg.filename}`, paleData);
    paleData = null;
    if (hdBasePkg && hdBaseData) {
      FS.writeFile(`${CONTENT_DIR}/addons/${hdBasePkg.filename}`, hdBaseData);
      hdBaseData = null;
    }
    if (pdHdPkg && pdHdData) {
      FS.writeFile(`${CONTENT_DIR}/addons/${pdHdPkg.filename}`, pdHdData);
      pdHdData = null;
    }
    if (voicesPkg && voicesData) {
      FS.writeFile(`${CONTENT_DIR}/addons/${voicesPkg.filename}`, voicesData);
      voicesData = null;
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
    if (settings.hdMode) {
      appendLog('MegaMod HD Mode ENABLED: 1280×960 native canvas (mm-hd + pale-door-hd 4× graphics).');
    }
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
    setStatus(
      'running',
      settings.hdMode
        ? (settings.storyExplorer ? 'HD Story Explorer Active' : 'Pale Door HD (1280×960)')
        : (settings.storyExplorer ? 'Story Explorer Active' : 'Pale Door Active')
    );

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
    saveMetadata: state.saveMeta,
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
  if (parsed.saveMetadata && typeof parsed.saveMetadata === 'object') {
    state.saveMeta = { ...state.saveMeta, ...parsed.saveMetadata };
    saveSaveMeta();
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

/* ==================== v0.23 Live Expedition HUD & Shareable Voyage Card ==================== */
function loadLastVoyage() {
  try {
    const raw = JSON.parse(localStorage.getItem(LAST_VOYAGE_KEY) || 'null');
    if (raw && typeof raw === 'object') {
      state.lastNav = raw;
    }
  } catch {
    state.lastNav = null;
  }
}

function persistLastVoyage(nav) {
  if (!nav || !nav.active) return;
  state.lastNav = nav;
  try {
    localStorage.setItem(LAST_VOYAGE_KEY, JSON.stringify(nav));
  } catch {
    // Ignore storage quota errors
  }
  if (typeof evaluateMilestonesFromNav === 'function') {
    evaluateMilestonesFromNav(nav);
  }
}

function getEffectiveVoyageNav() {
  if (state.lastNav && state.lastNav.active) {
    return { nav: state.lastNav, source: state.running ? 'live' : 'cached' };
  }
  return {
    nav: {
      active: false,
      shipName: 'Vindicator',
      chassisName: 'Vindicator-Class',
      hudDateStr: 'AY51725.001',
      curStarName: 'Lantern Prime',
      realm: 'system',
      shipX: 1752,
      shipY: 1450,
      ru: 0,
      echoLevel: 1,
      silenceCount: 0,
      silenceTier: 0,
      riftStrain: 0,
      requiemsRecorded: 0,
      requiemsDelivered: 0,
      strippedStars: 0,
      chorusResonance: false,
      eldersChoice: 0,
      mirrorClues: 0,
      mirrorAllied: false,
      taaloMet: false,
      taaloUrquanHealed: false,
      precursorMet: false,
      laleelRelicShown: false,
      jammerDecoded: false,
      unlockedEndingsMask: 0,
      endingChoice: 0,
      tethersBroken: 0,
      alliesCount: 0,
      wondersFound: 0,
      krellTechCount: 0,
      unlockedChassisCount: 1,
      activeInterlude: 0,
      lastSilenceAlert: '',
    },
    source: 'standby',
  };
}

function describeEchoProfile(echo, chorusResonance) {
  const e = Number(echo) || 0;
  let base;
  if (e <= 1) base = 'Ghost Stealth — 1 Dark Star per 16 QS Jumps';
  else if (e <= 3) base = 'Low Echo — 1 Dark Star per 8 QS Jumps';
  else if (e <= 5) base = 'Balanced Echo — 1 Dark Star per 4 QS Jumps';
  else base = 'Loud Echo — 1 Dark Star per 2 QS Jumps!';
  return chorusResonance ? `${base} (Chorus -1)` : base;
}

function describeSilenceTier(tier, strain) {
  const t = Number(tier) || 0;
  const s = Number(strain) || 0;
  const labels = ['Tier 0 Quiet', 'Tier 1 Rising', 'Tier 2 Dimming', 'Tier 3 Critical'];
  return `${labels[Math.min(3, Math.max(0, t))]} · Rift Strain ${s}/8`;
}

function describeEldersOutcome(code) {
  if (code === 1) return { label: 'Veshari Elders: Songs Preserved', cls: 'good' };
  if (code === 2) return { label: 'Veshari Elders: Quiet Hush', cls: 'gold' };
  return { label: 'Veshari Elders: Unmet', cls: '' };
}

function describeEndingName(choiceId) {
  const def = ENDING_DEFS.find((d) => d.id === Number(choiceId));
  return def ? def.name : 'Expedition In Progress';
}

function renderExpeditionHud(navOverride = null, force = false) {
  if (!els.expeditionHud) return;
  const eff = navOverride ? { nav: navOverride, source: state.running && navOverride.active ? 'live' : 'cached' } : getEffectiveVoyageNav();
  const n = eff.nav;
  const digest = JSON.stringify([
    eff.source,
    n.shipName,
    n.chassisName,
    n.hudDateStr,
    n.curStarName,
    n.realm,
    n.ru,
    n.echoLevel,
    n.silenceCount,
    n.silenceTier,
    n.riftStrain,
    n.requiemsRecorded,
    n.requiemsDelivered,
    n.strippedStars,
    n.chorusResonance,
    n.starRelit,
    n.penitentSnuck,
    n.mycelidFreed,
    n.mycelidFreedMethod,
    n.eldersChoice,
    n.mirrorClues,
    n.mirrorCluesMask,
    n.mirrorAllied,
    n.taaloMet,
    n.taaloUrquanHealed,
    n.precursorMet,
    n.jammerDecoded,
    n.laleelRelicShown,
    n.wondersFound,
    n.unlockedEndingsMask,
    n.endingChoice,
    n.lastSilenceAlert,
    n.lastStillnessVoice,
    n.requiemWorlds,
  ]);
  if (!force && digest === state.lastHudDigest) return;
  state.lastHudDigest = digest;

  const loc = n.curStarName || (n.realm ? n.realm.toUpperCase() : 'HyperSpace');
  if (els.hudShipTitle) {
    els.hudShipTitle.textContent = `${n.shipName || 'Vindicator'} · ${n.chassisName || 'Vindicator-Class'}`;
  }
  if (els.hudLiveBadge) {
    els.hudLiveBadge.textContent = eff.source === 'live' ? 'LIVE' : eff.source === 'cached' ? 'LAST VOYAGE' : 'STANDBY';
    els.hudLiveBadge.className = `exp-live-badge ${eff.source === 'live' ? 'live' : eff.source === 'cached' ? 'cached' : ''}`;
  }
  if (els.hudShipSub) {
    els.hudShipSub.textContent =
      eff.source === 'standby'
        ? 'Launch a campaign to stream live Echo, Moral Clock & Investigation leads.'
        : `${n.hudDateStr || 'AY51725'} · ${loc} · ${Number(n.ru || 0).toLocaleString()} RU · Allies ${n.alliesCount || 0}/7`;
  }

  const echo = Math.max(0, Math.min(10, Number(n.echoLevel) || 0));
  const silence = Math.max(0, Math.min(12, Number(n.silenceCount) || 0));
  if (els.hudEchoVal) els.hudEchoVal.textContent = `${echo} / 10`;
  if (els.hudEchoBar) els.hudEchoBar.style.width = `${Math.round((echo / 10) * 100)}%`;
  if (els.hudEchoNote) els.hudEchoNote.textContent = describeEchoProfile(echo, Boolean(n.chorusResonance));

  if (els.hudSilenceVal) els.hudSilenceVal.textContent = `${silence} / 12 Dark`;
  if (els.hudSilenceBar) els.hudSilenceBar.style.width = `${Math.round((silence / 12) * 100)}%`;
  if (els.hudSilenceNote) els.hudSilenceNote.textContent = describeSilenceTier(n.silenceTier, n.riftStrain);

  if (els.hudSilenceAlert) {
    if (n.lastStillnessVoice) {
      els.hudSilenceAlert.textContent = `✦ STILLNESS: "${n.lastStillnessVoice}"`;
      els.hudSilenceAlert.classList.remove('hidden');
    } else if (n.lastSilenceAlert) {
      els.hudSilenceAlert.textContent = `⚠ ${n.lastSilenceAlert}`;
      els.hudSilenceAlert.classList.remove('hidden');
    } else {
      els.hudSilenceAlert.classList.add('hidden');
    }
  }

  if (els.hudChipRequiems) {
    const rec = Number(n.requiemsRecorded) || 0;
    const deliv = Number(n.requiemsDelivered) || 0;
    const relitTag = n.starRelit ? ' · Star Relit!' : '';
    const worldsTag = n.requiemWorlds ? ` (${n.requiemWorlds})` : '';
    els.hudChipRequiems.textContent = n.chorusResonance
      ? `Requiems: ${rec} rec · ${deliv} deliv · Chorus -1${relitTag}${worldsTag}`
      : `Requiems: ${rec} rec · ${deliv} deliv${worldsTag}`;
    els.hudChipRequiems.className = `exp-chip ${n.chorusResonance || deliv > 0 ? 'good' : ''}`;
  }
  if (els.hudChipScars) {
    const scars = Number(n.strippedStars) || 0;
    els.hudChipScars.textContent = scars > 0 ? `Strip-Mine Scars: ${scars} (+${Math.min(3, scars)} Echo)` : 'Strip-Mine Scars: 0';
    els.hudChipScars.className = `exp-chip ${scars > 0 ? 'warn' : ''}`;
  }
  if (els.hudChipElders) {
    const eld = describeEldersOutcome(Number(n.eldersChoice) || 0);
    els.hudChipElders.textContent = eld.label;
    els.hudChipElders.className = `exp-chip ${eld.cls}`;
  }

  if (els.hudLeadsGrid) {
    const accordReady = Boolean(n.precursorMet) && Boolean(n.taaloUrquanHealed) && Boolean(n.mirrorAllied) && silence <= 6;
    const leads = [
      { label: n.mycelidFreed ? 'Cunning Freed ✓ (-1 Echo)' : 'Cunning: Hushed (Mycelids)', done: Boolean(n.mycelidFreed) },
      { label: `Mirror Clues ${n.mirrorClues || 0}/5 (StarMap F)`, done: (n.mirrorClues || 0) >= 3 || Boolean(n.mirrorAllied) },
      { label: n.mirrorAllied ? 'Mirror Wingman ✓' : 'Mirror Wingman', done: Boolean(n.mirrorAllied) },
      { label: n.taaloMet ? 'Living Taalo ✓' : 'Living Taalo', done: Boolean(n.taaloMet) },
      { label: n.taaloUrquanHealed ? 'Taalo–Ur-Quan Healed ✓' : (n.penitentSnuck ? 'Cordon Snuck ✓' : 'Taalo–Ur-Quan'), done: Boolean(n.taaloUrquanHealed) || Boolean(n.penitentSnuck) },
      { label: n.precursorMet ? 'Archon Vael-Orr ✓' : 'Last Precursor', done: Boolean(n.precursorMet) },
      { label: n.jammerDecoded ? 'Jammer Decoded ✓' : 'Static Jammer', done: Boolean(n.jammerDecoded) },
      { label: n.laleelRelicShown ? 'Laleel Signet ✓' : 'Laleel Signet', done: Boolean(n.laleelRelicShown) },
      { label: `Accord: Precursor${n.precursorMet ? '✓' : '✗'} Taalo${n.taaloUrquanHealed ? '✓' : '✗'} Mirror${n.mirrorAllied ? '✓' : '✗'} · Dark ${silence}/6`, done: accordReady },
    ];
    els.hudLeadsGrid.innerHTML = leads
      .map((l) => `<span class="exp-lead-pill ${l.done ? 'done' : ''}">${escapeHtml(l.label)}</span>`)
      .join('');
  }

  const mask = Number(n.unlockedEndingsMask) || 0;
  const chosen = Number(n.endingChoice) || 0;
  const unlockedCount = ENDING_DEFS.filter((d) => (mask & d.mask) !== 0).length;
  if (els.hudEndingsCount) {
    els.hudEndingsCount.textContent = `(${unlockedCount} / 4)`;
  }
  if (els.hudEndingsGrid) {
    els.hudEndingsGrid.innerHTML = ENDING_DEFS.map((d) => {
      const unlocked = (mask & d.mask) !== 0;
      const isChosen = chosen === d.id;
      const badge = isChosen ? 'CHOSEN' : unlocked ? 'READY' : 'LOCKED';
      return `<div class="exp-ending-pill ${unlocked ? 'unlocked' : ''} ${isChosen ? 'chosen' : ''}">
        <span>${escapeHtml(d.name)}</span>
        <span style="font-family:var(--font-mono);font-size:0.64rem;opacity:0.85;">${badge}</span>
      </div>`;
    }).join('');
  }
}

function buildVoyageTextSummary(navOverride = null) {
  const { nav: n } = navOverride ? { nav: navOverride } : getEffectiveVoyageNav();
  const mask = Number(n.unlockedEndingsMask) || 0;
  const unlockedCount = ENDING_DEFS.filter((d) => (mask & d.mask) !== 0).length;
  const spared = Math.max(0, 12 - (Number(n.silenceCount) || 0));
  const eld = describeEldersOutcome(Number(n.eldersChoice) || 0).label;
  return [
    `UQM: Beyond the Pale Door (v0.35 · Seed 215908) — Voyage Ledger`,
    `Flagship: ${n.shipName || 'Vindicator'} (${n.chassisName || 'Vindicator-Class'}) · Date: ${n.hudDateStr || 'AY51725'}`,
    `Outcome: ${describeEndingName(n.endingChoice)} (${unlockedCount}/4 Endings Unlocked)`,
    `Moral Clock: ${spared}/12 Stars Spared (Silence Tier ${n.silenceTier || 0}) · Hull Echo: ${n.echoLevel || 0}/10${n.mycelidFreed ? ' [Cunning Freed -1]' : ''}${n.chorusResonance ? ' [Chorus Resonance -1]' : ''}`,
    `Cunning (Mycelids): ${n.mycelidFreed ? 'Freed from Stillness!' : 'Hushed'} · Requiems: ${n.requiemsRecorded || 0} rec / ${n.requiemsDelivered || 0} deliv${n.requiemWorlds ? ` (${n.requiemWorlds})` : ''} · ${eld}`,
    `Fleet & Lore: Mirror ${n.mirrorAllied ? 'Wingman Allied' : `${n.mirrorClues || 0}/5 clues`} · Taalo ${n.taaloUrquanHealed ? 'Reunited' : n.taaloMet ? 'Discovered' : 'Unmet'} · Precursor ${n.precursorMet ? 'Met' : 'Unmet'} · Allies ${n.alliesCount || 0}/7 · Wonders ${n.wondersFound || 0}/26`,
    `Play free in-browser: https://uqm-web-new.web.app`,
  ].join('\n');
}

function renderVoyageCardCanvas(navOverride = null) {
  const canvas = els.voyageCardCanvas;
  if (!canvas) return null;
  const { nav: n, source } = navOverride
    ? { nav: navOverride, source: 'live' }
    : getEffectiveVoyageNav();
  const ctx = canvas.getContext('2d');
  const W = 1200;
  const H = 675;
  canvas.width = W;
  canvas.height = H;

  // 1. Deep cosmos gradient background
  const bg = ctx.createLinearGradient(0, 0, W, H);
  bg.addColorStop(0, '#040912');
  bg.addColorStop(0.55, '#091626');
  bg.addColorStop(1, '#0d1424');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, W, H);

  // Subtle nebula glow accents
  const glowA = ctx.createRadialGradient(230, 170, 10, 230, 170, 360);
  glowA.addColorStop(0, 'rgba(98, 223, 208, 0.16)');
  glowA.addColorStop(1, 'rgba(98, 223, 208, 0)');
  ctx.fillStyle = glowA;
  ctx.fillRect(0, 0, W, H);

  const glowB = ctx.createRadialGradient(970, 480, 10, 970, 480, 380);
  glowB.addColorStop(0, 'rgba(230, 179, 90, 0.15)');
  glowB.addColorStop(1, 'rgba(230, 179, 90, 0)');
  ctx.fillStyle = glowB;
  ctx.fillRect(0, 0, W, H);

  // Deterministic seeded starfield
  let seed = 215908;
  const rand = () => {
    seed = (seed * 1664525 + 1013904223) >>> 0;
    return seed / 4294967296;
  };
  for (let i = 0; i < 145; i++) {
    const x = rand() * W;
    const y = rand() * H;
    const r = 0.6 + rand() * 1.5;
    const a = 0.18 + rand() * 0.6;
    ctx.fillStyle = i % 7 === 0 ? `rgba(98,223,208,${a})` : i % 11 === 0 ? `rgba(230,179,90,${a})` : `rgba(226,241,246,${a})`;
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fill();
  }

  // Astrolabe hairline rings in background
  ctx.save();
  ctx.strokeStyle = 'rgba(98, 223, 208, 0.08)';
  ctx.lineWidth = 1.2;
  ctx.beginPath();
  ctx.arc(310, 380, 195, 0, Math.PI * 2);
  ctx.stroke();
  ctx.beginPath();
  ctx.arc(310, 380, 138, 0, Math.PI * 2);
  ctx.stroke();
  ctx.restore();

  // Outer Precursor-gold & cyan double frame
  ctx.strokeStyle = 'rgba(230, 179, 90, 0.55)';
  ctx.lineWidth = 2;
  ctx.strokeRect(24, 24, W - 48, H - 48);
  ctx.strokeStyle = 'rgba(98, 223, 208, 0.25)';
  ctx.lineWidth = 1;
  ctx.strokeRect(32, 32, W - 64, H - 64);

  // Corner reticles
  const corners = [
    [24, 24, 1, 1],
    [W - 24, 24, -1, 1],
    [24, H - 24, 1, -1],
    [W - 24, H - 24, -1, -1],
  ];
  ctx.strokeStyle = '#62dfd0';
  ctx.lineWidth = 3;
  for (const [cx, cy, dx, dy] of corners) {
    ctx.beginPath();
    ctx.moveTo(cx, cy + dy * 22);
    ctx.lineTo(cx, cy);
    ctx.lineTo(cx + dx * 22, cy);
    ctx.stroke();
  }

  // Top Header Strip
  ctx.fillStyle = '#62dfd0';
  ctx.font = '700 14px "JetBrains Mono", Menlo, monospace';
  ctx.fillText('THE UR-QUAN MASTERS : BEYOND THE PALE DOOR  ·  V0.28  ·  SEED 215908', 56, 68);

  const dateText = `${n.hudDateStr || 'AY51725.001'}  ·  ${(n.curStarName || n.realm || 'STILLNESS FRONTIER').toUpperCase()}`;
  ctx.textAlign = 'right';
  ctx.fillStyle = '#e6b35a';
  ctx.font = '700 15px "JetBrains Mono", Menlo, monospace';
  ctx.fillText(dateText, W - 56, 68);
  ctx.textAlign = 'left';

  // Ship Name + Chassis Title
  ctx.fillStyle = '#f2fbff';
  ctx.font = '800 44px Inter, -apple-system, sans-serif';
  ctx.fillText(`FLAGSHIP ${(n.shipName || 'Vindicator').toUpperCase()}`, 56, 124);

  ctx.fillStyle = '#9bb7c3';
  ctx.font = '600 19px Inter, -apple-system, sans-serif';
  ctx.fillText(
    `${n.chassisName || 'Vindicator-Class'}  ·  ${Number(n.ru || 0).toLocaleString()} RU  ·  ${n.krellTechCount || 0}/13 Krell Modules  ·  ${n.unlockedChassisCount || 1}/4 Hulls`,
    56,
    156
  );

  // Top-right Ending Seal Badge
  const mask = Number(n.unlockedEndingsMask) || 0;
  const unlockedCount = ENDING_DEFS.filter((d) => (mask & d.mask) !== 0).length;
  const chosenEnding = describeEndingName(n.endingChoice);
  const pillX = W - 360;
  const pillY = 88;
  ctx.fillStyle = Number(n.endingChoice) > 0 ? 'rgba(230, 179, 90, 0.16)' : 'rgba(98, 223, 208, 0.12)';
  ctx.strokeStyle = Number(n.endingChoice) > 0 ? '#e6b35a' : 'rgba(98, 223, 208, 0.55)';
  ctx.lineWidth = 1.5;
  ctx.beginPath();
  ctx.roundRect(pillX, pillY, 304, 72, 10);
  ctx.fill();
  ctx.stroke();

  ctx.fillStyle = '#9bb7c3';
  ctx.font = '700 12px "JetBrains Mono", Menlo, monospace';
  ctx.fillText(Number(n.endingChoice) > 0 ? 'FINAL VERDICT SEALED' : 'CAMPAIGN STATUS', pillX + 16, pillY + 24);
  ctx.fillStyle = Number(n.endingChoice) > 0 ? '#fde68a' : '#62dfd0';
  ctx.font = '800 22px Inter, -apple-system, sans-serif';
  ctx.fillText(chosenEnding, pillX + 16, pillY + 52);

  // Horizontal divider
  ctx.strokeStyle = 'rgba(130, 198, 210, 0.24)';
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.moveTo(56, 180);
  ctx.lineTo(W - 56, 180);
  ctx.stroke();

  // LEFT PANEL: Moral Clock 12-Star Constellation & Hull Echo
  const lx = 56;
  const ly = 204;
  const lw = 510;
  const lh = 382;
  ctx.fillStyle = 'rgba(7, 15, 25, 0.78)';
  ctx.strokeStyle = 'rgba(98, 223, 208, 0.25)';
  ctx.lineWidth = 1.2;
  ctx.beginPath();
  ctx.roundRect(lx, ly, lw, lh, 12);
  ctx.fill();
  ctx.stroke();

  const silenceCount = Math.max(0, Math.min(12, Number(n.silenceCount) || 0));
  const sparedCount = 12 - silenceCount;
  const echoLevel = Math.max(0, Math.min(10, Number(n.echoLevel) || 0));

  ctx.fillStyle = '#62dfd0';
  ctx.font = '700 14px "JetBrains Mono", Menlo, monospace';
  ctx.fillText('MORAL CLOCK · FRONTIER CONSTELLATION', lx + 22, ly + 32);

  ctx.fillStyle = '#f2fbff';
  ctx.font = '800 28px Inter, -apple-system, sans-serif';
  ctx.fillText(`${sparedCount} / 12 Stars Spared`, lx + 22, ly + 68);

  ctx.fillStyle = silenceCount >= 6 ? '#fca5a5' : '#9bb7c3';
  ctx.font = '600 14px "JetBrains Mono", Menlo, monospace';
  ctx.fillText(`${describeSilenceTier(n.silenceTier, n.riftStrain)}`, lx + 22, ly + 92);

  // Draw 12 frontier stars in a balanced 2x6 constellation grid
  for (let i = 0; i < 12; i++) {
    const col = i % 6;
    const row = Math.floor(i / 6);
    const sx = lx + 56 + col * 80;
    const sy = ly + 142 + row * 68;
    const isDark = i < silenceCount;
    if (isDark) {
      ctx.strokeStyle = 'rgba(239, 68, 68, 0.75)';
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.arc(sx, sy, 12, 0, Math.PI * 2);
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(sx - 6, sy - 6);
      ctx.lineTo(sx + 6, sy + 6);
      ctx.moveTo(sx + 6, sy - 6);
      ctx.lineTo(sx - 6, sy + 6);
      ctx.stroke();
    } else {
      const sg = ctx.createRadialGradient(sx, sy, 1, sx, sy, 18);
      sg.addColorStop(0, '#fff7dc');
      sg.addColorStop(0.45, 'rgba(98, 223, 208, 0.85)');
      sg.addColorStop(1, 'rgba(98, 223, 208, 0)');
      ctx.fillStyle = sg;
      ctx.beginPath();
      ctx.arc(sx, sy, 18, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = '#ffffff';
      ctx.beginPath();
      ctx.arc(sx, sy, 4.5, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  // Hull Echo Meter inside Left Panel
  ctx.fillStyle = '#e6b35a';
  ctx.font = '700 14px "JetBrains Mono", Menlo, monospace';
  ctx.fillText(`SA-MATRA HULL ECHO : ${echoLevel} / 10`, lx + 22, ly + 278);

  const barX = lx + 22;
  const barY = ly + 292;
  const barW = lw - 44;
  ctx.fillStyle = 'rgba(255,255,255,0.09)';
  ctx.beginPath();
  ctx.roundRect(barX, barY, barW, 14, 7);
  ctx.fill();

  const echoGrad = ctx.createLinearGradient(barX, 0, barX + barW, 0);
  echoGrad.addColorStop(0, '#62dfd0');
  echoGrad.addColorStop(0.55, '#e6b35a');
  echoGrad.addColorStop(1, '#e26d6d');
  ctx.fillStyle = echoGrad;
  ctx.beginPath();
  ctx.roundRect(barX, barY, Math.max(12, Math.round((echoLevel / 10) * barW)), 14, 7);
  ctx.fill();

  ctx.fillStyle = '#cbd5e1';
  ctx.font = '600 14px Inter, -apple-system, sans-serif';
  ctx.fillText(describeEchoProfile(echoLevel, Boolean(n.chorusResonance)), lx + 22, ly + 332);

  const reqText = n.requiemWorlds
    ? `Songs carried home: ${n.requiemWorlds}${n.starRelit ? ' · 1 STAR RELIT!' : ''}`
    : n.chorusResonance
      ? `Requiems: ${n.requiemsRecorded || 0} rec · ${n.requiemsDelivered || 0} deliv · CHORUS RESONANCE ACTIVE`
      : `Requiems: ${n.requiemsRecorded || 0} rec · ${n.requiemsDelivered || 0} deliv · Strip-Mine Scars: ${n.strippedStars || 0}`;
  ctx.fillStyle = n.chorusResonance || n.requiemWorlds ? '#6ee7b7' : '#9bb7c3';
  ctx.font = '600 13px "JetBrains Mono", Menlo, monospace';
  ctx.fillText(reqText.slice(0, 62), lx + 22, ly + 360);

  // RIGHT PANEL: Campaign Choices, Allies & Endings Ledger
  const rx = 590;
  const ry = 204;
  const rw = W - rx - 56;
  const rh = 382;
  ctx.fillStyle = 'rgba(7, 15, 25, 0.78)';
  ctx.strokeStyle = 'rgba(230, 179, 90, 0.28)';
  ctx.lineWidth = 1.2;
  ctx.beginPath();
  ctx.roundRect(rx, ry, rw, rh, 12);
  ctx.fill();
  ctx.stroke();

  ctx.fillStyle = '#e6b35a';
  ctx.font = '700 14px "JetBrains Mono", Menlo, monospace';
  ctx.fillText('CAMPAIGN CHRONICLE & FACTION VERDICTS', rx + 22, ry + 32);

  const eldOutcome =
    n.eldersChoice === 1
      ? 'Persuaded via Mycelid Archive (Songs Preserved)'
      : n.eldersChoice === 2
        ? 'Quiet Hush Respected at Bell-Spire'
        : 'Unresolved';
  const rows = [
    ['Cunning (Mycelids) & Veshari', `${n.mycelidFreed ? 'Cunning Freed from Stillness!' : 'Cunning Still Hushed'} · ${eldOutcome}`, Boolean(n.mycelidFreed) || n.eldersChoice > 0],
    ['Phase-Silver Mirror Wingman', n.mirrorAllied ? 'Allied in Under-Space Fleet' : `${n.mirrorClues || 0} / 5 Mirror Clues Traced`, Boolean(n.mirrorAllied)],
    ['Living Taalo & Ur-Quan', n.taaloUrquanHealed ? '20,000-Year Wound Healed' : n.taaloMet ? 'Living Taalo Enclave Met' : 'Uncharted behind Crystal Shield', Boolean(n.taaloMet)],
    ['Last Living Precursor', n.precursorMet ? 'Archon Vael-Orr — Accord Sealed' : 'Unmet in Under-Space', Boolean(n.precursorMet)],
    ['Static Cult & Lantern', `${n.jammerDecoded ? 'Lullaby Decoded' : 'Jammer Active'} · ${n.laleelRelicShown ? 'Laleel Signet Shown' : 'Warden Unconfronted'}`, Boolean(n.jammerDecoded || n.laleelRelicShown)],
    ['Drift Coalition & Wonders', `${n.alliesCount || 0} / 7 Allies · ${n.wondersFound || 0} / 26 Wonders · ${n.tethersBroken || 0} / 3 Tethers`, (n.alliesCount || 0) >= 3 || (n.wondersFound || 0) >= 2],
  ];

  let curY = ry + 66;
  for (const [k, v, lit] of rows) {
    ctx.fillStyle = '#6f8b98';
    ctx.font = '700 11px "JetBrains Mono", Menlo, monospace';
    ctx.fillText(k.toUpperCase(), rx + 22, curY);
    ctx.fillStyle = lit ? '#e7f3f6' : '#94a3b8';
    ctx.font = '600 16px Inter, -apple-system, sans-serif';
    ctx.fillText(v, rx + 22, curY + 20);
    curY += 44;
  }

  // Unlocked Endings Strip inside Right Panel
  ctx.fillStyle = '#62dfd0';
  ctx.font = '700 12px "JetBrains Mono", Menlo, monospace';
  ctx.fillText(`EARNED ENDINGS (${unlockedCount} / 4)`, rx + 22, ry + 334);

  const chipW = (rw - 44 - 18) / 4;
  ENDING_DEFS.forEach((d, idx) => {
    const cx = rx + 22 + idx * (chipW + 6);
    const cy = ry + 344;
    const unlocked = (mask & d.mask) !== 0;
    const chosen = Number(n.endingChoice) === d.id;
    ctx.fillStyle = chosen ? 'rgba(98, 223, 208, 0.24)' : unlocked ? 'rgba(230, 179, 90, 0.16)' : 'rgba(255,255,255,0.04)';
    ctx.strokeStyle = chosen ? '#62dfd0' : unlocked ? '#e6b35a' : 'rgba(255,255,255,0.12)';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.roundRect(cx, cy, chipW, 24, 6);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = unlocked ? '#fff6dc' : '#6f8b98';
    ctx.font = '700 11px "JetBrains Mono", Menlo, monospace';
    ctx.textAlign = 'center';
    ctx.fillText(d.short.toUpperCase(), cx + chipW / 2, cy + 16);
  });
  ctx.textAlign = 'left';

  // v0.28 Persistent Voyage Milestones Badge Strip (above Footer Bar)
  if (typeof getUnlockedMilestonesSnapshot === 'function') {
    const msSnap = getUnlockedMilestonesSnapshot();
    const stripY = H - 86;
    ctx.fillStyle = 'rgba(10, 20, 36, 0.85)';
    ctx.strokeStyle = 'rgba(230, 179, 90, 0.32)';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.roundRect(56, stripY, W - 112, 28, 8);
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = '#e6b35a';
    ctx.font = '700 11px "JetBrains Mono", Menlo, monospace';
    ctx.fillText(`MILESTONES ${msSnap.unlockedCount}/${msSnap.total}`, 70, stripY + 18);

    const badgeStart = 216;
    const badgeStep = Math.floor((W - 112 - 172) / msSnap.total);
    msSnap.items.forEach((m, idx) => {
      const bx = badgeStart + idx * badgeStep;
      ctx.fillStyle = m.unlocked ? 'rgba(98, 223, 208, 0.20)' : 'rgba(255, 255, 255, 0.04)';
      ctx.strokeStyle = m.unlocked ? '#62dfd0' : 'rgba(255, 255, 255, 0.12)';
      ctx.beginPath();
      ctx.roundRect(bx, stripY + 4, badgeStep - 6, 20, 5);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = m.unlocked ? '#fff6dc' : '#475569';
      ctx.font = '700 10px "JetBrains Mono", Menlo, monospace';
      ctx.textAlign = 'center';
      ctx.fillText(m.short, bx + (badgeStep - 6) / 2, stripY + 17);
    });
    ctx.textAlign = 'left';
  }

  // Footer Signature Bar
  ctx.fillStyle = '#6f8b98';
  ctx.font = '600 13px "JetBrains Mono", Menlo, monospace';
  ctx.fillText(
    `COORDS (${((n.shipX || 0) / 10).toFixed(1)} : ${((n.shipY || 0) / 10).toFixed(1)})  ·  TELEMETRY: ${source.toUpperCase()}`,
    56,
    H - 34
  );
  ctx.textAlign = 'right';
  ctx.fillStyle = '#62dfd0';
  ctx.fillText('PLAY FREE IN BROWSER  ·  uqm-web-new.web.app', W - 56, H - 34);
  ctx.textAlign = 'left';

  return canvas.toDataURL('image/png');
}

function openVoyageCard(navOverride = null) {
  if (!els.voyageCardModal) return;
  els.warpDrawer?.classList.add('hidden');
  const fresh = navOverride || (window.__uqmNav?.getNavState?.()) || state.lastNav;
  if (fresh && fresh.active) persistLastVoyage(fresh);
  renderVoyageCardCanvas(fresh && fresh.active ? fresh : null);
  if (els.voyageCardStatus) {
    const { source, nav } = fresh && fresh.active ? { source: 'live', nav: fresh } : getEffectiveVoyageNav();
    els.voyageCardStatus.textContent =
      source === 'live'
        ? `Live flagship snapshot: ${nav.shipName || 'Vindicator'} · ${nav.hudDateStr || 'AY51725'} · Silence ${nav.silenceCount || 0}/12 · Echo ${nav.echoLevel || 0}/10`
        : source === 'cached'
          ? `Last voyage snapshot: ${nav.shipName || 'Vindicator'} · ${nav.hudDateStr || 'AY51725'}`
          : 'Preview card — launch a campaign to populate live flagship telemetry.';
  }
  els.voyageCardModal.classList.remove('hidden');
}

function closeVoyageCard() {
  if (!els.voyageCardModal) return;
  els.voyageCardModal.classList.add('hidden');
  if (state.running) els.gameCanvas.focus();
}

function downloadVoyageCardPng() {
  const dataUrl = renderVoyageCardCanvas();
  if (!dataUrl) return;
  const { nav } = getEffectiveVoyageNav();
  const slug = String(nav.shipName || 'vindicator')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-|-$/g, '') || 'vindicator';
  const a = document.createElement('a');
  a.href = dataUrl;
  a.download = `pale-door-voyage-${slug}-${new Date().toISOString().slice(0, 10)}.png`;
  a.click();
  if (els.voyageCardStatus) {
    els.voyageCardStatus.textContent = 'Downloaded 1200 × 675 Voyage Ledger Card PNG!';
  }
}

async function copyVoyageSummary() {
  const text = buildVoyageTextSummary();
  try {
    await navigator.clipboard.writeText(text);
    if (els.voyageCardStatus) els.voyageCardStatus.textContent = 'Voyage chronicle summary copied to clipboard!';
  } catch {
    if (els.voyageCardStatus) els.voyageCardStatus.textContent = 'Clipboard unavailable — use Download PNG instead.';
  }
}

function selectChapter(chapNum) {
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
}

async function openWarpDrawer() {
  syncExplorerUI(els.optStoryExplorer.checked);
  const fresh = window.__uqmNav?.getNavState?.();
  if (fresh && fresh.active) persistLastVoyage(fresh);
  renderExpeditionHud(null, true);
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

function renderTrailsView() {
  if (!state.storyData || !els.readerTrailsGrid) return;
  const q = state.reader.trailsSearch.trim().toLowerCase();
  const filt = state.reader.trailsFilter;

  if (filt === 'biomes') {
    const biomes = (state.storyData.biomeSurveys || []).filter((b) => {
      if (!q) return true;
      return `${b.name} ${b.description} ${b.xenofauna}`.toLowerCase().includes(q);
    });
    if (els.readerTrailsCount) {
      els.readerTrailsCount.textContent = `Showing ${biomes.length} of ${(state.storyData.biomeSurveys || []).length} rich frontier biomes`;
    }
    els.readerTrailsGrid.innerHTML = biomes.length
      ? biomes
          .map(
            (b) => `
          <article class="lander-card">
            <div class="lander-card-head">
              <span class="wave-badge wave2">Rich Biome</span>
              <code class="tag-code">${escapeHtml(b.name)}</code>
            </div>
            <h4>${escapeHtml(b.name)}</h4>
            <p class="lander-log-entry">${escapeHtml(b.description)}</p>
            <p class="lander-log-entry" style="color:var(--accent-cyan);">${escapeHtml(b.xenofauna)}</p>
          </article>`
          )
          .join('')
      : '<p class="muted">No frontier biomes match that search.</p>';
    return;
  }

  const trails = state.storyData.loreTrails || [];
  const pois = state.storyData.frontierPois || [];
  let items = [...trails, ...pois];
  if (filt === 'trails') {
    items = trails;
  } else if (filt.startsWith('trail-')) {
    const tid = Number(filt.slice(6));
    items = trails.filter((t) => t.trailId === tid);
  } else if (filt === 'pois') {
    items = pois;
  }
  if (q) {
    items = items.filter((s) =>
      `${s.star} ${s.coords} ${s.trailName} ${s.title} ${s.report}`.toLowerCase().includes(q)
    );
  }

  if (els.readerTrailsCount) {
    els.readerTrailsCount.textContent = `Showing ${items.length} of ${trails.length + pois.length} authored frontier sites`;
  }
  els.readerTrailsGrid.innerHTML = items.length
    ? items
        .map(
          (s) => `
        <article class="lander-card">
          <div class="lander-card-head">
            <span class="wave-badge ${s.kind === 'Lore Trail' ? 'wave1' : 'wave2'}">${escapeHtml(s.trailName ? `${s.trailName} (${s.step}/4)` : 'Frontier POI')}</span>
            <code class="tag-code">★ ${escapeHtml(s.star)} (${escapeHtml(s.coords)}) · P${s.planet}</code>
          </div>
          <h4>${escapeHtml(s.title)}</h4>
          <p class="lander-log-entry" style="white-space:pre-line;">${escapeHtml(s.report)}</p>
          ${s.rewardRu > 0 ? `<p class="muted" style="margin-top:6px;font-size:0.76rem;">Salvage reward: +${s.rewardRu} RU</p>` : ''}
        </article>`
        )
        .join('')
    : '<p class="muted">No lore trails or frontier sites match that search.</p>';
}

function renderGossipView() {
  if (!state.storyData || !els.readerGossipGrid) return;
  const groups = state.storyData.factionGossip || [];
  const q = state.reader.gossipSearch.trim().toLowerCase();
  const facFilter = state.reader.gossipFaction;

  // Populate faction selector once
  if (els.readerGossipFaction && els.readerGossipFaction.options.length <= 1 && groups.length) {
    groups.forEach((g) => {
      const opt = document.createElement('option');
      opt.value = g.id;
      opt.textContent = g.name;
      els.readerGossipFaction.appendChild(opt);
    });
  }

  const cards = [];
  let totalMatches = 0;
  groups.forEach((g) => {
    if (facFilter !== 'all' && g.id !== facFilter) return;
    const topics = (g.topics || []).filter((t) => {
      if (!q) return true;
      return `${g.name} ${g.opener} ${t.prompt} ${t.earlyPrompt} ${t.reply}`.toLowerCase().includes(q);
    });
    const reacts = (g.reacts || []).filter((r) => {
      if (!q) return true;
      return `${g.name} ${r.text}`.toLowerCase().includes(q);
    });
    const openerMatches = !q || `${g.name} ${g.opener}`.toLowerCase().includes(q);
    if (!openerMatches && topics.length === 0 && reacts.length === 0) return;

    totalMatches += topics.length + reacts.length;
    cards.push(`
      <article class="lander-card">
        <div class="lander-card-head">
          <span class="wave-badge wave1">${escapeHtml(g.name)}</span>
          <code class="tag-code">${topics.length} gossip · ${reacts.length} reactive</code>
        </div>
        ${g.opener ? `<p class="lander-log-entry" style="border-left:2px solid var(--accent-amber);padding-left:10px;"><strong>Gossip Opener:</strong> “${escapeHtml(g.opener)}”</p>` : ''}
        ${topics
          .map(
            (t) => `
          <div style="margin-top:10px;padding-top:8px;border-top:1px solid var(--border-subtle);">
            <div style="font-weight:700;color:var(--accent-cyan);font-size:0.84rem;">Q: ${escapeHtml(t.prompt)}</div>
            <p class="lander-log-entry" style="margin-top:4px;">${escapeHtml(t.reply)}</p>
          </div>`
          )
          .join('')}
        ${reacts.length
          ? `<div style="margin-top:10px;padding-top:8px;border-top:1px solid var(--border-subtle);">
              <div style="font-weight:700;color:var(--accent-amber);font-size:0.78rem;text-transform:uppercase;letter-spacing:0.05em;">Reactive Greetings (${reacts.length})</div>
              ${reacts.map((r) => `<p class="lander-log-entry" style="margin-top:5px;">• ${escapeHtml(r.text)}</p>`).join('')}
            </div>`
          : ''}
      </article>`);
  });

  if (els.readerGossipCount) {
    els.readerGossipCount.textContent = `Showing ${cards.length} factions (${totalMatches} gossip & reactive entries)`;
  }
  els.readerGossipGrid.innerHTML = cards.length
    ? cards.join('')
    : '<p class="muted">No faction gossip entries match that search.</p>';
}

function renderRumorsView() {
  if (!state.storyData || !els.readerRumorsGrid) return;
  const all = state.storyData.krellRumors || [];
  const q = state.reader.rumorsSearch.trim().toLowerCase();
  const matched = all.filter((r) => {
    if (!q) return true;
    return `${r.title} ${r.rumor} ${r.payoff}`.toLowerCase().includes(q);
  });

  if (els.readerRumorsCount) {
    els.readerRumorsCount.textContent = `Showing ${matched.length} of ${all.length} Deep-Rim Rumor Market whispers`;
  }
  els.readerRumorsGrid.innerHTML = matched.length
    ? matched
        .map(
          (r) => `
        <article class="lander-card">
          <div class="lander-card-head">
            <span class="wave-badge ${r.verifiedLead ? 'wave1' : 'wave2'}">${r.verifiedLead ? 'Verifiable Star Lead' : 'Unreliable / Drift Tale'}</span>
            <code class="tag-code">Rumor #${r.id + 1}</code>
          </div>
          <h4>${escapeHtml(r.title)}</h4>
          <p class="lander-log-entry">${escapeHtml(r.rumor)}</p>
          ${r.payoff ? `<p class="lander-log-entry" style="margin-top:8px;border-left:2px solid var(--accent-cyan);padding-left:10px;color:var(--ink-primary);"><strong>Revisit Payoff:</strong> ${escapeHtml(r.payoff)}</p>` : ''}
        </article>`
        )
        .join('')
    : '<p class="muted">No Krell rumors match that search.</p>';
}

function setReaderView(view) {
  state.reader.view = view;
  document.querySelectorAll('.reader-subtab').forEach((btn) => {
    btn.classList.toggle('active', btn.dataset.readerView === view);
  });
  els.readerViewFactions?.classList.toggle('hidden', view !== 'factions');
  els.readerViewLanders?.classList.toggle('hidden', view !== 'landers');
  els.readerViewCutscenes?.classList.toggle('hidden', view !== 'cutscenes');
  els.readerViewTrails?.classList.toggle('hidden', view !== 'trails');
  els.readerViewGossip?.classList.toggle('hidden', view !== 'gossip');
  els.readerViewRumors?.classList.toggle('hidden', view !== 'rumors');

  if (view === 'factions') {
    renderFactionList();
    renderFactionCommPane();
  } else if (view === 'landers') {
    renderLandersView();
  } else if (view === 'cutscenes') {
    renderCutscenesView();
  } else if (view === 'trails') {
    renderTrailsView();
  } else if (view === 'gossip') {
    renderGossipView();
  } else if (view === 'rumors') {
    renderRumorsView();
  }
}

async function ensureStoryReaderReady() {
  if (!els.readerLoading) return;
  try {
    const data = await loadStoryData();
    els.readerLoading.classList.add('hidden');
    const totalBespoke = data.factions.reduce((acc, f) => acc + f.bespokeCount, 0);
    const totalFrontier = (data.loreTrails?.length || 0) + (data.frontierPois?.length || 0);
    els.countFactions.textContent = String(data.factions.length);
    els.countLanders.textContent = String(data.landers.length);
    els.countCutscenes.textContent = String(data.cutscenes.length);
    if (els.countTrails) els.countTrails.textContent = String(totalFrontier);
    if (els.countGossip) els.countGossip.textContent = String(data.factionGossip?.length || 0);
    if (els.countRumors) els.countRumors.textContent = String(data.krellRumors?.length || 0);
    els.readerSubtitle.textContent = `Live archive compiled from pale-door.uqm: ${data.factions.length} comm trees (${totalBespoke.toLocaleString()} bespoke lines), ${data.landers.length} planetary logs, ${data.cutscenes.length} cutscenes, ${totalFrontier} Frontier Lore Trails & POIs, ${data.factionGossip?.length || 0} Faction Gossip books, and ${data.krellRumors?.length || 0} Krell Rumors.`;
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

  // Sync MegaMod HD Mode between Hero strip and Display & Audio tab
  els.optHdModeHero?.addEventListener('change', () => {
    syncHdModeUI(els.optHdModeHero.checked);
    saveSettings();
  });
  els.optHdMode?.addEventListener('change', () => {
    syncHdModeUI(els.optHdMode.checked);
    saveSettings();
  });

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

  els.readerTrailsSearch?.addEventListener('input', () => {
    state.reader.trailsSearch = els.readerTrailsSearch.value;
    renderTrailsView();
  });
  els.readerTrailsFilter?.addEventListener('change', () => {
    state.reader.trailsFilter = els.readerTrailsFilter.value;
    renderTrailsView();
  });
  els.readerGossipSearch?.addEventListener('input', () => {
    state.reader.gossipSearch = els.readerGossipSearch.value;
    renderGossipView();
  });
  els.readerGossipFaction?.addEventListener('change', () => {
    state.reader.gossipFaction = els.readerGossipFaction.value;
    renderGossipView();
  });
  els.readerRumorsSearch?.addEventListener('input', () => {
    state.reader.rumorsSearch = els.readerRumorsSearch.value;
    renderRumorsView();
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
      selectChapter(chap);
    });
  });
  const urlChapter = Number(new URLSearchParams(window.location.search).get('chapter'));
  if (urlChapter >= 1 && urlChapter <= 5) {
    selectChapter(urlChapter);
  }

  // Shareable Voyage Ledger Card (PNG) triggers
  els.btnVoyageCard?.addEventListener('click', () => openVoyageCard());
  els.btnHudVoyageCard?.addEventListener('click', () => openVoyageCard());
  els.btnEpilogueVoyageCard?.addEventListener('click', () => openVoyageCard());
  els.btnCloseVoyageCard?.addEventListener('click', closeVoyageCard);
  els.btnDownloadVoyagePng?.addEventListener('click', downloadVoyageCardPng);
  els.btnCopyVoyageSummary?.addEventListener('click', copyVoyageSummary);
  els.voyageCardModal?.addEventListener('click', (e) => {
    if (e.target === els.voyageCardModal) closeVoyageCard();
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
    if (data && data.active) {
      persistLastVoyage(data);
    }
    if (els.warpDrawer && !els.warpDrawer.classList.contains('hidden')) {
      renderExpeditionHud(data && data.active ? data : null, false);
    }
    if (els.epilogueCardToast) {
      const inEpilogue = Boolean(data && data.active && Number(data.activeInterlude) >= 121);
      els.epilogueCardToast.classList.toggle('hidden', !inEpilogue);
    }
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
    openExpeditionHud: () => openWarpDrawer(),
    closeExpeditionHud: () => closeWarpDrawer(),
    openVoyageCard: (navOv) => openVoyageCard(navOv),
    closeVoyageCard: () => closeVoyageCard(),
    renderVoyageCardDataUrl: (navOv) => renderVoyageCardCanvas(navOv),
    getSaveMeta: () => ({ ...state.saveMeta }),
    recordSaveMeta: (slotPath, navOv) => recordSaveSlotMeta(slotPath, navOv),
    refreshSavesUI: () => refreshSavesUI(),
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
    SIM_RIFT_JUMP: 30,
    START_TETHER: 31,
    WARP_FRONTIER_SITE: 32,
    SAVE_GAME: 33,
    LOAD_GAME: 34,
    HOLLOWED_ENC: 35,
    KESH_ENC: 36,
    COMPLETE_TRAILS: 37,
    SET_COMMODITY: 38,
    TRIGGER_DISTRESS: 39,
    SET_COALITION: 40,
    OPEN_DRYDOCK: 41,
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
    unlockAllTech: (krellOnly = 0) => exec(TCMD.UNLOCK_ALL_TECH, krellOnly),
    unlockKrellTechOnly: () => exec(TCMD.UNLOCK_ALL_TECH, 1),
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
    simRiftJump: (isUnderSpace = 0) => exec(TCMD.SIM_RIFT_JUMP, isUnderSpace),
    startTether: (tetherId = 1) => exec(TCMD.START_TETHER, tetherId),
    warpFrontierSite: (siteIdx = 0) => exec(TCMD.WARP_FRONTIER_SITE, siteIdx),
    saveGame: (slot = 0) => exec(TCMD.SAVE_GAME, slot),
    loadGame: (slot = 0) => exec(TCMD.LOAD_GAME, slot),
    startHollowedEncounter: () => exec(TCMD.HOLLOWED_ENC),
    startKeshEncounter: (cyborg = 1) => exec(TCMD.KESH_ENC, cyborg),
    completeAllTrails: (trailId = 0) => exec(TCMD.COMPLETE_TRAILS, trailId),
    setCommodity: (type = 0, qty = 0) => exec(TCMD.SET_COMMODITY, type, qty),
    triggerDistress: (idx = 0) => exec(TCMD.TRIGGER_DISTRESS, idx),
    setCoalition: (mask = 0xFF) => exec(TCMD.SET_COALITION, mask),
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
        <span style="color:#67e8f9;font-weight:600;margin-right:2px;">Wonders, Taalo &amp; Precursor (v0.23):</span>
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
        st.inRequiemModal && 'REQUIEM-MODAL',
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
        `Silence: ${st.silenceCount || 0}/12 (T${st.silenceTier || 0}, Strain ${st.riftStrain || 0}/8) | Requiems: ${st.requiemsRecorded || 0}/${st.requiemsDelivered || 0}${st.chorusResonance ? ' [CHORUS -1]' : ''} | Scars: ${st.strippedStars || 0} | Elders: ${st.eldersChoice || 0}\n` +
        `Mirror: ${st.mirrorClues || 0}/5${st.mirrorAllied ? ` [WINGMAN x${st.mirrorWingmanCount || 0}]` : ''} | Taalo: ${st.taaloMet ? (st.taaloUrquanHealed ? 'REUNITED' : 'STONE') : '-'} | Precursor: ${st.precursorMet ? 'ACCORD' : '-'} | EndMask: ${st.unlockedEndingsMask ?? '-'} | ` +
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
  loadSaveMeta();
  loadLastVoyage();
  setupEventHandlers();
  const initChapter = Number(new URLSearchParams(window.location.search).get('chapter'));
  selectChapter(initChapter >= 1 && initChapter <= 5 ? initChapter : 1);
  renderExpeditionHud(null, true);

  // Pre-launch nav/HUD helper stub (enhanced by setupLiveNavBridge once WASM boots)
  window.__uqmNav = {
    getNavState: () => state.lastNav || { active: false },
    openExpeditionHud: () => openWarpDrawer(),
    closeExpeditionHud: () => closeWarpDrawer(),
    openVoyageCard: (navOv) => openVoyageCard(navOv),
    closeVoyageCard: () => closeVoyageCard(),
    renderVoyageCardDataUrl: (navOv) => renderVoyageCardCanvas(navOv),
    getSaveMeta: () => ({ ...state.saveMeta }),
    recordSaveMeta: (slotPath, navOv) => recordSaveSlotMeta(slotPath, navOv),
    refreshSavesUI: () => refreshSavesUI(),
  };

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

  initMilestonesAndJukebox();
  registerServiceWorker();
}

/* ==================== v0.28 Persistent Cross-Run Voyage Milestones ==================== */
const MILESTONES_KEY = 'pale_door_milestones_v1';

const MILESTONE_DEFS = [
  {
    id: 'lantern_sync',
    short: 'AY',
    icon: '🏮',
    title: 'Lantern Synced',
    desc: 'Dock at The Lantern and sync your scrambled clocks to Arilou Year AY 51725.',
    check: (n) => Boolean(n && n.active && (String(n.hudDateStr || '').includes('AY') || n.ru > 0 || n.krellTechCount > 0)),
  },
  {
    id: 'mycelid_freed',
    short: 'CUN',
    icon: '🌿',
    title: 'Thawed the Canopy',
    desc: 'Shatter the Stillness frost-veil over Cunning and awaken the Mycelid Chorus.',
    check: (n) => Boolean(n && n.mycelidFreed),
  },
  {
    id: 'taalo_reunion',
    short: 'TAA',
    icon: '💎',
    title: '20,000-Year Reunion',
    desc: 'Bring Stone-Speaker Korrath’s Resonance Stone to Warden Kael and heal the Taalo–Ur-Quan wound.',
    check: (n) => Boolean(n && n.taaloUrquanHealed),
  },
  {
    id: 'mirror_sync',
    short: 'MIR',
    icon: '🪞',
    title: 'Paradox Synchronized',
    desc: 'Reconcile your Mirror self above Alpha Plumbline to fly as an Under-Space wingman.',
    check: (n) => Boolean(n && n.mirrorAllied),
  },
  {
    id: 'last_precursor',
    short: 'PRE',
    icon: '✨',
    title: 'Amber Sanctuary',
    desc: 'Reach 500.0 : 540.0 inside Under-Space and commune with Archon Vael-Orr, the Last Precursor.',
    check: (n) => Boolean(n && n.precursorMet),
  },
  {
    id: 'star_relit',
    short: 'LIT',
    icon: '🌟',
    title: 'Kindled the Dark',
    desc: 'Deliver three Dimmed-Star Requiems to Cunning and rekindle a darkened frontier star.',
    check: (n) => Boolean(n && n.starRelit),
  },
  {
    id: 'hollowed_friend',
    short: 'HOL',
    icon: '🕯️',
    title: 'Whisper-Band Ally',
    desc: 'Encounter The Hollowed inside a dimmed star and choose their fate.',
    check: (n) => Number(n?.hollowedOutcome || 0) > 0,
  },
  {
    id: 'kesh_resolved',
    short: 'KSH',
    icon: '⚔️',
    title: 'Outer-Rim Reckoning',
    desc: 'Confront Salvage Captain Rask and the Kesh Salvage Clans over a stolen Black-Box Requiem.',
    check: (n) => Number(n?.keshOutcome || 0) > 0,
  },
  {
    id: 'lore_historian',
    short: 'TRL',
    icon: '📜',
    title: 'Frontier Historian',
    desc: 'Complete a 4-part Multi-Planet Lore Trail and deliver its live voiced payoff.',
    check: (n) => Number(n?.trailsPaid || 0) >= 1,
  },
  {
    id: 'ghost_captain',
    short: 'STL',
    icon: '👻',
    title: 'Whisper Hull',
    desc: 'Slip past the Penitent cordon or enter Under-Space running a silent hull (Echo 3 or less).',
    check: (n) => Boolean(n && (n.penitentSnuck || (n.realm === 'underspace' && Number(n.echoLevel || 10) <= 3))),
  },
  {
    id: 'fleet_architect',
    short: 'HUL',
    icon: '🚀',
    title: 'Fleet Architect',
    desc: 'Archive all four swappable Flagship Hull blueprints at The Lantern.',
    check: (n) => Number(n?.unlockedChassisCount || 0) >= 4,
  },
  {
    id: 'all_four_endings',
    short: 'END',
    icon: '👑',
    title: 'Keeper of the Pale Door',
    desc: 'Unlock all four earned endings at the True Threshold Heart.',
    check: (n) => (Number(n?.unlockedEndingsMask || 0) & 15) === 15,
  },
];

let milestonesStore = {};
let milestonesFilter = 'all';

function loadMilestones() {
  try {
    const raw = localStorage.getItem(MILESTONES_KEY);
    const parsed = raw ? JSON.parse(raw) : {};
    milestonesStore = parsed && typeof parsed === 'object' ? parsed : {};
  } catch {
    milestonesStore = {};
  }
}

function saveMilestones() {
  try {
    localStorage.setItem(MILESTONES_KEY, JSON.stringify(milestonesStore));
  } catch {
    // Ignore storage quota errors
  }
}

function getUnlockedMilestonesSnapshot() {
  const items = MILESTONE_DEFS.map((d) => ({
    ...d,
    unlocked: Boolean(milestonesStore[d.id]),
    unlockedAt: milestonesStore[d.id] || null,
  }));
  const unlockedCount = items.filter((m) => m.unlocked).length;
  return { items, unlockedCount, total: MILESTONE_DEFS.length };
}

function evaluateMilestonesFromNav(nav) {
  if (!nav) return 0;
  let newlyUnlocked = 0;
  const nowIso = new Date().toISOString();
  for (const def of MILESTONE_DEFS) {
    if (!milestonesStore[def.id] && def.check(nav)) {
      milestonesStore[def.id] = nowIso;
      newlyUnlocked++;
    }
  }
  if (newlyUnlocked > 0) {
    saveMilestones();
    renderMilestonesUI();
  }
  return newlyUnlocked;
}

function renderMilestonesUI() {
  const grid = document.getElementById('milestones-grid');
  const pill = document.getElementById('milestones-count-pill');
  const bar = document.getElementById('milestones-progress-fill');
  if (!grid) return;

  const snap = getUnlockedMilestonesSnapshot();
  if (pill) pill.textContent = `${snap.unlockedCount} / ${snap.total} Unlocked`;
  if (bar) bar.style.width = `${Math.round((snap.unlockedCount / snap.total) * 100)}%`;

  const filtered = snap.items.filter((m) => {
    if (milestonesFilter === 'unlocked') return m.unlocked;
    if (milestonesFilter === 'locked') return !m.unlocked;
    return true;
  });

  if (filtered.length === 0) {
    grid.innerHTML = `<div class="muted" style="padding:18px 4px;">No milestones in this filter yet — launch a voyage to unlock achievements automatically!</div>`;
    return;
  }

  grid.innerHTML = filtered
    .map((m) => {
      const dateStr = m.unlockedAt ? `Unlocked ${new Date(m.unlockedAt).toLocaleDateString()}` : 'Locked · Undiscovered';
      return `
        <article class="milestone-card ${m.unlocked ? 'unlocked' : 'locked'}" data-milestone-id="${m.id}">
          <div class="milestone-icon" aria-hidden="true">${m.icon}</div>
          <div class="milestone-body">
            <h4>${m.title}</h4>
            <p>${m.desc}</p>
            <div class="milestone-meta">${dateStr}</div>
          </div>
        </article>`;
    })
    .join('');
}

/* ==================== v0.28 In-App Soundtrack Jukebox (Direct .uqm ZIP Streamer) ==================== */
const JUKEBOX_TRACKS = [
  { path: 'pale-door/base/cutscene/intro/introx.ogg', title: 'Through the Pale Door (Opening Theme)', cat: 'prologue', desc: '76-second cinematic prologue score for the salvaged Vindicator crossing.' },
  { path: 'pale-door/base/ui/mainmenu1.ogg', title: 'Main Title — Stillness Frontier', cat: 'prologue', desc: 'Title screen overture for Beyond the Pale Door.' },
  { path: 'pale-door/base/ui/starbase.ogg', title: 'The Lantern Waystation', cat: 'prologue', desc: 'Warm Arilou lighthouse hearth & drydock bay.' },
  { path: 'pale-door/base/battle/battle.ogg', title: 'Frontier Skirmish (Combat)', cat: 'prologue', desc: 'High-tempo flagship battle theme.' },
  { path: 'pale-door/base/music/hyper-lantern.ogg', title: 'HyperSpace — Lantern Reach', cat: 'frontier', desc: 'Gentle amber beacon currents around Lantern Prime.' },
  { path: 'pale-door/base/music/hyper-korrak.ogg', title: 'HyperSpace — Korrak Trade Lanes', cat: 'frontier', desc: 'Heavy salvage convoy rhythms near Smiling Reef.' },
  { path: 'pale-door/base/music/hyper-reef.ogg', title: 'HyperSpace — Singing Reefs', cat: 'frontier', desc: 'Shimmering frontier current across outer shoals.' },
  { path: 'pale-door/base/music/hyper-chime.ogg', title: 'HyperSpace — Bell-Spire Chime', cat: 'frontier', desc: 'Resonant bronze harmonics along the Veshari border.' },
  { path: 'pale-door/base/music/hyper-echo.ogg', title: 'HyperSpace — Echo Corridor', cat: 'frontier', desc: 'Haunted spatial drift where Mirror footprints linger.' },
  { path: 'pale-door/base/music/hyper-stillzone.ogg', title: 'HyperSpace — Dimmed Stillzone', cat: 'frontier', desc: 'Cold frost-quiet currents bordering dimmed stars.' },
  { path: 'pale-door/base/music/hyper-drift-a.ogg', title: 'HyperSpace — Outer Drift I', cat: 'frontier', desc: 'Long-range frontier cruising motif A.' },
  { path: 'pale-door/base/music/hyper-drift-b.ogg', title: 'HyperSpace — Outer Drift II', cat: 'frontier', desc: 'Long-range frontier cruising motif B.' },
  { path: 'pale-door/base/music/hyper-drift-c.ogg', title: 'HyperSpace — Outer Drift III', cat: 'frontier', desc: 'Long-range frontier cruising motif C.' },
  { path: 'pale-door/base/music/hyper-drift-d.ogg', title: 'HyperSpace — Outer Drift IV', cat: 'frontier', desc: 'Long-range frontier cruising motif D.' },
  { path: 'pale-door/base/music/orbit-frontier.ogg', title: 'Orbit — Frontier World', cat: 'deep', desc: 'Orbital survey theme above uncharted frontier planets.' },
  { path: 'pale-door/base/music/orbit-prism.ogg', title: 'Orbit — Prism-Diamond World', cat: 'deep', desc: 'Crystalline harmonic shimmer above rare Prism-Diamond worlds.' },
  { path: 'pale-door/base/music/orbit-obsidian.ogg', title: 'Orbit — Obsidian Black World', cat: 'deep', desc: 'Deep resonant hum above ancient Obsidian Black worlds.' },
  { path: 'pale-door/base/music/space-sanctuary.ogg', title: 'Deep Space — Sanctuary', cat: 'deep', desc: 'Calm inner-system exploration around safe harbors.' },
  { path: 'pale-door/base/music/space-frontier.ogg', title: 'Deep Space — Uncharted System', cat: 'deep', desc: 'Open frontier system survey theme.' },
  { path: 'pale-door/base/music/space-nebula.ogg', title: 'Deep Space — Nebula Drift', cat: 'deep', desc: 'Luminous dust-cloud solar systems.' },
  { path: 'pale-door/base/music/space-wonder.ogg', title: 'Deep Space — Wonder Sector', cat: 'deep', desc: 'Rare rainbow and crystal anomaly star systems.' },
  { path: 'pale-door/base/music/space-relic.ogg', title: 'Deep Space — Precursor Relic', cat: 'deep', desc: 'Ancient Survey Corps 7 ruins & Lore Trail systems.' },
  { path: 'pale-door/base/music/space-abyss.ogg', title: 'Deep Space — Rim Abyss', cat: 'deep', desc: 'Lonely outer rim stars near dimmed space.' },
  { path: 'pale-door/base/nav/quasispace.ogg', title: 'QuasiSpace — Falayalaralfali', cat: 'realms', desc: 'Emerald-violet threshold currents of QuasiSpace.' },
  { path: 'pale-door/base/music/underspace.ogg', title: 'Under-Space — The Amber Graveyard', cat: 'realms', desc: 'Subterranean realm beneath QuasiSpace where Vael-Orr keeps watch.' },
  { path: 'pale-door/base/music/underspace-2.ogg', title: 'Under-Space — Abyssal Tethers', cat: 'realms', desc: 'Deep heart tension before the True Threshold.' },
  { path: 'pale-door/base/cutscene/ending/victoryf.ogg', title: 'Finale — The Precursor Accord', cat: 'realms', desc: 'Triumphant epilogue fanfare as the Pale Door heals.' },
  { path: 'pale-door/base/cutscene/gameover/deathmarch.ogg', title: 'Elegy — The Stillness Prevails', cat: 'realms', desc: 'Somber frontier requiem.' },
  { path: 'pale-door/base/comm/arilou/arilou.ogg', title: 'Comm — Caretaker Laleel & Arilou', cat: 'factions', desc: 'Airy silver harp-synth of the Lantern watchmen.' },
  { path: 'pale-door/base/comm/melnorme/melnorme.ogg', title: 'Comm — Trader Krell (Deep-Rim Guild)', cat: 'factions', desc: 'Smooth mercantile groove of the Deep-Rim Directorate.' },
  { path: 'pale-door/base/comm/druuge/druuge.ogg', title: 'Comm — Factor Krag (Korrak Syndicate)', cat: 'factions', desc: 'Gritty industrial salvage ledger brass.' },
  { path: 'pale-door/base/comm/utwig/utwig.ogg', title: 'Comm — Cantor Sola (Veshari Bell-Spire)', cat: 'factions', desc: 'Resonant ceremonial bells of the Veshari.' },
  { path: 'pale-door/base/comm/supox/supox.ogg', title: 'Comm — Root-Speaker Moss (Mycelid Chorus)', cat: 'factions', desc: 'Warm rhyming organic pulse of Cunning I.' },
  { path: 'pale-door/base/comm/urquan/urquan.ogg', title: 'Comm — Warden Kael (Iron Penitents)', cat: 'factions', desc: 'Solemn dreadnought vigil of the Penitent cordon.' },
  { path: 'pale-door/base/comm/kohrah/kohrah.ogg', title: 'Comm — The Stillness', cat: 'factions', desc: 'Sub-bass void echo from beneath the hinge.' },
  { path: 'pale-door/base/comm/probe/probe.ogg', title: 'Comm — The Tally (Concord Auditors)', cat: 'factions', desc: 'Clicking mechanical brass abacus rhythm.' },
];

// Lightweight zero-dependency ZIP Central Directory reader using native DecompressionStream
class UqmZipReader {
  constructor(url) {
    this.url = url;
    this.buf = null;
    this.entries = new Map();
    this.blobUrls = new Map();
    this.loadPromise = null;
  }

  async ensureLoaded(onStatus) {
    if (this.buf) return;
    if (!this.loadPromise) {
      this.loadPromise = (async () => {
        if (onStatus) onStatus('Loading pale-door.uqm soundtrack index...');
        const resp = await fetch(this.url);
        if (!resp.ok) throw new Error(`HTTP ${resp.status} fetching ${this.url}`);
        this.buf = await resp.arrayBuffer();
        this._parseCentralDirectory();
      })();
    }
    return this.loadPromise;
  }

  _parseCentralDirectory() {
    const view = new DataView(this.buf);
    const bytes = new Uint8Array(this.buf);
    const len = bytes.length;
    const minOff = Math.max(0, len - 65557);
    let eocd = -1;
    for (let i = len - 22; i >= minOff; i--) {
      if (view.getUint32(i, true) === 0x06054b50) {
        eocd = i;
        break;
      }
    }
    if (eocd < 0) throw new Error('Invalid ZIP EOCD in pale-door.uqm');
    const totalEntries = view.getUint16(eocd + 10, true);
    let offset = view.getUint32(eocd + 16, true);
    const decoder = new TextDecoder('utf-8');
    for (let i = 0; i < totalEntries; i++) {
      if (view.getUint32(offset, true) !== 0x02014b50) break;
      const method = view.getUint16(offset + 10, true);
      const compSize = view.getUint32(offset + 20, true);
      const uncompSize = view.getUint32(offset + 24, true);
      const nameLen = view.getUint16(offset + 28, true);
      const extraLen = view.getUint16(offset + 30, true);
      const commentLen = view.getUint16(offset + 32, true);
      const localHdrOff = view.getUint32(offset + 42, true);
      const name = decoder.decode(bytes.subarray(offset + 46, offset + 46 + nameLen));
      this.entries.set(name, { method, compSize, uncompSize, localHdrOff });
      offset += 46 + nameLen + extraLen + commentLen;
    }
  }

  async extractOggUrl(path, onStatus) {
    if (this.blobUrls.has(path)) return this.blobUrls.get(path);
    await this.ensureLoaded(onStatus);
    const info = this.entries.get(path);
    if (!info) throw new Error(`Track not found in pale-door.uqm: ${path}`);
    const view = new DataView(this.buf);
    const nameLen = view.getUint16(info.localHdrOff + 26, true);
    const extraLen = view.getUint16(info.localHdrOff + 28, true);
    const dataStart = info.localHdrOff + 30 + nameLen + extraLen;
    const rawSlice = new Uint8Array(this.buf, dataStart, info.compSize);
    let outBuf;
    if (info.method === 0) {
      outBuf = rawSlice;
    } else if (info.method === 8) {
      const ds = new DecompressionStream('deflate-raw');
      const writer = ds.writable.getWriter();
      writer.write(rawSlice);
      writer.close();
      outBuf = await new Response(ds.readable).arrayBuffer();
    } else {
      throw new Error(`Unsupported ZIP method ${info.method}`);
    }
    const blob = new Blob([outBuf], { type: 'audio/ogg' });
    const url = URL.createObjectURL(blob);
    this.blobUrls.set(path, url);
    return url;
  }
}

function initMilestonesAndJukebox() {
  // 1. Voyage Milestones
  loadMilestones();
  if (state.lastNav) evaluateMilestonesFromNav(state.lastNav);
  renderMilestonesUI();

  document.querySelectorAll('[data-ms-filter]').forEach((btn) => {
    btn.addEventListener('click', () => {
      milestonesFilter = btn.dataset.msFilter || 'all';
      document.querySelectorAll('[data-ms-filter]').forEach((b) => {
        b.classList.toggle('active', b === btn);
      });
      renderMilestonesUI();
    });
  });

  document.getElementById('btn-milestones-voyage-card')?.addEventListener('click', () => {
    openVoyageCard();
  });

  window.__uqmMilestones = {
    getSnapshot: () => getUnlockedMilestonesSnapshot(),
    evaluate: (nav) => evaluateMilestonesFromNav(nav),
    reset: () => {
      milestonesStore = {};
      saveMilestones();
      renderMilestonesUI();
    },
  };

  // 2. Soundtrack Jukebox
  const listEl = document.getElementById('jukebox-list');
  const titleEl = document.getElementById('jukebox-now-title');
  const catEl = document.getElementById('jukebox-now-cat');
  const descEl = document.getElementById('jukebox-now-desc');
  const statusEl = document.getElementById('jukebox-status');
  const curEl = document.getElementById('jukebox-time-cur');
  const durEl = document.getElementById('jukebox-time-dur');
  const seekEl = document.getElementById('jukebox-seek');
  const volEl = document.getElementById('jukebox-volume');
  const playBtn = document.getElementById('btn-jb-play');
  const prevBtn = document.getElementById('btn-jb-prev');
  const nextBtn = document.getElementById('btn-jb-next');
  const shufBtn = document.getElementById('btn-jb-shuffle');
  const loopBtn = document.getElementById('btn-jb-loop');
  const vizCanvas = document.getElementById('jukebox-viz');
  if (!listEl) return;

  const packEntry = state.catalog?.paleDoorPack;
  const uqmUrl = packEntry?.url || '/assets/pale-door.uqm';
  const zipReader = new UqmZipReader(uqmUrl);
  const audio = new Audio();
  audio.volume = 0.8;

  let jbCat = 'all';
  let curIndex = -1;
  let shuffle = false;
  let loopTrack = false;
  let audioCtx = null;
  let analyser = null;
  let vizRaf = null;

  const fmtTime = (sec) => {
    if (!Number.isFinite(sec) || sec < 0) return '0:00';
    const m = Math.floor(sec / 60);
    const s = Math.floor(sec % 60);
    return `${m}:${String(s).padStart(2, '0')}`;
  };

  function setupAnalyser() {
    if (audioCtx || !vizCanvas) return;
    try {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      audioCtx = new AC();
      const src = audioCtx.createMediaElementSource(audio);
      analyser = audioCtx.createAnalyser();
      analyser.fftSize = 128;
      src.connect(analyser);
      analyser.connect(audioCtx.destination);
    } catch {
      // Fallback: idle waveform still renders
    }
  }

  function drawViz() {
    if (!vizCanvas) return;
    const ctx = vizCanvas.getContext('2d');
    const W = vizCanvas.width;
    const H = vizCanvas.height;
    ctx.fillStyle = '#040914';
    ctx.fillRect(0, 0, W, H);

    const bars = 48;
    const step = W / bars;
    let bins = null;
    if (analyser && !audio.paused) {
      bins = new Uint8Array(analyser.frequencyBinCount);
      analyser.getByteFrequencyData(bins);
    }

    const t = performance.now() * 0.0025;
    for (let i = 0; i < bars; i++) {
      const mag = bins
        ? bins[Math.min(i, bins.length - 1)] / 255
        : (audio.paused ? 0.08 + 0.04 * Math.sin(t + i * 0.35) : 0.25 + 0.2 * Math.abs(Math.sin(t * 2 + i * 0.4)));
      const bh = Math.max(4, Math.round(mag * (H - 14)));
      const grad = ctx.createLinearGradient(0, H - bh, 0, H);
      grad.addColorStop(0, '#e6b35a');
      grad.addColorStop(1, '#2dd4bf');
      ctx.fillStyle = grad;
      ctx.fillRect(i * step + 2, H - bh - 4, Math.max(4, step - 4), bh);
    }
    if (!audio.paused) {
      vizRaf = requestAnimationFrame(drawViz);
    } else {
      vizRaf = null;
    }
  }

  function renderTrackList() {
    const filtered = JUKEBOX_TRACKS.map((t, idx) => ({ ...t, idx })).filter(
      (t) => jbCat === 'all' || t.cat === jbCat
    );
    listEl.innerHTML = filtered
      .map((t) => {
        const active = t.idx === curIndex;
        return `
          <button type="button" class="jukebox-track ${active ? 'playing' : ''}" data-jb-idx="${t.idx}">
            <div class="jukebox-track-info">
              <span class="jukebox-track-title">${active && !audio.paused ? '♫ ' : ''}${t.title}</span>
              <span class="jukebox-track-sub">${t.desc}</span>
            </div>
            <span class="jukebox-track-badge">${active ? (audio.paused ? 'PAUSED' : 'PLAYING') : 'OGG'}</span>
          </button>`;
      })
      .join('');
    listEl.querySelectorAll('[data-jb-idx]').forEach((btn) => {
      btn.addEventListener('click', () => {
        playTrackByIndex(Number(btn.dataset.jbIdx));
      });
    });
  }

  async function playTrackByIndex(idx) {
    if (idx < 0 || idx >= JUKEBOX_TRACKS.length) return;
    curIndex = idx;
    const track = JUKEBOX_TRACKS[idx];
    if (titleEl) titleEl.textContent = track.title;
    if (catEl) catEl.textContent = `Pale Door OST · ${track.cat.toUpperCase()} · ${track.path.split('/').pop()}`;
    if (descEl) descEl.textContent = track.desc;
    if (statusEl) statusEl.textContent = `Extracting ${track.path.split('/').pop()} from pale-door.uqm...`;
    renderTrackList();
    try {
      const url = await zipReader.extractOggUrl(track.path, (msg) => {
        if (statusEl) statusEl.textContent = msg;
      });
      setupAnalyser();
      if (audioCtx && audioCtx.state === 'suspended') {
        audioCtx.resume().catch(() => {});
      }
      audio.src = url;
      audio.loop = loopTrack;
      await audio.play();
      if (playBtn) playBtn.textContent = '⏸ Pause';
      if (statusEl) statusEl.textContent = `Streaming directly from pale-door.uqm (${zipReader.entries.size} archive entries indexed).`;
      if (!vizRaf) drawViz();
      renderTrackList();
    } catch (err) {
      if (statusEl) statusEl.textContent = `Playback paused: ${err.message}`;
      if (playBtn) playBtn.textContent = '▶ Play';
      renderTrackList();
    }
  }

  function stepTrack(dir) {
    if (shuffle) {
      const next = Math.floor(Math.random() * JUKEBOX_TRACKS.length);
      playTrackByIndex(next);
      return;
    }
    const next = curIndex < 0 ? 0 : (curIndex + dir + JUKEBOX_TRACKS.length) % JUKEBOX_TRACKS.length;
    playTrackByIndex(next);
  }

  playBtn?.addEventListener('click', () => {
    if (curIndex < 0) {
      playTrackByIndex(0);
    } else if (audio.paused) {
      audioCtx?.resume().catch(() => {});
      audio.play().then(() => {
        playBtn.textContent = '⏸ Pause';
        if (!vizRaf) drawViz();
        renderTrackList();
      }).catch(() => {});
    } else {
      audio.pause();
      playBtn.textContent = '▶ Play';
      renderTrackList();
    }
  });
  prevBtn?.addEventListener('click', () => stepTrack(-1));
  nextBtn?.addEventListener('click', () => stepTrack(1));
  shufBtn?.addEventListener('click', () => {
    shuffle = !shuffle;
    shufBtn.setAttribute('aria-pressed', String(shuffle));
  });
  loopBtn?.addEventListener('click', () => {
    loopTrack = !loopTrack;
    audio.loop = loopTrack;
    loopBtn.setAttribute('aria-pressed', String(loopTrack));
  });
  volEl?.addEventListener('input', () => {
    audio.volume = Number(volEl.value) / 100;
  });
  seekEl?.addEventListener('input', () => {
    if (Number.isFinite(audio.duration) && audio.duration > 0) {
      audio.currentTime = (Number(seekEl.value) / 1000) * audio.duration;
    }
  });
  audio.addEventListener('timeupdate', () => {
    if (curEl) curEl.textContent = fmtTime(audio.currentTime);
    if (durEl) durEl.textContent = fmtTime(audio.duration);
    if (seekEl && Number.isFinite(audio.duration) && audio.duration > 0) {
      seekEl.value = String(Math.round((audio.currentTime / audio.duration) * 1000));
    }
  });
  audio.addEventListener('ended', () => {
    if (!loopTrack) stepTrack(1);
  });

  document.querySelectorAll('[data-jb-cat]').forEach((btn) => {
    btn.addEventListener('click', () => {
      jbCat = btn.dataset.jbCat || 'all';
      document.querySelectorAll('[data-jb-cat]').forEach((b) => b.classList.toggle('active', b === btn));
      renderTrackList();
    });
  });

  renderTrackList();
  drawViz();

  window.__uqmJukebox = {
    trackCount: JUKEBOX_TRACKS.length,
    extractTrack: (idx = 0) => zipReader.extractOggUrl(JUKEBOX_TRACKS[idx].path),
    playTrack: (idx = 0) => playTrackByIndex(idx),
    pause: () => audio.pause(),
    getState: () => ({
      curIndex,
      title: curIndex >= 0 ? JUKEBOX_TRACKS[curIndex].title : null,
      paused: audio.paused,
      duration: audio.duration || 0,
      indexedEntries: zipReader.entries.size,
    }),
  };
}

init();
