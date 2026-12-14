# QA contract (SPEC §24c, §25a, §25f)

Owner: QA track. Files: `tools/web/audit*.mjs`, `tools/web/audit_allow.json`, `tools/web/check_scene.mjs`, `docs/shots/qa/`, this file, `docs/agent-notes/qa.md`.

## Run it

```
node tools/web/audit.mjs --label <name>                       # this checkout, full cycle
git worktree add ../wt origin/<branch>
node tools/web/audit.mjs --root ../wt --label <name>          # another branch (in-page code served from this checkout)
node tools/web/audit.mjs --t0 100 --t1 140 --phases geo       # quick slice, geometry only
```
Options: `--step 2` (s), `--workers 2`, `--shotEvery 8`, `--cams default,counter`, `--flicker 60,300,600`, `--closeups 30`, `--phases geo,render,budget,scenarios`, `--quality low`, `--extra "&foo=1"`, `--t1 auto` (= `director.duration`).
Output in `docs/shots/qa/<label>/`: `report.md` (start here), `audit.json` (issue groups, budget, flicker series), `audit_raw.json` (every record, git-ignored), `sheet_<cam>_NN.jpg` contact sheets, `issues/NN_*.jpg` close-ups with a magenta ring on the worst point. Exit code 1 if any non-allowlisted issue, director warning or budget breach remains. ~20–25 min on the 720 s cycle in SwiftShader (4 cores).

## What it checks

Phase **geo** (W pages, `?batch=0&post=0`, every `step` s; in-page half `audit_page.mjs`):
| kind | meaning |
|---|---|
| `rat_prop`, `prop_prop`, `rat_rat` | mesh interpenetration deeper than 4 mm (BVH `bvhcast` exact tri-tri, then depth = max distance of one mesh's vertices inside the other: closest point + face normal **and** ray parity on 3 axes). Rats are baked per sample with `StaticGeometryGenerator`, whisker triangles dropped. `bone` = nearest rat bone to the deepest point. |
| `held_vs_holder` | an object held/carried by a rat penetrates that rat outside its paw region (14 mm around hand/prop/finger bones) |
| `held_vs_surface` | an object that has holders penetrates anything else |
| `rat_sunk`, `rat_float`, `no_support` | check_scene support raycast (static meshes + resting objects); exempt `stateOf(id).airborne` / `.inside` |
| `rat_stacked`, `rat_overlap` | capsule test from check_scene |
| `obj_float`, `obj_no_support` | object in an `at` interval with a > 8 mm gap under its bbox / nothing under it |
| `outside_set`, `nan_position` | rat or object centre outside the kitchen.glb bounds (+5 cm) or NaN |
| `teleport` | object moved > 3 cm between samples with no moving interval (held/carried/path/…) overlapping |
| `rat_jump` | rat moved faster than 0.6 m/s between samples while not hopping |
| `long_idle` | a rat in an `idle` clip for > 20 s (§24b) |
| `static_prop_prop`, `zfight_hint` | once: static props vs props/kitchen; coplanar same-facing faces of different materials (z-fighting) |
| `visible_template` | a `dyn_*` source node is visible (director should hide its templates) |

Allowed by construction: food/objects inside their container (`in` intervals, transitively), paws on a held object. Everything else goes in `tools/web/audit_allow.json` as `{a, b, kind, reason}` (regexes against entity ids such as `rat:chef`, `obj:wok`, `prop:prop_board`, `kitchen`); entries without a reason are ignored.

`conf: verify` marks pairs where one side is a merged dressing/room mesh (not a closed solid), so "inside" can be a false positive: check the close-up first.

Phase **render** (production settings, 480x300): contact sheets for each camera every `shotEvery` s; a per-frame `readPixels` hook after `post.render` flags `black_frame` and `black_block` (16 px blocks ≥ 90 % exact black next to lit blocks); `flicker` probes render 24 consecutive frames at fixed t (frozen, then live time) and flag window-region blocks that jump > max(30, 3× local spread) from their neighbours' median.

Phase **budget** (§25a; default quality, 1280x800, default cam): bytes over the wire (CDP `Network.loadingFinished`, uncompressed local server, so an upper bound), draw calls, `renderer.info.programs.length`, triangles, the `[load]` line. Limits 5 MB / 150 / 30 / 300k.

Phase **scenarios** (§25f): needle drop at 45 % of the cycle (`?t=T&song=0`), sampled through 60 s of the break with the same gates (kinds prefixed `needle:`). Pokes run once a `director.poke(id)` API exists (not yet on any branch).

## What it consumes
`window.__ready`, `window.__seek(t, frames)`, `window.__engine` (`scene`, `director`, `propsApi.object`, `renderer`, `post.render`, `time`, `camera`), `director.{rats, ratObjects, rigs[id].bone(name), objects[id].holder, schedule.objects, stateOf, duration, recipeTime}`, `CameraRig.active.set(pose)` and `BOOKMARKS` from `/src/engine/camera.js`, kitchen mesh names (`kitchen_counter*`, `kitchen_glass`), `?batch=0`, `?song=`.
If the director moves to a baked table (§25d), the audit still samples the live page at the table's times; a data-only pass over the shipped table is the cheaper next step.
