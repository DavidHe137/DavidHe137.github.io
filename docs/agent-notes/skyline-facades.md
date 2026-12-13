# Skyline facades unit: notes (Problem → Workaround → Where it applies)

- **Facade heights came out negative, so podium code ran everywhere and exp() overflowed to black.** Blender's glTF exporter flips
  TEXCOORD_0.v (v' = 1 − v), so `vUv.y` is 1 − height. → Take height from the world position: `vW.y − _INFO.z` (ground y).
  `vUv.x` (perimeter metres) is unaffected. → Any shader reading v as metres from skyline_lib geometry.
- **The whole frame went black after bloom.** One NaN/Inf pixel (from that exp overflow) spreads through UnrealBloom. → Test with
  `bloom=0` first when a shot is all black. → Preview debugging.
- **`windows()` vanished and broke skyline_near.js.** The near shader calls the legacy `windows()` from FACADE. → Keep the legacy
  `winPalette()`/`windows()` in FACADE. → skyline_facade.js edits.
- **`skyline_lib.export_all` crashes on an empty point layer, and skyline.js `ribbonGeometry` crashes on an empty lines layer.**
  → Standalone generators park one dummy car/line/tri at y = −500 (under the river). → Any unit exporting only some layers.
- **4110 raw footprints made a 65 MB glb that SwiftShader took 4 minutes to load.** → Horizon occlusion cull from a conservative
  eye (0.06° azimuth bins; keep a building only if its roof clears the nearer horizon by 0.12°): 4110 → ~530 buildings, 8 MB.
  Parapets emit only their outer face, since the far city is always seen from below. → gen_facade.occlusion_cull.
- **NYC building footprints have one record per lot, at the roof height of the tallest part.** A setback tower becomes a
  lot-sized box. → Era rules: 1916-zoning setback stacks (street wall, setbacks to 25–40 % of the lot, shaft, crown) for tall
  1900–1945 buildings, podium plus tower for modern ones, and hand massing for tagged landmarks. Records with `parts` skip the rules.
- **Landmark tagging without ids:** nearest footprint within 170 m whose height is within 30 % of the landmark's roof. It found
  15 of 17 in the dev extract.

## Tuned values (r1)
- The water/sky unit's haze is about 50 % at 2 km, so wall albedo barely matters. Contrast comes from emission: office zones at
  about 0.72 × kelvin colour × a 0.55–1.25 per-building dimmer.
- Curtain-wall reflectance: R0 0.14–0.40 (coated glass), ×1.6, against the city-lit deck.
- LOD: switch to zone means when the bay footprint is 0.3–0.9 px, and average 4 floor taps when the floor footprint is 0.35–1.1 px.

## r3–r5 (composed build)
- **Iterate against the composed build** (`skyline_build.py -- --out assets/build/composed.glb`, preview with `glb=`). Standalone shots
  have no bridges, water or near field, and critics marked them down for that. Never write `assets/models/skyline.glb` (lead's).
- **One WTC is invisible from the 25 Washington St window.** It sits at bearing ~297°, behind the Brooklyn Bridge Manhattan tower
  (297.1°), and above ~5.4° the cloud deck hides it. Critics flag "no One WTC" every round, and no facade change fixes this.
- **Critics read a gold-lit gothic crown as the Chrysler Building.** Keep gold floodlight rare (<8 % of crowns), and use verdigris for
  copper roofs (Woolworth).
- **Residential towers read as "confetti" when every lit room is office-bright.** Home radiance ×0.6 of offices, a cubic brightness
  distribution per room, and the room plan keyed on the bay column only (it repeats every floor).
- **Punched windows reflecting the bright cloud deck made masonry look tiled.** Reflection ×0.45 behind blinds, grime and reveals.
- **Thin streaks from "mirrored city lights" looked like scratches.** Keep reflected-light spots sparse (cells 9×14 m, 10 %), soft and glass-only.
- **Critic prompt that worked:** only the JPEG paths plus "Lower Manhattan from DUMBO on a rainy night", a 1–10 score overall and
  for the buildings, and harsh, concrete flaws under 350 words. Scores went 3 → 3 → 3 → 3 → 4. Much of the remaining feedback is
  grade, rain, water and the window glass, which belong to other units.
- **Perf:** the composed city is ~55k tris (facades ~29k). The facade shader does 4 floor taps only when a floor's footprint is under ~1 px.
- **FACADE_PARAMS** (skyline_facade.js) holds the lit-fraction scales and gains as data, injected as #defines.

## r6–r10
- **"Confetti" was self-inflicted.** Hard dark gaps inside lit office floors (r4) and per-room on/off in condos read as a random
  checkerboard. What helped: smooth variation along a lit floor, one fit-out (colour) per building, flats stacking in 3-floor
  vertical runs, ~18 % nearly dark floors in residential towers, and blue/teal cells under 1 %.
- **Lit office floors at full gain clip to white "UI bars".** officeGain 0.72 keeps the 4000 K colour.
- **A bright point-light column inside the cloud deck becomes a moon-like disc** through the shared halo. One WTC spire lights went
  55 → 6 per light and the parapet 45 → 11; the remaining disc is the halo spread (water unit).
- **Data-tier towers (footprints `parts`) got no roof massing**, so critics saw flat boxes. Penthouse or lit crown plus aviation
  lights on the highest part.
- **Critic scores:** 3,3,3,3,4,4,3.5–4,4–4.5 overall; buildings 3–4. The top-ranked items every round belong to other units: grade,
  rain overlay, water, window glass, bridge detail.

## r11–r16 and wrap-up
- **The pale shore band was a haze mismatch, not albedo.** skyline_water.js scales its haze by mix(0.6, 0.35, smoothstep(400, 1100, d));
  type 48 (ground and bulkhead) now uses the same scaling. Bisect with `?hide=city`, and compare pixel RGB with and without.
- **The whole-view critic swings between "white strips" and "confetti".** What settled it: office-sized segments (3.5–8 m), skewed
  per-office brightness (most dim, pow 2.2), mixed fit-outs by cluster, a lit fraction of ~15–30 %, dim cell edges near (frames and
  blinds), and a far fill factor of ×0.62.
- **One WTC's taper reads only through facet tone** (face-on the silhouette is nearly constant width): flat per-facet multipliers on
  reflection (0.15–4.2×) and on interiors (0.3–1×), with the lit fraction at 0.38.
- **Generic builders put crowns and masts on named towers.** Give a landmark its own builder (One Manhattan Square: podium plus a plain
  dark-glass shaft) and alias the data unit's ids (LANDMARK_ALIASES in gen_facade_sample.py).
- **skyAmbient(N)** (water unit) ×1.4 plus warm street light ×1.3·exp(−h/18) as `amb` gives cool tops and sides and warm bases.
- **Final FACADE_PARAMS:** darkFrac 0.07, sparseFrac 0.09, officeLit 0.85, homeLit 0.75, emitGain 2.35, officeGain 0.72, homeGain 0.6,
  glassGain 1.6, crownGain 1.5, spireGain 4.0.
