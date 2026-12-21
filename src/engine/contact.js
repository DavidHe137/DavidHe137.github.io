// Contact shadows on the worktop (lean path). The baked counter is unlit, so nothing that moves can shade it; a soft
// disc per object read as "hovering". Instead: one small orthographic render of everything near the worktop, looking UP
// from the counter plane, gives the height of the lowest surface above every ~2 mm of counter. Two falloffs of that
// height (a tight contact line and a soft body shade) are blurred and multiplied into the counter's own material, so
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
const SLANT = [0.22, 0.55]; // how far the shade falls right / towards the viewer, per metre of height: the pendants and the window are behind the rats
const REACH = 0.12; // casters higher than this above the worktop leave no contact shade

const VERT = /* glsl */ `out vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`;
const BLUR = /* glsl */ `precision highp float;
in vec2 vUv; out vec4 o; uniform sampler2D tSrc; uniform vec2 tight, wide;
void main(){
	vec2 s = vec2(0.0); float w = 0.0;
	for (int i = -6; i <= 6; i++) {
		float f = float(i) / 2.6, g = exp(-0.5 * f * f);
		s += g * vec2(texture(tSrc, vUv + tight * f).r, texture(tSrc, vUv + wide * f).g);
		w += g;
	}
	o = vec4(s / w, 0.0, 1.0);
}`;

export function contactShadows(renderer, scene, { every = 1 } = {}) {
	const W = WORKTOP, sx = W.x1 - W.x0, sz = W.z1 - W.z0;
	const width = 1536, height = Math.round((width * sz) / sx / 4) * 4;
	const rt = () => new THREE.WebGLRenderTarget(width, height, { depthBuffer: false, generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
	const a = rt(), b = rt();
	a.depthBuffer = true;
	const cam = new THREE.OrthographicCamera(-sx / 2, sx / 2, sz / 2, -sz / 2, 0, REACH + 0.004);
	cam.position.set((W.x0 + W.x1) / 2, W.y - 0.004, (W.z0 + W.z1) / 2);
	cam.up.set(0, 0, 1);
	cam.lookAt(cam.position.x, 2, cam.position.z);
	cam.updateMatrixWorld(true);
	cam.layers.set(CONTACT_LAYER);
	const uniforms = {
		tContact: { value: a.texture }, uContactOn: { value: 0 },
		uContactM: { value: new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse) },
	};
	const depth = new THREE.MeshBasicMaterial({ name: "lean_contact_depth", side: THREE.DoubleSide, toneMapped: false, fog: false });
	depth.userData.leanConv = true;
	// slanted, not straight down: each point slides by its height, so the shade is a cast shadow.
	// (view space of this camera: xy lie in the counter plane, -z is the height above it)
	const slide = new THREE.Vector3(SLANT[0], 0, SLANT[1]).transformDirection(cam.matrixWorldInverse).multiplyScalar(Math.hypot(...SLANT));
	depth.onBeforeCompile = (sh) => {
		sh.vertexShader = sh.vertexShader.replace("#include <project_vertex>", /* glsl */ `#include <project_vertex>
			float hgt = clamp(-mvPosition.z - 0.004, 0.0, ${REACH.toFixed(3)});
			mvPosition.xy += vec2(${slide.x.toFixed(4)}, ${slide.y.toFixed(4)}) * hgt;
			gl_Position = projectionMatrix * mvPosition;`);
		sh.fragmentShader = sh.fragmentShader.replace("#include <opaque_fragment>", /* glsl */ `
			float h = max(gl_FragCoord.z * ${(REACH + 0.004).toFixed(4)} - 0.004, 0.0);
			gl_FragColor = vec4(1.0 - smoothstep(0.002, 0.016, h), exp(-h / 0.075) * (1.0 - smoothstep(${(REACH * 0.6).toFixed(3)}, ${REACH.toFixed(3)}, h)), 0.0, 1.0);`)
			.replace("#include <colorspace_fragment>", "");
	};
	depth.customProgramCacheKey = () => "lean-contact-depth";
	const blur = new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: BLUR, glslVersion: THREE.GLSL3, depthTest: false, depthWrite: false, uniforms: { tSrc: { value: null }, tight: { value: new THREE.Vector2() }, wide: { value: new THREE.Vector2() } } });
	const quad = new FullScreenQuad(blur);
	const TIGHT = 0.0035, WIDE = 0.015; // blur sigmas, metres
	const pass = (src, dst, x, y) => {
		blur.uniforms.tSrc.value = src.texture;
		blur.uniforms.tight.value.set((x * TIGHT) / sx, (y * TIGHT) / sz);
		blur.uniforms.wide.value.set((x * WIDE) / sx, (y * WIDE) / sz);
		renderer.setRenderTarget(dst);
		quad.render(renderer);
	};
	const clear = new THREE.Color();
	// a caster counts only while (part of) it is inside the slab over the worktop: the fridge, shelf and far props cost nothing
	const casters = new Set(), bb = new THREE.Box3(), slab = new THREE.Box3(new THREE.Vector3(W.x0, W.y - 0.02, W.z0), new THREE.Vector3(W.x1, W.y + REACH, W.z1));
	const near = (o) => { const g = o.geometry; if (!g.boundingBox) g.computeBoundingBox(); return bb.copy(g.boundingBox).applyMatrix4(o.matrixWorld).intersectsBox(slab); };
	const drawn = (o) => { for (let p = o; p; p = p.parent) if (!p.visible) return false; return true; };
	let frame = 0;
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
							vec2 cs = texture2D(tContact, cuv).rg * uContactOn * smoothstep(0.914, 0.918, vContactW.y) * (1.0 - smoothstep(0.921, 0.924, vContactW.y));
							// warm wood bounce: the shade is brown, not grey
							outgoingLight *= mix(vec3(1.0), vec3(0.20, 0.11, 0.08), 1.0 - exp(-2.6 * cs.r)) * mix(vec3(1.0), vec3(0.10, 0.06, 0.05), 1.0 - exp(-3.6 * cs.g * cs.g - 1.8 * cs.g));
						}
						#include <opaque_fragment>`);
				};
				m.customProgramCacheKey = () => "lean-counter-contact";
				m.needsUpdate = true;
			});
		},
		// casters: every opaque lit mesh that draws itself (batches, rats, unbatched props); never the baked room, fx or glass
		// (run again now and then: the director builds an object's state models, a served bowl, when the state first shows)
		collect() {
			scene.traverse((o) => {
				const m = o.material;
				if (!o.isMesh || Array.isArray(m) || !m || o.layers.mask !== 1 || casters.has(o)) return;
				if (m.transparent || m.isShaderMaterial || /^(BAKED_|EMIT_|GLASS|FX_|LIQUID|lean_)/.test(m.name || "")) return;
				casters.add(o);
			});
		},
		update() {
			if (frame++ % every) return;
			if (frame % (15 * every) === 1) this.collect();
			for (const o of casters) {
				const inst = o.userData.inst;
				const on = o.isSkinnedMesh ? true : inst ? inst.some(([s, , , vis, out]) => vis && !out && near(s)) : o.layers.isEnabled(0) && drawn(o) && near(o);
				if (on) o.layers.enable(CONTACT_LAYER); else o.layers.disable(CONTACT_LAYER);
			}
			const prev = renderer.getRenderTarget(), over = scene.overrideMaterial, ac = renderer.autoClear, mw = scene.matrixWorldAutoUpdate, al = renderer.getClearAlpha();
			renderer.getClearColor(clear);
			renderer.setClearColor(0x000000, 0);
			renderer.autoClear = false;
			scene.overrideMaterial = depth;
			scene.matrixWorldAutoUpdate = false;
			renderer.setRenderTarget(a);
			renderer.clear();
			renderer.render(scene, cam);
			scene.overrideMaterial = over;
			scene.matrixWorldAutoUpdate = mw;
			pass(a, b, 1, 0);
			pass(b, a, 0, 1);
			uniforms.uContactOn.value = 1;
			renderer.setClearColor(clear, al);
			renderer.autoClear = ac;
			renderer.setRenderTarget(prev);
		},
	};
}
