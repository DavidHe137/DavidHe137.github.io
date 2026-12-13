# Animation unit `eggs` — agent notes (§22)

Shared posture helpers (Body, paws, ears, setup, twitch, tail_aims, Q_tool) now live in the lead-owned `tools/blender/anim_body.py` (hoisted from this module); this module imports them.
Clips: `tools/blender/anim_clips_eggs.py` (§20b: crack_lead, crack_partner, toss, whisk_lead, whisk_partner, pinch, egg_roll). Data: `content/scene/animation/eggs.json`.
Build on the character's quadruped rig: `git show origin/claude/kitchen-character:assets/models/rat.glb > assets/build/ext/rat_v2.glb`, then
`blender -b --factory-startup -P tools/blender/anim_build.py -- --rig assets/build/ext/rat_v2.glb --units quad,eggs --out assets/build/anims_eggs.glb`.
Preview: `tools/web/anim_eggs_sheet.html?clip=crack_lead&rig=1&model=/assets/build/ext/rat_v2.glb&anims=/assets/build/anims_eggs.glb&propsglb=/assets/build/ext/props.glb&trails=0` (no `ratjs`). For `<job>_lead` clips it adds the partner rat at meta.crew.partnerAt playing `<job>_partner`, with its paws IK'd (rig.setHandTarget) onto the egg's blunt end / its half, or onto `socket_grip_2` of the chopsticks: the same thing the director's crew step does. `cy=` moves the camera target height.

## §20b pivot (00:29): the biped clips are gone
The first pass (biped hug/crack/toss/whisk/pinch, commit 5b006bd) is obsolete. Its lessons that still hold are kept below.

## Critic log
- q1 (3 blind critics, 83799c1): crack 4-6, whisk 3-5, toss 5-7, pinch 2-5, egg_roll 3-5. Common notes: egg held at face height instead of ON the rim, no visible bonk, bowl already had yolks (sheet bug), no yolk drop, chopsticks through heads, static bodies in the whisk, pinch reads as eating (muzzle into the salt bowl), no airborne hop, snout inside the egg in egg_roll.
- q2 fixes: egg rests on the rim (CK_TOP), rises 2.4 cm and bonks (HIT), rests 9 f before the split; empty bowl + falling yolk in the sheet; whisk crew wider (WK_PARTNER 0.078) and body drive x2; pinch head stays up (side-bend stoop, salt nearer), hop with feet lifted 1 cm; toss paws follow the throw; egg_roll nose clears the shell (ROLL_AHEAD 0.108), bigger bob and tail wave.

- q2 (1 blind critic, 7054be4): crack 5/3/4/6, whisk 5/4/4/6, toss 7/6/7/7, pinch 5/5/4/5, egg_roll 4/4/5/4 (W/C/T/A). Not at the ≥8 bar.
- q3 fixes (this commit): crack egg starts clear of the bowl wall (CRACK_EGG 0.045), bonk raise 4 cm, halves end lower/further out; whisk crew faces the bowl (yaw0 4/−5), so the pair clears the faces; pinch hop lifts the body 2.6–3 cm with feet 2 cm off the counter; egg_roll hind feet less far back (the f20 hind-leg crumple came from over-extension) with the quad knee pole.
- Open (next polish): partner paw contact on the egg ends reads weakly in the sheet (the sheet IK is approximate; real contact needs props socket_grip on dyn_egg), no salt particles (stand-in), egg rotation cue in egg_roll, moving holds at the clip ends, chopsticks still graze the lead's ear on the far strokes.

- q4 (§23a clipping cap, 3ff9ccb): crack, whisk and pinch capped at 5 for clipping (heads merging in the crew, halves over the bowl rim, sticks across faces, chest in the salt bowl); toss 6-7, egg_roll 6.
- q5 (a79aa4e): NO confirmed clipping in any clip. crack 6/6/6/7, whisk 5/5/6/6, toss 6/5/7/7, pinch 5/5/4/5, egg_roll 5/4/6/6 (W/C/T/A). Remaining: partner paw on the chopsticks falls short in the sheet (director IK should land it), salt/yolk FX (engine/props via onEvent), pinch hop too small and reach not over the bowl, toss arms freeze after release, egg_roll in-place cycle needs the director push to read.
- Fixes that removed the clipping: crew spacing 7.6 cm (crack) / 8.4 cm (whisk), heads turned slightly apart (yaw0 ∓4), halves held at (0.004, −0.030, 0.071), pinch stoop as a side-bend (lean ≤ 26°, side 22–24°), sprinkle upright (lean 12°).

## §20b roadblocks → workarounds
- **PROP_AXES egg = TOOL_AXES (lead @ ba1ea91)**: the egg node is mapped node +Y → tool +Z. Clips are still authored as if the node sat at identity; `egg_tool()` right-multiplies the authored frame by A⁻¹ (tq' = tq·F0·A⁻¹·F0⁻¹). The sheet maps the egg like the director (UPRIGHT) and verifies it. The partner-half frames in meta.parts stay in the identity convention.
- **rat v2's `hips` bone points backward** (tail end at +Y), so `aim.hips` (measured from the bone's own tail) tips the pelvis the wrong way. The lead's `reared_idle` came out crouched with the tail pointing up. → I key the pelvis as an explicit euler: rotation from the measured hips→spine_01 vector to the wanted direction (`_euler_to`). Reported to the lead (fix: AIM_REF["hips"] = "spine_01").
- **The `tail` channel overrides `aim.tail_01`** (it is applied after the aims). → No `tail` channel: `tail_aims()` aims all 14 tail bones (base direction, sway, lift, curl). rig.js still drapes it on the counter.
- **Posture from acting parameters**: `Body.rear(lean, curl, yaw, side, head, head_yaw, head_roll, dz, dy, tail, feet)` and `Body.four()`, all measured from `anim_lib.CURRENT_REST`. Key poses are dicts of those; whole clips stay readable.
- **Egg = the tool frame, no axis mapping**: the director drives an object with a clip's tool frame when `meta.tool.name == object type`; the dyn node sits at identity in the holder, so egg +Y (long axis, blunt end) = tool +Y. Lying across the rats = tool rotation z +90.
- **The partner's half** can't ride the lead's tool frame, so `meta.parts.partner.frames` gives it per frame in the lead's root space (tool-channel tuples; three root = (x, z, −y); Blender XYZ euler = THREE `ZYX`; rotation applied to TOOL_F0 = Rz(π)). Reference implementation: `bTool()` in the sheet. Halves: lead = `dyn_egg_shell_b` (pointed, egg-frame y −0.016), partner = `dyn_egg_shell_a` (blunt, flipped 180° about X, y +0.016).
- **Chubby rats side by side need ~6.5 cm**; the director's default partner spot is 5 cm left, 2 cm forward (bodies interpenetrate). Clips assume `PARTNER_AT = (0.065, −0.015)`; requested configurable spacing.
- **Chopsticks between two rats**: tips in the egg, the pair runs up between the rats (x = EGG_X); lead paws on `socket_grip_3` (0.052 along), partner on `socket_grip_2` (0.013). Holding at grip_0/1 is geometrically impossible for a reared rat at the bowl (0.18–0.22 m from the tips).
- **egg_roll paws can't reach the egg** (front limb 0.031 m, the muzzle ends 0.08 m ahead): the nose and forehead push, the front paws take short steps under the chin. Egg centre 0.10 m ahead of the root.
- **Station collision** (first pass, still relevant): base homes of scorer/porters/peeler/reader overlapped the egg bowl. Props has since moved prop_egg_bowl to (0.66, −0.20); my places are node-relative and follow.

## Director requests (lead-owned), §20b version
1. `parts`: from `split`, the lead's half (shell_b) rides the tool frame; the partner's half is a separate object (`egg_nb`, eggs.json) that appears held by the partner, driven by `meta.parts.partner.frames` and then by the partner's paws; a `{split, part, to, on}` step.
2. Crew: configurable partner spot (`meta.crew.partnerAt`), `face` honoured when given (it currently faces the tool's REST position), egg grip sockets (`socket_grip_*` on dyn_egg: the two end caps).
3. `egg_roll` crew move: the egg travels with the rats (meta.egg: ahead 0.10, radius, roll rad/s about the lateral axis).
4. `move` from a held object starts at the holder's world pose; optional arc height. `show` alias for adopted state children (raw1..4 → state_raw).
5. AIM_REF hips fix; tail channel vs aim.tail_01 order.

## Real prop numbers (props.glb @ origin/claude/kitchen-props 9206251, probed with anim_probe.html)
- `dyn_egg` 44 x 57 mm, origin = centre of mass, +Y = long axis (blunt up). Children `state_whole`, `state_cracked`.
- `dyn_egg_shell_a` (blunt half, mesh flipped: opening +Y), `dyn_egg_shell_b` (pointed half, opening +Y). In the egg's frame: a = rotate 180° about X, then +0.016 Y; b = −0.016 Y. These reproduce the closed egg.
- `prop_egg_bowl` at (0.42, 0.92, −0.25): rim radius 0.0705, rim 0.062 above the counter, fill 0.035 at 4 eggs, `state_raw` / `state_beaten` children with a `level` morph.
- `prop_compost` (0.06, 0.92, −0.5), rim ≈0.065, `socket_compost_drop`. `prop_salt` (0.92, 0.92, −0.55), a pinch bowl r 0.045, h 0.044, salt top ≈0.024.
- `dyn_chopsticks`: origin = props' grip, 7.5 cm from the top; tips at +Z 0.155 (`socket_tip`).
- No `socket_egg_bowl` exists; places resolve through `node: prop_egg_bowl` instead.

## First-pass (biped) roadblocks, kept for reference
- **The egg is the size of the rat's head and the arms reach 0.038 m.** One-handed holding or splitting the egg along its long axis is impossible. → The rat hugs the egg upright against its tummy with a palm on each flank; the crack is a bonk of the flank on the rim; the split lifts the blunt top off like a lid (R) while L cradles the bottom half and pours from it; then L re-caps the empty shell (`nest`) so the toss is two-handed. Where: crack, toss.
- **Grip offsets are in the tool rotation's armature axes**, not TOOL_F0: +X = the rat's LEFT, −Y = forward. My first pass put the right hand on the left flank (crossed arms, 2–3× over-reach). The knife's L grip (0, +0.024, 0) is "behind" for that reason.
- **Leaving / rejoining a grip without a pop:** `grip_pose(c, side, fr)` reads the rig's rest data (`bpy` armature is already loaded when anim_build calls the clip fns) and returns the exact wrist + hand delta the grip solve would produce; key `arm.L`/`hand.L` with it at the hand-off frame and step `gripw.L`. Exact both ways.
- **The big head/muzzle (to −0.076 m at z 0.12) swallows anything held at chest height when the trunk bows.** A 25–30° hip bow put the muzzle through the egg and into the bowl. → Bow ≤ 11° at the hips, the knees dip instead, head pitched back −14…−24° and turned 12–26° left so the egg works beside the muzzle (egg 4 mm to the rat's right). Same for the toss wind-up and the pinch stoop (side-bend, not forward flex).
- **Chopsticks through the head:** the pair continues 0.11 m past the hand. → Hand at x −0.032 (well right), tips at x +0.010, so the top end leans out to the right. The rat holds the pair `CHOP_SLIDE` (derived, ≈4.5 cm) toward the tips from the props' grip: the director needs nothing for this, the grip offset puts the object origin behind the hand.
- **Reach checking:** `scratchpad/reach.py` pattern: monkeypatch `anim_lib.Pose.solve_chain` to record |target − shoulder| / (l1 + l2) per frame. Anything > 1.04 means the hand stops short of its prop. Worth promoting to anim_lib as a build-time warning.
- **anim_sheet.html is stale against director.js** (`D.makeStandIns` no longer exists) and rat.js fur crashes on the current rat.glb (`fur.js:334 getX`). → my sheet uses a Proxy over `D.standIn` and is run without `ratjs`. It also sets `__ready` on errors so shoot.mjs doesn't wait 4 min.
- **Station collision in the base data:** the props track put the egg bowl at (0.42, −0.25), where the base roster has `scorer` (0.45, −0.30), `porter_a` (0.33, −0.24), `porter_b` (0.39, −0.34), `peeler_1` (0.66, −0.32) and `reader` (0.52, −0.42). The scorer stands inside the bowl. Reported to the lead.

## First-pass director requests (superseded)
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
