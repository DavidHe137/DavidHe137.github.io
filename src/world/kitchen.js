// Kitchen environment: kitchen.glb (environment track) with lightmaps on UV1, or the stand-in.
// Also the viewer hook: install(root, ctx) applies the same material fix-ups to kitchen.glb.
import * as THREE from "three";
import { tryGLTF } from "../engine/assets.js";
import { applyLightmaps, applyLightmapManifest, loadLightsManifest } from "../engine/lighting.js";
import { buildKitchenStandin } from "../engine/standins.js";

export async function loadKitchen(quality) {
	const gltf = await tryGLTF("/assets/models/kitchen.glb");
	let root, standin = false, gltfLights = [], manifest = null, lightsManifest = null, pendants = [];
	if (gltf) {
		root = gltf.scene;
		root.name = root.name || "kitchen";
		root.traverse((o) => { if (o.isLight) gltfLights.push(o); });
		// environment-track contract: assets/textures/lightmaps/{lightmaps,lights}.json (+ per-material extras)
		manifest = await applyLightmapManifest(root);
		const n = await applyLightmaps(root);
		root.userData.lightmapped = n + (manifest ? Object.keys(manifest.lightmaps || {}).length : 0);
		lightsManifest = await loadLightsManifest();
		// pendant shades in the model: put the engine's key lights inside them
		const box = new THREE.Box3();
		root.updateMatrixWorld(true);
		const seen = new Set();
		root.traverse((o) => {
			if (!/pendant/i.test(o.name) || !o.isMesh) return;
			let n = o; while (n.parent && /pendant/i.test(n.parent.name)) n = n.parent;
			if (seen.has(n)) return;
			seen.add(n);
			box.setFromObject(n);
			const c = box.getCenter(new THREE.Vector3());
			pendants.push(new THREE.Vector3(c.x, box.min.y + 0.035, c.z));
		});
	} else {
		root = buildKitchenStandin();
		standin = true;
	}
	prepare(root, quality);
	const sockets = collectSockets(root);
	return { root, sockets, gltfLights, standin, gltf, manifest, lightsManifest, pendants };
}

export function collectSockets(root) {
	const sockets = {};
	root.updateMatrixWorld(true);
	root.traverse((o) => { if (/^socket_/.test(o.name)) sockets[o.name] = o; });
	return sockets;
}

// Material conventions by name prefix (SPEC §5).
export function prepare(root, quality = { anisotropy: 8 }) {
	root.traverse((o) => {
		if (!o.isMesh) return;
		const mats = Array.isArray(o.material) ? o.material : [o.material];
		const isGlass = mats.some((m) => /^GLASS_/.test(m.name) || /^GLASS_/.test(o.name));
		o.castShadow = !isGlass && o.castShadow !== false;
		o.receiveShadow = true;
		for (const m of mats) {
			for (const k of ["map", "normalMap", "roughnessMap", "metalnessMap", "aoMap", "emissiveMap"]) if (m[k]) m[k].anisotropy = quality.anisotropy;
			if (/^GLASS_window/.test(m.name)) {
				// The city is rendered in a separate far pass, so transmission can't see it. Thin window glass
				// is reflection-only: additive specular + env, nearly invisible head-on, glinting at grazing angles.
				o.material = windowGlass(m);
				o.renderOrder = 10;
				o.castShadow = false;
				continue;
			}
			if (/^GLASS_/.test(m.name) || /^GLASS_/.test(o.name)) {
				m.transparent = true;
				m.depthWrite = false;
				if (m.transmission > 0 && quality.name === "low") { m.transmission = 0; m.opacity = 0.25; }
				o.renderOrder = 10;
			}
		}
	});
}

// Viewer hook (tools/web/viewer.html?model=/assets/models/kitchen.glb)
export async function install(root, ctx) {
	await applyLightmaps(root);
	prepare(root, { anisotropy: 8, name: ctx.quality });
}

let _windowGlass;
function windowGlass(src) {
	if (_windowGlass) return _windowGlass;
	_windowGlass = new THREE.MeshPhysicalMaterial({ name: src.name, color: "#000000", roughness: 0.035, metalness: 0, ior: 1.52, specularIntensity: 1, envMapIntensity: 0.9, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide });
	return _windowGlass;
}
