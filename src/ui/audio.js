// §12 ambience: rain on the window + the pot's simmer, synthesised with WebAudio (no audio files, no
// licensing). Off by default behind a small toggle; the choice is remembered per browser.
export class Ambience {
	constructor() {
		this.on = false;
		this.btn = document.createElement("button");
		this.btn.className = "ambience";
		this.btn.type = "button";
		this.btn.setAttribute("aria-pressed", "false");
		this.btn.title = "Rain & simmer sound";
		this.btn.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9v6h4l5 4V5L8 9H4z" fill="currentColor"/><path class="w" d="M16 8.5c1.2 1 1.8 2.2 1.8 3.5s-.6 2.5-1.8 3.5M18.5 6c2 1.6 3 3.6 3 6s-1 4.4-3 6" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg><span>rain</span>`;
		this.btn.addEventListener("click", () => this.toggle());
		document.body.appendChild(this.btn);
		try { if (localStorage.getItem("ambience") === "1") this.btn.classList.add("hint"); } catch {}
	}
	toggle() {
		this.on ? this.stop() : this.start();
		try { localStorage.setItem("ambience", this.on ? "1" : "0"); } catch {}
	}
	start() {
		if (!this.ctx) this.build();
		this.ctx.resume();
		const now = this.ctx.currentTime;
		this.master.gain.cancelScheduledValues(now);
		this.master.gain.setTargetAtTime(0.55, now, 0.6);
		this.on = true;
		this.btn.classList.add("on");
		this.btn.setAttribute("aria-pressed", "true");
		this._tick();
	}
	stop() {
		this.on = false;
		this.btn.classList.remove("on");
		this.btn.setAttribute("aria-pressed", "false");
		if (this.ctx) this.master.gain.setTargetAtTime(0, this.ctx.currentTime, 0.4);
		clearTimeout(this._t);
	}
	noiseBuffer(seconds, color = "white") {
		const ctx = this.ctx, n = ctx.sampleRate * seconds, b = ctx.createBuffer(2, n, ctx.sampleRate);
		for (let c = 0; c < 2; c++) {
			const d = b.getChannelData(c);
			let last = 0;
			for (let i = 0; i < n; i++) {
				const w = Math.random() * 2 - 1;
				if (color === "brown") { last = (last + 0.02 * w) / 1.02; d[i] = last * 3.5; } else d[i] = w;
			}
		}
		return b;
	}
	build() {
		const ctx = (this.ctx = new (window.AudioContext || window.webkitAudioContext)());
		this.master = ctx.createGain();
		this.master.gain.value = 0;
		const comp = ctx.createDynamicsCompressor();
		this.master.connect(comp).connect(ctx.destination);
		// rain bed, heard through glass: band-limited noise with a slow swell
		const rain = ctx.createBufferSource();
		rain.buffer = this.noiseBuffer(4);
		rain.loop = true;
		const hp = ctx.createBiquadFilter(); hp.type = "highpass"; hp.frequency.value = 500;
		const lp = ctx.createBiquadFilter(); lp.type = "lowpass"; lp.frequency.value = 3200;
		const rg = ctx.createGain(); rg.gain.value = 0.16;
		const lfo = ctx.createOscillator(); lfo.frequency.value = 0.07;
		const lg = ctx.createGain(); lg.gain.value = 0.05;
		lfo.connect(lg).connect(rg.gain);
		rain.connect(hp).connect(lp).connect(rg).connect(this.master);
		rain.start(); lfo.start();
		// simmer: low brown-noise rumble
		const sim = ctx.createBufferSource();
		sim.buffer = this.noiseBuffer(3, "brown");
		sim.loop = true;
		const sl = ctx.createBiquadFilter(); sl.type = "lowpass"; sl.frequency.value = 380;
		const sg = ctx.createGain(); sg.gain.value = 0.22;
		sim.connect(sl).connect(sg).connect(this.master);
		sim.start();
		this.dropBuf = this.noiseBuffer(0.05);
	}
	// sparse droplet ticks on the glass + bubble pops from the pot
	_tick() {
		if (!this.on) return;
		const ctx = this.ctx, now = ctx.currentTime;
		const drop = ctx.createBufferSource(); drop.buffer = this.dropBuf;
		const bp = ctx.createBiquadFilter(); bp.type = "bandpass"; bp.frequency.value = 2500 + Math.random() * 4000; bp.Q.value = 4;
		const g = ctx.createGain(); g.gain.setValueAtTime(0.05 + Math.random() * 0.12, now); g.gain.exponentialRampToValueAtTime(0.0001, now + 0.03 + Math.random() * 0.03);
		const pan = ctx.createStereoPanner(); pan.pan.value = Math.random() * 1.6 - 0.8;
		drop.connect(bp).connect(g).connect(pan).connect(this.master);
		drop.start(now);
		if (Math.random() < 0.18) {
			const o = ctx.createOscillator(); o.type = "sine";
			const f0 = 180 + Math.random() * 220;
			o.frequency.setValueAtTime(f0, now); o.frequency.exponentialRampToValueAtTime(f0 * 2.4, now + 0.05);
			const og = ctx.createGain(); og.gain.setValueAtTime(0.0001, now); og.gain.exponentialRampToValueAtTime(0.06, now + 0.008); og.gain.exponentialRampToValueAtTime(0.0001, now + 0.07);
			o.connect(og).connect(this.master); o.start(now); o.stop(now + 0.08);
		}
		this._t = setTimeout(() => this._tick(), 25 + Math.random() * 90);
	}
}
