// Kitchen environment: kitchen.glb (environment track) with lightmaps on UV1, or the stand-in.
// Also the viewer hook: install(root, ctx) applies the same material fix-ups to kitchen.glb.
import * as THREE from "three";
import { tryGLTF } from "../engine/assets.js";
import { applyLightmaps } from "../engine/lighting.js";
import { buildKitchenStandin } from "../engine/standins.js";

export async function loadKitchen(quality) {
	const gltf = await tryGLTF("/assets/models/kitchen.glb");
	let root, standin = false, gltfLights = [];
	if (gltf) {
		root = gltf.scene;
		root.name = root.name || "kitchen";
		root.traverse((o) => { if (o.isLight) gltfLights.push(o); });
		const n = await applyLightmaps(root);
		root.userData.lightmapped = n;
	} else {
		root = buildKitchenStandin();
		standin = true;
	}
	prepare(root, quality);
	const sockets = collectSockets(root);
	return { root, sockets, gltfLights, standin, gltf };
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
