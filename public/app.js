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

const state = {
  catalog: null,
  cachedPackages: new Map(),
  extraAddons: new Set(),
  module: null,
  running: false,
  audioMuted: false,
  smoothRender: false,
  starfieldRaf: null,
  syncPending: false,
  syncInFlight: false,
  persistRequested: false,
  swReady: false,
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

  optResolution: document.getElementById('opt-resolution'),
  optScaler: document.getElementById('opt-scaler'),
  optMeleeZoom: document.getElementById('opt-meleezoom'),
  optKeepAspect: document.getElementById('opt-keepaspect'),
  optScanlines: document.getElementById('opt-scanlines'),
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
    subtitles: els.optSubtitles.checked,
    skipintro: els.optSkipIntro.checked,
    nebulae: els.optNebulae.checked,
    orbits: els.optOrbits.checked,
    smartap: els.optSmartAp.checked,
    stereosfx: els.optStereoSfx.checked,
  };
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
    if (!raw) return;
    const s = JSON.parse(raw);
    if (s.resolution) els.optResolution.value = s.resolution;
    if (s.scaler) els.optScaler.value = s.scaler;
    if (s.meleezoom) els.optMeleeZoom.value = s.meleezoom;
    if (typeof s.keepaspect === 'boolean') els.optKeepAspect.checked = s.keepaspect;
    if (typeof s.scanlines === 'boolean') els.optScanlines.checked = s.scanlines;
    if (typeof s.subtitles === 'boolean') els.optSubtitles.checked = s.subtitles;
    if (typeof s.skipintro === 'boolean') els.optSkipIntro.checked = s.skipintro;
    if (typeof s.nebulae === 'boolean') els.optNebulae.checked = s.nebulae;
    if (typeof s.orbits === 'boolean') els.optOrbits.checked = s.orbits;
    if (typeof s.smartap === 'boolean') els.optSmartAp.checked = s.smartap;
    if (typeof s.stereosfx === 'boolean') els.optStereoSfx.checked = s.stereosfx;
  } catch {
    // Ignore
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
  if (s.skipintro) args.push('--skipintro');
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
          if (state.running) setStatus('running', 'Pale Door Active');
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
    const basePkg = state.catalog.baseContent;
    const baseData = await ensurePackageInCache(basePkg, (loaded, total, fromCache) => {
      const pct = total > 0 ? 6 + Math.round((loaded / total) * 44) : 25;
      showLoading(
        fromCache ? 'Loading Cached Base Archive' : 'Downloading Base Archive (First Boot)',
        `${basePkg.filename} — ${formatBytes(loaded)} / ${formatBytes(total)}`,
        pct
      );
    });

    const palePkg = state.catalog.paleDoorPack;
    const paleData = await ensurePackageInCache(palePkg, (loaded, total, fromCache) => {
      const pct = total > 0 ? 52 + Math.round((loaded / total) * 18) : 60;
      showLoading(
        fromCache ? 'Loading Pale Door Story Pack' : 'Downloading Beyond the Pale Door Pack',
        `${palePkg.filename} — ${formatBytes(loaded)} / ${formatBytes(total)}`,
        pct
      );
    });

    const extraFiles = [];
    for (const filename of state.extraAddons) {
      const data = await getCachedPackageData(filename);
      if (data) extraFiles.push({ filename, data: new Uint8Array(data) });
    }

    showLoading('Compiling WebAssembly Engine', 'Booting Pale Door WASM runtime...', 76);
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
    const FS = moduleInstance.FS;

    showLoading('Mounting Virtual Filesystem', 'Activating Pale Drift overrides and IndexedDB saves...', 88);

    FS.mkdirTree(`${CONTENT_DIR}/packages`);
    FS.mkdirTree(`${CONTENT_DIR}/addons`);
    FS.writeFile(`${CONTENT_DIR}/version`, '0.8.5\n');
    FS.writeFile(`${CONTENT_DIR}/packages/${basePkg.filename}`, baseData);
    FS.writeFile(`${CONTENT_DIR}/addons/${palePkg.filename}`, paleData);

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

    showLoading('Crossing the Pale Door', 'Entering Lantern Point (Year 2159)...', 98);

    state.running = true;
    document.body.classList.add('mode-playing');
    els.btnAudio.classList.remove('hidden');
    els.btnTouch.classList.remove('hidden');
    els.btnRenderMode.classList.remove('hidden');
    els.btnFullscreen.classList.remove('hidden');
    els.btnReboot.classList.remove('hidden');
    els.commandDeck.classList.add('hidden');
    hideLoading();
    setStatus('running', 'Pale Door Active');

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
    if (!state.running) return;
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

/* ==================== Events & Boot ==================== */
function setupEventHandlers() {
  document.querySelectorAll('.tab-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      const target = btn.dataset.tab;
      document.querySelectorAll('.tab-btn').forEach((b) => {
        const active = b.dataset.tab === target;
        b.classList.toggle('active', active);
        b.setAttribute('aria-selected', String(active));
      });
      document.querySelectorAll('.tab-panel').forEach((p) => {
        p.classList.toggle('active', p.id === `tab-${target}`);
      });
    });
  });

  [
    els.optResolution, els.optScaler, els.optMeleeZoom,
    els.optKeepAspect, els.optScanlines, els.optSubtitles,
    els.optSkipIntro, els.optNebulae, els.optOrbits,
    els.optSmartAp, els.optStereoSfx,
  ].forEach((el) => el.addEventListener('change', saveSettings));

  els.btnLaunchMain.addEventListener('click', () => launchGame('main'));
  els.btnLaunchLoad.addEventListener('click', () => launchGame('load'));
  els.btnLaunchMelee.addEventListener('click', () => launchGame('melee'));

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
    if (!confirm('Reset Pale Door display settings and uqm.cfg? Your savegames will NOT be deleted.')) return;
    localStorage.removeItem(SETTINGS_KEY);
    await deleteIdbfsFile(`${CONFIG_DIR}/uqm.cfg`);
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

async function init() {
  if (!window.crossOriginIsolated) {
    els.isolationWarning.classList.remove('hidden');
  }

  loadSettings();
  loadExtraAddons();
  setupEventHandlers();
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
