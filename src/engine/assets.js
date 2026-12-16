// Asset loading: glTF (+meshopt, KTX2), HDR/EXR, images, JSON. Every loader is optional-friendly:
// tryGLTF() resolves null for missing files so the page always runs with stand-ins.
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { KTX2Loader } from "three/addons/loaders/KTX2Loader.js";
import { HDRLoader } from "three/addons/loaders/HDRLoader.js";
import { EXRLoader } from "three/addons/loaders/EXRLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";

export const manager = new THREE.LoadingManager();
const progress = { loaded: 0, total: 0, listeners: new Set() };
manager.onProgress = (_url, loaded, total) => { progress.loaded = loaded; progress.total = total; progress.listeners.forEach((f) => f(loaded / Math.max(total, 1))); };
export const onProgress = (f) => progress.listeners.add(f);

let gltfLoader_, ktx2;
export function initLoaders(renderer) {
	ktx2 = new KTX2Loader(manager).setTranscoderPath("https://cdn.jsdelivr.net/npm/three@0.187.0/examples/jsm/libs/basis/").detectSupport(renderer);
	gltfLoader_ = new GLTFLoader(manager).setMeshoptDecoder(MeshoptDecoder).setKTX2Loader(ktx2);
}

const exists = new Map();
// Bundled build (tools/build.mjs): the served asset/content/src files are known at build time, so existence checks
// are answered locally instead of costing one HEAD round trip each (the boot sequence is serial: ~10 of them).
// eslint-disable-next-line no-undef
const BUILD_FILES = typeof __BUILD_FILES__ !== "undefined" ? new Set(__BUILD_FILES__) : null;
export async function head(url) {
	if (BUILD_FILES) { const u = new URL(url, location.href); if (u.origin === location.origin) return BUILD_FILES.has(decodeURIComponent(u.pathname)); }
	if (exists.has(url)) return exists.get(url);
	const p = fetch(url, { method: "HEAD" }).then((r) => r.ok && !/text\/html/.test(r.headers.get("content-type") || "")).catch(() => false);
	exists.set(url, p);
	return p;
}

export const gltfLoader = () => gltfLoader_;
export async function tryGLTF(url) {
	if (!(await head(url))) return null;
	try { return await gltfLoader_.loadAsync(url); }
	catch (e) { console.warn(`[assets] ${url} failed, using stand-in`, e); return null; }
}

export async function tryHDR(url) {
	if (!(await head(url))) return null;
	try {
		const loader = url.endsWith(".exr") ? new EXRLoader(manager) : new HDRLoader(manager);
		const t = await loader.loadAsync(url);
		t.mapping = THREE.EquirectangularReflectionMapping;
		return t;
	} catch (e) { console.warn(`[assets] ${url} failed`, e); return null; }
}

const texLoader = new THREE.TextureLoader(manager);
export async function tryTexture(url, { srgb = true, flipY = false, channel = 0 } = {}) {
	if (!(await head(url))) return null;
	try {
		let t;
		if (url.endsWith(".ktx2")) t = await ktx2.loadAsync(url);
		else if (url.endsWith(".hdr") || url.endsWith(".exr")) return await tryHDR(url);
		else t = await texLoader.loadAsync(url);
		t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
		t.flipY = flipY;
		t.channel = channel;
		return t;
	} catch (e) { console.warn(`[assets] ${url} failed`, e); return null; }
}

export async function json(url) {
	const r = await fetch(url);
	if (!r.ok) throw new Error(`${url}: ${r.status}`);
	return r.json();
}

export function loadImage(src) {
	return new Promise((resolve) => {
		const img = new Image();
		img.crossOrigin = "anonymous";
		img.onload = () => resolve(img);
		img.onerror = () => resolve(null);
		img.src = src;
	});
}

// Optional module import (other tracks' src/ files). Resolves null if missing or broken.
// (tools/build.mjs passes a static import() thunk for each literal "/src/..." url: bundled, no HEAD probe)
export async function tryImport(url, bundled) {
	if (!bundled && !(await head(url))) return null;
	try { return await (bundled ? bundled() : import(url)); }
	catch (e) { console.error(`[assets] module ${url} failed to import`, e); return null; }
}

export function countScene(root) {
	let tris = 0, meshes = 0;
	root.traverse((o) => {
		if (!o.isMesh || !o.visible) return;
		meshes++;
		const g = o.geometry;
		const n = g.index ? g.index.count : g.attributes.position?.count || 0;
		tris += (n / 3) * (o.isInstancedMesh ? o.count : 1);
	});
	return { tris: Math.round(tris), meshes };
}

// ------------------------------------------------------------------ static batching (engine perf unit)
// batchStatic(roots, { scene }) merges static, opaque meshes into a few big meshes to cut draw calls in
// every pass (main + each shadow map). Owned by the engine perf unit; see docs/agent-notes/engine-perf.md.
//   * "Plain" materials (MeshStandard/MeshPhysical with no textures and no physical extras) collapse into ONE
//     material per (side, flatShading, castShadow, receiveShadow) key: colour, roughness, metalness and
//     emissive are baked into vertex attributes, so the look is unchanged.
//   * collapseTextures: r (m) — low tier: textured static meshes smaller than r join the plain batch with
//     their base-colour map's average colour (normal/roughness maps dropped). Off (0) by default.
//   * Textured or special materials merge only with meshes that share the exact same material.
//   * Skipped: skinned / instanced / morphing / multi-material meshes, transparent or alpha-tested materials,
//     anything under dyn_* / stand_* / state_* / holder_* / socket_* nodes, and anything already hidden.
//   * The originals stay in the hierarchy (bounds, name lookups and sockets keep working) but are hidden.
//   * Self-healing: update() checks every few frames that each source is still effectively visible and has
//     not moved. If one has (a director adopted it, a state toggled it), its whole batch dissolves and the
//     originals come back. scene.userData.staticVersion bumps whenever the static set changes.
//   * Every mesh it treats as static (merged ones and unmerged static leftovers) gets userData.staticShadow,
//     which the cached static shadow map in post.js uses.
const SKIP_NODE = /^(dyn_|state_|holder_|socket_|col_)/; // stand_* meshes are static furniture: batchable (self-healing covers a move)
const PHYS_EXTRAS = ["clearcoat", "sheen", "transmission", "iridescence", "anisotropy", "dispersion"];
const TEX_KEYS = ["map", "normalMap", "roughnessMap", "metalnessMap", "aoMap", "emissiveMap", "lightMap", "bumpMap", "displacementMap", "alphaMap", "clearcoatMap", "clearcoatNormalMap", "sheenColorMap", "transmissionMap", "thicknessMap", "specularIntensityMap", "specularColorMap", "iridescenceMap", "anisotropyMap", "envMap"];
function isPlain(m) {
	if (!(m.isMeshStandardMaterial || m.isMeshLambertMaterial)) return false; // Lambert: the lean path (lean.js)
	if (TEX_KEYS.some((k) => m[k])) return false;
	if (m.isMeshPhysicalMaterial && (PHYS_EXTRAS.some((k) => m[k] > 0) || m.specularIntensity !== 1 || m.specularColor.getHex() !== 0xffffff || Math.abs(m.ior - 1.5) > 1e-3)) return false;
	if (m.vertexColors || m.onBeforeCompile !== THREE.Material.prototype.onBeforeCompile || (m.envMapIntensity ?? 1) !== 1 || m.wireframe) return false;
	return true;
}
function floatAttr(a, n) {
	const out = new Float32Array(n * a.itemSize);
	for (let i = 0; i < n; i++) for (let c = 0; c < a.itemSize; c++) out[i * a.itemSize + c] = a.getComponent(i, c);
	return new THREE.BufferAttribute(out, a.itemSize);
}
// Low-tier option: a small textured prop can join the plain batch with its base-colour texture's average colour.
const _avg = new Map();
function averageColor(tex) {
	if (_avg.has(tex)) return _avg.get(tex);
	let c = null;
	try {
		const img = tex.image;
		if (img && (img.width || img.videoWidth)) {
			const cv = document.createElement("canvas"); cv.width = cv.height = 8;
			const g = cv.getContext("2d", { willReadFrequently: true });
			g.drawImage(img, 0, 0, 8, 8);
			const d = g.getImageData(0, 0, 8, 8).data;
			let r = 0, gg = 0, b = 0;
			for (let i = 0; i < d.length; i += 4) { r += d[i]; gg += d[i + 1]; b += d[i + 2]; }
			const n = d.length / 4;
			c = new THREE.Color().setRGB(r / n / 255, gg / n / 255, b / n / 255, tex.colorSpace === THREE.SRGBColorSpace ? THREE.SRGBColorSpace : THREE.LinearSRGBColorSpace);
		}
	} catch { c = null; }
	_avg.set(tex, c);
	return c;
}
function collapsible(m, mesh, maxR) {
	if (!m.isMeshStandardMaterial || m.transmission > 0) return false; // clearcoat/sheen are dropped on the collapse tier
	if (m.emissiveMap || m.alphaMap || m.lightMap || m.vertexColors || m.envMapIntensity !== 1 || m.onBeforeCompile !== THREE.Material.prototype.onBeforeCompile) return false;
	const g = mesh.geometry; if (!g.boundingSphere) g.computeBoundingSphere();
	if (g.boundingSphere.radius * mesh.matrixWorld.getMaxScaleOnAxis() > maxR) return false;
	return !m.map || !!averageColor(m.map);
}

let _plainMats = new Map();
function plainMaterial(key, side, flat) {
	if (_plainMats.has(key)) return _plainMats.get(key);
	const m = new THREE.MeshStandardMaterial({ name: "BATCH_plain", vertexColors: true, side, flatShading: flat, roughness: 1, metalness: 1 });
	m.onBeforeCompile = (sh) => {
		sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nattribute vec2 pbrRM; attribute vec3 pbrE; varying vec2 vPbrRM; varying vec3 vPbrE;")
			.replace("#include <begin_vertex>", "#include <begin_vertex>\nvPbrRM = pbrRM; vPbrE = pbrE;");
		sh.fragmentShader = sh.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec2 vPbrRM; varying vec3 vPbrE;")
			.replace("#include <roughnessmap_fragment>", "float roughnessFactor = vPbrRM.x;")
			.replace("#include <metalnessmap_fragment>", "float metalnessFactor = vPbrRM.y;")
			.replace("#include <emissivemap_fragment>", "#include <emissivemap_fragment>\ntotalEmissiveRadiance = vPbrE;");
	};
	m.customProgramCacheKey = () => "batchPlain";
	_plainMats.set(key, m);
	return m;
}
const _mw = new THREE.Matrix4(), _nm = new THREE.Matrix3(), _v = new THREE.Vector3();
function bakeGeometry(mesh, plain, attrNames, collapsed = false, space = null) {
	const g = mesh.geometry, n = g.attributes.position.count;
	const out = new THREE.BufferGeometry();
	for (const k of attrNames) out.setAttribute(k, floatAttr(g.attributes[k], n));
	if (plain) {
		const m = mesh.material, e = m.emissive.clone().multiplyScalar(m.emissiveIntensity);
		const c = collapsed && m.map ? m.color.clone().multiply(averageColor(m.map)) : m.color;
		const col = new Float32Array(n * 3), rm = new Float32Array(n * 2), em = new Float32Array(n * 3);
		for (let i = 0; i < n; i++) { col.set([c.r, c.g, c.b], i * 3); rm.set([m.roughness, m.metalness], i * 2); em.set([e.r, e.g, e.b], i * 3); }
		out.setAttribute("color", new THREE.BufferAttribute(col, 3));
		out.setAttribute("pbrRM", new THREE.BufferAttribute(rm, 2));
		out.setAttribute("pbrE", new THREE.BufferAttribute(em, 3));
	}
	let idx = g.index ? Array.from(g.index.array) : Array.from({ length: n }, (_, i) => i);
	if (g.drawRange.count < idx.length || g.drawRange.start > 0) idx = idx.slice(g.drawRange.start, g.drawRange.start + Math.min(idx.length, g.drawRange.count));
	mesh.updateWorldMatrix(true, false);
	const M = space ? new THREE.Matrix4().copy(space).invert().multiply(mesh.matrixWorld) : mesh.matrixWorld;
	if (M.determinant() < 0) for (let i = 0; i < idx.length; i += 3) { const t = idx[i + 1]; idx[i + 1] = idx[i + 2]; idx[i + 2] = t; }
	out.setIndex(idx);
	out.applyMatrix4(M);
	return out;
}
function mergeInto(geos) {
	let nv = 0, ni = 0;
	for (const g of geos) { nv += g.attributes.position.count; ni += g.index.count; }
	const out = new THREE.BufferGeometry();
	for (const k of Object.keys(geos[0].attributes)) {
		const size = geos[0].attributes[k].itemSize, arr = new Float32Array(nv * size);
		let o = 0;
		for (const g of geos) { arr.set(g.attributes[k].array, o); o += g.attributes[k].array.length; }
		out.setAttribute(k, new THREE.BufferAttribute(arr, size));
	}
	const index = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni);
	let v0 = 0, i0 = 0;
	for (const g of geos) { const a = g.index.array; for (let i = 0; i < a.length; i++) index[i0++] = a[i] + v0; v0 += g.attributes.position.count; }
	out.setIndex(new THREE.BufferAttribute(index, 1));
	out.computeBoundingSphere(); out.computeBoundingBox();
	return out;
}
function batchable(o) {
	const m = o.material, g = o.geometry;
	return !o.isSkinnedMesh && !o.isInstancedMesh && !Array.isArray(m) && !g.morphAttributes?.position && !g.isInstancedBufferGeometry && !!g.attributes.position && !!g.attributes.normal
		&& (m.isMeshStandardMaterial || m.isMeshLambertMaterial) && !m.transparent && !(m.alphaTest > 0) && m.opacity === 1 && o.onBeforeRender === THREE.Object3D.prototype.onBeforeRender && o.renderOrder === 0 && o.layers.mask === 1 && !o.userData.noBatch && !o.userData.batched;
}
function effectivelyVisible(o, stop) { for (let p = o.parent; p && p !== stop; p = p.parent) if (!p.visible) return false; return true; }

// dyn_* templates (props.dyn) sit visible at the world origin, inside the pendant shadow frustums: ~48 meshes
// drawn every frame in the main pass and every shadow map, never seen. Hide each template; an instance-level
// clone() re-shows the copy, so consumers that clone them (director adoptProp/visualFor, props.spawnSlice,
// pluckBasil) get exactly what they got before.
export function hideTemplates(root, re = /^dyn_/) {
	let n = 0;
	for (const c of root?.children || []) {
		if (!re.test(c.name) || !c.visible) continue;
		c.visible = false;
		c.clone = function (recursive) { const o = THREE.Object3D.prototype.clone.call(this, recursive); o.visible = true; delete o.clone; return o; };
		n++;
	}
	return n;
}

export function batchStatic(roots, { scene, minBatch = 2, checkEvery = 15, templates = true, collapseTextures = 0, cell = 1.0 } = {}) {
	roots = roots.filter(Boolean);
	const hiddenTemplates = templates ? roots.reduce((s, r) => s + hideTemplates(r), 0) : 0;
	const groups = new Map();
	const statics = [];
	for (const root of roots) {
		root.updateMatrixWorld(true);
		const walk = (o) => {
			if (!o.visible || SKIP_NODE.test(o.name)) return;
			if (o.isMesh) {
				statics.push(o);
				const m = o.material, g = o.geometry;
				const ok = batchable(o);
				if (ok) {
					const collapsed = !isPlain(m) && collapseTextures > 0 && collapsible(m, o, collapseTextures);
					const plain = collapsed || isPlain(m);
					const attrs = plain ? ["position", "normal"] : Object.keys(g.attributes).sort();
					if (!g.attributes.normal || attrs.some((k) => g.attributes[k].isInterleavedBufferAttribute && !g.attributes[k].getComponent)) { /* unusual: leave */ }
					else {
						// spatial chunks (cell m, 3D) keep frustum culling useful: one room-wide batch is always drawn
						const wp = o.getWorldPosition(_v), ck = cell > 0 ? `|${Math.floor(wp.x / cell)},${Math.floor(wp.y / cell)},${Math.floor(wp.z / cell)}` : "";
						const key = (plain ? `plain|${m.side}|${m.flatShading}|${o.castShadow}|${o.receiveShadow}` : `mat|${m.uuid}|${o.castShadow}|${o.receiveShadow}|${attrs.join(",")}`) + ck;
						if (!groups.has(key)) groups.set(key, { plain, attrs, list: [], material: m });
						groups.get(key).list.push(o);
						if (collapsed) o.userData.batchCollapsed = true;
					}
				}
			}
			for (const c of o.children) walk(c);
		};
		walk(root);
	}
	const batches = [];
	const host = new THREE.Group();
	host.name = "static_batches";
	for (const [key, G] of groups) {
		if (G.list.length < minBatch) continue;
		const geos = G.list.map((o) => bakeGeometry(o, G.plain, G.attrs, !!o.userData.batchCollapsed));
		const mat = G.plain ? plainMaterial(`${G.material.side}|${G.material.flatShading}`, G.material.side, G.material.flatShading) : G.material;
		const mesh = new THREE.Mesh(mergeInto(geos), mat);
		geos.forEach((g) => g.dispose());
		mesh.name = "batch_" + (G.plain ? "plain" : G.material.name || "mat") + "_" + batches.length;
		mesh.castShadow = G.list[0].castShadow; mesh.receiveShadow = G.list[0].receiveShadow;
		mesh.matrixAutoUpdate = false;
		mesh.userData.staticShadow = true;
		const sources = G.list.map((o) => ({ o, mw: o.matrixWorld.clone() }));
		for (const s of sources) { s.o.visible = false; s.o.userData.batched = mesh; }
		host.add(mesh);
		batches.push({ mesh, sources });
	}
	scene.add(host);
	// unmerged static leftovers also go in the cached shadow map, watched the same way
	const loose = statics.filter((o) => !o.userData.batched).map((o) => { o.userData.staticShadow = true; return { o, mw: o.matrixWorld.clone(), vis: true }; });
	scene.userData.staticVersion = (scene.userData.staticVersion || 0) + 1;
	const stats = { batches: batches.length, loose: loose.length, hiddenTemplates, merged: batches.reduce((s, b) => s + b.sources.length, 0), dissolved: 0 };
	let frame = 0;
	const dissolve = (b) => {
		for (const s of b.sources) { s.o.visible = true; s.o.userData.batched = null; s.o.userData.staticShadow = false; }
		b.mesh.removeFromParent(); b.mesh.geometry.dispose();
		batches.splice(batches.indexOf(b), 1);
		stats.dissolved++; stats.batches = batches.length;
		scene.userData.staticVersion++;
		console.info(`[engine] static batch ${b.mesh.name} dissolved (a source moved or was hidden)`);
	};
	return {
		stats,
		batches,
		update() {
			if (++frame % checkEvery) return;
			for (const b of [...batches]) {
				for (const s of b.sources) {
					// a source whose ancestor got hidden, or that moved, or that something re-showed: dissolve
					if (s.o.visible || !effectivelyVisible(s.o, null) || !s.o.matrixWorld.equals(s.mw) || !s.o.parent) { dissolve(b); break; }
				}
			}
			for (let i = loose.length - 1; i >= 0; i--) {
				const s = loose[i];
				if (!s.o.visible || !effectivelyVisible(s.o, null) || !s.o.matrixWorld.equals(s.mw) || !s.o.parent) {
					s.o.userData.staticShadow = false; loose.splice(i, 1); stats.loose = loose.length;
					scene.userData.staticVersion++;
				}
			}
		},
		dispose() { for (const b of [...batches]) dissolve(b); host.removeFromParent(); },
	};
}

// batchRigid(holders, { scene }): the same merge for things that MOVE as rigid units (the director's obj_*
// holders: a pot = 7 meshes, a wok = 5, each tomato 4). Each holder's eligible sub-meshes merge, in the
// holder's own space, into one mesh per material key that is parented to the holder, so it follows the
// holder for free. Self-healing: if a source's transform relative to its holder changes, or its visibility
// relative to the holder changes (state_* toggles, a part flying off), that batch dissolves.
// `holders` may be a function returning the current list. New holders are picked up by update().
export function batchRigid(holders, { scene, checkEvery = 10, minBatch = 2 } = {}) {
	const done = new WeakSet();
	const batches = [];
	const stats = { holders: 0, batches: 0, merged: 0, dissolved: 0 };
	const rel = (o, h) => new THREE.Matrix4().copy(h.matrixWorld).invert().multiply(o.matrixWorld);
	const visTo = (o, h) => { for (let p = o; p && p !== h; p = p.parent) if (!p.visible) return false; return true; };
	function build(h) {
		done.add(h);
		h.updateMatrixWorld(true);
		const groups = new Map();
		h.traverse((o) => {
			if (!o.isMesh || o.parent === null || !visTo(o, h)) return;
			for (let p = o.parent; p && p !== h; p = p.parent) if (/^state_/.test(p.name)) return;
			if (!batchable(o)) return;
			const m = o.material, plain = isPlain(m), attrs = plain ? ["position", "normal"] : Object.keys(o.geometry.attributes).sort();
			const key = plain ? `plain|${m.side}|${m.flatShading}|${o.castShadow}|${o.receiveShadow}` : `mat|${m.uuid}|${o.castShadow}|${o.receiveShadow}|${attrs.join(",")}`;
			if (!groups.has(key)) groups.set(key, { plain, attrs, material: m, list: [] });
			groups.get(key).list.push(o);
		});
		let any = false;
		for (const G of groups.values()) {
			if (G.list.length < minBatch) continue;
			const geos = G.list.map((o) => bakeGeometry(o, G.plain, G.attrs, false, h.matrixWorld));
			const mesh = new THREE.Mesh(mergeInto(geos), G.plain ? plainMaterial(`${G.material.side}|${G.material.flatShading}`, G.material.side, G.material.flatShading) : G.material);
			geos.forEach((g) => g.dispose());
			mesh.name = "rigid_" + h.name;
			mesh.castShadow = G.list[0].castShadow; mesh.receiveShadow = G.list[0].receiveShadow;
			mesh.userData.noBatch = true;
			const sources = G.list.map((o) => ({ o, rel: rel(o, h) }));
			for (const s of sources) { s.o.visible = false; s.o.userData.batched = mesh; }
			h.add(mesh);
			batches.push({ h, mesh, sources });
			stats.merged += sources.length; any = true;
		}
		if (any) stats.holders++;
		stats.batches = batches.length;
	}
	const list = () => (typeof holders === "function" ? holders() : holders).filter(Boolean);
	for (const h of list()) build(h);
	let frame = 0;
	const retry = new Map(); // holder -> { at, wait }: re-merge after a state change settles (backoff doubles)
	const dissolve = (b) => {
		for (const s of b.sources) { s.o.visible = true; s.o.userData.batched = null; }
		b.mesh.removeFromParent(); b.mesh.geometry.dispose();
		batches.splice(batches.indexOf(b), 1);
		stats.dissolved++; stats.batches = batches.length;
		const r = retry.get(b.h) || { wait: 60 };
		r.wait = Math.min(r.wait * 2, 3600); r.at = frame + r.wait;
		retry.set(b.h, r);
	};
	const _r = new THREE.Matrix4(), _q = new THREE.Matrix4();
	// inverse(holder) * source is recomputed from moving matrices: compare with a tolerance (1e-4 m / rad-ish)
	const near = (a, b) => { const x = a.elements, y = b.elements; for (let i = 0; i < 16; i++) if (Math.abs(x[i] - y[i]) > 1e-4) return false; return true; };
	return {
		stats, batches,
		update() {
			if (++frame % checkEvery) return;
			for (const h of list()) if (!done.has(h)) build(h);
			for (const [h, r] of retry) if (frame >= r.at && !batches.some((b) => b.h === h)) { r.at = Infinity; build(h); }
			for (const b of [...batches]) {
				const { h } = b;
				_r.copy(h.matrixWorld).invert();
				for (const s of b.sources) {
					// sources are hidden by us, so check their ancestors' visibility up to the holder
					if (s.o.visible || !s.o.parent || !visTo(s.o.parent, h) || !near(_q.copy(_r).multiply(s.o.matrixWorld), s.rel)) { dissolve(b); break; }
				}
			}
		},
		dispose() { for (const b of [...batches]) dissolve(b); },
	};
}

// capTextures(root, maxSize): runtime texture downscale for weak tiers (engine perf unit). Call it on a loaded
// glb root BEFORE it is first rendered, so the full-size image is never uploaded. Image-backed textures (glTF
// WebP/PNG/JPEG as ImageBitmap or <img>) larger than maxSize are redrawn into a canvas of at most maxSize on
// their longer side (power-of-two sizes stay power-of-two); DataTextures (EXR lightmaps, LUTs) are left alone.
// Why: the full scene references ~1.15 GB of uncompressed RGBA8 + mips (107 textures >= 1024², mostly 2K
// col/nrm/orm sets). Capping low at 1024 cuts that ~4x. KTX2 would be better still (see engine-perf notes).
const _capped = new Map(); // source image -> canvas (glTF textures share source images)
export function capTextures(root, maxSize) {
	if (!root || !(maxSize > 0)) return { capped: 0, savedMB: 0 };
	let capped = 0, saved = 0;
	const seen = new Set();
	root.traverse((o) => {
		const mats = o.material ? (Array.isArray(o.material) ? o.material : [o.material]) : [];
		for (const m of mats) for (const k of TEX_KEYS) {
			const t = m[k];
			if (!t || seen.has(t) || t.isDataTexture || t.isCompressedTexture || t.isRenderTargetTexture) continue;
			seen.add(t);
			const img = t.image, w = img?.width, h = img?.height;
			if (!w || !h || Math.max(w, h) <= maxSize) continue;
			if (!(typeof ImageBitmap !== "undefined" && img instanceof ImageBitmap) && !(img instanceof HTMLImageElement) && !(img instanceof HTMLCanvasElement)) continue;
			let cv = _capped.get(img);
			if (!cv) {
				const s = maxSize / Math.max(w, h);
				cv = document.createElement("canvas");
				cv.width = Math.max(1, Math.round(w * s)); cv.height = Math.max(1, Math.round(h * s));
				const g = cv.getContext("2d");
				g.imageSmoothingQuality = "high";
				g.drawImage(img, 0, 0, cv.width, cv.height);
				_capped.set(img, cv);
				saved += (w * h - cv.width * cv.height) * 4 * 1.33;
			}
			t.image = cv;
			t.needsUpdate = true;
			capped++;
		}
	});
	return { capped, savedMB: +(saved / 1048576).toFixed(1) };
}
