# Engine: dance-wiring unit notes (SPEC §19, §21, §22)

Owner: the engine's dance-wiring unit, on `claude/kitchen-engine-dance`. Owned files: `src/engine/dance_bridge.js` and this file. Also `tools/web/test_dance.mjs` (the test).

## How it is wired
- **brigade.js (one hook, the parent integrates it):** `const dh = await prepareDirectorDance(env, animGltf, rigMod)`, then `createDirector({ ...dh.opts, anims: dh.anims, ... })`.
  - `dh.anims` is rat_anims.glb with the 28 `dance_*` clips from rat_dances.glb appended. They're retargeted onto the rat_anims skeleton first, because the director retargets `anims.animations` from `anims.scene`.
  - `dh.opts` holds `{danceDriver, danceClockAt, dance?}`. The driver is **late-bound** (it reads `env.danceState.driver`), so setupDance can rebuild the choreography at every needle drop.
- **main.js (unchanged):** `setupDance(env)` → `{hits, toggle, update}`.
  - `toggle()` calls `music.toggle()` + `recordPlayer.click()` inside the gesture.
  - `update()`: when the music clock turns `playing`, it calls `director.enterDance(liveClock)` and then `createDance({danceData: director.danceData(), beatMap, choreo, meta})`. When `playing` turns false (and `state !== "loading"`), it calls `exitDance()`.
- **Song data:** `content/music/playlist.json {version, default, songs:{id:{beats, choreo}}}` is read via `music.loadSong`, and choreo is fetched from the entry. `?track=<id>` picks a song.
- **Deterministic shots:** `?song=<s>` adds a *scripted* director break, `{start: t − s, end: ∞}`. Master time `?t=` becomes song time `s`, and the recipe froze at `t − s` (mod the cycle). `__seek(t')` → song `s + t' − t`. No audio, and the click does nothing. Use `?t=<s+20>&song=<s>` so the recipe is frozen at a sensible moment. `?dance=0` turns the whole break off.
- **Debug:** `window.__dance` / `ctx.dance` = `{state, dancing, song, plan:{ms, rats, duration}, error, t}`.

## Gotchas (Problem → Workaround → Where)
- **The director only reads `opts.danceDriver` and its clip set at `createDirector`. There is no setter, and the rig's clip table is private.** → Brigade passes a late-bound driver plus the merged anims. setupDance runs later and fills in `env.danceState.driver`. → Any engine wiring of a director feature that arrives after the brigade.
- **A driver that returns `null` makes the director skip its "breathing hold" fallback, so the rat freezes in its recipe pose.** → The bridge's driver returns an `idle_breathe` layer when there's no plan, and swaps any layer whose clip the rigs lack for idle. Otherwise the weights sum to 0 and the rat snaps to the bind pose. → Degradation when rat_dances.glb or dance.js is missing.
- **Under `?t=` the brigade only calls `director.setTime` when t changes.** → After building the plan in `?song=` mode, setupDance calls `director.setTime(time.t)` again so the rendered frame carries the dance. It calls it once before that too, so `danceData()` reads the frozen recipe layout. → Any late hook into a frozen director.
- **The record player root sits under the glTF scene node.** `createRecordPlayer().object` already has a parent, so `if (!obj.parent) scene.add(obj)` silently never adds it. → Walk up to the top ancestor and add that. → Any glb whose named root isn't the scene root.
- **The live clock is mutated in place.** `enterDance(clock)` keeps the object reference for the whole break. After the needle lifts, `liveClock.t` keeps advancing for 1.5 s so the fade-out (DANCE_FADE = 1 s) isn't a frozen pose.
- **Stop seeks the song to 0** (music.js `stop()`), so each new needle drop starts at song t = 0 and the plan is rebuilt from where the rats are right then.
- **Not wired yet:** the pose's `joined` (the napper wake-up ramp). The director blends only by its own fade weight, so `joined` needs a director change (the animation track's call).
- **Rest check:** rat_dances.glb's rest matches rat.glb, but rat_anims.glb's doesn't (max TRS diff about 1.3 on the engine branch). That's why the dance clips are retargeted dance → anims-skeleton → rat, instead of being appended raw.

## Perf (SwiftShader, so correctness only)
- `createDance` plan build takes about 0.6 s with 8 rats on SwiftShader, once per needle drop, inside the frame after the click. On a real GPU machine it should take about 50–100 ms. If that's a visible hitch, prebuild a plan from the current layout on pointerenter over the record player.

## Tests and shots
- `node tools/web/test_dance.mjs [outdir] [--rats 8 --quality low --cam wide]` injects a fake `window.YT`, clicks the record player, and asserts: playing, `director.dancing`, recipe time frozen, `dance_*` clip active; then on the second click: off, exit, recipe time advancing again. It takes about 2.5 min on SwiftShader.
- `docs/shots/engine-dance/`: `?song=30/107/250` at `t = song + 20`, `quality=low&rats=10`, default and wide cams.

- **The brigade hook as a patch:** `docs/agent-notes/engine-dance-brigade.patch`. Apply it with `git apply docs/agent-notes/engine-dance-brigade.patch`. The engine lead integrates it, because brigade.js is not owned by this unit.

## Milestone 3 (after merging claude/kitchen-engine with the brigade hook)
- **Order on the needle drop (SPEC §23a):** `createDance` runs BEFORE `enterDance`, from `danceData()`, which already parks held tools in front of their rat. The driver is never nulled. After the lift, `liveClock` keeps advancing for 1.5 s while the director blends home. Buffering (`state === "loading"`) never toggles enter/exit. The bridge also passes `docs/contracts/character.json` (footprint) and `?offset=`.
- **`tools/web/test_dance_edges.mjs`:** on a frozen page, it drives a break by hand through `window.__dance.test.{enter(songT), step(dt), exit()}`. While `manual` is set, the live music logic in update() stands aside. It steps `director.update(1/30)` across the drop and the lift for every rat.
  - Measured with `--rats 8`: before 0.92 cm/frame; enter 0.000 (no pop at the drop); dance 1.0; **exit 2.04 cm/frame** (cracker_2, 19 frames after the lift, about 0.65 s into the director's 1 s danceFade).
  - Identical at song t = 12 and t = 110, so the cause is the director's blend plus the separation push between the pair, not the dance distance. The fix belongs in the director: scale `separate()` by (1 − dw), or make the fade length depend on distance.
  - At 75 % through the break, every rat is on a `dance_*` clip. Recipe time is frozen during the break (41.0 → 41.0) and resumes after it (→ 45.0).
- **`check_scene.mjs --extra "&song=60"`:** no overlapping or stacked rats during the dance. It fails on things the dance doesn't cause:
  - load-time `missing rat` warnings (the low-tier roster has 10 rats) and director `no free spot` warnings
  - `blancher` "float" at y 0.955: animation.json gives the x 1.05–1.8 counter span top 0.955, but the geometry is 0.92. Same without the dance.
  - The only dance-triggered warnings are 2 × `[director] place 'small_board'/'ladle_spot' … using fallback`, which `danceData()` emits because it resolves every cfg place.
- **Floating strainer and the utensil through the counter front** in the shots: both are present at the same recipe moment without the dance (`m3_nodance_t20_same_recipe_moment.jpg`), so they're props/recipe state, not the break.

## Milestone 4: why the dance looked small
- **Not stale files, not the driver.** The dance runtime files are byte-identical to the dance tip (ec8eb17). choreo, character and meta are all non-null. roster = danceData().rats = plan.ids = 25. At song 250, `rigs[id].current === pose.info.clip` and the root error is 0 for every rat (`tools/web/dance_log.mjs`, `docs/shots/engine-dance/dance_log_song250_rats25.json`).
- **The planner restages from the in-engine danceData:** conga with 4 rats instead of 12, "peak A front line: 0 rats", apex 3 rats. Inputs dumped to `docs/shots/engine-dance/danceData_engine_rats25.json` (13 surfaces, 27 prop col_ obstacles) for the dance lead.
- **Most of the "small" look in the earlier shots was `?rats=8/10`.** Shoot with `rats=25` (the low tier otherwise caps at 10).
- `check_scene --times 127,270 --extra "&song=107"` with 25 rats: no overlapping or stacked rats during the break. Remaining issues: blancher and noodle_cook float (animation.json's 0.955 span vs 0.92 geometry), porter_a/porter_b have no support at their frozen recipe spots (z −1.12; y 1.08 z +0.55), plus director warnings (no free spot, 2 × place fallback).
