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
export async function head(url) {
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
export async function tryImport(url) {
	if (!(await head(url))) return null;
	try { return await import(url); }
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
