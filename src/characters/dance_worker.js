// Module Worker for createDanceAsync (dance.js): builds the whole-song dance plan off the main thread
// and posts back plain plan data (createDance(...).toData()). No DOM / three.js dependencies.
import { createDance } from "./dance.js";

self.onmessage = (e) => {
	try {
		const d = createDance({ ...(e.data?.opts || {}), debug: false });
		const data = d.toData();
		// root tracks are Float32Arrays (~0.7 MB per rat): transfer them instead of copying
		const transfer = Object.values(data.rats).map((r) => r.track?.buffer).filter((b) => b instanceof ArrayBuffer);
		self.postMessage({ ok: true, data }, [...new Set(transfer)]);
	} catch (err) {
		self.postMessage({ ok: false, error: String((err && err.stack) || err) });
	}
};
