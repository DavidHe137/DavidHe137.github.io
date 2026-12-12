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
