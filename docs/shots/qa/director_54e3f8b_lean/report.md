# QA audit: director_54e3f8b_lean

- commit: `54e3f8b HEAD`, quality=low, every 2 s over 0-560 s, cams default,counter; runtime 513 s
- **FAIL**: 719 open issue groups (obj_float 2, prop_prop 55, rat_prop 287, flicker 1, poke:prop_prop 16, needle:rat_float 1, needle:obj_float 1, needle:prop_prop 7, poke:obj_float 1, rat_float 17, held_vs_surface 74, rat_sunk 31, poke:rat_prop 42, rat_rat 67, held_vs_holder 48, poke:rat_float 1, poke:rat_sunk 3, needle:rat_prop 6, poke:held_vs_surface 11, needle:rat_rat 2, poke:held_vs_holder 6, needle:held_vs_surface 3, poke:rat_rat 4, needle:rat_sunk 1, obj_no_support 4, needle:held_vs_holder 1, no_support 7, rat_stacked 2, poke:no_support 1, static_prop_prop 3, rat_overlap 3, poke:audit_stale_skin 5, needle:audit_stale_skin 5, zfight_hint 1); 50 allowlisted
- director warnings: 0; page errors: 0
- scenarios (§25f): needle drop at t=252, 65 samples through the break (issues tagged scenario); pokes cracker_2x1@149 platerx1@144 scallion_washx1@154 porter_bx1@47 porter_ax1@160 scorerx1@167 cracker_1x4@178
- budget (§25a, default quality = low, 1280x800, default cam): **7.46 MB** transferred (uncompressed local server; limit 5), **265** draw calls (150), **54** programs (30), **391614** triangles (300k) → FAIL: transfer 7.46 MB > 5; draw calls 265 > 150; programs 54 > 30; triangles 391614 > 300k
  - load: [load] ms since kitchen start {"kitchen":133,"environment":173,"sky+rain+reflection":384,"posters":524,"props":657,"lean":671,"compileRoom":709,"firstRoomFrame":2045,"rats":8000,"fx":8019,"dance":8098,"compileCast":8143,"firstFrames":26448}
  - biggest: rat_anims.glb 1.45, props_lean.glb 1.31, kitchen_lean.glb 1.25, rat_dances.glb 0.69, three.core.js 0.21, rat.glb 0.17, near.webp 0.14, animation.collision.bin 0.13
- contact sheets: [default 0-152](sheet_default_01.jpg) · [default 160-312](sheet_default_02.jpg) · [default 320-472](sheet_default_03.jpg) · [default 480-552](sheet_default_04.jpg) · [counter 0-152](sheet_counter_01.jpg) · [counter 160-312](sheet_counter_02.jpg) · [counter 320-472](sheet_counter_03.jpg) · [counter 480-552](sheet_counter_04.jpg)

## Visible episodes (what a viewer sees at the default/counter camera): 777 (plus 564 hidden ones ≥ 1 cm, 1724 episodes in all)

An episode is one continuous run of one issue. Score = visible depth (mm) × √(visible seconds). Crop = that camera at the worst visible sample (magenta ring on the seam).

| # | kind | a | b | t | visible s / total s | depth | cams | where (bone) | crop |
|---|---|---|---|---|---|---|---|---|---|
| 1 | prop_prop | obj:egg_bowl | obj:plating_spider | 0-250 | 252 / 252 | 19 mm | default | egg_bowl / spider_basket | [crop](episodes/01_prop_prop_obj-egg_bowl_obj-plating_spider_t250.jpg) |
| 2 | rat_float | rat:blancher | kitchen | 10-10 | 2 / 2 | 100 mm | default,counter |  / kitchen_counter | [crop](episodes/02_rat_float_rat-blancher_kitchen_t10.jpg) |
| 3 | rat_prop | obj:bowl_3 | rat:porter_b | 262-280 | 12 / 20 | 39 mm | default,counter | bowl_3 / porter_b (ear_01L) | [crop](episodes/03_rat_prop_obj-bowl_3_rat-porter_b_t272.jpg) |
| 4 | rat_float | rat:peeler_2 | kitchen | 506-506 | 2 / 2 | 96 mm | default,counter |  / kitchen_cabinets | [crop](episodes/04_rat_float_rat-peeler_2_kitchen_t506.jpg) |
| 5 | rat_float | rat:chopper | kitchen | 96-96 | 2 / 2 | 94 mm | default,counter |  / kitchen_counter | [crop](episodes/05_rat_float_rat-chopper_kitchen_t96.jpg) |
| 6 | rat_float | rat:peeler_1 | kitchen | 72-72 | 2 / 2 | 90 mm | default |  / kitchen_cabinets | [crop](episodes/06_rat_float_rat-peeler_1_kitchen_t72.jpg) |
| 7 | rat_float | rat:blancher | kitchen | 52-62 | 4 / 12 | 62 mm | default |  / kitchen_counter | [crop](episodes/07_rat_float_rat-blancher_kitchen_t52.jpg) |
| 8 | rat_float | rat:blancher | kitchen | 84-88 | 6 / 6 | 51 mm | default |  / kitchen_cabinets | [crop](episodes/08_rat_float_rat-blancher_kitchen_t88.jpg) |
| 9 | poke:prop_prop | obj:egg_bowl | obj:plating_spider | 144.4-170.5 | 40 / 28.1 | 19 mm | default | egg_bowl / spider_basket | [crop](episodes/09_poke-prop_prop_obj-egg_bowl_obj-plating_spider_t170.5.jpg) |
| 10 | needle:rat_prop | obj:oil_dish | rat:blancher | 286-310 | 22 / 26 | 26 mm | default | oil_dish / blancher (head) | [crop](episodes/10_needle-rat_prop_obj-oil_dish_rat-blancher_t310.jpg) |
| 11 | rat_prop | misc:letterboard | rat:chopper | 118-250 | 134 / 134 | 10 mm | default,counter | ? / chopper (footR) | [crop](episodes/11_rat_prop_misc-letterboard_rat-chopper_t220.jpg) |
| 12 | rat_rat | rat:scallion_cut | rat:seasoner | 506-520 | 16 / 16 | 29 mm | default,counter | scallion_cut / seasoner (thighL/hips) | [crop](episodes/12_rat_rat_rat-scallion_cut_rat-seasoner_t508.jpg) |
| 13 | rat_prop | obj:bowl_3 | rat:porter_b | 300-304 | 4 / 6 | 50 mm | default | bowl_3 / porter_b (finger_4_02R) | [crop](episodes/13_rat_prop_obj-bowl_3_rat-porter_b_t304.jpg) |
| 14 | rat_float | rat:noodle_cook | kitchen | 44-44 | 2 / 2 | 68 mm | default |  / kitchen_counter | [crop](episodes/14_rat_float_rat-noodle_cook_kitchen_t44.jpg) |
| 15 | rat_prop | obj:plating_spider | rat:cracker_1 | 470-498 | 30 / 30 | 17 mm | default | dyn_spider_merged_MAT_atlas_2 / cracker_1 (spine_01) | [crop](episodes/15_rat_prop_obj-plating_spider_rat-cracker_1_t494.jpg) |
| 16 | rat_prop | obj:bowl_1 | rat:chef | 480-484 | 4 / 6 | 46 mm | default | bowl_1 / chef (thighL) | [crop](episodes/16_rat_prop_obj-bowl_1_rat-chef_t480.jpg) |
| 17 | rat_prop | obj:plating_spider | rat:plater | 472-498 | 26 / 28 | 18 mm | default,counter | spider_basket / plater (forearmL) | [crop](episodes/17_rat_prop_obj-plating_spider_rat-plater_t480.jpg) |
| 18 | rat_rat | rat:cracker_1 | rat:scallion_cut | 398-408 | 10 / 12 | 28 mm | default | cracker_1 / scallion_cut (spine_01/ear_01R) | [crop](episodes/18_rat_rat_rat-cracker_1_rat-scallion_cut_t400.jpg) |
| 19 | poke:prop_prop | obj:egg_bowl | obj:plating_spider | 178.4-184.5 | 20 / 8.1 | 19 mm | default | egg_bowl / spider_basket | [crop](episodes/19_poke-prop_prop_obj-egg_bowl_obj-plating_spider_t184.5.jpg) |
| 20 | held_vs_surface | obj:chopsticks | obj:plating_spider | 160-168 | 10 / 10 | 26 mm | default | dyn_chopsticks_b / spider_basket | [crop](episodes/20_held_vs_surface_obj-chopsticks_obj-plating_spider_t162.jpg) |
| 21 | rat_sunk | rat:scorer | misc:letterboard | 290-290 | 2 / 2 | 57 mm | counter |  |  |
| 22 | poke:rat_prop | obj:wok_spoon | rat:peeler_2 | 151.5-157.5 | 12 / 8 | 23 mm | default,counter | spoon / peeler_2 (hips) |  |
| 23 | rat_prop | obj:bowl_1 | rat:scallion_cut | 420-422 | 4 / 4 | 40 mm | default | bowl_1 / scallion_cut (tail_01) |  |
| 24 | rat_prop | obj:bowl_3 | rat:porter_b | 286-288 | 4 / 4 | 39 mm | default | bowl_3 / porter_b (ear_01L) |  |
| 25 | rat_prop | obj:carton | rat:cracker_1 | 410-466 | 58 / 58 | 10 mm | default,counter | carton / cracker_1 (thighR) |  |
| 26 | poke:held_vs_surface | obj:chopsticks | obj:plating_spider | 160.4-168 | 8 / 9.6 | 26 mm | default | dyn_chopsticks_a / spider_basket |  |
| 27 | rat_prop | obj:bowl_1 | rat:plater | 380-386 | 2 / 8 | 50 mm | default | bowl_1 / plater (head) |  |
| 28 | rat_prop | obj:bowl_2 | rat:plater | 462-462 | 2 / 2 | 50 mm | default | bowl_2 / plater (head) |  |
| 29 | rat_rat | rat:cracker_1 | rat:taster | 400-408 | 10 / 10 | 22 mm | default | cracker_1 / taster (hips/ear_01L) |  |
| 30 | rat_prop | obj:bowl_3 | rat:scallion_cut | 470-470 | 2 / 2 | 50 mm | default | bowl_3 / scallion_cut (shinR) |  |
| 31 | rat_float | rat:plater | obj:plate_egg | 428-428 | 2 / 2 | 48 mm | default |  |  |
| 32 | rat_sunk | rat:porter_b | kitchen | 322-322 | 2 / 2 | 48 mm | default |  / kitchen_cabinets |  |
| 33 | rat_sunk | rat:plater | kitchen | 442-442 | 2 / 2 | 48 mm | default,counter |  / kitchen_cabinets |  |
| 34 | rat_float | rat:scorer | kitchen | 116-116 | 2 / 2 | 47 mm | default |  / kitchen_cabinets |  |
| 35 | poke:rat_prop | obj:skins_1 | rat:peeler_2 | 180-184.5 | 14 / 6.5 | 18 mm | default,counter | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (hips) |  |
| 36 | rat_prop | prop:prop_serving_plate | rat:chef | 390-404 | 16 / 16 | 16 mm | default | prop_serving_plate_merged_MAT_atlas_2 / chef (shinL) |  |
| 37 | rat_prop | obj:bowl_1 | rat:chef | 472-472 | 2 / 2 | 45 mm | default | bowl_1 / chef (head) |  |
| 38 | held_vs_surface | kitchen | obj:knife | 254-258 | 4 / 6 | 31 mm | default | kitchen_counter / dyn_knife_merged_MAT_atlas_2 |  |
| 39 | poke:rat_prop | misc:letterboard | rat:chopper | 144.4-170.5 | 40 / 28.1 | 10 mm | default,counter | ? / chopper (footR) |  |
| 40 | held_vs_holder | obj:bowl_2 | rat:porter_b | 494-500 | 6 / 8 | 25 mm | default,counter | bowl_2 / porter_b (finger_3_02L) |  |

## All issue groups (by sample)

Depth = how far one mesh's vertices sit inside the other (BVH closest point + face normal); resting contacts are < 4 mm. `t` is cycle time (open `/kitchen.html?t=<t>`).

`conf=verify`: one side is a merged dressing/room mesh (not a closed solid), so check the close-up before acting.

| kind | conf | a | b | meshes (bone) | worst | samples | t ranges | shot |
|---|---|---|---|---|---|---|---|---|
| obj_float | high | obj:salt |  |  | gap 44 mm | 272 | 0-136,154-558 |  |
| prop_prop | high | obj:bowl_1 | prop:prop_dish_rack | bowl_1 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 149 | 0-250,514-558 |  |
| prop_prop | high | obj:bowl_2 | prop:prop_dish_rack | bowl_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 34 mm | 159 | 0-260,504-558 |  |
| prop_prop | high | obj:bowl_3 | prop:prop_dish_rack | bowl_3 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 143 | 0-260,536-558 |  |
| rat_prop | high | prop:prop_kettle | rat:blancher | prop_kettle_merged_MAT_atlas_2 / blancher (tail_01) | depth 50 mm | 102 | 14-18,82,88,124-130,162-172,204-212,218-… |  |
| flicker |  | cam:default | live |  | 1 outliers | 1 | 300 |  |
| rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (forearmR) | depth 32 mm | 110 | 10-12,16-18,24,44-50,54-62,66-70,76,82-8… |  |
| rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (ear_01L) | depth 32 mm | 116 | 6,10-18,64-90,96-98,114-122,132-134,152-… |  |
| prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_blanched_skin | depth 32 mm | 132 | 168-170,202,302-558 |  |
| prop_prop | high | obj:bowl_1 | obj:towel | bowl_1 / towel | depth 32 mm | 149 | 0-250,514-558 |  |
| prop_prop | high | kitchen | obj:spider | kitchen_cabinets / spider_basket | depth 31 mm | 227 | 0-78,86-90,120,128,158,168-170,202-558 |  |
| rat_prop | high | kitchen | rat:peeler_1 | kitchen_cabinets / peeler_1 (ear_01L) | depth 32 mm | 44 | 18,58-64,76,86-88,94,102,124-128,134,142… |  |
| poke:prop_prop | high | obj:bowl_1 | prop:prop_dish_rack | bowl_1 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 34 | 47.4-50.5,144.4-157.5,160.4-163.5,167.4-… |  |
| poke:prop_prop | high | obj:bowl_2 | prop:prop_dish_rack | bowl_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 34 mm | 34 | 47.4-50.5,144.4-157.5,160.4-163.5,167.4-… |  |
| poke:prop_prop | high | obj:bowl_3 | prop:prop_dish_rack | bowl_3 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 34 | 47.4-50.5,144.4-157.5,160.4-163.5,167.4-… |  |
| rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (head) | depth 28 mm | 116 | 2-4,16-18,70-292 |  |
| rat_prop | high | kitchen | rat:chopper | kitchen_counter / chopper (forearmL) | depth 27 mm | 53 | 12,34,48-56,62-70,90,94,132,140,148-150,… |  |
| needle:rat_float | high | rat:porter_b | prop:prop_scallion_board |  / scallion_board | gap 50 mm | 31 | 252-312 |  |
| needle:obj_float | high | obj:salt |  |  | gap 44 mm | 31 | 252-312 |  |
| needle:prop_prop | high | obj:bowl_2 | prop:prop_dish_rack | bowl_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 34 mm | 31 | 252-312 |  |
| needle:prop_prop | high | obj:bowl_3 | prop:prop_dish_rack | bowl_3 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 31 | 252-312 |  |
| poke:prop_prop | high | obj:bowl_1 | obj:towel | bowl_1 / towel | depth 32 mm | 34 | 47.4-50.5,144.4-157.5,160.4-163.5,167.4-… |  |
| poke:obj_float | high | obj:salt |  |  | gap 44 mm | 26 | 47.4-50.5,154.4-157.5,160.4-163.5,167.4-… |  |
| rat_prop | high | kitchen | rat:scallion_wash | kitchen_counter / scallion_wash (tail_01) | depth 30 mm | 33 | 4,12,26,70,100,116-118,144,158-160,168-1… |  |
| needle:prop_prop | high | kitchen | obj:spider | kitchen_cabinets / spider_basket | depth 31 mm | 31 | 252-312 |  |
| rat_prop | high | obj:bowl_2 | rat:porter_b | bowl_2 / porter_b (ear_01L) | depth 44 mm | 20 | 266-304 |  |
| rat_float | high | rat:blancher | kitchen |  / kitchen_counter | gap 100 mm | 18 | 4,10,32,52-54,58-62,84-88,122-126,132,16… |  |
| rat_prop | high | prop:stand_chef | rat:chopper | stand_chef_merged_MAT_atlas_2 / chopper (spine_01) | depth 22 mm | 77 | 300-302,306-310,314-342,346-398,404-408,… |  |
| obj_float | high | obj:scallions |  |  | gap 46 mm | 15 | 0-14,26-38 |  |
| rat_prop | high | obj:bowl_3 | rat:porter_b | bowl_3 / porter_b (finger_4_02R) | depth 50 mm | 14 | 262-266,270-274,278-280,286-288,294,300,… |  |
| rat_prop | high | kitchen | rat:plater | kitchen_counter / plater (upper_armL) | depth 21 mm | 51 | 18,24-28,34-36,48-50,70,78,118,132-134,1… |  |
| rat_prop | high | kitchen | rat:seasoner | kitchen_counter / seasoner (finger_1_02R) | depth 20 mm | 65 | 2,10-12,18,24-28,36,44-46,52,60-62,76,96… |  |
| held_vs_surface | high | kitchen | obj:spider | kitchen_cabinets / dyn_spider_merged_MAT_atlas_2 | depth 32 mm | 15 | 84,94-96,114,130-136,152,156,166,176-178… |  |
| rat_prop | high | kitchen | rat:peeler_2 | kitchen_counter / peeler_2 (forearmL) | depth 26 mm | 32 | 16-18,94,100-102,140,144,184,188,208,216… |  |
| prop_prop | high | obj:egg_bowl | obj:plating_spider | egg_bowl / spider_basket | depth 19 mm | 126 | 0-250 |  |
| rat_float | high | rat:porter_a | kitchen |  / kitchen_room | gap 260 mm | 8 | 8-12,20,312-314,318,472 |  |
| prop_prop | high | obj:tomato_1 | prop:prop_kettle | tom_scored_skin / prop_kettle_merged_MAT_atlas_2 | depth 50 mm | 8 | 72-84,120 |  |
| rat_prop | high | kitchen | rat:porter_a | kitchen_counter / porter_a (thighL) | depth 19 mm | 68 | 2,6-12,24-26,30-32,38,58-60,64-66,72-74,… |  |
| rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (hips) | depth 19 mm | 81 | 22,26-30,34-42,46-48,54,58-62,68-72,76-8… |  |
| rat_float | high | rat:porter_b | kitchen |  / kitchen_room | gap 260 mm | 7 | 6-14,248,348 |  |
| rat_sunk | high | rat:blancher | kitchen |  / kitchen_cabinets | depth 53 mm | 7 | 82,90,96,118,134,194,202 |  |
| rat_prop | high | prop:prop_kettle | rat:chopper | prop_kettle_merged_MAT_atlas_2 / chopper (thighL) | depth 50 mm | 7 | 88-92,110-116 |  |
| poke:rat_prop | high | prop:prop_kettle | rat:blancher | prop_kettle_merged_MAT_atlas_2 / blancher (spine_02) | depth 50 mm | 7 | 161-163.5,167.4-170.5 |  |
| rat_rat | high | rat:porter_a | rat:porter_b | porter_a / porter_b (hips/head) | depth 30 mm | 17 | 2-12,308,534-538,542-546,550-554,558 |  |
| rat_float | high | rat:scallion_wash | kitchen |  / kitchen_counter | gap 374 mm | 6 | 30-38,56 |  |
| poke:rat_prop | high | kitchen | rat:peeler_1 | kitchen_cabinets / peeler_1 (ear_01L) | depth 30 mm | 15 | 144.4,149.4,151.5,157.5,161-163.5,168,17… |  |
| rat_prop | high | obj:bowl_1 | rat:noodle_cook | bowl_1 / noodle_cook (hips) | depth 45 mm | 5 | 6,14-18,488 |  |
| held_vs_surface | high | obj:pot | prop:prop_kettle | prop_pot_merged_MAT_atlas_2 / prop_kettle_merged_MAT_atlas_2 | depth 50 mm | 5 | 54-56,316-320 |  |
| rat_prop | high | obj:bowl_1 | rat:scallion_cut | bowl_1 / scallion_cut (thighL) | depth 40 mm | 5 | 252,352,420-422,430 |  |
| held_vs_holder | high | obj:bowl_2 | rat:porter_b | bowl_2 / porter_b (ear_01R) | depth 33 mm | 6 | 262-264,494-500 |  |
| rat_rat | high | rat:cracker_1 | rat:scallion_cut | cracker_1 / scallion_cut (spine_01/ear_01R) | depth 28 mm | 19 | 300-310,338,354,360,372,376-378,390-392,… |  |
| rat_float | high | rat:peeler_1 | kitchen |  / kitchen_cabinets | gap 90 mm | 4 | 56,72,166,206 |  |
| rat_sunk | high | rat:blancher | obj:pot |  / prop_pot_merged_MAT_atlas_2 | depth 46 mm | 4 | 116,154,176,196 |  |
| held_vs_surface | high | obj:spider | prop:prop_kettle | dyn_spider_merged_MAT_atlas_2 / prop_kettle_merged_MAT_atlas_2 | depth 37 mm | 4 | 126,162-166 |  |
| rat_prop | high | obj:bowl_3 | rat:porter_a | bowl_3 / porter_a (tail_01) | depth 48 mm | 4 | 332,472,504,530 |  |
| rat_prop | high | obj:bowl_1 | rat:plater | bowl_1 / plater (head) | depth 50 mm | 4 | 360,380,384-386 |  |
| held_vs_surface | high | kitchen | obj:wok_spoon | kitchen_counter / spoon | depth 40 mm | 4 | 398-404 |  |
| rat_prop | high | obj:bowl_1 | rat:chef | bowl_1 / chef (forearmL) | depth 46 mm | 4 | 472,480-484 |  |
| rat_prop | high | prop:prop_kettle | rat:peeler_2 | prop_kettle_merged_MAT_atlas_2 / peeler_2 (spine_01) | depth 50 mm | 3 | 68-72 |  |
| rat_float | high | rat:peeler_2 | kitchen |  / kitchen_cabinets | gap 96 mm | 3 | 70-72,506 |  |
| rat_float | high | rat:chopper | kitchen |  / kitchen_counter | gap 94 mm | 3 | 96,110-112 |  |
| held_vs_holder | high | obj:bowl_1 | rat:porter_b | bowl_1 / porter_b (ear_01R) | depth 50 mm | 3 | 252-256 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:porter_a | stand_noodle_cook_body / porter_a (tail_01) | depth 34 mm | 3 | 310-314 |  |
| rat_sunk | high | rat:cracker_2 | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 38 mm | 2 | 26,132 |  |
| held_vs_surface | high | obj:bowl_3 | obj:pot | bowl_3 / prop_pot_merged_MAT_atlas_2 | depth 38 mm | 2 | 26-28 |  |
| rat_float | high | rat:noodle_cook | kitchen |  / kitchen_counter | gap 73 mm | 2 | 28,44 |  |
| held_vs_surface | high | obj:tomato_2 | prop:prop_kettle | tom_scored_skin / prop_kettle_merged_MAT_atlas_2 | depth 42 mm | 2 | 88-90 |  |
| rat_float | high | rat:scorer | kitchen |  / kitchen_cabinets | gap 47 mm | 2 | 106,116 |  |
| held_vs_surface | high | kitchen | obj:tomato_3 | kitchen_counter / tom_peeled_flesh | depth 39 mm | 2 | 108,240 |  |
| rat_sunk | high | rat:peeler_1 | obj:ice_bath |  / prop_ice_bath_merged_ICE_cubes | depth 52 mm | 2 | 130,208 |  |
| rat_float | high | rat:plater | kitchen |  / kitchen_cabinets | gap 39 mm | 2 | 364,470 |  |
| rat_sunk | high | rat:plater | kitchen |  / kitchen_cabinets | depth 48 mm | 2 | 416,442 |  |
| rat_prop | high | obj:bowl_3 | rat:scallion_cut | bowl_3 / scallion_cut (shinR) | depth 50 mm | 2 | 470,522 |  |
| poke:rat_float | high | rat:blancher | kitchen |  / kitchen_cabinets | gap 51 mm | 2 | 152.5,168 |  |
| rat_sunk | high | rat:chopper | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 38 mm | 1 | 2 |  |
| rat_sunk | high | rat:scorer | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 38 mm | 1 | 6 |  |
| rat_prop | high | obj:bowl_2 | rat:noodle_cook | bowl_2 / noodle_cook (tail_13) | depth 36 mm | 1 | 6 |  |
| rat_prop | high | obj:bowl_3 | rat:noodle_cook | bowl_3 / noodle_cook (tail_11) | depth 39 mm | 1 | 6 |  |
| rat_float | high | rat:porter_b | prop:prop_cookbooks |  / prop_cookbooks_merged_MAT_atlas_2 | gap 52 mm | 1 | 18 |  |
| rat_sunk | high | rat:chopper | obj:tomato_3 |  / tom_scored_skin | depth 50 mm | 1 | 46 |  |
| held_vs_surface | high | obj:tomato_1 | prop:prop_kettle | tom_scored_skin / prop_kettle_merged_MAT_atlas_2 | depth 50 mm | 1 | 70 |  |
| rat_sunk | high | rat:peeler_2 | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 38 mm | 1 | 162 |  |
| rat_float | high | rat:porter_b | prop:prop_scallion_board |  / scallion_board | gap 50 mm | 1 | 252 |  |
| held_vs_surface | high | obj:bowl_2 | obj:bowl_3 | bowl_2 / bowl_3 | depth 45 mm | 1 | 268 |  |
| rat_sunk | high | rat:scorer | misc:letterboard |  | depth 57 mm | 1 | 290 |  |
| rat_prop | high | prop:prop_kettle | rat:porter_a | prop_kettle_merged_MAT_atlas_2 / porter_a (upper_armR) | depth 50 mm | 1 | 318 |  |
| rat_sunk | high | rat:porter_b | kitchen |  / kitchen_cabinets | depth 48 mm | 1 | 322 |  |
| rat_prop | high | obj:bowl_1 | rat:porter_a | bowl_1 / porter_a (thighR) | depth 47 mm | 1 | 328 |  |
| rat_float | high | rat:porter_b | obj:compost |  / compost_contents | gap 45 mm | 1 | 336 |  |
| rat_float | high | rat:porter_b | prop:prop_fruit_bowl |  / prop_fruit_bowl_merged_MAT_atlas_2 | gap 50 mm | 1 | 342 |  |
| rat_prop | high | obj:bowl_3 | rat:plater | bowl_3 / plater (ear_01R) | depth 32 mm | 5 | 368-370,396,414,456 |  |
| held_vs_surface | high | obj:bowl_3 | obj:colander | bowl_3 / colander_body | depth 50 mm | 1 | 396 |  |
| rat_float | high | rat:plater | obj:plate_egg |  | gap 48 mm | 1 | 428 |  |
| rat_prop | high | obj:bowl_2 | rat:plater | bowl_2 / plater (head) | depth 50 mm | 1 | 462 |  |
| rat_sunk | high | rat:seasoner | obj:bowl_2 |  | depth 49 mm | 1 | 470 |  |
| rat_sunk | high | rat:peeler_2 | misc:letterboard |  | depth 56 mm | 1 | 488 |  |
| rat_sunk | high | rat:porter_a | misc:letterboard |  | depth 58 mm | 1 | 488 |  |
| rat_sunk | high | rat:scallion_wash | kitchen |  / kitchen_counter | depth 41 mm | 1 | 490 |  |
| rat_sunk | high | rat:porter_b | obj:carton |  | depth 35 mm | 1 | 492 |  |
| rat_sunk | high | rat:cracker_2 | obj:bowl_3 |  | depth 43 mm | 1 | 500 |  |
| poke:rat_sunk | high | rat:blancher | obj:pot |  / prop_pot_merged_MAT_atlas_2 | depth 44 mm | 1 | 154.4 |  |
| held_vs_holder | high | obj:bowl_3 | rat:porter_b | bowl_3 / porter_b (ear_01R) | depth 33 mm | 1 | 268 |  |
| poke:prop_prop | high | kitchen | obj:spider | kitchen_cabinets / spider_basket | depth 31 mm | 9 | 47.4-50.5,157.5,167.4-170.5 |  |
| rat_sunk | high | rat:scallion_cut | obj:bowl_3 |  / fill | depth 33 mm | 1 | 470 |  |
| rat_prop | high | obj:plating_spider | rat:cracker_1 | spider_basket / cracker_1 (finger_3_02R) | depth 26 mm | 22 | 42-44,68,94,120,124,158,470-498 |  |
| rat_prop | high | prop:stand_blancher | rat:blancher | stand_blancher_body / blancher (toeL) | depth 31 mm | 6 | 98-100,112,136-138,178 |  |
| prop_prop | high | kitchen | obj:tomato_1 | kitchen_cabinets / tom_scored_skin | depth 32 mm | 4 | 86-90,120 |  |
| poke:prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_scored_skin | depth 32 mm | 4 | 167.4-170.5 |  |
| poke:rat_prop | high | prop:prop_kettle | rat:peeler_1 | prop_kettle_merged_MAT_atlas_2 / peeler_1 (ear_01R) | depth 32 mm | 2 | 160.4-161 |  |
| rat_prop | high | obj:oil_dish | rat:cracker_1 | oil_dish / cracker_1 (head) | depth 24 mm | 25 | 312-320,326-328,334-338,344,348-350,356-… |  |
| held_vs_surface | high | obj:bowl_1 | obj:egg_bowl | bowl_1 / egg_bowl | depth 32 mm | 1 | 298 |  |
| held_vs_surface | high | kitchen | obj:knife | kitchen_counter / dyn_knife_merged_MAT_atlas_2 | depth 31 mm | 3 | 254-258 |  |
| prop_prop | high | kitchen | obj:tomato_2 | kitchen_cabinets / tom_scored_skin | depth 32 mm | 2 | 128,158 |  |
| rat_prop | high | obj:bowl_2 | rat:scallion_cut | bowl_2 / scallion_cut (thighL) | depth 32 mm | 2 | 442-444 |  |
| rat_prop | high | prop:prop_kettle | rat:scorer | prop_kettle_merged_MAT_atlas_2 / scorer (thighL) | depth 31 mm | 2 | 92,116 |  |
| rat_prop | high | obj:egg_bowl | rat:taster | egg_bowl / taster (hips) | depth 29 mm | 8 | 300-310,316,396 |  |
| rat_prop | high | obj:plating_spider | rat:porter_a | spider_basket / porter_a (hips) | depth 29 mm | 8 | 326,474-486 |  |
| rat_rat | high | rat:plater | rat:porter_a | plater / porter_a (hips/upper_armR) | depth 30 mm | 5 | 364,400,404-406,410 |  |
| rat_sunk | high | rat:plater | obj:bowl_2 |  | depth 31 mm | 1 | 462 |  |
| rat_rat | high | rat:scallion_cut | rat:seasoner | scallion_cut / seasoner (thighL/hips) | depth 29 mm | 8 | 506-520 |  |
| rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter / cracker_2 (upper_armL) | depth 18 mm | 39 | 8-10,72,100,128,134-136,148-150,156-158,… |  |
| rat_rat | high | rat:cracker_1 | rat:taster | cracker_1 / taster (spine_01/head) | depth 26 mm | 17 | 300-306,316-320,326-328,384,390-392,400-… |  |
| rat_prop | high | prop:stand_noodle_cook | rat:plater | stand_noodle_cook_body / plater (head) | depth 31 mm | 1 | 470 |  |
| poke:prop_prop | high | obj:egg_bowl | obj:plating_spider | egg_bowl / spider_basket | depth 19 mm | 34 | 47.4-50.5,144.4-157.5,160.4-163.5,167.4-… |  |
| needle:rat_prop | high | obj:oil_dish | rat:blancher | oil_dish / blancher (head) | depth 26 mm | 15 | 270-274,286-290,294-310 |  |
| prop_prop | high | obj:towel | prop:prop_dish_rack | towel / prop_dish_rack_merged_MAT_atlas_2 | depth 13 mm | 280 | 0-558 |  |
| rat_rat | high | rat:porter_a | rat:scallion_cut | porter_a / scallion_cut (hips/hips) | depth 29 mm | 2 | 324,530 |  |
| rat_prop | high | kitchen | rat:chef | kitchen_counter / chef (forearmL) | depth 29 mm | 2 | 382,408 |  |
| rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (head) | depth 13 mm | 91 | 0-6,16-20,32,40-46,50,58,66,74-76,82-84,… |  |
| rat_prop | high | prop:prop_board | rat:chopper | prop_board_merged_MAT_atlas_2 / chopper (tail_01) | depth 19 mm | 33 | 2-8,14-18,258-260,294-296,506,518-558 |  |
| rat_prop | high | kitchen | rat:cracker_1 | kitchen_counter / cracker_1 (finger_1_02R) | depth 19 mm | 33 | 8-10,72,76,134,146-148,174-176,182,210,2… |  |
| rat_prop | high | kitchen | rat:scorer | kitchen_counter / scorer (upper_armL) | depth 15 mm | 44 | 30,58-60,80-92,102-106,122-124,144-146,2… |  |
| rat_prop | high | kitchen | rat:taster | kitchen_counter / taster (upper_armL) | depth 19 mm | 32 | 16-18,24-26,32-34,40,86-88,106,144-146,1… |  |
| rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (head) | depth 13 mm | 65 | 68-80,88-104,114-128,136-142,152-160,170… |  |
| rat_sunk | high | rat:blancher | prop:prop_garlic |  / prop_garlic_merged_FOOD_atlas_6 | depth 29 mm | 1 | 526 |  |
| held_vs_holder | high | obj:bowl_2 | rat:chopper | bowl_2 / chopper (spine_02) | depth 28 mm | 3 | 492,498-500 |  |
| held_vs_surface | high | obj:plating_spider | obj:pot | spider_basket / prop_pot_merged_MAT_atlas_2 | depth 25 mm | 12 | 270-292 |  |
| held_vs_surface | high | obj:bowl_1 | prop:prop_dish_rack | bowl_1 / prop_dish_rack_merged_MAT_atlas_2 | depth 29 mm | 2 | 510-512 |  |
| rat_prop | high | obj:dish_whites | rat:cracker_1 | dish_whites / cracker_1 (hips) | depth 28 mm | 3 | 354,360-362 |  |
| prop_prop | high | obj:spider | prop:prop_kettle | spider_basket / prop_kettle_merged_MAT_atlas_2 | depth 28 mm | 2 | 120,158 |  |
| rat_sunk | high | rat:noodle_cook | prop:stand_porters_group |  / stand_porter_b_merged_MAT_atlas_2 | depth 28 mm | 1 | 22 |  |
| held_vs_holder | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (head) | depth 27 mm | 5 | 350-354,360-362 |  |
| poke:prop_prop | high | obj:spider | prop:prop_kettle | spider_basket / prop_kettle_merged_MAT_atlas_2 | depth 28 mm | 1 | 157.5 |  |
| held_vs_surface | high | kitchen | obj:scallions | kitchen_counter / scal_whole_leaves | depth 27 mm | 2 | 20-22 |  |
| rat_prop | high | obj:plating_spider | rat:cracker_2 | spider_basket / cracker_2 (head) | depth 26 mm | 5 | 44,68,94,98,120 |  |
| rat_prop | high | prop:prop_jars | rat:noodle_cook | prop_jars_merged_FOOD_atlas / noodle_cook (tail_01) | depth 28 mm | 1 | 28 |  |
| held_vs_holder | high | obj:bowl_3 | rat:scallion_cut | bowl_3 / scallion_cut (upper_armR) | depth 28 mm | 1 | 530 |  |
| rat_sunk | high | rat:plater | prop:prop_bowls |  / prop_bowls_merged_MAT_atlas_2 | depth 28 mm | 1 | 418 |  |
| rat_rat | high | rat:cracker_1 | rat:peeler_1 | cracker_1 / peeler_1 (thighR/hips) | depth 27 mm | 4 | 52,294,510-512 |  |
| poke:held_vs_surface | high | obj:chopsticks | obj:plating_spider | dyn_chopsticks_a / spider_basket | depth 26 mm | 6 | 160.4-163.5,167.4-168 |  |
| rat_float | high | rat:chef | kitchen |  / kitchen_counter | gap 27 mm | 1 | 502 |  |
| prop_prop | high | obj:oil_dish | obj:wok_eggs | oil_dish / scrambled_egg | depth 21 mm | 18 | 346-378,382 |  |
| held_vs_surface | high | obj:chopsticks | obj:plating_spider | dyn_chopsticks_b / spider_basket | depth 26 mm | 5 | 160-168 |  |
| rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (head/hips) | depth 25 mm | 8 | 36,42,48,68,94,98,120,124 |  |
| held_vs_holder | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (neck) | depth 25 mm | 8 | 416-418,428-430,440-442,456-458 |  |
| rat_prop | high | obj:spider | rat:blancher | spider_basket / blancher (tail_01) | depth 26 mm | 3 | 88-90,170 |  |
| rat_sunk | high | rat:blancher | prop:stand_porters_group |  / stand_porter_a_merged_MAT_atlas_2 | depth 27 mm | 1 | 24 |  |
| rat_prop | high | prop:stand_chef | rat:taster | stand_chef_merged_MAT_atlas_2 / taster (spine_01) | depth 24 mm | 9 | 298-304,308,318,400-402,406 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 8 | 50.5,179-182 |  |
| prop_prop | high | kitchen | obj:salt | kitchen_cabinets / prop_salt_merged_MAT_atlas_2 | depth 10 mm | 272 | 0-136,154-558 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:cracker_2 | tom_scored_skin / cracker_2 (hips) | depth 26 mm | 2 | 49.5-50.5 |  |
| rat_prop | high | obj:wok_spoon | rat:peeler_2 | spoon / peeler_2 (hips) | depth 24 mm | 8 | 152-154,158,188-190,196,230-232 |  |
| rat_prop | high | obj:bowl_2 | rat:seasoner | bowl_2 / seasoner (upper_armR) | depth 26 mm | 1 | 470 |  |
| rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (upper_armR) | depth 10 mm | 85 | 32-34,48-56,62-72,118-250,266-272,292 |  |
| held_vs_holder | high | obj:bowl_1 | rat:scallion_wash | bowl_1 / scallion_wash (finger_4_02L) | depth 25 mm | 5 | 490-496,510 |  |
| needle:rat_rat | high | rat:cracker_2 | rat:peeler_1 | cracker_2 / peeler_1 (spine_02/spine_02) | depth 19 mm | 22 | 270-312 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 7 | 50.5,144.4,149.4-151.5,156.5-157.5 |  |
| held_vs_surface | high | obj:egg_1 | obj:plating_spider | egg_cracked / spider_basket | depth 26 mm | 2 | 44-46 |  |
| rat_prop | high | prop:prop_jars | rat:blancher | prop_jars_merged_FOOD_atlas / blancher (upper_armR) | depth 26 mm | 1 | 4 |  |
| rat_rat | high | rat:porter_a | rat:scallion_wash | porter_a / scallion_wash (spine_01/finger_2_02R) | depth 20 mm | 19 | 358-360,366-368,372,380,390-392,400-402,… |  |
| rat_prop | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 6 | 142-144,150-152,156-158 |  |
| rat_rat | high | rat:cracker_1 | rat:porter_b | cracker_1 / porter_b (ear_01L/spine_01) | depth 26 mm | 1 | 24 |  |
| rat_prop | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (ear_01R) | depth 24 mm | 6 | 128,180-182,188,192-194 |  |
| held_vs_holder | high | obj:oil_dish | rat:taster | oil_dish / taster (ear_01L) | depth 25 mm | 2 | 296-298 |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 5 | 126-130,138-140 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 5 | 164-168,174-176 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 5 | 206-210,216-218 |  |
| held_vs_holder | high | obj:colander | rat:plater | colander_body / plater (hips) | depth 24 mm | 5 | 364-368,396-398 |  |
| held_vs_surface | high | obj:egg_3 | obj:plating_spider | egg_cracked / spider_basket | depth 26 mm | 1 | 96 |  |
| held_vs_surface | high | obj:egg_4 | obj:plating_spider | egg_cracked / spider_basket | depth 26 mm | 1 | 122 |  |
| rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (footR) | depth 9 mm | 52 | 12,62,172-174,182-184,192,206,214,224,23… |  |
| rat_prop | high | obj:egg_bowl | rat:chef | egg_bowl / chef (hips) | depth 24 mm | 4 | 300,382-386 |  |
| rat_rat | high | rat:chef | rat:cracker_1 | chef / cracker_1 (spine_01/finger_4_02L) | depth 24 mm | 4 | 382-388 |  |
| rat_prop | high | obj:tomato_1 | rat:cracker_2 | tom_scored_skin / cracker_2 (hips) | depth 25 mm | 2 | 4,50 |  |
| rat_rat | high | rat:blancher | rat:peeler_1 | blancher / peeler_1 (head/hips) | depth 25 mm | 1 | 202 |  |
| rat_rat | high | rat:seasoner | rat:taster | seasoner / taster (spine_01/thighL) | depth 25 mm | 1 | 470 |  |
| held_vs_holder | high | obj:dish_whites | rat:taster | dish_whites / taster (ear_01L) | depth 25 mm | 1 | 358 |  |
| poke:rat_prop | high | prop:stand_noodle_cook | rat:blancher | stand_noodle_cook_body / blancher (tail_14) | depth 25 mm | 1 | 178.4 |  |
| rat_prop | high | obj:plating_spider | rat:seasoner | spider_basket / seasoner (head) | depth 25 mm | 2 | 142,158 |  |
| poke:rat_prop | high | obj:wok_spoon | rat:peeler_2 | spoon / peeler_2 (hips) | depth 23 mm | 6 | 151.5-157.5 |  |
| poke:held_vs_holder | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 3 | 163.5,167.4-168 |  |
| poke:held_vs_holder | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 4 | 160.4-163.5 |  |
| prop_prop | high | obj:dish_greens | prop:prop_mug | dish_greens / prop_mug_merged_MAT_atlas_2 | depth 23 mm | 6 | 444-454 |  |
| held_vs_holder | high | obj:oil_dish | rat:chef | oil_dish / chef (ear_01L) | depth 25 mm | 2 | 300,306 |  |
| held_vs_surface | high | kitchen | obj:plating_spider | kitchen_counter / dyn_spider_merged_MAT_atlas_2 | depth 20 mm | 14 | 252-254,270-278,282-290,300-302 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 3 | 196-200 |  |
| prop_prop | high | obj:oil_dish | obj:plate_egg | oil_dish / plate_egg | depth 8 mm | 260 | 0-294,308-326,346-378,390-558 |  |
| rat_rat | high | rat:cracker_1 | rat:seasoner | cracker_1 / seasoner (hips/ear_01L) | depth 23 mm | 7 | 60-62,114,158,386,392-394 |  |
| rat_rat | high | rat:chef | rat:chopper | chef / chopper (forearmL/spine_01) | depth 23 mm | 7 | 328,332,364-368,372,406 |  |
| rat_rat | high | rat:chef | rat:seasoner | chef / seasoner (spine_01/head) | depth 24 mm | 3 | 386,392,400 |  |
| rat_prop | high | kitchen | rat:scallion_cut | kitchen_counter / scallion_cut (toeR) | depth 16 mm | 27 | 36-38,50-52,260,298-300,308,332,340,364-… |  |
| held_vs_holder | high | obj:tomato_2 | rat:chopper | tom_whole_skin / chopper (head) | depth 24 mm | 2 | 4-6 |  |
| held_vs_holder | high | obj:tomato_1 | rat:scorer | tom_whole_skin / scorer (head) | depth 24 mm | 2 | 6-8 |  |
| held_vs_holder | high | obj:tomato_3 | rat:scorer | tom_whole_skin / scorer (head) | depth 24 mm | 2 | 14-16 |  |
| poke:prop_prop | high | obj:towel | prop:prop_dish_rack | towel / prop_dish_rack_merged_MAT_atlas_2 | depth 13 mm | 34 | 47.4-50.5,144.4-157.5,160.4-163.5,167.4-… |  |
| prop_prop | high | obj:tomato_2 | prop:prop_kettle | tom_blanched_skin / prop_kettle_merged_MAT_atlas_2 | depth 24 mm | 3 | 126,158,162 |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 2 | 160-162 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 2 | 238-240 |  |
| rat_rat | high | rat:cracker_2 | rat:scallion_wash | cracker_2 / scallion_wash (spine_01/ear_01L) | depth 24 mm | 2 | 480,486 |  |
| rat_prop | high | prop:prop_dish_rack | rat:scallion_wash | prop_dish_rack_merged_MAT_atlas_2 / scallion_wash (hips) | depth 24 mm | 2 | 512-514 |  |
| poke:rat_prop | high | obj:tomato_3 | rat:blancher | tom_scored_skin / blancher (ear_01L) | depth 23 mm | 4 | 156.5-157.5,160.4-161 |  |
| poke:prop_prop | high | obj:tomato_2 | prop:prop_kettle | tom_blanched_skin / prop_kettle_merged_MAT_atlas_2 | depth 24 mm | 2 | 157.5,162.5 |  |
| prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 280 | 0-558 |  |
| rat_prop | high | obj:tomato_3 | rat:chopper | tom_peeled_flesh / chopper (head) | depth 23 mm | 5 | 46,260-262,294,298 |  |
| prop_prop | high | kitchen | obj:egg_bowl | kitchen_cabinets / egg_bowl | depth 8 mm | 120 | 320-558 |  |
| rat_rat | high | rat:peeler_1 | rat:seasoner | peeler_1 / seasoner (hips/thighL) | depth 24 mm | 1 | 58 |  |
| poke:rat_sunk | high | rat:peeler_2 | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 24 mm | 1 | 162.5 |  |
| rat_prop | high | obj:bowl_2 | rat:chopper | bowl_2 / chopper (ear_01R) | depth 24 mm | 1 | 490 |  |
| prop_prop | high | obj:tomato_2 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 23 mm | 2 | 0-2 |  |
| rat_rat | high | rat:peeler_1 | rat:porter_b | peeler_1 / porter_b (spine_02/ear_01L) | depth 18 mm | 17 | 22,488,516-520,526-530,534-538,542-544,5… |  |
| held_vs_surface | high | obj:tomato_1 | obj:tomato_3 | tom_scored_skin / tom_scored_skin | depth 24 mm | 1 | 54 |  |
| rat_prop | high | prop:stand_porters_group | rat:blancher | stand_porter_a_merged_MAT_atlas_2 / blancher (hips) | depth 23 mm | 2 | 24-26 |  |
| rat_prop | high | prop:prop_garlic | rat:blancher | prop_garlic_merged_FOOD_atlas_6 / blancher (hips) | depth 24 mm | 1 | 526 |  |
| held_vs_surface | high | obj:tomato_2 | prop:stand_reader | tom_blanched_skin / stand_reader_merged_MAT_atlas_2 | depth 23 mm | 2 | 80,168 |  |
| rat_float | high | rat:blancher | prop:prop_fruit_bowl |  / prop_fruit_bowl_merged_MAT_atlas_2 | gap 23 mm | 1 | 8 |  |
| needle:prop_prop | high | obj:towel | prop:prop_dish_rack | towel / prop_dish_rack_merged_MAT_atlas_2 | depth 13 mm | 31 | 252-312 |  |
| held_vs_surface | high | kitchen | obj:egg_1 | kitchen_counter / egg_whole | depth 23 mm | 3 | 36-40 |  |
| rat_rat | high | rat:chopper | rat:taster | chopper / taster (thighR/hips) | depth 23 mm | 3 | 84,106,490 |  |
| poke:held_vs_surface | high | kitchen | obj:spider | kitchen_cabinets / dyn_spider_merged_MAT_atlas_2 | depth 23 mm | 2 | 151.5,156.5 |  |
| poke:rat_prop | high | obj:egg_bowl | rat:blancher | egg_bowl / blancher (hips) | depth 23 mm | 2 | 47.4-48 |  |
| held_vs_surface | high | obj:dish_greens | prop:prop_mug | dish_greens / prop_mug_merged_MAT_atlas_2 | depth 23 mm | 1 | 456 |  |
| poke:held_vs_surface | high | obj:tomato_2 | prop:stand_reader | tom_blanched_skin / stand_reader_merged_MAT_atlas_2 | depth 23 mm | 1 | 168 |  |
| held_vs_holder | high | obj:bowl_1 | rat:peeler_1 | bowl_1 / peeler_1 (finger_4_02R) | depth 23 mm | 3 | 484,492-494 |  |
| rat_prop | high | obj:ladle | rat:porter_b | dyn_ladle_merged_MAT_atlas_2 / porter_b (spine_01) | depth 23 mm | 1 | 18 |  |
| rat_prop | high | obj:egg_bowl | rat:blancher | egg_bowl / blancher (hips) | depth 23 mm | 1 | 48 |  |
| prop_prop | high | obj:pot | obj:tomato_2 | prop_pot_merged_MAT_atlas_2 / tom_blanched_skin | depth 23 mm | 1 | 154 |  |
| rat_prop | high | obj:plating_spider | rat:plater | spider_basket / plater (forearmL) | depth 18 mm | 16 | 372,376,384,472,476-498 |  |
| poke:rat_prop | high | kitchen | rat:chopper | kitchen_counter / chopper (upper_armL) | depth 18 mm | 15 | 47.4-50.5,147.5-150,156.5,162.5,169.5,17… |  |
| poke:rat_prop | high | prop:stand_blancher | rat:blancher | stand_blancher_body / blancher (ear_01L) | depth 22 mm | 3 | 149.4,178.4-179 |  |
| rat_prop | high | obj:egg_1 | rat:peeler_1 | egg_cracked / peeler_1 (spine_01) | depth 23 mm | 2 | 52,474 |  |
| held_vs_surface | high | kitchen | obj:tomato_2 | kitchen_counter / tom_blanched_skin | depth 23 mm | 2 | 168,178 |  |
| rat_prop | high | prop:prop_bowls | rat:plater | prop_bowls_merged_MAT_atlas_2 / plater (spine_02) | depth 23 mm | 1 | 418 |  |
| poke:held_vs_surface | high | kitchen | obj:tomato_2 | kitchen_counter / tom_blanched_skin | depth 23 mm | 1 | 168 |  |
| held_vs_surface | high | kitchen | obj:egg_4 | kitchen_counter / egg_whole | depth 22 mm | 3 | 110,114-116 |  |
| held_vs_surface | high | kitchen | obj:egg_2 | kitchen_counter / egg_whole | depth 22 mm | 2 | 62-64 |  |
| rat_prop | high | obj:bowl_1 | rat:cracker_1 | bowl_1 / cracker_1 (spine_01) | depth 22 mm | 2 | 296-298 |  |
| rat_prop | high | obj:tomato_1 | rat:peeler_2 | tom_peeling_skin / peeler_2 (head) | depth 22 mm | 2 | 144,148 |  |
| rat_prop | high | obj:salt | rat:porter_b | prop_salt_merged_FOOD_atlas_6 / porter_b (thighL) | depth 23 mm | 1 | 322 |  |
| rat_rat | high | rat:chef | rat:taster | chef / taster (head/spine_01) | depth 22 mm | 3 | 300,380,388 |  |
| rat_prop | high | obj:tomato_3 | rat:peeler_1 | tom_blanched_skin / peeler_1 (hips) | depth 22 mm | 2 | 202,220 |  |
| held_vs_surface | high | kitchen | obj:egg_3 | kitchen_counter / egg_whole | depth 22 mm | 2 | 88-90 |  |
| held_vs_holder | high | obj:salt | rat:seasoner | prop_salt_merged_MAT_atlas_2 / seasoner (spine_02) | depth 22 mm | 3 | 138,150-152 |  |
| held_vs_holder | high | obj:plate_egg | rat:cracker_1 | plate_egg / cracker_1 (hips) | depth 19 mm | 10 | 328-340,344,380-382 |  |
| rat_rat | high | rat:blancher | rat:seasoner | blancher / seasoner (spine_02/ear_01R) | depth 22 mm | 2 | 382-384 |  |
| rat_prop | high | obj:plating_spider | rat:scallion_cut | spider_basket / scallion_cut (spine_01) | depth 22 mm | 1 | 412 |  |
| rat_prop | high | obj:plate_egg | rat:scallion_cut | plate_egg / scallion_cut (spine_01) | depth 21 mm | 4 | 330,366,392,398 |  |
| poke:held_vs_holder | high | obj:salt | rat:seasoner | prop_salt_merged_MAT_atlas_2 / seasoner (spine_02) | depth 21 mm | 3 | 150-152.5 |  |
| rat_rat | high | rat:blancher | rat:peeler_2 | blancher / peeler_2 (spine_01/tail_01) | depth 22 mm | 2 | 504,536 |  |
| rat_prop | high | obj:carton | rat:peeler_1 | carton / peeler_1 (hips) | depth 16 mm | 19 | 140-148,152-154,158,178,182-198,218 |  |
| prop_prop | high | obj:tomato_1 | obj:tomato_2 | tom_whole_skin / tom_whole_skin | depth 22 mm | 2 | 0-2 |  |
| prop_prop | high | obj:tomato_2 | obj:tomato_3 | tom_whole_skin / tom_whole_skin | depth 22 mm | 2 | 0-2 |  |
| rat_prop | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (forearmR) | depth 21 mm | 3 | 420,434-436 |  |
| rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (hips) | depth 6 mm | 49 | 0,4,8,14,24,30,40,46-48,52,60-62,66,78,9… |  |
| rat_prop | high | obj:ice_bath | rat:peeler_1 | prop_ice_bath_merged_ICE_cubes / peeler_1 (spine_01) | depth 19 mm | 10 | 64,130-136,168,172,208,212-214 |  |
| rat_prop | high | obj:colander | rat:plater | colander_body / plater (spine_02) | depth 22 mm | 1 | 370 |  |
| rat_prop | high | prop:stand_porters_group | rat:cracker_1 | stand_porter_a_merged_MAT_atlas_2 / cracker_1 (ear_01L) | depth 16 mm | 19 | 136-138,146,190,210-214,250,256-258,510,… |  |
| rat_prop | high | obj:tomato_3 | rat:blancher | tom_scored_skin / blancher (ear_01L) | depth 20 mm | 5 | 122,130-132,156,160 |  |
| rat_prop | high | obj:wok | rat:porter_a | prop_wok_merged_MAT_atlas_2 / porter_a (spine_01) | depth 21 mm | 2 | 256,320 |  |
| rat_rat | high | rat:cracker_2 | rat:scallion_cut | cracker_2 / scallion_cut (neck/hips) | depth 22 mm | 1 | 416 |  |
| prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 115 | 0-24,350,358-558 |  |
| rat_prop | high | obj:wok_eggs | rat:cracker_1 | scrambled_egg / cracker_1 (spine_02) | depth 18 mm | 11 | 340,344,348-350,356-358,364,370-372,380-… |  |
| rat_prop | high | obj:oil_dish | rat:seasoner | oil_dish / seasoner (shinR) | depth 21 mm | 2 | 392-394 |  |
| poke:rat_prop | high | obj:carton | rat:peeler_1 | carton / peeler_1 (hips) | depth 16 mm | 17 | 144.4-147.5,151.5-155,157.5,178.4-184.5 |  |
| held_vs_holder | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 20 mm | 4 | 80-84,96 |  |
| held_vs_surface | high | obj:knife | obj:tomato_3 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 21 mm | 1 | 260 |  |
| rat_prop | high | obj:wok_eggs | rat:chef | scrambled_egg / chef (thighL) | depth 21 mm | 1 | 382 |  |
| rat_prop | high | obj:dish_whites | rat:blancher | dish_whites / blancher (shinR) | depth 21 mm | 1 | 30 |  |
| rat_prop | high | prop:stand_chef | rat:seasoner | stand_chef_merged_MAT_atlas_2 / seasoner (spine_01) | depth 21 mm | 1 | 396 |  |
| rat_rat | high | rat:blancher | rat:scallion_cut | blancher / scallion_cut (hips/tail_07) | depth 21 mm | 1 | 26 |  |
| poke:rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (upper_armR) | depth 10 mm | 34 | 47.4-50.5,144.4-157.5,160.4-163.5,167.4-… |  |
| held_vs_holder | high | obj:egg_1 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 20 mm | 3 | 30-32,46 |  |
| rat_prop | high | obj:bowl_3 | rat:cracker_2 | bowl_3 / cracker_2 (spine_01) | depth 21 mm | 2 | 472,500 |  |
| rat_rat | high | rat:peeler_2 | rat:scorer | peeler_2 / scorer (hips/tail_01) | depth 20 mm | 4 | 142,470-472,514 |  |
| held_vs_holder | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 3 | 106-108,122 |  |
| rat_prop | high | obj:carton | rat:cracker_2 | carton / cracker_2 (tail_03) | depth 16 mm | 16 | 56,108,472-490,494-500 |  |
| rat_prop | high | obj:carton | rat:cracker_1 | carton / cracker_1 (thighR) | depth 10 mm | 34 | 82,296-298,322-324,410-466 |  |
| rat_rat | high | rat:cracker_2 | rat:seasoner | cracker_2 / seasoner (ear_01R/spine_02) | depth 19 mm | 6 | 34-38,80,86-88 |  |
| rat_prop | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (hips) | depth 19 mm | 5 | 160,180-184,222 |  |
| held_vs_holder | high | obj:egg_bowl | rat:cracker_1 | egg_bowl / cracker_1 (spine_01) | depth 19 mm | 7 | 298-308,318 |  |
| held_vs_surface | high | kitchen | obj:tomato_1 | kitchen_counter / tom_blanched_skin | depth 20 mm | 2 | 4,132 |  |
| held_vs_holder | high | obj:egg_2 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 2 | 56-58 |  |
| held_vs_surface | high | obj:pot | obj:spider | prop_pot_merged_MAT_atlas_2 / spider_basket | depth 19 mm | 5 | 116,154,174,194-196 |  |
| needle:held_vs_surface | high | kitchen | obj:plating_spider | kitchen_counter / dyn_spider_merged_MAT_atlas_2 | depth 21 mm | 1 | 252 |  |
| prop_prop | high | obj:carton | obj:noodles | carton / dyn_noodles_cooked_merged_FOOD_atlas_18 | depth 17 mm | 11 | 370-390 |  |
| rat_rat | high | rat:noodle_cook | rat:taster | noodle_cook / taster (thighL/thighL) | depth 20 mm | 1 | 258 |  |
| held_vs_surface | high | obj:bowl_3 | obj:dish_greens | bowl_3 / dish_greens | depth 20 mm | 1 | 532 |  |
| poke:rat_prop | high | kitchen | rat:plater | kitchen_counter / plater (forearmL) | depth 17 mm | 10 | 47.4-49.5,149.4,151.5,167.4,180-182 |  |
| rat_prop | high | prop:prop_dish_rack | rat:noodle_cook | prop_dish_rack_merged_MAT_atlas_2 / noodle_cook (spine_01) | depth 20 mm | 2 | 6,12 |  |
| rat_rat | high | rat:scallion_cut | rat:taster | scallion_cut / taster (thighR/hips) | depth 20 mm | 2 | 410,472 |  |
| needle:prop_prop | high | kitchen | obj:salt | kitchen_cabinets / prop_salt_merged_MAT_atlas_2 | depth 10 mm | 31 | 252-312 |  |
| prop_prop | high | obj:carton | obj:colander | carton / colander_body | depth 16 mm | 13 | 370-394 |  |
| prop_prop | high | obj:pot | obj:tomato_3 | prop_pot_merged_MAT_atlas_2 / tom_scored_skin | depth 20 mm | 2 | 174,196 |  |
| rat_prop | high | obj:oil_dish | rat:chef | oil_dish / chef (spine_02) | depth 19 mm | 5 | 298,382-388 |  |
| rat_rat | high | rat:scallion_cut | rat:scallion_wash | scallion_cut / scallion_wash (spine_01/ear_01L) | depth 19 mm | 4 | 54,58-60,64 |  |
| rat_sunk | high | rat:peeler_1 | kitchen |  / kitchen_cabinets | depth 20 mm | 1 | 124 |  |
| rat_prop | high | prop:prop_board | rat:cracker_2 | prop_board_merged_MAT_atlas_2 / cracker_2 (shinL) | depth 19 mm | 5 | 26,132,224,286,348 |  |
| rat_rat | high | rat:blancher | rat:chopper | blancher / chopper (spine_01/thighL) | depth 20 mm | 1 | 40 |  |
| rat_rat | high | rat:porter_a | rat:taster | porter_a / taster (shinL/spine_01) | depth 20 mm | 1 | 322 |  |
| rat_prop | high | obj:tomato_2 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 19 mm | 4 | 186,192-194,202 |  |
| rat_prop | high | prop:prop_board | rat:peeler_2 | prop_board_merged_MAT_atlas_2 / peeler_2 (forearmR) | depth 18 mm | 5 | 162,200,240,246,498 |  |
| rat_prop | high | prop:prop_board | rat:scorer | prop_board_merged_MAT_atlas_2 / scorer (forearmR) | depth 19 mm | 4 | 2,6,12,16 |  |
| rat_prop | high | obj:scallions | rat:cracker_1 | scal_whole_leaves / cracker_1 (spine_01) | depth 20 mm | 1 | 24 |  |
| rat_prop | high | prop:prop_letterboard | rat:chopper | prop_letterboard_merged_MAT_atlas_2 / chopper (upper_armL) | depth 7 mm | 40 | 50-52,68,126-128,132-136,144-146,152-164… |  |
| held_vs_surface | high | obj:spider | obj:tomato_3 | dyn_spider_merged_MAT_atlas_2 / tom_scored_skin | depth 20 mm | 1 | 126 |  |
| rat_prop | high | obj:wok_spoon | rat:cracker_1 | spoon / cracker_1 (head) | depth 14 mm | 17 | 322,412-414,420-422,428,434-436,440-442,… |  |
| rat_prop | high | obj:tomato_1 | rat:blancher | tom_scored_skin / blancher (thighL) | depth 20 mm | 1 | 90 |  |
| held_vs_holder | high | obj:plate_egg | rat:taster | plate_egg / taster (spine_02) | depth 20 mm | 1 | 386 |  |
| poke:rat_prop | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (hips) | depth 18 mm | 7 | 180-184.5 |  |
| rat_rat | high | rat:blancher | rat:scorer | blancher / scorer (thighL/tail_14) | depth 19 mm | 4 | 86-90,526 |  |
| rat_prop | high | prop:prop_kettle | rat:peeler_1 | prop_kettle_merged_MAT_atlas_2 / peeler_1 (thighL) | depth 19 mm | 4 | 124,128,202,206 |  |
| rat_prop | high | obj:tomato_2 | rat:chopper | tom_scored_skin / chopper (chest) | depth 19 mm | 3 | 36,72,296 |  |
| rat_prop | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (forearmR) | depth 19 mm | 3 | 118-120,124 |  |
| rat_rat | high | rat:peeler_2 | rat:porter_a | peeler_2 / porter_a (upper_armL/thighR) | depth 19 mm | 3 | 488-490,508 |  |
| held_vs_surface | high | obj:tomato_1 | prop:prop_board | tom_whole_skin / prop_board_merged_MAT_atlas_2 | depth 19 mm | 3 | 6,162-164 |  |
| held_vs_surface | high | obj:ice_bath | obj:tomato_2 | prop_ice_bath_merged_MAT_atlas_2 / tom_blanched_skin | depth 19 mm | 2 | 84,174 |  |
| rat_rat | high | rat:chopper | rat:scorer | chopper / scorer (hips/head) | depth 18 mm | 4 | 10,36,288-290 |  |
| rat_sunk | high | rat:scallion_cut | kitchen |  / kitchen_counter | depth 19 mm | 1 | 532 |  |
| poke:prop_prop | high | obj:oil_dish | obj:plate_egg | oil_dish / plate_egg | depth 8 mm | 34 | 47.4-50.5,144.4-157.5,160.4-163.5,167.4-… |  |
| rat_prop | high | obj:dish_greens | rat:scallion_wash | dish_greens / scallion_wash (forearmR) | depth 19 mm | 1 | 66 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:noodle_cook | prop_fruit_bowl_merged_FOOD_atlas_16 / noodle_cook (tail_01) | depth 19 mm | 2 | 32-34 |  |
| rat_prop | high | obj:plating_spider | rat:chef | spider_basket / chef (shinR) | depth 19 mm | 1 | 472 |  |
| rat_prop | high | obj:egg_3 | rat:cracker_1 | egg_cracked / cracker_1 (forearmR) | depth 18 mm | 3 | 92-94,98 |  |
| poke:rat_prop | high | kitchen | rat:peeler_2 | kitchen_counter / peeler_2 (forearmR) | depth 17 mm | 5 | 146.5,167.4,169.5-170.5,181.4 |  |
| rat_rat | high | rat:noodle_cook | rat:plater | noodle_cook / plater (spine_01/head) | depth 18 mm | 3 | 0,376-378 |  |
| poke:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 34 | 47.4-50.5,144.4-157.5,160.4-163.5,167.4-… |  |
| poke:rat_rat | high | rat:blancher | rat:taster | blancher / taster (head/spine_01) | depth 19 mm | 1 | 49.5 |  |
| rat_rat | high | rat:peeler_1 | rat:taster | peeler_1 / taster (hips/head) | depth 19 mm | 1 | 482 |  |
| rat_prop | high | obj:skins_2 | rat:scorer | dyn_tomato_skin_merged_FOOD_atlas_25 / scorer (spine_01) | depth 19 mm | 1 | 508 |  |
| rat_prop | high | obj:salt | rat:seasoner | prop_salt_merged_MAT_atlas_2 / seasoner (spine_02) | depth 18 mm | 2 | 136,142 |  |
| poke:prop_prop | high | kitchen | obj:salt | kitchen_cabinets / prop_salt_merged_MAT_atlas_2 | depth 10 mm | 26 | 47.4-50.5,154.4-157.5,160.4-163.5,167.4-… |  |
| rat_prop | high | prop:prop_serving_plate | rat:chef | prop_serving_plate_merged_MAT_atlas_2 / chef (shinL) | depth 16 mm | 8 | 390-404 |  |
| rat_rat | high | rat:peeler_2 | rat:scallion_cut | peeler_2 / scallion_cut (spine_02/head) | depth 18 mm | 1 | 346 |  |
| poke:rat_rat | high | rat:peeler_1 | rat:peeler_2 | peeler_1 / peeler_2 (spine_01/head) | depth 18 mm | 3 | 50.5,156.5,180.4 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:blancher | stand_noodle_cook_body / blancher (tail_05) | depth 18 mm | 2 | 64,68 |  |
| prop_prop | high | obj:tomato_3 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 16 mm | 7 | 0-12 |  |
| rat_prop | high | obj:tasting_spoon | rat:scallion_cut | tasting_spoon / scallion_cut (forearmR) | depth 13 mm | 16 | 298,304-306,314-332,336,354,360 |  |
| needle:prop_prop | high | obj:oil_dish | obj:plate_egg | oil_dish / plate_egg | depth 8 mm | 31 | 252-312 |  |
| held_vs_holder | high | obj:carton | rat:porter_a | carton / porter_a (head) | depth 18 mm | 3 | 18-22 |  |
| rat_prop | high | obj:egg_2 | rat:porter_a | egg_whole / porter_a (upper_armL) | depth 18 mm | 3 | 18-22 |  |
| prop_prop | high | obj:tomato_1 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 18 mm | 2 | 0-2 |  |
| poke:rat_prop | high | prop:prop_board | rat:peeler_2 | prop_board_merged_MAT_atlas_2 / peeler_2 (toeR) | depth 18 mm | 2 | 161-162.5 |  |
| poke:rat_prop | high | obj:plating_spider | rat:cracker_2 | spider_basket / cracker_2 (head) | depth 18 mm | 1 | 47.4 |  |
| prop_prop | high | obj:egg_1 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 15 mm | 9 | 0-16 |  |
| poke:rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (tail_10) | depth 15 mm | 9 | 151.5-157.5,160.4-161,170.5 |  |
| rat_prop | high | obj:pot | rat:seasoner | prop_pot_merged_MAT_atlas_2 / seasoner (spine_02) | depth 18 mm | 2 | 44,328 |  |
| rat_prop | high | obj:tasting_spoon | rat:cracker_1 | tasting_spoon / cracker_1 (tail_01) | depth 13 mm | 17 | 300,304-308,346,352-356,360-362,366-368,… |  |
| needle:rat_sunk | high | rat:blancher | obj:oil_dish |  / fill | depth 17 mm | 5 | 276-284 |  |
| rat_prop | high | obj:scallions | rat:peeler_1 | scal_whole_leaves / peeler_1 (spine_02) | depth 18 mm | 1 | 22 |  |
| rat_prop | high | obj:dish_whites | rat:porter_a | dish_whites / porter_a (hips) | depth 18 mm | 1 | 344 |  |
| rat_prop | high | obj:skins_1 | rat:scorer | dyn_tomato_skin_merged_FOOD_atlas_24 / scorer (spine_01) | depth 18 mm | 1 | 508 |  |
| rat_prop | high | obj:egg_bowl | rat:scallion_cut | egg_bowl / scallion_cut (shoulderL) | depth 17 mm | 2 | 340-342 |  |
| held_vs_surface | high | obj:plating_spider | obj:tomato_3 | spider_basket / tom_blanched_skin | depth 18 mm | 1 | 216 |  |
| needle:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 31 | 252-312 |  |
| rat_prop | high | obj:egg_1 | rat:porter_a | egg_whole / porter_a (upper_armR) | depth 17 mm | 3 | 18-22 |  |
| rat_rat | high | rat:peeler_1 | rat:peeler_2 | peeler_1 / peeler_2 (shinL/shoulderR) | depth 17 mm | 3 | 192,472,480 |  |
| rat_prop | high | prop:stand_porters_group | rat:peeler_1 | stand_porter_a_merged_MAT_atlas_2 / peeler_1 (forearmR) | depth 17 mm | 3 | 498,502-504 |  |
| rat_rat | high | rat:plater | rat:scorer | plater / scorer (hips/hips) | depth 18 mm | 1 | 414 |  |
| prop_prop | high | obj:egg_4 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 15 mm | 9 | 0-16 |  |
| rat_prop | high | obj:egg_3 | rat:peeler_1 | egg_whole / peeler_1 (tail_14) | depth 17 mm | 1 | 474 |  |
| rat_prop | high | obj:dish_whites | rat:noodle_cook | dish_whites / noodle_cook (tail_08) | depth 17 mm | 1 | 502 |  |
| prop_prop | high | obj:carton | prop:prop_egg_carton | carton / prop_egg_carton_merged_FOOD_atlas_2 | depth 15 mm | 9 | 0-16 |  |
| rat_prop | high | prop:prop_mug | rat:chopper | prop_mug_merged_MAT_atlas_2 / chopper (head) | depth 17 mm | 2 | 76,94 |  |
| poke:rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (ear_01R) | depth 10 mm | 22 | 47.4-50.5,144.4-150,154.4-156.5,162.5-16… |  |
| rat_prop | high | obj:tomato_1 | rat:chopper | tom_whole_skin / chopper (thighR) | depth 16 mm | 6 | 10-12,20,284,288,296 |  |
| rat_prop | high | obj:pot | rat:blancher | prop_pot_merged_MAT_atlas_2 / blancher (spine_02) | depth 15 mm | 8 | 98,116-118,136,154,174-176,196 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:peeler_2 | tom_blanched_skin / peeler_2 (head) | depth 17 mm | 2 | 180.4-181.4 |  |
| rat_prop | high | obj:towel | rat:noodle_cook | towel / noodle_cook (spine_01) | depth 17 mm | 1 | 6 |  |
| held_vs_surface | high | obj:scallions | prop:prop_board | scal_whole_leaves / prop_board_merged_MAT_atlas_2 | depth 17 mm | 1 | 22 |  |
| held_vs_holder | high | obj:pot | rat:porter_b | prop_pot_merged_MAT_atlas_2 / porter_b (thighL) | depth 17 mm | 1 | 318 |  |
| rat_rat | high | rat:chef | rat:porter_a | chef / porter_a (finger_3_02R/hips) | depth 17 mm | 1 | 322 |  |
| rat_prop | high | obj:noodles | rat:plater | dyn_noodles_cooked_merged_FOOD_atlas_13 / plater (chest) | depth 16 mm | 3 | 364-368 |  |
| rat_prop | high | obj:carton | rat:plater | carton / plater (finger_1_02R) | depth 16 mm | 3 | 368-370,396 |  |
| rat_prop | high | prop:prop_egg_carton | rat:porter_a | carton_lid / porter_a (ear_01R) | depth 17 mm | 1 | 16 |  |
| rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (tail_05) | depth 11 mm | 19 | 416-432,438-440,446-448,454-456,462-464,… |  |
| rat_rat | high | rat:blancher | rat:porter_b | blancher / porter_b (hips/ear_01L) | depth 17 mm | 1 | 530 |  |
| rat_prop | high | prop:prop_garlic | rat:porter_a | prop_garlic_merged_FOOD_atlas_6 / porter_a (upper_armL) | depth 16 mm | 4 | 254,334,512-514 |  |
| rat_prop | high | prop:prop_board | rat:blancher | prop_board_merged_MAT_atlas_2 / blancher (shinL) | depth 16 mm | 4 | 22,36-38,528 |  |
| rat_prop | high | prop:prop_jars | rat:porter_b | prop_jars_merged_FOOD_atlas / porter_b (tail_05) | depth 16 mm | 3 | 344-348 |  |
| rat_rat | high | rat:chopper | rat:seasoner | chopper / seasoner (neck/upper_armL) | depth 16 mm | 3 | 390,396-398 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:cracker_2 | prop_fruit_bowl_merged_FOOD_atlas_16 / cracker_2 (tail_14) | depth 13 mm | 11 | 2-18,22-24 |  |
| rat_prop | high | obj:carton | rat:seasoner | carton / seasoner (forearmR) | depth 16 mm | 2 | 472,500 |  |
| poke:prop_prop | high | obj:pot | obj:tomato_2 | prop_pot_merged_MAT_atlas_2 / tom_blanched_skin | depth 16 mm | 2 | 151.5,154.4 |  |
| rat_sunk | high | rat:scallion_cut | obj:dish_greens |  / fill | depth 17 mm | 1 | 420 |  |
| held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 6 mm | 33 | 80-82,92-100,112-118,122-124,130-138,150… |  |
| needle:rat_rat | high | rat:scorer | rat:seasoner | scorer / seasoner (head/head) | depth 15 mm | 5 | 276-284 |  |
| rat_prop | high | obj:dish_whites | rat:plater | dish_whites / plater (forearmR) | depth 16 mm | 1 | 434 |  |
| rat_prop | high | obj:egg_2 | rat:noodle_cook | egg_whole / noodle_cook (toeL) | depth 16 mm | 1 | 500 |  |
| rat_prop | high | obj:carton | rat:noodle_cook | carton / noodle_cook (tail_03) | depth 15 mm | 4 | 254,298-300,470 |  |
| rat_prop | high | obj:egg_3 | rat:noodle_cook | egg_whole / noodle_cook (spine_01) | depth 16 mm | 1 | 500 |  |
| rat_prop | high | obj:egg_4 | rat:noodle_cook | egg_whole / noodle_cook (spine_01) | depth 16 mm | 1 | 500 |  |
| rat_prop | high | prop:stand_chef | rat:porter_a | stand_chef_merged_MAT_atlas_2 / porter_a (shinL) | depth 16 mm | 2 | 322-324 |  |
| rat_rat | high | rat:porter_b | rat:scallion_wash | porter_b / scallion_wash (spine_02/finger_2_02L) | depth 16 mm | 1 | 68 |  |
| held_vs_surface | high | obj:dish_whites | obj:tasting_spoon | dish_whites / tasting_spoon | depth 16 mm | 2 | 354,360 |  |
| rat_prop | high | obj:egg_bowl | rat:cracker_1 | egg_bowl / cracker_1 (head) | depth 15 mm | 5 | 44,98,296,320,386 |  |
| rat_prop | high | prop:stand_ladle | rat:porter_b | stand_ladle_body / porter_b (tail_14) | depth 16 mm | 1 | 4 |  |
| rat_rat | high | rat:blancher | rat:porter_a | blancher / porter_a (shinR/thighR) | depth 16 mm | 1 | 46 |  |
| rat_sunk | high | rat:noodle_cook | kitchen |  / kitchen_cabinets | depth 16 mm | 1 | 264 |  |
| held_vs_surface | high | obj:oil_dish | obj:plate_egg | oil_dish / plate_egg | depth 16 mm | 2 | 328,382 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (spine_01) | depth 15 mm | 4 | 146-148,152,156 |  |
| rat_prop | high | obj:wok | rat:noodle_cook | prop_wok_merged_MAT_atlas_2 / noodle_cook (hips) | depth 15 mm | 2 | 294,502 |  |
| rat_prop | high | obj:wok | rat:plater | prop_wok_merged_MAT_atlas_2 / plater (head) | depth 15 mm | 2 | 416,450 |  |
| rat_prop | high | prop:prop_mug | rat:blancher | prop_mug_merged_MAT_atlas_2 / blancher (thighR) | depth 15 mm | 2 | 522-524 |  |
| rat_prop | high | obj:egg_1 | rat:noodle_cook | egg_whole / noodle_cook (toeL) | depth 16 mm | 1 | 500 |  |
| rat_prop | high | obj:egg_3 | rat:cracker_2 | egg_cracked / cracker_2 (forearmL) | depth 15 mm | 2 | 56,96 |  |
| rat_rat | high | rat:chopper | rat:peeler_2 | chopper / peeler_2 (spine_01/ear_01L) | depth 15 mm | 2 | 256-258 |  |
| rat_prop | high | prop:stand_porters_group | rat:porter_b | stand_porter_a_merged_MAT_atlas_2 / porter_b (footR) | depth 9 mm | 21 | 26,32,66,106,248,358-360,366,374,380,386… |  |
| rat_prop | high | prop:prop_board | rat:porter_a | prop_board_merged_MAT_atlas_2 / porter_a (forearmL) | depth 15 mm | 3 | 338,516-518 |  |
| held_vs_holder | high | obj:knife | rat:chopper | dyn_knife_merged_MAT_atlas_2 / chopper (head) | depth 15 mm | 4 | 254-260 |  |
| rat_prop | high | obj:compost | rat:chopper | compost_bowl / chopper (head) | depth 12 mm | 13 | 290,296,514-516,520-522,528,536-538,544,… |  |
| rat_prop | high | obj:spider | rat:peeler_1 | spider_basket / peeler_1 (thighL) | depth 15 mm | 3 | 70-72,202 |  |
| prop_prop | high | obj:pot | obj:tomato_1 | prop_pot_merged_MAT_atlas_2 / tom_blanched_skin | depth 15 mm | 1 | 116 |  |
| rat_prop | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (thighL) | depth 15 mm | 1 | 222 |  |
| poke:rat_prop | high | obj:tasting_spoon | rat:blancher | tasting_spoon / blancher (thighL) | depth 15 mm | 1 | 50.5 |  |
| rat_prop | high | obj:wok | rat:taster | prop_wok_merged_MAT_atlas_2 / taster (tail_01) | depth 15 mm | 2 | 354,360 |  |
| rat_prop | high | obj:dish_whites | rat:chef | dish_whites / chef (thighL) | depth 15 mm | 2 | 382,408 |  |
| poke:rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (footR) | depth 9 mm | 19 | 151.5-157.5,160.4-161,170.5,178.4-184.5 |  |
| rat_prop | high | obj:egg_2 | rat:peeler_2 | egg_whole / peeler_2 (hips) | depth 15 mm | 1 | 58 |  |
| rat_prop | high | obj:tomato_1 | rat:scorer | tom_peeled_flesh / scorer (spine_02) | depth 14 mm | 3 | 90,160,284 |  |
| rat_prop | high | obj:egg_bowl | rat:cracker_2 | egg_bowl / cracker_2 (head) | depth 15 mm | 2 | 120,124 |  |
| rat_prop | high | obj:carton | rat:porter_a | carton / porter_a (thighL) | depth 14 mm | 3 | 248,330,504 |  |
| prop_prop | high | obj:tomato_3 | prop:prop_board | tom_quartered_1_1 / prop_board_merged_MAT_atlas_2 | depth 15 mm | 1 | 270 |  |
| held_vs_surface | high | obj:egg_1 | obj:egg_bowl | egg_cracked / egg_bowl | depth 15 mm | 1 | 46 |  |
| rat_prop | high | obj:wok_spoon | rat:taster | spoon / taster (hips) | depth 15 mm | 1 | 408 |  |
| rat_prop | high | obj:egg_2 | rat:peeler_1 | egg_whole / peeler_1 (tail_14) | depth 15 mm | 1 | 474 |  |
| rat_prop | high | prop:prop_garlic | rat:peeler_2 | prop_garlic_merged_FOOD_atlas_6 / peeler_2 (finger_2_02R) | depth 14 mm | 3 | 48-50,500 |  |
| rat_prop | high | obj:egg_bowl | rat:noodle_cook | egg_bowl / noodle_cook (thighL) | depth 15 mm | 1 | 502 |  |
| rat_prop | high | prop:stand_porters_group | rat:scallion_wash | stand_porter_a_merged_MAT_atlas_2 / scallion_wash (shoulderL) | depth 15 mm | 1 | 516 |  |
| poke:rat_prop | high | prop:prop_letterboard | rat:chopper | prop_letterboard_merged_MAT_atlas_2 / chopper (toeR) | depth 8 mm | 22 | 47.4,49.5-50.5,145-149.4,151.5-156.5,160… |  |
| rat_prop | high | prop:prop_oil | rat:scorer | prop_oil_merged_MAT_atlas_2 / scorer (spine_01) | depth 14 mm | 1 | 108 |  |
| held_vs_holder | high | obj:wok_spoon | rat:chef | spoon / chef (head) | depth 13 mm | 4 | 358-360,394,406 |  |
| poke:rat_prop | high | obj:tomato_1 | rat:peeler_2 | tom_peeling_skin / peeler_2 (thighL) | depth 13 mm | 4 | 149.4,155-157.5 |  |
| rat_prop | high | obj:brush | rat:scorer | brush / scorer (thighR) | depth 14 mm | 2 | 26-28 |  |
| held_vs_holder | high | obj:egg_bowl | rat:chef | egg_bowl / chef (neck) | depth 14 mm | 2 | 310,316 |  |
| poke:rat_prop | high | obj:pot | rat:blancher | prop_pot_merged_MAT_atlas_2 / blancher (shoulderR) | depth 14 mm | 2 | 154.4-155 |  |
| rat_prop | high | prop:prop_garlic | rat:cracker_2 | prop_garlic_merged_FOOD_atlas_6 / cracker_2 (tail_01) | depth 14 mm | 1 | 470 |  |
| held_vs_holder | high | obj:tomato_1 | rat:chopper | tom_quartered_3_1 / chopper (head) | depth 14 mm | 2 | 298-300 |  |
| held_vs_surface | high | obj:recipe_card | obj:tomato_1 | recipe_card / tom_scored_skin | depth 14 mm | 1 | 60 |  |
| poke:held_vs_holder | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (spine_01) | depth 13 mm | 4 | 146.5,149.4,152.5,155 |  |
| rat_prop | high | prop:stand_porters_group | rat:noodle_cook | stand_porter_b_merged_MAT_atlas_2 / noodle_cook (upper_armR) | depth 14 mm | 1 | 22 |  |
| rat_rat | high | rat:scallion_wash | rat:seasoner | scallion_wash / seasoner (hips/tail_03) | depth 14 mm | 1 | 482 |  |
| held_vs_surface | high | obj:knife | prop:prop_board | dyn_knife_merged_MAT_atlas_2 / prop_board_merged_MAT_atlas_2 | depth 13 mm | 5 | 24-26,258-260,284 |  |
| prop_prop | high | obj:egg_3 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_MAT_atlas_ds | depth 11 mm | 9 | 0-16 |  |
| prop_prop | high | kitchen | obj:wok_eggs | kitchen_counter / scrambled_egg | depth 8 mm | 17 | 346-378 |  |
| prop_prop | high | obj:bowl_1 | prop:stand_porters_group | bowl_1 / stand_porter_a_merged_MAT_atlas_2 | depth 12 mm | 5 | 498-506 |  |
| rat_rat | high | rat:chopper | rat:peeler_1 | chopper / peeler_1 (hips/tail_03) | depth 14 mm | 1 | 54 |  |
| rat_sunk | high | rat:peeler_1 | obj:salt |  / prop_salt_merged_MAT_atlas_2 | depth 14 mm | 1 | 64 |  |
| poke:rat_prop | high | prop:prop_garlic | rat:peeler_2 | prop_garlic_merged_FOOD_atlas_6 / peeler_2 (shinR) | depth 13 mm | 3 | 48-50.5 |  |
| rat_prop | high | prop:stand_chef | rat:chef | stand_chef_merged_MAT_atlas_2 / chef (spine_01) | depth 13 mm | 2 | 388,408 |  |
| held_vs_holder | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (spine_01) | depth 13 mm | 3 | 186,190-192 |  |
| rat_sunk | high | rat:porter_b | prop:prop_fruit_bowl |  / prop_fruit_bowl_merged_MAT_atlas_2 | depth 14 mm | 1 | 340 |  |
| poke:held_vs_surface | high | obj:tomato_1 | prop:prop_board | tom_peeled_flesh / prop_board_merged_MAT_atlas_2 | depth 14 mm | 1 | 161 |  |
| poke:rat_rat | high | rat:peeler_2 | rat:scorer | peeler_2 / scorer (ear_01L/thighR) | depth 13 mm | 1 | 160.4 |  |
| rat_rat | high | rat:peeler_1 | rat:scorer | peeler_1 / scorer (hips/head) | depth 13 mm | 3 | 50,226,248 |  |
| held_vs_surface | high | obj:knife | obj:tomato_2 | dyn_knife_merged_MAT_atlas_2 / tom_quartered_0_2 | depth 13 mm | 2 | 276-278 |  |
| rat_prop | high | obj:scallions | rat:scallion_wash | scal_whole_leaves / scallion_wash (spine_01) | depth 13 mm | 1 | 28 |  |
| rat_rat | high | rat:blancher | rat:noodle_cook | blancher / noodle_cook (spine_01/finger_4_02L) | depth 13 mm | 1 | 64 |  |
| held_vs_surface | high | obj:recipe_card | obj:tomato_3 | recipe_card / tom_scored_skin | depth 13 mm | 1 | 102 |  |
| rat_prop | high | prop:stand_chef | rat:plater | stand_chef_merged_MAT_atlas_2 / plater (spine_02) | depth 13 mm | 2 | 434,448 |  |
| rat_rat | high | rat:chopper | rat:scallion_cut | chopper / scallion_cut (tail_01/tail_03) | depth 13 mm | 2 | 490-492 |  |
| rat_prop | high | obj:dish_greens | rat:plater | dish_greens / plater (hips) | depth 13 mm | 1 | 362 |  |
| prop_prop | high | obj:egg_2 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_MAT_atlas_ds | depth 10 mm | 9 | 0-16 |  |
| rat_prop | high | prop:prop_scallion_board | rat:scallion_cut | scallion_board / scallion_cut (finger_1_02R) | depth 6 mm | 23 | 4,10,106,130,136-138,152,158-160,198-200… |  |
| held_vs_surface | high | kitchen | obj:pot | kitchen_counter / prop_pot_merged_MAT_atlas_2 | depth 12 mm | 3 | 52,318,322 |  |
| rat_prop | high | obj:carton | rat:blancher | carton / blancher (thighR) | depth 13 mm | 1 | 44 |  |
| rat_prop | high | obj:brush | rat:scallion_cut | brush / scallion_cut (hips) | depth 13 mm | 1 | 414 |  |
| held_vs_holder | high | obj:pot | rat:porter_a | prop_pot_merged_MAT_atlas_2 / porter_a (spine_02) | depth 12 mm | 2 | 318,352 |  |
| rat_prop | high | obj:plate_egg | rat:chef | plate_egg / chef (shinR) | depth 13 mm | 1 | 382 |  |
| rat_rat | high | rat:chef | rat:plater | chef / plater (tail_12/spine_02) | depth 13 mm | 1 | 434 |  |
| held_vs_holder | high | obj:bowl_3 | rat:blancher | bowl_3 / blancher (forearmL) | depth 13 mm | 1 | 530 |  |
| rat_prop | high | obj:tomato_3 | rat:peeler_2 | tom_peeling_skin / peeler_2 (finger_4_02L) | depth 12 mm | 2 | 226,236 |  |
| rat_prop | high | obj:egg_bowl | rat:plater | egg_bowl / plater (spine_01) | depth 12 mm | 2 | 416,434 |  |
| poke:held_vs_surface | high | obj:pot | obj:spider | prop_pot_merged_MAT_atlas_2 / spider_basket | depth 12 mm | 2 | 145,154.4 |  |
| rat_prop | high | prop:prop_garlic | rat:scallion_cut | prop_garlic_merged_FOOD_atlas_6 / scallion_cut (tail_01) | depth 13 mm | 1 | 418 |  |
| rat_prop | high | obj:skins_3 | rat:noodle_cook | dyn_tomato_skin_merged_FOOD_atlas_24 / noodle_cook (hips) | depth 13 mm | 1 | 500 |  |
| rat_prop | high | obj:carton | rat:porter_b | carton / porter_b (toeL) | depth 12 mm | 2 | 490-492 |  |
| prop_prop | high | obj:pot | obj:sponge | prop_pot_merged_MAT_atlas_2 / dyn_sponge_merged_MAT_atlas_2 | depth 8 mm | 13 | 0-24 |  |
| held_vs_surface | high | obj:tomato_1 | prop:stand_reader | tom_scored_skin / stand_reader_merged_MAT_atlas_2 | depth 12 mm | 1 | 60 |  |
| poke:rat_sunk | high | rat:blancher | obj:egg_bowl |  / egg_bowl | depth 12 mm | 1 | 47.4 |  |
| held_vs_holder | high | obj:noodles | rat:porter_a | noodles / porter_a (head) | depth 11 mm | 5 | 252-260 |  |
| rat_sunk | high | rat:noodle_cook | obj:compost |  / compost_contents | depth 12 mm | 1 | 38 |  |
| rat_rat | high | rat:peeler_1 | rat:scallion_cut | peeler_1 / scallion_cut (tail_01/spine_01) | depth 12 mm | 1 | 482 |  |
| rat_prop | high | obj:egg_1 | rat:cracker_1 | egg_cracked / cracker_1 (thighR) | depth 12 mm | 2 | 42,52 |  |
| rat_sunk | high | rat:chopper | obj:sugar_jar |  / sugar_contents | depth 12 mm | 1 | 86 |  |
| rat_prop | high | prop:prop_board | rat:scallion_cut | prop_board_merged_MAT_atlas_2 / scallion_cut (thighR) | depth 12 mm | 1 | 414 |  |
| poke:held_vs_surface | high | obj:spider | prop:prop_kettle | spider_basket / prop_kettle_merged_MAT_atlas_2 | depth 12 mm | 1 | 162.5 |  |
| rat_prop | high | prop:prop_crock | rat:chopper | prop_crock_merged_MAT_atlas_2 / chopper (hips) | depth 11 mm | 3 | 276-280 |  |
| held_vs_surface | high | obj:oil_dish | prop:stand_chef | oil_dish / stand_chef_merged_MAT_atlas_2 | depth 12 mm | 1 | 298 |  |
| rat_prop | high | obj:dish_greens | rat:blancher | dish_greens / blancher (tail_05) | depth 12 mm | 1 | 32 |  |
| rat_prop | high | prop:prop_garlic | rat:peeler_1 | prop_garlic_merged_FOOD_atlas_6 / peeler_1 (thighL) | depth 12 mm | 1 | 488 |  |
| poke:rat_rat | high | rat:peeler_1 | rat:scorer | peeler_1 / scorer (thighL/spine_02) | depth 12 mm | 1 | 49.5 |  |
| rat_prop | high | obj:skins_2 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 11 mm | 3 | 192,224-226 |  |
| held_vs_holder | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (head) | depth 11 mm | 2 | 24-26 |  |
| held_vs_surface | high | obj:egg_2 | obj:plating_spider | egg_whole / spider_basket | depth 12 mm | 1 | 70 |  |
| rat_prop | high | obj:tasting_spoon | rat:plater | tasting_spoon / plater (shinR) | depth 12 mm | 1 | 448 |  |
| prop_prop | high | obj:knife | obj:tomato_3 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 11 mm | 2 | 262-264 |  |
| poke:held_vs_holder | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (spine_01) | depth 11 mm | 1 | 183.5 |  |
| held_vs_surface | high | obj:tomato_3 | prop:prop_board | tom_peeled_flesh / prop_board_merged_MAT_atlas_2 | depth 11 mm | 1 | 240 |  |
| rat_prop | high | obj:egg_2 | rat:cracker_2 | egg_whole / cracker_2 (shoulderR) | depth 11 mm | 2 | 66-68 |  |
| rat_rat | high | rat:scallion_cut | rat:scorer | scallion_cut / scorer (thighR/tail_01) | depth 11 mm | 3 | 346,450-452 |  |
| poke:rat_prop | high | obj:ice_bath | rat:peeler_1 | prop_ice_bath_merged_MAT_atlas_2 / peeler_1 (shoulderL) | depth 11 mm | 3 | 167.4-168,170.5 |  |
| rat_prop | high | obj:pot | rat:chopper | prop_pot_merged_MAT_atlas_2 / chopper (head) | depth 11 mm | 1 | 40 |  |
| rat_prop | high | obj:tomato_1 | rat:cracker_1 | tom_scored_skin / cracker_1 (thighR) | depth 11 mm | 1 | 56 |  |
| rat_prop | high | obj:compost | rat:scorer | compost_bowl / scorer (spine_01) | depth 10 mm | 4 | 496-498,508-510 |  |
| rat_prop | high | obj:bowl_1 | rat:scallion_wash | bowl_1 / scallion_wash (tail_11) | depth 11 mm | 1 | 516 |  |
| needle:rat_prop | high | prop:prop_kettle | rat:blancher | prop_kettle_merged_MAT_atlas_2 / blancher (tail_14) | depth 9 mm | 7 | 254,258-268 |  |
| poke:rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (head) | depth 9 mm | 6 | 49.5-50.5,178.4-180 |  |
| rat_prop | high | misc:letterboard | rat:scorer | ? / scorer (head) | depth 10 mm | 4 | 32-34,268,290 |  |
| poke:rat_prop | high | kitchen | rat:seasoner | kitchen_cabinets / seasoner (finger_4_02L) | depth 10 mm | 3 | 145,154.4,180.4 |  |
| rat_prop | high | obj:plating_spider | rat:porter_b | dyn_spider_merged_MAT_atlas_2 / porter_b (neck) | depth 11 mm | 1 | 258 |  |
| prop_prop | high | obj:bowl_1 | obj:egg_bowl | bowl_1 / egg_bowl | depth 5 mm | 20 | 258-296 |  |
| rat_prop | high | obj:bowl_3 | rat:peeler_1 | bowl_3 / peeler_1 (spine_01) | depth 11 mm | 1 | 486 |  |
| rat_prop | high | obj:oil_dish | rat:taster | oil_dish / taster (tail_06) | depth 10 mm | 2 | 310,394 |  |
| rat_prop | high | prop:prop_kettle | rat:noodle_cook | prop_kettle_merged_MAT_atlas_2 / noodle_cook (tail_08) | depth 11 mm | 1 | 2 |  |
| held_vs_holder | high | obj:noodles | rat:noodle_cook | noodles / noodle_cook (head) | depth 10 mm | 2 | 262-264 |  |
| rat_prop | high | prop:prop_bowls | rat:porter_a | prop_bowls_merged_MAT_atlas_2 / porter_a (shinL) | depth 11 mm | 1 | 18 |  |
| rat_prop | high | obj:egg_bowl | rat:chopper | egg_bowl / chopper (toeL) | depth 11 mm | 1 | 300 |  |
| poke:held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 6 mm | 16 | 147.5-156.5,160.4-163.5,178.4-180 |  |
| rat_prop | high | obj:scallion_knife | rat:scallion_cut | dyn_knife_merged_MAT_atlas_2 / scallion_cut (head) | depth 10 mm | 2 | 50-52 |  |
| rat_prop | high | obj:egg_4 | rat:cracker_1 | egg_cracked / cracker_1 (forearmL) | depth 10 mm | 2 | 122-124 |  |
| rat_rat | high | rat:chopper | rat:cracker_1 | chopper / cracker_1 (head/footL) | depth 10 mm | 1 | 300 |  |
| rat_prop | high | obj:bowl_3 | rat:chopper | bowl_3 / chopper (hips) | depth 10 mm | 1 | 494 |  |
| needle:rat_prop | high | kitchen | rat:plater | kitchen_counter / plater (finger_4_02R) | depth 10 mm | 1 | 252 |  |
| held_vs_surface | high | obj:ice_bath | obj:tomato_1 | prop_ice_bath_merged_MAT_atlas_2 / tom_blanched_skin | depth 10 mm | 1 | 132 |  |
| rat_prop | high | obj:ice_bath | rat:scorer | prop_ice_bath_merged_MAT_atlas_2 / scorer (hips) | depth 10 mm | 2 | 84,106 |  |
| rat_prop | high | obj:egg_bowl | rat:seasoner | egg_bowl / seasoner (head) | depth 10 mm | 1 | 148 |  |
| rat_prop | high | obj:colander | rat:scallion_wash | colander_body / scallion_wash (head) | depth 10 mm | 1 | 364 |  |
| rat_prop | high | obj:bowl_1 | rat:cracker_2 | bowl_1 / cracker_2 (upper_armL) | depth 10 mm | 1 | 486 |  |
| rat_prop | high | prop:stand_chef | rat:cracker_1 | stand_chef_merged_MAT_atlas_2 / cracker_1 (head) | depth 8 mm | 7 | 388,392-398,402-404 |  |
| rat_prop | high | misc:letterboard | rat:porter_a | ? / porter_a (ear_01L) | depth 10 mm | 1 | 488 |  |
| poke:held_vs_surface | high | obj:plating_spider | obj:salt | spider_basket / prop_salt_merged_FOOD_atlas_6 | depth 10 mm | 1 | 151.5 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:porter_b | prop_fruit_bowl_merged_FOOD_atlas_16 / porter_b (thighL) | depth 10 mm | 2 | 342-344 |  |
| prop_prop | high | obj:bowl_3 | obj:plating_spider | bowl_3 / dyn_spider_merged_MAT_atlas_2 | depth 10 mm | 2 | 294-296 |  |
| rat_prop | high | obj:wok_spoon | rat:chopper | spoon / chopper (shinL) | depth 10 mm | 1 | 406 |  |
| rat_prop | high | obj:skins_2 | rat:noodle_cook | dyn_tomato_skin_merged_FOOD_atlas_25 / noodle_cook (hips) | depth 10 mm | 1 | 500 |  |
| prop_prop | high | obj:egg_1 | obj:ladle | egg_whole / dyn_ladle_merged_MAT_atlas_2 | depth 10 mm | 1 | 18 |  |
| poke:rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter / cracker_2 (forearmL) | depth 9 mm | 4 | 47.4,49.5,154.4,156.5 |  |
| rat_prop | high | prop:stand_reader | rat:cracker_1 | stand_reader_merged_MAT_atlas_2 / cracker_1 (head) | depth 9 mm | 1 | 64 |  |
| rat_prop | high | prop:prop_dish_rack | rat:porter_b | prop_dish_rack_merged_MAT_atlas_2 / porter_b (upper_armR) | depth 9 mm | 1 | 250 |  |
| rat_prop | high | obj:oil_dish | rat:plater | oil_dish / plater (shinL) | depth 9 mm | 1 | 434 |  |
| poke:rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (hips) | depth 6 mm | 12 | 47.4-48,149.4,152.5,156.5-157.5,167.4,17… |  |
| rat_prop | high | misc:posters | rat:plater | ? / plater (ear_01L) | depth 9 mm | 3 | 442-446 |  |
| obj_no_support | high | obj:egg_1 |  |  |  | 29 | 502-558 |  |
| obj_no_support | high | obj:egg_2 |  |  |  | 29 | 502-558 |  |
| obj_no_support | high | obj:egg_3 |  |  |  | 29 | 502-558 |  |
| obj_no_support | high | obj:egg_4 |  |  |  | 29 | 502-558 |  |
| rat_prop | high | prop:stand_porters_group | rat:scallion_cut | stand_porter_a_merged_MAT_atlas_2 / scallion_cut (toeL) | depth 9 mm | 1 | 26 |  |
| rat_prop | high | obj:ice_bath | rat:peeler_2 | prop_ice_bath_merged_MAT_atlas_2 / peeler_2 (thighL) | depth 9 mm | 1 | 64 |  |
| rat_rat | high | rat:cracker_2 | rat:peeler_1 | cracker_2 / peeler_1 (thighR/head) | depth 9 mm | 1 | 122 |  |
| rat_prop | high | obj:skins_1 | rat:noodle_cook | dyn_tomato_skin_merged_FOOD_atlas_25 / noodle_cook (thighL) | depth 9 mm | 1 | 500 |  |
| rat_prop | high | obj:skins_3 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 9 mm | 2 | 224-226 |  |
| poke:rat_prop | high | obj:pot | rat:taster | prop_pot_merged_MAT_atlas_2 / taster (spine_02) | depth 9 mm | 2 | 49.5-50.5 |  |
| rat_rat | high | rat:noodle_cook | rat:porter_a | noodle_cook / porter_a (thighL/handR) | depth 9 mm | 1 | 262 |  |
| rat_prop | high | obj:tomato_2 | rat:cracker_2 | tom_scored_skin / cracker_2 (tail_01) | depth 9 mm | 1 | 52 |  |
| rat_rat | high | rat:chopper | rat:porter_b | chopper / porter_b (hips/head) | depth 9 mm | 1 | 306 |  |
| rat_prop | high | obj:bowl_2 | rat:taster | bowl_2 / taster (shoulderR) | depth 9 mm | 2 | 472,482 |  |
| rat_prop | high | obj:sponge | rat:noodle_cook | dyn_sponge_merged_MAT_atlas_2 / noodle_cook (toeR) | depth 8 mm | 3 | 8,12-14 |  |
| held_vs_surface | high | obj:pot | obj:sponge | prop_pot_merged_MAT_atlas_2 / dyn_sponge_merged_MAT_atlas_2 | depth 9 mm | 2 | 354-356 |  |
| rat_rat | high | rat:cracker_1 | rat:scorer | cracker_1 / scorer (head/hips) | depth 9 mm | 1 | 170 |  |
| poke:rat_prop | high | misc:posters | rat:noodle_cook | ? / noodle_cook (ear_01L) | depth 9 mm | 2 | 47.4-48 |  |
| rat_prop | high | obj:dish_whites | rat:seasoner | dish_whites / seasoner (tail_06) | depth 9 mm | 1 | 396 |  |
| rat_prop | high | obj:bowl_1 | rat:peeler_1 | bowl_1 / peeler_1 (thighR) | depth 9 mm | 1 | 498 |  |
| held_vs_surface | high | obj:ice_bath | obj:tomato_3 | prop_ice_bath_merged_MAT_atlas_2 / tom_blanched_skin | depth 8 mm | 2 | 208-210 |  |
| rat_prop | high | obj:oil_dish | rat:scallion_cut | oil_dish / scallion_cut (thighL) | depth 9 mm | 1 | 344 |  |
| rat_prop | high | misc:letterboard | rat:noodle_cook | ? / noodle_cook (tail_01) | depth 8 mm | 2 | 42-44 |  |
| held_vs_surface | high | kitchen | obj:bowl_3 | kitchen_cabinets / bowl_3 | depth 9 mm | 1 | 528 |  |
| rat_prop | high | obj:spider | rat:porter_b | spider_basket / porter_b (tail_14) | depth 8 mm | 2 | 310,320 |  |
| held_vs_surface | high | obj:compost | prop:prop_board | compost_contents / prop_board_merged_MAT_atlas_2 | depth 8 mm | 2 | 490-492 |  |
| held_vs_surface | high | obj:carton | obj:ladle | carton / dyn_ladle_merged_MAT_atlas_2 | depth 9 mm | 1 | 18 |  |
| rat_prop | high | obj:ice_bath | rat:chopper | prop_ice_bath_merged_MAT_atlas_2 / chopper (spine_02) | depth 9 mm | 1 | 106 |  |
| rat_prop | high | obj:plate_egg | rat:cracker_1 | plate_egg / cracker_1 (shoulderR) | depth 8 mm | 4 | 356,392-394,404 |  |
| rat_prop | high | obj:bowl_3 | rat:blancher | bowl_3 / blancher (head) | depth 9 mm | 1 | 522 |  |
| poke:rat_prop | high | kitchen | rat:taster | kitchen_counter / taster (finger_4_02R) | depth 9 mm | 1 | 144.4 |  |
| rat_prop | high | prop:prop_crock | rat:porter_b | prop_crock_merged_MAT_atlas_2 / porter_b (head) | depth 8 mm | 1 | 338 |  |
| rat_prop | high | misc:posters | rat:noodle_cook | ? / noodle_cook (ear_01L) | depth 8 mm | 2 | 46-48 |  |
| rat_prop | high | obj:plating_spider | rat:blancher | spider_basket / blancher (hips) | depth 8 mm | 1 | 48 |  |
| rat_prop | high | obj:pot | rat:taster | prop_pot_merged_MAT_atlas_2 / taster (spine_02) | depth 8 mm | 1 | 50 |  |
| rat_prop | high | prop:prop_scallion_dishes | rat:peeler_1 | prop_scallion_dishes_merged_MAT_atlas_2 / peeler_1 (shinR) | depth 8 mm | 1 | 492 |  |
| poke:rat_prop | high | obj:plating_spider | rat:blancher | spider_basket / blancher (hips) | depth 8 mm | 1 | 48 |  |
| held_vs_holder | high | obj:scallions | rat:porter_b | scal_whole_leaves / porter_b (head) | depth 8 mm | 3 | 18-22 |  |
| rat_prop | high | obj:egg_4 | rat:peeler_1 | egg_whole / peeler_1 (tail_13) | depth 8 mm | 1 | 474 |  |
| rat_prop | high | prop:prop_crock | rat:noodle_cook | prop_crock_merged_MAT_atlas_2 / noodle_cook (shinL) | depth 8 mm | 1 | 36 |  |
| rat_prop | high | obj:pot | rat:porter_b | prop_pot_merged_MAT_atlas_2 / porter_b (head) | depth 8 mm | 2 | 308,442 |  |
| rat_prop | high | obj:egg_4 | rat:porter_a | egg_whole / porter_a (finger_4_02L) | depth 8 mm | 1 | 22 |  |
| rat_prop | high | misc:letterboard | rat:porter_b | ? / porter_b (thighR) | depth 8 mm | 1 | 332 |  |
| rat_prop | high | misc:posters | rat:porter_b | ? / porter_b (ear_01R) | depth 8 mm | 2 | 326,330 |  |
| poke:rat_prop | high | kitchen | rat:scorer | kitchen_counter / scorer (forearmL) | depth 8 mm | 2 | 145,147.5 |  |
| rat_prop | high | prop:prop_oil | rat:peeler_1 | prop_oil_merged_MAT_atlas_2 / peeler_1 (shinR) | depth 8 mm | 1 | 166 |  |
| prop_prop | high | obj:knife | obj:tomato_2 | dyn_knife_merged_MAT_atlas_2 / tom_whole_skin | depth 7 mm | 4 | 272-274,280-282 |  |
| poke:rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (footR) | depth 6 mm | 6 | 180.4-184.5 |  |
| held_vs_surface | high | obj:skins_2 | obj:tomato_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / tom_peeled_flesh | depth 8 mm | 1 | 192 |  |
| held_vs_surface | high | misc:posters | obj:ladle | ? / dyn_ladle_merged_MAT_atlas_2 | depth 8 mm | 1 | 442 |  |
| rat_rat | high | rat:scorer | rat:seasoner | scorer / seasoner (shoulderL/hips) | depth 8 mm | 1 | 100 |  |
| poke:rat_prop | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (shoulderL) | depth 7 mm | 2 | 145,147.5 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 7 mm | 2 | 224-226 |  |
| rat_prop | high | prop:prop_mug | rat:peeler_1 | prop_mug_merged_MAT_atlas_2 / peeler_1 (spine_02) | depth 7 mm | 1 | 74 |  |
| prop_prop | high | obj:egg_2 | obj:egg_bowl | egg_cracked / egg_bowl | depth 6 mm | 5 | 66-68,72-76 |  |
| rat_prop | high | misc:letterboard | rat:peeler_2 | ? / peeler_2 (chest) | depth 7 mm | 1 | 488 |  |
| prop_prop | high | obj:egg_3 | obj:egg_bowl | egg_cracked / egg_bowl | depth 6 mm | 5 | 92-94,98-102 |  |
| held_vs_surface | high | obj:carton | obj:skins_1 | carton / dyn_tomato_skin_merged_FOOD_atlas_24 | depth 7 mm | 1 | 150 |  |
| poke:prop_prop | high | obj:egg_1 | obj:egg_bowl | egg_cracked / egg_bowl | depth 6 mm | 4 | 47.4-50.5 |  |
| held_vs_surface | high | obj:egg_4 | obj:egg_bowl | egg_cracked / egg_bowl | depth 7 mm | 1 | 122 |  |
| prop_prop | high | obj:egg_1 | obj:egg_bowl | egg_cracked / egg_bowl | depth 6 mm | 3 | 42,48-50 |  |
| rat_prop | high | obj:dish_whites | rat:chopper | dish_whites / chopper (tail_08) | depth 6 mm | 2 | 388,398 |  |
| needle:held_vs_holder | high | obj:plating_spider | rat:noodle_cook | dyn_spider_merged_MAT_atlas_2 / noodle_cook (head) | depth 5 mm | 5 | 252,258-260,264-266 |  |
| rat_prop | high | obj:scallions | rat:scallion_cut | scal_whole_band / scallion_cut (spine_02) | depth 7 mm | 1 | 40 |  |
| rat_rat | high | rat:blancher | rat:taster | blancher / taster (head/spine_02) | depth 7 mm | 1 | 50 |  |
| rat_rat | high | rat:porter_a | rat:scorer | porter_a / scorer (forearmR/thighL) | depth 7 mm | 1 | 334 |  |
| needle:held_vs_surface | high | obj:bowl_2 | obj:noodles | bowl_2 / noodles | depth 7 mm | 1 | 252 |  |
| rat_prop | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (upper_armL) | depth 6 mm | 2 | 8-10 |  |
| prop_prop | high | obj:egg_4 | obj:egg_bowl | egg_cracked / egg_bowl | depth 5 mm | 5 | 118-120,124-128 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:blancher | prop_fruit_bowl_merged_FOOD_atlas_16 / blancher (footL) | depth 7 mm | 1 | 8 |  |
| rat_prop | high | prop:stand_reader | rat:scallion_cut | stand_reader_merged_MAT_atlas_2 / scallion_cut (tail_01) | depth 7 mm | 1 | 432 |  |
| rat_rat | high | rat:plater | rat:taster | plater / taster (tail_03/shinR) | depth 7 mm | 1 | 448 |  |
| rat_prop | high | prop:prop_garlic | rat:chopper | prop_garlic_merged_FOOD_atlas_6 / chopper (tail_02) | depth 7 mm | 1 | 496 |  |
| poke:held_vs_surface | high | obj:carton | obj:skins_1 | carton / dyn_tomato_skin_merged_FOOD_atlas_24 | depth 7 mm | 1 | 150 |  |
| held_vs_surface | high | obj:bowl_2 | obj:noodles | bowl_2 / noodles | depth 6 mm | 1 | 252 |  |
| rat_prop | high | prop:prop_letterboard | rat:scorer | prop_letterboard_merged_MAT_atlas_2 / scorer (ear_01L) | depth 6 mm | 1 | 290 |  |
| rat_prop | high | prop:prop_mug | rat:porter_a | prop_mug_merged_MAT_atlas_2 / porter_a (thighL) | depth 6 mm | 1 | 472 |  |
| held_vs_surface | high | obj:compost | prop:prop_garlic | compost_bowl / prop_garlic_merged_FOOD_atlas_6 | depth 6 mm | 1 | 510 |  |
| rat_prop | high | obj:bowl_2 | rat:cracker_1 | bowl_2 / cracker_1 (tail_14) | depth 6 mm | 2 | 4,10 |  |
| held_vs_surface | high | obj:egg_bowl | prop:stand_chef | egg_bowl / stand_chef_merged_MAT_atlas_2 | depth 5 mm | 5 | 300-308 |  |
| rat_prop | high | obj:egg_3 | rat:porter_a | egg_whole / porter_a (finger_4_02R) | depth 6 mm | 1 | 22 |  |
| rat_prop | high | obj:egg_4 | rat:chopper | egg_whole / chopper (tail_08) | depth 6 mm | 1 | 290 |  |
| rat_prop | high | prop:prop_letterboard | rat:porter_b | prop_letterboard_merged_MAT_atlas_2 / porter_b (thighR) | depth 6 mm | 1 | 332 |  |
| rat_prop | high | prop:prop_mug | rat:scallion_cut | prop_mug_merged_MAT_atlas_2 / scallion_cut (head) | depth 6 mm | 1 | 456 |  |
| held_vs_holder | high | obj:plating_spider | rat:noodle_cook | dyn_spider_merged_MAT_atlas_2 / noodle_cook (head) | depth 5 mm | 4 | 252-254,300-302 |  |
| held_vs_surface | high | obj:noodles | obj:plating_spider | dyn_noodles_cooked_merged_FOOD_atlas_18 / dyn_spider_merged_MAT_atlas_2 | depth 5 mm | 5 | 270,276,282-284,288 |  |
| rat_prop | high | obj:egg_3 | rat:blancher | egg_whole / blancher (thighR) | depth 6 mm | 1 | 44 |  |
| rat_prop | high | obj:ice_bath | rat:seasoner | prop_ice_bath_merged_MAT_atlas_2 / seasoner (ear_01L) | depth 6 mm | 1 | 138 |  |
| rat_prop | high | obj:pot | rat:cracker_2 | prop_pot_merged_MAT_atlas_2 / cracker_2 (forearmL) | depth 6 mm | 1 | 340 |  |
| needle:rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (footL) | depth 6 mm | 1 | 266 |  |
| prop_prop | high | obj:skins_2 | obj:skins_3 | dyn_tomato_skin_merged_FOOD_atlas_24 / dyn_tomato_skin_merged_FOOD_atlas_24 | depth 5 mm | 3 | 224-228 |  |
| held_vs_surface | high | obj:egg_3 | obj:egg_bowl | egg_cracked / egg_bowl | depth 6 mm | 1 | 96 |  |
| rat_prop | high | obj:salt | rat:peeler_1 | prop_salt_merged_MAT_atlas_2 / peeler_1 (shoulderR) | depth 6 mm | 1 | 166 |  |
| prop_prop | high | obj:noodles | prop:prop_kettle | dyn_noodles_cooked_merged_FOOD_atlas_13 / kettle_lid | depth 6 mm | 1 | 318 |  |
| rat_prop | high | prop:stand_porters_group | rat:porter_a | stand_porter_a_merged_MAT_atlas_2 / porter_a (footL) | depth 5 mm | 4 | 358,392,400,438 |  |
| rat_prop | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (shoulderL) | depth 5 mm | 2 | 58-60 |  |
| rat_prop | high | prop:prop_serving_plate | rat:taster | prop_serving_plate_merged_MAT_atlas_2 / taster (tail_10) | depth 5 mm | 2 | 302-304 |  |
| rat_rat | high | rat:cracker_2 | rat:noodle_cook | cracker_2 / noodle_cook (head/head) | depth 6 mm | 1 | 500 |  |
| held_vs_surface | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 2 | 344,356 |  |
| needle:held_vs_surface | high | obj:bowl_3 | obj:noodles | bowl_3 / noodles | depth 6 mm | 1 | 252 |  |
| held_vs_surface | high | obj:tomato_2 | prop:prop_board | tom_peeled_flesh / prop_board_merged_MAT_atlas_2 | depth 5 mm | 1 | 200 |  |
| rat_rat | high | rat:porter_b | rat:scallion_cut | porter_b / scallion_cut (finger_3_02L/head) | depth 5 mm | 1 | 252 |  |
| rat_prop | high | obj:tomato_2 | rat:scorer | tom_quartered_0_2 / scorer (forearmR) | depth 5 mm | 1 | 278 |  |
| rat_prop | high | obj:compost | rat:noodle_cook | compost_bowl / noodle_cook (ear_01R) | depth 5 mm | 2 | 38,500 |  |
| rat_prop | high | obj:ice_bath | rat:plater | prop_ice_bath_merged_MAT_atlas_2 / plater (spine_01) | depth 5 mm | 2 | 430-432 |  |
| rat_rat | high | rat:blancher | rat:chef | blancher / chef (tail_14/shinL) | depth 5 mm | 1 | 52 |  |
| held_vs_surface | high | obj:bowl_3 | obj:noodles | bowl_3 / noodles | depth 5 mm | 1 | 252 |  |
| held_vs_holder | high | obj:compost | rat:porter_a | compost_bowl / porter_a (ear_01R) | depth 5 mm | 1 | 508 |  |
| poke:prop_prop | high | kitchen | obj:tomato_2 | kitchen_cabinets / tom_blanched_skin | depth 5 mm | 1 | 157.5 |  |
| rat_prop | high | prop:prop_scallion_dishes | rat:scallion_wash | prop_scallion_dishes_merged_MAT_atlas_2 / scallion_wash (footR) | depth 4 mm | 3 | 60,64-66 |  |
| held_vs_surface | high | obj:noodles | obj:pot | noodles / prop_pot_merged_MAT_atlas_2 | depth 5 mm | 1 | 264 |  |
| needle:rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (head) | depth 5 mm | 1 | 252 |  |
| rat_rat | high | rat:blancher | rat:plater | blancher / plater (tail_05/thighL) | depth 5 mm | 1 | 192 |  |
| poke:rat_prop | high | obj:pot | rat:cracker_2 | prop_pot_merged_MAT_atlas_2 / cracker_2 (ear_01R) | depth 5 mm | 1 | 47.4 |  |
| poke:held_vs_surface | high | obj:ice_bath | obj:pot | prop_ice_bath_merged_MAT_atlas_2 / prop_pot_merged_MAT_atlas_2 | depth 5 mm | 1 | 49.5 |  |
| rat_prop | high | obj:recipe_card | rat:blancher | recipe_card / blancher (chest) | depth 5 mm | 1 | 20 |  |
| held_vs_surface | high | obj:egg_bowl | obj:wok | egg_bowl / prop_wok_merged_MAT_atlas_2 | depth 5 mm | 1 | 314 |  |
| held_vs_surface | high | obj:egg_bowl | obj:plate_egg | egg_bowl / plate_egg | depth 5 mm | 1 | 318 |  |
| rat_prop | high | obj:colander | rat:porter_a | colander_body / porter_a (thighR) | depth 5 mm | 1 | 364 |  |
| rat_prop | high | obj:knife | rat:porter_a | dyn_knife_merged_MAT_atlas_2 / porter_a (upper_armL) | depth 5 mm | 1 | 516 |  |
| rat_prop | high | obj:carton | rat:scallion_cut | carton / scallion_cut (tail_11) | depth 5 mm | 1 | 524 |  |
| rat_prop | high | obj:compost | rat:peeler_1 | compost_bowl / peeler_1 (tail_08) | depth 5 mm | 1 | 474 |  |
| held_vs_surface | high | kitchen | obj:bowl_1 | kitchen_cabinets / bowl_1 | depth 4 mm | 1 | 508 |  |
| needle:rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (tail_02) | depth 4 mm | 1 | 252 |  |
| poke:held_vs_surface | high | obj:skins_1 | obj:tomato_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / tom_peeled_flesh | depth 4 mm | 1 | 155 |  |
| held_vs_surface | high | kitchen | obj:scallion_knife | kitchen_counter / dyn_knife_merged_MAT_atlas_2 | depth 4 mm | 1 | 60 |  |
| rat_prop | high | obj:long_chopsticks | rat:porter_a | dyn_chopsticks_b / porter_a (footL) | depth 4 mm | 1 | 306 |  |
| rat_prop | high | obj:plate_egg | rat:taster | plate_egg / taster (footR) | depth 4 mm | 1 | 342 |  |
| rat_prop | high | obj:carton | rat:scallion_wash | carton / scallion_wash (tail_11) | depth 4 mm | 1 | 482 |  |
| rat_prop | high | prop:prop_letterboard | rat:peeler_2 | prop_letterboard_merged_MAT_atlas_2 / peeler_2 (forearmL) | depth 4 mm | 1 | 488 |  |
| held_vs_surface | high | obj:pot | obj:towel | prop_pot_merged_MAT_atlas_2 / towel | depth 4 mm | 1 | 346 |  |
| prop_prop | high | obj:noodles | prop:prop_dish_rack | dyn_noodles_cooked_merged_FOOD_atlas_13 / prop_dish_rack_merged_MAT_atlas_2 | depth 4 mm | 1 | 350 |  |
| held_vs_surface | high | obj:recipe_card | obj:tomato_2 | recipe_card / tom_scored_skin | depth 4 mm | 1 | 80 |  |
| rat_prop | high | obj:plating_spider | rat:noodle_cook | dyn_spider_merged_MAT_atlas_2 / noodle_cook (ear_01R) | depth 4 mm | 1 | 304 |  |
| poke:rat_prop | high | prop:prop_board | rat:cracker_2 | prop_board_merged_MAT_atlas_2 / cracker_2 (tail_13) | depth 4 mm | 1 | 155 |  |
| rat_prop | high | obj:noodles | rat:scallion_cut | noodles / scallion_cut (tail_11) | depth 4 mm | 1 | 8 |  |
| no_support | high | rat:porter_a |  |  |  | 2 | 2-4 |  |
| no_support | high | rat:porter_b |  |  |  | 1 | 4 |  |
| no_support | high | rat:noodle_cook |  |  |  | 1 | 60 |  |
| no_support | high | rat:peeler_1 |  |  |  | 1 | 66 |  |
| rat_stacked | high | rat:scorer | rat:blancher |  | dist 0.034 m | 1 | 88 |  |
| no_support | high | rat:scorer |  |  |  | 1 | 108 |  |
| no_support | high | rat:blancher |  |  |  | 1 | 112 |  |
| rat_stacked | high | rat:taster | rat:cracker_1 |  | dist 0.0309 m | 1 | 318 |  |
| no_support | high | rat:scallion_wash |  |  |  | 1 | 496 |  |
| poke:no_support | high | rat:blancher |  |  |  | 1 | 149.4 |  |
| static_prop_prop | high | kitchen | prop:prop_shelf_dressing | kitchen_cabinets / prop_shelf_dressing_merged_FOOD_atlas_ds_8 | depth 18 mm | 3 | 0 |  |
| rat_prop | verify | kitchen | rat:porter_b | fridge_door_l / porter_b (ear_01L) | depth 17 mm | 56 | 6-12,30,36,44,48-50,56,70-72,82-84,88,98… |  |
| static_prop_prop | high | kitchen | prop:prop_basil | kitchen_wall / prop_basil_merged_FOOD_atlas_ds_8 | depth 12 mm | 2 | 0 |  |
| static_prop_prop | high | kitchen | prop:prop_rainwear | kitchen_wall / prop_rainwear_merged_MAT_atlas_2 | depth 12 mm | 1 | 0 |  |
| prop_prop | verify | kitchen | obj:egg_1 | compost_bin_lid / egg_whole | depth 13 mm | 29 | 502-558 |  |
| prop_prop | verify | kitchen | obj:egg_2 | compost_bin_lid / egg_whole | depth 13 mm | 29 | 502-558 |  |
| prop_prop | verify | kitchen | obj:egg_3 | compost_bin_lid / egg_whole | depth 13 mm | 29 | 502-558 |  |
| prop_prop | verify | kitchen | obj:egg_4 | compost_bin_lid / egg_whole | depth 13 mm | 29 | 502-558 |  |
| rat_overlap | high | rat:blancher | rat:chopper |  | dist 0.0307 m | 1 | 40 |  |
| rat_overlap | high | rat:taster | rat:chopper |  | dist 0.0345 m | 1 | 84 |  |
| rat_overlap | high | rat:chef | rat:chopper |  | dist 0.0312 m | 1 | 406 |  |
| poke:audit_stale_skin | high | rat:cracker_1 |  |  | dist 1.4223 m | 34 | 47.4-50.5,144.4-157.5,160.4-163.5,167.4-… |  |
| poke:audit_stale_skin | high | rat:scallion_wash |  |  | dist 1.729 m | 34 | 47.4-50.5,144.4-157.5,160.4-163.5,167.4-… |  |
| poke:audit_stale_skin | high | rat:scallion_cut |  |  | dist 1.5068 m | 34 | 47.4-50.5,144.4-157.5,160.4-163.5,167.4-… |  |
| poke:audit_stale_skin | high | rat:porter_a |  |  | dist 1.0497 m | 34 | 47.4-50.5,144.4-157.5,160.4-163.5,167.4-… |  |
| poke:audit_stale_skin | high | rat:porter_b |  |  | dist 1.5352 m | 34 | 47.4-50.5,144.4-157.5,160.4-163.5,167.4-… |  |
| needle:audit_stale_skin | high | rat:cracker_1 |  |  | dist 1.4223 m | 31 | 252-312 |  |
| needle:audit_stale_skin | high | rat:scallion_wash |  |  | dist 1.5721 m | 31 | 252-312 |  |
| needle:audit_stale_skin | high | rat:scallion_cut |  |  | dist 1.2772 m | 31 | 252-312 |  |
| needle:audit_stale_skin | high | rat:porter_a |  |  | dist 1.3093 m | 31 | 252-312 |  |
| needle:audit_stale_skin | high | rat:porter_b |  |  | dist 1.3676 m | 31 | 252-312 |  |
| zfight_hint | high | kitchen | prop:prop_cookbooks | kitchen_room / prop_cookbooks_merged_MAT_atlas_2 |  | 1 | undefined |  |

## Allowlisted
- prop_prop obj:tomato_1 / obj:tomato_2: director: tomato wedges (and egg) overlapping inside the wok (contents of one vessel, 2026-12-14) (129)
- prop_prop obj:tomato_2 / obj:tomato_3: director: tomato wedges (and egg) overlapping inside the wok (contents of one vessel, 2026-12-14) (129)
- prop_prop obj:tomato_1 / obj:tomato_3: director: tomato wedges (and egg) overlapping inside the wok (contents of one vessel, 2026-12-14) (129)
- prop_prop obj:egg_2 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (136)
- prop_prop obj:egg_1 / obj:egg_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (199)
- prop_prop obj:egg_2 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (186)
- prop_prop obj:egg_2 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (136)
- rat_prop obj:bowl_3 / rat:scallion_cut: director: authored station pose, reared over the work (2026-12-14, 54e3f8b); window-scoped: scallion_cut sprinkling greens into bowl_3 (4)
- rat_prop obj:bowl_2 / rat:plater: director: authored station pose, reared over the work (2026-12-14, 54e3f8b); window-scoped: plater portioning into bowl_2 (3)
- prop_prop obj:egg_3 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (136)
- rat_rat rat:chef / rat:taster: director: authored station pose, reared over the work (2026-12-14, 54e3f8b); window-scoped: chef x taster stir/fold crew pair on the crate (8)
- prop_prop obj:egg_1 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (136)
- prop_prop obj:egg_2 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (136)
- prop_prop obj:egg_1 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (136)
- needle:prop_prop obj:egg_2 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_3 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (136)
- poke:prop_prop obj:egg_1 / obj:egg_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (30)
- needle:prop_prop obj:egg_1 / obj:egg_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- needle:prop_prop obj:egg_2 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- poke:prop_prop obj:egg_2 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (30)
- needle:prop_prop obj:egg_2 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_1 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (136)
- prop_prop obj:egg_1 / obj:egg_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (212)
- prop_prop obj:egg_2 / obj:egg_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (199)
- prop_prop obj:egg_3 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (186)
- needle:prop_prop obj:egg_3 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_3 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (136)
- rat_prop obj:pot / rat:noodle_cook: director: authored station pose, reared over the work (2026-12-14, 54e3f8b); window-scoped: noodle_cook stirring/draining at the pot (15)
- needle:prop_prop obj:egg_1 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- needle:prop_prop obj:egg_2 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_4 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (136)
- needle:prop_prop obj:egg_1 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_1 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (186)
- prop_prop obj:skins_1 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (165)
- needle:prop_prop obj:egg_3 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- prop_prop obj:egg_4 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (136)
- needle:prop_prop obj:egg_1 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- poke:prop_prop obj:egg_1 / obj:egg_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (30)
- needle:prop_prop obj:egg_1 / obj:egg_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- needle:prop_prop obj:egg_2 / obj:egg_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- needle:prop_prop obj:egg_3 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- poke:prop_prop obj:egg_2 / obj:egg_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (30)
- poke:prop_prop obj:egg_3 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (30)
- needle:prop_prop obj:egg_3 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- needle:prop_prop obj:egg_1 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- poke:prop_prop obj:egg_1 / obj:egg_4: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (30)
- needle:prop_prop obj:egg_4 / obj:skins_1: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- needle:prop_prop obj:skins_1 / obj:skins_3: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- needle:prop_prop obj:egg_4 / obj:skins_2: director: eggs/shells/tomato skins resting together inside the compost bowl (contents of one vessel, 2026-12-14) (31)
- rat_rat rat:cracker_1 / rat:scallion_cut: paw-to-paw contact (hand-up / crew grip) (1)
