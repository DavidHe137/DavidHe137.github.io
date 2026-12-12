// Props track runtime (SPEC §5, §10). Owner: props track.
//
//   import { createProps } from "./world/props.js";
//   const props = await createProps({ quality: "high" | "medium" | "low", url?, effects?: true, renderer? });
//   scene.add(props.object);                 // root "props", static props already in world placement
//   props.dyn.knife, props.dyn.spoon ...     // dyn_* nodes (detached, at origin, grip at origin) keyed without the prefix
//   props.stands.chef, props.stands.reader   // stand_* nodes (in world placement) each with .userData.top = socket_stand_top
//   props.sockets["socket_board_center"]     // every socket_* empty by name
//   props.update(t, camera)                  // t = seconds (deterministic: pass the frozen clock), camera for sprite sorting
//   props.haze                               // { motes: Points, setLight(dirVec3, colour) } dust-mote helper (also in object)
//   props.makeDust({ box, count, colour })   // extra dust-mote volumes for the engine (returns a Points to add & update via props.update)
//   props.dispose()
//
// Grip convention for held props: origin = right-hand grip, long axis = local +Z with the
// working end (spoon bowl, knife tip) toward +Z, the tool's top (spoon concave face, knife spine)
// toward +Y. socket_hand_L marks the second hand. Food props: origin at centre, +Y up.
//
// Material prefixes handled here: FOOD_* (wrap-lit subsurface tint from material extras
// `sss` [r,g,b] + `sss_strength`), LIQUID_* (animated stew surface), GLASS_* (transmission).
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";

const DEFAULT_URL = new URL("../../assets/models/props.glb", import.meta.url).href;

export async function createProps({ quality = "high", url = DEFAULT_URL, effects = true, renderer = null } = {}) {
	const gltf = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(url);
	const object = gltf.scene.getObjectByName("props") || gltf.scene;
	object.removeFromParent?.();
	const dyn = {}, stands = {}, sockets = {};
	const updaters = [];
	object.traverse((o) => {
		if (o.name.startsWith("socket_")) sockets[o.name] = sockets[o.name] || o;
		if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; patchMaterial(o, updaters); }
	});
	for (const c of [...object.children]) {
		if (c.name.startsWith("dyn_")) dyn[c.name.slice(4)] = c;
		if (c.name.startsWith("stand_")) { stands[c.name.slice(6)] = c; c.userData.top = c.getObjectByName("socket_stand_top"); }
	}
	const api = { object, dyn, stands, sockets, update: (t, cam) => updaters.forEach((u) => u(t, cam)), dispose: () => {} };
	return api;
}

function patchMaterial(mesh, updaters) {
	const m = mesh.material;
	if (!m || m.userData.__patched) return;
	m.userData.__patched = true;
}
