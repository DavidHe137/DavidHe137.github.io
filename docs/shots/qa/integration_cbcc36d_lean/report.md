# QA audit: integration_cbcc36d_lean

- commit: `cbcc36d HEAD`, quality=low, every 2 s over 0-600 s, cams default,counter; runtime 722 s
- **FAIL**: 741 open issue groups (obj_float 2, prop_prop 62, rat_prop 302, flicker 1, poke:obj_float 1, poke:prop_prop 16, needle:obj_float 1, needle:prop_prop 9, needle:rat_prop 11, poke:rat_prop 41, held_vs_surface 78, rat_rat 66, rat_float 10, rat_sunk 20, held_vs_holder 52, poke:rat_sunk 4, poke:held_vs_surface 15, needle:rat_sunk 3, poke:held_vs_holder 6, poke:rat_rat 5, needle:rat_rat 6, obj_no_support 4, no_support 8, rat_stacked 1, static_prop_prop 3, rat_overlap 6, poke:audit_stale_skin 4, needle:audit_stale_skin 3, zfight_hint 1); 46 allowlisted
- director warnings: 0; page errors: 0
- scenarios (§25f): needle drop at t=270, 65 samples through the break (issues tagged scenario); pokes cracker_2x1@161 platerx1@155 scallion_washx1@166 porter_bx1@50 porter_ax1@173 scorerx1@180 cracker_1x4@193
- budget (§25a, default quality = low, 1280x800, default cam): **7.47 MB** transferred (uncompressed local server; limit 5), **259** draw calls (150), **54** programs (30), **388830** triangles (300k) → FAIL: transfer 7.47 MB > 5; draw calls 259 > 150; programs 54 > 30; triangles 388830 > 300k
  - load: [load] ms since kitchen start {"kitchen":203,"environment":272,"sky+rain+reflection":628,"posters":889,"props":1074,"lean":1098,"compileRoom":1154,"firstRoomFrame":2941,"rats":11276,"fx":11296,"dance":11365,"compileCast":11434,"firstFrames":36550}
  - biggest: rat_anims.glb 1.45, props_lean.glb 1.31, kitchen_lean.glb 1.25, rat_dances.glb 0.69, three.core.js 0.21, rat.glb 0.17, near.webp 0.14, director.js 0.14
- contact sheets: [default 0-152](sheet_default_01.jpg) · [default 160-312](sheet_default_02.jpg) · [default 320-472](sheet_default_03.jpg) · [default 480-592](sheet_default_04.jpg) · [counter 0-152](sheet_counter_01.jpg) · [counter 160-312](sheet_counter_02.jpg) · [counter 320-472](sheet_counter_03.jpg) · [counter 480-592](sheet_counter_04.jpg)

## Visible episodes (what a viewer sees at the default/counter camera): 832 (plus 599 hidden ones ≥ 1 cm, 1872 episodes in all)

An episode is one continuous run of one issue. Score = visible depth (mm) × √(visible seconds). Crop = that camera at the worst visible sample (magenta ring on the seam).

| # | kind | a | b | t | visible s / total s | depth | cams | where (bone) | crop |
|---|---|---|---|---|---|---|---|---|---|
| 1 | needle:rat_prop | obj:bowl_1 | rat:porter_a | 290-330 | 14 / 42 | 50 mm | default | bowl_1 / porter_a (tail_01) | [crop](episodes/01_needle-rat_prop_obj-bowl_1_rat-porter_a_t302.jpg) |
| 2 | rat_prop | obj:plating_spider | rat:plater | 494-522 | 30 / 30 | 26 mm | default,counter | spider_basket / plater (hips) | [crop](episodes/02_rat_prop_obj-plating_spider_rat-plater_t522.jpg) |
| 3 | rat_float | rat:plater | kitchen | 492-492 | 2 / 2 | 89 mm | default |  / kitchen_counter | [crop](episodes/03_rat_float_rat-plater_kitchen_t492.jpg) |
| 4 | needle:rat_prop | obj:oil_dish | rat:blancher | 304-328 | 22 / 26 | 26 mm | default | oil_dish / blancher (head) | [crop](episodes/04_needle-rat_prop_obj-oil_dish_rat-blancher_t328.jpg) |
| 5 | rat_prop | misc:letterboard | rat:chopper | 118-250 | 134 / 134 | 10 mm | default,counter | ? / chopper (footR) | [crop](episodes/05_rat_prop_misc-letterboard_rat-chopper_t220.jpg) |
| 6 | rat_prop | obj:bowl_2 | rat:taster | 492-496 | 6 / 6 | 45 mm | default | bowl_2 / taster (ear_01L) | [crop](episodes/06_rat_prop_obj-bowl_2_rat-taster_t496.jpg) |
| 7 | rat_rat | rat:scallion_cut | rat:seasoner | 540-552 | 14 / 14 | 28 mm | default,counter | scallion_cut / seasoner (thighL/hips) | [crop](episodes/07_rat_rat_rat-scallion_cut_rat-seasoner_t540.jpg) |
| 8 | rat_prop | obj:pot | rat:noodle_cook | 310-340 | 24 / 32 | 21 mm | default | prop_pot_merged_MAT_atlas_2 / noodle_cook (spine_02) | [crop](episodes/08_rat_prop_obj-pot_rat-noodle_cook_t326.jpg) |
| 9 | rat_prop | prop:prop_kettle | rat:blancher | 124-130 | 4 / 8 | 50 mm | default | prop_kettle_merged_MAT_atlas_2 / blancher (thighL) | [crop](episodes/09_rat_prop_prop-prop_kettle_rat-blancher_t128.jpg) |
| 10 | rat_rat | rat:scallion_cut | rat:taster | 408-432 | 22 / 26 | 20 mm | default | scallion_cut / taster (thighR/hips) | [crop](episodes/10_rat_rat_rat-scallion_cut_rat-taster_t414.jpg) |
| 11 | rat_prop | obj:plating_spider | rat:cracker_1 | 492-522 | 30 / 32 | 17 mm | default | dyn_spider_merged_MAT_atlas_2 / cracker_1 (spine_01) | [crop](episodes/11_rat_prop_obj-plating_spider_rat-cracker_1_t514.jpg) |
| 12 | rat_float | rat:peeler_1 | kitchen | 72-72 | 2 / 2 | 65 mm | default |  / kitchen_cabinets | [crop](episodes/12_rat_float_rat-peeler_1_kitchen_t72.jpg) |
| 13 | rat_prop | obj:bowl_1 | rat:chef | 502-506 | 4 / 6 | 46 mm | default | bowl_1 / chef (thighL) | [crop](episodes/13_rat_prop_obj-bowl_1_rat-chef_t502.jpg) |
| 14 | rat_prop | obj:carton | rat:cracker_1 | 412-490 | 68 / 80 | 10 mm | default,counter | carton / cracker_1 (thighR) | [crop](episodes/14_rat_prop_obj-carton_rat-cracker_1_t488.jpg) |
| 15 | rat_float | rat:noodle_cook | obj:egg_bowl | 492-492 | 2 / 2 | 59 mm | default |  / egg_bowl | [crop](episodes/15_rat_float_rat-noodle_cook_obj-egg_bowl_t492.jpg) |
| 16 | rat_sunk | rat:scorer | misc:letterboard | 290-290 | 2 / 2 | 57 mm | counter |  | [crop](episodes/16_rat_sunk_rat-scorer_misc-letterboard_t290.jpg) |
| 17 | rat_prop | prop:prop_serving_plate | rat:chef | 392-406 | 16 / 16 | 20 mm | default | prop_serving_plate_merged_MAT_atlas_2 / chef (hips) | [crop](episodes/17_rat_prop_prop-prop_serving_plate_rat-chef_t400.jpg) |
| 18 | rat_rat | rat:cracker_1 | rat:taster | 400-410 | 12 / 12 | 21 mm | default | cracker_1 / taster (hips/upper_armR) | [crop](episodes/18_rat_rat_rat-cracker_1_rat-taster_t410.jpg) |
| 19 | rat_prop | kitchen | rat:noodle_cook | 248-308 | 22 / 62 | 15 mm | default | kitchen_cabinets / noodle_cook (shinR) | [crop](episodes/19_rat_prop_kitchen_rat-noodle_cook_t304.jpg) |
| 20 | held_vs_surface | kitchen | obj:bowl_1 | 512-512 | 2 / 2 | 49 mm | default | kitchen_counter / bowl_1 | [crop](episodes/20_held_vs_surface_kitchen_obj-bowl_1_t512.jpg) |
| 21 | rat_prop | obj:bowl_1 | rat:scallion_cut | 442-444 | 4 / 4 | 35 mm | default | bowl_1 / scallion_cut (shinL) |  |
| 22 | rat_rat | rat:cracker_1 | rat:scallion_cut | 400-408 | 8 / 10 | 24 mm | default | cracker_1 / scallion_cut (hips/ear_01R) |  |
| 23 | poke:rat_prop | misc:letterboard | rat:chopper | 155.4-183.5 | 40 / 30.1 | 10 mm | default,counter | ? / chopper (footR) |  |
| 24 | held_vs_surface | kitchen | obj:knife | 254-258 | 4 / 6 | 31 mm | default | kitchen_counter / dyn_knife_merged_MAT_atlas_2 |  |
| 25 | needle:rat_prop | obj:oil_dish | rat:blancher | 288-292 | 6 / 6 | 25 mm | default | oil_dish / blancher (upper_armR) |  |
| 26 | rat_rat | rat:cracker_1 | rat:scallion_cut | 300-310 | 12 / 12 | 18 mm | default | cracker_1 / scallion_cut (tail_03/thighR) |  |
| 27 | rat_prop | obj:bowl_3 | rat:cracker_2 | 522-522 | 2 / 2 | 43 mm | default | bowl_3 / cracker_2 (ear_01L) |  |
| 28 | rat_prop | obj:bowl_2 | rat:seasoner | 492-492 | 2 / 2 | 40 mm | default | bowl_2 / seasoner (ear_01R) |  |
| 29 | rat_prop | prop:stand_chef | rat:taster | 404-408 | 6 / 6 | 23 mm | default | stand_chef_merged_MAT_atlas_2 / taster (hips) |  |
| 30 | rat_prop | obj:wok_spoon | rat:cracker_1 | 458-474 | 14 / 18 | 15 mm | default,counter | spoon / cracker_1 (head) |  |
| 31 | rat_prop | kitchen | rat:chopper | 48-56 | 10 / 10 | 17 mm | default,counter | kitchen_counter / chopper (head) |  |
| 32 | rat_prop | kitchen | rat:chopper | 62-70 | 10 / 10 | 17 mm | default,counter | kitchen_counter / chopper (ear_01L) |  |
| 33 | needle:rat_sunk | rat:porter_b | prop:prop_garlic | 288-288 | 2 / 2 | 38 mm | default |  / prop_garlic_merged_FOOD_atlas_6 |  |
| 34 | rat_prop | obj:carton | rat:cracker_2 | 494-522 | 24 / 30 | 11 mm | default | carton / cracker_2 (shinR) |  |
| 35 | needle:rat_prop | misc:letterboard | rat:chopper | 304-330 | 28 / 28 | 10 mm | default,counter | ? / chopper (tail_07) |  |
| 36 | rat_float | rat:blancher | kitchen | 54-54 | 2 / 2 | 37 mm | default |  / kitchen_cabinets |  |
| 37 | rat_sunk | rat:porter_b | kitchen | 520-520 | 2 / 2 | 37 mm | default |  / kitchen_counter |  |
| 38 | rat_prop | obj:wok_spoon | rat:peeler_2 | 152-158 | 6 / 8 | 21 mm | default,counter | spoon / peeler_2 (hips) |  |
| 39 | rat_prop | kitchen | rat:taster | 406-410 | 4 / 6 | 25 mm | default | kitchen_counter / taster (forearmR) |  |
| 40 | rat_prop | kitchen | rat:seasoner | 220-224 | 6 / 6 | 20 mm | default | kitchen_counter / seasoner (upper_armL) |  |

## All issue groups (by sample)

Depth = how far one mesh's vertices sit inside the other (BVH closest point + face normal); resting contacts are < 4 mm. `t` is cycle time (open `/kitchen.html?t=<t>`).

`conf=verify`: one side is a merged dressing/room mesh (not a closed solid), so check the close-up before acting.

| kind | conf | a | b | meshes (bone) | worst | samples | t ranges | shot |
|---|---|---|---|---|---|---|---|---|
| obj_float | high | obj:salt |  |  | gap 44 mm | 292 | 0-136,154-598 |  |
| prop_prop | high | obj:bowl_1 | prop:prop_dish_rack | bowl_1 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 159 | 0-252,536-598 |  |
| prop_prop | high | obj:bowl_2 | prop:prop_dish_rack | bowl_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 46 mm | 174 | 0-272,526-598 |  |
| prop_prop | high | obj:bowl_3 | prop:prop_dish_rack | bowl_3 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 153 | 0-272,568-598 |  |
| rat_prop | high | kitchen | rat:porter_a | kitchen_counter / porter_a (thighL) | depth 35 mm | 71 | 2,6-12,24-26,30-32,38,58-60,64-66,72-74,… |  |
| rat_prop | high | prop:prop_kettle | rat:blancher | prop_kettle_merged_MAT_atlas_2 / blancher (thighL) | depth 50 mm | 107 | 14-18,82,88,124-130,162-172,204-212,218-… |  |
| flicker |  | cam:default | live |  | 1 outliers | 1 | 300 |  |
| rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (ear_01L) | depth 32 mm | 131 | 6,12-18,56-58,62-90,96-98,114-126,132-13… |  |
| rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (head) | depth 32 mm | 117 | 10-12,16-18,24,44-50,54-62,66-70,76,82-8… |  |
| prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_blanched_skin | depth 32 mm | 153 | 166-170,202,302-598 |  |
| prop_prop | high | obj:bowl_1 | obj:towel | bowl_1 / towel | depth 32 mm | 159 | 0-252,536-598 |  |
| rat_prop | high | kitchen | rat:porter_b | kitchen_cabinets / porter_b (ear_01R) | depth 32 mm | 67 | 6-12,30,36,44,48-50,56,70-72,82-84,88,98… |  |
| rat_prop | high | kitchen | rat:peeler_1 | kitchen_cabinets / peeler_1 (ear_01L) | depth 32 mm | 49 | 18,58-64,76,86-88,94,102,124-128,134,142… |  |
| prop_prop | high | kitchen | obj:spider | kitchen_cabinets / spider_basket | depth 31 mm | 247 | 0-78,86-90,120,128,158,168-170,202-598 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:noodle_cook | stand_noodle_cook_body / noodle_cook (ear_01L) | depth 35 mm | 34 | 308,340,346,352-354,360-362,368,372-374,… |  |
| poke:obj_float | high | obj:salt |  |  | gap 44 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| poke:prop_prop | high | obj:bowl_1 | prop:prop_dish_rack | bowl_1 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| poke:prop_prop | high | obj:bowl_2 | prop:prop_dish_rack | bowl_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 34 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| poke:prop_prop | high | obj:bowl_3 | prop:prop_dish_rack | bowl_3 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (head) | depth 28 mm | 116 | 2-4,16-18,70-292 |  |
| rat_prop | high | kitchen | rat:chopper | kitchen_counter / chopper (forearmL) | depth 27 mm | 63 | 12,34,48-56,62-70,90,94,108,132,140,148-… |  |
| needle:obj_float | high | obj:salt |  |  | gap 44 mm | 31 | 270-330 |  |
| needle:prop_prop | high | obj:bowl_2 | prop:prop_dish_rack | bowl_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 34 mm | 31 | 270-330 |  |
| needle:prop_prop | high | obj:bowl_3 | prop:prop_dish_rack | bowl_3 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 31 | 270-330 |  |
| poke:prop_prop | high | obj:bowl_1 | obj:towel | bowl_1 / towel | depth 32 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| needle:prop_prop | high | kitchen | obj:spider | kitchen_cabinets / spider_basket | depth 31 mm | 31 | 270-330 |  |
| rat_prop | high | kitchen | rat:scallion_wash | kitchen_counter / scallion_wash (spine_02) | depth 27 mm | 42 | 4,12,26,70,100,116-118,144,158-160,168-1… |  |
| needle:rat_prop | high | obj:bowl_1 | rat:porter_a | bowl_1 / porter_a (tail_01) | depth 50 mm | 21 | 290-330 |  |
| poke:rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (ear_01L) | depth 32 mm | 23 | 53.5,155.4-158.5,161.4-162,164.5-166.4,1… |  |
| rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (hips) | depth 23 mm | 81 | 22,26-30,34-42,46-48,54,58-62,68-72,76-8… |  |
| rat_prop | high | kitchen | rat:peeler_2 | kitchen_counter / peeler_2 (forearmL) | depth 26 mm | 40 | 16-18,70-72,94,100-102,140,144,184,188,2… |  |
| rat_prop | high | prop:stand_chef | rat:chopper | stand_chef_merged_MAT_atlas_2 / chopper (spine_01) | depth 22 mm | 85 | 300-302,306-310,314-342,346-398,404-408,… |  |
| obj_float | high | obj:scallions |  |  | gap 46 mm | 15 | 0-14,26-38 |  |
| held_vs_surface | high | kitchen | obj:plating_spider | kitchen_counter / spider_basket | depth 41 mm | 13 | 314-320,326-334,406,414,422,534 |  |
| rat_prop | high | kitchen | rat:seasoner | kitchen_counter / seasoner (finger_1_02R) | depth 20 mm | 78 | 2,10-12,18,24-28,36,46,52,60-62,76,96,13… |  |
| held_vs_surface | high | kitchen | obj:spider | kitchen_cabinets / dyn_spider_merged_MAT_atlas_2 | depth 32 mm | 16 | 84,94-96,114,126,130-136,152,156,166,176… |  |
| rat_prop | high | kitchen | rat:plater | kitchen_counter / plater (upper_armL) | depth 21 mm | 49 | 18,24-28,34-36,48-50,70,78,118,132-134,1… |  |
| rat_rat | high | rat:porter_a | rat:porter_b | porter_a / porter_b (hips/head) | depth 30 mm | 21 | 2-12,272,340,542,548,556-558,566,574-576… |  |
| rat_float | high | rat:porter_b | kitchen |  / kitchen_cabinets | gap 478 mm | 8 | 6-14,18,248,354 |  |
| prop_prop | high | obj:tomato_1 | prop:prop_kettle | tom_scored_skin / prop_kettle_merged_MAT_atlas_2 | depth 50 mm | 8 | 72-84,120 |  |
| rat_prop | high | obj:bowl_3 | rat:porter_a | bowl_3 / porter_a (head) | depth 42 mm | 8 | 272,276-280,290,364,526,562 |  |
| poke:rat_prop | high | prop:prop_kettle | rat:blancher | prop_kettle_merged_MAT_atlas_2 / blancher (spine_02) | depth 50 mm | 8 | 161.4-169.5 |  |
| rat_sunk | high | rat:blancher | kitchen |  / kitchen_cabinets | depth 53 mm | 7 | 82,90,96,118,134,194,202 |  |
| rat_prop | high | prop:prop_kettle | rat:chopper | prop_kettle_merged_MAT_atlas_2 / chopper (shinL) | depth 50 mm | 7 | 88-92,110-116 |  |
| rat_float | high | rat:porter_a | kitchen |  / kitchen_room | gap 260 mm | 6 | 8-12,20,380,536 |  |
| rat_float | high | rat:scallion_wash | kitchen |  / kitchen_counter | gap 374 mm | 6 | 30-38,56 |  |
| held_vs_holder | high | obj:bowl_2 | rat:porter_b | bowl_2 / porter_b (upper_armR) | depth 37 mm | 6 | 276-278,516-522 |  |
| rat_rat | high | rat:cracker_1 | rat:scallion_cut | cracker_1 / scallion_cut (hips/head) | depth 28 mm | 21 | 300-310,326,340,356,362,366-368,374,380,… |  |
| rat_prop | high | obj:bowl_1 | rat:noodle_cook | bowl_1 / noodle_cook (hips) | depth 45 mm | 5 | 6,14-18,510 |  |
| rat_prop | high | prop:prop_kettle | rat:peeler_1 | prop_kettle_merged_MAT_atlas_2 / peeler_1 (thighL) | depth 36 mm | 5 | 72,124,128,202,206 |  |
| rat_prop | high | obj:bowl_3 | rat:scallion_cut | bowl_3 / scallion_cut (shoulderR) | depth 47 mm | 5 | 468-470,476,492,554 |  |
| poke:rat_sunk | high | rat:blancher | obj:pot |  / prop_pot_merged_MAT_atlas_2 | depth 46 mm | 5 | 175.5,193.4-196 |  |
| rat_prop | high | kitchen | rat:scallion_cut | kitchen_counter / scallion_cut (thighR) | depth 28 mm | 22 | 36-38,50-52,298-300,308,332,350,374,378-… |  |
| rat_float | high | rat:blancher | kitchen |  / kitchen_cabinets | gap 37 mm | 4 | 4,54,122,132 |  |
| held_vs_surface | high | obj:pot | prop:prop_kettle | prop_pot_merged_MAT_atlas_2 / prop_kettle_merged_MAT_atlas_2 | depth 50 mm | 4 | 54-56,350-352 |  |
| rat_sunk | high | rat:blancher | obj:pot |  / prop_pot_merged_MAT_atlas_2 | depth 46 mm | 4 | 116,154,176,196 |  |
| rat_prop | high | obj:bowl_1 | rat:cracker_1 | bowl_1 / cracker_1 (tail_14) | depth 38 mm | 4 | 256,296-298,532 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:porter_a | stand_noodle_cook_body / porter_a (hips) | depth 36 mm | 4 | 342-348 |  |
| rat_prop | high | obj:bowl_1 | rat:scallion_cut | bowl_1 / scallion_cut (shinL) | depth 35 mm | 4 | 354,442-444,452 |  |
| rat_prop | high | obj:bowl_1 | rat:plater | bowl_1 / plater (ear_01L) | depth 33 mm | 5 | 412-418,426 |  |
| rat_prop | high | obj:bowl_1 | rat:chef | bowl_1 / chef (neck) | depth 50 mm | 4 | 494,502-506 |  |
| poke:held_vs_surface | high | kitchen | obj:spider | kitchen_cabinets / dyn_spider_merged_MAT_atlas_2 | depth 32 mm | 8 | 158.5,164.5-166.4,176.5,194-197 |  |
| rat_prop | high | prop:prop_kettle | rat:peeler_2 | prop_kettle_merged_MAT_atlas_2 / peeler_2 (spine_01) | depth 50 mm | 3 | 68-72 |  |
| held_vs_surface | high | obj:bowl_1 | prop:prop_dish_rack | bowl_1 / prop_dish_rack_merged_MAT_atlas_2 | depth 48 mm | 3 | 254,532-534 |  |
| rat_prop | high | obj:bowl_3 | rat:porter_b | bowl_3 / porter_b (spine_01) | depth 35 mm | 3 | 272,276,562 |  |
| rat_prop | high | obj:bowl_2 | rat:peeler_1 | bowl_2 / peeler_1 (finger_1_02L) | depth 46 mm | 3 | 280,504,508 |  |
| rat_prop | high | obj:bowl_1 | rat:porter_a | bowl_1 / porter_a (upper_armL) | depth 50 mm | 3 | 290,302,360 |  |
| rat_prop | high | obj:bowl_2 | rat:taster | bowl_2 / taster (ear_01L) | depth 45 mm | 3 | 492-496 |  |
| rat_prop | high | obj:bowl_3 | rat:cracker_2 | bowl_3 / cracker_2 (ear_01L) | depth 43 mm | 3 | 494-496,522 |  |
| rat_sunk | high | rat:chopper | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 38 mm | 2 | 2,528 |  |
| rat_sunk | high | rat:cracker_2 | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 38 mm | 2 | 26,132 |  |
| held_vs_surface | high | obj:bowl_3 | obj:pot | bowl_3 / prop_pot_merged_MAT_atlas_2 | depth 38 mm | 2 | 26-28 |  |
| rat_float | high | rat:peeler_1 | kitchen |  / kitchen_cabinets | gap 65 mm | 2 | 56,72 |  |
| held_vs_surface | high | kitchen | obj:tomato_3 | kitchen_counter / tom_peeled_flesh | depth 40 mm | 2 | 108,240 |  |
| held_vs_surface | high | obj:tomato_3 | prop:prop_kettle | tom_scored_skin / prop_kettle_merged_MAT_atlas_2 | depth 35 mm | 2 | 110,206 |  |
| held_vs_surface | high | kitchen | obj:bowl_1 | kitchen_counter / bowl_1 | depth 49 mm | 2 | 256,512 |  |
| rat_prop | high | obj:bowl_1 | rat:peeler_1 | bowl_1 / peeler_1 (upper_armL) | depth 48 mm | 2 | 260,520 |  |
| rat_prop | high | obj:bowl_1 | rat:scallion_wash | bowl_1 / scallion_wash (shinR) | depth 50 mm | 2 | 536-538 |  |
| poke:held_vs_surface | high | obj:pot | prop:prop_kettle | prop_pot_merged_MAT_atlas_2 / prop_kettle_merged_MAT_atlas_2 | depth 50 mm | 2 | 52.5-53.5 |  |
| poke:rat_sunk | high | rat:blancher | kitchen |  / kitchen_cabinets | depth 34 mm | 2 | 194,197 |  |
| rat_prop | high | kitchen | rat:taster | kitchen_counter / taster (forearmR) | depth 25 mm | 27 | 16-18,24-26,32-34,40,86-88,106,144-146,1… |  |
| rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter / cracker_2 (upper_armL) | depth 18 mm | 46 | 8-10,72,100,128,134-136,148-150,156-158,… |  |
| poke:prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_scored_skin | depth 32 mm | 6 | 166.4-169.5,194.4,198.5 |  |
| rat_sunk | high | rat:scorer | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 38 mm | 1 | 6 |  |
| rat_prop | high | obj:bowl_2 | rat:noodle_cook | bowl_2 / noodle_cook (tail_13) | depth 36 mm | 1 | 6 |  |
| rat_prop | high | obj:bowl_3 | rat:noodle_cook | bowl_3 / noodle_cook (tail_11) | depth 39 mm | 1 | 6 |  |
| rat_float | high | rat:noodle_cook | kitchen |  / kitchen_counter | gap 48 mm | 1 | 28 |  |
| rat_sunk | high | rat:chopper | obj:tomato_3 |  / tom_scored_skin | depth 50 mm | 1 | 46 |  |
| held_vs_surface | high | obj:tomato_1 | prop:prop_kettle | tom_scored_skin / prop_kettle_merged_MAT_atlas_2 | depth 39 mm | 1 | 70 |  |
| rat_sunk | high | rat:peeler_2 | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 38 mm | 1 | 162 |  |
| rat_sunk | high | rat:porter_b | prop:prop_dish_rack |  / prop_dish_rack_merged_MAT_atlas_2 | depth 48 mm | 1 | 272 |  |
| rat_prop | high | obj:bowl_2 | rat:porter_a | bowl_2 / porter_a (head) | depth 47 mm | 1 | 272 |  |
| rat_prop | high | obj:bowl_2 | rat:porter_b | bowl_2 / porter_b (forearmR) | depth 39 mm | 1 | 272 |  |
| rat_prop | high | obj:bowl_3 | rat:peeler_1 | bowl_3 / peeler_1 (ear_01L) | depth 50 mm | 1 | 280 |  |
| rat_prop | high | obj:bowl_2 | rat:peeler_2 | bowl_2 / peeler_2 (spine_01) | depth 39 mm | 1 | 282 |  |
| rat_sunk | high | rat:scorer | misc:letterboard |  | depth 57 mm | 1 | 290 |  |
| rat_prop | high | prop:prop_kettle | rat:porter_a | prop_kettle_merged_MAT_atlas_2 / porter_a (spine_01) | depth 50 mm | 1 | 352 |  |
| rat_float | high | rat:porter_b | obj:compost |  / compost_contents | gap 47 mm | 1 | 368 |  |
| prop_prop | high | kitchen | obj:noodle_clump_2 | kitchen_counter / dyn_noodles_cooked_merged_FOOD_atlas_18 | depth 49 mm | 1 | 414 |  |
| prop_prop | high | kitchen | obj:noodle_clump_3 | kitchen_counter / dyn_noodles_cooked_merged_FOOD_atlas_18 | depth 49 mm | 1 | 422 |  |
| rat_float | high | rat:noodle_cook | obj:egg_bowl |  / egg_bowl | gap 59 mm | 1 | 492 |  |
| rat_float | high | rat:plater | kitchen |  / kitchen_counter | gap 89 mm | 1 | 492 |  |
| rat_prop | high | obj:bowl_2 | rat:seasoner | bowl_2 / seasoner (ear_01R) | depth 40 mm | 1 | 492 |  |
| rat_prop | high | obj:bowl_1 | rat:cracker_2 | bowl_1 / cracker_2 (finger_4_02L) | depth 37 mm | 1 | 508 |  |
| held_vs_surface | high | obj:bowl_1 | obj:bowl_3 | bowl_1 / bowl_3 | depth 50 mm | 1 | 508 |  |
| rat_sunk | high | rat:porter_b | kitchen |  / kitchen_counter | depth 37 mm | 1 | 520 |  |
| needle:rat_sunk | high | rat:porter_a | obj:carton |  | depth 35 mm | 1 | 288 |  |
| needle:rat_sunk | high | rat:porter_b | prop:prop_garlic |  / prop_garlic_merged_FOOD_atlas_6 | depth 38 mm | 1 | 288 |  |
| poke:rat_sunk | high | rat:peeler_2 | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 38 mm | 1 | 162 |  |
| poke:rat_sunk | high | rat:noodle_cook | obj:salt |  / prop_salt_merged_FOOD_atlas_6 | depth 51 mm | 1 | 51 |  |
| poke:prop_prop | high | kitchen | obj:spider | kitchen_cabinets / spider_basket | depth 31 mm | 9 | 50.4-53.5,157.5,167-169.5,198.5 |  |
| rat_sunk | high | rat:scallion_cut | obj:bowl_3 |  / fill | depth 33 mm | 1 | 470 |  |
| rat_prop | high | kitchen | rat:cracker_1 | kitchen_counter / cracker_1 (finger_1_02R) | depth 19 mm | 44 | 8-10,72,76,134,146-148,174-176,182,210,2… |  |
| rat_prop | high | prop:stand_blancher | rat:blancher | stand_blancher_body / blancher (toeL) | depth 31 mm | 6 | 98-100,112,136-138,178 |  |
| prop_prop | high | kitchen | obj:tomato_1 | kitchen_cabinets / tom_scored_skin | depth 32 mm | 4 | 86-90,120 |  |
| rat_prop | high | prop:prop_board | rat:chopper | prop_board_merged_MAT_atlas_2 / chopper (thighR) | depth 19 mm | 42 | 2-8,14-18,258-260,294-296,528,540-598 |  |
| prop_prop | high | kitchen | obj:tomato_2 | kitchen_cabinets / tom_scored_skin | depth 32 mm | 3 | 126-128,158 |  |
| rat_prop | high | obj:bowl_3 | rat:plater | bowl_3 / plater (thighL) | depth 32 mm | 1 | 402 |  |
| held_vs_surface | high | kitchen | obj:knife | kitchen_counter / dyn_knife_merged_MAT_atlas_2 | depth 31 mm | 3 | 254-258 |  |
| rat_prop | high | obj:oil_dish | rat:cracker_1 | oil_dish / cracker_1 (head) | depth 24 mm | 24 | 312-320,328-330,336-340,346-352,358-360,… |  |
| held_vs_surface | high | obj:bowl_1 | obj:egg_bowl | bowl_1 / egg_bowl | depth 32 mm | 1 | 298 |  |
| held_vs_surface | high | kitchen | obj:bowl_3 | kitchen_counter / bowl_3 | depth 32 mm | 1 | 560 |  |
| rat_rat | high | rat:chef | rat:taster | chef / taster (head/hips) | depth 31 mm | 4 | 300,342,382,496 |  |
| rat_prop | high | kitchen | rat:scorer | kitchen_counter / scorer (upper_armL) | depth 15 mm | 53 | 30,58-60,80-92,102-106,116,122-124,144-1… |  |
| rat_rat | high | rat:cracker_1 | rat:taster | cracker_1 / taster (spine_01/head) | depth 26 mm | 17 | 300-306,316-320,382,388,392-394,400-410 |  |
| rat_sunk | high | rat:porter_a | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 31 mm | 1 | 540 |  |
| rat_prop | high | obj:bowl_3 | rat:peeler_2 | bowl_3 / peeler_2 (handR) | depth 31 mm | 2 | 282,560 |  |
| rat_sunk | high | rat:peeler_2 | kitchen |  / kitchen_cabinets | depth 31 mm | 1 | 72 |  |
| needle:rat_prop | high | obj:oil_dish | rat:blancher | oil_dish / blancher (head) | depth 26 mm | 15 | 288-292,304-308,312-328 |  |
| rat_rat | high | rat:scallion_cut | rat:seasoner | scallion_cut / seasoner (thighL/hips) | depth 28 mm | 8 | 532,540-552 |  |
| rat_prop | high | obj:plating_spider | rat:plater | spider_basket / plater (hips) | depth 26 mm | 15 | 494-522 |  |
| rat_prop | high | prop:prop_jars | rat:porter_b | prop_jars_merged_FOOD_atlas / porter_b (hips) | depth 29 mm | 5 | 274,378-382,492 |  |
| held_vs_holder | high | obj:bowl_1 | rat:scallion_wash | bowl_1 / scallion_wash (finger_4_02L) | depth 29 mm | 4 | 510-516 |  |
| prop_prop | high | obj:towel | prop:prop_dish_rack | towel / prop_dish_rack_merged_MAT_atlas_2 | depth 13 mm | 300 | 0-598 |  |
| rat_prop | high | obj:bowl_2 | rat:scallion_cut | bowl_2 / scallion_cut (thighL) | depth 29 mm | 2 | 464-466 |  |
| rat_prop | high | prop:prop_jars | rat:noodle_cook | prop_jars_merged_FOOD_atlas / noodle_cook (tail_03) | depth 30 mm | 1 | 28 |  |
| held_vs_surface | high | kitchen | obj:wok_spoon | kitchen_counter / spoon | depth 28 mm | 5 | 400-406,412 |  |
| rat_prop | high | prop:stand_porters_group | rat:porter_a | stand_porter_a_merged_MAT_atlas_2 / porter_a (hips) | depth 28 mm | 4 | 254,430,452,492 |  |
| rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (head) | depth 12 mm | 91 | 0-6,16-20,32,40-46,50,58,66,74-76,82-84,… |  |
| rat_prop | high | obj:plating_spider | rat:cracker_1 | spider_basket / cracker_1 (tail_07) | depth 24 mm | 16 | 422,492-494,498-522 |  |
| prop_prop | high | obj:spider | prop:prop_kettle | spider_basket / prop_kettle_merged_MAT_atlas_2 | depth 28 mm | 2 | 120,158 |  |
| poke:prop_prop | high | obj:spider | prop:prop_kettle | spider_basket / prop_kettle_merged_MAT_atlas_2 | depth 28 mm | 2 | 157.5,198.5 |  |
| rat_sunk | high | rat:noodle_cook | prop:stand_porters_group |  / stand_porter_b_merged_MAT_atlas_2 | depth 28 mm | 1 | 22 |  |
| held_vs_holder | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (ear_01L) | depth 25 mm | 10 | 438-442,450-454,462-464,478-480 |  |
| held_vs_surface | high | obj:plating_spider | obj:pot | spider_basket / prop_pot_merged_MAT_atlas_2 | depth 25 mm | 10 | 316-324,328-336 |  |
| held_vs_surface | high | kitchen | obj:scallions | kitchen_counter / scal_whole_leaves | depth 27 mm | 2 | 20-22 |  |
| rat_prop | high | prop:stand_chef | rat:taster | stand_chef_merged_MAT_atlas_2 / taster (spine_01) | depth 24 mm | 11 | 298-304,308-310,318,362,404-408 |  |
| held_vs_surface | high | obj:tomato_2 | prop:prop_kettle | tom_scored_skin / prop_kettle_merged_MAT_atlas_2 | depth 27 mm | 2 | 88-90 |  |
| rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (head/hips) | depth 25 mm | 8 | 36,42,48,68,94,98,120,124 |  |
| rat_rat | high | rat:scallion_cut | rat:taster | scallion_cut / taster (head/hips) | depth 23 mm | 13 | 408-422,426-432,494 |  |
| rat_prop | high | obj:dish_whites | rat:cracker_1 | dish_whites / cracker_1 (hips) | depth 27 mm | 2 | 356,362 |  |
| rat_sunk | high | rat:blancher | prop:stand_porters_group |  / stand_porter_a_merged_MAT_atlas_2 | depth 27 mm | 1 | 24 |  |
| rat_prop | high | obj:spider | rat:blancher | spider_basket / blancher (tail_01) | depth 26 mm | 2 | 90,170 |  |
| poke:held_vs_holder | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 8 | 163.5-168.5,174-176.5 |  |
| rat_prop | high | prop:prop_dish_rack | rat:porter_b | prop_dish_rack_merged_MAT_atlas_2 / porter_b (hips) | depth 26 mm | 4 | 250-254,272 |  |
| rat_prop | high | obj:pot | rat:porter_b | prop_pot_merged_MAT_atlas_2 / porter_b (spine_01) | depth 26 mm | 4 | 340,344,390,394 |  |
| rat_sunk | high | rat:porter_b | obj:compost |  / compost_bowl | depth 27 mm | 1 | 528 |  |
| rat_prop | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (spine_02) | depth 21 mm | 18 | 8-10,310-340 |  |
| prop_prop | high | kitchen | obj:salt | kitchen_cabinets / prop_salt_merged_MAT_atlas_2 | depth 10 mm | 292 | 0-136,154-598 |  |
| rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (head) | depth 10 mm | 72 | 68-80,88-104,114-128,136-142,152-160,170… |  |
| rat_prop | high | obj:wok_spoon | rat:peeler_2 | spoon / peeler_2 (hips) | depth 24 mm | 8 | 152-154,158,188-190,196,230-232 |  |
| rat_rat | high | rat:peeler_1 | rat:porter_b | peeler_1 / porter_b (hips/thighR) | depth 21 mm | 16 | 22,510,540,546-548,552,556,562-564,574-5… |  |
| rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (upper_armR) | depth 10 mm | 85 | 32-34,48-56,62-72,118-250,266-272,292 |  |
| held_vs_holder | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (ear_01L) | depth 25 mm | 5 | 350-356,362 |  |
| rat_prop | high | obj:egg_bowl | rat:taster | egg_bowl / taster (spine_01) | depth 24 mm | 9 | 300-310,316,362,398 |  |
| rat_prop | high | obj:plating_spider | rat:scallion_cut | spider_basket / scallion_cut (upper_armL) | depth 26 mm | 2 | 354,442 |  |
| rat_rat | high | rat:cracker_1 | rat:seasoner | cracker_1 / seasoner (hips/ear_01L) | depth 24 mm | 7 | 60-62,114,158,388,394-396 |  |
| rat_prop | high | prop:prop_jars | rat:blancher | prop_jars_merged_FOOD_atlas / blancher (upper_armR) | depth 26 mm | 1 | 4 |  |
| rat_rat | high | rat:peeler_2 | rat:porter_b | peeler_2 / porter_b (tail_08/hips) | depth 25 mm | 4 | 262,270,282,496 |  |
| rat_prop | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 6 | 142-144,150-152,156-158 |  |
| rat_rat | high | rat:cracker_1 | rat:porter_b | cracker_1 / porter_b (ear_01L/spine_01) | depth 26 mm | 1 | 24 |  |
| held_vs_holder | high | obj:bowl_1 | rat:porter_a | bowl_1 / porter_a (finger_4_02R) | depth 25 mm | 4 | 256-262 |  |
| rat_prop | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (ear_01R) | depth 24 mm | 6 | 128,180-182,188,192-194 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 6 | 50.4-51,180.4-181,193.4-194 |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 5 | 126-130,138-140 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 5 | 164-168,174-176 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 5 | 206-210,216-218 |  |
| rat_rat | high | rat:cracker_2 | rat:scallion_wash | cracker_2 / scallion_wash (hips/thighR) | depth 26 mm | 1 | 508 |  |
| rat_rat | high | rat:blancher | rat:peeler_1 | blancher / peeler_1 (head/hips) | depth 25 mm | 2 | 202,568 |  |
| rat_rat | high | rat:cracker_1 | rat:porter_a | cracker_1 / porter_a (head/spine_01) | depth 25 mm | 2 | 254,356 |  |
| rat_rat | high | rat:cracker_1 | rat:peeler_1 | cracker_1 / peeler_1 (hips/thighR) | depth 25 mm | 4 | 52,294,532-534 |  |
| held_vs_holder | high | obj:oil_dish | rat:taster | oil_dish / taster (ear_01L) | depth 25 mm | 2 | 296-298 |  |
| prop_prop | high | obj:oil_dish | obj:wok_eggs | oil_dish / scrambled_egg | depth 20 mm | 17 | 348-380 |  |
| poke:held_vs_surface | high | obj:spider | prop:prop_kettle | dyn_spider_merged_MAT_atlas_2 / prop_kettle_merged_MAT_atlas_2 | depth 25 mm | 2 | 161.4-162 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:cracker_2 | tom_scored_skin / cracker_2 (hips) | depth 25 mm | 2 | 50.4-51 |  |
| rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (footR) | depth 9 mm | 59 | 12,62,172-174,182-184,192,206,214,224,23… |  |
| rat_rat | high | rat:chef | rat:cracker_1 | chef / cracker_1 (spine_01/ear_01L) | depth 25 mm | 3 | 386-388,494 |  |
| poke:held_vs_holder | high | obj:tomato_2 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 5 | 196-199.5 |  |
| held_vs_holder | high | obj:dish_whites | rat:taster | dish_whites / taster (ear_01L) | depth 25 mm | 1 | 360 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:blancher | stand_noodle_cook_body / blancher (hips) | depth 24 mm | 4 | 60-64,68 |  |
| prop_prop | high | obj:tomato_2 | obj:tomato_3 | tom_whole_skin / tom_whole_skin | depth 22 mm | 12 | 0-2,280-298 |  |
| rat_prop | high | obj:tomato_1 | rat:cracker_2 | tom_scored_skin / cracker_2 (hips) | depth 25 mm | 2 | 4,50 |  |
| held_vs_holder | high | obj:oil_dish | rat:chef | oil_dish / chef (ear_01L) | depth 25 mm | 2 | 300,306 |  |
| poke:held_vs_holder | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 4 | 158.5,161.4-163.5 |  |
| poke:prop_prop | high | obj:pot | obj:tomato_3 | prop_pot_merged_MAT_atlas_2 / tom_scored_skin | depth 23 mm | 6 | 174-175.5,193.4-196 |  |
| needle:prop_prop | high | obj:tomato_3 | prop:prop_board | tom_quartered_1_1 / prop_board_merged_MAT_atlas_2 | depth 15 mm | 31 | 270-330 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:peeler_1 | tom_peeled_flesh / peeler_1 (head) | depth 24 mm | 4 | 50.4,155.4-157.5 |  |
| prop_prop | high | obj:dish_greens | prop:prop_mug | dish_greens / prop_mug_merged_MAT_atlas_2 | depth 23 mm | 6 | 466-476 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:porter_b | prop_fruit_bowl_merged_MAT_atlas_2 / porter_b (hips) | depth 24 mm | 3 | 374-376,492 |  |
| held_vs_surface | high | obj:spider | prop:prop_kettle | dyn_spider_merged_MAT_atlas_2 / prop_kettle_merged_MAT_atlas_2 | depth 25 mm | 1 | 162 |  |
| rat_prop | high | obj:egg_bowl | rat:chef | egg_bowl / chef (spine_01) | depth 24 mm | 4 | 300,384-388 |  |
| poke:held_vs_surface | high | obj:ice_bath | obj:tomato_2 | prop_ice_bath_merged_ICE_cubes / tom_blanched_skin | depth 24 mm | 4 | 166.4-167,173.4-174 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 3 | 196-200 |  |
| prop_prop | high | obj:oil_dish | obj:plate_egg | oil_dish / plate_egg | depth 8 mm | 280 | 0-294,308-328,348-380,392-598 |  |
| rat_prop | high | obj:carton | rat:cracker_1 | carton / cracker_1 (thighR) | depth 10 mm | 44 | 82,296-298,324,412-490 |  |
| poke:rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (hips) | depth 16 mm | 26 | 50.4-51,53.5,155.4,157.5-158.5,161.4-162… |  |
| rat_sunk | high | rat:taster | prop:stand_chef |  / stand_chef_merged_MAT_atlas_2 | depth 25 mm | 1 | 310 |  |
| rat_rat | high | rat:cracker_2 | rat:scallion_cut | cracker_2 / scallion_cut (ear_01R/hips) | depth 25 mm | 1 | 438 |  |
| rat_prop | high | obj:bowl_2 | rat:cracker_1 | bowl_2 / cracker_1 (tail_13) | depth 24 mm | 3 | 4,10,276 |  |
| held_vs_holder | high | obj:tomato_2 | rat:chopper | tom_whole_skin / chopper (head) | depth 24 mm | 2 | 4-6 |  |
| held_vs_holder | high | obj:tomato_1 | rat:scorer | tom_whole_skin / scorer (head) | depth 24 mm | 2 | 6-8 |  |
| held_vs_holder | high | obj:tomato_3 | rat:scorer | tom_whole_skin / scorer (head) | depth 24 mm | 2 | 14-16 |  |
| held_vs_holder | high | obj:tomato_1 | rat:chopper | tom_whole_skin / chopper (finger_1_02L) | depth 24 mm | 2 | 298-300 |  |
| poke:prop_prop | high | obj:towel | prop:prop_dish_rack | towel / prop_dish_rack_merged_MAT_atlas_2 | depth 13 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| prop_prop | high | obj:tomato_2 | prop:prop_kettle | tom_blanched_skin / prop_kettle_merged_MAT_atlas_2 | depth 24 mm | 3 | 126,158,162 |  |
| poke:prop_prop | high | obj:tomato_2 | prop:prop_kettle | tom_blanched_skin / prop_kettle_merged_MAT_atlas_2 | depth 24 mm | 3 | 157.5,161.4-162 |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 2 | 160-162 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 2 | 238-240 |  |
| held_vs_surface | high | obj:bowl_1 | obj:plating_spider | bowl_1 / spider_basket | depth 24 mm | 2 | 408,414 |  |
| poke:held_vs_surface | high | obj:tomato_1 | obj:tomato_2 | tom_scored_skin / tom_scored_skin | depth 24 mm | 2 | 52.5-53.5 |  |
| rat_rat | high | rat:peeler_2 | rat:porter_a | peeler_2 / porter_a (head/spine_01) | depth 23 mm | 6 | 262,270,512,524,528-530 |  |
| rat_rat | high | rat:porter_a | rat:scallion_wash | porter_a / scallion_wash (spine_01/finger_4_02R) | depth 19 mm | 16 | 252,390-392,398-400,406-408,430-432,440,… |  |
| rat_rat | high | rat:peeler_1 | rat:scallion_cut | peeler_1 / scallion_cut (thighL/hips) | depth 24 mm | 1 | 504 |  |
| prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 300 | 0-598 |  |
| rat_prop | high | obj:tomato_3 | rat:chopper | tom_peeled_flesh / chopper (head) | depth 23 mm | 5 | 46,260-262,294,298 |  |
| prop_prop | high | kitchen | obj:egg_bowl | kitchen_cabinets / egg_bowl | depth 8 mm | 140 | 320-598 |  |
| rat_rat | high | rat:peeler_1 | rat:seasoner | peeler_1 / seasoner (hips/thighL) | depth 24 mm | 1 | 58 |  |
| rat_prop | high | obj:carton | rat:porter_b | carton / porter_b (footL) | depth 17 mm | 22 | 294-336 |  |
| prop_prop | high | obj:tomato_2 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 23 mm | 2 | 0-2 |  |
| poke:prop_prop | high | obj:tomato_3 | prop:prop_kettle | tom_blanched_skin / prop_kettle_merged_MAT_atlas_2 | depth 24 mm | 1 | 198.5 |  |
| rat_prop | high | prop:stand_chef | rat:plater | stand_chef_merged_MAT_atlas_2 / plater (hips) | depth 23 mm | 2 | 438,456 |  |
| prop_prop | high | obj:tomato_1 | obj:tomato_2 | tom_whole_skin / tom_whole_skin | depth 22 mm | 7 | 0-2,288-296 |  |
| held_vs_surface | high | obj:tomato_1 | obj:tomato_3 | tom_scored_skin / tom_scored_skin | depth 24 mm | 1 | 54 |  |
| rat_prop | high | prop:stand_porters_group | rat:blancher | stand_porter_a_merged_MAT_atlas_2 / blancher (hips) | depth 23 mm | 2 | 24-26 |  |
| held_vs_surface | high | obj:tomato_2 | prop:stand_reader | tom_blanched_skin / stand_reader_merged_MAT_atlas_2 | depth 23 mm | 2 | 80,168 |  |
| needle:prop_prop | high | obj:towel | prop:prop_dish_rack | towel / prop_dish_rack_merged_MAT_atlas_2 | depth 13 mm | 31 | 270-330 |  |
| held_vs_surface | high | kitchen | obj:egg_1 | kitchen_counter / egg_whole | depth 23 mm | 3 | 36-40 |  |
| rat_rat | high | rat:chopper | rat:taster | chopper / taster (thighR/hips) | depth 23 mm | 3 | 84,106,512 |  |
| held_vs_holder | high | obj:plate_egg | rat:cracker_1 | plate_egg / cracker_1 (spine_01) | depth 21 mm | 9 | 330-340,346,382,390 |  |
| rat_prop | high | obj:colander | rat:cracker_1 | colander_body / cracker_1 (spine_01) | depth 21 mm | 8 | 412-426 |  |
| held_vs_surface | high | kitchen | obj:tomato_2 | kitchen_counter / tom_blanched_skin | depth 23 mm | 3 | 88,168,178 |  |
| rat_prop | high | obj:egg_bowl | rat:blancher | egg_bowl / blancher (hips) | depth 23 mm | 1 | 48 |  |
| rat_rat | high | rat:blancher | rat:scorer | blancher / scorer (hips/shinR) | depth 22 mm | 4 | 86-90,558 |  |
| rat_prop | high | obj:colander | rat:scallion_wash | prop_colander_merged_MAT_atlas_2 / scallion_wash (spine_01) | depth 23 mm | 1 | 398 |  |
| rat_rat | high | rat:chef | rat:chopper | chef / chopper (hips/upper_armL) | depth 20 mm | 9 | 332,340,364-368,372,380,408,424 |  |
| prop_prop | high | obj:pot | obj:tomato_2 | prop_pot_merged_MAT_atlas_2 / tom_blanched_skin | depth 23 mm | 1 | 154 |  |
| held_vs_surface | high | kitchen | obj:bowl_2 | kitchen_counter / bowl_2 | depth 23 mm | 1 | 276 |  |
| rat_rat | high | rat:porter_b | rat:scorer | porter_b / scorer (hips/tail_03) | depth 23 mm | 1 | 510 |  |
| rat_rat | high | rat:chopper | rat:seasoner | chopper / seasoner (spine_01/forearmR) | depth 22 mm | 3 | 390-392,398 |  |
| needle:rat_prop | high | kitchen | rat:chopper | kitchen_counter / chopper (tail_05) | depth 17 mm | 18 | 270,288-292,304-330 |  |
| held_vs_surface | high | kitchen | obj:egg_4 | kitchen_counter / egg_whole | depth 22 mm | 3 | 110,114-116 |  |
| poke:rat_prop | high | obj:tomato_3 | rat:blancher | tom_scored_skin / blancher (ear_01R) | depth 22 mm | 3 | 156-158.5 |  |
| held_vs_surface | high | kitchen | obj:egg_2 | kitchen_counter / egg_whole | depth 22 mm | 2 | 62-64 |  |
| rat_prop | high | obj:tomato_1 | rat:peeler_2 | tom_peeling_skin / peeler_2 (head) | depth 22 mm | 2 | 144,148 |  |
| rat_prop | high | obj:egg_1 | rat:peeler_1 | egg_cracked / peeler_1 (spine_01) | depth 23 mm | 1 | 52 |  |
| rat_prop | high | obj:tomato_3 | rat:peeler_1 | tom_blanched_skin / peeler_1 (hips) | depth 22 mm | 2 | 202,220 |  |
| poke:rat_rat | high | rat:peeler_1 | rat:peeler_2 | peeler_1 / peeler_2 (spine_01/ear_01R) | depth 22 mm | 2 | 50.4,180.4 |  |
| rat_prop | high | prop:stand_porters_group | rat:cracker_1 | stand_porter_a_merged_MAT_atlas_2 / cracker_1 (ear_01L) | depth 16 mm | 20 | 136-138,146,190,210-214,250,258,530,534,… |  |
| rat_prop | high | prop:prop_dish_rack | rat:scallion_wash | prop_dish_rack_merged_MAT_atlas_2 / scallion_wash (hips) | depth 22 mm | 3 | 532-536 |  |
| held_vs_surface | high | kitchen | obj:egg_3 | kitchen_counter / egg_whole | depth 22 mm | 2 | 88-90 |  |
| held_vs_holder | high | obj:salt | rat:seasoner | prop_salt_merged_MAT_atlas_2 / seasoner (spine_02) | depth 22 mm | 3 | 138,150-152 |  |
| held_vs_holder | high | obj:colander | rat:plater | prop_colander_merged_MAT_atlas_2 / plater (spine_02) | depth 21 mm | 5 | 398-400,428-432 |  |
| rat_prop | high | obj:dish_whites | rat:porter_a | dish_whites / porter_a (shinR) | depth 22 mm | 1 | 356 |  |
| rat_prop | high | prop:prop_candle | rat:porter_b | candle_wax / porter_b (spine_01) | depth 22 mm | 1 | 362 |  |
| rat_prop | high | prop:prop_garlic | rat:porter_a | prop_garlic_merged_FOOD_atlas_6 / porter_a (thighR) | depth 21 mm | 3 | 368,534-536 |  |
| rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (hips) | depth 6 mm | 50 | 0,4,8,14,24,30,40,46-48,52,60-62,66,78,9… |  |
| rat_prop | high | prop:prop_serving_plate | rat:chef | prop_serving_plate_merged_MAT_atlas_2 / chef (hips) | depth 20 mm | 8 | 392-406 |  |
| rat_prop | high | obj:carton | rat:peeler_1 | carton / peeler_1 (hips) | depth 16 mm | 19 | 140-148,152-154,158,178,182-198,218 |  |
| rat_rat | high | rat:plater | rat:porter_a | plater / porter_a (tail_05/hips) | depth 21 mm | 5 | 396-398,432-434,496 |  |
| poke:rat_prop | high | obj:salt | rat:noodle_cook | prop_salt_merged_MAT_atlas_2 / noodle_cook (thighR) | depth 22 mm | 1 | 51 |  |
| rat_prop | high | obj:tomato_3 | rat:blancher | tom_scored_skin / blancher (ear_01L) | depth 20 mm | 6 | 122,130-132,156,160,206 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:blancher | prop_fruit_bowl_merged_FOOD_atlas_16 / blancher (footR) | depth 22 mm | 1 | 8 |  |
| rat_prop | high | obj:wok_spoon | rat:cracker_1 | spoon / cracker_1 (head) | depth 15 mm | 21 | 322,414-416,422-424,430,436,442-444,450-… |  |
| prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 119 | 0-24,384,390-598 |  |
| held_vs_holder | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 20 mm | 4 | 80-84,96 |  |
| rat_prop | high | obj:noodle_clump_3 | rat:cracker_1 | dyn_noodles_cooked_merged_FOOD_atlas_18 / cracker_1 (hips) | depth 21 mm | 1 | 422 |  |
| rat_prop | high | obj:dish_whites | rat:blancher | dish_whites / blancher (shinR) | depth 21 mm | 1 | 30 |  |
| held_vs_surface | high | obj:knife | obj:tomato_3 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 21 mm | 1 | 260 |  |
| rat_rat | high | rat:peeler_2 | rat:plater | peeler_2 / plater (spine_01/finger_1_02R) | depth 21 mm | 1 | 400 |  |
| rat_prop | high | obj:carton | rat:cracker_2 | carton / cracker_2 (tail_03) | depth 16 mm | 17 | 56,108,494-522 |  |
| poke:prop_prop | high | kitchen | obj:salt | kitchen_cabinets / prop_salt_merged_MAT_atlas_2 | depth 10 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| rat_rat | high | rat:blancher | rat:scallion_cut | blancher / scallion_cut (hips/tail_07) | depth 21 mm | 1 | 26 |  |
| rat_float | high | rat:porter_b | prop:prop_dish_rack |  / prop_dish_rack_merged_MAT_atlas_2 | gap 21 mm | 1 | 254 |  |
| poke:rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (upper_armL) | depth 10 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| rat_rat | high | rat:blancher | rat:porter_a | blancher / porter_a (spine_01/tail_01) | depth 20 mm | 3 | 46,510,568 |  |
| rat_rat | high | rat:blancher | rat:porter_b | blancher / porter_b (spine_01/head) | depth 21 mm | 1 | 562 |  |
| held_vs_surface | high | kitchen | obj:tomato_1 | kitchen_counter / tom_blanched_skin | depth 20 mm | 3 | 4,70,132 |  |
| held_vs_holder | high | obj:egg_1 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 20 mm | 3 | 30-32,46 |  |
| held_vs_holder | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 3 | 106-108,122 |  |
| rat_rat | high | rat:cracker_2 | rat:seasoner | cracker_2 / seasoner (ear_01R/spine_02) | depth 19 mm | 6 | 34-38,80,86-88 |  |
| rat_rat | high | rat:blancher | rat:chopper | blancher / chopper (spine_01/thighL) | depth 20 mm | 3 | 40,496,510 |  |
| rat_prop | high | obj:tasting_spoon | rat:cracker_1 | tasting_spoon / cracker_1 (footR) | depth 15 mm | 18 | 300,304-308,350,354-364,368-370,376-382,… |  |
| rat_prop | high | obj:carton | rat:scallion_wash | carton / scallion_wash (hips) | depth 20 mm | 2 | 504,508 |  |
| held_vs_holder | high | obj:egg_bowl | rat:cracker_1 | egg_bowl / cracker_1 (spine_01) | depth 19 mm | 7 | 298-308,318 |  |
| rat_prop | high | obj:dish_greens | rat:porter_a | dish_greens / porter_a (tail_01) | depth 21 mm | 1 | 376 |  |
| rat_prop | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (hips) | depth 19 mm | 5 | 160,180-184,222 |  |
| held_vs_holder | high | obj:egg_2 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 2 | 56-58 |  |
| held_vs_surface | high | obj:pot | obj:spider | prop_pot_merged_MAT_atlas_2 / spider_basket | depth 19 mm | 5 | 116,154,174,194-196 |  |
| poke:rat_prop | high | kitchen | rat:chopper | kitchen_counter / chopper (ear_01R) | depth 17 mm | 11 | 50.4-53.5,158.5,164.5,169.5,173.4,180.4-… |  |
| held_vs_holder | high | obj:plate_egg | rat:taster | plate_egg / taster (spine_02) | depth 21 mm | 1 | 388 |  |
| prop_prop | high | obj:carton | obj:noodles | carton / dyn_noodles_cooked_merged_FOOD_atlas_18 | depth 17 mm | 11 | 402-422 |  |
| rat_rat | high | rat:plater | rat:seasoner | plater / seasoner (spine_01/hips) | depth 20 mm | 1 | 464 |  |
| rat_rat | high | rat:blancher | rat:noodle_cook | blancher / noodle_cook (tail_08/hips) | depth 20 mm | 2 | 64,572 |  |
| rat_prop | high | obj:plating_spider | rat:chef | dyn_spider_merged_MAT_atlas_2 / chef (hips) | depth 20 mm | 1 | 494 |  |
| rat_prop | high | prop:prop_board | rat:cracker_2 | prop_board_merged_MAT_atlas_2 / cracker_2 (shinL) | depth 19 mm | 6 | 26,132,224,286,348,492 |  |
| rat_prop | high | obj:oil_dish | rat:seasoner | oil_dish / seasoner (shinR) | depth 20 mm | 2 | 394-396 |  |
| poke:rat_prop | high | obj:carton | rat:peeler_1 | carton / peeler_1 (hips) | depth 16 mm | 14 | 155.4,157.5,181-183.5,193.4-198.5 |  |
| rat_prop | high | prop:prop_dish_rack | rat:noodle_cook | prop_dish_rack_merged_MAT_atlas_2 / noodle_cook (spine_01) | depth 20 mm | 2 | 6,12 |  |
| rat_prop | high | obj:bowl_2 | rat:chopper | bowl_2 / chopper (ear_01R) | depth 20 mm | 1 | 512 |  |
| needle:prop_prop | high | kitchen | obj:salt | kitchen_cabinets / prop_salt_merged_MAT_atlas_2 | depth 10 mm | 31 | 270-330 |  |
| prop_prop | high | obj:carton | obj:colander | carton / colander_body | depth 16 mm | 13 | 402-426 |  |
| prop_prop | high | obj:pot | obj:tomato_3 | prop_pot_merged_MAT_atlas_2 / tom_scored_skin | depth 20 mm | 2 | 174,196 |  |
| rat_rat | high | rat:scallion_cut | rat:scallion_wash | scallion_cut / scallion_wash (spine_01/ear_01L) | depth 19 mm | 4 | 54,58-60,64 |  |
| rat_sunk | high | rat:peeler_1 | kitchen |  / kitchen_cabinets | depth 20 mm | 1 | 124 |  |
| rat_prop | high | obj:oil_dish | rat:taster | oil_dish / taster (tail_08) | depth 20 mm | 1 | 310 |  |
| poke:rat_prop | high | obj:ice_bath | rat:peeler_1 | prop_ice_bath_merged_ICE_cubes / peeler_1 (spine_02) | depth 20 mm | 2 | 166.4-167 |  |
| rat_rat | high | rat:porter_b | rat:seasoner | porter_b / seasoner (head/spine_01) | depth 20 mm | 1 | 362 |  |
| rat_rat | high | rat:scallion_cut | rat:scorer | scallion_cut / scorer (ear_01R/spine_01) | depth 19 mm | 2 | 472,492 |  |
| rat_prop | high | prop:prop_board | rat:peeler_2 | prop_board_merged_MAT_atlas_2 / peeler_2 (forearmR) | depth 18 mm | 5 | 162,200,240,246,520 |  |
| rat_prop | high | prop:prop_board | rat:scorer | prop_board_merged_MAT_atlas_2 / scorer (forearmR) | depth 19 mm | 4 | 2,6,12,16 |  |
| rat_prop | high | obj:scallions | rat:cracker_1 | scal_whole_leaves / cracker_1 (spine_01) | depth 20 mm | 1 | 24 |  |
| rat_prop | high | prop:prop_board | rat:porter_a | prop_board_merged_MAT_atlas_2 / porter_a (thighR) | depth 18 mm | 5 | 296,370-372,538-540 |  |
| rat_prop | high | prop:prop_letterboard | rat:chopper | prop_letterboard_merged_MAT_atlas_2 / chopper (upper_armL) | depth 7 mm | 40 | 50-52,68,126-128,132-136,144-146,152-164… |  |
| rat_prop | high | obj:tomato_1 | rat:blancher | tom_scored_skin / blancher (thighL) | depth 20 mm | 1 | 90 |  |
| rat_rat | high | rat:chopper | rat:scorer | chopper / scorer (hips/head) | depth 19 mm | 4 | 10,36,288-290 |  |
| rat_prop | high | obj:tomato_2 | rat:chopper | tom_scored_skin / chopper (chest) | depth 19 mm | 3 | 36,72,296 |  |
| rat_prop | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (forearmR) | depth 19 mm | 3 | 118-120,124 |  |
| rat_prop | high | obj:plating_spider | rat:seasoner | spider_basket / seasoner (head) | depth 19 mm | 1 | 402 |  |
| held_vs_surface | high | obj:tomato_1 | prop:prop_board | tom_whole_skin / prop_board_merged_MAT_atlas_2 | depth 19 mm | 3 | 6,162-164 |  |
| held_vs_surface | high | obj:ice_bath | obj:tomato_2 | prop_ice_bath_merged_MAT_atlas_2 / tom_blanched_skin | depth 19 mm | 2 | 84,174 |  |
| rat_prop | high | prop:prop_mug | rat:porter_a | prop_mug_merged_MAT_atlas_2 / porter_a (hips) | depth 19 mm | 2 | 294,494 |  |
| rat_prop | high | obj:carton | rat:porter_a | carton / porter_a (thighL) | depth 18 mm | 4 | 248,268,288,362 |  |
| poke:prop_prop | high | obj:oil_dish | obj:plate_egg | oil_dish / plate_egg | depth 8 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| rat_prop | high | obj:ladle | rat:porter_b | dyn_ladle_merged_MAT_atlas_2 / porter_b (hips) | depth 19 mm | 1 | 18 |  |
| rat_prop | high | obj:dish_greens | rat:scallion_wash | dish_greens / scallion_wash (forearmR) | depth 19 mm | 1 | 66 |  |
| rat_prop | high | obj:colander | rat:porter_a | colander_body / porter_a (spine_02) | depth 19 mm | 2 | 398,432 |  |
| rat_prop | high | prop:prop_mug | rat:chopper | prop_mug_merged_MAT_atlas_2 / chopper (spine_01) | depth 18 mm | 3 | 76,94,516 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:noodle_cook | prop_fruit_bowl_merged_FOOD_atlas_16 / noodle_cook (tail_01) | depth 19 mm | 2 | 32-34 |  |
| poke:held_vs_surface | high | obj:tomato_1 | prop:prop_board | tom_peeled_flesh / prop_board_merged_MAT_atlas_2 | depth 19 mm | 2 | 161.4-162 |  |
| needle:rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (shoulderR) | depth 12 mm | 23 | 270-274,284,290-310,314-328 |  |
| rat_prop | high | prop:prop_garlic | rat:scallion_cut | prop_garlic_merged_FOOD_atlas_6 / scallion_cut (forearmR) | depth 19 mm | 1 | 440 |  |
| rat_rat | high | rat:seasoner | rat:taster | seasoner / taster (head/spine_01) | depth 19 mm | 1 | 492 |  |
| poke:held_vs_surface | high | obj:pot | obj:spider | prop_pot_merged_MAT_atlas_2 / spider_basket | depth 17 mm | 7 | 174-175.5,193.4-196 |  |
| rat_rat | high | rat:peeler_1 | rat:scorer | peeler_1 / scorer (ear_01L/spine_01) | depth 18 mm | 4 | 50,226,248,494 |  |
| rat_prop | high | obj:tasting_spoon | rat:scallion_cut | tasting_spoon / scallion_cut (upper_armR) | depth 13 mm | 19 | 298,304-306,314-332,336-338,346,356,362,… |  |
| rat_prop | high | obj:egg_3 | rat:cracker_1 | egg_cracked / cracker_1 (forearmR) | depth 18 mm | 3 | 92-94,98 |  |
| rat_prop | high | prop:prop_candle | rat:plater | candle_wax / plater (head) | depth 19 mm | 1 | 464 |  |
| rat_prop | high | obj:wok_eggs | rat:cracker_1 | scrambled_egg / cracker_1 (spine_02) | depth 16 mm | 10 | 346,350-352,358-360,366,372-374,382-384 |  |
| rat_rat | high | rat:peeler_1 | rat:peeler_2 | peeler_1 / peeler_2 (head/spine_02) | depth 18 mm | 3 | 192,494,502 |  |
| poke:rat_prop | high | prop:prop_board | rat:peeler_2 | prop_board_merged_MAT_atlas_2 / peeler_2 (forearmR) | depth 18 mm | 2 | 161.4-162 |  |
| rat_prop | high | prop:stand_ladle | rat:plater | stand_ladle_body / plater (handL) | depth 19 mm | 1 | 472 |  |
| rat_rat | high | rat:peeler_1 | rat:taster | peeler_1 / taster (spine_01/head) | depth 19 mm | 1 | 504 |  |
| poke:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 34 | 50.4-53.5,155.4-158.5,161.4-169.5,173.4-… |  |
| rat_prop | high | obj:tomato_2 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 18 mm | 4 | 186,192-194,202 |  |
| rat_prop | high | obj:salt | rat:seasoner | prop_salt_merged_MAT_atlas_2 / seasoner (spine_02) | depth 18 mm | 2 | 136,142 |  |
| prop_prop | high | obj:tomato_3 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 16 mm | 7 | 0-12 |  |
| needle:prop_prop | high | obj:oil_dish | obj:plate_egg | oil_dish / plate_egg | depth 8 mm | 31 | 270-330 |  |
| rat_prop | high | obj:oil_dish | rat:chef | oil_dish / chef (finger_1_02R) | depth 17 mm | 5 | 298,384-390 |  |
| rat_rat | high | rat:chef | rat:plater | chef / plater (tail_08/spine_01) | depth 18 mm | 2 | 438,450 |  |
| held_vs_holder | high | obj:carton | rat:porter_a | carton / porter_a (head) | depth 18 mm | 3 | 18-22 |  |
| rat_prop | high | obj:egg_2 | rat:porter_a | egg_whole / porter_a (upper_armL) | depth 18 mm | 3 | 18-22 |  |
| prop_prop | high | obj:tomato_1 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 18 mm | 2 | 0-2 |  |
| held_vs_surface | high | obj:tomato_2 | obj:tomato_3 | tom_scored_skin / tom_scored_skin | depth 18 mm | 1 | 112 |  |
| rat_sunk | high | rat:porter_a | kitchen |  / kitchen_counter | depth 18 mm | 1 | 282 |  |
| rat_rat | high | rat:chopper | rat:scallion_cut | chopper / scallion_cut (spine_02/hips) | depth 18 mm | 2 | 512-514 |  |
| prop_prop | high | obj:egg_1 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 15 mm | 9 | 0-16 |  |
| poke:rat_prop | high | kitchen | rat:peeler_1 | kitchen_cabinets / peeler_1 (finger_4_02L) | depth 16 mm | 8 | 156-157.5,161.4,163.5,181,193.4-194,199.… |  |
| rat_prop | high | prop:stand_blancher | rat:plater | stand_blancher_body / plater (ear_01R) | depth 18 mm | 1 | 524 |  |
| needle:rat_rat | high | rat:peeler_2 | rat:porter_a | peeler_2 / porter_a (ear_01L/head) | depth 18 mm | 2 | 270,282 |  |
| needle:rat_sunk | high | rat:blancher | obj:oil_dish |  / fill | depth 17 mm | 5 | 294-302 |  |
| rat_prop | high | obj:scallions | rat:peeler_1 | scal_whole_leaves / peeler_1 (spine_02) | depth 18 mm | 1 | 22 |  |
| rat_rat | high | rat:noodle_cook | rat:porter_a | noodle_cook / porter_a (spine_02/head) | depth 17 mm | 3 | 304-306,346 |  |
| rat_prop | high | obj:carton | rat:seasoner | carton / seasoner (forearmR) | depth 17 mm | 3 | 494-496,522 |  |
| held_vs_holder | high | obj:bowl_1 | rat:peeler_1 | bowl_1 / peeler_1 (finger_4_02R) | depth 17 mm | 3 | 510,514-516 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:peeler_2 | tom_blanched_skin / peeler_2 (head) | depth 16 mm | 5 | 180.4,194-195.4 |  |
| rat_prop | high | obj:bowl_2 | rat:plater | bowl_2 / plater (shoulderR) | depth 17 mm | 3 | 420-424 |  |
| rat_rat | high | rat:peeler_2 | rat:scorer | peeler_2 / scorer (hips/head) | depth 17 mm | 4 | 142,492,534-536 |  |
| needle:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 31 | 270-330 |  |
| rat_prop | high | obj:egg_1 | rat:porter_a | egg_whole / porter_a (upper_armR) | depth 17 mm | 3 | 18-22 |  |
| rat_prop | high | prop:prop_kettle | rat:scorer | prop_kettle_merged_MAT_atlas_2 / scorer (footL) | depth 17 mm | 2 | 92,116 |  |
| prop_prop | high | obj:egg_4 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 15 mm | 9 | 0-16 |  |
| rat_prop | high | obj:plate_egg | rat:scallion_cut | plate_egg / scallion_cut (spine_01) | depth 16 mm | 4 | 332,346,378,402 |  |
| prop_prop | high | obj:carton | prop:prop_egg_carton | carton / prop_egg_carton_merged_FOOD_atlas_2 | depth 15 mm | 9 | 0-16 |  |
| rat_prop | high | obj:egg_bowl | rat:plater | egg_bowl / plater (spine_02) | depth 17 mm | 1 | 438 |  |
| needle:rat_prop | high | obj:carton | rat:porter_a | carton / porter_a (forearmL) | depth 17 mm | 1 | 288 |  |
| poke:rat_prop | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (thighL) | depth 16 mm | 4 | 180.4-183.5 |  |
| rat_prop | high | obj:tomato_1 | rat:chopper | tom_whole_skin / chopper (thighR) | depth 16 mm | 6 | 10-12,20,284,288,296 |  |
| poke:rat_prop | high | kitchen | rat:porter_a | kitchen_counter / porter_a (finger_1_02R) | depth 13 mm | 15 | 50.4-52.5,156-158.5,164.5-167,181,193.4-… |  |
| poke:held_vs_holder | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (spine_01) | depth 17 mm | 3 | 182.5-183.5,193.4 |  |
| rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (tail_05) | depth 11 mm | 20 | 410,416-420,424-432,440,448-450,456,464-… |  |
| rat_prop | high | obj:brush | rat:porter_a | brush / porter_a (thighR) | depth 17 mm | 1 | 370 |  |
| prop_prop | high | obj:carton | obj:noodle_clump_2 | carton / dyn_noodles_cooked_merged_FOOD_atlas_18 | depth 17 mm | 1 | 414 |  |
| held_vs_surface | high | obj:colander | obj:plating_spider | colander_body / spider_basket | depth 16 mm | 4 | 414-416,422-424 |  |
| rat_prop | high | obj:towel | rat:noodle_cook | towel / noodle_cook (spine_01) | depth 17 mm | 1 | 6 |  |
| held_vs_surface | high | obj:scallions | prop:prop_board | scal_whole_leaves / prop_board_merged_MAT_atlas_2 | depth 17 mm | 1 | 22 |  |
| rat_prop | high | prop:prop_egg_carton | rat:porter_a | carton_lid / porter_a (ear_01R) | depth 17 mm | 1 | 16 |  |
| rat_prop | high | prop:prop_board | rat:blancher | prop_board_merged_MAT_atlas_2 / blancher (thighR) | depth 16 mm | 4 | 22,36-38,560 |  |
| poke:rat_rat | high | rat:chopper | rat:peeler_1 | chopper / peeler_1 (hips/tail_03) | depth 17 mm | 1 | 53.5 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:cracker_2 | prop_fruit_bowl_merged_FOOD_atlas_16 / cracker_2 (tail_14) | depth 13 mm | 11 | 2-18,22-24 |  |
| poke:rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (footR) | depth 9 mm | 23 | 155.4-158.5,161.4,173.4-176.5,180.4-183.… |  |
| rat_prop | high | obj:ice_bath | rat:peeler_1 | prop_ice_bath_merged_MAT_atlas_2 / peeler_1 (head) | depth 14 mm | 10 | 64,130-136,168,172,208,212-214 |  |
| rat_prop | high | prop:stand_porters_group | rat:peeler_1 | stand_porter_a_merged_MAT_atlas_2 / peeler_1 (spine_01) | depth 16 mm | 4 | 520-526 |  |
| rat_prop | high | obj:noodles | rat:plater | dyn_noodles_cooked_merged_FOOD_atlas_13 / plater (chest) | depth 16 mm | 3 | 398-400,404 |  |
| held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 6 mm | 33 | 80-82,92-100,112-118,122-124,130-138,150… |  |
| held_vs_surface | high | obj:carton | obj:plating_spider | carton / dyn_spider_merged_MAT_atlas_2 | depth 16 mm | 3 | 406,414,422 |  |
| rat_prop | high | obj:egg_bowl | rat:cracker_1 | egg_bowl / cracker_1 (head) | depth 15 mm | 6 | 44,98,296,320,386-388 |  |
| needle:rat_rat | high | rat:porter_a | rat:scorer | porter_a / scorer (head/head) | depth 15 mm | 5 | 294-302 |  |
| held_vs_holder | high | obj:bowl_3 | rat:porter_b | bowl_3 / porter_b (finger_1_02L) | depth 16 mm | 1 | 294 |  |
| needle:rat_rat | high | rat:peeler_2 | rat:porter_b | peeler_2 / porter_b (spine_01/head) | depth 16 mm | 1 | 270 |  |
| poke:rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (spine_02) | depth 12 mm | 15 | 50.4-51,156,162-168.5,173.4,176.5,180.4,… |  |
| rat_prop | high | obj:egg_bowl | rat:scallion_cut | egg_bowl / scallion_cut (spine_02) | depth 16 mm | 2 | 342-344 |  |
| held_vs_surface | high | obj:bowl_1 | prop:stand_porters_group | bowl_1 / stand_porter_a_merged_MAT_atlas_2 | depth 16 mm | 1 | 518 |  |
| rat_prop | high | obj:compost | rat:chopper | compost_bowl / chopper (head) | depth 13 mm | 12 | 290,296,518,536,558,564,574,582,590-592,… |  |
| held_vs_holder | high | obj:bowl_3 | rat:scallion_cut | bowl_3 / scallion_cut (finger_1_02L) | depth 16 mm | 2 | 558,562 |  |
| rat_rat | high | rat:porter_b | rat:scallion_wash | porter_b / scallion_wash (spine_02/finger_2_02L) | depth 16 mm | 1 | 68 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (spine_01) | depth 15 mm | 4 | 146-148,152,156 |  |
| poke:rat_prop | high | prop:stand_blancher | rat:blancher | stand_blancher_body / blancher (ear_01R) | depth 16 mm | 1 | 176.5 |  |
| needle:rat_rat | high | rat:porter_a | rat:porter_b | porter_a / porter_b (ear_01R/chest) | depth 16 mm | 1 | 282 |  |
| held_vs_holder | high | obj:bowl_2 | rat:chopper | bowl_2 / chopper (finger_4_02R) | depth 16 mm | 2 | 514,522 |  |
| rat_rat | high | rat:porter_a | rat:scallion_cut | porter_a / scallion_cut (ear_01R/thighR) | depth 16 mm | 1 | 356 |  |
| rat_prop | high | obj:dish_whites | rat:noodle_cook | dish_whites / noodle_cook (forearmR) | depth 16 mm | 1 | 524 |  |
| needle:rat_rat | high | rat:cracker_2 | rat:peeler_1 | cracker_2 / peeler_1 (hips/thighR) | depth 15 mm | 4 | 288,314-318 |  |
| held_vs_surface | high | obj:egg_1 | obj:egg_bowl | egg_cracked / egg_bowl | depth 16 mm | 1 | 46 |  |
| rat_prop | high | obj:wok | rat:noodle_cook | prop_wok_merged_MAT_atlas_2 / noodle_cook (thighL) | depth 16 mm | 1 | 492 |  |
| rat_prop | high | obj:pot | rat:blancher | prop_pot_merged_MAT_atlas_2 / blancher (spine_02) | depth 13 mm | 9 | 98,116-118,136,154,174-176,196,354 |  |
| needle:rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (footL) | depth 10 mm | 18 | 270,288-292,304-330 |  |
| rat_prop | high | obj:egg_3 | rat:cracker_2 | egg_cracked / cracker_2 (forearmL) | depth 15 mm | 2 | 56,96 |  |
| rat_rat | high | rat:chopper | rat:peeler_2 | chopper / peeler_2 (spine_01/ear_01L) | depth 15 mm | 2 | 256-258 |  |
| held_vs_holder | high | obj:knife | rat:chopper | dyn_knife_merged_MAT_atlas_2 / chopper (head) | depth 15 mm | 4 | 254-260 |  |
| held_vs_holder | high | obj:pot | rat:porter_a | prop_pot_merged_MAT_atlas_2 / porter_a (spine_02) | depth 16 mm | 1 | 352 |  |
| poke:rat_prop | high | obj:pot | rat:blancher | prop_pot_merged_MAT_atlas_2 / blancher (shoulderR) | depth 14 mm | 7 | 155.4,174-175.5,193.4-196 |  |
| rat_prop | high | obj:spider | rat:peeler_1 | spider_basket / peeler_1 (thighL) | depth 15 mm | 3 | 70-72,202 |  |
| prop_prop | high | obj:pot | obj:tomato_1 | prop_pot_merged_MAT_atlas_2 / tom_blanched_skin | depth 15 mm | 1 | 116 |  |
| rat_prop | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (thighL) | depth 15 mm | 1 | 222 |  |
| rat_prop | high | obj:plating_spider | rat:porter_b | dyn_spider_merged_MAT_atlas_2 / porter_b (spine_02) | depth 15 mm | 1 | 338 |  |
| rat_prop | high | prop:stand_chef | rat:seasoner | stand_chef_merged_MAT_atlas_2 / seasoner (spine_01) | depth 15 mm | 1 | 388 |  |
| poke:rat_prop | high | obj:tasting_spoon | rat:blancher | tasting_spoon / blancher (thighL) | depth 15 mm | 1 | 50.4 |  |
| rat_prop | high | obj:egg_2 | rat:peeler_2 | egg_whole / peeler_2 (hips) | depth 15 mm | 1 | 58 |  |
| rat_prop | high | obj:egg_bowl | rat:cracker_2 | egg_bowl / cracker_2 (head) | depth 15 mm | 2 | 120,124 |  |
| rat_prop | high | obj:tomato_1 | rat:scorer | tom_peeled_flesh / scorer (spine_02) | depth 14 mm | 3 | 90,160,284 |  |
| held_vs_surface | high | obj:pot | prop:prop_fruit_bowl | prop_pot_merged_MAT_atlas_2 / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 15 mm | 2 | 32,374 |  |
| prop_prop | high | obj:tomato_3 | prop:prop_board | tom_quartered_1_1 / prop_board_merged_MAT_atlas_2 | depth 15 mm | 1 | 270 |  |
| rat_prop | high | obj:towel | rat:scallion_wash | towel / scallion_wash (forearmR) | depth 15 mm | 1 | 536 |  |
| rat_prop | high | prop:prop_board | rat:porter_b | prop_board_merged_MAT_atlas_2 / porter_b (tail_02) | depth 14 mm | 2 | 262,282 |  |
| rat_prop | high | obj:carton | rat:scallion_cut | carton / scallion_cut (tail_05) | depth 15 mm | 1 | 470 |  |
| held_vs_holder | high | obj:wok_spoon | rat:chef | spoon / chef (head) | depth 14 mm | 3 | 342,360-362 |  |
| rat_prop | high | obj:colander | rat:plater | colander_body / plater (shoulderR) | depth 14 mm | 2 | 402-404 |  |
| poke:rat_prop | high | obj:wok_spoon | rat:peeler_2 | spoon / peeler_2 (shinR) | depth 13 mm | 5 | 157.5-158.5,194.4-196 |  |
| rat_prop | high | obj:compost | rat:scorer | compost_bowl / scorer (hips) | depth 13 mm | 5 | 518-520,526,530-532 |  |
| rat_prop | high | prop:stand_porters_group | rat:porter_b | stand_porter_b_merged_MAT_atlas_2 / porter_b (forearmL) | depth 8 mm | 19 | 26,32,66,106,248,382,392,400,406,412,434… |  |
| rat_prop | high | prop:prop_oil | rat:scorer | prop_oil_merged_MAT_atlas_2 / scorer (spine_01) | depth 14 mm | 1 | 108 |  |
| poke:rat_prop | high | kitchen | rat:seasoner | kitchen_counter / seasoner (finger_3_02R) | depth 12 mm | 9 | 50.4-53.5,168.5,174,180.4,197-198.5 |  |
| rat_prop | high | obj:brush | rat:scorer | brush / scorer (thighR) | depth 14 mm | 2 | 26-28 |  |
| needle:prop_prop | high | obj:bowl_1 | obj:egg_bowl | bowl_1 / egg_bowl | depth 4 mm | 31 | 270-330 |  |
| poke:rat_rat | high | rat:blancher | rat:chef | blancher / chef (tail_13/chest) | depth 14 mm | 1 | 52.5 |  |
| rat_rat | high | rat:noodle_cook | rat:plater | noodle_cook / plater (ear_01R/head) | depth 14 mm | 1 | 0 |  |
| needle:rat_prop | high | prop:prop_letterboard | rat:chopper | prop_letterboard_merged_MAT_atlas_2 / chopper (footR) | depth 9 mm | 16 | 288-292,304,308-330 |  |
| held_vs_holder | high | obj:egg_bowl | rat:chef | egg_bowl / chef (neck) | depth 14 mm | 2 | 310,316 |  |
| rat_prop | high | prop:stand_porters_group | rat:noodle_cook | stand_porter_b_merged_MAT_atlas_2 / noodle_cook (upper_armR) | depth 14 mm | 1 | 22 |  |
| rat_prop | high | prop:prop_scallion_dishes | rat:blancher | prop_scallion_dishes_merged_MAT_atlas_2 / blancher (thighR) | depth 14 mm | 1 | 32 |  |
| held_vs_surface | high | obj:recipe_card | obj:tomato_1 | recipe_card / tom_scored_skin | depth 14 mm | 1 | 60 |  |
| rat_prop | high | obj:dish_whites | rat:chef | dish_whites / chef (tail_05) | depth 14 mm | 1 | 384 |  |
| held_vs_surface | high | obj:knife | prop:prop_board | dyn_knife_merged_MAT_atlas_2 / prop_board_merged_MAT_atlas_2 | depth 13 mm | 5 | 24-26,258-260,284 |  |
| prop_prop | high | obj:egg_3 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_MAT_atlas_ds | depth 11 mm | 9 | 0-16 |  |
| rat_rat | high | rat:blancher | rat:seasoner | blancher / seasoner (thighR/head) | depth 13 mm | 2 | 10,384 |  |
| prop_prop | high | kitchen | obj:wok_eggs | kitchen_counter / scrambled_egg | depth 8 mm | 17 | 348-380 |  |
| prop_prop | high | obj:bowl_1 | prop:stand_porters_group | bowl_1 / stand_porter_a_merged_MAT_atlas_2 | depth 12 mm | 5 | 520-528 |  |
| rat_rat | high | rat:chopper | rat:peeler_1 | chopper / peeler_1 (hips/tail_03) | depth 14 mm | 1 | 54 |  |
| rat_prop | high | prop:prop_mug | rat:plater | prop_mug_merged_MAT_atlas_2 / plater (spine_02) | depth 14 mm | 1 | 484 |  |
| needle:rat_prop | high | prop:prop_garlic | rat:porter_b | prop_garlic_merged_FOOD_atlas_6 / porter_b (spine_02) | depth 14 mm | 1 | 288 |  |
| poke:held_vs_surface | high | obj:tomato_1 | obj:tomato_3 | tom_scored_skin / tom_scored_skin | depth 14 mm | 1 | 53.5 |  |
| held_vs_holder | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (spine_01) | depth 13 mm | 3 | 186,190-192 |  |
| held_vs_surface | high | obj:ice_bath | obj:tomato_3 | prop_ice_bath_merged_MAT_atlas_2 / tom_blanched_skin | depth 13 mm | 2 | 208-210 |  |
| poke:rat_prop | high | kitchen | rat:scorer | kitchen_counter / scorer (forearmL) | depth 13 mm | 2 | 193.4-194.4 |  |
| held_vs_surface | high | obj:dish_whites | obj:tasting_spoon | dish_whites / tasting_spoon | depth 14 mm | 1 | 356 |  |
| poke:rat_prop | high | prop:prop_letterboard | rat:chopper | prop_letterboard_merged_MAT_atlas_2 / chopper (toeR) | depth 8 mm | 19 | 50.4-52.5,156,158.5,161.4-162,164.5-168.… |  |
| poke:rat_prop | high | kitchen | rat:plater | kitchen_counter / plater (finger_4_02R) | depth 11 mm | 7 | 51,167-168.5,173.4-174,180.4,182.5 |  |
| held_vs_surface | high | obj:knife | obj:tomato_2 | dyn_knife_merged_MAT_atlas_2 / tom_quartered_0_2 | depth 13 mm | 2 | 276-278 |  |
| poke:rat_prop | high | prop:prop_garlic | rat:peeler_2 | prop_garlic_merged_FOOD_atlas_6 / peeler_2 (shinR) | depth 13 mm | 2 | 50.4-51 |  |
| rat_prop | high | obj:scallions | rat:scallion_wash | scal_whole_leaves / scallion_wash (spine_01) | depth 13 mm | 1 | 28 |  |
| rat_prop | high | obj:skins_1 | rat:scorer | dyn_tomato_skin_merged_FOOD_atlas_24 / scorer (spine_01) | depth 13 mm | 1 | 530 |  |
| rat_prop | high | prop:prop_scallion_board | rat:scallion_cut | scallion_board / scallion_cut (finger_1_02R) | depth 6 mm | 24 | 4,10,106,130,136-138,152,158-160,198-200… |  |
| rat_prop | high | obj:noodles | rat:porter_a | dyn_noodles_cooked_merged_FOOD_atlas_18 / porter_a (head) | depth 13 mm | 2 | 306,398 |  |
| held_vs_surface | high | obj:recipe_card | obj:tomato_3 | recipe_card / tom_scored_skin | depth 13 mm | 1 | 102 |  |
| held_vs_surface | high | obj:bowl_2 | prop:prop_dish_rack | bowl_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 13 mm | 1 | 274 |  |
| rat_prop | high | obj:compost | rat:porter_b | compost_bowl / porter_b (spine_01) | depth 13 mm | 2 | 370,528 |  |
| rat_prop | high | prop:prop_garlic | rat:chopper | prop_garlic_merged_FOOD_atlas_6 / chopper (tail_02) | depth 13 mm | 1 | 518 |  |
| prop_prop | high | obj:egg_2 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_MAT_atlas_ds | depth 10 mm | 9 | 0-16 |  |
| rat_prop | high | obj:compost | rat:noodle_cook | compost_bowl / noodle_cook (spine_01) | depth 13 mm | 1 | 522 |  |
| rat_prop | high | obj:carton | rat:blancher | carton / blancher (thighR) | depth 13 mm | 1 | 44 |  |
| rat_prop | high | obj:wok_spoon | rat:porter_a | spoon / porter_a (thighR) | depth 13 mm | 1 | 266 |  |
| rat_prop | high | obj:skins_2 | rat:scorer | dyn_tomato_skin_merged_FOOD_atlas_24 / scorer (thighL) | depth 13 mm | 1 | 530 |  |
| rat_prop | high | prop:prop_board | rat:scallion_cut | prop_board_merged_MAT_atlas_2 / scallion_cut (tail_01) | depth 12 mm | 2 | 436,440 |  |
| rat_rat | high | rat:peeler_1 | rat:porter_a | peeler_1 / porter_a (hips/thighL) | depth 13 mm | 1 | 494 |  |
| rat_prop | high | obj:carton | rat:plater | carton / plater (tail_08) | depth 12 mm | 3 | 402-404,478 |  |
| poke:held_vs_surface | high | obj:spider | obj:tomato_3 | dyn_spider_merged_MAT_atlas_2 / tom_scored_skin | depth 12 mm | 2 | 156,164.5 |  |
| rat_prop | high | obj:tomato_3 | rat:peeler_2 | tom_peeling_skin / peeler_2 (finger_4_02L) | depth 12 mm | 2 | 226,236 |  |
| rat_prop | high | obj:tasting_spoon | rat:porter_a | tasting_spoon / porter_a (shinR) | depth 13 mm | 1 | 356 |  |
| rat_prop | high | obj:colander | rat:peeler_1 | prop_colander_merged_MAT_atlas_2 / peeler_1 (head) | depth 13 mm | 1 | 430 |  |
| rat_prop | high | prop:prop_garlic | rat:peeler_1 | prop_garlic_merged_FOOD_atlas_6 / peeler_1 (shinR) | depth 13 mm | 1 | 510 |  |
| prop_prop | high | obj:pot | obj:sponge | prop_pot_merged_MAT_atlas_2 / dyn_sponge_merged_MAT_atlas_2 | depth 8 mm | 13 | 0-24 |  |
| rat_prop | high | prop:stand_porters_group | rat:scallion_wash | stand_porter_a_merged_MAT_atlas_2 / scallion_wash (head) | depth 12 mm | 1 | 538 |  |
| obj_no_support | high | obj:egg_1 |  |  |  | 38 | 524-598 |  |
| obj_no_support | high | obj:egg_2 |  |  |  | 38 | 524-598 |  |
| obj_no_support | high | obj:egg_3 |  |  |  | 38 | 524-598 |  |
| obj_no_support | high | obj:egg_4 |  |  |  | 38 | 524-598 |  |
| held_vs_surface | high | obj:tomato_1 | prop:stand_reader | tom_scored_skin / stand_reader_merged_MAT_atlas_2 | depth 12 mm | 1 | 60 |  |
| rat_prop | high | obj:bowl_3 | rat:chopper | bowl_3 / chopper (hips) | depth 12 mm | 1 | 516 |  |
| rat_prop | high | obj:egg_1 | rat:cracker_1 | egg_cracked / cracker_1 (thighR) | depth 12 mm | 2 | 42,52 |  |
| held_vs_holder | high | obj:bowl_1 | rat:porter_b | bowl_1 / porter_b (handR) | depth 12 mm | 2 | 258-260 |  |
| rat_sunk | high | rat:chopper | obj:sugar_jar |  / sugar_contents | depth 12 mm | 1 | 86 |  |
| rat_prop | high | prop:prop_garlic | rat:cracker_2 | prop_garlic_merged_FOOD_atlas_6 / cracker_2 (upper_armL) | depth 12 mm | 1 | 492 |  |
| held_vs_holder | high | obj:pot | rat:porter_b | prop_pot_merged_MAT_atlas_2 / porter_b (thighL) | depth 12 mm | 1 | 352 |  |
| rat_prop | high | prop:prop_crock | rat:chopper | prop_crock_merged_MAT_atlas_2 / chopper (hips) | depth 11 mm | 3 | 276-280 |  |
| poke:held_vs_surface | high | obj:carton | obj:tomato_2 | carton / tom_blanched_skin | depth 12 mm | 1 | 176.5 |  |
| rat_prop | high | obj:bowl_1 | rat:peeler_2 | bowl_1 / peeler_2 (spine_01) | depth 12 mm | 1 | 262 |  |
| rat_prop | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (forearmL) | depth 11 mm | 2 | 444,456 |  |
| held_vs_holder | high | obj:bowl_2 | rat:porter_a | bowl_2 / porter_a (forearmL) | depth 11 mm | 3 | 274-278 |  |
| held_vs_holder | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (head) | depth 11 mm | 2 | 24-26 |  |
| rat_rat | high | rat:chef | rat:seasoner | chef / seasoner (shinL/tail_14) | depth 12 mm | 1 | 394 |  |
| poke:held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 6 mm | 18 | 155.4-156,158.5,161.4-163.5,173.4-176.5,… |  |
| prop_prop | high | obj:knife | obj:tomato_3 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 11 mm | 2 | 262-264 |  |
| needle:rat_prop | high | prop:prop_kettle | rat:blancher | prop_kettle_merged_MAT_atlas_2 / blancher (tail_14) | depth 9 mm | 8 | 270-272,276-286 |  |
| rat_rat | high | rat:porter_b | rat:scallion_cut | porter_b / scallion_cut (thighR/tail_03) | depth 11 mm | 1 | 562 |  |
| rat_prop | high | obj:skins_2 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 11 mm | 3 | 192,224-226 |  |
| held_vs_surface | high | obj:oil_dish | prop:stand_chef | oil_dish / stand_chef_merged_MAT_atlas_2 | depth 11 mm | 1 | 298 |  |
| rat_prop | high | prop:prop_board | rat:peeler_1 | prop_board_merged_MAT_atlas_2 / peeler_1 (thighR) | depth 11 mm | 1 | 512 |  |
| rat_prop | high | obj:noodles | rat:cracker_1 | dyn_noodles_cooked_merged_FOOD_atlas_18 / cracker_1 (tail_01) | depth 10 mm | 6 | 412-422 |  |
| rat_prop | high | obj:egg_2 | rat:cracker_2 | egg_whole / cracker_2 (shoulderR) | depth 11 mm | 2 | 66-68 |  |
| poke:rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (hips) | depth 9 mm | 7 | 50.4,176.5,193.4-196.4 |  |
| held_vs_holder | high | obj:compost | rat:porter_a | compost_bowl / porter_a (head) | depth 11 mm | 3 | 530-534 |  |
| rat_rat | high | rat:peeler_2 | rat:scallion_cut | peeler_2 / scallion_cut (shinL/tail_05) | depth 11 mm | 2 | 348,440 |  |
| rat_prop | high | obj:pot | rat:chopper | prop_pot_merged_MAT_atlas_2 / chopper (head) | depth 11 mm | 1 | 40 |  |
| rat_prop | high | obj:tomato_1 | rat:cracker_1 | tom_scored_skin / cracker_1 (thighR) | depth 11 mm | 1 | 56 |  |
| rat_prop | high | misc:letterboard | rat:scorer | ? / scorer (head) | depth 10 mm | 4 | 32-34,268,290 |  |
| rat_prop | high | prop:prop_dish_rack | rat:porter_a | prop_dish_rack_merged_MAT_atlas_2 / porter_a (shoulderR) | depth 11 mm | 1 | 272 |  |
| rat_prop | high | obj:wok | rat:plater | prop_wok_merged_MAT_atlas_2 / plater (spine_02) | depth 10 mm | 4 | 458,462,472,486 |  |
| poke:rat_prop | high | kitchen | rat:taster | kitchen_counter / taster (forearmL) | depth 10 mm | 5 | 174,195-197 |  |
| rat_prop | high | obj:noodles | rat:scallion_wash | dyn_noodles_cooked_merged_FOOD_atlas_13 / scallion_wash (spine_01) | depth 11 mm | 1 | 398 |  |
| rat_prop | high | prop:prop_kettle | rat:noodle_cook | prop_kettle_merged_MAT_atlas_2 / noodle_cook (tail_08) | depth 11 mm | 1 | 2 |  |
| poke:rat_prop | high | obj:pot | rat:taster | prop_pot_merged_MAT_atlas_2 / taster (spine_01) | depth 11 mm | 1 | 50.4 |  |
| rat_prop | high | obj:wok | rat:taster | prop_wok_merged_MAT_atlas_2 / taster (tail_01) | depth 11 mm | 1 | 356 |  |
| held_vs_holder | high | obj:noodles | rat:noodle_cook | noodles / noodle_cook (head) | depth 10 mm | 2 | 306-308 |  |
| rat_prop | high | obj:egg_bowl | rat:chopper | egg_bowl / chopper (toeL) | depth 11 mm | 1 | 300 |  |
| rat_prop | high | obj:noodles | rat:noodle_cook | noodles / noodle_cook (head) | depth 11 mm | 1 | 304 |  |
| rat_prop | high | prop:prop_bowls | rat:plater | prop_bowls_merged_MAT_atlas_2 / plater (shoulderL) | depth 11 mm | 1 | 440 |  |
| prop_prop | high | obj:noodles | prop:prop_dish_rack | dyn_noodles_cooked_merged_FOOD_atlas_13 / prop_dish_rack_merged_MAT_atlas_2 | depth 10 mm | 3 | 380,384-386 |  |
| rat_prop | high | obj:egg_4 | rat:cracker_1 | egg_cracked / cracker_1 (forearmL) | depth 10 mm | 2 | 122-124 |  |
| prop_prop | high | obj:colander | obj:noodle_clump_3 | colander_body / dyn_noodles_cooked_merged_FOOD_atlas_13 | depth 10 mm | 1 | 422 |  |
| rat_prop | high | obj:oil_dish | rat:blancher | oil_dish / blancher (thighL) | depth 10 mm | 1 | 52 |  |
| rat_rat | high | rat:chopper | rat:cracker_1 | chopper / cracker_1 (head/footL) | depth 10 mm | 1 | 300 |  |
| held_vs_surface | high | obj:ice_bath | obj:tomato_1 | prop_ice_bath_merged_MAT_atlas_2 / tom_blanched_skin | depth 10 mm | 1 | 132 |  |
| rat_prop | high | obj:egg_bowl | rat:seasoner | egg_bowl / seasoner (head) | depth 10 mm | 1 | 148 |  |
| prop_prop | high | obj:colander | obj:noodle_clump_2 | colander_body / dyn_noodles_cooked_merged_FOOD_atlas_13 | depth 10 mm | 1 | 414 |  |
| held_vs_surface | high | obj:tomato_3 | prop:prop_board | tom_peeled_flesh / prop_board_merged_MAT_atlas_2 | depth 10 mm | 1 | 240 |  |
| rat_prop | high | obj:pot | rat:seasoner | prop_pot_merged_MAT_atlas_2 / seasoner (spine_01) | depth 10 mm | 1 | 362 |  |
| rat_prop | high | prop:prop_crock | rat:porter_b | prop_crock_merged_MAT_atlas_2 / porter_b (neck) | depth 10 mm | 1 | 370 |  |
| rat_prop | high | prop:stand_porters_group | rat:plater | stand_porter_a_merged_MAT_atlas_2 / plater (thighL) | depth 10 mm | 1 | 434 |  |
| rat_prop | high | misc:letterboard | rat:peeler_2 | ? / peeler_2 (ear_01L) | depth 10 mm | 1 | 510 |  |
| rat_prop | high | obj:pot | rat:scallion_wash | prop_pot_merged_MAT_atlas_2 / scallion_wash (head) | depth 10 mm | 1 | 532 |  |
| held_vs_surface | high | kitchen | obj:pot | kitchen_counter / prop_pot_merged_MAT_atlas_2 | depth 10 mm | 1 | 352 |  |
| rat_prop | high | obj:noodles | rat:peeler_2 | dyn_noodles_cooked_merged_FOOD_atlas_13 / peeler_2 (ear_01R) | depth 10 mm | 1 | 400 |  |
| held_vs_holder | high | obj:wok_spoon | rat:cracker_1 | spoon / cracker_1 (head) | depth 10 mm | 1 | 412 |  |
| rat_prop | high | prop:stand_chef | rat:cracker_1 | stand_chef_merged_MAT_atlas_2 / cracker_1 (head) | depth 8 mm | 7 | 392-400,404-406 |  |
| rat_prop | high | prop:stand_reader | rat:cracker_1 | stand_reader_merged_MAT_atlas_2 / cracker_1 (head) | depth 9 mm | 1 | 64 |  |
| poke:rat_rat | high | rat:cracker_2 | rat:peeler_2 | cracker_2 / peeler_2 (tail_10/shinR) | depth 9 mm | 1 | 52.5 |  |
| rat_prop | high | obj:scallion_knife | rat:scallion_cut | dyn_knife_merged_MAT_atlas_2 / scallion_cut (head) | depth 9 mm | 2 | 50-52 |  |
| rat_prop | high | prop:stand_porters_group | rat:scallion_cut | stand_porter_a_merged_MAT_atlas_2 / scallion_cut (toeL) | depth 9 mm | 1 | 26 |  |
| rat_prop | high | obj:ice_bath | rat:peeler_2 | prop_ice_bath_merged_MAT_atlas_2 / peeler_2 (thighL) | depth 9 mm | 1 | 64 |  |
| rat_rat | high | rat:cracker_2 | rat:peeler_1 | cracker_2 / peeler_1 (thighR/head) | depth 9 mm | 1 | 122 |  |
| rat_prop | high | obj:towel | rat:porter_b | towel / porter_b (toeR) | depth 9 mm | 1 | 250 |  |
| held_vs_holder | high | obj:noodles | rat:porter_a | noodles / porter_a (ear_01L) | depth 9 mm | 2 | 300-302 |  |
| poke:rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter / cracker_2 (forearmL) | depth 9 mm | 2 | 156,158.5 |  |
| prop_prop | high | obj:egg_1 | obj:ladle | egg_whole / dyn_ladle_merged_MAT_atlas_2 | depth 9 mm | 1 | 18 |  |
| rat_prop | high | obj:plate_egg | rat:cracker_1 | plate_egg / cracker_1 (shoulderR) | depth 8 mm | 4 | 350,358-360,406 |  |
| rat_rat | high | rat:chef | rat:porter_a | chef / porter_a (tail_03/shinR) | depth 9 mm | 1 | 496 |  |
| rat_prop | high | misc:posters | rat:plater | ? / plater (ear_01R) | depth 9 mm | 2 | 466-468 |  |
| held_vs_surface | high | obj:compost | prop:prop_board | compost_contents / prop_board_merged_MAT_atlas_2 | depth 9 mm | 2 | 512-514 |  |
| rat_prop | high | obj:tomato_2 | rat:cracker_2 | tom_scored_skin / cracker_2 (tail_01) | depth 9 mm | 1 | 52 |  |
| needle:rat_rat | high | rat:chopper | rat:scorer | chopper / scorer (finger_4_02R/spine_01) | depth 9 mm | 2 | 282,286 |  |
| rat_rat | high | rat:cracker_1 | rat:scorer | cracker_1 / scorer (head/hips) | depth 9 mm | 1 | 170 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (thighR) | depth 9 mm | 1 | 157.5 |  |
| rat_prop | high | obj:sponge | rat:noodle_cook | dyn_sponge_merged_MAT_atlas_2 / noodle_cook (toeR) | depth 8 mm | 3 | 8,12-14 |  |
| rat_prop | high | prop:prop_garlic | rat:peeler_2 | prop_garlic_merged_FOOD_atlas_6 / peeler_2 (head) | depth 9 mm | 2 | 48-50 |  |
| rat_prop | high | prop:prop_crock | rat:noodle_cook | prop_crock_merged_MAT_atlas_2 / noodle_cook (shinL) | depth 9 mm | 1 | 36 |  |
| rat_rat | high | rat:porter_a | rat:scorer | porter_a / scorer (spine_01/tail_01) | depth 9 mm | 1 | 494 |  |
| poke:rat_prop | high | obj:brush | rat:peeler_2 | brush / peeler_2 (thighR) | depth 9 mm | 1 | 166.4 |  |
| prop_prop | high | obj:bowl_1 | obj:egg_bowl | bowl_1 / egg_bowl | depth 4 mm | 15 | 268-296 |  |
| held_vs_surface | high | obj:pot | obj:sponge | prop_pot_merged_MAT_atlas_2 / dyn_sponge_merged_MAT_atlas_2 | depth 8 mm | 2 | 386-388 |  |
| prop_prop | high | obj:knife | obj:tomato_2 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 6 mm | 8 | 272-274,288-298 |  |
| held_vs_surface | high | obj:compost | prop:prop_garlic | compost_contents / prop_garlic_merged_FOOD_atlas_6 | depth 9 mm | 1 | 532 |  |
| poke:rat_prop | high | obj:wok | rat:blancher | prop_wok_merged_MAT_atlas_2 / blancher (head) | depth 9 mm | 1 | 53.5 |  |
| rat_prop | high | misc:posters | rat:noodle_cook | ? / noodle_cook (ear_01L) | depth 8 mm | 3 | 44-48 |  |
| rat_prop | high | kitchen | rat:chef | kitchen_counter / chef (tail_01) | depth 8 mm | 2 | 400-402 |  |
| held_vs_surface | high | obj:noodles | prop:stand_noodle_cook | noodles / stand_noodle_cook_body | depth 9 mm | 1 | 308 |  |
| held_vs_surface | high | obj:carton | obj:ladle | carton / dyn_ladle_merged_MAT_atlas_2 | depth 9 mm | 1 | 18 |  |
| rat_prop | high | obj:ice_bath | rat:chopper | prop_ice_bath_merged_MAT_atlas_2 / chopper (spine_02) | depth 9 mm | 1 | 106 |  |
| held_vs_surface | high | obj:dish_whites | obj:plating_spider | dish_whites / spider_basket | depth 9 mm | 1 | 354 |  |
| rat_prop | high | obj:skins_3 | rat:noodle_cook | dyn_tomato_skin_merged_FOOD_atlas_24 / noodle_cook (head) | depth 9 mm | 1 | 522 |  |
| poke:held_vs_surface | high | obj:plating_spider | obj:spider | dyn_spider_merged_MAT_atlas_2 / spider_basket | depth 9 mm | 1 | 193.4 |  |
| poke:rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (footR) | depth 6 mm | 8 | 51,174,180.4-183.5,196.4,198.5 |  |
| rat_prop | high | obj:colander | rat:peeler_2 | colander_body / peeler_2 (spine_01) | depth 8 mm | 1 | 400 |  |
| rat_prop | high | obj:salt | rat:peeler_1 | prop_salt_merged_MAT_atlas_2 / peeler_1 (spine_02) | depth 8 mm | 1 | 64 |  |
| held_vs_holder | high | obj:scallions | rat:porter_b | scal_whole_leaves / porter_b (head) | depth 8 mm | 3 | 18-22 |  |
| rat_prop | high | obj:pot | rat:taster | prop_pot_merged_MAT_atlas_2 / taster (spine_02) | depth 8 mm | 1 | 50 |  |
| rat_prop | high | misc:posters | rat:porter_b | ? / porter_b (ear_01R) | depth 8 mm | 3 | 358-362 |  |
| held_vs_holder | high | obj:bowl_3 | rat:porter_a | bowl_3 / porter_a (forearmL) | depth 8 mm | 1 | 294 |  |
| held_vs_surface | high | obj:colander | prop:stand_porters_group | prop_colander_merged_MAT_atlas_2 / stand_porter_a_merged_MAT_atlas_2 | depth 8 mm | 1 | 398 |  |
| held_vs_surface | high | obj:noodles | obj:plating_spider | dyn_noodles_cooked_merged_FOOD_atlas_13 / dyn_spider_merged_MAT_atlas_2 | depth 7 mm | 5 | 320-322,332-334,406 |  |
| prop_prop | high | obj:noodles | prop:prop_kettle | dyn_noodles_cooked_merged_FOOD_atlas_13 / prop_kettle_merged_MAT_atlas_2 | depth 8 mm | 2 | 350-352 |  |
| rat_prop | high | obj:egg_4 | rat:porter_a | egg_whole / porter_a (finger_4_02L) | depth 8 mm | 1 | 22 |  |
| held_vs_surface | high | obj:oil_dish | obj:plate_egg | oil_dish / plate_egg | depth 8 mm | 1 | 390 |  |
| prop_prop | high | obj:noodle_clump_3 | obj:noodles | dyn_noodles_cooked_merged_FOOD_atlas_13 / dyn_noodles_cooked_merged_FOOD_atlas_13 | depth 8 mm | 1 | 422 |  |
| rat_prop | high | prop:prop_mug | rat:blancher | prop_mug_merged_MAT_atlas_2 / blancher (head) | depth 8 mm | 1 | 554 |  |
| held_vs_surface | high | obj:skins_2 | obj:tomato_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / tom_peeled_flesh | depth 8 mm | 1 | 192 |  |
| rat_prop | high | obj:wok | rat:porter_a | prop_wok_merged_MAT_atlas_2 / porter_a (spine_02) | depth 8 mm | 1 | 350 |  |
| rat_prop | high | prop:stand_chef | rat:porter_a | stand_chef_merged_MAT_atlas_2 / porter_a (thighL) | depth 8 mm | 1 | 354 |  |
| held_vs_surface | high | kitchen | obj:dish_whites | kitchen_counter / dish_whites | depth 8 mm | 1 | 356 |  |
| poke:rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (tail_01) | depth 5 mm | 8 | 53.5,157.5-158.5,164.5,167-168.5,180.4,1… |  |
| rat_rat | high | rat:scorer | rat:seasoner | scorer / seasoner (shoulderL/hips) | depth 8 mm | 1 | 100 |  |
| rat_prop | high | obj:wok_spoon | rat:chopper | spoon / chopper (spine_01) | depth 8 mm | 1 | 408 |  |
| rat_prop | high | obj:plating_spider | rat:porter_a | dyn_spider_merged_MAT_atlas_2 / porter_a (thighL) | depth 6 mm | 6 | 498-508 |  |
| rat_prop | high | obj:ice_bath | rat:scorer | prop_ice_bath_merged_MAT_atlas_2 / scorer (thighR) | depth 8 mm | 1 | 84 |  |
| prop_prop | high | obj:noodle_clump_2 | obj:noodles | dyn_noodles_cooked_merged_FOOD_atlas_13 / dyn_noodles_cooked_merged_FOOD_atlas_18 | depth 8 mm | 1 | 414 |  |
| rat_prop | high | obj:oil_dish | rat:plater | oil_dish / plater (finger_4_02L) | depth 7 mm | 1 | 456 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 7 mm | 2 | 224-226 |  |
| rat_prop | high | prop:prop_mug | rat:peeler_1 | prop_mug_merged_MAT_atlas_2 / peeler_1 (spine_02) | depth 7 mm | 1 | 74 |  |
| poke:held_vs_holder | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (head) | depth 7 mm | 2 | 155.4-156 |  |
| rat_prop | high | prop:prop_letterboard | rat:peeler_2 | prop_letterboard_merged_MAT_atlas_2 / peeler_2 (head) | depth 7 mm | 1 | 510 |  |
| rat_prop | high | obj:skins_3 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 7 mm | 2 | 224-226 |  |
| poke:rat_prop | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (shoulderL) | depth 7 mm | 2 | 194.4-195 |  |
| prop_prop | high | obj:egg_2 | obj:egg_bowl | egg_cracked / egg_bowl | depth 6 mm | 5 | 66-68,72-76 |  |
| rat_prop | high | prop:prop_garlic | rat:blancher | prop_garlic_merged_FOOD_atlas_6 / blancher (shinR) | depth 7 mm | 1 | 558 |  |
| prop_prop | high | obj:egg_3 | obj:egg_bowl | egg_cracked / egg_bowl | depth 6 mm | 5 | 92-94,98-102 |  |
| held_vs_surface | high | obj:carton | obj:skins_1 | carton / dyn_tomato_skin_merged_FOOD_atlas_24 | depth 7 mm | 1 | 150 |  |
| held_vs_surface | high | obj:egg_4 | obj:egg_bowl | egg_cracked / egg_bowl | depth 7 mm | 1 | 122 |  |
| held_vs_surface | high | obj:egg_bowl | prop:stand_chef | egg_bowl / stand_chef_merged_MAT_atlas_2 | depth 6 mm | 5 | 300-308 |  |
| held_vs_surface | high | obj:dish_greens | obj:dish_whites | dish_greens / dish_whites | depth 7 mm | 1 | 350 |  |
| rat_prop | high | obj:egg_2 | rat:noodle_cook | egg_whole / noodle_cook (head) | depth 7 mm | 1 | 522 |  |
| poke:rat_prop | high | kitchen | rat:peeler_2 | kitchen_counter / peeler_2 (forearmL) | depth 7 mm | 1 | 169.5 |  |
| prop_prop | high | obj:egg_1 | obj:egg_bowl | egg_cracked / egg_bowl | depth 6 mm | 3 | 42,48-50 |  |
| held_vs_surface | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 6 mm | 3 | 382,386-388 |  |
| rat_prop | high | obj:scallions | rat:scallion_cut | scal_whole_band / scallion_cut (spine_02) | depth 7 mm | 1 | 40 |  |
| rat_rat | high | rat:blancher | rat:taster | blancher / taster (head/spine_02) | depth 7 mm | 1 | 50 |  |
| prop_prop | high | obj:egg_4 | obj:egg_bowl | egg_cracked / egg_bowl | depth 5 mm | 5 | 118-120,124-128 |  |
| rat_prop | high | obj:egg_4 | rat:chopper | egg_cracked / chopper (tail_08) | depth 7 mm | 1 | 290 |  |
| poke:held_vs_surface | high | obj:tomato_2 | prop:prop_board | tom_peeled_flesh / prop_board_merged_MAT_atlas_2 | depth 7 mm | 1 | 198.5 |  |
| rat_prop | high | obj:salt | rat:scorer | prop_salt_merged_MAT_atlas_2 / scorer (shoulderL) | depth 6 mm | 1 | 106 |  |
| rat_prop | high | prop:stand_chef | rat:chef | stand_chef_merged_MAT_atlas_2 / chef (shinR) | depth 6 mm | 1 | 390 |  |
| rat_prop | high | obj:ice_bath | rat:blancher | prop_ice_bath_merged_ICE_cubes / blancher (head) | depth 6 mm | 1 | 490 |  |
| rat_prop | high | obj:egg_3 | rat:porter_a | egg_whole / porter_a (finger_4_02R) | depth 6 mm | 1 | 22 |  |
| rat_prop | high | prop:prop_letterboard | rat:scorer | prop_letterboard_merged_MAT_atlas_2 / scorer (ear_01L) | depth 6 mm | 1 | 290 |  |
| rat_prop | high | misc:letterboard | rat:porter_b | ? / porter_b (thighR) | depth 6 mm | 1 | 364 |  |
| rat_prop | high | obj:noodle_clump_2 | rat:cracker_1 | dyn_noodles_cooked_merged_FOOD_atlas_13 / cracker_1 (tail_05) | depth 6 mm | 1 | 414 |  |
| rat_prop | high | prop:stand_reader | rat:scallion_cut | stand_reader_merged_MAT_atlas_2 / scallion_cut (tail_01) | depth 6 mm | 1 | 454 |  |
| rat_prop | high | obj:egg_3 | rat:blancher | egg_whole / blancher (thighR) | depth 6 mm | 1 | 44 |  |
| rat_prop | high | obj:ice_bath | rat:seasoner | prop_ice_bath_merged_MAT_atlas_2 / seasoner (ear_01L) | depth 6 mm | 1 | 138 |  |
| needle:rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (footL) | depth 6 mm | 1 | 284 |  |
| prop_prop | high | obj:skins_2 | obj:skins_3 | dyn_tomato_skin_merged_FOOD_atlas_24 / dyn_tomato_skin_merged_FOOD_atlas_24 | depth 5 mm | 3 | 224-228 |  |
| rat_prop | high | prop:prop_oil | rat:blancher | prop_oil_merged_MAT_atlas_2 / blancher (spine_01) | depth 6 mm | 2 | 84-86 |  |
| rat_prop | high | obj:ice_bath | rat:plater | prop_ice_bath_merged_MAT_atlas_2 / plater (spine_01) | depth 6 mm | 2 | 452-454 |  |
| poke:prop_prop | high | obj:egg_1 | obj:egg_bowl | egg_whole / egg_bowl | depth 6 mm | 2 | 50.4-51 |  |
| rat_prop | high | obj:egg_1 | rat:noodle_cook | egg_whole / noodle_cook (neck) | depth 6 mm | 1 | 522 |  |
| rat_prop | high | obj:dish_greens | rat:blancher | dish_greens / blancher (tail_05) | depth 6 mm | 1 | 32 |  |
| held_vs_surface | high | obj:bowl_3 | obj:plating_spider | bowl_3 / spider_basket | depth 6 mm | 1 | 424 |  |
| rat_prop | high | obj:skins_2 | rat:noodle_cook | dyn_tomato_skin_merged_FOOD_atlas_24 / noodle_cook (head) | depth 6 mm | 1 | 522 |  |
| rat_prop | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (shoulderL) | depth 5 mm | 2 | 58-60 |  |
| rat_prop | high | prop:prop_serving_plate | rat:taster | prop_serving_plate_merged_MAT_atlas_2 / taster (tail_10) | depth 5 mm | 2 | 302-304 |  |
| rat_prop | high | prop:stand_chef | rat:blancher | stand_chef_merged_MAT_atlas_2 / blancher (spine_02) | depth 6 mm | 1 | 52 |  |
| rat_rat | high | rat:plater | rat:scorer | plater / scorer (spine_02/head) | depth 6 mm | 1 | 436 |  |
| held_vs_surface | high | obj:plating_spider | obj:spider | spider_basket / spider_basket | depth 5 mm | 4 | 116,142-144,182 |  |
| held_vs_holder | high | obj:plating_spider | rat:porter_b | dyn_spider_merged_MAT_atlas_2 / porter_b (head) | depth 5 mm | 2 | 532-534 |  |
| rat_prop | high | obj:brush | rat:scallion_cut | brush / scallion_cut (shinR) | depth 6 mm | 1 | 436 |  |
| poke:held_vs_surface | high | obj:tomato_2 | prop:prop_kettle | tom_blanched_skin / prop_kettle_merged_MAT_atlas_2 | depth 6 mm | 1 | 164.5 |  |
| held_vs_holder | high | obj:bowl_3 | rat:blancher | bowl_3 / blancher (handR) | depth 5 mm | 2 | 558,562 |  |
| held_vs_surface | high | obj:egg_3 | obj:egg_bowl | egg_cracked / egg_bowl | depth 6 mm | 1 | 96 |  |
| held_vs_surface | high | obj:tomato_2 | prop:prop_board | tom_peeled_flesh / prop_board_merged_MAT_atlas_2 | depth 6 mm | 1 | 200 |  |
| held_vs_surface | high | obj:bowl_2 | obj:plating_spider | bowl_2 / spider_basket | depth 6 mm | 1 | 416 |  |
| held_vs_surface | high | obj:egg_bowl | obj:wok | egg_bowl / prop_wok_merged_MAT_atlas_2 | depth 5 mm | 1 | 314 |  |
| rat_prop | high | obj:tomato_2 | rat:scorer | tom_quartered_0_2 / scorer (forearmR) | depth 5 mm | 1 | 278 |  |
| poke:rat_rat | high | rat:blancher | rat:plater | blancher / plater (forearmR/tail_07) | depth 5 mm | 1 | 176.5 |  |
| poke:held_vs_surface | high | kitchen | obj:skins_2 | kitchen_counter / dyn_tomato_skin_merged_FOOD_atlas_24 | depth 5 mm | 1 | 194.4 |  |
| needle:rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (head) | depth 5 mm | 1 | 270 |  |
| prop_prop | high | obj:noodles | obj:plating_spider | dyn_noodles_cooked_merged_FOOD_atlas_13 / dyn_spider_merged_MAT_atlas_2 | depth 5 mm | 1 | 312 |  |
| rat_prop | high | obj:wok_eggs | rat:scallion_cut | scrambled_egg / scallion_cut (thighL) | depth 5 mm | 1 | 346 |  |
| rat_prop | high | obj:egg_3 | rat:porter_b | egg_whole / porter_b (tail_11) | depth 5 mm | 1 | 370 |  |
| rat_prop | high | obj:dish_whites | rat:chopper | dish_whites / chopper (tail_08) | depth 5 mm | 1 | 400 |  |
| poke:held_vs_surface | high | obj:ice_bath | obj:pot | prop_ice_bath_merged_MAT_atlas_2 / prop_pot_merged_MAT_atlas_2 | depth 5 mm | 2 | 50.4-51 |  |
| rat_prop | high | obj:skins_1 | rat:noodle_cook | dyn_tomato_skin_merged_FOOD_atlas_24 / noodle_cook (head) | depth 5 mm | 1 | 522 |  |
| poke:prop_prop | high | kitchen | obj:tomato_2 | kitchen_cabinets / tom_blanched_skin | depth 5 mm | 1 | 157.5 |  |
| rat_prop | high | prop:prop_scallion_dishes | rat:scallion_wash | prop_scallion_dishes_merged_MAT_atlas_2 / scallion_wash (footR) | depth 4 mm | 3 | 60,64-66 |  |
| rat_prop | high | misc:letterboard | rat:noodle_cook | ? / noodle_cook (thighL) | depth 5 mm | 1 | 42 |  |
| rat_prop | high | prop:prop_scallion_board | rat:peeler_1 | scallion_board / peeler_1 (footR) | depth 5 mm | 1 | 516 |  |
| held_vs_surface | high | obj:plate_egg | prop:stand_chef | plate_egg / stand_chef_merged_MAT_atlas_2 | depth 5 mm | 2 | 340,390 |  |
| rat_rat | high | rat:blancher | rat:plater | blancher / plater (tail_05/thighL) | depth 5 mm | 1 | 192 |  |
| held_vs_surface | high | obj:egg_bowl | obj:plate_egg | egg_bowl / plate_egg | depth 5 mm | 1 | 318 |  |
| prop_prop | high | obj:noodles | prop:stand_porters_group | dyn_noodles_cooked_merged_FOOD_atlas_13 / stand_porter_a_merged_MAT_atlas_2 | depth 5 mm | 1 | 398 |  |
| rat_prop | high | obj:recipe_card | rat:blancher | recipe_card / blancher (chest) | depth 5 mm | 1 | 20 |  |
| rat_prop | high | prop:prop_mug | rat:porter_b | prop_mug_merged_MAT_atlas_2 / porter_b (thighR) | depth 5 mm | 1 | 290 |  |
| rat_prop | high | obj:skins_3 | rat:porter_b | dyn_tomato_skin_merged_FOOD_atlas_24 / porter_b (finger_4_02L) | depth 5 mm | 1 | 528 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:scorer | tom_peeled_flesh / scorer (tail_03) | depth 5 mm | 1 | 197 |  |
| rat_prop | high | prop:prop_scallion_dishes | rat:porter_a | prop_scallion_dishes_merged_MAT_atlas_2 / porter_a (footL) | depth 5 mm | 1 | 374 |  |
| held_vs_surface | high | kitchen | obj:scallion_knife | kitchen_counter / dyn_knife_merged_MAT_atlas_2 | depth 4 mm | 1 | 60 |  |
| rat_prop | high | obj:sponge | rat:porter_a | dyn_sponge_merged_MAT_atlas_2 / porter_a (tail_05) | depth 4 mm | 1 | 252 |  |
| rat_prop | high | obj:egg_1 | rat:porter_b | egg_whole / porter_b (tail_08) | depth 4 mm | 1 | 370 |  |
| rat_prop | high | prop:prop_garlic | rat:noodle_cook | prop_garlic_merged_FOOD_atlas_6 / noodle_cook (head) | depth 4 mm | 1 | 496 |  |
| held_vs_surface | high | obj:recipe_card | obj:tomato_2 | recipe_card / tom_scored_skin | depth 4 mm | 1 | 80 |  |
| held_vs_surface | high | obj:ice_bath | obj:pot | prop_ice_bath_merged_MAT_atlas_2 / prop_pot_merged_MAT_atlas_2 | depth 4 mm | 1 | 358 |  |
| poke:rat_prop | high | prop:prop_board | rat:cracker_2 | prop_board_merged_MAT_atlas_2 / cracker_2 (tail_13) | depth 4 mm | 1 | 155.4 |  |
| rat_prop | high | obj:noodles | rat:scallion_cut | noodles / scallion_cut (tail_11) | depth 4 mm | 1 | 8 |  |
| rat_prop | high | obj:wok_spoon | rat:scallion_cut | spoon / scallion_cut (footR) | depth 4 mm | 1 | 326 |  |
| no_support | high | rat:porter_a |  |  |  | 4 | 2-4,256,276 |  |
| no_support | high | rat:porter_b |  |  |  | 1 | 4 |  |
| no_support | high | rat:noodle_cook |  |  |  | 1 | 60 |  |
| no_support | high | rat:peeler_1 |  |  |  | 1 | 66 |  |
| no_support | high | rat:scorer |  |  |  | 1 | 108 |  |
| no_support | high | rat:blancher |  |  |  | 1 | 112 |  |
| rat_stacked | high | rat:taster | rat:cracker_1 |  | dist 0.0309 m | 1 | 318 |  |
| no_support | high | rat:scallion_wash |  |  |  | 1 | 512 |  |
| no_support | high | rat:scallion_cut |  |  |  | 1 | 560 |  |
| static_prop_prop | high | kitchen | prop:prop_shelf_dressing | kitchen_cabinets / prop_shelf_dressing_merged_FOOD_atlas_ds_8 | depth 18 mm | 3 | 0 |  |
| static_prop_prop | high | kitchen | prop:prop_basil | kitchen_wall / prop_basil_merged_FOOD_atlas_ds_8 | depth 12 mm | 2 | 0 |  |
| static_prop_prop | high | kitchen | prop:prop_rainwear | kitchen_wall / prop_rainwear_merged_MAT_atlas_2 | depth 12 mm | 1 | 0 |  |
| prop_prop | verify | kitchen | obj:egg_1 | compost_bin_lid / egg_whole | depth 13 mm | 38 | 524-598 |  |
| prop_prop | verify | kitchen | obj:egg_2 | compost_bin_lid / egg_whole | depth 13 mm | 38 | 524-598 |  |
| prop_prop | verify | kitchen | obj:egg_3 | compost_bin_lid / egg_whole | depth 13 mm | 38 | 524-598 |  |
| prop_prop | verify | kitchen | obj:egg_4 | compost_bin_lid / egg_whole | depth 13 mm | 38 | 524-598 |  |
| rat_overlap | high | rat:blancher | rat:chopper |  | dist 0.0307 m | 1 | 40 |  |
| rat_overlap | high | rat:taster | rat:chopper |  | dist 0.0345 m | 1 | 84 |  |
| rat_overlap | high | rat:scorer | rat:blancher |  | dist 0.0145 m | 1 | 88 |  |
| rat_overlap | high | rat:chef | rat:chopper |  | dist 0.0312 m | 1 | 408 |  |
| rat_overlap | high | rat:taster | rat:cracker_1 |  | dist 0.0369 m | 1 | 408 |  |
| rat_overlap | high | rat:seasoner | rat:plater |  | dist 0.0338 m | 1 | 464 |  |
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
- prop_prop obj:egg_2 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (147)
- prop_prop obj:egg_1 / obj:egg_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (210)
- prop_prop obj:egg_2 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (197)
- prop_prop obj:egg_2 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (147)
- prop_prop obj:tomato_1 / obj:tomato_2: director: tomato wedges (and egg) overlapping inside the wok (contents of one vessel, 2026-12-14) (149)
- prop_prop obj:tomato_1 / obj:tomato_3: director: tomato wedges (and egg) overlapping inside the wok (contents of one vessel, 2026-12-14) (149)
- prop_prop obj:egg_3 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (147)
- prop_prop obj:egg_1 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (147)
- prop_prop obj:egg_2 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (147)
- prop_prop obj:egg_1 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (147)
- needle:prop_prop obj:egg_2 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_3 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (147)
- needle:prop_prop obj:egg_1 / obj:egg_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- needle:prop_prop obj:egg_2 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- poke:prop_prop obj:egg_1 / obj:egg_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (30)
- poke:prop_prop obj:egg_2 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (30)
- needle:prop_prop obj:egg_2 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_1 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (147)
- prop_prop obj:egg_1 / obj:egg_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (223)
- prop_prop obj:egg_2 / obj:egg_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (210)
- prop_prop obj:egg_3 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (197)
- needle:prop_prop obj:egg_3 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_3 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (147)
- needle:prop_prop obj:egg_1 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- needle:prop_prop obj:egg_2 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_4 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (147)
- needle:prop_prop obj:egg_1 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_1 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (197)
- rat_rat rat:chef / rat:taster: director: authored station pose, reared over the work (2026-12-14, 54e3f8b); window-scoped: chef x taster stir/fold crew pair on the crate (9)
- prop_prop obj:skins_1 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (185)
- needle:prop_prop obj:egg_3 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_4 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (147)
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
