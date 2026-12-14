# QA audit: integration_65066ac_default

- commit: `65066ac HEAD`, quality=low, every 2 s over 0-600 s, cams default,counter; runtime 449 s
- **FAIL**: 707 open issue groups (obj_float 4, prop_prop 60, flicker 1, rat_prop 265, poke:obj_float 1, poke:prop_prop 11, needle:obj_float 1, needle:prop_prop 6, needle:rat_float 2, needle:rat_prop 18, poke:rat_prop 38, held_vs_surface 78, poke:held_vs_surface 12, rat_rat 70, rat_float 9, needle:rat_sunk 3, rat_sunk 29, poke:rat_sunk 3, held_vs_holder 52, needle:rat_rat 4, poke:held_vs_holder 7, poke:rat_float 1, poke:rat_rat 5, needle:rat_stacked 1, no_support 5, rat_stacked 3, static_prop_prop 3, needle:rat_overlap 1, rat_overlap 5, poke:audit_stale_skin 4, needle:audit_stale_skin 3, zfight_hint 1, audit_stale_skin 1); 53 allowlisted
- director warnings: 0; page errors: 0
- live playback 320-420: reached t=420.8 in 46 s wall (338 frames); glitches in that run are tagged live-run; page errors below cover it
- scenarios (§25f): needle drop at t=270, 65 samples through the break (issues tagged scenario); pokes cracker_2x1@161 platerx1@155 scallion_washx1@166 porter_bx1@50 porter_ax1@173 scorerx1@180 cracker_1x4@193
- budget (§25a, default quality = low, 1280x800, default cam): **7.43 MB** transferred (uncompressed local server; limit 5), **92** draw calls (150), **30** programs (30), **188353** triangles (300k) → FAIL: transfer 7.43 MB > 5
  - load: [load] ms since kitchen start {"kitchen":204,"environment":258,"sky+rain+reflection":482,"posters":635,"props":825,"lean":851,"compileRoom":877,"firstRoomFrame":1420,"rats":6182,"fx":6199,"dance":6259,"compileCast":6385,"firstFrames":19392}
  - biggest: rat_anims.glb 1.45, props_lean.glb 1.31, kitchen_lean.glb 1.25, rat_dances.glb 0.69, three.core.js 0.21, rat.glb 0.17, director.js 0.14, near.webp 0.14
- contact sheets: [default 0-152](sheet_default_01.jpg) · [default 160-312](sheet_default_02.jpg) · [default 320-472](sheet_default_03.jpg) · [default 480-592](sheet_default_04.jpg) · [counter 0-152](sheet_counter_01.jpg) · [counter 160-312](sheet_counter_02.jpg) · [counter 320-472](sheet_counter_03.jpg) · [counter 480-592](sheet_counter_04.jpg)

## Visible episodes (what a viewer sees at the default/counter camera): 745 (plus 537 hidden ones ≥ 1 cm, 1722 episodes in all)

An episode is one continuous run of one issue. Score = visible depth (mm) × √(visible seconds). Crop = that camera at the worst visible sample (magenta ring on the seam).

| # | kind | a | b | t | visible s / total s | depth | cams | where (bone) | crop |
|---|---|---|---|---|---|---|---|---|---|
| 1 | prop_prop | kitchen | obj:spider | 204-598 | 392 / 396 | 31 mm | default | kitchen_cabinets / spider_basket | [crop](episodes/01_prop_prop_kitchen_obj-spider_t598.jpg) |
| 2 | needle:rat_float | rat:chef | prop:prop_serving_plate | 272-330 | 60 / 60 | 62 mm | default |  / prop_serving_plate_merged_MAT_atlas_2 | [crop](episodes/02_needle-rat_float_rat-chef_prop-prop_serving_plate_t330.jpg) |
| 3 | prop_prop | kitchen | obj:spider | 0-80 | 78 / 82 | 31 mm | default | kitchen_cabinets / spider_basket | [crop](episodes/03_prop_prop_kitchen_obj-spider_t80.jpg) |
| 4 | needle:prop_prop | kitchen | obj:spider | 270-330 | 62 / 62 | 31 mm | default | kitchen_cabinets / spider_basket | [crop](episodes/04_needle-prop_prop_kitchen_obj-spider_t330.jpg) |
| 5 | rat_prop | obj:bowl_2 | rat:scallion_cut | 506-526 | 22 / 22 | 34 mm | default | bowl_2 / scallion_cut (ear_01R) | [crop](episodes/05_rat_prop_obj-bowl_2_rat-scallion_cut_t506.jpg) |
| 6 | rat_sunk | rat:chef | obj:egg_bowl | 386-390 | 6 / 6 | 45 mm | default |  / egg_bowl | [crop](episodes/06_rat_sunk_rat-chef_obj-egg_bowl_t390.jpg) |
| 7 | needle:rat_sunk | rat:porter_b | obj:bowl_1 | 296-302 | 8 / 8 | 36 mm | default,counter |  | [crop](episodes/07_needle-rat_sunk_rat-porter_b_obj-bowl_1_t302.jpg) |
| 8 | needle:rat_rat | rat:chopper | rat:scorer | 272-286 | 16 / 16 | 24 mm | default,counter | chopper / scorer (forearmR/spine_01) | [crop](episodes/08_needle-rat_rat_rat-chopper_rat-scorer_t282.jpg) |
| 9 | rat_rat | rat:chef | rat:taster | 312-330 | 14 / 20 | 26 mm | default | chef / taster (head/spine_01) | [crop](episodes/09_rat_rat_rat-chef_rat-taster_t320.jpg) |
| 10 | rat_float | rat:peeler_1 | kitchen | 72-72 | 2 / 2 | 65 mm | default |  / kitchen_cabinets | [crop](episodes/10_rat_float_rat-peeler_1_kitchen_t72.jpg) |
| 11 | needle:rat_prop | obj:tasting_spoon | rat:taster | 288-330 | 22 / 44 | 19 mm | default | tasting_spoon / taster (thighR) | [crop](episodes/11_needle-rat_prop_obj-tasting_spoon_rat-taster_t302.jpg) |
| 12 | needle:rat_prop | obj:bowl_1 | rat:porter_b | 272-288 | 18 / 18 | 21 mm | default | bowl_1 / porter_b (head) | [crop](episodes/12_needle-rat_prop_obj-bowl_1_rat-porter_b_t288.jpg) |
| 13 | poke:prop_prop | kitchen | obj:spider | 50.4-53.5 | 8 / 5.1 | 31 mm | default | kitchen_cabinets / spider_basket | [crop](episodes/13_poke-prop_prop_kitchen_obj-spider_t53.5.jpg) |
| 14 | rat_float | rat:plater | kitchen | 476-476 | 2 / 2 | 60 mm | default |  / kitchen_cabinets | [crop](episodes/14_rat_float_rat-plater_kitchen_t476.jpg) |
| 15 | rat_prop | prop:prop_serving_plate | rat:chef | 394-408 | 16 / 16 | 21 mm | default | prop_serving_plate_merged_MAT_atlas_2 / chef (hips) | [crop](episodes/15_rat_prop_prop-prop_serving_plate_rat-chef_t406.jpg) |
| 16 | rat_sunk | rat:peeler_2 | obj:compost | 526-526 | 2 / 2 | 60 mm | counter |  / compost_bowl | [crop](episodes/16_rat_sunk_rat-peeler_2_obj-compost_t526.jpg) |
| 17 | needle:rat_overlap | rat:scorer | rat:chopper | 272-286 | 16 / 16 | 20 mm | default,counter |  | [crop](episodes/17_needle-rat_overlap_rat-scorer_rat-chopper_t286.jpg) |
| 18 | prop_prop | kitchen | obj:spider | 88-92 | 6 / 6 | 31 mm | default | kitchen_cabinets / spider_basket | [crop](episodes/18_prop_prop_kitchen_obj-spider_t92.jpg) |
| 19 | rat_sunk | rat:porter_b | kitchen | 356-356 | 2 / 2 | 52 mm | default |  / kitchen_cabinets | [crop](episodes/19_rat_sunk_rat-porter_b_kitchen_t356.jpg) |
| 20 | rat_prop | obj:wok_spoon | rat:peeler_2 | 190-198 | 8 / 10 | 25 mm | default,counter | spoon / peeler_2 (hips) | [crop](episodes/20_rat_prop_obj-wok_spoon_rat-peeler_2_t190.jpg) |
| 21 | rat_prop | obj:bowl_2 | rat:plater | 498-498 | 2 / 2 | 50 mm | default | bowl_2 / plater (tail_01) |  |
| 22 | held_vs_surface | kitchen | obj:wok_spoon | 324-324 | 2 / 2 | 50 mm | default,counter | kitchen_counter / spoon |  |
| 23 | rat_rat | rat:cracker_1 | rat:scallion_cut | 302-312 | 10 / 12 | 22 mm | default | cracker_1 / scallion_cut (hips/upper_armR) |  |
| 24 | rat_sunk | rat:plater | kitchen | 478-478 | 2 / 2 | 48 mm | default,counter |  / kitchen_cabinets |  |
| 25 | rat_float | rat:plater | kitchen | 490-490 | 2 / 2 | 47 mm | default |  / kitchen_cabinets |  |
| 26 | needle:rat_prop | misc:letterboard | rat:chopper | 288-330 | 44 / 44 | 10 mm | default,counter | ? / chopper (tail_01) |  |
| 27 | rat_rat | rat:cracker_1 | rat:taster | 402-410 | 10 / 10 | 20 mm | default | cracker_1 / taster (thighL/ear_01L) |  |
| 28 | rat_sunk | rat:chopper | prop:prop_mug | 98-98 | 2 / 2 | 45 mm | default,counter |  / prop_mug_merged_MAT_atlas_2 |  |
| 29 | rat_prop | obj:bowl_1 | rat:chef | 508-508 | 2 / 2 | 45 mm | default | bowl_1 / chef (forearmL) |  |
| 30 | needle:rat_sunk | rat:chopper | misc:letterboard | 330-330 | 2 / 2 | 44 mm | default,counter |  |  |
| 31 | prop_prop | kitchen | obj:spider | 170-172 | 4 / 4 | 31 mm | default | kitchen_cabinets / spider_basket |  |
| 32 | poke:prop_prop | kitchen | obj:spider | 168.5-169.5 | 4 / 3 | 31 mm | default | kitchen_cabinets / spider_basket |  |
| 33 | rat_prop | obj:bowl_1 | rat:peeler_1 | 262-262 | 2 / 2 | 42 mm | default | bowl_1 / peeler_1 (neck) |  |
| 34 | needle:rat_prop | obj:bowl_1 | rat:porter_b | 310-316 | 6 / 8 | 24 mm | default | bowl_1 / porter_b (spine_02) |  |
| 35 | poke:rat_sunk | rat:blancher | obj:pot | 176.5-176.5 | 2 / 2 | 42 mm | default |  / prop_pot_merged_MAT_atlas_2 |  |
| 36 | needle:rat_prop | obj:bowl_1 | rat:porter_b | 294-304 | 4 / 12 | 29 mm | default | bowl_1 / porter_b (thighL) |  |
| 37 | rat_prop | obj:bowl_3 | rat:porter_b | 526-526 | 2 / 2 | 40 mm | default | bowl_3 / porter_b (shinR) |  |
| 38 | rat_prop | obj:bowl_1 | rat:peeler_1 | 520-520 | 2 / 2 | 40 mm | default | bowl_1 / peeler_1 (ear_01R) |  |
| 39 | rat_prop | obj:bowl_1 | rat:scallion_cut | 348-348 | 2 / 2 | 40 mm | default | bowl_1 / scallion_cut (ear_01R) |  |
| 40 | rat_rat | rat:chef | rat:cracker_1 | 388-390 | 4 / 4 | 28 mm | default | chef / cracker_1 (hips/shinR) |  |

## All issue groups (by sample)

Depth = how far one mesh's vertices sit inside the other (BVH closest point + face normal); resting contacts are < 4 mm. `t` is cycle time (open `/kitchen.html?t=<t>`).

`conf=verify`: one side is a merged dressing/room mesh (not a closed solid), so check the close-up before acting.

| kind | conf | a | b | meshes (bone) | worst | samples | t ranges | shot |
|---|---|---|---|---|---|---|---|---|
| obj_float | high | obj:plate_egg |  |  | gap 67 mm | 261 | 0-54,58-296,312-318,322-330,392-598 |  |
| prop_prop | high | obj:bowl_1 | prop:prop_dish_rack | bowl_1 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 153 | 0-254,550-598 |  |
| prop_prop | high | obj:bowl_2 | prop:prop_dish_rack | bowl_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 34 mm | 167 | 0-274,542-598 |  |
| prop_prop | high | obj:bowl_3 | prop:prop_dish_rack | bowl_3 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 152 | 0-274,572-598 |  |
| flicker |  | cam:default | live |  | 1 outliers | 1 | 600 |  |
| rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (head) | depth 32 mm | 204 | 0,16,62-64,70-90,102,116-126,134-140,152… |  |
| rat_prop | high | kitchen | rat:porter_b | kitchen_cabinets / porter_b (ear_01L) | depth 32 mm | 56 | 6-12,24,28,36,44,48-50,56,70-72,82-84,88… |  |
| rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (head) | depth 32 mm | 105 | 12-16,26,48-66,70-72,78-82,86,96,102-108… |  |
| prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_blanched_skin | depth 32 mm | 152 | 170-172,196,204,304-598 |  |
| rat_prop | high | kitchen | rat:peeler_1 | kitchen_cabinets / peeler_1 (toeL) | depth 32 mm | 47 | 18,58-64,76,86-88,94,102,126-130,136,144… |  |
| prop_prop | high | kitchen | obj:spider | kitchen_cabinets / spider_basket | depth 31 mm | 247 | 0-80,88-92,122,130,160,170-172,204-598 |  |
| rat_prop | high | kitchen | rat:porter_a | kitchen_counter / porter_a (thighL) | depth 29 mm | 71 | 2,6-12,24-26,30-32,38,58-60,64-66,72-74,… |  |
| poke:obj_float | high | obj:plate_egg |  |  | gap 51 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| poke:prop_prop | high | obj:bowl_1 | prop:prop_dish_rack | bowl_1 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| poke:prop_prop | high | obj:bowl_2 | prop:prop_dish_rack | bowl_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 34 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| poke:prop_prop | high | obj:bowl_3 | prop:prop_dish_rack | bowl_3 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| needle:obj_float | high | obj:plate_egg |  |  | gap 51 mm | 31 | 270-330 |  |
| needle:prop_prop | high | obj:bowl_2 | prop:prop_dish_rack | bowl_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 34 mm | 31 | 270-330 |  |
| needle:prop_prop | high | obj:bowl_3 | prop:prop_dish_rack | bowl_3 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 31 | 270-330 |  |
| needle:rat_float | high | rat:chef | prop:prop_serving_plate |  / prop_serving_plate_merged_MAT_atlas_2 | gap 62 mm | 30 | 272-330 |  |
| needle:rat_float | high | rat:blancher | kitchen |  / kitchen_cabinets | gap 35 mm | 30 | 272-330 |  |
| rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (tail_01) | depth 26 mm | 118 | 2-4,10,16-18,70-294 |  |
| needle:prop_prop | high | kitchen | obj:spider | kitchen_cabinets / spider_basket | depth 31 mm | 31 | 270-330 |  |
| needle:rat_prop | high | obj:bowl_1 | rat:porter_b | bowl_1 / porter_b (thighR) | depth 50 mm | 21 | 272-288,294-304,310-316,326-328 |  |
| poke:rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (ear_01L) | depth 32 mm | 23 | 155.4-158.5,161.4-162,164.5-167,173.4,17… |  |
| rat_prop | high | prop:stand_chef | rat:chopper | stand_chef_merged_MAT_atlas_2 / chopper (spine_01) | depth 22 mm | 90 | 302-304,308-334,338-350,354-356,362-374,… |  |
| obj_float | high | obj:scallions |  |  | gap 46 mm | 14 | 0-14,28-38 |  |
| rat_prop | high | kitchen | rat:seasoner | kitchen_counter / seasoner (finger_1_02R) | depth 21 mm | 73 | 2,10-12,18,24-28,36,52,60-62,76,124,134-… |  |
| held_vs_surface | high | kitchen | obj:plating_spider | kitchen_counter / spider_basket | depth 41 mm | 13 | 316-324,328,332-336,408,416,432-434 |  |
| rat_prop | high | obj:bowl_2 | rat:scallion_cut | bowl_2 / scallion_cut (ear_01R) | depth 34 mm | 13 | 476-478,506-526 |  |
| rat_prop | high | kitchen | rat:scorer | kitchen_cabinets / scorer (hips) | depth 21 mm | 53 | 30,58-60,82-86,90-92,104-110,114,124,196… |  |
| rat_prop | high | kitchen | rat:plater | kitchen_counter / plater (upper_armL) | depth 21 mm | 48 | 18,24-28,34-36,48-50,70,78-80,118,132-13… |  |
| poke:held_vs_surface | high | kitchen | obj:spider | kitchen_cabinets / dyn_spider_merged_MAT_atlas_2 | depth 36 mm | 10 | 158.5,164.5-167,173.4,181,195-196.4,198.… |  |
| rat_prop | high | kitchen | rat:chopper | kitchen_cabinets / chopper (hips) | depth 22 mm | 43 | 10-12,34,48-50,68,72,110-112,132-134,140… |  |
| rat_rat | high | rat:porter_a | rat:porter_b | porter_a / porter_b (hips/head) | depth 30 mm | 19 | 2-12,274,342,562-566,572-574,580-582,588… |  |
| rat_float | high | rat:porter_b | kitchen |  / kitchen_cabinets | gap 478 mm | 8 | 6-18,280 |  |
| rat_float | high | rat:scallion_wash | kitchen |  / kitchen_counter | gap 374 mm | 6 | 30-38,56 |  |
| held_vs_surface | high | kitchen | obj:wok_spoon | kitchen_counter / spoon | depth 50 mm | 6 | 324,330,402-406,410 |  |
| rat_prop | high | obj:bowl_3 | rat:scallion_cut | bowl_3 / scallion_cut (thighL) | depth 41 mm | 6 | 452,480-482,490,506,558 |  |
| held_vs_surface | high | kitchen | obj:spider | kitchen_cabinets / dyn_spider_merged_MAT_atlas_2 | depth 30 mm | 16 | 86,96-102,116,126-128,136-138,154,164,16… |  |
| rat_float | high | rat:porter_a | kitchen |  / fridge_door_l | gap 247 mm | 5 | 8-12,16,20 |  |
| rat_prop | high | obj:bowl_1 | rat:scallion_cut | bowl_1 / scallion_cut (ear_01R) | depth 40 mm | 5 | 348,454-456,462-464 |  |
| rat_float | high | rat:plater | kitchen |  / kitchen_counter | gap 244 mm | 5 | 436,464,476,490,506 |  |
| needle:rat_sunk | high | rat:porter_b | obj:bowl_1 |  | depth 36 mm | 5 | 296-302,314 |  |
| rat_sunk | high | rat:blancher | kitchen |  / kitchen_cabinets | depth 55 mm | 4 | 84,134-136,196 |  |
| rat_prop | high | obj:bowl_1 | rat:porter_a | bowl_1 / porter_a (shinR) | depth 48 mm | 4 | 254,304,362,510 |  |
| rat_prop | high | obj:bowl_3 | rat:porter_b | bowl_3 / porter_b (upper_armR) | depth 44 mm | 4 | 256,274,526,566 |  |
| rat_prop | high | obj:bowl_3 | rat:porter_a | bowl_3 / porter_a (head) | depth 44 mm | 4 | 274,280,292,366 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:porter_a | stand_noodle_cook_body / porter_a (shinL) | depth 35 mm | 4 | 344-350 |  |
| rat_prop | high | obj:bowl_1 | rat:plater | bowl_1 / plater (ear_01R) | depth 35 mm | 4 | 414,420,428,498 |  |
| poke:rat_sunk | high | rat:blancher | obj:pot |  / prop_pot_merged_MAT_atlas_2 | depth 44 mm | 4 | 156,176.5,195.4-197 |  |
| rat_prop | high | prop:stand_blancher | rat:blancher | stand_blancher_body / blancher (spine_02) | depth 33 mm | 6 | 100-102,138-140,180,192 |  |
| needle:rat_sunk | high | rat:noodle_cook | kitchen |  / kitchen_cabinets | depth 31 mm | 9 | 272-286,330 |  |
| held_vs_surface | high | obj:bowl_2 | obj:pot | bowl_2 / prop_pot_merged_MAT_atlas_2 | depth 39 mm | 3 | 30-32,364 |  |
| rat_float | high | rat:blancher | kitchen |  / kitchen_cabinets | gap 37 mm | 3 | 56-58,162 |  |
| rat_prop | high | obj:bowl_2 | rat:porter_b | bowl_2 / porter_b (tail_07) | depth 48 mm | 3 | 256,274,292 |  |
| rat_prop | high | obj:bowl_1 | rat:peeler_1 | bowl_1 / peeler_1 (neck) | depth 42 mm | 3 | 262,520,536 |  |
| rat_prop | high | obj:bowl_3 | rat:peeler_1 | bowl_3 / peeler_1 (ear_01L) | depth 47 mm | 3 | 282,524,566 |  |
| rat_sunk | high | rat:chef | obj:egg_bowl |  / egg_bowl | depth 45 mm | 3 | 386-390 |  |
| rat_prop | high | obj:bowl_3 | rat:plater | bowl_3 / plater (thighL) | depth 34 mm | 3 | 440,450,492 |  |
| held_vs_holder | high | obj:bowl_1 | rat:scallion_wash | bowl_1 / scallion_wash (upper_armR) | depth 33 mm | 3 | 528-532 |  |
| rat_float | high | rat:noodle_cook | kitchen |  / kitchen_counter | gap 101 mm | 2 | 32,56 |  |
| rat_float | high | rat:peeler_1 | kitchen |  / kitchen_cabinets | gap 65 mm | 2 | 56,72 |  |
| rat_sunk | high | rat:blancher | prop:stand_blancher |  / stand_blancher_body | depth 36 mm | 2 | 100,138 |  |
| rat_sunk | high | rat:blancher | obj:pot |  / prop_pot_merged_MAT_atlas_2 | depth 40 mm | 2 | 118,156 |  |
| rat_prop | high | obj:bowl_1 | rat:porter_b | bowl_1 / porter_b (thighR) | depth 37 mm | 2 | 252-254 |  |
| rat_sunk | high | rat:porter_b | prop:prop_dish_rack |  / prop_dish_rack_merged_MAT_atlas_2 | depth 36 mm | 2 | 256,276 |  |
| rat_prop | high | obj:bowl_2 | rat:porter_a | bowl_2 / porter_a (head) | depth 43 mm | 2 | 274,292 |  |
| rat_prop | high | obj:bowl_3 | rat:cracker_1 | bowl_3 / cracker_1 (tail_14) | depth 39 mm | 2 | 278,538 |  |
| rat_sunk | high | rat:chopper | obj:tomato_2 |  / tom_quartered_3_1 | depth 52 mm | 2 | 296-298 |  |
| rat_prop | high | obj:bowl_2 | rat:plater | bowl_2 / plater (tail_01) | depth 50 mm | 2 | 422,498 |  |
| poke:rat_sunk | high | rat:blancher | kitchen |  / kitchen_cabinets | depth 60 mm | 2 | 155.4,196 |  |
| rat_prop | high | kitchen | rat:peeler_2 | kitchen_counter / peeler_2 (forearmR) | depth 23 mm | 33 | 16-18,70,86,122-124,146,190,208,224,296,… |  |
| rat_sunk | high | rat:scorer | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 38 mm | 1 | 6 |  |
| rat_sunk | high | rat:cracker_2 | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 38 mm | 1 | 26 |  |
| rat_sunk | high | rat:chopper | obj:tomato_3 |  / tom_scored_skin | depth 50 mm | 1 | 46 |  |
| rat_sunk | high | rat:peeler_2 | obj:ice_bath |  / prop_ice_bath_merged_MAT_atlas_2 | depth 57 mm | 1 | 62 |  |
| rat_sunk | high | rat:chopper | prop:prop_mug |  / prop_mug_merged_MAT_atlas_2 | depth 45 mm | 1 | 98 |  |
| rat_float | high | rat:chopper | kitchen |  / kitchen_cabinets | gap 56 mm | 1 | 114 |  |
| rat_sunk | high | rat:peeler_2 | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 38 mm | 1 | 164 |  |
| rat_sunk | high | rat:peeler_1 | kitchen |  / kitchen_cabinets | depth 57 mm | 1 | 204 |  |
| rat_sunk | high | rat:porter_a | kitchen |  / kitchen_counter | depth 43 mm | 1 | 258 |  |
| rat_sunk | high | rat:scorer | obj:tomato_3 |  / tom_quartered_3_1 | depth 40 mm | 1 | 274 |  |
| prop_prop | high | kitchen | obj:bowl_3 | kitchen_counter / bowl_3 | depth 46 mm | 1 | 278 |  |
| rat_prop | high | obj:bowl_2 | rat:peeler_1 | bowl_2 / peeler_1 (neck) | depth 46 mm | 1 | 282 |  |
| rat_sunk | high | rat:scorer | misc:letterboard |  | depth 56 mm | 1 | 292 |  |
| rat_sunk | high | rat:porter_a | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 38 mm | 1 | 298 |  |
| rat_sunk | high | rat:porter_b | kitchen |  / kitchen_cabinets | depth 52 mm | 1 | 356 |  |
| rat_float | high | rat:porter_b | obj:compost |  / compost_contents | gap 46 mm | 1 | 370 |  |
| prop_prop | high | kitchen | obj:noodle_clump_1 | kitchen_counter / dyn_noodles_cooked_merged_FOOD_atlas_18 | depth 49 mm | 1 | 408 |  |
| prop_prop | high | kitchen | obj:noodle_clump_2 | kitchen_counter / dyn_noodles_cooked_merged_FOOD_atlas_18 | depth 36 mm | 1 | 416 |  |
| rat_sunk | high | rat:plater | kitchen |  / kitchen_cabinets | depth 48 mm | 1 | 478 |  |
| rat_prop | high | obj:bowl_1 | rat:chef | bowl_1 / chef (forearmL) | depth 45 mm | 1 | 508 |  |
| rat_sunk | high | rat:peeler_2 | obj:compost |  / compost_bowl | depth 60 mm | 1 | 526 |  |
| needle:rat_sunk | high | rat:chopper | misc:letterboard |  | depth 44 mm | 1 | 330 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:plater | stand_noodle_cook_body / plater (shinR) | depth 33 mm | 1 | 506 |  |
| needle:rat_rat | high | rat:blancher | rat:noodle_cook | blancher / noodle_cook (toeR/hips) | depth 24 mm | 29 | 272-326,330 |  |
| held_vs_surface | high | obj:bowl_3 | obj:pot | bowl_3 / prop_pot_merged_MAT_atlas_2 | depth 32 mm | 2 | 30-32 |  |
| prop_prop | high | kitchen | obj:tomato_1 | kitchen_cabinets / tom_scored_skin | depth 32 mm | 4 | 88-92,122 |  |
| poke:prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_scored_skin | depth 32 mm | 4 | 168.5-169.5,196-196.4 |  |
| rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (hips) | depth 16 mm | 81 | 22,26-30,34-42,46-48,54,58-62,68-72,76-8… |  |
| rat_prop | high | obj:oil_dish | rat:cracker_1 | oil_dish / cracker_1 (ear_01L) | depth 26 mm | 22 | 314-320,330,336-342,350-354,358-362,368,… |  |
| rat_sunk | high | rat:scorer | prop:prop_crock |  / prop_crock_merged_MAT_atlas_2 | depth 32 mm | 1 | 290 |  |
| prop_prop | high | kitchen | obj:tomato_2 | kitchen_cabinets / tom_scored_skin | depth 32 mm | 3 | 128-130,160 |  |
| rat_prop | high | obj:bowl_2 | rat:chopper | bowl_2 / chopper (ear_01R) | depth 32 mm | 1 | 300 |  |
| poke:prop_prop | high | kitchen | obj:spider | kitchen_cabinets / spider_basket | depth 31 mm | 6 | 50.4-53.5,168.5-169.5 |  |
| held_vs_holder | high | obj:plate_egg | rat:cracker_1 | plate_egg / cracker_1 (hips) | depth 29 mm | 8 | 332-342,348,384 |  |
| held_vs_surface | high | obj:bowl_2 | obj:bowl_3 | bowl_2 / bowl_3 | depth 31 mm | 1 | 530 |  |
| rat_prop | high | obj:bowl_1 | rat:cracker_1 | bowl_1 / cracker_1 (thighL) | depth 30 mm | 4 | 256,298-300,412 |  |
| rat_prop | high | kitchen | rat:cracker_1 | kitchen_counter / cracker_1 (upper_armL) | depth 17 mm | 42 | 8-10,72,76,134,146-148,154-156,186,214,2… |  |
| poke:rat_prop | high | obj:tomato_2 | rat:seasoner | tom_blanched_skin / seasoner (hips) | depth 31 mm | 1 | 176.5 |  |
| rat_rat | high | rat:chopper | rat:seasoner | chopper / seasoner (ear_01L/hips) | depth 30 mm | 3 | 390,394,400 |  |
| obj_float | high | obj:tomato_1 |  |  | gap 28 mm | 8 | 72-86 |  |
| rat_sunk | high | rat:seasoner | prop:stand_chef |  / stand_chef_merged_MAT_atlas_2 | depth 30 mm | 1 | 394 |  |
| prop_prop | high | obj:towel | prop:prop_dish_rack | towel / prop_dish_rack_merged_MAT_atlas_2 | depth 13 mm | 300 | 0-598 |  |
| rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter / cracker_2 (forearmL) | depth 18 mm | 34 | 8-10,72,100,128,164-168,220,234,242,266,… |  |
| rat_rat | high | rat:chef | rat:taster | chef / taster (head/spine_01) | depth 26 mm | 11 | 312,316-324,328-330,344,410,510 |  |
| rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (head) | depth 13 mm | 87 | 0-6,16-20,32,40-46,50,58,66,74-76,82-84,… |  |
| rat_prop | high | obj:bowl_3 | rat:peeler_2 | bowl_3 / peeler_2 (ear_01L) | depth 29 mm | 2 | 542,564 |  |
| rat_rat | high | rat:chopper | rat:scorer | chopper / scorer (thighL/hips) | depth 27 mm | 7 | 4,36,118,276,290-292,532 |  |
| rat_prop | high | prop:prop_jars | rat:noodle_cook | prop_jars_merged_FOOD_atlas / noodle_cook (tail_04) | depth 29 mm | 1 | 32 |  |
| rat_prop | high | prop:prop_mug | rat:chopper | prop_mug_merged_MAT_atlas_2 / chopper (hips) | depth 29 mm | 2 | 78,98 |  |
| rat_prop | high | obj:bowl_1 | rat:seasoner | bowl_1 / seasoner (ear_01L) | depth 29 mm | 1 | 506 |  |
| held_vs_surface | high | obj:plating_spider | obj:pot | spider_basket / prop_pot_merged_MAT_atlas_2 | depth 25 mm | 11 | 316-318,322-338 |  |
| rat_rat | high | rat:chef | rat:peeler_1 | chef / peeler_1 (hips/head) | depth 29 mm | 1 | 520 |  |
| rat_rat | high | rat:chef | rat:cracker_1 | chef / cracker_1 (hips/shinR) | depth 28 mm | 3 | 388-390,410 |  |
| rat_rat | high | rat:cracker_1 | rat:porter_a | cracker_1 / porter_a (tail_01/hips) | depth 28 mm | 2 | 256,358 |  |
| held_vs_holder | high | obj:bowl_2 | rat:porter_b | bowl_2 / porter_b (finger_4_02R) | depth 27 mm | 5 | 280,534-540 |  |
| needle:rat_rat | high | rat:chopper | rat:scorer | chopper / scorer (forearmR/spine_01) | depth 24 mm | 13 | 272-286,294-302 |  |
| rat_prop | high | obj:wok_spoon | rat:peeler_2 | spoon / peeler_2 (hips) | depth 25 mm | 11 | 152-156,160,190-194,198,232-234,238 |  |
| rat_rat | high | rat:cracker_1 | rat:taster | cracker_1 / taster (hips/head) | depth 23 mm | 16 | 302-308,318-320,328,384,392-396,402-410 |  |
| rat_prop | high | prop:prop_cookbooks | rat:blancher | prop_cookbooks_merged_MAT_atlas_2 / blancher (ear_01L) | depth 12 mm | 99 | 0,16-20,70-76,208-212,220,224-234,238-24… |  |
| rat_sunk | high | rat:peeler_1 | obj:salt |  / prop_salt_merged_MAT_atlas_2 | depth 28 mm | 1 | 64 |  |
| rat_rat | high | rat:chef | rat:plater | chef / plater (hips/head) | depth 28 mm | 2 | 476,484 |  |
| held_vs_surface | high | kitchen | obj:scallions | kitchen_counter / scal_whole_leaves | depth 27 mm | 2 | 20-22 |  |
| rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (head) | depth 11 mm | 66 | 72-76,84-98,102,112-128,134-138,150-158,… |  |
| held_vs_holder | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (ear_01L) | depth 25 mm | 8 | 450-452,462-464,474-476,490-492 |  |
| held_vs_surface | high | obj:colander | obj:plating_spider | colander_body / spider_basket | depth 26 mm | 4 | 410,416-418,426 |  |
| held_vs_holder | high | obj:egg_bowl | rat:cracker_1 | egg_bowl / cracker_1 (spine_01) | depth 25 mm | 7 | 300-310,320 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 10 | 50.4-51,181-183.5,194-196 |  |
| rat_prop | high | obj:pot | rat:cracker_2 | prop_pot_merged_MAT_atlas_2 / cracker_2 (hips) | depth 26 mm | 3 | 48,374-376 |  |
| rat_sunk | high | rat:blancher | prop:stand_porters_group |  / stand_porter_a_merged_MAT_atlas_2 | depth 27 mm | 1 | 28 |  |
| rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (head/hips) | depth 25 mm | 7 | 36,48,68,94,98,120,124 |  |
| rat_rat | high | rat:chef | rat:seasoner | chef / seasoner (hips/finger_1_02L) | depth 26 mm | 2 | 394,400 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:blancher | stand_noodle_cook_body / blancher (footL) | depth 26 mm | 3 | 64-68 |  |
| held_vs_holder | high | obj:colander | rat:plater | colander_body / plater (hips) | depth 25 mm | 5 | 400-402,442-446 |  |
| rat_prop | high | kitchen | rat:taster | kitchen_counter / taster (forearmL) | depth 18 mm | 26 | 16-18,24-26,32-34,40,86-88,106,144-146,1… |  |
| rat_prop | high | obj:wok | rat:plater | prop_wok_merged_MAT_atlas_2 / plater (spine_01) | depth 25 mm | 4 | 452,470,476,490 |  |
| rat_rat | high | rat:blancher | rat:chopper | blancher / chopper (shinL/hips) | depth 26 mm | 2 | 10,44 |  |
| rat_rat | high | rat:cracker_2 | rat:porter_b | cracker_2 / porter_b (hips/thighR) | depth 26 mm | 2 | 526,530 |  |
| rat_prop | high | obj:bowl_3 | rat:cracker_2 | bowl_3 / cracker_2 (ear_01L) | depth 25 mm | 3 | 506-510 |  |
| needle:rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (thighR) | depth 19 mm | 22 | 288-330 |  |
| rat_prop | high | obj:plating_spider | rat:cracker_1 | spider_basket / cracker_1 (thighR) | depth 25 mm | 3 | 412,416,424 |  |
| poke:held_vs_holder | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 6 | 166.4-169.5,175.5-176.5 |  |
| rat_rat | high | rat:peeler_2 | rat:plater | peeler_2 / plater (spine_01/hips) | depth 26 mm | 1 | 402 |  |
| poke:rat_prop | high | obj:wok_spoon | rat:peeler_2 | spoon / peeler_2 (hips) | depth 24 mm | 7 | 155.4-156,161.4,193.4-194,196.4-197 |  |
| poke:rat_float | high | rat:blancher | kitchen |  / kitchen_cabinets | gap 25 mm | 2 | 162,169.5 |  |
| rat_rat | high | rat:chopper | rat:peeler_1 | chopper / peeler_1 (hips/hips) | depth 25 mm | 2 | 54,74 |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 5 | 128-132,140-142 |  |
| rat_prop | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 5 | 144-146,152,158-160 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 5 | 206-210,218-220 |  |
| held_vs_holder | high | obj:oil_dish | rat:chef | oil_dish / chef (ear_01L) | depth 25 mm | 3 | 302,306-308 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 5 | 166-170,176-178 |  |
| rat_rat | high | rat:cracker_1 | rat:peeler_1 | cracker_1 / peeler_1 (hips/thighR) | depth 25 mm | 4 | 52,542,548-550 |  |
| rat_prop | high | obj:plating_spider | rat:plater | spider_basket / plater (ear_01L) | depth 26 mm | 1 | 394 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:cracker_2 | tom_scored_skin / cracker_2 (hips) | depth 25 mm | 2 | 50.4-51 |  |
| held_vs_holder | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (ear_01L) | depth 24 mm | 4 | 352-356,364 |  |
| rat_prop | high | prop:stand_porters_group | rat:porter_b | stand_porter_a_merged_MAT_atlas_2 / porter_b (head) | depth 20 mm | 17 | 26-28,32,66,106,250,394,402,408,426,442,… |  |
| held_vs_holder | high | obj:oil_dish | rat:taster | oil_dish / taster (ear_01L) | depth 25 mm | 2 | 298-300 |  |
| rat_prop | high | obj:tomato_1 | rat:cracker_2 | tom_scored_skin / cracker_2 (hips) | depth 25 mm | 2 | 4,50 |  |
| rat_prop | high | prop:prop_dish_rack | rat:scallion_wash | prop_dish_rack_merged_MAT_atlas_2 / scallion_wash (hips) | depth 25 mm | 2 | 550-552 |  |
| rat_prop | high | obj:tomato_3 | rat:blancher | tom_scored_skin / blancher (ear_01L) | depth 23 mm | 7 | 120-124,132,158-162 |  |
| rat_prop | high | obj:dish_whites | rat:peeler_2 | dish_whites / peeler_2 (hips) | depth 25 mm | 1 | 354 |  |
| rat_rat | high | rat:porter_a | rat:scallion_wash | porter_a / scallion_wash (spine_01/finger_4_02R) | depth 20 mm | 18 | 254,392,400,408,414,422,426-428,432,440,… |  |
| rat_prop | high | obj:egg_bowl | rat:chef | egg_bowl / chef (spine_01) | depth 24 mm | 5 | 302,308,386-390 |  |
| poke:held_vs_holder | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 4 | 161.4-164.5 |  |
| prop_prop | high | obj:tomato_2 | obj:tomato_3 | tom_whole_skin / tom_whole_skin | depth 22 mm | 11 | 0-2,282-298 |  |
| rat_prop | high | obj:bowl_1 | rat:scallion_wash | bowl_1 / scallion_wash (thighR) | depth 25 mm | 2 | 520,552 |  |
| rat_prop | high | prop:stand_porters_group | rat:blancher | stand_porter_a_merged_MAT_atlas_2 / blancher (hips) | depth 24 mm | 4 | 6-8,28-30 |  |
| held_vs_holder | high | obj:bowl_1 | rat:peeler_1 | bowl_1 / peeler_1 (upper_armL) | depth 24 mm | 4 | 524,528-532 |  |
| prop_prop | high | obj:dish_greens | prop:prop_mug | dish_greens / prop_mug_merged_MAT_atlas_2 | depth 23 mm | 6 | 478-488 |  |
| prop_prop | high | obj:bowl_1 | obj:towel | bowl_1 / towel | depth 9 mm | 152 | 0-254,552-598 |  |
| held_vs_surface | high | kitchen | obj:pot | kitchen_cabinets / prop_pot_merged_MAT_atlas_2 | depth 25 mm | 1 | 354 |  |
| rat_prop | high | obj:tomato_2 | rat:peeler_1 | tom_peeled_flesh / peeler_1 (head) | depth 23 mm | 6 | 130,182-184,190,194-196 |  |
| poke:rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (hips) | depth 16 mm | 26 | 50.4-51,53.5,155.4,157.5-158.5,161.4-162… |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 3 | 198-202 |  |
| held_vs_holder | high | obj:tomato_1 | rat:chopper | tom_whole_skin / chopper (head) | depth 24 mm | 2 | 298-300 |  |
| rat_prop | high | prop:prop_dish_rack | rat:porter_b | prop_dish_rack_merged_MAT_atlas_2 / porter_b (thighL) | depth 24 mm | 4 | 252-256,276 |  |
| held_vs_holder | high | obj:tomato_1 | rat:scorer | tom_whole_skin / scorer (head) | depth 24 mm | 2 | 6-8 |  |
| held_vs_holder | high | obj:tomato_2 | rat:chopper | tom_whole_skin / chopper (head) | depth 24 mm | 2 | 6-8 |  |
| held_vs_holder | high | obj:tomato_3 | rat:scorer | tom_whole_skin / scorer (head) | depth 24 mm | 2 | 14-16 |  |
| rat_prop | high | obj:plating_spider | rat:seasoner | spider_basket / seasoner (ear_01L) | depth 24 mm | 1 | 404 |  |
| poke:prop_prop | high | obj:towel | prop:prop_dish_rack | towel / prop_dish_rack_merged_MAT_atlas_2 | depth 13 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| rat_prop | high | obj:egg_bowl | rat:taster | egg_bowl / taster (hips) | depth 22 mm | 9 | 302-310,318-320,362-364 |  |
| poke:rat_prop | high | obj:tomato_3 | rat:blancher | tom_scored_skin / blancher (ear_01R) | depth 24 mm | 3 | 157.5,161.4-162 |  |
| rat_rat | high | rat:cracker_1 | rat:scallion_cut | cracker_1 / scallion_cut (hips/upper_armR) | depth 22 mm | 9 | 302,306-312,328,342,356-358 |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 2 | 162-164 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 2 | 240-242 |  |
| held_vs_holder | high | obj:bowl_3 | rat:scallion_cut | bowl_3 / scallion_cut (upper_armR) | depth 24 mm | 2 | 566-568 |  |
| poke:rat_prop | high | prop:stand_blancher | rat:blancher | stand_blancher_body / blancher (ear_01L) | depth 24 mm | 2 | 180.4-181 |  |
| poke:held_vs_holder | high | obj:tomato_2 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 2 | 198.5-199.5 |  |
| rat_rat | high | rat:porter_b | rat:seasoner | porter_b / seasoner (head/hips) | depth 24 mm | 1 | 364 |  |
| rat_prop | high | obj:oil_dish | rat:chef | oil_dish / chef (shinR) | depth 23 mm | 3 | 386-390 |  |
| poke:prop_prop | high | obj:pot | obj:tomato_3 | prop_pot_merged_MAT_atlas_2 / tom_blanched_skin | depth 22 mm | 6 | 175.5-176.5,194-197 |  |
| held_vs_surface | high | obj:bowl_2 | obj:tomato_1 | bowl_2 / tom_whole_skin | depth 24 mm | 1 | 300 |  |
| prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 300 | 0-598 |  |
| prop_prop | high | kitchen | obj:egg_bowl | kitchen_cabinets / egg_bowl | depth 8 mm | 139 | 322-598 |  |
| rat_rat | high | rat:peeler_1 | rat:seasoner | peeler_1 / seasoner (hips/thighL) | depth 24 mm | 1 | 58 |  |
| rat_rat | high | rat:peeler_1 | rat:peeler_2 | peeler_1 / peeler_2 (spine_01/head) | depth 23 mm | 4 | 160,182,508-510 |  |
| rat_prop | high | kitchen | rat:scallion_wash | kitchen_counter / scallion_wash (finger_4_01R) | depth 12 mm | 36 | 2-4,12,70,100,116-118,144,158-160,168-17… |  |
| prop_prop | high | obj:tomato_2 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 23 mm | 2 | 0-2 |  |
| rat_rat | high | rat:scallion_wash | rat:seasoner | scallion_wash / seasoner (spine_01/head) | depth 23 mm | 2 | 518,522 |  |
| rat_prop | high | obj:tomato_2 | rat:chopper | tom_quartered_2_1 / chopper (spine_02) | depth 22 mm | 5 | 36,72-74,296-298 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:porter_b | prop_fruit_bowl_merged_MAT_atlas_2 / porter_b (spine_01) | depth 23 mm | 3 | 376-378,506 |  |
| rat_rat | high | rat:porter_a | rat:scallion_cut | porter_a / scallion_cut (ear_01R/thighR) | depth 23 mm | 2 | 358,378 |  |
| rat_prop | high | prop:prop_serving_plate | rat:chef | prop_serving_plate_merged_MAT_atlas_2 / chef (hips) | depth 21 mm | 8 | 394-408 |  |
| prop_prop | high | obj:pot | obj:tomato_1 | prop_pot_merged_MAT_atlas_2 / tom_blanched_skin | depth 24 mm | 1 | 118 |  |
| needle:prop_prop | high | obj:towel | prop:prop_dish_rack | towel / prop_dish_rack_merged_MAT_atlas_2 | depth 13 mm | 31 | 270-330 |  |
| rat_rat | high | rat:peeler_1 | rat:porter_b | peeler_1 / porter_b (spine_02/ear_01L) | depth 18 mm | 16 | 22,556-560,564-566,570-574,580-582,588-5… |  |
| held_vs_surface | high | kitchen | obj:egg_1 | kitchen_counter / egg_whole | depth 23 mm | 3 | 36-40 |  |
| rat_prop | high | obj:plate_egg | rat:taster | plate_egg / taster (shoulderL) | depth 18 mm | 18 | 298-306,310,318-320,332,360,384,394-396,… |  |
| poke:rat_prop | high | obj:tomato_1 | rat:peeler_1 | tom_peeled_flesh / peeler_1 (head) | depth 23 mm | 3 | 50.4,157.5-158.5 |  |
| held_vs_surface | high | obj:tomato_1 | obj:tomato_3 | tom_scored_skin / tom_scored_skin | depth 23 mm | 1 | 54 |  |
| prop_prop | high | obj:tomato_1 | obj:tomato_2 | tom_whole_skin / tom_whole_skin | depth 22 mm | 6 | 0-2,290-296 |  |
| rat_prop | high | obj:wok_eggs | rat:cracker_1 | scrambled_egg / cracker_1 (thighL) | depth 22 mm | 4 | 348,372,384-386 |  |
| rat_rat | high | rat:chopper | rat:taster | chopper / taster (thighR/hips) | depth 23 mm | 3 | 86,106,528 |  |
| prop_prop | high | obj:pot | obj:tomato_2 | prop_pot_merged_MAT_atlas_2 / tom_blanched_skin | depth 23 mm | 2 | 134,156 |  |
| rat_prop | high | prop:prop_jars | rat:porter_b | prop_jars_merged_FOOD_atlas / porter_b (tail_11) | depth 23 mm | 2 | 380-382 |  |
| rat_sunk | high | rat:chopper | prop:prop_letterboard |  / prop_letterboard_merged_MAT_atlas_2 | depth 23 mm | 1 | 274 |  |
| rat_rat | high | rat:blancher | rat:scallion_cut | blancher / scallion_cut (hips/head) | depth 22 mm | 4 | 510,540-544 |  |
| poke:rat_rat | high | rat:peeler_1 | rat:peeler_2 | peeler_1 / peeler_2 (spine_01/ear_01R) | depth 22 mm | 3 | 50.4,158.5,194.4 |  |
| rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (footL) | depth 6 mm | 54 | 12,62,80,184-186,208,232-234,240-242,256… |  |
| poke:held_vs_surface | high | obj:tomato_1 | obj:tomato_2 | tom_scored_skin / tom_scored_skin | depth 22 mm | 2 | 52.5-53.5 |  |
| rat_rat | high | rat:peeler_2 | rat:porter_a | peeler_2 / porter_a (head/spine_01) | depth 20 mm | 8 | 264,272,284,526-528,538,544-546 |  |
| rat_prop | high | obj:dish_whites | rat:blancher | dish_whites / blancher (shinR) | depth 23 mm | 1 | 34 |  |
| held_vs_surface | high | obj:tomato_2 | obj:tomato_3 | tom_scored_skin / tom_scored_skin | depth 23 mm | 1 | 114 |  |
| rat_prop | high | obj:tomato_3 | rat:peeler_2 | tom_peeling_skin / peeler_2 (head) | depth 23 mm | 1 | 228 |  |
| held_vs_surface | high | kitchen | obj:egg_4 | kitchen_counter / egg_whole | depth 22 mm | 3 | 110,114-116 |  |
| held_vs_surface | high | kitchen | obj:egg_2 | kitchen_counter / egg_whole | depth 22 mm | 2 | 62-64 |  |
| rat_prop | high | obj:egg_1 | rat:peeler_1 | egg_cracked / peeler_1 (spine_01) | depth 23 mm | 1 | 52 |  |
| rat_prop | high | obj:wok_spoon | rat:cracker_1 | spoon / cracker_1 (head) | depth 16 mm | 22 | 416-418,422-426,430-432,438,444-446,452-… |  |
| poke:rat_prop | high | kitchen | rat:seasoner | kitchen_counter / seasoner (upper_armL) | depth 20 mm | 10 | 50.4-53.5,155.4-156,169.5,182.5,193.4,19… |  |
| rat_prop | high | obj:plating_spider | rat:scallion_cut | spider_basket / scallion_cut (shinR) | depth 22 mm | 1 | 348 |  |
| held_vs_surface | high | kitchen | obj:egg_3 | kitchen_counter / egg_whole | depth 22 mm | 2 | 88-90 |  |
| held_vs_holder | high | obj:bowl_1 | rat:porter_a | bowl_1 / porter_a (finger_4_02R) | depth 22 mm | 2 | 258-260 |  |
| rat_rat | high | rat:plater | rat:taster | plater / taster (spine_01/hips) | depth 22 mm | 1 | 464 |  |
| rat_prop | high | obj:colander | rat:cracker_1 | colander_body / cracker_1 (spine_01) | depth 18 mm | 15 | 414-442 |  |
| poke:rat_prop | high | kitchen | rat:chopper | kitchen_counter / chopper (forearmL) | depth 20 mm | 9 | 50.4,158.5,164.5-167,173.4,181-183.5 |  |
| held_vs_surface | high | obj:dish_whites | obj:wok_eggs | dish_whites / scrambled_egg | depth 22 mm | 2 | 356-358 |  |
| rat_prop | high | prop:prop_board | rat:chopper | prop_board_merged_MAT_atlas_2 / chopper (footR) | depth 19 mm | 12 | 2-8,14-18,260,296-298,534,542 |  |
| held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (spine_01) | depth 11 mm | 36 | 82-84,96-102,112-120,124-126,134-140,150… |  |
| rat_rat | high | rat:cracker_2 | rat:porter_a | cracker_2 / porter_a (head/spine_02) | depth 22 mm | 2 | 302,508 |  |
| rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (hips) | depth 6 mm | 53 | 0,4,8,14,24,30,40,46-48,52,60,66,78-80,8… |  |
| rat_prop | high | obj:tomato_1 | rat:chopper | tom_whole_skin / chopper (ear_01L) | depth 20 mm | 6 | 10-12,20,276,282,296 |  |
| rat_rat | high | rat:blancher | rat:scorer | blancher / scorer (spine_01/hips) | depth 22 mm | 2 | 46,90 |  |
| held_vs_holder | high | obj:bowl_3 | rat:blancher | bowl_3 / blancher (upper_armL) | depth 22 mm | 2 | 566-568 |  |
| rat_rat | high | rat:peeler_2 | rat:scorer | peeler_2 / scorer (spine_01/thighR) | depth 21 mm | 5 | 144,506,550-552,556 |  |
| rat_prop | high | obj:tomato_2 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 21 mm | 4 | 182,194-196,204 |  |
| poke:rat_sunk | high | rat:peeler_1 | obj:ice_bath |  / prop_ice_bath_merged_ICE_cubes | depth 22 mm | 1 | 168.5 |  |
| rat_prop | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (thighR) | depth 21 mm | 2 | 454,468 |  |
| rat_prop | high | obj:towel | rat:scallion_wash | towel / scallion_wash (hips) | depth 22 mm | 1 | 550 |  |
| prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 120 | 0-28,386,392-598 |  |
| held_vs_holder | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 20 mm | 4 | 80-84,96 |  |
| rat_prop | high | obj:tomato_3 | rat:peeler_1 | tom_blanched_skin / peeler_1 (thighL) | depth 20 mm | 4 | 204,222-226 |  |
| rat_prop | high | obj:dish_whites | rat:chef | dish_whites / chef (ear_01L) | depth 21 mm | 1 | 390 |  |
| rat_rat | high | rat:porter_a | rat:seasoner | porter_a / seasoner (spine_01/ear_01L) | depth 21 mm | 1 | 508 |  |
| rat_prop | high | obj:tomato_2 | rat:blancher | tom_scored_skin / blancher (upper_armL) | depth 21 mm | 1 | 124 |  |
| held_vs_holder | high | obj:egg_1 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 20 mm | 3 | 30-32,46 |  |
| rat_rat | high | rat:cracker_2 | rat:seasoner | cracker_2 / seasoner (ear_01R/spine_02) | depth 19 mm | 6 | 34-38,80,86-88 |  |
| held_vs_holder | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 3 | 106-108,122 |  |
| held_vs_surface | high | obj:pot | obj:spider | prop_pot_merged_MAT_atlas_2 / spider_basket | depth 20 mm | 5 | 118,156,176-178,194 |  |
| rat_prop | high | obj:tomato_1 | rat:scorer | tom_peeled_flesh / scorer (ear_01L) | depth 21 mm | 2 | 162,286 |  |
| rat_rat | high | rat:cracker_1 | rat:seasoner | cracker_1 / seasoner (head/spine_02) | depth 20 mm | 3 | 60-62,114 |  |
| rat_prop | high | obj:plate_egg | rat:blancher | plate_egg / blancher (spine_01) | depth 21 mm | 1 | 56 |  |
| rat_prop | high | prop:stand_chef | rat:taster | stand_chef_merged_MAT_atlas_2 / taster (hips) | depth 18 mm | 9 | 302-306,310,318-320,362-364,384 |  |
| held_vs_holder | high | obj:egg_2 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 2 | 56-58 |  |
| poke:rat_rat | high | rat:peeler_1 | rat:seasoner | peeler_1 / seasoner (spine_01/ear_01L) | depth 21 mm | 1 | 176.5 |  |
| rat_prop | high | obj:tomato_3 | rat:chopper | tom_scored_skin / chopper (spine_02) | depth 20 mm | 2 | 46,296 |  |
| rat_rat | high | rat:cracker_2 | rat:scorer | cracker_2 / scorer (hips/hips) | depth 20 mm | 2 | 76,506 |  |
| held_vs_holder | high | obj:dish_whites | rat:taster | dish_whites / taster (finger_1_02L) | depth 20 mm | 2 | 358,362 |  |
| rat_prop | high | prop:prop_board | rat:porter_a | prop_board_merged_MAT_atlas_2 / porter_a (forearmL) | depth 19 mm | 6 | 298,302,372-374,554-556 |  |
| poke:held_vs_surface | high | obj:tomato_1 | obj:tomato_3 | tom_scored_skin / tom_scored_skin | depth 20 mm | 1 | 53.5 |  |
| rat_prop | high | obj:oil_dish | rat:taster | oil_dish / taster (toeR) | depth 20 mm | 2 | 310,504 |  |
| held_vs_holder | high | obj:bowl_2 | rat:chopper | bowl_2 / chopper (finger_4_02R) | depth 19 mm | 3 | 534-538 |  |
| rat_prop | high | prop:prop_board | rat:scorer | prop_board_merged_MAT_atlas_2 / scorer (forearmR) | depth 19 mm | 5 | 2,6,12,16,282 |  |
| rat_prop | high | obj:tasting_spoon | rat:scallion_cut | tasting_spoon / scallion_cut (head) | depth 16 mm | 14 | 300,306-308,316-326,330-332,338-340,358 |  |
| rat_rat | high | rat:scallion_cut | rat:scallion_wash | scallion_cut / scallion_wash (spine_01/ear_01L) | depth 19 mm | 4 | 54,58-60,64 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:scorer | tom_peeled_flesh / scorer (ear_01L) | depth 20 mm | 1 | 162 |  |
| held_vs_surface | high | obj:recipe_card | obj:tomato_2 | recipe_card / tom_blanched_skin | depth 20 mm | 2 | 82,170 |  |
| obj_float | high | obj:bowl_1 |  |  | gap 20 mm | 1 | 550 |  |
| poke:rat_prop | high | kitchen | rat:peeler_1 | kitchen_counter / peeler_1 (finger_4_02L) | depth 16 mm | 12 | 157.5,163.5-164.5,167,173.4-174,181-183.… |  |
| rat_prop | high | prop:stand_porters_group | rat:cracker_1 | stand_porter_a_merged_MAT_atlas_2 / cracker_1 (handR) | depth 14 mm | 18 | 146,210,214-216,254,260-262,268,542,572-… |  |
| held_vs_surface | high | obj:oil_dish | obj:wok_spoon | oil_dish / spoon | depth 20 mm | 1 | 330 |  |
| held_vs_surface | high | kitchen | obj:tomato_3 | kitchen_counter / tom_blanched_skin | depth 19 mm | 3 | 110-112,212 |  |
| held_vs_holder | high | obj:bowl_1 | rat:porter_b | bowl_1 / porter_b (thighR) | depth 19 mm | 3 | 258-262 |  |
| needle:rat_prop | high | kitchen | rat:chopper | kitchen_counter / chopper (tail_06) | depth 13 mm | 21 | 288-320,324-330 |  |
| rat_rat | high | rat:chef | rat:porter_a | chef / porter_a (hips/head) | depth 19 mm | 2 | 510,524 |  |
| rat_prop | high | prop:prop_board | rat:peeler_2 | prop_board_merged_MAT_atlas_2 / peeler_2 (shinL) | depth 19 mm | 4 | 164,202,246,534 |  |
| poke:prop_prop | high | obj:bowl_1 | obj:towel | bowl_1 / towel | depth 9 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| prop_prop | high | obj:pot | obj:tomato_3 | prop_pot_merged_MAT_atlas_2 / tom_scored_skin | depth 19 mm | 3 | 176-178,194 |  |
| rat_prop | high | kitchen | rat:scallion_cut | kitchen_counter / scallion_cut (finger_1_02R) | depth 15 mm | 14 | 36-38,50-52,216,302,332,494-496,502,508-… |  |
| poke:rat_prop | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (finger_4_02R) | depth 19 mm | 2 | 158.5,167 |  |
| rat_prop | high | obj:ladle | rat:porter_b | dyn_ladle_merged_MAT_atlas_2 / porter_b (hips) | depth 19 mm | 1 | 18 |  |
| rat_prop | high | obj:dish_greens | rat:scallion_wash | dish_greens / scallion_wash (forearmR) | depth 19 mm | 1 | 66 |  |
| held_vs_surface | high | obj:spider | prop:stand_blancher | dyn_spider_merged_MAT_atlas_2 / stand_blancher_body | depth 19 mm | 1 | 182 |  |
| rat_sunk | high | rat:porter_b | prop:prop_jars |  / prop_jars_merged_FOOD_atlas_5 | depth 19 mm | 1 | 380 |  |
| held_vs_surface | high | obj:tomato_1 | prop:prop_board | tom_whole_skin / prop_board_merged_MAT_atlas_2 | depth 19 mm | 2 | 6,164 |  |
| rat_prop | high | obj:tasting_spoon | rat:porter_a | tasting_spoon / porter_a (thighR) | depth 19 mm | 1 | 358 |  |
| held_vs_surface | high | kitchen | obj:tomato_2 | kitchen_counter / tom_whole_skin | depth 19 mm | 2 | 4,90 |  |
| held_vs_surface | high | obj:tomato_2 | prop:prop_board | tom_whole_skin / prop_board_merged_MAT_atlas_2 | depth 19 mm | 2 | 6,202 |  |
| rat_prop | high | obj:tomato_2 | rat:cracker_2 | tom_scored_skin / cracker_2 (upper_armR) | depth 19 mm | 2 | 52,80 |  |
| rat_prop | high | obj:egg_3 | rat:cracker_1 | egg_cracked / cracker_1 (forearmR) | depth 18 mm | 3 | 92-94,98 |  |
| rat_rat | high | rat:blancher | rat:cracker_2 | blancher / cracker_2 (chest/finger_4_02L) | depth 19 mm | 1 | 572 |  |
| rat_prop | high | obj:pot | rat:seasoner | prop_pot_merged_MAT_atlas_2 / seasoner (shoulderR) | depth 18 mm | 3 | 48,362-364 |  |
| rat_rat | high | rat:chopper | rat:scallion_cut | chopper / scallion_cut (ear_01R/spine_01) | depth 18 mm | 2 | 526,530 |  |
| held_vs_holder | high | obj:salt | rat:seasoner | prop_salt_merged_MAT_atlas_2 / seasoner (spine_02) | depth 18 mm | 4 | 148-150,162-164 |  |
| poke:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| rat_prop | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (spine_02) | depth 17 mm | 6 | 12,18,310,340-342,348 |  |
| poke:rat_rat | high | rat:chopper | rat:peeler_1 | chopper / peeler_1 (hips/hips) | depth 18 mm | 2 | 51,53.5 |  |
| poke:rat_prop | high | prop:prop_board | rat:peeler_2 | prop_board_merged_MAT_atlas_2 / peeler_2 (forearmL) | depth 18 mm | 1 | 163.5 |  |
| rat_prop | high | obj:tasting_spoon | rat:cracker_1 | tasting_spoon / cracker_1 (shinL) | depth 14 mm | 15 | 306-308,328,348,354-356,364-370,376-382,… |  |
| prop_prop | high | obj:tomato_3 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 16 mm | 7 | 0-12 |  |
| prop_prop | high | kitchen | obj:noodle_clump_3 | kitchen_counter / dyn_noodles_cooked_merged_FOOD_atlas_18 | depth 18 mm | 1 | 428 |  |
| rat_prop | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (thighL) | depth 17 mm | 4 | 162,184-186,224 |  |
| rat_prop | high | obj:salt | rat:seasoner | prop_salt_merged_FOOD_atlas_6 / seasoner (head) | depth 18 mm | 1 | 152 |  |
| rat_prop | high | prop:prop_candle | rat:porter_b | candle_wax / porter_b (spine_01) | depth 18 mm | 1 | 364 |  |
| rat_prop | high | obj:compost | rat:noodle_cook | compost_bowl / noodle_cook (spine_01) | depth 18 mm | 1 | 536 |  |
| poke:rat_prop | high | obj:pot | rat:blancher | prop_pot_merged_MAT_atlas_2 / blancher (spine_01) | depth 16 mm | 7 | 155.4-157.5,176.5,195.4-198.5 |  |
| held_vs_holder | high | obj:carton | rat:porter_a | carton / porter_a (head) | depth 18 mm | 3 | 18-22 |  |
| rat_prop | high | obj:egg_2 | rat:porter_a | egg_whole / porter_a (upper_armL) | depth 18 mm | 3 | 18-22 |  |
| prop_prop | high | obj:tomato_1 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 18 mm | 2 | 0-2 |  |
| rat_sunk | high | rat:scorer | kitchen |  / kitchen_cabinets | depth 18 mm | 1 | 90 |  |
| poke:rat_prop | high | kitchen | rat:porter_a | kitchen_counter / porter_a (finger_1_02R) | depth 14 mm | 14 | 50.4-52.5,157.5-158.5,164.5-167,181,193.… |  |
| rat_prop | high | obj:carton | rat:cracker_2 | carton / cracker_2 (ear_01L) | depth 17 mm | 4 | 56,108,132,138 |  |
| rat_prop | high | obj:tomato_2 | rat:seasoner | tom_scored_skin / seasoner (head) | depth 18 mm | 1 | 80 |  |
| held_vs_holder | high | obj:carton | rat:cracker_2 | carton / cracker_2 (ear_01R) | depth 18 mm | 2 | 134-136 |  |
| rat_prop | high | obj:scallions | rat:peeler_1 | scal_whole_leaves / peeler_1 (spine_02) | depth 18 mm | 1 | 22 |  |
| poke:held_vs_surface | high | obj:tomato_1 | prop:prop_board | tom_peeled_flesh / prop_board_merged_MAT_atlas_2 | depth 18 mm | 1 | 163.5 |  |
| rat_rat | high | rat:peeler_2 | rat:scallion_cut | peeler_2 / scallion_cut (spine_01/ear_01R) | depth 17 mm | 3 | 296,354,542 |  |
| needle:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 31 | 270-330 |  |
| rat_prop | high | obj:egg_1 | rat:porter_a | egg_whole / porter_a (upper_armR) | depth 17 mm | 3 | 18-22 |  |
| prop_prop | high | kitchen | obj:wok_eggs | kitchen_counter / scrambled_egg | depth 18 mm | 1 | 386 |  |
| held_vs_surface | high | obj:pot | prop:prop_fruit_bowl | prop_pot_merged_MAT_atlas_2 / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 17 mm | 3 | 34-36,376 |  |
| rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (tail_01) | depth 9 mm | 26 | 412-416,426,430-434,438-440,444-448,454,… |  |
| held_vs_surface | high | obj:noodles | obj:plating_spider | dyn_noodles_cooked_merged_FOOD_atlas_18 / spider_basket | depth 15 mm | 7 | 320,324,330-332,408,416,424 |  |
| rat_prop | high | obj:pot | rat:porter_b | prop_pot_merged_MAT_atlas_2 / porter_b (hips) | depth 16 mm | 6 | 342,346,392,472,478,492 |  |
| rat_prop | high | prop:prop_board | rat:blancher | prop_board_merged_MAT_atlas_2 / blancher (shinL) | depth 17 mm | 3 | 4,40-42 |  |
| rat_rat | high | rat:porter_a | rat:scorer | porter_a / scorer (spine_02/head) | depth 17 mm | 3 | 368,536-538 |  |
| rat_prop | high | obj:noodles | rat:plater | dyn_noodles_cooked_merged_FOOD_atlas_13 / plater (chest) | depth 17 mm | 3 | 400-402,406 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:noodle_cook | prop_fruit_bowl_merged_FOOD_atlas_16 / noodle_cook (tail_01) | depth 17 mm | 2 | 36-38 |  |
| needle:rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (head) | depth 10 mm | 23 | 270,288-330 |  |
| rat_prop | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (thighL) | depth 17 mm | 1 | 224 |  |
| rat_prop | high | obj:pot | rat:scallion_cut | prop_pot_merged_MAT_atlas_2 / scallion_cut (shoulderL) | depth 17 mm | 1 | 378 |  |
| rat_prop | high | obj:tomato_3 | rat:scorer | tom_quartered_3_1 / scorer (hips) | depth 17 mm | 2 | 240,274 |  |
| needle:rat_prop | high | prop:prop_cookbooks | rat:noodle_cook | prop_cookbooks_merged_MAT_atlas_2 / noodle_cook (tail_01) | depth 8 mm | 29 | 272-284,288-330 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (spine_01) | depth 16 mm | 4 | 148-150,154,158 |  |
| poke:rat_prop | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (hips) | depth 16 mm | 3 | 162,182.5-183.5 |  |
| held_vs_surface | high | obj:scallions | prop:prop_board | scal_whole_leaves / prop_board_merged_MAT_atlas_2 | depth 17 mm | 1 | 22 |  |
| rat_rat | high | rat:porter_a | rat:taster | porter_a / taster (shinL/thighL) | depth 17 mm | 1 | 356 |  |
| rat_prop | high | obj:dish_greens | rat:peeler_1 | dish_greens / peeler_1 (thighR) | depth 17 mm | 1 | 530 |  |
| needle:rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (shinR) | depth 9 mm | 24 | 270-274,284,290-328 |  |
| poke:rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (footR) | depth 9 mm | 24 | 155.4-158.5,167-169.5,173.4-176.5,180.4-… |  |
| rat_prop | high | prop:prop_egg_carton | rat:porter_a | carton_lid / porter_a (ear_01R) | depth 17 mm | 1 | 16 |  |
| rat_prop | high | obj:dish_whites | rat:cracker_1 | dish_whites / cracker_1 (forearmL) | depth 17 mm | 1 | 356 |  |
| poke:held_vs_surface | high | obj:pot | obj:spider | prop_pot_merged_MAT_atlas_2 / spider_basket | depth 15 mm | 6 | 155.4-156,176.5,194.4-197 |  |
| held_vs_surface | high | obj:oil_dish | obj:plate_egg | oil_dish / plate_egg | depth 16 mm | 3 | 298-300,308 |  |
| rat_rat | high | rat:plater | rat:porter_a | plater / porter_a (footL/spine_02) | depth 16 mm | 3 | 398-400,446 |  |
| rat_rat | high | rat:chef | rat:chopper | chef / chopper (upper_armR/spine_01) | depth 14 mm | 10 | 364-368,374,380,408-410,428,494-496 |  |
| rat_prop | high | obj:egg_4 | rat:cracker_2 | egg_cracked / cracker_2 (shoulderR) | depth 16 mm | 3 | 118-120,124 |  |
| rat_rat | high | rat:cracker_2 | rat:peeler_1 | cracker_2 / peeler_1 (tail_01/spine_01) | depth 17 mm | 1 | 124 |  |
| rat_prop | high | obj:tomato_1 | rat:peeler_2 | tom_peeling_skin / peeler_2 (finger_4_02L) | depth 16 mm | 3 | 146,150,160 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:cracker_2 | prop_fruit_bowl_merged_FOOD_atlas_16 / cracker_2 (tail_14) | depth 13 mm | 11 | 2-18,22-24 |  |
| rat_prop | high | obj:egg_bowl | rat:blancher | egg_bowl / blancher (thighL) | depth 17 mm | 1 | 52 |  |
| rat_rat | high | rat:plater | rat:seasoner | plater / seasoner (finger_4_02R/tail_01) | depth 17 mm | 1 | 478 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:noodle_cook | stand_noodle_cook_body / noodle_cook (forearmL) | depth 8 mm | 28 | 348-352,356-358,368-372,376-380,384-386,… |  |
| needle:rat_rat | high | rat:cracker_2 | rat:peeler_1 | cracker_2 / peeler_1 (head/head) | depth 15 mm | 5 | 288,308,314-318 |  |
| held_vs_holder | high | obj:pot | rat:porter_a | prop_pot_merged_MAT_atlas_2 / porter_a (spine_01) | depth 17 mm | 1 | 354 |  |
| rat_prop | high | prop:prop_mug | rat:porter_a | prop_mug_merged_MAT_atlas_2 / porter_a (hips) | depth 16 mm | 1 | 296 |  |
| rat_prop | high | obj:spider | rat:peeler_1 | dyn_spider_merged_MAT_atlas_2 / peeler_1 (spine_01) | depth 16 mm | 3 | 70-72,204 |  |
| rat_prop | high | prop:prop_garlic | rat:cracker_2 | prop_garlic_merged_FOOD_atlas_6 / cracker_2 (footR) | depth 16 mm | 1 | 538 |  |
| rat_prop | high | obj:egg_bowl | rat:plater | egg_bowl / plater (head) | depth 16 mm | 1 | 538 |  |
| poke:held_vs_holder | high | obj:salt | rat:seasoner | prop_salt_merged_MAT_atlas_2 / seasoner (chest) | depth 15 mm | 4 | 161.4-164.5 |  |
| rat_prop | high | prop:stand_chef | rat:blancher | stand_chef_merged_MAT_atlas_2 / blancher (head) | depth 16 mm | 2 | 12,56 |  |
| rat_prop | high | prop:prop_board | rat:cracker_2 | prop_board_merged_MAT_atlas_2 / cracker_2 (forearmR) | depth 15 mm | 5 | 26,136-140,538 |  |
| rat_rat | high | rat:porter_b | rat:scallion_wash | porter_b / scallion_wash (spine_02/finger_2_02L) | depth 16 mm | 1 | 68 |  |
| rat_prop | high | obj:ice_bath | rat:peeler_1 | prop_ice_bath_merged_MAT_atlas_2 / peeler_1 (head) | depth 13 mm | 9 | 64,132-134,172-174,210-216 |  |
| rat_prop | high | obj:pot | rat:blancher | prop_pot_merged_MAT_atlas_2 / blancher (shoulderL) | depth 14 mm | 6 | 82,98,118,156,178,204 |  |
| rat_prop | high | obj:carton | rat:chopper | carton / chopper (upper_armR) | depth 16 mm | 2 | 286-288 |  |
| rat_prop | high | prop:stand_porters_group | rat:peeler_1 | stand_porter_a_merged_MAT_atlas_2 / peeler_1 (forearmR) | depth 15 mm | 3 | 536-540 |  |
| rat_rat | high | rat:blancher | rat:porter_b | blancher / porter_b (thighL/ear_01R) | depth 16 mm | 2 | 18,28 |  |
| rat_rat | high | rat:blancher | rat:porter_a | blancher / porter_a (thighR/thighR) | depth 16 mm | 2 | 50,348 |  |
| rat_rat | high | rat:blancher | rat:noodle_cook | blancher / noodle_cook (thighL/hips) | depth 16 mm | 1 | 576 |  |
| rat_prop | high | misc:posters | rat:plater | ? / plater (head) | depth 15 mm | 3 | 478-482 |  |
| rat_prop | high | obj:egg_3 | rat:cracker_2 | egg_cracked / cracker_2 (forearmL) | depth 15 mm | 2 | 56,96 |  |
| rat_prop | high | prop:prop_mug | rat:plater | prop_mug_merged_MAT_atlas_2 / plater (neck) | depth 15 mm | 1 | 492 |  |
| held_vs_surface | high | obj:ice_bath | obj:tomato_3 | prop_ice_bath_merged_ICE_cubes / tom_scored_skin | depth 15 mm | 2 | 106,212 |  |
| rat_prop | high | obj:egg_bowl | rat:cracker_2 | egg_bowl / cracker_2 (head) | depth 15 mm | 2 | 120,124 |  |
| poke:prop_prop | high | obj:pot | obj:tomato_2 | prop_pot_merged_MAT_atlas_2 / tom_blanched_skin | depth 15 mm | 2 | 155.4-156 |  |
| rat_prop | high | obj:tomato_2 | rat:scorer | tom_quartered_2_2 / scorer (head) | depth 14 mm | 3 | 4,74,282 |  |
| rat_prop | high | obj:brush | rat:porter_a | brush / porter_a (hips) | depth 14 mm | 3 | 372-374,556 |  |
| rat_prop | high | obj:tomato_3 | rat:cracker_1 | tom_scored_skin / cracker_1 (chest) | depth 15 mm | 1 | 100 |  |
| rat_rat | high | rat:chopper | rat:cracker_2 | chopper / cracker_2 (thighL/head) | depth 15 mm | 1 | 130 |  |
| held_vs_surface | high | obj:egg_1 | obj:egg_bowl | egg_cracked / egg_bowl | depth 15 mm | 1 | 46 |  |
| needle:rat_prop | high | prop:prop_letterboard | rat:chopper | prop_letterboard_merged_MAT_atlas_2 / chopper (footR) | depth 9 mm | 18 | 270,290-294,304-330 |  |
| poke:rat_prop | high | kitchen | rat:scorer | kitchen_counter / scorer (forearmL) | depth 14 mm | 3 | 195-196.4 |  |
| prop_prop | high | obj:tomato_1 | prop:prop_board | tom_quartered_1_1 / prop_board_merged_MAT_atlas_2 | depth 15 mm | 1 | 288 |  |
| rat_prop | high | obj:compost | rat:porter_a | compost_bowl / porter_a (thighR) | depth 15 mm | 1 | 526 |  |
| poke:rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (ear_01R) | depth 11 mm | 13 | 50.4-53.5,161.4-164.5,173.4,180.4,196-19… |  |
| rat_prop | high | prop:prop_mug | rat:porter_b | prop_mug_merged_MAT_atlas_2 / porter_b (spine_01) | depth 14 mm | 2 | 266,286 |  |
| held_vs_surface | high | obj:dish_whites | obj:plate_egg | dish_whites / plate_egg | depth 14 mm | 2 | 356-358 |  |
| rat_prop | high | obj:compost | rat:scorer | compost_bowl / scorer (shoulderL) | depth 13 mm | 5 | 534-536,544-548 |  |
| prop_prop | high | obj:egg_1 | prop:prop_garlic | egg_whole / prop_garlic_merged_FOOD_atlas_6 | depth 14 mm | 1 | 536 |  |
| rat_prop | high | obj:brush | rat:scorer | brush / scorer (thighR) | depth 14 mm | 2 | 26-28 |  |
| rat_rat | high | rat:noodle_cook | rat:plater | noodle_cook / plater (ear_01R/head) | depth 14 mm | 1 | 0 |  |
| held_vs_holder | high | obj:knife | rat:chopper | dyn_knife_merged_MAT_atlas_2 / chopper (head) | depth 13 mm | 4 | 256-262 |  |
| rat_prop | high | obj:plate_egg | rat:cracker_1 | plate_egg / cracker_1 (head) | depth 13 mm | 4 | 312,320,328,392 |  |
| held_vs_holder | high | obj:wok_spoon | rat:chef | spoon / chef (head) | depth 14 mm | 3 | 362,382,410 |  |
| rat_prop | high | prop:prop_garlic | rat:porter_a | prop_garlic_merged_FOOD_atlas_6 / porter_a (shinL) | depth 14 mm | 3 | 370,538,552 |  |
| rat_prop | high | obj:bowl_2 | rat:peeler_2 | bowl_2 / peeler_2 (spine_01) | depth 14 mm | 1 | 284 |  |
| needle:prop_prop | high | obj:bowl_1 | obj:egg_bowl | bowl_1 / egg_bowl | depth 4 mm | 31 | 270-330 |  |
| rat_prop | high | prop:prop_scallion_board | rat:scallion_cut | scallion_board / scallion_cut (forearmL) | depth 6 mm | 27 | 4,10,106,130,136-138,152,158-160,198-200… |  |
| rat_rat | high | rat:chopper | rat:cracker_1 | chopper / cracker_1 (ear_01R/hips) | depth 14 mm | 1 | 50 |  |
| held_vs_holder | high | obj:compost | rat:porter_a | compost_bowl / porter_a (head) | depth 12 mm | 6 | 528-538 |  |
| prop_prop | high | obj:bowl_1 | prop:stand_porters_group | bowl_1 / stand_porter_a_merged_MAT_atlas_2 | depth 12 mm | 6 | 534-544 |  |
| held_vs_holder | high | obj:egg_bowl | rat:chef | egg_bowl / chef (neck) | depth 14 mm | 2 | 312,318 |  |
| rat_prop | high | obj:dish_greens | rat:porter_a | dish_greens / porter_a (hips) | depth 14 mm | 2 | 378,506 |  |
| held_vs_surface | high | obj:recipe_card | obj:tomato_1 | recipe_card / tom_scored_skin | depth 14 mm | 1 | 60 |  |
| rat_prop | high | obj:colander | rat:plater | colander_body / plater (hips) | depth 14 mm | 1 | 406 |  |
| rat_prop | high | obj:colander | rat:scallion_wash | colander_body / scallion_wash (spine_01) | depth 14 mm | 1 | 446 |  |
| prop_prop | high | obj:egg_2 | prop:prop_garlic | egg_whole / prop_garlic_merged_FOOD_atlas_6 | depth 14 mm | 1 | 536 |  |
| held_vs_surface | high | obj:knife | obj:tomato_1 | dyn_knife_merged_MAT_atlas_2 / tom_quartered_0_2 | depth 14 mm | 1 | 286 |  |
| poke:rat_prop | high | kitchen | rat:plater | kitchen_counter / plater (finger_4_02R) | depth 11 mm | 7 | 51,167-168.5,173.4-174,180.4,182.5 |  |
| rat_prop | high | obj:noodles | rat:cracker_1 | dyn_noodles_cooked_merged_FOOD_atlas_18 / cracker_1 (tail_01) | depth 10 mm | 12 | 414-436 |  |
| rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (ear_01L) | depth 10 mm | 11 | 32-34,48-52,70-72,268-274 |  |
| poke:rat_prop | high | prop:prop_garlic | rat:peeler_2 | prop_garlic_merged_FOOD_atlas_6 / peeler_2 (shinR) | depth 13 mm | 2 | 50.4-51 |  |
| rat_prop | high | obj:scallions | rat:scallion_wash | scal_whole_leaves / scallion_wash (spine_01) | depth 13 mm | 1 | 28 |  |
| rat_prop | high | obj:carton | rat:blancher | carton / blancher (thighR) | depth 13 mm | 1 | 48 |  |
| held_vs_holder | high | obj:plate_egg | rat:taster | plate_egg / taster (shinR) | depth 13 mm | 1 | 390 |  |
| rat_prop | high | prop:prop_dish_rack | rat:noodle_cook | prop_dish_rack_merged_MAT_atlas_2 / noodle_cook (spine_01) | depth 13 mm | 2 | 6,16 |  |
| held_vs_surface | high | obj:knife | prop:prop_board | dyn_knife_merged_MAT_atlas_2 / prop_board_merged_MAT_atlas_2 | depth 13 mm | 3 | 24-26,286 |  |
| held_vs_holder | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (spine_01) | depth 13 mm | 3 | 188,192-194 |  |
| rat_prop | high | obj:egg_bowl | rat:scallion_cut | egg_bowl / scallion_cut (shoulderL) | depth 13 mm | 3 | 342-346 |  |
| rat_prop | high | prop:stand_porters_group | rat:scallion_wash | stand_porter_a_merged_MAT_atlas_2 / scallion_wash (thighL) | depth 13 mm | 1 | 554 |  |
| prop_prop | high | obj:pot | obj:sponge | prop_pot_merged_MAT_atlas_2 / dyn_sponge_merged_MAT_atlas_2 | depth 8 mm | 15 | 0-28 |  |
| rat_prop | high | obj:egg_1 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 13 mm | 2 | 42,52 |  |
| poke:rat_prop | high | kitchen | rat:peeler_2 | kitchen_counter / peeler_2 (finger_4_02R) | depth 12 mm | 3 | 155.4,169.5,173.4 |  |
| poke:held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (finger_2_02L) | depth 6 mm | 23 | 155.4-157.5,161.4-164.5,173.4-176.5,180.… |  |
| needle:rat_prop | high | prop:prop_cookbooks | rat:blancher | prop_cookbooks_merged_MAT_atlas_2 / blancher (handR) | depth 8 mm | 15 | 270-288,310-316,330 |  |
| rat_prop | high | prop:prop_mug | rat:peeler_1 | prop_mug_merged_MAT_atlas_2 / peeler_1 (spine_01) | depth 13 mm | 2 | 74,524 |  |
| rat_rat | high | rat:peeler_1 | rat:scorer | peeler_1 / scorer (spine_01/ear_01R) | depth 12 mm | 2 | 50,250 |  |
| needle:rat_prop | high | kitchen | rat:seasoner | kitchen_cabinets / seasoner (forearmR) | depth 10 mm | 8 | 272-286 |  |
| poke:rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (head) | depth 11 mm | 7 | 51-53.5,182.5-183.5,193.4,198.5 |  |
| held_vs_surface | high | obj:bowl_1 | obj:pot | bowl_1 / prop_pot_merged_MAT_atlas_2 | depth 13 mm | 1 | 362 |  |
| rat_rat | high | rat:cracker_1 | rat:peeler_2 | cracker_1 / peeler_2 (head/spine_01) | depth 12 mm | 1 | 296 |  |
| held_vs_surface | high | obj:ice_bath | obj:tomato_2 | prop_ice_bath_merged_MAT_atlas_2 / tom_blanched_skin | depth 12 mm | 2 | 168,176 |  |
| held_vs_surface | high | obj:tomato_1 | prop:stand_reader | tom_scored_skin / stand_reader_merged_MAT_atlas_2 | depth 12 mm | 1 | 60 |  |
| rat_rat | high | rat:peeler_1 | rat:scallion_cut | peeler_1 / scallion_cut (head/thighR) | depth 12 mm | 1 | 350 |  |
| rat_sunk | high | rat:plater | obj:egg_bowl |  / egg_bowl | depth 12 mm | 1 | 538 |  |
| rat_prop | high | prop:stand_chef | rat:seasoner | stand_chef_merged_MAT_atlas_2 / seasoner (head) | depth 12 mm | 3 | 390,394,400 |  |
| poke:held_vs_surface | high | obj:plating_spider | obj:spider | dyn_spider_merged_MAT_atlas_2 / spider_basket | depth 12 mm | 2 | 176.5,183.5 |  |
| rat_prop | high | obj:pot | rat:chopper | prop_pot_merged_MAT_atlas_2 / chopper (neck) | depth 12 mm | 1 | 46 |  |
| rat_sunk | high | rat:chopper | obj:sugar_jar |  / sugar_contents | depth 12 mm | 1 | 88 |  |
| poke:rat_rat | high | rat:blancher | rat:porter_a | blancher / porter_a (footR/thighR) | depth 12 mm | 1 | 50.4 |  |
| rat_prop | high | prop:prop_scallion_dishes | rat:blancher | prop_scallion_dishes_merged_MAT_atlas_2 / blancher (thighR) | depth 12 mm | 1 | 36 |  |
| held_vs_surface | high | obj:bowl_2 | prop:prop_dish_rack | bowl_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 12 mm | 1 | 276 |  |
| held_vs_holder | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (head) | depth 11 mm | 2 | 58-60 |  |
| held_vs_holder | high | obj:pot | rat:porter_b | prop_pot_merged_MAT_atlas_2 / porter_b (head) | depth 12 mm | 1 | 354 |  |
| rat_prop | high | obj:colander | rat:porter_a | colander_body / porter_a (shoulderL) | depth 12 mm | 1 | 400 |  |
| rat_prop | high | misc:letterboard | rat:scorer | ? / scorer (footR) | depth 10 mm | 6 | 32-34,268-272,292 |  |
| held_vs_holder | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (head) | depth 11 mm | 2 | 24-26 |  |
| rat_rat | high | rat:peeler_2 | rat:porter_b | peeler_2 / porter_b (tail_10/tail_02) | depth 11 mm | 2 | 264,284 |  |
| rat_prop | high | obj:egg_2 | rat:cracker_2 | egg_whole / cracker_2 (spine_01) | depth 12 mm | 1 | 68 |  |
| rat_prop | high | obj:ice_bath | rat:seasoner | prop_ice_bath_merged_MAT_atlas_2 / seasoner (spine_02) | depth 11 mm | 3 | 144,148,384 |  |
| poke:rat_prop | high | obj:egg_bowl | rat:blancher | egg_bowl / blancher (hips) | depth 11 mm | 3 | 50.4-52.5 |  |
| prop_prop | high | obj:knife | obj:tomato_3 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 11 mm | 2 | 264-266 |  |
| rat_prop | high | obj:pot | rat:taster | prop_pot_merged_MAT_atlas_2 / taster (spine_01) | depth 11 mm | 1 | 54 |  |
| rat_prop | high | obj:tomato_1 | rat:cracker_1 | tom_scored_skin / cracker_1 (hips) | depth 11 mm | 1 | 56 |  |
| rat_prop | high | prop:stand_blancher | rat:plater | stand_blancher_body / plater (forearmL) | depth 11 mm | 1 | 392 |  |
| poke:rat_prop | high | obj:chopsticks | rat:porter_a | dyn_chopsticks_a / porter_a (chest) | depth 11 mm | 1 | 169.5 |  |
| held_vs_surface | high | obj:compost | prop:prop_garlic | compost_contents / prop_garlic_merged_FOOD_atlas_6 | depth 11 mm | 3 | 534-536,546 |  |
| held_vs_holder | high | obj:wok_spoon | rat:cracker_1 | spoon / cracker_1 (shoulderL) | depth 11 mm | 1 | 330 |  |
| prop_prop | high | obj:colander | obj:noodle_clump_2 | colander_body / dyn_noodles_cooked_merged_FOOD_atlas_13 | depth 11 mm | 1 | 416 |  |
| rat_prop | high | obj:skins_2 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 11 mm | 2 | 226-228 |  |
| rat_prop | high | obj:wok_spoon | rat:taster | spoon / taster (thighL) | depth 11 mm | 1 | 328 |  |
| rat_prop | high | kitchen | rat:chef | kitchen_counter / chef (tail_01) | depth 10 mm | 3 | 402-406 |  |
| rat_prop | high | obj:ice_bath | rat:scorer | prop_ice_bath_merged_MAT_atlas_2 / scorer (chest) | depth 11 mm | 1 | 86 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 10 mm | 4 | 194-196.4 |  |
| poke:rat_prop | high | kitchen | rat:taster | kitchen_counter / taster (forearmL) | depth 10 mm | 5 | 174,195-197 |  |
| needle:rat_rat | high | rat:peeler_2 | rat:porter_a | peeler_2 / porter_a (ear_01R/head) | depth 11 mm | 1 | 288 |  |
| poke:rat_prop | high | obj:egg_bowl | rat:seasoner | egg_bowl / seasoner (head) | depth 11 mm | 1 | 158.5 |  |
| rat_rat | high | rat:cracker_1 | rat:porter_b | cracker_1 / porter_b (ear_01L/hips) | depth 10 mm | 2 | 250,540 |  |
| held_vs_holder | high | obj:noodles | rat:noodle_cook | noodles / noodle_cook (head) | depth 10 mm | 2 | 308-310 |  |
| rat_rat | high | rat:noodle_cook | rat:porter_a | noodle_cook / porter_a (footR/head) | depth 10 mm | 2 | 308,348 |  |
| rat_prop | high | obj:ice_bath | rat:plater | prop_ice_bath_merged_MAT_atlas_2 / plater (head) | depth 10 mm | 2 | 464-466 |  |
| held_vs_surface | high | obj:tomato_2 | prop:stand_reader | tom_blanched_skin / stand_reader_merged_MAT_atlas_2 | depth 11 mm | 1 | 170 |  |
| rat_prop | high | obj:skins_2 | rat:scorer | dyn_tomato_skin_merged_FOOD_atlas_24 / scorer (hips) | depth 11 mm | 1 | 546 |  |
| rat_prop | high | obj:scallion_knife | rat:scallion_cut | dyn_knife_merged_MAT_atlas_2 / scallion_cut (head) | depth 10 mm | 2 | 50-52 |  |
| rat_prop | high | obj:egg_4 | rat:cracker_1 | egg_cracked / cracker_1 (forearmL) | depth 10 mm | 2 | 122-124 |  |
| rat_prop | high | obj:salt | rat:scorer | prop_salt_merged_FOOD_atlas_6 / scorer (hips) | depth 10 mm | 1 | 88 |  |
| prop_prop | high | obj:egg_4 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 8 mm | 9 | 0-16 |  |
| held_vs_surface | high | obj:recipe_card | obj:tomato_3 | recipe_card / tom_scored_skin | depth 10 mm | 2 | 102-104 |  |
| rat_prop | high | obj:wok | rat:taster | prop_wok_merged_MAT_atlas_2 / taster (tail_01) | depth 10 mm | 1 | 358 |  |
| prop_prop | high | obj:noodle_clump_2 | obj:noodles | dyn_noodles_cooked_merged_FOOD_atlas_13 / dyn_noodles_cooked_merged_FOOD_atlas_18 | depth 10 mm | 1 | 416 |  |
| rat_rat | high | rat:seasoner | rat:taster | seasoner / taster (hips/thighR) | depth 10 mm | 1 | 506 |  |
| poke:rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter / cracker_2 (forearmL) | depth 9 mm | 4 | 157.5-158.5,163.5,167 |  |
| poke:rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (hips) | depth 9 mm | 4 | 50.4,194.4-197 |  |
| held_vs_surface | high | kitchen | obj:bowl_2 | kitchen_cabinets / bowl_2 | depth 10 mm | 1 | 278 |  |
| prop_prop | high | obj:colander | obj:noodle_clump_1 | colander_body / dyn_noodles_cooked_merged_FOOD_atlas_13 | depth 10 mm | 1 | 408 |  |
| prop_prop | high | obj:noodle_clump_3 | obj:noodles | dyn_noodles_cooked_merged_FOOD_atlas_13 / dyn_noodles_cooked_merged_FOOD_atlas_18 | depth 10 mm | 1 | 424 |  |
| poke:rat_prop | high | obj:pot | rat:taster | prop_pot_merged_MAT_atlas_2 / taster (thighL) | depth 10 mm | 2 | 52.5-53.5 |  |
| held_vs_surface | high | obj:noodles | obj:pot | noodles / prop_pot_merged_MAT_atlas_2 | depth 10 mm | 1 | 310 |  |
| rat_prop | high | obj:oil_dish | rat:scallion_cut | oil_dish / scallion_cut (shinR) | depth 10 mm | 1 | 342 |  |
| rat_prop | high | prop:stand_chef | rat:cracker_1 | stand_chef_merged_MAT_atlas_2 / cracker_1 (head) | depth 7 mm | 10 | 386,394-410 |  |
| rat_prop | high | obj:skins_1 | rat:scorer | dyn_tomato_skin_merged_FOOD_atlas_24 / scorer (thighR) | depth 10 mm | 1 | 546 |  |
| needle:rat_prop | high | misc:letterboard | rat:scorer | ? / scorer (tail_14) | depth 9 mm | 5 | 270,312-316,328 |  |
| rat_prop | high | prop:stand_reader | rat:scallion_cut | stand_reader_merged_MAT_atlas_2 / scallion_cut (tail_02) | depth 10 mm | 1 | 466 |  |
| rat_prop | high | misc:letterboard | rat:porter_b | ? / porter_b (thighR) | depth 10 mm | 1 | 366 |  |
| prop_prop | high | obj:egg_1 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 7 mm | 9 | 0-16 |  |
| rat_prop | high | prop:prop_mug | rat:blancher | prop_mug_merged_MAT_atlas_2 / blancher (tail_03) | depth 10 mm | 1 | 562 |  |
| needle:rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (head) | depth 10 mm | 1 | 270 |  |
| rat_prop | high | obj:egg_bowl | rat:cracker_1 | egg_bowl / cracker_1 (head) | depth 9 mm | 3 | 44,98,388 |  |
| needle:rat_stacked | high | rat:blancher | rat:noodle_cook |  | dist 0.029 m | 30 | 272-330 |  |
| rat_prop | high | obj:egg_4 | rat:scorer | egg_whole / scorer (head) | depth 9 mm | 2 | 534,538 |  |
| held_vs_holder | high | obj:noodles | rat:porter_a | noodles / porter_a (ear_01L) | depth 9 mm | 3 | 302-306 |  |
| rat_prop | high | obj:skins_3 | rat:scorer | dyn_tomato_skin_merged_FOOD_atlas_24 / scorer (thighR) | depth 10 mm | 1 | 546 |  |
| poke:rat_rat | high | rat:cracker_2 | rat:peeler_2 | cracker_2 / peeler_2 (tail_10/shinR) | depth 10 mm | 1 | 52.5 |  |
| prop_prop | high | obj:bowl_1 | obj:plating_spider | bowl_1 / dyn_spider_merged_MAT_atlas_2 | depth 5 mm | 15 | 0-28 |  |
| rat_prop | high | prop:stand_reader | rat:cracker_1 | stand_reader_merged_MAT_atlas_2 / cracker_1 (head) | depth 9 mm | 1 | 64 |  |
| rat_prop | high | obj:towel | rat:porter_b | towel / porter_b (toeR) | depth 9 mm | 1 | 252 |  |
| rat_prop | high | misc:letterboard | rat:peeler_2 | ? / peeler_2 (tail_01) | depth 9 mm | 1 | 526 |  |
| prop_prop | high | obj:carton | prop:prop_egg_carton | carton / prop_egg_carton_merged_FOOD_atlas_2 | depth 7 mm | 9 | 0-16 |  |
| rat_prop | high | obj:tasting_spoon | rat:blancher | tasting_spoon / blancher (shoulderR) | depth 9 mm | 1 | 2 |  |
| rat_prop | high | prop:stand_porters_group | rat:scallion_cut | stand_porter_a_merged_MAT_atlas_2 / scallion_cut (footL) | depth 9 mm | 1 | 26 |  |
| rat_prop | high | obj:sponge | rat:noodle_cook | dyn_sponge_merged_MAT_atlas_2 / noodle_cook (toeR) | depth 9 mm | 3 | 8,16,22 |  |
| rat_prop | high | obj:skins_3 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 9 mm | 2 | 226-228 |  |
| held_vs_surface | high | obj:compost | prop:prop_board | compost_contents / prop_board_merged_MAT_atlas_2 | depth 9 mm | 2 | 528-530 |  |
| prop_prop | high | obj:egg_1 | obj:ladle | egg_whole / dyn_ladle_merged_MAT_atlas_2 | depth 9 mm | 1 | 18 |  |
| poke:held_vs_surface | high | kitchen | obj:salt | kitchen_cabinets / prop_salt_merged_MAT_atlas_2 | depth 9 mm | 1 | 164.5 |  |
| rat_prop | high | prop:prop_garlic | rat:peeler_2 | prop_garlic_merged_FOOD_atlas_6 / peeler_2 (head) | depth 9 mm | 2 | 48-50 |  |
| rat_prop | high | prop:prop_board | rat:plater | prop_board_merged_MAT_atlas_2 / plater (thighR) | depth 9 mm | 1 | 396 |  |
| rat_prop | high | prop:stand_reader | rat:peeler_1 | stand_reader_merged_MAT_atlas_2 / peeler_1 (thighL) | depth 9 mm | 1 | 520 |  |
| rat_prop | high | obj:bowl_2 | rat:taster | bowl_2 / taster (upper_armL) | depth 8 mm | 3 | 506-510 |  |
| prop_prop | high | obj:bowl_1 | obj:egg_bowl | bowl_1 / egg_bowl | depth 4 mm | 15 | 270-298 |  |
| held_vs_surface | high | kitchen | obj:tomato_1 | kitchen_counter / tom_whole_skin | depth 8 mm | 3 | 4,70,130 |  |
| rat_prop | high | obj:colander | rat:scorer | prop_colander_merged_MAT_atlas_2 / scorer (chest) | depth 9 mm | 1 | 402 |  |
| held_vs_surface | high | obj:pot | obj:sponge | prop_pot_merged_MAT_atlas_2 / dyn_sponge_merged_MAT_atlas_2 | depth 8 mm | 2 | 388-390 |  |
| held_vs_surface | high | obj:colander | prop:stand_porters_group | prop_colander_merged_MAT_atlas_2 / stand_porter_a_merged_MAT_atlas_2 | depth 8 mm | 2 | 400,446 |  |
| rat_rat | high | rat:scallion_cut | rat:taster | scallion_cut / taster (tail_01/neck) | depth 9 mm | 1 | 298 |  |
| rat_prop | high | misc:posters | rat:noodle_cook | ? / noodle_cook (ear_01L) | depth 8 mm | 3 | 48-52 |  |
| rat_prop | high | prop:prop_oil | rat:scorer | prop_oil_merged_MAT_atlas_2 / scorer (hips) | depth 9 mm | 1 | 110 |  |
| rat_rat | high | rat:porter_b | rat:scallion_cut | porter_b / scallion_cut (spine_01/upper_armL) | depth 8 mm | 2 | 26,340 |  |
| held_vs_surface | high | obj:carton | obj:ladle | carton / dyn_ladle_merged_MAT_atlas_2 | depth 9 mm | 1 | 18 |  |
| rat_prop | high | obj:pot | rat:cracker_1 | prop_pot_merged_MAT_atlas_2 / cracker_1 (head) | depth 9 mm | 1 | 48 |  |
| rat_rat | high | rat:cracker_1 | rat:plater | cracker_1 / plater (finger_4_02R/head) | depth 9 mm | 1 | 442 |  |
| rat_rat | high | rat:blancher | rat:peeler_1 | blancher / peeler_1 (hips/head) | depth 9 mm | 1 | 566 |  |
| prop_prop | high | obj:colander | obj:noodle_clump_3 | colander_body / dyn_noodles_cooked_merged_FOOD_atlas_13 | depth 8 mm | 2 | 424-426 |  |
| rat_prop | high | prop:prop_dish_rack | rat:porter_a | prop_dish_rack_merged_MAT_atlas_2 / porter_a (shoulderR) | depth 8 mm | 1 | 274 |  |
| prop_prop | high | obj:knife | obj:tomato_2 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 6 mm | 7 | 274-276,290-298 |  |
| poke:rat_prop | high | misc:posters | rat:noodle_cook | ? / noodle_cook (ear_01L) | depth 8 mm | 2 | 50.4-51 |  |
| poke:held_vs_surface | high | obj:ice_bath | obj:pot | prop_ice_bath_merged_ICE_cubes / prop_pot_merged_MAT_atlas_2 | depth 8 mm | 1 | 52.5 |  |
| held_vs_holder | high | obj:scallions | rat:porter_b | scal_whole_leaves / porter_b (head) | depth 8 mm | 3 | 18-22 |  |
| rat_prop | high | obj:noodle_clump_3 | rat:cracker_1 | dyn_noodles_cooked_merged_FOOD_atlas_13 / cracker_1 (tail_03) | depth 8 mm | 2 | 424-426 |  |
| needle:rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (footL) | depth 7 mm | 3 | 298-302 |  |
| needle:rat_prop | high | obj:ladle | rat:blancher | dyn_ladle_merged_MAT_atlas_2 / blancher (hips) | depth 7 mm | 3 | 312-316 |  |
| rat_prop | high | prop:prop_letterboard | rat:chopper | prop_letterboard_merged_MAT_atlas_2 / chopper (handR) | depth 7 mm | 4 | 48,268-270,274 |  |
| rat_prop | high | obj:egg_2 | rat:peeler_2 | egg_whole / peeler_2 (spine_01) | depth 8 mm | 1 | 58 |  |
| held_vs_surface | high | obj:carton | obj:pot | carton / prop_pot_merged_MAT_atlas_2 | depth 8 mm | 1 | 374 |  |
| rat_prop | high | obj:egg_4 | rat:porter_a | egg_whole / porter_a (finger_4_02L) | depth 8 mm | 1 | 22 |  |
| held_vs_surface | high | misc:posters | obj:ladle | ? / dyn_ladle_merged_MAT_atlas_2 | depth 8 mm | 1 | 478 |  |
| rat_rat | high | rat:chopper | rat:peeler_2 | chopper / peeler_2 (tail_08/thighL) | depth 8 mm | 2 | 258-260 |  |
| rat_prop | high | misc:posters | rat:porter_b | ? / porter_b (ear_01R) | depth 8 mm | 2 | 360-362 |  |
| needle:rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (upper_armR) | depth 8 mm | 1 | 270 |  |
| rat_prop | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (shoulderL) | depth 7 mm | 4 | 58-60,218,240 |  |
| poke:rat_prop | high | obj:ice_bath | rat:seasoner | prop_ice_bath_merged_MAT_atlas_2 / seasoner (spine_02) | depth 7 mm | 2 | 163.5,167 |  |
| rat_prop | high | obj:compost | rat:peeler_2 | compost_bowl / peeler_2 (spine_01) | depth 8 mm | 1 | 526 |  |
| poke:held_vs_holder | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (head) | depth 7 mm | 3 | 194-195 |  |
| rat_rat | high | rat:scallion_cut | rat:scorer | scallion_cut / scorer (hips/head) | depth 7 mm | 2 | 484,490 |  |
| poke:rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (tail_01) | depth 5 mm | 8 | 53.5,157.5-158.5,164.5,167-168.5,180.4,1… |  |
| rat_rat | high | rat:scorer | rat:seasoner | scorer / seasoner (shoulderL/tail_01) | depth 8 mm | 1 | 102 |  |
| held_vs_surface | high | obj:egg_bowl | obj:oil_dish | egg_bowl / oil_dish | depth 7 mm | 1 | 308 |  |
| rat_prop | high | obj:noodle_clump_2 | rat:cracker_1 | dyn_noodles_cooked_merged_FOOD_atlas_13 / cracker_1 (tail_05) | depth 7 mm | 1 | 416 |  |
| prop_prop | high | obj:egg_3 | prop:prop_garlic | egg_whole / prop_garlic_merged_FOOD_atlas_6 | depth 7 mm | 1 | 536 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 7 mm | 2 | 226-228 |  |
| held_vs_surface | high | obj:pot | obj:tomato_1 | prop_pot_merged_MAT_atlas_2 / tom_scored_skin | depth 7 mm | 1 | 42 |  |
| held_vs_surface | high | obj:tomato_1 | obj:tomato_2 | tom_quartered_1_1 / tom_quartered_0_1 | depth 7 mm | 1 | 298 |  |
| held_vs_surface | high | obj:oil_dish | prop:stand_chef | oil_dish / stand_chef_merged_MAT_atlas_2 | depth 7 mm | 1 | 308 |  |
| needle:rat_prop | high | obj:plate_egg | rat:taster | plate_egg / taster (tail_01) | depth 7 mm | 3 | 312-316 |  |
| prop_prop | high | obj:egg_2 | obj:egg_bowl | egg_cracked / egg_bowl | depth 6 mm | 5 | 66-68,72-76 |  |
| held_vs_surface | high | obj:skins_1 | obj:tomato_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / tom_peeling_skin | depth 7 mm | 1 | 150 |  |
| held_vs_surface | high | obj:ice_bath | obj:tomato_1 | prop_ice_bath_merged_MAT_atlas_2 / tom_blanched_skin | depth 7 mm | 2 | 62,138 |  |
| prop_prop | high | obj:egg_3 | obj:egg_bowl | egg_cracked / egg_bowl | depth 6 mm | 5 | 92-94,98-102 |  |
| held_vs_holder | high | obj:bowl_2 | rat:porter_a | bowl_2 / porter_a (spine_01) | depth 7 mm | 1 | 276 |  |
| rat_prop | high | prop:prop_crock | rat:chopper | prop_crock_merged_MAT_atlas_2 / chopper (tail_05) | depth 6 mm | 3 | 276-280 |  |
| held_vs_surface | high | obj:egg_4 | obj:egg_bowl | egg_cracked / egg_bowl | depth 7 mm | 1 | 122 |  |
| rat_prop | high | prop:prop_letterboard | rat:scorer | prop_letterboard_merged_MAT_atlas_2 / scorer (footR) | depth 7 mm | 1 | 292 |  |
| poke:held_vs_surface | high | obj:skins_1 | obj:tomato_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / tom_peeled_flesh | depth 7 mm | 1 | 161.4 |  |
| poke:held_vs_holder | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (head) | depth 7 mm | 1 | 157.5 |  |
| rat_prop | high | obj:carton | rat:cracker_1 | carton / cracker_1 (shinR) | depth 7 mm | 1 | 82 |  |
| held_vs_surface | high | obj:bowl_1 | obj:dish_greens | bowl_1 / dish_greens | depth 7 mm | 1 | 462 |  |
| poke:held_vs_surface | high | obj:ice_bath | obj:tomato_2 | prop_ice_bath_merged_ICE_cubes / tom_blanched_skin | depth 7 mm | 1 | 168.5 |  |
| rat_prop | high | prop:prop_oil | rat:blancher | prop_oil_merged_MAT_atlas_2 / blancher (tail_01) | depth 7 mm | 1 | 88 |  |
| prop_prop | high | obj:egg_1 | obj:egg_bowl | egg_cracked / egg_bowl | depth 6 mm | 3 | 42,48-50 |  |
| rat_prop | high | obj:scallions | rat:scallion_cut | scal_whole_band / scallion_cut (spine_02) | depth 7 mm | 1 | 40 |  |
| held_vs_surface | high | obj:dish_whites | prop:stand_chef | dish_whites / stand_chef_merged_MAT_atlas_2 | depth 7 mm | 1 | 358 |  |
| prop_prop | high | obj:noodle_clump_1 | obj:noodles | dyn_noodles_cooked_merged_FOOD_atlas_13 / dyn_noodles_cooked_merged_FOOD_atlas_18 | depth 7 mm | 1 | 408 |  |
| prop_prop | high | obj:egg_4 | obj:egg_bowl | egg_cracked / egg_bowl | depth 5 mm | 5 | 118-120,124-128 |  |
| rat_prop | high | obj:ice_bath | rat:peeler_2 | prop_ice_bath_merged_MAT_atlas_2 / peeler_2 (spine_02) | depth 6 mm | 1 | 64 |  |
| prop_prop | high | obj:egg_4 | prop:prop_garlic | egg_whole / prop_garlic_merged_FOOD_atlas_6 | depth 6 mm | 1 | 534 |  |
| rat_prop | high | obj:bowl_2 | rat:cracker_1 | bowl_2 / cracker_1 (tail_14) | depth 6 mm | 2 | 4,10 |  |
| rat_prop | high | obj:egg_3 | rat:porter_a | egg_whole / porter_a (finger_4_02R) | depth 6 mm | 1 | 22 |  |
| rat_prop | high | prop:prop_board | rat:porter_b | prop_board_merged_MAT_atlas_2 / porter_b (tail_04) | depth 6 mm | 1 | 284 |  |
| held_vs_surface | high | obj:carton | obj:knife | carton / dyn_knife_merged_MAT_atlas_2 | depth 6 mm | 1 | 284 |  |
| held_vs_surface | high | obj:pot | obj:tomato_2 | prop_pot_merged_MAT_atlas_2 / tom_scored_skin | depth 6 mm | 1 | 44 |  |
| rat_prop | high | misc:letterboard | rat:noodle_cook | ? / noodle_cook (thighL) | depth 6 mm | 1 | 46 |  |
| held_vs_surface | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 5 | 32,380-382,388-390 |  |
| held_vs_surface | high | kitchen | obj:knife | kitchen_counter / dyn_knife_merged_MAT_atlas_2 | depth 6 mm | 2 | 258-260 |  |
| rat_prop | high | prop:prop_scallion_dishes | rat:porter_b | prop_scallion_dishes_merged_MAT_atlas_2 / porter_b (head) | depth 6 mm | 1 | 548 |  |
| needle:rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (thighR) | depth 6 mm | 1 | 272 |  |
| prop_prop | high | obj:skins_2 | obj:skins_3 | dyn_tomato_skin_merged_FOOD_atlas_24 / dyn_tomato_skin_merged_FOOD_atlas_24 | depth 5 mm | 3 | 226-230 |  |
| poke:prop_prop | high | obj:egg_1 | obj:egg_bowl | egg_whole / egg_bowl | depth 6 mm | 2 | 50.4-51 |  |
| rat_prop | high | prop:prop_crock | rat:noodle_cook | prop_crock_merged_MAT_atlas_2 / noodle_cook (footL) | depth 6 mm | 1 | 40 |  |
| held_vs_surface | high | obj:egg_3 | obj:egg_bowl | egg_cracked / egg_bowl | depth 6 mm | 1 | 96 |  |
| rat_prop | high | prop:stand_porters_group | rat:plater | stand_porter_a_merged_MAT_atlas_2 / plater (upper_armL) | depth 6 mm | 1 | 400 |  |
| rat_prop | high | obj:egg_3 | rat:scorer | egg_whole / scorer (tail_08) | depth 6 mm | 2 | 534,538 |  |
| rat_prop | high | obj:tasting_spoon | rat:noodle_cook | tasting_spoon / noodle_cook (thighR) | depth 6 mm | 1 | 506 |  |
| prop_prop | high | obj:noodles | prop:prop_dish_rack | dyn_noodles_cooked_merged_FOOD_atlas_13 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 2 | 386-388 |  |
| held_vs_holder | high | obj:plating_spider | rat:plater | dyn_spider_merged_MAT_atlas_2 / plater (head) | depth 5 mm | 2 | 432-434 |  |
| rat_rat | high | rat:cracker_2 | rat:peeler_2 | cracker_2 / peeler_2 (thighR/head) | depth 6 mm | 1 | 506 |  |
| needle:rat_prop | high | obj:bowl_1 | rat:porter_a | bowl_1 / porter_a (shinR) | depth 6 mm | 1 | 288 |  |
| rat_prop | high | prop:stand_porters_group | rat:porter_a | stand_porter_a_merged_MAT_atlas_2 / porter_a (footL) | depth 4 mm | 5 | 426,440,454-456,492 |  |
| held_vs_surface | high | obj:ice_bath | obj:pot | prop_ice_bath_merged_ICE_cubes / prop_pot_merged_MAT_atlas_2 | depth 5 mm | 1 | 54 |  |
| rat_prop | high | obj:wok_spoon | rat:scallion_cut | spoon / scallion_cut (thighL) | depth 5 mm | 1 | 562 |  |
| poke:rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (head) | depth 5 mm | 1 | 51 |  |
| held_vs_surface | high | obj:egg_bowl | prop:stand_chef | egg_bowl / stand_chef_merged_MAT_atlas_2 | depth 5 mm | 3 | 304,308,320 |  |
| held_vs_surface | high | obj:spider | obj:tomato_3 | dyn_spider_merged_MAT_atlas_2 / tom_scored_skin | depth 5 mm | 1 | 158 |  |
| held_vs_surface | high | obj:egg_bowl | obj:plate_egg | egg_bowl / plate_egg | depth 5 mm | 1 | 310 |  |
| rat_prop | high | obj:egg_3 | rat:blancher | egg_whole / blancher (thighR) | depth 5 mm | 1 | 48 |  |
| prop_prop | high | obj:noodles | obj:plating_spider | dyn_noodles_cooked_merged_FOOD_atlas_13 / dyn_spider_merged_MAT_atlas_2 | depth 5 mm | 1 | 314 |  |
| rat_prop | high | prop:stand_chef | rat:plater | stand_chef_merged_MAT_atlas_2 / plater (thighL) | depth 5 mm | 1 | 484 |  |
| rat_prop | high | obj:dish_greens | rat:scorer | dish_greens / scorer (hips) | depth 5 mm | 1 | 490 |  |
| rat_rat | high | rat:plater | rat:scorer | plater / scorer (hips/thighL) | depth 5 mm | 1 | 440 |  |
| rat_prop | high | prop:prop_scallion_dishes | rat:scallion_wash | prop_scallion_dishes_merged_MAT_atlas_2 / scallion_wash (footR) | depth 4 mm | 3 | 60,64-66 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:chopper | tom_scored_skin / chopper (tail_11) | depth 5 mm | 2 | 50.4,53.5 |  |
| rat_prop | high | obj:noodles | rat:scorer | dyn_noodles_cooked_merged_FOOD_atlas_13 / scorer (ear_01L) | depth 5 mm | 1 | 402 |  |
| rat_rat | high | rat:cracker_2 | rat:scallion_wash | cracker_2 / scallion_wash (shinR/footR) | depth 5 mm | 1 | 518 |  |
| rat_prop | high | obj:compost | rat:chopper | compost_bowl / chopper (tail_08) | depth 5 mm | 1 | 552 |  |
| rat_prop | high | obj:pot | rat:scallion_wash | prop_pot_merged_MAT_atlas_2 / scallion_wash (head) | depth 5 mm | 1 | 552 |  |
| rat_prop | high | obj:compost | rat:porter_b | compost_bowl / porter_b (tail_08) | depth 5 mm | 2 | 370-372 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:chopper | prop_fruit_bowl_merged_MAT_atlas_2 / chopper (tail_13) | depth 5 mm | 1 | 290 |  |
| rat_prop | high | prop:prop_scallion_board | rat:porter_a | scallion_board / porter_a (toeR) | depth 5 mm | 1 | 378 |  |
| poke:held_vs_surface | high | obj:spider | obj:tomato_3 | dyn_spider_merged_MAT_atlas_2 / tom_scored_calyx | depth 5 mm | 1 | 161.4 |  |
| rat_prop | high | obj:wok | rat:porter_a | prop_wok_merged_MAT_atlas_2 / porter_a (neck) | depth 5 mm | 1 | 352 |  |
| rat_prop | high | obj:egg_2 | rat:porter_b | egg_whole / porter_b (tail_11) | depth 5 mm | 1 | 372 |  |
| rat_prop | high | obj:noodles | rat:porter_a | dyn_noodles_cooked_merged_FOOD_atlas_13 / porter_a (footR) | depth 5 mm | 1 | 400 |  |
| prop_prop | high | obj:noodles | prop:stand_porters_group | dyn_noodles_cooked_merged_FOOD_atlas_13 / stand_porter_a_merged_MAT_atlas_2 | depth 5 mm | 1 | 400 |  |
| rat_prop | high | obj:egg_1 | rat:scorer | egg_whole / scorer (tail_11) | depth 5 mm | 1 | 534 |  |
| needle:rat_prop | high | prop:prop_serving_plate | rat:taster | prop_serving_plate_merged_MAT_atlas_2 / taster (forearmL) | depth 5 mm | 1 | 328 |  |
| held_vs_surface | high | obj:pot | obj:tomato_3 | prop_pot_merged_MAT_atlas_2 / tom_scored_skin | depth 5 mm | 1 | 44 |  |
| held_vs_surface | high | obj:skins_2 | obj:tomato_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / tom_peeled_flesh | depth 5 mm | 1 | 194 |  |
| rat_prop | high | obj:dish_whites | rat:plater | dish_whites / plater (tail_11) | depth 5 mm | 1 | 452 |  |
| rat_prop | high | obj:tasting_spoon | rat:plater | tasting_spoon / plater (tail_07) | depth 5 mm | 1 | 484 |  |
| held_vs_surface | high | obj:bowl_1 | obj:bowl_3 | bowl_1 / bowl_3 | depth 5 mm | 1 | 524 |  |
| rat_prop | high | obj:compost | rat:cracker_2 | compost_bowl / cracker_2 (tail_11) | depth 5 mm | 1 | 538 |  |
| prop_prop | high | obj:plating_spider | prop:prop_dish_rack | dyn_spider_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 4 mm | 1 | 30 |  |
| rat_prop | high | prop:prop_scallion_board | rat:porter_b | scallion_board / porter_b (footL) | depth 4 mm | 1 | 278 |  |
| poke:held_vs_surface | high | obj:skins_2 | obj:tomato_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / tom_peeled_flesh | depth 4 mm | 1 | 194 |  |
| rat_prop | high | prop:stand_porters_group | rat:noodle_cook | stand_porter_b_merged_MAT_atlas_2 / noodle_cook (forearmL) | depth 4 mm | 1 | 24 |  |
| rat_prop | high | obj:brush | rat:blancher | brush / blancher (shinL) | depth 4 mm | 1 | 40 |  |
| held_vs_surface | high | kitchen | obj:scallion_knife | kitchen_counter / dyn_knife_merged_MAT_atlas_2 | depth 4 mm | 1 | 60 |  |
| rat_prop | high | obj:paring_knife | rat:peeler_2 | dyn_knife_merged_MAT_atlas_2 / peeler_2 (footR) | depth 4 mm | 1 | 54 |  |
| held_vs_surface | high | obj:plating_spider | obj:spider | dyn_spider_merged_MAT_atlas_2 / spider_basket | depth 4 mm | 1 | 108 |  |
| held_vs_surface | high | obj:plate_egg | prop:stand_chef | plate_egg / stand_chef_merged_MAT_atlas_2 | depth 4 mm | 1 | 348 |  |
| rat_prop | high | prop:prop_serving_plate | rat:seasoner | prop_serving_plate_merged_MAT_atlas_2 / seasoner (shinR) | depth 4 mm | 1 | 400 |  |
| held_vs_surface | high | obj:tasting_spoon | obj:tomato_2 | tasting_spoon / tom_scored_skin | depth 4 mm | 1 | 86 |  |
| rat_prop | high | obj:egg_4 | rat:porter_b | egg_whole / porter_b (tail_14) | depth 4 mm | 1 | 372 |  |
| rat_prop | high | obj:wok_spoon | rat:chopper | spoon / chopper (tail_05) | depth 4 mm | 1 | 398 |  |
| held_vs_surface | high | obj:egg_bowl | obj:wok | egg_bowl / prop_wok_merged_MAT_atlas_2 | depth 4 mm | 1 | 316 |  |
| no_support | high | rat:porter_a |  |  |  | 3 | 2-4,260 |  |
| no_support | high | rat:scallion_wash |  |  |  | 2 | 546-548 |  |
| no_support | high | rat:porter_b |  |  |  | 1 | 4 |  |
| rat_stacked | high | rat:blancher | rat:porter_b |  | dist 0.0094 m | 1 | 18 |  |
| no_support | high | rat:peeler_1 |  |  |  | 1 | 66 |  |
| no_support | high | rat:blancher |  |  |  | 1 | 192 |  |
| rat_stacked | high | rat:taster | rat:cracker_1 |  | dist 0.0309 m | 1 | 320 |  |
| rat_stacked | high | rat:taster | rat:plater |  | dist 0.0257 m | 1 | 464 |  |
| static_prop_prop | high | kitchen | prop:prop_shelf_dressing | kitchen_cabinets / prop_shelf_dressing_merged_FOOD_atlas_ds_8 | depth 18 mm | 3 | 0 |  |
| static_prop_prop | high | kitchen | prop:prop_basil | kitchen_wall / prop_basil_merged_FOOD_atlas_ds_8 | depth 12 mm | 2 | 0 |  |
| static_prop_prop | high | kitchen | prop:prop_rainwear | kitchen_wall / prop_rainwear_merged_MAT_atlas_2 | depth 12 mm | 1 | 0 |  |
| prop_prop | verify | kitchen | obj:egg_1 | compost_bin_lid / egg_whole | depth 13 mm | 30 | 540-598 |  |
| prop_prop | verify | kitchen | obj:egg_2 | compost_bin_lid / egg_whole | depth 13 mm | 30 | 540-598 |  |
| prop_prop | verify | kitchen | obj:egg_3 | compost_bin_lid / egg_whole | depth 13 mm | 30 | 540-598 |  |
| prop_prop | verify | kitchen | obj:egg_4 | compost_bin_lid / egg_whole | depth 13 mm | 30 | 540-598 |  |
| needle:rat_overlap | high | rat:scorer | rat:chopper |  | dist 0.0321 m | 8 | 272-286 |  |
| rat_overlap | high | rat:scorer | rat:blancher |  | dist 0.0078 m | 1 | 90 |  |
| rat_overlap | high | rat:taster | rat:chopper |  | dist 0.0327 m | 1 | 106 |  |
| rat_overlap | high | rat:scorer | rat:chopper |  | dist 0.0097 m | 1 | 118 |  |
| rat_overlap | high | rat:taster | rat:cracker_1 |  | dist 0.0048 m | 1 | 410 |  |
| rat_overlap | high | rat:scorer | rat:peeler_2 |  | dist 0.0118 m | 1 | 556 |  |
| poke:audit_stale_skin | high | rat:cracker_1 |  |  | dist 1.4223 m | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| poke:audit_stale_skin | high | rat:scallion_wash |  |  | dist 1.6023 m | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| poke:audit_stale_skin | high | rat:scallion_cut |  |  | dist 1.2772 m | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| poke:audit_stale_skin | high | rat:porter_b |  |  | dist 0.0438 m | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| needle:audit_stale_skin | high | rat:cracker_1 |  |  | dist 1.4223 m | 31 | 270-330 |  |
| needle:audit_stale_skin | high | rat:scallion_wash |  |  | dist 1.5721 m | 31 | 270-330 |  |
| needle:audit_stale_skin | high | rat:scallion_cut |  |  | dist 1.2772 m | 31 | 270-330 |  |
| zfight_hint | high | kitchen | prop:prop_cookbooks | kitchen_room / prop_cookbooks_merged_MAT_atlas_2 |  | 1 | undefined |  |
| audit_stale_skin | high | rat:scallion_wash |  |  | dist 0.0693 m | 1 | 548 |  |

## Allowlisted
- prop_prop obj:tomato_2 / obj:tomato_3: director: tomato wedges (and egg) overlapping inside the wok (contents of one vessel, 2026-12-14) (149)
- prop_prop obj:egg_2 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (154)
- prop_prop obj:egg_1 / obj:egg_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (218)
- prop_prop obj:egg_2 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (205)
- prop_prop obj:egg_2 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (154)
- prop_prop obj:tomato_1 / obj:tomato_2: director: tomato wedges (and egg) overlapping inside the wok (contents of one vessel, 2026-12-14) (148)
- prop_prop obj:tomato_1 / obj:tomato_3: director: tomato wedges (and egg) overlapping inside the wok (contents of one vessel, 2026-12-14) (148)
- rat_prop obj:bowl_1 / rat:chef: animation contract: authored station pose (QA allowlist by schedule segment): head over its bowl while eating (4)
- rat_prop obj:bowl_2 / rat:cracker_2: animation contract: authored station pose (QA allowlist by schedule segment): head over its bowl while eating (1)
- prop_prop obj:egg_3 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (154)
- prop_prop obj:egg_1 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (154)
- prop_prop obj:egg_2 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (154)
- prop_prop obj:egg_1 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (154)
- needle:prop_prop obj:egg_2 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_3 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (154)
- needle:prop_prop obj:egg_1 / obj:egg_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- needle:prop_prop obj:egg_2 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- poke:prop_prop obj:egg_1 / obj:egg_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (30)
- poke:prop_prop obj:egg_2 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (30)
- needle:prop_prop obj:egg_2 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_1 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (154)
- prop_prop obj:egg_1 / obj:egg_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (231)
- prop_prop obj:egg_2 / obj:egg_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (218)
- prop_prop obj:egg_3 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (205)
- rat_prop obj:bowl_1 / rat:seasoner: animation contract: authored station pose (QA allowlist by schedule segment): head over its bowl while eating (1)
- needle:prop_prop obj:egg_3 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_3 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (154)
- needle:prop_prop obj:egg_1 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- needle:prop_prop obj:egg_2 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_4 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (154)
- needle:prop_prop obj:egg_1 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_1 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (205)
- rat_prop obj:pot / rat:noodle_cook: animation contract: authored station pose (QA allowlist by schedule segment): stirring/draining the pot (14)
- prop_prop obj:skins_1 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (184)
- needle:prop_prop obj:egg_3 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_4 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (154)
- needle:prop_prop obj:egg_1 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- needle:prop_prop obj:egg_1 / obj:egg_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- needle:prop_prop obj:egg_2 / obj:egg_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- needle:prop_prop obj:egg_3 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- poke:prop_prop obj:egg_1 / obj:egg_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (30)
- poke:prop_prop obj:egg_2 / obj:egg_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (30)
- poke:prop_prop obj:egg_3 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (30)
- needle:prop_prop obj:egg_3 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- rat_prop obj:bowl_1 / rat:plater: animation contract: authored station pose (QA allowlist by schedule segment): plater scooping/ladling into the bowls (2)
- needle:prop_prop obj:egg_1 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- needle:prop_prop obj:egg_4 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- poke:prop_prop obj:egg_1 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (30)
- needle:prop_prop obj:skins_1 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- needle:prop_prop obj:egg_4 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- held_vs_holder obj:wok_spoon / rat:taster: animation contract: authored station pose (QA allowlist by schedule segment): the two-rat wok crew on the crate (1)
- rat_prop obj:bowl_2 / rat:noodle_cook: animation contract: authored station pose (QA allowlist by schedule segment): head over its bowl while eating (1)
- rat_prop obj:bowl_2 / rat:plater: animation contract: authored station pose (QA allowlist by schedule segment): plater scooping/ladling into the bowls (1)
