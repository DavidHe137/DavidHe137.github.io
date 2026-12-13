# Agent notes: roadblocks and workarounds

> Scope (SPEC §22): record **important learnings** as well as roadblocks and workarounds: techniques that worked or failed, tuned values and the reasoning behind them, gotchas, useful critic prompts, and perf numbers. Interfaces go in `docs/contracts/<track>.md` (SPEC §21).

Read this before you start. **When you or your sub-agents hit a roadblock and find a workaround, write it down.** Each session appends to its own file, `docs/agent-notes/<track>[-<unit>].md`, which avoids merge conflicts. The orchestrator periodically merges the best ones here. Use the format: **Problem → Workaround → Where it applies.** Leads must pass this rule into every sub-session brief.

## Orchestration
- **Messages sent with `send_message` queue until the recipient's turn ends,** and a long-running lead's turn can last hours. → Send with `priority: "next"` to join the running turn. (`"now"` interrupts it.)
- **Cloud sessions CAN start their own sub-sessions** with `create_session`, and grandchildren work. → Fan out freely, with one owner per file path.
- **`list_events` output is huge.** → Filter with `kinds: ["assistant"]` or `["user"]`, then grep the saved file instead of reading it whole.

## Tooling
- **`tools/shoot.mjs` serves the repo root relative to its own location.** → When checking another branch in a git worktree, run *that worktree's* `tools/shoot.mjs`, or you'll get 404s.
- **Playwright's `page.screenshot` can hang waiting for web fonts on heavy WebGL pages.** → Capture through CDP instead (`Page.captureScreenshot`, which shoot.mjs already does).
- **Blender 5.3.1 runs headless fine,** including Cycles on CPU, glTF export and `quadriflow_remesh`. Install with: `mkdir -p /opt/blender && curl -sL https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz | tar xJ -C /opt/blender && ln -sf /opt/blender/blender-5.3.1-linux-x64/blender /usr/local/bin/blender`
- **The overpass-api.de tunnel drops.** → Use NYC Open Data (`data.cityofnewyork.us/resource/5zhs-2jue.json`) for building footprints and heights.
- **Run Python that reads downloaded files with `python3 -I`.**

## three.js
- **GLTFLoader sanitises node names and drops "."** (`upper_arm.L` becomes `upper_armL`). → Use `THREE.PropertyBinding.sanitizeNodeName()` or `getBone()` from `src/characters/rat.js`. Blender-exported clip tracks are sanitised the same way, so they still bind.
- **r187 deprecations:** `THREE.Clock` → use `THREE.Timer`. `PCFSoftShadowMap` was removed → use `PCFShadowMap`.
- **SwiftShader frame rates mean nothing.** Use it for correctness only, and measure performance with `tools/perf.mjs` on real GPU tiers.

- **The meshopt quantisation pass in gltf-transform breaks the CPU morph bake and the shell-fur shaders.** Positions and morph deltas end up as normalised integers, so maths in metres comes out wrong (seen in rat variants and fur). *Workaround:* quantise only NORMAL, TEXCOORD, JOINTS and WEIGHTS, keep POSITION as float, and use `sparse()` for the morphs. Alternatively, decode attributes to Float32 with `getComponent` before doing CPU maths. *Where it applies:* any skinned or morphing glb whose geometry gets processed on the CPU or in a custom shader that works in metres. (From the character track, 00:00 UTC.)
- **A track can ship a stale copy of another track's asset.** The engine's branch carried an old skyline.glb, and that produced a "near-field wall" bug that wasn't real. *Workaround:* merge the owner's branch rather than copying files. When an issue appears in another track's asset, first check its blob hash against the owner's branch: `git rev-parse <branch>:<path>`.
