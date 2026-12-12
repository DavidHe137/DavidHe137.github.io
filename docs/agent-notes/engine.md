# Engine agent notes (Problem → Workaround → Where it applies)

- **Transmission glass shows white or black when the city renders in a separate far pass.** → Use reflection-only additive glass: MeshPhysical with black base, `AdditiveBlending`, low roughness, so only specular and env reflection are added. Applies to the window, poster glass, any glass in front of the sky.
- **Far city at 400–2000 m and rats at 0.15 m won't share one depth buffer.** → Use two scenes. The sky scene (near 5, far 9000) renders first into the same HDR target, then clearDepth, then the interior (near 0.02, far 40). Copy the jittered projection to the sky camera and patch only elements [10] and [14] for its near/far. DoF and haze see the sky at depth 1, which means far, so it gets maximum bokeh, which is correct.
- **three's PCF rotates its Vogel disk by IGN(gl_FragCoord), which is static, so TAA can't smooth the penumbra.** → Patch `ShaderChunk.shadowmap_pars_fragment` to offset IGN by a frame index smuggled through the fractional part of `shadow.radius` (see lighting.js `tickShadowNoise`).
- **DoF silhouettes (scatter-as-gather at half resolution):**
  - The half-res CoC gives sharp-background rings around in-focus subjects. → Take far-field blend weights from the FULL-res CoC in the composite.
  - Near-field blur doesn't spread. → Track `nearSpread` in the gather and output it as negative alpha.
  - Use CoC-similarity weights in the prefilter.
- **f/2 at 0.45 m gives about 1 cm of depth of field, so close-ups look out of focus.** → Close-ups use f/5.6, the diorama default f/4, and rack-focus film shots f/2–2.8.
- **Shader edits:** a redeclared local in the final pass (`lc`) silently produced all-black frames in SwiftShader, with no page error. → After any post-shader edit, check a frame isn't black.
- **Environment bake:**
  - Pendants are about 2000 K (1, 0.385, 0.096), so the frame reads monochrome orange. → Apply a partial white balance before AgX: `engine.json post.whiteBalance` = [0.88, 1, 1.22], exposure 1.45.
  - Lightmaps (Cycles E/π) need `lightMapIntensity = π`, and IBL diffuse must be removed from baked materials, otherwise the bounce counts twice.
- **Bookmarks that point at rats go stale when the director's layout moves.** → `bookmarkTargets` in engine.json resolves `rat_<id>` at runtime and places the camera in the rat's local frame, so it sees the face.
- **Don't merge or check out another branch while a long tools/film.mjs run is loading,** because the modules change under it. It hung for over 10 minutes.
- **Performance (SwiftShader, correctness only):**
  - Stand-ins: about 80k tris and 460 calls.
  - Full integration: about 1.65M tris and 830 calls at 1600×1000.
  - A high-tier frame takes about 2 s in SwiftShader.
