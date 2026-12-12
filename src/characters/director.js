// Director (animation track) — work in progress. See bottom of file for the API sketch.
import * as THREE from "three";

// ---------------------------------------------------------------------------------
// Stand-in props, built in the *tool frame* convention used by rat_anims.glb:
//   origin = primary grip (where prop.R sits), +Y = toward the tip / working end,
//   +Z = spine (knife) or bowl opening (spoon). Real dyn_* nodes from props.glb are
//   mapped onto this convention with PROP_AXES below.
// ---------------------------------------------------------------------------------
export function makeStandIns() {
	const wood = new THREE.MeshStandardMaterial({ color: "#6b4426", roughness: 0.55 });
	const steel = new THREE.MeshStandardMaterial({ color: "#c9ccd1", roughness: 0.22, metalness: 1 });
	const out = {};
	{
		const g = new THREE.Group();
		const h = new THREE.Mesh(new THREE.CapsuleGeometry(0.0055, 0.07, 4, 12), wood);
		h.position.y = -0.022;
		const s = new THREE.Shape();
		s.moveTo(0.022, -0.004); s.lineTo(0.03, -0.034); s.lineTo(0.11, -0.033); s.quadraticCurveTo(0.128, -0.03, 0.135, -0.006); s.lineTo(0.022, -0.001); s.closePath();
		const bg = new THREE.ExtrudeGeometry(s, { depth: 0.0012, bevelEnabled: false });
		bg.translate(0, 0, -0.0006);
		// shape drawn in (x=along, y=down); rotate so along->+Y, down->-Z
		bg.applyMatrix4(new THREE.Matrix4().makeBasis(new THREE.Vector3(0, 1, 0), new THREE.Vector3(0, 0, 1), new THREE.Vector3(1, 0, 0)));
		const b = new THREE.Mesh(bg, steel);
		g.add(h, b);
		out.knife = g;
	}
	{
		const g = new THREE.Group();
		const h = new THREE.Mesh(new THREE.CapsuleGeometry(0.004, 0.2, 4, 10), wood);
		h.position.y = -0.01;
		const bowl = new THREE.Mesh(new THREE.SphereGeometry(0.016, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2), wood);
		bowl.scale.set(1, 0.35, 1.5);
		bowl.rotation.x = Math.PI;
		bowl.position.set(0, 0.11, 0.0);
		g.add(h, bowl);
		out.spoon = g;
	}
	out.zucchini = new THREE.Mesh(new THREE.CapsuleGeometry(0.018, 0.14, 6, 16).rotateZ(Math.PI / 2), new THREE.MeshStandardMaterial({ color: "#2f5a22", roughness: 0.45 }));
	out.slice = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 0.004, 20).rotateZ(Math.PI / 2), new THREE.MeshStandardMaterial({ color: "#d8e3a0", roughness: 0.5 }));
	{
		const g = new THREE.Group();
		const copper = new THREE.MeshStandardMaterial({ color: "#b8693d", roughness: 0.3, metalness: 1, side: THREE.DoubleSide });
		const wall = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.072, 0.085, 40, 1, true), copper);
		wall.position.y = 0.0425;
		const stew = new THREE.Mesh(new THREE.CircleGeometry(0.073, 40).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: "#a0431c", roughness: 0.25 }));
		stew.position.y = 0.05;
		g.add(wall, stew);
		out.pot = g;
	}
	out.board = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.018, 0.2), new THREE.MeshStandardMaterial({ color: "#b98a5a", roughness: 0.6 }));
	for (const o of Object.values(out)) o.traverse((m) => { if (m.isMesh) { m.castShadow = m.receiveShadow = true; } });
	return out;
}

// sample a per-frame tool track from anim_meta ([px,py,pz,qx,qy,qz,qw] per frame, prop-bone local)
const _q0 = new THREE.Quaternion(), _q1 = new THREE.Quaternion();
export function sampleTool(tool, t, fps = 30, loopLen = null, target = new THREE.Matrix4()) {
	const fr = tool.frames;
	let f = t * fps;
	if (loopLen) f = ((f % (fr.length - 1)) + (fr.length - 1)) % (fr.length - 1);
	f = Math.max(0, Math.min(fr.length - 1.0001, f));
	const i = Math.floor(f), a = f - i, A = fr[i], B = fr[i + 1];
	_q0.set(A[3], A[4], A[5], A[6]);
	_q1.set(B[3], B[4], B[5], B[6]);
	_q0.slerp(_q1, a);
	target.compose(new THREE.Vector3(A[0] + (B[0] - A[0]) * a, A[1] + (B[1] - A[1]) * a, A[2] + (B[2] - A[2]) * a), _q0, new THREE.Vector3(1, 1, 1));
	return target;
}
