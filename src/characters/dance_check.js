// Sloppiness checks shared by tools/dance_test.mjs and the planner's final resolver (dance.js): the
// same rules decide what the test fails and what the planner simplifies away.
//   checkFrame(P, t, ctx)          → violations in one frame (support, body on support, edge / prop
//                                    clearance, rat-rat oriented capsules)
//   checkMotion(prev, cur, dt, ctx)→ teleports (root speed), whip turns (yaw rate)
// ctx = { ids, space, surfaces, layout, choreo, duration }
// A violation is { kind, ids:[a] | [a,b], msg }.

const WALKER = /scurry|walk|step in|line up|formation|back home|station|to partner|hop/;

export function footprintOf(choreo) {
	const FP = choreo?.footprint || {};
	return { hw: FP.half_width ?? 0.03, nose: FP.nose ?? 0.093, rump: FP.rump ?? 0.068, rnose: FP.reared_nose ?? 0.03, rrump: FP.reared_rump ?? 0.03 };
}

export function capsuleOf(P, fp) {
	const rd = P.info.posture === "reared";
	const n = rd ? fp.rnose : fp.nose, rm = rd ? fp.rrump : fp.rump;
	const sx = Math.sin(P.root.yaw), sz = Math.cos(P.root.yaw);
	const walker = /travel/.test(P.info.kind) || WALKER.test(P.info.label);
	const r = walker ? fp.hw : Math.max(fp.hw, P.info.space);
	const a = Math.max(0, n - fp.hw), c = Math.max(0, rm - fp.hw);
	return { p0: [P.root.x - sx * c, P.root.z - sz * c], p1: [P.root.x + sx * a, P.root.z + sz * a], r, walker };
}

const ptSeg = (p, q0, q1) => {
	const dx = q1[0] - q0[0], dz = q1[1] - q0[1], L = dx * dx + dz * dz;
	const u = L > 1e-12 ? Math.max(0, Math.min(1, ((p[0] - q0[0]) * dx + (p[1] - q0[1]) * dz) / L)) : 0;
	return Math.hypot(p[0] - q0[0] - u * dx, p[1] - q0[1] - u * dz);
};
export const segDist = (a0, a1, b0, b1) => Math.min(ptSeg(a0, b0, b1), ptSeg(a1, b0, b1), ptSeg(b0, a0, a1), ptSeg(b1, a0, a1));

const isHop = (p) => /hop/.test(p.info.label) || p.layers.some((l) => /hop/.test(l.clip) && l.weight > 0.01);
// the director owns a rat that is still within reach of its own task pose at the very start / end
const nearLayout = (p, L, t, ctx, r = 0.2) => Math.hypot(p.root.x - L[0], p.root.z - L[2]) < r && (t < 40 || t > ctx.duration - 4);

export function checkFrame(P, t, ctx) {
	const out = [];
	const { space, surfaces, layout, choreo, ids } = ctx;
	const fp = footprintOf(choreo);
	for (const id of ids) {
		const p = P[id];
		if (!p) continue;
		const { x, z, y } = p.root;
		if (isHop(p) && y >= Math.min(...surfaces.filter((q) => x >= q.x[0] && x <= q.x[1] && z >= q.z[0] && z <= q.z[1]).map((q) => q.top), 9) - 0.002 && y < 1.8) continue; // airborne
		const s = space.surfaceAt(x, z, y);
		if (!s || Math.abs(s.top - y) > 0.002) { out.push({ kind: "support", ids: [id], msg: `${id} off support (${x.toFixed(3)},${y.toFixed(3)},${z.toFixed(3)}) ${p.info.label}` }); continue; }
		if (nearLayout(p, layout[id].pos, t, ctx)) continue;
		const sp = p.info.space;
		const rd = p.info.posture === "reared";
		const nose = rd ? fp.rnose : fp.nose, rump = rd ? fp.rrump : fp.rump;
		const sx = Math.sin(p.root.yaw), sz = Math.cos(p.root.yaw);
		// a rat on a stand smaller than its body overhangs it like a cat on a stool; the body check is
		// for the counter (and perches big enough to walk on), where hanging past the lip reads as falling
		const bigPerch = s.kind === "floor" || (s.x[1] - s.x[0] >= 0.2 && s.z[1] - s.z[0] >= 0.2);
		if (bigPerch && [[x + sx * nose, z + sz * nose], [x - sx * rump, z - sz * rump]].some(([qx, qz]) => !space.surfaceAt(qx, qz, y))) out.push({ kind: "hang", ids: [id], msg: `${id} body hangs off the support ${p.info.label}` });
		if (s.kind === "floor") {
			const edge = space.edgeDist(s, x, z), prop = space.propDist(s, x, z);
			if (edge < sp - 0.004) out.push({ kind: "edge", ids: [id], msg: `${id} too near the edge (${edge.toFixed(3)} < ${sp}) ${p.info.label}`, margin: edge - sp });
			if (prop < Math.min(sp, 0.045) - 0.004) out.push({ kind: "prop", ids: [id], msg: `${id} into a prop (${prop.toFixed(3)}) ${p.info.label} (${x.toFixed(3)},${z.toFixed(3)})`, margin: prop });
		} else if (space.edgeDist(s, x, z) < 0) out.push({ kind: "perch", ids: [id], msg: `${id} off its perch` });
	}
	for (let a = 0; a < ids.length; a++) for (let b = a + 1; b < ids.length; b++) {
		const A = P[ids[a]], B = P[ids[b]];
		if (!A || !B || Math.abs(A.root.y - B.root.y) > 0.1 || A.joined < 0.01 || B.joined < 0.01) continue; // the director owns rats that are not dancing
		if (nearLayout(A, layout[ids[a]].pos, t, ctx, 0.16) && nearLayout(B, layout[ids[b]].pos, t, ctx, 0.16)) continue; // both still in their task poses
		if (Math.abs(A.root.x - B.root.x) > 0.4 || Math.abs(A.root.z - B.root.z) > 0.4) continue;
		const ca = capsuleOf(A, fp), cb = capsuleOf(B, fp);
		const d = segDist(ca.p0, ca.p1, cb.p0, cb.p1), need = ca.r + cb.r;
		const la = A.info.label, lb = B.info.label;
		if (/PARTNER|boop/i.test(la + lb) || (/CONGA|line/.test(la) && /CONGA|line/.test(lb) && d >= 0.004)) continue; // nose-boops touch; conga noses ride rumps
		const tol = /makes way/.test(la + lb) ? 0.01 : 0.006; // a tucked-in rat may be brushed within 1 cm
		if (d < need - tol + (ctx.margin || 0)) out.push({ kind: "overlap", ids: [ids[a], ids[b]], walker: [ca.walker, cb.walker], msg: `overlap ${ids[a]}~${ids[b]} d=${d.toFixed(3)} need ${need.toFixed(3)} [${la} | ${lb}]` });
	}
	return out;
}

// continuity: no teleports (root speed), no whip turns (yaw rate). Hops are ballistic and exempt
// from the speed cap; a rat the director still owns (joined < 1) is exempt (the crossfade covers it)
export const MAX_SPEED = 0.6; // m/s
export const MAX_YAW_RATE = 9; // rad/s
export function checkMotion(prev, cur, dt, ctx) {
	const out = [];
	for (const id of ctx.ids) {
		const a = prev[id], b = cur[id];
		if (!a || !b) continue;
		const v = Math.hypot(b.root.x - a.root.x, b.root.z - a.root.z) / dt;
		const dy = Math.abs(b.root.y - a.root.y);
		if (!isHop(a) && !isHop(b) && (v > MAX_SPEED || dy > 0.02)) out.push({ kind: "teleport", ids: [id], msg: `${id} moves ${v.toFixed(2)} m/s (dy ${dy.toFixed(3)}) ${a.info.label} → ${b.info.label}` });
		let dYaw = b.root.yaw - a.root.yaw;
		dYaw = Math.atan2(Math.sin(dYaw), Math.cos(dYaw));
		if (Math.abs(dYaw) / dt > MAX_YAW_RATE && !isHop(b)) out.push({ kind: "whip", ids: [id], msg: `${id} turns ${(Math.abs(dYaw) / dt).toFixed(1)} rad/s ${b.info.label}` });
	}
	return out;
}

// ends: wherever the director's crossfade starts (joined leaves 0) or ends (joined returns to 0), the
// dance root must sit on the director's layout pose, so the blend never slides a rat sideways
export function checkEnds(dance, ctx, tol = 0.01, hz = 30) {
	const out = [];
	for (const id of ctx.ids) {
		const L = ctx.layout[id].pos;
		let prevJ = 0;
		for (let i = -60; i <= (ctx.duration + 30) * hz; i++) {
			const t = i / hz, p = dance.pose(id, { t });
			if (!p) continue;
			const j = p.joined;
			if ((prevJ <= 0.001) !== (j <= 0.001)) {
				const d = Math.hypot(p.root.x - L[0], p.root.z - L[2]);
				if (d > tol) out.push({ kind: "ends", ids: [id], t, msg: `${id} ${j > prevJ ? "joins" : "leaves"} at t=${t.toFixed(2)} ${d.toFixed(3)} m from its layout pose` });
			}
			prevJ = j;
		}
	}
	return out;
}
