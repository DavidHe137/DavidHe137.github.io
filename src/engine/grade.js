// Colour grade baked into a 3D LUT (display-referred sRGB in, sRGB out).
// The grade is authored here as a function so it is reproducible; a .cube can replace it later
// via loadCubeLUT(). Look: feature-film warm interior vs cool city — cool lifted blacks,
// warm amber highlights, gentle S-curve, mid-tone saturation, highlight rolloff.
import * as THREE from "three";

export const GRADE = {
	lift: [0.012, 0.016, 0.03], // cool, slightly lifted blacks
	gain: [1.03, 1.0, 0.95], // warm highlights
	shadowTint: [-0.02, 0.0, 0.035],
	highlightTint: [0.035, 0.012, -0.03],
	contrast: 1.08,
	pivot: 0.42,
	saturation: 1.06,
	shadowDesat: 0.25,
};

function grade(r, g, b, G = GRADE) {
	const L0 = 0.2126 * r + 0.7152 * g + 0.0722 * b;
	// split tone by luminance
	const sh = Math.max(0, 1 - L0 / 0.45) ** 2, hi = Math.max(0, (L0 - 0.5) / 0.5) ** 1.5;
	r += G.shadowTint[0] * sh + G.highlightTint[0] * hi;
	g += G.shadowTint[1] * sh + G.highlightTint[1] * hi;
	b += G.shadowTint[2] * sh + G.highlightTint[2] * hi;
	// lift / gain
	r = G.lift[0] + r * (G.gain[0] - G.lift[0]);
	g = G.lift[1] + g * (G.gain[1] - G.lift[1]);
	b = G.lift[2] + b * (G.gain[2] - G.lift[2]);
	// contrast around pivot with soft shoulder/toe
	const s = (x) => {
		const y = G.pivot + (x - G.pivot) * G.contrast;
		return y < 0.05 ? 0.05 * Math.tanh(y / 0.05) * 0.95 + 0.0025 * (y > 0) : y > 0.95 ? 0.95 + 0.05 * Math.tanh((y - 0.95) / 0.05) : y;
	};
	r = s(r); g = s(g); b = s(b);
	// saturation: boost mids, pull deep shadows toward neutral-cool
	const L = 0.2126 * r + 0.7152 * g + 0.0722 * b;
	const sat = G.saturation * (1 - G.shadowDesat * Math.max(0, 1 - L / 0.18));
	r = L + (r - L) * sat; g = L + (g - L) * sat; b = L + (b - L) * sat;
	// hue-selective vibrance (framing A/B): lift saturated yellows (yolks, lit egg) and nudge them from orange toward
	// sunny yellow, without touching pale coats, walls or the butcher block (gated by saturation, masked by hue)
	if (G.hueVibrance) [r, g, b] = hueVibrance(r, g, b, G.hueVibrance);
	return [Math.min(1, Math.max(0, r)), Math.min(1, Math.max(0, g)), Math.min(1, Math.max(0, b))];
}

function hueVibrance(r, g, b, { center = 44, width = 18, amount = 0.6, satGate = [0.3, 0.45], hueShift = 5 } = {}) {
	const mx = Math.max(r, g, b), mn = Math.min(r, g, b), d = mx - mn;
	if (d <= 1e-5 || mx <= 0) return [r, g, b];
	let h = mx === r ? ((g - b) / d) % 6 : mx === g ? (b - r) / d + 2 : (r - g) / d + 4;
	h = (h * 60 + 360) % 360;
	let s = d / mx;
	const v = mx;
	const dh = Math.min(Math.abs(h - center), 360 - Math.abs(h - center));
	const hueMask = Math.max(0, 1 - (dh / width) ** 2);
	const t = Math.min(1, Math.max(0, (s - satGate[0]) / (satGate[1] - satGate[0])));
	const m = hueMask * t * t * (3 - 2 * t);
	if (m <= 0) return [r, g, b];
	s = s + amount * m * (1 - s) * 0.5; // soft lift toward full saturation (never clips)
	h = (h + hueShift * m) % 360;
	const c = v * s, x = c * (1 - Math.abs(((h / 60) % 2) - 1)), o = v - c;
	const [R, G2, B] = h < 60 ? [c, x, 0] : h < 120 ? [x, c, 0] : h < 180 ? [0, c, x] : h < 240 ? [0, x, c] : h < 300 ? [x, 0, c] : [c, 0, x];
	return [R + o, G2 + o, B + o];
}

export function makeGradeLUT(size = 32, G = GRADE) {
	G = { ...GRADE, ...G };
	const data = new Uint8Array(size * size * size * 4);
	let i = 0;
	for (let z = 0; z < size; z++) for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
		const [r, g, b] = grade(x / (size - 1), y / (size - 1), z / (size - 1), G);
		data[i++] = Math.round(r * 255); data[i++] = Math.round(g * 255); data[i++] = Math.round(b * 255); data[i++] = 255;
	}
	const t = new THREE.Data3DTexture(data, size, size, size);
	t.format = THREE.RGBAFormat;
	t.type = THREE.UnsignedByteType;
	t.minFilter = t.magFilter = THREE.LinearFilter;
	t.wrapS = t.wrapT = t.wrapR = THREE.ClampToEdgeWrapping;
	t.unpackAlignment = 1;
	t.needsUpdate = true;
	return t;
}

// Optional: load a .cube LUT (e.g. graded in Resolve) to replace the procedural grade.
export async function loadCubeLUT(url) {
	const txt = await (await fetch(url)).text();
	let size = 0; const vals = [];
	for (const line of txt.split("\n")) {
		const l = line.trim();
		if (!l || l.startsWith("#")) continue;
		if (l.startsWith("LUT_3D_SIZE")) size = Number(l.split(/\s+/)[1]);
		else if (/^[\d.\-]/.test(l)) vals.push(...l.split(/\s+/).map(Number));
	}
	const data = new Uint8Array(size ** 3 * 4);
	for (let i = 0; i < size ** 3; i++) { data[i * 4] = vals[i * 3] * 255; data[i * 4 + 1] = vals[i * 3 + 1] * 255; data[i * 4 + 2] = vals[i * 3 + 2] * 255; data[i * 4 + 3] = 255; }
	const t = new THREE.Data3DTexture(data, size, size, size);
	t.minFilter = t.magFilter = THREE.LinearFilter;
	t.unpackAlignment = 1;
	t.needsUpdate = true;
	return { texture: t, size };
}
