// Contact shadows on the worktop (lean path). The baked counter is unlit, so nothing that moves can shade it; a soft
// disc per object read as "hovering". Instead: one small orthographic render of everything near the worktop, looking UP
// from the counter plane, gives the height of the lowest surface above every ~1.5 mm of counter. Three falloffs of that
// height (a hairline where it touches, a tight shade and a soft body shade) are blurred and multiplied into the counter's own material, so
// paws, tails, bowl feet and knives each shade their true posed footprint. No decal, no z-fighting, no shadow map.
//
//   const cs = contactShadows(renderer, scene, { every: 2 }); // every: re-render each Nth frame
//   cs.receive(kitchen.root);  // before the room's programs are compiled
//   cs.collect();              // after batching: chooses the casters
//   cs.update();               // once per frame, before the main render
import * as THREE from "three";
import { FullScreenQuad } from "three/addons/postprocessing/Pass.js";

export const CONTACT_LAYER = 29;
export const WORKTOP = { x0: -2.06, x1: 2.02, z0: -0.7, z1: 0.03, y: 0.92 };
// the chopping board: a second, small pass over its top, drawn as a soft layer on it (its material is shared with half the props)
export const BOARD = { y: 0.9577, lift: -0.0008, layer: 30, width: 320, corners: [[-0.5195, -0.2055], [-0.2045, -0.1705], [-0.181, -0.3965], [-0.495, -0.4295]] };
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
	return { name, y, lift: -0.0008, layer: 30, width: Math.min(256, Math.ceil(w / 0.001 / 16) * 16), corners };
}
export const onStand = (tops, x, z, y) => tops.some((t) => Math.abs(y - t.y) < 0.004 && t.corners.every((c, i) => { const d = t.corners[(i + 1) % t.corners.length]; return (d[0] - c[0]) * (z - c[1]) - (d[1] - c[1]) * (x - c[0]) > -1e-6; }));
const SLANT = [0.22, 0.55]; // how far the shade falls right / towards the viewer, per metre of height: the pendants and the window are behind the rats
const MINE = (1 << CONTACT_LAYER) | (1 << 30); // the layers these passes switch on
const REACH = 0.12; // casters higher than this above the worktop leave no contact shade

// warm wood bounce: the shade is brown, not grey
const SHADE = "mix(vec3(1.0), vec3(0.20, 0.11, 0.08), 1.0 - exp(-2.6 * cs.r)) * mix(vec3(1.0), vec3(0.10, 0.06, 0.05), 1.0 - exp(-3.6 * cs.g * cs.g - 1.8 * cs.g)) * mix(vec3(1.0), vec3(0.16, 0.07, 0.04), 1.0 - exp(-2.2 * cs.b))";

const VERT = /* glsl */ `out vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`;
const BLUR = /* glsl */ `precision highp float;
in vec2 vUv; out vec4 o; uniform sampler2D tSrc; uniform vec2 tight, wide, hair;
void main(){
	vec3 s = vec3(0.0); float w = 0.0;
	for (int i = -6; i <= 6; i++) {
		float f = float(i) / 2.6, g = exp(-0.5 * f * f);
		s += g * vec3(texture(tSrc, vUv + tight * f).r, texture(tSrc, vUv + wide * f).g, texture(tSrc, vUv + hair * f).b);
		w += g;
	}
	o = vec4(s / w, 1.0);
}`;

// `area`: WORKTOP, or BOARD-like { y, corners }; lift: how far below the plane the looking-up camera starts (negative:
// above it, so that the thing whose top this is does not shade itself)
export function contactShadows(renderer, scene, { every = 1, phase = 0, area = WORKTOP, res = 2560 } = {}) {
	const C = area.corners, W = C ? { x0: Math.min(...C.map((c) => c[0])), x1: Math.max(...C.map((c) => c[0])), z0: Math.min(...C.map((c) => c[1])), z1: Math.max(...C.map((c) => c[1])), y: area.y } : area, sx = W.x1 - W.x0, sz = W.z1 - W.z0;
	const LIFT = area.lift ?? 0.004, LAYER = area.layer ?? CONTACT_LAYER, RANGE = REACH + LIFT;
	const width = area.width ?? res, height = Math.round((width * sz) / sx / 4) * 4;
	const rt = () => new THREE.WebGLRenderTarget(width, height, { depthBuffer: false, generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
	const a = rt(), b = rt();
	a.depthBuffer = true;
	const cam = new THREE.OrthographicCamera(-sx / 2, sx / 2, sz / 2, -sz / 2, 0, RANGE);
	cam.position.set((W.x0 + W.x1) / 2, W.y - LIFT, (W.z0 + W.z1) / 2);
	cam.up.set(0, 0, 1);
	cam.lookAt(cam.position.x, 2, cam.position.z);
	cam.updateMatrixWorld(true);
	cam.layers.set(LAYER);
	const uniforms = {
		tContact: { value: a.texture }, uContactOn: { value: 0 },
		uContactM: { value: new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse) },
	};
	const depthMaterial = () => { const m = new THREE.MeshBasicMaterial({ name: "lean_contact_depth", side: THREE.DoubleSide, toneMapped: false, fog: false }); m.userData.leanConv = true; m.onBeforeCompile = heights; m.customProgramCacheKey = () => "lean-contact-depth" + LIFT; return m; };
	// slanted, not straight down: each point slides by its height, so the shade is a cast shadow.
	// (view space of this camera: xy lie in the counter plane, -z is the height above it)
	const slide = new THREE.Vector3(SLANT[0], 0, SLANT[1]).transformDirection(cam.matrixWorldInverse).multiplyScalar(Math.hypot(...SLANT));
	const heights = (sh) => {
		sh.vertexShader = sh.vertexShader.replace("#include <project_vertex>", /* glsl */ `#include <project_vertex>
			float hgt = clamp(-mvPosition.z - (${LIFT.toFixed(4)}), 0.0, ${REACH.toFixed(3)});
			mvPosition.xy += vec2(${slide.x.toFixed(4)}, ${slide.y.toFixed(4)}) * hgt;
			gl_Position = projectionMatrix * mvPosition;`);
		sh.fragmentShader = sh.fragmentShader.replace("#include <opaque_fragment>", /* glsl */ `
			float h = max(gl_FragCoord.z * ${RANGE.toFixed(4)} - (${LIFT.toFixed(4)}), 0.0);
			gl_FragColor = vec4(1.0 - smoothstep(0.002, 0.016, h), exp(-h / 0.075) * (1.0 - smoothstep(${(REACH * 0.6).toFixed(3)}, ${REACH.toFixed(3)}, h)), 1.0 - smoothstep(0.001, 0.007, h), 1.0);`)
			.replace("#include <colorspace_fragment>", "");
	};
	const blur = new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: BLUR, glslVersion: THREE.GLSL3, depthTest: false, depthWrite: false, uniforms: { tSrc: { value: null }, tight: { value: new THREE.Vector2() }, wide: { value: new THREE.Vector2() }, hair: { value: new THREE.Vector2() } } });
	const quad = new FullScreenQuad(blur);
	const TIGHT = 0.0035, WIDE = 0.015, HAIR = 0.0017; // blur sigmas, metres
	const pass = (src, dst, x, y) => {
		blur.uniforms.tSrc.value = src.texture;
		blur.uniforms.tight.value.set((x * TIGHT) / sx, (y * TIGHT) / sz);
		blur.uniforms.wide.value.set((x * WIDE) / sx, (y * WIDE) / sz);
		blur.uniforms.hair.value.set((x * HAIR) / sx, (y * HAIR) / sz);
		renderer.setRenderTarget(dst);
		quad.render(renderer);
	};
	const clear = new THREE.Color();
	// a caster counts only while (part of) it is inside the slab over the worktop: the fridge, shelf and far props cost nothing
	const casters = new Set(), bb = new THREE.Box3(), slab = new THREE.Box3(new THREE.Vector3(W.x0, W.y - Math.max(LIFT, 0) * 5, W.z0), new THREE.Vector3(W.x1, W.y + REACH, W.z1));
	const ratNear = slab.clone().expandByVector(new THREE.Vector3(0.18, 0.12, 0.18)), at = new THREE.Vector3(); // (a rat, tail and all, about where it stands)
	const wide = slab.clone(); if (LAYER === 30) { wide.min.x -= SLANT[0] * REACH; wide.min.z -= SLANT[1] * REACH; } // (on a small top the shade of what stands beside it counts, too: the wine bottle's falls on the crate)
	const near = (o, box = slab) => { const g = o.geometry; if (!g.boundingBox) g.computeBoundingBox(); return bb.copy(g.boundingBox).applyMatrix4(o.matrixWorld).intersectsBox(box); };
	const drawn = (o) => { for (let p = o; p; p = p.parent) { if (!p.visible) return false; if (p === scene) return true; } return false; }; // (not what has been taken out of the scene since)
	// The passes draw from a scene of their own that holds only what casts: looking through the whole room for it cost more than the
	// drawing did. And drawn from the room's scene, without its lights, they made three.js set up every material of the room anew,
	// each frame. One material for each kind of mesh, for the same reason: a single one is set up anew wherever the kind changes.
	const cast = new THREE.Scene(), paint = { batch: depthMaterial(), skin: depthMaterial(), mesh: depthMaterial() }, was = [];
	cast.matrixWorldAutoUpdate = false;
	let frame = phase;
	return {
		uniforms, camera: cam, target: a,
		receive(root) {
			root.traverse((o) => {
				const m = o.material;
				if (!o.isMesh || !/^BAKED_counter/.test(m?.name || "") || m.userData.contact) return;
				m.userData.contact = true;
				m.onBeforeCompile = (sh) => {
					Object.assign(sh.uniforms, uniforms);
					sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vContactW;")
						.replace("#include <project_vertex>", "#include <project_vertex>\nvContactW = (modelMatrix * vec4(transformed, 1.0)).xyz;");
					sh.fragmentShader = sh.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vContactW; uniform sampler2D tContact; uniform mat4 uContactM; uniform float uContactOn;")
						.replace("#include <opaque_fragment>", /* glsl */ `{
							vec2 cuv = (uContactM * vec4(vContactW, 1.0)).xy * 0.5 + 0.5;
							vec3 cs = texture2D(tContact, cuv).rgb * uContactOn * smoothstep(0.914, 0.918, vContactW.y) * (1.0 - smoothstep(0.921, 0.924, vContactW.y));
							outgoingLight *= ${SHADE};
						}
						#include <opaque_fragment>`);
				};
				m.customProgramCacheKey = () => "lean-counter-contact";
				m.needsUpdate = true;
			});
		},
		// the shade as a layer of its own over a flat top that shares its material with other things (area.corners)
		overlay() {
			const g = new THREE.BufferGeometry();
			const n = C.length, mid = [0, 1].map((k) => C.reduce((s, c) => s + c[k], 0) / n); // a fan about its middle; `inner`: 0 at the rim
			g.setAttribute("position", new THREE.Float32BufferAttribute([...C, mid].flatMap(([x, z]) => [x, W.y + 0.0004, z]), 3));
			g.setAttribute("inner", new THREE.Float32BufferAttribute([...C.map(() => 0), 1], 1));
			g.setIndex(C.flatMap((_, i) => [n, i, (i + 1) % n]));
			const m = new THREE.ShaderMaterial({ name: "FX_contact_layer", glslVersion: THREE.GLSL3, uniforms, transparent: true, depthWrite: false, toneMapped: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2,
				blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.ZeroFactor, blendDst: THREE.SrcColorFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
				vertexShader: "uniform mat4 uContactM; in float inner; out float vI; out vec2 vC; void main(){ vI = inner; vec4 w = modelMatrix * vec4(position, 1.0); vC = (uContactM * w).xy * 0.5 + 0.5; gl_Position = projectionMatrix * viewMatrix * w; }",
				fragmentShader: `precision highp float; in float vI; in vec2 vC; out vec4 o; uniform sampler2D tContact; uniform float uContactOn;
					void main(){ float e = smoothstep(0.0, 0.04, vI);
						vec3 cs = texture(tContact, vC).rgb * uContactOn * e; o = vec4(${SHADE}, 1.0); }` });
			const o = new THREE.Mesh(g, m);
			o.name = "board_contact"; o.renderOrder = -1; o.frustumCulled = false; o.raycast = () => {};
			scene.add(o);
			return o;
		},
		// casters: every opaque lit mesh that draws itself (batches, rats, unbatched props); never the baked room, fx or glass
		// (run again now and then: the director builds an object's state models, a served bowl, when the state first shows)
		collect() {
			scene.traverse((o) => {
				const m = o.material;
				if (!o.isMesh || Array.isArray(m) || !m || (o.layers.mask & ~MINE) !== 1 || casters.has(o)) return;
				if (m.transparent || m.isShaderMaterial || (LAYER === 30 ? /^(BAKED_|EMIT_|GLASS|FX_|lean_)/ : /^(BAKED_|EMIT_|GLASS|FX_|LIQUID|lean_)/).test(m.name || "")) return;
				casters.add(o);
			});
		},
		update() {
			if (frame++ % every) return;
			if (frame % (15 * every) === 1) this.collect();
			cast.children.length = was.length = 0;
			for (const o of casters) {
				const inst = o.userData.inst;
				const on = o.isSkinnedMesh ? ratNear.containsPoint(at.setFromMatrixPosition(o.matrixWorld)) && drawn(o) : inst ? inst.some(([s, , , vis, out]) => vis && !out && near(s, wide)) : o.layers.isEnabled(0) && drawn(o) && near(o);
				if (!on) { o.layers.disable(LAYER); continue; }
				o.layers.enable(LAYER); cast.children.push(o); was.push(o.material); o.material = inst ? paint.batch : o.isSkinnedMesh ? paint.skin : paint.mesh;
			}
			const prev = renderer.getRenderTarget(), ac = renderer.autoClear, al = renderer.getClearAlpha();
			renderer.getClearColor(clear);
			renderer.setClearColor(0x000000, 0);
			renderer.autoClear = false;
			renderer.setRenderTarget(a);
			renderer.clear();
			renderer.render(cast, cam);
			cast.children.forEach((o, i) => (o.material = was[i]));
			pass(a, b, 1, 0);
			pass(b, a, 0, 1);
			uniforms.uContactOn.value = 1;
			renderer.setClearColor(clear, al);
			renderer.autoClear = ac;
			renderer.setRenderTarget(prev);
		},
	};
}
