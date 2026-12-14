# Director v2 (phase 2, SPEC §24): notes

Branch `claude/kitchen-v2-director`. Owns `content/scene/animation.json` (+ fragments), `src/characters/director.js`, `rig.js`, `rat.js`, `docs/contracts/animation.md`.

## What changed and why
- **Roster 25 → 16 (§24a).** Cut: reader, washer, dryer, napper, sweeper, lookout, rope_1, rope_2, and whisker (merged: cracker_1 now leads the beat with the seasoner, and does the wok hand-ups the whisker did).
  - Their jobs: washing bowl_1 → scallion_wash + peeler_1; compost to bin → peeler_2 + porter_a (crumb sweeping dropped); bowl_3 restock → scallion_cut + blancher.
  - The sugar jar no longer rides the rope: the object starts at `sugar_landing` on the counter (`objects[].at`), the empty `sugar` task is kept only because `season_taste` lists it in `after`. The `sugar_twine` rope is removed; `fridge_cord` stays.
  - Hovered-poster look-at (`setLookTarget`) went to the reader; it now goes to `cfg.userLookRat` or the first roster rat.
- **Parallel mise en place (§24b).** Three tracks start at t = 0: the pot crew (noodle_cook + blancher fill and carry the pot; was the porters), the porters (fridge → eggs, scallions), the scorer + chopper (fetch their own tomatoes from the fruit bowl; was porter_b after the eggs). The tomato carries to the stage moved out of `blanch` into `stage_tomatoes` (after `score`), so the blancher starts as soon as the pot is on.
  - Effect on the critical path: plate 554 → 460 s, last task 627 → 515 s. Cycle 720 → 535 s.
- **Plan-time gap fill (director `FILL`, cfg.fill = {min, beat}).** After compile, every run of static segments (idle gaps, waits, syncs, the end-of-cycle rest) longer than `min` (6 s) is rewritten in place into beats: watch (fours/reared idle + rig look-at at the nearest busy rat, front cone first), then a move (rear_up → reared_idle look / sniff → settle, or look_around), alternating. Same position, same yaw, same posture at both ends of the run, so it cannot add clipping; a rat with something in its paws only watches. Fill segments carry `fill: true` in `schedule.segments`.
  - No runtime cost beyond more LOOK entries and segments (binary-searched).

## Measuring
- `node tools/web/busy_table.mjs --out docs/shots/director/busy.json --md docs/shots/director/busy.md` (≈1 min, SwiftShader). Static = idle segments or fours_idle/idle/reared_idle/idle_breathe. Work = authored recipe acts and walks; fill = the plan-time beats.

## Gotchas
- `runTask` warns on an `after` id that no longer exists (startOf filters unknown ids, runTask does not). Keep an empty task rather than deleting an id other fragments depend on.
- Fragments replace base tasks by id; the household fragment's `open_fridge` overrides the base one (it carries the door drive). Edit the fragment.
- `postureOf(clip)` defaults to "reared" for clips without meta posture (idle, sniff, look_around) when the library is quadruped. A fill must end in the posture the run started in, or the next authored act's rear_up/settle (inserted at compile time) is wrong.
- JSON fragments have different formatting (tomato.json is ASCII-escaped, no trailing newline). Round-trip with the same `json.dumps` options to keep diffs small.
