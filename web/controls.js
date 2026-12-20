// Multi-touch routing: every pointer is bound to the control it first touched.
// Face buttons allow sliding from one to another (like rolling a thumb on a real pad).
//
// Each analog stick is the sum of up to three sources, mixed in compose():
//   touch stick  (floating stick in its zone)
//   look pad     (right side of the screen as a touchpad, finger speed -> stick)
//   gyro         (phone rotation / tilt, fed from gyro.js)
import { BTN } from './net.js';

const DPAD_SECTORS = [
  BTN.DPAD_RIGHT,
  BTN.DPAD_RIGHT | BTN.DPAD_DOWN,
  BTN.DPAD_DOWN,
  BTN.DPAD_DOWN | BTN.DPAD_LEFT,
  BTN.DPAD_LEFT,
  BTN.DPAD_LEFT | BTN.DPAD_UP,
  BTN.DPAD_UP,
  BTN.DPAD_UP | BTN.DPAD_RIGHT,
];

const LOOK_WINDOW = 50;   // ms of finger history used to measure swipe speed
const LOOK_FULL = 3;      // swipe speed (screen heights / s) that gives full deflection at sensitivity 1

const clamp = (v, a, b) => Math.min(b, Math.max(a, v));

export class Controls {
  constructor(root, link, hooks, opts) {
    this.root = root;
    this.link = link;
    this.s = link.state;
    this.h = hooks;
    this.opts = opts;               // live settings object
    this.ptr = new Map();           // pointerId -> binding
    this.count = new Map();         // button name -> number of fingers on it
    this.src = {
      L: { tx: 0, ty: 0, lx: 0, ly: 0, gx: 0, gy: 0 },
      R: { tx: 0, ty: 0, lx: 0, ly: 0, gx: 0, gy: 0 },
    };
    this.lookP = null;
    this.dpad = root.querySelector('[data-ctl=dpad]');
    this.arms = [...this.dpad.querySelectorAll('.arm')];
    this.cluster = root.querySelector('[data-ctl=face]');
    this.faces = [...this.cluster.querySelectorAll('.face')];
    this.lookTick = this.lookTick.bind(this);

    root.addEventListener('pointerdown', (e) => this.down(e));
    root.addEventListener('pointermove', (e) => this.move(e));
    root.addEventListener('pointerup', (e) => this.up(e));
    root.addEventListener('pointercancel', (e) => this.up(e));
    root.addEventListener('lostpointercapture', (e) => this.up(e));
    root.addEventListener('contextmenu', (e) => e.preventDefault());
  }

  // A contact much larger than a thumb tip is a palm or gripping finger: ignore it.
  isPalm(e) {
    return e.pointerType === 'touch' && Math.max(e.width || 0, e.height || 0) > innerHeight * 0.2;
  }

  // Any finger currently down on the right half of the screen (used to gate gyro).
  rightHeld() {
    for (const p of this.ptr.values()) if (p.right) return true;
    return false;
  }

  down(e) {
    const el = e.target.closest('[data-ctl]');
    if (!el || !this.root.contains(el)) return;
    e.preventDefault();
    if (this.isPalm(e)) return;
    let kind = el.dataset.ctl;
    const p = { kind, el, right: e.clientX > innerWidth / 2 };
    if (kind === 'face') {          // landed in a gap of the ABXY circle
      p.kind = kind = 'btn';
      p.group = 'face';
    } else if (kind === 'btn') p.group = el.dataset.group;

    if (kind === 'stick' || kind === 'look') {
      for (const q of this.ptr.values()) if (q.el === el) return; // one finger per stick
    }
    this.ptr.set(e.pointerId, p);
    try { this.root.setPointerCapture(e.pointerId); } catch { /* ignore */ }

    if (kind === 'btn') {
      p.els = p.group === 'face' ? this.faceTargets(e.clientX, e.clientY) : [el];
      p.els.forEach((b) => this.press(b));
    } else if (kind === 'stick') this.stickStart(p, e);
    else if (kind === 'look') this.lookStart(p, e);
    else if (kind === 'dpad') { p.dir = 0; this.dpadMove(p, e); }
    else if (kind === 'trigger') { p.v = 0; this.trigMove(p, e); }
  }

  move(e) {
    const p = this.ptr.get(e.pointerId);
    if (!p) return;
    if (p.kind === 'btn') {
      if (p.group !== 'face') return;
      // Rolling the thumb across ABXY: follow it, but only while it stays on the cluster.
      const hit = document.elementFromPoint(e.clientX, e.clientY);
      if (!hit || !this.cluster.contains(hit)) return;
      const next = this.faceTargets(e.clientX, e.clientY);
      for (const b of p.els) if (!next.includes(b)) this.release(b);
      for (const b of next) if (!p.els.includes(b)) this.press(b);
      p.els = next;
    } else if (p.kind === 'stick') this.stickMove(p, e);
    else if (p.kind === 'look') this.lookMove(p, e);
    else if (p.kind === 'dpad') this.dpadMove(p, e);
    else if (p.kind === 'trigger') this.trigMove(p, e);
  }

  up(e) {
    const p = this.ptr.get(e.pointerId);
    if (!p) return;
    this.ptr.delete(e.pointerId);
    this.end(p);
  }

  end(p) {
    if (p.kind === 'btn') p.els.forEach((b) => this.release(b));
    else if (p.kind === 'stick') this.stickEnd(p);
    else if (p.kind === 'look') this.lookEnd(p);
    else if (p.kind === 'dpad') this.setDpad(p, 0);
    else if (p.kind === 'trigger') this.setTrig(p, 0);
  }

  releaseAll() {
    for (const p of this.ptr.values()) this.end(p);
    this.ptr.clear();
  }

  // ---------------------------------------------------------------- stick mixer
  compose(side) {
    const s = this.src[side];
    let x = s.tx + s.lx + s.gx;
    let y = s.ty + s.ly + s.gy;           // +y = up (XInput)
    let m = Math.hypot(x, y);
    if (m > 1) { x /= m; y /= m; m = 1; }
    // Games ignore roughly the inner 20-25% of a stick. Start the output just past that
    // so the smallest thumb movement already does something in game.
    const adz = this.opts.adz || 0;
    if (m > 0.002 && adz > 0) {
      const k = (adz + (1 - adz) * m) / m;
      x *= k; y *= k;
    }
    const X = Math.round(clamp(x, -1, 1) * 32767);
    const Y = Math.round(clamp(y, -1, 1) * 32767);
    if (side === 'L') {
      if (X === this.s.lx && Y === this.s.ly) return;
      this.s.lx = X; this.s.ly = Y;
    } else {
      if (X === this.s.rx && Y === this.s.ry) return;
      this.s.rx = X; this.s.ry = Y;
    }
    this.link.markDirty();
  }

  setGyro(side, x, y) {
    const s = this.src[side];
    if (s.gx === x && s.gy === y) return;
    s.gx = x; s.gy = y;
    this.compose(side);
  }

  // ---------------------------------------------------------------- buttons
  // Nearest face button; when the thumb sits in the gap right between two, press both
  // (A+B chord with one thumb, like on a physical pad).
  faceTargets(x, y) {
    const ranked = this.faces.map((f) => {
      const r = f.getBoundingClientRect();
      return { f, d: Math.hypot(x - (r.left + r.width / 2), y - (r.top + r.height / 2)), size: r.width };
    }).sort((a, b) => a.d - b.d);
    const [a, b] = ranked;
    const inGap = a.d > a.size * 0.5;
    if (inGap && b.d - a.d < a.size * 0.22) return [a.f, b.f];
    return [a.f];
  }

  press(el) {
    const name = el.dataset.btn;
    const n = (this.count.get(name) || 0) + 1;
    this.count.set(name, n);
    if (n > 1) return;
    this.s.buttons |= BTN[name];
    el.classList.add('on');
    this.link.markDirty();
    this.h.press(name, el);
  }

  release(el) {
    const name = el.dataset.btn;
    const n = (this.count.get(name) || 0) - 1;
    if (n > 0) { this.count.set(name, n); return; }
    this.count.delete(name);
    this.s.buttons &= ~BTN[name];
    el.classList.remove('on');
    this.link.markDirty();
    this.h.release(name, el);
  }

  // ---------------------------------------------------------------- sticks
  // Floating stick: the center is where the thumb lands. Full deflection needs only a
  // short drag (stickSens), and if the thumb keeps going past the edge the center is
  // dragged along, so reversing direction responds immediately.
  stickStart(p, e) {
    const zone = p.el;
    p.side = zone.dataset.side;
    p.base = zone.querySelector('.stick-base');
    p.knob = zone.querySelector('.stick-knob');
    p.zr = zone.getBoundingClientRect();
    p.ox = e.clientX;
    p.oy = e.clientY;
    const size = p.base.offsetWidth;
    p.R = (size * 0.4) / (this.opts.stickSens || 1);   // input travel for full deflection
    p.Rv = size * 0.36;                                   // visual knob travel
    p.edge = false;
    p.base.classList.add('active');
    this.placeBase(p);
    this.stickMove(p, e);
  }

  placeBase(p) {
    p.base.style.left = `${p.ox - p.zr.left}px`;
    p.base.style.top = `${p.oy - p.zr.top}px`;
  }

  stickMove(p, e) {
    const R = p.R;
    let nx = (e.clientX - p.ox) / R;
    let ny = (e.clientY - p.oy) / R;
    let m = Math.hypot(nx, ny);
    if (m > 1) {
      nx /= m; ny /= m;
      if (m > 1.25) {               // thumb ran past the edge: drag the center along
        p.ox = e.clientX - nx * R;
        p.oy = e.clientY - ny * R;
        this.placeBase(p);
      }
      m = 1;
    }
    p.knob.style.transform = `translate(${nx * p.Rv}px, ${ny * p.Rv}px)`;

    const dz = this.opts.deadzone;
    let ox = 0, oy = 0;
    if (m > dz) {
      const k = (m - dz) / (1 - dz) / m;
      ox = nx * k;
      oy = ny * k;
    }
    const s = this.src[p.side];
    s.tx = ox;
    s.ty = -oy;                     // screen down = stick down
    this.compose(p.side);

    if (m >= 0.98 && !p.edge) { p.edge = true; this.h.stickEdge(p.side); }
    else if (m < 0.85) p.edge = false;
  }

  stickEnd(p) {
    p.base.classList.remove('active');
    p.base.style.left = '';
    p.base.style.top = '';
    p.knob.style.transform = '';
    const s = this.src[p.side];
    s.tx = 0; s.ty = 0;
    this.compose(p.side);
  }

  // ---------------------------------------------------------------- look pad
  // Right side of the screen acts like a laptop touchpad for the camera: swipe speed
  // becomes right-stick deflection, so a quick flick turns fast and a held finger stops.
  lookStart(p, e) {
    p.side = 'R';
    p.base = p.el.querySelector('.look-dot');
    p.zr = p.el.getBoundingClientRect();
    p.hist = [[performance.now(), e.clientX, e.clientY]];
    p.vx = 0; p.vy = 0;
    p.base.classList.add('active');
    this.lookDot(p, e);
    this.lookP = p;
    if (!this.lookRaf) this.lookRaf = requestAnimationFrame(this.lookTick);
  }

  lookDot(p, e) {
    p.base.style.left = `${e.clientX - p.zr.left}px`;
    p.base.style.top = `${e.clientY - p.zr.top}px`;
  }

  lookMove(p, e) {
    const evs = e.getCoalescedEvents ? e.getCoalescedEvents() : [];
    const now = performance.now();
    if (evs.length > 1) {
      // keep the high-rate samples; their timeStamp shares performance.now()'s clock
      for (const c of evs) p.hist.push([Math.min(c.timeStamp || now, now), c.clientX, c.clientY]);
    } else p.hist.push([now, e.clientX, e.clientY]);
    this.lookDot(p, e);
  }

  lookTick() {
    this.lookRaf = 0;
    const p = this.lookP;
    if (!p) return;
    const now = performance.now();
    const h = p.hist;
    while (h.length > 1 && h[0][0] < now - LOOK_WINDOW) h.shift();
    let tx = 0, ty = 0;
    const last = h[h.length - 1];
    if (h.length > 1 && now - last[0] < LOOK_WINDOW) {
      const first = h[0];
      const dt = Math.max(now - first[0], 16);
      // screen heights per second, so it feels the same on every phone
      // full deflection at LOOK_FULL screen heights per second (x sensitivity)
      const k = (1000 / innerHeight / dt) * (this.opts.lookSens || 1) / LOOK_FULL;
      tx = (last[1] - first[1]) * k;
      ty = (last[2] - first[2]) * k;
    }
    p.vx += (tx - p.vx) * 0.55;
    p.vy += (ty - p.vy) * 0.55;
    if (Math.abs(p.vx) < 0.01) p.vx = 0;
    if (Math.abs(p.vy) < 0.01) p.vy = 0;
    const s = this.src.R;
    s.lx = clamp(p.vx, -1, 1);
    s.ly = clamp(-p.vy, -1, 1);
    this.compose('R');
    this.lookRaf = requestAnimationFrame(this.lookTick);
  }

  lookEnd(p) {
    if (this.lookP === p) this.lookP = null;
    cancelAnimationFrame(this.lookRaf);
    this.lookRaf = 0;
    p.base.classList.remove('active');
    p.base.style.left = '';
    p.base.style.top = '';
    const s = this.src.R;
    s.lx = 0; s.ly = 0;
    this.compose('R');
  }

  // ---------------------------------------------------------------- d-pad
  dpadMove(p, e) {
    const r = this.dpad.getBoundingClientRect();
    const dx = e.clientX - (r.left + r.width / 2);
    const dy = e.clientY - (r.top + r.height / 2);
    let dir = 0;
    if (Math.hypot(dx, dy) > r.width * 0.09) {
      const sector = (Math.round(Math.atan2(dy, dx) / (Math.PI / 4)) + 8) % 8;
      dir = DPAD_SECTORS[sector];
    }
    this.setDpad(p, dir);
  }

  setDpad(p, dir) {
    const prev = p.dir || 0;
    if (dir === prev) return;
    p.dir = dir;
    this.s.buttons = (this.s.buttons & ~0x000f) | dir;
    for (const a of this.arms) a.classList.toggle('on', (dir & +a.dataset.bit) !== 0);
    this.link.markDirty();
    this.h.dpad(dir, prev);
  }

  // ---------------------------------------------------------------- triggers
  trigMove(p, e) {
    const r = p.el.getBoundingClientRect();
    const frac = (e.clientY - r.top) / r.height;
    this.setTrig(p, clamp(0.35 + frac, 0.35, 1));   // lower ~2/3 = full pull
  }

  setTrig(p, v) {
    const prev = p.v || 0;
    if (Math.abs(v - prev) < 0.004 && v !== 0) return;
    p.v = v;
    const val = Math.round(v * 255);
    const side = p.el.dataset.side;
    if (side === 'L') this.s.lt = val; else this.s.rt = val;
    p.el.querySelector('.fill').style.transform = `scaleY(${v})`;
    p.el.classList.toggle('on', v > 0);
    this.link.markDirty();
    this.h.trigger(side, v, prev);
  }
}
