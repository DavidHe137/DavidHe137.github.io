# Animation unit `eggs` — agent notes (§22)

Clips: `tools/blender/anim_clips_eggs.py` (crack, toss, whisk, pinch). Data: `content/scene/animation/eggs.json`.
Preview: `tools/web/anim_eggs_sheet.html` (anim_sheet + the egg station with real props and the egg parts logic). Director cam `eggs` added to `anim_director.html`. Shots: `docs/shots/animation/eggs/`.

## Real prop numbers (props.glb @ origin/claude/kitchen-props 9206251, probed with anim_probe.html)
- `dyn_egg` 44 x 57 mm, origin = centre of mass, +Y = long axis (blunt up). Children `state_whole`, `state_cracked`.
- `dyn_egg_shell_a` (blunt half, mesh flipped: opening +Y), `dyn_egg_shell_b` (pointed half, opening +Y). In the egg's frame: a = rotate 180° about X, then +0.016 Y; b = −0.016 Y. These reproduce the closed egg.
- `prop_egg_bowl` at (0.42, 0.92, −0.25): rim radius 0.0705, rim 0.062 above the counter, fill 0.035 at 4 eggs, `state_raw` / `state_beaten` children with a `level` morph.
- `prop_compost` (0.06, 0.92, −0.5), rim ≈0.065, `socket_compost_drop`. `prop_salt` (0.92, 0.92, −0.55), a pinch bowl r 0.045, h 0.044, salt top ≈0.024.
- `dyn_chopsticks`: origin = props' grip, 7.5 cm from the top; tips at +Z 0.155 (`socket_tip`).
- No `socket_egg_bowl` exists; places resolve through `node: prop_egg_bowl` instead.

## Roadblocks → workarounds
- **The egg is the size of the rat's head and the arms reach 0.038 m.** One-handed holding or splitting the egg along its long axis is impossible. → The rat hugs the egg upright against its tummy with a palm on each flank; the crack is a bonk of the flank on the rim; the split lifts the blunt top off like a lid (R) while L cradles the bottom half and pours from it; then L re-caps the empty shell (`nest`) so the toss is two-handed. Where: crack, toss.
- **Grip offsets are in the tool rotation's armature axes**, not TOOL_F0: +X = the rat's LEFT, −Y = forward. My first pass put the right hand on the left flank (crossed arms, 2–3× over-reach). The knife's L grip (0, +0.024, 0) is "behind" for that reason.
- **Leaving / rejoining a grip without a pop:** `grip_pose(c, side, fr)` reads the rig's rest data (`bpy` armature is already loaded when anim_build calls the clip fns) and returns the exact wrist + hand delta the grip solve would produce; key `arm.L`/`hand.L` with it at the hand-off frame and step `gripw.L`. Exact both ways.
- **The big head/muzzle (to −0.076 m at z 0.12) swallows anything held at chest height when the trunk bows.** A 25–30° hip bow put the muzzle through the egg and into the bowl. → Bow ≤ 11° at the hips, the knees dip instead, head pitched back −14…−24° and turned 12–26° left so the egg works beside the muzzle (egg 4 mm to the rat's right). Same for the toss wind-up and the pinch stoop (side-bend, not forward flex).
- **Chopsticks through the head:** the pair continues 0.11 m past the hand. → Hand at x −0.032 (well right), tips at x +0.010, so the top end leans out to the right. The rat holds the pair `CHOP_SLIDE` (derived, ≈4.5 cm) toward the tips from the props' grip: the director needs nothing for this, the grip offset puts the object origin behind the hand.
- **Reach checking:** `scratchpad/reach.py` pattern: monkeypatch `anim_lib.Pose.solve_chain` to record |target − shoulder| / (l1 + l2) per frame. Anything > 1.04 means the hand stops short of its prop. Worth promoting to anim_lib as a build-time warning.
- **anim_sheet.html is stale against director.js** (`D.makeStandIns` no longer exists) and rat.js fur crashes on the current rat.glb (`fur.js:334 getX`). → my sheet uses a Proxy over `D.standIn` and is run without `ratjs`. It also sets `__ready` on errors so shoot.mjs doesn't wait 4 min.
- **Station collision in the base data:** the props track put the egg bowl at (0.42, −0.25), where the base roster has `scorer` (0.45, −0.30), `porter_a` (0.33, −0.24), `porter_b` (0.39, −0.34), `peeler_1` (0.66, −0.32) and `reader` (0.52, −0.42). The scorer stands inside the bowl. Reported to the lead.

## Director requests (lead-owned), see the milestone messages
1. Upright mapping for held food/containers (egg, egg shells, salt bowl): dyn +Y → tool +Z (TOOL_AXES). My tool frames assume it.
2. Egg parts: `split` → part b rigid on prop.L from its pose at the event; `nest` → part b back on the tool frame (canonical). Reference implementation in anim_eggs_sheet.html (`egg.offB`).
3. `move` from a held object starts at the object's world pose (hand), not the rat root; optional `arc` height.
4. `show` alias for adopted state children (raw1..raw4 → state_raw) so the bowl level can rise per egg.
5. Blend a held object's tool-relative transform over the crossfade when a clip with a `tool` track starts/ends (take/carry_front → crack pops ~2.6 cm otherwise). Better: per-object `pickClip`/`carryClip` so eggs can use egg-specific take/carry clips.

## Tuned values
- CRACK_D 0.13, WHISK_D 0.10, PINCH_D 0.099, SALT_AT (0.096, −0.030) rat-local. Hit at f23 (broken tangent), split f40, drop f49, nest f70 of 84.
- Whisk loop 52 f: strokes of 7/6/7/6 f (radii 2.4/2.0/2.5/1.9 cm), accent 14 f (3.0 cm, tips lift 1 cm), recovery 12 f. Body channels are functions of the tip position with lags 0.5–3.5 f; tail samples the tip 3 f late, opposite sign.

## Critic prompts
- Tell critics the rat is untextured, props are real models, grid 1 cm, trails are hands/head/toe, plus one line per clip of intent. Ask for WEIGHT/CONTACT/TIMING/APPEAL and ≤6 flaws with frame, view, fix.
