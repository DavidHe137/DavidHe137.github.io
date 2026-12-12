# Next-phase notes (from the user), with orchestrator analysis

## 1. Deep interactivity, like felixrieseberg.com
Felix's room is interactive object by object: content lives in things you can touch. A full brainstorm comes later, but the architecture must allow it from now on: every object can be picked up, take hover, click and drag, and be wired to behaviour.

Seed ideas, to be judged later:
- **Nudge the world.** Flick a tomato or drag the cheese wedge. The rats notice, react in character, re-plan, fetch it and carry on.
- **Hand the chef an ingredient** from the pantry shelf. The dish changes (its colour and the steam) and the chef tastes it and reacts.
- **Hover a rat.** It notices you (ears perk, a glance), and then gets self-conscious or shows off.
- **Click a rat for a small personal beat.** The reader adjusts its glasses and points at a poster. The herb rat drops a leaf on your cursor.
- **The poster click becomes a scene.** The reader rat walks over, taps the frame and "presents" the paper.
- **Weather and time knobs.** Wipe the condensation on the window with the cursor, open the window a crack (louder rain, the curtains move), or switch the pendant lights off for candlelight.
- **Radio on the shelf.** Clicking it plays the "good music" link and the rats bob to the beat.
- **Easter eggs.** The guitar figurine, fridge magnets that spell words, and a cookbook spine for each future project.

## 2. Ultra performance on bad hardware
Targets: 60 fps on an M1 laptop at high tier; 30 fps or more on a 2017 Intel iGPU laptop and a mid-range 2020 Android phone at low tier; and something beautiful, never a blank screen, on anything WebGL1-or-worse.
- An adaptive quality governor: measure frame time continuously and step resolution, fur shells, shadows and post up or down with hysteresis.
- The low tier relies on baked results: lightmaps plus a baked probe, no real-time shadows except a blob or contact shadow under each rat, 6–8 fur shells or fur cards, FXAA instead of TAA, no GTAO or depth of field, half-resolution rendering with a sharpened upscale, impostors for the skyline, and a reduced character count when needed.
- **Floor tier:** the pre-rendered still or a short looping video (`docs/film`) with HTML poster hotspots, chosen automatically when WebGL2 is missing or the governor bottoms out.
- A performance harness that runs CDP CPU throttling (4× and 6×) and reduced viewports, and records frame times per tier. SwiftShader is a pessimistic GPU proxy.
- Load budget: first frame within 1–2 MB (the still plus the HTML), progressive streaming, and the heavy assets only on high tier.

## 3. Intelligence in the things that move (robotics-style closed loop)
The reference is roboticsfirstexam.com. Its ASCII-rendered robot arms are a real robotics stack in JS: arm IK, a grasp planner (candidate grasps ranked by miss, turn and spin cost), an impulse contact solver with friction, a footstep planner (swing and stance), and command tracking with velocity limits. Pointer pushes go into the simulation and the planners re-plan, so the robot *recovers*.

For the rats, the motion becomes **clip-styled but goal-driven**:
- **A behaviour layer** (behaviour tree or utility AI) per rat, with goals such as *stir the pot*, *carry the cheese to the board* or *fetch the dropped tomato*, plus perception (it sees the cursor, props and other rats) and personality parameters.
- **A motion layer.** Authored clips provide the style. Runtime IK makes the reach and grasp land on the *actual* prop position. A footstep planner adapts the walk to the target and the obstacles. Look-at and attention ride on top.
- **A physics layer.** Props are rigid bodies with contacts, either Rapier through WASM or a small custom solver. The rats get balance-recovery dynamics: when pushed or bumped they stagger through a spring-driven pose and recover, active-ragdoll-lite.
- **Determinism.** A fixed-timestep simulation with seeded randomness. `?t=` fast-forwards the simulation from 0, so screenshots stay reproducible.
