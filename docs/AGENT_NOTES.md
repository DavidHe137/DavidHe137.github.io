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
