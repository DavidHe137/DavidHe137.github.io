# Skyline data unit: notes (Problem → Workaround → Where it applies)

## How to change things (SPEC §21)
- **Vantage / view direction:** edit `tools/skyline/geo.json` (`anchor`, `bearing_neg_z_deg`), then
  `python3 tools/skyline/fetch_footprints.py` (online if the wedge moved; `--offline` if only cached data is needed) →
  `python3 tools/skyline/make_manifest.py` → `python3 tools/skyline/landmark_table.py` → `tools/skyline/shots.sh`.
- **Time / tide:** edit `geo.json` `moment.local`, run `python3 tools/skyline/tide.py` (rewrites `river.*`), then re-run
  fetch `--offline` (footprints.json embeds a copy of geo).

## Gotchas and workarounds
- Overpass API down (overpass-api.de tunnel closed, kumi/private.coffee "osm3s_osm_base" DB errors, mail.ru 504)
  → use the OSM API 0.6 `/map?bbox=` on small tiles (~0.003° around each landmark, 0.006° tiles for Jersey City), cached in
  assets/src/skyline/osm → applies to any OSM need in this container.
- NYC footprints column is `feature_code`, not `feat_code`; a bad `$select` column gives HTTP 400 with the message in the body
  → `get()` now prints the 400 body → any Socrata query.
- Socrata `intersects(the_geom,'MULTIPOLYGON(...)')` works with a ~1.5 kB WKT in the URL; simplify the wedge to 5 m first.
- NYC footprint `height_roof` is feet above ground; `ground_elevation` feet NAVD88. Landmark heights in the data are main-roof
  heights (70 Pine 249 m vs 290 m spire tip; 130 William 229 vs 244 architectural) → match landmarks by
  |height − cited| within 160 m, reject if off by >25% (56 Leonard, Jersey City OSM) → landmark naming.
- Planimetric hydrography-structure `elevation` is undocumented (0.3–2) → piers get a typical deck y (2.5 m NAVD88).
- skyline_lib.export_all crashes on empty point layers → add one invisible light / traffic point / line (gen_massing.py).
- skyline_lib.prism caps fan from the centroid (wrong for concave footprints) → cap=False + mathutils tessellate_polygon.
- Blender runs leave `tools/blender/__pycache__/*.pyc` modified (tracked by the lead) → `git checkout tools/blender/__pycache__`
  before committing.

## Tuned values and reasoning
- Vantage: 25 Washington St NW corner (every real Water St frontage is blocked within 7 m at a 14 m eye height). −Z = 318°:
  window cam (±28.9°) holds One WTC (−21°) and the MB Manhattan tower (+24.7°); 310° was rejected because the MB leaves the
  frame (+32.7°) and 96 Plymouth St enters it (−60..−33°). 314° is the safe minimum.
- Occlusion: horizon buffer per 0.04° azimuth bin from 5 eyes in the camera box; keep vis ≥ 2e-4 deg² → 407 buildings, takes ~6 s.
  Bridges/terrain are not occluders.
- Tide: NOAA Battery prediction, 19:40 18 Nov 2026 = −0.50 m NAVD88 (falling), river y −16.14.

## Critic log
- r1 (massing, blind, web-checked): 7/10. Landmark order and bearings within ~2° of real (70 Pine 280 … Municipal 310, MB Mn
  tower 343–346, One Manhattan Square 348, ESB ≈4 behind the MB Bk tower). Flaws were mostly other units': MB deck/cables
  should close the top right, BB span crosses the left, park trees/playground/Pebble Beach, Pier 17 / FDR viaduct band.
  Prompt: the "Blind critic" brief in this session (images only + claimed vantage, asked to verify the order/heights with web sources).
