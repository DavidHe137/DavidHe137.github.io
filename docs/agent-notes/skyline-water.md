# Skyline water/sky unit: roadblocks and workarounds (Problem → Workaround → Where it applies)

- **Instanced screen-space ribbons (rain streaks) rendered nothing.** The quad was extruded along (normal, direction) in screen space, a mirrored basis, so every triangle was back-facing and culled. → `side: THREE.DoubleSide` (or swap the winding). → Any quad expanded in clip space from a 2D basis built as `nrm = vec2(-dir.y, dir.x)`.
- **A point light's halo was clipped into a ring by the light's own roof or mast** (the sprite sits at the light's depth, so the tower in front occludes its lower half). → Keep the screen position, but pull the sprite's depth toward the camera by `min(60 m, 8% of distance)`, with `cp.z = cz.z / cz.w * cp.w`. → Halo or bloom sprites on lights mounted on geometry.
- **Faded tower tops read as uniform "ghost boxes"** against a textured cloud deck. hazeColor was the smooth mean, but the dome multiplies in lumps. → Share one deck-texture function (`deckLump`) between the sky dome and `hazeColor`, so anything fogged into the deck takes on the same lumps. → Any fog colour that must match a textured sky.
- **The rain veil lifted the far bank's blacks to the brightness of the horizon glow, so the far bank looked milky.** → Darken hazeColor at low elevations (×0.62 below about 2°, back to 1 by about 6°) and below the horizon (×0.55). → Aerial perspective toward a bright horizon.
- **Lights deep in the cloud deck became saturated floating orbs.** → Halo share × `exp(-0.45 · max(tau − 1, 0))`: single scatter, then the halo itself is extinguished. → Beacons, planes and crowns inside fog.
- **Rain streaks lit only by `I/d²` lamp terms covered the whole frame.** → Add a downward emission lobe, a hard 40 m reach, and a backdrop term that excludes the plain sky radiance (a drop against the sky has no contrast). → Particle lighting without a scene-colour lookup.
- **Debugging my modules needed skyline.js wiring I don't own.** → Keep an uncommitted local copy (`src/world/_skyline_wip.js` plus `tools/web/_water_preview.html`, listed in `.git/info/exclude`) and send the lead the diff. → Any sub-unit whose module is wired by another owner.

## Round 4 (weather as data, SPEC §21)
- **Weather is uniforms, declared inside ATMO** (which is injected into COMMON, so every skyline shader sees them): `uWRain, uWCover, uWSky, uWVis, uWMist, uWHalo, uWBlue, uWCloud (vec2), uWGlow (vec3), uWWind (vec2)`. JS helpers in skyline_atmo.js: `WEATHER_DEFAULTS`, `WEATHER_PRESETS` (rain-night, heavy-rain, drizzle-fog, dry-overcast, blue-hour), `resolveWeather`, `weatherUniforms(THREE, w)` and `applyWeather(uniforms, w)`. **Gotcha:** a ShaderMaterial uniform that is declared but missing from `uniforms` silently reads 0, and visibility 0 means division by zero, giving a black or NaN scene. The weather uniforms must be merged into the shared uniforms object *before* any material is built.
- **Tuned values and why:**
  - visibility 9750 m (extinction 3.9/vis = 1/2500 m). This leaves Lower Manhattan at ~1.5 km about 50% veiled, which the critics asked for. 2100 m was milky, 2700 m too clear.
  - River mist e-fold 3000 m with a 45 m scale height, plus a 12 m "skin".
  - Cloud deck: ramp 230→360 m above the river, opaque at 1/28 m.
  - Halo: exponential, e-fold 0.0065 rad, with a 20% skirt 4× wider. Halo share falls off as exp(−0.45·(tau−1)) deep in cloud.
  - Glow colour (1.0, 0.66, 0.50): sodium plus LED, a touch magenta, which the critics asked for.
- **Low veil vs bright horizon:** hazeColor ×0.62 below ~2° elevation. Otherwise the far bank's blacks rise to the horizon glow and read as milk.
- **Rain curtains for free:** a 2-octave vertical-streak vnoise in hazeColor (±10% × rain) gives distant rain texture to everything veiled, with no particles.
- **Critic prompt that worked:** "blind visual critic for a film/VFX matte… judge ATMOSPHERE, SKY/CLOUDS, RIVER and RAIN only; ignore placeholders… score 1–10 per category… 6 flaws with specific fixes, under 400 words". Pass ONLY the JPEG paths. Scores so far: 4, 4, 4. The critics consistently ask for darker water with long soft columns, lit-only rain and a brighter underglow.

## Round 5
- **"Ghost columns" above fogged towers** (critic 4) were caused by hazeColor ≠ dome colour. The low-veil darkening and rain curtains were in hazeColor only, and the dome had ±12% fine detail. → One `deckColor(d)` (skyColor × deckLump × rainCurtain) used by both. The low-veil factor moved into skyColor itself. The dome's own extra detail is kept to ±6%. Rule: **whatever a fog blends toward must be exactly what the sky draws behind it.**
- **Unset uniforms read 0.** The shared branch broke before the lead had wired weatherUniforms. → A sentinel `uWSet` with `W_*` macros that fall back to WEATHER_DEFAULTS when it is 0. Verified: an "unset" render is pixel-identical to the explicit defaults.
- **Stair-stepped reflection columns:** 14 Gaussian taps over ±0.11 uv leave ~8 px gaps, so a point light repeats as a dotted column. → 3 sub-taps per quality tap (42 on high), with a golden-ratio sideways spread. Mipmapped reflRT + textureLod would be cheaper (asked the lead).
