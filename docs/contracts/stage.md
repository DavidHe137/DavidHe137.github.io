# The stage script

`content/scene/stage.json` (floor plan, roster, big things) and `content/scene/stage/<station>.json` (what happens at each
station) say what the sixteen rats do in one round. `src/characters/stage.js` compiles them into who is where when;
`director.js` plays that. **Nothing is ever pushed out of the way**: a thing is where the script puts it, and what cannot be
done is reported as a problem and has to be changed in the script.

## What the compiler guarantees, so a script cannot get it wrong

| | |
|---|---|
| Where a rat stands to work | comes from the clip: every working clip knows where its bowl, board, pan or partner is. `{do, on, face}` has one answer |
| Where a thing is | in exactly one place: lying `at` a place, `in` a container, `held` in paws, or on its way for a fraction of a second. Its height at rest is found from the meshes |
| Hand-overs | both rats stand two holds apart, the thing does not move while it changes paws |
| Walks | go round things and round rats (also those that will come by), wait until the way is free, step back from the work before turning |
| Waiting | a rat that waits longer than 4 s grooms, scratches, sniffs the air or naps by itself (seeded). At a bowl or pan it waits on its haunches |
| Heads, hops, reach | the head is lifted out of a bowl or tomato in front of it; paws that have to reach further take the back along |

## Units and headings

Metres, y up. x to the right, z towards the camera (the counter is x -2.05..1.05, z -0.64..0, top y 0.92). `face`/`yaw` in degrees:
0 looks at the camera (+z), 90 right (+x), 180 at the wall, 270 or -90 left. A rat is a capsule 6.8 cm wide from 7 cm behind
its spot to 6.2 cm before it on all fours, 1.6 cm before it on its haunches. Two rats side by side need 7 cm.
Heights: counter 0.92, tomato board 0.958 (x 0.39..0.76, z -0.36..0), scallion board 0.932, matchbox 0.964, cooks' crate 0.9876.
The front lane (z about -0.075) and the lane behind (z about -0.42) are the ways along the counter.

## Files

`places`: `{name: {at: [x, y, z], yaw?}}`. A rat's home (`p_<rat>`) is where it is at second 0. `objects`: `{id, type, state, at: place | [x,y,z] | {in, slot} | "auto" | "hand" | {lean: pan}}`
("auto": lying ready where its first user will take it). `tasks`: `{id, at?: second, after?: [task or cue ids], steps: [...]}`. Steps
of one task follow each other; tasks run side by side, a rat does one step at a time in the order of time. Any step can have
`after: cue or task (or a list)`, `at0: earliest second`, `as: cue name`.

## Steps

| step | |
|---|---|
| `{rat, go: place, face?}` | walk there |
| `{rat, stepBack: m, side?: deg}` | back from its work, still facing it |
| `{rat, do: clip, on?: thing, at?: place, face?, loops? \| for?, look?, back?}` | a clip, at the spot that its station asks for |
| `{crew: [lead, partner], do: {lead, partner}, on, face, tool?, grips?, loops?, keep?, lean?, to?, level?, partnerAt?: [left, back], gap?}` | two rats at one thing; the partner's spot comes from the lead's clip. `level`: the height they stand at if the thing lies on something. `tool`: goes into the lead's paws by the clip; afterwards it lies where the clip leaves it, or `to` a place, `lean`s in a pan, `keep: "ready"` stays in the paws in the pose of the clip, `keep: true` is held before the chest |
| `{rat, pick: thing, face?}`, `{rat, put: thing, to: place \| {in, slot}, face?, yaw?}` | bend down and take it, set it down. Serving bowls are not lifted but pushed (`push` on the object) |
| `{give: thing, from, to}` | hand over |
| `{swing: bowl, crew: [a, b], from?, face, at \| down: place, way?, wayIn?}` | two rats side by side lift a big bowl and turn round with it; `down`: set it down there. `swing: ""`: they turn without anything |
| `{rat, turn: clip, tau, face, with?: tool}` | keeps the pose of a clip and turns with what it holds |
| `{roll: thing, rat, to}`, `{slide: thing, rat, to}` | push it along the counter |
| `{drop: thing, into: container, slot \| to: place, rat, on: event \| "now", arc?, dur?, far?, slotRot?}` | lets go of it (at most 16 cm away) |
| `{split: egg, part, to: partner, rat, on}` | one half to the partner |
| `{state: thing, is: state, rat?, on?: event, delay?}`, `{fill: vessel, rat, fromLevel?, toLevel?, on, until}` | looks, levels, at an event of that rat's last clip |
| `{rat, wait: s}`, `{sync: [rats]}`, `{cue: name, rats: [...]}` | |

Which thing is `on` for whom, measured from the rat (left, forward; cm): crack_lead bowl 3.8, 13 · whisk_lead bowl 4.2, 10 · pinch bowl 0, 10
salt 8.2, 1.2 · slice_lead bunch -12.5, 11 · wedge_lead tomato 3.7, 8.8 · peel_tug tomato 0, 5.3 · drop_in, noodle_stir_lead pot 0, 15.5 ·
portion_lead colander 9.1, 23.3 bowl -9.1, 23.3 · wok_* wok 0, 17.6 · ladle_lead wok 0, 17 · ladle_pour_lead bowl 0, 27.5 · sprinkle bowl 0, 11 dish 6, 2.2 ·
eat, eat_b, eat_c bowl 0, 10.5 · scrub 0, 13.3 · dry 0, 12.5. Partners of slice, wok, whisk, crack: see `partnerAt` of the clip (`node tools/stage.mjs eval '(d)=>JSON.stringify(d.stage.meta.whisk_lead)'`).

Clips that keep the nose over the feet (fine next to things): reared_idle, sniff_air, groom_face, groom_belly, groom_flank_L/R, carry_pair, whisk_partner,
wok_*_partner, wok_hold. Clips that reach forward on all fours: fours_idle, scratch_L/R, stretch (4 cm more), nap, sniff, egg_roll, quad_walk.
Clips by name: `node tools/stage.mjs eval '(d)=>Object.keys(d.stage.meta).join(" ")'`.

## Working on it

`node tools/stage.mjs` (its first lines list the commands): `plan` compiles the files on disk in 3 s and says what cannot be done; `check` plays a stretch
of time and measures the real, skinned meshes against each other; `shot` takes pictures; `map` draws the floor; `does` lists what a rat does.
`node tools/check_stage.mjs` checks the whole round with several pages at once (about a minute) and fails on any fault.
In this order: plan has no problems, check has no faults, then look at the pictures from two sides: do the paws have hold of the thing, does the
rat look at what it does, can one see what is going on?

Kinds of fault: `rat_prop`, `rat_rat`, `prop_prop`, `held_vs_holder`, `held_vs_surface` (one mesh inside another, how deep), `rest` (a thing lies on nothing, or over an
edge), `grip` (nobody's paws at a thing that is carried), `jump` (more than 6 cm in one frame), `foot`, `rat_float`, `rat_sunk`. What may touch is in `tools/check/allow.json`, with the reason.

## Several at once

Every station is a file of its own, so six can be worked on side by side: one git worktree and one page (`STAGE_PORT`) per station, cues as the
only thing they share. `.claude/workflows/kitchen-stations.js` hands each owner a list of faults; `.claude/workflows/kitchen-review.js` has reviewers
who have never seen the scene look at pictures of the whole round (`node tools/stage.mjs moments <dir>`) and judges with a camera of their own
refute or confirm what they report. The round goes: stations, merge, `stage_ways`, `check_stage`, review, and what the review confirms goes back to the owners.
