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

## Round 6
- **Mipmapped reflRT plus textureLod** (the lead enabled generateMipmaps and LinearMipmapLinearFilter): pick the lod so that one mip texel covers about 0.7× the tap spacing, `lod = log2(2·sigY/N · rtHeight · 0.7)`. Then q.streak taps (14) overlap into one continuous column. This replaced the 42-tap stepped version, with fewer fetches and no stair-steps. The side effect is some horizontal widening, which reads correctly as rain roughness.
- **A weather JSON that lists every field overrides the preset and the code defaults.** Tuning WEATHER_DEFAULTS then does nothing. → Keep the shipped JSON to `{ "preset": ..., <only intentional overrides> }`. Test locally with a preset-only JSON (don't commit someone else's file).
- **Depth cues for rain:** near drops (<40 m) are defocused because focus is on the city. Width = 0.0035 · pxScale / dist with the energy conserved, so they're soft and faint. Far drops are dimmed to 45% by 150 m, and there are no drops under 5 m. Lamp reach is 28 m and lamp gain 16.
- **Critics conflict on the sky**: some want a brighter, warmer band above the skyline, others (facades round) want a darker frame with a black point. A compromise that works: deck saturated orange-magenta (glow 1.0/0.60/0.48), horizon ×0.13, a low veil ×0.62 that is 25% desaturated, and visibility 13 km.

## Round 7
- **Rain read as "sprite strokes"** in six critic rounds in a row (score 3). What finally changed the read: **more, fainter, softer streaks.** 44k instances (up from 26k) at less than half the amplitude. A Gaussian cross-profile, energy-normalized, replacing the hard AA edge. Long soft ends (35% taper on each side). A 1/20 s shutter with ±40% per-drop length, and lamp gain down to 10. Rule: **perceived rain is a texture, not individual lines.**
- **River banding:** a full-width brightness modulation keyed on world z (`wp.y` in xz) reads as scanlines. → Key it on (x, z) with x-frequency ≥ z-frequency so the breaks are patches.

## Round 8 (composed real-data build)
- **Iterate against the composed build**, not the legacy glb: `blender -b -P tools/blender/skyline_build.py -- --final` (about 6 s). The river was barely visible in the legacy view, so its artifacts only showed up in the composed one.
- **Horizontal scanlines on near water:** the chop octave at 0.9 cycles/m along z aliases where a pixel spans more than 1 m along the view (pz = pxm / cosI at grazing). → Fade each noise octave by footprint: `1 − smoothstep(0.25, 0.8, pz · freq)`.
- **Checker or zig-zag inside reflection columns:** this came from a per-tap sideways offset (the golden-ratio kx). With textureLod widening already, drop the sideways offsets entirely. Use two tap sets half a step apart, with lod = log2(half-step px) capped at 3, so low mips never show as blocks.
- **Vertical pixel stripes in the sky:** the rain-curtain noise at az·260 is finer than a pixel at wide FOVs. → Use only broad, slow sheets (az·9, ±5%). Never put noise above about 1 cycle per 10 px in a direction-space function.
- **Hard-coded preview flags:** pass `&weather=rain-night` so tests ignore whatever skyline_weather.json overrides.

## Round 9
- **Cloud deck lead decision: 300/440 m** (r6's 200/330 erased One WTC from about 200 m and made the skyline unrecognisable). Blind critics keep asking for a lower deck. The brief and recognisability win, so the critic brief now says only the tallest spires dissolve.
- **Lights inside cloud:** don't extinguish the halo. Clouds scatter and hardly absorb, so keep about 90% of the energy (exp(−0.06·(tau−1))) and spread it: `haloSpread = clamp(1 + 0.5·(tau−1), 1, 4)` multiplies the halo radius and the sprite size, so peak brightness falls as 1/spread².
- **Venetian-blind columns:** any modulation keyed on world z gets compressed by grazing incidence to a few px per cycle. → Column wobble now depends on (x, t) only, and z-keyed breaks are frequency-divided by the footprint `max(pz/4, 1)`.
- **Uniform deck lighting:** `deckLightMap(q)` is a camera-relative map of what lights the deck from below (downtown core blob, a Midtown blob, a band along the bridges, a darker strip over the river), multiplied inside deckLump so haze and sky stay identical.

## Round 10
- Critic 9 scored 4.5, the first move off 4 (sky 5, river 5). The higher deck plus the light map helped.
- **Scud band without xz:** to soften roofs just under the deck through `hazeAmount(dist, y)` (no position), integrate a second ramp from b0−70 to b0−10 m, cut off at b0, at 1/900 m⁻¹. It's analytic with the same cloudG antiderivative.
- **Fog hangs low:** visibility 16 km with mist e-fold 1800 m (H = 45 m) plus a 25 m skin, so the far shore loses contrast at its base while the upper air stays clearer.
- **Near columns fade**, ×0.35 at 120 m up to ×1 at 600 m: steeper view, rougher water. This stops building reflections running to the bottom of frame.

## Round 11
- **A beacon in cloud became a "moon"** once facades lit the One WTC spire. → Cap haloSpread at 2.5 and divide the halo energy by spread², so the peak falls as 1/spread⁴. A lit spire in cloud should read as a modest smeared patch.
- **Hard horizontal cuts and ghost copies in the river** had two causes:
  - Taps beyond the reflection image clamp to its edge row. → Weight each tap by an inside-the-image mask and fade the result by (kept weight / total weight).
  - The lod depended on the slick-modulated spread, so it jumped at current lines. → Compute the lod from the un-slicked spread.
- **Gotcha:** after raising the blur, the "only the lights survive" threshold `smoothstep(0.04, 0.3, lum)` killed nearly every column. Blurring lowers peak radiance, so re-tune the threshold together with any lod or kernel change (now 0.012–0.12).
- **Near fade must respect the real distances:** the river runs 150–800 m from the window, so a fade over 150–800 m erased it. Now 0.4 → 1 over 100–500 m.
- GLSL `smoothstep(e0, e1, x)` with e0 > e1 is undefined by spec, though SwiftShader and ANGLE compute it "reversed" fine. New code uses `1.0 - smoothstep(...)`; the old reversed ones work but are worth a sweep before a GPU QA pass.

## Round 12
- **Coloured lamps inside cloud read as a blue "ghost disc."** Multiple scattering in cloud washes out a lamp's hue. → `haloTint(lc, dist, y)` mixes the lamp colour toward the deck's GLOW colour (keeping its peak) as tau goes 1→6, and the in-cloud energy now falls as 1/spread³.
- **The shoreline grey "seam" in tele** was my 25 m water-skin mist: a near-horizontal ray at the far shore runs entirely inside it. → Skin weight 0.25. Height layers thinner than the eye height above water read as a solid band at the waterline.
- Visibility 12 km (critics want far ridge ≈50% contrast). Deck lumps fade with distance over 3 km, so the stretched far deck doesn't stripe.

## Round 13 (holding point)
- Critic 12 scored **5** overall (sky 5, fog 5, river 5, halos 5, rain 4), the best so far. Critic trend: 4, 4, 4, 4, 4, 4, 4, 4, 4.5, 4, 4, 5.
- Far water is darker (haze ×0.6 on the river, deck Fresnel ×0.55 beyond 1 km), and high-source reflections landing on the near water (MB beacons) are dimmed ×0.35 under 90 m.
- Recurring critic asks that are outside this unit: crisp, full-bright distant windows (facades), bloom size and consistency (engine/lead), a lower cloud deck (the lead's decision is 300 m), and the pale Manhattan bulkhead strip at the waterline (the lead's geometry).
- Critic asks that are mine but hard in this renderer: "streak brightness ∝ background luminance" needs a scene-colour lookup the far scene doesn't have. A copy of the opaque pass as a texture for the rain material would enable it, at the cost of one extra copy per frame.

## Round 14 (near-field rain pass)
- **The rain lights itself from the near unit's lamp table:** `import { NEAR_LAMPS }` from skyline_near.js and rename its `NL` to `NEAR_NL` when injecting, to avoid clashing with mine. Street luminaires (kind 0) emit downward, wall lamps (kind 1) down and forward, and kind ≥ 2 (interior/skylight glows) is skipped. Reach is `min(LP.w·0.4, 14 m)`, gain 1500. A higher reach or a lower gain gives uniform rain everywhere instead of cones.
- **There was no rain at lamp level at all:** the wedge's vertical extent bottomed out around y ≈ −7, above the street lamps. → The rain column now runs from WATER_Y + 1 up to anchor + 8 + 0.32·r.
- **The global wedge is too sparse for cones** (~0.1 drops/m³, so about 10 drops within 3 m of a lamp). → A second instanced mesh, `rainfall_lamps` with 170 drops per lamp in a 4.5 m disc from 2.5 m above the head to 6 m below, shares the same shader via `defines: { LAMP_RAIN: 1 }`. Indexing a GLSL ES 3.0 const array with a per-instance attribute is fine in the vertex shader.
- **To share uniforms** between two ShaderMaterials, pass the same `uniforms` object. Don't `clone()`: that deep-copies the uniforms and the clone stops seeing uTime.
- **Debugging invisible particles:** force `vCol = red` under the define first. That separates "not drawn or culled" from "too dim" in one shot.
- **Distant rain is haze:** line streaks are ×0.15 beyond 150 m, and rainCurtain in the haze carries the rest.
- **Grade:** glow (1.0, 0.58, 0.38) more sodium. Horizon ×0.19, mid band cooler grey, zenith cold and dark, for a wider colour range.

## Round 15 (warm/cool colour separation, the orchestrator's top note)
- **The "one sepia hue" came from using a single GLOW colour scaled by brightness everywhere.** Under AgX, low-level orange reads as brown. → The sky is now two sources:
  - a cool, desaturated blue-grey base, `COOL = (0.60, 0.84, 1.30) × lum(GLOW)`, ×0.05 at the horizon falling to ×0.009 overhead (not near-black)
  - a warm GLOW lobe only near Manhattan: `cityAz` with σ = 0.75 rad, exp(−el/0.16), plus a horizon band and the core blob
  The low veil is 45% toward COOL-tinted grey and ×0.55 darker, which also kills the pale far-shore strip.
- **Water base is cool** (0.0020, 0.0027, 0.0036) and the near sheen is COOL-tinted, so the warm light columns pop.
- **New API `skyAmbient(n)`:** cool overcast plus warm city ambient irradiance for a surface normal n, for the near and facades units to light shadowed wet surfaces with the same split.
- **Lamp-cone drops looked like "snow"** (short dots at 20–40 m). → ×2.5 shutter under LAMP_RAIN, so they become long bright strokes.

## Round 16 (holding point 2)
- The far water's veil is ×0.35 beyond 1.1 km (it was brighter than the near water, a pale slab), and deck lumps fade below about 7° elevation, where the oblique deck plane smears them into horizontal streaks (tele).
- **Critic noise:** rounds 13–15 scored 5, 4, 4 on visibly different images, and critics contradict each other (zenith brighter vs darker, deck lower vs the lead's 300 m). Diminishing returns: past ~4.5 the blind-critic loop mostly reflects other units' placeholders and the AgX/bloom chain. Use the lead's whole-view critic for direction instead.

## Round 17
- **The tele "waterline slab" was the far esplanade (flat dark ground about 1.2 km out at grazing) veiled about 63%, mostly by the low river mist** (e-fold 1800 m, H = 45 m: a ray at ground level stays inside it the whole way). → Mist e-fold 4500 m, no water skin, and hazeColor ×0.7 within ±1.5° of eye level. The slab went from 108 to 94 sRGB. The residual is the air veil plus bloom from the lamp row directly above it.

## Round 18 (lead's c15 items)
- Grade: a warm sodium band hugging the skyline (`GLOW·0.10·ca·exp(−el/0.06)`) on top of the broad underglow. The cool base is slightly cyan, (0.55, 0.88, 1.25), and darker: ×0.042 at the horizon to ×0.006 at the zenith, for a lower black level.
- **Bright streaks over dark trees** came from the near-lamp term lighting the sparse wide field. → The wide field gets 0.2× the near-lamp gain, and the lamp cones (`rainfall_lamps`) keep full gain. Rain is bright only next to lamps.
- **Milky far river strip:** the deck Fresnel reflection at grazing incidence is about 0.5 × bright horizon deck. → Deck term ×0.08, and the column threshold is raised to 0.03–0.2 so only lights survive.
- Deck 270/400 m (the lead left this to me) softens One WTC's roof and keeps the shaft recognisable.

## Round 19 (lead's c17 items)
- **Verified the deck attenuates facades:** with drizzle-fog (base 120 m) the towers vanish. The crisp tops at 270 m are towers below the deck. → Added height-growing wet air between WATER+60 m and the deck base (1/1600 m⁻¹ at the base, using the same analytic ramp integral), so tall far towers lose contrast faster than the waterfront.
- Air rain beyond ~120 m is ×0.05 (veiling haze only), and the backdrop gain is 6, so streaks no longer line up in front of 1 km towers.
- River: longer, rougher columns (sigY 0.05–0.14), broken by x-dominant rain-pock patches (×0.55–1.3).
- Grade: the low veil is 65% toward cyan-grey and the glow is pinker (1.0, 0.56, 0.42).
- The preview now has rain-on-glass. Test far-scene work with `&rain=0`.

## Round 20 (lead's c19 items)
- **Horizontal streak banding in the sky** was a flat-plane projection artifact: lumps near the horizon stretch by 1/d.y. → Curved-dome projection for the deck texture, `p = cam.xz + d.xz · h / (d.y + 0.1)`, keeping the true distance only for fades. Lumps stay round-ish down to the horizon.
- The lit undersides of the lumps get a warm GLOW tint scaled by cityAz and fading upward, so they're orange over Manhattan and grey elsewhere. The horizon cool base is ×0.034, slightly crushed.
- **Window-cam river still read as a mirror:** the breakup needs depth, not just frequency. Patches are now ×0.3–1.3, times a second x-only shimmer octave (wp.x · 0.45).
- Park air rain: near-lamp gain 800, and the wide field gets 0.1×.

## Round 21 (final, backdrop rubric)
- New rubric: "cozy, rainy, believable NYC night through the window; soft backdrop for a stylised low-poly diorama". w20 scored 6 against it.
- Final mood grade:
  - warm city glow on the deck up to about 1/3 of the sky (GLOW·0.20·ca·exp(−el/0.2), plus the skyline band)
  - a calm cool top (COOL ×0.011, with soft lumps overhead, not a black void)
  - a blue-grey waterline veil (80% cool, ×0.68) separating the skyline from the water
  - a blue-slate river base (0.0035, 0.005, 0.0072) with longer warm columns (sigY 0.065–0.18)
  - gentler air rain (amp 0.04, backdrop 3)
- **Final critic (backdrop rubric) on w21:** mood 7, sky 6, river 6, rain 6, overall 6.5, up from 6 on w20. Remaining asks, for whoever picks this up:
  - a stronger warm sodium band low over Manhattan against a cooler upper sky; the thin cold strip at the horizon reads oddly in tele, so reduce the low-veil cool mix there
  - calmer, darker distant water with clearer warm streaks; the breakup noise is busy at window-cam scale
  - a soft mid-distance rain veil, with near streaks lit only around lamps
