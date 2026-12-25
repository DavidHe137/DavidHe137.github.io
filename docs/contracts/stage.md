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
| Walks | go round things and round rats (also those that will come by), wait until the way is free, step back from the work before turning. The step back is looked at like any other: nobody backs into somebody or into what stands behind. Two who are too close as one sets off may only get further apart. A way over a tail costs as much as a detour, and one on which the nose comes over a bowl is taken only if every other is a second longer |
| Tails | wherever a rat stays for a while, a lane for its tail is looked for before the round begins (`tails.js`): beside the things that lie there, out of the ways of the others, not over an edge it need not hang over, without a sharp bend. Whoever walks goes round the tail of a rat that stands (`TAIL` in `stage.js`: it costs as much as a detour, it is no wall) |
| Waiting | a rat that waits longer than 4 s grooms, scratches, sniffs the air or naps by itself (seeded). At a bowl or pan it waits on its haunches |
| Heads, hops, reach | the head is lifted out of a bowl, pot, tomato or standing sticks in front of it; paws that have to reach further take the back along; no rat sits up beneath a shelf |

## Who gives way to whom (`director.js`, `rig.js`)

Every contact has one side that is fixed and one that follows, decided here and nowhere else, so that a new scene cannot get it wrong:

| | fixed | follows |
|---|---|---|
| taking a tool | the tool stays where it lies | the paws go to it (over the rim, if it stands in a vessel); only when they have it does it move (`REACH`) |
| holding a tool | the paws keep their places in the tool's own frame | the paws' targets come from the tool, wherever it goes; it turns about the paws, not about its own end; from one hold to the next the paws slide along it |
| a staff (`"staff": true`: chopsticks) | the paws' height | it is held wherever along its length they are, stands on its lower end at their feet, and is lifted over the rim of a bowl as its holder comes up to it (`rims` in stage.json: [radius, height]; put away, it stands in a cup, `stick_post`, not loose among the eggs) |
| paws against its own body | the body | paws and forearms lie against the skin, measured from the mesh (`own.shells`); if they are on a tool, the head gives way instead |
| tail against things | the thing | the tail lies beside it, at its real width at the height of the tail (`prof`), round its corners, over what lies flat, and hangs outside the rim |
| a tail and its lane | the lane (`tails.js`, kept in `stage.ways.json`) | the tail is drawn onto it once the rat stands there (`setTailWay`); on the way there it drags behind. No joint bends more than `FOLD` |
| a bite | the food in the bowl | the paws go into the bowl on the rat's own side, only as far as the arms reach, and bring a noodle, a lump of egg or a piece of tomato to the mouth (`bites.js`, during `eat` and `eat_b`) |
| a tool that lies down | the ground, a rim | it tips until both of its ends rest on something (`layOn`); a ladle lies on its cup and the end of its handle |
| a paw on what it holds | the place and the angle of the paw (`putPaw`) | palm against the side of the handle it is on, fingers round it (`setGrasp`); under a heap the palm is up; with `spread` one paw is ahead of the other. The wrist, the elbow, the lean of the back and the turn of the chest follow from that |
| two rats at one bowl | the bowl | each paw goes to the nearest point of the outside of the bowl (`onShell`), never through the rim |
| an egg knocked on a rim | the rim | the egg stops against it (`offRim`) and opens as it hits |
| a bundle handed over (dry noodles) | the bundle | whoever is given it takes it the way it lies; it is not turned end for end |
| one tail and another | the tail of the rat that comes first in the list | the later one lies over it |
| an elbow | its own chest | if the paw has to stay on a handle, the elbow swings out of the chest (`own.swing`) |
| paws on the floor | the floor | the clips are put right as they are loaded: `tuckFeet` (feet under the hips, not in front of them), `plantPaws` (front paws of all clips on four feet, hind feet of all clips upright). While it plays: an elbow too near the floor swings up, the paw stays down; a leg never reaches for a footprint more than 2 cm away |
| an elbow, a knee | the side it is on | `twoBoneIK` keeps the bend on the side where it is |
| food that falls | the vessel | it lands inside (`insideOf`), food that is tipped slides over the lip (`tip`, `over`, `delay`) |
| effects | what was let go, poured or cracked | splashes, drips and steam start from that thing (`at: {"real": ...}` in fx.json), not from a place in a table |

## Units and headings

Metres, y up. x to the right, z towards the camera (the counter is x -2.05..1.05, z -0.64..0, top y 0.92). `face`/`yaw` in degrees:
0 looks at the camera (+z), 90 right (+x), 180 at the wall, 270 or -90 left. A rat is a capsule 6.8 cm wide from 7 cm behind
its spot to 6.2 cm before it on all fours, 1.6 cm before it on its haunches. Two rats side by side need 7 cm.
Heights: counter 0.92, tomato board 0.958 (x 0.39..0.76, z -0.36..0), scallion board 0.932, matchbox 0.964, cooks' crate 0.9876.
The front lane (z about -0.075) and the lane behind (z about -0.42) are the ways along the counter.

## Files

`places`: `{name: {at: [x, y, z], yaw?}}`. A rat's home (`p_<rat>`) is where it is at second 0. `objects`: `{id, type, state, at: place | [x,y,z] | {in, slot} | "auto" | "hand" | {lean: pan}}`
("auto": lying ready where its first user will take it). The height of a place is that of the ground under it; a place on
something uneven says it itself (`"y": 0.9546`: the pot stands on the knobs of the bars, not on the bar under its middle).
Other keys of an object: `rim`, `staff`, `tilt`, `size` ([how big, about which point of its length]: a ladle made for a rat, not one three times as long as the cook), `layRoll` (degrees about its long axis when it is laid down: the ladle lies on its cup and the end of its handle), `level` (a handful: a heap of cut leaves, carried flat with the paws under it), `slip` ([x, y, z] in the tool's own frame: how far it is pushed along through the paws; the spot of a crew step moves with it), `spread` (how far apart the paws are along the handle), `holdZ`, `holdY` (where it is carried before the chest), `restUpright`. `tasks`: `{id, at?: second, after?: [task or cue ids], steps: [...]}`. Steps
of one task follow each other; tasks run side by side, a rat does one step at a time in the order of time. Any step can have
`after: cue or task (or a list)`, `at0: earliest second`, `as: cue name`.

## Steps

| step | |
|---|---|
| `{rat, go: place, face?}` | walk there |
| `{rat, stepBack: m, side?: deg, clip?, past?: [things]}` | back from its work, still facing it, or with less than 0 straight up to it (`past`: what it may touch there; `clip: "carry_pair"`: on two legs, when there is something under its nose) |
| `{rat, do: clip, on?: thing, at?: place, face?, loops? \| for?, look?, back?}` | a clip, at the spot that its station asks for |
| `{crew: [lead, partner], do: {lead, partner}, on, face, tool?, grips?, loops?, keep?, lean?, to?, level?, partnerAt?: [left, back], gap?}` | two rats at one thing; the partner's spot comes from the lead's clip. `level`: the height they stand at if the thing lies on something. `tool`: goes into the lead's paws by the clip; afterwards it lies where the clip leaves it, or `to` a place, `lean`s in a pan, `keep: "ready"` stays in the paws in the pose of the clip, `keep: true` is held before the chest |
| `{rat, pick: thing, face?, raise?}`, `{rat, put: thing, to: place \| {in, slot}, face?, yaw?}` | bend down and take it, set it down. `raise: seconds`: something long only goes up once its holder has straightened up. Serving bowls are not lifted but pushed (`push` on the object) |
| `{give: thing, from, to}` | hand over, both on the same floor. From one floor to another a long thing is not handed over (the one above bows into it): `put` it on the edge of the higher floor, and the other one takes it with `pick` |
| `{swing: bowl, crew: [a, b], from?, face, at \| down: place, way?, wayIn?}` | two rats side by side lift a big bowl and turn round with it; `down`: set it down there. `swing: ""`: they turn without anything. `helpers: [rat]`: more paws on the rim. `by: [x, z]`: the way bulges by that much in the middle. `rest: [x0, x1, z0, z1]`: over this top it is slid along, not carried |
| `{rat, turn: clip, tau, face, with?: tool}` | keeps the pose of a clip and turns with what it holds |
| `{roll: thing, rat, to}`, `{slide: thing, rat, to}` | push it along the counter |
| `{drop: thing, into: container, slot \| to: place, rat, on: event \| "now", arc?, dur?, far?, slotRot?}` | lets go of it (at most 16 cm away). With `lift: metres` it is not let go but set down: up, across and down into the slot, the paws staying on it (the chopsticks, back among the eggs). A tool that somebody holds is never let fall: the paws lay it into its slot |
| `{split: egg, part, to: partner, rat, on, delay?}` | one half to the partner |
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
`node tools/test_checker.mjs` checks the checker: it plants faults in the running kitchen, one at a time (a handle through a head, a bowl a centimetre in the air, a rat in another), and fails if one is not reported, or is reported when it is not there. A fault that somebody sees and the checker does not is planted there first; then the checker learns it.
`node tools/check_stage.mjs` checks the whole round with several pages at once (about a minute) and fails on any fault.
`node tools/check_room.mjs` does the same for everything that stands still: each separate piece of every mesh must rest on or hang from something, stand in nothing,
and share no face with a neighbour (that flickers). What it finds is put right in `src/world/settle.js` (single pieces) or `MOVED` in `src/world/props.js` (whole things).
What is meant to touch is listed, each with its reason, in `tools/check/allow.json`.
Things look as if they float when no dark line meets them, however exactly they stand: `src/engine/contact.js` draws that line on the counter, the tomato board and
the top of everything the cooks stand on (`STANDS`). A new stand belongs in that list.
`node tools/test_checker.mjs` plants one fault after the other in the running kitchen and looks whether the check finds it. Whenever somebody sees a fault that the check did
not report: plant it there first, then teach the check.
If a plan takes much longer than half a minute: `plan --slow 1` names the step that takes the time, `plan --trace step#n` says who is in whose way, and by how much.
Sizes of things are exact (measured from the mesh, `measure` in `director.js`); after a change to a stand or a prop that stands still: `node tools/stage_collision.mjs`,
then `node tools/stage_ways.mjs`, then `node tools/build.mjs`.
In this order: plan has no problems, check has no faults, then look at the pictures from two sides: do the paws have hold of the thing, does the
rat look at what it does, can one see what is going on?

Kinds of fault: `stuck` (two things at rest whose surfaces cross along a seam that goes up and down: a crate through the wall of a bowl, a candle in a
board. A measure of depth does not see that, the walls are thinner than what it tolerates), `through` (the same for what moves), `self` (its paws in its own head or body), `tail`,
`support` (it would tip over), `rat_prop`, `rat_rat`, `prop_prop`, `held_vs_holder`, `held_vs_surface` (one mesh inside another, how deep), `rest` (a thing lies on nothing, or over an
edge), `grip` (nobody's paws at a thing that is carried), `balance` (nobody could carry it like that: its weight is more than 45 mm
beside the paws that hold it, and it lies on nothing else either), `reach` (a paw stops more than a centimetre short of what it reaches for, for longer than a hand-over takes), `jump` (more than 6 cm in one frame), `hover` (paws that hang above the floor: 2 mm is enough), `rump` (hips past the edge of the stand), `legs` (a hind leg pulled straight),
`neck` (a head turned too far), `fold` (a tail with a corner in it), `tread` (a paw put down on somebody's tail), `adrift` (a thing that moves with no paw within 13 mm of it), `foot`, `rat_float`, `rat_sunk`. What may touch is in `tools/check/allow.json`, with the reason.

## Several at once

Every station is a file of its own, so six can be worked on side by side: one git worktree and one page (`STAGE_PORT`) per station, cues as the
only thing they share. `.claude/workflows/kitchen-stations.js` hands each owner a list of faults; `.claude/workflows/kitchen-review.js` has reviewers
who have never seen the scene look at pictures of the whole round (`node tools/stage.mjs moments <dir>`) and judges with a camera of their own
refute or confirm what they report. Give the review as many `ports` as judges: one page has one camera and one clock (`stage_daemon` answers one request at a time). The round goes: stations, merge, `stage_ways`, `check_stage`, review, and what the review confirms goes back to the owners.

The fixed part of the room (what the .glb files put where) is moved in `MOVED` in `src/world/props.js`, never by hand in several places; afterwards
`node tools/stage_collision.mjs`, then `node tools/stage_ways.mjs`.

What worked with several agents at once: one owner for the engine, one for the scripts, one for the checker, one for the still room, each with a page, a branch and files of
their own. The checker's owner looks for what the checker does not see yet (compare its list with the reviewers' pictures) while the others work through what it does see.
What did not: six people patching the same frames.
