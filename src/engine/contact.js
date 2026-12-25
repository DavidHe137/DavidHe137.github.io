// Contact shadows on the worktop (lean path). The baked counter is unlit, so nothing that moves can shade it; a soft
// disc per object read as "hovering". Instead: one small orthographic render of everything near the worktop, looking UP
// from the counter plane, gives the height of the lowest surface above every ~1.5 mm of counter. Three falloffs of that
// height (a hairline where it touches, a tight shade and a soft body shade) are blurred and multiplied into the counter's own material, so
// paws, tails, bowl feet and knives each shade their true posed footprint. No decal, no z-fighting, no shadow map.
// The board and the things the cooks stand on have tops of their own: more areas, all in one texture (three passes for
// all of them: heights, blur across, blur along). Only what is in the picture is drawn, from what is near it.
//
//   const cs = contactShadows(renderer, scene, { every: 2 }); // every: re-render each Nth frame
//   cs.receive(kitchen.root);  // before the room's programs are compiled
//   cs.add(BOARD);             // another top: a layer of shade over it
//   cs.collect();              // after batching: chooses the casters
//   cs.update(camera);         // once per frame, before the main render and after LeanPost.upload
import * as THREE from "three";
import { discard } from "./scene_target.js";

export const WORKTOP = { x0: -2.06, x1: 2.02, z0: -0.7, z1: 0.03, y: 0.92 };
// the chopping board: its shade is drawn as a soft layer on it (its material is shared with half the props)
export const BOARD = { y: 0.9577, lift: -0.0008, width: 320, corners: [[-0.5195, -0.2055], [-0.2045, -0.1705], [-0.181, -0.3965], [-0.495, -0.4295]] };
// when the layout puts it elsewhere, or makes it wider or deeper (MOVED in props.js)
export function moveBoard([dx, , dz, [sx, , sz] = [1, 1, 1]]) {
	const K = BOARD.corners, mx = K.reduce((s, c) => s + c[0], 0) / 4, mz = K.reduce((s, c) => s + c[1], 0) / 4, l = Math.hypot(K[1][0] - K[0][0], K[1][1] - K[0][1]), ux = (K[1][0] - K[0][0]) / l, uz = (K[1][1] - K[0][1]) / l; // u: along its front edge
	for (const c of K) { const x = c[0] - mx, z = c[1] - mz, a = (x * ux + z * uz) * sx, b = (z * ux - x * uz) * sz; c[0] = mx + dx + a * ux - b * uz; c[1] = mz + dz + a * uz + b * ux; }
}
export const onBoard = (x, z, y) => { if (Math.abs(y - BOARD.y) >= 0.004) return false; const X = BOARD.corners.map((c) => c[0]), Z = BOARD.corners.map((c) => c[1]); return x > Math.min(...X) && x < Math.max(...X) && z > Math.min(...Z) && z < Math.max(...Z); };
// the crate, the cans and boxes the cooks stand on, and the small board: a layer on the top of each, cut to its true outline
export const STANDS = ["stand_chef_lid", "stand_noodle_cook", "stand_ladle", "stand_blancher", "scallion_board"];
export function standTop(root, name) { // -> { y, corners, ... } for contactShadows
	const o = root.getObjectByName(name); if (!o) return null; const P = [], v = new THREE.Vector3(); let y = -Infinity;
	o.updateWorldMatrix(true, true); o.traverse((m) => { const a = m.isMesh && m.geometry.attributes.position; if (a) for (let i = 0; i < a.count; i++) { v.fromBufferAttribute(a, i).applyMatrix4(m.matrixWorld); y = Math.max(y, v.y); P.push([v.x, v.y, v.z]); } });
	const Q = P.filter((p) => p[1] > y - 0.0045).map((p) => [p[0], p[2]]).sort((a, b) => a[0] - b[0] || a[1] - b[1]); if (Q.length < 3) return null;
	const side = (L) => { const h = []; for (const p of L) { while (h.length > 1 && (h.at(-1)[0] - h.at(-2)[0]) * (p[1] - h.at(-2)[1]) - (h.at(-1)[1] - h.at(-2)[1]) * (p[0] - h.at(-2)[0]) <= 1e-9) h.pop(); h.push(p); } h.pop(); return h; }, corners = [...side(Q), ...side(Q.slice().reverse())]; // (the hull)
	const w = Math.max(...corners.map((c) => c[0])) - Math.min(...corners.map((c) => c[0]));
	return { name, y, lift: -0.0008, width: Math.min(256, Math.ceil(w / 0.001 / 16) * 16), corners };
}
export const onStand = (tops, x, z, y) => tops.some((t) => Math.abs(y - t.y) < 0.004 && t.corners.every((c, i) => { const d = t.corners[(i + 1) % t.corners.length]; return (d[0] - c[0]) * (z - c[1]) - (d[1] - c[1]) * (x - c[0]) > -1e-6; }));
const SLANT = [0.22, 0.55]; // how far the shade falls right / towards the viewer, per metre of height: the pendants and the window are behind the rats
const REACH = 0.12; // casters higher than this above the worktop leave no contact shade

// warm wood bounce: the shade is brown, not grey
const SHADE = "mix(vec3(1.0), vec3(0.20, 0.11, 0.08), 1.0 - exp(-2.6 * cs.r)) * mix(vec3(1.0), vec3(0.10, 0.06, 0.05), 1.0 - exp(-3.6 * cs.g * cs.g - 1.8 * cs.g)) * mix(vec3(1.0), vec3(0.16, 0.07, 0.04), 1.0 - exp(-2.2 * cs.b))";
const READ = "texture(tContact, clamp((uContactM * vec4(w, 1.0)).xy, uContactR.xy, uContactR.zw)).rgb * uContactOn";

// three blurs at once (sigmas, metres: the tight shade, the soft one, the hairline), one channel each, from one row of
// reads that they share: 21 instead of 13 for each. A blur is 13 weights at 0..6 / 2.6 sigma, dealt out to the reads.
const SIGMA = [0.0035, 0.015, 0.0017], AT = [0, 1.35, 2.7, 4.2, 5.8, 8.1, 11.5, 17.3, 23.1, 28.8, 34.6].map((mm) => mm / 1000), BLEED = 0.035;
const ROW = (() => {
	const W = AT.map(() => [0, 0, 0]);
	SIGMA.forEach((sigma, c) => {
		const g = [0, 1, 2, 3, 4, 5, 6].map((i) => Math.exp(-0.5 * (i / 2.6) ** 2)), sum = 2 * g.reduce((a, b) => a + b) - 1;
		g.forEach((w, i) => { const x = (i / 2.6) * sigma, k = Math.min(AT.length - 2, AT.findLastIndex((a) => a <= x + 1e-9)), t = Math.min(1, (x - AT[k]) / (AT[k + 1] - AT[k])); W[k][c] += ((1 - t) * w) / sum; W[k + 1][c] += (t * w) / sum; });
		W[0][c] = 1 - 2 * W.slice(1).reduce((a, w) => a + w[c], 0); // (what the inner half of a step deals to the middle counts from both sides)
	});
	const at = (x, w) => `s += texture(tSrc, clamp(vUv + vStep * ${x.toFixed(5)}, vRect.xy, vRect.zw)).rgb * vec3(${w.map((v) => v.toFixed(5)).join(", ")});`;
	return AT.flatMap((x, i) => (i ? [at(x, W[i]), at(-x, W[i])] : [at(0, W[0])])).join("\n");
})();
const BLUR_V = `uniform vec2 dir; in vec4 rect; in vec2 scale; out vec2 vUv, vStep; out vec4 vRect; void main(){ vUv = position.xy; vStep = dir * scale; vRect = rect; gl_Position = vec4(position.xy * 2.0 - 1.0, 0.0, 1.0); }`;
const BLUR_F = `precision highp float; in vec2 vUv, vStep; in vec4 vRect; out vec4 o; uniform sampler2D tSrc; void main(){ vec3 s = vec3(0.0);\n${ROW}\no = vec4(s, 1.0); }`;

const NONE = [], none = () => {}, ALL = new THREE.Layers(), HERE = new THREE.Sphere(); ALL.enableAll();
// the same object to the renderer, but with a material of its own and nothing below it
const twin = (o, material) => Object.assign(Object.create(o), { material, children: NONE, layers: ALL, visible: true, frustumCulled: false, boundingSphere: HERE, renderOrder: 0, onBeforeRender: none, onAfterRender: none });
// a part of a batch: some of its instances
function part(b, material) {
	const n = b.maxInstanceCount, size = Math.ceil(Math.sqrt(n)), t = new THREE.DataTexture(new Uint32Array(size * size), size, size, THREE.RedIntegerFormat, THREE.UnsignedIntType);
	return Object.assign(twin(b, material), { _indirectTexture: t, _multiDrawStarts: new Int32Array(n), _multiDrawCounts: new Int32Array(n), _multiDrawCount: 0, count: 0, fresh: true });
}

export function contactShadows(renderer, scene, { every = 1, res = 2560 } = {}) {
	const areas = [], low = { value: 0 }, range = { value: 1 };
	let a = null, b = null;
	// ---- an area: WORKTOP, or BOARD-like { y, corners }; lift: how far below the plane the looking-up camera starts
	// (negative: above it, so that the thing whose top this is does not shade itself)
	function area(from) {
		const C = from.corners, W = C ? { x0: Math.min(...C.map((c) => c[0])), x1: Math.max(...C.map((c) => c[0])), z0: Math.min(...C.map((c) => c[1])), z1: Math.max(...C.map((c) => c[1])), y: from.y } : from;
		const sx = W.x1 - W.x0, sz = W.z1 - W.z0, lift = from.lift ?? 0.004, w = from.width ?? res, h = Math.round((w * sz) / sx / 4) * 4;
		const cam = new THREE.OrthographicCamera(-sx / 2, sx / 2, sz / 2, -sz / 2, 0, REACH + lift);
		cam.position.set((W.x0 + W.x1) / 2, W.y - lift, (W.z0 + W.z1) / 2);
		cam.up.set(0, 0, 1);
		cam.lookAt(cam.position.x, 2, cam.position.z);
		cam.updateMatrixWorld(true);
		const A = {
			C, W, sx, sz, w, h, x: 0, y: 0, lift, cam, box: new THREE.Box3(new THREE.Vector3(W.x0, W.y - 1e-3, W.z0), new THREE.Vector3(W.x1, W.y + 1e-3, W.z1)),
			win: { x0: W.x0, x1: W.x1, z0: W.z0, z1: W.z1 }, slab: new THREE.Box3(), rats: new THREE.Box3(), on: false, list: [],
			uniforms: { tContact: { value: null }, uContactOn: { value: 0 }, uContactM: { value: new THREE.Matrix4() }, uContactR: { value: new THREE.Vector4() } },
		};
		areas.push(A); a?.dispose(); b?.dispose(); a = null;
		return A;
	}
	const top = area(WORKTOP);
	// ---- all of them in one texture: the worktop, and the small ones in rows above it
	function layout() {
		let x = 0, y = top.h + 2, row = 0; const width = Math.max(...areas.map((A) => A.w));
		for (const A of areas.slice(1).sort((p, q) => q.h - p.h)) { if (x + A.w > width) { x = 0; y += row + 2; row = 0; } A.x = x; A.y = y; x += A.w + 2; row = Math.max(row, A.h); }
		const height = areas.length > 1 ? y + row : top.h, rt = (depthBuffer) => new THREE.WebGLRenderTarget(width, height, { depthBuffer, generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
		a = rt(true); b = rt(false);
		for (const { uniforms: u, cam, x, y, w, h } of areas) {
			u.tContact.value = a.texture;
			u.uContactM.value.set(w / 2 / width, 0, 0, (x + w / 2) / width, 0, h / 2 / height, 0, (y + h / 2) / height, 0, 0, 1, 0, 0, 0, 0, 1).multiply(cam.projectionMatrix).multiply(cam.matrixWorldInverse);
			u.uContactR.value.set((x + 0.5) / width, (y + 0.5) / height, (x + w - 0.5) / width, (y + h - 0.5) / height);
		}
	}
	// ---- heights: slanted, not straight down: each point slides by its height, so the shade is a cast shadow.
	// (view space of these cameras: xy lie in the counter plane, -z is the height above it)
	const slide = new THREE.Vector3(SLANT[0], 0, SLANT[1]).transformDirection(top.cam.matrixWorldInverse).multiplyScalar(Math.hypot(...SLANT));
	const heights = () => { // (one for each kind of mesh: a material that serves two programs is looked up again at every change)
		const m = new THREE.MeshBasicMaterial({ name: "lean_contact_depth", side: THREE.DoubleSide, toneMapped: false, fog: false });
		m.userData.leanConv = true;
		m.onBeforeCompile = (sh) => {
			sh.uniforms.uLow = low; sh.uniforms.uRange = range;
			sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nuniform float uLow;").replace("#include <project_vertex>", /* glsl */ `#include <project_vertex>
				mvPosition.xy += vec2(${slide.x.toFixed(4)}, ${slide.y.toFixed(4)}) * clamp(-mvPosition.z - uLow, 0.0, ${REACH.toFixed(3)});
				gl_Position = projectionMatrix * mvPosition;`);
			sh.fragmentShader = sh.fragmentShader.replace("#include <common>", "#include <common>\nuniform float uLow, uRange;").replace("#include <opaque_fragment>", /* glsl */ `
				float h = max(gl_FragCoord.z * uRange - uLow, 0.0);
				gl_FragColor = vec4(1.0 - smoothstep(0.002, 0.016, h), exp(-h / 0.075) * (1.0 - smoothstep(${(REACH * 0.6).toFixed(3)}, ${REACH.toFixed(3)}, h)), 1.0 - smoothstep(0.001, 0.007, h), 1.0);`)
				.replace("#include <colorspace_fragment>", "");
		};
		m.customProgramCacheKey = () => "lean-contact-depth";
		return m;
	};
	const kinds = { rat: heights(), batch: heights(), mesh: heights() };
	const stage = new THREE.Scene(); // what one area is drawn from: nothing else is looked through
	stage.matrixAutoUpdate = stage.matrixWorldAutoUpdate = false;
	// ---- the blur: one rectangle for each area in the picture
	const quads = new THREE.BufferGeometry();
	const blur = new THREE.Mesh(quads, new THREE.ShaderMaterial({ name: "lean_contact_blur", vertexShader: BLUR_V, fragmentShader: BLUR_F, glslVersion: THREE.GLSL3, depthTest: false, depthWrite: false, uniforms: { tSrc: { value: null }, dir: { value: new THREE.Vector2() } } }));
	blur.frustumCulled = false; blur.matrixAutoUpdate = false;
	function setQuads(on) {
		if (quads.userData.n !== areas.length) {
			quads.userData.n = areas.length;
			for (const [k, n] of [["position", 3], ["rect", 4], ["scale", 2]]) quads.setAttribute(k, new THREE.BufferAttribute(new Float32Array(areas.length * 4 * n), n).setUsage(THREE.DynamicDrawUsage));
			quads.setIndex(areas.flatMap((_, i) => [0, 1, 2, 2, 1, 3].map((k) => i * 4 + k)));
		}
		const { position: P, rect: R, scale: S } = quads.attributes;
		on.forEach((A, i) => { const r = A.uniforms.uContactR.value; for (let k = 0; k < 4; k++) { P.setXYZ(i * 4 + k, (k & 1 ? A.px.z : A.px.x) / a.width, (k & 2 ? A.px.w : A.px.y) / a.height, 0); R.setXYZW(i * 4 + k, r.x, r.y, r.z, r.w); S.setXY(i * 4 + k, A.w / A.sx / a.width, A.h / A.sz / a.height); } });
		P.needsUpdate = R.needsUpdate = S.needsUpdate = true;
		quads.setDrawRange(0, on.length * 6);
	}
	const pass = (src, dst, x, y) => {
		blur.material.uniforms.tSrc.value = src.texture; blur.material.uniforms.dir.value.set(x, y);
		renderer.setRenderTarget(dst);
		renderer.clear(true, false, false);
		renderer.render(blur, top.cam);
	};
	// ---- what is in the picture: the part of the worktop that the camera sees, with what the blur reads around it
	const fr = new THREE.Frustum(), m4 = new THREE.Matrix4(), v = new THREE.Vector3(), p4 = new THREE.Vector4();
	function seen(W, planes) { // the bounds of a rectangle's part inside these planes
		let P = [[W.x0, W.z0], [W.x1, W.z0], [W.x1, W.z1], [W.x0, W.z1]];
		for (const { normal: n, constant } of planes) {
			const Q = [], d = P.map((p) => n.x * p[0] + n.y * W.y + n.z * p[1] + constant);
			P.forEach((p, i) => { const j = (i + 1) % P.length, q = P[j]; if (d[i] >= 0) Q.push(p); if (d[i] >= 0 !== d[j] >= 0) { const t = d[i] / (d[i] - d[j]); Q.push([p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]); } });
			if (!Q.length) return null;
			P = Q;
		}
		const X = P.map((p) => p[0]), Z = P.map((p) => p[1]);
		return { x0: Math.min(...X), x1: Math.max(...X), z0: Math.min(...Z), z1: Math.max(...Z) };
	}
	function look(camera) { // true: something came into the picture that has no shade yet
		fr.setFromProjectionMatrix(m4.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse), camera.coordinateSystem, camera.reversedDepth);
		let news = false;
		for (const A of areas) {
			const { W, win } = A, s = A === top ? seen(W, fr.planes) : fr.intersectsBox(A.box) ? W : null, e = BLEED;
			A.see = s;
			if (s && (!A.on || (win.x0 > W.x0 && s.x0 < win.x0 + e) || (win.x1 < W.x1 && s.x1 > win.x1 - e) || (win.z0 > W.z0 && s.z0 < win.z0 + e) || (win.z1 < W.z1 && s.z1 > win.z1 - e))) news = true;
		}
		return news;
	}
	function aim(A) { // the window, in metres and in pixels, and the space over it that casters are looked for in
		const { W, win, see: s } = A, e = BLEED + 0.015;
		win.x0 = Math.max(W.x0, s.x0 - e); win.x1 = Math.min(W.x1, s.x1 + e); win.z0 = Math.max(W.z0, s.z0 - e); win.z1 = Math.min(W.z1, s.z1 + e);
		const at = (x, z) => p4.set(x, W.y, z, 1).applyMatrix4(A.uniforms.uContactM.value), p = at(win.x0, win.z0), x0 = Math.floor(p.x * a.width + 0.01), y0 = Math.floor(p.y * a.height + 0.01), q = at(win.x1, win.z1);
		(A.px ||= new THREE.Vector4()).set(Math.max(A.x, x0), Math.max(A.y, y0), Math.min(A.x + A.w, Math.ceil(q.x * a.width - 0.01)), Math.min(A.y + A.h, Math.ceil(q.y * a.height - 0.01)));
		A.slab.min.set(win.x0 - SLANT[0] * REACH, W.y - Math.max(A.lift, 0) * 5, win.z0 - SLANT[1] * REACH); A.slab.max.set(win.x1, W.y + REACH, win.z1); // (the shade falls right and forward: from up to that far behind)
		A.rats.copy(A.slab).expandByVector(v.set(0.18, 0.12, 0.18)); // (a rat, tail and all, about where it stands)
		A.list.length = 0;
	}
	// ---- casters
	const casters = new Map(), all = new THREE.Box3(), bb = new THREE.Box3();
	const drawn = (o) => { for (let p = o; p; p = p.parent) { if (!p.visible) return false; if (p === scene) return true; } return false; };
	const boxOf = (o, to) => { const g = o.geometry; if (!g.boundingBox) g.computeBoundingBox(); return to.copy(g.boundingBox).applyMatrix4(o.matrixWorld); };
	function choose(on) {
		all.makeEmpty(); for (const A of on) all.union(A.slab);
		for (const [o, c] of casters) {
			if (c.inst) { // a batch: of all it holds, only what is near the area
				for (const A of on) { const p = c.parts.get(A); if (p) p.count = 0; }
				for (const e of c.inst) {
					const [s, id, , vis, out] = e.it; if (!vis || out) continue;
					if (!e.box) { e.box = new THREE.Box3(); e.m = new THREE.Matrix4(); e.m.elements[0] = NaN; const g = o.getGeometryRangeAt(o.getGeometryIdAt(id)); e.start = g.start * (o.geometry.index?.array.BYTES_PER_ELEMENT ?? 1); e.n = g.count; }
					if (!e.m.equals(s.matrixWorld)) boxOf(s, e.box), e.m.copy(s.matrixWorld);
					if (!e.box.intersectsBox(all)) continue;
					for (const A of on) {
						if (!e.box.intersectsBox(A.slab)) continue;
						let p = c.parts.get(A); if (!p) c.parts.set(A, (p = part(o, kinds.batch)));
						const k = p.count++, T = p._indirectTexture.image.data;
						if (T[k] !== id) { T[k] = id; p.fresh = true; }
						p._multiDrawStarts[k] = e.start; p._multiDrawCounts[k] = e.n;
					}
				}
				for (const A of on) {
					const p = c.parts.get(A); if (!p?.count) continue;
					p._multiDrawCount = p.count; A.list.push(p);
					if (p.fresh) { p._indirectTexture.needsUpdate = true; renderer.initTexture(p._indirectTexture); p.fresh = false; } // (now: not in the middle of the pass, see LeanPost.upload)
				}
			} else {
				if (!drawn(o)) continue;
				if (o.isSkinnedMesh) v.setFromMatrixPosition(o.matrixWorld); else if (!boxOf(o, bb).intersectsBox(all)) continue;
				for (const A of on) if (o.isSkinnedMesh ? A.rats.containsPoint(v) : bb.intersectsBox(A.slab)) A.list.push(c.twin);
			}
		}
	}
	const clear = new THREE.Color();
	let frame = 0;
	return {
		uniforms: top.uniforms, camera: top.cam, areas, every, get target() { return a; },
		receive(root) {
			root.traverse((o) => {
				const m = o.material;
				if (!o.isMesh || !/^BAKED_counter/.test(m?.name || "") || m.userData.contact) return;
				m.userData.contact = true;
				m.onBeforeCompile = (sh) => {
					Object.assign(sh.uniforms, top.uniforms);
					sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vContactW;")
						.replace("#include <project_vertex>", "#include <project_vertex>\nvContactW = (modelMatrix * vec4(transformed, 1.0)).xyz;");
					sh.fragmentShader = sh.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vContactW; uniform sampler2D tContact; uniform mat4 uContactM; uniform vec4 uContactR; uniform float uContactOn;")
						.replace("#include <opaque_fragment>", /* glsl */ `{
							vec3 w = vContactW, cs = ${READ} * smoothstep(0.914, 0.918, w.y) * (1.0 - smoothstep(0.921, 0.924, w.y));
							outgoingLight *= ${SHADE};
						}
						#include <opaque_fragment>`);
				};
				m.customProgramCacheKey = () => "lean-counter-contact";
				m.needsUpdate = true;
			});
		},
		// the shade as a layer of its own over a flat top that shares its material with other things (from.corners)
		add(from) {
			const { C, W, uniforms } = area(from), g = new THREE.BufferGeometry();
			const n = C.length, mid = [0, 1].map((k) => C.reduce((s, c) => s + c[k], 0) / n); // a fan about its middle; `inner`: 0 at the rim
			g.setAttribute("position", new THREE.Float32BufferAttribute([...C, mid].flatMap(([x, z]) => [x, W.y + 0.0004, z]), 3));
			g.setAttribute("inner", new THREE.Float32BufferAttribute([...C.map(() => 0), 1], 1));
			g.setIndex(C.flatMap((_, i) => [n, i, (i + 1) % n]));
			const m = new THREE.ShaderMaterial({ name: "FX_contact_layer", glslVersion: THREE.GLSL3, uniforms, transparent: true, depthWrite: false, toneMapped: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2,
				blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.ZeroFactor, blendDst: THREE.SrcColorFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
				vertexShader: "in float inner; out float vI; out vec3 w; void main(){ vI = inner; w = (modelMatrix * vec4(position, 1.0)).xyz; gl_Position = projectionMatrix * viewMatrix * vec4(w, 1.0); }",
				fragmentShader: `precision highp float; in float vI; in vec3 w; out vec4 o; uniform sampler2D tContact; uniform mat4 uContactM; uniform vec4 uContactR; uniform float uContactOn;
					void main(){ vec3 cs = ${READ} * smoothstep(0.0, 0.04, vI); o = vec4(${SHADE}, 1.0); }` });
			const o = new THREE.Mesh(g, m);
			o.name = "board_contact"; o.renderOrder = -1; o.raycast = () => {};
			scene.add(o);
			return o;
		},
		// casters: every opaque lit mesh that draws itself (batches, rats, unbatched props); never the baked room, fx or glass
		// (run again now and then: the director builds an object's state models, a served bowl, when the state first shows)
		collect() {
			scene.traverse((o) => {
				const m = o.material;
				if (!o.isMesh || Array.isArray(m) || !m || o.layers.mask !== 1 || casters.has(o)) return;
				if (m.transparent || m.isShaderMaterial || /^(BAKED_|EMIT_|GLASS|FX_|LIQUID|lean_)/.test(m.name || "")) return;
				casters.set(o, o.userData.inst ? { inst: o.userData.inst.map((it) => ({ it })), parts: new Map() } : { twin: twin(o, o.isSkinnedMesh ? kinds.rat : kinds.mesh) });
			});
			for (const o of casters.keys()) if (!o.parent || o.layers.mask !== 1) casters.delete(o); // (put into a batch, or gone)
		},
		// for main.js, which compiles every program ahead: something of each kind, and the blur
		sample() { const by = new Map(); for (const [o, c] of casters) { const t = c.twin || part(o, kinds.batch); if (!by.has(t.material)) by.set(t.material, t); } stage.children = [...by.values(), blur]; return [stage, top.cam]; },
		update(camera) {
			if (!a) layout();
			const news = look(camera);
			if (frame++ % this.every && !news) return;
			if (frame % (15 * this.every) === 1) this.collect();
			const on = areas.filter((A) => { if (!A.see) A.on = false; return A.see; });
			if (!on.length) return;
			for (const A of on) aim(A);
			choose(on);
			const prev = renderer.getRenderTarget(), ac = renderer.autoClear, al = renderer.getClearAlpha();
			renderer.getClearColor(clear);
			renderer.setClearColor(0x000000, 0);
			renderer.autoClear = false;
			const full = () => { a.viewport.set(0, 0, a.width, a.height); a.scissorTest = false; };
			full(); renderer.setRenderTarget(a); renderer.clear(true, true, false);
			a.scissorTest = true;
			for (const A of on) {
				A.on = true; A.uniforms.uContactOn.value = A.list.length ? 1 : 0;
				if (!A.list.length) continue;
				low.value = A.lift; range.value = REACH + A.lift;
				a.viewport.set(A.x, A.y, A.w, A.h); a.scissor.set(A.px.x, A.px.y, A.px.z - A.px.x, A.px.w - A.px.y);
				renderer.setRenderTarget(a);
				stage.children = A.list;
				renderer.render(stage, A.cam);
			}
			stage.children = NONE;
			discard(renderer, "depth");
			const shaded = on.filter((A) => A.list.length);
			if (shaded.length) {
				setQuads(shaded); full();
				pass(a, b, 1, 0);
				pass(b, a, 0, 1);
				discard(renderer, "depth");
			}
			renderer.setClearColor(clear, al);
			renderer.autoClear = ac;
			renderer.setRenderTarget(prev);
		},
	};
}
