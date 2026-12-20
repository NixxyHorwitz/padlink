// Direct phone -> PC link over WebSocket (LAN). Binary state packets, see server/protocol.py.

export const BTN = {
  DPAD_UP: 0x0001, DPAD_DOWN: 0x0002, DPAD_LEFT: 0x0004, DPAD_RIGHT: 0x0008,
  START: 0x0010, BACK: 0x0020, LEFT_THUMB: 0x0040, RIGHT_THUMB: 0x0080,
  LEFT_SHOULDER: 0x0100, RIGHT_SHOULDER: 0x0200, GUIDE: 0x0400,
  A: 0x1000, B: 0x2000, X: 0x4000, Y: 0x8000,
};

const MIN_INTERVAL = 8;    // ms between state packets (~120 Hz max)
const KEEPALIVE = 100;     // ms, also feeds the server failsafe
const PING_EVERY = 1000;

export class Link extends EventTarget {
  constructor(token) {
    super();
    this.token = token || '';
    this.state = { buttons: 0, lt: 0, rt: 0, lx: 0, ly: 0, rx: 0, ry: 0 };
    this.seq = 0;
    this.view = new DataView(new ArrayBuffer(14));
    this.ws = null;
    this.status = 'idle';
    this.lastSend = 0;
    this.pending = 0;
    this.backoff = 500;
    this.fails = 0;
    this.pingId = 0;
    this.pingSent = new Map();
    this.rtt = null;
  }

  emit(type, detail) { this.dispatchEvent(new CustomEvent(type, { detail })); }

  setStatus(s) {
    if (this.status === s) return;
    this.status = s;
    this.emit('status', s);
  }

  get online() { return this.status === 'online'; }

  connect() {
    clearTimeout(this.retryT);
    const scheme = location.protocol === 'https:' ? 'wss' : 'ws';
    const url = `${scheme}://${location.host}/ws?t=${encodeURIComponent(this.token)}`;
    this.setStatus('connecting');
    let ws;
    try { ws = new WebSocket(url); } catch { this.scheduleRetry(); return; }
    ws.binaryType = 'arraybuffer';
    this.ws = ws;
    ws.onopen = () => { this.backoff = 500; this.fails = 0; };
    ws.onmessage = (ev) => this.onMessage(ev);
    ws.onclose = () => {
      if (this.ws !== ws) return;
      this.ws = null;
      clearInterval(this.keepT);
      clearInterval(this.pingT);
      if (this.status === 'full') { this.scheduleRetry(3000); return; }
      this.setStatus('offline');
      this.fails++;
      this.checkDenied().then((denied) => {
        if (denied) this.setStatus('denied');
        else this.scheduleRetry();
      });
    };
  }

  scheduleRetry(delay) {
    clearTimeout(this.retryT);
    const d = delay ?? this.backoff;
    this.backoff = Math.min(this.backoff * 1.6, 3000);
    this.retryT = setTimeout(() => this.connect(), d);
  }

  async checkDenied() {
    if (this.fails < 2) return false;
    try {
      const r = await fetch(`/ws?t=${encodeURIComponent(this.token)}`, { cache: 'no-store' });
      return r.status === 403;
    } catch { return false; }
  }

  setToken(t) {
    this.token = t;
    this.fails = 0;
    this.backoff = 500;
    if (this.ws) { const w = this.ws; this.ws = null; w.close(); }
    this.connect();
  }

  onMessage(ev) {
    if (ev.data instanceof ArrayBuffer) {
      const u8 = new Uint8Array(ev.data);
      if (u8[0] === 0x03) {
        const t0 = this.pingSent.get(u8[1]);
        if (t0 !== undefined) {
          this.pingSent.delete(u8[1]);
          const d = performance.now() - t0;
          this.rtt = this.rtt == null ? d : this.rtt * 0.7 + d * 0.3;
          this.emit('ping', Math.round(this.rtt));
        }
      }
      return;
    }
    let msg;
    try { msg = JSON.parse(ev.data); } catch { return; }
    switch (msg.t) {
      case 'hello':
        this.setStatus('online');
        this.emit('hello', msg);
        this.sendNow();
        this.keepT = setInterval(() => {
          if (performance.now() - this.lastSend >= KEEPALIVE - 10) this.sendNow();
        }, KEEPALIVE);
        this.pingT = setInterval(() => this.ping(), PING_EVERY);
        this.ping();
        break;
      case 'rumble': this.emit('rumble', msg); break;
      case 'failsafe': this.emit('failsafe', msg); break;
      case 'full': this.setStatus('full'); break;
    }
  }

  // Call after changing this.state; coalesces to at most one packet per MIN_INTERVAL.
  markDirty() {
    if (!this.online) return;
    const dt = performance.now() - this.lastSend;
    if (dt >= MIN_INTERVAL) this.sendNow();
    else if (!this.pending) {
      this.pending = setTimeout(() => { this.pending = 0; this.sendNow(); }, MIN_INTERVAL - dt);
    }
  }

  sendNow() {
    const ws = this.ws;
    if (!ws || ws.readyState !== 1) return;
    // On a congested link, don't queue stale state; keepalive will send the latest.
    if (ws.bufferedAmount > 256) return;
    const s = this.state, v = this.view;
    this.seq = (this.seq + 1) & 0xff;
    v.setUint8(0, 0x01);
    v.setUint8(1, this.seq);
    v.setUint16(2, s.buttons, true);
    v.setUint8(4, s.lt);
    v.setUint8(5, s.rt);
    v.setInt16(6, s.lx, true);
    v.setInt16(8, s.ly, true);
    v.setInt16(10, s.rx, true);
    v.setInt16(12, s.ry, true);
    ws.send(v.buffer.slice(0));
    this.lastSend = performance.now();
  }

  ping() {
    const ws = this.ws;
    if (!ws || ws.readyState !== 1) return;
    this.pingId = (this.pingId + 1) & 0xff;
    this.pingSent.set(this.pingId, performance.now());
    if (this.pingSent.size > 8) this.pingSent.delete(this.pingSent.keys().next().value);
    ws.send(new Uint8Array([0x02, this.pingId]));
  }
}
