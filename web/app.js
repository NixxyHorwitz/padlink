import { Link } from './net.js';
import { Controls } from './controls.js';
import { Haptics, Ambient } from './fx.js';
import { Gyro } from './gyro.js';

const $ = (s) => document.querySelector(s);

// ------------------------------------------------------------ zoom guard
// iOS Safari ignores user-scalable=no, so block zoom gestures explicitly.
(() => {
  const stop = (e) => e.preventDefault();
  const opt = { passive: false };
  // pinch (iOS-only gesture events)
  document.addEventListener('gesturestart', stop, opt);
  document.addEventListener('gesturechange', stop, opt);
  document.addEventListener('gestureend', stop, opt);
  // two-finger zoom on browsers without gesture events
  document.addEventListener('touchmove', (e) => {
    if (e.touches.length > 1 || (e.scale !== undefined && e.scale !== 1)) e.preventDefault();
  }, opt);
  // rapid tapping: swallow the second tap of a double-tap outside form controls
  let lastTouchEnd = 0;
  document.addEventListener('touchend', (e) => {
    const now = performance.now();
    const formCtl = e.target.closest?.('input, select, textarea, label, button');
    if (now - lastTouchEnd < 350 && !formCtl) e.preventDefault();
    lastTouchEnd = now;
  }, opt);
  document.addEventListener('dblclick', stop, opt);
  // ctrl+wheel / trackpad pinch on desktop
  document.addEventListener('wheel', (e) => { if (e.ctrlKey) e.preventDefault(); }, opt);
  // if the page somehow got zoomed, snap the viewport back
  const meta = document.querySelector('meta[name=viewport]');
  const base = meta.content;
  window.visualViewport?.addEventListener('resize', () => {
    if (visualViewport.scale > 1.01) {
      meta.content = `${base}, minimum-scale=1`;
      requestAnimationFrame(() => { meta.content = base; });
    }
  });
})();
const PLAYER_COLORS = { 1: '#2ee68a', 2: '#3b8cff', 3: '#ff9f2e', 4: '#ff4fd8' };
const FACE_COLORS = { A: '#2ee68a', B: '#ff4e64', X: '#3b8cff', Y: '#ffc53d' };

// ------------------------------------------------------------ storage (best effort)
const store = {
  get(k, d) { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch { return false; } },
};

const DEFAULTS = {
  haptics: true, strength: 0.8, ambient: true, pressFx: true, shake: true,
  // sticks
  stickSens: 1.3, deadzone: 0.05, adz: 0.15,
  // layout / look pad
  lookMode: false, lookSens: 1, hideRStick: false, compact: false,
  // gyro
  gyro: 'off', gyroMode: 'aim', gyroAxis: 'yaw', gyroSens: 1, gyroTouch: false, gyroInvX: false, gyroInvY: false,
};
const settings = Object.assign({}, DEFAULTS, store.get('padlink.settings', {}));

// Settings carried over in the URL hash when switching to the HTTPS address
// (a different port is a different origin, with its own localStorage).
if (location.hash.startsWith('#s=')) {
  try { Object.assign(settings, JSON.parse(decodeURIComponent(location.hash.slice(3)))); } catch { /* ignore */ }
  history.replaceState(null, '', location.pathname + location.search);
  store.set('padlink.settings', settings);
}

// Edits in the panel apply live; they are only kept after "Simpan".
let savedJSON = JSON.stringify(settings);
const isDirty = () => JSON.stringify(settings) !== savedJSON;

function saveSettings() {
  const json = JSON.stringify(settings);
  store.set('padlink.settings', settings);
  let back = null;
  try { back = localStorage.getItem('padlink.settings'); } catch { /* storage blocked */ }
  if (back !== json) return false;     // read it back: only claim success if it is really there
  savedJSON = json;
  return true;
}

// token: from ?t= (QR code), else remembered
const qsToken = new URLSearchParams(location.search).get('t');
if (qsToken) store.set('padlink.token', qsToken.toUpperCase());
const token = (qsToken || store.get('padlink.token', '')).toUpperCase();

// ------------------------------------------------------------ modules
const pad = $('#pad');
const hud = $('#hud');
const link = new Link(token);
const haptics = new Haptics();
const ambient = new Ambient($('#ambient'));
let accent = getComputedStyle(document.documentElement).getPropertyValue('--accent').trim() || '#8b6cff';

function applySettings() {
  haptics.enabled = settings.haptics;
  haptics.strength = settings.strength;
  ambient.setEnabled(settings.ambient);
  if (!settings.haptics) haptics.stop();
  pad.classList.toggle('compact', settings.compact);
  pad.classList.toggle('look', settings.lookMode);
  pad.classList.toggle('hide-rs', settings.hideRStick);
  updateGyro();
}

// persistent light layers
ambient.layer('idle', accent, 'all');
ambient.layer('link', '#ff2e4d', 'all');
ambient.layer('rumble', '#ff5a1f', 'all');
ambient.layer('lt', '#ff5a36', 'tl');
ambient.layer('rt', '#ff5a36', 'tr');

function setAccent(c) {
  accent = c;
  document.documentElement.style.setProperty('--accent', c);
  ambient.layer('idle', c, 'all');
}

// ------------------------------------------------------------ controls -> haptics + light
const controls = new Controls(pad, link, {
  press(name) {
    if (name in FACE_COLORS) {
      haptics.tap(14);
      if (settings.pressFx) ambient.flash(FACE_COLORS[name], { side: 'right', intensity: 0.55, dur: 380 });
    } else if (name === 'LEFT_SHOULDER' || name === 'RIGHT_SHOULDER') {
      haptics.tap(18);
      if (settings.pressFx) ambient.flash(accent, { side: name === 'LEFT_SHOULDER' ? 'tl' : 'tr', intensity: 0.5, dur: 320 });
    } else if (name === 'GUIDE') {
      haptics.pattern([18, 40, 18]);
      ambient.flash(accent, { side: 'all', intensity: 0.95, dur: 900, rise: true });
    } else if (name === 'LEFT_THUMB' || name === 'RIGHT_THUMB') {
      haptics.tap(16);
      if (settings.pressFx) ambient.flash(accent, { side: name === 'LEFT_THUMB' ? 'left' : 'right', intensity: 0.35, dur: 300 });
    } else {
      haptics.tap(10);
      if (settings.pressFx) ambient.flash('#ffffff', { side: 'top', intensity: 0.18, dur: 260 });
    }
  },
  release() {},
  stickEdge() { haptics.tap(6); },
  dpad(dir, prev) {
    if (dir && dir !== prev) {
      haptics.tap(9);
      if (settings.pressFx) ambient.flash(accent, { side: 'left', intensity: 0.3, dur: 260 });
    }
  },
  trigger(side, v, prev) {
    ambient.set(side === 'L' ? 'lt' : 'rt', settings.pressFx ? v * 0.75 : 0);
    if (prev === 0 && v > 0) haptics.tap(10);
    if (v >= 0.99 && prev < 0.99) haptics.tap(16);   // "bottom out" click
  },
}, settings);

// ------------------------------------------------------------ gyro
let httpsPort = 0;
let gyroGranted = !Gyro.needsPermission;
let gyroWatch = 0;
const gyro = new Gyro(settings, (x, y) => {
  if (settings.gyro === 'off') return;
  if (settings.gyroTouch && !controls.rightHeld()) { x = 0; y = 0; }
  controls.setGyro(settings.gyro === 'L' ? 'L' : 'R', x, y);
});

function gyroState() {
  if (settings.gyro === 'off') return 'off';
  if (!Gyro.supported) return 'unsupported';
  if (!window.isSecureContext) return 'insecure';
  if (!gyroGranted) return 'permission';
  if (gyro.on && gyro.lastEvent === 0 && performance.now() - gyro.started > 1500) return 'nodata';
  return 'on';
}

function updateGyro() {
  controls.setGyro('L', 0, 0);
  controls.setGyro('R', 0, 0);
  if (gyroState() === 'on' || gyroState() === 'nodata') {
    if (!gyro.on) {
      gyro.start();
      gyro.started = performance.now();
      clearTimeout(gyroWatch);
      gyroWatch = setTimeout(renderGyroNote, 1600);
    }
  } else gyro.stop();
  renderGyroNote();
}

async function askGyroPermission() {
  gyroGranted = await Gyro.requestPermission();
  if (!gyroGranted) toast('Izin sensor gerak ditolak', 2600);
  updateGyro();
}

function httpsUrl() {
  const carry = encodeURIComponent(JSON.stringify(settings));
  return `https://${location.hostname}:${httpsPort}/?t=${encodeURIComponent(token)}#s=${carry}`;
}

// ------------------------------------------------------------ HUD helpers
const statusEl = hud.querySelector('.status');
const slotEl = hud.querySelector('.slot');
const pingEl = hud.querySelector('.ping');
const splashStatus = $('.splash-status span');
const splashDot = $('.splash-status .dot');

function setHud(state, text) {
  hud.classList.toggle('connecting', state === 'connecting');
  hud.classList.toggle('offline', state === 'offline');
  statusEl.textContent = text;
}

function lightRing(slot) {
  hud.querySelectorAll('.ring .q').forEach((q, i) => q.classList.toggle('lit', i + 1 === slot));
  slotEl.textContent = slot ? `P${slot}` : '–';
}

let toastT = 0;
function toast(msg, ms = 2200) {
  const t = $('#toast');
  t.textContent = msg;
  t.classList.add('show');
  clearTimeout(toastT);
  toastT = setTimeout(() => t.classList.remove('show'), ms);
}

function clearRumble() {
  haptics.stop();
  ambient.set('rumble', 0);
  pad.classList.remove('shake');
}

// ------------------------------------------------------------ link events
let wasOnline = false;

link.addEventListener('status', ({ detail: s }) => {
  if (s === 'connecting') {
    setHud('connecting', 'MENGHUBUNGKAN');
    splashStatus.textContent = 'Menghubungkan ke PC…';
    splashDot.className = 'dot';
  } else if (s === 'offline') {
    setHud('offline', 'TERPUTUS');
    splashStatus.textContent = 'PC tidak terjangkau — mencoba lagi…';
    splashDot.className = 'dot bad';
    lightRing(0);
    clearRumble();
    ambient.breathe('link', true, { lo: 0.05, hi: 0.55, period: '1.6s' });
    if (wasOnline) {
      haptics.pattern([60, 60, 60]);
      toast('Sinyal terputus — menyambung ulang…');
    }
    wasOnline = false;
  } else if (s === 'denied') {
    setHud('offline', 'KODE SALAH');
    splashStatus.textContent = 'Kode pairing ditolak';
    splashDot.className = 'dot bad';
    $('#splash').classList.remove('hide');
    $('.token-form').hidden = false;
  } else if (s === 'full') {
    setHud('offline', 'PENUH');
    toast('Semua slot terpakai (maks 4 pemain)', 3000);
  }
});

link.addEventListener('hello', ({ detail }) => {
  wasOnline = true;
  const color = PLAYER_COLORS[detail.slot] || '#8b6cff';
  setAccent(color);
  lightRing(detail.slot);
  setHud('online', `P${detail.slot} ONLINE`);
  hud.querySelector('.sim').hidden = !detail.sim;
  splashStatus.textContent = `Terhubung sebagai Player ${detail.slot}`;
  httpsPort = detail.https || 0;
  renderGyroNote();
  splashDot.className = 'dot ok';
  $('.token-form').hidden = true;
  ambient.breathe('link', false);
  ambient.breathe('idle', true, { lo: 0.06, hi: 0.22, period: '4s' });
  ambient.flash(color, { side: 'all', intensity: 1, dur: 1400, rise: true });
  haptics.pattern([30, 70, 30]);
  if (detail.sim) toast('Driver ViGEmBus belum aktif di PC — mode simulasi', 3500);
});

link.addEventListener('rumble', ({ detail }) => {
  const l = detail.l / 255, s = detail.s / 255;
  const lvl = Math.min(1, Math.max(l, s * 0.75));
  haptics.rumble(detail.l, detail.s);
  // heavy motor = deep red, light motor = amber
  ambient.layer('rumble', l >= s ? '#ff3d1f' : '#ffb21f', 'all');
  ambient.set('rumble', lvl * 0.9);
  if (settings.shake && lvl > 0.05) {
    pad.style.setProperty('--amp', `${(0.6 + lvl * 2.6).toFixed(2)}px`);
    pad.classList.add('shake');
  } else pad.classList.remove('shake');
});

link.addEventListener('failsafe', () => {
  ambient.flash('#ffb21f', { side: 'all', intensity: 0.6, dur: 700, rise: true });
});

link.addEventListener('ping', ({ detail: ms }) => {
  pingEl.querySelector('em').textContent = `${ms} ms`;
  pingEl.classList.remove('q1', 'q2', 'q3');
  pingEl.classList.add(ms < 40 ? 'q3' : ms < 100 ? 'q2' : 'q1');
});

// ------------------------------------------------------------ splash / start
let wakeLock = null;
async function keepAwake() {
  try {
    if ('wakeLock' in navigator && window.isSecureContext) wakeLock = await navigator.wakeLock.request('screen');
  } catch { /* not allowed */ }
}

// iPhone has no Fullscreen API for pages (Safari and Chrome iOS both use WebKit);
// the only way to hide the browser UI there is a home-screen web app.
const isIOS = /iP(hone|od|ad)/.test(navigator.userAgent)
  || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
const isStandalone = navigator.standalone === true
  || matchMedia('(display-mode: standalone)').matches
  || matchMedia('(display-mode: fullscreen)').matches;
if (isIOS && !isStandalone) $('.ios-hint').hidden = false;

async function goFullscreen() {
  const el = document.documentElement;
  try {
    if (el.requestFullscreen) {
      if (!document.fullscreenElement) await el.requestFullscreen({ navigationUI: 'hide' });
    } else if (el.webkitRequestFullscreen && !document.webkitFullscreenElement) {
      el.webkitRequestFullscreen();   // iPad Safari
    }
  } catch { /* not supported */ }
  try { await screen.orientation.lock('landscape'); } catch { /* not supported */ }
}

$('.start-btn').addEventListener('click', () => {
  haptics.tap(20);
  if (settings.gyro !== 'off' && !gyroGranted && window.isSecureContext) askGyroPermission();
  $('#splash').classList.add('hide');
  goFullscreen();   // not awaited: some browsers never settle these promises
  keepAwake();
  ambient.flash(accent, { side: 'all', intensity: 0.8, dur: 900, rise: true });
});

$('.token-form').addEventListener('submit', (e) => {
  e.preventDefault();
  const t = e.target.token.value.trim().toUpperCase();
  if (!t) return;
  store.set('padlink.token', t);
  link.setToken(t);
});

// ------------------------------------------------------------ settings panel
const panel = $('#settings');
const saveBtn = panel.querySelector('.save-btn');
let closeArmed = false;
const gyroNote = panel.querySelector('.gyro-note');

// rows that only matter when another option is on
function refreshRows() {
  panel.querySelectorAll('[data-show]').forEach((row) => {
    row.hidden = !row.dataset.show.split(' ').every((cond) => {
      const [k, v] = cond.split('=');
      return v === undefined ? !!settings[k] && settings[k] !== 'off' : String(settings[k]) === v;
    });
  });
}

function renderGyroNote() {
  const st = gyroState();
  const msg = {
    off: '',
    unsupported: 'Browser ini tidak punya sensor gerak.',
    insecure: httpsPort
      ? 'Browser hanya memberi akses sensor gerak di alamat HTTPS. Buka mode HTTPS, lalu pilih "Lanjutkan / Kunjungi situs" di peringatan sertifikat.'
      : 'Sensor gerak butuh HTTPS, tapi server belum mendukungnya. Tutup Pad Link di PC lalu buka lagi (modul HTTPS akan terinstall).',
    permission: 'Browser perlu izin untuk membaca sensor gerak — tekan tombol di bawah.',
    nodata: 'Sensor tidak mengirim data — HP ini mungkin tidak punya gyroscope.',
    on: 'Gyro aktif. Pegang HP seperti saat main, lalu tekan Kalibrasi.',
  }[st];
  gyroNote.hidden = st === 'off';
  gyroNote.querySelector('p').textContent = msg;
  gyroNote.querySelector('[data-act=https]').hidden = !(st === 'insecure' && httpsPort);
  gyroNote.querySelector('[data-act=gyroperm]').hidden = st !== 'permission';
  gyroNote.querySelector('[data-act=calibrate]').hidden = st !== 'on';
}

// value readouts next to sliders
const FMT = {
  x: (v) => `×${v.toFixed(2)}`,
  '%': (v) => `${Math.round(v * 100)}%`,
};
function renderValues() {
  panel.querySelectorAll('output[data-for]').forEach((o) => {
    o.textContent = (FMT[o.dataset.fmt] || String)(Number(settings[o.dataset.for]));
  });
  panel.querySelectorAll('[data-seg]').forEach((seg) => {
    for (const b of seg.children) b.classList.toggle('on', b.dataset.val === String(settings[seg.dataset.seg]));
  });
}

function showTab(name) {
  panel.querySelectorAll('.tab').forEach((t) => {
    const on = t.dataset.tab === name;
    t.classList.toggle('on', on);
    t.setAttribute('aria-selected', on);
  });
  panel.querySelectorAll('.pane').forEach((p) => { p.hidden = p.dataset.pane !== name; });
  store.set('padlink.tab', name);
}

function renderSave() {
  const dirty = isDirty();
  saveBtn.classList.toggle('dirty', dirty);
  saveBtn.querySelector('span').textContent = dirty ? 'Simpan' : 'Tersimpan';
  if (!dirty) closeArmed = false;
}

function closePanel() {
  if (isDirty()) {
    if (!closeArmed) {
      closeArmed = true;
      saveBtn.classList.remove('nudge');
      void saveBtn.offsetWidth;   // restart the nudge animation
      saveBtn.classList.add('nudge');
      toast('Belum disimpan — tekan Simpan, atau ✕ sekali lagi untuk membatalkan', 2600);
      return;
    }
    Object.assign(settings, JSON.parse(savedJSON));
    applySettings();
    toast('Perubahan dibatalkan');
  }
  closeArmed = false;
  panel.hidden = true;
}

function changed(k) {
  closeArmed = false;
  applySettings();
  renderSave();
  refreshRows();
  renderValues();
  if (k === 'gyro' && settings.gyro !== 'off' && !gyroGranted && window.isSecureContext) askGyroPermission();
  if (k === 'gyroMode') gyro.calibrate();
}

hud.querySelector('.gear').addEventListener('click', () => {
  controls.releaseAll();
  panel.querySelectorAll('[data-set]').forEach((inp) => {
    const k = inp.dataset.set;
    if (inp.type === 'checkbox') inp.checked = settings[k];
    else inp.value = settings[k];
  });
  showTab(store.get('padlink.tab', 'stik'));
  refreshRows();
  renderValues();
  renderGyroNote();
  renderSave();
  panel.hidden = false;
});
panel.addEventListener('input', (e) => {
  const t = e.target;
  const k = t.dataset.set;
  if (!k) return;
  settings[k] = t.type === 'checkbox' ? t.checked : parseFloat(t.value);
  changed(k);
});
panel.addEventListener('click', (e) => {
  if (e.target === panel) { closePanel(); return; }
  const tab = e.target.closest('[data-tab]');
  if (tab) { showTab(tab.dataset.tab); return; }
  const opt = e.target.closest('[data-seg] > button');
  if (opt) {
    const k = opt.parentElement.dataset.seg;
    settings[k] = opt.dataset.val;
    changed(k);
    return;
  }
  const act = e.target.closest('[data-act]')?.dataset.act;
  if (act === 'close') closePanel();
  else if (act === 'save') {
    if (saveSettings()) {
      haptics.tap(14);
      toast('Pengaturan tersimpan ✓');
    } else toast('Gagal menyimpan — penyimpanan browser diblokir (mode privat?)', 3200);
    renderSave();
  }
  else if (act === 'fullscreen') goFullscreen();
  else if (act === 'https') location.href = httpsUrl();
  else if (act === 'gyroperm') askGyroPermission();
  else if (act === 'calibrate') {
    gyro.calibrate();
    toast('Kalibrasi gyro… tahan HP diam sebentar', 1500);
  }
  else if (act === 'test') {
    const ev = (l, s) => link.dispatchEvent(new CustomEvent('rumble', { detail: { l, s } }));
    ev(255, 60);
    setTimeout(() => ev(40, 220), 500);
    setTimeout(() => ev(0, 0), 1000);
  }
});

// ------------------------------------------------------------ lifecycle
document.addEventListener('visibilitychange', () => {
  if (document.hidden) {
    controls.releaseAll();
    controls.setGyro('L', 0, 0);
    controls.setGyro('R', 0, 0);
    clearRumble();
  } else {
    keepAwake();
    if (!link.ws && link.status !== 'denied') link.connect();
  }
});
window.addEventListener('blur', () => controls.releaseAll());

applySettings();
setHud('connecting', 'MENGHUBUNGKAN');
if (!token) $('.token-form').hidden = false;   // server may run --no-auth, so still try
link.connect();
