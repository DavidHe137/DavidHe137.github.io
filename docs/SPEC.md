# Brooklyn Kitchen Diorama: Production Spec

This is the contract every track builds against. If you need to change something here, say so in your hand-off report instead of silently diverging. The orchestrator owns this file.

## 1. The pitch

It's late evening in a lived-in Brooklyn apartment kitchen. Floor-to-ceiling steel-framed windows look across the East River at the Manhattan skyline, lit and glittering in blue hour. On the warm butcher-block counter a small brigade of rats is cooking dinner together, absorbed, competent, a little chaotic, and cooperating. The camera sits low, near rat eye level, like a feature-film still: shallow depth of field, warm interior against the cool city, and every surface reads as a real material.

The quality bar is a feature-animation still you can move around in, rendered live in the browser. Benchmarks: Pixar's *Ratatouille*, for rat appeal, fur and the vibe of rats cooking together (characters must be **original designs**, never copies of film characters), and the Afterlight WebGL demo, for live-render material density: real PBR texture sets, dense geometry, scattered debris and life, strong light shafts, and heavy but tasteful post-processing.

References are in `.refs/`, kept local and gitignored because they are copyrighted stills:
- `1–8`: rat appearance and the cooking-together vibe. Study proportions, the soft clumped fur, the big glossy eyes with a catchlight, pink hands, feet, nose and ears, the long pink tail, and acting with clear silhouettes.
- `9–10`: kitchens with a city window at blue hour, walnut and butcher block, warm pendants and downlights.
- `11`: homey clutter, such as a fridge full of magnets, framed prints and a runner rug. The kitchen must feel lived in, not like a showroom.


### Reference notes (for sessions without `.refs/`)
- **Rat 1 (hero, full body, pointing):** blue-grey fur that is dense and soft, with visible clumping and a slightly lighter, finer belly. The head is about 40% of body height. A long, tapered muzzle ends in a large salmon-pink bulb nose. Huge white sclera with brown irises, the upper lid cuts across the eye, and there is a strong catchlight. Big round ears, thin and pink inside, rim-lit. Two front teeth showing in a wide smile. Pink hands with long slender fingers and soft knuckles. Long pink feet that plant flat, heel down. Thin whiskers splay out about 1.5× the head width. The tail is pink, tapers to a point, and is slightly translucent.
- **Rat 2 (lying on a red gingham picnic cloth, by a cheese wedge and grapes):** warm late light, soft contact shadows and fur shading against the cloth. The materials sell scale: crumbs, glossy grapes, waxy cheese rind and a crusty baguette.
- **Rat 3 (chubby brown rat holding cheese):** pear-shaped, with a large belly. Fur is chestnut, darker on top. Small ears relative to the head. Fingers wrap around the object and sink into it. The tail rests along the ground.
- **Rat 4 (two rats, one dark grey with a long snout, one tan):** strong caricature contrast between the two, one long and droopy, the other round and peppy.
- **Rat 5 (flipping an omelette on a hot plate):** two-handed grip on a spatula, leaning back to counterweight. The hot plate glows orange. A warm wood countertop with real grain. Sharp, believable props (a coin key, eggshells, a striped plate).
- **Rat 6 (perched on a giant copper pot rim with parsley):** the scale contrast is the joke. Copper with a hammered, polished-but-used look. Cream tiled wall with thin grout.
- **Rat 7 (wide shot of a restaurant kitchen full of rats):** dozens of rats each doing a clear job. Brass rails, copper pans, checkered tile floor, a warm amber atmosphere and haze.
- **Rat 8 (rats carrying cheese wedges along a shelf):** teamwork carries, lifted overhead or hugged. Copper pans hang behind. Warm key light from the side with cool fill.
- **Kitchen 9:** blue-hour city through tall black-framed windows. Interior downlights. Walnut cabinets, white marble top, a pro range with brass knobs, an orange enamel kettle, reclaimed-oak floor.
- **Kitchen 10:** a double-height night window over a glittering skyline, dark butcher-block counters, warm under-cabinet light, plants spilling from the cabinet tops, a gooseneck faucet.
- **Kitchen 11:** homey and lived in. A fridge covered in magnets, photos and postcards. Framed graphic prints, black pendant lamps, open shelves with blue bowls, a striped runner rug, light oak.

## 2. Hard rules

1. **Live 3D in the browser.** No pre-rendered video. Pre-computed lighting such as lightmaps, AO and probes is encouraged.
2. **Units are metres. +Y is up and the camera looks toward −Z.** Everything is real-world scale.
3. **Nothing floats and nothing intersects.** Feet plant on surfaces, held props sit in the hand, contact shadows exist, and cuts happen where the blade meets food.
4. **No primitive-soup.** No visible faceting, no default-looking cylinders, no flat procedural noise textures. Every hero surface has bevels, wear, a roughness variation map and a normal map.
5. **Motion has weight.** Anticipation, follow-through, overlap, arcs and eased timing, with secondary motion on the tail, ears, whiskers and belly. Never a raw sine-wave bob on a whole body part.
6. **Content is data.** Papers, name and bio come from `content/*.json`. Adding a paper means adding one JSON entry plus an image, and nothing else.
7. **Every asset is reproducible from a script** in `tools/blender/` or `tools/` from downloaded sources. No hand-edited binary blobs without a script that made them.
8. **Licences.** Use only CC0 or CC-BY sources (Poly Haven, ambientCG and the like). Record every external asset in `docs/CREDITS.md`.

## 3. World layout (metres)

The origin is on the floor directly below the front edge of the counter, at its centre.

| Element | Placement |
|---|---|
| Floor | y = 0, wide-plank oak |
| Back wall | plane at z = −0.66, ceiling at y = 3.0 |
| Main counter | butcher-block top, top surface **y = 0.92**, x ∈ [−2.0, 2.0], z ∈ [−0.64, 0.0], 4 cm thick with a rounded front edge; walnut lower cabinets below |
| City window | in the back wall, x ∈ [−1.9, 0.15], sill y = 1.00, head y = 2.85. Black steel mullions in roughly 0.55 m bays with a horizontal transom near y = 2.1. Deep sill. Plants on the sill. |
| Gallery wall | x ∈ [0.25, 1.0] on the back wall above the counter (a brick pier between the window and the range). Posters sit on a walnut **picture ledge** at y ≈ 1.05 (prints propped and hung low, homey), in the visible band y ∈ [1.06, 1.42]. Higher wall space and the open shelf (y ≈ 1.72) are dressing, seen in the `wide` and `posters` bookmarks. The letterboard leans against the backsplash on the counter at x ≈ 0.6. Warm white plaster or painted brick, open walnut shelves, **framed paper posters** (§6) |
| Range | 4-burner gas range with brass knobs, built into the counter run at x ∈ [1.05, 1.8]. Cooktop surface y = 0.92. Burner centres at (1.23, −0.47), (1.62, −0.47), (1.23, −0.17), (1.62, −0.17). A slim, high hood (underside y ≥ 1.75) so it never fights the posters. Orange enamel kettle on a back burner. Hood above. |
| Fridge | stainless, at x ∈ [2.05, 2.95] (camera-right edge, partly in frame), covered in magnets and photos |
| Lighting fixtures | 2–3 black enamel pendants over the counter at y ≈ 1.9. Warm under-shelf strips. Recessed ceiling downlights. |
| Skyline | beyond the window. Manhattan across the East River from Brooklyn, about 400–2000 m away, built as geometry or impostor cards rather than a flat photo. Includes a suspension bridge, water reflections and lit windows. |

**Hero zone (where the rats live):** counter top x ∈ [−1.1, 1.5], z ∈ [−0.6, −0.05].

**Default camera:** position (0.3, 1.06, 0.66), target (0.3, 1.0, −0.35), vertical FOV 30°, focus around 0.85 m, f/2-ish shallow depth of field. The window and skyline fill the upper left as bokeh, and the gallery wall with posters sits upper right. The engine owns the final framing and may tune it.

## 4. Characters: the brigade

They are bipedal rats in a feature-animation style, **standing height 0.15–0.19 m**, with a tail as long as the body. They share one base mesh and rig, varied per character by proportion sliders, fur colour and accessories.

Style rules: a big head with a long tapered muzzle and a pink bulb nose. Large expressive eyes, with sclera visible when they look sideways, a glossy cornea and a catchlight. Thin, near-translucent pink ears that glow when backlit. Pink four-fingered hands and long pink feet. A soft round belly. Fur that reads as soft clumps, darker on the back, lighter on the belly, and short on the hands, nose and ears. Whiskers.

| id | Look | Station and action |
|---|---|---|
| `chef` | slim, blue-grey, tiny linen neckerchief | stands on an upturned wooden crate at the front-left burner, stirring a copper pot with a wooden spoon held in both hands; leans over to sniff the steam |
| `chopper` | stocky, warm brown, red bandana | at the cutting board x ≈ −0.35, chopping a zucchini with a chef's knife held two-handed; slices fall and accumulate |
| `porter_a`, `porter_b` | one charcoal and lean, one sandy and chubby | carry a cheese wedge (or a tomato) together along the back of the counter from the pantry jars to the board, with a stumble-and-recover beat |
| `herb` | light grey, young, small | on the window sill by the potted basil, plucking leaves and tossing them down to the counter |
| `reader` | older, dark brown, round wire glasses | sits on a matchbox near the gallery wall reading a recipe card and pointing, as if directing the others |

Rig requirements: a spine chain of 4 or more bones, neck, head, jaw, ears (2 bones each), tail (12 or more bones), arms with hands and 4 two-bone fingers, legs with **plantigrade** feet (rats walk on the whole sole, heel down) and toes, whisker roots, eyelids and eyes. Shape keys for blink, smile, mouth open, brow up/down/angry and sniff. Glb exports carry named actions.

## 5. Asset contracts

- **Pipeline:** `tools/blender/*.py`, run as `blender -b -P script.py -- --out ...`, writes to `assets/build/` (raw, gitignored). Then `node tools/optimize.mjs` (gltf-transform: dedup, weld, meshopt, WebP textures, resize) writes to `assets/models/*.glb` (committed).
- **Downloaded sources** go in `assets/src/` (gitignored). `python3 tools/fetch_assets.py` re-downloads them from a manifest.
- **Budgets (desktop high tier):** total download at most 60 MB, with the first meaningful frame by about 15 MB. Triangles up to about 4M. Draw calls up to about 600. Textures up to 2K, or 4K only for hero surfaces.
- **Node naming:** a glb's root node is named after the file. Interactive or attach points are empties named `socket_<name>` (for example `socket_hand_R`, `socket_crate_top`, `socket_board_center`, `socket_poster_<n>`).
- **Materials:** glTF PBR metallic-roughness with standard extensions (`KHR_materials_transmission`, `_clearcoat`, `_sheen`, `_emissive_strength`, `_ior`, `_volume`). Anything custom, like fur, is applied in the engine by material name prefix: `FUR_*`, `EYE_*`, `SKIN_*`, `GLASS_*`, `LIQUID_*`.
- **Lightmaps:** static environment meshes carry a second UV set (`UV1`). Baked lightmaps go in `assets/textures/lightmaps/`.

**Files:**

| File | Owner track |
|---|---|
| `assets/models/kitchen.glb` | environment |
| `assets/models/skyline.glb` | skyline |
| `assets/models/props.glb` (one glb with named nodes per prop) | props |
| `assets/models/rat.glb` (base mesh, rig, shape keys, materials; no animation) | character |
| `assets/models/rat_anims.glb` (actions only, same skeleton) | animation |

## 6. Posters (the only interactive feature)

- Generated at runtime from `content/papers.json`. Each paper becomes a framed print on the gallery wall: image, title, authors with "me" in bold, venue, and links.
- Layout is automatic. The environment exports up to 6 `socket_poster_<n>` empties, sized around 0.28–0.45 m and arranged salon-style. The engine fills sockets in order, and extra papers overflow onto the fridge as magnet-held prints.
- On hover the frame lifts slightly and the cursor changes. On click the camera dollies to the poster, an HTML overlay shows the title and real link buttons, and Esc or clicking outside returns.
- The name and bio appear in-world, on a felt letterboard on the gallery-wall shelf that reads "DAVID HE", and also in a visually hidden HTML block for SEO and accessibility.

## 7. Engine (browser runtime)

- No build step. ES modules plus an import map; three.js r187 from jsDelivr. The site is static on GitHub Pages.
- Layout: `index.html`, `src/main.js`, `src/engine/*` (renderer, post, assets, quality, time), `src/world/*` (kitchen, skyline, posters, props), `src/characters/*` (rat, fur, rig helpers, director), `src/ui/*`.
- **Fur:** shell fur. The skinned body is duplicated into N shells inside one geometry, with a shell-index attribute. The vertex shader extrudes along the skinned normal, scaled by a length map with gravity and comb. The fragment shader alpha-tests a strand mask with root AO and a tip lighten. Use 24–40 shells on the high tier and 8–12 on low, plus a base skin layer underneath.
- **Post:** TAA or SMAA, GTAO, bloom, depth of field, filmic or AgX tone map, colour grade (LUT), grain and vignette. Tiers are `high`, `medium` and `low`, chosen automatically with `?quality=` as an override.
- **Determinism hooks for screenshots:** `?t=<seconds>` freezes the clock at that time, `?cam=<bookmark>` sets the camera (`default`, `wide`, `chef`, `chopper`, `porters`, `herb`, `reader`, `posters`, `window`), and `?debug=1` adds stats. Set `window.__ready = true` once all assets are loaded and two frames have rendered.
- `tools/web/viewer.html?model=/assets/models/x.glb&anim=<name>&t=1.2&cam=front|side|back|three-quarter|close` is the isolated asset viewer. Asset tracks use it to check their work in the real renderer.

## 8. Verification

- `node tools/shoot.mjs <url-path> <out.png> [--w 1600 --h 1000 --wait 4000]` serves the repo and takes a deterministic screenshot. It uses SwiftShader, which is slow but faithful.
- Every track produces screenshots in `.shots/<track>/` and judges them against `.refs/` and this spec before handing off.
- Blind critics see only screenshots, references and §1–§4. They never see the builder's reasoning.

## 9. Rig contract (shared by character and animation, so both can start at once)

Bone names follow Blender `.L`/`.R` conventions. The rest pose is a T-pose standing on y = 0 and facing +Z, with standing height about 0.17 m for the `chef` proportions.

```
root
└ hips
  ├ spine_01 ─ spine_02 ─ chest ─ neck ─ head
  │   head ├ jaw   ├ nose   ├ eye.L/.R   ├ lid_upper.L/.R   ├ lid_lower.L/.R
  │        ├ ear_01.L/.R ─ ear_02.L/.R   ├ whiskers.L/.R    ├ brow.L/.R
  │   chest ├ shoulder.L ─ upper_arm.L ─ forearm.L ─ hand.L ─ { finger_1..4_01.L ─ finger_1..4_02.L, prop.L }
  │         └ (mirror .R)
  ├ thigh.L ─ shin.L ─ foot.L ─ toe.L        (mirror .R)
  └ tail_01 ─ tail_02 ─ … ─ tail_14
```

- `prop.L` and `prop.R` are grip bones in the palm. Held props parent to them, with the grip point at the prop's origin.
- Shape keys are named `blink_L`, `blink_R`, `smile`, `mouth_open`, `brow_up`, `brow_down`, `brow_angry`, `sniff` and `cheek_puff`.
- Variants (`chef`, `chopper`, `porter_a`, `porter_b`, `herb`, `reader`) share the skeleton. Proportions come from rest-pose bone scales or per-variant meshes, so the same clips drive all of them.
- The clips in `rat_anims.glb` are named `idle`, `idle_breathe`, `walk`, `carry_walk`, `carry_stumble`, `stir`, `chop`, `sniff`, `pluck_toss`, `read_point`, `taste` and `look_around`. All loop seamlessly, except `carry_stumble`, which returns to the `carry_walk` pose. Clips carry no root motion. The director moves `root`.

## 10. Tracks and file ownership

Each track works on its own branch, cut from `claude/awesome-galileo-81b9aw`, and only writes the paths it owns. Shared files (`docs/SPEC.md`, `content/*`) belong to the orchestrator; `index.html` belongs to the engine track. Propose changes to them in your report or a message. **Each track may append rows to `docs/CREDITS.md`.**

| Track | Branch | Owns |
|---|---|---|
| character | `claude/kitchen-character` | `tools/blender/rat_*.py`, `assets/models/rat.glb`, `assets/textures/rat/`, `src/characters/rat.js` (variants and material setup), `src/characters/fur.js` (shell-fur shader) |
| animation | `claude/kitchen-animation` | `tools/blender/anim_*.py`, `assets/models/rat_anims.glb`, `src/characters/rig.js` (foot IK, look-at, tail, ear and whisker dynamics, breathing, blinks), `src/characters/director.js` (choreography, prop attach and detach, slice spawning) |
| environment | `claude/kitchen-environment` | `tools/blender/kitchen_*.py`, `tools/blender/bake_*.py`, `tools/fetch_assets.py`, `assets/models/kitchen.glb`, `assets/textures/kitchen/`, `assets/textures/lightmaps/`, `assets/hdri/` |
| skyline | `claude/kitchen-skyline` | `tools/blender/skyline_*.py`, `assets/models/skyline.glb`, `assets/textures/skyline/`, `src/world/skyline.js` (city shaders: window flicker, water, traffic, aircraft lights) |
| props | `claude/kitchen-props` | `tools/blender/props_*.py`, `assets/models/props.glb`, `assets/textures/props/`, `src/world/props.js` (steam, flame, liquid shaders) |
| engine | `claude/kitchen-engine` | `index.html`, `src/main.js`, `src/engine/*`, `src/world/kitchen.js`, `src/world/posters.js`, `src/ui/*`, `tools/web/*`, `tools/optimize.mjs`, `stylesheet.css`; deletes `kitchen.js` at the end |

- **Placement:** static props export **already in world placement** (§3). Dynamic props export at the origin with the grip at the origin, as nodes named `dyn_<name>` (for example `dyn_knife`, `dyn_spoon`, `dyn_cheese`, `dyn_zucchini`, `dyn_slice`, `dyn_basil_leaf`, `dyn_recipe_card`). Rat stands are named `stand_<rat id>` (for example the crate and the matchbox), and each carries a `socket_stand_top` empty.
- **Integrating other tracks' work:** fetch other branches whenever you like (`git fetch origin claude/kitchen-<track>`) and check out their committed assets read-only. Never edit files owned by another track. Message the orchestrator instead.
- **Review shots:** commit a few JPEGs (about 1600 px wide, quality 85) to `docs/shots/<track>/` at each milestone. Blind critics review these.

## 11. Runtime module contract (binding, from the engine track)

- **Renderer:** `WebGLRenderer` (WebGL2) with the engine's own post chain. **No WebGPU, TSL or NodeMaterial.** Custom materials are GLSL, using MeshStandard or MeshPhysical with `onBeforeCompile`, or `ShaderMaterial`.
- **Time is deterministic.** Animate only from the `t` passed to `update(dt, t)`. Never read `performance.now()`, `Date` or a `Clock`. Use seeded randomness.
- **Every track module** (`src/characters/rat.js`, `fur.js`, `rig.js`, `director.js`, `src/world/props.js`, `skyline.js`, `kitchen.js`) exports:
  ```js
  export async function install(root, ctx) // -> optional { update(dt, t), dispose() }
  // ctx = { THREE, scene, renderer, camera, gltf, quality: 'high'|'medium'|'low', t, mixer, clips, viewer: bool }
  ```
  `root` is the loaded glb scene. Hooks swap materials by name prefix (`FUR_`, `EYE_`, `SKIN_`, `GLASS_`, `LIQUID_`) and return per-frame updaters. `applyMaterials(root, ctx)` is accepted as an alias. Track-specific factories (such as `createRat` and `createDirector`) can exist alongside it.
- **The viewer is `tools/web/viewer.html`.** Pass `anims=/assets/models/rat_anims.glb` to merge clips, `hooks=rat,fur,rig,props,skyline,kitchen|none` (picked automatically from the model name), and `quality=`.
- **Optimise assets with `node tools/optimize.mjs [name | in.glb out.glb]`**, after running `cd tools && npm i` once. Flags: `--tex`, `--hero`, `--hero-match`, `--quality`, `--no-webp`, `--no-quantize`, `--simplify`. Empties, sockets, `dyn_*` and `stand_*` nodes, skins, morphs, animations and `UV1` all survive optimisation. The root node must be named after the file.

## 12. Rain and coziness (user direction, binding)

**It's raining.** The space must feel super cozy: warm, safe and dry inside, with a wet, glittering city outside.

- **The window glass is the hero surface.** Raindrops beading on it, slow rivulets running down in organic paths, with the drops refracting the city bokeh, plus a faint condensation fog near the bottom edge and corners. Owner: **skyline** track, in a new `src/world/rain.js` (GLSL, deterministic `t`). It is applied to the environment's window glazing mesh, whose material is named `GLASS_window`.
- **Interior reflection in the glass.** At night a window faintly mirrors the warm interior (the pendants and the counter). Owners: the environment track provides a planar or probe-based reflection setup, and the engine composites it.
- **Outside.** Wet streets and rooftops with specular streaks, a rain-roughened river surface, lower cloud and mist hiding the tops of the tallest towers, halos around lights, and rain streaks visible against lit areas in the near field. Owner: **skyline**.
- **Inside.** Warm pool lighting gets priority. Lighting design (environment) leans warmer and lower, with candlelight or a small table lamp allowed. Cozy, specific, lived-in dressing (props): a dish towel, a tea mug with steam, a candle, a damp umbrella and a rain jacket on a hook at the frame edge, and the soup steam catching the pendant light.
- **Audio is optional:** rain and simmer ambience, off by default behind a small toggle. Owner: engine.

## 13. Data first: place, sources and generators (binding)

### The place and moment
- **A 4th-floor apartment at 25 Washington St (NW corner, near Water St), DUMBO, Brooklyn.** The anchor was ray-tested by the skyline data unit; the window faces −Z at a bearing of 318°, and the river sits at y −16.14 at the 19:40 tide. It's a converted 1900s warehouse with exposed brick, timber beams and big steel windows. The window looks **north-west across the East River**. The Manhattan Bridge dominates the right of the view, and Lower Manhattan's towers and the Brooklyn Bridge sit to the left. The eye height is about 14 m above street level.
- **Wednesday 18 November, 19:40, steady light rain.** The sky has long been dark, with low cloud lit orange and grey from below by the city. Some tower tops are lost in the cloud.
- The skyline is built from **real data**: NYC Open Data building footprints with heights, or OpenStreetMap `building` plus `height`/`building:levels`, inside the window's view frustum, projected from the real camera geolocation. Building masses must match the data. Facades come from our generators, using material, era and height class. Skip any logos or signage trademarks. Keep landmark massing.

### Sourced fact files: `docs/facts/<track>.json`, written BEFORE modelling
Each fact is a record like `{ "item": "", "fact": "", "value": "", "unit": "", "source": "<URL or citation>", "confidence": "high|medium|low" }`. Examples:
- kitchen and appliance standards: counter 36 in (0.914 m), cabinet modules, range and hood dimensions, pendant heights
- produce and object sizes: zucchini diameter, cheese wedge size, copper stockpot capacity and dimensions
- *Rattus norvegicus* anatomy: skeleton proportions, plantigrade gait, tail-to-body ratio, whisker length, fur structure (guard hairs and underfur), ear translucency
- NYC rain-night photometry: sodium versus LED streetlight colour, how wet asphalt reads
- for the skyline: which buildings are visible, with heights, and the bridge's tower height and cable geometry

Stylisation (the bigger head and eyes on the rats) is a deliberate departure, recorded in the fact file as such. Critics check work against the facts.

### Generators and the scene manifest
- **Geometry is always ours.** Every model comes from **reusable, parameterised generators** in `tools/blender/gen_*.py` (cabinet run, drawer, shaker door, shelf, steel window bay, jar, bottle, book, building facade, water tower, rooftop clutter and so on). One-off sculpting is reserved for hero organic shapes: rats, food and the hero cloth.
- **Surfaces** can use scanned CC0 PBR texture sets (Poly Haven, ambientCG), credited. Downloaded *meshes* are allowed only as a temporary stand-in, never in the final scene.
- **`content/scene/<track>.json`** (`kitchen.json`, `props.json`, `skyline.json`; one file per track to avoid merge conflicts) is the placement manifest: every placed object with its generator or prop id, transform and parameters, so the scene traces back to data and can be rearranged by editing JSON. Each track owns its own file.

### Video deliverable
- `node tools/film.mjs` renders a deterministic 10 s camera move at 24 fps, frame by frame through `?t=` and `?cam=film`, then encodes it to `docs/film/kitchen.mp4` with ffmpeg. The move starts on the rain-streaked window and the bridge, racks focus, and dollies down to the counter as the brigade cooks. Owner: engine.

## 14. Layout revision, 22:59 (binding; supersedes §3 where they differ)
- The window, gallery wall and range moved (see the §3 table) to fix the poster/range overlap the engine reported. The default framing now spans the right half of the window, the gallery pier with posters, and the chef's pot at the front-left burner (1.23, −0.17) at the right of frame. The engine owns the final framing.
- **Sockets:** `socket_poster_0..5` (0-based). Local +Z points out of the wall, and the empty's x/y scale (or `extras.w`/`extras.h`) is the poster's outer size in metres. Also `socket_fridge_overflow_0..3` and `socket_letterboard` (bottom-centre of the board, +Z facing out). The engine accepts either 0- or 1-based numbering.
- **Lightmaps** (from the engine contract): TEXCOORD_1, with mesh or material `extras.lightmap` naming the file in `assets/textures/lightmaps/`, plus optional `lightmapIntensity` and `lightmapEncoding: "hdr"|"sqrt"|"srgb"` ("sqrt" means 8-bit WebP storing sqrt(E/2)). **Bake indirect lighting plus AO only.** Direct light comes from real-time lights, so the rats and props cast matching shadows.
- **Lights** are exported as KHR_lights_punctual: `light_pendant_*`, `light_down_*`, `light_strip_*` and `light_window`. The interior probe is `/assets/hdri/kitchen_probe.hdr`.
- **The skyline renders in a separate far scene** (near 5 m, far 9000 m, depth cleared before the interior). `skyline.js` adds objects to `ctx.scene` (the far scene), in HDR colour with no tone mapping, since the engine applies AgX.

## 15. Layout settlement, 23:01 (binding; reconciles §14 with the environment blockout @ 19ba31d)
At rat-eye framing the back wall only shows about y ∈ [0.93, 1.35] at x ∈ [−0.5, 0.7]. So the **content comes down to the camera**, and the camera does not go up.
- **Accepted from the environment blockout:** the 0.30 m brick back wall, window glass at z = −0.87, the walnut sill top at y = 1.00, the sink and faucet at the far left, the fridge, the room shell, the beams, the open walnut shelf at y = 1.72, and the tile backsplash.
- **Pendants:** x = −0.55 and 0.55 at z = −0.30, rim y = 1.88. One sits over the board and window, the other over the poster pier.
- **The range and hood MOVE** to x ∈ [1.05, 1.8] (§14). The hood box must not overlap x < 1.0. Burner sockets follow (grate top y = 0.955; pots sit at 0.955).
- **Posters:** `socket_poster_0..3` are the primary row on the picture ledge across the pier x ∈ [0.25, 1.0]. Centres are around y 1.20–1.28, outer heights 0.22–0.34 m, propped or overlapping slightly with small depth offsets, leaning back about 5°. `socket_poster_4..5` are a second tier at y ≈ 1.5–1.65 (visible in `posters`/`wide`). More papers overflow to the fridge.
- **The letterboard** leans on the counter against the backsplash at x ≈ 0.62 (`socket_letterboard` ≈ (0.62, 0.92, −0.60), leaning back 8°). It is not on the shelf.
- **Default camera:** the engine may raise the target slightly, to about y 1.08, so the ledge row and the counter are both in frame.

## 16. Prop conventions and sizes (binding, 23:07)
- **The `dyn_*` grip frame is the props track's convention, already exported.** The origin is the primary right-hand grip. **+Z** runs along the long axis toward the working end (the spoon bowl or knife tip). **+Y** is the tool's top (the knife spine, or the spoon's concave face). `socket_hand_L` marks the second hand. The animation track applies a constant correction on `prop.R` if its clips were authored differently.
- **Sizes come from `docs/facts/props.json`** (real-world scale), not from the animation track's assumptions. Animation and director code **read sockets and sizes from props.glb at runtime** (`socket_pot_stir`, `socket_pot_rim`, `socket_board_center` and so on), and runtime IK lands hands on the actual geometry.
- **The chef's stand height is derived:** the crate's top equals the pot-rim height minus the chef's chest height (about 0.085 m below the rim), so the rim sits at chest height. The props track sizes `stand_chef` from the real pot it builds.

## 17. The brigade is 24 rats (user direction, binding; extends §4)
The user wants **at least 20 rats**. The feeling to aim for is reference 7 (the kitchen alive with rats, every one with a clear job) brought into a home kitchen.

**Roster (24).** The 6 hero rats from §4, plus:

| id | Job and location |
|---|---|
| `brigade_1..3` | a bucket brigade passing cherry tomatoes hand to hand from the fruit bowl to the board |
| `rope_1..2` | on the open shelf (y 1.72), lowering a spice jar to the counter on kitchen twine, hand over hand |
| `washer` | at the sink, standing on a sponge, scrubbing a spoon in suds |
| `dryer` | beside the washer, drying with a tea towel corner |
| `seasoner` | on the range's back ledge, tossing pinches from a salt cellar into the pot |
| `peeler` | peeling a garlic clove by the board |
| `grater` | grating cheese on a box grater, with shavings piling up |
| `roller_1..2` | pushing a yellow onion across the counter together |
| `lookout` | on the window sill, nose to the rainy glass, watching the city (cozy) |
| `napper` | curled up asleep in a folded dish towel, breathing (cozy) |
| `sweeper` | sweeping crumbs with a pastry brush |
| `pantry` | on top of the pantry jars, passing pasta down to the porters |
| `plater` | arranging the finished dish's vegetable spiral on a plate |
| `taster` | at the chef's side, holding a bowl and waiting to taste |

**Composition.** The **default view must show at least 16 rats**, with the posters readable and the rainy window visible. The engine may move the default to a slightly elevated three-quarter "diorama" framing (around eye height 1.3–1.4 m, looking down onto the counter run), keeping rat-eye close-ups as bookmarks. The new default supersedes §3's default camera. Rats spread across the sink, board, window sill, pier, range, shelf and pantry.

**Variation (character).** A parametric variation system replaces 6 fixed variants: proportion sliders (head, belly, limb length, ear size, snout), a fur palette (grey-blue, brown, charcoal, sandy, cream, agouti, piebald), age (young or old), and accessories (bandanas, neckerchiefs, glasses, aprons, a thimble hat, a bottle-cap hat, a twine belt). All 24 are unique, seeded by id, and share one skeleton.

**Performance (engine plus character).** LODs per rat are mandatory:
- **hero:** the full mesh and 24–40 shells, for the nearest 4–6 rats
- **mid:** about 15k triangles and 8–12 shells
- **far:** about 5k triangles plus fur cards or shells 4, and optionally vertex-animation-texture instancing for background rats

Screen-size-driven selection. The animation solver budget is per tier. Rat counts by tier: **high 24, medium 16, low 10**, with the most visible rats kept first.

**Behaviour (animation).** The goal-driven director scales to N rats. Jobs are goals at stations, and rats cooperate: hand-offs between the brigade, the pantry and the porters, the rope team's coordinated hauling, and the taster and chef exchange. They glance at each other, react to stumbles, and the napper wakes up if poked.

## 18. The dish: tomato and egg over noodles, with object permanence (user direction, binding; supersedes the §4 and §17 jobs)

### Rule 0: object permanence
**Nothing appears from nowhere and nothing vanishes.** Every ingredient, tool and scrap has a continuous existence and a visible path.
- Ingredients come **from storage** (the fridge, the fruit bowl, the pantry jars or the shelf) and are carried in.
- Food changes state **visibly and progressively**. A whole tomato is scored with an X, blanched, shocked in ice, peeled and cut into wedges. Each state has its own mesh or blend shape, and the transitions happen at the moment of the action.
- Waste goes somewhere: shells and peels land in a **compost bowl**, which fills up. Water goes down the sink. Steam rises and dissipates.
- Liquid levels change: beaten egg in its bowl, water in the pot, oil in the wok.
- **The loop closes in-world.** Prep, cook, plate, **eat together** (the brigade gathers around the bowls, which is cozy), wash and dry the dishes, empty the compost into the bin, restock from the fridge and pantry, and start again. One cycle runs about 10–12 minutes. There is no reset, cut or teleport.
- **Determinism:** the recipe runs as a state machine over the cycle, with checkpoint snapshots, so `?t=` jumps straight to any moment.

### The recipe (as the reader rat's recipe card reads)
1. Fill the copper pot with water at the sink tap (two rats tip the faucet lever) and bring it to a boil on the back-right burner.
2. **Eggs:** fetch the egg carton from the fridge. Two rats pull the door open together, with the fridge light spilling out. Crack 4 eggs into a bowl (shells to compost). Beat with chopsticks and a pinch of salt.
3. **Tomatoes:** from the fruit bowl. Score an X on the bottom with a paring knife. Lower them into the boiling pot on a spider strainer for 30 s, then into an ice bath. Peel (skins to compost), core, and cut into wedges on the board.
4. **Green onions:** rinse at the sink, slice on the small board, and keep the whites and greens in separate little dishes.
5. **Noodles:** carry the dried bundle from the pantry jar and drop it in the same boiling pot (the blanching water gets reused). Stir with long chopsticks. Two rats tip the heavy pot into a colander in the sink, with a big steam burst. Portion into bowls.
6. **Wok** on the front-left burner: oil. Scramble the eggs until just set and slide them onto a plate. Sizzle the scallion whites, add the tomato wedges and cook down until saucy, with a pinch of sugar from the jar the rope team lowered from the shelf plus salt. Return the eggs and fold them in. The taster tastes and the chef adjusts.
7. **Plate:** ladle over the noodles and garnish with the greens.
8. **Eat:** the brigade gathers around the bowls, and the napper wakes up for this. Then the dishes go to the sink to be washed and dried, the sweeper sweeps scraps into the compost bowl, the compost is emptied into the bin, and the porters restock eggs and tomatoes from the fridge and fruit bowl.

### Roster (25)
| id | Role |
|---|---|
| `reader` | head chef. On the matchbox with the recipe card, directing and pointing at each step. |
| `chef` | the wok |
| `taster` | the chef's assistant with the tasting spoon and bowl |
| `seasoner` | salt cellar and sugar pinches |
| `cracker_1..2` | crack the eggs |
| `whisker` | beats the eggs with chopsticks |
| `scorer` | scores the X on the tomatoes |
| `blancher` | the spider strainer: tomatoes into the pot, then into the ice bath |
| `peeler_1..2` | peel the tomatoes |
| `chopper` | cuts the tomato wedges |
| `scallion_wash` | rinses the green onions at the sink |
| `scallion_cut` | slices the green onions |
| `noodle_cook` | the noodles and the long chopsticks |
| `porter_a`, `porter_b` | fetch from the fridge, pantry and fruit bowl; co-tip the pot into the colander |
| `plater` | portions and garnishes |
| `washer`, `dryer` | the sink |
| `rope_1..2` | lower the sugar jar from the shelf and haul it back up |
| `lookout` | at the rainy window |
| `napper` | asleep in the dish towel; wakes for the meal |
| `sweeper` | sweeps scraps to the compost bowl |

**Superseded by this section:** the zucchini, cheese, basil-plucking and stew. The copper pot now boils water.

**New hero props:**
- the egg carton and eggs (whole, cracked and shell-halves states), the beaten-egg bowl, and chopsticks
- tomatoes (whole, scored, blanched, peeling with a curling skin, peeled, and wedges)
- the ice-bath bowl, a spider strainer and a paring knife
- a green-onion bunch with white and green slices, and the little dishes
- a dried noodle bundle and cooked noodles
- a colander
- a carbon-steel wok with scrambled egg and a saucy tomato-egg state
- serving bowls, a ladle, the compost bowl and the sugar jar

**Environment additions:** an openable fridge door (a hinged node with an interior light and shelves holding the egg carton) and a sink faucet lever the rats can actuate.

## 19. Record player and the dance break (user direction; next phase, built in parallel now)
- **The record player:** a small vintage portable turntable on the window sill at about (−0.55, 1.00, −0.75), facing +Z. It is clickable. Clicking it lifts the tonearm, drops the needle, spins the platter, and the song plays. Clicking again lifts the needle and the song stops.
- **The song** is Nujabes, "World's End Rhapsody". **The audio is never hosted in this repo** (it's copyrighted). It plays through a hidden YouTube IFrame player using the official upload (its id is still to be found; it should match the 341.1 s analysis). The dancing syncs to `player.getCurrentTime()` using the precomputed beat map `content/music/worlds_end_rhapsody.beats.json`: 123 BPM with a half-time groove, plus beats, downbeats, per-beat energy and section starts. That file is derived timing data only.
- **The dance break:** when the needle drops, every rat **safely drops what it's doing**, with object permanence. Knives and tools are set down, the chef turns the burner to low, and nothing is left floating. Then they dance on the beat grid: individual grooves, unison moves on downbeats or high-energy sections, call-and-response, a solo spotlight or two, and the napper wakes up and joins in. When the needle lifts, they shake it off and **resume exactly where they left off** in the recipe.
- **Dance sources:** licensed motion only, never ripped game assets (no Fortnite or other game emotes). Use CMU Graphics Lab mocap (free to use), the Bandai Namco Research motion dataset (CC BY-NC 4.0, credited), AIST++ (CC BY 4.0, credited), plus our own stylised rat dances authored in Blender. Retarget human mocap to the rat rig, then time-warp each move so its accents land on beats and downbeats.
- **Ownership:** a dedicated **dance** track (`claude/kitchen-dance`) owns `tools/blender/dance_*.py`, `tools/blender/music_*.py`, `assets/models/rat_dances.glb`, `assets/models/record_player.glb`, `src/characters/dance.js`, `src/world/music.js` and `content/music/`. The director exposes `enterDance(beatClock)` and `exitDance()` and owns the safe drop and resume of tasks.

## 20. Appeal pass: the rat redesign (cuteness first)

**User feedback on rat v0:** the face proportions are off, and the rats read as uncanny rather than cute. The design gets far more effort.

**References.** `.refs/rat_ref_*.png/webp` are stills of a well-known animated rat. A Remy fan model on Sketchfab exists, but we **do not download, trace, or use it**; it is a fan copy of a copyrighted character. All references are **appeal studies only**.

**Hard rule: our rats are original characters.** Never copy that character's exact face, colouring (the slate blue-grey with a pink nose as a set), costume, or any one silhouette. The test is **identification, not style**. Sharing the stylised-cute design language is the goal. A fail is only when a critic would *name* the design as that specific famous rat, rather than merely "Pixar-like".

### The appeal principles we extract (generic stylised-rodent design language)

**Head**
- Head ≈ 40–45% of standing height, counting from the top of the head to the chin and including the ears. The body is a soft pear or bean shape that is widest at the hips, the belly is round, and there is almost no neck.
- Cranium dominant: a big rounded forehead and back of the head. The muzzle is **short and soft**, about 0.35–0.45 × head length, tapering to a **large round nose ball** (about 0.18–0.22 × head width) that sits on the face rather than on a long snout. Avoid a realistic long rat snout. That is the biggest cause of the uncanny look.

**Eyes**
- **Large, set forward and close together** with binocular framing: the gap between the eyes is about 0.3–0.5 × eye width.
- Big white sclera visible around a large iris. The iris is warm amber, hazel or brown and varies per rat, and has a big pupil plus 1–2 catchlights.
- A soft, fur-covered upper lid carries the emotion. Eye spheres are about 0.30–0.35 × head width each, with real corneal bulge and refraction.
- Avoid: tiny black beady eyes, eyes on the sides of the head, a flat painted look, visible eye-socket geometry, and lid-less stares.

**Brows, mouth, cheeks and whiskers**
- Brows are expressive fur masses above the eyes and are the primary emotion driver. Add brow_up, brow_down, brow_sad, brow_angry shape keys.
- Mouth: a wide, soft smile line under the nose with puffy cheeks/whisker pads. The teeth are 2 small incisors, shown sparingly. The open-mouth smile shows a pink interior and tongue. No skull-like jaw.
- Whiskers are fine, few (about 6–8 per side) and slightly curved, and catch the light.

**Ears**
- Big, round, thin, translucent pink-skinned interior, using subsurface scattering with backlight glow.
- Set high and wide (attached behind the eyes, top-side of the head). Each ear is about 0.35–0.45 × head height.

**Hands and feet**
- Pink, slender, human-like expressive fingers (4 plus a thumb nub) for acting and gesture. They sit large on short arms.
- Feet are pink, long and plantigrade, with visible toes.

**Tail**
- Long, pink, slightly segmented and smooth. Thick at the base and very thin at the tip.

**Fur**
- Soft and clumpy, with a lighter belly/muzzle gradient and a few stray guard hairs.
- The silhouette is softened by fur but the shape stays readable.
- Fur is slightly longer on the cheeks, chest and back of the head, and short on the face so the eyes read clearly.

**Shapes**
- Every form is built from soft spheres and ellipsoids with S-curve contours.
- No sharp creases on the face, no realistic skull landmarks, no visible bone.

### Our own palette and variety
The roster in §18 has 25 rats, all original. Vary them across:
- **Coats:** warm brown agouti, cream/fawn, grey-brown, charcoal, hooded (white body with a dark head), ginger, silver-grey, spotted/patched
- **Accents:** a nose that ranges from pink to dusty rose, and iris colours
- **Shape:** per-rat head size, belly and ear size
- **Age:** a chubby elder with spectacles, a lanky teen, tiny young ones

Accessories come from the props and the role (aprons, a bandana, a paper hat, a pencil behind the ear). **No white toque on a slate-blue rat.**

### Process (character track)
1. **Design first, then 3D.** Work out proportions with 2D-style orthographic turnarounds, made as Blender grease pencil or SDF blockouts at 3–4 head-to-body ratio variants. Score them with blind critics on "cute / appealing / Pixar-grade stylised" *and* "not a clone of any famous character".
2. **Face rig and expressions** come before fur:
   - neutral, smile, big smile, surprised, worried, determined, sniff, blink, squint
   - lip-sync visemes A/E/O/M are optional
3. A **cuteness gate** before LOD work: 3 independent critic agents score **≥ 8/10 on appeal**, using an expression sheet plus a full-body turnaround under neutral studio light *and* in the kitchen lighting.
4. Keep the §9 rig/bone names stable so animation and dance aren't broken. If proportions change bone lengths, publish the new measurements (shoulder height, arm reach, eye height) to animation and props via the orchestrator.

### §19 amendments (approved after the dance lead's milestone 0)
- The official audio is YouTube `0XJFSTYryv4`, on the artist's channel, 5:42 long. It is recorded in `content/music/worlds_end_rhapsody.beats.json`.
- The dance track also owns `src/world/record_player.js`, which animates the turntable's states, and the intermediate files `assets/models/dance_parts/{mocap,moves}.glb`, which get merged into `rat_dances.glb`.
- `music.js` may read wall-clock time, passed in as `now` by the engine, to stay in sync with the audio. All animation still reads only the beat clock. Setting `?song=<t>` gives deterministic shots of the dance.

## 21. Design for change (applies to every track, binding)

The user's direction changes as the project evolves: the dish, the rat count, the vantage point, the rat design and the dance break have all shifted. Treat this as the normal state, and build so that a change is cheap and stays local to one place.

- **Data over code.** Anything the user might change goes in a config or data file (`content/**/*.json`, `content/scene/<track>.json`, `docs/facts/*.json`), not in constants buried in code. That covers counts, rosters, positions, colours, the recipe steps, timings, the camera, the song and the papers. A change should be a one-line data edit plus re-running a generator.
- **Generators, not hand edits.** Every asset is rebuilt from a script (`tools/blender/*.py`, `tools/*.mjs`) with parameters at the top. Never hand-edit a generated `.glb`. Nothing should be impossible to regenerate.
- **Resolve positions through the scene, never hard-code them.** Everything locates other tracks' objects through sockets, stands, named nodes and the module API (§11): `props.stands`, `socket_*`, `director.rats`, and so on. Hard-coded coordinates from another track's file are a bug, because they break silently the next time that layout moves.
- **Stable, versioned contracts.** Rig bone names, socket names, clip names, the module API and the beat-clock shape change only through the orchestrator. Add before you remove. Keep old names as aliases for one milestone.
- **Degrade gracefully.** Every module must run when its dependencies are missing or old. Use a stand-in plus a console warning, and never crash. The engine must render with any subset of tracks present.
- **Small, swappable modules.** One module per object or system. Keep the size of a feature's change proportional to the feature: adding a paper, a rat or a recipe step should touch one data file.
- **Write each contract down where it lives**: a short header in each module, plus `docs/contracts/<track>.md` listing what you expose (names, units, coordinates) and what you consume.

## 22. Knowledge capture (applies to every track, binding)

Future agents will pick up this work cold. Every session, sub-sessions included, writes down what it learned:
- **`docs/agent-notes/<track>[-<unit>].md`**: roadblocks and workarounds (Problem → Workaround → Where it applies), *plus* important learnings:
  - techniques that worked or failed, and why
  - tuned parameter values with the reasoning behind them
  - the gotchas of three.js, Blender and glTF
  - the critic prompts that produced useful feedback
  - performance numbers
- **`docs/contracts/<track>.md`**: the interface you expose and consume (§21).
- **Update these files as you go**, at least with every milestone commit, not at the end.
- **Pass §21 and §22 into every sub-session brief.**
- The orchestrator periodically merges the most broadly useful entries into `docs/AGENT_NOTES.md`.

## 20b. Rat design, revision 2: simple, chubby, bead-eyed (SUPERSEDES the §20 proportions)

**The user's direction (latest):** big expressive eyes and human-like proportions make the rats uncanny. Go simpler: **small black eyes, very simple shapes, a little chubby.** The references (`.refs/rat_simple_*`) are a real hooded rat, two low-poly stylised rats, and a chubby round mouse turnaround. All are generic animal designs. §20's originality rule still applies.

### Design language
- **Animal first, not a human in a rat suit.** Rats move **on all fours** and **rear up onto their haunches** to work, as real rats do when eating. No upright bipedal walking and no human-like hands.
- **Body:** a soft, chubby bean or teardrop, widest at the hips and rump. Body length on all fours is about 2× the shoulder height. There's almost no neck: the head flows into the body as a rounded cone. Chubbiness varies per rat, from plump to very round.
- **Head:** a rounded cone with a short, blunt, soft muzzle and a small pink nose. No visible teeth by default.
- **Eyes:** **small glossy black beads**, about 0.08–0.11 × head width, set at the front of the sides with a single tiny catchlight. **No sclera, iris, eyelids or brows.** A blink is a quick vertical squash of the bead. **Expression lives in body language**: ears, nose twitch, whiskers, tail, posture, head tilt, little hops.
- **Ears:** round, medium-large, thin, pink inside with a soft backlit glow, mobile (rig them).
- **Paws:** small and pink with simple toes. Rats hold things **with both front paws together**, like a real rat holding food. The feet are plantigrade.
- **Tail:** long, pink and tapered, with a subtle segmenting. It's expressive.
- **Whiskers:** a few fine whiskers, subtle.

### Look (explore, then pick by critic and show the user)
Prototype **3 shading looks** on the same shape:
- **(a)** smooth soft-matte stylised, with a subtle fuzz at the silhouette and rim
- **(b)** short, soft shell fur, much shorter and cleaner than v0.5
- **(c)** faceted low-poly with gentle flat shading

Render each as a turnaround plus 3 poses (walking on all fours, reared up holding something with both paws, curled napping), in studio and kitchen light. Use a blind critic with the rubric "cute, simple, appealing, not uncanny", then send the sheet to the orchestrator for the user. Simpler shading is also a big perf win for the weak-hardware tiers in `NEXT_PHASE.md`.

### Coats (original, varied)
Use real fancy-rat patterns:
- **hooded:** a dark head and shoulders with a stripe down the back, on a white body
- **berkshire:** dark on top with a white belly
- solid grey, agouti brown, cream/fawn, black, silver, and patched or spotted

Each rat gets a size and chubbiness variant. Accessories are minimal and optional: a tiny bandana or a paper hat at most.

### Consequences for other tracks
- **Character:** new base mesh and rig. Keep the §9 bone names where they still make sense; add quadruped locomotion bones and IK targets (front paws, hind feet), ear bones and a tail chain. Drop the facial shape keys except blink, nose_twitch, ear_* and mouth_open (small). Publish measurements in `docs/contracts/character.md`:
  - shoulder and back height on all fours
  - height when reared
  - paw reach when reared
  - body length
  - eye height
- **Animation:** walking, trotting and scurrying on all fours; rearing up to work. Tasks are done **cooperatively** where a tool is big relative to the rat, which is the "rats working together" vibe:
  - two rats rock the knife
  - a team of rats on the spoon or chopsticks
  - rats pushing the egg
  - a rat riding the faucet lever

  A single rat handles small items.
- **Props:** keep the real-world kitchen scale (§16). Tools stay real-sized; the rats adapt cooperatively. Add grip sockets for multiple rats on large tools (e.g. `socket_grip_0..3` on the knife, spoon and chopsticks).
- **Dance:** favour authored rat moves: hops, bounce-in-place, reared paw-waves and paw-rolls, tail swish and twirl, spins, butt wiggles, ear flops, a conga on all fours, a chain of rats rearing in sequence. Use human mocap only where it maps onto reared upper-body grooves. Licensing rules are unchanged.
- **Engine:** shell fur and TAA matter less with looks (a) and (c). Keep the LOD tiers.

### §20b decision (user, 2026-12-13 ~01:00 UTC)
- **Look: faceted low-poly (c)** is the default (`createRat(id, {look:'lowpoly'})`). Matte and fur stay available as switches, but polish effort goes to low-poly.
- **Less chubby:** slim the base by about 15–20%. Most rats are "softly plump" and only 2–3 are truly chubby. Even those keep a rat silhouette.
- **Low-poly art direction:**
  - clean, deliberate facets on gently flat-shaded planes, so the forms still read as soft and round
  - coat patterns follow the facet edges crisply rather than as blurry gradients
  - bead eyes stay smooth and glossy, the only non-faceted part along with the nose tip, to catch light
  - whiskers are thin and minimal
  - the facet density is consistent across the rats
- **Consistency:** consider a matching low-poly treatment for the food and props hero items only if it suits them. The kitchen itself stays as is unless the user asks.

## 23. Priorities (user, 2026-12-13 ~01:05 UTC)
**The scene is the product. The skyline is background.** Spend effort in this order:
1. **The rats:** low-poly (§20b), appeal, the 25-rat crew visible and working.
2. **Coherent cooking (§18):** believable food and object permanence, cooperative tool use.
3. **The kitchen and props** in the default view, plus the posters.
4. **Engine:** framing, perf on weak hardware, interaction (posters, record player).
5. **The dance break (§19).**
6. **Skyline:** frozen after its final grade and perf pass; integration bug fixes only.

### 23a. Polish over photorealism (user, 2026-12-13 ~02:10 UTC)
> "photorealism isn't the most important thing if that's adding to the overhead … Important things are getting the overall thing right, the cuteness, and not having the rats do anything stupid or have things clip around or look sloppy."

- **Photorealism is not a goal in itself.** Drop or simplify any realism detail (micro-geometry, texture resolution, extra post passes, physically exact glass/SSS, hidden interiors) that costs load time or frame time and does not visibly help the overall read or the cuteness. Stylised is fine; consistent is required.
- **The bar is "no sloppiness":** no clipping or interpenetration (rats through props, props through counters, paws through handles), no floating or sunk objects, no rats stacked on each other or walking through obstacles, no popping, no rats doing nonsensical things (idling inside a pot, carrying nothing, looping one action forever, facing away from their task). Every track adds an automated check for its share (collision-proxy vs. visual overlap, contact/penetration tests on clips, director "no free spot"/missing-rat warnings must be zero) and treats a failure as a bug, ahead of new detail.
- **Critics:** score "sloppiness" (clipping, floating, nonsense behaviour) as a hard gate: any visible instance caps the score at 5 regardless of beauty.

### 23c. Budget: wrap-up phase (user, 2026-12-13 ~03:40 UTC)
The user is at ~50% of their weekly spend and wants to wrap up by ~75%, leaving room to tidy up. From now on:
- **No new sub-sessions. No more open-ended critic loops.** At most one final critic check per deliverable.
- **Archive finished sub-sessions now.** Leads keep at most one helper, and only for a listed must-fix.
- **Work only the must-fix list** (§23a sloppiness, the rats doing sensible things, the user-approved cuts in §23b, integration bugs). Anything else goes to `docs/agent-notes/<track>.md` as a "next time" item.
- **Final hand-off:** each lead pushes its branch, updates `docs/contracts/<track>.md` and `docs/agent-notes/<track>.md`, tells the orchestrator "final", and goes idle.
- **The orchestrator keeps the last stretch for tidy-up:** the final merge, a deploy check, and docs.

### 23b. Cost cuts chosen by the user (2026-12-13 ~03:00 UTC, from docs/perf/README.md)
- **Skyline:** render the skyScene at about half resolution behind the window, and remove the `near` group (park trees and lamps under the window). It stays live 3D. The skyline track is archived, so engine PERF owns this change, including edits to src/world/skyline.js and the skyline generator; skyline.glb shrinks accordingly.
- **May be dropped** if they cost more than they add: the film-look effects (chromatic aberration, grain, sharpen); fridge interior detail (keep a simple lit interior); the pendant light shafts and haze (volumetrics), which come off on medium as well as low.
- **Keep:** the mocap dance grooves.



## 24. Phase 2 (user, 2026-12-14): cooks only, plan better, no sloppiness, explorable camera (SUPERSEDES §17's ">= 20 rats")

The user's words: "Cut to only rats that cook, and just do a better job of planning things out + checking for stupid things like the clipping objects, glitchy background. Also I cannot pan around to interact with scene. Fix all of these things."

**24a. Cooks only.**
- The roster keeps only rats that handle food, cookware or plating in the recipe (tomato-and-egg over noodles).
- Cut the household and ambient roles: washer, dryer, napper, reader, sweeper, lookout. Also cut rope rats unless the rope run delivers an ingredient the dish needs.
- Expect about 12–16 rats. Fewer rats is also the biggest per-frame CPU saving (docs/perf/ARCHITECTURE.md).

**24b. Plan it like a kitchen brigade.**
- Measured on 2f25861 (docs/perf/idle_schedule_2f25861.json): 17–22 of 25 rats were idle at any moment. The average rat was idle about 60% of the cycle, mostly in the static `fours_idle` pose.
- Target: every on-screen rat is visibly engaged at all times.
- That means:
  - parallel prep tracks (mise en place) instead of one serial chain;
  - each rat's job spread across the cycle;
  - helpers handing things over.
- A gap longer than ~6 s must be filled with something legible: watching the active station with head and eyes, rearing up to look, sniffing the pot, fetching or tidying the next ingredient, tasting.
- No idle stretch over ~20 s in `fours_idle` / `idle`.
- Budget: cycle ≤ 720 s, dance break included.

**24c. Zero sloppiness, checked by tools (strengthens §23a).**
- An automated audit over the full cycle (every ≤ 2 s, at least 2 cameras) must report zero for:
  - rat↔prop and prop↔prop interpenetration (mesh-level, BVH);
  - held objects intersecting the rat holding them or the surfaces they pass;
  - floating or sunk rats and resting objects;
  - stacked rats;
  - rats or objects outside the set;
  - render glitches: NaN or black blocks, flicker (frame-to-frame outliers in the window/background region), z-fighting.
- The audit also writes contact sheets so a critic can catch "stupid" things the metrics miss.
- A track is not "final" until the audit is clean on the merged integration branch.

**24d. Background must be stable.**
- The user sees glitches and black flashes in the window and city background on a real GPU.
- Reproduce what you can (SwiftShader), audit every shader on the glass/sky path for NaN, Inf and precision hazards, and make the background temporally stable (TAA on glass, sky cache, rain).
- Prefer simple and robust over fancy.

**24e. Explorable camera.**
- The user can look around:
  - drag to orbit, right-drag or two-finger to pan, wheel or pinch to zoom;
  - inertia, with limits that keep the camera inside the room and never show unbuilt geometry;
  - double-click or a "home" button to go back.
- Clicks on posters and the record player still work; a drag must not count as a click. Bookmarks stay for `?cam=` and the film tool.
- Mobile touch works.

**24f. Performance.**
- No regressions; measure with `tools/profile_areas.mjs` and a CPU profile before and after.
- Load time and frame time matter more than photoreal effects (§23a, §23b).

**24g. Budget.**
- The user is watching weekly spend. Work directly and only spawn a unit for genuinely parallel work.
- At most 2 critic rounds per track.
- Push often, then write contracts, agent-notes and "final".

## 25. Paradigm shift: "bake everything offline, play it back cheaply" (user, 2026-12-14; extends §24)

The user's words: "skyline does not need to be 5.7 MB ... props and kitchen can also lose detail. We want to fit everything under 5 MB ... optimizing without compromising ... What paradigm are we using? ... maybe we can consider literally simulating things to avoid clipping problems."

**Diagnosis.** We built a film pipeline (PBR materials, ~300 materials, normal maps, a 3D city, 12 post passes, a runtime heuristic director) and asked a browser to run it live. Fast, vivid web scenes do the opposite: art direction does the work, every expensive thing is precomputed, and the runtime is a thin playback.

Measured on 8a58cdf:

| Asset | Size | Contents |
|---|---|---|
| skyline.glb | 5.7 MB | 380k tris |
| rat_anims.glb | 6.6 MB | 109 clips, 7957 tracks, no compression |
| kitchen.glb | 6.4 MB | 80 materials, 68 textures, 278k tris |
| props.glb | 4.0 MB | 294 meshes, 217 materials, 275 textures, 318k tris |
| rat.glb | 1.4 MB | 36k tris |
| HDRs | 3.1 MB | |
| cdgs.png | 1.5 MB | |
| **Total transferred at load** | **~27 MB** | |

**25a. Budget (binding).**
- ≤ 5 MB transferred for the whole kitchen page, JS included.
- ≤ ~150 draw calls; ≤ ~30 shader programs; ≤ ~300k triangles drawn.
- 1 full-screen post pass (an uber pass), plus at most a quarter-res bloom.
- First frame ≤ 3 s on a laptop over broadband.

QA enforces these in the audit.

**25b. Assets.**
- **Skyline:** render the existing 3D skyline (it's in git) from the window viewpoint into a few parallax layers (far city, bridges, water, near), WebP/AVIF, with emissive and water masks for a tiny animated shader. Target ≤ 400 KB.
- **Kitchen and props:** bake the look, not the parameters. Albedo × baked GI, with normal detail baked in, goes into one or two atlases. Collapse to a handful of materials (baked-static, a palette/vertex-colour material for small props, glass, metal via a tiny env/matcap). Decimate where it doesn't show.
- **Animation:** drop unused clips, resample, meshopt with the quaternion filter.
- **Lighting data:** HDRs become SH coefficients plus a tiny prefiltered env.
- **Posters:** WebP.

**25c. Rendering.**
- Baked-static material, plus a simple lit or toon material for rats and dynamic props, lit by SH probes sampled from the bake. One shadow (key light) for dynamic casters, or blob shadows.
- MSAA instead of TAA. Tilt-shift (screen-space miniature blur) instead of depth DOF.
- An uber pass: grade, LUT, vignette, light bloom.
- The window rain shader samples the backdrop texture directly, with no scene-copy RT.
- Build it as `?render=lean` alongside the current path. The user picks from side-by-side shots, then it becomes the default.

**25d. Behaviour: plan and simulate offline, play back online.**
- A bake tool (Node, headless, deterministic) turns the recipe into a cycle:
  - schedule as a resource-constrained scheduling problem: stations, tools, precedence; maximise visible engagement;
  - paths on a navmesh of real surfaces with space-time reservations, so rats never collide;
  - grasp and IK solved per handoff;
  - loose items settled by simulation (custom or Rapier/recast in Node; WASM is fine OFFLINE);
  - full mesh-level collision audit on every frame.
- It writes a compact binary cycle: root transforms, clip ids and times, object transforms, roughly 10–15 Hz.
- At runtime the director only interpolates the table, plus a small reactive layer: look-at, dance.
- The result is zero runtime raycasts, exact QA on exactly what ships, and no clipping by construction.

**25e. What not to do.** No WebGPU or WASM rewrite of the runtime. The bottlenecks are content and paradigm, not language. WASM only where it already pays: meshopt/basis decoders, and the offline bake.

**25f. Interactivity stays (user, 2026-12-14: "i still want interactivity btw, as in i can interrupt rats or play music etc").**

The baked cycle is the default storyline, not a movie. On top of it the runtime keeps a small reactive layer.

**Requirements:**
- **Poke or interrupt a rat** (click or tap). It reacts legibly: startle, turn to look at the camera or cursor, squeak or wave, maybe drop a beat. Then it resumes its baked work at the current cycle time.
- **Safe by construction.** Reactions happen in place: the root stays on its baked spot, and held props stay in the paw. Over ~0.3 s the rig crossfades out of and back into the baked clip. No runtime path-finding is needed, so no new clipping. If a reaction must move the rat, it uses a small shipped navmesh and returns before its next baked handoff.
- **Variety, and a little memory.** Poke the same rat repeatedly and it gets grumpier or hides. Nearby rats glance over.
- **Record player music:** everyone drops the plan and dances, then rejoins the baked cycle (existing behaviour, keep it).
- **Hover affordances,** cursor-follow look-at for idle glances, and the explorable camera from §24e.
- **Room for more** cheap interactions: click the wok for a flame flare and an egg flip, click an ingredient for the nearest cook to look at it.

**QA:** the audit replays scripted interaction scenarios, such as pokes at random times on random rats and a needle drop mid-recipe, and checks the same zero-clipping gates.

**Ownership:**
- Director: the reaction and rejoin layer, data-driven in animation.json.
- Engine: input, picking and hover, without conflicting with camera drags.
- Assets: keep the reaction clips in the compressed set.
