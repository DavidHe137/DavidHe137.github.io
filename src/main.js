// Brooklyn kitchen diorama — runtime entry (SPEC §7).
// Query params: ?quality=high|medium|low  ?t=<sec> (freeze)  ?cam=<bookmark>  ?debug=1
//               ?post=0 (raw render)  ?dynres=0  ?nointro=1
import * as THREE from "three";
import { Time } from "./engine/time.js";
import { detectQuality } from "./engine/quality.js";
import { initLoaders, tryGLTF, tryImport, json, countScene, onProgress, head, gltfLoader, batchStatic, batchRigid, capTextures } from "./engine/assets.js";
import { Post } from "./engine/post.js";
import { FurLOD } from "./engine/lod.js";
import { CameraRig, BOOKMARKS, filmPose, applyCameraData, resolveBookmarkTargets } from "./engine/camera.js";
import { OrbitInput } from "./engine/orbit.js";
import { BOARD, STANDS, contactShadows, moveBoard, onBoard, onStand, standTop } from "./engine/contact.js";
import { MOVED } from "./world/props.js";
import { hoodLight } from "./engine/hood.js";
import { LeanPost, leanify, leanLights, addProbe, blobShadows } from "./engine/lean.js";
import { gpuBatch } from "./engine/gpu_batch.js";
import { setupEnvironment, setupLights, tickShadowNoise, installWindowReflection, initRectAreaLights } from "./engine/lighting.js";
import { buildSkylineStandin, buildPropsStandin, buildRatStandin, STATIONS } from "./engine/standins.js";
import { loadKitchen, prepare } from "./world/kitchen.js";
import { makeDynres } from "./engine/dynres.js";
import { buildPosters, updatePosters, posterPose, buildLetterboard } from "./world/posters.js";
import { renderContent } from "./ui/content.js";
import { Overlay } from "./ui/overlay.js";
import { Loader } from "./ui/loader.js";
import { Ambience } from "./ui/audio.js";
import { loadBrigade } from "./engine/brigade.js";
import { setupDance } from "./engine/dance_bridge.js";
import { setupFX } from "./engine/fx.js";
// Perf: the boot sequence awaits each module in turn (kitchen -> sky -> props -> rats -> dance), so each download
// used to start only after the previous step's processing. Start every big download now (HTTP cache) so the network
// overlaps the processing. Same URLs as the loaders use; a failed prefetch is harmless.
// The loaders take the prefetched bytes (THREE.FileLoader patch below): a loader starting while the prefetch is still in
// flight used to download the file a second time (assets track: rat_anims.glb, 6.6 MB, twice).
const prefetched = new Map();
// §25 lean: the full-path files swap to the assets track's lean set here, in one place, so every loader (kitchen,
// props, record player, probes) picks them up unchanged (docs/contracts/assets.md).
// §25 (user, 2026-12-14): lean is the DEFAULT render path; ?render=full keeps the PBR/post-stack path.
const LEAN = new URLSearchParams(location.search).get("render") !== "full";
// Perf: BVH-accelerated raycasts for the autofocus of the full path's depth of field. Never in lean, which has no such
// blur: building the trees cost a third of the first seconds' script time, and computeBoundsTree re-sorts a geometry's
// index. That is fatal for a gpu_batch, whose objects are ranges of one index: the egg bowl was drawn as noodles.
if (!LEAN) try {
	const bvh = await import("three-mesh-bvh");
	THREE.BufferGeometry.prototype.computeBoundsTree = bvh.computeBoundsTree;
	THREE.BufferGeometry.prototype.disposeBoundsTree = bvh.disposeBoundsTree;
	THREE.Mesh.prototype.raycast = bvh.acceleratedRaycast;
} catch (e) { console.warn("[perf] three-mesh-bvh unavailable, brute-force raycasts", e); }
const LEAN_SWAP = LEAN ? {
	"/assets/models/kitchen.glb": "/assets/models/kitchen_lean.glb",
	"/assets/models/props.glb": "/assets/models/props_lean.glb",
	"/assets/models/record_player.glb": "/assets/models/record_player_lean.glb",
	"/assets/hdri/kitchen_probe.hdr": "/assets/env/kitchen_probe_128.hdr",
	"/assets/hdri/kitchen_window_reflection.hdr": "/assets/env/kitchen_window_reflection_192.hdr",
} : {};
{
	const load = THREE.FileLoader.prototype.load;
	THREE.FileLoader.prototype.load = function (url, onLoad, onProgress, onError) {
		let key = new URL((this.path || "") + url, location.href).pathname;
		if (LEAN_SWAP[key]) { key = LEAN_SWAP[key]; url = key; if (this.path) url = new URL(key, location.href).href; }
		const p = this.responseType === "arraybuffer" ? prefetched.get(key) : null;
		if (!p) return load.call(this, url, onLoad, onProgress, onError);
		prefetched.delete(key);
		this.manager.itemStart(url);
		p.then((buf) => {
			if (!buf) return load.call(this, url, onLoad, onProgress, onError);
			try { onLoad?.(buf); } catch (e) { onError?.(e); this.manager.itemError(url); }
			this.manager.itemEnd(url);
		});
		return undefined;
	};
}
if (new URLSearchParams(location.search).get("lofi") !== "1") {
	const pf = (u, priority = "low") => prefetched.set(u, fetch(u, { credentials: "same-origin", priority }).then((r) => (r.ok ? r.arrayBuffer() : null)).catch(() => null));
	// (lean: no skyline.glb, no lightmaps, no full-size HDRs: the backdrop, the BAKED atlas and env/*.hdr replace them)
	const sw = (u) => LEAN_SWAP[u] || u;
	pf(sw("/assets/models/kitchen.glb"), "high");
	for (const u of ["/assets/hdri/kitchen_probe.hdr", ...(LEAN ? [] : ["/assets/models/skyline.glb", "/assets/hdri/kitchen_window_reflection.hdr"]), "/assets/models/props.glb", "/assets/models/rat.glb", "/assets/models/rat_anims.glb", "/assets/models/rat_dances.glb", "/assets/models/record_player.glb"]) pf(sw(u));
}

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
// lean: the assets track's WebP posters (cdgs.png alone is 1.5 MB; the .webp sits next to it)
if (LEAN) for (const p of papers.papers || papers) if (typeof p?.image === "string") p.image = p.image.replace(/\.png$/, ".webp");
const loader = new Loader(site.name);

// Graceful floor: no WebGL2 (old/weak devices), ?lofi=1, or any boot failure before __ready -> the clean text page
// generated from content/*.json (the same block that serves SEO / screen readers) becomes the site.
function lofi(reason) {
	if (document.body.classList.contains("lofi")) return;
	console.warn("[engine] text version:", reason);
	document.body.classList.add("lofi");
	loader.done();
	document.querySelector("canvas.stage")?.remove();
	stats.phase = "lofi";
	window.__ready = true;
}
const hasGL2 = (() => { try { return !!document.createElement("canvas").getContext("webgl2"); } catch { return false; } })();
if (params.get("lofi") === "1" || !hasGL2) { lofi(hasGL2 ? "requested" : "no webgl2"); await new Promise(() => {}); }
addEventListener("error", (e) => { if (!window.__ready) lofi(e.message); });
addEventListener("unhandledrejection", (e) => { if (!window.__ready) lofi(String(e.reason?.message || e.reason)); });

// ------------------------------------------------------------------ renderer
const renderer = new THREE.WebGLRenderer({ antialias: false, powerPreference: "high-performance", stencil: false, depth: !LEAN || new URLSearchParams(location.search).get("post") === "0", preserveDrawingBuffer: false }); // (lean: only ever a full-screen pass on the canvas itself, which needs no depth)
renderer.toneMapping = THREE.NoToneMapping;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = !LEAN; // lean: blob shadows (lean.js), no shadow passes
renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.domElement.className = "stage";
renderer.domElement.setAttribute("aria-hidden", "true");
document.body.prepend(renderer.domElement);
const quality = detectQuality(renderer, params);
stats.quality = quality.name;
stats.gpu = quality.gpu;
initLoaders(renderer);
onProgress((p) => loader.progress(0.1 + p * 0.5)); // downloads: 10-60 %; the boot steps below fill the rest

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
// §24e: drag / pinch / wheel to look around (limits: engine.json -> explore). Off for the scripted film move.
const orbit = new OrbitInput(rig, renderer.domElement, engineData.explore || {});
orbit.enabled = !film;
window.__orbit = orbit; // tooling: __orbit.setOrbit({yaw, pitch, dist, target})

// §25c: ?render=lean = baked look, Lambert + SH probe for dynamics, one shadow, MSAA, one uber pass (lean.js)
const lean = LEAN;
stats.render = lean ? "lean" : "full";
const post = lean ? new LeanPost(renderer, scene, camera, quality) : new Post(renderer, scene, camera, quality);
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
const ctx = { lean: LEAN, THREE, scene, skyScene, renderer, camera, quality: quality.name, tier: quality, t: time.t, time, viewer: false, post, sockets: {}, gltf: null };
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
// Load perf: the boot runs behind the veil in slices of ~SLICE_MS. slice() ends the current slice once its budget is
// spent (a task boundary: input, the loader bar), so no single task freezes the page; the veil lifts when the scene is
// live (window.__ready), with every program compiled and the first frames drawn. stats.boot: slice count, longest slice.
const SLICE_MS = 40;
const bootSlices = (stats.boot = { slices: 0, maxSliceMs: 0 });
let sliceStart = performance.now();
const yieldTask = (() => {
	if (globalThis.scheduler?.yield) return () => globalThis.scheduler.yield();
	const ch = new MessageChannel(), q = [];
	ch.port1.onmessage = () => q.shift()?.();
	return () => new Promise((r) => { q.push(r); ch.port2.postMessage(0); });
})();
async function slice() {
	const d = performance.now() - sliceStart;
	if (d < SLICE_MS) return;
	if (bootSlices.slices++) bootSlices.maxSliceMs = Math.max(bootSlices.maxSliceMs, Math.round(d)); // (the 1st: the unsliced room boot)
	await yieldTask();
	sliceStart = performance.now();
}
// Everything the unit-owned modules (brigade, dance_bridge, fx) need. They push to env.updaters.
const env = { THREE, ctx, scene, skyScene, renderer, camera, post, quality, params, time, frozen, updaters, furLod, stats, standins, json, tryGLTF, tryImport, prepare, STATIONS, buildRatStandin, runHook, propsRoot: null, slice, progress: (p) => loader.progress(p) };
let fx = null;

// ------------------------------------------------------------------ 1) environment (priority)
stats.phase = "environment";
loader.progress(0.08);
const T0 = performance.now(), loadT = {}; const mark = (k) => (loadT[k] = Math.round(performance.now() - T0));
const kitchen = await loadKitchen(quality); mark("kitchen");
const envMap = await setupEnvironment(renderer, scene, kitchen.manifest); mark("environment");
stats.texCap = capTextures(kitchen.root, quality.texMax); // weak tiers: downscale big textures before first upload
scene.add(kitchen.root);
const contact = lean && params.get("contact") !== "0" ? contactShadows(renderer, scene, { every: quality.name === "high" ? 1 : 2, res: { high: 3072, medium: 2560 }[quality.name] ?? 1536 }) : null;
if (MOVED.prop_board) moveBoard(MOVED.prop_board);
const contactB = contact && contactShadows(renderer, scene, { every: quality.name === "high" ? 2 : 3, area: BOARD });
contactB?.overlay();
contact?.receive(kitchen.root); // before the room's programs compile
if (lean && params.get("hood") !== "0") hoodLight(scene, kitchen.root);
ctx.contact = contact;
ctx.sockets = kitchen.sockets;
if (kitchen.standin) standins.push("kitchen");
if (!lean) await initRectAreaLights(); // lean hides rect lights (leanLights) and never loads the LTC tables
const lights = setupLights(scene, quality, kitchen.gltfLights, { pendantPositions: kitchen.pendants, manifest: kitchen.lightsManifest });
post.spots = lights.spots;
post.params.exposure = lights.baked ? (lean ? engineData.exposure?.leanBaked : null) ?? engineData.exposure?.baked ?? 1.7 : engineData.exposure?.standin ?? 1.0; // bake is graded at AgX +1 stop (lean: its own, the baked statics read brighter)
post.points = lights.points;
if (lean) post.key = leanLights(scene, lights);

// skyline (skyline track: createSkyline() from src/world/skyline.js + assets/models/skyline.glb), far scene
// (lean: the assets track's layered backdrop, src/engine/backdrop.js, 6 draws and ~320 KB instead of skyline.glb)
const skyMod = lean ? await tryImport("/src/engine/backdrop.js") : await tryImport("/src/world/skyline.js");
let skylineOk = false;
if (skyMod?.createSkyline && (await head(lean ? "/assets/backdrop/backdrop.json" : "/assets/models/skyline.glb"))) {
	try {
		const sky = await skyMod.createSkyline({ THREE, quality: quality.name, loader: gltfLoader() });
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
				// match rain.js's pre-blur of the background behind the drops to our DoF: CoC at infinity in full-res px
				updaters.push({ update: () => {
					const P = post.params;
					const fl = (P.sensorHeight * 0.5) / Math.tan(THREE.MathUtils.degToRad(camera.getEffectiveFOV()) * 0.5);
					const cocInf = Math.min(P.maxCocFrac * post.height, ((fl / P.fStop) * fl / Math.max(1e-3, P.focus - fl)) / P.sensorHeight * post.height * 0.5) * (P.enabled.dof ? 1 : 0);
					const lod = Math.max(0, Math.log2(Math.max(1, 0.6 * cocInf)));
					for (const u of h.uniforms || []) if (u.uGlassBackLod) u.uGlassBackLod.value = lod;
				} });
				ctx.rain = h;
			}
		} catch (e) { console.error("[engine] rain.js failed", e); }
	}
}

// §12 night-glass interior reflection (environment's windowReflection hdr; lighting.js). Installed AFTER rain so the
// overlay inherits the glass layer; then rain.js's own faint room sheen is switched off to avoid doubling it.
// (not in lean: one program and a 56 KB HDR; rain.js keeps its own faint room sheen on the glass)
if (params.get("winrefl") !== "0" && !lean) {
	try {
		ctx.windowReflection = await installWindowReflection(scene);
		if (ctx.windowReflection && ctx.rain?.setWeather) {
			const w = await json("/content/scene/skyline_weather.json").catch(() => ({}));
			ctx.rain.setWeather({ ...w, glass: { ...(w.glass || {}), glassRefl: 0 } });
		}
	} catch (e) { console.warn("[engine] window reflection failed", e); }
}

// letterboard + posters (data-driven)
const letterboard = buildLetterboard(site.name, kitchen.sockets.socket_letterboard);
letterboard.position.z += 0.011; // (its feet stood in the upstand behind it)
scene.add(letterboard);
mark("sky+rain+reflection");
const posters = await buildPosters(papers, kitchen.sockets); mark("posters");
scene.add(posters.group);

// §24f load: shader programs are the biggest load cost (every lit material links once; the link-status check blocks
// the main thread). Compile with the HDR target bound (programs differ by render target: linear + no tone mapping),
// through compileAsync, so GPUs with KHR_parallel_shader_compile link on driver threads while the loader animates.
// visibleOnly: three's compile() also builds programs for hidden objects (templates, state variants); the first
// frame needs only what is drawn, the rest compiles in the "cast" pass before the loop starts.
async function precompile(label, { visibleOnly = false } = {}) {
	const t0 = performance.now(), n0 = renderer.info.programs?.length ?? 0;
	const stash = [];
	if (visibleOnly) {
		const hide = (o) => { if (o.material) { stash.push([o, o.material]); o.material = null; } o.children.forEach(hide); };
		const walk = (o) => { if (!o.visible) return hide(o); o.children.forEach(walk); };
		walk(scene);
	}
	try {
		// without KHR_parallel_shader_compile, compileAsync only logs a warning and does the same as compile()
		const par = renderer.extensions.has("KHR_parallel_shader_compile");
		const comp = (sc, cam) => (par ? renderer.compileAsync(sc, cam) : (renderer.compile(sc, cam), null));
		renderer.setRenderTarget(post.sceneRT);
		const a = comp(scene, camera); // compile() itself is synchronous: materials can be restored now
		for (const [o, m] of stash) o.material = m;
		stash.length = 0;
		const b = comp(skyScene, skyCam);
		renderer.setRenderTarget(null);
		await Promise.all([a, b]);
	} catch (e) { console.warn("[engine] precompile failed", e); renderer.setRenderTarget(null); for (const [o, m] of stash) o.material = m; }
	(stats.compile ||= {})[label] = { ms: Math.round(performance.now() - t0), programs: (renderer.info.programs?.length ?? 0) - n0 };
}

// ------------------------------------------------------------------ 2) props (before the first frame)
// The props add live lights (burner glow, candle). The light count is part of every lit program, so drawing the
// first frame before the props compiled the whole kitchen twice (118 programs, ~45 of them duplicates).
stats.phase = "props";
const propsMod = await tryImport("/src/world/props.js");
let propsRoot = null;
if (propsMod?.createProps && (await head("/assets/models/props.glb"))) {
	try {
		const props = await propsMod.createProps({ quality: quality.name, renderer });
		propsRoot = props.object;
		// the modelled letterboard has its own frame where buildLetterboard's stands: its bars came through the felt as dotted lines
		propsRoot.getObjectByName("prop_letterboard")?.traverse((o) => { if (o.isMesh) o.visible = false; });
		prepare(propsRoot, quality);
		capTextures(propsRoot, quality.texMax);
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
env.propsRoot = propsRoot;
mark("props");

// first meaningful frame: compile, render a couple of frames behind the veil, then lift it
loader.progress(0.6);
if (lean) {
	// SH9 from assets/env/env.json (the assets track's projection of the room probe); else projected here from the HDR
	const envJson = await json("/assets/env/env.json").catch(() => null);
	addProbe(scene, { sh9: envJson?.probes?.kitchen_probe?.sh9 || null, intensity: scene.environmentIntensity ?? 1 });
	stats.leanMaterials = leanify(scene);
	mark("lean");
}
// load perf: not awaited here. With KHR_parallel_shader_compile the room's programs link on driver threads while the
// characters build below (awaited before the cast pass); without it compile() is synchronous as before.
const roomCompiled = precompile("room", { visibleOnly: true }).then(() => mark("compileRoom"));
// Load perf: the veil now stays up until the scene is live. It used to lift here after two room frames, over a page
// then frozen for seconds while the characters loaded; it lifts (and the intro starts) once the loop has drawn its
// first frames. Those two hidden frames are gone too: their texture uploads and first-draw shader work happen once
// either way (in the loop's first frames, still behind the veil), and the characters no longer wait for them
// (SwiftShader: ready -1 s). `firstRoomFrame` stays in __stats.load (= compileRoom) for the tools that read it.
mark("firstRoomFrame");
loader.progress(0.62);
await slice();

// ------------------------------------------------------------------ 3) characters (stream in)
stats.phase = "characters";
// Characters (owned by the brigade unit: src/engine/brigade.js)
await loadBrigade(env); mark("rats");
await slice();
fx = ctx.fx = await setupFX(env); mark("fx");
await slice();
stats.standins = standins;
// bookmarks that follow live objects (only when the user hasn't moved off the start pose yet)
resolveBookmarkTargets(engineData, scene);
if (!film && !params.has("campos") && startCam !== "default" && !rig.anim) rig.set(BOOKMARKS[startCam]);

// ------------------------------------------------------------------ record player + music + dance (owned by the dance-wiring unit)
const dance = await setupDance(env); mark("dance");
loader.progress(0.93);
await slice();
// static batching + cached static shadows (engine perf unit: assets.js batchStatic, post.js ShadowCache). ?batch=0 for A/B
capTextures(scene.getObjectByName("record_player"), quality.texMax);
if (params.get("batch") !== "0") {
	const batch = batchStatic([kitchen.root, propsRoot, scene.getObjectByName("record_player")], { scene, collapseTextures: quality.batchCollapse || 0 });
	updaters.push(batch);
	stats.batch = batch.stats;
	// director objects (pots, tomatoes, tools) move as rigid units: merge each holder's parts in holder space
	if (ctx.director?.objects) {
		const rigid = batchRigid(() => Object.values(ctx.director.objects).map((o) => o.holder), { scene });
		updaters.push(rigid);
		stats.rigid = rigid.stats;
	}
	mark("batch");
	await slice();
}
stats.shadowCache = post.shadowCache?.stats;
if (lean) {
	stats.leanMaterials += leanify(scene);
	// §25a: one BatchedMesh per (material, layout) for every opaque non-skinned mesh, statics and moving objects alike.
	// Batched sources move to gpu_batch's hidden layer; the picking raycaster tests every layer. ?gpubatch=0 for A/B.
	if (params.get("gpubatch") !== "0") {
		// (not the BAKED room meshes: big single meshes without normals, nothing to gain)
		// nor the letterboard: its letters sit 1 mm in front of the board and need their own draw order
		const keep = (o) => { if (o.geometry && !o.geometry.attributes.normal) return true; for (let p = o; p; p = p.parent) if (p === letterboard) return true; return false; };
		const gb = gpuBatch(scene, { exclude: keep, minPerBatch: 1 });
		post.preRender = () => gb.update();
		post.batches = gb.batches;
		stats.gpuBatch = gb.stats;
	}
	// rats and the director's loose objects (bowls, eggs, tools: adopted props_* nodes have their shadow in the bake)
	const objRoots = () => Object.values(ctx.director?.objects || {}).filter((o) => !o.adopted).map((o) => o.holder);
	const tops = contact ? STANDS.map((n) => standTop(scene, n)).filter(Boolean) : [], contactS = tops.map((area, i) => contactShadows(renderer, scene, { every: params.get("still") === "1" ? 1 : quality.name === "high" ? 3 : 5, phase: i, area }));
	for (const c of contactS) c.overlay();
	const blobs = blobShadows(scene, () => [...pickables().map((p) => p.object), ...objRoots()], { max: 96, ground: ctx.director?.ground ? (x, z, y) => ctx.director.ground(x, z, y, 0) : null, skip: contact ? (x, z, g) => Math.abs(g - 0.92) < 0.004 || onBoard(x, z, g) || onStand(tops, x, z, g) : null }); // the worktop and the board: contact.js
	const pre = post.preRender;
	contact?.collect();
	contactB?.collect();
	for (const c of contactS) c.collect();
	post.preRender = () => { pre?.(); blobs.update(); post.upload(); contact?.update(); contactB?.update(); for (const c of contactS) c.update(); };
	mark("gpuBatch");
	await slice();
}
await roomCompiled;
await precompile("cast"); mark("compileCast"); // rats, record player, batches: before the loop's first frame
loader.progress(0.95);
await slice();
// load perf: upload every texture now, in slices behind the veil, instead of inside whichever frame first draws it
// (the intro camera and the first drag used to hitch on uploads of things the first frames had not drawn)
{
	const seen = new Set();
	const add = (t) => { if (t?.isTexture && !t.isRenderTargetTexture && !seen.has(t)) seen.add(t); };
	scene.traverse((o) => {
		for (const m of Array.isArray(o.material) ? o.material : o.material ? [o.material] : []) {
			for (const k in m) if (m[k]?.isTexture) add(m[k]);
			if (m.uniforms) for (const k in m.uniforms) add(m.uniforms[k]?.value);
		}
	});
	for (const t of seen) { try { renderer.initTexture(t); } catch {} await slice(); }
	mark("textures");
}
loader.progress(0.98);

// ------------------------------------------------------------------ interaction: posters
const overlay = new Overlay(() => closePoster());
if (!frozen) new Ambience();
const raycaster = new THREE.Raycaster();
raycaster.layers.enableAll(); // its target lists are explicit; lean batches move their sources to a hidden layer
const ndc = new THREE.Vector2();
const hitMeshes = posters.items.flatMap((it) => it.obj.userData.hit);
const rpHits = dance.hits || [];
let hovered = null, openItem = null, pointerDirty = false;
renderer.domElement.addEventListener("pointermove", (e) => { ndc.set((e.clientX / innerWidth) * 2 - 1, -(e.clientY / innerHeight) * 2 + 1); pointerDirty = true; });
// §25f: one pick for everything clickable. The nearest hit wins: poster, record player, or a rat. Rats are picked
// with a sphere per rat from its world bounds (no skinned-mesh raycasts). A click is a press that moved < 6 px
// (orbit.consumeDrag), for mouse and touch alike; the director's reactions are called only if it provides them.
const _box = new THREE.Box3(), _sph = new THREE.Sphere(), _hitP = new THREE.Vector3(), _sz = new THREE.Vector3();
let ratRoots = null;
function pickables() {
	const d = ctx.director;
	if (d?.pickables) return d.pickables();
	if (!ratRoots) { ratRoots = []; scene.traverse((o) => { if (/^rat_/.test(o.name) && o.parent && !/^rat_/.test(o.parent.name)) ratRoots.push({ id: o.name.slice(4), object: o }); }); }
	return ratRoots;
}
function pickRat(ray) {
	let best = null;
	for (const p of pickables()) {
		const o = p.object;
		if (!o?.visible || !o.parent) continue;
		_box.setFromObject(o);
		if (_box.isEmpty()) continue;
		_box.getCenter(_sph.center);
		_box.getSize(_sz);
		_sph.radius = p.radius ?? THREE.MathUtils.clamp(0.42 * Math.max(_sz.x, _sz.y, _sz.z), 0.035, 0.09);
		if (!ray.intersectSphere(_sph, _hitP)) continue;
		const dist = _hitP.distanceTo(ray.origin);
		if (!best || dist < best.dist) best = { kind: "rat", id: p.id, dist, point: _hitP.clone() };
	}
	return best;
}
function pickAll() {
	raycaster.setFromCamera(ndc, camera);
	let best = null;
	const ph = raycaster.intersectObjects(hitMeshes, false)[0];
	if (ph) best = { kind: "poster", item: ph.object.userData.poster, dist: ph.distance, point: ph.point };
	if (rpHits.length) { const h = raycaster.intersectObjects(rpHits, true)[0]; if (h && (!best || h.distance < best.dist)) best = { kind: "rp", dist: h.distance, point: h.point }; }
	const r = pickRat(raycaster.ray);
	if (r && (!best || r.dist < best.dist)) best = r;
	return best;
}
let hoverRat = null;
renderer.domElement.addEventListener("click", (e) => {
	if (orbit.consumeDrag()) return; // §24e: the end of a drag is not a click
	ndc.set((e.clientX / innerWidth) * 2 - 1, -(e.clientY / innerHeight) * 2 + 1);
	const h = openItem ? null : pickAll();
	if (h?.kind === "rp") { dance.toggle(); return; } // inside the user gesture (autoplay policy)
	if (h?.kind === "rat") {
		const d = ctx.director;
		// director API (docs/contracts/animation.md): poke(id, point) -> { id, level, glancers } | null; the rat looks at point
		const r = d?.poke ? d.poke(h.id, h.point) : null;
		stats.lastPoke = { id: h.id, ok: !!r, level: r?.level ?? 0, t: +time.t.toFixed(2) };
		return;
	}
	const it = h?.kind === "poster" ? h.item : openItem ? pick() : null;
	if (it && it !== openItem) openPoster(it);
	else if (!it && openItem) overlay.close();
});
function pick() {
	raycaster.setFromCamera(ndc, camera);
	const hit = raycaster.intersectObjects(hitMeshes, false)[0];
	return hit?.object.userData.poster || null;
}
let returnPose = null; // where an explored camera goes back to when the poster closes
function openPoster(it) {
	if (!openItem) returnPose = orbit.active ? rig.current() : null;
	openItem = it;
	orbit.enabled = false;
	const side = innerWidth > 820 ? 1 : 0;
	rig.parallaxScale = 0.25;
	rig.goTo(posterPose(it, 30, innerWidth / innerHeight, side), 1.5, { arc: 0.03 });
	overlay.show(it.paper);
	document.body.classList.add("reading");
}
function closePoster() {
	openItem = null;
	rig.parallaxScale = 1;
	const back = returnPose;
	returnPose = null;
	rig.goTo(back || BOOKMARKS[rig.home], 1.4, { arc: 0.02 }).then(() => { if (back && !openItem && !rig.anim) orbit.resume(); });
	orbit.enabled = !film;
	document.body.classList.remove("reading");
}
// §24e: home (double-click on empty space, the button, or the Home / H key) eases back to the start bookmark
function goHome() { if (openItem) return; rig.goTo(BOOKMARKS[rig.home], 1.2, { arc: 0.02 }); }
orbit.onHome = goHome;
renderer.domElement.addEventListener("dblclick", (e) => {
	ndc.set((e.clientX / innerWidth) * 2 - 1, -(e.clientY / innerHeight) * 2 + 1);
	raycaster.setFromCamera(ndc, camera);
	if (openItem || pick() || (rpHits.length && raycaster.intersectObjects(rpHits, true).length)) return;
	goHome();
});
const homeBtn = document.createElement("button");
homeBtn.className = "home-view";
homeBtn.type = "button";
homeBtn.title = "Back to the start view (double-click, or H)";
homeBtn.setAttribute("aria-label", "Reset the camera view");
homeBtn.innerHTML = `<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 7.5 8 2.5l6 5M4 6.5V13h3V9.5h2V13h3V6.5" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linejoin="round"/></svg><span>view</span>`;
homeBtn.addEventListener("click", goHome);
document.body.appendChild(homeBtn);
orbit.onChange = (active) => homeBtn.classList.toggle("show", active);
// §24e: while exploring, focus on what is under the screen centre (BVH raycast against the static set + props;
// rats sit on the counter, so the counter under them is close enough). Nothing hit (through the window) = the city.
const focusRay = new THREE.Raycaster();
focusRay.firstHitOnly = true;
let focusMeshes = null;
const focusable = (o) => {
	if (!o.isMesh || o.isSkinnedMesh || o.isBatchedMesh || !o.visible || !o.layers.test(focusRay.layers) || o.userData.winReflOverlay) return false;
	if (o.material?.transparent && !o.material.depthWrite) return false; // fx sprites, steam
	for (let p = o; p; p = p.parent) if (/^(rat_|fx_)/.test(p.name)) return false;
	return true;
};
const needsBvh = (o) => { const g = o.geometry; return g && !g.boundsTree && g.computeBoundsTree && g.attributes.position && !o.morphTargetInfluences; };
function focusTargets() {
	const list = [];
	const t0 = performance.now();
	scene.traverse((o) => {
		if (!focusable(o)) return;
		if (needsBvh(o)) { try { o.geometry.computeBoundsTree(); } catch {} }
		list.push(o);
	});
	stats.focusBvhMs = Math.round(performance.now() - t0);
	return list;
}
// Load perf: the first drag used to build every focus BVH in one frame (~200 ms on SwiftShader). Build them after
// ready instead, one mesh per idle callback (live pages only: ?t= tools keep the exact old raycast state).
function prebuildFocusBvh() {
	if (frozen || LEAN) return;
	const todo = [];
	scene.traverse((o) => { if (focusable(o) && needsBvh(o)) todo.push(o.geometry); });
	todo.sort((a, b) => a.attributes.position.count - b.attributes.position.count); // small first
	const idle = globalThis.requestIdleCallback || ((f) => setTimeout(() => f({ timeRemaining: () => 8 }), 50));
	const step = (dl) => {
		const until = performance.now() + (dl.didTimeout ? 8 : Math.max(2, dl.timeRemaining() - 2)); // a busy page still gets ~8 ms/60 ms
		do { const g = todo.shift(); if (g && !g.boundsTree) { try { g.computeBoundsTree(); } catch {} } } while (todo.length && performance.now() < until);
		if (todo.length) idle(step, { timeout: 60 });
	};
	idle(step, { timeout: 60 });
}
const _c0 = new THREE.Vector2(0, 0);
function autoFocus() {
	if (LEAN || !orbit.active || rig.anim) return; // (lean has no lens blur to focus)
	focusMeshes ||= focusTargets();
	focusRay.setFromCamera(_c0, camera);
	focusRay.far = 30;
	const hit = focusRay.intersectObjects(focusMeshes, false)[0];
	rig.focusTarget = hit ? Math.max(0.12, hit.distance) : 600;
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
let ema = 16.7, frames = 0;
const dynStep = makeDynres({ top: quality.scale, min: quality.minScale });
// dynres window: wall-clock frame times since the last check (time.realDt is capped at 100 ms, which used to hide
// exactly the slow machines: under 10 fps no frame fed the average and the scale never dropped)
let dynLast = 0, dynT = 0, dynN = 0, dynSkip = 6;
const dynres = params.get("dynres") !== "0" && !frozen;

let exposure0 = null;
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
	// The evening starts over every 12 minutes: tomatoes back in the bowl, eggs back on the fridge, a cook at another door. A short
	// dip to dark covers it (everything used to jump in plain sight). Not on the first start: the veil does that.
	const dir = ctx.director;
	if (exposure0 === null) exposure0 = post.params.exposure;
	if (dir?.duration && !frozen && dir.time > 3) {
		const r = dir.recipeTime % dir.duration, d = Math.min(r, dir.duration - r), k = Math.min(1, Math.max(0, (d - 0.15) / 1.3));
		post.params.exposure = exposure0 * k * k * (3 - 2 * k);
	}
	if (usePost) post.render();
	else { renderer.setRenderTarget(null); renderer.autoClear = false; renderer.clear(); renderer.render(skyScene, skyCam); renderer.clearDepth(); renderer.render(scene, camera); renderer.autoClear = true; }
}

function loop() {
	time.tick();
	ctx.t = time.t;
	for (const u of updaters) { try { u.update(time.dt, time.t); } catch (e) { console.error(e); updaters.splice(updaters.indexOf(u), 1); } }
	if (pointerDirty && !frozen && !orbit.ptrs.size) {
		pointerDirty = false;
		const h = openItem ? null : pickAll();
		const it = h?.kind === "poster" ? h.item : null;
		if (it !== hovered) {
			if (hovered) hovered.hoverTarget = 0;
			hovered = it;
			if (hovered) hovered.hoverTarget = 1;
		}
		const rat = h?.kind === "rat" ? h.id : null;
		if (rat !== hoverRat) { hoverRat = rat; ctx.director?.hover?.(rat, h?.point || null); }
		stats.hover = h?.kind ? (h.kind === "rat" ? "rat:" + h.id : h.kind) : null;
		renderer.domElement.style.cursor = h ? "pointer" : "";
		// cursor-follow look-at for idle glances: the pointer ray on the counter plane
		if (ctx.director?.lookAt) {
			const t = (0.92 - raycaster.ray.origin.y) / raycaster.ray.direction.y;
			ctx.director.lookAt(t > 0 && t < 6 ? raycaster.ray.at(t, new THREE.Vector3()) : null);
		}
	}
	if (frames % 4 === 0) autoFocus();
	updatePosters(posters.items, frozen ? 0 : time.realDt);
	dance.update(time.dt, time.t);
	fx?.update?.(time.dt, time.t);
	renderFrame(frozen ? 0 : time.realDt);
	frames++;
	window.__frames = frames;
	// stats + dynamic resolution
	// (a stall or a background tab is not a slow GPU: frames over 100 ms don't feed the average)
	if (time.realDt < 0.1) ema = ema * 0.95 + time.realDt * 1000 * 0.05;
	// (the steps: engine/dynres.js)
	if (dynres) {
		const now = performance.now(), d = dynLast ? now - dynLast : 0;
		dynLast = now;
		if (dynSkip > 0) dynSkip--; // the frames right after a target reallocation (and the first) are not the GPU's speed
		else if (d > 0 && d < 1000) { dynT += d; dynN++; } // (longer: a stall or a background tab)
		if ((dynN >= 12 && dynT >= 500) || (dynN >= 3 && dynT >= 1200)) { // (very slow GPUs: 3 frames are enough)
			const s = dynStep(dynT / dynN, post.scale, now);
			dynT = dynN = 0;
			if (s !== post.scale) { post.setScale(s); dynSkip = 3; }
		}
	}
	if (frames % 30 === 0 || frames < 5) {
		const info = renderer.info;
		Object.assign(stats, { fps: Math.round(1000 / ema), frameMs: +ema.toFixed(1), scale: post.scale, calls: info.render.calls, tris: info.render.triangles, textures: info.memory.textures, geometries: info.memory.geometries, sceneTris: countScene(scene).tris + countScene(skyScene).tris, internal: [post.width, post.height] });
		if (dbgEl) dbgEl.textContent = JSON.stringify(stats, null, 1);
	}
	const readyAfter = frozen ? 24 : 2;
	if (!window.__ready && frames >= readyAfter) { mark("firstFrames"); stats.load = loadT; stats.phase = "ready"; window.__ready = true; console.info("[load] ms since kitchen start", JSON.stringify(loadT)); }
}
renderer.info.autoReset = false;
const origRender = post.render.bind(post);
post.render = () => { renderer.info.reset(); origRender(); };
renderer.setAnimationLoop(loop);
// load perf: lift the veil (and start the camera intro) once the loop has drawn its first frames (window.__ready)
{
	const reveal = () => {
		if (!window.__ready) return requestAnimationFrame(reveal);
		loader.done();
		if (!frozen && params.get("nointro") !== "1" && !params.has("cam")) rig.intro(BOOKMARKS[startCam], 4.2);
		setTimeout(prebuildFocusBvh, 1500); // after the veil's fade
	};
	requestAnimationFrame(reveal);
}
// Deterministic seek for tools/film.mjs: freeze at t, render `frames` frames (TAA settles), resolve.
window.__seek = (t, frames = 6) => new Promise((resolve) => {
	time.frozen = t; time.t = t;
	const target = window.__frames + frames;
	const check = () => (window.__frames >= target ? resolve(window.__frames) : requestAnimationFrame(check));
	check();
});
