# QA audit: dir_65066ac_s6

- commit: `65066ac HEAD`, quality=low, every 6 s over 0-600 s, cams default,counter; runtime 300 s
- **FAIL**: 521 open issue groups (obj_float 3, prop_prop 35, flicker 1, rat_prop 165, poke:obj_float 2, poke:prop_prop 8, needle:obj_float 1, needle:rat_float 4, poke:rat_prop 55, needle:prop_prop 12, rat_float 6, needle:rat_prop 48, held_vs_surface 30, needle:rat_sunk 5, poke:rat_float 1, rat_sunk 9, poke:rat_sunk 9, poke:held_vs_surface 9, rat_rat 34, held_vs_holder 42, needle:held_vs_holder 5, needle:rat_rat 9, poke:rat_rat 12, poke:held_vs_holder 2, needle:held_vs_surface 3, needle:rat_stacked 1, rat_stacked 1, no_support 3, static_prop_prop 3, rat_overlap 1, poke:rat_overlap 1, zfight_hint 1); 80 allowlisted
- **DONE gate: NOT MET**: 304 episode failures {"visible >= 10 mm":207,"prop inside furniture":54,"float/sunk >= 10 mm":43}, render 0, page errors 0, director warnings 0, pokes not reacting 0 (full list: [gate_failures.md](gate_failures.md))
- director warnings: 0; page errors: 0
- scenarios (§25f): needle drop at t=120,300,480, 67 samples through the break (issues tagged scenario); pokes cracker_2x1@62 platerx1@61 scallion_washx1@64 porter_bx1@24 porter_ax1@67 scorerx1@69 cracker_1x4@74
- contact sheets: [default 0-576](sheet_default_01.jpg) · [counter 0-576](sheet_counter_01.jpg)

## Visible episodes (what a viewer sees at the default/counter camera): 400 (plus 284 hidden ones ≥ 1 cm, 860 episodes in all)

An episode is one continuous run of one issue. Score = visible depth (mm) × √(visible seconds). Crop = that camera at the worst visible sample (magenta ring on the seam).

| # | kind | a | b | t | visible s / total s | depth | cams | where (bone) | crop |
|---|---|---|---|---|---|---|---|---|---|
| 1 | needle:rat_float | rat:noodle_cook | kitchen | 486-540 | 60 / 60 | 84 mm | default |  / kitchen_cabinets | [crop](episodes/01_needle-rat_float_rat-noodle_cook_kitchen_t540.jpg) |
| 2 | prop_prop | kitchen | obj:spider | 204-594 | 390 / 396 | 31 mm | default,wide | kitchen_cabinets / spider_basket | [crop](episodes/02_prop_prop_kitchen_obj-spider_t594.jpg) |
| 3 | needle:rat_float | rat:chef | prop:prop_serving_plate | 126-180 | 60 / 60 | 62 mm | default,wide |  / prop_serving_plate_merged_MAT_atlas_2 | [crop](episodes/03_needle-rat_float_rat-chef_prop-prop_serving_plate_t180.jpg) |
| 4 | needle:rat_float | rat:chef | prop:prop_serving_plate | 486-540 | 60 / 60 | 62 mm | default,wide |  / prop_serving_plate_merged_MAT_atlas_2 | [crop](episodes/04_needle-rat_float_rat-chef_prop-prop_serving_plate_t540.jpg) |
| 5 | needle:rat_float | rat:chef | prop:prop_serving_plate | 306-360 | 60 / 60 | 62 mm | default,wide |  / prop_serving_plate_merged_MAT_atlas_2 | [crop](episodes/05_needle-rat_float_rat-chef_prop-prop_serving_plate_t354.jpg) |
| 6 | poke:prop_prop | kitchen | obj:spider | 61.4-80.5 | 180 / 25.1 | 31 mm | default,wide | kitchen_cabinets / spider_basket | [crop](episodes/06_poke-prop_prop_kitchen_obj-spider_t80.5.jpg) |
| 7 | needle:rat_prop | obj:bowl_1 | rat:scallion_cut | 498-540 | 42 / 48 | 50 mm | default,wide | bowl_1 / scallion_cut (tail_01) | [crop](episodes/07_needle-rat_prop_obj-bowl_1_rat-scallion_cut_t504.jpg) |
| 8 | prop_prop | kitchen | obj:spider | 0-90 | 90 / 96 | 31 mm | default,wide | kitchen_cabinets / spider_basket | [crop](episodes/08_prop_prop_kitchen_obj-spider_t90.jpg) |
| 9 | needle:prop_prop | kitchen | obj:spider | 300-360 | 66 / 66 | 31 mm | default,wide | kitchen_cabinets / spider_basket | [crop](episodes/09_needle-prop_prop_kitchen_obj-spider_t360.jpg) |
| 10 | needle:prop_prop | kitchen | obj:spider | 480-540 | 66 / 66 | 31 mm | default,wide | kitchen_cabinets / spider_basket | [crop](episodes/10_needle-prop_prop_kitchen_obj-spider_t540.jpg) |
| 11 | needle:rat_prop | obj:bowl_1 | rat:cracker_1 | 318-360 | 42 / 48 | 32 mm | default | bowl_1 / cracker_1 (ear_01R) | [crop](episodes/11_needle-rat_prop_obj-bowl_1_rat-cracker_1_t342.jpg) |
| 12 | needle:rat_sunk | rat:blancher | obj:tomato_3 | 138-174 | 42 / 42 | 25 mm | default |  / tom_scored_skin | [crop](episodes/12_needle-rat_sunk_rat-blancher_obj-tomato_3_t174.jpg) |
| 13 | rat_float | rat:peeler_1 | kitchen | 72-72 | 6 / 6 | 65 mm | default,wide |  / kitchen_cabinets | [crop](episodes/13_rat_float_rat-peeler_1_kitchen_t72.jpg) |
| 14 | obj_float | obj:scallions |  | 30-36 | 12 / 12 | 46 mm | wide |  | [crop](episodes/14_obj_float_obj-scallions__t36.jpg) |
| 15 | poke:prop_prop | kitchen | obj:spider | 24.4-27.5 | 24 / 9.1 | 31 mm | default,wide | kitchen_cabinets / spider_basket | [crop](episodes/15_poke-prop_prop_kitchen_obj-spider_t27.5.jpg) |
| 16 | poke:rat_rat | rat:scallion_cut | rat:scallion_wash | 61.4-65.5 | 54 / 10.1 | 19 mm | wide | scallion_cut / scallion_wash (spine_01/upper_armL) | [crop](episodes/16_poke-rat_rat_rat-scallion_cut_rat-scallion_wash_t65.jpg) |
| 17 | poke:rat_sunk | rat:peeler_2 | obj:ice_bath | 62-62 | 6 / 6 | 57 mm | wide |  / prop_ice_bath_merged_MAT_atlas_2 | [crop](episodes/17_poke-rat_sunk_rat-peeler_2_obj-ice_bath_t62.jpg) |
| 18 | needle:rat_prop | obj:bowl_2 | rat:chopper | 300-312 | 18 / 18 | 32 mm | default | bowl_2 / chopper (ear_01R) | [crop](episodes/18_needle-rat_prop_obj-bowl_2_rat-chopper_t300.jpg) |
| 19 | poke:rat_prop | kitchen | rat:seasoner | 61.4-76.4 | 60 / 21 | 16 mm | default,counter,wide | kitchen_counter / seasoner (finger_1_02R) | [crop](episodes/19_poke-rat_prop_kitchen_rat-seasoner_t69.4.jpg) |
| 20 | rat_prop | obj:bowl_2 | rat:plater | 498-498 | 6 / 6 | 50 mm | default | bowl_2 / plater (tail_01) | [crop](episodes/20_rat_prop_obj-bowl_2_rat-plater_t498.jpg) |
| 21 | held_vs_surface | kitchen | obj:wok_spoon | 324-330 | 6 / 12 | 49 mm | default,counter,wide | kitchen_counter / spoon | [crop](episodes/21_held_vs_surface_kitchen_obj-wok_spoon_t324.jpg) |
| 22 | poke:rat_rat | rat:cracker_1 | rat:seasoner | 61.4-63.5 | 30 / 8.1 | 21 mm | default,counter,wide | cracker_1 / seasoner (head/spine_01) | [crop](episodes/22_poke-rat_rat_rat-cracker_1_rat-seasoner_t63.jpg) |
| 23 | rat_prop | obj:bowl_1 | rat:chef | 516-516 | 6 / 6 | 46 mm | default | bowl_1 / chef (forearmL) | [crop](episodes/23_rat_prop_obj-bowl_1_rat-chef_t516.jpg) |
| 24 | rat_rat | rat:cracker_1 | rat:taster | 384-408 | 24 / 30 | 23 mm | default,wide | cracker_1 / taster (head/hips) | [crop](episodes/24_rat_rat_rat-cracker_1_rat-taster_t384.jpg) |
| 25 | poke:rat_prop | obj:ice_bath | rat:peeler_1 | 62.4-72.5 | 24 / 16.1 | 23 mm | default,wide | prop_ice_bath_merged_MAT_atlas_2 / peeler_1 (spine_01) | [crop](episodes/25_poke-rat_prop_obj-ice_bath_rat-peeler_1_t72.5.jpg) |
| 26 | poke:rat_rat | rat:peeler_2 | rat:taster | 62.4-72.5 | 24 / 16.1 | 23 mm | default,wide | peeler_2 / taster (thighR/spine_01) | [crop](episodes/26_poke-rat_rat_rat-peeler_2_rat-taster_t63.jpg) |
| 27 | rat_prop | obj:oil_dish | rat:cracker_1 | 318-372 | 18 / 60 | 26 mm | default,wide | oil_dish / cracker_1 (head) | [crop](episodes/27_rat_prop_obj-oil_dish_rat-cracker_1_t354.jpg) |
| 28 | rat_sunk | rat:chef | obj:egg_bowl | 390-390 | 6 / 6 | 45 mm | default |  / egg_bowl | [crop](episodes/28_rat_sunk_rat-chef_obj-egg_bowl_t390.jpg) |
| 29 | needle:rat_sunk | rat:peeler_2 | obj:bowl_3 | 318-318 | 6 / 6 | 45 mm | default |  | [crop](episodes/29_needle-rat_sunk_rat-peeler_2_obj-bowl_3_t318.jpg) |
| 30 | needle:rat_sunk | rat:peeler_2 | obj:bowl_3 | 498-498 | 6 / 6 | 45 mm | default,counter,wide |  | [crop](episodes/30_needle-rat_sunk_rat-peeler_2_obj-bowl_3_t498.jpg) |
| 31 | poke:rat_rat | rat:cracker_1 | rat:cracker_2 | 65.5-72.5 | 24 / 13 | 22 mm | default,counter | cracker_1 / cracker_2 (spine_01/head) | [crop](episodes/31_poke-rat_rat_rat-cracker_1_rat-cracker_2_t67.5.jpg) |
| 32 | needle:rat_prop | obj:bowl_3 | rat:peeler_2 | 318-318 | 6 / 6 | 44 mm | default | bowl_3 / peeler_2 (shinL) | [crop](episodes/32_needle-rat_prop_obj-bowl_3_rat-peeler_2_t318.jpg) |
| 33 | needle:rat_prop | obj:bowl_3 | rat:peeler_2 | 498-498 | 6 / 6 | 44 mm | default | bowl_3 / peeler_2 (shinL) | [crop](episodes/33_needle-rat_prop_obj-bowl_3_rat-peeler_2_t498.jpg) |
| 34 | rat_sunk | rat:porter_a | kitchen | 258-258 | 6 / 6 | 43 mm | wide |  / kitchen_counter | [crop](episodes/34_rat_sunk_rat-porter_a_kitchen_t258.jpg) |
| 35 | rat_float | rat:porter_a | kitchen | 306-336 | 36 / 36 | 17 mm | wide |  / kitchen_cabinets | [crop](episodes/35_rat_float_rat-porter_a_kitchen_t336.jpg) |
| 36 | rat_prop | obj:pot | rat:noodle_cook | 312-348 | 36 / 42 | 17 mm | default | prop_pot_merged_MAT_atlas_2 / noodle_cook (spine_02) | [crop](episodes/36_rat_prop_obj-pot_rat-noodle_cook_t342.jpg) |
| 37 | rat_rat | rat:chef | rat:taster | 312-330 | 18 / 24 | 24 mm | default,wide | chef / taster (hips/tail_01) | [crop](episodes/37_rat_rat_rat-chef_rat-taster_t312.jpg) |
| 38 | rat_prop | obj:bowl_1 | rat:scallion_cut | 348-348 | 6 / 6 | 41 mm | default | bowl_1 / scallion_cut (ear_01R) | [crop](episodes/38_rat_prop_obj-bowl_1_rat-scallion_cut_t348.jpg) |
| 39 | needle:rat_prop | obj:bowl_3 | rat:porter_b | 360-360 | 6 / 6 | 40 mm | default | bowl_3 / porter_b (thighR) | [crop](episodes/39_needle-rat_prop_obj-bowl_3_rat-porter_b_t360.jpg) |
| 40 | needle:rat_rat | rat:cracker_2 | rat:porter_a | 318-360 | 48 / 48 | 14 mm | wide | cracker_2 / porter_a (neck/handR) | [crop](episodes/40_needle-rat_rat_rat-cracker_2_rat-porter_a_t360.jpg) |

## All issue groups (by sample)

Depth = how far one mesh's vertices sit inside the other (BVH closest point + face normal); resting contacts are < 4 mm. `t` is cycle time (open `/kitchen.html?t=<t>`).

`conf=verify`: one side is a merged dressing/room mesh (not a closed solid), so check the close-up before acting.

| kind | conf | a | b | meshes (bone) | worst | samples | t ranges | shot |
|---|---|---|---|---|---|---|---|---|
| obj_float | high | obj:plate_egg |  |  | gap 67 mm | 88 | 0-294,312-330,396-594 |  |
| prop_prop | high | obj:bowl_1 | prop:prop_dish_rack | bowl_1 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 51 | 0-252,552-594 |  |
| prop_prop | high | obj:bowl_2 | prop:prop_dish_rack | bowl_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 34 mm | 55 | 0-270,546-594 |  |
| prop_prop | high | obj:bowl_3 | prop:prop_dish_rack | bowl_3 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 50 | 0-270,576-594 |  |
| flicker |  | cam:default | live |  | 1 outliers | 1 | 300 |  |
| rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (head) | depth 33 mm | 67 | 0,72-90,102,120-126,138,156-162,198-504,… |  |
| prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_blanched_skin | depth 32 mm | 50 | 204,306-594 |  |
| prop_prop | high | kitchen | obj:spider | kitchen_cabinets / spider_basket | depth 31 mm | 81 | 0-78,90,204-594 |  |
| poke:obj_float | high | obj:plate_egg |  |  | gap 51 mm | 34 | 24.4-27.5,61.4-80.5 |  |
| poke:prop_prop | high | obj:bowl_1 | prop:prop_dish_rack | bowl_1 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 34 | 24.4-27.5,61.4-80.5 |  |
| poke:prop_prop | high | obj:bowl_2 | prop:prop_dish_rack | bowl_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 34 mm | 34 | 24.4-27.5,61.4-80.5 |  |
| poke:prop_prop | high | obj:bowl_3 | prop:prop_dish_rack | bowl_3 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 34 | 24.4-27.5,61.4-80.5 |  |
| needle:obj_float | high | obj:plate_egg |  |  | gap 67 mm | 32 | 120-180,306-360,480-540 |  |
| needle:rat_float | high | rat:chef | prop:prop_serving_plate |  / prop_serving_plate_merged_MAT_atlas_2 | gap 62 mm | 30 | 126-180,306-360,486-540 |  |
| poke:prop_prop | high | kitchen | obj:spider | kitchen_cabinets / spider_basket | depth 31 mm | 34 | 24.4-27.5,61.4-80.5 |  |
| needle:rat_float | high | rat:blancher | kitchen |  / kitchen_cabinets | gap 35 mm | 23 | 126-132,180,306-360,486-540 |  |
| poke:rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (toeR) | depth 32 mm | 24 | 25-26.5,61.4-80.5 |  |
| poke:rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (head) | depth 32 mm | 20 | 62-79.5 |  |
| rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (tail_01) | depth 26 mm | 39 | 18,72-294 |  |
| needle:rat_float | high | rat:scallion_wash | kitchen |  / kitchen_counter | gap 251 mm | 15 | 138-174,498-540 |  |
| needle:prop_prop | high | kitchen | obj:spider | kitchen_cabinets / spider_basket | depth 31 mm | 22 | 300-360,480-540 |  |
| needle:prop_prop | high | obj:bowl_1 | prop:prop_dish_rack | bowl_1 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 11 | 120-180 |  |
| needle:prop_prop | high | obj:bowl_2 | prop:prop_dish_rack | bowl_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 34 mm | 11 | 120-180 |  |
| needle:prop_prop | high | obj:bowl_3 | prop:prop_dish_rack | bowl_3 / prop_dish_rack_merged_MAT_atlas_2 | depth 50 mm | 11 | 120-180 |  |
| needle:rat_float | high | rat:noodle_cook | kitchen |  / kitchen_cabinets | gap 84 mm | 10 | 486-540 |  |
| rat_float | high | rat:porter_a | kitchen |  / fridge_door_l | gap 247 mm | 9 | 12,282,306-336,354 |  |
| rat_prop | high | kitchen | rat:porter_a | kitchen_counter / porter_a (thighL) | depth 29 mm | 22 | 6-12,24-30,60-84,120,144,180,216,234,258… |  |
| needle:rat_prop | high | obj:bowl_1 | rat:scallion_cut | bowl_1 / scallion_cut (tail_01) | depth 50 mm | 8 | 498-540 |  |
| rat_prop | high | kitchen | rat:peeler_1 | kitchen_cabinets / peeler_1 (toeL) | depth 32 mm | 11 | 18,60,102,126,144,174,204,234,438,564,58… |  |
| rat_float | high | rat:porter_b | kitchen |  / kitchen_cabinets | gap 478 mm | 7 | 6-18,264,510-522 |  |
| needle:rat_prop | high | kitchen | rat:blancher | kitchen_cabinets / blancher (footR) | depth 32 mm | 10 | 120-144,156-162,180,300,480 |  |
| needle:rat_prop | high | obj:bowl_2 | rat:cracker_1 | bowl_2 / cracker_1 (thighR) | depth 39 mm | 6 | 504,516-540 |  |
| obj_float | high | obj:scallions |  |  | gap 46 mm | 5 | 0-12,30-36 |  |
| rat_float | high | rat:scallion_wash | kitchen |  / kitchen_counter | gap 374 mm | 5 | 30-36,66,528-534 |  |
| needle:rat_prop | high | obj:bowl_1 | rat:cracker_1 | bowl_1 / cracker_1 (ear_01R) | depth 32 mm | 9 | 300,318-360 |  |
| held_vs_surface | high | kitchen | obj:wok_spoon | kitchen_counter / spoon | depth 49 mm | 3 | 324-330,402 |  |
| rat_prop | high | obj:bowl_1 | rat:scallion_cut | bowl_1 / scallion_cut (ear_01R) | depth 41 mm | 3 | 348,456-462 |  |
| rat_prop | high | obj:bowl_1 | rat:plater | bowl_1 / plater (ear_01R) | depth 35 mm | 3 | 414-420,498 |  |
| needle:rat_sunk | high | rat:noodle_cook | prop:prop_cookbooks |  / prop_cookbooks_merged_MAT_atlas_2 | depth 59 mm | 3 | 126-132,180 |  |
| poke:rat_float | high | rat:blancher | kitchen |  / kitchen_cabinets | gap 37 mm | 3 | 61.4,78-80.5 |  |
| needle:rat_prop | high | obj:bowl_3 | rat:porter_b | bowl_3 / porter_b (thighR) | depth 40 mm | 3 | 312,342,360 |  |
| poke:rat_prop | high | prop:stand_noodle_cook | rat:blancher | stand_noodle_cook_body / blancher (tail_02) | depth 31 mm | 10 | 63-68 |  |
| rat_prop | high | obj:bowl_3 | rat:plater | bowl_3 / plater (thighL) | depth 34 mm | 2 | 450,492 |  |
| poke:rat_prop | high | prop:stand_blancher | rat:blancher | stand_blancher_body / blancher (head) | depth 34 mm | 2 | 77-77.4 |  |
| needle:rat_sunk | high | rat:peeler_2 | obj:bowl_3 |  | depth 45 mm | 2 | 318,498 |  |
| needle:rat_prop | high | obj:bowl_3 | rat:peeler_2 | bowl_3 / peeler_2 (shinL) | depth 44 mm | 2 | 318,498 |  |
| rat_sunk | high | rat:scorer | prop:prop_board |  / prop_board_merged_MAT_atlas_2 | depth 38 mm | 1 | 6 |  |
| held_vs_surface | high | obj:bowl_2 | obj:pot | bowl_2 / prop_pot_merged_MAT_atlas_2 | depth 39 mm | 1 | 30 |  |
| rat_float | high | rat:peeler_1 | kitchen |  / kitchen_cabinets | gap 65 mm | 1 | 72 |  |
| rat_float | high | rat:chopper | kitchen |  / kitchen_cabinets | gap 56 mm | 1 | 114 |  |
| rat_sunk | high | rat:blancher | prop:stand_blancher |  / stand_blancher_body | depth 36 mm | 1 | 138 |  |
| rat_sunk | high | rat:blancher | obj:pot |  / prop_pot_merged_MAT_atlas_2 | depth 40 mm | 1 | 156 |  |
| rat_sunk | high | rat:peeler_1 | kitchen |  / kitchen_cabinets | depth 57 mm | 1 | 204 |  |
| rat_prop | high | obj:bowl_1 | rat:porter_b | bowl_1 / porter_b (thighR) | depth 37 mm | 1 | 252 |  |
| rat_sunk | high | rat:porter_a | kitchen |  / kitchen_counter | depth 43 mm | 1 | 258 |  |
| rat_sunk | high | rat:porter_b | prop:prop_dish_rack |  / prop_dish_rack_merged_MAT_atlas_2 | depth 36 mm | 1 | 276 |  |
| rat_prop | high | obj:bowl_2 | rat:peeler_1 | bowl_2 / peeler_1 (neck) | depth 46 mm | 1 | 282 |  |
| rat_prop | high | obj:bowl_3 | rat:peeler_1 | bowl_3 / peeler_1 (ear_01L) | depth 47 mm | 1 | 282 |  |
| rat_prop | high | obj:bowl_3 | rat:porter_a | bowl_3 / porter_a (shinR) | depth 35 mm | 1 | 366 |  |
| rat_sunk | high | rat:chef | obj:egg_bowl |  / egg_bowl | depth 45 mm | 1 | 390 |  |
| prop_prop | high | kitchen | obj:noodle_clump_1 | kitchen_counter / dyn_noodles_cooked_merged_FOOD_atlas_18 | depth 48 mm | 1 | 408 |  |
| rat_prop | high | obj:bowl_2 | rat:plater | bowl_2 / plater (tail_01) | depth 50 mm | 1 | 498 |  |
| rat_prop | high | obj:bowl_1 | rat:chef | bowl_1 / chef (forearmL) | depth 46 mm | 1 | 516 |  |
| poke:rat_sunk | high | rat:peeler_2 | obj:ice_bath |  / prop_ice_bath_merged_MAT_atlas_2 | depth 57 mm | 1 | 62 |  |
| poke:rat_sunk | high | rat:noodle_cook | kitchen |  / kitchen_cabinets | depth 49 mm | 1 | 64.4 |  |
| poke:rat_sunk | high | rat:blancher | obj:dish_greens |  | depth 37 mm | 1 | 26.5 |  |
| poke:held_vs_surface | high | kitchen | obj:scallions | kitchen_counter / scal_whole_leaves | depth 43 mm | 1 | 27.5 |  |
| poke:rat_sunk | high | rat:peeler_1 | kitchen |  / kitchen_cabinets | depth 45 mm | 1 | 69.4 |  |
| needle:rat_sunk | high | rat:scallion_cut | obj:bowl_1 |  / fill | depth 33 mm | 1 | 540 |  |
| needle:rat_prop | high | obj:bowl_2 | rat:chopper | bowl_2 / chopper (ear_01R) | depth 32 mm | 3 | 300-312 |  |
| needle:rat_prop | high | obj:bowl_2 | rat:porter_b | bowl_2 / porter_b (thighL) | depth 31 mm | 7 | 318-354 |  |
| held_vs_surface | high | obj:bowl_3 | obj:pot | bowl_3 / prop_pot_merged_MAT_atlas_2 | depth 32 mm | 1 | 30 |  |
| rat_prop | high | obj:bowl_2 | rat:chopper | bowl_2 / chopper (ear_01R) | depth 32 mm | 1 | 300 |  |
| rat_prop | high | prop:stand_chef | rat:chopper | stand_chef_merged_MAT_atlas_2 / chopper (spine_01) | depth 22 mm | 31 | 312-330,342-354,366-504 |  |
| needle:rat_sunk | high | rat:noodle_cook | kitchen |  / kitchen_cabinets | depth 31 mm | 3 | 306-312,360 |  |
| prop_prop | high | kitchen | obj:tomato_1 | kitchen_cabinets / tom_scored_skin | depth 32 mm | 1 | 90 |  |
| poke:obj_float | high | obj:tomato_1 |  |  | gap 28 mm | 13 | 70.5-80.5 |  |
| rat_rat | high | rat:porter_a | rat:porter_b | porter_a / porter_b (hips/head) | depth 30 mm | 6 | 6-12,342,564,582-588 |  |
| held_vs_holder | high | obj:bowl_1 | rat:scallion_wash | bowl_1 / scallion_wash (upper_armR) | depth 31 mm | 1 | 528 |  |
| held_vs_surface | high | kitchen | obj:plating_spider | kitchen_counter / spider_basket | depth 29 mm | 6 | 318-336,408,432 |  |
| rat_prop | high | obj:bowl_1 | rat:cracker_1 | bowl_1 / cracker_1 (thighL) | depth 30 mm | 1 | 300 |  |
| poke:rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (tail_02) | depth 26 mm | 15 | 69.5-80.5 |  |
| held_vs_holder | high | obj:plate_egg | rat:cracker_1 | plate_egg / cracker_1 (hips) | depth 29 mm | 4 | 336-348,384 |  |
| prop_prop | high | obj:towel | prop:prop_dish_rack | towel / prop_dish_rack_merged_MAT_atlas_2 | depth 13 mm | 100 | 0-594 |  |
| rat_prop | high | kitchen | rat:seasoner | kitchen_counter / seasoner (finger_1_02R) | depth 21 mm | 28 | 12-24,36,60,156,192,216-222,276,300-306,… |  |
| needle:held_vs_holder | high | obj:egg_bowl | rat:cracker_1 | egg_bowl / cracker_1 (hips) | depth 27 mm | 9 | 300-306,318-342,354-360 |  |
| needle:rat_prop | high | obj:plate_egg | rat:taster | plate_egg / taster (hips) | depth 26 mm | 10 | 138,156-180,300,318-324,360 |  |
| rat_rat | high | rat:chopper | rat:seasoner | chopper / seasoner (ear_01L/hips) | depth 29 mm | 1 | 390 |  |
| poke:rat_prop | high | prop:prop_mug | rat:chopper | prop_mug_merged_MAT_atlas_2 / chopper (hips) | depth 29 mm | 3 | 77-78 |  |
| rat_prop | high | obj:bowl_3 | rat:peeler_2 | bowl_3 / peeler_2 (ear_01L) | depth 29 mm | 1 | 564 |  |
| rat_prop | high | prop:prop_mug | rat:chopper | prop_mug_merged_MAT_atlas_2 / chopper (hips) | depth 29 mm | 1 | 78 |  |
| obj_float | high | obj:tomato_1 |  |  | gap 28 mm | 3 | 72-84 |  |
| poke:rat_sunk | high | rat:noodle_cook | prop:stand_porters_group |  / stand_porter_b_merged_MAT_atlas_2 | depth 28 mm | 1 | 24.4 |  |
| rat_prop | high | obj:oil_dish | rat:cracker_1 | oil_dish / cracker_1 (head) | depth 26 mm | 8 | 318,330-342,354-360,372,390 |  |
| rat_prop | high | obj:bowl_1 | rat:seasoner | bowl_1 / seasoner (chest) | depth 28 mm | 1 | 522 |  |
| rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (thighR) | depth 17 mm | 33 | 12,48-78,96-114,126,144,162,180,216,228-… |  |
| needle:rat_prop | high | prop:prop_candle | rat:plater | candle_wax / plater (spine_01) | depth 28 mm | 2 | 486-492 |  |
| poke:rat_prop | high | kitchen | rat:peeler_1 | kitchen_cabinets / peeler_1 (footL) | depth 24 mm | 11 | 61.4-69.4,76 |  |
| needle:rat_sunk | high | rat:blancher | obj:tomato_3 |  / tom_scored_skin | depth 25 mm | 7 | 138-174 |  |
| rat_prop | high | prop:stand_blancher | rat:blancher | stand_blancher_body / blancher (spine_01) | depth 26 mm | 4 | 102,138,180,192 |  |
| needle:rat_prop | high | obj:plate_egg | rat:chopper | plate_egg / chopper (hips) | depth 25 mm | 7 | 498-534 |  |
| needle:prop_prop | high | obj:dish_greens | prop:prop_mug | dish_greens / prop_mug_merged_MAT_atlas_2 | depth 23 mm | 11 | 480-540 |  |
| rat_float | high | rat:blancher | kitchen |  / kitchen_cabinets | gap 25 mm | 4 | 78,162,174,504 |  |
| rat_prop | high | kitchen | rat:scorer | kitchen_cabinets / scorer (hips) | depth 21 mm | 18 | 30,60,84-90,108-114,240,312,342,366,384,… |  |
| poke:rat_prop | high | obj:salt | rat:peeler_1 | prop_salt_merged_FOOD_atlas_6 / peeler_1 (hips) | depth 25 mm | 5 | 64.4-65.5 |  |
| rat_prop | high | obj:pot | rat:cracker_2 | prop_pot_merged_MAT_atlas_2 / cracker_2 (hips) | depth 26 mm | 1 | 48 |  |
| held_vs_surface | high | kitchen | obj:spider | kitchen_cabinets / dyn_spider_merged_MAT_atlas_2 | depth 25 mm | 5 | 96-102,126,138,168 |  |
| rat_rat | high | rat:peeler_2 | rat:plater | peeler_2 / plater (spine_01/hips) | depth 26 mm | 1 | 402 |  |
| rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (head/hips) | depth 25 mm | 3 | 36,48,120 |  |
| rat_prop | high | kitchen | rat:plater | kitchen_counter / plater (upper_armL) | depth 21 mm | 16 | 18-24,36,48,78,132,174-180,222,300-306,3… |  |
| rat_prop | high | prop:stand_noodle_cook | rat:blancher | stand_noodle_cook_body / blancher (footL) | depth 26 mm | 1 | 66 |  |
| poke:held_vs_surface | high | kitchen | obj:egg_2 | kitchen_counter / egg_whole | depth 23 mm | 10 | 61.4-65.5 |  |
| needle:rat_prop | high | obj:tomato_3 | rat:blancher | tom_scored_skin / blancher (thighL) | depth 23 mm | 8 | 120,138-174 |  |
| poke:rat_prop | high | obj:dish_greens | rat:blancher | dish_greens / blancher (thighR) | depth 25 mm | 1 | 26.5 |  |
| poke:rat_sunk | high | rat:peeler_1 | obj:ice_bath |  / prop_ice_bath_merged_MAT_atlas_2 | depth 25 mm | 1 | 72.5 |  |
| rat_rat | high | rat:chopper | rat:peeler_1 | chopper / peeler_1 (hips/hips) | depth 25 mm | 1 | 54 |  |
| rat_prop | high | obj:dish_whites | rat:peeler_2 | dish_whites / peeler_2 (hips) | depth 25 mm | 1 | 354 |  |
| rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (hips) | depth 16 mm | 28 | 30-60,72-78,90-120,132-138,162-168,180-2… |  |
| rat_rat | high | rat:chef | rat:taster | chef / taster (hips/tail_01) | depth 24 mm | 5 | 312-330,510 |  |
| needle:held_vs_holder | high | obj:tomato_1 | rat:chopper | tom_whole_skin / chopper (head) | depth 24 mm | 3 | 300-312 |  |
| prop_prop | high | obj:bowl_1 | obj:towel | bowl_1 / towel | depth 9 mm | 51 | 0-252,552-594 |  |
| held_vs_holder | high | obj:oil_dish | rat:chef | oil_dish / chef (ear_01L) | depth 25 mm | 1 | 306 |  |
| held_vs_holder | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (ear_01L) | depth 24 mm | 2 | 450,462 |  |
| held_vs_surface | high | kitchen | obj:pot | kitchen_cabinets / prop_pot_merged_MAT_atlas_2 | depth 25 mm | 1 | 354 |  |
| poke:rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (hips) | depth 16 mm | 26 | 26.5-27.5,61.4-80.5 |  |
| rat_prop | high | obj:bowl_1 | rat:scallion_wash | bowl_1 / scallion_wash (thighR) | depth 25 mm | 1 | 552 |  |
| rat_rat | high | rat:cracker_1 | rat:taster | cracker_1 / taster (hips/head) | depth 23 mm | 6 | 306,318,384,396-408 |  |
| held_vs_holder | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (ear_01L) | depth 24 mm | 1 | 354 |  |
| poke:prop_prop | high | obj:towel | prop:prop_dish_rack | towel / prop_dish_rack_merged_MAT_atlas_2 | depth 13 mm | 34 | 24.4-27.5,61.4-80.5 |  |
| poke:rat_prop | high | obj:dish_whites | rat:scallion_wash | dish_whites / scallion_wash (thighR) | depth 24 mm | 1 | 66.5 |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 1 | 132 |  |
| rat_prop | high | prop:stand_porters_group | rat:blancher | stand_porter_a_merged_MAT_atlas_2 / blancher (hips) | depth 24 mm | 2 | 6,30 |  |
| held_vs_holder | high | obj:tomato_2 | rat:chopper | tom_whole_skin / chopper (head) | depth 24 mm | 1 | 6 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 1 | 168 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 1 | 210 |  |
| held_vs_holder | high | obj:tomato_1 | rat:chopper | tom_whole_skin / chopper (head) | depth 24 mm | 1 | 300 |  |
| held_vs_holder | high | obj:tomato_1 | rat:scorer | tom_whole_skin / scorer (head) | depth 24 mm | 1 | 6 |  |
| needle:prop_prop | high | obj:towel | prop:prop_dish_rack | towel / prop_dish_rack_merged_MAT_atlas_2 | depth 13 mm | 33 | 120-180,300-360,480-540 |  |
| poke:held_vs_surface | high | obj:tomato_2 | obj:tomato_3 | tom_scored_skin / tom_scored_skin | depth 24 mm | 2 | 76.4-77 |  |
| prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 100 | 0-594 |  |
| held_vs_holder | high | obj:tomato_1 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 1 | 162 |  |
| held_vs_holder | high | obj:tomato_3 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 24 mm | 1 | 240 |  |
| needle:rat_prop | high | obj:ladle | rat:cracker_1 | dyn_ladle_merged_MAT_atlas_2 / cracker_1 (hips) | depth 23 mm | 4 | 516-522,534-540 |  |
| needle:rat_rat | high | rat:blancher | rat:noodle_cook | blancher / noodle_cook (spine_01/spine_02) | depth 21 mm | 10 | 306-360 |  |
| rat_prop | high | obj:tomato_1 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 24 mm | 1 | 144 |  |
| poke:rat_prop | high | obj:ice_bath | rat:peeler_1 | prop_ice_bath_merged_MAT_atlas_2 / peeler_1 (spine_01) | depth 23 mm | 4 | 62.4-63.5,72.5 |  |
| prop_prop | high | obj:dish_greens | prop:prop_mug | dish_greens / prop_mug_merged_MAT_atlas_2 | depth 23 mm | 2 | 480-486 |  |
| poke:rat_prop | high | kitchen | rat:plater | kitchen_counter / plater (finger_1_02R) | depth 20 mm | 11 | 24.4-27.5,67.4-70,77-80.5 |  |
| poke:rat_rat | high | rat:peeler_2 | rat:taster | peeler_2 / taster (thighR/spine_01) | depth 23 mm | 4 | 62.4-63.5,72.5 |  |
| prop_prop | high | obj:tomato_2 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 23 mm | 1 | 0 |  |
| rat_prop | high | obj:oil_dish | rat:chef | oil_dish / chef (shinR) | depth 23 mm | 1 | 390 |  |
| held_vs_surface | high | obj:tomato_1 | obj:tomato_3 | tom_scored_skin / tom_scored_skin | depth 23 mm | 1 | 54 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:chopper | tom_scored_skin / chopper (tail_03) | depth 23 mm | 3 | 61.4,72.5-74.4 |  |
| poke:rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (spine_01/head) | depth 22 mm | 5 | 65.5-72.5 |  |
| rat_rat | high | rat:peeler_1 | rat:peeler_2 | peeler_1 / peeler_2 (spine_01/head) | depth 23 mm | 1 | 510 |  |
| needle:rat_rat | high | rat:cracker_2 | rat:porter_a | cracker_2 / porter_a (head/head) | depth 20 mm | 11 | 144-150,162,318-360 |  |
| rat_prop | high | obj:tomato_3 | rat:blancher | tom_scored_skin / blancher (ear_01L) | depth 22 mm | 3 | 120,132,162 |  |
| needle:rat_prop | high | obj:oil_dish | rat:scallion_cut | oil_dish / scallion_cut (tail_03) | depth 21 mm | 6 | 306-318,342-354 |  |
| held_vs_surface | high | obj:tomato_2 | obj:tomato_3 | tom_scored_skin / tom_scored_skin | depth 23 mm | 1 | 114 |  |
| rat_prop | high | obj:wok_eggs | rat:cracker_1 | scrambled_egg / cracker_1 (thighL) | depth 22 mm | 3 | 348,372,384 |  |
| prop_prop | high | kitchen | obj:egg_bowl | kitchen_cabinets / egg_bowl | depth 8 mm | 46 | 324-594 |  |
| rat_rat | high | rat:chopper | rat:taster | chopper / taster (thighR/hips) | depth 23 mm | 1 | 528 |  |
| rat_prop | high | obj:plating_spider | rat:scallion_cut | spider_basket / scallion_cut (shinR) | depth 22 mm | 1 | 348 |  |
| rat_rat | high | rat:blancher | rat:scallion_cut | blancher / scallion_cut (hips/head) | depth 22 mm | 2 | 510,540 |  |
| poke:rat_rat | high | rat:cracker_1 | rat:seasoner | cracker_1 / seasoner (head/spine_01) | depth 21 mm | 5 | 61.4-63.5 |  |
| rat_prop | high | obj:tomato_3 | rat:peeler_2 | tom_peeling_skin / peeler_2 (head) | depth 22 mm | 1 | 228 |  |
| rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (head) | depth 13 mm | 30 | 0-6,18,42,66,84-96,126-132,198-216,246-2… |  |
| poke:rat_prop | high | obj:dish_whites | rat:blancher | dish_whites / blancher (head) | depth 22 mm | 1 | 26.5 |  |
| held_vs_surface | high | kitchen | obj:egg_1 | kitchen_counter / egg_whole | depth 22 mm | 1 | 36 |  |
| poke:rat_rat | high | rat:scallion_cut | rat:scallion_wash | scallion_cut / scallion_wash (spine_01/upper_armL) | depth 19 mm | 9 | 61.4-65.5 |  |
| rat_rat | high | rat:peeler_2 | rat:porter_a | peeler_2 / porter_a (head/spine_01) | depth 21 mm | 3 | 264,528,546 |  |
| needle:rat_prop | high | obj:bowl_2 | rat:scallion_cut | bowl_2 / scallion_cut (ear_01R) | depth 20 mm | 5 | 138-150,504-510 |  |
| rat_rat | high | rat:blancher | rat:scorer | blancher / scorer (spine_01/hips) | depth 22 mm | 1 | 90 |  |
| held_vs_surface | high | kitchen | obj:egg_4 | kitchen_counter / egg_whole | depth 22 mm | 1 | 114 |  |
| prop_prop | high | obj:tomato_1 | obj:tomato_2 | tom_whole_skin / tom_whole_skin | depth 22 mm | 1 | 0 |  |
| prop_prop | high | obj:tomato_2 | obj:tomato_3 | tom_whole_skin / tom_whole_skin | depth 22 mm | 1 | 0 |  |
| rat_prop | high | prop:prop_cookbooks | rat:blancher | prop_cookbooks_merged_MAT_atlas_2 / blancher (handL) | depth 12 mm | 30 | 0,18,72,210,228-240,252-258,270-288,312,… |  |
| held_vs_surface | high | kitchen | obj:egg_3 | kitchen_counter / egg_whole | depth 22 mm | 1 | 90 |  |
| rat_prop | high | obj:dish_greens | rat:scallion_cut | dish_greens / scallion_cut (thighR) | depth 21 mm | 1 | 468 |  |
| rat_prop | high | obj:bowl_2 | rat:scallion_cut | bowl_2 / scallion_cut (thighR) | depth 21 mm | 3 | 510-522 |  |
| needle:rat_prop | high | obj:bowl_3 | rat:scallion_cut | bowl_3 / scallion_cut (ear_01R) | depth 21 mm | 2 | 150,480 |  |
| rat_prop | high | obj:wok_spoon | rat:peeler_2 | spoon / peeler_2 (hips) | depth 20 mm | 4 | 156,192-198,234 |  |
| rat_prop | high | obj:dish_whites | rat:chef | dish_whites / chef (ear_01L) | depth 21 mm | 1 | 390 |  |
| rat_prop | high | obj:egg_bowl | rat:taster | egg_bowl / taster (spine_02) | depth 21 mm | 2 | 306,318 |  |
| rat_prop | high | obj:bowl_3 | rat:scallion_cut | bowl_3 / scallion_cut (ear_01R) | depth 21 mm | 2 | 480,558 |  |
| rat_prop | high | obj:tomato_1 | rat:chopper | tom_whole_skin / chopper (ear_01L) | depth 20 mm | 3 | 12,276-282 |  |
| rat_prop | high | prop:prop_serving_plate | rat:chef | prop_serving_plate_merged_MAT_atlas_2 / chef (hips) | depth 20 mm | 3 | 396-408 |  |
| needle:rat_prop | high | obj:bowl_3 | rat:cracker_1 | bowl_3 / cracker_1 (tail_03) | depth 20 mm | 3 | 504-510,528 |  |
| poke:rat_rat | high | rat:cracker_2 | rat:scorer | cracker_2 / scorer (hips/hips) | depth 20 mm | 3 | 75-76 |  |
| needle:held_vs_holder | high | obj:oil_dish | rat:taster | oil_dish / taster (forearmL) | depth 20 mm | 2 | 300,360 |  |
| poke:rat_prop | high | kitchen | rat:seasoner | kitchen_counter / seasoner (finger_1_02R) | depth 16 mm | 14 | 24.4-27.5,61.4-76.4 |  |
| rat_rat | high | rat:cracker_1 | rat:seasoner | cracker_1 / seasoner (head/spine_02) | depth 20 mm | 2 | 60,114 |  |
| held_vs_holder | high | obj:colander | rat:plater | prop_colander_merged_MAT_atlas_2 / plater (spine_02) | depth 20 mm | 2 | 402,444 |  |
| needle:rat_prop | high | kitchen | rat:plater | kitchen_counter / plater (forearmL) | depth 19 mm | 5 | 300,480-492,516 |  |
| held_vs_holder | high | obj:egg_1 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 20 mm | 1 | 30 |  |
| held_vs_holder | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (head) | depth 20 mm | 1 | 108 |  |
| rat_prop | high | obj:tomato_1 | rat:scorer | tom_peeled_flesh / scorer (ear_01L) | depth 20 mm | 1 | 162 |  |
| poke:held_vs_holder | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 20 mm | 1 | 80.5 |  |
| rat_prop | high | obj:tomato_2 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (head) | depth 20 mm | 1 | 204 |  |
| rat_prop | high | obj:plate_egg | rat:taster | plate_egg / taster (shoulderL) | depth 18 mm | 8 | 300-306,318,360,384,396-408 |  |
| rat_sunk | high | rat:blancher | kitchen |  / kitchen_cabinets | depth 20 mm | 1 | 84 |  |
| rat_prop | high | prop:prop_dish_rack | rat:porter_b | prop_dish_rack_merged_MAT_atlas_2 / porter_b (shoulderR) | depth 19 mm | 2 | 252,276 |  |
| poke:rat_rat | high | rat:cracker_2 | rat:seasoner | cracker_2 / seasoner (spine_02/ear_01L) | depth 19 mm | 2 | 27.5,80.5 |  |
| poke:rat_rat | high | rat:blancher | rat:porter_b | blancher / porter_b (head/spine_02) | depth 20 mm | 1 | 27.5 |  |
| poke:prop_prop | high | obj:bowl_1 | obj:towel | bowl_1 / towel | depth 9 mm | 34 | 24.4-27.5,61.4-80.5 |  |
| rat_prop | high | kitchen | rat:peeler_2 | kitchen_counter / peeler_2 (forearmL) | depth 17 mm | 9 | 18,318-324,342,408-414,498,528,594 |  |
| poke:rat_prop | high | obj:egg_2 | rat:cracker_2 | egg_cracked / cracker_2 (forearmL) | depth 18 mm | 5 | 66.5-72.5 |  |
| rat_prop | high | obj:egg_bowl | rat:chef | egg_bowl / chef (spine_01) | depth 19 mm | 1 | 390 |  |
| rat_prop | high | prop:prop_board | rat:scorer | prop_board_merged_MAT_atlas_2 / scorer (forearmR) | depth 19 mm | 3 | 6-12,282 |  |
| rat_prop | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (spine_02) | depth 17 mm | 8 | 18,312-348 |  |
| rat_prop | high | obj:ladle | rat:porter_b | dyn_ladle_merged_MAT_atlas_2 / porter_b (hips) | depth 19 mm | 1 | 18 |  |
| rat_prop | high | prop:prop_dish_rack | rat:scallion_wash | prop_dish_rack_merged_MAT_atlas_2 / scallion_wash (spine_02) | depth 19 mm | 1 | 552 |  |
| held_vs_holder | high | obj:bowl_1 | rat:porter_b | bowl_1 / porter_b (thighR) | depth 19 mm | 1 | 258 |  |
| rat_rat | high | rat:scallion_cut | rat:scallion_wash | scallion_cut / scallion_wash (spine_01/ear_01L) | depth 19 mm | 2 | 54-60 |  |
| rat_prop | high | obj:dish_greens | rat:scallion_wash | dish_greens / scallion_wash (forearmR) | depth 19 mm | 1 | 66 |  |
| rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter / cracker_2 (forearmL) | depth 16 mm | 10 | 72,168,234,282,366,408,468,492,558,576 |  |
| rat_prop | high | prop:prop_board | rat:chopper | prop_board_merged_MAT_atlas_2 / chopper (hips) | depth 18 mm | 3 | 6,18,534 |  |
| poke:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 34 | 24.4-27.5,61.4-80.5 |  |
| held_vs_surface | high | obj:tomato_2 | prop:prop_board | tom_whole_skin / prop_board_merged_MAT_atlas_2 | depth 19 mm | 1 | 6 |  |
| rat_rat | high | rat:porter_a | rat:scallion_cut | porter_a / scallion_cut (tail_03/thighR) | depth 18 mm | 1 | 378 |  |
| rat_rat | high | rat:cracker_1 | rat:scallion_cut | cracker_1 / scallion_cut (tail_03/thighR) | depth 18 mm | 3 | 306-312,342 |  |
| needle:prop_prop | high | kitchen | obj:long_chopsticks | kitchen_cabinets / dyn_chopsticks_b | depth 8 mm | 33 | 120-180,300-360,480-540 |  |
| needle:rat_prop | high | prop:prop_cookbooks | rat:noodle_cook | prop_cookbooks_merged_MAT_atlas_2 / noodle_cook (tail_01) | depth 12 mm | 20 | 126-180,306-360 |  |
| needle:rat_prop | high | obj:dish_whites | rat:scallion_cut | dish_whites / scallion_cut (tail_03) | depth 18 mm | 1 | 120 |  |
| poke:held_vs_surface | high | obj:egg_3 | obj:egg_4 | egg_whole / egg_whole | depth 18 mm | 1 | 80.5 |  |
| poke:held_vs_surface | high | obj:knife | prop:prop_board | dyn_knife_merged_MAT_atlas_2 / prop_board_merged_MAT_atlas_2 | depth 18 mm | 3 | 24.4-26.5 |  |
| poke:rat_prop | high | obj:spider | rat:peeler_1 | spider_basket / peeler_1 (upper_armR) | depth 18 mm | 3 | 69.4-70.5 |  |
| rat_sunk | high | rat:scorer | kitchen |  / kitchen_cabinets | depth 18 mm | 1 | 90 |  |
| rat_rat | high | rat:porter_a | rat:scallion_wash | porter_a / scallion_wash (head/ear_01L) | depth 16 mm | 8 | 408-414,426-432,456-462,486-492 |  |
| held_vs_surface | high | obj:tomato_1 | prop:prop_board | tom_whole_skin / prop_board_merged_MAT_atlas_2 | depth 18 mm | 1 | 6 |  |
| held_vs_holder | high | obj:salt | rat:seasoner | prop_salt_merged_MAT_atlas_2 / seasoner (spine_02) | depth 18 mm | 2 | 150,162 |  |
| rat_prop | high | obj:colander | rat:cracker_1 | colander_body / cracker_1 (spine_01) | depth 17 mm | 5 | 414-438 |  |
| rat_prop | high | obj:bowl_3 | rat:cracker_2 | bowl_3 / cracker_2 (tail_03) | depth 18 mm | 1 | 510 |  |
| prop_prop | high | obj:tomato_1 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 18 mm | 1 | 0 |  |
| rat_prop | high | obj:pot | rat:seasoner | prop_pot_merged_MAT_atlas_2 / seasoner (shoulderR) | depth 18 mm | 1 | 48 |  |
| rat_prop | high | prop:prop_board | rat:porter_a | prop_board_merged_MAT_atlas_2 / porter_a (footR) | depth 18 mm | 1 | 372 |  |
| prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 39 | 0-24,396-594 |  |
| rat_prop | high | obj:egg_1 | rat:porter_a | egg_whole / porter_a (head) | depth 18 mm | 1 | 18 |  |
| rat_prop | high | prop:stand_noodle_cook | rat:porter_a | stand_noodle_cook_body / porter_a (finger_4_02L) | depth 18 mm | 1 | 348 |  |
| held_vs_holder | high | obj:carton | rat:porter_a | carton / porter_a (ear_01R) | depth 18 mm | 1 | 18 |  |
| rat_prop | high | obj:carton | rat:cracker_2 | carton / cracker_2 (ear_01L) | depth 17 mm | 2 | 108,138 |  |
| rat_prop | high | obj:wok_spoon | rat:cracker_1 | spoon / cracker_1 (head) | depth 15 mm | 7 | 426-444,462-474 |  |
| poke:rat_prop | high | prop:stand_porters_group | rat:noodle_cook | stand_porter_b_merged_MAT_atlas_2 / noodle_cook (forearmR) | depth 17 mm | 1 | 24.4 |  |
| rat_rat | high | rat:peeler_2 | rat:scallion_cut | peeler_2 / scallion_cut (spine_01/ear_01R) | depth 17 mm | 1 | 354 |  |
| rat_rat | high | rat:chef | rat:cracker_1 | chef / cracker_1 (tail_03/hips) | depth 17 mm | 1 | 390 |  |
| poke:rat_sunk | high | rat:noodle_cook | obj:long_chopsticks |  / dyn_chopsticks_b | depth 17 mm | 1 | 69.4 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:noodle_cook | prop_fruit_bowl_merged_FOOD_atlas_16 / noodle_cook (tail_01) | depth 17 mm | 1 | 36 |  |
| held_vs_holder | high | obj:oil_dish | rat:taster | oil_dish / taster (upper_armL) | depth 17 mm | 1 | 300 |  |
| rat_prop | high | obj:pot | rat:scallion_cut | prop_pot_merged_MAT_atlas_2 / scallion_cut (shoulderL) | depth 17 mm | 1 | 378 |  |
| rat_rat | high | rat:chef | rat:porter_a | chef / porter_a (hips/spine_01) | depth 17 mm | 1 | 510 |  |
| prop_prop | high | obj:tomato_3 | prop:prop_fruit_bowl | tom_whole_skin / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 16 mm | 3 | 0-12 |  |
| rat_prop | high | kitchen | rat:chopper | kitchen_counter / chopper (finger_1_02R) | depth 12 mm | 15 | 12,48,72,132,192,222,276-288,336,360,402… |  |
| poke:held_vs_surface | high | obj:carton | obj:egg_3 | carton / egg_whole | depth 17 mm | 1 | 80.5 |  |
| poke:rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (spine_02) | depth 13 mm | 13 | 69.4-79.5 |  |
| held_vs_surface | high | obj:pot | prop:prop_fruit_bowl | prop_pot_merged_MAT_atlas_2 / prop_fruit_bowl_merged_FOOD_atlas_16 | depth 17 mm | 1 | 36 |  |
| needle:rat_prop | high | obj:tasting_spoon | rat:scallion_cut | tasting_spoon / scallion_cut (thighR) | depth 14 mm | 9 | 300-318,336-360 |  |
| needle:rat_prop | high | obj:tomato_2 | rat:blancher | tom_scored_skin / blancher (forearmR) | depth 17 mm | 1 | 138 |  |
| poke:rat_prop | high | obj:brush | rat:scorer | brush / scorer (thighR) | depth 16 mm | 2 | 26.5-27.5 |  |
| rat_prop | high | prop:stand_chef | rat:taster | stand_chef_merged_MAT_atlas_2 / taster (spine_01) | depth 16 mm | 3 | 306,318,384 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:porter_b | prop_fruit_bowl_merged_MAT_atlas_2 / porter_b (spine_01) | depth 17 mm | 1 | 378 |  |
| rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (footR) | depth 9 mm | 22 | 72,84-102,114-126,138,150-156,168-210,24… |  |
| rat_prop | high | obj:egg_2 | rat:porter_a | egg_whole / porter_a (neck) | depth 16 mm | 1 | 18 |  |
| poke:rat_rat | high | rat:porter_b | rat:scallion_wash | porter_b / scallion_wash (spine_02/finger_2_02L) | depth 16 mm | 1 | 68 |  |
| rat_prop | high | obj:spider | rat:peeler_1 | dyn_spider_merged_MAT_atlas_2 / peeler_1 (spine_01) | depth 16 mm | 2 | 72,204 |  |
| rat_prop | high | kitchen | rat:scallion_wash | kitchen_counter / scallion_wash (finger_4_01R) | depth 13 mm | 10 | 12,144,168,180-186,216,246,264,342,588 |  |
| rat_rat | high | rat:blancher | rat:noodle_cook | blancher / noodle_cook (thighL/hips) | depth 16 mm | 1 | 576 |  |
| poke:rat_rat | high | rat:chopper | rat:scorer | chopper / scorer (spine_01/ear_01R) | depth 16 mm | 1 | 72.5 |  |
| rat_prop | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (forearmR) | depth 16 mm | 1 | 120 |  |
| needle:rat_prop | high | obj:egg_4 | rat:cracker_2 | egg_whole / cracker_2 (forearmR) | depth 16 mm | 1 | 120 |  |
| rat_prop | high | prop:prop_board | rat:peeler_2 | prop_board_merged_MAT_atlas_2 / peeler_2 (spine_01) | depth 16 mm | 2 | 246,534 |  |
| rat_prop | high | prop:stand_chef | rat:blancher | stand_chef_merged_MAT_atlas_2 / blancher (head) | depth 16 mm | 1 | 12 |  |
| rat_rat | high | rat:cracker_2 | rat:seasoner | cracker_2 / seasoner (ear_01R/head) | depth 16 mm | 1 | 36 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:scorer | tom_scored_skin / scorer (spine_01) | depth 15 mm | 2 | 72.5-74.4 |  |
| poke:rat_prop | high | kitchen | rat:chopper | kitchen_counter / chopper (tail_14) | depth 15 mm | 2 | 68-71.5 |  |
| rat_prop | high | obj:egg_3 | rat:cracker_2 | egg_cracked / cracker_2 (forearmL) | depth 15 mm | 1 | 96 |  |
| poke:rat_prop | high | kitchen | rat:cracker_1 | kitchen_counter / cracker_1 (finger_4_02R) | depth 15 mm | 3 | 72.5-76 |  |
| rat_prop | high | prop:prop_mug | rat:plater | prop_mug_merged_MAT_atlas_2 / plater (neck) | depth 15 mm | 1 | 492 |  |
| held_vs_holder | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (spine_02) | depth 15 mm | 2 | 84,96 |  |
| held_vs_holder | high | obj:pot | rat:porter_a | prop_pot_merged_MAT_atlas_2 / porter_a (spine_01) | depth 15 mm | 1 | 354 |  |
| held_vs_holder | high | obj:tomato_2 | rat:peeler_2 | tom_peeled_flesh / peeler_2 (shoulderL) | depth 15 mm | 1 | 198 |  |
| poke:held_vs_surface | high | kitchen | obj:tomato_1 | kitchen_cabinets / tom_scored_skin | depth 14 mm | 2 | 67.5-70 |  |
| poke:rat_prop | high | kitchen | rat:peeler_2 | kitchen_cabinets / peeler_2 (hips) | depth 13 mm | 7 | 66.5-71.5 |  |
| rat_prop | high | obj:ice_bath | rat:peeler_1 | prop_ice_bath_merged_MAT_atlas_2 / peeler_1 (head) | depth 14 mm | 4 | 132,174,210-216 |  |
| poke:rat_prop | high | prop:prop_cookbooks | rat:blancher | prop_cookbooks_merged_MAT_atlas_2 / blancher (head) | depth 12 mm | 9 | 69.4-76 |  |
| prop_prop | high | obj:tomato_1 | prop:prop_board | tom_quartered_1_1 / prop_board_merged_MAT_atlas_2 | depth 15 mm | 1 | 288 |  |
| rat_prop | high | prop:prop_dish_rack | rat:noodle_cook | prop_dish_rack_merged_MAT_atlas_2 / noodle_cook (spine_01) | depth 14 mm | 1 | 6 |  |
| rat_rat | high | rat:chopper | rat:scorer | chopper / scorer (ear_01R/shoulderL) | depth 14 mm | 2 | 36,276 |  |
| rat_prop | high | obj:tomato_3 | rat:peeler_1 | tom_blanched_skin / peeler_1 (head) | depth 14 mm | 2 | 204,222 |  |
| rat_rat | high | rat:noodle_cook | rat:plater | noodle_cook / plater (ear_01R/head) | depth 14 mm | 1 | 0 |  |
| rat_prop | high | prop:prop_board | rat:cracker_2 | prop_board_merged_MAT_atlas_2 / cracker_2 (thighL) | depth 14 mm | 1 | 138 |  |
| rat_prop | high | obj:carton | rat:chopper | carton / chopper (upper_armR) | depth 14 mm | 1 | 288 |  |
| poke:rat_sunk | high | rat:blancher | prop:stand_blancher |  / stand_blancher_body | depth 14 mm | 1 | 77.4 |  |
| rat_prop | high | obj:brush | rat:porter_a | brush / porter_a (hips) | depth 14 mm | 1 | 372 |  |
| held_vs_surface | high | obj:recipe_card | obj:tomato_1 | recipe_card / tom_scored_skin | depth 14 mm | 1 | 60 |  |
| needle:rat_prop | high | prop:stand_porters_group | rat:scallion_wash | stand_porter_a_merged_MAT_atlas_2 / scallion_wash (finger_1_02L) | depth 14 mm | 1 | 492 |  |
| held_vs_holder | high | obj:egg_bowl | rat:chef | egg_bowl / chef (neck) | depth 14 mm | 2 | 312-318 |  |
| rat_prop | high | obj:tasting_spoon | rat:cracker_1 | tasting_spoon / cracker_1 (tail_01) | depth 13 mm | 5 | 306,348-354,366,378 |  |
| poke:rat_prop | high | obj:egg_2 | rat:blancher | egg_whole / blancher (head) | depth 14 mm | 1 | 24.4 |  |
| rat_prop | high | obj:dish_greens | rat:porter_a | dish_greens / porter_a (hips) | depth 14 mm | 1 | 378 |  |
| rat_prop | high | obj:pot | rat:blancher | prop_pot_merged_MAT_atlas_2 / blancher (shoulderL) | depth 13 mm | 2 | 156,204 |  |
| rat_prop | high | prop:prop_garlic | rat:porter_a | prop_garlic_merged_FOOD_atlas_6 / porter_a (shinL) | depth 14 mm | 1 | 552 |  |
| needle:held_vs_surface | high | obj:bowl_1 | obj:egg_bowl | bowl_1 / egg_bowl | depth 11 mm | 10 | 306-360 |  |
| poke:rat_prop | high | kitchen | rat:porter_a | kitchen_counter / porter_a (forearmL) | depth 10 mm | 11 | 24.4,64.4-79.5 |  |
| needle:rat_prop | high | obj:tomato_3 | rat:peeler_2 | tom_whole_skin / peeler_2 (spine_01) | depth 14 mm | 1 | 330 |  |
| rat_prop | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (hips) | depth 13 mm | 2 | 162,186 |  |
| rat_prop | high | obj:compost | rat:scorer | compost_bowl / scorer (shoulderL) | depth 13 mm | 2 | 534,546 |  |
| needle:rat_rat | high | rat:cracker_2 | rat:peeler_1 | cracker_2 / peeler_1 (forearmL/chest) | depth 12 mm | 5 | 324,348-360,498 |  |
| rat_prop | high | obj:carton | rat:blancher | carton / blancher (thighR) | depth 13 mm | 1 | 48 |  |
| held_vs_holder | high | obj:bowl_2 | rat:chopper | bowl_2 / chopper (forearmL) | depth 13 mm | 1 | 534 |  |
| rat_rat | high | rat:peeler_1 | rat:porter_b | peeler_1 / porter_b (hips/thighR) | depth 12 mm | 5 | 558-570,582-588 |  |
| held_vs_holder | high | obj:knife | rat:chopper | dyn_knife_merged_MAT_atlas_2 / chopper (head) | depth 13 mm | 1 | 258 |  |
| held_vs_holder | high | obj:plate_egg | rat:taster | plate_egg / taster (shinR) | depth 13 mm | 1 | 390 |  |
| rat_prop | high | obj:noodles | rat:plater | dyn_noodles_cooked_merged_FOOD_atlas_13 / plater (chest) | depth 13 mm | 1 | 402 |  |
| poke:rat_rat | high | rat:chopper | rat:cracker_2 | chopper / cracker_2 (thighL/thighR) | depth 13 mm | 1 | 26.5 |  |
| needle:rat_prop | high | kitchen | rat:seasoner | kitchen_cabinets / seasoner (forearmR) | depth 10 mm | 9 | 126-132,300-312,324,480-492 |  |
| needle:rat_rat | high | rat:chopper | rat:seasoner | chopper / seasoner (head/head) | depth 13 mm | 2 | 324-330 |  |
| held_vs_surface | high | obj:knife | prop:prop_board | dyn_knife_merged_MAT_atlas_2 / prop_board_merged_MAT_atlas_2 | depth 13 mm | 1 | 24 |  |
| held_vs_holder | high | obj:skins_2 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (spine_01) | depth 13 mm | 1 | 192 |  |
| rat_rat | high | rat:peeler_2 | rat:scorer | peeler_2 / scorer (thighR/tail_01) | depth 12 mm | 2 | 144,552 |  |
| prop_prop | high | obj:bowl_1 | prop:stand_porters_group | bowl_1 / stand_porter_a_merged_MAT_atlas_2 | depth 12 mm | 2 | 534-540 |  |
| rat_prop | high | obj:egg_1 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 13 mm | 1 | 42 |  |
| held_vs_holder | high | obj:egg_bowl | rat:cracker_1 | egg_bowl / cracker_1 (head) | depth 12 mm | 2 | 300-306 |  |
| needle:rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (tail_07) | depth 10 mm | 9 | 126-174 |  |
| needle:rat_prop | high | misc:letterboard | rat:plater | ? / plater (thighR) | depth 10 mm | 8 | 498-540 |  |
| rat_prop | high | obj:bowl_1 | rat:porter_a | bowl_1 / porter_a (tail_04) | depth 12 mm | 1 | 510 |  |
| poke:rat_rat | high | rat:scorer | rat:seasoner | scorer / seasoner (thighL/hips) | depth 12 mm | 1 | 80.5 |  |
| needle:rat_prop | high | prop:stand_chef | rat:chopper | stand_chef_merged_MAT_atlas_2 / chopper (hips) | depth 12 mm | 1 | 480 |  |
| held_vs_surface | high | obj:tomato_1 | prop:stand_reader | tom_scored_skin / stand_reader_merged_MAT_atlas_2 | depth 12 mm | 1 | 60 |  |
| poke:rat_prop | high | kitchen | rat:taster | kitchen_counter / taster (finger_4_02R) | depth 10 mm | 7 | 24.4-25,67.4-70.5 |  |
| rat_prop | high | kitchen | rat:cracker_1 | kitchen_counter / cracker_1 (forearmL) | depth 9 mm | 11 | 72,156,186,324,354-360,426-444,558 |  |
| poke:held_vs_holder | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (head) | depth 11 mm | 3 | 24.4-26.5 |  |
| held_vs_holder | high | obj:compost | rat:porter_a | compost_bowl / porter_a (head) | depth 12 mm | 2 | 528-534 |  |
| rat_prop | high | obj:egg_bowl | rat:scallion_cut | egg_bowl / scallion_cut (head) | depth 12 mm | 1 | 342 |  |
| rat_prop | high | prop:stand_chef | rat:seasoner | stand_chef_merged_MAT_atlas_2 / seasoner (head) | depth 12 mm | 1 | 390 |  |
| rat_prop | high | obj:pot | rat:porter_b | prop_pot_merged_MAT_atlas_2 / porter_b (head) | depth 12 mm | 2 | 342,492 |  |
| needle:rat_prop | high | obj:tasting_spoon | rat:chopper | tasting_spoon / chopper (forearmR) | depth 12 mm | 2 | 510,522 |  |
| rat_prop | high | kitchen | rat:taster | kitchen_counter / taster (forearmL) | depth 10 mm | 8 | 18-24,144,174,222,240,432,576 |  |
| needle:prop_prop | high | obj:bowl_1 | obj:towel | bowl_1 / towel | depth 9 mm | 11 | 120-180 |  |
| rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (hips) | depth 6 mm | 19 | 0,24-30,48,60-66,78-84,126,180-186,204-2… |  |
| rat_prop | high | prop:prop_scallion_dishes | rat:blancher | prop_scallion_dishes_merged_MAT_atlas_2 / blancher (thighR) | depth 12 mm | 1 | 36 |  |
| rat_prop | high | kitchen | rat:scallion_cut | kitchen_counter / scallion_cut (finger_3_02R) | depth 11 mm | 4 | 36,216,510,534 |  |
| held_vs_surface | high | obj:bowl_2 | prop:prop_dish_rack | bowl_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 12 mm | 1 | 276 |  |
| rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (tail_01) | depth 9 mm | 9 | 414,426-444,462-468,480-486 |  |
| poke:rat_prop | high | prop:prop_candle | rat:seasoner | candle_wax / seasoner (hips) | depth 9 mm | 8 | 65.5-66.5,74.4-77 |  |
| rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (footL) | depth 6 mm | 17 | 12,186,234-240,258,282,306,330-336,354-3… |  |
| needle:rat_rat | high | rat:porter_b | rat:scallion_wash | porter_b / scallion_wash (spine_02/tail_07) | depth 11 mm | 2 | 126-132 |  |
| held_vs_holder | high | obj:pot | rat:porter_b | prop_pot_merged_MAT_atlas_2 / porter_b (head) | depth 12 mm | 1 | 354 |  |
| poke:rat_sunk | high | rat:chopper | obj:paring_knife |  / dyn_knife_merged_MAT_atlas_2 | depth 12 mm | 1 | 76.4 |  |
| needle:rat_rat | high | rat:chef | rat:scallion_cut | chef / scallion_cut (footR/shoulderL) | depth 12 mm | 1 | 318 |  |
| needle:rat_rat | high | rat:peeler_2 | rat:scorer | peeler_2 / scorer (chest/forearmL) | depth 11 mm | 2 | 360,540 |  |
| needle:rat_rat | high | rat:cracker_1 | rat:cracker_2 | cracker_1 / cracker_2 (head/ear_01L) | depth 12 mm | 1 | 120 |  |
| rat_prop | high | obj:pot | rat:taster | prop_pot_merged_MAT_atlas_2 / taster (spine_01) | depth 11 mm | 1 | 54 |  |
| needle:held_vs_surface | high | kitchen | obj:spider | kitchen_cabinets / spider_basket | depth 8 mm | 10 | 126-180 |  |
| poke:rat_prop | high | obj:egg_2 | rat:cracker_1 | egg_cracked / cracker_1 (head) | depth 11 mm | 1 | 72.5 |  |
| needle:held_vs_holder | high | obj:noodles | rat:porter_a | noodles / porter_a (tail_03) | depth 11 mm | 2 | 306-312 |  |
| needle:rat_prop | high | prop:prop_cookbooks | rat:blancher | prop_cookbooks_merged_MAT_atlas_2 / blancher (ear_01L) | depth 8 mm | 11 | 306-318,342,360,480-498,522,540 |  |
| prop_prop | high | obj:knife | obj:tomato_3 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 11 mm | 1 | 264 |  |
| held_vs_holder | high | obj:wok_spoon | rat:cracker_1 | spoon / cracker_1 (shoulderL) | depth 11 mm | 1 | 330 |  |
| rat_prop | high | obj:oil_dish | rat:taster | oil_dish / taster (tail_11) | depth 11 mm | 1 | 504 |  |
| held_vs_surface | high | obj:compost | prop:prop_garlic | compost_contents / prop_garlic_merged_FOOD_atlas_6 | depth 11 mm | 2 | 534,546 |  |
| held_vs_holder | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (head) | depth 11 mm | 1 | 24 |  |
| needle:rat_rat | high | rat:chef | rat:taster | chef / taster (spine_01/ear_01L) | depth 11 mm | 2 | 306-312 |  |
| needle:prop_prop | high | kitchen | obj:egg_bowl | kitchen_cabinets / egg_bowl | depth 8 mm | 11 | 480-540 |  |
| poke:rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (ear_01R) | depth 10 mm | 4 | 69.5-72.5 |  |
| rat_prop | high | obj:skins_2 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 11 mm | 1 | 228 |  |
| needle:prop_prop | high | kitchen | obj:tomato_1 | kitchen_cabinets / tom_blanched_skin | depth 8 mm | 10 | 126-180 |  |
| poke:rat_prop | high | obj:carton | rat:blancher | carton / blancher (upper_armR) | depth 11 mm | 1 | 24.4 |  |
| rat_prop | high | misc:letterboard | rat:chopper | ? / chopper (handR) | depth 10 mm | 3 | 48,72,270 |  |
| rat_rat | high | rat:chef | rat:chopper | chef / chopper (thighR/spine_01) | depth 10 mm | 2 | 366,408 |  |
| rat_rat | high | rat:noodle_cook | rat:porter_a | noodle_cook / porter_a (footR/head) | depth 11 mm | 1 | 348 |  |
| rat_prop | high | obj:noodles | rat:cracker_1 | dyn_noodles_cooked_merged_FOOD_atlas_18 / cracker_1 (tail_01) | depth 10 mm | 4 | 414-432 |  |
| rat_prop | high | obj:skins_2 | rat:scorer | dyn_tomato_skin_merged_FOOD_atlas_24 / scorer (hips) | depth 11 mm | 1 | 546 |  |
| prop_prop | high | obj:egg_1 | obj:ladle | egg_whole / dyn_ladle_merged_MAT_atlas_2 | depth 10 mm | 1 | 18 |  |
| poke:rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (head) | depth 9 mm | 6 | 24.4-26.5,62-69.5 |  |
| rat_prop | high | prop:stand_porters_group | rat:porter_b | stand_porter_b_merged_MAT_atlas_2 / porter_b (forearmL) | depth 8 mm | 6 | 66,402-408,426,456,480 |  |
| rat_prop | high | obj:oil_dish | rat:scallion_cut | oil_dish / scallion_cut (shinR) | depth 10 mm | 1 | 342 |  |
| rat_prop | high | obj:skins_1 | rat:scorer | dyn_tomato_skin_merged_FOOD_atlas_24 / scorer (thighR) | depth 10 mm | 1 | 546 |  |
| held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 6 mm | 14 | 84,96-102,114-126,138,150-162,174-180,19… |  |
| rat_prop | high | prop:stand_noodle_cook | rat:noodle_cook | stand_noodle_cook_body / noodle_cook (forearmL) | depth 8 mm | 8 | 348,372-384,432,450-456,492 |  |
| rat_prop | high | misc:letterboard | rat:porter_b | ? / porter_b (thighR) | depth 10 mm | 1 | 366 |  |
| rat_prop | high | obj:tasting_spoon | rat:scallion_cut | tasting_spoon / scallion_cut (thighR) | depth 8 mm | 5 | 300-306,318-330 |  |
| held_vs_surface | high | obj:carton | obj:ladle | carton / dyn_ladle_merged_MAT_atlas_2 | depth 10 mm | 1 | 18 |  |
| rat_prop | high | prop:stand_porters_group | rat:cracker_1 | stand_porter_a_merged_MAT_atlas_2 / cracker_1 (head) | depth 8 mm | 5 | 210-216,546,576,594 |  |
| poke:rat_rat | high | rat:blancher | rat:porter_a | blancher / porter_a (thighR/head) | depth 10 mm | 1 | 24.4 |  |
| needle:prop_prop | high | kitchen | obj:tomato_3 | kitchen_cabinets / tom_whole_skin | depth 6 mm | 11 | 480-540 |  |
| rat_prop | high | prop:prop_board | rat:blancher | prop_board_merged_MAT_atlas_2 / blancher (tail_03) | depth 10 mm | 1 | 42 |  |
| rat_prop | high | obj:skins_3 | rat:scorer | dyn_tomato_skin_merged_FOOD_atlas_24 / scorer (thighR) | depth 10 mm | 1 | 546 |  |
| rat_prop | high | obj:towel | rat:porter_b | towel / porter_b (toeR) | depth 9 mm | 1 | 252 |  |
| rat_prop | high | obj:ice_bath | rat:seasoner | prop_ice_bath_merged_ICE_cubes / seasoner (head) | depth 9 mm | 2 | 144,384 |  |
| needle:rat_prop | high | obj:tasting_spoon | rat:taster | tasting_spoon / taster (tail_01) | depth 9 mm | 2 | 162,480 |  |
| poke:rat_prop | high | obj:ice_bath | rat:peeler_2 | prop_ice_bath_merged_MAT_atlas_2 / peeler_2 (spine_02) | depth 9 mm | 1 | 63 |  |
| needle:rat_prop | high | kitchen | rat:noodle_cook | kitchen_cabinets / noodle_cook (footR) | depth 7 mm | 7 | 300,324-354 |  |
| held_vs_surface | high | kitchen | obj:tomato_2 | kitchen_cabinets / tom_scored_skin | depth 9 mm | 1 | 90 |  |
| rat_prop | high | obj:skins_3 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_25 / peeler_1 (head) | depth 9 mm | 1 | 228 |  |
| rat_prop | high | prop:prop_board | rat:plater | prop_board_merged_MAT_atlas_2 / plater (thighR) | depth 9 mm | 1 | 396 |  |
| poke:rat_prop | high | kitchen | rat:scallion_wash | kitchen_counter / scallion_wash (forearmL) | depth 9 mm | 2 | 70-71.5 |  |
| rat_prop | high | obj:pot | rat:cracker_1 | prop_pot_merged_MAT_atlas_2 / cracker_1 (head) | depth 9 mm | 1 | 48 |  |
| rat_prop | high | obj:colander | rat:scorer | prop_colander_merged_MAT_atlas_2 / scorer (chest) | depth 9 mm | 1 | 402 |  |
| needle:rat_prop | high | obj:long_chopsticks | rat:noodle_cook | dyn_chopsticks_b / noodle_cook (footR) | depth 9 mm | 1 | 120 |  |
| rat_prop | high | kitchen | rat:chef | kitchen_counter / chef (tail_01) | depth 9 mm | 1 | 402 |  |
| poke:rat_prop | high | obj:ice_bath | rat:taster | prop_ice_bath_merged_MAT_atlas_2 / taster (hips) | depth 6 mm | 10 | 61.4-79.5 |  |
| rat_prop | high | prop:prop_garlic | rat:peeler_2 | prop_garlic_merged_FOOD_atlas_6 / peeler_2 (head) | depth 9 mm | 1 | 48 |  |
| prop_prop | high | obj:noodle_clump_1 | obj:noodles | dyn_noodles_cooked_merged_FOOD_atlas_13 / dyn_noodles_cooked_merged_FOOD_atlas_18 | depth 9 mm | 1 | 408 |  |
| poke:rat_prop | high | obj:egg_3 | rat:cracker_1 | egg_whole / cracker_1 (upper_armL) | depth 9 mm | 1 | 79.5 |  |
| poke:rat_prop | high | kitchen | rat:porter_b | kitchen_counter / porter_b (tail_14) | depth 5 mm | 11 | 61.4-80.5 |  |
| held_vs_holder | high | obj:bowl_1 | rat:peeler_1 | bowl_1 / peeler_1 (forearmL) | depth 9 mm | 1 | 528 |  |
| needle:rat_prop | high | prop:stand_porters_group | rat:porter_b | stand_porter_b_merged_MAT_atlas_2 / porter_b (forearmL) | depth 8 mm | 1 | 480 |  |
| needle:prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 11 | 480-540 |  |
| poke:rat_prop | high | kitchen | rat:cracker_2 | kitchen_counter / cracker_2 (footL) | depth 8 mm | 1 | 76.4 |  |
| prop_prop | high | obj:egg_4 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 8 mm | 3 | 0-12 |  |
| needle:rat_prop | high | kitchen | rat:chopper | kitchen_counter / chopper (tail_07) | depth 7 mm | 6 | 126-138,150,162-168 |  |
| rat_rat | high | rat:blancher | rat:porter_a | blancher / porter_a (tail_14/tail_02) | depth 8 mm | 1 | 348 |  |
| rat_rat | high | rat:cracker_1 | rat:porter_b | cracker_1 / porter_b (thighR/thighL) | depth 8 mm | 1 | 540 |  |
| poke:rat_prop | high | obj:egg_4 | rat:cracker_1 | egg_whole / cracker_1 (head) | depth 8 mm | 1 | 80.5 |  |
| rat_prop | high | obj:tomato_3 | rat:scorer | tom_peeled_flesh / scorer (tail_03) | depth 8 mm | 1 | 240 |  |
| needle:rat_prop | high | kitchen | rat:porter_b | kitchen_counter / porter_b (tail_11) | depth 7 mm | 4 | 492,516,534-540 |  |
| rat_prop | high | prop:prop_letterboard | rat:chopper | prop_letterboard_merged_MAT_atlas_2 / chopper (handR) | depth 8 mm | 2 | 48,270 |  |
| prop_prop | high | obj:egg_1 | prop:prop_egg_carton | egg_whole / prop_egg_carton_merged_FOOD_atlas_2 | depth 7 mm | 3 | 0-12 |  |
| rat_rat | high | rat:scorer | rat:seasoner | scorer / seasoner (shoulderL/tail_01) | depth 8 mm | 1 | 102 |  |
| poke:rat_prop | high | prop:stand_porters_group | rat:blancher | stand_porter_a_merged_MAT_atlas_2 / blancher (shoulderR) | depth 8 mm | 1 | 27.5 |  |
| rat_prop | high | prop:prop_scallion_board | rat:scallion_cut | scallion_board / scallion_cut (finger_2_02R) | depth 6 mm | 7 | 138,198,216,246,264,420,438 |  |
| held_vs_holder | high | obj:scallions | rat:porter_b | scal_whole_leaves / porter_b (head) | depth 8 mm | 1 | 18 |  |
| held_vs_surface | high | obj:skins_1 | obj:tomato_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / tom_peeling_skin | depth 8 mm | 1 | 150 |  |
| rat_prop | high | prop:prop_fruit_bowl | rat:cracker_2 | prop_fruit_bowl_merged_FOOD_atlas_16 / cracker_2 (tail_13) | depth 6 mm | 4 | 6-24 |  |
| needle:rat_prop | high | misc:posters | rat:plater | ? / plater (ear_01L) | depth 7 mm | 1 | 480 |  |
| prop_prop | high | obj:carton | prop:prop_egg_carton | carton / prop_egg_carton_merged_FOOD_atlas_2 | depth 7 mm | 3 | 0-12 |  |
| rat_prop | high | misc:posters | rat:porter_b | ? / porter_b (ear_01R) | depth 7 mm | 1 | 360 |  |
| rat_prop | high | misc:posters | rat:plater | ? / plater (ear_01L) | depth 7 mm | 1 | 480 |  |
| rat_prop | high | misc:letterboard | rat:scorer | ? / scorer (tail_13) | depth 7 mm | 1 | 270 |  |
| poke:rat_prop | high | obj:tomato_2 | rat:cracker_2 | tom_scored_skin / cracker_2 (thighL) | depth 7 mm | 1 | 75.4 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_1 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_1 (head) | depth 7 mm | 1 | 228 |  |
| held_vs_holder | high | obj:bowl_2 | rat:porter_a | bowl_2 / porter_a (spine_01) | depth 7 mm | 1 | 276 |  |
| held_vs_holder | high | obj:skins_1 | rat:peeler_2 | dyn_tomato_skin_merged_FOOD_atlas_24 / peeler_2 (head) | depth 7 mm | 1 | 150 |  |
| rat_prop | high | obj:egg_bowl | rat:cracker_2 | egg_bowl / cracker_2 (head) | depth 7 mm | 1 | 120 |  |
| held_vs_surface | high | obj:bowl_1 | obj:dish_greens | bowl_1 / dish_greens | depth 7 mm | 1 | 462 |  |
| poke:rat_prop | high | prop:prop_oil | rat:peeler_1 | prop_oil_merged_MAT_atlas_2 / peeler_1 (shinR) | depth 7 mm | 1 | 65.5 |  |
| poke:rat_prop | high | obj:tomato_3 | rat:cracker_2 | tom_scored_skin / cracker_2 (tail_14) | depth 7 mm | 1 | 77.4 |  |
| prop_prop | high | obj:knife | obj:tomato_2 | dyn_knife_merged_MAT_atlas_2 / tom_peeled_flesh | depth 6 mm | 2 | 276-282 |  |
| poke:rat_prop | high | prop:stand_porters_group | rat:porter_b | stand_porter_a_merged_MAT_atlas_2 / porter_b (toeL) | depth 6 mm | 2 | 27.5,79.5 |  |
| needle:rat_prop | high | obj:egg_bowl | rat:cracker_2 | egg_bowl / cracker_2 (head) | depth 7 mm | 1 | 120 |  |
| poke:rat_prop | high | prop:prop_fruit_bowl | rat:cracker_2 | prop_fruit_bowl_merged_FOOD_atlas_16 / cracker_2 (tail_13) | depth 6 mm | 2 | 24.4-25 |  |
| held_vs_surface | high | obj:recipe_card | obj:tomato_3 | recipe_card / tom_scored_skin | depth 7 mm | 1 | 102 |  |
| prop_prop | high | obj:egg_4 | prop:prop_garlic | egg_whole / prop_garlic_merged_FOOD_atlas_6 | depth 6 mm | 1 | 534 |  |
| poke:rat_prop | high | obj:carton | rat:cracker_1 | carton / cracker_1 (forearmL) | depth 6 mm | 1 | 79.5 |  |
| rat_prop | high | obj:tomato_2 | rat:chopper | tom_scored_skin / chopper (head) | depth 6 mm | 2 | 36,72 |  |
| rat_prop | high | misc:posters | rat:noodle_cook | ? / noodle_cook (ear_01L) | depth 6 mm | 1 | 48 |  |
| needle:rat_prop | high | obj:ladle | rat:blancher | dyn_ladle_merged_MAT_atlas_2 / blancher (hips) | depth 6 mm | 1 | 342 |  |
| needle:rat_prop | high | obj:chopsticks | rat:seasoner | dyn_chopsticks_b / seasoner (footL) | depth 6 mm | 1 | 480 |  |
| poke:rat_prop | high | prop:prop_scallion_dishes | rat:scallion_wash | prop_scallion_dishes_merged_MAT_atlas_2 / scallion_wash (footR) | depth 6 mm | 3 | 61.4-63 |  |
| held_vs_surface | high | obj:noodles | obj:plating_spider | dyn_noodles_cooked_merged_FOOD_atlas_13 / dyn_spider_merged_MAT_atlas_2 | depth 5 mm | 4 | 318-324,336,408 |  |
| needle:held_vs_surface | high | obj:oil_dish | obj:plate_egg | oil_dish / plate_egg | depth 6 mm | 1 | 300 |  |
| poke:rat_prop | high | kitchen | rat:scorer | kitchen_cabinets / scorer (ear_01L) | depth 6 mm | 1 | 80.5 |  |
| poke:prop_prop | high | obj:pot | prop:prop_dish_rack | prop_pot_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 5 mm | 4 | 24.4-27.5 |  |
| rat_rat | high | rat:scallion_wash | rat:seasoner | scallion_wash / seasoner (hips/shinR) | depth 6 mm | 1 | 522 |  |
| rat_prop | high | obj:egg_4 | rat:scorer | egg_whole / scorer (tail_06) | depth 6 mm | 1 | 534 |  |
| needle:rat_prop | high | kitchen | rat:porter_a | kitchen_counter / porter_a (forearmL) | depth 6 mm | 1 | 120 |  |
| prop_prop | high | obj:bowl_1 | obj:egg_bowl | bowl_1 / egg_bowl | depth 4 mm | 5 | 270-294 |  |
| needle:rat_prop | high | prop:prop_fruit_bowl | rat:porter_a | prop_fruit_bowl_merged_MAT_atlas_2 / porter_a (tail_14) | depth 5 mm | 2 | 342,360 |  |
| held_vs_surface | high | obj:compost | prop:prop_board | compost_bowl / prop_board_merged_MAT_atlas_2 | depth 6 mm | 1 | 528 |  |
| rat_prop | high | obj:egg_3 | rat:scorer | egg_whole / scorer (tail_08) | depth 6 mm | 1 | 534 |  |
| rat_prop | high | prop:stand_chef | rat:cracker_1 | stand_chef_merged_MAT_atlas_2 / cracker_1 (head) | depth 5 mm | 3 | 396-408 |  |
| held_vs_surface | high | obj:ice_bath | obj:pot | prop_ice_bath_merged_ICE_cubes / prop_pot_merged_MAT_atlas_2 | depth 5 mm | 1 | 54 |  |
| held_vs_surface | high | kitchen | obj:knife | kitchen_counter / dyn_knife_merged_MAT_atlas_2 | depth 5 mm | 1 | 258 |  |
| needle:rat_prop | high | prop:prop_serving_plate | rat:scallion_cut | prop_serving_plate_merged_MAT_atlas_2 / scallion_cut (forearmL) | depth 5 mm | 1 | 342 |  |
| prop_prop | high | obj:skins_2 | obj:skins_3 | dyn_tomato_skin_merged_FOOD_atlas_24 / dyn_tomato_skin_merged_FOOD_atlas_24 | depth 5 mm | 1 | 228 |  |
| held_vs_surface | high | obj:oil_dish | obj:plate_egg | oil_dish / plate_egg | depth 5 mm | 1 | 300 |  |
| held_vs_holder | high | obj:plating_spider | rat:plater | dyn_spider_merged_MAT_atlas_2 / plater (head) | depth 5 mm | 1 | 432 |  |
| needle:held_vs_holder | high | obj:spider | rat:blancher | dyn_spider_merged_MAT_atlas_2 / blancher (head) | depth 5 mm | 1 | 120 |  |
| poke:rat_prop | high | prop:prop_garlic | rat:peeler_1 | prop_garlic_merged_FOOD_atlas_6 / peeler_1 (shinR) | depth 5 mm | 1 | 74.4 |  |
| rat_prop | high | obj:egg_3 | rat:blancher | egg_whole / blancher (thighR) | depth 5 mm | 1 | 48 |  |
| rat_prop | high | obj:knife | rat:scorer | dyn_knife_merged_MAT_atlas_2 / scorer (shoulderL) | depth 5 mm | 1 | 60 |  |
| held_vs_holder | high | obj:pot | rat:noodle_cook | prop_pot_merged_MAT_atlas_2 / noodle_cook (ear_01R) | depth 5 mm | 1 | 60 |  |
| rat_prop | high | obj:noodles | rat:scorer | dyn_noodles_cooked_merged_FOOD_atlas_13 / scorer (ear_01L) | depth 5 mm | 1 | 402 |  |
| rat_prop | high | prop:stand_porters_group | rat:peeler_1 | stand_porter_a_merged_MAT_atlas_2 / peeler_1 (spine_02) | depth 5 mm | 1 | 540 |  |
| rat_prop | high | obj:pot | rat:scallion_wash | prop_pot_merged_MAT_atlas_2 / scallion_wash (head) | depth 5 mm | 1 | 552 |  |
| rat_prop | high | prop:stand_porters_group | rat:noodle_cook | stand_porter_b_merged_MAT_atlas_2 / noodle_cook (forearmL) | depth 5 mm | 1 | 24 |  |
| rat_prop | high | obj:compost | rat:chopper | compost_bowl / chopper (tail_08) | depth 5 mm | 1 | 552 |  |
| poke:held_vs_surface | high | obj:pot | prop:stand_noodle_cook | prop_pot_merged_MAT_atlas_2 / stand_noodle_cook_body | depth 5 mm | 1 | 63.5 |  |
| rat_prop | high | prop:stand_porters_group | rat:porter_a | stand_porter_a_merged_MAT_atlas_2 / porter_a (footL) | depth 4 mm | 3 | 426,456,492 |  |
| rat_prop | high | obj:bowl_2 | rat:taster | bowl_2 / taster (upper_armL) | depth 5 mm | 1 | 510 |  |
| needle:rat_prop | high | prop:prop_fruit_bowl | rat:peeler_1 | prop_fruit_bowl_merged_MAT_atlas_2 / peeler_1 (tail_13) | depth 5 mm | 1 | 162 |  |
| poke:rat_prop | high | obj:pot | rat:blancher | prop_pot_merged_MAT_atlas_2 / blancher (tail_01) | depth 5 mm | 1 | 80.5 |  |
| rat_prop | high | prop:prop_scallion_board | rat:porter_a | scallion_board / porter_a (toeR) | depth 5 mm | 1 | 378 |  |
| rat_prop | high | obj:noodle_clump_3 | rat:cracker_1 | dyn_noodles_cooked_merged_FOOD_atlas_18 / cracker_1 (thighR) | depth 5 mm | 1 | 426 |  |
| rat_prop | high | prop:prop_scallion_dishes | rat:scallion_wash | prop_scallion_dishes_merged_MAT_atlas_2 / scallion_wash (footR) | depth 4 mm | 2 | 60-66 |  |
| rat_prop | high | obj:egg_2 | rat:porter_b | egg_whole / porter_b (tail_11) | depth 5 mm | 1 | 372 |  |
| rat_prop | high | obj:egg_1 | rat:scorer | egg_whole / scorer (tail_11) | depth 5 mm | 1 | 534 |  |
| needle:rat_prop | high | kitchen | rat:cracker_1 | kitchen_counter / cracker_1 (toeR) | depth 5 mm | 1 | 528 |  |
| rat_rat | high | rat:chopper | rat:peeler_2 | chopper / peeler_2 (tail_03/head) | depth 5 mm | 1 | 258 |  |
| rat_prop | high | obj:compost | rat:porter_b | compost_bowl / porter_b (tail_08) | depth 5 mm | 1 | 372 |  |
| poke:rat_prop | high | prop:prop_scallion_dishes | rat:scallion_cut | prop_scallion_dishes_merged_MAT_atlas_2 / scallion_cut (forearmR) | depth 5 mm | 1 | 67.4 |  |
| prop_prop | high | obj:plating_spider | prop:prop_dish_rack | dyn_spider_merged_MAT_atlas_2 / prop_dish_rack_merged_MAT_atlas_2 | depth 4 mm | 1 | 30 |  |
| rat_rat | high | rat:peeler_2 | rat:porter_b | peeler_2 / porter_b (tail_07/tail_02) | depth 4 mm | 1 | 264 |  |
| rat_prop | high | prop:prop_crock | rat:chopper | prop_crock_merged_MAT_atlas_2 / chopper (footR) | depth 4 mm | 1 | 276 |  |
| rat_prop | high | obj:tomato_2 | rat:scorer | tom_peeled_flesh / scorer (ear_01L) | depth 4 mm | 1 | 282 |  |
| held_vs_holder | high | obj:noodles | rat:porter_a | noodles / porter_a (forearmL) | depth 4 mm | 1 | 306 |  |
| needle:rat_prop | high | obj:egg_bowl | rat:porter_a | egg_bowl / porter_a (tail_07) | depth 4 mm | 1 | 120 |  |
| rat_prop | high | obj:paring_knife | rat:peeler_2 | dyn_knife_merged_MAT_atlas_2 / peeler_2 (footR) | depth 4 mm | 1 | 54 |  |
| held_vs_surface | high | obj:plating_spider | obj:spider | dyn_spider_merged_MAT_atlas_2 / spider_basket | depth 4 mm | 1 | 108 |  |
| poke:held_vs_surface | high | kitchen | obj:scallion_knife | kitchen_counter / dyn_knife_merged_MAT_atlas_2 | depth 4 mm | 1 | 63 |  |
| poke:rat_prop | high | kitchen | rat:scallion_cut | kitchen_counter / scallion_cut (tail_05) | depth 4 mm | 1 | 67.5 |  |
| rat_prop | high | obj:plate_egg | rat:cracker_1 | plate_egg / cracker_1 (spine_02) | depth 4 mm | 1 | 312 |  |
| rat_prop | high | obj:egg_4 | rat:porter_b | egg_whole / porter_b (tail_14) | depth 4 mm | 1 | 372 |  |
| poke:rat_prop | high | prop:stand_reader | rat:cracker_1 | stand_reader_merged_MAT_atlas_2 / cracker_1 (toeL) | depth 4 mm | 1 | 65 |  |
| needle:rat_prop | high | prop:prop_board | rat:peeler_2 | prop_board_merged_MAT_atlas_2 / peeler_2 (thighR) | depth 4 mm | 1 | 330 |  |
| needle:rat_stacked | high | rat:blancher | rat:noodle_cook |  | dist 0.029 m | 10 | 306-360 |  |
| rat_stacked | high | rat:blancher | rat:porter_b |  | dist 0.0094 m | 1 | 18 |  |
| no_support | high | rat:peeler_1 |  |  |  | 1 | 66 |  |
| no_support | high | rat:blancher |  |  |  | 1 | 192 |  |
| no_support | high | rat:scallion_wash |  |  |  | 1 | 546 |  |
| static_prop_prop | high | kitchen | prop:prop_shelf_dressing | kitchen_cabinets / prop_shelf_dressing_merged_FOOD_atlas_ds_8 | depth 18 mm | 3 | 0 |  |
| static_prop_prop | high | kitchen | prop:prop_basil | kitchen_wall / prop_basil_merged_FOOD_atlas_ds_8 | depth 12 mm | 2 | 0 |  |
| static_prop_prop | high | kitchen | prop:prop_rainwear | kitchen_wall / prop_rainwear_merged_MAT_atlas_2 | depth 12 mm | 1 | 0 |  |
| rat_prop | verify | kitchen | rat:porter_b | fridge_door_l / porter_b (ear_01L) | depth 17 mm | 19 | 6-12,24,36,48,72,84,126,150,162,180,192,… |  |
| rat_overlap | high | rat:scorer | rat:blancher |  | dist 0.0078 m | 1 | 90 |  |
| poke:rat_overlap | high | rat:taster | rat:peeler_2 |  | dist 0.0288 m | 1 | 62.4 |  |
| prop_prop | verify | kitchen | obj:egg_1 | compost_bin_lid / egg_whole | depth 13 mm | 10 | 540-594 |  |
| prop_prop | verify | kitchen | obj:egg_2 | compost_bin_lid / egg_whole | depth 13 mm | 10 | 540-594 |  |
| prop_prop | verify | kitchen | obj:egg_3 | compost_bin_lid / egg_whole | depth 13 mm | 10 | 540-594 |  |
| prop_prop | verify | kitchen | obj:egg_4 | compost_bin_lid / egg_whole | depth 13 mm | 10 | 540-594 |  |
| zfight_hint | high | kitchen | prop:prop_cookbooks | kitchen_room / prop_cookbooks_merged_MAT_atlas_2 |  | 1 | undefined |  |

## Allowlisted
- prop_prop obj:tomato_2 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (49)
- prop_prop obj:egg_2 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- prop_prop obj:egg_2 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (68)
- prop_prop obj:egg_1 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (72)
- prop_prop obj:egg_2 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- prop_prop obj:tomato_1 / obj:tomato_2: §gate (b): authored hand/tool contact only: food together in the wok (49)
- prop_prop obj:tomato_1 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (49)
- prop_prop obj:egg_3 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- prop_prop obj:egg_1 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- prop_prop obj:egg_2 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- prop_prop obj:egg_1 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- needle:prop_prop obj:egg_1 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (33)
- prop_prop obj:egg_3 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- prop_prop obj:egg_2 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (72)
- prop_prop obj:egg_3 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (68)
- prop_prop obj:egg_1 / obj:egg_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (77)
- prop_prop obj:egg_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- needle:prop_prop obj:egg_2 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- needle:held_vs_surface obj:bowl_2 / obj:tomato_1: §gate (b): authored hand/tool contact only: food in its vessel (11)
- prop_prop obj:egg_3 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- needle:rat_prop obj:bowl_1 / rat:cracker_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:prop_prop obj:egg_2 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- needle:prop_prop obj:egg_2 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- held_vs_surface obj:colander / obj:plating_spider: §gate (b): authored hand/tool contact only: tool tip in its vessel (2)
- needle:prop_prop obj:tomato_2 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (11)
- poke:held_vs_surface obj:ice_bath / obj:tomato_1: §gate (b): authored hand/tool contact only: food in its vessel (3)
- held_vs_surface obj:bowl_2 / obj:tomato_1: §gate (b): authored hand/tool contact only: food in its vessel (1)
- prop_prop obj:egg_1 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (68)
- prop_prop obj:egg_4 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- needle:prop_prop obj:egg_3 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- prop_prop obj:skins_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (61)
- needle:prop_prop obj:egg_1 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- held_vs_holder obj:bowl_1 / rat:porter_a: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:prop_prop obj:egg_1 / obj:egg_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (33)
- needle:prop_prop obj:egg_2 / obj:egg_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (33)
- prop_prop obj:pot / obj:tomato_2: §gate (b): authored hand/tool contact only: food in its vessel (1)
- held_vs_surface obj:plating_spider / obj:pot: §gate (b): authored hand/tool contact only: tool tip in its vessel (4)
- needle:prop_prop obj:tomato_1 / obj:tomato_2: §gate (b): authored hand/tool contact only: food together in the wok (11)
- needle:prop_prop obj:tomato_1 / obj:tomato_3: §gate (b): authored hand/tool contact only: food together in the wok (11)
- needle:prop_prop obj:egg_2 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- prop_prop obj:egg_4 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (51)
- held_vs_holder obj:dish_greens / rat:scallion_cut: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (2)
- needle:prop_prop obj:egg_1 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- needle:prop_prop obj:egg_3 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- held_vs_surface obj:oil_dish / obj:wok_spoon: §gate (b): authored hand/tool contact only: tool tip in its vessel (1)
- needle:prop_prop obj:egg_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- needle:prop_prop obj:egg_3 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- needle:prop_prop obj:egg_3 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- rat_prop obj:tomato_1 / rat:peeler_2: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- held_vs_holder obj:bowl_2 / rat:porter_b: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (2)
- needle:prop_prop obj:egg_1 / obj:egg_4: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- needle:prop_prop obj:egg_4 / obj:skins_1: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- held_vs_surface obj:pot / obj:spider: §gate (b): authored hand/tool contact only: tool tip in its vessel (1)
- needle:prop_prop obj:skins_1 / obj:skins_3: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- poke:held_vs_surface obj:egg_2 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (4)
- poke:prop_prop obj:egg_1 / obj:egg_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (4)
- held_vs_surface obj:ice_bath / obj:tomato_2: §gate (b): authored hand/tool contact only: food in its vessel (1)
- needle:prop_prop obj:egg_4 / obj:skins_2: §gate (b): authored hand/tool contact only: food piled in the compost bowl (22)
- rat_prop obj:bowl_1 / rat:chef: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop obj:colander / obj:noodle_clump_1: §gate (b): authored hand/tool contact only: food in its vessel (1)
- poke:rat_prop obj:egg_2 / rat:cracker_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop obj:pot / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (5)
- poke:prop_prop obj:pot / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (4)
- poke:prop_prop obj:egg_2 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (10)
- held_vs_surface obj:pot / obj:sponge: §gate (b): authored hand/tool contact only: tool tip in its vessel (1)
- prop_prop obj:colander / obj:noodle_clump_3: §gate (b): authored hand/tool contact only: food in its vessel (1)
- poke:rat_prop obj:carton / rat:cracker_1: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- needle:prop_prop obj:egg_4 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (11)
- held_vs_surface obj:pot / obj:tomato_1: §gate (b): authored hand/tool contact only: food in its vessel (1)
- held_vs_surface obj:ice_bath / obj:tomato_1: §gate (b): authored hand/tool contact only: food in its vessel (1)
- poke:held_vs_holder obj:egg_2 / rat:cracker_2: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- prop_prop obj:bowl_1 / obj:plating_spider: §gate (b): authored hand/tool contact only: tool tip in its vessel (5)
- prop_prop obj:egg_2 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (2)
- prop_prop obj:egg_1 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (2)
- held_vs_surface obj:egg_3 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (1)
- poke:prop_prop obj:bowl_1 / obj:plating_spider: §gate (b): authored hand/tool contact only: tool tip in its vessel (4)
- prop_prop obj:egg_3 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (1)
- prop_prop obj:egg_4 / obj:egg_bowl: §gate (b): authored hand/tool contact only: food in its vessel (2)
- rat_prop obj:carton / rat:cracker_2: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
- rat_prop obj:pot / rat:noodle_cook: §gate (b): authored hand/tool contact only: paws on a handle/object (incl. the two-rat carry hand-off) (1)
