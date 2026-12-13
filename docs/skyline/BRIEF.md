# Skyline track: shared brief for sub-sessions

The skyline lead is session `session_016ktwdPw6KGoDnr552AELSy`, on branch `claude/kitchen-skyline`. Report to the lead with
`send_message` (claude-code-remote MCP) at each milestone: what landed, the commit SHA, the shot paths and any blockers.

## Read first
- `docs/SPEC.md`, all of it. **§11** (runtime contract), **§12** (rain and coziness), **§13** (real DUMBO data, facts first,
  generators) and **§14** (far scene) are binding.
- This file. The current code is in `tools/blender/skyline_lib.py`, `tools/blender/skyline_build.py`, `src/world/skyline*.js`
  and `tools/web/skyline_preview.html`. The current look is in `docs/shots/skyline/r4_*.jpg` (a blue-hour archetype city, now
  being replaced by the real, rainy DUMBO view).

## Setup
```
mkdir -p /opt/blender && curl -sL https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz | tar xJ -C /opt/blender && ln -sf /opt/blender/blender-5.3.1-linux-x64/blender /usr/local/bin/blender
cd tools && npm i        # do NOT commit tools/package-lock.json
blender -b -P tools/blender/skyline_build.py -- --final        # rebuilds assets/models/skyline.glb
node tools/shoot.mjs "/tools/web/skyline_preview.html?cam=window&t=10&info=0" .shots/x.png --w 1600 --h 1000 --wait 300
```
Preview params: `cam=default|window|wide|tele|out|bridge|near|top`, `dof=auto`, `t=`, `q=`, `glb=/assets/build/<yours>.glb`,
`dx/dy/dz` (camera offsets). The preview frames a mock of the window wall; the real kitchen comes from the environment track.

## The place (SPEC §13)
A 4th-floor converted warehouse on Water Street, DUMBO, Brooklyn, with eye height about 14 m above the street. The view looks
**north-west** across the East River. The **Manhattan Bridge dominates the right**, with Lower Manhattan's towers and the
**Brooklyn Bridge to the left**. It is Wednesday 18 November, 19:40, in steady light rain: a dark sky with low cloud lit
orange-grey from below by the city, tower tops lost in it, wet streets, halos and a rain-roughened river.

## World frame: one shared geo anchor
- three.js world metres, with +Y up. The kitchen floor is y = 0. The window is in the back wall at z = −0.66 (glass at
  z = −0.87); the opening spans x ∈ [−1.9, 0.15] and y ∈ [1.0, 2.85]. Outside lies toward −Z.
- `tools/skyline/geo.json` is **owned by the data unit** and is the single source of truth for: the apartment's lat/lon,
  the compass bearing of world −Z, the world y of the street, the river surface and the Manhattan ground, and the local
  projection (equirectangular about the anchor is fine at this scale). **Everyone reads it; nobody hard-codes these.**
  **CANONICAL anchor:** `tools/skyline/geo.json` on `claude/kitchen-skyline-data` @ 4b36514 (with geo.py `to_world`, `from_world`
  and `navd_to_y`). The window sits at the NW corner of 25 Washington St, DUMBO (40.70380605, −73.98942794); −Z bearing 318°; the eye is
  14.35 m above the street. Street y = −12.9, river y = −16.14 (the 19:40 tide), Manhattan ground about −12.85, and world_y = NAVD88 − 15.64.

## Geometry contract (`tools/blender/skyline_lib.py`, owned by the lead)
- Generators are `tools/blender/gen_*.py` modules. Each exposes `build(rng, **params)` that writes into the shared layers
  `city`, `near`, `bridge` (triangles), `lines` (thin cables, rails and posts), `lights` (points) and `traffic` (moving
  points), using `prism`, `beam`, `cylinder`, `extruded_outline`-style helpers. Each must also run standalone:
  `blender -b -P tools/blender/gen_x.py -- --out assets/build/x.glb` calls `skyline_lib.export_all(...)` so it can be
  previewed with `?glb=`. The lead's `skyline_build.py` imports and composes the generators.
- **Triangle attributes:** `TEXCOORD_0` = facade metres (u along the wall's perimeter, v = height above the building's ground);
  `_INFO` = (building id, type id, ground y); `_INFO2` = (top y, crown or reference y, seed 0..1). The type-id table is at
  the top of `skyline_lib.py`; add new ids in your own range: facades 30–49, near field 50–69, bridges 70–89. Shaders branch
  on the type id.
- **Lights:** points with `_LC` (linear rgb), `_LP` (intensity, physical size m, mode 0 steady|1 red beacon|2 strobe|3 shimmer|4 slow
  flash) and `_LQ` (phase, period, flags). **Lines:** `_LW` (width m, kind 0 dark|1 lit cable|2 lamp-lit suspender, brightness).
  **Traffic:** position = lane start, `_TDIR` = lane end − start (world m), `_TP` (speed m/s, phase, kind).
- The glb root is named `skyline`. Every asset is reproducible from a script (SPEC §2.7). Downloads go in `assets/src/` (gitignored);
  small processed data files that the build needs go in `assets/data/skyline/` (committed, a few MB at most).

## Runtime contract
- WebGL2 GLSL only (ShaderMaterial or onBeforeCompile). Time is deterministic: use only `t`. Use seeded randomness.
- The skyline renders in the engine's **far scene** (camera near 5 m, far 9000 m, depth cleared before the interior). Output linear
  HDR; the engine applies AgX. The shared GLSL (uniforms, hashes, noise, view-ray depth remap) is in `src/world/skyline_common.js`.
- Shader modules, one owner each: `skyline_atmo.js` and `skyline_water.js` (water/sky), `skyline_facade.js` (facades),
  `skyline_near.js` (near field), `rain.js` (rain on glass, applied in the MAIN scene to the environment's `GLASS_window`).
  `skyline.js` (assembly, lights, traffic, lines, reflection pass) belongs to the lead.

## Ownership (write only your own files; message the lead about anything else)
| unit | branch | owns |
|---|---|---|
| data | `claude/kitchen-skyline-data` | `tools/skyline/**`, `docs/facts/skyline.json`, `assets/data/skyline/**`, `content/scene/skyline.json` |
| facades | `claude/kitchen-skyline-facades` | `tools/blender/gen_facade*.py`, `src/world/skyline_facade.js`, `docs/shots/skyline/facades/` |
| bridges | `claude/kitchen-skyline-bridges` | `tools/blender/gen_bridge*.py`, `docs/facts/skyline_bridges.json`, `docs/shots/skyline/bridges/` |
| water/sky | `claude/kitchen-skyline-water` | `src/world/skyline_water.js`, `src/world/skyline_atmo.js`, `src/world/skyline_rainfall.js`, `docs/shots/skyline/water/` |
| near field | `claude/kitchen-skyline-near` | `tools/blender/gen_dumbo*.py`, `tools/blender/gen_rooftop*.py`, `tools/blender/gen_water_tower.py`, `src/world/skyline_near.js`, `docs/shots/skyline/near/` |
| rain glass | `claude/kitchen-skyline-rain` | `src/world/rain.js`, `tools/web/skyline_rain*.html`, `docs/shots/skyline/rain/` |
| lead | `claude/kitchen-skyline` | everything else in the skyline track |

Each unit may append rows to `docs/CREDITS.md`. `docs/facts/skyline.json` is the data unit's; other units write their facts to
`docs/facts/skyline_<unit>.json`.

## Agent notes (standing rule)
Read `docs/AGENT_NOTES.md` and `docs/agent-notes/skyline.md`. Whenever you hit a roadblock and find a workaround, append it to
`docs/agent-notes/skyline-<unit>.md` (your own file) as **Problem → Workaround → Where it applies**. Pass this rule into any sub-sessions you start.

## Design for change and knowledge capture (SPEC §21, §22: binding)
- **Data over code:** anything the user might change (vantage, weather, time, counts, colours) lives in `content/scene/skyline.json`,
  `tools/skyline/geo.json` or `docs/facts/*.json`, never in buried constants.
- **Generators, not hand edits.** Never hard-code another unit's coordinates: read geo.json and the footprints.
- **Degrade gracefully** when inputs are missing: a stand-in plus a console warning, never a crash.
- **Document your interface** in a short module header, and send the lead the lines to add to `docs/contracts/skyline.md`.
- **At every milestone**, record learnings in `docs/agent-notes/skyline-<unit>.md`: techniques that worked or failed and why, tuned values
  with their reasoning, gotchas, the critic prompts that worked, and perf numbers. Record more than just workarounds.

## Process
1. **Facts first** (§13): sourced records `{item, fact, value, unit, source, confidence}` before modelling.
2. Iterate build → shoot → compare against the facts and against real rainy-night photos of DUMBO and Lower Manhattan → fix.
   Expect 6 or more rounds.
3. **Blind critics:** spawn subagents that see ONLY your JPEGs plus the brief (SPEC §1, §12, §13). They score 1–10 on "would pass as a
   rainy-night NYC photo / feature-film matte" and list flaws. Keep iterating until they score 8 or more consistently.
4. Commit and push often. Put review JPEGs (about 1600 px, q85) in your `docs/shots/skyline/<unit>/`. Never push to other branches,
   and never open PRs.
5. Message the lead at each milestone with the SHA. The lead merges your branch, so keep your commits limited to the files you own.
