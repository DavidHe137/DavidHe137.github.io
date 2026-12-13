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
	return [Math.min(1, Math.max(0, r)), Math.min(1, Math.max(0, g)), Math.min(1, Math.max(0, b))];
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
