# Agent notes: roadblocks and workarounds

> Scope (SPEC §22): record **important learnings** as well as roadblocks and workarounds: techniques that worked or failed, tuned values and the reasoning behind them, gotchas, useful critic prompts, and perf numbers. Interfaces go in `docs/contracts/<track>.md` (SPEC §21).

Read this before you start. **When you or your sub-agents hit a roadblock and find a workaround, write it down.** Each session appends to its own file, `docs/agent-notes/<track>[-<unit>].md`, which avoids merge conflicts. The orchestrator periodically merges the best ones here. Use the format: **Problem → Workaround → Where it applies.** Leads must pass this rule into every sub-session brief.

## Orchestration
- **Messages sent with `send_message` queue until the recipient's turn ends,** and a long-running lead's turn can last hours. → Send with `priority: "next"` to join the running turn. (`"now"` interrupts it.)
- **Cloud sessions CAN start their own sub-sessions** with `create_session`, and grandchildren work. → Fan out freely, with one owner per file path.
- **`list_events` output is huge.** → Filter with `kinds: ["assistant"]` or `["user"]`, then grep the saved file instead of reading it whole.

## Tooling
- **`tools/shoot.mjs` serves the repo root relative to its own location.** → When checking another branch in a git worktree, run *that worktree's* `tools/shoot.mjs`, or you'll get 404s.
- **Playwright's `page.screenshot` can hang waiting for web fonts on heavy WebGL pages.** → Capture through CDP instead (`Page.captureScreenshot`, which shoot.mjs already does).
- **Blender 5.3.1 runs headless fine,** including Cycles on CPU, glTF export and `quadriflow_remesh`. Install with: `mkdir -p /opt/blender && curl -sL https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz | tar xJ -C /opt/blender && ln -sf /opt/blender/blender-5.3.1-linux-x64/blender /usr/local/bin/blender`
- **The overpass-api.de tunnel drops.** → Use NYC Open Data (`data.cityofnewyork.us/resource/5zhs-2jue.json`) for building footprints and heights.
- **Run Python that reads downloaded files with `python3 -I`.**

## three.js
- **GLTFLoader sanitises node names and drops "."** (`upper_arm.L` becomes `upper_armL`). → Use `THREE.PropertyBinding.sanitizeNodeName()` or `getBone()` from `src/characters/rat.js`. Blender-exported clip tracks are sanitised the same way, so they still bind.
- **r187 deprecations:** `THREE.Clock` → use `THREE.Timer`. `PCFSoftShadowMap` was removed → use `PCFShadowMap`.
- **SwiftShader frame rates mean nothing.** Use it for correctness only, and measure performance with `tools/perf.mjs` on real GPU tiers.

- **The meshopt quantisation pass in gltf-transform breaks the CPU morph bake and the shell-fur shaders.** Positions and morph deltas end up as normalised integers, so maths in metres comes out wrong (seen in rat variants and fur). *Workaround:* quantise only NORMAL, TEXCOORD, JOINTS and WEIGHTS, keep POSITION as float, and use `sparse()` for the morphs. Alternatively, decode attributes to Float32 with `getComponent` before doing CPU maths. *Where it applies:* any skinned or morphing glb whose geometry gets processed on the CPU or in a custom shader that works in metres. (From the character track, 00:00 UTC.)
- **A track can ship a stale copy of another track's asset.** The engine's branch carried an old skyline.glb, and that produced a "near-field wall" bug that wasn't real. *Workaround:* merge the owner's branch rather than copying files. When an issue appears in another track's asset, first check its blob hash against the owner's branch: `git rev-parse <branch>:<path>`.

## Digest 2026-12-13 00:35 UTC (from docs/agent-notes)

### Network / proxy
- **`storage.googleapis.com` and `github.com` HTML pages return 403 through the proxy, and so do GitHub API listings.** → *`raw.githubusercontent.com` and GitHub release assets work. To list a repo, run `git clone --depth 1 --filter=blob:none --no-checkout` and then `git ls-tree -r --name-only HEAD`.* → Any dataset fetch (dance-mocap.md, dance.md).
- **Overpass mirrors are all down or refuse this container.** → *Use the OSM API 0.6 `/map?bbox=W,S,E,N` on small tiles (~0.003–0.006°), parse it with ElementTree and cache it. For Socrata, a bad `$select` returns a 400 with the reason in the body.* → Any OSM need (skyline-bridges.md, skyline-data.md).
- **yt-dlp hits the bot check, and the YouTube IFrame player returns error 150 in headless Chromium for every video.** → *This comes from the environment, not the video. Test with an injected fake `YT` (`?fake=play`) or a frozen `?song=`, and never set `referrerpolicy="no-referrer"`.* → Engine and music tests (dance-music.md).

### Blender headless
- **Workbench, Eevee and the compositor (OIDN) fail with "Couldn't open libEGL.so.1".** → *`apt-get install -y libegl1 libgl1 libgl1-mesa-dri libegl-mesa0`. The EGL_BAD_MATCH warnings afterwards are harmless.* → Any Blender render or denoise (dance-mocap.md, environment.md).
- **Blender 5.3.1 imports EXT_meshopt_compression glbs directly.** → *Import rigs with `bone_heuristic="BLENDER"` so the rest TRS matches rat.glb exactly (TEMPERANCE re-orients bones). If a quantised glb still fails, run `node tools/blender/bake_decode.mjs <glb>`.* → Any track that re-exports clips or imports neighbours (dance-moves.md, environment.md).
- **The glTF exporter converts frames to seconds at the scene fps (24 by default) and starts at `frame_start`.** → *Set `scene.render.fps=30`, `fps_base=1` and `frame_start=0`, then read the exported accessors back and assert each clip's duration.* → Every clip export (dance-mocap.md, animation.md).
- **The glTF exporter flips TEXCOORD_0.v (v' = 1 − v).** → *Un-flip it in the shader (`1.0 - vUv.y`), or take height from the world position. Blender 5.3 also has no `export_loose_points` or `export_loose_edges`: use `use_mesh_vertices` and `use_mesh_edges` with `export_attributes=True`, and FLOAT_VECTOR, not FLOAT_COLOR (which also emits COLOR_0).* → Shaders that read UVs as metres, and point or line layers (skyline-facades.md, skyline.md).
- **Exporter quirks with materials and naming.** `Sheen Weight` is ignored (the tint goes straight to sheenColorFactor). Importing crashes with `KeyError "Iridescence Factor"` if you created a group named "glTF Material Output". → *Set weight 1 and pre-multiply the tint. Name your group "glTF Settings".* → Blender-authored materials (dance-record.md, environment.md).
- **Objects land in the wrong place.** World-space boolean cutters miss targets that sit under an offset parent, and joining moves parts created under a parent. → *Parent the cutter to the target's parent before applying. Create parts unparented, join them, then parent.* → Builders that use booleans or joins (dance-record.md, props.md).
- **Blender's bundled Python has no Pillow, and Blender runs dirty the tracked `tools/blender/__pycache__`.** → *Rasterise text with the system `python3` + PIL in a subprocess. Run `git checkout tools/blender/__pycache__` before committing.* → Any Blender builder (dance-record.md, skyline-data.md).

### gltf-transform / glb pipeline
- **gltf-transform `meshopt` moves the POSITION dequantisation onto the node transform, and it skips TEXCOORD outside [0,1].** → *When you reuse `node.geometry`, copy the node's TRS. Shift UVs by whole tiles so they fit in [0,1].* → Any optimised glb (skyline.md, props.md).
- **Pipeline breakages.** `mergeDocuments` leaves one buffer per source ("GLB must have 0–1 buffers"), and `optimize.mjs` prunes the skin of a skeleton-only glb. → *Move every accessor to buffer 0 and dispose the rest. Optimise only the final merged glb.* → Pack and assemble scripts (props.md, dance-mocap.md).
- **Draw calls and triangles.** Exporting a mesh per part cost about 206 draw calls for one prop, and a 4110-building glb (65 MB) took 4 minutes to load in SwiftShader. → *Join by (parent empty, material) to get about 31 calls. `optimize.mjs --simplify 0.5` halves lathe and loft triangles with no visible change. Occlusion-cull hidden geometry (65 MB → 8 MB).* → Hero props, far scenes (dance-record.md, skyline-facades.md).

### three.js r187
- **GLTFLoader adds suffixes to duplicate node names (`socket_hand_L_1`), and the glTF scene can share the root node's name.** → *Look sockets up under their prop node with `^name(_\d+)?$`, and search descendants rather than `root.getObjectByName`.* → Any name-based lookup (props.md).
- **Uniform gotchas.** Uniforms on a shared material don't refresh per mesh. `clone()` deep-copies uniforms, so the clone loses `uTime`. A declared uniform missing from `uniforms` reads 0, which can give NaN or black. → *Clone per mesh or set `uniformsNeedUpdate`, share the same `uniforms` object, and merge every uniform in before building materials.* → Custom shaders (skyline-rain.md, skyline-water.md).
- **Transmission objects can't see each other or a separately rendered far pass.** → *Make inner objects (ice, liquid in a bottle) opaque. Use reflection-only additive glass in front of the sky (MeshPhysical with a black base and AdditiveBlending).* → Glass and liquids (props.md, engine.md).
- **Multi-pass state traps.** `renderer.render()` re-derives a parentless camera's `matrixWorld`. `renderer.info.render.frame` counts render calls, not frames. → *Set `.matrix` and `.matrixWorld` with `matrixAutoUpdate=false`, and gate per-frame work on your own flag.* → Reflections, multi-pass engines (skyline.md).
- **PropertyMixer skips writing unchanged values, so post-mixer bone edits accumulate on held poses.** → *Snapshot the clean pose after the mixer and restore it before the next mixer update.* → Any additive or procedural bone layer (animation.md).
- **Hashing a per-object id from an interpolated attribute gives streak noise.** → *Use `flat` varyings and `floor(id + 0.5)`. Also, GLSL `smoothstep(e0, e1, x)` with e0 > e1 is undefined, so write `1.0 - smoothstep(...)`.* → Shaders (skyline.md, skyline-water.md).

### Depth, DOF, transparency
- **A 0.15 m rat and a city up to 8 km away can't share one depth buffer.** → *Render the sky scene first (near 5, far 9000), then `clearDepth()`, then the interior (near 0.02, far 40). DOF reads depth 1 as far.* → Engine and any preview harness (engine.md, skyline-rain.md).
- **Depth-based DOF after glass.** Glass that writes no depth gets the CoC of infinity, and glass that writes depth everywhere makes the city sharp. → *Write `gl_FragDepth` only where content lives (drops above about 1.6 px, film) and far elsewhere. Sample the background pre-blurred wherever you write near depth.* → Decals or effects on glass in front of far scenes (skyline-rain.md).
- **Lightmaps plus IBL double-count the bounce.** → *Set `lightMapIntensity = π` for Cycles bakes, remove IBL diffuse on baked materials, and scale IBL specular by lightmap luminance.* → Baked environments (engine.md, environment.md).

### SwiftShader / headless screenshots / determinism
- **Black frames with no page error,** from a redeclared shader local or a single NaN pixel spreading through UnrealBloom. → *Check that a frame isn't black after every post-shader edit, and retry with `bloom=0` to isolate it.* → All shader work (engine.md, skyline-facades.md).
- **Screenshots time out while `setAnimationLoop` saturates SwiftShader.** → *Use a `?still=1&t=<sec>` mode that stops the loop after the ready frame. Avoid per-pixel IGN jitter without TAA, and use evenly spaced Gaussian taps.* → Headless capture (skyline.md).
- **Cycles renders back faces, but WebGL culls them, so a whole wall vanished only in WebGL.** → *Force normal directions explicitly and compare Cycles against WebGL on every iteration.* → Anything baked in Cycles and shown in three (environment.md).
- **Determinism.** → *Make state closed-form in τ = t − t0 (no integration), keep systems stateless (separation), and warm springs on `setTime`, so any `?t=` shot is exact.* → Directors, props, state machines (dance-record.md, animation.md).
- **Grazing-angle aliasing.** World-z-keyed noise or stripes turn into scanlines or venetian blinds. → *Fade each noise octave by pixel footprint (`1 − smoothstep(0.25, 0.8, pz·freq)`), and keep direction-space noise under about 1 cycle per 10 px.* → Water, ground, sky shaders (skyline-water.md).

### Look-dev / critics
- **Warm lighting reads as monochrome sepia.** A 2000 K pendant or the warm kitchen probe turns metals copper, and low-level orange under AgX reads brown. → *Apply a partial white balance before AgX, keep neutral whites (paint about 0.75 linear), add a cool base light, and use a neutral RoomEnvironment for lab shots.* → All look-dev (engine.md, environment.md, dance-record.md, skyline-water.md).
- **Critic prompts that worked.** → *Two blind personas, only the JPEGs plus a one-line brief, and a list of which elements are other units' placeholders. Ask for a forced 1–10 score (per axis), ranked flaws with location or frame plus a fix, and a word cap (350–900).* → Every track (environment.md, skyline-bridges.md, dance-mocap.md).
- **Critic noise is about ±0.5, and scores plateau around 4.5–5.** → *Fix the systemic issues that several critics agree on, not per-clip nits. Show the real secondary motion and props, or critics flag artefacts of the sheet. Once scores plateau, switch to a whole-view or live-page critic.* → Iteration loops (dance-mocap.md, animation.md, skyline-water.md).

## Final digest 2026-12-13 05:45 UTC (wrap-up phase)

### Integration / ownership
- **Tracks committed stale copies of files they don't own,** like director.js, rat.glb and the lightmaps. Each merge then silently reverted the owner (a T-posed v1 rat came back; lightmaps went 512/48 → 1024/128). → *Never `git add` another track's paths. The integrator merges owner-wins and checks every owned path with `git rev-parse HEAD:<path>` against `origin/claude/kitchen-<owner>:<path>`.* → Every merge.
- **Oversized collision hulls (a 2×2 m pot, a 1.73 m wok) made the rats herd together, gave "no free spot" warnings and broke the dance layout.** FX quads under a prop also inflated its bounds, so the pair-carry flanks ended up 2 m apart. → *Make colliders the visual AABB plus 2 mm. `props_check` fails any collider over 1.5× the visual, and director placement uses solid-mesh bounds only.* → Props, director (props.md, animation.md).
- **Position-only rest sockets left utensils floating or poking past counter edges.** → *Sockets carry a full pose, and the director applies position + quaternion, then turns the tool until both ends touch the surface.* → Tool rests.
- **Places authored at old surface heights floated after the kitchen changed** (the range top went flush at 0.92). → *Snap places to the real static geometry at runtime (a height grid rasterised from the meshes) rather than hard-coding y.* → Director (animation.md).

### Sloppiness gate (SPEC §23a)
- **`tools/web/check_scene.mjs` is the anti-sloppiness gate.** It flags director warnings, capsule overlap ("stacked") and a downward support raycast ("float" or "sunk"). → *Exempt rats mid-hop (`director.stateOf(id).airborne`) and tucked in (`inside`). An open container with no top face, like the tin stands, counts its bounding-box top as support. Allowlist only with a comment giving the cause.* → All tracks: run it before saying "final" (engine.md).

### Performance
- **The first guess at "what's expensive" was wrong.** Post-processing looked like 75% of the frame, but that number included the sky scene drawn as its background. → *Measure each area with `tools/profile_areas.mjs` (one `page.evaluate` per target, partial JSON written as it goes, so a timeout loses nothing).* On low the skyline was ~67% of the frame, mostly the `near` group; post was only ~0.4 s. Half-res skyline + no `near` + film look off on low → −62% (docs/perf/README.md).
- **A director-created clone per state bloated `obj_ice_bath` to 198 calls.** → *Share one clone across states.* → Director visuals.
- **A 16.6 s synchronous `createDance` froze the page at needle-drop.** → *Plan it in a Worker (`createDanceAsync`): 36 ms main-thread gap.* An offline bake was rejected because the layout varies across the cycle (dance.md).
- **rat_anims.glb 12.6 → 6.3 MB** with a lossless key resample at build time (`tools/blender/anim_resample.py`).

### Look
- **AgX pushes yellow towards tan** (the egg looked beige). → *Hue-selective vibrance centred near 44° (engine grade).*
- **Spec occlusion from lightmaps blackened stainless steel.** → *Bake metal-neutral irradiance and use `mix(occ, 1.0, metalnessFactor)`.* (environment.md)
- **Baked props must ship at their baked positions** (coat, kettle, sill planters), or their shadows are left behind.

### Budget (SPEC §23c)
- **Critic loops plateau around 5/10 and burn budget.** → *When wrapping up: no new sessions, at most one final check per track, then push, update contracts and agent-notes, say "final", and the orchestrator archives the session.*

### Open items for a next phase
- Wok egg reads as dumplings and looks peach; untried idea: many small torn curds.
- The draw-call atlas/join (kitchen 46 → ~12; low tier ~330 calls against a ≤250 target) needs a re-bake (contracts/environment.md).
- Dance formations only have ~3 rats each, the audio offset is unmeasured (`tools/web/dance_music.html` tap calibration), and the dance exit is a fade, not a walk home.
- Real-GPU perf is unverified: `node tools/perf.mjs --gpu 1 --tiers high`.
- The film (docs/film/kitchen.mp4) predates environment release 3; `node tools/film.mjs` re-renders it in ~35 min.

## 2026-12-13: site layout change (user request)
- **The 3D diorama now lives at `/kitchen.html`.** `/` (`index.html` + `simple.css`) is the simple text homepage; per the user it must NOT link to the kitchen yet (unlisted while in progress). The kitchen keeps using absolute `/src`, `/assets` paths, so nothing else moved. Tools (shoot, film, perf, check_scene, dance tests, profile_areas) now default to `/kitchen.html?...`. Use that path in any new harness, not `/?...`.
