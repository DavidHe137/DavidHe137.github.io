// The cooker hood's lamps (lean path). The bake left them off, so the hob, where half the cooking happens, sat in the
// dark at the edge of the frame. Two halves: the baked room is unlit, so its texels under the hood are multiplied by the
// lamp's falloff; the rats, pots and pans get a real spot light in the same place: the fridge's interior light, which had
// nothing to do (the fridge is shut), so no shader gains a light.
import * as THREE from "three";

export const HOOD = { pos: [1.4, 1.6, -0.34], gain: 1.5, intensity: 5.5, color: "#ffd9ae" };

export function hoodLight(scene, root) {
	const [x, y, z] = HOOD.pos;
	const tint = new THREE.Color(HOOD.color).multiplyScalar(HOOD.gain);
	const v3 = (a) => `vec3(${a.map((v) => v.toFixed(4)).join(", ")})`;
	root.traverse((o) => {
		const m = o.material;
		if (!o.isMesh || !/^BAKED_/.test(m?.name || "") || m.userData.hood) return;
		m.userData.hood = true;
		const before = m.onBeforeCompile, key = m.customProgramCacheKey?.() ?? "";
		m.onBeforeCompile = (sh, r) => {
			before?.call(m, sh, r);
			sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vHoodW;")
				.replace("#include <project_vertex>", "#include <project_vertex>\nvHoodW = (modelMatrix * vec4(transformed, 1.0)).xyz;");
			sh.fragmentShader = sh.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vHoodW;")
				.replace("#include <opaque_fragment>", /* glsl */ `{
					vec3 hd = vHoodW - ${v3([x, y, z])};
					float hl = length(hd * vec3(0.8, 1.0, 1.0)), hc = -hd.y / max(hl, 1e-3); // (a wide lamp: two bulbs side by side)
					outgoingLight *= 1.0 + ${v3(tint.toArray())} * smoothstep(0.3, 0.9, hc) * min(1.0, 0.42 / (hl * hl + 0.02));
				}
				#include <opaque_fragment>`);
		};
		m.customProgramCacheKey = () => key + "|hood";
		m.needsUpdate = true;
	});
	const l = scene.getObjectByName("light_fridge");
	if (!l?.isSpotLight) return null;
	l.name = "light_hood";
	l.position.set(x, y, z);
	l.target.position.set(x, 0.9, z);
	scene.add(l, l.target);
	l.color.set(HOOD.color); l.intensity = HOOD.intensity; l.distance = 2; l.angle = 0.95; l.penumbra = 0.9; l.castShadow = false;
	l.updateMatrixWorld(); l.target.updateMatrixWorld();
	return l;
}
