// Brooklyn kitchen diorama — runtime entry (SPEC §7).
// Query params: ?quality=high|medium|low  ?t=<sec> (freeze)  ?cam=<bookmark>  ?debug=1
//               ?post=0 (raw render)  ?dynres=0  ?nointro=1
import * as THREE from "three";
import { Time } from "./engine/time.js";
import { detectQuality } from "./engine/quality.js";
import { initLoaders, tryGLTF, tryImport, json, countScene, onProgress, head, gltfLoader } from "./engine/assets.js";
import { Post } from "./engine/post.js";
import { FurLOD } from "./engine/lod.js";
import { CameraRig, BOOKMARKS, filmPose, applyCameraData, resolveBookmarkTargets } from "./engine/camera.js";
import { setupEnvironment, setupLights, tickShadowNoise } from "./engine/lighting.js";
import { buildSkylineStandin, buildPropsStandin, buildRatStandin, STATIONS } from "./engine/standins.js";
import { loadKitchen, prepare } from "./world/kitchen.js";
import { buildPosters, updatePosters, posterPose, buildLetterboard } from "./world/posters.js";
import { renderContent } from "./ui/content.js";
import { Overlay } from "./ui/overlay.js";
import { Loader } from "./ui/loader.js";
import { Ambience } from "./ui/audio.js";

const params = new URLSearchParams(location.search);
const time = new Time(params);
const frozen = time.frozen !== null;
const debug = params.get("debug") === "1";
const stats = (window.__stats = { phase: "boot" });
window.__ready = false;

// ------------------------------------------------------------------ content first (SEO / a11y)
const [site, papers, engineData] = await Promise.all([json("/content/site.json"), json("/content/papers.json"), json("/content/scene/engine.json").catch(() => ({}))]);
applyCameraData(engineData);
renderContent(document.getElementById("content"), site, papers);
const loader = new Loader(site.name);

// ------------------------------------------------------------------ renderer
const renderer = new THREE.WebGLRenderer({ antialias: false, powerPreference: "high-performance", stencil: false, preserveDrawingBuffer: false });
renderer.toneMapping = THREE.NoToneMapping;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.domElement.className = "stage";
renderer.domElement.setAttribute("aria-hidden", "true");
document.body.prepend(renderer.domElement);
const quality = detectQuality(renderer, params);
stats.quality = quality.name;
stats.gpu = quality.gpu;
initLoaders(renderer);
onProgress((p) => loader.progress(0.15 + p * 0.75));

const scene = new THREE.Scene();
scene.background = null;
const camera = new THREE.PerspectiveCamera(30, innerWidth / innerHeight, 0.02, 40);
// far city: rendered first with its own depth range, then the interior on top
const skyScene = new THREE.Scene();
const skyCam = new THREE.PerspectiveCamera(30, innerWidth / innerHeight, 5, 9000);

const rig = new CameraRig(camera, renderer.domElement, { frozen });
// ad-hoc camera for framing work: ?campos=x,y,z&camtarget=x,y,z&fov=30&fstop=2
if (params.has("campos")) {
	const vec = (k) => new THREE.Vector3(...params.get(k).split(",").map(Number));
	BOOKMARKS.custom = { pos: vec("campos"), target: vec("camtarget"), fov: Number(params.get("fov") || 30), fStop: Number(params.get("fstop") || 2) };
	params.set("cam", "custom");
}
const film = params.get("cam") === "film";
if (film) BOOKMARKS.film = filmPose(time.t);
const startCam = BOOKMARKS[params.get("cam")] ? params.get("cam") : "default";
rig.home = startCam;
rig.set(BOOKMARKS[startCam]);
rig.update(0);

const post = new Post(renderer, scene, camera, quality);
post.applyData(engineData);
post.background = { scene: skyScene, camera: skyCam };
const usePost = params.get("post") !== "0";

function resize() {
	const dpr = Math.min(devicePixelRatio || 1, quality.maxDpr);
	renderer.setPixelRatio(dpr);
	renderer.setSize(innerWidth, innerHeight, false);
	camera.aspect = innerWidth / innerHeight;
	camera.updateProjectionMatrix();
	post.setSize(innerWidth, innerHeight, dpr);
}
addEventListener("resize", resize);
resize();

// ------------------------------------------------------------------ hook context for other tracks
const updaters = [];
const furLod = new FurLOD(quality);
const ctx = { THREE, scene, skyScene, renderer, camera, quality: quality.name, tier: quality, t: time.t, time, viewer: false, post, sockets: {}, gltf: null };
window.__engine = ctx; // debugging aid
async function runHook(mod, root, label, extra = {}) {
	if (!mod) return false;
	const fn = mod.install || mod.applyMaterials;
	if (!fn) return false;
	try {
		const h = await fn(root, { ...ctx, ...extra });
		if (h?.update) updaters.push(h);
		return true;
	} catch (e) { console.error(`[engine] ${label} hook failed`, e); return false; }
}
const standins = [];

// ------------------------------------------------------------------ 1) environment (priority)
stats.phase = "environment";
loader.progress(0.08);
const kitchen = await loadKitchen(quality);
const env = await setupEnvironment(renderer, scene, kitchen.manifest);
scene.add(kitchen.root);
ctx.sockets = kitchen.sockets;
if (kitchen.standin) standins.push("kitchen");
const lights = setupLights(scene, quality, kitchen.gltfLights, { pendantPositions: kitchen.pendants, manifest: kitchen.lightsManifest });
post.spots = lights.spots;
post.params.exposure = lights.baked ? engineData.exposure?.baked ?? 1.7 : engineData.exposure?.standin ?? 1.0; // bake is graded at AgX +1 stop
post.points = lights.points;

// skyline (skyline track: createSkyline() from src/world/skyline.js + assets/models/skyline.glb), far scene
const skyMod = await tryImport("/src/world/skyline.js");
let skylineOk = false;
if (skyMod?.createSkyline && (await head("/assets/models/skyline.glb"))) {
	try {
		const sky = await skyMod.createSkyline({ quality: quality.name, loader: gltfLoader() });
		skyScene.add(sky.object);
		ctx.skyline = sky;
		updaters.push({ update: (dt, t) => sky.update(t) });
		skylineOk = true;
	} catch (e) { console.error("[engine] skyline failed, using stand-in", e); }
}
if (!skylineOk) {
	skyScene.add(buildSkylineStandin());
	standins.push("skyline");
}

// §12 rain on the window glass (skyline track: src/world/rain.js install(root, ctx)). The engine renders the
// glass in its own layer after the opaques and hands rain.js a mipmapped HDR copy of what's behind it.
{
	const rainMod = await tryImport("/src/world/rain.js");
	const wins = kitchen.root.userData.windowMeshes || [];
	if (rainMod?.install && wins.length) {
		try {
			const rainCtx = { ...ctx, t: time.t, backgroundTexture: post.bgRT.texture };
			const h = await rainMod.install(scene, rainCtx);
			if (h?.handles?.length) {
				for (const m of wins) m.layers.set(2);
				post.glassLayer = 2;
				post.onRebuild = (tex) => { rainCtx.backgroundTexture = tex; };
				updaters.push(h);
			}
		} catch (e) { console.error("[engine] rain.js failed", e); }
	}
}

// letterboard + posters (data-driven)
const letterboard = buildLetterboard(site.name, kitchen.sockets.socket_letterboard);
scene.add(letterboard);
const posters = await buildPosters(papers, kitchen.sockets);
scene.add(posters.group);

// first meaningful frame: render a couple of frames behind the veil, then lift it
loader.progress(0.6);
for (let i = 0; i < 2; i++) renderFrame(0);
loader.done();
if (!frozen && params.get("nointro") !== "1" && !params.has("cam")) rig.intro(BOOKMARKS[startCam], 4.2);

// ------------------------------------------------------------------ 2) props + characters (stream in)
stats.phase = "characters";
const propsMod = await tryImport("/src/world/props.js");
let propsRoot = null;
if (propsMod?.createProps && (await head("/assets/models/props.glb"))) {
	try {
		const props = await propsMod.createProps({ quality: quality.name, renderer });
		propsRoot = props.object;
		prepare(propsRoot, quality);
		scene.add(propsRoot);
		ctx.propsApi = props;
		updaters.push({ update: (dt, t) => props.update(t, camera) });
	} catch (e) { console.error("[engine] props failed, using stand-in", e); propsRoot = null; }
}
if (!propsRoot) {
	propsRoot = buildPropsStandin();
	scene.add(propsRoot);
	standins.push("props");
}
ctx.props = propsRoot;

// createRat with graceful degradation (fur needs a matching rat.glb; fall back to no fur)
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
			const maxRats = Number(params.get("rats")) || { high: 99, medium: 16, low: 10 }[quality.name];
			const LOD = { high: ["high", "medium"], medium: ["medium", "low"], low: ["low", "low"] }[quality.name];
			const heroN = quality.name === "low" ? 3 : 6;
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
			const director = await dirMod.createDirector({ scene, anims: animGltf, ratFactory, props: pa || {}, propsApi: pa, stands: pa?.stands || {}, config: cfg || undefined, quality: quality.name, seed: 7 });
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
stats.standins = standins;
// bookmarks that follow live objects (only when the user hasn't moved off the start pose yet)
resolveBookmarkTargets(engineData, scene);
if (!film && !params.has("campos") && startCam !== "default" && !rig.anim) rig.set(BOOKMARKS[startCam]);

// ------------------------------------------------------------------ record player + music (dance track, SPEC §19)
// Contract: docs/contracts/dance.md. Everything optional; nothing dances if any piece is missing.
let music = null, recordPlayer = null, musicMap = null, dancing = false;
const songT = params.has("song") ? Number(params.get("song")) : null;
{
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
			ctx.musicMod = musicMod;
		} catch (e) { console.error("[engine] music failed", e); music = null; }
	}
}
function danceClock() {
	if (songT !== null && musicMap && ctx.musicMod?.clockAt) return ctx.musicMod.clockAt(musicMap, songT + (frozen ? 0 : time.real));
	return music?.clock?.(performance.now() / 1000) || null;
}

// ------------------------------------------------------------------ interaction: posters
const overlay = new Overlay(() => closePoster());
if (!frozen) new Ambience();
const raycaster = new THREE.Raycaster();
const ndc = new THREE.Vector2();
const hitMeshes = posters.items.flatMap((it) => it.obj.userData.hit);
const rpHits = recordPlayer?.hitMeshes || [];
let hovered = null, openItem = null, pointerDirty = false;
renderer.domElement.addEventListener("pointermove", (e) => { ndc.set((e.clientX / innerWidth) * 2 - 1, -(e.clientY / innerHeight) * 2 + 1); pointerDirty = true; });
renderer.domElement.addEventListener("click", (e) => {
	ndc.set((e.clientX / innerWidth) * 2 - 1, -(e.clientY / innerHeight) * 2 + 1);
	if (rpHits.length && !openItem) {
		raycaster.setFromCamera(ndc, camera);
		if (raycaster.intersectObjects(rpHits, true).length) { music?.toggle(); return; } // inside the user gesture (autoplay policy)
	}
	const it = pick();
	if (it && it !== openItem) openPoster(it);
	else if (!it && openItem) overlay.close();
});
function pick() {
	raycaster.setFromCamera(ndc, camera);
	const hit = raycaster.intersectObjects(hitMeshes, false)[0];
	return hit?.object.userData.poster || null;
}
function openPoster(it) {
	openItem = it;
	const side = innerWidth > 820 ? 1 : 0;
	rig.parallaxScale = 0.25;
	rig.goTo(posterPose(it, 30, innerWidth / innerHeight, side), 1.5, { arc: 0.03 });
	overlay.show(it.paper);
	document.body.classList.add("reading");
}
function closePoster() {
	openItem = null;
	rig.parallaxScale = 1;
	rig.goTo(BOOKMARKS[rig.home], 1.4, { arc: 0.02 });
	document.body.classList.remove("reading");
}
// keyboard access: posters reachable from the hidden content links (Enter on a paper heading opens it)
document.querySelectorAll("#content article[id^=paper-]").forEach((a) => {
	a.addEventListener("focusin", () => {
		const it = posters.items.find((p) => `paper-${p.paper.id}` === a.id);
		if (it && it !== openItem) openPoster(it);
	});
});

// ------------------------------------------------------------------ loop
let dbgEl = null;
if (debug) { dbgEl = document.createElement("pre"); dbgEl.className = "debug"; document.body.appendChild(dbgEl); }
let ema = 16.7, frames = 0, lastScaleCheck = 0;
const dynres = params.get("dynres") !== "0" && !frozen;

function renderFrame(realDt) {
	if (film) rig.set(filmPose(time.t));
	rig.update(realDt);
	skyCam.position.copy(camera.position);
	skyCam.quaternion.copy(camera.quaternion);
	skyCam.fov = camera.fov; skyCam.aspect = camera.aspect;
	skyCam.updateProjectionMatrix();
	// key light for contact shadows: the shadowed pendant closest to what we're looking at
	let best = Infinity;
	for (const l of lights.spots) { if (!l.castShadow) continue; const d = l.position.distanceToSquared(rig.target); if (d < best) { best = d; post.key = l; } }
	tickShadowNoise(lights.spots, post.frame);
	// shadow cadence per tier (moving rats update at 60/30/20 Hz; TAA hides the step)
	renderer.shadowMap.autoUpdate = false;
	if (post.frame % (quality.shadowEvery || 1) === 0 || frozen) renderer.shadowMap.needsUpdate = true;
	const lodStats = furLod.update(camera, post.height);
	if (lodStats) Object.assign(stats, lodStats);
	post.params.focus = rig.focus;
	post.params.fStop = rig.fStop;
	if (usePost) post.render();
	else { renderer.setRenderTarget(null); renderer.autoClear = false; renderer.clear(); renderer.render(skyScene, skyCam); renderer.clearDepth(); renderer.render(scene, camera); renderer.autoClear = true; }
}

function loop() {
	time.tick();
	ctx.t = time.t;
	for (const u of updaters) { try { u.update(time.dt, time.t); } catch (e) { console.error(e); updaters.splice(updaters.indexOf(u), 1); } }
	if (pointerDirty && !frozen) {
		pointerDirty = false;
		const it = pick();
		if (!it && rpHits.length) { raycaster.setFromCamera(ndc, camera); renderer.domElement.style.cursor = raycaster.intersectObjects(rpHits, true).length ? "pointer" : hovered ? "pointer" : ""; }
		if (it !== hovered) {
			if (hovered) hovered.hoverTarget = 0;
			hovered = it;
			if (hovered) hovered.hoverTarget = 1;
			renderer.domElement.style.cursor = hovered ? "pointer" : "";
		}
	}
	updatePosters(posters.items, frozen ? 0 : time.realDt);
	// dance break: hand the beat clock to the director (it owns safe drop / resume)
	const clock = danceClock();
	if (clock) {
		recordPlayer?.update?.(time.dt, time.t, clock);
		const d = ctx.director;
		if (clock.playing && !dancing) { dancing = true; d?.enterDance?.(clock); }
		else if (!clock.playing && dancing) { dancing = false; d?.exitDance?.(); }
		d?.setDanceClock?.(clock);
	} else recordPlayer?.update?.(time.dt, time.t);
	renderFrame(frozen ? 0 : time.realDt);
	frames++;
	window.__frames = frames;
	// stats + dynamic resolution
	ema = ema * 0.95 + time.realDt * 1000 * 0.05;
	if (dynres && frames - lastScaleCheck > 45 && frames > 90) {
		lastScaleCheck = frames;
		if (ema > 19) post.setScale(post.scale - 0.1);
		else if (ema < 14.5 && post.scale < 1) post.setScale(post.scale + 0.05);
	}
	if (frames % 30 === 0 || frames < 5) {
		const info = renderer.info;
		Object.assign(stats, { fps: Math.round(1000 / ema), frameMs: +ema.toFixed(1), scale: post.scale, calls: info.render.calls, tris: info.render.triangles, textures: info.memory.textures, geometries: info.memory.geometries, sceneTris: countScene(scene).tris + countScene(skyScene).tris, internal: [post.width, post.height] });
		if (dbgEl) dbgEl.textContent = JSON.stringify(stats, null, 1);
	}
	const readyAfter = frozen ? 24 : 2;
	if (!window.__ready && frames >= readyAfter) { stats.phase = "ready"; window.__ready = true; }
}
renderer.info.autoReset = false;
const origRender = post.render.bind(post);
post.render = () => { renderer.info.reset(); origRender(); };
renderer.setAnimationLoop(loop);
// Deterministic seek for tools/film.mjs: freeze at t, render `frames` frames (TAA settles), resolve.
window.__seek = (t, frames = 6) => new Promise((resolve) => {
	time.frozen = t; time.t = t;
	const target = window.__frames + frames;
	const check = () => (window.__frames >= target ? resolve(window.__frames) : requestAnimationFrame(check));
	check();
});
