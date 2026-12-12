# Dance track contract (v0.1)

Owner: dance lead (`claude/kitchen-dance`). Details and unit ownership: `docs/agent-notes/dance.md`.
Changes go through the orchestrator. We add before we remove, and old names stay as aliases for one milestone (SPEC §21).

## Exposes

| Thing | Where | Shape |
|---|---|---|
| Beat map (data) | `content/music/<song>.beats.json` | `beats[]`, `downbeats[]`, `downbeat_phase`, `beat_energy[]`, `section_starts[]`, `bpm`, `audio_source{kind,id,calibration_offset_s}`. The music unit may add `sections[]` (names), `phrases[]` and `accents[]`. Additive only. |
| Song selection (data) | `content/music/playlist.json` (planned) | which beat map and audio source to play; a new song is a data swap |
| Choreography rules (data) | `content/music/<song>.choreo.json` (planned) | section → vocabulary, the unison/solo/conga moments, personality per rat id |
| Beat clock | `src/world/music.js` | `clockAt(map, t)` (pure) and `createMusic({map,container,onState})` → `{play,stop,toggle,clock(now),setOffset,state}`; clock = `{playing,t,beat,beatPhase,bar,downbeat,energy,section,sectionName,state,map}` |
| Record player | `assets/models/record_player.glb` (root `record_player`, in world placement on the sill) + `src/world/record_player.js` | nodes `rp_platter`, `rp_tonearm`, `rp_tonearm_lift`, `rp_cue_lever`, `rp_lid`; sockets `socket_needle`, `socket_record_center`, `socket_tonearm_rest`, `socket_tonearm_lead_in`, `socket_rat_stage`; `col_record_player`; root extras `rp_meta`. `createRecordPlayer(root,{THREE})` → `{object,hitMeshes,update,setState('off'|'cueing'|'playing'|'stopping'|'skipping'),setProgress,dispose}` |
| Dance clips | `assets/models/rat_dances.glb` (root `rat_dances`) | §9 skeleton, clips `dance_*` authored at 123 BPM, armature extras `dance_meta` (schema in agent-notes §2) |
| Choreography | `src/characters/dance.js` | `createDance({ids,meta,beatMap,layout,surfaces,obstacles,personalities,seed})` → `dance.pose(id, clock)` → `{root,layers,look,face,joined,feet}`; a pure function |

## Consumes

- §9 rig and `rat.glb` (character track). Clips are retargeted at runtime with `retargetClips` (animation track's `rig.js`).
- The director (animation track): `enterDance(clock)`, `exitDance()`, the layout of rats at the needle drop, and the safe drop and resume of tasks.
- Surfaces and obstacles: props and kitchen collision nodes and sockets, resolved at runtime and never copied as coordinates.
- Engine: a pointer click on `hitMeshes` → `music.toggle()` inside the gesture, then `clock = music.clock(now)` each frame, plus `?song=<s>` for deterministic shots.

## Degradation

- No YouTube (blocked or unembeddable) → the record player shows `skipping`, `clock.playing` is false, and nobody dances.
- No `rat_dances.glb` → `dance.js` uses a generic procedural groove.
- No beat map → the record player still animates and there is no dance.

## Music unit (v1, f8030e8)

- `src/world/music.js`, with no three.js and no DOM in the pure part:
  - `loadBeatMap(url)` / `prepareMap(json)`.
  - `clockAt(map, t, {playing=true, state})` returns the clock keys plus `beatInBar`, `barPhase`, `phrase`, `phrasePhase`, `sectionLabel`, `sectionPhase` and `duration`.
  - Helpers: `timeToBeat`, `beatToTime`, `nextBeatTime(map, t, {downbeat})`, `songParam(search)`.
- `createMusic({map, container, onState, song, offset, videoId, ...})` returns `{play, stop, toggle, clock(nowSeconds), setOffset, state, warm, dispose, lastError}`.
  - Call `toggle()` inside the click handler.
  - `?song=<s>` gives a frozen clock with no player; `?offset=` overrides the offset.
- States: `off → loading → playing ⇄ paused/loading`. On failure it goes `blocked` (0.6 s), then `skipping`, and shows an aria-live toast. `clock.playing` is true only in `playing`.
- **Director rule:** `enterDance` when `playing` turns true; `exitDance` when it turns false, except while `state === "loading"` (buffering).
- **Beat-map additions:** `bpm_measured` (121.5; clips are warped to `beats[]`), `downbeat_phase` 0 (inferred), `section_names`, `sections[]`, `phrases`/`phrase_beats` (8-bar), `accents[{t,beat,kind,strength}]`, `energy_curve`.
- **Engine:** don't set `referrerpolicy="no-referrer"` on the iframe, or YouTube returns error 153/150.
- **Unverified:** the calibration offset is 0, and the downbeat phase is unconfirmed by ear. A human with speakers uses the tap mode in `tools/web/dance_music.html`.
