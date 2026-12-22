// Dynamic resolution: given the average frame time of the last window, the scale to render at next.
// A change reallocates the render targets (a small visible pop), so: a wide band, down fast, up slowly.
//   down   a slow window (> 20 ms) steps straight toward the scale that would hit 60 Hz (pixel cost ~ scale^2), at most
//          0.25 per step
//   up     a step of 0.1 after 20 s of full speed. "Full speed" is the screen's own rate: asking for less than 13 ms, as
//          this did, a 60 Hz screen never went up again after one hiccup during the load. A step up that turns out too
//          slow is taken back, and the wait before the next try doubles.
//   capped two steps down that change nothing mean the pixels are not what is slow (a phone in low power mode shows 30
//          frames a second whatever it draws; or the CPU is the limit): back to full sharpness, and that pace is accepted
export function makeDynres({ top = 1, min = 0.5 } = {}) {
	let floorMs = 20, before = 0, last = 0, useless = 0, start = top, upAt = 0, wait = 20000, tried = false;
	return (avg, scale, now) => {
		if (avg > floorMs) {
			if (tried) { wait = Math.min(wait * 2, 320000); tried = false; } // the last step up was too much
			if (!before) start = scale;
			else if (scale < last) useless = avg > before * 0.93 ? useless + 1 : 0; // (at the floor nothing was stepped)
			if (useless >= 2 && avg < 60) { floorMs = avg * 1.2; before = 0; useless = 0; upAt = now + wait; return start; }
			before = avg; last = scale; upAt = now + wait;
			return Math.max(min, Math.round(Math.max(scale - 0.25, Math.min(scale - 0.05, scale * Math.sqrt(16.7 / avg))) * 20) / 20);
		}
		before = 0; useless = 0;
		if (scale < top && now > upAt) { upAt = now + wait; tried = true; return Math.min(top, Math.round((scale + 0.1) * 20) / 20); }
		if (tried && now > upAt - wait + 5000) tried = false; // it held
		return scale;
	};
}
