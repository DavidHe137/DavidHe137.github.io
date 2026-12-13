# Dance track contract (v0.2)

> **v0.2 (SPEC §20b pivot):** the rats are chubby, bead-eyed quadrupeds that rear up on their haunches. The dance vocabulary is being re-authored as rat behaviour on the beat:
> - hop_bounce, rear_paw_wave/roll, tail_swish/twirl, spin, butt_wiggle, ear_flop
> - nose_boop_a/_b, rear_ripple, conga_scurry, groom_shimmy, wake_up_join, solo_spotlight, shake_off
> - mocap only as reared upper-body grooves: rear_sway_*, rear_pump_*
>
> **Canonical clip vocabulary v0.2** (lead-owned; the moves unit authors these, mocap supplies `rear_sway`/`rear_pump`, and choreo maps its slots to them in `<song>.choreo.json` with fallbacks):
>
> | Kind | Clips |
> |---|---|
> | grooves | `hop_bounce` `tail_swish` `rear_paw_roll` `groom_shimmy` `ear_flop` `butt_wiggle` `rear_sway`* `rear_pump`* |
> | accents / unison | `rear_up_hit` (also the ripple, via per-rat offsets) `rear_paw_wave` `tail_twirl` `spin` |
> | partner | `nose_boop_a` `nose_boop_b` |
> | travel | `scurry` (generic all-fours travel, make-way) `conga_scurry` |
> | solo / social | `solo_spotlight` `watch_cheer` (reared, bouncing, watching a soloist) |
> | job signatures (reared pantomime) | `sig_stir` `sig_chop` `sig_scrub` |
> | special | `wake_up_join` `shake_off` `bow_tableau` `drop_to_groove` `groove_to_idle` |
>
> \* = mocap; the actual clips are `rear_sway`, `rear_sway_2` and `rear_pump` (meta `role:"texture"`, background rats only; mocap @ 3b22e06, all AIST++ CC BY 4.0), mapped to the slots in choreo.json. Every clip is `dance_<name>`. New clip names go through the lead.
>
> Contacts cover 4 feet: front `hand.L/R`, hind `foot.L/R`. Faces are only blink, nose_twitch, ear_* and mouth_open. Footprints are oriented capsules (length ≈ 2× shoulder height). The biped clips listed below (v0.1) are retired once the quadruped set lands.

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

## Quality bar (SPEC §23a, user direction)

Cuteness and no sloppiness come first; photorealism doesn't matter. Any visible clipping, overlap, foot sliding, floating or teleporting caps a critic score at 5. Each item has an automated check:
- `tools/dance_test.mjs`: rat-rat capsules, rat-prop clearance, support, and root continuity at enter and exit.
- The moves unit's per-clip body, floor and foot-slide check.
- The engine bridge's enter/exit continuity test.
- The director's test that parked items rest on a surface.

## Degradation

- No YouTube (blocked or unembeddable) → the record player shows `skipping`, `clock.playing` is false, and nobody dances.
- No `rat_dances.glb` → `dance.js` uses a generic procedural groove.
- No beat map → the record player still animates and there is no dance.

## Music (src/world/music.js), beat clock v1 (music unit @ 00f5fe3)

- `loadSong({ playlist="/content/music/playlist.json", id, fallback })` returns `Promise<map|null>` and never throws. It falls back to the default song with a warning.
- `loadBeatMap(url)`, `prepareMap(json)`; `clockAt(map, t, {playing, state})` (pure); helpers `timeToBeat`, `beatToTime`, `nextBeatTime(map,t,{downbeat})`.
- `musicParams(search)` returns `{song, offset, track}` from `?song=`, `?offset=` and `?track=` (`songParam` is an alias).
- `createMusic({ map, container, onState, song, offset, videoId, ... })` returns `{ play, stop, toggle, clock(nowSeconds), setOffset, warm, dispose, state, offset, lastError, frozen }`. Call `toggle()` inside the click handler. A null map gives a stand-in whose play() goes to skipping.
- Clock: `{ playing, t, beat, beatPhase, bar, downbeat(±40 ms), energy, section, sectionName ∈ intro|verse|build|peak|break|outro, state ∈ off|loading|playing|paused|blocked|skipping, map, beatInBar, barPhase, phrase, phrasePhase, sectionLabel, sectionPhase, duration }`.
- States: off → loading → playing ⇄ paused | loading (buffering freezes the clock). Failures go blocked (0.6 s) → skipping, with an aria-live toast. **Director rule:** enterDance when `playing` turns true; exitDance when it turns false, unless `state==="loading"`.
- `content/music/playlist.json` is `{version, default, songs:{id:{beats, choreo, title, artist}}}`. The video id lives only in `<song>.beats.json → audio_source.id`.
- **Beat map v1** (additive): `beats[]` de-jittered (`beats_raw`), `downbeat_phase` 0 (raw 2; `downbeat_phase_confidence`), `bpm_measured` 121.5, `energy_curve[]`, `section_names[]`, `sections[]`, `phrases[]`/`phrase_beats[]`, `accents[{t,beat,kind,strength}]`, `refinement{}`.
- **Unverified:** the offset is 0 (expect under about 50 ms plus output latency); the downbeat phase is either right or off by exactly 2 beats. Human calibration via `tools/web/dance_music.html`: tap Space on 16 beats.
- **Engine:** no `referrerpolicy="no-referrer"` on the iframe (YouTube error 150/153). Headless Chromium gets error 150 on every video, so shots use `?song=`.

## Moves part (moves unit @ f6a864b): `assets/models/dance_parts/moves.glb`

- **Armature:** root node `moves`. Bones match `rat.glb` §9 node for node (rest TRS within 1e-6), so they bind by name with no retarget.
- **18 clips** `dance_*`: ear_bop, paw_roll, shimmy_sniff, belly_bounce, polite_bop, tail_twirl, wild_herb, wake_up_join, shake_off, whisker_wave, solo_spotlight, clap_step, hand_jive, partner_spin_a/_b, conga_step, drop_to_groove, groove_to_idle.
- **Timing:** each clip lasts exactly beats·60/123 s, sampled at 15 keys per beat (`samples_per_beat`). This amends the "30 fps" wording: any rate is fine if the duration is exact.
- **Root and face:** no root motion (hips translation only). Unused face bones are not keyed.
- **`dance_meta` extras** (beyond the §2 schema):
  - `duration`, `samples_per_beat`
  - `face{smile,mouth_open,brow_up,blink_L,blink_R,sniff,cheek_puff: [per sample]}`
  - `events[{beat,name}]`, `rig_scale{arm,leg}`
  - partner fields: `partner_offset{pos:[x,z],yaw}` (+x is the rat's own left), `hands`
  - per-move: `line_spacing` (conga), `ripple_offset`/`wave_peak`/`wave_dir` (whisker_wave), `joined_at` (wake), `freeze_at` (solo)
- **Regenerate:** `blender -b --factory-startup -P tools/blender/dance_moves.py -- --rig assets/build/rat.glb [--only a,b]`. Tune in the `MOVES` table; key poses are in `dance_moves_{groove,feature,social}.py`.
- **Review:** `tools/web/dance_sheet.html?clip=&beat=` | `&mode=film&n=` | `&partner=1`, `&travel=1`, `&ratjs=`. Falls back to a capsule stand-in.

## Mocap part (mocap unit @ 55ba97d, interim): `assets/models/dance_parts/mocap.glb`

- **Armature:** node `mocap`, with the `rat.glb` rest. 11 clips, all 8-beat loops. From AIST++ (CC BY 4.0): hiphop_bounce, la_groove, house_jack, lock_point, pop_hit, waack_arms, toprock, bounce_step, krump_stomp, la_stomp. From Bandai Namco (CC BY-NC 4.0): freestyle_sway.
- **Extra meta:** `licence`, `hip_height`, `travel_rel`/`space_rel` (÷hip_height), `src_bpm`, `src_start_s`.
- **Regenerate:** `blender -b -P tools/blender/dance_mocap.py -- --rat <rat.glb>`. The manifest is the `CLIPS` block. Fetch sources with `python3 -I tools/dance_fetch_mocap.py`.
- **Known issue at 55ba97d:** exported at 24 fps (clips are 4.875 s, not 3.902 s); a fix is in progress.

## Assembly

`node tools/dance_assemble.mjs` merges the parts into `assets/models/rat_dances.glb` (root `rat_dances`, merged `dance_meta`, meshopt). It warns when a duration doesn't match beats·60/123 or when rest poses differ.

## Director integration (agreed with the animation lead, director @ 81cc1a7)

- The director accepts `opts.danceDriver(id, clock)`. `createDance(...)` returns `{ pose, driver }`.
- The director applies the pose: `layers` → `rig.setClips`, `root` → position/yaw, `look` → `rig.lookAt`, `face` → face curves (missing shape keys are ignored), `feet` → `setPlanting`.
- Inputs come at `enterDance` as plain data, with no copied coordinates:
  - surfaces: `cfg.surfaces` (content/scene/animation.json)
  - `director.obstacles` `[{name,min,max}]` (world-space XZ boxes of the `col_*` proxies under `prop_*`)
  - `director.rats`
  - `director.place(name)`
- Dance window: `cfg.dance = {start, end}` in master time, so `?t=` shots work (song t = t − start).
- The director owns the safe drop (tools to the nearest surface socket, `setBurner(low)`) and the resume at the exact segment checkpoint. Clips go through `retargetClips()`.

## Record player (record unit @ 2001216, v2: mid-century plinth, per user direction)

- **v2 default style `mcm`:**
  - walnut plinth 0.34 × 0.18 × 0.070 m on aluminium legs, root at (−0.58, 1.00, −0.723)
  - aluminium band with a bronze lattice grille, amber glow card behind it (`LAMP_pilot`: dim on standby, full while playing)
  - silver platter, 7" with a plain label, slim black arm
  - smoked acrylic cover open 88° (`MAT_acrylic_smoke`/`_edge`: transparent, no transmission, depthWrite off), ~16.5k tris, ~0.45 MB, no text anywhere
  - The suitcase remains as `--style suitcase`.
- **`rp_meta` additions:** `style`, `glow{material, on_strength 1.3, idle 0.07}`, mcm `case{w 0.34, d 0.18, h 0.070, lid_h 0.045}`, `lid_open_rad −1.536`, `yaw{rest −0.25, lead_in −0.856, run_out −1.138}`.
- All node, socket, hook and API names are unchanged. The v1 suitcase notes below are historical.

### v1 (suitcase, record unit @ 0f0005d)

- **Asset:** `assets/models/record_player.glb` (1.31 MB, 48.8k tris). Root `record_player`, baked at world (−0.58, 1.00, −0.728), front +Z. Case 0.32 × 0.19 × 0.088 m (lid 0.031). Lid open 90.5°, clearing the glass by 1 cm. Fully supported on the sill; checked against the kitchen.glb geometry.
- **Animatable nodes** (glTF local radians): `rp_platter` (rotation.y = −ω·t, 45 rpm), `rp_tonearm` (rotation.y = yaw), `rp_tonearm_lift` (rotation.x; negative = stylus up), `rp_cue_lever`, `rp_lid` (open pose baked).
- **Sockets:** `socket_needle` (moves with the arm), `socket_record_center`, `socket_tonearm_rest`, `socket_tonearm_lead_in`, `socket_tonearm_run_out`, `socket_rat_stage` (extras.yaw −60°).
- **Collider:** `col_record_player`.
- **Root extras `rp_meta` (JSON):** rpm 45, platter_dir, yaw{rest −0.25, lead_in −0.749, run_out −1.010, mid −0.864}, case{w,d,h,lid_h}, lift_rad, cue_up_rad, lid_open_rad, arm_length, groove_r, record_r, pivot_local, record_center_local.
- **Runtime materials:** `VINYL_record` (anisotropic physical), `LAMP_pilot` (emissive by state), `SHADOW_contact` (alpha decal).
- **`src/world/record_player.js`:**
  - `install(root, ctx)` → `{update, dispose, player}` (also `root.userData.recordPlayer`).
  - `createRecordPlayer(root, {THREE, renderer?, scene?})` → `{object, hitMeshes, collider, sockets, meta, state, progress, setState(s, t?), setProgress(p), update(dt, t), poseAt(t), click(), onClick(cb), dispose()}`.
  - States: `off | cueing` (1.6 s) `| playing | stopping` (about 2.6 s, then `off`) `| skipping` (a 5 mm hop every 0.8 s, platter at 32%).
  - Deterministic in t and the setState history.
  - If present, snaps y to the kitchen's `socket_window_sill`.
- **`setState` also accepts music.js states** (loading→cueing, but ignored while playing, i.e. buffering; paused→stopping; off→stopping; blocked→skipping), so `music.onState` can feed it directly. Unknown states warn instead of throwing.
- **Engine wiring:** raycast `hitMeshes`, then call `music.toggle()` + `player.click()` inside the handler. Map music state to player state: loading→cueing, playing→playing, paused/off→stopping, skipping→skipping. Call `setProgress(clock.t/clock.duration)` each frame.
- **Builder:** `blender -b -P tools/blender/music_record_player.py -- --out assets/build/record_player.glb [--params x.json]`, with a PARAMS block at the top.

## Runtime: non-blocking build (lead, wrap-up)

- **`createDanceAsync(opts)`** (same opts as `createDance`) → `{ driver, ready: Promise<"live"|"late"|"failed">, status, plan, dispose }`. **The engine must use this at the needle drop.**
  - The whole-song plan takes 8–17 s to compute. `createDance` would freeze the page; this builds it in a module Worker (`src/characters/dance_worker.js`).
  - Measured in Chromium: it returns in 9 ms, goes live at 7.6 s, with a 36 ms max main-thread gap.
- **Meanwhile:** every rat grooves in place where the director left it, and the napper's driver returns null, so it keeps sleeping.
- **Intro hold:** `choreo.json spacing.intro_hold_s` (16 s, the whole intro) keeps everyone home in the plan, so the switch is a 0.6 s crossfade with no position change.
- **Late plan:** if the plan arrives after the hold, status is `late`, rats keep grooving in place, and nothing jumps.
- **No Worker support:** status is `failed`, with the same in-place groove.
- **`?song=` shots:** keep the synchronous `createDance` (deterministic).
- **`createDance(...).toData()`** gives plain plan data (the root tracks are Float32Arrays, transferred). **`danceFromPlan(data, meta)`** rebuilds `{pose, driver}` from it.
- **Check:** `node tools/dance_test_async.mjs` (round trip exact, nobody moves before the hold). Browser check: `tools/web/dance_async.html`.

## Choreography (choreo unit @ 60e5b8c): `src/characters/dance.js`

- **Create:** `createDance({ danceData?, layout?, surfaces?, obstacles?, ids?, beatMap, choreo?, meta?, personalities?, groups?, pairs?, landmarks?, seed? })` → `{ pose(id, clock), driver(id, clock), plan, timeline, sections, beatAt(t), duration, meta, choreo }`.
- **`danceData`:** `director.danceData()`. The largest surface is the floor; the others are perches. A rat on an unlisted support gets an 8 cm perch.
- **`pose()`:** pure in `clock.t`. Returns `{root, layers (≤2, summing to 1, warped beat to beat), look, face, joined, feet, style:{amp,size,age}, info:{label,clip,kind,space,section,beat,bar}}`.
- **`meta`:** merged `dance_meta`, via `readDanceMetaFromGlb(bytes)` / `readDanceMeta(gltf)`. Placeholders fill only missing slots.
- **`choreo`:** `content/music/<song>.choreo.json`, via the playlist. It holds slots → clip lists with fallbacks, jobs → `sig_*`, personalities, groups, pairs, features, rivalry, spacing and footprint. Section events are keyed by section label and timed by `accent:drop|fill|stab`, `phrase:N`, `end-N`, `next+N`.
- **Degradation:** no choreo → grooves plus hits on drop accents; no beat map → `pose()` returns null.
- **`joined`:** ramps 0→1 at the drop (the napper on wake-up) and 1→0 after the record.
