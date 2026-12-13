# Animation, noodles unit: agent notes (§22)

> **The rat changed (§20b, 2026-12-13).** The rats are now chubby quadrupeds that rear up and work with both paws together; big tools are crew jobs. The clips were re-authored in `anim_clips_noodles.py` (v2). The upright pass is kept as `anim_noodles_upright_v1.py` for reference. Its lessons about props crossing the head still apply in spirit. The sections below marked "(v1)" describe the upright rig.

## v2 (rat v2, reared/crew)
- **Measurements (rat_v2.glb, reared neutral via Body.rear):**
  - hips at y +0.036, chest (0, 0.028, 0.084), shoulder joint (±0.015, 0.014, 0.086);
  - paws at about (±0.008, −0.015, 0.080) when upright;
  - front limb 0.031, hind 0.046;
  - nose tip (0, −0.026, 0.102), eyes z 0.113.
  - **The paws reach only ~1.5 cm ahead of the root.** Anything forward has to come from the spine.
- **Reach assist (`reach_assist`) is how v2 clips land on props.** Per sampled frame (every 3 f) it searches extra forward lean (0–50°, spine/neck aims pitched about X) and hip lift (0–1.2 cm, with heel roll), so both paws reach their IK targets. It smooths the result, keys it, and layers it on all clips through `_assisted()`. The head aim is left alone, so the gaze holds. The checker (`-- --check`) then reports what's left. Typical result: misses go from 30–60 mm to under 3 mm.
- **One rat, one grip.** Two grips 6 cm apart on a long tool can't both be held by one reared rat, so both paws go on one grip at ±8 mm in tool X. The partner takes a farther grip (stir/portion grip 3, ladle grip 3, knife brace_spine).
- **TOOL_AXES point mapping:** a dyn point (x, y, z) sits at (x, −z, y) in the tool frame at rotation 0. dyn x maps straight to the armature x (the rat's left), so the right paw gets −x. (I had the sign flipped once; the checker caught it.)
- **Rim heights against v2 reach:** the pot rim is 0.171 (the tin-can stand puts it at 0.085, OK), the wok rim 0.121 above the deck (needs a ~4.6 cm riser for the ladle crew), the colander rim 0.086 (the plater stands with its belly at the rim), and the pot handle bar 0.128 (porter steps need ~7 cm: requested).
- **Lead's anim_sheet reads `meta.pot.center`.** My station extras are named `potStation` so the shared sheet doesn't crash.
- **Plating layout:** the moved bread took (0.16, −0.13). A search over the props footprints gives `plating` = (−0.60, −0.45) with plater yaws 30/70/110°.


Scope: scallions (rinse, slice), noodles (drop_in, noodle_stir), the drain (tip_pot_a/b), plating (portion, ladle, ladle_pour, sprinkle_pinch, sprinkle).
Files: `tools/blender/anim_clips_noodles.py` (clips plus a reach/collision checker), `content/scene/animation/noodles.json` (fragment), and the `tools/web/anim_noodles_*.html` previews (sheet, director, probe, meshes).

## Measured geometry (props.glb @ origin/claude/kitchen-props 9206251, kitchen.glb)
- Real rig (rat.glb): the shoulder joint (upper_arm head) is at (±0.0165, 0.002, 0.095), and the wrist reaches only **0.038** from it (upper arm 0.0195 + forearm 0.0185). The prop bone sits 0.0055 beyond the wrist. Eyes are at z 0.14, the nose tip at (0, −0.0575, 0.128), and the head sphere is about r 0.03 around (0, −0.008, 0.142). When standing, the hands top out at about z 0.133 (0.14 on the toes). Leaning lowers the shoulders: a 20° hip flex drops them about 1 cm.
- prop_pot: body r 0.108, h 0.171. Loop handles run along local X (|x| 0.106–0.151, y 0.095–0.159), with the grip bar at about (±0.145, 0.128). The full water surface is at 0.127.
- prop_colander: r 0.115, rim 0.086, foot r 0.06. Handles run along X at 0.105–0.131.
- dyn_chopsticks_long: the grip is at the origin and the tip at +0.25 Z. **The butt extends 0.12 behind the grip.** dyn_ladle: the cup centre is at z 0.20, y −0.07 (below the handle axis). dyn_knife: the tip is at 0.086, the edge 0.018 below the axis, and the handle 0.048 behind the grip.
- Kitchen: the faucet stream mesh (kitchen_counter_6) is at x −1.576, z −0.29, falling from y 1.148. The sink basin spans x −1.861..−1.299, z −0.521..−0.099, with its bottom at 0.668.
- prop_wok: the rim is 0.121 above the range deck, with a 0.28 diameter.

## Roadblocks → workarounds
- **The pot is as tall as the rat (rim 0.171 above its base).** From the deck nobody can see into it, drop noodles in, stir or reach the handles. → noodle_cook works from a requested stand, `stand_noodle_cook`, with top = rim − 0.085 (the same rule as the chef's crate). The drain porters stand on requested 6 cm steps (`stand_tip_a/b`). Until these props exist, the places fall back to floating y values.
- **Tipping a pot this size about its bottom edge.** A handle at radius 0.168 from the pivot rises about 4 cm and travels about 0.1 m sideways by 33°. → The porters stand a half-travel toward the sink (TIP_XOFF 0.046), so the handle swings past them. The trunk unwinds from a wind-up twist instead of shuffling. TIP_MAX is 33°: water pours from about 22°, and the noodles go at the "release" event.
- **The big head and long muzzle collide with anything held at chest height.** → Keep held tools on the right side of the face: chopstick and ladle grips at x ≈ −0.034, yawed 9–20° toward the centre so the butt or handle passes behind and right of the head. The checker measures the clearance between the tool segment and the head and muzzle spheres (`head-clear`).
- **Long chopsticks are too long for close work** (the tip lands 0.25 m from the fist). `tool_tip()` lands the tip exactly by sliding the grip back along the aim line. Keep each tip target about 0.22–0.25 m from the hand hint, or the grip slides out of reach. The checker's `need(...)` shows the shoulder→target vector at the worst frame.
- **The director's "both"-hand holds put the object at the hand midpoint with the rat's yaw.** That is fine for the noodle bundle (drop_in). The scallion bunch (rinse) needs a tool frame, so it is picked with hand R: PROP_AXES.scallion plus a stand-in along +Z were requested.
- **pick reads the object position at the rat's own clock.** noodle_cook "picked" the bundle before porter_a had delivered it. → Use `give` (or `sync`) for handoffs.
- **Fragment task order.** New task ids are appended after all the base tasks, so a replaced base task can't depend on a new one ("unknown dependency"). → Merge the extra steps into a replaced task (the bowl ferry lives in `noodles`).
- **anim_sheet.html calls a `makeStandIns()` that director.js no longer has, and `createRat` with fur crashes headless (fur.js getX).** → `anim_noodles_sheet.html` uses `D.standIn()` and `fur: false`.

## Plating layout
The counter is crowded with static dressing. A brute-force search over the plating centre and plater yaws, with obstacles = props.json footprints, found `plating` = (0.16, 0.92, −0.13) with plater yaws 245/300/355° clear of everything except small overlaps (candle, main board corner). The bowls then sit next to eat_center, so the base task's floating "move bowl → eat_center" steps are dropped. All plating places hang off `plating` (ref + offset), so moving the station is a one-line edit.

## Tuned values
- Rinse: stream 0.225 ahead, toes over the lip (root 0.034 behind the lip). Bunch held at its root end with the L hand 0.014–0.03 up the stalks (rub). Shimmy: 6.5-frame period, about 4.6 Hz, decaying; hips lead, chest +1.6 frames, head +2.8, ears +3, tail +2.
- Slice: 7 tap-chops every 6 frames, broken-tangent hits, 3.2 mm marching steps, a claw step every 2 chops, and a feed beat (frames 44–59) that resets the loop.
- noodle_stir: chopsticks pitched −37° ±4 and yawed 20° ±8 over one 29-frame swirl. The lift raises the tips to the surface at pitch −20°.
- Ladle: grip at eye height (z 0.128–0.134) to clear the 0.121 wok rim, single-handed, with the left arm out for balance.

## Review loop: what the critics taught us
- **Round 1 (3a00653): all clips scored 2–6.** The three critics agreed on:
  - the grip at jaw height, with long props passing "through" the head in the side view;
  - the head hiding the hands;
  - a locked lower body and tail, dead holds, and pops between samples;
  - no visible result (splash, steam, food on the tool, falling greens).
- **Sheet artefacts that cost points:**
  - **Aliasing.** A 6-frame chop sampled every 6 frames shows one pose, and a 6.5-frame shimmy looks static. Pick periods that don't divide the sample step (7, 10.5), or use n=12.
  - **The rig's once-clip at t = len reverts to rest.** The pot "jumped". → Sample to len − 0.02.
  - **Static bowl states.** Switch the drawn state at the event.
  - **Camera side.** The default side camera at +X puts right-hand tools behind the head. The page has `right` and `tqr` views; use them for right-hand tool clips.
- **Real head volume (rat.glb):** cranium x ±0.026, y −0.03..+0.025, z 0.10–0.162; muzzle x ±0.013, y −0.08..−0.03, z 0.11–0.15. The first sphere model under-sized the muzzle, so the checker passed props the critics saw through the face. `HEAD_SPHERES` now matches the mesh.
- **Structural:** with a 0.038 reach and rims at 0.12–0.17, a hand clears a rim only at jaw height. Stands fix it: stand_noodle_cook, stand_tip_a/b, stand_ladle. Reported to the lead (alternative: longer arms in §20).

## Critic prompts
Blind, three in parallel. Each gets only the sheet JPEGs, SPEC §1–4 and §18, and one line per clip saying what the action is. Tell them:
- the rat is untextured clay;
- stands not yet built are plain boxes;
- **water, steam and splash FX are a separate layer and not drawn, so don't score their absence** (otherwise every clip loses a point on it);
- each sheet is 10–12 frames, three views, trails and a 1 cm grid.

Ask for WEIGHT, CONTACT, TIMING/SPACING and APPEAL scores, plus 3–5 flaws with frame, view and fix, and say that "8 = feature quality". Varying the persona (critic, veteran animator, strict reviewer) gave consistent scores with different emphasis.
