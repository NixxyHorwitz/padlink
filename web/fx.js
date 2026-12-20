// Haptics (phone vibration that imitates a real gamepad) and ambient light vignette.

export class Haptics {
  constructor() {
    this.supported = typeof navigator.vibrate === 'function';
    this.enabled = true;
    this.strength = 0.8;
    this.level = 0;      // current rumble level 0..1
    this.timer = 0;
  }

  vib(p) {
    if (!this.supported || !this.enabled) return;
    try { navigator.vibrate(p); } catch { /* ignore */ }
  }

  // Short "click" of a physical button. Skipped while rumbling so the rumble keeps going.
  tap(ms = 12) {
    if (this.level > 0) return;
    this.vib(Math.max(4, Math.round(ms * (0.35 + this.strength * 0.85))));
  }

  pattern(arr) {
    if (this.level > 0) return;
    this.vib(arr.map((v) => Math.round(v * (0.5 + this.strength * 0.5))));
  }

  // Game rumble. Phones only have on/off motors, so intensity is emulated with PWM:
  // the large (low-frequency) motor gets a slow heavy pulse, the small motor a fast buzz.
  rumble(large, small) {
    const l = large / 255, s = small / 255;
    const lvl = Math.min(1, Math.max(l, s * 0.75));
    if (lvl <= 0.02) { this.stop(); return; }
    const heavy = l + s > 0 ? l / (l + s) : 1;
    this.period = Math.round(24 + 36 * heavy); // 24ms buzz .. 60ms thump
    this.level = lvl;
    clearTimeout(this.timer);
    this.run();
  }

  run() {
    if (this.level <= 0) return;
    const lvl = this.level * (0.25 + this.strength * 0.75);
    const period = this.period;
    let seq;
    let on = Math.round(period * lvl);
    if (on >= period - 4) seq = [1000];
    else {
      on = Math.max(on, 10);
      const off = Math.max(period - on, 4);
      seq = [];
      for (let t = 0; t < 1000; t += on + off) seq.push(on, off);
    }
    this.vib(seq);
    this.timer = setTimeout(() => this.run(), 950);
  }

  stop() {
    clearTimeout(this.timer);
    if (this.level > 0) { this.level = 0; this.vib(0); }
  }
}

const GRADIENTS = {
  all:    (c) => `radial-gradient(ellipse 80% 80% at 50% 50%, transparent 50%, ${c} 100%)`,
  left:   (c) => `radial-gradient(ellipse 50% 95% at 0% 50%, ${c}, transparent 72%)`,
  right:  (c) => `radial-gradient(ellipse 50% 95% at 100% 50%, ${c}, transparent 72%)`,
  top:    (c) => `radial-gradient(ellipse 95% 55% at 50% 0%, ${c}, transparent 72%)`,
  bottom: (c) => `radial-gradient(ellipse 95% 55% at 50% 100%, ${c}, transparent 72%)`,
  tl:     (c) => `radial-gradient(ellipse 45% 75% at 0% 0%, ${c}, transparent 72%)`,
  tr:     (c) => `radial-gradient(ellipse 45% 75% at 100% 0%, ${c}, transparent 72%)`,
};

export class Ambient {
  constructor(root) {
    this.root = root;
    this.enabled = true;
    this.layers = new Map();
  }

  paint(el, color, side) {
    el.style.background = (GRADIENTS[side] || GRADIENTS.all)(color);
    el.style.boxShadow = side === 'all' ? `inset 0 0 14vh 1vh ${color}` : '';
  }

  setEnabled(on) {
    this.enabled = on;
    this.root.classList.toggle('off', !on);
  }

  // One-shot light burst. Opacity animations run on the compositor, so this is cheap.
  flash(color, { side = 'all', intensity = 0.6, dur = 420, rise = false } = {}) {
    if (!this.enabled) return;
    const flashes = this.root.querySelectorAll('.vig.fx');
    if (flashes.length > 10) flashes[0].remove();
    const el = document.createElement('div');
    el.className = 'vig fx';
    this.paint(el, color, side);
    this.root.append(el);
    const frames = rise
      ? [{ opacity: 0 }, { opacity: intensity, offset: 0.3 }, { opacity: 0 }]
      : [{ opacity: intensity }, { opacity: 0 }];
    el.animate(frames, { duration: dur, easing: 'cubic-bezier(.2,.7,.3,1)' }).onfinish = () => el.remove();
  }

  // Persistent light whose opacity follows a value (triggers, rumble, link state).
  layer(name, color, side = 'all') {
    let el = this.layers.get(name);
    if (!el) {
      el = document.createElement('div');
      el.className = 'vig persist';
      this.root.prepend(el);
      this.layers.set(name, el);
    }
    if (el.dataset.color !== color || el.dataset.side !== side) {
      el.dataset.color = color;
      el.dataset.side = side;
      this.paint(el, color, side);
    }
    return el;
  }

  set(name, value) {
    const el = this.layers.get(name);
    if (el) el.style.opacity = value.toFixed(3);
  }

  breathe(name, on, { lo = 0.08, hi = 0.4, period = '3.2s' } = {}) {
    const el = this.layers.get(name);
    if (!el) return;
    el.style.setProperty('--lo', lo);
    el.style.setProperty('--hi', hi);
    el.style.setProperty('--period', period);
    el.classList.toggle('breathe', on);
    if (!on) el.style.opacity = '0';
  }
}
