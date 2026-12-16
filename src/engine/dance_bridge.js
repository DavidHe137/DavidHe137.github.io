// Record player + music + dance break wiring (SPEC §19, docs/contracts/dance.md). Owned by the engine
// "dance-wiring" unit (docs/agent-notes/engine-dance.md).
//
// Two entry points:
//   prepareDirectorDance(env, animGltf, rigMod) -> { anims, opts }
//       brigade.js calls it right before createDirector(): `anims` is rat_anims.glb with the rat_dances.glb
//       clips appended (retargeted onto the rat_anims skeleton), and `opts` is spread into the director
//       options ({danceDriver, danceClockAt, dance?}). The driver is late-bound, so the choreography can be
//       (re)built at every needle drop from director.danceData().
//   setupDance(env) -> { hits, toggle(), update(dt, t) }
//       main.js: once after the brigade; toggle() inside the click gesture; update() every frame.
//
// Deterministic shots: `?song=<s>` makes a scripted break such that master time ?t= is song time s
// (the recipe froze at t − s). No YouTube, no click needed; __seek(t') gives song time s + (t' − t).
// `?dance=0` disables the break entirely.
//
// Animation reads only the beat clock and t: the live clock comes from music.js (YouTube time), the
// scripted one from clockAt(map, songT). Everything degrades (SPEC §21): no record player → nothing to
// click; no beat map → the record still animates and skips; no rat_dances.glb / dance.js → the rats hold
// a breathing idle during the break; no director → music only.

const IDLE_CLIPS = ["idle_breathe", "reared_idle", "idle"];

function songParam(params) {
	if (!params.has("song")) return null;
	const n = Number(params.get("song"));
	return Number.isFinite(n) ? Math.max(0, n) : null;
}

// Shared between the two entry points (env.danceState).
function state(env) {
	if (!env.danceState) env.danceState = { gltf: null, clipNames: null, driver: null, clockAt: null, scripted: null, ready: null };
	return env.danceState;
}

export async function prepareDirectorDance(env, animGltf, rigMod) {
	const st = state(env);
	const out = { anims: animGltf, opts: {} };
	if (env.params.get("dance") === "0" || !animGltf) return out;
	try {
		const dg = await env.tryGLTF("/assets/models/rat_dances.glb");
		st.gltf = dg;
		if (dg?.animations?.length) {
			let clips = dg.animations;
			// rat_dances.glb is authored on the rat.glb rest; the director retargets anims.animations from
			// anims.scene, so bring the dance clips onto that skeleton first (a no-op when the rests match).
			// (load perf: in slices when the boot provides env.slice; same result)
			if (rigMod?.retargetClips) {
				try { clips = rigMod.retargetClipsAsync && env.slice ? await rigMod.retargetClipsAsync(clips, dg.scene, animGltf.scene, env.slice) : rigMod.retargetClips(clips, dg.scene, animGltf.scene); }
				catch (e) { console.warn("[engine] dance retarget failed, using raw clips", e); }
			}
			const have = new Set(animGltf.animations.map((c) => c.name));
			out.anims = { ...animGltf, animations: [...animGltf.animations, ...clips.filter((c) => !have.has(c.name))] };
		} else console.warn("[engine] rat_dances.glb missing: the break will be a breathing hold");
		st.clipNames = new Set(out.anims.animations.map((c) => c.name));
		const idle = IDLE_CLIPS.find((n) => st.clipNames.has(n));
		out.opts.danceDriver = (id, clock) => {
			let p = null;
			if (st.driver) { try { p = st.driver(id, clock); } catch (e) { console.error("[engine] dance pose failed", e); st.driver = null; } }
			if (!p) return idle ? [{ name: idle, time: clock?.t ?? 0, weight: 1 }] : null;
			// a clip the rigs don't have (no glb, or a name the choreo knows but the glb lacks) -> idle
			const layers = (p.layers || []).map((l) => (st.clipNames.has(l.clip || l.name) || !idle ? l : { clip: idle, time: clock?.t ?? 0, weight: l.weight }));
			return { ...p, layers };
		};
		out.opts.danceClockAt = (s) => (st.clockAt ? st.clockAt(s) : { playing: true, t: s, beat: s * 2, beatPhase: (s * 2) % 1, energy: 0.6 });
		const S = songParam(env.params);
		if (S !== null) {
			st.scripted = { song: S, t0: env.time.t };
			out.opts.dance = { start: env.time.t - S, end: Infinity };
		}
	} catch (e) { console.error("[engine] dance prepare failed", e); }
	return out;
}

export async function setupDance(env) {
	const { THREE, ctx, scene, renderer, quality, params, time, json, tryGLTF, tryImport, prepare } = env;
	const st = state(env);
	const off = params.get("dance") === "0";
	let music = null, recordPlayer = null, map = null, choreo = null, character = null, dancing = false, lastState = "off", fadeLeft = 0;
	const liveClock = { playing: false, t: 0, beat: 0, beatPhase: 0, energy: 0, state: "off" };
	const S = songParam(params);
	const info = { state: "off", dancing: false, song: null, plan: null, error: null };
	ctx.dance = info;
	window.__dance = info;

	const [rpGltf, rpMod, musicMod, danceMod] = await Promise.all([
		tryGLTF("/assets/models/record_player.glb"),
		tryImport("/src/world/record_player.js"),
		tryImport("/src/world/music.js"),
		off ? null : tryImport("/src/characters/dance.js"),
	]);

	// ---- record player
	if (rpGltf && rpMod?.createRecordPlayer) {
		try {
			recordPlayer = rpMod.createRecordPlayer(rpGltf.scene, { THREE, renderer, scene });
			const obj = recordPlayer.object || rpGltf.scene;
			prepare(obj, quality);
			let top = obj;
			while (top.parent) top = top.parent; // obj sits under the glTF scene root (baked world placement)
			if (top !== scene) scene.add(top);
		} catch (e) { console.error("[engine] record player failed", e); recordPlayer = null; info.error = "record_player"; }
	}

	// ---- song: playlist.json {version, default, songs:{id:{beats, choreo, title, artist}}}
	if (musicMod) {
		try {
			const playlist = await json("/content/music/playlist.json").catch(() => null);
			const id = params.get("track") && playlist?.songs?.[params.get("track")] ? params.get("track") : playlist?.default ?? Object.keys(playlist?.songs || {})[0];
			const entry = playlist?.songs?.[id] || null;
			const abs = (u) => (u ? "/" + u.replace(/^\/+/, "") : null);
			map = musicMod.loadSong
				? await musicMod.loadSong({ playlist: "/content/music/playlist.json", id, fallback: "/content/music/worlds_end_rhapsody.beats.json" })
				: await json(abs(entry?.beats) || "/content/music/worlds_end_rhapsody.beats.json").catch(() => null);
			if (map && musicMod.prepareMap) map = musicMod.prepareMap(map); // idempotent
			if (entry?.choreo && !off) choreo = await json(abs(entry.choreo)).catch(() => null);
			if (!off) character = await json("/docs/contracts/character.json").catch(() => null); // footprint for spacing
			info.song = id || null;
			if (map && musicMod.clockAt) st.clockAt = (s) => musicMod.clockAt(map, s, { playing: true, state: "playing" });
			if (S === null && musicMod.createMusic) {
				const offset = musicMod.musicParams?.(params).offset ?? undefined; // ?offset=<s> calibration
				music = musicMod.createMusic({ map, offset, onState: (s) => { info.state = s; try { recordPlayer?.setState?.(s, time.t); } catch (e) { console.warn(e); } } });
			}
		} catch (e) { console.error("[engine] music failed", e); music = null; info.error = "music"; }
	}

	// ---- choreography (rebuilt at every needle drop from where the rats are)
	let danceMeta = null;
	if (danceMod && st.gltf) { try { danceMeta = danceMod.readDanceMeta?.(st.gltf) || null; } catch { danceMeta = null; } }
	// live = true: non-blocking plan in a Worker (createDanceAsync, dance lead 9953e1e); rats groove in place until it lands.
	// ?song= shot mode keeps the synchronous, deterministic createDance.
	function buildDance(live = false) {
		const d = ctx.director;
		if (!danceMod?.createDance || !map || !d) { st.driver = null; return; }
		try {
			const t0 = performance.now();
			const opts = { danceData: d.danceData?.(), beatMap: map, choreo: choreo || undefined, meta: danceMeta || undefined, character: character || undefined, seed: 7 };
			const dance = live && danceMod.createDanceAsync ? danceMod.createDanceAsync(opts) : danceMod.createDance(opts);
			dance.ready?.then?.((r) => { info.planReady = r; });
			st.driver = dance.driver || dance.pose;
			st.dance = dance;
			info.plan = { ms: Math.round(performance.now() - t0), rats: dance.ids?.length ?? 0, roster: d.rats?.length ?? 0, duration: dance.duration, choreo: !!choreo, character: !!character, meta: !!danceMeta };
			if (info.plan.rats < info.plan.roster) console.warn(`[engine] dance plan covers ${info.plan.rats}/${info.plan.roster} rats`);
		} catch (e) { console.error("[engine] createDance failed: rats will hold a breathing idle", e); st.driver = null; info.error = "dance"; }
	}

	// ---- ?song=<s>: the scripted break is already in the director (prepareDirectorDance)
	if (S !== null && !off) {
		recordPlayer?.setState?.("playing", time.t);
		info.state = "playing";
		const d = ctx.director;
		if (d && st.scripted) {
			// the layout is the frozen recipe pose (the break is open, no driver yet): plan from it, then
			// re-evaluate so the frame we render carries the dance
			d.setTime?.(time.t);
			buildDance();
			d.setTime?.(time.t);
			dancing = true;
		}
		info.dancing = dancing;
	}
	// live needle drop / lift. The plan is built BEFORE enterDance, from the pose the rats hold right now
	// (danceData() already parks held tools in front of their rat), so the first driver frame starts from
	// the post-drop layout. The driver stays alive after exit: the director blends home over its danceFade.
	function enter() {
		const d = ctx.director;
		dancing = true;
		fadeLeft = 0;
		buildDance(S === null); // live: async Worker plan (no main-thread freeze); ?song=: sync + deterministic
		d.enterDance(liveClock); // recipe time pauses here; liveClock is mutated in place every frame
		info.dancing = true;
	}
	function exit() {
		dancing = false;
		fadeLeft = 1.5;
		ctx.director?.exitDance?.(); // resumes the recipe at the exact checkpoint after the blend
		info.dancing = false;
	}
	info.timeline = () => (st.dance ? { timeline: st.dance.timeline, sections: st.dance.sections, conga: !!st.dance.plan?.conga } : null);
	// debug: what the choreography asks of each rat at song time s vs what the rig plays
	info.debug = (s) => {
		const d = ctx.director, c = st.clockAt?.(s);
		if (!d || !st.dance || !c) return null;
		return d.rats.map((id) => {
			const p = st.dance.pose(id, c);
			return { id, label: p?.info?.label ?? null, clip: p?.info?.clip ?? null, root: p?.root ? [p.root.x, p.root.y, p.root.z].map((v) => +v.toFixed(3)) : null,
				at: d.ratObjects[id].position.toArray().map((v) => +v.toFixed(3)), playing: d.rigs[id]?.current ?? null };
		});
	};
	// test hooks (tools/web/test_dance.mjs): drive a break by hand on a frozen page
	info.test = {
		manual: false, // set by enter(): the live music logic in update() stands aside
		enter(songT) { if (!st.clockAt || !ctx.director) return false; info.test.manual = true; Object.assign(liveClock, st.clockAt(songT)); enter(); return true; },
		step(dt) { liveClock.t += dt; if (st.clockAt) Object.assign(liveClock, st.clockAt(liveClock.t)); if (!dancing) liveClock.playing = true; },
		exit,
	};
	const songT = () => (st.scripted ? st.scripted.song + (time.t - st.scripted.t0) : S ?? 0);

	return {
		hits: recordPlayer?.hitMeshes || [],
		toggle() {
			if (S !== null) return; // deterministic mode: no audio
			try { music?.toggle(); } catch (e) { console.error("[engine] music.toggle failed", e); }
			try { recordPlayer?.click?.(); } catch {}
			if (!music) recordPlayer?.setState?.(recordPlayer.state === "skipping" ? "off" : "skipping", time.t);
		},
		update(dt, t) {
			let c = null;
			if (S !== null) c = st.clockAt?.(songT()) || null;
			else if (music) c = music.clock(performance.now() / 1000);
			if (recordPlayer) {
				if (c?.duration) recordPlayer.setProgress?.(c.t / c.duration);
				recordPlayer.update?.(dt, t);
			}
			if (S !== null || off || info.test.manual) return;
			const d = ctx.director;
			const s = c?.state || music?.state || "off";
			if (s !== lastState) { lastState = s; info.state = s; }
			if (c?.playing) {
				Object.assign(liveClock, c);
				if (!dancing && d?.enterDance) enter();
			} else if (dancing) {
				if (s === "loading") return; // buffering: the clock is frozen, hold the groove
				exit();
			} else if (fadeLeft > 0) { fadeLeft -= dt; liveClock.t += dt; } // keep the fade-out moving after the needle lifts
			info.dancing = dancing;
			info.t = liveClock.t;
		},
	};
}
