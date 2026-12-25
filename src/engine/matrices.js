// World matrices for what has changed. scene.updateMatrixWorld() makes the matrix of every node anew, each frame, and multiplies
// it with its parent's: 2900 nodes, and nearly all of them stand still. Here a node is looked at, and left alone if its place, turn
// and size are what they were and nothing above it moved. What is hidden waits until it is shown, except bones (never drawn
// themselves) and the parts of a merged mesh (assets.js looks whether they have moved).
//   settle(o, force)   the same as o.updateMatrixWorld(force)
//   o.settled = true   whoever moves all of o's nodes and has made all their matrices says so (rig.js): the next settle() passes it by
import * as THREE from "three";

const plain = THREE.Object3D.prototype.updateMatrixWorld;
export function settle(o, force = false) {
	if (!o.visible && !o.isBone && !o.userData.batched) { o._late = true; return; }
	if (o._late) { o._late = false; force = true; }
	if (o.updateMatrixWorld !== plain) { o.updateMatrixWorld(force); return; } // (cameras, skinned meshes: they have more to do)
	if (o.settled === true) { o.settled = false; if (!force) return; }
	if (o.matrixAutoUpdate) {
		// the matrix is looked at, too: somebody may have moved the node, measured it and put it back
		const p = o.position, q = o.quaternion, s = o.scale, e = o.matrix.elements, w = (o._prs ||= new Float64Array(12).fill(NaN));
		if (p.x !== e[12] || p.y !== e[13] || p.z !== e[14] || q._x !== w[0] || q._y !== w[1] || q._z !== w[2] || q._w !== w[3] || s.x !== w[4] || s.y !== w[5] || s.z !== w[6] || e[0] !== w[7] || e[1] !== w[8] || e[2] !== w[9] || e[6] !== w[10] || e[10] !== w[11]) {
			o.updateMatrix();
			w[0] = q._x; w[1] = q._y; w[2] = q._z; w[3] = q._w; w[4] = s.x; w[5] = s.y; w[6] = s.z; w[7] = e[0]; w[8] = e[1]; w[9] = e[2]; w[10] = e[6]; w[11] = e[10];
		}
	}
	if (o.matrixWorldNeedsUpdate || force) {
		if (o.matrixWorldAutoUpdate) { if (o.parent) o.matrixWorld.multiplyMatrices(o.parent.matrixWorld, o.matrix); else o.matrixWorld.copy(o.matrix); }
		o.matrixWorldNeedsUpdate = false; force = true;
	}
	const C = o.children; for (let i = 0; i < C.length; i++) settle(C[i], force);
}
