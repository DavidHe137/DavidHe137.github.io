# QA audit: integration_a0b489b_default

- commit: `a0b489b HEAD`, quality=low, every 2 s over 0-600 s, cams default,counter; runtime 448 s
- **FAIL**: 735 open issue groups (obj_float 2, prop_prop 59, rat_prop 291, flicker 1, poke:obj_float 1, poke:prop_prop 15, needle:obj_float 1, needle:prop_prop 6, needle:rat_float 1, poke:rat_prop 42, needle:rat_prop 17, held_vs_surface 85, rat_rat 65, rat_float 9, poke:held_vs_surface 15, poke:rat_sunk 4, rat_sunk 32, held_vs_holder 50, needle:rat_sunk 1, poke:held_vs_holder 6, needle:rat_rat 4, poke:rat_rat 4, no_support 6, rat_stacked 1, static_prop_prop 3, rat_overlap 6, poke:audit_stale_skin 4, needle:audit_stale_skin 3, zfight_hint 1); 54 allowlisted
- director warnings: 0; page errors: 0
- live playback 320-420: reached t=420.2 in 45 s wall (336 frames); glitches in that run are tagged live-run; page errors below cover it
- scenarios (§25f): needle drop at t=270, 65 samples through the break (issues tagged scenario); pokes cracker_2x1@161 platerx1@155 scallion_washx1@166 porter_bx1@50 porter_ax1@173 scorerx1@180 cracker_1x4@193
- budget (§25a, default quality = low, 1280x800, default cam): **7.42 MB** transferred (uncompressed local server; limit 5), **98** draw calls (150), **30** programs (30), **216081** triangles (300k) → FAIL: transfer 7.42 MB > 5
  - load: [load] ms since kitchen start {"kitchen":166,"environment":216,"sky+rain+reflection":434,"posters":593,"props":740,"lean":759,"compileRoom":780,"firstRoomFrame":1277,"rats":5741,"fx":5756,"dance":5823,"compileCast":5912,"firstFrames":17860}
  - biggest: rat_anims.glb 1.45, props_lean.glb 1.31, kitchen_lean.glb 1.25, rat_dances.glb 0.69, three.core.js 0.21, rat.glb 0.17, director.js 0.14, near.webp 0.14
- contact sheets: [default 0-152](sheet_default_01.jpg) · [default 160-312](sheet_default_02.jpg) · [default 320-472](sheet_default_03.jpg) · [default 480-592](sheet_default_04.jpg) · [counter 0-152](sheet_counter_01.jpg) · [counter 160-312](sheet_counter_02.jpg) · [counter 320-472](sheet_counter_03.jpg) · [counter 480-592](sheet_counter_04.jpg)

## Visible episodes (what a viewer sees at the default/counter camera): 759 (plus 611 hidden ones ≥ 1 cm, 1802 episodes in all)

An episode is one continuous run of one issue. Score = visible depth (mm) × √(visible seconds). Crop = that camera at the worst visible sample (magenta ring on the seam).

| # | kind | a | b | t | visible s / total s | depth | cams | where (bone) | crop |
|---|---|---|---|---|---|---|---|---|---|
| 1 | needle:rat_float | rat:chef | prop:prop_serving_plate | 272-330 | 60 / 60 | 62 mm | default |  / prop_serving_plate_merged_MAT_atlas_2 | [crop](episodes/01_needle-rat_float_rat-chef_prop-prop_serving_plate_t330.jpg) |
| 2 | needle:rat_prop | obj:bowl_1 | rat:porter_a | 288-328 | 20 / 42 | 50 mm | default | bowl_1 / porter_a (thighL) | [crop](episodes/02_needle-rat_prop_obj-bowl_1_rat-porter_a_t314.jpg) |
| 3 | rat_prop | kitchen | rat:blancher | 328-396 | 52 / 70 | 15 mm | default | kitchen_counter / blancher (forearmL) | [crop](episodes/03_rat_prop_kitchen_rat-blancher_t370.jpg) |
| 4 | needle:rat_prop | obj:oil_dish | rat:blancher | 308-328 | 20 / 22 | 25 mm | default | oil_dish / blancher (head) | [crop](episodes/04_needle-rat_prop_obj-oil_dish_rat-blancher_t322.jpg) |
| 5 | rat_sunk | rat:chef | obj:egg_bowl | 384-388 | 6 / 6 | 45 mm | default |  / egg_bowl | [crop](episodes/05_rat_sunk_rat-chef_obj-egg_bowl_t388.jpg) |
| 6 | rat_prop | obj:dish_whites | rat:chef | 412-504 | 28 / 94 | 21 mm | default | dish_whites / chef (tail_03) | [crop](episodes/06_rat_prop_obj-dish_whites_rat-chef_t492.jpg) |
| 7 | rat_rat | rat:scallion_cut | rat:seasoner | 544-556 | 14 / 14 | 28 mm | default,counter | scallion_cut / seasoner (thighL/hips) | [crop](episodes/07_rat_rat_rat-scallion_cut_rat-seasoner_t550.jpg) |
| 8 | rat_float | rat:peeler_1 | kitchen | 72-72 | 2 / 2 | 65 mm | default |  / kitchen_cabinets | [crop](episodes/08_rat_float_rat-peeler_1_kitchen_t72.jpg) |
| 9 | rat_prop | kitchen | rat:blancher | 418-460 | 34 / 44 | 16 mm | default | kitchen_counter / blancher (forearmL) | [crop](episodes/09_rat_prop_kitchen_rat-blancher_t442.jpg) |
| 10 | rat_prop | obj:carton | rat:cracker_1 | 412-502 | 68 / 92 | 10 mm | default,counter | carton / cracker_1 (thighR) | [crop](episodes/10_rat_prop_obj-carton_rat-cracker_1_t482.jpg) |
| 11 | rat_prop | prop:prop_serving_plate | rat:chef | 392-406 | 16 / 16 | 21 mm | default | prop_serving_plate_merged_MAT_atlas_2 / chef (hips) | [crop](episodes/11_rat_prop_prop-prop_serving_plate_rat-chef_t406.jpg) |
| 12 | needle:rat_prop | obj:wok_spoon | rat:porter_a | 274-286 | 14 / 14 | 22 mm | default,counter | spoon / porter_a (thighL) | [crop](episodes/12_needle-rat_prop_obj-wok_spoon_rat-porter_a_t276.jpg) |
| 13 | needle:rat_rat | rat:chopper | rat:scorer | 272-286 | 16 / 16 | 20 mm | default,counter | chopper / scorer (ear_01L/spine_02) | [crop](episodes/13_needle-rat_rat_rat-chopper_rat-scorer_t286.jpg) |
| 14 | rat_prop | prop:prop_kettle | rat:chopper | 90-92 | 2 / 4 | 50 mm | default | prop_kettle_merged_MAT_atlas_2 / chopper (upper_armL) | [crop](episodes/14_rat_prop_prop-prop_kettle_rat-chopper_t90.jpg) |
| 15 | rat_prop | obj:wok_spoon | rat:peeler_2 | 230-238 | 8 / 10 | 25 mm | default,counter | spoon / peeler_2 (hips) | [crop](episodes/15_rat_prop_obj-wok_spoon_rat-peeler_2_t230.jpg) |
| 16 | rat_prop | obj:bowl_2 | rat:chopper | 506-506 | 2 / 2 | 50 mm | default | bowl_2 / chopper (head) | [crop](episodes/16_rat_prop_obj-bowl_2_rat-chopper_t506.jpg) |
| 17 | rat_prop | obj:bowl_3 | rat:plater | 394-394 | 2 / 2 | 49 mm | default | bowl_3 / plater (shinL) | [crop](episodes/17_rat_prop_obj-bowl_3_rat-plater_t394.jpg) |
| 18 | rat_sunk | rat:porter_b | kitchen | 356-356 | 2 / 2 | 49 mm | default |  / kitchen_cabinets | [crop](episodes/18_rat_sunk_rat-porter_b_kitchen_t356.jpg) |
| 19 | held_vs_surface | kitchen | obj:bowl_2 | 282-282 | 2 / 2 | 48 mm | default | kitchen_counter / bowl_2 | [crop](episodes/19_held_vs_surface_kitchen_obj-bowl_2_t282.jpg) |
| 20 | rat_prop | obj:bowl_2 | rat:porter_a | 290-292 | 2 / 4 | 47 mm | counter | bowl_2 / porter_a (head) | [crop](episodes/20_rat_prop_obj-bowl_2_rat-porter_a_t290.jpg) |
| 21 | needle:rat_prop | misc:letterboard | rat:chopper | 288-330 | 44 / 44 | 10 mm | default,counter | ? / chopper (tail_01) |  |
| 22 | rat_rat | rat:chef | rat:taster | 318-330 | 10 / 14 | 21 mm | default | chef / taster (ear_01R/spine_02) |  |
| 23 | rat_float | rat:plater | kitchen | 462-462 | 2 / 2 | 46 mm | default |  / kitchen_cabinets |  |
| 24 | rat_prop | obj:bowl_1 | rat:scallion_cut | 452-454 | 4 / 4 | 32 mm | default | bowl_1 / scallion_cut (tail_01) |  |
| 25 | rat_sunk | rat:chopper | prop:prop_mug | 98-98 | 2 / 2 | 45 mm | default,counter |  / prop_mug_merged_MAT_atlas_2 |  |
| 26 | rat_prop | obj:bowl_3 | rat:scallion_cut | 478-480 | 4 / 4 | 31 mm | default | bowl_3 / scallion_cut (head) |  |
| 27 | rat_prop | obj:bowl_1 | rat:chef | 508-508 | 2 / 2 | 44 mm | default | bowl_1 / chef (spine_01) |  |
| 28 | rat_prop | obj:bowl_2 | rat:peeler_1 | 282-282 | 2 / 2 | 43 mm | default | bowl_2 / peeler_1 (tail_13) |  |
| 29 | held_vs_surface | kitchen | obj:ladle | 492-492 | 2 / 2 | 43 mm | default | kitchen_counter / dyn_ladle_merged_MAT_atlas_2 |  |
| 30 | rat_rat | rat:peeler_2 | rat:porter_a | 538-544 | 6 / 8 | 24 mm | default,counter | peeler_2 / porter_a (ear_01R/spine_01) |  |
| 31 | rat_float | rat:porter_b | kitchen | 354-354 | 2 / 2 | 42 mm | default |  / kitchen_counter |  |
| 32 | needle:rat_rat | rat:porter_a | rat:seasoner | 294-302 | 10 / 10 | 19 mm | default,counter | porter_a / seasoner (neck/head) |  |
| 33 | rat_prop | kitchen | rat:noodle_cook | 252-308 | 26 / 58 | 11 mm | default | kitchen_cabinets / noodle_cook (shinR) |  |
| 34 | rat_prop | obj:wok_spoon | rat:peeler_2 | 188-196 | 8 / 10 | 20 mm | default,counter | spoon / peeler_2 (hips) |  |
| 35 | needle:rat_prop | obj:oil_dish | rat:blancher | 288-292 | 6 / 6 | 23 mm | default | oil_dish / blancher (head) |  |
| 36 | rat_float | rat:blancher | kitchen | 54-54 | 2 / 2 | 37 mm | default |  / kitchen_cabinets |  |
| 37 | rat_prop | obj:bowl_3 | rat:porter_a | 540-540 | 2 / 2 | 36 mm | default | bowl_3 / porter_a (ear_01R) |  |
| 38 | poke:rat_prop | obj:wok_spoon | rat:peeler_2 | 195-197 | 10 / 4 | 16 mm | default,counter | spoon / peeler_2 (thighR) |  |
| 39 | rat_sunk | rat:chopper | obj:bowl_2 | 506-506 | 2 / 2 | 36 mm | default |  |  |
| 40 | rat_prop | obj:wok_spoon | rat:peeler_2 | 152-158 | 6 / 8 | 21 mm | default,counter | spoon / peeler_2 (hips) |  |

## All issue groups (by sample)

Depth = how far one mesh's vertices sit inside the other (BVH closest point + face normal); resting contacts are < 4 mm. `t` is cycle time (open `/kitchen.html?t=<t>`).

`conf=verify`: one side is a merged dressing/room mesh (not a closed solid), so check the close-up before acting.

| kind | conf | a | b | meshes (bone) | worst | samples | t ranges | shot |
|---|---|---|---|---|---|---|---|---|
| obj_float | high | obj:plate_egg |  |  | gap 67 mm | 261 | 0-50,54-296,312-316,320-330,392-598 |  |
| prop_prop | high | obj:bowl_1 | prop:prop_dish_rack | bowl_1 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 152 | 0-252,550-598 |  |
| prop_prop | high | obj:bowl_2 | prop:prop_dish_rack | bowl_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 35 mm | 167 | 0-272,540-598 |  |
| prop_prop | high | obj:bowl_3 | prop:prop_dish_rack | bowl_3 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 151 | 0-272,572-598 |  |
| rat_prop | high | kitchen | rat:porter_b | kitchen_counter / porter_b (thighR) | depth 40 mm | 61 | 6-12,30,36,44,48-50,56,70-72,82-84,88,98… |  |
| rat_prop | high | prop:prop_kettle | rat:blancher | prop_kettle_merged_MAT_atlas_2 / blancher (spine_01) | depth 44 mm | 103 | 14-18,82,88,124-132,162-172,204,208,212-… |  |
| flicker |  | cam:default | live |  | 4 outliers | 2 | 300,600 |  |
| rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (ear_01L) | depth 32 mm | 149 | 6,12-18,56-58,62-90,96-98,114-126,132-13… |  |
| rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (head) | depth 32 mm | 108 | 10-12,16-18,24,44-50,54-62,66-70,76,82-8… |  |
| prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_blanched_skin | depth 32 mm | 154 | 168-170,200-204,302-598 |  |
| rat_prop | high | kitchen | rat:scallion_wash | kitchen_counter / scallion_wash (footL) | depth 39 mm | 42 | 2-4,12,70,100,116-118,144,158-160,168-17… |  |
| prop_prop | high | kitchen | obj:spider | kitchen_cabinets / spider_basket | depth 31 mm | 248 | 0-78,86-90,120,128-130,168-170,200-598 |  |
| rat_prop | high | kitchen | rat:porter_a | kitchen_counter / porter_a (thighL) | depth 30 mm | 77 | 2,6-12,24-26,30-32,38,58-60,64-66,72-74,… |  |
| poke:obj_float | high | obj:plate_egg |  |  | gap 51 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| poke:prop_prop | high | obj:bowl_1 | prop:prop_dish_rack | bowl_1 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| poke:prop_prop | high | obj:bowl_2 | prop:prop_dish_rack | bowl_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 34 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| poke:prop_prop | high | obj:bowl_3 | prop:prop_dish_rack | bowl_3 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| needle:obj_float | high | obj:plate_egg |  |  | gap 51 mm | 31 | 270-330 |  |
| needle:prop_prop | high | obj:bowl_2 | prop:prop_dish_rack | bowl_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 34 mm | 31 | 270-330 |  |
| needle:prop_prop | high | obj:bowl_3 | prop:prop_dish_rack | bowl_3 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 31 | 270-330 |  |
| needle:rat_float | high | rat:chef | prop:prop_serving_plate |  / prop_serving_plate_merged_MAT_atlas_2 | gap 62 mm | 30 | 272-330 |  |
| rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (tail_01) | depth 26 mm | 117 | 2-4,10,16-18,70-292 |  |
| needle:prop_prop | high | kitchen | obj:spider | kitchen_cabinets / spider_basket | depth 31 mm | 31 | 270-330 |  |
| rat_prop | high | kitchen | rat:plater | kitchen_counter / plater (forearmR) | depth 24 mm | 57 | 18,24-28,34-36,48-50,70,78,118,132-134,1… |  |
| poke:rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (head) | depth 32 mm | 25 | 53.5,155.4-158.5,161.4-163.5,166.4-167,1… |  |
| needle:rat_prop | high | obj:bowl_1 | rat:porter_a | bowl_1 / porter_a (thighL) | depth 50 mm | 21 | 288-328 |  |
| rat_prop | high | obj:dish_whites | rat:chef | dish_whites / chef (tail_01) | depth 23 mm | 48 | 390,412-504 |  |
| rat_prop | high | prop:stand_chef | rat:chopper | stand_chef_merged_MAT_atlas_2 / chopper (spine_01) | depth 22 mm | 87 | 302,306-310,314-334,338-342,346-374,378-… |  |
| obj_float | high | obj:scallions |  |  | gap 46 mm | 15 | 0-14,26-38 |  |
| held_vs_surface | high | kitchen | obj:spider | kitchen_cabinets / dyn_spider_merged_MAT_atlas_2 | depth 46 mm | 14 | 84,94-96,114,124-126,154,158,164-166,172… |  |
| rat_rat | high | rat:porter_a | rat:porter_b | porter_a / porter_b (hips/head) | depth 30 mm | 23 | 2-12,272,290,342,556,562-564,570-574,580… |  |
| rat_prop | high | kitchen | rat:seasoner | kitchen_counter / seasoner (finger_1_02R) | depth 21 mm | 68 | 2,10-12,18,24-28,36,46,52,60-62,76,136,1… |  |
| rat_float | high | rat:porter_b | kitchen |  / kitchen_cabinets | gap 478 mm | 10 | 6-18,354,378,504 |  |
| prop_prop | high | obj:tomato_1 | prop:prop_kettle | tom_scored_skin / prop_kettle_merged_MAT_atlas_2 | depth 50 mm | 9 | 72-84,120,124 |  |
| rat_prop | high | obj:bowl_3 | rat:porter_a | bowl_3 / porter_a (ear_01L) | depth 50 mm | 9 | 274,278-280,290-292,302,366,540,566 |  |
| poke:held_vs_surface | high | kitchen | obj:spider | kitchen_cabinets / dyn_spider_merged_MAT_atlas_2 | depth 48 mm | 9 | 163.5,166.4-167,173.4,176.5,194-195.4 |  |
| poke:rat_prop | high | prop:prop_kettle | rat:blancher | prop_kettle_merged_MAT_atlas_2 / blancher (shinL) | depth 36 mm | 8 | 162-169.5,173.4 |  |
| rat_prop | high | kitchen | rat:chopper | kitchen_counter / chopper (upper_armL) | depth 20 mm | 49 | 10-12,34,48-50,68,72,110-112,132-134,140… |  |
| rat_prop | high | obj:bowl_3 | rat:porter_b | bowl_3 / porter_b (ear_01L) | depth 46 mm | 7 | 256,278-282,290-292,338 |  |
| rat_float | high | rat:porter_a | kitchen |  / fridge_door_l | gap 247 mm | 6 | 8-12,16,20,550 |  |
| rat_float | high | rat:scallion_wash | kitchen |  / kitchen_counter | gap 374 mm | 6 | 30-38,56 |  |
| rat_prop | high | prop:prop_kettle | rat:chopper | prop_kettle_merged_MAT_atlas_2 / chopper (upper_armL) | depth 50 mm | 6 | 90-92,112-118 |  |
| held_vs_surface | high | obj:pot | prop:prop_kettle | prop_pot_merged_MAT_atlas_2 / prop_kettle_merged_MAT_atlas_2 | depth 50 mm | 5 | 54-56,350-354 |  |
| held_vs_surface | high | kitchen | obj:wok_spoon | kitchen_counter / spoon | depth 40 mm | 5 | 384,400-406 |  |
| poke:rat_sunk | high | rat:blancher | obj:pot |  / prop_pot_merged_MAT_atlas_2 | depth 41 mm | 5 | 155.4,175.5-176.5,196-196.4 |  |
| rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (hips) | depth 18 mm | 82 | 22,26-30,34-42,46-48,54,58-62,68-72,76-8… |  |
| held_vs_surface | high | obj:bowl_2 | obj:pot | bowl_2 / prop_pot_merged_MAT_atlas_2 | depth 50 mm | 4 | 26-28,362-364 |  |
| rat_sunk | high | rat:blancher | kitchen |  / kitchen_cabinets | depth 53 mm | 4 | 82,90,96,118 |  |
| rat_sunk | high | rat:blancher | obj:pot |  / prop_pot_merged_MAT_atlas_2 | depth 40 mm | 4 | 116,136,176,196 |  |
| held_vs_holder | high | obj:bowl_1 | rat:porter_a | bowl_1 / porter_a (upper_armL) | depth 35 mm | 4 | 258-260,266-268 |  |
| rat_float | high | rat:plater | kitchen |  / kitchen_counter | gap 244 mm | 4 | 398,402,436,462 |  |
| rat_prop | high | obj:bowl_1 | rat:plater | bowl_1 / plater (thighL) | depth 36 mm | 4 | 412,418-420,430 |  |
| rat_prop | high | kitchen | rat:peeler_1 | kitchen_counter / peeler_1 (forearmL) | depth 18 mm | 51 | 18,58-64,76,86-88,94,102,124-128,134,142… |  |
| needle:rat_sunk | high | rat:noodle_cook | kitchen |  / kitchen_cabinets | depth 31 mm | 9 | 272-286,330 |  |
| rat_sunk | high | rat:cracker_2 | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 38 mm | 3 | 26,132,504 |  |
| rat_prop | high | prop:prop_kettle | rat:peeler_2 | prop_kettle_merged_MAT_atlas_2 / peeler_2 (spine_01) | depth 50 mm | 3 | 68-72 |  |
| held_vs_surface | high | obj:bowl_1 | prop:prop_dish_rack | bowl_1 / prop_dish_rack_merged_MAT_atlas_2 | depth 45 mm | 3 | 254,546-548 |  |
| rat_prop | high | obj:bowl_2 | rat:porter_b | bowl_2 / porter_b (head) | depth 50 mm | 3 | 256,290-292 |  |
| rat_prop | high | obj:bowl_2 | rat:peeler_1 | bowl_2 / peeler_1 (tail_13) | depth 43 mm | 3 | 282,518,522 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:porter_a | stand_noodle_cook_body / porter_a (ear_01L) | depth 37 mm | 3 | 344-348 |  |
| rat_sunk | high | rat:chef | obj:egg_bowl |  / egg_bowl | depth 45 mm | 3 | 384-388 |  |
| rat_prop | high | obj:bowl_3 | rat:plater | bowl_3 / plater (shinL) | depth 49 mm | 3 | 394,402-404 |  |
| rat_float | high | rat:blancher | kitchen |  / kitchen_cabinets | gap 37 mm | 2 | 4,54 |  |
| rat_float | high | rat:peeler_1 | kitchen |  / kitchen_cabinets | gap 65 mm | 2 | 56,72 |  |
| rat_sunk | high | rat:peeler_2 | prop:prop_kettle |  / prop_kettle_merged_MAT_atlas_2 | depth 35 mm | 2 | 70-72 |  |
| held_vs_surface | high | obj:tomato_3 | prop:prop_kettle | tom_scored_skin / prop_kettle_merged_MAT_atlas_2 | depth 35 mm | 2 | 112-114 |  |
| rat_sunk | high | rat:peeler_2 | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 38 mm | 2 | 162,200 |  |
| rat_prop | high | obj:bowl_1 | rat:porter_b | bowl_1 / porter_b (ear_01R) | depth 50 mm | 2 | 250-252 |  |
| rat_prop | high | obj:bowl_1 | rat:porter_a | bowl_1 / porter_a (hips) | depth 38 mm | 2 | 252,362 |  |
| held_vs_holder | high | obj:bowl_1 | rat:porter_b | bowl_1 / porter_b (upper_armR) | depth 39 mm | 2 | 258-260 |  |
| held_vs_holder | high | obj:bowl_2 | rat:porter_a | bowl_2 / porter_a (upper_armL) | depth 37 mm | 2 | 278,288 |  |
| held_vs_surface | high | kitchen | obj:bowl_2 | kitchen_counter / bowl_2 | depth 48 mm | 2 | 282,534 |  |
| rat_prop | high | obj:bowl_2 | rat:porter_a | bowl_2 / porter_a (head) | depth 47 mm | 2 | 290-292 |  |
| rat_sunk | high | rat:chopper | obj:tomato_2 |  / tom_quartered_3_1 | depth 45 mm | 2 | 296-298 |  |
| rat_sunk | high | rat:porter_b | kitchen |  / kitchen_cabinets | depth 49 mm | 2 | 356,534 |  |
| held_vs_surface | high | kitchen | obj:ladle | kitchen_counter / dyn_ladle_merged_MAT_atlas_2 | depth 43 mm | 2 | 464,492 |  |
| rat_prop | high | obj:bowl_2 | rat:chopper | bowl_2 / chopper (head) | depth 50 mm | 2 | 506,526 |  |
| poke:rat_prop | high | prop:prop_kettle | rat:peeler_1 | prop_kettle_merged_MAT_atlas_2 / peeler_1 (thighR) | depth 40 mm | 2 | 161.4-162 |  |
| poke:held_vs_surface | high | obj:spider | prop:prop_kettle | dyn_spider_merged_MAT_atlas_2 / prop_kettle_merged_MAT_atlas_2 | depth 50 mm | 2 | 162-163.5 |  |
| poke:rat_sunk | high | rat:blancher | prop:prop_kettle |  / prop_kettle_merged_MAT_atlas_2 | depth 35 mm | 2 | 163.5,168.5 |  |
| held_vs_surface | high | obj:spider | prop:prop_kettle | dyn_spider_merged_MAT_atlas_2 / prop_kettle_merged_MAT_atlas_2 | depth 33 mm | 4 | 124-126,162-164 |  |
| rat_prop | high | obj:oil_dish | rat:cracker_1 | oil_dish / cracker_1 (finger_1_01L) | depth 26 mm | 24 | 308,312-320,328-332,336-338,350-352,358-… |  |
| poke:prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_scored_skin | depth 32 mm | 6 | 166.4-169.5,195,199.5 |  |
| rat_sunk | high | rat:scorer | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 38 mm | 1 | 6 |  |
| rat_float | high | rat:noodle_cook | kitchen |  / kitchen_counter | gap 48 mm | 1 | 28 |  |
| rat_sunk | high | rat:chopper | obj:tomato_3 |  / tom_scored_skin | depth 50 mm | 1 | 46 |  |
| rat_sunk | high | rat:blancher | obj:plate_egg |  | depth 50 mm | 1 | 52 |  |
| held_vs_surface | high | obj:tomato_1 | prop:prop_kettle | tom_scored_skin / prop_kettle_merged_MAT_atlas_2 | depth 39 mm | 1 | 70 |  |
| held_vs_surface | high | obj:tomato_2 | prop:prop_kettle | tom_scored_skin / prop_kettle_merged_MAT_atlas_2 | depth 34 mm | 1 | 90 |  |
| rat_sunk | high | rat:chopper | prop:prop_mug |  / prop_mug_merged_MAT_atlas_2 | depth 45 mm | 1 | 98 |  |
| rat_float | high | rat:chopper | kitchen |  / kitchen_cabinets | gap 56 mm | 1 | 114 |  |
| rat_sunk | high | rat:blancher | prop:prop_kettle |  / prop_kettle_merged_MAT_atlas_2 | depth 36 mm | 1 | 124 |  |
| rat_sunk | high | rat:blancher | prop:stand_blancher |  / stand_blancher_body | depth 36 mm | 1 | 178 |  |
| rat_sunk | high | rat:scorer | obj:compost |  / compost_bowl | depth 46 mm | 1 | 290 |  |
| rat_sunk | high | rat:chopper | obj:compost |  / compost_bowl | depth 42 mm | 1 | 290 |  |
| rat_sunk | high | rat:cracker_1 | obj:carton |  | depth 35 mm | 1 | 296 |  |
| rat_sunk | high | rat:porter_a | kitchen |  / kitchen_cabinets | depth 35 mm | 1 | 344 |  |
| rat_prop | high | prop:prop_kettle | rat:porter_a | prop_kettle_merged_MAT_atlas_2 / porter_a (shinR) | depth 50 mm | 1 | 352 |  |
| rat_sunk | high | rat:plater | obj:bowl_3 |  | depth 34 mm | 1 | 394 |  |
| held_vs_surface | high | obj:bowl_2 | obj:plating_spider | bowl_2 / dyn_spider_merged_MAT_atlas_2 | depth 39 mm | 1 | 416 |  |
| held_vs_surface | high | obj:bowl_3 | obj:plating_spider | bowl_3 / dyn_spider_merged_MAT_atlas_2 | depth 35 mm | 1 | 424 |  |
| rat_sunk | high | rat:plater | prop:stand_ladle |  / stand_ladle_lid | depth 53 mm | 1 | 484 |  |
| rat_sunk | high | rat:chopper | obj:bowl_2 |  | depth 36 mm | 1 | 506 |  |
| rat_prop | high | obj:bowl_3 | rat:scallion_wash | bowl_3 / scallion_wash (ear_01L) | depth 34 mm | 1 | 506 |  |
| rat_prop | high | obj:bowl_3 | rat:noodle_cook | bowl_3 / noodle_cook (ear_01R) | depth 48 mm | 1 | 506 |  |
| rat_prop | high | obj:bowl_1 | rat:chef | bowl_1 / chef (spine_01) | depth 44 mm | 1 | 508 |  |
| held_vs_surface | high | obj:bowl_1 | obj:bowl_3 | bowl_1 / bowl_3 | depth 36 mm | 1 | 522 |  |
| rat_sunk | high | rat:scallion_wash | prop:prop_dish_rack |  / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 1 | 546 |  |
| rat_sunk | high | rat:scallion_wash | obj:bowl_1 |  | depth 45 mm | 1 | 550 |  |
| rat_prop | high | obj:bowl_1 | rat:scallion_wash | bowl_1 / scallion_wash (spine_01) | depth 37 mm | 1 | 550 |  |
| rat_float | high | rat:scallion_cut | kitchen |  / kitchen_cabinets | gap 73 mm | 1 | 568 |  |
| held_vs_surface | high | obj:bowl_3 | obj:dish_greens | bowl_3 / dish_greens | depth 40 mm | 1 | 568 |  |
| poke:rat_sunk | high | rat:peeler_2 | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 38 mm | 1 | 162 |  |
| poke:rat_sunk | high | rat:blancher | kitchen |  / kitchen_cabinets | depth 60 mm | 1 | 195.4 |  |
| rat_prop | high | obj:dish_whites | rat:taster | dish_whites / taster (hips) | depth 29 mm | 13 | 366-386,390,400 |  |
| rat_sunk | high | rat:chef | obj:bowl_1 |  / fill | depth 33 mm | 1 | 508 |  |
| rat_prop | high | obj:carton | rat:cracker_1 | carton / cracker_1 (forearmR) | depth 17 mm | 48 | 82,296-298,412-452,456-502 |  |
| rat_prop | high | obj:bowl_1 | rat:scallion_cut | bowl_1 / scallion_cut (tail_01) | depth 32 mm | 3 | 452-454,462 |  |
| poke:prop_prop | high | kitchen | obj:spider | kitchen_cabinets / spider_basket | depth 31 mm | 8 | 50.4-53.5,158.5,168.5-169.5,199.5 |  |
| prop_prop | high | kitchen | obj:tomato_1 | kitchen_cabinets / tom_scored_skin | depth 32 mm | 4 | 86-90,120 |  |
| rat_prop | high | kitchen | rat:chef | kitchen_counter / chef (forearmR) | depth 31 mm | 5 | 384,392,404-406,508 |  |
| prop_prop | high | kitchen | obj:tomato_2 | kitchen_cabinets / tom_scored_skin | depth 32 mm | 3 | 128-130,154 |  |
| rat_prop | high | obj:colander | rat:porter_a | prop_colander_merged_MAT_atlas_2 / porter_a (hips) | depth 32 mm | 1 | 398 |  |
| prop_prop | high | kitchen | obj:noodle_clump_3 | kitchen_counter / dyn_noodles_cooked_merged_FOOD_atlas_18 | depth 31 mm | 3 | 424-428 |  |
| rat_prop | high | kitchen | rat:scorer | kitchen_cabinets / scorer (hips) | depth 21 mm | 35 | 30,58-60,82-86,90-92,104-110,114,124,196… |  |
| rat_prop | high | obj:bowl_3 | rat:scallion_cut | bowl_3 / scallion_cut (head) | depth 31 mm | 4 | 478-480,486,558 |  |
| held_vs_holder | high | obj:colander | rat:plater | prop_colander_merged_MAT_atlas_2 / plater (spine_01) | depth 30 mm | 5 | 398-402,442-444 |  |
| rat_prop | high | kitchen | rat:cracker_1 | kitchen_counter / cracker_1 (finger_1_02R) | depth 19 mm | 40 | 8-10,72,76,134,146-148,154,174-176,182,2… |  |
| rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter / cracker_2 (upper_armL) | depth 18 mm | 40 | 8-10,72,100,128,134-136,148-150,156-158,… |  |
| held_vs_surface | high | obj:bowl_3 | obj:pot | bowl_3 / prop_pot_merged_MAT_atlas_2 | depth 30 mm | 2 | 26-28 |  |
| rat_rat | high | rat:scallion_cut | rat:seasoner | scallion_cut / seasoner (thighL/hips) | depth 28 mm | 8 | 468,544-556 |  |
| rat_prop | high | obj:bowl_2 | rat:scallion_cut | bowl_2 / scallion_cut (thighL) | depth 30 mm | 3 | 474-478 |  |
| rat_prop | high | prop:prop_jars | rat:porter_b | prop_jars_merged_FOOD_atlas / porter_b (ear_01L) | depth 29 mm | 4 | 378-382,504 |  |
| rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (head) | depth 14 mm | 94 | 0-6,16-20,32,40-46,50,58,66,74-76,82-84,… |  |
| prop_prop | high | obj:towel | prop:prop_dish_rack | towel / prop_dish_rack_merged_MAT_atlas_2 | depth 13 mm | 300 | 0-598 |  |
| rat_prop | high | prop:prop_jars | rat:noodle_cook | prop_jars_merged_FOOD_atlas / noodle_cook (tail_03) | depth 30 mm | 1 | 28 |  |
| rat_prop | high | obj:bowl_1 | rat:cracker_1 | bowl_1 / cracker_1 (tail_03) | depth 29 mm | 3 | 256,298,546 |  |
| rat_rat | high | rat:cracker_1 | rat:scallion_cut | cracker_1 / scallion_cut (hips/head) | depth 27 mm | 8 | 300-310,340,362 |  |
| held_vs_holder | high | obj:bowl_2 | rat:porter_b | bowl_2 / porter_b (finger_4_02L) | depth 28 mm | 6 | 278-280,530-536 |  |
| rat_prop | high | prop:prop_mug | rat:chopper | prop_mug_merged_MAT_atlas_2 / chopper (hips) | depth 29 mm | 3 | 78,98,530 |  |
| rat_rat | high | rat:chopper | rat:scorer | chopper / scorer (thighL/hips) | depth 27 mm | 7 | 4,36,118,252,266,272,282 |  |
| needle:rat_prop | high | obj:oil_dish | rat:blancher | oil_dish / blancher (head) | depth 25 mm | 13 | 288-292,308,312-328 |  |
| rat_prop | high | kitchen | rat:peeler_2 | kitchen_counter / peeler_2 (forearmL) | depth 17 mm | 35 | 16-18,70-72,94,100-102,140,144,182,220,2… |  |
| rat_rat | high | rat:chef | rat:seasoner | chef / seasoner (spine_01/head) | depth 28 mm | 3 | 388,394,398 |  |
| prop_prop | high | obj:spider | prop:prop_kettle | spider_basket / prop_kettle_merged_MAT_atlas_2 | depth 28 mm | 2 | 120,200 |  |
| rat_prop | high | obj:wok_spoon | rat:peeler_2 | spoon / peeler_2 (hips) | depth 25 mm | 11 | 152-154,158,188-192,196,230-234,238 |  |
| poke:prop_prop | high | obj:spider | prop:prop_kettle | spider_basket / prop_kettle_merged_MAT_atlas_2 | depth 28 mm | 2 | 158.5,199.5 |  |
| rat_sunk | high | rat:noodle_cook | prop:stand_porters_group |  / stand_porter_b_merged_MAT_atlas_2 | depth 28 mm | 1 | 22 |  |
| rat_sunk | high | rat:peeler_1 | obj:salt |  / prop_salt_merged_MAT_atlas_2 | depth 28 mm | 1 | 64 |  |
| rat_prop | high | kitchen | rat:taster | kitchen_counter / taster (upper_armL) | depth 19 mm | 29 | 16-18,24-26,32-34,40,86-88,106,144-146,1… |  |
| held_vs_surface | high | obj:plating_spider | obj:pot | spider_basket / prop_pot_merged_MAT_atlas_2 | depth 25 mm | 11 | 314-332,336 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:noodle_cook | stand_noodle_cook_body / noodle_cook (head) | depth 21 mm | 23 | 308,338-342,354-356,362,374,390,404,410,… |  |
| held_vs_surface | high | kitchen | obj:scallions | kitchen_counter / scal_whole_leaves | depth 27 mm | 2 | 20-22 |  |
| held_vs_holder | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (ear_01L) | depth 25 mm | 10 | 448-452,460-464,474-476,488-490 |  |
| rat_prop | high | prop:stand_blancher | rat:blancher | stand_blancher_body / blancher (ear_01L) | depth 26 mm | 7 | 98-100,112,138,150,178-180 |  |
| rat_rat | high | rat:cracker_1 | rat:taster | cracker_1 / taster (hips/head) | depth 23 mm | 13 | 302-308,312,320,330,386,394-396,402,406,… |  |
| rat_rat | high | rat:porter_a | rat:scorer | porter_a / scorer (head/hips) | depth 27 mm | 1 | 368 |  |
| rat_prop | high | prop:prop_garlic | rat:porter_b | prop_garlic_merged_FOOD_atlas_6 / porter_b (hips) | depth 26 mm | 2 | 264,284 |  |
| poke:held_vs_surface | high | obj:pot | prop:prop_kettle | prop_pot_merged_MAT_atlas_2 / prop_kettle_merged_MAT_atlas_2 | depth 26 mm | 2 | 52.5-53.5 |  |
| rat_sunk | high | rat:blancher | prop:stand_porters_group |  / stand_porter_a_merged_MAT_atlas_2 | depth 27 mm | 1 | 24 |  |
| rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (head/hips) | depth 25 mm | 7 | 36,48,68,94,98,120,124 |  |
| held_vs_holder | high | obj:oil_dish | rat:chef | oil_dish / chef (ear_01L) | depth 26 mm | 3 | 300-302,306 |  |
| rat_rat | high | rat:cracker_1 | rat:porter_b | cracker_1 / porter_b (ear_01L/spine_01) | depth 26 mm | 3 | 24,296,324 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:peeler_1 | tom_peeled_flesh / peeler_1 (head) | depth 24 mm | 9 | 50.4-51,180.4-182.5,193.4-195 |  |
| rat_rat | high | rat:peeler_2 | rat:plater | peeler_2 / plater (hips/head) | depth 26 mm | 2 | 432,442 |  |
| rat_prop | high | obj:spider | rat:blancher | spider_basket / blancher (tail_01) | depth 26 mm | 1 | 90 |  |
| rat_prop | high | obj:pot | rat:scallion_wash | prop_pot_merged_MAT_atlas_2 / scallion_wash (hips) | depth 26 mm | 1 | 546 |  |
| poke:held_vs_holder | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 7 | 164.5-169.5,175.5-176.5 |  |
| rat_prop | high | prop:prop_kettle | rat:peeler_1 | prop_kettle_merged_MAT_atlas_2 / peeler_1 (shinL) | depth 25 mm | 5 | 72,124,128,162,166 |  |
| held_vs_holder | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (ear_01L) | depth 25 mm | 5 | 352-356,362-364 |  |
| rat_rat | high | rat:cracker_1 | rat:peeler_1 | cracker_1 / peeler_1 (hips/thighR) | depth 25 mm | 6 | 52,160,540,546-550 |  |
| rat_prop | high | obj:bowl_2 | rat:plater | bowl_2 / plater (ear_01L) | depth 26 mm | 2 | 420,426 |  |
| rat_prop | high | obj:bowl_3 | rat:peeler_1 | bowl_3 / peeler_1 (tail_13) | depth 26 mm | 1 | 282 |  |
| rat_prop | high | prop:prop_jars | rat:blancher | prop_jars_merged_FOOD_atlas / blancher (upper_armR) | depth 26 mm | 1 | 4 |  |
| rat_prop | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 6 | 142-144,150-152,156-158 |  |
| prop_prop | high | kitchen | obj:bowl_3 | kitchen_counter / bowl_3 | depth 26 mm | 1 | 282 |  |
| rat_prop | high | obj:plating_spider | rat:scallion_cut | spider_basket / scallion_cut (head) | depth 26 mm | 1 | 366 |  |
| rat_prop | high | obj:noodles | rat:porter_a | dyn_noodles_cooked_merged_FOOD_atlas_18 / porter_a (hips) | depth 25 mm | 2 | 388,398 |  |
| rat_rat | high | rat:chopper | rat:peeler_1 | chopper / peeler_1 (hips/hips) | depth 25 mm | 2 | 54,74 |  |
| rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (footR) | depth 9 mm | 60 | 12,62,80,172-174,182-184,192,206,214,224… |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 5 | 126-130,138-140 |  |
| rat_prop | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 5 | 128,180-182,188,194 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 5 | 164-168,176-178 |  |
| held_vs_holder | high | obj:oil_dish | rat:taster | oil_dish / taster (ear_01L) | depth 25 mm | 3 | 296-298,308 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 5 | 206-210,216-218 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:cracker_2 | tom_scored_skin / cracker_2 (hips) | depth 25 mm | 2 | 50.4-51 |  |
| rat_rat | high | rat:peeler_1 | rat:peeler_2 | peeler_1 / peeler_2 (head/hips) | depth 24 mm | 6 | 222,240,250,508-510,516 |  |
| rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (footR) | depth 9 mm | 65 | 68-80,88-104,114-128,136-142,152-160,170… |  |
| held_vs_holder | high | obj:dish_whites | rat:taster | dish_whites / taster (ear_01L) | depth 25 mm | 1 | 360 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:blancher | stand_noodle_cook_body / blancher (hips) | depth 24 mm | 4 | 60-64,68 |  |
| held_vs_holder | high | obj:bowl_1 | rat:scallion_wash | bowl_1 / scallion_wash (finger_4_02L) | depth 24 mm | 4 | 524,528-532 |  |
| rat_rat | high | rat:peeler_2 | rat:porter_a | peeler_2 / porter_a (ear_01R/spine_01) | depth 24 mm | 4 | 526,538,542-544 |  |
| prop_prop | high | obj:tomato_2 | obj:tomato_3 | tom_whole_skin / tom_whole_skin | depth 22 mm | 12 | 0-2,280-298 |  |
| rat_prop | high | obj:egg_bowl | rat:taster | egg_bowl / taster (spine_02) | depth 23 mm | 9 | 302-312,318,362,398 |  |
| rat_prop | high | obj:tomato_1 | rat:cracker_2 | tom_scored_skin / cracker_2 (hips) | depth 25 mm | 2 | 4,50 |  |
| rat_prop | high | obj:tomato_2 | rat:chopper | tom_quartered_3_1 / chopper (hips) | depth 24 mm | 5 | 36,72-74,296-298 |  |
| held_vs_surface | high | kitchen | obj:plating_spider | kitchen_cabinets / spider_basket | depth 21 mm | 14 | 314-318,322-330,334-336,424,430-434 |  |
| rat_rat | high | rat:chef | rat:taster | chef / taster (ear_01R/spine_01) | depth 22 mm | 10 | 308-310,318-322,326-330,382,510 |  |
| poke:held_vs_holder | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 4 | 158.5,161.4-163.5 |  |
| rat_prop | high | obj:wok_spoon | rat:cracker_1 | spoon / cracker_1 (thighL) | depth 17 mm | 24 | 322,414-416,422-424,430-432,436-438,442-… |  |
| prop_prop | high | obj:bowl_1 | obj:towel | bowl_1 / towel | depth 9 mm | 152 | 0-252,550-598 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:peeler_1 | tom_peeled_flesh / peeler_1 (head) | depth 24 mm | 5 | 50.4,155.4-158.5 |  |
| rat_prop | high | prop:prop_kettle | rat:scorer | prop_kettle_merged_MAT_atlas_2 / scorer (tail_14) | depth 25 mm | 1 | 92 |  |
| rat_rat | high | rat:porter_a | rat:scallion_wash | porter_a / scallion_wash (spine_01/finger_2_02R) | depth 19 mm | 17 | 392-394,400,406-408,414,432-434,440,454,… |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 3 | 238-242 |  |
| poke:held_vs_holder | high | obj:tomato_2 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 3 | 197-199.5 |  |
| poke:rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (hips) | depth 16 mm | 26 | 50.4-51,53.5,155.4,157.5-158.5,161.4-162… |  |
| prop_prop | high | obj:dish_greens | prop:prop_mug | dish_greens / prop_mug_merged_MAT_atlas_2 | depth 23 mm | 5 | 478-486 |  |
| rat_rat | high | rat:chef | rat:porter_a | chef / porter_a (tail_03/hips) | depth 25 mm | 1 | 510 |  |
| rat_rat | high | rat:porter_b | rat:scorer | porter_b / scorer (chest/hips) | depth 25 mm | 1 | 524 |  |
| rat_prop | high | obj:tomato_3 | rat:blancher | tom_scored_skin / blancher (ear_01L) | depth 23 mm | 6 | 130-132,156-162 |  |
| held_vs_holder | high | obj:tomato_1 | rat:scorer | tom_whole_skin / scorer (head) | depth 24 mm | 2 | 6-8 |  |
| held_vs_holder | high | obj:tomato_2 | rat:chopper | tom_whole_skin / chopper (head) | depth 24 mm | 2 | 6-8 |  |
| held_vs_holder | high | obj:tomato_3 | rat:scorer | tom_whole_skin / scorer (head) | depth 24 mm | 2 | 14-16 |  |
| held_vs_holder | high | obj:tomato_1 | rat:chopper | tom_whole_skin / chopper (finger_1_02L) | depth 24 mm | 2 | 298-300 |  |
| rat_sunk | high | rat:porter_b | prop:prop_dish_rack |  / prop_dish_rack_merged_MAT_atlas_2 | depth 24 mm | 1 | 250 |  |
| poke:prop_prop | high | obj:towel | prop:prop_dish_rack | towel / prop_dish_rack_merged_MAT_atlas_2 | depth 13 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 2 | 160-162 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 2 | 198-200 |  |
| rat_prop | high | obj:carton | rat:porter_b | carton / porter_b (tail_01) | depth 17 mm | 23 | 294-338 |  |
| rat_prop | high | prop:prop_serving_plate | rat:chef | prop_serving_plate_merged_MAT_atlas_2 / chef (hips) | depth 21 mm | 10 | 392-406,506,538 |  |
| rat_prop | high | prop:prop_kettle | rat:plater | prop_kettle_merged_MAT_atlas_2 / plater (thighR) | depth 24 mm | 1 | 392 |  |
| needle:rat_prop | high | obj:wok_spoon | rat:porter_a | spoon / porter_a (thighL) | depth 22 mm | 7 | 274-286 |  |
| poke:prop_prop | high | obj:pot | obj:tomato_3 | prop_pot_merged_MAT_atlas_2 / tom_blanched_skin | depth 23 mm | 6 | 175.5-176.5,193.4-196.4 |  |
| rat_rat | high | rat:chef | rat:cracker_1 | chef / cracker_1 (hips/shinR) | depth 23 mm | 5 | 384-390,410 |  |
| rat_rat | high | rat:chopper | rat:scallion_cut | chopper / scallion_cut (hips/hips) | depth 23 mm | 3 | 300,526-528 |  |
| poke:prop_prop | high | obj:tomato_2 | prop:prop_kettle | tom_blanched_skin / prop_kettle_merged_MAT_atlas_2 | depth 24 mm | 2 | 158.5,163.5 |  |
| prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 300 | 0-598 |  |
| held_vs_surface | high | obj:tomato_1 | obj:tomato_3 | tom_scored_skin / tom_scored_skin | depth 24 mm | 2 | 54,298 |  |
| prop_prop | high | kitchen | obj:egg_bowl | kitchen_cabinets / egg_bowl | depth 8 mm | 140 | 320-598 |  |
| rat_sunk | high | rat:plater | kitchen |  / kitchen_cabinets | depth 24 mm | 2 | 392,452 |  |
| rat_rat | high | rat:peeler_1 | rat:seasoner | peeler_1 / seasoner (hips/thighL) | depth 24 mm | 1 | 58 |  |
| rat_prop | high | obj:plating_spider | rat:scallion_wash | spider_basket / scallion_wash (tail_14) | depth 24 mm | 2 | 546-548 |  |
| rat_prop | high | prop:stand_chef | rat:porter_a | stand_chef_merged_MAT_atlas_2 / porter_a (hips) | depth 24 mm | 1 | 356 |  |
| needle:rat_rat | high | rat:chopper | rat:scorer | chopper / scorer (ear_01L/spine_02) | depth 20 mm | 13 | 272-286,294-302 |  |
| held_vs_holder | high | obj:bowl_3 | rat:blancher | bowl_3 / blancher (upper_armL) | depth 23 mm | 3 | 560-562,566 |  |
| prop_prop | high | obj:tomato_2 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 23 mm | 2 | 0-2 |  |
| rat_rat | high | rat:peeler_1 | rat:porter_b | peeler_1 / porter_b (spine_02/ear_01L) | depth 18 mm | 17 | 22,524,552-556,560-564,570-572,580,586-5… |  |
| prop_prop | high | obj:tomato_3 | prop:prop_kettle | tom_blanched_skin / prop_kettle_merged_MAT_atlas_2 | depth 24 mm | 1 | 200 |  |
| held_vs_surface | high | obj:bowl_1 | prop:stand_porters_group | bowl_1 / stand_porter_a_merged_MAT_atlas_2 | depth 24 mm | 1 | 532 |  |
| poke:prop_prop | high | obj:tomato_3 | prop:prop_kettle | tom_blanched_skin / prop_kettle_merged_MAT_atlas_2 | depth 24 mm | 1 | 199.5 |  |
| rat_prop | high | prop:stand_chef | rat:cracker_1 | stand_chef_merged_MAT_atlas_2 / cracker_1 (hips) | depth 20 mm | 11 | 310,314,320,386,390,396,400-402,406-410 |  |
| prop_prop | high | obj:tomato_1 | obj:tomato_2 | tom_whole_skin / tom_whole_skin | depth 22 mm | 7 | 0-2,288-296 |  |
| rat_prop | high | kitchen | rat:scallion_cut | kitchen_counter / scallion_cut (finger_1_02R) | depth 19 mm | 15 | 36-38,50-52,300,306-310,500-502,508,532-… |  |
| prop_prop | high | obj:pot | obj:tomato_2 | prop_pot_merged_MAT_atlas_2 / tom_scored_skin | depth 23 mm | 3 | 134-136,152 |  |
| rat_prop | high | prop:stand_porters_group | rat:blancher | stand_porter_a_merged_MAT_atlas_2 / blancher (hips) | depth 23 mm | 2 | 24-26 |  |
| poke:rat_prop | high | kitchen | rat:peeler_1 | kitchen_cabinets / peeler_1 (head) | depth 20 mm | 11 | 156-157.5,161.4,163.5-164.5,173.4,180.4,… |  |
| needle:prop_prop | high | obj:towel | prop:prop_dish_rack | towel / prop_dish_rack_merged_MAT_atlas_2 | depth 13 mm | 31 | 270-330 |  |
| held_vs_surface | high | kitchen | obj:egg_1 | kitchen_counter / egg_whole | depth 23 mm | 3 | 36-40 |  |
| rat_prop | high | obj:dish_whites | rat:cracker_1 | dish_whites / cracker_1 (footL) | depth 23 mm | 1 | 362 |  |
| rat_prop | high | obj:carton | rat:cracker_2 | carton / cracker_2 (forearmR) | depth 18 mm | 18 | 56,108,506-536 |  |
| needle:rat_prop | high | kitchen | rat:chopper | kitchen_counter / chopper (tail_14) | depth 16 mm | 21 | 288-320,324-330 |  |
| rat_prop | high | obj:egg_bowl | rat:blancher | egg_bowl / blancher (hips) | depth 23 mm | 1 | 48 |  |
| poke:prop_prop | high | obj:pot | obj:tomato_2 | prop_pot_merged_MAT_atlas_2 / tom_blanched_skin | depth 23 mm | 1 | 155.4 |  |
| poke:rat_rat | high | rat:peeler_1 | rat:peeler_2 | peeler_1 / peeler_2 (spine_01/ear_01R) | depth 22 mm | 3 | 50.4,181,193.4 |  |
| held_vs_surface | high | kitchen | obj:egg_4 | kitchen_counter / egg_whole | depth 22 mm | 3 | 110,114-116 |  |
| held_vs_surface | high | kitchen | obj:tomato_2 | kitchen_counter / tom_blanched_skin | depth 21 mm | 5 | 4,90,170,174,178 |  |
| held_vs_surface | high | kitchen | obj:egg_2 | kitchen_counter / egg_whole | depth 22 mm | 2 | 62-64 |  |
| rat_prop | high | obj:tomato_1 | rat:peeler_2 | tom_peeling_skin / peeler_2 (head) | depth 22 mm | 2 | 144,148 |  |
| held_vs_holder | high | obj:salt | rat:seasoner | prop_salt_merged_MAT_atlas_2 / seasoner (spine_02) | depth 22 mm | 4 | 138,150-154 |  |
| rat_prop | high | obj:egg_1 | rat:peeler_1 | egg_cracked / peeler_1 (spine_01) | depth 23 mm | 1 | 52 |  |
| held_vs_surface | high | kitchen | obj:egg_3 | kitchen_counter / egg_whole | depth 22 mm | 2 | 88-90 |  |
| held_vs_holder | high | obj:plate_egg | rat:cracker_1 | plate_egg / cracker_1 (spine_02) | depth 20 mm | 8 | 332-340,346,382-384 |  |
| poke:rat_prop | high | kitchen | rat:chopper | kitchen_counter / chopper (forearmL) | depth 20 mm | 9 | 50.4,158.5,164.5-167,173.4,181-183.5 |  |
| prop_prop | high | obj:pot | obj:tomato_3 | prop_pot_merged_MAT_atlas_2 / tom_blanched_skin | depth 22 mm | 2 | 176,196 |  |
| rat_prop | high | obj:plate_egg | rat:plater | plate_egg / plater (spine_02) | depth 22 mm | 2 | 498,506 |  |
| held_vs_surface | high | obj:bowl_3 | obj:noodles | bowl_3 / noodles | depth 22 mm | 1 | 302 |  |
| held_vs_holder | high | obj:egg_bowl | rat:chef | egg_bowl / chef (hips) | depth 21 mm | 4 | 310-312,316-318 |  |
| rat_prop | high | prop:prop_board | rat:chopper | prop_board_merged_MAT_atlas_2 / chopper (footR) | depth 19 mm | 12 | 2-8,14-18,258,264,296-298,534 |  |
| rat_prop | high | obj:tomato_2 | rat:peeler_2 | tom_peeling_skin / peeler_2 (head) | depth 22 mm | 3 | 182,186,196 |  |
| rat_prop | high | obj:tomato_1 | rat:scorer | tom_peeled_flesh / scorer (upper_armL) | depth 22 mm | 2 | 160,286 |  |
| prop_prop | high | obj:carton | obj:noodles | carton / dyn_noodles_cooked_merged_FOOD_atlas_18 | depth 17 mm | 16 | 404-434 |  |
| prop_prop | high | obj:carton | obj:colander | carton / colander_body | depth 16 mm | 19 | 404-440 |  |
| rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (hips) | depth 6 mm | 50 | 0,4,8,14,24,30,40,46-48,52,60-62,66,78,8… |  |
| rat_prop | high | obj:carton | rat:peeler_1 | carton / peeler_1 (hips) | depth 16 mm | 19 | 140-148,152-154,158,180-186,190-198,220-… |  |
| rat_prop | high | obj:tomato_3 | rat:peeler_1 | tom_blanched_skin / peeler_1 (finger_4_02R) | depth 21 mm | 3 | 222-226 |  |
| rat_prop | high | obj:egg_bowl | rat:chopper | egg_bowl / chopper (spine_01) | depth 22 mm | 1 | 300 |  |
| held_vs_surface | high | obj:pot | prop:prop_fruit_bowl | prop_pot_merged_MAT_atlas_2 / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 21 mm | 3 | 30-32,374 |  |
| rat_prop | high | obj:colander | rat:cracker_1 | colander_body / cracker_1 (spine_01) | depth 17 mm | 15 | 412-440 |  |
| rat_prop | high | prop:stand_porters_group | rat:cracker_1 | stand_porter_a_merged_MAT_atlas_2 / cracker_1 (ear_01L) | depth 14 mm | 25 | 136-138,146,190,210-214,248,258,542-546,… |  |
| prop_prop | high | obj:bowl_2 | obj:noodle_clump_2 | bowl_2 / dyn_noodles_cooked_merged_FOOD_atlas_13 | depth 22 mm | 1 | 416 |  |
| rat_prop | high | obj:ice_bath | rat:seasoner | prop_ice_bath_merged_ICE_cubes / seasoner (hips) | depth 21 mm | 3 | 138,154-156 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:blancher | prop_fruit_bowl_merged_FOOD_atlas_16 / blancher (footR) | depth 22 mm | 1 | 8 |  |
| rat_rat | high | rat:peeler_1 | rat:scallion_cut | peeler_1 / scallion_cut (head/thighL) | depth 21 mm | 2 | 504,518 |  |
| rat_prop | high | obj:tasting_spoon | rat:scallion_cut | tasting_spoon / scallion_cut (head) | depth 16 mm | 17 | 298-300,306,310,314-332,336-338,362 |  |
| poke:rat_prop | high | obj:ice_bath | rat:seasoner | prop_ice_bath_merged_ICE_cubes / seasoner (hips) | depth 21 mm | 2 | 155.4-156 |  |
| rat_rat | high | rat:porter_a | rat:scallion_cut | porter_a / scallion_cut (upper_armR/hips) | depth 20 mm | 4 | 358,378,524,566 |  |
| rat_rat | high | rat:chopper | rat:taster | chopper / taster (hips/spine_01) | depth 21 mm | 3 | 86,106,506 |  |
| prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 118 | 0-24,384,392-598 |  |
| held_vs_holder | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 20 mm | 4 | 80-84,96 |  |
| held_vs_surface | high | obj:tomato_2 | obj:tomato_3 | tom_scored_skin / tom_scored_calyx | depth 21 mm | 1 | 114 |  |
| prop_prop | high | kitchen | obj:noodle_clump_2 | kitchen_counter / dyn_noodles_cooked_merged_FOOD_atlas_18 | depth 21 mm | 1 | 416 |  |
| rat_rat | high | rat:chopper | rat:cracker_1 | chopper / cracker_1 (ear_01R/spine_01) | depth 21 mm | 2 | 50,300 |  |
| rat_prop | high | obj:dish_whites | rat:blancher | dish_whites / blancher (shinR) | depth 21 mm | 1 | 30 |  |
| rat_prop | high | obj:wok_eggs | rat:cracker_1 | scrambled_egg / cracker_1 (spine_02) | depth 20 mm | 6 | 342,346-348,376,382-384 |  |
| rat_prop | high | obj:wok | rat:porter_a | prop_wok_merged_MAT_atlas_2 / porter_a (spine_02) | depth 21 mm | 2 | 304,354 |  |
| rat_rat | high | rat:cracker_1 | rat:seasoner | cracker_1 / seasoner (head/spine_02) | depth 20 mm | 4 | 60-62,114,388 |  |
| rat_rat | high | rat:blancher | rat:scallion_cut | blancher / scallion_cut (hips/tail_07) | depth 21 mm | 1 | 26 |  |
| rat_prop | high | obj:egg_bowl | rat:scallion_cut | egg_bowl / scallion_cut (spine_02) | depth 20 mm | 4 | 300,342-346 |  |
| held_vs_holder | high | obj:egg_1 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 20 mm | 3 | 30-32,46 |  |
| poke:held_vs_surface | high | obj:tomato_1 | obj:tomato_2 | tom_scored_skin / tom_scored_skin | depth 21 mm | 2 | 52.5-53.5 |  |
| held_vs_surface | high | kitchen | obj:tomato_1 | kitchen_counter / tom_blanched_skin | depth 20 mm | 3 | 4,70,132 |  |
| held_vs_holder | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 3 | 106-108,122 |  |
| held_vs_holder | high | obj:bowl_3 | rat:scallion_cut | bowl_3 / scallion_cut (finger_4_02L) | depth 21 mm | 2 | 562,566 |  |
| rat_rat | high | rat:cracker_2 | rat:seasoner | cracker_2 / seasoner (ear_01R/spine_02) | depth 19 mm | 6 | 34-38,80,86-88 |  |
| rat_prop | high | obj:plate_egg | rat:taster | plate_egg / taster (spine_02) | depth 16 mm | 15 | 296-298,302-308,318,358,362,392-396,402-… |  |
| rat_prop | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (forearmL) | depth 20 mm | 3 | 454-456,466 |  |
| rat_prop | high | obj:bowl_3 | rat:cracker_2 | bowl_3 / cracker_2 (tail_01) | depth 20 mm | 3 | 506-510 |  |
| rat_prop | high | prop:prop_board | rat:cracker_2 | prop_board_merged_MAT_atlas_2 / cracker_2 (shinL) | depth 19 mm | 7 | 26,132,224,286,348,500,504 |  |
| rat_rat | high | rat:blancher | rat:chopper | blancher / chopper (spine_01/thighL) | depth 20 mm | 4 | 40,508-510,524 |  |
| held_vs_holder | high | obj:egg_2 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 2 | 56-58 |  |
| rat_prop | high | obj:tomato_3 | rat:chopper | tom_scored_skin / chopper (spine_02) | depth 20 mm | 2 | 46,298 |  |
| rat_prop | high | prop:stand_ladle | rat:plater | stand_ladle_body / plater (forearmL) | depth 20 mm | 1 | 484 |  |
| rat_prop | high | obj:carton | rat:scallion_wash | carton / scallion_wash (thighR) | depth 20 mm | 2 | 518,522 |  |
| poke:rat_prop | high | obj:carton | rat:peeler_1 | carton / peeler_1 (hips) | depth 16 mm | 14 | 155.4,157.5-158.5,182.5-183.5,194-199.5 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:porter_b | prop_fruit_bowl_merged_FOOD_atlas_16 / porter_b (tail_01) | depth 20 mm | 1 | 376 |  |
| rat_rat | high | rat:cracker_2 | rat:noodle_cook | cracker_2 / noodle_cook (hips/upper_armL) | depth 20 mm | 1 | 506 |  |
| rat_prop | high | prop:prop_garlic | rat:chopper | prop_garlic_merged_FOOD_atlas_6 / chopper (hips) | depth 20 mm | 1 | 532 |  |
| poke:rat_prop | high | obj:pot | rat:taster | prop_pot_merged_MAT_atlas_2 / taster (spine_01) | depth 20 mm | 1 | 50.4 |  |
| held_vs_holder | high | obj:egg_bowl | rat:cracker_1 | egg_bowl / cracker_1 (spine_02) | depth 19 mm | 6 | 298-308 |  |
| held_vs_surface | high | obj:recipe_card | obj:tomato_3 | recipe_card / tom_blanched_skin | depth 19 mm | 3 | 102-104,210 |  |
| rat_prop | high | prop:prop_board | rat:peeler_2 | prop_board_merged_MAT_atlas_2 / peeler_2 (head) | depth 19 mm | 5 | 162,200,206,246,534 |  |
| rat_prop | high | obj:pot | rat:taster | prop_pot_merged_MAT_atlas_2 / taster (spine_02) | depth 20 mm | 1 | 50 |  |
| rat_rat | high | rat:scallion_cut | rat:scallion_wash | scallion_cut / scallion_wash (spine_01/ear_01L) | depth 19 mm | 4 | 54,58-60,64 |  |
| rat_rat | high | rat:cracker_2 | rat:scorer | cracker_2 / scorer (hips/hips) | depth 20 mm | 1 | 76 |  |
| rat_sunk | high | rat:peeler_1 | kitchen |  / kitchen_cabinets | depth 20 mm | 1 | 124 |  |
| needle:rat_rat | high | rat:porter_a | rat:seasoner | porter_a / seasoner (neck/head) | depth 19 mm | 5 | 294-302 |  |
| rat_prop | high | obj:tomato_3 | rat:peeler_2 | tom_blanched_skin / peeler_2 (finger_4_02L) | depth 19 mm | 4 | 222,228,234-236 |  |
| rat_prop | high | prop:prop_dish_rack | rat:porter_b | prop_dish_rack_merged_MAT_atlas_2 / porter_b (hips) | depth 19 mm | 4 | 250-254,276 |  |
| prop_prop | high | obj:bowl_1 | obj:noodle_clump_1 | bowl_1 / dyn_noodles_cooked_merged_FOOD_atlas_13 | depth 20 mm | 1 | 408 |  |
| poke:held_vs_surface | high | kitchen | obj:tomato_2 | kitchen_counter / tom_blanched_skin | depth 20 mm | 1 | 174 |  |
| rat_rat | high | rat:blancher | rat:seasoner | blancher / seasoner (head/head) | depth 19 mm | 2 | 10,384 |  |
| rat_prop | high | prop:prop_board | rat:scorer | prop_board_merged_MAT_atlas_2 / scorer (forearmR) | depth 19 mm | 4 | 2,6,12,16 |  |
| held_vs_surface | high | obj:tomato_1 | prop:prop_board | tom_whole_skin / prop_board_merged_MAT_atlas_2 | depth 19 mm | 4 | 6,162-164,298 |  |
| rat_prop | high | prop:prop_board | rat:blancher | prop_board_merged_MAT_atlas_2 / blancher (thighR) | depth 19 mm | 4 | 22,36-38,564 |  |
| rat_prop | high | obj:scallions | rat:cracker_1 | scal_whole_leaves / cracker_1 (spine_01) | depth 20 mm | 1 | 24 |  |
| rat_prop | high | obj:egg_bowl | rat:chef | egg_bowl / chef (chest) | depth 18 mm | 6 | 306-308,384-390 |  |
| rat_prop | high | obj:tomato_1 | rat:blancher | tom_scored_skin / blancher (thighL) | depth 20 mm | 1 | 90 |  |
| needle:rat_prop | high | obj:carton | rat:porter_a | carton / porter_a (forearmR) | depth 17 mm | 10 | 270-288 |  |
| poke:prop_prop | high | obj:bowl_1 | obj:towel | bowl_1 / towel | depth 9 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| rat_prop | high | obj:plate_egg | rat:blancher | plate_egg / blancher (hips) | depth 19 mm | 1 | 52 |  |
| rat_rat | high | rat:chopper | rat:peeler_2 | chopper / peeler_2 (hips/tail_01) | depth 19 mm | 1 | 258 |  |
| poke:held_vs_surface | high | obj:tomato_1 | obj:tomato_3 | tom_scored_skin / tom_scored_skin | depth 19 mm | 1 | 53.5 |  |
| rat_prop | high | obj:ladle | rat:porter_b | dyn_ladle_merged_MAT_atlas_2 / porter_b (hips) | depth 19 mm | 1 | 18 |  |
| rat_prop | high | obj:dish_greens | rat:scallion_wash | dish_greens / scallion_wash (forearmR) | depth 19 mm | 1 | 66 |  |
| rat_prop | high | obj:plating_spider | rat:porter_a | dyn_spider_merged_MAT_atlas_2 / porter_a (hips) | depth 19 mm | 1 | 360 |  |
| held_vs_holder | high | obj:bowl_2 | rat:chopper | bowl_2 / chopper (spine_02) | depth 18 mm | 3 | 530,534-536 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:noodle_cook | prop_fruit_bowl_merged_FOOD_atlas_16 / noodle_cook (tail_01) | depth 19 mm | 2 | 32-34 |  |
| poke:held_vs_surface | high | obj:tomato_1 | prop:prop_board | tom_peeled_flesh / prop_board_merged_MAT_atlas_2 | depth 19 mm | 2 | 161.4-162 |  |
| rat_rat | high | rat:cracker_2 | rat:scallion_wash | cracker_2 / scallion_wash (thighR/thighR) | depth 19 mm | 1 | 522 |  |
| poke:rat_prop | high | prop:prop_board | rat:peeler_2 | prop_board_merged_MAT_atlas_2 / peeler_2 (forearmR) | depth 18 mm | 3 | 161.4-162,199.5 |  |
| held_vs_surface | high | obj:tomato_2 | prop:prop_board | tom_whole_skin / prop_board_merged_MAT_atlas_2 | depth 19 mm | 2 | 6,200 |  |
| rat_prop | high | obj:tomato_2 | rat:cracker_2 | tom_scored_skin / cracker_2 (upper_armR) | depth 19 mm | 2 | 52,80 |  |
| poke:held_vs_surface | high | obj:pot | obj:spider | prop_pot_merged_MAT_atlas_2 / spider_basket | depth 18 mm | 5 | 155.4,176.5,193.4,196-196.4 |  |
| rat_prop | high | obj:egg_3 | rat:cracker_1 | egg_cracked / cracker_1 (forearmR) | depth 18 mm | 3 | 92-94,98 |  |
| rat_prop | high | prop:prop_dish_rack | rat:scallion_wash | prop_dish_rack_merged_MAT_atlas_2 / scallion_wash (hips) | depth 18 mm | 3 | 546-550 |  |
| rat_prop | high | obj:plate_egg | rat:porter_a | plate_egg / porter_a (spine_02) | depth 19 mm | 1 | 356 |  |
| rat_rat | high | rat:blancher | rat:scorer | blancher / scorer (ear_01R/hips) | depth 18 mm | 2 | 92,562 |  |
| poke:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| held_vs_surface | high | obj:oil_dish | prop:stand_chef | oil_dish / stand_chef_merged_MAT_atlas_2 | depth 18 mm | 2 | 298-300 |  |
| rat_prop | high | obj:salt | rat:seasoner | prop_salt_merged_MAT_atlas_2 / seasoner (spine_02) | depth 18 mm | 2 | 136,142 |  |
| rat_rat | high | rat:peeler_1 | rat:plater | peeler_1 / plater (ear_01L/shoulderR) | depth 18 mm | 2 | 438,448 |  |
| poke:rat_rat | high | rat:chopper | rat:peeler_1 | chopper / peeler_1 (hips/hips) | depth 18 mm | 2 | 51,53.5 |  |
| poke:held_vs_surface | high | obj:tomato_2 | prop:prop_board | tom_peeled_flesh / prop_board_merged_MAT_atlas_2 | depth 18 mm | 1 | 199.5 |  |
| rat_prop | high | obj:noodles | rat:plater | dyn_noodles_cooked_merged_FOOD_atlas_13 / plater (head) | depth 18 mm | 3 | 398-402 |  |
| prop_prop | high | obj:tomato_3 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 16 mm | 7 | 0-12 |  |
| poke:rat_prop | high | obj:wok_spoon | rat:peeler_2 | spoon / peeler_2 (thighR) | depth 16 mm | 7 | 157.5-158.5,195-197 |  |
| rat_prop | high | obj:carton | rat:porter_a | carton / porter_a (tail_01) | depth 17 mm | 4 | 268-270,288,364 |  |
| rat_prop | high | obj:tomato_2 | rat:seasoner | tom_scored_skin / seasoner (head) | depth 18 mm | 1 | 80 |  |
| poke:rat_prop | high | obj:salt | rat:seasoner | prop_salt_merged_MAT_atlas_2 / seasoner (head) | depth 18 mm | 1 | 155.4 |  |
| rat_prop | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (hips) | depth 17 mm | 4 | 160,182-184,222 |  |
| held_vs_holder | high | obj:carton | rat:porter_a | carton / porter_a (head) | depth 18 mm | 3 | 18-22 |  |
| rat_prop | high | obj:egg_2 | rat:porter_a | egg_whole / porter_a (upper_armL) | depth 18 mm | 3 | 18-22 |  |
| rat_prop | high | obj:tasting_spoon | rat:cracker_1 | tasting_spoon / cracker_1 (tail_01) | depth 13 mm | 18 | 304-308,348,354-356,362-364,370,376-384,… |  |
| prop_prop | high | obj:tomato_1 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 18 mm | 2 | 0-2 |  |
| held_vs_surface | high | obj:ladle | prop:stand_ladle | dyn_ladle_merged_MAT_atlas_2 / stand_ladle_body | depth 18 mm | 2 | 458,484 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:peeler_2 | tom_blanched_skin / peeler_2 (head) | depth 17 mm | 5 | 181,194.4-196 |  |
| held_vs_surface | high | obj:pot | obj:spider | prop_pot_merged_MAT_atlas_2 / spider_basket | depth 16 mm | 6 | 116,134,152,176,196,352 |  |
| rat_prop | high | obj:pot | rat:blancher | prop_pot_merged_MAT_atlas_2 / blancher (hips) | depth 16 mm | 8 | 98,116-118,134-136,176,196,354 |  |
| needle:rat_prop | high | kitchen | rat:peeler_1 | kitchen_counter / peeler_1 (upper_armL) | depth 18 mm | 1 | 270 |  |
| rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (forearmR) | depth 10 mm | 26 | 296,412-414,422-424,432,436-438,444-446,… |  |
| rat_prop | high | obj:scallions | rat:peeler_1 | scal_whole_leaves / peeler_1 (spine_02) | depth 18 mm | 1 | 22 |  |
| rat_prop | high | obj:tomato_3 | rat:porter_a | tom_whole_skin / porter_a (forearmR) | depth 18 mm | 1 | 304 |  |
| rat_prop | high | obj:carton | rat:seasoner | carton / seasoner (forearmL) | depth 17 mm | 4 | 506-510,536 |  |
| held_vs_holder | high | obj:bowl_1 | rat:peeler_1 | bowl_1 / peeler_1 (upper_armL) | depth 17 mm | 3 | 528-532 |  |
| rat_prop | high | obj:towel | rat:scallion_wash | towel / scallion_wash (shinL) | depth 18 mm | 1 | 550 |  |
| rat_prop | high | obj:pot | rat:seasoner | prop_pot_merged_MAT_atlas_2 / seasoner (spine_01) | depth 18 mm | 1 | 362 |  |
| rat_prop | high | obj:sponge | rat:scallion_wash | dyn_sponge_merged_MAT_atlas_2 / scallion_wash (hips) | depth 18 mm | 1 | 546 |  |
| needle:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 31 | 270-330 |  |
| rat_prop | high | obj:egg_1 | rat:porter_a | egg_whole / porter_a (upper_armR) | depth 17 mm | 3 | 18-22 |  |
| held_vs_surface | high | obj:oil_dish | obj:plate_egg | oil_dish / plate_egg | depth 17 mm | 3 | 296-300 |  |
| rat_prop | high | obj:ice_bath | rat:peeler_1 | prop_ice_bath_merged_MAT_atlas_2 / peeler_1 (head) | depth 14 mm | 11 | 64,130-136,168-174,212-214 |  |
| poke:rat_prop | high | kitchen | rat:porter_a | kitchen_counter / porter_a (finger_1_02R) | depth 13 mm | 15 | 50.4-52.5,156-158.5,164.5-167,181,193.4-… |  |
| rat_prop | high | obj:oil_dish | rat:chef | oil_dish / chef (shinL) | depth 16 mm | 4 | 384-390 |  |
| rat_rat | high | rat:chopper | rat:seasoner | chopper / seasoner (head/spine_01) | depth 17 mm | 1 | 402 |  |
| rat_rat | high | rat:peeler_2 | rat:scallion_cut | peeler_2 / scallion_cut (spine_02/ear_01R) | depth 17 mm | 1 | 504 |  |
| rat_prop | high | obj:carton | rat:noodle_cook | carton / noodle_cook (footL) | depth 17 mm | 1 | 506 |  |
| rat_prop | high | prop:prop_mug | rat:porter_a | prop_mug_merged_MAT_atlas_2 / porter_a (shoulderR) | depth 17 mm | 2 | 296,302 |  |
| needle:rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (head) | depth 10 mm | 23 | 270,288-330 |  |
| rat_prop | high | obj:pot | rat:chopper | prop_pot_merged_MAT_atlas_2 / chopper (head) | depth 17 mm | 1 | 40 |  |
| rat_prop | high | obj:colander | rat:peeler_2 | colander_body / peeler_2 (spine_01) | depth 17 mm | 1 | 442 |  |
| rat_prop | high | obj:wok_spoon | rat:taster | spoon / taster (spine_01) | depth 17 mm | 2 | 382,408 |  |
| needle:rat_prop | high | prop:prop_cookbooks | rat:noodle_cook | prop_cookbooks_merged_MAT_atlas_2 / noodle_cook (tail_01) | depth 8 mm | 29 | 272-284,288-330 |  |
| rat_prop | high | obj:brush | rat:cracker_2 | brush / cracker_2 (head) | depth 17 mm | 1 | 504 |  |
| held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 6 mm | 35 | 80-82,92-100,112-118,122-124,132-138,142… |  |
| rat_prop | high | obj:pot | rat:porter_b | prop_pot_merged_MAT_atlas_2 / porter_b (head) | depth 17 mm | 2 | 342,402 |  |
| held_vs_surface | high | obj:scallions | prop:prop_board | scal_whole_leaves / prop_board_merged_MAT_atlas_2 | depth 17 mm | 1 | 22 |  |
| rat_prop | high | prop:stand_porters_group | rat:porter_b | stand_porter_b_merged_MAT_atlas_2 / porter_b (shinR) | depth 9 mm | 24 | 26,32,66,106,394,414,418-420,424-426,434… |  |
| needle:rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (shinR) | depth 9 mm | 24 | 270-274,284,290-328 |  |
| poke:rat_prop | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (hips) | depth 17 mm | 2 | 182.5-183.5 |  |
| rat_prop | high | prop:prop_egg_carton | rat:porter_a | carton_lid / porter_a (ear_01R) | depth 17 mm | 1 | 16 |  |
| rat_prop | high | prop:stand_chef | rat:taster | stand_chef_merged_MAT_atlas_2 / taster (spine_01) | depth 16 mm | 5 | 302-308,362 |  |
| rat_rat | high | rat:scallion_wash | rat:seasoner | scallion_wash / seasoner (hips/tail_03) | depth 17 mm | 1 | 518 |  |
| rat_prop | high | obj:egg_4 | rat:cracker_2 | egg_cracked / cracker_2 (shoulderR) | depth 16 mm | 3 | 118-120,124 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:cracker_2 | prop_fruit_bowl_merged_FOOD_atlas_16 / cracker_2 (tail_14) | depth 13 mm | 11 | 2-18,22-24 |  |
| poke:rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (footR) | depth 9 mm | 23 | 155.4-158.5,161.4,173.4-176.5,180.4-183.… |  |
| prop_prop | high | obj:oil_dish | obj:wok_eggs | oil_dish / scrambled_egg | depth 17 mm | 1 | 382 |  |
| rat_prop | high | prop:prop_garlic | rat:porter_a | prop_garlic_merged_FOOD_atlas_6 / porter_a (upper_armL) | depth 17 mm | 1 | 548 |  |
| held_vs_holder | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (spine_01) | depth 16 mm | 4 | 184-186,190,194 |  |
| rat_prop | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (spine_02) | depth 15 mm | 6 | 8-10,338-342,346 |  |
| rat_prop | high | obj:wok_eggs | rat:chef | scrambled_egg / chef (hips) | depth 16 mm | 1 | 384 |  |
| prop_prop | high | obj:bowl_3 | obj:noodle_clump_3 | bowl_3 / dyn_noodles_cooked_merged_FOOD_atlas_13 | depth 16 mm | 1 | 424 |  |
| rat_prop | high | obj:tomato_1 | rat:chopper | tom_whole_skin / chopper (thighR) | depth 16 mm | 3 | 10-12,20 |  |
| rat_rat | high | rat:blancher | rat:porter_a | blancher / porter_a (shinR/thighR) | depth 16 mm | 2 | 46,524 |  |
| rat_prop | high | obj:pot | rat:cracker_1 | prop_pot_merged_MAT_atlas_2 / cracker_1 (spine_01) | depth 16 mm | 1 | 46 |  |
| rat_rat | high | rat:porter_b | rat:scallion_wash | porter_b / scallion_wash (spine_02/finger_2_02L) | depth 16 mm | 1 | 68 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (spine_01) | depth 15 mm | 4 | 146-148,152,156 |  |
| rat_prop | high | obj:bowl_1 | rat:peeler_1 | bowl_1 / peeler_1 (ear_01L) | depth 16 mm | 2 | 260,534 |  |
| rat_prop | high | obj:plate_egg | rat:cracker_1 | plate_egg / cracker_1 (head) | depth 15 mm | 4 | 320,348,392-394 |  |
| held_vs_holder | high | obj:knife | rat:chopper | dyn_knife_merged_MAT_atlas_2 / chopper (head) | depth 15 mm | 3 | 256-260 |  |
| rat_prop | high | obj:plate_egg | rat:scallion_cut | plate_egg / scallion_cut (hips) | depth 16 mm | 1 | 332 |  |
| poke:rat_prop | high | obj:tomato_3 | rat:blancher | tom_scored_skin / blancher (ear_01R) | depth 15 mm | 3 | 156,161.4-162 |  |
| rat_prop | high | obj:egg_3 | rat:cracker_2 | egg_cracked / cracker_2 (forearmL) | depth 15 mm | 2 | 56,96 |  |
| held_vs_surface | high | obj:ice_bath | obj:tomato_3 | prop_ice_bath_merged_ICE_cubes / tom_scored_skin | depth 15 mm | 3 | 106,208,216 |  |
| rat_prop | high | prop:prop_board | rat:porter_a | prop_board_merged_MAT_atlas_2 / porter_a (thighR) | depth 15 mm | 3 | 372,552-554 |  |
| prop_prop | high | obj:pot | obj:tomato_1 | prop_pot_merged_MAT_atlas_2 / tom_blanched_skin | depth 15 mm | 1 | 116 |  |
| rat_prop | high | obj:carton | rat:scallion_cut | carton / scallion_cut (thighR) | depth 15 mm | 3 | 354,480,560 |  |
| needle:rat_rat | high | rat:cracker_2 | rat:peeler_1 | cracker_2 / peeler_1 (hips/thighR) | depth 14 mm | 5 | 288,308,314-318 |  |
| poke:rat_prop | high | obj:tasting_spoon | rat:blancher | tasting_spoon / blancher (thighL) | depth 15 mm | 1 | 50.4 |  |
| rat_prop | high | obj:egg_2 | rat:peeler_2 | egg_whole / peeler_2 (hips) | depth 15 mm | 1 | 58 |  |
| rat_prop | high | prop:prop_garlic | rat:peeler_2 | prop_garlic_merged_FOOD_atlas_6 / peeler_2 (ear_01R) | depth 14 mm | 3 | 48-50,538 |  |
| rat_prop | high | obj:egg_bowl | rat:cracker_2 | egg_bowl / cracker_2 (head) | depth 15 mm | 2 | 120,124 |  |
| rat_rat | high | rat:noodle_cook | rat:porter_a | noodle_cook / porter_a (head/forearmL) | depth 15 mm | 2 | 306,346 |  |
| poke:rat_prop | high | kitchen | rat:seasoner | kitchen_counter / seasoner (finger_3_02R) | depth 12 mm | 11 | 50.4-53.5,168.5,173.4-174,180.4,197-199.… |  |
| held_vs_surface | high | obj:bowl_2 | obj:bowl_3 | bowl_2 / bowl_3 | depth 15 mm | 1 | 294 |  |
| needle:rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (shinL) | depth 13 mm | 6 | 310-316,326-328 |  |
| rat_prop | high | prop:prop_scallion_board | rat:scallion_cut | scallion_board / scallion_cut (finger_1_02R) | depth 6 mm | 29 | 4,10,106,130,136-138,152,158-160,198-200… |  |
| rat_prop | high | obj:tomato_3 | rat:cracker_1 | tom_scored_skin / cracker_1 (chest) | depth 15 mm | 1 | 100 |  |
| poke:rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (ear_01R) | depth 10 mm | 15 | 50.4-51,156,162-168.5,173.4,176.5,180.4,… |  |
| held_vs_surface | high | obj:egg_1 | obj:egg_bowl | egg_cracked / egg_bowl | depth 15 mm | 1 | 46 |  |
| rat_prop | high | prop:stand_chef | rat:blancher | stand_chef_merged_MAT_atlas_2 / blancher (thighR) | depth 15 mm | 1 | 52 |  |
| rat_rat | high | rat:chef | rat:chopper | chef / chopper (thighR/tail_01) | depth 12 mm | 9 | 332,340,364-368,372,380,410,492 |  |
| needle:rat_prop | high | prop:prop_letterboard | rat:chopper | prop_letterboard_merged_MAT_atlas_2 / chopper (footR) | depth 9 mm | 18 | 270,290-294,304-330 |  |
| rat_prop | high | prop:prop_dish_rack | rat:noodle_cook | prop_dish_rack_merged_MAT_atlas_2 / noodle_cook (spine_01) | depth 14 mm | 2 | 6,12 |  |
| held_vs_surface | high | obj:bowl_1 | obj:towel | bowl_1 / towel | depth 15 mm | 1 | 254 |  |
| held_vs_holder | high | obj:pot | rat:porter_b | prop_pot_merged_MAT_atlas_2 / porter_b (head) | depth 15 mm | 1 | 352 |  |
| held_vs_holder | high | obj:wok_spoon | rat:chef | spoon / chef (head) | depth 14 mm | 3 | 360-362,400 |  |
| poke:rat_prop | high | kitchen | rat:scorer | kitchen_counter / scorer (forearmL) | depth 14 mm | 3 | 195-196.4 |  |
| poke:held_vs_holder | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (spine_01) | depth 14 mm | 3 | 183.5,193.4-194 |  |
| poke:rat_prop | high | obj:pot | rat:blancher | prop_pot_merged_MAT_atlas_2 / blancher (head) | depth 13 mm | 7 | 155.4,175.5-176.5,194.4-196.4 |  |
| poke:rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (head) | depth 12 mm | 7 | 50.4,176.5,193.4-196.4 |  |
| poke:rat_prop | high | obj:salt | rat:noodle_cook | prop_salt_merged_MAT_atlas_2 / noodle_cook (spine_01) | depth 14 mm | 1 | 51 |  |
| rat_prop | high | obj:brush | rat:scorer | brush / scorer (thighR) | depth 14 mm | 2 | 26-28 |  |
| rat_rat | high | rat:noodle_cook | rat:plater | noodle_cook / plater (ear_01R/head) | depth 14 mm | 1 | 0 |  |
| rat_prop | high | prop:prop_scallion_dishes | rat:blancher | prop_scallion_dishes_merged_MAT_atlas_2 / blancher (thighR) | depth 14 mm | 2 | 32,566 |  |
| held_vs_holder | high | obj:pot | rat:porter_a | prop_pot_merged_MAT_atlas_2 / porter_a (spine_01) | depth 14 mm | 1 | 352 |  |
| needle:prop_prop | high | obj:bowl_1 | obj:egg_bowl | bowl_1 / egg_bowl | depth 4 mm | 31 | 270-330 |  |
| prop_prop | high | obj:tomato_2 | prop:prop_kettle | tom_scored_skin / prop_kettle_merged_MAT_atlas_2 | depth 9 mm | 17 | 94-126 |  |
| rat_rat | high | rat:scallion_cut | rat:taster | scallion_cut / taster (head/hips) | depth 14 mm | 2 | 506-508 |  |
| poke:held_vs_surface | high | obj:spider | prop:stand_blancher | dyn_spider_merged_MAT_atlas_2 / stand_blancher_body | depth 14 mm | 1 | 181 |  |
| rat_prop | high | obj:compost | rat:scorer | compost_bowl / scorer (spine_01) | depth 13 mm | 3 | 534,544-546 |  |
| rat_prop | high | obj:colander | rat:plater | colander_body / plater (neck) | depth 14 mm | 1 | 404 |  |
| rat_prop | high | obj:oil_dish | rat:plater | oil_dish / plater (forearmL) | depth 14 mm | 1 | 498 |  |
| needle:rat_prop | high | obj:carton | rat:porter_b | carton / porter_b (tail_05) | depth 12 mm | 7 | 272-284 |  |
| rat_prop | high | prop:stand_porters_group | rat:noodle_cook | stand_porter_b_merged_MAT_atlas_2 / noodle_cook (upper_armR) | depth 14 mm | 1 | 22 |  |
| held_vs_surface | high | obj:recipe_card | obj:tomato_1 | recipe_card / tom_scored_skin | depth 14 mm | 1 | 60 |  |
| rat_rat | high | rat:blancher | rat:peeler_2 | blancher / peeler_2 (head/shoulderL) | depth 14 mm | 1 | 540 |  |
| rat_prop | high | obj:tomato_2 | rat:scorer | tom_whole_skin / scorer (shinR) | depth 13 mm | 4 | 4,74,198,278 |  |
| prop_prop | high | obj:bowl_1 | prop:stand_porters_group | bowl_1 / stand_porter_a_merged_MAT_atlas_2 | depth 12 mm | 5 | 534-542 |  |
| rat_prop | high | prop:prop_scallion_dishes | rat:porter_a | prop_scallion_dishes_merged_MAT_atlas_2 / porter_a (shinL) | depth 14 mm | 1 | 374 |  |
| poke:rat_rat | high | rat:blancher | rat:chef | blancher / chef (tail_11/spine_02) | depth 14 mm | 1 | 52.5 |  |
| rat_rat | high | rat:cracker_1 | rat:porter_a | cracker_1 / porter_a (handR/spine_02) | depth 13 mm | 2 | 276,356 |  |
| rat_prop | high | prop:prop_board | rat:peeler_1 | prop_board_merged_MAT_atlas_2 / peeler_1 (thighR) | depth 14 mm | 1 | 526 |  |
| held_vs_surface | high | obj:knife | obj:tomato_2 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 13 mm | 1 | 276 |  |
| poke:rat_prop | high | kitchen | rat:plater | kitchen_counter / plater (finger_4_02R) | depth 11 mm | 7 | 51,167-168.5,173.4-174,180.4,182.5 |  |
| rat_prop | high | prop:stand_porters_group | rat:peeler_1 | stand_porter_a_merged_MAT_atlas_2 / peeler_1 (tail_01) | depth 12 mm | 4 | 534-540 |  |
| poke:rat_prop | high | prop:prop_garlic | rat:peeler_2 | prop_garlic_merged_FOOD_atlas_6 / peeler_2 (shinR) | depth 13 mm | 2 | 50.4-51 |  |
| rat_prop | high | obj:scallions | rat:scallion_wash | scal_whole_leaves / scallion_wash (spine_01) | depth 13 mm | 1 | 28 |  |
| rat_rat | high | rat:blancher | rat:peeler_1 | blancher / peeler_1 (ear_01L/thighL) | depth 13 mm | 1 | 208 |  |
| held_vs_surface | high | obj:knife | prop:prop_board | dyn_knife_merged_MAT_atlas_2 / prop_board_merged_MAT_atlas_2 | depth 13 mm | 3 | 24-26,258 |  |
| needle:rat_prop | high | obj:plate_egg | rat:blancher | plate_egg / blancher (spine_02) | depth 13 mm | 2 | 306,310 |  |
| rat_prop | high | prop:prop_crock | rat:chopper | prop_crock_merged_MAT_atlas_2 / chopper (thighR) | depth 12 mm | 3 | 276-280 |  |
| rat_prop | high | obj:egg_1 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 13 mm | 2 | 42,52 |  |
| poke:held_vs_surface | high | obj:ice_bath | obj:tomato_2 | prop_ice_bath_merged_MAT_atlas_2 / tom_blanched_skin | depth 13 mm | 2 | 167,174 |  |
| rat_prop | high | obj:noodles | rat:cracker_1 | dyn_noodles_cooked_merged_FOOD_atlas_18 / cracker_1 (tail_01) | depth 10 mm | 11 | 412-420,424-434 |  |
| rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (ear_01L) | depth 10 mm | 10 | 32-34,48-52,70-72,268-272 |  |
| rat_sunk | high | rat:porter_a | obj:wok |  / wok_sauce_saucy | depth 13 mm | 1 | 304 |  |
| rat_prop | high | obj:oil_dish | rat:scallion_cut | oil_dish / scallion_cut (forearmR) | depth 13 mm | 1 | 346 |  |
| rat_rat | high | rat:blancher | rat:porter_b | blancher / porter_b (hips/upper_armL) | depth 13 mm | 1 | 566 |  |
| rat_prop | high | obj:wok | rat:taster | prop_wok_merged_MAT_atlas_2 / taster (hips) | depth 13 mm | 1 | 356 |  |
| rat_prop | high | obj:carton | rat:blancher | carton / blancher (thighR) | depth 13 mm | 1 | 44 |  |
| rat_prop | high | prop:prop_scallion_dishes | rat:porter_b | prop_scallion_dishes_merged_MAT_atlas_2 / porter_b (tail_01) | depth 12 mm | 2 | 260,280 |  |
| held_vs_surface | high | obj:ice_bath | obj:tomato_2 | prop_ice_bath_merged_MAT_atlas_2 / tom_blanched_skin | depth 12 mm | 2 | 170,174 |  |
| held_vs_surface | high | obj:knife | obj:tomato_1 | dyn_knife_merged_MAT_atlas_2 / tom_quartered_0_2 | depth 12 mm | 2 | 284-286 |  |
| rat_prop | high | obj:compost | rat:noodle_cook | compost_bowl / noodle_cook (spine_01) | depth 12 mm | 2 | 534-536 |  |
| needle:rat_prop | high | kitchen | rat:seasoner | kitchen_cabinets / seasoner (forearmR) | depth 10 mm | 8 | 272-286 |  |
| rat_prop | high | obj:bowl_3 | rat:chopper | bowl_3 / chopper (thighL) | depth 13 mm | 1 | 530 |  |
| rat_rat | high | rat:plater | rat:porter_a | plater / porter_a (tail_03/thighR) | depth 12 mm | 3 | 398,444-446 |  |
| poke:held_vs_surface | high | obj:plating_spider | obj:spider | spider_basket / spider_basket | depth 13 mm | 1 | 175.5 |  |
| prop_prop | high | obj:pot | obj:sponge | prop_pot_merged_MAT_atlas_2 / dyn_sponge_merged_MAT_atlas_2 | depth 8 mm | 13 | 0-24 |  |
| rat_prop | high | obj:compost | rat:chopper | compost_bowl / chopper (chest) | depth 11 mm | 4 | 272,290,532,552 |  |
| held_vs_surface | high | obj:tomato_1 | prop:stand_reader | tom_scored_skin / stand_reader_merged_MAT_atlas_2 | depth 12 mm | 1 | 60 |  |
| rat_sunk | high | rat:chopper | obj:sugar_jar |  / sugar_contents | depth 12 mm | 1 | 88 |  |
| rat_prop | high | obj:spider | rat:porter_b | dyn_spider_merged_MAT_atlas_2 / porter_b (head) | depth 12 mm | 1 | 344 |  |
| rat_prop | high | obj:egg_bowl | rat:plater | egg_bowl / plater (neck) | depth 12 mm | 2 | 498,506 |  |
| rat_prop | high | prop:prop_bowls | rat:plater | prop_bowls_merged_MAT_atlas_2 / plater (head) | depth 12 mm | 1 | 452 |  |
| poke:rat_prop | high | obj:wok | rat:blancher | prop_wok_merged_MAT_atlas_2 / blancher (head) | depth 12 mm | 1 | 53.5 |  |
| held_vs_holder | high | obj:compost | rat:porter_a | compost_bowl / porter_a (head) | depth 11 mm | 3 | 544-548 |  |
| rat_prop | high | obj:pot | rat:cracker_2 | prop_pot_merged_MAT_atlas_2 / cracker_2 (spine_01) | depth 12 mm | 1 | 374 |  |
| prop_prop | high | obj:knife | obj:tomato_3 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 11 mm | 3 | 262-266 |  |
| rat_prop | high | obj:tasting_spoon | rat:chopper | tasting_spoon / chopper (upper_armL) | depth 12 mm | 1 | 300 |  |
| poke:held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 6 mm | 19 | 155.4-156,161.4-163.5,173.4-176.5,180.4-… |  |
| held_vs_surface | high | obj:dish_whites | obj:tasting_spoon | dish_whites / tasting_spoon | depth 12 mm | 1 | 362 |  |
| rat_prop | high | prop:prop_garlic | rat:blancher | prop_garlic_merged_FOOD_atlas_6 / blancher (shinR) | depth 12 mm | 1 | 562 |  |
| held_vs_holder | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (head) | depth 11 mm | 2 | 24-26 |  |
| rat_prop | high | obj:egg_2 | rat:cracker_2 | egg_whole / cracker_2 (spine_01) | depth 12 mm | 1 | 68 |  |
| held_vs_surface | high | kitchen | obj:pot | kitchen_counter / prop_pot_merged_MAT_atlas_2 | depth 11 mm | 1 | 352 |  |
| held_vs_holder | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (head) | depth 11 mm | 2 | 54-56 |  |
| rat_prop | high | obj:skins_2 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 11 mm | 2 | 226-228 |  |
| rat_prop | high | obj:bowl_2 | rat:taster | bowl_2 / taster (upper_armL) | depth 11 mm | 2 | 508-510 |  |
| rat_prop | high | misc:letterboard | rat:scorer | ? / scorer (tail_10) | depth 10 mm | 5 | 32-34,268-272 |  |
| rat_prop | high | obj:tomato_1 | rat:cracker_1 | tom_scored_skin / cracker_1 (thighR) | depth 11 mm | 1 | 56 |  |
| rat_prop | high | obj:tomato_1 | rat:porter_a | tom_whole_calyx / porter_a (head) | depth 11 mm | 1 | 304 |  |
| rat_prop | high | obj:ice_bath | rat:scorer | prop_ice_bath_merged_MAT_atlas_2 / scorer (chest) | depth 11 mm | 1 | 86 |  |
| poke:rat_prop | high | kitchen | rat:taster | kitchen_counter / taster (forearmL) | depth 10 mm | 5 | 174,195-197 |  |
| held_vs_surface | high | obj:recipe_card | obj:tomato_2 | recipe_card / tom_scored_skin | depth 11 mm | 1 | 82 |  |
| rat_prop | high | obj:noodles | rat:scallion_wash | dyn_noodles_cooked_merged_FOOD_atlas_13 / scallion_wash (upper_armL) | depth 11 mm | 1 | 388 |  |
| rat_prop | high | prop:prop_mug | rat:blancher | prop_mug_merged_MAT_atlas_2 / blancher (shoulderL) | depth 11 mm | 1 | 558 |  |
| rat_prop | high | prop:prop_kettle | rat:noodle_cook | prop_kettle_merged_MAT_atlas_2 / noodle_cook (tail_08) | depth 11 mm | 1 | 2 |  |
| held_vs_surface | high | obj:noodles | prop:stand_noodle_cook | noodles / stand_noodle_cook_body | depth 11 mm | 1 | 308 |  |
| rat_prop | high | obj:egg_4 | rat:porter_b | egg_whole / porter_b (tail_07) | depth 11 mm | 1 | 370 |  |
| rat_prop | high | prop:prop_dish_rack | rat:porter_a | prop_dish_rack_merged_MAT_atlas_2 / porter_a (spine_01) | depth 10 mm | 3 | 252-254,274 |  |
| held_vs_holder | high | obj:noodles | rat:noodle_cook | noodles / noodle_cook (head) | depth 10 mm | 2 | 308-310 |  |
| rat_prop | high | obj:wok_eggs | rat:taster | scrambled_egg / taster (head) | depth 11 mm | 1 | 362 |  |
| held_vs_surface | high | obj:tomato_3 | prop:stand_reader | tom_blanched_skin / stand_reader_merged_MAT_atlas_2 | depth 11 mm | 1 | 210 |  |
| rat_prop | high | obj:egg_4 | rat:cracker_1 | egg_cracked / cracker_1 (forearmL) | depth 10 mm | 2 | 122-124 |  |
| rat_prop | high | obj:plate_egg | rat:chef | plate_egg / chef (hips) | depth 10 mm | 1 | 384 |  |
| rat_prop | high | obj:salt | rat:scorer | prop_salt_merged_FOOD_atlas_6 / scorer (hips) | depth 10 mm | 1 | 88 |  |
| prop_prop | high | obj:noodles | prop:prop_kettle | dyn_noodles_cooked_merged_FOOD_atlas_18 / prop_kettle_merged_MAT_atlas_2 | depth 10 mm | 1 | 352 |  |
| held_vs_surface | high | obj:compost | prop:prop_garlic | compost_bowl / prop_garlic_merged_FOOD_atlas_6 | depth 10 mm | 1 | 546 |  |
| prop_prop | high | obj:egg_4 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 8 mm | 9 | 0-16 |  |
| held_vs_surface | high | obj:ice_bath | obj:tomato_1 | prop_ice_bath_merged_MAT_atlas_2 / tom_blanched_skin | depth 10 mm | 1 | 132 |  |
| rat_prop | high | prop:prop_garlic | rat:peeler_1 | prop_garlic_merged_FOOD_atlas_6 / peeler_1 (footR) | depth 10 mm | 1 | 524 |  |
| rat_prop | high | prop:stand_porters_group | rat:scallion_wash | stand_porter_a_merged_MAT_atlas_2 / scallion_wash (head) | depth 10 mm | 1 | 552 |  |
| rat_rat | high | rat:plater | rat:scallion_wash | plater / scallion_wash (shoulderR/tail_03) | depth 10 mm | 1 | 434 |  |
| rat_prop | high | prop:stand_reader | rat:scallion_cut | stand_reader_merged_MAT_atlas_2 / scallion_cut (tail_02) | depth 10 mm | 1 | 464 |  |
| needle:rat_prop | high | misc:letterboard | rat:scorer | ? / scorer (tail_14) | depth 9 mm | 5 | 270,312-316,328 |  |
| prop_prop | high | obj:noodles | prop:prop_dish_rack | dyn_noodles_cooked_merged_FOOD_atlas_13 / prop_dish_rack_merged_MAT_atlas_2 | depth 9 mm | 3 | 380,384-386 |  |
| rat_rat | high | rat:peeler_2 | rat:scorer | peeler_2 / scorer (hips/tail_03) | depth 10 mm | 2 | 548-550 |  |
| held_vs_surface | high | obj:dish_whites | obj:wok_spoon | dish_whites / spoon | depth 10 mm | 1 | 408 |  |
| prop_prop | high | obj:egg_1 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 7 mm | 9 | 0-16 |  |
| held_vs_surface | high | kitchen | obj:salt | kitchen_cabinets / prop_salt_merged_MAT_atlas_2 | depth 10 mm | 1 | 154 |  |
| rat_prop | high | obj:egg_bowl | rat:cracker_1 | egg_bowl / cracker_1 (head) | depth 9 mm | 3 | 44,98,320 |  |
| held_vs_holder | high | obj:noodles | rat:porter_a | noodles / porter_a (ear_01L) | depth 9 mm | 3 | 300-304 |  |
| rat_rat | high | rat:peeler_1 | rat:scorer | peeler_1 / scorer (thighR/tail_05) | depth 9 mm | 2 | 50,226 |  |
| rat_prop | high | obj:chopsticks | rat:plater | dyn_chopsticks_b / plater (head) | depth 10 mm | 1 | 464 |  |
| held_vs_surface | high | obj:pot | obj:sponge | prop_pot_merged_MAT_atlas_2 / dyn_sponge_merged_MAT_atlas_2 | depth 9 mm | 3 | 386-390 |  |
| rat_prop | high | prop:stand_reader | rat:cracker_1 | stand_reader_merged_MAT_atlas_2 / cracker_1 (head) | depth 9 mm | 1 | 64 |  |
| rat_prop | high | obj:wok | rat:noodle_cook | prop_wok_merged_MAT_atlas_2 / noodle_cook (head) | depth 9 mm | 1 | 504 |  |
| poke:rat_rat | high | rat:cracker_2 | rat:peeler_2 | cracker_2 / peeler_2 (tail_10/shinR) | depth 9 mm | 1 | 52.5 |  |
| prop_prop | high | obj:carton | prop:prop_egg_carton | carton / prop_egg_carton_merged_FOOD_atlas_2 | depth 7 mm | 9 | 0-16 |  |
| rat_prop | high | prop:stand_porters_group | rat:scallion_cut | stand_porter_a_merged_MAT_atlas_2 / scallion_cut (toeL) | depth 9 mm | 1 | 26 |  |
| rat_prop | high | obj:ice_bath | rat:peeler_2 | prop_ice_bath_merged_MAT_atlas_2 / peeler_2 (thighL) | depth 9 mm | 1 | 64 |  |
| rat_rat | high | rat:cracker_2 | rat:peeler_1 | cracker_2 / peeler_1 (thighR/head) | depth 9 mm | 1 | 122 |  |
| held_vs_surface | high | obj:bowl_2 | prop:prop_dish_rack | bowl_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 9 mm | 1 | 274 |  |
| poke:rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter / cracker_2 (forearmL) | depth 9 mm | 2 | 156,158.5 |  |
| prop_prop | high | obj:egg_1 | obj:ladle | egg_whole / dyn_ladle_merged_MAT_atlas_2 | depth 9 mm | 1 | 18 |  |
| rat_prop | high | obj:skins_3 | rat:scorer | dyn_tomato_skin_merged_FOOD_atlas_25 / scorer (spine_02) | depth 9 mm | 1 | 544 |  |
| rat_prop | high | obj:oil_dish | rat:porter_a | oil_dish / porter_a (thighR) | depth 9 mm | 1 | 356 |  |
| rat_prop | high | obj:skins_2 | rat:noodle_cook | dyn_tomato_skin_merged_FOOD_atlas_25 / noodle_cook (head) | depth 9 mm | 1 | 536 |  |
| rat_prop | high | obj:wok | rat:plater | prop_wok_merged_MAT_atlas_2 / plater (upper_armR) | depth 9 mm | 2 | 462,484 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (thighR) | depth 9 mm | 1 | 157.5 |  |
| rat_prop | high | obj:sponge | rat:noodle_cook | dyn_sponge_merged_MAT_atlas_2 / noodle_cook (toeR) | depth 8 mm | 3 | 8,12-14 |  |
| held_vs_surface | high | kitchen | obj:bowl_3 | kitchen_cabinets / bowl_3 | depth 9 mm | 2 | 564,568 |  |
| rat_prop | high | prop:prop_crock | rat:noodle_cook | prop_crock_merged_MAT_atlas_2 / noodle_cook (shinL) | depth 9 mm | 1 | 36 |  |
| held_vs_surface | high | obj:spider | prop:stand_blancher | dyn_spider_merged_MAT_atlas_2 / stand_blancher_body | depth 9 mm | 1 | 140 |  |
| rat_prop | high | obj:skins_1 | rat:scorer | dyn_tomato_skin_merged_FOOD_atlas_24 / scorer (spine_01) | depth 9 mm | 1 | 544 |  |
| poke:rat_prop | high | obj:brush | rat:peeler_2 | brush / peeler_2 (thighR) | depth 9 mm | 1 | 166.4 |  |
| prop_prop | high | obj:bowl_1 | obj:plating_spider | bowl_1 / dyn_spider_merged_MAT_atlas_2 | depth 5 mm | 13 | 0-24 |  |
| rat_prop | high | prop:stand_chef | rat:noodle_cook | stand_chef_merged_MAT_atlas_2 / noodle_cook (chest) | depth 9 mm | 1 | 538 |  |
| rat_prop | high | prop:prop_oil | rat:blancher | prop_oil_merged_MAT_atlas_2 / blancher (head) | depth 8 mm | 3 | 84-86,204 |  |
| prop_prop | high | obj:knife | obj:tomato_2 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 6 mm | 8 | 272-274,288-298 |  |
| rat_prop | high | misc:posters | rat:noodle_cook | ? / noodle_cook (ear_01L) | depth 8 mm | 3 | 44-48 |  |
| rat_prop | high | prop:prop_oil | rat:scorer | prop_oil_merged_MAT_atlas_2 / scorer (hips) | depth 9 mm | 1 | 110 |  |
| rat_prop | high | obj:sponge | rat:plater | dyn_sponge_merged_MAT_atlas_2 / plater (shinR) | depth 9 mm | 1 | 434 |  |
| rat_prop | high | obj:skins_2 | rat:scorer | dyn_tomato_skin_merged_FOOD_atlas_24 / scorer (spine_01) | depth 9 mm | 1 | 544 |  |
| rat_prop | high | obj:spider | rat:peeler_1 | dyn_spider_merged_MAT_atlas_2 / peeler_1 (thighR) | depth 8 mm | 2 | 70-72 |  |
| prop_prop | high | obj:bowl_1 | obj:egg_bowl | bowl_1 / egg_bowl | depth 4 mm | 14 | 270-296 |  |
| held_vs_surface | high | obj:carton | obj:ladle | carton / dyn_ladle_merged_MAT_atlas_2 | depth 9 mm | 1 | 18 |  |
| rat_prop | high | misc:posters | rat:porter_b | ? / porter_b (ear_01R) | depth 8 mm | 2 | 358-360 |  |
| rat_prop | high | obj:egg_bowl | rat:seasoner | egg_bowl / seasoner (head) | depth 8 mm | 2 | 148,158 |  |
| poke:rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (footR) | depth 6 mm | 8 | 51,174,180.4-183.5,196.4,198.5 |  |
| rat_prop | high | obj:egg_2 | rat:noodle_cook | egg_whole / noodle_cook (head) | depth 8 mm | 1 | 536 |  |
| held_vs_holder | high | obj:scallions | rat:porter_b | scal_whole_leaves / porter_b (head) | depth 8 mm | 3 | 18-22 |  |
| rat_prop | high | prop:stand_porters_group | rat:plater | stand_porter_a_merged_MAT_atlas_2 / plater (thighR) | depth 8 mm | 1 | 444 |  |
| rat_prop | high | obj:skins_3 | rat:noodle_cook | dyn_tomato_skin_merged_FOOD_atlas_25 / noodle_cook (head) | depth 8 mm | 1 | 536 |  |
| needle:rat_rat | high | rat:peeler_2 | rat:porter_b | peeler_2 / porter_b (upper_armL/footL) | depth 8 mm | 1 | 288 |  |
| rat_rat | high | rat:scallion_cut | rat:scorer | scallion_cut / scorer (thighR/hips) | depth 7 mm | 3 | 348,482-484 |  |
| held_vs_surface | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_scored_skin | depth 8 mm | 2 | 110-112 |  |
| rat_prop | high | obj:egg_4 | rat:porter_a | egg_whole / porter_a (finger_4_02L) | depth 8 mm | 1 | 22 |  |
| rat_rat | high | rat:noodle_cook | rat:scallion_wash | noodle_cook / scallion_wash (head/finger_4_02L) | depth 8 mm | 1 | 506 |  |
| rat_rat | high | rat:scorer | rat:seasoner | scorer / seasoner (shoulderL/tail_01) | depth 8 mm | 1 | 102 |  |
| held_vs_surface | high | kitchen | obj:dish_whites | kitchen_counter / dish_whites | depth 8 mm | 1 | 362 |  |
| rat_prop | high | obj:pot | rat:porter_a | prop_pot_merged_MAT_atlas_2 / porter_a (head) | depth 8 mm | 1 | 504 |  |
| held_vs_surface | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 6 mm | 6 | 28,378-380,386-390 |  |
| rat_prop | high | prop:prop_letterboard | rat:chopper | prop_letterboard_merged_MAT_atlas_2 / chopper (handR) | depth 7 mm | 3 | 48,268-270 |  |
| poke:rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (tail_01) | depth 5 mm | 8 | 53.5,157.5-158.5,164.5,167-168.5,180.4,1… |  |
| rat_prop | high | obj:skins_3 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 7 mm | 2 | 226-228 |  |
| rat_prop | high | obj:bowl_3 | rat:blancher | bowl_3 / blancher (head) | depth 8 mm | 1 | 558 |  |
| held_vs_surface | high | obj:compost | prop:prop_board | compost_bowl / prop_board_merged_MAT_atlas_2 | depth 7 mm | 2 | 526,530 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 7 mm | 2 | 226-228 |  |
| rat_prop | high | misc:posters | rat:plater | ? / plater (ear_01R) | depth 7 mm | 2 | 478-480 |  |
| poke:held_vs_holder | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (head) | depth 7 mm | 2 | 155.4-156 |  |
| held_vs_surface | high | obj:pot | obj:tomato_1 | prop_pot_merged_MAT_atlas_2 / tom_scored_skin | depth 7 mm | 1 | 38 |  |
| rat_prop | high | prop:prop_mug | rat:peeler_1 | prop_mug_merged_MAT_atlas_2 / peeler_1 (spine_02) | depth 7 mm | 1 | 74 |  |
| rat_prop | high | obj:egg_1 | rat:noodle_cook | egg_whole / noodle_cook (neck) | depth 7 mm | 1 | 536 |  |
| prop_prop | high | obj:egg_2 | obj:egg_bowl | egg_cracked / egg_bowl | depth 6 mm | 5 | 66-68,72-76 |  |
| held_vs_surface | high | kitchen | obj:bowl_1 | kitchen_cabinets / bowl_1 | depth 7 mm | 1 | 526 |  |
| prop_prop | high | obj:egg_3 | obj:egg_bowl | egg_cracked / egg_bowl | depth 6 mm | 5 | 92-94,98-102 |  |
| held_vs_surface | high | obj:carton | obj:skins_1 | carton / dyn_tomato_skin_merged_FOOD_atlas_24 | depth 7 mm | 1 | 150 |  |
| held_vs_surface | high | obj:egg_4 | obj:egg_bowl | egg_cracked / egg_bowl | depth 7 mm | 1 | 122 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:plater | stand_noodle_cook_body / plater (tail_08) | depth 7 mm | 1 | 452 |  |
| rat_rat | high | rat:cracker_1 | rat:plater | cracker_1 / plater (finger_4_02R/ear_01R) | depth 7 mm | 1 | 440 |  |
| poke:rat_prop | high | kitchen | rat:peeler_2 | kitchen_counter / peeler_2 (forearmL) | depth 7 mm | 1 | 169.5 |  |
| poke:rat_prop | high | obj:ice_bath | rat:peeler_1 | prop_ice_bath_merged_MAT_atlas_2 / peeler_1 (head) | depth 7 mm | 1 | 174 |  |
| prop_prop | high | obj:egg_1 | obj:egg_bowl | egg_cracked / egg_bowl | depth 6 mm | 3 | 42,48-50 |  |
| rat_prop | high | obj:scallions | rat:scallion_cut | scal_whole_band / scallion_cut (spine_02) | depth 7 mm | 1 | 40 |  |
| rat_rat | high | rat:blancher | rat:taster | blancher / taster (head/spine_02) | depth 7 mm | 1 | 50 |  |
| prop_prop | high | obj:egg_4 | obj:egg_bowl | egg_cracked / egg_bowl | depth 5 mm | 5 | 118-120,124-128 |  |
| rat_prop | high | obj:skins_1 | rat:noodle_cook | dyn_tomato_skin_merged_FOOD_atlas_24 / noodle_cook (head) | depth 6 mm | 1 | 536 |  |
| rat_prop | high | obj:bowl_2 | rat:cracker_1 | bowl_2 / cracker_1 (tail_14) | depth 6 mm | 2 | 4,10 |  |
| held_vs_surface | high | obj:ice_bath | obj:pot | prop_ice_bath_merged_ICE_cubes / prop_pot_merged_MAT_atlas_2 | depth 6 mm | 2 | 48-50 |  |
| rat_prop | high | obj:egg_3 | rat:porter_a | egg_whole / porter_a (finger_4_02R) | depth 6 mm | 1 | 22 |  |
| poke:held_vs_surface | high | obj:ice_bath | obj:pot | prop_ice_bath_merged_ICE_cubes / prop_pot_merged_MAT_atlas_2 | depth 6 mm | 2 | 50.4-51 |  |
| held_vs_surface | high | obj:pot | obj:tomato_3 | prop_pot_merged_MAT_atlas_2 / tom_whole_skin | depth 6 mm | 1 | 40 |  |
| rat_prop | high | prop:stand_blancher | rat:porter_a | stand_blancher_body / porter_a (tail_14) | depth 6 mm | 1 | 346 |  |
| held_vs_surface | high | kitchen | obj:plate_egg | kitchen_counter / plate_egg | depth 6 mm | 1 | 390 |  |
| held_vs_surface | high | obj:dish_greens | prop:prop_mug | dish_greens / prop_mug_merged_MAT_atlas_2 | depth 6 mm | 1 | 476 |  |
| rat_prop | high | obj:egg_3 | rat:blancher | egg_whole / blancher (thighR) | depth 6 mm | 1 | 44 |  |
| rat_prop | high | obj:towel | rat:porter_a | towel / porter_a (tail_01) | depth 6 mm | 1 | 254 |  |
| held_vs_holder | high | obj:plating_spider | rat:plater | dyn_spider_merged_MAT_atlas_2 / plater (head) | depth 5 mm | 3 | 430-434 |  |
| held_vs_surface | high | obj:bowl_2 | obj:dish_greens | bowl_2 / dish_greens | depth 6 mm | 1 | 474 |  |
| rat_prop | high | obj:wok_spoon | rat:porter_b | spoon / porter_b (upper_armL) | depth 6 mm | 2 | 296,324 |  |
| poke:prop_prop | high | obj:egg_1 | obj:egg_bowl | egg_whole / egg_bowl | depth 6 mm | 2 | 50.4-51 |  |
| held_vs_surface | high | obj:egg_3 | obj:egg_bowl | egg_cracked / egg_bowl | depth 6 mm | 1 | 96 |  |
| rat_prop | high | obj:dish_greens | rat:blancher | dish_greens / blancher (tail_05) | depth 6 mm | 1 | 32 |  |
| rat_prop | high | prop:stand_chef | rat:chef | stand_chef_merged_MAT_atlas_2 / chef (chest) | depth 6 mm | 1 | 390 |  |
| held_vs_surface | high | obj:egg_bowl | obj:plate_egg | egg_bowl / plate_egg | depth 5 mm | 3 | 308-310,318 |  |
| rat_prop | high | obj:scallion_knife | rat:scallion_cut | dyn_knife_merged_MAT_atlas_2 / scallion_cut (handL) | depth 5 mm | 2 | 50-52 |  |
| rat_prop | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (shoulderL) | depth 5 mm | 2 | 58-60 |  |
| held_vs_surface | high | obj:egg_bowl | prop:stand_chef | egg_bowl / stand_chef_merged_MAT_atlas_2 | depth 5 mm | 3 | 304,310,318 |  |
| prop_prop | high | obj:plating_spider | prop:prop_kettle | dyn_spider_merged_MAT_atlas_2 / prop_kettle_merged_MAT_atlas_2 | depth 5 mm | 2 | 54-56 |  |
| prop_prop | high | obj:skins_2 | obj:skins_3 | dyn_tomato_skin_merged_FOOD_atlas_24 / dyn_tomato_skin_merged_FOOD_atlas_24 | depth 5 mm | 2 | 226-228 |  |
| rat_prop | high | obj:dish_greens | rat:porter_b | dish_greens / porter_b (shinL) | depth 5 mm | 2 | 258,278 |  |
| rat_rat | high | rat:chopper | rat:cracker_2 | chopper / cracker_2 (shinR/head) | depth 6 mm | 1 | 130 |  |
| rat_prop | high | obj:egg_3 | rat:noodle_cook | egg_whole / noodle_cook (head) | depth 6 mm | 1 | 536 |  |
| rat_prop | high | prop:prop_scallion_board | rat:peeler_1 | scallion_board / peeler_1 (footL) | depth 5 mm | 1 | 530 |  |
| rat_prop | high | obj:wok_spoon | rat:porter_a | spoon / porter_a (shinL) | depth 5 mm | 1 | 544 |  |
| poke:rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (head) | depth 5 mm | 1 | 51 |  |
| rat_prop | high | obj:dish_whites | rat:porter_b | dish_whites / porter_b (thighL) | depth 5 mm | 1 | 278 |  |
| held_vs_surface | high | kitchen | obj:knife | kitchen_counter / dyn_knife_merged_MAT_atlas_2 | depth 5 mm | 2 | 256-258 |  |
| held_vs_surface | high | obj:noodles | obj:plating_spider | dyn_noodles_cooked_merged_FOOD_atlas_13 / dyn_spider_merged_MAT_atlas_2 | depth 5 mm | 2 | 326,330 |  |
| rat_prop | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (footR) | depth 5 mm | 1 | 222 |  |
| rat_prop | high | obj:bowl_1 | rat:chopper | bowl_1 / chopper (tail_08) | depth 5 mm | 1 | 506 |  |
| needle:rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (head) | depth 5 mm | 1 | 270 |  |
| poke:rat_prop | high | prop:stand_blancher | rat:blancher | stand_blancher_lid / blancher (neck) | depth 5 mm | 1 | 180.4 |  |
| held_vs_surface | high | obj:plating_spider | obj:spider | dyn_spider_merged_MAT_atlas_2 / dyn_spider_merged_MAT_atlas_2 | depth 5 mm | 2 | 116,144 |  |
| prop_prop | high | obj:noodles | obj:plating_spider | dyn_noodles_cooked_merged_FOOD_atlas_13 / dyn_spider_merged_MAT_atlas_2 | depth 5 mm | 1 | 312 |  |
| rat_rat | high | rat:plater | rat:scorer | plater / scorer (head/thighR) | depth 5 mm | 1 | 442 |  |
| rat_prop | high | obj:brush | rat:blancher | brush / blancher (tail_03) | depth 5 mm | 1 | 564 |  |
| poke:held_vs_surface | high | kitchen | obj:pot | kitchen_cabinets / prop_pot_merged_MAT_atlas_2 | depth 5 mm | 2 | 50.4-51 |  |
| poke:prop_prop | high | kitchen | obj:tomato_2 | kitchen_cabinets / tom_blanched_skin | depth 5 mm | 1 | 158.5 |  |
| rat_prop | high | prop:prop_scallion_dishes | rat:scallion_wash | prop_scallion_dishes_merged_MAT_atlas_2 / scallion_wash (footR) | depth 4 mm | 3 | 60,64-66 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:chopper | tom_scored_skin / chopper (tail_11) | depth 5 mm | 2 | 50.4,53.5 |  |
| rat_prop | high | misc:letterboard | rat:noodle_cook | ? / noodle_cook (thighL) | depth 5 mm | 1 | 42 |  |
| rat_prop | high | obj:tomato_2 | rat:porter_a | tom_whole_skin / porter_a (finger_2_01R) | depth 5 mm | 1 | 304 |  |
| needle:rat_prop | high | prop:prop_kettle | rat:blancher | prop_kettle_merged_MAT_atlas_2 / blancher (tail_14) | depth 5 mm | 1 | 270 |  |
| rat_prop | high | obj:egg_3 | rat:porter_b | egg_whole / porter_b (tail_07) | depth 5 mm | 1 | 370 |  |
| rat_prop | high | obj:recipe_card | rat:blancher | recipe_card / blancher (chest) | depth 5 mm | 1 | 20 |  |
| prop_prop | high | obj:wok_eggs | prop:stand_chef | scrambled_egg / stand_chef_merged_MAT_atlas_2 | depth 5 mm | 1 | 346 |  |
| prop_prop | high | obj:plating_spider | prop:prop_fruit_bowl | dyn_spider_merged_MAT_atlas_2 / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 5 mm | 1 | 32 |  |
| rat_prop | high | obj:carton | rat:peeler_2 | carton / peeler_2 (finger_4_02R) | depth 5 mm | 1 | 188 |  |
| rat_rat | high | rat:blancher | rat:noodle_cook | blancher / noodle_cook (spine_01/finger_4_02L) | depth 5 mm | 1 | 64 |  |
| poke:held_vs_surface | high | obj:spider | obj:tomato_3 | dyn_spider_merged_MAT_atlas_2 / tom_scored_skin | depth 5 mm | 1 | 156 |  |
| rat_prop | high | obj:compost | rat:porter_b | compost_bowl / porter_b (tail_10) | depth 4 mm | 1 | 370 |  |
| held_vs_surface | high | obj:colander | prop:stand_porters_group | prop_colander_merged_MAT_atlas_2 / stand_porter_a_merged_MAT_atlas_2 | depth 4 mm | 1 | 444 |  |
| held_vs_surface | high | kitchen | obj:scallion_knife | kitchen_counter / dyn_knife_merged_MAT_atlas_2 | depth 4 mm | 1 | 60 |  |
| rat_prop | high | misc:letterboard | rat:porter_b | ? / porter_b (thighR) | depth 4 mm | 1 | 366 |  |
| held_vs_surface | high | obj:pot | obj:tomato_2 | prop_pot_merged_MAT_atlas_2 / tom_scored_skin | depth 4 mm | 1 | 40 |  |
| held_vs_holder | high | obj:bowl_3 | rat:porter_b | bowl_3 / porter_b (forearmR) | depth 4 mm | 1 | 294 |  |
| rat_prop | high | prop:stand_porters_group | rat:porter_a | stand_porter_a_merged_MAT_atlas_2 / porter_a (footL) | depth 4 mm | 1 | 392 |  |
| held_vs_surface | high | obj:tasting_spoon | obj:tomato_2 | tasting_spoon / tom_scored_skin | depth 4 mm | 1 | 86 |  |
| rat_prop | high | obj:pot | rat:plater | prop_pot_merged_MAT_atlas_2 / plater (toeL) | depth 4 mm | 1 | 434 |  |
| rat_rat | high | rat:peeler_1 | rat:taster | peeler_1 / taster (shinR/head) | depth 4 mm | 1 | 518 |  |
| poke:rat_prop | high | prop:prop_board | rat:cracker_2 | prop_board_merged_MAT_atlas_2 / cracker_2 (tail_13) | depth 4 mm | 1 | 155.4 |  |
| rat_prop | high | obj:wok_eggs | rat:porter_a | scrambled_egg / porter_a (spine_01) | depth 4 mm | 1 | 356 |  |
| rat_prop | high | obj:knife | rat:porter_a | dyn_knife_merged_MAT_atlas_2 / porter_a (upper_armL) | depth 4 mm | 1 | 552 |  |
| no_support | high | rat:porter_a |  |  |  | 4 | 2-4,256,262 |  |
| no_support | high | rat:blancher |  |  |  | 2 | 112,150 |  |
| rat_stacked | high | rat:taster | rat:cracker_1 |  | dist 0.0309 m | 2 | 318-320 |  |
| no_support | high | rat:porter_b |  |  |  | 1 | 4 |  |
| no_support | high | rat:peeler_1 |  |  |  | 1 | 66 |  |
| no_support | high | rat:plater |  |  |  | 1 | 500 |  |
| no_support | high | rat:scallion_wash |  |  |  | 1 | 528 |  |
| static_prop_prop | high | kitchen | prop:prop_shelf_dressing | kitchen_cabinets / prop_shelf_dressing_merged_FOOD_atlas_ds_8 | depth 18 mm | 3 | 0 |  |
| static_prop_prop | high | kitchen | prop:prop_basil | kitchen_wall / prop_basil_merged_FOOD_atlas_ds_8 | depth 12 mm | 2 | 0 |  |
| static_prop_prop | high | kitchen | prop:prop_rainwear | kitchen_wall / prop_rainwear_merged_MAT_atlas_2 | depth 12 mm | 1 | 0 |  |
| prop_prop | verify | kitchen | obj:egg_1 | compost_bin_lid / egg_whole | depth 13 mm | 31 | 538-598 |  |
| prop_prop | verify | kitchen | obj:egg_2 | compost_bin_lid / egg_whole | depth 13 mm | 31 | 538-598 |  |
| prop_prop | verify | kitchen | obj:egg_3 | compost_bin_lid / egg_whole | depth 13 mm | 31 | 538-598 |  |
| prop_prop | verify | kitchen | obj:egg_4 | compost_bin_lid / egg_whole | depth 13 mm | 31 | 538-598 |  |
| rat_overlap | high | rat:blancher | rat:chopper |  | dist 0.0307 m | 1 | 40 |  |
| rat_overlap | high | rat:taster | rat:chopper |  | dist 0.0327 m | 1 | 106 |  |
| rat_overlap | high | rat:scorer | rat:chopper |  | dist 0.0097 m | 1 | 118 |  |
| rat_overlap | high | rat:cracker_1 | rat:scallion_cut |  | dist 0.0371 m | 1 | 340 |  |
| rat_overlap | high | rat:cracker_1 | rat:porter_a |  | dist 0.0215 m | 1 | 356 |  |
| rat_overlap | high | rat:cracker_2 | rat:noodle_cook |  | dist 0.0185 m | 1 | 506 |  |
| poke:audit_stale_skin | high | rat:cracker_1 |  |  | dist 1.4223 m | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| poke:audit_stale_skin | high | rat:scallion_wash |  |  | dist 1.6023 m | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| poke:audit_stale_skin | high | rat:scallion_cut |  |  | dist 1.2772 m | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| poke:audit_stale_skin | high | rat:porter_b |  |  | dist 0.0439 m | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| needle:audit_stale_skin | high | rat:cracker_1 |  |  | dist 1.4223 m | 31 | 270-330 |  |
| needle:audit_stale_skin | high | rat:scallion_wash |  |  | dist 1.5721 m | 31 | 270-330 |  |
| needle:audit_stale_skin | high | rat:scallion_cut |  |  | dist 1.2772 m | 31 | 270-330 |  |
| zfight_hint | high | kitchen | prop:prop_cookbooks | kitchen_room / prop_cookbooks_merged_MAT_atlas_2 |  | 1 | undefined |  |

## Allowlisted
- prop_prop obj:tomato_2 / obj:tomato_3: director: tomato wedges (and egg) overlapping inside the wok (contents of one vessel, 2026-12-14) (149)
- prop_prop obj:egg_2 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (154)
- prop_prop obj:egg_1 / obj:egg_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (217)
- prop_prop obj:egg_2 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (204)
- prop_prop obj:egg_2 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (154)
- prop_prop obj:tomato_1 / obj:tomato_2: director: tomato wedges (and egg) overlapping inside the wok (contents of one vessel, 2026-12-14) (149)
- prop_prop obj:tomato_1 / obj:tomato_3: director: tomato wedges (and egg) overlapping inside the wok (contents of one vessel, 2026-12-14) (149)
- rat_prop obj:bowl_1 / rat:chef: animation contract: authored station pose (QA allowlist by schedule segment): head over its bowl while eating (3)
- rat_prop obj:bowl_1 / rat:cracker_2: animation contract: authored station pose (QA allowlist by schedule segment): head over its bowl while eating (1)
- rat_prop obj:bowl_1 / rat:noodle_cook: animation contract: authored station pose (QA allowlist by schedule segment): head over its bowl while eating (1)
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
- prop_prop obj:egg_1 / obj:egg_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (230)
- prop_prop obj:egg_2 / obj:egg_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (217)
- prop_prop obj:egg_3 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (204)
- needle:prop_prop obj:egg_3 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_3 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (154)
- needle:prop_prop obj:egg_1 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- needle:prop_prop obj:egg_2 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- rat_prop obj:pot / rat:noodle_cook: animation contract: authored station pose (QA allowlist by schedule segment): stirring/draining the pot (12)
- prop_prop obj:egg_4 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (154)
- needle:prop_prop obj:egg_1 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_1 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (204)
- prop_prop obj:skins_1 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (185)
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
- needle:prop_prop obj:egg_1 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- needle:prop_prop obj:egg_4 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- poke:prop_prop obj:egg_1 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (30)
- needle:prop_prop obj:skins_1 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- needle:prop_prop obj:egg_4 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- held_vs_holder obj:wok_spoon / rat:taster: animation contract: authored station pose (QA allowlist by schedule segment): the two-rat wok crew on the crate (2)
- rat_prop obj:bowl_2 / rat:plater: animation contract: authored station pose (QA allowlist by schedule segment): plater scooping/ladling into the bowls (1)
- rat_prop obj:bowl_1 / rat:plater: animation contract: authored station pose (QA allowlist by schedule segment): plater scooping/ladling into the bowls (1)
- rat_prop obj:bowl_2 / rat:noodle_cook: animation contract: authored station pose (QA allowlist by schedule segment): head over its bowl while eating (1)
- held_vs_holder obj:plating_spider / rat:plater: animation contract: authored station pose (QA allowlist by schedule segment): plater scooping/ladling into the bowls (1)
