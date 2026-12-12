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
