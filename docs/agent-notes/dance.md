# Dance track: contract and agent notes

Lead session: the dance lead (branch `claude/kitchen-dance`). Units report to the lead.
Read `docs/SPEC.md` (§2, §9, §11, §16–§22; §21 design for change and §22 knowledge capture are binding) and `docs/AGENT_NOTES.md` first.

## 0. Units, branches, file ownership

| Unit | Branch | Owns (only write these) |
|---|---|---|
| lead | `claude/kitchen-dance` | `docs/agent-notes/dance.md`, `tools/dance_assemble.mjs`, `assets/models/rat_dances.glb`, `content/music/*` (except unit files below), `content/music/playlist.json`, `docs/contracts/dance.md`, `docs/shots/dance/*.jpg` (top level) |
| record | `claude/kitchen-dance-record` | `tools/blender/music_record_player.py`, `tools/blender/music_lib_*.py`, `assets/models/record_player.glb`, `assets/textures/record_player/`, `src/world/record_player.js`, `tools/web/dance_record*.html`, `docs/shots/dance/record/`, `docs/agent-notes/dance-record.md` |
| music | `claude/kitchen-dance-music` | `src/world/music.js`, `tools/music_*.py` / `tools/music_*.mjs`, `content/music/worlds_end_rhapsody.beats.json` (beat map refinement only; lead merges), `tools/web/dance_music*.html`, `docs/shots/dance/music/`, `docs/agent-notes/dance-music.md` |
| mocap | `claude/kitchen-dance-mocap` | `tools/blender/dance_mocap*.py`, `tools/dance_fetch_mocap.py`, `assets/models/dance_parts/mocap.glb`, `docs/shots/dance/mocap/`, `docs/agent-notes/dance-mocap.md` |
| moves | `claude/kitchen-dance-moves` | `tools/blender/dance_moves*.py`, `assets/models/dance_parts/moves.glb`, `tools/web/dance_sheet*.html`, `docs/shots/dance/moves/`, `docs/agent-notes/dance-moves.md` |
| choreo | `claude/kitchen-dance-choreo` | `src/characters/dance.js`, `src/characters/dance_*.js`, `content/music/*.choreo.json`, `tools/web/dance_choreo*.html`, `tools/dance_test*.mjs`, `tools/dance_choreo*.mjs`, `docs/shots/dance/choreo/`, `docs/agent-notes/dance-choreo.md` |

Each unit may append rows to `docs/CREDITS.md` (append only, never reorder).
Never edit other tracks' or other units' files. No pull requests. Commit + push often.

Sessions: record `session_016ktwdM1LiAEnvY9563tkrw`, music `session_016ktwdMyXMRSPigDnMHf2mK`,
mocap `session_016ktwdLJHfTMTcq4g4m2ueu`, moves `session_016ktwdKvMYtwVfUeoTuk89H`,
choreo `session_016ktwdMkUXwcqVMA8GuDxmh`; lead `session_016ktwdLrNTZup6wVhWE3H6B`.

## 1. The song and the beat clock

- Song: Nujabes, "World's End Rhapsody". YouTube official upload **`0XJFSTYryv4`**
  ("Nujabes - World's end Rhapsody [Official Audio]", channel @Nujabes19740207, 5:42),
  verified via oEmbed. **Never commit audio.**
- Beat map: `content/music/worlds_end_rhapsody.beats.json` — `beats[680]` (s), `downbeats[170]`,
  `downbeat_phase`, `beat_energy[680]` (0..1), `section_starts[11]` (s), `bpm` 123.05,
  `audio_source.calibration_offset_s`.
- **Beat clock object** (produced by `src/world/music.js`, consumed by `dance.js` and the director):

```js
clock = {
  playing: bool,        // audio actually advancing (false while buffering / blocked / paused)
  t: number,            // song time in seconds (beat-map time base; already offset-corrected)
  beat: number,         // continuous beat index: floor = index into beats[], frac = phase
  beatPhase: number,    // 0..1 within the current beat
  bar: number,          // continuous bar index (4 beats per bar, aligned to downbeats)
  downbeat: bool,       // true for the frame window within ±40 ms of a downbeat
  energy: number,       // smoothed 0..1 from beat_energy (interpolated)
  section: number,      // index into section_starts
  sectionName: string,  // "intro"|"verse"|"build"|"peak"|"break"|"outro" (labels set by music unit)
  state: "off"|"loading"|"playing"|"paused"|"blocked"|"skipping",
  map,                  // the parsed beat map (for lookahead: dance.js schedules on future beats)
}
```

- Pure helpers exported by music.js (no DOM, usable in tests and `?t=` screenshots):
  `loadBeatMap(url)`, `clockAt(map, t, {playing=true})` → clock. The live player calls the
  same `clockAt` with the interpolated time. `?song=<seconds>` freezes the song time for shots.

## 2. Dance clips (`rat_dances.glb`)

- Same §9 skeleton as `rat.glb` (bones named exactly, T-pose facing +Z, ~0.17 m tall), no
  root motion in bone tracks except `hips` translation (bounce/sway); travel is in meta.
- Clip names: `dance_<name>` (snake case). 30 fps. **Authored at exactly 123 BPM**: a clip of
  `N` beats lasts `N * 60/123` s; beat `k` of the clip sits at `k * 60/123` s. The choreography
  engine time-warps piecewise-linearly between the real beat times, so accents land on beats.
- Every clip loops seamlessly unless `loop:false` (intros/outros/transitions).
- Metadata: the armature (or root) node's glTF extras key `dance_meta`, a JSON string:

```json
{ "dance_tail_twirl": {
    "beats": 8, "loop": true,
    "accents": [0, 2, 4, 6],          // beat offsets (float ok) where the move hits
    "downbeat": [0, 4],               // accents that want a downbeat
    "energy": "low|mid|high",
    "kind": "groove|accent|unison|solo|partner_a|partner_b|travel|transition|wake",
    "partner": "dance_x_b",           // for partner moves
    "travel": [0.0, 0.0],             // root displacement per loop in metres, rat-local (x right, z forward)
    "turn": 0.0,                      // root yaw change per loop (radians)
    "contacts": { "L": [[0,8]], "R": [[0,8]] },   // planted beat ranges per foot (for foot IK)
    "space": 0.06,                    // radius in metres the move needs around the rat
    "personality": ["polite","wild","sleepy","bold","shy"],   // which characters it suits
    "source": "rat" | "cmu:<subject>_<trial>" | "aist:<seq>" | "bandai:<file>",
    "credit": "short credit line"
} }
```

- Units ship parts: `assets/models/dance_parts/mocap.glb` and `.../moves.glb`, each with its own
  `dance_meta`. The lead's `tools/dance_assemble.mjs` (gltf-transform; handles meshopt input) merges them into `rat_dances.glb`.
- Clips are baked on the character track's `rat.glb` skeleton (fetch it read-only:
  `git show origin/claude/kitchen-engine:assets/models/rat.glb > assets/build/rat.glb`, or the
  character branch's newer one). The animation track's authoring library
  `tools/blender/anim_lib.py` (on `origin/claude/kitchen-animation`) can be checked out into your
  working tree **without committing it** (`git show origin/claude/kitchen-animation:tools/blender/anim_lib.py > tools/blender/anim_lib.py` and add it to `.git/info/exclude`).

## 3. Choreography engine ↔ director (proposed; lead negotiates with animation)

```js
import { createDance } from "./dance.js";
const dance = createDance({ ids, clips, meta, beatMap, layout, surfaces, obstacles, personalities, seed });
// layout: { [id]: { pos:[x,y,z], yaw } } where each rat is when the needle drops (from the director)
const p = dance.pose(id, clock);   // pure function of (id, clock) — deterministic
// p = { root:{ x,y,z,yaw }, layers:[{ clip:"dance_x", time, weight }], look: [x,y,z]|null,
//       face:{ smile, mouth_open, brow_up, blink_L, blink_R }, joined: 0..1, feet:{ L:bool, R:bool } }
```

The director's `enterDance(clock)` blends each rat from its task pose to `dance.pose` (after the
safe drop), `exitDance()` blends back and resumes. `joined` lets late joiners (the napper) ramp in.

## 4. Agent notes (Problem → Workaround → Where it applies)

- **YouTube search from the container works** (`https://www.youtube.com/results?search_query=…`,
  parse `ytInitialData`), and so does oEmbed. → Used to find and verify `0XJFSTYryv4`. → music unit.
- **`storage.googleapis.com` (AIST++) and `github.com` HTML pages answer 403 through the proxy,
  while `raw.githubusercontent.com` and `mocap.cs.cmu.edu` answer 200.** → Fetch Bandai Namco BVH via
  raw.githubusercontent.com / the GitHub API; for AIST++ try the `aistdancedb.ongaaccel.jp`
  mirror or the GitHub API; CMU directly. → mocap unit.
- **rat.glb is meshopt-compressed (EXT_meshopt_compression); Blender's glTF importer can't read it.** *(Corrected by the moves unit: Blender 5.3.1 does import EXT_meshopt_compression directly. Use `bone_heuristic="BLENDER"` so the rest TRS matches exactly; TEMPERANCE re-orients bones.)*
  → Decompress first: `node -e` with gltf-transform `NodeIO` + `MeshoptDecoder`, write without the extension,
  then import into Blender. The assembler `tools/dance_assemble.mjs` reads either form. → mocap, moves.
- **Blender's default scene fps is 24.** A clip keyed on frames for 30 fps exports 25% too long (117 frames → 4.875 s). → Set `scene.render.fps=30, fps_base=1` before export, and assert duration = beats·60/123. `dance_assemble.mjs` flags mismatches. → mocap, moves.
- **CREDITS.md conflicts on every unit merge,** because every unit appends rows at the end of the table. And `git add -A && git commit` happily commits conflict markers. → After every merge, run `grep -rn '^<<<<<<<\|^>>>>>>>' docs src content tools` before committing. Resolve CREDITS by keeping both sides and dropping rows for assets a unit has removed. → lead merges.
- **The choreography looked fine on hand-made fixtures, but collapsed in-engine to a 4-rat conga and empty formations.** The real `director.danceData()` splits the counter into several surfaces at different heights, adds a `parked_*` tool box in front of every rat, and puts some rats off-counter (floor, shelf). → Always test the planner against a danceData dump captured in-engine (the engine-dance unit's `tools/web/dance_log.mjs --dump`), and assert formation sizes, not just "no collisions". A planner that passes collision tests by shrinking the formations to nothing still fails the brief. → choreo, engine-dance.
- **Whole-song choreography planning takes 8–17 s** (path search, grid, the §23a clean-up pass), while `pose()` costs ~0.05 ms per rat. → Never build at the needle drop on the main thread. `createDanceAsync` builds in a module Worker (the dance modules have no DOM or three.js imports, so they load in a Worker as-is) and transfers the Float32Array root tracks. Rats groove in place until the plan arrives, and `spacing.intro_hold_s` keeps the plan's rats at home until then, so the switch is continuous. Baking the plan offline was rejected: the drop layout varies across the recipe cycle (11 of 25 rats by up to 1.28 m between t=30/120/300), so a baked plan would almost never match. → lead, engine bridge.

## Final hand-off (lead, wrap-up per SPEC §23c)

- **State:** `claude/kitchen-dance`, with all 5 units merged and archived. Engine runs the dance via `createDanceAsync` (engine 1744e1a9). In-engine review shots: `docs/shots/dance/lead_final_engine_t{50,140,270}.jpg` (?song=30/120/250, default cam). No dance clipping or teleports seen.
- **Re-bake rules:**
  - `rat_dances.glb`: run `node tools/dance_assemble.mjs` after either part changes. It must report 0 rest mismatches.
  - Moves and mocap re-bake against `rat.glb` whenever the character rig rests change.
  - Choreography is built at runtime from `director.danceData()`, so no plan bake is needed. Re-run `node tools/dance_test.mjs` and `tools/dance_test_async.mjs` (refresh `tools/dance_test_fixture_engine.json` via the engine's `tools/web/dance_log.mjs --dump`) whenever animation.json, the prop layout, the roster or choreo.json changes.
- **Open items (for a future pass):**
  - Formation counts on the real dish layout are 3/3/3 (conga / peak-A front line / apex). Levers: the intro spread-out queue, a second formation row, fewer front-strip props during the dance.
  - Moves critics plateau at 5–7 (none ≥8). Open: the scurry sole −1.8 mm, the solo spin-step paws, accent hits, tail glitches, hop airtime, the arm-reach limit on paw-held clips.
  - Calibration: `audio_source.calibration_offset_s` is unmeasured (0) and the downbeat phase is unconfirmed by ear. Use `tools/web/dance_music.html` tap mode.
  - Director: `pose.joined` is not consumed (the exit is a 1 s fade, not a walk home). Recipe props in odd states (an upright spider strainer, chopsticks overhanging the counter edge) belong to animation and props.
  - The record player (mcm) critics are at 6 in the lab; judge it in-engine.
