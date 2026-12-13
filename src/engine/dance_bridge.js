// Record player + music + dance break wiring (SPEC §19, docs/contracts/dance.md). Owned by the engine
// "dance-wiring" unit. Returns { hits, toggle(), update(dt, t) }. Everything optional: nothing dances if
// any piece is missing, and the page never breaks.
export async function setupDance(env) {
	const { THREE, ctx, scene, quality, params, time, frozen, json, tryGLTF, tryImport, prepare } = env;
	let music = null, recordPlayer = null, musicMap = null, dancing = false;
	const songT = params.has("song") ? Number(params.get("song")) : null;
	const [rpGltf, rpMod, musicMod] = await Promise.all([tryGLTF("/assets/models/record_player.glb"), tryImport("/src/world/record_player.js"), tryImport("/src/world/music.js")]);
	if (rpGltf && rpMod?.createRecordPlayer) {
		try {
			recordPlayer = rpMod.createRecordPlayer(rpGltf.scene, { THREE, quality: quality.name });
			prepare(recordPlayer.object || rpGltf.scene, quality);
			scene.add(recordPlayer.object || rpGltf.scene);
		} catch (e) { console.error("[engine] record player failed", e); recordPlayer = null; }
	}
	if (musicMod) {
		try {
			const playlist = await json("/content/music/playlist.json").catch(() => null);
			const mapUrl = playlist?.beats || "/content/music/worlds_end_rhapsody.beats.json";
			musicMap = await json(mapUrl).catch(() => null);
			if (musicMap && musicMod.createMusic && songT === null) {
				const container = document.createElement("div");
				container.className = "yt-hidden";
				container.setAttribute("aria-hidden", "true");
				document.body.appendChild(container);
				music = musicMod.createMusic({ map: musicMap, container, onState: (st) => recordPlayer?.setState?.(st) });
			}
		} catch (e) { console.error("[engine] music failed", e); music = null; }
	}
	function clock() {
		if (songT !== null && musicMap && musicMod?.clockAt) return musicMod.clockAt(musicMap, songT + (frozen ? 0 : time.real));
		return music?.clock?.(performance.now() / 1000) || null;
	}
	return {
		hits: recordPlayer?.hitMeshes || [],
		toggle() { music?.toggle(); },
		update(dt, t) {
			const c = clock();
			if (!c) { recordPlayer?.update?.(dt, t); return; }
			recordPlayer?.update?.(dt, t, c);
			const d = ctx.director;
			if (c.playing && !dancing) { dancing = true; d?.enterDance?.(c); }
			else if (!c.playing && dancing) { dancing = false; d?.exitDance?.(); }
			d?.setDanceClock?.(c);
		},
	};
}
