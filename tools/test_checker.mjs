// Does the checker see what it is there for? Faults are planted in the running kitchen, one at a time, and the check that looks at the
// whole round (tools/check/stage_page.js) has to report every one of them, and nothing of the kind when they are gone again.
//   node tools/stage.mjs up && node tools/test_checker.mjs [--port 8810] [--only skewer]
// Whenever somebody sees a fault that the checker missed: plant it here first, then teach the checker.
const arg = (n, d) => { const i = process.argv.indexOf("--" + n); return i > 0 ? process.argv[i + 1] : d; };
const url = `http://localhost:${arg("port", process.env.STAGE_PORT || 8810)}/`;
await (await fetch(url + "check?t0=1&t1=1.1")).text(); // (the check sets itself up with the first question)
const page = async (d, e) => {
	const T = await import("three"), K = await import("/src/characters/rig.js"), M = window.__SP, O = d.objects, R = d.ratObjects, S = d.schedule.objects, only = "ONLY", v = new T.Vector3();
	const bone = (id, re) => { let b = null; R[id].traverse((n) => { if (!b && n.isBone && re.test(n.name)) b = n; }); return b; }, at = (k, f) => S[k].find((g) => f(g));
	const held = at("ladle", (g) => g.mode === "held" && g.rat === "chef" && (g.t1 ?? 1e9) - g.t0 > 8), work = held.t0 + 8; // the chef has the ladle
	const hand = at("greens_c", (g) => g.mode === "held"), lies = 60, four = d.rats.flatMap((id) => d.schedule.segments[id].filter((s) => s.clip === "fours_idle" && s.t1 - s.t0 > 3).map((s) => [id, (s.t0 + s.t1) / 2]))[0]; // (somebody who stands on all fours for a while)
	const shaft = (id, re, dir) => () => { const h = O.ladle.holder; bone(id, re).getWorldPosition(v); h.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), dir); h.position.copy(v).addScaledVector(dir, -0.045); };
	const F = [ // [name, when, what is done to it, what has to be said]
		["skewer_head: a handle through a head", work, shaft("chef", /^head/, new T.Vector3(0, 1, 0)), /^(through|rat_prop) .*ladle.*chef/],
		["skewer_body: a handle through a belly", work, shaft("chef", /^spine_02/, new T.Vector3(1, 0, 0)), /^(through|rat_prop) .*ladle.*chef/],
		["skewer_shelf: a handle through the ledge the posters stand on", work, () => { const h = O.ladle.holder; h.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), new T.Vector3(0, 0.94, -0.34)); h.position.set(0.9, 1.03, -0.56).addScaledVector(new T.Vector3(0, 0.94, -0.34), -0.06); }, /^through kitchen .*ladle/],
		["float: a bowl one centimetre above the counter", lies, () => { O.bowl_2.holder.position.y += 0.01; }, /^rest .*bowl_2/],
		["edge: a bowl whose middle is past the edge of the counter", lies, () => { O.bowl_2.holder.position.z = 0.012; }, /^rest .*bowl_2/],
		["stuck: two bowls that stand in one another", lies, () => { O.bowl_2.holder.position.copy(O.bowl_3.holder.position).x += 0.05; }, /^(stuck|through|obj_obj|held_vs_surface|obj_static|obj_prop) .*bowl_[23].*bowl_[23]/],
		["hover: a rat two centimetres above the floor", work, () => { R.seasoner.position.y += 0.02; }, /^(support|foot) .*seasoner/],
		["rats: one rat in another", work, () => { R.taster.position.lerp(R.chef.position, 0.88); R.taster.position.y = R.chef.position.y; }, /^rat_rat .*(chef.*taster|taster.*chef)/],
		["grip: a tool three centimetres beside the paws", work, () => { O.ladle.holder.position.y += 0.03; O.ladle.holder.position.x -= 0.03; }, /^grip .*ladle/],
		["handful: chopped leaves that hang above the paws", hand.t0 + 1, () => { for (const k in O) if (O[k].level && O[k].holder.position.y > 0.96) O[k].holder.position.y += 0.007; }, /^grip .*greens/],
		["rump: a rat whose hips are past the edge of its stand", lies, () => { R.plater.position.x -= 0.045; }, /^rump .*plater/],
		["legs: a rat that sits in the air behind its feet", lies, () => { const p = bone("plater", /^foot[._]?L/).getWorldPosition(new T.Vector3()).add(new T.Vector3(0.06, 0, 0)); K.twoBoneIK(bone("plater", /^thigh[._]?L/), bone("plater", /^shin[._]?L/), bone("plater", /^foot[._]?L/), p); }, /^legs .*plater/],
		["hover: a rat on all fours with a front paw 5 mm up", four[1], () => { const u = bone(four[0], /^upper_arm[._]?L/), f = bone(four[0], /^forearm[._]?L/), h = bone(four[0], /^hand[._]?L/); K.twoBoneIK(u, f, h, h.getWorldPosition(new T.Vector3()).add(new T.Vector3(0, 0.005, 0))); }, new RegExp("^hover .*" + four[0])],
		["neck: a head turned backwards", lies, () => { bone("plater", /^head/).rotateY(2.4); }, /^neck .*plater/],
		["fold: a tail with a corner in it", lies, () => { bone("plater", /^tail_08/).rotateX(1.7); }, /^fold .*plater/],
		["tread: a paw put down on a tail", lies, () => { const p = bone("porter_b", /^foot[._]?L/).getWorldPosition(new T.Vector3()), q = bone("scallion_wash", /^tail_07/).getWorldPosition(new T.Vector3()); R.porter_b.position.x += q.x - p.x; R.porter_b.position.z += q.z - p.z; }, /^tread .*scallion_wash.*porter_b/],
		["adrift: a bowl that creeps along the counter by itself", lies, (t) => { O.bowl_2.holder.position.x += Math.max(0, t - lies) * 0.07; }, /^adrift .*bowl_2/],
		["jump: a bowl that is somewhere else all of a sudden", lies, (t) => { if (t > lies + 0.5) O.bowl_2.holder.position.x += 0.08; }, /^jump .*bowl_2/],
	].filter((f) => f[0].includes(only)), out = [];
	const look = async (t, fn) => {
		const { update, setTime } = d; let bad = null; const after = (t) => { try { fn?.(t); } catch (x) { bad ||= x; } e.scene.updateMatrixWorld(true); };
		d.setTime = (q) => { const r = setTime.call(d, q); now = q; after(q); return r; };
		let now = t; d.update = (dt) => { const r = update.call(d, dt); now += dt; after(now); return r; };
		try { const L = M.merge(await M.run({ t0: t, t1: t + 1, step: 0.2 }), 0.2); if (bad) throw bad; return L.map((x) => `${x.kind} ${x.a} x ${x.b ?? ""}`); } finally { d.update = update; d.setTime = setTime; d.setTime(t); }
	};
	for (const [name, t, fn, want] of F) { const clean = (await look(t, null)).filter((l) => want.test(l)), found = await look(t, fn), hit = found.find((l) => want.test(l)); out.push({ name, t, ok: !!hit && !clean.length, hit, clean, found: hit ? undefined : found.slice(0, 6) }); }
	return JSON.stringify(out);
};
const r = await (await fetch(url + "eval", { method: "POST", body: page.toString().replace('"ONLY"', JSON.stringify(arg("only", ""))) })).text(); let L; try { L = JSON.parse(r); } catch { console.log(r.slice(0, 2000)); process.exit(2); }
for (const x of L) console.log(`${x.ok ? "found " : "MISSED"} ${x.name}${x.hit ? `  -> ${x.hit}` : ""}${x.clean.length ? `  (but it says so without the fault as well: ${x.clean[0]})` : ""}${x.found ? `  (said instead: ${x.found.join("; ") || "nothing"})` : ""}`);
const bad = L.filter((x) => !x.ok).length; console.log(bad ? `${bad} of ${L.length} planted faults are not found as they should be` : `all ${L.length} planted faults found, none of them reported without the fault`); process.exit(bad ? 1 : 0);
