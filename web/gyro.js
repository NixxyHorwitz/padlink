// Gyro -> analog stick.
//   aim  : rotation speed of the phone moves the stick (camera / aiming, like gyro aim on
//          Switch/Steam Deck). Turn the phone right -> stick right.
//   tilt : tilt angle from a calibrated neutral moves the stick (steering, marble games).
// Browsers only expose motion sensors on secure pages (HTTPS); iOS also needs a permission
// prompt from a tap.

const DEG = Math.PI / 180;

export class Gyro {
  constructor(opts, out) {
    this.opts = opts;        // live settings: gyroMode, gyroAxis, gyroSens, gyroInvX, gyroInvY
    this.out = out;          // (x, y) in -1..1, +y = up
    this.on = false;
    this.bias = [0, 0, 0];
    this.neutral = null;
    this.cal = null;
    this.sm = [0, 0];
    this.lastEvent = 0;
    this.handler = (e) => this.onMotion(e);
  }

  static get supported() { return typeof window.DeviceMotionEvent !== 'undefined'; }
  static get needsPermission() {
    return Gyro.supported && typeof DeviceMotionEvent.requestPermission === 'function';
  }
  // Must be called from a tap/click handler on iOS.
  static async requestPermission() {
    if (!Gyro.needsPermission) return true;
    try { return (await DeviceMotionEvent.requestPermission()) === 'granted'; } catch { return false; }
  }

  start() {
    if (this.on) return;
    this.on = true;
    this.calibrate();
    window.addEventListener('devicemotion', this.handler);
  }

  stop() {
    if (!this.on) return;
    this.on = false;
    window.removeEventListener('devicemotion', this.handler);
    this.sm = [0, 0];
    this.out(0, 0);
  }

  // Hold the phone the way you play and keep it still for ~half a second.
  calibrate() {
    this.cal = { n: 0, rate: [0, 0, 0], g: [0, 0, 0] };
  }

  get calibrating() { return !!this.cal; }

  angle() {
    const a = screen.orientation?.angle ?? window.orientation ?? 0;
    return ((a % 360) + 360) % 360;
  }

  // device (x right, y up, z out of the screen, in portrait) -> screen [right, up, out]
  toScreen(x, y, z) {
    switch (this.angle()) {
      case 90: return [-y, x, z];
      case 270: return [y, -x, z];
      case 180: return [-x, -y, z];
      default: return [x, y, z];
    }
  }

  onMotion(e) {
    this.lastEvent = performance.now();
    const rr = e.rotationRate;
    const ag = e.accelerationIncludingGravity;
    const rate = rr && rr.alpha != null ? [rr.beta, rr.gamma, rr.alpha] : null; // about device x, y, z
    const grav = ag && ag.x != null ? this.toScreen(ag.x, ag.y, ag.z) : null;

    if (this.cal) {
      const c = this.cal;
      c.n++;
      if (rate) for (let i = 0; i < 3; i++) c.rate[i] += rate[i];
      if (grav) for (let i = 0; i < 3; i++) c.g[i] += grav[i];
      if (c.n >= 30) {
        const avg = c.rate.map((v) => v / c.n);
        // only trust the bias if the phone was actually still
        this.bias = Math.hypot(...avg) < 6 ? avg : [0, 0, 0];
        const g = c.g.map((v) => v / c.n);
        // iOS reports gravity with the opposite sign of Android; while playing the screen
        // faces up/toward you, so up+out should be positive.
        const flip = g[1] + g[2] < 0 ? -1 : 1;
        const gs = g.map((v) => v * flip);
        this.neutral = { flip, roll: Math.atan2(gs[0], Math.hypot(gs[1], gs[2])), pitch: Math.atan2(gs[2], gs[1]) };
        this.cal = null;
      }
      this.emit(0, 0, 1);
      return;
    }

    const sens = this.opts.gyroSens || 1;
    let x = 0, y = 0;
    if (this.opts.gyroMode === 'tilt') {
      if (!grav || !this.neutral) return;
      const f = this.neutral.flip;
      const g = grav.map((v) => v * f);
      const roll = Math.atan2(g[0], Math.hypot(g[1], g[2]));
      const pitch = Math.atan2(g[2], g[1]);
      let dr = roll - this.neutral.roll;
      let dp = pitch - this.neutral.pitch;
      if (dp > Math.PI) dp -= 2 * Math.PI; else if (dp < -Math.PI) dp += 2 * Math.PI;
      const max = (30 / sens) * DEG;     // tilt for full deflection
      const dz = 1.5 * DEG;
      x = -soft(dr, dz) / max;           // right edge down -> steer right
      y = soft(dp, dz) / max;            // top edge away from you -> forward
      this.emit(x, y, 0.35);
    } else {
      if (!rate) return;
      const r = rate.map((v, i) => v - this.bias[i]);
      const [rRight, rUp, rOut] = this.toScreen(r[0], r[1], r[2]);  // deg/s about screen axes
      const full = 120 / sens;           // deg/s for full deflection
      const dz = 1.2;                    // ignore sensor noise
      const h = this.opts.gyroAxis === 'roll' ? -rOut : -rUp;
      x = soft(h, dz) / full;
      y = soft(rRight, dz) / full;       // top edge toward you = aim up
      this.emit(x, y, 0.6);
    }
  }

  emit(x, y, a) {
    if (this.opts.gyroInvX) x = -x;
    if (this.opts.gyroInvY) y = -y;
    x = Math.max(-1, Math.min(1, x));
    y = Math.max(-1, Math.min(1, y));
    this.sm[0] += (x - this.sm[0]) * a;
    this.sm[1] += (y - this.sm[1]) * a;
    const ox = Math.abs(this.sm[0]) < 0.004 ? 0 : this.sm[0];
    const oy = Math.abs(this.sm[1]) < 0.004 ? 0 : this.sm[1];
    this.out(ox, oy);
  }
}

function soft(v, dz) {
  const a = Math.abs(v) - dz;
  return a > 0 ? Math.sign(v) * a : 0;
}
