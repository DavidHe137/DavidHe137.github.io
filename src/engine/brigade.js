import { prepareDirectorDance } from "./dance_bridge.js";
// The brigade: rats + director integration (SPEC §4, §17, §18). Owned by the engine "brigade" unit.
// Builds the roster through the animation track's director (ratFactory -> character createRat), with fur LOD,
// per-tier rat counts and graceful stand-ins. main.js calls loadBrigade(env) once; everything per-frame goes
// through env.updaters.
export async function loadBrigade(env) {
	const { THREE, ctx, scene, renderer, camera, time, updaters, furLod, stats, standins, json, tryGLTF, tryImport, STATIONS, buildRatStandin, runHook } = env;
	const quality = env.quality, propsRoot = env.propsRoot;
	async function makeRat(ratMod, id) {
		try { return await ratMod.createRat(id, { quality: quality.name, fur: true }); }
		catch (e) { console.warn(`[engine] createRat(${id}) with fur failed, retrying without`, e.message); return await ratMod.createRat(id, { quality: quality.name, fur: false }); }
	}
	// Characters: rat.glb + rat_anims.glb through src/characters/{rat,fur,rig,director}.js
	const [animGltf, ratMod, furMod, rigMod, dirMod] = await Promise.all([
		tryGLTF("/assets/models/rat_anims.glb"),
		tryImport("/src/characters/rat.js"), tryImport("/src/characters/fur.js"), tryImport("/src/characters/rig.js"), tryImport("/src/characters/director.js"),
	]);
	let charactersReal = false;
	const clips = animGltf?.animations || [];
	if (ratMod?.createRat) {
		// Character track API: createRat(variant, { quality, fur }) -> { object, skeleton, root, morphs, sockets, mixer, update(t, camera) }
		try {
			if (dirMod?.createDirector && animGltf) {
				// Director v2 (animation track) owns the roster (content/scene/animation.json) and asks us for rats.
				// LOD by importance (roster order): the first `hero` rats get the tier's full fur, the rest a cheaper tier.
				// Rat count per tier (SPEC §17): high all, medium 16, low 10; ?rats=N overrides.
				const cfg = await json("/content/scene/animation.json").catch(() => null);
				const maxRats = Number(env.params.get("rats")) || { high: 99, medium: 16, low: 10 }[env.quality.name];
				const LOD = { high: ["high", "medium"], medium: ["medium", "low"], low: ["low", "low"] }[env.quality.name];
				const heroN = env.quality.name === "low" ? 3 : 6;
				let k = 0;
				const ratObjs = [];
				const ratFactory = async (id) => {
					if (k >= maxRats) return null;
					const q = k++ < heroN ? LOD[0] : LOD[1];
					let rat;
					try { rat = await ratMod.createRat(id, { quality: q, fur: true }); }
					catch (e) { console.warn(`[engine] createRat(${id}) with fur failed, retrying without`, e.message); rat = await ratMod.createRat(id, { quality: q, fur: false }); }
					rat.object.name = "rat_" + id;
					ratObjs.push(rat);
					furLod.add(rat);
					return rat.object;
				};
				renderer.localClippingEnabled = true; // director contract
				const pa = ctx.propsApi;
				const dh = await prepareDirectorDance(env, animGltf, rigMod); // dance-wiring unit: dance clips + late-bound driver
				const director = await dirMod.createDirector({ ...dh.opts, scene, anims: dh.anims, ratFactory, props: pa || {}, propsApi: pa, stands: pa?.stands || {}, config: cfg || undefined, quality: env.quality.name, seed: 7 });
				ctx.director = director;
				stats.rats = director.count ?? ratObjs.length;
				director.setTime(time.t);
				let lastT = time.t;
				updaters.push({ update: (dt, t) => {
					if (time.frozen !== null) { if (t !== lastT) director.setTime(t); }
					else director.update(dt);
					lastT = t;
					for (const r of ratObjs) r.update(t, camera);
				} });
			} else {
				const group = new THREE.Group();
				group.name = "rats";
				for (const [id, st] of Object.entries(STATIONS)) {
					const rat = await makeRat(ratMod, id);
					rat.object.position.set(...st.pos);
					rat.object.rotation.y = st.rotY;
					if (ratMod.applyPose) ratMod.applyPose(rat, "stand");
					const idle = clips.find((c) => /^idle_breathe$|^idle$/.test(c.name));
					if (idle) rat.mixer.clipAction(idle).play();
					group.add(rat.object);
					updaters.push({ update: (dt, t) => { if (idle) rat.mixer.setTime(t + st.pos[0] * 3); rat.update(t, camera); } });
				}
				scene.add(group);
			}
			charactersReal = true;
		} catch (e) { console.error("[engine] characters failed, using stand-ins", e); }
	} else if (ratMod) {
		const ratGltf = await tryGLTF("/assets/models/rat.glb");
		const extra = { gltf: ratGltf, clips, animGltf, props: propsRoot, modules: { rat: ratMod, fur: furMod, rig: rigMod, director: dirMod } };
		if (ratGltf) charactersReal = await runHook(ratMod, ratGltf.scene, "rat", extra);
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
	return { charactersReal };
}
