# Animation, tomato unit: agent notes (§22)

> **§20b PIVOT (01:15).** The rats became chubby quadrupeds that rear up and use both paws together, and the big tools became crew jobs. The upright v1 clips (score/scoop/dip/dip_ice/peel/put_board/wedge/carry_spider) were retired; they're in git history before 4281870, and the v1 notes below are kept for the lessons. **v2 (first pass)**: score_lead/partner, scoop_lead/partner, dip_lead/partner, ice_lead/partner, peel_tug, wedge_lead/wedge_rock. Built rest-agnostic on rat v2 (Body/aim helpers in the eggs-unit pattern; lead paws ride grips 0/1 of the tool frame; partners are body rhythm with paws IK'd by the director's crew step; meta.crew.partnerAt). Bake with `--rig assets/build/ext/rat_v2.glb --units quad,tomato`. The fragment is rewritten as crew/carry steps (positions from the clips' station meta). Open issues: the dip partner stands on the deck below the 1-rat stand (needs a 2-rat platform); score and scoop crews brush against earlier tomatoes; pair carries ride on the heads.

> **v2.3 GRIP-FIRST (01:50).** On rat v2.3 the arm is **2.66 cm** (upper_arm head to hand). In my Body neutral (lean 12) the paws can be at about fwd −0.006, z 0.080 in root space. At lean 26: fwd 0.008, z 0.071. At lean 42: fwd 0.025, z 0.058 (down to 0.030 reaching low). Reaching high goes up to z ≈ 0.115 when standing tall (lean 4). The v2 first pass anchored grips at F(·, 0.030, 0.075), which was **out of reach**: the IK fell 3.5 cm short and the tools floated at the mouth. Fix (in `anim_clips_tomato.py`):
> - `posed()` FK-poses a Body key (hips.loc + hips euler + aims).
> - `reach()` puts the paws' mean point 2.2 cm ahead of the posed chest, rotated with the body yaw and clamped to 0.93 × arm from the shoulders.
> - `reach_curve()` interpolates those points over the body keys, with optional per-key offsets fwd/dz/x.
> - `grip_keys()` hangs the tool from that point with its working end solved to a HEIGHT (`land()`): either absolute, or `("rel", dz)` relative to the paws.
> - Stations are then **derived from the contact frames** and exported in `extras.station`: score tomato = tip xy at f23; scoop = basket slot at f36; pot = basket at f132 − 1.2 cm; bowl = basket at f44 − 1 cm; peel = paw pinch at f18 + 1.6 cm; wedge = blade middle (55 %) at f18.
> - `python3 tools/blender/anim_clips_tomato.py --fragment meta.json` rewrites the station places in tomato.json: score_k, scoop_k, ice_spot, ice_drop, peel_a/b, cut_stand_k, slide_k. It runs in plain python, guarded before the bpy imports.
>
> Other v2.3 decisions:
> - **Solo dip.** The tin-can step holds one rat. The fragment dip step is now `crew:[blancher]`. peeler_1 plays dip_partner (reactions only, no tool) at `dip_watch` beside the step.
> - **Wedge = press-chop, not rock.** A tomato on the board (top 0.098) stands taller than the reachable paw height, so a tip-pinned rock can't clear it. Instead the blade is lifted level over the tomato (paws high, body tall), then both rats drop their weight (the partner on brace_spine), with two small rocks at the bottom.
> - **Old sheet coordinates.** `anim_tomato_sheet.html` `__dbg(t)` now reports hand.R/L, chest and hips in Blender root axes. With `&g=z0,z1` it also reports the tool-local points (0, 0, z), but the sheet's tool frame is not the dyn frame, so use grip/tip only.

> **v0.5 skeleton + timing (02:05).**
> - The arm is upper 1.83 cm + forearm 1.75 cm. The rest pose is bent, so the old shoulder→wrist chord (2.6 cm) under-counted. `arm_len()` now sums the two segments (3.6 cm).
> - The paws' anchor is now REACH_FWD 0.034 / REACH_DZ −0.018, i.e. belly height well ahead of the chest. All 3 v3 critics' top note was "tools held in the teeth" (the handle ended at the muzzle).
> - **v3 critic round** (blind ×3, avg ≈ W3 C2 T3 A4). Shared notes:
>   - grips at the muzzle;
>   - bodies don't change silhouette on beats (flinch, shiver, chop, tumble need 20–30 % silhouette change, anticipation → accent → settle, ears and tail lagging);
>   - no state change per chop;
>   - the peel has no visible skin strip;
>   - the ice tip-out goes behind the rat;
>   - the tomato floats above the shallow spider basket (props: deeper basket requested).
> - **Timing (lead: blanch+peel end by ≈330 s).** Blanch is now:
>   - scorer + chopper pair-carry each scored tomato to `stage_k` on the range deck beside the pot, with a sync before each scoop;
>   - the spider crew [blancher, peeler_1] scoops there (no 18 s spider carries);
>   - peeler_2 alone peels (2 tugs) and carries each peeled tomato to `cut_k` while the crew starts the next scoop (`sync [blancher, peeler_2]` only);
>   - the skins stack into skins_1 and go to the compost in one trip at the end.
>   Local compile: the last peel ends at 300 s and blanch ends ≈308 s (≈ +8 s integrated).
> - The wedge emits states halved (cut1) → quartered (cut2) → wedges (cut3). halved/quartered need props or stand-in support; until then they fall back to whole.

> **Pipeline v2 (02:20, lead target: blanch ends ≈300 s integrated).** The blanch task is now three parallel stages:
> - **blancher (solo):** picks the spider, scoops at stage_k (crew [blancher], scoop_lead), carries the spider to pot_front, dips.
> - **peeler_1:** the ice runner, by hand. It picks the blanched tomato out of the spider, puts it in the ice bath, waits 3 s, picks it, and puts it at ice_drop.
> - **peeler_2:** peels ×2 and puts the tomato on cut_k.
>
> The pot→ice spider carry was 12 s per tomato and was the bottleneck. Local compile: the last peel ends 267 s, blanch ends ≈278 s, wedges run 291–311. Clips unused by the fragment for now (kept for the 2-rat platform): scoop_partner, dip_partner, ice_lead, ice_partner.
> **v5 critic round (beat-frame sheets, frames=…):** W4–7, C3–6, T4–6, A4–6. Open notes:
> - ice shiver still unreadable;
> - peel: no skin strip in the paws, the feet don't go up, the neck crumples in the supine pose, recovery too fast (wants 4 s);
> - wedge: the blade goes under the tomato at the drop, the colour pops (peeled vs the stand-in), the sweep doesn't move the wedges;
> - score: the strokes need a lateral draw, the tilt is too small;
> - no counter-lean on heavy lifts;
> - the tail never moves.

> **§23a contact pass (02:45).**
> - **Tools (scratch, recipe here):** a playwright page on anim_director.html.
>   - Warnings: capture `console.warn("[director] …")`.
>   - Audit: `d.setTime(t)` every 1 s. Hand.L/R, foot.L/R, chest, hips, head, tail_08 and tail_14 of the 5 tomato rats are tested against `d.danceData().obstacles` (world min/max boxes of every col_* proxy). Chest distance < 3.5 cm to any rat counts as an overlap.
>   - Obstacles are dumped to JSON for the generator.
> - **Generator:** `--fragment meta.json --obs obs.json` picks crew yaws (15° steps nearest the preferred one) so that the lead, the partner AND both tail points clear every col box and the other tomatoes.
> - **Layout facts:**
>   - The wok col hull covers the range deck front (x 1.04–1.53, z > −0.363), so the stage/scoop row is behind it.
>   - The burner pot has NO col proxy, so walks went straight through it. Blancher walks now go `via pot_back` (1.62, −0.615), and after each dip the spider is laid at dip_rest beside the can and carried back to pot_front, where peeler_1 takes the tomato out.
>   - The dip is mirrored (tool to the right, yaw −84.84) so the tail hangs clear of the bowl stack behind the can. Tails are runtime, so a clip tail curl has no effect in-engine.
>   - The kettle col box (x 0.695–1.029, z −0.615…−0.294, from y 0.955) swallows the ice bath. With the serving plate (z −0.241…0) only a 5 cm gap is left, so every walk between the counter and the range clips.
>   - Peel moved to open counter at (0.15, −0.14). Skins drop at compost_lip. The rats end on rest_* spots (their roster homes overlap props).
>   - The score knife rest was moved off the garlic.
> - **Remaining (lead/props):** the kettle box and the plate passage; the pot col proxy; pair-carry paths through the compost/crock/wok; blancher home pot_side inside the wok; chopper home board_back with a paw in the board.
> - **Timing cost of the detours:** last peel 324 s, wedges 354–374 (local).

Owner: tomato sub-session of the animation track (branch `claude/kitchen-animation-tomato`).
Files: `tools/blender/anim_clips_tomato.py`, `content/scene/animation/tomato.json`, `tools/web/anim_tomato_sheet.html`, the `t_*` cams in `tools/web/anim_director.html`, and `docs/shots/animation/tomato/`.

## Clips (all one-shot)
| clip | rat | station (root space, Blender: x left, -y forward) | events |
|---|---|---|---|
| `score` (3.2 s) | scorer | tomato origin 0.060 ahead; knife in from the right (heading 48°) | contact ×2, scored |
| `scoop` (2.4 s) | blancher | tomato origin at F(-0.020, 0.205) | contact, scoop |
| `dip` (7.2 s) | blancher | on a step 0.128 above the grate; pot centre 0.175 away, 12° to the right | lower, flinch ×2, lift, drip ×2 |
| `dip_ice` (4.0 s) | blancher | ice bowl centre 0.165 ahead; tips the tomato to its right, see `extras.station.tipAt` | lower, lift, release, contact |
| `peel` (7.4 s) | peeler_1/2 | tomato 0.056 ahead; skins pile at the right front; flick goes back over the right shoulder | peel ×4, grab, flick |
| `put_board` (1.3 s) | peelers | put_down onto the 0.042 board | release |
| `wedge` (5.6 s) | chopper | tomato on the board at F(-0.008, 0.072) | contact ×3, cut3, slide |

Each clip exports `extras.station`, which lists the geometry it was authored for. The fragment layout is generated from those values: see the generator recipe below.

## Roadblocks → workarounds
- **The arms are tiny.** The wrist reaches 0.038 from the upper_arm head at (±0.0165, 0.095). The head runs 0.104 long, from 0.03 behind the head joint to the nose 0.074 ahead, and spans z 0.105 to 0.162. Every hand position under the face collides with it. → I added a built-in checker (`blender -b -P tools/blender/anim_clips_tomato.py -- --check <clip>`). It prints hand-to-target error (IK falls short), prop positions, and clearance of the hands and tool against three head spheres and any scene sphere. Its head spheres: cranium = head joint + (0, fwd 0.002, up 0.022) r 0.030; muzzle = + (fwd 0.040, up 0.012) r 0.020; snout = + (fwd 0.062, up 0.012) r 0.013. Iterate until err ≈ 0 and clearances stay positive. Run this before any render; it takes seconds, a sheet takes minutes.
- **A forward hunch drops the head onto the work.** → Use a deep squat (hips.loc z −0.025) with a moderate lean (hips 14–16°), extend the neck back (neck −18, head −22), and turn the head about 25° away from the tool hand. The tool comes in from the right side, under the cheek.
- **Turning the chest toward the left moves the right shoulder back**, so the right arm loses reach. Counter-twist instead: chest turned right (z −6) toward the tool, head turned left.
- **The spider can't hover level over the pot.** It is 0.19 m from grip to basket and the pot is as tall as the rat. A straight tool clears the rim only if tan(pitch) ≥ (rim − basket_z)/(R − c), which is about 35–43° for this pot whatever the step height. → Keep the grip near the chest and let the *pitch* do the lowering (−4° to 43°), so the basket arcs over the far rim and down into the water. The step height sets where the grip sits: 0.128 puts the grip at about 0.08, chest height and under the chin. At 0.105 the hand was at the jaw.
- **The second hand on the spider is unreachable**: 0.035–0.045 along the handle is 0.05+ from the left shoulder. → The spider is held one-handed (it's light). The free left hand acts: balancing, shielding from the steam, fanning, hugging itself in the cold. R uses grip roll 0 and offset 0, which matches the director's rest attachment (held tools with no tool track), so nothing pops at clip boundaries.
- **Tool tip direction**: tip = tool_pos + tq @ (0, −L, 0) because of TOOL_F0, and grip `offset` +y points toward the handle end. Easy to get backwards.
- **`_pot_pt` and friends must go through F()**: −y is forward. One sign slip put the grip 0.27 m behind the rat.
- **rat.js `createRat` throws in fur.js (`getX`) with the current rat.glb.** → Render sheets without `ratjs` (plain mesh). That's the character track's problem, already noted.
- **anim_sheet.html is broken** (calls `D.makeStandIns`, which director.js doesn't export). → I use `tools/web/anim_tomato_sheet.html`. Its scenery comes from each clip's `extras.scene`, with dynamic objects that change state and follow the hand, tool or a fly path. It exposes `window.__dbg(t)`, which returns world positions of the hands, grip and tip; that's how I proved the browser matches the Blender solve.
- **Build to `--out assets/build/rat_anims.glb`** and pass `anims=` to the pages, so the committed rat_anims.glb is never touched.
- **Director limits I designed around** (requested from the lead):
  - no clip override on pick/put/walk (`put_board` and `carry_spider` are written into the data and ignored until then);
  - `move` after a `walk` fires at the previous act's event, so every move in my data follows its own `do`;
  - stand surfaces for feet are missing;
  - the shelf surface poisons ground() near the ice bath;
  - tool stand-ins are built along the spine axis.
- **Layout collisions with other props/rats** (reported to the lead):
  - prop_egg_bowl sits on the base score_station;
  - the fetch slots are 0.045 apart, but tomatoes are 0.056 wide, so they overlap;
  - the scorer's home is the tomato drop zone;
  - cracker_1's home is 7 cm from the peel tomato.

## Tuned values
- Squat-work stance: hips.loc (0.002, −0.006, CROUCH−0.025), hips (16,3,4), spine (6,1,2)/(4,2,−3), chest (2,3,−6), neck (−18,4,14), head (−22,12,16).
- Paring-knife strokes: pitch 30–34°, half-stroke 9.5 mm, bite = broken tangent (HIT) 1.5 mm into the skin, after a 1.5 mm rise for anticipation.
- Dip hold: handle resting on the rim, about 9 mm centre-to-rim (handle radius 6.5 mm plus the lip). Basket 44 mm under the water, swirl ±3 mm at the grip.
- Wedge: edge on the board when the grip is at BOARD_T + 0.018. Rock = pitch −16°/−12° about the tip. Strike 3 frames (cock f+12 → hit f+17), and the trunk follows through 3 frames after the blade stops.

## Fragment generator
The layout in `content/scene/animation/tomato.json` is computed from the clip stations: rat position = target − R(yaw)·station offset, with rat-local left = (cos ψ, −sin ψ) and forward = (sin ψ, cos ψ) in world xz. Places use `ref` to props nodes (ice_bath, compost, board, burner_pot) plus offsets, so they move with the props. Rebuild the meta with `anim_build.py --meta`, then rerun the generator. Regenerate with `blender -b --factory-startup -P tools/blender/anim_clips_tomato.py -- --fragment` (the generator is `_gen_fragment` in the clip module; it reads the clip stations directly).

## Review loop log
- **Round 1** (3 blind critics, sheets only, plus the SPEC §1–4 and §18 excerpt). Scores were 2–5 on every axis; peel and wedge were best. What they agreed on:
  1. Tool butts went through the chest, armpit and chin. The checker only tested grip→tip against the head; the spider handle runs 6 cm *behind* the grip. → The checker now samples butt→tip against torso capsules (spine_01→neck r 0.027, hips→spine_02 r 0.031). The spider is yawed 20° left and held on the right side (GRIP_DX −0.02), so the butt passes beside the right flank. Stations rotate to match: the pot sits 4° left with the tool heading 14°; the ice bowl at heading +20; the tip goes to the left.
  2. The free left hand's chest-space "balance" target sat *outward* of the rest hand head. The rest pose is a T-pose, so that's unreachable, and the arm stuck straight out. → Free-hand targets must be ARM_HANG-relative (inward/down).
  3. Small actions don't read at contact-sheet scale: the 1 cm score strokes, a ±3 mm moving-hold swirl, pinches hovering 4 mm off the skin. → Bigger strokes (11.5 mm), a ±6 mm swirl with weight shifts and breaths, pinch targets right at the skin. Also per-clip sheet zoom/focus (`extras.zoom`, `extras.focus`).
  4. Head "pops" between samples (10-frame spacing). → Lead the move with the chest and spread it over 10–14 frames; hold the follow-through.
  5. The tomato sat at the basket's rim plane like a Saturn ring: the props spider basket is only 12 mm deep. → SPIDER_SLOT z −0.018 sinks the tomato. Asked props for a deeper basket.
  6. Preview artifacts read as bugs: the tomato tipped off-frame looked like it "vanished"; a stand-in board box looked wrong. → Frame every object and use the real props nodes in the sheet.

- **Round 2**: scores rose to 3–6 (critic A rated dip 4/5/5/5, peel 4/5/4/5, wedge 5/3/5/6; critic B stayed at 3–4). Consensus:
  - whole-body engagement on every load/effort (lean into strokes, counter-lean against the long spider, a hitch when the load arrives, a settle at the end instead of snapping back to f0);
  - each named beat (shield, fan, toe-tap, flinch, shiver, drip shake, peel strips) needs its own silhouette, held 6–8 frames, and the 10-frame sheet sampling misses anything shorter;
  - blade contact: score's tip must be visibly *in* the skin when sampled (strokes lengthened to 10 frames); the wedge strike through a whole stand-in sphere reads as a sideways stab until props ship halved/quartered states;
  - faces were invisible at sheet scale, so I added a `face` close-up view to the tomato sheet.
- **Gotchas found in round 2**:
  - **Contents of a tool inherit the tool's axes** (director `in` mode): the tomato's up axis points along the spider handle, so the slot must compensate (SPIDER_SLOT).
  - **The swirl generator emitted keys past the hold**, colliding with the lift keys a frame apart. Always filter generated keys against hand-placed ones.
  - **A whole-body recoil pulls the shoulder off a one-handed tool.** Move the tool *with* the body (the spider jerks back on a flinch), which also reads as acting.
  - **The core HOLD point (4 cm ahead, chest height) puts a 56 mm tomato inside the chest.** With 3.8 cm arms no clear hold exists, so a belly hug is the honest pose. Reported to the lead.

## Critic prompts that worked
- Give the critic: the SPEC excerpt path, the sheet paths each with a one-line description of the intended action, the sheet legend (frames left→right; rows side/tq/front; trail colours; 1 cm grid), and the caveats (untextured, stand-in props, big head and 3.8 cm reach, runtime secondary shown). Ask for WEIGHT/CONTACT/TIMING/APPEAL 1–10 per clip, flaws as frame + view + concrete fix, top 3 fixes, under 700 words, "be blunt". Three critics with differently worded prompts gave consistent, actionable notes.
