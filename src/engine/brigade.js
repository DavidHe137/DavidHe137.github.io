import { prepareDirectorDance } from "./dance_bridge.js";
// The brigade: rats + director integration (SPEC §4, §17, §18, §20b). Owned by the engine "brigade" unit.
// The animation track's director owns the roster (content/scene/stage.json) and asks us for each rat
// through ratFactory -> character createRat. main.js calls loadBrigade(env) once; per-frame work goes through
// env.updaters.
//
// Count and LOD (data: content/scene/engine.json -> rats, per tier; this unit owns that section):
//   maxRats    rats built, in roster (importance) order. >=20 on every tier (SPEC §17); ?rats=N overrides.
//   look       "lowpoly" (§20b default: one SkinnedMesh + one material per rat) | "matte" | "fur"; ?ratlook=.
//   Screen-size LOD every frame (low-poly): the up-to-heroMax largest rats >= heroPx tall get rat.setLOD("hero"),
//   rats >= farPx "mid", the rest "far". Only the shadowMax largest on-screen rats cast shadows. The merged
//   rat mesh has frustumCulled=false (skinning bounds), so rats whose root sphere is off-screen are hidden here.
//   Support guard (SPEC §23a, no floating rats): a rat with no director support surface under it
//   (director.ground(x, z) == 0: off the counter in mid-air, inside a wall) is hidden and listed in
//   __stats.ratsUnsupported. It uses the director's own surface data, so it never disagrees with its feet.
//   Fur looks (?ratlook=fur|matte, not the §20b default): heroMax rats get the tier's fur, the rest none; the
//   PERF unit's FurLOD (src/engine/lod.js) scales shells by screen size.
// Degrades: no director -> STATIONS layout; no rat.js -> generic hook; nothing -> stand-ins.
const DEFAULTS = {
	look: "lowpoly",
	tiers: {
		high: { maxRats: 99, heroMax: 6, heroPx: 110, farPx: 45, shadowMax: 25 },
		medium: { maxRats: 99, heroMax: 5, heroPx: 130, farPx: 55, shadowMax: 14 },
		low: { maxRats: 99, heroMax: 3, heroPx: 160, farPx: 70, shadowMax: 8 },
	},
};

export async function loadBrigade(env) {
	const { THREE, ctx, scene, renderer, camera, time, updaters, furLod, stats, standins, json, tryGLTF, tryImport, STATIONS, buildRatStandin, runHook } = env;
	const quality = env.quality, propsRoot = env.propsRoot;
	// load perf: env.slice() ends the current work slice when its time budget is spent; env.progress(p) feeds the veil
	const slice = env.slice || (() => undefined), progress = env.progress || (() => {});
	const bcfg = (await json("/content/scene/engine.json").catch(() => null))?.rats;
	const tier = { ...DEFAULTS.tiers[quality.name], ...(bcfg?.tiers?.[quality.name] || {}) };
	const look = env.params.get("ratlook") || bcfg?.look || DEFAULTS.look;
	const maxRats = env.params.has("rats") ? Math.max(0, Number(env.params.get("rats")) || 0) : tier.maxRats;

	// rat options for the k-th rat in importance order
	const ratOpts = (k) => {
		if (look === "lowpoly") return { quality: quality.name, look, lod: k < tier.heroMax ? "hero" : "mid" };
		return { quality: quality.name, look, fur: k < tier.heroMax };
	};
	async function makeRat(ratMod, id, opts) {
		try { return await ratMod.createRat(id, opts); }
		catch (e) {
			if (opts.fur === false) throw e;
			console.warn(`[brigade] createRat(${id}) failed, retrying without fur`, e.message);
			return await ratMod.createRat(id, { ...opts, fur: false });
		}
	}

	// Characters: rat.glb + rat_anims.glb through src/characters/{rat,fur,rig,director}.js
	const [animGltf, ratMod, furMod, rigMod, dirMod] = await Promise.all([
		tryGLTF("/assets/models/rat_anims.glb"),
		tryImport("/src/characters/rat.js"), tryImport("/src/characters/fur.js"), tryImport("/src/characters/rig.js"), tryImport("/src/characters/director.js"),
	]);
	let charactersReal = false;
	// grooming, naps, stretches for the rats that wait (built from the skeleton; ?idleclips=0 for A/B)
	if (animGltf && env.params?.get("idleclips") !== "0") {
		try { const t0 = performance.now(), M = await import("../characters/idle_clips.js"), tucked = M.tuckFeet(animGltf).length + M.plantPaws(animGltf), n = M.addIdleClips(animGltf).length; stats.idleClips = { n, tucked, lowered: animGltf.userData?.lowered, ms: Math.round(performance.now() - t0) }; }
		catch (e) { console.warn("[brigade] idle clips failed", e); }
	}
	const clips = animGltf?.animations || [];
	const ratObjs = [];
	if (ratMod?.createRat) {
		// Character API: createRat(id, {quality, look, lod, fur}) -> {object, setLOD, update(dt, t), stats, ...}
		try {
			if (dirMod?.createDirector && animGltf) {
				const cfg = await json(env.params?.get("plan") || "/content/scene/stage.json").catch(() => null); // ?plan=: another script (tools)
				renderer.localClippingEnabled = true; // director contract
				const pa = ctx.propsApi;
				const dh = await prepareDirectorDance(env, animGltf, rigMod); // dance-wiring unit: dance clips + late-bound driver
				// Load perf: the director builds the rats one by one through ratFactory (one slice each), and the first
				// rat's retarget (every clip, ~0.4 s, shared by all rats through rig.js's cache) runs here in slices, with
				// the rat in the scene and its matrices updated exactly as createDirector does right before its own call.
				const nRats = Math.max(1, Math.min(maxRats, cfg?.roster?.length || maxRats));
				let k = 0;
				const ratFactory = async (id) => {
					if (k >= maxRats) return null;
					const rat = await makeRat(ratMod, id, ratOpts(k++));
					rat.object.name = "rat_" + id;
					ratObjs.push(rat);
					if (rat.look !== "lowpoly") furLod.add(rat);
					progress(0.62 + 0.1 * Math.min(1, k / nRats));
					if (k === 1 && rigMod?.retargetClipsAsync) {
						scene.add(rat.object);
						rat.object.updateMatrixWorld(true);
						const n = dh.anims.animations.length;
						let c = 0;
						try { await rigMod.retargetClipsAsync(dh.anims.animations, dh.anims.scene, rat.object, () => { progress(0.72 + 0.08 * (++c / n)); return slice(); }); }
						catch (e) { console.warn("[brigade] retarget prewarm failed (the director retargets itself)", e); }
					}
					await slice();
					if (env.params?.get("plan")) rat.object.traverse((o) => { o.userData.rest0 = [o.position.clone(), o.quaternion.clone(), o.scale.clone()]; });
					return rat.object;
				};
				let steps = 0;
				const seekYield = () => { progress(0.82 + 0.08 * Math.min(1, ++steps / 150)); return slice(); };
				const director = await dirMod.createDirector({ ...dh.opts, scene, anims: dh.anims, ratFactory, props: pa || {}, propsApi: pa, stands: pa?.stands || {}, config: cfg || undefined, quality: env.quality.name, seed: 7, t: time.t, yield: seekYield });
				progress(0.9);
				ctx.director = director;
				stats.rats = director.count ?? ratObjs.length;
				// (createDirector already seeks to opts.t: a second setTime here repeated its 2.5 s warm-up, ~0.5 s of load)
				if (director.time !== time.t) director.setTime(time.t);
				let lastT = time.t;
				// tools: another script in the running page (tools/stage_daemon.mjs); the page is not reloaded
				ctx.replan = async (plan, mod = dirMod) => {
					ctx.director.dispose();
					for (const r of Object.values(ctx.director.ratObjects)) r.traverse((o) => { const q = o.userData.rest0; if (q) { o.position.copy(q[0]); o.quaternion.copy(q[1]); o.scale.copy(q[2]); } }); // the clips are fitted to the pose they are found in
					ctx.director = await mod.createDirector({ ...dh.opts, scene, anims: dh.anims, rats: ctx.director.ratObjects, props: pa || {}, propsApi: pa, stands: pa?.stands || {}, config: plan, quality: env.quality.name, seed: 7, t: time.t });
					ctx.fx?.api?.setDirector?.(ctx.director);
					lastT = NaN;
					return ctx.director;
				};
				const fr = new THREE.Frustum(), pv = new THREE.Matrix4(), ball = new THREE.Sphere(), seen = (p, r) => fr.intersectsSphere(ball.set(p, r));
				updaters.push({ update: (dt, t) => {
					const director = ctx.director;
					if (time.frozen !== null) { if (t !== lastT) director.setTime(t); }
					else { fr.setFromProjectionMatrix(pv.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse)); director.update(dt, seen); } // (as the camera was in the last frame: the margins are wide enough)
					lastT = t;
					for (const r of ratObjs) r.update(dt, t);
				} });
			} else {
				const group = new THREE.Group();
				group.name = "rats";
				let k = 0;
				for (const [id, st] of Object.entries(STATIONS)) {
					const rat = await makeRat(ratMod, id, ratOpts(k++));
					rat.object.position.set(...st.pos);
					rat.object.rotation.y = st.rotY;
					if (ratMod.applyPose) ratMod.applyPose(rat, "stand");
					const idle = clips.find((c) => /^idle_breathe$|^idle$/.test(c.name));
					if (idle) rat.mixer.clipAction(idle).play();
					group.add(rat.object);
					ratObjs.push(rat);
					if (rat.look !== "lowpoly") furLod.add(rat);
					updaters.push({ update: (dt, t) => { if (idle) rat.mixer.setTime(t + st.pos[0] * 3); rat.update(dt, t); } });
				}
				scene.add(group);
			}
			charactersReal = true;
		} catch (e) { console.error("[brigade] characters failed, using stand-ins", e); }
	} else if (ratMod) {
		const ratGltf = await tryGLTF("/assets/models/rat.glb");
		const extra = { gltf: ratGltf, clips, animGltf, props: propsRoot, modules: { rat: ratMod, fur: furMod, rig: rigMod, director: dirMod } };
		if (ratGltf) charactersReal = await runHook(ratMod, ratGltf.scene, "rat", extra);
	}
	if (charactersReal && ratObjs.some((r) => r.setLOD && r.look === "lowpoly")) {
		for (const r of ratObjs) r.lodOwner = "brigade"; // lod.js (perf) defers mesh LOD to brigade
		updaters.push(screenLOD(THREE, camera, renderer, ratObjs, tier, stats, supportGuard(ctx.director)));
	}
	if (!charactersReal) {
		standins.push("characters");
		const rats = new THREE.Group();
		rats.name = "rats_standin";
		for (const [id, st] of Object.entries(STATIONS)) {
			const r = buildRatStandin(id);
			r.position.set(...st.pos);
			r.rotation.y = st.rotY;
			rats.add(r);
		}
		scene.add(rats);
		updaters.push({ update: (dt, t) => rats.children.forEach((r, i) => { r.children[0].scale.y = 0.06 * (1 + 0.025 * Math.sin(t * 2.6 + i)); }) });
	}
	return { charactersReal, rats: ratObjs };
}

// Screen-size LOD for low-poly rats. Pure function of the camera and the rats' poses (no time state), so
// ?t= shots are deterministic. A 15% hysteresis band keeps rats from flickering between levels.
function screenLOD(THREE, camera, renderer, rats, tier, stats, supported = () => true) {
	const sph = new THREE.Sphere(), fr = new THREE.Frustum(), m = new THREE.Matrix4(), p = new THREE.Vector3(), size = new THREE.Vector2();
	const items = rats.filter((r) => r.setLOD).map((r) => ({ r, meshes: r.meshes.slice(), casters: r.meshes.filter((o) => o.castShadow), lod: r.lod ?? 0, px: 0, shown: true }));
	return { update() {
		renderer.getDrawingBufferSize(size);
		camera.updateMatrixWorld();
		m.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
		fr.setFromProjectionMatrix(m);
		const kpx = size.y / (2 * Math.tan(THREE.MathUtils.degToRad(camera.getEffectiveFOV()) / 2));
		for (const it of items) {
			const o = it.r.object, s = o.scale.y || 1, h = 0.14 * s; // reared head height ~0.136 m (character.json)
			o.getWorldPosition(p);
			// body length + tail ~0.29 m: a 0.2 m sphere around the root covers any pose
			sph.set(p.setY(p.y + h * 0.5), 0.2 * s);
			it.px = fr.intersectsSphere(sph) ? (h / Math.max(0.05, sph.center.distanceTo(camera.position))) * kpx : 0;
		}
		const order = items.slice().sort((a, b) => b.px - a.px);
		let heroes = 0, casters = 0, inView = 0, tris = 0;
		const n = [0, 0, 0];
		for (const it of order) {
			const up = (lv) => (it.lod <= lv ? 0.85 : 1); // already at or above this level: lower threshold
			let lod = 2;
			if (heroes < tier.heroMax && it.px >= tier.heroPx * up(0)) { lod = 0; heroes++; }
			else if (it.px >= tier.farPx * up(1)) lod = 1;
			if (lod !== it.lod) { it.lod = lod; it.r.setLOD(lod); }
			const shown = it.px > 0 && supported(it.r);
			if (shown !== it.shown) { it.shown = shown; for (const o of it.meshes) o.visible = shown; }
			const shadow = shown && casters < (tier.shadowMax ?? 99);
			if (shadow) casters++;
			for (const c of it.casters) c.castShadow = shadow;
			if (!shown) continue;
			n[lod]++; inView++;
			tris += it.r.stats?.tris || 0;
		}
		stats.ratsUnsupported = order.filter((it) => it.px > 0 && !it.shown).map((it) => it.r.id);
		stats.ratLOD = n; // [hero, mid, far] among on-screen rats
		stats.ratsInView = inView;
		stats.ratShadows = casters;
		stats.ratTris = Math.round(tris);
	} };
}

// Rats the director left without support (see header). Walking rats are checked at their root; a 2 cm
// reach covers hops between surfaces of slightly different heights.
function supportGuard(director) {
	if (!director?.ground) return undefined;
	const warned = new Set();
	const fn = (r) => {
		if (director.dancing) return true;
		const p = r.object.position; // director parents rats to the scene, so local == world
		const ok = director.ground(p.x, p.z, p.y + 0.02, 0.2) > 0;
		if (!ok) {
			if (!warned.has(r.id)) { warned.add(r.id); console.info(`[brigade] ${r.id} has no support at (${p.x.toFixed(2)}, ${p.y.toFixed(2)}, ${p.z.toFixed(2)}): hidden`); }
		}
		return ok;
	};
	return fn;
}
