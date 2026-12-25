// Dynamic resolution: given the average frame time of the last window, the scale to render at next.
// A change reallocates the render targets (a small visible pop), so: a wide band, down fast, up slowly.
//   down   two slow windows in a row (> 20 ms; one alone is a hiccup) step toward the scale that would hit 60 Hz (pixel
//          cost ~ scale^2), at most 0.15 per step: a frame that just misses the screen's beat takes 33 ms, twice what the
//          pixels cost, so the first guess is always too low
//   up     a step of 0.1 after 10 s of full speed. "Full speed" is the screen's own rate: asking for less than 13 ms, as
//          this did, a 60 Hz screen never went up again after one hiccup during the load. A step up that turns out too
//          slow is taken back, and the wait before the next try doubles.
//   capped two steps down that together change nothing mean the pixels are not what is slow (a phone in low power mode shows
//          30 frames a second whatever it draws; or the CPU is the limit): back to full sharpness, and that pace is accepted
//   floor  still slow at the lowest scale: the sharpest one that was as good as that (a blocky picture that runs no better
//          helps nobody), and that pace is accepted
// Cheaper than pixels, and so switched with the first step down: how often the contact shade is drawn (main.js); below 0.7
// two samples per pixel instead of four, a third of what a phone moves per pixel (lean.js).
export function makeDynres({ top = 1, min = 0.5 } = {}) {
	let floorMs = 20, seen = [], slow = 0, upAt = 0, wait = 10000, tried = false; // seen: [scale, ms] on the way down
	const settle = ([s, ms], now) => { floorMs = Math.max(20, ms * 1.2); seen = []; slow = 0; upAt = now + wait; return s; };
	return (avg, scale, now) => {
		if (avg > floorMs) {
			if (++slow < 2 && !tried) return scale;
			if (tried) { wait = Math.min(wait * 2, 320000); tried = false; } // the last step up was too much
			seen.push([scale, avg]); upAt = now + wait;
			if (seen.length > 2 && avg < 60 && avg > seen[0][1] * 0.87) return settle([seen[0][0], avg], now);
			if (scale > min) return Math.max(min, Math.round(Math.max(scale - 0.15, Math.min(scale - 0.05, scale * Math.sqrt(16.7 / avg))) * 20) / 20);
			const best = seen.find((s) => s[1] <= avg * 1.15); // (the sharpest is first)
			return best[0] > scale ? settle(best, now) : (seen.pop(), scale);
		}
		slow = 0;
		if (scale < top && now > upAt) { seen = []; upAt = now + wait; tried = true; return Math.min(top, Math.round((scale + 0.1) * 20) / 20); }
		if (tried && now > upAt - wait + 5000) tried = false; // it held
		return scale;
	};
}
