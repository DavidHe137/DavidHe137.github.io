// Global clock. ?t=<seconds> freezes it (SPEC §7 determinism): t stays constant, dt is 0,
// and every system must derive its state from t, not from accumulated dt.
export class Time {
	constructor(params) {
		this.frozen = params.has("t") ? Number(params.get("t")) : null;
		this.t = this.frozen ?? 0;
		this.dt = 0;
		this.frame = 0;
		this.real = 0; // wall-clock seconds since start (UI animations)
		this.realDt = 0;
		this._last = performance.now();
		this.speed = 1;
	}
	tick() {
		const now = performance.now();
		const raw = Math.min((now - this._last) / 1000, 0.1);
		this._last = now;
		this.realDt = raw;
		this.real += raw;
		this.frame++;
		if (this.frozen !== null) { this.dt = 0; this.t = this.frozen; return; }
		this.dt = raw * this.speed;
		this.t += this.dt;
	}
}
